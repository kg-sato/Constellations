--!nocheck
-- Cine/SetsRavens (2026-12-23, docs/SET_FILMS.md "10 Void Raven"): "The haunting". A ruined cloister in pale mist. A raven on a bough looks after him, and
-- something black goes by before the lens; he turns his head too late. Behind his back the ruin fills with ravens, always on the side he does not look at.
-- One with a tuft sits down on his head and takes the last green light out of his old wings. He turns round: a hundred eyes open, the greatest is the round
-- window with the black sun in it. The flock rises, comes over him and closes; the hole of light above him goes out like an eye. In the dark, two
-- heartbeats, eyes all round. He holds out his hand, the raven lays its head in it, and lines of light draw two wings on his back. Outside, the ball of
-- ravens opens as one giant pair of wings, every bird a feather, and dives into his back: his own. Then he is here and there like a ghost, out from behind
-- a pillar, on the broken arch among the ravens, up out of the ground, and the raven brings a stat to each place. Last: from the ground, the burning ring round
-- his head, eyes that light up one by one, and the thief on his hair, who brings the light back.
-- Everything is worked out from the film's own second, so slow motion, a skip and the short cut find every bird where it belongs.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local X = { Slot = "Ravens", Once = true }
local TX = FXKit.T
local V, CF, ANG, rad, sin, cos, pi = Vector3.new, CFrame.new, CFrame.Angles, math.rad, math.sin, math.cos, math.pi
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, UP, ZERO = Color3.new(1, 1, 1), Vector3.yAxis, Vector3.zero
local rgb = Color3.fromRGB
local MIST, INK, BLACK, MAGENTA, RING, GREEN, DEAD = rgb(228, 217, 230), rgb(30, 24, 46), rgb(6, 4, 12), rgb(240, 96, 255), rgb(255, 104, 226), rgb(36, 236, 84), rgb(44, 58, 62)

do -- this film's own poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	for name, p in {
		-- tired, through the mist; then he stops: was there something?
		ravWalk = { Waist = D(-7), Neck = D(-10), LArm = D(6, 0, -7), RArm = D(6, 0, 7), LElbow = D(14), RElbow = D(14), LLeg = D(0), RLeg = D(0), LKnee = D(-6), RKnee = D(-6) },
		ravStop = { Waist = D(4, 8), Neck = D(2, 14), LArm = D(10, 0, -26), RArm = D(4, 0, 24), LElbow = D(40), RElbow = D(34), LLeg = D(-12, 0, -6), RLeg = D(10, 0, 6), LKnee = D(-8), RKnee = D(-14) },
		-- he listens, half turned; nothing there, and his shoulders come down
		ravHark = { RootDrop = V(0.04), Waist = D(-4, -12), Neck = D(-2), LArm = D(-6, 0, -30), RArm = D(34, 0, 16), LElbow = D(46), RElbow = D(66), LLeg = D(8, 0, -6), RLeg = D(-12, 0, 8), LKnee = D(-14), RKnee = D(-10) },
		ravPhew = { Waist = D(-9), Neck = D(-14), LArm = D(8, 0, -9), RArm = D(8, 0, 9), LElbow = D(10), RElbow = D(10), LLeg = D(2, 0, -5), RLeg = D(-3, 0, 5), LKnee = D(-5), RKnee = D(-5) },
		-- somebody sits on his head: not a finger moves
		ravFreeze = { RootDrop = V(0.03), Waist = D(2), Neck = D(4), LArm = D(2, 0, -32), RArm = D(2, 0, 32), LElbow = D(44), RElbow = D(44), LLeg = D(3, 0, -3), RLeg = D(-1, 0, 3), LKnee = D(-9), RKnee = D(-7) },
		ravLean = { RootDrop = V(0.12), Waist = D(14, 6), Neck = D(8), LArm = D(52, 0, -40), RArm = D(38, 0, 50), LElbow = D(60), RElbow = D(56), LLeg = D(30, 0, -9), RLeg = D(-26, 0, 9), LKnee = D(-40), RKnee = D(-26) },
		ravUp = { RootDrop = V(0.06), Waist = D(5), Neck = D(-6), LArm = D(30, 0, -70), RArm = D(44, 0, 64), LElbow = D(50), RElbow = D(58), LLeg = D(16, 0, -10), RLeg = D(-10, 0, 10), LKnee = D(-24), RKnee = D(-16) },
		-- out of the crouch: the head first, then one knee; then the hand
		ravPeep = { RootDrop = V(0.5), Waist = D(-14), Neck = D(20), LArm = D(46, 0, -6), RArm = D(46, 0, 6), LElbow = D(54), RElbow = D(54), LLeg = D(98, 0, -12), RLeg = D(34, 0, 10), LKnee = D(-116), RKnee = D(-112) },
		ravReach = { Waist = D(-6, 10), Neck = D(2, -8), LArm = D(-8, 0, -14), RArm = D(76, 0, 22), LElbow = D(18), RElbow = D(20), LLeg = D(14, 0, -7), RLeg = D(-12, 0, 7), LKnee = D(-14), RKnee = D(-10) },
		ravNod = { Waist = D(-13, 12), Neck = D(-20, -12), LArm = D(-10, 0, -16), RArm = D(84, 0, 20), LElbow = D(18), RElbow = D(34), LLeg = D(16, 0, -7), RLeg = D(-14, 0, 7), LKnee = D(-18), RKnee = D(-10) },
		-- the flock has gone into his back
		ravOpen = { RootDrop = V(0.05), Waist = D(17), Neck = D(8), LArm = D(-24, 0, -48), RArm = D(-24, 0, 48), LElbow = D(12), RElbow = D(12), LLeg = D(14, 0, -14), RLeg = D(-16, 0, 14), LKnee = D(-20), RKnee = D(-14) },
		-- the wing round him like a cloak, and along it
		ravCloak = { Waist = D(-8, -14), Neck = D(-6, 16), LArm = D(70, 0, 32), RArm = D(10, 0, 10), LElbow = D(74), RElbow = D(20), LLeg = D(-8, 0, -7), RLeg = D(10, 0, 5), LKnee = D(-8), RKnee = D(-12) },
		ravAlong = { Waist = D(2, 10), Neck = D(0, 14), LArm = D(14, 0, -86), RArm = D(-6, 0, 16), LElbow = D(10), RElbow = D(20), LLeg = D(-6, 0, -10), RLeg = D(4, 0, 9), LKnee = D(-6), RKnee = D(-5) },
		-- one of them, on the broken arch
		ravPerch = { RootDrop = V(0.62), Waist = D(-20), Neck = D(20), LArm = D(44, 0, -8), RArm = D(44, 0, 8), LElbow = D(6), RElbow = D(6), LLeg = D(108, 0, -28), RLeg = D(108, 0, 28), LKnee = D(-136), RKnee = D(-136) },
		ravPerchSee = { RootDrop = V(0.58), Waist = D(-10, -18), Neck = D(12, -18), LArm = D(48, 0, -4), RArm = D(12, 0, 76), LElbow = D(8), RElbow = D(14), LLeg = D(104, 0, -30), RLeg = D(104, 0, 28), LKnee = D(-132), RKnee = D(-132) },
		ravLeap = { Waist = D(-6), Neck = D(10), LArm = D(20, 0, -86), RArm = D(20, 0, 86), LElbow = D(12), RElbow = D(12), LLeg = D(-14, 0, -8), RLeg = D(-22, 0, 8), LKnee = D(-30), RKnee = D(-12) },
		-- up out of his own shadow, straight as a candle; then a wing beat with all of him in it
		ravCandle = { Waist = D(4), Neck = D(-16), LArm = D(-4, 0, -5), RArm = D(-4, 0, 5), LElbow = D(4), RElbow = D(4), LLeg = D(0, 0, -2), RLeg = D(0, 0, 2), LKnee = D(0), RKnee = D(0) },
		ravWide = { Waist = D(10), Neck = D(6), LArm = D(-10, 0, -58), RArm = D(-10, 0, 58), LElbow = D(16), RElbow = D(16), LLeg = D(5, 0, -13), RLeg = D(-7, 0, 13), LKnee = D(-6), RKnee = D(-6) },
		ravBeat = { RootDrop = V(0.13), Waist = D(-14), Neck = D(20), LArm = D(-34, 0, -40), RArm = D(-34, 0, 40), LElbow = D(20), RElbow = D(20), LLeg = D(38, 0, -15), RLeg = D(-16, 0, 15), LKnee = D(-50), RKnee = D(-30) },
		-- the last picture: at home in the dark; and what can one do, it likes it up there
		ravLast = { Waist = D(8, 8), Neck = D(4, -6), LArm = D(-6, 0, -28), RArm = D(8, 0, 30), LElbow = D(30), RElbow = D(40), LLeg = D(4, 0, -12), RLeg = D(-6, 0, 11), LKnee = D(-4), RKnee = D(-6) },
		ravWell = { Waist = D(6, 3), Neck = D(3, 0, 13), LArm = D(18, 52, -20), RArm = D(18, -52, 20), LElbow = D(80), RElbow = D(80), LLeg = D(4, 0, -12), RLeg = D(-6, 0, 11), LKnee = D(-4), RKnee = D(-6) },
	} do
		BodyPose.POSES[name] = p
	end
end

