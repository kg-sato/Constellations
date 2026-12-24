--!nocheck
-- Cine/SetsArcade (2026-12-23): "The level", the film of the Cyber Mecha Wings (docs/SET_FILMS.md 6, models: tools/art/wing_sets_arcade.py).
-- He has fallen into an old jumping game: all is seen flat from the side, through a very long lens that only slides along, and he and the
-- level move in eight pictures a second. The parts of his new wings float in hexagons: at each the game stands still, he blinks, and it
-- sits on his back. Before a gap far too wide he looks into the lens, shrugs and leaps. At the top time stops: the lens swings round him
-- out of the flat picture (he keeps his size while the town behind him gets its depth), he sees his own hands, then the wings opening
-- pane by pane, and flies smoothly into what was the backdrop, through the gate, onto a six-sided table that turns him as in a
-- choose-your-hero screen: a wing tip taps a hexagon, a card comes. Last picture, a game's score screen: he does three stiff steps in the
-- middle, with each a card flies up into the bar along the top, the name lies under his feet; then he shakes the game off, a glad boy.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local X = { Slot = "Arcade", Once = true } -- Once: the set goes again after the film
local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad, rgb = Vector3.new, CFrame.new, CFrame.Angles, math.rad, Color3.fromRGB
local smooth, span = Sets.Smooth, Sets.Span
local WHITE = Color3.new(1, 1, 1)
local GREEN, PINK, CYAN, GOLD, LILAC, INK = rgb(92, 255, 158), rgb(255, 112, 214), rgb(96, 226, 255), rgb(255, 206, 92), rgb(214, 198, 255), rgb(44, 36, 100)

local RATE = 8 -- pictures a second in the flat world
local HOLD = 0.5 -- how long the game stands still at a prize
local STIFF = 0.75 -- how long he is a figure of the game again in the last picture
local EYE, FAR = 7.2, 116 -- the flat lens: its height, how far away it stands
local EDGE = 92 -- it slides no further: there the avenue and the gate at its end lie right behind the gap
local TOP = V(EDGE, 9.6, 0) -- his feet at the top of the great leap
local GATE, HOME = V(EDGE, 12.6, -520), V(EDGE, 0, -590) -- the gate; the table's top
local WAIT = { V(12, 0, 13), V(7, 0, 19), V(-20, 0, 9) } -- the foes beside the table: out of the lenses' way first
local CHEER = { V(14, 16, 10), V(21, 22, 16), V(-16.5, -18, 12) } -- then round him (Y: which way they look)
local CARDS = { UDim2.fromScale(0.18, 0.31), UDim2.fromScale(0.18, 0.51), UDim2.fromScale(0.18, 0.71) } -- where the cards are counted
local BAR = 0.19 -- how low the score bar hangs in the last picture: just under the film's black edge
local PRIZE = { V(17.5, 8.2, 0), V(38.5, 12.4, 0), V(67, 6.2, 0), V(EDGE, 12.8, 0) } -- the hexagons
local CHIPS = { { 5, 3.2 }, { 8.6, 3.2 }, { 21.6, 6.2 }, { 33.6, 6 }, { 36, 9.4 }, { 52, 3.2 }, { 57, 3.2 }, { 73, 3.2 }, { 76.6, 3.2 }, { 80.2, 3.2 }, { 87.4, 6 }, { 89.6, 9 } }

do -- this film's own poses, in degrees. The flat world sees him from his right
	local P = BodyPose.POSES
	local function D(x, y, z) return V(rad(x), rad(y or 0), rad(z or 0)) end
	local function mirrored(p)
		local q = {}
		for k, v in p do
			if k == "Root" or k == "RootDrop" or k == "Waist" or k == "Neck" then
				q[k] = if k == "RootDrop" then v else V(v.X, -v.Y, -v.Z)
			else
				q[(if k:sub(1, 1) == "L" then "R" else "L") .. k:sub(2)] = V(v.X, -v.Y, -v.Z)
			end
		end
		return q
	end
	P.arcadeIdle1 = { RootDrop = V(0.04), Waist = D(-6), Neck = D(6), LArm = D(24, 0, -14), RArm = D(8, 0, 14), LElbow = D(64), RElbow = D(64), LLeg = D(16, 0, -6), RLeg = D(-8, 0, 6), LKnee = D(-20), RKnee = D(-12) }
	P.arcadeIdle2 = { RootDrop = V(0.22), Waist = D(-16), Neck = D(12), LArm = D(38, 0, -16), RArm = D(24, 0, 16), LElbow = D(82), RElbow = D(82), LLeg = D(42, 0, -7), RLeg = D(18, 0, 7), LKnee = D(-64), RKnee = D(-50) }
	P.arcadeRun1 = { RootDrop = V(0.08), Waist = D(-16), Neck = D(8), LArm = D(70, 0, -8), RArm = D(-62, 0, 8), LElbow = D(86), RElbow = D(72), RLeg = D(56), LLeg = D(-40), RKnee = D(-14), LKnee = D(-44) }
	P.arcadeRun2 = { Waist = D(-14), Neck = D(6), LArm = D(18, 0, -8), RArm = D(-14, 0, 8), LElbow = D(90), RElbow = D(90), RLeg = D(4), LLeg = D(48), RKnee = D(-10), LKnee = D(-108) }
	P.arcadeRun3, P.arcadeRun4 = mirrored(P.arcadeRun1), mirrored(P.arcadeRun2)
	P.arcadeJump = { Waist = D(-8), Neck = D(16), LArm = D(116, 0, -16), RArm = D(-56, 0, 24), LElbow = D(46), RElbow = D(36), RLeg = D(76), LLeg = D(-30), RKnee = D(-98), LKnee = D(-26) }
	P.arcadeFall = { Waist = D(4), Neck = D(-10), LArm = D(70, 0, -70), RArm = D(40, 0, 80), LElbow = D(26), RElbow = D(26), LLeg = D(40, 0, -10), RLeg = D(-14, 0, 10), LKnee = D(-52), RKnee = D(-44) }
	-- a prize: another small pose each time, turned to the lens
	P.arcadeGet1 = { Waist = D(8), Neck = D(10, 24), LArm = D(112, 0, -46), RArm = D(112, 0, 46), LElbow = D(82), RElbow = D(82), LLeg = D(10, 0, -20), RLeg = D(10, 0, 20), LKnee = D(-34), RKnee = D(-34) }
	P.arcadeGet2 = { Waist = D(4), Neck = D(8, -26), LArm = D(20, 0, -104), RArm = D(20, 0, 104), LElbow = D(8), RElbow = D(8), LLeg = D(72, 0, -14), RLeg = D(-6, 0, 16), LKnee = D(-100), RKnee = D(-8) }
	P.arcadeGet3 = { Waist = D(10), Neck = D(4, 30), LArm = D(-22, 0, -48), RArm = D(-22, 0, 48), LElbow = D(94), RElbow = D(94), LLeg = D(4, 0, -22), RLeg = D(4, 0, 22), LKnee = D(-8), RKnee = D(-8) }
	-- before the press
	P.arcadeBrake = { RootDrop = V(0.16), Waist = D(20), Neck = D(-8), LArm = D(88, 0, -24), RArm = D(66, 0, 28), LElbow = D(12), RElbow = D(12), RLeg = D(58), LLeg = D(28), RKnee = D(-4), LKnee = D(-86) }
	P.arcadeUp1 = { Waist = D(12), Neck = D(44), LArm = D(-12, 0, -18), RArm = D(-20, 0, 18), LElbow = D(20), RElbow = D(20), RLeg = D(-8), LLeg = D(10), LKnee = D(-10), RKnee = D(-4) }
	P.arcadeUp2 = { Waist = D(4), Neck = D(26), LArm = D(-20, 0, -44), RArm = D(-20, 0, 44), LElbow = D(96), RElbow = D(96), RLeg = D(30), LLeg = D(-2), RKnee = D(-34), LKnee = D(-4) } -- the foot taps
	P.arcadeTuck1 = { RootDrop = V(0.24), Waist = D(-46), Neck = D(38), LArm = D(-62, 0, -16), RArm = D(-70, 0, 16), LElbow = D(18), RElbow = D(18), RLeg = D(82), LLeg = D(-14), RKnee = D(-46), LKnee = D(-64) }
	P.arcadeTuck2 = mirrored(P.arcadeTuck1)
	-- at the edge
	P.arcadeTeeter1 = { Waist = D(-20), Neck = D(-8), LArm = D(134, 0, -74), RArm = D(-44, 0, 60), LElbow = D(12), RElbow = D(12), LLeg = D(12), RLeg = D(-4), LKnee = D(-22), RKnee = D(-6) }
	P.arcadeTeeter2 = { Waist = D(10), Neck = D(6), LArm = D(-44, 0, -60), RArm = D(134, 0, 74), LElbow = D(12), RElbow = D(12), LLeg = D(-8), RLeg = D(26), LKnee = D(-8), RKnee = D(-30) }
	P.arcadeDown = { RootDrop = V(0.1), Waist = D(-38), Neck = D(-26), LArm = D(-46, 0, -34), RArm = D(-40, 0, 34), LElbow = D(14), RElbow = D(14), LLeg = D(34), RLeg = D(26), LKnee = D(-34), RKnee = D(-22) }
	P.arcadeGag = { Waist = D(2), Neck = D(2, 0, -6), LArm = D(8, 0, -12), RArm = D(8, 0, 12), LElbow = D(16), RElbow = D(16), LLeg = D(4, 0, -5), RLeg = D(-4, 0, 5), LKnee = D(-6), RKnee = D(-4) }
	P.arcadeShrug = { Waist = D(6), Neck = D(4, 0, 22), LArm = D(22, 62, -44), RArm = D(22, -62, 44), LElbow = D(98), RElbow = D(98), LLeg = D(6, 0, -12), RLeg = D(6, 0, 12), LKnee = D(-14), RKnee = D(-14) }
	P.arcadeLeap = { Root = D(-6), Waist = D(8), Neck = D(20), LArm = D(140, 0, -26), RArm = D(98, 0, 30), LElbow = D(10), RElbow = D(14), RLeg = D(70), LLeg = D(-46), RKnee = D(-58), LKnee = D(-32) }
	-- the world has a third side
	P.arcadeHands1 = { Waist = D(-8), Neck = D(-26), LArm = D(28, 0, -16), RArm = D(36, 0, 16), LElbow = D(54), RElbow = D(42), LLeg = D(18, 0, -9), RLeg = D(-8, 0, 9), LKnee = D(-40), RKnee = D(-24) }
	P.arcadeHands2 = { Waist = D(-4, 6), Neck = D(-20, 8, 8), LArm = D(34, 26, -26), RArm = D(24, -26, 26), LElbow = D(60), RElbow = D(60), LLeg = D(10, 0, -9), RLeg = D(4, 0, 9), LKnee = D(-30), RKnee = D(-32) }
	P.arcadeSide = { Waist = D(4, 12), Neck = D(6, 8), LArm = D(14, 0, -88), RArm = D(-14, 0, 38), LElbow = D(10), RElbow = D(22), LLeg = D(6, 0, -10), RLeg = D(16, 0, 9), LKnee = D(-20), RKnee = D(-42) }
	P.arcadeOpen = { Waist = D(16), Neck = D(20), LArm = D(16, 0, -84), RArm = D(16, 0, 84), LElbow = D(14), RElbow = D(14), LLeg = D(-6, 0, -12), RLeg = D(16, 0, 12), LKnee = D(-18), RKnee = D(-44) }
	P.arcadeFly = { Waist = D(10), Neck = D(52), LArm = D(-26, 0, -30), RArm = D(-26, 0, 30), LElbow = D(8), RElbow = D(8), LLeg = D(-8, 0, -5), RLeg = D(-4, 0, 5), LKnee = D(-8), RKnee = D(-14) }
	P.arcadeLand = { Waist = D(6), Neck = D(6), LArm = D(46, 0, -80), RArm = D(46, 0, 80), LElbow = D(18), RElbow = D(18), LLeg = D(44, 0, -10), RLeg = D(28, 0, 10), LKnee = D(-52), RKnee = D(-40) }
	P.arcadeTouch = { RootDrop = V(0.36), Waist = D(-28), Neck = D(26), LArm = D(18, 0, -58), RArm = D(18, 0, 58), LElbow = D(20), RElbow = D(20), LLeg = D(62, 0, -14), RLeg = D(50, 0, 14), LKnee = D(-100), RKnee = D(-92) }
	-- on the table
	P.arcadeTurned = { Waist = D(6, 10), Neck = D(8, 16), LArm = D(20, 0, -58), RArm = D(20, 0, 58), LElbow = D(24), RElbow = D(24), LLeg = D(6, 0, -10), RLeg = D(-4, 0, 10), LKnee = D(-12), RKnee = D(-6) } -- the table carries him round, he looks back at them
	P.arcadeFeel1 = { Waist = D(6, 14), Neck = D(8, 22, 8), LArm = D(-8, 0, -96), LElbow = D(12), RArm = D(-10, 0, 18), RElbow = D(14), LLeg = D(4, 0, -10), RLeg = D(8, 0, 8), LKnee = D(-6), RKnee = D(-18) } -- his hand along the blade
	P.arcadeFeel2 = { Waist = D(8, 17), Neck = D(8, 22, 10), LArm = D(-8, 0, -114), LElbow = D(30), RArm = D(-10, 0, 18), RElbow = D(14), LLeg = D(4, 0, -10), RLeg = D(8, 0, 8), LKnee = D(-6), RKnee = D(-18) }
	P.arcadeOverR = { Waist = D(4, -14), Neck = D(6, -14, -6), RArm = D(24, 0, 82), LArm = D(-10, 0, -20), RElbow = D(18), LElbow = D(16), RLeg = D(10, 0, 14), LLeg = D(-4, 0, -8), RKnee = D(-18), LKnee = D(-4) }
	P.arcadeCoil = { RootDrop = V(0.34), Waist = D(-22), Neck = D(44), LArm = D(-48, 0, -30), RArm = D(-48, 0, 30), LElbow = D(24), RElbow = D(24), LLeg = D(60, 0, -12), RLeg = D(60, 0, 12), LKnee = D(-96), RKnee = D(-96) }
	P.arcadeGrab = { Waist = D(12), Neck = D(30), LArm = D(174, 0, -14), RArm = D(174, 0, 14), LElbow = D(8), RElbow = D(8), LLeg = D(-10, 0, -8), RLeg = D(34, 0, 8), LKnee = D(-58), RKnee = D(-76) }
	P.arcadeHold = { RootDrop = V(0.14), Waist = D(-6), Neck = D(-6, 0, 10), LArm = D(14, -42, -8), RArm = D(14, 42, 8), LElbow = D(96), RElbow = D(96), LLeg = D(22, 0, -10), RLeg = D(10, 0, 10), LKnee = D(-40), RKnee = D(-28) } -- pressed to his chest, below his face
	-- the last picture: three stiff ones, then he is himself
	P.arcadeWin1 = { LArm = D(90), RArm = D(-48), LElbow = D(2), RElbow = D(92), RLeg = D(84), LLeg = D(0), RKnee = D(-92), LKnee = D(0) }
	P.arcadeWin2 = mirrored(P.arcadeWin1)
	P.arcadeWin3 = { Neck = D(6), LArm = D(96, 0, -62), RArm = D(96, 0, 62), LElbow = D(88), RElbow = D(88), LLeg = D(0, 0, -26), RLeg = D(0, 0, 26) }
	P.arcadeSelf = { Waist = D(-6, 8), Neck = D(-22, 10), LArm = D(40, 0, -20), RArm = D(46, 0, 22), LElbow = D(58), RElbow = D(50), LLeg = D(8, 0, -8), RLeg = D(-2, 0, 8), LKnee = D(-14), RKnee = D(-6) }
	P.arcadeReach = { RootDrop = V(0.06), Waist = D(-4, 20, -8), Neck = D(20, -14, -8), RArm = D(108, 0, 50), LArm = D(-24, 0, -40), RElbow = D(8), LElbow = D(30), LLeg = D(-8, 0, -14), RLeg = D(20, 0, 14), LKnee = D(-6), RKnee = D(-30) } -- the fist goes far out
	P.arcadeYes = { RootDrop = V(0.2), Waist = D(-6, -16, 14), Neck = D(26, 10, 12), RArm = D(6, 0, 62), LArm = D(-20, 0, -52), RElbow = D(136), LElbow = D(96), LLeg = D(72, 0, -22), RLeg = D(4, 0, 14), LKnee = D(-96), RKnee = D(-34) } -- and is pulled in, a knee with it
	P.arcadeGlad = { Waist = D(10, 0, -6), Neck = D(16, 0, -14), LArm = D(24, 0, -74), RArm = D(24, 0, 74), LElbow = D(34), RElbow = D(34), LLeg = D(2, 0, -18), RLeg = D(16, 0, 14), LKnee = D(-4), RKnee = D(-36) } -- arms wide: look at them!
