--!nocheck
-- Cine/SetsRainbow (2026-12-23, docs/SET_FILMS.md "2 Rainbow"): "The ride". He sits on a rock in the rain with his paper wings over his head. The
-- cloud tears, a slide shoots out from under his feet, and he rides it standing, down a grey valley to a pool. The slide is a harp of seven bands:
-- at each note one band gets its colour back and with it a part of the valley (poppies, maples, the yellow hill, the grass, the water, the far
-- mountains, the lavender), and one more piece of the new wings stands on his back. A ski jump, the wings open whole, and he skims over the pool:
-- its water shows them to him from below, then on his back he sees them themselves. Each time his toes touch the water a stat jumps out of it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local X = { Slot = "Rainbow", Once = true }
local TX, R = FXKit.T, FXKit.recipe
local V, CF, rad = Vector3.new, CFrame.new, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, UP = Color3.new(1, 1, 1), Vector3.yAxis
local rgb = Color3.fromRGB

do -- this film's own poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	for name, p in {
		-- knees up, both hands over his head on the paper wings
		rainbowRain = { Root = D(8), RootDrop = V(1), Waist = D(-16), Neck = D(-8), LArm = D(166, 0, -12), RArm = D(166, 0, 12), LElbow = D(24), RElbow = D(24), LLeg = D(112, 0, -6), RLeg = D(118, 0, 8), LKnee = D(-112), RKnee = D(-124) },
		rainbowToes = { Root = D(12), RootDrop = V(1), Waist = D(-8), Neck = D(-24, 0, 4), LArm = D(160, 0, -20), RArm = D(160, 0, 20), LElbow = D(30), RElbow = D(30), LLeg = D(98, 0, -8), RLeg = D(104, 0, 10), LKnee = D(-74), RKnee = D(-96) },
		-- the first drop of colour on his nose, then a hand held out from under the roof for the next
		rainbowNose = { Root = D(14), RootDrop = V(1), Waist = D(6), Neck = D(24, 0, -8), LArm = D(168, 0, -26), RArm = D(168, 0, 26), LElbow = D(34), RElbow = D(34), LLeg = D(104, 0, -14), RLeg = D(110, 0, 16), LKnee = D(-98), RKnee = D(-108) },
		rainbowPalm = { Root = D(10), RootDrop = V(1), Waist = D(-4, 8), Neck = D(8, -10, 8), LArm = D(166, 0, -14), RArm = D(92, 0, 34), LElbow = D(26), RElbow = D(14), LLeg = D(106, 0, -10), RLeg = D(112, 0, 12), LKnee = D(-104), RKnee = D(-112) },
		-- the ground runs away under him: he sits on nothing and rows
		rainbowRowA = { Root = D(20), RootDrop = V(0.8), Waist = D(-6, 14), Neck = D(6), LArm = D(120, 0, -62), RArm = D(-20, 0, 74), LElbow = D(20), RElbow = D(24), LLeg = D(84, 0, -26), RLeg = D(60, 0, 30), LKnee = D(-20), RKnee = D(-54) },
		rainbowRowB = { Root = D(20), RootDrop = V(0.8), Waist = D(-6, -14), Neck = D(6), LArm = D(-20, 0, -74), RArm = D(120, 0, 62), LElbow = D(24), RElbow = D(20), LLeg = D(60, 0, -30), RLeg = D(84, 0, 26), LKnee = D(-54), RKnee = D(-20) },
		-- down the first drop, low
		rainbowDrop = { Root = D(-6), RootDrop = V(0.62), Waist = D(-26), Neck = D(20), LArm = D(40, 0, -78), RArm = D(40, 0, 78), LElbow = D(20), RElbow = D(20), LLeg = D(92, 0, -16), RLeg = D(74, 0, 16), LKnee = D(-112), RKnee = D(-96) },
		-- a surfer: chest to the left, the right foot leads
		rainbowBurst = { RootDrop = V(0.3), Waist = D(10, -26), Neck = D(16, -20), LArm = D(20, 0, -116), RArm = D(20, 0, 116), LElbow = D(12), RElbow = D(12), LLeg = D(24, 0, -26), RLeg = D(30, 0, 30), LKnee = D(-46), RKnee = D(-54) },
		rainbowSurf = { RootDrop = V(0.26), Waist = D(-16, -34), Neck = D(4, -34), LArm = D(-10, 0, -84), RArm = D(24, 0, 80), LElbow = D(28), RElbow = D(18), LLeg = D(26, 0, -28), RLeg = D(34, 0, 30), LKnee = D(-52), RKnee = D(-58) },
		rainbowWobble = { RootDrop = V(0.1), Root = D(4, 0, -12), Waist = D(8, -20, 16), Neck = D(8, -20, -14), LArm = D(20, 0, -136), RArm = D(-20, 0, 54), LElbow = D(16), RElbow = D(40), LLeg = D(6, 0, -12), RLeg = D(58, 0, 34), LKnee = D(-18), RKnee = D(-70) },
		rainbowTouch = { RootDrop = V(0.42), Root = D(-8, 0, 6), Waist = D(-12, 12, 8), Neck = D(10, -6, -8), LArm = D(12, 0, -100), RArm = D(34, 0, 72), LElbow = D(6), RElbow = D(44), LLeg = D(56, 0, -20), RLeg = D(30, 0, 28), LKnee = D(-90), RKnee = D(-62) },
		rainbowTuck = { Root = D(-14), RootDrop = V(0.6), Waist = D(-34), Neck = D(34), LArm = D(-58, 0, -26), RArm = D(-58, 0, 26), LElbow = D(18), RElbow = D(18), LLeg = D(98, 0, -10), RLeg = D(88, 0, 12), LKnee = D(-118), RKnee = D(-112) },
		-- in the air: the whole body one bow, then loose
		rainbowSoar = { Waist = D(22), Neck = D(26), LArm = D(-34, 0, -88), RArm = D(-34, 0, 88), LElbow = D(8), RElbow = D(8), LLeg = D(-26, 0, -8), RLeg = D(-6, 0, 10), LKnee = D(-34), RKnee = D(-66) },
		rainbowSkim = { Waist = D(8), Neck = D(30), LArm = D(-10, 0, -74), RArm = D(-10, 0, 74), LElbow = D(14), RElbow = D(14), LLeg = D(-6, 0, -8), RLeg = D(4, 0, 8), LKnee = D(-10), RKnee = D(-26) },
		rainbowToe = { Waist = D(12), Neck = D(28), LArm = D(-6, 0, -84), RArm = D(-6, 0, 84), LElbow = D(14), RElbow = D(14), LLeg = D(-10, 0, -8), RLeg = D(44, 0, 6), LKnee = D(-16), RKnee = D(-12) },
		rainbowFloat = { Waist = D(6), Neck = D(-8), LArm = D(4, 0, -98), RArm = D(4, 0, 98), LElbow = D(14), RElbow = D(14), LLeg = D(8, 0, -12), RLeg = D(20, 0, 10), LKnee = D(-18), RKnee = D(-38) },
		rainbowKick = { Waist = D(-2), Neck = D(-14), LArm = D(10, 0, -108), RArm = D(10, 0, 108), LElbow = D(18), RElbow = D(18), LLeg = D(-22, 0, -10), RLeg = D(30, 0, 10), LKnee = D(-6), RKnee = D(-54) },
		-- on the stone: he finds his balance, then stands
		rainbowTip = { RootDrop = V(0.12), Root = D(2, 0, 10), Waist = D(2, 0, -14), Neck = D(4, 0, 10), LArm = D(10, 0, -72), RArm = D(24, 0, 124), LElbow = D(20), RElbow = D(20), LLeg = D(60, 0, -22), RLeg = D(8, 0, 6), LKnee = D(-76), RKnee = D(-18) },
		rainbowHero = { Waist = D(7, 6), Neck = D(4, 8), LArm = D(14, 0, -48), RArm = D(4, 0, 40), LElbow = D(34), RElbow = D(26), LLeg = D(-4, 0, -11), RLeg = D(10, 0, 10), LKnee = D(-4), RKnee = D(-14) },
	} do
		BodyPose.POSES[name] = p
	end
end

------------------------------------------------------------------------------------------------------------ the land, in set space

local HUES = { rgb(255, 72, 104), rgb(255, 140, 56), rgb(255, 212, 62), rgb(92, 216, 108), rgb(46, 194, 240), rgb(92, 130, 255), rgb(170, 104, 255) }
local SLATE, PEARL, LEAD = rgb(118, 126, 150), rgb(178, 186, 212), rgb(96, 108, 136)

-- the slide: x, y, z, bank (degrees; + = its left edge is the high one): the same list as in tools/art/wing_sets_rainbow.py
local PATH = { { 50, 250, -885, 0 }, { 36, 212, -815, 0 }, { -14, 176, -735, -6 }, { -66, 148, -655, -26 }, { -66, 122, -565, -32 }, { 0, 100, -480, -24 }, { 92, 82, -405, 6 }, { 150, 62, -320, 30 }, { 140, 38, -232, 30 },
	{ 94, 18, -170, 12 }, { 64, 13, -126, 0 }, { 47, 21, -93, 0 }, { 35, 38, -66, 0 } }
