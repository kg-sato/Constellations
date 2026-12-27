--!nocheck
-- Cine/SetsMoon (2026-12-23, docs/SET_FILMS.md "5 Lunar Crystal"): "The seed". The moon, no sound but a hum and his breath. A small figure leaps slowly off
-- a crater's rim, past the great planet and towards us, and finds a crystal bud. He taps it: one clear note, and light runs out in the gaps of the ground.
-- Crystals come back from the rim, past the lens, past his face, and close over him: the bud, nine times as large. It beats twice, cracks and opens without
-- a sound. Its scales stop, stand in a ring round him before the planet's disc, and fly to his back, a note each, up a scale: eight pieces, two wings.
-- Weightless he cranes his neck at three hollow crystals that show them from three sides; out of each floats a stat. Last: on the rim, the wings wide before
-- the planet, one slow happy leap, and where he lands small crystals come up.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local X = { Slot = "Moon", Once = true }
local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, UP = Color3.new(1, 1, 1), Vector3.yAxis
local rgb = Color3.fromRGB
local PALE, ICE, VEIN, DUST, STONE = rgb(226, 246, 255), rgb(150, 206, 255), rgb(96, 190, 255), rgb(196, 198, 240), rgb(150, 150, 208)

do -- this film's own poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	for name, p in {
		-- the slow leaps along the rim: one leg far ahead, the arms balance
		moonBound = { Waist = D(6), Neck = D(6), LArm = D(44, 0, -76), RArm = D(-34, 0, 70), LElbow = D(18), RElbow = D(22), LLeg = D(66, 0, -6), RLeg = D(-38, 0, 6), LKnee = D(-56), RKnee = D(-26) },
		moonBoundB = { Waist = D(6), Neck = D(6), LArm = D(-34, 0, -70), RArm = D(44, 0, 76), LElbow = D(22), RElbow = D(18), LLeg = D(-38, 0, -6), RLeg = D(66, 0, 6), LKnee = D(-26), RKnee = D(-56) },
		moonLand = { RootDrop = V(0.36), Waist = D(-22), Neck = D(16), LArm = D(-34, 0, -58), RArm = D(-34, 0, 58), LElbow = D(20), RElbow = D(20), LLeg = D(66, 0, -10), RLeg = D(42, 0, 10), LKnee = D(-96), RKnee = D(-80) },
		-- there is something: he stops, one foot still ahead, then squats and puts out a hand
		moonSee = { RootDrop = V(0.05), Waist = D(-12, 6, 0), Neck = D(-14, 0, 12), LArm = D(-12, 0, -28), RArm = D(18, 0, 24), LElbow = D(34), RElbow = D(58), LLeg = D(16, 0, -6), RLeg = D(2, 0, 7), LKnee = D(-26), RKnee = D(-10) },
		moonSquat = { Root = D(-6), RootDrop = V(0.6), Waist = D(-12, 6), Neck = D(-2, 0, 14), LArm = D(46, 0, 10), RArm = D(40, 0, 6), LElbow = D(48), RElbow = D(74), LLeg = D(102, 0, -20), RLeg = D(74, 0, 18), LKnee = D(-128), RKnee = D(-116) },
		moonTap = { Root = D(-10), RootDrop = V(0.6), Waist = D(-18, 14), Neck = D(6, -8, 12), LArm = D(46, 0, 10), RArm = D(78, 0, -12), LElbow = D(48), RElbow = D(4), LLeg = D(102, 0, -20), RLeg = D(74, 0, 18), LKnee = D(-128), RKnee = D(-116) },
		moonNote = { Root = D(6), RootDrop = V(0.58), Waist = D(8, 4), Neck = D(4, 0, -6), LArm = D(14, 0, -66), RArm = D(14, 0, 66), LElbow = D(30), RElbow = D(30), LLeg = D(96, 0, -20), RLeg = D(70, 0, 18), LKnee = D(-122), RKnee = D(-110) },
		moonRise = { RootDrop = V(0.04), Waist = D(-4, -10), Neck = D(-18, -10), LArm = D(12, 0, -44), RArm = D(8, 0, 40), LElbow = D(36), RElbow = D(40), LLeg = D(10, 0, -10), RLeg = D(-4, 0, 10), LKnee = D(-18), RKnee = D(-8) },
		-- step by step away from what comes at him
		moonBack = { RootDrop = V(0.1), Waist = D(14, 8), Neck = D(-2, -6), LArm = D(58, 0, -36), RArm = D(40, 0, 46), LElbow = D(76), RElbow = D(66), LLeg = D(38, 0, -10), RLeg = D(-30, 0, 10), LKnee = D(-34), RKnee = D(-22) },
		moonBackB = { RootDrop = V(0.1), Waist = D(16, -10), Neck = D(-2, 8), LArm = D(40, 0, -46), RArm = D(60, 0, 34), LElbow = D(66), RElbow = D(78), LLeg = D(-30, 0, -10), RLeg = D(38, 0, 10), LKnee = D(-22), RKnee = D(-34) },
		-- his hands on the crystal before his face
		moonPane = { Waist = D(-7), Neck = D(2, 0, -5), LArm = D(70, 0, -14), RArm = D(76, 0, 12), LElbow = D(44), RElbow = D(38), LLeg = D(6, 0, -8), RLeg = D(-6, 0, 8), LKnee = D(-8), RKnee = D(-6) },
		moonDome = { RootDrop = V(0.08), Waist = D(7), Neck = D(3), LArm = D(66, 0, -62), RArm = D(50, 0, 70), LElbow = D(64), RElbow = D(58), LLeg = D(20, 0, -14), RLeg = D(-8, 0, 14), LKnee = D(-34), RKnee = D(-14) },
		-- without weight: curled up, then loose, then every piece strikes his back
		moonCurl = { Root = D(-14), Waist = D(-34), Neck = D(-34), LArm = D(66, 0, 20), RArm = D(66, 0, -20), LElbow = D(82), RElbow = D(82), LLeg = D(124, 0, 4), RLeg = D(116, 0, -4), LKnee = D(-134), RKnee = D(-126) },
		moonFloat = { Waist = D(8), Neck = D(10), LArm = D(18, 0, -78), RArm = D(6, 0, 70), LElbow = D(26), RElbow = D(32), LLeg = D(26, 0, -12), RLeg = D(-8, 0, 11), LKnee = D(-52), RKnee = D(-24) },
		moonStruck = { Waist = D(14), Neck = D(8), LArm = D(-14, 0, -74), RArm = D(-14, 0, 74), LElbow = D(20), RElbow = D(20), LLeg = D(-10, 0, -10), RLeg = D(12, 0, 10), LKnee = D(-16), RKnee = D(-40) },
		-- his neck does the looking (me.Look); the body turns after it
		moonCraneL = { Waist = D(-4, 16, 6), Neck = D(-2, 8, 8), LArm = D(34, 0, -60), RArm = D(-16, 0, 44), LElbow = D(30), RElbow = D(48), LLeg = D(30, 0, -10), RLeg = D(-14, 0, 12), LKnee = D(-58), RKnee = D(-26) },
		moonCraneR = { Waist = D(4, -18, -6), Neck = D(-2, -8, -8), LArm = D(-20, 0, -52), RArm = D(48, 0, 56), LElbow = D(44), RElbow = D(34), LLeg = D(-10, 0, -12), RLeg = D(38, 0, 10), LKnee = D(-24), RKnee = D(-66) },
		moonCraneUp = { Waist = D(12), Neck = D(16), LArm = D(16, 0, -92), RArm = D(16, 0, 92), LElbow = D(30), RElbow = D(30), LLeg = D(-6, 0, -12), RLeg = D(18, 0, 12), LKnee = D(-20), RKnee = D(-46) },
		-- on the rim
		moonStand = { Waist = D(8, 0, 0), Neck = D(6), LArm = D(-8, 0, -34), RArm = D(-8, 0, 34), LElbow = D(16), RElbow = D(16), LLeg = D(3, 0, -11), RLeg = D(-3, 0, 11), LKnee = D(-3), RKnee = D(-3) },
		moonJoy = { Waist = D(16), Neck = D(14), LArm = D(30, 0, -122), RArm = D(30, 0, 122), LElbow = D(16), RElbow = D(16), LLeg = D(46, 0, -18), RLeg = D(-24, 0, 18), LKnee = D(-78), RKnee = D(-48) },
	} do
		BodyPose.POSES[name] = p
	end
