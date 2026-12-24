--!strict
-- Common: the breeze. The storm cloud draws one breath in and blows itself open; the gust runs out over the plain and takes
-- the whole storm with it. Behind it stands the sky of the section the player has flown in, and where its light passes the rock
-- turns to meadow. A last little cloud, white now, tips the pet out on the grass, or it comes out in a way of its own (Exits).
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local Hero = require(script.Parent:WaitForChild("HeroShots")) :: any
local Exits = require(script.Parent:WaitForChild("Exits")) :: any
local Takes = require(script.Parent:WaitForChild("Takes")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new
local RGB = Color3.fromRGB

local PLAN = Kit.Plan({
	{ "gust", 1.4, 0.95 },
	{ "open", 2.4 },
	{ "tumble", 1.35, 1.1 },
	{ "hero", 1.65, 1.55 },
	{ "two", 2.2, 1.9 },
})
local AT = PLAN.At
local BLOW = AT.gust + 0.5
local LAND = AT.tumble + 0.8
local WHITE, SUN, GREEN = Color3.new(1, 1, 1), RGB(255, 244, 200), RGB(104, 178, 80)
local NEST = V(3, 26, -12) -- the last little cloud
local MORNING = { ClockTime = 10, Brightness = 2, Ambient = RGB(124, 124, 130), OutdoorAmbient = RGB(152, 152, 162), AtmosphereDensity = 0.16, AtmosphereColor = RGB(190, 220, 255),
	AtmosphereDecay = RGB(120, 160, 220), Haze = 0.6 }

-- his moves in this world: he fills his chest with the cloud, rows with his arms against the blast, runs off as an aeroplane, and holds a
-- basket of hands under the wrong place (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.breezeFull = { Waist = K(24), Neck = K(14), LArm = K(-46, 0, -48), RArm = K(-46, 0, 48), LElbow = K(74), RElbow = K(74), LLeg = K(-5, 0, -4), RLeg = K(6, 0, 4), LKnee = K(-2), RKnee = K(-4) }
BodyPose.POSES.breezeMill = { Root = K(22), RootDrop = V(-0.1), Waist = K(-4), Neck = K(-12), LArm = K(-150, 0, -34), RArm = K(30, 0, 34), LElbow = K(4), RElbow = K(4), LLeg = K(42, 0, -10), RLeg = K(-20, 0, 10), LKnee = K(-20), RKnee = K(-22) }
BodyPose.POSES.breezeWingL = { RootDrop = V(0.34), Waist = K(-16), Neck = K(22), LArm = K(0, 0, -96), RArm = K(0, 0, 96), LElbow = K(2), RElbow = K(2), LLeg = K(68), RLeg = K(-26), LKnee = K(-66), RKnee = K(-58) }
BodyPose.POSES.breezeWingR = { RootDrop = V(0.34), Waist = K(-16), Neck = K(22), LArm = K(0, 0, -96), RArm = K(0, 0, 96), LElbow = K(2), RElbow = K(2), LLeg = K(-26), RLeg = K(68), LKnee = K(-58), RKnee = K(-66) }
BodyPose.POSES.breezeBasket = { RootDrop = V(-0.08), Waist = K(10), Neck = K(18), LArm = K(48, 0, 34), RArm = K(48, 0, -34), LElbow = K(44, 0, 16), RElbow = K(44, 0, -16), LLeg = K(24, 0, -16), RLeg = K(18, 0, 16), LKnee = K(-40), RKnee = K(-36) }
BodyPose.REACTIONS.breezeBreath = { { "breezeFull", 0.42, "out" } }
BodyPose.REACTIONS.breezeRow = { Loop = 2, { "breezeMill", 0.09, "out" }, { "breezeMill", 0.001 }, { "breezeMill", 0.22, "in", Add = { Root = K(-14), Waist = K(-10), LArm = K(180), RArm = K(180), LLeg = K(-22), RLeg = K(26) } },
	{ "breezeMill", 0.24, "out", Add = { LArm = K(360), RArm = K(360) } } }
BodyPose.REACTIONS.breezePlane = { Loop = 1, { "breezeWingL", 0.16, Hop = 0.14 }, { "breezeWingR", 0.16, Hop = 0.14 } }
BodyPose.REACTIONS.breezeCatch = { Loop = 2, { "breezeBasket", 0.16, "out" }, { "breezeBasket", 0.2, Hop = 0.16, Move = V(0.7, 0, -0.8), Add = { Waist = K(0, 0, -9), RLeg = K(0, 0, 14) } }, { "breezeBasket", 0.2, Hop = 0.16, Move = V(-0.6, 0, -0.8), Add = { Waist = K(0, 0, 9), LLeg = K(0, 0, -14) } } }
BodyPose.REACTIONS.breezeEmpty = { { "breezeBasket", 0.13, "out", Move = V(0, 0, -0.8), Add = { Waist = K(-20), Neck = K(-46) } } }

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

function World.Prepare(env: any)
	local set = Kit.Set(env, "Common")
	local r: any = { set = set, puffs = {}, feathers = {}, far = {} }
	env.Rare = r
	for i = 1, if env.Phone then 7 else 12 do -- the storm cloud's own cloth, flung past the lens
		local a = i * 2.399
		r.puffs[i] = { p = set:Piece(if i % 2 == 0 then "PuffA" else "PuffB", { World = "Shared", Scale = 0.05 + 0.08 * Kit.rnd(i) }), far = 15 + 26 * Kit.rnd(i, 3), spin = 5 * Kit.rnd(i, 4) - 2.5,
			dir = V(math.sin(a), 0.1 + 0.55 * Kit.rnd(i, 2), 0.45 + math.cos(a)).Unit }
	end
	r.nest = set:Piece("PuffB", { World = "Shared", Scale = 0.42 })
	r.nest2 = set:Piece("PuffA", { World = "Shared", Scale = 0.3 })
	r.fill = set:Lamp(18, RGB(255, 236, 208), 0) -- falls with the chick, under it and toward the lens: its shaded side went dark red and royal blue
	r.lawn = Hero.Floor(set, if env.Phone then { "Lawn1", "Lawn3" } else { "Lawn1", "Lawn2", "Lawn3", "Lawn4" }, RGB(76, 152, 66), RGB(152, 208, 96), 0.42)
	r.clouds = Hero.Clouds(set, { { -58, 34, -120, 1.1 }, { 14, 52, -170, 1.5 }, { 62, 27, -104, 0.8 }, { -20, 24, -210, 1.3 } }, Takes.Tone(env, WHITE))
	r.grass = Hero.Meadow(env, set, 116, { RGB(255, 255, 255), RGB(255, 226, 110), RGB(255, 176, 206) })
	r.side = env.Either(1, -1) -- the crane goes up on his side or on the other
	for i, c in { { -18.5, 37.5, 1.1 }, { -22.5, 34, 0.9 }, { -16, 33, 0.8 } } do -- they come up right before the crane's lens
		table.insert(r.grass, { d = 44 + i, k = c[3], cf = CFrame.new(c[1] * r.side, -0.05, c[2]) * CFrame.Angles(0, i * 2, 0), p = set:Piece(if i == 1 then "Bloom" else "Tuft", { World = "Shared", Scale = c[3], Color = if i == 1 then nil else GREEN }) })
	end
	-- the fair weather clouds behind the storm
	for i, c in { { -620, -150, -900, 1.5 }, { 460, -190, -1080, 1.7 }, { 1000, -150, -420, 1.4 }, { -1050, -170, -240, 1.4 }, { -120, -260, -1300, 1.5 } } do
		local at = V(c[1], c[2], c[3])
		set:Put(set:Piece(if i % 2 == 0 then "BankA" else "BankB", { World = "Shared", Scale = c[4], Color = Takes.Tone(env, WHITE) }), CFrame.lookAt(at, V(at.X * 2, at.Y, at.Z * 2)))
	end
	Takes.Far(env)
	Exits.Prepare(env, set, { Kind = "puff", Color = WHITE, Clod = GREEN, Land = "Land" })
	for i = 1, if env.Phone then 4 else 8 do
		r.feathers[i] = { p = set:Piece("Feather", { World = "Shared", Scale = 0.1 + 0.05 * Kit.rnd(i) }), x = 15 * Kit.rnd(i, 1) - 5, z = -2.5 - 6 * Kit.rnd(i, 2), y = 9 * Kit.rnd(i, 3), ph = i * 1.9 } -- behind the chick: none falls across its face
	end
	set:Burst("Gust", {
		{ n = 16, spec = { tex = T.wisp, life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 3, 7, 9 }), alpha = FXKit.fade(0.35, 0.1, 0.5), speed = NumberRange.new(38, 80), drag = 1.6, orient = Enum.ParticleOrientation.VelocityParallel,
			color = ColorSequence.new(WHITE), light = 0.5, rot = NumberRange.new(0) } },
		{ n = 20, spec = { tex = T.smoke, book = "once", life = NumberRange.new(0.8, 1.4), size = FXKit.seq({ 2, 6, 8 }), alpha = FXKit.fade(0.25, 0.05, 0.6), speed = NumberRange.new(16, 44), drag = 2.2, spread = Vector2.new(75, 75),
			color = ColorSequence.new(WHITE), light = 0.2, influence = 0.6 } },
	})
	set:Burst("Land", {
		{ n = 12, spec = { tex = T.petal, life = NumberRange.new(1, 1.9), size = FXKit.seq({ 0.36, 0.32, 0.2 }), alpha = FXKit.fade(0, 0.05, 0.7), speed = NumberRange.new(8, 18), drag = 2.4, accel = V(0, -6, 0), spin = NumberRange.new(-220, 220),
			spread = Vector2.new(70, 70), color = FXKit.cs(RGB(255, 246, 206), RGB(255, 214, 96)), light = 0, influence = 1 } },
		{ n = 5, spec = { tex = T.dust, life = NumberRange.new(0.4, 0.8), size = FXKit.seq({ 0.9, 2.2, 2.8 }), alpha = FXKit.fade(0.62, 0.06, 0.4), speed = NumberRange.new(5, 11), drag = 3, spread = Vector2.new(85, 85), color = ColorSequence.new(RGB(196, 220, 160)), light = 0, influence = 1 } },
	})
	r.petals = set:Stream("Petals", V(46, 18, 40), { tex = T.petal, life = NumberRange.new(4, 6), size = FXKit.seq({ 0.34, 0.34 }), alpha = FXKit.fade(0, 0.15, 0.8), speed = NumberRange.new(2, 4), accel = V(1.4, -1.1, 0.6), spin = NumberRange.new(-120, 120),
		color = FXKit.cs(WHITE, RGB(255, 224, 236)), light = 0, influence = 1, shape = Enum.ParticleEmitterShape.Box })