-- the ride: seconds, studs down the slide; the notes; the seven bands' stretches end after so many studs
local GO = { { 0, 0 }, { 0.55, 46 }, { 1.15, 160 }, { 2, 291 }, { 3, 440 }, { 4, 594 }, { 5, 750 }, { 6, 908 }, { 6.62, 1008 } }
local NOTE = { 1.3, 1.95, 2.6, 3.25, 3.95, 4.65, 5.3 }
local FALL, LIP = 1.13, 6.58
-- which piece of the new wings a note brings
local PIECE = { Mount = 1, WingL = 2, WingR = 3 } -- the last four notes open them, a quarter each
-- his place across the slide (studs to the right of its middle) and how far his chest is turned to the left
local CARVE = { { 0, 0, 0 }, { 1.1, 2, 8 }, { 1.35, 9.5, 50 }, { 1.95, 7.5, 74 }, { 2.6, 3.6, 70 }, { 3.25, 0, 52 }, { 3.85, -7.5, 16 }, { 4.2, -9.6, 6 }, { 4.75, -9.6, 8 }, { 5.3, -8, 26 }, { 5.95, -2, 16 }, { 6.5, 0, 0 } }
-- the lens round him: seconds, degrees (0 = behind him, 90 = at his right), how far, how high over his chest, how far down the slide it looks
local EYE1 = { { 0, 14, 14.5, 9.5, 34 }, { 0.5, 9, 13.5, 7.4, 26 }, { 0.95, 2, 12, 5.4, 20 }, { 1.13, 0, 10.5, 4.6, 16 } }
local EYE2 = { { 1.13, 180, 27, 4, 0 }, { 1.5, 190, 15, 2.6, 0 }, { 2, 208, 12.5, 2.6, 0 }, { 2.55, 214, 13, 4, 0 }, { 3.05, 196, 18.5, 8, -4 }, { 3.5, 170, 19, 8, -4 }, { 3.95, 146, 14, 4, 0 }, { 4.45, 128, 12.5, 2.4, 0 },
	{ 4.95, 94, 15, 4, 4 }, { 5.45, 46, 18.5, 5.4, 11 }, { 6, 10, 18, 5, 9 }, { 6.6, 0, 19.5, 2.8, 4 } }

-- what stands in the valley: model, x, y, z, turn, scale, the note that gives it its colour
local LAND = {
	{ "HillA", -152, 96, -748, 20, 1.15, 1 },
	{ "HillB", 66, 90, -668, -30, 1.25, 2 },
	{ "HillA", 92, 64, -578, 160, 1, 3 },
	{ "HillA", -182, 6, -330, 40, 1.05, 6 },
	{ "HillA", 212, 4, -140, -70, 0.95, 7 },
	{ "HillB", -238, 0, -150, 10, 1.1, 7 },
	{ "HillB", -214, 56, -560, 0, 1.3, 4 },
	{ "HillA", -236, 24, -440, 90, 1.2, 4 },
	{ "HillA", 286, 40, -500, 80, 1.25, 4 },
	{ "HillB", 282, 8, -330, 50, 1.15, 4 },
	{ "HillB", 170, 100, -730, 70, 1.3, 4 },
	{ "Peak", -560, -10, -760, 50, 1.25, 6 },
	{ "Peak", -330, -20, -1080, 12, 1.4, 6 },
	{ "Peak", 210, -20, -1160, -14, 1.5, 6 },
	{ "Peak", 640, -20, -660, -60, 1.4, 6 },
	{ "Peak", 420, -60, 620, 200, 1.3, 6 },
	{ "Peak", -120, -70, 800, 170, 1.4, 6 },
	{ "Peak", -620, -50, 330, 120, 1.3, 6 },
	{ "Fall", -120, 88, -640, 180, 0.8, 5 },
	{ "Fall", 232, 24, -440, 190, 0.8, 5 },
}
-- the beds a hill's flowers grow on, in the model's own studs
local BEDS = { HillA = { { -60, 39, 14 }, { -32, 65, 0 }, { 14, 70, 14 }, { 54, 40, 24 }, { -2, 47, 38 }, { -38, 26, 46 } }, HillB = { { -30, 48, 20 }, { 28, 47, 24 }, { -14, 76, 6 }, { 8, 28, 45 }, { 26, 70, 2 } } }
-- round trees in an alley along the slide: studs down it, how far off its middle to the right, scale; and some by the pool: x, z, scale, colour
local ALLEY = { { 205, 44, 2.2 }, { 232, -48, 2.5 }, { 262, 50, 2.6 }, { 300, 46, 2.3 }, { 330, -50, 2.7 }, { 352, 50, 2.5 }, { 398, 48, 2.3 }, { 418, -46, 2.4 }, { 452, 50, 2.6 }, { 486, -48, 2.3 }, { 500, 46, 2.5 }, { 548, 48, 2.6 },
	{ 604, 46, 2.3 }, { 650, 48, 2.4 }, { 706, 44, 2.1 }, { 752, -40, 2 }, { 768, 42, 1.8 }, { 812, -36, 1.5 }, { 830, 38, 1.4 } }
local GROVE = { { -112, -78, 1.5, 6 }, { -130, -40, 1.8, 5 }, { -90, -118, 1.7, 4 }, { 122, -20, 1.5, 7 }, { 118, 44, 1.7, 1 }, { -118, 52, 1.6, 2 }, { -30, -128, 1.4, 3 }, { 4, -122, 1.6, 2 } }
-- the valley's floor: north of z it lies so high
local FLOOR = { { -128, 6 }, { -228, 14 }, { -328, 26 }, { -432, 44 }, { -538, 66 }, { -648, 92 }, { -764, 118 } }
-- the lid of rain cloud: x, y, z, turn, scale
local LID = { { -250, 330, -560, 10, 8 }, { 40, 352, -430, 160, 8.5 }, { 300, 326, -520, 30, 8 }, { -170, 346, -250, 200, 8 }, { 180, 340, -180, 80, 8.5 }, { -330, 350, -860, 60, 8 }, { 260, 356, -830, 120, 8 }, { 0, 330, -40, 30, 8 }, { -60, 372, -700, 90, 7 } }
local BANKS = { { -110, 196, -960, 20, 3.4 }, { 150, 188, -950, 190, 3.6 }, { 20, 160, -1010, 0, 4 }, { -40, 240, -1010, 100, 2.6 }, { -430, -10, -420, 80, 5 }, { 460, -10, -330, 100, 5 }, { -300, -34, 130, 40, 4.4 }, { 320, -34, 130, 150, 4.6 },
	{ 40, -44, 330, 0, 5 }, { -190, -46, 420, 170, 5 }, { 250, -50, 470, 30, 5 } }

local ON, LONG = Sets.Curve((function()
	local p = {}
	for i, q in PATH do
		p[i] = V(q[1], q[2], q[3])
	end
	return p
end)())
local FAR = { 0 }
for i = 2, #PATH do
	FAR[i] = FAR[i - 1] + (V(PATH[i][1], PATH[i][2], PATH[i][3]) - V(PATH[i - 1][1], PATH[i - 1][2], PATH[i - 1][3])).Magnitude
end

-- the slide s studs down: its middle, the way it goes, its right, its up
local function deckAt(s)
	local p, d = ON(s / LONG)
	local i = 2
	while i < #PATH and s > FAR[i] do
		i += 1
	end
	local r = rad(PATH[i - 1][4] + (PATH[i][4] - PATH[i - 1][4]) * smooth(span(s, FAR[i - 1], FAR[i])))
	local x = d:Cross(UP).Unit
	local y = x:Cross(d)
	return p, d, x * math.cos(r) - y * math.sin(r), y * math.cos(r) + x * math.sin(r)
end

-- a smooth way through keys { time, value, value ... }: value c at time t
local function glide(k, t, c)
	local n = #k
	if t <= k[1][1] then
		return k[1][c]
	elseif t >= k[n][1] then
		return k[n][c]
	end
	local i = 2
	while t > k[i][1] do
		i += 1
	end
	local function slope(j)
		local a, b = k[math.max(j - 1, 1)], k[math.min(j + 1, n)]
		return (b[c] - a[c]) / (b[1] - a[1])
	end
	local a, b, h = k[i - 1], k[i], k[i][1] - k[i - 1][1]
	local u = (t - a[1]) / h
	local u2, u3 = u * u, u * u * u
	return a[c] * (2 * u3 - 3 * u2 + 1) + slope(i - 1) * h * (u3 - 2 * u2 + u) + b[c] * (3 * u2 - 2 * u3) + slope(i) * h * (u3 - u2)
end

-- the way he heads r seconds into the ride, flat, without the slide's small turns
local function heading(r)
	local s = glide(GO, r, 2)
	local d = ON(math.min(s + 45, LONG) / LONG) - ON(math.max(s - 25, 0) / LONG)
	return V(d.X, 0, d.Z).Unit
end

-- the slide's surface s studs down, x studs to the right of its middle
local function top(s, x)
	local p, _, side, up = deckAt(s)
	return p + side * x + up * (0.02 * x * x)
end

