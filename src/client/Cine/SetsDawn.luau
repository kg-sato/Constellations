--!nocheck
-- Cine/SetsDawn (2026-12-25, docs/SET_FILMS.md "16 First Light"): "The last night". A black plain of cloud before the first morning. He walks with a small
-- flame, finds a golden rope that runs over the edge of the world, and pulls: far off an ember lifts by a finger's breadth and sinks. He falls on his
-- knees, and a light lands beside him: his first wings, of paper, take hold of the rope. Then all of them, one after another. Together they pull the
-- sun over the edge; the old pairs go over into light and stream into his back.
-- The light is toward -Z, the edge at z = -256. He pulls with his back to it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local X = { Slot = "Dawn", Once = true }
local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local rgb = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local FLAME, GOLD, PALE, ROSE = rgb(255, 170, 70), rgb(255, 206, 96), rgb(255, 240, 196), rgb(255, 140, 160)

do -- this film's own poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	for name, p in {
		-- a small flame between his hands
		dwnFlameA = { RootDrop = V(0.04), Waist = D(-10, 4), Neck = D(-8), LArm = D(48, 0, 15), RArm = D(48, 0, -15), LElbow = D(58), RElbow = D(58), LLeg = D(30, 0, -3), RLeg = D(-20, 0, 3), LKnee = D(-20), RKnee = D(-22) },
		dwnFlameB = { RootDrop = V(0.04), Waist = D(-10, -4), Neck = D(-4), LArm = D(48, 0, 15), RArm = D(48, 0, -15), LElbow = D(58), RElbow = D(58), LLeg = D(-20, 0, -3), RLeg = D(30, 0, 3), LKnee = D(-22), RKnee = D(-20) },
		-- he finds the rope, holds it before him and follows it with his eyes, lays it over his shoulder
		dwnFind = { RootDrop = V(0.34), Waist = D(-46), Neck = D(-6), LArm = D(66, 0, 6), RArm = D(66, 0, -6), LElbow = D(12), RElbow = D(12), LLeg = D(84, 0, -12), RLeg = D(30, 0, 12), LKnee = D(-108), RKnee = D(-96) },
		dwnLift = { Waist = D(-4, 6), Neck = D(8), LArm = D(62, 0, 12), RArm = D(50, 0, -12), LElbow = D(30), RElbow = D(52), LLeg = D(12, 0, -6), RLeg = D(-14, 0, 8), LKnee = D(-12), RKnee = D(-10) },
		dwnShoulder = { RootDrop = V(0.06), Waist = D(-12, 10), Neck = D(6, -6), LArm = D(66, 0, -12), RArm = D(78, 0, -26), LElbow = D(100), RElbow = D(70), LLeg = D(24, 0, -8), RLeg = D(-20, 0, 8), LKnee = D(-30), RKnee = D(-20) },
		-- the whole weight into the rope: bent low, one leg far behind; the other one forward for the next step
		dwnHaulA = { Root = D(-22), RootDrop = V(0.2), Waist = D(-30, 8), Neck = D(30, -4), LArm = D(64, 0, -10), RArm = D(74, 0, -26), LElbow = D(104), RElbow = D(76), LLeg = D(78, 0, -8), RLeg = D(-26, 0, 8), LKnee = D(-84), RKnee = D(-12) },
		dwnHaulB = { Root = D(-30), RootDrop = V(0.24), Waist = D(-34, -8), Neck = D(36, 6), LArm = D(56, 0, -8), RArm = D(66, 0, -24), LElbow = D(110), RElbow = D(84), LLeg = D(-22, 0, -8), RLeg = D(84, 0, 8), LKnee = D(-10), RKnee = D(-88) },
		dwnDig = { Root = D(-10), RootDrop = V(0.3), Waist = D(-20), Neck = D(6, 0, -8), LArm = D(62, 0, -10), RArm = D(70, 0, -24), LElbow = D(108), RElbow = D(86), LLeg = D(66, 0, -20), RLeg = D(20, 0, 22), LKnee = D(-96), RKnee = D(-74) },
		dwnBreath = { RootDrop = V(0.08), Waist = D(6, 8), Neck = D(10), LArm = D(58, 0, -10), RArm = D(68, 0, -24), LElbow = D(106), RElbow = D(80), LLeg = D(28, 0, -8), RLeg = D(-16, 0, 8), LKnee = D(-38), RKnee = D(-20) },
		dwnSlip = { Root = D(16), RootDrop = V(0.12), Waist = D(14, 0, 8), Neck = D(-14), LArm = D(70, 0, -30), RArm = D(40, 0, 50), LElbow = D(20), RElbow = D(40), LLeg = D(54, 0, -8), RLeg = D(10, 0, 10), LKnee = D(-30), RKnee = D(-50) },
		-- on his knees, all strength gone; then he looks round, and gets up
		dwnKnees = { RootDrop = V(0.52), Waist = D(-40, 0, 4), Neck = D(-26), LArm = D(46, 0, -10), RArm = D(42, 0, 12), LElbow = D(4), RElbow = D(8), LLeg = D(2, 0, -10), RLeg = D(2, 0, 10), LKnee = D(-96), RKnee = D(-96) },
		dwnLookRound = { RootDrop = V(0.5), Waist = D(-6, -30), Neck = D(8, -24), LArm = D(34, 0, 4), RArm = D(-30, 0, 30), LElbow = D(20), RElbow = D(10), LLeg = D(2, 0, -10), RLeg = D(2, 0, 10), LKnee = D(-94), RKnee = D(-94) },
		dwnRise = { RootDrop = V(0.36), Waist = D(-14, -20), Neck = D(14, -12), LArm = D(40, 0, -16), RArm = D(60, 0, -12), LElbow = D(84), RElbow = D(50), LLeg = D(86, 0, -8), RLeg = D(4, 0, 8), LKnee = D(-92), RKnee = D(-100) },
		-- all of it goes into his back; the wings are there
		dwnFilled = { Root = D(-8), Waist = D(24), Neck = D(26), LArm = D(-34, 0, -44), RArm = D(-34, 0, 44), LElbow = D(16), RElbow = D(16), LLeg = D(16, 0, -10), RLeg = D(-6, 0, 10), LKnee = D(-30), RKnee = D(-14) },
		dwnWide = { Root = D(2), Waist = D(10), Neck = D(12), LArm = D(-6, 0, -84), RArm = D(-6, 0, 84), LElbow = D(22), RElbow = D(22), LLeg = D(4, 0, -12), RLeg = D(-4, 0, 12), LKnee = D(-6), RKnee = D(-6) },
		dwnSeeLeft = { Waist = D(2, 8), Neck = D(8, 8), LArm = D(14, 0, -76), RArm = D(20, 0, 10), LElbow = D(16), RElbow = D(76), LLeg = D(8, 0, -8), RLeg = D(-10, 0, 8), LKnee = D(-12), RKnee = D(-10) },
		dwnSeeRight = { Waist = D(2, -8), Neck = D(12, -8), LArm = D(20, 0, -10), RArm = D(24, 0, 92), LElbow = D(76), RElbow = D(18), LLeg = D(-10, 0, -8), RLeg = D(8, 0, 8), LKnee = D(-10), RKnee = D(-12) },
		-- his shadow: he bends to look, then tries whether it does as he does
		dwnShade = { RootDrop = V(0.06), Waist = D(-22), Neck = D(-8), LArm = D(12, 0, -30), RArm = D(12, 0, 30), LElbow = D(26), RElbow = D(26), LLeg = D(20, 0, -8), RLeg = D(-12, 0, 8), LKnee = D(-28), RKnee = D(-14) },
		dwnTry = { Waist = D(6, 0, -6), Neck = D(-4, 0, 6), LArm = D(10, 0, -104), RArm = D(10, 0, 104), LElbow = D(10), RElbow = D(10), LLeg = D(4, 0, -12), RLeg = D(4, 0, 12), LKnee = D(-6), RKnee = D(-6) },
		-- before the sun, looking back at us
		dwnBack = { Root = D(-6), Waist = D(8, 18), Neck = D(8, 52), LArm = D(-8, 0, -58), RArm = D(10, 0, 74), LElbow = D(24), RElbow = D(16), LLeg = D(-8, 0, -6), RLeg = D(30, 0, 8), LKnee = D(-26), RKnee = D(-62) },
	} do
		BodyPose.POSES[name] = p
	end