end

-- key times in scene seconds; a beat the short cut leaves out lies before 0
local WHOLE = { bud = 2.5, land = 3.1, tap = 4.65, veins = 5.25, grow = 6.5, face = 7.9, shut = 9.1, close = 9.15, ball = 10.4, beats = { 10.85, 11.4 }, crack = 11.95, turn = 12.52, ring = 12.7,
	ping = 12.95, gap = 0.14, mirrors = 14.25, stats = { 14.7, 15.75, 16.8 }, hero = 17.6, Length = 20.1, slow = 1.6 }
local SHORT = { bud = -9, land = -9, tap = -9, veins = -9, grow = -9, face = -9, shut = 0, close = 0.45, ball = 1.55, beats = { -9, 1.75 }, crack = 2.1, turn = 2.5, ring = 2.65,
	ping = 2.85, gap = 0.085, mirrors = 3.85, stats = { 4.05, 4.5, 4.95 }, hero = 5.55, Length = 7.45, slow = 0.6 }

------------------------------------------------------------------------------------------------------------ the place, in set space

local function polar(a, r, y) -- a = degrees from the back of the set (-Z) towards +X
	return V(r * math.sin(rad(a)), y or 0, -r * math.cos(rad(a)))
end
local function out3(u)
	return 1 - (1 - math.clamp(u, 0, 1)) ^ 3
end
local function over(u) -- there fast, a little too far, and back
	u = math.clamp(u, 0, 1) - 1
	return 1 + 2.2 * u * u * u + 1.2 * u * u
end
local function pulse(x, a, d) -- up in a seconds, gone in d
	return if x < 0 then 0 elseif x < a then x / a else math.max(0, 1 - (x - a) / d) ^ 2
end

-- the long slow leaps from the rim to the bud (whole film): off, down, from where to where (blocks with a flat top), how high over the straight way
local LEAPS = { { 0, 1.1, polar(-36, 150, 35), polar(-36, 104, 7.4), 9 }, { 1.22, 2.25, polar(-36, 104, 7.4), polar(-36, 56, -0.2), 9 }, { 2.37, 3.1, polar(-36, 56, -0.2), V(0, 0, -9), 8 } }
local LENS = V(-13, 4, -26.4) -- low on the floor beside that way, looking up at the rim
local CREST = polar(0, 150, 37) -- the block of the last picture
local HILLS = { { "A", -24, 400, 0.8, 0 }, { "B", 20, 430, 0.9, 10 }, { "A", 38, 380, 0.7, 160 } } -- far off in the last picture
-- crystals in the crater's floor: which, angle, distance, size, turn
local FIELD = { { "A", -128, 31, 1, 20 }, { "B", -106, 26, 1, 80 }, { "A", -84, 30, 1.1, 200 }, { "C", -66, 21, 1.1, 0 }, { "A", -44, 34, 1.2, 120 }, { "B", -20, 27, 0.9, 300 }, { "C", 8, 22, 1.2, 40 }, { "A", 30, 33, 0.95, 260 },
	{ "B", 56, 26, 1.1, 10 }, { "A", 86, 31, 1.15, 150 }, { "C", 108, 21, 1, 90 }, { "B", 124, 30, 1.1, 220 }, { "C", 150, 24, 1.2, 60 }, { "C", -152, 25, 1.1, 10 }, { "A", -62, 54, 1.35, 30 }, { "A", 64, 52, 1.3, 330 },
	{ "B", -104, 50, 1.4, 170 }, { "B", 108, 52, 1.35, 100 } }
-- the last picture: which of them stand on the rim round him, angle, distance, size, turn, height of the foot; the small ones come when he lands
local CROWN = { { 1, -13, 168, 1, 20, 22 }, { 2, -7.5, 158, 1.05, 80, 28 }, { 3, 12, 166, 1.1, 200, 20.5 }, { 6, 7, 157, 1, 130, 25 }, { 9, -4.6, 154, 1.2, 10, 22.5 }, { 12, 4.6, 156, 1.1, 60, 25 }, { 17, -17, 158, 1.1, 260, 28 }, { 5, 16, 150, 1, 40, 22 },
	{ 11, -2.1, 146.5, 0.5, 90, 36.4, 1.5 }, { 13, 2.3, 147, 0.42, 30, 36.4, 1.56 }, { 14, -1.5, 154, 0.46, 200, 36.4, 1.62 } }
-- the ones that shoot up beside the lens: which, x, z, size, turn, seconds after K.grow
local NEAR = { { "B", 7.4, -5.5, 0.6, 250, 0.35 }, { "B", -5.4, 7.5, 0.62, 40, 0.6 }, { "A", 6.8, 5, 0.55, 190, 0.85 }, { "C", 3.4, 10.2, 0.5, 70, 1.1 } }
local TALL = { A = 21, B = 13.5, C = 6.6 }

-- the great bud, rows of scales from the foot to the tip (the same list as BUD in tools/art/wing_sets_moon.py): how many, foot (distance from the
-- middle, height), tip, size, turn, how deep under the ground they wait, when they come
local ROWS = { { 8, 4.6, -2.6, 10.6, 13, 1.12, 0, 20, 0 }, { 8, 7.6, 4, 4, 20.6, 1.12, 0.5, 27, 0.26 }, { 5, 4.6, 12, 0.9, 27, 1.03, 0.2, 36, 0.52 } }
local HEART = V(0, 13, 0)
local SCALES = {}
for row, q in ROWS do
	for i = 0, q[1] - 1 do
		local a = 2 * math.pi * (i + q[7]) / q[1]
		local out = V(math.sin(a), 0, math.cos(a))
		local foot, tip = out * q[2] + UP * q[3], out * q[4] + UP * q[5]
		local y = (tip - foot).Unit
		local z = (out - y * out:Dot(y)).Unit
		local at = CFrame.fromMatrix(foot, y:Cross(z), y, z)
		local mid = at * V(0, 7.5 * q[6], 0)
		table.insert(SCALES, { at = at, k = q[6], row = row, mid = mid, out = ((mid - HEART) * V(1, 0.75, 1)).Unit, deep = q[8], wait = q[9] + 0.12 * ((i * 3) % q[1]) / q[1], spin = if i % 2 == 0 then 0.5 else -0.5 })
	end
