--!strict
-- Sacred: bells and white wings. Two white wings as wide as the plain sleep behind it, unfold, sweep round the scene and shut: dark. A
-- bell as tall as a tower tolls three times over the storm cloud and every toll runs through the feathers as light. Then the
-- wings open like curtains on a white morning, the cloud flies apart in feathers, and the pet stands before them as if they
-- were its own, a rose window for its halo.
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new

local PLAN = Kit.Plan({
	{ "rise", 2.6 },
	{ "fold", 2.0 },
	{ "shut", 1.1, 0.8 },
	{ "dark", 1.1 },
	{ "toll", 2.5 },
	{ "open", 2.3, 2.1 },
	{ "face", 1.2 },
	{ "hero", 2.5, 2.6 },
	{ "two", 3.2, 2.8 },
})
local AT = PLAN.At
local TOLLS = { AT.toll + 0.15, AT.toll + 0.95, AT.toll + 1.75 }
local SLAM = AT.shut + 0.72 -- the wings close over the plain
local SNAP = AT.open + 1.25 -- the wings are flung wide
local UP = 9 -- the cloud is drawn up under the bell, studs

-- a wing: an arm of STEPS pieces with a shoulder, an elbow, a wrist and a tip, and three rows of feathers hanging from it. Every
-- piece does what the shoulder did a little earlier (LATE seconds at the tip) and the feathers follow their piece later still, so a
-- move runs through the wing (owner, 2026-12-27: "too rigid / straight and dont bend as much as I want"). Shut it is half a
-- circle of RING studs round the scene, the feathers a wall to the ground and the coverts a roof.
local RING, ARM, OPEN, STEPS = 134, 421, 500, 42
local SHOULDER, LATE = 215, 0.55
-- how the arm's three bones and its tip stand against the ground, in degrees: asleep behind the ruin, and stretched
local ASLEEP, HIGH = { -20, 104, -78, -96 }, { 52, 4, -22, -34 }
local ROWS = {
	{ piece = "FeatherLong", n = 20, from = 0, to = 1, scale = 1, long = 200, out = 0, fan = 122 },
	{ piece = "FeatherShort", n = 14, from = 0.03, to = 0.97, scale = 1.25, long = 130, out = 9, fan = 112, roof = true },
	{ piece = "FeatherShort", n = 14, from = 0.02, to = 0.95, scale = 0.66, long = 69, out = 17, fan = 100, phone = false },
}

-- how far the place v (0 the shoulder, 1 the tip) of the wings is closed round the scene at second w; below 0 = flung wide
local function shutAt(w: number, v: number): number
	if w < AT.open then
		return Kit.smooth(w - 0.5 * v, AT.fold + 0.05, AT.shut + 0.2)
	end
	local t = w - 0.3 * v
	return 1 - 0.3 * Kit.smooth(t, AT.open + 0.05, SNAP - 0.05) - 0.7 * Kit.back(t, SNAP - 0.05, SNAP + 0.5, 1.6)
end
-- how far they have woken: they unfold as the film begins
local function awake(t: number): number
	return Kit.back(t, 0.1, 1.9, 1.2)
end
-- the arm's angle at v, its joints rounded
local function bend(p: { number }, v: number): number
	local a = Kit.lerp(p[1], p[2], Kit.smooth(v, 0.2, 0.38))
	return Kit.lerp(Kit.lerp(a, p[3], Kit.smooth(v, 0.52, 0.7)), p[4], Kit.smooth(v, 0.74, 1))
end

