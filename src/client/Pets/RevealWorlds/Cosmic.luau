--!strict
-- Cosmic: gravity and galaxies. Gravity lets go: pebbles, the water of the puddles and the player leave the ground, the plain
-- tears into plates, then drops away and a galaxy turns under the player's feet. Small between planets, he plays with worlds
-- the size of marbles. Then everything falls into one point, and out of it a new galaxy is born with the pet at its heart.
-- The camera is weightless too: it rolls slowly through every shot until the ground is back.
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new

local PLAN = Kit.Plan({
	{ "drift", 2.4, 1.3 },
	{ "tear", 2.6 },
	{ "drop", 2.2, 1.2 },
	{ "speck", 2.6 },
	{ "play", 1.7 },
	{ "implode", 1.2 },
	{ "nova", 2.4, 2.1 },
	{ "face", 1.2 },
	{ "hero", 2.7, 2.6 },
	{ "two", 4.7, 3.35 },
})
local AT = PLAN.At
local SNAP = AT.nova + 1.3
local FLOAT = 9 -- how high the player and the cloud drift, studs
local STONE: Color3 = (require(((script.Parent :: Instance).Parent :: Instance):WaitForChild("RevealSet") :: ModuleScript) :: any).MARBLE -- the plates hold a share of the garden's floor and lie in its light
local MAGENTA, VIOLET, ICE = Color3.fromRGB(255, 110, 240), Color3.fromRGB(150, 100, 255), Color3.fromRGB(150, 226, 255)
local SPOT = V(-9, 0, 8.6) -- the edge of the shared plain's nearest puddle, in front of the first lens: it rises as beads
-- how fast the stones drift along the film's bars: strips a second, from which second on
local RIDE = { { 0, 0.03 }, { AT.implode, 0.4 }, { AT.nova, 0.03 } }

