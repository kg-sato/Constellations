--!strict
-- GreetWays (2026-12-24, docs/FILM_VARIETY.md section 10; owner: "Make sure that if there are alot of cutscenes, they are all unique, non
-- repetitive so that its never boring"): the 7.5 seconds after every pet reveal, by turns. The storm has lost: as the wind takes its clouds
-- away the sun comes up behind them, and he and the pet he saved are glad of each other, faces to the lens. The story stays WakeReveal's:
-- its marks, CALL THEM BACK, the numbers, the card, the skip and the closing clouds. It asks here for the pictures at every landing and
-- plays its own old ones where this file has none, or should it fail.
--   The wind, 2.8 s        1 The whirl      the clouds go up round him, he sends them off with both arms like a conductor
--                          2 Tumbleweeds    they roll off over the ground; the last one bumps into his legs, he hops over it; from the rim it waves
--                          3 The kite       he hangs on to one, goes up with it, loses it, sits; blows the tuft in his hands after it
--   The greeting, 3 s      1 The hug        a small one leaps into his arms, a big one gets his arms round its neck; cheek to cheek
--                          2 The selfie     the lens is his outstretched hand; it looks the wrong way, he turns its head round
--                          3 Copycat        whatever he does behind his back the pet does too: steps, a look round, a hop
--                          4 The treat      a golden star biscuit, thrown high; the pet leaps over the lens for it
--   The way home, 1.6 s    1 The orbit      WakeReveal's own
--                          2 Your hand      the pet's own eyes: he holds his hand out to it and pulls it up with him
--                          3 The armchair   both sit back on the wind and are carried up out of the picture
-- The three parts turn on their own: what was seen least comes next, never the same twice running, only what suits the pet's size. The
-- player's attribute QAFilmWay = n picks number n of all three in Studio (a part without an n-th one plays its first).
-- New(h) -> { Wind(away, extra) Greet(best) Home() -> cues { seconds, fn }, Button() -> Vector2?, Before(dt) After(dt) Leave() Stop() }; h and
-- what each is asked for: WakeReveal, "GreetWays". Set space: the crater's floor, + X the lens' right, + Z towards the lens.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local PETS = script.Parent :: Instance
local FLIGHT = (PETS.Parent :: Instance):WaitForChild("Flight")
local BodyPose = require(FLIGHT:WaitForChild("BodyPose") :: ModuleScript) :: any
local LightingFx = require(FLIGHT:WaitForChild("LightingFx") :: ModuleScript) :: any
local CutsceneArt = require(PETS:WaitForChild("CutsceneArt") :: ModuleScript) :: any
local FallLooks = require(PETS:WaitForChild("FallLooks") :: ModuleScript) :: any
local PetStyles = require(PETS:WaitForChild("PetStyles") :: ModuleScript) :: any
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any

local GreetWays = {}

local RGB = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local PI, rad, sin, cos, clamp = math.pi, math.rad, math.sin, math.cos, math.clamp
local ZERO, UP = Vector3.zero, Vector3.yAxis
local VIS = 0.82 -- the frame's height between the letterbox bars

local function V(x: number, y: number?, z: number?): Vector3
	return Vector3.new(x, y or 0, z or 0)
end
local function ramp(a: number, b: number, x: number): number -- 0 at a, 1 at b, soft at both
	x = clamp((x - a) / (b - a), 0, 1)
	return x * x * (3 - 2 * x)
end

-- his body ---------------------------------------------------------------------------------------------------------------------------
-- degrees, as in Flight/BodyPose: + X a limb forward, the back or the head tipped back; an arm outwards: left - Z, right + Z
for name, p in {
	gwBrace = { RootDrop = V(0.16), Root = V(4, 0, -5), Waist = V(-14, 10, -8), Neck = V(-2, -6, 6), LArm = V(26, 0, -62), RArm = V(40, 0, 46), LElbow = V(30), RElbow = V(44), LLeg = V(20, 0, -22), RLeg = V(4, 0, 18), LKnee = V(-42), RKnee = V(-24) },
	gwScoop = { RootDrop = V(0.2), Waist = V(-26), Neck = V(18), LArm = V(30, 0, -26), RArm = V(30, 0, 26), LElbow = V(34), RElbow = V(34), LLeg = V(38, 0, -14), RLeg = V(30, 0, 14), LKnee = V(-62), RKnee = V(-54) },
	gwHurl = { Waist = V(10), Neck = V(12), LArm = V(152, 0, -44), RArm = V(152, 0, 44), LElbow = V(10), RElbow = V(10), LLeg = V(-8, 0, -8), RLeg = V(-4, 0, 8), LKnee = V(-6), RKnee = V(-10) },
	gwSun = { Waist = V(12, -8), Neck = V(8, -6), LArm = V(16, 0, -84), RArm = V(16, 0, 84), LElbow = V(16), RElbow = V(16), LLeg = V(6, 0, -9), RLeg = V(-6, 0, 9), LKnee = V(-8), RKnee = V(-4) },
	gwDown = { RootDrop = V(0.06), Waist = V(-12, 14), Neck = V(-14, 34, 6), LArm = V(30, 0, -34), RArm = V(8, 0, 16), LElbow = V(30), RElbow = V(26), LLeg = V(16, 0, -8), RLeg = V(6, 0, 8), LKnee = V(-26), RKnee = V(-16) },
	-- tumbleweeds: shooing them off, the bump, high over it with the legs flung apart, down, a small wave back
	gwShoo = { RootDrop = V(0.05), Waist = V(-6, -10), Neck = V(6), LArm = V(74, 0, 10), RArm = V(84, 0, 18), LElbow = V(24), RElbow = V(10), LLeg = V(14, 0, -8), RLeg = V(-12, 0, 9), LKnee = V(-24), RKnee = V(-10) },
	gwOuch = { RootDrop = V(0.12), Root = V(16), Waist = V(18), Neck = V(-12), LArm = V(70, 0, -80), RArm = V(70, 0, 80), LElbow = V(30), RElbow = V(30), LLeg = V(44, 0, -8), RLeg = V(50, 0, 8), LKnee = V(-70), RKnee = V(-76) },
	gwOver = { Waist = V(-14), Neck = V(-8), LArm = V(110, 0, -76), RArm = V(110, 0, 76), LElbow = V(16), RElbow = V(16), LLeg = V(84, 0, -58), RLeg = V(84, 0, 58), LKnee = V(-34), RKnee = V(-34) },
	gwDrop = { RootDrop = V(0.36), Waist = V(-34), Neck = V(24), LArm = V(40, 0, -66), RArm = V(40, 0, 66), LElbow = V(20), RElbow = V(20), LLeg = V(66, 0, -18), RLeg = V(66, 0, 18), LKnee = V(-100), RKnee = V(-100) },
	gwBye = { Waist = V(4, 0, 6), Neck = V(6, 0, -8), LArm = V(10, 0, -12), RArm = V(58, 0, 66), LElbow = V(20), RElbow = V(96), LLeg = V(6, 0, -8), RLeg = V(-4, 0, 10), LKnee = V(-14), RKnee = V(-6) },
	-- the kite: heels in the ground, hanging from its lower edge, one hand gone, falling, sitting with the tuft, blowing it off
	gwTug = { Waist = V(10), Neck = V(-4), LArm = V(168, 0, -20), RArm = V(168, 0, 20), LElbow = V(8), RElbow = V(8), LLeg = V(-16, 0, -14), RLeg = V(12, 0, 14), LKnee = V(-6), RKnee = V(-22) },
	gwKickL = { Waist = V(6, 0, 7), Neck = V(-10, 8), LArm = V(174, 0, -16), RArm = V(174, 0, 16), LElbow = V(4), RElbow = V(4), LLeg = V(74, 0, -10), RLeg = V(-24, 0, 12), LKnee = V(-58), RKnee = V(-30) },
	gwKickR = { Waist = V(6, 0, -7), Neck = V(-10, -8), LArm = V(174, 0, -16), RArm = V(174, 0, 16), LElbow = V(4), RElbow = V(4), LLeg = V(-24, 0, -12), RLeg = V(74, 0, 10), LKnee = V(-30), RKnee = V(-58) },
	gwSlip = { Waist = V(8, 14, 16), Neck = V(-16, -10), LArm = V(176, 0, -8), RArm = V(62, 0, 74), LElbow = V(2), RElbow = V(36), LLeg = V(34, 0, -26), RLeg = V(10, 0, 30), LKnee = V(-50), RKnee = V(-24) },
	gwFall = { Root = V(16), RootDrop = V(0.3), Waist = V(-20), Neck = V(-6), LArm = V(140, 0, -52), RArm = V(140, 0, 52), LElbow = V(30), RElbow = V(30), LLeg = V(88, 0, -24), RLeg = V(88, 0, 24), LKnee = V(-30), RKnee = V(-30) },
	gwPlump = { Root = V(14), RootDrop = V(1), Waist = V(-22), Neck = V(-6), LArm = V(62, 0, 14), RArm = V(62, 0, -14), LElbow = V(52), RElbow = V(52), LLeg = V(86, 0, -26), RLeg = V(86, 0, 26), LKnee = V(-14), RKnee = V(-14) },
	gwPuff = { Root = V(10), RootDrop = V(1), Waist = V(-30), Neck = V(20), LArm = V(74, 0, 20), RArm = V(74, 0, -20), LElbow = V(66), RElbow = V(66), LLeg = V(88, 0, -28), RLeg = V(88, 0, 28), LKnee = V(-16), RKnee = V(-16) },
	-- the hug: arms wide for it, holding it against his chest, cheek to cheek; round a big one's neck; throwing it up
	gwOpen = { RootDrop = V(0.18), Waist = V(-14, 20), Neck = V(6, 16), LArm = V(70, 0, -58), RArm = V(78, 0, 30), LElbow = V(18), RElbow = V(18), LLeg = V(36, 0, -16), RLeg = V(6, 0, 14), LKnee = V(-52), RKnee = V(-30) },
	gwHeld = { RootDrop = V(0.04), Waist = V(4, 6, 6), Neck = V(4, 2, 14), LArm = V(34, 0, -34), RArm = V(44, 0, -32), LElbow = V(30), RElbow = V(34), LLeg = V(10, 0, -12), RLeg = V(-4, 0, 10), LKnee = V(-18), RKnee = V(-10) },
	gwRound = { RootDrop = V(0.05), Waist = V(2, 8, 2), Neck = V(6, 0, 8), LArm = V(96, 0, -70), RArm = V(66, 0, -40), LElbow = V(20), RElbow = V(30), LLeg = V(6, 0, -14), RLeg = V(-8, 0, 6), LKnee = V(-16), RKnee = V(-10) },
	gwToss = { Waist = V(12), Neck = V(30), LArm = V(150, 0, -24), RArm = V(150, 0, 24), LElbow = V(14), RElbow = V(14), LLeg = V(-4, 0, -10), RLeg = V(6, 0, 10), LKnee = V(-6), RKnee = V(-12) },
	-- the selfie: the right arm out to the lens, the left one round the pet, its hand on the far cheek
	gwSnap = { Waist = V(2, 4, 4), Neck = V(2, 0, 4), LArm = V(30, 0, -30), RArm = V(113, 0, 58), LElbow = V(30), RElbow = V(4), LLeg = V(6, 0, -9), RLeg = V(-4, 0, 9), LKnee = V(-10), RKnee = V(-6) },
	gwPull = { Waist = V(0, 6, 4), Neck = V(0, 0, 4), LArm = V(138, 0, -16), RArm = V(113, 0, 58), LElbow = V(16), RElbow = V(4), LLeg = V(6, 0, -9), RLeg = V(-4, 0, 9), LKnee = V(-10), RKnee = V(-6) },
	gwCheese = { RootDrop = V(0.04), Waist = V(0, 4, 8), Neck = V(4, 0, 12), LArm = V(130, 0, -20), RArm = V(113, 0, 58), LElbow = V(26), RElbow = V(4), LLeg = V(8, 0, -9), RLeg = V(-4, 0, 9), LKnee = V(-16), RKnee = V(-6) },
	-- copycat: two sly steps, a look round, laughing with the hands on his knees
	gwStepL = { RootDrop = V(0.06), Waist = V(-10, 8), Neck = V(6, -6), LArm = V(-26, 0, -16), RArm = V(40, 0, 14), LElbow = V(40), RElbow = V(60), LLeg = V(56, 0, -3), RLeg = V(-14, 0, 4), LKnee = V(-52), RKnee = V(-20) },
	gwStepR = { RootDrop = V(0.06), Waist = V(-10, -8), Neck = V(6, 6), LArm = V(40, 0, -14), RArm = V(-26, 0, 16), LElbow = V(60), RElbow = V(40), LLeg = V(-14, 0, -4), RLeg = V(56, 0, 3), LKnee = V(-20), RKnee = V(-52) },
	gwRoundLook = { RootDrop = V(0.05), Waist = V(-2, -14), Neck = V(0, -72, -4), LArm = V(24, 0, -30), RArm = V(16, 0, 40), LElbow = V(70), RElbow = V(70), LLeg = V(18, 0, -4), RLeg = V(-12, 0, 6), LKnee = V(-26), RKnee = V(-12) },
	gwJump = { Waist = V(4), Neck = V(6), LArm = V(128, 0, -54), RArm = V(128, 0, 54), LElbow = V(26), RElbow = V(26), LLeg = V(62, 0, -12), RLeg = V(48, 0, 12), LKnee = V(-104), RKnee = V(-92) },
	gwLaugh = { RootDrop = V(0.16), Waist = V(-44), Neck = V(34), LArm = V(44, 0, 6), RArm = V(44, 0, -6), LElbow = V(16), RElbow = V(16), LLeg = V(38, 0, -14), RLeg = V(38, 0, 14), LKnee = V(-46), RKnee = V(-46) },
	-- the treat: held high, thrown, both arms up
	gwShow = { RootDrop = V(0.03), Waist = V(4, 6, 6), Neck = V(0, 10), LArm = V(146, 0, -44), RArm = V(-24, 0, 26), LElbow = V(20), RElbow = V(64), LLeg = V(-6, 0, -10), RLeg = V(8, 0, 10), LKnee = V(-8), RKnee = V(-16) },
	gwAim = { RootDrop = V(0.16), Waist = V(14, 34, 8), Neck = V(12, -20), LArm = V(-40, 0, -40), RArm = V(96, 0, 20), LElbow = V(60), RElbow = V(6), LLeg = V(-24, 0, -12), RLeg = V(40, 0, 10), LKnee = V(-30), RKnee = V(-40) },
	gwLob = { Root = V(-8), Waist = V(-10, -26, -4), Neck = V(26, 14), LArm = V(166, 0, -4), RArm = V(-20, 0, 40), LElbow = V(4), RElbow = V(30), LLeg = V(-34, 0, -8), RLeg = V(24, 0, 8), LKnee = V(-14), RKnee = V(-30) },
	gwYay = { Waist = V(12), Neck = V(14), LArm = V(142, 0, -46), RArm = V(142, 0, 46), LElbow = V(20), RElbow = V(20), LLeg = V(30, 0, -20), RLeg = V(20, 0, 20), LKnee = V(-62), RKnee = V(-56) },
	-- the way home: a hand held out to a small one, pulling it up behind him; lying back on the wind with his hands behind his head
	gwHand = { RootDrop = V(0.3), Waist = V(-36, 14), Neck = V(24, 4), LArm = V(98, 0, 6), RArm = V(20, 0, 34), LElbow = V(6), RElbow = V(40), LLeg = V(56, 0, -10), RLeg = V(40, 0, 12), LKnee = V(-78), RKnee = V(-70) },
	gwPullUp = { Root = V(18), Waist = V(-8, 18), Neck = V(-34, 12), LArm = V(58, 0, -6), RArm = V(168, 0, 14), LElbow = V(4), RElbow = V(6), LLeg = V(8, 0, -10), RLeg = V(-20, 0, 8), LKnee = V(-20), RKnee = V(-44) },
	gwChair = { Root = V(34), RootDrop = V(0.5), Waist = V(-24), Neck = V(-16, 10), LArm = V(120, -40, -52), RArm = V(120, 40, 52), LElbow = V(118), RElbow = V(118), LLeg = V(70, 0, 8), RLeg = V(92, 0, -8), LKnee = V(-40), RKnee = V(-46) },
} :: { [string]: any } do
	for k, v in p do
		if k ~= "RootDrop" then
			p[k] = v * rad(1)
		end
	end
	BodyPose.POSES[name] = p
end
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y, z) * rad(1)
end
for name, keys in {
	gwWhirl = { { "gwBrace", 0.24, "out", Hold = 0.1 }, { "gwBrace", 0.16, Add = { Waist = K(-4, 0, -6) } }, { "gwScoop", 0.24 }, { "gwHurl", 0.5, "over", Hold = 0.42 }, { "gwSun", 0.42, Hold = 0.34 }, { "gwDown", 0.4 } },
	gwRoll = { { "gwShoo", 0.2, "over" }, { "gwShoo", 0.18, Add = { LElbow = K(40), RElbow = K(50) } }, { "gwShoo", 0.16, "over" }, { "gwShoo", 0.2, Add = { LElbow = K(40), RElbow = K(50) } }, { "gwOuch", 0.08, "out" }, { "gwOver", 0.2, "out", Hold = 0.34 }, { "gwDrop", 0.12, "in", Hold = 0.1 }, { "rest", 0.3 } },
	gwWave = { Loop = 1, { "gwBye", 0.17 }, { "gwBye", 0.17, Add = { RArm = K(0, 0, 14), RElbow = K(-34) } } },
	gwKite = { { "gwTug", 0.06 }, { "gwTug", 0.18, Add = { Waist = K(-8), LKnee = K(-20), RKnee = K(-20), LElbow = K(20), RElbow = K(20) } }, { "gwTug", 0.18, "over", Add = { Waist = K(6) } } },
	gwKick = { Loop = 1, { "gwKickL", 0.15 }, { "gwKickR", 0.15 } },
	gwLost = { { "gwSlip", 0.12, "out" }, { "gwSlip", 0.12, Add = { Waist = K(0, 0, 8), RArm = K(20) } }, { "gwFall", 0.14, "out" } },
	gwSat = { { "gwPlump", 0.07, "in" }, { "gwPlump", 0.16, "over", Add = { Waist = K(-8), Neck = K(-6) }, Hop = 0.12 }, { "gwPlump", 0.14, Hold = 0.06 }, { "gwPuff", 0.16, Add = { Neck = K(14), Waist = K(14) } }, { "gwPuff", 0.1, "out", Hold = 0.4 }, { "gwPlump", 0.3, Add = { Neck = K(26), LArm = K(-70), RArm = K(-70) } } },
	gwCome = { { "gwOpen", 0.2, "over" }, { "gwOpen", 0.14, Add = { LArm = K(12), RArm = K(12), LKnee = K(-10) } }, { "gwOpen", 0.14 } },
	gwHugged = { Loop = 3, { "gwHeld", 0.12, "out", Add = { Root = K(14), Waist = K(10) } }, { "gwHeld", 0.24, "over" }, { "gwHeld", 0.5, Add = { Neck = K(0, 0, 3), LElbow = K(6), RElbow = K(6) } }, { "gwHeld", 0.5 } },
	gwNeck = { Loop = 2, { "gwRound", 0.24, "over" }, { "gwRound", 0.5, Add = { Neck = K(0, 0, 4), RElbow = K(8) } }, { "gwRound", 0.5 } },
	gwThrown = { { "gwScoop", 0.12 }, { "gwToss", 0.14, "out", Hold = 0.4 }, { "gwHeld", 0.12, "out", Add = { Root = K(10), LKnee = K(-14), RKnee = K(-14) } }, { "gwHeld", 0.3, "over" } },
	gwSelfie = { { "gwSnap", 0.12 }, { "gwSnap", 0.3, Add = { RArm = K(4, 0, 4) } }, { "gwPull", 0.2, "out", Hold = 0.06 }, { "gwPull", 0.24, Add = { LArm = K(0, 0, 18), Waist = K(0, -12) } }, { "gwCheese", 0.24, "over", Hold = 0.4 } },
	gwGiggle = { Loop = 1, { "gwCheese", 0.32, Add = { Neck = K(4, 0, 4), Waist = K(0, 0, 3) } }, { "gwCheese", 0.32 } },
	gwSly = { { "gwStepL", 0.2 }, { "gwStepR", 0.34 }, { "gwStepL", 0.2, Add = { LLeg = K(-30), LKnee = K(30) } }, { "gwRoundLook", 0.18, "over", Hold = 0.24 }, { "gwScoop", 0.1 }, { "gwJump", 0.12, "out", Hold = 0.22 }, { "gwDrop", 0.08, "in", Hold = 0.06 }, { "rest", 0.2 } },
	gwHaha = { Loop = 2, { "gwLaugh", 0.2, "out" }, { "gwLaugh", 0.12, Add = { Waist = K(9), Neck = K(4) } }, { "gwLaugh", 0.12 } },
	gwTreat = { { "gwShow", 0.2, "over" }, { "gwShow", 0.2, Add = { LArm = K(0, 0, -20), Waist = K(0, 0, 5) } }, { "gwShow", 0.22, Add = { LArm = K(0, 0, 26) } }, { "gwAim", 0.2 }, { "gwLob", 0.14, "out", Hold = 0.4 } },
	gwCheer = { Loop = 1, { "gwScoop", 0.16 }, { "gwYay", 0.18, "out", Hop = 0.55 }, { "gwYay", 0.16, Add = { LKnee = K(30), RKnee = K(30) } } },
	gwReach = { { "gwHand", 0.26, "over", Hold = 0.12 }, { "gwHand", 0.14, Add = { LElbow = K(26), Neck = K(6) } }, { "gwHand", 0.12 }, { "gwScoop", 0.14, Add = { LArm = K(50), LElbow = K(-20) } }, { "gwPullUp", 0.2, "out" } },
	gwLounge = { { "gwOver", 0.16, "out", Hop = 0.4 }, { "gwChair", 0.3, "over" }, { "gwChair", 0.5, Add = { RKnee = K(14), Neck = K(4, -8) } }, { "gwChair", 0.5 } },
} :: { [string]: any } do
	BodyPose.REACTIONS[name] = keys
