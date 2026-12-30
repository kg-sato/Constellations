--!strict
-- Eternal: time. A pebble lifts off the ground in ticks; then everything runs backwards: rubble flies up, the crater heals, the
-- fallen temple stands again, the storm un-breaks, only the player goes on as before. The healed ground is a clock face, rings and hands as tall as mountains
-- turn behind it, every move of the player leaves an after-image. At twelve it stops. Then time slams forward, and the pet
-- arrives out of all its hours at once.
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new

local PLAN = Kit.Plan({
	{ "tick", 1.6 },
	{ "reverse", 2.8, 1.6 },
	{ "dial", 2.2 },
	{ "rings", 2.8 },
	{ "echo", 1.5 },
	{ "stop", 0.9 },
	{ "slam", 2.4, 2.1 },
	{ "face", 1.3 },
	{ "hero", 2.6, 2.6 },
	{ "two", 4.8, 3.35 },
})
local AT = PLAN.At
local SNAP = AT.slam + 1.2
local TICK = 0.38 -- the lens's own seconds round the pet
local CRIMSON, HOT, GOLD = Color3.fromRGB(255, 70, 74), Color3.fromRGB(255, 214, 160), Color3.fromRGB(255, 190, 96)

-- where the great clock stands at second w: turns, backwards below zero, whole numbers at twelve
local function clock(w: number): number
	if w < AT.reverse then
		return -math.floor(w * 5) / 60
	elseif w < AT.dial then
		return -0.13 - 1.6 * Kit.into(w, AT.reverse, AT.dial, 1.8)
	elseif w < AT.rings then
		return -2 - Kit.smooth(w, AT.dial + 0.1, AT.dial + 1.9)
	elseif w < AT.stop then
		return -3 - Kit.out(w, AT.rings, AT.stop, 1.5)
	elseif w < AT.slam + 0.1 then
		return -4
	end
	return -4 + 9 * Kit.out(w, AT.slam + 0.1, SNAP + 0.3, 2.4) + math.max(0, w - SNAP) * 0.01
end

