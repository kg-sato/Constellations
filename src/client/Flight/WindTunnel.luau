--!nocheck
-- Flight/WindTunnel (2026-12-22, owner: "Build it", docs/superpowers/specs/2026-12-22-wind-tunnel-training-design.md): the place where
-- the player trains, far from the map: rings of cloud, wind machines and crystals, a great fan at the end, a sky for each gear of the
-- wind. The player's own copy (Cine/FlightDouble) flies in it with the lens behind it, and the wind brings strings of feathers, storm
-- clouds and, when they are asked for, the three upgrade gates. Flight/TunnelRules says what comes, TrainingClient steers, sends the
-- feathers and hears the server, UI/TunnelUI is the screen.
--   Load()                 in the background: the models and the first skies
--   Ready(gear)            yields until the pictures of that gear's sky are there, 0.7 s at the most
--   Open(o) -> boolean     o = { Run (TunnelRules), Double (a FlightDouble), Hip (his own HipHeight), SizeLevel, Calm, OnCatch(), OnHit(),
--                          OnGate(offer) }
--   Step(dt, x, y)         once a frame before the camera; x, y = where he is steered to, studs from the middle
--   Gust(jackpot)          the bar was full: he shoots ahead through a bank of cloud, and behind it lies the sky of the wind's new gear
--   Offer(list)            the gates of TunnelRules.Offer come; just before him OnGate(the one he flies at), and time all but stops
--   Bought(stat, level, film?) -> boolean   the server's yes: through the gate, and the moment with it (film = only through it: the stat
--                          has a film of its own). false = it came too late, he is past the gate. Refused() = its no: the gate shuts
--   Busy()                 a gate waits for the server's answer, or its moment runs
--   Heat(h)                0 .. 1 = how far the row's Lift is up: sparks stream off him, more and more golden
--   Pause(on)              the wind holds its breath: nothing comes, nothing hits (a window is open over the tunnel)
--   Middle() -> Vector2?   where he is on the screen
--   Auto(stat?) -> x, y    Studio: where to steer for the next feather, or for that stat's gate (nil = the first open one)
--   Drop()                 he lets go of the wind and falls out of the picture (while the clouds close over it)
--   Close() -> Double      no part, no connection and no light of it stays
-- He really flies: the place stands still, the lens and the copy move through it and what is behind them is set down again ahead. So the
-- wings' ribbons, the wind's streaks and the sparks stream past by themselves and only a few parts move in a frame.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = ReplicatedStorage:WaitForChild("Config")
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local Client = script.Parent.Parent
local BodyPose = require(script.Parent:WaitForChild("BodyPose"))
local FXKit = require(script.Parent:WaitForChild("FXKit"))
local Rules = require(script.Parent:WaitForChild("TunnelRules"))
local WingMotion = require(script.Parent:WaitForChild("WingMotion"))
local WorkshopFx = require(script.Parent:WaitForChild("WorkshopFx"))
local CameraController = require(Client:WaitForChild("CameraController"))
local State = require(Client:WaitForChild("ClientState"))
local FlightDouble = require(Client:WaitForChild("Cine"):WaitForChild("FlightDouble"))
local Sets = require(Client:WaitForChild("Cine"):WaitForChild("Sets"))
local CutsceneArt = require(Client:WaitForChild("Pets"):WaitForChild("CutsceneArt"))
local CloudCover = require(Client:WaitForChild("UI"):WaitForChild("CloudCover"))
local Impact = require(Client:WaitForChild("UI"):WaitForChild("Impact"))

local WindTunnel = {}

local V, RGB = Vector3.new, Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local lp = Players.LocalPlayer

local ORIGIN = V(-12000, 3000, 12000)
local AWAY = CFrame.new(ORIGIN + V(0, -2500, 0)) -- where a part waits that is not wanted now
local GAP, RINGS = 34, 18 -- studs between two rings; the last four stand behind the lens, for the moment it looks back
local FAR = 476 -- the fan, and how far ahead things are set down
local LANE = 17 -- the gates' middles
local BANK, DEEP = 5, 18 -- the layers of a gust's cloud, and the studs of each
local FREE = 90 -- studs before the gates in which nothing comes: there he reads and chooses
local HAND = 11 -- how fast he follows the hand (1/s)
local REST = 45 -- studs a second while nobody steers
local ASK = 0.35 -- seconds before a gate at which it is bought
local ASK_MOST = 2 -- and how long he waits for the answer
local RUSH, BEAT = 0.3, 1.75 -- through the gate, and the moment behind it
local SCALE = { 0, 2, 4, 7, 9, 12, 14, 16, 19, 21 } -- the notes of a string, in semitones

WindTunnel.COLOR = { WingSize = RGB(255, 197, 46), TopSpeed = RGB(255, 84, 108), Glide = RGB(63, 178, 255) }
local CREST = { WingSize = "CrestSize", TopSpeed = "CrestSpeed", Glide = "CrestGlide" }

-- a gear of the wind: its sky (Cine/Sets), its light, and the two colours of its rings. None of them is gold: gold is what he is after,
-- the feathers and the first gate
local function light(clock, bright, ambient, outdoor, haze, decay, density)
	return { ClockTime = clock, Brightness = bright, ExposureCompensation = 0, FogEnd = 9000, Ambient = ambient, OutdoorAmbient = outdoor, AtmosphereDensity = density or 0.24, AtmosphereColor = haze, AtmosphereDecay = decay }
end
local LOOKS = {
	{ Sky = 1, A = RGB(143, 227, 200), B = RGB(111, 196, 255), Haze = WHITE, Rim = 0, Light = light(13.5, 2.3, RGB(120, 130, 156), RGB(166, 178, 204), RGB(200, 228, 255), RGB(120, 170, 230)) },
	{ Sky = 2, A = RGB(255, 150, 210), B = RGB(150, 190, 255), Haze = RGB(255, 236, 248), Rim = 0, Light = light(14.2, 2, RGB(132, 118, 150), RGB(172, 156, 190), RGB(255, 215, 240), RGB(190, 160, 255)) },
	{ Sky = 11, A = RGB(72, 196, 214), B = RGB(255, 246, 220), Haze = RGB(255, 240, 210), Rim = 0, Light = light(14.6, 2.2, RGB(150, 136, 120), RGB(190, 176, 152), RGB(255, 232, 190), RGB(255, 200, 120)) },
	{ Sky = 3, A = RGB(120, 128, 255), B = RGB(94, 226, 255), Haze = RGB(196, 200, 240), Rim = 0.45, Light = light(15.6, 1.8, RGB(96, 98, 150), RGB(116, 122, 176), RGB(130, 150, 190), RGB(70, 90, 140)) },
	{ Sky = 7, A = RGB(255, 96, 72), B = RGB(214, 70, 128), Haze = RGB(255, 200, 170), Rim = 0.25, Light = light(15.5, 1.9, RGB(146, 100, 96), RGB(172, 120, 106), RGB(255, 140, 100), RGB(140, 40, 30)) },
	{ Sky = 6, A = RGB(176, 104, 255), B = RGB(255, 132, 226), Haze = RGB(226, 196, 255), Rim = 0.45, Light = light(15, 1.8, RGB(128, 96, 172), RGB(146, 112, 190), RGB(150, 80, 200), RGB(80, 30, 140)) },
}

local open = nil -- the visit that runs
local place = nil -- everything the place is made of, built once and kept for the next visit
local room = nil -- the folder it hangs in, in the world only while a visit runs
local zero = 0 -- how far he had flown when the place was last set back to its origin
local eye, lens = CFrame.new(), 70