-- The scenes and the seconds they begin at; one that a cut leaves out lies before 0. The rest are beats: the raven leaves its bough (pass), the eyes open
-- (eyes), the flock flies up (rise), the ball opens (open), stands as wings (wide), dives (dive), and he wears them (wear).
local SCENES = { "walk", "see", "turn", "whirl", "dark", "out", "A", "B", "C", "hero" }
local WHOLE = { Length = 20.4, slow = 0.85, walk = 0, pass = 1.2, see = 2.2, turn = 4.6, eyes = 5.15, rise = 5.7, whirl = 6.4, dark = 8.1, out = 10.2, open = 10.65, wide = 11.2, dive = 11.55, wear = 11.93, A = 12.65, B = 14.3, C = 15.98, hero = 17.65 }
local SHORT = { Length = 7.35, slow = 0.5, walk = -1, pass = -1, see = -1, turn = -1, eyes = -1, rise = -1, whirl = 0, dark = 1.45, out = 2.85, open = 3.1, wide = 3.55, dive = 3.8, wear = 4.13, A = -1, B = -1, C = 4.55, hero = 5.75 }
-- the stats: which scene brings each, after how long, where it hangs (the same place to the end), the side it comes from, seconds in and held
local BRINGS = { { "A", 0.35, 0.165, 0.34, -1, 0.5, 0.3 }, { "B", 0.35, 0.835, 0.37, 1, 0.5, 0.3 }, { "C", 0.5, 0.165, 0.7, -1, 0.42, 0.2 } }
local BRINGS_SHORT = { { "C", 0.05, 0.165, 0.34, -1, 0.32, 0.08 }, { "C", 0.62, 0.835, 0.37, 1, 0.32, 0.08 }, { "hero", 0.1, 0.165, 0.7, -1, 0.32, 0.08 } }

local function sceneAt(K, T)
	local s = nil
	for _, n in SCENES do
		if K[n] >= 0 and T >= K[n] then
			s = n
		end
	end
	return s
end

------------------------------------------------------------------------------------------------------------ the ravens

local list, cfs, many = {}, {}, 0 -- all that moves in a frame goes there in one call
local function put(p, cf)
	many += 1
	list[many], cfs[many] = p, cf