end

-- the turns --------------------------------------------------------------------------------------------------------------------------
local seen: { [string]: { number } } = {} -- how often each of a part's versions has been shown in this session
local last: { [string]: number } = {}
local dice = Random.new()
-- the next version of a part: of those that suit the pet the one seen least, never the last one
local function choose(part: string, count: number, suits: (number) -> boolean): number
	local qa = if RunService:IsStudio() then tonumber(Players.LocalPlayer:GetAttribute("QAFilmWay")) else nil
	if qa then
		return if qa >= 1 and qa <= count then math.floor(qa) else 1
	end
	local shown = seen[part] or table.create(count, 0)
	seen[part] = shown
	local best, least = {}, math.huge
	for n = 1, count do
		if n ~= last[part] and suits(n) then
			if shown[n] < least then
				best, least = {}, shown[n]
			end
			if shown[n] == least then
				table.insert(best, n)
			end
		end
	end
	local n = if #best > 0 then best[dice:NextInteger(1, #best)] else last[part] or count -- nothing else suits
	shown[n] += 1
	last[part] = n
	return n
end

-- the reveal's last ending: Takes keeps it to itself, so its choice is listened in on from the first landing on (once, whoever loads this
-- file again). Not known: nil
local Takes = require(PETS:WaitForChild("RevealWorlds"):WaitForChild("Takes") :: ModuleScript) :: any
if not Takes.Seen then
	local seenBy, first = {}, Takes.For
	Takes.Seen = seenBy
	Takes.For = function(...: any): any
		local take = first(...)
		seenBy.End = type(take) == "table" and type(take.End) == "table" and take.End.Name or nil
		return take
	end