end

-- key times in scene seconds, the flat world's on whole pictures. A beat the short cut leaves out lies before 0
local WHOLE = { run = 1.125, get = { 2, 3.75, 6.625, 9.625 }, edge = 7.875, gag = 8.25, back = 8.875, leap = 9.25, swing = 9.875, wake = 10.5, open = 11, wide = 11.85, hit = 12.1, off = 12.4,
	town = 12.75, gate = 13.9, land = 14.95, table = 15.15, turn = { 15.22, 15.38, 15.54, 15.7, 15.86, 16.66, 17.66 }, stats = { 16.12, 17.22, 18.12 }, cut = { 16.65, 17.65 }, hero = 18.625, Length = 21.05 }
local SHORT = { run = -9, get = { -9, -9, -9, 1.375 }, edge = -9, gag = -9, back = -9, leap = 1, swing = 1.5, wake = 1.95, open = 2.15, wide = 2.8, hit = 3, off = 3.23,
	town = -9, gate = -9, land = 3.45, table = 3.45, turn = { 3.49, 3.59, 3.69 }, stats = { 3.89, 4.39, 4.93 }, cut = { -9, 4.61 }, hero = 5.375, Length = 7.35 }

-- his way through the level: from, till, x, x, y, y, how high the jump bends
local WAY = {
	{ 0, 1.125, 0, 0, 0, 0, 0 }, { 1.125, 1.75, 0, 10.5, 0, 0, 0 }, { 1.75, 2, 10.5, 17.5, 0, 5.2, 2.5 }, -- over the first foe into the first hexagon
	{ 2.5, 2.875, 17.5, 24, 5.2, 1, 0.8 }, { 2.875, 3, 24, 25.5, 1, 1, 0 }, { 3, 3.25, 25.5, 31.5, 1, 2.2, 1.6 }, -- a moving step
	{ 3.25, 3.375, 31.5, 31.5, 2.2, 0.9, 0 }, { 3.375, 3.75, 31.5, 38.5, 0.9, 9.4, 1.5 }, -- the spring
	{ 4.25, 4.625, 38.5, 43, 9.4, 0, 1 }, { 4.625, 4.75, 43, 45, 0, 0, 0 }, -- brakes before the press
	{ 5.875, 6.375, 45, 60, 0, 0, 0 }, { 6.375, 6.625, 60, 67, 0, 3.2, 0.8 }, { 7.125, 7.25, 67, 70, 3.2, 0, 0 }, { 7.25, 7.875, 70, 84.2, 0, 0, 0 }, -- through, and on to the edge
	{ 8.875, 9, 84.2, 81.8, 0, 0, 0 }, { 9, 9.25, 81.8, 85.6, 0, 0, 0 }, { 9.25, 9.625, 85.6, TOP.X, 0, TOP.Y, 1.5 },
}
local WAY_SHORT = { { 0, 0.75, 62, 81.8, 0, 0, 0 }, { 0.75, 1, 81.8, 85.6, 0, 0, 0 }, { 1, 1.375, 85.6, TOP.X, 0, TOP.Y, 1.5 } }
local RAM = { { 0, 11 }, { 4.75, 5.5 }, { 4.875, 0 }, { 5.25, 2.5 }, { 5.375, 5 }, { 5.5, 7.5 }, { 5.625, 11 }, { 6.375, 5.5 }, { 6.5, 0 } } -- the underside of the press
local PAD = { { 0, 2.2 }, { 3.375, 0.9 }, { 3.5, 3.7 }, { 3.625, 2.9 }, { 3.75, 2.4 }, { 3.875, 2.2 } } -- the top of the spring

