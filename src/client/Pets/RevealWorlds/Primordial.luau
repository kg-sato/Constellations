--!strict
-- Primordial: the first spark. The storm, the ruins and the light in the cloud go out one after another; what is left is a floor of black
-- stone and nobody else. He strikes two stones together. Each spark lights the world for a moment, and each time there is more of it and
-- less of him. The third one stays: it burns his fingers, hops off from stone to stone, and wherever it comes down a column of black
-- rock rises with fire in its joints. All of them throw their fire into the cloud; it opens, and the first fire stands up behind the pet.
-- A dark pet on black would be lost: whatever stands behind it burns, and it has a warm light before it and an edge of light behind.
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new
local RGB = Color3.fromRGB

local PLAN = Kit.Plan({
	{ "dark", 2.3, 1.1 },
	{ "strike", 1.35 },
	{ "again", 1.35 },
	{ "stays", 1.6, 1.1 },
	{ "ember", 2.4 },
	{ "hops", 3.0, 1.5 },
	{ "arch", 2.0 },
	{ "birth", 2.6, 2.2 },
	{ "hero", 2.7, 2.5 },
	{ "two", 4.7, 3.1 },
})
local AT = PLAN.At
local HIT = 0.56 -- stone on stone, seconds into each of the three shots
local OUT = AT.dark + 1.45 -- the last light is out: here the garden gives way to the black floor
local GOES = AT.ember + 2.25 -- the ember leaps out of his hands
local FIRST, HOP = AT.hops + 0.35, 0.3 -- it comes down on the first stone; from one to the next
local FIRE, SNAP = AT.birth + 0.5, AT.birth + 1.5
local EMBER, PALE, COAL = RGB(255, 106, 40), RGB(255, 226, 170), RGB(255, 150, 70)
local STONE = RGB(168, 162, 176)
-- the columns stand round the scene from left to right (degrees from the horizon's middle), with a gap in it for the fire; the last number is their size
local ROUND = { { -112, 62, "ColumnA", 0.5 }, { -86, 64, "ColumnC", 0.62 }, { -60, 60, "ColumnB", 0.46 }, { -35, 66, "ColumnA", 0.55 }, { 35, 66, "ColumnB", 0.5 }, { 60, 60, "ColumnC", 0.66 }, { 86, 64, "ColumnA", 0.54 }, { 112, 62, "ColumnB", 0.44 } }
local BACK = { { -70, 128, "ColumnB", 1 }, { -46, 136, "ColumnC", 1.1 }, { 45, 134, "ColumnA", 1.05 }, { 69, 128, "ColumnC", 1.15 } }

-- his moves in this world: he feels his way as in blind man's buff, kneels and strikes stone on stone, tosses the hot ember from hand to hand,
-- blows on it, shakes his burnt fingers, works his arms and wings like a bellows, and warms his hands (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.sparkFeelL = { RootDrop = V(0.03), Waist = K(-8, 14), Neck = K(8, 22), LArm = K(86, 0, -8), RArm = K(58, 0, 26), LElbow = K(6), RElbow = K(34), LLeg = K(36, 0, -6), RLeg = K(-12, 0, 8), LKnee = K(-34), RKnee = K(-16) }
BodyPose.POSES.sparkFeelR = { RootDrop = V(0.03), Waist = K(-8, -14), Neck = K(8, -22), LArm = K(58, 0, -26), RArm = K(86, 0, 8), LElbow = K(34), RElbow = K(6), LLeg = K(-12, 0, -8), RLeg = K(36, 0, 6), LKnee = K(-16), RKnee = K(-34) }
BodyPose.POSES.sparkLift = { Root = K(-10), RootDrop = V(0.5), Waist = K(-16, -12), Neck = K(-12), LArm = K(62, 0, 14), RArm = K(118, 0, 24), LElbow = K(40), RElbow = K(52), LLeg = K(98, 0, -6), RLeg = K(0, 0, 6), LKnee = K(-94), RKnee = K(-86) }
BodyPose.POSES.sparkHit = { Root = K(-10), RootDrop = V(0.5), Waist = K(-34, 8), Neck = K(-10), LArm = K(62, 0, 14), RArm = K(74, 0, -16), LElbow = K(40), RElbow = K(26), LLeg = K(98, 0, -6), RLeg = K(0, 0, 6), LKnee = K(-94), RKnee = K(-86) }
BodyPose.POSES.sparkTossL = { Waist = K(4, 8, 5), Neck = K(-6, 12), LArm = K(62, 0, 4), RArm = K(20, 0, -4), LElbow = K(64), RElbow = K(72), LLeg = K(44, 0, -8), RLeg = K(-4, 0, 6), LKnee = K(-64), RKnee = K(-8) }
BodyPose.POSES.sparkTossR = { Waist = K(4, -8, -5), Neck = K(-6, -12), LArm = K(20, 0, 4), RArm = K(62, 0, -4), LElbow = K(72), RElbow = K(64), LLeg = K(-4, 0, -6), RLeg = K(44, 0, 8), LKnee = K(-8), RKnee = K(-64) }
BodyPose.POSES.sparkCup = { Waist = K(-4), Neck = K(-10), LArm = K(56, 0, 22), RArm = K(56, 0, -22), LElbow = K(70), RElbow = K(70), LLeg = K(4, 0, -5), RLeg = K(-6, 0, 5), LKnee = K(-8), RKnee = K(-6) }
BodyPose.POSES.sparkBurnt = { Waist = K(8), Neck = K(12), LArm = K(-8, 0, -14), RArm = K(58, 0, 22), LElbow = K(20), RElbow = K(74), LLeg = K(-4, 0, -8), RLeg = K(6, 0, 6), LKnee = K(-4), RKnee = K(-14) }
BodyPose.POSES.sparkWide = { RootDrop = V(-0.06), Waist = K(16), Neck = K(16), LArm = K(84, 0, -74), RArm = K(84, 0, 74), LElbow = K(10), RElbow = K(10), LLeg = K(8, 0, -14), RLeg = K(-12, 0, 14), LKnee = K(-6), RKnee = K(-6) }
BodyPose.POSES.sparkPress = { RootDrop = V(0.08), Waist = K(-24), Neck = K(34), LArm = K(88, 0, 22), RArm = K(88, 0, -22), LElbow = K(12), RElbow = K(12), LLeg = K(42, 0, -14), RLeg = K(10, 0, 14), LKnee = K(-62), RKnee = K(-44) }
BodyPose.POSES.sparkBlast = { Waist = K(24), Neck = K(4), LArm = K(74, 0, -34), RArm = K(74, 0, 34), LElbow = K(40), RElbow = K(40), LLeg = K(28, 0, -8), RLeg = K(-22, 0, 8), LKnee = K(-6), RKnee = K(-12) }
BodyPose.POSES.sparkWarm = { RootDrop = V(0.03), Waist = K(-6), Neck = K(14), LArm = K(80, 0, -4), RArm = K(80, 0, 4), LElbow = K(16), RElbow = K(16), LLeg = K(16, 0, -7), RLeg = K(-6, 0, 7), LKnee = K(-26), RKnee = K(-14) }
BodyPose.POSES.sparkRub = { RootDrop = V(0.03), Waist = K(4), Neck = K(8), LArm = K(46, 0, 18), RArm = K(46, 0, -18), LElbow = K(76), RElbow = K(76), LLeg = K(12, 0, -7), RLeg = K(-6, 0, 7), LKnee = K(-22), RKnee = K(-14) }
BodyPose.REACTIONS.sparkFeel = { Loop = 1, { "sparkFeelL", 0.5, Hold = 0.12 }, { "sparkFeelR", 0.5, Hold = 0.12 } }
BodyPose.REACTIONS.sparkStrike = { { "sparkLift", 0.02 }, { "sparkLift", 0.42, Add = { Waist = K(8), RArm = K(16) } }, { "sparkHit", 0.12, "in", Hold = 0.12 }, { "sparkHit", 0.45, Add = { Waist = K(12), Neck = K(10), RArm = K(6, 0, 20) } } }
BodyPose.REACTIONS.sparkToss = { Loop = 1, { "sparkTossL", 0.19, "out", Hop = 0.1 }, { "sparkTossR", 0.19, "out", Hop = 0.1 } }
BodyPose.REACTIONS.sparkBlow = { { "sparkCup", 0.2, "out", Add = { Waist = K(14), Neck = K(12) } }, { "sparkCup", 0.16, "in", Add = { Waist = K(-8), Neck = K(-6) } }, { "sparkCup", 0.5, Add = { Waist = K(-10), Neck = K(-6) } } }
BodyPose.REACTIONS.sparkShake = { Loop = 1, { "sparkBurnt", 0.08, Add = { RElbow = K(26), RArm = K(0, 0, 8) } }, { "sparkBurnt", 0.08, Add = { RElbow = K(-26), RArm = K(0, 0, -8) } } }
BodyPose.REACTIONS.sparkBellows = { Loop = 1, { "sparkWide", 0.3, "out" }, { "sparkPress", 0.2, "in", Hold = 0.06 } }
BodyPose.REACTIONS.sparkGlad = { Loop = 3, { "sparkBlast", 0.14, "out", Hold = 0.25 }, { "sparkWarm", 0.4, "over", Hold = 0.4 }, { "sparkRub", 0.24 }, { "sparkRub", 0.1, Add = { LArm = K(12), RArm = K(-12) } }, { "sparkRub", 0.1, Add = { LArm = K(-12), RArm = K(12) } },
	{ "sparkRub", 0.1, Add = { LArm = K(12), RArm = K(-12) } }, { "sparkRub", 0.1, Add = { LArm = K(-12), RArm = K(12) } }, { "sparkWarm", 0.24, Hold = 0.5 } }

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

local function round(c: { any }): Vector3
	local a = math.rad(c[1])
	return V(math.sin(a) * c[2], 0, -math.cos(a) * c[2])
end

function World.Prepare(env: any)
	local set = Kit.Set(env, "Primordial")
	Kit.NoFar(env)
	local r: any = { set = set, rocks = {}, back = {}, arcs = {}, behind = {} }
	env.Rare = r
	r.floor = set:Piece("Ground", { Shadow = false, Color = STONE })
	local function column(c: { any }, i: number): any
		return { p = set:Piece(c[3], { Scale = c[4], Color = STONE }), glow = set:Piece(c[3] .. "Glow", { Scale = c[4] }), at = round(c), turn = i * 2.1, tall = ({ ColumnA = 124, ColumnB = 158, ColumnC = 86 })[c[3]] * c[4] }
	end
	for i, c in ROUND do
		r.rocks[i] = column(c, i)
		r.rocks[i].t = FIRST + HOP * (i - 1)
	end
	for i, c in BACK do
		if not (env.Phone and i % 2 == 0) then
			local q = column(c, i + 3)
			q.t = FIRST + HOP * 7 + 0.1 * i
			table.insert(r.back, q)
		end
	end
	r.stone, r.flint = set:Piece("FlintA", { Scale = 0.68 }), set:Piece("FlintB", { Scale = 0.68 })
	-- the cave round them, and the night's blue at its mouth: before plain black his dark clothes were gone and one hand hung there alone
	r.cave = set:Piece("CaveRim", { Material = Enum.Material.Neon }) -- (its light is painted on)
	r.dusk = set:Ribbon(V(-210, 15, -165), V(-70, 15, -190), V(70, 15, -190), V(210, 15, -165), { Texture = T.beamSoft, Width = 104, Bright = 0.9, Glow = 0.6, Face = true, Segments = 12, Color = FXKit.cs(RGB(34, 40, 120), RGB(88, 128, 236), RGB(34, 40, 120)) })
	r.mouth = set:Part("Mouth", Vector3.one, nil, { Transparency = 1 })
	r.night = Kit.Shine.Halo(r.mouth, { Color = RGB(70, 104, 224), Size = 170, Alpha = 0.62 })
	r.night.Show(0)
	r.ember = set:Piece("EmberGlow", { Color = RGB(255, 232, 196), Middle = true }) -- white-hot: it is the only light there is
	local tail = set:Trail(r.ember, 0.6, 0.26, FXKit.cs(PALE, EMBER)) -- a thin line of fire: a broad one hung before him like a brown cloth
	if tail then
		tail.Texture = T.trail or ""
		r.halo = Kit.Shine.Halo(r.ember.Part, { Color = EMBER, Size = 3, Alpha = 0.9, Star = true })
	end
	r.fire = set:Piece("FireGlow", {})
	local core = V(0, 5, 0)
	for i, q in r.rocks do
		if not (env.Phone and (i == 2 or i == 7)) then
			local top = q.at + V(0, q.tall, 0)
			table.insert(r.arcs, { q = q, line = set:Ribbon(top, top + V(-q.at.X * 0.3, 16, -q.at.Z * 0.3), core + q.at * 0.2 + V(0, 26, 0), core, { Texture = Kit.Ray, Width = 4, WidthEnd = 2, Color = FXKit.cs(EMBER, PALE), Bright = 2.2, Tiles = 2, Speed = 2.6, Face = true, Root = true, Reach = true }) })
		end
	end

	set:Burst("Spark", { -- stone on stone
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.14), size = FXKit.seq({ 1.4, 3.4, 1 }), alpha = FXKit.fade(0, 0.1, 0.6), color = FXKit.hot(EMBER) } },
		{ n = 18, spec = { tex = T.spark, life = NumberRange.new(0.25, 0.6), size = FXKit.seq({ 0.26, 0.2, 0 }), alpha = FXKit.fade(0, 0.05, 0.5), speed = NumberRange.new(6, 20), drag = 1.5, accel = V(0, -30, 0), color = FXKit.cs(PALE, EMBER), brightness = 3 } },
	})
	set:Burst("Bounce", { -- the ember comes down on a stone, and the stone answers
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.3), size = FXKit.seq({ 8, 24, 8 }), alpha = FXKit.fade(0, 0.1, 0.6), color = FXKit.hot(EMBER) } },
		{ n = 16, spec = { tex = T.ember, life = NumberRange.new(0.6, 1.3), size = FXKit.seq({ 2, 1.6, 0 }), alpha = FXKit.fade(0, 0.05, 0.5), speed = NumberRange.new(20, 58), drag = 1.4, accel = V(0, -34, 0), spread = Vector2.new(70, 70), color = FXKit.cs(PALE, EMBER), brightness = 2.4 } },
		{ n = 5, spec = { tex = T.smoke, book = "once", life = NumberRange.new(0.8, 1.4), size = FXKit.seq({ 9, 20, 26 }), alpha = FXKit.fade(0.35, 0.05, 0.6), speed = NumberRange.new(10, 26), drag = 2, spread = Vector2.new(85, 85), color = FXKit.cs(RGB(120, 74, 56), RGB(44, 34, 40)), light = 0.15 } },
	})
	set:Burst("First", { -- the first fire stands up
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.36), size = FXKit.seq({ 10, 40, 14 }), alpha = FXKit.fade(0, 0.1, 0.6), color = FXKit.hot(EMBER) } },
		{ n = 60, spec = { tex = T.ember, life = NumberRange.new(1.6, 3.6), size = FXKit.seq({ 0.7, 1.1, 0.6, 0 }), alpha = FXKit.fade(0, 0.05, 0.5), speed = NumberRange.new(26, 90), drag = 1.7, accel = V(0, 5, 0), spread = Vector2.new(80, 80), color = FXKit.cs(PALE, EMBER), brightness = 2.6 } },
	})
	set:Burst("Land", FXKit.recipe.impact(8, 0.8))
	r.sparks = set:Stream("Sparks", V(84, 3, 60), { tex = T.ember, life = NumberRange.new(3, 5.5), size = FXKit.seq({ 0, 0.62, 0.4, 0 }), alpha = FXKit.fade(0, 0.1, 0.4), speed = NumberRange.new(4, 9), accel = V(0, 1.2, 0), dir = Enum.NormalId.Top, spread = Vector2.new(18, 18),
		color = FXKit.cs(PALE, EMBER), brightness = 2.2 })
	r.key = set:Lamp(48, RGB(255, 214, 172), 0)
	r.rim, r.rim2 = set:Lamp(30, EMBER, 0), set:Lamp(12, RGB(150, 180, 255), 0)
	Kit.Preload(env, { "Unlit", "FirstFire" }, { "RimPrimordial" })
	set:Edge("Primordial")