end

------------------------------------------------------------------------------------------------------------ times and places

-- scene seconds. What the short cut leaves out lies before 0
local WHOLE = { spark = 0.75, find = 2.2, lift = 2.8, turn = 3.4, front = 3.9, pull1 = 4.25, dig = 4.75, pull2 = 5.15, slip = 5.65, knees = 6.1, paper = 6.7, row = 7.2, rise = 8.35, haul1 = 9.95, haul2 = 11.1, last = 12.1, haul3 = 12.55, white = 13.4, open = 14.1, see = 14.85, shade = 16.05, hero = 17.35, stats = { 10.3, 11.45, 12.95 }, Length = 19.8 }
local SHORT = { spark = -20, find = -19, lift = -18, turn = -17, front = -16, pull1 = -15.5, dig = -15, pull2 = -14.5, slip = -14, knees = -13.5, paper = -13, row = -12, rise = -11, haul1 = -9, haul2 = -8, last = 0, haul3 = 0.6, white = 1.5, open = 2.15, see = 99, shade = 3.05, hero = 4.2, stats = { 1, 2.5, 3.4 }, Length = 6.8 }

local HOLD = 8 -- where he takes the rope, looking to +Z
local STEP = 2.3 -- a haul brings them so much further
local FIRST, GAP = -4, 13.5 -- the pairs along the rope, behind him
local FAR = -262
local CARDS = { UDim2.fromScale(0.165, 0.715), UDim2.fromScale(0.215, 0.53), UDim2.fromScale(0.265, 0.345) }
local SUN = V(0, 0, -400)
-- how high the sun stands: the ember, and after each haul
local HIGH = { -70, -50, -20, 83 }
-- night and the three mornings: bands of the plain, the sun, the light over all of it
local PLAIN = { rgb(70, 78, 150), rgb(134, 92, 190), rgb(246, 142, 160), rgb(255, 226, 200) }
local DISC = { rgb(255, 70, 38), rgb(255, 92, 44), rgb(255, 146, 70), rgb(255, 232, 160) }
local LIGHTS = {
	{ ClockTime = 12.5, Brightness = 0, ExposureCompensation = 0.05, FogEnd = 9000, Ambient = rgb(118, 124, 174), OutdoorAmbient = rgb(118, 124, 174), AtmosphereDensity = 0, AtmosphereColor = rgb(40, 46, 100), AtmosphereDecay = rgb(30, 34, 80) },
	{ Brightness = 0.2, ExposureCompensation = 0.06, Ambient = rgb(138, 120, 168), OutdoorAmbient = rgb(138, 120, 168) },
	{ Brightness = 0.45, ExposureCompensation = 0.02, Ambient = rgb(158, 126, 144), OutdoorAmbient = rgb(158, 126, 144) },
	{ Brightness = 0.65, ExposureCompensation = 0, Ambient = rgb(164, 146, 154), OutdoorAmbient = rgb(164, 146, 154) },
}
-- each old pair takes the rope with its own sound
local CALLS = { { "FeatherFlutter", 1 }, { "HarpNote", 1.1 }, { "ZapDash", 0.6 }, { "TurbineSpool", 0.6 }, { "CrystalPing", 0.9 }, { "StarPing", 0.9 }, { "FireWings", 0.6 }, { "IceCrack", 0.6 }, { "ArcadeCoin", 0.6 }, { "RavenCaw", 0.7 }, { "TrumpetCall", 0.6 }, { "CrystalRing", 0.8 }, { "SandPour", 0.8 }, { "LeafRush", 0.8 } }
local OLD = #CALLS

