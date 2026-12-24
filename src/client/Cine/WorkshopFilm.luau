--!nocheck
-- Cine/WorkshopFilm (2026-12-21, docs/FILM_PLAN.md row 7): a Workshop upgrade as a short action film at the player's own
-- Workshop, with the whole hub as the set. The Workshop is a gate of wind: a ring of stones with two great wings on its shoulders
-- (2026-12-23, owner: "The models for the training still arent the best, try and rework them"). The whirl that fills it in the hub
-- is drawn out to a string of bright wind across the ring. The look the pen shows (Start, Halfway, Maxed) comes apart into its
-- pieces (tools/art/hub_portal.py) and works on the player, whom the wind holds up in the ring.
--   Wing Size   the gate's wings beat, every beat drinks some daylight and sends it down the string into him; dark, silence;
--               his wings burst open as giants of light, as wide as the pen, and come down to the size he won
--   Top Speed   the wind sets him on the string, which is drawn back like a bow's, notch by notch, and shoots him: past the lens, a
--               burning line round the launch pad, back over the lens and feet first onto the string, which catches him
--   Glide       gravity lets go: lawn, stones, feathers and the gate itself float apart, he drifts off with them; stillness; then
--               everything lands at once and only he still glides
--   Growth      a buy that takes the pen to its next look: the lawn cracks with light, the old gate sinks, the new one breaks out of
--               the ground, opens its wings, and the camera climbs with it; he leaps up into its wind
-- The sky over the hills plays along in each (weather): banks of cloud torn open into a pair of wings, streaks that run with
-- him, isles that float up and fall, a wheel of cloud whose eye opens.
-- WorkshopFilm.Play({ Stat, Level, Look, Grow, Short, Plot, Done }): Look and Grow = numbers of WorldConfig.Train.Stages (Grow: the
-- look it grows to, or nil), Short = the short cut (a level after the first). Cine/WorkshopBeat decides and calls it through
-- FlightFilm.Run. Everything that moves is worked out from the film's own second (film.T), so slow motion slows all of it and
-- a skip lands in the right state. Space: the middle of the Workshop's mat on the floor, -Z = the plaza, +X = his right hand.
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
-- over the string on his wings: fast up, a moment on top, down on the other side; he crosses between u = x0 and x1
local function over(u, a, b, top, x0, x1)
	local y = if u < 0.45 then a.Y + (top - a.Y) * O(u, 0, 0.45) else top + (b.Y - top) * I(u, 0.45, 1)
	local x = E(u, x0, x1)
	return V(a.X + (b.X - a.X) * x, y, a.Z + (b.Z - a.Z) * x)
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
	-- held up by the wind: easy in it, and with his eyes on the sky
	wfHang = P({ Root = V(-7, 0, 0), Waist = V(5, 0, 0), Neck = V(9, 0, 0), LArm = V(18, 0, -50), RArm = V(10, 0, 55), LElbow = V(28, 0, 0), RElbow = V(20, 0, 0), LLeg = V(-6, 0, -7), RLeg = V(10, 0, 7), LKnee = V(-20, 0, 0), RKnee = V(-42, 0, 0) }),
	wfLookUp = P({ Root = V(-8, 0, 0), Waist = V(9, 0, 0), Neck = V(34, 0, 0), LArm = V(8, 0, -58), RArm = V(20, 0, 50), LElbow = V(20, 0, 0), RElbow = V(32, 0, 0), LLeg = V(-7, 0, -6), RLeg = V(-2, 0, 6), LKnee = V(-17, 0, 0), RKnee = V(-31, 0, 0) }),
	-- balled up in the wind: the held breath of Wing Size, and the burst that throws him open
	wfCurl = P({ Root = V(-14, 0, 0), Waist = V(-18, 0, 0), Neck = V(-20, 0, 0), LArm = V(62, -6, 24), RArm = V(62, 6, -24), LElbow = V(92, 0, 0), RElbow = V(92, 0, 0), LLeg = V(74, 0, -5), RLeg = V(64, 0, 5), LKnee = V(-100, 0, 0), RKnee = V(-92, 0, 0) }),
	wfArch = P({ Root = V(6, 0, 0), Waist = V(20, 0, 0), Neck = V(30, 0, 0), LArm = V(18, 0, -112), RArm = V(18, 0, 112), LElbow = V(8, 0, 0), RElbow = V(8, 0, 0), LLeg = V(-26, 0, -16), RLeg = V(-14, 0, 18), LKnee = V(-30, 0, 0), RKnee = V(-46, 0, 0) }),
	-- the wind lets him drop, the landing, and up with the chest out
	wfDrop = P({ Root = V(10, 0, 0), Waist = V(6, 0, 0), Neck = V(-10, 0, 0), LArm = V(92, 0, -66), RArm = V(80, 0, 74), LElbow = V(24, 0, 0), RElbow = V(20, 0, 0), LLeg = V(48, 0, -8), RLeg = V(26, 0, 8), LKnee = V(-34, 0, 0), RKnee = V(-52, 0, 0) }),
	wfLand = P({ Root = V(-20, 0, 0), RootDrop = V(0.44, 0, 0), Waist = V(-22, 0, 0), Neck = V(28, 0, 0), LArm = V(-46, 0, -46), RArm = V(52, 0, -6), LElbow = V(14, 0, 0), RElbow = V(16, 0, 0), LLeg = V(88, 0, -12), RLeg = V(20, 0, 12), LKnee = V(-94, 0, 0), RKnee = V(-98, 0, 0) }),
	wfProud = P({ Waist = V(9, 0, 0), Neck = V(10, 0, 0), LArm = V(-12, 0, -34), RArm = V(-12, 0, 34), LElbow = V(26, 0, 0), RElbow = V(26, 0, 0), LLeg = V(3, 0, -8), RLeg = V(-3, 0, 8), LKnee = V(-4, 0, 0), RKnee = V(-4, 0, 0) }),
	-- what he does with what he won: a look along his new wing, a hand out for the last feather
	wfAdmire = P({ Waist = V(7, 7, 0), Neck = V(12, 50, 0), LArm = V(4, 0, -64), RArm = V(-14, 0, 26), LElbow = V(22, 0, 0), RElbow = V(34, 0, 0), LLeg = V(3, 0, -8), RLeg = V(-3, 0, 8), LKnee = V(-4, 0, 0), RKnee = V(-4, 0, 0) }),
	wfPalm = P({ Waist = V(6, 12, 0), Neck = V(22, 26, 0), LArm = V(62, 0, -30), RArm = V(-12, 0, 26), LElbow = V(32, 0, 0), RElbow = V(28, 0, 0), LLeg = V(3, 0, -8), RLeg = V(-3, 0, 8), LKnee = V(-4, 0, 0), RKnee = V(-4, 0, 0) }),
	-- his feet on the string that is drawn back under him, an arrow on a bow; the throw; tumbling back; the string catching his feet
	wfDraw = P({ Waist = V(6, 0, 0), Neck = V(42, 0, 0), LArm = V(-34, 0, -26), RArm = V(-34, 0, 26), LElbow = V(16, 0, 0), RElbow = V(16, 0, 0), LLeg = V(12, 0, -5), RLeg = V(20, 0, 5), LKnee = V(-22, 0, 0), RKnee = V(-36, 0, 0) }),
	wfThrow = P({ Waist = V(8, 0, 0), Neck = V(44, 0, 0), LArm = V(168, 0, -10), RArm = V(168, 0, 10), LElbow = V(6, 0, 0), RElbow = V(6, 0, 0), LLeg = V(-10, 0, -4), RLeg = V(-22, 0, 4), LKnee = V(-8, 0, 0), RKnee = V(-26, 0, 0) }),
	wfDart = P({ Waist = V(8, 0, 0), Neck = V(46, 0, 0), LArm = V(-22, 0, -14), RArm = V(-22, 0, 14), LElbow = V(8, 0, 0), RElbow = V(8, 0, 0), LLeg = V(-6, 0, -4), RLeg = V(-12, 0, 4), LKnee = V(-8, 0, 0), RKnee = V(-18, 0, 0) }),
	wfCatch = P({ Root = V(-24, 0, 0), RootDrop = V(0.5, 0, 0), Waist = V(-18, 0, 0), Neck = V(26, 0, 0), LArm = V(30, 0, -82), RArm = V(30, 0, 82), LElbow = V(16, 0, 0), RElbow = V(16, 0, 0), LLeg = V(92, 0, -14), RLeg = V(84, 0, 14), LKnee = V(-118, 0, 0), RKnee = V(-110, 0, 0) }),
	-- his weight leaves him and his legs drift up; free and floating; the soft landing
	wfDrift = P({ Waist = V(12, 0, 0), Neck = V(38, 0, 0), LArm = V(40, 0, -74), RArm = V(26, 0, 86), LElbow = V(26, 0, 0), RElbow = V(18, 0, 0), LLeg = V(-16, 0, -10), RLeg = V(6, 0, 12), LKnee = V(-24, 0, 0), RKnee = V(-46, 0, 0) }),
	wfFloat = P({ Waist = V(8, 0, 0), Neck = V(16, 0, 0), LArm = V(26, 0, -92), RArm = V(18, 0, 96), LElbow = V(24, 0, 0), RElbow = V(18, 0, 0), LLeg = V(26, 0, -14), RLeg = V(-12, 0, 12), LKnee = V(-52, 0, 0), RKnee = V(-26, 0, 0) }),
	wfGlide = P({ Waist = V(10, 0, 0), Neck = V(38, 0, 0), LArm = V(8, 0, -88), RArm = V(8, 0, 88), LElbow = V(8, 0, 0), RElbow = V(8, 0, 0), LLeg = V(-8, 0, -6), RLeg = V(-14, 0, 6), LKnee = V(-12, 0, 0), RKnee = V(-24, 0, 0) }),
	wfTouch = P({ Root = V(-6, 0, 0), RootDrop = V(0.16, 0, 0), Waist = V(-6, 0, 0), Neck = V(8, 0, 0), LArm = V(10, 0, -72), RArm = V(10, 0, 72), LElbow = V(14, 0, 0), RElbow = V(14, 0, 0), LLeg = V(46, 0, -8), RLeg = V(20, 0, 8), LKnee = V(-60, 0, 0), RKnee = V(-44, 0, 0) }),
	-- the growth: staggering back with his hands out before him, the leap (an arm at the brow read as a salute)
	wfStagger = P({ Root = V(12, 0, 0), RootDrop = V(0.1, 0, 0), Waist = V(4, 14, 0), Neck = V(4, -10, 0), LArm = V(66, 0, -52), RArm = V(40, 0, 66), LElbow = V(34, 0, 0), RElbow = V(24, 0, 0), LLeg = V(34, 0, -8), RLeg = V(-22, 0, 8), LKnee = V(-20, 0, 0), RKnee = V(-40, 0, 0) }),
	wfStagger2 = P({ Root = V(14, 0, 0), RootDrop = V(0.1, 0, 0), Waist = V(4, 20, 0), Neck = V(4, -14, 0), LArm = V(30, 0, -78), RArm = V(68, 0, 50), LElbow = V(22, 0, 0), RElbow = V(36, 0, 0), LLeg = V(-24, 0, -8), RLeg = V(38, 0, 8), LKnee = V(-42, 0, 0), RKnee = V(-18, 0, 0) }),
	wfRun = P({ Root = V(-14, 0, 0), RootDrop = V(0.06, 0, 0), Waist = V(-6, 8, 0), Neck = V(20, -6, 0), LArm = V(-48, 0, -10), RArm = V(56, 0, 10), LElbow = V(80, 0, 0), RElbow = V(80, 0, 0), LLeg = V(62, 0, -4), RLeg = V(-34, 0, 4), LKnee = V(-62, 0, 0), RKnee = V(-58, 0, 0) }),
	wfRun2 = P({ Root = V(-14, 0, 0), RootDrop = V(0.06, 0, 0), Waist = V(-6, -8, 0), Neck = V(20, 6, 0), LArm = V(56, 0, -10), RArm = V(-48, 0, 10), LElbow = V(80, 0, 0), RElbow = V(80, 0, 0), LLeg = V(-34, 0, -4), RLeg = V(62, 0, 4), LKnee = V(-58, 0, 0), RKnee = V(-62, 0, 0) }),
	wfAwe = P({ Waist = V(8, 0, 0), Neck = V(24, 0, 0), LArm = V(16, 0, -34), RArm = V(16, 0, 34), LElbow = V(34, 0, 0), RElbow = V(34, 0, 0), LLeg = V(6, 0, -8), RLeg = V(-6, 0, 8), LKnee = V(-8, 0, 0), RKnee = V(-8, 0, 0) }),
	wfCoil = P({ Root = V(-22, 0, 0), RootDrop = V(0.42, 0, 0), Waist = V(-22, 0, 0), Neck = V(40, 0, 0), LArm = V(-58, 0, -22), RArm = V(-58, 0, 22), LElbow = V(16, 0, 0), RElbow = V(16, 0, 0), LLeg = V(78, 0, -8), RLeg = V(70, 0, 8), LKnee = V(-104, 0, 0), RKnee = V(-98, 0, 0) }),
	wfLeap = P({ Waist = V(10, 0, 0), Neck = V(30, 0, 0), LArm = V(166, 0, -12), RArm = V(166, 0, 12), LElbow = V(8, 0, 0), RElbow = V(8, 0, 0), LLeg = V(16, 0, -6), RLeg = V(-24, 0, 6), LKnee = V(-52, 0, 0), RKnee = V(-30, 0, 0) }),
}
POSE.wfCaught = table.clone(POSE.wfPalm) -- and there it is
POSE.wfCaught.Neck = V(3, 37, 0) * D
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
--   Up (studs the ring stands over its place), Lean (radians the wings tip toward the pen), Splay (apart), Beat (radians they swing round
--   their joints on the ring: + toward the plaza), Fan (their great feathers: 0 folded up, 1 as built), Bend (how far the string's middle is
--   pulled), Open (how much of the string is there, from the ring in), Loose (0..1: its stones and wings float apart), Free (the same for the
--   string), Jolt (studs of shaking), Heat (0..1: the string and the light round the opening toward the stat's own light), Pulse (a knot of
--   light on the string: 1 at the ring .. 0 in the middle), Lamp (the light at the string), Whirl (how wide the wind fills the ring: 1 as
--   it does in the hub, 0 not at all), Turn (radians the whirl has turned)
local function pieces(k, S, color, into)
	local src, stage = propOf(k), TR.Stages[k]
	local prefix = #stage.Look + 5
	local ring, joint, low = src:GetAttribute("Ring"), src:GetAttribute("Hinge"), src:GetAttribute("LowHinge")
	local m = { Bar = stage.Bar, Up = 0, Lean = 0, Splay = 0, Beat = 0, Fan = 1, Bend = ZERO, Open = 1, Loose = 0, Free = 0, Jolt = 0, Heat = 0, Pulse = nil, Lamp = 0, Whirl = 0, Turn = 0, Hidden = false }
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
	m.Wide, m.Top, m.Rest = joint.X * 2, ring.X + src:GetAttribute("Outer"), stage.Bar - SAG + THICK / 2 -- Rest: the top of the string's middle while nothing pulls it
	m.High, m.Reach = 0, 0 -- how high and how far to each side its feathers go: he flies round them, not through them
	for i, p in src:GetChildren() do
		if p:IsA("BasePart") then
			local name = string.sub(p.Name, prefix)
			m.High, m.Reach = math.max(m.High, p.Position.Y + p.Size.Y / 2), math.max(m.Reach, math.abs(p.Position.X) + p.Size.X / 2)
			local left, kind = string.match(name, "^([LR])(%u%a+)")
			local side = if left == "R" then 1 elseif left == "L" then -1 else 0
			local at = if kind == "Low" then low elseif kind == "Cap" or kind == "Quill" then joint else Vector2.zero
			local piece = add(still(p:Clone()), { Kind = kind or string.match(name, "^%a+") or "Mat", Side = side, Rest = p.CFrame * CFrame.new(-side * at.X, -at.Y, 0), Id = i })
			if kind == "Quill" then
				piece.Root = V(side * p:GetAttribute("RootX"), p:GetAttribute("RootY"), 0)
				piece.Fold = side * math.rad(90 - p:GetAttribute("Turn"))
			elseif piece.Kind == "Stone" then
				piece.Out = V(p.Position.X, p.Position.Y - ring.X, 0).Unit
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
		local mat, body = CFrame.new(shake * 0.4 + V(0, math.min(m.Up, 0), 0)), CFrame.new(V(0, m.Up, 0) + shake)
		local hot = glow:Lerp(hottest, math.clamp(m.Heat, 0, 1))
		for _, s in { -1, 1 } do
			local swing = CFrame.Angles(m.Lean, 0, -s * m.Splay) * CFrame.Angles(0, s * m.Beat, 0)
			base[s] = drift(body * CFrame.new(s * joint.X, joint.Y, 0) * swing, 7 + s, m.Loose, s)
			under[s] = low and drift(body * CFrame.new(s * low.X, low.Y, 0) * swing, 11 + s, m.Loose, s)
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
			local heat = m.Heat + (if m.Pulse then 1.3 * math.exp(-((w - m.Pulse) / 0.17) ^ 2) else 0)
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

