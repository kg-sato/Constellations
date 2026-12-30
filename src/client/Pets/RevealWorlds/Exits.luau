--!strict
-- Exits (owner, 2026-12-22: "Add some variation for the reveal"): four ways for a pet of the common tiers to come out, beside
-- the way each world has of its own (Takes chooses). It hides in what its tier is made of: a heap of cloud blocks (Common,
-- Epic), a bud of leaves (Uncommon), a standing drop of water (Rare).
--   burst   a flyer: the hiding place ducks, and it shoots up out of it, loops and lands
--   dig     a digger: something runs along under the ground, stops, and it pops out
--   break   a big one: its hiding place falls from the sky, is kicked from inside three times and breaks
--   peek    a shy one: a head comes up behind it, sees the player, is gone; then it hops on top, which gives way under it
-- A world: Prepare calls Exits.Prepare(env, set, dress); its options carry Exits = this module and Arrive = { "tumble" }, the
-- shots of its own arrival, and Kit.Plan's Film puts the exit in their place; its Step starts the arrival with
--   if not Exits.Step(env, set, w - AT.tumble) then ... its own way ... end
-- dress = { Kind = "puff" | "leaf" | "drop", Color, Clod = the ground's colour, Land = the burst it lands with, Hue = its colour,
-- Bolts = the colour of the lightning in it }
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local Hero = require(script.Parent:WaitForChild("HeroShots")) :: any
local FXKit = Kit.FX
local T = FXKit.T

local M = {}
local V = Vector3.new
local PI = math.pi
local WHITE = Color3.new(1, 1, 1)
local smooth, out, into, seg = Kit.smooth, Kit.out, Kit.into, Kit.seg

-- seconds of each, in the whole film and in the short one, and the second the pet stands on its feet
local LEN: { [string]: { number } } = { burst = { 2.1, 1.45, 1.62 }, dig = { 2.15, 1.5, 1.66 }, ["break"] = { 2.1, 1.5, 1.52 }, peek = { 2.7, 1.8, 2.24 } }
M.LEN = LEN
local POP = 0.5 -- burst: it comes out
local HUSH, UP = 0.8, 1.04 -- dig: the thing under the ground stops; it comes out
local DOWN, KICKS, CRACK = 0.3, { 0.62, 0.92, 1.16 }, 1.34 -- break
local HEAD, DUCK, AGAIN, HOP, GIVE = 0.4, 0.98, 1.3, 1.66, 1.98 -- peek