-- his feet r seconds into the ride: on the blocks, which are straight where the slide bends. flow = the bend itself, for the lens
local BLOCK = LONG / 42
local function rider(r, flow)
	local s, x, turn = glide(GO, r, 2), glide(CARVE, r, 2), glide(CARVE, r, 3)
	local _, d, side, up = deckAt(s)
	local a, at = math.atan(0.04 * x), top(s, x)
	local n = up * math.cos(a) - side * math.sin(a)
	if not flow then
		local b = math.min(s // BLOCK, 41) * BLOCK
		at += n * (top(b + 1, x):Lerp(top(b + BLOCK - 1, x), (s - b - 1) / (BLOCK - 2)) - at):Dot(n)
	end
	return CFrame.lookAlong(at, d, n * 0.8 + UP * 0.2) * CFrame.Angles(0, rad(turn), 0)
end

-- the lens r seconds into the ride: where it is and what it looks at
local function lens(keys, r)
	local feet, f = rider(r, true).Position, heading(r)
	local side, a, chest = f:Cross(UP), rad(glide(keys, r, 2)), feet + UP * 3.4
	return chest + (side * math.sin(a) - f * math.cos(a)) * glide(keys, r, 3) + UP * glide(keys, r, 4), chest + select(2, deckAt(glide(GO, r, 2))) * glide(keys, r, 5)
end

local TOP = V(50, 250, -885)
local OUT = heading(0)
local SEAT = CFrame.lookAlong(TOP - OUT * 3.8, OUT) * CFrame.Angles(0, rad(16), 0) -- on the edge of the rock, the valley at his feet

-- the jump off the slide's end, by scene seconds
local ARC = Sets.Curve({ V(35, 38, -66), V(28, 60, -46), V(20, 74, -22), V(10, 72, 0), V(-4, 46, 22), V(-18, 12, 40) })
local HANG = { { 0, 0 }, { 0.42, 0.36 }, { 0.8, 0.5 }, { 1.42, 1 } }
local SUNNY = V(-0.32, 0.3, -0.9).Unit
-- over the pool, u = 0 to 1: his body, the way he flies, his roll, how flat he lies, what he looks at. First toward the lens, the water's picture of
-- him under him; then on his back
local function skim(u)
	local p = V(-16 + 5 * u, 5 - 0.8 * math.sin(math.pi * u), -66 + 88 * u)
	return p, V(0.08, 0, 1).Unit, 10 * math.sin(5 * u), 66, p + V(-6 + 12 * u, -9, 5)
end
local function float(u)
	return V(30 - 5 * u, 5.2, -34 + 84 * u), V(-0.05, 0, 1).Unit, 180 - 72 * (1 - smooth(span(u, 0, 0.16))), 110
end
-- the last picture's lens: nothing tall stands in the fan before it, so that the wings have the sky behind them
local STAND, FAN = V(8, 0, 24), 17

------------------------------------------------------------------------------------------------------------ key times, scene seconds

local WHOLE = { tear = 1.3, shot2 = 1.95, beam = 2.55, shoot = 3.75, ride = 4.75, skim = 1.42, stats = { 1.15, 2.55, 3.35 }, over = 1.95, hero = 4.1, tail = 3.35 }
local SHORT = { tear = -9, shot2 = -8, beam = -7, shoot = -6, ride = -4.3, skim = 1.2, stats = { 0.3, 0.68, 1.06 }, over = 1.45, hero = 1.45, tail = 2.3 }
for _, K in { WHOLE, SHORT } do -- after the lip everything is counted from there
	K.lip = K.ride + LIP
	K.skim = K.lip + K.skim
	K.over, K.hero = K.skim + K.over, K.skim + K.hero
	for i, t in K.stats do
		K.stats[i] = K.skim + t
	end
	K.open = K.lip + 0.52 -- the wings, at the top of the jump
	K.Length = K.hero + K.tail
	K.beads = { K.beam, K.beam + 0.5, K.beam + 0.8 } -- the drops of colour: one on his nose, two in his hand
end

-- his body at the time t, on the way it is on at the time T (t may lie a little before that way begins)
local function way(K, T, t)
	if T < K.skim then
		return (ARC(glide(HANG, t - K.lip, 2)))
	elseif T < K.over then
		return (skim((t - K.skim) / (K.over - K.skim)))
	end
	return (float((t - K.over) / (K.hero - K.over)))
end

------------------------------------------------------------------------------------------------------------ the set

local function ground(z)
	local h = 2.4
	for _, f in FLOOR do
		if z < f[1] then
			h = f[2]
		end
	end
	return h
end

local function clear(p)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	return p
end

function X.Build(w)
	local S = { bands = {}, land = {}, blooms = {}, lid = {}, fan = {}, far = {}, high = {}, beads = {} }
	local function inFan(p)
		local v, d = V(p.X, 0, p.Z) - STAND, -STAND.Unit
		return v:Dot(d) > 0 and math.deg(math.abs(math.atan2(v:Cross(d).Y, v:Dot(d)))) < FAN
	end
	local slide = w.Prop("RainbowSlide", CF())
	for k = 1, 7 do
		S.bands[k] = {}
		for j = 1, 5 do
			local p = Sets.Parts(slide, "TintB" .. k .. "S" .. j)[1]
			S.bands[k][j] = { p = p, cf = p.CFrame, size = p.Size }
			p.Color = PEARL
			if j < 5 then
				table.insert(if j > 2 then S.far else S.high, p)
			end
		end
	end
	-- a thing with colours of its own: its parts, the note that wakes it, how long after it, the two tones
	local function wakes(parts, n, late, color)
		if #parts > 0 then
			Sets.Paint(parts, if n == 5 then LEAD else SLATE)
			table.insert(S.land, { parts = parts, n = n, late = late, from = if n == 5 then LEAD else SLATE, to = color, u = 0 })
		end
	end
	local deep = function(c, k) return c:Lerp(rgb(46, 34, 110), k) end
	S.ledge = w.Prop("RainbowLedge", CFrame.lookAlong(TOP, OUT))
	S.gate = w.Prop("RainbowGate", (function() local p, d = deckAt(150) return CFrame.lookAlong(p, V(d.X, 0, d.Z)) end)())
	S.wall = w.Prop("RainbowWall", CF())
	S.ground = w.Prop("RainbowGround", CF())
	S.pool = w.Prop("RainbowPool", CF())
	table.insert(S.high, S.ledge)
	table.insert(S.high, S.gate)
	for _, m in { S.ledge, S.gate, S.wall, S.ground } do
		wakes(Sets.Parts(m, "TintGrass"), 4, if m == S.wall then 0.25 elseif m == S.gate then 0.5 else 0.05, deep(HUES[4], 0.06))
		wakes(Sets.Parts(m, "TintWater"), 5, if m == S.wall then 0 else 0.3, HUES[5]:Lerp(WHITE, 0.1))
	end
	for _, q in LAND do
		local n, c = q[7], HUES[q[7]]
		local m = w.Prop("Rainbow" .. q[1], CF(q[2], q[3], q[4]) * CFrame.Angles(0, rad(q[5]), 0), q[6])
		if q[4] < -600 then
			table.insert(S.high, m)
		elseif inFan(V(q[2], 0, q[4])) then
			table.insert(S.fan, m)
		elseif q[4] < -430 or q[2] > 250 then
			table.insert(S.far, m)
		end
		wakes(Sets.Parts(m, "TintA"), n, 0.05, if n == 4 then deep(c, 0.14) else deep(c, 0.1))
		wakes(Sets.Parts(m, "TintB"), n, 0.16, c:Lerp(WHITE, 0.3))
		wakes(Sets.Parts(m, "TintPeak"), n, 0.1, c:Lerp(WHITE, 0.28))
		wakes(Sets.Parts(m, "TintWater"), n, 0.2, c:Lerp(WHITE, 0.15))
		if BEDS[q[1]] and n ~= 4 then
			for i, b in BEDS[q[1]] do
				table.insert(S.blooms, { at = (m:GetPivot() * CF(V(b[1], b[2] - 1.5, b[3]) * q[6])).Position, n = n, late = 0.14 + 0.07 * i, k = 2.3 + 0.5 * (i % 3), turn = i * 73, c = c:Lerp(WHITE, if i % 2 == 0 then 0.42 else 0.12) })
			end
		end
	end
	local function tree(x, z, k, n, late)
		local m = w.Prop("RainbowTree", CF(x, ground(z) - 1, z) * CFrame.Angles(0, x * 1.7 + z, 0), k)
		if inFan(V(x, 0, z)) then
			table.insert(S.fan, m)
		elseif z < -450 then
			table.insert(S.far, m)
		end
		wakes(Sets.Parts(m, "TintCrown"), n, late, HUES[n]:Lerp(WHITE, 0.08))
	end
	for _, q in ALLEY do
		local n = 1
		for i, t in NOTE do
			if q[1] > glide(GO, t, 2) - 6 then
				n = i
			end
		end
		local p, d = ON(q[1] / LONG)
		local at = p + V(d.X, 0, d.Z).Unit:Cross(UP) * q[2]
		tree(at.X, at.Z, q[3], n, 0.05 + math.max(q[1] - glide(GO, NOTE[n], 2), 0) / 700)
	end
	for i, q in GROVE do
		tree(q[1], q[2], q[3], q[4], 0.2)
	end
	for i = 1, 11 do -- flowers round the pool, in the colours' order
		local a = rad(100 + 160 * i / 11)
		local n = 1 + (i * 7 - 7) // 11
		table.insert(S.blooms, { at = w.P(116 * math.sin(a), 2.2, 116 * math.cos(a)), n = n, late = 0.6, k = 1.5 + 0.25 * (i % 3), turn = i * 50, c = HUES[n]:Lerp(WHITE, 0.2) })
	end
	for _, b in S.blooms do
		b.m = w.Prop("RainbowBloom", CF())
		Sets.Paint(Sets.Parts(b.m, "TintHead"), b.c)
		local at = w.Space:PointToObjectSpace(b.at)
		b.m.Parent, b.s, b.leaves, b.top = nil, 0, inFan(at) or at.Z < -430, at.Z < -600
	end
	for i, q in LID do
		local m = w.Prop("RainbowCloud" .. (if i % 2 == 0 then "A" else "B"), CF(q[1], q[2], q[3]) * CFrame.Angles(0, rad(q[4]), 0), q[5])
		local p = Sets.Parts(m)[1]
		table.insert(S.lid, { p = p, cf = p.CFrame, way = if q[1] < 0 then -1 else 1 })
		table.insert(S.high, p)
	end
	S.banks = {}
	for i, q in BANKS do
		table.insert(S.banks, Sets.Parts(w.Prop("RainbowCloud" .. (if i % 2 == 0 then "A" else "B"), CF(q[1], q[2], q[3]) * CFrame.Angles(0, rad(q[4]), 0), q[5]))[1])
	end
	-- the water: see-through, so that what lies upside down under it is its mirror image
	S.pond = clear(Instance.new("Part"))
	S.pond.Shape, S.pond.Material, S.pond.Color, S.pond.Transparency, S.pond.Reflectance = Enum.PartType.Cylinder, Enum.Material.SmoothPlastic, LEAD, 0.52, 0.05
	S.pond.Size, S.pond.CFrame, S.pond.Parent = V(0.4, 208, 208), w.Space * CF(0, -0.2, 0) * CFrame.Angles(0, 0, rad(90)), w.Folder
	S.under = {}
	for _, q in { { -30, -52, -60, 2.2 }, { 46, -52, 46, 2.4 } } do
		table.insert(S.under, Sets.Parts(w.Prop("RainbowCloudA", CF(q[1], q[2], q[3]) * CFrame.Angles(math.pi, q[1], 0), q[4]))[1])
	end
	S.bow = w.Prop("RainbowBow", CF())
	S.bowPart = Sets.Parts(S.bow)[1]
	S.bowSize = S.bowPart.Size
	S.bow.Parent = nil
	S.rays = {}
	for i, q in { { 6, 16 }, { 13, 34 } } do
		S.rays[i] = w.Flow({ From = V(0, 420, -300), To = V(0, 20, -300), W0 = q[1], W1 = q[2], Speed = 0, Tile = 900, Alpha = 1, Tex = TX.beamSoft or TX.glow })
	end
	for i, n in { 1, 3, 5 } do
		local p = clear(Instance.new("Part"))
		p.Shape, p.Size, p.Material, p.Color = Enum.PartType.Ball, V(0.6, 0.6, 0.6), Enum.Material.Neon, HUES[n]
		S.beads[i] = p
	end
	S.sun = w.Emitter(CF(0, 0, 0), V(1, 1, 1), { tex = TX.glow, rate = 12, life = NumberRange.new(0.5), size = NumberSequence.new(420), alpha = FXKit.fade(0.35, 0.3, 0.3), color = ColorSequence.new(rgb(255, 226, 150)), light = 0.9, speed = NumberRange.new(0), locked = true })
	S.star = w.Emitter(CF(0, 0, 0), V(1, 1, 1), { tex = TX.flare, rate = 10, life = NumberRange.new(0.6), size = NumberSequence.new(300), alpha = FXKit.fade(0.45, 0.3, 0.3), color = ColorSequence.new(rgb(255, 244, 214)), light = 1, speed = NumberRange.new(0), rot = NumberRange.new(0), locked = true })
	S.lamp = w.Light(46)
	S.lamp.Color = rgb(255, 232, 180)
	-- what falls off the paper roof, one line of drops at each eave
	S.drips = {}
	for i = 1, 2 do
		S.drips[i] = w.Emitter(CF(TOP), V(5, 0.2, 0.2), { tex = TX.rain, rate = 34, life = NumberRange.new(0.45, 0.6), size = NumberSequence.new(0.7), alpha = FXKit.fade(0.05, 0.05, 0.8), speed = NumberRange.new(0, 1), accel = V(0, -60, 0), light = 0.3, orient = Enum.ParticleOrientation.VelocityParallel, dir = Enum.NormalId.Bottom, spread = Vector2.zero })
	end
	S.spray = {} -- off his feet, and off his hand in the fall
	for i = 1, 2 do
		S.spray[i] = w.Emitter(CF(TOP), V(1, 1, 1), { tex = TX.dust or TX.smoke, rate = 46, life = NumberRange.new(0.3, 0.55), size = FXKit.seq({ 1.2, 3.4, 5 }, 0.4), alpha = FXKit.fade(0.25, 0.1, 0.5), speed = NumberRange.new(14, 30), accel = V(0, -36, 0), light = 0.1, influence = 0.6, drag = 1, spread = Vector2.new(28, 28) })
	end
	S.wind = w.Emitter(CF(TOP), V(44, 24, 30), { tex = TX.line or TX.streak, rate = 90, life = NumberRange.new(0.32, 0.46), size = FXKit.seq({ 5, 8, 6 }, 0.35), alpha = FXKit.fade(0.2, 0.15, 0.7), speed = NumberRange.new(60, 90), light = 0.6, dir = Enum.NormalId.Back, orient = Enum.ParticleOrientation.VelocityParallel, spread = Vector2.zero })
	S.drops = w.Emitter(CF(TOP), V(1, 1, 1), { tex = TX.star4 or TX.twinkle, rate = 30, life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 1.1, 0.5, 0 }, 0.5), alpha = FXKit.fade(0, 0.05, 0.6), speed = NumberRange.new(10, 26), accel = V(0, -30, 0), light = 0.8, spread = Vector2.new(40, 40) })
	S.tips = {} -- light that drips off the wings at the end
	for i = 1, 2 do
		local c = {}
		for k, h in HUES do
			c[k] = ColorSequenceKeypoint.new((k - 1) / 6, h)
		end
		S.tips[i] = w.Emitter(CF(TOP), V(3.4, 2.4, 0.4), { tex = TX.ember, rate = 26, life = NumberRange.new(0.6, 1), size = FXKit.seq({ 0.5, 0.7, 0.3 }, 0.4), alpha = FXKit.fade(0, 0.1, 0.7), speed = NumberRange.new(0, 1), accel = V(0, -16, 0), light = 0.8, color = ColorSequence.new(c) })
	end
	S.ribbons = {}
	for i = 1, 7 do
		local b = w.Flow({ From = TOP, To = TOP + UP, W0 = 2, W1 = 2.4, Speed = 0, Tile = 40 })
		b.Texture, b.Color, b.Segments, b.LightEmission, b.Enabled = "", ColorSequence.new(HUES[i]), 10, 0, false
		b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.12, 0.1), NumberSequenceKeypoint.new(0.5, 0.2), NumberSequenceKeypoint.new(1, 1) })
		S.ribbons[i] = b
	end
	return S
