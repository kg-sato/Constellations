--!nocheck
-- Flight/WindTunnel (2026-12-22, docs/superpowers/specs/2026-12-22-wind-tunnel-training-design.md; remade 2026-12-23, owner: "Its hard to
-- see where the coins are for the training ... Remake that whole thing", "the training mode doesnt take up enough space on the screen ...
-- rework it aswell so its easier to afk / do it mindlessly"): the place where the player trains, a valley of cloud far from the map, with
-- a sky for each gear of the wind. His own copy (Cine/FlightDouble) flies down it, the lens behind and above him; lines of coins swing from
-- one edge of the picture to the other, storm clouds beside them. He follows the lines by himself until somebody steers. Flight/TunnelRules
-- says what comes, TrainingClient steers, sends the flaps and hears the server, UI/TunnelUI is the screen.
--   Load()                 in the background: the models and the first skies
--   Mint(coin)             the coins look so from now on (TunnelCoins), their pictures load in the background: as soon as his wind is known, for a coin
--                          without its picture is grey
--   Ready(gear)            yields until the pictures of that gear's sky are there, 0.7 s at the most
--   Open(o) -> boolean     o = { Run (TunnelRules), Double (a FlightDouble), Hip (his own HipHeight), SizeLevel, Calm (Reduce Shakes), OnCatch(),
--                          OnHit(), OnWhirl() = a coin of a gust has reached him }
--   Step(dt, x?)           once a frame before the camera; x = where he is steered to, studs from the middle (Aim Assist, a setting, pulls
--                          him the last studs: TunnelRules.Help); nil = by himself
--   X()                    where he is, studs from the middle: steering begins there
--   Gust(jackpot)          the gauge was full: the wind catches him from behind (see there)
--   Grow(level)            the training has come to its next level: his wings grow on him while he flies on
--   Auto(into?) -> x       Studio: where to steer for the next coin, or into the next storm cloud (into = "Storm")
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
local TunnelCoins = require(script.Parent:WaitForChild("TunnelCoins"))
local WingMotion = require(script.Parent:WaitForChild("WingMotion"))
local WorkshopFx = require(script.Parent:WaitForChild("WorkshopFx"))
local CameraController = require(Client:WaitForChild("CameraController"))
local State = require(Client:WaitForChild("ClientState"))
local FlightDouble = require(Client:WaitForChild("Cine"):WaitForChild("FlightDouble"))
local Sets = require(Client:WaitForChild("Cine"):WaitForChild("Sets"))
local Impact = require(Client:WaitForChild("UI"):WaitForChild("Impact"))

local WindTunnel = {}

local V, RGB = Vector3.new, Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local lp = Players.LocalPlayer

local ORIGIN = V(-12000, 3000, 12000)
local AWAY = CFrame.new(ORIGIN + V(0, -2500, 0)) -- where a part waits that is not wanted now
local FAR, BACK = 480, 190 -- how far ahead things are set down, and how far behind they stay
local SEEN = 7 -- seconds of coins that hang ahead: the next line is read while this one runs out
local HOOP = 102 -- studs between two rings
local SIDE, FLOOR = 34, -15 -- where the banks begin, just outside the picture at his distance; the top of the sea of cloud
local TILE = 60 -- a piece of the floor is so long (tools/art/wind_set.py, Floor)
local COIN, HALO = 6, 18 -- studs across: a coin, and the light behind it, whose middle half is what one sees
local SMALL = 0.5 -- of its size when it reaches him
local HAND = 11 -- how fast he follows the hand (1/s)
local CHEER = 1.5 -- seconds a new level shows on him
local GUST, GOLDEN = 1.5, 2 -- seconds of a gust, and of the golden one
local SLAM = 0.2 -- in it: his wings are drawn open till then, then they strike
local RIBBONS = if FXKit.Phone then 5 else 7 -- of wind
local WAVE, SKY, TURN = 900, 0.42, 1 -- another gear: studs a second its colours run down the valley; seconds until the sky changes, behind the light at its end, and until that light is small again
local SCALE = { 0, 2, 4, 7, 9, 12, 14, 16, 19, 21 } -- the notes of a line, in semitones
local FACE = CFrame.Angles(-0.25, 0, 0) -- a coin leans back to the lens above it

local GOLD, VIOLET = RGB(255, 197, 46), RGB(188, 104, 255)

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
local place = { Coin = TunnelCoins.Of(1) } -- everything the place is made of, built once and kept for the next visit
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
		color = FXKit.hot(VIOLET), locked = true }) or nil
	if rush then
		rush.Parent.Transparency, rush.Parent.Size = 1, V(15, 7, 1)
	end
	local gold = RGB(255, 214, 60)
	local shine = burst("TunnelShine", true, R.ring(2, 17, 0.6), R.twinkles(14), R.embers(12, 22))
	return {
		-- the stroke of his wings in a gust: a ring of blocks runs out round him, past the lens (2027-01-01; a star of light stood on his back until then)
		Ring = burst("TunnelRing", true, T.cubering and { n = 1, tint = "soft", spec = { tex = T.cubering, life = NumberRange.new(0.55), size = FXKit.seqT({ 0, 5, 0.35, 30, 1, 52 }), alpha = FXKit.seqT({ 0, 0.1, 0.4, 0.3, 1, 1 }),
			rot = NumberRange.new(0, 360), spin = NumberRange.new(70), light = 0.35 } }, R.ring(3, 34, 0.45, false, 0.3)),
		Mega = burst("TunnelMega", true, R.twinkles(12), R.embers(12, 26), down(10, WHITE)),
		Jackpot = burst("TunnelJackpot", true, R.stars(16, 26), R.confetti(24, gold, WHITE, 30), R.twinkles(12), down(18, gold)),
		Aura = T.twinkle and FXKit.emitter(shine.part, { name = "Aura", tex = T.twinkle, book = "loop", life = NumberRange.new(0.7, 1.2), size = FXKit.seq({ 0.5, 1.1, 0.3 }, 0.3), alpha = FXKit.fade(0, 0.15, 0.7),
			speed = NumberRange.new(3, 9), drag = 1.2, color = FXKit.hot(UITheme.Colors.Cyan) }) or nil,
		Catch = burst("TunnelCatch", true, R.ring(0.6, 4.6, 0.2, false, 0.35), R.twinkles(3), R.embers(5, 13)),
		Hit = burst("TunnelHit", false, R.impact(11), R.cubes(16, 34, 1.5), R.smoke(5, 9), feathers),
		Shine = shine,
		Rush = rush,
	}