-- his moves in this world: he grows light, is lifted by the scruff and grabs for the ground, paddles like a dog, spins a planet on his finger, is
-- drawn off feet first, tumbles as a ball and sticks the landing like a gymnast (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.orbLight = { RootDrop = V(-0.14), Waist = K(-12), Neck = K(-22), LArm = K(4, 0, -34), RArm = K(4, 0, 34), LElbow = K(14), RElbow = K(14), LLeg = K(10, 0, -3), RLeg = K(10, 0, 3), LKnee = K(-6), RKnee = K(-6) }
BodyPose.POSES.orbCat = { Root = K(-14), Waist = K(-50), Neck = K(34), LArm = K(84, 0, -4), RArm = K(58, 0, 4), LElbow = K(4), RElbow = K(10), LLeg = K(6, 0, -10), RLeg = K(34, 0, 10), LKnee = K(-28), RKnee = K(-46) }
BodyPose.POSES.orbDogL = { Waist = K(4), Neck = K(26), LArm = K(128, 0, -10), RArm = K(44, 0, 14), LElbow = K(14), RElbow = K(86), LLeg = K(44, 0, -8), RLeg = K(-12, 0, 8), LKnee = K(-62), RKnee = K(-16) }
BodyPose.POSES.orbDogR = { Waist = K(4), Neck = K(26), LArm = K(44, 0, -14), RArm = K(128, 0, 10), LElbow = K(86), RElbow = K(14), LLeg = K(-12, 0, -8), RLeg = K(44, 0, 8), LKnee = K(-16), RKnee = K(-62) }
BodyPose.POSES.orbTip = { Waist = K(4, -8, 6), Neck = K(8, -4, -8), LArm = K(-10, 0, -46), RArm = K(74, 0, 8), LElbow = K(14, 0, 86), RElbow = K(28), LLeg = K(8, 0, -4), RLeg = K(34, 0, 4), LKnee = K(-14), RKnee = K(-70) }
BodyPose.POSES.orbLong = { Root = K(80), Waist = K(6), Neck = K(-16), LArm = K(170, 0, -14), RArm = K(170, 0, 14), LElbow = K(4), RElbow = K(4), LLeg = K(-3, 0, -5), RLeg = K(-3, 0, 5) }
BodyPose.POSES.orbBall = { Waist = K(-34), Neck = K(-26), LArm = K(78, 0, 14), RArm = K(78, 0, -14), LElbow = K(70), RElbow = K(70), LLeg = K(118, 0, -6), RLeg = K(118, 0, 6), LKnee = K(-128), RKnee = K(-128) }
BodyPose.POSES.orbStick = { RootDrop = V(0.34), Waist = K(-32), Neck = K(26), LArm = K(96, 0, -30), RArm = K(96, 0, 30), LElbow = K(4), RElbow = K(4), LLeg = K(78, 0, -7), RLeg = K(78, 0, 7), LKnee = K(-98), RKnee = K(-98) }
BodyPose.POSES.orbProud = { RootDrop = V(-0.05), Waist = K(18), Neck = K(10), LArm = K(-6, 0, -146), RArm = K(-6, 0, 146), LElbow = K(2), RElbow = K(2), LLeg = K(-3, 0, 3), RLeg = K(-3, 0, -3) }
BodyPose.POSES.orbHug = { Waist = K(6), Neck = K(6), LArm = K(-4, 0, -12), RArm = K(-4, 0, 12), LElbow = K(84), RElbow = K(84), LLeg = K(4, 0, 2), RLeg = K(4, 0, -2), LKnee = K(-8), RKnee = K(-8) }
BodyPose.REACTIONS.orbGrab = { Loop = 2, { "orbCat", 0.5 }, { "orbCat", 0.26, Add = { LArm = K(-28), RArm = K(28), LLeg = K(28), RLeg = K(-28), LKnee = K(-18), RKnee = K(18) } }, { "orbCat", 0.26 } }
BodyPose.REACTIONS.orbPaddle = { Loop = 1, { "orbDogL", 0.22 }, { "orbDogR", 0.22 } }
BodyPose.REACTIONS.orbSpin = { Loop = 2, { "orbTip", 0.45 }, { "orbTip", 0.17, Add = { RArm = K(6), Neck = K(0, 0, 5) } }, { "orbTip", 0.17 } }
BodyPose.REACTIONS.orbDragged = { Loop = 2, { "orbLong", 0.4, "in" }, { "orbLong", 0.09, Add = { LArm = K(-16), RArm = K(12), LLeg = K(8), RLeg = K(-8) } }, { "orbLong", 0.09, Add = { LArm = K(12), RArm = K(-16), LLeg = K(-8), RLeg = K(8) } } }
BodyPose.REACTIONS.orbRoll = { Loop = 2, { "orbBall", 0.1, "out" }, { "orbBall", 0.001 }, { "orbBall", 0.62, Add = { Root = K(360) } } }
BodyPose.REACTIONS.orbLand = { { "orbStick", 0.1, "out" }, { "orbStick", 0.3, Add = { RootDrop = V(0.08), Waist = K(-6) } }, { "orbStick", 0.3 } }
BodyPose.REACTIONS.orbTada = { { "orbProud", 0.2, "over" }, { "orbProud", 0.12, Add = { Root = K(0, 0, 12), RLeg = K(0, 0, 26), LLeg = K(0, 0, -12) } }, { "orbProud", 0.14, Add = { Root = K(0, 0, -8), LLeg = K(0, 0, -16), RLeg = K(0, 0, 8) } }, { "orbProud", 0.14, "out" } }
BodyPose.REACTIONS.orbGlee = { Loop = 1, { "orbHug", 0.2, "out", Hop = 0.08, Add = { Waist = K(0, 0, 8), Neck = K(4, 0, 12) } }, { "orbHug", 0.22, Hop = 0.08, Add = { Waist = K(0, 0, -8), Neck = K(4, 0, -12) } } }

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

function World.Prepare(env: any)
	local set = Kit.Set(env, "Cosmic")
	Kit.NoFar(env)
	local r: any = { set = set }
	env.Rare = r
	r.galaxy = set:Piece("Galaxy", { Far = true, Scale = 1, Color = Color3.fromRGB(140, 132, 150) }) -- neon burns about three times as bright as its colour
	r.disc = set:Board(set:Picture("Galaxy", Vector2.new(210, 210), 1.3, true), true)
	r.glow = { set:Lamp(60, MAGENTA, 0), set:Lamp(60, VIOLET, 0), set:Lamp(60, MAGENTA, 0) }
	r.pool, r.poolOn = set:Picture("Galaxy", Vector2.new(60, 60), 1.3) -- a small one under the pet's feet
	r.ring = set:Piece("PlanetRing", { Far = true, Scale = 1, Color = Color3.fromRGB(196, 178, 204) }) -- (in full light its belts are one pale pink)
	r.blue = set:Piece("PlanetBlue", { Far = true, Scale = 1 })
	r.near = set:Piece("PlanetBlue", { Scale = 0.24 }) -- (small enough to be seen whole, in its own land and sea: larger and tinted it was one dark blue wall)
	if r.near.Part then
		Kit.Shine.Halo(r.near.Part, { Color = ICE, Size = 34, Alpha = 0.55 }) -- its air
	end
	r.toys = {
		{ p = set:Piece("PlanetBlue", { Scale = 0.022 }), r = 0, ph = 0, y = 0 },
		{ p = set:Piece("PlanetRing", { Scale = 0.02 }), r = 3.3, ph = 1.2, y = 0.5 },
		{ p = set:Piece("PlanetBlue", { Scale = 0.012, Color = Color3.fromRGB(255, 170, 190) }), r = 2.6, ph = 3.9, y = -0.9 },
		{ p = set:Piece("PlanetRing", { Scale = 0.012, Color = Color3.fromRGB(170, 255, 230) }), r = 4.0, ph = 5.2, y = 1.3 },
	}
	r.island = set:Piece("Island", { Scale = 1.15, Shadow = true, Color = Color3.fromRGB(168, 142, 200) })
	if r.island.Part then
		r.island.Part.Reflectance = 0.4 -- the clouds of colour of the sky lie in it
	end
	r.plates = {}
	for i = 1, 17 do
		local p = set:Piece(string.format("Plate%02d", i), { Far = true, World = "Stage", Color = STONE, Shadow = true, Middle = true })
		local home = p.Home or Vector3.zero
		-- low: under the player and before the lens the ground sinks, so that it never comes between the two
		r.plates[i] = { p = p, home = home, low = home.Z > 10 or V(home.X, 0, home.Z).Magnitude < 60, a = Kit.rnd(i, 1), b = Kit.rnd(i, 2), c = Kit.rnd(i, 3) }
	end
	r.rocks = {}
	for i = 1, if env.Phone then 12 else 22 do
		r.rocks[i] = { p = set:Piece(({ "RockA", "RockB", "RockC" })[i % 3 + 1], { World = "Stage", Scale = 0.12 + 0.5 * Kit.rnd(i, 4) ^ 2, Color = Color3.fromRGB(190, 170, 214) }), a = Kit.rnd(i, 5) * math.pi * 2, d = 20 + 62 * Kit.rnd(i, 6), y = (Kit.rnd(i, 7) - 0.4) * 40,
			spin = V(Kit.rnd(i, 8) - 0.5, Kit.rnd(i, 9) - 0.5, Kit.rnd(i, 10) - 0.5) * 2 }
	end
	r.drops = {}
	for i = 1, if env.Phone then 7 else 13 do
		r.drops[i] = { p = set:Piece("Drop", { Scale = 0.2 + 0.5 * Kit.rnd(i, 11) ^ 1.5, Material = Enum.Material.Neon, Color = Color3.fromRGB(140, 160, 190), Alpha = 0.55 }), at = SPOT + V((Kit.rnd(i, 12) - 0.5) * 9, 0, (Kit.rnd(i, 13) - 0.5) * 4), late = Kit.rnd(i, 14) * 1.1, h = 3 + 8 * Kit.rnd(i, 15) }
	end

	set:Burst("Nova", { -- the birth: a white heart, streaks thrown past the lens, clouds of colour that stay
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.34), size = FXKit.seq({ 8, 44, 12 }), alpha = FXKit.fade(0, 0.1, 0.6), color = FXKit.hot(MAGENTA) } }, -- over before time slows down: the galaxy is what is seen then
		-- the stars fly to the sides and away: one that comes at the lens is a white blot before the pet
		{ n = 70, spec = { tex = T.star4, life = NumberRange.new(1.4, 3), size = FXKit.seq({ 0.5, 2.6, 1.5, 0 }), alpha = FXKit.fade(0, 0.05, 0.5), speed = NumberRange.new(40, 130), drag = 1.4, brightness = 2.4,
			spread = Vector2.new(100, 100), color = FXKit.cs(Color3.new(1, 1, 1), ICE, MAGENTA), spin = NumberRange.new(-90, 90) } },
		{ n = 9, spec = { tex = T.nebula, life = NumberRange.new(1.8, 3), size = FXKit.seq({ 6, 18, 28 }), alpha = FXKit.fade(0.74, 0.1, 0.5), speed = NumberRange.new(34, 84), drag = 1.6, color = FXKit.cs(MAGENTA, VIOLET), spin = NumberRange.new(-20, 20) } },
		{ n = 26, spec = { tex = T.streak, life = NumberRange.new(0.8, 1.5), size = FXKit.seq({ 2, 8, 0 }), alpha = FXKit.fade(0.1, 0.05, 0.6), speed = NumberRange.new(70, 170), drag = 1.5, orient = Enum.ParticleOrientation.VelocityParallel,
			spread = Vector2.new(180, 180), color = FXKit.cs(ICE, MAGENTA), brightness = 1.6 } },
	})
	set:Burst("Touch", { { n = 16, spec = { tex = T.star4, life = NumberRange.new(0.5, 1.1), size = FXKit.seq({ 0, 0.42, 0 }), alpha = FXKit.fade(0, 0.1, 0.4), speed = NumberRange.new(3, 9), drag = 2, color = FXKit.cs(Color3.new(1, 1, 1), ICE), brightness = 2 } } })
	set:Burst("Crack", { -- the plates break loose
		{ n = 9, spec = { tex = T.smoke, book = "once", life = NumberRange.new(1.2, 2), size = FXKit.seq({ 8, 22, 30 }), alpha = FXKit.fade(0.55, 0.06, 0.5), speed = NumberRange.new(16, 46), drag = 2, accel = V(0, 10, 0),
			spread = Vector2.new(80, 80), color = FXKit.cs(Color3.fromRGB(196, 170, 226)), light = 0, influence = 1 } },
		{ n = 26, spec = { tex = T.ember, life = NumberRange.new(1.2, 2.4), size = FXKit.seq({ 1.5, 1, 0 }), alpha = FXKit.fade(0, 0.05, 0.4), speed = NumberRange.new(20, 66), drag = 1.2, accel = V(0, 14, 0),
			spread = Vector2.new(60, 60), color = FXKit.cs(ICE, MAGENTA), brightness = 2.2 } },
	})
	set:Burst("Land", FXKit.recipe.impact(8, 0.8))
	r.up = set:Stream("Up", V(90, 1, 80), { tex = T.spark, life = NumberRange.new(2.4, 4), size = FXKit.seq({ 0.3, 0.26, 0 }), alpha = FXKit.fade(0.05, 0.1, 0.3), speed = NumberRange.new(2, 8), spread = Vector2.new(6, 6), accel = V(0, 2.4, 0),
		color = FXKit.cs(ICE, MAGENTA), brightness = 1.8, shape = Enum.ParticleEmitterShape.Box })
	r.suck = set:Stream("Suck", V(110, 110, 110), { tex = T.streak, life = NumberRange.new(0.5, 0.8), size = FXKit.seq({ 0.5, 5, 0.5 }), alpha = FXKit.fade(0.1, 0.3, 0.3), speed = NumberRange.new(60, 80), spread = Vector2.zero,
		orient = Enum.ParticleOrientation.VelocityParallel, color = FXKit.cs(ICE, MAGENTA), brightness = 2, shape = Enum.ParticleEmitterShape.Sphere, style = Enum.ParticleEmitterShapeStyle.Surface, inward = true })
	r.twinkle = set:Stream("Twinkle", V(110, 60, 90), { tex = T.twinkle, book = "loop", life = NumberRange.new(2, 4), size = FXKit.seq({ 0, 0.8, 0 }), alpha = FXKit.fade(0.05, 0.2, 0.4), speed = NumberRange.new(0.2, 1), color = FXKit.cs(Color3.new(1, 1, 1), ICE, MAGENTA),
		shape = Enum.ParticleEmitterShape.Box })
	Kit.Preload(env, { "Deep" }, { "Galaxy", "RimCosmic" })
	set:Edge("Cosmic")
