--!nocheck
-- Cine/BossWays/SirenManatee (docs/BOSS_REVEALS.md): a night sea without wind, so still that it is a mirror, under a low moon. Her sign is a conch as tall as a tower on a reef; its mouth begins to
-- glow and hums, and rings run over the water. 3 Behind the reef the sea sinks, ring after ring, and opens like a crater; water falls down its steps, and deep in it a flank turns with bands
-- of light. 4 Down there: she turns on herself like a tower, a flipper passes the lens, an eye comes round. 5 The water closes and stands up as she rises in the middle of the ring. 6 No lightning:
-- the light of the moon falls into her crown, and she calls. Her home is a drowned cathedral. Everything here is slow and nothing is torn: she is the calm of the sea, and then all of it.
-- The mirror: reef and conch stand on their heads under a flat see-through sea, and under its horizon the sky is painted upside down.
-- Models: tools/art/boss_sets/SirenManatee.py, skies: tools/boss_skies/SirenManatee.py
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Flight = script.Parent.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Shine = require(Flight:WaitForChild("Shine"))
local LuckMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LuckMath"))
local Sets = require(script.Parent.Parent:WaitForChild("Sets"))
local Stage = require(script.Parent.Parent:WaitForChild("BossStage"))

local TX = FXKit.T
local V, CF, ANG, RGB, rad, PI = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad, math.pi
local smooth, span = Sets.Smooth, Sets.Span
local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local INSIDE, HIGH = Stage.INSIDE, Stage.HIGH

local LIGHT, CORAL, PALE = RGB(255, 180, 148), RGB(255, 92, 100), RGB(255, 238, 222)
local TIDE = RGB(64, 226, 206) -- the light of her body
local PEARL = RGB(176, 142, 138) -- the light of the conch as a neon part has to have it
local SEA = RGB(15, 62, 74)
local SPRAY = RGB(206, 236, 230)
local STAND = V(-17, 7.5, 9)
local HOLE = V(34, 0, -190) -- the middle of the ring
local DEEP = { [0] = -118, -104, -84, -62, -40, -20, 0 } -- how far each ring sinks, from the middle outward
local EDGE = { [0] = 0, 30, 52, 74, 96, 118, 142 } -- where each begins (SirenManatee.py)
local MOON = { { 13, 14 }, { -13, 14 }, { 6, 14 }, { 14, 46 }, { -1, 34 }, { 27, 40 } } -- where the moon stands in each picture: degrees to the right of -Z, over the horizon. It is painted at 14 in STILL and at 36 in the others
local STILL = { "107327933909934", "123885910296103", "105507702405805", "138751711294199", "118662829751609", "114457357761110" } -- SirenManateeStillGrey: the low moon, and its mirror under the horizon

-- a ring of light on the water: a flat picture that grows. Play(T, t0, at, r0, r1, seconds, how much)
local function ripple(w, name, color, bright)
	local p, g, im = Instance.new("Part"), Instance.new("SurfaceGui"), Instance.new("ImageLabel")
	p.Name, p.Transparency, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = "Ripple", 1, true, false, false, false, false
	g.Face, g.LightInfluence, g.Brightness, g.CanvasSize, g.Enabled, g.Parent = Enum.NormalId.Top, 0, bright or 1.6, Vector2.new(512, 512), false, p
	im.BackgroundTransparency, im.Image, im.ImageColor3, im.Size, im.Parent = 1, FXKit.tex(name) or "", color, UDim2.fromScale(1, 1), g
	p.Parent = w.Hold.Parent
	return function(T, t0, at, r0, r1, seconds, much)
		local u = (T - t0) / seconds
		g.Enabled = u > 0 and u < 1
		if g.Enabled then
			local r = r0 + (r1 - r0) * (1 - (1 - u) ^ 1.6)
			p.Size, p.CFrame = V(2 * r, 0.1, 2 * r), w.Space * CF(at)
			im.ImageTransparency = 1 - math.min(u / 0.12, 1) * (1 - u) ^ 1.1 * (much or 0.8)
		end
	end
end

