--!nocheck
-- Cine/TakeoffFilm (2026-12-21, docs/FILM_PLAN.md row 8): the launch, from the press of the button to the open sky behind the clouds.
-- The pad's wings fan open, draw the daylight out of the sky, and the clouds ahead close into a wall; he crouches and looks up;
-- one held breath low behind him; the crack: the wings slam down, dust and grass race away over the ground, the camera is thrown
-- back; close under him: he shoots up over the lens, punches the wall open in a ring and rises before a golden sun in a deep sky,
-- arms and wings thrown wide; the lens behind the wall sees him come, he bursts past it into the day and the camera swings in
-- behind him.
-- Whole on a session's first launch (6.6 s, a Perfect 8 s: the pass by the lens in slow motion), then 3.6 s: this one's short cut
-- and three others (Cine/TakeoffWays), by turns; the second of them only 2.4 s.
-- FlightClient plays it at the press (resolveTiming, timing and request unchanged). The server's answer waits for the crack
-- (HoldsRun); the clock waits for the answer. The studs he is flown (Pace) cost the stamina they always cost.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local FilmSpeed = require(script.Parent:WaitForChild("FilmSpeed"))
local Client = script.Parent.Parent
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose"))
local HubAmbience = require(Client:WaitForChild("Flight"):WaitForChild("HubAmbience"))
local CloudWall = require(script.Parent:WaitForChild("CloudWall"))
local CorridorMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CorridorMath"))
local WorldConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorldConfig"))

local TakeoffFilm = {}

local CRACK = { Whole = 2.1, Short = 0.8, Way = { [2] = 0.7 } } -- scene second of the crack; Way = the short ones that have their own
local HEEL = 1.7 -- of the cut from his face to the deck behind him
local TAIL = 2.1 -- from the crack to the end
-- studs a scene second he is shot up at, the cloud wall and the lens behind it (corridor studs). Slow wings get all three
-- shorter by the same share (down to SLOWEST), or the film would eat half of a beginner's flight
local BOOST, WALL_S, LENS_S = 118, 84, 141
local SLOWEST = 0.62
local SKY = 0.5 -- seconds after the crack: the cut to the lens under the wall
local OPENS = 0.72 -- the wall is punched open
local FRONT = 1.05 -- the cut to the lens behind it
local DIR, UP = CorridorMath.DIR, CorridorMath.UP
local COLOR = { Perfect = Color3.fromRGB(255, 190, 40), Good = Color3.fromRGB(205, 222, 228), Miss = Color3.fromRGB(80, 235, 255) } -- the colours of the pad's power
local WHITE = Color3.new(1, 1, 1)
local GOLD = Color3.fromRGB(255, 222, 150)
-- the sky behind the clouds is section 8's painted one (Flight/EventSky, SaturnianIceRings), under a light that lets the ring, the
-- clouds and him stand out of it; the bloom is held down, or white clouds in the hub's noon sun fill the picture with white
local DEEP_SKY = { Bk = "85738857831502", Dn = "75091868671987", Ft = "92025312488210", Lf = "93929845819438", Rt = "110904535288788", Up = "73070737047904" }
local DEEP = { Ambient = Color3.fromRGB(66, 86, 142), OutdoorAmbient = Color3.fromRGB(80, 104, 170), Brightness = 1.5, ExposureCompensation = -0.2,
	AtmosphereDensity = 0.36, AtmosphereColor = Color3.fromRGB(44, 92, 204), AtmosphereDecay = Color3.fromRGB(18, 46, 140), Haze = 0.8, Glare = 0, Bloom = 0.12 }

local D = math.rad(1)
local function pose(p)
	for k, v in p do
		if k ~= "RootDrop" then
			p[k] = v * D
		end
	end
	return p
end
local function V(x, y, z)
	return Vector3.new(x, y or 0, z or 0)
end
-- coiled on the pad, eyes on the sky; shot straight up; a fist through the clouds
BodyPose.POSES.padCharge = pose({ RootDrop = V(0.24), Waist = V(-34), Neck = V(52), LArm = V(-66, 0, -30), RArm = V(-66, 0, 30), LElbow = V(16), RElbow = V(16),
	LLeg = V(60, 0, -7), RLeg = V(60, 0, 7), LKnee = V(-100), RKnee = V(-100) })
BodyPose.POSES.skyShot = pose({ Waist = V(6), Neck = V(44), LArm = V(-20, 0, -9), RArm = V(-20, 0, 9), LElbow = V(5), RElbow = V(5), LLeg = V(-8, 0, -3), RLeg = V(-8, 0, 3), LKnee = V(-5), RKnee = V(-5) })
BodyPose.POSES.cloudPunch = pose({ Waist = V(8, -16), Neck = V(46, 10), LArm = V(-46, 0, -24), RArm = V(174, 0, 8), LElbow = V(34), RElbow = V(5),
	LLeg = V(-12, 0, -6), RLeg = V(36, 0, 8), LKnee = V(-10), RKnee = V(-74) })