end

-- how the coins look now (TunnelCoins), on one of them
local function mint(k)
	local c = place.Coin
	for _, p in k.Parts do
		p.TextureID = c.Skin or k.Skin
	end
	k.Unit = COIN * c.Size / k.Box.X
	k.Halo.Color, k.Halo.Transparency = ColorSequence.new(c.Light), NumberSequence.new(1 - c.Glow)
end
-- a coin with the soft light behind it, which still shows where the coin itself is a speck
local function coin()
	local k = kit("Coin")
	k.Skin = k.Parts[1].TextureID
	local a0, a1, halo = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
	a0.Position, a1.Position = V(0, -HALO / 2, 0), V(0, HALO / 2, 0)
	halo.Attachment0, halo.Attachment1, halo.Width0, halo.Width1, halo.FaceCamera, halo.Segments = a0, a1, HALO, HALO, true, 1
	halo.Texture, halo.TextureMode, halo.TextureLength, halo.TextureSpeed = FXKit.T.glow or "", Enum.TextureMode.Stretch, 1, 0
	halo.LightEmission, halo.LightInfluence, halo.ZOffset = 0.3, 0, -3
	a0.Parent, a1.Parent, halo.Parent = k.Parts[1], k.Parts[1], k.Parts[1]
	k.Halo, k.Shine = halo, HALO
	mint(k)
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