-- a way through keys { second, value ... }: every value at T. e: "hit" speeds up into the key, "out" shoots off and slows down, "line" goes evenly
local function glide(keys, T)
	local n, i = #keys, 1
	while i < n and T >= keys[i + 1][1] do
		i += 1
	end
	local a, b = keys[i], keys[math.min(i + 1, n)]
	local u = if a == b then 0 else span(T, a[1], b[1])
	u = if b.e == "hit" then u * u * u elseif b.e == "out" then 1 - (1 - u) ^ 3 elseif b.e == "line" then u else smooth(u)
	local out = {}
	for c = 2, #a do
		out[c - 1] = a[c] + (b[c] - a[c]) * u
	end
	return table.unpack(out)
end
-- something struck at 0 swings and comes to rest
local function swing(t, speed, dies)
	return if t < 0 then 0 else math.sin(t * speed) * math.exp(-dies * t)
end

-- how far the morning has come: 0 night, 1 and 2 after the first hauls, 3 full dawn. late = seconds a place lies behind the light
local function morning(K, T, late)
	T -= late or 0
	return smooth(span(T, K.haul1, K.haul1 + 0.5)) + smooth(span(T, K.haul2, K.haul2 + 0.5)) + smooth(span(T, K.haul3 + 0.05, K.haul3 + 0.7))
