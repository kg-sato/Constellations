--!strict
-- Legendary: the gold of Olympus. A blade of light cuts the storm at the horizon, the clouds part all the way round and the sea
-- of cloud turns to gold. Out of it a stair rises step by step, each a note higher, pillars slam up in pairs beside it, and the
-- camera races up between them to a temple with the light behind it. A small black shape stands in its door, and comes down the
-- steps in leaps, each step lighting up under it.
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local Hero = require(script.Parent:WaitForChild("HeroShots")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new
local RGB = Color3.fromRGB

local PLAN = Kit.Plan({
	{ "crack", 1.9, 1.1 },
	{ "part", 2.7 },
	{ "stair", 2.7 },
	{ "temple", 2.0 },
	{ "face", 1.0 },
	{ "descend", 2.5, 2.1 },
	{ "land", 0.9, 0.7 },
	{ "hero", 1.8, 1.5 },
	{ "two", 3, 2.8 },
})
local AT = PLAN.At
local LAND = AT.descend + 2.35
local WHITE, GOLD, CREAM, DEEP = Color3.new(1, 1, 1), RGB(255, 206, 92), RGB(255, 244, 214), RGB(255, 170, 64)
local MARBLE = RGB(244, 230, 214)
local STEPS, PAIRS = 16, 5
local DOOR = V(0, 116, -396) -- where the light stands, behind the temple's door
local BLADE = { Brightness = 1.2, Ambient = RGB(86, 74, 62), OutdoorAmbient = RGB(134, 114, 88), AtmosphereColor = RGB(196, 160, 104), AtmosphereDensity = 0.3 }
-- warm sun, cool shade: gold on gold alone runs together
local OLYMPUS = { ClockTime = 10.8, Brightness = 1.9, Ambient = RGB(96, 86, 106), OutdoorAmbient = RGB(124, 110, 134), AtmosphereDensity = 0.12, AtmosphereColor = RGB(255, 206, 138), AtmosphereDecay = RGB(220, 136, 82), Haze = 0.6, Glare = 0.1 }

-- his moves in this world: he shakes his wet foot and is caught on one leg by the light behind him, tugs his clothes straight and stands as a
-- child does before a king, and shows the pet the way with a footman's bow (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.courtWet = { Waist = K(-16), Neck = K(-14), LArm = K(16, 0, -16), RArm = K(16, 0, 16), LElbow = K(20), RElbow = K(20), LLeg = K(6, 0, -5), RLeg = K(6, 0, 5), LKnee = K(-14), RKnee = K(-14) }
BodyPose.POSES.courtCaught = { Waist = K(4, -26, 14), Neck = K(8, -62), LArm = K(20, 0, -72), RArm = K(-14, 0, 50), LElbow = K(30), RElbow = K(16), LLeg = K(2, 0, 3), RLeg = K(34, 0, 50), LKnee = K(-4), RKnee = K(-28) }
BodyPose.POSES.courtStraight = { Waist = K(10), Neck = K(8), LArm = K(-6, 0, 3), RArm = K(-6, 0, -3), LElbow = K(2), RElbow = K(2), LLeg = K(0, 0, 2), RLeg = K(0, 0, -2) }
BodyPose.POSES.courtTug = { Waist = K(-6), Neck = K(-26), LArm = K(22, 0, 22), RArm = K(22, 0, -22), LElbow = K(76), RElbow = K(76), LLeg = K(4, 0, 2), RLeg = K(4, 0, -2), LKnee = K(-8), RKnee = K(-8) }
BodyPose.POSES.courtBow = { RootDrop = V(0.06), Waist = K(-66, 10), Neck = K(30, 16), LArm = K(26, 0, -104), RArm = K(30, 4, -44), LElbow = K(6), RElbow = K(76), LLeg = K(30, 0, -4), RLeg = K(-22, 0, 8), LKnee = K(-14), RKnee = K(-26) }
BodyPose.REACTIONS.courtDrip = { Loop = 1, { "courtWet", 0.16, Add = { RLeg = K(24, 0, 44), RKnee = K(-34), Waist = K(4, 0, 16) } }, { "courtWet", 0.07, Add = { RLeg = K(34, 0, 58), RKnee = K(6), Waist = K(4, 0, 16) } }, { "courtWet", 0.09, Add = { RLeg = K(24, 0, 44), RKnee = K(-34), Waist = K(4, 0, 16) } }, { "courtWet", 0.07, Add = { RLeg = K(34, 0, 58), RKnee = K(6), Waist = K(4, 0, 16) } }, { "courtWet", 0.14 } }
BodyPose.REACTIONS.courtCaught = { { "courtCaught", 0.12, "out", Hold = 0.48 }, { "courtCaught", 0.3, Hold = 0.1, Add = { RLeg = K(-28, 0, -45), RKnee = K(18), LArm = K(-12, 0, 40), RArm = K(14, 0, -26), Waist = K(-8, 0, -8), Neck = K(-10) } } } -- one foot still in the air, then it comes down without a sound
BodyPose.REACTIONS.courtTidy = { Loop = 6, { "courtTug", 0.24, "out" }, { "courtTug", 0.12, "out", Hold = 0.06, Add = { LElbow = K(-52), RElbow = K(-52), Waist = K(8) } }, { "courtTug", 0.2 }, { "courtTug", 0.12, "out", Add = { LElbow = K(-52), RElbow = K(-52), Waist = K(8) } }, { "courtStraight", 0.14, "over", Hold = 0.5 }, { "courtStraight", 0.8, Add = { Waist = K(3), Neck = K(4) } }, { "courtStraight", 0.8 } }
BodyPose.REACTIONS.courtGulp = { Loop = 3, { "courtStraight", 0.2 }, { "courtStraight", 0.14, "in", Add = { Neck = K(-16), Waist = K(-3) } }, { "courtStraight", 0.26, "over", Hold = 0.4, Add = { Neck = K(10), Waist = K(4) } } }
BodyPose.REACTIONS.courtUsher = { { "courtTug", 0.18, "out", Add = { LArm = K(40, 0, -110), LElbow = K(-60), Waist = K(14), Neck = K(30) } }, { "courtBow", 0.42, "over" }, { "courtBow", 0.6, Add = { Waist = K(3), LArm = K(0, 0, 10) } } }
BodyPose.REACTIONS.courtHop = { { "courtStraight", 0.34, "out", Hop = 0.9, Add = { LArm = K(30, 0, -60), RArm = K(30, 0, 60), LLeg = K(30, 0, -14), RLeg = K(10, 0, 14), LKnee = K(-50), RKnee = K(-40), Neck = K(-20) } }, { "courtStraight", 0.12, "over", Hold = 0.1 }, { "courtStraight", 0.3, Add = { Neck = K(4, 0, 6) } } }

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

local function stepAt(i: number): Vector3 -- the middle of a tread
	return V(0, 2.4 + 5.4 * i, -42 - 19.4 * i)
end
-- the pet's leaps down: second in its shot, step (0 = the plain)
local LEAPS = { { 0.25, 9 }, { 0.82, 6 }, { 1.3, 3 }, { 1.66, 1 }, { 2.35, 0 } }

function World.Prepare(env: any)
	local set = Kit.Set(env, "Legendary")
	local r: any = { set = set, steps = {}, pillars = {}, puffs = {} }
	env.Rare = r
	for i = 1, STEPS do
		-- every other step is a shade deeper and the foot of the stair darker than its top: seen from below only the gold lips
		-- show, and in one tone they ran together into a flat field
		local tone = MARBLE:Lerp(Color3.new(), (if i % 2 == 0 then 0 else 0.2) + 0.14 * (1 - i / STEPS))
		r.steps[i] = { p = set:Piece("Step", { Color = tone }), at = AT.stair + 0.15 + 0.128 * i, lit = false, tone = tone }
	end
	for i = 1, if env.Phone then PAIRS - 1 else PAIRS do
		for _, side in { -1, 1 } do
			table.insert(r.pillars, { p = set:Piece("Pillar", { Scale = 0.82, Color = MARBLE }), i = i, base = stepAt(i * 3.4 - 1.6) + V(side * 68, -12, 0), at = AT.stair + 0.62 + 0.4 * (i - 1) })
		end
	end
	r.marble = Hero.Floor(set, { "Marble" }, RGB(212, 197, 180), RGB(212, 197, 180), 0, 0.09) -- a sun laid in marble; the glint goes round its rays
	r.rays = Hero.Floor(set, { "Sun1", "Sun2", "Sun3", "Sun4" }, RGB(204, 146, 54), RGB(250, 212, 118), 0.32, 0.135)
	r.crust = set:Piece("Crust", { World = "Floors", Color = RGB(255, 226, 184) }) -- the dry ground in slabs: the lens rides low over it, and the bare sand was a smear
	r.low = Hero.Clouds(set, { { -26, 2.4, -36, 0.34 }, { 44, 3, -58, 0.5 }, { -50, 3.4, -78, 0.6 }, { 70, 4, -96, 0.7 }, { 24, 2, 40, 0.3 } }, CREAM) -- wisps that drift over it
	r.temple = set:Piece("Temple", { Scale = 1.06, Color = MARBLE })
	-- the cloud the stair comes out of
	for i = 1, if env.Phone then 12 else 24 do
		local side = if i % 2 == 0 then 1 else -1
		local z = -56 - 15 * i * (if env.Phone then 2 else 1)
		r.puffs[i] = { p = set:Piece(if i % 3 == 0 then "PuffA" else "PuffB", { World = "Shared", Scale = 1.5 + 1.5 * Kit.rnd(i), Color = CREAM }), at = V(side * (46 + 34 * Kit.rnd(i, 1)), 5.4 * (-z - 42) / 19.4 - 26 + 8 * Kit.rnd(i, 2), z), a = i * 1.3 }
	end
	r.lamp = set:Lamp(18, GOLD, 0)
	r.sun = Hero.Glow(set, T.flare, CREAM, 2.4)
	r.halo = Hero.Glow(set, T.glow, GOLD, 1.4)
	r.motes = set:Stream("Motes", V(64, 26, 70), { tex = T.ember, life = NumberRange.new(2.4, 4.2), size = FXKit.seq({ 0, 0.42, 0 }), alpha = FXKit.fade(0, 0.15, 0.6), speed = NumberRange.new(0.8, 2.6), accel = V(0, 0.9, 0), color = FXKit.cs(WHITE, GOLD), brightness = 2.2, shape = Enum.ParticleEmitterShape.Box })
	set:Burst("Melt", { -- the little cloud goes up in gold
		{ n = 46, spec = { tex = T.ember, life = NumberRange.new(1, 2.2), size = FXKit.seq({ 0.9, 0.6, 0 }), alpha = FXKit.fade(0, 0.05, 0.5), speed = NumberRange.new(6, 22), drag = 1.6, accel = V(0, 12, 0), color = FXKit.cs(WHITE, GOLD, DEEP), brightness = 2.4 } },
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.6), size = FXKit.seq({ 8, 26, 18 }), alpha = FXKit.fade(0, 0.1, 0.7), color = FXKit.hot(GOLD) } },
	})
	set:Burst("Slam", { -- stone dust in the shade of the pillars: a white one with a light of its own burnt a hole in the picture
		{ n = 10, spec = { tex = T.smoke, book = "once", life = NumberRange.new(0.8, 1.5), size = FXKit.seq({ 10, 34, 42 }), alpha = FXKit.fade(0.35, 0.05, 0.5), speed = NumberRange.new(20, 56), drag = 2.2, spread = Vector2.new(82, 82), color = FXKit.cs(RGB(212, 180, 146), RGB(188, 150, 112)), light = 0, influence = 1 } },
	})
	set:Burst("Tread", {
		{ n = 14, spec = { tex = T.ember, life = NumberRange.new(0.5, 1), size = FXKit.seq({ 2, 1.3, 0 }), alpha = FXKit.fade(0, 0.05, 0.4), speed = NumberRange.new(12, 34), drag = 2, accel = V(0, -18, 0), spread = Vector2.new(60, 60), color = FXKit.cs(WHITE, GOLD), brightness = 2.6 } },
		{ n = 1, flash = true, spec = { tex = T.glow, life = NumberRange.new(0.5), size = FXKit.seq({ 14, 34 }), alpha = FXKit.fade(0.15, 0.05, 0.3), color = ColorSequence.new(GOLD) } },
	})
	set:Burst("Land", FXKit.layers(FXKit.recipe.impact(8, 1), FXKit.recipe.embers(44, 46), FXKit.recipe.ring(2, 34, 0.6, true)))
	r.trail = set:Stream("Comet", V(1.4, 1.4, 1.4), { tex = T.ember, life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 1.3, 0.8, 0 }), alpha = FXKit.fade(0, 0.05, 0.4), speed = NumberRange.new(0.5, 3), color = FXKit.cs(WHITE, GOLD, DEEP), brightness = 2.4 })
	env.Set.Preload({ "Olympus" })