-- a soft ring in the air that turns to the lens: (at, size, how much of it shows)
local function airring(w, color)
	local a, g, im = Instance.new("Attachment"), Instance.new("BillboardGui"), Instance.new("ImageLabel")
	a.Parent = w.Hold
	g.LightInfluence, g.Brightness, g.Enabled, g.Adornee, g.Parent = 0, 1.2, false, a, a
	im.BackgroundTransparency, im.Image, im.ImageColor3, im.Size, im.Parent = 1, FXKit.tex("vfx_airring") or "", color, UDim2.fromScale(1, 1), g
	return function(at, size, much)
		g.Enabled = much > 0.01
		if g.Enabled then
			a.Position, g.Size, im.ImageTransparency = at, UDim2.fromScale(size, size), 1 - much
		end
	end
end

local function build(w, S, home)
	local few, A = S.few, w.air
	S.reef = w.Prop("SirenManateeReef", CF())
	S.below = w.Prop("SirenManateeBelow", CF())
	S.belowLit = Sets.Parts(S.below, "GlowSign")
	S.rock = w.Prop("SirenManateeReef", CF(64, -0.6, -88) * ANG(0, 0.5, 0), 0.34) -- what he stands on as she rises
	S.rock4 = w.Prop("SirenManateeReef", CF(INSIDE + V(-35, -1, 3)) * ANG(0, 1.9, 0), 0.34)
	S.rings, S.tone = {}, {}
	for i = 0, 6 do
		S.rings[i] = w.Prop("SirenManateeRing" .. i, CF(HOLE))
	end
	-- the sea: one sheet that one sees through while it is a mirror, four round the hole once it opens, a pool down in it
	local function sheet(x0, x1, z0, z1, y, clear)
		local p = Instance.new("Part")
		p.Name, p.Size, p.CFrame, p.Color, p.Material = "Sea", V(x1 - x0, 0.2, z1 - z0), w.Space * CF((x0 + x1) / 2, y - 0.1, (z0 + z1) / 2), SEA, Enum.Material.SmoothPlastic
		p.Transparency, p.Reflectance = clear or 0, if clear then 0.06 else 0.24
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Parent = true, false, false, false, false, w.Folder
		return p
	end
	S.mirror = { sheet(-1000, 1000, -1690, 330, 0, 0.42) }
	local x, z = HOLE.X, HOLE.Z
	S.open = { sheet(x - 1000, x - 148, -1690, 330, 0), sheet(x + 148, x + 1000, -1690, 330, 0), sheet(x - 148, x + 148, z + 148, 330, 0), sheet(x - 148, x + 148, -1690, z - 148, 0) }
	S.pool = { sheet(-60, 60, INSIDE.Z - 60, INSIDE.Z + 60, INSIDE.Y) }
	-- rings that run over the water: of light from the mouth of the conch, plain ones where something moves
	S.hum, S.wave = {}, {}
	for i = 1, 5 do
		S.hum[i] = ripple(w, "vfx_ring_hd", LIGHT, 2)
	end
	for i = 1, 3 do
		S.wave[i] = ripple(w, "vfx_ring_hd", RGB(170, 232, 226), 1.6)
	end
	S.lace = { Stage.Foam(w, { Color = SPRAY, Alpha = 0.7 }), Stage.Foam(w, { Color = SPRAY, Alpha = 0.7 }) }
	S.breath = {} -- the hum in the air
	for i = 1, 4 do
		S.breath[i] = airring(w, PALE)
	end
	S.warm = w.Light(46) -- the glow on the reef, later in her throat
	S.warm.Color = CORAL
	-- soft light from below: on the reef, on her flank down in the ring, on her muzzle as she rises and at home. Each stands and burns from the beginning: the engine
	-- needs about a second until a lamp lights anything (what is seen before that has the sun in Suns)
	for _, q in { { V(6, 14, 40), 0.9 }, { INSIDE + V(-22, 18, 40), 2 }, { INSIDE + V(26, 12, 34), 1.6 }, { HOLE + V(-8, 34, 74), 1.7 }, { HIGH + V(-4, 66, 58), 1.5 } } do
		local l = w.Light(60)
		l.Color, l.Brightness, l.Parent.Position = RGB(176, 226, 222), q[2], w.Space * q[1]
	end
	-- water that falls over the lip of the ring, all round
	S.falls = {}
	for i = 1, if few then 18 else 36 do
		local wide = i % 2 == 0
		S.falls[i] = Stage.Stream(w, { Tex = if wide then Stage.SPRAY else Stage.STRANDS, Tile = if wide then 70 else 110, Speed = 1 + 0.22 * (i % 4), W0 = 30, W1 = 44, Segments = 14, Glow = 0.32, Color = ColorSequence.new(RGB(196, 238, 230), RGB(52, 128, 134)),
			Fade = { 0, 0.75, 0.12, 0.36, 0.6, 0.62, 1, 1 } })
	end
	S.walls = { Stage.Splash(w, if few then 7 else 12, { Color = SPRAY }), Stage.Splash(w, if few then 5 else 9, { Color = SPRAY }) }
	S.throw = Stage.Spray(w, 12, SPRAY, RGB(120, 190, 190))
	S.haze = { Stage.Mist(w, { High = 60, Color = RGB(60, 128, 132), Speed = 0.04, Tile = 260, Glow = 0.1 }), Stage.Mist(w, { High = 44, Color = RGB(40, 100, 110), Speed = -0.05, Tile = 200, Glow = 0.1 }) } -- deep in the ring
	local deep = w.Light(0).Parent
	S.deepAt, S.deep = deep, Shine.Halo(deep, { Color = TIDE, Size = 170, Alpha = 0.55 })
	-- pearls of light that rise from the water: close before the lens instead of the storm's streaks
	local pearls = w.Emitter(CF(), V(17, 10, 4), { tex = FXKit.tex("vfx_blur_fb") or TX.glow, book = "pick", grid = 2, rate = 5, life = NumberRange.new(1.6, 2.6), size = FXKit.seq({ 0.25, 0.5, 0.5 }, 0.3), alpha = FXKit.fade(0.55, 0.3, 0.6), speed = NumberRange.new(0.1, 0.4), accel = V(0.05, 0.35, 0), light = 0.7,
		color = ColorSequence.new(PALE) })
	A.near = function(on)
		on = on and not w.Calm
		pearls.Enabled = on
		if on then
			pearls.Parent.CFrame = workspace.CurrentCamera.CFrame * CF(0, -1, -9)
		end
	end
	-- no lightning over this sea: the light of the moon gathers and falls into her crown
	local quiet = { Play = function()
		return 0
	end }
	local moon = {}
	for i, q in { { 46, 26, 0.55 }, { 17, 9, 0.12 } } do
		moon[i] = Stage.Stream(w, { Tex = TX.beamSoft, Tile = 160, Speed = 1.6, W0 = q[1], W1 = q[2], Segments = 12, Glow = 1, Color = if i == 1 then LIGHT else WHITE, Fade = { 0, 1, 0.2, q[3] + 0.2, 0.9, q[3], 1, 0.6 } })
	end
	A.strikes = { { Play = function(T, t0, from, to)
		local t = T - t0
		local k = if w.shot ~= 6 or t < 0 then 0 elseif w.Calm then 0.7 else smooth(span(t, 0, 0.12)) * (1 - smooth(span(t, 0.3, 1.15)))
		for i, m in moon do
			m.x.Enabled = k > 0.02
			if k > 0.02 then
				local d = (to - from) / 3
				m.At(from, from + d, to - d, to)
				m.x.Width0, m.x.Width1, m.x.Brightness = ({ 96, 34 })[i] * k, ({ 48, 14 })[i] * k, 0.4 + 0.9 * k
			end
		end
		return k
	end }, quiet, quiet }
	A.sparks = quiet
	-- her home
	home("SirenManateeFloor", CF())
	local glass = { GlowPearl = RGB(82, 108, 108), GlowCoral = RGB(112, 88, 86), GlowSea = RGB(42, 72, 82), GlowRose = RGB(112, 90, 84) }
	local list = { { "Rose", CF(0, -4, -64), 1.5 } }
	for i, q in { { 128, -24, 58, 1.3 }, { 172, 40, 60, 1.45 } } do
		for _, side in { -1, 1 } do
			table.insert(list, { "Bay", CF(q[1] * side, -4, q[2]) * ANG(0, -rad(q[3]) * side, 0), q[4] })
		end
	end
	for _, q in list do
		local m = home("SirenManatee" .. q[1], q[2], q[3])
		for key, c in glass do
			Sets.Paint(Sets.Parts(m, key), if q[1] == "Rose" then c:Lerp(RGB(150, 146, 138), 0.3) else c)
		end
	end
	for _, q in { { -92, 10, 0.4, 1.4 }, { 104, 26, 2.2, 1.5 }, { 78, -22, 1.2, 1.2 }, { -66, -26, 2.6, 1.1 }, { 66, 74, 0.2, 0.7 } } do
		home("SirenManateeCoral", CF(q[1], 0, q[2]) * ANG(0, q[3], 0), q[4])
	end
	home("SirenManateeBench", CF(-38, 0, 74) * ANG(0, 0.5, 0.05), 1)
	S.nets = Stage.Caustics(w, { { HIGH + V(0, 3, 40), 110 }, { HIGH + V(0, 3, -50), 110 } }, RGB(190, 255, 236))