-- his moves, others for each way out: he bends his ear to the shaking bud, goes over backwards after its leap and lunges to catch it; keeps goal
-- against what digs there, freezes on one leg, jumps with his knees to his chest; leans from under the falling cloud and boxes along with its
-- kicks; cranes his neck at what hides, gives it a small wave, crouches to lure it out and topples on his seat (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.budListen = { Waist = K(-44, -12, 6), Neck = K(14, -58, -10), LArm = K(56, 0, -6), RArm = K(56, 0, 6), LElbow = K(6), RElbow = K(6), LLeg = K(26, 0, -4), RLeg = K(26, 0, 4), LKnee = K(-34), RKnee = K(-34) }
BodyPose.POSES.budArch = { Root = K(16), Waist = K(40), Neck = K(26), LArm = K(-70, 0, -70), RArm = K(-70, 0, 70), LElbow = K(10), RElbow = K(10), LLeg = K(20, 0, -14), RLeg = K(14, 0, 14), LKnee = K(-54), RKnee = K(-46) }
BodyPose.POSES.budLunge = { Root = K(-8), RootDrop = V(0.42), Waist = K(-34), Neck = K(40), LArm = K(94, 0, 12), RArm = K(94, 0, -12), LElbow = K(12), RElbow = K(12), LLeg = K(-34, 0, -4), RLeg = K(88, 0, 4), LKnee = K(-34), RKnee = K(-74) }
BodyPose.POSES.moleGuard = { RootDrop = V(0.26), Waist = K(-34), Neck = K(30), LArm = K(56, 0, -50), RArm = K(56, 0, 50), LElbow = K(40), RElbow = K(40), LLeg = K(58, 0, -30), RLeg = K(58, 0, 30), LKnee = K(-74), RKnee = K(-74) }
BodyPose.POSES.moleStork = { Waist = K(4), Neck = K(-24), LArm = K(10, 0, -66), RArm = K(10, 0, 66), LElbow = K(30), RElbow = K(30), LLeg = K(-2, 0, 2), RLeg = K(96, 0, 4), LKnee = K(-4), RKnee = K(-112) }
BodyPose.POSES.moleTuck = { Waist = K(-20), Neck = K(8), LArm = K(80, 0, -4), RArm = K(80, 0, 4), LElbow = K(36), RElbow = K(36), LLeg = K(116, 0, -12), RLeg = K(116, 0, 12), LKnee = K(-126), RKnee = K(-126) }
BodyPose.POSES.boxLean = { RootDrop = V(-0.16), Root = K(10, 0, 14), Waist = K(16, 0, 20), Neck = K(20, -20), LArm = K(20, 0, -40), RArm = K(16, 0, 62), LElbow = K(30), RElbow = K(16), LLeg = K(8, 0, -22), RLeg = K(6, 0, 4), LKnee = K(-40), RKnee = K(-4) }
BodyPose.POSES.boxStiff = { Waist = K(8), Neck = K(-6), LArm = K(4, 0, -24), RArm = K(4, 0, 24), LElbow = K(2), RElbow = K(2), LLeg = K(0, 0, 1), RLeg = K(0, 0, -1) }
BodyPose.POSES.boxGuard = { Root = K(0, 24), Waist = K(-14, 10), Neck = K(4, -26), LArm = K(52, 0, 16), RArm = K(52, 0, -10), LElbow = K(112), RElbow = K(100), LLeg = K(-18, 0, -10), RLeg = K(30, 0, 8), LKnee = K(-28), RKnee = K(-30) }
BodyPose.POSES.peekTall = { RootDrop = V(-0.16), Waist = K(-14), Neck = K(8, 0, 12), LArm = K(-44, 0, 10), RArm = K(-44, 0, -10), LElbow = K(50, 0, 50), RElbow = K(50, 0, -50), LLeg = K(8, 0, -2), RLeg = K(8, 0, 2) }
BodyPose.POSES.peekHand = { Waist = K(-16, 8, -10), Neck = K(8, 0, -18), LArm = K(-40, 0, 8), RArm = K(34, 0, 30), LElbow = K(40, 0, 40), RElbow = K(96), LLeg = K(12, 0, -4), RLeg = K(22, 0, 6), LKnee = K(-22), RKnee = K(-34) }
BodyPose.POSES.peekSquat = { RootDrop = V(0.6), Waist = K(-20, 12), Neck = K(28, 0, 10), LArm = K(38, 0, -10), RArm = K(76, 0, 4), LElbow = K(84), RElbow = K(4), LLeg = K(112, 0, -16), RLeg = K(112, 0, 16), LKnee = K(-136), RKnee = K(-136) }
BodyPose.POSES.peekSeat = { Root = K(34), RootDrop = V(1), Waist = K(-14), Neck = K(-8), LArm = K(-58, 0, -30), RArm = K(-58, 0, 30), LElbow = K(6), RElbow = K(6), LLeg = K(104, 0, -18), RLeg = K(104, 0, 18), LKnee = K(-20), RKnee = K(-20) }
BodyPose.REACTIONS.budEar = { Loop = 2, { "budListen", 0.18, "out" }, { "budListen", 0.12, Add = { Waist = K(-5) } }, { "budListen", 0.12 } }
BodyPose.REACTIONS.budOver = { { "budArch", 0.16, "out", Hop = 0.3 }, { "budArch", 0.34, Move = V(0, 0, 0.4), Add = { Waist = K(8), LArm = K(-60), RArm = K(-60) } } }
BodyPose.REACTIONS.budCatch = { { "budLunge", 0.24, "out", Hop = 0.25, Move = V(0, 0, -1) }, { "budLunge", 0.3, Move = V(0, 0, -1.2), Add = { Waist = K(-4) } } }
BodyPose.REACTIONS.moleKeeper = { Loop = 1, { "moleGuard", 0.15, Hop = 0.12, Move = V(0.4, 0, 0), Add = { Waist = K(0, -14), RLeg = K(0, 0, 8) } }, { "moleGuard", 0.15, Hop = 0.12, Move = V(-0.2, 0, 0), Add = { Waist = K(0, 14), LLeg = K(0, 0, -8) } } }
BodyPose.REACTIONS.moleLeap = { { "moleTuck", 0.12, "out", Hop = 0.4 }, { "moleTuck", 0.36, Hop = 1.3 }, { "moleGuard", 0.08, "out" }, { "moleGuard", 0.3, Add = { Waist = K(6) } } }
BodyPose.REACTIONS.boxAway = { { "boxLean", 0.16, "over" } }
BodyPose.REACTIONS.boxThud = { { "boxStiff", 0.26, "out", Hop = 0.9 }, { "boxGuard", 0.16, "out" } }
BodyPose.REACTIONS.boxSpar = { Loop = 1, { "boxGuard", 0.08, "out", Add = { RArm = K(38), RElbow = K(-92), Waist = K(-4, 22) } }, { "boxGuard", 0.12 }, { "boxGuard", 0.08, "out", Add = { LArm = K(38), LElbow = K(-104), Waist = K(-4, -30) } }, { "boxGuard", 0.12, Add = { Waist = K(0, 0, 12) } } }
BodyPose.REACTIONS.boxBob = { { "boxGuard", 0.1, "out", Add = { RootDrop = V(0.18), Waist = K(-26, 0, 20), Neck = K(16), LLeg = K(60), RLeg = K(50), LKnee = K(-70), RKnee = K(-64) } }, { "boxGuard", 0.36, "over" } }
BodyPose.REACTIONS.peekCrane = { Loop = 1, { "peekTall", 0.2, "out", Add = { Waist = K(0, 0, 8) } }, { "peekTall", 0.24, Add = { Waist = K(0, 0, -8), Neck = K(0, 0, -20) } } }
BodyPose.REACTIONS.peekWave = { Loop = 1, { "peekHand", 0.12, Add = { RElbow = K(0, 0, 26) } }, { "peekHand", 0.12, Add = { RElbow = K(0, 0, -20) } } }
BodyPose.REACTIONS.peekLure = { Loop = 2, { "peekSquat", 0.22, "out" }, { "peekSquat", 0.12, Add = { RArm = K(-12), RElbow = K(26) } }, { "peekSquat", 0.12 } }
BodyPose.REACTIONS.peekTopple = { { "peekSeat", 0.2, "in" }, { "peekSeat", 0.16, Hop = 0.2, Add = { LLeg = K(16), RLeg = K(26), LKnee = K(-20) } }, { "peekSeat", 0.18, Add = { LLeg = K(-6), RLeg = K(-10) } } }

function M.Prepare(env: any, set: any, dress: any)
	local kind = env.Take.Exit
	if kind == "own" then
		return
	end
	local s: Vector3 = env.PetSize
	local R, H = 0.5 * math.max(s.X, s.Z) + 0.7, s.Y + 0.7 -- what it has to hide
	if kind == "peek" then
		H = 0.62 * s.Y + 0.4 -- the head looks over it
	end
	local x: any = { Kind = kind, Land = LEN[kind][3], R = R, H = H, Dress = dress, cover = {}, bits = {}, clods = {}, open = -1 }
	env.Rare.exit = x
	if kind == "dig" then
		for i = 1, if env.Phone then 13 else 20 do -- what it pushes up on its way, then a ring round the hole
			local ring = i > (if env.Phone then 7 else 12)
			local a = i * 2.399
			x.clods[i] = { p = set:Piece(if dress.Kind == "drop" then "Drop" else if i % 2 == 0 then "RockA" else "RockB", { World = if dress.Kind == "drop" then "Rare" else "Stage", Color = dress.Clod:Lerp(WHITE, 0.25 * Kit.rnd(i)),
				Scale = (if dress.Kind == "drop" then 1.1 else 0.085) * (0.8 + 0.5 * Kit.rnd(i, 1)) * (0.7 + 0.12 * R) }), ring = ring, a = a, u = i / (if env.Phone then 7 else 12), side = if i % 2 == 0 then 0.6 else -0.6 }
		end
	elseif dress.Kind == "leaf" then
		local n = 7
		local k = math.max(1.35 * H / 16, 2 * PI * R * 1.2 / (n * 8))
		for i = 1, n * 2 do
			local inner = i > n
			x.cover[i] = { p = set:Piece(if inner then "LeafGold" else "Leaf", { Scale = k * (if inner then 0.9 else 1), Shadow = true }), a = (i + (if inner then 0.5 else 0)) / n * 2 * PI, r = R * (if inner then 0.62 else 0.8), k = k, late = if inner then 0.05 else 0 }
		end
	elseif dress.Kind == "drop" then
		local p = set:Piece("Drop", { Alpha = 0.12, Color = dress.Color })
		if p.Part then
			p.Part.Reflectance = 0.2
		end
		x.cover[1] = { p = p, at = V(0, 0.55 * H, 0), size = V(2.3 * R / 1.2, 1.3 * H / 1.8, 2.3 * R / 1.2), turn = 0 }
	else
		local k = math.max(2 * R / 19, H / 12.5)
		for i, q in { { 0, 0.46, 0, 1 }, { 0.72, 0.2, 0.42, 0.5 }, { -0.7, 0.22, 0.5, 0.55 }, { 0.1, 0.16, 0.86, 0.5 }, { -0.62, 0.2, -0.5, 0.5 }, { 0.66, 0.24, -0.46, 0.52 }, { 0.16, 0.86, 0.06, 0.5 } } do
			x.cover[i] = { p = set:Piece(if i % 2 == 0 then "PuffA" else "PuffB", { World = "Shared", Scale = k * q[4], Color = dress.Color, Shadow = true }), at = V(q[1] * R, q[2] * H, q[3] * R), turn = i * 1.3 }
		end
	end
	for i = 1, if env.Phone then 7 else 13 do -- what flies when it opens
		local a = i * 2.399
		local leaf = dress.Kind == "leaf"
		x.bits[i] = { p = if leaf then set:Piece(if i % 3 == 0 then "LeafGold" else "Leaf", { Scale = 0.05 + 0.05 * Kit.rnd(i) })
			elseif dress.Kind == "drop" then set:Piece("Drop", { Scale = 0.24 + 0.4 * Kit.rnd(i), Color = dress.Color })
			else set:Piece(if i % 2 == 0 then "PuffA" else "PuffB", { World = "Shared", Scale = (0.045 + 0.05 * Kit.rnd(i)) * (0.7 + 0.1 * R), Color = dress.Color }),
			dir = V(math.sin(a), 0.9 + 0.9 * Kit.rnd(i, 1), math.cos(a) * 0.8 + 0.2), far = (5 + 6 * Kit.rnd(i, 2)) * (0.7 + 0.1 * R), spin = 9 * Kit.rnd(i, 3) - 4.5 }
	end
	local c = dress.Color
	set:Burst("Out", {
		{ n = 22, spec = { tex = T.cubes, book = "pick", grid = 2, life = NumberRange.new(0.5, 1), size = FXKit.seq({ 0.55, 0.5, 0 }, 0.3), alpha = FXKit.fade(0, 0.03, 0.9), speed = NumberRange.new(12, 30), drag = 1.4, accel = V(0, -46, 0),
			spin = NumberRange.new(-260, 260), spread = Vector2.new(70, 70), color = ColorSequence.new(if dress.Kind == "leaf" then dress.Clod else c), light = 0, influence = 0.8 } },
		{ n = 9, spec = { tex = T.smoke, book = "once", life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 1.6, 4, 4.6 }), alpha = FXKit.fade(0, 0.05, 0.8), speed = NumberRange.new(7, 16), drag = 3, spread = Vector2.new(85, 85),
			color = ColorSequence.new(if dress.Kind == "leaf" then Color3.fromRGB(226, 250, 200) else c), light = 0, influence = 0.8 } },
	})
