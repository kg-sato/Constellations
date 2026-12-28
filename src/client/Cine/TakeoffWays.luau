--!nocheck
-- Cine/TakeoffWays (2026-12-23, docs/FILM_VARIETY.md section 8; owner: "Some of our animations / cutscenes are repetitive"): three more
-- ways to tell the short take-off, each known by its first picture. TakeoffFilm plays them by turns with its own short one and keeps for
-- all four what the run needs: the crack, the clock, the length, the skip and the hand-over into the flight camera.
--   2 straight up  from high over the pad: its wings open like a flower, he looks up out of the middle, the dust races away over the
--                  grass and he grows out of it until he fills the lens; behind his wings the cut to the corridor. The shortest of
--                  them, 2.4 s (2026-12-27, owner: "too long")
--   3 one stroke   low before him: he stands, chest out, his wings go up and beat once, and he rises as he stands; in the air the
--                  lens goes half round him, from his face to his back; the second stroke takes him through the clouds (2026-12-27, for the
--                  run-up; owner: "Dont like the tripping and chasing part")
--   4 the gust     without a cut: the lens lies on the pad behind him, just clear of the deepest pair of wings; they fold, everything trembles, and it is
--                  dragged along behind him through the hole in the clouds
-- TakeoffWays[n](c) -> { Shots, Slow, Cues, Step = fn(film, t, x), Body = fn?, Trail = part?, Done = fn?, Go = number?, Tail = number? }
--   t = scene second, x = since the crack; Go = the cut into the corridor and its day, Tail = the end, both since the crack, if not TakeoffFilm's own
--   c: K (the crack), P (the pad's frame, on its deck), WallFrame, Fan() MoveFan(wide, lift, slam, t) (the pad's wings), Holo(k) (its light
--      hoops, 1 = out of sight), Rim(on), me() (where he is), smooth out back
-- In 2 and 3 the picture has him where the run does not: his body is moved on its own joints (stage), the run never.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local CloudWall = require(script.Parent:WaitForChild("CloudWall"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local CorridorMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CorridorMath"))

local TakeoffWays = {}

local DIR, UP = CorridorMath.DIR, CorridorMath.UP
local RGB = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local D = math.rad(1)

local function V(x, y, z)
	return Vector3.new(x, y or 0, z or 0)
end
local function deg(p) -- a pose written in degrees
	for k, v in p do
		if k ~= "RootDrop" then
			p[k] = v * D
		end
	end
	return p
end
local POSES = BodyPose.POSES

-- his body somewhere else than the run has him. at(t, root) -> CFrame: where his HumanoidRootPart would stand; pose(t, out) -> pose.
-- The joints set now are drawn in the next frame, round the root of that frame: so both are looked ahead to.
local function stage(at, pose)
	local was, add, mix = nil, {}, {}
	return function(f, dt, rig)
		local now = FlightFilm.Root().CFrame
		local soon = now + (now.Position - (was or now.Position))
		was = now.Position
		local t = f.T + dt * f.Speed
		local rel = soon:ToObjectSpace(at(t, soon))
		add.RootMove, add.Root = rel.Position, Vector3.new(rel:ToEulerAnglesXYZ())
		BodyPose.Apply(rig, pose(t, mix), 1, add)
	end
end
local function release() -- he is where the run has him again, in FlightClient's own pose
	local _, def = FlightFilm.Now()
	if def and def.Body then
		def.Body, FlightFilm.State.BodyPosed = nil, nil
	end
end
local function torso()
	local c = Players.LocalPlayer.Character
	return c and (c:FindFirstChild("UpperTorso") or c:FindFirstChild("Torso")) or FlightFilm.Root()
end
local function sfx(list, at, key, opts)
	table.insert(list, { At = at, Sfx = key, Opts = opts })
end
local function act(list, at, fn, keep)
	table.insert(list, { At = at, Do = fn, Keep = keep })
end
-- the two slow beats every short take-off has, for they are part of its length: the crack itself, and one of the way's own
local function beats(K, at, long)
	return { { At = K + 0.01, Speed = 0.06, For = 0.05, In = 0.01, Out = 0.05 }, { At = K + at, Speed = 0.3, For = long or 0.3, In = 0.05, Out = 0.08 } }
end
-- the corridor's own camera, `back` studs further off and `low` lower
local function chase(at, back, low)
	local eye, look = FlightFilm.Chase(at)
	return eye - DIR * (back or 0) - UP * (low or 0), look
end

-- dust, petals and feathers race away over the ground, to all four sides
local function ringOut(name)
	local ring = {}
	for _, dir in { Enum.NormalId.Left, Enum.NormalId.Right, Enum.NormalId.Front, Enum.NormalId.Back } do
		for _, l in FXKit.layers(
			FlightFilm.Drum(FXKit.T.smoke or FXKit.T.dust, 22, NumberRange.new(88, 104), { 5, 9, 12 }, NumberRange.new(0.8, 1.2), FXKit.cs(RGB(255, 248, 232), RGB(236, 240, 214)), { book = if FXKit.T.smoke then "once" else nil, alpha = FXKit.fade(0.12, 0.05, 0.4), light = 0, influence = 1 }),
			FlightFilm.Drum(FXKit.T.petal, 12, NumberRange.new(60, 120), { 1.6, 1.5, 0.8 }, NumberRange.new(1, 1.7), FXKit.cs(RGB(126, 208, 96), RGB(255, 196, 228)), { alpha = FXKit.fade(0, 0.05, 0.7), light = 0, influence = 1, spin = NumberRange.new(-260, 260) }),
			FlightFilm.Drum(FXKit.T.feather, 4, NumberRange.new(50, 90), { 1.8, 2, 1.4 }, NumberRange.new(1, 1.8), FXKit.cs(WHITE), { alpha = FXKit.fade(0, 0.05, 0.7), light = 0.1, influence = 0.8, spin = NumberRange.new(-200, 200) })) do
			l.spec.dir, l.spec.shape, l.spec.style, l.spec.spread = dir, Enum.ParticleEmitterShape.Box, nil, Vector2.new(45, 45)
			table.insert(ring, l)
		end
	end
	FlightFilm.Fx(name, ring).part.Size = V(38, 1, 38)
end

-- the lens stands in the pad's flash: its star, its sparks and its beam filled the picture with white
local function padDark()
	for _, name in { "FX_Launch", "FxPillar" } do
		for _, d in workspace:FindFirstChild(name, true) and workspace:FindFirstChild(name, true):GetDescendants() or {} do
			if d:IsA("Beam") then
				d.Enabled = false
			elseif d:IsA("ParticleEmitter") and d.Orientation ~= Enum.ParticleOrientation.VelocityPerpendicular then -- its rings stay
				d:Clear()
			end
		end
	end
end

------------------------------------------------------------------------------------------------ 2: straight up

-- opening with the pad's wings, his face up to the lens; coiled; shot up; arms thrown open as he meets it
POSES.flowerLook = deg({ RootDrop = V(0.03), Waist = V(13), Neck = V(54), LArm = V(26, 0, -84), RArm = V(26, 0, 84), LElbow = V(16), RElbow = V(16), LLeg = V(-2, 0, -9), RLeg = V(-2, 0, 9), LKnee = V(-4), RKnee = V(-4) })
POSES.flowerCoil = deg({ RootDrop = V(0.27), Waist = V(-12), Neck = V(60), LArm = V(-58, 0, -36), RArm = V(-58, 0, 36), LElbow = V(22), RElbow = V(22), LLeg = V(64, 0, -14), RLeg = V(64, 0, 14), LKnee = V(-106), RKnee = V(-106) })
POSES.soarUp = deg({ Waist = V(9), Neck = V(52), LArm = V(-16, 0, -13), RArm = V(-16, 0, 13), LElbow = V(6), RElbow = V(6), LLeg = V(-8, 0, -4), RLeg = V(26, 0, 4), LKnee = V(-6), RKnee = V(-58) })
POSES.soarOpen = deg({ Waist = V(15), Neck = V(44), LArm = V(104, 0, -64), RArm = V(104, 0, 64), LElbow = V(22), RElbow = V(22), LLeg = V(18, 0, -18), RLeg = V(-10, 0, 18), LKnee = V(-52), RKnee = V(-22) })

-- the pad's own two wings and their copies: a flower of eight, on a strong device with a smaller ring of eight inside
local function flower(c)
	local list = {}
	local pad = c.P.Position
	local rings = if FXKit.DeviceScale < 1 then { 0, 45, -45, -90 } else { 0, 45, -45, -90, 22.5, -22.5, 67.5, -67.5 }
	for _, f in c.Fan() do
		if f.K == 0 then
			local side = if f.Rest.X < pad.X then -1 else 1
			local radial = ((f.Hinge - pad) * V(1, 0, 1)).Unit
			for i, a in rings do
				local inner = i > 4
				local p = f.Part
				if i > 1 then
					p = p:Clone()
					p:ClearAllChildren()
					p.Name = "Petal"
					p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = false, false, false, false
				end
				local k = if inner then 0.7 else 1
				p.Size = f.Size * k
				table.insert(list, { Part = p, Inner = inner, Late = (if inner then 0.1 else 0) + 0.02 * i, Axis = f.Axis,
					Turn = c.P * CFrame.Angles(0, side * (a - 8) * D, 0) * c.P:Inverse() * CFrame.new(f.Hinge - (if inner then radial * 5.4 - V(0, 0.7) else V(0))),
					From = CFrame.new((f.Rest.Position - f.Hinge) * k) * f.Rest.Rotation })
				if i > 1 then
					p.Parent = FlightFilm.Room()
				end
			end
		end
	end
	return list
end

TakeoffWays[2] = function(c)
	local K, P, State = c.K, c.P, FlightFilm.State
	local smooth, back = c.smooth, c.back
	local start = FlightFilm.Root().CFrame
	local GO = 0.41 -- after the crack: he fills the lens, and behind him is the cut into the corridor
	local film = nil
	local petals = flower(c)

	local function rise(x)
		return if x > 0 then 230 * (x - 0.07 * (1 - math.exp(-x / 0.07))) else 0
	end
	local function at(t, root)
		local x = t - K
		return if x < GO then (start + V(0, rise(x))) * CFrame.Angles(8 * D * smooth(x / 0.2), 0, 0) else root
	end
	local function him()
		return at(film.T, FlightFilm.Root().CFrame).Position
	end
	local function lens() -- it falls toward the flower, and he comes to meet it
		local t = film.T
		return P * V(2.6, 80 + 50 * (1 - smooth(t / (K + 0.15))), -7.2 - 6 * (1 - smooth(t / K)))
	end
	local function corridor() -- 1: close and low behind him, 0: the flight's own camera
		return 1 - smooth((film.T - K - GO) / 0.65)
	end
	local function toHim()
		return (P * V(0, 1.4, -0.5)):Lerp(him() + V(0, 1.4), smooth((film.T - K) / 0.12))
	end

	ringOut("FlowerRing")

	local cues = {}
	act(cues, 0, function()
		FlightFilm.Day(0, 0.2, -0.3, 0.12)
		c.Rim(true)
	end)
	act(cues, K + 0.03, function() FlightFilm.Day(0, 0, -0.3, 0.12) end) -- the run's first section has just asked for its own light
	act(cues, K, function() FlightFilm.Emit("FlowerRing", P * CFrame.new(0, 0.4, 0), nil, 1) end)
	act(cues, K + GO, function() FlightFilm.Day(1, 0, -0.3, 0.15) end, true)
	sfx(cues, 0.02, "WhooshLow")
	sfx(cues, 0.02, "WingUnfurl", { Volume = 0.9 })
	sfx(cues, 0.05, "HarpGliss", { Volume = 0.35 })
	sfx(cues, 0.1, "RiserShort", { Land = K - 0.12, Volume = 0.6 })
	sfx(cues, K, "HitSub", { Volume = 0.63 })
	sfx(cues, K, "HitBoom", { Volume = 0.8 })
	sfx(cues, K, "WingSlam")
	table.insert(cues, { At = K, Shake = { 1.6, 0.4 } })
	sfx(cues, K + GO - 0.06, "WhooshBy")
	sfx(cues, K + GO, "WhooshBig", { Volume = 0.8 })

	return {
		Trail = torso(),
		Go = GO,
		Tail = 1.2,
		Slow = beats(K, 0.24, 0.25), -- he grows from a toy to a face in it
		Cues = cues,
		Shots = {
			{ At = 0, Cam = lens, Look = toHim, Mm = { 27, 24 }, Roll = { -7, 3 }, Hand = 0.12, Ease = "Linear", Grade = { Tint = RGB(240, 236, 232), Brightness = -0.03, Contrast = 0.16, Saturation = 0.06, In = 0.1 } },
			{ At = K + GO, Cam = function() return (chase(nil, -7 * corridor(), 6 * corridor())) end, Look = function() return select(2, FlightFilm.Chase()) end, Mm = { 19, 14.3 }, Roll = { -10, 0 }, Ease = "InOut", Grade = { In = 0.5 } },
		},
		Body = stage(at, function(t, out)
			local x = t - K
			if x < 0 then
				return BodyPose.Mix(BodyPose.Mix(POSES.padCharge, POSES.flowerLook, smooth(t / 0.28), out), POSES.flowerCoil, smooth((t - 0.45) / 0.22), out)
			end
			return BodyPose.Mix(POSES.soarUp, POSES.soarOpen, smooth((x - 0.24) / 0.1), out)
		end),
		Step = function(f, t, x)
			film = f
			c.Holo(1)
			if f.Skipped or x >= GO then
				release()
				State.CineWings = nil
				FlightFilm.Lean("soarUp", 1 - smooth((x - GO) / 0.45))
				return
			end
			State.CineWings = if (t > 0.12 and t < K - 0.2) or x > 0.25 then "flare" else nil
			for _, p in petals do -- a bud, open, drawn up, slammed flat
				local wide = back((t - p.Late) / 0.5)
				local a = (if p.Inner then 26 else 36) * (1 - wide) - (if p.Inner then 40 else 58) * wide
				if x < 0 then
					a += 16 * smooth((t - 0.44) / 0.22)
				else
					a -= (if p.Inner then 26 else 14) * c.out(x / 0.1) * math.exp(-1.5 * x)
				end
				p.Part.CFrame = p.Turn * CFrame.fromAxisAngle(p.Axis, a * D) * p.From
			end
		end,
		Done = function()
			for _, p in petals do
				if p.Part.Name == "Petal" then
					p.Part:Destroy()
				end
			end
		end,
	}
end

------------------------------------------------------------------------------------------------ 3: one stroke

-- chest out, chin up, his arms stay down: the wings do it all; then they beat him off into the corridor
POSES.strokeProud = deg({ Waist = V(10), Neck = V(12), LArm = V(-16, 0, -18), RArm = V(-16, 0, 18), LElbow = V(14), RElbow = V(14), LLeg = V(2, 0, -9), RLeg = V(2, 0, 9), LKnee = V(-3), RKnee = V(-3) })
POSES.strokeHang = deg({ Waist = V(8), Neck = V(4), LArm = V(-12, 0, -30), RArm = V(-12, 0, 30), LElbow = V(12), RElbow = V(12), LLeg = V(-4, 0, -3), RLeg = V(20, 0, 3), LKnee = V(-6), RKnee = V(-48) })
POSES.strokeGo = deg({ Waist = V(-18), Neck = V(20), LArm = V(8, 0, -30), RArm = V(8, 0, 30), LElbow = V(30), RElbow = V(30), LLeg = V(52, 0, -10), RLeg = V(60, 0, 10), LKnee = V(-84), RKnee = V(-92) })
local MORNING = { Ambient = RGB(128, 104, 112), OutdoorAmbient = RGB(176, 140, 132), Brightness = 2.2, ExposureCompensation = -0.2, AtmosphereDensity = 0.27, AtmosphereColor = RGB(255, 200, 158),
	AtmosphereDecay = RGB(255, 150, 112), Haze = 1, Glare = 0, Bloom = 0.15 }
local PEACH = RGB(255, 222, 204)

TakeoffWays[3] = function(c)
	local K, P, State = c.K, c.P, FlightFilm.State
	local smooth, out = c.smooth, c.out
	local start = FlightFilm.Root().CFrame
	local HIGH = 34 -- studs one stroke lifts him
	local AIR, GO, HOME = 0.1, 0.98, 1.62 -- after the crack: the cut to him in the air; the second stroke; he is where the run has him
	local film, opened, beaten = nil, nil, 0
	local hole = V(0) -- where he comes through the wall, in its frame

	local top = start.Position + V(0, HIGH)
	local function at(t, root)
		local x = t - K
		if x < GO then
			return start + V(0, HIGH * (if x > 0 then out(x / 0.95) else 0))
		end
		local u = 1 - (1 - math.min((x - GO) / (HOME - GO), 1)) ^ 1.7 -- shot away by the stroke
		return CFrame.new(top:Lerp(root.Position, u)) * (start.Rotation:Lerp(root.Rotation, smooth((x - GO) / 0.26)))
	end
	local function him(late)
		return at(film.T - (late or 0), FlightFilm.Root().CFrame).Position
	end
	-- low before him on the pad's rim; then in the air half round him, from his face to his back, where the flight's own camera is. As he goes
	-- it lets him get away first
	local function low()
		return P * V(2.2, 0.9, -13.4 + 1.6 * smooth(film.T / K))
	end
	local function round()
		local x = film.T - K
		local u = smooth((x - AIR - 0.06) / (GO - AIR - 0.04))
		local a, far = math.rad(16 + 164 * u), 9 + 7 * u
		return him(0.05 * smooth((x - GO) / 0.12) * (1 - smooth((x - GO - 0.3) / 0.7))) + DIR * (math.cos(a) * far) + CorridorMath.RIGHT * (math.sin(a) * far) + UP * (7 * u - 2)
	end
	local function lens()
		return if film.T < K + AIR then low() else round()
	end
	local function look()
		local x = film.T - K
		local p = him()
		if x < AIR then
			return (P * V(0, 3.9)):Lerp(p + V(0, 1), smooth(x / 0.06))
		end
		return (p + V(0, 1)):Lerp(select(2, FlightFilm.Chase(p)), smooth((x - 0.62) / 0.4))
	end

	local dust = FXKit.T.smoke or FXKit.T.dust
	ringOut("StrokeRing")
	FlightFilm.Fx("StrokeWind", FXKit.layers(
		FlightFilm.Drum(dust, 12, NumberRange.new(16, 30), { 1.6, 2.8, 3.6 }, NumberRange.new(0.3, 0.55), FXKit.cs(WHITE, PEACH), { book = if FXKit.T.smoke then "once" else nil, alpha = FXKit.fade(0.55, 0.1, 0.4), light = 0, influence = 1 }),
		FlightFilm.Drum(FXKit.T.feather, 12, NumberRange.new(24, 52), { 0.9, 1, 0.7 }, NumberRange.new(0.8, 1.4), FXKit.cs(WHITE), { alpha = FXKit.fade(0, 0.05, 0.7), light = 0.1, influence = 0.8, spin = NumberRange.new(-200, 200) }),
		if FXKit.T.line then { n = 14, spec = { tex = FXKit.T.line, life = NumberRange.new(0.2, 0.36), size = FXKit.seq({ 1.6, 3.2, 0.6 }, 0.25), alpha = FXKit.fade(0.2, 0.1, 0.5), color = FXKit.cs(WHITE), speed = NumberRange.new(70, 120), spread = Vector2.new(180, 180), orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(90), light = 0.6, influence = 0 } } else nil))
		.part.Size = V(7, 1, 7)

	local cues = {}
	act(cues, 0, function()
		CloudWall.Tint(PEACH, RGB(255, 178, 104))
		FlightFilm.Light(MORNING, 0.12)
		c.Rim(true)
	end)
	act(cues, K + 0.03, function() FlightFilm.Light(MORNING, 0) end) -- the run's first section has just asked for its own light
	act(cues, K, function() FlightFilm.Emit("StrokeRing", P * CFrame.new(0, 0.4, 0), nil, 1) end)
	act(cues, K + 0.001, function() -- what the blow tears loose goes up right before this lens
		padDark()
		for _, l in FlightFilm.Fx("TakeoffLoose").layers do
			l.e:Clear()
		end
	end)
	sfx(cues, 0.04, "ClothRush", { Volume = 0.6 })
	sfx(cues, 0.16, "WingUnfurl", { Volume = 0.9 })
	sfx(cues, 0.1, "RiserShort", { Land = K - 0.12, Volume = 0.6 })
	sfx(cues, K, "HitSub", { Volume = 0.63 })
	sfx(cues, K, "HitBoom", { Volume = 0.8 })
	sfx(cues, K, "WingFlapBig")
	table.insert(cues, { At = K, Shake = { 1.8, 0.35 } })
	sfx(cues, K + 0.06, "WhooshFast", { Volume = 0.8 })
	sfx(cues, K + 0.34, "Hush", { For = 0.4, To = 0.1 })
	sfx(cues, K + 0.4, "FeatherFlutter", { Volume = 0.6 })
	sfx(cues, K + GO - 0.02, "WingFlapBig")
	sfx(cues, K + GO, "HitBoom", { Volume = 0.7 })
	sfx(cues, K + GO, "WhooshBig")
	table.insert(cues, { At = K + GO, Shake = { 1.4, 0.35 } })

	return {
		Trail = torso(),
		Slow = beats(K, 0.42), -- he hangs in the air and looks into the lens
		Cues = cues,
		Shots = {
			{ At = 0, Cam = low, Look = look, Mm = { 25, 28 }, Hand = 0.15, Ease = "Linear", Grade = { Tint = RGB(255, 243, 228), Contrast = 0.1, Saturation = 0.1, In = 0.1 } },
			{ At = K + AIR, Cam = round, Look = look, Mm = { 24, 14.3 }, Roll = { 5, 0 }, Hand = 0.12, Ease = "InOut", Grade = { In = 0.9 } },
		},
		Body = stage(at, function(t, mix)
			local x = t - K
			if x < 0 then
				return BodyPose.Mix(POSES.padCharge, POSES.strokeProud, 1, mix)
			elseif x < GO then
				return BodyPose.Mix(POSES.strokeProud, POSES.strokeHang, smooth((x - 0.05) / 0.3), mix)
			end
			return BodyPose.Mix(BodyPose.Mix(POSES.strokeHang, POSES.strokeGo, smooth((x - GO) / 0.08), mix), POSES.flight, smooth((x - GO - 0.12) / 0.4), mix)
		end),
		Step = function(f, t, x)
			film = f
			c.Holo(1)
			if f.Skipped or x >= HOME then
				release()
				State.CineWings = nil
				if f.Skipped then
					CloudWall.Hide()
				end
			else
				State.CineWings = if t < 0.14 then "ride" elseif x < GO + 0.42 then "train" else nil
			end
			c.MoveFan(smooth(t / 0.35), smooth((t - 0.3) / 0.4) * (if x < 0 then 1 else 0), if x > 0 then out(x / 0.12) else 0, t)
			if f.Skipped then
				return
			end
			local p = him()
			if beaten < 2 and x >= (if beaten == 0 then 0 else GO) then
				beaten += 1
				State.TrainFlapAt, State.TrainAmp = os.clock(), 1.3
				FlightFilm.Emit("StrokeWind", CFrame.new(p - V(0, 2.5)), nil, 1)
			end
			if not opened and x > GO and (p - c.WallFrame.Position):Dot(DIR) > -4 then
				opened = t
				local mid = p + DIR * 4
				FlightFilm.Emit("TakeoffHole", CFrame.lookAt(mid, mid + DIR) * CFrame.Angles(-math.pi / 2, 0, 0), RGB(255, 206, 140), 1)
				FXKit.pulse(mid, RGB(110, 66, 28), 60, 0.9)
				State.PlaySfx("CloudShatter", { Volume = 0.5 })
				State.PlaySfx("HitSub", { Volume = 0.5 })
				State.Signals.CameraShake:Fire(1.2, 0.4)
			end
			hole = if opened then hole else c.WallFrame:PointToObjectSpace(p) * V(1, 1)
			CloudWall.Move(c.WallFrame, t, math.clamp((t + 0.2) / (K + 0.6), 0, 1), if opened then t - opened else nil, hole.X, hole.Y, 1, { lens(), p })
		end,
		Done = function()
			State.TrainFlapAt, State.TrainAmp = nil, nil
		end,
	}
end

------------------------------------------------------------------------------------------------ 4: the gust

-- leant back against the wind, his face over his shoulder to the lens; bent low into it
POSES.gustGlance = deg({ RootDrop = V(0.1), Waist = V(-4, 26), Neck = V(6, 58), LArm = V(-34, 0, -40), RArm = V(-10, 0, 36), LElbow = V(30), RElbow = V(30), LLeg = V(20, 0, -10), RLeg = V(-14, 0, 12), LKnee = V(-34), RKnee = V(-22) })
POSES.gustNow = {} -- from one to the next, mixed anew every frame
local GUST = { Ambient = RGB(66, 92, 104), OutdoorAmbient = RGB(96, 124, 134), Brightness = 1.5, ExposureCompensation = -0.25, AtmosphereDensity = 0.4, AtmosphereColor = RGB(92, 138, 152),
	AtmosphereDecay = RGB(44, 74, 96), Haze = 1.4, Glare = 0, Bloom = 0.12 }

TakeoffWays[4] = function(c)
	local K, P, State = c.K, c.P, FlightFilm.State
	local smooth = c.smooth
	local start = FlightFilm.Root().CFrame
	local stand = start.Position.Y - P.Y
	local OPENS = 0.72 -- after the crack he is at the wall
	local film, opened, windAt = nil, nil, 0
	local hx, hy = 0, 0 -- where he comes through the wall
	local rope = start * V(1.5, 1.3 - stand, 8) -- the lens: it lies on the pad behind him, and hangs on him from the crack on
	local shot

	local function rest(t)
		return start * V(1.5 - 0.5 * smooth(t / K), 1.3 - stand + 0.35 * smooth(t / K), 8 - 0.8 * smooth(t / K)) -- (at 4.4 it stood inside the World Tree's wings for half a second)
	end
	local function lens()
		local x = film.T - K
		return rope:Lerp((FlightFilm.Chase()), smooth((x - 0.95) / 0.8))
	end
	local function look()
		local x = film.T - K
		local p = c.me()
		return (p + V(0.2, 2.2, -5)):Lerp(p + DIR * 9, smooth(x / 0.25)):Lerp(select(2, FlightFilm.Chase()), smooth((x - 0.95) / 0.8))
	end

	local T = FXKit.T
	local function blown(tex, n, size, speed, color, more)
		if not tex then
			return nil
		end
		local spec = { tex = tex, life = NumberRange.new(0.5, 0.9), size = FXKit.seq(size, 0.3), alpha = FXKit.fade(0, 0.05, 0.75), color = color, speed = speed, spread = Vector2.new(9, 9), light = 0, influence = 1,
			dir = Enum.NormalId.Front, spin = NumberRange.new(-300, 300), shape = Enum.ParticleEmitterShape.Box }
		for k, v in more or {} do
			spec[k] = v
		end
		return { n = n, spec = spec }
	end
	FlightFilm.Fx("GustWind", FXKit.layers(
		blown(T.petal, 3, { 0.36, 0.34, 0.24 }, NumberRange.new(44, 80), FXKit.cs(RGB(126, 208, 96), RGB(172, 228, 124))),
		blown(T.feather, 1, { 0.6, 0.6, 0.5 }, NumberRange.new(36, 60), FXKit.cs(WHITE)),
		blown(T.cubes, 2, { 0.24, 0.22, 0.12 }, NumberRange.new(50, 80), FXKit.cs(RGB(206, 200, 190)), { book = "pick", grid = 2 }),
		blown(T.line, 2, { 1.1, 2.2, 0.5 }, NumberRange.new(90, 130), FXKit.cs(WHITE), { life = NumberRange.new(0.25, 0.4), light = 0.5, influence = 0, spin = NumberRange.new(0), rot = NumberRange.new(90), orient = Enum.ParticleOrientation.VelocityParallel, alpha = FXKit.fade(0.35, 0.1, 0.5) })))
		.part.Size = V(20, 11, 1)

	local cues = {}
	act(cues, 0, function()
		CloudWall.Tint(RGB(214, 236, 240), RGB(255, 214, 150))
		FlightFilm.Light(GUST, 0.15)
		c.Rim(true)
	end)
	act(cues, K + 0.03, function() FlightFilm.Light(GUST, 0) end)
	act(cues, K + 0.001, padDark)
	sfx(cues, 0, "StormGust", { Volume = 0.6 })
	sfx(cues, 0.02, "WingUnfurl", { Volume = 0.7 })
	sfx(cues, 0.05, "RiserShort", { Land = K - 0.02, Volume = 0.7 })
	sfx(cues, 0.34, "ClothRush", { Volume = 0.7 })
	sfx(cues, 0.4, "RockDebris", { Volume = 0.4 })
	table.insert(cues, { At = 0.3, Shake = { 0.5, K - 0.3 } })
	sfx(cues, K, "HitSub", { Volume = 0.63 })
	sfx(cues, K, "HitBoom", { Volume = 0.8 })
	sfx(cues, K, "WingSlam")
	table.insert(cues, { At = K, Shake = { 2.4, 0.5 } })
	sfx(cues, K + 0.1, "WhooshFast")
	sfx(cues, K + OPENS + 0.12, "WhooshBy")

	shot = { At = 0, Cam = lens, Look = look, Mm = 19, Roll = 0, Hand = 0.35, Ease = "Linear", Grade = { Tint = RGB(232, 246, 250), Contrast = 0.12, Saturation = 0.08, In = 0.12 } }
	return {
		Slow = beats(K, OPENS + 0.04),
		Cues = cues,
		Shots = { shot },
		Step = function(f, t, x)
			film = f
			c.Holo(smooth(t / 0.25))
			local p = c.me()
			if x <= 0 then
				rope = rest(t)
			else -- as far behind as the rope is long; it swings as it is dragged
				local long = 7.4 + 9.6 * smooth(x / 0.35) + 5 * math.sin(math.pi * math.clamp(x / 1.1, 0, 1))
				local off = rope - p
				if off.Magnitude > long then
					rope = p + off.Unit * long
				end
			end
			local sway = smooth(x / 0.15) * math.exp(-1.7 * math.max(x, 0))
			shot.Roll = -26 * math.sin(8 * x) * sway
			shot.Mm = 19 + (14.3 - 19) * smooth((x - 0.5) / 1.2)
			if f.Skipped then
				CloudWall.Hide()
				State.CineWings = nil
				FlightFilm.Lean(nil, 0)
				return
			end
			if t > windAt and x < 0.5 then
				windAt = t + 0.05
				local eye = lens()
				FlightFilm.Emit("GustWind", CFrame.lookAt(eye - DIR * 7 + V(0, 3), eye + DIR * 9 + V(0, 3)), nil, 0.5 + 0.8 * smooth(t / K))
			end
			State.CineWings = if t < 0.26 then "flare" elseif x < -0.12 then "ride" else nil
			-- a glance at the lens over his shoulder, then low, and shot out
			local mix = POSES.gustNow
			if x < 0 then
				BodyPose.Mix(BodyPose.Mix(POSES.crouchPad, POSES.gustGlance, smooth(t / 0.24), mix), POSES.padCharge, smooth((t - 0.46) / 0.22), mix)
				FlightFilm.Lean("gustNow", 1)
			else
				FlightFilm.Lean("skyShot", 1 - smooth((x - 0.5) / 0.6))
			end
			c.MoveFan(smooth(t / 0.3), smooth((t - 0.3) / 0.4) * (if x < 0 then 1 else 0), if x > 0 then c.out(x / 0.12) else 0, t)
			if State.Run and not opened then
				hx, hy = State.Run.Ox, State.Run.Oy
			end
			if x > OPENS and not opened then
				opened = t
				local mid = c.WallFrame * V(hx, hy)
				FlightFilm.Emit("TakeoffHole", CFrame.lookAt(mid, mid + DIR) * CFrame.Angles(-math.pi / 2, 0, 0), RGB(255, 222, 160), 1)
				FXKit.pulse(mid, RGB(104, 74, 34), 60, 0.9)
				State.PlaySfx("CloudShatter", { Volume = 0.5 })
				State.PlaySfx("WhooshBig")
				State.Signals.CameraShake:Fire(1.3, 0.45)
			end
			CloudWall.Move(c.WallFrame, t, math.clamp((t + 0.1) / (K + 0.35), 0, 1), if opened then t - opened else nil, hx, hy, 1, { lens(), p })
		end,
	}
end

return TakeoffWays
