--!strict
-- Uncommon: the leaf wind. Leaves stir on the bare plain, run round the cloud and close into a spiral that lifts it off, and
-- the player with it for a moment; the spiral climbs two hundred studs and drills the storm's roof open. Green light falls
-- through, a grove shoots up round them, and the pet comes down the wind on a leaf as big as a boat, or out of a bud (Exits).
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local Hero = require(script.Parent:WaitForChild("HeroShots")) :: any
local Exits = require(script.Parent:WaitForChild("Exits")) :: any
local Takes = require(script.Parent:WaitForChild("Takes")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new
local RGB = Color3.fromRGB

local PLAN = Kit.Plan({
	{ "rise", 1.6, 1.1 },
	{ "spiral", 2.2 },
	{ "grove", 1.4 },
	{ "surf", 1.6, 1.35 },
	{ "hero", 1.65, 1.5 },
	{ "two", 2.2, 1.9 },
})
local AT = PLAN.At
local OFF = AT.spiral + 0.75 -- the cloud comes apart high up in the spiral
local DOWN = AT.surf + 1.15 -- the leaf is at the ground
local LAND = DOWN + 0.28
local WHITE, GREEN, LIME, GOLD = Color3.new(1, 1, 1), RGB(92, 166, 74), RGB(214, 255, 150), RGB(255, 226, 120)
local QUAY = V(3.4, 0.9, -5.5) -- where the leaf runs out on the grass
local GLADE = { ClockTime = 10.4, Brightness = 2.1, Ambient = RGB(86, 106, 86), OutdoorAmbient = RGB(122, 146, 116), AtmosphereDensity = 0.2, AtmosphereColor = RGB(206, 240, 190),
	AtmosphereDecay = RGB(120, 180, 120), Haze = 0.9 }
local TREES = { { -43, -49, 1 }, { 47, -33, 1 }, { -110, -92, 1.4 }, { 130, -110, 1.5 }, { 44, -156, 1.6 }, { -95, -23, 1.5 }, { 104, -28, 1.5 }, { 21, 31, 0.42 }, { -30, 27, 0.6 } } -- between the garden's stones (RevealSet, GARDEN) and off the leaf's way

-- his moves in this world: the leaves tickle him, one carries him off by both hands, he pedals under it, and waves the leaf boat in as they
-- wave in aeroplanes (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.leafTickleL = { Waist = K(-10, 16, 24), Neck = K(26, 0, 14), LArm = K(20, 0, 20), RArm = K(26, 0, -18), LElbow = K(104), RElbow = K(104), LLeg = K(78, 0, 22), RLeg = K(10, 0, 2), LKnee = K(-92), RKnee = K(-24) }
BodyPose.POSES.leafTickleR = { Waist = K(-10, -16, -24), Neck = K(26, 0, -14), LArm = K(26, 0, 18), RArm = K(20, 0, -20), LElbow = K(104), RElbow = K(104), LLeg = K(10, 0, -2), RLeg = K(78, 0, -22), LKnee = K(-24), RKnee = K(-92) }
BodyPose.POSES.leafHang = { Waist = K(8), Neck = K(6), LArm = K(176, 0, -4), RArm = K(176, 0, 4), LElbow = K(6), RElbow = K(6), LLeg = K(56, 0, -6), RLeg = K(-24, 0, 6), LKnee = K(-62), RKnee = K(-30) }
BodyPose.POSES.leafWave = { Waist = K(6), Neck = K(8), LArm = K(90, 0, -104), RArm = K(90, 0, 104), LElbow = K(40), RElbow = K(40), LLeg = K(0, 0, -16), RLeg = K(0, 0, 16), LKnee = K(-4), RKnee = K(-4) }
BodyPose.POSES.leafStop = { Root = K(12), RootDrop = V(-0.1), Waist = K(4), Neck = K(-8), LArm = K(82, 0, 6), RArm = K(82, 0, -6), LElbow = K(4), RElbow = K(4), LLeg = K(30, 0, -14), RLeg = K(-22, 0, 14), LKnee = K(-14), RKnee = K(-20) }
BodyPose.REACTIONS.leafTickle = { Loop = 1, { "leafTickleL", 0.15, Hop = 0.2, Hold = 0.05 }, { "leafTickleR", 0.15, Hop = 0.2, Hold = 0.05 } }
BodyPose.REACTIONS.leafTug = { Loop = 2, { "leafHang", 0.16, "out", Move = V(0, 0.3, 0) }, { "leafHang", 0.14, Move = V(0, 0.05, 0), Add = { Waist = K(-6, 0, 10), LLeg = K(-50), RLeg = K(24), LKnee = K(50), RKnee = K(20) } }, { "leafHang", 0.16, "out", Move = V(0, 0.5, 0), Add = { Waist = K(0, 0, -10) } } }
BodyPose.REACTIONS.leafPedal = { Loop = 1, { "leafHang", 0.17 }, { "leafHang", 0.17, Add = { LLeg = K(-80), RLeg = K(80), LKnee = K(32), RKnee = K(-32) } } }
BodyPose.REACTIONS.leafFloat = { { "leafHang", 0.25, Hold = 0.15, Add = { RLeg = K(60), RKnee = K(-34), Neck = K(4, 44) } }, { "leafHang", 0.3, Hold = 0.15, Add = { RLeg = K(60), RKnee = K(-34), Neck = K(4, -44) } }, { "leafHang", 0.16, Add = { LLeg = K(-46), RLeg = K(30), LKnee = K(54), RKnee = K(22), Neck = K(20) } },
	{ "leafHang", 0.4, "out", Add = { Waist = K(6), Neck = K(24), LArm = K(-10, 0, -44), RArm = K(-10, 0, 44), LLeg = K(-58), RLeg = K(26), LKnee = K(56), RKnee = K(26) } } }
BodyPose.REACTIONS.leafCome = { Loop = 1, { "leafWave", 0.17, Add = { Waist = K(0, 0, 5) } }, { "leafWave", 0.15, Add = { LElbow = K(80), RElbow = K(80), Waist = K(-6, 0, -5) } } }
BodyPose.REACTIONS.leafHalt = { { "leafStop", 0.12, "over" } }

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

function World.Prepare(env: any)
	local set = Kit.Set(env, "Uncommon")
	local r: any = { set = set, leaves = {}, trees = {}, tickle = {} }
	env.Rare = r
	local n = if env.Phone then 34 else 70
	for i = 1, n do
		local h = i / n
		local a = i * 2.399
		local d = 14 + 120 * Kit.rnd(i, 5)
		local x = d * math.sin(a * 1.7) -- where it falls later: not in the lane the pet comes down
		r.leaves[i] = { p = set:Piece(if i % 4 == 0 then "LeafGold" else "Leaf", { Scale = 0.1 + 0.55 * h ^ 1.15 + 0.06 * Kit.rnd(i, 1) }), h = h, a = a, high = 1.2 + 205 * h ^ 1.25, wide = 5.6 + 44 * h ^ 1.1 + 4 * Kit.rnd(i, 2),
			from = 0.15 + 2.1 * h, turn = 5.4 - 3.4 * h, home = V(x + (if x > 8 then 16 else -16), 60 * Kit.rnd(i, 6), -d * math.cos(a * 1.7) - 26), k = 0.5 + Kit.rnd(i, 3) }
	end
	r.moss = Hero.Floor(set, if env.Phone then { "Moss1" } else { "Moss1", "Moss2" }, RGB(206, 214, 200), RGB(255, 255, 248), 0.2) -- (their greens are painted on them)
	r.moss.Step = 0.145 -- (with that and the 0.5765 below no cushion ends at the height of a stone, up or half sunk)
	r.caps = Hero.Floor(set, { "Caps1", "Caps2" }, RGB(92, 176, 138), RGB(146, 238, 182), 0.34) -- (brighter, Neon burns them out to white)
	r.grass = Hero.Meadow(env, set, 104, { RGB(255, 240, 150), WHITE, RGB(190, 255, 170) })
	for i, c in TREES do
		if not (env.Phone and i > 5 and i < 8) then
			r.trees[i] = { p = set:Piece(if c[3] < 1 or c[3] > 2 or c[3] < 1.3 and not env.Phone then "TreeNear" else "Tree", { Scale = c[3], Shadow = c[3] < 1 }), cf = CFrame.new(c[1], -0.4, c[2]) * CFrame.Angles(0, i * 1.7, 0), at = AT.grove - 0.35 + 0.0055 * V(c[1], 0, c[2]).Magnitude }
		end
	end
	r.boat = set:Piece("Leaf", { Scale = 0.86, Shadow = true })
	r.kite = set:Piece("Leaf", { Scale = 0.44, Shadow = true }) -- the one that carries him
	for i = 1, 4 do -- the ones that tickle him
		r.tickle[i] = set:Piece(if i == 2 then "LeafGold" else "Leaf", { Scale = 0.1 + 0.02 * i })
	end
	set:Trail(r.boat, 3.2, 0.5, FXKit.cs(LIME, GREEN))
	set:Burst("Off", {
		{ n = 26, spec = { tex = T.smoke, book = "once", life = NumberRange.new(0.8, 1.5), size = FXKit.seq({ 4, 12, 16 }), alpha = FXKit.fade(0.25, 0.05, 0.6), speed = NumberRange.new(20, 60), drag = 2, color = FXKit.cs(WHITE, LIME), light = 0.3, influence = 0.6 } },
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.5), size = FXKit.seq({ 14, 44, 30 }), alpha = FXKit.fade(0.1, 0.1, 0.7), color = FXKit.hot(LIME) } },
	})
	set:Burst("Land", {
		{ n = 22, spec = { tex = T.petal, life = NumberRange.new(1, 2), size = FXKit.seq({ 0.44, 0.4, 0.26 }), alpha = FXKit.fade(0, 0.05, 0.7), speed = NumberRange.new(9, 22), drag = 2.2, accel = V(0, -6, 0), spin = NumberRange.new(-260, 260),
			spread = Vector2.new(74, 74), color = FXKit.cs(LIME, GREEN), light = 0, influence = 1 } },
		{ n = 8, spec = { tex = T.dust, life = NumberRange.new(0.4, 0.8), size = FXKit.seq({ 1.4, 3.4, 4 }), alpha = FXKit.fade(0.45, 0.06, 0.4), speed = NumberRange.new(6, 13), drag = 3, spread = Vector2.new(85, 85), color = ColorSequence.new(RGB(214, 240, 190)), light = 0.2, influence = 0.8 } },
	})
	-- the small leaves between the big ones
	r.swirl = set:Stream("Swirl", V(20, 60, 20), { tex = T.petal, life = NumberRange.new(1.2, 2), size = FXKit.seq({ 0.4, 0.55, 0.35 }), alpha = FXKit.fade(0, 0.1, 0.7), speed = NumberRange.new(14, 26), accel = V(0, 22, 0), spin = NumberRange.new(-300, 300),
		color = FXKit.cs(LIME, GREEN, GOLD), light = 0.1, influence = 0.8, shape = Enum.ParticleEmitterShape.Cylinder })
	r.motes = set:Stream("Motes", V(60, 20, 50), { tex = T.glow, life = NumberRange.new(3, 5), size = FXKit.seq({ 0, 0.42, 0 }), alpha = FXKit.fade(0.1, 0.2, 0.7), speed = NumberRange.new(0.6, 1.8), color = FXKit.cs(LIME, GOLD), brightness = 2, shape = Enum.ParticleEmitterShape.Box })
	env.Set.Preload({ "Leaf" })
	Takes.Far(env)
	Exits.Prepare(env, set, { Kind = "leaf", Color = LIME, Clod = GREEN, Land = "Land" })