-- his moves in this world: he turns on the spot under the closing vault, folds his hands and listens in the dark, swings as stiff as the clapper,
-- and is lifted off the stone by his own wings as the great ones open (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.bellUp = { Waist = K(24), Neck = K(30), LArm = K(-30, 0, -40), RArm = K(-30, 0, 40), LElbow = K(6), RElbow = K(6), LLeg = K(8, 0, -6), RLeg = K(-6, 0, 6), LKnee = K(-18), RKnee = K(-6) }
BodyPose.POSES.bellHush = { Waist = K(-6), Neck = K(2, 0, 15), LArm = K(24, 0, 28), RArm = K(24, 0, -28), LElbow = K(76), RElbow = K(76), LLeg = K(0, 0, 2), RLeg = K(0, 0, -2) }
BodyPose.POSES.bellClap = { RootDrop = V(-0.15), Waist = K(2), LArm = K(2, 0, 5), RArm = K(2, 0, -5), LLeg = K(0, 0, 3), RLeg = K(0, 0, -3) }
BodyPose.POSES.bellBud = { RootDrop = V(0.7), Waist = K(-44), Neck = K(-30), LArm = K(74, 0, 26), RArm = K(74, 0, -26), LElbow = K(84), RElbow = K(84), LLeg = K(112, 0, -4), RLeg = K(112, 0, 4), LKnee = K(-134), RKnee = K(-134) }
BodyPose.POSES.bellWing = { Waist = K(20), Neck = K(20), LArm = K(-46, 0, -34), RArm = K(-46, 0, 34), LElbow = K(10), RElbow = K(10), LLeg = K(-8, 0, -4), RLeg = K(18, 0, 4), LKnee = K(-14), RKnee = K(-46) }
BodyPose.REACTIONS.bellTurn = { { "bellUp", 0.3, "out" }, { "bellUp", 1.6, Turn = 360 } }
BodyPose.REACTIONS.bellSwing = { Loop = 1, { "bellClap", 0.8, Add = { Root = K(0, 0, 20) } }, { "bellClap", 0.8, Add = { Root = K(0, 0, -20) } } }
BodyPose.REACTIONS.bellOpen = { { "bellWing", 0.24, "over", Move = V(0, 0.5, 0) }, { "bellWing", 0.9, Move = V(0, 1.9, 0), Add = { Waist = K(6), Neck = K(6), LArm = K(-10), RArm = K(-10) } },
	{ "bellWing", 0.4, Add = { LLeg = K(8), RLeg = K(-18), LKnee = K(14), RKnee = K(46) } } } -- his wings open with the great ones and lift him off the stone

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

function World.Prepare(env: any)
	local set = Kit.Set(env, "Sacred")
	Kit.NoFar(env)
	env.Rare = { set = set, arm = table.create(STEPS + 1), way = {} }
	local r = env.Rare
	for j = 1, STEPS + 1 do
		local v = (j - 1) / STEPS
		r.arm[j] = { v = v, asleep = bend(ASLEEP, v), high = bend(HIGH, v), x = 0, y = 0, z = 0, th = 0, c = 0, ph = 0 }
	end
	for _, group in { env.Plain.Columns, env.Plain.Rubble } do -- the stones that stand where the wings come round
		for _, part in group do
			local at = env.Space:PointToObjectSpace(env.Plain.Home[part].Position)
			if V(at.X, 0, at.Z).Magnitude + 0.5 * math.max(part.Size.X, part.Size.Z) > 108 then
				table.insert(r.way, { part = part, x = math.abs(at.X), z = at.Z, gone = 0 })
			end
		end
	end
	r.rows = {}
	for _, row in ROWS do
		if not (env.Phone and row.phone == false) then
			local list = {}
			for i = 1, row.n do
				local u = Kit.lerp(row.from, row.to, (i - 1) / (row.n - 1))
				local grow = row.scale * (if row.roof == nil and row.long > 100 then 1 + 0.3 * math.sin(math.max(0, u - 0.15) / 0.85 * 1.95) else 1)
				table.insert(list, {
					u = u, j = math.floor(u * STEPS + 0.5) + 1, i = i, long = row.long * grow / row.scale, wide = (if row.piece == "FeatherLong" then 20 else 22.5) * grow, depth = row.out + (i % 2) * 2.5, dim = 1 + i % 2, glow = -1,
					L = set:Piece(row.piece, { Far = true, Scale = grow }), R = set:Piece(row.piece, { Far = true, Scale = grow }),
				})
			end
			table.insert(r.rows, { spec = row, list = list })
		end
	end
	r.bell = set:Piece("Bell", { Scale = 1.3, Shadow = true })
	r.lamp = set:Lamp(60, Color3.fromRGB(255, 230, 180), 0)
	r.clapper = set:Piece("Clapper", { Scale = 1.3 })
	r.lid = set:Part("Lid", V(300, 2, 300), nil, { Color = Color3.fromRGB(12, 12, 26) }) -- over the roof of feathers while one looks up at it: the night sky shone in at their roots
	r.edge = { set:Lamp(12, Color3.fromRGB(255, 226, 170), 0), set:Lamp(12, Color3.fromRGB(170, 190, 255), 0) } -- in the dark: candle light along one side of his face, the night's along the other
	r.rose = set:Piece("Rose", { Far = true, Scale = 1.7 })
	r.glass = set:Board(set:Picture("RoseGlass", Vector2.new(459, 459), 1.2), true)
	r.cast, r.castOn = set:Picture("RoseGlass", Vector2.new(60, 60), 0.9) -- its light on the ground
	r.plain = set:Piece("Plain", { World = "Stage", Color = Color3.fromRGB(206, 178, 172) })
	r.core = set:Piece("Core", { World = "Stage", Color = Color3.fromRGB(214, 186, 176), Shadow = true })
	r.paving = set:Piece("Paving", { World = "Floors", Color = Color3.fromRGB(240, 214, 204) })
	r.near = { set:Piece("FeatherShort", { Scale = 0.05 }), set:Piece("FeatherShort", { Scale = 0.07 }), set:Piece("FeatherLong", { Scale = 0.03 }) }
	r.hand = set:Piece("FeatherShort", { Scale = 0.0135 })

	local R = FXKit.recipe
	set:Burst("Feathers", { -- the cloud comes apart as down
		{ n = 46, spec = { tex = T.feather, life = NumberRange.new(2.6, 4.6), size = FXKit.seq({ 1.6, 2.6, 2.4 }), alpha = FXKit.fade(0, 0.05, 0.3), speed = NumberRange.new(22, 58), drag = 2.6,
			spin = NumberRange.new(-120, 120), accel = V(0, -5, 0), light = 0.35, influence = 0.2 } },
		{ n = 12, spec = { tex = T.dust, life = NumberRange.new(1.2, 2.2), size = FXKit.seq({ 5, 12, 16 }), alpha = FXKit.fade(0.68, 0.06, 0.6), speed = NumberRange.new(22, 50), drag = 3, light = 0.2 } },
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.3), size = FXKit.seq({ 8, 30, 10 }), alpha = FXKit.fade(0.05, 0.1, 0.6), color = FXKit.hot(Color3.fromRGB(255, 232, 170)) } },
	})
	set:Burst("Shed", { -- a toll shakes a few loose
		{ n = 9, spec = { tex = T.feather, life = NumberRange.new(2.4, 3.8), size = FXKit.seq({ 0.9, 1.7, 1.6 }), alpha = FXKit.fade(0.05, 0.06, 0.3), speed = NumberRange.new(8, 20), drag = 2.4,
			spin = NumberRange.new(-90, 90), accel = V(0, -4, 0), light = 0.5 } },
		{ n = 16, spec = { tex = T.star4, life = NumberRange.new(0.9, 1.9), size = FXKit.seq({ 0.2, 1.5, 0 }), alpha = FXKit.fade(0, 0.08, 0.5), speed = NumberRange.new(14, 46), drag = 1.6, spin = NumberRange.new(-90, 90),
			color = FXKit.cs(Color3.fromRGB(255, 214, 130)) } },
	})
	set:Burst("Slam", { -- the wing tips strike the ground: down and dust thrown inward
		{ n = 24, spec = { tex = T.smoke, book = "once", life = NumberRange.new(0.7, 1.2), size = FXKit.seq({ 12, 28, 36 }), alpha = FXKit.fade(0.45, 0.05, 0.4), speed = NumberRange.new(30, 70), drag = 3,
			spread = Vector2.new(85, 85), color = FXKit.cs(Color3.fromRGB(226, 226, 244)), light = 0, influence = 1 } }, -- lit by the scene only: it goes dark with it
		{ n = 22, spec = { tex = T.feather, life = NumberRange.new(1.6, 2.8), size = FXKit.seq({ 2, 4, 4 }), alpha = FXKit.fade(0, 0.05, 0.4), speed = NumberRange.new(30, 90), drag = 2.4, accel = V(0, -9, 0),
			spin = NumberRange.new(-160, 160), light = 0.3, influence = 0.4 } },
	})
	set:Burst("Land", R.impact(9, 0.8))
	r.fall = set:Stream("Fall", V(96, 26, 84), { tex = T.feather, life = NumberRange.new(7, 11), size = FXKit.seq({ 0.7, 1.3, 1.3, 1.1 }), alpha = FXKit.fade(0.05, 0.1, 0.15), speed = NumberRange.new(1, 3),
		dir = Enum.NormalId.Bottom, spread = Vector2.new(30, 30), accel = V(0.4, -1.1, 0), spin = NumberRange.new(-50, 50), light = 0.4, influence = 0.35,
		shape = Enum.ParticleEmitterShape.Box })
	r.motes = set:Stream("Motes", V(60, 26, 50), { tex = T.glow, life = NumberRange.new(2.5, 4.5), size = FXKit.seq({ 0, 0.32, 0 }), alpha = FXKit.fade(0.2, 0.2, 0.4), speed = NumberRange.new(0.3, 1.2),
		color = FXKit.cs(Color3.fromRGB(255, 232, 176)), accel = V(0, 0.5, 0), shape = Enum.ParticleEmitterShape.Box })
	r.tint = Kit.Tint(env)
	Kit.Preload(env, { "Dawn" }, { "RoseGlass", "RimSacred" })
	set:Edge("Sacred")