end

-- where the ember is on its way round: up from his hands, then from stone to stone
local function hopAt(env: any, w: number): Vector3
	local r = env.Rare
	local i = (w - FIRST) / HOP + 1
	local n = math.clamp(math.floor(i), 0, #ROUND)
	local a = if n == 0 then r.left or Kit.Head(env) else r.rocks[n].at + V(0, 3, 0)
	local b = if n >= #ROUND then V(0, 40, -10) else r.rocks[n + 1].at + V(0, 3, 0)
	local u = if n == 0 then Kit.seg(w, GOES, FIRST) else math.clamp(i - n, 0, 1)
	return a:Lerp(b, u) + V(0, (if n == 4 then 30 else 17) * 4 * u * (1 - u), 0)
end

function World.Film(env: any, short: boolean)
	local A, P = env.Marks.Avatar, env.Marks.Pet
	local set, r = env.Rare.set, env.Rare
	local toPet = (V(P.X, 0, P.Z) - V(A.X, 0, A.Z)).Unit
	local head = Kit.Head(env)
	local mid = Kit.PetMid(env)
	local two, twoLook = Kit.Two(env, 4, -4.3, 30, Kit.Room(env))
	local hero0, heroLook0 = Kit.Hero(env, 26, 5, 26, 0.38)
	local hero1, heroLook1 = Kit.Hero(env, -5, -4.2, 26, 0.46)
	local birth0, birth1 = P + V(9, 1.4, 32), P + V(3, 1.8, 24 + env.PetSize.Y)
	r.behind.birth = Kit.Behind(env, birth1, birth0)
	r.behind.hero = Kit.Behind(env, hero1, hero0)
	r.behind.two = Kit.Behind(env, two)
	local lap = A + V(0.9, 2.2, 1.6) -- where the two stones meet
	local NIGHT = { Brightness = 0.45, Ambient = RGB(40, 46, 74), OutdoorAmbient = RGB(50, 58, 94), AtmosphereDensity = 0, AtmosphereColor = RGB(20, 24, 40) }
	local LIT = { Brightness = 1.5, Ambient = RGB(104, 66, 50), OutdoorAmbient = RGB(150, 98, 70) }
	local GLOW = { Brightness = 0.9, Ambient = RGB(66, 46, 46), OutdoorAmbient = RGB(92, 64, 60), AtmosphereDensity = 0 }
	local cues: { any } = {
		{ "dark", 0, Act = { "sparkFeel", 0.35 }, Gaze = false, Do = function()
			env.Face("awe")
			env.Wings("fold")
			env.Plain.Rain(0.4, 1)
		end },
		-- the world is put out like candles: the storm, the ruins, the cloud
		{ "dark", 0.3, Sfx = "CandleOut", Light = { { Brightness = 0.9, Ambient = RGB(60, 66, 86), OutdoorAmbient = RGB(78, 86, 112), AtmosphereDensity = 0.3, AtmosphereColor = RGB(40, 46, 66) }, 0.18 } },
		{ "dark", 0.85, Sfx = "CandleOut", Opts = { Speed = 0.86 }, Light = { { Brightness = 0.45, Ambient = RGB(30, 34, 50), OutdoorAmbient = RGB(40, 46, 64), AtmosphereColor = RGB(14, 16, 26) }, 0.18 }, Do = function()
			env.Plain.Rain(0)
		end },
		{ "dark", 1.4, Sfx = "CandleOut", Opts = { Speed = 0.72, Volume = 1.2 }, Light = { { Brightness = 0.1, Ambient = RGB(14, 16, 28), OutdoorAmbient = RGB(18, 20, 36), AtmosphereDensity = 0 }, 0.05 }, Do = function()
			env.Cloud.Show(COAL, 0)
		end, Sky = "Unlit" },
		{ "dark", 1.45, Do = function()
			env.Plain.Show(false)
			r.black = true
		end },
		{ "dark", 1.7, Light = { NIGHT, 0.5 } },
		{ "dark", 1.62, Sfx = "Hush", Opts = { For = 1, To = 0 } },
		{ "strike", 0, Act = { "sparkStrike", 0.01 }, Do = function()
			env.Face("calm")
			env.AvatarAt(CFrame.lookAt(A, A + V(0.75, 0, 0.7)))
		end },
		{ "again", 0, Act = { "sparkStrike", 0.01 }, Do = function()
			env.Face("wince")
		end },
		{ "stays", 0, Act = { "sparkStrike", 0.01 }, Gaze = false, Do = function()
			env.Face("wince")
			env.AvatarAt(CFrame.lookAt(A, A + V(0.75, 0, 0.7)))
		end },
		{ "stays", HIT + 0.02, Sfx = "FlameCatch", Do = function()
			env.Face("awe")
			r.alight = true
		end },
		{ "stays", HIT + 0.05, Sfx = "EmbersLoop", Opts = { Volume = 0.7 } },
		{ "ember", 0, Act = { "sparkToss", 0.01 }, Do = function()
			env.Face("wince")
			env.AvatarAt(CFrame.lookAt(A, A + V(0.35, 0, 0.9)))
		end },
		{ "ember", 1.2, Act = { "sparkBlow", 0.12 }, Do = function()
			env.Face("awe")
		end },
		{ "ember", 1.56, Loose = true, Sfx = "BreathPuff" },
		{ "ember", 1.66, Loose = true, Sfx = "FlameCatch", Opts = { Speed = 1.2 } },
		{ "ember", 2.25, Sfx = "WhooshFast", Act = { "sparkShake", 0.08 }, Do = function()
			env.Face("wince")
		end },
		{ "hops", 0, Act = { "sparkShake", 0.05 }, Gaze = function()
			return r.emberAt
		end, Do = function()
			env.Face("awe")
			r.alight = true
		end },
		{ "hops", 0.3, Sfx = "SwellRush", Opts = { Volume = 0.8 }, Land = { "birth", 0.5 } },
		{ "arch", 0, Act = { "sparkBellows", 0.1 }, Gaze = false, Sfx = "FireBowl", Do = function()
			env.Face("wince")
			env.AvatarAt(CFrame.lookAt(A, A + toPet + V(0, 0, 0.25)))
			env.Wings("beat")
			env.Cloud.Show(EMBER, 1)
		end, Light = { GLOW, 0.4 } },
		{ "arch", 0.44, Loose = true, Sfx = "WingFlapBig" },
		{ "arch", 1.0, Loose = true, Sfx = "WingFlapBig", Opts = { Speed = 1.08 } },
		{ "arch", 1.56, Loose = true, Sfx = "WingFlapBig", Opts = { Speed = 1.16 } },
		{ "birth", 0, Act = { "sparkBlast", 0.2 }, Do = function()
			env.Face("wince")
			env.Wings("fold")
			env.AvatarAt(CFrame.lookAt(A, A + toPet + V(0, 0, -0.35)))
			env.PetAt(CFrame.lookAt(P, P + V(-0.3, 0, 1)))
			env.PetShow(true)
			env.PetBlack(true, EMBER)
			env.PetPose("sit", 1.4)
			r.alight = true
		end },
		{ "birth", 0.48, Loose = true, Flash = { PALE, 0.7 }, Shake = { 2, 0.8 }, Sfx = "ForgeWhoomph", Do = function()
			env.Cloud.Pop(2)
			set:Fire("First", mid)
		end },
		{ "birth", 0.5, Ahead = 0.1, Sky = "FirstFire" },
		{ "birth", 0.5, Sfx = "FireWings", Light = { { Brightness = 0.8, Ambient = RGB(84, 54, 48), OutdoorAmbient = RGB(122, 78, 62), AtmosphereDensity = 0 }, 0.06 }, Do = function()
			env.Plain.Show(false)
			r.black = true
		end },
		{ "birth", 1.46, Loose = true, Flash = { PALE, 0.45 }, Sfx = "HitBoom", Shake = { 2.4, 0.9 }, Do = function()
			set:Fire("Land", CFrame.new(P), EMBER, 1.2)
		end },
		{ "birth", 1.5, Act = { "sparkGlad", 0.2 }, Do = function()
			env.Face("laugh")
			env.PetBlack(false)
			env.PetPose("perk", 1.6)
			env.Cloud.Hide()
			r.lit = true
		end, Light = { { Brightness = 0.95, Ambient = RGB(74, 78, 92), OutdoorAmbient = RGB(96, 102, 118) }, 0.25 } },
		{ "hero", 0, Do = function()
			env.AvatarAt(CFrame.lookAt(A, A + (toPet + V(0, 0, 0.5)).Unit))
		end },
		{ "hero", 0.6, Sfx = "PetJoy" },
	}
	for i, shot in { "strike", "again", "stays" } do -- a spark: the whole world is there, and gone again
		table.insert(cues, { shot, HIT, Loose = true, Sfx = "HitMetal", Opts = { Speed = 1.5 - 0.22 * i, Volume = 0.55 + 0.2 * i }, Shake = { 0.2 * i, 0.2 }, Do = function()
			set:Fire("Spark", r.strikeAt or lap, nil, 0.7 + 0.5 * i)
		end })
		table.insert(cues, { shot, HIT, Light = { LIT, 0.03 } })
		table.insert(cues, { shot, HIT + 0.1, Light = { NIGHT, if i == 3 then 0.9 else 0.5 } })
	end
	for i in ROUND do
		local at = 0.35 + HOP * (i - 1)
		table.insert(cues, { "hops", at, Loose = true, Sfx = "BellToll", Opts = { Speed = ({ 0.6, 0.67, 0.75, 0.8, 0.9, 1, 1.12, 1.2 })[i], Volume = 0.5 }, Shake = { 0.6 + 0.12 * i, 0.3 }, Do = function()
			set:Fire("Bounce", r.rocks[i].at + V(0, 3, 0))
		end })
		if i % 2 == 1 then
			table.insert(cues, { "hops", at, Loose = true, Sfx = "StoneRise", Opts = { Speed = 1.2, Volume = 0.7 } })
		end
	end
	return PLAN:Film(env, short, {
		Cards = "hero",
		Faces = true,
		Bed = "BedVoid",
		Music = { "CuePhoenix", "birth", 1.5 },
		Shots = {
			dark = { Cam = { A + V(5, 1.4, 17), A + V(2.2, 2.4, 11.5) }, Look = { A + V(1.5, 4.4, 0), head + V(0.4, -0.7, 0) }, Mm = 28, Hand = 0.1, Ease = "InOut" },
			strike = { Cam = { lap + V(1.4, 0.7, 5.2), lap + V(1.2, 0.8, 4.8) }, Look = lap + V(-0.2, 0.2, 0), Mm = 34, Hand = 0.06, Ease = "Linear" },
			again = { Cam = { A + V(7, 1.4, 22), A + V(7.5, 1.6, 23) }, Look = A + V(3.2, 5, 0), Mm = 24, Hand = 0.06, Ease = "Linear" },
			stays = { Cam = { V(9, 9, 62), V(8, 7, 57) }, Look = { V(2, 13, -20), V(1, 10, -20) }, Mm = 17, Hand = 0.04, Ease = "Out" },
			ember = { Cam = { A + V(3.6, 2.4, 8.4), A + V(2.6, 2.7, 6.6) }, Look = { A + V(0.6, 4.0, 0), A + V(0.4, 4.2, 0) }, Mm = 34, Hand = 0.1, Ease = "InOut" },
			hops = { Cam = { V(3, 3.4, 60), V(-3, 4.6, 57) }, Look = { V(-46, 22, -10), V(-14, 27, -36), V(16, 27, -36), V(26, 25, -28) }, Mm = 17, Hand = 0.12, Ease = "Linear" },
			arch = { Cam = { A + V(-6, 1.2, 25), A + V(-3, 1.4, 29) }, Look = { V(-2, 14, 0), V(-1, 17, 0) }, Mm = 16, Hand = 0.14, Ease = "Linear" },
			birth = { Cam = { birth0, birth1 }, Look = { mid + V(-1, 5.5, 0), mid + V(-1.5, 1.6, 0) }, Mm = { 22, 26 }, Hand = 0.16, Ease = "Out" },
			hero = { Cam = { hero0, hero1 }, Look = { heroLook0, heroLook1 }, Mm = 26, Ease = "Out", Hand = 0.05 },
			two = { Cam = { two + V(-3, 1.4, 0), two }, Look = twoLook, Mm = 31, Ease = "Out", Hand = 0.05 },
		},
		Slow = { { "birth", 0.52, Speed = 0.24, For = 0.8, In = 0.06, Out = 0.12 } },
		Cues = cues,
	})
end

function World.Step(env: any, film: any, dt: number)
	local r = env.Rare
	local set = r.set
	local w, shot = PLAN:Now(film, env.Short, dt)
	local A, P = env.Marks.Avatar, env.Marks.Pet
	set:Clock(film.Speed)

	if shot == "dark" then -- he feels his way to his place
		local go = Kit.smooth(w, AT.dark, AT.strike)
		env.AvatarAt(CFrame.lookAt(A, A + V(0.75, 0, 0.7)) + V(-3.2 * (1 - go), 0, -1.6 * (1 - go)))
	elseif shot == "hops" then -- and turns after the ember
		local at = hopAt(env, w)
		env.AvatarAt(CFrame.lookAt(A, V(at.X, A.Y, math.min(at.Z, 40))))
	end
	if r.black then
		set:Put(r.floor, CFrame.new())
	end

	-- the two stones in his hands
	local strikes = shot == "strike" or shot == "again" or shot == "stays"
	if strikes then
		local left, right = Kit.Hand(env, true), Kit.Hand(env)
		-- each lies in its fist by the blunt end and points at the other: edge meets edge, and both hands stay to be seen
		local across = right - left
		local way = if across.Magnitude > 0.05 then across.Unit else V(1, 0, 0)
		local up1, up2 = (0.9 * way + V(0, 0.42, 0.3)).Unit, (-0.9 * way + V(0, 0.3, 0.3)).Unit -- (flat enough to leave his face free)
		local a, b = left + V(0, 0.2, 0.1), right + V(0, 0.2, 0.1)
		r.strikeAt = (a + 0.95 * up1):Lerp(b + 0.8 * up2, 0.5)
		set:Put(r.stone, CFrame.lookAlong(a, up1, V(0, 0, 1)) * CFrame.Angles(-math.pi / 2, 0, 0))
		set:Put(r.flint, CFrame.lookAlong(b, up2, V(0, 0, 1)) * CFrame.Angles(-math.pi / 2, 0, 0))
	else
		set:Hide(r.stone)
		set:Hide(r.flint)
	end

	-- the ember
	local at: Vector3?, size = nil, 0.34
	if shot == "stays" and r.alight then
		at = (r.strikeAt or A) + V(0.1, 0.5 + 0.12 * math.sin(w * 5), 0.1)
		size = 0.8
	elseif shot == "ember" then
		local t = w - AT.ember
		local left, right = Kit.Hand(env, true) + V(0, 0.45, 0), Kit.Hand(env) + V(0, 0.45, 0)
		if t < 1.2 then
			local n, u = math.floor(t / 0.19), t / 0.19 % 1
			local a, b = if n % 2 == 0 then right else left, if n % 2 == 0 then left else right
			at = a:Lerp(b, u) + V(0, 4.4 * u * (1 - u), 0)
		else
			at = left:Lerp(right, 0.5) - V(0, 0.5, 0) -- between his hands, under his face
			size += 0.2 * Kit.back(w, AT.ember + 1.6, AT.ember + 1.8, 2.4)
			r.left = at
			if w > GOES then
				at = hopAt(env, w)
			end
		end
	elseif shot == "hops" then
		at = hopAt(env, w)
		size = Kit.lerp(1.2, 4.4, Kit.smooth(w, AT.hops, FIRST + HOP * 3))
	end
	if at and w < FIRST + HOP * #ROUND then
		r.emberAt = at
		set:Size(r.ember, size * (1 + 0.08 * math.sin(w * 23)))
		if r.halo then
			r.halo.Size(size * (7.5 + 0.9 * math.sin(w * 19)))
		end
		set:Put(r.ember, CFrame.new(at) * CFrame.Angles(w * 5, w * 7, 0))
	else
		set:Hide(r.ember)
	end

	-- a column comes up where the ember touched
	local function rise(q: any)
		local up = Kit.back(w, q.t, q.t + 0.5, 1.1)
		if r.black and w > q.t then
			local cf = CFrame.new(q.at + V(0, -q.tall * 1.1 * (1 - up), 0)) * CFrame.Angles(0, q.turn, 0)
			set:Put(q.p, cf)
			set:Put(q.glow, cf)
			if q.glow.Part then -- its joints flare up and cool down
				local hot = math.clamp(math.exp((q.t - w) * 1.6) + (if shot == "arch" then 0.5 else 0.12) + 0.1 * math.sin(w * 2.3 + q.turn), 0, 1)
				q.glow.Part.Color = RGB(110, 44, 18):Lerp(RGB(255, 176, 96), hot)
			end
		else
			set:Hide(q.p)
			set:Hide(q.glow)
		end
	end
	for _, q in r.rocks do
		rise(q)
	end
	for _, q in r.back do
		rise(q)
	end

	-- their fire goes over into the cloud, and the cloud begins to glow through
	for i, a in r.arcs do
		local t = AT.arch + 0.1 + 0.07 * i
		set:Unroll(a.line, if shot == "arch" or shot == "birth" and w < FIRE then Kit.smooth(w, t, t + 0.6) else 0)
	end
	if shot == "arch" or shot == "birth" and w < FIRE then
		local u = Kit.seg(w, AT.arch + 0.5, FIRE)
		env.Cloud.Leak(math.floor(3 + 9 * u), 2 + 7 * u, 0.3 + 0.6 * u)
		env.Cloud.Knock(0.12 * u, 0.3 * u)
	end

	-- the first fire
	local stage: CFrame? = r.behind[shot]
	if stage and w > FIRE then
		local up = Kit.back(w, FIRE, FIRE + 0.45, 1.6)
		local wide = 0.62 + 0.3 * Kit.Surge(w, FIRE + 0.2, 0.2, 2)
		set:Size(r.fire, V(wide, math.max(up, 0.02) * (Kit.lerp(1, 0.52, Kit.smooth(w, SNAP, AT.hero)) + 0.02 * math.sin(w * 5.1)), wide))
		set:Put(r.fire, stage * CFrame.new(0, -1.5, -112) * CFrame.Angles(0, w * 1.5, 0))
		if r.fire.Part then -- after the burst it burns lower: the pet is the brightest thing here
			r.fire.Part.Color = RGB(150, 106, 80):Lerp(RGB(255, 255, 255), Kit.Surge(w, FIRE + 0.1, 0.1, 1.6))
		end
	else
		set:Hide(r.fire)
	end

	-- light: an edge from behind in the dark, the spark, the ember, and after the fire a warm one from the lens' side
	local key, rim, rim2 = r.key.Light, r.rim.Light, r.rim2.Light
	local near = shot == "dark" or shot == "strike" or shot == "again" -- the lens lies low there: a lamp that reaches the floor before it draws a blurred streak on it
	key.Range, rim.Range = if near then 12 else 48, if near then 12 else 30
	local flicker = 1 + 0.12 * math.sin(w * 13) + 0.08 * math.sin(w * 29)
	if w > FIRE and stage then
		set:Put(r.key, CFrame.new(P + V(-5, 6 + env.PetSize.Y, 13 + env.PetSize.Z)))
		set:Put(r.rim, CFrame.new(P + V(2, 7 + env.PetSize.Y, -9 - env.PetSize.Z)))
		key.Color, key.Brightness = RGB(196, 222, 255), if r.lit then 0.6 else 0.1 -- cool, or the fire turns every pet to cream
		rim.Color, rim.Brightness = COAL, 2.2 * flicker
		rim2.Brightness = 0
	else
		local spark = 0
		for _, name in { "strike", "again", "stays" } do
			spark = math.max(spark, Kit.Surge(w, AT[name] + HIT, 0.01, 5))
		end
		set:Put(r.key, CFrame.new((if strikes then r.strikeAt else r.emberAt or P + V(0, 5, 0)) + V(0, 1, 2.2)))
		key.Color = COAL
		key.Brightness = if strikes then 5 * spark + (if r.alight then 2.2 * flicker else 0) elseif shot == "ember" or shot == "hops" then 1.6 * flicker elseif shot == "arch" then 2 * flicker else 0
		set:Put(r.rim, CFrame.new(A + V(-3, 6, -4)))
		set:Put(r.rim2, CFrame.new(A + V(4, 3.4, -3.4)))
		rim.Color, rim.Brightness = RGB(150, 180, 255), if r.black then (if near then 2.6 else 1.5) else 0
		rim2.Brightness = if r.black then 2 else 0
		if r.cave.Part then -- each spark lights the rock for a moment
			r.cave.Part.Color = RGB(132, 140, 166):Lerp(RGB(240, 140, 76), 0.9 * spark)
		end
	end
	local dusk = if r.black and w < FIRE then Kit.smooth(w, OUT, OUT + 0.5) * (1 - 0.45 * Kit.smooth(w, AT.hops, AT.hops + 0.8)) else 0
	if dusk > 0 then
		set:Put(r.cave, CFrame.new())
		r.mouth.CFrame = env.AtCF(CFrame.new(-8, 26, -158))
	else
		set:Hide(r.cave)
	end
	r.night.Show(dusk)
	set:Unroll(r.dusk, if dusk > 0 then 1 else 0)

	set:Put(r.sparks, CFrame.new(0, -1, -12))
	set:Rate(r.sparks, if w > FIRE and stage then 26 else 0)
	set:Grow(Kit.back(w, FIRST, FIRST + 0.35, 1.8) + 0.25 * Kit.Surge(w, FIRE, 0.05, 4), 0.02 * math.sin(w * 0.4))
	set:Flush(film)
end

function World.Clean(env: any)
	Kit.Clean(env)
	env.Rare = nil
end

return World