end

-- while the cloud is still being knocked at (RevealFilm): the storm's dark is a green moonlight, fireflies hang over the whole ruin, and a
-- few leaves already run round the cloud
local MOONLIT = { Brightness = 0.8, Ambient = RGB(56, 82, 74), OutdoorAmbient = RGB(88, 126, 112), AtmosphereColor = RGB(88, 138, 120), AtmosphereDecay = RGB(40, 70, 72) }
function World.Wait(env: any, film: any, _dt: number)
	local r = env.Rare
	if not r.moonlit then
		r.moonlit = true
		env.Light(MOONLIT, 0.4)
	end
	local core, t = env.Cloud.Core(), film.T
	for i, p in r.tickle do
		if t >= env.Ramp.hushAt then -- the lens is close: one would cover the picture
			r.set:Hide(p)
			continue
		end
		local a = i * 1.57 + t * (1.5 + 0.2 * i)
		local at = core + V(3.4 * math.sin(a), 2 + 0.55 * i + 0.4 * math.sin(2 * t + i), 3.4 * math.cos(a)) -- like a crown over it: before it they hid it from the near lenses
		local there = Hero.Clear(env, at, 7)
		if there > 0.05 then
			r.set:Size(p, there)
			r.set:Put(p, CFrame.lookAt(at, at + V(math.cos(a), 0.2, -math.sin(a))) * CFrame.Angles(0.4 * math.sin(3 * t + i), 0, 0.5))
		else
			r.set:Hide(p)
		end
	end
	r.set:Put(r.motes, CFrame.new(0, 8, 0))
	r.set:Rate(r.motes, 45)
	r.set:Flush()