end

function World.Film(env: any, short: boolean)
	local A, C, P = env.Marks.Avatar, env.Marks.Cloud, env.Marks.Pet
	local set, S, r = env.Rare.set, env.Set, env.Rare
	local pet = Hero.Follow(env)
	local follow = function(): Vector3 -- (both of them: he waits with his hands out at the left edge)
		return pet() + env.Space:VectorToWorldSpace(V(-1.8, 0, 0))
	end
	local h0, hl = Kit.Hero(env, 30, 3, 50, 0.45)
	local h1 = Kit.Hero(env, 16, 4, 50, 0.52)
	local t0, tl = Kit.Two(env, 18, 4, 40, 1.24)
	local t1 = Kit.Two(env, 9, 5, 40, 1.16)
	local x = r.side
	local lens = env.Either(V(3.2, 0, 11), V(9.5, 0, 5.5))
	local GUST = CFrame.lookAt(C, C - lens + V(0, 3.5, 0)) * CFrame.Angles(-math.pi / 2, 0, 0) -- its cloud flies away from the lens: he is seen in it
	return PLAN:Film(env, short, {
		Cards = "hero",
		Exits = Exits,
		Arrive = { "tumble" },
		Shots = {
			gust = { Grade = { Contrast = 0.04, Saturation = -0.06, In = 0.9 }, Mm = 35, Hand = 0.55, Cam = env.Either({ V(3.2, 1.3, 11), V(4.6, 1.5, 12), V(7.2, 2.1, 18.5) }, { V(9.5, 1.2, 5.5), V(11, 1.5, 6.4), V(16, 2.4, 9.5) }), Look = { V(-2.2, 2.6, 0), V(-2.4, 3.2, 0) } },
			open = { Mm = { 24, 20 }, Ease = "InOut", Cam = { V(-16 * x, 3, 30), V(-15 * x, 18, 60), V(-6 * x, 58, 138) }, Look = { V(-6 * x, 6, -30), V(0, 26, -190) } },
			tumble = { Mm = { 50, 42 }, Hand = 0.45, Soft = 0.12, Cam = { V(7, 1.3, 17.5), V(4.4, 1.5, 13.5) }, Look = follow },
			hero = { Mm = 50, Hand = 0.12, Ease = "Out", Cam = { h0, h1 }, Look = hl },
			two = { Mm = 40, Hand = 0.1, Ease = "Out", Cam = { t0, t1 }, Look = tl },
		},
		Slow = { { "tumble", 0.42, Speed = 0.35, For = 0.5, In = 0.1, Out = 0.08 } },
		Cues = {
			{ "gust", 0, Act = { "breezeBreath", 0.3 }, Gaze = function()
				return C
			end, Sfx = "WhooshBig", Opts = { Land = 0.5, Volume = 0.8 } },
			{ "gust", 0.5, Do = function()
				env.Wings("open")
				env.Plain.Rain(0)
				env.Cloud.Hide()
				env.AvatarAt(CFrame.lookAt(A, V(0, 0, 0)))
			end, Act = { "breezeRow", 0.12 }, Sky = Takes.Sky(env, "Morning"), Light = { Takes.Light(env, MORNING), 1.1 }, Sfx = "HitMagic", Opts = { Volume = 0.6 }, Shake = { 0.9, 0.5 } },
			{ "gust", 0.5, Loose = true, Flash = { WHITE, 0.25 }, Do = function()
				env.Cloud.Pop(2)
				set:Fire("Gust", GUST, nil, 1)
				env.Punch(0.08)
			end },
			{ "gust", 0.52, Sfx = "BedSky" },
			{ "gust", 0.6, Sfx = "ClothRush" },
			{ "open", 0, Act = { "breezePlane", 0.2 }, Gaze = false, Sfx = "CueCalm" },
			{ "open", 0.25, Sfx = "HarpGliss", Loose = true, Do = function()
				S.Wave(SUN, 0.7, 110)
			end },
			{ "open", 0.7, Sfx = "SparkleRise", Opts = { Volume = 0.7 } },
			{ "open", 0.3, Do = function()
				env.Face("laugh")
			end },
			{ "tumble", 0, Stay = true, Do = function()
				env.Wings("fold")
			end },
			{ "tumble", 0, Act = { "breezeCatch", 0.2 }, Gaze = function()
				return (r.petAt or P) + V(0, 1, 0)
			end, Do = function()
				env.PetShow(true)
				env.PetAir(true)
				env.Face("awe")
			end, Sfx = "WhooshFast" },
			{ "tumble", 0.2, Sfx = "PetYelp" },
			{ "tumble", 0.8, Do = function()
				env.PetAir(false)
			end, Act = { "breezeEmpty", 0.15 }, Gaze = false, Sfx = "BodyThud", Opts = { Volume = 0.5 }, Shake = { 0.35, 0.2 } },
			{ "tumble", 0.8, Loose = true, Sfx = "LandingChime", Do = function()
				set:Fire("Land", P + V(0, 0.2, -1.8), nil, 1) -- behind its feet: the lens sees the chick, not the petals
			end },
			{ "hero", 0.45, Sfx = "PetJoy" },
		},
	})