local function at(x, y, s)
	return V(ORIGIN.X + x, ORIGIN.Y + y, ORIGIN.Z - (s - zero))
end
local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
-- how far a chase that closes in at `rate` a second gets in dt
local function toward(rate, dt)
	return 1 - math.exp(-rate * dt)
end
-- a spring in steps of a sixtieth: w = how fast, z = how soon it rests (under 1 it swings over once)
local function spring(x, v, goal, w, z, dt)
	local n = math.max(1, math.ceil(dt * 60 - 0.01))
	local h = dt / n
	for _ = 1, n do
		v += (w * w * (goal - x) - 2 * z * w * v) * h
		x += v * h
	end
	return x, v
end
local function sfx(key, o)
	State.PlaySfx(key, o)
end

---------------------------------------------------------------------------------------------------- the parts

local movers, places, moved, most = {}, {}, 0, 0 -- what moves in this frame, all at once at its end; the most there ever were
local function move(p, cf)
	moved += 1
	movers[moved], places[moved] = p, cf
end
local function flush()
	for i = #movers, moved + 1, -1 do
		movers[i], places[i] = nil, nil
	end
	most = if open then math.max(most, moved) else 0
	if moved > 0 then
		workspace:BulkMoveTo(movers, places, Enum.BulkMoveMode.FireCFrameChanged)
	end
	moved = 0
end

local function ghost(p)
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.Parent = room
	return p
end

local function art(name)
	local a = ReplicatedStorage:FindFirstChild("Assets")
	local f = a and a:FindFirstChild("WindTunnel")
	return f and f:FindFirstChild(name)
end

-- a model of Assets.WindTunnel as loose parts round its origin; kit.Tint, .Tint2 and .Glow are the parts the game colours
local function kit(name)
	local src = art(name)
	local k = { Parts = {}, Off = {}, Size = {}, K = 1 }
	local pivot = src:GetPivot()
	for _, d in src:GetDescendants() do
		if d:IsA("BasePart") then
			local p = d:Clone()
			p:ClearAllChildren()
			p.CFrame = AWAY
			ghost(p)
			table.insert(k.Parts, p)
			table.insert(k.Off, pivot:ToObjectSpace(d.CFrame))
			table.insert(k.Size, d.Size)
			local tag = string.match(d.Name, "_(%w+)$")
			if tag then
				k[tag] = p
			end
		end
	end
	return k
end
local function put(k, cf, size)
	size = size or 1
	for i, p in k.Parts do
		local off = k.Off[i]
		if size ~= k.K then
			p.Size = k.Size[i] * size
		end
		move(p, if size == 1 then cf * off else cf * (off.Rotation + off.Position * size))
	end
	k.K = size
end
local function away(k)
	for _, p in k.Parts do
		move(p, AWAY)
	end
end
local function paint(p, color)
	if p then
		p.Color = color
	end
end
-- a Neon part comes out far brighter than its colour, a light one as plain white (measured 2026-12-22): the colour that shows as `c`
local function lit(c)
	return Color3.new(0.19 + 0.36 * c.R, 0.19 + 0.36 * c.G, 0.19 + 0.36 * c.B)
end

-- one of the films' block clouds (tools/art/film_clouds.py), `wide` studs across
local function cloud(name, wide)
	local src = CutsceneArt.FilmCloud(name)
	local p = if src then src:Clone() else Instance.new("Part")
	p:ClearAllChildren()
	p.Name, p.Size, p.CFrame = "Cloud", p.Size * (wide / p.Size.X), AWAY
	return ghost(p)
end