end
local function flush()
	for i = many + 1, #list do
		list[i], cfs[i] = nil, nil
	end
	workspace:BulkMoveTo(list, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	many = 0
end

local function piece(m, key)
	local p = m:FindFirstChild(if key then m.Name .. "_" .. key else m.Name, true)
	p.CastShadow = false
	return { p = p, size = p.Size, rel = m:GetPivot():ToObjectSpace(p.CFrame) }
end

local SPREAD, SHUT = V(1, 1, 1), V(0.8, 1, 0.55) -- a wing against the flank is a fan that has closed
local FOLD = { L = CFrame.fromMatrix(V(-0.36, 0.2, -0.15), V(0, 0.12, -0.993), V(-1, 0, 0), V(0, 0.993, 0.12)), R = CFrame.fromMatrix(V(0.36, 0.2, -0.15), V(0, -0.12, 0.993), V(1, 0, 0), V(0, 0.993, 0.12)) }

local function raven(m, joint, neck)
	local b = { body = piece(m), eye = piece(m, "GlowEye"), L = piece(m, "WingL"), R = piece(m, "WingR"), neck = neck }
	b.L.joint, b.R.joint = V(-joint.X, joint.Y, joint.Z), joint
	if neck then
		b.head, b.legs = piece(m, "Head"), piece(m, "Legs")
	end
	b.eye.p.Color = MAGENTA
	return b
end

local glare = 1 -- how much larger than life the eyes shine in this scene: far ravens need it
-- cf = its middle (world), k = its size, flap and sweep = its wings in radians, shut = how far they lie against it, eye = how far its eyes are open (0..1),
-- head = how the head of the one that has one is turned
local function pose(b, cf, k, flap, sweep, shut, eye, head)
	local tight = shut > 0.5
	k, eye = math.max(math.floor(k * 10 + 0.5) / 10, 0.1), math.floor(eye * 4 + 0.5) / 4
	if k ~= b.k or tight ~= b.tight or eye ~= b.open or glare ~= b.glare then
		b.k, b.tight, b.open, b.glare = k, tight, eye, glare
		b.body.p.Size, b.body.at = b.body.size * k, b.body.rel.Rotation + b.body.rel.Position * k
		local f = if tight then SHUT else SPREAD
		for _, g in { b.L, b.R } do
			g.p.Size, g.at = g.size * f * k, g.rel.Rotation + (g.rel.Position - g.joint) * f * k
		end
		local hinge = b.neck or ZERO
		b.eye.p.Size, b.eye.p.Transparency = b.eye.size * V(k, k * math.max(eye, 0.05), k) * glare, if eye > 0 then 0 else 1
		b.eye.at = b.eye.rel.Rotation + (b.eye.rel.Position - hinge) * k
		if b.head then
			b.head.p.Size, b.head.at = b.head.size * k, b.head.rel.Rotation + (b.head.rel.Position - hinge) * k
			b.legs.p.Size, b.legs.at, b.legs.p.Transparency = b.legs.size * k, b.legs.rel.Rotation + b.legs.rel.Position * k, 0
		end
	end
	put(b.body.p, cf * b.body.at)
	for key, s in { L = -1, R = 1 } do
		local g = b[key]
		local turn = CF(g.joint) * ANG(0, -s * sweep, 0) * ANG(0, 0, s * flap)
		if shut > 0 then
			turn = turn:Lerp(FOLD[key], shut)
		end
		put(g.p, cf * (turn.Rotation + turn.Position * k) * g.at)
	end
	if b.head then
		local at = cf * CF(b.neck * k) * (head or CFrame.identity)
		put(b.head.p, at * b.head.at)
		put(b.eye.p, at * b.eye.at)
		put(b.legs.p, cf * b.legs.at)
		b.beak = at * V(0, 0.02 * k, -1.62 * k)
	else
		put(b.eye.p, cf * b.eye.at)
	end
end

-- a curve through four points: where, and which way it goes
local function curve(a, b, c, d, u)
	local v = 1 - u
	return a * (v * v * v) + b * (3 * v * v * u) + c * (3 * v * u * u) + d * (u * u * u), (b - a) * (v * v) + (c - b) * (2 * v * u) + (d - c) * (u * u)
end

local function along(at, dir, up)
	dir = if dir.Magnitude > 1e-3 then dir.Unit else -Vector3.zAxis
	return CFrame.lookAlong(at, dir, if math.abs(dir:Dot(up or UP)) > 0.98 then Vector3.zAxis else up or UP)
end

local function over(u) -- arrives, goes a little too far and comes back
	u = math.clamp(u, 0, 1) - 1
	return 1 + 2.3 * u * u * u + 1.3 * u * u
end

-- One side of the giant wings, a line a bird: where (studs of his own wings, from their root), which way the feather points, how large the bird is, and
-- whether it keeps its wings shut: those are the long feathers, the others the down between them. The most important first: a phone has half of them.
local SLOTS = {}
do
	local wrist, low = Vector2.new(1.9, 1.6), Vector2.new(1, -1.2)
	local great = { { 5.6, 6.9 }, { 6.8, 5.65 }, { 7.4, 4 }, { 7.3, 2.45 }, { 6.6, 0.95 }, { 5.6, -0.3 }, { 4.5, -1.1 } }
	local lower = { { 4.1, -2.1 }, { 4.2, -0.8 }, { 3.2, -3.4 } }
	local function add(root, tips, u, k, shut)
		for _, t in tips do
			local d = Vector2.new(t[1], t[2]) - root
			table.insert(SLOTS, { at = root + d * u, way = d.Unit, k = k, shut = shut })
		end
	end
	add(wrist, great, 0.86, 2.3, true)
	add(wrist, great, 0.36, 1.5)
	add(low, lower, 0.9, 2.2, true)
	add(wrist, { { 3.4, 4.6 } }, 0.55, 1.5)
	add(wrist, great, 0.58, 1.9, true)
	add(low, lower, 0.5, 1.5)
	add(wrist, { { 4.5, 5.05 }, { 5.1, 3.9 }, { 5, 2.6 }, { 4.4, 1.55 } }, 0.5, 1.5)
	add(Vector2.new(0.2, 0), { { 1.9, 1.7 } }, 0.8, 1)
	add(wrist, { { 3.4, 4.6 } }, 0.9, 1.7, true)
	add(Vector2.new(0.2, 0), { { 1.9, 1.7 } }, 0.35, 0.9)
	add(low, { { 2.6, -1.9 } }, 0.1, 0.9)
end

------------------------------------------------------------------------------------------------------------ the place

local ARCH = CF(5.5, 0, 25) * ANG(0, pi, 0) -- its window is over x = 0, its broken end at x = -11
local RIB = V(-11, 16.25, 25)
local WINDOW = V(0, 22.7, 25)
local GABLE = V(0, 28.55, 25)
local BOUGH = CF(2.5, 5.1, 20.6) * ANG(0, rad(-12), rad(-3))
local PILLAR = V(15, 0, -3)
local TREES = { -- x, z, kind, size, turned; the first five stand near and only in some scenes: beside the arcade, on the way in, behind the lone pillar
	{ -22, 19, "B", 1, 0 }, { 27, 14, "A", 1, 200 }, { -17, -28, "A", 0.95, 40 }, { 15, -40, "B", 1.1, 120 }, { 3, -27, "A", 0.9, 160 },
	 { -33, -62, "B", 1.3, 10 }, { 33, -72, "A", 1.2, 250 }, { 4, -92, "A", 1.3, 80 }, 
	{ -36, 58, "A", 1.2, 300 }, { 22, 66, "B", 1.3, 200 }, { -10, 92, "A", 1.4, 160 }, { -66, 78, "B", 1.4, 90 }, { 72, 24, "B", 1.2, 330 }, { -60, 14, "A", 1.1, 30 }, { -30, 118, "B", 1.5, 0 },
}
-- where the ravens sit in the court, and how long after the first look at his face each lands
local PERCH = { { -6.7, 17.6, 25, 0.55 }, { 7, 17.6, 25, 0.95 }, { 9.9, 17.6, 25, 1.08 }, { 13, 17.6, 25, 1 }, { -12.4, 13.6, 19.2, 1.2 }, { 11.4, 3.75, 13.7, 1.25 }, { -16, 19.5, 23.7, 1.3 }, { 5.8, 17.6, 25, 1.36 }, { -18.6, 22.6, 16.5, 1.4 }, { 15.9, 17.6, 25, 1.42 },
	{ 14.8, 3.7, 12.9, 1.5 }, { 18.9, 17.6, 25, 1.55 }, { 1.9, 27.4, 25, 1.9 }, { -1.9, 27.4, 25, 2 }, { 3.6, 25.2, 25, 1.7 }, { -3.6, 25.2, 25, 1.8 }, { 4.75, 22.6, 25, 1.6 }, { -4.75, 22.6, 25, 1.75 }, { -11, 16.2, 25, 1.65 }, { 21.9, 17.6, 25, 1.7 }, { 24.9, 17.6, 25, 1.8 },
	{ 27.9, 17.6, 25, 1.9 }, { 30.9, 17.6, 25, 2 }, { 11.4, 17.6, 25, 1.9 }, { -24.7, 17.7, 9.5, 1.9 }, { -30.5, 15, 23.4, 2 }, { -28.3, 20.7, 18.8, 1.8 }, { -25.6, 24.4, 23.8, 2.1 }, { -26.1, 26.1, 17.7, 2 }, { 17.4, 17.6, 25, 2.1 }, { 20.4, 17.6, 25, 2.2 }, { 14.5, 17.6, 25, 2.1 },
	{ 23.4, 17.6, 25, 2 }, { 8.4, 17.6, 25, 2.2 }, { 33.9, 17.6, 25, 2 }, { 36.5, 17.6, 25, 2 } }
local CROWNS = { { 11.8, 17.8, 0.3 }, { -4.8, 21.1, 6.2 }, { 8.2, 26.9, 5.2 }, { -3.8, 29.5, -1.4 }, { 7, 32.9, -0.9 }, { -0.4, 35.2, 3.7 } } -- the boughs of the tall tree, in its own space
-- who sits with him on the broken arch, and who settles round him at the end
local BESIDE = { { -7.6, 17.6, 25 }, { -5.9, 17.6, 25 }, { 5.8, 17.6, 25 }, { -4.75, 22.6, 25 }, { -3.6, 25.2, 25 }, { 7.2, 17.6, 25 }, { 0, 28.5, 25 }, { 4.75, 22.6, 25 } }
local AROUND = { { 3.7, 0, -2.6, 1 }, { -5.9, 0, -4.6, 1.15 }, { -3.8, 0, -2.2, 1 }, { 6, 0, -4.2, 1.15 } }
-- pairs of eyes in the dark: where, how large, which comes when (the first alone, then all)
local EYES = { { -4.1, 6.9, 5, 1.5 }, { 4.9, 3.4, 6, 1.15 }, { 2.6, 9.8, 9, 1.1 }, { -6.9, 2.8, 7, 1.1 }, { -1.8, 11.8, 12, 1.1 }, { 8.6, 7.2, 9, 1.3 }, { -11.2, 8.2, 10, 1.25 }, { 10.4, 2.4, 8, 1 }, { 7, 13, 13, 1.1 }, { -6.8, 13.2, 14, 1.1 }, { -13, 4.6, 12, 1.1 }, { 15, 10.2, 13, 1.2 },
	{ -3.4, 2.1, -3.6, 0.45 }, { 6.4, 5.5, 8, 0.85 } }

local SKIES = {
	mist = { ClockTime = 12.6, Brightness = 1.5, ExposureCompensation = 0, FogEnd = 9000, Ambient = rgb(126, 117, 146), OutdoorAmbient = rgb(172, 164, 194), AtmosphereDensity = 0.32, AtmosphereColor = rgb(226, 214, 231), AtmosphereDecay = rgb(158, 142, 178) },
	dark = { Brightness = 0, Ambient = rgb(114, 88, 136), OutdoorAmbient = rgb(114, 88, 136), AtmosphereDensity = 0, AtmosphereColor = rgb(20, 14, 32), AtmosphereDecay = rgb(10, 8, 18) },
	dim = { Brightness = 0, Ambient = rgb(172, 134, 194), OutdoorAmbient = rgb(172, 134, 194), AtmosphereDensity = 0, AtmosphereColor = rgb(20, 14, 32), AtmosphereDecay = rgb(10, 8, 18) }, -- the short cut is there before its lamps are
}

function X.Build(w)
	local phone = FXKit.DeviceScale < 1
	local S = { n = if phone then 36 else 72, big = if phone then 1.35 else 1, birds = {}, perch = {}, land = {}, r = {}, q = {}, eyes = {}, lines = {}, box = {}, court = {}, beside = {}, wood = {}, lone = {}, rest = {} }
	local rng = Random.new(10)
	local sky = piece(w.Prop("RavensSky", CF(0, 0, 0)), "GlowSky").p
	sky.Material, sky.Color = Enum.Material.SmoothPlastic, MIST
	w.Prop("RavensGround", CF(0, 0, 0))
	for i, t in TREES do
		local m = w.Prop("RavensTree" .. t[3], CF(t[1], if i > 5 then -1 else 0, t[2]) * ANG(0, rad(t[5]), 0), t[4])
		local far = 1 - math.exp(-(math.sqrt(t[1] * t[1] + t[2] * t[2]) / 78) ^ 1.4) -- the farther away, the paler
		Sets.Paint(Sets.Parts(m, "Tint"), rgb(50, 42, 68):Lerp(MIST, far))
		local group = ({ S.beside, S.court, S.wood, S.wood, S.lone })[i]
		if group then
			table.insert(group, m)
		end
	end
	table.insert(S.court, w.Prop("RavensArcade", ARCH))
	table.insert(S.lone, w.Prop("RavensPillar", CF(PILLAR)))
	table.insert(S.beside, w.Prop("RavensPillar", CF(9, 1.75, 14) * ANG(0, rad(14), 0) * ANG(0, 0, rad(-90))))
	S.bough = { w.Prop("RavensBough", BOUGH) }
	table.insert(S.rest, w.Prop("RavensPillar", CF(-7.6, 1.75, 5.4) * ANG(0, rad(-162), 0) * ANG(0, 0, rad(-90))))
	table.insert(S.rest, w.Prop("RavensPillar", CF(8.4, 1.75, 5) * ANG(0, rad(-16), 0) * ANG(0, 0, rad(-90))))
	S.bands = { { w.Band({ At = V(0, 5, 0), R = 46, H = 24, Tex = TX.beamSoft, Speed = 5, Glow = 0 }), 0.55 }, { w.Band({ At = V(0, 10, 0), R = 80, H = 40, Tex = TX.beamSoft, Speed = 7, Glow = 0 }), 0.6 },
		{ w.Band({ At = V(0, 12, 0), R = 128, H = 70, Tex = TX.beamSoft, Speed = 9, Glow = 0 }), 0.8 } }
	for _, b in S.bands do
		b[1].Set(MIST:Lerp(WHITE, 0.25), b[2])
	end
	for _, z in { 52, -84 } do -- block clouds that crawl along the ground, far off: one before the lens would grey the whole picture
		local e = w.Emitter(CF(0, 2, z), V(130, 3, 20), { tex = TX.dust, life = NumberRange.new(7, 10), size = FXKit.seq({ 10, 17 }), alpha = FXKit.fade(0.45, 0.2, 0.7), color = ColorSequence.new(MIST:Lerp(WHITE, 0.3)), rate = 3, speed = NumberRange.new(0.3, 1),
			accel = V(0.3, 0, 0), spin = NumberRange.new(-4, 4), rot = NumberRange.new(-12, 12), light = 0 })
		e.Enabled = true
		e:Emit(12)
	end

	local shape = w.Prop("RavensRaven", CF(0, -400, 0))
	for i = 1, S.n do
		S.birds[i] = raven(if i == 1 then shape else w.Prop("RavensRaven", CF(0, -400, 0)), V(0.28, 0.16, -0.05))
		S.r[i], S.q[i] = rng:NextNumber(), rng:NextNumber()
	end
	S.thief = raven(w.Prop("RavensThief", CF(0, -400, 0)), V(0.34, 0.2, -0.05), V(0, 0.1, -0.62))
	for i, p in PERCH do
		S.perch[i], S.land[i] = V(p[1], p[2], p[3]), p[4]
	end
	local tall = CF(TREES[2][1], 0, TREES[2][2]) * ANG(0, rad(TREES[2][5]), 0)
	for _, p in CROWNS do
		table.insert(S.perch, tall * V(p[1], p[2], p[3]))
		table.insert(S.land, 2 + 0.3 * rng:NextNumber())
	end

	local sun = w.Prop("RavensSun", CF(0, -400, 0))
	S.disc, S.ring = piece(sun, "Disc"), piece(sun, "GlowRing")
	S.ring.p.Color = RING
	S.halo = w.Flow({ From = V(-1, -400, 0), To = V(1, -400, 0), W0 = 10, Speed = 0, Tile = 10, Alpha = 1, Tex = TX.glow })
	for i in EYES do
		S.eyes[i] = piece(w.Prop("RavensEyes", CF(0, -400, 0)), "GlowEyes")
		S.eyes[i].p.Color = MAGENTA
	end
	local function plain(size, cf, color)
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Material, p.Color, p.Size, p.CFrame, p.Transparency, p.Parent = Enum.Material.SmoothPlastic, color, size, w.Space * cf, 1, w.Folder
		return p
	end
	for _, f in { { V(1, 0, 0), V(2, 66, 66) }, { V(-1, 0, 0), V(2, 66, 66) }, { V(0, 0, 1), V(66, 66, 2) }, { V(0, 0, -1), V(66, 66, 2) }, { V(0, 1, 0), V(66, 2, 66) } } do
		table.insert(S.box, plain(f[2], CF(f[1] * 31), BLACK)) -- the dark: walls round him and the lens, inside the nearest mist
	end
	S.pool = plain(V(0.14, 1, 1), CF(0, -400, 0), BLACK) -- his shadow, that he comes out of
	S.pool.Shape = Enum.PartType.Cylinder
	S.gem = plain(V(0.42, 0.42, 0.42), CF(0, -400, 0), GREEN) -- the last light of the old wings
	S.gem.Material, S.gem.Transparency = Enum.Material.Neon, 0
	for i = 1, 44 do -- the wings as lines of light
		local b = w.Flow({ From = V(-1, -400, 0), To = V(1, -400, 0), W0 = 0.14, Speed = 0, Tile = 10, Alpha = 0 })
		b.Texture, b.Color, b.Segments, b.Enabled = "", ColorSequence.new(MAGENTA:Lerp(WHITE, 0.15)), 10, false
		S.lines[i] = b
	end
	S.key, S.rim = w.Light(18), w.Light(15)
	return S
end

------------------------------------------------------------------------------------------------------------ the film

local function camOut(w, K) -- outside the flock, and in with it when it dives
	return function()
		local T = w.Film.T
		local p = V(-8, 3, -55):Lerp(V(-5, 3.4, -50), smooth(span(T, K.out, K.dive)))
		p = p:Lerp(V(-1.2, 1.9, -13.6), smooth(span(T, K.dive - 0.05, K.wear + 0.12)))
		p += V(0.5, 0.15, 1.1) * span(T, K.wear, K.wear + 0.8)
		return w.P(p.X, p.Y, p.Z)
	end, function()
		local y = 13.2 + (5 - 13.2) * smooth(span(w.Film.T, K.dive - 0.05, K.wear + 0.12))
		return w.P(0, y, 0)
	end
end

function X.Film(w)
	local tier = w.Data.Tier or 10
	local def, old = WingsConfig.List[tier] or WingsConfig.List[10], WingsConfig.List[tier - 1] or WingsConfig.List[9]
	local K, me, FX, S = if w.Short then SHORT else WHOLE, w.Me, w.FX, w.Set
	w.K, w.brings = K, if w.Short then BRINGS_SHORT else BRINGS
	w.old = Sets.Wings(old.Tier, w.Folder)
	w.deck = w.St.cine.WingStats(w.St, tier)
	local shots, cues, track = {}, {}, {}
	local function shot(scene, o)
		if K[scene] >= 0 then
			o.At = K[scene]
			table.insert(shots, o)
		end
	end
	local function cue(t, o)
		if t >= 0 then
			o.At = t
			table.insert(cues, o)
		end
	end
	local function sound(scene, dt, key, opts)
		if K[scene] >= 0 then
			cue(K[scene] + dt, { Sfx = key, Opts = opts })
		end
	end
	local function act(scene, dt, pose, blend)
		if K[scene] >= 0 then
			table.insert(track, { K[scene] + dt, pose, blend })
		end
	end
	local function on(scene, dt, fn, keep)
		if K[scene] >= 0 then
			cue(K[scene] + dt, { Do = fn, Keep = keep })
		end
	end

	-- the pictures
	shot("walk", { Cam = { V(-1.7, 4, 31), V(-1.2, 4.3, 28.4) }, Look = { V(0.1, 4.5, 15), V(0.3, 4.8, 8) }, Mm = { 38, 42 }, Hand = 0.25, Grade = { Tint = rgb(250, 246, 255), Contrast = 0.06, Saturation = -0.12, In = 0 } })
	shot("see", { Cam = { V(1.4, 2, -13.8), V(0.8, 2.3, -12.2) }, Look = { V(0.1, 5.9, 0), V(0, 5.8, 0) }, Mm = { 36, 40 }, Hand = 0.2 })
	shot("turn", { Cam = { V(0.6, 1.6, -20.5), V(0, 2.4, -18) }, Look = { V(0, 12, 25), V(0, 13.6, 25) }, Mm = 29, Hand = 0.15 })
	shot("whirl", { Cam = { V(2, 0.7, 5.6), V(1.2, 0.6, 4.7) }, Look = { V(-0.3, 5.6, -1), V(0, 6.6, -0.8) }, Mm = { 19, 21 }, Roll = { 0, 9 }, Hand = 0.3 })
	shot("dark", { Cam = { V(-0.8, 3, -9.6), V(-0.5, 3.1, -10.6), V(0.2, 3.6, -17.6) }, Look = { V(0, 4, 0), V(0, 4.2, 0), V(0, 5.8, 0) }, Mm = 35, Hand = 0.12, Ease = "InOut", Grade = { Tint = WHITE, Contrast = 0.04, Saturation = 0, In = 0 } })
	local eye, at = camOut(w, K)
	shot("out", { Cam = eye, Look = at, Mm = 32, Hand = 0.15, Grade = { Tint = rgb(250, 246, 255), Contrast = 0.08, Saturation = -0.05, In = 0 } })
	if w.Calm then -- a camera that stands still must go nearer with a cut
		table.insert(shots, { At = K.dive, Cam = { V(-1.6, 1.9, -15), V(-1.2, 1.9, -13.6) }, Look = { V(0, 5.6, 0), V(0, 5, 0) }, Mm = 30, Hand = 0 })
	end
	shot("A", { Cam = { V(21.2, 2.7, 14.6), V(19.8, 3.2, 12.8) }, Look = { V(18.8, 4.6, -1.5), V(18.4, 5, -1.5) }, Mm = 33, Hand = 0.2 })
	shot("B", { Cam = { V(-7.4, 15.2, 4.2), V(-8.8, 16.6, 6.4) }, Look = { V(-10, 19.4, 25), V(-10.4, 19.6, 25) }, Mm = 36, Hand = 0.2 })
	shot("C", { Cam = { V(1.7, 0.9, -9.4), V(1, 1.2, -10.8) }, Look = { V(0.2, 3.2, 0), V(0, 5.2, 0) }, Mm = 22, Hand = 0.2 })
	shot("hero", { Cam = { V(-0.7, 0.6, -15.8), V(0, 0.85, -14.2) }, Look = { V(0, 4.8, 0), V(0, 4.9, 0) }, Mm = 27, Hand = 0.12 })

	-- what he does
	act("walk", 0, "ravWalk", 0.01)
	act("walk", K.pass + 0.38, "ravStop", 0.2)
	act("see", 0, "shiver", 0.15)
	act("see", 0.6, "ravHark", 0.2)
	act("see", 1.12, "ravPhew", 0.25)
	act("see", 1.44, "ravFreeze", 0.1)
	act("turn", 0, "ravFreeze", 0.1)
	act("turn", K.rise - K.turn + 0.1, "ravLean", 0.25)
	act("whirl", 0, "ravUp", 0.01)
	act("whirl", (K.dark - K.whirl) * 0.56, "crouchHide", 0.2)
	act("dark", 0, "crouchSmall", 0.01)
	act("dark", 0.5, "ravPeep", 0.35)
	act("dark", 0.92, "ravReach", 0.4)
	act("dark", (K.out - K.dark) * 0.66, "ravNod", 0.3)
	act("out", 0, "crouchSmall", 0.01)
	act("out", K.wear - K.out - 0.06, "ravOpen", 0.14)
	act("A", 0, "ravCloak", 0.01)
	act("A", 0.66, "ravAlong", 0.35)
	act("B", 0, "ravPerch", 0.01)
	act("B", 0.62, "ravPerchSee", 0.35)
	act("B", K.C - K.B - 0.34, "ravLeap", 0.14)
	act("C", 0, "ravCandle", 0.01)
	act("C", 0.4, "ravWide", 0.22)
	act("C", K.hero - K.C - 0.34, "ravBeat", 0.14)
	act("hero", 0, "ravLast", 0.01)
	act("hero", if w.Short then 0.95 else 1.55, "ravWell", 0.25)

	-- what one hears
	cue(0, { Sfx = "BedRavens" })
	cue(0, { Sfx = "CueRavens", Opts = { Land = K.open } })
	sound("walk", 0.95, "RavenCaw", { Volume = 0.45, Pitch = 0.9 })
	sound("walk", K.pass, "WingFlap", { Volume = 0.7 })
	sound("walk", K.pass + 0.2, "WhooshBy", { Volume = 0.8, Pitch = 0.8 })
	sound("walk", K.pass + 0.6, "FeatherFlutter", { Volume = 0.6 })
	for i, dt in { 0.5, 0.95, 1.2, 1.38 } do
		sound("see", dt, if i == 4 then "WingFlapBig" else "FeatherFlutter", { Volume = 0.35 + 0.1 * i, Pitch = 1.15 - 0.08 * i })
	end
	sound("see", 1.46, "BodyThud", { Volume = 0.3, Pitch = 1.5 })
	sound("see", 2.02, "CrystalRing", { Volume = 0.6, Pitch = 1.3 })
	sound("see", 2.2, "RavenCaw", { Volume = 0.8, Pitch = 1.15 })
	sound("see", 2.25, "WingFlap", { Volume = 0.7 })
	sound("turn", 0, "Hush", { For = K.rise - K.turn })
	sound("turn", K.eyes - K.turn, "EyeOpen")
	sound("turn", K.rise - K.turn, "RavenFlock")
	sound("turn", K.rise - K.turn + 0.3, "WhooshBig", { Volume = 0.7, Pitch = 0.8 })
	if w.Short then
		sound("whirl", 0, "RavenFlock")
	end
	sound("whirl", 0, "StormGust", { Volume = 0.6 })
	sound("whirl", 0, "RiserReverse", { Land = K.dark - K.whirl, Volume = 0.8 })
	sound("dark", 0.1, "Heartbeat", { Volume = 1.2 })
	sound("dark", 0.38, "EyeOpen", { Volume = 0.8, Pitch = 1.1 })
	sound("dark", 0.8, "Heartbeat", { Volume = 1.2 })
	sound("dark", 0.95, "FeatherFlutter", { Volume = 0.6 })
	sound("dark", (K.out - K.dark) * 0.64, "SparkleRise", { Volume = 0.8, Pitch = 0.8 })
	sound("dark", (K.out - K.dark) * 0.64, "Charge", { Land = (K.out - K.dark) * 0.36, Volume = 0.5 })
	sound("out", 0, "Hush", { For = K.open - K.out })
	sound("out", K.open - K.out, "RavenFlock", { Volume = 1.2 })
	sound("out", K.open - K.out + 0.04, "HitBraam", { Volume = 0.7 })
	sound("out", K.wide - K.out + 0.02, "WingFlapBig", { Volume = 1.1, Pitch = 0.7 })
	sound("out", K.dive - K.out, "WhooshFast", { Land = K.wear - K.dive })
	sound("out", K.wear - K.out, "WingUnfurl")
	sound("out", K.wear - K.out, "HitMagic", { Volume = 0.8, Pitch = 0.85 })
	for _, s in { "A", "B", "C" } do
		sound(s, 0, "ShadowStep")
	end
	sound("A", 0.62, "ClothRush", { Volume = 0.6 })
	sound("B", 0.66, "ClothRush", { Volume = 0.6, Pitch = 1.1 })
	sound("B", K.C - K.B - 0.34, "WhooshBig", { Volume = 0.7 })
	sound("C", 0.34, "WingUnfurl", { Volume = 0.8, Pitch = 1.1 })
	sound("C", K.hero - K.C - 0.3, "WingFlapBig", { Volume = 1.1 })
	sound("hero", 0, "BellToll", { Volume = 0.7, Pitch = 0.8 })
	sound("hero", 0.3, "EyeOpen", { Volume = 0.5, Pitch = 1.2 })
	sound("hero", if w.Short then 0.8 else 1.2, "RavenCaw", { Volume = 0.9, Pitch = 1.25 })
	for i, b in w.brings do
		sound(b[1], b[2], "WingFlap", { Volume = 0.5, Pitch = 1.2 })
		on(b[1], b[2] + b[6], function()
			w.deck.count(i, 0.45)
			w.Sfx("RevealPop", { Volume = 0.4, Pitch = 0.95 + 0.1 * i })
		end)
	end

	-- what flies about
	local black = Sets.Flutter(TX.feather, 15, 0.8, 30, INK)
	local function feathers(at, speed)
		FX.Burst("ravFeathers", function()
			return { black }
		end, CF(at), INK, speed or 1)
	end
	on("walk", K.pass + 0.45, function()
		feathers(w.P(-2.6, 6.2, 19), 0.5)
	end)
	on("out", K.open - K.out, function() -- the mist rolls away from it
		FX.Ring({ At = w.P(0, 0.4, 0), R0 = 4, R1 = 60, Sec = 0.9, H = 2.6, Color = WHITE, Floor = true })
		FX.Dust({ At = w.P(0, 0.2, 9), N = 10, R = 5, Out = 0, S0 = 2.2, S1 = 3.6, Life = 1.3, Color = MIST, Alpha = 0.3, Rise = 0.4 }) -- a pale patch behind him
		w.Shake(0.6, 0.4)
	end)
	on("out", K.wear - K.out, function()
		feathers(w.P(0, 4.2, 0.6), 1.3)
		FX.Ring({ At = w.P(0, 0.2, 0), R0 = 2, R1 = 26, Sec = 0.5, H = 1.6, Color = WHITE, Floor = true })
		w.Shake(0.8, 0.35)
	end)
	on("A", 0.05, function()
		feathers((w.Space * CF(PILLAR + V(1.6, 3, -1.5))).Position, 0.8)
	end)
	on("A", K.B - K.A - 0.26, function()
		feathers(me.Torso.Position, 0.8)
	end)
	on("B", 0.02, function()
		feathers((w.Space * CF(RIB + V(0, 2.4, 0))).Position, 0.8)
	end)
	on("C", 0.06, function()
		feathers(w.P(0, 1, 0), 1)
		FX.Ring({ At = w.P(0, 0.2, 0), R0 = 2.5, R1 = 16, Sec = 0.6, H = 1.4, Color = WHITE, Floor = true })
	end)
	on("C", K.hero - K.C - 0.24, function()
		feathers(w.P(0, 4, 0.8), 1.4)
		FX.Ring({ At = w.P(0, 0.2, 0), R0 = 3, R1 = 40, Sec = 0.6, H = 2, Color = WHITE, Floor = true })
		w.Shake(0.5, 0.3)
	end)
	cue(K.hero, { Keep = true, Do = function(film)
		if film.T > K.hero + 0.3 then -- a skip lands here
			w.deck.final()
			for i, b in w.brings do
				w.deck.cards[i].holder.Position = UDim2.fromScale(b[3], b[4])
			end
		end
	end })
	cue(K.hero + (if w.Short then 0.35 else 0.75), { Keep = true, Do = function()
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = MAGENTA, At = UDim2.fromScale(0.815, 0.58), Size = UDim2.fromScale(0.34, 0.24) })
	end })

	return {
		Length = K.Length, Settle = K.hero + 0.4, Shots = shots, Cues = cues, Pace = 1, Track = track,
		Slow = { { At = K.wide - 0.06, Speed = 0.2, For = K.slow, In = 0.12, Out = 0.12 } },
		Look = { Sky = 1, Turn = 0, -- never seen, the mist hides it; it gives far things their tint, and the violet one of this section made the mist purple
			 Haze = MIST, Cloud = MIST:Lerp(WHITE, 0.3), Light = SKIES.mist },
		Start = function()
			-- without the light a sky throws on things: black stays black
			w.env = { Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale }
			Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = 0, 0
			me:Wear(tier)
			me:ShowWings(false)
			me:Mode("idle")
			FX.Air({ tex = TX.feather, life = NumberRange.new(4, 6), size = FXKit.seq({ 0.6 }, 0.25), alpha = FXKit.fade(0.05, 0.1, 0.8), color = ColorSequence.new(INK), rate = 7, speed = NumberRange.new(0.5, 2), accel = V(-0.8, -1.4, 0), spin = NumberRange.new(-70, 70),
				light = 0, Box = V(54, 34, 50) })
		end,
	}
