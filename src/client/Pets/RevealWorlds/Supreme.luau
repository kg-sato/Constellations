--!strict
-- Supreme: the prism. The camera dives with a shard of light through the storm's roof into the cloud, which splits it into
-- eight beams; they open like an umbrella and fall over the plain, past him and over the lens, and where they lie the plain
-- becomes a wheel of eight colours. The wheel folds up round the player like a flower at night:
-- inside, every wall is a mirror and seven more of him do what he does. He puts his hand to his own. Then the colours run out,
-- a diamond closes round the pet, and when it bursts the walls fall open on a world of white light.
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new
local RGB = Color3.fromRGB

local PLAN = Kit.Plan({
	{ "dive", 2.5, 1.2 },
	{ "split", 2.2 },
	{ "wheel", 2.5 },
	{ "fold", 2.6, 1.9 },
	{ "mirror", 2.5 },
	{ "touch", 1.5 },
	{ "drain", 0.8 },
	{ "diamond", 2.7, 2.4 },
	{ "face", 1.1 },
	{ "hero", 2.7, 2.6 },
	{ "two", 4.7, 3.35 },
})
local AT = PLAN.At
local SNAP = AT.diamond + 1.45
local HINGE = 70 -- the walls stand this far from the middle, studs
local SHUT = math.rad(103) -- past upright: the tops meet
local WHITE = Color3.new(1, 1, 1)
local HUE = { RGB(255, 66, 72), RGB(255, 140, 44), RGB(255, 212, 48), RGB(84, 226, 92), RGB(44, 218, 214), RGB(58, 146, 255), RGB(146, 92, 255), RGB(255, 78, 196) }
local GREY = RGB(118, 126, 156)
local TURN = -0.21 -- the first turn of the beams and the wheel: he stands between two beams, not under one
local PEARL = RGB(176, 178, 210) -- what the colours fade to once the walls lie open
-- how fast the crystals run along the film's bars: strips a second, from which second on
local RIDE = { { 0, 0.06 }, { AT.mirror, 0.3 }, { AT.touch, 0.05 } }

