--!strict
-- Divine: the sun's chariot. The sun itself comes down through the storm and stops behind the plain; four horses with manes of
-- fire gallop out of it, split round the player, and the two wheels of the chariot, 200 studs tall and burning, roll past the
-- lens on both sides. From above they are seen to draw a sun on the plain with their tracks. Its light burns the storm cloud
-- away, and the pet stands before the rising half of it with the wheels at its sides. It is a sun of bands from pale to deep gold, half
-- behind the horizon, with straight rays (2026-12-27: a whole ball with a pale middle and curled plumes looked like an eye).
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new

local PLAN = Kit.Plan({
	{ "fall", 3.0 },
	{ "horses", 2.3 },
	{ "wheels", 2.1, 1.3 },
	{ "shield", 1.1 },
	{ "sigil", 2.1 },
	{ "breath", 0.8 },
	{ "burn", 2.1, 2.0 },
	{ "hero", 2.7, 2.6 },
	{ "two", 3.3, 2.8 },
})
local AT = PLAN.At
local LAND = AT.fall + 2.05 -- the sun reaches the edge of the world
local PASS = AT.wheels + 0.95 -- the wheels are level with the player
local SNAP = AT.burn + 1.15
local SUN, DISC = V(0, 40, -1120), 410 -- its middle lies on the horizon; its radius
local SKY = CFrame.Angles(math.rad(-17), 0, 0) -- the sky picture has a sun of its own, 25 degrees up: turned down it stands behind this one, and its painted rays come out of it
local TRACK = 138 -- the ring the team runs round the plain
local AXLE = 46 -- how far each wheel is from that line: the ruts in the picture "SunSign" lie there
local SIGN = 500 -- studs across that picture

local GOLD, FIRE, WHITE = Color3.fromRGB(255, 206, 96), Color3.fromRGB(255, 122, 40), Color3.fromRGB(255, 246, 214)
local EMBER = Color3.fromRGB(120, 34, 12)
-- the sun's own colours: pale, for neon comes out about three times as bright and far more saturated than its colour
local TOP, FOOT = Color3.fromRGB(150, 134, 84), Color3.fromRGB(148, 80, 48)
-- its two crowns of rays, tongues of fire in steps from pale to red (the pieces RayA and RayB; until 2026-12-29 bare boxes, like coloured
-- paper): how far behind the disc, how fast they turn, how large
local CROWNS = { { Piece = "RayA", Back = 40, Turn = -0.05, Scale = 1.3 }, { Piece = "RayB", Back = 74, Turn = 0.035, Scale = 1.45 } }
local EARTH = Color3.fromRGB(218, 137, 82) -- the ground under the sun
local DAY = { Brightness = 1.6, Ambient = Color3.fromRGB(132, 84, 74), OutdoorAmbient = Color3.fromRGB(168, 110, 86), AtmosphereDensity = 0.1 }
local DUSK = { Brightness = 0.7, Ambient = Color3.fromRGB(88, 44, 46), OutdoorAmbient = Color3.fromRGB(112, 58, 52), AtmosphereDensity = 0.03 } -- seen from above, so that the burning sign outshines the plain
-- how fast the fire runs along the film's bars: strips a second, from which second on
local RIDE = { { 0, 0.12 }, { AT.wheels, 0.5 }, { AT.shield, 0.12 } }

