--!strict
-- Ascended: the lost feather goes home. Everything here goes up. The storm cloud with the pet in it floats off by itself, a great white
-- feather lifts out of the grass and will not be caught; under the player's foot a step of pearl lights up in the empty air, then the
-- next, round and round, out through the storm. Above it is a deep blue noon with stars in it, and in it hangs a bud of six folded wings
-- with one gap. He holds the feather up, it flies home, and the wings open pair by pair; at the third the pet stands in their middle.
-- A white pet on white would be lost: the sky and the floor behind it are dark blue, and the wings stand in the shade.
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new
local RGB = Color3.fromRGB

local PLAN = Kit.Plan({
	{ "lift", 2.4, 1.3 },
	{ "steps", 2.3 },
	{ "climb", 2.4 },
	{ "above", 2.7, 1.5 },
	{ "give", 2.0 },
	{ "open", 3.0, 2.5 },
	{ "hero", 2.7, 2.7 },
	{ "two", 4.7, 3.25 },
})
local AT = PLAN.At
local PAIRS = { AT.open + 0.15, AT.open + 0.8, AT.open + 1.5 } -- the wings: up, to the sides, down
local SNAP = AT.open + 1.95
local HOME = AT.give + 1.62 -- the feather is in its place
local PEARL, PALE, BLUE = RGB(255, 255, 255), RGB(206, 232, 255), RGB(120, 190, 255)
local FAR = 1000 -- how far off the six wings are, studs
local SHADE = { hero = RGB(156, 174, 226), two = RGB(156, 174, 226) } -- darker behind the pet: it must not be lost in them
-- a wing: its arm goes this many degrees round from straight up when it is open; shut, it stands in the bud
local ARM, SHUT = { 27, 77, 126 }, { 3, 9, 15 }
local LOST = 5 -- the feather of the first wing that was missing
-- the stair winds round the place the cloud rose from
local ROUND, TURN, RISE = 13, 0.235, 1.42