-- his moves in this world, all of them in ticks: he comes up with the pebble like a hand of a clock, walks on while all runs backwards, tells the
-- hours with his arms, taps at his wrist as at a watch that has stopped, and hurries to catch up with time (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.hourBent = { RootDrop = V(0.02), Waist = K(-50), Neck = K(20, 0, 12), LArm = K(62, 0, -2), RArm = K(62, 0, 2), LElbow = K(4), RElbow = K(4), LLeg = K(34, 0, -8), RLeg = K(34, 0, 8), LKnee = K(-50), RKnee = K(-50) }
BodyPose.POSES.hourStepL = { Waist = K(-4, 6), LArm = K(-34, 0, -6), RArm = K(38, 0, 6), LElbow = K(20), RElbow = K(34), LLeg = K(36), RLeg = K(-26), LKnee = K(-8), RKnee = K(-34) }
BodyPose.POSES.hourStepR = { Waist = K(-4, -6), LArm = K(38, 0, -6), RArm = K(-34, 0, 6), LElbow = K(34), RElbow = K(20), LLeg = K(-26), RLeg = K(36), LKnee = K(-34), RKnee = K(-8) }
BodyPose.POSES.hourUp = { Waist = K(24), Neck = K(30), LArm = K(-24, 0, -14), RArm = K(-24, 0, 14), LElbow = K(6), RElbow = K(6), LLeg = K(-4, 0, -5), RLeg = K(-4, 0, 5) }
BodyPose.POSES.hourDial = { Waist = K(2), Neck = K(4), LArm = K(0, 0, -158), RArm = K(0, 0, 22), LElbow = K(2), RElbow = K(2), LLeg = K(0, 0, -4), RLeg = K(0, 0, 4) }
BodyPose.POSES.hourWatch = { Root = K(0, -44), Waist = K(-8), Neck = K(-24, 12), LArm = K(14, -60, -6), RArm = K(30, 50), LElbow = K(88), RElbow = K(92), LLeg = K(6, 0, -6), RLeg = K(6, 0, 6), LKnee = K(-10), RKnee = K(-10) }
BodyPose.POSES.hourBrake = { Root = K(28), Waist = K(-20), Neck = K(-4), LArm = K(92, 0, -14), RArm = K(92, 0, 14), LElbow = K(8), RElbow = K(8), LLeg = K(22, 0, -9), RLeg = K(8, 0, 9), LKnee = K(-8), RKnee = K(-14) }
BodyPose.POSES.hourDaze = { RootDrop = V(-0.08), Waist = K(-8), Neck = K(-8), LArm = K(12, 0, -26), RArm = K(12, 0, 26), LElbow = K(24), RElbow = K(24), LLeg = K(8, 0, -9), RLeg = K(-4, 0, 9), LKnee = K(-14), RKnee = K(-6) }
BodyPose.REACTIONS.hourRise = { { "hourBent", 0.08, "over", Hold = 0.22 }, { "hourBent", 0.06, "over", Hold = 0.24, Add = { Waist = K(14), Neck = K(0, 0, -24), LArm = K(-16), RArm = K(-16), LLeg = K(-8), RLeg = K(-8), LKnee = K(12), RKnee = K(12) } }, { "hourBent", 0.06, "over", Hold = 0.24, Add = { Waist = K(30), LArm = K(-34), RArm = K(-34), LLeg = K(-18), RLeg = K(-18), LKnee = K(27), RKnee = K(27) } },
	{ "hourBent", 0.06, "over", Hold = 0.24, Add = { Waist = K(46), Neck = K(4, 0, -24), LArm = K(-54), RArm = K(-54), LLeg = K(-28), RLeg = K(-28), LKnee = K(42), RKnee = K(42) } }, { "hourBent", 0.06, "over", Add = { Waist = K(60), Neck = K(10), LArm = K(-70, 0, -10), RArm = K(-70, 0, 10), LLeg = K(-36), RLeg = K(-36), LKnee = K(50), RKnee = K(50) } } }
BodyPose.REACTIONS.hourWalk = { Loop = 1, { "hourStepL", 0.24 }, { "hourStepR", 0.24 } }
BodyPose.REACTIONS.hourHands = { Loop = 1, { "hourDial", 0.05, "over", Hold = 0.07 }, { "hourDial", 0.05, "over", Hold = 0.07, Add = { LArm = K(0, 0, 34), RArm = K(0, 0, 34) } }, { "hourDial", 0.05, "over", Hold = 0.07, Add = { LArm = K(0, 0, 68), RArm = K(0, 0, 68) } }, { "hourDial", 0.05, "over", Hold = 0.07, Add = { LArm = K(0, 0, 102), RArm = K(0, 0, 102) } },
	{ "hourDial", 0.05, "over", Hold = 0.07, Add = { LArm = K(0, 0, 136), RArm = K(0, 0, 136) } }, { "hourDial", 0.05, "over", Hold = 0.07, Add = { LArm = K(0, 0, 102), RArm = K(0, 0, 102) } }, { "hourDial", 0.05, "over", Hold = 0.07, Add = { LArm = K(0, 0, 68), RArm = K(0, 0, 68) } }, { "hourDial", 0.05, "over", Hold = 0.07, Add = { LArm = K(0, 0, 34), RArm = K(0, 0, 34) } } }
BodyPose.REACTIONS.hourSelf = { { "hourWatch", 0.16, "out", Add = { RArm = K(20, -4), RElbow = K(16) } }, { "hourWatch", 0.06, "in" }, { "hourWatch", 0.08, Add = { RArm = K(20, -4), RElbow = K(16) } }, { "hourWatch", 0.06, "in" }, { "hourWatch", 0.08, Add = { RArm = K(20, -4), RElbow = K(16) } }, { "hourWatch", 0.06, "in" },
	{ "hourWatch", 0.16, "out", Add = { Waist = K(12), Neck = K(42, -10), RArm = K(-20), RElbow = K(-50) } } } -- taps at his wrist as at a watch that has stopped, and looks up at the sky
BodyPose.REACTIONS.hourCatch = { { "hourStepL", 0.06 }, { "hourStepR", 0.07 }, { "hourStepL", 0.07 }, { "hourStepR", 0.07 }, { "hourStepL", 0.07 }, { "hourStepR", 0.07 }, { "hourStepL", 0.07 }, { "hourStepR", 0.07 }, { "hourBrake", 0.14, "out" }, { "hourBrake", 0.5, Add = { Root = K(-8), LArm = K(-20), RArm = K(-20) } } }
BodyPose.REACTIONS.hourShake = { { "hourDaze", 0.08, "out", Add = { Neck = K(0, 38) } }, { "hourDaze", 0.11, Add = { Neck = K(0, -38) } }, { "hourDaze", 0.1, Add = { Neck = K(0, 32) } }, { "hourDaze", 0.1, Add = { Neck = K(0, -26) } }, { "hourDaze", 0.1, Add = { Neck = K(0, 16) } }, { "hourDaze", 0.2, "out", Hold = 0.1, Add = { Neck = K(14), Waist = K(6) } }, { "hourDaze", 0.3, "out", Add = { Neck = K(14, 0, 12), Waist = K(8) } } }

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

function World.Prepare(env: any)
	local set = Kit.Set(env, "Eternal")
	Kit.NoFar(env)
	local r: any = { set = set }
	env.Rare = r
	r.rings = {
		{ p = set:Piece("ClockRing", { Far = true, Scale = 4.3 }), tilt = CFrame.Angles(0, 0, 0), k = 1, at = V(0, 330, -940) },
		{ p = set:Piece("ClockRing", { Far = true, Scale = 3.0, Color = Color3.fromRGB(255, 214, 190) }), tilt = CFrame.Angles(0.42, 0.7, 0), k = -1.6, spin = true, at = V(0, 330, -940) },
		{ p = set:Piece("Gear", { Far = true, Scale = 2.6, Color = Color3.fromRGB(255, 220, 200) }), tilt = CFrame.Angles(0, 0.55, 0), k = 2.4, at = V(-560, 120, -720) },
		{ p = set:Piece("Gear", { Far = true, Scale = 3.4, Color = Color3.fromRGB(230, 180, 170) }), tilt = CFrame.Angles(0, -0.5, 0), k = -1.8, at = V(640, 300, -900) },
		{ p = set:Piece("Gear", { Far = true, Scale = 1.7 }), tilt = CFrame.Angles(0, -0.7, 0), k = 3.4, at = V(400, 40, -560) },
	}
	r.long, r.short = set:Piece("HandLong", { Far = true, Scale = 4.1 }), set:Piece("HandShort", { Far = true, Scale = 4.1 })
	r.sweep = set:Piece("HandGreat", { Scale = 2.4 })
	r.works = set:Piece("Works", { Color = Color3.fromRGB(226, 206, 206) }) -- plates of metal under the great dial: the painted sky's blurred floor lay there
	r.dial = set:Piece("Dial", { Color = Color3.fromRGB(110, 20, 24) })
	r.floorLong, r.floorShort = set:Piece("HandLong", { Scale = 0.92 }), set:Piece("HandShort", { Scale = 0.92 })
	r.plain = set:Piece("Plain", { World = "Stage", Color = Color3.fromRGB(112, 54, 66) })
	r.core = set:Piece("Core", { World = "Stage", Color = Color3.fromRGB(120, 58, 70), Shadow = true })
	r.paving = set:Piece("Paving", { World = "Floors", Color = Color3.fromRGB(158, 84, 92) })
	-- the fallen temple of the shared plain: backwards every drum goes up again onto the nearest column that is broken off, one that
	-- has none left rolls back past the lens, and the leaning columns stand straight
	r.temple = {}
	local inv, broken = env.Space:Inverse(), {} :: { CFrame }
	for _, part in env.Plain.Columns do
		if part.Name == "ColumnBroken" then
			table.insert(broken, inv * env.Plain.Home[part] * CFrame.new(0, part.Size.Y * 0.38, 0))
		end
	end
	for i, part in env.Plain.Columns do
		local from: CFrame = inv * env.Plain.Home[part]
		if part.Name == "Drum" then
			local best, near = nil, 120
			for n, cf in broken do
				local d = (V(cf.X, 0, cf.Z) - V(from.X, 0, from.Z)).Magnitude
				if d < near then
					best, near = n, d
				end
			end
			local foot = if best then table.remove(broken, best).Position else Vector3.zero
			table.insert(r.temple, { part = part, from = from, roll = best == nil, to = CFrame.new(foot + V(0, part.Size.X * 0.5, 0)) * CFrame.Angles(0, i, 0) * CFrame.Angles(0, 0, -math.pi / 2), arc = 14 + near * 0.2, late = 0.1 + 0.4 * Kit.rnd(i, 15) })
		elseif part.Name == "Column" then
			local foot = (from * CFrame.new(0, -part.Size.Y / 2, 0)).Position
			table.insert(r.temple, { part = part, from = from, to = CFrame.new(foot + V(0, part.Size.Y / 2, 0)) * CFrame.Angles(0, select(2, from:ToOrientation()), 0), arc = 0, late = 0.3 + 0.5 * Kit.rnd(i, 15) })
		end
	end
	r.bolts = { set:Piece("Bolt", { World = "Secret", Scale = 1.5, Color = Color3.fromRGB(255, 200, 220) }), set:Piece("Bolt", { World = "Secret", Scale = 1.9, Color = Color3.fromRGB(255, 200, 220) }) }
	-- loose stones: the first one ticks up before the lens, the others hang in the air until time goes on
	r.rocks = {}
	for i = 1, 18 do
		local a, d = Kit.rnd(i, 1) * math.pi * 2, 8 + Kit.rnd(i, 2) * 46
		r.rocks[i] = { p = set:Piece(({ "RockA", "RockB", "RockC" })[i % 3 + 1], { World = "Stage", Scale = 0.05 + Kit.rnd(i, 3) * 0.16, Shadow = true }), at = V(math.cos(a) * d, 0, math.sin(a) * d + 2), h = 3 + Kit.rnd(i, 4) * 22,
			spin = V(Kit.rnd(i, 5) - 0.5, Kit.rnd(i, 6) - 0.5, Kit.rnd(i, 7) - 0.5) * 3 }
	end
	r.pebble = set:Piece("RockA", { World = "Stage", Scale = 0.05, Shadow = true })
	-- after-images: some of the player, some of the pet, one for each second hour
	local ghost = { Material = Enum.Material.Neon, Color = Color3.fromRGB(158, 116, 70), Transparency = 0.45 } -- gold: a red one is lost on the red ground
	r.me = {}
	for i = 1, if env.Phone then 2 else 4 do
		r.me[i] = set:Copy(env.Avatar.Model, { Material = Enum.Material.Neon, Color = CRIMSON:Lerp(GOLD, i / 5), Transparency = 0.38 + i * 0.09 })
	end
	r.hours = {}
	for i = 1, if env.Phone then 4 else 6 do
		r.hours[i] = set:Copy(env.Pet, ghost)
	end
	r.hist, r.head = {}, 0 -- where the player's parts were in the last frames
	for f = 1, 40 do
		r.hist[f] = table.create(#(r.me[1] or {}))
	end

	set:Burst("Hour", { { n = 6, spec = { tex = T.ember, life = NumberRange.new(0.4, 0.9), size = FXKit.seq({ 3.4, 2, 0 }), alpha = FXKit.fade(0, 0.05, 0.4), speed = NumberRange.new(10, 40), drag = 2, accel = V(0, 20, 0),
		spread = Vector2.new(40, 40), color = FXKit.cs(HOT, CRIMSON), brightness = 2.5 } }, { n = 1, spec = { tex = T.flare, life = NumberRange.new(0.4), size = FXKit.seq({ 8, 26, 10 }), alpha = FXKit.fade(0.1, 0.1, 0.6), color = FXKit.cs(HOT) } } })
	set:Burst("Slam", {
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.36), size = FXKit.seq({ 12, 46, 16 }), alpha = FXKit.fade(0, 0.1, 0.6), color = FXKit.hot(CRIMSON) } },
		{ n = 60, spec = { tex = T.ember, life = NumberRange.new(1.2, 2.8), size = FXKit.seq({ 1.6, 1.1, 0 }), alpha = FXKit.fade(0, 0.04, 0.5), speed = NumberRange.new(40, 120), drag = 2.2, accel = V(0, -8, 0), color = FXKit.cs(HOT, GOLD, CRIMSON), brightness = 2.4 } },
		{ n = 4, spec = { tex = T.gear or T.star4, life = NumberRange.new(1.2, 1.9), size = FXKit.seq({ 1.6, 3.4, 2.6 }), alpha = FXKit.fade(0.1, 0.06, 0.5), speed = NumberRange.new(30, 64), drag = 1.8, spin = NumberRange.new(-260, 260), color = FXKit.cs(GOLD, Color3.fromRGB(196, 104, 48)), light = 0.15 } },
		{ n = 16, spec = { tex = T.smoke, book = "once", life = NumberRange.new(1, 1.8), size = FXKit.seq({ 8, 22, 28 }), alpha = FXKit.fade(0.5, 0.05, 0.6), speed = NumberRange.new(30, 60), drag = 3, color = FXKit.cs(Color3.fromRGB(196, 60, 60)), light = 0.3 } },
	})
	set:Burst("Land", FXKit.recipe.impact(8, 0.9))
	-- sand that runs upward out of the ground
	r.sand = set:Stream("Sand", V(150, 1, 150), { tex = T.spark or T.glow, life = NumberRange.new(2.4, 4), size = FXKit.seq({ 0.5, 0.42, 0 }), alpha = FXKit.fade(0.05, 0.05, 0.3), speed = NumberRange.new(9, 24), spread = Vector2.new(4, 4),
		accel = V(0, 7, 0), color = FXKit.cs(GOLD, HOT), brightness = 1.6, shape = Enum.ParticleEmitterShape.Box })
	r.near = set:Stream("Near", V(26, 1, 12), { tex = T.spark or T.glow, life = NumberRange.new(1.2, 2.2), size = FXKit.seq({ 0.16, 0.14, 0 }), alpha = FXKit.fade(0, 0.05, 0.3), speed = NumberRange.new(2, 7), spread = Vector2.new(5, 5),
		color = FXKit.cs(HOT, GOLD), brightness = 1.6, shape = Enum.ParticleEmitterShape.Box })
	Kit.Preload(env, { "Hours" }, { "RimEternal" })
	set:Edge("Eternal")