end
-- the ring round him has 16 places: the bud's middle row takes the upper half, its foot row the lower one, each from left to right as they hang.
-- They go home in eight pairs, left and right by turns, from the top down
for row = 1, 2 do
	local list = {}
	for _, s in SCALES do
		if s.row == row then
			table.insert(list, s)
		end
	end
	table.sort(list, function(a, b) return a.mid.X + a.mid.Z * 0.01 < b.mid.X + b.mid.Z * 0.01 end)
	for i, s in list do
		local a = if row == 2 then -90 + 22.5 * (i - 0.5) else 270 - 22.5 * (i - 0.5) -- degrees from the top, clockwise
		s.turn = rad(a)
		s.ping = math.floor(math.min(math.abs(a), 360 - math.abs(a)) / 45) * 2 + (if math.sin(rad(a)) < 0 then 1 else 2)
	end
end
local PIECES = { "Arm", "P1_1", "P4_1", "P7_1" } -- the bones where a wing's four notes sound
local NOTES = { 1, 1.122, 1.26, 1.335, 1.498, 1.682, 1.888, 2 }

-- where he floats, and the three hollow crystals: place, the turn of the front, the way his image looks, both in degrees off +Z
local FLOAT = V(0, 24, 0)
local MIRRORS = { { V(-20, 27, -6), 34, 20 }, { V(20, 27, -6), -34, 205 }, { V(0, 40, -20), 0, 0 } }
local CARDS = { UDim2.fromScale(0.2, 0.79), UDim2.fromScale(0.8, 0.79), UDim2.fromScale(0.7, 0.2) }
local SIDES = { UDim2.fromScale(0.18, 0.7), UDim2.fromScale(0.835, 0.7), UDim2.fromScale(0.835, 0.5) } -- the last picture
local LATITUDE = 36 -- with ClockTime 16 the light comes low from the left, a little from the front

------------------------------------------------------------------------------------------------------------ many models moved in one go

-- a model as its parts and their places in it
local function piece(m)
	local q, at = { m = m, k = 1 }, m:GetPivot()
	for _, p in Sets.Parts(m) do
		table.insert(q, { p = p, rel = at:ToObjectSpace(p.CFrame), size = p.Size })
	end
	return q
end
local function put(b, q, cf, k)
	for _, e in ipairs(q) do
		if k ~= q.k then
			e.p.Size = e.size * k
		end
		table.insert(b.parts, e.p)
		table.insert(b.cfs, cf * (e.rel.Rotation + e.rel.Position * k))
	end
	q.k = k
end
local function move(b)
	if #b.parts > 0 then
		workspace:BulkMoveTo(b.parts, b.cfs, Enum.BulkMoveMode.FireCFrameChanged)
	end
	table.clear(b.parts)
	table.clear(b.cfs)
end
local function clear(q, color, alpha) -- the glass of a crystal
	for _, e in ipairs(q) do
		if e.p.Name:find("TintPane", 1, true) then
			e.p.Color, e.p.Transparency, e.p.Material, e.p.CastShadow = color, alpha, Enum.Material.SmoothPlastic, false
		elseif not e.p.Name:find("Glow", 1, true) then
			e.p.CastShadow = true
		end
	end
	return q
end

-- a soft round light in the picture, behind what stands before it
local function shine(beam, at, wide, alpha, color)
	alpha = math.clamp(math.floor(alpha * 40 + 0.5) / 40, 0, 1)
	beam.Attachment0.CFrame, beam.Attachment1.CFrame = CF(at - V(wide / 2, 0, 0)), CF(at + V(wide / 2, 0, 0))
	beam.Width0, beam.Width1, beam.TextureLength = wide, wide, wide
	beam.Transparency, beam.Color, beam.Enabled = NumberSequence.new(alpha), ColorSequence.new(color), alpha < 1
end

function X.Build(w)
	local S = { batch = { parts = {}, cfs = {} }, far = {}, scales = {}, field = {}, near = {}, mirrors = {}, rocks = {}, veins = {} }
	w.Prop("MoonFloor", CF())
	w.Prop("MoonRim", CF())
	S.plain, S.hills = { w.Prop("MoonPlain", CF()) }, {}
	for _, q in HILLS do
		table.insert(S.hills, w.Prop("MoonHill" .. q[1], CF(polar(q[2], q[3], 23)) * ANG(0, rad(q[5]), 0), q[4]))
	end
	S.planet = w.Prop("MoonPlanet", CF(0, 0, -470), 0.408)
	for _, q in { { -27.5, -31.9, 0.42, 30 }, { -13.3, -47.3, 0.6, 120 } } do -- close to the lens in the first picture
		table.insert(S.rocks, w.Prop("MoonRock", CF(q[1], 0, q[2]) * ANG(0, rad(q[4]), 0), q[3]))
	end
	local veins = w.Prop("MoonVeins", CF())
	for i = 1, 9 do
		S.veins[i] = Sets.Parts(veins, "GlowV" .. i)[1]
		S.veins[i].Transparency = 1
	end
	S.bud = piece(w.Prop("MoonBud", CF()))
	S.budGlow = Sets.Parts(S.bud.m, "GlowEdge")[1]
	S.scales.glow = {}
	for i in SCALES do
		S.scales[i] = clear(piece(w.Prop("MoonShard", CF(0, -60, 0))), WHITE, 0)
		S.scales.glow[i] = Sets.Parts(S.scales[i].m, "GlowEdge")[1]
	end
	for _, q in FIELD do
		table.insert(S.field, clear(piece(w.Prop("MoonSpire" .. q[1], CF(0, -60, 0))), WHITE, 0))
	end
	for _, q in NEAR do
		table.insert(S.near, clear(piece(w.Prop("MoonSpire" .. q[1], CF(0, -60, 0))), WHITE, 0))
	end
	S.pane = clear(piece(w.Prop("MoonPane", CF(0, -60, 0))), ICE, 0.6)
	for i in MIRRORS do
		S.mirrors[i] = clear(piece(w.Prop("MoonMirror", CF(0, -90, 0))), ICE, 0.86)
	end
	for key, list in { scaleModels = S.scales, fieldModels = S.field, nearModels = S.near, mirrorModels = S.mirrors, paneModels = { S.pane }, budModels = { S.bud } } do -- what w.Show takes in and out
		S[key] = {}
		for _, q in ipairs(list) do
			table.insert(S[key], q.m)
		end
	end
	S.streaks = {}
	for i, q in { { 0.5, 0.74 }, { 0.15, 0.62 }, { 0.85, 0.4 }, { 0.2, 0.5 } } do -- light on the crystal he looks through: two lines rest, two run over it
		S.streaks[i] = w.Flow({ From = V(-1, 0, 0), To = V(1, 0, 0), W0 = q[1], Speed = 0, Tile = 8, Alpha = q[2], Tex = TX.beamSoft })
		S.streaks[i].Enabled = false
	end
	S.halo = w.Flow({ From = V(-1, 0, 0), To = V(1, 0, 0), W0 = 10, Speed = 0, Tile = 10, Alpha = 1, Tex = TX.glow })
	S.aura = w.Flow({ From = V(-1, 0, 0), To = V(1, 0, 0), W0 = 10, Speed = 0, Tile = 10, Alpha = 1, Tex = TX.glow })
	S.core, S.key = w.Light(60), w.Light(30) -- the crystals' light; what falls on him from the lens
	S.core.Color, S.key.Color = rgb(150, 214, 255), rgb(236, 240, 255)
	return S