-- the bursts. `tied` ones fly along with him, the others stay where they were struck and the wind takes them past the lens
local function bursts()
	local R, T = FXKit.recipe, FXKit.T
	local function burst(name, tied, ...)
		local b = FXKit.burst(room, name, FXKit.layers(...))
		for _, l in if tied then b.layers else {} do
			l.e.LockedToPart = true
		end
		return b
	end
	local function down(n, color) -- a gust's feathers, as they flew off the Workshop's bar
		return T.feather and { n = n, spec = { tex = T.feather, life = NumberRange.new(0.9, 1.5), size = FXKit.seq({ 0.9, 0.7 }, 0.3), alpha = FXKit.fade(0.05, 0.1, 0.75), speed = NumberRange.new(10, 22),
			drag = 2, accel = V(0, -8, 0), spin = NumberRange.new(-220, 220), light = 0, influence = 0, color = ColorSequence.new(color) } } or nil
	end
	local feathers = T.feather and { n = 9, spec = { tex = T.feather, life = NumberRange.new(0.8, 1.3), size = FXKit.seq({ 1.5, 1.2 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.8), speed = NumberRange.new(14, 34), drag = 1.5,
		spin = NumberRange.new(-300, 300), light = 0.3, influence = 0, color = ColorSequence.new(RGB(255, 232, 140)) } } or nil
	local rush = T.streak and FXKit.emitter(ghost(Instance.new("Part")), { name = "Rush", tex = T.streak, life = NumberRange.new(0.16, 0.3), size = FXKit.seq({ 0.9, 1.6, 0.5 }, 0.3), alpha = FXKit.fade(0.1), speed = NumberRange.new(90, 150),
		spread = Vector2.zero, dir = Enum.NormalId.Back, orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(0), squash = FXKit.seq({ 2.4 }), shape = Enum.ParticleEmitterShape.Box, rate = 90 * FXKit.DeviceScale,
		color = FXKit.hot(WindTunnel.COLOR.TopSpeed), locked = true }) or nil
	if rush then
		rush.Parent.Transparency, rush.Parent.Size = 1, V(15, 7, 1)
	end
	local gold = RGB(255, 214, 60)
	local shine = burst("TunnelShine", true, R.ring(2, 17, 0.6), R.twinkles(14), R.embers(12, 22))
	return {
		Mega = burst("TunnelMega", true, R.ring(2, 17, 0.6), R.impact(6), R.twinkles(14), R.embers(12, 24), down(10, WHITE)),
		Jackpot = burst("TunnelJackpot", true, R.ring(3, 22, 0.55), R.impact(9), R.stars(16, 26), R.confetti(24, gold, WHITE, 30), R.twinkles(12), down(20, gold)),
		Aura = T.twinkle and FXKit.emitter(shine.part, { name = "Aura", tex = T.twinkle, book = "loop", life = NumberRange.new(0.7, 1.2), size = FXKit.seq({ 0.5, 1.1, 0.3 }, 0.3), alpha = FXKit.fade(0, 0.15, 0.7),
			speed = NumberRange.new(3, 9), drag = 1.2, color = FXKit.hot(UITheme.Colors.Cyan) }) or nil,
		Catch = burst("TunnelCatch", true, R.ring(0.6, 4.6, 0.2, false, 0.35), R.twinkles(3), R.embers(5, 13)),
		Hit = burst("TunnelHit", false, R.impact(11), R.cubes(16, 34, 1.5), R.smoke(5, 9), feathers),
		Puff = burst("TunnelPuff", false, R.cubes(18, 30, 1.7), R.smoke(7, 10)),
		Gate = burst("TunnelGate", false, R.ring(4, 34, 0.55), R.stars(12, 34), R.cubes(12, 38, 1.3), R.confetti(18, RGB(255, 214, 60), WHITE, 34)),
		Shine = shine,
		Rush = rush,
	}
end

-- a gate: its frame, what shuts it, its crest, the light that hangs in an open one and the price on its board
local function gate(name)
	local g = { Frame = kit("GateFrame"), L = kit("GateDoorL"), R = kit("GateDoorR"), Lock = kit("GateLock"), Crest = kit(name), Shut = 0 }
	local a0, a1, veil = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
	local post = ghost(Instance.new("Part"))
	post.Name, post.Size, post.Transparency = "GateLight", V(14, 24, 0.2), 1
	a0.Position, a1.Position = V(0, -12, 0), V(0, 12, 0)
	veil.Attachment0, veil.Attachment1, veil.Width0, veil.Width1, veil.FaceCamera, veil.Segments = a0, a1, 14, 14, true, 1
	veil.Texture, veil.TextureMode, veil.TextureLength, veil.TextureSpeed = Sets.CURTAIN, Enum.TextureMode.Stretch, 1, 0.7
	veil.LightEmission, veil.LightInfluence, veil.Transparency = 0.7, 0, NumberSequence.new(0.35)
	a0.Parent, a1.Parent, veil.Parent = post, post, post
	g.Veil, g.Post = veil, post
	local plate = ghost(Instance.new("Part"))
	plate.Name, plate.Size, plate.Transparency = "GatePrice", V(10, 3.4, 0.1), 1
	local gui = Instance.new("SurfaceGui")
	gui.Face, gui.SizingMode, gui.PixelsPerStud, gui.LightInfluence, gui.Brightness = Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.PixelsPerStud, 40, 0, 1.4
	gui.Parent = plate
	g.Icon = UITheme.icon(gui, "icon_wingpower", { Name = "Icon", Size = UDim2.fromScale(0.27, 0.8), Position = UDim2.fromScale(0.17, 0.5), ZIndex = 2 })
	g.Price = UITheme.label(gui, { Name = "Price", Text = "", Size = UDim2.fromScale(0.62, 0.84), Position = UDim2.fromScale(0.64, 0.5), Color = UITheme.Colors.Cyan, ZIndex = 2, Glow = true })
	g.Plate = plate
	return g
end

local function build()
	if place then
		return place
	end
	if not art("RingA") then
		return nil
	end
	room = Instance.new("Folder")
	room.Name = "WindTunnel"
	local p = { Rings = {}, Clouds = {}, Bank = {}, Gates = {}, Streaks = {}, Free = { Feather = {}, StormPuff = {} } }
	for i = 1, RINGS do
		p.Rings[i] = { Kit = kit(({ "RingA", "RingB", "RingC" })[(i - 1) % 3 + 1]), Kind = (i - 1) % 3 + 1, N = i }
	end
	p.House, p.Blades = kit("FanHouse"), kit("FanBlades")
	for i, n in { "W22", "W13", "W26", "W17", "W29", "W14", "W24", "W19", "W31", "W16", "W33", "W36" } do -- the last two far out, for the depth
		local wide = if i > 10 then 130 else ({ 62, 44, 70, 52 })[i % 4 + 1]
		p.Clouds[i] = { Part = cloud(n, wide), Out = if i > 10 then 210 else 52 + wide * 0.62, S = 0, X = 0, Y = 0, Turn = CFrame.new() }
	end
	local rng = Random.new(5)
	for i = 1, 5 * BANK do
		local c = cloud(string.format("W%02d", 5 + i % 8), 38)
		c.Color = WHITE:Lerp(RGB(176, 188, 255), rng:NextNumber(0.1, 0.7)) -- white ones alone melt into one white sheet before the lens
		p.Bank[i] = { Part = c, Turn = CFrame.Angles(rng:NextNumber(-0.5, 0.5), rng:NextNumber(-0.5, 0.5), rng:NextNumber(0, 6.28)) }
	end
	for i, stat in WorkshopConfig.Stats do
		p.Gates[i] = gate(CREST[stat])
	end
	local wire = ghost(Instance.new("Part"))
	wire.Name, wire.Size, wire.Transparency, wire.CFrame = "Wind", Vector3.one, 1, CFrame.new(ORIGIN)
	for i = 1, math.floor(74 * FXKit.DeviceScale) do
		local a0, a1, b = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		b.Attachment0, b.Attachment1, b.FaceCamera, b.Segments, b.LightEmission, b.LightInfluence = a0, a1, true, 1, 0.5, 0
		b.Width0, b.Width1, b.Enabled = 0.34, 0.34, false
		b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0.42), NumberSequenceKeypoint.new(1, 1) })
		a0.Parent, a1.Parent, b.Parent = wire, wire, wire
		p.Streaks[i] = { A = a0, B = a1, Beam = b, S = -1e9 }
	end
	for name, n in { Feather = 24, StormPuff = 8 } do
		for _ = 1, n do
			table.insert(p.Free[name], kit(name))
		end
	end
	p.Fx = bursts()
	place = p
	return p
end

function WindTunnel.Load()
	local a = ReplicatedStorage:WaitForChild("Assets", 60)
	local f = a and a:WaitForChild("WindTunnel", 60)
	if not f then
		return
	end
	for _, list in { f:GetDescendants(), Sets.Pictures(LOOKS[1].Sky), Sets.Pictures(LOOKS[2].Sky) } do
		FXKit.load(list)
	end
	build()
end

function WindTunnel.Ready(gear)
	local done, from = false, os.clock()
	task.spawn(function()
		FXKit.load(Sets.Pictures(LOOKS[gear].Sky))
		done = true
	end)
	while not done and os.clock() - from < 0.7 do
		task.wait()
	end
end

---------------------------------------------------------------------------------------------------- the look of a gear

local function dress(w, gear)
	local L = LOOKS[gear]
	w.Look = gear
	Sets.Look({ Sky = L.Sky, Light = L.Light, Haze = L.Haze }, 0)
	for i, r in place.Rings do
		local a = if i % 2 == 0 then L.A else L.B
		if r.Kind == 1 then
			paint(r.Kit.Tint, WHITE:Lerp(L.Haze, 0.6))
			paint(r.Kit.Tint2, a)
		else
			paint(r.Kit.Tint, a)
			paint(r.Kit.Glow, lit(WHITE:Lerp(a, 0.25)))
		end
	end
	paint(place.House.Tint, L.B)
	paint(place.House.Glow, lit(WHITE:Lerp(L.B, 0.25)))
	for _, c in place.Clouds do
		c.Part.Color = L.Haze
	end
	w.D.Rim(L.Rim)
	local nextSky = LOOKS[gear + 1]
	if nextSky and not nextSky.Ready then
		nextSky.Ready = true
		task.spawn(FXKit.load, Sets.Pictures(nextSky.Sky))
	end
end

---------------------------------------------------------------------------------------------------- his copy

local function act(w, name, seconds)
	if w.Pose ~= name then
		w.Pose = name
		w.D.Act(name, seconds, w.Add)
	end
end
local function wings(w, mode)
	if w.Wings ~= mode then
		w.Wings, w.BeatT = mode, 0
		w.D.Wings(mode)
	end
end
local function ownWings()
	local char = lp.Character
	return char and char:FindFirstChild("ConstellationWings")
end