end

function World.Film(env: any, short: boolean)
	local A, P, C = env.Marks.Avatar, env.Marks.Pet, env.Marks.Cloud
	local set, r = env.Rare.set, env.Rare
	local toPet = (V(P.X, 0, P.Z) - V(A.X, 0, A.Z)).Unit
	local two, twoLook = Kit.Two(env, -4, -4.3, 30, Kit.Room(env))
	-- the lens goes round the pet like the hand of a clock: six ticks, and between them it stands still
	local hero, heroLook = Kit.Track(env, function(): number
		return r.w
	end, 27, AT.two, function(w: number): (number, number, number)
		local k = math.clamp((w - AT.hero) / TICK, 0, 6)
		local n = math.floor(k) + Kit.back(k % 1, 0, 0.36, 1.6)
		return 45 - 5.5 * n, -0.66 * n, 0.38 + 0.0133 * n
	end)
	local face0, faceLook = Kit.Face(env, V(6.4, -1.2, 5), 75, 0.55, V(0, 0.1, 0))
	local face1 = Kit.Face(env, V(5.4, -1.3, 5.4), 75, 0.62)
	r.behind = { hero = Kit.Behind(env, (Kit.Hero(env, 12, -4, 27, 0.46))), two = Kit.Behind(env, two) }
	r.far = (two - P).Magnitude
	local ticks = {}
	local cues: { any } = {
		{ "tick", 0, Sfx = "TimeStop", Opts = { Volume = 0.7 }, Act = { "hourRise", 0.1 }, Gaze = function()
			return r.stone
		end, Do = function()
			env.Face("awe")
			env.AvatarAt(CFrame.lookAt(A, A + V(0.75, 0, 1)))
			env.Plain.Rain(0.8, 0.15)
		end },
		{ "reverse", 0, Act = { "hourWalk", 0.2 }, Do = function()
			env.AvatarAt(CFrame.lookAt(A, A + V(0, 0, -1)))
		end },
		{ "reverse", 0, Sfx = "RiserReverse", Land = { "dial", 0 }, Shake = { 0.8, 2.4 }, Gaze = function()
			return V(math.sin(os.clock() * 1.4) * 40, 24, -40)
		end, Do = function()
			env.Plain.Rain(1, 1, true)
		end, Light = { { Brightness = 1.7, Ambient = Color3.fromRGB(140, 82, 96), OutdoorAmbient = Color3.fromRGB(186, 108, 118), AtmosphereDensity = 0.12 }, 2.2 } },
		{ "reverse", 0.35, Sfx = "HitThunder1", Opts = { Volume = 0.7 } },
		{ "reverse", 0.6, Sfx = "RockDebris" },
		{ "reverse", 1.7, Sfx = "WhooshBig" },
		{ "reverse", 1.95, Sfx = "HitCrater", Opts = { Volume = 0.5 }, Shake = { 0.7, 0.4 } }, -- the drums are back on their columns
		{ "dial", 0, Ahead = 0.3, Sky = "Hours" }, -- the storm still hides the change here (asked for at the cut, the old blue sky stood beside the clock for 0.2 s)
		{ "dial", 0, Sky = "Hours", Sfx = "HitSub", Gap = true, Shake = { 1.4, 0.6 }, Do = function()
			env.Plain.Rain(0)
			env.Plain.Show(false)
			r.own = true
		end, Light = { { Brightness = 2, Ambient = Color3.fromRGB(150, 92, 92), OutdoorAmbient = Color3.fromRGB(206, 126, 116), AtmosphereDensity = 0.06 }, 0.2 } },
		{ "rings", 0, Sfx = "StoneRise", Shake = { 0.9, 2.4 } },
		{ "rings", 0.2, Act = { "hourUp", 0.5 }, Gaze = V(0, 240, -600) },
		{ "rings", 0.5, Sfx = "BellToll", Opts = { Speed = 0.6 } },
		{ "rings", 1.45, Sfx = "WhooshBy", Shake = { 1.4, 0.5 } },
		-- he is on his feet before the cut: his images repeat the last 0.6 s
		{ "rings", 1.7, Act = { "hourHands", 0.1 }, Gaze = false, Do = function()
			env.AvatarAt(CFrame.lookAt(A, A + V(0.5, 0, 1)))
		end },
		{ "echo", 0, Sfx = "WhooshLow", Do = function()
			r.ghosts = true
		end },
		{ "stop", 0, Sfx = "TimeStop", Opts = { Volume = 1.2 }, Do = function()
			r.ghosts = false
			env.AvatarAt(CFrame.lookAt(A, A + V(1, 0, 0.2))) -- to the cloud: his own wings trail out of the picture
		end, Act = { "hourSelf", 0.1 }, Gaze = false },
		{ "stop", 0.15, Sfx = "Hush", Opts = { For = 1.2, To = 0.02 } }, -- nothing but the stop itself, until time goes on
		{ "slam", 0.05, Sfx = "TimeResume", Opts = { Volume = 1.2 } },
		{ "slam", 0.1, Sfx = "WhooshBig", Land = { "slam", 1.18 }, Shake = { 1.6, 1.1 } },
		{ "slam", 0.1, Loose = true, Do = function()
			env.Cloud.Pop(2)
		end },
		{ "slam", 0.14, Do = function()
			env.PetAt(CFrame.lookAt(P, P + V(-0.3, 0, 1)))
			env.PetPose("stand", 2)
			env.Face("wince")
		end, Act = { "hourCatch", 0.08 } },
		{ "slam", 1.18, Loose = true, Flash = { HOT, 0.65 }, Sfx = "HitBraam", Gap = true, Shake = { 2.6, 0.9 }, Do = function()
			set:Fire("Slam", Kit.PetMid(env))
			set:Fire("Land", CFrame.new(P), CRIMSON, 1.3)
		end },
		{ "slam", 1.2, Sfx = "HitMetal", Do = function()
			env.Cloud.Hide()
			env.PetShow(true)
			env.PetPose("perk", 1.6)
		end },
		{ "face", 0, Act = { "hourShake", 0.1 }, Gaze = function()
			return Kit.PetMid(env)
		end, Do = function()
			env.Face("awe")
			env.AvatarAt(CFrame.lookAt(A, A + (toPet + V(0, 0, 0.7)).Unit))
		end },
		{ "hero", 0, Do = function()
			env.AvatarAt(CFrame.lookAt(A, A + (toPet + V(0, 0, 0.5)).Unit))
		end },
		{ "hero", 0.6, Sfx = "PetJoy" },
	}
	for i = 0, 5 do -- the lens goes round the pet in ticks
		table.insert(cues, { "hero", i * TICK, Sfx = "HitMetal", Opts = { Volume = 0.2, Speed = 2.2 } })
	end
	for i = 0, 7 do -- the ticks of the pebble, the strokes of the twelve hours under the player
		table.insert(cues, { "tick", 0.1 + i * 0.2, Sfx = "HitMetal", Opts = { Volume = 0.16, Speed = 2.6 } })
	end
	for i = 1, 12 do
		local at = 0.1 + 1.8 * ((i - 0.5) / 12)
		ticks[i] = at
		table.insert(cues, { "dial", at, Sfx = "HitMetal", Opts = { Volume = 0.3, Speed = 1.2 + i * 0.07 }, Loose = true, Do = function()
			local a = -(i / 12) * math.pi * 2
			set:Fire("Hour", CFrame.new(math.sin(a) * 78, 1, -math.cos(a) * 78))
		end })
	end
	local x = env.Either(1, -1)
	return PLAN:Film(env, short, {
		Cards = "hero",
		Faces = true,
		Bed = "BedVoid",
		Music = { "CueMythic", "slam", 1.2 },
		Shots = {
			tick = { Cam = { A + V(5.4, 3.4, 10), A + V(4.4, 4.2, 9) }, Look = { A + V(1.4, 2.8, 1.2), A + V(1.2, 3.9, 1) }, Mm = { 34, 44 }, Soft = 0.4, Focus = A + V(1.6, 3, 2), Hand = 0.08 },
			reverse = { Cam = if x > 0 then { V(-26, 6, 84), V(-62, 24, 176) } else { V(10, 5, 66), V(-36, 24, 180) }, Look = { V(0, 14, -20), V(0, 40, -90) }, Mm = { 28, 21 }, Ease = "In", Hand = 0.3 },
			dial = { Cam = { V(0, 248, 28), V(0, 195, 22) }, Look = V(0, 0, 0), Mm = 26, Roll = { 26, -30 }, Ease = "InOut" },
			rings = { Cam = { V(64, 5, 196), V(24, 11, 168) }, Look = { V(-20, 190, -700), V(0, 236, -700) }, Mm = { 22, 20 }, Hand = 0.15 },
			echo = { Cam = { A + V(-2, 2, 21), A + V(-6.5, 2.4, 17) }, Look = { A + V(-7, 3.8, -4), A + V(-7.5, 4, -4) }, Mm = 32, Soft = 0.2, Hand = 0.1 },
			stop = { Cam = { A + V(13, 1.6, 24), A + V(9, 1.8, 22) }, Look = C + V(-2.4, 3.4, 0), Mm = 28, Ease = "Linear" },
			slam = { Cam = { V(P.X + 16, 6.5, P.Z + 46), V(P.X + 5, 3.6, P.Z + 30) }, Look = { Kit.PetMid(env) + V(0, 6, 0), Kit.PetMid(env) + V(0, 1, 0) }, Mm = { 24, 32 }, Hand = 0.3, Roll = { 8, 0 }, Ease = "Out" },
			face = { Cam = { face0, face1 }, Look = faceLook, Mm = 75, Soft = 0.6, Hand = 0.12 },
			hero = { Cam = hero, Look = heroLook, Mm = 27 },
			two = { Cam = { two + V(3, 0.3, 0), two }, Look = twoLook, Mm = 30, Ease = "Out", Hand = 0.06 },
		},
		Slow = { { "slam", 0.62, Speed = 0.2, For = 1.35, In = 0.12, Out = 0.06 } },
		Cues = cues,
	})