end
local function between(list, v)
	local i = math.clamp(math.floor(v), 0, #list - 2)
	local a, b = list[i + 1], list[i + 2]
	return if type(a) == "number" then a + (b - a) * (v - i) else a:Lerp(b, v - i)
end
-- how far the rope has come toward us, in studs
local function hauled(K, T)
	local s = 0
	for _, t in { K.haul1, K.haul2, K.haul3 } do
		local u = span(T, t, t + 0.42)
		s += STEP * (1 - (1 - u) ^ 3)
	end
	return s
end
-- every wing on the rope: up for the haul, a hard stroke in it, breathing between
local function beat(K, T, shift)
	local f = 7 * math.sin(T * 3.4 + shift)
	for _, t in { K.pull1, K.pull2, K.haul1, K.haul2, K.haul3 } do
		local s = T - t - 0.012 * shift
		if s > -0.4 and s < 0.9 then
			local stroke = glide({ { -0.4, 0 }, { -0.08, 30 }, { 0, 32 }, { 0.2, -34, e = "hit" }, { 0.45, -26 }, { 0.9, 0 } }, s)
			f = f * math.min(math.abs(s) * 1.5, 1) + stroke
		end
	end
	return f
end

------------------------------------------------------------------------------------------------------------ the set

local parts, places = {}, {}
local function put(p, cf)
	table.insert(parts, p)
	table.insert(places, cf)
end
local function settle()
	if #parts > 0 then
		workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
		table.clear(parts)
		table.clear(places)
	end
end

function X.Build(w)
	local S = {}
	local function quiet(p, color) -- a large face takes a quiet skin: neon would bloom
		p.Material, p.Color = Enum.Material.SmoothPlastic, color or WHITE
		return p
	end
	local plain = w.Prop("DawnPlain", CF())
	S.bands = {}
	for i, key in { "TintA", "TintB", "TintC", "TintD", "TintE", "TintF" } do
		S.bands[i] = { Sets.Parts(plain, key)[1] }
	end
	S.banks = {}
	for i, b in { { V(-74, -3, -34), 14, 1, 4 }, { V(80, -3, -52), -20, 1.15, 4 }, { V(-31, -4, 60), 24, 0.8, 5 }, { V(38, -4, 76), -30, 0.9, 6 } } do
		S.banks[i] = { Sets.Parts(w.Prop("DawnBank", CF(b[1]) * ANG(0, rad(b[2]), 0), b[3]))[1], band = b[4] }
	end
	S.skies = {}
	for i, name in { "DawnNight", "DawnRose", "DawnGold" } do
		S.skies[i] = quiet(Sets.Parts(w.Prop(name, CF(0, 0, -120)))[1])
	end
	local sun = w.Prop("DawnSun", CF())
	S.sun, S.rays = quiet(Sets.Parts(sun, "GlowSun")[1]), quiet(Sets.Parts(sun, "GlowRays")[1])
	S.sunAt, S.raysAt = w.Space:ToObjectSpace(S.sun.CFrame), w.Space:ToObjectSpace(S.rays.CFrame)
	S.shade = quiet(Sets.Parts(w.Prop("DawnShadow", CF()), "TintShade")[1], rgb(150, 92, 146))
	S.shadeAt, S.shadeSize = w.Space:ToObjectSpace(S.shade.CFrame), S.shade.Size
	-- the rope: real lengths near him, plain bars further off, where nobody sees its strands
	S.rope = {}
	for i = 1, 9 do
		local p = Sets.Parts(w.Prop("DawnRope", CF(0, -30, 0)))[1]
		p.Material, p.Color = Enum.Material.Neon, rgb(214, 196, 176) -- it has its own light, and stays gold in the night
		S.rope[i] = { p = p, size = p.Size * V(0.8, 0.8, 1) }
	end
	for i = 10, 17 do
		local p = Instance.new("Part")
		p.Name, p.Material, p.Color, p.Size, p.TopSurface, p.BottomSurface = "DawnBar", Enum.Material.Neon, rgb(204, 140, 62), V(0.74, 0.74, 13), Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.CFrame, p.Parent = CF(w.P(0, -30, 0)), w.Folder
		S.rope[i] = { p = p, size = V(0.74, 0.74, 13) }
	end
	-- the pairs of the tiers 2 to 14 out of a few blocks each (a whole one has 8,000 triangles): the near ones in two halves, the far ones in one piece
	local pairsAt = w.Prop("DawnPairs", CF())
	S.stand = {}
	for tier = 2, OLD do
		local e = {}
		for i, side in if tier < 8 then { -1, 1 } else { 0 } do
			local p = Sets.Parts(pairsAt, "P" .. tier .. (if side < 0 then "L" elseif side > 0 then "R" else ""))[1]
			p.Material = Enum.Material.Neon -- each is a light in the night
			e[i], e["half" .. i] = p, { rel = w.Space:ToObjectSpace(p.CFrame), size = p.Size, side = side }
		end
		S.stand[tier] = e
	end
	S.halo = w.Flow({ From = V(0, -190, -432), To = V(0, 190, -432), W0 = 380, Tile = 380, Speed = 0, Tex = TX.glow, Alpha = 0.25 })
	S.beams = {}
	for i = 1, 9 do -- the first light: long rays from behind the sun, between his feathers
		local a = rad(40 * i + 8 * (i % 3))
		local way = V(math.sin(a), math.cos(a), 0)
		S.beams[i] = w.Flow({ From = V(0, HIGH[4], -426) + way * 50, To = V(0, HIGH[4], -420) + way * (if i % 2 == 0 then 210 else 280), W0 = 20, W1 = if i % 2 == 0 then 54 else 84, Tex = TX.beamSoft, Tile = 400, Speed = 0, Alpha = 0.5, Fade = 1 })
		S.beams[i].Color = ColorSequence.new(PALE)
	end
	S.dust = w.Emitter(CF(0, 7, 20), V(60, 14, 60), { tex = TX.glow, rate = 26, life = NumberRange.new(1.6, 2.8), size = FXKit.seq({ 0.28 }, 0.14), alpha = FXKit.fade(0.2, 0.2, 0.7), color = ColorSequence.new(PALE), speed = NumberRange.new(0.5, 2), accel = V(0, 0.5, 5) })
	S.glow, S.key = w.Light(17), w.Light(44)
	S.glow.Color, S.key.Color = FLAME, rgb(150, 170, 255)
	return S
end

------------------------------------------------------------------------------------------------------------ the film

-- where pair k (1 the paper one) holds the rope
local function hold(K, T, k)
	return V(0, 4.1 - 0.0125 * (k * GAP), FIRST - (k - 1) * GAP + hauled(K, T))
end

function X.Film(w)
	local tier = w.Data.Tier or 16
	local def, old = WingsConfig.List[tier], WingsConfig.List[tier - 1]
	local K, S, me, FX = if w.Short then SHORT else WHOLE, w.Set, w.Me, w.FX
	w.K, w.def, w.lit = K, def, nil
	w.old = Sets.Wings(old.Tier, w.Folder)
	w.deck = w.St.cine.WingStats(w.St, tier)
	w.fire = FX.Fire(1, { Size = 0.55, Color = FLAME, Wake = 0.2 })
	w.lands = {}
	w.paper = Sets.Wings(1, w.Folder)
	for k = 1, OLD do
		w.lands[k] = if k == 1 then K.paper else K.row + 0.12 + (k - 2) * 0.145
	end
	local shots, cues, track = {}, {}, {}
	local function shot(o)
		table.insert(shots, o)
	end
	local function cue(t, o)
		if t >= 0 then
			o.At = t
			table.insert(cues, o)
		end
	end
	local function sound(t, key, opts)
		cue(t, { Sfx = key, Opts = opts })
	end
	local function pose(t, name, blend)
		table.insert(track, { t, name, blend })
	end

	------------------------------------------------ sounds and what bursts
	sound(0, "BedDawn")
	sound(0, "CueDawn", { Land = K.haul3 + 0.4 })
	cue(K.spark, { Sfx = "FireBowl", Opts = { Volume = 0.35, Pitch = 1.5 }, Do = function()
		FX.Chunks({ At = me.Torso.CFrame * V(0, 0.1, -1.5), N = 8, R = 0.2, Dir = V(0, 1, 0), Spread = 0.8, Speed = 5, Size = { 0.05, 0.12 }, Life = 0.5, G = 14, Glow = true, Colors = { FLAME, PALE } })
	end })
	sound(K.lift, "ClothRush", { Volume = 0.4 })
	for i, t in { K.pull1, K.pull2 } do
		cue(t, { Sfx = "RopePull", Opts = { Volume = 0.8, Pitch = 0.95 + 0.07 * i }, Shake = { 0.16, 0.25 }, Do = function()
			FX.Dust({ At = w.P(0, 0.4, HOLD - 1), N = 7, R = 1, Out = 7, S0 = 0.7, S1 = 2, Life = 0.7, Color = rgb(96, 106, 178), Alpha = 0.5 })
		end })
	end
	sound(K.pull2 + 0.1, "HitSub", { Volume = 0.35 })
	sound(K.slip, "BreathIn", { Volume = 0.5, Pitch = 0.85 })
	cue(K.knees + 0.12, { Sfx = "BodyThud", Opts = { Volume = 0.5 }, Shake = { 0.25, 0.2 }, Do = function()
		FX.Dust({ At = w.P(0, 0.3, HOLD), N = 10, R = 1.2, Out = 9, S0 = 0.8, S1 = 2.4, Life = 0.9, Color = rgb(96, 106, 178), Alpha = 0.45 })
	end })
	for k = 1, OLD do
		cue(w.lands[k], { Sfx = CALLS[k][1], Opts = { Volume = CALLS[k][2] }, Do = function()
			local c = WingsConfig.List[k].Colors
			FX.Chunks({ At = w.Space * (hold(K, w.lands[k], k) + V(0, 1, 0)), N = if k == 1 then 10 else 4, R = 1.5, Speed = 9, Size = { 0.14, 0.34 }, Life = 0.6, G = 8, Glow = true, Colors = { c.Primary, c.Secondary } })
			if k == 1 then
				FX.Burst("DawnPaper", function()
					return FXKit.layers(R.twinkles(14), Sets.Core(3, 2))
				end, w.Space * CF(hold(K, w.lands[k], k) + V(0, 1.5, 0)), c.Secondary, 1)
			end
		end })
	end
	for i, t in { K.haul1, K.haul2, K.haul3 } do
		cue(t, { Sfx = "RopePull", Opts = { Volume = 1, Pitch = 0.9 + 0.05 * i }, Shake = { 0.35 + 0.15 * i, 0.4 }, Do = function()
			Sets.Look({ Light = LIGHTS[i + 1] }, 0.6)
			FX.Dust({ At = w.P(0, 0.4, HOLD + (i - 1) * STEP), N = 12, R = 1.6, Out = 12, S0 = 1, S1 = 3, Life = 0.9, Color = PLAIN[i + 1], Alpha = 0.45 })
		end })
		sound(t + 0.02, "WingFlapBig", { Volume = 0.6, Pitch = 0.85 + 0.08 * i })
		sound(t + 0.3, if i < 3 then "HitBraam" else "ChoirSwell", { Volume = 0.45 + 0.15 * i, Pitch = 0.9 + 0.1 * i })
	end
	for i, t in K.stats do
		cue(t, { Sfx = "HarpNote", Opts = { Volume = 0.55, Pitch = 0.85 + 0.17 * i }, Do = function()
			w.deck.enter(i, CARDS[i], "Bottom", 0.6, 0)
			w.deck.count(i, 0.45)
		end })
	end
	cue(K.white - 0.12, { Do = function()
		w.Flash(PALE, 0.3)
	end })
	sound(K.white - 0.1, "Hush", { For = 0.5, To = 0.1 })
	cue(K.white, { Do = function() -- each goes over into light and into his back
		for k = 1, OLD do
			local c, from = WingsConfig.List[k].Colors, w.Space * (hold(K, K.white, k) + V(0, 2, 0))
			FX.Stream({ From = function()
				return from
			end, To = function()
				return me.Torso.CFrame * V(0, 0.4, 0.7)
			end, N = 7, Sec = 0.42 + 0.012 * k, Over = 0.22, Arc = 6, R = 3.5, Size = { 0.2, 0.5 }, Near = 14, Colors = { c.Primary, c.Secondary, c.Trail }, Glow = true })
		end
	end })
	sound(K.white + 0.12, "SparkleRise", { Volume = 0.8, For = K.open - K.white })
	cue(K.open, { Sfx = "HitMagic", Opts = { Volume = 1 }, Shake = { 0.5, 0.4 }, Do = function()
		w.gone = true
		me:ShowWings(true)
		FX.Burst("DawnOpen", function()
			return FXKit.layers(R.embers(34, 34), R.twinkles(28), Sets.Core(10, 4))
		end, me.Torso.CFrame, GOLD, 1)
		FX.Ring({ At = w.P(0, 0.4, HOLD + 3 * STEP), R0 = 2, R1 = 26, Sec = 0.9, H = 1, Color = PALE, Floor = true })
		FX.Dust({ At = w.P(0, 0.5, HOLD + 3 * STEP), N = 14, R = 2, Out = 24, S0 = 1.2, S1 = 4, Life = 1, Color = PLAIN[4], Alpha = 0.4 })
	end })
	sound(K.open + 0.03, "WingUnfurl", { Volume = 0.9 })
	sound(K.open + 0.05, "ChoirHit", { Volume = 0.6 })
	sound(K.see + 0.1, "FeatherFlutter", { Volume = 0.5 })
	sound(K.see + 0.65, "GlideShimmer", { Volume = 0.4 })
	sound(K.shade + 0.62, "WingFlapBig", { Volume = 0.7, Pitch = 1.05 })
	cue(K.hero, { Keep = true, Sfx = "HarpGliss", Opts = { Volume = 0.5 }, Do = function(film)
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = "gold", At = UDim2.fromScale(0.5, 0.1), Size = UDim2.fromScale(0.62, 0.28) })
		me:Mode("hover")
		if film.T > K.hero + 0.3 then
			w.gone = true
			me:ShowWings(true)
			Sets.Look({ Light = LIGHTS[4] }, 0)
			w.deck.final()
			for i, c in w.deck.cards do
				c.holder.Position, c.holder.Rotation = CARDS[i], 0
			end
		end
	end })
	sound(K.hero + 0.08, "WingFlapBig", { Volume = 0.6, Pitch = 0.9 })

	------------------------------------------------ his way: second, x, y, z, degrees he has turned from the light
	local stood = HOLD + 3 * STEP
	w.way = { { 0, 0, 0, 20, 0 }, { K.find, 0, 0, 11.8, 0, e = "line" }, { K.lift, 0, 0, 10.4, 0 }, { K.turn, 0, 0, 10.4, 0 }, { K.turn + 0.42, 0, 0, HOLD, -180 }, { K.pull1, 0, 0, HOLD, -180 }, { K.pull1 + 0.18, 0, 0, HOLD + 0.7, -180, e = "out" }, { K.dig, 0, 0, HOLD + 0.4, -180 }, { K.pull2, 0, 0, HOLD + 0.4, -180 },
		{ K.pull2 + 0.25, 0, 0, HOLD + 1.5, -180, e = "out" }, { K.slip, 0, 0, HOLD + 1.3, -180 }, { K.slip + 0.25, 0, 0, HOLD, -180, e = "hit" }, { K.haul1, 0, 0, HOLD, -180 } }
	w.last = { { 0, stood, -180 }, { K.see, stood, -180 }, { K.see + 1.1, stood, -180 } }

	------------------------------------------------ what he does
	for i = 0, 6 do
		pose(K.spark - 0.75 + 0.33 * i, if i % 2 == 0 then "dwnFlameA" else "dwnFlameB", 0.3)
	end
	pose(K.find + 0.2, "dwnFind", 0.3)
	pose(K.lift, "dwnLift", 0.28)
	pose(K.turn, "dwnShoulder", 0.36)
	pose(K.pull1 - 0.02, "dwnHaulA", 0.14)
	pose(K.dig, "dwnDig", 0.24)
	pose(K.pull2 - 0.02, "dwnHaulB", 0.14)
	pose(K.slip, "dwnSlip", 0.16)
	pose(K.knees, "dwnKnees", 0.2)
	pose(K.paper + 0.12, "dwnLookRound", 0.24)
	pose(K.rise, "dwnRise", 0.36)
	pose(K.rise + 0.6, "dwnBreath", 0.4)
	for i, t in { K.haul1, K.haul2, K.haul3 } do
		pose(t - 0.02, if i == 2 then "dwnHaulB" else "dwnHaulA", 0.14)
		if i < 3 then
			pose(t + 0.62, "dwnBreath", 0.3)
		end
	end
	pose(K.white, "dwnBreath", 0.16)
	pose(K.white + 0.34, "dwnFilled", 0.2)
	pose(K.open + 0.02, "dwnWide", 0.14)
	if not w.Short then
		pose(K.see, "dwnSeeLeft", 0.2)
		pose(K.see + 0.55, "dwnSeeRight", 0.28)
	else
		pose(K.open + 0.4, "dwnSeeLeft", 0.22)
	end
	pose(K.shade, "dwnShade", 0.2)
	pose(K.shade + 0.5, "dwnTry", 0.16)
	pose(K.hero, "dwnBack", 0.2)
	table.sort(track, function(a, b)
		return a[1] < b[1]
	end)

	------------------------------------------------ the pictures
	if not w.Short then
		shot({ At = 0, Cam = { V(1.5, 4.7, 11.8), V(-0.6, 4.3, 3) }, Look = { V(0, 4, 20), V(0, 3.9, 12) }, Mm = { 38, 36 }, Hand = 0.2 })
		shot({ At = K.find, Cam = { V(10, 3.2, 16.6), V(9.6, 4.6, 15.4) }, Look = { V(-1.8, 2.6, 0), V(-6.3, 5, -10) }, Mm = { 26, 24.5 }, Hand = 0.2 })
		shot({ At = K.front, Cam = { V(-10.8, 2.8, 17), V(-12, 3.2, 18.6) }, Look = { V(-1.4, 3.9, 0), V(-1, 3.8, 0) }, Mm = { 25, 24.5 }, Hand = 0.25 })
		shot({ At = K.knees - 0.1, Cam = { V(-8.6, 3.6, 17.4), V(-9.6, 3.2, 14.4) }, Look = { V(-0.6, 3, 4.4), V(-0.8, 3.7, 1.8) }, Mm = { 28, 27 }, Hand = 0.15 })
		shot({ At = K.row, Cam = { V(-12, 6, 17), V(-30, 12, 24), V(-45, 20, 24) }, Look = { V(0, 4, -8), V(0, 3.4, -20), V(0, 3, -34) }, Mm = { 26, 25 }, Hand = 0.15, Ease = "InOut" })
		shot({ At = K.rise + 1.1, Cam = { V(-24, 10, 31), V(-30, 13, 39) }, Look = { V(-7, 6, -20), V(-8, 7, -20) }, Mm = { 26, 26 }, Hand = 0.2 })
	end
	shot({ At = math.max(K.last, 0), Cam = { V(-9.4, 8, 35), V(-12.4, 9.4, 42) }, Look = { V(-6.8, 6.6, -40), V(-9.6, 9.4, -40) }, Mm = { 27, 26 }, Hand = 0.25 })
	shot({ At = K.white, Cam = { V(9, 5.4, 32.5), V(1.4, 4.4, 32.5) }, Look = { V(0.6, 6.4, stood), V(-3, 6.2, stood) }, Mm = { 27, 25 }, Hand = 0.2 })
	if not w.Short then
		shot({ At = K.see, Cam = { V(8.5, 4.6, 29.6), V(4, 5.6, 31.6), V(-1.8, 6.4, 32) }, Look = { V(-2.4, 5.8, stood), V(-4, 5.8, stood) }, Mm = { 25, 24.5 }, Hand = 0.15, Ease = "InOut" })
	end
	shot({ At = K.shade, Cam = { V(-3, 17, -7), V(2, 27, -14) }, Look = { V(4, 2.6, stood + 9), V(5, 0, stood + 26) }, Mm = { 24, 22 }, Hand = 0.1 })
	shot({ At = K.hero, Cam = { V(0, 5, 69), V(0, 5.4, 74) }, Look = { V(-6, 16.2, 22), V(-6, 16.6, 22) }, Mm = { 46, 44 }, Hand = 0.08, Ease = "Out" })

	return {
		Length = K.Length, Settle = K.hero + 0.4, Shots = shots, Cues = cues, Pace = 1, Track = track,
		Look = { Sky = tier, Turn = 0, Haze = rgb(40, 46, 100), Cloud = PLAIN[1], Light = if w.Short then LIGHTS[3] else LIGHTS[1] },
		Start = function() -- behind the cloud, just before the film
			me:Wear(tier)
			me:ShowWings(false)
			me:Mode("idle")
			w.gone = nil
		end,
	}