end

------------------------------------------------------------------------------------------------------------ the film

function X.Film(w)
	local tier = w.Data.Tier or 2
	local def, old = WingsConfig.List[tier], WingsConfig.List[tier - 1]
	local K, me, FX, S = if w.Short then SHORT else WHOLE, w.Me, w.FX, w.Set
	w.K, w.def = K, def
	w.old, w.new = Sets.Wings(old.Tier, w.Folder), Sets.Wings(tier, w.Folder)
	w.fit = if me.Wings then me.Wings:GetScale() / w.new.Model:GetScale() else 1
	w.deck = w.St.cine.WingStats(w.St, tier)
	w.twin = me:Twin(w.Folder)
	for _, e in w.new.all do
		e.n = PIECE[(e.p.Name:gsub("Glow", ""))] or 1
	end
	local function P(p) return w.Space * p end
	local function chest() return me.Torso.Position end
	local shots, cues = {}, {}
	local function shot(o) table.insert(shots, o) end
	local function cue(t, o) if t >= 0 then o.At = t table.insert(cues, o) end end
	local function sound(t, key, opts) cue(t, { Sfx = key, Opts = opts }) end
	local function splash(size, colors)
		return function()
			local f = V(w.toe.X, w.P(0, 0.3, 0).Y, w.toe.Z)
			FX.Dust({ At = f, N = 14, R = 0.6, Out = 9, Dir = UP, Spread = 0.55, S0 = 1.4 * size, S1 = 4.6 * size, Life = 0.7, Color = rgb(236, 250, 255), Alpha = 0.1, Rise = -14 })
			FX.Chunks({ At = f, N = 12, R = 0.8, Dir = UP, Spread = 0.6, Speed = 30 * size, Size = { 0.3, 0.75 }, Life = 0.8, G = 70, Colors = { colors, WHITE, rgb(150, 232, 255) } })
			FX.Ring({ At = f, R0 = 1, R1 = 17 * size, Sec = 0.8, H = 1.2, Color = colors })
			FX.Burst("RainbowToe", function() return FXKit.layers(R.twinkles(10), R.stars(8, 26)) end, CF(f), colors, size)
		end
	end

	-- sound
	sound(0, "BedSky")
	if K.ride > 0 then
		sound(0, "RainLoop", { For = K.beam + 0.4, Volume = 0.8 })
		sound(K.tear, "RiserShort", { Land = K.beam - K.tear })
		sound(K.beam, "SparkleRise")
		sound(K.shoot - 0.22, "Hush", { For = 0.2, To = 0.1 })
		sound(K.shoot, "WhooshBig")
		sound(K.shoot, "HitMagic", { Volume = 0.7 })
		sound(K.ride + 0.5, "WindHiss")
	end
	sound(math.max(K.ride, 0), "CueRainbow", { Land = K.open - math.max(K.ride, 0) })
	sound(math.max(K.ride, 0), "SurfRide", { For = K.lip - math.max(K.ride, 0) })
	sound(K.ride + FALL, "WaterSplash", { Volume = 1 })
	sound(K.ride + 3.75, "WaterSplash", { Volume = 0.5, Pitch = 1.2 })
	sound(K.lip - 0.9, "RiserShort", { Land = 0.85 })
	sound(K.lip, "LaunchWhoosh")
	sound(K.lip + 0.2, "Hush", { For = 0.3, To = 0.08 })
	sound(K.open + 0.02, "WingUnfurl")
	sound(K.open + 0.02, "ChoirHit")
	sound(K.skim - 0.42, "WhooshBy")
	sound(K.skim, "GlideShimmer", { For = K.hero - K.skim })
	sound(K.hero, "Fanfare")

	-- the paper pair goes in the fall
	cue(K.ride + FALL, { Shake = { 1.2, 0.4 }, Do = function()
		local at = chest()
		FX.Dust({ At = at, N = 22, R = 3, Out = 40, Dir = heading(FALL), Spread = 0.7, S0 = 4, S1 = 13, Life = 0.7, Color = rgb(226, 240, 255), Alpha = 0.12, Rise = -20 })
		FX.Chunks({ At = at + UP * 2, N = 26, R = 5, Dir = heading(FALL) * 1.2 + UP * 0.5, Spread = 0.8, Speed = 92, Size = { 0.5, 1.5 }, Life = 1.2, G = 40, Drag = 0.9, Colors = { WHITE, rgb(255, 252, 242), old.Colors.Primary, rgb(255, 150, 52) } })
	end })
	for i, t in NOTE do
		cue(K.ride + t, { Sfx = "HarpNote", Opts = { Pitch = ({ 1, 1.12, 1.26, 1.33, 1.5, 1.68, 1.89 })[i] }, Do = function()
			local f, c = me.Feet.Position, HUES[i]
			FX.Burst("RainbowNote", function() return FXKit.layers(R.stars(9, 40), R.twinkles(10)) end, CF(f + UP * 2), c, 1.3)
			FX.Chunks({ At = f + UP, N = 9, R = 1.5, Dir = UP + heading(t) * 1.4, Spread = 0.7, Speed = 76, Size = { 0.5, 1.2 }, Life = 0.9, G = 60, Colors = { c, c:Lerp(WHITE, 0.4) } })
			FX.Burst("RainbowPiece", function() return FXKit.layers(Sets.Core(3.4), R.twinkles(6)) end, me.Torso.CFrame * CF(0, 0, 1), c, 1)
		end })
	end
	cue(K.tear, { Shake = { 0.4, 0.5 }, Do = function()
		Sets.Look({ Light = { Brightness = 1.9, Ambient = rgb(112, 114, 136), OutdoorAmbient = rgb(134, 138, 164), AtmosphereDensity = 0.3, AtmosphereColor = rgb(196, 204, 224) } }, 1.2)
	end })
	for i, n in { 1, 3, 5 } do
		cue(K.beads[i], { Sfx = "RingChime", Opts = { Volume = 0.4, Pitch = 1.3 + 0.15 * i }, Do = function()
			local at = S.beads[i].Position
			FX.Chunks({ At = at, N = 6, R = 0.1, Dir = UP, Spread = 1, Speed = 11, Size = { 0.1, 0.24 }, Life = 0.6, G = 34, Near = 1, Colors = { HUES[n], HUES[n]:Lerp(WHITE, 0.5) } })
			FX.Burst("RainbowBead" .. i, function() return FXKit.layers(R.twinkles(5)) end, CF(at), HUES[n], 0.4)
		end })
	end
	-- wads of cloud he and the lens rush through
	for _, q in { { 0.3, 7 }, { 0.72, -8 }, { 1.62, 8 }, { 2.3, -7 }, { 2.95, 9 }, { 3.5, -9 }, { 5.2, 8 }, { 5.75, -8 }, { 6.2, 9 } } do
		cue(K.ride + q[1] - 0.12, { Do = function()
			local at = P((lens(if q[1] < FALL then EYE1 else EYE2, q[1] + 0.22)))
			FX.Puffs({ At = at + heading(q[1]):Cross(UP) * q[2] + UP * 2, N = 1, S0 = 6, S1 = 9, Life = 0.5, Color = rgb(255, 244, 250), Alpha = 0.12 })
		end })
	end
	cue(K.beam, { Do = function()
		local at = SEAT * V(0, 0.4, -2.4)
		FX.Burst("RainbowToes", function()
			local out = {}
			for _, c in HUES do
				table.insert(out, { n = 5, spec = { tex = TX.star4 or TX.twinkle, light = 0.8, color = ColorSequence.new(c), life = NumberRange.new(0.5, 1), size = FXKit.seq({ 0.5, 0.3, 0 }, 0.4), alpha = FXKit.fade(0, 0.05, 0.6), speed = NumberRange.new(5, 13), accel = V(0, -16, 0), spread = Vector2.new(70, 70) } })
			end
			return out
		end, CF(P(at)), WHITE, 1)
	end })
	cue(K.shoot, { Shake = { 1.6, 0.6 }, Do = function()
		local at = P(TOP)
		FX.Puffs({ At = at, N = 7, R = 3, Out = 26, S0 = 3, S1 = 8, Life = 0.9, Color = WHITE, Alpha = 0.1 })
		FX.Chunks({ At = at, N = 26, R = 3, Dir = heading(0) + UP * 0.6, Spread = 0.8, Speed = 80, Size = { 0.6, 1.5 }, Life = 1.1, Colors = HUES })
	end })
	cue(K.ride + FALL + 0.02, { Keep = true, Do = function() -- out of the rain
		Sets.Look({ Light = { Brightness = 2.35, ExposureCompensation = 0.02, Ambient = rgb(122, 118, 142), OutdoorAmbient = rgb(146, 144, 172), AtmosphereDensity = 0.22, AtmosphereColor = rgb(222, 222, 255), AtmosphereDecay = rgb(150, 150, 210) } }, 0.8)
	end })
	cue(math.max(K.ride + 5.9, 0), { Keep = true, Do = function() -- the gold of the evening
		Sets.Look({ Light = { Brightness = 2.45, ExposureCompensation = 0.04, Ambient = rgb(134, 118, 138), OutdoorAmbient = rgb(168, 148, 168), AtmosphereDensity = 0.24, AtmosphereColor = rgb(255, 226, 196), AtmosphereDecay = rgb(214, 160, 190) } }, 1)
	end })
	cue(K.lip, { Shake = { 0.7, 0.3 }, Do = function()
		me:Flap(1)
		FX.Chunks({ At = me.Feet.Position, N = 22, R = 3, Dir = V(-0.3, 0.7, 0.7), Spread = 0.6, Speed = 70, Size = { 0.6, 1.4 }, Life = 1.1, Colors = HUES })
	end })
	cue(K.open, { Shake = { 0.8, 0.35 }, Do = function()
		me:Flap(1.5)
		w.Flash(rgb(255, 236, 190), 0.22)
		FX.Burst("RainbowOpen", function() return FXKit.layers(R.embers(22, 46), R.twinkles(16)) end, CF(chest()), rgb(255, 236, 190), 1.3)
		for i, c in HUES do
			FX.Chunks({ At = chest(), N = 3, R = 1, Speed = 60, Size = { 0.4, 1 }, Life = 1.2, G = 20, Drag = 1, Colors = { c } })
			FX.Burst("RainbowOpen" .. i, function() return FXKit.layers(R.stars(4, 60)) end, CF(chest()), c, 1.3)
		end
	end })
	-- the stats: three times his toes touch the water
	for i, at in { UDim2.fromScale(0.2, 0.775), UDim2.fromScale(0.5, 0.8), UDim2.fromScale(0.8, 0.775) } do
		local hit = splash(if i == 3 then 1.3 else 1, HUES[({ 1, 4, 7 })[i]])
		cue(K.stats[i], { Sfx = "WaterSplash", Opts = { Volume = 0.7, Pitch = 0.95 + 0.1 * i }, Do = function()
			hit()
			w.deck.enter(i, at, "Bottom", 0.46, ({ -4, 0, 4 })[i])
			w.deck.count(i, 0.55)
		end })
		sound(K.stats[i], "RingChime", { Volume = 0.7, Pitch = 0.94 + 0.08 * i })
	end
	cue(K.hero, { Keep = true, Do = function(film)
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = "white", At = UDim2.fromScale(0.5, 0.1), Size = UDim2.fromScale(0.8, 0.24) })
		if film.T > K.hero + 0.3 then
			w.deck.final()
			for i, c in w.deck.cards do
				c.holder.Position, c.holder.Rotation = UDim2.fromScale(0.2 + 0.3 * (i - 1), if i == 2 then 0.8 else 0.775), ({ -4, 0, 4 })[i]
			end
		else
			FX.Ring({ At = w.P(0, 0.2, 0), R0 = 6, R1 = 60, Sec = 1.1, H = 1.4, Color = rgb(255, 236, 190) })
			FX.Dust({ At = w.P(0, 1, 0), N = 10, R = 5, Out = 12, S0 = 1.5, S1 = 4, Life = 0.7, Color = WHITE, Alpha = 0.3, Rise = -4 })
		end
	end })
	sound(K.hero + 0.1, "BodyThud", { Volume = 0.4 })

	-- the shots
	local RAIN = { Tint = rgb(214, 224, 242), Saturation = -0.74, Contrast = 0.1, Brightness = -0.01, In = 0.1 }
	w.rain = RAIN
	w.wash = { Tint = rgb(226, 232, 246), Saturation = -0.45, Contrast = 0.08, In = 0.2 } -- the ride's: X.Step gives it its colour back
	local GOLDEN = { Tint = rgb(255, 246, 232), Saturation = 0.1, Contrast = 0.08, In = 0.4 }
	local function by(x, y, z) return SEAT * V(x, y, z) end -- a point beside the seat: right, up, behind him
	if K.ride > 0 then
		-- the roof of paper from above, then down behind his back, until the valley lies before them
		shot({ At = 0, Cam = { by(1, 20, 4.5), by(5, 13.5, 10.5), by(5.4, 5.8, 10.8) }, Look = { by(0.6, 3, -1.5), by(-1, 3.6, -8), by(-1.7, 3, -6) }, Mm = { 24, 27 }, Ease = "InOut", Hand = 0.15, Grade = RAIN })
		shot({ At = K.shot2, Cam = { by(3.8, 4.6, -9.4), by(2.4, 4.3, -7.4) }, Look = { by(0.1, 3.3, -1.2), by(0.3, 3.7, -1) }, Mm = { 32, 36 }, Ease = "InOut", Soft = 0.25, Grade = RAIN })
		shot({ At = K.shoot - 0.1, Cam = { TOP + OUT * 13.5 + V(5, 2.6, 0), TOP + OUT * 22 + V(2, -1, 0) }, Look = function() return chest() + UP * 0.4 end, Mm = { 27, 24 }, Hand = 0.3, Grade = w.wash })
	end
	local function eye(keys)
		return function() return (P((lens(keys, w.Film.T - K.ride)))) end, function() return P((select(2, lens(keys, w.Film.T - K.ride)))) end
	end
	if w.Calm then -- he races past a lens that stands still, five times
		for _, a in { 0, 1.13, 2.4, 3.7, 5 } do
			local b = ({ [0] = 1.13, [1.13] = 2.4, [2.4] = 3.7, [3.7] = 5, [5] = LIP })[a]
			if K.ride + b > 0.4 then
				local p, d, side = deckAt(glide(GO, a + (b - a) * 0.62, 2))
				shot({ At = math.max(K.ride + a, 0), Cam = p + side * 26 + d * 14 + UP * 9, Look = chest, Mm = 30, Grade = w.wash })
			end
		end
	else
		local c1, l1 = eye(EYE1)
		local c2, l2 = eye(EYE2)
		if K.ride > 0 then
			shot({ At = K.ride, Cam = c1, Look = l1, Mm = { 24, 21 }, Hand = 0.3, Grade = w.wash })
		end
		shot({ At = math.max(K.ride + FALL, 0), Cam = c2, Look = l2, Mm = { 25, 23 }, Hand = 0.25, Grade = w.wash })
	end
	-- over the pool the lens goes with him; without motion it stands and he hangs before it
	local function with(a, b, from, to)
		return function()
			local u = if w.Calm then 0.5 else span(w.Film.T, a, b)
			return P(w.body.Position * V(1, 0, 1)) + from:Lerp(to, u)
		end
	end
	shot({ At = K.lip, Cam = function()
		return P(w.body.Position) + V(6, -5.4, 16):Lerp(V(-2, -4.4, 18.4), if w.Calm then 0.5 else span(w.Film.T, K.lip, K.skim))
	end, Look = function() return chest() + UP * 1.4 end, Mm = 25, Hand = 0.15, Grade = GOLDEN })
	shot({ At = K.skim, Cam = with(K.skim, K.over, V(3, 1.7, 28), V(-2, 2.2, 20)), Look = with(K.skim, K.over, V(0, 3.8, 0), V(0, 5, 0)), Mm = { 25, 22.5 }, Hand = 0.1, Soft = 0.25, Grade = GOLDEN })
	if not w.Short then
		shot({ At = K.over, Cam = with(K.over, K.hero, V(2.6, 18, -5), V(-2.2, 16, -4.4)), Look = with(K.over, K.hero, V(0, 1, 2.2), V(0, 1, 2.2)), Mm = 20.5, Roll = { -7, 5 }, Hand = 0.1, Grade = GOLDEN })
	end
	shot({ At = K.hero, Cam = { V(7, 2.3, 21), V(8.4, 2.6, 24.4) }, Look = { V(0, 4.2, 0), V(0, 4.6, 0) }, Mm = { 28, 26 }, Ease = "Out", Hand = 0.08, Soft = 0.12, Grade = GOLDEN })

	return {
		Length = K.Length, Settle = K.hero + 0.4, Shots = shots, Cues = cues, Pace = 1,
		Track = { { -99, "rainbowRain", 0.01 }, { K.shot2, "rainbowToes", 0.4 }, { K.beads[1], "rainbowNose", 0.1 }, { K.beads[1] + 0.26, "rainbowPalm", 0.22 }, { K.shoot, "rainbowRowA", 0.12 }, { K.shoot + 0.22, "rainbowRowB", 0.16 }, { K.shoot + 0.44, "rainbowRowA", 0.16 }, { K.shoot + 0.66, "rainbowRowB", 0.16 },
			{ K.ride - 0.08, "rainbowDrop", 0.2 }, { K.ride + 0.72, "rainbowRain", 0.16 }, { K.ride + FALL + 0.03, "rainbowBurst", 0.14 }, { K.ride + 1.75, "rainbowSurf", 0.28 }, { K.ride + 2.45, "rainbowWobble", 0.2 }, { K.ride + 2.95, "rainbowSurf", 0.25 },
			{ K.ride + 3.65, "rainbowTouch", 0.25 }, { K.ride + 4.85, "rainbowSurf", 0.3 }, { K.ride + 5.75, "rainbowTuck", 0.35 }, { K.lip, "rainbowSoar", 0.16 }, { K.skim - 0.2, "rainbowSkim", 0.2 },
			{ K.stats[1] - 0.16, "rainbowToe", 0.14 }, { K.stats[1] + 0.12, "rainbowSkim", 0.25 }, { K.over, "rainbowFloat", 0.01 }, { K.stats[2] - 0.14, "rainbowKick", 0.12 }, { K.stats[2] + 0.12, "rainbowFloat", 0.25 }, { K.stats[3] - 0.14, "rainbowKick", 0.12 }, { K.stats[3] + 0.12, "rainbowFloat", 0.25 },
			{ K.hero, "rainbowTip", 0.01 }, { K.hero + 0.5, "rainbowHero", 0.4 } },
		Slow = { { At = K.open - 0.06, Speed = 0.17, For = if w.Short then 0.55 else 1.1, In = 0.1, Out = 0.08 } },
		Look = { Sky = 2, Turn = 0, Haze = rgb(190, 198, 220), Cloud = rgb(150, 160, 186), Light = if w.Short then { ClockTime = 14.6, Brightness = 2.35, ExposureCompensation = 0.02, FogEnd = 9000, Ambient = rgb(122, 118, 142),
			OutdoorAmbient = rgb(146, 144, 172), AtmosphereDensity = 0.22, AtmosphereColor = rgb(222, 222, 255), AtmosphereDecay = rgb(150, 150, 210) } else { ClockTime = 14.6, Brightness = 1.3, ExposureCompensation = -0.1, FogEnd = 9000, Ambient = rgb(112, 118, 134),
			OutdoorAmbient = rgb(130, 136, 154), AtmosphereDensity = 0.42, AtmosphereColor = rgb(152, 160, 178), AtmosphereDecay = rgb(108, 116, 136) } },
		Start = function()
			me:Wear(tier)
			me:ShowWings(false)
			me:Mode("idle")
			w.lit = {}
			for _, g in S.land do
				g.u = -1
			end
			for _, b in S.blooms do
				b.s, b.m.Parent = 0, nil
			end
			S.sun.Enabled, S.star.Enabled, S.drops.Enabled, S.tips[1].Enabled, S.tips[2].Enabled = false, false, false, false, false
			if K.ride > 0 then
				FX.Air({ tex = TX.rain, Box = V(110, 80, 110), rate = 230, life = NumberRange.new(0.7, 0.9), size = NumberSequence.new(1.5), squash = NumberSequence.new(1.9), alpha = FXKit.fade(0.4, 0.05, 0.8), speed = NumberRange.new(90, 120), light = 0, influence = 0.6, orient = Enum.ParticleOrientation.VelocityParallel,
					dir = Enum.NormalId.Bottom, spread = Vector2.new(3, 3) })
			end
		end,
	}