local function walk(way, T)
	local s = way[1]
	for _, q in way do
		if T >= q[1] then
			s = q
		end
	end
	local u = span(T, s[1], s[2])
	return s[3] + (s[4] - s[3]) * u, s[5] + (s[6] - s[5]) * u + 4 * s[7] * u * (1 - u), if u >= 1 then s[6] <= 1 else s[7] == 0 and s[5] <= 1
end
local function at(list, t)
	local v = list[1][2]
	for _, q in list do
		if t >= q[1] - 0.01 then
			v = q[2]
		end
	end
	return v
end
local function picture(T) -- the time of the flat world's last picture
	return math.floor(T * RATE + 0.001) / RATE
end
local function back(u) -- eased, a little too far and home again
	u = math.clamp(u, 0, 1) - 1
	return 1 + 2.6 * u * u * u + 1.6 * u * u
end

-- the town: kind, x, z, foot, turn, tone. A tone: walls and ledges as a painted backdrop, the same once the town is lit, its two lights
local TONE = {
	near = { rgb(200, 188, 246), rgb(226, 216, 255), rgb(110, 86, 212), rgb(166, 146, 250), GREEN, PINK },
	mid = { rgb(216, 206, 252), rgb(236, 228, 255), rgb(130, 102, 226), rgb(184, 162, 252), CYAN, PINK },
	far = { rgb(240, 220, 250), rgb(250, 236, 255), rgb(160, 118, 232), rgb(208, 178, 255), rgb(255, 160, 226), GOLD },
	blue = { rgb(190, 206, 250), rgb(218, 228, 255), rgb(80, 100, 216), rgb(144, 168, 252), CYAN, GOLD },
	rose = { rgb(240, 204, 242), rgb(252, 228, 252), rgb(158, 80, 198), rgb(222, 162, 246), GOLD, GREEN },
	roof = { rgb(158, 144, 228), rgb(186, 172, 246), rgb(62, 48, 142), rgb(98, 80, 192), PINK, GREEN },
}
local TOWN = {
	-- the first row behind the level, its gap the mouth of the avenue
	{ "TowerC", -66, -66, -48, 0, "blue" }, { "TowerA", -34, -64, -48, 0, "near" }, { "TowerB", 2, -64, -48, 0, "rose" }, { "TowerA", 36, -66, -48, 0, "blue" }, { "TowerC", 59.4, -62, -48, 0, "near" },
	{ "TowerC", 125, -62, -48, 0, "rose" }, { "TowerB", 153, -66, -48, 0, "near" },
	{ "TowerB", -104, -62, -48, 0, "near" }, { "TowerA", -148, -66, -48, 0, "rose" }, { "TowerC", -196, -60, -48, 0, "blue" }, { "TowerA", -254, -66, -48, 0, "near" },
	-- the second
	{ "TowerA", -52, -150, -48, 90, "mid" }, { "TowerC", -20, -146, -48, 0, "far" }, { "TowerB", 9, -152, -40, 0, "mid" }, { "TowerC", 34, -146, -52, 0, "mid" }, { "TowerA", 55, -152, -44, 0, "far" },
	{ "TowerA", 129, -152, -44, 0, "mid" }, { "TowerC", 158, -146, -48, 0, "far" }, { "TowerB", 190, -150, -40, 0, "mid" }, { "TowerC", -120, -150, -40, 0, "mid" }, { "TowerA", -180, -150, -40, 0, "far" },
	-- the avenue
	{ "TowerB", 51, -236, -46, 0, "rose" }, { "TowerA", 130, -236, -46, 90, "blue" }, { "TowerA", 54, -400, -46, 0, "blue" }, { "TowerB", 133, -400, -46, 0, "near" }, { "TowerC", 59, -452, -46, 0, "rose" },
	{ "TowerA", 130, -454, -46, 0, "near" },
	-- round the table
	{ "TowerA", 40, -500, -40, 90, "near" }, { "TowerC", 10, -470, -40, 0, "mid" }, { "TowerB", 146, -500, -40, 0, "blue" }, { "TowerC", 180, -470, -40, 0, "mid" },
	{ "TowerB", 14, -566, -34, 0, "blue" }, { "TowerC", -14, -616, -40, 0, "rose" }, { "TowerA", -44, -560, -36, 0, "mid" }, { "TowerA", -52, -650, -36, 0, "near" }, { "TowerC", -100, -596, -40, 0, "mid" },
	{ "TowerA", 170, -560, -40, 0, "near" }, { "TowerC", 192, -612, -40, 0, "rose" }, { "TowerB", 224, -548, -34, 0, "mid" },
	{ "TowerA", 50, -684, -40, 0, "rose" }, { "TowerC", 98, -704, -40, 0, "near" }, { "TowerB", 16, -734, -34, 0, "mid" },
	-- the other side of the street: behind the flat lens, seen when it has swung round
	{ "TowerA", -26, 110, -48, 0, "near" }, { "TowerC", -72, 84, -48, 0, "rose" }, { "TowerB", -114, 112, -44, 0, "blue" }, { "TowerA", -156, 80, -48, 90, "mid" }, { "TowerC", -218, 100, -48, 0, "near" }, { "TowerA", -292, 84, -48, 0, "mid" },
	-- roofs under the lens
	{ "TowerB", -14, 45, -65, 0, "roof" }, { "TowerA", 24, 48, -83, 0, "roof" }, { "TowerB", 58, 44, -65.4, 30, "roof" },
	-- the last row all round
	{ "Skyline", -155, -330, -50, 0, "far" }, { "Skyline", -5, -330, -50, 0, "far" }, { "Skyline", 189, -330, -50, 180, "far" }, { "Skyline", -430, 60, -46, 90, "far" }, { "Skyline", -430, -90, -46, 90, "far" },
	{ "Skyline", -430, -240, -46, 90, "far" }, { "Skyline", -200, -590, -44, 90, "far" }, { "Skyline", 290, -500, -44, 90, "far" }, { "Skyline", 60, -810, -44, 0, "far" },
}
-- hover cars: the lanes they are on while the level is flat, in the avenue, round the table: from, to, studs a second
local LANES = {
	{ { V(-150, 21, -106), V(250, 21, -106), 34 }, { V(250, -4, -100), V(-150, -4, -100), 26 } },
	{ { V(110, 25, 40), V(110, 25, -500), 60 }, { V(74, -3, -500), V(74, -3, 40), 60 } },
	{ { V(178, 17, -538), V(6, 17, -538), 58 }, { V(6, 5, -546), V(178, 5, -546), 74 }, { V(178, -6, -541), V(6, -6, -541), 46 } },
}

-- which of the four prizes a piece of the wings belongs to: the arms, the lower pair, the great blades, the glass
local function prizeOf(name)
	return if name:find("Glass") then 4 elseif name:find("Bottom") then 2 elseif name:find("TopOuter") then 3 else 1
end
local function pane(name) -- the order the glass comes in
	return if name:find("TopInner") then 1 elseif name:find("Bottom") then 2 else 3
end

------------------------------------------------------------------------------------------------ the set

local function mover(m) -- a model the film moves: its parts and where they sit on its pivot
	local out, pivot = {}, m:GetPivot()
	for _, p in Sets.Parts(m) do
		table.insert(out, { p, pivot:ToObjectSpace(p.CFrame) })
	end
	return out
end

