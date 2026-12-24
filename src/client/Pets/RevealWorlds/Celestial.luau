--!strict
-- Celestial: moon and aurora. The day blows out and the stars wheel into circles; still water floods the plain until it is a
-- mirror; a moon that fills half the sky rises behind the player and stands on its head in the water. Aurora unrolls out of
-- it, and the pet comes down a ribbon of light across the moon's face and lands without a splash.
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new

local PLAN = Kit.Plan({
	{ "wheel", 2.7, 0.9 },
	{ "run", 2.0 },
	{ "moonrise", 2.4, 1.0 },
	{ "face", 1.2 },
	{ "aurora", 2.4 },
	{ "breath", 0.8 },
	{ "descend", 2.3, 1.9 },
	{ "touch", 0.9 },
	{ "hero", 2.5, 2.5 },
	{ "two", 4.6, 3.25 },
})
local AT = PLAN.At
local POLE = V(0, math.sin(math.rad(34)), -math.cos(math.rad(34))) -- the point the stars turn round (tools/reveal_worlds_art.py, trails)
local MOON = V(0, 470, -1650)
local SILVER, TEAL, ROSE = Color3.fromRGB(226, 236, 255), Color3.fromRGB(120, 255, 214), Color3.fromRGB(196, 150, 255)
local GREEN, VIOLET = Color3.fromRGB(70, 236, 160), Color3.fromRGB(150, 84, 255) -- the aurora's
-- how fast the moon goes along the film's bars: strips a second, from which second on
local RIDE = { { 0, 0.42 }, { AT.moonrise, 0.1 }, { AT.face, 0.02 } }