-- a ribbon of wind: a torn strip of cloud that a point draws behind it, and puffs of see-through cloud that fall out of it
local function ribbon(wire, i)
	local a0, a1, t = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Trail")
	t.Name, t.Attachment0, t.Attachment1, t.Enabled = "Gust", a0, a1, false
	t.Texture, t.TextureMode, t.TextureLength, t.FaceCamera, t.MinLength = Sets.CLOUDS, Enum.TextureMode.Static, 30, true, 0.5 -- (stretched over its whole length it was a bundle of hairs)
	t.Lifetime, t.LightEmission, t.LightInfluence = 0.45, 0.25, 0
	t.Transparency, t.WidthScale = FXKit.seqT({ 0, 0.75, 0.12, 0.2, 0.55, 0.4, 1, 1 }), NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(0.3, 1), NumberSequenceKeypoint.new(1, 0.5) })
	a0.Parent, a1.Parent, t.Parent = wire, wire, wire
	local tex = FXKit.tex(if i % 2 == 0 then "vfx_haze_fb" else "vfx_haze2_fb")
	return { A = a0, B = a1, Trail = t, Turn = 2 * math.pi * i / RIBBONS, Wide = 3 + 1.1 * (i % 3), Puffs = tex and FXKit.emitter(a0, { name = "Puffs", tex = tex, book = "once", life = NumberRange.new(0.5, 0.85), size = FXKit.seq({ 3, 6.5, 8.5 }, 0.35),
		alpha = FXKit.fade(0.2, 0.12, 0.4), dir = Enum.NormalId.Front, spread = Vector2.new(5, 5), spin = NumberRange.new(-90, 90), light = 0.15, rate = 13 * FXKit.DeviceScale }) or nil }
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
	if place.Wire then
		return place
	end
	if not art("StormPuff") then
		return nil
	end
	room = Instance.new("Folder")
	room.Name = "WindTunnel"
	room.Parent = workspace -- for good, far from the hub: shapes and pictures of parts that come into the world again take two seconds to show (filmed 2026-12-23)
	local p = { Coin = place.Coin, Banks = {}, Floor = {}, Isles = {}, Rings = {}, Clouds = {}, Ribbons = {}, Streaks = {}, Ties = {}, Free = { Coin = {}, StormPuff = {} } }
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
	local wire = ghost(Instance.new("Part"))
	wire.Name, wire.Size, wire.Transparency, wire.CFrame = "Wind", Vector3.one, 1, CFrame.new(ORIGIN)
	p.Wire = wire
	for i = 1, RIBBONS do
		p.Ribbons[i] = ribbon(wire, i)
	end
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
	local models = {}
	for _, n in { "Coin", "StormPuff", "Ring", "BankA", "BankB", "BankC", "FloorA", "FloorB", "TowerA", "TowerB", "IsleTemple", "IslePegasus", "IsleTree", "IsleRuin", "IsleArch" } do
		table.insert(models, f:WaitForChild(n, 10))
	end
	for _, list in { models, Sets.Pictures(LOOKS[1].Sky), Sets.Pictures(LOOKS[2].Sky) } do
		FXKit.load(list)
	end
	if build() then
		FXKit.load(place.Free.Coin[1].Parts)
	end
end

function WindTunnel.Mint(coin)
	place.Coin = coin
	if place.Free then
		for _, k in place.Free.Coin do -- all of them: nothing flies now
			mint(k)
		end
		FXKit.load(place.Free.Coin[1].Parts)
	end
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

-- the sky of a gear, and what stands before it at the valley's end
local function air(w, gear)
	local L = LOOKS[gear]
	Sets.Look({ Sky = L.Sky, Haze = L.Cloud }, 0)
	place.Grade.TintColor = WHITE:Lerp(L.Ring, 0.1)
	local warm = RGB(255, 222, 168):Lerp(L.Light.AtmosphereColor, 0.35)
	place.Glow.Color = ColorSequence.new(warm)
	for _, x in place.Rays do
		x.Color = ColorSequence.new(warm)
	end
	for _, x in place.Mist do
		x.Color = ColorSequence.new(L.Bank:Lerp(L.Light.AtmosphereColor, 0.55))
	end
	for _, c in place.Clouds do
		c.Kit.Skins[1].Color = L.Bank:Lerp(L.Cloud, 0.55)
	end
	for i, r in place.Ribbons do
		r.Color = WHITE:Lerp(L.Cloud, 0.15 + 0.2 * (i % 3))
	end
	w.D.Rim(L.Rim)
	local nextSky = LOOKS[gear + 1]
	if nextSky and not nextSky.Ready then
		nextSky.Ready = true
		task.spawn(FXKit.load, Sets.Pictures(nextSky.Sky))
	end
end
local function dress(w, gear)
	w.Look, w.Turn = gear, nil
	Sets.Look({ Light = staged(LOOKS[gear].Light) }, 0)
	for _, list in { place.Banks, place.Floor, place.Rings } do
		for _, b in list do
			b.L = nil -- valley() gives them their colour
		end
	end
	air(w, gear)
end