-- his moves in this world: he sits down cross-legged under the glass sky, bends over backwards under its beams, holds the closing walls up, lies
-- on his back with his images and opens and shuts like a flower, meets himself palm to palm, wilts with the colours, and turns a cartwheel as they
-- come back (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.prismSit = { Root = K(8), RootDrop = V(1), Waist = K(10), Neck = K(30), LArm = K(30, 0, -24), RArm = K(30, 0, 24), LElbow = K(18), RElbow = K(18), LLeg = K(84, -84, -4), RLeg = K(84, 84, 4), LKnee = K(-112), RKnee = K(-112) }
BodyPose.POSES.prismArch = { Root = K(42), RootDrop = V(0.14), Waist = K(36), Neck = K(-24), LArm = K(-10, 0, -96), RArm = K(-10, 0, 96), LElbow = K(4), RElbow = K(4), LLeg = K(14, 0, -14), RLeg = K(14, 0, 14), LKnee = K(-70), RKnee = K(-70) }
BodyPose.POSES.prismHold = { Waist = K(4), Neck = K(10), LArm = K(152, 0, -34), RArm = K(152, 0, 34), LElbow = K(6), RElbow = K(6), LLeg = K(8, 0, -16), RLeg = K(8, 0, 16), LKnee = K(-12), RKnee = K(-12) }
BodyPose.POSES.prismRay = { Root = K(90), RootDrop = V(0.9), Neck = K(0), LArm = K(0, 0, -20), RArm = K(0, 0, 20), LLeg = K(0, 0, 2), RLeg = K(0, 0, -2) }
BodyPose.POSES.prismPalm = { Waist = K(-14), Neck = K(8), LArm = K(94, 0, 4), RArm = K(94, 0, -4), LElbow = K(6), RElbow = K(6), LLeg = K(26, 0, -5), RLeg = K(-18, 0, 6), LKnee = K(-34), RKnee = K(-8) }
BodyPose.POSES.prismWilt = { RootDrop = V(-0.04), Waist = K(-42), Neck = K(-30), LArm = K(40, 0, -3), RArm = K(40, 0, 3), LElbow = K(4), RElbow = K(4), LLeg = K(30, 0, 5), RLeg = K(26, 0, -5), LKnee = K(-56), RKnee = K(-50) }
BodyPose.POSES.prismStar = { Waist = K(8), Neck = K(16), LArm = K(0, 0, -132), RArm = K(0, 0, 132), LLeg = K(0, 0, -36), RLeg = K(0, 0, 36) }
BodyPose.POSES.prismSleeve = { Waist = K(-6), Neck = K(-18), LArm = K(40, 0, -26), RArm = K(40, 0, 26), LElbow = K(40), RElbow = K(40), LLeg = K(4, 0, -7), RLeg = K(4, 0, 7), LKnee = K(-8), RKnee = K(-8) }
BodyPose.REACTIONS.prismGaze = { Loop = 1, { "prismSit", 0.5, Add = { Waist = K(0, 0, 6), Neck = K(0, 0, 8) } }, { "prismSit", 0.6, Add = { Waist = K(0, 0, -6), Neck = K(0, 0, -8) } } }
BodyPose.REACTIONS.prismLimbo = { Loop = 2, { "prismArch", 0.26, "out" }, { "prismArch", 0.15, Hop = 0.12, Add = { Root = K(0, 0, 7), LLeg = K(12), RLeg = K(-6), LArm = K(0, 0, 12), RArm = K(0, 0, 12) } }, { "prismArch", 0.15, Hop = 0.12, Add = { Root = K(0, 0, -7), LLeg = K(-6), RLeg = K(12), LArm = K(0, 0, -12), RArm = K(0, 0, -12) } } }
BodyPose.REACTIONS.prismCarry = { Loop = 3, { "prismHold", 0.35, "out", Hold = 0.4 }, { "prismHold", 1.4, "in", Add = { RootDrop = V(0.23), Waist = K(-6), LArm = K(-10, 0, -8), RArm = K(-10, 0, 8), LElbow = K(46), RElbow = K(46), LLeg = K(54, 0, -26), RLeg = K(54, 0, 26), LKnee = K(-76), RKnee = K(-76) } }, { "prismHold", 0.1, Add = { RootDrop = V(0.26), Waist = K(-6, 0, 5), LArm = K(-10, 0, -8), RArm = K(-10, 0, 8), LElbow = K(46), RElbow = K(46), LLeg = K(54, 0, -26), RLeg = K(54, 0, 26), LKnee = K(-76), RKnee = K(-76) } },
	{ "prismHold", 0.1, Add = { RootDrop = V(0.23), Waist = K(-6, 0, -5), LArm = K(-10, 0, -8), RArm = K(-10, 0, 8), LElbow = K(46), RElbow = K(46), LLeg = K(54, 0, -26), RLeg = K(54, 0, 26), LKnee = K(-76), RKnee = K(-76) } } }
BodyPose.REACTIONS.prismFlower = { Loop = 1, { "prismRay", 0.42, Move = V(0, 1.2, 0), Add = { LArm = K(0, 0, -112), RArm = K(0, 0, 112), LLeg = K(0, 0, -34), RLeg = K(0, 0, 34) } }, { "prismRay", 0.42, Move = V(0, 1.2, 0) } }
BodyPose.REACTIONS.prismMeet = { { "prismPalm", 0.5, Add = { LArm = K(-60, 0, -10), RArm = K(-60, 0, 10), LElbow = K(70), RElbow = K(70), Waist = K(12) } }, { "prismPalm", 0.34 }, { "prismPalm", 0.4, Add = { Neck = K(0, 0, 18), Waist = K(-4) } } }
BodyPose.REACTIONS.prismFade = { { "prismWilt", 0.6 } }
BodyPose.REACTIONS.prismWheel = { { "prismStar", 0.16, "out", Add = { Root = K(0, -78) } }, { "prismStar", 0.8, Hop = 1.7, Move = V(0, 0, 2.6), Add = { Root = K(0, -78, -360) } }, { "prismStar", 0.001, Move = V(0, 0, 2.6), Add = { Root = K(0, -78) } },
	{ "prismSleeve", 0.12, "in", Move = V(0, 0, 2.6), Add = { Root = K(0, -78), RootDrop = V(0.12), LLeg = K(26), RLeg = K(26), LKnee = K(-46), RKnee = K(-46) } }, { "prismSleeve", 0.24, Move = V(0, 0, 2.6), Add = { Root = K(0, -50) } } }
BodyPose.REACTIONS.prismCheck = { { "prismSleeve", 0.16, "out", Hold = 0.14, Add = { Neck = K(0, 42), Waist = K(0, 12), LArm = K(22, 0, -20) } }, { "prismSleeve", 0.18, "out", Hold = 0.14, Add = { Neck = K(0, -42), Waist = K(0, -12), RArm = K(22, 0, 20) } }, { "prismSleeve", 0.22, "over", Add = { Neck = K(30), Waist = K(16), LArm = K(-46), RArm = K(-46) } } }

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

function World.Prepare(env: any)
	local set = Kit.Set(env, "Supreme")
	Kit.NoFar(env)
	local r: any = { set = set, walls = {}, floor = {}, beams = {}, crystals = {}, facets = {}, shards = {} }
	env.Rare = r
	local C = env.Marks.Cloud
	r.seams = {}
	for i = 1, 8 do
		r.walls[i] = set:Piece("Wedge")
		r.seams[i] = set:Piece("WedgeEdge") -- the light that runs between its stones
		r.floor[i] = set:Piece("Tile")
		for p, k in { [r.walls[i]] = 0.16, [r.floor[i]] = 0.3 } do
			if p.Part then
				p.Part.Reflectance = k -- the coloured sky with its bright seams lies in them
			end
		end
	end
	r.spark = set:Piece("ShardLong", { Scale = 0.55, Material = Enum.Material.Neon })
	local tail = set:Trail(r.spark, 3.4, 0.5, ColorSequence.new(WHITE, RGB(190, 214, 255)))
	if tail then
		tail.Enabled = false -- not before it is in its place: it drew a bent white rod on its way there
		r.halo = Kit.Shine.Halo(r.spark.Part, { Color = RGB(168, 200, 255), Size = 64, Alpha = 0.85, Star = true })
	end
	r.torch = set:Lamp(60, RGB(176, 206, 255), 0) -- the clouds it comes through take its light
	r.thread = set:Ribbon(V(0, 0, 0), V(0, 130, 0), V(0, 270, 0), V(0, 420, 0), { Texture = Kit.Ray, Width = 0.7, WidthEnd = 8, Bright = 2.6, Segments = 4, Face = true, Root = true })
	for i = 1, 8 do -- one beam for each eighth of the wheel, along +X of its holder
		r.beams[i] = set:Ribbon(V(0, 0, 0), V(90, 0, 0), V(190, 0, 0), V(300, 0, 0), { Texture = Kit.Ray, Width = 2, WidthEnd = 40, Bright = 1.7, Segments = 6, Face = true, Root = true, Color = ColorSequence.new(HUE[i]) })
	end
	for i = 1, if env.Phone then 16 else 32 do -- crystals that grow where the beams strike
		local c = HUE[(i - 1) % 8 + 1]
		r.crystals[i] = { p = set:Piece(if i % 3 == 0 then "ShardWide" else "ShardLong", { Scale = 0.35 + 0.8 * Kit.rnd(i, 1), Color = WHITE, Alpha = 0.2 }), hue = c:Lerp(WHITE, 0.25), lead = (Kit.rnd(i, 13) - 0.75) * 200, lane = (i - 1) % 8 + 1, d = 24 + 15 * math.floor((i - 1) / 8) + 14 * Kit.rnd(i, 2), off = (Kit.rnd(i, 3) - 0.5) * 7, tilt = V(Kit.rnd(i, 4) - 0.5, 0, Kit.rnd(i, 5) - 0.5) }
		-- (they were plain pyramids of one colour) light stands inside the glass, and a pale and a deep one grow at its foot: a druse, as at the picture's edge
		local k = r.crystals[i]
		k.core = set:Piece(if i % 3 == 0 then "ShardWide" else "ShardLong", { Scale = 0.35 + 0.8 * Kit.rnd(i, 1), Material = Enum.Material.Neon, Color = Color3.new():Lerp(c, 0.5) })
		k.chips = {}
		if k.p.Part then
			k.p.Part.Reflectance = 0.14 -- its sides take the light differently
		end
		local far = math.sin(k.lane * math.pi / 4 + TURN) * k.d > -4 -- only behind the cloud: on the lens's side one stood right before it
		for n = 1, if env.Phone or not far then 0 else 2 do
			k.chips[n] = set:Piece("ShardLong", { Scale = (0.35 + 0.8 * Kit.rnd(i, 1)) * (0.42 + 0.2 * Kit.rnd(i, 13 + n)), Color = if n == 1 then c:Lerp(WHITE, 0.45) else c:Lerp(Color3.new(), 0.3), Alpha = 0.06 })
			if k.chips[n].Part then
				k.chips[n].Part.Reflectance = 0.12
			end
		end
	end
	for i = 1, 10 do
		-- neon comes out about three times as bright as its colour: a full hue would burn to white
		r.facets[i] = { p = set:Piece("Facet", { Scale = 0.34, Material = Enum.Material.Neon, Color = Color3.new():Lerp(HUE[(i - 1) % 8 + 1], 0.42), Alpha = 0.3 }), a = i / 10 * math.pi * 2 }
	end
	for i = 1, if env.Phone then 22 else 42 do
		local a, e = Kit.rnd(i, 6) * math.pi * 2, math.asin(Kit.rnd(i, 7) * 1.7 - 0.7)
		r.shards[i] = { p = set:Piece(if i % 2 == 0 then "ShardWide" else "ShardLong", { Scale = 0.18 + 0.42 * Kit.rnd(i, 8), Color = HUE[(i - 1) % 8 + 1]:Lerp(WHITE, 0.25), Alpha = 0.1 }), dir = V(math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e) + 0.25).Unit, v = 34 + 70 * Kit.rnd(i, 9),
			spin = V(Kit.rnd(i, 10) - 0.5, Kit.rnd(i, 11) - 0.5, Kit.rnd(i, 12) - 0.5) * 11 }
	end
	r.gem = math.max(env.PetSize.X, env.PetSize.Z, env.PetSize.Y) * 1.75 / 88
	r.diamond = set:Piece("Diamond", { Scale = r.gem, Alpha = 0.42, Color = RGB(214, 232, 255) })
	r.pane = set:Piece("Facet", { Scale = 0.17, Alpha = 0.55, Color = RGB(206, 232, 255) })
	r.beam = set:Ribbon(V(0, 0, 0), V(0, 240, 0), V(0, 500, 0), V(0, 760, 0), { Texture = Kit.Ray, Width = math.max(env.PetSize.X, 9) * 1.3, WidthEnd = 40, Bright = 0.5, Segments = 8, Face = true, Root = true, Color = ColorSequence.new(RGB(206, 220, 255), RGB(196, 170, 255)) })
	r.lamps = { set:Lamp(24, HUE[1], 0), set:Lamp(24, HUE[6], 0), set:Lamp(24, HUE[4], 0) }
	r.me = {}
	for i = 1, if env.Phone then 3 else 7 do
		r.me[i] = set:Copy(env.Avatar.Model)
	end
	r.tint = Kit.Tint(env)

	set:Burst("Strike", {
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.45), size = FXKit.seq({ 12, 60, 30 }), alpha = FXKit.fade(0, 0.1, 0.6) } },
		{ n = 30, spec = { tex = T.shard, life = NumberRange.new(0.8, 1.6), size = FXKit.seq({ 1, 1.6, 0 }), alpha = FXKit.fade(0, 0.05, 0.4), speed = NumberRange.new(26, 74), drag = 2, accel = V(0, -20, 0), spin = NumberRange.new(-300, 300), color = FXKit.cs(WHITE, RGB(190, 220, 255)), brightness = 2 } },
	})
	set:Burst("Shatter", {
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.36), size = FXKit.seq({ 10, 34, 10 }), alpha = FXKit.fade(0.1, 0.1, 0.5) } },
		{ n = 60, spec = { tex = T.star4, life = NumberRange.new(1.2, 2.8), size = FXKit.seq({ 0.3, 1.7, 0.9, 0 }), alpha = FXKit.fade(0, 0.05, 0.5), speed = NumberRange.new(30, 110), drag = 1.7, brightness = 1.8, spin = NumberRange.new(-90, 90) } },
		{ n = 1, spec = { tex = T.rainbow, life = NumberRange.new(1.4), size = FXKit.seq({ 10, 66, 84 }), alpha = FXKit.fade(0.72, 0.06, 0.6), rot = NumberRange.new(0) } },
	})
	set:Burst("Fall", { -- a wall slams flat
		{ n = 5, spec = { tex = T.smoke, book = "once", life = NumberRange.new(1, 1.8), size = FXKit.seq({ 18, 46, 60 }), alpha = FXKit.fade(0.5, 0.05, 0.5), speed = NumberRange.new(20, 60), drag = 2, spread = Vector2.new(80, 80), color = FXKit.cs(WHITE), light = 0.1, influence = 0.6 } },
	})
	set:Burst("Meet", { { n = 8, spec = { tex = T.shard, life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 0.3, 0.5, 0 }), alpha = FXKit.fade(0, 0.05, 0.4), speed = NumberRange.new(5, 14), drag = 2, spin = NumberRange.new(-300, 300), color = FXKit.cs(RGB(190, 230, 255)) } },
		{ n = 18, spec = { tex = T.star4, life = NumberRange.new(0.5, 1.2), size = FXKit.seq({ 0, 0.4, 0 }), alpha = FXKit.fade(0, 0.1, 0.4), speed = NumberRange.new(3, 11), drag = 2, brightness = 2 } } })
	set:Burst("Land", FXKit.recipe.impact(8, 0.7))
	r.glitter = set:Stream("Glitter", V(110, 40, 90), { tex = T.twinkle, book = "loop", life = NumberRange.new(1.6, 3.2), size = FXKit.seq({ 0, 0.9, 0 }), alpha = FXKit.fade(0, 0.2, 0.4), speed = NumberRange.new(0.3, 1.6), accel = V(0, -0.8, 0), shape = Enum.ParticleEmitterShape.Box,
		color = ColorSequence.new({ ColorSequenceKeypoint.new(0, HUE[1]), ColorSequenceKeypoint.new(0.25, HUE[3]), ColorSequenceKeypoint.new(0.5, HUE[5]), ColorSequenceKeypoint.new(0.75, HUE[6]), ColorSequenceKeypoint.new(1, HUE[8]) }), brightness = 1.6 })
	Kit.Preload(env, { "Prism" }, { "RimSupreme" })
	set:Edge("Supreme")
	r.C = C