-- a copy moves in: it gets the Workshop's effects, which hang on the real wings only while they fly
local function adopt(w, D)
	w.D, w.Real, w.Tier = D, ownWings(), tonumber(lp:GetAttribute("EquippedWingTier")) or 1
	w.Pose, w.Wings = nil, nil
	D.Cut()
	D.Face("calm")
	act(w, "flight", 0.01)
	wings(w, "beat")
	D.Rim(LOOKS[w.Look].Rim)
	local mine = D.Model:FindFirstChild("ConstellationWings")
	w.Mine, w.Scale, w.Puffs = mine, mine and mine:GetScale(), false
	if not mine then
		return
	end
	for _, d in mine:GetDescendants() do
		if string.sub(d.Name, 1, 2) == "Ws" then
			d:Destroy()
		end
	end
	local list, def = WorkshopFx.For(lp, w.Tier, FXKit.calm(State)), WingsConfig.List[w.Tier]
	if #list > 0 and def then
		WorkshopFx.Apply(D.Model, mine, list, WingMotion.Family(w.Tier), def.Colors.Trail) -- it goes with the wings
		WorkshopFx.Fly(mine, true)
		w.Puffs = table.find(list, "FlapBurst") ~= nil
	end
end

-- a copy is measured off the real one's legs, and that one floats over the pen (TrainingClient): for the moment on his own feet
local function measured(w, fn)
	local h = lp.Character and lp.Character:FindFirstChildOfClass("Humanoid")
	if not h then
		return nil
	end
	local up = h.HipHeight
	h.HipHeight = w.Hip
	local D = fn()
	h.HipHeight = up
	return D
end

-- another pair of wings was put on while he flies, or they came late: a new copy is built, gets its clothes, and takes over. A bigger
-- pair of the same wings grows on the copy itself (Bought)
local function watchWings(w, dt)
	w.Watch -= dt
	if w.Watch > 0 then
		return
	end
	w.Watch = 0.2
	if w.Fresh then
		w.Fresh = false
		local D = measured(w, FlightDouble.Take)
		if D then
			w.D.Destroy()
			adopt(w, D)
			D.Body(1 / 60)
		end
		return
	end
	local real = ownWings()
	if real and real ~= w.Real and not w.Beat then
		if w.Mine and w.Tier == (tonumber(lp:GetAttribute("EquippedWingTier")) or 1) then
			w.Real = real
		else
			measured(w, FlightDouble.Ready)
			w.Fresh, w.Watch = true, 0.35
		end
	end
end

---------------------------------------------------------------------------------------------------- what the wind brings

local function add(w, name, s, item, i)
	local k = table.remove(place.Free[name]) or kit(name)
	local it = { Kit = k, Name = name, S = s, X = item.X, Y = item.Y, I = i, Turn = w.Rng:NextNumber(0, 6) }
	put(k, CFrame.new(at(it.X, it.Y, s)), 1)
	table.insert(w.Items, it)
end
local function drop(w, i)
	local it = table.remove(w.Items, i)
	away(it.Kit)
	table.insert(place.Free[it.Name], it.Kit)
end
local function clear(w, from, till)
	for i = #w.Items, 1, -1 do
		local s = w.Items[i].S
		if s > from and s < till and not w.Items[i].Got then
			drop(w, i)
		end
	end
end

-- strings and storm clouds, set down ahead as far as he sees; none where a bank of cloud or the gates stand
local function lay(w)
	local run, wind = w.Run, Rules.WIND[w.Run.Gear]
	local g = w.Gates
	if run.Idle or w.Paused then
		local n = #w.Items
		if run.Idle and n > 0 and w.Items[n].S > w.S + 20 then -- nobody steers: what was still coming is blown off, the farthest first
			drop(w, n)
		end
		w.Head = math.max(if run.Idle then 0 else w.Head, w.S + 1.6 * wind) -- when he wakes the first string needs a moment to come
		return
	end
	local stop = if g and not g.Past then g.S - FREE else math.huge
	while w.Head < w.S + FAR do
		if w.Head > stop then
			w.Head = math.max(w.Head, g.S + 1.3 * wind)
			return
		end
		local ph = Rules.Next(run)
		for i, f in ph.Feathers do
			local s = w.Head + f.T * wind
			if s < stop then
				add(w, "Feather", s, f, i)
			end
		end
		for _, c in ph.Storms do
			local s = w.Head + c.T * wind
			if s < stop then
				add(w, "StormPuff", s, c, 0)
			end
		end
		w.Head += ph.Seconds * wind
	end
end

local function hit(w, it)
	w.HitAt, w.Spin, w.Safe = w.Clock, if it.X > w.X then 1 else -1, w.Clock + 1
	w.VAhead -= if w.Calm then 30 else 86
	w.Slow = 0.3
	w.Boost = 0
	act(w, "tumble", 0.08)
	w.D.Face("wince")
	w.D.Mark("stars")
	FXKit.play(place.Fx.Hit, CFrame.new(at((w.X + it.X) / 2, (w.Y + it.Y) / 2, it.S)), RGB(122, 98, 214), 1, w.Calm, FXKit.Global)
	State.Signals.CameraShake:Fire(0.4, 0.35)
	sfx("CloudHit", { Volume = 0.8 })
	sfx("BodyThud", { Volume = 0.55 })
	w.OnHit()
end

