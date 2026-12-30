--!strict
-- Epic: the cyclone. The cloud tears itself loose, rolls out on the plain and grows, storey on storey, into a violet cyclone
-- three hundred studs tall that rips the fallen columns out of the ground. From inside, by lightning, something black as a
-- house is seen riding round in it. Then two tears of light open in its flank, it is torn apart from within, and the pet
-- comes down like a bolt, or out of the last piece of the storm (Exits).
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local Hero = require(script.Parent:WaitForChild("HeroShots")) :: any
local Exits = require(script.Parent:WaitForChild("Exits")) :: any
local Takes = require(script.Parent:WaitForChild("Takes")) :: any
local Shine = Kit.Shine
local RevealBolt = require(script.Parent.Parent:WaitForChild("RevealBolt")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new
local RGB = Color3.fromRGB

local PLAN = Kit.Plan({
	{ "grow", 1.9, 1.15 },
	{ "tower", 2.3 },
	{ "inside", 1.8 },
	{ "cling", 1.15 },
	{ "tear", 2.4, 1.9 },
	{ "strike", 1.1, 0.95 },
	{ "hero", 1.7, 1.5 },
	{ "two", 2.3, 2.0 },
})
local AT = PLAN.At
local BURST = AT.tear + 1.2
local LAND = AT.strike + 0.42
local EYE = V(16, 0, -92) -- the cyclone's foot
local WHITE, VIOLET, LILAC, DARK = Color3.new(1, 1, 1), RGB(168, 84, 255), RGB(226, 190, 255), RGB(70, 40, 120)
local GLOOM = { ClockTime = 12, Brightness = 0.75, Ambient = RGB(58, 44, 92), OutdoorAmbient = RGB(92, 74, 140), AtmosphereDensity = 0.3, AtmosphereColor = RGB(98, 78, 150), AtmosphereDecay = RGB(50, 36, 90), Haze = 1.2 }
local AFTER = { ClockTime = 11, Brightness = 1.8, Ambient = RGB(76, 62, 114), OutdoorAmbient = RGB(112, 92, 158), AtmosphereDensity = 0.18, AtmosphereColor = RGB(196, 166, 255), AtmosphereDecay = RGB(110, 80, 190), Haze = 0.8 }
local FLASHES = { 0.28, 0.72, 0.98, 1.4 } -- the lightning inside, seconds into its shot

-- his moves in this world: he claws at the ground while the storm drags him off, draws his head in like a turtle and looks out again, goes
-- over backwards through the air, and is bounced off his seat by the strike (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.stormClawL = { Root = K(-60), RootDrop = V(0.18), Waist = K(-8, 12), Neck = K(54), LArm = K(126, 0, -8), RArm = K(58, 0, 12), LElbow = K(4), RElbow = K(20), LLeg = K(0, 0, -10), RLeg = K(74, 0, 10), LKnee = K(-14), RKnee = K(-84) }
BodyPose.POSES.stormClawR = { Root = K(-60), RootDrop = V(0.18), Waist = K(-8, -12), Neck = K(54), LArm = K(58, 0, -12), RArm = K(126, 0, 8), LElbow = K(20), RElbow = K(4), LLeg = K(74, 0, -10), RLeg = K(0, 0, 10), LKnee = K(-84), RKnee = K(-14) }
BodyPose.POSES.stormShell = { RootDrop = V(0.14), Waist = K(-24), Neck = K(-22), LArm = K(40, 0, -8), RArm = K(40, 0, 8), LElbow = K(134), RElbow = K(134), LLeg = K(52, 0, 4), RLeg = K(52, 0, -4), LKnee = K(-84), RKnee = K(-84) }
BodyPose.POSES.stormFly = { Waist = K(18, 14), Neck = K(18, 0, 16), LArm = K(156, 0, -38), RArm = K(28, 0, 82), LElbow = K(8), RElbow = K(38), LLeg = K(66, 0, -28), RLeg = K(-12, 0, 32), LKnee = K(-12), RKnee = K(-82) }
BodyPose.POSES.stormFlyBack = { Waist = K(18, -14), Neck = K(18, 0, -16), LArm = K(28, 0, -82), RArm = K(156, 0, 38), LElbow = K(38), RElbow = K(8), LLeg = K(-12, 0, -32), RLeg = K(66, 0, 28), LKnee = K(-82), RKnee = K(-12) }
BodyPose.POSES.stormSat = { Root = K(16), RootDrop = V(1), Waist = K(-16), Neck = K(-10), LArm = K(-24, 0, -34), RArm = K(-24, 0, 34), LElbow = K(6), RElbow = K(6), LLeg = K(78, 0, -26), RLeg = K(78, 0, 26), LKnee = K(-12), RKnee = K(-12) }
BodyPose.POSES.stormFlung = { Root = K(20), RootDrop = V(0.34), Waist = K(14), Neck = K(16), LArm = K(130, 0, -62), RArm = K(116, 0, 66), LElbow = K(16), RElbow = K(24), LLeg = K(84, 0, -26), RLeg = K(56, 0, 24), LKnee = K(-26), RKnee = K(-58) }
BodyPose.REACTIONS.stormClaw = { Loop = 1, { "stormClawL", 0.24, "out", Hold = 0.06 }, { "stormClawR", 0.24, "out", Hold = 0.06 } }
BodyPose.REACTIONS.stormTurtle = { Loop = 1, { "stormShell", 0.16, "out" }, { "stormShell", 0.14, Add = { Waist = K(-6), Neck = K(-6) } } }
BodyPose.REACTIONS.stormPeep = { { "stormShell", 0.26, "out", Hold = 0.06, Add = { Waist = K(18), Neck = K(36), LArm = K(-20), RArm = K(-20) } }, { "stormShell", 0.14, "out", Hold = 0.08, Add = { Waist = K(18, 8), Neck = K(30, 34), LArm = K(-20), RArm = K(-20) } }, { "stormShell", 0.18, "out", Add = { Waist = K(18, -8), Neck = K(30, -34), LArm = K(-20), RArm = K(-20) } } }
BodyPose.REACTIONS.stormFlip = { Loop = 6, { "stormFly", 0.1, "out", Hop = 0.2 }, { "stormFlyBack", 0.5, Hop = 2.6, Add = { Root = K(360) } }, { "stormSat", 0.001 }, { "stormSat", 0.18, Hop = 0.4 }, { "stormSat", 0.2, Add = { Neck = K(6, 0, 20), Waist = K(0, 0, 6) } },
	{ "stormSat", 0.3, Add = { Neck = K(14, 0, -6) } }, { "stormSat", 0.3, Add = { Neck = K(4, 0, -22), Waist = K(0, 0, -6) } }, { "stormSat", 0.3, Add = { Neck = K(-8, 0, 4) } }, { "stormSat", 0.3, Add = { Neck = K(6, 0, 20), Waist = K(0, 0, 6) } } }
BodyPose.REACTIONS.stormJolt = { { "stormFlung", 0.42, "out", Hop = 1.7 }, { "stormSat", 0.06, "in" }, { "stormSat", 0.2, Hop = 0.35, Add = { Neck = K(20) } }, { "stormSat", 0.2, Add = { Neck = K(18) } } }

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

function World.Prepare(env: any)
	local set = Kit.Set(env, "Epic")
	local r: any = { set = set, bands = {}, junk = {}, puffs = {}, bolts = {} }
	env.Rare = r
	local n = if env.Phone then 7 else 9
	local y = 0
	for i = 1, n do
		local k = 0.3 * (if env.Phone then 1.44 else 1.315) ^ (i - 1)
		local high = 40 * k
		r.bands[i] = { p = set:Piece(if i % 2 == 0 then "BandB" else "BandA", { Scale = k, Color = WHITE:Lerp(LILAC, 0.2 + 0.4 * (i / n)) }), k = k, y = y + high * 0.42, from = 0.1 + 1.35 * (i - 1) / n, turn = (3.9 - 2.1 * i / n) * (if i % 3 == 0 then 1.18 else 1), a = i * 1.7 }
		y += high * 0.62
		r.bands[i].g = set:Piece("Gleam", { Scale = k, Color = RGB(226, 176, 255) }) -- the lightning wound round it: the storm is dark, this shows its turn
	end
	-- what it has torn out of the plain
	local kinds = { { "ColumnBroken", "Shared", 0.7 }, { "Drum", "Shared", 0.9 }, { "RockA", "Stage", 0.9 }, { "Column", "Shared", 0.6 }, { "RockC", "Stage", 1.3 }, { "Drum", "Shared", 0.7 }, { "RockB", "Stage", 1.1 } }
	for i = 1, if env.Phone then 8 else 15 do
		local c = kinds[i % #kinds + 1]
		r.junk[i] = { p = set:Piece(c[1], { World = c[2], Scale = c[3] * (0.8 + 0.5 * Kit.rnd(i)), Color = if c[2] == "Stage" then RGB(150, 140, 186) else RGB(196, 184, 224) }), a = i * 2.399, wide = 34 + 62 * Kit.rnd(i, 1), y = 14 + 150 * Kit.rnd(i, 2), from = 0.9 + 1.1 * Kit.rnd(i, 3),
			turn = 1.5 + 0.9 * Kit.rnd(i, 4), roll = 2 + 3 * Kit.rnd(i, 5) }
	end
	-- its light burns down in the joints of the stone; over them its light lies on the floor (2026-12-29: it was a smooth flat band on top of it)
	r.spiral = Hero.Floor(set, { "Spiral1", "Spiral2", "Spiral3", "Spiral4" }, RGB(112, 72, 210), RGB(206, 166, 255), -0.45, -0.06)
	r.swirl, r.swirlOn = set:Picture("Swirl", Vector2.new(84, 84), 1.7) -- rings of light with soft edges that turn and die down (drawn: as pieces they were flat bands)
	r.swirlOn[1].ImageTransparency = 1
	r.clouds = Hero.Clouds(set, { { -64, 30, -118, 1.2 }, { 22, 46, -176, 1.7 }, { 58, 24, -108, 0.9 }, { -18, 22, -216, 1.5 } }, Takes.Tone(env, RGB(176, 128, 236))) -- what is left of it drifts away
	-- inside, a bank of cloud lit from within hangs right over the shape that rides there, in place of the storm's dark roof, before which it was black
	-- on black. Neon, which comes out about three times as bright as its colour; the light and shade of the blocks are painted on them
	r.roof = {}
	for _, p in env.Plain.Storm do
		if env.Space:PointToObjectSpace(env.Plain.Home[p].Position).Y > 200 then
			table.insert(r.roof, p)
		end
	end
	r.heads = {}
	for i = 1, if env.Phone then 8 else 14 do
		local a, d = i * 2.399, 66 * math.sqrt((i - 0.5) / (if env.Phone then 8 else 14))
		r.heads[i] = { p = set:Piece(if i % 2 == 0 then "PuffA" else "PuffB", { World = "Shared", Scale = (if env.Phone then 3 else 2.4) + 0.4 * Kit.rnd(i, 7), Material = Enum.Material.Neon, Color = DARK }), at = V(d * math.sin(a), 166 + 8 * Kit.rnd(i, 5), -d * math.cos(a)), a = a }
	end
	r.lumps = {} -- (as many as a phone draws beside the rest)
	for i = 1, if env.Phone then 7 else 22 do
		r.lumps[i] = set:Piece(if i % 2 == 0 then "PuffA" else "PuffB", { World = "Shared", Color = WHITE:Lerp(if i % 3 == 0 then VIOLET else LILAC, 0.35 + 0.5 * Kit.rnd(i, 4)) })
	end
	r.near = set:Piece("Drum", { World = "Shared", Scale = 0.5, Color = RGB(196, 184, 224) }) -- the one that goes by the lens
	for i = 1, 3 do
		r.bolts[i] = RevealBolt.New(set:Part("BoltHome", V(0.2, 0.2, 0.2), CFrame.new(EYE), { Transparency = 1 }), { Forks = if env.Phone then 1 else 3 })
		r.bolts[i].Color(VIOLET)
	end
	r.tears = {} -- each a thin stroke that runs up and a broad one that opens in it
	for i = 1, 2 do
		r.tears[i] = { Thin = Shine.Bolt(set.Folder, env.At(EYE), env.At(EYE + V(0, 1, 0)), { Color = VIOLET, Width = 11, Forks = 2 }), Wide = Shine.Bolt(set.Folder, env.At(EYE), env.At(EYE + V(0, 1, 0)), { Color = VIOLET, Width = 26, Forks = 3, Glow = 1.5 }) }
	end
	for i = 1, if env.Phone then 8 else 16 do
		local a = i * 2.399
		r.puffs[i] = { p = set:Piece(if i % 2 == 0 then "PuffA" else "PuffB", { World = "Shared", Scale = 0.9 + 1.5 * Kit.rnd(i), Color = VIOLET:Lerp(LILAC, 0.25 + 0.6 * Kit.rnd(i, 1)) }), y = 30 + 180 * i / 16, dir = V(math.sin(a), 0.35 * Kit.rnd(i, 2), math.cos(a) * 0.9 + 0.25).Unit, far = 120 + 190 * Kit.rnd(i, 3) }
	end
	r.twin = env.Twin(42 / env.PetSize.Y, true)
	r.lamp = set:Lamp(60, LILAC, 0)
	set:Burst("Rip", {
		{ n = 34, spec = { tex = T.smoke, book = "once", life = NumberRange.new(1.2, 2.2), size = FXKit.seq({ 24, 70, 92 }), alpha = FXKit.fade(0.25, 0.05, 0.6), speed = NumberRange.new(50, 160), drag = 1.4, color = FXKit.cs(WHITE, LILAC, VIOLET), light = 0.35, influence = 0.4 } },
		{ n = 46, spec = { tex = T.shard, life = NumberRange.new(1, 2), size = FXKit.seq({ 6, 4, 0 }), alpha = FXKit.fade(0, 0.05, 0.6), speed = NumberRange.new(90, 260), drag = 1, accel = V(0, -60, 0), spin = NumberRange.new(-300, 300), color = FXKit.cs(WHITE, LILAC), brightness = 1.8 } },
	})
	r.blast = Hero.Glow(set, T.flare, LILAC, 3)
	set:Burst("Strike", FXKit.layers(FXKit.recipe.impact(6, 1), FXKit.recipe.embers(40, 60), FXKit.recipe.ring(2, 40, 0.5, true)))
	-- grit and rain flying past whoever stands before it
	r.grit = set:Stream("Grit", V(2, 12, 26), { tex = T.line, life = NumberRange.new(0.3, 0.5), size = FXKit.seq({ 1.6, 2.4 }), alpha = FXKit.fade(0.3, 0.1, 0.6), speed = NumberRange.new(70, 120), spread = Vector2.new(5, 5), dir = Enum.NormalId.Right, orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(0),
		color = FXKit.cs(LILAC, WHITE), light = 0.4, shape = Enum.ParticleEmitterShape.Box })
	r.dust = set:Stream("Dust", V(70, 6, 70), { tex = T.smoke, book = "once", life = NumberRange.new(1.2, 2.2), size = FXKit.seq({ 14, 34, 40 }), alpha = FXKit.fade(0.5, 0.15, 0.5), speed = NumberRange.new(10, 36), spread = Vector2.new(60, 60), color = FXKit.cs(LILAC, DARK), light = 0.1, influence = 0.8, shape = Enum.ParticleEmitterShape.Box })
	r.sparks = set:Stream("Sparks", V(50, 14, 40), { tex = T.ember, life = NumberRange.new(1.8, 3.2), size = FXKit.seq({ 0.3, 0.2, 0 }), alpha = FXKit.fade(0, 0.1, 0.5), speed = NumberRange.new(1, 4), accel = V(0, 1.6, 0), color = FXKit.cs(WHITE, LILAC, VIOLET), brightness = 2.4, shape = Enum.ParticleEmitterShape.Box })
	r.trail = set:Stream("Comet", V(1.6, 1.6, 1.6), { tex = T.ember, life = NumberRange.new(0.3, 0.55), size = FXKit.seq({ 2.6, 1.2, 0 }), alpha = FXKit.fade(0, 0.05, 0.4), speed = NumberRange.new(2, 8), color = FXKit.cs(WHITE, LILAC, VIOLET), brightness = 2.6 })
	env.Set.Preload({ "Thunder" })
	Takes.Far(env)
	Exits.Prepare(env, set, { Kind = "puff", Color = RGB(186, 130, 250), Clod = RGB(150, 128, 206), Land = "Strike", Hue = VIOLET, Bolts = LILAC })
end

function World.Film(env: any, short: boolean)
	local P = env.Marks.Pet
	local set, r, S = env.Rare.set, env.Rare, env.Set
	local h0, hl = Kit.Hero(env, 23, 1, 35, 0.44)
	local h1 = Kit.Hero(env, 9, 3, 35, 0.5)
	local t0, tl = Kit.Two(env, 16, 3, 35, 1.24)
	local t1 = Kit.Two(env, 7, 4, 35, 1.16)
	local f0, fl = Kit.Face(env, V(5.6, 0.2, -6.6), 60, 0.75, V(0, -0.15, 0))
	local f1 = Kit.Face(env, V(4.2, -0.4, -6), 68, 0.98)
	local x = env.Either(1, -1)
	local cues: { any } = {
		{ "grow", 0, Act = { "stormClaw", 0.25 }, Gaze = false, Do = function()
			env.Plain.Rain(1)
			env.Face("wince")
			env.Wings("fold")
			env.Tremble(0.7)
		end, Light = { GLOOM, 1.2 }, Sfx = "WhooshLow" },
		{ "grow", 0, Sfx = "TornadoLoop", Opts = { FadeIn = 1.4 } },
		{ "grow", 0.05, Sfx = "CueEpic", Land = { "tear", 1.2 } },
		{ "grow", 0.35, Sfx = "WhooshBig", Opts = { Land = 0.7 }, Shake = { 0.8, 1.6 } },
		{ "grow", 0.62, Do = function()
			env.Cloud.Hide()
		end },
		{ "grow", 0.62, Loose = true, Sfx = "HitSub", Do = function()
			env.Cloud.Pop(2)
		end },
		{ "grow", 1.2, Sfx = "RockDebris", Loose = true, Do = function()
			S.Strike(VIOLET, 12, 1)
		end },
		{ "grow", 1.25, Sfx = "HitThunder1" },
		{ "tower", 0, Shake = { 0.6, 2.2 }, Sfx = "WhooshLow", Opts = { Volume = 0.8 }, Do = function()
			Kit.OpenView(env, 62) -- the stones that stood there ride round in it now
		end },
		{ "tower", 0.55, Sfx = "HitThunder2", Loose = true, Do = function()
			S.Strike(VIOLET, 330, 1)
			r.boltAt = r.now
		end },
		{ "tower", 1.15, Sfx = "WhooshBy", Shake = { 1.6, 0.5 } },
		{ "tower", 1.7, Sfx = "HitThunder1", Opts = { Volume = 0.8 }, Loose = true, Do = function()
			S.Strike(LILAC, 40, 1)
			r.boltAt = r.now
		end },
		{ "inside", 0, Sfx = "SpiritCall", Do = function()
			if r.twin then
				env.PetShow(true, r.twin)
			end
		end },
		{ "inside", 0.95, Sfx = "MonsterBreath", Opts = { Volume = 0.6, Pitch = 1.3 } },
		{ "cling", -0.04, Act = { "stormTurtle", 0 }, Gaze = false, Do = function()
			env.Wings("fold", true) -- or they stand before the face
		end },
		{ "cling", 0, Sfx = "ClothRush", Do = function()
			env.Tremble(1)
			env.Face("wince")
		end },
		{ "cling", 0.1, Sfx = "RiserLong", Land = { "tear", 1.0 } },
		{ "cling", 0.55, Act = { "stormPeep", 0.25 }, Do = function()
			env.Face("awe")
		end },
		{ "tear", 0, Act = { "stormTurtle", 0.16 }, Gaze = V(12, 40, -86), Sfx = "HitGlass", Shake = { 1.2, 0.5 }, Do = function()
			if r.twin then
				env.PetShow(true, r.twin)
			end
		end },
		{ "tear", 0.5, Sfx = "HitGlass", Opts = { Pitch = 0.85 }, Shake = { 1.4, 0.5 } },
		{ "tear", 1.0, Sfx = "Hush", Opts = { For = 1.2 } }, -- the burst ends it
		{ "tear", 1.2, Sfx = "HitBraam", Shake = { 3.4, 1.4 }, Do = function()
			env.Plain.Rain(0)
			env.Sfx("TornadoLoop", { Stop = true })
			env.Tremble(0)
		end, Act = { if env.Calm then "stormJolt" else "stormFlip", 0.1 }, Gaze = false, Sky = Takes.Sky(env, "Thunder"), Light = { Takes.Light(env, AFTER), 0.9 } },
		{ "tear", 1.2, Sfx = "HitThunder1", Loose = true, Flash = { LILAC, 0.75 }, Do = function()
			set:Fire("Rip", EYE + V(0, 95, 0), nil, 1)
			env.Punch(0.14)
		end },
		{ "tear", 1.2, Sfx = "HitBoom" },
		{ "tear", 1.75, Do = function()
			if r.twin then
				env.PetShow(false, r.twin)
			end
		end },
		{ "strike", 0, Do = function()
			env.PetShow(true)
			env.PetAir(true)
			env.PetPose("lean", 1)
		end, Sfx = "WhooshFast", Gaze = function()
			return (r.petAt or P) + V(0, 1, 0)
		end },
		{ "strike", 0.42, Stay = true, Do = function()
			env.Wings("fold")
		end },
		{ "strike", 0.42, Do = function()
			env.PetAir(false)
		end, Act = { "stormJolt", 0.1 }, Sfx = "HitCrater", Shake = { 3, 0.7 } },
		{ "strike", 0.42, Loose = true, Sfx = "HitThunder2", Flash = { LILAC, 0.28 }, Do = function()
			local at = env.At(P + V(0, 0.3, 0))
			set:Fire("Strike", CFrame.new(P + V(0, 0.4, 0)), VIOLET, 1.2)
			env.Stage.Shockwave(at, VIOLET, 34, 0.6)
			for i = 1, 6 do
				local a = i * 1.05 + 0.3
				env.Stage.Bolt(at, env.At(V(13 * math.sin(a), 0.2, -13 * math.cos(a))), LILAC, 0.9)
			end
			S.Pebbles(3)
			S.Wave(VIOLET, 1, 240)
			env.Punch(0.12)
		end },
		{ "hero", 0.4, Sfx = "PetJoy" },
	}
	for _, at in FLASHES do
		table.insert(cues, { "inside", at, Sfx = if at == FLASHES[1] or at == FLASHES[3] then "HitThunder1" else "HitThunder2", Opts = { Volume = 0.75 }, Shake = { 1, 0.3 } })
	end
	return PLAN:Film(env, short, {
		Cards = "hero",
		Exits = Exits,
		Arrive = { "strike" },
		Shots = {
			grow = { Mm = { 30, 22 }, Hand = 0.7, Roll = { 0, -4 }, Cam = { V(-12.5, 1.4, 12), V(-14.5, 1.8, 15), V(-17, 2.4, 21) }, Look = { V(-2, 3, -8), V(8, 22, -86), V(12, 52, -88) } },
			tower = { Mm = 20, Hand = 0.35, Roll = { 4 * x, -3 * x }, Cam = if x > 0 then { V(-30, 2.6, 52), V(-23, 3.2, 70), V(-12, 4, 90) } else { V(30, 2.6, 44), V(22, 3, 58), V(10, 3.6, 74) }, Look = { V(6, 74, -92), V(8, 92, -92) } },
			inside = { Mm = { 24, 20 }, Hand = 0.8, Roll = { -55, 35 }, Cam = { EYE + V(1, 5, 6), EYE + V(-2, 16, 4) }, Look = function() -- on what rides round up there: it left the picture
				return env.At((r.rideAt or EYE + V(0, 90, -6)) + V(0, 12, 0))
			end },
			cling = { Mm = { 60, 68 }, Hand = 0.9, Soft = 0.35, Cam = { f0, f1 }, Look = fl },
			tear = { Grade = { Contrast = 0.12, Saturation = 0.06, In = 0.8 }, Mm = { 26, 22 }, Hand = 0.6, Cam = { V(-14, 1.8, 19), V(-15, 2.2, 23), V(-17, 3, 31) }, Look = { V(12, 52, -88), V(9, 33, -84), V(6, 30, -80) } },
			strike = { Mm = 28, Hand = 0.9, Ease = "Out", Cam = { V(7.4, 1, 13), V(8.6, 1.7, 18) }, Look = { V(0, 5, -2), V(-0.8, 2.8, 0) } },
			hero = { Mm = 35, Hand = 0.12, Ease = "Out", Cam = { h0, h1 }, Look = hl },
			two = { Mm = 35, Hand = 0.1, Ease = "Out", Cam = { t0, t1 }, Look = tl },
		},
		Slow = { { "tear", 0.98, Speed = 0.16, For = 0.95, In = 0.08, Out = 0.05 }, { "strike", 0.26, Speed = 0.35, For = 0.3, In = 0.05, Out = 0.05 } },
		Cues = cues,
	})
end

function World.Step(env: any, film: any, dt: number)
	local r, S = env.Rare, env.Set
	local set = r.set
	local w, shot = PLAN:Now(film, env.Short, dt)
	local P = env.Marks.Pet
	r.now = w
	set:Clock(film.Speed)

	-- the cloud rolls out on the plain and is the cyclone's foot
	if w < 0.75 then
		local go = Kit.smooth(w, 0.05, 0.68)
		env.Cloud.At(CFrame.new(EYE.X * go, 1 + 5 * go, EYE.Z * go) * CFrame.Angles(0, 9 * go * go, 0.3 * math.sin(w * 14)))
		env.Cloud.Show(env.Color, 1)
		env.Cloud.Leak(6, 5, 0.6 * (1 - go))
	end

	-- the storeys: each grows out of the one under it and leans a little further
	local torn = math.max(0, w - BURST)
	local shudder = Kit.smooth(w, AT.tear, BURST) * (if torn > 0 then 0 else 1)
	for i, b in r.bands do
		local up = Kit.back(w, b.from, b.from + 0.5, 1.6)
		if w <= b.from or torn > 1.3 then
			set:Hide(b.p)
			set:Hide(b.g)
			continue
		end
		local sway = 0.55 * b.k * i
		local off = V(sway * math.sin(w * 1.25 + i * 0.55), 0, sway * math.cos(w * 1.05 + i * 0.6))
		local wide = 1 + 0.9 * Kit.out(torn, 0, 1.3, 2) + 0.05 * shudder * math.sin(w * 60 + i * 2)
		local size = V(up * wide, up * (1 - 0.35 * Kit.seg(torn, 0, 1.2)), up * wide)
		set:Size(b.p, size)
		set:Size(b.g, size)
		local at = CFrame.new(EYE + V(0, b.y * math.min(1, up) + 26 * torn * (i / #r.bands), 0) + off) * CFrame.Angles(0.05 * math.sin(w * 1.3 + i), b.a - b.turn * w * (1 + 0.6 * shudder), 0.05 * math.cos(w * 1.1 + i))
		set:Put(b.p, at)
		b.p.Part.Transparency = Kit.smooth(torn, 0.15, 1.2)
		local run = if env.Calm then 0.6 else math.max(0, math.sin(w * 4.2 - i * 0.75)) -- it runs up the storm
		set:Put(b.g, at)
		b.g.Part.Transparency = math.max(0.5 - 0.5 * run * run, Kit.smooth(torn, 0, 0.35))
	end

	-- the rubble rides round it, then is thrown off
	for i, q in r.junk do
		if w < q.from or torn > 1.6 then
			set:Hide(q.p)
			continue
		end
		if shot == "inside" and i % 7 ~= 0 and i % 7 ~= 3 then -- the drums and the rocks are in there too, close to the wall and never right before the lens
			local b = r.bands[math.min(5 + i % (#r.bands - 4), #r.bands)]
			local a, wide = q.a + 2.6 * w, (30 + 2 * Kit.rnd(i, 1)) * b.k
			set:Size(q.p, 0.2 + 0.12 * b.k)
			set:Put(q.p, CFrame.new(EYE + V(math.sin(a) * wide, b.y + 8 * math.sin(w * 1.9 + i), -math.cos(a) * wide)) * CFrame.Angles(w * q.roll * 0.5, w * q.roll * 0.4 + i, w * 0.6))
			continue
		end
		set:Size(q.p, 1)
		local up = Kit.out(w, q.from, q.from + 1.6, 2)
		local a = q.a + q.turn * w
		local wide = (q.wide + 0.16 * q.y) * (1.25 - 0.25 * up) + 190 * torn
		local y = -8 + (q.y + 6 * math.sin(w * 1.2 + i)) * up - 40 * torn * torn
		set:Put(q.p, CFrame.new(EYE + V(math.sin(a) * wide, y, -math.cos(a) * wide)) * CFrame.Angles(w * q.roll * 0.5, w * q.roll * 0.4 + i, w * 0.6))
	end
	local by = Kit.seg(w, AT.tower + 0.75, AT.tower + 1.5)
	if by > 0 and by < 1 and not env.Calm then -- (right past the lens: not for Reduced Motion)
		set:Put(r.near, CFrame.new(V(46, 58, -20):Lerp(V(-12, 5, 92), by) + V(0, 14 * by * (1 - by), 0)) * CFrame.Angles(by * 9, 1 + by * 5, by * 7))
	else
		set:Hide(r.near)
	end

	-- lightning: in its flank from outside, right overhead from inside
	local lit, shown = 0, { 0, 0, 0 }
	local function strike(n: number, id: number, f: number, from: Vector3, to: Vector3) -- one shape a strike; points from the cyclone's foot
		shown[n] = f
		if r.bolts[n].Id ~= id then
			r.bolts[n].Id = id
			r.bolts[n].At(from, to, 1.5, V(0, -0.2, 1))
		end
	end
	local function flash(t: number): number
		return if t < 0 then 0 elseif t < 0.07 then 1 elseif t < 0.12 then 0.2 elseif t < 0.2 then 0.9 else math.max(0, 0.6 - (t - 0.2) * 3)
	end
	if shot == "inside" then
		for i, at in if env.Calm then {} else FLASHES do -- (Reduced Motion: a dim light in there that stays)
			local f = flash(w - AT.inside - at)
			lit = math.max(lit, f)
			if f > 0 then
				local a = i * 2.1
				strike(i % 3 + 1, i, f, V(34 * math.sin(a), 200, -34 * math.cos(a)), V(26 * math.sin(a + 0.9), 46, -26 * math.cos(a + 0.9)))
			end
		end
	else
		local f = flash(w - (r.boltAt or -9))
		lit = 0.5 * f
		if f > 0 and shot == "tower" and not env.Calm then
			for i = 1, 3 do
				strike(i, r.boltAt, f, V(46 * i - 88, 190, 50), V(46 * i - 88 + 22 * (i - 2), 14 + 10 * i, 58))
			end
		end
	end
	for i, b in r.bolts do
		b.Show(shown[i])
	end
	r.lamp.Light.Brightness = (if shot == "inside" then (if env.Calm then 1.2 else 0.9) + 1.2 * lit else 0) + (if shot == "tear" and torn == 0 then 1.8 * shudder else 0)
	set:Put(r.lamp, CFrame.new(EYE + (if shot == "inside" then V(0, 40, 0) else V(-6, 30, 40))))

	-- what rides in it: a black shape as big as a house
	if r.twin then
		if shot == "inside" then
			local a = 1.5 + 3 * (w - AT.inside)
			local at = V(EYE.X + 11 * math.sin(a), 92 + 5 * math.sin(w * 3), EYE.Z - 11 * math.cos(a))
			r.rideAt = at
			env.PetAt(CFrame.lookAt(at, at + V(math.cos(a), 0, math.sin(a))) * CFrame.Angles(0, 0, 0.5), r.twin)
		else
			local out = Kit.into(w, BURST - 0.1, BURST + 0.7, 2)
			local at = V(EYE.X, 72 + 6 * math.sin(w * 2), EYE.Z + 42 * out)
			env.PetAt(CFrame.lookAt(at, at + V(-0.3, 0, 1)), r.twin)
		end
	end

	local within = shot == "inside"
	if (r.roofIn ~= nil) ~= within then -- (put back before S.Open below, which takes the whole storm away once it is gone)
		local home = r.roofIn
		r.roofIn = if within then r.roof[1] and r.roof[1].Parent else nil
		for _, p in r.roof do
			p.Parent = if within then nil else home
		end
	end
	for i, q in r.heads do
		if within then
			set:Put(q.p, CFrame.new(EYE + q.at) * CFrame.Angles(math.pi / 2 + 0.3 * math.sin(i), q.a + 0.7 * w, 0.3 * math.cos(i)))
			if q.p.Part then
				q.p.Part.Color = RGB(104, 78, 146):Lerp(RGB(150, 130, 184), math.clamp(0.3 + 0.3 * math.sin(i * 2 + 2 * w) + 0.35 * lit, 0, 1))
			end
		else
			set:Hide(q.p)
		end
	end
	for i, p in r.lumps do -- lumps of cloud that crowd the wall on the way up, so that it is no smooth slab
		if within then
			local b = r.bands[math.min(3 + i % (#r.bands - 2), #r.bands)]
			local a = i * 2.399 - b.turn * w
			set:Size(p, (0.72 + 0.4 * Kit.rnd(i, 6)) * b.k)
			set:Put(p, CFrame.new(EYE + V(36 * b.k * math.sin(a), b.y + 12 * b.k * math.sin(i * 1.9), -36 * b.k * math.cos(a))) * CFrame.Angles(i, a, i * 0.7))
		else
			set:Hide(p)
		end
	end

	-- the two tears of light
	local ends = 1 - Kit.smooth(w, BURST + 0.05, BURST + 0.4)
	for i, b in r.tears do
		local from = AT.tear + 0.5 * (i - 1) + 0.02
		local open = Kit.out(w, from, from + 0.14, 2) * 0.35 + 0.75 * Kit.into(w, from + 0.1, BURST, 3)
		if w > from and ends > 0 and w < AT.strike then
			-- they run up its flank, which leans out over the player
			local foot = CFrame.new(EYE + V(if i == 1 then -9 else 15, 3, 22)) * CFrame.Angles(0.46, 0, if i == 1 then 0.16 else -0.2)
			local a, z = env.At(foot.Position), env.At(foot * V(0, 190 * Kit.out(w, from, from + 0.18, 2), 0))
			b.Thin.At(a, z)
			b.Wide.At(a, z)
			b.Thin.Show(ends)
			b.Wide.Show(open * ends)
		else
			b.Thin.Show(0)
			b.Wide.Show(0)
		end
	end
	for _, q in r.puffs do
		if torn > 0 and torn < 2.6 then
			local u = Kit.out(torn, 0, 2.6, 3)
			set:Put(q.p, CFrame.new(EYE + V(0, q.y, 0) + q.dir * q.far * u) * CFrame.Angles(u * 2, q.y + u * 2, u))
			q.p.Part.Transparency = Kit.smooth(torn, 1, 2.6)
		else
			set:Hide(q.p)
		end
	end
	Hero.Shine(set, r.blast, EYE + V(0, 95, 40), 120 + 460 * Kit.out(torn, 0, 0.7), if torn > 0 then Kit.into(torn, 0.02, 0.75, 1.3) else 1)
	S.Open(Kit.smooth(w, BURST - 0.05, AT.strike + 0.9), LILAC)
	S.Still = false -- the only tier whose world begins inside the storm
	S.Glow(if within then VIOLET:Lerp(LILAC, 0.3) else VIOLET, if within then 0.82 + 0.1 * lit else 0.18 * Kit.smooth(w, 0.3, 1.4) * (1 - Kit.smooth(w, BURST, BURST + 0.5)) + 0.4 * lit)
	S.Paint("Far", Takes.Tone(env, LILAC), Kit.smooth(w, BURST, AT.strike + 0.5))
	S.Paint("Ground", RGB(150, 128, 206), 0.6 * Kit.smooth(w, BURST, AT.strike + 0.4))
	S.Paint("Water", RGB(150, 110, 236), Kit.smooth(w, BURST, AT.strike + 0.4))

	-- down like a bolt
	local own = not Exits.Step(env, set, w - AT.strike)
	local land = if own then LAND else AT.strike + r.exit.Land
	if own and w >= AT.strike then
		local u = Kit.seg(w, AT.strike + 0.02, LAND)
		local from = V(24, 74, -58)
		local at = from:Lerp(P, u) + V(0, 7 * u * (1 - u), 0)
		if u < 1 then
			Hero.Place(env, at, (P - from).Unit:Lerp(V(0, 0, 1), Kit.smooth(u, 0.75, 1)))
		else
			Hero.Place(env, P + V(0, Hero.Bounce(w, LAND, 0.5), 0))
		end
		set:Put(r.trail, CFrame.new(at + V(0, env.PetSize.Y * 0.5, 0)))
	end
	set:Rate(r.trail, if own and w > AT.strike and w < LAND then 110 else 0)
	Hero.Drift(env, set, r.clouds, w, Kit.smooth(w, BURST + 0.2, BURST + 1.4))
	Hero.Run(env, set, r.spiral, w, Kit.smooth(w, land - 0.02, land + 0.4)) -- its strike lights the spiral the cyclone ground into the rock
	if w > land - 0.02 then -- it runs out from under the pet, white hot, turns, and dies down to a glow that breathes
		local t = w - land + 0.02
		set:Lay(r.swirl, P * V(1, 0, 1), 84 * (0.3 + 0.7 * Kit.out(t, 0, 0.5, 2.4)), if env.Calm then 0 else 0.5 * t)
		r.swirlOn[1].ImageTransparency = 1 - Kit.seg(t, 0, 0.06) * (0.3 + 0.06 * math.sin(w * 2.6) + 0.42 * math.exp(-1.5 * t))
	end
	-- the player crawls away from it, towards the lens, and is dragged back all the same; faces it, is shoved back and flung
	local push = if w < AT.tower then 2.4 * Kit.smooth(w, 0.3, AT.tower) else 1.6 + 4.6 * Kit.out(w, BURST, BURST + 0.7) - 6.2 * Kit.smooth(w, AT.strike - 0.02, AT.strike)
	local to = if w < AT.tower then V(-2, 0, 16) elseif w < AT.strike then V(EYE.X, 0, EYE.Z) else V(0, 0, 0)
	local A = env.Marks.Avatar
	env.AvatarAt(CFrame.lookAt(A, to) * CFrame.new(0, 0, math.max(0, push)))

	set:Put(r.grit, CFrame.new(-26, 5, -2) * CFrame.Angles(0, 0.35, 0))
	set:Rate(r.grit, if w > 0.4 and torn == 0 and (shot == "grow" or shot == "cling" or shot == "tear") then 46 else 0)
	set:Put(r.dust, CFrame.new(EYE + V(0, 3, 0)))
	set:Rate(r.dust, if w > 0.4 and torn == 0 and shot ~= "inside" then 16 else 0)
	set:Put(r.sparks, CFrame.new(-2, 6, -8))
	set:Rate(r.sparks, if w > land then 18 else 0)
	set:Flush()
end

function World.Clean(env: any)
	Kit.Clean(env)
	env.Rare = nil
end

return World