end

function World.Step(env: any, film: any, dt: number)
	local r, S = env.Rare, env.Set
	local set = r.set
	local w = PLAN:Now(film, env.Short, dt)
	local C, P = env.Marks.Cloud, env.Marks.Pet
	set:Clock(film.Speed)
	if w < BLOW then -- one breath in, held
		local u = Kit.smooth(w, 0, 0.42)
		env.Cloud.Show(env.Color:Lerp(WHITE, u), 0.35 + 0.65 * u)
		env.Cloud.Knock(0.95 * u, 1.6 * u) -- it ducks, trembling
	end
	if w > AT.open and w < AT.hero and not env.Calm then -- he runs one round over the new meadow, an aeroplane leaning into its turn, and is back in time
		local a = 2 * math.pi * Kit.seg(w, AT.open + 0.1, AT.tumble - 0.05)
		local at = env.Marks.Avatar + V(7 * math.sin(a) + 3.5 * (1 - math.cos(a)), 0, 6.5 * (1 - math.cos(a)))
		local lean = -0.3 * Kit.smooth(a, 0, 0.6) * (1 - Kit.smooth(a, 5.6, 6.2))
		env.AvatarAt(CFrame.lookAt(at, at + V(7 * math.cos(a) + 3.5 * math.sin(a), 0, 6.5 * math.sin(a) - 1.75 * Kit.smooth(a, 6, 6.28))) * CFrame.Angles(0, 0, lean))
	end
	S.Open(Kit.smooth(w, BLOW, AT.open + 1.7), WHITE)
	local green = Kit.smooth(w, AT.open + 0.15, AT.open + 1.7)
	S.Paint("Ground", GREEN, green)
	S.Paint("Crater", WHITE, green)
	S.Paint("Rubble", WHITE, green * 0.5)
	S.Paint("Columns", WHITE, green)
	S.Paint("Far", WHITE, green)
	S.Paint("Water", RGB(74, 150, 196), green)
	Hero.Grow(set, r.grass, Kit.seg(w, AT.open + 0.25, AT.open + 1.6) * 150)
	Hero.Run(env, set, r.lawn, w, Kit.smooth(w, AT.open + 0.3, AT.open + 0.9)) -- the wind goes through the grass in bands
	Hero.Drift(env, set, r.clouds, w, Kit.smooth(w, AT.open + 0.2, AT.open + 1.2))
	for i, q in r.puffs do
		local t = w - BLOW - 0.02
		if t > 0 and t < 1.5 then
			local u = 1 - (1 - t / 1.5) ^ 2.6
			set:Put(q.p, CFrame.new(C + q.dir * q.far * u + V(0, 2 * u, 0)) * CFrame.Angles(q.spin * u, i, q.spin * u * 0.7))
			q.p.Part.Transparency = Kit.smooth(t, 0.7, 1.5)
		else
			set:Hide(q.p)
		end
	end
	local own = not Exits.Step(env, set, w - AT.tumble)
	if own and w > BLOW + 0.3 then
		local bob = V(0.4 * math.sin(w), 0.5 * math.sin(w * 1.4), 0)
		local tip = Kit.smooth(w, AT.tumble - 0.1, AT.tumble + 0.2) -- it leans over and lets go
		set:Put(r.nest, CFrame.new(NEST + bob + V(0, 1.4, -1.5)) * CFrame.Angles(0.35 * tip, 0.4, -0.3 * tip))
		set:Put(r.nest2, CFrame.new(NEST + bob + V(-4.6, 0.6, -2)) * CFrame.Angles(0, 1.1, -0.2 * tip))
	end
	local u, land = Kit.seg(w, AT.tumble + 0.1, LAND), if own then LAND else AT.tumble + r.exit.Land
	local at = if own then V(Kit.lerp(NEST.X, P.X, u), P.Y + NEST.Y * (1 - u * u) + Hero.Bounce(w, LAND, 1.1), Kit.lerp(NEST.Z, P.Z, u)) else r.petAt or P
	r.fill.Light.Brightness = 0.3 * Kit.seg(w, AT.tumble - 0.2, AT.tumble - 0.1) * (1 - Kit.smooth(w, land, land + 0.5)) -- on before the cut: light shows a frame late
	set:Put(r.fill, CFrame.new(at + V(2, -3, 6)))
	if own and w >= AT.tumble then -- head over heels at once, so the slow motion has its yelping face and not its soles
		Hero.Place(env, at, nil, if u < 1 then CFrame.Angles(math.pi * 2 * Kit.out(u, 0, 0.9, 2.2), 0, 0.5 * math.sin(u * 7) * (1 - u)) else nil)
	end
	for _, f in r.feathers do -- the pet's cloud lined its nest with them
		if w > AT.tumble + 0.3 then
			local t = w - AT.tumble
			local y = (f.y - 0.75 * t) % 9
			set:Put(f.p, CFrame.new(f.x + 1.2 * math.sin(t * 1.1 + f.ph), 0.2 + y, f.z + 0.8 * math.sin(t * 0.8 + f.ph)) * CFrame.Angles(1.2 * math.sin(t * 1.3 + f.ph), f.ph + t * 0.7, 1.1 + 0.6 * math.cos(t * 1.7 + f.ph)))
		else
			set:Hide(f.p)
		end
	end
	set:Put(r.petals, CFrame.new(-6, 11, -4))
	set:Rate(r.petals, if w > AT.open + 0.8 then 12 else 0)
	set:Flush()
end

function World.Clean(env: any)
	Kit.Clean(env)
	env.Rare = nil
end

return World
