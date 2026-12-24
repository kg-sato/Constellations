--!nocheck
-- Cine/HorizonFilm (2026-12-22, docs/FILM_PLAN.md row 9): a section flown into for the first time, 6 s, and he is in every picture of
-- it. The gate bursts round him, arms wide, and he shoots off into the new land; he hangs in the air before its landmark, it answers,
-- and he claps his hands to his head; then he comes back out of the land straight at the lens, brakes at it with his fists pulled in,
-- turns round in the air, and the lens is already behind him. (Until the evening the lens went on after him through the land's hoops:
-- owner, "Make the cutscene for arriving in each section a little shorter", and that flight is his own a moment later.)
-- The flyer in the pictures is a double (FlightDouble). The real character drifts on over the line at DRIFT studs a second (Pace),
-- because the server credits every stud it moves: nothing of the run is lost to the film, it costs the stamina of the studs he
-- flies, and it plays only when FlightServer's landing clock has room for it (fits). Otherwise, for every further new section of the
-- same flight (strong wings reach three in twenty seconds), and in every section he knows, a 1.5 s flourish that leaves him the stick.
-- Since 2026-12-23 (owner: "Some of our animations / cutscenes are repetitive / isnt different enough") a land has a film of its own in
-- Cine/ArrivalsNear (2 to 6) or Cine/ArrivalsFar (7 to 12): what only this land can do to him (docs/FILM_VARIETY.md section 3). The one
-- above is what a land without one gets, and what Reduced Motion's two still pictures come from. How such a film is written: OWN below.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local FlightDouble = require(script.Parent:WaitForChild("FlightDouble"))
local Client = script.Parent.Parent
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose"))
local CorridorMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CorridorMath"))
local ZonesConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig"))
local Routes = require(script.Parent:WaitForChild("SectionRoutes"))

local HorizonFilm = {}

local GATE, VIEW, HOME, LENGTH = 0.85, 2.1, 3.2, 4.05 -- scene seconds each part ends at; the two slow beats and the pace make it 6 real ones
local SWAP = 3.67 -- he has turned round: the double gives way to the real character
local REAL = 6.2 -- what the whole film takes of the server's clock
local RACE = 2.5 -- seconds his whole line through the land would take: the film leaves it at GATE
local COME = 1.4 -- seconds he is on his way home: the film joins him on it
local DRIFT = 8 -- studs a second the real character moves on at
local BRAKE = 0.45 -- seconds it takes to slow to it
local LEAD = 25 -- studs the lens follows him at
local SLACK, CEILING = 8, 2 -- FlightServer WATCHDOG_SLACK, WATCHDOG_CEILING
local DIR, UP, RIGHT = CorridorMath.DIR, CorridorMath.UP, CorridorMath.RIGHT
local WHITE = Color3.new(1, 1, 1)
local DIM = { [2] = -0.3, [8] = -0.3, [9] = -0.1, [10] = -0.1, [11] = -0.3, [12] = -0.2 } -- white cloud, ice, marble and walls of neon: the film holds their light down, or their shapes burn out

-- the ways home SectionRoutes' Ways name by their number: { degrees to the right, degrees up, studs out in the land he turns home }
local WAYS = {}
for _, w in { { 3, 200 }, { -12, 200 }, { 15, 200 }, { 3, 120 }, { -12, 120 } } do
	for _, right in { 0, 16, -16, 32, -32, 48, -48 } do
		table.insert(WAYS, { right, w[1], w[2] })
	end
end

local D = math.rad(1)
-- hanging in the air upright with his arms wide, his face to the new land
BodyPose.POSES.horizonAwe = { Root = Vector3.new(34 * D, 0, 0), Waist = Vector3.new(9 * D, 0, 0), Neck = Vector3.new(24 * D, 0, 0), LArm = Vector3.new(24 * D, 0, -78 * D), RArm = Vector3.new(24 * D, 0, 78 * D),
	LElbow = Vector3.new(16 * D, 0, 0), RElbow = Vector3.new(16 * D, 0, 0), LLeg = Vector3.new(-6 * D, 0, -8 * D), RLeg = Vector3.new(20 * D, 0, 8 * D), LKnee = Vector3.new(-14 * D, 0, 0), RKnee = Vector3.new(-46 * D, 0, 0) }
-- treading air, a look back over the shoulder
BodyPose.POSES.horizonHang = { Waist = Vector3.new(4 * D, 0, 0), Neck = Vector3.new(8 * D, 0, 0), LArm = Vector3.new(14 * D, 0, -40 * D), RArm = Vector3.new(14 * D, 0, 40 * D),
	LElbow = Vector3.new(34 * D, 0, 0), RElbow = Vector3.new(34 * D, 0, 0), LLeg = Vector3.new(24 * D, 0, -8 * D), RLeg = Vector3.new(-6 * D, 0, 8 * D), LKnee = Vector3.new(-52 * D, 0, 0), RKnee = Vector3.new(-30 * D, 0, 0) }
-- into a land he knows, by turns: one fist first; a wave to an old friend; standing sideways on the air like on a board; rolled up small
BodyPose.POSES.knownFist = { Root = Vector3.new(6 * D, 0, 0), Neck = Vector3.new(16 * D, 0, 0), LArm = Vector3.new(-14 * D, 0, -10 * D), RArm = Vector3.new(172 * D, 0, 6 * D),
	LElbow = Vector3.new(18 * D, 0, 0), LLeg = Vector3.new(-4 * D, 0, -3 * D), RLeg = Vector3.new(58 * D, 0, 4 * D), RKnee = Vector3.new(-96 * D, 0, 0) }
BodyPose.POSES.knownWave = { Root = Vector3.new(22 * D, 0, -14 * D), Waist = Vector3.new(6 * D, 0, 8 * D), Neck = Vector3.new(18 * D, 0, 12 * D), LArm = Vector3.new(16 * D, 0, -34 * D), RArm = Vector3.new(20 * D, 0, 148 * D),
	LElbow = Vector3.new(30 * D, 0, 0), RElbow = Vector3.new(34 * D, 0, 0), LLeg = Vector3.new(10 * D, 0, -12 * D), RLeg = Vector3.new(-10 * D, 0, 10 * D), LKnee = Vector3.new(-40 * D, 0, 0), RKnee = Vector3.new(-18 * D, 0, 0) }