end

function World.Film(env: any, short: boolean)
	local A, P, C = env.Marks.Avatar, env.Marks.Pet, env.Marks.Cloud
	local set, r = env.Rare.set, env.Rare
	local toPet = (V(P.X, 0, P.Z) - V(A.X, 0, A.Z)).Unit
	local h = env.Avatar.Height
	local face = env.Dist(2.8, 70, 0.62)
	local mid = Kit.PetMid(env)
	local gem = 88 * r.gem
	local two, twoLook = Kit.Two(env, 4, -4.3, 31, Kit.Room(env))
	-- the world swells: the lens draws back and grows longer at the same rate, so the pet stays as large as it was and the glass star
	-- behind it opens up until it fills the picture
	local near, mark = Kit.Hero(env, 14, 0.8, 24, 0.46)
	local long = math.min(54, 28 * 24 / (near - mark).Magnitude) -- from farther than 28 studs the edge of the plate would stand in the picture
	local hero0, heroLook0 = Kit.Hero(env, 17, 0, 0.41 * long, 0.44)
	local hero1, heroLook1 = Kit.Hero(env, 14, 0.8, long, 0.46)
	local face0, faceLook = Kit.Face(env, V(6.2, -1.3, 5.2), 70, 0.54, V(0, 0.1, 0))
	local face1 = Kit.Face(env, V(5.2, -1.4, 5.6), 70, 0.62)
	r.behind = { face = CFrame.lookAt(A, A - V(5.7, 0, 5.4)) * CFrame.new(0, -20, 58), hero = Kit.Behind(env, hero1, hero0), two = Kit.Behind(env, two) } -- the fan of colours stands behind the player's head, then behind the pet's
	r.far = (two - P).Magnitude
	local gd = env.Dist(gem, 27, 0.6)
	local cues: { any } = {
		{ "dive", 0, Sky = "Prism", Sfx = "WhooshBig", Act = { "prismGaze", 0.4 }, Gaze = false, Light = { { Brightness = 1.8, Ambient = RGB(140, 154, 206), OutdoorAmbient = RGB(178, 194, 246), AtmosphereDensity = 0.12 }, 0.25 } },
		{ "dive", 1.15, Only = "Whole", Sfx = "WhooshBig", Opts = { Volume = 0.5 } }, -- the storm shuts over the lens again
		{ "split", 0, Only = "Whole", Ahead = 0.15, Sky = "Storm" },
		{ "split", 0, Light = { { Brightness = 1.3, Ambient = RGB(92, 98, 132), OutdoorAmbient = RGB(120, 128, 170) }, 0.5 } },
		{ "dive", 0.2, Sfx = "RiserShort", Land = { "dive", 1.95 } },
		{ "dive", 1.95, Sfx = "HitGlass", Gap = true, Shake = { 1.4, 0.7 }, Loose = true, Do = function()
			set:Fire("Strike", C)
			env.Cloud.Knock(0.6, 0.8)
		end },
		{ "dive", 2.0, Do = function()
			env.Cloud.Show(WHITE, 2.2)
		end },
		{ "split", 0, Sfx = "HitMagic", Do = function()
			env.AvatarAt(CFrame.lookAt(A, A + V(1, 0, -0.15))) -- side on to the lens: his own wings trail out of the picture
			env.Plain.Rain(0.25, 0.5)
			for _, k in r.crystals do
				if k.p.Part then
					k.p.Part.Color = k.hue
				end
			end
		end },
		{ "split", 0.8, Act = { "prismLimbo", 0.26 } }, -- under the first beam, before it is down
		{ "split", 0.15, Sfx = "HarpGliss", Shake = { 0.6, 0.6 } },
		{ "wheel", 0, Ahead = 0.1, Sky = "Prism" },
		{ "wheel", 0, Sfx = "WhooshLow", Do = function()
			env.Plain.Rain(0)
			env.Plain.Show(false)
			r.own = true
		end, Light = { { Brightness = 1.25, Ambient = RGB(98, 100, 126), OutdoorAmbient = RGB(130, 134, 162), AtmosphereDensity = 0.03 }, 0.15 } },
		{ "fold", 0, Sfx = "StoneRise", Act = { "prismCarry", 0.35 }, Shake = { 0.9, 2.2 }, Gaze = false, Do = function()
			env.Face("wince")
			env.AvatarAt(CFrame.lookAt(A, A + V(0.4, 0, 1))) -- to the lens: both hands under the falling sky
		end, Light = { { Brightness = 1.5, Ambient = RGB(150, 152, 184), OutdoorAmbient = RGB(178, 182, 216) }, 0.5 } }, -- (the walls stand with their backs to the sun)
		{ "fold", 0.7, Sfx = "WhooshBig" },
		{ "fold", 2.25, Sfx = "HitBoom", Gap = true, Shake = { 1.8, 0.7 } },
		{ "mirror", 0, Sfx = "CrystalRing", Act = { "prismFlower", 0.01 }, Gaze = false, Do = function()
			env.Wings("open")
		end },
		{ "mirror", 0.65, Sfx = "SparkleRise", Opts = { Volume = 0.6 } },
		{ "touch", -0.04, Act = { "prismSleeve", 0.01 }, Do = function()
			env.Wings("fold", true)
		end },
		{ "touch", 0, Act = { "prismMeet", 0.5 }, Gaze = V(6, h * 0.86, 14) },
		{ "touch", 0.85, Sfx = "CrystalRing", Opts = { Speed = 1.3 }, Loose = true, Do = function()
			set:Fire("Meet", Kit.Hand(env))
		end },
		{ "drain", 0, Sfx = "TimeStop", Act = { "prismFade", 0.6 }, Gaze = false, Do = function()
			env.AvatarAt(CFrame.lookAt(A, A + V(1, 0, -0.15)))
		end },
		{ "drain", 0.1, Sfx = "Hush", Opts = { For = 1.3, To = 0.02 } }, -- the sound leaves with the colours, until the diamond shuts
		{ "diamond", 0, Sfx = "RiserReverse", Land = { "diamond", 1.4 }, Do = function()
			env.PetAt(CFrame.lookAt(P, P + V(-0.3, 0, 1)))
			env.PetShow(true)
			env.PetBlack(true, RGB(214, 236, 255))
			env.PetPose("sit", 1.4)
		end, Light = { { Brightness = 1.1, Ambient = RGB(104, 114, 160), OutdoorAmbient = RGB(134, 146, 200) }, 0.2 } },
		{ "diamond", 0, Loose = true, Do = function()
			env.Cloud.Pop(1)
		end },
		{ "diamond", 0.5, Sfx = "HitGlass", Shake = { 1.2, 0.5 } },
		{ "diamond", 1.4, Loose = true, Flash = { WHITE, 0.55 }, Sfx = "HitGlass", Opts = { Speed = 0.7, Volume = 1.3 }, Shake = { 2.6, 0.9 }, Do = function()
			set:Fire("Shatter", mid)
		end },
		{ "diamond", 1.4, Sfx = "HitBraam", Gap = true },
		{ "diamond", 1.45, Act = { if env.Calm then "prismSleeve" else "prismWheel", 0.1 }, Do = function()
			env.PetBlack(false)
			env.PetPose("perk", 1.4)
			env.Cloud.Hide()
			r.open = true
		end, Light = { { Brightness = 1.35, Ambient = RGB(100, 104, 130), OutdoorAmbient = RGB(132, 138, 168) }, 0.25 } },
		{ "diamond", 2.05, Sfx = "HitCrater", Shake = { 1.8, 0.7 }, Loose = true, Do = function()
			local ring = {}
			for i = 1, 8 do
				local a = (i - 0.5) * math.pi / 4
				ring[i] = V(math.cos(a) * 250, 4, math.sin(a) * 250)
			end
			set:FireAll("Fall", ring)
		end },
		{ "face", 0, Act = { "prismCheck", 0.16 }, Do = function()
			env.Face("laugh")
			env.AvatarAt(CFrame.lookAt(A, A + (toPet + V(0, 0, 0.7)).Unit))
		end },
		{ "face", 0.62, Gaze = function()
			return mid
		end },
		{ "hero", 0, Do = function()
			env.AvatarAt(CFrame.lookAt(A, A + (toPet + V(0, 0, 0.5)).Unit))
		end },
		{ "hero", 0.7, Sfx = "PetJoy" },
	}
	for i = 1, 8 do -- each beam lands with its own note, each eighth of the wheel lights with its own
		table.insert(cues, { "split", 1.08 + i * 0.05, Sfx = "HitGlass", Opts = { Volume = 0.24, Speed = 0.8 + i * 0.12 }, Shake = { 0.35, 0.2 } })
	end
	for i = 1, 8 do
		table.insert(cues, { "wheel", 0.15 + i * 0.2, Sfx = "CrystalRing", Opts = { Volume = 0.5, Speed = 0.75 + i * 0.1 }, Shake = { 0.25, 0.15 } })
	end
	local x = env.Either(1, -1)
	return PLAN:Film(env, short, {
		Cards = "hero",
		Faces = true,
		Bed = "BedVoid",
		Music = { "CueFusion", "diamond", 1.45 },
		Shots = {
			dive = { Cam = { V(6, 84, 26), V(8, 78, 26), V(10, 46, 30), C + V(9, 0.6, 25) }, Look = { V(-2, 300, -14), V(0, 250, -8), V(0, 20, -4), C }, Mm = { 18, 28 }, Ease = "InOut", Roll = { -16, 0 } },
			split = { Cam = { A + V(-5, 1.3, 20), A + V(9, 15, 28) }, Look = { C + V(-2, 5, 0), C + V(-2, -3, 2) }, Mm = 21, Ease = "In", Hand = 0.2 },
			wheel = { Cam = { V(0, 401, 45), V(0, 467, 52) }, Look = V(0, 0, 0), Mm = 16.8, Roll = { 0, 36 }, Ease = "InOut" },
			fold = { Cam = { A + V(2, 1.1, 14), A + V(5.5, 1.4, 17) }, Look = { V(-6, 16, -90), V(0, 36, -70) }, Mm = 16, Hand = 0.15 },
			mirror = { Cam = { V(0, 103, 11.5), V(0, 77, 8.6) }, Look = V(0, 0, 0), Mm = 27, Roll = { -10, 56 }, Ease = "InOut" },
			touch = { Cam = { V(1.6, h * 0.8, 14 + face * 1.7), V(0, h * 0.8, 14 + face * 1.35) }, Look = V(0, h * 0.76, 14), Mm = 65, Soft = 0.5, Hand = 0.08 },
			drain = { Cam = { C + V(-14, 5, 40), C + V(-11, 4, 35) }, Look = C + V(-2, -1, 0), Mm = 30, Ease = "Linear" },
			diamond = { Cam = { mid + V(5 * x, 1.5, gd * 0.82), mid + V(-4 * x, 2.5, gd * 1.2) }, Look = { mid, mid + V(0, 3, 0) }, Mm = { 29, 24 }, Hand = 0.2 },
			face = { Cam = { face0, face1 }, Look = faceLook, Mm = 70, Soft = 0.6, Hand = 0.1 },
			hero = { Cam = { hero0, hero1 }, Look = { heroLook0, heroLook1 }, Mm = { 0.41 * long, long }, Ease = "InOut", Hand = 0.06 },
			two = { Cam = { two + V(-4, 0.4, 0), two }, Look = twoLook, Mm = 31, Ease = "Out", Hand = 0.05 },
		},
		Slow = { { "diamond", 1.36, Speed = 0.2, For = 1.5, In = 0.08, Out = 0.12 } },
		Cues = cues,
	})