end

-- the hiding place, closed: `size` = how it is squashed, `at` = where its foot stands, `tilt` = how it leans
local function closed(set: any, x: any, size: Vector3, at: Vector3, tilt: CFrame)
	for _, q in x.cover do
		if q.a then -- a leaf of the bud
			local lean = PI / 2 + 0.2 + 0.4 * (1 - size.Y)
			set:Put(q.p, CFrame.new(at) * tilt * CFrame.Angles(0, q.a, 0) * CFrame.new(0, -0.1, q.r) * CFrame.Angles(0, PI, 0) * CFrame.Angles(lean, 0, 0) * CFrame.new(0, 0, -10 * q.k))
		else
			set:Size(q.p, (q.size or Vector3.one) * size)
			set:Put(q.p, CFrame.new(at) * tilt * CFrame.new(q.at * size) * CFrame.Angles(0, q.turn, 0))
		end
	end
end
-- open for `t` seconds: the leaves lie back like petals and stay; cloud and water are gone, their pieces fly
local function opened(set: any, x: any, t: number, at: Vector3)
	for _, q in x.cover do
		if q.a then
			local lean = PI / 2 + 0.2 - 1.85 * Kit.back(t, q.late, q.late + 0.32, 2) -- flat in the grass: they must not stand before the pet
			local sunk = 3.4 * q.k * smooth(t, q.late + 0.1, q.late + 0.5) -- a leaf is a bowl, and the bigger the creature the deeper: its rims stood before the legs
			set:Put(q.p, CFrame.new(at) * CFrame.Angles(0, q.a, 0) * CFrame.new(0, -0.2 - sunk, q.r) * CFrame.Angles(0, PI, 0) * CFrame.Angles(lean, 0, 0) * CFrame.new(0, 0, -10 * q.k))
		elseif t < 0.12 and not q.size then
			set:Size(q.p, 1 - 0.8 * t / 0.12)
			set:Put(q.p, CFrame.new(at + q.at * (1 + 5 * t)) * CFrame.Angles(0, q.turn, 0))
		else
			set:Hide(q.p)
		end
	end
	for i, q in x.bits do
		if t < 0.95 then
			local u = 1 - (1 - t / 0.95) ^ 2
			set:Size(q.p, math.max(0.02, 1 - into(t, 0.45, 0.95, 2)))
			set:Put(q.p, CFrame.new(at + V(0, 0.5 * x.H, 0) + V(q.dir.X * q.far * u, math.max(q.dir.Y * q.far * 0.9 * t * 2 - 11 * t * t, -0.4 * x.H), q.dir.Z * q.far * u)) * CFrame.Angles(q.spin * t, i, q.spin * t * 0.7))
		else
			set:Hide(q.p)
		end
	end