-- his moves in this world: he sways under the turning sky like a mast, tries the sea with one toe, heaves the moon up, conducts the northern
-- lights and lets the pet down between his palms (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.moonMast = { RootDrop = V(-0.14), Root = K(0, -72), Waist = K(20), Neck = K(32), LArm = K(0, 0, -84), RArm = K(0, 0, 84), LElbow = K(4), RElbow = K(4) }
BodyPose.POSES.moonToe = { RootDrop = V(-0.06), Waist = K(12), Neck = K(-32), LArm = K(-14, 0, -58), RArm = K(-14, 0, 58), LElbow = K(10), RElbow = K(10), LLeg = K(-4, 0, -2), RLeg = K(44, 0, 3), LKnee = K(-22), RKnee = K(-2) }
BodyPose.POSES.moonLow = { RootDrop = V(0.5), Waist = K(-34), Neck = K(30), LArm = K(50, 0, -2), RArm = K(50, 0, 2), LElbow = K(24), RElbow = K(24), LLeg = K(94, 0, -12), RLeg = K(94, 0, 12), LKnee = K(-116), RKnee = K(-116) }
BodyPose.POSES.moonHigh = { Waist = K(12), Neck = K(26), LArm = K(158, 0, -14), RArm = K(158, 0, 14), LElbow = K(10), RElbow = K(10), LLeg = K(6, 0, -8), RLeg = K(-8, 0, 8), LKnee = K(-10) }
BodyPose.POSES.moonSigh = { Waist = K(10), Neck = K(12, 0, 20), LArm = K(-12, 0, -8), RArm = K(-12, 0, 8), LElbow = K(10), RElbow = K(10) }
BodyPose.POSES.moonWand = { Waist = K(6, 0, -12), Neck = K(16, 0, 12), LArm = K(30, 0, -132), RArm = K(40, 0, 34), LElbow = K(16), RElbow = K(62), LLeg = K(0, 0, -7), RLeg = K(10, 0, 9), RKnee = K(-16) }
BodyPose.POSES.moonHold = { RootDrop = V(-0.08), Waist = K(-8), Neck = K(4), LArm = K(38, 0, -20), RArm = K(38, 0, 20), LElbow = K(28), RElbow = K(28), LLeg = K(12, 0, -5), RLeg = K(-8, 0, 5), LKnee = K(-20), RKnee = K(-8) }
BodyPose.POSES.moonPalms = { Waist = K(16), Neck = K(20), LArm = K(144, 0, -12), RArm = K(144, 0, 12), LElbow = K(6), RElbow = K(6), LLeg = K(8, 0, -6), RLeg = K(-10, 0, 6), LKnee = K(-12), RKnee = K(-4) }
BodyPose.POSES.moonDown = { RootDrop = V(0.34), Waist = K(-30), Neck = K(18), LArm = K(56, 0, -2), RArm = K(56, 0, 2), LElbow = K(4), RElbow = K(4), LLeg = K(-10, 0, -8), RLeg = K(82, 0, 8), LKnee = K(-68), RKnee = K(-86) }
BodyPose.REACTIONS.moonSway = { Loop = 1, { "moonMast", 0.62, Add = { Root = K(0, 0, 21), LLeg = K(0, 0, -19), RLeg = K(0, 0, 22) } }, { "moonMast", 0.62, Add = { Root = K(0, 0, -21), LLeg = K(0, 0, -22), RLeg = K(0, 0, 19) } } }
BodyPose.REACTIONS.moonDip = { Loop = 1, { "moonToe", 0.4 }, { "moonToe", 0.18, Add = { RLeg = K(-9) } }, { "moonToe", 0.1, "out", Hold = 0.25, Add = { RLeg = K(40), RKnee = K(-84), LArm = K(0, 0, -26), RArm = K(0, 0, 26) } } }
BodyPose.REACTIONS.moonHeave = { { "moonLow", 0.3, "out" }, { "moonHigh", 1.5 }, { "moonHigh", 0.3, Add = { LArm = K(8), RArm = K(8), Waist = K(4) } } }
BodyPose.REACTIONS.moonCalm = { Loop = 2, { "moonSigh", 0.5, "out" }, { "moonSigh", 0.7, Add = { Waist = K(-9), Neck = K(-6), LArm = K(6), RArm = K(6) } }, { "moonSigh", 0.7 } }
BodyPose.REACTIONS.moonConduct = { Loop = 1, { "moonWand", 0.5 }, { "moonWand", 0.5, Add = { Waist = K(0, 0, 24), Neck = K(0, 0, -24), LArm = K(10, 0, 98), RArm = K(-10, 0, 98), LElbow = K(46), RElbow = K(-46) } } }
BodyPose.REACTIONS.moonLower = { { "moonPalms", 0.3, "out" }, { "moonDown", 1.35 }, { "moonDown", 0.4, Add = { LArm = K(-8, 0, -12), RArm = K(-8, 0, 12) } } }

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

function World.Prepare(env: any)
	local set = Kit.Set(env, "Celestial")
	Kit.NoFar(env)
	local r: any = { set = set }
	env.Rare = r
	local P = env.Marks.Pet
	r.moon = set:Piece("Moon", { Far = true, Scale = 2.05, Material = Enum.Material.Neon, Color = Color3.fromRGB(128, 136, 156) }) -- neon comes out about three times as bright as its colour: more than this burns the craters away
	r.moon2 = set:Piece("Moon", { Far = true, Scale = 2.05, Material = Enum.Material.Neon, Color = Color3.fromRGB(74, 86, 128) })
	r.water = { Part = set:Part("Water", V(2040, 1, 2040), nil, { Material = Enum.Material.Glass, Color = Color3.fromRGB(28, 44, 112), Transparency = 0.32, Reflectance = 0.06 }), Pivot = Vector3.zero, Hidden = true }
	r.peaks = {}
	for i, at in { V(-760, -30, -760), V(820, -40, -880), V(-1180, -30, -260) } do
		local tint = Color3.fromRGB(70, 92, 158)
		r.peaks[i] = { at = at, turn = i * 1.9, a = set:Piece("Peak", { Far = true, World = "Stage", Scale = 0.9, Color = tint }), b = set:Piece("Peak", { Far = true, World = "Stage", Scale = 0.9, Color = tint:Lerp(Color3.new(0, 0, 0.1), 0.35) }) }
	end
	r.stars = {}
	for i = 1, 6 do
		local p = set:Piece("Star", { Far = i > 1, Scale = if i == 1 then 0.5 else 1.5 })
		set:Trail(p, if i == 1 then 3 else 12, 0.55, ColorSequence.new(SILVER, ROSE))
		r.stars[i] = p
	end
	-- the aurora: three curtains over the whole sky and the road the pet comes down
	r.curtains = {
		set:Ribbon(V(-900, 380, -1250), V(-420, 620, -1050), V(-160, 260, -520), V(380, 420, -240), { Far = true, Picture = "Aurora", Width = 330, WidthEnd = 230, Tiles = 3, Speed = 0.03, Bright = 1.4, Glow = 0.35, Segments = 60 }),
		set:Ribbon(V(980, 460, -1350), V(420, 560, -900), V(520, 330, -420), V(-260, 300, -60), { Far = true, Picture = "Aurora", Width = 300, WidthEnd = 190, Tiles = 2.4, Speed = -0.025, Bright = 1.2, Glow = 0.35, Segments = 60 }),
		set:Ribbon(V(-1300, 600, -500), V(-700, 700, -700), V(-300, 520, -900), V(620, 700, -1000), { Far = true, Picture = "Aurora", Width = 380, WidthEnd = 260, Tiles = 3.4, Speed = 0.02, Bright = 1, Glow = 0.35, Segments = 50 }),
	}
	local tall = env.PetSize.Y
	r.road = set:Ribbon(V(-70, 99, -291), V(-17, 72, -209), V(P.X + 70, tall * 0.4 + 26, P.Z - 120), P + V(0, 0.4, 0), { Texture = Kit.Ray, Width = 80, WidthEnd = math.max(env.PetSize.X, 8) * 1.5, Flat = true, Reach = true,
		Tiles = 3, Speed = 0.7, Bright = 0.9, Glow = 0.25, Segments = 60, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, VIOLET), ColorSequenceKeypoint.new(0.55, GREEN), ColorSequenceKeypoint.new(1, TEAL) }) })
	r.edge = set:Ribbon(r.road.a, r.road.b, r.road.c, r.road.d, { Picture = "Aurora", Width = 54, WidthEnd = 9, Tiles = 4, Speed = 0.3, Bright = 1, Glow = 0.3, Segments = 60, Reach = true })

	-- rings on the water, and no wider than this: one that runs past a lens this low lies as a white bar over the whole picture
	local ripple = FXKit.recipe.ring(2, 13, 1.7, true, 0.4)
	set:Burst("Ripple", { ripple, { n = 1, spec = { tex = T.ringHd or T.ring, life = NumberRange.new(2.2), size = FXKit.seq({ 1, 12, 18 }), alpha = FXKit.fade(0.6, 0.05, 0.6), speed = NumberRange.new(0.05),
		orient = Enum.ParticleOrientation.VelocityPerpendicular, spread = Vector2.zero, color = FXKit.cs(SILVER) } } })
	set:Burst("Silver", { -- the storm cloud turns to silver dust
		{ n = 70, spec = { tex = T.star4 or T.spark, life = NumberRange.new(1.4, 3.4), size = FXKit.seq({ 0, 1.3, 0.7, 0 }), alpha = FXKit.fade(0, 0.1, 0.4), speed = NumberRange.new(6, 30), drag = 1.8, accel = V(0, 9, 0),
			color = FXKit.cs(Color3.new(1, 1, 1), SILVER, ROSE), brightness = 2, spin = NumberRange.new(-60, 60) } },
		{ n = 6, spec = { tex = T.nebula or T.dust, life = NumberRange.new(1, 1.7), size = FXKit.seq({ 5, 13, 17 }), alpha = FXKit.fade(0.82, 0.1, 0.5), speed = NumberRange.new(6, 18), drag = 1.4, accel = V(0, 6, 0),
			color = FXKit.cs(SILVER, ROSE), light = 0.5 } },
	})
	set:Burst("Spray", { { n = 26, spec = { tex = T.twinkle, book = "loop", life = NumberRange.new(0.9, 1.7), size = FXKit.seq({ 0, 1.5, 0 }), alpha = FXKit.fade(0, 0.1, 0.4), speed = NumberRange.new(10, 26), drag = 1.6,
		accel = V(0, -10, 0), spread = Vector2.new(70, 70), color = FXKit.cs(Color3.new(1, 1, 1), TEAL) } } })
	r.dust = set:Stream("Dust", V(90, 34, 90), { tex = T.twinkle, book = "loop", life = NumberRange.new(2, 4), size = FXKit.seq({ 0, 0.7, 0 }), alpha = FXKit.fade(0.1, 0.2, 0.4), speed = NumberRange.new(0.2, 1.2), accel = V(0, 0.5, 0),
		color = FXKit.cs(SILVER, TEAL), shape = Enum.ParticleEmitterShape.Box })
	r.wake = set:Stream("Wake", V(6, 4, 6), { tex = T.star4 or T.spark, life = NumberRange.new(0.7, 1.5), size = FXKit.seq({ 0.4, 1.4, 0 }), alpha = FXKit.fade(0, 0.1, 0.5), speed = NumberRange.new(2, 9), drag = 1.4,
		color = FXKit.cs(Color3.new(1, 1, 1), TEAL, ROSE), brightness = 2, shape = Enum.ParticleEmitterShape.Box })
	r.wind = set:Stream("Wind", V(160, 60, 10), { tex = T.line or T.streak, life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 0, 9, 0 }), alpha = FXKit.fade(0.5, 0.2, 0.5), speed = NumberRange.new(150, 260),
		dir = Enum.NormalId.Back, spread = Vector2.new(3, 3), orient = Enum.ParticleOrientation.VelocityParallel, color = FXKit.cs(SILVER), shape = Enum.ParticleEmitterShape.Box })
	r.me = set:Copy(env.Avatar.Model)
	r.pet, r.petOf = set:Copy(env.Pet), env.Pet
	Kit.Preload(env, { "Trails", "Night" }, { "Aurora", "EdgeCelestial" })
	set:Edge("EdgeCelestial", true)