-- the wind has come to another gear: its colours run down the valley from him to the far end, there the light swells, and as it goes down again a new
-- sky lies behind it (2027-01-01; until then a bank of solid cloud hid the change and the whole picture with it)
local function swell(k)
	place.Glow.Width0, place.Glow.Width1 = 340 + 1900 * k, 340 + 1900 * k
	place.Glow.Attachment0.Position, place.Glow.Attachment1.Position = V(0, -170 - 950 * k, 0), V(0, 170 + 950 * k, 0)
	place.Glow.Transparency = NumberSequence.new(0.2 * (1 - k))
end
local function change(w, dt)
	local t = w.Turn
	if not t then
		if w.Look == w.Run.Gear then
			return
		end
		t = { To = w.Run.Gear, T = 0, Sky = if w.Calm then 2 * SKY else SKY, For = if w.Calm then 2 * TURN else TURN } -- Reduce Shakes: no flash, it comes and goes slowly
		w.Turn = t
		Sets.Look({ Light = staged(LOOKS[t.To].Light) }, t.For)
	end
	t.T += dt
	swell(smooth(t.T / t.Sky) * (1 - smooth((t.T - t.Sky - 0.06) / (t.For - t.Sky - 0.06))))
	if not t.Done and t.T >= t.Sky then
		t.Done = true
		air(w, t.To)
	end
	if t.T >= t.For then
		w.Look, w.Turn = t.To, nil
	end
end

---------------------------------------------------------------------------------------------------- his copy

local function ownWings()
	local char = lp.Character
	return char and char:FindFirstChild("ConstellationWings")
end

-- a new level shows on him while he flies on: he hangs on open wings that swell far over their new size and settle on it (one level alone is
-- hard to see), and the wind streams past him
local function settle(w) -- it is over, or the next one comes, or he leaves
	local c = w.Cheer
	if not c then
		return
	end
	w.Cheer = nil
	if w.Mine then
		w.Scale *= c.Grow
		w.Mine:ScaleTo(w.Scale)
	end
	if place.Fx.Rush then
		place.Fx.Rush.Enabled = false
	end
	w.D.Rim(LOOKS[w.Look].Rim)
	if not w.Fall then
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
	if was <= 0 then
		FXKit.play(place.Fx.Shine, CFrame.new(w.At), GOLD, 1, nil, FXKit.Global)
		FXKit.kick(0.5, 0.4, GOLD)
		sfx("WingGrow", { Volume = 0.6 })
		w.D.Face("laugh")
		w.Boost, w.Punch = 1.5, if w.Calm then 0 else 9 -- he feels it: two seconds of rush (0.6 until 2026-12-31)
		wings(w, "open")
	end
	if t >= CHEER then
		settle(w)
		return
	end
	if w.Mine then
		local k = w.Scale * (1 + (c.Grow - 1) * smooth(t / 0.45)) * (1 + 0.42 * (if t < 0.45 then smooth(t / 0.45) else 1 - smooth((t - 0.75) / 0.7)))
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
	local list, def = WorkshopFx.For(lp, false), WingsConfig.List[w.Tier]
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
-- pair of the same wings grows on the copy itself (Grow)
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
		r.LightEmission, r.LightInfluence, r.Transparency, r.ZOffset = 0.5, 0, NumberSequence.new(0), -1
		t.A.Parent, t.B.Parent, r.Parent = place.Wire, place.Wire, place.Wire
	end
	t.From, t.To, b.Tie = a, b, t
	t.Beam.Color = ColorSequence.new(place.Coin.Light:Lerp(WHITE, 0.45))
	tie(t)
	t.Beam.Enabled = true
end
local function drop(list, i)
	local it = table.remove(list, i)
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
-- where the lines lead at place s: x and y between the two coins there. He follows it by himself, and his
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

-- lines and storm clouds, set down ahead as far as he sees
local function lay(w)
	local run, wind = w.Run, Rules.Wind(w.Run)
	if w.Paused then
		w.Head = math.max(w.Head, w.S + 1.6 * wind) -- when it goes on the first line needs a moment to come
		return
	end
	while w.Head < w.S + math.min(FAR, SEEN * wind) do
		local ph, last = Rules.Next(run), nil
		for i, c in ph.Coins do
			local it = add(w, "Coin", w.Head + c.T * wind, c, i)
			if last then
				bind(last, it)
			end
			last = it
			table.insert(w.Way, it)
		end
		for _, c in ph.Storms do
			add(w, "StormPuff", w.Head + c.T * wind, c, 0)
		end
		w.Head += ph.Seconds * wind
	end