end

local GROUND = Vector3.zero
local RUN = { V(13, 0, -24), V(17, 0, -8), V(7, 0, -9), V(0, 0, 0) } -- where it runs under the ground
local function under(u: number): Vector3
	return Kit.Bezier(RUN[1], RUN[2], RUN[3], RUN[4], u)
end

local MOVES: { [string]: (any, any, any, number) -> () } = {
	burst = function(env, set, x, t)
		local top, land = 1.06, x.Land
		if t < POP then
			local duck = smooth(t, 0.12, 0.42)
			closed(set, x, V(1 + 0.12 * duck, 1 - 0.24 * duck, 1 + 0.12 * duck) * (1 + 0.02 * math.sin(t * 70)), GROUND, CFrame.Angles(0, 0, 0.03 * math.sin(t * 60)))
			return
		end
		opened(set, x, t - POP, GROUND)
		local high = math.max(7.5, 2 * env.PetSize.Y) * (if env.Calm then 0.6 else 1) -- (Reduced Motion: a hop, no loop)
		local y = if t < top then high * out(t, POP, top, 2.2) else high * (1 - into(t, top, land, 2))
		local u = seg(t, POP, land)
		Hero.Place(env, V(1.6 * math.sin(2 * PI * u), y + Hero.Bounce(t, land, 0.8), -2.4 * math.sin(PI * u)), nil, if u < 1 and not env.Calm then CFrame.Angles(-2 * PI * smooth(u, 0.18, 0.86), 0, 0) else nil)
	end,
	dig = function(env, set, x, t)
		local go = smooth(t, -0.25, HUSH) -- it is on its way as the picture opens
		for i, q in x.clods do
			if q.ring then -- they jump out of the hole and lie round it
				local u = seg(t, UP - 0.02, UP + 0.42 + 0.1 * (i % 3))
				if u > 0 then
					local at = V(math.sin(q.a), 0, math.cos(q.a)) * (x.R + 0.5) * (0.3 + 0.7 * u)
					set:Put(q.p, CFrame.new(at + V(0, 4 * 3.4 * u * (1 - u), 0)) * CFrame.Angles(5 * (1 - u), q.a, 4 * (1 - u)))
				else
					set:Hide(q.p)
				end
			else
				local since = go - q.u
				if since > -0.06 then -- up as it passes, then sunk halfway
					local up = smooth(since, -0.06, 0.02) * (1 - 0.55 * smooth(since, 0.04, 0.22)) * (if t > UP + 0.7 then 1 - smooth(t, UP + 0.7, UP + 1) else 1)
					local at = under(q.u)
					local along = (under(math.min(1, q.u + 0.02)) - under(q.u - 0.02)).Unit
					set:Put(q.p, CFrame.new(at + V(along.Z, 0, -along.X) * q.side + V(0, -1.5 + 1.55 * up, 0)) * CFrame.Angles(0.3 * math.sin(i * 2 + t * 9 * (1 - go)), i * 1.7, 0.25))
				else
					set:Hide(q.p)
				end
			end
		end
		if t >= UP then
			local u = seg(t, UP, x.Land)
			local h = env.PetSize.Y
			Hero.Place(env, V(0, 4 * (3.2 + 0.4 * h) * u * (1 - u) - h * (1 - math.min(1, u * 5)) + Hero.Bounce(t, x.Land, 0.7), 0), nil, if env.Calm then nil else CFrame.Angles(0, 2 * PI * (1 - out(u, 0, 1, 2)), 0))
		end
	end,
	["break"] = function(env, set, x, t)
		if t < CRACK then
			local fall = 26 * (1 - math.min(1, t / DOWN) ^ 2)
			local hit = if t > DOWN then math.exp(-(t - DOWN) * 11) else 0
			local lean, bulge = 0, 0
			for i, at in KICKS do
				local since = t - at
				if since > 0 then
					local k = math.exp(-since * 10) * (0.7 + 0.25 * i)
					lean, bulge = lean + k * (if (i + env.Take.N) % 2 == 0 then 0.22 else -0.22), bulge + k
				end
			end
			closed(set, x, V(1 + 0.3 * hit + 0.2 * bulge, 1 - 0.34 * hit + 0.08 * bulge, 1 + 0.3 * hit + 0.2 * bulge), V(3 * lean, fall, 0), CFrame.Angles(0, 0, -lean))
			return
		end
		opened(set, x, t - CRACK, GROUND)
		local u = seg(t, CRACK, x.Land)
		Hero.Place(env, V(0, 1.1 * (1 - u * u) + Hero.Bounce(t, x.Land, 0.35), 0))
	end,
	peek = function(env, set, x, t)
		local s, land = env.PetSize, x.Land
		local back = V(0, 0, -(x.R + 0.35 * s.Z + 0.5)) -- behind it, where it hides
		local shy = smooth(t, 0.05, 0.2) * (1 - smooth(t, 0.3, HEAD)) + smooth(t, DUCK + 0.08, DUCK + 0.14) * (1 - smooth(t, AGAIN - 0.12, AGAIN))
		if t < GIVE then
			local sat = smooth(t, HOP + 0.24, GIVE)
			closed(set, x, V(1 + 0.16 * sat, 1 - 0.3 * sat, 1 + 0.16 * sat), GROUND, CFrame.Angles(0, 0, 0.05 * shy * math.sin(t * 55)))
		else
			opened(set, x, t - GIVE, GROUND)
		end
		local up = Kit.back(t, HEAD, HEAD + 0.3, 1.4) * (1 - out(t, DUCK, DUCK + 0.14, 2)) + smooth(t, AGAIN, AGAIN + 0.24)
		local top = x.H * 1.18 -- the crown of its hiding place
		if t < HOP then
			Hero.Place(env, back + V(0.25 * math.sin(t * 5), -s.Y * 1.05 + s.Y * 1.02 * up, 0), nil, CFrame.Angles(0, 0, 0.14 * math.sin(t * 6) * up))
		elseif t < GIVE then
			local u = seg(t, HOP, HOP + 0.24)
			Hero.Place(env, back:Lerp(V(0, top * (1 - 0.3 * smooth(t, HOP + 0.24, GIVE)), 0), u) + V(0, 4 * 1.2 * u * (1 - u), 0))
		else
			Hero.Place(env, V(0, 0.7 * top * (1 - seg(t, GIVE, land) ^ 2) + Hero.Bounce(t, land, 0.5), 0))
		end
	end,
}