end

local WARM = Color3.fromRGB(255, 226, 160)
local DIM = { Color3.fromRGB(9, 10, 22), Color3.fromRGB(20, 20, 42) } -- every other feather a tone lighter: the dark is still a wall of feathers, not a black sheet
local LAMPLIT = Color3.fromRGB(180, 164, 130) -- a feather a toll runs through; neon comes out brighter and far more saturated than its colour, so this pale tone is what gives candle gold and not orange wood
local SHADE = Color3.fromRGB(44, 44, 66) -- the feathers on the film's bars in the dark
-- inside the shut wings, between the tolls and in one
local DARK = { Brightness = 0.15, Ambient = Color3.fromRGB(32, 32, 50), OutdoorAmbient = Color3.fromRGB(36, 37, 58), ExposureCompensation = -0.2 }
local GLIMMER = { Brightness = 0.2, Ambient = Color3.fromRGB(112, 98, 84), OutdoorAmbient = Color3.fromRGB(130, 114, 94), ExposureCompensation = 0 } -- DARK, with a candle in it
local LIT = { Brightness = 1, Ambient = Color3.fromRGB(164, 146, 114), OutdoorAmbient = Color3.fromRGB(204, 182, 144), ExposureCompensation = 0 }

function World.Film(env: any, short: boolean)
	local A, P, C = env.Marks.Avatar, env.Marks.Pet, env.Marks.Cloud + V(0, UP, 0)
	local set, r = env.Rare.set, env.Rare
	local toPet = (V(P.X, 0, P.Z) - V(A.X, 0, A.Z)).Unit
	local two, twoLook = Kit.Two(env, 5, -4.2, 32, Kit.Room(env))
	-- the lens comes down to the pet the way a feather does: from side to side, each swing smaller and lower than the one before
	local hero, heroLook = Kit.Track(env, function(): number
		return r.w
	end, 28, AT.two, function(w: number): (number, number, number)
		local u = math.clamp((w - AT.hero) / 2.4, 0, 1)
		local left = (1 - u) ^ 1.5
		return 7 + 27 * left * math.cos(u * 7), -4 + 17 * left, 0.46 - 0.09 * left
	end)
	local dark0, darkLook = Kit.Face(env, V(4.2, -1.1, -7), 75, 0.55, V(0, 0.1, 0))
	local dark1 = Kit.Face(env, V(4.2, -1.2, -6.2), 75, 0.62)
	local face0, faceLook = Kit.Face(env, V(6.8, -1.1, 4.6), 75, 0.5, V(0.45, 0.1, -0.3))
	local face1 = Kit.Face(env, V(6.2, -1.2, 5), 75, 0.6)
	r.behind = { hero = Kit.Behind(env, (Kit.Hero(env, 7, -4, 28, 0.46))), two = Kit.Behind(env, two) }
	r.far = (two - P).Magnitude
	local x = env.Either(1, -1)
	return PLAN:Film(env, short, {
		Cards = "hero",
		Faces = true,
		Bed = "BedTemple",
		Music = { "CueWonder", "open", 1.25 },
		Shots = {
			rise = { Cam = { V(72, 9, 236), V(22, 30, 286) }, Look = { V(-20, 70, -300), V(0, 178, -400) }, Mm = { 20, 22 }, Hand = 0.15, Soft = 0.1 },
			fold = { Cam = { A + V(4, 2.2, 20), A + V(1.5, 3, 16) }, Look = { V(-60, 66, -150), V(20, 44, -110) }, Mm = 18, Hand = 0.4, Roll = { 0, -4 } },
			shut = { Cam = { V(0, 370, 41), V(0, 298, 33) }, Look = V(0, 0, 0), Mm = 25, Roll = { -6, 14 } },
			dark = { Cam = { dark0, dark1 }, Look = darkLook, Mm = 75, Soft = 0.6, Hand = 0.12 },
			toll = { Cam = if x > 0 then { V(-26, 5, 112), V(-10, 4, 42) } else { V(-34, 4, 96), V(1, 4, 43) }, Look = { V(0, 58, -26), V(0, 27, -26) }, Mm = 18, Hand = 0.12 },
			open = { Cam = { A + V(4.5, 2.2, 17), A + V(7, 4.4, 34) }, Look = { V(2, 14, -60), V(0, 76, -260) }, Mm = { 21, 19 }, Hand = 0.1 },
			face = { Cam = { face0, face1 }, Look = faceLook, Mm = 75, Soft = 0.7, Hand = 0.12 },
			hero = { Cam = hero, Look = heroLook, Mm = 28, Roll = { -6, 0 }, Hand = 0.08, Ease = "InOut" },
			two = { Cam = { two + V(-2.5, 0.4, 0), two }, Look = twoLook, Mm = 32, Hand = 0.06, Ease = "Out" },
		},
		Slow = { { "open", 0.75, Speed = 0.26, For = 1.3, In = 0.15, Out = 0.1 } },
		Cues = {
			{ "rise", 0, Act = { "bellUp", 0.6 }, Gaze = V(-40, 120, -300), Light = { { Brightness = 1.4, Ambient = Color3.fromRGB(92, 98, 138), OutdoorAmbient = Color3.fromRGB(122, 130, 180), AtmosphereDensity = 0.12 }, 1.6 },
				Sfx = "ChoirSwell" },
			{ "rise", 0.1, Do = function()
				env.AvatarAt(CFrame.lookAt(A, A + V(0.1, 0, -1)))
			end },
			{ "rise", 0.35, Sfx = "WingUnfurl", Opts = { Volume = 1.2, Speed = 0.6 }, Shake = { 0.5, 2 } },
			{ "rise", 1.6, Sfx = "WhooshLow" },
			{ "fold", 0, Act = { "bellTurn", 0.3 }, Sfx = "WhooshBig", Shake = { 0.8, 1.6 }, Gaze = false, Do = function()
				env.Face("awe")
				env.AvatarAt(CFrame.lookAt(A, A + V(1, 0, -0.3)))
			end },
			{ "fold", 0.7, Sfx = "FeatherFlutter" },
			{ "fold", 0.4, Light = { { Brightness = 0.7, Ambient = Color3.fromRGB(58, 62, 92), OutdoorAmbient = Color3.fromRGB(76, 82, 122) }, 1.9 } },
			{ "shut", 0.1, Sfx = "WhooshBy" },
			{ "shut", 0.72, Sfx = "WingSlam", Shake = { 2.4, 0.7 } },
			{ "shut", 0.72, Only = "Whole", Loose = true, Do = function() -- the short film cuts to the opening at once: the dust would hang in that dark
				local ring = {}
				for i = 0, 7 do
					local a = i * math.pi / 4
					ring[i + 1] = CFrame.lookAt(V(math.cos(a) * 124, 4, math.sin(a) * 124), V(0, 30, 0)) * CFrame.Angles(-math.pi / 2, 0, 0)
				end
				set:FireAll("Slam", ring, nil, 0.35)
			end },
			{ "shut", 0.72, Sfx = "HitSub", Gap = true },
			{ "shut", 0.72, Light = { DARK, 0.12 } },
			{ "dark", 0, Do = function()
				env.Plain.Show(false)
				r.white = true
			end },
			{ "dark", 0, Ahead = 0.4, Act = { "bellHush", 0.35 }, Gaze = V(4, 60, -30) }, -- (his hands are folded before the cut)
			{ "dark", 0.05, Sfx = "Hush", Opts = { For = 1.3, To = 0.04 } }, -- the held breath, until the first toll
			{ "dark", 0, Ahead = 0.1, Light = { GLIMMER, 0.2 } }, -- the glimmer that runs round the wall passes over his face (a lamp beside him never showed here)
			{ "dark", 0.25, Sfx = "FeatherFlutter", Opts = { Volume = 0.5 } },
			{ "dark", 0.9, Light = { DARK, 0.2 } },
			{ "toll", 0, Act = { "bellSwing", 0.4 }, Gaze = false }, -- he swings with it, as stiff as the clapper
			{ "toll", 0.15, Sfx = "BellToll", Shake = { 0.7, 0.6 }, Opts = { Speed = 0.82 }, Loose = true, Do = function()
				set:Fire("Shed", C)
				env.Cloud.Knock(0.35, 0.5)
			end },
			{ "toll", 0.95, Sfx = "BellToll", Shake = { 0.8, 0.6 }, Opts = { Speed = 0.82 }, Loose = true, Do = function()
				set:Fire("Shed", C, nil, 1.4)
				env.Cloud.Knock(0.5, 0.7)
			end },
			{ "toll", 1.75, Sfx = "BellToll", Shake = { 1, 0.7 }, Opts = { Speed = 0.82 }, Loose = true, Do = function()
				set:Fire("Shed", C, nil, 1.8)
				env.Cloud.Knock(0.8, 1)
			end },
			{ "toll", 0.12, Light = { LIT, 0.07 } }, -- the metal flashes with the stroke and goes dark again (Reduced Motion: it lights up once and stays)
			{ "toll", 0.24, Light = { if env.Calm then LIT else DARK, 0.6 } },
			{ "toll", 0.92, Light = { LIT, 0.07 } },
			{ "toll", 1.04, Light = { if env.Calm then LIT else DARK, 0.6 } },
			{ "toll", 1.72, Light = { LIT, 0.07 } },
			{ "toll", 1.84, Light = { if env.Calm then LIT else DARK, 0.6 } },
			{ "toll", 0.9, Sfx = "RiserLong", Land = { "open", 1.22 } },
			{ "open", 0, Sky = "Dawn" }, -- not before: the morning would shine in between the feet of the shut feathers
			{ "open", 0, Sfx = "BellToll", Only = "Short" },
			{ "open", 0, Act = { "bellBud", 0.01 }, Gaze = false, Do = function()
				env.Wings("fold", true)
				env.AvatarAt(CFrame.lookAt(A, A + V(0.5, 0, -1))) -- to the light
			end },
			{ "open", 0.1, Sfx = "WingUnfurl" },
			{ "open", 0.1, Light = { { Brightness = 1.55, Ambient = Color3.fromRGB(120, 112, 128), OutdoorAmbient = Color3.fromRGB(154, 144, 164), ExposureCompensation = 0, AtmosphereDensity = 0.08 }, 1.1 } },
			{ "open", 0.5, Do = function()
				env.PetShow(true)
				env.PetAir(true)
				env.PetBlack(true, WARM)
				env.PetPose("perk", 3)
				env.Cloud.Hide()
			end },
			-- the storm cloud comes apart as down, and what it held hangs as a shadow in the first light
			{ "open", 0.5, Loose = true, Flash = { WARM, 0.3 }, Sfx = "HitMagic", Opts = { Volume = 0.5, Speed = 1.25 }, Shake = { 0.7, 0.4 }, Do = function()
				env.Cloud.Pop(2)
				set:Fire("Feathers", C)
			end },
			{ "open", 1.25, Act = { "bellOpen", 0.2 }, Do = function()
				env.Wings("open")
				env.PetBlack(false)
			end },
			{ "open", 1.22, Loose = true, Flash = { Color3.fromRGB(255, 236, 196), 0.42 }, Sfx = "HitBoom", Gap = true, Shake = { 2, 0.8 }, Do = function()
				set:Fire("Feathers", C)
			end },
			{ "open", 1.22, Sfx = "ChoirHit" },
			{ "open", 1.95, Do = function()
				env.PetAir(false)
			end },
			{ "open", 1.95, Loose = true, Sfx = "HitMagic", Do = function()
				set:Fire("Land", CFrame.new(P), Color3.fromRGB(255, 240, 206))
			end },
			{ "face", 0, Act = { Kit.Catch, 0.6 }, Gaze = function()
				return r.palm or Kit.PetMid(env)
			end, Sfx = "FeatherFlutter", Do = function()
				set:Clear() -- one feather only, and none that whitens the lens
				env.Wings("fold", true)
				env.AvatarAt(CFrame.lookAt(A, A + (toPet + V(0, 0, 1.4)).Unit))
			end },
			{ "hero", 0, Sfx = "WhooshLow" },
			{ "hero", 0, Loose = true, Do = function()
				set:Clear() -- what still falls from the opening would drift between the lens and the two
				r.fall.Emitter:Emit(math.floor(18 * FXKit.DeviceScale))
			end },
			{ "hero", 0, Do = function()
				env.AvatarAt(CFrame.lookAt(A, A + (toPet + V(0, 0, 0.5)).Unit))
			end },
			{ "hero", 0.9, Sfx = "PetJoy" },
			{ "two", 0, Sfx = "FeatherFlutter" },
		},
	})
