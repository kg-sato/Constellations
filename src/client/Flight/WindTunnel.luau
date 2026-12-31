--!nocheck
-- Flight/WindTunnel (2026-12-22, docs/superpowers/specs/2026-12-22-wind-tunnel-training-design.md; remade 2026-12-23, owner: "Its hard to
-- see where the coins are for the training ... Remake that whole thing", "the training mode doesnt take up enough space on the screen ...
-- rework it aswell so its easier to afk / do it mindlessly"): the place where the player trains, a valley of cloud far from the map, with
-- a sky for each gear of the wind. His own copy (Cine/FlightDouble) flies down it, the lens behind and above him; lines of coins swing from
-- one edge of the picture to the other, storm clouds beside them and, when they are asked for, the three upgrade gates. He follows the
-- lines by himself until somebody steers. Flight/TunnelRules says what comes, TrainingClient steers, sends the flaps and hears the
-- server, UI/TunnelUI is the screen.
--   Load()                 in the background: the models and the first skies
--   Ready(gear)            yields until the pictures of that gear's sky are there, 0.7 s at the most
--   Open(o) -> boolean     o = { Run (TunnelRules), Double (a FlightDouble), Hip (his own HipHeight), SizeLevel, Calm, OnCatch(), OnHit(),
--                          OnGate(offer) }
--   Step(dt, x?)           once a frame before the camera; x = where he is steered to, studs from the middle (Aim Assist, a setting, pulls
--                          him the last studs: TunnelRules.Help); nil = by himself
--   X()                    where he is, studs from the middle: steering begins there
--   Gust(jackpot)          the bar was full: he shoots ahead through a bank of cloud, and behind it lies the sky of the wind's new gear
--   Offer(list)            the gates of TunnelRules.Offer come; just before him OnGate(the one he flies at), and time all but stops
--   Prices(list, any)      what the three cost now, after every buy: the gates that stand say it too, and if none of them would open any
--                          more they sink back into the clouds
--   Bought(stat, level, film?) -> seconds   the server's yes, to a gate or to a card: through the gate, if one waits for it, and it shows
--                          on him after so many seconds (film = not on him: a film comes). Refused(stat) = its no: the gate shuts
--   Heat(h)                0 .. 1 = how far the row's Lift is up: sparks stream off him, more and more golden
--   Pause(on)              the wind holds its breath: nothing comes, nothing hits (a window is open over the valley)
--   Middle() -> Vector2?   where he is on the screen
--   Auto(stat?) -> x       Studio: where to steer for the next coin, for that stat's gate or into the next storm cloud ("Storm")
--   Drop()                 he lets go of the wind and falls out of the picture (while the clouds close over it)
--   Room(top)              the screen's foot begins at this share of its height: he is over it
--   Close() -> Double      no part, no connection and no light of it stays
-- He really flies: the place stands still, the lens and the copy move through it and what is behind them is set down again ahead. So the
-- wings' ribbons, the wind's streaks and the sparks stream past by themselves and only a few parts move in a frame.
-- 2026-12-31 (owner, after the pick: "Also do the same type of improvements you just did in the other sections and improve the training section too"): the
-- pick's light. The sun stands low at the end of the valley, behind everything: what is near lies in shade, what is far in the light (tone), rays and low
-- banks of mist come out of it (air), and only the coins are gold. While nobody steers the lens comes nearer and lower and drifts about him (Film).
local Lighting = game:GetService("Lighting")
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
local CloudCover = require(Client:WaitForChild("UI"):WaitForChild("CloudCover"))
local Impact = require(Client:WaitForChild("UI"):WaitForChild("Impact"))

local WindTunnel = {}

local V, RGB = Vector3.new, Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local lp = Players.LocalPlayer

local ORIGIN = V(-12000, 3000, 12000)
local AWAY = CFrame.new(ORIGIN + V(0, -2500, 0)) -- where a part waits that is not wanted now
local FAR, BACK = 480, 190 -- how far ahead things are set down, and how far behind they stay: behind a gate the lens looks back
local SEEN = 7 -- seconds of coins that hang ahead: the next line is read while this one runs out
local HOOP = 102 -- studs between two rings
local SIDE, FLOOR = 34, -15 -- where the banks begin, just outside the picture at his distance; the top of the sea of cloud
local TILE = 60 -- a piece of the floor is so long (tools/art/wind_set.py, Floor)
local LANE = Rules.LANE -- the gates' middles
local COIN, HALO = 6, 18 -- studs across: a coin, and the light behind it, whose middle half is what one sees
local SMALL = 0.5 -- of its size when it reaches him
local BANK, DEEP = 5, 18 -- the layers of a gust's cloud, and the studs of each
local FREE = 70 -- studs before the gates in which nothing comes: there he reads and chooses
local RISE = 170 -- studs before him at which the gates rise out of the clouds: near enough to read them at once
local SHEET = V(10, 16.6, 0.1) -- the light in a gate's opening (tools/art/wind_set.py, frame)
local HAND = 11 -- how fast he follows the hand (1/s)
local ASK = 0.35 -- seconds before a gate at which it is bought
local ASK_MOST = 2 -- and how long he waits for the answer
local RUSH = 0.3 -- through the gate
local CHEER = 1.5 -- seconds an upgrade shows on him
local SCALE = { 0, 2, 4, 7, 9, 12, 14, 16, 19, 21 } -- the notes of a line, in semitones
local FACE = CFrame.Angles(-0.25, 0, 0) -- a coin leans back to the lens above it

WindTunnel.COLOR = { Wings = RGB(255, 197, 46), WingSize = RGB(255, 197, 46), TopSpeed = RGB(188, 104, 255), Glide = RGB(63, 178, 255) }
local GO = RGB(112, 222, 34) -- an open gate: green as every button that can be pressed
local GATE = { Wings = "GateSize", WingSize = "GateSize", TopSpeed = "GateSpeed", Glide = "GateGlide" }

-- a gear of the wind: its sky (Cine/Sets), its light, the colour of its far clouds, of its banks and floor (over their white picture) and of its rings. All of it is darker or cooler than the
-- coins: gold is what he is after. The first three banks are deeper than they look: any lighter and the sun burns their tops out to plain white (2026-12-23)
local function light(clock, bright, ambient, outdoor, haze, decay, density)
	return { ClockTime = clock, Brightness = bright, ExposureCompensation = 0, FogEnd = 9000, Ambient = ambient, OutdoorAmbient = outdoor, AtmosphereDensity = density or 0.24, AtmosphereColor = haze, AtmosphereDecay = decay }
end
local LOOKS = {
	{ Sky = 1, Cloud = RGB(172, 206, 255), Bank = RGB(162, 176, 224), Ring = RGB(92, 190, 255), Rim = 0, Light = light(13.5, 2.3, RGB(120, 130, 156), RGB(166, 178, 204), RGB(200, 228, 255), RGB(120, 170, 230)) },
	{ Sky = 2, Cloud = RGB(226, 178, 246), Bank = RGB(195, 167, 222), Ring = RGB(255, 122, 206), Rim = 0, Light = light(14.2, 2, RGB(132, 118, 150), RGB(172, 156, 190), RGB(255, 215, 240), RGB(190, 160, 255)) },
	{ Sky = 11, Cloud = RGB(150, 200, 222), Bank = RGB(116, 180, 208), Ring = RGB(56, 186, 206), Rim = 0, Light = light(14.6, 2.2, RGB(150, 136, 120), RGB(190, 176, 152), RGB(255, 232, 190), RGB(255, 200, 120)) },
	{ Sky = 3, Cloud = RGB(140, 152, 236), Bank = RGB(160, 172, 246), Ring = RGB(94, 226, 255), Rim = 0.45, Light = light(14.6, 2.1, RGB(130, 126, 150), RGB(160, 156, 184), RGB(130, 150, 190), RGB(70, 90, 140)) }, -- a white light: a blue one makes gold brown
	{ Sky = 7, Cloud = RGB(206, 104, 128), Bank = RGB(240, 150, 160), Ring = RGB(255, 96, 84), Rim = 0.25, Light = light(15.2, 2.2, RGB(156, 122, 112), RGB(188, 146, 126), RGB(255, 140, 100), RGB(140, 40, 30)) },
	{ Sky = 6, Cloud = RGB(170, 132, 240), Bank = RGB(204, 172, 255), Ring = RGB(255, 132, 226), Rim = 0.45, Light = light(14.6, 2.1, RGB(146, 124, 160), RGB(172, 150, 186), RGB(150, 80, 200), RGB(80, 30, 140)) },
}

local NEAR_TONE, FAR_TONE, TONE_FROM, TONE_TO, TONES = 0.5, 1.12, -10, 330, 7 -- how deep the valley is right before the lens and at its end, and in how many steps
local FILM_AFTER, FILM_BACK, FILM_UP, FILM_SIDE = 4, 0.74, 0.5, 5 -- seconds without a hand; the lens's distance and height then, and how far it drifts to each side

local open = nil -- the visit that runs
local place = nil -- everything the place is made of, built once and kept for the next visit
local room = nil -- the folder it hangs in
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

-- a model of Assets.WindTunnel as loose parts round its origin; kit.Tint and .Glow are the parts the game colours, .Box is its size
local function kit(name)
	local src = art(name)
	local k = { Parts = {}, Off = {}, Size = {}, Skins = {}, K = 1, Box = src:GetExtentsSize() }
	local pivot = src:GetPivot()
	for _, d in src:GetDescendants() do
		if d:IsA("BasePart") then
			local p = d:Clone()
			p.CFrame = AWAY
			ghost(p)
			table.insert(k.Parts, p)
			table.insert(k.Skins, p:FindFirstChildOfClass("SurfaceAppearance")) -- its light is in its picture, the game sets the colour of that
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
-- a Neon part comes out far brighter than its colour, a light one as plain white (measured 2026-12-22): the colour that shows as `c`
local function lit(c)
	return Color3.new(0.19 + 0.36 * c.R, 0.19 + 0.36 * c.G, 0.19 + 0.36 * c.B)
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
	local function down(n, color) -- a gust's feathers, off his wings
		return T.feather and { n = n, spec = { tex = T.feather, life = NumberRange.new(0.9, 1.5), size = FXKit.seq({ 0.9, 0.7 }, 0.3), alpha = FXKit.fade(0.05, 0.1, 0.75), speed = NumberRange.new(10, 22),
			drag = 2, accel = V(0, -8, 0), spin = NumberRange.new(-220, 220), light = 0, influence = 0, color = ColorSequence.new(color) } } or nil
	end
	local feathers = T.feather and { n = 9, spec = { tex = T.feather, life = NumberRange.new(0.8, 1.3), size = FXKit.seq({ 1.5, 1.2 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.8), speed = NumberRange.new(14, 34), drag = 1.5,
		spin = NumberRange.new(-300, 300), light = 0, influence = 0, color = ColorSequence.new(WHITE) } } or nil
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

-- a coin with the soft light behind it, which still shows where the coin itself is a speck
local function coin()
	local k = kit("Coin")
	local a0, a1, halo = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
	a0.Position, a1.Position = V(0, -HALO / 2, 0), V(0, HALO / 2, 0)
	halo.Attachment0, halo.Attachment1, halo.Width0, halo.Width1, halo.FaceCamera, halo.Segments = a0, a1, HALO, HALO, true, 1
	halo.Texture, halo.TextureMode, halo.TextureLength, halo.TextureSpeed = FXKit.T.glow or "", Enum.TextureMode.Stretch, 1, 0
	halo.Color, halo.LightEmission, halo.LightInfluence, halo.Transparency, halo.ZOffset = ColorSequence.new(RGB(255, 186, 30)), 0.3, 0, NumberSequence.new(0.52), -3
	a0.Parent, a1.Parent, halo.Parent = k.Parts[1], k.Parts[1], k.Parts[1]
	k.Halo, k.Unit, k.Shine = halo, COIN / k.Box.X, HALO
	return k
end
-- the light of a coin that comes to him shrinks with it: whole ones would drown him in yellow
local function shine(k, size)
	if math.abs(size - k.Shine) > 0.3 then
		k.Shine = size
		k.Halo.Width0, k.Halo.Width1 = size, size
		k.Halo.Attachment0.Position, k.Halo.Attachment1.Position = V(0, -size / 2, 0), V(0, size / 2, 0)
	end
end

-- a gate: the model, the sheet of light in its opening with the words on it, and the padlock that hangs in a shut one
local function gate(stat)
	local g = { Kit = kit(GATE[stat]), Lock = kit("GateLock") }
	g.Lock.Unit = 7.4 / g.Lock.Box.Y
	local sheet = ghost(Instance.new("Part"))
	sheet.Name, sheet.Size, sheet.Transparency, sheet.CFrame = "GateSheet", SHEET, 1, AWAY -- else it stands in the middle of the island until the first training
	local a0, a1, veil = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
	a0.Position, a1.Position = V(0, -SHEET.Y / 2, -0.4), V(0, SHEET.Y / 2, -0.4)
	veil.Attachment0, veil.Attachment1, veil.Width0, veil.Width1, veil.FaceCamera, veil.Segments = a0, a1, SHEET.X, SHEET.X, true, 1
	veil.Texture, veil.TextureMode, veil.TextureLength, veil.TextureSpeed = Sets.CURTAIN, Enum.TextureMode.Stretch, 1, 0.7
	veil.LightEmission, veil.LightInfluence, veil.Transparency = 0.7, 0, NumberSequence.new(0.5)
	a0.Parent, a1.Parent, veil.Parent = sheet, sheet, sheet
	local gui = Instance.new("SurfaceGui") -- letters are 100 pixels high at the most, so a stud gets no more than 22
	gui.Face, gui.SizingMode, gui.PixelsPerStud, gui.LightInfluence, gui.Brightness = Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.PixelsPerStud, 22, 0, 1.25
	gui.Parent = sheet
	local pane = UITheme.frame(gui, { Name = "Pane", Color = WHITE, Size = UDim2.fromScale(0.96, 0.97), ZIndex = 1 })
	g.Fill = UITheme.gradient(pane, { WHITE, WHITE }, 90)
	g.Fill.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(0.5, 0.42), NumberSequenceKeypoint.new(1, 0.15) })
	g.Edge = Instance.new("UIStroke")
	g.Edge.Thickness, g.Edge.ApplyStrokeMode, g.Edge.Transparency = 5, Enum.ApplyStrokeMode.Border, 0.1
	g.Edge.Parent = pane
	local function words(n)
		return UITheme.label(gui, { Name = n, Text = "", Size = UDim2.fromScale(0.94, 0.19), ZIndex = 3, Glow = true })
	end
	g.Name1, g.Name2, g.Price = words("Name"), words("Name2"), words("Price")
	local sign = Instance.new("ImageLabel")
	sign.Name, sign.BackgroundTransparency, sign.ScaleType, sign.ZIndex, sign.Visible = "Sign", 1, Enum.ScaleType.Fit, 3, false
	sign.AnchorPoint, sign.Position, sign.Size, sign.Parent = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.23), UDim2.fromScale(0.72, 0.4), gui
	g.Sign = sign
	g.Icons = {}
	for state, icon in { open = "icon_wingpower", tier = "icon_wings" } do
		g.Icons[state] = UITheme.icon(gui, icon, { Name = "Icon", Size = UDim2.fromScale(0.28, 0.18), ZIndex = 3 })
	end
	g.Sheet, g.Gui, g.Veil = sheet, gui, veil
	return g
