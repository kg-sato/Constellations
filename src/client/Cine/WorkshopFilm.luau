--!nocheck
-- Cine/WorkshopFilm (2026-12-21, docs/FILM_PLAN.md row 7): a Workshop upgrade as a short action film at the player's own
-- Workshop, with the whole hub as the set. The Workshop is a gate of wind: a ring of stones with two great wings on its shoulders
-- (2026-12-23, owner: "The models for the training still arent the best, try and rework them"). The whirl that fills it in the hub
-- is drawn out to a string of bright wind across the ring. The look the pen shows (Start, Halfway, Maxed) comes apart into its
-- pieces (tools/art/hub_portal.py).
-- (2026-12-24, owner: "Some of our animations / cutscenes are repetitive"; docs/FILM_VARIETY.md section 5) They have nothing in common but
-- the place: each has its own first picture, its own way to show his face, its own last picture and its own way for the number to come.
--   Wing Size   told from below: the lens lies in the grass, the gate's wings beat, and with every beat his shadow grows, over the lawn, over the
--               lens; he plays with it, bends over the lens, and his wings open over it as wide as their shadow. Last picture from straight above:
--               he on his back, his wings all over the lawn, the number grows between them
--   Top Speed   told by a lens that cannot keep up: he is gone, only his likeness in dust still stands there; it runs after him, loses him,
--               follows his burning tracks round and finds his shoes behind it: he has been waiting. And off again; he comes back on his heels out
--               of the depth, his own dust rolls over him, the number is blown in and wobbles
--   Glide       one slow way round him without a cut: his shoes leave the lawn, he paddles, sees that he does not fall, stretches out and lies
--               back in the air with his hands behind his head; the lawn's clods and far isles drift up with him; the number floats like a balloon
--   Growth 2    a buy that takes the pen to its second look: far under the lawn, among roots, the new gate sleeps; its heart beats, it wakes and
--               shoots up; he looks down into the hole it comes from; it breaks out under his feet and carries him up on its highest stone. Last
--               picture from the hub: the gate in all its size, he small on top, the number breaks up out of the ground
--   Growth 3    a buy that takes it to its last look: evening, from far outside over the hub's edge. He sits on the old gate; it lets its wings hang
--               and nods off, he yawns, one of its wings twitches like an ear. It wakes under him, shakes its old stones off, stands there in gold
--               with a second pair of wings and bucks; he holds on, gets the hang of it and rides it with one arm up; it leaps over the lens. Last
--               picture from the ground up along the finished gate, his small face over its edge: the number is what he lets fall
-- The short cut of Size, Speed and Glide is one take or two: its best moment and its last picture. Each has a second one, and they take turns:
--   Size 2      he looks for his new wings, left, right, and sneezes: they burst open and blow the lens away, and the number stands on one of them
--   Speed 2     wherever the lens whips he is already there: at the fence, on the gate, nose to nose with it; the number comes in behind him
--   Glide 2     a feather sinks, and beside it, as slowly, he, cross-legged in the air; he blows it up once more and they touch down together
-- WorkshopFilm.Play({ Stat, Level, Look, Grow, Short, Plot, Done }): Look and Grow = numbers of WorldConfig.Train.Stages (Grow: the
-- look it grows to, or nil), Short = the short cut (a level after the first). Cine/WorkshopBeat decides and calls it through
-- FlightFilm.Run. Everything that moves is worked out from the film's own second (film.T), so slow motion slows all of it and
-- a skip lands in the right state. Space: the middle of the Workshop's mat on the floor, -Z = the plaza, +X = his right hand.
local ContentProvider = game:GetService("ContentProvider")
local Lighting = game:GetService("Lighting")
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
	TopSpeed = { Color = C(255, 92, 40), Grad = "Red" },
	Glide = { Color = C(96, 214, 255), Grad = "Cyan" },
}

local SOIL = C(214, 196, 158) -- what a blow throws up

local set -- the running film's folder: all it builds is in it and goes with it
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
local function I(t, a, b) -- slow, then fast
	local u = R(t, a, b)
	return u * u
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
	-- Wing Size: waiting; what is that on the lawn; he flaps his arms, and it flaps; a look at the wing he has, left and right; down at us; held
	-- tight, and thrown open; and up at the lens over him
	wsWait = P({ Root = V(0, 4, 0), Waist = V(2, 0, 3), Neck = V(6, -14, -5), LArm = V(8, 0, -14), RArm = V(-18, 0, 44), LElbow = V(18, 0, 0), RElbow = V(96, 0, 0), LLeg = V(2, 0, -5), RLeg = V(12, 0, 9), LKnee = V(-2, 0, 0), RKnee = V(-22, 0, 0) }),
	wsWhat = P({ Root = V(-9, 0, 0), RootDrop = V(0.05, 0, 0), Waist = V(-20, 6, 0), Neck = V(-14, -6, 7), LArm = V(-16, 0, -34), RArm = V(-10, 0, 38), LElbow = V(30, 0, 0), RElbow = V(26, 0, 0), LLeg = V(22, 0, -8), RLeg = V(4, 0, 8), LKnee = V(-24, 0, 0), RKnee = V(-14, 0, 0) }),
	wsUp = P({ Waist = V(6, 0, 0), Neck = V(-8, 0, 0), LArm = V(10, 0, -128), RArm = V(10, 0, 128), LElbow = V(6, 0, 0), RElbow = V(6, 0, 0), LLeg = V(4, 0, -9), RLeg = V(-4, 0, 9), LKnee = V(-4, 0, 0), RKnee = V(-4, 0, 0) }),
	wsDown = P({ RootDrop = V(0.12, 0, 0), Waist = V(-8, 0, 0), Neck = V(-4, 0, 0), LArm = V(12, 0, -42), RArm = V(12, 0, 42), LElbow = V(20, 0, 0), RElbow = V(20, 0, 0), LLeg = V(26, 0, -9), RLeg = V(20, 0, 9), LKnee = V(-44, 0, 0), RKnee = V(-40, 0, 0) }),
	wsRight = P({ Waist = V(-4, -22, 0), Neck = V(6, -58, 0), LArm = V(16, 0, -12), RArm = V(-20, 0, 40), LElbow = V(24, 0, 0), RElbow = V(30, 0, 0), LLeg = V(-3, 0, -7), RLeg = V(3, 0, 7), LKnee = V(-6, 0, 0), RKnee = V(-6, 0, 0) }),
	wsUs = P({ Root = V(-8, 0, 0), Waist = V(-16, 0, 0), Neck = V(-26, 0, 10), LArm = V(6, 0, -30), RArm = V(6, 0, 30), LElbow = V(46, 0, 0), RElbow = V(46, 0, 0), LLeg = V(12, 0, -8), RLeg = V(12, 0, 8), LKnee = V(-14, 0, 0), RKnee = V(-14, 0, 0) }),
	wsTight = P({ Root = V(-10, 0, 0), RootDrop = V(0.3, 0, 0), Waist = V(-18, 0, 0), Neck = V(-8, 0, 0), LArm = V(-46, 0, -20), RArm = V(-46, 0, 20), LElbow = V(74, 0, 0), RElbow = V(74, 0, 0), LLeg = V(58, 0, -8), RLeg = V(52, 0, 8), LKnee = V(-86, 0, 0), RKnee = V(-80, 0, 0) }),
	wsOpen = P({ Root = V(-20, 0, 0), Waist = V(-6, 0, 0), Neck = V(-14, 0, 0), LArm = V(-10, 0, -112), RArm = V(-10, 0, 112), LElbow = V(10, 0, 0), RElbow = V(10, 0, 0), LLeg = V(-14, 0, -14), RLeg = V(8, 0, 14), LKnee = V(-22, 0, 0), RKnee = V(-46, 0, 0) }),
	wsSky = P({ Root = V(46, 0, 0), Waist = V(16, 0, 0), Neck = V(20, 0, 0), LArm = V(8, 0, -100), RArm = V(8, 0, 100), LElbow = V(10, 0, 0), RElbow = V(10, 0, 0), LLeg = V(6, 0, -20), RLeg = V(-6, 0, 18), LKnee = V(-10, 0, 0), RKnee = V(-34, 0, 0) }),
	-- Top Speed: on his marks; the push; two long strides; bored, his nails; oh, there you are; a knock on the lens; on his heels, side on, and
	-- the sway after it
	tsSet = P({ Root = V(-34, 0, 0), RootDrop = V(0.4, 0, 0), Waist = V(-26, 0, 0), Neck = V(52, 0, 0), LArm = V(72, 0, -12), RArm = V(72, 0, 12), LElbow = V(6, 0, 0), RElbow = V(6, 0, 0), LLeg = V(98, 0, -6), RLeg = V(38, 0, 6), LKnee = V(-104, 0, 0), RKnee = V(-86, 0, 0) }),
	tsGo = P({ Root = V(-36, 0, 0), RootDrop = V(0.12, 0, 0), Waist = V(-12, 10, 0), Neck = V(40, -8, 0), LArm = V(-66, 0, -12), RArm = V(56, 0, 10), LElbow = V(70, 0, 0), RElbow = V(50, 0, 0), LLeg = V(92, 0, -4), RLeg = V(-30, 0, 4), LKnee = V(-78, 0, 0), RKnee = V(-8, 0, 0) }),
	tsDash = P({ Root = V(-24, 0, 0), Waist = V(-8, 14, 0), Neck = V(28, -12, 0), LArm = V(-72, 0, -14), RArm = V(60, 0, 8), LElbow = V(78, 0, 0), RElbow = V(50, 0, 0), LLeg = V(86, 0, -4), RLeg = V(-46, 0, 4), LKnee = V(-34, 0, 0), RKnee = V(-44, 0, 0) }),
	tsDash2 = P({ Root = V(-24, 0, 0), Waist = V(-8, -14, 0), Neck = V(28, 12, 0), LArm = V(60, 0, -8), RArm = V(-72, 0, 14), LElbow = V(50, 0, 0), RElbow = V(78, 0, 0), LLeg = V(-46, 0, -4), RLeg = V(86, 0, 4), LKnee = V(-44, 0, 0), RKnee = V(-34, 0, 0) }),
	tsNails = P({ Root = V(0, -6, 0), Waist = V(3, 0, -5), Neck = V(-16, 14, 6), LArm = V(46, 0, 10), RArm = V(-20, 0, 42), LElbow = V(104, 0, 0), RElbow = V(98, 0, 0), LLeg = V(10, 0, -10), RLeg = V(0, 0, 5), LKnee = V(-20, 0, 0), RKnee = V(-2, 0, 0) }),
	tsThere = P({ Root = V(-10, 0, 0), Waist = V(-18, 0, 0), Neck = V(14, 0, -11), LArm = V(-22, 0, -20), RArm = V(-22, 0, 20), LElbow = V(56, 0, 0), RElbow = V(56, 0, 0), LLeg = V(24, 0, -6), RLeg = V(14, 0, 6), LKnee = V(-20, 0, 0), RKnee = V(-10, 0, 0) }),
	tsKnock = P({ Root = V(-14, 0, 0), Waist = V(-18, 14, 0), Neck = V(16, -12, 9), LArm = V(-26, 0, -22), RArm = V(98, 0, 17), LElbow = V(50, 0, 0), RElbow = V(6, 0, 0), LLeg = V(28, 0, -6), RLeg = V(12, 0, 6), LKnee = V(-24, 0, 0), RKnee = V(-10, 0, 0) }),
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
	-- Growth: he bends over the hole; his head on one side; the lawn gives way; on one leg, on the other; off his feet; all fours; and to either side
	gwPeer = P({ Root = V(-6, 0, 0), Waist = V(-46, 0, 0), Neck = V(-6, 0, 0), LArm = V(58, 0, -14), RArm = V(58, 0, 14), LElbow = V(12, 0, 0), RElbow = V(12, 0, 0), LLeg = V(16, 0, -9), RLeg = V(16, 0, 9), LKnee = V(-26, 0, 0), RKnee = V(-26, 0, 0) }),
	gwTilt = P({ Root = V(-6, 0, 0), Waist = V(-50, 0, 6), Neck = V(-2, 12, 20), LArm = V(58, 0, -14), RArm = V(64, 0, 18), LElbow = V(12, 0, 0), RElbow = V(20, 0, 0), LLeg = V(16, 0, -9), RLeg = V(20, 0, 9), LKnee = V(-26, 0, 0), RKnee = V(-34, 0, 0) }),
	gwOh = P({ Root = V(-2, 0, 0), Waist = V(-34, 0, 0), Neck = V(-14, 0, -4), LArm = V(44, 0, -84), RArm = V(44, 0, 84), LElbow = V(38, 0, 0), RElbow = V(38, 0, 0), LLeg = V(22, 0, -16), RLeg = V(22, 0, 16), LKnee = V(-44, 0, 0), RKnee = V(-44, 0, 0) }),
	gwWob = P({ Root = V(-4, 0, 14), Waist = V(-8, 0, -20), Neck = V(-14, 0, -10), LArm = V(24, 0, -128), RArm = V(12, 0, 58), LElbow = V(12, 0, 0), RElbow = V(26, 0, 0), LLeg = V(52, 0, -18), RLeg = V(4, 0, -12), LKnee = V(-74, 0, 0), RKnee = V(-14, 0, 0) }),
	gwWob2 = P({ Root = V(4, 0, -14), Waist = V(6, 0, 20), Neck = V(-16, 0, 10), LArm = V(12, 0, -58), RArm = V(24, 0, 128), LElbow = V(26, 0, 0), RElbow = V(12, 0, 0), LLeg = V(4, 0, 12), RLeg = V(52, 0, 18), LKnee = V(-14, 0, 0), RKnee = V(-74, 0, 0) }),
	gwHop = P({ Root = V(6, 0, 0), Waist = V(-10, 0, 0), Neck = V(-16, 0, 0), LArm = V(28, 0, -146), RArm = V(28, 0, 146), LElbow = V(16, 0, 0), RElbow = V(16, 0, 0), LLeg = V(38, 0, -30), RLeg = V(38, 0, 30), LKnee = V(-70, 0, 0), RKnee = V(-70, 0, 0) }),
	gwFours = P({ Root = V(-14, 0, 0), RootDrop = V(0.5, 0, 0), Waist = V(-34, 0, 0), Neck = V(34, 0, 0), LArm = V(70, 0, -18), RArm = V(70, 0, 18), LElbow = V(8, 0, 0), RElbow = V(8, 0, 0), LLeg = V(84, 0, -24), RLeg = V(84, 0, 24), LKnee = V(-104, 0, 0), RKnee = V(-104, 0, 0) }),
	gwLeft = P({ Waist = V(-10, 24, 0), Neck = V(-16, 46, 0), LArm = V(10, 0, -56), RArm = V(10, 0, 40), LElbow = V(24, 0, 0), RElbow = V(40, 0, 0), LLeg = V(12, 0, -10), RLeg = V(4, 0, 10), LKnee = V(-22, 0, 0), RKnee = V(-14, 0, 0) }),
	gwYes = P({ Root = V(3, 0, 0), Waist = V(6, 0, 0), Neck = V(12, 0, 6), LArm = V(48, 0, -62), RArm = V(48, 0, 62), LElbow = V(108, 0, 0), RElbow = V(108, 0, 0), LLeg = V(10, 0, -14), RLeg = V(10, 0, 14), LKnee = V(-26, 0, 0), RKnee = V(-26, 0, 0) }),
	gwRight = P({ Waist = V(-10, -24, 0), Neck = V(-16, -46, 0), LArm = V(10, 0, -40), RArm = V(10, 0, 56), LElbow = V(40, 0, 0), RElbow = V(24, 0, 0), LLeg = V(4, 0, -10), RLeg = V(12, 0, 10), LKnee = V(-14, 0, 0), RKnee = V(-22, 0, 0) }),
	-- Wing Size, the second short cut: where are they, over his left shoulder, under his right arm; no idea; ah; choo; oh; and look at that
	wzLeft = P({ Root = V(0, 12, 0), Waist = V(-2, 24, 0), Neck = V(-8, 40, 0), LArm = V(-14, 0, -58), RArm = V(16, 0, 14), LElbow = V(46, 0, 0), RElbow = V(44, 0, 0), LLeg = V(6, 0, -8), RLeg = V(-4, 0, 8), LKnee = V(-10, 0, 0), RKnee = V(-6, 0, 0) }),
	wzRight = P({ Root = V(0, -12, 0), Waist = V(-8, -26, 0), Neck = V(-12, -38, 0), LArm = V(-16, 0, -26), RArm = V(-6, 0, 118), LElbow = V(30, 0, 0), RElbow = V(64, 0, 0), LLeg = V(-4, 0, -8), RLeg = V(10, 0, 8), LKnee = V(-8, 0, 0), RKnee = V(-22, 0, 0) }),
	wzWhere = P({ Waist = V(-4, 0, 0), Neck = V(4, 0, 12), LArm = V(22, 0, -36), RArm = V(22, 0, 36), LElbow = V(82, 0, 0), RElbow = V(82, 0, 0), LLeg = V(2, 0, -8), RLeg = V(2, 0, 8), LKnee = V(-6, 0, 0), RKnee = V(-6, 0, 0) }),
	wzAh = P({ Root = V(6, 0, 0), Waist = V(14, 0, 0), Neck = V(22, 0, 0), LArm = V(24, 0, -44), RArm = V(66, 0, -14), LElbow = V(80, 0, 0), RElbow = V(110, 0, 0), LLeg = V(4, 0, -9), RLeg = V(-8, 0, 9), LKnee = V(-14, 0, 0), RKnee = V(-6, 0, 0) }),
	wzChoo = P({ Root = V(-16, 0, 0), RootDrop = V(0.12, 0, 0), Waist = V(-44, 0, 0), Neck = V(-22, 0, 0), LArm = V(-64, 0, -36), RArm = V(-64, 0, 36), LElbow = V(12, 0, 0), RElbow = V(12, 0, 0), LLeg = V(32, 0, -10), RLeg = V(20, 0, 10), LKnee = V(-44, 0, 0), RKnee = V(-34, 0, 0) }),
	wzOh = P({ Root = V(8, 0, 0), Waist = V(6, 0, 0), Neck = V(6, 0, 0), LArm = V(26, 0, -84), RArm = V(26, 0, 84), LElbow = V(36, 0, 0), RElbow = V(36, 0, 0), LLeg = V(46, 0, -14), RLeg = V(20, 0, 14), LKnee = V(-74, 0, 0), RKnee = V(-50, 0, 0) }),
	wzMine = P({ Root = V(4, 8, 0), Waist = V(8, 12, 0), Neck = V(24, 38, 0), LArm = V(30, 0, -100), RArm = V(12, 0, 62), LElbow = V(20, 0, 0), RElbow = V(34, 0, 0), LLeg = V(10, 0, -9), RLeg = V(24, 0, 9), LKnee = V(-20, 0, 0), RKnee = V(-52, 0, 0) }),
	wzNice = P({ Root = V(5, 0, 0), Waist = V(8, 0, 0), Neck = V(6, 0, 10), LArm = V(18, 0, -92), RArm = V(18, 0, 92), LElbow = V(24, 0, 0), RElbow = V(24, 0, 0), LLeg = V(20, 0, -12), RLeg = V(36, 0, 12), LKnee = V(-44, 0, 0), RKnee = V(-66, 0, 0) }),
	-- Top Speed, the second short cut: leaning on the fence, his legs crossed, waving; on the gate, his chin in his hands, his feet swinging; and
	-- bent over with his hands behind him, nose to nose
	wyWave = P({ Root = V(0, 0, -14), Waist = V(3, 0, 8), Neck = V(2, 0, 10), LArm = V(16, 0, -132), RArm = V(-8, 0, 46), LElbow = V(20, 0, -24), RElbow = V(8, 0, 0), LLeg = V(16, 0, 18), RLeg = V(0, 0, 11), LKnee = V(-30, 0, 0) }),
	wyWave2 = P({ Root = V(0, 0, -14), Waist = V(3, 0, 8), Neck = V(2, 0, 4), LArm = V(16, 0, -156), RArm = V(-8, 0, 46), LElbow = V(20, 0, 30), RElbow = V(8, 0, 0), LLeg = V(16, 0, 18), RLeg = V(0, 0, 11), LKnee = V(-30, 0, 0) }),
	wySit = P({ Root = V(-4, 0, 0), Waist = V(-24, 0, 0), Neck = V(6, 0, 8), LArm = V(46, 0, 6), RArm = V(46, 0, -6), LElbow = V(124, 0, 0), RElbow = V(124, 0, 0), LLeg = V(86, 0, -10), RLeg = V(86, 0, 10), LKnee = V(-50, 0, 0), RKnee = V(-100, 0, 0) }),
	wySit2 = P({ Root = V(-4, 0, 0), Waist = V(-24, 0, 0), Neck = V(6, 0, -8), LArm = V(46, 0, 6), RArm = V(46, 0, -6), LElbow = V(124, 0, 0), RElbow = V(124, 0, 0), LLeg = V(86, 0, -10), RLeg = V(86, 0, 10), LKnee = V(-100, 0, 0), RKnee = V(-50, 0, 0) }),
	wyNose = P({ Root = V(-12, 0, 0), Waist = V(-28, 0, 0), Neck = V(32, 0, 12), LArm = V(-46, 0, -4), RArm = V(-46, 0, 4), LElbow = V(10, 0, 30), RElbow = V(10, 0, -30), LLeg = V(26, 0, -7), RLeg = V(22, 0, 7), LKnee = V(-14, 0, 0), RKnee = V(-10, 0, 0) }),
	wyNose2 = P({ Root = V(-12, 0, 0), Waist = V(-28, 0, 0), Neck = V(32, 0, -12), LArm = V(-46, 0, -4), RArm = V(-46, 0, 4), LElbow = V(10, 0, 30), RElbow = V(10, 0, -30), LLeg = V(26, 0, -7), RLeg = V(22, 0, 7), LKnee = V(-14, 0, 0), RKnee = V(-10, 0, 0) }),
	-- Glide, the second short cut: cross-legged in the air; the feather beside him; a deep breath; he blows; there it goes; and down
	lvSit = P({ Root = V(4, 0, 0), RootDrop = V(1.35, 0, 0), Waist = V(-4, 0, 0), Neck = V(0, 0, 0), LArm = V(16, 0, -50), RArm = V(16, 0, 50), LElbow = V(16, 0, 0), RElbow = V(16, 0, 0), LLeg = V(143, 22, -78), RLeg = V(153, -27, 83), LKnee = V(-149, 0, 0), RKnee = V(-123, 0, 0) }),
	lvLook = P({ Root = V(4, 0, 0), RootDrop = V(1.35, 0, 0), Waist = V(-6, -14, -4), Neck = V(-10, -48, 0), LArm = V(16, 0, -50), RArm = V(16, 0, 50), LElbow = V(16, 0, 0), RElbow = V(16, 0, 0), LLeg = V(143, 22, -78), RLeg = V(153, -27, 83), LKnee = V(-149, 0, 0), RKnee = V(-123, 0, 0) }),
	lvIn = P({ Root = V(8, 0, 0), RootDrop = V(1.35, 0, 0), Waist = V(12, -18, 0), Neck = V(6, -40, 0), LArm = V(4, 0, -58), RArm = V(4, 0, 58), LElbow = V(44, 0, 0), RElbow = V(44, 0, 0), LLeg = V(143, 22, -78), RLeg = V(153, -27, 83), LKnee = V(-149, 0, 0), RKnee = V(-123, 0, 0) }),
	lvBlow = P({ Root = V(-2, 0, -6), RootDrop = V(1.35, 0, 0), Waist = V(-24, -26, -8), Neck = V(2, -38, 0), LArm = V(20, 0, -62), RArm = V(-26, 0, 44), LElbow = V(20, 0, 0), RElbow = V(20, 0, 0), LLeg = V(143, 22, -78), RLeg = V(153, -27, 83), LKnee = V(-149, 0, 0), RKnee = V(-123, 0, 0) }),
	lvUp = P({ Root = V(6, 0, 0), RootDrop = V(1.35, 0, 0), Waist = V(4, -14, 0), Neck = V(20, -36, 8), LArm = V(16, 0, -50), RArm = V(16, 0, 50), LElbow = V(16, 0, 0), RElbow = V(16, 0, 0), LLeg = V(143, 22, -78), RLeg = V(153, -27, 83), LKnee = V(-149, 0, 0), RKnee = V(-123, 0, 0) }),
	lvDown = P({ Root = V(4, 0, 0), RootDrop = V(1.35, 0, 0), Waist = V(-6, -4, 0), Neck = V(6, -8, 10), LArm = V(28, 0, -24), RArm = V(28, 0, 24), LElbow = V(30, 0, 0), RElbow = V(30, 0, 0), LLeg = V(143, 22, -78), RLeg = V(153, -27, 83), LKnee = V(-149, 0, 0), RKnee = V(-123, 0, 0) }),
	-- Growth, the last look: sitting on the old gate; a yawn; a stretch; was that its ear; hm; he holds fast; shaken from side to side; it bucks; he has
	-- the hang of it, one arm in the air; and flat on his belly, down over the edge
	grSit = P({ Waist = V(4, 0, 0), Neck = V(0, -10, 0), LArm = V(-10, 0, -26), RArm = V(-10, 0, 26), LElbow = V(8, 0, 0), RElbow = V(8, 0, 0), LLeg = V(84, 0, -8), RLeg = V(84, 0, 8), LKnee = V(-84, 0, 0), RKnee = V(-62, 0, 0) }),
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
--   string), Jolt (studs of shaking), Heat (0..1: the string and the light round the opening toward the stat's own light), Lamp (the light at the string), Whirl (how wide the wind fills the ring: 1 as
--   it does in the hub, 0 not at all), Turn (radians the whirl has turned), Lean (the whole gate turned about its foot), Ears ({ [-1], [1] }:
--   Splay for one wing alone), Tuck (radians its lower pair is still laid back behind the ring; only the last look has one)
local function pieces(k, S, color, into)
	local src, stage = propOf(k), TR.Stages[k]
	local prefix = #stage.Look + 5
	local ring, joint, low = src:GetAttribute("Ring"), src:GetAttribute("Hinge"), src:GetAttribute("LowHinge")
	local m = { Bar = stage.Bar, Up = 0, Splay = 0, Beat = 0, Fan = 1, Bend = ZERO, Open = 1, Loose = 0, Free = 0, Jolt = 0, Heat = 0, Lamp = 0, Whirl = 0, Turn = 0, Lean = CFrame.identity, Ears = { [-1] = 0, [1] = 0 }, Tuck = 0, Hidden = false }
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
	local bar, hottest = {}, color:Lerp(WHITE, 0.4)
	for i = 1, BAR do
		bar[i] = add(part("String", V(1, THICK, THICK), glow, Enum.PartType.Cylinder), { Id = 40 + i })
	end
	local lamp = Instance.new("PointLight")
	lamp.Color, lamp.Range, lamp.Shadows, lamp.Brightness = color, 22, false, 0
	local held = add(part("Lamp", V(0.2, 0.2, 0.2), color), { Id = 0 })
	parts[held.N].Transparency = 1
	lamp.Parent = parts[held.N]
	m.Parts, m.Light = parts, lamp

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
		local hot = glow:Lerp(hottest, math.clamp(m.Heat, 0, 1))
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
			p.Color = glow:Lerp(hottest, math.clamp(heat, 0, 1))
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
		parts[i].Parent = if parts[i]:GetAttribute("Gold") then gilt else set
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