local DRAG = 2.6 -- the air's hold on a loose feather
local function tilt(i, k, s, rock, air) -- how it leans: whirled about in the burst, rocking down, level on the lawn
	local whirl = 18 * (rnd(i, k) - 0.5)
	local level = math.pi * math.round(whirl / DRAG / math.pi)
	return level + (whirl * s + rock - level) * air
end
-- a feather blown out at second t0: shoots off, slows in the air, rocks down and lies flat on the lawn
local function blown(i, t, t0, from, speed, life)
	local x = t - t0
	if x < 0 or x > life then
		return nil
	end
	local s = (1 - math.exp(-DRAG * x)) / DRAG
	local y = math.max(from.Y + speed.Y * s - 1.5 * x * math.min(x, 1.4), 0.12)
	local air = math.clamp((y - 0.12) / 1.5, 0, 1) -- 0 once it is down: it stops rocking and lies level
	local sway = math.min(x, 1) * air
	return CFrame.new(from.X + speed.X * s + 0.9 * math.sin(x * 2.3 + i) * sway, y, from.Z + speed.Z * s + 0.7 * math.cos(x * 1.9 + i * 2) * sway)
		* CFrame.Angles(tilt(i, 7, s, 0.5 * math.sin(x * 2.1 + i), air), i * 2.4 + 0.8 * math.min(x, math.max(from.Y + speed.Y / DRAG, 0) / 2.1), tilt(i, 8, s, 0.6 * math.cos(x * 1.7 + i), air))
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
	local span = 1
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
		end
	end
	table.sort(list, function(a, b) -- an inner part before the outer one that hangs on it, then what sits on them, then the glowing strips
		return a.Rank < b.Rank
	end)
	local W = { Span = span }
	local seen = nil
	function W.Set(at, size, open, shown, beat, shine)
		h.Enabled, h.OutlineTransparency = shown, 0.6 - 0.6 * shine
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
		end
		workspace:BulkMoveTo(parts, now, Enum.BulkMoveMode.FireCFrameChanged)
	end
	return W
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