end

------------------------------------------------------------------------------------------------------------ every frame

local function put(p, color)
	if p.Color ~= color then
		p.Color = color
	end
end

-- where the light, the colours and the clouds are at ride second r
local function colours(w, r)
	local S = w.Set
	local rider0 = glide(GO, r, 2)
	for k, band in S.bands do
		local at = math.clamp(glide(GO, NOTE[k], 2) / LONG * 5, 0, 4.99) // 1 + 1
		for j, b in band do
			local t = r - NOTE[k] - 0.1 * math.abs(j - at)
			put(b.p, if t <= 0 then PEARL elseif t < 0.08 then PEARL:Lerp(WHITE, t / 0.08) else WHITE:Lerp(HUES[k], smooth((t - 0.08) / 0.22)))
		end
	end
	for _, g in S.land do
		local u = smooth(span(r, NOTE[g.n] + g.late, NOTE[g.n] + g.late + 0.4))
		if u ~= g.u then
			g.u = u
			Sets.Paint(g.parts, g.from:Lerp(g.to, u))
		end
	end
	for _, b in S.blooms do
		local t = span(r, NOTE[b.n] + b.late, NOTE[b.n] + b.late + 0.45)
		local s = if t <= 0 or (w.pool and b.leaves) or (w.jump and b.top) then 0 else math.max(0.05, 1 + 1.3 * (t - 1) ^ 3 + 0.3 * (t - 1) ^ 2) -- a little too far, then back
		if s ~= b.s then
			b.s = s
			b.m.Parent = if s > 0 then w.Folder else nil
			if s > 0 then
				b.m:ScaleTo(b.k * s)
				b.m:PivotTo(CF(b.at) * CFrame.Angles(0, rad(b.turn), 0))
			end
		end
	end
	S.pond.Transparency = if w.pool and w.Film.T >= w.K.over and w.Film.T < w.K.hero then 0.22 else 0.52 -- from above one sees less in it
	put(S.pond, LEAD:Lerp(rgb(44, 178, 236), smooth(span(r, NOTE[5], NOTE[5] + 0.6))))