-- the film's own sky, n things in it: make(i) -> its name in Assets.CorridorProps (or the part itself), its size, and true if it is lit
-- from inside (the air bleaches every other colour this far out); place(i, t) -> CFrame in S, colour, alpha.
-- Each film gives the horizon one thing to do that is its stat's idea too, so nothing plain stands behind him
local function weather(S, n, make, place)
	local ids, parts, now, tint = {}, {}, {}, {}
	for i = 1, n do
		local what, size, glow = make(i)
		local m = if type(what) == "string" then FlightFilm.Cloud(what, 1, S, WHITE) or FlightFilm.Prop(what) else what
		local p = m and (if m:IsA("BasePart") then m else m:FindFirstChildWhichIsA("MeshPart", true))
		if p then
			p:ClearAllChildren()
			p.Name, p.Size, p.Parent = "Weather", size, set
			if glow then
				p.Material = Enum.Material.Neon
			end
			if p ~= m then
				m:Destroy()
			end
			table.insert(ids, i)
			table.insert(parts, p)
		end
	end
	return function(t)
		for k, i in ids do
			local cf, color, alpha = place(i, t)
			now[k] = S * cf
			if color ~= tint[k] then
				tint[k], parts[k].Color = color, color
			end
			parts[k].Transparency = 1 - (alpha or 1)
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
	local upper, home, grown = nil, CFrame.identity, 1
	for _, w in list do
		upper = if w.Pivot and w.Outer and not w.Low and w.Side < 0 then w else upper
	end
	function W.Edge(high) -- where a point of the left wing is now, in the world: 5.5 studs out from the middle and `high` up, as it is built
		return upper and home * (upper.Turn * V(-5.5, high, upper.Rest.Position.Z) * grown)
	end
	local seen = nil
	function W.Set(at, size, open, shown, beat, shine)
		home, grown = at, size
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
		g.Parent = set
		parts[i], now[i] = g, S * CFrame.new(0, -90, 0)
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
-- again: the server puts the grown pair on in the middle of the film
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

-- one thing at a time, in the title's letters: the stat with its new level, then the number it won
local function words(name, text, at, size, grad)
	local g = UITheme.screenGui(lp:FindFirstChildOfClass("PlayerGui"), "WorkshopWords", 48) -- under the picture's bars (49): what comes from below rises out from behind them
	local l = UITheme.label(g, { Name = name, Text = text, Size = size, Position = at, ZIndex = 5, Stroke = 0.14, Glint = true })
	UITheme.gradText(l, grad)
	local k = Instance.new("UIScale")
	k.Name, k.Parent = "PopScale", l
	return g, l, k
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

------------------------------------------------------------------------------------------------ the films
-- each: fn(f) -> { Length, Shots, Still (Reduced Motion's shots), Slow, Cues, Pose (list), Wings (list: second, WingMotion's mode), Power(t),
-- Words (where the two stand on the screen), Word(label, its UIScale, seconds) = how they come, Step(t) -> root CFrame in S, does he stand on the
-- ground }. f = { S, m (the gate in pieces), n (the grown one), Stand, Short, Calm, Color, Tier, Wide, Pad, Side, Film, Say(which), Let() }

local FILM = {}

FILM.WingSize = function(f)
	local m, stand = f.m, f.Stand
	local T = if f.Short then { Blow = { 0.1 }, Over = 0, Face = 0, Hold = 0.02, Burst = 0.38, Name = 0.52, Flap = 0.9, Top = 1.22, Won = 1.46, End = 2.6 }
		else { Blow = { 0.34, 0.8, 1.24 }, Over = 1.66, Face = 2.98, Hold = 3.86, Burst = 4.24, Name = 4.5, Flap = 5.4, Top = 5.92, Won = 6.4, End = 7.96 }
	local here, there = V(0, stand, -7), V(0, stand + 8.5, -22) -- where he stands, and where he hangs in the last picture: over the lawn that his wings cover
	local rays, shine, shadow = lightWings(f.Tier, f.Color), shiner(f.Tier, f.Color), shade(f.S, f.Tier, stand)
	local big = if rays then 40 / rays.Span else 1
	local own = WingsConfig.List[f.Tier].Colors
	-- real light for the giants: a flat fill alone makes paper of them, light from one side shows every feather
	local torch = part("Torch", V(0.2, 0.2, 0.2), WHITE)
	torch.Transparency, torch.Parent = 1, set
	local beam = Instance.new("SpotLight")
	beam.Color, beam.Range, beam.Angle, beam.Shadows, beam.Brightness = own.Trail:Lerp(WHITE, 0.7), 50, 130, false, 0
	beam.Parent = torch
	local pale = own.Primary.R * 0.21 + own.Primary.G * 0.72 + own.Primary.B * 0.07
	local dim = 1 - 0.8 * math.clamp((pale - 0.6) / 0.38, 0, 1) -- pale wings shine in plain daylight already: the full light bleaches them

	-- the grass before the lens, which bows in the wind of every beat; the shade runs over it from the far end to the lens
	local GREEN = { C(122, 196, 82), C(98, 172, 70), C(146, 210, 96) }
	local grass, blade, now, seen = {}, {}, {}, {}
	for i = 1, if f.Short or f.Calm then 0 else 18 do
		local s, away = if i % 2 == 0 then 1 else -1, (i / 18) ^ 1.3
		local k = 1.35 - 0.5 * away + 0.3 * rnd(i, 1)
		local b = FlightFilm.Cloud(if i % 3 == 0 then "Tuft2" else "Tuft1", k, f.S * CFrame.new(0, -90, 0), GREEN[i % 3 + 1]) or part("Tuft", V(1, 2.2, 1) * k, GREEN[i % 3 + 1], nil, Enum.Material.SmoothPlastic)
		b.Parent = set
		blade[i] = b
		grass[i] = { At = V(1.9 - away + s * (3 + 0.9 * rnd(i, 3) + 3.4 * away), 0, -22.4 + 8 * away), High = b.Size.Y, Turn = 6.3 * rnd(i, 4), Side = -s * 0.12 * rnd(i, 5), Lag = 0.13 - 0.1 * away }
	end

	-- his feathers rain down out of the open wings, some of them gold and right on the lens
	local rain = flock(f.S, if f.Calm then 0 else 20, function(i)
		return plume(0.4 + 0.4 * rnd(i, 9), if i % 3 == 0 then GOLD elseif i % 3 == 1 then own.Primary:Lerp(WHITE, 0.2) else own.Secondary:Lerp(WHITE, 0.2))
	end, function(i, t)
		if t < T.Burst then
			return nil
		end
		local a, r = i * 2.4, 2 + 9 * rnd(i, 1)
		if t < T.Top then
			local x = t - T.Burst
			local y = 15 + 9 * rnd(i, 2) - (9 + 7 * rnd(i, 3)) * x
			return y > 0.3 and CFrame.new(math.cos(a) * r * O(t, T.Burst, T.Burst + 0.4) + 0.8 * math.sin(2.6 * x + i), y, -9 + math.sin(a) * r * O(t, T.Burst, T.Burst + 0.4)) * CFrame.Angles(0.9 * math.sin(3 * x + i), a + 1.5 * x, 0.9 * math.cos(2.4 * x + 2 * i)) or nil
		end
		local x = t - T.Top -- seen from above: they sail down onto the lawn
		local y = math.max(10 + 16 * rnd(i, 4) - (4 + 4 * rnd(i, 5)) * x, 0.15)
		local air = math.min(y, 1)
		return CFrame.new(math.cos(a) * (5 + 2 * r) + 0.9 * math.sin(2 * x + i) * air, y, there.Z + math.sin(a) * (3 + 1.1 * r)) * CFrame.Angles(0.6 * math.sin(2.4 * x + i) * air, a + 0.8 * x * air, 0.6 * math.cos(2 * x + 2 * i) * air)
	end, 2, 1.4)

	local out = { Length = T.End, Words = { Name = { 0.5, 0.79 }, Won = { 0.5, 0.27 } } }
	out.Word = function(_, size, x) -- it grows, like all else here
		size.Scale = 0.08 + 0.92 * back(x / 0.5)
	end
	-- the lens in the grass under him: what bursts open over it throws it back, far enough to see all of him
	local up = { Cam = function()
		local t = f.Film.T
		local k = O(t, T.Burst, T.Burst + 0.5)
		return f.S * V(0.7 - 1.2 * k, 0.5 + 0.1 * k, -10.4 - 4.2 * k - 0.6 * R(t, T.Burst + 0.4, T.Top))
	end, Look = function()
		return f.S * V(0, 5.6, -7.4):Lerp(V(0, 9.4, -7.6), O(f.Film.T, T.Burst, T.Burst + 0.5))
	end, Mm = { 23, 17 }, Ease = "Out", Hand = 0.35, Roll = { -7, 3 } }
	local top = { Cam = { there + V(0.8, 11, -1.5), there + V(0, 23, 0.6) }, Look = { there + V(0, 0, 1.4), there + V(0, 0, 3.6) }, Mm = 24, Ease = "Out", Hand = 0.12, Roll = { -12, 0 } }
	up.At, top.At = if f.Short then 0 else T.Burst - 0.06, T.Top
	out.Shots = if f.Short then { up, top } else {
		{ At = 0, Cam = function() -- the lens drops into the grass and stays lying there
			local t = f.Film.T
			return f.S * (V(2.7, 1.5, -27.6):Lerp(V(1.8, 1.2, -25.8), E(t, 0, T.Over)) + V(0, 7.5 * (1 - I(t, 0.02, 0.42)) + 0.4 * bump(t, 0.42, 0.07, 0.15), 0))
		end, Look = { V(-0.6, 5.8, 0), V(-0.4, 4.6, 0) }, Mm = { 25, 28 }, Roll = { -3, 0 }, Hand = 0.2 },
		{ At = T.Over, Cam = { V(30, 18, -33), V(26, 24, -35) }, Look = { V(-1, 1.5, -13), V(-2, 0, -17) }, Mm = 22, Hand = 0.15 },
		{ At = T.Face, Cam = { V(1.8, 0.9, -12.8), V(0.8, 0.7, -11.8) }, Look = { V(0, 4.4, -7.3), V(0, 4.2, -7.6) }, Mm = { 32, 40 }, Hand = 0.15, Soft = 0.3 },
		up, top,
	}
	out.Slow = not f.Short and { { At = T.Burst + 0.1, Speed = 0.17, For = 1, In = 0.06, Out = 0.18 } } or nil
	out.Still = { { At = T.Top, Cam = there + V(0, 23, 0.6), Look = there + V(0, 0, 3.6), Mm = 24 } }
	table.insert(out.Still, 1, { At = if f.Short then 0 else T.Burst - 0.06, Cam = V(-0.4, 0.6, -15), Look = V(0, 9.4, -7.6), Mm = 17 })
	if not f.Short then
		table.insert(out.Still, 1, { At = T.Face, Cam = V(1, 0.7, -11.2), Look = V(0, 4.2, -7.5), Mm = 34 })
		table.insert(out.Still, 1, { At = 0, Cam = V(27, 21, -34), Look = V(-1.5, 0.5, -15), Mm = 22 })
	end
	out.Pose = if f.Short then { { 0, "wsTight" }, { T.Burst, "wsOpen", 0.09 }, { T.Top - 0.02, "wsSky", 0.02 } }
		else { { 0, "wsWait" }, { 0.86, "wsWhat", 0.22 }, { T.Over + 0.16, "wsUp", 0.16 }, { T.Over + 0.42, "wsDown", 0.12 }, { T.Over + 0.64, "wsUp", 0.18 }, { T.Over + 0.92, "wsDown", 0.12 },
			{ T.Face - 0.04, "wsRight", 0.04 }, { T.Face + 0.34, "wsUs", 0.2 }, { T.Hold, "wsTight", 0.24 }, { T.Burst, "wsOpen", 0.09 }, { T.Top - 0.02, "wsSky", 0.02 } }
	out.Wings = { { 0, "idle" }, { T.Hold - 0.1, "charge" }, { T.Burst, "flare" } }
	out.Power = function(t)
		return 0.2 + 0.8 * E(t, T.Hold - 0.1, T.Burst)
	end

	local cues = {
		{ At = 0, Do = function() light({ ClockTime = 12, Brightness = 2.4, ExposureCompensation = -0.05 }, 0) end },
		{ At = T.Name, Keep = true, Sfx = "WingGrow", Do = function() f.Say("Name") end },
		{ At = T.Top, Sfx = "WhooshBig", Opts = { Volume = 0.7 }, Do = function()
			f.Say()
			light({ ClockTime = 10, Brightness = 2, ExposureCompensation = -0.1 }, 0.1)
		end },
		{ At = T.Won, Keep = true, Sfx = "HarpGliss", Opts = { Volume = 0.6 }, Do = function() f.Say("Won") end },
		{ At = T.End - 0.3, Keep = true, Do = function() light({}, 0.5) end },
	}
	local function cue(c)
		table.insert(cues, c)
	end
	for i, at in T.Blow do -- a beat of the gate's wings: the lawn jumps, the light behind him flares and his shadow leaps
		cue({ At = at, Shake = { 0.3 + 0.2 * i, 0.25 }, Sfx = "WingSlam", Opts = { Volume = 0.55 + 0.15 * i, Pitch = 1.12 - 0.08 * i }, Do = function()
			for _, s in { -1, 1 } do
				FlightFilm.Emit("WfPound", f.S * CFrame.new(s * m.Wide / 2, 0.5, -0.4))
			end
			if not (f.Calm or f.Short) then
				light({ ClockTime = 12, Brightness = 2.4 - 0.4 * i, ExposureCompensation = -0.05 - 0.13 * i, OutdoorAmbient = C(128, 136, 176) }, 0.16)
			end
		end })
		cue({ At = at, Sfx = "HitSub", Opts = { Volume = 0.35 + 0.1 * i } })
	end
	cue({ At = T.Hold, Do = function()
		FlightFilm.Emit("WfGather", f.S * CFrame.new(here), f.Color)
	end })
	cue({ At = T.Burst, Shake = { 1.5, 0.7 }, Sfx = "HitBoom", Opts = { Volume = if f.Short then 0.8 else 1 }, Do = function()
		light({ ClockTime = 12, Brightness = 2.6, ExposureCompensation = -0.05 }, 0.05)
		FlightFilm.Emit("WfBurst", f.S * CFrame.new(0, 7, -5), f.Color)
		FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, here.Z) * CFrame.Angles(0, math.pi, 0)) -- away from the lens in the grass
	end })
	cue({ At = T.Burst, Sfx = "WingUnfurl", Opts = { Volume = 1.2, Pitch = 0.75 } })
	cue({ At = T.Burst + 0.12, Sfx = "FeatherFlutter", Opts = { Volume = 0.8 } })
	cue({ At = T.Flap, Shake = { 0.8, 0.4 }, Sfx = "WingFlapBig" })
	cue({ At = T.Won, Shake = { 0.5, 0.3 }, Do = function()
		FlightFilm.Emit("WfRing", f.S * CFrame.new(there.X, 0.7, there.Z))
		FlightFilm.Emit("WfSettle", f.S * CFrame.new(there + V(0, 3, 3)), f.Color)
	end })
	if f.Short then
		cue({ At = 0, Sfx = "RiserReverse", Opts = { Land = T.Burst, Volume = 0.6 } })
	else
		cue({ At = 0, Sfx = "BedForge", Opts = { Volume = 0.8 } })
		cue({ At = 0, Sfx = "CueForge", Opts = { Land = T.Burst, Volume = 0.8 } })
		cue({ At = T.Over, Sfx = "WhooshLow", Opts = { Volume = 0.7 } })
		for _, at in { T.Over + 0.46, T.Over + 0.96 } do -- he flaps, and it flaps
			cue({ At = at, Sfx = "ClothRush", Opts = { Volume = 0.5 } })
			cue({ At = at + 0.05, Sfx = "WingFlapBig", Opts = { Volume = 0.45, Pitch = 0.75 }, Shake = { 0.25, 0.2 } })
		end
		cue({ At = T.Face, Sfx = "SparkleRise", Opts = { Volume = 0.5 }, Do = function() light({ ClockTime = 12, Brightness = 1.8, ExposureCompensation = -0.2 }, 0.05) end })
		cue({ At = T.Burst - 0.8, Sfx = "RiserShort", Opts = { Land = 0.8, Volume = 0.8 } })
		cue({ At = T.Hold + 0.02, Sfx = "Hush", Opts = { For = T.Burst - T.Hold, To = 0.05 } })
		cue({ At = T.Burst, Sfx = "HitMagic", Opts = { Volume = 0.8 } })
	end
	out.Cues = cues

	out.Step = function(t, clock)
		-- the gate: its wings beat, the light behind him flares, and his shadow leaps a length farther
		local beat, fan, jolt, flare, reach, gust = 0, 1, 0, 0, 0, 0
		for i, at in T.Blow do
			local draw = E(t, at - 0.3, at - 0.05) * (1 - E(t, at - 0.045, at + 0.01))
			beat += 0.5 * bump(t, at - 0.02, 0.05, 0.4) - (0.4 + 0.1 * i) * draw
			fan += -0.35 * draw + 0.3 * bump(t, at, 0.04, 0.25)
			jolt += 0.3 * dying(t, at, 9)
			flare += dying(t, at, 5)
			reach += if f.Calm then (if t < at then 0 else 1) else O(t, at, at + 0.36)
		end
		m.Beat, m.Fan, m.Jolt = beat, fan, jolt + 0.3 * dying(t, T.Burst, 6)
		m.Heat, m.Lamp = 0.25 + 0.6 * math.min(flare, 1), 0.5 + 1.6 * math.min(flare, 1)
		m.Whirl, m.Turn = 1, clock * 2
		m.Draw(clock)
		local open = t >= T.Burst
		local above = t >= T.Top
		-- the shadow: what he will be, before he is
		if above then -- under the giants, thrown a little to one side
			shadow(V(3.4, 0, there.Z - 6), big, -big, 0.5, 1, 1.02, 0.1 * math.sin(2.2 * (t - T.Top)))
		else
			local step = math.min(reach, 3) / 3
			local flap = bump(t, T.Over + 0.44, 0.1, 0.24) + bump(t, T.Over + 0.94, 0.1, 0.24) - 0.5 * bump(t, T.Over + 0.2, 0.16, 0.12) - 0.5 * bump(t, T.Over + 0.68, 0.18, 0.12)
			shadow(V(0, 0, here.Z + 0.4), 1 + 0.5 * step, 0.4 + 1.35 * step, 0.3 + 0.25 * step, 1 + 1.1 * step, 0.55 + 0.45 * step, 0.75 * flap)
		end
		for i, g in grass do
			for _, at in T.Blow do
				gust += dying(t, at + g.Lag, 4) * (0.6 + 0.4 * math.cos((t - at) * 14))
			end
			local lean = -(0.12 + 0.55 * math.min(gust, 1.3) + 0.03 * math.sin(clock * 2.4 + i))
			gust = 0
			now[i] = f.S * (if t < T.Over then CFrame.new(g.At) * CFrame.Angles(lean, 0, g.Side) * CFrame.new(0, 0.44 * g.High, 0) * CFrame.Angles(0, g.Turn, 0) else CFrame.new(0, -90, 0))
			local dark = math.clamp((7 + 32 * math.min(reach, 3) / 3 * 0.86 + g.At.Z) / 2, 0, 1) -- the shadow's edge has come as far as this blade
			if dark ~= seen[i] then
				seen[i], blade[i].Color = dark, GREEN[i % 3 + 1]:Lerp(C(60, 114, 72), dark)
			end
		end
		if blade[1] then
			workspace:BulkMoveTo(blade, now, Enum.BulkMoveMode.FireCFrameChanged)
		end
		rain(t)
		-- him: on the lawn before the gate; the giants lift him off it
		local lift = if above then 0 else 4.6 * O(t, T.Burst, T.Burst + 0.55) + 0.8 * bump(t, T.Flap, 0.14, 0.4)
		local cf = CFrame.new(if above then there else here + V(0, lift, 0))
		local hold = E(t, T.Hold, T.Burst) * (if open then 0 else 1)
		cf *= CFrame.Angles(0.02 * math.sin(clock * 38) * hold, 0, 0)
		local hot = dying(t, T.Burst, if f.Short or f.Calm then 10 else 22)
		if rays then
			local flap = if above then 0.12 * math.sin(2.2 * (t - T.Top)) else 0.55 * bump(t, T.Flap - 0.03, 0.1, 0.4) - 0.3 * bump(t, T.Flap - 0.24, 0.2, 0.06)
			local lie = if above then 1.36 else -0.5 - 0.62 * O(t, T.Burst, T.Burst + 0.5) -- they lean out over the lens, or he lies back on them over the lawn
			local clear = rays.Fore * (if above then big else 0.8 + (big - 0.8) * O(t, T.Burst, T.Burst + 0.24)) -- what holds the two together stays behind him, however large
			rays.Set(f.S * cf * (if above then CFrame.new(0, -1.3 - clear, 1.4) else CFrame.new(0, 0.65 + 0.6 * clear, 0.6 + 1.1 * clear)) * CFrame.Angles(lie, 0, 0), if above then big else 0.8 + (big - 0.8) * O(t, T.Burst, T.Burst + 0.24), if above then 1.02 else 0.1 + 0.94 * O(t, T.Burst, T.Burst + 0.2), open, flap, math.min(0.1 + 0.9 * hot, 1))
		end
		shine(0.35 * hold, rays ~= nil and open)
		if t >= T.Face and not (open or f.Short) then -- the light on the lawn finds his face as he bends over the lens
			torch.CFrame, beam.Brightness = f.S * CFrame.lookAt(V(2.6, 0.5, -12.6), V(0, 4.4, -7.4)), 1.7 * E(t, T.Face, T.Face + 0.2) * (1 - 0.6 * hold)
		elseif open then
			torch.CFrame = f.S * (if above then CFrame.lookAt(there + V(0, 16, -4), there) else CFrame.lookAt(V(0, 0.6, -13), V(0, 14, -9)))
			beam.Brightness = (if above then 1.6 else 2.4 + 4 * hot) * dim
		end
		return cf, not open
	end
	return out