end

function World.Film(env: any, short: boolean)
	local A, P, C = env.Marks.Avatar, env.Marks.Pet, env.Marks.Cloud + V(0, FLOAT, 0)
	local AWAY = CFrame.new(C) * CFrame.Angles(-math.pi / 2, 0, 0) -- a burst fired here opens away from the lens
	local set, r = env.Rare.set, env.Rare
	local toPet = (V(P.X, 0, P.Z) - V(A.X, 0, A.Z)).Unit
	local air = V(0, FLOAT, 0)
	local two, twoLook = Kit.Two(env, 6, -4.2, 32, Kit.Room(env))
	local turn0, heroLook0 = Kit.Hero(env, 66, 2, 28, 0.38)
	local turn1, heroLook1 = Kit.Hero(env, 42, -1.5, 28, 0.43)
	local turn2, heroLook2 = Kit.Hero(env, 16, -4, 28, 0.46)
	local play0, playLook = Kit.Face(env, V(5.6, 0.4, 7), 70, 0.4, V(0.7, -0.3, 0.8))
	local play1 = Kit.Face(env, V(3.2, 0.2, 8), 70, 0.46)
	local face0, faceLook = Kit.Face(env, V(6.2, 0.3, 5.4), 75, 0.54)
	local face1 = Kit.Face(env, V(5.2, 0.1, 5.8), 75, 0.62)
	r.behind = { hero = Kit.Behind(env, turn2, turn0), two = Kit.Behind(env, two) }
	r.far = (two - P).Magnitude
	local x = env.Either(1, -1)
	return PLAN:Film(env, short, {
		Cards = "hero",
		Faces = true,
		Bed = "BedVoid",
		Music = { "CueLegendary", "nova", 1.3 },
		Shots = {
			drift = { Cam = { A + V(9, 0.7, 11), A + V(6.4, 2.6, 10) }, Look = { A + V(0.8, 2.4, 1), A + V(0.4, 8.9, 0) }, Mm = 26, Roll = { 0, 13 }, Soft = 0.2 },
			tear = { Cam = { V(-14, 14, 84), V(-4, 52, 112) }, Look = { V(-3, 8, -10), V(-3, 22, -40) }, Mm = 21, Roll = { -7, 9 }, Hand = 0.2 },
			drop = { Cam = { A + air + V(0.5, 21, 2), A + air + V(0, 15, 0.8) }, Look = A + air + V(0, -140, -18), Mm = 25, Roll = { -20, 38 }, Ease = "Linear" },
			speck = { Cam = { A + V(16 * x, 6, 150), A + V(30 * x, 22, 168) }, Look = { A + V(-8 * x, 14, 0), A + V(-20 * x, 20, 0) }, Mm = 24, Roll = { 12 * x, -8 * x }, Ease = "Linear" },
			play = { Cam = { play0, play1 }, Look = playLook, Mm = 70, Soft = 0.45, Roll = { 6, -4 } },
			implode = { Cam = { C + V(9, 1, 25), C + V(20, 3, 62) }, Look = C, Mm = { 20, 50 }, Roll = { -4, 8 }, Ease = "Out" }, -- the lens closes in as the camera backs away: the sky rushes into the point, then all of it hangs still
			nova = { Cam = { C + V(5, -1.5, 27), P + V(-2, 5, 38) }, Look = { C, Kit.PetMid(env) + V(-1, 3, 0) }, Mm = { 26, 22 }, Hand = 0.25, Roll = { 8, 0 } },
			face = { Cam = { face0, face1 }, Look = faceLook, Mm = 75, Soft = 0.6, Hand = 0.1 },
			hero = { Cam = { turn0, turn1, turn2 }, Look = { heroLook0, heroLook1, heroLook2 }, Mm = 28, Ease = "Out" },
			two = { Cam = { two + V(-4, 0.5, 1), two }, Look = twoLook, Mm = 32, Ease = "Out", Hand = 0.05 },
		},
		Slow = { { "nova", 0.3, Speed = 0.17, For = 1.5, In = 0.1, Out = 0.06 } },
		Cues = {
			{ "drift", 0, Sfx = "TimeStop", Opts = { Volume = 0.6 }, Act = { "orbLight", 0.3 }, Gaze = A + V(5, 0, 5), Do = function()
				env.Plain.Rain(0.9, 0.08)
			end },
			{ "drift", 0.4, Sfx = "RiserReverse", Land = { "tear", 0.25 }, Act = { "orbGrab", 0.5 }, Gaze = false, Do = function()
				env.Face("wince")
				env.Plain.Rain(0.8, 0.12, true)
				env.Wings("open")
			end },
			{ "drift", 0.9, Sfx = "HitSub", Opts = { Volume = 0.6 }, Shake = { 0.4, 0.5 } },
			{ "tear", 0, Sky = "Deep", Light = { { Brightness = 1.1, Ambient = Color3.fromRGB(86, 70, 132), OutdoorAmbient = Color3.fromRGB(120, 98, 180), AtmosphereDensity = 0.16 }, 1.6 } },
			{ "tear", 0.25, Sfx = "HitCrater", Gap = true, Shake = { 2, 0.9 }, Do = function()
				for _, g in { env.Plain.Ground, env.Plain.Crater } do
					for _, part in g do
						if part.Name == "Core" or part.Name == "Crater" then
							set:Away(part)
						end
					end
				end
				env.Plain.Show(false, "Water")
				r.torn = true
			end },
			{ "tear", 0.25, Loose = true, Flash = { VIOLET, 0.3 }, Do = function()
				local far = {}
				for i = 0, 4 do -- round the far half of the plain: the lens stands on the near one
					local a = math.pi * (1 + i / 4)
					far[i + 1] = CFrame.new(math.cos(a) * 52, 1, math.sin(a) * 52)
				end
				set:FireAll("Crack", far)
			end },
			{ "tear", 0.5, Sfx = "StoneRise", Shake = { 0.8, 1.8 }, Act = { "orbPaddle", 0.2 } },
			{ "tear", 1.3, Sfx = "WhooshLow" },
			{ "drop", 0, Only = "Short", Ahead = 0.3, Sky = "Deep" }, -- the storm of the shot before still hides the change here
			{ "drop", 0, Act = { "orbPaddle", 0.2 }, Sky = "Deep", Sfx = "WhooshBig", Do = function()
				env.Face("awe")
				env.Plain.Rain(0)
				env.Plain.Show(false)
				r.torn, r.space = true, true
			end, Light = { { Brightness = 1.45, Ambient = Color3.fromRGB(104, 84, 150), OutdoorAmbient = Color3.fromRGB(138, 110, 190), AtmosphereDensity = 0 }, 0 }, Gaze = V(-9, -200, 0) },
			{ "drop", 0.2, Sfx = "HitSub" },
			{ "drop", 0.9, Sfx = "ChoirSwell" },
			{ "speck", 0, Gaze = V(-120, 60, -400) },
			{ "speck", 0.35, Sfx = "WhooshBy", Opts = { Speed = 0.7 } },
			{ "speck", 1.6, Sfx = "SparkleRise", Opts = { Volume = 0.5 } },
			{ "play", 0, Act = { "orbSpin", 0.45 }, Gaze = function()
				return r.toy
			end, Do = function()
				env.Face("laugh")
			end },
			{ "play", 0.95, Sfx = "CrystalRing", Loose = true, Do = function()
				if r.toy then
					set:Fire("Touch", r.toy)
				end
			end },
			{ "implode", 0, Sfx = "RiserReverse", Land = { "implode", 0.54 }, Shake = { 0.7, 1.1 }, Act = { "orbDragged", 0.4 }, Gaze = false, Do = function()
				env.Face("wince")
				env.Cloud.Show(MAGENTA, 1.8)
			end },
			{ "implode", 0.54, Do = function()
				env.Cloud.Hide()
			end },
			{ "implode", 0.56, Sfx = "Hush", Opts = { For = 1.1, To = 0.02 } }, -- the held breath: all that was is one small thing in the air
			{ "nova", 0, Act = { "orbRoll", 0.1 }, Do = function()
				env.Face("wince")
				env.PetShow(true)
				env.PetAir(true)
				env.PetBlack(true, MAGENTA)
				env.PetPose("hop", 2)
			end },
			{ "nova", 0.06, Loose = true, Sfx = "HitBoom", Shake = { 2.4, 1 }, Do = function()
				set:Fire("Nova", AWAY)
			end },
			{ "nova", 0.1, Sfx = "ChoirHit" },
			{ "nova", 1.26, Loose = true, Flash = { Color3.fromRGB(255, 206, 255), 0.4 }, Sfx = "HitBraam", Gap = true, Shake = { 2.2, 0.8 }, Do = function()
				set:Fire("Nova", AWAY, nil, 0.8)
				set:Fire("Land", CFrame.new(A), MAGENTA)
			end },
			{ "nova", 1.3, Act = { "orbLand", 0.1 }, Do = function()
				env.PetBlack(false)
				env.Wings("fold")
			end },
			{ "nova", 2.1, Loose = true, Sfx = "HitMagic", Do = function()
				set:Fire("Land", CFrame.new(P), MAGENTA, 1.2)
			end },
			{ "nova", 2.12, Act = { "orbTada", 0.2 }, Do = function()
				env.Face("laugh")
				env.PetAir(false)
			end },
			{ "face", 0, Act = { "orbGlee", 0.2 }, Gaze = function()
				return Kit.PetMid(env)
			end, Do = function()
				env.Face("laugh")
				env.AvatarAt(CFrame.lookAt(A, A + (toPet + V(0, 0, 0.6)).Unit))
			end },
			{ "hero", 0.7, Sfx = "PetJoy" },
		},
	})