end

function X.Step(w, film, dt)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	local r = T - K.ride
	local space = w.Space
	-- over the pool everything goes that is too far to see, and what would stand behind the wings
	w.pool, w.jump = T >= K.skim, T >= K.lip
	w.Show(S.far, not w.pool)
	w.Show(S.fan, not w.pool)
	w.Show(S.high, not w.jump)
	w.Show(S.banks, not w.pool)
	colours(w, r)

	-- the slide shoots out: stretch after stretch grows from where the last one ends, band after band
	local out = T - K.shoot
	if out < 1.5 or not w.lit.out then
		w.lit.out = out >= 1.5
		for k, band in S.bands do
			for j, b in band do
				local u = smooth(span(out, 0.03 * k + 0.16 * (j - 1), 0.03 * k + 0.16 * (j - 1) + 0.3))
				b.p.Transparency = if u <= 0 then 1 else 0
				if u > 0 then
					local from = space * CF((deckAt(({ 0, 144, 360, 624, 864 })[j])))
					b.p.Size = b.size * u
					b.p.CFrame = b.cf.Rotation + from.Position:Lerp(b.cf.Position, u)
				end
			end
		end
	end

	-- the lid of cloud
	local gap, clean = smooth(span(T, K.tear, K.tear + 2.6)), smooth(span(r, NOTE[1], NOTE[6] + 0.8))
	for i, c in S.lid do
		c.p.CFrame = c.cf + V(c.way * (150 * gap + 330 * clean), 60 * clean, 0)
		put(c.p, rgb(92, 100, 126):Lerp(rgb(255, 236, 246), smooth(span(T, K.tear, K.ride + 3.5))))
	end
	local haze = rgb(150, 158, 182):Lerp(rgb(255, 238, 248), smooth(span(r, 0.6, NOTE[4])))
	for _, p in ipairs(S.banks) do
		put(p, haze)
	end
	for _, p in S.under do
		put(p, haze)
	end
	-- the sunbeam walks up the valley to his toes
	local walk = smooth(span(T, K.tear, K.beam))
	local foot = V(-40, 30, -240):Lerp(SEAT.Position, walk)
	local sees = smooth(span(T, K.tear, K.tear + 0.3)) * (1 - smooth(span(T, K.shoot + 0.2, K.shoot + 0.9)))
	for _, b in S.rays do -- from behind his left shoulder: it never lies over the lens
		b.Enabled = sees > 0.02
		if b.Enabled then
			b.Attachment0.Position, b.Attachment1.Position = foot + V(80, 260, -40), foot
			b.Transparency = NumberSequence.new(1 - 0.22 * sees, 1 - 0.42 * sees)
			b.Color = ColorSequence.new(rgb(255, 240, 200))
		end
	end
	S.lamp.Brightness = 2.2 * smooth(span(T, K.beam - 0.25, K.beam + 0.2)) * (1 - smooth(span(r, 0, 1)))
	S.lamp.Parent.CFrame = space * CF(SEAT * V(-3, 5, -6))

	-- the grade comes back with the colours, a little at the first drop, the rest on the ride
	if w.wash then
		w.rain.Saturation = -0.74 + 0.4 * smooth(span(T, K.beam - 0.1, K.beam + 0.6))
		local u = smooth(span(r, FALL, NOTE[4]))
		w.wash.Saturation, w.wash.Tint = -0.5 + 0.6 * u, rgb(226, 232, 246):Lerp(rgb(255, 252, 246), u)
	end
	if r > FALL and not w.lit.dry then
		w.lit.dry = true
		w.FX.Air(nil) -- the rain stays behind the fall
	elseif T > K.lip and not w.lit.fair then
		w.lit.fair = true
		w.FX.Air({ tex = TX.petal, Box = V(80, 50, 80), rate = 16, life = NumberRange.new(2.4, 4), size = FXKit.seq({ 0.6, 0.8, 0.6 }, 0.3), alpha = FXKit.fade(0.1, 0.15, 0.6), speed = NumberRange.new(2, 7), accel = V(1.5, -2, 0), light = 0.2, color = ColorSequence.new(rgb(255, 214, 236)), spin = NumberRange.new(-90, 90) })
	end

	-- him
	me:ShowWings(T >= K.lip)
	me.Flying = T >= K.lip and T < K.hero
	me.Grounded = not me.Flying
	me.Look = nil
	if r < 0 then
		local up = smooth(span(T, K.shoot, K.shoot + 0.3))
		local hop = SEAT:Lerp(rider(0), smooth(span(T, K.shoot + 0.1, K.ride)))
		me.Feet = space * hop * CF(0, 1.1 * math.sin(math.pi * span(T, K.shoot, K.shoot + 0.45)), 0)
		if T > K.beads[1] and T < K.shoot then
			me.Look = if T < K.beads[1] + 0.3 then nil else me.Hand.Position + UP * (if T < K.beads[3] + 0.15 then 1.5 else 0)
		end
	elseif T < K.lip then
		me.Feet = space * rider(r)
		if r > 1.9 and r < 2.5 then
			me.Look = workspace.CurrentCamera.CFrame.Position
		elseif r > 3.95 and r < 4.95 then
			me.Look = if r < 4.3 then me.Torso.CFrame * V(-5, 0, -3) else workspace.CurrentCamera.CFrame.Position
		end
	elseif T < K.skim then
		local p, d = ARC(glide(HANG, if w.Calm then 0.75 else T - K.lip, 2))
		w.body = CF(p)
		me:FlyAt(space * p, (d * V(1, 0.55, 1)).Unit, 0, 62)
	elseif T < K.over then
		local p, d, roll, lean, look = skim(if w.Calm then 0.5 else span(T, K.skim, K.over))
		w.body = CF(p)
		me:FlyAt(space * p, d, rad(roll), lean)
		me.Look = space * look
	elseif T < K.hero then
		local u = span(T, K.over, K.hero)
		local p, d, roll, lean = float(if w.Calm then 0.5 else u)
		w.body = CF(p)
		me:FlyAt(space * p, d, rad(roll), lean)
		me.Look = if u < 0.18 then nil else me:Tip(u < 0.55)
	else
		w.body = CF(0, 1.2, 0)
		me.Feet = space * CFrame.lookAlong(V(0, 1.2, 0), V(0.3, 0, 0.95))
		me.Look = if T < K.hero + 0.9 then nil elseif T < K.hero + 1.7 then me:Tip(true) else workspace.CurrentCamera.CFrame.Position
	end
	-- the pair he wears: folded until the top of the jump, then open
	local fold = 1 - smooth(span(T, K.open, K.open + 0.1))
	me:Bend({ -14 * fold, 58 * fold, -24 * fold, 44 * fold }, { -14 * fold, 58 * fold, -24 * fold, 44 * fold })
	if T > K.open + 0.6 then
		me:Mode(if T < K.hero then "flare" else "idle")
	end

	-- the great bow springs up behind him when they open
	local b = span(T, K.open, K.open + 0.55)
	if b > 0 then
		local k = 1 - (1 - b) ^ 3 * math.cos(b * 5)
		S.bow.Parent = w.Folder
		S.bowPart.Size = S.bowSize * V(1.32, 1, 1) * math.max(k, 0.05)
		S.bowPart.CFrame = space * CFrame.lookAt(V(-141, -0.2, -389), V(9, -0.2, 24)) * CFrame.Angles(0, math.pi, 0)
	elseif S.bow.Parent then
		S.bow.Parent = nil
	end
	local eyeAt = workspace.CurrentCamera.CFrame.Position
	local shines = T > K.lip and (T < K.skim or T >= K.hero)
	S.sun.Enabled, S.star.Enabled = shines, shines
	if shines then
		local at = CF(eyeAt + (if T < K.skim then V(-0.2, 0.12, -0.97) else SUNNY).Unit * 700)
		S.sun.Parent.CFrame, S.star.Parent.CFrame = at, at
	end