end

FILM.TopSpeed = function(f)
	local m, stand = f.m, f.Stand
	local T = if f.Short then { Go = 0.38, Turn = 0.6, Name = 0.68, Come = 1.04, Skid = 1.42, Stop = 1.78, Won = 1.7, End = 2.6 }
		else { Go = 0, Turn = 1.02, Run = 1.3, Halt = 2.3, Shoes = 3.3, Face = 3.62, Knock = 4.3, Start = 4.9, Off = 5.24, Gone = 5.92, Name = 5.42, Last = 6.1, Come = 6.22, Skid = 6.86, Stop = 7.24, Won = 7.1, End = 8.19 }
	local here = if f.Short then V(-1.2, stand, -7) else V(-0.6, stand, -9) -- where he starts, and his double stays
	local function way(x, z) -- (before pen 7 the gift stand is in the way: he goes round on the other side)
		return V(if f.Side > 0 then 8 - x else x, stand, z)
	end
	local wait = way(1.6, -30) -- where he waits for the lens that ran after him
	local stop = if f.Short then V(if f.Side > 0 then 4.6 else -0.6, stand, -27) else V(0, stand, -17.5) -- where he comes to rest in the last picture
	local pad = f.Pad * V(1, 0, 1)
	-- his ways over the lawn: off past the lens and, in the whole film, round behind it; and back out of the depth
	local off = FlightFilm.Path(if f.Short then { here, V(1.6, stand, -12), V(5.4, stand, -20), V(5, stand, -34), V(-2, stand, -48), V(-16, stand, -58) }
		else { here, way(3, -15), way(6.6, -24), way(7.4, -38), way(3, -48.5), way(-6.5, -48), way(-11, -39.5), way(-7, -32), way(0, -28.6) })
	local home = FlightFilm.Path({ pad + V(4, stand, -44), pad + V(27, stand, -22), pad + V(24, stand, 10), stop + V(15, 0, -19), stop + V(6, 0, -7), stop }) -- slantwise at the lens: his heels before him, his head behind
	local away = not f.Short and FlightFilm.Path({ wait, way(1.4, -42), way(-4, -53), pad + V(29 * f.Side, stand, 4), pad + V(26 * f.Side, stand, -26) })
	local function come(t) -- 0..1 along the way home: flat out, then on his heels
		return if t < T.Skid then 0.86 * R(t, T.Come, T.Skid) else 0.86 + 0.14 * O(t, T.Skid, T.Stop)
	end
	local out = { Length = T.End, Words = { Name = { 0.5, 0.76 }, Won = { 0.75, 0.4 } } }
	out.Word = function(l, size, x) -- blown in from the side, and it wobbles until it stands
		local home = l:GetAttribute("X") or l.Position.X.Scale
		l:SetAttribute("X", home)
		local late = 1 - O(x, 0, 0.26)
		l.Position = UDim2.new(home + 1.1 * late - 0.05 * bump(x, 0.2, 0.08, 0.2), 0, l.Position.Y.Scale, 0)
		l.Rotation = 24 * late - 13 * math.exp(-4.5 * math.max(x - 0.2, 0)) * math.sin(19 * math.max(x - 0.2, 0))
		size.Scale = 1
	end
	local function run(t) -- the lens on its own two feet: it bobs with every step
		local step = if t < T.Halt then 1 else math.exp(-9 * (t - T.Halt))
		return V(0.16 * math.sin(t * 13), 0.34 * math.abs(math.sin(t * 13)), 0) * step
	end
	local jog = not f.Short and FlightFilm.Path({ way(3.6, -20.5), way(6.4, -28.4), way(2.9, -35.4) })
	if f.Short then
		-- one take: he is off, the lens turns after him and finds the tracks, and out of the depth he is back already
		local L = V(0.8, 2.6, -15.2)
		out.Shots = { { At = 0, Mm = 27, Hand = 0.5, Ease = "Linear", Cam = function()
			local t = f.Film.T
			return f.S * (L + V(0, 0.3, -1.7) * (1 - E(t, T.Go + 0.1, T.Turn + 0.3)) + V(0.5, 0.3, -0.7) * dying(t, T.Go, 5) + V(0, 0, 0.8) * R(t, 0, T.Go))
		end, Look = function()
			local t = f.Film.T
			local a = math.rad(8 - 177 * E(t, T.Turn, T.Turn + 0.46)) -- half round, over the side he went off to
			return f.S * (L + V(math.sin(-a) * 10, 0.1 - 0.5 * E(t, T.Go + 0.1, T.Turn + 0.3), math.cos(a) * 10)):Lerp(stop + V(2.6, 0.2, 0), E(t, T.Skid - 0.25, T.Stop + 0.05))
		end } }
	else
		out.Shots = {
			{ At = 0, Cam = function()
				local t = f.Film.T
				return f.S * (V(2.4, 2.9, -20.5):Lerp(V(3.2, 2.9, -19.2), E(t, 0.1, 0.9)) + V(0, 0.1, -0.7) * bump(t, 0.52, 0.1, 0.5))
			end, Look = function() -- it looks at what is left of him, and along what he left on the lawn
				local t = f.Film.T
				return f.S * (here + V(0.5, 0.3, 0)):Lerp(way(3.4, -13.6) - V(0, stand - 0.6, 0), E(t, 0.72, 1.06))
			end, Mm = { 30, 26 }, Hand = 0.8, Ease = "Linear" },
			{ At = T.Turn + 0.06, Blend = 0.3, Cam = function()
				local t = f.Film.T
				return f.S * (jog(E(t, T.Turn, T.Halt + 0.14)) - V(0, stand - 2.8, 0) + run(t) - V(0, 0.9, 0) * E(t, T.Shoes - 0.3, T.Shoes) + V(0, 0.75, 0) * E(t, T.Face - 0.16, T.Face + 0.16) + V(0, 0.05, -0.5) * dying(t, T.Knock, 5))
			end, Look = function() -- after him; then along the tracks, which lead round behind it, to a pair of shoes, and up
				local t = f.Film.T
				local at = off(0.3 + 0.7 * (0.34 * E(t, T.Turn, T.Halt) + 0.66 * E(t, T.Halt, T.Shoes)))
				at = V(at.X, 1.9 - 1.6 * E(t, T.Halt - 0.2, T.Halt + 0.4), at.Z):Lerp(wait + V(0, -stand + 0.4, 0), E(t, T.Shoes - 0.3, T.Shoes + 0.04))
				return f.S * at:Lerp(wait + V(0.1 + 0.8 * bump(t, T.Knock - 0.12, 0.14, 0.34), 1.15, 0), E(t, T.Face - 0.2, T.Face + 0.16)) -- (a little aside for the hand that knocks)
			end, Mm = { 23, 27 }, Hand = 0.7, Ease = "Linear" },
			{ At = T.Start, Cam = { way(-6.4, -39.4) - V(0, stand - 0.8, 0), way(-4.4, -41.4) - V(0, stand - 0.7, 0) }, Look = { wait + V(0, -0.2, 1), wait + V(0, 0, -5.4) }, Mm = { 27, 20 }, Hand = 0.4, Roll = { 7, 3 } },
			{ At = T.Last, Cam = { V(0.6, 1.5, -5.6), V(0.4, 1.9, -6.4) }, Look = { V(0.4, 3, -40), V(2.7, 3.1, -17.5) }, Mm = { 27, 31 }, Ease = "InOut", Hand = 0.3 },
		}
		out.Slow = { { At = T.Off + 0.02, Speed = 0.16, For = 1.1, In = 0.05, Out = 0.06 }, { At = T.Skid + 0.12, Speed = 0.4, For = 0.4, In = 0.06, Out = 0.12 } }
	end
	out.Still = if f.Short then {
		{ At = 0, Cam = V(0.8, 2.8, -16.6), Look = here - V(0, 0.3, 0), Mm = 27 }, { At = T.Turn, Cam = V(3.4, 2.8, -18), Look = V(0.8, 1.8, -9), Mm = 24 }, { At = T.Skid, Cam = V(0.8, 2.5, -14.6), Look = stop + V(2.6, 0.2, 0), Mm = 27 },
	} else {
		{ At = 0, Cam = V(3, 2.9, -20), Look = V(0.6, 2.4, -10), Mm = 26 }, { At = T.Shoes, Cam = way(3.6, -37) - V(0, stand - 2.7, 0), Look = wait + V(0.1, 1, 0), Mm = 28 },
		{ At = T.Start, Cam = way(-5.4, -39.6) - V(0, stand - 0.8, 0), Look = wait + V(0, -0.5, -2), Mm = 22 }, { At = T.Last, Cam = V(0.4, 1.8, -6), Look = V(2.7, 3.1, -17.5), Mm = 30 },
	}
	out.Pose = if f.Short then { { 0, "tsSet" }, { T.Go - 0.1, "tsGo", 0.1 }, { T.Come, "tsDash", 0.02 } }
		else { { 0, "tsGo" }, { 1, "tsDash", 0.05 }, { 1.12, "tsDash2", 0.1 }, { 1.24, "tsDash", 0.1 }, { 1.36, "tsDash2", 0.1 }, { 1.48, "tsDash", 0.1 }, { 1.6, "tsDash2", 0.1 }, { T.Turn + 1, "tsNails", 0.02 }, { T.Face + 0.16, "tsThere", 0.2 }, { T.Knock - 0.1, "tsKnock", 0.12 }, { T.Knock + 0.28, "tsThere", 0.16 }, { T.Start - 0.03, "tsSet", 0.03 }, { T.Off - 0.1, "tsGo", 0.12 }, { T.Off + 0.1, "tsDash2", 0.12 }, { T.Off + 0.26, "tsDash", 0.14 }, { T.Off + 0.42, "tsDash2", 0.14 } }
	for t = T.Come, T.Skid - 0.16, 0.12 do
		table.insert(out.Pose, { t + 0.02, if #out.Pose % 2 == 0 then "tsDash" else "tsDash2", 0.08 })
	end
	for _, p in { { T.Skid - 0.05, "tsSkid", 0.12 }, { T.Stop, "tsSway", 0.2 }, { T.Stop + 0.24, "dustOff" } } do
		table.insert(out.Pose, p)
	end
	out.Wings = if f.Short then { { 0, "ride" }, { T.Skid - 0.05, "flare" }, { T.Stop + 0.2, "hover" } } else { { 0, "ride" }, { T.Turn + 1, "idle" }, { T.Start, "ride" }, { T.Skid - 0.05, "flare" }, { T.Stop + 0.3, "hover" } }

	-- what he leaves behind: his double in dust, burning tracks, sods that jump up either side of his way
	local dust = dustman(f.Tier)
	local function offAt(u) -- the second he passed there
		return if f.Short then T.Go + 0.3 * u elseif u < 0.32 then -1 else T.Turn - 0.04 + 1.04 * (u - 0.32) / 0.68
	end
	local fire = tracks(f.S, off, if f.Short then 13 else 26, 0.04, if f.Short then 1 else 0.94, offAt, if f.Short then 1.5 else 4.6, if f.Short then 3 else 2)
	local back = tracks(f.S, home, 26, 0.2, 0.93, function(u)
		return T.Come + (T.Skid - T.Come) * u / 0.86
	end, 1.5, 1)
	local path = away and tracks(f.S, away, 18, 0.02, 0.9, function(u) return T.Off + 0.02 + 0.75 * u ^ 0.6 end, 2.6, 2)
	local rows = if f.Calm then 0 elseif f.Short then 9 else 14
	local sods = flock(f.S, rows * 2 + 12, function(i)
		return sod(0.8 + 0.9 * rnd(i, 1), i % 3 == 0)
	end, function(i, t)
		local s = if i % 2 == 0 then 1 else -1
		if i > rows * 2 then -- two furrows before his heels
			local k = (i - rows * 2) / 12
			local t0 = T.Skid + (T.Stop - T.Skid) * 0.7 * k
			return thrown(t, t0, home(come(t0)) * V(1, 0, 1) + V(s * 0.8, -0.4, 0.9), V(s * (3 + 5 * rnd(i, 3)), 9 + 8 * rnd(i, 4), 8 + 10 * rnd(i, 5)), V(4 * rnd(i, 6), 2, 4 * rnd(i, 7)), 0.5, 1.6)
		end
		local u = 0.08 + 0.84 * math.ceil(i / 2) / rows
		local p, q = off(u), off(u + 0.02)
		local side = (q - p).Unit:Cross(Vector3.yAxis) * s
		return thrown(t, offAt(u), p * V(1, 0, 1) + side * 1.7 - V(0, 0.6, 0), side * (4 + 5 * rnd(i, 3)) + V(0, 11 + 9 * rnd(i, 4), 0), V(3 * rnd(i, 6), 2, s * -4 * rnd(i, 7)), 0.6, 1.5)
	end, 2.4)
	-- the dust he outran rolls in after him, past him and past the lens
	local roll = flock(f.S, if f.Calm then 0 else 14, function(i)
		local b = FlightFilm.Cloud(if i % 2 == 0 then "Wad1" else "Wad2", 0.15 + 0.1 * rnd(i, 1), f.S * CFrame.new(0, -90, 0), C(255, 238, 206)) or part("Wad", V(2, 2, 2), SOIL, Enum.PartType.Ball, Enum.Material.SmoothPlastic)
		b.Transparency = 0.35
		return b
	end, function(i, t)
		local x = t - T.Skid - 0.02 - 0.24 * rnd(i, 2)
		if x < 0 or x > 1.15 then
			return nil
		end
		local s = if i % 2 == 0 then 1 else -1
		local z = -15 + (31 + 9 * rnd(i, 3)) * (1 - (1 - x / 1.15) ^ 1.5)
		return CFrame.new(stop.X + s * (1.6 + 5 * rnd(i, 4) + 3 * x) - 0.8 * math.min(z - 2, 0), 0.5 + 1.6 * rnd(i, 5) * E(x, 0, 0.5), stop.Z + z) * CFrame.Angles(-4 * x, i * 1.9, s * x)
	end, 3, 1.7)

	local warm = { ClockTime = 16.2, Brightness = 2.5, ExposureCompensation = -0.04, OutdoorAmbient = C(206, 160, 138), AtmosphereDecay = C(255, 172, 112) }
	local cues = {
		{ At = 0, Do = function() light(warm, 0) end },
		{ At = T.Name, Keep = true, Do = function() f.Say("Name") end },
		{ At = if f.Short then T.Skid - 0.04 else T.Last, Do = function() f.Say() end },
		{ At = T.Skid, Sfx = "HeelSkid" },
		{ At = T.Skid, Shake = { 0.9, 0.4 }, Sfx = "RockDebris", Opts = { Volume = 0.7 } }, { At = T.Skid, Sfx = "WingUnfurl", Opts = { Volume = 0.7 } },
		{ At = T.Skid + 0.1, Sfx = "WhooshBig", Opts = { Land = 0.2, Volume = 0.7 }, Do = function() puff("WfDust", f.S * CFrame.new(stop.X, 0.4, stop.Z - 5), 0.8) end },
		{ At = T.Won, Keep = true, Sfx = "WhooshFast", Opts = { Volume = 0.8, Pitch = 1.1 }, Do = function() f.Say("Won") end },
		{ At = T.Stop, Sfx = "BodyThud", Opts = { Volume = 0.5 }, Do = function() puff("WfDust", f.S * CFrame.new(stop.X, 0.3, stop.Z), 0.5) end },
		{ At = T.Stop + 0.5, Sfx = "HarpGliss", Opts = { Volume = 0.5 } },
		{ At = T.End - 0.5, Keep = true, Do = function() light({}, 0.6) end },
	}
	local function cue(c)
		table.insert(cues, c)
	end
	for k = 0, 4 do -- his plume, far off and nearer
		local at = T.Come + (T.Skid - T.Come) * k / 5
		cue({ At = at, Do = function()
			puff("WfWake", f.S * CFrame.new(home(come(at)) * V(1, 0, 1) + V(0, 0.6, 0)), 1.2)
		end })
	end
	if f.Short then
		cue({ At = 0, Sfx = "RiserReverse", Opts = { Land = T.Go, Volume = 0.6 } })
		cue({ At = T.Go, Shake = { 1.5, 0.45 }, Sfx = "HitBoom", Opts = { Volume = 0.8 }, Do = function()
			FlightFilm.Emit("WfRing", f.S * CFrame.new(here.X, 0.7, here.Z) * CFrame.Angles(0, math.pi, 0)) -- away from the lens
		end })
		cue({ At = T.Go, Sfx = "ZapDash" })
		cue({ At = T.Go, Sfx = "WhooshBy", Opts = { Land = 0.08 } })
		cue({ At = T.Turn, Sfx = "WhipPan", Opts = { Volume = 0.7 } })
		cue({ At = T.Come, Sfx = "SpeedRush", Opts = { Volume = 0.9 } })
	else
		cue({ At = 0, Sfx = "BedForge", Opts = { Volume = 0.6 } })
		cue({ At = 0, Sfx = "SonicBoom", Opts = { Volume = 0.8 }, Shake = { 1.2, 0.5 } })
		cue({ At = 0, Sfx = "CueChase", Opts = { Land = T.Off, Volume = 0.8 } })
		cue({ At = 0.5, Sfx = "FeatherFlutter", Opts = { Volume = 0.5 }, Do = function() puff("WfDust", f.S * CFrame.new(here.X, 1, here.Z), 0.3) end })
		cue({ At = T.Turn, Sfx = "WhipPan", Opts = { Volume = 0.8 } })
		cue({ At = T.Run, Sfx = "SpeedRush", Opts = { Volume = 0.6, Pitch = 1.15 } })
		cue({ At = T.Halt, Sfx = "Hush", Opts = { For = 1, To = 0.12 } })
		cue({ At = T.Halt + 0.1, Sfx = "BreathIn", Opts = { Volume = 0.7 } })
		cue({ At = T.Face, Sfx = "SparkleRise", Opts = { Volume = 0.4 } })
		for i = 0, 1 do -- knock, knock
			cue({ At = T.Knock + 0.13 * i, Shake = { 0.5, 0.12 }, Sfx = "GlassTap" })
		end
		cue({ At = T.Start, Sfx = "RiserShort", Opts = { Land = T.Off - T.Start, Volume = 0.7 } })
		cue({ At = T.Off, Shake = { 1.6, 0.5 }, Sfx = "HitBoom", Do = function()
			FlightFilm.Emit("WfRing", f.S * CFrame.new(wait.X, 0.7, wait.Z) * CFrame.Angles(0, math.pi, 0)) -- it flies off behind him
			puff("WfDust", f.S * CFrame.new(wait.X, 0.4, wait.Z + 1.5), 0.5)
		end })
		cue({ At = T.Off, Sfx = "HitThunder1", Opts = { Volume = 0.5 } })
		cue({ At = T.Gone - 0.1, Sfx = "ZapDash" })
		cue({ At = T.Gone, Sfx = "WhooshBy", Opts = { Land = 0.08 } })
		cue({ At = T.Come, Sfx = "SpeedRush", Opts = { Volume = 0.9 } })
	end
	out.Cues = cues

	local dashed = false
	out.Step = function(t, clock)
		-- the gate only looks on: his wind tears at it
		local gust = if f.Short then dying(t, T.Go, 3) else dying(t, -0.2, 2)
		m.Whirl, m.Turn, m.Jolt = 1, clock * 2 + 6 * (1 - gust), 0.4 * gust
		m.Beat, m.Splay, m.Heat, m.Lamp = -0.7 * gust * math.cos(t * 9), 0.2 * gust, 0.3 + 0.6 * gust, 0.4 + gust
		m.Draw(clock)
		local start = if f.Short then T.Go else T.Off
		if t >= start and not dashed then -- his double takes his place, posed as he was in the frame before
			dust(f.S * (if f.Short then CFrame.new(here) * CFrame.Angles(0, -0.32, 0) else CFrame.new(wait) * CFrame.Angles(0, 0.1 * f.Side, 0)), 0)
			dashed = true
		elseif dashed then
			dust(nil, R(t, start + 0.14, start + (if f.Short then 0.9 else 1.1)))
		elseif t < 0.14 and not f.Short then
			dust(f.S * CFrame.new(here) * CFrame.Angles(0, -0.5, 0), 0)
		elseif not f.Short then
			dust(nil, R(t, 0.42, 1.3))
		end
		fire(t)
		back(t)
		if path then
			path(t)
		end
		sods(t)
		roll(t)
		-- him
		if t >= T.Come then
			local u = come(t)
			local at, ahead = home(u), home(math.min(u + 0.01, 1)) - home(math.max(u - 0.01, 0))
			local side = E(t, T.Skid - 0.1, T.Skid + 0.06) -- he throws himself across his way
			local face = math.atan2(-ahead.X, -ahead.Z)
			local turned = E(t, T.Stop + 0.02, T.Stop + 0.34)
			return CFrame.new(at) * CFrame.Angles(0, face + ((if face < 0 then -math.pi else math.pi) + 0.25 * (1 - turned) - face) * side, 0), true
		end
		if f.Short then
			if t < T.Go then
				return CFrame.new(here) * CFrame.Angles(0, -0.32, 0), true
			end
			return CFrame.new(0, -40, 0)
		elseif t < T.Turn - 0.04 then
			return CFrame.new(0, -40, 0) -- (only his pose is wanted, for the double)
		elseif t < T.Turn + 1 then -- a dot ahead of the lens, and round out of its picture
			local u = 0.32 + 0.68 * R(t, T.Turn - 0.04, T.Turn + 1)
			local ahead = off(math.min(u + 0.01, 1)) - off(u - 0.01)
			return CFrame.new(off(u)) * CFrame.Angles(0, math.atan2(-ahead.X, -ahead.Z), 0), true
		elseif t < T.Off then
			return CFrame.new(wait) * CFrame.Angles(0, 0.1 * f.Side, 0), true
		elseif t < T.Gone then -- slow motion: three long strides past the lens
			local u = R(t, T.Off, T.Gone)
			return CFrame.new(wait + V(0.6 * u, 0.5 * math.abs(math.sin(u * 7)), -1.5 * u - 14 * u * u)) * CFrame.Angles(0, -0.04, 0)
		end
		return CFrame.new(0, -40, 0)
	end
	return out
end

FILM.Glide = function(f)
	local m, stand = f.m, f.Stand
	local T = if f.Short then { Off = 0.2, Name = 0.42, Lie = 1.2, Clear = 1.5, Won = 1.62, End = 2.6 }
		else { Off = 0.9, Name = 3.5, Lie = 5.3, Clear = 5.7, Won = 6.1, End = 7.94 }
	local here = V(0, 0, -19) -- the lawn under him: a lens that goes all the way round him has room there
	local out = { Length = T.End, Words = { Name = { 0.5, 0.78 }, Won = { 0.75, 0.32 } } }
	out.Word = function(l, size, x) -- it floats up like a balloon, and stays afloat
		local home = l:GetAttribute("Y") or l.Position.Y.Scale
		l:SetAttribute("Y", home)
		l.Position = UDim2.fromScale(l.Position.X.Scale, home + 0.36 * (1 - O(x, 0, 0.8)) + 0.014 * math.sin(2.1 * x))
		l.Rotation = 7 * (1 - O(x, 0, 0.9)) + 2.6 * math.sin(1.5 * x)
		size.Scale = 0.5 + 0.5 * O(x, 0, 0.6)
	end
	-- how high he is, the lens round him (degrees from the plaza's side toward his right, studs off, studs over the lawn) and what it looks at (from
	-- his middle): one slow way without a cut, from his shoes past his face to the open sky, where he turns his feet toward the plaza's side
	local K = if f.Short then { 0, 0.4, 0.95, 1.55, T.End } else { 0, 1.2, 2.8, 4.3, 5.6, 6.8, T.End }
	local rise = FlightFilm.Path(if f.Short then { V(0, 0), V(0, 0.3), V(0, 3), V(0, 6.6), V(0, 7.4) } else { V(0, 0), V(0, 0.4), V(0, 2.8), V(0, 7), V(0, 10.4), V(0, 11.6), V(0, 12) }, K)
	local ring = FlightFilm.Path(if f.Short then { V(-34, 8.6, 1.2), V(-19, 7.8, 1.7), V(12, 5.6, 5.2), V(84, 8.8 * f.Wide, 11.4), V(134, 8.2 * f.Wide, 11.4) }
		else { V(-72, 10.4, 0.8), V(-54, 9.2, 1.4), V(-6, 5.3, 5), V(68, 9.6 * f.Wide, 12), V(112, 10.4 * f.Wide, 15.8), V(131, 8.8 * f.Wide, 16.2), V(138, 8.2 * f.Wide, 16) }, K)
	local aim = FlightFilm.Path(if f.Short then { V(0, -0.5, 0), V(0, -0.3, 0), V(0, 1, 0), V(0.4, 0, -0.4), V(1.1, 0.2, -1.1) }
		else { V(0, -0.4, 0), V(0, -0.3, 0), V(0, 1.3, 0), V(0, 0.2, 0), V(0, 0, 0), V(0.9, 0.2, -0.9), V(1.1, 0.2, -1.1) }, K)
	local function at(t)
		return here + V(0, stand + rise(t).Y + 0.12 * math.sin(1.9 * t) * R(t, T.Off, T.Off + 1), 0)
	end
	local DREAM = { Tint = C(242, 234, 255), Contrast = 0.06, Saturation = 0.06, In = 1.2 }
	local function shot(from)
		return { At = from, Mm = 27, Hand = 0.12, Ease = "Linear", Grade = DREAM, Cam = function()
			local e = ring(f.Film.T)
			return f.S * (here + V(math.sin(e.X * D) * e.Y, e.Z, -math.cos(e.X * D) * e.Y))
		end, Look = function()
			return f.S * (at(f.Film.T) + aim(f.Film.T))
		end }
	end
	out.Shots = { shot(0) }
	out.Slow = not f.Short and { { At = 2.45, Speed = 0.4, For = 1.2, In = 0.3, Out = 0.5 } } or nil
	local function view(from, t, far) -- Reduced Motion: a few stops on the way, wide enough for him to rise in them
		local e, p = ring(t), at(t)
		return { At = from, Mm = 23, Grade = DREAM, Cam = here + V(math.sin(e.X * D) * e.Y * far, e.Z, -math.cos(e.X * D) * e.Y * far), Look = p + aim(t) }
	end
	out.Still = if f.Short then { view(0, 0.35, 1), view(0.72, 0.93, 1.2), view(T.Lie + 0.27, T.End, 1) } else { view(0, 0.6, 1), view(1.6, 2.5, 1.2), view(3, 4.45, 1), view(T.Lie + 0.55, T.End, 1) }
	out.Pose = if f.Short then { { 0, "glToes" }, { 0.24, "glPaddle", 0.14 }, { 0.46, "glPaddle2", 0.16 }, { 0.72, "glOops", 0.16 }, { 0.98, "glEase", 0.24 }, { T.Lie, "glLie", 0.42 }, { 2.05, "glLie2", 0.16 }, { 2.25, "glLie", 0.16 }, { 2.42, "glLie2", 0.16 } }
		else { { 0, "stand" }, { 0.4, "glToes", 0.4 }, { 1, "glPaddle", 0.2 }, { 1.3, "glPaddle2", 0.24 }, { 1.62, "glPaddle", 0.24 }, { 1.94, "glPaddle2", 0.24 }, { 2.26, "glOops", 0.24 }, { 2.84, "glEase", 0.4 }, { 3.8, "glWide", 0.7 },
			{ T.Lie, "glLie", 0.8 }, { 6.5, "glLie2", 0.2 }, { 6.76, "glLie", 0.2 }, { 7.02, "glLie2", 0.2 }, { 7.28, "glLie", 0.2 }, { 7.54, "glLie2", 0.2 } }
	out.Wings = { { 0, "ride" }, { T.Off + (if f.Short then 0.3 else 0.9), "hover" }, { T.Lie + 0.1, "lie" } }

	-- what the lawn lets go of, the nearest to him first: clods, feathers, and one golden feather that ends where he does
	local n = if f.Calm then 14 else 40
	local loose = flock(f.S, n, function(i)
		return if i % 3 == 0 then plume(0.4 + 0.35 * rnd(i, 9), if i % 6 == 0 then GOLD else C(240, 232, 255)) else sod(0.35 + 1.3 * rnd(i, 1) ^ 2, i % 2 == 0)
	end, function(i, t)
		local a, r = i * 2.4, 1.5 + 13 * (i / n) ^ 0.8
		local t0 = T.Off - (if f.Short then 0.15 else 0.4) + (if f.Short then 0.025 else 0.09) * r + 0.3 * rnd(i, 2)
		local x = math.max(t - t0, 0)
		local go = (if f.Short then 3.4 else 1.5) + 1.6 * rnd(i, 3)
		local y = -0.75 + go * x * R(x, 0, 0.5) + 0.3 * math.sin(1.3 * t + i)* R(x, 0, 1)
		return CFrame.new(here.X + math.cos(a + 0.05 * x) * (r + 0.25 * x), y, here.Z + math.sin(a + 0.05 * x) * (r + 0.25 * x)) * CFrame.Angles(0.7 * x * (rnd(i, 4) - 0.3), a + 0.5 * x, 0.8 * x * (rnd(i, 5) - 0.4))
	end, 1.6, 1.6)
	local lead = flock(f.S, 1, function()
		return plume(0.5, GOLD)
	end, function(_, t)
		local on = at(t) + V(0, 0.02, 0.9) -- his chest, once he lies there
		local down = E(t, T.Won, T.End - 0.5)
		local a = 1.9 * t + 2.2
		local r = 2.1 - 0.5 * R(t, 0, T.Lie)
		local p = V(here.X - 1.5, 0.16, here.Z - 1.2):Lerp(at(t) + V(math.cos(a) * r, 0.7 + 1.1 * math.sin(0.9 * t), math.sin(a) * r), E(t, T.Off - 0.2, T.Off + (if f.Short then 0.7 else 1.6)))
		p = p:Lerp(at(t) + V(2.2, 3 - 1.4 * down, 0.2 + 0.5 * math.sin(5 * down)), E(t, T.Lie, T.Won)):Lerp(on, down) -- (from over his feet: not past his face)
		local air = 1 - down
		return CFrame.new(p) * CFrame.Angles(0.5 * math.sin(2.6 * t) * air, 1.2 + 1.4 * t * air, 0.6 * math.cos(2.2 * t) * air)
	end, 0)
	-- all round the horizon isles come up with him
	local sky = weather(f.S, 14, function(i)
		return if i <= 7 then "TieredIsle" elseif i % 2 == 0 then "Puff1" else "Bank", if i <= 7 then V(34, 27, 20) * (0.8 + 0.7 * rnd(i, 1)) elseif i % 2 == 0 then V(82, 36, 39) else V(140, 36, 43)
	end, function(i, t)
		local c = if f.Calm then 0 else t
		local up = if f.Calm then 1 else E(t, T.Off, T.End - (if f.Short then 0.9 else 2))
		if i <= 7 then
			return across(dome(i * 51.4 + 0.8 * c, -7 + (13 + 6 * rnd(i, 3)) * up + 0.6 * math.sin(0.9 * c + i), 150 + 40 * rnd(i, 2))) * CFrame.Angles(0.08 * math.sin(0.7 * c + i), i, 0.1 * math.sin(0.8 * c + 2 * i)), WHITE
		end
		return across(dome(i * 51.4 - 26 + 0.8 * c, 5 + 7 * rnd(i, 4) + 4 * up, 270)), C(236, 238, 250):Lerp(C(206, 166, 255), up)
	end)

	local dusk = { ClockTime = 16.9, Brightness = 2.3, ExposureCompensation = 0, OutdoorAmbient = C(196, 172, 226), Ambient = C(120, 100, 150), AtmosphereDecay = C(236, 176, 255) }
	local cues = {
		{ At = 0, Do = function() light(dusk, if f.Calm or f.Short then 0.3 else 1.6) end },
		{ At = T.Off, Sfx = "GlideShimmer", Opts = { Volume = 0.9 }, Do = function()
			FlightFilm.Emit("WfLift", f.S * CFrame.new(here + V(0, 0.4, 0)), f.Color)
		end },
		{ At = T.Name, Keep = true, Sfx = "SparkleRise", Opts = { Volume = 0.7 }, Do = function() f.Say("Name") end },
		{ At = T.Clear, Do = function() f.Say() end },
		{ At = T.Won, Keep = true, Sfx = "HarpGliss", Opts = { Volume = 0.6 }, Do = function()
			f.Say("Won")
			FlightFilm.Emit("WfSettle", f.S * CFrame.new(at(T.Won)), f.Color)
		end },
		{ At = T.End - 0.4, Keep = true, Do = function() light({}, 0.6) end },
	}
	local function cue(c)
		table.insert(cues, c)
	end
	if f.Short then
		cue({ At = 0, Sfx = "WhooshLow", Opts = { Volume = 0.6, Pitch = 1.2 } })
		cue({ At = 0.95, Sfx = "WingUnfurl", Opts = { Volume = 0.5, Pitch = 1.2 } })
	else
		cue({ At = 0, Sfx = "BedSky", Opts = { Volume = 0.9 } })
		cue({ At = 0, Sfx = "CueWonder", Opts = { Volume = 0.8 } })
		cue({ At = 0.4, Sfx = "StoneRise", Opts = { For = 1.2, Volume = 0.3, Pitch = 1.3 } })
		for i = 0, 3 do -- he paddles
			cue({ At = 1 + 0.32 * i, Sfx = "ClothRush", Opts = { Volume = 0.35, Pitch = 1.1 + 0.05 * i } })
		end
		cue({ At = 2.84, Sfx = "ChoirSwell", Opts = { Volume = 0.7 } })
		cue({ At = T.Off + 0.9, Sfx = "WingUnfurl", Opts = { Volume = 0.6, Pitch = 1.1 } })
		cue({ At = 3.9, Sfx = "GlideWind", Opts = { Volume = 0.6 } })
		cue({ At = T.Lie, Sfx = "WhooshLow", Opts = { Volume = 0.5, Pitch = 1.3 } })
		cue({ At = 2.4, Do = function()
			FlightFilm.Emit("WfLift", f.S * CFrame.new(here + V(0, 2.4, 0)), f.Color)
		end })
		for i = 0, 4 do -- his foot beats time
			cue({ At = 6.6 + 0.26 * i, Sfx = "HarpNote", Opts = { Volume = 0.22, Pitch = 1 + 0.08 * (i % 3) } })
		end
	end
	out.Cues = cues

	out.Step = function(t, clock)
		-- the gate lets go of its own stones a little, far behind him
		local up = E(t, T.Off, T.End)
		m.Loose, m.Free, m.Up = 0.55 * up, 0.55 * up, 1.6 * up
		m.Beat, m.Heat, m.Lamp = 0.12 * math.sin(clock * 1.6), 0.3, 0.5
		m.Whirl, m.Turn = 1 - up, clock * 1.5
		m.Draw(clock)
		loose(t)
		lead(t)
		sky(t)
		local air = R(t, T.Off, T.Off + 1)
		return CFrame.new(at(t)) * CFrame.Angles(0, -1.2 * E(t, T.Lie - (if f.Short then 0.25 else 1.7), T.Lie + 0.8), 0) * CFrame.Angles(0.04 * math.sin(1.3 * clock) * air, 0, 0.05 * math.sin(1.1 * clock) * air), t < T.Off
	end
	return out
end

FILM.Grow = function(f)
	local m, n, stand = f.m, f.n, f.Stand
	local T = { Wake = 1, Hole = 1.5, Crack = 2.12, Break = 2.66, Lift = 3.6, Name = 4.36, Seat = 4.46, Fan = 4.62, Spark = 5.2, Last = 5.72, Won = 6.2, End = 7.96 }
	local lamp = n.Light.Color
	local low = -150 -- where the new one sleeps: under all that the hub has there
	local big, deep = n.Top / 9.2, n.Top + 5 -- the lens stands farther off for the tall one; so far down, its folded wings are under the lawn too
	local top = n.Crown + stand -- he, on its highest stone
	local out = { Length = T.End, Words = { Name = { 0.5, 0.79 }, Won = { 0.5, 0.79 } } }
	out.Word = function(l, size, x) -- it breaks up out of the ground, in three jolts
		local y = l:GetAttribute("Y") or l.Position.Y.Scale
		l:SetAttribute("Y", y)
		local up = 0.42 * O(x, 0, 0.12) + 0.3 * O(x, 0.2, 0.32) + 0.28 * O(x, 0.4, 0.52)
		l.Position = UDim2.fromScale(0.5 + 0.006 * math.sin(70 * x) * (1 - E(x, 0.4, 0.62)), y + 0.4 * (1 - up) - 0.02 * bump(x, 0.42, 0.08, 0.14))
		l.Rotation = 6 * (0.42 - 0.42 * O(x, 0, 0.12)) - 5 * bump(x, 0.02, 0.08, 0.2) + 4 * bump(x, 0.22, 0.08, 0.2)
		size.Scale = 1
	end
	local function him()
		return f.At.Position
	end
	out.Shots = {
		{ At = 0, Cam = { V(8, low + 3, -13.8), V(5.4, low + 3.6, -13.8), V(4, low + 4.6, -13) }, Look = { V(2.6, low + 13.5, 0), V(1, low + 7.4, 0), V(0.4, low + 6.6, 0) }, Mm = { 20, 24 }, Hand = 0.25 },
		{ At = T.Hole, Cam = { V(0.5, 0.35, -2), V(0.2, 0.5, -1.7) }, Look = { V(0, 5.6, 0.7), V(0, 5.8, 0.4) }, Mm = { 21, 25 }, Hand = 0.3, Roll = { -5, 4 } },
		{ At = T.Break - 0.06, Cam = { V(9 * f.Side, 1, -11.4) * big, V(7.8 * f.Side, 3, -11.8) * big }, Look = { V(0, 3, 0), V(0, 0.55 * top, 0) }, Mm = { 23, 21 }, Hand = 0.5, Roll = { 3, -2 } },
		{ At = T.Lift, Cam = function()
			local t = f.Film.T
			local u = E(t, T.Lift, T.Last - 0.3)
			return f.S * (him() * V(1, 0.6, 1) + V(5.6 - 3.4 * u, 0.4 * top * R(t, T.Lift, T.Seat) - 0.8 + 4.6 * u, -7.4 - 3 * u * f.Wide))
		end, Look = function()
			return f.S * (him() * V(1, 0.7, 1) + V(0, 0.3 * top * R(f.Film.T, T.Lift, T.Seat) + 0.9 - 2.5 * E(f.Film.T, T.Seat, T.Fan + 0.4), 0))
		end, Mm = { 23, 21 }, Hand = 0.35 },
		{ At = T.Last, Cam = { V(8.4 * f.Side, 5, -22) * big, V(4.6 * f.Side, 2.2, -27) * big }, Look = { V(0, 0.8 * n.Top, 0), V(0, 0.86 * n.Top, 0) }, Mm = { 24, 23 }, Ease = "Out", Hand = 0.15 },
	}
	out.Slow = { { At = T.Break + 0.1, Speed = 0.18, For = 0.95, In = 0.06, Out = 0.16 } }
	out.Still = {
		{ At = 0, Cam = V(6, low + 4, -14), Look = V(0.6, low + 6.2, 0), Mm = 23 }, { At = T.Hole, Cam = V(0.3, 0.4, -1.9), Look = V(0, 5.7, 0.5), Mm = 23 },
		{ At = T.Break - 0.06, Cam = V(10 * f.Side, 2.4, -14) * big, Look = V(0, 0.4 * top, 0), Mm = 21 },
		{ At = T.Lift, Cam = V(3.4, top + 2.6, -10), Look = V(0, top - 1, 0), Mm = 22 }, { At = T.Last, Cam = V(6 * f.Side, 2.8, -28) * big, Look = V(0, 0.84 * n.Top, 0), Mm = 23 },
	}
	out.Pose = { { 0, "gwPeer" }, { 1.72, "gwTilt", 0.2 }, { T.Crack, "gwOh", 0.14 }, { T.Break - 0.06, "gwWob", 0.02 }, { T.Break + 0.2, "gwWob2", 0.22 }, { T.Break + 0.5, "gwWob", 0.24 }, { T.Lift - 0.1, "gwWob2", 0.2 }, { 3.76, "gwWob", 0.18 }, { 4.02, "gwWob2", 0.18 }, { 4.26, "gwWob", 0.16 },
		{ T.Seat - 0.02, "gwHop", 0.1 }, { T.Seat + 0.24, "gwFours", 0.12 }, { T.Fan + 0.26, "gwLeft", 0.18 }, { T.Fan + 0.56, "gwRight", 0.2 }, { T.Spark, "gwYes", 0.16 }, { T.Last + 0.1, "victoryDance" } }
	out.Wings = { { 0, "ride" }, { T.Break + 0.1, "flare" }, { T.Lift + 0.3, "ride" }, { T.Seat, "flare" }, { T.Seat + 0.5, "idle" }, { T.Last + 0.1, "hover" } }

	-- under the lawn: a hollow in the earth round the sleeping gate. Clods all about, behind them walls that let nothing in but the light over the
	-- cracks between them; roots hang down
	local DIRT = { C(118, 82, 56), C(96, 66, 48), C(134, 96, 64) }
	local function clod(i, scale, at)
		local b = FlightFilm.Cloud(if i % 2 == 0 then "Clod1" else "Clod2", scale, f.S * CFrame.new(at) * CFrame.Angles(6.3 * rnd(i, 2), 6.3 * rnd(i, 3), 0), DIRT[i % 3 + 1])
		if b then
			b.Parent = set
		end
		return b
	end
	local mid = V(0, low + 9.4, -2)
	for i = 1, 38 do
		local y = 1 - 2 * (i - 0.5) / 38
		local r = math.sqrt(1 - y * y)
		clod(i, (if y > 0.5 then 2 else 2.9) + 0.7 * rnd(i, 1), mid + V(math.cos(i * 2.4) * r * 27, if y < -0.2 then -16.4 else y * 17, math.sin(i * 2.4) * r * 25)) -- (its floor is flat)
	end
	local sky = nil
	for i, w in { { V(0, 24, 0), V(76, 1, 72) }, { V(0, -24, 0), V(76, 1, 72) }, { V(37, 0, 0), V(1, 48, 72) }, { V(-37, 0, 0), V(1, 48, 72) }, { V(0, 0, 35), V(76, 48, 1) }, { V(0, 0, -35), V(76, 48, 1) } } do
		local p = part("Earth", w[2], C(40, 28, 24), nil, if i == 1 then Enum.Material.Neon else Enum.Material.SmoothPlastic)
		p.CFrame, p.Parent = f.S * CFrame.new(mid + w[1]), set
		sky = sky or p
	end
	local function root(i, from, dir, thick, joints)
		for k = 1, joints do
			dir = (dir + V(rnd(i, k) - 0.5, 0.5 * (rnd(i, k + 9) - 0.5), rnd(i, k + 20) - 0.5) * 1.1).Unit
			local long = 2.6 * thick ^ 0.4
			local p = part("Root", V(thick, thick, long + 0.4 * thick), if (i + k) % 2 == 0 then C(168, 124, 84) else C(146, 104, 70), nil, Enum.Material.SmoothPlastic)
			p.CFrame, p.Parent = f.S * CFrame.lookAlong(from + dir * long / 2, dir) * CFrame.Angles(0, 0, 0.5 * k), set
			from += dir * long
			thick *= 0.78
		end
	end
	for i, r in { V(1, 18, -9.6), V(-8, 17, -7), V(-13, 15, 2), V(12, 16, 3), V(5, 18, 5), V(-4, 18, -12), V(-9, 16, 9) } do
		root(i, r + V(0, low, 0), V(0, -1, 0), 0.95 + 0.3 * rnd(i, 40), if i == 1 then 4 else 5)
	end
	-- the hole he looks into, from its floor: clods about, the lawn's edge on them
	local hole = {}
	for i = 1, 11 do
		local a = i / 11 * 2 * math.pi
		table.insert(hole, clod(40 + i, 0.62 + 0.16 * rnd(i, 5), V(math.cos(a) * 3.1, 1.15 + 0.5 * rnd(i, 6), -1.2 + math.sin(a) * 3.1)))
		local g = i % 2 == 0 and FlightFilm.Cloud("Tuft1", 0.32 + 0.14 * rnd(i, 7), f.S * CFrame.new(math.cos(a) * 2.4, 2.75, -1.2 + math.sin(a) * 2.4) * CFrame.Angles(0, i * 2, 0), C(112, 186, 78))
		if g then
			g.Parent = set
			table.insert(hole, g)
		end
	end
	-- somebody lives down here: it comes to look, sees the light, sees us, and is gone
	local worm = {}
	for i = 1, 9 do
		local p = if i <= 7 then FlightFilm.Cloud("Bit", 0.9 - 0.05 * i, f.S * CFrame.new(0, -90, 0), if i == 3 then C(255, 176, 170) else C(236, 138, 140)) else nil
		p = p or part("Eye", V(0.13, 0.2, 0.08), C(30, 24, 30), nil, Enum.Material.SmoothPlastic)
		p.Parent = set
		worm[i] = p
	end
	clod(60, 0.8, V(6.4, low + 1.6, -7))

	-- the cracks: crooked lines of light that run out over the lawn from under his feet
	local lines = {}
	for i = 1, 8 do
		local a = i / 8 * 2 * math.pi + 0.3 * rnd(i, 1)
		local p, r = V(math.cos(a) * 1.4, 0, math.sin(a) * 1.2), 0
		for s = 1, 4 do
			local a2 = a + (rnd(i * 7 + s, 2) - 0.5) * 1.1
			local len = 1.5 + 1.5 * rnd(i * 7 + s, 3)
			local q = p + V(math.cos(a2), 0, math.sin(a2)) * len
			local g, e = part("Crack", V(0.2, 0.1, 0.1), C(255, 226, 150)), part("CrackEdge", V(0.2, 0.1, 0.1), C(84, 58, 40), nil, Enum.Material.SmoothPlastic)
			g.Transparency, e.Transparency, g.Parent, e.Parent = 1, 1, set, set
			table.insert(lines, { P = p, Q = q, At = r, For = len, Wide = 0.62 - 0.11 * s, Part = g, Edge = e })
			p, r = q, r + len
		end
	end
	local shafts = {}
	for i = 1, if FXKit.T.godray then 9 else 0 do -- light through the roof of the hollow, and later out of the cracks
		local h = still(part("Shaft", V(0.2, 0.2, 0.2), WHITE))
		local cave = i <= 4
		local q = if cave then V(-10 + 6 * i, low + 22, 6 - 5 * (i % 3)) else lines[(i * 5) % #lines + 1].Q
		h.Transparency, h.CFrame, h.Parent = 1, f.S * CFrame.new(q), set
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		b.Position = if cave then V(-5, -21, -3) else V(q.X * 0.35, 9 + 5 * rnd(i, 4), q.Z * 0.35)
		a.Parent, b.Parent = h, h
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = a, b
		beam.Texture, beam.TextureMode = FXKit.T.godray, Enum.TextureMode.Stretch
		beam.Width0, beam.Width1, beam.FaceCamera, beam.Segments = if cave then 1.6 else 1, if cave then 6 else 4.5, true, 1
		beam.LightEmission, beam.LightInfluence = 1, 0
		beam.Color = ColorSequence.new(C(255, 236, 170), C(255, 206, 90))
		beam.Transparency = NumberSequence.new(1)
		beam.Parent = h
		shafts[i] = beam
	end
	local below = Instance.new("PointLight")
	below.Color, below.Range, below.Shadows, below.Brightness = C(255, 204, 110), 18, false, 0
	local pit = part("Pit", V(0.2, 0.2, 0.2), WHITE)
	pit.Transparency, pit.CFrame, pit.Parent = 1, f.S * CFrame.new(0, 0.9, -2.2), set
	below.Parent = pit

	local crumbs = flock(f.S, if f.Calm then 0 else 16, function(i) -- they trickle from the roof
		return FlightFilm.Cloud("Bit", 0.3 + 0.7 * rnd(i, 1) ^ 2, f.S * CFrame.new(0, low, 0), DIRT[i % 3 + 1]) or part("Crumb", V(0.6, 0.6, 0.6), DIRT[1], nil, Enum.Material.SmoothPlastic)
	end, function(i, t)
		local x = (t * 0.9 + rnd(i, 2)) % 1
		return CFrame.new(12 * (rnd(i, 3) - 0.5) + 2, low + 21 - 24 * x * x, 14 * (rnd(i, 4) - 0.7)) * CFrame.Angles(4 * x, i * 2.4, 3 * x)
	end, 1.5)
	local rubble = flock(f.S, if f.Calm then 12 else 34, function(i)
		return sod(0.7 + 1.5 * rnd(i, 1), i % 2 == 0)
	end, function(i, t)
		local a = i * 2.4
		local s = if i % 2 == 0 then 1 else -1
		local from = if i % 3 == 0 then V(math.cos(a) * 1.6, -0.6, math.sin(a) * 1.6) else V(s * n.Wide / 2 + math.cos(a) * 1.3, -0.8, math.sin(a) * 1.3)
		return thrown(t, T.Break + 0.05 * rnd(i, 4), from, V(math.cos(a) * (6 + 13 * rnd(i, 5)), 26 + 22 * rnd(i, 6), math.sin(a) * (6 + 12 * rnd(i, 7)) - 5), V(5 * rnd(i, 8), 3, 4 * rnd(i, 2)), 0.7, 2.6)
	end, 5, 3.4)

	local cues = {
		{ At = 0, Do = function() light({ ClockTime = 12, Brightness = 0, ExposureCompensation = 0.1, OutdoorAmbient = C(100, 84, 92), Ambient = C(100, 84, 92) }, 0) end },
		{ At = 0, Sfx = "BedVoid", Opts = { For = 1.8, Volume = 0.6 } }, { At = 0, Sfx = "CueEpic", Opts = { Land = T.Break, Volume = 0.85 } }, { At = 0.15, Sfx = "RockDebris", Opts = { Volume = 0.3, Pitch = 1.3 } },
		{ At = T.Wake, Sfx = "HitMagic", Opts = { Volume = 0.5, Pitch = 0.8 }, Shake = { 0.5, 0.5 } }, { At = T.Wake + 0.06, Sfx = "WormSqueak" },
		{ At = T.Wake + 0.1, Sfx = "StoneRise", Opts = { For = 1, Volume = 0.7 } },
		{ At = T.Hole, Keep = true, Do = function()
			f.Let()
			light({ ClockTime = 17.2, Brightness = 1.8, ExposureCompensation = -0.18, OutdoorAmbient = C(150, 128, 150), Ambient = C(90, 76, 96) }, 0)
		end },
		{ At = T.Hole + 0.05, Sfx = "SparkleRise", Opts = { Volume = 0.5 } },
		{ At = T.Crack, Sfx = "RockDebris", Opts = { Volume = 0.7 }, Shake = { 0.9, 0.6 } },
		{ At = T.Break - 0.6, Sfx = "RiserShort", Opts = { Land = 0.6, Volume = 0.9 } },
		{ At = T.Break - 0.3, Sfx = "Hush", Opts = { For = 0.28, To = 0.05 } },
		{ At = T.Break, Sfx = "HitBoom" }, { At = T.Break, Sfx = "HitCrater", Opts = { Volume = 0.8 } }, { At = T.Break + 0.02, Sfx = "RockDebris" },
		{ At = T.Break, Shake = { 2, 0.9 }, Do = function()
			light({ ClockTime = 16.2, Brightness = 2.4, ExposureCompensation = -0.05, OutdoorAmbient = C(196, 170, 150), AtmosphereDecay = C(255, 186, 110) }, 0.06)
			for _, s in { -1, 1 } do
				FlightFilm.Emit("WfBreak", f.S * CFrame.new(s * n.Wide / 2, 0.6, 0), C(255, 210, 110))
			end
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, 0) * CFrame.Angles(0, math.pi, 0))
		end },
		{ At = T.Break + 0.35, Do = function()
			for _, s in { -1, 1 } do
				puff("WfDust", f.S * CFrame.new(s * n.Wide / 2, 0.6, -1))
			end
		end },
		{ At = T.Lift, Sfx = "StoneRise", Opts = { For = T.Seat - T.Lift, Volume = 0.8, Pitch = 1.1 } }, { At = T.Lift, Sfx = "WhooshLow", Opts = { Volume = 0.7 } },
		{ At = T.Seat, Shake = { 1.4, 0.45 }, Sfx = "HitCrater", Opts = { Volume = 0.6, Pitch = 1.1 }, Do = function()
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, 0))
		end },
		{ At = T.Seat, Sfx = "HitSub" }, { At = T.Seat + 0.26, Sfx = "BodyThud", Opts = { Volume = 0.6 } },
		{ At = T.Name, Keep = true, Do = function() f.Say("Name") end },
		{ At = T.Fan, Sfx = "WingUnfurl", Opts = { Volume = 1, Pitch = 0.8 } },
		{ At = T.Fan + 0.1, Do = function()
			for _, s in { -1, 1 } do
				FlightFilm.Emit("WfFeathers", f.S * CFrame.new(s * (n.Wide / 2 + 1), n.Top + 1.4, 0))
			end
		end },
		{ At = T.Spark, Sfx = "HitMagic", Opts = { Volume = 0.7 }, Do = function()
			FlightFilm.Emit("WfSpark", f.S * CFrame.new(0, n.Bar, 0), WHITE, 2)
		end },
		{ At = T.Last, Sfx = "WhooshBig", Opts = { Volume = 0.7 }, Do = function() f.Say() end },
		{ At = T.Won, Keep = true, Shake = { 0.7, 0.2 }, Do = function()
			f.Say("Won")
			FlightFilm.Emit("WfSettle", f.S * CFrame.new(0, n.Top, 0), f.Color)
		end },
		{ At = T.Won + 0.5, Sfx = "HarpGliss", Opts = { Volume = 0.6 } },
		{ At = T.End - 0.6, Keep = true, Do = function() light({}, 0.6) end },
	}
	for i = 0, 2 do
		table.insert(cues, { At = 0.2 + 0.4 * i, Sfx = "Heartbeat", Opts = { Volume = 0.8, Pitch = 0.8 } })
		table.insert(cues, { At = T.Won + 0.16 * i, Sfx = "HitSub", Opts = { Volume = 0.5 + 0.1 * i, Pitch = 1.2 - 0.1 * i }, Shake = { 0.4 + 0.2 * i, 0.15 } }) -- the jolts of the number
	end
	out.Cues = cues

	out.Step = function(t, clock)
		if not m.Hidden then -- the old one is gone before the film begins
			m.Show(false)
			m.Draw(clock)
		end
		-- the new one: asleep, its heart glows; it wakes and shoots up; out of the lawn with a jerk, on up like a lift, over its height and down on its seat
		local beats = 0
		for i = 0, 2 do
			beats += dying(t, 0.2 + 0.4 * i, 6) + 0.7 * dying(t, 0.33 + 0.4 * i, 7)
		end
		local rise = 0.5 * O(t, T.Break, T.Break + 0.34) + 0.05 * R(t, T.Break + 0.2, T.Lift) + 0.45 * E(t, T.Lift - 0.06, T.Seat) + 0.05 * bump(t, T.Seat - 0.12, 0.1, 0.16)
		local awake = E(t, T.Wake, T.Wake + 0.2)
		n.Up = if t < T.Hole then low + 16 * I(t, T.Wake + 0.14, T.Hole + 0.06) else deep * (rise - 1)
		n.Jolt = if t < T.Hole then 0.25 * awake else 0.22 * R(t, T.Break, T.Break + 0.05) * (1 - E(t, T.Seat - 0.3, T.Seat)) + 0.4 * dying(t, T.Seat, 8)
		n.Fan = 0.02 + O(t, T.Fan, T.Fan + 0.34) * 0.98 + 0.16 * bump(t, T.Fan + 0.2, 0.12, 0.3)
		n.Open = if t < T.Spark - 0.3 then 0 else 0.04 + 0.98 * E(t, T.Spark - 0.3, T.Spark)
		n.Heat = 0.1 + 0.6 * math.min(beats, 1) * (1 - awake) + 0.9 * awake * (1 - E(t, T.Hole, T.Break)) + 0.9 * dying(t, T.Spark, 3)
		n.Beat = -1.25 * (1 - O(t, T.Fan, T.Fan + 0.34)) + 0.35 * bump(t, T.Fan + 0.22, 0.12, 0.4)
		n.Lamp = if t < T.Hole then 0.7 + 1.6 * math.min(beats, 1) + 2.4 * awake else 1.3 * dying(t, T.Spark, 2.6) + 0.35 * E(t, T.Spark, T.Spark + 0.1)
		n.Light.Range, n.Light.Color = if t < T.Hole then 44 else 22, if t < T.Hole then C(255, 220, 160) else lamp -- (its own colour makes the earth red)
		n.Whirl, n.Turn = 0.7 * E(t, T.Spark, T.End), clock * 2
		n.Draw(clock)
		local dug = t < T.Break - 0.06 -- the hole goes with the lens
		if hole[1] and (hole[1].Transparency == 0) ~= dug then
			for _, p in hole do
				p.Transparency = if dug then 0 else 1
			end
		end
		-- the worm: out of its clod, up; round to the light; round to us; and back
		local outside = O(t, 0.24, 0.6) * (1 - I(t, T.Wake + 0.16, T.Wake + 0.36))
		local turn = E(t, 0.56, 0.72) - E(t, T.Wake + 0.02, T.Wake + 0.1)
		if t < T.Hole then
			local from = V(5.8, low + 2.9, -7.6)
			for i = 1, 7 do
				local x = i / 7 * outside
				local at = from + V(-1.7 * x + 0.12 * math.sin(6 * t + 4 * x), 2.6 * x - 1.1 * x * x * x, 0.25 * math.sin(5 * t + 5 * x)) - V(-0.5, 0.6, 0) * (1 - outside)
				worm[i].CFrame = f.S * CFrame.new(at) * CFrame.Angles(0, -0.2 + 1.9 * turn, 0.5 * x)
			end
			for i = 8, 9 do
				worm[i].CFrame = worm[7].CFrame * CFrame.new(if i == 8 then -0.13 else 0.13, 0.07, -0.29)
			end
		end
		-- the cracks run, glow, and close when it stands
		local day = E(t, 0.16, 0.6) -- the first time the clods take a few frames to be drawn: the day falls in after them
		sky.Color = C(12, 14, 20):Lerp(C(80, 118, 155), day)
		local far, shut = 11 * E(t, T.Crack, T.Break), 1 - E(t, T.Seat - 0.2, T.Seat + 0.5)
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
		for i, b in shafts do
			local ray = if i <= 4 then (if t < T.Hole then day * (0.5 + 0.5 * awake) else 0) else E(t, T.Crack, T.Break) * shut
			b.Transparency = NumberSequence.new(1 - 0.75 * ray * (0.7 + 0.3 * math.sin(clock * 5 + i)), 1)
		end
		below.Brightness = if t < T.Hole then 0 elseif dug then 1.6 + 0.5 * math.sin(clock * 9) + 2 * E(t, T.Crack, T.Break) else 0.8 * (1 - E(t, T.Break + 0.3, T.Lift)) -- (more of it bleaches the dust of the break)
		if t < T.Hole then
			crumbs(t)
		end
		rubble(t)
		-- him: over the hole; then on its crown, all the way up
		if t < T.Break - 0.06 then
			return CFrame.new(0, stand + 2.2 + 0.05 * math.sin(clock * 40) * E(t, T.Crack, T.Crack + 0.1), 1.5), true
		end
		local hop = 1.3 * bump(t, T.Seat - 0.01, 0.13, 0.14)
		return CFrame.new(0, stand + math.max(n.Crown + n.Up, 0) + hop, 0) * CFrame.Angles(0, 0.5 * math.sin(3.1 * t) * R(t, T.Break, T.Lift) * (1 - E(t, T.Seat, T.Fan)), 0), true
	end
	return out