BodyPose.POSES.knownBoard = { Root = Vector3.new(66 * D, 58 * D, 0), Waist = Vector3.new(-12 * D, 0, 0), Neck = Vector3.new(0, -52 * D, 0), LArm = Vector3.new(20 * D, 0, -84 * D), RArm = Vector3.new(20 * D, 0, 84 * D),
	LElbow = Vector3.new(14 * D, 0, 0), RElbow = Vector3.new(14 * D, 0, 0), LLeg = Vector3.new(46 * D, 0, -26 * D), RLeg = Vector3.new(46 * D, 0, 26 * D), LKnee = Vector3.new(-64 * D, 0, 0), RKnee = Vector3.new(-64 * D, 0, 0) }
BodyPose.POSES.knownBall = { Root = Vector3.new(-30 * D, 0, 0), Waist = Vector3.new(-34 * D, 0, 0), Neck = Vector3.new(-18 * D, 0, 0), LArm = Vector3.new(74 * D, 0, 10 * D), RArm = Vector3.new(74 * D, 0, -10 * D),
	LElbow = Vector3.new(60 * D, 0, 0), RElbow = Vector3.new(60 * D, 0, 0), LLeg = Vector3.new(112 * D, 0, -4 * D), RLeg = Vector3.new(112 * D, 0, 4 * D), LKnee = Vector3.new(-122 * D, 0, 0), RKnee = Vector3.new(-122 * D, 0, 0) }

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function smoother(u)
	u = math.clamp(u, 0, 1)
	return u * u * u * (u * (u * 6 - 15) + 10)
end

------------------------------------------------------------------------------------------------ what each land does as he flies on to it

local T = FXKit.T
local C = Color3.fromRGB
local function fx(tex, n, size, life, speed, color, more)
	if not tex then
		return nil
	end
	local spec = { tex = tex, life = NumberRange.new(life * 0.7, life), size = FXKit.seq(size, 0.3), alpha = FXKit.fade(0.05, 0.12, 0.6), color = color, speed = NumberRange.new(speed * 0.5, speed), drag = 1, spread = Vector2.new(180, 180) }
	for k, v in more or {} do
		spec[k] = v
	end
	return { n = n, spec = spec }
end
local LOOP, ONCE = { book = "loop" }, { book = "once", light = 0.3, influence = 0.4 }
local LINE = { orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(90) } -- the picture is upright
-- Sfx = its sound; Fx = its burst (built the first time); At = seconds of that shot it goes off at; Up = it is thrown up from the landmark
local LANDS = {
	[2] = { Sfx = "HarpGliss", At = 0.35, Fx = function() return { fx(T.smoke, 12, { 10, 24, 36 }, 1.7, 44, FXKit.cs(C(255, 224, 246), C(222, 170, 236)), { book = "once", light = 0, influence = 1 }), fx(T.petal, 16, { 4, 4, 2 }, 2, 80, FXKit.cs(C(255, 120, 190), C(120, 200, 255)), { light = 0.1 }), fx(T.twinkle, 14, { 2, 7, 1 }, 1.8, 70, FXKit.cs(WHITE, C(255, 170, 230)), LOOP) } end },
	[3] = { Sfx = "HitThunder1", At = 0.3, Bolt = true, Fx = function() return { fx(T.lightning, 9, { 40, 60, 30 }, 0.5, 20, FXKit.cs(WHITE, C(90, 220, 255)), LOOP), fx(T.smoke, 10, { 24, 44, 60 }, 1.6, 26, FXKit.cs(C(96, 108, 150)), ONCE) } end },
	[4] = { Sfx = "ChoirSwell", At = 0.3, Fx = function() return { fx(T.star4, 1, { 60, 110, 40 }, 1.5, 0, FXKit.cs(WHITE, C(120, 210, 255))), fx(T.twinkle, 22, { 3, 10, 1 }, 1.8, 70, FXKit.cs(WHITE, C(150, 210, 255)), LOOP) } end },
	[5] = { Sfx = "HitCrater", At = 0.35, Fx = function() return { fx(T.smoke, 14, { 14, 34, 52 }, 1.7, 46, FXKit.cs(C(226, 228, 240), C(150, 156, 180)), ONCE), fx(T.line, 9, { 16, 26, 4 }, 0.9, 260, FXKit.cs(WHITE, C(170, 210, 255)), LINE) } end },
	[6] = { Sfx = "SparkleRise", At = 0.3, Fx = function() return { fx(T.nebula, 9, { 40, 80, 100 }, 2, 24, FXKit.cs(C(255, 120, 230), C(110, 70, 255)), { alpha = FXKit.fade(0.45, 0.25, 0.5) }), fx(T.twinkle, 26, { 4, 12, 1 }, 1.8, 80, FXKit.cs(WHITE, C(255, 200, 110)), LOOP) } end },
	[7] = { Sfx = "HitCrater", At = 0.35, Up = true, Fx = function() return { fx(T.smoke, 12, { 20, 48, 80 }, 2, 90, FXKit.cs(C(255, 150, 70), C(70, 48, 52)), ONCE), fx(T.ember, 44, { 5, 7, 1 }, 1.8, 190, FXKit.cs(C(255, 240, 160), C(255, 90, 30)), { accel = Vector3.new(0, -70, 0) }), fx(T.flame, 10, { 20, 44, 8 }, 0.8, 80, FXKit.cs(C(255, 230, 140), C(255, 90, 30)), LOOP) } end },
	[8] = { Sfx = "HitGlass", At = 0.3, Fx = function() return { fx(T.snow, 26, { 3, 8, 3 }, 2, 60, FXKit.cs(WHITE, C(150, 225, 255))), fx(T.shard, 18, { 6, 10, 2 }, 1.3, 120, FXKit.cs(WHITE, C(120, 225, 255))) } end },
	[9] = { Sfx = "HitBraam", At = 0.3, Beam = true, Fx = function() return { fx(T.lightning, 9, { 30, 50, 20 }, 0.5, 30, FXKit.cs(WHITE, C(110, 255, 160)), LOOP), fx(T.twinkle, 20, { 4, 11, 1 }, 1.5, 90, FXKit.cs(WHITE, C(190, 110, 255)), LOOP) } end },
	[10] = { Sfx = "RiserReverse", At = 0.1, Fx = function() return { fx(T.line, 30, { 26, 18, 2 }, 1.1, 170, FXKit.cs(C(255, 190, 90), C(160, 90, 255)), { orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(90), drag = 0, spread = Vector2.zero,
		shape = Enum.ParticleEmitterShape.Sphere, style = Enum.ParticleEmitterShapeStyle.Surface, inward = true }), fx(T.vortex, 2, { 60, 95, 20 }, 1.3, 0, FXKit.cs(C(200, 130, 255)), { spin = NumberRange.new(260) }) } end, Span = 200 },
	[11] = { Sfx = "BellToll", At = 0.35, Bolt = true, Fx = function() return { fx(T.star4, 1, { 70, 110, 30 }, 1.4, 0, FXKit.cs(WHITE, C(255, 214, 110))), fx(T.star5, 14, { 4, 6, 1 }, 1.6, 90, FXKit.cs(C(255, 226, 120)), { light = 0.2 }), fx(T.petal, 16, { 4, 4, 2 }, 2, 60, FXKit.cs(C(255, 246, 214))) } end },
	[12] = { Sfx = "ChoirSwell", At = 0.2, Fx = function() return { fx(T.rune, 2, { 40, 90, 100 }, 1.6, 0, FXKit.cs(C(255, 226, 170), C(120, 240, 230)), { spin = NumberRange.new(50) }), fx(T.star4, 24, { 5, 14, 1 }, 1.8, 90, FXKit.cs(WHITE, C(255, 214, 150))) } end },
}

