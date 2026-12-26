--!nocheck
-- Cine/WorkshopFilm (2026-12-24, owner: "only cutscenes for when all 3 are upgraded by 1 level in the training ... Dont make this cutscene really
-- long"): the film in the middle of a training visit, at the player's own Workshop with the whole hub as the set. The Workshop is a gate of
-- wind: a ring of stones with two great wings on its shoulders. The whirl that fills it in the hub is drawn out to a string of bright wind
-- across the ring. The look the pen shows (WorldConfig.Train.Stages) comes apart into its pieces (tools/art/hub_portal.py).
-- All three upgrades have reached the next level: three quick beats, 5.7 to 5.9 s together: his wings grow, he is fast, he glides. Three
-- versions that take turns, so that no two in a row are alike:
--   1  he holds himself tight and his wings burst open over the lens in the grass; the lens turns after him and out of the depth he is back
--      already, on his heels; his shoes leave the lawn, he paddles and lies back in the air with his hands behind his head
--   2  he looks for his new wings and sneezes them open, which blows the lens away; wherever the lens whips he is already there, on the
--      fence, on the gate, nose to nose with it; beside a feather he sinks through the air, cross-legged, and blows it up once more
--   3  the gate beats its wings and his shadow grows over the lawn and the lens, and from straight above his wings are as wide as it was; on his
--      marks, and past the lens in slow motion; the gate's wind carries him out over the lawn, stretched out flat on it
-- The pen reaches its next look: a film of its own instead, 6.7 to 6.9 s, two that take turns from look to look:
--   Grow1  he looks down into the hole the new gate comes from; it breaks out under his feet and carries him up on its highest stone. Last picture
--          from the hub: the gate in all its size, he small on top
--   Grow2  he sits yawning on the old gate, one of its wings twitches like an ear; it wakes under him, shakes its old stones off and bucks, he
--          rides it with one arm up; it leaps over the lens. Last picture from the ground up along the new gate, his small face over its edge
-- WorkshopFilm.Play({ Levels, Look, Grow, Plot, Done }): Levels = { WingSize, TopSpeed, Glide } as they are now, Look and Grow = numbers of
-- WorldConfig.Train.Stages (Grow: the look it grows to, or nil). Cine/WorkshopBeat decides and calls it through FlightFilm.Run. Everything that
-- moves is worked out from the film's own second (film.T), so slow motion slows all of it and a skip lands in the right state. Space: the
-- middle of the Workshop's mat on the floor, -Z = the plaza, +X = his right hand.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local Client = script.Parent.Parent
local Flight = Client:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local LightingFx = require(Flight:WaitForChild("LightingFx"))
local Config = ReplicatedStorage:WaitForChild("Config")
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local WorkshopFilm = {}

local V = Vector3.new
local ZERO = Vector3.zero
local C = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local GOLD = C(255, 198, 76) -- the loose golden feathers
local TR = WorldConfig.Train
local lp = Players.LocalPlayer
local STAT = {
	WingSize = { Color = C(255, 200, 70), Grad = "Gold" },
	TopSpeed = { Color = C(188, 104, 255), Grad = { C(236, 200, 255), C(166, 74, 255) } }, -- as on its card (UI/TunnelUI)
	Glide = { Color = C(96, 214, 255), Grad = "Cyan" },
	Grow = { Color = C(255, 200, 70), Grad = "Gold" },
}

local SOIL = C(214, 196, 158) -- what a blow throws up

-- late sun, dusk, and the colour of a dream
local LATE = { ClockTime = 16.2, Brightness = 2.5, ExposureCompensation = -0.04, OutdoorAmbient = C(206, 160, 138), AtmosphereDecay = C(255, 172, 112) }
local DUSK = { ClockTime = 16.9, Brightness = 2.3, ExposureCompensation = 0, OutdoorAmbient = C(196, 172, 226), Ambient = C(120, 100, 150), AtmosphereDecay = C(236, 176, 255) }
local DREAM = { Tint = C(242, 234, 255), Contrast = 0.06, Saturation = 0.06, In = 1.2 }

local set -- the folder of the beat that is being built: all it makes is in it and goes with it
local gilt -- in it the golden feathers, under one light of their own: without it the shade turns gold to olive
local lens, lensShot, star = V(0, 500, 0), 0, V(0, 3, 0) -- where the lens is, in S, and he: things that fly keep clear of both

------------------------------------------------------------------------------------------------ curves

local function R(t, a, b)
	return math.clamp((t - a) / (b - a), 0, 1)
end
local function E(t, a, b) -- soft at both ends
	local u = R(t, a, b)
	return u * u * (3 - 2 * u)
end
local function O(t, a, b) -- fast, then slow
	local u = 1 - R(t, a, b)
	return 1 - u * u * u
end
local function bump(t, a, up, down) -- up in `up` s from second a, back in `down` s
	return if t < a + up then E(t, a, a + up) else 1 - E(t, a + up, a + up + down)
end
local function dying(t, a, fade) -- 1 at second a, then gone at `fade` a second
	return if t < a then 0 else math.exp(-fade * (t - a))
end
local function rnd(i, k) -- 0..1, the same every time: a piece's own drift, spin or delay
	return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1
end
------------------------------------------------------------------------------------------------ poses

local D = math.rad(1)
local function P(t)
	local out = {}
	for k, v in t do
		out[k] = if k == "RootDrop" then v else v * D
	end
	return out
end
local POSE = {
	-- Wing Size: waiting; what is that on the lawn; held tight, and thrown open; and up at the lens over him
	wsWait = P({ Root = V(0, 4, 0), Waist = V(2, 0, 3), Neck = V(6, -14, -5), LArm = V(8, 0, -14), RArm = V(-18, 0, 44), LElbow = V(18, 0, 0), RElbow = V(96, 0, 0), LLeg = V(2, 0, -5), RLeg = V(12, 0, 9), LKnee = V(-2, 0, 0), RKnee = V(-22, 0, 0) }),
	wsWhat = P({ Root = V(-9, 0, 0), RootDrop = V(0.05, 0, 0), Waist = V(-20, 6, 0), Neck = V(-14, -6, 7), LArm = V(-16, 0, -34), RArm = V(-10, 0, 38), LElbow = V(30, 0, 0), RElbow = V(26, 0, 0), LLeg = V(22, 0, -8), RLeg = V(4, 0, 8), LKnee = V(-24, 0, 0), RKnee = V(-14, 0, 0) }),
	wsTight = P({ Root = V(-10, 0, 0), RootDrop = V(0.3, 0, 0), Waist = V(-18, 0, 0), Neck = V(-8, 0, 0), LArm = V(-46, 0, -20), RArm = V(-46, 0, 20), LElbow = V(74, 0, 0), RElbow = V(74, 0, 0), LLeg = V(58, 0, -8), RLeg = V(52, 0, 8), LKnee = V(-86, 0, 0), RKnee = V(-80, 0, 0) }),
	wsOpen = P({ Root = V(-20, 0, 0), Waist = V(-6, 0, 0), Neck = V(-14, 0, 0), LArm = V(-10, 0, -112), RArm = V(-10, 0, 112), LElbow = V(10, 0, 0), RElbow = V(10, 0, 0), LLeg = V(-14, 0, -14), RLeg = V(8, 0, 14), LKnee = V(-22, 0, 0), RKnee = V(-46, 0, 0) }),
	wsSky = P({ Root = V(46, 0, 0), Waist = V(16, 0, 0), Neck = V(20, 0, 0), LArm = V(8, 0, -100), RArm = V(8, 0, 100), LElbow = V(10, 0, 0), RElbow = V(10, 0, 0), LLeg = V(6, 0, -20), RLeg = V(-6, 0, 18), LKnee = V(-10, 0, 0), RKnee = V(-34, 0, 0) }),
	-- Top Speed: on his marks; the push; two long strides; on his heels, side on, and the sway after it
	tsSet = P({ Root = V(-34, 0, 0), RootDrop = V(0.4, 0, 0), Waist = V(-26, 0, 0), Neck = V(52, 0, 0), LArm = V(72, 0, -12), RArm = V(72, 0, 12), LElbow = V(6, 0, 0), RElbow = V(6, 0, 0), LLeg = V(98, 0, -6), RLeg = V(38, 0, 6), LKnee = V(-104, 0, 0), RKnee = V(-86, 0, 0) }),
	tsGo = P({ Root = V(-36, 0, 0), RootDrop = V(0.12, 0, 0), Waist = V(-12, 10, 0), Neck = V(40, -8, 0), LArm = V(-66, 0, -12), RArm = V(56, 0, 10), LElbow = V(70, 0, 0), RElbow = V(50, 0, 0), LLeg = V(92, 0, -4), RLeg = V(-30, 0, 4), LKnee = V(-78, 0, 0), RKnee = V(-8, 0, 0) }),
	tsDash = P({ Root = V(-24, 0, 0), Waist = V(-8, 14, 0), Neck = V(28, -12, 0), LArm = V(-72, 0, -14), RArm = V(60, 0, 8), LElbow = V(78, 0, 0), RElbow = V(50, 0, 0), LLeg = V(86, 0, -4), RLeg = V(-46, 0, 4), LKnee = V(-34, 0, 0), RKnee = V(-44, 0, 0) }),
	tsDash2 = P({ Root = V(-24, 0, 0), Waist = V(-8, -14, 0), Neck = V(28, 12, 0), LArm = V(60, 0, -8), RArm = V(-72, 0, 14), LElbow = V(50, 0, 0), RElbow = V(78, 0, 0), LLeg = V(-46, 0, -4), RLeg = V(86, 0, 4), LKnee = V(-44, 0, 0), RKnee = V(-34, 0, 0) }),
	tsSkid = P({ Root = V(0, 0, 34), Waist = V(-6, -16, 6), Neck = V(-2, -52, -10), LArm = V(14, 0, -104), RArm = V(30, 0, 62), LElbow = V(20, 0, 0), RElbow = V(34, 0, 0), LLeg = V(44, 0, 4), RLeg = V(16, 0, 26), LKnee = V(-70, 0, 0), RKnee = V(-10, 0, 0) }),
	tsSway = P({ Root = V(6, 0, -5), Waist = V(8, 0, -4), Neck = V(4, 0, 6), LArm = V(8, 0, -58), RArm = V(8, 0, 74), LElbow = V(24, 0, 0), RElbow = V(24, 0, 0), LLeg = V(4, 0, -12), RLeg = V(-6, 0, 12), LKnee = V(-10, 0, 0), RKnee = V(-6, 0, 0) }),
	-- Glide: up on his toes; he paddles; where is the lawn; oh, this is nice; laid on the air; and on his back in it, hands behind his head, his
	-- legs crossed, his foot beating time
	glToes = P({ Root = V(5, 0, 0), Waist = V(8, 0, 0), Neck = V(-24, 0, 0), LArm = V(12, 0, -46), RArm = V(12, 0, 46), LElbow = V(34, 0, 0), RElbow = V(34, 0, 0), LLeg = V(6, 0, -5), RLeg = V(-8, 0, 5), LKnee = V(-8, 0, 0), RKnee = V(-14, 0, 0) }),
	glPaddle = P({ Root = V(7, 0, 0), Waist = V(6, 10, 0), Neck = V(-16, -8, 6), LArm = V(70, 0, -30), RArm = V(6, 0, 70), LElbow = V(44, 0, 0), RElbow = V(30, 0, 0), LLeg = V(60, 0, -8), RLeg = V(-26, 0, 8), LKnee = V(-66, 0, 0), RKnee = V(-42, 0, 0) }),
	glPaddle2 = P({ Root = V(7, 0, 0), Waist = V(6, -10, 0), Neck = V(-16, 8, -6), LArm = V(6, 0, -70), RArm = V(70, 0, 30), LElbow = V(30, 0, 0), RElbow = V(44, 0, 0), LLeg = V(-26, 0, -8), RLeg = V(60, 0, 8), LKnee = V(-42, 0, 0), RKnee = V(-66, 0, 0) }),
	glOops = P({ Root = V(-6, 0, 0), Waist = V(-16, 0, 0), Neck = V(-30, 6, 0), LArm = V(22, 0, -88), RArm = V(22, 0, 88), LElbow = V(30, 0, 0), RElbow = V(30, 0, 0), LLeg = V(38, 0, -10), RLeg = V(14, 0, 10), LKnee = V(-62, 0, 0), RKnee = V(-34, 0, 0) }),
	glEase = P({ Root = V(12, 0, 0), Waist = V(8, 0, 0), Neck = V(4, -4, 9), LArm = V(-2, 0, -60), RArm = V(-2, 0, 60), LElbow = V(16, 0, 0), RElbow = V(16, 0, 0), LLeg = V(16, 0, -7), RLeg = V(2, 0, 8), LKnee = V(-32, 0, 0), RKnee = V(-16, 0, 0) }),
	glWide = P({ Root = V(-34, 0, 0), Waist = V(10, 0, 0), Neck = V(34, 0, 0), LArm = V(6, 0, -98), RArm = V(6, 0, 98), LElbow = V(6, 0, 0), RElbow = V(6, 0, 0), LLeg = V(-10, 0, -8), RLeg = V(-4, 0, 9), LKnee = V(-14, 0, 0), RKnee = V(-30, 0, 0) }),
	glLie = P({ Root = V(64, 0, 0), Waist = V(-6, 0, 0), Neck = V(-28, -34, 0), LArm = V(158, 0, -52), RArm = V(158, 0, 52), LElbow = V(116, 0, 0), RElbow = V(116, 0, 0), LLeg = V(12, 0, 3), RLeg = V(46, 0, -12), LKnee = V(-30, 0, 0), RKnee = V(-70, 0, 0) }),
	glLie2 = P({ Root = V(64, 0, 0), Waist = V(-6, 0, 0), Neck = V(-26, -42, -6), LArm = V(158, 0, -52), RArm = V(158, 0, 52), LElbow = V(116, 0, 0), RElbow = V(116, 0, 0), LLeg = V(12, 0, 3), RLeg = V(48, 0, -12), LKnee = V(-30, 0, 0), RKnee = V(-44, 0, 0) }),
	-- A new look out of the lawn: he bends over the hole; his head on one side; the lawn gives way; on one leg, on the other; off his feet; all
	-- fours; a look over the edge; and yes
	gwPeer = P({ Root = V(-6, 0, 0), Waist = V(-46, 0, 0), Neck = V(-6, 0, 0), LArm = V(58, 0, -14), RArm = V(58, 0, 14), LElbow = V(12, 0, 0), RElbow = V(12, 0, 0), LLeg = V(16, 0, -9), RLeg = V(16, 0, 9), LKnee = V(-26, 0, 0), RKnee = V(-26, 0, 0) }),
	gwTilt = P({ Root = V(-6, 0, 0), Waist = V(-50, 0, 6), Neck = V(-2, 12, 20), LArm = V(58, 0, -14), RArm = V(64, 0, 18), LElbow = V(12, 0, 0), RElbow = V(20, 0, 0), LLeg = V(16, 0, -9), RLeg = V(20, 0, 9), LKnee = V(-26, 0, 0), RKnee = V(-34, 0, 0) }),
	gwOh = P({ Root = V(-2, 0, 0), Waist = V(-34, 0, 0), Neck = V(-14, 0, -4), LArm = V(44, 0, -84), RArm = V(44, 0, 84), LElbow = V(38, 0, 0), RElbow = V(38, 0, 0), LLeg = V(22, 0, -16), RLeg = V(22, 0, 16), LKnee = V(-44, 0, 0), RKnee = V(-44, 0, 0) }),
	gwWob = P({ Root = V(-4, 0, 14), Waist = V(-8, 0, -20), Neck = V(-14, 0, -10), LArm = V(24, 0, -128), RArm = V(12, 0, 58), LElbow = V(12, 0, 0), RElbow = V(26, 0, 0), LLeg = V(52, 0, -18), RLeg = V(4, 0, -12), LKnee = V(-74, 0, 0), RKnee = V(-14, 0, 0) }),
	gwWob2 = P({ Root = V(4, 0, -14), Waist = V(6, 0, 20), Neck = V(-16, 0, 10), LArm = V(12, 0, -58), RArm = V(24, 0, 128), LElbow = V(26, 0, 0), RElbow = V(12, 0, 0), LLeg = V(4, 0, 12), RLeg = V(52, 0, 18), LKnee = V(-14, 0, 0), RKnee = V(-74, 0, 0) }),
	gwHop = P({ Root = V(6, 0, 0), Waist = V(-10, 0, 0), Neck = V(-16, 0, 0), LArm = V(28, 0, -146), RArm = V(28, 0, 146), LElbow = V(16, 0, 0), RElbow = V(16, 0, 0), LLeg = V(38, 0, -30), RLeg = V(38, 0, 30), LKnee = V(-70, 0, 0), RKnee = V(-70, 0, 0) }),
	gwFours = P({ Root = V(-14, 0, 0), RootDrop = V(0.5, 0, 0), Waist = V(-34, 0, 0), Neck = V(34, 0, 0), LArm = V(70, 0, -18), RArm = V(70, 0, 18), LElbow = V(8, 0, 0), RElbow = V(8, 0, 0), LLeg = V(84, 0, -24), RLeg = V(84, 0, 24), LKnee = V(-104, 0, 0), RKnee = V(-104, 0, 0) }),
	gwLeft = P({ Waist = V(-10, 24, 0), Neck = V(-16, 46, 0), LArm = V(10, 0, -56), RArm = V(10, 0, 40), LElbow = V(24, 0, 0), RElbow = V(40, 0, 0), LLeg = V(12, 0, -10), RLeg = V(4, 0, 10), LKnee = V(-22, 0, 0), RKnee = V(-14, 0, 0) }),
	gwYes = P({ Root = V(3, 0, 0), Waist = V(6, 0, 0), Neck = V(12, 0, 6), LArm = V(48, 0, -62), RArm = V(48, 0, 62), LElbow = V(108, 0, 0), RElbow = V(108, 0, 0), LLeg = V(10, 0, -14), RLeg = V(10, 0, 14), LKnee = V(-26, 0, 0), RKnee = V(-26, 0, 0) }),
	-- Wing Size, the sneeze: where are they, under his right arm; no idea; ah; choo; oh; and look at that
	wzRight = P({ Root = V(0, -12, 0), Waist = V(-8, -26, 0), Neck = V(-12, -38, 0), LArm = V(-16, 0, -26), RArm = V(-6, 0, 118), LElbow = V(30, 0, 0), RElbow = V(64, 0, 0), LLeg = V(-4, 0, -8), RLeg = V(10, 0, 8), LKnee = V(-8, 0, 0), RKnee = V(-22, 0, 0) }),
	wzWhere = P({ Waist = V(-4, 0, 0), Neck = V(4, 0, 12), LArm = V(22, 0, -36), RArm = V(22, 0, 36), LElbow = V(82, 0, 0), RElbow = V(82, 0, 0), LLeg = V(2, 0, -8), RLeg = V(2, 0, 8), LKnee = V(-6, 0, 0), RKnee = V(-6, 0, 0) }),
	wzAh = P({ Root = V(6, 0, 0), Waist = V(14, 0, 0), Neck = V(22, 0, 0), LArm = V(24, 0, -44), RArm = V(66, 0, -14), LElbow = V(80, 0, 0), RElbow = V(110, 0, 0), LLeg = V(4, 0, -9), RLeg = V(-8, 0, 9), LKnee = V(-14, 0, 0), RKnee = V(-6, 0, 0) }),
	wzChoo = P({ Root = V(-16, 0, 0), RootDrop = V(0.12, 0, 0), Waist = V(-44, 0, 0), Neck = V(-22, 0, 0), LArm = V(-64, 0, -36), RArm = V(-64, 0, 36), LElbow = V(12, 0, 0), RElbow = V(12, 0, 0), LLeg = V(32, 0, -10), RLeg = V(20, 0, 10), LKnee = V(-44, 0, 0), RKnee = V(-34, 0, 0) }),
	wzOh = P({ Root = V(8, 0, 0), Waist = V(6, 0, 0), Neck = V(6, 0, 0), LArm = V(26, 0, -84), RArm = V(26, 0, 84), LElbow = V(36, 0, 0), RElbow = V(36, 0, 0), LLeg = V(46, 0, -14), RLeg = V(20, 0, 14), LKnee = V(-74, 0, 0), RKnee = V(-50, 0, 0) }),
	wzMine = P({ Root = V(4, 8, 0), Waist = V(8, 12, 0), Neck = V(24, 38, 0), LArm = V(30, 0, -100), RArm = V(12, 0, 62), LElbow = V(20, 0, 0), RElbow = V(34, 0, 0), LLeg = V(10, 0, -9), RLeg = V(24, 0, 9), LKnee = V(-20, 0, 0), RKnee = V(-52, 0, 0) }),
	-- Top Speed, there already: leaning on the fence, his legs crossed, waving; on the gate, his chin in his hands, his feet swinging; and
	-- bent over with his hands behind him, nose to nose
	wyWave = P({ Root = V(0, 0, -14), Waist = V(3, 0, 8), Neck = V(2, 0, 10), LArm = V(16, 0, -132), RArm = V(-8, 0, 46), LElbow = V(20, 0, -24), RElbow = V(8, 0, 0), LLeg = V(16, 0, 18), RLeg = V(0, 0, 11), LKnee = V(-30, 0, 0) }),
	wyWave2 = P({ Root = V(0, 0, -14), Waist = V(3, 0, 8), Neck = V(2, 0, 4), LArm = V(16, 0, -156), RArm = V(-8, 0, 46), LElbow = V(20, 0, 30), RElbow = V(8, 0, 0), LLeg = V(16, 0, 18), RLeg = V(0, 0, 11), LKnee = V(-30, 0, 0) }),
	wySit = P({ Root = V(-4, 0, 0), Waist = V(-24, 0, 0), Neck = V(6, 0, 8), LArm = V(46, 0, 6), RArm = V(46, 0, -6), LElbow = V(124, 0, 0), RElbow = V(124, 0, 0), LLeg = V(86, 0, -10), RLeg = V(86, 0, 10), LKnee = V(-50, 0, 0), RKnee = V(-100, 0, 0) }),
	wySit2 = P({ Root = V(-4, 0, 0), Waist = V(-24, 0, 0), Neck = V(6, 0, -8), LArm = V(46, 0, 6), RArm = V(46, 0, -6), LElbow = V(124, 0, 0), RElbow = V(124, 0, 0), LLeg = V(86, 0, -10), RLeg = V(86, 0, 10), LKnee = V(-100, 0, 0), RKnee = V(-50, 0, 0) }),
	wyNose = P({ Root = V(-12, 0, 0), Waist = V(-28, 0, 0), Neck = V(32, 0, 12), LArm = V(-46, 0, -4), RArm = V(-46, 0, 4), LElbow = V(10, 0, 30), RElbow = V(10, 0, -30), LLeg = V(26, 0, -7), RLeg = V(22, 0, 7), LKnee = V(-14, 0, 0), RKnee = V(-10, 0, 0) }),
	wyNose2 = P({ Root = V(-12, 0, 0), Waist = V(-28, 0, 0), Neck = V(32, 0, -12), LArm = V(-46, 0, -4), RArm = V(-46, 0, 4), LElbow = V(10, 0, 30), RElbow = V(10, 0, -30), LLeg = V(26, 0, -7), RLeg = V(22, 0, 7), LKnee = V(-14, 0, 0), RKnee = V(-10, 0, 0) }),
	-- Glide, with the feather: cross-legged in the air, it is beside him; a deep breath; he blows; there it goes; and down
	lvLook = P({ Root = V(4, 0, 0), RootDrop = V(1.35, 0, 0), Waist = V(-6, -14, -4), Neck = V(-10, -48, 0), LArm = V(16, 0, -50), RArm = V(16, 0, 50), LElbow = V(16, 0, 0), RElbow = V(16, 0, 0), LLeg = V(143, 22, -78), RLeg = V(153, -27, 83), LKnee = V(-149, 0, 0), RKnee = V(-123, 0, 0) }),
	lvIn = P({ Root = V(8, 0, 0), RootDrop = V(1.35, 0, 0), Waist = V(12, -18, 0), Neck = V(6, -40, 0), LArm = V(4, 0, -58), RArm = V(4, 0, 58), LElbow = V(44, 0, 0), RElbow = V(44, 0, 0), LLeg = V(143, 22, -78), RLeg = V(153, -27, 83), LKnee = V(-149, 0, 0), RKnee = V(-123, 0, 0) }),
	lvBlow = P({ Root = V(-2, 0, -6), RootDrop = V(1.35, 0, 0), Waist = V(-24, -26, -8), Neck = V(2, -38, 0), LArm = V(20, 0, -62), RArm = V(-26, 0, 44), LElbow = V(20, 0, 0), RElbow = V(20, 0, 0), LLeg = V(143, 22, -78), RLeg = V(153, -27, 83), LKnee = V(-149, 0, 0), RKnee = V(-123, 0, 0) }),
	lvUp = P({ Root = V(6, 0, 0), RootDrop = V(1.35, 0, 0), Waist = V(4, -14, 0), Neck = V(20, -36, 8), LArm = V(16, 0, -50), RArm = V(16, 0, 50), LElbow = V(16, 0, 0), RElbow = V(16, 0, 0), LLeg = V(143, 22, -78), RLeg = V(153, -27, 83), LKnee = V(-149, 0, 0), RKnee = V(-123, 0, 0) }),
	lvDown = P({ Root = V(4, 0, 0), RootDrop = V(1.35, 0, 0), Waist = V(-6, -4, 0), Neck = V(6, -8, 10), LArm = V(28, 0, -24), RArm = V(28, 0, 24), LElbow = V(30, 0, 0), RElbow = V(30, 0, 0), LLeg = V(143, 22, -78), RLeg = V(153, -27, 83), LKnee = V(-149, 0, 0), RKnee = V(-123, 0, 0) }),
	-- A new look that wakes under him: sitting on the old gate, a yawn; a stretch; was that its ear; hm; he holds fast; shaken from side to side; it bucks; he has
	-- the hang of it, one arm in the air; and flat on his belly, down over the edge
	grYawn = P({ Root = V(4, 0, -4), Waist = V(8, 0, -6), Neck = V(10, 0, -4), LArm = V(40, 0, -70), RArm = V(14, 0, 152), LElbow = V(120, 0, 0), RElbow = V(14, 0, 0), LLeg = V(88, 0, -10), RLeg = V(86, 0, 10), LKnee = V(-52, 0, 0), RKnee = V(-70, 0, 0) }),
	grStretch = P({ Root = V(4, 0, 0), Waist = V(8, 0, -4), Neck = V(8, 0, -6), LArm = V(10, 0, -138), RArm = V(10, 0, 138), LElbow = V(6, 0, 0), RElbow = V(6, 0, 0), LLeg = V(92, 0, -14), RLeg = V(92, 0, 14), LKnee = V(-22, 0, 0), RKnee = V(-30, 0, 0) }),
	grEar = P({ Root = V(0, 6, 0), Waist = V(-4, 12, 4), Neck = V(-10, 30, 0), LArm = V(6, 0, -64), RArm = V(-10, 0, 28), LElbow = V(40, 0, 0), RElbow = V(10, 0, 0), LLeg = V(84, 0, -8), RLeg = V(84, 0, 8), LKnee = V(-76, 0, 0), RKnee = V(-70, 0, 0) }),
	grHm = P({ Root = V(-4, 0, 0), Waist = V(-14, 4, 0), Neck = V(-24, 8, 10), LArm = V(30, 0, -20), RArm = V(30, 0, 20), LElbow = V(30, 0, 0), RElbow = V(30, 0, 0), LLeg = V(80, 0, -26), RLeg = V(80, 0, 26), LKnee = V(-70, 0, 0), RKnee = V(-78, 0, 0) }),
	grGrip = P({ Root = V(-6, 0, 0), Waist = V(-22, 0, 0), Neck = V(-8, -6, 0), LArm = V(30, 0, 14), RArm = V(30, 0, -14), LElbow = V(6, 0, 0), RElbow = V(6, 0, 0), LLeg = V(78, 0, -34), RLeg = V(78, 0, 34), LKnee = V(-100, 0, 0), RKnee = V(-100, 0, 0) }),
	grShake = P({ Root = V(-8, 0, 26), Waist = V(-16, 0, 12), Neck = V(10, 0, 10), LArm = V(52, 0, 18), RArm = V(56, 0, -6), LElbow = V(10, 0, 0), RElbow = V(10, 0, 0), LLeg = V(60, 0, -40), RLeg = V(52, 0, 66), LKnee = V(-80, 0, 0), RKnee = V(-30, 0, 0) }),
	grShake2 = P({ Root = V(-8, 0, -26), Waist = V(-16, 0, -12), Neck = V(10, 0, -10), LArm = V(56, 0, 6), RArm = V(52, 0, -18), LElbow = V(10, 0, 0), RElbow = V(10, 0, 0), LLeg = V(52, 0, -66), RLeg = V(60, 0, 40), LKnee = V(-30, 0, 0), RKnee = V(-80, 0, 0) }),
	grFly = P({ Root = V(12, 0, 10), Waist = V(8, 0, 0), Neck = V(4, 0, -6), LArm = V(22, 0, -124), RArm = V(22, 0, 98), LElbow = V(22, 0, 0), RElbow = V(30, 0, 0), LLeg = V(62, 0, -48), RLeg = V(34, 0, 44), LKnee = V(-44, 0, 0), RKnee = V(-72, 0, 0) }),
	grBuck = P({ Root = V(-20, 0, 0), Waist = V(-24, 0, 0), Neck = V(34, 0, 0), LArm = V(66, 0, 12), RArm = V(66, 0, -12), LElbow = V(8, 0, 0), RElbow = V(8, 0, 0), LLeg = V(56, 0, -56), RLeg = V(56, 0, 56), LKnee = V(-64, 0, 0), RKnee = V(-64, 0, 0) }),
	grRide = P({ Root = V(12, 0, 6), Waist = V(8, 0, -8), Neck = V(4, 0, 8), LArm = V(44, 0, 10), RArm = V(18, 0, 152), LElbow = V(14, 0, 0), RElbow = V(16, 0, 0), LLeg = V(82, 0, -50), RLeg = V(82, 0, 50), LKnee = V(-34, 0, 0), RKnee = V(-34, 0, 0) }),
	grRide2 = P({ Root = V(-10, 0, -8), Waist = V(-10, 0, 8), Neck = V(16, 0, -8), LArm = V(54, 0, 10), RArm = V(18, 0, 116), LElbow = V(10, 0, 0), RElbow = V(70, 0, 0), LLeg = V(60, 0, -52), RLeg = V(60, 0, 52), LKnee = V(-90, 0, 0), RKnee = V(-90, 0, 0) }),
	grOver = P({ Root = V(-86, 0, 0), Waist = V(-10, 0, 0), Neck = V(6, 0, 0), LArm = V(104, 0, -26), RArm = V(104, 0, 26), LElbow = V(30, 0, 0), RElbow = V(30, 0, 0), LLeg = V(4, 0, -10), RLeg = V(0, 0, 10), LKnee = V(-20, 0, 0), RKnee = V(-60, 0, 0) }),
	grOver2 = P({ Root = V(-86, 0, 0), Waist = V(-10, 0, 0), Neck = V(12, 0, 16), LArm = V(104, 0, -26), RArm = V(140, 0, 34), LElbow = V(30, 0, 0), RElbow = V(50, 0, 0), LLeg = V(4, 0, -10), RLeg = V(0, 0, 10), LKnee = V(-60, 0, 0), RKnee = V(-20, 0, 0) }),
	grPat = P({ Root = V(-86, 0, 0), Waist = V(-14, 0, 0), Neck = V(6, 0, 10), LArm = V(104, 0, -26), RArm = V(78, 0, 2), LElbow = V(30, 0, 0), RElbow = V(4, 0, 0), LLeg = V(4, 0, -10), RLeg = V(0, 0, 10), LKnee = V(-60, 0, 0), RKnee = V(-20, 0, 0) }),
}
for name, p in POSE do
	BodyPose.POSES[name] = p
end

-- the pose at second t of a list { { at, name, seconds to get there }, ... }, and how far it moves his hips; a name may be one of
-- BodyPose's reactions, which goes on by itself until the next
local mixed, from, key, shift = {}, {}, nil, {}
local function poseAt(list, t, rig, calm)
	local i = 1
	while list[i + 1] and t >= list[i + 1][1] do
		i += 1
	end
	local k = list[i]
	if key ~= k then
		key, from = k, if i == 1 then BodyPose.Get(k[2], rig) else table.clone(mixed)
	end
	if BodyPose.REACTIONS[k[2]] then
		return mixed, BodyPose.React(k[2], t - k[1], from, mixed, calm)
	end
	return BodyPose.Mix(from, BodyPose.Get(k[2], rig), E(t, k[1], k[1] + (k[3] or 0.2)), mixed), nil
end

------------------------------------------------------------------------------------------------ the gate

local BAR = 14 -- the string's pieces while it bends
local SAG, THICK = 0.3, 0.5 -- as it hangs in the model: its middle under its ends, studs, and how thick it is

local function still(p)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	return p
end

local function part(name, size, color, shape, material)
	local p = still(Instance.new("Part"))
	p.Name = name
	p.Size, p.Color, p.Material, p.CastShadow = size, color, material or Enum.Material.Neon, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	if shape then
		p.Shape = shape
	end
	return p
end

local function propOf(k)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local props = assets and assets:FindFirstChild("Props")
	return props and props:FindFirstChild(TR.Stages[k].Look .. "Film")
end

-- the Workshop in look k, in pieces, standing at S. What a film sets before Draw:
--   Up (studs the ring stands over its place), Splay (radians the wings tip apart), Beat (radians they swing round
--   their joints on the ring: + toward the plaza), Fan (their great feathers: 0 folded up, 1 as built), Bend (how far the string's middle is
--   pulled), Open (how much of the string is there, from the ring in), Loose (0..1: its stones and wings float apart), Free (the same for the
--   string), Jolt (studs of shaking), Heat (0..1: the string and the light round the opening toward white), Lamp (the light at the string), Whirl (how wide the wind fills the ring: 1 as
--   it does in the hub, 0 not at all), Turn (radians the whirl has turned), Lean (the whole gate turned about its foot), Ears ({ [-1], [1] }:
--   Splay for one wing alone), Tuck (radians its lower pair is still laid back behind the ring; only the last two looks have one)
local function rest(m) -- as it stands in the hub
	m.Up, m.Splay, m.Beat, m.Fan, m.Bend, m.Open, m.Loose, m.Free = 0, 0, 0, 1, ZERO, 1, 0, 0
	m.Jolt, m.Heat, m.Lamp, m.Whirl, m.Turn, m.Lean, m.Ears, m.Tuck = 0, 0, 0, 0, 0, CFrame.identity, { [-1] = 0, [1] = 0 }, 0
end
local function pieces(k, S, into)
	local src, stage = propOf(k), TR.Stages[k]
	local prefix = #stage.Look + 5
	local ring, joint, low = src:GetAttribute("Ring"), src:GetAttribute("Hinge"), src:GetAttribute("LowHinge")
	local m = { Bar = stage.Bar, Hidden = false }
	rest(m)
	local parts, now, kit = {}, {}, {}
	local function add(p, piece)
		p.Parent = into or set
		table.insert(parts, p)
		piece.N = #parts
		now[#parts] = CFrame.identity
		return piece
	end
	local glow, rim, whirl = src[stage.Look .. "FilmGlow"].Color, nil, nil
	m.Tie = math.sqrt(ring.Y ^ 2 - (stage.Bar - ring.X) ^ 2) - 0.1 -- from the string's middle to its ends on the ring
	m.Wide, m.Top = joint.X * 2, ring.X + src:GetAttribute("Outer")
	m.Crown = 0 -- the top of the ring's highest stone, where he can stand
	for i, p in src:GetChildren() do
		if p:IsA("BasePart") then
			local name = string.sub(p.Name, prefix)
			local left, kind = string.match(name, "^([LR])(%u%a+)")
			local side = if left == "R" then 1 elseif left == "L" then -1 else 0
			local at = if kind == "Low" then low elseif kind == "Cap" or kind == "Quill" then joint else Vector2.zero
			local piece = add(still(p:Clone()), { Kind = kind or string.match(name, "^%a+") or "Mat", Side = side, Rest = p.CFrame * CFrame.new(-side * at.X, -at.Y, 0), Id = i })
			if kind == "Quill" then
				piece.Root = V(side * p:GetAttribute("RootX"), p:GetAttribute("RootY"), 0)
				piece.Fold = side * math.rad(90 - p:GetAttribute("Turn"))
			elseif piece.Kind == "Stone" then
				piece.Out = V(p.Position.X, p.Position.Y - ring.X, 0).Unit
				m.Crown = if math.abs(p.Position.X) < p.Size.X / 2 + 0.3 then math.max(m.Crown, p.Position.Y + p.Size.Y / 2) else m.Crown
			end
			if piece.Kind == "Glow" then
				rim = piece
			elseif piece.Kind == "Swirl" then
				whirl, piece.Size = piece, p.Size
			else
				table.insert(kit, piece)
			end
		end
	end
	local bar = {}
	for i = 1, BAR do
		bar[i] = add(part("String", V(1, THICK, THICK), glow, Enum.PartType.Cylinder), { Id = 40 + i })
	end
	local lamp = Instance.new("PointLight")
	lamp.Range, lamp.Shadows, lamp.Brightness = 22, false, 0
	local held = add(part("Lamp", V(0.2, 0.2, 0.2), WHITE), { Id = 0 })
	parts[held.N].Transparency = 1
	lamp.Parent = parts[held.N]
	m.Parts = parts

	-- a piece that floats: its own way out and its own slow turn
	local function drift(cf, id, w, side, out)
		if w <= 0 then
			return cf
		end
		if side then -- a wing leans away from him, or a tall one would stand in the picture
			return (cf + V(side * 1.2, 1 + 1.6 * rnd(id, 2), 1.5 * rnd(id, 3)) * w) * CFrame.Angles(0.3 * (rnd(id, 4) - 0.3) * w, 0.5 * (rnd(id, 5) - 0.5) * w, -side * (0.16 + 0.12 * rnd(id, 6)) * w)
		elseif out then -- the ring opens like a flower
			return (cf + (out * (1.1 + 0.9 * rnd(id, 1)) + V(0, 0.7 + 0.6 * rnd(id, 2), 1.8 * (rnd(id, 3) - 0.5))) * w) * CFrame.Angles((rnd(id, 4) - 0.5) * 0.7 * w, (rnd(id, 5) - 0.5) * 0.9 * w, (rnd(id, 6) - 0.5) * 0.7 * w)
		end
		local way = V((rnd(id, 1) - 0.5) * 4.4, 0.5 + 3.2 * rnd(id, 2), (rnd(id, 3) - 0.5) * 4)
		return (cf + way * w) * CFrame.Angles((rnd(id, 4) - 0.5) * 1.5 * w, (rnd(id, 5) - 0.5) * 1.8 * w, (rnd(id, 6) - 0.5) * 1.5 * w)
	end
	local base, under = {}, {}
	function m.Draw(clock)
		local j = m.Jolt
		local shake = if j > 0.004 then V(math.noise(clock * 23, 1.5) * j, math.abs(math.noise(clock * 29, 2.5)) * j, math.noise(clock * 26, 3.5) * j) else ZERO
		local mat, body = CFrame.new(shake * 0.4 + V(0, math.min(m.Up, 0), 0)), CFrame.new(V(0, m.Up, 0) + shake) * m.Lean
		local hot = glow:Lerp(WHITE, math.clamp(m.Heat, 0, 1))
		for _, s in { -1, 1 } do
			local swing = CFrame.Angles(0, 0, -s * (m.Splay + m.Ears[s])) * CFrame.Angles(0, s * m.Beat, 0)
			base[s] = drift(body * CFrame.new(s * joint.X, joint.Y, 0) * swing, 7 + s, m.Loose, s)
			under[s] = low and drift(body * CFrame.new(s * low.X, low.Y, 0) * swing * CFrame.Angles(0, -s * m.Tuck, 0), 11 + s, m.Loose, s)
		end
		for _, k in kit do
			local cf
			if k.Kind == "Mat" then
				cf = mat * k.Rest
			elseif k.Kind == "Stone" then
				cf = drift(body * k.Rest, k.Id, m.Loose, nil, k.Out)
			elseif k.Kind == "Plinth" then
				cf = drift(body * k.Rest, k.Id, m.Loose)
			elseif k.Root then
				cf = base[k.Side] * CFrame.new(k.Root) * CFrame.Angles(0, 0, k.Fold * (1 - m.Fan)) * CFrame.new(-k.Root) * k.Rest
			else
				cf = (if k.Kind == "Low" then under else base)[k.Side] * k.Rest
			end
			now[k.N] = S * cf
		end
		now[rim.N], now[whirl.N] = S * body * rim.Rest, S * body * whirl.Rest * CFrame.Angles(0, 0, m.Turn)
		parts[rim.N].Color, parts[rim.N].Transparency = hot, if m.Hidden or m.Loose > 0.02 then 1 else 0 -- the light goes out as the ring comes apart
		parts[whirl.N].Transparency = if m.Hidden or m.Whirl <= 0.02 then 1 else 0
		if m.Whirl > 0.02 then
			parts[whirl.N].Size = whirl.Size * V(m.Whirl, m.Whirl, 1)
		end
		-- the string, across the ring through its pulled middle
		local a, b = body * V(-m.Tie, stage.Bar, 0), body * V(m.Tie, stage.Bar, 0)
		local function at(u)
			local w = math.abs(2 * u - 1)
			return a:Lerp(b, u) + m.Bend * (1 - w ^ 1.5) - V(0, SAG * (1 - w * w), 0)
		end
		local p0 = at(0)
		for i, k in bar do
			local u = i / BAR
			local p1 = at(u)
			local mid, w = (p0 + p1) / 2, math.abs(2 * (i - 0.5) / BAR - 1)
			local heat = m.Heat
			local p = parts[k.N]
			local thick = THICK * (1 + 0.1 * math.min(heat, 1.4))
			p.Size = V((p1 - p0).Magnitude + 0.08, thick, thick)
			p.Color = glow:Lerp(WHITE, math.clamp(heat, 0, 1))
			p.Transparency = if 1 - w > m.Open or m.Hidden then 1 else 0
			local x = (p1 - p0).Unit
			local part = V((if i > BAR / 2 then 2.4 else -2.4) * m.Free * (1 - w), 0, 0) -- let go, it parts like a curtain: his face is behind it
			now[k.N] = S * drift(CFrame.fromMatrix(mid + part, x, x:Cross(Vector3.zAxis).Unit:Cross(x) * -1), k.Id, m.Free * w)
			p0 = p1
		end
		now[held.N] = S * CFrame.new(V(0, stage.Bar + m.Up + 0.4, -0.6) + m.Bend)
		lamp.Brightness = if m.Hidden then 0 else m.Lamp
		workspace:BulkMoveTo(parts, now, Enum.BulkMoveMode.FireCFrameChanged)
	end
	function m.Show(on)
		m.Hidden = not on
		for _, k in kit do
			parts[k.N].Transparency = if on then 0 else 1
		end
	end
	return m
end

------------------------------------------------------------------------------------------------ things that fly

-- n pieces, each placed from the second alone: place(i, t) -> CFrame in S, or nil while it is not there. None comes nearer to
-- the lens than `clear` studs and three times its size, nor (`open` studs) into the line from the lens to him: it slides round
local function flock(S, n, make, place, clear, open)
	local parts, now = {}, {}
	local away = S * CFrame.new(0, -90, 0)
	for i = 1, n do
		parts[i] = still(make(i))
		parts[i].CFrame, parts[i].Parent = away, if parts[i]:GetAttribute("Gold") then gilt else set
		now[i] = away
	end
	return function(t)
		for i = 1, n do
			local cf = place(i, t)
			if cf then
				local size = parts[i].Size.Magnitude / 2
				local d, keep = cf.Position - lens, clear + 3 * size
				local far = d.Magnitude
				if far < keep and far > 0.01 then
					d *= keep / far
				end
				local line = star - lens
				local u = d:Dot(line) / math.max(line:Dot(line), 0.01)
				if open and u > 0 and u < 0.9 then
					local off = d - line * u
					local gap, want = off.Magnitude, open + size
					if gap < want and gap > 0.01 then
						d += off * (want / gap - 1)
					end
				end
				cf = cf.Rotation + lens + d
			end
			now[i] = if cf then S * cf else away
		end
		workspace:BulkMoveTo(parts, now, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- what the films throw about (tools/art/hub_workshop.py, WorkshopBits): a clod out of the hub's lawn, a stud across, and a loose
-- feather, 3 studs long
local function bit(name, size, color)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local props = assets and assets:FindFirstChild("Props")
	local src = props and props:FindFirstChild("WorkshopBits")
	src = src and src:FindFirstChild(name)
	local p = if src then src:Clone() else part("Bit", if name == "WorkshopBits" then V(1, 0.9, 1) else V(3, 0.1, 1), C(112, 186, 78), nil, Enum.Material.Plastic)
	p.CastShadow, p.Color, p.Size = false, color, p.Size * size
	return p
end
local function sod(size, dark)
	return bit("WorkshopBits", size, if dark then C(206, 200, 192) else WHITE)
end
local function plume(size, color)
	local p = bit("WorkshopBitsFeather", size, color)
	if color == GOLD then
		p:SetAttribute("Gold", true)
	end
	return p
end

-- thrown up from the lawn at second t0: flies, falls, lies a moment and sinks back
local function thrown(t, t0, from, speed, spin, half, life)
	local x = t - t0
	if x < 0 or x > life then
		return nil
	end
	local g = 74
	local down = (speed.Y + math.sqrt(speed.Y * speed.Y + 2 * g * math.max(from.Y - half, 0))) / g -- when it is on the lawn again
	local y = math.min(x, down)
	local at = V(from.X + speed.X * y, from.Y + speed.Y * y - g * y * y / 2, from.Z + speed.Z * y)
	return CFrame.new(at - V(0, 2 * half * E(x, life - 0.5, life), 0)) * CFrame.Angles(spin.X * y, spin.Y * y, spin.Z * y)
end

------------------------------------------------------------------------------------------------ the sky behind him

-- a place over the hills: az degrees round from the pen's back (0) toward his right, el degrees up, r studs from the Workshop
local function dome(az, el, r)
	local a, e = az * D, el * D
	return V(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)) * r
end
local function across(p) -- lying there with its long side across the view
	return CFrame.lookAt(p, V(0, p.Y, 0))
end

-- the film's own sky, n things in it: make(i) -> its name in Assets.CorridorProps and its size; place(i, t) -> CFrame in S, colour
local function weather(S, n, make, place)
	local ids, parts, now, tint = {}, {}, {}, {}
	for i = 1, n do
		local what, size = make(i)
		local m = FlightFilm.Cloud(what, 1, S, WHITE) or FlightFilm.Prop(what)
		local p = m and (if m:IsA("BasePart") then m else m:FindFirstChildWhichIsA("MeshPart", true))
		if p then
			p:ClearAllChildren()
			p.Name, p.Size, p.Transparency, p.Parent = "Weather", size, 1, set
			if p ~= m then
				m:Destroy()
			end
			table.insert(ids, i)
			table.insert(parts, p)
		end
	end
	return function(t)
		for k, i in ids do
			local cf, color = place(i, t)
			now[k] = S * cf
			if color ~= tint[k] then
				tint[k], parts[k].Color = color, color
			end
			parts[k].Transparency = 0
		end
		workspace:BulkMoveTo(parts, now, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

------------------------------------------------------------------------------------------------ wings of light

local function spanOf(tier) -- studs from tip to tip as they are built
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local src = assets and assets:FindFirstChild("Wings") and assets.Wings:FindFirstChild(WingsConfig.List[tier].Id)
	return if src then src:GetExtentsSize().X else 12.5
end

-- light in a wing shows in the wing's own bright colour and turns white hot as it fills up; the stat's gold over a blue wing is mud
local function lit(h, tier, shine)
	h.FillColor = WingsConfig.List[tier].Colors.Trail:Lerp(WHITE, 0.9 * math.clamp((shine - 0.6) / 0.4, 0, 1))
	h.FillTransparency = 1 - math.clamp(shine, 0, 1)
end

-- his own wings a second time, for the moments they are giants: Set(root CFrame, size, open 0..1.2, shown, beat (how far the tips are
-- down), shine (1 = all light, 0 = as they are))
local function lightWings(tier, color, into) -- into = a picture they stand in instead of the hub
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local wings = assets and assets:FindFirstChild("Wings")
	local src = wings and wings:FindFirstChild(WingsConfig.List[tier].Id)
	local root = src and src:IsA("Model") and (src.PrimaryPart or src:FindFirstChild("Root"))
	if not root then
		return nil
	end
	local room = Instance.new("Model")
	room.Name, room.Parent = "LightWings", into or set
	local h = Instance.new("Highlight")
	h.OutlineColor, h.DepthMode, h.Enabled = color:Lerp(WHITE, 0.5), Enum.HighlightDepthMode.Occluded, false
	h.Adornee, h.Parent = room, if into then nil else room -- (even switched off it would keep the light of what they stand in off them)
	local list, parts, now, byName = {}, {}, {}, {}
	local span, fore = 1, 0
	for _, d in src:GetDescendants() do
		local kind = d:IsA("BasePart") and d:GetAttribute("Kind")
		local pivot = kind == "segment" and d:GetAttribute("Pivot")
		if pivot or kind == "glow" or kind == "extra" then
			local p = still(d:Clone())
			p:ClearAllChildren()
			p.Name, p.CastShadow, p.Transparency = "LightWing", false, 0
			p.Parent = room
			table.insert(parts, p)
			now[#parts] = CFrame.new(0, -90, 0)
			local rest = root.CFrame:ToObjectSpace(d.CFrame)
			local w = { N = #parts, Rest = rest, Size = d.Size, Pivot = pivot, On = d:GetAttribute("JointParent"), Side = if rest.Position.X > 0 then 1 else -1, Outer = d:GetAttribute("Seg") == "Outer", Low = d:GetAttribute("Layer") ~= "Top" }
			w.Rank = if kind == "glow" then 4 elseif not pivot then 3 elseif w.Outer then 2 else 1
			byName[d.Name] = w
			table.insert(list, w)
			span = math.max(span, 2 * (math.abs(rest.Position.X) + d.Size.X / 2))
			if not pivot and math.abs(rest.Position.X) < d.Size.X / 2 then
				fore = math.max(fore, d.Size.Z / 2 - rest.Position.Z)
			end
		end
	end
	table.sort(list, function(a, b) -- an inner part before the outer one that hangs on it, then what sits on them, then the glowing strips
		return a.Rank < b.Rank
	end)
	local W = { Span = span, Fore = fore } -- Fore: how far what sits between the two stands out toward his back
	local seen = nil
	function W.Set(at, size, open, shown, beat, shine)
		h.Enabled, h.OutlineTransparency = shown and not into, 0.6 - 0.6 * shine
		lit(h, tier, shine)
		if not shown and seen == false then
			return
		end
		seen = shown
		for _, w in list do
			local on = w.On and byName[w.On]
			w.Turn = if on then on.Turn else CFrame.identity
			if w.Pivot then
				local shut = 1 - open
				local turn = CFrame.Angles(0, 0, -w.Side * (shut * (if w.Outer then 0.9 else 0.75) * (if w.Low then -0.8 else 1) + beat * (if w.Outer then 0.5 else 1))) * CFrame.Angles(0, -w.Side * shut * (if w.Outer then 1.0 else 1.15), 0)
				w.Turn *= CFrame.new(w.Pivot) * turn * CFrame.new(-w.Pivot)
			end
			local cf = w.Turn * w.Rest
			now[w.N] = if shown then at * (cf.Rotation + cf.Position * size) else CFrame.new(0, -90, 0)
			parts[w.N].Size = w.Size * size
			if into then -- a picture is only drawn anew for a part that is moved by itself
				parts[w.N].CFrame = now[w.N]
			end
		end
		if not into then
			workspace:BulkMoveTo(parts, now, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end
	return W
end

-- him again: copies of his body and of his wings in `into`, posed as he is now by Set(root CFrame, size, open, beat: his wings')
local function mimic(tier, into, color)
	local real, copy = {}, {}
	for _, d in lp.Character:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 and not d:FindFirstAncestor("ConstellationWings") and not d:FindFirstChildWhichIsA("WrapLayer") then
			local p = still(d:Clone())
			p:ClearAllChildren()
			p.Material, p.Color, p.CastShadow, p.Parent = Enum.Material.SmoothPlastic, color, false, into
			table.insert(real, d)
			table.insert(copy, p)
		end
	end
	local wings = lightWings(tier, WHITE, into)
	return function(at, size, open, beat)
		local from = FlightFilm.Root().CFrame:Inverse()
		for i, d in real do
			copy[i].CFrame = at * from * d.CFrame
		end
		if wings then
			wings.Set(at * CFrame.new(0, 0.65, 0.9), size, open, true, beat, 0)
		end
	end
end

-- his shadow on the lawn: a picture of dark copies of him and of his wings, seen from behind, that lies on the lawn with its head away from
-- the gate. A real one is no larger than he is, and many phones draw none. Set(p, wide, long, dark, size, open, beat): p = where its feet are
-- in S, wide and long = how far it is stretched (long < 0: its head toward the gate), dark 0..1; size, open and beat are its wings', which know before his own how large they get
local SHADE = Vector2.new(52, 32.5) -- studs the picture shows
local function shade(S, tier, stand)
	local board = still(part("Shade", V(1, 1, 0.05), WHITE))
	board.Transparency, board.Parent = 1, set
	local gui = Instance.new("SurfaceGui")
	gui.Name, gui.Face, gui.SizingMode, gui.CanvasSize, gui.LightInfluence = "WorkshopShade", Enum.NormalId.Front, Enum.SurfaceGuiSizingMode.FixedSize, SHADE * 20, 0
	gui.ResetOnSpawn, gui.Adornee = false, board
	local view = Instance.new("ViewportFrame")
	view.Size, view.BackgroundTransparency, view.Ambient, view.LightColor = UDim2.fromScale(1, 1), 1, C(16, 22, 58), C(0, 0, 0)
	local cam = Instance.new("Camera")
	cam.FieldOfView, cam.CFrame, cam.Parent = 2 * math.deg(math.atan(SHADE.Y / 2 / 300)), CFrame.new(0, SHADE.Y / 2, 300), view
	view.CurrentCamera, view.Parent = cam, gui
	gui.Parent = lp:FindFirstChildOfClass("PlayerGui") -- not on the board: nothing under workspace shows a ViewportFrame
	board.Destroying:Connect(function()
		gui:Destroy()
	end)
	local him, at = mimic(tier, view, WHITE), CFrame.new(0, stand, 0)
	for _, d in view:GetDescendants() do
		if d:IsA("BasePart") then -- what glows on the wings would be a hole of light in their shadow
			d.Material, d.Color = Enum.Material.SmoothPlastic, C(0, 0, 0)
		end
	end
	return function(p, wide, long, dark, size, open, beat)
		view.ImageTransparency = 1 - dark
		board.Size = V(SHADE.X * wide, SHADE.Y * math.abs(long), 0.05)
		board.CFrame = S * CFrame.fromMatrix(V(p.X, 0.12, p.Z - SHADE.Y * long / 2), V(-math.sign(long), 0, 0), V(0, 0, -math.sign(long))) -- its front looks up
		him(at, size, open, beat)
	end
end

-- him in dust: it hangs in the air where he has just been and crumbles from the top down. Fn(at, gone): at = the place of his root in the
-- world, which takes his pose of now; nil lets it crumble, gone 0..1
local function dustman(tier)
	local room = Instance.new("Model")
	room.Name, room.Parent = "Dustman", set
	local h = Instance.new("Highlight")
	h.FillColor, h.FillTransparency, h.OutlineTransparency, h.DepthMode = C(236, 214, 170), 0.35, 1, Enum.HighlightDepthMode.Occluded
	h.Adornee, h.Parent = room, room
	local him, kept = mimic(tier, room, C(236, 214, 170)), nil
	him(CFrame.new(0, -500, 0), 1, 1, 0)
	return function(at, gone)
		if at then
			for _, k in kept or {} do
				k.Part.Size = k.Size
			end
			kept = nil
			him(at, 1, 1, 0)
			return
		end
		if not kept then
			kept = {}
			local top = 0
			for _, d in room:GetDescendants() do
				if d:IsA("BasePart") then
					top = math.max(top, d.Position.Y)
					table.insert(kept, { Part = d, At = d.CFrame, Size = d.Size })
				end
			end
			for _, k in kept do
				k.Wait = 0.09 * (top - k.At.Y)
			end
		end
		for i, k in kept do
			local x = math.clamp(gone * 1.9 - k.Wait, 0, 1)
			k.Part.Size = k.Size * math.max(1 - x, 0.01)
			k.Part.CFrame = if x < 1 then (k.At + V(1.6 * (rnd(i, 1) - 0.3), -2.4 * x, 1.6 * (rnd(i, 2) - 0.5)) * x) * CFrame.Angles(x * (rnd(i, 3) - 0.5), 0, x * (rnd(i, 4) - 0.5)) else CFrame.new(0, -500, 0)
		end
	end
end

-- two burning tracks on the lawn along way(u) (a point in S), as a car leaves that is faster than time: scorched lines, and blocks of fire
-- that rise out of them. Fn(t): born(u) = the second u is set alight, life = how long it burns
local function tracks(S, way, n, u0, u1, born, life, thick) -- thick = flames on each piece of a line
	local list, parts, now = {}, {}, {}
	local row = 2 + 2 * thick
	for i = 1, row * n do
		local k, s, fire = math.ceil(i / row), if i % 2 == 0 then 0.55 else -0.55, (i - 1) % row > 1
		local a, b = u0 + (u1 - u0) * (k - 1) / n, u0 + (u1 - u0) * k / n
		local p, q = way(a) * V(1, 0, 1), way(b) * V(1, 0, 1)
		local go = (q - p).Unit
		local g = fire and FlightFilm.Cloud("Bit", 1, S * CFrame.new(0, -90, 0), WHITE) or part("Track", V(0.3, 0.1, 1), WHITE)
		if fire then
			g.Material = Enum.Material.Neon
		end
		parts[i], now[i] = g, S * CFrame.new(0, -90, 0)
		g.CFrame, g.Parent = now[i], set
		local at = (if fire then p:Lerp(q, rnd(i, 1)) else (p + q) / 2) + go:Cross(Vector3.yAxis) * s
		list[i] = { Fire = fire, Born = born(a), Long = (q - p).Magnitude + 0.3, High = 0.8 + 1.1 * rnd(i, 2), Late = rnd(i, 3), At = S * CFrame.lookAlong(at + V(0, 0.05, 0), go) }
	end
	return function(t)
		for i, k in list do
			local x = (t - k.Born) / life
			local on = x >= 0 and x < 1
			local cf = k.At
			if on and k.Fire then -- it rises, a corner up, burns from yellow to red and is gone; lower and smaller as the line goes out
				local c = (2.4 * t + k.Late) % 1
				local size = (0.3 + 0.3 * k.High) * (1 - c) ^ 0.7 * (1 - x) ^ 0.6 + 0.03
				parts[i].Size = V(size, size, size)
				parts[i].Color = C(255, 222, 104):Lerp(C(238, 66, 26), c)
				cf *= CFrame.new(0.2 * math.sin(7 * t + i), k.High * c * (1 - 0.6 * x), 0) * CFrame.Angles(0.62, 4 * t + i, 0.78)
			elseif on then
				parts[i].Size = V(0.4 * math.min(1, 6 * (1 - x)), 0.1, k.Long)
				parts[i].Color = C(255, 160, 60):Lerp(C(58, 45, 37), math.min(8 * x, 1)) -- scorched at once: the light is the fire's
			end
			now[i] = if on then cf else S * CFrame.new(0, -90, 0)
		end
		workspace:BulkMoveTo(parts, now, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- his own wings: shine 0..1 fills them with light, gone takes them out of the picture while the giants stand in for them. Looked up again and
-- again: the server puts the grown pair on when it likes
local function shiner(tier, color)
	local h = Instance.new("Highlight")
	h.Name, h.OutlineColor, h.DepthMode = "WingShine", color:Lerp(WHITE, 0.5), Enum.HighlightDepthMode.Occluded
	h.FillTransparency, h.OutlineTransparency, h.Enabled = 1, 1, false
	h.Parent = set
	local was = false
	return function(shine, gone)
		local w = lp.Character and lp.Character:FindFirstChild("ConstellationWings")
		h.Adornee, h.Enabled = w, shine > 0.01 and not gone
		h.OutlineTransparency = 1 - 0.8 * shine
		lit(h, tier, shine)
		if w and (gone or was) then
			for _, d in w:GetDescendants() do
				if d:IsA("BasePart") then
					d.LocalTransparencyModifier = if gone then 1 else 0
				end
			end
		end
		was = gone
	end
end

------------------------------------------------------------------------------------------------ light, words, effects

local function light(values, seconds)
	local own = FlightFilm.Get("CorridorVFXClient").HubLight()
	local t = table.clone(own or {})
	t.ExposureCompensation = 0
	for k, v in values do
		t[k] = v
	end
	FlightFilm.Light(t, seconds)
end

local function torch(from, to, bright) -- a soft light on his face, whichever way his pen lies to the sun
	local p = part("Torch", V(0.2, 0.2, 0.2), WHITE)
	local l = Instance.new("SpotLight")
	l.Color, l.Range, l.Angle, l.Shadows, l.Brightness = C(255, 238, 220), 40, 80, false, bright
	p.Transparency, p.CFrame, p.Parent, l.Parent = 1, CFrame.lookAt(from, to), set, p
	return p, l
end

-- what he has reached, in the title's letters
local function words(text, at, grad)
	local g = UITheme.screenGui(lp:FindFirstChildOfClass("PlayerGui"), "WorkshopWords", 48) -- under the picture's bars (49): what comes from below rises out from behind them
	local l = UITheme.label(g, { Name = "Stat", Text = text, Size = UDim2.fromScale(0.62, 0.17), Position = UDim2.fromScale(at[1], at[2]), ZIndex = 5, Stroke = 0.14, Glint = true })
	UITheme.gradText(l, grad)
	local k = Instance.new("UIScale")
	k.Name, k.Parent = "PopScale", l
	return l, k
end
local function back(u) -- 0..1, a little too far and home
	u = math.clamp(u, 0, 1) - 1
	return 1 + 2.7 * u ^ 3 + 1.7 * u ^ 2
end

-- the pool keeps the first burst of a name for good, so the stat's colour comes with each Emit (tint)
local function effects()
	local T, Rc = FXKit.T, FXKit.recipe
	local Fx = FlightFilm.Fx
	local function feathers(n, speed)
		return if T.feather then { n = n, spec = { tex = T.feather, life = NumberRange.new(1.1, 2.1), size = FXKit.seq({ 0.8, 0.7, 0.4 }, 0.35), alpha = FXKit.fade(0.02, 0.06, 0.75), speed = NumberRange.new(speed * 0.4, speed), drag = 2.4,
			accel = V(0, -5, 0), spin = NumberRange.new(-240, 240), light = 0, influence = 1, color = ColorSequence.new(C(238, 230, 214)) } } else nil
	end
	local function hit(size) -- the blow itself: gone before the slow motion can hold it over the picture
		return if T.impact then { n = 1, tint = "hot", spec = { tex = T.impact, book = "once", life = NumberRange.new(0.1), size = FXKit.seq({ size * 0.6, size, size * 1.1 }), alpha = FXKit.seqT({ 0, 0.1, 0.6, 0.4, 1, 1 }), rot = NumberRange.new(0, 360), zoff = 1 } } else nil
	end
	local function streaks(n, speed, wide)
		return if T.streak then { n = n, flash = true, tint = "hot", spec = { tex = T.streak, life = NumberRange.new(0.22, 0.45), size = FXKit.seq({ 0.5, 1.5, 0.3 }, 0.3), alpha = FXKit.fade(0.1, 0.1, 0.5), speed = NumberRange.new(speed * 0.6, speed), drag = 1.5,
			spread = wide or Vector2.new(180, 180), orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(0), squash = FXKit.seq({ 1.6 }) } } else nil
	end
	local function ground(l, color) -- dust and crumbs keep the lawn's colours, whatever colour the burst is
		if l then
			l.tint, l.spec.color, l.spec.light, l.spec.influence = nil, ColorSequence.new(color), 0, 0.7
		end
		return l
	end
	local soil, grass = C(150, 108, 72), C(104, 178, 74) -- brown crumbs round the gate of cloud looked like splinters of wood
	Fx("WfPound", FXKit.layers(ground(Rc.smoke(5, 2), C(240, 244, 252)), ground(Rc.cubes(6, 20, 0.4), grass), Rc.embers(8, 22)))
	Fx("WfSpark", FXKit.layers(streaks(9, 34), Rc.embers(12, 26), Rc.twinkles(3)))
	Fx("WfGather", FXKit.layers(if T.streak then { n = 20, tint = "hot", spec = { tex = T.streak, life = NumberRange.new(0.45, 0.7), size = FXKit.seq({ 0.2, 0.9, 0.2 }, 0.3), alpha = FXKit.fade(0.15, 0.3, 0.7), speed = NumberRange.new(9, 13), inward = true,
		shape = Enum.ParticleEmitterShape.Sphere, style = Enum.ParticleEmitterShapeStyle.Surface, orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(0) } } else nil)).part.Size = V(13, 13, 13)
	-- what flies off starts all round him, or the slow motion would hang it on his face
	Fx("WfBurst", FXKit.layers(streaks(26, 90), feathers(26, 62), Rc.twinkles(14), Rc.embers(20, 46))).part.Size = V(12, 8, 2)
	Fx("WfFeathers", FXKit.layers(feathers(14, 20))).part.Size = V(14, 5, 4)
	Fx("WfSettle", FXKit.layers(Rc.twinkles(12), feathers(8, 9))).part.Size = V(15, 7, 3)
	Fx("WfDust", FXKit.layers(ground(Rc.smoke(10, 4), SOIL), ground(Rc.cubes(12, 26, 0.5), grass)))
	Fx("WfWake", FXKit.layers(ground(Rc.smoke(3, 3), SOIL), if T.petal then { n = 3, spec = { tex = T.petal, life = NumberRange.new(0.8, 1.5), size = FXKit.seq({ 0.7, 0.4 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.7), speed = NumberRange.new(9, 22), drag = 1.6, accel = V(0, -8, 0), spin = NumberRange.new(-240, 240), light = 0.1, influence = 0.8, color = ColorSequence.new(C(255, 196, 226)) } } else nil))
	Fx("WfLift", FXKit.layers(if T.petal then { n = 14, spec = { tex = T.petal, life = NumberRange.new(2.4, 3.6), size = FXKit.seq({ 0.3, 0.42, 0.3 }, 0.3), alpha = FXKit.fade(0.05, 0.12, 0.8), speed = NumberRange.new(0.6, 2.4), accel = V(0, 1.2, 0), spin = NumberRange.new(-50, 50), light = 0, influence = 0.5,
		shape = Enum.ParticleEmitterShape.Box, color = ColorSequence.new(C(255, 156, 214)) } } else nil, if T.twinkle then { n = 10, tint = "hot", spec = { tex = T.twinkle, book = "loop", life = NumberRange.new(1.8, 2.8), size = FXKit.seq({ 0.15, 0.5, 0.15 }, 0.3), alpha = FXKit.fade(0.05, 0.2, 0.7), speed = NumberRange.new(0.5, 2), accel = V(0, 1.4, 0),
		shape = Enum.ParticleEmitterShape.Box } } else nil)).part.Size = V(30, 1, 26)
	Fx("WfBreak", FXKit.layers(hit(8), ground(Rc.smoke(7, 3.6), SOIL), ground(Rc.cubes(22, 54, 0.8), soil), Rc.embers(26, 50), streaks(16, 70, Vector2.new(40, 40))))
end

-- dust off the lawn, but none round the lens: a single puff there fogs the whole picture
local function puff(name, cf, scale)
	if (cf.Position - workspace.CurrentCamera.CFrame.Position).Magnitude > 13 then
		FlightFilm.Emit(name, cf, nil, scale)
	end
end

------------------------------------------------------------------------------------------------ the beats
-- A set film is three of them, a growth film one. Each: fn(f) -> { Length, Light (as it begins), Name (the second its text comes), Place (where on
-- the screen), Word(label, its UIScale, seconds, Place) = how it comes, Shots, Still (Reduced Motion's shots), Slow, Cues, Pose (list), Wings
-- (list: second, WingMotion's mode), Power(t), Step(t) -> root CFrame in S, does he stand on the ground }, all in its own seconds. f = { S, m (the gate in
-- pieces), n (the grown one), Stand, Calm, Color, Tier, Wide, Pad, Side, Free, Film (T = the beat's second) }. What it builds stays out of sight until its
-- first Step: the beats before it still run

local FILM = {}

-- how the name of a stat comes, with its new level
local function grown(_, size, x) -- it grows, like all else here
	size.Scale = 0.08 + 0.92 * back(x / 0.5)
end
local function blown(l, _, x, at) -- blown in from the side, and it wobbles until it stands
	local late, y = 1 - O(x, 0, 0.26), math.max(x - 0.2, 0)
	l.Position = UDim2.fromScale(at[1] + 1.1 * late - 0.05 * bump(x, 0.2, 0.08, 0.2), at[2])
	l.Rotation = 24 * late - 13 * math.exp(-4.5 * y) * math.sin(19 * y)
end
local function floated(l, size, x, at) -- it floats up like a balloon, and stays afloat
	l.Position = UDim2.fromScale(at[1], at[2] + 0.36 * (1 - O(x, 0, 0.8)) + 0.014 * math.sin(2.1 * x))
	l.Rotation = 7 * (1 - O(x, 0, 0.9)) + 2.6 * math.sin(1.5 * x)
	size.Scale = 0.5 + 0.5 * O(x, 0, 0.6)
end

-- the gate beats its wings at each of these seconds: they draw back, the light behind him flares, the lawn jumps
local function beats(m, t, blows)
	local flare = 0
	m.Beat, m.Fan, m.Jolt = 0, 1, 0
	for i, at in blows do
		local draw = E(t, at - 0.3, at - 0.05) * (1 - E(t, at - 0.045, at + 0.01))
		m.Beat += 0.5 * bump(t, at - 0.02, 0.05, 0.4) - (0.4 + 0.1 * i) * draw
		m.Fan += -0.35 * draw + 0.3 * bump(t, at, 0.04, 0.25)
		m.Jolt += 0.3 * dying(t, at, 9)
		flare += dying(t, at, 5)
	end
	m.Heat, m.Lamp = 0.25 + 0.6 * math.min(flare, 1), 0.5 + 1.6 * math.min(flare, 1)
end
local function blowCues(f, cues, blows)
	for i, at in blows do
		table.insert(cues, { At = at, Shake = { 0.3 + 0.2 * i, 0.25 }, Sfx = "WingSlam", Opts = { Volume = 0.55 + 0.15 * i, Pitch = 1.12 - 0.08 * i }, Do = function()
			for _, s in { -1, 1 } do
				FlightFilm.Emit("WfPound", f.S * CFrame.new(s * f.m.Wide / 2, 0.5, -0.4))
			end
		end })
		table.insert(cues, { At = at, Sfx = "HitSub", Opts = { Volume = 0.35 + 0.1 * i } })
	end
end

-- his wings as giants, 40 studs from tip to tip, under real light: a flat fill alone makes paper of them, light from one side shows every feather
local function giants(f, from, to)
	local W, own = lightWings(f.Tier, f.Color), WingsConfig.List[f.Tier].Colors
	local _, beam = torch(f.S * from, f.S * to, 0)
	beam.Color, beam.Range, beam.Angle = own.Trail:Lerp(WHITE, 0.7), 50, 130
	local pale = own.Primary.R * 0.21 + own.Primary.G * 0.72 + own.Primary.B * 0.07
	return W, if W then 40 / W.Span else 1, beam, 1 - 0.8 * math.clamp((pale - 0.6) / 0.38, 0, 1) -- pale wings shine in plain daylight already: the full light bleaches them
end
-- the feathers they shake off as they open, some of them gold
local function feathers(f, n, place, clear, open)
	local own = WingsConfig.List[f.Tier].Colors
	return flock(f.S, if f.Calm then 0 else n, function(i)
		return plume(0.38 + 0.38 * rnd(i, 9), if i % 3 == 0 then GOLD elseif i % 3 == 1 then own.Primary:Lerp(WHITE, 0.2) else own.Secondary:Lerp(WHITE, 0.2))
	end, place, clear, open)
end

FILM.WingSize1 = function(f)
	local m, here = f.m, V(0, f.Stand, -7)
	local BLOW, BURST, FLAP = { 0.1 }, 0.38, 0.9
	local W, big, beam, dim = giants(f, V(0, 0.6, -13), V(0, 14, -9))
	local shine = shiner(f.Tier, f.Color)
	local rain = feathers(f, 20, function(i, t)
		local x, a = t - BURST, i * 2.4
		local y, r = 15 + 9 * rnd(i, 2) - (9 + 7 * rnd(i, 3)) * x, (2 + 9 * rnd(i, 1)) * O(x, 0, 0.4)
		return x > 0 and y > 0.3 and CFrame.new(math.cos(a) * r + 0.8 * math.sin(2.6 * x + i), y, -9 + math.sin(a) * r) * CFrame.Angles(0.9 * math.sin(3 * x + i), a + 1.5 * x, 0.9 * math.cos(2.4 * x + 2 * i)) or nil
	end, 2, 1.4)
	local q = { Length = 1.42, Light = { ClockTime = 12, Brightness = 2.4, ExposureCompensation = -0.05 }, Name = 0.42, Place = { 0.5, 0.79 }, Word = grown }
	-- the lens in the grass under him: what bursts open over it throws it back, far enough to see all of him
	q.Shots = { { At = 0, Cam = function()
		local t = f.Film.T
		local k = O(t, BURST, BURST + 0.5)
		return f.S * V(0.7 - 1.2 * k, 0.5 + 0.1 * k, -10.4 - 4.2 * k - 0.6 * R(t, BURST + 0.4, q.Length))
	end, Look = function()
		return f.S * V(0, 5.6, -7.4):Lerp(V(0, 9.4, -7.6), O(f.Film.T, BURST, BURST + 0.5))
	end, Mm = { 23, 17 }, Ease = "Out", Hand = 0.35, Roll = { -7, 3 } } }
	q.Still = { { At = 0, Cam = V(-0.4, 0.6, -15), Look = V(0, 9.4, -7.6), Mm = 17 } }
	q.Pose = { { 0, "wsTight" }, { BURST, "wsOpen", 0.09 } }
	q.Wings = { { 0, "charge" }, { BURST, "flare" } }
	q.Power = function(t)
		return 0.2 + 0.8 * E(t, 0, BURST)
	end
	q.Cues = {
		{ At = 0, Sfx = "RiserReverse", Opts = { Land = BURST, Volume = 0.6 }, Do = function()
			FlightFilm.Emit("WfGather", f.S * CFrame.new(here), f.Color)
		end },
		{ At = BURST, Shake = { 1.5, 0.7 }, Sfx = "HitBoom", Opts = { Volume = 0.8 }, Do = function()
			light({ ClockTime = 12, Brightness = 2.6, ExposureCompensation = -0.05 }, 0.05)
			FlightFilm.Emit("WfBurst", f.S * CFrame.new(0, 7, -5), f.Color)
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, here.Z) * CFrame.Angles(0, math.pi, 0)) -- away from the lens in the grass
		end },
		{ At = BURST, Sfx = "WingUnfurl", Opts = { Volume = 1.2, Pitch = 0.75 } },
		{ At = q.Name, Sfx = "WingGrow" },
		{ At = BURST + 0.12, Sfx = "FeatherFlutter", Opts = { Volume = 0.8 } },
		{ At = FLAP, Shake = { 0.8, 0.4 }, Sfx = "WingFlapBig" },
	}
	blowCues(f, q.Cues, BLOW)

	q.Step = function(t, clock)
		beats(m, t, BLOW)
		m.Jolt += 0.3 * dying(t, BURST, 6)
		m.Whirl, m.Turn = 1, clock * 2
		m.Draw(clock)
		rain(t)
		-- him: on the lawn before the gate; the giants lift him off it
		local open = t >= BURST
		local hold, hot = if open then 0 else E(t, 0, BURST), dying(t, BURST, 10)
		local cf = CFrame.new(here + V(0, 4.6 * O(t, BURST, BURST + 0.55) + 0.8 * bump(t, FLAP, 0.14, 0.4), 0)) * CFrame.Angles(0.02 * math.sin(clock * 38) * hold, 0, 0)
		if W then
			local size = 0.8 + (big - 0.8) * O(t, BURST, BURST + 0.24)
			local clear = W.Fore * size -- what holds the two together stays behind him, however large
			W.Set(f.S * cf * CFrame.new(0, 0.65 + 0.6 * clear, 0.6 + 1.1 * clear) * CFrame.Angles(-0.5 - 0.62 * O(t, BURST, BURST + 0.5), 0, 0), size, 0.1 + 0.94 * O(t, BURST, BURST + 0.2), open, -- they lean out over the lens
				0.55 * bump(t, FLAP - 0.03, 0.1, 0.4) - 0.3 * bump(t, FLAP - 0.24, 0.2, 0.06), math.min(0.1 + 0.9 * hot, 1))
		end
		shine(0.35 * hold, W ~= nil and open)
		beam.Brightness = if open then (2.4 + 4 * hot) * dim else 0
		return cf, not open
	end
	return q
end

FILM.WingSize2 = function(f)
	local m, stand = f.m, f.Stand
	local US, AH, CHOO = 0.3, 0.46, 0.72
	local F = CFrame.new(11.75, 0, -12) * CFrame.Angles(0, math.pi, 0) -- where he stands, his back to the plaza: nothing but sky behind his wings; the lens is on his -Z
	local W, shine = lightWings(f.Tier, f.Color), shiner(f.Tier, f.Color)
	local big = if W then 20.5 / W.Span else 1
	local q = { Length = 1.5, Light = { ClockTime = 14.2, Brightness = 2.3, ExposureCompensation = -0.05 }, Name = 0.04, Place = { 0.5, 0.8 } }
	q.Word = function(l, size, x, at) -- the sneeze shakes it through
		local y = math.max(f.Film.T - CHOO, 0)
		size.Scale = back(x / 0.3)
		l.Position, l.Rotation = UDim2.fromScale(at[1] + 0.06 * math.exp(-5 * y) * math.sin(15 * y), at[2]), -24 * math.exp(-5 * y) * math.sin(15 * y)
	end
	-- one take: close before him, until the gust throws the lens back over the lawn, rolling
	local function far(t)
		return O(t, CHOO + 0.02, CHOO + 0.5)
	end
	local take = { At = 0, Hand = 0.3, Ease = "Linear", Cam = function()
		local t = f.Film.T
		local k, x = far(t), math.max(t - CHOO, 0)
		local rock = math.exp(-4.5 * x) * k
		return f.S * (F * (V(0.5, stand + 1.3, -5.6):Lerp(V(1.4, stand - 0.4, -14.6), k) + V(0.7 * math.sin(13 * x), 0.5 * math.sin(19 * x), 0) * rock))
	end, Look = function()
		return f.S * (F * V(0, stand + 1.3, 0):Lerp(V(-1, stand + 4.3, 0), far(f.Film.T)))
	end }
	q.Shots = { take }
	q.Still = { { At = 0, Cam = F * V(0.5, stand + 1.3, -5.6), Look = F * V(0, stand + 1.3, 0), Mm = 31 }, { At = CHOO, Cam = F * V(1.4, stand - 0.4, -14.6), Look = F * V(-1, stand + 4.3, 0), Mm = 24 } }
	q.Pose = { { 0, "wzRight" }, { US, "wzWhere", 0.1 }, { AH, "wzAh", 0.18 }, { CHOO - 0.02, "wzChoo", 0.05 }, { CHOO + 0.16, "wzOh", 0.2 }, { 1.18, "wzMine", 0.16 } }
	q.Wings = { { 0, "idle" } }
	local sun = torch(ZERO, Vector3.zAxis, 1.6)

	local spray = flock(f.S, if f.Calm then 0 else 12, function(i) -- what the sneeze is made of
		return FlightFilm.Cloud("Bit", 0.14 + 0.2 * rnd(i, 1), f.S * CFrame.new(0, -90, 0), WHITE) or part("Bit", V(0.2, 0.2, 0.2), WHITE, nil, Enum.Material.SmoothPlastic)
	end, function(i, t)
		local x = t - CHOO
		if x < 0 or x > 0.55 then
			return nil
		end
		local go = V(1.5 * (rnd(i, 2) - 0.5), 0.9 * (rnd(i, 3) - 0.3), -1).Unit * (5 + 9 * rnd(i, 4))
		return F * (CFrame.new(V(0, stand + 0.7, -1.6) + go * O(x, 0, 0.5) - V(0, 9 * x * x, 0)) * CFrame.Angles(9 * x, i, 7 * x))
	end, 1.6)
	local down = feathers(f, 16, function(i, t)
		local x = t - CHOO
		if x < 0 then
			return nil
		end
		local s, r = if i % 2 == 0 then 1 else -1, 2.5 + 8 * rnd(i, 1)
		local y = stand + 2 + 6 * rnd(i, 2) + 2.5 * O(x, 0, 0.4) - (1.5 + 2.6 * rnd(i, 3)) * x
		return F * (CFrame.new(s * r * O(x, 0, 0.5) + 0.7 * math.sin(2.6 * x + i), y, -1 - 5 * rnd(i, 4) * O(x, 0, 0.6)) * CFrame.Angles(0.9 * math.sin(3 * x + i), i + 1.4 * x, 0.9 * math.cos(2.4 * x + 2 * i)))
	end, 2.4, 2.2)

	q.Cues = {
		{ At = 0, Sfx = "ClothRush", Opts = { Volume = 0.35 } },
		{ At = US + 0.06, Sfx = "GiantSneeze", Opts = { Land = CHOO - US - 0.06 } },
		{ At = CHOO, Shake = { 1.2, 0.6 }, Sfx = "HitBoom", Opts = { Volume = 0.5 }, Do = function()
			light({ ClockTime = 14.2, Brightness = 2.5, ExposureCompensation = 0 }, 0.05)
			FlightFilm.Emit("WfBurst", f.S * F * CFrame.new(0, stand + 2.4, 1), f.Color)
			FlightFilm.Emit("WfRing", f.S * F * CFrame.new(0, 0.7, 0) * CFrame.Angles(0, math.pi, 0))
		end },
		{ At = CHOO, Sfx = "WingUnfurl", Opts = { Volume = 1.1, Pitch = 0.8 } },
		{ At = CHOO + 0.04, Sfx = "WhooshBig", Opts = { Volume = 0.8 } },
	}

	q.Step = function(t, clock)
		m.Beat, m.Heat, m.Lamp, m.Whirl, m.Turn = 0.1 * math.sin(clock * 1.6), 0.25, 0.5, 1, clock * 2
		m.Draw(clock)
		local x, k = math.max(t - CHOO, 0), far(t)
		take.Mm = 31 - 7 * k
		take.Roll = 11 * math.exp(-4.4 * x) * math.sin(14 * x)
		local cf = F * CFrame.new(0, stand + 1.9 * O(t, CHOO, CHOO + 0.4) + 0.08 * math.sin(4 * x), 0) -- the open wings take him off his feet
		if W then
			local size = 0.42 + (big - 0.42) * O(t, CHOO, CHOO + 0.2)
			W.Set(f.S * cf * CFrame.Angles(0, -44 * D * (1 - E(t, US, US + 0.1)), 0) * CFrame.new(0, 0.65, 0.6 + W.Fore * size) * CFrame.Angles(-0.1, 0, 0), size, 1.04 * O(t, CHOO, CHOO + 0.24), true, -- they turn away with his back as he looks for them
				if t < CHOO then 0 else 0.3 - 0.75 * dying(t, CHOO, 7) + 0.03 * math.sin(3 * x), 0.8 * dying(t, CHOO, 9))
		end
		shine(0, W ~= nil)
		sun.CFrame = f.S * F * CFrame.lookAt(V(2, stand + 2.5, -6 - 6 * k), V(0, stand + 1.5 + 1.9 * k, 0))
		spray(t)
		down(t)
		return cf, t < CHOO
	end
	return q
end

FILM.WingSize3 = function(f)
	local m, stand = f.m, f.Stand
	local BLOW, TOP = { 0.14, 0.56 }, 0.98
	local here, there = V(0, stand, -7), V(f.Free, stand + 8.5, -22) -- where he stands, and where he hangs in the last picture: over the lawn that his wings cover
	local W, big, beam, dim = giants(f, there + V(0, 16, -4), there)
	local shine, shadow = shiner(f.Tier, f.Color), shade(f.S, f.Tier, stand)
	-- the grass before the lens, which bows in the wind of every beat; the shade runs over it from the far end to the lens
	local GREEN = { C(122, 196, 82), C(98, 172, 70), C(146, 210, 96) }
	local grass, blade, now, seen = {}, {}, {}, {}
	for i = 1, if f.Calm then 0 else 18 do
		local s, away = if i % 2 == 0 then 1 else -1, (i / 18) ^ 1.3
		local k = 1.35 - 0.5 * away + 0.3 * rnd(i, 1)
		local b = FlightFilm.Cloud(if i % 3 == 0 then "Tuft2" else "Tuft1", k, f.S * CFrame.new(0, -90, 0), GREEN[i % 3 + 1]) or part("Tuft", V(1, 2.2, 1) * k, GREEN[i % 3 + 1], nil, Enum.Material.SmoothPlastic)
		b.Parent = set
		blade[i] = b
		grass[i] = { At = V(1.9 - away + f.Free * (0.79 - 0.41 * away) + s * (3 + 0.9 * rnd(i, 3) + 3.4 * away), 0, -22.4 + 8 * away), High = b.Size.Y, Turn = 6.3 * rnd(i, 4), Side = -s * 0.12 * rnd(i, 5), Lag = 0.13 - 0.1 * away }
	end
	local rain = feathers(f, 20, function(i, t) -- seen from above: they sail down onto the lawn
		local x, a, r = t - TOP, i * 2.4, 2 + 9 * rnd(i, 1)
		if x < 0 then
			return nil
		end
		local y = math.max(10 + 16 * rnd(i, 4) - (4 + 4 * rnd(i, 5)) * x, 0.15)
		return CFrame.new(there.X + math.cos(a) * (5 + 2 * r) + 0.9 * math.sin(2 * x + i), y, there.Z + math.sin(a) * (3 + 1.1 * r)) * CFrame.Angles(0.6 * math.sin(2.4 * x + i), a + 0.8 * x, 0.6 * math.cos(2 * x + 2 * i))
	end, 2, 1.4)

	local q = { Length = 1.8, Light = { ClockTime = 12, Brightness = 2.4, ExposureCompensation = -0.05 }, Name = 0.16, Place = { 0.5, 0.82 }, Word = grown }
	q.Shots = {
		{ At = 0, Cam = { V(2.3 + f.Free, 1.3, -26.6), V(1.8 + f.Free, 1.2, -25.8) }, Look = { V(-0.6, 5.8, 0), V(-0.4, 4.6, 0) }, Mm = { 25, 28 }, Roll = { -3, 0 }, Hand = 0.2 },
		{ At = TOP, Cam = { there + V(0.6, 14, -1), there + V(0, 23, 0.6) }, Look = { there + V(0, 0, 1.6), there + V(0, 0, 3.6) }, Mm = 24, Ease = "Out", Hand = 0.12, Roll = { -10, 0 } },
	}
	q.Still = { { At = 0, Cam = V(27, 21, -34), Look = V(-1.5, 0.5, -15), Mm = 22 }, { At = TOP, Cam = there + V(0, 23, 0.6), Look = there + V(0, 0, 3.6), Mm = 24 } }
	q.Pose = { { 0, "wsWait" }, { 0.3, "wsWhat", 0.22 }, { TOP - 0.02, "wsSky", 0.02 } }
	q.Wings = { { 0, "idle" } }
	q.Cues = {
		{ At = q.Name, Sfx = "WingGrow" },
		{ At = TOP, Shake = { 0.5, 0.3 }, Sfx = "WingUnfurl", Opts = { Volume = 1.1, Pitch = 0.75 }, Do = function()
			light({ ClockTime = 10, Brightness = 2, ExposureCompensation = -0.1 }, 0.1)
			FlightFilm.Emit("WfRing", f.S * CFrame.new(there.X, 0.7, there.Z))
			FlightFilm.Emit("WfSettle", f.S * CFrame.new(there + V(0, 3, 3)), f.Color)
		end },
		{ At = TOP, Sfx = "WhooshBig", Opts = { Volume = 0.7 } },
	}
	blowCues(f, q.Cues, BLOW)
	for i, at in BLOW do
		table.insert(q.Cues, { At = at, Do = function()
			light({ ClockTime = 12, Brightness = 2.4 - 0.5 * i, ExposureCompensation = -0.05 - 0.16 * i, OutdoorAmbient = C(128, 136, 176) }, 0.16)
		end })
	end

	q.Step = function(t, clock)
		beats(m, t, BLOW)
		m.Whirl, m.Turn = 1, clock * 2
		m.Draw(clock)
		rain(t)
		-- the shadow: what he will be, before he is. With each beat it leaps farther; from above it lies under the giants, thrown a little to one side
		local above, sway, reach = t >= TOP, 0.1 * math.sin(2.2 * (t - TOP)), 0
		for _, at in BLOW do
			reach += (if f.Calm then (if t < at then 0 else 1) else O(t, at, at + 0.36)) / #BLOW
		end
		if above then
			shadow(V(there.X + 3.4, 0, there.Z - 6), big, -big, 0.5, 1, 1.02, sway)
		else
			shadow(V(0, 0, here.Z + 0.4), 1 + 0.5 * reach, 0.4 + 1.35 * reach, 0.3 + 0.25 * reach, 1 + 1.1 * reach, 0.55 + 0.45 * reach, 0)
		end
		for i, g in grass do
			local gust = 0
			for _, at in BLOW do
				gust += dying(t, at + g.Lag, 4) * (0.6 + 0.4 * math.cos((t - at) * 14))
			end
			local lean = -(0.12 + 0.55 * math.min(gust, 1.3) + 0.03 * math.sin(clock * 2.4 + i))
			now[i] = f.S * (if above then CFrame.new(0, -90, 0) else CFrame.new(g.At) * CFrame.Angles(lean, 0, g.Side) * CFrame.new(0, 0.44 * g.High, 0) * CFrame.Angles(0, g.Turn, 0))
			local dark = math.clamp((7 + 27.5 * reach + g.At.Z) / 2, 0, 1) -- the shadow's edge has come as far as this blade
			if dark ~= seen[i] then
				seen[i], blade[i].Color = dark, GREEN[i % 3 + 1]:Lerp(C(60, 114, 72), dark)
			end
		end
		if blade[1] then
			workspace:BulkMoveTo(blade, now, Enum.BulkMoveMode.FireCFrameChanged)
		end
		local cf = CFrame.new(if above then there else here)
		if W then -- he lies back on them over the lawn
			W.Set(f.S * cf * CFrame.new(0, -1.3 - W.Fore * big, 1.4) * CFrame.Angles(1.36, 0, 0), big, 1.02, above, 1.2 * sway, 0.1)
		end
		shine(0, W ~= nil and above)
		beam.Brightness = if above then 1.6 * dim else 0
		return cf, not above
	end
	return q
end

FILM.TopSpeed1 = function(f)
	local m, stand = f.m, f.Stand
	local GO, TURN, COME, SKID, STOP = 0.2, 0.42, 0.86, 1.24, 1.6
	local here = V(-1.2, stand, -7) -- where he starts, and his double stays
	local stop = V(f.Free - 0.6, stand, -27) -- where he comes to rest
	local pad = f.Pad * V(1, 0, 1)
	-- his ways over the lawn: off past the lens, and back out of the depth, slantwise at it: his heels before him, his head behind
	local off = FlightFilm.Path({ here, V(1.6, stand, -12), V(5.4, stand, -20), V(5, stand, -34), V(-2, stand, -48), V(-16, stand, -58) })
	local home = FlightFilm.Path({ pad + V(4, stand, -44), pad + V(27, stand, -22), pad + V(24, stand, 10), stop + V(15, 0, -19), stop + V(6, 0, -7), stop })
	local function come(t) -- 0..1 along the way home: flat out, then on his heels
		return if t < SKID then 0.86 * R(t, COME, SKID) else 0.86 + 0.14 * O(t, SKID, STOP)
	end
	local q = { Length = 1.78, Light = LATE, Name = 0.24, Place = { 0.5, 0.79 }, Word = blown }
	-- one take: he is off, the lens turns after him and finds the tracks, and out of the depth he is back already
	local L = V(0.8, 2.6, -15.2)
	q.Shots = { { At = 0, Mm = 27, Hand = 0.5, Ease = "Linear", Cam = function()
		local t = f.Film.T
		return f.S * (L + V(0, 0.3, -1.7) * (1 - E(t, GO + 0.1, TURN + 0.3)) + V(0.5, 0.3, -0.7) * dying(t, GO, 5) + V(0, 0, 0.8) * R(t, 0, GO))
	end, Look = function()
		local t = f.Film.T
		local a = math.rad(8 - 177 * E(t, TURN, TURN + 0.46)) -- half round, over the side he went off to
		return f.S * (L + V(math.sin(-a) * 10, 0.1 - 0.5 * E(t, GO + 0.1, TURN + 0.3), math.cos(a) * 10)):Lerp(stop + V(2.6, 0.2, 0), E(t, SKID - 0.25, STOP + 0.05))
	end } }
	q.Still = { { At = 0, Cam = V(0.8, 2.8, -16.6), Look = here - V(0, 0.3, 0), Mm = 27 }, { At = COME, Cam = V(0.8, 2.5, -14.6), Look = stop + V(2.6, 0.2, 0), Mm = 27 } }
	q.Pose = { { 0, "tsSet" }, { GO - 0.1, "tsGo", 0.1 }, { COME, "tsDash", 0.02 }, { COME + 0.1, "tsDash2", 0.08 }, { COME + 0.22, "tsDash", 0.08 }, { SKID - 0.05, "tsSkid", 0.12 }, { STOP, "tsSway", 0.2 } }
	q.Wings = { { 0, "ride" }, { SKID - 0.05, "flare" } }

	-- what he leaves behind: his double in dust, burning tracks, sods that jump up either side of his way
	local dust = dustman(f.Tier)
	local function offAt(u) -- the second he passed there
		return GO + 0.3 * u
	end
	local fire = tracks(f.S, off, 13, 0.04, 1, offAt, 1.5, 3)
	local burnt = tracks(f.S, home, 26, 0.2, 0.93, function(u)
		return COME + (SKID - COME) * u / 0.86
	end, 1.5, 1)
	local rows = if f.Calm then 0 else 9
	local sods = flock(f.S, rows * 2 + 12, function(i)
		return sod(0.8 + 0.9 * rnd(i, 1), i % 3 == 0)
	end, function(i, t)
		local s = if i % 2 == 0 then 1 else -1
		if i > rows * 2 then -- two furrows before his heels
			local t0 = SKID + (STOP - SKID) * 0.7 * (i - rows * 2) / 12
			return thrown(t, t0, home(come(t0)) * V(1, 0, 1) + V(s * 0.8, -0.4, 0.9), V(s * (3 + 5 * rnd(i, 3)), 9 + 8 * rnd(i, 4), 8 + 10 * rnd(i, 5)), V(4 * rnd(i, 6), 2, 4 * rnd(i, 7)), 0.5, 1.6)
		end
		local u = 0.08 + 0.84 * math.ceil(i / 2) / rows
		local p, p2 = off(u), off(u + 0.02)
		local side = (p2 - p).Unit:Cross(Vector3.yAxis) * s
		return thrown(t, offAt(u), p * V(1, 0, 1) + side * 1.7 - V(0, 0.6, 0), side * (4 + 5 * rnd(i, 3)) + V(0, 11 + 9 * rnd(i, 4), 0), V(3 * rnd(i, 6), 2, s * -4 * rnd(i, 7)), 0.6, 1.5)
	end, 2.4)
	-- the dust he outran rolls in after him, past him and past the lens
	local roll = flock(f.S, if f.Calm then 0 else 14, function(i)
		local b = FlightFilm.Cloud(if i % 2 == 0 then "Wad1" else "Wad2", 0.15 + 0.1 * rnd(i, 1), f.S * CFrame.new(0, -90, 0), C(255, 238, 206)) or part("Wad", V(2, 2, 2), SOIL, Enum.PartType.Ball, Enum.Material.SmoothPlastic)
		b.Transparency = 0.35
		return b
	end, function(i, t)
		local x = t - SKID - 0.02 - 0.24 * rnd(i, 2)
		if x < 0 or x > 1.15 then
			return nil
		end
		local s = if i % 2 == 0 then 1 else -1
		local z = -15 + (31 + 9 * rnd(i, 3)) * (1 - (1 - x / 1.15) ^ 1.5)
		return CFrame.new(stop.X + s * (1.6 + 5 * rnd(i, 4) + 3 * x) - 0.8 * math.min(z - 2, 0), 0.5 + 1.6 * rnd(i, 5) * E(x, 0, 0.5), stop.Z + z) * CFrame.Angles(-4 * x, i * 1.9, s * x)
	end, 3, 1.7)

	q.Cues = {
		{ At = 0, Sfx = "RiserReverse", Opts = { Land = GO, Volume = 0.6 } },
		{ At = GO, Shake = { 1.5, 0.45 }, Sfx = "HitBoom", Opts = { Volume = 0.8 }, Do = function()
			FlightFilm.Emit("WfRing", f.S * CFrame.new(here.X, 0.7, here.Z) * CFrame.Angles(0, math.pi, 0)) -- away from the lens
		end },
		{ At = GO, Sfx = "ZapDash" }, { At = GO, Sfx = "WhooshBy", Opts = { Land = 0.08 } },
		{ At = TURN, Sfx = "WhipPan", Opts = { Volume = 0.7 } },
		{ At = COME, Sfx = "SpeedRush", Opts = { Volume = 0.9 } },
		{ At = SKID, Sfx = "HeelSkid" }, { At = SKID, Shake = { 0.9, 0.4 }, Sfx = "RockDebris", Opts = { Volume = 0.7 } }, { At = SKID, Sfx = "WingUnfurl", Opts = { Volume = 0.7 } },
		{ At = SKID + 0.1, Sfx = "WhooshBig", Opts = { Land = 0.2, Volume = 0.7 }, Do = function() puff("WfDust", f.S * CFrame.new(stop.X, 0.4, stop.Z - 5), 0.8) end },
		{ At = STOP, Sfx = "BodyThud", Opts = { Volume = 0.5 }, Do = function() puff("WfDust", f.S * CFrame.new(stop.X, 0.3, stop.Z), 0.5) end },
	}
	for k = 0, 4 do -- his plume, far off and nearer
		local at = COME + (SKID - COME) * k / 5
		table.insert(q.Cues, { At = at, Do = function()
			puff("WfWake", f.S * CFrame.new(home(come(at)) * V(1, 0, 1) + V(0, 0.6, 0)), 1.2)
		end })
	end

	local dashed, set0 = false, CFrame.new(here) * CFrame.Angles(0, -0.32, 0)
	q.Step = function(t, clock)
		-- the gate only looks on: his wind tears at it
		local gust = dying(t, GO, 3)
		m.Whirl, m.Turn, m.Jolt = 1, clock * 2 + 6 * (1 - gust), 0.4 * gust
		m.Beat, m.Splay, m.Heat, m.Lamp = -0.7 * gust * math.cos(t * 9), 0.2 * gust, 0.3 + 0.6 * gust, 0.4 + gust
		m.Draw(clock)
		if dashed then
			dust(nil, R(t, GO + 0.14, GO + 0.9))
		elseif t >= GO then -- his double takes his place, posed as he was in the frame before
			dust(f.S * set0, 0)
			dashed = true
		end
		fire(t)
		burnt(t)
		sods(t)
		roll(t)
		if t < GO then
			return set0, true
		elseif t < COME then
			return CFrame.new(0, -40, 0)
		end
		local u = come(t)
		local ahead = home(math.min(u + 0.01, 1)) - home(math.max(u - 0.01, 0))
		local face = math.atan2(-ahead.X, -ahead.Z)
		return CFrame.new(home(u)) * CFrame.Angles(0, face + ((if face < 0 then -math.pi else math.pi) + 0.25 - face) * E(t, SKID - 0.1, SKID + 0.06), 0), true -- he throws himself across his way
	end
	return q
end

FILM.TopSpeed2 = function(f)
	local m, stand = f.m, f.Stand
	local LEFT, RIGHT, BACK, NOSE = 0.02, 0.56, 1.1, 1.2
	local k = WorldConfig.PLOT_SIZE.X / 44
	local post = V(7 * k - TR.Rig.X, 0, -TR.Rig.Z - 21 * k) -- the post of the pen's fence at the far side of the way in
	local eye = V(8.5, 2.9, -8.5) -- where the lens stands
	local nose = V(9.6, 0, -2.4) -- where he ends, right before it
	-- his three places: on the lawn beside the post, on the gate's highest stone, before the lens
	local function facing(p, to)
		return CFrame.lookAt(p, V(to.X, p.Y, to.Z))
	end
	local lean = facing(post, eye) * CFrame.new(-2.3, stand, 0) -- his right hand on it
	local seat = facing(V(0.3, m.Crown + 1.62, -0.5), V(5, 0, -8.5))
	local last = facing(nose, eye) * CFrame.new(0, stand, 0)
	local q = { Length = 1.78, Light = { ClockTime = 13.4, Brightness = 2.4, ExposureCompensation = -0.05 }, Name = 0.1, Place = { 0.5, 0.79 } }
	q.Word = function(l, size, x, at) -- it hangs behind every whip of the lens and springs back
		local t = f.Film.T
		local pull = bump(t, RIGHT, 0.12, 0.3) - bump(t, BACK, 0.1, 0.3)
		size.Scale = back(x / 0.26)
		l.Position, l.Rotation = UDim2.fromScale(at[1] - 0.09 * pull, at[2]), 7 * pull
	end
	-- one take from one spot: the empty lawn; whipped to the left, there he is; to the right, there too; and back
	local views = { { V(8.6, 2.7, -9), V(5.4, 1.7, 0), 34 }, { V(9.6, 2.9, -5.6), post + V(-1.1, 2.7, 0), 50 }, { V(7.4, 2.4, -9.4), V(0.4, m.Crown + 0.6, -0.4), 37 }, { V(8.5, 4, -7.2), nose + V(0.35, 3.75, 0), 27 } }
	local function whip(t) -- which view: 1 to 4, and between them on the way
		return 1 + E(t, LEFT, LEFT + 0.18) + E(t, RIGHT, RIGHT + 0.2) + E(t, BACK, BACK + 0.14)
	end
	local take = { At = 0, Hand = 0.4, Ease = "Linear" }
	take.Cam = function()
		local t = f.Film.T
		local u = whip(t)
		local n = math.min(math.floor(u), 3)
		return f.S * (views[n][1]:Lerp(views[n + 1][1], u - n) + (last.LookVector * 1.5 + V(0, 0.25, 0)) * O(t, NOSE, NOSE + 0.22) * (0.75 + 0.25 * math.cos(9 * math.max(t - NOSE, 0))))
	end
	take.Look = function() -- the views' own directions are turned from one to the next: a way through the point between two would dip into the lawn
		local u = whip(f.Film.T)
		local n = math.min(math.floor(u), 3)
		local a, b = (views[n][2] - views[n][1]).Unit, (views[n + 1][2] - views[n + 1][1]).Unit
		take.Mm = views[n][3] + (views[n + 1][3] - views[n][3]) * (u - n)
		return take.Cam() + f.S:VectorToWorldSpace(a:Lerp(b, u - n)) * 10
	end
	q.Shots = { take }
	q.Still = {}
	for i, at in { 0, RIGHT, BACK } do
		local v = views[i + 1]
		q.Still[i] = { At = at, Cam = if i == 3 then v[1] + last.LookVector * 1.5 else v[1], Look = v[2], Mm = v[3] }
	end
	q.Pose = { { 0, "wyWave" }, { 0.16, "wyWave2", 0.1 }, { 0.28, "wyWave", 0.1 }, { 0.4, "wyWave2", 0.1 }, { RIGHT + 0.1, "wySit", 0.02 }, { 0.76, "wySit2", 0.16 }, { 0.94, "wySit", 0.16 }, { NOSE - 0.04, "wyNose", 0.02 }, { 1.48, "wyNose2", 0.14 } }
	q.Wings = { { 0, "ride" }, { NOSE - 0.04, "flare" } }

	-- what he leaves behind: burning tracks from the lens to the fence and from the fence to the gate, and turf that is still in the air
	local first = tracks(f.S, FlightFilm.Path({ V(8.6, 0, -4.5), V(11, 0, 2), V(15.6, 0, 11) }), 9, 0, 1, function(u) return -0.12 + 0.08 * u end, 0.8, 1)
	local second = tracks(f.S, FlightFilm.Path({ V(15.4, 0, 10.6), V(10.6, 0, 2.4), V(5, 0, -2.6), V(1.6, 0, -3.4) }), 12, 0, 1, function(u) return RIGHT - 0.04 + 0.1 * u end, 0.9, 1)
	local turf = flock(f.S, if f.Calm then 0 else 26, function(i)
		return sod(0.2 + 0.45 * rnd(i, 1), i % 2 == 0)
	end, function(i, t)
		local spin = V(8 * (rnd(i, 5) - 0.5), 6 * rnd(i, 6), 8 * (rnd(i, 7) - 0.5))
		if i <= 10 then -- where he stood a moment ago
			return thrown(t, -0.1 - 0.08 * rnd(i, 2), V(8.4 + 2 * rnd(i, 3), 0.2, -3.6 + 2 * rnd(i, 4)), V(5 * (rnd(i, 8) - 0.3), 12 + 9 * rnd(i, 9), 7 * rnd(i, 10)), spin, 0.2, 1)
		elseif i <= 16 then
			return thrown(t, RIGHT - 0.06, post + V(-2.4 * rnd(i, 3), 0.2, -1 - 2 * rnd(i, 4)), V(-7 * rnd(i, 8), 10 + 8 * rnd(i, 9), -6 * rnd(i, 10)), spin, 0.2, 1.1)
		end
		return thrown(t, NOSE - 0.02, V(nose.X - 1.5 + 3 * rnd(i, 3), 0.2, nose.Z + 0.6 * rnd(i, 4)), V(6 * (rnd(i, 8) + 0.2), 9 + 7 * rnd(i, 9), 3 * rnd(i, 10)), spin, 0.2, 1.2)
	end, 1.8, 1.6)

	q.Cues = {
		{ At = 0, Sfx = "ZapDash", Opts = { Volume = 0.6 } },
		{ At = LEFT, Sfx = "WhipPan", Opts = { Volume = 0.9 } }, -- no dust here: a puff that drifts before his black legs turns them to stone
		{ At = q.Name, Sfx = "SpeedRush", Opts = { Volume = 0.4 } },
		{ At = RIGHT - 0.04, Sfx = "ZapDash", Opts = { Volume = 0.8, Pitch = 1.1 }, Do = function() puff("WfDust", f.S * CFrame.new(lean.Position * V(1, 0, 1) + V(0, 0.5, 0)), 1) end },
		{ At = RIGHT, Sfx = "WhipPan", Opts = { Volume = 1, Pitch = 1.08 } },
		{ At = BACK - 0.02, Sfx = "WhipPan", Opts = { Volume = 1, Pitch = 1.16 } },
		{ At = NOSE, Shake = { 0.8, 0.35 }, Sfx = "WhooshFast", Opts = { Volume = 0.8 } }, { At = NOSE, Sfx = "HeelSkid" },
	}

	q.Step = function(t, clock)
		local there = dying(t, RIGHT + 0.12, 5) -- he has landed on it
		m.Beat, m.Heat, m.Lamp, m.Whirl, m.Turn, m.Jolt = 0.14 * math.sin(clock * 1.8) + 0.4 * there, 0.4, 0.7, 1, clock * 2, 0.25 * there
		m.Draw(clock)
		first(t)
		second(t)
		turf(t)
		if t < RIGHT + 0.1 then
			return lean, true
		elseif t < NOSE - 0.04 then
			return seat * CFrame.Angles(0, 0, 0.03 * math.sin(9 * t)), false
		end
		return last * CFrame.new(-2.2 * (1 - O(t, NOSE - 0.04, NOSE + 0.12)), 0, 0), true
	end
	return q
end

FILM.TopSpeed3 = function(f)
	local m, stand = f.m, f.Stand
	local OFF, GONE = 0.3, 0.98
	local function way(x, z) -- (before pen 7 the gift stand is in the way: he goes round on the other side)
		return V(if f.Side > 0 then 8 - x else x, stand, z)
	end
	local wait, pad = way(1.6, -30), f.Pad * V(1, 0, 1)
	local ready = CFrame.new(wait) * CFrame.Angles(0, 0.1 * f.Side, 0)
	local q = { Length = 1.12, Light = LATE, Name = 0.36, Place = { 0.5, 0.79 }, Word = blown }
	q.Shots = { { At = 0, Cam = { way(-6.4, -39.4) - V(0, stand - 0.8, 0), way(-4.4, -41.4) - V(0, stand - 0.7, 0) }, Look = { wait + V(0, -0.2, 1), wait + V(0, 0, -5.4) }, Mm = { 27, 20 }, Hand = 0.4, Roll = { 7, 3 } } }
	q.Slow = { { At = OFF + 0.02, Speed = 0.16, For = 0.75, In = 0.05, Out = 0.06 } }
	q.Still = { { At = 0, Cam = way(-5.4, -39.6) - V(0, stand - 0.8, 0), Look = wait + V(0, -0.5, -2), Mm = 22 } }
	q.Pose = { { 0, "tsSet" }, { OFF - 0.1, "tsGo", 0.12 }, { OFF + 0.1, "tsDash2", 0.12 }, { OFF + 0.26, "tsDash", 0.14 }, { OFF + 0.42, "tsDash2", 0.14 } }
	q.Wings = { { 0, "ride" } }
	local dust = dustman(f.Tier)
	local fire = tracks(f.S, FlightFilm.Path({ wait, way(1.4, -42), way(-4, -53), pad + V(29 * f.Side, stand, 4), pad + V(26 * f.Side, stand, -26) }), 18, 0.02, 0.9, function(u) return OFF + 0.02 + 0.75 * u ^ 0.6 end, 2.6, 2)
	q.Cues = {
		{ At = 0, Sfx = "RiserShort", Opts = { Land = OFF, Volume = 0.7 } },
		{ At = OFF, Shake = { 1.6, 0.5 }, Sfx = "HitBoom", Do = function()
			FlightFilm.Emit("WfRing", f.S * CFrame.new(wait.X, 0.7, wait.Z) * CFrame.Angles(0, math.pi, 0)) -- it flies off behind him
			puff("WfDust", f.S * CFrame.new(wait.X, 0.4, wait.Z + 1.5), 0.5)
		end },
		{ At = OFF, Sfx = "HitThunder1", Opts = { Volume = 0.5 } },
		{ At = GONE - 0.1, Sfx = "ZapDash" }, { At = GONE, Sfx = "WhooshBy", Opts = { Land = 0.08 } },
	}

	local dashed = false
	q.Step = function(t, clock)
		m.Whirl, m.Turn, m.Heat, m.Lamp = 1, clock * 2, 0.3, 0.4
		m.Draw(clock)
		if dashed then
			dust(nil, R(t, OFF + 0.14, OFF + 1.1))
		elseif t >= OFF then -- his double takes his place, posed as he was in the frame before
			dust(f.S * ready, 0)
			dashed = true
		end
		fire(t)
		if t < OFF then
			return ready, true
		elseif t < GONE then -- slow motion: three long strides past the lens
			local u = R(t, OFF, GONE)
			return CFrame.new(wait + V(0.6 * u, 0.5 * math.abs(math.sin(u * 7)), -1.5 * u - 14 * u * u)) * CFrame.Angles(0, -0.04, 0)
		end
		return CFrame.new(0, -40, 0)
	end
	return q
end

-- all round the horizon isles come up with him, before a sky that turns violet: up(t) = 0..1
local function isles(f, up)
	return weather(f.S, 14, function(i)
		return if i <= 7 then "TieredIsle" elseif i % 2 == 0 then "Puff1" else "Bank", if i <= 7 then V(34, 27, 20) * (0.8 + 0.7 * rnd(i, 1)) elseif i % 2 == 0 then V(82, 36, 39) else V(140, 36, 43)
	end, function(i, t)
		local c, u = if f.Calm then 0 else t, if f.Calm then 1 else up(t)
		if i <= 7 then
			return across(dome(i * 51.4 + 0.8 * c, -7 + (13 + 6 * rnd(i, 3)) * u + 0.6 * math.sin(0.9 * c + i), 150 + 40 * rnd(i, 2))) * CFrame.Angles(0.08 * math.sin(0.7 * c + i), i, 0.1 * math.sin(0.8 * c + 2 * i)), WHITE
		end
		return across(dome(i * 51.4 - 26 + 0.8 * c, 5 + 7 * rnd(i, 4) + 4 * u, 270)), C(236, 238, 250):Lerp(C(206, 166, 255), u)
	end)
end

FILM.Glide1 = function(f)
	local m, stand = f.m, f.Stand
	local OFF, LIE, REST = 0.08, 0.96, 1.26 -- his shoes leave the lawn; he lies back; the golden feather comes down
	local here = V(f.Free, 0, -19) -- the lawn under him: a lens that goes all the way round him has room there
	local q = { Length = 1.9, Light = DUSK, Name = 0.16, Place = { 0.5, 0.79 }, Word = floated }
	-- how high he is, the lens round him (degrees from the plaza's side toward his right, studs off, studs over the lawn) and what it looks at (from
	-- his middle): one way without a cut, from his shoes past his face to the open sky, where he turns his feet toward the plaza's side
	local K = { 0, 0.26, 0.76, 1.34, q.Length }
	local rise = FlightFilm.Path({ V(0, 0), V(0, 0.3), V(0, 3), V(0, 6.6), V(0, 7.4) }, K)
	local ring = FlightFilm.Path({ V(-34, 8.6, 1.2), V(-19, 8.4, 1.7), V(12, 8, 5.2), V(84, 9 * f.Wide, 11.4), V(134, 8.2 * f.Wide, 11.4) }, K)
	local aim = FlightFilm.Path({ V(0, -0.5, 0), V(0, -0.3, 0), V(0, 1, 0), V(0.4, 0, -0.4), V(1.1, 0.2, -1.1) }, K)
	local function at(t)
		return here + V(0, stand + rise(t).Y + 0.12 * math.sin(1.9 * t) * R(t, OFF, OFF + 1), 0)
	end
	q.Shots = { { At = 0, Mm = 27, Hand = 0.12, Ease = "Linear", Grade = DREAM, Cam = function()
		local e = ring(f.Film.T)
		return f.S * (here + V(math.sin(e.X * D) * e.Y, e.Z, -math.cos(e.X * D) * e.Y))
	end, Look = function()
		return f.S * (at(f.Film.T) + aim(f.Film.T))
	end } }
	local function view(from, t, far) -- Reduced Motion: two stops on the way, wide enough for him to rise in them
		local e = ring(t)
		return { At = from, Mm = 23, Grade = DREAM, Cam = here + V(math.sin(e.X * D) * e.Y * far, e.Z, -math.cos(e.X * D) * e.Y * far), Look = at(t) + aim(t) }
	end
	q.Still = { view(0, 0.6, 1.4), view(LIE + 0.2, q.Length, 1) }
	q.Pose = { { 0, "glToes" }, { 0.1, "glPaddle", 0.14 }, { 0.3, "glPaddle2", 0.16 }, { 0.52, "glOops", 0.16 }, { 0.76, "glEase", 0.2 }, { LIE, "glLie", 0.42 }, { 1.56, "glLie2", 0.16 }, { 1.74, "glLie", 0.16 } }
	q.Wings = { { 0, "ride" }, { OFF + 0.3, "hover" }, { LIE + 0.1, "lie" } }

	-- what the lawn lets go of, the nearest to him first: clods, feathers, and one golden feather that ends where he does
	local n = if f.Calm then 14 else 40
	local loose = flock(f.S, n, function(i)
		return if i % 3 == 0 then plume(0.4 + 0.35 * rnd(i, 9), if i % 6 == 0 then GOLD else C(240, 232, 255)) else sod(0.35 + 1.3 * rnd(i, 1) ^ 2, i % 2 == 0)
	end, function(i, t)
		local a, r = i * 2.4, 1.5 + 13 * (i / n) ^ 0.8
		local x = math.max(t - OFF + 0.15 - 0.025 * r - 0.3 * rnd(i, 2), 0)
		return CFrame.new(here.X + math.cos(a + 0.05 * x) * (r + 0.25 * x), -0.75 + (3.4 + 1.6 * rnd(i, 3)) * x * R(x, 0, 0.5) + 0.3 * math.sin(1.3 * t + i) * R(x, 0, 1), here.Z + math.sin(a + 0.05 * x) * (r + 0.25 * x))
			* CFrame.Angles(0.7 * x * (rnd(i, 4) - 0.3), a + 0.5 * x, 0.8 * x * (rnd(i, 5) - 0.4))
	end, 1.6, 1.6)
	local lead = flock(f.S, 1, function()
		return plume(0.5, GOLD)
	end, function(_, t)
		local down, a, r = E(t, REST, q.Length - 0.1), 1.9 * t + 2.2, 2.1 - 0.5 * R(t, 0, LIE)
		local p = V(here.X - 1.5, 0.16, here.Z - 1.2):Lerp(at(t) + V(math.cos(a) * r, 0.7 + 1.1 * math.sin(0.9 * t), math.sin(a) * r), E(t, OFF - 0.2, OFF + 0.7))
		p = p:Lerp(at(t) + V(2.2, 3 - 1.4 * down, 0.2 + 0.5 * math.sin(5 * down)), E(t, LIE, REST)):Lerp(at(t) + V(0, 0.02, 0.9), down) -- onto his chest, from over his feet: not past his face
		local air = 1 - down
		return CFrame.new(p) * CFrame.Angles(0.5 * math.sin(2.6 * t) * air, 1.2 + 1.4 * t * air, 0.6 * math.cos(2.2 * t) * air)
	end, 0)
	local sky = isles(f, function(t)
		return E(t, OFF, q.Length - 0.6)
	end)

	q.Cues = {
		{ At = 0, Sfx = "WhooshLow", Opts = { Volume = 0.6, Pitch = 1.2 } },
		{ At = OFF, Sfx = "GlideShimmer", Opts = { Volume = 0.9 }, Do = function()
			FlightFilm.Emit("WfLift", f.S * CFrame.new(here + V(0, 0.4, 0)), f.Color)
		end },
		{ At = q.Name, Sfx = "SparkleRise", Opts = { Volume = 0.7 } },
		{ At = LIE - 0.2, Sfx = "WingUnfurl", Opts = { Volume = 0.5, Pitch = 1.2 } },
		{ At = REST, Sfx = "HarpGliss", Opts = { Volume = 0.6 }, Do = function()
			FlightFilm.Emit("WfSettle", f.S * CFrame.new(at(REST)), f.Color)
		end },
	}

	q.Step = function(t, clock)
		-- the gate lets go of its own stones a little, far behind him
		local up, air = E(t, OFF, q.Length), R(t, OFF, OFF + 1)
		m.Loose, m.Free, m.Up = 0.55 * up, 0.55 * up, 1.6 * up
		m.Beat, m.Heat, m.Lamp = 0.12 * math.sin(clock * 1.6), 0.3, 0.5
		m.Whirl, m.Turn = 1 - up, clock * 1.5
		m.Draw(clock)
		loose(t)
		lead(t)
		sky(t)
		return CFrame.new(at(t)) * CFrame.Angles(0, -1.2 * E(t, LIE - 0.25, LIE + 0.8), 0) * CFrame.Angles(0.04 * math.sin(1.3 * clock) * air, 0, 0.05 * math.sin(1.1 * clock) * air), t < OFF
	end
	return q
end

FILM.Glide2 = function(f)
	local m, stand = f.m, f.Stand
	local BLOW, DOWN = 0.56, 1.36
	local F = CFrame.new(11.75, 0, -14) * CFrame.Angles(0, 3.6, 0) -- where the two come down, the plaza far behind them; the lens is on his -Z
	local side = 3.8 -- the feather is on his right, so many studs off
	local q = { Length = 1.72, Light = { ClockTime = 7.4, Brightness = 2.3, ExposureCompensation = 0 }, Name = 0.08, Place = { 0.5, 0.82 } }
	q.Word = function(_, size, x)
		size.Scale = O(x, 0, 0.45)
	end
	local function high(t) -- both sink alike, slower and slower
		return 4.6 * (1 - R(t, 0, DOWN)) ^ 1.25
	end
	local function rock(t) -- and rock alike, as a feather does
		return R(DOWN - t, 0, 0.5)
	end
	local function lensAt(t)
		return F * V(3.2 - 1.6 * R(t, 0, q.Length), 1.5 + 0.96 * high(t), -11.8)
	end
	local function lookAt(t)
		return F * V(1.4, 1.75 + high(t), 0)
	end
	q.Shots = { { At = 0, Mm = 30, Hand = 0.15, Ease = "Linear", Cam = function()
		return f.S * lensAt(f.Film.T)
	end, Look = function()
		return f.S * lookAt(f.Film.T)
	end } }
	q.Still = { { At = 0, Mm = 24, Cam = lensAt(0.8), Look = lookAt(0.8) } }
	q.Pose = { { 0, "lvLook" }, { 0.28, "lvIn", 0.2 }, { BLOW, "lvBlow", 0.09 }, { 0.82, "lvUp", 0.2 }, { 1.12, "lvLook", 0.2 }, { DOWN + 0.06, "lvDown", 0.18 } }
	q.Wings = { { 0, "ride" } }

	local cloud = flock(f.S, 1, function() -- the little cloud they both come out of
		return FlightFilm.Cloud("Wad1", 1, f.S * CFrame.new(0, -90, 0), WHITE) or part("Wad", V(9, 6, 9), WHITE, Enum.PartType.Ball, Enum.Material.SmoothPlastic)
	end, function()
		return F * CFrame.new(1.7, 10.3, 0.4) * CFrame.Angles(0, 0.5, 0)
	end, 0)
	local leaf = flock(f.S, 1, function()
		return plume(1, GOLD)
	end, function(_, t) -- its place beside him
		local hop, air = bump(t, BLOW + 0.05, 0.24, DOWN - BLOW - 0.29), rock(t)
		return F * (CFrame.new(side + 0.5 * math.sin(3.1 * t + 0.6) * air + 0.3 * hop, 0.16 + high(t) + 1.5 * R(DOWN - t, 0, 0.9) + 1.5 * hop, -0.7) * CFrame.Angles(-1 * air - 0.5 * hop, 0.4 + 5 * hop, 0.55 * math.cos(3.1 * t + 0.6) * air))
	end, 0)
	local breath = flock(f.S, if f.Calm then 0 else 7, function(i)
		return FlightFilm.Cloud("Bit", 0.16 + 0.16 * rnd(i, 1), f.S * CFrame.new(0, -90, 0), WHITE) or part("Bit", V(0.2, 0.2, 0.2), WHITE, nil, Enum.Material.SmoothPlastic)
	end, function(i, t)
		local x = t - BLOW - 0.04 - 0.02 * i
		if x < 0 or x > 0.3 then
			return nil
		end
		local a, b = V(1.2, high(BLOW) + 2.5, -0.95), V(side - 0.6, high(BLOW) + 1.5, -0.8)
		return F * (CFrame.new(a:Lerp(b, O(x, 0, 0.26)) + V(0, 0.5 * (rnd(i, 2) - 0.3), 0.5 * (rnd(i, 3) - 0.5)) * (1 + 4 * x)) * CFrame.Angles(6 * x, i, 5 * x))
	end, 1)
	-- small down that hangs in the air, near and far: they sink past it
	local fluff = flock(f.S, if f.Calm then 0 else 10, function(i)
		return plume(0.16 + 0.2 * rnd(i, 9), if i % 4 == 0 then C(255, 214, 236) else WHITE)
	end, function(i, t)
		local s = if i % 2 == 0 then 1 else -1
		local at = V(1 + s * (3.4 + 4.5 * rnd(i, 1)) + 0.4 * math.sin(1.7 * t + i), 1.5 + 7 * rnd(i, 2) - 0.7 * t, -5 + 12 * rnd(i, 3))
		return F * (CFrame.new(at) * CFrame.Angles(0.7 * math.sin(2 * t + i), i + 0.6 * t, 0.7 * math.cos(1.7 * t + 2 * i)))
	end, 1.5, 1)
	local sun = torch(V(0, -90, 0), V(0, -90, 1), 1.4)

	q.Cues = {
		{ At = 0, Sfx = "GlideShimmer", Opts = { Volume = 0.8 } },
		{ At = q.Name, Sfx = "HarpNote", Opts = { Volume = 0.3 } },
		{ At = 0.3, Sfx = "BreathIn", Opts = { Volume = 0.6, Pitch = 1.2 } },
		{ At = BLOW, Sfx = "BreathPuff" }, { At = BLOW + 0.05, Sfx = "FeatherFlutter", Opts = { Volume = 0.6, Pitch = 1.2 } },
		{ At = DOWN, Sfx = "HarpGliss", Opts = { Volume = 0.55 }, Do = function()
			FlightFilm.Emit("WfSettle", f.S * F * CFrame.new(0, 0.6, 0.6), f.Color)
		end },
		{ At = DOWN, Sfx = "MoonStep", Opts = { Volume = 0.6 } },
	}

	q.Step = function(t, clock)
		m.Beat, m.Heat, m.Lamp, m.Whirl, m.Turn = 0.1 * math.sin(clock * 1.4), 0.3, 0.5, 1, clock * 1.5
		m.Draw(clock)
		cloud(t)
		leaf(t)
		breath(t)
		fluff(t)
		local air = rock(t)
		sun.CFrame = f.S * F * CFrame.lookAt(V(4, 4 + high(t), -9), V(0.4, 2.2 + high(t), 0))
		return F * CFrame.new(0.4 * math.sin(3.1 * t) * air, stand + high(t), 0) * CFrame.Angles(0, 0, 0.12 * math.cos(3.1 * t) * air), true -- his crossed legs, not his hips, are what sinks to the lawn
	end
	return q
end

FILM.Glide3 = function(f)
	local m, stand = f.m, f.Stand
	local BLOW = { 0.04 }
	local q = { Length = 1.6, Light = DUSK, Name = 0.1, Place = { 0.5, 0.82 }, Word = floated }
	local function at(t) -- out over the lawn on the gate's wind, a little higher all the way
		return V(f.Free + 0.5 * math.sin(1.6 * t), stand + 6.6 + 1.6 * t, -11 - 10 * O(t, -0.3, 1.9))
	end
	local function eye(t) -- the lens flies on before him and falls back to his side: his face, then all of him, stretched out
		local a, far = math.rad(-16 + 84 * E(t, 0.05, q.Length + 0.3)), (7.2 + 2.6 * E(t, 0.1, q.Length)) * f.Wide
		return at(t) + V(math.sin(a) * far, -1.9 + 3 * E(t, 0.1, q.Length), -math.cos(a) * far)
	end
	q.Shots = { { At = 0, Mm = { 25, 23 }, Hand = 0.2, Ease = "Linear", Grade = DREAM, Roll = { -6, 3 }, Cam = function()
		return f.S * eye(f.Film.T)
	end, Look = function()
		return f.S * (at(f.Film.T) + V(0, 0.4, 0))
	end } }
	q.Still = { { At = 0, Mm = 22, Grade = DREAM, Cam = eye(1), Look = at(0.8) } }
	q.Pose = { { 0, "glWide" } }
	q.Wings = { { 0, "hover" } }
	-- small down that hangs in the air: he and the lens fly past it
	local fluff = flock(f.S, if f.Calm then 0 else 14, function(i)
		return plume(0.2 + 0.3 * rnd(i, 9), if i % 3 == 0 then GOLD else C(240, 232, 255))
	end, function(i, t)
		local s = if i % 2 == 0 then 1 else -1
		return CFrame.new(f.Free + s * (2.5 + 7 * rnd(i, 1)), stand + 4 + 8 * rnd(i, 2) + 0.4 * math.sin(1.7 * t + i), -8 - 24 * i / 14) * CFrame.Angles(0.7 * math.sin(2 * t + i), i + 0.6 * t, 0.7 * math.cos(1.7 * t + 2 * i))
	end, 1.5, 1.6)
	local sky = isles(f, function(t)
		return E(t, 0, q.Length - 0.3)
	end)
	q.Cues = {
		{ At = 0, Sfx = "GlideWind", Opts = { Volume = 0.6 } }, { At = 0, Sfx = "GlideShimmer", Opts = { Volume = 0.8 } },
		{ At = q.Name, Sfx = "SparkleRise", Opts = { Volume = 0.7 } },
		{ At = 0.9, Sfx = "HarpGliss", Opts = { Volume = 0.6 } },
	}
	blowCues(f, q.Cues, BLOW)

	q.Step = function(t, clock)
		beats(m, t, BLOW)
		m.Whirl, m.Turn = 1, clock * 3
		m.Draw(clock)
		fluff(t)
		sky(t)
		return CFrame.new(at(t)) * CFrame.Angles(0.05 * math.sin(2.1 * t), 0, 0.16 * math.sin(2.4 * t + 0.6)), false
	end
	return q
end

------------------------------------------------------------------------------------------------ the pen's next look

FILM.Grow1 = function(f)
	local m, n, stand = f.m, f.n, f.Stand
	local CRACK, BREAK, LIFT, SEAT, FAN, SPARK, LAST = 0.5, 1, 1.86, 2.66, 2.82, 3.36, 3.86
	local big, deep = n.Top / 9.2, n.Top + 5 -- the lens stands farther off for the tall one; so far down, its folded wings are under the lawn too
	local top = n.Crown + stand -- he, on its highest stone
	local q = { Length = 5.7, Light = { ClockTime = 17.2, Brightness = 1.8, ExposureCompensation = -0.18, OutdoorAmbient = C(150, 128, 150), Ambient = C(90, 76, 96) }, Name = 4.26, Place = { 0.5, 0.79 } }
	q.Word = function(l, _, x, at) -- it breaks up out of the ground, in three jolts
		local up = 0.42 * O(x, 0, 0.12) + 0.3 * O(x, 0.2, 0.32) + 0.28 * O(x, 0.4, 0.52)
		l.Position = UDim2.fromScale(at[1] + 0.006 * math.sin(70 * x) * (1 - E(x, 0.4, 0.62)), at[2] + 0.4 * (1 - up) - 0.02 * bump(x, 0.42, 0.08, 0.14))
		l.Rotation = 2.5 * (1 - O(x, 0, 0.12)) - 5 * bump(x, 0.02, 0.08, 0.2) + 4 * bump(x, 0.22, 0.08, 0.2)
	end
	local function him()
		return f.At.Position
	end
	q.Shots = {
		{ At = 0, Cam = { V(0.5, 0.35, -2), V(0.2, 0.5, -1.7) }, Look = { V(0, 5.6, 0.7), V(0, 5.8, 0.4) }, Mm = { 21, 25 }, Hand = 0.3, Roll = { -5, 4 } },
		{ At = BREAK - 0.06, Cam = { V(9 * f.Side, 1, -11.4) * big, V(7.8 * f.Side, 3, -11.8) * big }, Look = { V(0, 3, 0), V(0, 0.55 * top, 0) }, Mm = { 23, 21 }, Hand = 0.5, Roll = { 3, -2 } },
		{ At = LIFT, Cam = function()
			local t = f.Film.T
			local u = E(t, LIFT, LAST - 0.3)
			return f.S * (him() * V(1, 0.6, 1) + V(5.6 - 3.4 * u, 0.4 * top * R(t, LIFT, SEAT) - 0.8 + 4.6 * u, -7.4 - 3 * u * f.Wide))
		end, Look = function()
			local t = f.Film.T
			return f.S * (him() * V(1, 0.7, 1) + V(0, 0.3 * top * R(t, LIFT, SEAT) + 0.9 - 2.5 * E(t, SEAT, FAN + 0.4), 0))
		end, Mm = { 23, 21 }, Hand = 0.35 },
		{ At = LAST, Cam = { V(8.4 * f.Side, 5, -22) * big, V(4.6 * f.Side, 2.2, -27) * big }, Look = { V(0, 0.8 * n.Top, 0), V(0, 0.86 * n.Top, 0) }, Mm = { 24, 23 }, Ease = "Out", Hand = 0.15 },
	}
	q.Slow = { { At = BREAK + 0.1, Speed = 0.18, For = 0.7, In = 0.06, Out = 0.16 } }
	q.Still = {
		{ At = 0, Cam = V(0.3, 0.4, -1.9), Look = V(0, 5.7, 0.5), Mm = 23 }, { At = BREAK - 0.06, Cam = V(10 * f.Side, 2.4, -14) * big, Look = V(0, 0.4 * top, 0), Mm = 21 },
		{ At = LIFT, Cam = V(3.4, top + 2.6, -10), Look = V(0, top - 1, 0), Mm = 22 }, { At = LAST, Cam = V(6 * f.Side, 2.8, -28) * big, Look = V(0, 0.84 * n.Top, 0), Mm = 23 },
	}
	q.Pose = { { 0, "gwPeer" }, { 0.2, "gwTilt", 0.2 }, { CRACK, "gwOh", 0.14 }, { BREAK - 0.06, "gwWob", 0.02 }, { BREAK + 0.2, "gwWob2", 0.22 }, { BREAK + 0.5, "gwWob", 0.24 }, { LIFT - 0.1, "gwWob2", 0.2 }, { 2.02, "gwWob", 0.18 }, { 2.28, "gwWob2", 0.18 }, { 2.48, "gwWob", 0.16 },
		{ SEAT - 0.02, "gwHop", 0.1 }, { SEAT + 0.24, "gwFours", 0.12 }, { FAN + 0.26, "gwLeft", 0.18 }, { SPARK, "gwYes", 0.16 }, { LAST + 0.1, "victoryDance" } }
	q.Wings = { { 0, "ride" }, { BREAK + 0.1, "flare" }, { LIFT + 0.3, "ride" }, { SEAT, "flare" }, { SEAT + 0.5, "idle" }, { LAST + 0.1, "hover" } }

	-- the hole he looks into, from its floor: clods about, the lawn's edge on them
	local DIRT, hole = { C(118, 82, 56), C(96, 66, 48), C(134, 96, 64) }, {}
	for i = 1, 11 do
		local a = i / 11 * 2 * math.pi
		local clod = FlightFilm.Cloud(if i % 2 == 0 then "Clod1" else "Clod2", 0.62 + 0.16 * rnd(i, 5), f.S * CFrame.new(math.cos(a) * 3.1, 1.15 + 0.5 * rnd(i, 6), -1.2 + math.sin(a) * 3.1) * CFrame.Angles(6.3 * rnd(i, 2), 6.3 * rnd(i, 3), 0), DIRT[i % 3 + 1])
		local tuft = i % 2 == 0 and FlightFilm.Cloud("Tuft1", 0.32 + 0.14 * rnd(i, 7), f.S * CFrame.new(math.cos(a) * 2.4, 2.75, -1.2 + math.sin(a) * 2.4) * CFrame.Angles(0, i * 2, 0), C(112, 186, 78))
		for _, p in { clod or tuft, clod and tuft } do
			if p then
				p.Parent = set
				table.insert(hole, p)
			end
		end
	end

	-- the cracks: crooked lines of light that run out over the lawn from under his feet, and rays that stand on them
	local lines, rays = {}, {}
	for i = 1, 8 do
		local a = i / 8 * 2 * math.pi + 0.3 * rnd(i, 1)
		local p, r = V(math.cos(a) * 1.4, 0, math.sin(a) * 1.2), 0
		for s = 1, 4 do
			local a2 = a + (rnd(i * 7 + s, 2) - 0.5) * 1.1
			local len = 1.5 + 1.5 * rnd(i * 7 + s, 3)
			local p2 = p + V(math.cos(a2), 0, math.sin(a2)) * len
			local g, e = part("Crack", V(0.2, 0.1, 0.1), C(255, 226, 150)), part("CrackEdge", V(0.2, 0.1, 0.1), C(84, 58, 40), nil, Enum.Material.SmoothPlastic)
			g.Transparency, e.Transparency, g.Parent, e.Parent = 1, 1, set, set
			table.insert(lines, { P = p, Q = p2, At = r, For = len, Wide = 0.62 - 0.11 * s, Part = g, Edge = e })
			p, r = p2, r + len
		end
	end
	for i = 1, if FXKit.T.godray then 5 else 0 do
		local h, foot = part("Shaft", V(0.2, 0.2, 0.2), WHITE), lines[i * 5].Q
		h.Transparency, h.CFrame, h.Parent = 1, f.S * CFrame.new(foot), set
		local a, b, beam = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		b.Position = V(foot.X * 0.35, 9 + 5 * rnd(i, 4), foot.Z * 0.35)
		a.Parent, b.Parent = h, h
		beam.Attachment0, beam.Attachment1 = a, b
		beam.Texture, beam.TextureMode = FXKit.T.godray, Enum.TextureMode.Stretch
		beam.Width0, beam.Width1, beam.FaceCamera, beam.Segments = 1, 4.5, true, 1
		beam.LightEmission, beam.LightInfluence = 1, 0
		beam.Color, beam.Transparency = ColorSequence.new(C(255, 236, 170), C(255, 206, 90)), NumberSequence.new(1)
		beam.Parent = h
		rays[i] = beam
	end
	local pit, below = part("Pit", V(0.2, 0.2, 0.2), WHITE), Instance.new("PointLight")
	below.Color, below.Range, below.Shadows, below.Brightness = C(255, 204, 110), 18, false, 0
	pit.Transparency, pit.CFrame, pit.Parent, below.Parent = 1, f.S * CFrame.new(0, 0.9, -2.2), set, pit
	local rubble = flock(f.S, if f.Calm then 12 else 34, function(i)
		return sod(0.7 + 1.5 * rnd(i, 1), i % 2 == 0)
	end, function(i, t)
		local a, s = i * 2.4, if i % 2 == 0 then 1 else -1
		local from = if i % 3 == 0 then V(math.cos(a) * 1.6, -0.6, math.sin(a) * 1.6) else V(s * n.Wide / 2 + math.cos(a) * 1.3, -0.8, math.sin(a) * 1.3)
		return thrown(t, BREAK + 0.05 * rnd(i, 4), from, V(math.cos(a) * (6 + 13 * rnd(i, 5)), 26 + 22 * rnd(i, 6), math.sin(a) * (6 + 12 * rnd(i, 7)) - 5), V(5 * rnd(i, 8), 3, 4 * rnd(i, 2)), 0.7, 2.6)
	end, 5, 3.4)

	q.Cues = {
		{ At = 0, Sfx = "CueEpic", Opts = { Land = BREAK, Volume = 0.85 } }, { At = 0.05, Sfx = "SparkleRise", Opts = { Volume = 0.5 } },
		{ At = BREAK - 0.6, Sfx = "RiserShort", Opts = { Land = 0.6, Volume = 0.9 } },
		{ At = CRACK, Sfx = "RockDebris", Opts = { Volume = 0.7 }, Shake = { 0.9, 0.6 } },
		{ At = BREAK - 0.3, Sfx = "Hush", Opts = { For = 0.28, To = 0.05 } },
		{ At = BREAK, Sfx = "HitBoom" }, { At = BREAK, Sfx = "HitCrater", Opts = { Volume = 0.8 } }, { At = BREAK + 0.02, Sfx = "RockDebris" },
		{ At = BREAK, Shake = { 2, 0.9 }, Do = function()
			light({ ClockTime = 16.2, Brightness = 2.4, ExposureCompensation = -0.05, OutdoorAmbient = C(196, 170, 150), AtmosphereDecay = C(255, 186, 110) }, 0.06)
			for _, s in { -1, 1 } do
				FlightFilm.Emit("WfBreak", f.S * CFrame.new(s * n.Wide / 2, 0.6, 0), C(255, 210, 110))
			end
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, 0) * CFrame.Angles(0, math.pi, 0))
		end },
		{ At = BREAK + 0.35, Do = function()
			for _, s in { -1, 1 } do
				puff("WfDust", f.S * CFrame.new(s * n.Wide / 2, 0.6, -1))
			end
		end },
		{ At = LIFT, Sfx = "StoneRise", Opts = { For = SEAT - LIFT, Volume = 0.8, Pitch = 1.1 } }, { At = LIFT, Sfx = "WhooshLow", Opts = { Volume = 0.7 } },
		{ At = SEAT, Shake = { 1.4, 0.45 }, Sfx = "HitCrater", Opts = { Volume = 0.6, Pitch = 1.1 }, Do = function()
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, 0))
		end },
		{ At = SEAT, Sfx = "HitSub" }, { At = SEAT + 0.26, Sfx = "BodyThud", Opts = { Volume = 0.6 } },
		{ At = FAN, Sfx = "WingUnfurl", Opts = { Volume = 1, Pitch = 0.8 } },
		{ At = FAN + 0.1, Do = function()
			for _, s in { -1, 1 } do
				FlightFilm.Emit("WfFeathers", f.S * CFrame.new(s * (n.Wide / 2 + 1), n.Top + 1.4, 0))
			end
		end },
		{ At = SPARK, Sfx = "HitMagic", Opts = { Volume = 0.7 }, Do = function()
			FlightFilm.Emit("WfSpark", f.S * CFrame.new(0, n.Bar, 0), WHITE, 2)
		end },
		{ At = LAST, Sfx = "WhooshBig", Opts = { Volume = 0.7 } },
		{ At = q.Name, Shake = { 0.7, 0.2 }, Do = function()
			FlightFilm.Emit("WfSettle", f.S * CFrame.new(0, n.Top, 0), f.Color)
		end },
		{ At = q.Name + 0.5, Sfx = "HarpGliss", Opts = { Volume = 0.6 } },
	}
	for i = 0, 2 do -- the jolts of the words
		table.insert(q.Cues, { At = q.Name + 0.16 * i, Sfx = "HitSub", Opts = { Volume = 0.5 + 0.1 * i, Pitch = 1.2 - 0.1 * i }, Shake = { 0.4 + 0.2 * i, 0.15 } })
	end

	q.Step = function(t, clock)
		if not m.Hidden then -- the old one is gone before the film begins
			m.Show(false)
			m.Draw(clock)
		end
		-- the new one: out of the lawn with a jerk, on up like a lift, over its height and down on its seat
		local rise = 0.5 * O(t, BREAK, BREAK + 0.34) + 0.05 * R(t, BREAK + 0.2, LIFT) + 0.45 * E(t, LIFT - 0.06, SEAT) + 0.05 * bump(t, SEAT - 0.12, 0.1, 0.16)
		local open = O(t, FAN, FAN + 0.34)
		n.Up = deep * (rise - 1)
		n.Jolt = 0.22 * R(t, BREAK, BREAK + 0.05) * (1 - E(t, SEAT - 0.3, SEAT)) + 0.4 * dying(t, SEAT, 8)
		n.Fan = 0.02 + open * 0.98 + 0.16 * bump(t, FAN + 0.2, 0.12, 0.3)
		n.Open = if t < SPARK - 0.3 then 0 else 0.04 + 0.98 * E(t, SPARK - 0.3, SPARK)
		n.Heat = 0.1 + 0.9 * dying(t, SPARK, 3)
		n.Beat = -1.25 * (1 - open) + 0.35 * bump(t, FAN + 0.22, 0.12, 0.4)
		n.Lamp = 1.3 * dying(t, SPARK, 2.6) + 0.35 * E(t, SPARK, SPARK + 0.1)
		n.Whirl, n.Turn = 0.7 * E(t, SPARK, q.Length), clock * 2
		n.Draw(clock)
		local dug = t < BREAK - 0.06 -- the hole goes with the lens
		for _, p in hole do
			p.Transparency = if dug then 0 else 1
		end
		-- the cracks run, glow, and close when it stands
		local far, shut = 11 * E(t, CRACK, BREAK), 1 - E(t, SEAT - 0.2, SEAT + 0.5)
		for _, l in lines do
			local len = math.clamp(far - l.At, 0, l.For)
			for k, p in { l.Part, l.Edge } do -- a line of light in a torn edge of earth
				p.Transparency = if len <= 0 or shut <= 0 then 1 else 0
				if len > 0 then
					local dir = (l.Q - l.P).Unit
					p.Size = V(math.max(l.Wide * shut * (if k == 1 then 0.42 else 1), 0.03), 0.1, len + 0.1)
					p.CFrame = f.S * CFrame.lookAlong(l.P + dir * len / 2 + V(0, if k == 1 then 0.05 else 0.02, 0), dir)
				end
			end
		end
		for i, b in rays do
			b.Transparency = NumberSequence.new(1 - 0.75 * E(t, CRACK, BREAK) * shut * (0.7 + 0.3 * math.sin(clock * 5 + i)), 1)
		end
		below.Brightness = if dug then 1.6 + 0.5 * math.sin(clock * 9) + 2 * E(t, CRACK, BREAK) else 0.8 * (1 - E(t, BREAK + 0.3, LIFT)) -- (more of it bleaches the dust of the break)
		rubble(t)
		-- him: over the hole; then on its crown, all the way up
		if dug then
			return CFrame.new(0, stand + 2.2 + 0.05 * math.sin(clock * 40) * E(t, CRACK, CRACK + 0.1), 1.5), true
		end
		return CFrame.new(0, stand + math.max(n.Crown + n.Up, 0) + 1.3 * bump(t, SEAT - 0.01, 0.13, 0.14), 0) * CFrame.Angles(0, 0.5 * math.sin(3.1 * t) * R(t, BREAK, LIFT) * (1 - E(t, SEAT, FAN)), 0), true
	end
	return q
end

FILM.Grow2 = function(f)
	local m, n = f.m, f.n
	local EAR, STIR, WAKE, SHAKE, BURST, UNDER, RIDE, ONE, LAST, LAND, OVER, DROP, PAT = 0.4, 0.84, 1.1, 1.4, 1.8, 2.28, 2.56, 3.24, 4.14, 4.44, 4.6, 4.94, 5.28
	local LEAPS = { { 2.58, 2.96, 2.6 }, { 3.04, 3.5, 3.8 }, { 3.58, LAND, 13 } } -- off the lawn, down again, how many studs high
	local much = if f.Calm then 0.35 else 1 -- how wild it is
	local evening = { ClockTime = 17.8, Brightness = 2.1, ExposureCompensation = 0, OutdoorAmbient = C(178, 150, 168), Ambient = C(110, 92, 118), AtmosphereDecay = C(255, 172, 104) }
	local q = { Length = 5.85, Light = evening, Name = 4.76, Place = { 0.5, 0.72 } }
	q.Word = function(l, size, x, at) -- he lets it fall: small at his face, tumbling, and it hits the lens
		local u, y = R(x, 0, 0.22), math.max(x - 0.22, 0)
		size.Scale = 0.08 + 0.92 * u * u + 0.12 * bump(x, 0.2, 0.05, 0.16)
		l.Position = UDim2.fromScale(at[1], at[2] - 0.36 * (1 - u * u))
		l.Rotation = 200 * (1 - u) - 7 * math.exp(-6 * y) * math.sin(22 * y)
	end

	local function high(t)
		for _, l in LEAPS do
			local u = (t - l[1]) / (l[2] - l[1])
			if u > 0 and u < 1 then
				return 4 * l[3] * u * (1 - u) * much
			end
		end
		return 0
	end
	local function up(t) -- the new one: as high as the old one was; it gets up; before a leap and after it, down on its knees
		local y = (m.Crown + 0.5 - n.Crown) * (1 - O(t, BURST, BURST + 0.5)) + 0.9 * bump(t, BURST + 0.16, 0.2, 0.24)
		for _, l in LEAPS do
			y -= (0.7 * bump(t, l[1] - 0.12, 0.08, 0.05) + 0.9 * bump(t, l[2], 0.05, 0.16)) * much
		end
		return y + high(t)
	end
	local function lean(t) -- it rears as it goes up and comes down on its nose, and turns from side to side
		if t < BURST then
			local x = t - SHAKE
			local w = if x < 0 then 0 else math.min(x / 0.08, 1) * (1 - E(t, BURST - 0.06, BURST)) * much
			return CFrame.Angles(0, 0.3 * w * math.sin(34 * x), 0.12 * w * math.sin(34 * x + 1))
		end
		local tip, turn = 0, 0
		for i, l in LEAPS do
			local u = R(t, l[1] - 0.08, l[2] + 0.12)
			tip += 0.3 * math.sin(2 * math.pi * u) * (if i == 3 then 0.5 else 1)
			turn += (if i % 2 == 0 then -0.34 else 0.3) * math.sin(math.pi * u)
		end
		return CFrame.Angles(tip * much, turn * much, 0.4 * turn * much)
	end
	local function on(t) -- the top of its highest stone, wherever that is now
		local g = if t < BURST then m else n
		return CFrame.new(0, g.Up, 0) * g.Lean * CFrame.new(0, g.Crown, 0)
	end

	q.Shots = {
		{ At = 0, Cam = { V(-5, m.Crown + 2.6, -9.6), V(-4, m.Crown + 2.2, -9.2) }, Look = { V(-0.6, m.Crown + 1.5, 0), V(-0.4, m.Crown + 1.9, 0) }, Mm = 25, Hand = 0.2 },
		{ At = WAKE, Cam = function()
			return f.S * V(7 * f.Side, 1.4, -20.5):Lerp(V(5 * f.Side, 0.9, -17.5), E(f.Film.T, WAKE, RIDE))
		end, Look = function()
			return f.S * V(0, 0.78 * m.Crown + (0.8 * n.Crown - 0.78 * m.Crown) * E(f.Film.T, BURST - 0.1, RIDE), 0)
		end, Mm = { 22, 20 }, Hand = 0.4, Roll = { -3, 2 } },
		{ At = RIDE, Cam = function()
			return f.S * V(6.6, n.Crown - 3.4 + 0.5 * high(f.Film.T), -12.6)
		end, Look = function()
			local p = on(f.Film.T).Position
			return f.S * V(0.6 * p.X, n.Crown + 1.4 + 0.85 * (p.Y - n.Crown), 0.5 * p.Z)
		end, Mm = 23, Hand = 0.5, Ease = "Linear" },
		{ At = LAST, Cam = { V(1.4, 0.5, -9), V(0.8, 0.5, -8.2) }, Look = { V(0, n.Crown - 1.6, 0), V(0, n.Crown - 2.6, 0) }, Mm = 16, Hand = 0.15, Roll = { 6, 0 }, Ease = "Out" },
	}
	q.Slow = { { At = BURST + 0.1, Speed = 0.18, For = 0.7, In = 0.06, Out = 0.16 } }
	q.Still = {
		{ At = 0, Cam = V(-4.2, m.Crown + 2.3, -9), Look = V(-0.6, m.Crown + 1.5, 0), Mm = 25 }, { At = WAKE, Cam = V(6 * f.Side, 1.2, -19), Look = V(0, 0.76 * n.Crown, 0), Mm = 21 },
		{ At = RIDE, Cam = V(7, n.Crown - 3, -14.6), Look = V(0, n.Crown + 2.4, 0), Mm = 21 }, { At = LAST, Cam = V(0.8, 0.5, -8.4), Look = V(0, n.Crown - 2.6, 0), Mm = 16 },
	}
	q.Pose = { { 0, "grYawn" }, { 0.3, "grStretch", 0.18 }, { EAR + 0.1, "grEar", 0.12 }, { 0.7, "grHm", 0.12 }, { STIR, "grGrip", 0.08 },
		{ SHAKE, "grShake", 0.08 }, { SHAKE + 0.12, "grShake2", 0.09 }, { SHAKE + 0.24, "grShake", 0.09 }, { SHAKE + 0.34, "grShake2", 0.08 }, { BURST, "grFly", 0.08 }, { UNDER - 0.04, "grBuck", 0.14 },
		{ ONE, "grRide", 0.14 }, { 3.48, "grRide2", 0.08 }, { 3.66, "grRide", 0.12 }, { LAST, "grBuck", 0.02 }, { OVER - 0.02, "grOver", 0.02 }, { DROP, "grOver2", 0.12 }, { PAT, "grPat", 0.1 }, { PAT + 0.12, "grOver2", 0.08 }, { PAT + 0.22, "grPat", 0.08 }, { PAT + 0.34, "grOver2", 0.12 } }
	q.Wings = { { 0, "ride" } }
	torch(V(-4, m.Crown + 4.5, -8), V(-0.4, m.Crown + 1.4, 0), 1.2)

	-- its old stones and feathers, thrown off
	local husk, from = {}, {}
	m.Up = 0.5
	m.Draw(0)
	for _, p in m.Parts do
		if string.find(p.Name, "Stone") or string.find(p.Name, "Cap") or string.find(p.Name, "Quill") or string.find(p.Name, "Plinth") then
			table.insert(husk, p)
			table.insert(from, f.S:ToObjectSpace(p.CFrame))
		end
	end
	local shell = flock(f.S, #husk, function(i)
		return husk[i]:Clone()
	end, function(i, t)
		local p = from[i]
		local go = (p.Position - V(0, 5, 0)) * V(1, 1, 0)
		local at = thrown(t, BURST, p.Position, go.Unit * (9 + 8 * rnd(i, 1)) + V(0, 15 + 8 * rnd(i, 2), 9 * (rnd(i, 3) - 0.62)), V(5 * (rnd(i, 4) - 0.5), 5 * (rnd(i, 5) - 0.5), 6 * (rnd(i, 6) - 0.5)), 0.9, 1.5)
		return at and at * p.Rotation
	end, 3, 2.6)
	local turf = flock(f.S, if f.Calm then 10 else 30, function(i)
		return sod(0.5 + 1.1 * rnd(i, 1), i % 2 == 0)
	end, function(i, t)
		local at, a, s = if i <= 12 then BURST else LAND, i * 2.4, if i % 2 == 0 then 1 else -1
		return thrown(t, at + 0.03 * rnd(i, 4), V(s * n.Wide / 2 + math.cos(a) * 2, 0, math.sin(a) * 2 - 1), V(s * (4 + 11 * rnd(i, 5)), 16 + 13 * rnd(i, 6), math.sin(a) * (4 + 7 * rnd(i, 7)) - 1), V(5 * rnd(i, 8), 3, 4 * rnd(i, 2)), 0.5, 1.5)
	end, 2.6, 2)

	q.Cues = {
		{ At = 0, Sfx = "CueCalm", Opts = { For = WAKE, Volume = 0.7 } }, { At = 0, Sfx = "MonsterBreath", Opts = { Volume = 0.22, Pitch = 1.1, For = STIR } }, -- it snores
		{ At = 0.1, Sfx = "SighOut" },
		{ At = EAR, Sfx = "FeatherFlutter", Opts = { Volume = 0.5, Pitch = 1.3 } },
		{ At = STIR, Sfx = "StoneTurn", Opts = { Volume = 0.6 }, Shake = { 0.6, 0.35 } },
		{ At = WAKE + 0.04, Sfx = "MonsterGrowl", Opts = { Volume = 0.5, Pitch = 1.2 } },
		{ At = WAKE + 0.16, Sfx = "WingUnfurl", Opts = { Volume = 0.6, Pitch = 0.9 } },
		{ At = SHAKE, Sfx = "ChainRattle", Opts = { Volume = 0.5 }, Shake = { 0.8, 0.5 } }, { At = SHAKE, Sfx = "RockDebris", Opts = { Volume = 0.6 } },
		{ At = BURST, Sfx = "HitBoom" }, { At = BURST, Sfx = "CueHero", Opts = { Volume = 0.85 } }, { At = BURST + 0.02, Sfx = "HitMagic", Opts = { Volume = 0.8 } },
		{ At = BURST, Shake = { 1.6, 0.8 }, Do = function()
			light({ ClockTime = 17.8, Brightness = 2.6, ExposureCompensation = 0.1, OutdoorAmbient = C(214, 178, 150), Ambient = C(120, 96, 110), AtmosphereDecay = C(255, 186, 110) }, 0.05)
			FlightFilm.Emit("WfBurst", f.S * CFrame.new(0, 7, 1), C(255, 210, 110))
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, 0) * CFrame.Angles(0, math.pi, 0))
		end },
		{ At = BURST + 0.3, Do = function() light(evening, 0.4) end },
		{ At = BURST + 0.2, Sfx = "WingUnfurl", Opts = { Volume = 1, Pitch = 0.7 } },
		{ At = UNDER, Sfx = "WingUnfurl", Opts = { Volume = 0.8, Pitch = 1.15 } },
		{ At = ONE, Sfx = "PetJoy", Opts = { Volume = 0.4, Pitch = 0.6 } },
		{ At = LAST, Sfx = "WhooshLow", Opts = { Volume = 0.8 } },
		{ At = LAND, Sfx = "HitBoom", Opts = { Volume = 0.9 }, Shake = { 1.8, 0.6 }, Do = function()
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, 2))
		end },
		{ At = q.Name - 0.2, Sfx = "SlideWhistleDown", Opts = { Land = DROP - q.Name + 0.2 } }, { At = q.Name, Sfx = "WhooshFast", Opts = { Volume = 0.6, Pitch = 1.2 } },
		{ At = DROP, Sfx = "HitMetal", Opts = { Volume = 0.45, Pitch = 1.3 }, Shake = { 0.8, 0.25 } }, { At = DROP + 0.05, Sfx = "HarpGliss", Opts = { Volume = 0.6 } },
		{ At = PAT + 0.04, Sfx = "MoonStep", Opts = { Volume = 0.4 } }, { At = PAT + 0.26, Sfx = "MoonStep", Opts = { Volume = 0.4, Pitch = 1.1 } }, { At = PAT + 0.16, Sfx = "FeatherFlutter", Opts = { Volume = 0.7 } },
	}
	for i, l in LEAPS do
		table.insert(q.Cues, { At = l[1], Sfx = "WingFlapBig", Opts = { Volume = 0.6, Pitch = 0.8 } })
		if i < 3 then
			table.insert(q.Cues, { At = l[2], Sfx = "HitCrater", Opts = { Volume = 0.5 + 0.1 * i, Pitch = 1.1 }, Shake = { 0.9 + 0.2 * i, 0.3 }, Do = function()
				for _, s in { -1, 1 } do
					puff("WfDust", f.S * CFrame.new(s * n.Wide / 2, 0.6, -1))
				end
			end })
		end
	end

	q.Step = function(t, clock)
		-- the old one is asleep: its wings hang down like ears, it breathes; one of them twitches; it heaves, pricks them up and shakes itself
		local awake = E(t, WAKE + 0.1, WAKE + 0.28)
		if t < BURST then
			m.Up = 0.16 * math.sin(4.4 * t) * (1 - awake) + 0.5 * E(t, STIR, STIR + 0.14)
			m.Jolt = 0.12 * dying(t, STIR, 6)
			m.Fan, m.Splay, m.Beat = 0.12 + 0.88 * awake, (1.55 + 0.09 * math.sin(4.4 * t)) * (1 - awake) - 0.25 * bump(t, WAKE + 0.16, 0.14, 0.2), 0.3 * (1 - awake)
			m.Ears[-1] = -1.1 * bump(t, EAR, 0.08, 0.1) - 0.7 * bump(t, EAR + 0.2, 0.06, 0.1)
			m.Whirl, m.Turn = E(t, WAKE + 0.02, WAKE + 0.14) - bump(t, WAKE + 0.24, 0.05, 0.06), clock * 3
			m.Heat, m.Lamp, m.Open = 0.8 * E(t, WAKE, WAKE + 0.2), 1.6 * E(t, WAKE, WAKE + 0.2), 0
			m.Lean = lean(t)
			m.Draw(clock)
		elseif not m.Hidden then
			m.Show(false)
			m.Draw(clock)
		end
		shell(t)
		turf(t)
		-- the new one under it
		local open = O(t, BURST + 0.06, BURST + 0.34)
		local flap = 0
		for _, l in LEAPS do -- it beats its wings to get up, and to come down softly
			flap += 0.5 * bump(t, l[1] - 0.1, 0.08, 0.2) + 0.3 * bump(t, l[2] - 0.14, 0.1, 0.14)
		end
		local glad = bump(t, PAT + 0.16, 0.06, 0.07) + bump(t, PAT + 0.3, 0.06, 0.07) + bump(t, PAT + 0.44, 0.06, 0.16) -- he pats it, and it flaps its ears
		n.Up, n.Lean = if t < BURST then -150 else up(t), lean(t)
		n.Fan, n.Splay, n.Beat = open, 0.5 * (1 - open) + 0.5 * flap - 0.12, -0.35 * flap
		n.Tuck = 1.9 * (1 - back((t - UNDER) / 0.22))
		n.Ears[-1], n.Ears[1] = 0.3 * glad, 0.3 * glad
		n.Whirl, n.Turn, n.Open = E(t, BURST, BURST + 0.2), clock * 3, 0
		n.Heat, n.Lamp = 0.4 + 0.6 * dying(t, BURST, 3), if t < BURST then 0 else 0.6 + 2.4 * dying(t, BURST, 3)
		n.Draw(clock)
		-- him
		local seat = on(t)
		if t < BURST then
			return seat * CFrame.new(0, 1.62, -0.6) * CFrame.Angles(0, 0.2, 0), false
		elseif t < OVER - 0.02 then
			local off = 1.5 * bump(t, BURST, 0.14, 0.3)
			for _, l in LEAPS do -- it falls away under him
				off += 0.7 * bump(t, (l[1] + l[2]) / 2, 0.12, l[2] - (l[1] + l[2]) / 2 - 0.12) * much
			end
			return seat * CFrame.new(0, 1.5 + off, 0.2), false
		end
		return seat * CFrame.new(0, 0.5, 1.6 - 1.7 * O(t, OVER, OVER + 0.16)), false
	end
	return q
end

------------------------------------------------------------------------------------------------ playing one

local function plotModel(i)
	local plots = workspace:FindFirstChild("Plots")
	return plots and plots:FindFirstChild("Plot_" .. i)
end

local function out(list, on) -- the game's own things the film stands in for
	for _, p in list do
		p.LocalTransparencyModifier = if on then 1 else 0
	end
end
local function wingsOf(char) -- his real ones
	local list, w = {}, char:FindFirstChild("ConstellationWings")
	for _, d in if w then w:GetDescendants() else {} do
		if d:IsA("BasePart") then
			table.insert(list, d)
		end
	end
	return list
end

-- loads what a film shows before it is needed: look k of the pen and the next one
local loaded = {}
function WorkshopFilm.Load(k)
	for _, i in { k, k + 1 } do
		local src = TR.Stages[i] and loaded[i] == nil and propOf(i)
		if src then
			loaded[i] = false
			task.spawn(function()
				ContentProvider:PreloadAsync({ src })
				loaded[i] = true
			end)
		end
	end
end

-- the Workshop in look k in its pieces, for the way into the training (Flight/PenStations): its wings beat as he comes. nil until they are loaded
function WorkshopFilm.Gate(k, S, into)
	return if loaded[k] then pieces(k, S, into) else nil
end

local last = nil -- the version of the set film that was played last: they take turns (QAFilmWay = 1 to 3, for a look that grows 1 or 2, picks one for a test)

function WorkshopFilm.Play(o)
	local State = FlightFilm.State
	local char, root = lp.Character, FlightFilm.Root()
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local model = plotModel(o.Plot)
	local own = model and model:FindFirstChild("TrainRig")
	if not (hum and root and own and propOf(o.Look) and BodyPose.Bind(char)) then
		return nil
	end
	local grow = if o.Grow and propOf(o.Grow) then o.Grow else nil
	local calm = State.Settings.ReducedMotion == true
	local S = WorldConfig.PlotCFrame(o.Plot) * CFrame.new(TR.Rig.X, WorldConfig.PLOT_TOP_Y, TR.Rig.Z)
	local home = root.CFrame
	local stand = (if hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2) + root.Size.Y / 2
	local tier = math.clamp(tonumber(lp:GetAttribute("EquippedWingTier")) or 1, 1, #WingsConfig.List)
	local f = { S = S, Calm = calm, Tier = tier, Stand = stand, At = CFrame.new(0, stand, 1.4) }
	f.Wide = math.clamp(spanOf(tier) * (WorkshopConfig.Value("WingSize", math.min(o.Levels.WingSize, WorkshopConfig.Cap(tier))).Scale or 1) / 12.5, 1, 1.5) -- the lens stands farther off for bigger wings
	f.Pad = S:PointToObjectSpace(WorldConfig.Hub.LaunchPad) -- its middle from here
	-- the lenses that lie out on the plaza stand on his left (-1), but the gift stand is right there before pen 7: all moves away from it
	local gift = S:PointToObjectSpace(WorldConfig.Hub.DailyChest)
	f.Side = if math.abs(gift.X) < 12 and gift.Z > -45 then 1 else -1
	f.Free = if f.Side > 0 then 6 else 0
	local room = Instance.new("Folder") -- all the film builds is in it and goes with it
	room.Name, room.Parent = "Workshop", FlightFilm.Room()
	set, lens, lensShot, star = room, V(0, 500, 0), 0, V(0, stand, 1.4)
	f.m = pieces(o.Look, S)
	f.n = if grow then pieces(grow, S) else nil
	effects()
	FlightFilm.GroundRing("WfRing", if grow then 9 else 6)

	-- the beats, one behind the other on the film's clock
	local way = lp:GetAttribute("QAFilmWay")
	if grow then
		way = if way == 1 or way == 2 then way else 1 + grow % 2
	else
		way = if way == 1 or way == 2 or way == 3 then way else (last or math.random(3)) % 3 + 1
	end
	local list, length, shots, slow, cues = {}, 0, {}, {}, {}
	for _, name in if grow then { "Grow" } else WorkshopConfig.Stats do
		set, gilt = Instance.new("Folder"), Instance.new("Model")
		set.Name, set.Parent, gilt.Name, gilt.Parent = name, room, "Gilt", set
		local sheen = Instance.new("Highlight")
		sheen.FillColor, sheen.FillTransparency, sheen.OutlineTransparency, sheen.DepthMode = GOLD, 0.45, 1, Enum.HighlightDepthMode.Occluded
		sheen.Adornee, sheen.Parent = gilt, gilt
		local own = setmetatable({ Film = { T = 0 }, Color = STAT[name].Color }, { __index = f })
		local b = FILM[name .. way](own)
		b.Own, b.Room, b.Stat, b.Start = own, set, name, length
		for all, some in { [shots] = if calm then b.Still else b.Shots, [slow] = b.Slow or {}, [cues] = b.Cues } do
			for _, x in some do
				x.At += length
				table.insert(all, x)
			end
		end
		length += b.Length
		table.insert(list, b)
	end
	table.insert(cues, { At = length - 0.5, Do = function() light({}, 0.6) end })
	local function beat(T) -- the one that runs at the film's second T
		local i = #list
		while T < list[i].Start do
			i -= 1
		end
		return i
	end

	local hidden, gate = {}, {}
	for _, d in own:GetDescendants() do
		if d:IsA("BasePart") then
			table.insert(gate, d)
		end
	end
	-- others who stand in the set step aside on this screen, with every pet that follows someone here
	local quiet = {}
	local function aside(m)
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") or d:IsA("Decal") then
				table.insert(hidden, d)
			elseif (d:IsA("ParticleEmitter") or d:IsA("Trail") or d:IsA("Beam")) and d.Enabled then
				table.insert(quiet, d)
				d.Enabled = false
			end
		end
	end
	for _, p in Players:GetPlayers() do
		local r = p ~= lp and p.Character and p.Character:FindFirstChild("HumanoidRootPart")
		if r and (r.Position - S.Position).Magnitude < 46 then -- as far as the launch pad: he uses all of that lawn
			aside(p.Character)
		end
	end
	local pets, vis = {}, workspace:FindFirstChild("PetVisuals")
	for _, name in { "Followers", "Pedestals" } do
		local all = vis and vis:FindFirstChild(name)
		for _, m in if all then all:GetChildren() else {} do
			if m:IsA("Model") and (m:GetPivot().Position - S.Position).Magnitude < 44 then
				if name == "Followers" then
					aside(m)
				else -- a pet in the pen: out of the picture only while the lens is in or beside it
					local pet = { Model = m, Reach = m:GetExtentsSize().Magnitude / 2 + 3, Parts = {}, Out = false }
					for _, d in m:GetDescendants() do
						if d:IsA("BasePart") or d:IsA("Decal") then
							table.insert(pet.Parts, d)
						end
					end
					table.insert(pets, pet)
				end
			end
		end
	end
	ProximityPromptService.Enabled = false
	LightingFx.SuspendClockHold(true, 0)
	local function back() -- everything the film borrowed from the hub
		out(hidden, false)
		out(gate, false)
		for _, p in pets do
			out(p.Parts, false)
		end
		for _, e in quiet do
			e.Enabled = true
		end
		out(wingsOf(char), false)
		ProximityPromptService.Enabled = true
		LightingFx.SuspendClockHold(false, 0.3)
	end

	local on, label, size, said = 0, nil, nil, 0 -- the beat that runs; its text, and for how many seconds that has been there
	local function clear()
		if label then
			label.Parent:Destroy()
			label = nil
		end
	end
	local function turn(i) -- beat i begins: all that the ones before it built or bent is gone
		on = i
		for k = 1, i - 1 do
			list[k].Room:Destroy()
		end
		rest(f.m)
		out(wingsOf(char), false)
		clear()
		light(list[i].Light, 0)
	end
	local lawn, before = false, workspace.CurrentCamera.CFrame
	local running = FlightFilm.Play({
		Name = "Workshop" .. (if grow then "Grow" else "Set") .. way,
		Mode = "Default", Hold = true, Still = true, NoSigns = true, Alone = true, Busy = "Workshop",
		Skip = length - 0.9,
		Film = { Pace = if grow then 1.06 else 1.15, Space = S, Length = length, Shots = shots, Slow = slow, Cues = cues },
		Step = function(fl, dt)
			local i = beat(fl.T)
			if i ~= on then
				turn(i)
			end
			local b = list[i]
			local t = fl.T - b.Start
			b.Own.Film.T = t
			if not label and t >= b.Name then
				local level = if grow then math.min(o.Levels.WingSize, o.Levels.TopSpeed, o.Levels.Glide) else o.Levels[b.Stat]
				label, size = words(string.format("%s %d", string.upper(if grow then "Level" else WorkshopConfig.Names[b.Stat]), level), b.Place, STAT[b.Stat].Grad)
				said = 0
			end
			if label and not calm then
				b.Word(label, size, said, b.Place)
				said += dt -- the words keep their own time: a slow beat does not hold them
			end
			hum.PlatformStand = true
			-- the lens for this frame: where it was, or at a cut where the new shot starts
			local n = fl:Shot()
			if n ~= lensShot or not fl.view then
				lensShot = n
				local c = fl.shots[n].Cam
				c = if type(c) == "table" then c[1] else c
				lens = if type(c) == "function" then S:PointToObjectSpace(c()) else c
			else
				lens = S:PointToObjectSpace(fl.view.Position)
			end
			f.At, lawn = b.Step(t, fl.T)
			star = f.At.Position
			root.CFrame = S * f.At
			root.AssemblyLinearVelocity, root.AssemblyAngularVelocity = ZERO, ZERO
			for _, w in b.Wings do
				if t >= w[1] then
					State.CineWings = w[2]
				end
			end
			if b.Power then
				State.LaunchPower = b.Power(t)
			end
			out(hidden, true)
			out(gate, true)
			local eye = S * lens
			for _, p in pets do
				local near = p.Model.Parent ~= nil and (p.Model:GetPivot().Position - eye).Magnitude < p.Reach
				if near ~= p.Out then
					p.Out = near
					out(p.Parts, near)
				end
			end
		end,
		Body = function(fl, dt, rig)
			local T = fl.T + dt * fl.Speed -- it is seen a frame later: at a cut he must be in his next pose already
			local b = list[beat(T)]
			local pose
			pose, shift.RootMove = poseAt(b.Pose, T - b.Start, rig, calm)
			BodyPose.Apply(rig, pose, 1, shift)
			if lawn then
				BodyPose.Ground(rig)
			end
		end,
		Done = function(why)
			State.CineWings = nil
			back()
			local r = FlightFilm.Root()
			if r and hum.Health > 0 and r:IsDescendantOf(char) then
				r.CFrame = home
				r.AssemblyLinearVelocity, r.AssemblyAngularVelocity = ZERO, ZERO
				hum.PlatformStand = false
				hum:ChangeState(Enum.HumanoidStateType.GettingUp)
			end
			if math.abs(workspace.CurrentCamera.CFrame.LookVector.Y) > 0.6 then -- after a last picture from the ground up his own camera would go on looking that way
				workspace.CurrentCamera.CFrame = before
			end
			clear()
			room:Destroy()
			if o.Done then
				o.Done(why)
			end
		end,
	})
	if not running then
		room:Destroy()
		back()
		return nil
	end
	if not grow then
		last = way
	end
	return running
end

return WorkshopFilm