end

-- the pen's last look. The old gate sleeps, its wings hanging down, and he sits on it; it wakes under him, throws off its old stones and bucks
FILM.Grow3 = function(f)
	local m, n, stand = f.m, f.n, f.Stand
	local T = { Near = 1.3, Ear = 1.94, Stir = 2.42, Wake = 2.72, Shake = 3.08, Burst = 3.5, Under = 3.98, Ride = 4.26, Name = 4.4, One = 4.94, Last = 5.84, Land = 6.14, Over = 6.3, Won = 6.46, Drop = 6.64, Pat = 6.98, End = 7.96 }
	local much = if f.Calm then 0.35 else 1 -- how wild it is
	local evening = { ClockTime = 17.8, Brightness = 2.1, ExposureCompensation = 0, OutdoorAmbient = C(178, 150, 168), Ambient = C(110, 92, 118), AtmosphereDecay = C(255, 172, 104) }
	local out = { Length = T.End, Words = { Name = { 0.5, 0.8 }, Won = { 0.5, 0.7 } } }
	out.Word = function(l, size, x)
		if l.Name == "Stat" then -- it bounces with the gate
			size.Scale = back(x / 0.3)
			l.Position = UDim2.fromScale(0.5, 0.8 - 0.05 * math.abs(math.sin(7 * x)) * math.exp(-1.2 * x))
			return
		end
		local u = R(x, 0, 0.22) -- he lets it fall: small at his face, tumbling, and it hits the lens
		size.Scale = 0.08 + 0.92 * u * u + 0.12 * bump(x, 0.2, 0.05, 0.16)
		l.Position = UDim2.fromScale(0.5, 0.34 + 0.36 * u * u)
		l.Rotation = 200 * (1 - u) - 7 * math.exp(-6 * math.max(x - 0.22, 0)) * math.sin(22 * math.max(x - 0.22, 0))
	end

	-- its leaps: off the lawn, down again, how many studs high
	local LEAPS = { { 4.28, 4.66, 2.6 }, { 4.74, 5.2, 3.8 }, { 5.28, T.Land, 13 } }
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
		local y = (m.Crown + 0.5 - n.Crown) * (1 - O(t, T.Burst, T.Burst + 0.5)) + 0.9 * bump(t, T.Burst + 0.16, 0.2, 0.24)
		for _, l in LEAPS do
			y -= (0.7 * bump(t, l[1] - 0.12, 0.08, 0.05) + 0.9 * bump(t, l[2], 0.05, 0.16)) * much
		end
		return y + high(t)
	end
	local function lean(t) -- it rears as it goes up and comes down on its nose, and turns from side to side
		if t < T.Burst then
			local x = t - T.Shake
			local w = if x < 0 then 0 else math.min(x / 0.08, 1) * (1 - E(t, T.Burst - 0.06, T.Burst)) * much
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
		local g = if t < T.Burst then m else n
		return CFrame.new(0, g.Up, 0) * g.Lean * CFrame.new(0, g.Crown, 0)
	end

	local gold, plain = { Tint = C(255, 224, 184), Contrast = 0.06, In = 0.05 }, { Tint = WHITE, In = 0.05 }
	local edge = if f.S.Position.X < 0 then -1 else 1 -- past the first flight gate, over the free side of the hub's edge
	out.Shots = {
		{ At = 0, Cam = { V(48 * edge, 42, -172), V(43 * edge, 37, -160) }, Look = { V(0, 9.4, 0), V(0, 8.6, 0) }, Mm = { 112, 134 }, Hand = 0.12, Ease = "Out", Grade = gold },
		{ At = T.Near, Cam = { V(-5, m.Crown + 2.6, -9.6), V(-4, m.Crown + 2.2, -9.2) }, Look = { V(-0.6, m.Crown + 1.5, 0), V(-0.4, m.Crown + 1.9, 0) }, Mm = 25, Hand = 0.2 },
		{ At = T.Wake, Cam = function()
			local t = f.Film.T
			return f.S * V(7 * f.Side, 1.4, -20.5):Lerp(V(5 * f.Side, 0.9, -17.5), E(t, T.Wake, T.Ride))
		end, Look = function()
			local t = f.Film.T
			return f.S * V(0, 0.78 * m.Crown + (0.8 * n.Crown - 0.78 * m.Crown) * E(t, T.Burst - 0.1, T.Ride), 0)
		end, Mm = { 22, 20 }, Hand = 0.4, Roll = { -3, 2 }, Grade = plain },
		{ At = T.Ride, Cam = function()
			local y = high(f.Film.T)
			return f.S * V(6.6, n.Crown - 3.4 + 0.5 * y, -12.6)
		end, Look = function()
			local p = on(f.Film.T).Position
			return f.S * V(0.6 * p.X, n.Crown + 1.4 + 0.85 * (p.Y - n.Crown), 0.5 * p.Z)
		end, Mm = 23, Hand = 0.5, Ease = "Linear" },
		{ At = T.Last, Cam = { V(1.4, 0.5, -9), V(0.8, 0.5, -8.2) }, Look = { V(0, n.Crown - 1.6, 0), V(0, n.Crown - 2.6, 0) }, Mm = 16, Hand = 0.15, Roll = { 6, 0 }, Ease = "Out" },
	}
	out.Slow = { { At = T.Burst + 0.1, Speed = 0.18, For = 0.95, In = 0.06, Out = 0.16 } }
	out.Still = {
		{ At = 0, Cam = V(45 * edge, 39, -165), Look = V(0, 8.8, 0), Mm = 126, Grade = gold }, { At = T.Near, Cam = V(-4.2, m.Crown + 2.3, -9), Look = V(-0.6, m.Crown + 1.5, 0), Mm = 25 },
		{ At = T.Wake, Cam = V(6 * f.Side, 1.2, -19), Look = V(0, 0.76 * n.Crown, 0), Mm = 21, Grade = plain }, { At = T.Ride, Cam = V(7, n.Crown - 3, -14.6), Look = V(0, n.Crown + 2.4, 0), Mm = 21 },
		{ At = T.Last, Cam = V(0.8, 0.5, -8.4), Look = V(0, n.Crown - 2.6, 0), Mm = 16 },
	}
	out.Pose = { { 0, "grSit" }, { 0.5, "grStretch", 0.3 }, { T.Near - 0.02, "grYawn", 0.02 }, { 1.6, "grStretch", 0.24 }, { T.Ear + 0.1, "grEar", 0.12 }, { 2.24, "grHm", 0.12 }, { T.Stir, "grGrip", 0.08 },
		{ T.Shake, "grShake", 0.08 }, { T.Shake + 0.12, "grShake2", 0.09 }, { T.Shake + 0.24, "grShake", 0.09 }, { T.Shake + 0.34, "grShake2", 0.08 }, { T.Burst, "grFly", 0.08 }, { 3.94, "grBuck", 0.14 },
		{ T.One, "grRide", 0.14 }, { 5.18, "grRide2", 0.08 }, { 5.36, "grRide", 0.12 }, { T.Last, "grBuck", 0.02 }, { T.Over - 0.02, "grOver", 0.02 }, { T.Drop, "grOver2", 0.12 }, { T.Pat, "grPat", 0.1 }, { T.Pat + 0.12, "grOver2", 0.08 }, { T.Pat + 0.22, "grPat", 0.08 }, { T.Pat + 0.34, "grOver2", 0.12 } }
	out.Wings = { { 0, "ride" } }

	-- far off, over the hub's edge: evening clouds near the lens, and the last sun lies on them, on the gate and on him
	local eye, look = V(45 * edge, 39, -166), V(0, 9, 0)
	local low = f.S:VectorToWorldSpace(V(-0.55 * edge, 0.42, -0.72).Unit) -- where the sun stands: before the gate, to one side, whichever way the pen lies
	local lat = Lighting.GeographicLatitude
	local golden = { ClockTime = math.deg(math.atan2(low.X, -low.Y)) / 15 % 24, Brightness = 2.8, ExposureCompensation = 0, OutdoorAmbient = C(150, 138, 168), Ambient = C(92, 82, 112),
		AtmosphereDensity = 0.12, Haze = 0, Glare = 0 } -- so far off the air would lie over it like milk
	for i, c in { { "Puff1", 0.26, V(-6.4, -3.1, -38) }, { "Puff1", 0.2, V(5.6, -3, -34) }, { "Puff1", 0.28, V(7.6, 4, -44) } } do
		local b = FlightFilm.Cloud(c[1], c[2], f.S * CFrame.lookAt(eye, look) * CFrame.new(c[3]) * CFrame.Angles(0, i * 1.3, 0), C(255, 226, 208))
		if b then
			b.Parent = set
		end
	end
	-- its old stones and feathers, thrown off
	local husk = {}
	for _, p in m.Parts do
		if string.find(p.Name, "Stone") or string.find(p.Name, "Cap") or string.find(p.Name, "Quill") or string.find(p.Name, "Plinth") then
			table.insert(husk, p)
		end
	end
	m.Up, m.Fan = 0.5, 1
	m.Draw(0)
	local from = {}
	for i, p in husk do
		from[i] = f.S:ToObjectSpace(p.CFrame)
	end
	local shell = flock(f.S, #husk, function(i)
		return husk[i]:Clone()
	end, function(i, t)
		local p = from[i]
		local go = (p.Position - V(0, 5, 0)) * V(1, 1, 0)
		local at = thrown(t, T.Burst, p.Position, go.Unit * (9 + 8 * rnd(i, 1)) + V(0, 15 + 8 * rnd(i, 2), 9 * (rnd(i, 3) - 0.62)), V(5 * (rnd(i, 4) - 0.5), 5 * (rnd(i, 5) - 0.5), 6 * (rnd(i, 6) - 0.5)), 0.9, 1.5)
		return at and at * p.Rotation
	end, 3, 2.6)
	local turf = flock(f.S, if f.Calm then 10 else 30, function(i)
		return sod(0.5 + 1.1 * rnd(i, 1), i % 2 == 0)
	end, function(i, t)
		local at, a, s = if i <= 12 then T.Burst else T.Land, i * 2.4, if i % 2 == 0 then 1 else -1
		return thrown(t, at + 0.03 * rnd(i, 4), V(s * n.Wide / 2 + math.cos(a) * 2, 0, math.sin(a) * 2 - 1), V(s * (4 + 11 * rnd(i, 5)), 16 + 13 * rnd(i, 6), math.sin(a) * (4 + 7 * rnd(i, 7)) - 1), V(5 * rnd(i, 8), 3, 4 * rnd(i, 2)), 0.5, 1.5)
	end, 2.6, 2)

	local cues = {
		{ At = 0, Sfx = "CueCalm", Opts = { For = T.Wake, Volume = 0.7 }, Do = function()
			Lighting.GeographicLatitude = 23.5 - math.deg(math.asin(-low.Z)) -- the engine's sun leans by this from its way over the X axis
			light(golden, 0)
		end },
		{ At = 0.2, Sfx = "MonsterBreath", Opts = { Volume = 0.22, Pitch = 1.1, For = 2 } }, -- it snores
		{ At = T.Near, Keep = true, Do = function() f.Let() end },
		{ At = T.Near - 0.1, Sfx = "BreathIn", Opts = { Volume = 0.8, Pitch = 0.75 } }, { At = T.Near + 0.36, Sfx = "SighOut" },
		{ At = T.Ear, Sfx = "FeatherFlutter", Opts = { Volume = 0.5, Pitch = 1.3 } },
		{ At = T.Stir, Do = function() -- it goes down as the gate begins to stir
			local dim = table.clone(evening)
			dim.ClockTime, dim.Brightness = golden.ClockTime, 1
			light(dim, T.Wake - T.Stir)
		end },
		{ At = T.Stir, Sfx = "StoneTurn", Opts = { Volume = 0.6 }, Shake = { 0.6, 0.35 } },
		{ At = T.Wake, Keep = true, Do = function() -- the sun is gone
			Lighting.GeographicLatitude = lat
			light(evening, 0)
		end },
		{ At = T.Wake + 0.04, Sfx = "MonsterGrowl", Opts = { Volume = 0.5, Pitch = 1.2 } },
		{ At = T.Wake + 0.16, Sfx = "WingUnfurl", Opts = { Volume = 0.6, Pitch = 0.9 } },
		{ At = T.Shake, Sfx = "ChainRattle", Opts = { Volume = 0.5 }, Shake = { 0.8, 0.5 } },
		{ At = T.Shake, Sfx = "RockDebris", Opts = { Volume = 0.6 } },
		{ At = T.Burst, Sfx = "HitBoom" }, { At = T.Burst, Sfx = "CueHero", Opts = { Volume = 0.85 } }, { At = T.Burst + 0.02, Sfx = "HitMagic", Opts = { Volume = 0.8 } },
		{ At = T.Burst, Shake = { 1.6, 0.8 }, Do = function()
			light({ ClockTime = 17.8, Brightness = 2.6, ExposureCompensation = 0.1, OutdoorAmbient = C(214, 178, 150), Ambient = C(120, 96, 110), AtmosphereDecay = C(255, 186, 110) }, 0.05)
			FlightFilm.Emit("WfBurst", f.S * CFrame.new(0, 7, 1), C(255, 210, 110))
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, 0) * CFrame.Angles(0, math.pi, 0))
		end },
		{ At = T.Burst + 0.3, Do = function() light(evening, 0.4) end },
		{ At = T.Burst + 0.2, Sfx = "WingUnfurl", Opts = { Volume = 1, Pitch = 0.7 } },
		{ At = T.Under, Sfx = "WingUnfurl", Opts = { Volume = 0.8, Pitch = 1.15 } },
		{ At = T.Name, Keep = true, Do = function() f.Say("Name") end },
		{ At = T.One, Sfx = "PetJoy", Opts = { Volume = 0.4, Pitch = 0.6 } },
		{ At = T.Last, Sfx = "WhooshLow", Opts = { Volume = 0.8 }, Do = function() f.Say() end },
		{ At = T.Land, Sfx = "HitBoom", Opts = { Volume = 0.9 }, Shake = { 1.8, 0.6 }, Do = function()
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, 2))
		end },
		{ At = T.Won, Keep = true, Sfx = "WhooshFast", Opts = { Volume = 0.6, Pitch = 1.2 }, Do = function() f.Say("Won") end },
		{ At = T.Won - 0.2, Sfx = "SlideWhistleDown", Opts = { Land = T.Drop - T.Won + 0.2 } }, { At = T.Drop, Sfx = "HitMetal", Opts = { Volume = 0.45, Pitch = 1.3 }, Shake = { 0.8, 0.25 } }, { At = T.Drop + 0.05, Sfx = "HarpGliss", Opts = { Volume = 0.6 } },
		{ At = T.Pat + 0.04, Sfx = "MoonStep", Opts = { Volume = 0.4 } }, { At = T.Pat + 0.26, Sfx = "MoonStep", Opts = { Volume = 0.4, Pitch = 1.1 } }, { At = T.Pat + 0.16, Sfx = "FeatherFlutter", Opts = { Volume = 0.7 } },
		{ At = T.End - 0.6, Keep = true, Do = function() light({}, 0.6) end },
	}
	for i, l in LEAPS do
		table.insert(cues, { At = l[1], Sfx = "WingFlapBig", Opts = { Volume = 0.6, Pitch = 0.8 } })
		if i < 3 then
			table.insert(cues, { At = l[2], Sfx = "HitCrater", Opts = { Volume = 0.5 + 0.1 * i, Pitch = 1.1 }, Shake = { 0.9 + 0.2 * i, 0.3 }, Do = function()
				for _, s in { -1, 1 } do
					puff("WfDust", f.S * CFrame.new(s * n.Wide / 2, 0.6, -1))
				end
			end })
		end
	end
	out.Cues = cues

	out.Step = function(t, clock)
		-- the old one nods off: its eye closes, its wings come down like ears, it breathes; one of them twitches; it heaves, opens its eye, pricks them
		-- up and shakes itself
		local awake = 1 - E(t, 0.3, 0.75) + E(t, T.Wake + 0.1, T.Wake + 0.28)
		if t < T.Burst then
			m.Up = 0.16 * math.sin(4.4 * t) * (1 - awake) + 0.5 * E(t, T.Stir, T.Stir + 0.14)
			m.Jolt = 0.12 * dying(t, T.Stir, 6)
			m.Fan, m.Splay, m.Beat = 0.12 + 0.88 * awake, (1.55 + 0.09 * math.sin(4.4 * t)) * (1 - awake) - 0.25 * bump(t, T.Wake + 0.16, 0.14, 0.2), 0.3 * (1 - awake)
			m.Ears[-1] = -1.1 * bump(t, T.Ear, 0.08, 0.1) - 0.7 * bump(t, T.Ear + 0.2, 0.06, 0.1)
			m.Whirl, m.Turn = 1 - E(t, 0.35, 0.65) + E(t, T.Wake + 0.02, T.Wake + 0.14) - bump(t, T.Wake + 0.24, 0.05, 0.06), clock * 3
			m.Heat, m.Lamp, m.Open = 0.8 * E(t, T.Wake, T.Wake + 0.2), 1.6 * E(t, T.Wake, T.Wake + 0.2), 0
			m.Lean = lean(t)
			m.Draw(clock)
		elseif not m.Hidden then
			m.Show(false)
			m.Draw(clock)
		end
		shell(t)
		turf(t)
		-- the new one under it
		n.Up, n.Lean = if t < T.Burst then -150 else up(t), lean(t)
		n.Fan = O(t, T.Burst + 0.06, T.Burst + 0.34)
		n.Splay = 0.5 * (1 - O(t, T.Burst + 0.06, T.Burst + 0.34))
		local flap = 0
		for _, l in LEAPS do -- it beats its wings to get up, and to come down softly
			flap += 0.5 * bump(t, l[1] - 0.1, 0.08, 0.2) + 0.3 * bump(t, l[2] - 0.14, 0.1, 0.14)
		end
		n.Tuck = 1.9 * (1 - back((t - T.Under) / 0.22))
		n.Beat, n.Splay = -0.35 * flap, n.Splay + 0.5 * flap - 0.12
		local glad = bump(t, T.Pat + 0.16, 0.06, 0.07) + bump(t, T.Pat + 0.3, 0.06, 0.07) + bump(t, T.Pat + 0.44, 0.06, 0.16) -- he pats it, and it flaps its ears
		n.Ears[-1], n.Ears[1] = 0.3 * glad, 0.3 * glad
		n.Whirl, n.Turn, n.Open = E(t, T.Burst, T.Burst + 0.2), clock * 3, 0
		n.Heat, n.Lamp = 0.4 + 0.6 * dying(t, T.Burst, 3), if t < T.Burst then 0 else 0.6 + 2.4 * dying(t, T.Burst, 3)
		n.Draw(clock)
		-- him
		local seat = on(t)
		if t < T.Burst then
			return seat * CFrame.new(0, 1.62, -0.6) * CFrame.Angles(0, 0.2, 0), false
		elseif t < T.Over - 0.02 then
			local off = 1.5 * bump(t, T.Burst, 0.14, 0.3)
			for _, l in LEAPS do -- it falls away under him
				off += 0.7 * bump(t, (l[1] + l[2]) / 2, 0.12, l[2] - (l[1] + l[2]) / 2 - 0.12) * much
			end
			return seat * CFrame.new(0, 1.5 + off, 0.2), false
		end
		return seat * CFrame.new(0, 0.5, 1.6 - 1.7 * O(t, T.Over, T.Over + 0.16)), false
	end
	return out