end

------------------------------------------------------------------------------------------------------------ where everything is at a second

local WHEEL = { walk = V(-46, 34, -170), A = V(30, 40, -150), B = V(18, 56, 150), C = V(0, 50, 120), hero = V(0, 34, 130) } -- the far ones wheel round there
-- the black sun hangs behind a point as seen from the lens: how many times as far off, and how large it looks there
local SUNS = { walk = { head = V(-9.6, 10.4, -10), ratio = 1.72, R = 3 }, turn = { head = WINDOW, ratio = 1.2, R = 2.15 }, out = { head = V(0, 10.6, 0), to = V(0, 4.85, 0), ratio = 1.3, R = 8.4, R1 = 3.3 }, hero = { head = V(0, 4.85, 0.5), ratio = 3, R = 3.3 } }

-- one of the flock: its place in the set, its size, flap and sweep of its wings, how far they are shut, how far its eyes are open; nil = nowhere to be seen
local function flock(S, K, scene, T, i, seats)
	local r, q = S.r[i], S.q[i]
	local beat = sin(T * (15 + 4 * r) + i * 2.4)
	if scene == "see" or scene == "turn" then
		local P, off = S.perch[i], K.rise + 0.4 * r
		if P and T < off then
			local land = K.see + S.land[i]
			local s = span(T, land - 0.7, land)
			if s <= 0 then
				return nil
			elseif s < 1 then
				local from, to, e = P + V((q - 0.5) * 30, 9 + 6 * r, 22), P + V(0, 0.6, 0), 1 - (1 - s) ^ 2
				return along(from:Lerp(to, e) + UP * (2 * sin(e * pi)), (to - from) * V(1, 0.5, 1)) * ANG(0.6 * e, 0, 0), 1.25, beat * 0.75, 0.15, smooth(span(s, 0.86, 1)), 0
			end
			-- now and then one looks elsewhere; then all of them look at him, and open their eyes
			local turn = math.clamp(sin(T * 1.3 + i * 2.1) * 3, -1, 1) * 0.6 * (1 - smooth(span(T, K.eyes - 0.3, K.eyes)))
			return along(P + UP * 0.5, V(-P.X, 0, -P.Z)) * ANG(0, turn, 0) * ANG(0.28, 0, 0), 1.25, 0, 0, 1, span(T, K.eyes + 0.12 * q, K.eyes + 0.12 * q + 0.15)
		end
		local s = span(T, off, off + 0.9)
		if s <= 0 or s >= 1 then
			return nil
		end
		P = P or V((q - 0.5) * 60, 5 + 8 * r, 36)
		local at, dir = curve(P, P + V(0, 7, -2), V(P.X * 0.4 + (q - 0.5) * 8, 10 + 6 * r, 3), V((q - 0.5) * 24, 2.5 + 8 * r, -24), s ^ 1.35)
		return along(at, dir), 1.35, beat * 0.8, 0.2, 1 - smooth(span(s, 0, 0.12)), 1
	elseif scene == "whirl" then -- round and round him, and the hole above him goes to
		local u, t = smooth(span(T, K.whirl - 0.2, K.dark - 0.22)), T - K.whirl
		local top, wide = cos(rad(62 * (1 - u))), 19 + (8.6 - 19) * u + (r - 0.5) * 3
		local y = top + (-0.07 - top) * (i - 0.5) / S.n
		local a, out = i * 2.39996 + 1.25 * t + 0.45 * t * t + 0.3 * q * t, math.sqrt(1 - y * y)
		local n = V(out * cos(a), y, out * sin(a))
		return along(n * wide + UP * 0.8, V(-sin(a), 0.14 * sin(T * 2 + i), cos(a)), UP - n * 0.5), (1.3 + 0.5 * u) * S.big, beat * 0.6, 0.25, 0, 1
	elseif scene == "out" then -- a ball that breathes in, then two wings, then his
		if T >= K.wear then
			return nil
		end
		local y, a = 1 - 2 * (i - 0.5) / S.n, i * 2.39996 + 1.7 * (T - K.out)
		local out, wide = math.sqrt(1 - y * y), 5.7 * (1 - 0.16 * smooth(span(T, K.out + 0.05, K.open))) * (0.92 + 0.16 * r)
		local n = V(out * cos(a), y, out * sin(a))
		local at, dir, up = V(n.X * wide, math.max(n.Y * wide + 5.2, 0.4), n.Z * wide), V(-sin(a), 0.1, cos(a)), UP - n * 0.5
		local slot = SLOTS[(i + 1) // 2]
		if T < K.open or not slot then
			return along(at, dir, up), 1.5 * S.big, beat * 0.6, 0.25, 0, 1
		end
		local side, far = if i % 2 == 0 then 1 else -1, slot.at.Magnitude / 9
		local s = span(T, K.open + 0.15 * far, K.open + 0.15 * far + (K.wide - K.open) * 0.8)
		local dive = smooth(span(T, K.dive, K.wear))
		local fan = rad(8 + 26 * sin(pi * span(T, K.wide - 0.05, K.dive + 0.1))) -- one slow beat: the tips come forward
		local function bend(x, y1)
			return V(side * x * cos(fan), y1, -x * sin(fan))
		end
		local goal = V(0, 6.3, 1.4):Lerp(V(0, 4, 0.9), dive) + bend(slot.at.X, slot.at.Y * (if slot.at.Y < 0 then 0.55 else 1)) * (3.15 + (0.9 - 3.15) * dive)
		local turned = along(at, dir, up):Lerp(along(goal, bend(slot.way.X, slot.way.Y), V(-side * sin(fan), 0, -cos(fan))), smooth(s))
		local e = smooth(s)
		return turned.Rotation + at:Lerp(goal, over(s)) + V(0, 3, -5) * sin(pi * s), (1.5 + (slot.k - 1.5) * e) * (1 - 0.78 * dive) * S.big, 0.12 * sin(T * 5 + far * 4) * (if slot.shut then 0 else 1) + beat * 0.5 * (1 - s), 0.25 + 0.8 * e, if slot.shut then e else 0, 1
	end
	local seat = seats and seats[i]
	if seat then
		return seat.cf, seat.k, seat.flap or 0, 0, seat.shut or 1, seat.eye or 0
	elseif not WHEEL[scene] or scene == "walk" and i > 18 then
		return nil
	end
	local a, c = i * 2.39996 + 0.4 * T * (0.8 + 0.4 * q), WHEEL[scene]
	local wide = 14 + 30 * r
	return along(c + V(wide * cos(a), (q - 0.5) * 26 + 3 * sin(a * 2), 0.6 * wide * sin(a)), V(-sin(a), 0.05, 0.6 * cos(a))), 1.6, beat * 0.55, 0.1, 0, 0
end

-- who sits where beside him: a flight there, then it sits; tilt = the head on one side, all of them at once
local function seatsOf(w, S, K, scene, T)
	local out, me = {}, w.Me
	if scene == "B" then
		local tilt, duck = 0.42 * smooth(span(T, K.B + 0.25, K.B + 0.45)) * (1 - smooth(span(T, K.B + 0.6, K.B + 0.75))), smooth(span(T, K.B + 0.7, K.B + 0.95))
		for i, p in BESIDE do
			local at = V(p[1], p[2] + 0.5 - 0.25 * duck, p[3])
			out[i] = { cf = along(at, V(-10.2 - at.X, 0, -14)) * ANG(0, 0.25 * sin(i * 2.7), 0) * ANG(0.28 - 0.4 * duck, 0, tilt), k = 1.2, eye = 1 }
		end
	elseif scene == "hero" then
		local pace = if w.Short then 0.6 else 1
		local places = table.clone(AROUND)
		for _, j in me.joints do -- on the wrists of his wings, and farther out on them
			if j.outer and j.m.Part1 and j.m.Part1.Name:find("Top", 1, true) then
				local root = j.m.Part1.CFrame * j.m.C1
				for k, o in { V(0, 0.62, 0), V(1.25, 2.45, 0) } do
					local at = w.Space:PointToObjectSpace(root.Position + V(o.X * (if j.left then -1 else 1), o.Y, -0.2))
					table.insert(places, { at.X, at.Y - 0.3, at.Z, 0.7 - 0.1 * k, true })
				end
			end
		end
		for i, p in places do
			local land = K.hero + 0.13 * i * pace -- the first sit there already, the last come down on his wings
			local s, k = if p[5] then span(T, land - 0.6, land) else 1, p[4]
			local to = V(p[1], p[2] + 0.42 * k, p[3])
			local look = along(to, if p[5] then V(-to.X * 0.5, 0, -12) else V(-to.X, 0, -0.75 * math.abs(to.X))) * ANG(0, 0.2 * sin(i * 1.9), 0) * ANG(0.28, 0, 0) -- those on the ground half from the side: a beak, not a thumb
			if s < 1 then
				local from, e = to + V(to.X * 0.8 + 3 * sin(i * 3), 9, 14), 1 - (1 - s) ^ 2
				out[i] = { cf = along(from:Lerp(to + UP * 0.2, e), to - from):Lerp(look, e * e).Rotation + from:Lerp(to + UP * 0.2 * (1 - e), e), k = k, flap = 0.75 * sin(T * 21 + i), shut = smooth(span(s, 0.85, 1)), eye = 0 }
			else
				local open = K.hero + (0.25 + 0.14 * i) * pace -- one after another
				out[i] = { cf = look, k = k, eye = span(T, open, open + 0.15), glare = if p[5] then 1.9 else 1.3 }
			end
		end
	end
	return out
end

-- the one with the tuft (world space): the same as pose() takes. gem = the green light is in its beak
local function thief(w, S, K, scene, T, view, high, wide)
	local me = w.Me
	local beat, fast = 0.75 * sin(T * 21), 0.8 * sin(T * 26)
	local head = me.Head.Position + UP * (me.Head.Size.Y / 2)
	if scene == "walk" then
		local k = 0.85
		local seat = (BOUGH * CF(-0.3, 0, 0)).Position + UP * 0.72
		local s = span(T, K.pass, K.pass + 0.52)
		if s <= 0 then -- it looks after him
			local turn = 0.35 - 1.5 * smooth(span(T, 0.7, 1.05))
			return w.Space * along(seat, V(-1, 0, 0.12)) * ANG(0.35, 0, 0), k, 0, 0, 1, 1, ANG(-0.2, turn, 0)
		end
		local at, dir = curve(seat, V(1.6, 6.8, 23), V(-0.4, 5, 26.2), V(-10, 5.2, 25.6), s)
		return w.Space * along(at, dir), k, beat, 0.15, 1 - smooth(span(s, 0, 0.12)), 1, nil
	elseif scene == "see" or scene == "turn" and T < K.rise + 0.15 then
		local t = T - K.see
		if t < 0.9 then
			return nil
		end
		local on = head + UP * 0.64
		if t < 1.44 then
			local s = span(t, 0.9, 1.44)
			local e = 1 - (1 - s) ^ 2
			return along((on + V(3, 9, 9)):Lerp(on, e), V(-0.3, -0.4, -1)) * ANG(0.7 * e, 0, 0), 0.75, fast, 0.1, smooth(span(s, 0.88, 1)), 1, ANG(-0.5 * e, 0, 0)
		elseif t < 2.24 then -- it makes itself at home, finds the light beside his ear, and has it
			local bow = smooth(span(t, 1.76, 1.98)) * (1 - smooth(span(t, 2.06, 2.2)))
			local turn = -1.15 * bow + 0.7 * sin(span(t, 1.46, 1.76) * 2 * pi)
			return CF(on + V(0.42 * bow, -0.05 * bow, 0)) * ANG(0, turn * (if bow > 0 then 1 else 0.3), 0) * ANG(0.35 - 1.05 * bow, 0, 0), 0.75, 0.3 * bow * sin(t * 30), 0, 1 - 0.4 * bow, 1, ANG(-0.35 - 0.25 * bow, if bow > 0 then 0 else turn, 0)
		end
		local s = span(t, 2.24, 3.05)
		local top = w.Space * (GABLE + UP * 0.95)
		if s < 1 then
			local at, dir = curve(on, on + V(0, 5, 3), top + V(0, 6, -4), top, smooth(s))
			return along(at, dir), 0.75 + 0.45 * s, beat, 0.1, smooth(span(s, 0.9, 1)), 1, nil
		end
		return along(top, V(0, 0, -1)) * ANG(0.35, 0, 0), 1.2, 0, 0, 1, 1, ANG(-0.55, 0, 0)
	elseif scene == "dark" then
		local s = span(T, K.dark + 0.92, K.dark + 1.36)
		if s <= 0 then
			return nil
		end
		local on = me.Hand.Position + V(0, 0.82, -0.1)
		local way = V(-0.75, 0, 0.75)
		if s < 1 then
			local e = 1 - (1 - s) ^ 2
			return along((on + V(-5, 5, 3)):Lerp(on, e), V(1, -0.4, -0.3):Lerp(way, e * e)) * ANG(0.6 * e, 0, 0), 0.8, beat, 0.1, smooth(span(s, 0.88, 1)), 1, nil
		end
		local bow = smooth(span(T, K.dark + (K.out - K.dark) * 0.6, K.dark + (K.out - K.dark) * 0.72))
		return along(on, way) * ANG(0.35 - 0.5 * bow, 0, 0), 0.8, 0, 0, 1, 1 - 0.75 * bow, ANG(-0.25 - 0.55 * bow, 0, 0)
	end
	if w.Calm and scene ~= "hero" then
		return nil
	end
	for _, b in w.brings do -- a stat in its claws: it hangs in the picture, so the bird does too
		local t = T - K[b[1]] - b[2]
		local go = span(t, b[6] + b[7], b[6] + b[7] + (if w.Short then 0.3 else 0.55))
		if b[1] == scene and t >= 0 and go < 1 and not w.Calm then
			local e, k = 1 - (1 - span(t, 0, b[6])) ^ 3, 0.4
			local x, y = b[3] + b[5] * (1 - e) * 0.62 + b[5] * go * go * 0.7, b[4] - (1 - e) * 0.34 - 0.05 * wide / high - go ^ 1.4 * 0.75
			local way = V(-b[5], -0.15, 0.7):Lerp(V(-b[5] * 0.4, 0.1, 1), e):Lerp(V(b[5], 0.7, -0.4), smooth(go * 3))
			return along(view * V((x - 0.5) * wide, (0.5 - y) * high + 0.87 * k - 0.06, -8), view:VectorToWorldSpace(way), view.UpVector) * ANG(0.35, 0, 0), k, fast, 0.05, 0, 1, ANG(-0.3, 0, 0)
		end
	end
	if scene == "hero" then -- and it comes back to his head, with the light
		local t0 = K.hero + (if w.Short then 0.36 else 0.75)
		local s = span(T, t0, t0 + 0.42)
		if s <= 0 then
			return nil
		end
		local on = head + UP * 0.68
		if s < 1 then
			local e = 1 - (1 - s) ^ 2
			return along((on + V(-5, 7, 3)):Lerp(on, e), V(0.6, -0.4, -0.7):Lerp(V(0, 0, -1), e)) * ANG(0.7 * e, 0, 0), 0.8, fast, 0.1, smooth(span(s, 0.88, 1)), 1, ANG(-0.5 * e, 0, 0)
		end
		local look = span(T, t0 + 0.5, t0 + 0.7) -- down at him
		return along(on, V(0.12, 0, -1)) * ANG(0.35 - 0.25 * look, 0, 0), 0.8, 0, 0, 1, 1, ANG(-0.4 - 0.45 * look, 0, 0.3 * look)
	end
	return nil
end

-- where he stands (his feet, set space), which way he looks (degrees, 0 = -z), and how his wings are bent (left, right)
local function stand(w, K, scene, T)
	local me = w.Me
	if scene == "walk" then
		local s = span(T, 0, K.pass + 0.55)
		return V(-0.5, 0, 11 - 8.6 * (s * (1.35 - 0.35 * s))), 0
	elseif scene == "see" then
		return ZERO, 180 * smooth(span(T, K.turn - 0.26, K.turn + 0.12))
	elseif scene == "turn" then
		return ZERO, 180 * smooth(span(T, K.turn - 0.26, K.turn + 0.12))
	elseif scene == "whirl" then
		return ZERO, 180
	elseif scene == "dark" then
		return ZERO, 0
	elseif scene == "out" then
		local o = 1 - over(span(T, K.wear - 0.02, K.wear + 0.26)) -- they snap open
		local b = { -26 * o - 4, 74 * o - 6, -20 * o - 2, 60 * o - 8 }
		return ZERO, -4, b, b
	elseif scene == "A" then
		local s, c = smooth(span(T, K.A + 0.02, K.A + 0.42)), 1 - over(span(T, K.A + 0.66, K.A + 1.06))
		local at = V(14, 0, -6.6):Lerp(V(18, 0, -1.2), s) - UP * (7.5 * span(T, K.B - 0.22, K.B) ^ 1.6)
		return at, 180 - 9, { -16 * c - 4, -82 * c - 4, -8 * c, -66 * c - 4 }, { -24, 48, -14, 40 }
	elseif scene == "B" then
		local s, c = smooth(span(T, K.B, K.B + 0.14)), 1 - over(span(T, K.B + 0.64, K.B + 1.02))
		return RIB - UP * (2.2 * (1 - s)), -7, { 6, 34, 4, 26 }, { 6 * c - 16, 34 * c - 8, 4 * c - 6, 26 * c - 6 }
	elseif scene == "C" then
		local s, o = span(T, K.C + 0.03, K.C + 0.36), 1 - over(span(T, K.C + 0.34, K.C + 0.72))
		local beat = sin(pi * span(T, K.hero - 0.42, K.hero + 0.02))
		local b = { -10 * o + 4 - 34 * beat, -84 * o - 6 - 14 * beat, -6 * o + 4 - 26 * beat, -70 * o - 8 }
		return V(0, -7.6 * (1 - over(s)), 0), 5, b, b
	end
	local b = { 5 + 1.5 * sin(T * 2), -9, 4 + 2 * sin(T * 2 - 0.6), -10 }
	return ZERO, 0, b, b
end

function X.Step(w, film, dt)
	local T, K, me, S = film.T, w.K, w.Me, w.Set
	local P, scene = w.P, sceneAt(w.K, film.T)
	if scene ~= S.scene then
		local was = S.scene
		S.scene = scene
		if scene == "dark" or was == "dark" then
			Sets.Look({ Light = if scene ~= "dark" then SKIES.mist elseif w.Short then SKIES.dim else SKIES.dark }, 0)
		end
		w.Show(S.bough, scene == "walk")
		w.Show(S.wood, scene == "walk")
		w.Show(S.court, scene == "see" or scene == "turn" or scene == "B")
		w.Show(S.beside, scene == "see" or scene == "turn")
		w.Show(S.lone, scene == "A")
		w.Show(S.rest, scene == "C" or scene == "hero")
		S.bands[1][1].Set(MIST:Lerp(WHITE, 0.25), if scene == "out" or scene == "dark" then 0 else S.bands[1][2]) -- it would lie before a lens that stands outside it
		S.halo.Transparency, S.halo.Color = NumberSequence.new(if scene == "whirl" then 0 else 0.3), ColorSequence.new(if scene == "whirl" then rgb(226, 216, 244) else rgb(255, 150, 240))
		for _, l in S.lines do
			l.Enabled = false
		end
	end
	local view, fov = film:View()
	local size = workspace.CurrentCamera.ViewportSize
	local high = 16 * math.tan(rad(fov) / 2) -- the picture at 8 studs from the lens
	local wide = high * size.X / size.Y

	-- him
	local at, turn, bendL, bendR = stand(w, K, scene, T)
	local leap = if scene == "B" then span(T, K.C - 0.32, K.C - 0.02) else 0
	me.Flying = leap > 0
	if leap > 0 then -- off the arch and over the lens: black
		local from, to = w.Space * (RIB + V(0, 3.4, 0)), view * V(0, 0.2, -1.6)
		me:FlyAt(from:Lerp(to, leap ^ 1.6) + UP * (1.6 * sin(pi * leap)), (to - from) * V(1, 0, 1), 0, 22)
		local shut = smooth(span(leap, 0.5, 1)) -- they close round the lens; the next picture begins with them closed
		bendL, bendR = { 4, -12 - 60 * shut, 4, -10 - 60 * shut }, { 4, -12 - 60 * shut, 4, -10 - 60 * shut }
	else
		me.Feet = w.Space * CF(at) * ANG(0, rad(turn), 0)
	end
	me.Grounded = at.Y >= 0 and leap <= 0
	me:ShowWings(T >= K.wear)
	me:Bend(bendL, bendR)
	if scene == "walk" then -- tired steps
		local a, p = 1 - smooth(span(T, K.pass + 0.3, K.pass + 0.55)), T * 2 * pi * 1.25
		me.Extra = { LLeg = V(rad(30) * sin(p) * a, 0, 0), RLeg = V(-rad(30) * sin(p) * a, 0, 0), LKnee = V(-rad(34) * math.max(cos(p), 0) * a, 0, 0), RKnee = V(-rad(34) * math.max(-cos(p), 0) * a, 0, 0),
			LArm = V(-rad(16) * sin(p) * a, 0, 0), RArm = V(rad(16) * sin(p) * a, 0, 0), Waist = V(0, 0, rad(3) * sin(p) * a) }
	elseif scene == "B" then -- his head on one side, and theirs
		local tilt = smooth(span(T, K.B + 0.25, K.B + 0.45)) * (1 - smooth(span(T, K.B + 0.6, K.B + 0.75)))
		me.Extra = { Neck = V(0, 0, rad(-24) * tilt) }
	else
		me.Extra = nil
	end
	local t = T - K[scene]
	me.Look = if scene == "walk" then (if T > K.pass + 0.4 then P(-12, 5.5, 8) else nil)
		elseif scene == "see" then (if t < 0.6 then nil elseif t < 0.98 then P(9, 5, -7) elseif t < 1.36 then P(-9, 5, -7) elseif t < 1.7 then P(0, 5, -14) else P(1, 13, -5))
		elseif scene == "turn" then w.Space * WINDOW
		elseif scene == "whirl" then P(-2.5, 7.4, 15)
		elseif scene == "dark" then (if t < 0.45 then P(0, 0, -6) elseif t < 0.95 then P(EYES[1][1], EYES[1][2], -3) else me.Hand.Position + UP * 0.8)
		elseif scene == "out" then (if T < K.wear + 0.3 then P(0, 7, -16) else me:Tip(false))
		elseif scene == "A" then (if t < 0.62 then view.Position else me:Tip(true))
		elseif scene == "B" then (if t < 0.62 or leap > 0 then view.Position else me:Tip(false))
		elseif scene == "C" then (if t < 0.5 then P(0, 8, -8) elseif t < 0.9 then me:Tip(true) else me:Tip(false))
		else (if t < 0.45 then me:Tip(true) elseif t > (if w.Short then 0.62 else 1.05) and t < (if w.Short then 0.92 else 1.5) then P(0.8, 8.6, -8) else view.Position)

	-- the ravens
	local seats = seatsOf(w, S, K, scene, T)
	for i, b in S.birds do
		local cf, k, flap, sweep, shut, eye = flock(S, K, scene, T, i, seats)
		glare = if seats[i] and seats[i].glare then seats[i].glare elseif scene == "see" or scene == "turn" then 2.4 elseif scene == "A" or scene == "B" then 1.4 else 1
		if cf then
			cf = w.Space * cf
			pose(b, cf, k, flap, sweep, shut, eye)
		else
			pose(b, w.Space * CF(0, -400, 0), b.k or 1, 0, 0, 0, 0)
		end
	end
	local cf, k, flap, sweep, shut, eye, head = thief(w, S, K, scene, T, view, high, wide)
	S.thiefOn, glare = cf ~= nil, 1.15
	pose(S.thief, cf or w.Space * CF(0, -400, 0), k or S.thief.k or 1, flap or 0, sweep or 0, shut or 0, eye or 0, head)

	-- the black sun
	local sun, far = SUNS[scene], w.Space * CF(0, -400, 0)
	local glow, wideGlow = nil, 0
	if scene == "whirl" then -- the hole of light above him
		glow, wideGlow = P(0, 52, 0), 46 * (1 - 0.7 * smooth(span(T, K.whirl, K.dark)))
	end
	if sun then
		local near = if sun.to then smooth(span(T, K.dive - 0.05, K.wear + 0.12)) else 0 -- behind the ball and the giant wings, then round his head
		local ratio = sun.ratio * (1 + 1.6 * near)
		local c = view.Position + (w.Space * (if sun.to then sun.head:Lerp(sun.to, near) else sun.head) - view.Position) * ratio
		local s = math.floor((if sun.to then sun.R + (sun.R1 - sun.R) * near else sun.R) * ratio * 20 + 0.5) / 200
		if s ~= S.sunSize then
			S.sunSize, S.disc.p.Size, S.ring.p.Size = s, S.disc.size * s, S.ring.size * s
		end
		local face = CFrame.lookAt(c, view.Position)
		put(S.disc.p, face * (S.disc.rel.Rotation + S.disc.rel.Position * s))
		put(S.ring.p, face * ANG(0, 0, 0.06 * T) * (S.ring.rel.Rotation + S.ring.rel.Position * s))
		glow, wideGlow = c + view.LookVector * 2, 19 * s
	else
		put(S.disc.p, far)
		put(S.ring.p, far)
	end
	if glow then
		local side = view.RightVector * wideGlow
		S.halo.Attachment0.WorldPosition, S.halo.Attachment1.WorldPosition = glow - side, glow + side
		S.halo.Width0, S.halo.Width1, S.halo.TextureLength = 2 * wideGlow, 2 * wideGlow, 2 * wideGlow
	end
	S.halo.Enabled = glow ~= nil

	-- the dark: it closes, eyes open in it, then the wings are drawn
	local black = if scene == "dark" then 1 elseif scene == "whirl" then smooth(span(T, K.dark - 0.34, K.dark - 0.04)) else 0
	if black ~= S.black then
		S.black = black
		for _, p in S.box do
			p.Transparency = 1 - black
		end
	end
	local whole = K.out - K.dark
	for i, e in S.eyes do
		local open = 0
		if scene == "dark" then
			local t0 = if i == 1 then 0.36 else 0.8 + 0.045 * i
			local shutAt = whole * 0.56 + 0.02 * (i % 3) -- all of them wink once
			open = over(span(t, t0, t0 + 0.22)) * (1 - sin(pi * span(t, shutAt, shutAt + 0.16)))
		end
		if open > 0.02 then
			local q = EYES[i]
			e.p.Size = e.size * V(q[4], q[4] * open, q[4])
			local c = P(q[1], q[2], q[3])
			put(e.p, CFrame.lookAt(c, view.Position) * ANG(0, 0, 0.14 * sin(i * 2.3)))
		else
			put(e.p, far)
		end
	end
	if scene == "dark" then
		local root, n = me.Torso.Position + V(0, 0.55, 1.1), 0
		local function line(a1, b1, wait, arc)
			for side = -1, 1, 2 do
				n += 1
				local beam, u = S.lines[n], smooth(span(t, whole * 0.62 + wait, whole * 0.62 + wait + 0.34))
				beam.Enabled = u > 0
				if u > 0 then
					local a, b = root + V(side * a1.X, a1.Y, 0) * 1.12, root + V(side * b1.X, b1.Y, 0.4) * 1.12
					local d = b - a
					local bow = CFrame.fromAxisAngle(Vector3.zAxis, side * arc)
					beam.Attachment0.WorldCFrame = CFrame.fromMatrix(a, bow * d.Unit, bow * V(-d.Y, d.X, 0).Unit)
					beam.Attachment1.WorldCFrame = CFrame.fromMatrix(a + d * u, bow:Inverse() * d.Unit, bow:Inverse() * V(-d.Y, d.X, 0).Unit)
					beam.CurveSize0, beam.CurveSize1, beam.Width0, beam.Width1 = d.Magnitude * u * 0.34, d.Magnitude * u * 0.34, 0.15, 0.09
				end
			end
		end
		line(V(0.2, 0, 0), V(1.9, 1.6, 0), 0, 0.2)
		line(V(1.9, 1.6, 0), V(3.1, 3.6, 0), 0.12, 0.2)
		for i, q in { { 5.6, 6.9 }, { 6.8, 5.65 }, { 7.4, 4 }, { 7.3, 2.45 }, { 6.6, 0.95 }, { 5.6, -0.3 }, { 4.5, -1.1 } } do
			line(V(1.9, 1.6, 0), V(q[1], q[2], 0), 0.14 + 0.045 * i, 0.27)
			line(V(1.9, 1.6, 0), V(q[1], q[2], 0), 0.14 + 0.045 * i, -0.13)
		end
		for i, q in { { 4.2, -0.8 }, { 4.1, -2.1 }, { 3.2, -3.4 } } do
			line(V(0.9, -1.1, 0), V(q[1], q[2], 0), 0.34 + 0.05 * i, 0.27)
			line(V(0.9, -1.1, 0), V(q[1], q[2], 0), 0.34 + 0.05 * i, -0.13)
		end
	end

	-- his shadow, that he goes into and comes out of
	local pool = if scene == "A" then smooth(span(T, K.B - 0.34, K.B - 0.2)) elseif scene == "C" then 1 - smooth(span(T, K.C + 0.3, K.C + 0.6)) else 0
	if pool ~= S.poolSize then
		S.poolSize, S.pool.Size, S.pool.Transparency = pool, V(0.14, math.max(7 * pool, 0.1), math.max(7 * pool, 0.1)), if pool > 0 then 0 else 1
	end
	put(S.pool, w.Space * CF(at.X, 0.06, at.Z) * ANG(0, 0, pi / 2))

	-- Light that shows him: from before, and a rim from behind. The engine lights nothing with the lamps of a new place for the first four and a half
	-- seconds, then all at once: so they come up slowly after that, and until then everything must be readable without them.
	local lamp = 0.02 + 0.98 * smooth(span(film.Real, 5, 6.4))
	local feet = me.Feet.Position
	local out = view.Position - feet
	out = V(out.X, 0, out.Z).Unit
	local key, rim = S.key, S.rim
	key.Parent.Position, rim.Parent.Position = feet + out * 8 + UP * 6 + view.RightVector * -3, feet - out * 6 + UP * 8.5 + view.RightVector * 2
	key.Color, rim.Color = rgb(236, 226, 255), rgb(255, 196, 255)
	if scene == "dark" then
		local heart = math.max(1 - math.abs(t - 0.16) / 0.3, 1 - math.abs(t - 0.86) / 0.3, 0)
		key.Brightness, rim.Brightness = 0.25 + 0.5 * smooth(span(t, 0.15, 0.4 * whole)) + 0.3 * smooth(heart), 2.6 + 1.6 * smooth(span(t, whole * 0.62, whole))
		rim.Color = MAGENTA
	elseif scene == "whirl" then
		rim.Parent.Position = feet + UP * 13
		key.Brightness, rim.Brightness = 0.7, 1.8 * (1 - 0.7 * smooth(span(T, K.whirl, K.dark)))
	else
		key.Brightness, rim.Brightness = 0.6, 1.1
	end
	key.Brightness *= lamp
	rim.Brightness *= lamp

	-- the stats hang where the raven leaves them, and swing a little
	for i, b in w.brings do
		local since = if K[b[1]] >= 0 then T - K[b[1]] - b[2] else -1
		local c = w.deck.cards[i]
		if since >= 0 and since < 3 then
			local e = if w.Calm then 1 else 1 - (1 - span(since, 0, b[6])) ^ 3
			local free = math.max(since - b[6] - b[7], 0)
			c.free, c.scale.Scale = true, 1
			c.holder.Visible, c.holder.Position = true, UDim2.fromScale(b[3] + b[5] * (1 - e) * 0.62, b[4] - (1 - e) * 0.34)
			c.holder.Rotation = (if i == 2 then 3 else -4) + b[5] * 16 * (1 - e) + (if free > 0 then 7 * math.exp(-4 * free) * cos(13 * free) - 7 * math.exp(-13 * free) else 0)
		end
	end
	flush()
end

function X.Late(w, film)
	local T, K, me, S, old = film.T, w.K, w.Me, w.Set, w.old
	local scene = S.scene
	local worn = scene == "walk" or scene == "see" or scene == "turn" or scene == "whirl"
	old:Show(worn)
	local gem = nil
	if worn then -- they hang, and their light goes out
		local cf = me.Torso.CFrame * old.Attach
		local sway = 4 * sin(T * 3.1)
		old:Pose(cf, -32 + sway, 46, -24 + 0.6 * sway, 28)
		local lit = if w.Short then 0 else 1 - smooth(span(T, 0.5, 2.1))
		if lit ~= S.lit then
			S.lit = lit
			for _, e in old.all do
				if e.glow then
					e.p.Color = DEAD:Lerp(e.color, lit)
					if lit == 0 and e.mat == Enum.Material.Neon then
						e.p.Material = Enum.Material.SmoothPlastic
					end
				end
			end
		end
		for _, e in old.all do
			if e.outer and e.pivot and e.rel0.X > 0 and e.p.Name:find("Top", 1, true) then
				gem = cf * (if e.parent and e.parent.turn then e.parent.turn else CFrame.identity) * e.pivot * CF(0, 0.1, -0.5)
			end
		end
		if scene == "whirl" then -- piece by piece the ravens carry them off
			for i, e in old.all do
				local t0 = K.whirl + 0.2 + 0.06 * (i % 11)
				local u = span(T, t0, t0 + 0.7)
				if u > 0 then
					put(e.p, CF(w.Space:VectorToWorldSpace(V((i % 5 - 2) * 5, 17, -11)) * u ^ 1.6) * old.cfs[i] * ANG(u * 2, u * (i % 3 - 1) * 2, 0))
				end
			end
			if many > 0 then
				flush()
			end
		end
	end
	local stolen = w.Short or T >= K.see + 2.02
	if stolen then
		gem = if S.thiefOn and S.thief.beak then CF(S.thief.beak) else nil
	end
	local big = if stolen then 0.5 * (S.thief.k or 1) else 0.42
	if big ~= S.gemSize then
		S.gemSize, S.gem.Size = big, V(big, big, big)
	end
	S.gem.CFrame = (gem or w.Space * CF(0, -400, 0)) * ANG(0.6, T * 1.5, 0.6)
end

function X.Stand(w, char)
	local me, back = w.Me, char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
	if me.held then
		me:Vanish(me.held)
	end
	if back then
		w.old:Pose(back.CFrame * w.old.Attach, 12, 0, 6, 0)
	end
end

function X.Door(w)
	w.Me:ShowWings(false)
	w.old:Pose(w.Me.Torso.CFrame * w.old.Attach, 12, 0, 6, 0)
end

function X.Clean(w)
	if w.env then
		Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = w.env[1], w.env[2]
	end
	w.old.Model:Destroy()
	w.deck.hide()
end

return X