end

-- the leaf's way down the wind, u 0..1: out from behind the great tree, between the others and over the grass to the player
local function boatAt(u: number): Vector3
	return Kit.Bezier(V(-52, 40, -168), V(46, 44, -128), V(26, 3, -44), QUAY, u)
end

function World.Film(env: any, short: boolean)
	local P = env.Marks.Pet
	local set, r, S = env.Rare.set, env.Rare, env.Set
	local h0, hl = Kit.Hero(env, 27, 3, 50, 0.45)
	local h1 = Kit.Hero(env, 13, 4, 50, 0.52)
	local t0, tl = Kit.Two(env, 16, 4, 40, 1.24)
	local t1 = Kit.Two(env, 7, 5, 40, 1.16)
	local x = env.Either(1, -1)
	return PLAN:Film(env, short, {
		Cards = "hero",
		Exits = Exits,
		Arrive = { "surf" },
		Shots = {
			rise = { Mm = { 28, 24 }, Hand = 0.4, Cam = env.Either({ V(5.2, 1, 11.8), V(8.8, 2.3, 5.2), V(9, 4.2, -2.4) }, { V(10, 1, 4), V(8.4, 3, 9.4), V(3, 6.4, 14.4) }), Look = { V(-1.6, 2.6, 0), V(-1.8, 5, 0) } }, -- over the crater's rim
			spiral = { Mm = 20, Hand = 0.25, Roll = { -5 * x, 4 * x }, Cam = if x > 0 then { V(-20, 3, 26), V(-30, 12, 62), V(-22, 30, 112) } else { V(13, 3, 31), V(26, 12, 62), V(22, 30, 112) }, Look = { V(0, 34, 0), V(0, 66, -10) } }, -- (a rock lies on that side)
			grove = { Mm = 24, Hand = 0.2, Cam = { V(32, 3.4, 39), V(17, 4.4, 40), V(3, 5.5, 36) }, Look = { V(0, 12, -20), V(-2, 17, -40) } },
			surf = { Mm = { 58, 44 }, Ease = "In", Hand = 0.4, Soft = 0.06, Cam = { V(-3, 1.8, 22), V(-1.5, 1.5, 15) }, Look = function(): Vector3 -- (between the two of them, he waves it in; the boat comes from behind his back, the lens waits beside him)
				local lens = V(-2.4, 1.7, 19)
				local to = ((r.petAt or P) + V(0, env.PetSize.Y * 0.4, 0) - lens).Unit
				return env.At(lens + 20 * (1.6 * V(math.max(to.X, 0.12), to.Y, to.Z) + (env.Marks.Avatar + V(0, 5, 0) - lens).Unit))
			end },
			hero = { Mm = 50, Hand = 0.12, Ease = "Out", Cam = { h0, h1 }, Look = hl },
			two = { Mm = 40, Hand = 0.1, Ease = "Out", Cam = { t0, t1 }, Look = tl },
		},
		Slow = { { "surf", 0.72, Speed = 0.35, For = 0.55, In = 0.12, Out = 0.08 } },
		Cues = {
			{ "rise", 0, Act = { "leafTickle", 0.2 }, Gaze = false, Sfx = "WhooshLow", Opts = { Volume = 0.8 }, Do = function()
				env.Plain.Rain(0.2)
				env.Face("laugh")
			end },
			{ "rise", 0.1, Sfx = "BedSky" },
			{ "rise", 0.2, Sfx = "TornadoLoop", Opts = { Volume = 0.3, FadeIn = 0.8 } },
			{ "rise", 0.55, Act = { "leafTug", 0.2 }, Do = function()
				env.Face("awe")
				env.Wings("open")
			end, Sfx = "ClothRush" },
			{ "rise", 0.7, Sfx = "WhooshBig", Opts = { Land = 0.7 }, Shake = { 0.5, 0.9 } },
			{ "spiral", 0, Act = { "leafPedal", 0.2 }, Do = function()
				env.Plain.Rain(0)
				env.Face("awe")
			end, Sfx = "ChoirSwell", Opts = { Volume = 0.7 } }, -- (the music goes on from the way in: RevealRamp)
			{ "spiral", 0.05, Only = "Whole", Sky = Takes.Sky(env, "Leaf"), Light = { Takes.Light(env, GLADE), 1.6 } },
			{ "rise", 0.7, Only = "Short", Sky = Takes.Sky(env, "Leaf"), Light = { Takes.Light(env, GLADE), 0.6 } }, -- the new sky needs a second to light the set: before the cut
			{ "spiral", 0.75, Do = function()
				env.Cloud.Hide()
			end, Sfx = "HitMagic", Shake = { 1.1, 0.5 } },
			{ "spiral", 0.75, Loose = true, Flash = { LIME, 0.35 }, Do = function()
				env.Cloud.Pop(3)
				set:Fire("Off", env.Cloud.Core(), nil, 1.6)
				env.Stage.GodRays(env.At(V(0, 10, 30)), env.Space:VectorToWorldSpace(V(0, 0, -1)), LIME, 3.4 / env.Rate)
			end },
			{ "spiral", 1.4, Sfx = "SparkleRise" },
			{ "grove", 0, Act = { "leafFloat", 0.3 }, Do = function()
				env.Wings("fold")
			end, Sfx = "StoneRise", Opts = { Volume = 0.6 }, Gaze = false },
			{ "grove", 0.05, Loose = true, Shake = { 0.7, 0.8 }, Sfx = "HarpGliss", Do = function()
				S.Wave(LIME, 0.6, 130)
			end },
			{ "surf", 0, Do = function()
				env.PetShow(true)
				env.PetAir(false)
				env.PetPose("lean", 1.4)
			end, Act = { "leafCome", 0.2 }, Gaze = function()
				return (r.petAt or P) + V(0, 1, 0)
			end, Sfx = "WhooshBig", Opts = { Land = 0.8, Volume = 0.8 } },
			{ "surf", 0.3, Sfx = "PetJoy" },
			{ "surf", 0.95, Act = { "leafHalt", 0.12 } },
			{ "surf", 1.15, Sfx = "WhooshFast", Do = function()
				env.PetAir(true)
			end },
			{ "surf", 1.43, Do = function()
				env.PetAir(false)
			end, Sfx = "BodyThud", Opts = { Volume = 0.5 }, Shake = { 0.4, 0.2 } },
			{ "surf", 1.43, Loose = true, Sfx = "LandingChime", Do = function()
				set:Fire("Land", P, nil, 1)
			end },
			{ "hero", 0.5, Sfx = "PetJoy" },
		},
	})