end

------------------------------------------------------------------------------------------------ the second short cuts: they take turns with the first
-- Same words, numbers and lengths, another film: he looks for his new wings and sneezes them open (Wing Size); wherever the lens whips he is there
-- already (Top Speed); he sinks beside a feather, sitting in the air (Glide)

-- how high the upper edge of each pair is 5.5 studs out from the middle (measured in assets/models/VoxelWings): the number stands there
local EDGE = { FeatherStarter = 5.1, PrismFeathers = 5.9, ThunderWings = 5.4, AeroJets = 5.25, LunarShards = 6.6, GalaxyWings = 6, MagmaWings = 5.4, SaturnWings = 7.35, CyberWings = 7.1, HorizonWings = 6.9, OlympianWings = 8.35, AstralWings = 6.8 }

FILM.WingSize2 = function(f)
	local m, stand = f.m, f.Stand
	local T = { Right = 0.36, Us = 0.7, Ah = 0.86, Choo = 1.12, Won = 1.44, Land = 1.58, End = 2.6 }
	local F = CFrame.new(11.75, 0, -12) * CFrame.Angles(0, math.pi, 0) -- where he stands, his back to the plaza: nothing but sky behind his wings; the lens is on his -Z
	local W, shine = lightWings(f.Tier, f.Color), shiner(f.Tier, f.Color)
	local big = if W then 20.5 / W.Span else 1
	local own = WingsConfig.List[f.Tier].Colors
	local out = { Length = T.End, Rides = true, Words = { Name = { 0.5, 0.8 }, Won = { 0.74, 0.2 } } }
	local function press(t) -- the number comes down on the wing: it gives way under it, springs, and stays a little lower
		local x = math.max(t - T.Land, 0)
		return 0.4 * (1 - math.exp(-16 * x)) + math.exp(-5.5 * x) * math.sin(15 * x)
	end
	out.Word = function(l, size, x)
		local t = f.Film.T
		if l.Name == "Stat" then -- the sneeze blows the name out of the picture
			if f.Calm then
				return
			end
			local gone = R(t, T.Choo, T.Choo + 0.16)
			size.Scale = back(x / 0.3) * (1 + 1.4 * gone)
			l.Position, l.Rotation = UDim2.fromScale(0.5 + 0.12 * gone, 0.8 + 0.6 * gone * gone), -34 * gone
			return
		end
		local q = W and W.Edge(EDGE[WingsConfig.List[f.Tier].Id] or 6)
		local g = l.Parent
		if q and g.AbsoluteSize.Y > 1 then -- it stands on his wing, wherever that is in the picture
			local p, u = workspace.CurrentCamera:WorldToScreenPoint(q), if f.Calm then 1 else R(t, T.Won, T.Land)
			l.Position = UDim2.fromScale((p.X - g.AbsolutePosition.X) / g.AbsoluteSize.X, (p.Y - g.AbsolutePosition.Y) / g.AbsoluteSize.Y - 0.055 - 0.6 * (1 - u * u))
		end
		l.Rotation = if f.Calm then 0 else 9 * (press(t) - 0.4)
	end
	-- one take: close before him, until the gust throws the lens back over the lawn, rolling
	local far = function(t)
		return O(t, T.Choo + 0.02, T.Choo + 0.5)
	end
	local take = { At = 0, Hand = 0.3, Ease = "Linear", Cam = function()
		local t = f.Film.T
		local k, x = far(t), math.max(t - T.Choo, 0)
		local rock = math.exp(-4.5 * x) * k
		return f.S * (F * (V(0.5, stand + 1.3, -5.6):Lerp(V(1.4, stand - 0.4, -14.6), k) + V(0.7 * math.sin(13 * x), 0.5 * math.sin(19 * x), 0) * rock))
	end, Look = function()
		return f.S * (F * V(0, stand + 1.3, 0):Lerp(V(-1, stand + 4.3, 0), far(f.Film.T)))
	end }
	out.Shots = { take }
	out.Still = { { At = 0, Cam = F * V(0.5, stand + 1.3, -5.6), Look = F * V(0, stand + 1.3, 0), Mm = 31 }, { At = T.Choo, Cam = F * V(1.4, stand - 0.4, -14.6), Look = F * V(-1, stand + 4.3, 0), Mm = 24 } }
	out.Pose = { { 0, "wzLeft" }, { T.Right, "wzRight", 0.16 }, { T.Us, "wzWhere", 0.1 }, { T.Ah, "wzAh", 0.18 }, { T.Choo - 0.02, "wzChoo", 0.05 }, { T.Choo + 0.16, "wzOh", 0.2 }, { T.Land, "wzMine", 0.16 }, { 2.06, "wzNice", 0.18 } }
	out.Wings = { { 0, "idle" } }

	local sun = torch(V(0, 0, 0), V(0, 0, 1), 1.6)

	-- what the sneeze is made of, and the feathers the wings shake off as they open
	local spray = flock(f.S, if f.Calm then 0 else 12, function(i)
		return FlightFilm.Cloud("Bit", 0.14 + 0.2 * rnd(i, 1), f.S * CFrame.new(0, -90, 0), WHITE) or part("Bit", V(0.2, 0.2, 0.2), WHITE, nil, Enum.Material.SmoothPlastic)
	end, function(i, t)
		local x = t - T.Choo
		if x < 0 or x > 0.55 then
			return nil
		end
		local go = V(1.5 * (rnd(i, 2) - 0.5), 0.9 * (rnd(i, 3) - 0.3), -1).Unit * (5 + 9 * rnd(i, 4))
		return F * (CFrame.new(V(0, stand + 0.7, -1.6) + go * O(x, 0, 0.5) - V(0, 9 * x * x, 0)) * CFrame.Angles(9 * x, i, 7 * x))
	end, 1.6)
	local down = flock(f.S, if f.Calm then 0 else 16, function(i)
		return plume(0.35 + 0.35 * rnd(i, 9), if i % 3 == 0 then GOLD elseif i % 3 == 1 then own.Primary:Lerp(WHITE, 0.2) else own.Secondary:Lerp(WHITE, 0.2))
	end, function(i, t)
		local x = t - T.Choo
		if x < 0 then
			return nil
		end
		local s, r = if i % 2 == 0 then 1 else -1, 2.5 + 8 * rnd(i, 1)
		local y = stand + 2 + 6 * rnd(i, 2) + 2.5 * O(x, 0, 0.4) - (1.5 + 2.6 * rnd(i, 3)) * x
		return F * (CFrame.new(s * r * O(x, 0, 0.5) + 0.7 * math.sin(2.6 * x + i), y, -1 - 5 * rnd(i, 4) * O(x, 0, 0.6)) * CFrame.Angles(0.9 * math.sin(3 * x + i), i + 1.4 * x, 0.9 * math.cos(2.4 * x + 2 * i)))
	end, 2.4, 2.2)

	out.Cues = {
		{ At = 0, Sfx = "ClothRush", Opts = { Volume = 0.35 }, Do = function() light({ ClockTime = 14.2, Brightness = 2.3, ExposureCompensation = -0.05 }, 0) end },
		{ At = 0.06, Keep = true, Do = function() f.Say("Name") end },
		{ At = T.Right, Sfx = "ClothRush", Opts = { Volume = 0.4, Pitch = 1.2 } },
		{ At = T.Us + 0.1, Sfx = "GiantSneeze", Opts = { Land = T.Choo - T.Us - 0.1 } },
		{ At = T.Choo, Shake = { 1.2, 0.6 }, Sfx = "HitBoom", Opts = { Volume = 0.5 }, Do = function()
			light({ ClockTime = 14.2, Brightness = 2.5, ExposureCompensation = 0 }, 0.05)
			FlightFilm.Emit("WfBurst", f.S * F * CFrame.new(0, stand + 2.4, 1), f.Color)
			FlightFilm.Emit("WfRing", f.S * F * CFrame.new(0, 0.7, 0) * CFrame.Angles(0, math.pi, 0))
		end },
		{ At = T.Choo, Sfx = "WingUnfurl", Opts = { Volume = 1.1, Pitch = 0.8 } },
		{ At = T.Choo + 0.04, Sfx = "WhooshBig", Opts = { Volume = 0.8 } },
		{ At = T.Choo + 0.16, Do = function() f.Say() end },
		{ At = T.Won, Keep = true, Do = function() f.Say("Won") end },
		{ At = T.Land, Sfx = "HarpGliss", Opts = { Volume = 0.6 }, Shake = { 0.25, 0.25 } },
		{ At = T.Land, Sfx = "WingFlapBig", Opts = { Volume = 0.4, Pitch = 0.8 } },
		{ At = T.End - 0.3, Keep = true, Do = function() light({}, 0.5) end },
	}

	out.Step = function(t, clock)
		m.Beat, m.Heat, m.Lamp, m.Whirl, m.Turn = 0.1 * math.sin(clock * 1.6), 0.25, 0.5, 1, clock * 2
		m.Draw(clock)
		local x = math.max(t - T.Choo, 0)
		local k, w = far(t), press(t)
		take.Mm = 31 - 7 * k
		take.Roll = 11 * math.exp(-4.4 * x) * math.sin(14 * x)
		-- the open wings take him off his feet, and with the number on the left one he hangs askew
		local cf = F * CFrame.new(0, stand + 1.9 * O(t, T.Choo, T.Choo + 0.4) - 0.3 * w + 0.08 * math.sin(4 * x), 0) * CFrame.Angles(0, 0, 5 * D * w)
		if W then
			local side = 40 * (1 - E(t, T.Right, T.Right + 0.16)) - 44 * E(t, T.Right, T.Right + 0.16) * (1 - E(t, T.Us, T.Us + 0.1)) -- they turn away with his back, wherever he looks
			local size = 0.42 + (big - 0.42) * O(t, T.Choo, T.Choo + 0.2)
			W.Set(f.S * cf * CFrame.Angles(0, side * D, 0) * CFrame.new(0, 0.65, 0.6 + W.Fore * size) * CFrame.Angles(-0.1, 0, 0), size, 1.04 * O(t, T.Choo, T.Choo + 0.24), true,
				if t < T.Choo then 0 else 0.3 - 0.75 * dying(t, T.Choo, 7) + 0.16 * w + 0.03 * math.sin(3 * x), 0.8 * dying(t, T.Choo, 9))
		end
		shine(0, W ~= nil)
		sun.CFrame = f.S * F * CFrame.lookAt(V(2, stand + 2.5, -6 - 6 * k), V(0, stand + 1.5 + 1.9 * k, 0))
		spray(t)
		down(t)
		return cf, t < T.Choo
	end
	return out