-- his moves in this world: he claps after the feather as after a fly, runs up the air with his arms out, has to push down on his knees, gives
-- the feather up on his toes, and shows with his arms what each pair of wings does (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.riseOpen = { Waist = K(10), Neck = K(24), LArm = K(136, 0, -46), RArm = K(136, 0, 46), LElbow = K(12), RElbow = K(12), LLeg = K(-6, 0, -8), RLeg = K(16, 0, 8), LKnee = K(-20), RKnee = K(-46) }
BodyPose.POSES.riseClap = { Waist = K(14), Neck = K(30), LArm = K(160, 0, 14), RArm = K(160, 0, -14), LElbow = K(10), RElbow = K(10), LLeg = K(-10, 0, -6), RLeg = K(-10, 0, 6), LKnee = K(-42), RKnee = K(-42) }
BodyPose.POSES.riseHands = { RootDrop = V(0.06), Waist = K(-18), Neck = K(-28), LArm = K(62, 0, 10), RArm = K(62, 0, -10), LElbow = K(62), RElbow = K(62), LLeg = K(22, 0, -6), RLeg = K(18, 0, 6), LKnee = K(-38), RKnee = K(-34) }
BodyPose.POSES.riseStepL = { Waist = K(-10, 8), Neck = K(16), LArm = K(-22, 0, -48), RArm = K(74, 0, 40), LElbow = K(26), RElbow = K(16), LLeg = K(84, 0, -4), RLeg = K(-10, 0, 4), LKnee = K(-84), RKnee = K(-10) }
BodyPose.POSES.riseStepR = { Waist = K(-10, -8), Neck = K(16), LArm = K(74, 0, -40), RArm = K(-22, 0, 48), LElbow = K(16), RElbow = K(26), LLeg = K(-10, 0, -4), RLeg = K(84, 0, 4), LKnee = K(-10), RKnee = K(-84) }
BodyPose.POSES.risePushL = { RootDrop = V(0.04), Waist = K(-40, 6), Neck = K(30, 0, 8), LArm = K(50, 0, 8), RArm = K(6, 0, 26), LElbow = K(16), RElbow = K(12), LLeg = K(82, 0, -4), RLeg = K(-6, 0, 4), LKnee = K(-88), RKnee = K(-12) }
BodyPose.POSES.risePushR = { RootDrop = V(0.04), Waist = K(-40, -6), Neck = K(30, 0, -8), LArm = K(6, 0, -26), RArm = K(50, 0, -8), LElbow = K(12), RElbow = K(16), LLeg = K(-6, 0, -4), RLeg = K(82, 0, 4), LKnee = K(-12), RKnee = K(-88) }
BodyPose.POSES.riseCatch = { Waist = K(8), Neck = K(26), LArm = K(112, 0, 2), RArm = K(112, 0, -2), LElbow = K(34), RElbow = K(34), LLeg = K(-4, 0, -7), RLeg = K(8, 0, 7), LKnee = K(-4), RKnee = K(-16) }
BodyPose.POSES.riseGive = { RootDrop = V(-0.14), Waist = K(12), Neck = K(34), LArm = K(172, 0, 9), RArm = K(172, 0, -9), LElbow = K(3), RElbow = K(3), LLeg = K(-4, 0, -2), RLeg = K(-4, 0, 2) }
BodyPose.POSES.riseUp = { RootDrop = V(-0.1), Waist = K(8), Neck = K(20), LArm = K(168, 0, -30), RArm = K(168, 0, 30), LElbow = K(2), RElbow = K(2), LLeg = K(0, 0, -5), RLeg = K(0, 0, 5) }
BodyPose.POSES.riseSide = { Waist = K(10), Neck = K(14), LArm = K(4, 0, -94), RArm = K(4, 0, 94), LElbow = K(2), RElbow = K(2), LLeg = K(0, 0, -14), RLeg = K(0, 0, 14) }
BodyPose.POSES.riseDown = { RootDrop = V(0.02), Waist = K(16), Neck = K(28), LArm = K(-24, 0, -42), RArm = K(-24, 0, 42), LElbow = K(2), RElbow = K(2), LLeg = K(-2, 0, -20), RLeg = K(-2, 0, 20) }
BodyPose.REACTIONS.riseFly = { Loop = 1, { "riseOpen", 0.2, "out" }, { "riseClap", 0.12, "in", Hop = 0.9 }, { "riseHands", 0.24, "over", Hold = 0.16 } }
BodyPose.REACTIONS.riseRun = { Loop = 1, { "riseStepL", 0.31, "out" }, { "riseStepR", 0.31, "out" } }
BodyPose.REACTIONS.risePuff = { Loop = 1, { "risePushL", 0.43, "out" }, { "risePushR", 0.43, "out" } }
BodyPose.REACTIONS.riseHold = { Loop = 2, { "riseCatch", 0.24, "over" }, { "riseCatch", 0.5, Add = { Waist = K(0, 0, 4), Neck = K(0, 0, 7) } }, { "riseCatch", 0.5, Add = { Waist = K(0, 0, -4), Neck = K(0, 0, -7) } } }
BodyPose.REACTIONS.riseOffer = { Loop = 3, { "spring", 0.16, "out" }, { "riseGive", 0.3, "over" }, { "riseGive", 0.2, Add = { LArm = K(4), RArm = K(-4), Waist = K(0, 0, 4) } }, { "riseGive", 0.2, Add = { LArm = K(-4), RArm = K(4), Waist = K(0, 0, -4) } } }

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

function World.Prepare(env: any)
	local set = Kit.Set(env, "Ascended")
	Kit.NoFar(env)
	local r: any = { set = set, steps = {}, wings = {}, puffs = {}, high = {}, size = {} }
	env.Rare = r
	r.stair = if env.Phone then 9 else 14 -- how many steps stand behind him before they come apart
	for i = 0, r.stair + 2 do
		r.steps[i] = { p = set:Piece("Step", { Scale = 0.62 }), glow = set:Piece("StepGlow", { Scale = 0.62 }) }
	end
	r.feather = set:Piece("Plume", { Scale = 0.056 })
	r.floor = set:Piece("Terrace", { Shadow = false })
	r.under = set:Piece("TerraceCloud", {})
	for i = 1, if env.Phone then 6 else 11 do -- clouds the terrace swims among, all below its rim; the rest of that sea is in the sky's picture
		local a = i * 2.4 + 0.5
		local d = 96 + 74 * Kit.rnd(i, 1)
		r.puffs[i] = { p = set:Piece(if i % 2 == 0 then "PuffA" else "PuffB", { World = "Shared", Scale = 2.6 + 2.4 * Kit.rnd(i, 2), Color = RGB(214, 228, 255) }), at = V(math.sin(a) * d, -46 - 16 * Kit.rnd(i, 3), math.cos(a) * d), a = i * 1.3 }
	end
	r.gate = {}
	-- the lid of the storm he comes out through: heaps of soft blocks well under the lens (five large lumps right beside it showed one bare blue side each)
	local lid = if env.Phone then 12 else 21
	for i = 1, lid do
		local a = (i + 0.5 * Kit.rnd(i, 5)) / lid * math.tau
		local d, k = 25 + 9 * Kit.rnd(i, 6) + 5 * (i % 2), Kit.rnd(i, 7)
		r.gate[i] = { p = set:Piece(if i % 2 == 0 then "PuffA" else "PuffB", { World = "Shared", Scale = 0.55 + 0.45 * k, Material = Enum.Material.Neon, Color = RGB(100, 110, 138):Lerp(RGB(124, 132, 154), Kit.rnd(i, 8)) }), at = V(math.sin(a) * d, 45 + 9 * k + 3 * (i % 2), math.cos(a) * d), a = i * 2.1 }
	end
	local plumes = if env.Phone then 5 else 7
	for pair = 1, 3 do
		for _, side in { -1, 1 } do
			local wing = { pair = pair, side = side, arm = set:Piece("Covert", { Far = true, Scale = 2.05 }), plumes = {} }
			for i = 1, plumes do
				wing.plumes[i] = set:Piece("Plume", { Far = true, Scale = 2.05 })
			end
			table.insert(r.wings, wing)
		end
	end
	r.lost = math.min(LOST, plumes - 1)

	set:Burst("Lit", { -- a step wakes under his foot
		{ n = 1, spec = { tex = T.ringHd, life = NumberRange.new(0.45), size = FXKit.seq({ 1.5, 7, 9 }), alpha = FXKit.fade(0.1, 0.05, 0.5), speed = NumberRange.new(0.01), orient = Enum.ParticleOrientation.VelocityPerpendicular, color = FXKit.cs(BLUE) } },
		{ n = 7, spec = { tex = T.star4, life = NumberRange.new(0.4, 0.8), size = FXKit.seq({ 0, 0.5, 0 }), alpha = FXKit.fade(0, 0.1, 0.5), speed = NumberRange.new(3, 8), drag = 2, spread = Vector2.new(70, 70), color = FXKit.cs(PEARL, BLUE), brightness = 2 } },
	})
	set:Burst("Moult", { { n = 9, spec = { tex = T.feather, life = NumberRange.new(0.9, 1.6), size = FXKit.seq({ 0.7, 1.1, 0.9, 0 }), alpha = FXKit.fade(0, 0.05, 0.4), speed = NumberRange.new(2, 7), drag = 1.5, accel = V(0, 9, 0), spread = Vector2.new(180, 180),
		spin = NumberRange.new(-120, 120), color = FXKit.cs(PEARL, PALE), light = 0.2 } } })
	set:Burst("Home", { -- the feather is back in its place, a thousand studs away
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.5), size = FXKit.seq({ 4, 26, 6 }), alpha = FXKit.fade(0, 0.1, 0.6), color = FXKit.hot(BLUE) } },
		{ n = 22, spec = { tex = T.star4, life = NumberRange.new(0.8, 1.5), size = FXKit.seq({ 0.4, 2.2, 0 }), alpha = FXKit.fade(0, 0.05, 0.5), speed = NumberRange.new(14, 46), drag = 1.6, color = FXKit.cs(PEARL, BLUE), brightness = 2.2 } },
	})
	set:Burst("Crown", { -- all the feathers of the bud go up at once
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.32), size = FXKit.seq({ 8, 34, 10 }), alpha = FXKit.fade(0, 0.1, 0.6), color = FXKit.hot(BLUE) } },
		{ n = 46, spec = { tex = T.feather, life = NumberRange.new(1.8, 3.4), size = FXKit.seq({ 0.8, 1.7, 1.4, 0 }), alpha = FXKit.fade(0, 0.05, 0.4), speed = NumberRange.new(22, 58), drag = 1.5, accel = V(0, 7, 0), spread = Vector2.new(74, 74),
			spin = NumberRange.new(-140, 140), color = FXKit.cs(PEARL, PALE), light = 0.2 } },
		{ n = 30, spec = { tex = T.star4, life = NumberRange.new(1, 2.4), size = FXKit.seq({ 0.3, 1.4, 0.7, 0 }), alpha = FXKit.fade(0, 0.05, 0.5), speed = NumberRange.new(20, 74), drag = 1.7, spread = Vector2.new(100, 100), color = FXKit.cs(PEARL, BLUE), brightness = 2.2 } },
	})
	set:Burst("Land", FXKit.recipe.impact(8, 0.8))
	-- feathers rise where others would fall
	r.down = set:Stream("Rise", V(90, 2, 70), { tex = T.feather, life = NumberRange.new(4, 6.5), size = FXKit.seq({ 0, 0.8, 0.8, 0 }), alpha = FXKit.fade(0, 0.1, 0.3), speed = NumberRange.new(3, 6), accel = V(0, 0.8, 0), dir = Enum.NormalId.Top,
		spread = Vector2.new(16, 16), spin = NumberRange.new(-50, 50), color = FXKit.cs(PEARL, PALE), light = 0.2 })
	r.glint = set:Stream("Glint", V(110, 44, 90), { tex = T.twinkle, book = "loop", life = NumberRange.new(1.6, 3.2), size = FXKit.seq({ 0, 0.6, 0 }), alpha = FXKit.fade(0.05, 0.2, 0.4), speed = NumberRange.new(0.3, 1.2), accel = V(0, 0.6, 0), color = FXKit.cs(PEARL, BLUE), brightness = 1.8 })
	r.lamp = set:Lamp(40, RGB(226, 240, 255), 0)
	Kit.Preload(env, { "Zenith" }, { "RimAscended" })
	set:Edge("Ascended")