end

------------------------------------------------------------------------------------------------------------ every frame

local function body(w, T)
	local K, me = w.K, w.Me
	local x, y, z, turn
	me.Extra, me.Look = nil, nil
	if T < K.haul1 then
		x, y, z, turn = glide(w.way, T)
		if T >= K.lift and T < K.turn then
			me.Look = w.P(0, 6, -200)
		elseif T >= K.front and T < K.knees then
			me.Extra = { RootMove = V(0, 0, 0.05 * math.sin(T * 46) * (span(T, K.pull1, K.pull1 + 0.1) - span(T, K.slip, K.slip + 0.1))) } -- he trembles with it
		elseif T >= K.paper and T < K.rise + 0.3 then
			local far = smooth(span(T, K.row, K.rise)) -- his eyes run along the row
			me.Look = w.Space * (hold(K, T, 1) + V(-3, 3, -40 * far))
		end
	elseif T < K.hero then
		x, y, z, turn = 0, 0, HOLD + hauled(K, T), -180
		if T >= K.see and T < K.shade then
			me.Look = w.Space * V(if T < K.see + 0.55 then 9 else -9, 7.5, z + 6)
		elseif T >= K.shade then
			me.Look = w.P(0, 0, z + 34)
		elseif w.Short and T >= K.open + 0.35 then
			me.Look = w.P(9, 7.5, z + 6)
		end
	else -- before the sun
		local t = T - K.hero
		x, y, z, turn = 0, 10.2 + 0.35 * math.sin(t * 2.6), 22, -14 + 3 * math.sin(t * 1.3)
		me.Look = w.P(-40, 9, 60) -- over his left shoulder: straight behind him he would not know which way to turn
	end
	me.Feet = w.Space * CF(x, y, z) * ANG(0, rad(turn), 0)
	me.Grounded = T < K.hero
	return V(x, y, z)