end

FILM.TopSpeed2 = function(f)
	local m, stand = f.m, f.Stand
	local T = { Left = 0.08, Name = 0.32, Right = 0.84, Back = 1.52, Nose = 1.62, Won = 1.68, End = 2.6 }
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
	local out = { Length = T.End, Words = { Name = { 0.5, 0.79 }, Won = { 0.24, 0.36 } } }
	out.Word = function(l, size, x)
		local t = f.Film.T
		size.Scale = 1
		if l.Name == "Stat" then -- it hangs behind every whip of the lens and springs back
			local pull = bump(t, T.Right, 0.12, 0.3)
			size.Scale = back(x / 0.26)
			l.Position, l.Rotation = UDim2.fromScale(0.5 - 0.09 * pull, 0.79), 7 * pull
			return
		end
		local late = 1 - O(x, 0, 0.3) -- blown in out of the side he came from, head over heels, under his chin, a little too far, and home
		local sway = math.exp(-5 * math.max(x - 0.24, 0)) * math.sin(16 * math.max(x - 0.24, 0))
		l.Position = UDim2.fromScale(0.24 + 1.1 * late - 0.05 * sway, 0.36 + 0.28 * math.sin(math.pi * late))
		l.Rotation = -540 * late + 10 * sway
	end
	-- one take from one spot: the empty lawn; whipped to the left, there he is; to the right, there too; and back
	local views = { { V(8.6, 2.7, -9), V(5.4, 1.7, 0), 34 }, { V(9.6, 2.9, -5.6), post + V(-1.1, 2.7, 0), 50 }, { V(7.4, 2.4, -9.4), V(0.4, m.Crown + 0.6, -0.4), 37 }, { V(8.5, 4, -7.2), nose + V(0.35, 3.75, 0), 27 } }
	local function whip(t) -- which view: 1 to 4, and between them on the way
		return 1 + E(t, T.Left, T.Left + 0.2) + E(t, T.Right, T.Right + 0.2) + E(t, T.Back, T.Back + 0.14)
	end
	local take = { At = 0, Hand = 0.4, Ease = "Linear" }
	local function seen(t, what)
		local u = whip(t)
		local n = math.min(math.floor(u), 3)
		return views[n][what] + (views[n + 1][what] - views[n][what]) * (u - n)
	end
	take.Cam = function()
		local t = f.Film.T
		return f.S * (seen(t, 1) + (last.LookVector * 1.5 + V(0, 0.25, 0)) * O(t, T.Nose, T.Nose + 0.22) * (0.75 + 0.25 * math.cos(9 * math.max(t - T.Nose, 0))))
	end
	take.Look = function() -- the views' own directions are turned from one to the next: a way through the point between two would dip into the lawn
		local t = f.Film.T
		local u = whip(t)
		local n = math.min(math.floor(u), 3)
		local a, b = (views[n][2] - views[n][1]).Unit, (views[n + 1][2] - views[n + 1][1]).Unit
		return take.Cam() + f.S:VectorToWorldSpace(a:Lerp(b, u - n)) * 10
	end
	out.Shots = { take }
	out.Still = {}
	for i, at in { 0, T.Right, T.Back } do
		local v = views[i + 1]
		out.Still[i] = { At = at, Cam = if i == 3 then v[1] + last.LookVector * 1.5 else v[1], Look = v[2], Mm = v[3] }
	end
	out.Pose = { { 0, "wyWave" }, { 0.34, "wyWave2", 0.1 }, { 0.46, "wyWave", 0.1 }, { 0.58, "wyWave2", 0.1 }, { 0.7, "wyWave", 0.1 }, { T.Right + 0.1, "wySit", 0.02 }, { 1.04, "wySit2", 0.16 }, { 1.22, "wySit", 0.16 }, { 1.4, "wySit2", 0.16 },
		{ T.Nose - 0.04, "wyNose", 0.02 }, { 1.96, "wyNose2", 0.14 }, { 2.32, "wyNose", 0.14 } }
	out.Wings = { { 0, "ride" }, { T.Nose - 0.04, "flare" } }

	-- what he leaves behind: burning tracks from the lens to the fence and from the fence to the gate, and turf that is still in the air
	local first = tracks(f.S, FlightFilm.Path({ V(8.6, 0, -4.5), V(11, 0, 2), V(15.6, 0, 11) }), 9, 0, 1, function(u) return -0.12 + 0.08 * u end, 0.8, 1)
	local second = tracks(f.S, FlightFilm.Path({ V(15.4, 0, 10.6), V(10.6, 0, 2.4), V(5, 0, -2.6), V(1.6, 0, -3.4) }), 12, 0, 1, function(u) return T.Right - 0.04 + 0.1 * u end, 0.9, 1)
	local turf = flock(f.S, if f.Calm then 0 else 26, function(i)
		return sod(0.2 + 0.45 * rnd(i, 1), i % 2 == 0)
	end, function(i, t)
		local spin = V(8 * (rnd(i, 5) - 0.5), 6 * rnd(i, 6), 8 * (rnd(i, 7) - 0.5))
		if i <= 10 then -- where he stood a moment ago
			return thrown(t, -0.1 - 0.08 * rnd(i, 2), V(8.4 + 2 * rnd(i, 3), 0.2, -3.6 + 2 * rnd(i, 4)), V(5 * (rnd(i, 8) - 0.3), 12 + 9 * rnd(i, 9), 7 * rnd(i, 10)), spin, 0.2, 1)
		elseif i <= 16 then
			return thrown(t, T.Right - 0.06, post + V(-2.4 * rnd(i, 3), 0.2, -1 - 2 * rnd(i, 4)), V(-7 * rnd(i, 8), 10 + 8 * rnd(i, 9), -6 * rnd(i, 10)), spin, 0.2, 1.1)
		end
		return thrown(t, T.Nose - 0.02, V(nose.X - 1.5 + 3 * rnd(i, 3), 0.2, nose.Z + 0.6 * rnd(i, 4)), V(6 * (rnd(i, 8) + 0.2), 9 + 7 * rnd(i, 9), 3 * rnd(i, 10)), spin, 0.2, 1.2)
	end, 1.8, 1.6)

	local red = { ClockTime = 13.4, Brightness = 2.4, ExposureCompensation = -0.05 }
	out.Cues = {
		{ At = 0, Sfx = "ZapDash", Opts = { Volume = 0.6 }, Do = function() light(red, 0) end },
		{ At = T.Left, Sfx = "WhipPan", Opts = { Volume = 0.9 } }, -- no dust here: a puff that drifts before his black legs turns them to stone
		{ At = T.Name, Keep = true, Sfx = "SpeedRush", Opts = { Volume = 0.4 }, Do = function() f.Say("Name") end },
		{ At = T.Right - 0.04, Sfx = "ZapDash", Opts = { Volume = 0.8, Pitch = 1.1 }, Do = function() puff("WfDust", f.S * CFrame.new(lean.Position * V(1, 0, 1) + V(0, 0.5, 0)), 1) end },
		{ At = T.Right, Sfx = "WhipPan", Opts = { Volume = 1, Pitch = 1.08 } },
		{ At = T.Back - 0.02, Sfx = "WhipPan", Opts = { Volume = 1, Pitch = 1.16 }, Do = function() f.Say() end },
		{ At = T.Nose, Shake = { 0.8, 0.35 }, Sfx = "WhooshFast", Opts = { Volume = 0.8 } }, { At = T.Nose, Sfx = "HeelSkid" },
		{ At = T.Won, Keep = true, Sfx = "SparkleRise", Opts = { Volume = 0.5 }, Do = function() f.Say("Won") end },
		{ At = T.End - 0.3, Keep = true, Do = function() light({}, 0.5) end },
	}

	out.Step = function(t, clock)
		m.Beat, m.Heat, m.Lamp, m.Whirl, m.Turn = 0.14 * math.sin(clock * 1.8) + 0.4 * dying(t, T.Right + 0.12, 5), 0.4, 0.7, 1, clock * 2
		m.Jolt = 0.25 * dying(t, T.Right + 0.12, 8)
		m.Draw(clock)
		first(t)
		second(t)
		turf(t)
		if t < T.Right + 0.1 then
			return lean, true
		elseif t < T.Nose - 0.04 then
			return seat * CFrame.Angles(0, 0, 0.03 * math.sin(9 * t)), false
		end
		return last * CFrame.new(-2.2 * (1 - O(t, T.Nose - 0.04, T.Nose + 0.12)), 0, 0), true
	end
	return out