end

function World.Step(env: any, film: any, dt: number)
	local r, S = env.Rare, env.Set
	local set = r.set
	local w = PLAN:Now(film, env.Short, dt)
	local A, P = env.Marks.Avatar, env.Marks.Pet
	set:Clock(film.Speed)

	-- the cloud, lifted off and spun
	if w < OFF + 1 then
		local up = Kit.into(w, 0.6, OFF, 2.4)
		env.Cloud.At(CFrame.new(0.4 * math.sin(w * 9) * up, 1 + 74 * up, 0) * CFrame.Angles(0, 8 * math.max(0, w - 0.4) ^ 1.7, 0.18 * math.sin(w * 11) * Kit.smooth(w, 0.3, 1)))
		env.Cloud.Show(env.Color, 0.5 + 0.4 * up)
	end
	-- the player goes with it a little way
	local float = Kit.smooth(w, AT.rise + 1.2, AT.spiral + 0.9) * (1 - Kit.smooth(w, AT.grove + 0.2, AT.grove + 0.9))
	local before = if w > AT.surf and w < DOWN and r.afloat then r.petAt * V(1, 0, 1) * (1 - Kit.smooth(w, DOWN - 0.4, DOWN)) else V(0, 0, 0) -- (he turns with the boat)
	env.AvatarAt(CFrame.lookAt(A, before) * CFrame.new(0, 4.6 * float, 0) * CFrame.Angles(0.12 * float * math.sin(w * 2.6), 0.5 * float * math.sin(w * 1.4), 0.1 * float * math.sin(w * 3.1)))

	-- small leaves run round his ribs; a great one comes down into his hands, carries him and lets him down again
	for i, p in r.tickle do
		local a = i * 1.57 + w * (7 + i)
		local off = Kit.into(w, 0.6 + 0.08 * i, 1.4 + 0.08 * i, 2)
		if off < 1 then
			local wide = 1.75 + 0.2 * i + 9 * off
			local at = A + V(math.sin(a) * wide, 0.9 + 0.75 * i + 0.4 * math.sin(w * 6 + i) + 14 * off, math.cos(a) * wide)
			set:Size(p, math.max(0.02, Hero.Clear(env, at, 7)))
			set:Put(p, CFrame.lookAt(at, at + V(math.cos(a), 0.3, -math.sin(a))) * CFrame.Angles(0.5 * math.sin(w * 9 + i), 0, 0.9))
		else
			set:Hide(p)
		end
	end
	local come, go = Kit.out(w, 0.3, 0.66, 2), Kit.into(w, AT.grove + 0.95, AT.grove + 1.5, 1.6)
	if come > 0 and w < AT.surf then
		local left, right = Kit.Hand(env, true), Kit.Hand(env)
		local held = (left + right) / 2 + V(0, 0.95, 0) -- it is a dome: its rim lies in his hands
		local at = held:Lerp(V(3, 15, -6), 1 - come) + V(-9, 11, -12) * go
		local along = (right - left) * V(1, 0, 1)
		local turn = CFrame.Angles(0.12 * math.sin(w * 5) + 2.4 * go, 5 * (1 - come), math.pi + 0.1 * math.sin(w * 3.7))
		set:Put(r.kite, CFrame.lookAt(at, at + (if along.Magnitude > 0.2 then along.Unit else V(0, 0, 1))) * turn)
	else
		set:Hide(r.kite)
	end

	-- the spiral: every leaf climbs to its own storey and runs round; then the wind lets them go and they fall over the grove
	local free = Kit.smooth(w, AT.grove + 0.1, AT.grove + 1.3)
	for i, q in r.leaves do
		local up = Kit.out(w, q.from, q.from + 1.1, 2.4)
		if up <= 0 then
			set:Hide(q.p)
			continue
		end
		local a = q.a + q.turn * w
		local wide = Kit.lerp(2.5, q.wide, up)
		local at = V(math.sin(a) * wide, 0.4 + q.high * up, -math.cos(a) * wide)
		local along = V(math.cos(a), 0.35 * (1 - up), math.sin(a))
		local flap = CFrame.Angles(0.5 * math.sin(w * 6 + i), 0, 0.55 + 0.45 * math.sin(w * 5 + i * 2))
		if free > 0 then
			local t = w - AT.grove
			local fall = q.home + V(3 * math.sin(t * q.k + i), 0, 2 * math.cos(t * q.k * 0.8 + i))
			fall = V(fall.X, (q.home.Y - 3.4 * q.k * t) % 60, fall.Z)
			at = at:Lerp(fall, free)
		end
		local there = Hero.Clear(env, at, 9 + 16 * q.h, w > AT.surf) -- the great ones need more room; at the end none passes before the two
		if there > 0.05 then
			set:Size(q.p, there)
			set:Put(q.p, CFrame.lookAt(at, at + along) * flap)
		else
			set:Hide(q.p)
		end
	end

	S.Open(Kit.smooth(w, OFF - 0.35, AT.grove + 0.5), RGB(244, 255, 236))
	local green = Kit.smooth(w, AT.spiral + 1.2, AT.grove + 0.7)
	S.Paint("Ground", GREEN, green)
	S.Paint("Crater", RGB(236, 246, 226), green)
	S.Paint("Columns", RGB(236, 246, 226), green)
	S.Paint("Far", Takes.Tone(env, RGB(236, 250, 226)), green)
	S.Paint("Water", RGB(112, 196, 176), green)
	Hero.Grow(set, r.grass, Kit.seg(w, AT.grove - 0.5, AT.grove + 0.8) * 136)
	-- the closing pictures from the ground (LastPictures) put the lens 0.9 over it and, before a big pet, 17 to 24 studs out, where a cushion is 1.2
	-- high: there they lie 0.6 deeper
	Hero.Run(env, set, r.moss, w, if w >= AT.two and env.Take.Last ~= 1 then 0.5765 else Kit.smooth(w, AT.grove - 0.4, AT.grove + 0.3))
	Hero.Run(env, set, r.caps, w, Kit.smooth(w, AT.grove, AT.grove + 0.8)) -- the mushrooms breathe light, one half after the other
	for _, t in r.trees do
		local u = Kit.back(w, t.at, t.at + 0.55, 1.8)
		if w <= t.at then
			set:Hide(t.p)
		else
			set:Size(t.p, math.max(0.03, u))
			set:Put(t.p, t.cf * CFrame.Angles(0.012 * math.sin(w * 1.7), 0, 0.02 * math.sin(w * 1.3 + t.at * 9)))
		end
	end

	-- the leaf boat and the pet on it
	if Exits.Step(env, set, w - AT.surf) then
		-- it comes out of its bud
	elseif w >= AT.surf then
		local u = Kit.seg(w, AT.surf, DOWN)
		local at = boatAt(u)
		local to = boatAt(math.min(1, u + 0.03)) - boatAt(math.max(0, u - 0.03))
		local flat = V(to.X, to.Y * 0.7, to.Z)
		local turn = to:Cross(boatAt(math.min(1, u + 0.09)) - boatAt(math.min(0.97, u + 0.06))).Y / math.max(to.Magnitude, 0.1) -- it banks into its turns
		local run = Kit.out(w, DOWN - 0.05, DOWN + 0.6, 2)
		local dir = if u < 0.97 then flat.Unit else V(0.75, 0, 0.4).Unit
		at += dir * 4.5 * run * V(1, 0, 1)
		local boat = CFrame.lookAt(at, at + dir) * CFrame.Angles(0, 0, math.clamp(0.3 * turn, -0.6, 0.6) * (1 - u) + 0.14 * run)
		set:Put(r.boat, boat)
		r.boat.Trail.Enabled = r.afloat == true and u < 1 -- from the second frame on, or it draws the jump to the start
		r.afloat = true
		if w < DOWN then
			r.petAt = boat * V(0, 1.1, 0)
			env.PetAt(boat * CFrame.new(0, 1.1, 0))
		else
			local v = Kit.seg(w, DOWN, LAND)
			local from = boatAt(1) + V(0, 1.1, 0)
			local pos = from:Lerp(P, v) + V(0, 4 * 2.4 * v * (1 - v) + Hero.Bounce(w, LAND, 0.8), 0)
			Hero.Place(env, pos, V(0.75, 0, 0.4):Lerp(V(0, 0, 1), Kit.smooth(v, 0, 0.9)))
		end
	else
		set:Hide(r.boat)
	end

	set:Put(r.swirl, CFrame.new(0, 26 + 40 * Kit.smooth(w, 0.6, OFF), 0))
	set:Rate(r.swirl, if w > 0.2 and w < AT.grove + 0.2 then 44 else 0)
	set:Put(r.motes, CFrame.new(-2, 8, -6))
	set:Rate(r.motes, if w > AT.grove then 12 else 0)
	set:Flush()
end

function World.Clean(env: any)
	Kit.Clean(env)
	env.Rare = nil
end

return World