-- through it, his face to the lens: both arms thrown up and out, the legs kicked (one arm beside the head was a salute there)
BodyPose.POSES.cloudCheer = pose({ Waist = V(12), Neck = V(20), LArm = V(164, 0, -54), RArm = V(164, 0, 54), LElbow = V(12), RElbow = V(12),
	LLeg = V(-12, 0, -13), RLeg = V(34, 0, 13), LKnee = V(-18), RKnee = V(-72) })
-- upright before the sun, thrown wide open: the lens behind him sees the whole spread of the wings
BodyPose.POSES.sunRise = pose({ Root = V(45), Waist = V(12), Neck = V(24), LArm = V(150, 0, -38), RArm = V(150, 0, 38), LElbow = V(10), RElbow = V(10),
	LLeg = V(-10, 0, -9), RLeg = V(24, 0, 9), LKnee = V(-14), RKnee = V(-46) })

-- under him the lens looks up the line he flies on: he is turned up out of it, so that it sees the faces of his wings and not their edge
local function up(p)
	p = table.clone(p)
	p.Root = V(35) * D
	return p
end
BodyPose.POSES.skyTurn, BodyPose.POSES.skyPunch = up(BodyPose.POSES.skyShot), up(BodyPose.POSES.cloudPunch)
BodyPose.POSES.skyRise = {} -- from one of the last three to the next, mixed anew every frame

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function out(u)
	u = math.clamp(u, 0, 1)
	return 1 - (1 - u) * (1 - u) * (1 - u)
end
local function back(u) -- ease out with an overshoot
	u = math.clamp(u, 0, 1) - 1
	return 1 + 2.4 * u * u * u + 1.4 * u * u
end

------------------------------------------------------------------------------------------------ the sun

-- It stands on the line from the lens through him, as far off as a sun: it is placed anew every frame. Soft layers of light
-- (effects), shafts that turn slowly round it, and mist that drifts over its foot.
local SUN_WAY = V(-0.1, 0.82, -0.565).Unit -- steeply up: the deep sky is behind him there, not the far end of the section
local SUN_FAR = 90
local function shafts(part)
	if part:FindFirstChildOfClass("Beam") or not FXKit.T.godray then
		return
	end
	for i = 1, 11 do
		local a = i / 11 * 2 * math.pi + (i % 3) * 0.13
		local side = V(math.cos(a), math.sin(a))
		local a0, a1, b = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		a0.Position, a1.Position = side * 6, side * (44 + 17 * (i % 3))
		b.Attachment0, b.Attachment1, b.Texture, b.TextureMode, b.TextureSpeed = a0, a1, FXKit.T.godray, Enum.TextureMode.Stretch, 0
		b.Color, b.Transparency = FXKit.cs(Color3.fromRGB(255, 232, 176), Color3.fromRGB(255, 142, 74)), FXKit.seqT({ 0, 0.45, 0.4, 0.7, 1, 1 })
		b.LightEmission, b.LightInfluence, b.FaceCamera, b.Segments, b.Enabled = 1, 0, true, 1, false
		b.Width0, b.Width1 = 3, 13 + 7 * (i % 2)
		a0.Parent, a1.Parent, b.Parent = part, part, part
	end
end
local function shine(on)
	for _, name in { "TakeoffSun", "TakeoffMist" } do
		local s = FlightFilm.Fx(name)
		for _, d in s.part:GetChildren() do
			if d:IsA("Beam") then
				d.Enabled = on
			end
		end
		if not on then
			for _, l in s.layers do
				l.e:Clear()
			end
		end
	end
end
local function sunFrame(eye, t)
	local face = CFrame.lookAt(eye + SUN_WAY * SUN_FAR + V(0, 3), eye)
	return face * CFrame.Angles(0, 0, t * 0.35), face * CFrame.new(0, -15, 8)
end

------------------------------------------------------------------------------------------------ the pad's great wings

local fan = nil -- { Part, Rest, Hinge, Axis, Size, K = 0 the wing itself, 1, 2 the fans behind it }

local function buildFan()
	fan = {}
	for _, m in HubAmbience.Moving or {} do
		if m.Rig and m.Rig.Radial and m.Part.Parent then
			for k = 0, 2 do
				local p = m.Part
				if k > 0 then
					p = m.Part:Clone()
					p:ClearAllChildren()
					p.Name = "FanWing"
					p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = false, false, false, false
				end
				table.insert(fan, { Part = p, Rest = m.Rest, Hinge = m.Hinge, Axis = m.Axis, Size = m.Part.Size, K = k })
			end
		end
	end
end