end

FILM.Glide2 = function(f)
	local m, stand = f.m, f.Stand
	local T = { Name = 0.3, Blow = 1.1, Clear = 1.3, Won = 1.42, Down = 2.06, End = 2.6 }
	local F = CFrame.new(11.75, 0, -14) * CFrame.Angles(0, 3.6, 0) -- where the two come down, the plaza far behind them; the lens is on his -Z
	local side = 3.8 -- the feather is on his right, so many studs off
	local out = { Length = T.End, Words = { Name = { 0.5, 0.82 }, Won = { 0.27, 0.27 } } }
	out.Word = function(l, size, x)
		if l.Name == "Stat" then
			size.Scale = O(x, 0, 0.45)
			return
		end
		-- it falls like a leaf: from side to side, tipped the way it goes, each time less
		local u = R(x, 0, 1)
		local far = (1 - u) ^ 1.3
		size.Scale = 1
		l.Position = UDim2.fromScale(0.27 + 0.17 * far * math.sin(9.4 * x), 0.27 - 0.62 * (1 - u) ^ 1.6 - 0.05 * far * math.cos(18.8 * x))
		l.Rotation = 26 * far * math.cos(9.4 * x) + 1.2 * math.sin(2 * x)
	end
	local function high(t) -- both sink alike, slower and slower
		return 6.4 * (1 - R(t, 0, T.Down)) ^ 1.25
	end
	local function rock(t) -- and rock alike, as a feather does
		return R(T.Down - t, 0, 0.5)
	end
	local function lensAt(t)
		return F * V(3.2 - 1.6 * R(t, 0, T.End), 1.5 + 0.96 * high(t), -11.8)
	end
	local function lookAt(t)
		return F * V(1.4, 1.75 + high(t), 0)
	end
	out.Shots = { { At = 0, Mm = 30, Hand = 0.15, Ease = "Linear", Cam = function()
		return f.S * lensAt(f.Film.T)
	end, Look = function()
		return f.S * lookAt(f.Film.T)
	end } }
	out.Still = { { At = 0, Mm = 26, Cam = lensAt(0.55), Look = lookAt(0.55) }, { At = 1.1, Mm = 26, Cam = lensAt(T.End), Look = lookAt(T.End) } }
	out.Pose = { { 0, "lvSit" }, { 0.4, "lvLook", 0.2 }, { 0.86, "lvIn", 0.18 }, { T.Blow, "lvBlow", 0.09 }, { 1.36, "lvUp", 0.2 }, { 1.76, "lvLook", 0.24 }, { T.Down + 0.08, "lvDown", 0.2 } }
	out.Wings = { { 0, "ride" } }

	-- the little cloud they both come out of
	local cloud = FlightFilm.Cloud("Wad1", 1, f.S * F * CFrame.new(1.7, 12.1, 0.4) * CFrame.Angles(0, 0.5, 0), WHITE)
	if cloud then
		cloud.Parent = set
	end
	local function feather(t) -- its place beside him
		local hop = bump(t, T.Blow + 0.05, 0.24, T.Down - T.Blow - 0.29)
		return V(side + 0.5 * math.sin(3.1 * t + 0.6) * rock(t) + 0.3 * hop, 0.16 + high(t) + 1.5 * R(T.Down - t, 0, 0.9) + 1.5 * hop, -0.7), hop
	end
	local leaf = flock(f.S, 1, function()
		return plume(1, GOLD)
	end, function(_, t)
		local p, hop = feather(t)
		local air = rock(t)
		return F * (CFrame.new(p) * CFrame.Angles(-1 * air - 0.5 * hop, 0.4 + 5 * hop, 0.55 * math.cos(3.1 * t + 0.6) * air))
	end, 0)
	local breath = flock(f.S, if f.Calm then 0 else 7, function(i)
		return FlightFilm.Cloud("Bit", 0.16 + 0.16 * rnd(i, 1), f.S * CFrame.new(0, -90, 0), WHITE) or part("Bit", V(0.2, 0.2, 0.2), WHITE, nil, Enum.Material.SmoothPlastic)
	end, function(i, t)
		local x = t - T.Blow - 0.04 - 0.02 * i
		if x < 0 or x > 0.3 then
			return nil
		end
		local a, b = V(1.2, high(T.Blow) + 2.5, -0.95), V(side - 0.6, high(T.Blow) + 1.5, -0.8)
		return F * (CFrame.new(a:Lerp(b, O(x, 0, 0.26)) + V(0, 0.5 * (rnd(i, 2) - 0.3), 0.5 * (rnd(i, 3) - 0.5)) * (1 + 4 * x)) * CFrame.Angles(6 * x, i, 5 * x))
	end, 1)
	-- small down that hangs in the air, near and far: they sink past it
	local fluff = flock(f.S, if f.Calm then 0 else 10, function(i)
		return plume(0.16 + 0.2 * rnd(i, 9), if i % 4 == 0 then C(255, 214, 236) else WHITE)
	end, function(i, t)
		local s = if i % 2 == 0 then 1 else -1
		local at = V(1 + s * (3.4 + 4.5 * rnd(i, 1)) + 0.4 * math.sin(1.7 * t + i), 1.5 + 9 * rnd(i, 2) - 0.7 * t, -5 + 12 * rnd(i, 3))
		return F * (CFrame.new(at) * CFrame.Angles(0.7 * math.sin(2 * t + i), i + 0.6 * t, 0.7 * math.cos(1.7 * t + 2 * i)))
	end, 1.5, 1)
	local sun = torch(V(0, 0, 0), V(0, 0, 1), 1.4)

	local soft = { ClockTime = 7.4, Brightness = 2.3, ExposureCompensation = 0 }
	out.Cues = {
		{ At = 0, Sfx = "GlideShimmer", Opts = { Volume = 0.8 }, Do = function() light(soft, 0) end },
		{ At = T.Name, Keep = true, Sfx = "HarpNote", Opts = { Volume = 0.3 }, Do = function() f.Say("Name") end },
		{ At = 0.84, Sfx = "BreathIn", Opts = { Volume = 0.6, Pitch = 1.2 } },
		{ At = T.Blow, Sfx = "BreathPuff" }, { At = T.Blow + 0.05, Sfx = "FeatherFlutter", Opts = { Volume = 0.6, Pitch = 1.2 } },
		{ At = T.Clear, Do = function() f.Say() end },
		{ At = T.Won, Keep = true, Sfx = "HarpGliss", Opts = { Volume = 0.55 }, Do = function() f.Say("Won") end },
		{ At = T.Down, Sfx = "MoonStep", Opts = { Volume = 0.6 }, Do = function()
			FlightFilm.Emit("WfSettle", f.S * F * CFrame.new(0, 0.6, 0.6), f.Color)
		end },
		{ At = T.End - 0.4, Keep = true, Do = function() light({}, 0.6) end },
	}

	out.Step = function(t, clock)
		m.Beat, m.Heat, m.Lamp, m.Whirl, m.Turn = 0.1 * math.sin(clock * 1.4), 0.3, 0.5, 1, clock * 1.5
		m.Draw(clock)
		leaf(t)
		breath(t)
		fluff(t)
		local air = rock(t)
		sun.CFrame = f.S * F * CFrame.lookAt(V(4, 4 + high(t), -9), V(0.4, 2.2 + high(t), 0))
		return F * CFrame.new(0.4 * math.sin(3.1 * t) * air, stand + high(t), 0) * CFrame.Angles(0, 0, 0.12 * math.cos(3.1 * t) * air), true -- his crossed legs, not his hips, are what sinks to the lawn
	end
	return out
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