end

-- the top of step i, and the way the stair goes on from there
local function step(env: any, i: number): (Vector3, Vector3)
	local A = env.Marks.Avatar
	local a = math.atan2(A.X, A.Z) + TURN * i
	return V(math.sin(a) * ROUND, RISE * i, math.cos(a) * ROUND), V(math.cos(a), 0, -math.sin(a))
end

-- which step he is on at second w: 0 = still on the ground
local function onStep(w: number): number
	if w < AT.climb then
		return math.max(0, (w - AT.steps - 0.55) / 0.31)
	end
	return 29 + (w - AT.climb) / 0.43
end

function World.Film(env: any, short: boolean)
	local A, P = env.Marks.Avatar, env.Marks.Pet
	local set, r = env.Rare.set, env.Rare
	local toPet = (V(P.X, 0, P.Z) - V(A.X, 0, A.Z)).Unit
	local head = Kit.Head(env)
	local mid = Kit.PetMid(env)
	local s0 = step(env, 0)
	local two, twoLook = Kit.Two(env, 4, -4.3, 30, Kit.Room(env))
	local hero0, heroLook0 = Kit.Hero(env, 30, -1, 26, 0.38)
	local hero1, heroLook1 = Kit.Hero(env, -7, -4.4, 26, 0.46)
	local above = V(-7, 5.6, 40)
	local give = A + V(3.4, 0.9, 13)
	local open = V(1.5, 1.6, 31)
	-- the six wings stand behind the pet for each lens: how high, and how large (a share of the picture's height)
	local function behind(shot: string, cam: Vector3, at: number, mm: number, share: number, first: Vector3?)
		r.behind[shot] = Kit.Behind(env, cam, first)
		local far = (V(P.X, 0, P.Z) - V(cam.X, 0, cam.Z)).Magnitude
		r.high[shot] = cam.Y + (at - cam.Y) * (far + FAR) / far
		r.size[shot] = share * 24 / mm * (far + FAR) / 960
	end
	r.behind = {}
	behind("above", above, 11.5, 22, 0.86)
	behind("give", give, 10.5, 24, 0.9)
	behind("open", open, 7.5, 24, 1.02)
	behind("hero", hero1, P.Y + env.PetSize.Y * 0.62, 26, 1.0, hero0)
	behind("two", two, P.Y + env.PetSize.Y * 0.62, 31, 0.86)
	local climbing = step(env, 32)
	return PLAN:Film(env, short, {
		Cards = "hero",
		Faces = true,
		Bed = "BedStars",
		Music = { "CueHero", "open", 1.95 },
		Shots = {
			lift = { Cam = { A + V(6.5, 1.0, 11.5), A + V(5.2, 1.7, 12.5) }, Look = { A + V(2.4, 2.6, 0), A + V(2.2, 5.2, 0) }, Mm = 22, Hand = 0.12, Ease = "InOut" },
			steps = { Cam = { V(-15, 2.2, 33), V(-7, 8.5, 37) }, Look = { s0 + V(1, 4, 1), s0 + V(9.5, 11, 5) }, Mm = 27, Hand = 0.14, Ease = "Linear" },
			climb = { Cam = { climbing * V(0.2, 1, 0.2) + V(0, 19, 4), climbing * V(0.2, 1, 0.2) + V(0, 40, 3) }, Look = { climbing * V(0.6, 1, 0.6), climbing * V(0.4, 1, 0.4) + V(0, 6, 0) }, Mm = 24, Roll = { -8, 6 }, Hand = 0.1, Ease = "Linear" },
			above = { Cam = { V(-20, -10, 94), V(-12, 9, 62), above }, Look = { V(-8, 8, 0), V(-3, 13, 0), V(-3.5, 9.5, 0) }, Mm = 22, Ease = "Out", Hand = 0.06 },
			give = { Cam = { give, give + V(0.8, 0.3, 1.6) }, Look = { head + V(1.2, 2, 0), head + V(2.6, 3.4, 0) }, Mm = 24, Ease = "InOut", Hand = 0.08 },
			open = { Cam = { open + V(-3, 0.8, 5), open }, Look = { V(-2.2, 7.2, 0), V(-1.6, 6.4, 0) }, Mm = 24, Ease = "Out", Hand = 0.08 },
			hero = { Cam = { hero0, hero1 }, Look = { heroLook0, heroLook1 }, Mm = 26, Ease = "Out", Hand = 0.05 },
			two = { Cam = { two + V(3.2, 0.4, 0), two }, Look = twoLook, Mm = 31, Ease = "Out", Hand = 0.05 },
		},
		Slow = { { "open", 1.56, Speed = 0.2, For = 1.1, In = 0.06, Out = 0.12 } },
		Cues = {
			{ "lift", 0, Sfx = "FeatherFlutter", Act = { "rest", 0.3 }, Do = function()
				env.Face("awe")
				env.AvatarAt(CFrame.lookAt(A, A + V(0.75, 0, 0.6)))
				env.Plain.Rain(0.5, 0.4)
				env.Wings("fold")
			end, Gaze = function()
				return r.featherAt
			end, Light = { { Brightness = 1.7, Ambient = RGB(96, 106, 140), OutdoorAmbient = RGB(126, 140, 178), AtmosphereDensity = 0.22, AtmosphereColor = RGB(150, 172, 214) }, 0.8 } },
			{ "lift", 0.2, Sfx = "HarpNote", Opts = { Speed = 0.75 } },
			{ "lift", 0.95, Only = "Whole", Act = { "riseFly", 0.12 }, Do = function()
				env.Face("awe")
			end },
			{ "lift", 1.27, Only = "Whole", Loose = true, Sfx = "FeatherPat" },
			{ "steps", 0, Act = { "riseFly", 0.1 }, Do = function()
				env.Face("awe")
				env.Plain.Rain(0)
			end },
			{ "steps", 0.55, Act = { "riseRun", 0.1 }, Do = function()
				env.Face("laugh")
				env.Wings("open")
			end },
			{ "climb", 0, Act = { "risePuff", 0.1 }, Gaze = false, Sfx = "SwellRush", Land = { "above", 0.12 }, Do = function()
				env.Face("wince")
				env.Wings("fold")
			end },
			{ "climb", 0.9, Loose = true, Sfx = "BreathPuff", Opts = { Volume = 0.7 } },
			{ "climb", 1.75, Loose = true, Sfx = "BreathPuff", Opts = { Volume = 0.8, Speed = 0.92 } },
			{ "above", 0, Loose = true, Flash = { PEARL, 0.95 }, Sfx = "CloudShatter", Opts = { Volume = 0.7 } },
			{ "above", 0, Ahead = 0.12, Sky = "Zenith" },
			{ "above", 0, Act = { "riseUp", 0.05 }, Do = function()
				env.Face("awe")
				env.Plain.Show(false)
				env.Plain.Rain(0)
				Kit.OpenView(env, 130)
				env.Cloud.At(nil)
				r.top = true
			end, Light = { { Brightness = 1.3, Ambient = RGB(100, 108, 138), OutdoorAmbient = RGB(128, 138, 172), ClockTime = 14, AtmosphereDensity = 0, AtmosphereColor = RGB(120, 170, 240) }, 0.05 } },
			{ "above", 0.1, Sfx = "ChoirSwell", Opts = { Volume = 0.8 } },
			{ "above", 0.62, Loose = true, Sfx = "GlassStep", Shake = { 0.4, 0.2 }, Do = function()
				set:Fire("Lit", CFrame.new(A + V(0, 0.15, 0)))
			end },
			{ "above", 0.8, Act = { "riseHold", 0.2 }, Gaze = function()
				return r.featherAt
			end, Do = function()
				env.Face("laugh")
				env.AvatarAt(CFrame.lookAt(A, A + V(0.5, 0, 0.8)))
			end },
			{ "above", 1.7, Only = "Whole", Gaze = V(0, 130, -400), Do = function() -- only now does he see what hangs over him
				env.Face("awe")
			end },
			{ "give", 0, Act = { "riseOffer", 0.15 }, Gaze = false, Sfx = "ClothRush", Do = function()
				env.Face("awe")
				env.AvatarAt(CFrame.lookAt(A, A + V(0.55, 0, -0.8)))
			end },
			{ "give", 0.78, Sfx = "SparkleRise" },
			{ "give", 1.62, Loose = true, Sfx = "BellToll", Opts = { Speed = 1.5, Volume = 0.6 }, Shake = { 0.4, 0.4 }, Do = function()
				r.docked = true
			end },
			{ "open", 0, Act = { "riseUp", 0.24 }, Gaze = false, Sfx = "WingUnfurl", Opts = { Speed = 0.7 }, Do = function()
				env.Face("awe")
				env.Wings("fold")
				env.AvatarAt(CFrame.lookAt(A, A + V(0.8, 0, -0.6)))
			end },
			{ "open", 0.25, Sfx = "HarpGliss", Opts = { Speed = 0.84 } },
			{ "open", 0.3, Loose = true, Shake = { 0.7, 0.4 } },
			{ "open", 0.72, Act = { "riseSide", 0.2 }, Sfx = "WingUnfurl", Opts = { Speed = 0.6 } },
			{ "open", 0.95, Loose = true, Sfx = "HitMagic", Opts = { Volume = 0.6 }, Shake = { 1, 0.4 } },
			{ "open", 1.36, Sfx = "WingUnfurl", Opts = { Speed = 0.5, Volume = 1.2 }, Do = function()
				env.PetAt(CFrame.lookAt(P, P + V(-0.3, 0, 1)))
				env.PetShow(true)
				env.PetBlack(true, PALE)
				env.PetPose("sit", 1.4)
			end },
			{ "open", 1.4, Loose = true, Sfx = "CloudShatter", Do = function()
				env.Cloud.Pop(1)
			end },
			{ "open", 1.5, Act = { "riseDown", 0.2 }, Do = function()
				env.Wings("open")
			end },
			{ "open", 1.92, Loose = true, Flash = { PALE, 0.5 }, Sfx = "ChoirHit", Shake = { 1.8, 0.8 }, Do = function()
				set:Fire("Crown", mid)
				set:Fire("Land", CFrame.new(P), BLUE, 1.2)
			end },
			{ "open", 1.95, Do = function()
				env.Face("laugh")
				env.PetBlack(false)
				env.PetPose("perk", 1.6)
				env.Cloud.Hide()
			end },
			{ "hero", 0, Do = function()
				env.AvatarAt(CFrame.lookAt(A, A + (toPet + V(0, 0, 0.5)).Unit))
			end },
			{ "hero", 0.6, Sfx = "PetJoy" },
		},
	})
end

function World.Step(env: any, film: any, dt: number)
	local r = env.Rare
	local set = r.set
	local w, shot = PLAN:Now(film, env.Short, dt)
	local A, P = env.Marks.Avatar, env.Marks.Pet
	set:Clock(film.Speed)

	-- the cloud goes first, without a push
	local up = Kit.smooth(w, AT.lift + 0.3, AT.steps + 1.6)
	if not r.top then
		Kit.Raise(env, (if shot == "climb" then 150 else 26 * up * up) + 0.3 * math.sin(w * 1.7))
	end

	-- the stair: each step is there just before his foot is, and comes apart when he is some way on
	local c = onStep(w)
	local stair = (shot == "steps" or shot == "climb") and not r.top
	local n = #r.steps + 1
	local foot = math.floor(c)
	for j = 0, n - 1 do
		local q = r.steps[j]
		local i = j + n * math.ceil((foot - r.stair - j) / n) -- the one step of this piece that can stand now
		local come = Kit.back(c, i - 0.5, i - 0.05, 1.6)
		if stair and i >= 1 and come > 0.02 and c < i + r.stair then
			local at, on = step(env, i)
			local cf = CFrame.lookAt(at + V(0, -1.6 * (1 - come), 0), at + V(0, -1.6 * (1 - come), 0) + on) * CFrame.Angles(0, math.pi / 2, 0)
			set:Put(q.p, cf)
			set:Put(q.glow, cf)
			if q.i ~= i then
				q.i = i
				if i > 1 and i > foot - 1 then
					set:Fire("Lit", CFrame.new(at + V(0, 0.1, 0)))
					env.Sfx("GlassStep", { Speed = 0.8 + 0.06 * (i % 12), Volume = 0.8 })
				end
			end
		else
			if stair and q.i == i and c >= i + r.stair then
				q.i = nil
				table.insert(set.Queue, { name = "Moult", at = (step(env, i)) })
			end
			set:Hide(q.p)
			set:Hide(q.glow)
		end
	end
	for _, q in r.gate do
		if shot == "climb" then
			set:Put(q.p, CFrame.new(q.at + V(0, 0.8 * math.sin(w * 1.1 + q.a), 0)) * CFrame.Angles(0, q.a, 0))
		else
			set:Hide(q.p)
		end
	end

	-- where he is
	if stair then
		local f = c - foot
		local at, on = step(env, foot)
		local to = step(env, foot + 1)
		if foot == 0 then
			at = A
		end
		local go = Kit.smooth(f, 0, 0.7)
		if c <= 0 then
			env.AvatarAt(CFrame.lookAt(A, A + V(0.75, 0, 0.6)))
		else
			env.AvatarAt(CFrame.lookAt(at:Lerp(to, go) + V(0, 0.7 * math.sin(math.pi * go), 0), at:Lerp(to, go) + V(0, 0.7 * math.sin(math.pi * go), 0) + on))
		end
	elseif shot == "above" and w < AT.above + 0.66 then -- out of the clouds, over the rim and down on both feet
		local t = Kit.seg(w, AT.above, AT.above + 0.62)
		env.AvatarAt(CFrame.lookAt(A, A + V(0.6, 0, 0.7)) + V(-7 * (1 - t), 26 * t * (1 - t) - 13 * (1 - t) ^ 2, 5 * (1 - t)))
	end

	-- the terrace
	if r.top then
		set:Put(r.floor, CFrame.new())
		set:Put(r.under, CFrame.new())
		for i, q in r.puffs do
			set:Put(q.p, CFrame.new(q.at + V(3 * math.sin(w * 0.4 + i), 1.5 * math.sin(w * 0.7 + i * 2), 0)) * CFrame.Angles(0, q.a, 0))
		end
	end

	-- the six wings
	local stage: CFrame? = r.behind[shot]
	local k = (r.size[shot] or 1)
	local first = r.wings[2]
	if stage and r.top then
		local bloom = Kit.smooth(w, PAIRS[1], PAIRS[1] + 0.8)
		local heart = stage * CFrame.new(0, r.high[shot] - 70 * k * (1 - bloom), -FAR)
		local shake = if w < PAIRS[1] then Kit.Surge(w, HOME, 0.05, 3) * math.sin(w * 40) else 0
		for z, q in r.wings do
			local t = PAIRS[q.pair]
			local o = Kit.back(w, t, t + 0.5, 1.3)
			local breath = math.sin(w * 1.1 - q.pair * 0.8) * (if o > 0.9 then 1.6 else 0.5)
			local deg = Kit.lerp(SHUT[q.pair], ARM[q.pair], o) + breath + 2.4 * shake
			local a = math.rad(deg)
			local s = q.side
			-- the arm points `deg` round from straight up, the feathers hang from it on the side further round
			local x, y = V(s * math.sin(a), math.cos(a), 0), V(-s * math.cos(a), math.sin(a), 0)
			local root = heart * CFrame.new(x * (Kit.lerp(4, 58, o) * k) + V(0, 0, ({ -14, 0, 14 })[q.pair] * k))
			local wing = root * CFrame.fromMatrix(Vector3.zero, x, y)
			local tint = SHADE[shot] or PEARL
			local flash = math.clamp(Kit.Surge(w, t + 0.25, 0.2, 2.4), 0, 1)
			local lit = tint:Lerp(PEARL, flash)
			set:Size(q.arm, k)
			set:Put(q.arm, wing * CFrame.new(0, 0, s * 9 * k))
			if q.arm.Part then
				q.arm.Part.Color = lit
			end
			local m = #q.plumes
			for i, p in q.plumes do
				local u = (i - 1) / (m - 1) -- 0 = next to the body, 1 = the tip of the wing
				local phi = Kit.lerp(-2 - 3 * (1 - u), Kit.lerp(-88, -7, u ^ 0.8), o) + breath * (0.6 - u)
				local long = Kit.lerp(0.62, 1, math.sin(math.min(u * 1.25, 1) * math.pi / 2))
				local cf = wing * CFrame.new(Kit.lerp(6, 130, u * Kit.lerp(0.5, 1, o)) * k, -4 * k, s * (u - 0.5) * 16 * k) * CFrame.Angles(0, 0, math.rad(phi - 90))
				if q == first and i == r.lost and w < HOME then
					r.gap = cf -- its place is empty until he gives the feather back
					r.gapSize = k * long
				else
					set:Size(p, V(k * (0.94 + 0.2 * o), k * long, k))
					set:Put(p, cf)
					if p.Part then
						p.Part.Color = lit
					end
				end
			end
		end
		if r.docked and not r.told then
			r.told = true
			local near = Kit.Head(env) + (r.gap.Position - Kit.Head(env)).Unit * 60
			set:Fire("Home", near)
		end
	else
		for _, q in r.wings do
			set:Hide(q.arm)
			for _, p in q.plumes do
				set:Hide(p)
			end
		end
	end

	-- the feather: out of the grass, always one arm's length ahead, into his hands, and home
	local lost = first.plumes[r.lost]
	if shot == "lift" then
		local t = w - AT.lift
		local rise = Kit.smooth(t, 0.15, 2.4)
		local at = A + V(3.9 + 0.9 * math.sin(t * 2.2), 0.9 + 6.4 * rise * rise, 3.4 - 1.2 * rise)
		r.featherAt = at
		set:Put(r.feather, CFrame.new(at) * CFrame.Angles(0.3 + 0.35 * math.sin(t * 2.6), t * 1.1, math.rad(-62) + math.rad(58) * rise + 0.3 * math.sin(t * 2.2)))
	elseif stair then
		local at, on = step(env, c + 2.6)
		at += V(0, 5.2 + 0.7 * math.sin(w * 3), 0)
		r.featherAt = at
		set:Put(r.feather, CFrame.lookAt(at, at + on) * CFrame.Angles(0.5 + 0.3 * math.sin(w * 2.6), w * 1.6, 0.4 * math.sin(w * 2.1)))
	elseif shot == "above" then
		local down = Kit.smooth(w, AT.above + 0.5, AT.above + 1.05)
		local hold = (Kit.Hand(env) + Kit.Hand(env, true)) / 2 + V(0, 0.3, 0)
		r.featherAt = (A + V(1.6, 13, 1)):Lerp(hold, down)
		set:Put(r.feather, CFrame.new(r.featherAt) * CFrame.Angles(0.2 * math.sin(w * 2), 1.4 * (1 - down), math.rad(-34) + (1 - down) * 0.9 * math.sin(w * 3)))
	elseif shot == "give" and w < AT.give + 0.75 then
		local hold = (Kit.Hand(env) + Kit.Hand(env, true)) / 2
		r.featherAt = hold + V(0, 0.1, 0)
		r.from = hold
		set:Put(r.feather, CFrame.new(r.featherAt) * CFrame.Angles(0, 0.3, 0))
	else
		set:Hide(r.feather)
	end
	if shot == "give" and w >= AT.give + 0.75 and w < HOME and r.gap and r.from then
		-- far things are drawn nearer to the lens: near and far lie on one straight way for the eye, so it only seems to shrink
		local u = Kit.smooth(w, AT.give + 0.75, HOME)
		local size = Kit.lerp(0.056 / 2.05, r.gapSize, u ^ 5)
		local gap: CFrame = r.gap
		local at = r.from:Lerp(gap.Position, u ^ 5) + V(0, 5 * math.sin(math.pi * u), 0)
		set:Size(lost, size)
		set:Put(lost, CFrame.new(at) * CFrame.new():Lerp(gap.Rotation, u) * CFrame.Angles(0, (1 - u) * 5, 0))
	elseif shot == "give" and w < HOME then
		set:Hide(lost)
	end

	set:Put(r.down, CFrame.new(0, -3, -6))
	set:Rate(r.down, if r.top then (if w > SNAP then 16 else 8) else 0)
	set:Put(r.glint, CFrame.new(0, 20, -10))
	set:Rate(r.glint, if r.top then 14 else 0)
	-- a cool light from the lens' side on the pet's chest: its shaded side stays apart from the sky
	set:Put(r.lamp, CFrame.new(P + V(-4, 5 + env.PetSize.Y, 9 + env.PetSize.Z)))
	r.lamp.Light.Brightness = if w > SNAP then 0.5 else 0
	set:Grow(Kit.back(w, AT.above + 0.35, AT.above + 0.7, 1.6), w * 0.012)
	set.Reach = 480
	set:Flush(film)
end

function World.Clean(env: any)
	Kit.Clean(env)
	env.Rare = nil
end

return World