end

function World.Film(env: any, short: boolean)
	local A, P, C = env.Marks.Avatar, env.Marks.Pet, env.Marks.Cloud
	local set, r = env.Rare.set, env.Rare
	local toPet = (V(P.X, 0, P.Z) - V(A.X, 0, A.Z)).Unit
	local two, twoLook = Kit.Two(env, 3, -4.2, 32, Kit.Room(env))
	-- the lens lies on the sea: first the pet as the still water shows it, head down over the moon, then up to the pet itself
	local hero, heroLook = Kit.Track(env, function(): number
		return r.w
	end, 28, AT.two, function(w: number): (number, number, number, number)
		local up = Kit.smooth(w, AT.hero + 0.3, AT.hero + 1.7)
		return Kit.lerp(24, 14, Kit.out(w, AT.hero, AT.two, 2)), 1 - 5 * up, 0.44 + 0.02 * up, -0.9 * env.PetSize.Y * (1 - up)
	end)
	local face0, faceLook = Kit.Face(env, V(5.4, -1.1, -6), 75, 0.5, V(0, 0.1, 0)) -- from below: the galaxy behind him, not the plain sea
	local face1 = Kit.Face(env, V(4.4, -1.3, -6.4), 75, 0.57)
	r.stage = Kit.Behind(env, P + V(0.16, 0, 1)) -- the moon keeps one place in both last pictures: behind the pet in the first, behind the two of them in the second
	local function petPoint(): Vector3
		return env.Space * (r.petAt or Kit.PetMid(env))
	end
	local x = env.Either(1, -1)
	return PLAN:Film(env, short, {
		Cards = "hero",
		Faces = true,
		Bed = "BedSky",
		Music = { "CueCalm", "descend", 0.55 },
		Shots = {
			wheel = { Cam = { A + V(5, 1.2, 16), A + V(8, 1.4, 20) }, Look = { V(-10, 25, -90), V(-10, 72, -190) }, Mm = { 24, 18 }, Hand = 0.15, Roll = { -4, 5 } },
			run = { Cam = { V(9 * x, 4.4, 214), V(3 * x, 3, 58) }, Look = { V(0, 112, -200), V(-3 * x, 62, -200) }, Mm = 20, Ease = "In", Hand = 0.25 },
			moonrise = { Cam = { A + V(16, 6, 236), A + V(4, 5, 224) }, Look = { V(-2, 62, -300), V(0, 74, -300) }, Mm = 48, Ease = "Linear" },
			face = { Cam = { face0, face1 }, Look = faceLook, Mm = 75, Soft = 0.6, Hand = 0.1 },
			aurora = { Cam = { A + V(2.5, 1.2, 9), V(4, 3, 34), V(18, 20, 190) }, Look = { V(-14, 44, -120), V(-4, 176, -560), V(0, 176, -700) }, Mm = { 17, 20 }, Roll = { -10, 0 }, Ease = "InOut" },
			breath = { Cam = { C + V(13, -0.8, 23), C + V(11, -0.6, 20.5) }, Look = C + V(0, 0.6, 0), Mm = 45, Hand = 0.06 }, -- a stud over the water
			-- the lens goes with the pet; Calm keeps one still view that holds the whole way down
			descend = { Cam = { V(P.X + 22, 5, 44), V(P.X + 13, 3, 31) }, Look = if env.Calm then V(P.X + 4, 7.4, 0) else { petPoint, P + V(0, env.PetSize.Y * 0.6, 0) }, Mm = if env.Calm then 38 else { 50, 36 }, Hand = 0.1 },
			touch = { Cam = { P + V(12, 1.5, 24), P + V(9, 1.4, 22) }, Look = P + V(0, 1.4, 0), Mm = 40, Soft = 0.3 },
			hero = { Cam = hero, Look = heroLook, Mm = 28, Hand = 0.06 },
			two = { Cam = { two + V(-3, 0.2, 0), two }, Look = twoLook, Mm = 32, Ease = "Out", Hand = 0.05 },
		},
		Slow = { { "descend", 0.55, Speed = 0.3, For = 1.4, In = 0.2, Out = 0.12 } },
		Cues = {
			{ "wheel", 0, Sky = "Trails" }, -- the storm still hides it
			{ "wheel", 0, Sfx = "TimeStop", Opts = { Volume = 0.8 }, Act = { "moonSway", 0.4 }, Gaze = false, Do = function()
				env.Face("awe")
				env.AvatarAt(CFrame.lookAt(A, A + V(1, 0, -0.3))) -- (his move turns him to the lens)
			end },
			{ "wheel", 0.35, Sfx = "HitSub", Shake = { 0.8, 0.8 }, Flash = { SILVER, 0.4 }, Do = function()
				env.Plain.Rain(0)
			end },
			{ "wheel", 0.35, Light = { { Brightness = 1.1, Ambient = Color3.fromRGB(74, 86, 150), OutdoorAmbient = Color3.fromRGB(96, 112, 190), AtmosphereDensity = 0.06 }, 0.9 } },
			{ "wheel", 0.5, Sfx = "WhooshLow" },
			{ "wheel", 1.5, Sfx = "SparkleRise" },
			{ "run", 0, Sfx = "WhooshFast", Act = { "moonDip", 0.3 }, Do = function()
				Kit.OpenView(env, 100)
			end },
			{ "run", 0.5, Sfx = "WhooshLow" },
			{ "moonrise", 0, Ahead = 0.2, Sky = "Night" },
			{ "moonrise", 0, Act = { "moonHeave", 0.3 }, Sfx = "ChoirSwell", Do = function()
				env.Plain.Show(false)
				Kit.TurnSky(CFrame.new())
				r.flood = true
			end },
			{ "moonrise", 0.1, Light = { { Brightness = 1.4, Ambient = Color3.fromRGB(104, 118, 184), OutdoorAmbient = Color3.fromRGB(138, 156, 232), AtmosphereDensity = 0.05 }, 0.5 } },
			{ "face", 0, Act = { "moonCalm", 0.4 }, Gaze = V(-10, 60, -200), Do = function()
				env.Face("awe")
				env.AvatarAt(CFrame.lookAt(A, A + V(0.35, 0, -1)))
			end },
			{ "aurora", 0, Act = { "moonConduct", 0.4 }, Gaze = false, Do = function()
				env.Face("awe")
				env.AvatarAt(CFrame.lookAt(A, A + V(0.4, 0, 1))) -- to the lens, like a conductor seen from the orchestra
			end },
			{ "aurora", 0.1, Sfx = "HarpGliss" },
			{ "aurora", 0.2, Sfx = "WhooshBig", Opts = { Volume = 0.6 } },
			{ "breath", 0.02, Sfx = "Hush", Opts = { For = 0.78, To = 0.03 } }, -- the held breath, with one drop on the water in it
			{ "breath", 0.3, Sfx = "CrystalRing", Opts = { Volume = 0.25, Speed = 1.2, Over = true } },
			{ "breath", 0.05, Act = { "moonHold", 0.3 }, Do = function()
				env.Cloud.Show(SILVER, 1.4)
				env.AvatarAt(CFrame.lookAt(A, A + V(1, 0, -0.35)))
			end },
			{ "breath", 0.45, Loose = true, Sfx = "SparkleRise", Do = function()
				set:Fire("Silver", C)
				env.Cloud.Pop(1)
			end },
			{ "descend", 0, Do = function()
				env.Cloud.Hide()
				env.PetShow(true)
				env.PetAir(true)
				env.PetPose("lean", 3)
				env.Face("awe")
			end, Act = { "moonLower", 0.3 }, Gaze = function()
				return r.petAt
			end, Sfx = "HarpGliss" },
			{ "descend", 0.55, Sfx = "ChoirHit", Opts = { Volume = 0.8 } },
			{ "descend", 1.72, Sfx = "HitMagic", Gap = true, Loose = true, Shake = { 0.5, 0.5 }, Do = function()
				set:Fire("Ripple", CFrame.new(P + V(0, 0.7, 0)))
				set:Fire("Spray", CFrame.new(P + V(0, 1, 0)))
			end },
			{ "descend", 1.76, Do = function()
				env.PetAir(false)
			end },
			{ "touch", 0.05, Loose = true, Sfx = "CrystalRing", Do = function()
				set:Fire("Ripple", CFrame.new(P + V(0, 0.7, 0)))
			end },
			{ "touch", 0.45, Loose = true, Do = function()
				set:Fire("Ripple", CFrame.new(P + V(1.5, 0.7, 1.5)))
			end },
			{ "hero", 0, Do = function()
				env.AvatarAt(CFrame.lookAt(A, A + (toPet + V(0, 0, 0.5)).Unit))
			end },
			{ "hero", 0.7, Sfx = "PetJoy" },
		},
	})