-- loads what a film shows before it is needed (the shop window calls it as it opens)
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

-- the Workshop in look k in its pieces, for the way into the training (TrainingClient): its wings beat as he comes. nil until they are loaded
function WorkshopFilm.Gate(k, S, into)
	return if loaded[k] then pieces(k, S, WHITE, into) else nil
end

local last = {} -- which of a stat's two short cuts was the last: they take turns, after the whole film (way 1) comes the second (QAFilmWay = 1 or 2 picks one for a test)

function WorkshopFilm.Play(o)
	local State = FlightFilm.State
	local char, root = lp.Character, FlightFilm.Root()
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local model = plotModel(o.Plot)
	local own = model and model:FindFirstChild("TrainRig")
	if not (hum and root and own and propOf(o.Look) and (not o.Grow or propOf(o.Grow))) then
		return nil
	end
	if not BodyPose.Bind(char) then
		return nil
	end
	local stat, calm = STAT[o.Stat], State.Settings.ReducedMotion == true
	local S = WorldConfig.PlotCFrame(o.Plot) * CFrame.new(TR.Rig.X, WorldConfig.PLOT_TOP_Y, TR.Rig.Z)
	local home = root.CFrame
	local stand = (if hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2) + root.Size.Y / 2
	local tier = math.clamp(tonumber(lp:GetAttribute("EquippedWingTier")) or 1, 1, #WingsConfig.List)
	local size = if o.Stat == "WingSize" then o.Level else WorkshopConfig.Levels(lp:GetAttribute("Workshop")).WingSize
	local f = { S = S, Short = o.Short and not o.Grow, Calm = calm, Color = stat.Color, Tier = tier, Stand = stand,
		At = CFrame.new(0, stand, 1.4), Scale = WorkshopConfig.Value("WingSize", math.min(size, WorkshopConfig.Cap(tier))).Scale or 1 }
	f.Wide = math.clamp(spanOf(tier) * f.Scale / 12.5, 1, 1.5) -- the closing shots stand farther off for bigger wings
	f.Pad = S:PointToObjectSpace(WorldConfig.Hub.LaunchPad) -- its middle from here
	-- the lenses that lie out on the plaza stand on his left (-1), but the gift stand is right there before pen 7
	local gift = S:PointToObjectSpace(WorldConfig.Hub.DailyChest)
	f.Side = if math.abs(gift.X) < 12 and gift.Z > -45 then 1 else -1
	set = Instance.new("Folder")
	set.Name, set.Parent = "Workshop", FlightFilm.Room()
	gilt = Instance.new("Model")
	gilt.Name, gilt.Parent = "Gilt", set
	local sheen = Instance.new("Highlight")
	sheen.FillColor, sheen.FillTransparency, sheen.OutlineTransparency, sheen.DepthMode = GOLD, 0.45, 1, Enum.HighlightDepthMode.Occluded
	sheen.Adornee, sheen.Parent = gilt, gilt
	local mine = set
	lens, lensShot, star = V(0, 500, 0), 0, V(0, stand, 1.4)
	f.m = pieces(o.Look, S, stat.Color)
	f.n = if o.Grow then pieces(o.Grow, S, stat.Color) else nil
	effects()
	FlightFilm.GroundRing("WfRing", if f.Short then 6 else 9)
	function f.Let() -- the pen may show its new look (TrainingClient): it is out of sight behind the film's
		State.WorkshopHold = nil
	end
	local film
	-- one thing on the screen at a time; Say() clears it. film.Words = where each of the two stands; film.Word brings it there its own way
	local shown, word, size1, said = nil, nil, nil, 0
	function f.Say(what)
		if shown then
			shown:Destroy()
		end
		shown, word, said = nil, nil, 0
		if what then
			local at = film.Words[what]
			if what == "Name" then
				shown, word, size1 = words("Stat", string.format("%s %d", string.upper(WorkshopConfig.Names[o.Stat]), o.Level), UDim2.fromScale(at[1], at[2]), UDim2.fromScale(0.62, 0.17), stat.Grad)
			else
				shown, word, size1 = words("Won", WorkshopConfig.Shown(o.Stat, o.Level), UDim2.fromScale(at[1], at[2]), UDim2.fromScale(0.34, 0.2), stat.Grad)
			end
		end
	end
	local way = f.Short and (lp:GetAttribute("QAFilmWay") or (last[o.Stat] or math.random(2)) % 2 + 1) or 1
	film = FILM[if o.Grow then (if o.Grow == 3 then "Grow3" else "Grow") elseif way == 2 then o.Stat .. "2" else o.Stat](f)
	local hidden, gate = {}, {}
	for _, d in own:GetDescendants() do
		if d:IsA("BasePart") and not d:FindFirstAncestor("TrainPad") then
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
	local lat = Lighting.GeographicLatitude
	local function back() -- everything the film borrowed from the hub
		Lighting.GeographicLatitude = lat
		out(hidden, false)
		out(gate, false)
		for _, p in pets do
			out(p.Parts, false)
		end
		for _, e in quiet do
			e.Enabled = true
		end
		for _, d in if char:FindFirstChild("ConstellationWings") then char.ConstellationWings:GetDescendants() else {} do
			if d:IsA("BasePart") then
				d.LocalTransparencyModifier = 0
			end
		end
		ProximityPromptService.Enabled = true
		LightingFx.SuspendClockHold(false, 0.3)
	end
	local lawn, before = false, workspace.CurrentCamera.CFrame
	local running
	running = FlightFilm.Play({
		Name = "Workshop" .. (if o.Grow then "Grow" else o.Stat) .. (if f.Short then "Short" else ""),
		Mode = "Default", Hold = true, Still = true, NoSigns = true, Alone = true, Busy = "Workshop",
		Skip = film.Length - 0.9,
		Film = { Pace = if f.Short then 1.15 else 1.25, Least = if f.Short then nil else 1.2, Space = S, Length = film.Length, Shots = if calm then film.Still else film.Shots, Slow = film.Slow, Cues = film.Cues },
		Step = function(fl, dt)
			f.Film = fl
			if word and (not calm or film.Rides) then -- the words keep their own time: a slow beat does not hold them
				said = if calm then 9 else said + dt -- (Rides: the number stands on a thing of the set, so in Reduced Motion too it is put there)
				film.Word(word, size1, said)
			end
			local t, clock = fl.T, fl.T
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
			f.At, lawn = film.Step(t, clock)
			star = f.At.Position
			root.CFrame = S * f.At
			root.AssemblyLinearVelocity, root.AssemblyAngularVelocity = ZERO, ZERO
			local mode = nil
			for _, w in film.Wings do
				if t >= w[1] then
					mode = w[2]
				end
			end
			State.CineWings = mode
			if film.Power then
				State.LaunchPower = film.Power(t)
			end
			out(hidden, true)
			out(gate, f.Short or t > 0.25) -- the first time the film's pieces take some frames to be drawn
			local eye = S * lens
			for _, p in pets do
				local near = p.Model.Parent ~= nil and (p.Model:GetPivot().Position - eye).Magnitude < p.Reach
				if near ~= p.Out then
					p.Out = near
					out(p.Parts, near)
				end
			end
		end,
		Body = function(fl, _dt, rig)
			local pose
			pose, shift.RootMove = poseAt(film.Pose, fl.T, rig, calm)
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
			if math.abs(workspace.CurrentCamera.CFrame.LookVector.Y) > 0.6 then -- after a last picture from straight above or from the ground up his own camera would go on looking that way
				workspace.CurrentCamera.CFrame = before
			end
			f.Say()
			mine:Destroy()
			if o.Done then
				o.Done(why)
			end
		end,
	})
	if not running then
		mine:Destroy()
		back()
		return nil
	end
	f.Film = running
	if f.Short then
		last[o.Stat] = way
	end
	return running
end

return WorkshopFilm