end

function World.Step(env: any, film: any, dt: number)
	local r = env.Rare
	local set = r.set
	local w, shot = PLAN:Now(film, env.Short, dt)
	local P, C = env.Marks.Pet, env.Marks.Cloud
	set:Clock(film.Speed)
	local mid = Kit.PetMid(env)

	-- the shard of light the camera follows down
	local drop = Kit.lerp(300, C.Y, Kit.into(w, 0, AT.dive + 1.95, 1.7))
	if w < AT.dive + 1.95 then
		set:Put(r.spark, CFrame.new(0, drop, 0) * CFrame.Angles(math.pi, w * 5, 0))
		set:Put(r.torch, CFrame.new(5, drop - 16, 9))
		r.torch.Light.Brightness = 5 + 1.5 * math.sin(w * 21)
		if r.spark.Trail then
			r.spark.Trail.Enabled = w > 0.06
			r.halo.Size(Kit.lerp(64, 22, Kit.smooth(w, AT.dive + 0.9, AT.dive + 1.8)))
		end
	else
		r.torch.Light.Brightness = 0
		set:Hide(r.spark)
	end
	-- it tears the storm open where it comes through, and a coloured sky looks in; then the clouds rush together again over the lens,
	-- so that the beams split in the dark (the short film goes straight on into the coloured world: there it stays open)
	if not r.own then
		local shut = if env.Short then 0 else Kit.smooth(w, AT.dive + 1.15, AT.dive + 1.85)
		env.Set.Open(if w < AT.split then 0.5 * Kit.out(w, AT.dive + 0.05, AT.dive + 1.1, 2) * (1 - shut) else 0, RGB(72, 82, 176))
	end
	-- the storm lights up from inside where the shard goes through its roof, and takes the beams' colours one after the other
	local since = w - AT.dive - 1.95
	if since < 0 then
		env.Set.Glow(RGB(168, 190, 255), 0.45 * (1 - Kit.smooth(w, 0.1, 0.9)))
	elseif w < AT.wheel then
		local n = since * 3.2
		env.Set.Glow(HUE[math.floor(n) % 7 + 1]:Lerp(HUE[(math.floor(n) + 1) % 7 + 1], n % 1), 0.5 * math.min(1, since * 6))
	end
	set:Put(r.thread, CFrame.new(C.X, math.max(drop, C.Y), C.Z)) -- it hangs on the shard's tip: standing from the first moment it went through the shut roof of cloud as a rod cut off square
	set:Unroll(r.thread, if w >= AT.wheel then 0 else 1)

	-- the beams stand round the thread like a shut umbrella, open and fall one after the other, each along its own eighth
	for i, b in r.beams do
		local on = w >= AT.split and w < AT.wheel
		set:Unroll(b, if on then Kit.smooth(w, AT.split + 0.05, AT.split + 0.4) else 0)
		if on then
			local fall = Kit.into(w, AT.split + 0.25 + i * 0.05, AT.split + 1.1 + i * 0.05, 2)
			set:Put(b, CFrame.new(C) * CFrame.Angles(0, i * math.pi / 4 + TURN, 0) * CFrame.Angles(0, 0, Kit.lerp(1.44, 0.012, fall)))
		end
	end
	for i, k in r.crystals do
		local inside = false
		local grow = if w >= AT.split and w < AT.fold then Kit.back(w, AT.split + 1.05 + k.lane * 0.05 + k.d * 0.004, AT.split + 1.4 + k.lane * 0.05 + k.d * 0.004, 2) else 0
		if grow > 0.01 and w < AT.wheel then
			local a = k.lane * math.pi / 4 + TURN
			set:Size(k.p, V(1, 1, 1) * grow)
			local foot = CFrame.new(C.X + math.cos(a) * k.d, -0.6, C.Z - math.sin(a) * k.d) * CFrame.new(k.off, 0, 0)
			set:Put(k.p, foot * CFrame.Angles(k.tilt.X * 0.8, i, k.tilt.Z * 0.8))
			set:Size(k.core, V(0.46, 0.84, 0.46) * grow)
			set:Put(k.core, foot * CFrame.Angles(k.tilt.X * 0.8, i, k.tilt.Z * 0.8))
			inside = true
			for n, chip in k.chips do
				local way = i * 2.4 + n * 2.6
				set:Size(chip, V(1, 1, 1) * grow)
				local out = k.p.K * 4.2
				set:Put(chip, foot * CFrame.new(math.cos(way) * out, 0, math.sin(way) * out) * CFrame.Angles(0.42 * math.sin(way), 0, -0.42 * math.cos(way)) * CFrame.Angles(0, i + n, 0))
			end
		elseif r.behind[shot] and i <= 12 then -- at the end small ones stand in the two lower corners of the picture
			local side = if i % 2 == 0 then 1 else -1
			set:Size(k.p, V(1, 1, 1) * 0.0045 * r.far * Kit.back(w, AT.hero + i * 0.05, AT.hero + 0.4 + i * 0.05, 1.6))
			set:Put(k.p, r.behind[shot] * CFrame.new((side * (0.24 + 0.012 * i) - 0.05) * r.far, 0, (0.6 - 0.03 * i) * r.far) * CFrame.Angles(k.tilt.X, i, k.tilt.Z - side * 0.3))
		elseif w < AT.split and drop + k.lead > 0 then -- splinters of the shard fall round it and past the lens
			set:Size(k.p, V(0.5, 0.5, 0.5))
			set:Put(k.p, CFrame.new(math.cos(i * 2.4) * (9 + k.d * 0.3), drop + k.lead, math.sin(i * 2.4) * (9 + k.d * 0.3)) * CFrame.Angles(w * (2 + i % 4), i, w * 2.5))
		else
			set:Hide(k.p)
		end
		if not inside then
			set:Hide(k.core)
			for _, chip in k.chips do
				set:Hide(chip)
			end
		end
	end

	-- the wheel of eight, and its walls
	if r.own then
		local turn = Kit.lerp(TURN, 0.55, Kit.smooth(w, AT.wheel + 0.4, AT.fold + 0.2))
		if shot == "mirror" then
			turn += (w - AT.mirror) * 0.12
		end
		local drain = Kit.smooth(w, AT.drain, AT.drain + 0.6)
		local open = r.open and Kit.into(w, SNAP, SNAP + 0.62, 2.1) or 0
		for i = 1, 8 do
			local lit = if w < AT.fold then Kit.smooth(w, AT.wheel + 0.15 + i * 0.2, AT.wheel + 0.3 + i * 0.2) else 1
			local color = GREY:Lerp(HUE[i], lit)
			if w >= AT.drain then
				color = HUE[i]:Lerp(RGB(92, 104, 142), drain)
			end
			if r.open then
				local n = i - 1 + math.max(0, w - SNAP) * 0.55 -- the colours run on round the wheel
				color = RGB(92, 104, 142):Lerp(HUE[math.floor(n) % 8 + 1]:Lerp(HUE[(math.floor(n) + 1) % 8 + 1], n % 1):Lerp(PEARL, 0.42), Kit.smooth(w, SNAP, SNAP + 0.25))
			end
			local flash = if w < AT.fold then math.exp(-math.abs(w - (AT.wheel + 0.25 + i * 0.2)) * 9) else 0
			local wall, tile = r.walls[i], r.floor[i]
			if wall.Part then
				wall.Part.Color = color:Lerp(WHITE, 0.14 + flash * 0.56)
			end
			if r.seams[i].Part then -- (neon comes out about three times as bright as its colour)
				r.seams[i].Part.Color = Color3.new():Lerp(color:Lerp(WHITE, 0.42), 0.62 + 0.3 * flash)
			end
			if tile.Part then
				tile.Part.Color = color:Lerp(WHITE, 0.25 + flash * 0.5)
			end
			local late = ((i * 3) % 8) * 0.075
			local phi = SHUT * Kit.back(w, AT.fold + 0.15 + late, AT.fold + 1.55 + late, 0.7)
			if r.open then
				phi = SHUT * (1 - open) + math.max(0, math.sin((w - SNAP - 0.62) * 12)) * 0.05 * math.exp(-(w - SNAP - 0.62) * 5) * (if open >= 1 then 1 else 0)
			end
			local yaw = CFrame.Angles(0, i * math.pi / 4 + turn, 0)
			set:Put(tile, yaw)
			local stands = yaw * CFrame.new(HINGE, -0.5, 0) * CFrame.Angles(0, 0, phi) * CFrame.new(-HINGE, 0, 0)
			set:Put(wall, stands)
			set:Put(r.seams[i], stands)
		end
	end

	-- the player among his images: he stands before the middle, the others copy him round it
	local fresh = r.was ~= shot -- he stands in his new place only after this step: what copies him comes one frame after a cut
	r.was = shot
	if shot == "mirror" then
		env.AvatarAt(CFrame.lookAt(V(0, 0, 19), V(0, 0, 0)))
		for i, copy in r.me do
			if fresh then
				set:HideCopy(copy)
			else
				set:Ghost(copy, CFrame.Angles(0, i * math.pi * 2 / (#r.me + 1), 0))
			end
		end
	elseif shot == "touch" then
		local at = CFrame.lookAt(V(-2.75, 0, 14), V(0, 0, 14))
		env.AvatarAt(at)
		for i = if fresh then 1 else 2, #r.me do
			set:HideCopy(r.me[i])
		end
		if r.me[1] and not fresh then
			set:Reflect(r.me[1], V(0, 0, 14), V(1, 0, 0), at)
		end
	else
		for _, copy in r.me do
			set:HideCopy(copy)
		end
	end
	if shot == "touch" then
		set:Put(r.pane, CFrame.new(0, -5.2, 14) * CFrame.Angles(0, math.pi / 2, 0))
	else
		set:Hide(r.pane)
	end

	-- the colours leave the whole picture, the diamond closes, holds and bursts
	r.tint.Saturation = if w < AT.drain or w >= SNAP then 0 else -0.9 * Kit.smooth(w, AT.drain + 0.05, AT.drain + 0.7)
	r.tint.Brightness = if w < AT.drain or w >= SNAP then 0 else -0.08 * Kit.smooth(w, AT.drain, AT.drain + 0.7)
	local whole = w >= AT.diamond + 0.5 and w < SNAP
	if whole then
		local tremble = Kit.into(w, AT.diamond + 0.9, SNAP, 2) * 0.35
		set:Size(r.diamond, 1 + 0.08 * math.exp(-(w - AT.diamond - 0.5) * 9))
		set:Put(r.diamond, CFrame.new(mid + V(math.sin(w * 71) * tremble, 88 * r.gem * 0.2 + math.cos(w * 63) * tremble, 0)) * CFrame.Angles(0, w * 0.7, 0))
		if r.diamond.Part then
			r.diamond.Part.Transparency = Kit.lerp(0.42, 0.12, Kit.into(w, AT.diamond + 0.8, SNAP, 2))
		end
	else
		set:Hide(r.diamond)
	end
	for i, f in r.facets do
		if w >= AT.diamond and w < AT.diamond + 0.52 then -- they shoot in from all sides and close
			local d = (1 - Kit.into(w, AT.diamond + (i % 5) * 0.03, AT.diamond + 0.5, 2)) * 150 + 26 * r.gem
			local a = f.a + (1 - d / 170) * 1.2
			set:Size(f.p, 0.8 * r.gem / 0.34)
			set:Put(f.p, CFrame.new(mid + V(math.sin(a) * d, -20 * r.gem + (i % 3) * 8 * r.gem, math.cos(a) * d)) * CFrame.Angles(0, a, 0) * CFrame.Angles(-0.3, 0, 0))
		elseif r.open and w > SNAP + 0.5 then -- then they open behind the pet as a turning star of glass
			local a = f.a + w * 0.16
			local up = Kit.back(w, SNAP + 0.5 + i * 0.06, SNAP + 1.2 + i * 0.06, 1.2)
			set:Size(f.p, V(0.9, 1, 1) * 0.86 * math.max(up, 0.02))
			set:Put(f.p, (r.behind[shot] or CFrame.new(P)) * CFrame.new(0, if shot == "hero" then 13 else 34, -118 - (i % 2) * 3) * CFrame.Angles(0, 0, a) * CFrame.new(0, 5, 0))
		else
			set:Hide(f.p)
		end
	end
	for _, s in r.shards do
		local t = w - SNAP + 0.04
		if t > 0 and t < 1.9 then
			local gone = (1 - math.exp(-t * 1.5)) / 1.5
			set:Put(s.p, CFrame.new(mid + s.dir * (5 + s.v * gone * 2) - V(0, 16 * t * t, 0)) * CFrame.Angles(s.spin.X * t, s.spin.Y * t, s.spin.Z * t))
		else
			set:Hide(s.p)
		end
	end
	set:Put(r.beam, CFrame.new(P + V(0, -30, -7)))
	set:Unroll(r.beam, if r.open then Kit.smooth(w, SNAP, SNAP + 0.35) else 0) -- all the colours are one white beam again; then it dims
	r.beam.Beam.Brightness = Kit.lerp(0.8, 0.14, Kit.smooth(w, SNAP + 0.35, SNAP + 1.1))

	-- coloured light that slides over his face
	for i, l in r.lamps do
		local gem = w >= AT.diamond and w < SNAP
		local on = gem or shot == "face" or shot == "split" or shot == "touch"
		local a = w * 1.7 + i * 2.1
		local head = Kit.Head(env)
		if shot == "touch" then
			head = V(0, env.Avatar.Height * 0.8, 14)
		elseif gem then
			head = Kit.PetMid(env)
		end
		set:Put(l, CFrame.new(head + V(math.sin(a) * 5, 1.5 + math.cos(a * 0.7) * 2, 4.5)))
		l.Light.Brightness = if on then 1 else 0
	end
	set:Put(r.glitter, CFrame.new(0, 24, -4))
	set:Rate(r.glitter, if shot == "mirror" or w > SNAP then 30 elseif shot == "fold" then 14 else 0)
	-- crystals grow out of the film's black bars where the beams land, reach in as the wheel shuts, and go with the colours
	local grown = Kit.back(w, AT.split + 0.8, AT.split + 1.5) * (1 - Kit.into(w, AT.drain + 0.05, AT.drain + 0.55, 2)) + Kit.back(w, SNAP, SNAP + 0.45, 2.2)
	set:Grow(0.95 * grown + 0.6 * Kit.smooth(w, AT.fold + 0.4, AT.fold + 2.2) * (1 - Kit.smooth(w, AT.touch, AT.touch + 0.5)), Kit.Ride(w, RIDE))
	set:Flush()
end

function World.Clean(env: any)
	Kit.Clean(env)
	env.Rare = nil
end

return World