-- wide 0..1 = fanned open and grown, lift 0..1 = drawn up and trembling, slam 0..1 = beaten down
local function moveFan(wide, lift, slam, t)
	local size = 1 + 0.42 * wide * (1 - 0.4 * slam)
	local shiver = if lift > 0 and slam <= 0 then math.sin(t * 71) * 1.1 * lift else 0
	for _, f in fan do
		if f.K > 0 then
			local on = wide > 0.03
			f.Part.Parent = if on then FlightFilm.Room() else nil
			if not on then
				continue
			end
		end
		local deg = -(12 + 27 * f.K) * wide + 15 * lift * (1 - 0.35 * f.K) - (58 - 12 * f.K) * slam + shiver
		f.Part.Size = f.Size * size * (1 + 0.07 * f.K * wide)
		f.Part.CFrame = CFrame.new(f.Hinge) * CFrame.fromAxisAngle(f.Axis, math.rad(deg)) * CFrame.new((f.Rest.Position - f.Hinge) * size * (1 + 0.07 * f.K * wide)) * f.Rest.Rotation
	end
end

local function restFan()
	for _, f in fan or {} do
		if f.K > 0 then
			f.Part:Destroy()
		else
			f.Part.Size, f.Part.CFrame = f.Size, f.Rest
		end
	end
	fan = nil
end

-- the pad's light hoops and arrows, which would stand right in the hole
local holo = nil
local function fadeHolo(k)
	if not holo then
		if k <= 0 then
			return
		end
		holo = {}
		local hub = workspace:FindFirstChild("HubIsland")
		local pad = hub and hub:FindFirstChild("LaunchPad")
		for _, d in pad and pad:GetDescendants() or {} do
			if d.Name == "Way" or d.Parent.Name == "BoostRing" or d.Parent.Parent.Name == "BoostRing" then
				table.insert(holo, d)
			end
		end
	end
	for _, p in holo do
		if p.Name == "Way" then
			p.Enabled = k < 0.5
		elseif p.LocalTransparencyModifier ~= k then
			p.LocalTransparencyModifier = k
		end
	end
	if k <= 0 then
		holo = nil
	end
end

------------------------------------------------------------------------------------------------ effects