end

------------------------------------------------------------------------------------------------------------ the film

function X.Film(w)
	local tier = w.Data.Tier or 5
	local def, old = WingsConfig.List[tier], WingsConfig.List[tier - 1]
	local K, me, FX, S = if w.Short then SHORT else WHOLE, w.Me, w.FX, w.Set
	w.K = K
	w.lat = Lighting.GeographicLatitude
	w.old, w.new = Sets.Wings(old.Tier, w.Folder), Sets.Wings(tier, w.Folder)
	for _, e in w.new.all do -- the left wing comes with the first note, the right one with the second; the others open them
		e.n = if e.p.Name:find("WingR", 1, true) then 2 else 1
	end
	w.ping = function(n) -- where a note sounds, in the world
		return Sets.OnBone(w.new.Model, (if n % 2 == 1 then "WingL_" else "WingR_") .. PIECES[(n + 1) // 2], Vector3.zero, 1) or me.Torso.Position
	end
	w.deck = w.St.cine.WingStats(w.St, tier)
	w.twins = { me:Twin(w.Folder), me:Twin(w.Folder), me:Twin(w.Folder) }
	local P = w.P
	local function chest()
		return me.Torso.Position
	end
	local shots, cues = {}, {}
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
	local function T()
		return w.Film.T
	end
	-- a way through { second, point } pairs that rests a moment at each
	local function ride(keys)
		return function()
			local t, i = T(), 1
			while i < #keys - 1 and t > keys[i + 1][1] do
				i += 1
			end
			return w.Space * keys[i][2]:Lerp(keys[i + 1][2], smooth(span(t, keys[i][1], keys[i + 1][1])))
		end
	end
	local function dust(at, k) -- moon dust: a low ring that rolls out slowly and does not rise
		FX.Dust({ At = at + UP * 0.25 * k, N = 22, R = k, Out = 12 * k, S0 = 0.9 * k, S1 = 3 * k, Life = 1.9, Color = DUST, Alpha = 0.45, Rise = 0, Drag = 1.1 })
		FX.Chunks({ At = at + UP * 0.4 * k, N = 8, R = 0.8 * k, Dir = UP, Spread = 1, Speed = 5.5 * k, Size = { 0.16 * k, 0.4 * k }, Life = 1.9, G = 4 * k, Drag = 0.1, Colors = { DUST, STONE } })
	end

	-- the rim
	sound(0, "BedMoon")
	for i = 1, 2 do
		cue(if w.Short then -1 else LEAPS[i][2], { Sfx = "MoonStep", Opts = { Volume = 0.3 + 0.2 * i }, Do = function() dust(w.Space * LEAPS[i][4], if i == 1 then 1.5 else 0.8) end })
	end
	sound(if w.Short then -1 else 1.3, "BreathIn", { Volume = 0.5 })
	-- the bud
	cue(K.land, { Sfx = "MoonStep", Do = function() dust(P(0, 0, -9), 0.4) end })
	cue(K.tap - 0.7, { Sfx = "MoonStep", Opts = { Volume = 0.5 }, Do = function() dust(P(0, 0, -4), 0.25) end })
	sound(K.tap - 0.45, "BreathIn", { Volume = 0.6 })
	cue(K.tap, { Sfx = "CrystalRing", Do = function()
		FX.Burst("MoonTap", function() return FXKit.layers(R.twinkles(14)) end, CF(P(0, 2.6, -0.6)), PALE, 0.7)
		FX.Ring({ At = P(0, 0, 0), R0 = 1.4, R1 = 22, Sec = 1.3, H = 1, Color = ICE })
	end })
	sound(if w.Short then 0 else K.tap, "CueMoon", { Land = K.turn - math.max(K.tap, 0) })
	sound(K.veins, "GlideShimmer")
	-- crystals come in from the rim
	cue(K.grow - 0.3, { Sfx = "CrystalGrow", Opts = { For = K.ball - K.grow }, Shake = { 0.35, 1.6 } })
	sound(K.grow, "StoneRise", { Volume = 0.6 })
	for i, q in NEAR do
		cue(K.grow + q[6], { Sfx = "CrystalPing", Opts = { Pitch = NOTES[({ 1, 3, 5, 7 })[i]] / 2 }, Do = function() dust(P(q[2], 0, q[3]), 0.35) end })
	end
	sound(K.face + 0.25, "BreathIn", { Volume = 0.7 })
	sound(K.close, "WhooshLow")
	cue(K.close + 1.1, { Sfx = "HitSub", Shake = { 0.8, 0.35 } })
	-- it beats, cracks, opens
	for i, t in K.beats do
		cue(t, { Sfx = "Heartbeat", Do = function()
			FX.Ring({ At = P(0, 0, 0), R0 = 13, R1 = 74, Sec = 1, H = 2.4, Color = ICE })
		end })
		sound(t, "CrystalPing", { Pitch = 0.5 })
	end
	sound(K.crack - 0.36, "Hush", { For = 0.36, To = 0.1 })
	cue(K.crack, { Sfx = "HitGlass", Shake = { 1.2, 0.35 }, Do = function()
		w.Flash(PALE, 0.22)
		FX.Chunks({ At = P(0, 15, 0), N = 34, R = 9, Speed = 34, Size = { 0.5, 1.5 }, Life = 1.5, G = 0, Drag = 1.6, Colors = { PALE, ICE, rgb(110, 120, 240) } })
		FX.Burst("MoonCrack", function() return FXKit.layers(R.twinkles(26), R.stars(18, 46)) end, CF(P(0, 15, 0)), PALE, 1.6)
	end })
	cue(K.crack, { Keep = true, Do = function() -- fine ice hangs round the lens from here on
		FX.Air({ tex = TX.spark, rate = 22, life = NumberRange.new(2.4, 4), size = FXKit.seq({ 0.2, 0.34, 0.2 }, 0.5), alpha = FXKit.fade(0.15, 0.25, 0.4), color = ColorSequence.new(PALE), light = 1, influence = 0,
			speed = NumberRange.new(0.2, 1.1), spread = Vector2.new(180, 180), Box = V(60, 36, 50) })
	end })
	-- the scales stop and turn to him: a ring; then piece by piece the wings
	cue(K.turn, { Sfx = "WhooshFast", Shake = { 0.5, 0.2 }, Do = function()
		FX.Ring({ At = P(0, 27.4, 0), R0 = 5, R1 = 40, Sec = 0.5, H = 7, Color = ICE, Floor = false })
	end })
	for n = 1, 8 do
		cue(K.ping + K.gap * (n - 1), { Sfx = "CrystalPing", Opts = { Pitch = NOTES[n] }, Shake = { 0.22, 0.1 }, Do = function()
			FX.Burst("MoonPing", function() return FXKit.layers(R.twinkles(5), Sets.Core(5, 3)) end, CF(w.ping(n)), PALE, 0.8)
		end })
	end
	cue(K.ping + K.gap * 7 + 0.06, { Sfx = "WingCrystal" })
	-- three crystals show them to him; out of each comes a stat
	local function float(i)
		local c, cam = w.deck.cards[i], workspace.CurrentCamera
		c.free, c.holder.Visible = true, true
		local at, turn = CARDS[i], c.holder.Rotation
		if w.Calm then
			c.holder.Position, c.scale.Scale = at, 1
			return
		end
		local v, vs = cam:WorldToViewportPoint(w.Space * MIRRORS[i][1]), cam.ViewportSize
		c.holder.Position, c.holder.Rotation, c.scale.Scale = UDim2.fromScale(math.clamp(v.X / vs.X, 0.1, 0.9), math.clamp(v.Y / vs.Y, 0.3, 0.8)), turn + 20, 0.1
		TweenService:Create(c.holder, TweenInfo.new(0.7, Enum.EasingStyle.Quint, Enum.EasingDirection.Out), { Position = at, Rotation = turn }):Play()
		TweenService:Create(c.scale, TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	end
	for i, t in K.stats do
		sound(t - 0.4, "GlideShimmer", { Volume = 0.5, Pitch = 0.9 + 0.1 * i })
		cue(t, { Sfx = "RingChime", Opts = { Pitch = 0.9 + 0.12 * i }, Do = function()
			float(i)
			w.deck.count(i, 0.6)
		end })
	end
	-- the poster; a skip comes here (then film.T is past it)
	cue(K.hero, { Keep = true, Sfx = "ChoirSwell", Do = function(film)
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = "sky" })
		if film.T > K.hero + 0.3 then
			w.deck.final()
		end
		for i, c in w.deck.cards do
			local goal = { Position = SIDES[i], Rotation = if i == 2 then 2 else -3 }
			if film.T > K.hero + 0.3 or w.Calm then
				c.holder.Position, c.holder.Rotation = goal.Position, goal.Rotation
			else
				TweenService:Create(c.holder, TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out), goal):Play()
			end
		end
	end })
	cue(K.hero + 0.55, { Sfx = "WingFlap", Do = function()
		dust(w.Space * CREST, 0.6)
	end })
	cue(K.hero + 1.5, { Sfx = "MoonStep", Do = function() dust(w.Space * CREST, 0.8) end })
	for i = 1, 3 do -- where he lands three small crystals come up
		sound(K.hero + 1.45 + 0.06 * i, "CrystalPing", { Pitch = NOTES[2 * i + 2], Volume = 0.7 })
	end

	if not w.Short then
		local function aim(y)
			return LENS + polar(-36, 60, y)
		end
		shot({ At = 0, Cam = { LENS + polar(-36, -3, 0.4), LENS }, Look = if w.Calm then aim(10) else ride({ { 0.3, aim(15.5) }, { 2.1, aim(6.5) }, { K.bud, aim(9.5) } }), Mm = 28, Hand = 0.06 })
		shot({ At = K.bud, Cam = { V(-3.6, 1.3, 10.6), V(-4.6, 1.5, 9.8), V(-7.2, 2.3, 6.4) }, Look = { V(0.8, 4.6, -8), V(0.6, 3.9, -6), V(0, 2.9, -2.6) }, Mm = { 30, 35 }, Ease = "InOut", Hand = 0.05 })
		shot({ At = K.veins, Cam = { V(0, 92, 24), V(0, 78, 26) }, Look = V(0, 0, -2), Mm = 32, Roll = { -9, 7 } })
		shot({ At = K.grow, Cam = { V(-1.6, 2.1, 17), V(-1.3, 2.5, 13.6) }, Look = V(0, 5.2, 0), Mm = 24, Hand = 0.25 })
		shot({ At = K.face, Cam = { V(1.3, 5.2, 10.6), V(0.7, 5, 8.8) }, Look = V(0, 4.7, 0), Mm = { 58, 64 }, Soft = 0.2 })
	end
	shot({ At = K.shut, Cam = { V(-0.5, 0.5, 3.3), V(-0.4, 0.5, 3.1) }, Look = { V(0.15, 5.8, -1.9), V(0.1, 7.2, -1.9) }, Mm = 16, Roll = { -6, 9 } })
	shot({ At = K.ball, Cam = if w.Calm then V(0, 11, 77) else ride({ { K.ball, V(-12, 21, 104) }, { K.crack + 0.03, V(0, 11, 80) }, { K.turn, V(1, 14, 62) } }), Look = function() return P(0, 17 + 9 * smooth(span(T(), K.crack, K.turn + 0.1)), 0) end, Mm = 38 })
	shot({ At = K.ring, Cam = { V(-7, 18, 35), V(3, 22, 25) }, Look = function() return P(0, 27.4, 0) end, Mm = 28 })
	shot({ At = K.mirrors, Cam = if w.Calm then V(0, 27, 44) else ride({ { K.mirrors, V(-3, 27, 22) }, { K.stats[1] + 0.45, V(-2, 27, 24) }, { K.stats[2] + 0.3, V(3, 27, 31) }, { K.stats[3], V(0, 27, 43) }, { K.hero, V(0, 27, 45) } }),
		Look = if w.Calm then V(0, 31.5, -6) else ride({ { K.mirrors, V(-8, 27.4, -3) }, { K.stats[1] + 0.45, V(-8, 27, -3) }, { K.stats[2] + 0.3, V(4, 28, -3) }, { K.stats[3], V(0, 31.5, -6) }, { K.hero, V(0, 31.5, -6) } }), Mm = 28 })
	shot({ At = K.hero, Cam = { CREST + V(0, 5.7, 31.3), CREST + V(0, 5.5, 28.3) }, Look = CREST + V(1.1, 7.4, 0), Mm = 35, Ease = "Out" })

	local track = { { 0, "moonDome", 0.01 } }
	local function act(t, pose, blend)
		if t > -5 then
			table.insert(track, { t, pose, blend })
		end
	end
	if not w.Short then
		track = { { 0, "moonBound", 0.01 } }
		for i, q in LEAPS do
			act(q[2] - 0.08, "moonLand", 0.12)
			if LEAPS[i + 1] then
				act(q[2] + 0.12, if i % 2 == 1 then "moonBoundB" else "moonBound", 0.3)
			end
		end
	end
	act(K.land + 0.24, "moonSee", 0.35)
	act(K.tap - 1.05, "moonBoundB", 0.18)
	act(K.tap - 0.75, "moonSquat", 0.25)
	act(K.tap - 0.32, "moonTap", 0.28)
	act(K.tap + 0.06, "moonNote", 0.22)
	act(K.veins + 0.2, "moonRise", 0.6)
	for i = 0, 4 do
		act(K.grow + 0.28 * i, if i % 2 == 0 then "moonBack" else "moonBackB", 0.24)
	end
	act(K.face, "moonPane", 0.3)
	act(K.shut, "moonDome", 0.2)
	act(K.ball, "moonCurl", 0.01)
	act(K.crack + 0.12, "moonFloat", K.turn - K.crack)
	act(K.ping - 0.08, "moonStruck", 0.15)
	act(K.mirrors, "moonCraneL", 0.01)
	act(K.stats[1] + 0.5, "moonCraneR", 0.45)
	act(K.stats[2] + 0.5, "moonCraneUp", 0.4)
	act(K.hero, "moonStand", 0.01)
	act(K.hero + 0.3, "moonLand", 0.22)
	act(K.hero + 0.56, "moonJoy", 0.25)
	act(K.hero + 1.42, "moonLand", 0.14)
	act(K.hero + 1.72, "moonStand", 0.3)
	return {
		Length = K.Length, Settle = K.hero + 0.4, Shots = shots, Cues = cues, Track = track,
		Slow = { { At = K.crack + 0.06, Speed = 0.2, For = K.slow, In = 0.08, Out = 0.05 } },
		Look = { Sky = 5, Turn = 0, Haze = rgb(20, 18, 60), Cloud = rgb(196, 198, 244), Light = { ClockTime = 16, Brightness = 3.2, ExposureCompensation = 0, FogEnd = 9000, Ambient = rgb(64, 64, 116),
			OutdoorAmbient = rgb(74, 76, 136), AtmosphereDensity = 0, AtmosphereColor = rgb(120, 130, 210), AtmosphereDecay = rgb(40, 40, 100) } },
		Start = function()
			me:Wear(tier)
			me:ShowWings(false)
			me:Mode("hover")
			Lighting.GeographicLatitude = LATITUDE
		end,
	}