local function land(z, at, share)
	local l = LANDS[z]
	if not l then
		return
	end
	local list = l.Fx()
	local b = FlightFilm.Fx("Horizon" .. z, FXKit.layers(list[1], list[2], list[3]))
	b.part.Size = if l.Span then Vector3.one * l.Span else Vector3.one * 30
	if l.Up then
		for _, layer in b.layers do
			layer.e.SpreadAngle = Vector2.new(24, 24)
		end
	end
	FlightFilm.Emit("Horizon" .. z, CFrame.new(at), nil, share or 1)
	return l
end
HorizonFilm.Land = land

-- A branching strike out of the sky onto `at` (the landmark's tip): a white core in a wide glow. down = on from there into the depth;
-- near = for a lens close to it: short steps, longer and thicker the further they are from `at`
local function bolt(at, color, wide, down, near)
	local holder = Instance.new("Part")
	holder.Name = "HorizonBolt"
	holder.Anchored, holder.CanCollide, holder.CanTouch, holder.CanQuery, holder.CastShadow = true, false, false, false, false
	holder.Transparency, holder.Size, holder.CFrame = 1, Vector3.one, CFrame.new(at) * CFrame.Angles(if down then math.pi else 0, 0, 0)
	local rng = Random.new()
	local function strike(from, lean, up, step, w, forks)
		local a, y = from, 0
		while y < up do
			y += step * rng:NextNumber(0.7, 1.2)
			local b = from + lean * y + Vector3.new(rng:NextNumber(-0.5, 0.5), 0, rng:NextNumber(-0.5, 0.5)) * step
			local s = Instance.new("Part")
			s.Anchored, s.CanCollide, s.CanTouch, s.CanQuery, s.CastShadow = true, false, false, false, false
			s.Material, s.Color = Enum.Material.Neon, WHITE:Lerp(color, 0.25)
			s.Size, s.CFrame = Vector3.new(w, w, (b - a).Magnitude + w * 0.7), holder.CFrame * CFrame.lookAt((a + b) / 2, b)
			s.Parent = holder
			if forks > 0 and rng:NextNumber() < 0.35 then
				strike(b, Vector3.new(rng:NextNumber(-1, 1), 1, rng:NextNumber(-1, 1)), step * 3, step * 0.6, w * 0.5, forks - 1)
			end
			a = b
			if near then
				step, w = step * 1.15, w * 1.15
			end
		end
	end
	local w = (wide or 14) * 0.4
	strike(Vector3.zero, Vector3.yAxis, 420, near or 44, w, if not near then 2 elseif down then 0 else 1)
	if T.beamSoft then -- the light round it: one straight shaft, because the ends of many short ones show as squares
		local s = Instance.new("Beam")
		for i, y in { 0, 420 } do
			local p = Instance.new("Attachment")
			p.Position, p.Parent = Vector3.new(0, y, 0), holder
			s["Attachment" .. i - 1], s["Width" .. i - 1] = p, w * (if near and i == 2 then 40 else 9)
		end
		s.Texture, s.TextureMode, s.TextureSpeed = T.beamSoft, Enum.TextureMode.Stretch, 0
		s.Color, s.Transparency = ColorSequence.new(color), NumberSequence.new(0.5)
		s.LightEmission, s.LightInfluence, s.FaceCamera, s.Segments = 1, 0, true, 1
		s.Parent = holder
	end
	holder.Parent = FlightFilm.Room()
	for i, x in { 0.07, 0.13, 0.24 } do
		task.delay(x, function()
			if i == 3 then
				holder:Destroy()
			else
				holder.Parent = if i == 2 then FlightFilm.Room() else nil
			end
		end)
	end
end

HorizonFilm.Bolt = bolt

-- the landmark at p answers: its burst with its lightning or its beam
local function answer(z, p, share, accent)
	local l = land(z, p, share)
	if l and l.Bolt then
		bolt(p, accent)
	elseif l and l.Beam then
		FXKit.pillar(CFrame.lookAt(p, p - Vector3.yAxis + Vector3.zAxis * 0.01), accent, 420, 70, 1.4)
	end
	return l
end

------------------------------------------------------------------------------------------------ the server's clock, the ground ahead

-- FlightServer lands a run at the latest CEILING x its budget + SLACK after its start while the flyer still moves on: the film's
-- seconds must fit in between what is flown and what is left to fly
local function fits(r, now)
	local speed = math.max(1, r.MaxSpeed)
	local budget = (r.HardMaxS - (if r.Intro then 60 else 0)) / speed
	local left = (math.min(r.HardMaxS, CorridorMath.LENGTH) - r.S) / speed + (r.GlideSeconds or 0)
	local start = math.min(r.StartClock, FlightFilm.HeldAt or math.huge)
	if r.StartClock - start > 5 then
		start = r.StartClock -- the last kept call was another run's
	end
	return now - start + REAL + left + 1.5 < CEILING * budget + SLACK
end

-- the parts of a section he has never seen come in, and his double is made, while he is still on the way to its gate
function HorizonFilm.Prepare(z)
	local zone, route = ZonesConfig.Get(z), Routes[z]
	if zone and route then
		task.defer(FlightDouble.Ready)
		for _, q in { { route.Look[1], 0, 0 }, route.View[2], route.Look } do
			task.spawn(function()
				pcall(function()
					Players.LocalPlayer:RequestStreamAroundAsync(CorridorMath.worldPos(zone.StartS + q[1], q[2], q[3]), 5)
				end)
			end)
		end
	end
end

------------------------------------------------------------------------------------------------ the flourish

-- by turns: { pose, its weight, wings = { until second, mode }, his whole figure's turn at second t }. From behind his wings hide
-- his arms and legs, so it is the turn that tells the five apart
local KNOWN = {
	{ "horizonAwe", 0.7, { { 0.4, "flare" } } },
	{ "knownFist", 0.9, { { 0.8, "ride" }, { 1, "flare" } }, function(t) -- a dart with one fist ahead that bores through
		return CFrame.Angles(0, 0, -4 * math.pi * smooth(t / 0.9))
	end },
	{ "knownWave", 0.9, { { 1, "flare" } }, function(t) -- on edge, one wing straight up, and the upper hand waves
		return CFrame.Angles(0, 0, 86 * D * smooth(t / 0.28) * (1 - smooth((t - 0.8) / 0.45)))
	end },
	{ "knownBoard", 0.9, { { 1, "flare" } }, function(t) -- upright on the air, three turns like down a slope
		return CFrame.Angles(0, 0, 34 * D * math.sin(t * 9) * (1 - smooth((t - 0.75) / 0.5))) * CFrame.Angles(0, -30 * D * math.sin(t * 9) * (1 - smooth((t - 0.75) / 0.5)), 0)
	end },
	{ "knownBall", 0.9, { { 0.72, "ride" }, { 1.05, "flare" } }, function(t) -- head over heels, and the wings fling him open
		return CFrame.Angles(-4 * math.pi * smooth(t / 0.85), 0, 0)
	end },
}

local flying = nil -- the running flourish's connection
local known = math.random(#KNOWN) -- whose turn it was in KNOWN
local function flourish(z, zone, r, new)
	local State = FlightFilm.State
	local calm = State.Settings.ReducedMotion == true
	State.PlaySfx("WhooshFast")
	State.PlaySfx("SparkleRise", { Volume = 0.5 })
	if calm then
		return
	end
	if flying then
		flying:Disconnect()
	end
	FlightFilm.Lines(0.6, WHITE:Lerp(zone.Colors.Accent, 0.4))
	State.Signals.FovPunch:Fire(100, 0.7)
	local me = FlightFilm.Root()
	if me then
		local from = me.Position + UP * 9 + DIR * 30
		FXKit.pillar(CFrame.lookAt(from, from + DIR), zone.Colors.Accent, 260, 12, 1.2)
		local on = me.Position + DIR * math.max(190, r.MaxSpeed * 1.3) + UP * 60 -- so far on and so high that he does not fly into it
		local l = if new then answer(z, on, 0.9, zone.Colors.Accent) else land(z, on, 0.45)
		if new and l then
			State.PlaySfx(l.Sfx, { Volume = 0.8 })
			State.PlaySfx("ChoirHit", { Volume = 0.6 })
		end
	end
	local t = 0
	known = known % #KNOWN + 1
	local way = KNOWN[RunService:IsStudio() and Players.LocalPlayer:GetAttribute("QAFilmWay") or known] or KNOWN[1]
	local at, mode = 1, way[3][1][2]
	State.CineWings = mode
	flying = RunService.PreSimulation:Connect(function(dt)
		t += dt
		local now = FlightFilm.Now()
		if mode and t > way[3][at][1] and State.CineWings == mode and not now then
			at += 1
			mode = way[3][at] and way[3][at][2]
			State.CineWings = mode
		end
		FlightFilm.Lean(way[1], if now then 0 else smooth(t / 0.25) * (1 - smooth((t - 0.75) / 0.6)) * way[2])
		State.FilmTurn = way[4] and not now and way[4](t) or nil
		if t >= 1.5 or now or not State.Run then
			flying:Disconnect()
			flying = nil
			State.FilmTurn = nil
			if mode and State.CineWings == mode and not now then
				State.CineWings = nil
			end
			FlightFilm.Lean(nil, 0)
		end
	end)
end

------------------------------------------------------------------------------------------------ a land's own film

-- OWN: ArrivalsNear / ArrivalsFar return { [section] = function(k) -> a }; the function builds nothing before it is called.
--   a.Shots, a.Slow, a.Cues   as for Film.new, points in the WORLD; a shot's Cam and Look are functions that take no argument (k.T() is the second)
--   a.Him(t) -> CFrame        his body (FlightDouble.Flyer) at scene second t, up to a.Swap; from there on it is the real one, in k.Me()
--   a.Step(t, dt)?            moves the land's things. Place them from t, never from sums: a skip jumps to Length - 0.75
--   a.Swap, a.Length          scene seconds; the whole film, slow motion and Pace in it, may take REAL = 6.2 real ones: Studio says when it takes more
--   a.Lean                    the pose the real one takes over in ("horizonAwe"), nil = the game's own flight
--   a.Pace                    1.2 when left out
-- k, the hands: k.Z, k.Zone, k.Accent, k.Phone (a small budget), k.him (FlightDouble: Act Wings Gaze Face Mark Cut Rim HeadAt), k.State, k.T()
--   k.Me() where he really is (he drifts on along k.DIR), k.Chase() -> eye, look: the game's own view of him, where every film has to end
--   k.At({ studs from the gate, right, up }), k.Look the landmark's middle, k.Land its face, k.View(0..1) the lens' free way past it
--   k.Set(u) -> CFrame        level, at k.View(u), -Z to the landmark: 25 studs round it are free, and the line to the landmark
--   k.Race(t) -> p, way, roll    his free line in from the gate, at the speed he had (t = 0: his place at the gate); k.RaceEye(t) = the lens 25 studs behind on it
--   k.Out(kind, from, swap, length, o) -> him(t), eye(t), look(t)     ways back into the game, all of them end on k.Chase():
--       "turn" at the lens and round (the old one)   "over" from behind over the lens   "drop" / "rise" from above / below into the picture
--       "swing" the lens goes round him from o.From = V(ahead, right, up)   "rush" the lens comes after him from o.Far studs behind
--       o.Spin = rolls he makes on the way
--   k.Answer(share)           the land's burst at its landmark, with its sound   k.Bolt(at, color, wide, down, near) a strike
--   k.Part(props), k.Prop(name, scale), k.Cloud(name, scale, cf, color), k.Keep(thing)    things of this film, gone with it
--   k.Fx k.Emit k.Lines k.Light k.Day as in FlightFilm; k.Flyer = FlightDouble.Flyer; k.smooth k.smoother
local function own(z)
	for _, name in { "ArrivalsNear", "ArrivalsFar" } do -- looked up at every play: a test puts a newer one in (tools/film_lab.py)
		local m = script.Parent:FindFirstChild(name)
		local ok, list = pcall(function() return m and require(m) end)
		if not ok then
			warn("[HorizonFilm] " .. name .. ": " .. tostring(list))
		elseif list and list[z] then
			return list[z]
		end
	end
	return nil
end

-- the ways back into the game (k.Out)
local function wayOut(k, turnHim, turnLens)
	return function(kind, from, swap, length, o)
		o = o or {}
		if kind == "turn" then
			local d = SWAP - swap
			return function(t) return turnHim(t + d) end, function(t) return (turnLens(t + d)) end, function(t) return select(2, turnLens(t + d)) end
		end
		local function u(t)
			return math.clamp((t - from) / (swap - from), 0, 1)
		end
		local function over(x) -- a good way past it and back
			return 1 + 2.4 * (x - 1) ^ 3 + 1.4 * (x - 1) ^ 2
		end
		local function off(t)
			local x = u(t)
			if kind == "over" then
				return DIR * -58 * (1 - over(x)) + UP * 13 * (1 - x) * (1 - x)
			elseif kind == "drop" then
				return UP * 40 * (1 - over(x))
			elseif kind == "rise" then
				return UP * -34 * (1 - over(x))
			end
			return Vector3.zero
		end
		local function him(t)
			local x = u(t)
			local tilt = if kind == "drop" then -1.1 * (1 - smooth(x / 0.75)) elseif kind == "rise" then 1 * (1 - smooth(x / 0.75)) else 0
			return FlightDouble.Flyer(k.Me() + off(t), DIR * math.cos(tilt) + UP * math.sin(tilt), (o.Spin or 0) * 2 * math.pi * (1 - smooth(x)), 55)
		end
		local function eye(t)
			local cam, me = (k.Chase()), k.Me()
			if kind == "swing" then
				local w, a, b = smoother((t - from) / (length - from)), o.From or Vector3.new(14, 5, 1), cam - me
				local yaw0, flat0, flat1 = math.atan2(a.Y, a.X), math.sqrt(a.X * a.X + a.Y * a.Y), b:Dot(-DIR)
				local yaw = yaw0 + ((if yaw0 < 0 then -math.pi else math.pi) - yaw0) * w
				local flat = flat0 + (flat1 - flat0) * w
				return me + (DIR * math.cos(yaw) + RIGHT * math.sin(yaw)) * flat + UP * (a.Z + (b:Dot(UP) - a.Z) * w)
			elseif kind == "rush" then
				local x = math.clamp((t - from) / (length - from), 0, 1)
				return cam + (DIR * -(o.Far or 170) + UP * (o.Up or 34)) * (1 - x) ^ 3
			end
			return cam
		end
		local function look(t)
			local _, ahead = k.Chase()
			local w = smoother((t - from) / (length - from))
			return (k.Me() + off(t)):Lerp(ahead, if kind == "over" then math.max(w, 0.6) else w)
		end
		return him, eye, look
	end
end

------------------------------------------------------------------------------------------------ the film

-- o: { Zone, First, Run }; returns the film, or nil when the flourish was enough
function HorizonFilm.Play(o)
	local z, r = o.Zone, o.Run
	local zone, route = ZonesConfig.Get(z), Routes[z]
	local State = FlightFilm.State
	if not zone then
		return nil
	end
	local root = FlightFilm.Root()
	-- the tests film every section in one flight
	local again = r.Arrived and not (RunService:IsStudio() and workspace:GetAttribute("QAHorizons"))
	local him = if o.First and not again and route and root and fits(r, os.clock()) then FlightDouble.Take() else nil
	if not him then
		flourish(z, zone, r, o.First)
		if not again then
			HorizonFilm.Prepare(z + 1)
		end
		return nil
	end
	local calm = State.Settings.ReducedMotion == true
	local film = nil
	local accent = zone.Colors.Accent
	local function at(q)
		return CorridorMath.worldPos(zone.StartS + q[1], q[2], q[3])
	end
	-- his place by the run's own numbers, the same for the double and the lens, while the double stands in: FlightClient moves him on
	-- between their steps, and at a crawl his body may rest against something solid, which pushes it studs aside
	local here = nil
	local function me()
		local p = FlightFilm.Root()
		return here or if p then p.Position else CorridorMath.worldPos(r.S, r.Ox, r.Oy)
	end

	local view = workspace.CurrentCamera
	local mm0 = 12 / math.tan(math.rad(view.FieldOfView / 2))
	-- 1: on with the speed he had, low through the land; the lens stays LEAD behind him on the same line
	local pts = { view.CFrame.Position, me() }
	for _, q in route.Race do
		if zone.StartS + q[1] > r.S + 50 then
			table.insert(pts, at(q))
		end
	end
	table.insert(pts, pts[#pts] + (pts[#pts] - pts[#pts - 1]).Unit * 44)
	local race, raceLen = FlightFilm.Path(pts)
	local lead0 = (pts[2] - pts[1]).Magnitude
	local OVER = 0.92 -- the shot ends before its line does, so there is always some of it ahead of him
	local pace0 = math.clamp(r.MaxSpeed * RACE / (raceLen * OVER), 0.25, 1.5) -- share of an even speed it starts at
	local function raceU(t)
		local x = math.clamp(t / RACE, 0, 1)
		return (pace0 * x + (1 - pace0) * x * x) * OVER
	end
	local function raceHim(t, on) -- where he is on it, `on` studs further
		return math.min(raceU(t) + (lead0 + (LEAD - lead0) * smooth(t / 1.2) + on) / raceLen, 1)
	end
	local function raceWay(t, on)
		local u = raceHim(t, on + 3)
		return (race(u) - race(u - 6 / raceLen)).Unit
	end
	-- 2: he between the lens and the landmark, his face to us (his wings would hide him from behind); its answer throws him at the lens
	local lands = LANDS[z] or { At = 0.3 }
	local look = at(route.Look)
	local past = FlightFilm.Path({ at(route.View[1]), at(route.View[2]), at(route.View[3]) })
	local function viewEye(t)
		local x = math.clamp((t - GATE) / (VIEW - GATE), 0, 1)
		return past(0.55 + 0.3 * x + 0.15 * (1 - (1 - x) * (1 - x)))
	end
	local function viewHim(t) -- and the way he faces
		local eye = viewEye(t)
		local on = (look - eye).Unit
		local right = on:Cross(UP).Unit
		local blow = 1 - math.exp(-7 * math.max(0, t - GATE - lands.At))
		return eye + on * (21 - 5 * blow) + right * (7.5 - blow) - right:Cross(on) * (3.5 - 1.2 * blow), (right:Cross(UP) - right * 0.55).Unit
	end
	-- 3: out of the land at the lens, which backs away before him; then he turns round
	local from, side, far, turn, dive
	local function wayHome(t) -- the free one from the place he will be at
		local along = math.clamp((r.S + DRIFT * (HOME - t) - zone.StartS - 40) // 30, 0, 4)
		local cell = along * 8 + math.clamp((r.Ox + 100) // 50, 0, 3) * 2 + (if r.Oy < 0 then 0 else 1)
		local way = WAYS[tonumber(route.Ways:sub(cell + 1, cell + 1), 36)]
		local v = route.From
		if way then
			local a, e = math.rad(way[1]), math.rad(way[2])
			v = { math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e) }
		end
		from, far = DIR * v[1] + RIGHT * v[2] + UP * v[3], if way then way[3] else 200
		side = from:Cross(UP).Unit
		turn, dive = math.atan2(-v[2], -v[1]), math.asin(-v[3])
	end
	local function homeHim(t)
		local u = 1 - math.clamp((t - HOME) / COME + 1, 0, 1)
		return me() + from * far * u * u + UP * route.Arc * 4 * (1 - u) * u * u
	end
	local function homeWay(t)
		if t < HOME then
			local u = math.clamp((t - HOME) / COME + 1, 0, 1)
			return (from * (-2 * far) + UP * route.Arc * 4 * (1 - 3 * u)).Unit
		end
		local w = 1 - smoother((t - HOME) / (SWAP - HOME))
		local a, e = turn * w, dive * w
		return (DIR * math.cos(a) + RIGHT * math.sin(a)) * math.cos(e) + UP * math.sin(e)
	end

	-- where he is, where he flies to, how far he leans into the bend, and forward (55 = the game's own flight): he stands up as he brakes
	local function flyer(t)
		if t < GATE then
			return race(raceHim(t, 0)), raceWay(t, 0), math.clamp(raceWay(t, -14):Cross(raceWay(t, 14)).Y * 1.5, -1, 1) * smooth(t / 0.5), 55
		elseif t < VIEW then
			local p, way = viewHim(t)
			local x = math.max(0, t - GATE - lands.At)
			return p, way, 0.5 * math.sin(9 * x) * math.exp(-5 * x), 12
		end
		local up = smooth((t - HOME + 0.5) / 0.35) * (1 - smooth((t - HOME - 0.08) / (SWAP - HOME - 0.08)))
		return homeHim(t), homeWay(t), 0.9 * math.sin(math.pi * math.clamp((t - HOME) / (SWAP - HOME), 0, 1)), 55 - 38 * up
	end
	local function lens(t)
		if t < GATE then
			local p, way, k = race(raceHim(t, 0)), raceWay(t, 0), smooth(t / 0.8)
			local _, ahead = FlightFilm.Chase(me())
			-- off the game's own view and on to him at once: wherever in the corridor he comes in, he is not under the lower bar
			local aim = p + way * (4 + 16 * smooth((t - 0.25) / 0.5)) + UP * 3.4
			return race(raceU(t)) + UP * 3 * k + way:Cross(UP).Unit * 4.5 * math.sin(t * 1.3 + z) * k, ahead:Lerp(aim, smooth(t / 0.2))
		elseif t < VIEW then
			return viewEye(t), look:Lerp(viewHim(t), 0.2)
		end
		local p = homeHim(t)
		local u = math.clamp((t - HOME) / COME + 1, 0, 1)
		local eye, to = side * 2.2 - from * (24 - 14.7 * smooth(u)) - UP * (2.5 * (1 - u) + 0.3), p + UP * 1.4
		if t > HOME then -- to the flight camera's own place, which lies on the same side of him
			local cam, ahead = FlightFilm.Chase(me())
			local w, own = smoother((t - HOME) / (LENGTH - HOME)), cam - me()
			-- back first, then round: the wings sweep past between the two as he turns, up to 9 studs from him
			eye = eye.Unit:Lerp(own.Unit, w).Unit * (eye.Magnitude + (own.Magnitude - eye.Magnitude) * smooth((t - HOME) / 0.38))
			to = to:Lerp(ahead, smoother((t - HOME - 0.15) / (LENGTH - HOME - 0.15)))
		end
		return p + eye, to
	end

	-- the land's own film
	local make = if calm then nil else own(z)
	if make then
		local kept = {}
		local k = { Z = z, Zone = zone, Accent = accent, him = him, State = State, Run = r, Look = look, Land = at(route.Land), At = at, View = past, Me = me, DIR = DIR, RIGHT = RIGHT, UP = UP,
			Phone = UserInputService.TouchEnabled and not UserInputService.MouseEnabled, Fx = FlightFilm.Fx, Emit = FlightFilm.Emit, Lines = FlightFilm.Lines, Light = FlightFilm.Light, Day = FlightFilm.Day, Room = FlightFilm.Room,
			Flyer = FlightDouble.Flyer, Bolt = bolt, smooth = smooth, smoother = smoother }
		function k.T()
			return if film then film.T else 0
		end
		function k.Chase()
			return FlightFilm.Chase(me())
		end
		function k.Set(u)
			local eye = past(u or 0.85)
			return CFrame.lookAt(eye, Vector3.new(look.X, eye.Y, look.Z))
		end
		function k.Race(t)
			return race(raceHim(t, 0)), raceWay(t, 0), math.clamp(raceWay(t, -14):Cross(raceWay(t, 14)).Y * 1.5, -1, 1) * smooth(t / 0.5)
		end
		function k.RaceEye(t)
			return race(raceU(t)) + UP * 3 * smooth(t / 0.8)
		end
		function k.Keep(thing)
			table.insert(kept, thing)
			thing.Parent = thing.Parent or FlightFilm.Room()
			return thing
		end
		function k.Part(props)
			local q = Instance.new(props.ClassName or "Part")
			q.Anchored, q.CanCollide, q.CanTouch, q.CanQuery, q.CastShadow = true, false, false, false, false
			q.TopSurface, q.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
			for name, v in props do
				if name ~= "ClassName" then
					q[name] = v
				end
			end
			return k.Keep(q)
		end
		function k.Prop(name, scale)
			local m = FlightFilm.Prop(name, scale)
			return m and k.Keep(m)
		end
		function k.Cloud(...)
			local c = FlightFilm.Cloud(...)
			return c and k.Keep(c)
		end
		function k.Answer(share)
			local l = answer(z, k.Land, share or 1, accent)
			if l and l.Sfx then
				State.PlaySfx(l.Sfx)
			end
		end
		k.Out = wayOut(k, function(t)
			if not from then
				wayHome(t)
			end
			return FlightDouble.Flyer(flyer(math.max(t, VIEW)))
		end, function(t)
			if not from then
				wayHome(t)
			end
			return lens(math.max(t, VIEW))
		end)
		local a = make(k)
		local cues = a.Cues or {}
		if DIM[z] then
			table.insert(cues, { At = 0.03, Do = function() FlightFilm.Day(z, 0.1, DIM[z], 0.15) end }) -- after the section has asked for its own light
			table.insert(cues, { At = a.Length - 0.35, Keep = true, Do = function() FlightFilm.Day(z, 0.9) end })
		end
		him.Act("flight", 0.01)
		State.CineWings = "flare"
		film = FlightFilm.Play({
			Name = "Horizon " .. z,
			Double = him,
			Alone = true,
			Skip = a.Length - 0.75,
			Free = a.Length - 0.35,
			Film = { Pace = a.Pace or 1.2, Length = a.Length, Shots = a.Shots, Slow = a.Slow, Cues = cues },
			Pace = function(f)
				local w = 1 - smooth(f.T / BRAKE)
				return DRIFT + (r.MaxSpeed - DRIFT) * math.max(w, smooth((f.T - (a.Length - 0.8)) / 0.8))
			end,
			Step = function(f, dt)
				local t = f.T
				here = if t < a.Swap then CorridorMath.worldPos(r.S, r.Ox, r.Oy) else nil
				if t < a.Swap then
					him.Put(a.Him(t), workspace.CurrentCamera.CFrame.Position)
				else
					him.Swap()
					State.CineWings, State.FilmAlone = "launch", nil
				end
				if a.Step then
					a.Step(t, dt)
				end
				if a.Lean then
					FlightFilm.Lean(a.Lean, smooth((t - 0.05) / 0.35) * (1 - smooth((t - a.Swap) / (a.Length - a.Swap))))
				end
			end,
			Done = function(why)
				State.CineWings, State.FilmAlone = nil, nil
				for _, thing in kept do
					thing:Destroy()
				end
				if RunService:IsStudio() and why == "End" and film.Real > REAL then
					warn(string.format("[HorizonFilm] land %d takes %.2f real seconds, %.1f are allowed", z, film.Real, REAL))
				end
				HorizonFilm.Prepare(z + 1)
			end,
		})
		if film then
			r.Arrived = true
		else
			him.Destroy()
			State.CineWings = nil
			for _, thing in kept do
				thing:Destroy()
			end
		end
		return film
	end

	local shots, slow
	if calm then
		shots = {
			{ At = 0, Cam = viewEye(VIEW), Look = look:Lerp(viewHim(VIEW), 0.2), Mm = 22 },
			{ At = 2.4, Cam = function() return (FlightFilm.Chase()) end, Look = function() return select(2, FlightFilm.Chase()) end, Mm = 17.1 },
		}
	else
		local function eye()
			return (lens(film.T))
		end
		local function to()
			return select(2, lens(film.T))
		end
		shots = {
			{ At = 0, Cam = eye, Look = to, Mm = { mm0, 21 }, Roll = 0, Hand = 0.15, Ease = "Out" },
			{ At = GATE, Cam = eye, Look = to, Mm = { 21, 24 }, Roll = { 4, 0 }, Hand = 0.2, Ease = "Linear" },
			{ At = VIEW, Cam = eye, Look = to, Mm = { 22, 46 }, Ease = "In" },
			{ At = HOME, Cam = eye, Look = to, Mm = 46 }, -- Step widens it as the lens goes back
		}
		slow = { { At = 0.14, Speed = 0.3, For = 0.32, In = 0.06, Out = 0.25 }, { At = HOME - 0.08, Speed = 0.3, For = 0.42, In = 0.08, Out = 0.25 } }
	end

	local cues = { { At = 0.02, Sfx = "CueWonder", Opts = { FadeIn = 0.4 } } }
	local function sfx(t, key, opts)
		table.insert(cues, { At = t, Sfx = key, Opts = opts })
	end
	local function act(t, fn)
		table.insert(cues, { At = t, Do = fn })
	end
	him.Act("flight", 0.01)
	if calm then
		him.Act("headHold", 0.01)
		him.Wings("open")
		him.Gaze(look)
	else
		-- the gate bursts round him
		sfx(0, "WhooshBig")
		sfx(0.3, "FeatherFlutter", { Volume = 0.7 })
		act(0, function()
			him.Act("horizonAwe", 0.2)
			him.Wings("open")
			him.Face("awe")
		end)
		-- and he is off into the land
		sfx(0.42, "WingFlapBig")
		sfx(0.5, "WhooshBy")
		sfx(GATE - 0.3, "WhooshFast")
		sfx(0.6, "GlideWind", { For = 1.5, FadeOut = 0.6 })
		act(0.42, function()
			him.Act("flight", 0.2)
			him.Wings("beat")
			FlightFilm.Lines(0.8, WHITE)
		end)
		-- the landmark
		act(GATE, function()
			him.Cut()
			him.Act("horizonHang", 0.01)
			him.Gaze(look)
		end)
		act(GATE + lands.At, function()
			answer(z, at(route.Land), 1, accent)
			him.Act("handsOnHead")
			him.Wings("open")
			him.Mark("shock")
		end)
		act(GATE + lands.At + 0.3, function() -- did you see that
			him.Gaze(function() return workspace.CurrentCamera.CFrame.Position end)
		end)
		table.insert(cues, { At = GATE + lands.At, Shake = { 0.8, 0.5 } })
		if lands.Sfx then
			sfx(GATE + lands.At, lands.Sfx)
		end
		-- a breath, then straight at the lens
		sfx(VIEW - 0.42, "Hush", { For = 0.4, To = 0.08 })
		sfx(VIEW + 0.1, "WhooshBig")
		act(VIEW, function()
			State.FilmAlone = "Clear"
			him.Cut()
			him.Act("flight", 0.01)
			him.Wings("beat")
		end)
		sfx(HOME - 0.36, "WingFlapBig")
		act(HOME - 0.55, function() -- a fist up, and both pulled in as he stops at the lens
			him.Act("fistPull")
			him.Face("laugh")
		end)
		act(HOME - 0.36, function() him.Wings("open") end)
		sfx(HOME - 0.08, "ChoirHit")
		-- round, and on
		act(HOME + 0.1, function()
			him.Act("horizonAwe", 0.35) -- the real one's pose where he takes over
			him.Gaze(nil)
			him.Wings("beat")
		end)
		sfx(HOME + 0.14, "WhooshBy")
		if FXKit.T.feather then
			FlightFilm.Fx("HorizonFeathers", FXKit.layers({ n = 12, spec = { tex = FXKit.T.feather, life = NumberRange.new(0.7, 1.3), size = FXKit.seq({ 0.5, 0.7, 0.5 }, 0.2), alpha = FXKit.fade(0, 0.1, 0.6), color = FXKit.cs(WHITE),
				speed = NumberRange.new(5, 13), drag = 2.5, spread = Vector2.new(180, 180), rot = NumberRange.new(0, 360), spin = NumberRange.new(-120, 120), accel = Vector3.new(0, -5, 0), light = 0.1, influence = 0.6 } })).part.Size = Vector3.new(7, 4, 3)
			act(SWAP - 0.1, function() FlightFilm.Emit("HorizonFeathers", CFrame.new(me()), nil, 1) end)
		end
		act(SWAP - 0.1, function()
			State.CineWings, State.FilmAlone = "launch", nil
		end)
		if DIM[z] then
			act(0.03, function() FlightFilm.Day(z, 0.1, DIM[z], 0.15) end) -- after the section has asked for its own light
			table.insert(cues, { At = LENGTH - 0.35, Keep = true, Do = function() FlightFilm.Day(z, 0.9) end }) -- not before the lens is past his wings: light ones burn out white
		end
	end

	State.CineWings = "flare"
	local over = if calm then 3 else LENGTH
	film = FlightFilm.Play({
		Name = "Horizon " .. z,
		Double = him,
		Alone = true,
		Skip = if calm then 2.4 else LENGTH - 0.75,
		Free = over - 0.35,
		Film = { Pace = 1.2, Least = 1.2, Length = over, Shots = shots, Slow = slow, Cues = cues },
		Pace = function(f)
			local w = 1 - smooth(f.T / BRAKE)
			return DRIFT + (r.MaxSpeed - DRIFT) * math.max(w, smooth((f.T - (over - 0.8)) / 0.8))
		end,
		Step = function(f, dt)
			local t = f.T
			if calm then
				if t < 2.4 then
					local p, way = viewHim(VIEW)
					him.Put(FlightDouble.Flyer(p, way, 0, 12), viewEye(VIEW))
				else
					him.Swap()
				end
				return
			end
			here = if t < SWAP then CorridorMath.worldPos(r.S, r.Ox, r.Oy) else nil
			if not from and t > GATE then
				wayHome(t)
			end
			if t < SWAP then
				local p, way, roll, lean = flyer(t)
				him.Put(FlightDouble.Flyer(p, way, roll, lean), (lens(t)))
			else
				him.Swap()
			end
			if t < GATE then -- the lens leans into the bends a little less than he does
				local s = shots[1]
				s.Roll += (math.clamp(math.deg(select(3, flyer(t))) * 0.22, -10, 10) - s.Roll) * (1 - math.exp(-7 * dt))
			end
			shots[4].Mm = 46 - 31.7 * smooth((t - HOME) / 0.52)
			FlightFilm.Lean("horizonAwe", smooth((t - 0.05) / 0.35) * (1 - smooth((t - SWAP) / (LENGTH - SWAP))))
		end,
		Done = function()
			State.CineWings, State.FilmAlone = nil, nil
			HorizonFilm.Prepare(z + 1)
		end,
	})
	if film then
		r.Arrived = true
	else
		him.Destroy()
		State.CineWings = nil
	end
	return film
end

return HorizonFilm