end

-- the pairs come down out of the night and take hold
local function pull(w, T)
	local K, S = w.K, w.Set
	for k = 1, OLD do
		local t = T - w.lands[k]
		local shrink = 1 - smooth(span(T, K.white, K.white + 0.4))
		local here = t > -0.34 and shrink > 0.03
		local rig, two = if k == 1 then w.paper else nil, S.stand[k]
		if rig then
			rig:Show(here)
		else
			w.Show(two, here)
		end
		if here then
			local u = span(t, -0.34, 0)
			local side = if k % 2 == 0 then 1 else -1
			local from = V(side * (if k == 1 then 5 else 11), if k == 1 then 13 else 17, 8) * (1 - u * u * (3 - 2 * u))
			local bob = 0.5 * swing(t, 15, 5) + 0.12 * math.sin(T * 2.6 + k)
			local s = (0.35 + 0.65 * smooth(u)) * shrink
			local cf = w.Space * CF(hold(K, T, k) + from + V(0, bob, 0)) * ANG(rad(8), math.pi, rad(side * 24 * (1 - u)))
			local f = if t < 0.25 then 30 * math.cos(t * 26) * (1 - smooth(span(t, 0, 0.25))) else beat(K, T, k)
			if rig then
				rig:Pose(cf, f, 4, 0.6 * f, 6, s)
			else
				for i, p in ipairs(two) do
					local q = two["half" .. i]
					local flat = if q.side == 0 then V(math.cos(rad(1.3 * f)), 1, 1) * s else V(s, s, s) -- in one piece: its beat makes it narrow and wide
					p.Size = q.size * flat
					put(p, cf * ANG(0, 0, rad(q.side * f)) * (q.rel.Rotation + q.rel.Position * flat))
				end
			end
		end
	end