function X.Build(w)
	local S = { parts = {}, cfs = {}, town = {} }
	w.Sea(-42, 3, rgb(190, 160, 252), 1, V(20, 0, -300), 2)
	S.front = {} -- the level and its street: gone from the gate on, when they lie far behind him
	for _, c in { { "Puff1", 92, -34, -190, 0.9 }, { "Puff2", 128, -34, -350, 0.9 }, { "Puff2", 62, -36, -290, 1 }, { "Bank", -240, -32, 0, 1.2 } } do
		local p = w.Cloud(c[1], CF(c[2], c[3], c[4]), c[5], rgb(222, 194, 255))
		if c[4] > -100 then
			table.insert(S.front, p)
		end
	end
	for _, h in TOWN do
		local tone = TONE[h[6]]
		local m = w.Prop("Arcade" .. h[1], CF(h[2], h[4], h[3]) * ANG(0, rad(h[5]), 0))
		local house = { far = (V(h[2], 0, h[3]) - V(EDGE, 0, 0)).Magnitude }
		for i, key in { "TintWall", "TintLedge", "GlowWinA", "GlowWinB" } do
			local list = Sets.Parts(m, key)
			Sets.Paint(list, if i < 3 then tone[i] elseif i == 3 then tone[1]:Lerp(rgb(92, 70, 196), 0.8) else tone[1]:Lerp(rgb(186, 104, 222), 0.8))
			house[i] = { list, tone[i + 2] }
		end
		table.insert(S.town, house)
		if h[3] > -200 then
			table.insert(S.front, m)
		end
	end
	-- the level
	local function piece(name, cf) -- of the level; it goes with its street
		local m = w.Prop(name, cf)
		table.insert(S.front, m)
		return m
	end
	for _, x in { -12, 0, 12, 44, 56, 68, 80 } do
		Sets.Paint(Sets.Parts(piece("ArcadeGround", CF(x, 0, 0)), "Glow"), GREEN)
	end
	for _, b in { { -9.5, 0 }, { -9.5, 4.2 }, { -14, 0 }, { 71.5, 0 }, { 75.7, 0 }, { 73.6, 4.2 } } do
		Sets.Paint(Sets.Parts(piece("ArcadeBlock", CF(b[1], b[2], -8.4)), "Glow"), PINK)
	end
	for _, x in { 7, 62 } do
		Sets.Paint(Sets.Parts(piece("ArcadeSign", CF(x, 0, -4.6)), "Glow"), GOLD)
	end
	S.steps = {}
	for i = 1, 2 do
		local m = piece("ArcadeStep", CF(0, 0, 0))
		Sets.Paint(Sets.Parts(m, "GlowLine"), GREEN)
		Sets.Paint(Sets.Parts(m, "GlowJet"), CYAN)
		S.steps[i] = mover(m)
	end
	S.chips = {}
	for i, c in CHIPS do
		local m = w.Prop("ArcadeChip", CF(c[1], c[2], 0))
		S.chips[i] = { m, show = { m }, body = mover(m), x = c[1], y = c[2] }
	end
	S.hexes = {}
	for i, p in PRIZE do
		local m = w.Prop("ArcadeHex", CF(p))
		S.hexes[i] = { show = { m }, body = mover(m), ring = Sets.Parts(m, "GlowRing") }
		for _, q in Sets.Parts(m, "TintPane") do
			q.Color, q.Transparency = INK, 0.1
		end
	end
	S.blips = {}
	for i = 1, 3 do
		local m = w.Prop("ArcadeBlip", CF(HOME + WAIT[i] - V(0, 1.6, 0)))
		Sets.Paint(Sets.Parts(m, "GlowTip"), if i == 2 then GREEN else GOLD)
		S.blips[i] = mover(m)
	end
	local spring = piece("ArcadeSpring", CF(31.5, -0.8, 0))
	Sets.Paint(Sets.Parts(spring, "GlowFoot"), GREEN)
	S.coil = { Sets.Parts(spring, "DiscA")[1], Sets.Parts(spring, "DiscB")[1], Sets.Parts(spring, "DiscC")[1], Sets.Parts(spring, "Pad")[1] }
	S.coilRest = {}
	for i, p in S.coil do
		S.coilRest[i] = p.CFrame - V(0, -0.8, 0)
	end
	local press = w.Prop("ArcadePress", CF(52, 0, 0))
	S.press = { press } -- seen along the level its shaft would stand behind his head, so it goes when the lens swings
	S.lamps = Sets.Parts(press, "GlowLamp")
	S.ram = {}
	for _, p in Sets.Parts(press) do
		if p.Name:find("_Ram") or p.Name:find("_GlowLamp") then
			table.insert(S.ram, { p, w.Space:ToObjectSpace(p.CFrame) })
		end
	end
	-- the pieces of light that hang in the air when time stands still, and fly onto the wings
	S.sparks = {}
	local rng = Random.new(9)
	for i = 1, 18 do
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Material, p.Color, p.Size = Enum.Material.Neon, if i % 3 == 0 then CYAN else GREEN, V(0.75, 0.95, 0.24) * rng:NextNumber(0.7, 1.25)
		p.Parent = w.Folder
		local d = rng:NextUnitVector()
		S.sparks[i] = { p, V(d.X, d.Y, d.Z * 1.2), rng:NextNumber(5, 10), ANG(rng:NextNumber(0, 6), rng:NextNumber(0, 6), rng:NextNumber(0, 6)), rng:NextUnitVector() }
	end
	S.sparkList = {}
	for i, s in S.sparks do
		S.sparkList[i] = s[1]
	end
	-- the gate and the table
	local gate = w.Prop("ArcadeHex", CF(GATE), 7.3)
	S.gate = Sets.Parts(gate, "GlowRing")
	Sets.Paint(S.gate, rgb(255, 214, 246))
	for _, p in Sets.Parts(gate, "TintPane") do
		p.Color, p.Transparency = rgb(255, 196, 240), 0.6
	end
	local plaza = w.Prop("ArcadePlaza", CF(HOME))
	Sets.Paint(Sets.Parts(plaza, "GlowJoint"), GREEN)
	Sets.Paint(Sets.Parts(plaza, "GlowPost"), PINK)
	local table_ = w.Prop("ArcadeTable", CF(HOME))
	S.table = mover(table_)
	S.rimA, S.rimB, S.inlay = Sets.Parts(table_, "GlowRimA"), Sets.Parts(table_, "GlowRimB"), Sets.Parts(table_, "GlowInlay")
	S.caps = {}
	for i, name in { [1] = "Fast", [3] = "Power" } do
		local m, icon = w.Prop("ArcadeHex", CF(HOME), 0.5), w.Prop("ArcadeIcon", CF(HOME), 0.72)
		Sets.Paint(Sets.Parts(m, "GlowRing"), if i == 1 then CYAN else GREEN)
		for _, p in Sets.Parts(m, "TintPane") do
			p.Color, p.Transparency = INK, 0.1
		end
		for _, p in Sets.Parts(icon) do
			if not p.Name:find("_" .. name) then
				p:Destroy()
			end
		end
		S.caps[i] = { show = { m, icon }, body = mover(m), icon = mover(icon) }
	end
	S.cars = {}
	for i = 1, 15 do
		local m = w.Prop("ArcadeCar", CF(0, -60, -100))
		Sets.Paint(Sets.Parts(m, "TintBody"), ({ rgb(255, 150, 176), rgb(150, 236, 220), rgb(255, 222, 140), rgb(176, 164, 255) })[i % 4 + 1])
		Sets.Paint(Sets.Parts(m, "GlowFront"), if i % 2 == 0 then rgb(190, 246, 255) else rgb(255, 244, 196))
		Sets.Paint(Sets.Parts(m, "GlowBack"), rgb(255, 84, 132))
		S.cars[i] = mover(m)
	end
	return S
end

local function put(S, body, cf)
	for _, e in body do
		table.insert(S.parts, e[1])
		table.insert(S.cfs, cf * e[2])
	end
end

------------------------------------------------------------------------------------------------ the film

local FLAT = { ClockTime = 10.3, Brightness = 2, ExposureCompensation = 0, FogEnd = 9000, Ambient = rgb(168, 162, 204), OutdoorAmbient = rgb(184, 178, 220), AtmosphereDensity = 0.27, AtmosphereColor = rgb(214, 190, 255), AtmosphereDecay = rgb(170, 130, 230) }
local DEEP = { ClockTime = 10.3, Brightness = 2.7, ExposureCompensation = 0, FogEnd = 9000, Ambient = rgb(104, 92, 172), OutdoorAmbient = rgb(122, 110, 198), AtmosphereDensity = 0.25, AtmosphereColor = rgb(200, 164, 255), AtmosphereDecay = rgb(124, 84, 214) }