-- one thing at a time, in the title's letters: the stat with its new level, then the number it won
local function words(name, text, at, size, grad)
	local g = UITheme.screenGui(lp:FindFirstChildOfClass("PlayerGui"), "WorkshopWords", 60)
	local l = UITheme.label(g, { Name = name, Text = text, Size = size, Position = at, ZIndex = 5, Stroke = 0.14, Glint = true })
	UITheme.gradText(l, grad)
	UITheme.pop(l, 1.9, 0.28)
	return g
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
	Fx("WfHit", FXKit.layers(hit(9)))
	Fx("WfBurst", FXKit.layers(streaks(26, 90), feathers(26, 62), Rc.twinkles(14), Rc.embers(20, 46))).part.Size = V(12, 8, 2)
	Fx("WfFeathers", FXKit.layers(feathers(14, 20))).part.Size = V(14, 5, 4)
	Fx("WfSettle", FXKit.layers(Rc.twinkles(12), feathers(8, 9))).part.Size = V(15, 7, 3)
	Fx("WfDust", FXKit.layers(ground(Rc.smoke(10, 4), SOIL), ground(Rc.cubes(12, 26, 0.5), grass)))
	Fx("WfWake", FXKit.layers(ground(Rc.smoke(3, 3), SOIL), if T.petal then { n = 3, spec = { tex = T.petal, life = NumberRange.new(0.8, 1.5), size = FXKit.seq({ 0.7, 0.4 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.7), speed = NumberRange.new(9, 22), drag = 1.6, accel = V(0, -8, 0), spin = NumberRange.new(-240, 240), light = 0.1, influence = 0.8, color = ColorSequence.new(C(255, 196, 226)) } } else nil))
	Fx("WfLift", FXKit.layers(if T.petal then { n = 14, spec = { tex = T.petal, life = NumberRange.new(2.4, 3.6), size = FXKit.seq({ 0.3, 0.42, 0.3 }, 0.3), alpha = FXKit.fade(0.05, 0.12, 0.8), speed = NumberRange.new(0.6, 2.4), accel = V(0, 1.2, 0), spin = NumberRange.new(-50, 50), light = 0, influence = 0.5,
		shape = Enum.ParticleEmitterShape.Box, color = ColorSequence.new(C(255, 156, 214)) } } else nil, if T.twinkle then { n = 10, tint = "hot", spec = { tex = T.twinkle, book = "loop", life = NumberRange.new(1.8, 2.8), size = FXKit.seq({ 0.15, 0.5, 0.15 }, 0.3), alpha = FXKit.fade(0.05, 0.2, 0.7), speed = NumberRange.new(0.5, 2), accel = V(0, 1.4, 0),
		shape = Enum.ParticleEmitterShape.Box } } else nil)).part.Size = V(30, 1, 26)
	Fx("WfBreak", FXKit.layers(hit(8), ground(Rc.smoke(14, 5.4), SOIL), ground(Rc.cubes(22, 54, 0.8), soil), Rc.embers(26, 50), streaks(16, 70, Vector2.new(40, 40))))
end

-- dust off the lawn, but none round the lens: a single puff there fogs the whole picture
local function puff(name, cf, scale)
	if (cf.Position - workspace.CurrentCamera.CFrame.Position).Magnitude > 13 then
		FlightFilm.Emit(name, cf, nil, scale)
	end
end

------------------------------------------------------------------------------------------------ the films
-- each: fn(f) -> { Length, Shots, Still (Reduced Motion's shots), Slow, Cues, Pose (list), Step(t) -> root CFrame in S, does he stand on
-- the ground }. f = { S, m (the gate in pieces), n (the grown one), Stand, Hang, Short, Calm, Color, Say(which) }

local FILM = {}

local UNDER = 2.5 -- studs his middle is under the string while the wind holds him: his head just clears it
local function bob(clock) -- the wind he hangs in is never quite still
	return if FlightFilm.State.Settings.ReducedMotion == true then ZERO else V(0.09 * math.sin(clock * 1.7), 0.16 * math.sin(clock * 2.6), 0)
end

FILM.WingSize = function(f)
	local m, B, hang, stand = f.m, f.m.Bar, f.Hang, f.Stand
	local face = hang + 1.55
	local T = if f.Short then { Blow = { 0.16 }, Dim = 0.3, Hold = 0.36, Burst = 0.62, Flap = 1.02, Go = 1.05, Land = 1.62, Rise = 1.76, Name = 0.74, Won = 1.84, End = 2.6 }
		else { Blow = { 1.86, 2.26, 2.62 }, Dim = 2.9, Hold = 4.06, Burst = 4.91, Flap = 5.54, Go = 5.58, Land = 6.34, Rise = 6.56, Name = 5.16, Won = 6.86, End = 7.96 }
	local rays, shine = lightWings(f.Tier, f.Color), shiner(f.Tier, f.Color)
	local big = if rays then 40 / rays.Span else 1
	local down = V(0, stand, -6.4) -- where he lands
	local own = WingsConfig.List[f.Tier].Colors
	-- real light for his wings: a flat fill alone makes paper of them, light from one side shows every feather. It comes from behind while
	-- the lens is behind him, from his back in the held breath, and from the lawn before him when they stand open
	local torch = part("Torch", V(0.2, 0.2, 0.2), WHITE)
	torch.Transparency, torch.Parent = 1, set
	local beam = Instance.new("SpotLight")
	beam.Color, beam.Range, beam.Shadows, beam.Brightness = own.Trail:Lerp(WHITE, 0.7), 50, false, 0
	beam.Parent = torch
	local pale = own.Primary.R * 0.21 + own.Primary.G * 0.72 + own.Primary.B * 0.07
	local dim = 1 - 0.8 * math.clamp((pale - 0.6) / 0.38, 0, 1) -- pale wings shine in plain daylight already: the full light bleaches them
	local plumes = flock(f.S, if f.Calm then 0 else 18, function(i) -- feathers of his own wings, some of them gold
		return plume(0.55 + 0.35 * rnd(i, 9), if i % 3 == 0 then GOLD elseif i % 3 == 1 then own.Primary:Lerp(WHITE, 0.2) else own.Secondary:Lerp(WHITE, 0.2))
	end, function(i, t) -- out of the burst, some of them right past the lens
		local a = (i / 18 + 0.04 * rnd(i, 1)) * 2 * math.pi
		local near = i % 3 == 0
		return blown(i, t, T.Burst + 0.02 * rnd(i, 2), V(2.8 * math.cos(a), hang + 1.4 + 1.6 * math.sin(a), 0.9), if near then V((rnd(i, 3) - 0.5) * 26, 5 + 12 * rnd(i, 4), -64 - 16 * rnd(i, 5)) else V(math.cos(a) * 34, 16 + 26 * math.sin(a), -10 - 40 * rnd(i, 6)), 3.2)
	end, 1.8, 1.2)
	local torn = flock(f.S, if f.Calm then 0 else 14, function(i) -- and the lawn under them comes up in clods
		return sod(0.9 + rnd(i, 11) ^ 2, i % 3 == 0)
	end, function(i, t)
		local a = (i + 0.6 * rnd(i, 12)) / 14 * 2 * math.pi
		local way = V(math.cos(a), 0, math.sin(a))
		return thrown(t, T.Burst + 0.03 * rnd(i, 13), way * (4.2 + 2.4 * rnd(i, 14)) + V(0, -0.7, -1), way * (9 + 12 * rnd(i, 15)) + V(0, 15 + 13 * rnd(i, 16), 0), V(3 * rnd(i, 17), 2, -3 * rnd(i, 18)), 0.7, 2)
	end, 5, 1.6)
	-- the sky: with every blow two thunderheads and the banks before them close in from behind the hills; the burst throws them wide open,
	-- and there the horizon opens a pair of wings of its own
	local LONG = { 110, 145, 180, 210, 235, 255, 265, 240 }
	local HEAP = { { "Thunderhead", V(330, 232, 122), 84, 38, 280, 84 }, { "Bank", V(176, 74, 62), 66, 34, 214, 46 }, { "Bank", V(150, 62, 58), 104, 40, 206, 42 } } -- size, degrees round when far and how many they close, studs off, height
	local closed, flash = 0, 0 -- how far the banks have closed; the blow that lights them
	local sky = weather(f.S, 22, function(i)
		if i <= 6 then
			local h = HEAP[math.ceil(i / 2)]
			return h[1], h[2]
		end
		local long = LONG[math.ceil((i - 6) / 2)]
		return plume(1, WHITE), V(long, 8, 6 + 0.05 * long), true
	end, function(i, t)
		local s = if i % 2 == 0 then 1 else -1
		local c = if f.Calm then 0 else t
		if i <= 6 then
			local h = HEAP[math.ceil(i / 2)]
			local gone = if f.Calm then (if t < T.Burst then 0 else 1) else O(t, T.Burst, T.Burst + 0.7)
			local az = h[3] - h[4] * closed - 0.5 * c + 70 * gone
			local at = V(s * math.sin(az * D) * h[5], h[6] + 6 * closed + 0.7 * math.sin(0.6 * c + i), math.cos(az * D) * h[5])
			return across(at), C(226, 232, 246):Lerp(C(112, 108, 172), closed):Lerp(C(255, 206, 130), 0.6 * flash), 1 - E(gone, 0.6, 1)
		end
		local k = math.ceil((i - 6) / 2)
		local up = if f.Calm then (if t < T.Burst then 0 else 1) else O(t, T.Burst + 0.03 * (8 - k), T.Burst + 0.55 + 0.04 * (8 - k)) + 0.1 * bump(t, T.Burst + 0.3, 0.2, 0.6)
		local a = (-34 + (36 + 5 * (k - 1)) * up + 1.4 * math.sin(1.5 * c + 0.4 * k)) * D
		local along = V(s * math.cos(a), math.sin(a), 0)
		return CFrame.fromMatrix(V(12 + s * 26, 45, 232 + 3 * k) + along * (LONG[k] / 2), -along, V(0, 0, s)), (if k % 2 == 0 then C(250, 146, 28) else C(224, 96, 14)):Lerp(C(250, 196, 84), 0.8 * k / 8), math.min(4 * up, 1)
	end)
	local out = { Length = T.End }
	local function hero(x, y, z) -- a lens before the place he lands on
		return down + V(x, y, z) * f.Wide
	end
	-- the first shot: past the launch pad's great wing, after a feather of it that comes to rest on the string and wakes the gate
	local fly = FlightFilm.Path({ f.Past(12, 7, 9.5), f.Past(-7, 6.4, 7.6), f.Past(-34, 2, 3.4), V(8.5, hang + 0.4, -20) })
	local function eye(t)
		local u = R(t, 0, 1.68)
		return fly(1 - (1 - u) ^ 1.7)
	end
	local lead = flock(f.S, if f.Short or f.Calm then 0 else 1, function()
		return plume(0.4, GOLD)
	end, function(_, t)
		if t > 1.72 then
			return nil
		end
		local before = CFrame.lookAt(eye(t), V(0, hang + 1, 0)) * V(0.9 * math.sin(t * 5.2) - 0.5, -0.5 + 0.35 * math.sin(t * 7.1), -5.2 - 1.6 * t)
		local at = before:Lerp(V(0.2, m.Rest, 0), E(t, 1.02, 1.6))
		return CFrame.new(at) * CFrame.Angles(0.5 * math.sin(t * 6), t * 5, 0.8 * math.cos(t * 4.4))
	end, 0)
	if f.Short then
		out.Shots = {
			{ At = 0, Cam = { V(B * 0.5 + 3.6, 1.2, -7.6), V(B * 0.5 + 2.4, 1.6, -6.4) }, Look = { V(-0.3, hang + 0.6, 0.6), V(0, B - 0.2, 0.4) }, Mm = 22, Roll = { 4, 0 }, Hand = 0.3 },
			{ At = 0.58, Blend = 0.16, Cam = { V(0.5, 2.6, -16), V(-0.5, 4.2, -26) }, Look = { V(0, hang + 1.2, 0), V(0, hang + 2.6, 0) }, Mm = { 24, 21 }, Ease = "Out", Hand = 0.4 },
			{ At = 1.38, Cam = { hero(4, -1.4, -11.5), hero(1, -0.4, -13.6) }, Look = { down + V(-1, 2.4, 0.5), hero(-3.3, 0.7, 0) }, Mm = { 27, 30 }, Hand = 0.2 },
		}
	else
		out.Shots = {
			{ At = 0, Cam = function() return f.S * eye(f.Film.T) end, Look = { V(0, 7, 3), V(0, hang + 1, 0) }, Mm = { 20, 28 }, Hand = 0.15 },
			{ At = 1.66, Cam = { V(m.Wide / 2 + 3.4, 0.9, -6.2), V(m.Wide / 2 + 2.3, 1.3, -5.2) }, Look = { V(-0.6, hang + 0.9, 0.6), V(0, B, 0.2) }, Mm = 21, Roll = { 5, -2 }, Hand = 0.45 },
			-- from behind: the light runs into his folded wings and the day goes out over the hub
			{ At = 2.88, Cam = { V(5.6, hang + 0.4, 4.6 + 10 * f.Wide), V(2.8, hang + 1, 2.8 + 9 * f.Wide), V(0.2, hang + 1.6, 1 + 7.8 * f.Wide) }, Look = { V(-0.6, hang + 0.6, 0), V(0, hang + 1, 0) }, Mm = { 22, 29 }, Hand = 0.25 },
			{ At = 4.1, Cam = { V(0.9, face - 1.9, -6.4), V(0.4, face - 1.4, -4.6) }, Look = { V(0, face + 0.1, 0.9), V(0, face + 0.05, 0.9) }, Mm = { 35, 48 }, Hand = 0.12, Soft = 0.3 },
			{ At = 4.86, Cam = { V(0.6, 2.4, -13.5), V(-0.8, 5.6, -29) }, Look = { V(0, hang + 1.2, 0), V(0, hang + 3.4, 0) }, Mm = { 24, 20 }, Ease = "Out", Hand = 0.5 },
			{ At = 5.96, Cam = { hero(5.6, -1.8, -9.4), hero(3, -1, -12.8), hero(-0.8, 0, -14) }, Look = { down + V(-0.4, 3.4 + 0.55 * (m.High - 12.7), 2), hero(-3.3, 0.7, 0) }, Mm = { 25, 30 }, Hand = 0.18 },
		}
		out.Slow = { { At = 4.96, Speed = 0.17, For = 0.9, In = 0.06, Out = 0.18 } }
	end
	out.Still = if f.Short then {
		{ At = 0, Cam = V(4, 3, -17), Look = V(0, hang + 1, 0), Mm = 26 }, { At = T.Land - 0.1, Cam = hero(1, -0.4, -13.6), Look = hero(-3.3, 0.7, 0), Mm = 30 },
	} else {
		{ At = 0, Cam = V(9, hang + 1, -24), Look = V(0, hang + 1, 0), Mm = 28 }, { At = 4.1, Cam = V(0.6, face - 1.6, -5.6), Look = V(0, face, 0.9), Mm = 55 },
		{ At = 4.86, Cam = V(0, 4.6, -26), Look = V(0, hang + 2.8, 0), Mm = 20 }, { At = 6.16, Cam = hero(1, -0.4, -13.6), Look = hero(-3.3, 0.7, 0), Mm = 30 },
	}
	local pose = { { 0, "wfHang" } }
	if not f.Short then
		table.insert(pose, { 0.5, "wfLookUp", 0.5 })
		table.insert(pose, { 1.7, "wfHang", 0.2 })
	end
	for _, p in { { T.Hold - 0.3, "wfCurl", if f.Short then 0.2 else 0.5 }, { T.Burst, "wfArch", 0.09 }, { T.Land - 0.2, "wfTouch", 0.16 }, { T.Land - 0.03, "wfLand", 0.09 }, { T.Rise, "wfProud", 0.32 }, { math.max(T.Rise + 0.32, T.Won + 0.06), "wfAdmire", 0.34 } } do
		table.insert(pose, p)
	end
	out.Pose = pose
	out.Wings = { { 0, "ride" }, { T.Hold - 0.2, "charge" }, { T.Burst, "flare" }, { T.Rise + 0.5, "hover" } }
	out.Power = function(t)
		return 0.2 + 0.8 * E(t, T.Hold - 0.2, T.Burst)
	end

	local cues = {
		{ At = T.Name, Keep = true, Do = function() f.Say("Name") end },
		{ At = if f.Short then T.Land else 5.96, Do = function() f.Say() end },
		{ At = T.Won, Keep = true, Do = function() f.Say("Won") end },
	}
	local function cue(c)
		table.insert(cues, c)
	end
	local dark = { { ClockTime = 15.4, Brightness = 2, ExposureCompensation = -0.2 }, { ClockTime = 16.6, Brightness = 1.5, ExposureCompensation = -0.45 }, { ClockTime = 17.2, Brightness = 0.9, ExposureCompensation = -0.7 } }
	for i, at in T.Blow do -- a beat of the gate's wings: the lawn jumps, the light runs in to him, and the day is a notch darker
		cue({ At = at, Shake = { 0.35 + 0.2 * i, 0.25 }, Sfx = "WingSlam", Opts = { Volume = 0.6 + 0.14 * i, Pitch = 1.1 - 0.08 * i }, Do = function()
			for _, s in { -1, 1 } do
				FlightFilm.Emit("WfPound", f.S * CFrame.new(s * m.Wide / 2, 0.5, -0.4))
			end
			if not f.Calm then
				light(if f.Short then dark[2] else dark[i], 0.12)
			end
		end })
		cue({ At = at, Sfx = "HitSub", Opts = { Volume = 0.4 } })
		cue({ At = at + 0.22, Sfx = "WhooshFast", Opts = { Volume = 0.4, Pitch = 1 + 0.12 * i }, Do = function()
			FlightFilm.Emit("WfSpark", f.S * CFrame.new(0, B, -0.2), f.Color, 0.6)
		end })
	end
	cue({ At = T.Dim, Do = function()
		light({ ClockTime = 17.5, Brightness = 0.4, ExposureCompensation = -0.9, OutdoorAmbient = C(70, 78, 120), Ambient = C(44, 48, 84), Haze = 0.2, Bloom = 0.5 }, if f.Calm or not f.Short then 0.5 else 0.16)
		FlightFilm.Emit("WfGather", f.S * CFrame.new(0, hang + 0.6, 1.4), f.Color)
	end })
	if not f.Short then
		for i = 1, 3 do
			cue({ At = T.Dim + 0.36 * i, Do = function()
				FlightFilm.Emit("WfGather", f.S * CFrame.new(0, hang + 0.6, 1.4), f.Color)
			end })
		end
	end
	cue({ At = T.Burst, Shake = { 1.5, 0.7 }, Do = function()
		light({ ClockTime = 13, Brightness = 2.6, ExposureCompensation = 0.03, OutdoorAmbient = C(204, 184, 152) }, 0.05)
		FlightFilm.Emit("WfHit", f.S * CFrame.new(0, hang + 1.4, 2.8), f.Color)
		FlightFilm.Emit("WfBurst", f.S * CFrame.new(0, hang + 1.4, 1), f.Color)
		FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, -1))
	end })
	cue({ At = T.Burst + 0.05, Do = function()
		FlightFilm.Emit("WfFeathers", f.S * CFrame.new(0, hang + 4, -6))
	end })
	-- one beat of the great wings: the wind runs away over the lawn and he is out of the gate
	cue({ At = T.Flap, Shake = { 1.2, 0.5 }, Sfx = "WingFlapBig", Do = function()
		FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, -2))
		for _, s in { -1, 1 } do
			puff("WfDust", f.S * CFrame.new(s * 9, 0.3, -4), 0.7)
		end
	end })
	cue({ At = T.Flap, Sfx = "WhooshBig", Opts = { Land = 0.1, Volume = 0.8 } })
	for i = 1, 4 do
		cue({ At = T.Flap + 0.05 * i, Do = function()
			for _, s in { -1, 1 } do
				puff("WfWake", f.S * CFrame.new(s * (5 + 3 * i), 0.5, -4 - 5 * i))
			end
		end })
	end
	cue({ At = T.Land, Shake = { 0.6, 0.3 }, Sfx = "BodyThud", Opts = { Volume = 0.6 }, Do = function()
		puff("WfDust", f.S * CFrame.new(0, 0.3, down.Z), 0.7)
	end })
	cue({ At = T.Land, Keep = true, Do = function() light({}, 0.6) end })
	cue({ At = T.Rise, Sfx = "WingUnfurl", Opts = { Volume = 0.8, Pitch = 0.9 }, Do = function()
		FlightFilm.Emit("WfFeathers", f.S * CFrame.new(0, stand + 2, down.Z + 1))
	end })
	cue({ At = T.Won, Do = function()
		FlightFilm.Emit("WfSettle", f.S * CFrame.new(0, stand + 1, down.Z), f.Color)
	end })
	if f.Short then
		for _, c in { { At = 0, Sfx = "RiserReverse", Opts = { Land = T.Burst, Volume = 0.6 } }, { At = T.Burst, Sfx = "HitBoom", Opts = { Volume = 0.8 } }, { At = T.Burst, Sfx = "WingUnfurl", Opts = { Volume = 1.1, Pitch = 0.8 } }, { At = T.Name, Sfx = "WingGrow" } } do
			cue(c)
		end
	else
		for _, c in {
			{ At = 0, Sfx = "BedForge", Opts = { Volume = 0.8 } }, { At = 0, Sfx = "WhooshBig", Opts = { Land = 0.35, Volume = 0.8 } }, { At = 0, Sfx = "CueForge", Opts = { Land = T.Burst, Volume = 0.8 } },
			{ At = 0.3, Sfx = "StoneRise", Opts = { For = 1.2, Volume = 0.35 } }, { At = 0.5, Sfx = "ClothRush", Opts = { Volume = 0.4 } },
			{ At = T.Dim, Sfx = "SparkleRise", Opts = { Volume = 0.7 } }, { At = T.Dim, Sfx = "RiserShort", Opts = { Land = T.Burst - T.Dim, Volume = 0.8 } }, { At = T.Hold + 0.02, Sfx = "Hush", Opts = { For = T.Burst - T.Hold, To = 0.05 } },
			{ At = T.Burst, Sfx = "HitBoom" }, { At = T.Burst, Sfx = "HitMagic", Opts = { Volume = 0.8 } }, { At = T.Burst, Sfx = "WingUnfurl", Opts = { Volume = 1.2, Pitch = 0.7 } },
			{ At = T.Burst + 0.12, Sfx = "FeatherFlutter", Opts = { Volume = 0.8 } }, { At = T.Name, Sfx = "WingGrow" }, { At = T.Land - 0.3, Sfx = "WhooshFast", Opts = { Volume = 0.6, Pitch = 0.9 } }, { At = T.Won, Sfx = "HarpGliss", Opts = { Volume = 0.6 } },
		} do
			cue(c)
		end
		cue({ At = 1.6, Sfx = "CrystalRing", Opts = { Volume = 0.5 }, Do = function()
			FlightFilm.Emit("WfSpark", f.S * CFrame.new(0.2, B, 0), f.Color, 1.2)
		end })
	end
	out.Cues = cues

	local start = V(0, hang + 0.3, 1.4)
	out.Step = function(t, clock)
		local beat, fan, jolt, heat, pulse, tug = 0, 1, 0, 0, nil, 0
		closed, flash = 0, 0
		for i, at in T.Blow do
			closed += (if f.Calm then (if t < at then 0 else 1) else O(t, at, at + 0.5)) / #T.Blow
			flash += if f.Calm then 0 else dying(t, at, 6)
			local up = E(t, at - 0.3, at - 0.05) * (1 - E(t, at - 0.045, at + 0.01))
			beat += 0.5 * bump(t, at - 0.02, 0.05, 0.4) - (0.4 + 0.1 * i) * up -- the gate's wings draw back and slam forward
			fan += -0.35 * up + 0.3 * bump(t, at, 0.04, 0.25)
			jolt += 0.3 * dying(t, at, 9)
			if t >= at and t < at + 0.26 then
				pulse = 1 - R(t, at, at + 0.24)
			end
			heat += 0.2 * E(t, at + 0.2, at + 0.26)
			tug += bump(t, at + 0.2, 0.08, 0.26)
		end
		local hold = E(t, T.Hold - 0.25, T.Burst)
		local open = if t < T.Burst then 0 else 1
		local spring = dying(t, T.Burst, 7) * math.cos((t - T.Burst) * 30) * open
		m.Fan, m.Pulse = fan + 0.18 * open * dying(t, T.Burst, 3), pulse
		m.Jolt = jolt + 0.07 * hold * (1 - open) + 0.5 * dying(t, T.Burst, 6)
		-- the light has left the string with the burst: a white one over his head would wash out his face
		local gone = dying(t, T.Burst, if f.Short or f.Calm then 10 else 22)
		m.Heat = if open == 1 then 0.1 + 0.8 * gone else heat + 0.35 * hold
		m.Lamp = if open == 1 then 0.35 + 1.2 * gone else 0.3 + 0.9 * heat + 0.8 * hold
		m.Splay = 0.05 * open * dying(t, T.Burst, 5) * math.cos((t - T.Burst) * 34)
		m.Beat = beat - 0.5 * hold * (1 - open) + 0.7 * dying(t, T.Burst, 2.6) * math.cos((t - T.Burst) * 5) * open
		m.Bend = V(0, -0.12 * tug - 0.35 * spring + 0.3 * bump(t, T.Go, 0.05, 0.2), 0)
		m.Draw(clock)
		sky(t)
		plumes(t)
		torn(t)
		lead(t)
		-- where he is: in the wind, over the string on one beat of the light, down on the lawn before the gate
		local cf
		if t < T.Go then
			local at = V(0, hang + 0.55 * tug + 0.5 * hold * (1 - open) + 0.3 * open * (1 - dying(t, T.Burst, 5)), 1.4) + bob(clock) * (1 - hold)
			cf = CFrame.new(at) * CFrame.Angles(0.025 * math.sin(clock * 38) * hold * (1 - open), 0, 0)
		else
			local u = R(t, T.Go, T.Land)
			cf = CFrame.new(over(u, start, down, m.High + 1.2, 0.3, 0.8)) * CFrame.Angles(-0.2 * math.sin(math.pi * u), 0, 0)
		end
		if rays then
			local grown, home = O(t, T.Burst, T.Burst + 0.2), E(t, T.Go + 0.12, T.Land + 0.05)
			local beat = -0.4 * bump(t, T.Flap - 0.24, 0.2, 0.06) + 0.85 * bump(t, T.Flap - 0.03, 0.09, 0.42)
			-- one white flash as they tear open, then his own feathers
			local shine = 0.14 + 0.86 * gone
			rays.Set(f.S * cf * CFrame.new(0, 0.65, 0.9), (0.8 + (big - 0.8) * grown) * (1 - home) + f.Scale * home, 0.1 + 1.02 * O(t, T.Burst, T.Burst + 0.16) - 0.14 * bump(t, T.Burst + 0.2, 0.14, 0.2),
				open == 1 and t < T.Land + 0.05, beat, math.min(shine, 1))
		end
		-- his own drink the light of every blow, stay out of the picture while the giants stand there and cool down afterwards
		shine(if open == 0 then math.min(0.05 * heat / 0.2 * (if f.Short then 2 else 1), 0.15) + 0.05 * hold else 0.14 * (1 - E(t, T.Land + 0.1, T.Won)), rays ~= nil and open == 1 and t < T.Land + 0.05)
		beam.Angle = if open == 1 then 130 else 180
		if open == 1 then
			torch.CFrame = f.S * CFrame.lookAt(V(0, 4, -13), V(0, hang + 6, 2.4))
			beam.Brightness = (2.2 + 4.8 * gone) * dim * (1 - E(t, T.Go, T.Land))
		elseif not f.Short and not f.Calm and t >= 2.88 and t < 4.1 then
			torch.CFrame = f.S * CFrame.lookAt(V(0, hang + 1, 9), V(0, hang + 2, 2))
			beam.Brightness = 3.2 * heat
		else
			torch.CFrame = f.S * CFrame.lookAt(V(0, hang + 0.2, 1.9), V(0, hang + 1.4, 4))
			beam.Brightness = 2 * heat + (2.4 + 0.7 * math.sin(clock * 11)) * hold
		end
		return cf, t >= T.Land - 0.02
	end
	return out