end

function World.Step(env: any, film: any, dt: number)
	local r = env.Rare
	local set = r.set
	local w, shot = PLAN:Now(film, env.Short, dt)
	r.w = w
	set:Clock(film.Speed)
	local P = env.Marks.Pet

	if not r.flood then -- the storm is torn off with the stars
		env.Set.Open(Kit.smooth(w, AT.wheel + 0.35, AT.wheel + 1.9), SILVER)
	end

	-- the stars wheel faster and faster, then stand still
	if shot == "wheel" or shot == "run" then
		local a = 0.25 * w * w * 0.55 + w * 0.1
		Kit.TurnSky(CFrame.fromAxisAngle(POLE, -a))
	end

	-- water over the plain, then nothing but water and what stands in it upside down
	local level = if r.flood then 0 else -7 + 7.4 * Kit.smooth(w, AT.wheel + 1.6, AT.run + 1.3)
	if w > AT.wheel + 1.6 or r.flood then
		set:Put(r.water, CFrame.new(0, level - 0.5, -240))
		-- the sea clears for the picture that begins on what it shows, and stays clearer under the last one
		r.water.Part.Transparency = if shot == "hero" then Kit.lerp(0.74, 0.52, Kit.smooth(w, AT.hero + 0.5, AT.hero + 1.9)) elseif shot == "two" then 0.52 else 0.32
	end
	local up = Kit.out(w, AT.run - 0.3, AT.moonrise + 2.6, 1.7)
	if w > AT.run - 0.3 then
		local at = MOON - V(0, (1 - up) * 1250, 0)
		local stage = shot == "hero" or shot == "two"
		if stage then -- the whole disc, nearer and as much smaller: at two and a half thousand studs the engine left it out of the last picture
			at = r.stage * V(0, 500, -2000)
		elseif shot == "touch" then
			at = V(P.X * 0.4, 560, -1650)
		end
		local turn = CFrame.Angles(0.1, 0.3, 0.2 + w * 0.012)
		set:Size(r.moon, if stage then 0.78 else 1)
		set:Put(r.moon, CFrame.new(at) * turn)
		if r.flood then
			set:Size(r.moon2, if stage then 0.78 else 1)
			set:Put(r.moon2, CFrame.new(at.X, -at.Y, at.Z) * CFrame.Angles(0, 0, math.pi) * CFrame.Angles(0.1, -0.3, -0.2 - w * 0.012))
		end
	end
	if r.flood then
		for _, k in r.peaks do
			set:Put(k.a, CFrame.new(k.at) * CFrame.Angles(0, k.turn, 0))
			set:Put(k.b, CFrame.new(k.at.X, -k.at.Y, k.at.Z) * CFrame.Angles(0, 0, math.pi) * CFrame.Angles(0, -k.turn, 0))
		end
		if env.Avatar.Root and (w >= AT.hero or not env.Phone) then -- a phone draws the two in the water only where the lens looks at it
			set:Mirror(r.me, env.Space:Inverse() * env.Avatar.Root.CFrame)
			if w >= AT.descend then
				if r.petOf ~= env.Pet then -- the size beat puts a bigger pet in its place, so the water does too
					set:HideCopy(r.pet)
					r.pet, r.petOf = set:Copy(env.Pet), env.Pet
				end
				set:Mirror(r.pet, CFrame.new(P))
			end
		end
	end

	-- shooting stars: one close past the lens in the skimming shot, the others across the moon
	for i, p in r.stars do
		local t0 = if i == 1 then AT.run + 0.9 else AT.moonrise + 0.4 + i * 0.55 + (if i > 4 then 4 else 0)
		local s = (w - t0) / (if i == 1 then 0.8 else 1.2)
		if s > 0 and s < 1 and p.Part then
			local a = if i == 1 then V(26, 62, -60) else V(-900 + i * 260, 900 - i * 40, -1300 + i * 90)
			local b = if i == 1 then V(-3, 7, 110) else a + V(560 + i * 60, -420 - i * 26, 60)
			set:Put(p, CFrame.new(a:Lerp(b, s)) * CFrame.Angles(0, 0, w * 5))
			if p.Trail then
				p.Trail.Enabled = true
				if i == 1 then -- the nearer it comes the thinner it draws: beside the lens a wide tail is a flat sheet
					local half = 1.5 - 1.25 * s
					p.Trail.Attachment0.Position, p.Trail.Attachment1.Position = V(0, half, 0), V(0, -half, 0)
				end
			end
		else
			if p.Trail then
				p.Trail.Enabled = false
			end
			set:Hide(p)
		end
	end

	for i, c in r.curtains do
		set:Unroll(c, Kit.smooth(w, AT.aurora - 0.5 + i * 0.35, AT.aurora + 1.3 + i * 0.35))
	end
	set:Unroll(r.road, Kit.smooth(w, AT.breath, AT.descend + 0.5) * (1 - Kit.smooth(w, AT.hero, AT.hero + 1.4)))
	set:Unroll(r.edge, Kit.smooth(w, AT.breath, AT.descend + 0.5) * (1 - Kit.smooth(w, AT.hero, AT.hero + 1.2)))

	-- the pet slides down the ribbon, leaning into the bend
	if w >= AT.descend then
		local u = Kit.out(w, AT.descend - 0.6, AT.descend + 2.2) -- on the water at 1.72; it brakes all the way down, so it is near when time runs slow
		local at, ahead = Kit.OnRibbon(r.road, u), Kit.OnRibbon(r.road, math.min(u + 0.02, 1))
		local dir = ahead - at
		local cf
		if u >= 0.995 or dir.Magnitude < 0.05 then
			cf = CFrame.lookAt(P, P + V(-0.35, 0, 1))
		else
			local flat = V(dir.X, dir.Y * 0.5, dir.Z).Unit
			cf = CFrame.lookAt(at + V(0, 0.4, 0), at + V(0, 0.4, 0) + flat:Lerp(V(-0.35, 0, 1).Unit, Kit.smooth(u, 0.86, 1)))
		end
		env.PetAt(cf)
		r.petAt = cf.Position + V(0, env.PetSize.Y * 0.5, 0)
		set:Put(r.wake, CFrame.new(at + V(0, 1.5, 0)))
		set:Rate(r.wake, if u < 0.99 then 50 else 0)
	end
	set:Put(r.dust, CFrame.new(0, 14, -10))
	set:Rate(r.dust, if r.flood then 24 else 0)
	set:Put(r.wind, CFrame.new(0, 24, -60))
	set:Rate(r.wind, if shot == "run" then 30 else 0)
	-- on the film's black bars the moon runs through its months while the stars wheel, and light stands up from them
	set:Grow(0.9 * Kit.out(w, AT.wheel + 0.3, AT.wheel + 1.1) + 0.05 * math.sin(w * 1.7) + 0.8 * Kit.Surge(w, AT.aurora + 0.9, 0.7, 1.1), Kit.Ride(w, RIDE))
	set.Reach = if r.flood then 480 else 760 -- until then the stones of the plain stand in front of the moon
	set:Flush(film)
end

function World.Clean(env: any)
	Kit.TurnSky(CFrame.new())
	Kit.Clean(env)
	env.Rare = nil
end

return World