end

function X.Step(w, film, dt)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	local he = body(w, T)
	pull(w, T)
	-- the sun: an ember that lifts by a finger's breadth and sinks; then higher with every haul
	local v = morning(K, T)
	local y = between(HIGH, v)
	y += 9 * (smooth(span(T, K.pull2, K.pull2 + 0.3)) - smooth(span(T, K.slip, K.slip + 0.3))) + 3 * swing(T - K.pull1, 9, 3)
	y += 2.5 * swing(T - K.haul3 - 0.7, 5, 2)
	put(S.sun, w.Space * CF(SUN + V(0, y, 0)) * S.sunAt)
	S.sun.Color = between(DISC, v)
	local shine = smooth(span(T, K.haul3 + 0.4, K.haul3 + 0.9))
	S.rays.Transparency = 1 - 0.55 * shine
	put(S.rays, w.Space * CF(SUN + V(0, y, -14)) * ANG(0, 0, 0.09 * T) * S.raysAt)
	S.halo.Color = ColorSequence.new(rgb(120, 22, 40):Lerp(rgb(255, 190, 110), math.min(v / 2.5, 1)))
	for _, b in S.beams do
		b.Enabled = shine > 0.2
	end
	S.dust.Enabled = T >= K.white
	-- the skies go over into each other; what is covered is not drawn
	S.skies[2].Transparency = 1 - math.clamp(v / 2, 0, 1) ^ 0.8
	S.skies[3].Transparency = 1 - math.clamp(v - 2, 0, 1)
	S.skies[1].Transparency = if v >= 2 then 1 else 0
	if v >= 3 then
		S.skies[2].Transparency = 1
	end
	-- the morning runs over the plain, band after band; what lies behind the lens is not drawn
	local back = T >= K.shade and T < K.hero
	for i, b in S.bands do
		b[1].Color = between(PLAIN, morning(K, T, 0.09 * i))
		w.Show(b, if back then i >= 4 elseif i == 6 then T < K.find or T >= K.hero elseif i <= 3 then T >= K.find else true)
	end
	for i, b in S.banks do
		b[1].Color = between(PLAIN, morning(K, T, 0.09 * b.band)):Lerp(PLAIN[2], 0.12)
		w.Show(b, if i > 2 then T < K.find or back or T >= K.hero else T >= K.find and not back)
	end
	-- his shadow, a hundred studs long; its wings beat as his do
	local seen = T >= K.open and T < K.hero
	S.shade.Transparency = if seen then 0.3 else 1
	if seen then
		local try = glide({ { 0, 1 }, { 0.5, 1 }, { 0.64, 0.6 }, { 0.82, 1.12 }, { 1.1, 1 } }, T - K.shade)
		local k = V(1.3 * try, 1, 3.1)
		S.shade.Size = S.shadeSize * k
		put(S.shade, w.Space * CF(he.X, 0.14, he.Z) * CF(S.shadeAt.Position * k) * S.shadeAt.Rotation)
	end
	settle()
	-- the light on him: his flame, then the cold of the night, then the morning in his face
	S.key.Parent.Position = w.Space * (he + (if T >= K.hero then V(-7, 6, 13) elseif T < K.find then V(-5, 6, -8) else V(-7, 7, 11)))
	S.key.Color = rgb(150, 170, 255):Lerp(rgb(255, 226, 190), math.min(v / 2, 1))
	S.key.Brightness = 0.4 + 0.15 * v
	-- the new pair: folded, then out as far as they go, the tips in the first wind
	if T >= K.open then
		local t = T - K.open
		local shut = math.exp(-6.5 * t) * math.cos(8 * t)
		local wind = 5 * math.sin(T * 5.2)
		local b = { -40 * shut + 1.5 * math.sin(T * 2.1), 66 * shut, -24 * shut + wind, 46 * shut - 3 + 0.8 * wind }
		local try = glide({ { 0, 0 }, { 0.5, 0 }, { 0.64, 30 }, { 0.82, -26, e = "hit" }, { 1.2, 0 } }, T - K.shade)
		local stroke = if T >= K.hero then -13 * math.sin((T - K.hero) * 5) * math.exp(-0.7 * (T - K.hero)) else 0
		b[1] += try + stroke
		b[3] += 0.8 * try + 0.8 * stroke
		if T >= K.hero then -- as wide as they go
			b[1] -= 13
			b[3] -= 9
		end
		local l = table.clone(b)
		if T >= K.hero then -- the left one makes room: he looks at us over it
			local low = smooth(span(T, K.hero + 0.35, K.hero + 0.85))
			l[1] -= 30 * low
			l[2] -= 14 * low
			l[3] += 12 * low
		end
		me:Bend(l, b)
	end
