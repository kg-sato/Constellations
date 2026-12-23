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

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

function World.Prepare(env: any)
	local set = Kit.Set(env, "Uncommon")
	local r: any = { set = set, leaves = {}, trees = {} }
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
	r.moss = Hero.Floor(set, if env.Phone then { "Moss1" } else { "Moss1", "Moss2" }, RGB(84, 160, 66), RGB(142, 206, 84), 0.2)
	r.caps = Hero.Floor(set, { "Caps1", "Caps2" }, RGB(74, 150, 112), RGB(176, 255, 190), 0.34)
	r.grass = Hero.Meadow(env, set, 104, { RGB(255, 240, 150), WHITE, RGB(190, 255, 170) })
	for i, c in TREES do
		if not (env.Phone and i > 5 and i < 8) then
			r.trees[i] = { p = set:Piece(if c[3] < 1 or c[3] > 2 or c[3] < 1.3 and not env.Phone then "TreeNear" else "Tree", { Scale = c[3], Shadow = c[3] < 1 }), cf = CFrame.new(c[1], -0.4, c[2]) * CFrame.Angles(0, i * 1.7, 0), at = AT.grove - 0.35 + 0.0055 * V(c[1], 0, c[2]).Magnitude }
		end
	end
	r.boat = set:Piece("Leaf", { Scale = 0.86, Shadow = true })
	set:Trail(r.boat, 3.2, 0.5, FXKit.cs(LIME, GREEN))
	set:Burst("Off", {
		{ n = 26, spec = { tex = T.smoke, book = "once", life = NumberRange.new(0.8, 1.5), size = FXKit.seq({ 4, 12, 16 }), alpha = FXKit.fade(0.25, 0.05, 0.6), speed = NumberRange.new(20, 60), drag = 2, color = FXKit.cs(WHITE, LIME), light = 0.3, influence = 0.6 } },
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.5), size = FXKit.seq({ 14, 44, 30 }), alpha = FXKit.fade(0.1, 0.1, 0.7), color = FXKit.hot(LIME) } },
	})
	set:Burst("Land", {
		{ n = 22, spec = { tex = T.petal, life = NumberRange.new(1, 2), size = FXKit.seq({ 0.7, 0.6, 0.4 }), alpha = FXKit.fade(0, 0.05, 0.7), speed = NumberRange.new(9, 22), drag = 2.2, accel = V(0, -6, 0), spin = NumberRange.new(-260, 260),
			spread = Vector2.new(74, 74), color = FXKit.cs(LIME, GREEN), light = 0, influence = 1 } },
		{ n = 8, spec = { tex = T.dust, life = NumberRange.new(0.4, 0.8), size = FXKit.seq({ 1.4, 3.4, 4 }), alpha = FXKit.fade(0.45, 0.06, 0.4), speed = NumberRange.new(6, 13), drag = 3, spread = Vector2.new(85, 85), color = ColorSequence.new(RGB(214, 240, 190)), light = 0.2, influence = 0.8 } },
	})
	-- the small leaves between the big ones
	r.swirl = set:Stream("Swirl", V(20, 60, 20), { tex = T.petal, life = NumberRange.new(1.2, 2), size = FXKit.seq({ 0.9, 1.2, 0.8 }), alpha = FXKit.fade(0, 0.1, 0.7), speed = NumberRange.new(14, 26), accel = V(0, 22, 0), spin = NumberRange.new(-300, 300),
		color = FXKit.cs(LIME, GREEN, GOLD), light = 0.1, influence = 0.8, shape = Enum.ParticleEmitterShape.Cylinder })
	r.motes = set:Stream("Motes", V(60, 20, 50), { tex = T.glow, life = NumberRange.new(3, 5), size = FXKit.seq({ 0, 0.3, 0 }), alpha = FXKit.fade(0.1, 0.2, 0.7), speed = NumberRange.new(0.6, 1.8), color = FXKit.cs(LIME, GOLD), brightness = 2, shape = Enum.ParticleEmitterShape.Box })
	env.Set.Preload({ "Leaf" })
	Takes.Far(env)
	Exits.Prepare(env, set, { Kind = "leaf", Color = LIME, Clod = GREEN, Land = "Land" })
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
			surf = { Mm = { 120, 40 }, Ease = "In", Hand = 0.4, Soft = 0.06, Cam = { V(-3, 1.8, 22), V(-1.5, 1.5, 15) }, Look = Hero.Follow(env) },
			hero = { Mm = 50, Hand = 0.12, Ease = "Out", Cam = { h0, h1 }, Look = hl },
			two = { Mm = 40, Hand = 0.1, Ease = "Out", Cam = { t0, t1 }, Look = tl },
		},
		Slow = { { "surf", 0.72, Speed = 0.35, For = 0.55, In = 0.12, Out = 0.08 } },
		Cues = {
			{ "rise", 0, Act = { env.Either("leanCurious", "peek"), 0.3 }, Gaze = function()
				return env.Cloud.Core()
			end, Sfx = "WhooshLow", Opts = { Volume = 0.8 }, Do = function()
				env.Plain.Rain(0.2)
			end },
			{ "rise", 0.1, Sfx = "BedSky" },
			{ "rise", 0.2, Sfx = "TornadoLoop", Opts = { Volume = 0.55, FadeIn = 0.8 } },
			{ "rise", 0.55, Act = { "shieldFace", 0.35 }, Do = function()
				env.Wings("open")
			end, Sfx = "ClothRush" },
			{ "rise", 0.7, Sfx = "WhooshBig", Opts = { Land = 0.7 }, Shake = { 0.5, 0.9 } },
			{ "spiral", 0, Act = { "lifted", 0.4 }, Do = function()
				env.Plain.Rain(0)
				env.Wings("beat")
				env.Face("awe")
			end, Sfx = "CueWonder" },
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
			{ "grove", 0, Act = { env.Either("awe", "handsOnHead"), 0.3 }, Do = function()
				env.Wings("fold")
			end, Sfx = "StoneRise", Opts = { Volume = 0.6 }, Gaze = V(0, 40, -90) },
			{ "grove", 0.05, Loose = true, Shake = { 0.7, 0.8 }, Sfx = "HarpGliss", Do = function()
				S.Wave(LIME, 0.6, 130)
			end },
			{ "surf", 0, Do = function()
				env.PetShow(true)
				env.PetAir(false)
				env.PetPose("lean", 1.4)
			end, Act = { "reach", 0.3 }, Gaze = function()
				return (r.petAt or P) + V(0, 1, 0)
			end, Sfx = "WhooshBig", Opts = { Land = 0.8, Volume = 0.8 } },
			{ "surf", 0.3, Sfx = "PetJoy" },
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
	env.AvatarAt(CFrame.lookAt(A, V(0, 0, 0)) * CFrame.new(0, 4.6 * float, 0) * CFrame.Angles(0.12 * float * math.sin(w * 2.6), 0.5 * float * math.sin(w * 1.4), 0.1 * float * math.sin(w * 3.1)))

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
		set:Put(q.p, CFrame.lookAt(at, at + along) * flap)
	end

	S.Open(Kit.smooth(w, OFF - 0.35, AT.grove + 0.5), RGB(244, 255, 236))
	local green = Kit.smooth(w, AT.spiral + 1.2, AT.grove + 0.7)
	S.Paint("Ground", GREEN, green)
	S.Paint("Crater", RGB(236, 246, 226), green)
	S.Paint("Columns", RGB(236, 246, 226), green)
	S.Paint("Far", Takes.Tone(env, RGB(236, 250, 226)), green)
	S.Paint("Water", RGB(112, 196, 176), green)
	Hero.Grow(set, r.grass, Kit.seg(w, AT.grove - 0.5, AT.grove + 0.8) * 136)
	Hero.Run(env, set, r.moss, w, Kit.smooth(w, AT.grove - 0.4, AT.grove + 0.3))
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