-- his moves in this world: he sinks down with the sun, stands thin as a reed while the horses pass, is spun like a top by the wheels, flaps
-- his jacket for air, takes the reins and hauls them in, and calms the team down (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.reinUp = { Waist = K(28), Neck = K(24), LArm = K(-26, 0, -26), RArm = K(-26, 0, 26), LElbow = K(10), RElbow = K(10), LLeg = K(-4, 0, -6), RLeg = K(-4, 0, 6) }
BodyPose.POSES.reinLow = { RootDrop = V(0.58), Waist = K(-14), Neck = K(6), LArm = K(56, 0, -14), RArm = K(56, 0, 14), LElbow = K(50), RElbow = K(50), LLeg = K(104, 0, -18), RLeg = K(104, 0, 18), LKnee = K(-126), RKnee = K(-126) }
BodyPose.POSES.reinReed = { RootDrop = V(-0.1), Waist = K(8), Neck = K(6), LArm = K(-3, 0, 5), RArm = K(-3, 0, -5), LLeg = K(0, 0, 3), RLeg = K(0, 0, -3) }
BodyPose.POSES.reinSpin = { Waist = K(8), Neck = K(14), LArm = K(0, 0, -94), RArm = K(0, 0, 94), LLeg = K(0, 0, 3), RLeg = K(54, 0, 4), RKnee = K(-96) }
BodyPose.POSES.reinReel = { RootDrop = V(-0.15), Root = K(0, 0, 13), Waist = K(-14, 0, 14), Neck = K(4, 0, 16), LArm = K(24, 0, -76), RArm = K(10, 0, 40), LElbow = K(24), RElbow = K(24), LLeg = K(14, 0, -28), RLeg = K(20, 0, 14), LKnee = K(-24), RKnee = K(-46) }
BodyPose.POSES.reinFan = { Waist = K(12), Neck = K(16, 0, 14), LArm = K(20, 0, -26), RArm = K(20, 0, 26), LElbow = K(104, 0, 34), RElbow = K(104, 0, -34), LLeg = K(-4, 0, -9), RLeg = K(-4, 0, 9) }
BodyPose.POSES.reinDare = { Waist = K(-18, 6), Neck = K(24, 0, 7), LArm = K(-24, 0, -26), RArm = K(-24, 0, 26), LElbow = K(24), RElbow = K(24), LLeg = K(6, 0, -6), RLeg = K(6, 0, 6), LKnee = K(-10), RKnee = K(-10) }
BodyPose.POSES.reinTake = { Waist = K(-24), Neck = K(12), LArm = K(84, 0, 8), RArm = K(84, 0, -8), LElbow = K(8), RElbow = K(8), LLeg = K(-22, 0, -5), RLeg = K(36, 0, 6), LKnee = K(-14), RKnee = K(-42) }
BodyPose.POSES.reinHaul = { Root = K(26), RootDrop = V(0.12), Waist = K(12), Neck = K(-14), LArm = K(28, 0, 6), RArm = K(28, 0, -6), LElbow = K(78), RElbow = K(78), LLeg = K(16, 0, -8), RLeg = K(40, 0, 8), LKnee = K(-46), RKnee = K(-8) }
BodyPose.POSES.reinEasy = { RootDrop = V(-0.07), Waist = K(-6), Neck = K(18), LArm = K(80, 0, -42), RArm = K(80, 0, 42), LElbow = K(6), RElbow = K(6), LLeg = K(18, 0, -13), RLeg = K(18, 0, 13), LKnee = K(-30), RKnee = K(-30) }
BodyPose.REACTIONS.reinSink = { { "reinUp", 0.5, "out", Hold = 0.3 }, { "reinLow", 1.25 }, { "reinLow", 0.3, Hop = 0.9 }, { "reinLow", 0.3, Hop = 0.3 } }
BodyPose.REACTIONS.reinSway = { Loop = 1, { "reinReed", 0.2, Add = { Root = K(15), Neck = K(-9) } }, { "reinReed", 0.2, Add = { Root = K(-15), Neck = K(9) } } }
BodyPose.REACTIONS.reinTop = { Loop = 3, { "reinSpin", 0.1, "out" }, { "reinSpin", 0.85, Turn = 1080 }, { "reinReel", 0.2, "out" }, { "reinReel", 0.28, Add = { Root = K(0, 0, -26), Waist = K(0, 0, -28), Neck = K(0, 0, -32), LArm = K(-14, 0, 36), RArm = K(14, 0, 36), LLeg = K(6, 0, 14), RLeg = K(-6, 0, 14), LKnee = K(-22), RKnee = K(22) } } }
BodyPose.REACTIONS.reinHot = { Loop = 1, { "reinFan", 0.11, "out", Add = { LArm = K(0, 0, -40), RArm = K(0, 0, 40), LElbow = K(0, 0, 28), RElbow = K(0, 0, -28) } }, { "reinFan", 0.11 } }
BodyPose.REACTIONS.reinPull = { Loop = 2, { "reinHaul", 0.26, "out" }, { "reinHaul", 0.1, Add = { Waist = K(5), LElbow = K(10), RElbow = K(10) } }, { "reinHaul", 0.1 } }
BodyPose.REACTIONS.reinWhoa = { { "reinEasy", 0.2, "out" }, { "reinEasy", 0.22, Add = { RootDrop = V(0.05), LArm = K(-36), RArm = K(-36), Neck = K(6), LLeg = K(14), RLeg = K(14), LKnee = K(-22), RKnee = K(-22) } }, { "reinEasy", 0.2, "out" }, { "reinEasy", 0.3, Add = { RootDrop = V(0.05), LArm = K(-36), RArm = K(-36), Neck = K(6), LLeg = K(14), RLeg = K(14), LKnee = K(-22), RKnee = K(-22) } } } -- easy, easy: both hands calm the team down

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

function World.Prepare(env: any)
	local set = Kit.Set(env, "Divine")
	Kit.NoFar(env)
	local r: any = { set = set }
	env.Rare = r
	local function block(size: Vector3, color: Color3): any
		return set:MarkFar({ Part = set:Part("Sun", size, nil, { Material = Enum.Material.Neon, Color = color }), K = 1, Pivot = Vector3.zero, Size = size, Hidden = true }, true)
	end
	r.bands, r.rays = {}, {}
	local bands, rays = 15, if env.Phone then 12 else 18
	for i = 1, bands do
		local high = 2 * DISC / bands
		local y = (i - 0.5) * high - DISC
		local wide = 2 * math.sqrt(DISC * DISC - math.max(0, math.abs(y) - high / 2) ^ 2)
		r.bands[i] = { y = y, p = block(V(24 * math.floor(wide / 24), high, 60), FOOT:Lerp(TOP, i / bands)) }
	end
	for c, crown in CROWNS do
		for i = 1, rays do
			-- its root is behind the disc
			table.insert(r.rays, { c = c, a = 2 * math.pi * (i + 0.5 * (c - 1)) / rays, d = DISC - 34, i = i, p = set:Piece(crown.Piece, { Far = true, Scale = crown.Scale * (if i % 2 == 0 then 1 else 0.76) }) })
		end
	end
	r.wheels = {}
	for i = 1, 2 do
		r.wheels[i] = { w = set:Piece("Wheel", { Far = "Team", Shadow = true }), f = set:Piece("WheelFire", { Far = "Team", Color = Color3.fromRGB(150, 126, 106) }) }
	end
	r.car = set:Piece("Chariot", { Far = "Team", Scale = 1.25, Shadow = true })
	r.horses = {}
	for i, x in { -58, -20, 20, 58 } do
		local h = { x = x, ph = i * 1.7, body = set:Piece("Horse", { Far = "Team", Shadow = true }), fire = set:Piece("HorseFire", { Far = "Team", Color = Color3.fromRGB(150, 126, 106) }), legs = {} }
		for _, side in { -1, 1 } do
			table.insert(h.legs, { p = set:Piece("LegFront", { Far = "Team" }), at = V(side * 7, -4, 17), ph = side * 0.4, k = -1 })
			table.insert(h.legs, { p = set:Piece("LegHind", { Far = "Team" }), at = V(side * 7, -2, -21), ph = 0.6 + side * 0.4, k = 1 })
		end
		r.horses[i] = h
	end
	r.plain = set:Piece("Plain", { World = "Stage", Color = EARTH })
	r.core = set:Piece("Core", { World = "Stage", Color = EARTH, Shadow = true })
	r.paving = set:Piece("Paving", { World = "Floors", Color = Color3.fromRGB(248, 176, 116) })
	-- the dry ground round it: slabs with embers in the seams (from above the bare plain was one brown smear)
	r.crust = set:Piece("Crust", { World = "Floors", Color = EARTH:Lerp(Color3.fromRGB(255, 196, 140), 0.35) })
	r.seams = set:Piece("CrustGlow", { World = "Floors", Color = Color3.fromRGB(150, 130, 116) })
	-- the sun the team draws on the plain: one picture in two halves, each uncovered clockwise by a gradient that turns with the wheels
	local sign, signOn = set:Picture("SunSign", Vector2.new(SIGN, SIGN), 1.5)
	set:Lay(sign, Vector3.zero, SIGN, math.pi)
	r.sign, r.signUp = sign, 0.06
	r.signGui = signOn[1].Parent
	r.halves = {}
	for i = 1, 2 do
		local clip = Instance.new("Frame")
		clip.BackgroundTransparency, clip.ClipsDescendants = 1, true
		clip.Size, clip.Position = UDim2.fromScale(0.5, 1), UDim2.fromScale(if i == 1 then 0.5 else 0, 0)
		local im = if i == 1 then signOn[1] else r.halves[1].im:Clone()
		im.Size, im.Position = UDim2.fromScale(2, 1), UDim2.fromScale(if i == 1 then -1 else 0, 0)
		im.ImageTransparency = 1
		local wipe = Instance.new("UIGradient")
		wipe.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.499, 0), NumberSequenceKeypoint.new(0.501, 1), NumberSequenceKeypoint.new(1, 1) })
		r.halves[i] = { im = im, wipe = wipe }
		im.Parent = clip
		clip.Parent = r.signGui
	end
	for _, half in r.halves do
		half.wipe.Parent = half.im
	end

	set:Burst("Quake", { -- the sun sets down: the plain's edge throws up a wall of burning dust
		{ n = 30, spec = { tex = T.smoke, book = "once", life = NumberRange.new(1.8, 2.8), size = FXKit.seq({ 30, 74, 96 }), alpha = FXKit.fade(0.2, 0.05, 0.6), speed = NumberRange.new(40, 120), drag = 1.4,
			spread = Vector2.new(70, 25), color = FXKit.cs(Color3.fromRGB(255, 206, 120), Color3.fromRGB(214, 92, 44)), light = 0.4, influence = 0.3 } },
		{ n = 40, spec = { tex = T.ember, life = NumberRange.new(1.4, 2.6), size = FXKit.seq({ 5, 3, 0 }), alpha = FXKit.fade(0, 0.05, 0.4), speed = NumberRange.new(90, 230), drag = 1.2, accel = V(0, -40, 0),
			spread = Vector2.new(70, 30), color = FXKit.cs(WHITE, GOLD, FIRE), brightness = 2 } },
	})
	set:Burst("Hoof", {
		{ n = 7, spec = { tex = T.ember, life = NumberRange.new(0.4, 0.8), size = FXKit.seq({ 2, 1.2, 0 }), alpha = FXKit.fade(0, 0.05, 0.4), speed = NumberRange.new(24, 60), drag = 2, accel = V(0, -60, 0),
			spread = Vector2.new(50, 50), color = FXKit.cs(WHITE, GOLD, FIRE), brightness = 2 } },
		{ n = 2, spec = { tex = T.dust, life = NumberRange.new(0.6, 1), size = FXKit.seq({ 5, 14, 18 }), alpha = FXKit.fade(0.4, 0.08, 0.6), speed = NumberRange.new(8, 20), color = FXKit.cs(Color3.fromRGB(255, 186, 110)), light = 0.4 } },
	})
	set:Burst("Burn", { -- the cloud burns from the inside out
		-- few, see-through and red at the edge: a full handful of white flames hides the pet it brings
		{ n = 16, spec = { tex = T.flame, book = "loop", life = NumberRange.new(0.7, 1.2), size = FXKit.seq({ 3, 7, 0 }), alpha = FXKit.fade(0.3, 0.1, 0.4), speed = NumberRange.new(18, 52), drag = 2, accel = V(0, 18, 0),
			color = FXKit.cs(GOLD, FIRE, EMBER), brightness = 0.7, rot = NumberRange.new(-25, 25) } },
		{ n = 44, spec = { tex = T.ember, life = NumberRange.new(1.2, 2.6), size = FXKit.seq({ 1.2, 0.8, 0 }), alpha = FXKit.fade(0, 0.05, 0.5), speed = NumberRange.new(30, 90), drag = 2, accel = V(0, 8, 0),
			color = FXKit.cs(WHITE, GOLD, FIRE), brightness = 1.8 } },
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.26), size = FXKit.seq({ 8, 28, 8 }), alpha = FXKit.fade(0.15, 0.1, 0.4), color = FXKit.hot(GOLD) } },
	})
	set:Burst("Land", FXKit.recipe.impact(9, 0.9))
	local ember = { tex = T.ember, life = NumberRange.new(2, 3.6), size = FXKit.seq({ 0.55, 0.4, 0 }), alpha = FXKit.fade(0, 0.1, 0.4), speed = NumberRange.new(2, 7), accel = V(3, 5, 6), drag = 0.6,
		color = FXKit.cs(WHITE, GOLD, FIRE), brightness = 2.2, shape = Enum.ParticleEmitterShape.Box }
	r.embers = set:Stream("Embers", V(70, 8, 70), ember)
	r.trail = {}
	for i = 1, 2 do -- the fire the wheels leave behind them
		r.trail[i] = set:Stream("Trail", V(6, 10, 30), { tex = T.flame, book = "loop", life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 14, 22, 0 }), alpha = FXKit.fade(0.05, 0.1, 0.5), speed = NumberRange.new(8, 24),
			spread = Vector2.new(20, 20), rot = NumberRange.new(-14, 14), color = FXKit.cs(WHITE, GOLD, FIRE), brightness = 1.6, shape = Enum.ParticleEmitterShape.Box })
		set:MarkFar(r.trail[i], "Team")
	end
	r.veins, r.veinsOn = set:Picture("Cracks", Vector2.new(60, 60), 3)
	r.veinsOn[1].ImageColor3 = Color3.fromRGB(255, 146, 44)
	Kit.Preload(env, { "Solar" }, { "Cracks", "SunSign", "RimDivine" })
	set:Edge("Divine")