local function caught(w, it)
	it.Got = w.Clock
	it.DX, it.DY = it.X - w.X, it.Y - w.Y
	FXKit.play(place.Fx.Catch, CFrame.new(w.At), RGB(255, 226, 120), 1, w.Calm, FXKit.Global)
	sfx("PickupChime", { Volume = 0.34, Pitch = 0.8 * 2 ^ (SCALE[math.clamp(it.I, 1, #SCALE)] / 12) })
	if w.Puffs and w.Mine and w.Clock - w.PuffAt > 0.25 then -- the Workshop's Flap Burst: a feather is a flap
		w.PuffAt = w.Clock
		WorkshopFx.Flap(w.Mine)
		sfx("FxFlapBurst")
	end
	w.OnCatch()
end

-- every thing near him: it turns, a feather in reach comes to him, a storm cloud swells; what reaches him is judged once
local function items(w, was, now)
	local spin, reach = w.Clock * 2.4, Rules.Arm(w.SizeLevel)
	for i = #w.Items, 1, -1 do
		local it = w.Items[i]
		local left = it.S - now
		if it.Got then
			local u = (w.Clock - it.Got) / 0.16
			if u >= 1 then
				drop(w, i)
			else
				put(it.Kit, CFrame.new(w.At + V(it.DX, it.DY, 0) * (1 - u)) * CFrame.Angles(0, spin * 4, 0), 1.15 - 0.95 * u)
			end
		elseif left < -30 - GAP then
			drop(w, i)
		elseif left < 260 then
			local dx, dy = it.X - w.X, it.Y - w.Y
			local far = math.sqrt(dx * dx + dy * dy)
			local x, y, size, turn = it.X, it.Y, 1.15, nil
			if it.Name == "Feather" then
				local k = smooth(1 - left / 42) * smooth((reach + 2.3 - far) / 2.3) * 0.8
				x, y = x - dx * k, y - dy * k
				turn = CFrame.Angles(0, spin + it.Turn, 0) * CFrame.Angles(0, 0, 0.35)
			else
				local near = smooth(1 - left / 120)
				local lean = 2 * near / math.max(far, 2)
				x, y = x - dx * lean, y - dy * lean
				size = 0.8 + 0.24 * near + 0.03 * math.sin(w.Clock * 9 + it.Turn)
				turn = CFrame.Angles(0.1 * math.sin(w.Clock * 3 + it.Turn), 0.22 * math.sin(w.Clock * 2 + it.Turn), 0)
			end
			local px, py = x, y
			if left < 0 then -- past him it swings out of the way of the lens
				local ox, oy = x - (eye.X - ORIGIN.X), y - (eye.Y - ORIGIN.Y)
				local r = math.max(math.sqrt(ox * ox + oy * oy), 0.1)
				local out = math.max(9 - r, 0) / r * smooth(-left / 14)
				px, py = x + ox * out, y + oy * out
			end
			put(it.Kit, CFrame.new(at(px, py, it.S)) * turn, size)
			if left <= 0 and it.S > was and not it.Done and not w.Paused then
				it.Done = true
				if it.Name == "Feather" then
					if Rules.Caught(dx, dy, w.SizeLevel) then
						caught(w, it)
					end
				elseif w.Clock > w.Safe and Rules.Struck(x - w.X, y - w.Y) then
					hit(w, it)
				end
			end
		end
	end
end

---------------------------------------------------------------------------------------------------- the gust and its cloud

-- a bank of cloud across the whole tunnel: layers of five pieces. The first ones stand round him, so he is seen in it; the last two
-- shut the way, hide the sky that changes behind them, and are torn open where he comes through
local function layer(w, n)
	local s = w.Bank + DEEP * (n - 0.5)
	local wall = n > BANK - 2
	local torn = if wall then smooth((w.S - s + 32) / 38) else 0 -- open when he is there, so the lens sees him through it
	for k = 0, 4 do
		local c = place.Bank[5 * (n - 1) + k + 1]
		local mid = wall and k == 4
		local a, r = 2 * math.pi * k / (if wall then 4 else 5) + 0.7 * n + (if mid then math.pi / 4 else 0), if mid then 54 * torn elseif wall then 25 + 27 * torn else 37
		move(c.Part, CFrame.new(at(w.BankX + math.cos(a) * r, w.BankY + math.sin(a) * r, s + 14 * torn)) * c.Turn * CFrame.Angles(torn, 0, 0))
	end
end

local function bank(w, s)
	w.Bank, w.BankX, w.BankY, w.Laid, w.Past = s, 0.6 * w.X, 0.6 * w.Y, BANK, 0
	clear(w, s - 12, 1e9)
	w.Head = s + 120
end

-- the sky follows the wind's gear, up and down, always behind a bank of cloud
local function change(w)
	if w.Bank or w.Look == w.Run.Gear or w.Gates or w.Beat then
		return
	end
	if w.Calm then
		w.Bank = math.huge
		clear(w, w.S, 1e9)
		w.Head = w.S + 1.2 * Rules.WIND[w.Run.Gear]
		task.spawn(function()
			CloudCover.Close(0.35)
			if open == w then
				dress(w, w.Run.Gear)
				w.Bank = nil
			end
			CloudCover.Open(0.5)
		end)
	else
		bank(w, w.S + math.max(0.42 * w.Fly, 40))
	end
end

function WindTunnel.Gust(jackpot)
	local w = open
	if not w then
		return
	end
	local color = if jackpot then RGB(255, 214, 60) else UITheme.Colors.Cyan
	w.Boost = if w.Calm then 0 else 0.6
	w.Punch = if w.Calm then 0 elseif jackpot then 14 else 9
	FXKit.play(if jackpot then place.Fx.Jackpot else place.Fx.Mega, CFrame.new(w.At), color, 1, w.Calm, FXKit.Global)
	FXKit.kick(if jackpot then 1 else 0.6, 0.35, color)
	Impact.Hit(if jackpot then 1 else 0.55, color)
	sfx("LaunchWhoosh", { Volume = 0.5 })
	if jackpot then
		sfx("Fanfare", { Volume = 0.7 })
		sfx("LaunchThump", { Volume = 0.55 })
	else
		sfx("RingChime", { Volume = 0.6 })
	end
end

function WindTunnel.Heat(h)
	local aura = open and place.Fx.Aura
	if aura then
		local on = h > 0 and not open.Calm
		aura.Enabled = on
		if on then
			aura.Rate = (6 + 26 * h) * FXKit.DeviceScale
			aura.Color = FXKit.hot(UITheme.Colors.Cyan:Lerp(RGB(255, 214, 60), h))
		end
	end
end

---------------------------------------------------------------------------------------------------- the gates

local function fold(g, u) -- the shutters come out of the posts: u = 0 open .. 1 shut
	if u == g.Shut then
		return
	end
	g.Shut = u
	for _, side in { "L", "R" } do
		local k = g[side]
		local post = if side == "L" then -7 else 7
		for i, p in k.Parts do
			local off = k.Off[i]
			if u <= 0 then
				move(p, AWAY)
			else
				p.Size = V(k.Size[i].X * u, k.Size[i].Y, k.Size[i].Z)
				move(p, g.CF * (off.Rotation + V(post + (off.X - post) * u, off.Y, off.Z)))
			end
		end
	end
	if u >= 1 then
		put(g.Lock, g.CF)
	else
		away(g.Lock)
	end
end

local function hang(w, list, s)
	for i, g in place.Gates do
		local offer = list[i]
		local color, on = WindTunnel.COLOR[offer.Stat], offer.State == "open"
		g.CF, g.X, g.Shut = CFrame.new(at(LANE * (i - 2), 0, s)), LANE * (i - 2), -1
		paint(g.Frame.Tint, if on then color else color:Lerp(RGB(112, 116, 152), 0.7))
		paint(g.Frame.Glow, if on then lit(WHITE:Lerp(color, 0.8)) else RGB(70, 70, 104))
		paint(g.Crest.Tint, color)
		put(g.Frame, g.CF)
		fold(g, if on then 0 else 1)
		move(g.Post, g.CF)
		g.Veil.Enabled, g.Veil.Color = on, ColorSequence.new(WHITE:Lerp(color, 0.75))
		move(g.Plate, g.CF * CFrame.new(0, 15.9, 2.82))
		g.Icon.Visible, g.Price.Text = offer.State ~= "done", if offer.State == "done" then "" else UITheme.fmtShort(offer.Cost)
		g.Price.TextTransparency = 0
	end
end
local function crests(w)
	for i, g in place.Gates do
		put(g.Crest, g.CF * CFrame.new(0, 18.4 + 0.3 * math.sin(w.Clock * 3 + i), 0) * CFrame.Angles(0, 0.35 * math.sin(w.Clock * 1.7 + i), 0))
	end
end
local function unhang()
	for _, g in place.Gates do
		for _, k in { g.Frame, g.L, g.R, g.Lock, g.Crest } do
			away(k)
		end
		move(g.Post, AWAY)
		move(g.Plate, AWAY)
		g.Veil.Enabled = false
	end
end

function WindTunnel.Offer(list)
	local w = open
	if w and not w.Gates and not w.Beat then
		w.Want = list
	end
end

-- against shut gate g: it gives way in a burst of cloud blocks and costs him nothing but a jolt
local function bump(w, g)
	w.VAhead -= if w.Calm then 14 else 34
	w.Slow = 0.55
	FXKit.play(place.Fx.Puff, CFrame.new(at(g.X, w.Y, w.Gates.S - 2)), RGB(150, 150, 206), 1, w.Calm, FXKit.Global)
	State.Signals.CameraShake:Fire(0.16, 0.2)
	sfx("CloudHit", { Volume = 0.5 })
end

function WindTunnel.Bought(stat, level, film)
	local w = open
	local g = w and w.Gates
	if not (g and g.Asked) then
		return false
	end
	g.Asked = nil
	w.Beat = { Stat = stat, Level = level, Film = film == true, T = 0, Go = math.max(g.S - w.S, 0) + 31 }
	if stat == "WingSize" then
		w.SizeLevel = level
	end
	sfx("WhooshFast", { Volume = 0.55 })
	return true
end
function WindTunnel.Refused() -- its sound is AudioController's, as for every refusal
	local g = open and open.Gates
	if g and g.Asked then
		g.Asked, g.No = nil, open.Clock
	end
end
function WindTunnel.Dry() -- no feather comes for a while
	return open ~= nil and (open.Beat ~= nil or open.Gates ~= nil)
end
function WindTunnel.Busy()
	return open ~= nil and (open.Beat ~= nil or open.Gates ~= nil and open.Gates.Asked ~= nil)
end

-- the gates come, he picks one, the server is asked; returns the speed they allow
local function gates(w, dt, wind)
	if w.Want and not w.Gates and not (w.Bank and w.Calm) then
		local from = if w.Bank then math.max(w.Bank + 370, w.S + 330) else w.S + 330 -- he comes out of the cloud, and there they stand
		local s = (math.ceil(from / GAP) + 0.5) * GAP -- midway between two rings: nothing of it stands in one
		w.Gates, w.Want = { S = s, List = w.Want }, nil
		clear(w, s - FREE, 1e9)
		hang(w, w.Gates.List, s)
	end
	local g = w.Gates
	if not g then
		return wind
	end
	crests(w)
	local left = g.S - w.S - w.Ahead
	local pace = math.min(wind, 62 + 63 * math.clamp((left - 60) / 140, 0, 1)) -- the wind holds its breath before them: time to read three prices
	if g.Past then
		if left < -170 then
			w.Gates = nil
			unhang()
		end
		return wind
	elseif w.Run.Idle and not g.Pick then -- nobody is there to choose
		w.Gates = nil
		unhang()
		w.Head = math.min(w.Head, w.S + 1.6 * wind)
		return wind
	end
	if not g.Swell and left < 100 then
		g.Swell = true
		sfx("RiserShort", { Volume = 0.42, Land = 1.55 }) -- at that pace he is there in so many seconds
	end
	if not g.Pick and left < ASK * pace and not w.Paused then
		g.Pick = Rules.Gate(w.X)
		local offer = g.List[g.Pick]
		if offer.State == "open" then
			g.Asked = w.Clock
		end
		w.OnGate(offer)
	end
	if g.Asked then
		if w.Clock - g.Asked > ASK_MOST then
			g.Asked = nil
		end
		return math.clamp((left - 11) * 2.2, 0, 0.25 * pace)
	end
	if g.Pick and not w.Beat then
		local it = place.Gates[g.Pick]
		if g.No then -- the server's no: it shuts before him and shakes
			local t = w.Clock - g.No
			fold(it, math.min(t / 0.16, 1))
			it.Veil.Enabled = false
			if t < 0.5 then
				put(it.Frame, it.CF * CFrame.new(0.5 * math.sin(t * 60) * (1 - t / 0.5), 0, 0))
				return math.clamp((left - 11) * 2.2, 0, 0.25 * pace)
			end
		end
		if left < 5 then
			if it.Shut >= 1 then
				bump(w, it)
				fold(it, 0)
			end
			g.Past = true
		end
	end
	return pace
end

-- the moment behind the gate: speed, slow. Returns how fast he flies in it
local function beat(w, dt)
	local b, g = w.Beat, w.Gates
	b.T += dt
	local rush = if w.Calm then 0.6 else RUSH
	local t = b.T - rush
	if t < 0 then
		return b.Go / rush
	end
	local color = WindTunnel.COLOR[b.Stat]
	if not b.Lit then
		b.Lit = true
		if g then
			g.Past = true
			FXKit.play(place.Fx.Gate, CFrame.new(at(place.Gates[g.Pick].X, w.Y, g.S)), color, 1, w.Calm, FXKit.Global)
		end
		if b.Film then
			return 60
		end
		FXKit.play(place.Fx.Shine, CFrame.new(w.At), color, 1, w.Calm, FXKit.Global)
		FXKit.kick(0.5, 0.4, color)
		State.Signals.CameraShake:Fire(0.3, 0.3)
		w.D.Face("laugh")
		if b.Stat == "WingSize" then
			sfx("WingGrow", { Volume = 0.6 })
		elseif b.Stat == "TopSpeed" then
			sfx("SpeedRush", { Volume = 0.6 })
		else
			sfx("GlideShimmer", { Volume = 0.6 })
		end
		act(w, if b.Stat == "TopSpeed" then "flight" elseif b.Stat == "Glide" then "belly" else "openArms", 0.3)
		wings(w, if b.Stat == "TopSpeed" then "fold" else "open")
	end
	if b.Film then -- on through the wind until the clouds have closed
		return 60
	end
	local u = math.clamp(t / BEAT, 0, 1)
	if b.Stat == "WingSize" and w.Mine then -- they swell far over their new size and settle on it: one level alone is hard to see
		local grow = WorkshopConfig.Value("WingSize", b.Level).Scale / WorkshopConfig.Value("WingSize", b.Level - 1).Scale
		local over = if t < 0.45 then smooth(t / 0.45) else 1 - smooth((t - 0.75) / 0.7)
		local k = w.Scale * (1 + (grow - 1) * smooth(t / 0.45)) * (1 + 0.42 * over)
		if u >= 1 then
			w.Scale *= grow
			k = w.Scale
		end
		if math.abs(k - (b.K or 0)) > 0.004 or u >= 1 then
			b.K = k
			w.Mine:ScaleTo(k)
		end
	end
	w.D.Rim(LOOKS[w.Look].Rim + (1 - LOOKS[w.Look].Rim) * math.max(0, 1 - t / 0.5))
	if place.Fx.Rush then
		place.Fx.Rush.Enabled = b.Stat == "TopSpeed" and u < 0.85
	end
	if u >= 1 then
		w.Beat = nil
		w.D.Face("calm")
		act(w, "flight", 0.3)
		wings(w, "beat")
		w.Boost = if w.Calm then 0 else 0.5
		w.Head = math.max(w.Head, w.S + 1.2 * Rules.WIND[w.Run.Gear])
		return 20
	end
	return 14
end

---------------------------------------------------------------------------------------------------- the tunnel itself

local function streak(w, k, s, far)
	local a, r = w.Rng:NextNumber(0, 2 * math.pi), w.Rng:NextNumber(11, 27)
	local long = (7 + 3.2 * w.Run.Gear) * w.Rng:NextNumber(0.6, 1.2)
	k.S = s + w.Rng:NextNumber(0, far)
	local p = V(math.cos(a) * r, math.sin(a) * r, zero - k.S)
	k.A.Position, k.B.Position = p, p - V(0, 0, long)
end

-- rings, clouds, streaks and the fan: what is behind the lens goes ahead again. all = the place was set back, everything moves
local function tunnel(w, dt, all)
	w.Turn += dt * (if w.Calm then 0 else 0.1 + 0.025 * w.Run.Gear)
	for i, r in place.Rings do
		while r.N * GAP < w.S - 4 * GAP do
			r.N += RINGS
			all = true
		end
		if all or not w.Calm then
			put(r.Kit, CFrame.new(at(0, 0, r.N * GAP)) * CFrame.Angles(0, 0, r.N * 0.7 + w.Turn * (if i % 2 == 0 then 1 else -1)))
		end
	end
	for i, c in place.Clouds do
		local fresh = c.S < w.S - 190
		if fresh then
			local a = i * 2.4 + w.Rng:NextNumber(-0.5, 0.5)
			c.S += 780
			c.X, c.Y = math.cos(a) * c.Out, math.sin(a) * c.Out
			c.Turn = CFrame.Angles(0, w.Rng:NextInteger(0, 1) * math.pi, 0)
		end
		if fresh or all then
			move(c.Part, CFrame.new(at(c.X, c.Y, c.S)) * c.Turn)
		end
	end
	local on = if w.Calm then 18 else 26 + 8 * w.Run.Gear
	for i, k in place.Streaks do
		k.Beam.Enabled = i <= on * FXKit.DeviceScale
		if all == "shift" then
			k.S = -1e9
		end
		if k.S < w.S - 60 then
			streak(w, k, if k.S < w.S - 400 then w.S - 40 else w.S + 90, if k.S < w.S - 400 then 260 else 110)
		end
	end
	put(place.House, CFrame.new(at(0, 0, w.S + FAR + 6)))
	put(place.Blades, CFrame.new(at(0, 0, w.S + FAR + 6)) * CFrame.Angles(0, 0, -w.Fan))
end

---------------------------------------------------------------------------------------------------- a visit

local function lookOf(w)
	local cx, cy = w.CamX, w.CamY
	local p, look = at((0.55 + 0.45 * w.Line) * cx, 0.6 * cy + 5, w.S - 21 - 6 * w.Boost), at(0.75 * cx, 0.7 * cy + 1.5, w.S + 30)
	local b = w.Beat
	local k = if b and not w.Calm then smooth((b.T - RUSH) / 0.42) * (1 - smooth((b.T - RUSH - BEAT + 0.4) / 0.4)) else 0
	local fov = 70 + 2.4 * (w.Run.Gear - 1) + w.Punch
	if k <= 0 then
		return CFrame.lookAt(p, look) * CFrame.Angles(0, 0, if w.Calm then 0 else w.Roll * 0.1), fov
	end
	-- round him to his front quarter, on the side where the tunnel is wide; he stands left of the middle, the new level beside him
	local d = p - w.At
	local side = if w.At.X - ORIGIN.X > 4 then -1 else 1
	local a = math.atan2(d.X, d.Z)
	a += (side * 2.55 - a) * k
	local r = math.sqrt(d.X * d.X + d.Z * d.Z)
	r += ((if b.Stat == "WingSize" then 17 else 15) - r) * k
	local h = d.Y + ((if b.Stat == "TopSpeed" then -0.5 else 2) - d.Y) * k
	p = w.At + V(math.sin(a) * r, h, math.cos(a) * r)
	local cf = CFrame.lookAt(p, look:Lerp(w.At + V(0, 0.6, 0), k))
	return CFrame.lookAt(p, p + cf.LookVector * r + cf.RightVector * 4.2 * k), fov + (56 - fov) * k
end

local function view()
	return eye, lens
end

function WindTunnel.Open(o)
	if open or not build() then
		return false
	end
	zero = 0
	local w = { Run = o.Run, Hip = o.Hip, SizeLevel = o.SizeLevel or 0, Calm = o.Calm == true, OnCatch = o.OnCatch, OnHit = o.OnHit, OnGate = o.OnGate, Rng = Random.new(),
		Clock = 0, S = 0, X = 0, Y = -2, VX = 0, VY = 0, Ahead = -5, VAhead = 0, CamX = 0, CamY = -2, Line = 0, Fly = Rules.WIND[o.Run.Gear], Boost = 0.5, Slow = 1, Punch = 6,
		Roll = 0, VRoll = 0, Yaw = 0, VYaw = 0, Pitch = 0, VPitch = 0, Lean = 70, Turn = 0, Fan = 0, Safe = 0, Watch = 0, BeatT = 0, Stroke = 0, PuffAt = 0,
		Items = {}, Head = 190, Add = {}, At = at(0, -2, 0) }
	w.Look = o.Run.Gear
	adopt(w, o.Double)
	dress(w, o.Run.Gear)
	for i, r in place.Rings do
		r.N = i - 4
	end
	for i, c in place.Clouds do
		c.S = -970 + i * 65 -- tunnel() sets them down along the whole way
	end
	open = w
	tunnel(w, 0, "shift")
	flush()
	room.Parent = workspace
	w.Body = RunService.PreSimulation:Connect(function(dt)
		local k = if w.Beat then (if w.Beat.T < RUSH then 1.6 else 0.7) elseif w.Run.Idle then 0.8 elseif w.Paused then 0.7 else 1.05 + 0.13 * w.Run.Gear + 0.5 * w.Boost
		w.BeatT += dt * k
		w.D.Body(dt * k)
		local stroke = math.floor(w.BeatT * 1.35 - 0.2) -- his wings are heard on every beat
		if stroke ~= w.Stroke then
			w.Stroke = stroke
			if w.Wings == "beat" and stroke >= 0 then
				sfx("WingFlap", { Pitch = 0.92 + 0.05 * w.Run.Gear, Volume = if w.Run.Idle or w.Paused then 0.14 else 0.26 })
			end
		end
	end)
	CameraController.SetMode("Cutscene")
	CameraController.SetCutsceneShot({ Focus = Vector3.zero, Yaw = 0, Distance = 10, Height = 4, Drive = view })
	WindTunnel.Step(0, 0, -2)
	return true
end

function WindTunnel.Step(dt, aimX, aimY)
	local w = open
	if not w then
		return
	end
	dt = math.min(dt, 0.1)
	w.Clock += dt
	local run, calm = w.Run, w.Calm
	change(w)
	-- how fast
	local wind = Rules.WIND[run.Gear]
	local goal = gates(w, dt, if run.Idle then REST else wind)
	w.Boost *= math.exp(-1.7 * dt)
	w.Punch *= math.exp(-3 * dt)
	w.Slow += (1 - w.Slow) * toward(2.6, dt)
	if w.Beat then
		w.Fly = beat(w, dt)
	elseif w.Paused then
		w.Fly += (0 - w.Fly) * toward(5, dt)
	elseif w.Gates and (w.Gates.Asked or w.Gates.No) and not w.Gates.Past then
		w.Fly += (goal - w.Fly) * toward(16, dt)
	else
		w.Fly += (goal * w.Slow * (1 + w.Boost) - w.Fly) * toward(5, dt)
	end
	local was = w.S + w.Ahead
	w.S += w.Fly * dt
	-- where he is: he follows the hand, and leans into it
	local lane = w.Gates and w.Gates.Pick and not w.Gates.Past and place.Gates[w.Gates.Pick].X
	local gx, gy = lane or aimX, if lane then math.clamp(aimY, -5, 5) else aimY
	if w.Beat and w.Gates then
		gx, gy = place.Gates[w.Gates.Pick].X * 0.9, if w.Beat.Stat == "Glide" and w.Beat.T > RUSH then 4 else 0
	end
	w.X, w.VX = spring(w.X, w.VX, math.clamp(gx, -Rules.REACH, Rules.REACH), if w.Beat then 5 else HAND, 1, dt)
	w.Y, w.VY = spring(w.Y, w.VY, math.clamp(gy, -Rules.RISE, Rules.RISE), if w.Beat then 5 else HAND, 1, dt)
	w.Ahead, w.VAhead = spring(w.Ahead, w.VAhead, if calm then 0 else 9 * w.Boost, 6, 0.8, dt)
	local ux, uy = math.clamp(w.VX / 58, -1, 1), math.clamp(w.VY / 45, -1, 1)
	w.Roll, w.VRoll = spring(w.Roll, w.VRoll, -ux * (if calm then 0.3 else 0.72), 9, 0.55, dt)
	w.Yaw, w.VYaw = spring(w.Yaw, w.VYaw, -ux * 0.26, 8, 0.65, dt)
	w.Pitch, w.VPitch = spring(w.Pitch, w.VPitch, uy * 0.3, 8, 0.65, dt)
	w.CamX += (w.X - w.CamX) * toward(8, dt)
	w.CamY += (w.Y - w.CamY) * toward(8, dt)
	-- through a gate the lens goes right behind him: beside his line stands the post between two gates
	w.Line += ((if w.Gates and w.Gates.Pick and w.S - w.Gates.S < 26 then 1 else 0) - w.Line) * toward(8, dt)
	local float = if calm then 0 else 1
	w.At = at(w.X + float * 0.35 * math.sin(w.Clock * 1.3), w.Y + float * 0.3 * math.sin(w.Clock * 2.1), w.S + w.Ahead)
	if w.Fall then
		w.Fall += dt
		w.At -= V(0, 46 * float * w.Fall * w.Fall, 0)
	end
	if w.S - zero > 6000 then -- set back to the origin, where numbers are fine; nothing of it shows
		local d = w.S - zero
		zero = w.S
		w.At += V(0, 0, d)
		w.D.Cut()
		for _, it in w.Items do
			put(it.Kit, CFrame.new(at(it.X, it.Y, it.S)), it.Kit.K)
		end
		if w.Bank and not calm then
			for n = 1, BANK do
				layer(w, n)
			end
		end
		if w.Gates then
			hang(w, w.Gates.List, w.Gates.S)
		end
		tunnel(w, 0, "shift")
	end
	-- the body
	local spun = 0
	if w.HitAt then
		local t = w.Clock - w.HitAt
		if t < 0.62 then
			spun = if calm then 0 else -w.Spin * 2 * math.pi * (1 - (1 - t / 0.62) ^ 2)
		elseif t > 1 then
			w.HitAt = nil
			w.D.Face("calm")
		end
		if t > 0.42 then
			act(w, "flight", 0.28)
		end
	end
	local b = w.Beat and w.Beat.T > RUSH and w.Beat.Stat
	local lean = if w.Fall then 4 elseif b == "TopSpeed" then 78 elseif b == "Glide" then 46 elseif b then 14 elseif run.Idle or w.Paused then 42 else 55 + 26 * w.Boost
	w.Lean += (lean - w.Lean) * toward(if b then 8 else 5, dt)
	local body = CFrame.new(w.At) * CFrame.Angles(0, w.Yaw, 0) * CFrame.Angles(0, 0, w.Roll + spun) * CFrame.Angles(w.Pitch - math.rad(w.Lean), 0, 0)
	local f = if w.Wings == "beat" and not calm then math.cos(w.BeatT * 1.35 * 2 * math.pi) else 0
	BodyPose.FlightAdd(w.Add, w.Clock, w.Roll * 0.5, w.Pitch * 0.5, w.Yaw * 0.5, f, if b then 0 else 1, 0.4, body:VectorToObjectSpace(Vector3.yAxis), calm)
	eye, lens = lookOf(w)
	watchWings(w, dt)
	w.D.Put(body, eye.Position)
	-- the place
	lay(w)
	items(w, was, w.S + w.Ahead)
	w.Fan += dt * (if w.Paused then 0.4 else 1.4 + 0.5 * run.Gear) * (if calm then 0.3 else 1)
	tunnel(w, dt, nil)
	if w.Bank and not calm then
		local to = w.S - 21 - w.Bank
		if w.Laid > 0 then -- one layer a frame, the far ones first
			layer(w, w.Laid)
			w.Laid -= 1
		end
		if to > 6 and w.Look ~= run.Gear then
			dress(w, run.Gear)
		end
		for n = BANK - 1, BANK do
			local past = w.S - w.Bank - DEEP * (n - 0.5)
			if past > -32 and past < 14 then
				layer(w, n)
			end
		end
		if to > DEEP * w.Past + 45 then -- a layer behind the lens goes away
			w.Past += 1
			for k = 5 * w.Past - 4, 5 * w.Past do
				move(place.Bank[k].Part, AWAY)
			end
			if w.Past == BANK then
				w.Bank = nil
			end
		end
	end
	for _, n in { "Catch", "Shine", "Mega", "Jackpot" } do
		move(place.Fx[n].part, CFrame.new(w.At))
	end
	if place.Fx.Rush then
		move(place.Fx.Rush.Parent, CFrame.new(w.At + V(0, 0, -16)))
	end
	flush()
	-- the wind is heard: higher and louder with every gear, never at rest
	local key = if w.Paused then 0 elseif run.Idle then 1 else run.Gear + 1
	if key ~= w.Heard then
		w.Heard = key
		sfx("FallWind", { Volume = 0.07 + 0.03 * key, Pitch = 0.82 + 0.07 * key, FadeIn = 0.5, FadeOut = 0.5 })
	end
end

function WindTunnel.Pause(on)
	local w = open
	if w and w.Paused ~= on then
		w.Paused = on
		if on then
			w.Boost = 0
		else
			w.Head = math.max(w.Head, w.S + 60)
			w.Safe = w.Clock + 0.8
		end
	end
end

function WindTunnel.Drop()
	local w = open
	if w and not w.Fall then
		w.Fall, w.Paused, w.Want = 0, true, nil
		act(w, "flail", 0.14)
		wings(w, "fold")
		w.D.Face("awe")
		sfx("WhooshLow", { Volume = 0.45 })
	end
end

function WindTunnel.Middle()
	local cam = workspace.CurrentCamera
	if not open or not cam then
		return nil
	end
	local p, on = cam:WorldToScreenPoint(open.At)
	return if on then Vector2.new(p.X, p.Y) else nil
end

function WindTunnel.Auto(stat)
	local w = open
	if not w then
		return 0, 0
	end
	local g = w.Gates
	if g and not g.Past and g.S - w.S < 210 then
		for i, o in g.List do
			if o.Stat == stat or not stat and o.State == "open" then
				return LANE * (i - 2), 0
			end
		end
	end
	local best = nil
	for _, it in w.Items do
		if it.Name == (if stat == "Storm" then "StormPuff" else "Feather") and not it.Done and it.S > w.S + 6 and (not best or it.S < best.S) then
			best = it
		end
	end
	return if best then best.X else 0, if best then best.Y else 0
end

-- Studio: what a probe wants to know
function WindTunnel.Facts()
	local w = open
	if not w then
		return { Open = false }
	end
	local g = w.Gates
	return { Open = true, Moved = most, S = w.S, X = w.X, Y = w.Y, Fly = w.Fly, Gear = w.Run.Gear, Look = w.Look, Items = #w.Items, Paused = w.Paused == true, Beat = w.Beat and w.Beat.Stat or "", Left = g and not g.Past and g.S - w.S or -1,
		Asked = g ~= nil and g.Asked ~= nil, Tier = w.Tier, Wings = w.D.Model:FindFirstChild("ConstellationWings") ~= nil, Scale = w.Mine and w.Mine.Parent and w.Mine:GetScale() or 0 }
end

function WindTunnel.Close()
	local w = open
	if not w then
		return nil
	end
	open = nil
	w.Body:Disconnect()
	for i = #w.Items, 1, -1 do
		drop(w, i)
	end
	unhang()
	for _, c in place.Bank do
		move(c.Part, AWAY)
	end
	flush()
	for _, e in { place.Fx.Rush or false, place.Fx.Aura or false } do
		if e then
			e.Enabled = false
		end
	end
	sfx("FallWind", { Stop = true, FadeOut = 0.6 })
	Sets.HubLook()
	room.Parent = nil
	w.D.Cut()
	w.D.Rim(0)
	return w.D
end

return WindTunnel