end

-- where he stands or floats (set space), which way he looks (degrees, 0 = away from the lens, 180 = at it), and whether his feet are on the ground
local function stand(K, T)
	if T < K.land then
		local q = LEAPS[1]
		for _, p in LEAPS do
			if T >= p[1] - 0.12 then
				q = p
			end
		end
		local u = span(T, q[1], q[2])
		return q[3]:Lerp(q[4], u) + UP * (4 * q[5] * u * (1 - u)), 216 - 36 * smooth(span(T, K.bud, K.land)), u <= 0 or u >= 1
	elseif T < K.grow then
		local u = span(T, K.tap - 1.05, K.tap - 0.7) -- one more small leap, to the bud
		return V(0, 0, -9):Lerp(V(0, 0, -3.7), u) + UP * (5 * u * (1 - u)), 180, u <= 0 or u >= 1
	elseif T < K.face then
		return V(0, 0, 3.2 - 3.2 * smooth(span(T, K.grow + 0.1, K.face - 0.1))), 180, true
	elseif T < K.ball then
		return if T < K.shut then V(0, 0, 0) else V(0.3, 0, -1.7), 180, true
	elseif T < K.mirrors then
		local u = smooth(span(T, K.crack + 0.04, K.turn + 0.06))
		return V(0, 10.5, 0):Lerp(FLOAT, u) + UP * 0.5 * math.max(0, T - K.turn), 180 - 180 * u + (if T >= K.ring then 10 - 9 * (T - K.ring) else 0), false
	elseif T < K.hero then
		local u, v = smooth(span(T, K.stats[1] + 0.45, K.stats[2] + 0.3)), smooth(span(T, K.stats[2] + 0.4, K.stats[3] + 0.2))
		return FLOAT + UP * 0.35 * math.sin((T - K.mirrors) * 1.7), 150 + 62 * u - 32 * v, false
	end
	local u = span(T, K.hero + 0.55, K.hero + 1.5)
	return CREST + UP * (7.5 * u * (1 - u)), 180, u <= 0 or u >= 1