end

-- what his copy does and what its wings do, each begun once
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

local function build()
	if place then
		return place
	end
	if not art("GateLock") then
		return nil
	end
	room = Instance.new("Folder")
	room.Name = "WindTunnel"
	room.Parent = workspace -- for good, far from the hub: shapes and pictures of parts that come into the world again take two seconds to show (filmed 2026-12-23)
	local p = { Banks = {}, Floor = {}, Isles = {}, Rings = {}, Clouds = {}, Gust = {}, Gates = {}, Streaks = {}, Shards = {}, ShardSize = {}, Ties = {}, Free = { Coin = {}, StormPuff = {} } }
	local step = 56
	local rows = math.ceil((BACK + FAR + 40) / step)
	for i = 1, 2 * rows do -- the banks, left and right in turn
		p.Banks[i] = { Kit = kit(({ "BankA", "BankB", "BankC" })[(i * 5 // 3) % 3 + 1]), Side = if i % 2 == 0 then 1 else -1, N = (i - 1) // 2, Out = (i * 7 % 5) * 1.6 }
	end
	p.Row, p.Rows = step, rows
	p.Tiles = 2 * math.ceil((BACK + FAR + 2 * TILE) / TILE / 2) -- an even number: the two kinds always lie in turn, each is lit beside the other
	for i = 1, p.Tiles do
		p.Floor[i] = { Kit = kit(if i % 2 == 0 then "FloorB" else "FloorA"), N = i - 1 }
	end
	for i, n in { "IsleTemple", "IslePegasus", "IsleTree", "IsleRuin", "IsleArch", "IsleTree", "IsleRuin" } do -- an odd number: each comes back on the other side
		p.Isles[i] = { Kit = kit(n), N = i, High = ({ 0, 3, 8, 1, -1, 4, 5 })[i] }
	end
	for i = 1, 6 do
		p.Rings[i] = { Kit = kit("Ring"), N = i }
	end
	for i = 1, 12 do -- behind the banks, for the depth
		p.Clouds[i] = { Kit = kit(if i % 4 < 2 then "TowerA" else "TowerB"), K = ({ 0.95, 0.7, 1.15, 0.8 })[i % 4 + 1], S = 0, X = 0, Y = 0, Turn = CFrame.new() }
	end
	local rng = Random.new(5)
	for i = 1, 5 * BANK do
		-- white ones alone melt into one white sheet before the lens; their light comes from above, so they are turned round but hardly tilted
		p.Gust[i] = { Kit = kit("Puff"), Shade = WHITE:Lerp(RGB(176, 188, 255), rng:NextNumber(0, 0.6)), Turn = CFrame.Angles(0, rng:NextNumber(0, 6.28), 0) * CFrame.Angles(rng:NextNumber(-0.3, 0.3), 0, rng:NextNumber(-0.3, 0.3)) }
	end
	for i, stat in WorkshopConfig.Offers do
		p.Gates[i] = gate(stat)
	end
	for i = 1, 15 do -- a sheet of light in pieces
		local s = ghost(Instance.new("Part"))
		s.Name, s.Size, s.Material, s.CFrame, s.Transparency = "Shard", V(rng:NextNumber(2.4, 4.2), rng:NextNumber(2.4, 4), 0.2), Enum.Material.Neon, AWAY, 1
		p.Shards[i], p.ShardSize[i] = s, s.Size
	end
	local wire = ghost(Instance.new("Part"))
	wire.Name, wire.Size, wire.Transparency, wire.CFrame = "Wind", Vector3.one, 1, CFrame.new(ORIGIN)
	p.Wire = wire
	for i = 1, math.floor(74 * FXKit.DeviceScale) do
		local a0, a1, b = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		b.Attachment0, b.Attachment1, b.FaceCamera, b.Segments, b.LightEmission, b.LightInfluence = a0, a1, true, 1, 0.5, 0
		b.Width0, b.Width1, b.Enabled = 0.2, 0.2, false -- thin and solid in the middle
		b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0), NumberSequenceKeypoint.new(1, 1) })
		a0.Parent, a1.Parent, b.Parent = wire, wire, wire
		p.Streaks[i] = { A = a0, B = a1, Beam = b, S = -1e9 }
	end
	-- the warm light at the far end
	local sun = ghost(Instance.new("Part"))
	sun.Name, sun.Size, sun.Transparency, sun.CFrame = "FarLight", Vector3.one, 1, AWAY
	local a0, a1, glow = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
	a0.Position, a1.Position = V(0, -170, 0), V(0, 170, 0)
	glow.Attachment0, glow.Attachment1, glow.Width0, glow.Width1, glow.FaceCamera, glow.Segments = a0, a1, 340, 340, true, 1
	glow.Texture, glow.TextureMode, glow.TextureLength, glow.TextureSpeed = FXKit.T.glow or "", Enum.TextureMode.Stretch, 1, 0
	glow.Color, glow.LightEmission, glow.LightInfluence, glow.Transparency = ColorSequence.new(RGB(255, 222, 168)), 0.8, 0, NumberSequence.new(0.2)
	a0.Parent, a1.Parent, glow.Parent = sun, sun, sun
	p.Sun, p.Glow = sun, glow
	-- rays out of it over the valley, and low banks of mist between him and it: they go along with it
	local function spot(at)
		local a = Instance.new("Attachment")
		a.Position, a.Parent = at, sun
		return a
	end
	local function air(tex, a, b, w0, w1, stretch, segments)
		local x = Instance.new("Beam")
		x.Attachment0, x.Attachment1, x.Width0, x.Width1, x.FaceCamera, x.Segments = spot(a), spot(b), w0, w1, true, segments
		x.Texture, x.LightInfluence = FXKit.tex(tex) or "", 0
		x.TextureMode, x.TextureLength, x.TextureSpeed = if stretch then Enum.TextureMode.Stretch else Enum.TextureMode.Static, if stretch then 1 else 240, 0
		x.Enabled = x.Texture ~= "" -- (a Beam without a picture is a solid sheet)
		x.Parent = sun
		return x
	end
	p.Rays, p.Mist = {}, {}
	for i, r in { { -64, 62, 330, 0.62 }, { 58, 74, 360, 0.55 }, { -14, 96, 300, 0.7 } } do
		local x = air("vfx_shafts", V(r[1] * 0.12, 26, 4), V(r[1], r[2], r[3]), 20, 150, true, 10)
		x.LightEmission, x.Transparency = 0.8, FXKit.seqT({ 0, 1, 0.16, r[4], 0.65, r[4] + 0.12, 1, 1 })
		p.Rays[i] = x
	end
	for i, m in { { 330, 30, 0.4 }, { 250, 24, 0.5 }, { 165, 18, 0.62 } } do -- how far before him, how high, how thin
		local z = FAR + 60 - m[1]
		local x = air("vfx_fog", V(-90, FLOOR - 20 + m[2] / 3, z), V(90, FLOOR - 20 + m[2] / 3, z), m[2], m[2], false, 8)
		x.TextureSpeed, x.LightEmission, x.Transparency = (if i % 2 == 0 then -1 else 1) * 0.04, 0.12, FXKit.seqT({ 0, 1, 0.2, m[3], 0.8, m[3], 1, 1 })
		p.Mist[i] = x
	end
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Name, grade.Contrast, grade.Saturation, grade.Brightness = "TunnelGrade", 0.14, 0.1, 0.01
	p.Grade = grade
	local lamp = Instance.new("PointLight") -- the sun is before him: this keeps his wings' colours
	lamp.Name, lamp.Color, lamp.Range, lamp.Brightness, lamp.Shadows = "TunnelLamp", RGB(255, 244, 226), 20, 0.45, false
	p.Lamp = lamp
	for _ = 1, 30 do
		table.insert(p.Free.Coin, coin())
	end
	for _ = 1, 4 do
		table.insert(p.Free.StormPuff, kit("StormPuff"))
	end
	p.Fx = bursts()
	p.Lamp.Parent = p.Fx.Shine.part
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

-- how deep something is that stands `ahead` studs before him: near things are dark shapes, the end of the valley lies in the light
local function tone(b, color, ahead)
	local q = math.floor(smooth((ahead - TONE_FROM) / (TONE_TO - TONE_FROM)) * TONES + 0.5)
	if q == b.Q then
		return
	end
	b.Q = q
	local k = NEAR_TONE + (FAR_TONE - NEAR_TONE) * q / TONES
	local c = Color3.new(math.min(color.R * k, 1), math.min(color.G * k, 1), math.min(color.B * (k + 0.12 * (1 - q / TONES)), 1)) -- the shade is a little bluer
	for _, skin in b.Kit.Skins do
		skin.Color = c
	end
end

-- the light of a gear with the sun low before him (Open sets where it stands): deep shade, bright edges
local function staged(l)
	local t = table.clone(l)
	t.ClockTime, t.Brightness, t.AtmosphereDensity = 12.5, l.Brightness * 1.3, 0.3
	t.Ambient, t.OutdoorAmbient = l.Ambient:Lerp(Color3.new(), 0.3), l.OutdoorAmbient:Lerp(Color3.new(), 0.28)
	return t
end

local function dress(w, gear)
	local L = LOOKS[gear]
	w.Look = gear
	Sets.Look({ Sky = L.Sky, Light = staged(L.Light), Haze = L.Cloud }, 0)
	place.Grade.TintColor = WHITE:Lerp(L.Ring, 0.1)
	local warm = RGB(255, 222, 168):Lerp(L.Light.AtmosphereColor, 0.35)
	place.Glow.Color = ColorSequence.new(warm)
	for _, x in place.Rays do
		x.Color = ColorSequence.new(warm)
	end
	for _, x in place.Mist do
		x.Color = ColorSequence.new(L.Bank:Lerp(L.Light.AtmosphereColor, 0.55))
	end
	for _, list in { place.Banks, place.Floor, place.Rings } do
		for _, b in list do
			b.Q = nil -- valley() gives them their tone
		end
	end
	for _, r in place.Rings do
		r.Kit.Glow.Color = lit(WHITE:Lerp(L.Ring, 0.75))
	end
	for _, c in place.Clouds do
		c.Kit.Skins[1].Color = L.Bank:Lerp(L.Cloud, 0.55)
	end
	for _, c in place.Gust do
		c.Kit.Skins[1].Color = L.Bank:Lerp(WHITE, 0.45):Lerp(c.Shade, 0.5)
	end
	w.D.Rim(L.Rim)
	local nextSky = LOOKS[gear + 1]
	if nextSky and not nextSky.Ready then
		nextSky.Ready = true
		task.spawn(FXKit.load, Sets.Pictures(nextSky.Sky))
	end
end

---------------------------------------------------------------------------------------------------- his copy

local function ownWings()
	local char = lp.Character
	return char and char:FindFirstChild("ConstellationWings")
end

-- an upgrade shows on him while he flies on: he hangs on open wings that swell far over their new size and settle on it (one level alone is
-- hard to see), and the wind streams past him
local function settle(w) -- it is over, or the next one comes, or he leaves
	local c = w.Cheer
	if not c then
		return
	end
	w.Cheer = nil
	if c.Grow and w.Mine then
		w.Scale *= c.Grow
		w.Mine:ScaleTo(w.Scale)
	end
	if place.Fx.Rush then
		place.Fx.Rush.Enabled = false
	end
	w.D.Rim(LOOKS[w.Look].Rim)
	if c.T > 0 and not w.Fall then
		w.D.Face("calm")
		wings(w, "beat")
	end
end
local function cheer(w, dt)
	local c = w.Cheer
	if not c then
		return
	end
	local was = c.T
	c.T += dt
	local t, rim = c.T, LOOKS[w.Look].Rim
	if t < 0 then
		return -- not through the gate yet
	elseif was <= 0 then
		FXKit.play(place.Fx.Shine, CFrame.new(w.At), c.Color, 1, w.Calm, FXKit.Global)
		FXKit.kick(0.5, 0.4, c.Color)
		sfx("WingGrow", { Volume = 0.6 })
		w.D.Face("laugh")
		w.Boost, w.Punch = if w.Calm then 0 else 1.5, if w.Calm then 0 else 9 -- he feels it: two seconds of rush (0.6 until 2026-12-31)
		wings(w, "open")
	end
	if t >= CHEER then
		settle(w)
		return
	end
	if c.Grow and w.Mine then
		local k = w.Scale * (1 + (c.Grow - 1) * smooth(t / 0.45)) * (if w.Calm then 1 else 1 + 0.42 * (if t < 0.45 then smooth(t / 0.45) else 1 - smooth((t - 0.75) / 0.7)))
		if math.abs(k - (c.K or 0)) > 0.004 then
			c.K = k
			w.Mine:ScaleTo(k)
		end
	end
	if place.Fx.Rush then
		place.Fx.Rush.Enabled = t < 0.85 * CHEER
	end
	w.D.Rim(rim + (1 - rim) * math.max(0, 1 - t / 0.5))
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
			settle(w)
			w.D.Destroy()
			adopt(w, D)
			D.Body(1 / 60)
		end
		return
	end
	local real = ownWings()
	if real and real ~= w.Real then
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
	local it = { Kit = table.remove(place.Free[name]) or (if name == "Coin" then coin() else kit(name)), Name = name, S = s, X = item.X, Y = item.Y, I = i, Turn = w.Rng:NextNumber(0, 6), Born = w.Clock + 0.04 * i }
	if it.Kit.Halo then
		it.Kit.Halo.Enabled = true
		shine(it.Kit, HALO)
	end
	put(it.Kit, CFrame.new(at(it.X, it.Y, s)), 0.01)
	table.insert(w.Items, it)
	return it
end
-- the light that runs through a line, from coin a to coin b: it shows where the line goes
local function tie(t)
	t.A.Position, t.B.Position = V(t.From.X, t.From.Y, zero - t.From.S), V(t.To.X, t.To.Y, zero - t.To.S)
end
local function bind(a, b)
	local t = table.remove(place.Ties)
	if not t then
		t = { A = Instance.new("Attachment"), B = Instance.new("Attachment"), Beam = Instance.new("Beam") }
		local r = t.Beam
		r.Attachment0, r.Attachment1, r.FaceCamera, r.Segments, r.Width0, r.Width1 = t.A, t.B, true, 1, 0.7, 0.7
		r.Color, r.LightEmission, r.LightInfluence, r.Transparency, r.ZOffset = ColorSequence.new(RGB(255, 232, 150)), 0.5, 0, NumberSequence.new(0), -1
		t.A.Parent, t.B.Parent, r.Parent = place.Wire, place.Wire, place.Wire
	end
	t.From, t.To, b.Tie = a, b, t
	tie(t)
	t.Beam.Enabled = true
end
local function drop(w, i)
	local it = table.remove(w.Items, i)
	away(it.Kit)
	if it.Kit.Halo then
		it.Kit.Halo.Enabled = false
	end
	if it.Tie then
		it.Tie.Beam.Enabled = false
		it.Tie.From, it.Tie.To = nil, nil
		table.insert(place.Ties, it.Tie)
	end
	table.insert(place.Free[it.Name], it.Kit)
end
local function clear(w, from, till)
	for i = #w.Items, 1, -1 do
		local s = w.Items[i].S
		if s > from and s < till and not w.Items[i].Got then
			drop(w, i)
		end
	end
	for i = #w.Way, 1, -1 do
		if w.Way[i].S > from and w.Way[i].S < till then
			table.remove(w.Way, i)
		end
	end
end

-- where the lines lead at place s: x and y between the two coins there, and from the last one to a gate. He follows it by himself, and his
-- height always does
local function way(w, s)
	local list = w.Way
	while list[2] and list[2].S < w.S - 10 do
		table.remove(list, 1)
	end
	local a = nil
	for _, b in list do
		if b.S >= s then
			if not a then
				return b.X, b.Y
			end
			local u = (s - a.S) / math.max(b.S - a.S, 0.1)
			return a.X + (b.X - a.X) * u, a.Y + (b.Y - a.Y) * u
		end
		a = b
	end
	return if a then a.X else w.X, if a then a.Y else 0
end

-- lines and storm clouds, set down ahead as far as he sees; none where a gust's cloud or the gates stand
local function lay(w)
	local run, wind = w.Run, Rules.Wind(w.Run)
	local g = w.Gates
	if w.Paused then
		w.Head = math.max(w.Head, w.S + 1.6 * wind) -- when it goes on the first line needs a moment to come
		return
	end
	local stop = if g and not g.Past and not g.Down then g.S - FREE else math.huge
	while w.Head < w.S + math.min(FAR, SEEN * wind) do
		if w.Head > stop then
			w.Head = math.max(w.Head, g.S + 1.3 * wind)
			return
		end
		local ph, last = Rules.Next(run), nil
		for i, c in ph.Coins do
			local s = w.Head + c.T * wind
			if s < stop then
				local it = add(w, "Coin", s, c, i)
				if last then
					bind(last, it)
				end
				last = it
				table.insert(w.Way, it)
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
	it.DX, it.DY = 0.15 * (it.X - w.X), 0.15 * (it.Y - w.Y) -- it was drawn to him already
	FXKit.play(place.Fx.Catch, CFrame.new(w.At), RGB(255, 226, 120), 1, w.Calm, FXKit.Global)
	sfx("TrainNote", { Pitch = 2 ^ (SCALE[math.clamp(it.I, 1, #SCALE)] / 12) })
	if w.Puffs and w.Mine and w.Clock - w.PuffAt > 0.25 then -- the Workshop's Flap Burst: a coin is a flap
		w.PuffAt = w.Clock
		WorkshopFx.Flap(w.Mine)
		sfx("FxFlapBurst")
	end
	w.OnCatch()
end

-- every thing near him: it turns, a coin in reach comes to him, a storm cloud swells; what reaches him is judged once
local function items(w, was, now)
	local reach = Rules.Arm(w.SizeLevel, w.Aid)
	for i = #w.Items, 1, -1 do
		local it = w.Items[i]
		local left, age = it.S - now, w.Clock - it.Born
		local unit = it.Kit.Unit or 1
		if it.Got then -- it pops on him; its picture flies on into the bar (UI/TunnelUI)
			local u = (w.Clock - it.Got) / 0.12
			if u >= 1 then
				drop(w, i)
			else
				put(it.Kit, CFrame.new(w.At + V(it.DX, it.DY, 0) * (1 - u) - V(0, 0, 3)) * FACE * CFrame.Angles(0, it.Turn + 6 * u, 0), unit * SMALL * (1 - 0.9 * u))
			end
		elseif left < -60 then
			drop(w, i)
		elseif it.Name == "Coin" then
			if left < 280 or age < 0.4 then
				local dx = it.X - w.X
				local k = smooth(1 - left / 42) * smooth((reach + 3 - math.abs(dx)) / 3) * 0.85
				it.Turn = if w.Calm then 0 else w.Clock * 2.6 - it.S * 0.03 -- they turn together, in a wave down the line
				local near = if left > 0 then smooth(1 - left / 34) * smooth((reach + 3 - math.abs(dx)) / 3) else 0 -- drawn to him it grows small: a whole one would hide him
				local stay = 1 - smooth(-left / 16) -- one he missed shrinks away behind him: right before the lens it would hide the way
				put(it.Kit, CFrame.new(at(it.X - dx * k, it.Y + (w.Y - it.Y) * k, it.S)) * FACE * CFrame.Angles(0, it.Turn, 0), unit * (1 - (1 - SMALL) * near) * math.max(smooth(age / 0.3) * stay, 0.01))
				shine(it.Kit, HALO * (1 - 0.72 * near) * stay)
				if it.Tie and it.Tie.From.S < now then -- the light of the line begins at him, not behind him
					it.Tie.A.Position = V(w.X, w.Y, zero - math.min(now + 4, it.S))
				end
				if left <= 0 and it.S > was and not it.Done and not w.Paused then
					it.Done = true
					if Rules.Caught(dx, w.SizeLevel, w.Aid) then
						caught(w, it)
					end
				end
			end
		elseif left < 280 or age < 0.4 then
			if w.Run.Idle and not it.Off then -- by himself he meets none: it drifts off to its side
				it.Off = w.Clock
			end
			local dx = it.X - w.X
			local off = if it.Off then smooth((w.Clock - it.Off) / 1.1) else 0
			local near = smooth(1 - left / 120)
			local side = if it.X > 0 then 1 else -1
			local x = it.X - 2 * near * math.clamp(dx / 8, -1, 1) + side * 70 * off
			local y = it.Y + 14 * off - 12 * smooth(-left / 16) -- past him it sinks out of the lens's way
			put(it.Kit, CFrame.new(at(x, y, it.S)) * CFrame.Angles(0.1 * math.sin(w.Clock * 3 + it.Turn), 0.22 * math.sin(w.Clock * 2 + it.Turn), 0),
				(0.8 + 0.24 * near + 0.03 * math.sin(w.Clock * 9 + it.Turn)) * math.max(smooth(age / 0.3), 0.01))
			if left <= 0 and it.S > was and not it.Done and not w.Paused then
				it.Done = true
				if not it.Off and w.Clock > w.Safe and Rules.Struck(x - w.X) then
					hit(w, it)
				end
			end
		end
	end
end

---------------------------------------------------------------------------------------------------- the gust and its cloud

-- a bank of cloud across the whole valley: layers of five pieces. The first ones stand round him, so he is seen in it; the last two
-- shut the way, hide the sky that changes behind them, and are torn open where he comes through
local function layer(w, n)
	local s = w.Bank + DEEP * (n - 0.5)
	local wall = n > BANK - 2
	local torn = if wall then smooth((w.S - s + 32) / 38) else 0 -- open when he is there, so the lens sees him through it
	for k = 0, 4 do
		local c = place.Gust[5 * (n - 1) + k + 1]
		local mid = wall and k == 4
		local a, r = 2 * math.pi * k / (if wall then 4 else 5) + 0.7 * n + (if mid then math.pi / 4 else 0), if mid then 54 * torn elseif wall then 25 + 27 * torn else 37
		put(c.Kit, CFrame.new(at(w.BankX + math.cos(a) * r, w.BankY + math.sin(a) * r, s + 14 * torn)) * c.Turn * CFrame.Angles(torn, 0, 0))
	end
end

local function bank(w, s)
	w.Bank, w.BankX, w.BankY, w.Laid, w.Past = s, 0.6 * w.X, 0.6 * w.Y, BANK, 0
	clear(w, s - 12, 1e9)
	w.Head = s + BANK * DEEP + 10
end

-- the sky follows the wind's gear, up and down, always behind a bank of cloud
local function change(w)
	if w.Bank or w.Look == w.Run.Gear or w.Gates then
		return
	end
	if w.Calm then
		w.Bank = math.huge
		clear(w, w.S, 1e9)
		w.Head = w.S + 1.2 * Rules.Wind(w.Run)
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

local SHUT = RGB(126, 130, 158)
-- what a gate's sheet says and shows: the thing, the level it brings and its price; a shut one is grey, with the padlock in it and what is
-- missing under it, in the words of the cards (UI/TunnelUI)
local function write(g, offer, state)
	local on = state == "open"
	local color = if on then GO else WindTunnel.COLOR[offer.Stat]
	local two = string.split(string.upper(WorkshopConfig.Names[offer.Stat]), " ")
	g.Fill.Color = if on then ColorSequence.new(color:Lerp(WHITE, 0.25), color) else ColorSequence.new(SHUT:Lerp(WHITE, 0.15), SHUT)
	g.Edge.Color = if on then color:Lerp(WHITE, 0.75) else SHUT:Lerp(WHITE, 0.4)
	g.Veil.Enabled, g.Veil.Color = on, ColorSequence.new(WHITE:Lerp(color, 0.5))
	-- 2026-12-31: an open one shows where it leads, the next section's sign, instead of a level ("Lv 0" said that his wings are worth nothing)
	g.Sign.Visible = on and offer.Zone ~= nil
	if g.Sign.Visible then
		g.Sign.Image = UITheme.image(string.format("zone_%02d", offer.Zone)) or ""
	end
	local h, wide = if on then 0.15 else 0.145, 0.93
	g.Name1.Text, g.Name2.Text = two[1], two[2] or ""
	g.Name1.Size, g.Name2.Size = UDim2.fromScale(wide, h), UDim2.fromScale(wide, h)
	local top = if on then 0.5 else 0.095
	g.Name1.Position, g.Name2.Position = UDim2.fromScale(0.5, if two[2] then top else top + 0.45 * h), UDim2.fromScale(0.5, top + 0.92 * h)
	g.Price.Text = if on then UITheme.fmtShort(offer.Cost) elseif state == "tier" then "TIER " .. offer.Level elseif state == "done" then "MAXED" else "NEED " .. UITheme.fmtShort(offer.Cost)
	-- the price and its picture stand as one pair in the middle
	local y, tall = if on then 0.82 else 0.87, 0.19
	local pic, say = if state == "done" then 0 else 0.25, if state == "done" then wide else 0.6
	for of, icon in g.Icons do
		icon.Visible, icon.Position, icon.Size = of == (if state == "poor" then "open" else state), UDim2.fromScale(0.5 - say / 2, y), UDim2.fromScale(pic, tall)
	end
	g.Price.Size, g.Price.Position = UDim2.fromScale(say, tall), UDim2.fromScale(0.5 + pic / 2, y)
	g.State = state
end

local function hang(w)
	for i, g in place.Gates do
		local offer = w.Gates.List[i]
		g.X, g.At, g.Set, g.Fell = Rules.GateX(i), w.Clock + 0.09 * (i - 1), false, nil
		write(g, offer, if offer.State == "asked" then "open" else offer.State)
		g.Gui.Enabled = true
	end
end

-- they rise out of the clouds and stand, or sink back into them; the padlock of a shut one swings
local SINK = 0.45
local function sway(w)
	local down = w.Gates.Down
	for i, g in place.Gates do
		local u = math.clamp((w.Clock - g.At) / (if w.Calm then 0.3 else 0.6), 0, 1)
		if not g.Set or down then
			local e = u - 1
			local up = if down then 1 - smooth((w.Clock - down) / SINK) elseif w.Calm then smooth(u) else 1 + 2.4 * e * e * e + 1.4 * e * e -- a little too far, and back
			g.CF = CFrame.new(at(g.X, -58 * (1 - up), w.Gates.S))
			if g.No then
				g.CF *= CFrame.new(0.5 * math.sin((w.Clock - g.No) * 60) * math.max(0, 1 - (w.Clock - g.No) / 0.5), 0, 0)
			end
			put(g.Kit, g.CF)
			if not g.Burst then
				move(g.Sheet, g.CF)
			end
			g.Set = u >= 1 and not (g.No and w.Clock - g.No < 0.5)
		end
		if g.State ~= "open" then
			local t = if g.Fell then w.Clock - g.Fell else 0
			local grown = if g.No then smooth((w.Clock - g.No) / 0.2) else 1
			put(g.Lock, g.CF * CFrame.new(0, 0.6 + 9 * t - 42 * t * t, 1.6 - 34 * t) * CFrame.Angles(-5 * t, 0, if w.Calm then 0 else 0.09 * math.sin(w.Clock * 2.2 + i) + 3 * t), g.Lock.Unit * math.max(grown, 0.01))
		end
	end
end
local function unhang()
	for _, g in place.Gates do
		away(g.Kit)
		away(g.Lock)
		move(g.Sheet, AWAY)
		g.Gui.Enabled, g.Veil.Enabled = false, false
		g.No, g.Burst = nil, nil
	end
end

-- he flies through: the sheet of light bursts, and its pieces fly on with him for a moment
local function burst(w, g, color)
	g.Burst = true
	g.Gui.Enabled, g.Veil.Enabled = false, false
	move(g.Sheet, AWAY)
	if g.State ~= "open" then
		g.Fell = w.Clock
	end
	if w.Calm then
		return
	end
	w.Shards = { T = 0, List = {} }
	for i, p in place.Shards do
		local x, y = ((i - 1) % 3 - 1) * SHEET.X / 3, ((i - 1) // 3 - 2) * SHEET.Y / 5
		p.Color = lit(WHITE:Lerp(color, w.Rng:NextNumber(0.6, 1)))
		w.Shards.List[i] = { At = at(g.X + x, y, w.Gates.S), V = V(x * w.Rng:NextNumber(3, 7) + w.Rng:NextNumber(-6, 6), y * w.Rng:NextNumber(2, 5) + 8, -w.Rng:NextNumber(40, 110)), Turn = V(w.Rng:NextNumber(-9, 9), w.Rng:NextNumber(-9, 9), w.Rng:NextNumber(-9, 9)) }
	end
end
local function shards(w, dt)
	local s = w.Shards
	if s then
		s.T += dt
		local over = s.T > 0.85
		for i, p in place.Shards do
			local q = s.List[i]
			q.V += V(0, -50 * dt, 0)
			q.At += q.V * dt
			p.Transparency = if over then 1 else 0 -- solid: they shrink away, nothing see-through hangs in the air (owner, 2026-12-27)
			p.Size = place.ShardSize[i] * math.max(0.02, 1 - smooth((s.T - 0.3) / 0.55))
			move(p, if over then AWAY else CFrame.new(q.At) * CFrame.Angles(q.Turn.X * s.T, q.Turn.Y * s.T, q.Turn.Z * s.T))
		end
		if over then
			w.Shards = nil
		end
	end
end

function WindTunnel.Offer(list)
	local w = open
	if w and not w.Gates then
		w.Want = list
	end
end

function WindTunnel.Prices(list, any)
	local w = open
	local g = w and w.Gates
	if w and w.Want then
		w.Want = if any then list else nil
	end
	if not g or g.Pick or g.Down then
		return -- the one he flies at stays as it was
	end
	g.List, g.Point.X = list, Rules.GateX(Rules.Pick(list))
	if any then
		for i, it in if g.Up then place.Gates else {} do
			local offer = list[i]
			if offer.State ~= "asked" then
				if offer.State == "open" then
					it.No = nil
					away(it.Lock)
				elseif it.State == "open" then -- it shuts: the padlock springs into it, and it shakes
					it.No, it.Set = w.Clock, false
				end
				write(it, offer, offer.State)
			end
		end
		return
	end
	-- a card was faster, nothing is left to buy at them: they go, and the next line comes
	g.Down = w.Clock
	table.remove(w.Way, table.find(w.Way, g.Point))
	local last, wind = w.S + 0.7 * Rules.Wind(w.Run), Rules.Wind(w.Run)
	for _, it in w.Items do
		last = math.max(last, it.S)
	end
	w.Head = math.min(w.Head, last + 0.5 * wind)
	if g.Up then
		sfx("WhooshLow", { Volume = 0.3 })
	end
end

-- against a shut gate: its sheet gives way and costs him nothing but a jolt
local function bump(w, g)
	w.VAhead -= if w.Calm then 14 else 34
	w.Slow = 0.55
	burst(w, g, SHUT)
	FXKit.play(place.Fx.Puff, CFrame.new(at(g.X, w.Y, w.Gates.S - 2)), RGB(150, 150, 206), 1, w.Calm, FXKit.Global)
	State.Signals.CameraShake:Fire(0.16, 0.2)
	sfx("CloudHit", { Volume = 0.5 })
end

-- the gate that waits for the answer about this stat
local function asked(stat)
	local g = open and open.Gates
	return if g and g.Asked and g.List[g.Pick].Stat == stat then g else nil
end
function WindTunnel.Bought(stat, level, film)
	local w, g, wait = open, asked(stat), 0
	if not w then
		return 0
	end
	if g then
		g.Asked, wait = nil, if w.Calm then 0.6 else RUSH
		w.Through = { T = 0, Rush = wait, Go = math.max(g.S - w.S, 0) + 31, X = place.Gates[g.Pick].X * 0.9 }
		sfx("WhooshFast", { Volume = 0.55 })
	end
	if stat == "Wings" then
		w.SizeLevel = level
	end
	if not film then
		settle(w)
		w.Cheer = { Stat = stat, T = -wait, Color = WindTunnel.COLOR[stat],
			Grow = if stat == "Wings" then WorkshopConfig.Value("WingSize", level).Scale / WorkshopConfig.Value("WingSize", level - 1).Scale else nil }
	end
	return wait
end
function WindTunnel.Refused(stat) -- its sound is AudioController's, as for every refusal
	local g = asked(stat)
	if g then
		g.Asked, g.No = nil, open.Clock
	end
end
function WindTunnel.Dry() -- no coin comes for a while
	return open ~= nil and (open.Gates ~= nil or open.Bank ~= nil)
end

-- the gates come, he picks one, the server is asked; returns the speed they allow
local function gates(w, dt, wind)
	if w.Want and not w.Gates and not (w.Bank and w.Calm) then
		local s = w.S + math.max(230, 2.6 * wind)
		if w.Bank then
			s = math.max(s, w.Bank + 300) -- he comes out of the gust's cloud, and there they stand
		end
		w.Gates, w.Want = { S = s, List = w.Want }, nil
		clear(w, s - FREE, 1e9)
		w.Gates.Point = { S = s, X = Rules.GateX(Rules.Pick(w.Gates.List)), Y = 0 } -- by himself he takes the cheapest that is open
		table.insert(w.Way, w.Gates.Point)
	end
	local g = w.Gates
	if not g then
		return wind
	elseif g.Down then
		if g.Up and w.Clock - g.Down < SINK then
			sway(w)
		else
			w.Gates = nil
			unhang()
		end
		return wind
	end
	local left = g.S - w.S - w.Ahead
	if not g.Up and left < RISE then
		g.Up = true
		hang(w)
		sfx("WhooshLow", { Volume = 0.4 })
	end
	if g.Up then
		sway(w)
	end
	if g.Past then
		if left < -170 then
			w.Gates = nil
			unhang()
		end
		return wind
	end
	local pace = math.min(wind, 46 + 60 * math.clamp((left - 50) / 110, 0, 1)) -- the wind holds its breath before them: time to read three prices
	if g.Up and not g.Pick and not w.Run.Idle then
		g.Point.X = Rules.GateX(Rules.Gate(w.X)) -- the gate the player steers to is his choice, also when he lets go before it
	end
	if not g.Swell and left < 100 then
		g.Swell = true
		sfx("RiserShort", { Volume = 0.42, Land = 1.7 }) -- at that pace he is there in so many seconds
	end
	if not g.Pick and left < ASK * pace and not w.Paused then
		g.Pick = Rules.Gate(w.X)
		local offer = g.List[g.Pick]
		if offer.State == "open" or offer.State == "asked" then -- asked: he tapped its card a moment ago, and it is the same buy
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
	if g.Pick and not w.Through then
		local it = place.Gates[g.Pick]
		if g.No then -- the server's no: it turns grey, the padlock springs into it, and it shakes
			if not it.No then
				it.No, it.Set = g.No, false
				write(it, g.List[g.Pick], "poor")
			end
			if w.Clock - g.No < 0.5 then
				return math.clamp((left - 11) * 2.2, 0, 0.25 * pace)
			end
		end
		if left < 2 then
			if it.State ~= "open" then
				bump(w, it)
			else
				burst(w, it, WindTunnel.COLOR[g.List[g.Pick].Stat])
			end
			g.Past = true
		end
	end
	return pace
end

-- bought: he shoots through the gate. Returns how fast
local function through(w, dt)
	local b, g = w.Through, w.Gates
	b.T += dt
	if g and not g.Past and (b.T >= b.Rush or w.S + w.Ahead > g.S) then -- it bursts as he flies through it, or the lens would fly into its words
		local it, color = place.Gates[g.Pick], WindTunnel.COLOR[g.List[g.Pick].Stat]
		g.Past = true
		burst(w, it, color)
		FXKit.play(place.Fx.Gate, CFrame.new(at(it.X, w.Y, g.S)), color, 1, w.Calm, FXKit.Global)
	end
	if b.T >= b.Rush then
		w.Through = nil
		w.Boost = if w.Calm then 0 else 0.5
	end
	return b.Go / b.Rush
end

---------------------------------------------------------------------------------------------------- the valley itself

local function streak(w, k, s, far)
	local a, r = w.Rng:NextNumber(0, 2 * math.pi), w.Rng:NextNumber(24, 46)
	local x, y = math.cos(a) * r * 1.1, math.sin(a) * r
	if y < FLOOR + 3 then
		y = 14 - 0.7 * y -- none under the clouds, and none across the lines
	end
	local long = (7 + 3.2 * w.Run.Gear) * w.Rng:NextNumber(0.6, 1.2)
	k.S = s + w.Rng:NextNumber(0, far)
	local p = V(x, y, zero - k.S)
	k.A.Position, k.B.Position = p, p - V(0, 0, long)
end

-- banks, floor, islands, rings, clouds, streaks: what is behind the lens goes ahead again. all = the place was set back, everything moves
local function valley(w, all)
	local L = LOOKS[w.Look]
	local hoop = WHITE:Lerp(L.Ring, 0.35) -- bronze near him and lighter toward the end: gold is what he is after
	for _, b in place.Banks do
		local fresh = false
		while b.N * place.Row < w.S - BACK do
			b.N += place.Rows
			fresh = true
		end
		tone(b, L.Bank, b.N * place.Row - w.S)
		if fresh or all then
			put(b.Kit, CFrame.new(at(b.Side * (SIDE + b.Out), FLOOR, b.N * place.Row)) * CFrame.Angles(0, if b.Side > 0 then 0 else math.pi, 0))
		end
	end
	for _, f in place.Floor do
		local fresh = false
		while f.N * TILE < w.S - BACK - TILE / 2 do
			f.N += place.Tiles
			fresh = true
		end
		tone(f, L.Bank, f.N * TILE - w.S + 20)
		if fresh or all then
			put(f.Kit, CFrame.new(at(0, FLOOR, f.N * TILE)))
		end
	end
	for _, l in place.Isles do
		local fresh = false
		while (l.N + 0.5) * HOOP < w.S - BACK do -- halfway between two rings: their feet would stand in it
			l.N += #place.Isles
			fresh = true
		end
		if fresh or all then
			local side = if l.N % 2 == 0 then 1 else -1
			put(l.Kit, CFrame.new(at(side * (SIDE + 8), l.High, (l.N + 0.5) * HOOP)) * CFrame.Angles(0, if side > 0 then 0 else math.pi, 0))
		end
	end
	for _, r in place.Rings do
		local fresh = false
		while r.N * HOOP < w.S - 60 do
			r.N += #place.Rings
			fresh = true
		end
		tone(r, hoop, r.N * HOOP - w.S)
		if fresh or all then
			put(r.Kit, CFrame.new(at(0, 0, r.N * HOOP)))
		end
	end
	for i, c in place.Clouds do
		local fresh = c.S < w.S - BACK
		if fresh then
			c.S += 780
			c.X, c.Y = (if i % 2 == 0 then 1 else -1) * w.Rng:NextNumber(125, 175), w.Rng:NextNumber(4, 32) -- the foot stays hidden behind the banks
			c.Turn = CFrame.Angles(0, w.Rng:NextInteger(0, 1) * math.pi, 0)
		end
		if fresh or all then
			put(c.Kit, CFrame.new(at(c.X, c.Y, c.S)) * c.Turn, c.K)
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
	move(place.Sun, CFrame.new(at(0, 18, w.S + FAR + 60)))
end

---------------------------------------------------------------------------------------------------- a visit

-- where the lens stands (owner, 2026-12-23: "the training mode doesnt take up enough space on the screen"): so far back that his whole
-- reach is 86 % of the picture's width (on a phone 76 %), so high that he is at 70 % of its height and the far end of the way at 35 %.
-- fit = under 1 where the picture is too narrow for that; there the lens goes along with him
-- low = how far down he is: 70 %, or on a low screen as much higher as the foot of the screen needs (2026-12-31: on a phone it lay over him)
local low = 0.7
function WindTunnel.Room(top)
	low = math.clamp(top - 0.12, 0.54, 0.7)
end
local function stance(fov)
	local size = workspace.CurrentCamera.ViewportSize
	local t, wide = math.tan(math.rad(fov / 2)), size.X / math.max(size.Y, 1)
	local deep = Rules.REACH / ((0.86 - 0.1 * math.clamp((wide - 1.78) / 0.38, 0, 1)) * wide * t)
	local back = math.min(deep, 40)
	local down, him = math.atan(0.3 * t), math.atan((2 * low - 1) * t)
	local r = back / math.cos(him)
	return r * math.cos(down + him), r * math.sin(down + him), down, back / deep
end

local function lookOf(w)
	local back, up, down, fit = stance(w.Wide)
	local f = w.Film * (1 - w.Line)
	back, up, down = back * (1 + (FILM_BACK - 1) * f), up * (1 + (FILM_UP - 1) * f), down * (1 - 0.55 * f)
	local x = w.CamX * math.max(w.Line, 1 - fit, 0.04 + 0.5 * f) + f * FILM_SIDE * math.sin(w.Clock * 0.31)
	local p = at(x, 0.6 * w.CamY + up + (5 - up) * w.Line, w.S - back - 2 * w.Boost)
	local look = p + V(-f * FILM_SIDE * 0.9 * math.sin(w.Clock * 0.31) + w.Lead, -math.tan(down * (1 - 0.6 * w.Line)) * 50, -50)
	return CFrame.lookAt(p, look) * CFrame.Angles(0, 0, if w.Calm then 0 else w.Roll * (0.16 + 0.1 * f)), w.Wide + w.Punch
end

local function view()
	return eye, lens
end

-- Aim Assist: how many studs beside his aim he flies now. It pulls him to the line, or right before the gates to the open one nearest to
-- his aim, and out of the way of the storm cloud ahead of him. s = the place he steers for, lineX = where the line leads there
local function help(w, aim, s, lineX, dt)
	local goal, g, last = 0, w.Gates, w.Way[#w.Way]
	if w.Aid and dt > 0 then
		w.Hand += ((aim - (w.Aimed or aim)) / dt - w.Hand) * toward(20, dt)
		local to, storm = if last and last.S >= s then lineX else nil, nil
		if g and g.Up and not g.Past and not g.Down and s > g.S - FREE then
			to = nil
			for i, offer in g.List do
				local x = Rules.GateX(i)
				if offer.State == "open" and math.abs(x - aim) < math.abs((to or math.huge) - aim) then
					to = x
				end
			end
		end
		for _, it in w.Items do
			local left = it.S - w.S - w.Ahead
			if it.Name == "StormPuff" and not it.Done and not it.Off and left > 0 and left < 0.9 * w.Fly and math.abs(it.X - aim) < math.abs((storm or math.huge) - aim) then
				storm = it.X
			end
		end
		goal = Rules.Help(aim, w.Hand, to, storm)
	end
	w.Aimed = aim
	w.Help += (goal - w.Help) * toward(if math.abs(goal) < math.abs(w.Help) then 12 else 6, dt)
	return w.Help
end

function WindTunnel.Open(o)
	if open or not build() then
		return false
	end
	zero = 0
	local w = { Run = o.Run, Hip = o.Hip, SizeLevel = o.SizeLevel or 0, Calm = o.Calm == true, OnCatch = o.OnCatch, OnHit = o.OnHit, OnGate = o.OnGate, Rng = Random.new(),
		Clock = 0, S = 0, X = 0, Y = -2, VX = 0, VY = 0, Ahead = -5, VAhead = 0, CamX = 0, CamY = -2, Line = 0, Fly = Rules.Wind(o.Run), Boost = 0.5, Slow = 1, Punch = 6, Wide = 60,
		Roll = 0, VRoll = 0, Yaw = 0, VYaw = 0, Pitch = 0, VPitch = 0, Lean = 70, Safe = 0, Watch = 0, BeatT = 0, Stroke = 0, PuffAt = 0, Hand = 0, Help = 0,
		Alone = 0, Film = 0, Lead = 0, Lat = Lighting.GeographicLatitude, Air = Lighting.EnvironmentDiffuseScale, Items = {}, Way = {}, Head = 85, Add = {}, At = at(0, -2, 0) }
	w.Look = o.Run.Gear
	adopt(w, o.Double)
	dress(w, o.Run.Gear)
	Lighting.GeographicLatitude, Lighting.EnvironmentDiffuseScale = -50, 0.45 -- the sun low at the valley's end
	place.Grade.Parent = Lighting
	for i, b in place.Banks do
		b.N = (i - 1) // 2 - BACK // place.Row
	end
	for i, f in place.Floor do
		f.N = i - 1 - 2 * (BACK // TILE // 2 + 1)
	end
	for i, l in place.Isles do
		l.N = i - 1
	end
	for i, r in place.Rings do
		r.N = i - 1
	end
	for i, c in place.Clouds do
		c.S = -970 + i * 65 -- valley() sets them down along the whole way
	end
	open = w
	valley(w, "shift")
	flush()
	w.Body = RunService.PreSimulation:Connect(function(dt)
		local k = if w.Through then 1.6 elseif w.Paused then 0.7 elseif w.Run.Idle then 0.95 + 0.08 * w.Run.Gear else 1.05 + 0.13 * w.Run.Gear + 0.5 * w.Boost
		w.BeatT += dt * k
		w.D.Body(dt * k)
		local stroke = math.floor(w.BeatT * 1.35 - 0.2) -- his wings are heard on every beat
		if stroke ~= w.Stroke then
			w.Stroke = stroke
			if w.Wings == "beat" and stroke >= 0 then
				sfx("WingFlap", { Pitch = 0.92 + 0.05 * w.Run.Gear, Volume = if w.Paused then 0.14 elseif w.Run.Idle then 0.2 else 0.26 })
			end
		end
	end)
	CameraController.SetMode("Cutscene")
	CameraController.SetCutsceneShot({ Focus = Vector3.zero, Yaw = 0, Distance = 10, Height = 4, Drive = view })
	WindTunnel.Step(0)
	return true
end

function WindTunnel.Step(dt, aim)
	local w = open
	if not w then
		return
	end
	dt = math.min(dt, 0.1)
	w.Clock += dt
	local run, calm = w.Run, w.Calm
	change(w)
	-- how fast
	local goal = gates(w, dt, Rules.Wind(run))
	w.Wide += (60 + 1.6 * (run.Gear - 1) - w.Wide) * (if dt > 0 then toward(1.5, dt) else 1)
	w.Boost *= math.exp(-1.7 * dt)
	w.Punch *= math.exp(-3 * dt)
	w.Slow += (1 - w.Slow) * toward(2.6, dt)
	if w.Through then
		w.Fly = through(w, dt)
	elseif w.Paused then
		w.Fly += (0 - w.Fly) * toward(5, dt)
	elseif w.Gates and (w.Gates.Asked or w.Gates.No) and not w.Gates.Past then
		w.Fly += (goal - w.Fly) * toward(16, dt)
	else
		w.Fly += (goal * w.Slow * (1 + w.Boost) - w.Fly) * toward(5, dt)
	end
	local was = w.S + w.Ahead
	w.S += w.Fly * dt
	-- where he is: he follows the hand or, by himself, the line, and leans into it; a spring is a little late, so he looks ahead
	local lane = w.Gates and w.Gates.Pick and not w.Gates.Past and place.Gates[w.Gates.Pick].X
	local there = w.S + w.Ahead + 2 / HAND * w.Fly
	local gx, gy = way(w, there)
	local pull = HAND
	w.Aid = aim ~= nil and State.Settings.AimAssist ~= false
	if not aim then
		w.Aimed, w.Hand, w.Help = nil, 0, 0
	end
	gx = Rules.Goal(run, if aim then aim + help(w, aim, there, gx, dt) else nil, gx, dt)
	gx, gy = lane or gx, math.clamp(gy, -Rules.RISE, Rules.RISE)
	if w.Through then
		gx, gy, pull = w.Through.X, 0, 5
	end
	w.X, w.VX = spring(w.X, w.VX, math.clamp(gx, -Rules.REACH, Rules.REACH), pull, 1, dt)
	w.Y, w.VY = spring(w.Y, w.VY, gy, pull, 1, dt)
	w.Ahead, w.VAhead = spring(w.Ahead, w.VAhead, if calm then 0 else 6 * w.Boost, 6, 0.8, dt) -- a gust throws him forward, and he stays large
	local ux, uy = math.clamp(w.VX / 58, -1, 1), math.clamp(w.VY / 45, -1, 1)
	w.Roll, w.VRoll = spring(w.Roll, w.VRoll, -ux * (if calm then 0.3 else 0.72), 9, 0.55, dt)
	w.Yaw, w.VYaw = spring(w.Yaw, w.VYaw, -ux * 0.26, 8, 0.65, dt)
	w.Pitch, w.VPitch = spring(w.Pitch, w.VPitch, uy * 0.3, 8, 0.65, dt)
	w.CamX += (w.X - w.CamX) * toward(8, dt)
	w.CamY += (w.Y - w.CamY) * toward(8, dt)
	-- the lens turns a little to where the coins lead, and comes nearer while nobody steers
	w.Alone = if aim or w.Gates or w.Paused or w.Fall or calm then 0 else w.Alone + dt
	w.Film += ((if w.Alone > FILM_AFTER then 1 else 0) - w.Film) * toward(if w.Alone > FILM_AFTER then 0.9 else 3.5, dt)
	local ahead = way(w, w.S + 110)
	w.Lead += (math.clamp((ahead - w.X) * 50 / 110, -10, 10) * (if calm then 0 else 0.22 + 0.4 * w.Film) - w.Lead) * toward(1.6, dt)
	-- through a gate the lens goes right behind him: beside his line stands the post between two gates
	w.Line += ((if w.Gates and w.Gates.Pick and w.S - w.Gates.S < 26 then 1 else 0) - w.Line) * toward(8, dt)
	local float = if calm then 0 else 1
	w.At = at(w.X + float * 0.35 * math.sin(w.Clock * 1.3), w.Y + float * 0.3 * math.sin(w.Clock * 2.1), w.S + w.Ahead)
	if w.Fall then
		w.Fall += dt
		w.At -= V(0, 46 * float * w.Fall * w.Fall, 0)
	end
	cheer(w, dt)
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
		if w.Gates and w.Gates.Up then
			for _, g in place.Gates do
				g.Set = false
			end
			sway(w)
		end
		if w.Shards then
			for _, q in w.Shards.List do
				q.At += V(0, 0, d)
			end
		end
		for _, it in w.Items do
			if it.Tie then
				tie(it.Tie)
			end
		end
		valley(w, "shift")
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
	w.Lean += ((if w.Fall then 4 elseif w.Paused then 50 else 76 + 6 * w.Boost) - w.Lean) * toward(5, dt)
	local body = CFrame.new(w.At) * CFrame.Angles(0, w.Yaw, 0) * CFrame.Angles(0, 0, w.Roll + spun) * CFrame.Angles(w.Pitch - math.rad(w.Lean), 0, 0)
	local f = if w.Wings == "beat" and not calm then math.cos(w.BeatT * 1.35 * 2 * math.pi) else 0
	BodyPose.FlightAdd(w.Add, w.Clock, w.Roll * 0.5, w.Pitch * 0.5, w.Yaw * 0.5, f, 1, 0.4, body:VectorToObjectSpace(Vector3.yAxis), calm)
	eye, lens = lookOf(w)
	watchWings(w, dt)
	w.D.Put(body, eye.Position)
	-- the place
	lay(w)
	items(w, was, w.S + w.Ahead)
	shards(w, dt)
	valley(w, nil)
	if w.Bank and not calm then
		local to = w.S - 25 - w.Bank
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
				away(place.Gust[k].Kit)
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
	local key = if w.Paused then 0 elseif run.Idle then run.Gear else run.Gear + 1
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
		settle(w)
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

function WindTunnel.X()
	return if open then open.X else 0
end

function WindTunnel.Auto(stat)
	local w = open
	if not w then
		return 0
	end
	local g = w.Gates
	if g and g.Up and not g.Past and stat then
		for i, o in g.List do
			if o.Stat == stat then
				return Rules.GateX(i)
			end
		end
	end
	local best = nil
	for _, it in w.Items do
		if stat == "Storm" and it.Name == "StormPuff" and not it.Done and it.S > w.S + 6 and (not best or it.S < best.S) then
			best = it
		end
	end
	return if best then best.X else (way(w, w.S + w.Ahead + 0.2 * w.Fly))
end

-- Studio: what a probe wants to know. Wide = the share of the picture's width his whole reach covers, Low and Far = how far down the
-- picture he and the far end of the way are
function WindTunnel.Facts()
	local w = open
	if not w then
		return { Open = false }
	end
	local g = w.Gates
	local size = workspace.CurrentCamera.ViewportSize
	local function on(x, y, s)
		local t = math.tan(math.rad(lens / 2))
		local p = eye:PointToObjectSpace(at(x, y, s))
		return 0.5 + p.X / (-p.Z * t * 2 * size.X / size.Y), 0.5 - p.Y / (-p.Z * t * 2)
	end
	local s = w.S + w.Ahead
	local l, low = on(-Rules.REACH, w.Y, s)
	local storms = 0
	for _, it in w.Items do
		storms += if it.Name == "StormPuff" and not it.Off then 1 else 0
	end
	return { Open = true, Moved = most, S = w.S, X = w.X, Y = w.Y, Fly = w.Fly, Gear = w.Run.Gear, Look = w.Look, Items = #w.Items, Storms = storms, Paused = w.Paused == true, Cheer = w.Cheer and w.Cheer.Stat or "", Help = w.Help,
		Left = g and not g.Past and g.S - w.S or -1, Asked = g ~= nil and g.Asked ~= nil, Pick = g and g.Pick or 0, Wide = (on(Rules.REACH, w.Y, s)) - l, Low = low, Side = (on(w.X, w.Y, s)) - 0.5, Film = w.Film, Far = select(2, on(0, 0, w.S + 3000)),
		Tier = w.Tier, Wings = w.D.Model:FindFirstChild("ConstellationWings") ~= nil, Scale = w.Mine and w.Mine.Parent and w.Mine:GetScale() or 0 }
end

function WindTunnel.Close()
	local w = open
	if not w then
		return nil
	end
	settle(w)
	open = nil
	w.Body:Disconnect()
	for i = #w.Items, 1, -1 do
		drop(w, i)
	end
	unhang()
	for _, c in place.Gust do
		away(c.Kit)
	end
	for _, p in place.Shards do
		p.Transparency = 1
		move(p, AWAY)
	end
	flush()
	for _, e in { place.Fx.Rush or false, place.Fx.Aura or false } do
		if e then
			e.Enabled = false
		end
	end
	sfx("FallWind", { Stop = true, FadeOut = 0.6 })
	Sets.HubLook()
	Lighting.GeographicLatitude, Lighting.EnvironmentDiffuseScale = w.Lat, w.Air
	place.Grade.Parent = nil
	w.D.Cut()
	w.D.Rim(0)
	return w.D
end

return WindTunnel