local R = FXKit.recipe
local function effects()
	local T = FXKit.T
	local E = Enum
	FlightFilm.Room()
	local drum = FlightFilm.Drum
	FlightFilm.GroundRing("TakeoffDust", 17) -- off the pad
	-- what the blow tears loose goes up in front of the pad and leans away from the lens, which stands in the ring itself
	local function loose(tex, n, size, speed, color, more)
		if not tex then
			return nil
		end
		local spec = { tex = tex, life = NumberRange.new(0.9, 1.6), size = FXKit.seq(size, 0.3), alpha = FXKit.fade(0, 0.04, 0.75), color = color, speed = NumberRange.new(speed * 0.45, speed), drag = 1.7,
			spread = Vector2.new(30, 30), accel = V(0, -22, 0), light = 0, influence = 1, spin = NumberRange.new(-260, 260), shape = E.ParticleEmitterShape.Box }
		for k, v in more or {} do
			spec[k] = v
		end
		return { n = n, spec = spec }
	end
	local RGB = Color3.fromRGB
	FlightFilm.Fx("TakeoffLoose", FXKit.layers(
		loose(T.petal, 14, { 0.5, 0.48, 0.25 }, 62, FXKit.cs(RGB(126, 208, 96), RGB(172, 228, 124))),
		loose(T.petal, 10, { 0.55, 0.5, 0.25 }, 54, FXKit.cs(RGB(255, 196, 228))),
		loose(T.feather, 9, { 0.75, 0.8, 0.6 }, 66, FXKit.cs(WHITE), { life = NumberRange.new(1.4, 2.2), accel = V(0, -8, 0), influence = 0.6 }),
		loose(T.cubes, 12, { 0.42, 0.38, 0.2 }, 58, FXKit.cs(RGB(206, 200, 190)), { book = "pick", grid = 2, accel = V(0, -60, 0) }),
		loose(T.line, 8, { 1.6, 3, 0.6 }, 130, FXKit.cs(WHITE, GOLD), { life = NumberRange.new(0.25, 0.4), light = 0.7, influence = 0, accel = Vector3.zero, spin = NumberRange.new(0), rot = NumberRange.new(90), spread = Vector2.new(12, 12), orient = E.ParticleOrientation.VelocityParallel, alpha = FXKit.fade(0.2, 0.1, 0.5) })))
		.part.Size = V(26, 1, 7)
	-- light drawn in to him while the wings charge
	local pull = FlightFilm.Fx("TakeoffPull", FXKit.layers(
		if T.line then { n = 7, tint = "soft", spec = { tex = T.line, life = NumberRange.new(0.35, 0.5), size = FXKit.seq({ 1.9, 1.2, 0.2 }, 0.2), alpha = FXKit.fade(0.1, 0.3, 0.9), speed = NumberRange.new(30, 40),
			spread = Vector2.zero, orient = E.ParticleOrientation.VelocityParallel, rot = NumberRange.new(90), shape = E.ParticleEmitterShape.Sphere, style = E.ParticleEmitterShapeStyle.Surface, inward = true } } else nil,
		if T.twinkle then { n = 3, tint = "soft", spec = { tex = T.twinkle, book = "loop", life = NumberRange.new(0.4, 0.6), size = FXKit.seq({ 0.3, 1.3, 0.1 }, 0.3), alpha = FXKit.fade(0, 0.2, 0.8), speed = NumberRange.new(18, 26),
			spread = Vector2.zero, shape = E.ParticleEmitterShape.Sphere, style = E.ParticleEmitterShapeStyle.Surface, inward = true } } else nil))
	pull.part.Size = V(30, 22, 30)
	-- vapour left hanging round the hole he tears in the air
	FlightFilm.Fx("TakeoffVapour", FXKit.layers(drum(T.smoke or T.dust, 11, NumberRange.new(16, 26), { 1.6, 3.6, 5 }, NumberRange.new(0.5, 0.8), FXKit.cs(WHITE), { book = if T.smoke then "once" else nil, alpha = FXKit.fade(0.45, 0.1, 0.4) }))).part.Size = V(11, 1, 11)
	-- the wall punched open: cloud torn off the rim and flung out all round, so the middle stays clear; light fans out behind him.
	-- The puffs take the scene's light, not their own: self-lit they filled the picture with white
	local star = R.impact(34)
	if star then
		star.spec.life = NumberRange.new(0.12)
	end
	local puffs = drum(T.smoke or T.dust, 26, NumberRange.new(30, 62), { 5, 9, 13 }, NumberRange.new(0.8, 1.4), FXKit.cs(WHITE), { book = if T.smoke then "once" else nil, light = 0, influence = 1 })
	local hole = FlightFilm.Fx("TakeoffHole", FXKit.layers(
		puffs, star,
		if T.line then { n = 14, tint = "soft", spec = { tex = T.line, life = NumberRange.new(0.35, 0.6), size = FXKit.seq({ 2.4, 3.4, 0.8 }, 0.25), alpha = FXKit.fade(0.05, 0.1, 0.5), speed = NumberRange.new(110, 190), drag = 1.2,
			spread = Vector2.new(24, 24), orient = E.ParticleOrientation.VelocityParallel, rot = NumberRange.new(90) }, flash = true } else nil,
		R.twinkles(14)))
	hole.part.Size = V(56, 6, 56)
	-- the sun: three soft lights in one another, the shafts, and the mist over its foot
	local function glow(size, alpha, color)
		return { n = 1, spec = { tex = T.glow, locked = true, life = NumberRange.new(2.4), size = FXKit.seq({ size * 0.6, size, size * 1.06 }, 0.1), alpha = FXKit.fade(alpha, 0.05, 0.8), color = FXKit.cs(color), light = 1, influence = 0, speed = NumberRange.new(0) } }
	end
	shafts(FlightFilm.Fx("TakeoffSun", FXKit.layers(glow(124, 0.5, RGB(255, 104, 58)), glow(58, 0.2, RGB(255, 172, 84)), glow(27, 0, RGB(255, 240, 204)))).part)
	FlightFilm.Fx("TakeoffMist", FXKit.layers({ n = 11, spec = { tex = T.smoke or T.dust, book = if T.smoke then "once" else nil, locked = true, life = NumberRange.new(1.8, 2.6), size = FXKit.seq({ 20, 32, 38 }, 0.25), alpha = FXKit.fade(0.5, 0.2, 0.5),
		color = FXKit.cs(RGB(255, 204, 168), RGB(172, 156, 232)), light = 0.2, influence = 0.3, speed = NumberRange.new(2, 6), spread = Vector2.new(180, 180), shape = E.ParticleEmitterShape.Box, spin = NumberRange.new(-14, 14) } }))
		.part.Size = V(96, 8, 4)
end

local function trail(rootPart, color)
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a0.Name, a1.Name = "TakeoffTrail0", "TakeoffTrail1"
	a0.Position, a1.Position = V(-1.6, 0, 0), V(1.6, 0, 0)
	a0.Parent, a1.Parent = rootPart, rootPart
	local t = Instance.new("Trail")
	t.Name = "TakeoffTrail"
	t.Attachment0, t.Attachment1 = a0, a1
	t.Texture = FXKit.T.trail or ""
	t.TextureMode = Enum.TextureMode.Stretch
	t.FaceCamera = true
	t.Lifetime = 0.8
	t.LightEmission, t.LightInfluence = 0.4, 0
	t.Color = FXKit.cs(Color3.fromRGB(255, 248, 226), GOLD, WHITE:Lerp(color, 0.55))
	t.Transparency = FXKit.seqT({ 0, 0.15, 0.5, 0.45, 1, 1 })
	t.WidthScale = NumberSequence.new(0.7, 1.4)
	t.Parent = rootPart
	return { a0, a1, t }
end

------------------------------------------------------------------------------------------------ the film

local whole = true -- the next launch may play whole: the session's first (FilmSpeed.Whole)
local WAYS = 4
local last = math.random(WAYS) -- the short version that ran last; after the whole film any but the first, which shares its end