end

-- where scale s of the great bud is and its size; nil = out of sight
local function scaleAt(w, s, T)
	local K = w.K
	if T < K.crack then
		local g = over(span(T, K.close + s.wait, K.close + s.wait + 0.55))
		return s.at * CF(0, -(1 - g) * s.deep, 0) * ANG(0, (1 - g) * 1.3, 0) + s.out * (0.8 * w.beat), s.k
	end
	local u = 1 - (1 - span(T, K.crack, K.turn)) ^ 2.2
	local open = CF(s.mid + s.out * (0.7 + u * (7.5 + 1.5 * s.row))) * ANG(s.out.Z * 0.5 * u, 0, -s.out.X * 0.5 * u) * s.at.Rotation * ANG(0, s.spin * u, 0) * CF(0, -7.5 * s.k, 0)
	if T < K.turn then
		return open, s.k
	elseif s.row == 3 then -- the five of its tip drift up and away
		return if T < K.mirrors then open + UP * 34 * (T - K.turn) else nil, s.k
	end
	local a, k = s.turn + 0.3 * (T - K.turn), 0.5
	local d = V(math.sin(a), math.cos(a), 0)
	local ring = CFrame.fromMatrix(w.middle + d * (6.6 + 15 * k), (-d):Cross(Vector3.zAxis), -d, Vector3.zAxis)
	local v = out3(span(T, K.turn, K.turn + 0.16))
	if v < 1 then
		return open:Lerp(ring, v), s.k + (k - s.k) * v
	end
	local t = K.ping + K.gap * (s.ping - 1)
	local h = span(T, t - 0.2, t)
	if h >= 1 then
		return nil
	elseif h > 0 then
		local to = w.Space:PointToObjectSpace(w.ping(s.ping))
		h *= h
		return CFrame.new(ring.Position:Lerp(to, h)) * ring.Rotation * ANG(0, 3 * h, 0), k - 0.26 * h
	end
	return ring, k
end

-- the planet until that key time: angle, degrees over the horizon, how far from the lens; and which way that picture looks: the sky's dark face stands there
local SKY = { { "bud", -29, 17.5, 427, -36 }, { "veins", 24, 13, 470, 38 }, { "face", -6, 14, 470, 0 }, { "ball", -3, 34, 470, 0 }, { "ring", -3, 9.5, 470, 0 }, { "mirrors", 0, 12.5, 470, 0 }, { "hero", 0, 12.5, 470, 0 }, { "Length", -2, 1.3, 500, 0 } }

