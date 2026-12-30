--!nocheck
-- Cine/WorkshopFilm (2026-12-24, owner: "only cutscenes for when all 3 are upgraded by 1 level in the training"): the film in the middle of a
-- training visit, at the player's own Workshop with the whole hub as the set. The Workshop is a gate of wind: two great wings whose arms close
-- round it. The whirl that fills it in the hub is drawn out to a string of bright wind across the ring. The look the pen shows
-- (WorldConfig.Train.Stages) comes apart into its pieces (tools/art/hub_portal.py).
-- All three upgrades have reached the next level (owner, 2026-12-27: "just 1 singular one that displays all 3 were upgraded ... ~3 Secs"): one
-- move of his, seen in one take: his wings burst open larger, one beat of them flings him at the lens, and he glides out over the lawn.
-- On each of the three beats the name of an upgrade is stamped under him with its new level, and all three stay.
-- The pen reaches its next look: a film of its own instead, 6.7 to 6.9 s, two that take turns from look to look:
--   Grow1  he looks down into the hole the new gate comes from; the lawn breaks open under his feet and it carries him up on its top. Last
--          picture from the hub: the gate in all its size, he small on top
--   Grow2  he yawns on top of the old gate; at dusk it wakes under him, shakes itself till its stones fly and bucks like a bull; he rides it over
--          the lens and hangs over its edge at the end, and pats it
-- The lawn that breaks is the model WorkshopGround (tools/art/hub_workshop.py).
--   WorkshopFilm.Load(k)                                                       before it is needed: look k of the pen and the next one
--   WorkshopFilm.Warm(look, grow)                                              just before it, waits: draws what it brings, so that nothing comes up grey
--   WorkshopFilm.Gate(k, S, into)                                              the Workshop of the way into the training (Flight/PenStations)
--   WorkshopFilm.Play({ Plot, Levels, Look, Grow (the next look), Done })      through FlightFilm.Run; Cine/WorkshopBeat decides and calls
-- Everything that moves is worked out from the film's own second, so a skip lands in the right state. Space of one Workshop, in studs: 0 = the
-- middle of the Workshop's mat on the floor, -Z = the plaza, +X = his right hand.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local Client = script.Parent.Parent
local Flight = Client:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local WingRig = require(Flight:WaitForChild("WingRig"))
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
local TR = WorldConfig.Train
local lp = Players.LocalPlayer
local STAT = {
	WingSize = { Color = C(255, 200, 70), Grad = "Gold" },
	TopSpeed = { Color = C(188, 104, 255), Grad = { C(236, 200, 255), C(166, 74, 255) } }, -- as on its card (UI/TunnelUI)
	Glide = { Color = C(96, 214, 255), Grad = "Cyan" },
	Grow = { Color = C(255, 200, 70), Grad = "Gold" },
}

local SOIL = C(214, 196, 158) -- what a blow throws up

local set -- the folder of the beat that is being built: all it makes is in it and goes with it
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
	-- All three upgrades: held tight; thrown open; head first through the air, his arms at his sides; and laid on it, arms wide
	wsTight = P({ Root = V(-10, 0, 0), RootDrop = V(0.3, 0, 0), Waist = V(-18, 0, 0), Neck = V(-8, 0, 0), LArm = V(-46, 0, -20), RArm = V(-46, 0, 20), LElbow = V(74, 0, 0), RElbow = V(74, 0, 0), LLeg = V(58, 0, -8), RLeg = V(52, 0, 8), LKnee = V(-86, 0, 0), RKnee = V(-80, 0, 0) }),
	stOpen = P({ Waist = V(-4, 0, 0), Neck = V(4, 0, 0), LArm = V(-10, 0, -112), RArm = V(-10, 0, 112), LElbow = V(10, 0, 0), RElbow = V(10, 0, 0), LLeg = V(-14, 0, -14), RLeg = V(8, 0, 14), LKnee = V(-22, 0, 0), RKnee = V(-46, 0, 0) }),
	stDash = P({ Waist = V(4, 0, 0), Neck = V(46, 0, 0), LArm = V(-26, 0, -18), RArm = V(-26, 0, 18), LElbow = V(6, 0, 0), RElbow = V(6, 0, 0), LLeg = V(-8, 0, -4), RLeg = V(-2, 0, 4), LKnee = V(-6, 0, 0), RKnee = V(-14, 0, 0) }),
	stGlide = P({ Waist = V(10, 0, 0), Neck = V(36, 0, 0), LArm = V(8, 0, -98), RArm = V(8, 0, 98), LElbow = V(6, 0, 0), RElbow = V(6, 0, 0), LLeg = V(-10, 0, -8), RLeg = V(-4, 0, 9), LKnee = V(-14, 0, 0), RKnee = V(-30, 0, 0) }),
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

local SPIN = { SpinA = 0.4, SpinB = -0.3 } -- how fast the rings of cloud run against the whirl (as in Flight/PenStations)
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
--   Up (studs the ring stands over its place), Splay (radians its feathers tip apart, each about its own root), Beat (radians
--   they lean toward the plaza, - away from it), Fan (0 all of them straight up, 1 as built), Bend (how far the string's middle is
--   pulled), Open (how much of the string is there, from the ring in), Loose (0..1: the clouds at its foot float apart), Free (the same for the
--   string), Jolt (studs of shaking), Heat (0..1: the string and the light round the opening toward white), Lamp (the light at the string), Whirl (how wide the wind fills the ring: 1 as
--   it does in the hub, 0 not at all), Turn (radians the whirl has turned), Lean (the whole gate turned about its foot), Ears ({ [-1], [1] }:
--   Splay for one wing alone)
local function rest(m) -- as it stands in the hub
	m.Up, m.Splay, m.Beat, m.Fan, m.Bend, m.Open, m.Loose, m.Free = 0, 0, 0, 1, ZERO, 1, 0, 0
	m.Jolt, m.Heat, m.Lamp, m.Whirl, m.Turn, m.Lean, m.Ears = 0, 0, 0, 0, 0, CFrame.identity, { [-1] = 0, [1] = 0 }