function X.Film(w)
	local tier = w.Data.Tier or 9
	local def, old = WingsConfig.List[tier], WingsConfig.List[tier - 1]
	local K, me, FX, S, P = if w.Short then SHORT else WHOLE, w.Me, w.FX, w.Set, w.P
	w.K, w.way, w.lat = K, if w.Short then WAY_SHORT else WAY, Lighting.GeographicLatitude
	w.far = if K.gate > 0 then K.gate else K.table -- from here on the film is at the table
	w.old = Sets.Wings(old.Tier, w.Folder)
	w.new = Sets.Wings(tier, w.Folder) -- on his back in the level, piece by piece; after the leap he has his own
	w.gifts = { Sets.Wings(tier, w.Folder), Sets.Wings(tier, w.Folder) } -- what floats in the hexagons: the first and third, the second and fourth
	w.piece, w.fold = {}, { 0, 74, 0, 8 }
	for i = 1, 4 do -- how big a piece may be in its hexagon, and where its middle is
		local lo, hi = V(99, 99, 99), V(-99, -99, -99)
		for _, e in w.new.all do
			if prizeOf(e.p.Name) == i then
				local r, u, l, z = e.rel.RightVector, e.rel.UpVector, e.rel.LookVector, e.size
				local h = V(math.abs(r.X) * z.X + math.abs(u.X) * z.Y + math.abs(l.X) * z.Z, math.abs(r.Y) * z.X + math.abs(u.Y) * z.Y + math.abs(l.Y) * z.Z, 0) / 2
				lo, hi = lo:Min(e.rel.Position - h), hi:Max(e.rel.Position + h)
			end
		end
		w.piece[i] = { math.min(4.7 / math.max(hi.X - lo.X, 0.1), 4.4 / math.max(hi.Y - lo.Y, 0.1)), (lo + hi) / 2 }
	end
	w.glass = {}
	for _, e in w.new.all do
		if prizeOf(e.p.Name) == 4 then
			table.insert(w.glass, e.p)
		end
	end
	w.white = {}
	for i, m in { me.Model, w.new.Model } do
		local h = Instance.new("Highlight")
		h.Enabled, h.FillColor, h.FillTransparency, h.OutlineTransparency, h.DepthMode, h.Adornee, h.Parent = false, rgb(240, 234, 255), 0.12, 1, Enum.HighlightDepthMode.Occluded, m, w.Folder
		w.white[i] = h
	end
	w.deck = w.St.cine.WingStats(w.St, tier)
	local view = workspace.CurrentCamera.ViewportSize
	w.gap = math.min(0.3, 0.533 * view.Y / view.X) -- from card to card in the score bar: on a phone's long picture they stand as near
	local step = me.Step
	me.Step = function(self, dt, T) -- in the flat world he is drawn anew eight times a second
		if w.flat then
			w.due = (w.due or 0) + dt
			local t = picture(T)
			if t ~= w.drawn then
				w.drawn, dt, w.due = t, w.due, 0
			else
				dt = 0
			end
			T = t
		end
		return step(self, dt, T)
	end

	-- the flight: out of the gap, down the avenue, through the gate, onto the table
	local curve = Sets.Curve({ TOP + V(0, me.StandY, 0), V(EDGE + 3, 17, -44), V(EDGE - 5, 13, -150), V(EDGE + 9, 8, -270), V(EDGE - 6, 11, -400), GATE, V(EDGE, 8.6, -560), HOME + V(0, me.StandY, 0) })
	function w.fly(T, now)
		if w.Calm and (now or T) >= K.town and (now or T) < K.gate then -- a still view: he goes on before it slowly and does not dwindle to a dot
			T = K.town + (T - K.town) * 0.2
		end
		local t = math.clamp(T - K.off, 0, 2.55)
		return curve(if t < 1.9 then 0.86 * (t / 1.9) ^ 1.5 else 0.86 + 0.14 * (1 - (1 - (t - 1.9) / 0.65) ^ 3.15))
	end
	-- how far the table has turned: it goes in sixths, once all the way round him
	w.angle = if w.Short then { 120, 180, 240, 300, 360 } else { 0, 60, 120, 180, 240, 300, 360, 300, 360 }
	w.clicks = table.clone(K.turn)
	table.insert(w.clicks, K.hero)
	function w.yaw(T)
		local a = w.angle[1]
		for i, t in w.clicks do
			local u = span(T, t, t + 0.13)
			a += (w.angle[i + 1] - w.angle[i]) * (1 - (1 - u) ^ 3)
		end
		return a
	end
	-- the hexagon a wing tip taps, and the one he jumps for: where, which way it looks, since when, where it comes from
	local out = ANG(0, rad(300), 0) * V(1, 0, 0)
	w.caps = { [1] = { HOME + out * 8.8 + V(0, 6.8, 0), 96, (if w.Short then 3.69 else 15.86) + 0.02, out * 14 }, [3] = { HOME + V(0, 10.2, 0) + ANG(0, rad(300), 0) * V(0, 0, -1.2), 120, K.cut[2] - 0.05, V(0, 9, 0) } }
	-- where he takes each chip
	for _, c in S.chips do
		c.at = -1
		for t = 0, K.get[4], 1 / RATE do
			if walk(w.way, t) >= c.x - 1.4 then
				c.at = if t > 0 then t else -1
				break
			end
		end
	end

	-- the lens
	local film = function() return w.Film.T end
	local function slide(T)
		if w.Short then
			return EDGE - 5 * (1 - smooth(T / 1.35))
		elseif T >= K.gag then
			return EDGE
		end
		local sum = 0
		for i = -2, 2 do
			sum += walk(w.way, T + 0.225 * i)
		end
		return math.min(sum / 5 + 7.5, EDGE)
	end
	local heart = TOP + V(0, 3.3, 0)
	local function cam() -- flat from the side; then round him, closer with the same share its angle opens
		local T = film()
		if T < K.swing then
			return P(slide(T), EYE, FAR)
		end
		local e, on = smooth(span(T, K.swing, K.wide)), math.max(0, T - K.wide)
		local far, a = (110 - 84 * e) / 110 * FAR * (1 - 0.3 * e) - 2.2 * on, rad(88) * e + rad(9) * on
		return P(heart.X + far * math.sin(a), EYE + (heart.Y - 1.8 - EYE) * e + 4 * math.sin(math.pi * e), heart.Z + far * math.cos(a))
	end
	local function look()
		local T = film()
		if T < K.swing then
			return P(slide(T), EYE, 0)
		end
		local p = P(EDGE, EYE, 0):Lerp(w.Space * (heart + V(0, 0.8, 0)), smooth(span(T, K.swing, K.wide) * 1.7))
		return p:Lerp(me.Torso.Position, smooth(span(T, K.off, K.off + 0.22)))
	end
	-- round the table: a bearing in degrees off -Z toward +X, how far, how high; side = how far right of the middle he stands
	local function eye(bearing, far, high)
		return HOME + V(math.sin(rad(bearing)) * far, high, -math.cos(rad(bearing)) * far)
	end
	local function aim(bearing, side, high)
		return HOME + V(math.cos(rad(bearing)) * side, high, math.sin(rad(bearing)) * side)
	end

	local shots, cues = {}, {}
	local function shot(o) table.insert(shots, o) end
	local function cue(t, o) if t >= 0 then o.At = t table.insert(cues, o) end end
	local function sound(t, key, opts) cue(t, { Sfx = key, Opts = opts }) end
	local PAINTED, REAL = { Saturation = 0.06, Contrast = 0.02, In = 0.01 }, { Saturation = 0.12, Contrast = 0.1, In = 0.6 }

	local flatCam, flatLook = cam, look
	if w.Calm then -- still pictures: the level goes on from one to the next as if a page were turned
		flatCam, flatLook = V(EDGE, EYE, FAR), V(EDGE, EYE, 0)
		for _, s in if w.Short then { { 0, EDGE } } else { { 0, 11 }, { 2.5, 33 }, { 4.25, 54 }, { 7.125, 80 } } do
			shot({ At = s[1], Cam = V(s[2], EYE, FAR), Look = V(s[2], EYE, 0), Mm = 110, Grade = PAINTED })
		end
	else
		for _, t in if w.Short then { 0 } else { 0, 2.5, 4.25, 6.25 } do -- one long shot; the entries only give the test sheets more pictures
			shot({ At = t, Cam = cam, Look = look, Mm = 110, Grade = PAINTED })
		end
	end
	if K.gag > 0 then
		shot({ At = K.gag, Cam = V(81.2, 5.4, FAR), Look = V(81.2, 5.4, 0), Mm = { 182, 200 }, Ease = "Linear" })
		shot({ At = K.back, Cam = flatCam, Look = flatLook, Mm = 110 })
	end
	if w.Calm then
		shot({ At = K.wake, Cam = heart + V(21, -1.6, 3), Look = heart + V(0, 0.8, 0), Mm = 26, Grade = REAL })
	else
		shot({ At = K.swing, Cam = cam, Look = look, Mm = { 110, 26 }, Ease = "InOut", Grade = { Saturation = 0.12, Contrast = 0.1, In = 1.8 } })
		shot({ At = K.wide, Cam = cam, Look = look, Mm = 26 })
	end
	if K.town > 0 then
		shot({ At = K.town, Cam = function() -- behind him, low over his heels
			local p, d = w.fly(film() - 0.06)
			local side = d:Cross(Vector3.yAxis).Unit
			return w.Space * (p - d * (9 + 5 * span(film(), K.town, K.gate)) + V(0, 2.8, 0) + side * (3 - 6 * smooth(span(film(), K.town, K.gate))))
		end, Look = function()
			local p, d = w.fly(film() + 0.05)
			return w.Space * (p + d * 26 + V(0, 1.4, 0))
		end, Mm = { 20, 23 } })
		shot({ At = K.gate, Cam = { V(EDGE + 21, 5.4, -560), V(EDGE + 17, 4.2, -574) }, Look = function() return me.Torso.Position:Lerp(P(EDGE, 5, -590), 0.22) end, Mm = { 26, 28 } })
	end
	shot({ At = K.table, Cam = { eye(94, 18.5, 5.6), eye(80, 16.5, 4.4) }, Look = { aim(94, 3.4, 5.2), aim(80, 3.6, 5) }, Mm = 29, Grade = REAL })
	if K.cut[1] > 0 then
		shot({ At = K.cut[1], Cam = { eye(-27, 14, 5), eye(-35, 13, 6) }, Look = { aim(-27, 1.7, 5.3), aim(-35, 1.8, 5.5) }, Mm = { 38, 42 } }) -- close: his face, his hand, the blade
	end
	shot({ At = K.cut[2], Cam = { eye(66, 18.5, 2.6), eye(55, 19.5, 2) }, Look = { aim(66, 3.3, 5.6), aim(55, 3.5, 6.5) }, Mm = 25 })
	shot({ At = K.hero, Cam = { HOME + V(1.2, 2.2, -22), HOME + V(0, 2.7, -25.5) }, Look = { HOME + V(0.3, 5.7, 0), HOME + V(0, 6.1, 0) }, Mm = 26, Ease = "Out" })

	-- the cues
	local function star() return FXKit.layers(R.impact(5), R.cubes(8, 36, 0.8), R.twinkles(8)) end
	local function soft() return FXKit.layers(R.embers(16, 30), R.twinkles(10)) end -- beside his face: no star before it
	local function burst(p, color, n, gentle) -- a hexagon goes to pieces
		FX.Burst(if gentle then "ArcadeSoft" else "ArcadeStar", if gentle then soft else star, CF(P(p.X, p.Y, p.Z)), color, 1)
		FX.Chunks({ At = P(p.X, p.Y, p.Z), N = n or 16, R = 1.6, Speed = 34, Size = { 0.5, 1.1 }, Life = 0.9, G = 60, Colors = { LILAC, rgb(110, 90, 210), color }, Glow = false })
	end
	sound(0, "BedArcade")
	sound(0, "CueArcade", { Land = K.hit })
	if not w.Short then
		sound(1.75, "ArcadeJump")
		cue(K.get[1], { Sfx = "HitGlass", Opts = { Volume = 0.3, Pitch = 1.5 }, Do = function() -- the old pair goes
			local p = me.Torso.Position
			FX.Chunks({ At = p, N = 26, R = 2.6, Speed = 40, Size = { 0.5, 1.3 }, Life = 1, G = 55, Colors = { old.Colors.Primary, old.Colors.Secondary, WHITE } })
		end })
		sound(3, "ArcadeJump", { Pitch = 1.06 })
		sound(3.375, "ArcadeJump", { Pitch = 1.42 })
		sound(4.625, "BodyThud", { Volume = 0.25 })
		cue(4.75, { Do = function() -- he skids
			FX.Dust({ At = P(46.5, 0.3, 1), N = 8, R = 0.5, Dir = V(1, 0.35, 0), Spread = 0.4, Out = 14, S0 = 0.8, S1 = 2.6, Life = 0.5, Color = LILAC, Alpha = 0.3 })
		end })
		for i, t in { 4.875, 6.5 } do
			cue(t, { Sfx = "LandingBoom", Opts = { Volume = 0.45, Pitch = 1.15 }, Shake = { 0.5, 0.25 }, Do = function()
				FX.Dust({ At = P(52, 0.4, 0), N = 18, R = 4.4, Out = 26, S0 = 1.4, S1 = 4.6, Life = 0.7, Color = LILAC, Alpha = 0.25 })
				FX.Chunks({ At = P(52 + (if i == 1 then -4.6 else 4.6), 0.6, 3), N = 7, R = 0.8, Dir = V(if i == 1 then -0.6 else 0.6, 1, 0.2), Spread = 0.5, Speed = 20, Size = { 0.35, 0.8 }, Life = 0.8, Colors = { LILAC, rgb(126, 104, 224) } })
			end })
			sound(t, "HitMetal", { Volume = 0.3, Pitch = 1.2 })
		end
		sound(5.25, "ChainRattle", { Volume = 0.2, For = 0.5, Pitch = 1.3 })
		sound(5.875, "WhooshFast", { Volume = 0.4 })
		sound(6.375, "ArcadeJump", { Pitch = 1.12 })
		cue(K.edge, { Sfx = "RockDebris", Opts = { Volume = 0.16, Pitch = 1.4 }, Do = function() -- crumbs go over the edge
			FX.Chunks({ At = P(86.2, 0.2, 1), N = 7, R = 0.5, Dir = V(1, 0.7, 0), Spread = 0.4, Speed = 11, Size = { 0.35, 0.8 }, Life = 1.6, G = 50, Colors = { LILAC, WHITE } })
		end })
		sound(K.gag, "ArcadeCount", { Pitch = 0.8 })
		sound(K.gag + 0.25, "ArcadeCount", { Pitch = 0.67 })
	end
	for i, c in S.chips do
		cue(c.at, { Sfx = "ArcadeCoin", Opts = { Volume = 0.45, Pitch = ({ 1, 1.125, 1.26, 1.5, 1.68 })[(i - 1) % 5 + 1] }, Do = function()
			FX.Burst("ArcadeChip", function() return FXKit.layers(R.twinkles(5), R.embers(6, 18)) end, CF(P(c.x, c.y, 1)), GOLD, 1)
		end })
	end
	for i = 1, 3 do
		cue(K.get[i], { Sfx = "ArcadePower", Opts = { Pitch = ({ 0.89, 1, 1.12 })[i], Volume = 0.8 }, Shake = { 0.35, 0.2 }, Do = function()
			burst(PRIZE[i], if i == 2 then CYAN else GREEN)
		end })
	end
	sound(K.leap, "ArcadeJump", { Pitch = 0.9 })
	sound(K.leap, "WhooshBig", { Volume = 0.5 })
	cue(K.get[4], { Sfx = "TimeStop", Opts = { Volume = 0.8 }, Do = function() -- the last hexagon: its splinters stay in the air
		FX.Burst("ArcadeStop", function() return FXKit.layers(R.impact(7), R.twinkles(12)) end, CF(P(PRIZE[4].X, PRIZE[4].Y, 1.5)), GREEN, 1)
	end })
	cue(K.swing, { Sfx = "Whirl", Opts = { Volume = 0.35, Pitch = 0.7, For = K.wide - K.swing } })
	cue(K.wake, { Sfx = "SparkleRise", Opts = { Volume = 0.5 }, Do = function()
		Sets.Look({ Light = DEEP }, 1.2)
		me:Mode("flare") -- his own, not seen before the hit
	end })
	for i = 1, 3 do
		sound(K.open + 0.24 * i * (K.hit - K.open) / 1.1, "ArcadePower", { Pitch = ({ 1, 1.125, 1.335 })[i], Volume = 0.4 })
	end
	sound(K.open, "WingUnfurl", { Volume = 0.6 })
	sound(K.hit - 0.24, "Hush", { For = 0.24, To = 0.08 })
	cue(K.hit, { Sfx = "HitBoom", Opts = { Volume = 0.7 }, Shake = { 1.1, 0.45 }, Do = function() -- the town goes on, and time with it
		local p = w.Space * heart
		w.Flash(LILAC, 0.12)
		FX.Burst("ArcadeHit", function() return FXKit.layers(R.embers(30, 60), R.twinkles(18)) end, CF(p), GREEN, 1.2)
		FX.Ring({ At = P(EDGE, -7, 0), R0 = 6, R1 = 130, Sec = 0.9, H = 6, Color = GREEN, Floor = false }) -- below the lens: a wave that runs out over the roofs
		FX.Chunks({ At = p, N = 26, R = 4, Dir = V(-1, 0.3, 0), Spread = 0.9, Speed = 70, Size = { 0.5, 1.2 }, Life = 1.1, G = 10, Glow = true, Colors = { GREEN, PINK, CYAN } })
	end })
	sound(K.hit, "ArcadePower", { Pitch = 1.5 })
	sound(K.hit, "TimeResume", { Volume = 0.6 })
	cue(K.off, { Sfx = "WingJet", Shake = { 0.7, 0.4 }, Do = function()
		me:Flap(1.7)
		FX.Dust({ At = w.Space * heart, N = 14, R = 2, Dir = V(0, -0.2, 1), Spread = 0.5, Out = 40, S0 = 1.5, S1 = 5, Life = 0.6, Color = LILAC, Alpha = 0.3 })
	end })
	sound(K.off, "WhooshBig")
	if K.town > 0 then
		cue(K.town, { Sfx = "SpeedRush", Opts = { Volume = 0.8 }, Do = function()
			me:Mode("fly")
			FX.Air({ tex = TX.line or TX.streak, Box = V(70, 44, 110), rate = 60, life = NumberRange.new(0.25, 0.4), size = NumberSequence.new(5), alpha = FXKit.fade(0.35, 0.15, 0.7), speed = NumberRange.new(10, 20), light = 0.7,
				orient = Enum.ParticleOrientation.VelocityParallel, spread = Vector2.zero, dir = Enum.NormalId.Back })
		end })
		for _, t in { 13.05, 13.4, 13.7 } do
			sound(t, "WhooshBy", { Volume = 0.6, Pitch = 1 + (t - 13) * 0.3 })
		end
		cue(K.off + 1.9, { Sfx = "CrystalRing", Shake = { 0.5, 0.3 }, Do = function() -- through the gate
			FX.Air(nil)
			Sets.Paint(S.gate, WHITE)
			FX.Burst("ArcadeGate", function() return FXKit.layers(R.embers(24, 60), R.twinkles(14)) end, CF(w.Space * GATE), PINK, 1.6)
		end })
		sound(K.off + 1.9, "WhooshBy")
		cue(K.off + 2.1, { Sfx = "WingFlapBig", Do = function() me:Mode("flare") end })
		cue(K.land, { Sfx = "LandingBoom", Opts = { Volume = 0.6 }, Shake = { 0.7, 0.3 }, Do = function()
			FX.Ring({ At = w.Space * (HOME + V(0, 0.2, 0)), R0 = 4, R1 = 40, Sec = 0.45, H = 2.5, Color = GREEN })
			FX.Dust({ At = w.Space * (HOME + V(0, 0.3, 0)), N = 12, R = 3, Out = 42, S0 = 1.2, S1 = 3.4, Life = 0.5, Color = LILAC, Alpha = 0.55 })
		end })
	end
	cue(K.table, { Do = function() me:Mode("flare") end })
	for i, t in w.clicks do
		sound(t, "ArcadeCount", { Pitch = 0.75 + 0.05 * i })
		sound(t, "BodyThud", { Volume = 0.12, Pitch = 1.6 })
	end
	for i, t in K.stats do
		cue(t, { Sfx = "ArcadePower", Opts = { Pitch = ({ 1, 1.125, 1.335 })[i], Volume = 0.8 }, Do = function()
			if w.caps[i] then
				burst(w.caps[i][1], if i == 1 then CYAN else GREEN, 12, i == 3)
			else -- the metal answers: light runs out along the blade
				FX.Burst("ArcadeSoft", soft, CF(me:Tip(true)), GREEN, 0.8)
			end
			w.deck.enter(i, CARDS[i], "Left")
			w.deck.count(i, if w.Short then 0.4 else 0.75)
		end })
	end
	sound(K.stats[1] - 0.12, "WingFlap", { Volume = 0.7 })
	for i = 1, 2 do
		sound(K.stats[2] - 0.36 + 0.13 * i, "HitMetal", { Volume = 0.35, Pitch = 1.7 + 0.12 * i })
	end
	cue(K.stats[3] - 0.26, { Sfx = "WingFlapBig", Do = function() -- one strong beat lifts him to the third
		me:Flap(1.7)
		FX.Dust({ At = w.Space * (HOME + V(0, 0.3, 0)), N = 12, R = 3, Out = 36, S0 = 1.2, S1 = 3.6, Life = 0.6, Color = LILAC, Alpha = 0.5 })
	end })
	cue(K.stats[3] + 0.3, { Do = function() me:Mode("flare") end })
	cue(K.hero, { Keep = true, Sfx = "ArcadeWin", Do = function(f)
		if f.T > K.hero + 0.3 then -- a skip
			FX.Air(nil)
			Sets.Look({ Light = DEEP }, 0)
			w.deck.final() -- X.Step hangs them into the bar
		end
		me:Mode("flare")
	end })
	cue(K.hero + 0.12, { Keep = true, Do = function() -- the name a breath after the cut: both in one frame made the longest frame of the film
		-- under his feet; a phone's safe area ends above its home bar, so there the same share would lie on them
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = rgb(120, 255, 176), At = UDim2.fromScale(0.5, if view.X > view.Y * 2 then 0.82 else 0.765), Size = UDim2.fromScale(0.62, 0.26) })
	end })
	for i = 1, 3 do
		sound(K.hero + 0.25 * i, "ArcadeCount", { Pitch = 0.9 + 0.15 * i })
	end
	sound(K.hero + STIFF + 0.36, "WingFlap", { Volume = 0.8 })
	sound(K.hero + STIFF + 0.72, "SparkleRise", { Volume = 0.3 })

	-- his poses. In the flat world each is set just before its picture, so that the picture has it whole
	local track = {}
	local function pose(t, name, blend) table.insert(track, { t, name, blend }) end
	local function cycle(names, from, to)
		for k = 0, math.floor((to - from) * RATE + 0.5) - 1 do
			pose(from + k / RATE - 0.02, names[k % #names + 1], 0.01)
		end
	end
	local RUN = { "arcadeRun1", "arcadeRun2", "arcadeRun3", "arcadeRun4" }
	if w.Short then
		cycle(RUN, 0, K.leap)
	else
		cycle({ "arcadeIdle1", "arcadeIdle1", "arcadeIdle2", "arcadeIdle2" }, 0, K.run)
		cycle(RUN, K.run, 1.75)
		cycle({ "arcadeJump" }, 1.75, 2)
		cycle({ "arcadeGet1" }, 2, 2.125)
		cycle({ "arcadeFall" }, 2.5, 2.625)
		cycle({ "arcadeIdle2" }, 2.875, 3)
		cycle({ "arcadeJump" }, 3, 3.125)
		cycle({ "arcadeIdle2", "arcadeJump" }, 3.25, 3.5)
		cycle({ "arcadeGet2" }, 3.75, 3.875)
		cycle({ "arcadeFall" }, 4.25, 4.375)
		cycle({ "arcadeBrake", "arcadeBrake", "arcadeTeeter2", "arcadeUp1", "arcadeUp1", "arcadeUp2", "arcadeUp1", "arcadeUp2", "arcadeUp1", "arcadeIdle2" }, 4.625, 5.875)
		cycle({ "arcadeTuck1", "arcadeTuck2" }, 5.875, 6.375)
		cycle({ "arcadeJump" }, 6.375, 6.5)
		cycle({ "arcadeGet3" }, 6.625, 6.75)
		cycle({ "arcadeFall" }, 7.125, 7.25)
		cycle(RUN, 7.25, K.edge)
		cycle({ "arcadeTeeter1", "arcadeTeeter2", "arcadeDown", "arcadeGag", "arcadeGag", "arcadeShrug" }, K.edge, K.edge + 0.75)
		cycle({ "arcadeIdle2", "arcadeRun1", "arcadeRun3" }, K.back, K.leap)
	end
	cycle({ "arcadeJump", "arcadeJump", "arcadeLeap" }, K.leap, K.get[4])
	local c = (K.hit - K.wake) / 1.6 -- the short cut's share of the whole one's time
	pose(K.wake, "arcadeHands1", 0.4 * c)
	pose(K.wake + 0.42 * c, "arcadeHands2", 0.28 * c)
	pose(K.open, "arcadeSide", 0.36 * c)
	pose(K.open + 0.6 * c, "arcadeOpen", 0.4 * c)
	pose(K.off - 0.12, "arcadeCoil", 0.12)
	pose(K.off, "arcadeFly", 0.16)
	if K.town > 0 then
		pose(K.land - 0.5, "arcadeLand", 0.3)
		pose(K.land, "arcadeTouch", 0.1)
	end
	pose(K.table + (if w.Short then 0 else 0.08), "arcadeTurned", if w.Short then 0.05 else 0.25)
	pose(K.stats[1] - (if w.Short then 0.2 else 0.3), "arcadeOverR", if w.Short then 0.16 else 0.28)
	pose(K.stats[2] - (if w.Short then 0.32 else 0.5), "arcadeFeel1", 0.2)
	pose(K.stats[2] - 0.12, "arcadeFeel2", 0.06)
	pose(K.stats[2] - 0.05, "arcadeFeel1", 0.06)
	pose(K.stats[2] + 0.01, "arcadeFeel2", 0.06)
	pose(K.stats[3] - (if w.Short then 0.4 else 0.42), "arcadeCoil", 0.14)
	pose(K.stats[3] - 0.24, "arcadeGrab", 0.18)
	pose(K.stats[3] + 0.26, "arcadeHold", if w.Short then 0.1 else 0.2)
	for i = 1, 3 do
		pose(picture(K.hero) + 0.25 * (i - 1) - 0.02, "arcadeWin" .. i, 0.01)
	end
	pose(K.hero + STIFF, "arcadeSelf", 0.14)
	pose(K.hero + STIFF + 0.26, "arcadeReach", 0.12)
	pose(K.hero + STIFF + 0.39, "arcadeYes", 0.09)
	pose(K.hero + STIFF + 0.78, "arcadeGlad", 0.2)

	return {
		Length = K.Length, Settle = K.hero + STIFF + 0.5, Shots = shots, Cues = cues, Track = track,
		Slow = { { At = K.hit - 0.1, Speed = 0.2, For = 0.42, In = 0.05, Out = 0.05 } },
		Look = { Sky = tier, Turn = 0, Haze = rgb(206, 176, 255), Cloud = rgb(206, 176, 255), Light = FLAT },
		Start = function()
			me:Wear(tier) -- only a test needs it: after a purchase he has them already
			me:ShowWings(false)
			me:Mode("idle")
		end,
	}
end

------------------------------------------------------------------------------------------------ every frame

local function level(w, t) -- one picture of the flat world: all that lives in it
	local S, K = w.Set, w.K
	local rest = t -- the world's own clock: it stands while a prize is taken
	for i = 1, 3 do
		rest -= math.clamp(t - K.get[i], 0, HOLD)
	end
	local k = math.floor(rest * RATE + 0.5)
	for _, c in S.chips do
		local on = t < c.at
		w.Show(c.show, on)
		if on then
			put(S, c.body, w.Space * CF(c.x, c.y, 0) * ANG(0, rad(45 * k), 0))
		end
	end
	for i, h in S.hexes do
		local on = t < K.get[i]
		w.Show(h.show, on)
		if on then
			put(S, h.body, w.Space * CF(PRIZE[i]) * ANG(0, rad(({ -14, 0, 14, 0 })[k // 2 % 4 + 1]), 0))
			Sets.Paint(h.ring, if k // 2 % 2 == 0 then GREEN else WHITE)
		end
	end
	for g, rig in w.gifts do -- the piece in it
		local i = if t < K.get[g] then g else g + 2
		local on = t < K.get[i]
		rig:Show(on)
		if on then
			if rig.group ~= i then
				rig.group = i
				for _, e in rig.all do
					e.p.Transparency = if prizeOf(e.p.Name) == i then e.trans else 1
				end
			end
			local s, mid = w.piece[i][1], w.piece[i][2]
			rig:Pose(w.Space * CF(PRIZE[i] + V(0, if k % 4 < 2 then 0.12 else -0.12, 0.45)) * CF(-mid * s), 0, 0, 0, 0, s)
		end
	end
	-- the two steps, the spring, the press
	local y = if t < 2.875 then 1 + 1.7 * math.sin((t - 2.875) * 2.2) elseif t < 3 then 1 elseif t < 3.25 then 0.4 else 1
	put(S, S.steps[1], w.Space * CF(24.6, y, 0))
	put(S, S.steps[2], w.Space * CF(31.5, -0.8, 0))
	local pad = at(PAD, t)
	for i, p in S.coil do
		table.insert(S.parts, p)
		table.insert(S.cfs, S.coilRest[i] + V(0, if i == 4 then pad else 0.15 + math.max(pad - 0.95, 0) * (i - 0.5) / 3, 0))
	end
	local ram = if w.Short then 0 else at(RAM, t)
	if t < K.swing then
		put(S, S.ram, w.Space * CF(0, ram, 0))
	end
	Sets.Paint(S.lamps, if ram < 6 then PINK else GOLD)
	-- the foes
	local hop = if k % 2 == 0 then 0.4 else 0
	if t <= 1.875 and not w.Short then
		put(S, S.blips[1], w.Space * CF(13.4 + (1.875 - t) * 2.4, hop, 0) * ANG(0, rad(131), 0))
	else
		put(S, S.blips[1], w.Space * CF(13.4, if t > 1.9 and t < 2.9 then hop * 3 else 0, 0) * ANG(0, rad(-131), 0))
	end
	local turn, tip, up = 131, 0, if k % 8 < 2 then 0.5 else 0
	if t >= K.leap then
		turn, up = -125, if t < K.leap + 0.25 then 1.5 else 0.6
	elseif t >= K.gag + 0.25 then
		turn, tip, up = 176, 15, 0
	elseif t >= K.gag then
		turn, up = 176, 0
	elseif t >= K.edge + 0.125 then
		turn, up = -112, 0
	end
	put(S, S.blips[2], w.Space * CF(78.4, up, 3.7) * ANG(0, rad(turn), rad(tip)))
end

function X.Step(w, film, dt)
	local T, K, me, S = film.T, w.K, w.Me, w.Set
	local t = picture(T)
	local stiff = T >= K.hero and T < K.hero + STIFF
	w.flat = T < K.wake or stiff
	local fresh = w.tick ~= t
	w.tick = t
	table.clear(S.parts)
	table.clear(S.cfs)
	w.Show(S.press, T < K.swing)
	if T < K.hit then
		if fresh then
			level(w, t)
		end
	elseif not w.passed then -- nothing of the level is touched again; what was taken stays away (after a skip too)
		w.passed = true
		level(w, K.hit)
	end
	local sun = if T >= w.far then -26 else 62 -- the light comes from the lens' side in both halves
	if w.sun ~= sun then
		w.sun = sun
		Lighting.GeographicLatitude = sun
	end

	-- him
	if T < K.off then
		local x = walk(w.way, T)
		local _, y, ground = walk(w.way, t)
		local yaw = -90
		for i = 1, 3 do
			if t >= K.get[i] and t < K.get[i] + HOLD then
				yaw = ({ -168, -196, -176 })[i] -- to the lens
			end
		end
		if t >= K.gag and t < K.back then
			yaw = -164
		end
		local float = 0.4 * math.sin((T - K.wake) * 2.8) * smooth((T - K.wake) / 0.5)
		me.Flying, me.Grounded = false, ground
		me.Feet = w.Space * CF(x, y + (if T > K.wake then float else 0), 0) * ANG(0, rad(yaw), 0)
	elseif T < K.land then
		local p, d = w.fly(T)
		local _, e = w.fly(T + 0.14, T)
		local slow = smooth(span(T, K.off + 1.95, K.off + 2.49))
		local way = V(d.X, d.Y * (1 - slow), d.Z).Unit
		me.Flying, me.Grounded = true, false
		me:FlyAt(w.Space * p, way, math.clamp((e - d):Dot(way:Cross(Vector3.yAxis)) * -3.4, -0.9, 0.9) * (1 - slow), 74 * smooth((T - K.off) / 0.2) * (1 - slow))
	else
		local yaw, hop = w.yaw(T), 0
		if stiff then
			local i = math.clamp(math.floor((t - picture(K.hero)) / 0.25), 0, 2)
			yaw += ({ 78, -78, 0 })[i + 1]
			hop = if (t - picture(K.hero)) % 0.25 < 0.1 then 0.9 else 0
		end
		local u = span(T, K.stats[3] - 0.24, K.stats[3] + 0.36)
		hop += 4 * 3.4 * u * (1 - u)
		me.Flying, me.Grounded = false, hop < 0.01
		me.Feet = w.Space * CF(HOME + V(0, hop, 0)) * ANG(0, rad(yaw), 0)
	end

	-- where he looks: into the lens at the edge; along a wing and back; at what he grasps for
	local want = nil
	local function along(left, u) -- from the root of a wing to its tip
		return (me.Root.CFrame * V(if left then -2.2 else 2.2, 2.6, 0.6)):Lerp(me:Tip(left), u)
	end
	if T >= K.gag - 0.13 and T < K.back then
		want = w.P(82, 6, FAR)
	elseif T >= K.open and T < K.hit + 0.1 then
		local left = T < K.open + 0.55 * (K.hit - K.open)
		want = (me.Root.CFrame * V(if left then -9 else 9, 5, 0.4))
	elseif T >= K.table and T < K.stats[1] - 0.36 then
		want = along(true, 0.7) -- over his shoulder, while he is carried round
	elseif T >= K.table and T < (if w.Short then K.stats[2] - 0.32 else K.cut[1]) then
		want = along(false, smooth(span(T, K.stats[1] - 0.36, K.stats[1])) * (1 - 0.5 * smooth(span(T, K.stats[1] + 0.2, K.stats[1] + 0.5))))
	elseif T >= K.table and T < K.stats[3] - 0.42 then
		want = along(true, 0.25 + 0.75 * smooth(span(T, K.stats[2] - 0.05, K.stats[2] + 0.25)))
	elseif T >= K.table and T < K.stats[3] + 0.1 then
		want = w.Space * w.caps[3][1]
	elseif T >= K.hero + STIFF + 0.26 then
		want = w.Space * (HOME + V(0, 4.6, -19))
	end
	me.Look = want
	me.Extra = if T > K.hero + STIFF and T < K.hero + STIFF + 0.28 then { Neck = V(0, 0.34 * math.sin((T - K.hero - STIFF) * 30), 0) } else nil -- he shakes the game off

	-- the wings: folded back like a figure's, open while a prize is taken; then pane by pane out of the picture
	if T < K.hit then
		local n = 0
		for i = 1, 3 do
			n += if T >= K.get[i] then 1 else 0
		end
		local glass = if T < K.open then 0 else math.clamp(math.floor((T - K.open) / (K.hit - K.open) * 4.4), 0, 3)
		if w.has ~= n * 10 + glass then
			w.has = n * 10 + glass
			for _, e in w.new.all do
				local g = prizeOf(e.p.Name)
				e.p.Transparency = if g <= n or g == 4 and pane(e.p.Name) <= glass then e.trans else 1
			end
		end
		local taking = false
		for i = 1, 3 do
			taking = taking or t >= K.get[i] and t < K.get[i] + HOLD
		end
		if T >= K.open then
			local c = (K.hit - K.open) / 1.1
			local a, b = back(span(T, K.open, K.open + 0.55 * c)), back(span(T, K.open + 0.3 * c, K.open + 0.9 * c))
			w.fold = { 6 + 16 * a, 74 - 99 * a, -10 + 20 * b, 24 - 30 * b } -- ends as "flare" stands
		elseif fresh then
			local _, y = walk(w.way, t)
			local _, y1 = walk(w.way, t + 0.125)
			local lift = math.clamp((y - y1) * 7, -20, 26)
			w.fold = if taking then { 12, -10, 8, -6 } elseif t >= K.gag and t < K.back then { 8, 34, 6, 10 } else { lift + (if math.floor(t * RATE) % 2 == 0 then 5 else -3), 72, lift * 0.5, 12 }
		end
	end
	local blink = false -- asked in every frame: a skip may come while he is white
	if T < K.hit and not w.Calm then
		for i = 1, 3 do
			local d = t - K.get[i]
			blink = blink or d >= 0 and d < 0.3 and math.floor(d * RATE + 0.5) % 2 == 0
		end
	end
	w.white[1].Enabled, w.white[2].Enabled = blink, blink
	me:ShowWings(T >= K.hit)
	if T >= K.table then -- one wing at a time: a tip taps the hexagon
		local function tap(at_)
			local u = span(T, at_ - 0.22, at_ + 0.3)
			return math.sin(math.pi * u) ^ 2
		end
		if stiff then
			local i = math.clamp(math.floor((t - picture(K.hero)) / 0.25), 0, 2)
			local b = ({ { 4, 10, 8, 0 }, { -24, 10, -10, 0 }, { -18, 0, -8, 0 } })[i + 1]
			me:Bend(b, b)
		else
			local r, l = tap(K.stats[1]), 0.6 * tap(K.stats[2] + 0.12)
			local h = K.hero + STIFF + 0.36 -- with the fist they are pulled in, then thrown wide
			local wide = back(span(T, h + 0.4, h + 0.66))
			local pull = span(T, h, h + 0.14) * (1 - wide)
			local last = if T >= K.hero then 1 else 0
			local a, b, c, d = -8 - 12 * last - 6 * pull + 4 * wide, 14 + 10 * pull - 14 * wide, -4 - 4 * last - 6 * pull + 4 * wide, 6 + 4 * pull - 8 * wide
			me:Bend({ a + 20 * l, b - 16 * l + 14 * r, c + 18 * l, d - 8 * l }, { a + 20 * r, b - 16 * r + 14 * l, c + 18 * r, d - 8 * r })
		end
	end

	-- the splinters: thrown out, they hang; then each goes to its place on the wings
	local live = T >= K.get[4] and T < K.hit
	w.Show(S.sparkList, live)
	if live then
		local q, glass = T - K.get[4], w.glass
		for i, s in S.sparks do
			local home = PRIZE[4] + s[2] * s[3] * (1 - math.exp(-9 * q)) + s[5] * 0.5 * q
			local from = K.open + (K.hit - K.open) * (0.1 + 0.6 * i / #S.sparks)
			local u = span(T, from, from + 0.26)
			local p = w.Space * home
			if u > 0 then
				p = p:Lerp(glass[(i - 1) % #glass + 1].Position, u * u)
			end
			table.insert(S.parts, s[1])
			table.insert(S.cfs, if u >= 1 then CF(0, -4000, 0) else CF(p) * s[4] * ANG(0.5 * q, 0.7 * q, 0))
		end
	end

	-- the table, the hexagons over it, the foes who cheer
	if T >= (if K.town > 0 then K.town else K.table) then
		local turn = w.yaw(T)
		put(S, S.table, w.Space * CF(HOME) * ANG(0, rad(turn), 0))
		local odd = math.floor(T * 5) % 2 == 0
		if w.odd ~= odd then
			w.odd = odd
			Sets.Paint(S.rimA, if odd then GREEN else PINK)
			Sets.Paint(S.rimB, if odd then PINK else GREEN)
			Sets.Paint(S.inlay, if odd then WHITE else GREEN)
		end
		for i, c in S.caps do
			local h = w.caps[i]
			local on = T >= h[3] and T < K.stats[i]
			w.Show(c.show, on)
			if on then
				local cf = w.Space * CF(h[1] + h[4] * (1 - back(span(T, h[3], h[3] + 0.2))) + V(0, 0.2 * math.sin(T * 4), 0)) * ANG(0, rad(h[2] + 10 * math.sin(T * 3)), 0)
				put(S, c.body, cf)
				put(S, c.icon, cf)
			end
		end
		local last = T >= K.hero
		for i, c in if last then CHEER else WAIT do
			local up = math.abs(math.sin(T * 5.4 + i * 1.1)) * (if last then 2 else 0.7)
			put(S, S.blips[i], w.Space * CF(HOME + V(c.X, -1.6 + up, c.Z)) * ANG(0, rad(c.Y), rad(6 * math.sin(T * 5.4 + i))))
		end
	end

	if T >= K.hero then -- with each of his steps a card flies up along the edge into the score bar
		for i, c in w.deck.cards do
			local from, to = CARDS[i], K.hero + 0.25 * i
			local u = if w.Calm then 1 else span(T, to - 0.22, to)
			c.holder.ZIndex = 4 - i -- a later card passes behind those that hang already
			c.holder.Position = UDim2.fromScale(from.X.Scale + (0.5 + w.gap * (i - 2) - from.X.Scale) * u * u, from.Y.Scale + (BAR - from.Y.Scale) * (1 - (1 - u) ^ 3))
			c.holder.Rotation = (if i == 2 then 3 else -4) * (1 - u)
			c.scale.Scale = 1 - 0.14 * u + (if w.Calm then 0 else 0.12 * math.sin(math.pi * span(T, to, to + 0.16)))
		end
	end

	-- the hover cars: they stand while time does
	if T < K.get[4] and fresh or T >= K.hit then
		local clock = if T < K.get[4] then t else K.get[4] + T - K.hit
		local lanes = LANES[if T < K.hit then 1 elseif T < K.table then 2 else 3]
		for i, c in S.cars do
			local lane = lanes[i % #lanes + 1]
			local way = lane[2] - lane[1]
			local far = way.Magnitude
			local s = (far * (i // #lanes) * #lanes / #S.cars + lane[3] * clock + 11 * (i % 4)) % far
			put(S, c, w.Space * CFrame.lookAlong(lane[1] + way.Unit * s + V(0, 0.4 * math.sin(clock * 2 + i), 0), way))
		end
	end

	-- the town goes on from near to far
	if T >= K.hit and not w.lit then
		w.lit = true
		for _, h in S.town do
			h.off = true
		end
		w.dark = #S.town
	end
	if w.lit and w.dark > 0 then
		for _, h in S.town do
			if h.off and T >= K.hit + h.far / 900 then
				h.off = false
				w.dark -= 1
				for _, e in ipairs(h) do
					Sets.Paint(e[1], e[2])
				end
			end
		end
	end
	if #S.parts > 0 then
		workspace:BulkMoveTo(S.parts, S.cfs, Enum.BulkMoveMode.FireCFrameChanged)
	end
	w.Show(S.front, T < w.far)
end

function X.Late(w, film)
	local T, K, spine = film.T, w.K, w.Me.Torso.CFrame
	w.old:Show(T < K.get[1])
	if T < K.get[1] then
		w.old:Pose(spine * w.old.Attach, w.fold[1], 66, 0, 10)
	end
	local on = T >= K.get[1] and T < K.hit
	w.new:Show(on)
	if on then
		w.new:Pose(spine * w.new.Attach, w.fold[1], w.fold[2], w.fold[3], w.fold[4])
	end
end

function X.Stand(w, char) -- in the hub, before he goes up: he still wears the old pair
	local me, spine = w.Me, char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
	if me.held then
		me:Vanish(me.held)
	end
	w.new:Show(false)
	for _, g in w.gifts do
		g:Show(false)
	end
	if spine then
		w.old:Pose(spine.CFrame * w.old.Attach, 12, 0, 6, 0)
	end
end
function X.Door(w) -- while he rises into the cloud
	w.Me:ShowWings(false)
	w.old:Pose(w.Me.Torso.CFrame * w.old.Attach, 12, 0, 6, 0)
end

function X.Clean(w)
	w.Me.Step = nil
	w.Me:Bend(nil, nil)
	w.old.Model:Destroy()
	w.new.Model:Destroy()
	for _, g in w.gifts do
		g.Model:Destroy()
	end
	for _, h in w.white do
		h:Destroy()
	end
	Lighting.GeographicLatitude = w.lat
	w.deck.hide()
end

return X