end

function World.Film(env: any, short: boolean)
	local A, P, C = env.Marks.Avatar, env.Marks.Pet, env.Marks.Cloud
	local set, r = env.Rare.set, env.Rare
	local toPet = (V(P.X, 0, P.Z) - V(A.X, 0, A.Z)).Unit
	local two, twoLook = Kit.Two(env, -5, -4.4, 28, Kit.Room(env))
	-- the lens arrives as the chariot did: it races in over the burning cracks, brakes hard and rocks back once
	local hero, heroLook = Kit.Track(env, function(): number
		return r.w
	end, 24, AT.two, function(w: number): (number, number, number)
		local t = w - AT.hero
		local go = math.exp(-3.4 * t)
		return 9 - 7 * go, -4.6 + 3.6 * go + 1.6 * math.sin(t * 9) * math.exp(-2.6 * t), 0.46 / (1 + 4 * go)
	end)
	local face0, faceLook = Kit.Face(env, V(3.4, -0.6, -8), 65, 0.56)
	local face1 = Kit.Face(env, V(4.8, -0.2, -8), 65, 0.62)
	r.behind = { hero = Kit.Behind(env, (Kit.Hero(env, 9, -4.6, 24, 0.46))), two = Kit.Behind(env, two) }
	r.far = (two - P).Magnitude
	local x = env.Either(1, -1)
	return PLAN:Film(env, short, {
		Cards = "hero",
		Faces = true,
		Bed = "BedForge",
		Music = { "CueEpic", "burn", 1.15 },
		Shots = {
			fall = { Cam = { V(-96 * x, 7, 170), V(-46 * x, 24, 236) }, Look = { V(20 * x, 300, -700), V(0, 160, -800) }, Mm = { 22, 20 }, Hand = 0.2, Roll = { 3 * x, 0 } },
			horses = { Cam = { A + V(6, 1.4, 46), A + V(4, 2, 40) }, Look = { V(4, 44, -420), V(2, 30, -260) }, Mm = { 70, 60 }, Hand = 0.35, Soft = 0.25, Focus = V(0, 30, -400) },
			wheels = { Cam = { A + V(5, 1.5, 13), A + V(8, 2.6, 10) }, Look = { V(0, 37, -90), V(-20, 29, -60) }, Mm = 18, Roll = { 0, 9 }, Hand = 0.8, Blend = 0.16 },
			shield = { Cam = { face0, face1 }, Look = faceLook, Mm = 65, Soft = 0.7, Hand = 0.5 },
			sigil = { Cam = { V(0, 390, 43), V(0, 440, 48) }, Look = V(0, 0, 0), Mm = 20, Roll = { -34, 12 }, Ease = "InOut" },
			breath = { Cam = { C + V(-6, -0.9, 27), C + V(-4, -1, 23) }, Look = C + V(-2.4, 1.3, 0), Mm = 45, Hand = 0.1 },
			burn = { Cam = { A + V(-2, 1.7, 18), A + V(3, 1.9, 31) }, Look = { C + V(-2, 2, 0), V(2, 34, -140) }, Mm = { 30, 22 }, Hand = 0.2 },
			hero = { Cam = hero, Look = heroLook, Mm = 24, Hand = 0.1 },
			two = { Cam = { two + V(3, 0, 1), two }, Look = twoLook, Mm = 28, Hand = 0.06, Ease = "Out" },
		},
		Slow = { { "wheels", 0.72, Speed = 0.3, For = 0.7, In = 0.1, Out = 0.08 }, { "burn", 0.55, Speed = 0.24, For = 1.25, In = 0.14, Out = 0.08 } },
		Cues = {
			{ "fall", 0, Do = function()
				env.Face("awe")
				env.AvatarAt(CFrame.lookAt(A, A + V(0.15, 0, -1)))
			end, Act = { "reinSink", 0.5 }, Gaze = function()
				return r.sunAt or SUN
			end, Sfx = "FireWings", Opts = { Volume = 0.7 } },
			{ "fall", 0, Sfx = "RiserShort", Land = { "fall", 2.05 }, Light = { DAY, 1.4 } },
			{ "fall", 0, Sky = "Solar" }, -- a sky needs a moment to show: the storm still hides it
			{ "fall", 0.7, Loose = true, Flash = { GOLD, 0.5 } },
			{ "fall", 0.7, Sfx = "HitMagic", Shake = { 0.6, 1.2 } },
			{ "fall", 2.05, Sfx = "HitBraam", Shake = { 2.6, 1.1 }, Loose = true, Do = function()
				local edge = {}
				for i, x in { 0, -1, 1, -2, 2 } do -- it runs out from under the sun to both sides
					edge[i] = CFrame.new(x * 150, 0, -330 + math.abs(x) * 26) * CFrame.Angles(0.35, 0, 0)
				end
				set:FireAll("Quake", edge, nil, 0.7)
			end },
			{ "fall", 2.05, Sfx = "HitCrater", Gap = true },
			{ "horses", 0, Do = function()
				Kit.OpenView(env, 110)
			end },
			{ "horses", 0, Act = { "reinSway", 0.2 }, Sfx = "RiserReverse", Land = { "wheels", 0.95 }, Do = function()
				env.AvatarAt(CFrame.lookAt(A, A + V(1, 0, -0.45))) -- side on to the lens: his own wings trail out of the picture
			end },
			{ "horses", 0.1, Sfx = "WhooshLow", Shake = { 0.5, 2.2 } },
			{ "wheels", 0, Sfx = "WhooshBig", Act = { "reinSway", 0.2 }, Shake = { 1.6, 1.6 }, Do = function()
				env.Face("wince")
				Kit.OpenView(env, 110)
			end },
			{ "wheels", 0.7, Sfx = "HitMetal", Opts = { Speed = 0.7 } },
			{ "wheels", 0.95, Act = { "reinTop", 0.1 }, Gaze = false, Sfx = "WhooshBy", Shake = { 2.8, 0.8 }, Do = function()
				env.Face("wince")
			end },
			{ "wheels", 1.0, Sfx = "FireWings", Opts = { Volume = 1.3 } },
			{ "shield", 0, Act = { "reinHot", 0.1 }, Gaze = false, Do = function()
				env.Face("wince")
				env.AvatarAt(CFrame.lookAt(A, A + V(0.1, 0, -1)))
			end },
			{ "shield", 0.6, Act = { "reinDare", 0.25 }, Do = function() -- squinting against the heat, then he dares to look
				env.Face("awe")
			end },
			{ "sigil", 0, Do = function()
				env.Plain.Show(false)
				r.own = true
			end, Sfx = "RiserShort", Land = { "sigil", 1.72 }, Light = { DUSK, 0.15 } },
			{ "sigil", 1.72, Sfx = "HitMagic", Shake = { 0.9, 0.6 }, Flash = { GOLD, 0.35 } },
			{ "breath", 0.1, Sfx = "RiserReverse", Land = { "burn", 1.12 } },
			{ "breath", 0, Light = { DAY, 0.4 } },
			{ "breath", 0, Act = { "reinTake", 0.3 }, Gaze = function()
				return C
			end, Do = function()
				env.AvatarAt(CFrame.lookAt(A, A + toPet)) -- side on to the lens
				env.Cloud.Show(GOLD, 1.6)
			end },
			{ "breath", 0.02, Sfx = "Hush", Opts = { For = 1.12, To = 0.04 } }, -- the held breath, until the cloud catches fire
			{ "breath", 0.1, Sfx = "SparkleRise", Opts = { Volume = 0.3, Over = true }, Loose = true, Do = function()
				env.Cloud.Leak(9, 16, 0.5)
			end },
			{ "burn", 0.34, Sfx = "FireWings", Loose = true, Do = function()
				set:Fire("Burn", C, nil, 0.7)
				env.Cloud.Pop(2)
			end },
			{ "burn", 0.37, Act = { "reinPull", 0.26 }, Do = function() -- the slow beat finds the flames at their widest
				env.PetShow(true)
				env.PetBlack(true, GOLD)
				env.PetAir(true)
				env.PetPose("lean", 2)
			end },
			{ "burn", 1.12, Loose = true, Flash = { WHITE, 0.6 }, Sfx = "HitBoom", Shake = { 2.2, 0.8 }, Do = function()
				set:Fire("Burn", C, nil, 0.9)
			end },
			{ "burn", 1.12, Sfx = "HitBraam", Gap = true },
			{ "burn", 1.15, Do = function()
				env.PetBlack(false)
				env.Cloud.Hide()
			end },
			{ "burn", 1.7, Do = function()
				env.PetAir(false)
				env.Face("laugh")
			end, Act = { "reinWhoa", 0.2 } },
			{ "burn", 1.7, Loose = true, Sfx = "HitCrater", Opts = { Volume = 0.6 }, Do = function()
				set:Fire("Land", CFrame.new(P), GOLD, 1.3)
			end },
			{ "hero", 0, Do = function()
				env.AvatarAt(CFrame.lookAt(A, A + (toPet + V(0, 0, 0.5)).Unit))
			end },
			{ "hero", 0, Sfx = "WhooshBig" },
			{ "hero", 0.5, Loose = true, Sfx = "HitCrater", Opts = { Volume = 0.35 }, Shake = { 0.6, 0.4 } },
			{ "hero", 0.9, Sfx = "PetJoy" },
		},
	})