function X.Step(w, film, dt)
	local T, K, me, S = film.T, w.K, w.Me, w.Set
	local b = S.batch
	-- him
	local at, yaw, ground = stand(K, T)
	me.Feet, me.Grounded = w.Space * CF(at) * ANG(0, rad(yaw), 0), ground
	me:ShowWings(T >= K.mirrors)
	w.middle = at + UP * 3.4
	local look, extra = nil, nil
	if T < K.bud then
		look = nil
	elseif T < K.tap + 0.3 then
		look = V(0, 2.2, 0)
	elseif T < K.grow then
		local a = 5 * (T - K.tap)
		look = V(14 * math.sin(a), 0, 10 + 8 * math.cos(a)) -- he follows the light
	elseif T < K.face then
		look = V(5 * math.sin((T - K.grow) * 7), 3, 12)
	elseif T < K.shut then
		look = V(0.6, 5, 10)
	elseif T < K.ball then
		look = V(9 * math.sin((T - K.shut) * 5), 8, 6)
	elseif T >= K.mirrors and T < K.hero then
		local i = if T < K.stats[1] + 0.5 then 1 elseif T < K.stats[2] + 0.5 then 2 else 3
		look = MIRRORS[i][1]
	end
	if T >= K.crack and T < K.hero then -- without weight every limb goes its own slow way; every piece that strikes his back throws his chest out
		local hit, side = 0, 0
		for n = 1, 8 do
			local p = pulse(T - K.ping - K.gap * (n - 1), 0.03, 0.2)
			hit += p
			side += if n % 2 == 1 then p else -p
		end
		extra = { Waist = V(0.24 * hit, 0.2 * side, 0), Neck = V(0.12 * hit, 0, 0), LLeg = V(0.1 * math.sin(T * 1.9) - 0.16 * hit, 0, 0), RLeg = V(0.1 * math.sin(T * 1.6 + 2) - 0.16 * hit, 0, 0), LArm = V(0.09 * math.sin(T * 1.4 + 1), 0, 0), RArm = V(0.09 * math.sin(T * 1.7 + 3), 0, 0) }
	end
	me.Look, me.Extra = look and w.Space * look, extra
	-- the planet goes with the lens, as a thing without end far away does; really far off, weak phones would not draw it (500 studs is their limit)
	for _, q in SKY do
		if T < K[q[1]] or q[1] == "Length" then
			w.sky = q
			local turn = ANG(0, rad(-q[2]), 0) * ANG(rad(q[3]), 0, 0)
			local p = workspace.CurrentCamera.CFrame.Position + turn * V(0, 0, -q[4])
			S.planet:PivotTo(CF(p) * turn)
			shine(S.halo, w.Space:PointToObjectSpace(p), 310, 0.35, rgb(110, 170, 255))
			break
		end
	end
	local high = T >= K.hero -- seen from the rim the plain lies higher: its far edge must not run before the planet
	if w.high ~= high then
		w.high = high
		S.plain[1]:PivotTo(w.Space * CF(0, if high then 27 else 0, 0))
	end
	w.Show(S.hills, high)
	w.Show(S.plain, high or T < K.face or T >= K.ball and T < K.ring)
	-- light in the ground: a wave runs out from the bud, then it beats with the great one
	w.beat = 0
	for _, t in K.beats do
		w.beat = math.max(w.beat, pulse(T - t, 0.07, 0.42) * (if w.Calm then 0.1 else 1))
	end
	local front = if T < K.veins then -20 else 124 * span(T, K.veins, K.veins + 1.1) ^ 0.8
	for i, p in S.veins do
		local on, hot = span(front, 13 * i - 17, 13 * i), math.max(0, 1 - math.abs(front - 13 * i + 7) / 24)
		local a = 1 - math.floor(on * math.min(1, 0.55 + 0.5 * hot + 0.45 * w.beat) * 20 + 0.5) / 20
		if a ~= p.Transparency then
			p.Transparency, p.Color = a, VEIN:Lerp(WHITE, math.max(hot, w.beat) * 0.8)
		end
	end
	-- the small bud: it lights up at his touch and sinks into the ground
	w.Show(S.budModels, T < K.grow)
	if T < K.grow then
		local lit = pulse(T - K.tap, 0.05, 0.9)
		S.budGlow.Color = ICE:Lerp(WHITE, lit)
		put(b, S.bud, w.Space * CF(0, -4 * smooth(span(T, K.veins + 0.1, K.veins + 0.9)), 0) * ANG(0, 0.5 * lit * math.sin(T * 40) * 0.06, 0), 1)
	end
	-- the crystals in the floor, from the rim inwards
	local field = T >= K.grow - 0.4
	w.Show(S.fieldModels, field)
	if high then
		if not w.crown then
			w.crown = true
			for _, q in S.field do
				put(b, q, w.Space * CF(0, -90, 0), q.k)
			end
			move(b)
		end
		for _, q in CROWN do
			local g = if q[7] then over(span(T, K.hero + q[7], K.hero + q[7] + 0.35)) else 1
			put(b, S.field[q[1]], w.Space * CF(polar(q[2], q[3], q[6] - (1 - g) * 6)) * ANG(0, rad(q[5]) + (1 - g) * 1.6, 0), q[4])
		end
	elseif field and not (w.grown and T > K.ball) then
		for i, q in FIELD do
			local t = K.grow - 0.3 + (56 - q[3]) / 36 * 0.95
			local g = over(span(T, t, t + 0.45))
			put(b, S.field[i], w.Space * CF(polar(q[2], q[3], -(1 - g) * (TALL[q[1]] * q[4] + 5))) * ANG(0, rad(q[5]) + (1 - g) * 1.6, 0), q[4])
		end
		w.grown = T > K.ball
	end
	local near = T >= K.grow and T < K.face
	w.Show(S.nearModels, near)
	if near then
		for i, q in NEAR do
			local g = over(span(T, K.grow + q[6], K.grow + q[6] + 0.32))
			put(b, S.near[i], w.Space * CF(q[2], -(1 - g) * (TALL[q[1]] * q[4] + 3), q[3]) * ANG(0, rad(q[5]) + (1 - g) * 1.8, 0), q[4])
		end
	end
	-- the one he looks through; at the end two scales cross before it
	local pane = T >= K.face - 0.1 and T < K.shut
	w.Show(S.paneModels, pane)
	if pane then
		local g = over(span(T, K.face - 0.1, K.face + 0.4))
		local at = CF(-0.1, 5 - 9 * (1 - g), 3) * ANG(0, rad(8 + 80 * (1 - g)), rad(6))
		put(b, S.pane, w.Space * at, 0.3)
		local run = -2.4 + 5 * span(T, K.face + 0.4, K.face + 1.05)
		for i, c in { -0.62, -0.06, run, run - 0.75 } do -- slanted lines over its window (2.35 x 3.9 studs); c = where one crosses the middle
			local lo, hi = math.max(-1.9, (-1.12 - c) / 0.5), math.min(1.9, (1.12 - c) / 0.5)
			local s = S.streaks[i]
			s.Enabled = hi - lo > 0.4
			if s.Enabled then
				s.Attachment0.CFrame, s.Attachment1.CFrame = CF(at * V(c + 0.5 * lo, lo, 0.2)), CF(at * V(c + 0.5 * hi, hi, 0.2))
			end
		end
	elseif w.pane then
		for _, s in S.streaks do
			s.Enabled = false
		end
	end
	w.pane = pane
	local scales = pane or T >= K.shut and T < K.mirrors
	w.Show(S.scaleModels, scales)
	if pane then
		for i, side in { -1, 1 } do
			local g, c = over(span(T, K.face + 0.15 * i, K.face + 0.15 * i + 0.45)), smooth(span(T, K.close - 0.5, K.close - 0.1))
			put(b, S.scales[i], w.Space * CF(side * (3.1 - 1.9 * c), 1.4 - 8 * (1 - g) + 0.8 * c, 1.7 + 0.5 * i + 2 * c) * ANG(0, rad(-30 * side + 60 * (1 - g)), rad(-15 * side + 6 * side * c)), 0.38)
		end
	end
	w.Show(S.mirrorModels, T >= K.mirrors - 0.2 and T < K.hero)
	w.Show(S.rocks, T < K.bud)
	move(b)
	-- its light
	local lit = math.floor((if T >= K.crack then 0.75 * (1 - span(T, K.ping, K.mirrors)) else w.beat) * 20 + 0.5) / 20
	if lit ~= w.lit then
		w.lit = lit
		for _, p in S.scales.glow do
			p.Color = ICE:Lerp(WHITE, lit)
		end
	end
	local core, key = S.core, S.key
	if T < K.grow then
		core.Parent.Position, core.Range, core.Brightness = w.P(0, 2.8, -0.9), 14, 0.2 + 1.6 * pulse(T - K.tap, 0.05, 1.4)
	elseif T < K.ball then
		core.Parent.Position, core.Range, core.Brightness = w.P(0, 7, 2), 26, 0.5
	elseif T < K.mirrors then
		core.Parent.Position, core.Range, core.Brightness = w.Space * (if T < K.crack then HEART else w.middle + V(0, 2, 3)), 60, if T < K.crack then 0.3 + 2.5 * w.beat else 0.7
	else
		core.Parent.Position, core.Range, core.Brightness = w.Space * (w.middle + V(0, 4, -5)), 24, 0.6
	end
	key.Parent.Position, key.Brightness = if T >= K.shut and T < K.ball then w.P(0.6, 1.4, 3.4) else w.Space * (at + V(3, 6, 9)), if T < K.bud or T >= K.ball and T < K.crack then 0 else 0.35
	if T >= K.ball and T < K.mirrors then
		shine(S.aura, if T < K.crack then HEART else w.middle, if T < K.crack then 52 else 34, if T < K.crack then 0.9 - 0.6 * w.beat else 0.55, ICE)
	else
		S.aura.Enabled = false
	end