end

function World.Step(env: any, film: any, dt: number)
	local r = env.Rare
	local set = r.set
	local w, shot = PLAN:Now(film, env.Short, dt)
	r.w = w
	set:Clock(film.Speed)

	-- the storm gives way to the wings; the cloud rises toward the bell
	if not r.white then
		env.Set.Open(0.7 * Kit.smooth(w, 0, 1.5), Color3.fromRGB(255, 222, 196)) -- the roof of cloud is gone before the wings reach up there
	end
	Kit.Raise(env, UP * Kit.smooth(w, AT.toll, AT.toll + 1.6))
	r.tint.Saturation = if w >= AT.dark and w < SNAP then -0.35 else 0 -- by lamplight the gold quills glow orange, and white wings must stay white wings

	-- the wings: piece by piece from the shoulder out, each at its own, later second
	local far = if w < AT.shut then Kit.smooth(w, AT.fold, AT.shut + 0.4) else 1 - Kit.smooth(w, AT.open + 0.4, SNAP + 0.9)
	local baseZ = Kit.lerp(if w < AT.open then -300 else -430, -RING, far)
	local floor = Kit.lerp(14, 0.6, far) -- no tip hangs lower than this: over the island's rim, and shut just off the flat ground
	-- only while it is a wall in the dark it stands on the ground without a chink: the round tips let the storm's sky shine in between them
	local sunk = 12 * Kit.smooth(w, SLAM - 0.3, SLAM) * (1 - Kit.smooth(w, AT.open + 0.1, AT.open + 0.6))
	-- for the last two pictures wings and window stand behind the pet as that lens sees it, the wings smaller, so that all of them is seen over
	-- the card and none of it in the ground
	local stage: CFrame? = r.behind[shot]
	local hold = stage or CFrame.identity
	local alive = if env.Calm then 0.35 else 1
	local x, y, z, th = 6, SHOULDER, 0, 0
	for _, a in r.arm do
		local v = a.v
		local c = shutAt(w, v)
		local shut = math.clamp(c, 0, 1)
		local t = w - LATE * v
		local woken = if w < AT.open then awake(t) else 1
		local lift = if w < AT.open then 16 * (Kit.smooth(t, AT.fold - 0.35, AT.fold + 0.2) - Kit.smooth(t, AT.fold + 0.2, AT.fold + 0.9)) else 0 -- they reach up before they come down
		a.ph = 1.8 * w - 2.1 * v -- the slow beat runs out along the arm and grows
		local up = math.rad((Kit.lerp(a.asleep, a.high, woken) + alive * ((8 + 20 * v) * math.sin(a.ph) * math.min(woken, 1) + lift)) * (1 - c))
		a.x, a.y, a.z, a.th, a.c = x, y, z, th, shut
		local ds = Kit.lerp(OPEN, ARM, shut) / STEPS
		th += Kit.lerp(if v > 0.3 then 0.0011 else -0.0007, 1 / RING, c) * ds + (1 - shut) * alive * 0.012 * v * math.cos(a.ph)
		x += math.cos(up) * math.cos(th) * ds
		z += math.cos(up) * math.sin(th) * ds
		y += math.sin(up) * ds
	end
	if w > AT.fold and w < AT.dark then -- a stone in their way is gone before they touch it: none ever stands in a feather
		for _, q in r.way do
			local near = math.huge
			for j = 1, STEPS + 1, 3 do
				near = math.min(near, (V(r.arm[j].x, 0, r.arm[j].z + baseZ) - V(q.x, 0, q.z)).Magnitude)
			end
			q.gone = math.max(q.gone, 1 - Kit.smooth(near, 30, 50))
			q.part.Transparency = q.gone
		end
	end
	local size = if stage then 0.36 else 1
	for _, row in r.rows do
		local s = row.spec
		for _, f in row.list do
			local v, arm = f.u, r.arm[f.j]
			local a, free = arm.th, 1 - arm.c
			local fan = if w < AT.open then math.clamp(awake(w - LATE * v - 0.2), 0, 1.1) else 1 -- the feathers spread after the arm
			local phi = math.rad((Kit.lerp(5 + 9 * v, 4 + s.fan * v ^ 1.7, fan) + alive * (4 + 13 * v) * math.sin(arm.ph - 1) * math.min(fan, 1)) * free)
			local ct, st = math.cos(a), math.sin(a)
			local cp, sp = math.cos(phi), math.sin(phi)
			local small = if s.long == 69 then 8 else 0
			local high = Kit.lerp(arm.y + small, if s.roof then 162 else f.long + 0.6, arm.c)
			high = math.max(high, f.long * math.max(cp, 0) + f.wide * math.abs(sp) + floor) - (if s.roof then 0 else sunk)
			-- right = along the arm, up = the way the quill points, back = the face, toward the scene
			local right, upv, back = V(ct * cp, sp, st * cp), V(-ct * sp, cp, -st * sp), V(-st, 0, ct)
			local pos = V(arm.x, high, arm.z + baseZ) + back * (f.depth + (1 - math.min(fan, 1)) * 1.6 * f.i) -- folded they lie one on the other
			if stage then
				pos = V(52 + size * pos.X, 15 + size * pos.Y, -430 + size * (pos.Z - baseZ))
			end
			if not s.roof then
				set:Size(f.L, size)
				set:Size(f.R, size)
			end
			local lay = if s.roof then math.rad(-84) * Kit.smooth(w, AT.shut - 0.3, SLAM) * Kit.smooth(arm.c, 0.45, 1) else 0
			local turn = CFrame.Angles(lay, math.rad(9), 0)
			-- seen from above they close like the leaves of a lens, each lying on the next and past the middle (2026-12-29: all to one point they were a
			-- ring of planks with gaps); the storm's sky shone in between them where the bell hangs
			local iris = if s.roof then Kit.smooth(arm.c, 0.45, 1) else 0
			local sweep, up3 = CFrame.Angles(0, 0.34 * iris, 0), V(0, 3.4 * (f.i % 3) * iris, 0)
			if s.roof then
				local long = V(1 + 0.35 * iris, 1 + 0.62 * iris, 1) * size
				set:Size(f.L, long)
				set:Size(f.R, long)
			end
			set:Put(f.R, hold * CFrame.new(pos + up3) * sweep * CFrame.fromMatrix(Vector3.zero, right, upv, back) * turn)
			set:Put(f.L, hold * CFrame.new(V(-pos.X, pos.Y, pos.Z) + up3 * 1.2 + V(0, 1.7 * iris, 0)) * sweep * CFrame.fromMatrix(Vector3.zero, V(right.X, -right.Y, -right.Z), V(-upv.X, upv.Y, upv.Z), V(-back.X, back.Y, back.Z)) * CFrame.Angles(lay, math.rad(-9), 0))
			-- in the dark the feathers carry the tolls as light, from behind the bell round to the front
			local glow = 0
			if w >= AT.dark and w < SNAP then
				for _, t in TOLLS do
					local d = w - t - v * 0.42 - (if s.roof then 0.12 else 0)
					if d > 0 then
						glow = math.max(glow, math.exp(-d * (if env.Calm then 0.15 else 2.5)))
					end
				end
				glow = (if w < AT.toll then 0.27 else 0.23) + glow * (if s.roof then 0.45 else 0.74) -- more than this and the feathers burn out to one white sheet
				if w < AT.toll then -- before the first toll a faint light already runs round the wall behind him
					glow += 0.34 * math.max(0, 1 - math.abs((w - AT.dark) * 1.5 - v - 0.1) / 0.5)
				end
				glow = math.max(glow, 0.62 * Kit.smooth(w, AT.open + 0.1 + v * 0.5, AT.open + 0.8 + v * 0.5))
			end
			if math.abs(glow - f.glow) > 0.015 then
				for _, p in { f.L.Part, f.R.Part } do
					local lit = glow > 0
					if lit ~= (f.glow > 0) then
						p.Material = if lit then Enum.Material.Neon else Enum.Material.SmoothPlastic
					end
					p.Color = if lit then DIM[f.dim]:Lerp(LAMPLIT, math.min(glow, 1)) else Color3.new(1, 1, 1)
				end
				f.glow = glow
			end
		end
	end

	local lid = w >= AT.dark and w < AT.open + 0.05
	if r.lidded ~= lid then
		r.lidded = lid
		r.lid.CFrame = env.Space * CFrame.new(0, if lid then 171 else 7000, 0)
	end
	for i, l in r.edge do
		l.Light.Brightness = if shot == "dark" then (if i == 1 then 3.4 else 2.2) * Kit.smooth(w, AT.dark - 0.05, AT.dark + 0.15) else 0
		set:Put(l, CFrame.new(Kit.Head(env, 0.9) + (if i == 1 then V(3, 1.4, -0.9) else V(-3, 0.8, -0.4))))
	end

	-- the bell hangs in the dark over the cloud and swings into each toll
	if w >= AT.dark and w < SNAP then
		local swing, lag, ring = 0, 0, 0
		for _, t in TOLLS do
			if w > t then
				ring = math.exp(-(w - t) * 4)
			end
			local d = w - t + 0.40
			if d > 0 then
				swing = math.sin(d * 3.9) * 17 * math.exp(-math.max(0, d - 0.8) * 0.5)
				lag = math.sin(d * 3.9 - 0.7) * 26
			end
		end
		local lift = Kit.into(w, AT.open, SNAP, 2) * 190
		local hang = CFrame.new(3, 196 + lift, -26)
		set:Put(r.bell, hang * CFrame.Angles(0, 0, math.rad(swing)))
		set:Put(r.clapper, hang * CFrame.Angles(0, 0, math.rad(lag)))
		set:Put(r.lamp, hang * CFrame.new(0, -118, 0))
		r.lamp.Light.Brightness = 7 * ring
	else
		r.lamp.Light.Brightness = 0
		set:Hide(r.bell)
		set:Hide(r.clapper)
	end

	-- the morning behind: the rose window turns slowly in the gap between the two arms
	if r.white then
		set:Put(r.plain, CFrame.new())
		set:Put(r.core, CFrame.new())
		set:Put(r.paving, CFrame.new())
		local rise = Kit.lerp(-60, 0, Kit.out(w, AT.open, SNAP + 0.8, 2))
		local cf = (if stage then stage * CFrame.new(0, 172, -640) else CFrame.new(0, 332 + rise, -620)) * CFrame.Angles(0, 0, w * 0.05)
		set:Put(r.rose, cf)
		set:Put(r.glass, cf * CFrame.new(0, 0, -4) * CFrame.Angles(0, math.pi, 0))
		if stage then -- the window's colours lie on the ground before the two and turn with it
			set:Lay(r.cast, stage * V(0, 0, 0.35 * r.far), 1.9 * r.far, w * 0.05)
			r.castOn[1].ImageTransparency = 1 - 0.55 * Kit.smooth(w, AT.hero - 0.4, AT.hero + 0.5)
		end
	end

	-- feathers close to the lens, falling through the first pictures
	local fall = { V(58, 26, 226), V(40, 32, 250), V(70, 24, 214) }
	for i, p in r.near do
		if shot == "rise" then
			set:Put(p, CFrame.new(fall[i] + V(math.sin(w * 1.6 + i * 2) * 2.4, -w * 4.6 + i, 0)) * CFrame.Angles(w * 0.9 + i, w * 0.7, math.sin(w * 1.8 + i) * 0.9))
		else
			set:Hide(p)
		end
	end
	-- the one that comes down into the player's far hand: the near one would hide the face that watches it
	if shot == "face" or shot == "hero" then
		local g = Kit.smooth(w, AT.face, AT.face + 0.95)
		-- it rocks down beside the face, never over it, and stands in the palm (a glowing one burned to a white blot)
		r.palm = Kit.Hand(env, true) + V(math.sin(w * 6) * 0.9 * (1 - g), 0.2 + 3 * (1 - g), 0)
		set:Put(r.hand, CFrame.new(r.palm) * CFrame.Angles(0, 0.5 + 2.4 * (1 - g), 0) * CFrame.Angles(0, 0, math.pi - 0.3 + math.cos(w * 6) * 0.7 * (1 - g)))
	else
		set:Hide(r.hand)
	end

	-- the pet comes down out of the cloud on the light and stands
	if w >= AT.open + 0.5 or shot == "two" then
		local C, P = env.Marks.Cloud + V(0, UP, 0), env.Marks.Pet
		local d = Kit.smooth(w, AT.open + 0.7, AT.open + 1.95)
		local from = C - V(0, env.PetSize.Y * 0.5, 0)
		local pos = from:Lerp(P, d) + V(0, math.sin(d * math.pi) * 3, 0)
		env.PetAt(CFrame.lookAt(pos, pos + V(Kit.lerp(0, -0.35, d), 0, 1)))
	end
	set:Put(r.fall, CFrame.new(0, if w > SNAP then 15 else 60, if stage then -54 else 0)) -- after the opening they are born all round the two, not over the picture; behind them for the last two pictures, else one hides a face
	set:Put(r.motes, CFrame.new(0, 12, 0))
	set:Rate(r.fall, if shot == "face" then 0 elseif w > SNAP then 20 elseif w < AT.fold then 6 elseif w > AT.toll then 5 else 0)
	set:Rate(r.motes, if w > AT.dark then 16 else 0)
	-- the film's black bars are wings too: they spread with the great ones, close over the picture with them, dark but for the
	-- bell's light, and are flung open again
	local toll = 0
	for _, t in TOLLS do
		toll = math.max(toll, if w < t then 0 else math.exp((t - w) * 2.6))
	end
	local shut = Kit.into(w, SLAM - 0.4, SLAM, 2.4) * (1 - Kit.out(w, SNAP - 0.1, SNAP + 0.35))
	local tint = Color3.new(1, 1, 1):Lerp(SHADE:Lerp(WARM, 0.9 * toll), Kit.smooth(w, SLAM - 0.3, SLAM + 0.1) * (1 - Kit.smooth(w, AT.open + 0.2, SNAP - 0.35)))
	set:Grow(Kit.back(w, AT.rise + 0.35, AT.rise + 1.3) * (0.92 + 0.05 * math.sin(w * 2.1) + 0.03 * math.sin(w * 3.7)) + 1.1 * shut, 0.05 * math.sin(w * 0.8), tint)
	set.Reach = if w >= SNAP then 480 else 760 -- until then the bell hangs in front of the feathers
	set:Flush(film)
end

function World.Clean(env: any)
	Kit.Clean(env)
	env.Rare = nil
end

return World