end

function X.Late(w, film)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	local torso = me.Torso.CFrame
	w.old:Show(not w.gone)
	if not w.gone then -- the pair he came in: tired, it helps him pull, and goes last
		local f = beat(K, T, 0)
		local rest = if T < K.rise then 1 else 0
		local shrink = 1 - smooth(span(T, K.white + 0.3, K.open))
		w.old:Pose(torso * w.old.Attach, 0.8 * f - 26 * rest, 20 + 24 * rest, 0.6 * f - 20 * rest, 14 + 14 * rest, math.max(shrink, 0.02))
	end
	local lit = T >= K.spark and T < K.turn
	S.glow.Color = FLAME
	local palm = torso * V(0, 0.15, -1.55)
	w.fire.Set(palm, lit and T < K.find + 0.25, nil)
	S.glow.Parent.Position = palm + V(0, 0.9, 0) + torso.LookVector * 1.2
	S.glow.Brightness = if lit then (0.9 + 0.15 * math.sin(T * 23) + 0.2 * math.sin(T * 37)) * math.min((T - K.spark) / 0.12, 1) * (1 - span(T, K.find + 0.25, K.turn)) else 0
	if T >= K.paper - 0.34 and T < K.white then -- the first light that comes to him
		S.glow.Parent.Position, S.glow.Color = w.Space * (hold(K, T, 1) + V(-4, 5, 6)), PALE
		S.glow.Brightness = 2 * smooth(span(T, K.paper - 0.34, K.paper)) * (1 - 0.6 * smooth(span(T, K.row, K.rise)))
	end
	-- the rope: on the ground, in his hands, over his shoulder; slack it lies, pulled it stands like a rod
	local here = T >= K.find - 0.3 and T < K.white + 0.2
	if here ~= w.lit then
		w.lit = here
		for _, r in S.rope do
			r.p.Transparency = if here then 0 else 1
		end
	end
	if here then
		local space = w.Space:Inverse()
		local up, over = smooth(span(T, K.lift - 0.1, K.lift + 0.2)), smooth(span(T, K.turn + 0.05, K.turn + 0.4))
		local down = smooth(span(T, K.knees, K.knees + 0.2)) * (1 - smooth(span(T, K.rise, K.rise + 0.5)))
		local grip = V(0, 0.45, 9):Lerp(space * (torso * V(0, -0.05, -1.5)), up)
		local shoulder = space * (torso * V(-0.74, 1.05, 0.1))
		local start = grip:Lerp(shoulder, over)
		local tight = math.max(span(T, K.pull1, K.pull1 + 0.1) - smooth(span(T, K.slip, K.slip + 0.2)), smooth(span(T, K.rise + 0.4, K.rise + 0.9)))
		local hum = 0.12 * tight * math.sin(T * 60) * math.exp(-3 * math.min(math.abs(T - K.pull1), math.abs(T - K.pull2), math.abs(T - K.haul1), math.abs(T - K.haul2), math.abs(T - K.haul3)))
		local held = span(T, K.paper - 0.02, K.paper + 0.15) * (1 - tight) -- the paper wings lift it off the ground
		local function at(d) -- its middle d studs behind him
			local z = start.Z - d
			local lie = 0.45 + (start.Y - 0.45) * math.exp(-d / 2.6) + held * 3 * math.exp(-((z - FIRST) / 9) ^ 2)
			local rod = start.Y + (1.2 - start.Y) * d / (start.Z - FAR) + hum * math.sin(d * 0.3)
			return V(start.X * math.exp(-d / 5), lie + (rod - lie) * tight, z)
		end
		local function lay(r, a, b)
			local l = (b - a).Magnitude
			r.p.Size = V(r.size.X, r.size.Y, l * 1.06)
			put(r.p, w.Space * CFrame.lookAt((a + b) / 2, b, if math.abs((b - a).Unit.Y) > 0.95 then Vector3.xAxis else Vector3.yAxis))
		end
		local hand = grip:Lerp(space * (torso * V(-0.62, 0.35, -1.1)), over)
		lay(S.rope[1], hand + V(0, -1.5 * up * (1 - down), 0.3 + 1.2 * (1 - up)), hand)
		lay(S.rope[2], hand, start + V(0, 0, 0.01 - 0.4 * (1 - over)))
		local d0 = 0
		for i, d in { 1.4, 3, 5, 8, 13, 20, 29, 40, 62, 88, 118, 152, 190, 226, start.Z - FAR } do
			lay(S.rope[i + 2], at(d0), at(d))
			d0 = d
		end
		settle()
	end
end

function X.Stand(w, char) -- in the hub, before he goes up: he still wears the old pair
	local me, back = w.Me, char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
	if me.held then
		me:Vanish(me.held)
	end
	if back then
		w.old:Pose(back.CFrame * w.old.Attach, 12, 0, 6, 0)
	end
end
function X.Door(w) -- while he rises into the cloud
	w.Me:ShowWings(false)
	w.old:Pose(w.Me.Torso.CFrame * w.old.Attach, 12, 0, 6, 0)
end

function X.Clean(w)
	w.old.Model:Destroy()
	w.paper.Model:Destroy()
	w.fire.Set(w.P(0, -40, 0), false)
	w.deck.hide()
end

return X