-- t = seconds since the arrival's first picture. True: this film has an exit, the world leaves its own out
function M.Step(env: any, set: any, t: number): boolean
	local x = env.Rare.exit
	if not x then
		return false
	end
	if t >= 0 then
		MOVES[x.Kind](env, set, x, t)
	end
	return true
end

-- what is heard and done; { second, cue }
local function scene(env: any, set: any, x: any): { any }
	local P, d = env.Marks.Pet, x.Dress
	local kind, land = x.Kind, x.Land
	local heavy = env.Tier / 4
	local function show()
		env.PetShow(true)
		env.PetAir(true)
	end
	local function bolts(n: number)
		if d.Bolts then
			for i = 1, n do
				local a = i * 2.2 + x.R
				env.Stage.Bolt(env.At(V(0, 0.5 * x.H, 0)), env.At(V((x.R + 3) * math.sin(a), 0.2, (x.R + 3) * math.cos(a))), d.Bolts, 0.7)
			end
		end
	end
	local function pop()
		set:Fire("Out", V(0, 0.5 * x.H, 0), nil, 1)
		env.Punch(0.05 + 0.05 * heavy)
		bolts(4)
	end
	local rustle = if d.Kind == "leaf" then "FeatherFlutter" elseif d.Kind == "drop" then "CrystalRing" else "CloudCrackle"
	local crack = if d.Kind == "drop" then "HitGlass" else "HitMagic"
	local function face(name: string): () -> ()
		return function()
			env.Face(name)
		end
	end
	local list: { any } = {
		{ land, Do = function()
			env.PetAir(false)
		end, Sfx = "BodyThud", Opts = { Volume = 0.45 + 0.2 * heavy }, Shake = { 0.35 + 0.6 * heavy, 0.25 } },
		{ land, Loose = true, Sfx = "LandingChime", Do = function()
			set:Fire(d.Land, P + V(0, 0.2, -1), d.Hue, 1)
			if d.Bolts then
				env.Set.Pebbles(1.4)
			end
		end },
	}
	local function add(at: number, c: any)
		c[1] = at
		table.insert(list, c)
	end
	if kind == "burst" then
		add(0, { Act = { "budEar", 0.2 }, Do = face("awe"), Sfx = rustle, Opts = { Volume = 0.6 } })
		add(0.1, { Sfx = "WhooshBig", Opts = { Land = 0.4, Volume = 0.6 } })
		add(POP, { Act = { "budOver", 0.1 }, Do = show, Sfx = crack, Opts = { Volume = 0.6 }, Shake = { 0.6 + 0.6 * heavy, 0.3 } })
		add(POP, { Loose = true, Sfx = "WhooshFast", Do = function()
			pop()
			env.Mark("shock")
		end })
		add(POP + 0.2, { Sfx = "PetJoy" })
		add(land - 0.5, { Act = { "budCatch", 0.2 }, Do = face("laugh") })
	elseif kind == "dig" then
		add(0, { Act = { "moleKeeper", 0.2 }, Sfx = if d.Kind == "drop" then "WhooshLow" else "RockDebris", Opts = { Volume = 0.5 }, Shake = { 0.35, 0.8 } })
		add(HUSH, { Act = { "moleStork", 0.1 }, Do = function()
			env.Face("wince")
			env.Mark("sweat")
		end, Sfx = "Hush", Opts = { For = UP - HUSH } })
		add(UP, { Act = { "moleLeap", 0.08 }, Do = show, Sfx = if d.Kind == "drop" then "HitGlass" else "HitCrater", Opts = { Volume = 0.55 }, Shake = { 0.9 + 0.6 * heavy, 0.35 } })
		add(UP, { Loose = true, Sfx = "WhooshFast", Do = function()
			pop()
			env.Mark("shock")
		end })
		add(UP + 0.15, { Sfx = "PetYelp" })
	elseif kind == "break" then
		add(0, { Act = { "boxAway", 0.15 }, Do = face("awe"), Sfx = "WhooshBig", Opts = { Land = DOWN, Volume = 0.8 } })
		add(DOWN, { Act = { "boxThud", 0.1 }, Sfx = "BodyThud", Opts = { Volume = 0.8 }, Shake = { 0.9 + 0.6 * heavy, 0.35 } })
		for i, at in KICKS do
			add(at, { Sfx = "LaunchThump", Opts = { Volume = 0.35 + 0.12 * i, Pitch = 0.9 + 0.14 * i }, Shake = { 0.3 + 0.25 * i, 0.2 }, Loose = true, Do = function()
				bolts(1 + i)
				env.Punch(0.02 * i)
			end })
		end
		add(KICKS[1] + 0.1, { Act = { "boxSpar", 0.08 }, Do = face("laugh") })
		add(CRACK, { Act = { "boxBob", 0.08 }, Do = show, Sfx = "HitCrater", Opts = { Volume = 0.6 }, Shake = { 1.2 + 0.8 * heavy, 0.45 } })
		add(CRACK, { Loose = true, Sfx = crack, Do = pop })
		add(CRACK + 0.2, { Sfx = "PetJoy" })
	else
		local function look(p: Vector3?)
			env.PetLook(p)
		end
		add(0, { Act = { "peekCrane", 0.2 }, Do = show, Sfx = rustle, Opts = { Volume = 0.5 } })
		add(HEAD, { Sfx = "PetYelp", Opts = { Volume = 0.5 }, Do = function()
			look(V(6, 2, 4))
		end })
		add(HEAD + 0.32, { Do = function()
			look(Kit.Head(env))
			env.Face("laugh")
		end, Act = { "peekWave", 0.15 } })
		add(DUCK, { Sfx = "WhooshFast", Opts = { Volume = 0.4 }, Loose = true, Do = function()
			env.Mark("shock", function(): Vector3
				return env.At(V(0, x.H * 1.1, -x.R))
			end)
		end })
		add(DUCK + 0.1, { Act = { "peekLure", 0.2 }, Do = face("awe") })
		add(HOP, { Sfx = "PetJoy" })
		add(GIVE, { Sfx = crack, Opts = { Volume = 0.5 }, Shake = { 0.4 + 0.4 * heavy, 0.2 }, Act = { "peekTopple", 0.12 }, Do = face("laugh") })
		add(GIVE, { Loose = true, Do = pop })
	end
	return list