end

local function hit(w, it)
	w.HitAt, w.Spin, w.Safe = w.Clock, if it.X > w.X then 1 else -1, w.Clock + 1
	w.VAhead -= 86
	w.Slow = 0.3
	w.Boost = 0
	act(w, "tumble", 0.08)
	w.D.Face("wince")
	w.D.Mark("stars")
	FXKit.play(place.Fx.Hit, CFrame.new(at((w.X + it.X) / 2, (w.Y + it.Y) / 2, it.S)), RGB(122, 98, 214), 1, nil, FXKit.Global)
	State.Signals.CameraShake:Fire(0.4, 0.35)
	sfx("CloudHit", { Volume = 0.8 })
	sfx("BodyThud", { Volume = 0.55 })
	w.OnHit()
end

local function caught(w, it)
	it.Got = w.Clock
	it.DX, it.DY = 0.15 * (it.X - w.X), 0.15 * (it.Y - w.Y) -- it was drawn to him already
	FXKit.play(place.Fx.Catch, CFrame.new(w.At), place.Coin.Light:Lerp(WHITE, 0.25), 1, nil, FXKit.Global)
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
				drop(w.Items, i)
			else
				put(it.Kit, CFrame.new(w.At + V(it.DX, it.DY, 0) * (1 - u) - V(0, 0, 3)) * FACE * CFrame.Angles(0, it.Turn + 6 * u, 0), unit * SMALL * (1 - 0.9 * u))
			end
		elseif left < -60 then
			drop(w.Items, i)
		elseif it.Name == "Coin" then
			if left < 280 or age < 0.4 then
				local dx = it.X - w.X
				local k = smooth(1 - left / 42) * smooth((reach + 3 - math.abs(dx)) / 3) * 0.85
				it.Turn = w.Clock * 2.6 - it.S * 0.03 -- they turn together, in a wave down the line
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

---------------------------------------------------------------------------------------------------- the gust

-- MEGA GUST, every time the gauge is full, and the golden one every fifth time (2027-01-01, owner: "The mega gust cutscene doesnt look the best"; it was a
-- line of text, and then a second of solid cloud over the whole picture). He steers on all the time:
--   to SLAM    the wind comes from behind the lens, ribbons of it that wind round him; his wings are drawn open and the lens draws a breath
--   SLAM       they strike: a ring of blocks runs out, he shoots ahead, and the lens widens with it
--   then       the ribbons overtake him and lose puffs of see-through cloud, and the coins it has torn along whirl into him one after the other
-- The middle of the picture, where he and the next line are, stays free all the time
function WindTunnel.Gust(jackpot)
	local w = open
	if not w or w.Fall then
		return
	end
	local old = w.Gust
	if old then -- (one comes every five seconds at the most)
		for i = #old.Coins, 1, -1 do
			drop(old.Coins, i)
		end
	end
	local g = { T = 0, Gold = jackpot, For = if jackpot then GOLDEN else GUST, Coins = {}, Side = if w.Rng:NextNumber() < 0.5 then -1 else 1 }
	w.Gust = g
	local n = math.floor((if jackpot then 14 else 8) * FXKit.DeviceScale + 0.5)
	for i = 1, n do
		local k = table.remove(place.Free.Coin) or coin()
		k.Halo.Enabled = true
		table.insert(g.Coins, { Kit = k, Name = "Coin", N = i, At = SLAM + 0.32 + 0.62 * i / n * (if jackpot then 1.5 else 1), Turn = 2.4 * i })
	end
	for i, r in place.Ribbons do
		r.Trail:Clear()
		local c = if jackpot and i % 2 == 1 then RGB(255, 214, 96) else r.Color
		r.Trail.Color = ColorSequence.new(c)
		if r.Puffs then
			r.Puffs.Color = ColorSequence.new(c:Lerp(WHITE, 0.4))
		end
	end
	w.D.Face("laugh")
	settle(w)
	wings(w, "open")
	sfx("StormGust", { Volume = 0.34 })
end