end

FILM.TopSpeed = function(f)
	local m, B, hang, stand = f.m, f.m.Bar, f.Hang, f.Stand
	local T = if f.Short then { Click = { 0.1, 0.3 }, Fire = 0.62, Home = 1.52, Stand = 1.76, Name = 0.84, Won = 1.84, End = 2.6 }
		else { Click = { 1.4, 1.78, 2.14, 2.52 }, Fire = 4.34, Home = 6.81, Stand = 7.13, Name = 5.34, Won = 7.25, End = 8.19 }
	local HAUL = V(0, 2.5 - B, 7.2) -- how far the string's middle goes to full draw
	local ARROW = math.rad(62) -- how flat he lies then, as he flies
	local SIT = 0.36 -- the string gives that far under him: he and his wings stand clear of the gate's feathers and of the last look's star
	local function onto(draw) -- him with his feet on the string: upright as it gives under him, flat as an arrow at full draw
		return CFrame.new(V(0, m.Rest, 0) + HAUL * draw) * CFrame.Angles(-ARROW * math.max(draw - SIT, 0) / (1 - SIT), 0, 0) * CFrame.new(0, stand - 0.1 * math.min(draw, 1), 0)
	end
	local back = onto(1).Position
	local onBar = onto(SIT).Position
	local about = CFrame.Angles(0, math.pi, 0)
	-- the way: through the gate, past the lens, over the launch pad, out over the edge, round and back onto the string
	local pad = f.Pad
	local way = FlightFilm.Path({ back, V(0, 4.6, -10), V(2.6, 4.6, -30), pad + V(0, 9, 4), pad + V(10, 17, -34), pad + V(-8, 22, -52), pad + V(-30, 19, -34), pad + V(-26, 14, 6), V(-3, m.High + 5, -26), V(0, m.High + 1.8, -1.6), V(0, m.High + 0.4, onBar.Z), onBar + V(0, 0.9, 0) })
	local function flying(t) -- 0..1 along the way: a hard start, his wings brake the end
		return 1 - (1 - R(t, T.Fire, T.Home)) ^ 1.25
	end
	local function heading(u)
		return (way(math.min(u + 0.012, 1)) - way(math.max(u - 0.012, 0))).Unit
	end
	local out = { Length = T.End }
	local function him()
		return function()
			return f.S * (way(flying(f.Film.T)) + V(0, 0.6, 0))
		end
	end
	-- a lens high over the launch pad that falls in behind him on his way home
	local function swoop()
		local t = f.Film.T
		local u = flying(t)
		local go = heading(u)
		return f.S * (pad + V(-34, 44 - 6 * R(t, 4.99, 5.79), 26)):Lerp(way(u) + (go:Cross(Vector3.yAxis) * 4.6 - go * 12 + V(0, 4.4, 0)) * f.Wide, E(t, 5.41, 6.25))
	end
	local function ahead() -- at him, and in the end at the string he comes home to
		local t = f.Film.T
		return f.S * (way(flying(t)) + V(0, 0.4, 0)):Lerp(V(0, B, 0), 0.62 * E(t, 5.74, 6.39))
	end
	local function hero(x, y, z) -- a lens in the pen, behind the gate: he comes home toward it, the hub at his back
		return onBar + V(x, y, z) * f.Wide
	end
	local side = m.Wide / 2 + 11
	local far = V(0, 15, 4) * (f.Wide - 1) -- bigger wings stand out behind him: the lens looks over them
	if f.Short then
		out.Shots = {
			{ At = 0, Cam = { V(side - 1, 2.8, 2.4), V(side - 2.4, 2.4, 4) }, Look = { V(0, 0.5 * (B + stand) + 0.8, 1.8), V(0, stand + 0.6, 4.4) }, Mm = 28, Hand = 0.3 },
			{ At = 0.56, Blend = 0.12, Cam = V(3.6, 1.8, -11.5), Look = him(), Mm = { 20, 24 }, Hand = 0.4 },
			{ At = 1.3, Cam = { hero(4.6, -3.6, 11.5), hero(1.6, -1.8, 15) }, Look = { V(0.4, B + 4, -8), hero(3.8, 0.4, 0) }, Mm = { 23, 27 }, Hand = 0.25 },
		}
	else
		out.Shots = {
			{ At = 0, Cam = { V(13, 5.4, -66), V(7, 2, -36), V(-2.6, 2.3, -14.5) }, Look = { V(0, 6, 0), V(0, hang + 0.6, 0) }, Mm = { 20, 25 }, Roll = { -7, 2 }, Hand = 0.25 },
			{ At = 1.25, Cam = { V(side + 0.4 * (B - 6), 2.9, 2.2), V(side - 1.8, 2.4, 4.6) }, Look = { V(0, 0.6 * B + 1.8, 0.8), V(0, stand + 0.6, 4.2) }, Mm = { 26, 31 }, Hand = 0.3 },
			-- along the arrow: the bow, him on the string, the launch pad far ahead
			{ At = 2.46, Cam = { V(3.2, 8.4, 15.6) + far, V(2.5, 7.9, 14.8) + far }, Look = { V(0.8, 3.2, -8 + 8 * (f.Wide - 1)), V(1.2, 3.6, -14 + 30 * (f.Wide - 1)) }, Mm = { 22, 26 - 8 * (f.Wide - 1) }, Hand = 0.4, Roll = { 3, 0 } },
			{ At = 3.08, Cam = { back + V(1.2, 0.2, -9.6), back + V(0.6, 0.3, -6) }, Look = { back + V(-0.2, 1.2, -1.6), back + V(-0.1, 0.75, -1.3) }, Mm = { 26, 35 }, Ease = "InOut", Hand = 0.14, Soft = 0.15 },
			{ At = 4.3, Cam = V(3.6, 1.7, -12.5), Look = him(), Mm = { 20, 26 }, Hand = 0.4 },
			{ At = 5.01, Cam = swoop, Look = ahead, Mm = { 23, 21 }, Hand = 0.2 },
			{ At = 6.49, Cam = { hero(5, -4.4, 11), hero(3.4, -2.6, 13.6), hero(0.6, -1.4, 15.4) }, Look = { V(0.4, B + 5, -10), hero(3.8, 0.4, 0) }, Mm = { 23, 28 }, Hand = 0.25 },
		}
		out.Slow = { { At = 4.38, Speed = 0.13, For = 0.6, In = 0.04, Out = 0.08 }, { At = 6.61, Speed = 0.35, For = 0.35, In = 0.06, Out = 0.1 } }
	end
	out.Still = if f.Short then {
		{ At = 0, Cam = V(side - 1, 3, 2.4), Look = V(0, 0.5 * (B + stand) + 0.6, 3), Mm = 28 }, { At = T.Fire + 0.08, Cam = hero(2.4, -2, 14.4), Look = hero(3.8, 0.4, 0), Mm = 27 },
	} else {
		{ At = 0, Cam = V(6, 3, -26), Look = V(0, hang + 0.6, 0), Mm = 26 }, { At = 1.25, Cam = V(side, 2.8, 2.4), Look = V(0, 0.5 * (B + stand) + 0.9, 3), Mm = 26 },
		{ At = 4.49, Cam = pad + V(-68, 29, 18), Look = pad + V(-5, 7, 2), Mm = 19 }, { At = 6.19, Cam = hero(2.4, -2, 14.4), Look = hero(3.8, 0.4, 0), Mm = 27 },
	}
	local UP, ON = 0.62, 1.2 -- the whole film: the wind throws him up, and he stands on the string
	out.Pose = { { 0, if f.Short then "wfDraw" else "wfHang" }, { T.Fire, "wfThrow", 0.05 }, { T.Fire + 0.16, "wfDart", 0.16 }, { T.Home - 0.3, "wfCatch", 0.22 }, { T.Stand, "fistPump", 0.24 } }
	if not f.Short then
		table.insert(out.Pose, 2, { UP - 0.1, "wfLeap", 0.2 })
		table.insert(out.Pose, 3, { ON - 0.16, "wfCatch", 0.18 })
		table.insert(out.Pose, 4, { T.Click[1] - 0.04, "wfDraw", 0.22 })
	end
	out.Wings = { { 0, "ride" }, { T.Fire + 0.16, "launch" }, { T.Fire + 0.4, "fly" }, { T.Home - 0.34, "flare" }, { T.Stand + 0.5, "hover" } }

	-- the burning line he draws, and the lawn that jumps up either side of his way
	local spark = still(part("Streak", V(0.4, 0.4, 0.4), f.Color))
	spark.Transparency = 1
	spark.Parent = set
	local flame = Instance.new("PointLight")
	flame.Color, flame.Range, flame.Shadows, flame.Brightness = f.Color, 26, false, 0
	flame.Parent = spark
	-- three plain ribbons in each other: a wide red one, the flame and the thin bright line. The game's trail picture is left out: a
	-- Trail lays it across its ribbon, not along it, which left nothing but a faint stripe behind him
	local trails = {}
	for i, w in { { 1.8, 1.3, 0.55 }, { 1.05, 1.3, 0.15 }, { 0.35, 2, 0 } } do
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Parent, b.Parent = spark, spark
		local tr = Instance.new("Trail")
		tr.Attachment0, tr.Attachment1 = a, b
		tr.Color = if i == 1 then ColorSequence.new(f.Color, C(236, 36, 60)) elseif i == 2 then FXKit.cs(C(255, 196, 84), C(255, 140, 48), f.Color) else FXKit.cs(C(255, 250, 218), C(255, 226, 140), C(255, 170, 80))
		tr.Transparency = FXKit.seqT({ 0, w[3], 0.6, w[3] + 0.2, 1, 1 })
		tr.WidthScale = NumberSequence.new(1, 0.3)
		tr.Lifetime, tr.MinLength, tr.FaceCamera = w[2], 0.2, true
		tr.LightEmission, tr.LightInfluence, tr.Enabled = 0.12 + 0.12 * i, 0, false
		tr.Parent = spark
		trails[i] = { Trail = tr, A = a, B = b, Wide = w[1] }
	end
	-- the line is there from the throw to the string, a thread where the lens flies beside it; the flame from past the lens until the
	-- lens falls in behind him. Both open from a point and close to one
	local lit = T.Fire + (if f.Short then 0.12 else 0.17)
	local out0, out1 = T.Home - 0.2, T.Home
	if not (f.Short or f.Calm) then
		out0, out1 = 5.59, 5.84
	end
	local function burn(t)
		local line, fire = E(t, T.Fire, T.Fire + 0.1) * (1 - E(t, T.Home - 0.16, T.Home)), E(t, lit, lit + 0.16) * (1 - E(t, out0, out1))
		local thread = if f.Short or f.Calm then 1 else 1 - 0.65 * E(t, 5.5, 5.8)
		for i, r in trails do
			local w = r.Wide * (if i == 3 then line * thread else fire)
			r.A.Position, r.B.Position, r.Trail.Enabled = V(0, w, 0), V(0, -w, 0), w > 0.02
		end
	end
	local rows = if f.Calm then 0 else 13
	local sods = flock(f.S, rows * 2, function(i)
		local s = 1.2 + 0.8 * rnd(i, 1)
		return sod(s, i % 3 == 0)
	end, function(i, t)
		local n, side0 = math.ceil(i / 2), if i % 2 == 0 then 1 else -1
		local z = 2 - n * 3.2
		local u = R(-z, 0, 46)
		local t0 = T.Fire + 0.06 + u * 0.36
		local x = side0 * (2 + 1.1 * rnd(i, 2)) + 2.6 * R(-z, 10, 30)
		if side0 > 0 and math.abs(z + 12) < 6.5 then -- the lens lies there
			x += 5
		end
		local hop = if side0 > 0 and z < -16 then 7 + 5 * rnd(i, 4) else 13 + 11 * rnd(i, 4) -- low where the lens looks past them at him
		return thrown(t, t0, V(x, -0.7, z), V(side0 * (6 + 7 * rnd(i, 3)), hop, -9 * rnd(i, 5)), V(3 * rnd(i, 6), 2, side0 * -4 * rnd(i, 7)), 0.75, 1.7)
	end, 4)

	-- the sky: streaks of cloud lie along his way and run together behind the Workshop; they creep back with the string and fly off
	-- with him, and so do their shadows on the lawn
	local slide, tight, rest = 0, 0, 0
	local streaks = weather(f.S, 30, function(i)
		return "WispyRibbon", V(250 + 170 * rnd(i, 1), 4 + 3 * rnd(i, 2), 9 + 7 * rnd(i, 5)), true
	end, function(i)
		local z = (i * 197 + slide) % 960 - 480
		return CFrame.new((if i % 2 == 0 then 1 else -1) * (14 + 270 * (i * 0.309 % 1)), 88 + 66 * rnd(i, 4), z) * CFrame.Angles(0, math.pi / 2, 0),
			C(190, 210, 240):Lerp(C(255, 128, 70), tight), math.clamp((480 - math.abs(z)) / 90, 0, 1) * (0.42 + 0.3 * tight) * (1 - 0.6 * rest)
	end)
	local shades = weather(f.S, 8, function(i)
		return "WispyRibbon", V(40 + 22 * rnd(i, 1), 0.1, 5 + 4 * rnd(i, 2))
	end, function(i)
		local z = (i * 47 + 0.7 * slide) % 190 - 130
		return CFrame.new((i - 4.5) * 8 + 5 * rnd(i, 3), 0.09, z) * CFrame.Angles(0, math.pi / 2, 0), C(18, 58, 26), 0.4 * math.clamp((95 - math.abs(z + 35)) / 20, 0, 1)
	end)

	local cues = {
		{ At = T.Name, Keep = true, Do = function() f.Say("Name") end },
		{ At = if f.Short then T.Home else 6.49, Do = function() f.Say() end },
		{ At = T.Won, Keep = true, Do = function() f.Say("Won") end },
	}
	local function cue(c)
		table.insert(cues, c)
	end
	local red = { { ClockTime = 15.8, Brightness = 2.2, ExposureCompensation = -0.1, OutdoorAmbient = C(178, 132, 122) }, { ClockTime = 16.5, Brightness = 2, ExposureCompensation = -0.2, OutdoorAmbient = C(180, 112, 102) }, { ClockTime = 17.1, Brightness = 1.7, ExposureCompensation = -0.3, OutdoorAmbient = C(180, 92, 84) },
		{ ClockTime = 17.6, Brightness = 1.4, ExposureCompensation = -0.42, OutdoorAmbient = C(186, 66, 66), Ambient = C(96, 40, 48), AtmosphereDecay = C(255, 110, 80) } }
	if not f.Short then
		cue({ At = UP, Shake = { 0.4, 0.25 }, Sfx = "WhooshLow", Opts = { Volume = 0.6, Pitch = 1.2 }, Do = function()
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, 0))
		end })
		cue({ At = ON, Sfx = "CrystalRing", Opts = { Volume = 0.5, Pitch = 0.9 }, Do = function()
			FlightFilm.Emit("WfSpark", f.S * CFrame.new(0, B, 0), f.Color, 0.8)
		end })
	end
	for i, at in T.Click do -- the wind draws the string one notch farther
		cue({ At = at, Shake = { 0.3 + 0.12 * i, 0.2 }, Sfx = "WingSlam", Opts = { Volume = 0.5 + 0.1 * i, Pitch = 1 + 0.12 * i }, Do = function()
			if not f.Calm then
				light(if f.Short then red[3] else red[i], 0.1)
			end
			for _, s in { -1, 1 } do
				FlightFilm.Emit("WfSpark", f.S * CFrame.new(s * m.Tie, B, 0), f.Color, 0.8)
			end
			puff("WfDust", f.S * CFrame.new(0, 0.2, 2 + 5 * i / #T.Click), 0.35)
		end })
		cue({ At = at, Sfx = "ClothRush", Opts = { Volume = 0.6, Pitch = 1.1 + 0.12 * i, For = 0.35 } }) -- the string, tighter with every notch
	end
	cue({ At = T.Fire, Shake = { 1.8, 0.6 }, Do = function()
		light({ ClockTime = 13.2, Brightness = 2.6, ExposureCompensation = 0, OutdoorAmbient = C(196, 180, 170) }, 0.06)
		FlightFilm.Emit("WfHit", f.S * CFrame.new(0, stand + 0.6, 1), f.Color)
		FlightFilm.Emit("WfBurst", f.S * CFrame.new(0, stand + 2, 1), f.Color, 0.8)
		FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, 0))
	end })
	for i = 1, 5 do
		cue({ At = T.Fire + 0.07 * i, Do = function()
			puff("WfWake", f.S * CFrame.new(0.4 * i, 0.5, -8 * i + 4))
		end })
	end
	cue({ At = T.Home, Shake = { 0.9, 0.35 }, Sfx = "WingSlam", Opts = { Volume = 1, Pitch = 0.8 }, Do = function()
		FlightFilm.Emit("WfSpark", f.S * CFrame.new(0, B, 0), f.Color, 1.6)
	end })
	cue({ At = T.Home, Keep = true, Do = function() light({}, 0.5) end })
	cue({ At = T.Home + 0.16, Do = function() -- the wind he outran arrives
		FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, 2) * about)
		FlightFilm.Emit("WfFeathers", f.S * CFrame.new(0, B + 3, -5))
	end, Sfx = "WhooshBig", Opts = { Land = 0.1, Volume = 0.7 } })
	cue({ At = T.Won, Do = function()
		FlightFilm.Emit("WfSettle", f.S * CFrame.new(onBar), f.Color)
	end })
	if f.Short then
		for _, c in { { At = 0, Sfx = "RiserReverse", Opts = { Land = T.Fire, Volume = 0.6 } }, { At = T.Fire, Sfx = "HitBoom", Opts = { Volume = 0.8 } }, { At = T.Fire, Sfx = "SpeedRush" }, { At = T.Fire, Sfx = "WhooshBy", Opts = { Land = 0.1 } }, { At = T.Home - 0.2, Sfx = "WingUnfurl", Opts = { Volume = 0.7 } } } do
			cue(c)
		end
	else
		for _, c in {
			{ At = 0, Sfx = "BedForge", Opts = { Volume = 0.7 } }, { At = 0, Sfx = "WhooshBig", Opts = { Land = 1.05, Volume = 0.7 } }, { At = 0, Sfx = "CueChase", Opts = { Land = T.Fire, Volume = 0.8 } },
			{ At = 1.3, Sfx = "StoneRise", Opts = { For = 1.8, Volume = 0.4, Pitch = 1.1 } }, { At = 2.54, Sfx = "RockDebris", Opts = { Volume = 0.45, For = 0.6 } }, { At = 2.46, Sfx = "RiserShort", Opts = { Land = T.Fire - 2.46, Volume = 0.8 } },
			{ At = T.Fire - 0.85, Sfx = "Hush", Opts = { For = 0.85, To = 0.06 } }, { At = T.Fire, Sfx = "HitBoom" }, { At = T.Fire, Sfx = "HitThunder1", Opts = { Volume = 0.6 } }, { At = T.Fire + 0.02, Sfx = "WhooshBy", Opts = { Land = 0.55 } },
			{ At = T.Fire + 0.5, Sfx = "SpeedRush" }, { At = 5.39, Sfx = "WhooshLow", Opts = { Volume = 0.7 } }, { At = T.Home - 0.35, Sfx = "WhooshFast", Opts = { Volume = 0.9 } }, { At = T.Home - 0.3, Sfx = "WingUnfurl", Opts = { Volume = 0.9 } },
			{ At = T.Won, Sfx = "HarpGliss", Opts = { Volume = 0.5 } },
		} do
			cue(c)
		end
	end
	out.Cues = cues

	out.Step = function(t, clock)
		local draw, jolt = if f.Short then SIT else SIT * E(t, ON - 0.2, ON), 0
		for i, at in T.Click do
			draw += (1 - SIT) * O(t, at, at + 0.1) / #T.Click - 0.03 * bump(t, at + 0.1, 0.1, 0.2)
			jolt += 0.16 * dying(t, at, 9)
		end
		local shot = R(t, T.Fire, T.Fire + 0.05)
		local spring = dying(t, T.Fire, 5) * math.cos((t - T.Fire) * 44)
		local caught = R(t, T.Home, T.Home + 0.06)
		local give = O(t, T.Home, T.Home + 0.13) * (1 - E(t, T.Home + 0.13, T.Home + 0.3)) - 0.24 * bump(t, T.Home + 0.28, 0.08, 0.16)
		m.Bend = if t < T.Fire then HAUL * draw else HAUL * (1 - shot + SIT * caught) + V(0, -0.2, -1.6) * spring * shot * (1 - caught) + V(0, -1, 1.7) * give
		m.Lean = 0.16 * draw * (1 - shot) - 0.07 * spring * shot + 0.05 * give
		m.Splay = -0.05 * draw * (1 - shot) + 0.28 * shot * (1 - E(t, T.Fire + 0.2, T.Fire + 0.9)) -- they fly open before him
		m.Jolt = jolt + 0.05 * E(t, T.Fire - 0.8, T.Fire) * (1 - shot) + 0.4 * dying(t, T.Fire, 7)
		m.Heat = 0.8 * draw * (1 - shot) + 0.8 * dying(t, T.Fire, 3) + 0.7 * dying(t, T.Home, 4)
		m.Beat = -0.6 * draw * (1 - shot) + 0.7 * dying(t, T.Fire, 3) * math.cos((t - T.Fire) * 6) * shot - 0.3 * give -- drawn back with the string, thrown forward with him
		m.Lamp = 0.25 + 1.5 * draw * (1 - shot) + 1.6 * dying(t, T.Fire, 4) + 0.8 * dying(t, T.Home, 4)
		m.Fan = 1 - 0.4 * draw * (1 - shot) + 0.3 * dying(t, T.Fire, 3)
		m.Draw(clock)
		tight, rest = math.clamp(draw, 0, 1) * (1 - shot), E(t, T.Home - 0.5, T.Home)
		slide = if f.Calm then 0 else 9 * t + 46 * draw * (1 - shot) - 560 * (1 - dying(math.max(t, T.Fire), T.Fire, 1.5))
		streaks(t)
		shades(t)
		sods(t)
		burn(t)
		flame.Brightness = if t >= T.Fire and t < T.Home then 1.4 else 0
		if not f.Short and t < ON then -- the wind throws him up behind the string and sets him down on it
			local cf = CFrame.new(over(R(t, UP, ON), V(0, hang, 1.4), onBar, B + stand + 1.6, 0.36, 0.9) + bob(clock) * (1 - E(t, UP - 0.2, UP)))
			spark.CFrame = f.S * cf
			return cf
		elseif t < T.Fire then -- drawn back a notch at a time, trembling
			local strain = 0.03 * E(t, T.Fire - 1, T.Fire)
			local cf = onto(math.max(draw, 0)) + V(strain * math.sin(clock * 47), strain * math.sin(clock * 53), 0)
			spark.CFrame = f.S * cf
			return cf
		elseif t < T.Home then
			local u = flying(t)
			local at, dir = way(u), heading(u)
			local roll = 0
			if u > 0.02 and u < 0.96 then -- into the turn
				roll = math.clamp(heading(u - 0.018):Cross(heading(math.min(u + 0.018, 1))).Y * 5, -1.1, 1.1)
			end
			local cf = CFrame.new(at) * CFrame.lookAlong(ZERO, dir) * CFrame.Angles(0, 0, roll) * CFrame.Angles(-ARROW, 0, 0)
			spark.CFrame = f.S * cf
			-- the last bit: he rears up on open wings, feet first, as a bird comes down on a branch
			local rear = E(t, T.Home - 0.32, T.Home - 0.03)
			if rear > 0 then
				cf = cf:Lerp(CFrame.new(at) * about * CFrame.Angles(0.32 * math.sin(math.pi * rear) + 0.1 * rear, 0, 0), rear)
			end
			return cf
		end
		local at = way(1):Lerp(onBar, caught) + V(0, -1, 1.7) * give
		return CFrame.new(at) * about * CFrame.Angles(0.1 * (1 - caught) - 0.2 * give, 0, 0.03 * math.sin(clock * 6) * (1 - E(t, T.Stand, T.Stand + 0.5))), t >= T.Home + 0.06
	end
	return out