end

-- the sun ----------------------------------------------------------------------------------------------------------------------------
-- the clock and the latitude that put the engine's sun there (it goes round over the X axis, leaned by 23.5 degrees less the latitude)
local function sunAt(v: Vector3): (number, number)
	return math.deg(math.atan2(v.X, -math.sqrt(v.Y * v.Y + v.Z * v.Z))) / 15 % 24, 23.5 - math.deg(math.atan2(-v.Z, v.Y))
end
local RISE = 6.3 -- the clock with the sun on the horizon, on the lens' right
local RISEN, LATITUDE = sunAt(V(0.72, 0.5, 0.46)) -- risen, a little on the lens' side: it lights their faces
local MORNING = { Brightness = 2.6, Ambient = RGB(128, 106, 112), OutdoorAmbient = RGB(182, 148, 138), ExposureCompensation = -0.08, AtmosphereDensity = 0.22, AtmosphereColor = RGB(255, 206, 166), AtmosphereDecay = RGB(255, 158, 118) }
local LIT = RGB(255, 226, 206) -- a cloud in its light
-- what is left of the storm behind the crater, closed at first: { piece, its size, from, to, turned by, how much of the storm's colour stays }
local TORN = {
	{ "Bank", 0.6, V(-36, 20, -120), V(-98, 24, -124), 5, 0.5 },
	{ "Bank", 0.6, V(44, 19, -112), V(108, 25, -116), -7, 0.5 },
	{ "Puff1", 1.5, V(-12, 38, -98), V(-52, 54, -96), 12, 0.3 },
	{ "Puff1", 1.4, V(18, 33, -90), V(60, 50, -88), -20, 0.3 },
	{ "Puff2", 1.7, V(3, 54, -104), V(8, 86, -100), 4, 0.2 },
	{ "Puff2", 0.7, V(-15, 17, -46), V(-42, 27, -44), 30, 0.4 },
	{ "Puff2", 0.6, V(20, 15, -48), V(46, 25, -46), -24, 0.4 },
} :: { { any } }

function GreetWays.New(h: any): any
	local env, set, calm, J, State = h.env, h.set, h.calm, h.J, h.State
	local pvc, pose, faceDir, sfx, caught = env.pvc, h.pose, h.faceDir, h.sfx, h.caught
	local pet: any = if h.pet and h.pet.model.Parent then h.pet else nil
	local base: Vector3 = h.stand()
	local S = V(0.5, 0, 2) -- the middle of the crater, the one place without broken plates: every picture stands there
	local over = false -- Leave or Stop has been here
	local G: any = {}

	local function now(): number -- the part's second
		return (h.clock())
	end
	local function clock(): number -- the landing's
		local _, s = h.clock()
		return s
	end

	-- the light and what is left of the storm --------------------------------------------------------------------------------
	local made: { Instance } = {}
	local room, holder = Instance.new("Folder"), Instance.new("Part") -- holder: an unseen part the beams of light hang on, in set space
	room.Name, holder.Name = "GreetWays", "Light"
	table.insert(made, room)
	local function quiet(p: BasePart)
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	end
	quiet(holder)
	holder.Size, holder.Transparency, holder.CFrame, holder.Parent = V(0.2, 0.2, 0.2), 1, set, room
	room.Parent = workspace
	local function piece(name: string, size: number): (BasePart?, Vector3) -- one of the films' cloud pieces, and where its middle lies
		local src, off = CutsceneArt.FilmCloud(name)
		if not src then
			return nil, ZERO
		end
		local p = src:Clone()
		quiet(p)
		p.Size = src.Size * size
		p.Parent = room
		return p, off * size
	end
	local held: { BasePart } = {} -- the tuft, the biscuit: they go when their part ends
	local function thing(name: string, size: number): BasePart?
		local p = piece(name, size)
		table.insert(held, p :: BasePart)
		return p
	end
	local rays: { { any } } = {} -- { beam, how much of it shows at the most }
	local function ray(from: Vector3, to: Vector3, w0: number, w1: number, tex: string, a: Color3, b: Color3, alpha: number, soft: boolean)
		local img = UITheme.asset(tex)
		if not img then
			return
		end
		local a0, a1, beam = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		a0.Position, a1.Position, a0.Parent, a1.Parent = from, to, holder, holder
		beam.Attachment0, beam.Attachment1, beam.Texture = a0, a1, img
		beam.TextureMode, beam.TextureLength, beam.TextureSpeed = Enum.TextureMode.Stretch, 1, 0
		beam.Width0, beam.Width1, beam.Segments, beam.FaceCamera = w0, w1, 4, true
		beam.LightEmission, beam.LightInfluence, beam.Color, beam.Transparency = 1, 0, ColorSequence.new(a, b), NumberSequence.new(1)
		beam.Parent = holder
		table.insert(rays, { beam, alpha, soft })
	end
	local torn: { any } = {}
	local parts: { BasePart }, places: { CFrame } = {}, {}
	local storm = FallLooks.Of(h.zone).storm :: Color3
	for i, c in TORN do
		local p, off = piece(c[1], c[2])
		if p then
			p.Color = storm
			table.insert(torn, { p, c[3], c[4], CFrame.Angles(0, rad(c[5]), 0) * CFrame.new(off), storm:Lerp(LIT, 1 - c[6]), i })
		end
	end
	ray(V(-42, 30, -190), V(78, 30, -190), 120, 120, "vfx_glow", RGB(255, 170, 110), RGB(255, 170, 110), 0.55, false) -- the light behind them
	ray(V(-9, 27, -186), V(45, 27, -186), 54, 54, "vfx_glow", RGB(255, 226, 170), RGB(255, 226, 170), 0.75, false)
	for i, r in { { 30, 40, -34, -7, 0 }, { 25, 44, -30, -1, 0 }, { 38, 38, -30, 4, 0 }, { 20, 46, -40, -14, 0 } } do -- and the shafts of it, down on the two
		ray(V(r[1], r[2], r[3]), S + V(r[4], r[5], -7), 3 + i, 7 + 2 * i, "vfx_godray", RGB(255, 240, 212), RGB(255, 204, 150), 0.42 - 0.05 * i, true)
	end
	local was: any = nil -- the light as it stood, for the end
	local tint: ColorCorrectionEffect? = nil
	local dawn, dawnFor, risen = math.huge, 1, -1
	-- the sun comes up from `wait` seconds from now on, over so many seconds
	local function sunrise(wait: number, seconds: number)
		local air = Lighting:FindFirstChildOfClass("Atmosphere")
		was = { Latitude = Lighting.GeographicLatitude, Air = air, Haze = air and air.Haze, Glare = air and air.Glare }
		LightingFx.SuspendClockHold(true, 0)
		Lighting.GeographicLatitude = LATITUDE
		LightingFx.TweenTo({ ClockTime = RISE }, 0)
		dawn, dawnFor = clock() + wait, seconds
		local e = Instance.new("ColorCorrectionEffect")
		e.Name, e.Parent = "GreetWarm", Lighting
		tint = e
		table.insert(made, e)
	end
	local dawned = false
	local function stepSun()
		local s = clock() - dawn
		if s >= 0 and not dawned then
			dawned = true
			local to = table.clone(MORNING) :: any
			to.ClockTime = RISEN
			LightingFx.TweenTo(to, if dawnFor > 0.1 then dawnFor else 0)
		end
		local k = if s == s and s > -1e9 then ramp(0, dawnFor, s) else 0
		table.clear(parts)
		table.clear(places)
		for _, c in torn do
			local p = c[2]:Lerp(c[3], k + (if calm then 0 else 0.012 * math.max(0, s)))
			table.insert(parts, c[1])
			table.insert(places, set * CFrame.new(p) * c[4])
		end
		workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
		if math.abs(k - risen) > 0.012 or (k ~= risen and (k == 0 or k == 1)) then
			risen = k
			for _, c in torn do
				c[1].Color = storm:Lerp(c[5], k)
			end
			for _, r in rays do
				local a = 1 - r[2] * k
				r[1].Transparency = if r[3] then NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, a), NumberSequenceKeypoint.new(0.75, a + (1 - a) * 0.25), NumberSequenceKeypoint.new(1, 1) }) else NumberSequence.new(a)
			end
			if tint then
				tint.TintColor, tint.Contrast, tint.Saturation = WHITE:Lerp(RGB(255, 241, 224), k), 0.05 * k, 0.1 * k
			end
			local air = was and was.Air
			if air then
				air.Haze, air.Glare = was.Haze + (0.8 - was.Haze) * k, was.Glare * (1 - k)
			end
		end
	end

	-- the lens ----------------------------------------------------------------------------------------------------------------
	local lens = V(0.5, 2, 14) -- where it stands: what a face turns to
	-- fn(seconds) -> where from, at what, the lens (degrees), where that sits across the picture, how far it leans; still = the second Reduced Motion shows
	local function shot(still: number, fn: (number) -> ...any)
		local t0 = now()
		h.look(function(): (CFrame, number)
			local eye, aim, fov, x, lean = fn(if calm then still else now() - t0)
			local cf = h.framed(eye, aim, fov, x) * CFrame.Angles(0, 0, lean or 0)
			lens = set:PointToObjectSpace(cf.Position)
			return cf, fov
		end, 0)
	end
	local function toLens(): Vector3
		return set * lens
	end
	-- how far a lens stands to have so many studs of height (and of width) between the bars
	local function far(fov: number, tall: number, wide: number?): number
		local k = 2 * math.tan(rad(fov) / 2)
		return math.max(tall / VIS / k, if wide then wide / (k * h.aspect()) else 0)
	end

	-- his acting --------------------------------------------------------------------------------------------------------------
	local acting: string?, actAt, actFrom, actOut, hips = nil, 0, {}, {}, ZERO
	local function act(name: string) -- one of the reactions at the top, key by key
		acting, actAt, actFrom, actOut = name, clock(), table.clone(h.cur), {}
		hips = BodyPose.React(name, 0, actFrom, actOut, calm)
		pose(actOut, 0.01)
	end
	local before: { [number]: boolean } = {} -- those called back in an earlier part
	local function free(): boolean -- nobody has been called back in this part: his body is this file's
		for s in caught do
			if not before[s] then
				return false
			end
		end
		return true
	end

	-- the pets ----------------------------------------------------------------------------------------------------------------
	local eyes, half, front = V(0, 2, -1), 1, 1.5 -- of the saved one: its eyes from its feet, half its width without wings, how far its nose reaches
	if pet then
		local at, n = pet.model:GetPivot(), 0
		local sum = ZERO
		half, front = 0.5, 0.5
		for _, d in pet.model:GetDescendants() do
			if d:IsA("BasePart") then
				local p = at:PointToObjectSpace(d.Position)
				if d.Name == "LidL" or d.Name == "LidR" then
					sum, n = sum + p, n + 1
				elseif d.Name == "Head" or d.Name == "HeadFace" or d.Name == "Body" then
					half, front = math.max(half, math.abs(p.X) + d.Size.X / 2), math.max(front, d.Size.Z / 2 - p.Z)
				end
			end
		end
		eyes = if n > 0 then sum / n else V(0, 0.65 * pet.ext.Y, -0.4 * pet.len)
	end
	local tall, wide, long = if pet then pet.ext.Y else 0, if pet then pet.ext.X else 0, if pet then pet.ext.Z else 0
	local sees: { [any]: () -> Vector3? } = {} -- the pets led from here, and what each looks at
	local path: { [any]: (number) -> CFrame } = {} -- those that are carried or leap: where they are (set space), by the part's second
	local function take(p: any, what: () -> Vector3?)
		if not sees[p] then -- a pet that has not played its trick yet has a stiff neck: it gets its style here, without the trick
			PetStyles.Frame(true)
			pvc.PlayPetTrick(p.model)
			PetStyles.Frame(calm)
		end
		p.hidden, p.fly, sees[p] = true, {}, what -- WakeReveal leaves its head and its flights alone
	end
	local function seat(p: any, to: Vector3, dir: Vector3, what: (() -> Vector3?)?) -- there at once, its front to dir
		local at, d = set * to, set:VectorToWorldSpace(V(dir.X, 0, dir.Z).Unit)
		pvc.MoveRevealPet(p.model, CFrame.lookAt(at - d * 0.08, at + d), true)
		pvc.RevealWalkTo(p.model, at, 1, at + d * 10) -- (the step gives it its own direction: it would turn back to the old one)
		path[p] = nil
		take(p, what or h.headPos)
	end
	local function walk(p: any, to: Vector3, seconds: number, face: Vector3) -- it is there after so many seconds, its front to a point
		local dur = pvc.RevealWalkTo(p.model, set * to, 1, set * face)
		pvc.RevealWalkTo(p.model, set * to, clamp(dur / seconds, 0.4, 6), set * face)
	end
	local function aside() -- the others he saved stand back, left and right
		local n = 0
		for _, p in h.pets do
			if p ~= pet and p.model.Parent then
				local side = if n % 2 == 0 then -1 else 1
				seat(p, S + V(side * (5.5 + 0.5 * p.len), 0, -4.5 - 0.3 * p.len - 3 * (n // 2)), V(-0.4 * side, 0, 1))
				n += 1
			end
		end
	end

	-- the clouds --------------------------------------------------------------------------------------------------------------
	local FACE = CFrame.lookAt(ZERO, V(-0.3, 0, 1)) -- a cloud's window to the lens
	local blown: { [number]: (number) -> (Vector3, CFrame?) } = {} -- those moved from here: their middle and their turn, by the part's second
	local function carried(s: number, t: number)
		local p, r = blown[s](t)
		J.Air(s, set * CFrame.new(p) * (r or CFrame.identity) * FACE * CFrame.new(0, -0.5 * J.Tall[s], 0))
	end
	local function blow(s: number, fn: (number) -> (Vector3, CFrame?))
		h.drift[s] = nil
		blown[s] = fn
		carried(s, now())
	end
	local function thud(s: number) -- it bumps: a squash where it is
		J.Bounce(s)
		carried(s, now())
	end

	-- 1. the wind -------------------------------------------------------------------------------------------------------------
	local button: Vector2? = nil -- where CALL THEM BACK! comes up: beside what happens
	local function hiss(list: { { any } }) -- the wind's own sounds are the same in all three
		for _, c in {
			{ 0, function()
				sfx("WindHiss", { Volume = 0.3 })
				sfx("Whirl", { Volume = 0.45 })
			end },
			{ 0.5, function()
				sfx("WindHiss", { Volume = 0.45, Pitch = 1.2 })
			end },
			{ 0.95, function()
				sfx("PetGreet", { Volume = 0.25, Pitch = 0.8 }) -- muffled, from inside
			end },
			{ 2.2, function()
				sfx("Whirl", { Volume = 0.5, Pitch = 1.3 })
				sfx("WindHiss", { Stop = true })
			end },
		} :: { { any } } do
			table.insert(list, c)
		end
		return list
	end
	local WIND: { (away: { number }) -> ...any } = {} -- each: its cues, and what it does each frame

	WIND[1] = function(away)
		button = Vector2.new(0.28, 0.62)
		return hiss({
			{ 0, function()
				sunrise(0.3, 1.5)
				h.stand(S)
				faceDir(0, 1, 0)
				State.WakePose = "ride"
				act("gwWhirl")
				if pet then
					seat(pet, S + V(1.9 + 0.5 * wide, 0, 0.6), V(-0.35, 0, 1), function()
						return if now() < 2.2 then set * V(-2, 3 + 12 * ramp(0.3, 1.5, now()), 9) else h.headPos()
					end)
				end
				for k, s in away do
					local a0, round = if k == 1 then PI else -0.3, if k == 1 then 4.9 else 2.1 -- behind him first, over the lens only when they are high
					blow(s, function(t)
						local u = ramp(0.25, 1.9, t)
						local a, r = a0 + round * u, 7.4 - 1.4 * u
						return S + V(0.6 + r * cos(a), 3.3 + 7.5 * u ^ 1.2 + 30 * ramp(1.7, 2.7, t), -3.2 + 0.8 * r * sin(a)), CFrame.Angles(0, 0, 0.1 * sin(5 * t + k))
					end)
				end
				shot(1.4, function(t)
					local u = ramp(0.35, 1.6, t)
					return S + V(-1.5, 1.2 - 0.3 * u, 9.6), S + V(0.6, 3.9 + 1.5 * u, 0), 53 + 5 * u, 0.55
				end)
			end },
			{ 2.2, function()
				if pet then
					pvc.SetRevealPose(pet.model, "perk", 0.3)
				end
			end },
		})
	end

	WIND[2] = function(away)
		button = Vector2.new(0.52, 0.66)
		local O = S + V(2, 0, 0) -- where he stands, to the left; the clouds go over the rim on the right
		local tail, first = away[1], away[2]
		local r = 0.42 * J.Tall[tail] -- a cloud as it rolls: worn a little smaller
		local RIM = 24.6
		local FAR = RIM - O.X
		local function roll(way: number, all: number): CFrame -- three times round, upright again on the rim
			return CFrame.Angles(0, 0, -2 * PI * 3 * way / all)
		end
		local list = hiss({
			{ 0, function()
				sunrise(0.3, 1.5)
				h.stand(O)
				faceDir(0.75, 1, 0)
				State.WakePose = "ride"
				act("gwRoll")
				if pet then
					seat(pet, O + V(3.2 + 0.5 * wide, 0, -4.5 - 0.4 * long), V(0.4, 0, 1), function()
						return J.CoreAt(if first and now() < 1.05 then first else tail)
					end)
				end
				for _, s in away do
					J.Form(s, 0.8)
				end
				if first then
					blow(first, function(t)
						local u = clamp((t - 0.1) / 1, 0, 1)
						local x = 6.5 + (FAR - 6.5) * u ^ 1.7
						local gone = ramp(1.05, 1.5, t)
						return V(O.X + x + 9 * gone, r + 1.2 * (1 - ramp(0, 0.2, t)) + 0.5 * math.abs(sin(7 * u)) * (1 - gone) + 3.2 * ramp(RIM - 4, RIM, O.X + x) - 14 * gone ^ 2, O.Z + 0.5), roll(x - 6.5, FAR - 6.5)
					end)
				end
				blow(tail, function(t)
					local near, bump = 8.5, 2.7 -- it starts so far from him, and stops at his legs for a blink
					local x = if t < 0.85 then -near + (near - bump) * clamp((t - 0.15) / 0.63, 0, 1) ^ 1.6 else -bump + (FAR + bump) * clamp((t - 0.9) / 1, 0, 1) ^ 1.4
					local wave = 0.42 * sin((t - 1.92) * 2 * PI / 0.26) * ramp(1.92, 1.98, t) * (1 - ramp(2.36, 2.44, t))
					local gone = ramp(2.44, 2.8, t)
					return V(O.X + x + 7 * gone, r + 1.2 * (1 - ramp(0, 0.2, t)) + 3.6 * ramp(RIM - 3.6, RIM, O.X + x) + 6 * gone * (1 - gone) - 12 * gone ^ 2, O.Z), if t > 1.9 then CFrame.new(0, -r, 0) * CFrame.Angles(0, 0, -wave - 1.6 * gone) * CFrame.new(0, r, 0) else roll(x + near, FAR + near)
				end)
				shot(1.15, function(t)
					local u, v = ramp(0.1, 0.9, t), ramp(1.05, 1.95, t)
					local j = clamp((t - 0.78) / 0.72, 0, 1) -- (his hop: his head stays in the picture)
					return O + V(4.2 + 5 * v, 1.1, 14.5 + 1.8 * v), O + V(1.8 + u + 7.4 * v, 3.3 + 0.7 * v + 7 * j * (1 - j), 0), 46 + 7 * v, 0.5
				end)
			end },
			{ 0.2, function()
				for _, s in away do
					thud(s)
				end
				sfx("CloudHit", { Volume = 0.35, Pitch = 1.2 })
			end },
			{ 0.78, function() -- into his legs
				thud(tail)
				sfx("CloudHit", { Volume = 0.55, Pitch = 0.9 })
				faceDir(0, 1, 0.12)
				if free() then
					h.hop(O, 0.72, 3.7)
				end
			end },
			{ 1.5, function()
				sfx("BodyThud", { Volume = 0.25, Pitch = 1.3 })
				if free() then
					faceDir(1, 0.45, 0.3)
				end
				h.gaze(function()
					return set:PointToObjectSpace(J.CoreAt(tail))
				end)
			end },
			{ 1.98, function()
				if free() then
					act("gwWave")
				end
			end },
		})
		return list
	end

	WIND[3] = function(away)
		button = Vector2.new(0.74, 0.62)
		local kite, other = away[1], away[2]
		local LOSE, DOWN, UPTO = 1.72, 2.12, 4.4
		local function high(t: number): number -- his feet over the ground
			if t < LOSE then
				return UPTO * ramp(0.35, 1.45, t) + (if t > 0.6 then 0.25 * sin(3.4 * (t - 0.6)) else 0) * ramp(0.6, 1, t)
			end
			return math.max(0, UPTO * (1 - ((t - LOSE) / (DOWN - LOSE)) ^ 2))
		end
		local function side(t: number): number -- and how far he swings
			return 0.7 * sin(2.6 * t) * ramp(0.3, 0.9, t) * (1 - ramp(LOSE, DOWN, t))
		end
		local tuft: BasePart? = nil
		local off: number? = nil -- the second he let go before his time
		local function height(t: number): number
			return if off then high(math.min(off, t)) * math.max(0, 1 - ((t - off) / 0.35) ^ 2) else high(t)
		end
		return hiss({
			{ 0, function()
				sunrise(0.3, 1.5)
				h.stand(S)
				faceDir(0, 1, 0)
				State.WakePose = "ride"
				act("gwKite")
				if pet then
					seat(pet, S + V(-5 - 0.4 * wide, 0, -3), V(0.5, 0, 1))
				end
				blow(kite, function(t)
					local loose = math.max(0, t - LOSE)
					return S + V(side(t) + 5 * loose ^ 2, high(math.min(t, LOSE)) + 8.1 + 0.2 * sin(19 * t) * (1 - ramp(0.2, 0.5, t)) + 26 * loose ^ 1.7, -1.5 - 3 * loose), CFrame.Angles(0, 0, 0.16 * sin(2.6 * t + 0.6))
				end)
				if other then
					blow(other, function(t)
						local u = ramp(0.3, 1.9, t)
						return S + V(8.5 + 5 * u, 3.3 + 7 * u + 26 * ramp(1.7, 2.6, t), -5 - 6 * u), CFrame.Angles(0, 0, 0.12 * sin(4 * t))
					end)
				end
				shot(1.2, function(t)
					local y = height(t)
					return S + V(-1.6, 1.3 + 0.35 * y + 2.6 * ramp(DOWN - 0.1, 2.5, t), 10.4), S + V(0.2, 3.6 + 0.95 * y - 1.3 * ramp(DOWN, DOWN + 0.25, t), 0), 50 - 7 * ramp(DOWN, 2.6, t), 0.5
				end)
			end },
			{ 0.42, function()
				if free() then
					act("gwKick")
				end
			end },
			{ LOSE - 0.24, function()
				if free() then
					act("gwLost")
				end
			end },
			{ DOWN, function()
				if not free() then
					return
				end
				sfx("BodyThud", { Volume = 0.45 })
				h.shake(0.35, 0.25)
				if env.stage then
					env.stage.Dust(set * (S + UP * 0.2), RGB(255, 226, 200), 8, 2.4)
				end
				act("gwSat")
				tuft = thing("Wad1", 0.13)
			end },
			{ 2.6, function()
				if tuft then
					sfx("BreathPuff", { Volume = 0.5 })
				end
			end },
		}), function(t: number)
			if not free() then -- the one he hangs on has been called back: down with him
				off = off or t
			end
			h.lift(height(t))
			h.stand(S + V(side(off or t)))
			local p = tuft
			if p then
				local l, r = h.char:FindFirstChild("LeftHand"), h.char:FindFirstChild("RightHand")
				local at = if l and r then set:PointToObjectSpace((l.Position + r.Position) / 2) + UP * 0.25 else S + V(0, 2.4, 1.2)
				local u = math.max(0, t - 2.62)
				p.CFrame = set * CFrame.new(at + V(-14 * u, 9 * u ^ 1.4, 5 * u)) * CFrame.Angles(2 * u, 5 * u, 0) -- off to his side: not over his face
			end
		end
	end

	-- 2. the greeting ---------------------------------------------------------------------------------------------------------
	local carry = pet ~= nil and eyes.Y <= 3.5 and tall <= 5.6 and wide <= 7 -- he can lift it
	local giant = pet ~= nil and eyes.Y > 5.3
	local level = if carry then 4.45 - eyes.Y else 0 -- how high it is held, its eyes beside his
	local function turned(p: Vector3, a: number): CFrame -- there, its front turned: 0 to the lens, + to the lens' right
		return CFrame.new(p) * CFrame.Angles(0, PI + a, 0)
	end
	local GREET: { (best: boolean) -> ...any } = {}

	GREET[1] = function(best)
		local at = S + V(-0.5)
		local gap = 1.35 + half -- (he leans over to it)
		local spot = at + V(gap, level, 0.2 + eyes.Z) -- beside him, face beside face
		local IN = 0.72 -- they have each other
		local list: { { any } } = {
			{ 0, function()
				h.stand(at)
				State.WakePose = "ride"
				faceDir(0.5, 1, 0)
				act("gwCome")
				if carry then
					seat(pet, at + V(6.8, 0, 1.2), V(-1, 0, -0.1))
					walk(pet, at + V(gap + 1.6, 0, 0.5), 0.42, at)
				else
					seat(pet, spot + V(2.4, 0, -1.4), V(-0.5, 0, 1))
					walk(pet, spot, 0.55, spot + V(-1.2, 0, 10))
				end
				sfx("PetJoy", { Volume = 0.35 })
				local mid = at + V(0.5 * gap, if carry then 3.7 else math.max(3.4, 0.52 * tall), 0.4)
				local high = if carry then 6.2 else math.max(6.4, 1.22 * tall + 1)
				shot(1.5, function(t)
					local u = ramp(0.5, 1.7, t)
					local fov = 38 - 8 * u
					local d = far(fov, high * (1 - 0.14 * u), (1.2 + gap + half) / 0.5)
					return mid + V(-0.14 * d, 0.6 - 0.12 * high, d), mid, fov, 0.64
				end)
			end },
			{ 0.27, function()
				sfx("LandingChime", { Volume = 0.35 })
			end },
			{ IN, function()
				faceDir(0, 1, 0.2)
				act(if carry then "gwHugged" else "gwNeck")
				h.gaze(function()
					return lens
				end)
				sees[pet] = toLens
				pvc.SetRevealPose(pet.model, "stand", 0.1)
				sfx("PillowPat", { Volume = 0.5 })
				sfx("PetGreet", { Volume = 0.4, Pitch = 1.25 })
			end },
		}
		if carry then
			table.insert(list, { 0.42, function()
				local from = at + V(gap + 1.6, 0, 0.5)
				path[pet] = function(t)
					local u = clamp((t - 0.42) / (IN - 0.42), 0, 1)
					local p = from:Lerp(spot, u) + UP * (3.4 * u * (1 - u))
					local toss = if best then clamp((t - 1.66) / 0.72, 0, 1) else 0
					local rock = if calm then 0 else 0.07 * sin(2 * PI * (t - IN) / 1.08) * ramp(IN, IN + 0.3, t) * (if toss > 0 and toss < 1 then 0 else 1)
					local hip = at + UP * 2.2
					return CFrame.new(hip) * CFrame.Angles(0, 0, rock) * CFrame.new(-hip) * turned(p + UP * (3.6 * 4 * toss * (1 - toss)), -1.4 * (1 - ramp(0.45, IN + 0.12, t)) - 0.1 + 2 * PI * ramp(0, 1, toss))
				end
			end })
		end
		if best then
			table.insert(list, { if carry then 1.54 else 1.62, function()
				if not free() then
					return
				end
				if carry then
					act("gwThrown")
				else -- it leaps for joy with him on its neck
					path[pet] = function(t)
						local u = (t - 1.62) / 0.5
						return turned(spot + UP * (if calm or u > 2 then 0 else 1.5 * math.abs(sin(PI * u))), -0.1)
					end
				end
				sfx("PetJoy", { Volume = 0.5, Pitch = 1.1 })
			end })
			if carry then
				table.insert(list, { 2.4, function()
					if free() then
						act("gwHugged")
					end
				end })
			end
		end
		return list, if best and not carry then function(t: number)
			local u = (t - 1.62) / 0.5
			h.lift(if calm or u < 0 or u > 2 or not free() then 0 else 1.5 * math.abs(sin(PI * u)))
		end else nil
	end

	GREET[2] = function(best)
		local at = S
		local gap = 1 + half
		local face = at + V(0.1, 4.6, 0.5)
		local spot = at + V(gap, level, 0.2 + eyes.Z) -- its eyes a little behind his, cheek to cheek
		local its = spot + V(0, eyes.Y, -eyes.Z)
		local SNAP = 1.38
		local function up(t: number): number -- the leap for the second picture
			local u = (t - 1.66) / 0.56
			return if best and not calm and u > 0 and u < 1 and free() then 4 * u * (1 - u) else 0
		end
		return {
			{ 0, function()
				h.stand(at)
				State.WakePose = "ride"
				faceDir(1.73, 1, 0) -- the shoulder with the long arm to the lens
				act("gwSelfie")
				h.gaze(function()
					return if now() < 0.5 or now() > 1.12 then lens else its
				end)
				seat(pet, spot, V(0, 0, 1), function() -- first anywhere but there
					return set * (spot + V(9, 7, 8)):Lerp(lens, ramp(0.66, 1, now()))
				end)
				path[pet] = function(t)
					local rock = if calm then 0 else 0.05 * sin(5 * (t - SNAP)) * ramp(SNAP, SNAP + 0.3, t)
					return turned(spot + UP * up(t), -0.1) * CFrame.Angles(0, 0, rock)
				end
				local mid = V((face.X - 0.6 + its.X + half) / 2, (face.Y + its.Y) / 2, face.Z)
				local fov = 74
				local d = far(fov, math.abs(face.Y - its.Y) + math.max(2.5, 1.4 * half + 0.8), (gap + half + 0.7) / 0.86)
				local hand = at + V(0, 4.7, 2.75) -- where his is: just before the lens, out of the picture
				local back = math.max(0, face.Z + d - hand.Z)
				local left = 0.17 * d * 2 * math.tan(rad(fov) / 2) * h.aspect()
				shot(1.6, function(t)
					local w = 1 - ramp(0, 0.42, t) + 0.12 * sin(9 * t) * (1 - ramp(0.5, 1.2, t)) -- his hand looks for the picture
					local y = 0.7 * up(t)
					return hand + V(0.35 + back, 0.35 + 0.3 * back + y, back), mid + V(0.3 * w - left, 1.1 * w + y, 0), fov, 0.5, 0.14 * w - 0.05
				end)
			end },
			{ 0.66, function()
				sfx("PillowPat", { Volume = 0.35, Pitch = 1.3 })
			end },
			{ SNAP, function()
				h.flash(0.2)
				sfx("Shutter", { Volume = 0.9 })
				sfx("PetGreet", { Volume = 0.4, Pitch = 1.25 })
				if free() then
					act("gwGiggle")
					sfx("BoyGiggle", { Volume = 0.6 })
				end
			end },
			{ if best then 1.94 else 9, function()
				h.flash(0.2)
				sfx("Shutter", { Volume = 0.9, Pitch = 1.06 })
			end },
			{ 2.35, function()
				pvc.SetRevealPose(pet.model, "nuzzle", 0.25)
			end },
		}, function(t: number)
			h.lift(up(t))
		end
	end

	GREET[3] = function(best)
		local STEP = 1.25
		local gap = 6.6 + 0.5 * long -- his folded wings go before it
		local at = S + V(math.min(0.5 * gap, 5) - 2 * STEP, 0, 0)
		local heavy = tall > 7
		local HIS, ITS = 1.18, 1.6
		return {
			{ 0, function()
				h.stand(at)
				State.WakePose = "ride"
				faceDir(1, 0, 0)
				act("gwSly")
				seat(pet, at - V(gap), V(1, 0, 0.05), function()
					return set * (at + V(8, 3, 2))
				end)
				local all = gap + 0.5 * long + 1.6
				local mid = at + V(1.4 + 2 * STEP - 0.5 * all, 0, 0)
				local high = math.max(8.4, tall * 1.3 + 2.4)
				shot(1.4, function(t)
					local fov = 40
					local d = far(fov, high, all / 0.74)
					if d > 16.5 then -- the crater's near edge: a wider lens
						d, fov = 16.5, 2 * math.deg(math.atan(math.tan(rad(20)) * d / 16.5))
					end
					return V(mid.X, 1.1, S.Z + d), V(mid.X, 0.5 * high - 0.6, S.Z), fov, 0.51
				end)
			end },
			{ 0.04, function()
				h.hop(at + V(STEP), 0.3, 0.12)
				sfx("PawStep", { Volume = 0.35 })
			end },
			{ 0.18, function()
				walk(pet, at + V(2 * STEP - gap), 0.62, at + V(30))
			end },
			{ 0.36, function()
				h.hop(at + V(2 * STEP), 0.32, 0.12)
				sfx("PawStep", { Volume = 0.35, Pitch = 1.1 })
			end },
			{ 0.8, function() -- he looks round
				sfx("LeafGiggle", { Volume = 0.3 })
			end },
			{ 0.92, function() -- so does it
				sees[pet] = function()
					return set * (at + V(-gap - 12, 0.7 * tall, 12))
				end
			end },
			{ HIS, function()
				h.hop(at + V(2 * STEP), 0.42, 1.5)
				sfx("MoonBoing", { Volume = 0.35 })
			end },
			{ ITS - 0.08, function()
				sees[pet] = h.headPos
				path[pet] = function(t)
					local u, v = clamp((t - ITS) / 0.46, 0, 1), if best then clamp((t - 2.12) / 0.56, 0, 1) else 0
					return CFrame.new(at + V(2 * STEP - gap, 6 * u * (1 - u) + 7 * v * (1 - v))) * CFrame.Angles(0, -PI / 2 - 0.85 * ramp(ITS, 2.3, t) - 2 * PI * ramp(0, 1, v), 0)
				end
				sfx("MoonBoing", { Volume = 0.35, Pitch = 0.8 })
			end },
			{ ITS + 0.46, function()
				if heavy then
					h.shake(0.5, 0.35)
					sfx("BodyThud", { Volume = 0.5, Pitch = 0.8 })
					h.hop(at + V(2 * STEP), 0.3, 0.7) -- the ground throws him up
				end
			end },
			{ 2.12, function()
				if free() then
					faceDir(-0.3, 1, 0.2)
					act(if best then "gwCheer" else "gwHaha")
					sfx("BoyGiggle", { Volume = 0.6, Pitch = 1.05 })
					if best then -- the new best: both leap at once, the pet all the way round
						h.hop(at + V(2 * STEP), 0.56, 1.7)
						sfx("MoonBoing", { Volume = 0.4, Pitch = 1.15 })
					end
				end
				sees[pet] = toLens
				sfx("PetJoy", { Volume = 0.45 })
			end },
		}
	end

	GREET[4] = function(best)
		local at = S + V(-1.8, 0, 2.2)
		local sits = S + V(1.9 + half, 0, -1.4 - 0.2 * long)
		local lands = S + V(1.2 + 0.3 * half, 0, 7.2 - 0.3 * long)
		local LOB, CUT, DOWN = 0.94, 1.42, 1.66
		local UPAT = if calm then CUT else 1.02
		local star = thing("Star", clamp(0.2 * half, 0.2, 0.42))
		if star then
			star.Color = RGB(255, 206, 84)
		end
		local rain: { BasePart } = {} -- a new best: it rains them
		for i = 1, if best and star and not calm then 7 else 0 do
			local p = thing("Star", 0.13) :: BasePart
			p.Color, p.CFrame = RGB(255, 206, 84), set * CFrame.new(0, -60, 0)
			rain[i] = p
		end
		return {
			{ 0, function()
				h.stand(at)
				State.WakePose = "ride"
				faceDir(0.3, 1, 0)
				act("gwTreat")
				h.gaze(function()
					return if now() < 0.7 then lens elseif star and now() > LOB then set:PointToObjectSpace(star.Position) else sits + UP * eyes.Y
				end)
				seat(pet, sits, V(0.1, 0, 1), function()
					return if star and now() > LOB then star.Position else set * (S + V(-0.6, 5.4, 6)) -- up at it, its face still to the lens
				end)
				pvc.SetRevealPose(pet.model, "sit", 0.2)
				local high = math.max(7, tall * 1.15 + 1.6)
				shot(0.5, function(t)
					local fov = 46
					local d = math.min(far(fov, high, (3 + 2 * half + 2) / 0.62), 13)
					return S + V(0.2, 3, d + 0.8), S + V(1, 0.5 * high - 0.3 + 0.8 * ramp(LOB, CUT, t), 0), fov, 0.62
				end)
			end },
			{ 0.1, function()
				sfx("StarPing", { Volume = 0.45 })
			end },
			{ LOB, function()
				sfx("WhooshFast", { Volume = 0.4 })
			end },
			{ UPAT, function()
				pvc.SetRevealPose(pet.model, "stand", 0.08)
				path[pet] = function(t)
					local u = clamp((t - UPAT) / (DOWN - UPAT), 0, 1)
					local top = 4 + 0.35 * tall
					return turned(sits:Lerp(lands, u) + UP * (4 * top * u * (1 - u)), -0.12) * CFrame.Angles(0.5 * (1 - 2 * u) * (if u > 0 and u < 1 then 1 else 0), 0, 0)
				end
				sfx("PetJoy", { Volume = 0.4 })
				sfx("WhooshBy", { Volume = 0.4 })
			end },
			{ CUT, function()
				act("gwCheer")
				local high = math.max(6.6, tall * 1.2 + 1.5)
				shot(1.2, function(t)
					local fov = 38
					local d = far(fov, high)
					local z = math.min(lands.Z + 0.5 * long + d, 19.8)
					return V(lands.X - 1.2, 1.5, z), V(0.5 * (lands.X + at.X), 0.5 * high - 0.4, lands.Z), fov, 0.62
				end)
			end },
			{ DOWN, function()
				sees[pet] = toLens
				pvc.SetRevealPose(pet.model, "perk", 0.2)
				sfx("BodyThud", { Volume = 0.35, Pitch = 1.2 })
				sfx("TeethClack", { Volume = 0.5 })
				sfx("BiscuitCrunch", { Volume = 0.8 })
				if env.stage then
					env.stage.Dust(set * (lands + UP * 0.2), RGB(255, 226, 200), 6, 1.6 + 0.2 * long)
				end
			end },
		}, function(t: number)
			if star then
				local hand = h.char:FindFirstChild("LeftHand")
				if t < (if calm then CUT else LOB + 0.06) and hand then
					star.CFrame = CFrame.new((hand :: BasePart).Position + UP * 0.9) * CFrame.Angles(0, 2.4 * t, 0)
				else
					local at0 = pet.model:GetPivot()
					local bite = at0 * CFrame.new(0, eyes.Y - 0.35 * half - 0.3, -front - 0.1)
					local u = clamp((t - LOB) / (CUT + 0.08 - LOB), 0, 1)
					local from = set * (at + V(1.2, 6.6, 0.4))
					for i, p in rain do
						local w = t - 1.5 - 0.09 * i
						local y = math.max(0.35, 9 - 9 * math.max(0, w) ^ 1.5)
						p.CFrame = set * CFrame.new(S.X - 6.5 + 1.9 * i, if w < 0 then -60 else y, S.Z + 1 + 2.2 * (i % 3)) * (if y > 0.35 then CFrame.Angles(3 * t + i, 4 * t, 0) else CFrame.Angles(PI / 2, 0, i))
					end
					star.CFrame = if u < 1 and not calm then CFrame.new(from:Lerp(bite.Position, u) + UP * (3.2 * 4 * u * (1 - u))) * CFrame.Angles(5 * t, 3 * t, 0) else bite * CFrame.Angles(0, 0, 0.12)
				end
			end
		end
	end

	-- 3. the way home ---------------------------------------------------------------------------------------------------------
	local HOME: { () -> ...any } = {}

	HOME[1] = function() -- WakeReveal's own; the pet waits for its turn beside him
		h.stand(S)
		if pet then
			seat(pet, S + V(-2.4 - 0.5 * wide, 0, -1 - 0.2 * long), V(0.6, 0, 1))
		end
		return nil
	end

	HOME[2] = function()
		local seat0 = S + V(1.4, clamp(eyes.Y, 1.8, 4.4), 5)
		local function up(t: number): number
			return 15 * math.max(0, t - 0.82) ^ 1.6
		end
		return {
			{ 0, function()
				h.stand(S)
				faceDir(0.28, 1, 0)
				State.WakePose = "ride"
				act("gwReach")
				seat(pet, S + V(1.4, 0, 9 + 0.5 * long), V(0, 0, -1)) -- behind the lens: these are its eyes
				sfx("Whirl", { Volume = 0.4, Pitch = 0.8 })
				sfx("WindLoop", { Volume = 0.3 })
				shot(0.4, function(t)
					local y, u = up(t), ramp(0.82, 1.25, t)
					return seat0 + UP * (y * 0.96), S + V(0.2, 4.2 + 1.7 * u + y, 0.6), 62, 0.5, 0.05 * sin(6 * t) * (1 - u)
				end)
			end },
			{ 0.18, function()
				sfx("WingCrystal", { Volume = 0.45 })
			end },
			{ 0.6, function()
				State.WakePose = "charge"
				sfx("WingFlapBig", { Volume = 0.45 })
			end },
			{ 0.82, function()
				State.WakePose = "launch"
				sfx("LaunchWhoosh", { Volume = 0.35 })
				if env.stage and not calm then
					env.stage.Dust(set * (S + UP * 0.2), RGB(255, 226, 200), 8, 3)
				end
			end },
		}, function(t: number)
			h.lift(if calm then 0 else up(t))
		end
	end

	HOME[3] = function()
		local at = S + V(if pet then -0.6 - 0.25 * wide else 0, 0, 0)
		local spot = at + V(1.5 + 0.5 * wide, 0, 0)
		local function up(t: number): number
			local u = math.max(0, t - 0.5)
			return 0.9 * ramp(0.1, 0.45, t) + 0.25 * sin(7 * t) * ramp(0.3, 0.5, t) * (1 - ramp(0.5, 0.8, t)) + 14 * u ^ 2.2
		end
		return {
			{ 0, function()
				h.stand(at)
				faceDir(0, 1, 0)
				State.WakePose = "ride"
				act("gwLounge")
				if pet then
					seat(pet, spot, V(0, 0, 1), toLens)
					path[pet] = function(t)
						local y = if calm then 0 else up(t - 0.08)
						return turned(spot + UP * y, 0) * CFrame.new(0, 0.3 * tall, 0) * CFrame.Angles(0.42 * ramp(0.12, 0.5, t), 0, 0) * CFrame.new(0, -0.3 * tall, 0)
					end
				end
				h.shed(8)
				sfx("Whirl", { Volume = 0.4, Pitch = 0.8 })
				sfx("WindLoop", { Volume = 0.3 })
				local high = math.max(7.5, tall * 1.2 + 2)
				shot(0.45, function(t)
					local fov = 46
					local d = math.min(far(fov, high, (3 + wide) / 0.8), 15)
					return S + V(-0.5, 1.2, d), S + V(0.2, 0.5 * high + 1.6 * ramp(0.5, 1.2, t), 0), fov, 0.5
				end)
			end },
			{ 0.18, function()
				sfx("WingCrystal", { Volume = 0.45 })
			end },
			{ 0.5, function()
				sfx("LaunchWhoosh", { Volume = 0.35, Pitch = 0.8 })
			end },
		}, function(t: number)
			h.lift(if calm then 0 else up(t))
		end
	end

	-- which of them it is ------------------------------------------------------------------------------------------------------
	local every: ((number) -> ())? = nil -- what the part that runs does each frame
	function G.Wind(away: { number }, extra: number): { { any } }
		local n = if extra > 0 or calm then 1 else choose("Wind", #WIND, function()
			return true
		end)
		local list, fn = WIND[n](away)
		every = fn
		return list
	end
	function G.Button(): Vector2?
		return button
	end
	local function fresh() -- a new part: nothing of the last one goes on
		h.lift(0)
		h.gaze(nil)
		every, acting, hips = nil, nil, ZERO
		table.clear(path)
		before = table.clone(caught)
		for _, p in held do
			p:Destroy()
		end
		table.clear(held)
	end
	function G.Greet(best: boolean): { { any } }?
		fresh()
		table.clear(blown)
		aside()
		if not was then
			sunrise(0, 0)
		end
		if not pet then
			return nil
		end
		local n = choose("Greet", #GREET, function(k)
			if k == 1 then
				return Takes.Seen.End ~= nil and Takes.Seen.End ~= "hug"
			elseif k == 2 then
				return eyes.Y + level <= 5.2 and half <= 1.6 -- a bigger head hides his
			elseif k == 3 then
				return true
			end
			return tall <= 8.5 and long <= 8.5
		end)
		local list, fn = GREET[n](best)
		every = fn
		return list
	end
	function G.Home(): { { any } }?
		fresh()
		local n = choose("Home", #HOME, function(k)
			return if k == 2 then pet ~= nil else k ~= 3 or tall <= 9 -- a taller one's head is out of the picture
		end)
		local list, fn = HOME[if n == 2 and not pet then 3 else n]()
		every = fn
		return list
	end

	-- every frame ---------------------------------------------------------------------------------------------------------------
	function G.Before(dt: number)
		if over then
			return
		end
		local t = now() + dt
		if acting then
			hips = BodyPose.React(acting, clock() + dt - actAt, actFrom, actOut, calm)
		end
		for s in blown do
			if not caught[s] then
				carried(s, t)
			end
		end
		for p, what in sees do
			if p.model.Parent then
				local fn = path[p]
				if fn then
					pvc.MoveRevealPet(p.model, set * fn(if calm then 9 else t), true) -- Reduced Motion: only where it ends
				end
				pvc.SetRevealLook(p.model, what())
			end
		end
	end
	function G.After(_: number)
		if over then
			return
		end
		if every then
			every(now())
		end
		if acting and hips ~= ZERO and free() then
			h.add.RootMove = (h.add.RootMove or ZERO) + hips
		end
		stepSun()
	end

	local function clear()
		over = true
		for _, d in made do
			d:Destroy()
		end
		for p in sees do
			p.hidden, p.fly = false, nil
		end
		if was then
			Lighting.GeographicLatitude = was.Latitude
			if was.Air then
				was.Air.Haze, was.Air.Glare = was.Haze, was.Glare
			end
			env.light(nil, 0)
		end
	end
	function G.Leave() -- the clouds are closed
		if not over then
			clear()
		end
	end
	function G.Stop() -- in the middle of it: another scene has taken over, or WakeReveal goes on with its own pictures
		if over then
			return
		end
		clear()
		h.stand(base)
		h.lift(0)
		for s in blown do
			h.drift[s] = { back = clock() - 10, up = clock() - 10, side = 0 }
			J.Form(s, 1)
		end
	end
	return G
end

return GreetWays