end

function World.Film(env: any, short: boolean)
	local A, P = env.Marks.Avatar, env.Marks.Pet
	local set, r, S = env.Rare.set, env.Rare, env.Set
	local h0, hl = Kit.Hero(env, 17, -1, 26, 0.42)
	local h1 = Kit.Hero(env, 5, 0.5, 26, 0.5)
	local t0, tl = Kit.Two(env, 14, 0, 26, 1.24)
	local t1 = Kit.Two(env, 5, 1.5, 26, 1.16)
	local f0, fl = Kit.Face(env, V(3.4, -0.5, -9), 70, 0.78, V(0, -0.1, 0))
	local f1 = Kit.Face(env, V(2.2, -0.3, -7.8), 80, 1.05)
	local x = env.Either(1, -1) -- the lens climbs on one side of the stair or on the other
	local cues: { any } = {
		{ "crack", 0, Act = { "courtDrip", 0.2 }, Gaze = false, Do = function()
			env.AvatarAt(CFrame.lookAt(A, A + V(-0.3, 0, 1))) -- to the lens: the light breaks behind his back
			env.Face("wince")
			Kit.OpenView(env, 126) -- nothing stands between the player and the horizon
			env.Plain.Rain(0.3)
		end },
		{ "crack", 0.1, Sfx = "RiserReverse", Land = { "crack", 0.75 } },
		{ "crack", 0.5, Sky = "Olympus" }, -- the engine shows a new sky, and its light, a quarter of a second late: under the flash, the storm still shut
		{ "crack", 0.75, Sfx = "ChoirHit", Light = { BLADE, 0.6 }, Act = { "courtCaught", 0.1 }, Gaze = false, Shake = { 0.8, 0.6 }, Do = function()
			env.Plain.Rain(0)
			env.Face("awe")
		end },
		{ "crack", 0.75, Sfx = "HitMagic", Loose = true, Flash = { GOLD, 0.45 }, Do = function()
			S.Strike(GOLD, 2, 1)
			S.Strike(CREAM, 350, 1)
		end },
		{ "crack", 1.15, Do = function()
			env.Cloud.Hide()
		end, Sfx = "SparkleRise" },
		{ "crack", 1.15, Loose = true, Do = function()
			set:Fire("Melt", env.Cloud.Core(), nil, 1)
			env.Cloud.Pop(1)
		end },
		{ "part", 0, Light = { OLYMPUS, 1.8 }, Sfx = "WhooshBig", Do = function()
			env.Wings("open")
			env.Face("awe")
			env.AvatarAt(CFrame.lookAt(A, V(0, 0, -14)))
		end },
		{ "part", 0, Sfx = "BedSky" },
		{ "part", 0.05, Sfx = "CueLegendary" },
		{ "part", 0.5, Act = { "courtTidy", 0.25 }, Sfx = "ChoirSwell" },
		{ "part", 1.2, Sfx = "HarpGliss", Loose = true, Do = function()
			S.Wave(GOLD, 0.7, 190)
		end },
		{ "stair", 0, Sfx = "StoneRise", Shake = { 0.5, 2.4 } },
		{ "temple", 0, Sfx = "WhooshBig", Opts = { Land = 1.1 } },
		{ "temple", 0.1, Sfx = "RiserShort", Land = { "temple", 1.9 } },
		{ "temple", 1.9, Sfx = "ChoirHit", Loose = true, Flash = { CREAM, 0.55 } },
		{ "face", 0, Act = { "courtGulp", 0.2 }, Do = function()
			env.Wings("fold")
			env.Face("awe")
		end, Gaze = DOOR },
		{ "face", 0.05, Sfx = "Hush", Opts = { For = 0.8, To = 0.2 } },
		{ "face", 0.35, Sfx = "Heartbeat", Opts = { Volume = 0.6, Pitch = 0.75 } },
		{ "descend", 0, Do = function()
			env.PetShow(true)
			env.PetAir(false)
			env.PetBlack(true, GOLD)
			env.PetPose("perk", 0.4)
			env.AvatarAt(CFrame.lookAt(A, V(0, 0, 3))) -- beside the way it comes down
		end, Gaze = function()
			return (r.petAt or P) + V(0, 1, 0)
		end, Sfx = "BellToll" },
		{ "descend", 0.25, Do = function()
			env.PetAir(true)
		end, Sfx = "PetYelp", Opts = { Volume = 0.6 } },
		{ "descend", 1.62, Do = function()
			env.PetBlack(false)
		end, Sfx = "WhooshFast" },
		{ "descend", 1.7, Sfx = "FeatherFlutter" },
		{ "descend", 2.1, Act = { "courtUsher", 0.12 } },
		{ "descend", 2.35, Do = function()
			env.PetAir(false)
		end, Sfx = "HitBoom", Opts = { Volume = 0.8 }, Shake = { 1.9, 0.6 } },
		{ "descend", 2.35, Loose = true, Sfx = "ChoirHit", Flash = { GOLD, 0.35 }, Do = function()
			local at = env.At(P + V(0, 0.3, 0))
			set:Fire("Land", CFrame.new(P + V(0, 0.4, 0)), GOLD, 1.1)
			env.Stage.Shockwave(at, GOLD, 30, 0.7)
			S.Wave(GOLD, 1, 230)
			S.Pebbles(1.8)
			env.Punch(0.1)
		end },
		{ "land", 0.36, Act = { "courtHop", 0.1 } },
		{ "land", 0.45, Do = function()
			env.PetPose("perk", 2)
		end },
		{ "hero", 0.4, Sfx = "PetJoy" },
	}
	for i = 2, STEPS, 2 do -- the stair is a scale
		table.insert(cues, { "stair", 0.15 + 0.128 * i + 0.2, Sfx = "CrystalRing", Opts = { Volume = 0.55, Pitch = ({ 1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2, 9 / 4, 5 / 2 })[i // 2] } })
	end
	for i = 1, if env.Phone then PAIRS - 1 else PAIRS do
		table.insert(cues, { "stair", 0.62 + 0.4 * (i - 1) + 0.26, Sfx = "HitCrater", Opts = { Volume = 0.45 + 0.06 * i, Pitch = 1.1 - 0.04 * i }, Shake = { 0.8 + 0.2 * i, 0.35 }, Loose = true, Do = function()
			for _, side in { -1, 1 } do
				set:Fire("Slam", stepAt(i * 3.4 - 1.6) + V(side * 68, 4, 14), nil, 1)
			end
		end })
	end
	for n, l in LEAPS do
		if l[2] > 0 and n > 1 then
			table.insert(cues, { "descend", l[1], Sfx = "CrystalRing", Opts = { Pitch = 1 + 0.25 * n }, Loose = true, Do = function()
				set:Fire("Tread", stepAt(l[2]) + V(0, 0.5, 4), nil, 1)
			end })
		end
	end
	return PLAN:Film(env, short, {
		Cards = "hero",
		Shots = {
			crack = { Grade = { Contrast = 0.14, Saturation = 0.12, Brightness = -0.03, In = 1.6 }, Mm = { 32, 26 }, Hand = 0.25, Cam = { V(-13.5, 1.5, 12.5), V(-15, 1.9, 16.5) }, Look = { V(-1.4, 4, -8), V(-1, 19, -80) } },
			part = { Mm = { 22, 20 }, Ease = "InOut", Cam = { V(-26 * x, 6, 40), V(-20 * x, 40, 96), V(-9 * x, 76, 158) }, Look = { V(-6 * x, 10, -60), V(0, 44, -300) } },
			stair = { Mm = { 24, 26 }, Hand = 0.3, Ease = "InOut", Cam = { V(34 * x, 4, -26), V(24 * x, 7, -38), V(9 * x, 15, -52) }, Look = { V(-6 * x, 14, -96), V(0, 74, -300) } },
			temple = { Mm = { 20, 26 }, Hand = 0.25, Ease = "InOut", Roll = { -2, 5 }, Cam = { V(7, 16, -56), V(-9, 52, -160), V(5, 98, -272), V(0, 126, -322) }, Look = { V(0, 80, -300), V(0, 138, -410) } },
			face = { Mm = { 70, 80 }, Hand = 0.12, Soft = 0.4, Cam = { f0, f1 }, Look = fl },
			descend = { Mm = { 150, 62, 36 }, Ease = "In", Hand = 0.25, Soft = 0.08, Cam = { V(3.4, 1.6, 19), V(4.6, 1.3, 16) }, Look = function()
				local at = r.petAt or P
				return env.At(V(at.X - 2.2 * Kit.smooth(at.Z, -9, -2), (r.lookY or at.Y) + env.PetSize.Y * 0.5, at.Z))
			end },
			land = { Mm = 26, Hand = 0.7, Ease = "Out", Cam = { V(5.4, 0.9, 11), V(6.8, 1.6, 15.5) }, Look = { V(-0.6, 3.6, -2), V(-1, 4, -2) } },
			hero = { Mm = 26, Hand = 0.1, Ease = "Out", Cam = { h0, h1 }, Look = hl + V(0, 0.35, 0) },
			two = { Mm = 26, Hand = 0.08, Ease = "Out", Cam = { t0, t1 }, Look = tl + V(0, 0.3, 0) },
		},
		Slow = { { "descend", 1.78, Speed = 0.24, For = 1, In = 0.12, Out = 0.06 } },
		Cues = cues,
	})
end

function World.Step(env: any, film: any, dt: number)
	local r, S = env.Rare, env.Set
	local set = r.set
	local w, shot = PLAN:Now(film, env.Short, dt)
	local P = env.Marks.Pet
	set:Clock(film.Speed)

	-- the blade of light: the horizon's wall glows, the little cloud drinks it and melts
	local blade = Kit.smooth(w, 0.55, 0.9)
	if w < AT.crack + 1.2 then
		env.Cloud.Show(env.Color:Lerp(CREAM, blade), 0.4 + 0.6 * blade)
		env.Cloud.Lift(1.4 * Kit.smooth(w, 0.7, 1.2))
	end
	S.Glow(GOLD, 0.75 * blade * (1 - Kit.smooth(w, AT.part, AT.part + 1)))
	S.Open(Kit.smooth(w, AT.crack + 0.85, AT.part + 2), RGB(255, 204, 128)) -- amber: a paler yellow turns the dark cloud khaki
	local gold = Kit.smooth(w, AT.crack + 0.9, AT.part + 1.6)
	S.Paint("Far", RGB(238, 188, 126), gold)
	S.Paint("Ground", RGB(250, 218, 170), gold * 0.9)
	S.Paint("Columns", RGB(244, 228, 206), gold)
	S.Paint("Rubble", RGB(230, 202, 166), gold * 0.7)
	S.Paint("Water", RGB(214, 240, 255), gold)

	if gold > 0 then
		set:Put(r.crust, CFrame.new(0, -1.6 * (1 - Kit.smooth(gold, 0, 0.5)), 0))
	end
	Hero.Drift(env, set, r.low, w, Kit.smooth(w, AT.part + 0.2, AT.part + 1.6) * (1 - Kit.smooth(w, AT.land, AT.land + 0.1)))
	Hero.Run(env, set, r.marble, w, gold)
	Hero.Run(env, set, r.rays, w, gold)

	-- the stair and its pillars
	for i, q in r.steps do
		local u = Kit.back(w, q.at, q.at + 0.42, 1.5)
		if w > q.at then
			set:Put(q.p, CFrame.new(stepAt(i) + V(0, -70 * (1 - u), 0)))
		else
			set:Hide(q.p)
		end
		local lit = 0
		for _, l in LEAPS do
			if l[2] == i then
				local t = w - AT.descend - l[1]
				lit = if t < 0 then 0 else math.max(0.35, math.exp(-t * 2.2))
			end
		end
		if q.p.Part and q.lit ~= lit then
			q.lit = lit
			q.p.Part.Color = q.tone:Lerp(GOLD, lit)
		end
	end
	for _, q in r.pillars do
		local u = Kit.back(w, q.at, q.at + 0.3, 0.7)
		if w > q.at then
			set:Put(q.p, CFrame.new(q.base + V(0, -240 * (1 - u), 0)))
		else
			set:Hide(q.p)
		end
	end
	local up = Kit.out(w, AT.stair + 1.6, AT.temple + 0.4, 2)
	if up > 0 then
		set:Put(r.temple, CFrame.new(0, stepAt(STEPS).Y - 6 - 260 * (1 - up), stepAt(STEPS).Z - 56))
	else
		set:Hide(r.temple)
	end
	for i, q in r.puffs do
		if w > AT.part then
			local u = Kit.out(w, AT.part + 0.03 * i, AT.part + 1.4 + 0.03 * i, 2)
			set:Put(q.p, CFrame.new(q.at + V(3 * math.sin(w * 0.5 + i), -50 * (1 - u) + 1.2 * math.sin(w * 0.8 + i), 0)) * CFrame.Angles(0, q.a, 0))
		else
			set:Hide(q.p)
		end
	end
	-- the light behind the door
	local pulse = 1 + 0.03 * math.sin(w * 2.3) + 0.02 * math.sin(w * 5.1)
	Hero.Shine(set, r.sun, DOOR + V(0, 30, -30), 230 * blade * pulse, 1 - 0.85 * blade)
	Hero.Shine(set, r.halo, DOOR + V(0, 40, -90), 620 * blade * (2 - pulse), 1 - 0.4 * blade)
	r.lamp.Light.Brightness = if shot == "face" then 1.5 elseif shot == "crack" then 1.6 * blade else 0
	set:Put(r.lamp, CFrame.new(Kit.Head(env, 0.95) + V(3, 1.5, -5)))

	-- down the light, in leaps
	if w >= AT.descend then
		local t = w - AT.descend
		local at, dir = stepAt(LEAPS[1][2]), V(0, 0, 1)
		local lean = 0
		for i = 1, #LEAPS - 1 do
			local a, b = LEAPS[i], LEAPS[i + 1]
			if t >= a[1] then
				local u = Kit.seg(t, a[1], b[1])
				local p0 = stepAt(a[2])
				local p1 = if b[2] == 0 then P else stepAt(b[2])
				local high = if b[2] == 0 then 13 else 9
				at = p0:Lerp(p1, u) + V(0, 4 * high * u * (1 - u), 0)
				lean = (0.5 - u) * 0.9 * math.sin(u * math.pi)
			end
		end
		if w >= LAND then
			at, lean = P + V(0, Hero.Bounce(w, LAND, 0.7), 0), 0
		end
		Hero.Place(env, at, dir, CFrame.Angles(lean, 0, 0))
		-- the lens rides over the leaps (following each one exactly, the picture jerked at every landing) and closes up for the last
		r.lookY = if r.lookY and w > AT.descend + 0.1 then r.lookY + (at.Y - r.lookY) * (1 - math.exp(-dt * (9 + 100 * Kit.seg(t, LEAPS[4][1], LAND - AT.descend)))) else at.Y
		set:Put(r.trail, CFrame.new(at + V(0, env.PetSize.Y * 0.5, 0)))
	end
	set:Rate(r.trail, if w > AT.descend + 0.25 and w < LAND then 60 else 0)
	set:Put(r.motes, CFrame.new(-2, 11, -22))
	set:Rate(r.motes, if w > AT.part + 1 then 22 else 0)
	set:Flush()
end

function World.Clean(env: any)
	Kit.Clean(env)
	env.Rare = nil
end

return World