end

FILM.Glide = function(f)
	local m, B, hang, stand = f.m, f.m.Bar, f.Hang, f.Stand
	local T = if f.Short then { Off = 0.02, Rail = 0, Go = 0.3, Still = 0.86, Slam = 0.98, Down = 1.7, Name = 0.5, Won = 1.84, Catch = 2.22, End = 2.6 }
		else { Off = 0.62, Rail = 0.9, Go = 2.8, Still = 4.4, Slam = 5.08, Down = 6.76, Name = 3.3, Won = 6.9, Catch = 7.46, End = 7.94 }
	local high = V(0, m.High + 2.2, 0.4) -- where he floats when it all stops
	local spot = V(-0.6, stand, -8.2 - 3 * (f.Wide - 1))
	local tall = 0.6 + 0.4 * B / 6.1 -- the lens stands farther off for a taller Workshop
	local DREAM = { Tint = C(226, 210, 255), Contrast = 0.08, Saturation = 0.1, In = 1.2 }
	local out = { Length = T.End }
	local function him(up)
		return function()
			return (f.S * f.At).Position + V(0, up or 0, 0)
		end
	end
	local function hero(x, y, z) -- a lens before the place he comes down on
		return spot + V(x, y, z) * f.Wide
	end
	-- the first shot: it lies in the grass, then lifts with everything else
	local rise = FlightFilm.Path({ V(17, 0.7, -53), V(16.2, 2.4, -47.5), V(12.5, 7.6, -35) })
	local function eye(t)
		return rise(0.06 * R(t, 0, T.Off) + 0.94 * E(t, T.Off - 0.2, 1.75))
	end
	if f.Short then
		out.Shots = {
			{ At = 0, Cam = { V(6.5 * f.Side, 0.8, -11.5), V(4.6 * f.Side, 2.4, -12.6) }, Look = { V(0, B, 0.6), V(0, B + 3, 0.5) }, Mm = 22, Hand = 0.12, Grade = DREAM },
			{ At = 0.92, Blend = 0.14, Cam = { V(7.5 * f.Side, 1.2, -19) * tall, V(6.6 * f.Side, 1.4, -18.4) * tall }, Look = { V(0.4, B * 0.72 + 2.6, -1), V(0.6, B * 0.72 + 2.4, -2) }, Mm = { 20, 21 }, Hand = 0.5, Grade = { In = 0.15 } },
			{ At = 1.36, Cam = { hero(4.4, -1.2, -11.5), hero(1, -0.4, -13.8) }, Look = { V(0.6, stand + 2.6, -8), hero(-3.3, 0.7, 0) }, Mm = { 27, 30 }, Hand = 0.15 },
		}
	else
		out.Shots = {
			{ At = 0, Cam = function() return f.S * eye(f.Film.T) end, Look = { V(0, 3.4, 0), V(0, 6.5, 0) }, Mm = { 20, 26 }, Hand = 0.12, Grade = DREAM },
			{ At = 1.5, Cam = { V(-5.8, 0.7, -8.8), V(-1.2, 1.3, -11.6) }, Look = { V(0.2, hang + 1, 1), V(0, B + 1.8, 1.2) }, Mm = 20, Roll = { -6, 3 }, Hand = 0.2 },
			{ At = 3.06, Cam = { V(5.5, high.Y - 3.6, -14), V(0.5, high.Y + 0.6, -15.5), V(-10.5, high.Y - 0.8, -10.5) }, Look = him(0.2), Mm = { 26, 30 }, Hand = 0.12 },
			{ At = 4.38, Cam = { function() return f.S * (high + V(1, 0.7, -5.6)) end, function() return f.S * (high + V(0.6, 0.9, -4.7)) end }, Look = him(1.6), Mm = { 52, 60 }, Hand = 0.05, Soft = 0.3 },
			{ At = 5.02, Cam = { V(6.3 * f.Side - 1.7, 1.1, -20) * tall, V(6.3 * f.Side + 1.7, 1.7, -20.6) * tall }, Look = { V(0.6, B * 0.72 + 2.8, -1), V(1.2, B * 0.72 + 1.8, -2.4) }, Mm = { 20, 22 }, Hand = 0.5, Grade = { In = 0.25 } },
			{ At = 6.24, Cam = { hero(7, -1.4, -10.5), hero(3.6, -0.8, -13), hero(-0.6, 0, -14.2) }, Look = { V(1.6, stand + 3.4, -8.4), hero(-3.3, 0.7, 0) }, Mm = { 25, 30 }, Hand = 0.15 },
		}
		out.Slow = { { At = 3.4, Speed = 0.45, For = 0.8, In = 0.2, Out = 0.3 } }
	end
	out.Still = if f.Short then {
		{ At = 0, Cam = V(2.5 * f.Side, 2.4, -24) * tall, Look = V(1, B + 0.6, -3), Mm = 24 }, { At = T.Down - 0.1, Cam = hero(1.4, 0, -14), Look = hero(-3.1, 1.6, 0), Mm = 28 },
	} else {
		{ At = 0, Cam = V(11, 3.4, -30), Look = V(0, 6, 0), Mm = 28 }, { At = 1.5, Cam = V(-5.4, 1.6, -13), Look = V(0, B + 0.4, 1), Mm = 21, Grade = DREAM },
		{ At = 3.06, Cam = V(6, high.Y - 2, -17), Look = V(0, high.Y - 2.6, 0.4), Mm = 24 }, { At = 5.02, Cam = V(7.5 * f.Side, 1.6, -20) * tall, Look = V(0.8, 0.52 * m.High, -2), Mm = 20, Grade = {} }, { At = T.Down - 0.3, Cam = hero(1.4, 0, -14), Look = hero(-3.1, 1.6, 0), Mm = 28 },
	}
	out.Pose = if f.Short then { { 0, "wfDrift" }, { T.Go, "wfFloat", 0.2 }, { T.Slam, "wfGlide", 0.2 }, { T.Down - 0.16, "wfTouch", 0.16 }, { T.Down + 0.12, "wfPalm", 0.3 }, { T.Catch - 0.1, "wfCaught", 0.2 } }
		else { { 0, "wfHang" }, { T.Rail, "wfDrift", 0.9 }, { T.Go, "wfFloat", 0.5 }, { T.Slam + 0.05, "wfGlide", 0.3 }, { T.Down - 0.2, "wfTouch", 0.2 }, { T.Down + 0.14, "wfPalm", 0.4 }, { T.Catch - 0.12, "wfCaught", 0.26 } }
	out.Wings = { { 0, "idle" }, { T.Off, "hover" }, { T.Slam, "flare" }, { T.Down + 0.3, "hover" } }

	-- the last feather of them all rocks down into his hand, and he holds it up by its quill
	local UP = V(-0.5, 0.866, 0)
	local held = CFrame.fromMatrix(ZERO, -UP, V(0, 0, -1))
	local last = flock(f.S, 1, function()
		return plume(0.62, GOLD)
	end, function(_, t)
		if t < T.Down - 0.4 then
			return nil
		end
		local left = if f.Calm then 0 else 1 - R(t, T.Down - 0.4, T.Catch)
		local rock = math.sin(11 * left) * math.min(3 * left, 1)
		local hand = (spot + V(-2, 0.3, -1.9)):Lerp(f.Palm(), if f.Calm then 1 else E(t, T.Down + 0.3, T.Catch)) -- which is on its way there
		local turn = (CFrame.Angles(0, 1.6 * left, 0) * CFrame.Angles(-0.5 + 0.5 * rock, 0, 0.6 * rock)):Lerp(held, 1 - math.min(3 * left, 1))
		return turn + hand + UP * 0.8 + V(0.8 * rock + 2 * left, 7 * left, 0.5 * rock - 0.2)
	end, 0)
	-- the lawn lets go of itself: blocks, stones and feathers
	local sizes = {}
	local floats = flock(f.S, if f.Calm then 10 else 30, function(i)
		if i % 5 == 0 then
			sizes[i] = 0.3
			return plume(0.5, if i % 10 == 0 then GOLD else C(236, 240, 255))
		end
		local s = 0.7 + 1.7 * rnd(i, 1) ^ 2
		sizes[i] = s * 0.45
		return sod(s, i % 3 == 0)
	end, function(i, t)
		local a, r = i * 2.4, 4 + 15 * rnd(i, 2)
		local x, z = math.cos(a) * r, math.sin(a) * r * 0.8 - 4
		local top = 1.2 + (0.35 + 0.65 * rnd(i, 3)) * (B + 4)
		local up = E(t, T.Off + 0.35 * rnd(i, 4), T.Off + (if f.Short then 0.8 else 2.2) + 1.2 * rnd(i, 4))
		if f.Short then
			up = math.max(up, 0.35 + 0.3 * rnd(i, 4))
		end
		local fall = R(t, T.Slam, T.Slam + 0.13)
		local low = -sizes[i] - 0.06
		local y = low + (top - low) * up
		local rest = low + 2 * sizes[i]
		y += (rest - y) * fall * fall
		local hop = 0.8 * math.abs(math.sin((t - T.Slam - 0.13) * 13)) * dying(t, T.Slam + 0.13, 8)
		local turn = (math.min(t, T.Still) - T.Off) * 0.6 * up * (1 - fall)
		return CFrame.new(x, y + hop - 2 * sizes[i] * E(t, T.End - 0.9, T.End - 0.2), z) * CFrame.Angles(turn * (rnd(i, 5) - 0.5) * 2, a + turn * 0.7, turn * (rnd(i, 6) - 0.5) * 2)
	end, 5, 1.6)
	-- and a few right before the first lens: they lie in the grass and rise with it
	local close = { { V(-1.5, 1.3, 4.6), V(-0.5, 0, 0) }, { V(2.5, 0.5, 7), V(0.4, 0, 0) }, { V(1.1, 1.7, 3.8), V(-0.2, 0, 0) }, { V(-3.4, -0.4, 7.6), V(0.3, 0, 0) }, { V(-0.4, 2.4, 6.4), V(0.2, 0, 0) } }
	local first = flock(f.S, if f.Short or f.Calm then 0 else #close, function(i)
		return if i == 1 then plume(0.5, GOLD) elseif i == 3 then plume(0.3, C(236, 240, 255)) elseif i == 5 then plume(0.36, C(206, 226, 255)) else sod(0.6, i == 2)
	end, function(i, t)
		if t > 1.6 then
			return nil
		end
		local at = eye(t)
		local c = close[i]
		local lies = CFrame.lookAt(rise(0.06), V(0, 0.7, 0)) * V(c[1].X * 1.3, 0, -c[1].Z - 1.2)
		local up = E(t, T.Off + 0.05 * i, T.Off + 0.75 + 0.05 * i)
		local rides = CFrame.lookAt(at, V(0, 5, 0)) * (V(c[1].X, c[1].Y - 1.9 * (1 - up), -c[1].Z) + c[2] * (t - T.Off))
		local p = V(lies.X, 0.12, lies.Z):Lerp(rides, up)
		return CFrame.new(p.X, math.max(p.Y, 0.12), p.Z) * CFrame.Angles((0.3 + 1.1 * (t - T.Off)) * up, i + 0.8 * t * up, 0.9 * (t - T.Off) * up)
	end, 0)

	-- the sky: the horizon lets go too. Small isles and their clouds come up from behind the hills, hang there and fall with the rest
	local ISLE = { { -54, 20, 1.7 }, { -37, 30, 1.1 }, { -24, 15, 1.5 }, { 7, 28, 1.3 }, { 27, 16, 1.8 }, { 50, 25, 1.2 } } -- degrees round, degrees up, size
	local sky = weather(f.S, 16, function(i)
		if ISLE[i] then
			return "TieredIsle", V(34, 27, 20) * ISLE[i][3]
		end
		return if i % 2 == 0 then "Puff1" else "Bank", if i % 2 == 0 then V(82, 36, 39) else V(140, 36, 43)
	end, function(i, t)
		local c = if f.Calm then 0 else math.min(t, T.Still) -- it all stops with him
		local up = if f.Calm then (if t < T.Off or t >= T.Slam then 0 else 1) else E(t, T.Off + 0.5 * rnd(i, 4), T.Off + (if f.Short then 0.7 else 2.3) + 0.8 * rnd(i, 4))
		if f.Short and not f.Calm then
			up = math.max(up, 0.45)
		end
		if ISLE[i] then
			local o = ISLE[i]
			local fall = if f.Calm then 0 else R(t, T.Slam + 0.05 + 0.04 * i, T.Slam + 0.4 + 0.04 * i)
			local el = -6 + (o[2] + 6) * up * (1 - fall * fall) + 0.8 * math.sin(0.9 * c + i) * up
			return across(dome(o[1] + 0.9 * c, el, 175 + 18 * (i * 2 % 5))) * CFrame.Angles(0.1 * math.sin(0.7 * c + i), i, 0.12 * math.sin(0.8 * c + 2 * i)), WHITE
		end
		local sink = if f.Calm then 0 else 5 * E(t, T.Slam + 0.1, T.Slam + 0.45) - 2.5 * E(t, T.Slam + 0.45, T.Slam + 1.4)
		local az = -92 + 20.4 * (i - 7) + 5 * rnd(i, 1) + 1.1 * c
		return across(dome(az, 11 + 6 * (i * 3 % 4) * (0.3 + 0.7 * (if f.Calm then 1 else up)) - sink + 0.6 * math.sin(0.5 * c + i), 260)), C(236, 238, 250):Lerp(C(204, 160, 255), if t < T.Slam then up else 1 - O(t, T.Slam, T.Slam + 0.5))
	end)

	local cues = {
		{ At = T.Name, Keep = true, Do = function() f.Say("Name") end },
		{ At = if f.Short then 1.36 else 4.38, Do = function() f.Say() end },
		{ At = T.Won, Keep = true, Do = function() f.Say("Won") end },
		{ At = T.Off, Do = function()
			light({ ClockTime = 17.2, Brightness = 1.4, ExposureCompensation = -0.18, OutdoorAmbient = C(158, 134, 222), Ambient = C(104, 86, 166), AtmosphereColor = C(206, 180, 255), AtmosphereDecay = C(150, 120, 235), AtmosphereDensity = 0.33, Haze = 1.2 }, if f.Calm then 0.5 else 0.18)
			FlightFilm.Emit("WfLift", f.S * CFrame.new(0, 0.6, -5), f.Color)
		end },
		{ At = T.Slam + 0.1, Keep = true, Do = function() light({}, 0.06) end },
		{ At = T.Slam + 0.1, Shake = { 1.9, 0.6 }, Do = function()
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, -3))
			for _, p in { V(-6, 0.4, -7), V(5, 0.4, -5), V(-2, 0.4, -11), V(8, 0.4, -10) } do
				puff("WfDust", f.S * CFrame.new(p), 0.45)
			end
		end },
		{ At = T.Down, Sfx = "FeatherFlutter", Opts = { Volume = 0.8 }, Do = function()
			FlightFilm.Emit("WfFeathers", f.S * CFrame.new(spot + V(0, 1, 0)))
		end },
		{ At = T.Won, Do = function()
			FlightFilm.Emit("WfSettle", f.S * CFrame.new(spot + V(0, 1, 0)), f.Color)
		end },
	}
	local function cue(c)
		table.insert(cues, c)
	end
	if not f.Short then
		cue({ At = T.Off + 0.05, Do = function() -- the lawn before the first lens too
			FlightFilm.Emit("WfLift", f.S * CFrame.new(11, 0.5, -36), f.Color, 0.6)
		end })
		for i = 1, 4 do
			cue({ At = T.Off + 0.55 * i, Do = function()
				FlightFilm.Emit("WfLift", f.S * CFrame.new((i % 2) * 6 - 3, 0.6 + 1.4 * i, -6), f.Color, 0.7)
			end })
		end
		for _, c in {
			{ At = 0, Sfx = "BedSky", Opts = { Volume = 0.7 } }, { At = 0, Sfx = "CueWonder", Opts = { Land = T.Name, Volume = 0.8 } }, { At = T.Off, Sfx = "TimeStop", Opts = { Volume = 0.8 } }, { At = T.Off + 0.1, Sfx = "ChoirSwell", Opts = { Volume = 0.6 } },
			{ At = 1.55, Sfx = "StoneRise", Opts = { For = 1.6, Volume = 0.35, Pitch = 0.8 } }, { At = T.Go, Sfx = "CrystalRing", Opts = { Volume = 0.7 } }, { At = 3.06, Sfx = "WhooshLow", Opts = { Volume = 0.6 } }, { At = T.Name, Sfx = "GlideShimmer" },
			{ At = T.Still, Sfx = "TimeStop", Opts = { Volume = 0.5, Pitch = 1.3 } }, { At = T.Still + 0.05, Sfx = "Hush", Opts = { For = T.Slam + 0.1 - T.Still - 0.05, To = 0.03 } }, { At = T.Slam, Sfx = "WhooshFast", Opts = { Volume = 0.8, Pitch = 0.7 } },
		} do
			cue(c)
		end
	else
		cue({ At = 0, Sfx = "TimeStop", Opts = { Volume = 0.7 } })
		cue({ At = T.Name, Sfx = "GlideShimmer" })
	end
	cue({ At = T.Slam + 0.1, Sfx = "HitBoom" })
	cue({ At = T.Slam + 0.1, Sfx = "WingSlam", Opts = { Volume = 0.8, Pitch = 0.8 } })
	cue({ At = T.Slam + 0.14, Sfx = "RockDebris", Opts = { Volume = 0.9 } })
	cue({ At = T.Won, Sfx = "HarpGliss", Opts = { Volume = 0.5 } })
	out.Cues = cues

	local wide = m.Reach + 0.6 + 5.5 * f.Wide -- round behind the Workshop, past the outside of its wing and in toward the lens
	local glide = FlightFilm.Path({ high, V(0.75 * wide, B + 6, 5.4), V(wide, 0.5 * (B + stand) + 2.4, 1.5), V(0.7 * wide, stand + 2, -1.4 - 6 * f.Wide), spot })
	local LIE = math.rad(118) * 0.86 -- how far he lies on the air as he drifts up behind the string
	local loosed = V(0, B + 1.2, 5.2 + 1.6 * (f.Wide - 1)) -- where he is then
	out.Step = function(t, clock)
		local loose = if f.Short then math.max(0.5, 0.5 + 0.5 * E(t, 0, 0.7)) else E(t, T.Off + 0.5, T.Go + 0.9)
		local drop = R(t, T.Slam, T.Slam + 0.1)
		loose *= 1 - drop * drop
		m.Loose, m.Free = loose, loose
		m.Jolt = 0.55 * dying(t, T.Slam + 0.1, 7)
		m.Heat = 0.3 * loose + 0.8 * dying(t, T.Slam + 0.1, 4)
		m.Lamp = 0.3 + 0.6 * loose + 1.2 * dying(t, T.Slam + 0.1, 5)
		m.Beat = 0.45 * dying(t, T.Slam + 0.1, 3) * math.cos((t - T.Slam - 0.1) * 6)
		m.Fan = 1 + 0.12 * math.sin(clock * 1.7) * loose + 0.3 * dying(t, T.Slam + 0.1, 5)
		m.Draw(clock)
		sky(t)
		floats(t)
		first(t)
		last(t)
		if t < T.Go then -- his legs drift up behind him
			local a = if f.Short then 1 else E(t, T.Rail, T.Go)
			return CFrame.new(V(0, hang, 1.4):Lerp(loosed, a) + bob(clock) * (1 - a)) * CFrame.Angles(-LIE * a, 0, 0.05 * math.sin(clock * 0.8) * (1 - a))
		elseif t < T.Slam + 0.08 then -- free
			local u = E(t, T.Go, T.Still)
			local at = V(0, loosed.Y + (high.Y - loosed.Y) * u + 0.8 * math.sin(math.pi * u), loosed.Z + (high.Z - loosed.Z) * E(u, 0.62, 1)) -- up behind the gate first
			local turn = math.sin(math.pi * R(u, 0.5, 1)) -- and once over its tips he rolls
			return CFrame.new(at) * CFrame.Angles(-LIE * (1 - u), 0.5 * turn, 0.3 * turn)
		end
		local u = 1 - (1 - R(t, T.Slam + 0.08, T.Down)) ^ 1.5
		local at = glide(u)
		local go = glide(math.min(u + 0.02, 1)) - at
		local flat = V(go.X, 0, go.Z)
		local head = if flat.Magnitude > 0.01 and u < 0.97 then CFrame.lookAlong(ZERO, flat.Unit) else CFrame.identity
		local lean = E(t, T.Slam + 0.08, T.Slam + 0.4) * (1 - E(t, T.Down - 0.46, T.Down - 0.06))
		return CFrame.new(at) * CFrame.identity:Lerp(head, lean) * CFrame.Angles(-1.0 * lean, 0, 0.3 * lean), t >= T.Down - 0.1
	end
	return out