end
local function pieces(k, S, into)
	local src, stage = propOf(k), TR.Stages[k]
	local prefix = #stage.Look + 5
	local ring, joint = src:GetAttribute("Ring"), src:GetAttribute("Hinge")
	local mid = CFrame.new(0, ring.X, 0)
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
	m.Crown = src:GetAttribute("Crown") -- the flat top of its keystone, where he can stand
	for i, p in src:GetChildren() do
		if p:IsA("BasePart") then
			local name = string.sub(p.Name, prefix)
			local left, kind = string.match(name, "^([LR])(%u%a+)")
			local side = if left == "R" then 1 elseif left == "L" then -1 else 0
			local piece = add(still(p:Clone()), { Kind = kind or string.match(name, "^%a+") or "Mat", Side = side, Rest = p.CFrame, Id = i })
			if kind == "Quill" then
				local up = math.rad(p:GetAttribute("Turn"))
				piece.Root = V(side * (joint.X + p:GetAttribute("RootX")), joint.Y + p:GetAttribute("RootY"), 0)
				piece.Rest = CFrame.new(-piece.Root) * p.CFrame
				piece.Fold = side * (math.pi / 2 - up)
				piece.Axis = V(-math.sin(up), side * math.cos(up), 0) -- round this its tip comes toward the plaza
			end
			if piece.Kind == "Glow" then
				rim = piece
			elseif piece.Kind == "Swirl" then
				whirl, piece.Size = piece, p.Size
			else
				if SPIN[piece.Kind] then
					piece.Speed, piece.Rest = SPIN[piece.Kind], mid:Inverse() * p.CFrame
				end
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
	local function drift(cf, id, w)
		if w <= 0 then
			return cf
		end
		local way = V((rnd(id, 1) - 0.5) * 4.4, 0.5 + 3.2 * rnd(id, 2), (rnd(id, 3) - 0.5) * 4)
		return (cf + way * w) * CFrame.Angles((rnd(id, 4) - 0.5) * 1.5 * w, (rnd(id, 5) - 0.5) * 1.8 * w, (rnd(id, 6) - 0.5) * 1.5 * w)
	end
	function m.Draw(clock)
		local j = m.Jolt
		local shake = if j > 0.004 then V(math.noise(clock * 23, 1.5) * j, math.abs(math.noise(clock * 29, 2.5)) * j, math.noise(clock * 26, 3.5) * j) else ZERO
		local mat, body = CFrame.new(shake * 0.4 + V(0, math.min(m.Up, 0), 0)), CFrame.new(V(0, m.Up, 0) + shake) * m.Lean
		local hot = glow:Lerp(WHITE, math.clamp(m.Heat, 0, 1))
		for _, k in kit do
			local cf
			if k.Kind == "Mat" then
				cf = mat * k.Rest
			elseif k.Kind == "Plinth" then
				cf = drift(body * k.Rest, k.Id, m.Loose)
			elseif k.Root then
				cf = body * CFrame.new(k.Root) * CFrame.Angles(0, 0, k.Fold * (1 - m.Fan) - k.Side * (m.Splay + m.Ears[k.Side])) * CFrame.fromAxisAngle(k.Axis, m.Beat) * k.Rest
			elseif k.Speed then
				cf = body * mid * CFrame.Angles(0, 0, k.Speed * m.Turn) * k.Rest
			else
				cf = body * k.Rest
			end
			now[k.N] = S * cf
		end
		now[rim.N], now[whirl.N] = S * body * rim.Rest, S * body * whirl.Rest * CFrame.Angles(0, 0, m.Turn)
		parts[rim.N].Color, parts[rim.N].Transparency = hot, if m.Hidden then 1 else 0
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
		parts[i].CFrame, parts[i].Parent = away, set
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

-- the hub's lawn in pieces (tools/art/hub_workshop.py): one part of the model WorkshopGround, standing on its own origin
local function ground(name)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local props = assets and assets:FindFirstChild("Props")
	local src = props and props:FindFirstChild("WorkshopGround")
	src = src and src:FindFirstChild("WorkshopGround" .. name)
	return if src then still(src:Clone()) else part(name, V(1, 1, 1), C(134, 92, 62), nil, Enum.Material.SmoothPlastic)