end

-- his image in hollow crystal i: the chest at c (set space), looking along yaw (degrees off +Z). A flat mirror through his own chest turns his left
-- and right round where he is; then it is carried over into the crystal
local function reflect(w, i, c, yaw)
	local me, t = w.Me, w.twins[i]
	local f = me.Root.CFrame.LookVector
	t:Step(me.Torso.Position, Vector3.zAxis, 180 - yaw - math.deg(math.atan2(-f.X, -f.Z)))
	local d = w.Space * c - me.Torso.Position
	for k, cf in t.cfs do
		t.cfs[k] = cf + d
	end
	workspace:BulkMoveTo(t.list, t.cfs, Enum.BulkMoveMode.FireCFrameChanged)
end

function X.Late(w, film)
	local T, K, me, S = film.T, w.K, w.Me, w.Set
	Lighting:FindFirstChild("FilmSky").SkyboxOrientation = V(-70, -w.sky[5], 0)
	w.old:Show(T < K.ball)
	if T < K.ball then
		local f = if T < K.land then 10 + 10 * math.sin(T * 5) else 4 + 3 * math.sin(T * 2)
		local fold = if T >= K.shut then 46 elseif T >= K.veins then 18 else 34 * smooth(span(T, K.land, K.land + 0.4))
		w.old:Pose(me.Torso.CFrame * w.old.Attach, f, fold, 4, fold * 0.6)
	end
	local building = T >= K.turn and T < K.mirrors
	w.new:Show(building)
	if building then
		local last = K.ping + K.gap * 7
		local open = over(span(T, last, last + 0.2))
		local shut = 1
		for n = 3, 8 do
			shut -= over(span(T, K.ping + K.gap * (n - 1), K.ping + K.gap * (n - 1) + 0.2)) / 6
		end
		w.new:Pose(me.Torso.CFrame * w.new.Attach, -6 + 12 * open, 8 + 34 * shut, -4 + 6 * open, 6 + 14 * shut)
		for _, e in w.new.all do
			e.p.LocalTransparencyModifier = if T >= K.ping + K.gap * ((e.n or 1) - 1) then 0 else 1
		end
	end
	if T >= K.shut and T < K.mirrors then
		local b = S.batch
		for i, s in SCALES do
			local cf, k = scaleAt(w, s, T)
			put(b, S.scales[i], w.Space * (cf or CF(0, -70, 0)), k or S.scales[i].k)
		end
		move(b)
	end
	local b = S.batch
	for i, q in MIRRORS do
		if T < 0.2 then -- their pictures are made while the cloud is still shut
			reflect(w, i, V(0, -80, 0), 0)
		elseif T >= K.mirrors - 0.2 and T < K.hero then
			local g = over(span(T, K.stats[i] - 0.6, K.stats[i] + 0.05))
			local cf = if T < K.mirrors then CF(0, -90, 0) else CF(q[1] + UP * ((1 - g) * (if i == 3 then 44 else -46) + 0.4 * math.sin(T * 1.3 + i * 2))) * ANG(0, rad(180 + q[2] + 70 * (1 - g) * (if i == 1 then -1 else 1)), rad(2 * math.sin(T * 1.1 + i)))
			put(b, S.mirrors[i], w.Space * cf, 1)
			reflect(w, i, cf * V(0, 0.4, 3), 180 + q[3])
		else
			w.twins[i]:Step()
		end
	end
	move(b)
end

function X.Stand(w, char)
	local me, back = w.Me, char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
	if me.held then
		me:Vanish(me.held)
	end
	if back then
		w.old:Pose(back.CFrame * w.old.Attach, 12, 0, 6, 0)
	end
	w.new:Show(false)
end
function X.Door(w)
	w.Me:ShowWings(false)
	w.old:Pose(w.Me.Torso.CFrame * w.old.Attach, 12, 0, 6, 0)
end

function X.Clean(w)
	if w.lat then
		Lighting.GeographicLatitude = w.lat
	end
	for _, r in { w.old, w.new } do
		r.Model:Destroy()
	end
	for _, t in w.twins or {} do
		t:Destroy()
	end
	if w.deck then
		w.deck.hide()
	end
end

return X
