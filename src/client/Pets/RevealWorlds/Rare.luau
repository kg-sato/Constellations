--!strict
-- Rare: the sky water. The rain stops in the air. The player feels for it with his palm, pokes a hanging drop and it rings;
-- then all of it falls upward and stands up behind the plain as a wall of water a hundred and seventy studs tall. Something as
-- tall as a tower swims by inside. The wall opens down the middle like curtains and the pet leaps through it, or it bursts out of
-- a drop as big as a hut (Exits).
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local Hero = require(script.Parent:WaitForChild("HeroShots")) :: any
local Exits = require(script.Parent:WaitForChild("Exits")) :: any
local Takes = require(script.Parent:WaitForChild("Takes")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new
local RGB = Color3.fromRGB

local PLAN = Kit.Plan({
	{ "still", 2.1, 1.05 },
	{ "up", 1.4 },
	{ "wall", 2.5 },
	{ "leap", 1.6, 1.4 },
	{ "land", 0.9, 0.7 },
	{ "hero", 1.65, 1.5 },
	{ "two", 2.2, 1.9 },
})
local AT = PLAN.At
local RISE = AT.wall - 0.25 -- the wall starts up
local LAND = AT.leap + 1.5
local BACK = -84 -- the wall's line behind the plain
local SHADE = 138 -- the height of the dark thing that swims by behind the wall
local WHITE, SEA, FOAM, DEEP = Color3.new(1, 1, 1), RGB(64, 156, 255), RGB(214, 244, 255), RGB(30, 92, 190)
local STILL = { Brightness = 0.9, Ambient = RGB(58, 74, 104), OutdoorAmbient = RGB(92, 116, 154), AtmosphereColor = RGB(110, 136, 176) }
local LAGOON = { ClockTime = 10.6, Brightness = 2.1, Ambient = RGB(78, 102, 132), OutdoorAmbient = RGB(108, 138, 172), AtmosphereDensity = 0.16, AtmosphereColor = RGB(176, 222, 255),
	AtmosphereDecay = RGB(90, 150, 220), Haze = 0.6 }

-- his moves in this world: he feels for the rain with his palm, pokes the drop and hums like the bell it is, bends back and back to see
-- the top of the wave, takes a swimmer's start, swims along on dry land, and hops the water out of his ear (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.dropPalm = { RootDrop = V(-0.08), Waist = K(8, 12), Neck = K(18, -10, 8), LArm = K(70, 0, -30), RArm = K(-10, 0, 18), LElbow = K(16), RElbow = K(34), LLeg = K(6, 0, -7), RLeg = K(-6, 0, 7), LKnee = K(-10), RKnee = K(-6) }
BodyPose.POSES.dropReady = { Waist = K(18, -10), Neck = K(-16, 8), LArm = K(30, 0, 18), RArm = K(22, 0, 4), LElbow = K(104), RElbow = K(60), LLeg = K(-24, 0, -8), RLeg = K(34, 0, 6), LKnee = K(-34), RKnee = K(-24) }
BodyPose.POSES.dropHum = { Waist = K(6), Neck = K(6), LArm = K(-8, 0, -30), RArm = K(-8, 0, 30), LElbow = K(4), RElbow = K(4), LLeg = K(0, 0, 1), RLeg = K(0, 0, -1), LKnee = K(-2), RKnee = K(-2) }
BodyPose.POSES.dropGaze = { RootDrop = V(-0.09), Waist = K(16), Neck = K(24), LArm = K(-22, 0, -9), RArm = K(-22, 0, 9), LElbow = K(6), RElbow = K(6), LLeg = K(12, 0, -9), RLeg = K(-14, 0, 9), LKnee = K(-20), RKnee = K(-6) }
BodyPose.POSES.dropBlock = { Root = K(-24), RootDrop = V(0.03), Waist = K(-58), Neck = K(44), LArm = K(54, 0, 4), RArm = K(54, 0, -4), LElbow = K(4), RElbow = K(4), LLeg = K(62, 0, -5), RLeg = K(20, 0, 5), LKnee = K(-70), RKnee = K(-50) }
BodyPose.POSES.dropSwim = { Root = K(-22), Waist = K(-46), Neck = K(48), LArm = K(166, 0, 6), RArm = K(166, 0, -6), LElbow = K(6), RElbow = K(6), LLeg = K(44, 0, -4), RLeg = K(-14, 0, 4), LKnee = K(-34), RKnee = K(-20) }
BodyPose.POSES.dropSoaked = { Waist = K(-14), Neck = K(-10), LArm = K(12, 0, -58), RArm = K(12, 0, 58), LElbow = K(14), RElbow = K(14), LLeg = K(30, 0, -20), RLeg = K(30, 0, 20), LKnee = K(-48), RKnee = K(-48) }
BodyPose.POSES.dropEar = { Waist = K(-4, 0, -18), Neck = K(0, 0, -34), LArm = K(110, -20, -66), RArm = K(8, 0, 48), LElbow = K(118), RElbow = K(20), LLeg = K(26, 0, -6), RLeg = K(8, 0, 4), LKnee = K(-94), RKnee = K(-18) }
BodyPose.REACTIONS.dropLean = { { "dropGaze", 0.35 }, { "dropGaze", 1.1, Add = { Waist = K(17), RootDrop = V(0.01), LArm = K(-16), RArm = K(-16), LLeg = K(16), RLeg = K(6), LKnee = K(-26), RKnee = K(-24) } } }
BodyPose.REACTIONS.dropFeel = { Loop = 2, { "dropPalm", 0.36, "over", Hold = 0.1 }, { "dropPalm", 0.16, Add = { LArm = K(-9), LElbow = K(8) } }, { "dropPalm", 0.16, Hold = 0.14 } }
BodyPose.REACTIONS.dropPoke = { { "dropReady", 0.13, "in", Add = { RArm = K(66), RElbow = K(-56), Waist = K(-14, -20) } }, { "dropHum", 0.07, "out" }, { "dropHum", 0.05, Add = { Root = K(0, 0, 6), Neck = K(0, 0, -20), LArm = K(0, 0, -14), RArm = K(0, 0, -10) } }, { "dropHum", 0.06, Add = { Root = K(0, 0, -6), Neck = K(0, 0, 18), LArm = K(0, 0, 10), RArm = K(0, 0, 14) } },
	{ "dropHum", 0.06, Add = { Root = K(0, 0, 5), Neck = K(0, 0, -15), LArm = K(0, 0, -10), RArm = K(0, 0, -7) } }, { "dropHum", 0.06, Add = { Root = K(0, 0, -4), Neck = K(0, 0, 12), LArm = K(0, 0, 7), RArm = K(0, 0, 10) } }, { "dropHum", 0.07, Add = { Root = K(0, 0, 2), Neck = K(0, 0, -7) } }, { "dropHum", 0.08 } }
BodyPose.REACTIONS.dropStroke = { Loop = 1, { "dropSwim", 0.26, "out", Hop = 0.2 }, { "dropSwim", 0.3, Add = { LArm = K(-70, 0, -92), RArm = K(-70, 0, 92), LLeg = K(-52), RLeg = K(52), LKnee = K(14), RKnee = K(-14) } }, { "dropSwim", 0.2, Add = { LArm = K(-104, 0, -4), RArm = K(-104, 0, 4), LElbow = K(112), RElbow = K(112), Waist = K(10) } } }
BodyPose.REACTIONS.dropDrench = { Loop = 3, { "dropHum", 0.07, "out", Hop = 0.3, Add = { LArm = K(40), RArm = K(40) } }, { "dropSoaked", 0.14, "over", Hold = 0.2 }, { "dropSoaked", 0.09, Add = { LArm = K(0, 0, 12), RArm = K(0, 0, -12) } }, { "dropSoaked", 0.09, Hold = 0.2 } }
BodyPose.REACTIONS.dropHop = { Loop = 1, { "dropEar", 0.19, Hop = 0.42 }, { "dropEar", 0.17, Hop = 0.34, Add = { LElbow = K(-26), Neck = K(0, 0, -10), Waist = K(0, 0, -5) } } }

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

function World.Prepare(env: any)
	local set = Kit.Set(env, "Rare")
	local r: any = { set = set, drops = {}, rain = {}, wall = {} }
	env.Rare = r
	local glass = { Reflectance = 0.22 }
	local function drop(k: number): any
		local p = set:Piece("Drop", { Scale = k })
		if p.Part then
			p.Part.Reflectance = glass.Reflectance
		end
		return p
	end
	-- the drops hanging before the lens, between it and the player
	for i = 1, if env.Phone then 9 else 17 do
		r.drops[i] = { p = drop(0.13 + 0.26 * Kit.rnd(i) ^ 2), at = V(-5.5 + 14 * Kit.rnd(i, 1), 0.7 + 5.2 * Kit.rnd(i, 2), 2.6 + 7.4 * Kit.rnd(i, 3)), k = 0.6 + Kit.rnd(i, 4) }
	end
	r.finger = drop(0.2)
	for i, c in { { -14, 22, -22 }, { 27, 24, -30 }, { -44, 25, -48 }, { 8, 23, -64 }, { 58, 26, -62 } } do
		if not (env.Phone and i > 3) then
			table.insert(r.rain, { p = set:Piece("Rain", { Color = RGB(150, 206, 246) }), at = V(c[1], c[2], c[3]), k = 0.8 + 0.4 * Kit.rnd(i) })
		end
	end
	r.pool = set:Piece("Pool", { Scale = 1.12 })
	r.net = Hero.Floor(set, { "Net1", "Net2", "Net3", "Net4" }, RGB(122, 156, 200), RGB(210, 246, 255), 0.3, 0.09) -- the light water throws on the stones
	r.ripples = { set:Piece("Ripple", { World = "Floors", Color = FOAM }), set:Piece("Ripple", { World = "Floors", Color = FOAM }) }
	local half = if env.Phone then 2 else 3
	for i = 1, half * 2 do
		local side = if i <= half then -1 else 1
		local j = if i <= half then i else i - half
		r.wall[i] = { p = set:Piece(if (i + j) % 2 == 0 then "WaveA" else "WaveB", { Alpha = 0.2 }), side = side, j = j, x = side * (j * 58 - 29) }
	end
	r.crown = set:Piece("Crown", { Scale = 0.44, Alpha = 0.15, Color = RGB(172, 214, 240) })
	r.twin = env.Twin(SHADE / env.PetSize.Y, true)
	if r.twin then
		for _, d in r.twin:GetDescendants() do
			if d:IsA("BasePart") and d.Transparency < 1 then
				d.Material, d.Color, d.Transparency = Enum.Material.Neon, Color3.new(), 0 -- one flat shape: a clear one shows its parts through each other, a blue one its painted ones darker
			end
		end
	end
	r.behind = {}
	for _, p in env.Set.Plain.Columns do
		if p.Position.Z < env.AtCF(CFrame.new(0, 0, BACK + 30)).Z then
			table.insert(r.behind, p)
		end
	end
	env.Prop("RainbowArch", CFrame.new(0, -30, -560), 3.1)
	local spray = { tex = T.smoke, book = "once", life = NumberRange.new(1, 1.8), size = FXKit.seq({ 8, 22, 30 }), alpha = FXKit.fade(0.35, 0.1, 0.5), speed = NumberRange.new(10, 34), drag = 1, accel = V(0, -10, 0), spread = Vector2.new(40, 30),
		color = FXKit.cs(WHITE, FOAM), light = 0.35, influence = 0.6, shape = Enum.ParticleEmitterShape.Box }
	r.foot = set:Stream("Foot", V(300, 6, 26), spray)
	set:Burst("Splash", {
		{ n = 34, spec = { tex = T.bubble, life = NumberRange.new(0.5, 1.1), size = FXKit.seq({ 0.6, 0.5, 0.2 }), alpha = FXKit.fade(0, 0.05, 0.7), speed = NumberRange.new(16, 40), drag = 0.8, accel = V(0, -52, 0), spread = Vector2.new(48, 48), color = FXKit.cs(WHITE, FOAM), light = 0.4 } },
		{ n = 8, spec = { tex = T.smoke, book = "once", life = NumberRange.new(0.6, 1), size = FXKit.seq({ 2, 5, 6.5 }), alpha = FXKit.fade(0.5, 0.05, 0.5), speed = NumberRange.new(10, 24), drag = 2.4, spread = Vector2.new(80, 80), color = ColorSequence.new(FOAM), light = 0.3, influence = 0.6 } },
		{ n = 1, flash = true, spec = { tex = T.ringHd or T.ring, life = NumberRange.new(0.55), size = FXKit.seq({ 4, 20, 25, 27 }), alpha = FXKit.fade(0.1, 0.05, 0.4), color = ColorSequence.new(FOAM), orient = Enum.ParticleOrientation.VelocityPerpendicular, speed = NumberRange.new(0.05), rot = NumberRange.new(0) } },
	})
	set:Burst("Ring", {
		{ n = 10, spec = { tex = T.twinkle, book = "loop", life = NumberRange.new(0.4, 0.8), size = FXKit.seq({ 0, 0.5, 0 }), alpha = FXKit.fade(0, 0.1, 0.5), speed = NumberRange.new(1, 3.4), color = FXKit.cs(WHITE, FOAM), brightness = 2 } },
	})
	r.wake = set:Stream("Wake", V(2.4, 2.4, 2.4), { tex = T.bubble, life = NumberRange.new(0.4, 0.8), size = FXKit.seq({ 0.7, 0.4, 0.1 }), alpha = FXKit.fade(0, 0.05, 0.6), speed = NumberRange.new(2, 7), accel = V(0, -26, 0), color = FXKit.cs(WHITE, FOAM), light = 0.4 })
	r.mist = set:Stream("Mist", V(70, 8, 30), { tex = T.glow, life = NumberRange.new(2.4, 4), size = FXKit.seq({ 0, 0.4, 0 }), alpha = FXKit.fade(0.1, 0.2, 0.7), speed = NumberRange.new(0.6, 2.4), accel = V(0, 0.8, 0), color = FXKit.cs(WHITE, FOAM), brightness = 1.6, shape = Enum.ParticleEmitterShape.Box })
	env.Set.Preload({ "Lagoon" })
	Takes.Far(env)
	Exits.Prepare(env, set, { Kind = "drop", Color = RGB(126, 198, 255), Clod = FOAM, Land = "Splash" })
end

-- the leap through the gap, u 0..1
local FROM, OVER = V(3, 3, BACK - 6), V(2, 52, 4) -- at the lens: it grows from a tenth of the picture to more than half
local function leapAt(u: number, to: Vector3): Vector3
	return FROM:Lerp(OVER, u):Lerp(OVER:Lerp(to, u), u)
end

function World.Film(env: any, short: boolean)
	local A, P = env.Marks.Avatar, env.Marks.Pet
	local set, r, S = env.Rare.set, env.Rare, env.Set
	local h0, hl = Kit.Hero(env, 24, 2, 35, 0.44)
	local h1 = Kit.Hero(env, 10, 3, 35, 0.5)
	local t0, tl = Kit.Two(env, 16, 3, 35, 1.24)
	local t1 = Kit.Two(env, 7, 4, 35, 1.16)
	local face = Kit.Head(env, 0.8)
	local x = env.Either(1, -1)
	return PLAN:Film(env, short, {
		Cards = "hero",
		Exits = Exits,
		Arrive = { "leap", "land" },
		Shots = {
			still = { Mm = { 38, 42 }, Hand = 0.15, Ease = "InOut", Cam = { V(9.5, 2.1, 9.4), V(5, 2.6, 11.4), V(0.6, 3.1, 11.8) }, Look = { V(-2.6, 3, 0.4), face + V(1.4, -0.5, 0) } },
			up = { Mm = { 24, 20 }, Hand = 0.2, Ease = "InOut", Cam = { V(-4.2, 1.1, 11.5), V(-4.6, 1.5, 16) }, Look = { V(-4.4, 3.2, 0), V(-2.5, 27, -52) } },
			wall = { Grade = { Contrast = 0.1, Saturation = 0.08, In = 0.8 }, Mm = { 24, 20 }, Hand = 0.15, Cam = { V(-12 * x, 2.6, 22), V(-9 * x, 5, 36) }, Look = { V(0, 24, BACK), V(0, 38, BACK) } },
			leap = { Mm = { 85, 56 }, Hand = 0.4, Soft = 0.09, Cam = { V(9, 1.5, 23), V(5.4, 1.4, 16) }, Look = Hero.Follow(env) },
			land = { Mm = 30, Hand = 0.8, Ease = "Out", Cam = { V(3.6, 0.8, 12), V(5.4, 1.5, 15.5) }, Look = { V(-0.6, 2.6, 0), V(-0.8, 3, 0) } },
			hero = { Mm = 35, Hand = 0.1, Ease = "Out", Cam = { h0, h1 }, Look = hl },
			two = { Mm = 35, Hand = 0.1, Ease = "Out", Cam = { t0, t1 }, Look = tl },
		},
		Slow = { { "leap", 0.62, Speed = 0.25, For = 0.95, In = 0.12, Out = 0.07 } },
		Cues = {
			{ "still", 0, Do = function()
				env.Plain.Rain(1, 0)
				env.Sfx("RainLoop", { Stop = true })
				env.AvatarAt(CFrame.lookAt(A, V(0, 0, 0)))
			end, Sfx = "TimeStop", Light = { STILL, 0.5 }, Flash = { FOAM, 0.12 } },
			{ "still", 0.35, Act = { "dropFeel", 0.4 }, Gaze = function()
				return Kit.Head(env, 1.1) + V(3, 0.6, 1.4)
			end, Do = function()
				env.Face("awe")
			end },
			{ "still", 1.36, Act = { "dropPoke", 0.13 } },
			{ "still", 1.0, Act = { "dropReady", 0.3 }, Gaze = function()
				return Kit.Head(env, 0.72) + V(2.4, -0.2, 0.8)
			end },
			{ "still", 1.5, Sfx = "CrystalRing", Opts = { Pitch = 1.5 }, Loose = true, Do = function()
				set:Fire("Ring", r.fingerAt or face, nil, 1)
				r.rang = env.Rare.now
			end },
			{ "up", 0, Do = function()
				env.Plain.Rain(1, 1, true)
				env.Cloud.Show(env.Color, 1)
			end, Act = { "dropLean", 0.35 }, Gaze = V(0, 60, -50), Sfx = "TimeResume" },
			{ "up", 0.05, Sfx = "WhooshLow" },
			{ "up", 0.1, Sfx = "RiserReverse", Land = { "wall", 0.95 }, Opts = { Volume = 0.8 } },
			-- the engine shows a new sky, and its light, a quarter of a second late: under the flash, before the storm opens
			{ "up", 0.5, Only = "Whole", Sky = Takes.Sky(env, "Lagoon") },
			{ "still", 1.55, Only = "Short", Sky = Takes.Sky(env, "Lagoon") },
			{ "up", 0.75, Sfx = "HitMagic", Loose = true, Flash = { FOAM, 0.24 }, Do = function()
				env.Cloud.Pop(2)
			end },
			{ "up", 0.8, Do = function()
				env.Cloud.Hide()
			end },
			{ "wall", 0, Light = { Takes.Light(env, LAGOON), 1.6 }, Do = function()
				env.Plain.Rain(0)
				if r.twin then
					env.PetShow(true, r.twin)
				end
			end, Act = { "dropBlock", 0.35 }, Gaze = false, Sfx = "StoneRise", Shake = { 1.4, 1.6 } },
			{ "wall", 0, Sfx = "BedSky" },
			{ "wall", 0.05, Sfx = "WhooshBig", Opts = { Land = 0.9 } },
			{ "wall", 0.95, Sfx = "HitBoom", Shake = { 1.8, 0.7 }, Act = { "dropStroke", 0.3 } },
			{ "wall", 1.2, Sfx = "SpiritCall" },
			{ "wall", 1.0, Sfx = "RiserShort", Opts = { Land = 1.5 } },
			{ "leap", 0, Stay = true, Do = function()
				if r.twin then
					env.PetShow(false, r.twin)
				end
				env.Wings("fold")
			end, Sfx = "HitGlass", Opts = { Volume = 0.7 }, Shake = { 1.2, 0.5 } },
			{ "leap", 0, Do = function()
				env.PetShow(true)
				env.PetAir(true)
				env.PetPose("lean", 2)
			end, Act = { "dropGaze", 0.3 }, Gaze = function()
				return (r.petAt or P) + V(0, 1, 0)
			end },
			{ "leap", 0.05, Stay = true, Sfx = "CueWonder" },
			{ "leap", 0.35, Sfx = "PetJoy" },
			{ "leap", 1.25, Sfx = "WhooshBy" },
			{ "leap", 1.5, Do = function()
				env.PetAir(false)
			end, Act = { "dropDrench", 0.1 }, Sfx = "HitCrater", Opts = { Volume = 0.55 }, Shake = { 1.5, 0.45 } },
			{ "leap", 1.5, Loose = true, Sfx = "SparkleRise", Do = function()
				set:Fire("Splash", P + V(0, 0.4, 0), nil, 1.3)
				S.Wave(SEA, 0.8, 170)
				S.Pebbles(1.6)
				env.Punch(0.08)
			end },
			{ "land", 0.25, Act = { "dropHop", 0.2 }, Gaze = false, Do = function()
				env.PetPose("perk", 1.8)
			end },
			{ "hero", 0.45, Sfx = "PetJoy" },
		},
	})
end

function World.Step(env: any, film: any, dt: number)
	local r, S = env.Rare, env.Set
	local set = r.set
	local w, shot = PLAN:Now(film, env.Short, dt)
	local P = env.Marks.Pet
	r.now = w
	set:Clock(film.Speed)

	-- the drops: they tremble where they hang, then go up, faster and faster
	local gone = math.max(0, w - AT.up)
	for i, d in r.drops do
		if gone < 1.2 then
			local at = d.at + V(0, 0.05 * math.sin(w * 3 * d.k + i) + 26 * d.k * gone * gone, 0)
			set:Put(d.p, CFrame.new(at) * CFrame.Angles(0.1 * math.sin(w * 2 + i), i, 0))
		else
			set:Hide(d.p)
		end
	end
	if w < AT.up + 0.5 then -- the one at its finger: it rings and shivers
		local hand = Kit.Hand(env)
		local to = (V(0, hand.Y, 0) - hand) * V(1, 0, 1)
		if not r.fingerAt or w < AT.still + 1.35 then
			r.fingerAt = hand + (if to.Magnitude > 0.1 then to.Unit else V(1, 0, 0)) * 0.75 + V(0, 0.15, 0)
		end
		local since = if r.rang then w - r.rang else 9
		local ring = if since < 0.7 then math.exp(-since * 5) * math.sin(since * 46) else 0
		if w > AT.still + 0.75 then
			set:Size(r.finger, V(1 + 0.4 * ring, 1 - 0.35 * ring, 1 + 0.4 * ring))
			set:Put(r.finger, CFrame.new(r.fingerAt + V(0, 20 * gone * gone, 0)))
		end
	else
		set:Hide(r.finger)
	end
	for _, b in r.rain do
		if gone < 2.4 then
			set:Put(b.p, CFrame.new(b.at + V(0, 40 * b.k * gone * gone, 0)))
		else
			set:Hide(b.p)
		end
	end

	-- the wall stands up out of the water behind the plain, then opens
	S.Open(Kit.smooth(w, AT.up + 0.7, AT.wall + 1.3), RGB(226, 242, 255))
	S.Paint("Far", Takes.Tone(env, RGB(206, 234, 255)), Kit.smooth(w, AT.up + 0.7, AT.wall + 1))
	S.Paint("Columns", WHITE, Kit.smooth(w, AT.wall, AT.wall + 1.2))
	S.Paint("Water", RGB(82, 148, 184), Kit.smooth(w, AT.wall, AT.wall + 1.2))
	local pool = Kit.out(w, AT.up + 0.3, AT.wall + 0.6, 2)
	if pool > 0 then
		set:Size(r.pool, V(math.max(0.05, pool), 1, math.max(0.05, pool)))
		set:Put(r.pool, CFrame.new(0, -2.1 * 1.12 + 0.3, BACK + 2) * CFrame.Angles(0, w * 0.06, 0))
	end
	local open = Kit.back(w, AT.leap - 0.12, AT.leap + 0.75, 1.1)
	-- the water clears while something swims by behind it, and the columns back there are gone so they do not cut it up
	local clear = Kit.smooth(w, AT.wall + 0.45, AT.wall + 1) * (1 - Kit.smooth(w, AT.leap - 0.05, AT.leap + 0.3))
	for _, p in r.behind do
		p.Transparency = if w < AT.leap then Kit.smooth(w, AT.wall + 0.4, AT.wall + 0.7) else 0
	end
	for i, q in r.wall do
		local up = Kit.back(w, RISE + 0.12 * q.j, RISE + 1.05 + 0.12 * q.j, 0.9)
		if w > RISE then
			local x = q.x + q.side * open * (34 + 8 * q.j)
			local z = BACK + 0.0011 * x * x + 5 * math.sin(w * 1.1 + i)
			local yaw = -math.sign(x) * (0.10 * q.j + open * 0.62)
			local lean = 0.05 * math.sin(w * 1.5 + i * 0.8)
			set:Put(q.p, CFrame.new(x, -182 * (1 - up) + 3 * math.sin(w * 1.7 + i * 1.3), z) * CFrame.Angles(lean, yaw, 0))
			if q.p.Part then
				q.p.Part.Transparency = 0.2 + 0.44 * clear
			end
		else
			set:Hide(q.p)
		end
	end
	set:Put(r.foot, CFrame.new(0, 3, BACK + 24))
	set:Rate(r.foot, if w > RISE then (if w < AT.leap then 26 else 4) else 0)
	if w >= AT.leap and not r.clear then -- the close pictures show the pet and the rainbow, not the wall's spray before them
		r.clear = true
		r.foot.Emitter:Clear()
	end

	-- the dark thing in the water
	if r.twin then
		local u = Kit.seg(w, AT.wall + 0.75, AT.wall + 2.5)
		local at = V(Kit.lerp(-262, 214, u), 88 + 20 * math.sin(u * 6) - SHADE / 2, BACK - 84)
		env.PetAt(CFrame.lookAt(at, at + V(1, 0.3 * math.cos(u * 6), 0.18)), r.twin)
	end

	if w > AT.wall and w < AT.hero then -- he swims along with it on dry land
		local far = if w < AT.leap and not env.Calm then 4.2 * Kit.smooth(w, AT.wall + 0.95, AT.wall + 2.5) else 0
		env.AvatarAt(CFrame.lookAt(env.Marks.Avatar, V(0, 0, 0)) * CFrame.new(0, 0, -far))
	end

	-- the leap
	local own = not Exits.Step(env, set, w - AT.leap)
	local land = if own then LAND else AT.leap + r.exit.Land
	if own and w >= AT.leap then
		local u = Kit.seg(w, AT.leap + 0.05, LAND)
		local at = leapAt(u, P)
		local to = leapAt(math.min(1, u + 0.02), P) - leapAt(math.max(0, u - 0.02), P)
		if u < 1 then
			local dir = to.Unit
			local flat = Kit.smooth(u, 0.7, 1)
			Hero.Place(env, at, V(dir.X * (1 - flat), dir.Y * 0.8 * (1 - flat), math.max(0.2, dir.Z)).Unit, CFrame.Angles(0, 0, math.pi * 2 * Kit.smooth(u, 0.25, 0.75)))
		else
			Hero.Place(env, P + V(0, Hero.Bounce(w, LAND, 0.8), 0))
		end
		set:Put(r.wake, CFrame.new(at + V(0, env.PetSize.Y * 0.4, 0)))
	end
	set:Rate(r.wake, if own and w > AT.leap and w < LAND then 70 else 0)
	-- the crown of water it lands in
	local c = w - land
	if c > 0 and c < 0.8 then
		local k = Kit.back(c, 0, 0.2, 1.6)
		set:Size(r.crown, V(0.45 + 0.75 * k, math.max(0.05, k * (1 - Kit.into(c, 0.3, 0.8, 2))), 0.45 + 0.75 * k))
		set:Put(r.crown, CFrame.new(P + V(0, -0.3, 0)) * CFrame.Angles(0, c * 0.6, 0))
	else
		set:Hide(r.crown)
	end
	Hero.Run(env, set, r.net, w, Kit.smooth(w, AT.wall + 0.2, AT.wall + 1.4))
	for i, p in r.ripples do -- rings go out from its feet over the wet stones
		local u = ((w - land) / 2.8 + i / 2) % 1
		if p.Part and w > land + 0.1 and not env.Calm then
			set:Size(p, V(0.12 + 1.3 * u, 1, 0.12 + 1.3 * u))
			set:Put(p, CFrame.new(P + V(0, 0.135, 0)))
			p.Part.Transparency = 0.25 + 0.75 * u
		else
			set:Hide(p)
		end
	end
	set:Put(r.mist, CFrame.new(0, 6, -20))
	set:Rate(r.mist, if shot == "hero" or shot == "two" then 16 else 0)
	set:Flush()
end

function World.Clean(env: any)
	Kit.Clean(env)
	env.Rare = nil
end

return World