-- FlightClient, as the player steps onto the pad: the clouds are built and the deep sky is loaded before the press
local ready = false
function TakeoffFilm.Prepare()
	if ready then
		return
	end
	ready = true
	CloudWall.Build()
	task.spawn(function()
		local ids = {}
		for _, id in DEEP_SKY do
			table.insert(ids, "rbxassetid://" .. id)
		end
		FXKit.load(ids)
	end)
end

-- o: { Timing = "Perfect" | "Good" | "Miss", Top = the pad's floor height, Flash = fn() the pad's own launch burst }
function TakeoffFilm.Play(o)
	local cut = tonumber(Players.LocalPlayer:GetAttribute("QATakeoff")) -- a test in Studio asks for a version: 0 = whole, 1 .. = the short ones
	local first = if cut then cut == 0 else whole and FilmSpeed.Whole()
	whole = false
	if first then
		last = math.random(WAYS - 1)
	end
	local State = FlightFilm.State
	local calm = State.Settings.ReducedMotion == true
	local n = 1
	if not first and not calm then
		n = if cut then cut else last % WAYS + 1
		last = n
	end
	local K = if first then CRACK.Whole else CRACK.Way[n] or CRACK.Short
	local q = K / CRACK.Whole -- the wings and clouds hurry on a repeat
	local heel = if first then HEEL else 0
	local color = COLOR[o.Timing] or COLOR.Good
	local perfect = o.Timing == "Perfect" and first
	local pad = WorldConfig.Hub.LaunchPad
	local P = CFrame.new(pad.X, o.Top, pad.Z)
	local film = nil
	local share = math.clamp((State.LaunchSpeed or BOOST) / BOOST, SLOWEST, 1)
	local wallS = WALL_S * share
	local wallFrame = CFrame.lookAt(CorridorMath.worldPos(wallS, 0, 0), CorridorMath.worldPos(wallS + 1, 0, 0), UP)
	local cleanup = {}
	local hx, hy, opened = 0, 0, nil
	local sight = {} -- the lens and him
	local sunUp = false
	local own = nil -- the way it is told this time (TakeoffWays), nil = this module's own
	local rim = nil -- a line of white gold round him, so that the eye finds him against the deep sky; it comes up with the charge
	local function setRim(on)
		if rim then
			rim:Destroy()
			rim = nil
		end
		if on then
			rim = Instance.new("Highlight")
			rim.Name = "TakeoffRim"
			rim.FillTransparency, rim.OutlineTransparency = 1, 1
			rim.OutlineColor = Color3.fromRGB(255, 242, 206)
			rim.DepthMode = Enum.HighlightDepthMode.Occluded
			rim.Parent = Players.LocalPlayer.Character
		end
	end

	TakeoffFilm.Prepare()
	CloudWall.Tint(WHITE, Color3.fromRGB(255, 190, 112)) -- the sun he comes out before
	buildFan()
	effects()

	local function me()
		local p = FlightFilm.Root()
		return if p then p.Position else P * V(0, 3, 0)
	end
	local function head()
		local c = Players.LocalPlayer.Character
		local h = c and c:FindFirstChild("Head")
		return if h then h.Position else me() + V(0, 1.6, 0)
	end
	local function since()
		return film.T - K
	end

	-- low on the deck behind him, all of him against the sky; then thrown back over the pad by the crack
	local function heelEye()
		local x = since()
		local a = (P * V(5.2, 0.7, 11.5)):Lerp(P * V(4.2, 0.6, 9.2), smooth((x + 0.7) / 0.7))
		return a:Lerp(P * V(4.4, 4.5, 21), if x > 0 then out(x / 0.42) else 0)
	end
	local function wallMid()
		return CorridorMath.worldPos(wallS, hx, hy)
	end
	local function heelLook()
		local x = since()
		return (P * V(0, 6.4, -20)):Lerp(me() + DIR * 5, if x > 0 then smooth(x / 0.3) else 0)
	end
	-- close under him: he shoots up over the lens and drags it after him through the hole, himself before the sun all the way
	local function skyEye()
		local x = since() - SKY
		return me() - SUN_WAY * (10 + 12 * out(x / 0.45) * (0.55 + 0.45 * share)) + V(2.2 * (1 - smooth(x / 0.3)))
	end
	local function skyLook()
		return me() + SUN_WAY * 14 + UP
	end
	-- behind the wall: the lens waits beside his line, he passes it, and it swings in behind him
	local function swing()
		return smooth((since() - 1.2) / (TAIL - 1.2))
	end
	local function lensEye()
		local r = State.Run
		local fixed = CorridorMath.worldPos(LENS_S * share, (if r then r.Ox else 0) - 5.4, (if r then r.Oy else 0) - 4.6) -- so low that the wings of no pair sweep through it as he passes
		return fixed:Lerp((FlightFilm.Chase()), swing())
	end
	local function lensLook()
		local _, look = FlightFilm.Chase()
		return (me() + UP * 0.6):Lerp(look, swing())
	end

	local function crack()
		FlightFilm.BeginRun()
		o.Flash()
		FlightFilm.Emit("TakeoffDust", P * CFrame.new(0, 0.6, 0), nil, if calm then 0.4 else 1)
		if not calm then -- there the lens flies up behind him, right through it
			FlightFilm.Emit("TakeoffLoose", P * CFrame.new(0, 1, -9) * CFrame.Angles(-0.3, 0, 0), nil, 1)
		end
		local r = FlightFilm.Root()
		if r then
			cleanup = trail(own and own.Trail or r, color)
		end
		FlightFilm.Lines(0.9, WHITE)
		State.PlaySfx("LaunchThump")
		State.PlaySfx("LaunchWhoosh")
	end
	local function through() -- the lens stands on the sun's side now
		State.FilmAlone = nil
		setRim(false)
		sunUp = false
		shine(false)
	end
	local function day()
		FlightFilm.Sky()
		FlightFilm.Day(1, 0.35, -0.3, 0.15)
		for _, x in cleanup do -- he is past the lens: from here on his trail would run into it
			if x:IsA("Trail") then
				x.Enabled = false
			end
		end
	end

	local shots
	if calm then
		shots = {
			{ At = 0, Cam = P * V(4, 1.6, 17), Look = P * V(0, 6, -16), Mm = 22 },
			{ At = K, Cam = function() return (FlightFilm.Chase()) end, Look = function() return select(2, FlightFilm.Chase()) end, Mm = 17.1 },
		}
	else
		local dark = { Tint = Color3.fromRGB(222, 233, 255), Contrast = 0.12, Saturation = 0.06, Brightness = -0.03, In = 0.6 }
		shots = {}
		if first then
			table.insert(shots, { At = 0, Blend = 0.4, Cam = { P * V(6.4, 1.3, 18.5), P * V(2.6, 0.9, 14.5) }, Look = { P * V(0, 5.6, -16), P * V(0, 8.4, -22) }, Mm = { 21, 19 }, Roll = { 0, -2.5 }, Hand = 0.3, Grade = dark })
			table.insert(shots, { At = 1.05, Cam = { function() return head() + V(1.9, -1.5, -5.6) end, function() return head() + V(0.8, -1.1, -4.7) end }, Look = function() return head() + V(0, 0.12, 0) end, Mm = { 62, 70 }, Hand = 0.25, Soft = 0.6 })
		end
		table.insert(shots, { At = heel, Blend = if first then nil else 0.4, Grade = dark, Cam = heelEye, Look = heelLook, Mm = { 20, 24 }, Hand = 0.25, Ease = "Linear" })
		table.insert(shots, { At = K + SKY, Cam = skyEye, Look = skyLook, Mm = { 19, 25 }, Roll = { -6, 3 }, Hand = 0.3, Ease = "Linear" })
		table.insert(shots, { At = K + FRONT, Cam = lensEye, Look = lensLook, Mm = { 21, 14.3 }, Ease = "InOut", Hand = 0.15, Roll = { 7, 0 }, Grade = { In = 0.7 } })
	end

	-- the wings drink the daylight: it goes in one gulp, darker than it settles; the sky turns at a cut to where no lens has looked
	-- before (his face, on a repeat the lens under him); the day is back the moment he is past the lens, held down until the
	-- player flies, or white clouds in the sun fill the picture with white
	local gulp = table.clone(DEEP)
	gulp.ExposureCompensation = -0.6
	local cues = {
		{ At = 0, Do = function() FlightFilm.Light(gulp, if calm then 0.01 else 0.22 * q) end },
		{ At = 0.3 * q, Do = function() FlightFilm.Light(DEEP, 0.6 * q) end },
		{ At = if first then 1.05 else K + SKY, Do = function()
			if not calm then
				FlightFilm.Sky(DEEP_SKY)
			end
		end },
		{ At = K + 0.03, Do = function() -- the run's first section has just asked for its own light
			if calm then
				FlightFilm.Day(1, 0.3)
			else
				FlightFilm.Light(DEEP, 0)
			end
		end },
		{ At = K + FRONT, Keep = true, Do = through },
		{ At = heel, Do = function() setRim(true) end },
		{ At = K + (if perfect then 1.13 else 1.22), Keep = true, Do = day }, -- on a Perfect the day breaks while time stands still
		{ At = K + TAIL - 0.05, Do = function() FlightFilm.Day(1, 1.2) end },
		-- the wings and the clouds
		{ At = 0.02, Sfx = "WingUnfurl", Opts = { Volume = 0.9 } },
		{ At = 0.02, Sfx = if first then "RiserLong" else "RiserShort", Opts = { Land = K - 0.02, Volume = 0.7 } },
		{ At = 0.1, Sfx = "WhooshLow" },
		{ At = 0.12 * q + 0.05, Do = function() FlightFilm.Emit("TakeoffDust", P * CFrame.new(0, 0.6, 0), nil, 0.45) end },
		{ At = 0.3 * q, Shake = { 0.35, K - 0.3 * q } },
		{ At = 0.2 * q, Sfx = "RockDebris", Opts = { Volume = 0.45 } },
		-- the crack
		{ At = K, Keep = true, Do = crack },
		{ At = K, Sfx = "HitSub", Opts = { Volume = 0.63 } },
		{ At = K, Sfx = "HitBoom", Opts = { Volume = 0.6 } },
		{ At = K, Sfx = "WingSlam" },
		{ At = K + 0.03, Sfx = "RockDebris" },
		{ At = K, Shake = { 2.6, 0.55 } },
		-- the wall
		{ At = K + OPENS, Do = function()
			opened = film.T
			if calm then
				return
			end
			local mid = wallMid()
			FlightFilm.Emit("TakeoffHole", CFrame.lookAt(mid, mid + DIR) * CFrame.Angles(-math.pi / 2, 0, 0), GOLD, 1)
			sunUp = true
			shine(true)
			local sun, mist = sunFrame(skyEye(), film.T)
			FlightFilm.Emit("TakeoffSun", sun, nil, 1)
			FlightFilm.Emit("TakeoffMist", mist, nil, 1)
			FXKit.pulse(mid, Color3.fromRGB(96, 62, 22), 60, 0.9) -- warm light on the torn rim; a full gold burnt the cloud white
		end },
		{ At = K + OPENS, Sfx = "CloudShatter", Opts = { Volume = 0.5 } },
		{ At = K + OPENS, Sfx = "WhooshBig" },
		{ At = K + OPENS, Shake = { 1.3, 0.45 } },
		{ At = K + 1.2, Sfx = "WhooshBy" },
		{ At = K + 1.25, Sfx = "FeatherFlutter", Opts = { Volume = 0.6 } },
	}
	if first then
		table.insert(cues, { At = 1.05, Sfx = "BreathIn" })
		table.insert(cues, { At = 1.4, Sfx = "Hush", Opts = { For = K - 1.4, To = 0.05 } })
		table.insert(cues, { At = K + OPENS, Sfx = "ChoirHit" })
	end
	for i, x in { 0.13, 0.3 } do -- no later: the lens under him flew through it, and all went pale
		table.insert(cues, { At = K + x, Do = function()
			local at = me() - DIR * 3
			FlightFilm.Emit("TakeoffVapour", CFrame.lookAt(at, at + DIR) * CFrame.Angles(-math.pi / 2, 0, 0), color, 1 - i * 0.12)
		end })
	end
	local slow = { { At = K + 0.01, Speed = 0.06, For = 0.05, In = 0.01, Out = 0.05 }, -- the hit itself
		{ At = K + OPENS + 0.05, Speed = 0.3, For = if first then 0.55 else 0.3, In = 0.05, Out = 0.08 } } -- and the ring opening
	if perfect then -- face to face with the lens, a few studs before it; then he is past it at full speed
		table.insert(slow, { At = K + 1.07, Speed = 0.075, For = 1.2, In = 0.05, Out = 0.1 })
		table.insert(cues, { At = K + 1.07, Do = function()
			State.PlaySfx("TimeStop")
			State.CineWings = "flare"
			setRim(true)
		end })
		table.insert(cues, { At = K + 1.185, Do = function()
			State.PlaySfx("TimeResume")
			State.CineWings = nil
			setRim(false)
		end })
	end

	if n > 1 then -- another way to tell it: its own pictures, the same crack, day and end
		local ok, way = pcall(function()
			return require(script.Parent:FindFirstChild("TakeoffWays"))[n]({ K = K, P = P, WallFrame = wallFrame, me = me, smooth = smooth, out = out, back = back,
				Fan = function() return fan end, MoveFan = moveFan, Holo = fadeHolo, Rim = setRim })
		end)
		if ok then
			own = way
			shots, slow, cues = own.Shots, own.Slow, own.Cues
			for _, q in { { At = K, Keep = true, Do = crack }, { At = K + (own.Go or FRONT), Keep = true, Do = through }, { At = K + (own.Go or 1.22), Keep = true, Do = day }, { At = K + (own.Tail or TAIL) - 0.05, Do = function() FlightFilm.Day(1, 1.2) end } } do
				table.insert(cues, q)
			end
		else
			warn("[TakeoffWays] " .. tostring(way))
		end
	end

	-- what they draw in lights him on the side the lens sees: his face from the front, his back and wings from behind
	local charge = Instance.new("PointLight")
	charge.Name, charge.Color, charge.Range, charge.Brightness, charge.Shadows = "TakeoffCharge", WHITE:Lerp(color, 0.5), 15, 0, false
	local lamp = Instance.new("Attachment")
	lamp.Name, lamp.Position = "TakeoffLamp", V(1.4, 2.2, -4)
	charge.Parent, lamp.Parent = lamp, FlightFilm.Root()

	local pullAt = 0
	local tail = own and own.Tail or TAIL
	State.FilmAlone = not calm or nil -- CorridorVFXClient: the run's rings wait until the lens is past the wall
	film = FlightFilm.Play({
		Name = if first then "Takeoff" else "Takeoff short",
		HoldsRun = true,
		Alone = true,
		NoSigns = true,
		Wait = { At = K, Ready = FlightFilm.Answered },
		Skip = K + tail - 0.65,
		Free = K + tail - 0.75,
		Film = { Pace = if first then 1.35 else 1.12, Least = if first then 1.2 else nil, Length = if calm then K + 0.9 else K + tail, Shots = shots, Slow = slow, Cues = cues },
		Pace = function(f)
			local x = f.T - K
			if x < 0 then
				return 0
			end
			local v = BOOST * share * out(x / 0.3)
			local r = State.Run
			return v + ((if r then r.MaxSpeed else v) - v) * smooth((x - tail + 0.85) / 0.85)
		end,
		Body = own and own.Body,
		Step = function(f)
			local t, x = f.T, f.T - K
			if own then
				if rim then
					rim.OutlineTransparency = 1 - smooth(t / 0.4)
				end
				return own.Step(f, t, x)
			end
			local r = State.Run
			if r and not opened then -- the hole opens where he comes through
				hx, hy = r.Ox, r.Oy
			end
			local lift = smooth((t - (K - 0.9 * q)) / (0.7 * q))
			-- faint while the wings charge, gone once the lens stands behind him
			fadeHolo(if (first and t >= 1.05) or x > 0.1 then 1 else 0.7 * smooth(t / (0.5 * q)))
			moveFan(back(t / (1.05 * q)) * (1 - smooth((x - 0.55) / 0.8)), if x < 0 then lift else 0, if x > 0 then out(x / 0.12) * (1 - smooth((x - 0.35) / 0.8)) else 0, t)
			if f.Skipped then -- a tap before the punch: he is past the wall already
				CloudWall.Hide()
			elseif not calm then
				sight[1], sight[2] = if x < FRONT then skyEye() else lensEye(), me()
				CloudWall.Move(wallFrame, t, math.clamp(t / (1.5 * q), 0, 1), if opened then t - opened else nil, hx, hy, 1, sight)
			end
			if sunUp then
				FlightFilm.Fx("TakeoffSun").part.CFrame, FlightFilm.Fx("TakeoffMist").part.CFrame = sunFrame(skyEye(), t)
			end
			lamp.Position = if t < heel then V(1.4, 2.2, -4) else V(2.6, 3.4, 4.6)
			if rim then
				rim.OutlineTransparency = if x < 0 then 1 - smooth((x + 0.7) / 0.6) else 0
			end
			charge.Brightness = if x < 0 then 2.4 * smooth(t / (0.9 * q)) else 2.4 * (1 - smooth(x / 0.25))
			if x < -0.1 and t > pullAt and t > 0.35 * q then
				pullAt = t + 0.09
				FlightFilm.Emit("TakeoffPull", CFrame.new(me()), color, 0.6 + 0.6 * t / K)
			end
			-- he coils, looks up, is shot out straight, puts a fist through the wall, rises before the sun, then flies
			if x < 0 then
				FlightFilm.Lean("padCharge", smooth(t / (1.1 * q)))
			elseif x < SKY or calm then
				FlightFilm.Lean("skyShot", if calm then 1 - smooth((x - 0.5) / 0.35) else 1)
			elseif x < FRONT then
				local list = BodyPose.POSES
				if x < 0.73 then
					BodyPose.Mix(list.skyTurn, list.skyPunch, smooth((x - 0.58) / 0.09), list.skyRise)
				else
					BodyPose.Mix(list.skyPunch, list.sunRise, smooth((x - 0.73) / 0.09), list.skyRise)
				end
				FlightFilm.Lean("skyRise", 1)
			else
				FlightFilm.Lean("cloudCheer", 1 - smooth((x - 1.42) / 0.5))
			end
			if x > SKY - 0.12 and x < FRONT and not calm then
				State.CineWings = "flare"
			elseif x >= FRONT and (x < 1.07 or f.Skipped) then
				State.CineWings = nil
			end
		end,
		Done = function()
			if own and own.Done then
				own.Done()
			end
			State.FilmAlone = nil
			setRim(false)
			shine(false)
			fadeHolo(0)
			restFan()
			CloudWall.Hide()
			lamp:Destroy()
			State.CineWings = nil
			for _, x in cleanup do
				if x:IsA("Trail") then -- what hangs in the air fades by itself
					x.Enabled = false
					task.delay(1.2, x.Destroy, x)
				elseif x:IsA("Attachment") then
					task.delay(1.2, x.Destroy, x)
				else
					x:Destroy()
				end
			end
		end,
	})
	if not film then
		if own and own.Done then
			own.Done()
		end
		State.FilmAlone = nil
		restFan()
		CloudWall.Hide()
		lamp:Destroy()
	end
	return film
end

return TakeoffFilm