end

function World.Step(env: any, film: any, dt: number)
	local r = env.Rare
	local set = r.set
	local w, shot = PLAN:Now(film, env.Short, dt)
	r.w = w
	local P, C = env.Marks.Pet, env.Marks.Cloud
	set:Clock(if shot == "stop" then 0 else film.Speed)
	local turns = clock(w)

	-- backwards: the shared plain's stones, crater and storm run home again
	if shot == "reverse" then
		local u = Kit.smooth(w, AT.reverse + 0.15, AT.dial - 0.25)
		local inv = env.Space:Inverse()
		for i, part in env.Plain.Rubble do
			local home = inv * env.Plain.Home[part]
			local v = math.clamp(u * 1.5 - Kit.rnd(i, 9) * 0.5, 0, 1)
			local to = V(C.X + (Kit.rnd(i, 10) - 0.5) * 16, -5, C.Z + (Kit.rnd(i, 11) - 0.5) * 16)
			local at = home.Position:Lerp(to, v) + V(0, math.sin(v * math.pi) * (18 + Kit.rnd(i, 12) * 46), 0)
			table.insert(set.parts, part)
			table.insert(set.cfs, env.Space * CFrame.new(at) * CFrame.Angles(v * 7 * (Kit.rnd(i, 13) - 0.5), v * 9 * (Kit.rnd(i, 14) - 0.5), 0) * home.Rotation)
		end
		for _, part in env.Plain.Crater do
			table.insert(set.parts, part)
			table.insert(set.cfs, env.Plain.Home[part] * CFrame.new(0, -6 * u, 0))
		end
		for _, q in r.temple do
			local v = Kit.smooth(w, AT.reverse + q.late, AT.reverse + q.late + 1.75)
			if q.roll then
				local far = 170 * Kit.into(w, AT.reverse + 0.2, AT.reverse + 2, 1.6)
				set:Move(q.part, env.Space * CFrame.new(0, 0, far) * q.from * CFrame.Angles(far / (q.part.Size.Y / 2), 0, 0))
				continue
			end
			local at = q.from.Position:Lerp(q.to.Position, v) + V(0, math.sin(v * math.pi) * q.arc, 0)
			set:Move(q.part, env.Space * CFrame.new(at) * q.from.Rotation:Lerp(q.to.Rotation, Kit.smooth(v, 0.05, 0.85)))
		end
		env.Set.Open(0.001) -- a storm that has begun to part no longer moves by itself: here it is turned back
		local wheel = env.Space * CFrame.Angles(0, u * 1.5, 0) * inv
		for _, part in env.Plain.Storm do
			table.insert(set.parts, part)
			table.insert(set.cfs, wheel * env.Plain.Home[part])
		end
	end
	for i, b in r.bolts do -- lightning strikes and is pulled back up
		local s = w - (AT.reverse + 0.35 + (i - 1) * 1.0)
		if s > 0 and s < 0.5 then
			set:Put(b, CFrame.new(-150 + i * 170, Kit.into(s, 0.14, 0.5, 2) * 620, -330 - i * 40))
		else
			set:Hide(b)
		end
	end

	-- the stones that hang in the air
	for i, k in r.rocks do
		local up = if w < AT.reverse then 0 elseif w < AT.slam then Kit.smooth(w, AT.reverse + Kit.rnd(i, 8) * 1.6, AT.reverse + 2.6) else 1 - Kit.into(w, AT.slam + 0.1, AT.slam + 0.7, 2)
		if up > 0 and shot ~= "dial" and not (shot == "slam" and k.at.Z > 10) then -- none between the lens and the pet's arrival
			local t = turns * 9
			set:Put(k.p, CFrame.new(k.at + V(0, k.h * up + 0.4, 0)) * CFrame.Angles(k.spin.X * t, k.spin.Y * t, k.spin.Z * t))
		else
			set:Hide(k.p)
		end
	end
	if shot == "tick" then
		local n = math.floor(w * 5)
		local s = math.min(1, (w * 5 - n) * 5) -- a jump at every tick, then still
		local h = 0.4 + (math.max(0, n - 1) + s) * 0.5
		r.stone = env.Marks.Avatar + V(2.6, h, 2.3)
		set:Put(r.pebble, CFrame.new(r.stone) * CFrame.Angles(n * 0.5 + s * 0.5, n * 0.8, 0))
		set:Put(r.near, CFrame.new(env.Marks.Avatar + V(1, 0, 2)))
	else
		set:Hide(r.pebble)
	end
	set:Rate(r.near, if shot == "tick" then 34 else 0)

	-- the clock: a face on the ground, rings and wheels behind the plain, two hands for all of it
	if r.own then
		set:Put(r.plain, CFrame.new())
		set:Put(r.core, CFrame.new())
		set:Put(r.paving, CFrame.new())
		local stage: CFrame? = r.behind[shot]
		local lit = (Kit.smooth(w, AT.dial + 0.1, AT.dial + 1.9) * 0.75 + 0.25 * math.max(0, math.sin(w * 3))) * (1 - 0.8 * Kit.smooth(w, AT.rings - 0.1, AT.rings + 0.5))
		if w >= AT.echo then -- seen from the ground the great figures run together: a small one round the pet's feet, which stands still
			local k = 0.0085 * r.far -- with the world and whirls with the clock when the many pets become one
			local a = -math.min(w, if shot == "stop" then AT.stop else w) * 0.12
			local hit = 0
			if shot == "slam" and not env.Calm then
				a += (clock(w) + 4) / 9 * math.pi * 4
				hit = if w < SNAP then 0 else math.exp((SNAP - w) * 3)
			end
			set:Size(r.dial, V(k, 0.35, k))
			set:Put(r.dial, CFrame.new(P.X, -0.5, P.Z) * CFrame.Angles(0, a, 0))
			r.dial.Part.Color = Color3.fromRGB(88, 66, 50):Lerp(Color3.fromRGB(108, 80, 56), 0.5 + 0.5 * math.sin(w * 2.4)):Lerp(GOLD, 0.7 * hit) -- amber, and never far from it: this is the picture that is read
		else
			set:Put(r.dial, CFrame.new(0, if shot == "dial" then 5 elseif shot == "rings" then 0.4 else -1.3, 0)) -- from straight above it lies over the uneven ground, or only splinters of the figures show
			r.dial.Part.Color = Color3.fromRGB(116, 60, 38):Lerp(Color3.fromRGB(232, 160, 92), math.max(lit, 0))
		end
		if shot == "dial" or shot == "rings" then
			set:Put(r.works, CFrame.new(0, if shot == "dial" then 3.7 else 0.3, 0) * CFrame.Angles(0, turns * 0.35, 0)) -- it turns a little with the hours
		else
			set:Hide(r.works)
		end
		if shot == "dial" or shot == "rings" then -- let into the ground, and gone when somebody stands on them
			local flat = CFrame.new(0, if shot == "dial" then 6.4 else 1.3, 0)
			set:Put(r.floorLong, flat * CFrame.Angles(0, -turns * math.pi * 2, 0) * CFrame.Angles(-math.pi / 2, 0, 0))
			set:Put(r.floorShort, flat * CFrame.new(0, -0.15, 0) * CFrame.Angles(0, -turns * math.pi / 6, 0) * CFrame.Angles(-math.pi / 2, 0, 0))
		else
			set:Hide(r.floorLong)
			set:Hide(r.floorShort)
		end
		local rise = (1 - Kit.out(w, AT.dial + 1.4, AT.rings + 1.5, 2)) * -980
		-- the last two pictures: the whole clock behind the pet's head, as that lens sees it
		for i, g in r.rings do
			local cf = (if stage then stage * CFrame.new(if i <= 2 then V(0, 440, -1720) else V(g.at.X * 1.35, 210, -1180)) else CFrame.new(g.at + V(0, rise, 0))) * g.tilt
			if g.spin then
				cf *= CFrame.Angles(0, turns * 2.2, 0)
			end
			set:Put(g.p, cf * CFrame.Angles(0, 0, -turns * math.pi * 2 * g.k * 0.16))
		end
		local mid = if stage then stage * CFrame.new(0, 440, -1680) else CFrame.new(r.rings[1].at + V(0, rise, 40))
		set:Put(r.long, mid * CFrame.Angles(0, 0, -turns * math.pi * 2))
		set:Put(r.short, mid * CFrame.new(0, 0, -16) * CFrame.Angles(0, 0, -turns * math.pi / 6))
	end
	-- one hand sweeps through the picture before the lens, far enough from it that one sees what it is
	if shot == "rings" then
		local s = Kit.smooth(w, AT.rings + 0.85, AT.rings + 2.05) -- (out of the picture on the right before, under the ground on the left after)
		set:Put(r.sweep, CFrame.new(150, -46, 40) * CFrame.Angles(0, -0.16, 0) * CFrame.Angles(0, 0, -1.25 + s * 3.6))
	else
		set:Hide(r.sweep)
	end

	-- after-images of the player: where every part was some frames ago
	local me = r.me[1]
	if me then
		r.head = r.head % 40 + 1
		local now = r.hist[r.head]
		for i, p in ipairs(me) do
			now[i] = p.from.CFrame
		end
		for n, copy in r.me do
			if r.ghosts then
				copy.off = false
				-- a row of him that leads away into the past: each does what the one before it did a moment ago
				local old = r.hist[(r.head - 1 - n * 9) % 40 + 1]
				local by = env.Space:VectorToWorldSpace(V(-5.4 * n, 0, -1.8 * n))
				for i, p in ipairs(copy) do
					table.insert(set.parts, p.to)
					table.insert(set.cfs, (old[i] or p.from.CFrame) + by)
				end
			else
				set:HideCopy(copy)
			end
		end
	end
	-- the pet out of all its hours: images from either side run into one, never between the lens and the place they meet
	local meet = Kit.into(w, AT.slam + 0.15, SNAP, 1.6)
	for i, copy in r.hours do
		if w > AT.slam + 0.15 and w < SNAP then
			local a = (i / #r.hours) * math.pi * 2 + (1 - meet) * 2.4
			local d = 1 - meet
			set:Ghost(copy, CFrame.new(P + V(math.sin(a) * d * 34, math.sin(meet * math.pi) * 4, math.cos(a) * d * 16 - d * 14)) * CFrame.Angles(0, d * (a + 1), 0) * CFrame.new(-P))
		else
			set:HideCopy(copy)
		end
	end
	set:Put(r.sand, CFrame.new(0, 0, -20))
	set:Rate(r.sand, if r.own and w < AT.slam then 60 elseif w > SNAP then 22 else 0)
	-- the film's black bars are racks of the same clockwork: a tooth a tick, back with the hands, dead still, then on; at the
	-- end they tick again
	local turn, on = clock(math.min(w, SNAP + 0.3)), math.max(0, w - SNAP - 0.8) * 1.6
	local rack = if w < AT.reverse then turn * 7.5 elseif w < AT.slam then (turn + 0.13) * 1.3 else (turn + 4) * 0.25 - 5.031
	set:Grow(0.95 * Kit.back(w, AT.tick + 0.05, AT.tick + 0.4) + 0.35 * Kit.Surge(w, SNAP, 0.05, 4), rack + (math.floor(on) + Kit.out(on % 1, 0, 0.22)) / 8)
	set.Reach = if r.own then 480 else 760
	set:Flush(film)
end

function World.Clean(env: any)
	Kit.Clean(env)
	env.Rare = nil
end

return World