end

-- one horse at a set point, galloping toward `cf`'s look side turned round (its front is +Z)
local function horse(set: any, h: any, cf: CFrame, stride: number)
	local bob = math.sin(stride * 2 + h.ph) * 3
	local body = cf * CFrame.new(0, 40 + bob, 0) * CFrame.Angles(math.sin(stride * 2 + h.ph + 1) * 0.09, 0, 0)
	set:Put(h.body, body)
	set:Put(h.fire, body)
	for _, leg in h.legs do
		set:Put(leg.p, body * CFrame.new(leg.at) * CFrame.Angles(math.sin(stride + h.ph + leg.ph) * 0.95 * leg.k, 0, 0))
	end
end

function World.Step(env: any, film: any, dt: number)
	local r = env.Rare
	local set = r.set
	local w, shot = PLAN:Now(film, env.Short, dt)
	r.w = w
	set:Clock(film.Speed)
	local C, P = env.Marks.Cloud, env.Marks.Pet

	-- the storm glows from behind, then the falling sun burns it open; the short film begins with the team breaking out of it
	if not r.own then
		local open = if env.Short then Kit.smooth(film.T, 0.15, 0.8) else Kit.smooth(w, 0.6, 2.1)
		env.Set.Glow(FIRE, if env.Short then 1 else Kit.smooth(w, 0, 0.55))
		env.Set.Open(open, GOLD)
		env.Set.Paint("Ground", EARTH, open) -- the storm's blue grass read as grey dirt under the sun
	end

	-- the sun: straight down through the storm, a heavy stop, then it breathes
	local drop = Kit.into(w, 0, LAND, 1.7)
	local settle = if w > LAND then math.exp(-(w - LAND) * 2.4) * math.cos((w - LAND) * 7) * 26 else 0
	local sunAt = SUN + V(0, (1 - drop) * 1250 - settle, 0)
	if shot == "burn" or shot == "breath" then
		sunAt = SUN + V(P.X * 0.6, 0, 0)
	end
	-- the last two pictures: it rises behind the pet as that lens sees it, wheels and team beside it
	local stage: CFrame? = r.behind[shot]
	local sun = if stage then stage * CFrame.new(0, 60, -1500) else CFrame.new(sunAt)
	local guard = stage or CFrame.new(P.X * 0.6, 0, 0)
	r.sunAt = sun.Position
	local above = shot == "sigil" -- seen from above, the plain itself is a sun: the two crowns stand round its edge, over burning cloud
	if above then
		sun = CFrame.new(0, -230, 0) * CFrame.Angles(-math.pi / 2, 0, 0)
		Kit.TurnSky(CFrame.Angles(0, (w - AT.sigil) * 0.16, 0))
	else
		Kit.TurnSky(if stage then stage.Rotation * SKY else SKY)
	end
	for _, b in r.bands do
		if above then
			set:Hide(b.p)
		else
			set:Put(b.p, sun * CFrame.new(0, b.y, 0))
		end
	end
	for _, q in r.rays do
		local crown = CROWNS[q.c]
		local lick = if env.Calm then 0 else 16 * math.sin(3.1 * w + 1.9 * q.i) -- they flicker by sliding out and in
		local far = q.d + lick + (if above and q.c == 2 then 210 else 0) -- from above the second one stands out to the corners of a wide picture
		set:Put(q.p, sun * CFrame.Angles(0, 0, q.a + crown.Turn * w * (if above then 4 else 1)) * CFrame.new(0, far, -crown.Back))
	end

	-- the team: out of the sun, past the player on both sides, then once round the plain, then standing guard
	local show = shot == "horses" or shot == "wheels" or shot == "sigil"
	local run = AT.horses - 0.1
	set.Near.Team = 1
	if shot == "horses" or shot == "wheels" then
		local z = Kit.lerp(-930, 34, math.clamp((w - run) / (PASS - run), 0, 2) ^ 0.92) -- the pole's end; the horses run ahead of the car
		-- as they come they leave the scale of the sun, which they run out of, for that of the ground they pass the player on
		set.Near.Team = math.floor(math.clamp(470 / (165 - z), 0.55, 1) * 40) / 40
		local stride = w * 11
		for i, h in r.horses do
			local side = math.sign(h.x)
			local part = Kit.smooth(z, -150, 0) * side * (34 + math.abs(h.x) * 0.4) -- they split round the player
			horse(set, h, CFrame.new(h.x + part, 0, z - 16 - math.abs(h.x) * 0.28) * CFrame.Angles(0, part * 0.004, 0), stride)
			if shot == "horses" and math.sin(stride + h.ph) > 0.9 and not h.struck then
				h.struck = true
				set:Fire("Hoof", (set.Eye or V(0, 0, 0)):Lerp(V(h.x, 1, z), set.Near.Team), nil, 1)
			elseif math.sin(stride + h.ph) < 0 then
				h.struck = false
			end
			if i == 1 then
				local high = 34 + 1.5 * math.max(0, z + 90)
				set:Put(r.car, CFrame.new(0, high, z - 118) * CFrame.Angles(math.atan2(high - 34, math.max(130 - z, 1)), 0, 0)) -- it leaps over him and shows him its front: its dark underside closed over the sun like a lid
			end
		end
		for i, wh in r.wheels do
			local side = if i == 1 then -1 else 1
			local wz = z - 126
			local cf = CFrame.new(side * (66 + Kit.smooth(wz, -170, -20) * 26) + env.Marks.Avatar.X * 0.5, 100, wz + 92) * CFrame.Angles(0, side * math.pi / 2, 0) * CFrame.Angles(0, 0, -side * wz / 100)
			set:Put(wh.w, cf)
			set:Put(wh.f, cf)
			set:Put(r.trail[i], CFrame.new(side * 78 + env.Marks.Avatar.X * 0.5, 5, wz + 40))
		end
	elseif shot == "sigil" then
		local s = Kit.smooth(w, AT.sigil, AT.sigil + 1.75)
		local a = s * math.pi * 2
		local at = CFrame.new(math.sin(a) * TRACK, 0, -math.cos(a) * TRACK) * CFrame.Angles(0, -a + math.pi / 2, 0)
		for _, h in r.horses do
			horse(set, h, at * CFrame.new(h.x * 0.42, 0, 58) * CFrame.new(), w * 13)
		end
		set:Put(r.car, at * CFrame.new(0, 34, -40))
		for i, wh in r.wheels do
			local side = if i == 1 then -1 else 1
			local cf = at * CFrame.new(side * AXLE, 60, -40) * CFrame.Angles(0, side * math.pi / 2, 0) * CFrame.Angles(0, 0, -side * w * 7)
			set:Put(wh.w, cf)
			set:Put(wh.f, cf)
			set:Put(r.trail[i], at * CFrame.new(side * AXLE, 4, -70))
		end
	else
		for _, h in r.horses do
			if (shot == "hero" or shot == "two" or shot == "burn") and w > AT.burn then -- the team rears at the sides of the picture
				local side = math.sign(h.x)
				local out = if math.abs(h.x) > 30 then 1 else 0
				local rear = 0.30 + 0.05 * math.sin(w * 1.9 + h.ph)
				local cf = guard * CFrame.new(side * (112 + out * 58), 0, -170 - out * 40) * CFrame.Angles(0, -side * 0.42, 0) * CFrame.Angles(-rear, 0, 0)
				horse(set, h, cf, h.ph + math.sin(w * 1.4 + h.ph) * 0.5)
			else
				set:Hide(h.body)
				set:Hide(h.fire)
				for _, leg in h.legs do
					set:Hide(leg.p)
				end
			end
		end
		set:Hide(r.car)
		for i, wh in r.wheels do
			if w > AT.breath then
				local side = if i == 1 then -1 else 1
				local cf = guard * CFrame.new(side * 208, 128, -330) * CFrame.Angles(0, side * 0.42, 0) * CFrame.Angles(0, 0, -side * w * 0.42)
				set:Put(wh.w, cf)
				set:Put(wh.f, cf)
			else
				set:Hide(wh.w)
				set:Hide(wh.f)
			end
		end
	end
	for _, tr in r.trail do
		set:Rate(tr, if show and shot ~= "sigil" and w > run then 26 else 0) -- seen from straight above, flames are only white drops
	end

	-- the tracks burn behind the wheels and stay; the closed ring flares up once
	if r.own and w >= AT.sigil then
		local s = Kit.smooth(w, AT.sigil, AT.sigil + 1.75)
		local drawn = 360 * s - 16 * (1 - s ^ 6) -- up to the wheels, which run behind the horses
		for i, half in r.halves do
			half.wipe.Rotation = math.clamp(drawn, (i - 1) * 180, i * 180)
			half.im.ImageTransparency = 0.1 + 0.07 * math.sin(w * 6.3) + 0.05 * math.sin(w * 10.7)
		end
		r.signGui.Brightness = 1.5 + 2.2 * Kit.Surge(w, AT.sigil + 1.72, 0.08, 1.1)
	end
	if r.own then
		set:Put(r.plain, CFrame.new())
		set:Put(r.core, CFrame.new())
		set:Put(r.paving, CFrame.new())
		set:Put(r.crust, CFrame.new())
		set:Put(r.seams, CFrame.new())
		if r.seams.Part then -- they catch as the ring closes and go on glowing
			local ember = 0.6 + 0.4 * Kit.smooth(w, AT.sigil, AT.sigil + 1.7) + 0.05 * math.sin(w * 5.3)
			r.seams.Part.Color = Color3.new():Lerp(Color3.fromRGB(255, 226, 200), math.min(1, ember))
		end
		local up = if above then 2.2 else 1.2 -- the sign lies over the slabs, the highest of which stand where the ground swells
		if r.signUp ~= up then
			r.sign.CFrame += V(0, up - r.signUp, 0)
			r.signUp = up
		end
	end

	set:Put(r.embers, CFrame.new(0, 6, 0))
	set:Rate(r.embers, if w > LAND then (if shot == "shield" then 60 else 26) else 0)

	if w >= AT.burn + 0.15 then
		local d = Kit.into(w, SNAP, AT.burn + 1.7, 2)
		local pos = (C - V(0, env.PetSize.Y * 0.5, 0)):Lerp(P, d)
		env.PetAt(CFrame.lookAt(pos, pos + V(Kit.lerp(0.1, -0.3, d), 0, 1)))
	end
	if w >= AT.breath then -- what burns below glows through the cracks of the floor; its first beat of wings splits them wide open
		local split = Kit.out(w, SNAP, SNAP + 0.6, 3)
		set:Lay(r.veins, P, r.far * (2 * Kit.out(w, AT.breath, AT.burn, 2) + 1.4 * split), 0.4)
		r.veinsOn[1].ImageTransparency = Kit.lerp(0.5, 0.2, split) + 0.15 * math.sin(w * 4)
	end
	-- the film's black bars burn: they catch when the sun lands, leap as the wheels go by, hold their breath, and roar
	local held = Kit.smooth(w, AT.breath, AT.breath + 0.5) * (1 - Kit.smooth(w, SNAP - 0.12, SNAP))
	local fire = 0.85 * Kit.out(w, LAND, LAND + 0.5) - 0.6 * held + Kit.Surge(w, LAND, 0.1, 2.5) + 1.2 * Kit.Surge(w, PASS, 0.5, 2.4) + 1.4 * Kit.Surge(w, SNAP, 0.12, 1.8)
	set:Grow(fire * (1 + 0.06 * math.sin(w * 11) + 0.05 * math.sin(w * 17.3)), Kit.Ride(w, RIDE))
	-- first the stones of the plain stand in front of the sun, and from above the plain itself in front of the flames
	set.Reach = if shot == "sigil" then 620 elseif r.own then 480 else 760
	set:Flush(film)
end

function World.Clean(env: any)
	Kit.TurnSky(CFrame.new())
	Kit.Clean(env)
	env.Rare = nil
end

return World