end

-- the picture: both of them in it, for he answers what happens. By the film's number the lens goes one way round or the other,
-- then from higher up; always before him: behind him his wings stand in the way
local function picture(env: any, x: any): any
	local back = (env.Take.N // 2) % 2 == 1
	local function way(y0: number, p0: number, mm0: number, k0: number, y1: number, p1: number, mm1: number, k1: number): ({ Vector3 }, Vector3)
		if back then
			y0, p0, y1 = y1, p0 + 5, y0
		end
		local c0, l = Kit.Two(env, y0, p0, mm0, k0)
		return { c0, (Kit.Two(env, y1, p1, mm1, k1)) }, l
	end
	local kind = x.Kind
	local function follow(base: Vector3, share: number, up: number): () -> Vector3 -- it goes along with the pet, but never so far that he is lost
		return function(): Vector3
			local at = (env.Rare.petAt or env.Marks.Pet) + V(0, env.PetSize.Y * 0.5, 0)
			return env.At(base:Lerp(V(at.X, math.min(at.Y, up), at.Z), share))
		end
	end
	if kind == "burst" then
		local c, l = way(20, 3, 35, 1.2, 8, 1, 32, 1.5)
		return { Mm = { 35, 32 }, Hand = 0.35, Soft = 0.16, Ease = "Out", Cam = c, Look = if env.Calm then l + V(0, 2, 0) else follow(l, 0.55, 11) }
	elseif kind == "dig" then
		local c, l = way(26, 9, 35, 1.5, 10, 4, 38, 1.2)
		return { Mm = { 32, 40 }, Hand = 0.35, Ease = "Out", Cam = c, Look = { l + V(3, -0.4, -3), l } }
	elseif kind == "break" then
		local c, l = way(16, 1, 28, 1.5, 4, 3, 30, 1.24)
		return { Mm = { 28, 32 }, Hand = 0.5, Ease = "Out", Cam = c, Look = { l + V(0, 1.6, 0), l } }
	end
	local c, l = way(24, 6, 45, 1.16, 10, 5, 50, 1.04)
	return { Mm = { 45, 50 }, Hand = 0.15, Cam = c, Look = { l, l + V(0, 0.2, 0) } }
end

-- the exit in place of the shots `o.Arrive` names (Kit.Plan's Film). Returns those shots' new lengths by name
function M.Dress(env: any, o: any): { [string]: any }?
	local x = env.Rare and env.Rare.exit
	if not x or not o.Arrive then
		return nil
	end
	local first = o.Arrive[1]
	local gone, lengths = {}, {}
	for i, name in o.Arrive do
		gone[name], lengths[name] = true, if i == 1 then LEN[x.Kind] else false
	end
	local function keep(list: { any }): { any }
		local left = {}
		for _, c in list do
			if not gone[c[1]] or c.Stay then -- Stay = the world's own business in that shot, whatever comes out
				table.insert(left, c)
			end
		end
		return left
	end
	o.Cues, o.Slow = keep(o.Cues), keep(o.Slow or {})
	table.insert(o.Cues, { first, 0, Do = function()
		env.Gaze(function(): Vector3
			return (env.Rare.petAt or env.Marks.Pet) + V(0, 1, 0)
		end)
	end })
	for _, c in scene(env, env.Rare.set, x) do
		local at = c[1]
		c[1], c[2], c.Mood = first, at, true
		table.insert(o.Cues, c)
	end
	if x.Kind == "burst" then
		table.insert(o.Slow, { first, 0.86, Speed = 0.35, For = 0.4, In = 0.08, Out = 0.08 }) -- the top of its loop
	end
	o.Shots[first] = picture(env, x)
	return lengths
end

return M