end

-- the rings: top of each one at this moment (set space, 0 = the sea lies still)
local function sunk(i, T, K)
	return DEEP[i] * smooth(span(T, K.open + 0.13 * i, K.open + 1.05 + 0.13 * i))
end

local d
d = {
	Id = "SirenManatee",
	Light = LIGHT, High = CORAL, Pale = PALE, EyeLight = RGB(255, 236, 200), LampColor = RGB(150, 224, 226), White = RGB(236, 226, 214), Dark = RGB(6, 24, 38),
	Dead = 0.08, Burn = 0.86,
	Chance = "1 in " .. LuckMath.FormatOneIn(LuckMath.ShownOneIn(nil, { SpeciesId = "SirenManatee", SizeTier = "Normal", MutMod = "None" })),
	-- its own seconds: the sea begins to sink, she shows in it; the water closes
	Times = { open = 4.14, show = 5.1, close = 7.7 },
	Stills = { 1.6, 3.9, 5.9, 7.4, 8.75, 9.95, 13 },
	Sign = { At = V(0, 9, 0), Fire = V(2, 28, 16), Behind = V(0, 16, -40), Tint = RGB(176, 184, 206), Sleep = { RGB(58, 34, 52), RGB(58, 34, 52) } },
	Stand = STAND,
	Sky = { "113190274398742", "99011328075135", "78223991347762", "95081854951576", "121070573883897", "122743550848502" }, -- Bk Dn Ft Lf Rt Up
	GreySky = { "125940492229295", "119843787821429", "133238925197578", "97288902573888", "111142720342949", "140009361542086" },
	HomeSky = { "76343370467642", "110034071609354", "71866547786505", "109776722150783", "100692624986963", "91656328301674" },
	EyeAt = function(_, shot)
		return Stage.Toward(MOON[shot][1], MOON[shot][2])
	end,
	SkyTurn = function(_, _, shot)
		return ANG(0, -rad(MOON[shot][1]), 0) * ANG(rad(MOON[shot][2] - (if shot <= 3 then 14 else 36)), 0, 0)
	end,
	Suns = { { 10.6, -25, 1.3 }, { 10.6, -25, 1.3 }, { 14.6, 40, 1.4 }, { 9.6, 68, 1.2 }, { 15.2, 10, 1.7 }, { 9.4, 70, 2 } },
	Storm = { ClockTime = 10.6, Brightness = 1.3, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(84, 124, 136), OutdoorAmbient = RGB(92, 134, 146), AtmosphereDensity = 0.27, AtmosphereColor = RGB(120, 176, 178), AtmosphereDecay = RGB(70, 90, 110) },
	HallLat = 80, -- low and from the front: her muzzle hangs down and would be black
	Hall = { ClockTime = 10.6, Brightness = 2, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(98, 150, 152), OutdoorAmbient = RGB(106, 158, 160), AtmosphereDensity = 0.24, AtmosphereColor = RGB(70, 168, 170), AtmosphereDecay = RGB(24, 86, 100) },
	Mist = RGB(120, 172, 176), MistMuch = 0.3, MistSpeed = 5,
	Grade = { Tint = RGB(236, 246, 246), Contrast = 0.07, Saturation = -0.06, Brightness = 0, In = 0.05 },
	Air = function() -- sparks of the sea that rise from the water
		return { tex = TX.glow, Box = V(150, 50, 120), rate = 34, life = NumberRange.new(2.4, 4), size = FXKit.seq({ 0.25, 0.5, 0.25 }, 0.2), alpha = FXKit.fade(0.15, 0.25, 0.6), speed = NumberRange.new(0.2, 0.8), accel = V(0, 0.8, 0), light = 0.9, color = ColorSequence.new(RGB(150, 255, 232)) }
	end,
	HomeAir = function()
		return { tex = TX.dust or TX.glow, Box = V(140, 90, 120), rate = 30, life = NumberRange.new(3, 5), size = FXKit.seq({ 0.3, 0.5, 0.3 }, 0.2), alpha = FXKit.fade(0.2, 0.2, 0.6), speed = NumberRange.new(0.4, 1.4), accel = V(0, 0.7, 0), light = 0.8, color = ColorSequence.new(RGB(214, 255, 240)) }
	end,
	Build = build,
	Sounds = { bed = "BedLagoon", cue = "CueMagic", wake = "CrystalRing", choir = "ChoirSwell", light = "WhooshLow", voice = "VoiceElephant", home = "BedLagoon" },
	VoicePitch = 0.46,

	Rim = "Body", RimWide = 1.25,
	Drips = { "FinL", "FinR", "WingL", "WingR", "Mouth" },
	Floaters = { Tex = TX.bubble, Color = RGB(226, 255, 246), Rise = 2.4 },
	Wind = V(4, 3, 0), ShaftMuch = 0.3, ShaftColor = RGB(255, 226, 204), FoamColor = SPRAY,
	Banks = { { 0.55, 0.5, 0.12, 0 }, { 0.4, 0.35, 0.1, 0 }, { 0.35, 0.2, 0, 0 }, nil, { 0.55, 0.4, 0.3, 0.2 }, { 0.5, 0.3, 0.2, 0.2 } },
	EyeSize = 17, LampMuch = 1.5,
	Lens = { From = HOLE + V(-54, 5, 142), To = HOLE + V(-44, 7, 126), Sky = 16, Mm = { 27, 18 } },
	Gape = 34,
	Maw = V(0, -12, -8),
	Stroke = { From = HOLE + V(90, 460, -50), To = { "Crown", "Crown", "Crown" } },
	Home = { At = V(0, -2, -4), Turn = -4, Him = V(-37, 6.2, 76), HimTurn = -20 },
	Poses = {
		rise = { Head = { 16 }, Jaw = { -18 }, FinL = { 0, -12, -26 }, FinR = { 0, 12, 26 } },
		struck = { Head = { 13 }, Jaw = { -18 }, FinL = { 0, -12, -18 }, FinR = { 0, 12, 18 } },
		roar = { Head = { -22 }, Jaw = { 26 }, FinL = { 0, -12, 10 }, FinR = { 0, 12, -10 } },
		gulp = { Head = { -14 }, Jaw = { 32 }, FinL = { 0, -12, 4 }, FinR = { 0, 12, -4 } },
		home = { Head = { 2 }, Jaw = { -12 }, FinL = { 0, -8, 6 }, FinR = { 0, 8, -6 } },
	},
	Breath = function(m)
		local b = m.breath
		return {
			Body = { -0.6 * b, 0.7 * m.tremble }, Head = { 1.6 * math.sin(1.7 * m.T - 0.7), 0, (if m.home then 3 else 2) * math.sin(0.8 * m.T) + 1.2 * m.tremble }, Jaw = { if m.home then 3 * b else 0 },
			FinL = { 3 * b, 0, 4 * math.sin(1.7 * m.T - 1) }, FinR = { 3 * b, 0, -4 * math.sin(1.7 * m.T - 1) }, Tail2 = { 0, 0, 4 * math.sin(1.1 * m.T) }, Fluke = { 0, 0, 7 * math.sin(1.1 * m.T - 0.8) },
		}
	end,
	Root = function(w, T, shot, K) -- one long rise that never stops, slower and slower
		local up = 1 - (1 - span(T, K.rise - 0.15, K.bolt)) ^ 2.4
		return CF(HOLE + V(0, -150 + 134 * up, 0)) * ANG(0, PI + (if shot == 5 then 0.7 * (1 - up) else 0), 0)
	end,

	Shots = function(w, K)
		return {
			-- wide, low over the still water: the conch and its mirror; close under its mouth
			{ Cam = { V(-34, 3.4, 206), V(-26, 3.6, 176) }, Look = { V(8, 27, 0), V(7, 25, 0) }, Mm = { 21, 21.5 }, Hand = 0.06, Ease = "Out" },
			{ Cam = { V(30, 8.4, 56), V(25, 8.2, 50) }, Look = { V(4, 37, 4), V(4, 40, 4) }, Mm = { 18, 19 }, Hand = 0.06 },
			-- past the conch to the edge of the ring, and a look down into it
			{ Cam = if w.Calm then { V(54, 33, -38), V(54, 33, -38) } else { V(72, 7, 66), V(68, 15, 4), V(54, 33, -38) }, Look = if w.Calm then { V(34, -52, -196), V(34, -52, -196) } else { V(2, 26, -70), V(30, -4, -180), V(34, -52, -196) }, Mm = { 19, 19 }, Hand = 0.12, Ease = "InOut" },
			-- at the bottom of it, on the water, right before her
			{ Cam = { INSIDE + V(-12, 5, 52), INSIDE + V(-7, 4, 46) }, Look = { INSIDE + V(2, 30, 0), INSIDE + V(2, 38, 0) }, Mm = { 17.5, 18 }, Roll = { -3, 1 }, Hand = 0.12, Ease = "Out" },
			{ Cam = { V(24, 3.2, -34), V(26, 3.4, -44) }, Look = { HOLE + V(4, 40, 0), HOLE + V(4, 56, 0) }, Mm = { 20.5, 21 }, Hand = 0.3, Ease = "Out" },
		}
	end,

	Cues = function(w, K, cue, sound)
		local FX = w.FX
		sound(1.1, "BubbleRise", 0.3, 0.5)
		sound(K.wake + 0.05, "BellToll", 0.35, 0.5)
		sound(K.wake + 0.75, "BellToll", 0.4, 0.45)
		cue(K.open, { Sfx = "HitSub", Opts = { Volume = 0.5, Pitch = 0.7 }, Shake = { 0.5, 1.6 } })
		sound(K.open + 0.2, "SurfRide", 0.4, 0.6)
		sound(K.open + 0.7, "WaterSplash", 0.45, 0.5)
		sound(K.show, "MonsterBreath", 1.4, 0.45)
		sound(K.near, "WhooshLow", 0.45, 0.6)
		sound(K.near + 0.8, "EyeOpen", 0.45, 0.6)
		cue(K.close, { Sfx = "WaterSplash", Opts = { Volume = 0.6, Pitch = 0.45 }, Shake = { 1.1, 1.2 } })
		sound(K.close + 0.1, "DiveWhoosh", 0.4, 0.5)
		sound(K.rise + 0.5, "WaterSplash", 0.5, 0.6)
		sound(K.bolt + 0.05, "HarpGliss", 0.35, 0.7)
		sound(K.roar + 0.1, "ChoirHit", 0.4, 0.7)
		cue(K.roar + 0.05, { Do = function()
			FX.Chunks({ At = w.Space * (HOLE + V(0, 4, 40)), N = 16, R = 50, Dir = UP, Spread = 0.9, Speed = 40, Size = { 1, 3 }, Life = 1.2, G = 60, Near = 9, Colors = { SPRAY, RGB(90, 160, 160), RGB(40, 100, 110) } })
		end })
	end,

	Him = function(w, T, shot, K)
		if shot == 3 then -- at the edge of the reef
			return CF(55, 2.5, -17), HOLE + V(0, -60, 0)
		elseif shot == 4 then
			return CF(INSIDE + V(-34, 2.2, 4)), INSIDE + V(0, 60, 0)
		elseif shot >= 5 then
			return CF(64, 2.4, -89), HOLE + V(0, 80, 0)
		end
		return nil
	end,

	Step = function(w, T, shot, K)
		local S = w.Set
		d.GreySky = if shot <= 3 then STILL else high
		local mirror, open = shot <= 2, shot == 3 or shot == 5 or shot == 6
		w.Show({ S.reef }, shot <= 3)
		w.Show({ S.below }, mirror)
		w.Show(S.mirror, mirror)
		w.Show(S.open, open)
		w.Show(S.pool, shot == 4)
		w.Show({ S.rock }, shot == 5 or shot == 6)
		w.Show({ S.rock4 }, shot == 4)
		S.nets.Show(shot == 7)
		local lit = (0.08 + 0.92 * w.wake) * w.beat
		for _, p in S.signLit do
			p.Color = RGB(58, 34, 52):Lerp(PEARL, lit)
		end
		local function light(l, at, much)
			l.Brightness = much
			l.Parent.Position = w.Space * at
		end
		if shot <= 3 then -- the glow of the conch on the reef, and on him
			light(S.warm, V(2, 32, 28), 0.8 * w.wake * w.beat)
			if shot == 3 then -- its glow stays behind as we go on to the ring
				S.aura.Show(0.7 * (1 - 0.85 * smooth(span(T, K.light + 0.2, K.show))))
			end
		end
		for _, p in S.belowLit do
			p.Color = RGB(40, 28, 44):Lerp(PEARL:Lerp(SEA, 0.25), lit)
		end
		-- the rings of the sea
		local closed = smooth(span(T, K.close, K.close + 0.6))
		for i = 0, 6 do
			local m = S.rings[i]
			local on = shot >= 3 and shot <= 6
			w.Show({ m }, on)
			if on then
				local tone = if shot == 3 then 1 + sunk(i, T, K) / 150 elseif shot == 4 then 0.7 + 0.05 * i else 1 -- darker the deeper
				if S.tone[i] ~= tone then
					S.tone[i] = tone
					for _, p in Sets.Parts(m) do
						p.Color = Stage.Grey(tone)
					end
				end
				local at = HOLE + V(0, sunk(i, T, K), 0)
				local lean = 0
				if shot == 4 then -- seen from its bottom
					at = INSIDE + V(0, DEEP[i] - DEEP[1] - 0.3, 0)
				elseif shot >= 5 then -- it closes, and stands up round her: highest behind her
					local t = T - K.close - 0.38 - 0.07 * math.abs(i - 3)
					local wave = if t < 0 then 0 else math.sin(math.min(t / 0.9, 1) * PI) ^ 1.3
					local high = ({ [0] = 0, 0, 0, 14, 26, 18, 0 })[i]
					at = HOLE + V(0, DEEP[i] * (1 - closed) + (if w.Calm then 0 else high * wave) - 0.3 * i / 6 - 0.2, 0)
					lean = 0.2 * wave * (if i > 1 and i < 6 then 1 else 0)
				end
				m:PivotTo(w.Space * CF(at) * ANG(lean, 0, 0))
			end
		end
		-- rings on the water: something moves far below, then the hum of the conch
		for i, play in S.wave do
			play(if shot == 1 then T else -9, 0.5 + 0.5 * i, V(-34, 0.15, 46), 4, 90, 2.6, 0.5)
		end
		for i, play in S.hum do
			play(if shot == 2 or shot == 3 then T else -9, K.wake + 0.12 + 0.3 * (i - 1), V(2, 0.2 + 0.01 * i, 22), 14, 150, 1.9, 0.75)
		end
		for i, show in S.breath do -- one long breath after the other
			local u = (T - K.wake - 0.1 - 0.36 * (i - 1)) / 1.5
			show(V(2, 29, 19), 14 + 92 * math.clamp(u, 0, 1) ^ 0.8, if shot == 2 and u > 0 and u < 1 then 0.5 * math.min(u / 0.15, 1) * (1 - u) ^ 1.2 else 0)
		end
		if shot <= 2 then
			S.lace[1].Play(T, -6, V(0, 0.25, 6), 74, 90, 60)
		else -- foam that runs out over the sea as the ring closes
			S.lace[1].Play(if shot == 5 or shot == 6 then T else -99, K.close + 0.1, HOLE + V(0, 0.3, 0), 110, 290, 3)
		end
		S.lace[2].Play(if shot == 5 or shot == 6 then T else -99, K.close, V(64, 0.4, -88), 12, 26, 20)
		-- what falls over its lip
		local run = if shot == 3 then smooth(span(T, K.open + 0.55, K.open + 1.3)) elseif shot == 4 then 1 elseif shot == 5 then 1 - closed else 0
		local n = #S.falls
		for i, q in S.falls do
			local a = 2 * PI * (i + 0.3 * math.sin(3 * i)) / n
			q.x.Enabled = run > 0.03 and (shot ~= 3 or math.sin(a) < 0.7) -- (what falls right before the lens would be seen from its end: a wedge)
			if q.x.Enabled then
				local out = V(math.cos(a), 0, math.sin(a))
				local mid = if shot == 4 then INSIDE + V(0, -DEEP[1], 0) else HOLE
				local p0, p3 = mid + out * 146 + UP * 1.5, mid + out * 70 + UP * -86
				local p1, p2 = mid + out * 122 + UP * 7, mid + out * 84 + UP * -34
				q.At(Stage.First(math.max(run, 0.05), p0, p1, p2, p3))
				q.x.Width0, q.x.Width1 = 34, 24
			end
		end
		-- the deep: haze in it, her light under it
		for i, m in S.haze do
			m.Show(if shot == 3 then 0.22 * smooth(span(T, K.open + 0.6, K.open + 1.4)) else 0)
			local y = -52 - 34 * (i - 1)
			m.At(HOLE + V(-150, y, 30 * i), HOLE + V(150, y, 30 * i), 6)
		end
		S.deepAt.Position = w.Space * (HOLE + V(0, -100, 0))
		S.deep.Show(if shot == 3 then 0.34 * smooth(span(T, K.open + 0.5, K.show + 0.5)) else 0)
		-- walls of water as she comes
		local a, b = S.walls[1], S.walls[2]
		if shot == 5 or shot == 6 then
			a.Play(T, K.close + 0.12, HOLE, 92, 130)
			b.Play(T, K.rise + 0.5, HOLE + V(0, 0, 10), 70, 84)
			S.throw(1, 12, HOLE, 66, 74 * smooth(span(T, K.close + 0.05, K.close + 0.5)) * (1 - 0.92 * smooth(span(T, K.rise + 0.6, K.bolt + 0.3))), true)
		elseif shot == 3 then
			a.Play(-9, 0, UP, 1, 1)
			b.Play(-9, 0, UP, 1, 1)
			S.throw(1, 12, Vector3.zero, 1, 0, false)
		else
			a.Play(-9, 0, UP, 1, 1)
			b.Play(-9, 0, UP, 1, 1)
			S.throw(1, 12, Vector3.zero, 1, 0, false)
		end
	end,

	Late = function(w, T, shot, K)
		local S, boss = w.Set, w.boss
		if shot == 4 then
			S.warm.Brightness = 0
		elseif shot >= 5 and boss.frame.Head then -- a glow in her throat as it comes over us
			local at, front = boss.Mark("Mouth"), V(0, 0, 1)
			local g = if shot == 6 then smooth(span(T, K.gulp, K.gulp + 0.3)) else 0
			S.warm.Parent.Position, S.warm.Brightness = at - front * 8 - UP * 2, if shot == 6 then 0.6 * smooth(span(T, K.roar - 0.1, K.roar + 0.2)) + 0.5 * g else 0
		end
		if shot == 3 and T >= K.show - 0.2 then -- deep in the ring she swims round, on her side: her flank, her bands of light, no head yet
			local a = rad(196) + rad(96) * (T - K.show)
			local out = V(math.cos(a), 0, math.sin(a))
			local along = V(-out.Z, 0, out.X)
			local belly = (UP * 0.8 - out * 0.6).Unit
			local mid = HOLE + out * 40 + UP * (-90 + 22 * smooth(span(T, K.show - 0.2, K.show + 0.8)))
			local k = 1.1
			boss.Only({ Body = true, Collar = true, FinL = true, FinR = true, Tail = true, Tail2 = true, Fluke = true })
			boss.Stand(w.Space * CFrame.fromMatrix(mid - along * 50 * k, along:Cross(-belly), along, -belly), { FinL = Stage.Turn({ 0, 0, 24 }), FinR = Stage.Turn({ 0, 0, -24 }), Fluke = ANG(0, 0, rad(14 * math.sin(3 * T))) }, k)
			w.lit = { 0, 0, 0.9 }
		elseif shot == 4 then -- she turns on herself: her back, a flipper, the bands on her breast; at last an eye
			local u = smooth(span(T, K.near - 0.2, K.rise + 0.1))
			boss.Only(true)
			boss.Stand(w.Space * CF(INSIDE + V(6, -38 + 5 * u, -16)) * ANG(0, PI + rad(100 - 86 * u), 0), {
				Head = Stage.Turn({ 20, 0, 0 }), Jaw = Stage.Turn({ -18 }), FinL = Stage.Turn({ 0, -12, 34 }), FinR = Stage.Turn({ 0, 12, -34 }) })
			w.lit = { smooth(span(T, K.near + 0.55, K.near + 0.95)), 0.55, 0.85 }
			S.lamp.Parent.Position, S.lamp.Brightness = w.Space * (INSIDE + V(-24 + 20 * u, 22, 38)), 2.4
		end
	end,
}
local high = d.GreySky
local X = Stage.New(d)

-- the stage loads the skies that d names ahead; the low moon of the first three pictures is one more
local pictures = X.Pictures
function X.Pictures()
	local list = pictures()
	for _, id in STILL do
		table.insert(list, "rbxassetid://" .. id)
	end
	return list
end

-- the stage's thunder at the stroke: here it is the moon
local film = X.Film
function X.Film(w)
	local o = film(w)
	for _, c in o.Cues do
		if c.Sfx == "BoltStrike" then
			c.Sfx, c.Opts = "HitMagic", { Volume = 0.6, Pitch = 0.6 }
		end
	end
	return o
end

return X