end

function World.Step(env: any, film: any, dt: number)
	local r = env.Rare
	local set = r.set
	local w, shot = PLAN:Now(film, env.Short, dt)
	local A, P, C = env.Marks.Avatar, env.Marks.Pet, env.Marks.Cloud + V(0, FLOAT, 0)
	set:Clock(film.Speed)
	Kit.Raise(env, FLOAT * Kit.smooth(w, 0.7, AT.tear + 1.1) + math.sin(w * 1.1) * 0.3)
	local pull = if w < AT.implode then 0 elseif w < AT.nova then Kit.into(w, AT.implode, AT.implode + 0.58, 2.3) else 0
	-- a point that is drawn into the cloud on a spiral, and how much of its size is left
	local function drawn(at: Vector3): Vector3
		if pull <= 0 then
			return at
		end
		return C + CFrame.Angles(0, pull * pull * 3, 0) * ((at - C) * (1 - pull))
	end
	local left = math.max(1 - pull, 0.01)

	-- the player: off his feet, slowly turning, thrown back by the birth, down on the island
	if w < SNAP + 0.02 then
		local up = Kit.smooth(w, 0.4, AT.tear + 0.9) * (1 - Kit.into(w, AT.nova + 0.4, SNAP, 2))
		local loose = up * (if shot == "play" then 0.35 else 1)
		local back = Kit.out(w, AT.nova, AT.nova + 0.5) * (1 - Kit.smooth(w, AT.nova + 0.5, SNAP))
		local face = if shot == "play" then V(0.55, 0, 1) elseif shot == "drift" or shot == "tear" then V(0.9, 0, 0.5) elseif shot == "implode" then V(1, 0, -0.1) else V(0.3, 0, -1)
		local at = A + V(0, FLOAT * up + math.sin(w * 1.3) * 0.35 * up, 0) + V(-5, 1, 5) * back + (C - A) * 0.35 * pull
		local tip = if shot == "drop" then -1.05 else math.sin(w * 0.8) * 0.3
		env.AvatarAt(CFrame.lookAt(at, at + face) * CFrame.new(0, 2.6, 0) * CFrame.Angles(tip * loose + back * 0.5, math.sin(w * 0.5) * 0.4 * loose, math.sin(w * 0.9 + 1) * 0.34 * loose) * CFrame.new(0, -2.6, 0))
	end

	-- the shared plain comes loose: the storm drifts off and lets the stars in, stones, then the fallen columns
	if not r.space then
		env.Set.Open(Kit.into(w, AT.tear + 0.2, AT.drop + 0.6, 1.6), Color3.fromRGB(206, 160, 255))
		local inv = env.Space:Inverse()
		for i, part in env.Plain.Rubble do
			local home = inv * env.Plain.Home[part]
			local v = Kit.smooth(w, 0.15 + Kit.rnd(i, 1) * 1.2, 2.2 + Kit.rnd(i, 1) * 2.4)
			local spin = (w - 0.15) * v
			set:Move(part, env.Space * CFrame.new(home.Position + V(0, v * (4 + 34 * Kit.rnd(i, 2)), 0)) * CFrame.Angles(spin * (Kit.rnd(i, 3) - 0.5) * 1.6, spin * (Kit.rnd(i, 4) - 0.5) * 2, 0) * home.Rotation)
		end
		for i, part in env.Plain.Columns do
			local home = inv * env.Plain.Home[part]
			local v = Kit.smooth(w, AT.tear + 0.3 + Kit.rnd(i, 5) * 0.7, AT.drop + 0.5)
			set:Move(part, env.Space * CFrame.new(home.Position + V(0, v * (24 + 70 * Kit.rnd(i, 6)), 0)) * CFrame.Angles(v * (Kit.rnd(i, 7) - 0.5) * 1.3, v * (Kit.rnd(i, 8) - 0.5) * 1.6, v * 0.4) * home.Rotation)
		end
	end
	for i, d in r.drops do -- the puddle leaves in beads: drawn out long as they come off the water, then they wobble
		local v = Kit.smooth(w, 0.15 + d.late, 1.9 + d.late)
		if v > 0 and w < AT.drop then
			local pull = math.sin(math.min(v * 5, 1) * math.pi)
			local wob = math.sin(w * 7 + i * 2) * 0.2 * (1 - v * 0.5)
			set:Size(d.p, V(1 + wob - 0.35 * pull, 1 - wob + 0.9 * pull, 1 + wob * 0.6 - 0.35 * pull) * math.min(1, v * 12))
			set:Put(d.p, CFrame.new(d.at + V(math.sin(w * 0.8 + i) * 0.8, v * d.h + w * 0.7, 0)) * CFrame.Angles(0, i, 0.15 * math.sin(w * 1.3 + i)))
		else
			set:Hide(d.p)
		end
	end

	-- the plates: the ground breaks where it lay, over the light of what turns below it; then they fall away under the player, and
	-- from far off they are a belt of islands
	local gone = w >= AT.nova
	for i, q in r.plates do
		if r.torn and not gone then
			local age = math.max(w - AT.tear - 0.25, 0)
			local open = Kit.out(age, q.a * 0.2, 1.4 + q.a * 0.4, 2)
			local rise = Kit.smooth(w, AT.tear + 0.25 + q.a * 0.4, AT.drop + 0.4)
			local fall = Kit.into(w, AT.drop - 0.45, AT.speck - 0.1, 1.8)
			local out = 1 + 0.2 * open + 0.3 * rise + 1.1 * fall
			local up = if q.low then -(2 + 4 * q.b) * open - 8 * q.b * rise else rise * (5 + 40 * q.b)
			local tilt = if q.low then 0.4 else 1
			local at = V(q.home.X * out, q.home.Y + up - fall * (430 + 120 * q.b), q.home.Z * out)
			if w >= AT.speck then
				at = V(q.home.X * 4.4, -70 - 130 * q.b, q.home.Z * 3.4 - 160)
			end
			set:Size(q.p, left)
			set:Put(q.p, CFrame.new(drawn(at)) * CFrame.Angles((q.a - 0.5) * (rise * tilt + fall * 3 + age * 0.12), (q.b - 0.5) * (rise + age * 0.2), (q.c - 0.5) * (rise * tilt + fall * 3)))
		else
			set:Hide(q.p)
		end
	end

	-- the galaxy: under the feet, then behind, then drawn in and born again round the pet
	local stage: CFrame? = r.behind[shot]
	if r.torn and not r.space then -- close under the ground at first, so that every crack is a line of light
		local under = -4.5 - 27 * Kit.smooth(w, AT.tear + 0.35, AT.tear + 2.1)
		set:Size(r.disc, 1.12)
		set:Put(r.disc, CFrame.new(0, under, 0) * CFrame.Angles(0, w * 0.6, 0) * CFrame.Angles(math.pi / 2, 0, 0))
		for i, l in r.glow do -- it lights the broken edges, from deep enough that the plates which sink before the lens do not burn white
			set:Put(l, CFrame.new(({ -36, 34, -4 })[i], under - 16, ({ 22, 14, 34 })[i]))
			l.Light.Brightness = 1.1 * Kit.smooth(w, AT.tear + 0.25, AT.tear + 0.7)
		end
	elseif r.glow[1].Light.Brightness > 0 then
		for _, l in r.glow do
			l.Light.Brightness = 0
		end
	end
	if r.space then
		local cf, k
		local spin = CFrame.Angles(0, w * 0.22, 0)
		if shot == "drop" then
			k = Kit.lerp(1.4, 4.6, Kit.out(w, AT.drop, AT.speck, 2))
			cf = CFrame.new(0, -440, -6)
		elseif not gone then
			k = 5.2 * left
			cf = CFrame.new(drawn(V(200, -210, -900))) * CFrame.Angles(math.rad(50), 0, math.rad(-20))
			spin = CFrame.Angles(0, w * 0.22 + pull * 5, 0)
		else
			-- it shoots back from the point it was born in and keeps its size in the picture: the lens is never inside its white heart
			local born = Kit.out(w, AT.nova + 0.04, SNAP + 0.9, 2.2)
			k = (0.2 + 5.85 * born) * math.max(Kit.smooth(w, AT.nova, AT.nova + 0.12), 0.05)
			cf = CFrame.new(C:Lerp(V(P.X * 0.4, 210, -880), born)) * CFrame.Angles(math.rad(12 + 50 * born), 0, math.rad(-16 * born))
			spin = CFrame.Angles(0, w * 0.22 - (1 - born) * 4, 0)
			if stage then -- its heart behind the pet's head, as the lens of the last two pictures sees it
				k = 4.6
				cf = stage * CFrame.new(0, 262, -980) * CFrame.Angles(math.rad(58), 0, math.rad(-16))
			end
		end
		set:Size(r.galaxy, k)
		set:Put(r.galaxy, cf * spin)
		set:Size(r.disc, k)
		set:Put(r.disc, cf * spin * CFrame.Angles(math.pi / 2, 0, 0))

		-- the planets
		local late = if gone then Kit.out(w, AT.nova + 0.3, SNAP + 1.2, 2) else 1
		set:Size(r.ring, (if gone then 4.6 else 4.8) * left * math.max(late, 0.02))
		set:Put(r.ring, (if stage then stage * CFrame.new(-540, 210, -900) * CFrame.Angles(0.5, 0, 0) else CFrame.new(drawn(if gone then V(-520, 250, -900) else V(-330, 96, -640)))) * CFrame.Angles(0.34, 0, 0.3) * CFrame.Angles(0, w * 0.12, 0))
		set:Size(r.blue, 3.2 * left * math.max(late, 0.02))
		set:Put(r.blue, (if stage then stage * CFrame.new(600, 150, -900) else CFrame.new(drawn(if gone then V(560, 170, -840) else V(470, 230, -980)))) * CFrame.Angles(0.2, w * 0.1, 0))
	end
	if shot == "speck" then -- one passes just before the lens
		local u = Kit.seg(w, AT.speck + 0.1, AT.speck + 1.35)
		set:Put(r.near, CFrame.new((A + V(-44, 16, 116)):Lerp(A + V(74, 4, 132), u)) * CFrame.Angles(0.4, w * 0.8, 0))
	else
		set:Hide(r.near)
	end

	-- worlds as small as marbles round his head, which stands in its new place one frame after a cut
	local fresh = r.was ~= shot
	r.was = shot
	if (shot == "play" or shot == "speck") and not fresh then
		local head = Kit.Head(env) + V(0, FLOAT, 0)
		for i, t in r.toys do
			local at
			if t.r == 0 then
				local go = Kit.into(w, AT.play + 0.95, AT.play + 1.7, 1.5)
				at = Kit.Hand(env) + V(0.55, 0.75 + math.sin(w * 2) * 0.1, 0.85) + V(5.2, 0.9, 0.4) * go - V(0, 2.6, 0) * math.sin(math.pi * go) -- it swings off under the chin and comes up beyond the face
				r.toy = at
			else
				local a = t.ph + w * (0.7 + i * 0.12)
				at = head + V(math.cos(a) * t.r, t.y + math.sin(a * 1.3) * 0.3 - 1.9 * math.max(0, math.sin(a)), math.sin(a) * t.r * 0.8 - 0.4) -- behind the head, but before the chest: never over the face
			end
			set:Put(t.p, CFrame.new(at) * CFrame.Angles(0.3, w * (if t.r == 0 and w > AT.play + 0.95 then 14 else 1.2), 0.2))
		end
	elseif stage then -- the small worlds he played with have found their sun: they go round the pet, low over the ground
		for i, t in r.toys do
			local a = i * 2.2 + w * (1.5 - 0.2 * i)
			local out = (math.max(env.PetSize.X, env.PetSize.Z) * 0.5 + 0.9 + 0.35 * i) * Kit.back(w, AT.hero + 0.1 * i, AT.hero + 0.8 + 0.1 * i, 1.4)
			set:Size(t.p, 0.62 * math.max(1, r.far / 26))
			set:Put(t.p, CFrame.new(P + V(math.cos(a) * out, env.PetSize.Y * (0.08 + 0.08 * i) + 0.5, math.sin(a) * out)) * CFrame.Angles(0.3, w * 1.4, 0.2))
		end
	else
		for _, t in r.toys do
			set:Hide(t.p)
		end
	end

	-- the last piece of the plain comes up under their feet, stones go round it
	if w > AT.nova + 0.8 then
		local rise = Kit.lerp(-90, 0, Kit.back(w, AT.nova + 0.8, SNAP + 0.25, 1.2))
		set:Put(r.island, CFrame.new((A.X + P.X) / 2, rise, 0))
		-- a small galaxy lies on it, dim at first; with the pet's first breath it lights up and spins out past the edge
		local wake = Kit.out(w, SNAP, SNAP + 0.9, 2.5)
		set:Lay(r.pool, P, r.far * (3.3 + 0.4 * wake), w * 0.5 + wake * 1.2)
		r.pool.CFrame += V(0, rise, 0)
		r.poolOn[1].ImageTransparency = 0.4 * (1 - wake)
	end
	for i, q in r.rocks do
		if r.space and shot ~= "drop" then
			local a, d = q.a + w * 0.1, q.d + (if gone then 26 else 0)
			local at = V(math.cos(a) * d, q.y + (if gone then -4 else FLOAT) + math.sin(w * 0.7 + i) * 1.5, math.sin(a) * d - (if gone then 18 else 0))
			set:Size(q.p, left)
			set:Put(q.p, CFrame.new(drawn(at)) * CFrame.Angles(q.spin.X * w, q.spin.Y * w, q.spin.Z * w))
		else
			set:Hide(q.p)
		end
	end

	if w >= AT.nova then
		local d = Kit.smooth(w, SNAP - 0.1, AT.nova + 2.1)
		local pos = (C - V(0, env.PetSize.Y * 0.5, 0)):Lerp(P, d)
		local turn = (1 - Kit.out(w, AT.nova, SNAP + 0.3, 2)) * 2.4
		env.PetAt(CFrame.lookAt(pos, pos + V(Kit.lerp(0.1, -0.35, d), 0, 1)) * CFrame.Angles(0, turn, 0))
	end
	set:Put(r.up, CFrame.new(0, 0.5, 6))
	set:Rate(r.up, if w < AT.drop then 60 else 0)
	set:Put(r.suck, CFrame.new(C))
	set:Rate(r.suck, if shot == "implode" and pull < 0.7 then 130 else 0)
	set:Put(r.twinkle, CFrame.new(0, 14, 0))
	set:Rate(r.twinkle, if r.space and not (shot == "implode") then 22 else 0)
	-- stones break out of the film's black bars and float up, are drawn towards the middle with all the rest, and drift
	local pull = Kit.into(w, AT.implode, AT.nova, 2) * (1 - Kit.out(w, AT.nova, AT.nova + 0.2))
	set:Grow((0.95 + 0.06 * math.sin(w * 1.3)) * Kit.smooth(w, AT.drift + 0.3, AT.drift + 2) + 1.1 * pull + 0.9 * Kit.Surge(w, SNAP, 0.12, 2.2), Kit.Ride(w, RIDE))
	-- not yet when the galaxy is born: it goes out through the pet and the player
	set.Reach = if shot == "nova" and w < AT.nova + 0.7 then math.huge elseif r.space then 480 else 760
	set:Flush(film)
end

function World.Clean(env: any)
	Kit.Clean(env)
	env.Rare = nil
end

return World