local function slam(w, g)
	local color = if g.Gold then RGB(255, 214, 60) else UITheme.Colors.Cyan
	local here = CFrame.new(w.At)
	wings(w, "beat")
	w.Boost = if g.Gold then 1.3 else 0.9
	FXKit.play(place.Fx.Ring, here, color, 1, nil, FXKit.Global)
	FXKit.play(if g.Gold then place.Fx.Jackpot else place.Fx.Mega, here, color, 1, nil, FXKit.Global)
	FXKit.kick(if g.Gold then 0.9 else 0.45, 0.35, color)
	Impact.Hit(if g.Gold then 1 else 0.5, color)
	sfx("WingSlam", { Volume = 0.5 })
	sfx(if g.Gold then "Fanfare" else "RingChime", { Volume = if g.Gold then 0.7 else 0.5 })
end

-- how many degrees wider the lens is for it: a breath in, the kick, and slowly back
local function kick(g)
	local t, most = g.T, if g.Gold then 17 else 12
	return most * (if t < SLAM then -0.35 * smooth(t / SLAM) elseif t < SLAM + 0.14 then -0.35 + 1.35 * smooth((t - SLAM) / 0.14) else math.exp(-3 * (t - SLAM - 0.14)))
end

local function gust(w, dt)
	local g = w.Gust
	if not g then
		return
	end
	g.T += dt
	if g.T >= SLAM and not g.Hit then
		g.Hit = true
		slam(w, g)
	end
	local s, low = w.S + w.Ahead, 0.8 -- the ribbons' rings are a little lower than wide, as the picture is
	for i, r in place.Ribbons do
		local u = (g.T - 0.045 * (i - 1)) / 1.05
		local on = u > 0 and u < 1
		if on then
			local ahead = -46 + 180 * u ^ 1.7 -- from behind the lens round him, and off far before him
			local a = r.Turn + g.Side * 2 * math.pi * 2.3 * u
			local out = 9.5 + 10 * (1.8 * u - 1) ^ 2
			local p = V(w.X * 0.9 + math.cos(a) * out, w.Y + math.sin(a) * out * low, zero - s - ahead)
			r.A.Position, r.B.Position = p, p + V(-math.sin(a), math.cos(a), 0) * r.Wide
			if r.Puffs then
				r.Puffs.Speed = NumberRange.new(0.8 * w.Fly, 1.1 * w.Fly) -- the wind takes them along with him
				r.Puffs.Enabled = ahead > -8
			end
		elseif r.Puffs then
			r.Puffs.Enabled = false
		end
		r.Trail.Enabled = on
	end
	for i = #g.Coins, 1, -1 do -- they whirl round him, closer and closer
		local c = g.Coins[i]
		local left = c.At - g.T
		if left <= 0 then
			drop(g.Coins, i)
			FXKit.play(place.Fx.Catch, CFrame.new(w.At), place.Coin.Light:Lerp(WHITE, 0.25), 1, nil, FXKit.Global)
			sfx("TrainNote", { Pitch = 2 ^ (SCALE[(c.N - 1) % #SCALE + 1] / 12), Volume = 0.3 })
			w.OnWhirl()
		else
			local k = math.clamp(left / 0.72, 0, 1)
			local a, out, grown = c.Turn + g.Side * 7.5 * (1 - k), 16 * k ^ 0.8, smooth((0.8 - left) / 0.16)
			put(c.Kit, CFrame.new(w.At + V(math.cos(a) * out, math.sin(a) * out * low, -16 * k)) * FACE * CFrame.Angles(0, c.Turn + 9 * g.T, 0), c.Kit.Unit * 0.62 * (0.45 + 0.55 * k) * math.max(grown, 0.01))
			shine(c.Kit, math.max(HALO * 0.55 * k * grown, 0.1))
		end
	end
	if g.T >= g.For and #g.Coins == 0 then
		w.Gust = nil
		w.D.Face("calm")
	end
end

function WindTunnel.Heat(h)
	local aura = open and place.Fx.Aura
	if aura then
		local on = h > 0
		aura.Enabled = on
		if on then
			aura.Rate = (6 + 26 * h) * FXKit.DeviceScale
			aura.Color = FXKit.hot(UITheme.Colors.Cyan:Lerp(RGB(255, 214, 60), h))
		end
	end
end

function WindTunnel.Grow(level)
	local w = open
	if w then
		settle(w)
		w.SizeLevel = level
		w.Cheer = { T = 0, Grow = WorkshopConfig.Value("WingSize", level).Scale / WorkshopConfig.Value("WingSize", level - 1).Scale }
	end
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

-- what stands `ahead` studs before him wears the colours of the gear, or already those of the next one (change)
local function paint(w, b, ahead, ring)
	local k = if w.Turn and ahead < WAVE * w.Turn.T then w.Turn.To else w.Look
	local L = LOOKS[k]
	if b.L ~= k then
		b.L, b.Q = k, nil
		if ring then
			b.Kit.Glow.Color = lit(WHITE:Lerp(L.Ring, 0.75))
		end
	end
	tone(b, if ring then WHITE:Lerp(L.Ring, 0.35) else L.Bank, ahead) -- (the rings: bronze near him and lighter toward the end: gold is what he is after)
end

-- banks, floor, islands, rings, clouds, streaks: what is behind the lens goes ahead again. all = the place was set back, everything moves
local function valley(w, all)
	for _, b in place.Banks do
		local fresh = false
		while b.N * place.Row < w.S - BACK do
			b.N += place.Rows
			fresh = true
		end
		paint(w, b, b.N * place.Row - w.S)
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
		paint(w, f, f.N * TILE - w.S + 20)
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
		paint(w, r, r.N * HOOP - w.S, true)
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
	local on = 26 + 8 * w.Run.Gear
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
	local f = w.Film
	back, up, down = back * (1 + (FILM_BACK - 1) * f), up * (1 + (FILM_UP - 1) * f), down * (1 - 0.55 * f)
	local x = w.CamX * math.max(1 - fit, 0.04 + 0.5 * f) + f * FILM_SIDE * math.sin(w.Clock * 0.31)
	local p = at(x, 0.6 * w.CamY + up, w.S - back - 2 * w.Boost)
	local look = p + V(-f * FILM_SIDE * 0.9 * math.sin(w.Clock * 0.31) + w.Lead, -math.tan(down) * 50, -50)
	return CFrame.lookAt(p, look) * CFrame.Angles(0, 0, if w.Calm then 0 else w.Roll * (0.16 + 0.1 * f)), w.Wide + w.Punch + (if w.Gust and not w.Calm then kick(w.Gust) else 0)
end

local function view()
	return eye, lens
end

-- Aim Assist: how many studs beside his aim he flies now. It pulls him to the line, and out of the way of the storm cloud ahead of him.
-- s = the place he steers for, lineX = where the line leads there
local function help(w, aim, s, lineX, dt)
	local goal, last = 0, w.Way[#w.Way]
	if w.Aid and dt > 0 then
		w.Hand += ((aim - (w.Aimed or aim)) / dt - w.Hand) * toward(20, dt)
		local to, storm = if last and last.S >= s then lineX else nil, nil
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
	local w = { Run = o.Run, Hip = o.Hip, SizeLevel = o.SizeLevel or 0, Calm = o.Calm == true, OnCatch = o.OnCatch, OnHit = o.OnHit, OnWhirl = o.OnWhirl, Rng = Random.new(),
		Clock = 0, S = 0, X = 0, Y = -2, VX = 0, VY = 0, Ahead = -5, VAhead = 0, CamX = 0, CamY = -2, Fly = Rules.Wind(o.Run), Boost = 0.5, Slow = 1, Punch = 6, Wide = 60,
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
		local k = if w.Paused then 0.7 elseif w.Run.Idle then 0.95 + 0.08 * w.Run.Gear else 1.05 + 0.13 * w.Run.Gear + 0.5 * w.Boost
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
	local run = w.Run
	change(w, dt)
	-- how fast
	local goal = Rules.Wind(run)
	w.Wide += (60 + 1.6 * (run.Gear - 1) - w.Wide) * (if dt > 0 then toward(1.5, dt) else 1)
	w.Boost *= math.exp(-1.7 * dt)
	w.Punch *= math.exp(-3 * dt)
	w.Slow += (1 - w.Slow) * toward(2.6, dt)
	w.Fly += ((if w.Paused then 0 else goal * w.Slow * (1 + w.Boost)) - w.Fly) * toward(5, dt)
	local was = w.S + w.Ahead
	w.S += w.Fly * dt
	-- where he is: he follows the hand or, by himself, the line, and leans into it; a spring is a little late, so he looks ahead
	local there = w.S + w.Ahead + 2 / HAND * w.Fly
	local gx, gy = way(w, there)
	w.Aid = aim ~= nil and State.Settings.AimAssist ~= false
	if not aim then
		w.Aimed, w.Hand, w.Help = nil, 0, 0
	end
	gx = Rules.Goal(run, if aim then aim + help(w, aim, there, gx, dt) else nil, gx, dt)
	gy = math.clamp(gy, -Rules.RISE, Rules.RISE)
	w.X, w.VX = spring(w.X, w.VX, math.clamp(gx, -Rules.REACH, Rules.REACH), HAND, 1, dt)
	w.Y, w.VY = spring(w.Y, w.VY, gy, HAND, 1, dt)
	w.Ahead, w.VAhead = spring(w.Ahead, w.VAhead, 6 * w.Boost, 6, 0.8, dt) -- a gust throws him forward, and he stays large
	local ux, uy = math.clamp(w.VX / 58, -1, 1), math.clamp(w.VY / 45, -1, 1)
	w.Roll, w.VRoll = spring(w.Roll, w.VRoll, -ux * 0.72, 9, 0.55, dt)
	w.Yaw, w.VYaw = spring(w.Yaw, w.VYaw, -ux * 0.26, 8, 0.65, dt)
	w.Pitch, w.VPitch = spring(w.Pitch, w.VPitch, uy * 0.3, 8, 0.65, dt)
	w.CamX += (w.X - w.CamX) * toward(8, dt)
	w.CamY += (w.Y - w.CamY) * toward(8, dt)
	-- the lens turns a little to where the coins lead, and comes nearer while nobody steers
	w.Alone = if aim or w.Paused or w.Fall then 0 else w.Alone + dt
	w.Film += ((if w.Alone > FILM_AFTER then 1 else 0) - w.Film) * toward(if w.Alone > FILM_AFTER then 0.9 else 3.5, dt)
	local ahead = way(w, w.S + 110)
	w.Lead += (math.clamp((ahead - w.X) * 50 / 110, -10, 10) * (0.22 + 0.4 * w.Film) - w.Lead) * toward(1.6, dt)
	w.At = at(w.X + 0.35 * math.sin(w.Clock * 1.3), w.Y + 0.3 * math.sin(w.Clock * 2.1), w.S + w.Ahead)
	if w.Fall then
		w.Fall += dt
		w.At -= V(0, 46 * w.Fall * w.Fall, 0)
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
		for _, r in place.Ribbons do
			r.Trail:Clear()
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
			spun = -w.Spin * 2 * math.pi * (1 - (1 - t / 0.62) ^ 2)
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
	local f = if w.Wings == "beat" then math.cos(w.BeatT * 1.35 * 2 * math.pi) else 0
	BodyPose.FlightAdd(w.Add, w.Clock, w.Roll * 0.5, w.Pitch * 0.5, w.Yaw * 0.5, f, 1, 0.4, body:VectorToObjectSpace(Vector3.yAxis))
	eye, lens = lookOf(w)
	watchWings(w, dt)
	w.D.Put(body, eye.Position)
	-- the place
	lay(w)
	items(w, was, w.S + w.Ahead)
	gust(w, dt)
	valley(w, nil)
	for _, n in { "Catch", "Shine", "Ring", "Mega", "Jackpot" } do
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
		w.Fall, w.Paused = 0, true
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

function WindTunnel.Auto(into)
	local w = open
	if not w then
		return 0
	end
	local best = nil
	for _, it in w.Items do
		if into == "Storm" and it.Name == "StormPuff" and not it.Done and it.S > w.S + 6 and (not best or it.S < best.S) then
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
	return { Open = true, Moved = most, S = w.S, X = w.X, Y = w.Y, Fly = w.Fly, Gear = w.Run.Gear, Look = w.Look, Items = #w.Items, Storms = storms, Paused = w.Paused == true, Cheer = w.Cheer ~= nil, Gust = w.Gust and w.Gust.T or -1, Help = w.Help,
		Wide = (on(Rules.REACH, w.Y, s)) - l, Low = low, Side = (on(w.X, w.Y, s)) - 0.5, Film = w.Film, Far = select(2, on(0, 0, w.S + 3000)),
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
		drop(w.Items, i)
	end
	for i = if w.Gust then #w.Gust.Coins else 0, 1, -1 do
		drop(w.Gust.Coins, i)
	end
	for _, r in place.Ribbons do
		r.Trail.Enabled = false
		r.Trail:Clear()
		if r.Puffs then
			r.Puffs.Enabled = false
		end
	end
	swell(0)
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