end

function X.Late(w, film)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	local r = T - K.ride
	local back = me.Torso.CFrame

	-- the drops of colour: each falls from beside the roof, the first on his nose, the others into his hand
	for i, p in S.beads do
		local t = K.beads[i] - T
		local on = t > 0 and t < 0.34
		p.Parent = if on then w.Folder else nil
		if on then
			local to = if i == 1 then me.Head.CFrame * V(0, 0.05, -0.72) else me.Hand.Position + UP * 0.45
			p.Position = to + UP * (30 * t * (1 - 0.6 * t)) + V(0, 0, -2.4) * t
		end
	end

	-- the paper pair: a roof over his head, then on his back in the wind, once more a roof before the fall, which takes it
	w.old:Show(r < FALL)
	if r < FALL then
		local roof = 1 - smooth(span(T, K.shoot, K.shoot + 0.22)) + smooth(span(r, 0.7, 0.92))
		local shake = 3 * math.sin(T * 21)
		local cf = (back * w.old.Attach):Lerp(CF(back.Position + UP * 3.2) * back.Rotation * CFrame.Angles(rad(-80), 0, 0), math.clamp(roof, 0, 1))
		local wind = (1 - roof) * smooth(span(T, K.shoot, K.shoot + 0.3))
		w.old:Pose(cf, 16 + 14 * wind + shake, -13 * roof + 34 * wind, 6 + shake * 2, -9 * roof + 22 * wind, w.fit)
		for i, e in S.drips do
			e.Enabled = roof > 0.9 and r < 0 and not w.Calm
			e.Parent.CFrame = cf * CF(if i == 1 then -4.6 else 4.6, 3.6, 0)
		end
	else
		S.drips[1].Enabled, S.drips[2].Enabled = false, false
	end

	-- the new pair grows on his back, a piece a note
	local grows = r >= NOTE[1] and T < K.lip
	w.new:Show(grows)
	if grows then
		local sway = 5 * math.sin(T * 9)
		local shut = 1
		for i = 4, 7 do
			shut -= 0.25 * smooth(span(r, NOTE[i], NOTE[i] + 0.22))
		end
		w.new:Pose(back * w.new.Attach, 6 + sway, 8 + 34 * shut, 4 + sway, 6 + 14 * shut, w.fit)
		for _, e in w.new.all do
			local t = r - NOTE[e.n]
			local hot = t < 0.13
			local clear = if t < 0 then 1 else e.trans
			if e.p.Transparency ~= clear then
				e.p.Transparency = clear
			end
			local mat = if hot then Enum.Material.Neon else e.mat
			if e.p.Material ~= mat then
				e.p.Material, e.p.Color = mat, if hot then WHITE else e.color
			end
		end
	end

	-- water off his feet, off his hand, and colour behind him
	local rides = r > 1.3 and T < K.lip and not w.Calm
	local wet = r > 3.72 and r < 4.85 and not w.Calm
	S.spray[1].Enabled, S.spray[2].Enabled, S.drops.Enabled = rides, wet, rides
	S.wind.Enabled = r > 0.3 and T < K.lip and not w.Calm
	if S.wind.Enabled then -- it comes from ahead and rushes past him and the lens
		S.wind.Parent.CFrame = CFrame.lookAlong(me.Feet.Position + UP * 6 + heading(r) * 34, heading(r))
	end
	if rides then
		local way = heading(r)
		S.spray[1].Parent.CFrame = CFrame.lookAlong(me.Feet.Position, UP * 0.8 - way) * CFrame.Angles(rad(-90), 0, 0)
		S.drops.Parent.CFrame = S.spray[1].Parent.CFrame
		local n = 1
		for i, t in NOTE do
			n = if r >= t then i else n
		end
		if w.lit.n ~= n then
			w.lit.n = n
			S.drops.Color = ColorSequence.new(HUES[n]:Lerp(WHITE, 0.2))
			S.spray[1].Color = ColorSequence.new(HUES[n]:Lerp(WHITE, 0.35))
		end
		if wet then
			local p, d = deckAt(glide(GO, r, 2))
			local left = UP:Cross(d).Unit
			S.spray[2].Parent.CFrame = CFrame.lookAlong(p + left * 12.4 + UP * 5.5, (-left * 1.3 + UP * 0.6 - d).Unit) * CFrame.Angles(rad(-90), 0, 0)
		end
	end
	w.toe = (me.Model:FindFirstChild("RightFoot") or me.Model:FindFirstChild("Right Leg") or me.Root).Position

	-- the seven ribbons that run off the wings
	local on = T > K.open and T < K.hero
	local t = if not w.Calm then T elseif T < K.skim then K.lip + 0.75 elseif T < K.over then (K.skim + K.over) / 2 else (K.over + K.hero) / 2
	for i, b in S.ribbons do
		b.Enabled = on
		if on then
			local now, was, now2, was2 = way(K, T, t), way(K, T, t - 0.36), way(K, T, t - 0.03), way(K, T, t - 0.39)
			local d0, d1 = (now - now2).Unit, (was - was2).Unit
			local k, back = (i - 4) / 3 * (if T < K.over then 1 else -1), if T < K.over then 2.4 else 3.8 -- red at his right hand in the air, and still there when he lies on his back
			local x0, x1 = d0:Cross(UP).Unit, d1:Cross(UP).Unit
			local h = UP * (1.6 * math.abs(k) - 0.4)
			local a, z = now + x0 * 7.2 * k + h - d0 * back, was + x1 * 7.2 * k + h - d1 * back
			b.Attachment0.CFrame, b.Attachment1.CFrame = CFrame.fromMatrix(a, -d0, x0), CFrame.fromMatrix(z, -d1, x1)
			b.CurveSize0, b.CurveSize1 = (a - z).Magnitude * 0.33, (a - z).Magnitude * 0.33
		end
	end

	-- the water's mirror
	local over = T >= K.skim
	w.twin:Step(w.P(0, 0, 0), if over then UP else nil)
	for i, e in S.tips do
		e.Enabled = T > K.hero + 0.5 and not w.Calm
		if e.Enabled then
			e.Parent.CFrame = CF(me:Tip(i == 1) - UP * 1.5)
		end
	end
	-- a face that can move is glad from the fall on
	if me.mask then
		local glad = if r > FALL then 1 elseif T > K.beam then 0.4 else 0
		me.mask.LeftLipCornerPuller, me.mask.RightLipCornerPuller, me.mask.JawDrop = glad, glad, 0.4 * glad
	end
end

function X.Stand(w, char)
	local me, back = w.Me, char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
	if me.held then
		me:Vanish(me.held)
	end
	if back then
		w.old:Pose(back.CFrame * w.old.Attach, 12, 0, 6, 0, w.fit)
	end
	w.new:Show(false)
end
function X.Door(w)
	w.Me:ShowWings(false)
	w.old:Pose(w.Me.Torso.CFrame * w.old.Attach, 12, 0, 6, 0, w.fit)
end

function X.Clean(w)
	w.old.Model:Destroy()
	w.new.Model:Destroy()
	w.twin:Destroy()
	w.deck.hide()
	for _, e in { w.Set.sun, w.Set.star, w.Set.wind, w.Set.drops, w.Set.tips[1], w.Set.tips[2], w.Set.spray[1], w.Set.spray[2], w.Set.drips[1], w.Set.drips[2] } do
		e.Enabled = false
	end
end

return X