end

FILM.Grow = function(f)
	local m, n, hang, stand = f.m, f.n, f.Hang, f.Stand
	local NB = n.Bar
	local T = { Crack = 0.5, Off = 0.95, Sink = 1.35, Hold = 2.5, Break = 3.25, Run = 4.54, Seat = 4.75, Fan = 4.95, Spark = 5.35, Leap = 6.2, Grab = 6.8, Name = 4.98, Won = 6.98, End = 7.96 }
	local spot = V(-n.Wide / 2 - 4.6, stand, -3) -- beside it, where he watches it come
	local before = V(-1.6, stand, -7.4) -- where he leaps from
	local nh = NB - UNDER
	local out = { Length = T.End }
	local head = function()
		return (f.S * f.At).Position + V(0, 1.5, 0)
	end
	local big = n.Top / 9.2 -- the lens stands farther off for the tall one
	out.Shots = {
		{ At = 0, Cam = { V(17 * f.Side, 22, -58), V(10 * f.Side, 10, -34), V(4.5 * f.Side, 4.4, -20) }, Look = { V(0, 5, 0), V(0, hang, 0) }, Mm = { 21, 27 }, Hand = 0.2 },
		{ At = 1.26, Cam = { V(7.4, 1, -14.4), V(6.4, 1.3, -16.2) }, Look = { V(-0.6, 3.4, -1), V(-2.6, 3, -2) }, Mm = 22, Roll = { 4, -2 }, Hand = 0.55 },
		{ At = 2.48, Cam = { spot:Lerp(V(0, 2.2, 0), 0.6), spot:Lerp(V(0, 2.4, 0), 0.47) }, Look = head, Mm = { 40, 52 }, Hand = 0.15, Soft = 0.3 },
		{ At = 3.2, Cam = { V(6.6, 0.8, -12.4) * big, V(7.6, 4.6, -15) * big, V(6.2, 9.4, -17.4) * big }, Look = { V(-1.8, 1.4, 0), V(-2.2, n.Top * 0.55, 0), V(-1.8, n.Top - 1.8, 0) }, Mm = { 21, 23 }, Ease = "Linear", Hand = 0.55 },
		{ At = 4.9, Cam = { V(8.6, 9.8, 12 * big), V(2.4, 7.8, 13.8 * big) }, Look = { V(-0.6, 5 + 0.3 * NB, 0), V(0, 4.5 + 0.3 * NB, 0) }, Mm = { 20, 22 }, Hand = 0.2 },
		{ At = 6.12, Cam = { V(5.4, 1.6, -12.5 - n.High), V(3, 2.4, -11.5 - n.High), V(-1, 3.2, -21.5 * big) }, Look = { V(-0.8, 0.62 * n.High, -4), V(-1.8, 0.7 * n.High, -2), V(-2.6, NB - 1.2, 0) }, Mm = { 20, 25 }, Hand = 0.25 }, -- the whole leap over its tips
	}
	out.Slow = { { At = 3.32, Speed = 0.2, For = 0.75, In = 0.06, Out = 0.16 } }
	out.Still = {
		{ At = 0, Cam = V(9 * f.Side, 7, -30), Look = V(0, hang, 0), Mm = 25 }, { At = 2.48, Cam = spot:Lerp(V(0, 2.4, 0), 0.56), Look = spot + V(0, 1.5, 0), Mm = 45 },
		{ At = 3.2, Cam = V(9, 6, -24) * big, Look = V(-0.8, n.Top * 0.5, 0), Mm = 21 },
		{ At = 4.9, Cam = V(7, 8.6, 13 * big), Look = V(-0.4, 4.8 + 0.3 * NB, 0), Mm = 21 }, { At = 6.12, Cam = V(1, 3, -12.5 - n.High), Look = V(-1.6, 0.62 * n.High, -3), Mm = 20 },
	}
	out.Pose = { { 0, "wfHang" }, { T.Off - 0.1, "wfDrop", 0.12 }, { T.Off + 0.16, "wfLand", 0.1 }, { T.Off + 0.44, "wfStagger", 0.2 }, { 1.64, "wfStagger2", 0.18 }, { 1.84, "wfStagger", 0.18 }, { 2.04, "wfStagger2", 0.18 }, { T.Hold - 0.24, "mouthCovered" }, { T.Break, "shieldFace" }, { T.Seat - 0.8, "handsOnHead" },
		{ T.Run, "wfRun", 0.1 }, { T.Run + 0.16, "wfRun2", 0.12 }, { T.Run + 0.32, "wfRun", 0.12 }, { T.Run + 0.48, "wfRun2", 0.12 }, { T.Run + 0.62, "wfAwe", 0.2 }, { T.Leap - 0.34, "wfCoil", 0.2 },
		{ T.Leap, "wfLeap", 0.1 }, { T.Grab, "wfHang", 0.2 }, { T.Won - 0.02, "wfFloat", 0.3 } }
	out.Wings = { { 0, "idle" }, { T.Off - 0.2, "ride" }, { T.Off + 0.16, "flare" }, { T.Off + 0.4, "ride" }, { T.Off + 0.8, "idle" }, { T.Break, "flare" }, { T.Break + 0.7, "idle" }, { T.Run - 0.1, "ride" }, { T.Run + 0.65, "idle" }, { T.Leap - 0.3, "charge" }, { T.Leap, "launch" }, { T.Leap + 0.3, "ride" }, { T.Grab + 0.1, "hover" } }
	out.Power = function(t)
		return E(t, T.Leap - 0.3, T.Leap)
	end

	-- the cracks: crooked lines of light that run out from the Workshop over the lawn
	local lines = {}
	for i = 1, 9 do
		local a = i / 9 * 2 * math.pi + 0.3 * rnd(i, 1)
		local p, r = V(math.cos(a) * 1.4, 0, math.sin(a) * 1.2), 0
		for s = 1, 4 do
			local a2 = a + (rnd(i * 7 + s, 2) - 0.5) * 1.1
			local len = 1.5 + 1.5 * rnd(i * 7 + s, 3)
			local q = p + V(math.cos(a2), 0, math.sin(a2)) * len
			table.insert(lines, { P = p, Q = q, At = r, For = len, Wide = 0.42 - 0.08 * s })
			p, r = q, r + len
		end
	end
	local glow = {}
	for i, l in lines do
		glow[i] = still(part("Crack", V(l.Wide, 0.1, 0.1), C(255, 214, 110)))
		glow[i].Parent = set
	end
	local shafts = {}
	for i = 1, if FXKit.T.godray then 7 else 0 do -- light out of the cracks
		local h = still(part("Shaft", V(0.2, 0.2, 0.2), WHITE))
		h.Transparency = 1
		local l = lines[(i * 5) % #lines + 1]
		h.CFrame = f.S * CFrame.new(l.Q)
		h.Parent = set
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		b.Position = V((l.Q.X) * 0.35, 9 + 5 * rnd(i, 4), l.Q.Z * 0.35)
		a.Parent, b.Parent = h, h
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = a, b
		beam.Texture, beam.TextureMode = FXKit.T.godray, Enum.TextureMode.Stretch
		beam.Width0, beam.Width1, beam.FaceCamera, beam.Segments = 1, 4.5, true, 1
		beam.LightEmission, beam.LightInfluence = 1, 0
		beam.Color = ColorSequence.new(C(255, 236, 170), C(255, 206, 90))
		beam.Transparency = NumberSequence.new(1)
		beam.Parent = h
		shafts[i] = beam
	end
	local below = Instance.new("PointLight")
	below.Color, below.Range, below.Shadows, below.Brightness = C(255, 204, 110), 26, false, 0
	local pit = still(part("Pit", V(0.2, 0.2, 0.2), WHITE))
	pit.Transparency, pit.CFrame = 1, f.S * CFrame.new(0, 1, -3)
	pit.Parent = set
	below.Parent = pit

	-- the sky: a wheel of cloud turns over the place, tighter and darker; when the gate breaks out its eye tears open and light falls through
	local spin, closed, open = 0, 0, 0
	local sky = weather(f.S, 21, function(i)
		return if i > 8 then "Bank" elseif i % 2 == 0 then "Puff1" else "Puff2", if i <= 8 then V(92, if i % 2 == 0 then 41 else 29, if i % 2 == 0 then 43 else 33) else V(1, 0.26, 0.31) * (150 + 40 * rnd(i, 1))
	end, function(i)
		local inner = i <= 8
		local az = if inner then 45 * i + 1.5 * spin else 360 / 13 * i + 7 * rnd(i, 2) + spin
		local r = (if inner then 118 * (1 - 0.2 * closed + 0.6 * open) else 222 * (1 - 0.2 * closed + 0.16 * open)) + 14 * rnd(i, 3)
		local y = (if inner then 126 else 74 + 18 * (1 - math.cos(az * D))) - 10 * closed + (if inner then 44 else 12) * open + 14 * rnd(i, 4)
		return across(V(math.sin(az * D) * r, y, math.cos(az * D) * r)), C(224, 228, 242):Lerp(C(104, 94, 140), closed):Lerp(if inner then C(255, 238, 196) else C(255, 226, 184), open)
	end)
	local falls = {} -- the light through the eye, behind the gate
	for i = 1, if FXKit.T.godray then 5 else 0 do
		local h = still(part("Shaft", V(0.2, 0.2, 0.2), WHITE))
		h.Transparency, h.CFrame, h.Parent = 1, f.S * CFrame.new((i - 3) * 13, 0, 34 + 5 * (i % 2)), set
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		b.Position = V((i - 3) * 16, 150, 62)
		a.Parent, b.Parent = h, h
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = b, a
		beam.Texture, beam.TextureMode = FXKit.T.godray, Enum.TextureMode.Stretch
		beam.Width0, beam.Width1, beam.FaceCamera, beam.Segments = 14, 34, true, 1
		beam.LightEmission, beam.LightInfluence = 1, 0
		beam.Color = ColorSequence.new(C(255, 238, 186), C(255, 212, 120))
		beam.Transparency = NumberSequence.new(1)
		beam.Parent = h
		falls[i] = beam
	end

	local rubble = flock(f.S, if f.Calm then 12 else 34, function(i)
		local s = 0.7 + 1.5 * rnd(i, 1)
		return sod(s, i % 2 == 0)
	end, function(i, t)
		local s = if i % 2 == 0 then 1 else -1
		local a = i * 2.4
		local from = V(s * n.Wide / 2 + math.cos(a) * 1.3, -0.8, math.sin(a) * 1.3)
		if i <= 8 and t < T.Break then -- stones that hang in the held breath
			local up = E(t, T.Hold - 0.5 + 0.1 * rnd(i, 2), T.Break - 0.1)
			return CFrame.new(from + V(0, 0.4 + (1 + 2.2 * rnd(i, 3)) * up, 0)) * CFrame.Angles(up * 2, a, up)
		end
		return thrown(t, T.Break + 0.05 * rnd(i, 4), if i <= 8 then from + V(0, 2, 0) else from, V(math.cos(a) * (6 + 13 * rnd(i, 5)), 26 + 22 * rnd(i, 6), math.sin(a) * (6 + 12 * rnd(i, 7)) - 5), V(5 * rnd(i, 8), 3, 4 * rnd(i, 2)), 0.7, 2.6)
	end, 6)

	local cues = {
		{ At = 0, Sfx = "BedForge", Opts = { Volume = 0.7 } }, { At = 0, Sfx = "WhooshLow", Opts = { Volume = 0.7 } }, { At = 0, Sfx = "CueEpic", Opts = { Land = T.Break, Volume = 0.85 } },
		{ At = 0.25, Sfx = "StoneRise", Opts = { For = 2.1, Volume = 0.6 }, Shake = { 0.35, 0.9 } },
		{ At = T.Crack, Sfx = "RockDebris", Opts = { Volume = 0.6 }, Do = function()
			light({ ClockTime = 17.4, Brightness = 1.6, ExposureCompensation = -0.4, OutdoorAmbient = C(120, 104, 128), Ambient = C(70, 58, 84) }, if f.Calm then 0.5 else 0.2)
			FlightFilm.Emit("WfPound", f.S * CFrame.new(0, 0.3, -1))
		end },
		{ At = T.Off + 0.28, Sfx = "BodyThud", Opts = { Volume = 0.6 }, Do = function()
			puff("WfDust", f.S * CFrame.new(-1, 0.3, -5), 0.4)
		end },
		{ At = T.Sink, Sfx = "HitSub", Opts = { Volume = 0.6 }, Shake = { 0.6, 0.8 }, Do = function()
			for _, s in { -1, 1 } do
				puff("WfDust", f.S * CFrame.new(s * m.Wide / 2, 0.4, 0), 0.8)
			end
		end },
		{ At = 1.75, Sfx = "RiserShort", Opts = { Land = T.Break - 1.75, Volume = 0.9 } },
		{ At = T.Hold - 0.05, Do = function()
			light({ ClockTime = 17.5, Brightness = 0.5, ExposureCompensation = -0.8, OutdoorAmbient = C(78, 70, 104), Ambient = C(52, 44, 74), Bloom = 0.5 }, if f.Calm then 0.4 else 0.16)
		end },
		{ At = T.Hold + 0.02, Sfx = "Hush", Opts = { For = T.Break - T.Hold, To = 0.05 } },
		{ At = T.Hold + 0.2, Keep = true, Do = function() f.Let() end },
		{ At = T.Break, Sfx = "HitBoom" }, { At = T.Break, Sfx = "HitCrater", Opts = { Volume = 0.8 } }, { At = T.Break + 0.02, Sfx = "RockDebris" }, { At = T.Break + 0.1, Sfx = "StoneRise", Opts = { For = 1.6, Pitch = 1.1 } },
		{ At = T.Break, Shake = { 2, 0.9 }, Do = function()
			light({ ClockTime = 16.2, Brightness = 2.4, ExposureCompensation = -0.05, OutdoorAmbient = C(196, 170, 150), AtmosphereDecay = C(255, 186, 110) }, 0.06)
			for _, s in { -1, 1 } do
				FlightFilm.Emit("WfBreak", f.S * CFrame.new(s * n.Wide / 2, 0.6, 0), C(255, 210, 110))
			end
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, 0))
		end },
		{ At = T.Break + 0.35, Do = function()
			for _, s in { -1, 1 } do
				puff("WfDust", f.S * CFrame.new(s * n.Wide / 2, 0.6, -1))
			end
		end },
		{ At = T.Seat, Shake = { 1.4, 0.45 }, Sfx = "HitCrater", Opts = { Volume = 0.6, Pitch = 1.1 }, Do = function()
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, 0))
		end },
		{ At = T.Seat, Sfx = "HitSub" },
		{ At = T.Fan, Sfx = "WingUnfurl", Opts = { Volume = 1, Pitch = 0.8 } },
		{ At = T.Fan + 0.1, Do = function()
			for _, s in { -1, 1 } do
				FlightFilm.Emit("WfFeathers", f.S * CFrame.new(s * (n.Wide / 2 + 1), n.Top + 1.4, 0))
			end
		end },
		{ At = T.Spark, Sfx = "HitMagic", Opts = { Volume = 0.8 }, Do = function()
			FlightFilm.Emit("WfSpark", f.S * CFrame.new(0, NB, 0), WHITE, 2)
		end },
		{ At = T.Leap, Sfx = "WingFlapBig", Opts = { Volume = 0.8 }, Do = function()
			puff("WfDust", f.S * CFrame.new(before.X, 0.3, before.Z), 0.7)
		end },
		{ At = T.Leap, Sfx = "WhooshFast", Opts = { Volume = 0.7 } },
		{ At = T.Grab, Sfx = "WhooshLow", Opts = { Volume = 0.7, Pitch = 1.2, Land = 0.1 }, Do = function() -- the wind has him
			FlightFilm.Emit("WfSpark", f.S * CFrame.new(0, NB, 0), f.Color)
			FlightFilm.Emit("WfRing", f.S * CFrame.new(0, 0.7, 0))
		end },
		{ At = T.Grab, Keep = true, Do = function() light({}, 0.6) end },
		{ At = T.Name, Keep = true, Do = function() f.Say("Name") end },
		{ At = 6.12, Do = function() f.Say() end },
		{ At = T.Won, Keep = true, Sfx = "HarpGliss", Opts = { Volume = 0.6 }, Do = function()
			f.Say("Won")
			FlightFilm.Emit("WfSettle", f.S * CFrame.new(0, nh + 1, 1), f.Color)
		end },
	}
	out.Cues = cues

	out.Step = function(t, clock)
		-- the old one shakes and goes under
		m.Jolt = 0.12 * E(t, 0.2, 0.6) + 0.3 * dying(t, T.Crack, 5) + 0.16 * E(t, T.Sink, T.Sink + 0.2)
		m.Up = -(m.Top + 4) * I(t, T.Sink, T.Hold)
		m.Heat = 0.5 * math.abs(math.sin(clock * 21)) * E(t, 0.3, 0.5)
		m.Lamp = 0.35 * (1 - E(t, T.Sink, T.Sink + 0.4))
		m.Open = 1 - E(t, T.Off - 0.12, T.Off) -- its string goes out, and he drops
		m.Splay, m.Beat = 0.1 * E(t, T.Sink, T.Hold), -0.8 * E(t, T.Sink, T.Hold)
		if m.Hidden ~= (t >= T.Hold) then
			m.Show(t < T.Hold)
		end
		m.Draw(clock)
		-- the new one: out with a jerk, slower, over its height and down onto its seat
		local deep = n.Top + 5
		local rise = 0.3 * O(t, T.Break, T.Break + 0.22) + 0.7 * E(t, T.Break + 0.12, T.Seat - 0.22) + 0.07 * bump(t, T.Seat - 0.42, 0.22, 0.2)
		-- until then it waits far under the lawn, drawn: hidden it came out grey, a picture loads (2 s) only for what is drawn
		n.Up = if t < T.Break then -3 * deep else -deep * (1 - math.min(rise, 1)) + deep * math.max(rise - 1, 0)
		n.Jolt = 0.22 * R(t, T.Break, T.Break + 0.05) * (1 - E(t, T.Seat - 0.5, T.Seat - 0.2)) + 0.4 * dying(t, T.Seat, 8)
		n.Fan = 0.02 + O(t, T.Fan, T.Fan + 0.34) * 0.98 + 0.16 * bump(t, T.Fan + 0.2, 0.12, 0.3)
		n.Open = if t < T.Spark - 0.35 then 0 else 0.04 + 0.98 * E(t, T.Spark - 0.35, T.Spark)
		n.Heat = 0.1 + 0.9 * dying(t, T.Spark, 3) + 0.7 * dying(t, T.Grab, 5)
		n.Beat = -1.25 * (1 - O(t, T.Fan, T.Fan + 0.34)) + 0.35 * bump(t, T.Fan + 0.22, 0.12, 0.4) + 0.4 * bump(t, T.Leap + 0.1, 0.12, 0.4) -- shut like a bird's; they open, and beat once under him
		n.Lamp = 1.3 * dying(t, T.Spark, 2.6) + 0.35 * E(t, T.Spark, T.Spark + 0.1)
		n.Bend = V(0, -0.5 * dying(t, T.Grab, 5) * math.cos((t - T.Grab) * 26) * R(t, T.Grab, T.Grab + 0.03), 0)
		n.Draw(clock)
		-- the cracks run, glow through the breath and close when it stands
		local far = 11 * E(t, T.Crack, T.Hold - 0.2)
		local shut = 1 - E(t, T.Seat - 0.2, T.Seat + 0.5)
		for i, l in lines do
			local len = math.clamp(far - l.At, 0, l.For)
			local p = glow[i]
			p.Transparency = if len <= 0 or shut <= 0 then 1 else 0
			if len > 0 then
				local dir = (l.Q - l.P).Unit
				p.Size = V(math.max(l.Wide * shut * (0.8 + 0.4 * E(t, T.Hold, T.Break)), 0.03), 0.1, len + 0.1)
				p.CFrame = f.S * CFrame.lookAlong(l.P + dir * len / 2 + V(0, 0.02, 0), dir)
			end
		end
		local ray = E(t, T.Sink, T.Hold) * shut
		for i, b in shafts do
			b.Transparency = NumberSequence.new(1 - 0.75 * ray * (0.7 + 0.3 * math.sin(clock * 5 + i)), 1)
		end
		below.Brightness = 1.5 * E(t, T.Sink, T.Hold) * (1 - E(t, T.Break + 0.6, T.Seat))
		closed = if f.Calm then (if t < T.Hold then 0 else 1) else E(t, T.Crack, T.Hold)
		open = if f.Calm then (if t < T.Break then 0 else 1) else O(t, T.Break, T.Break + 1.1)
		closed *= 1 - open
		spin = if f.Calm then 0 else 5 * t + 26 * E(t, T.Crack, T.Break) + 22 * O(t, T.Break, T.Break + 1.6)
		sky(t)
		for i, b in falls do
			b.Transparency = NumberSequence.new(1 - 0.5 * open * (0.75 + 0.25 * math.sin(clock * 1.3 + 2 * i)), 1)
		end
		rubble(t)
		-- him: the wind lets him go, he steps aside with his eyes on it, and leaps up into the new one's
		if t < T.Off then
			return CFrame.new(V(0, hang, 1.4) + bob(clock)) * CFrame.Angles(0.03 * math.sin(clock * 17) * E(t, 0.2, 0.5), 0, 0)
		elseif t < T.Off + 0.3 then
			local u = R(t, T.Off, T.Off + 0.3)
			return CFrame.new(-1 * u, hang + (stand - hang) * u * u + 0.4 * math.sin(math.pi * u), 1.4 - 6.6 * u)
		elseif t < T.Leap then
			local go = E(t, T.Off + 0.45, T.Hold - 0.25)
			local run = E(t, T.Run, T.Run + 0.7)
			local at = V(-1, stand, -5.2):Lerp(spot, go):Lerp(before, run)
			local yaw = E(t, T.Off + 0.4, T.Off + 0.72) * math.atan2(at.X, at.Z) -- to the Workshop's middle, round by his right
			local dash = bump(t, T.Run - 0.06, 0.14, 0.56) -- and where he runs
			yaw += (math.atan2(spot.X - before.X, spot.Z - before.Z) - yaw) * dash
			return CFrame.new(at) * CFrame.Angles(0, yaw, 0), true
		elseif t < T.Grab then -- up on one beat of his wings, over the tips of the gate's, round in the air, and its wind has him
			local u = R(t, T.Leap, T.Grab)
			return CFrame.new(over(u, before, V(0, nh, 1.4), n.High + 1.6, 0.1, 0.62)) * CFrame.Angles(0, math.atan2(before.X, before.Z) * (1 - E(u, 0.05, 0.6)), 0) * CFrame.Angles(0.2 * math.sin(math.pi * u), 0, 0)
		end
		-- the wind has him: he sinks into it, and it lifts him back under the string
		local sink = 0.7 * dying(t, T.Grab, 2.6) * math.sin(math.min((t - T.Grab) * 7, math.pi))
		return CFrame.new(V(0, nh - sink, 1.4) + bob(clock))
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
		Hang = TR.Stages[o.Look].Bar - UNDER, At = CFrame.new(0, stand, 1.4), Scale = WorkshopConfig.Value("WingSize", math.min(size, WorkshopConfig.Cap(tier))).Scale or 1 }
	local hand = char:FindFirstChild("LeftHand") or char:FindFirstChild("Left Arm") or root
	function f.Palm()
		return S:PointToObjectSpace(hand.Position)
	end
	f.Wide = math.clamp(spanOf(tier) * f.Scale / 12.5, 1, 1.5) -- the closing shots stand farther off for bigger wings
	-- the launch pad from here, and a lens beside the nearer of its two great wings (HubLaunchPadWingL and R), `ahead` studs
	-- before it on the way to the Workshop and `aside` studs toward the pad's middle
	local pad = WorldConfig.Hub.LaunchPad
	f.Pad = S:PointToObjectSpace(pad)
	-- the lenses that lie out on the plaza stand on his left (-1), but the gift stand is right there before pen 7
	local gift = S:PointToObjectSpace(WorldConfig.Hub.DailyChest)
	f.Side = if math.abs(gift.X) < 12 and gift.Z > -45 then 1 else -1
	local wing = S:PointToObjectSpace(pad + V(17.6, 0, -10.3))
	local other = S:PointToObjectSpace(pad + V(-17.6, 0, -10.3))
	wing = if other.Magnitude < wing.Magnitude then other else wing
	function f.Past(ahead, aside, y)
		local go = (V(8, 0, -20) - wing) * V(1, 0, 1)
		go = go.Unit
		local across = go:Cross(Vector3.yAxis)
		across *= math.sign(across:Dot(f.Pad - wing))
		local p = wing - go * ahead + across * aside
		return V(p.X, y, p.Z)
	end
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
	-- one thing on the screen at a time; Say() clears it
	local shown = nil
	function f.Say(what)
		if shown then
			shown:Destroy()
		end
		shown = if not what then nil elseif what == "Name" then words("Stat", string.format("%s %d", string.upper(WorkshopConfig.Names[o.Stat]), o.Level), UDim2.fromScale(0.5, if o.Grow then 0.77 else 0.75), UDim2.fromScale(0.62, 0.17), stat.Grad)
			else words("Won", WorkshopConfig.Shown(o.Stat, o.Level), UDim2.fromScale(0.75, 0.42), UDim2.fromScale(0.34, 0.2), stat.Grad)
	end
	local film = FILM[if o.Grow then "Grow" else o.Stat](f)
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
		if r and (r.Position - S.Position).Magnitude < 22 then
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
		for _, d in if char:FindFirstChild("ConstellationWings") then char.ConstellationWings:GetDescendants() else {} do
			if d:IsA("BasePart") then
				d.LocalTransparencyModifier = 0
			end
		end
		ProximityPromptService.Enabled = true
		LightingFx.SuspendClockHold(false, 0.3)
	end
	local lawn = false
	local running
	running = FlightFilm.Play({
		Name = "Workshop" .. (if o.Grow then "Grow" else o.Stat) .. (if f.Short then "Short" else ""),
		Mode = "Default", Hold = true, Still = true, NoSigns = true, Busy = "Workshop",
		Skip = film.Length - 0.9,
		Film = { Pace = if f.Short then 1.15 else 1.25, Least = if f.Short then nil else 1.2, Space = S, Length = film.Length, Shots = if calm then film.Still else film.Shots, Slow = film.Slow, Cues = film.Cues },
		Step = function(fl)
			f.Film = fl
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
	return running
end

return WorkshopFilm