end
local BITS = { "ClodA", "ClodB", "StoneA", "ClodC", "StoneB" }
local function sod(size, i) -- what is thrown up: clods of the lawn, about two studs across, and stones among them
	local p = ground(BITS[i % #BITS + 1])
	p.Size *= size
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
local function lightWings(tier, color)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local wings = assets and assets:FindFirstChild("Wings")
	local src = wings and wings:FindFirstChild(WingsConfig.List[tier].Id)
	local root = src and src:IsA("Model") and (src.PrimaryPart or src:FindFirstChild("Root"))
	if not root then
		return nil
	end
	local room = Instance.new("Model")
	room.Name, room.Parent = "LightWings", set
	local h = Instance.new("Highlight")
	h.OutlineColor, h.DepthMode, h.Enabled = color:Lerp(WHITE, 0.5), Enum.HighlightDepthMode.Occluded, false
	h.Adornee, h.Parent = room, room
	local list, parts, now, byName = {}, {}, {}, {}
	local span, fore = 1, 0
	local master = if WingRig.Is(src) then src:Clone() else nil -- a folding pair: this one, never seen, folds, and the pieces of light take its pose
	for _, d in src:GetDescendants() do
		local kind = d:IsA("BasePart") and d:GetAttribute("Kind")
		local pivot = kind == "segment" and d:GetAttribute("Pivot")
		if pivot or kind == "glow" or kind == "extra" then
			local p = still(d:Clone())
			p:ClearAllChildren()
			if master then
				WingRig.Copy(p, master:FindFirstChild(d.Name, true))
			end
			p.Name, p.CastShadow, p.Transparency = "LightWing", false, 0
			p.Parent = room
			table.insert(parts, p)
			now[#parts] = CFrame.new(0, -90, 0)
			local rest = root.CFrame:ToObjectSpace(d.CFrame)
			local w = { N = #parts, Of = master and master:FindFirstChild(d.Name, true), Rest = rest, Size = d.Size, Pivot = pivot, On = d:GetAttribute("JointParent"), Side = if rest.Position.X > 0 then 1 else -1, Outer = d:GetAttribute("Seg") == "Outer", Low = d:GetAttribute("Layer") ~= "Top" }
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
	span = if master then WingRig.Span(master).Wide else span
	local W = { Span = span, Fore = fore } -- Fore: how far what sits between the two stands out toward his back
	local seen = nil
	function W.Set(at, size, open, shown, beat, shine)
		h.Enabled, h.OutlineTransparency = shown, 0.6 - 0.6 * shine
		lit(h, tier, shine)
		if not shown and seen == false then
			return
		end
		seen = shown
		if master then
			WingRig.Pose(master, os.clock(), "hand", { 1 - open, -57 * beat, 0 })
		end
		for _, w in list do
			local on = w.On and byName[w.On]
			w.Turn = if on then on.Turn else CFrame.identity
			parts[w.N].Size = w.Size * size
			if master then
				WingRig.Copy(parts[w.N], w.Of)
			elseif w.Pivot then
				local shut = 1 - open
				local turn = CFrame.Angles(0, 0, -w.Side * (shut * (if w.Outer then 0.9 else 0.75) * (if w.Low then -0.8 else 1) + beat * (if w.Outer then 0.5 else 1))) * CFrame.Angles(0, -w.Side * shut * (if w.Outer then 1.0 else 1.15), 0)
				w.Turn *= CFrame.new(w.Pivot) * turn * CFrame.new(-w.Pivot)
			end
			local cf = w.Turn * w.Rest
			now[w.N] = if shown then at * (cf.Rotation + cf.Position * size) else CFrame.new(0, -90, 0)
		end
		workspace:BulkMoveTo(parts, now, Enum.BulkMoveMode.FireCFrameChanged)
	end
	return W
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
local function words(text, at, size, grad)
	local g = UITheme.screenGui(lp:FindFirstChildOfClass("PlayerGui"), "WorkshopWords", 48) -- under the picture's bars (49): what comes from below rises out from behind them
	local l = UITheme.label(g, { Name = "Stat", Text = text, Size = UDim2.fromScale(size[1], size[2]), Position = UDim2.fromScale(at[1], at[2]), ZIndex = 5, Stroke = 0.14, Glint = true })
	UITheme.gradText(l, grad)
	local k = Instance.new("UIScale")
	k.Name, k.Parent = "PopScale", l
	return l, k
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
	Fx("WfSpark", FXKit.layers(streaks(9, 34), Rc.embers(12, 26), Rc.twinkles(3)))
	-- what flies off starts all round him, or the slow motion would hang it on his face
	Fx("WfBurst", FXKit.layers(streaks(26, 90), feathers(26, 62), Rc.twinkles(14), Rc.embers(20, 46))).part.Size = V(12, 8, 2)
	Fx("WfFeathers", FXKit.layers(feathers(14, 20))).part.Size = V(14, 5, 4)
	Fx("WfSettle", FXKit.layers(Rc.twinkles(12), feathers(8, 9))).part.Size = V(15, 7, 3)
	Fx("WfDust", FXKit.layers(ground(Rc.smoke(10, 4), SOIL), ground(Rc.cubes(12, 26, 0.5), grass)))
	Fx("WfWake", FXKit.layers(ground(Rc.smoke(3, 3), SOIL), if T.petal then { n = 3, spec = { tex = T.petal, life = NumberRange.new(0.8, 1.5), size = FXKit.seq({ 0.7, 0.4 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.7), speed = NumberRange.new(9, 22), drag = 1.6, accel = V(0, -8, 0), spin = NumberRange.new(-240, 240), light = 0.1, influence = 0.8, color = ColorSequence.new(C(255, 196, 226)) } } else nil))
	Fx("WfBreak", FXKit.layers(hit(8), ground(Rc.smoke(7, 3.6), SOIL), ground(Rc.cubes(22, 54, 0.8), soil), Rc.embers(26, 50), streaks(16, 70, Vector2.new(40, 40))))
end

-- dust off the lawn, but none round the lens: a single puff there fogs the whole picture
local function puff(name, cf, scale)
	if (cf.Position - workspace.CurrentCamera.CFrame.Position).Magnitude > 13 then
		FlightFilm.Emit(name, cf, nil, scale)
	end
end

------------------------------------------------------------------------------------------------ the films
-- Each: fn(f) -> { Length, Light (as it begins), Words = { { At (the second it comes), Text, Paint, Place (where on the screen), Size, Come(label, its
-- UIScale, seconds, Place) = how it comes }, ... }, Shots, Still (Reduced Motion's shots), Slow, Cues, Pose (list), Wings (list: second, WingMotion's
-- mode), NoWings (his own pair stays out of the picture), Step(t) -> root CFrame in S, does he stand on the ground }. f = { S, m (the gate in pieces), n (the grown
-- one), Stand, Calm, Tier, Levels, Scale (of his wings), Wide, Side, Film (T = the film's second) }

local FILM = {}

-- all three upgrades: a take of three seconds from before him; he comes at the lens, which flies on backwards over the lawn
FILM.Set = function(f)
	local m = f.m
	local BURST, BEAT, OPEN = 0.42, 1.12, 1.84
	local FAR = if f.Calm then 3 else 25 -- how far over the lawn the beat carries him
	local W = lightWings(f.Tier, STAT.WingSize.Color)
	local grown = if W then math.min(f.Scale * 1.35, 27 / W.Span) else 1 -- as wide as the picture takes
	local q = { Length = 3, Light = { ClockTime = 12, Brightness = 2.4, ExposureCompensation = -0.05 }, NoWings = W ~= nil, Words = {} }
	local function stamp(_, size, x) -- it comes down on the picture
		size.Scale = if x < 0.12 then 1.35 - 0.35 * E(x, 0, 0.12) else 1 + 0.1 * bump(x, 0.12, 0.05, 0.16)
	end
	for i, stat in { "WingSize", "TopSpeed", "Glide" } do -- (one upgrade since 2026-12-29: what it does, a plain word on every beat)
		table.insert(q.Words, { At = ({ BURST, BEAT, OPEN })[i] + 0.04, Text = ({ "BIGGER!", "FASTER!", "FARTHER!" })[i], Paint = STAT[stat].Grad, Place = { ({ 0.178, 0.48, 0.802 })[i], 0.8 }, Size = { 0.29, 0.12 }, Come = stamp })
	end
	local function him(t) -- where he is: off the grass as his wings open, down and off with their beat, then he only glides
		local y = f.Stand + 2.6 * O(t, BURST, BURST + 0.4) + 0.7 * bump(t, BEAT - 0.2, 0.16, 0.14) - 0.9 * bump(t, BEAT, 0.16, 0.4) + 2.6 * E(t, OPEN - 0.1, OPEN + 0.9)
		local on = math.max(t - BEAT, 0)
		return V((if f.Calm then 0 else 2.4) * f.Side * math.sin(1.5 * math.max(t - BEAT - 0.3, 0)), y, -7 - FAR * (O(t, BEAT, BEAT + 0.75) + 0.13 * on * R(t, OPEN - 0.2, OPEN + 0.3)))
	end
	q.Shots = { { At = 0, Cam = function()
		local t = f.Film.T
		local p = him(t)
		local off = 11 + 3.4 * O(t, BURST, BURST + 0.3) - 8.6 * bump(t, BEAT, 0.24, 0.6) + 0.6 * E(t, OPEN - 0.2, OPEN + 0.5) -- the burst throws it back; he comes close; it lets him go by its side
		return f.S * V(0.55 * p.X + f.Side * (1.6 - 6.4 * E(t, BEAT, OPEN + 0.5)), 1.1 + 0.42 * (p.Y - f.Stand) + 1.1 * E(t, OPEN - 0.2, OPEN + 0.8), p.Z - off * f.Wide)
	end, Look = function()
		local t = f.Film.T
		return f.S * (him(t) + V(0, 1 + 1.2 * O(t, BURST, BURST + 0.3) - 2.4 * E(t, BEAT, OPEN), 0))
	end, Mm = { 22, 19 }, Ease = "Out", Hand = 0.3, Roll = { -4, 4 } } }
	q.Still = { { At = 0, Cam = V(3 * f.Side, 2.6, -27), Look = V(0, 5.6, -8), Mm = 21 } }
	q.Pose = { { 0, "wsTight" }, { BURST, "stOpen", 0.09 }, { BEAT - 0.02, "stDash", 0.14 }, { OPEN - 0.04, "stGlide", 0.24 } }
	q.Wings = { { 0, "flare" } }
	q.Cues = {
		{ At = 0, Sfx = "RiserReverse", Opts = { Land = BURST, Volume = 0.6 } },
		{ At = BURST, Shake = { 1.3, 0.5 }, Sfx = "HitBoom", Opts = { Volume = 0.7 }, Do = function()
			FlightFilm.Emit("WfBurst", f.S * CFrame.new(0, 6.5, -5), STAT.WingSize.Color)
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, -7) * CFrame.Angles(0, math.pi, 0))
		end },
		{ At = BURST, Sfx = "WingUnfurl", Opts = { Volume = 1.1, Pitch = 0.75 } }, { At = BURST + 0.04, Sfx = "WingGrow" },
		{ At = BEAT, Shake = { 1, 0.35 }, Sfx = "WingFlapBig" }, { At = BEAT, Sfx = "ZapDash" }, { At = BEAT + 0.04, Sfx = "SpeedRush", Opts = { Volume = 0.8 }, Do = function()
			puff("WfWake", f.S * CFrame.new(0, 0.6, -8), 1.4)
		end },
		{ At = OPEN, Sfx = "WingUnfurl", Opts = { Volume = 0.6, Pitch = 1.1 } }, { At = OPEN + 0.04, Sfx = "HarpGliss", Opts = { Volume = 0.7 } },
		{ At = OPEN, Do = function()
			FlightFilm.Emit("WfFeathers", f.S * CFrame.new(him(OPEN) + V(0, 1.5, 2)), STAT.Glide.Color)
		end },
	}
	for i = 1, 3 do -- the draught he drags behind him over the grass
		table.insert(q.Cues, { At = BEAT + 0.14 * i, Do = function()
			puff("WfWake", f.S * CFrame.new(him(BEAT + 0.14 * i) * V(1, 0, 1) + V(0, 0.6, 3)), 1.1)
		end })
	end

	q.Step = function(t, clock)
		-- the gate behind him: its feathers jump with every beat of his
		m.Whirl, m.Turn = 1, clock * (2 + 5 * dying(t, BEAT, 2))
		m.Fan, m.Beat, m.Jolt = 1 + 0.2 * bump(t, BURST, 0.05, 0.3) + 0.25 * bump(t, BEAT, 0.05, 0.3), 0.4 * bump(t, BEAT, 0.06, 0.4), 0.25 * dying(t, BURST, 7) + 0.25 * dying(t, BEAT, 7)
		m.Heat, m.Lamp = 0.2 + 0.6 * dying(t, BURST, 4), 0.5 + 1.4 * dying(t, BURST, 4)
		m.Draw(clock)
		-- him: upright, then flat in the air, and he leans into the bow of his glide
		local dash, glide = E(t, BEAT - 0.04, BEAT + 0.16), E(t, OPEN - 0.05, OPEN + 0.35)
		local hold = E(t, 0, BURST) * (1 - R(t, BURST, BURST + 0.05))
		local tip = -(0.3 * O(t, BURST, BURST + 0.2) * (1 - dash) + (if f.Calm then 0.5 else 1.18) * dash - 0.42 * glide)
		local cf = CFrame.new(him(t)) * CFrame.Angles(0, 0, (if f.Calm then 0 else 0.34) * f.Side * glide * math.sin(2.1 * (t - OPEN) + 0.4)) * CFrame.Angles(tip, 0, 0.02 * math.sin(clock * 38) * hold)
		if W then
			local open = 0.12 + 0.95 * O(t, BURST, BURST + 0.2) - 0.3 * dash * (1 - glide) -- swept back while he shoots, wide again on the air
			local size = f.Scale * 0.8 + (grown - f.Scale * 0.8) * O(t, BURST, BURST + 0.24)
			local clear = W.Fore * size -- what holds the two together stays behind him, however large
			W.Set(f.S * cf * CFrame.new(0, 0.5 + 0.4 * clear, 0.6 + clear) * CFrame.Angles(-0.3, 0, 0), size, open, true,
				0.5 * bump(t, BEAT - 0.02, 0.1, 0.3) - 0.45 * bump(t, BEAT - 0.24, 0.2, 0.06) + 0.06 * math.sin(5 * (t - OPEN)) * glide, 0.15 * hold + 0.75 * dying(t, BURST, 7) * R(t, BURST, BURST + 0.02))
		end
		return cf, t < BURST
	end
	return q
end

local DEEP, NARROW, RIM = 0.85, 0.62, 3.4 -- the size of the hole in the film, up and across, and how high its edge stands in the model (tools/art/hub_workshop.py PIT)
local PLATES = { "PlateA", "PlateB", "PlateC" } -- the slabs of the lawn
FILM.Grow1 = function(f)
	local m, n, stand = f.m, f.n, f.Stand
	local CRACK, BREAK, LIFT, SEAT, FAN, SPARK, LAST = 0.5, 1, 1.86, 2.66, 2.82, 3.36, 3.86
	local big, deep = n.Top / 9.2, 1.85 * n.Top -- the lens stands farther off for the tall one; so far down, its folded wings are under the lawn too
	local top = n.Crown + stand -- he, on its top
	local q = { Length = 5.7, Light = { ClockTime = 17.2, Brightness = 1.8, ExposureCompensation = -0.18, OutdoorAmbient = C(150, 128, 150), Ambient = C(90, 76, 96) }, Name = 4.26 }
	local function come(l, _, x, at) -- it breaks up out of the ground, in three jolts
		local up = 0.42 * O(x, 0, 0.12) + 0.3 * O(x, 0.2, 0.32) + 0.28 * O(x, 0.4, 0.52)
		l.Position = UDim2.fromScale(at[1] + 0.006 * math.sin(70 * x) * (1 - E(x, 0.4, 0.62)), at[2] + 0.4 * (1 - up) - 0.02 * bump(x, 0.42, 0.08, 0.14))
		l.Rotation = 2.5 * (1 - O(x, 0, 0.12)) - 5 * bump(x, 0.02, 0.08, 0.2) + 4 * bump(x, 0.22, 0.08, 0.2)
	end
	local function him()
		return f.At.Position
	end
	q.Words = { { At = q.Name, Text = "LEVEL " .. math.min(f.Levels.WingSize, f.Levels.TopSpeed, f.Levels.Glide), Paint = STAT.Grow.Grad, Place = { 0.5, 0.79 }, Size = { 0.62, 0.17 }, Come = come } }
	q.Shots = {
		{ At = 0, Cam = { V(0.5, 0.35, -2), V(0.2, 0.5, -1.7) }, Look = { V(0, 5.5, 1.3), V(0, 5.9, 1.1) }, Mm = { 17, 19.5 }, Hand = 0.3, Roll = { -5, 4 } },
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
		{ At = 0, Cam = V(0.3, 0.4, -1.9), Look = V(0, 5.7, 1.2), Mm = 18 }, { At = BREAK - 0.06, Cam = V(10 * f.Side, 2.4, -14) * big, Look = V(0, 0.4 * top, 0), Mm = 21 },
		{ At = LIFT, Cam = V(3.4, top + 2.6, -10), Look = V(0, top - 1, 0), Mm = 22 }, { At = LAST, Cam = V(6 * f.Side, 2.8, -28) * big, Look = V(0, 0.84 * n.Top, 0), Mm = 23 },
	}
	q.Pose = { { 0, "gwPeer" }, { 0.2, "gwTilt", 0.2 }, { CRACK, "gwOh", 0.14 }, { BREAK - 0.06, "gwWob", 0.02 }, { BREAK + 0.2, "gwWob2", 0.22 }, { BREAK + 0.5, "gwWob", 0.24 }, { LIFT - 0.1, "gwWob2", 0.2 }, { 2.02, "gwWob", 0.18 }, { 2.28, "gwWob2", 0.18 }, { 2.48, "gwWob", 0.16 },
		{ SEAT - 0.02, "gwHop", 0.1 }, { SEAT + 0.24, "gwFours", 0.12 }, { FAN + 0.26, "gwLeft", 0.18 }, { SPARK, "gwYes", 0.16 }, { LAST + 0.1, "victoryDance" } }
	q.Wings = { { 0, "ride" }, { BREAK + 0.1, "flare" }, { LIFT + 0.3, "ride" }, { SEAT, "flare" }, { SEAT + 0.5, "idle" }, { LAST + 0.1, "hover" } }

	-- the hole he looks into, from its floor: steps of earth, and the lawn's edge that hangs in over them
	local hole = ground("Pit")
	local fit = V(NARROW, DEEP, NARROW)
	hole.CFrame, hole.Parent = f.S * CFrame.new(hole.Position * fit - V(0, 0, 1.2)), set
	hole.Size *= fit

	-- the lawn breaks open: bare earth round the gate's foot, and round that the lawn in slabs, thrown up, that lean outward and settle
	local bed, slabs, rays = ground("Bed"), {}, {}
	local flat = bed.Position
	bed.Parent = set
	for i = 1, 13 do
		local a = (i + 0.24 * (rnd(i, 1) - 0.5)) / 13 * 2 * math.pi
		local p, front = ground(PLATES[i % 3 + 1]), 0.5 - 0.5 * math.cos(a) -- front: 1 before the steps, where they lie low, 0 behind the gate
		local foot = V((n.Wide / 2 + 2.3) * math.sin(a), 0, -0.6 + 4.9 * math.cos(a))
		local size = 0.86 + 0.24 * rnd(i, 2) - 0.2 * front
		local mid = p.Position * size
		p.Size *= size
		p.Parent = set
		table.insert(slabs, { Part = p, Late = 0.07 * rnd(i, 3), Foot = foot, Size = size, Mid = mid, Face = CFrame.lookAlong(ZERO, -(foot - V(0, 0, -0.6)).Unit) * CFrame.Angles(0, 0.3 * (rnd(i, 4) - 0.5), 0),
			Lean = (0.62 - 0.42 * front) * (0.8 + 0.4 * rnd(i, 5)), High = (0.95 - 0.62 * front) * (0.8 + 0.4 * rnd(i, 6)), Fly = 1.6 + 2.2 * rnd(i, 7) })
	end
	for i = 1, if FXKit.T.godray then 5 else 0 do
		local h, foot = part("Shaft", V(0.2, 0.2, 0.2), WHITE), slabs[2 * i].Foot * 0.72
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
		return sod(0.4 + 0.75 * rnd(i, 1), i)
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

	local moved, at = {}, {}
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
		n.Whirl, n.Turn = 0.25 * E(t, SPARK, SPARK + 0.12) + 0.75 * O(t, SPARK + 0.05, q.Name), clock * 2 -- it has grown to the ring when the level is stamped
		n.Draw(clock)
		local dug = t < BREAK - 0.06 -- the hole goes with the lens
		hole.Transparency = if dug then 0 else 1
		-- the lawn: up with a jerk, a little of it falls back; the gate's landing shakes it, and it settles round its foot
		local shut = 1 - E(t, SEAT - 0.2, SEAT + 0.5)
		bed.CFrame = f.S * CFrame.new(flat - V(0, if dug then 9 else 0.5 * (1 - O(t, BREAK - 0.06, BREAK + 0.1)), 0))
		for i, l in slabs do
			local x = t - BREAK - l.Late
			local up = if x < 0 then -4 else l.High * (1.15 - 0.4 * E(t, SEAT, SEAT + 0.5)) * O(x, 0, 0.1) + l.Fly * bump(x, 0, 0.16, 0.4) + 0.5 * bump(t, SEAT, 0.05, 0.2)
			local lean = l.Lean * (O(x, 0, 0.14) + 0.7 * bump(x, 0, 0.16, 0.45) - 0.35 * E(t, SEAT, SEAT + 0.5))
			at[i], moved[i] = f.S * CFrame.new(l.Foot + V(0, up, 0)) * l.Face * CFrame.Angles(lean, 0, 0) * CFrame.new(l.Mid), l.Part
		end
		workspace:BulkMoveTo(moved, at, Enum.BulkMoveMode.FireCFrameChanged)
		for i, b in rays do
			b.Transparency = NumberSequence.new(1 - 0.75 * E(t, BREAK, BREAK + 0.08) * shut * (0.7 + 0.3 * math.sin(clock * 5 + i)), 1)
		end
		below.Brightness = if dug then 1.6 + 0.5 * math.sin(clock * 9) + 2 * E(t, CRACK, BREAK) else 0.8 * (1 - E(t, BREAK + 0.3, LIFT)) -- (more of it bleaches the dust of the break)
		rubble(t)
		-- him: over the hole; then on its top, all the way up
		if dug then
			return CFrame.new(0, stand + RIM * DEEP + 0.05 * math.sin(clock * 40) * E(t, CRACK, CRACK + 0.1), 1.5), true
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
	local q = { Length = 5.85, Light = evening, Name = 4.76 }
	local function come(l, size, x, at) -- he lets it fall: small at his face, tumbling, and it hits the lens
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
	local function on(t) -- the top of its keystone, wherever that is now
		local g = if t < BURST then m else n
		return CFrame.new(0, g.Up, 0) * g.Lean * CFrame.new(0, g.Crown, 0)
	end

	q.Words = { { At = q.Name, Text = "LEVEL " .. math.min(f.Levels.WingSize, f.Levels.TopSpeed, f.Levels.Glide), Paint = STAT.Grow.Grad, Place = { 0.5, 0.72 }, Size = { 0.62, 0.17 }, Come = come } }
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

	-- its old feathers and clouds, thrown off
	local husk, from = {}, {}
	m.Up = 0.5
	m.Draw(0)
	for _, p in m.Parts do
		if string.find(p.Name, "Quill") or string.find(p.Name, "Plinth") then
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
		return sod(0.3 + 0.6 * rnd(i, 1), i)
	end, function(i, t)
		local at, a, s = if i <= 12 then BURST else LAND, i * 2.4, if i % 2 == 0 then 1 else -1
		return thrown(t, at + 0.03 * rnd(i, 4), V(s * n.Wide / 2 + math.cos(a) * 2, 0, math.sin(a) * 2 - 1), V(s * (4 + 11 * rnd(i, 5)), 16 + 13 * rnd(i, 6), math.sin(a) * (4 + 7 * rnd(i, 7)) - 1), V(5 * rnd(i, 8), 3, 4 * rnd(i, 2)), 0.5, 1.5)
	end, 2.6, 2)

	q.Cues = {
		{ At = 0, Sfx = "CueCalm", Opts = { For = WAKE, Volume = 0.7 } }, { At = 0, Sfx = "GlideWind", Opts = { Volume = 0.3, For = STIR } }, -- it breathes
		{ At = 0.1, Sfx = "SighOut" },
		{ At = EAR, Sfx = "FeatherFlutter", Opts = { Volume = 0.5, Pitch = 1.3 } },
		{ At = STIR, Sfx = "FeatherFlutter", Opts = { Volume = 0.6, Pitch = 0.9 }, Shake = { 0.6, 0.35 } },
		{ At = WAKE + 0.04, Sfx = "WhooshLow", Opts = { Volume = 0.6, Pitch = 0.9 } },
		{ At = WAKE + 0.16, Sfx = "WingUnfurl", Opts = { Volume = 0.6, Pitch = 0.9 } },
		{ At = SHAKE, Sfx = "FeatherFlutter", Opts = { Volume = 0.8, Pitch = 0.8 }, Shake = { 0.8, 0.5 } },
		{ At = BURST, Sfx = "HitBoom" }, { At = BURST, Sfx = "CueHero", Opts = { Volume = 0.85 } }, { At = BURST + 0.02, Sfx = "HitMagic", Opts = { Volume = 0.8 } },
		{ At = BURST, Shake = { 1.6, 0.8 }, Do = function()
			light({ ClockTime = 17.8, Brightness = 2.6, ExposureCompensation = 0.1, OutdoorAmbient = C(214, 178, 150), Ambient = C(120, 96, 110), AtmosphereDecay = C(255, 186, 110) }, 0.05)
			FlightFilm.Emit("WfBurst", f.S * CFrame.new(0, 7, 1), C(255, 210, 110))
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, 0) * CFrame.Angles(0, math.pi, 0))
		end },
		{ At = BURST + 0.3, Do = function() light(evening, 0.4) end },
		{ At = BURST + 0.2, Sfx = "WingUnfurl", Opts = { Volume = 1, Pitch = 0.7 } },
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
			m.Whirl, m.Turn = math.max(E(t, WAKE + 0.02, WAKE + 0.14) - bump(t, WAKE + 0.24, 0.05, 0.06), 0.03), clock * 3 -- never quite gone: its picture loads only while it is drawn
			m.Heat, m.Lamp, m.Open = 0.8 * E(t, WAKE, WAKE + 0.2), 0.8 * E(t, WAKE, WAKE + 0.2), 0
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
		n.Ears[-1], n.Ears[1] = 0.3 * glad, 0.3 * glad
		n.Whirl, n.Turn, n.Open = E(t, BURST, BURST + 0.2), clock * 3, 0
		n.Heat, n.Lamp = 0.4 + 0.6 * dying(t, BURST, 3), if t < BURST then 0 else 0.4 + 0.9 * dying(t, BURST, 3)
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
local function lawn()
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local props = assets and assets:FindFirstChild("Props")
	return props and props:FindFirstChild("WorkshopGround")
end
function WorkshopFilm.Load(k)
	if not loaded.Lawn and TR.Stages[k + 1] then
		loaded.Lawn = true
		task.spawn(pcall, ContentProvider.PreloadAsync, ContentProvider, { lawn() })
	end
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

-- A mesh and its picture come up only once they are drawn, however well they are loaded: until then the first pictures show grey models, or none. So
-- before a film in which the pen grows, one small copy of all it brings (the lawn's pieces, both gates) is drawn at the lower edge of the screen, where the
-- film's bar lies, and stays until the film is over. Waits until they have been drawn; look = the one the pen shows, grow = the next one
local dots, dotsStep = nil, nil
local function cool()
	if dots then
		dotsStep:Disconnect()
		dots:Destroy()
		dots, dotsStep = nil, nil
	end
end
function WorkshopFilm.Warm(look, grow)
	cool()
	if not grow then
		return
	end
	local list, from, there = {}, {}, false
	for _, src in { lawn() or false, propOf(look) or false, propOf(grow) or false } do
		if src then
			table.insert(from, src)
		end
	end
	task.spawn(function()
		pcall(ContentProvider.PreloadAsync, ContentProvider, from)
		there = true
	end)
	local since = os.clock()
	while not there and os.clock() - since < 1.5 do -- a slow line does not hold him up for longer
		task.wait()
	end
	local room = Instance.new("Folder")
	room.Name, room.Parent = "WorkshopDots", workspace
	for _, src in from do
		for _, p in src:GetChildren() do
			if p:IsA("BasePart") then
				local c = still(p:Clone())
				c:ClearAllChildren()
				c.CastShadow, c.Transparency = false, 0
				c.Size *= 0.03 / p.Size.Magnitude
				c.Parent = room
				table.insert(list, c)
			end
		end
	end
	dots = room
	dotsStep = RunService.RenderStepped:Connect(function()
		local cam = workspace.CurrentCamera
		local v = cam.ViewportSize
		for i, c in list do
			local ray = cam:ViewportPointToRay(v.X * (0.3 + 0.4 * i / #list), v.Y * 0.988)
			c.CFrame = CFrame.new(ray.Origin + ray.Direction * 2)
		end
	end)
	task.wait(0.35)
	task.delay(12, function() -- no film came of it
		if dots == room then
			cool()
		end
	end)
end

-- the Workshop in look k in its pieces, for the way into the training (Flight/PenStations): its wings beat as he comes. nil until they are loaded
function WorkshopFilm.Gate(k, S, into)
	return if loaded[k] then pieces(k, S, into) else nil
end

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
	local scale = WorkshopConfig.Value("WingSize", math.min(o.Levels.WingSize, WorkshopConfig.Cap(tier))).Scale or 1
	local f = { S = S, Calm = calm, Tier = tier, Levels = o.Levels, Scale = scale, Stand = stand, At = CFrame.new(0, stand, 1.4), Color = STAT.Grow.Color, Film = { T = 0 } }
	f.Wide = math.clamp(spanOf(tier) * scale / 12.5, 1, 1.5) -- the lens stands farther off for bigger wings
	-- the lenses that lie out on the plaza stand on his left (-1), but the gift stand is right there before pen 7: all moves away from it
	local gift = S:PointToObjectSpace(WorldConfig.Hub.DailyChest)
	f.Side = if math.abs(gift.X) < 12 and gift.Z > -45 then 1 else -1
	local room = Instance.new("Folder") -- all the film builds is in it and goes with it
	room.Name, room.Parent = "Workshop", FlightFilm.Room()
	set, lens, lensShot, star = room, V(0, 500, 0), 0, V(0, stand, 1.4)
	f.m = pieces(o.Look, S)
	f.n = if grow then pieces(grow, S) else nil
	effects()
	FlightFilm.GroundRing("WfRing", if grow then 9 else 6)

	local way = lp:GetAttribute("QAFilmWay") -- 1 or 2 picks a growth film for a test
	way = if not grow then "Set" elseif way == 1 or way == 2 then "Grow" .. way else "Grow" .. 1 + grow % 2
	local b = FILM[way](f)
	table.insert(b.Cues, { At = b.Length - 0.5, Do = function() light({}, 0.6) end })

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

	local labels = {} -- the words that have come: { Label, Size, Said (for how many seconds it has been there) }
	local begun = false
	local lawn, before = false, workspace.CurrentCamera.CFrame
	local running = FlightFilm.Play({
		Name = "Workshop" .. way,
		Mode = "Default", Hold = true, Still = true, NoSigns = true, Alone = true, Busy = "Workshop",
		Skip = b.Length - 0.9,
		Film = { Pace = if grow then 1.06 else 1, Space = S, Length = b.Length, Shots = if calm then b.Still else b.Shots, Slow = b.Slow, Cues = b.Cues },
		Step = function(fl, dt)
			local t = fl.T
			f.Film.T = t
			if not begun then
				begun = true
				light(b.Light, 0)
			end
			for i, w in b.Words do
				if not labels[i] and t >= w.At then
					local l, k = words(w.Text, w.Place, w.Size, w.Paint)
					labels[i] = { Label = l, Size = k, Said = 0 }
				end
				local l = labels[i]
				if l and not calm then
					w.Come(l.Label, l.Size, l.Said, w.Place)
					l.Said += dt -- the words keep their own time: a slow beat does not hold them
				end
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
			f.At, lawn = b.Step(t, t)
			star = f.At.Position
			root.CFrame = S * f.At
			root.AssemblyLinearVelocity, root.AssemblyAngularVelocity = ZERO, ZERO
			for _, w in b.Wings do
				if t >= w[1] then
					State.CineWings = w[2]
				end
			end
			if b.NoWings then -- looked up anew: the server puts the grown pair on when it likes
				out(wingsOf(char), true)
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
			local pose
			pose, shift.RootMove = poseAt(b.Pose, T, rig, calm)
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
			for _, l in labels do
				if l.Label.Parent then -- they share one screen: with the first it is gone
					l.Label.Parent:Destroy()
				end
			end
			room:Destroy()
			cool()
			if o.Done then
				o.Done(why)
			end
		end,
	})
	if not running then
		room:Destroy()
		cool()
		back()
		return nil
	end
	return running
end

return WorkshopFilm
