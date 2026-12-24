--!nocheck
-- Cine/EventStorm (2026-12-23, docs/FILM_VARIETY.md section 4): the Zeus Storm comes in over the hub, "hold on!", about 9 s. He never
-- flies of his own will. Low in the grass a whirl of leaves dances round him until a gust tears it apart; from the side: he leans
-- into the wind and is pushed back all the same, ducks under a stone, a lamp post comes whirling in and sticks in the lawn before
-- him, he throws himself at it; his shoes lose the ground; he flies out from the post like a flag and the lightning strikes behind
-- him, and one hand slips; close at his face, he reaches for the post again and the front comes over. Then the eye of the storm, a
-- quite still picture from low on the lawn: quiet at once, one shaft of light on him in the dark land, the leaves hang, the stones drop,
-- only he still lies in the air; he looks about him, looks at us, and down he goes, on his seat, before the player's own camera.
-- Cine/EventFilm asks for it and hands over what it has measured (c); the sky is Flight/EventArrival's, on this film's clock.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local BodyPose = require(Flight:WaitForChild("BodyPose"))

local EventStorm = {}

local V, CF, ANG, RGB, rad = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad
local U = Vector3.yAxis
-- seconds of the film: the gust, the cut to the side, the stone over him, the post sticks, he has it, the cut to his shoes, they lose the ground,
-- the cut to the flag
local TORN, SIDE, STONE, RAM, GRAB, SHOES, LIFT, FLAG = 0.9, 1.5, 1.86, 2.5, 2.9, 3.1, 3.4, 3.75
-- seconds after the hit: one hand slips, close at his face, the front, the eye of the storm, the stones drop, he drops, the player's camera,
-- his seat, the wind is back, he gets up, the end
local SLIP, FACE, FRONT, EYE, PLOP, DROP, HOME, SEAT, BACK, UP, LAST = 0.08, 0.75, 1.3, 1.8, 2.25, 2.98, 3.2, 3.31, 3.55, 3.95, 4.35
-- where the lens stands (into the wind, to the side, up), then the post and his shoes as he hangs from it
local ROOM = { { 6.6, 3.2, 0.7 }, { 3.6, 9.4, 1.6 }, { -6.2, 1.5, 0.5 }, { 4, 8.8, 0.8 }, { 5.6, 4.2, 3.7 }, { 4.6, 7.2, 3.2 }, { 3.8, 0, 1 }, { -5.4, 0, 4.4 } }
local POST, SUNK = 3, 0.55 -- how far upwind of him it sticks, and how deep
local DUSK = { Brightness = 1.7, OutdoorAmbient = RGB(152, 152, 204), Ambient = RGB(120, 120, 164) } -- brighter than it looks: the arrival's own grade takes most of it away
local NEW = { Brightness = 0.8, OutdoorAmbient = RGB(94, 98, 158), Ambient = RGB(72, 74, 124) }
local CALM = { Brightness = 0.3, OutdoorAmbient = RGB(62, 66, 112), Ambient = RGB(48, 50, 88) } -- the land round the shaft of light
local BOLT, SUN, LAMP = RGB(170, 226, 255), RGB(255, 238, 200), RGB(255, 208, 130)
local LEAVES = { RGB(122, 192, 70), RGB(158, 208, 82), RGB(240, 200, 78), RGB(244, 158, 70) }
local STONES = { RGB(150, 152, 170), RGB(124, 128, 150), RGB(176, 176, 192) }

-- his poses, drawn with the lens on his right; the other set has left and right changed over
local SET = {
	Lean = { Root = V(-20), Waist = V(-16), LArm = V(58, 0, 18), LElbow = V(72), RArm = V(-46, 0, 20), RElbow = V(24), LLeg = V(52, 0, -4), LKnee = V(-46), RLeg = V(-16, 0, 4), RKnee = V(-14), RootDrop = V(0.1) },
	Duck = { Root = V(-26), Waist = V(-52), LArm = V(30, 0, -14), LElbow = V(60), RArm = V(-70, 0, 16), RElbow = V(30), LLeg = V(96, 0, -8), LKnee = V(-112), RLeg = V(40, 0, 8), RKnee = V(-96), RootDrop = V(0.42) },
	Hug = { Waist = V(-4), LArm = V(98, 0, 26), RArm = V(90, 0, -26), LElbow = V(26), RElbow = V(30), LLeg = V(-6, 0, -5), RLeg = V(-22, 0, 5), LKnee = V(-22), RKnee = V(-10) },
	Flag = { Waist = V(12), LArm = V(168, 0, 24), RArm = V(160, 0, -26), LElbow = V(8), RElbow = V(12), LLeg = V(-4, 0, -7), RLeg = V(-10, 0, 7), LKnee = V(-6), RKnee = V(-14) },
	Slip = { Waist = V(12, 0, -10), LArm = V(166, 0, 22), RArm = V(64, 0, 76), LElbow = V(6), RElbow = V(20), LLeg = V(4, 0, -12), RLeg = V(-22, 0, 12), LKnee = V(-34), RKnee = V(-18) },
	Reach = { Waist = V(16, 0, 4), LArm = V(166, 0, 22), RArm = V(126, 0, 20), LElbow = V(6), RElbow = V(8), LLeg = V(-10, 0, -10), RLeg = V(6, 0, 10), LKnee = V(-14), RKnee = V(-40) },
	Calm = { Waist = V(8), LArm = V(166, 0, 22), RArm = V(74, 0, 6), LElbow = V(6), RElbow = V(16), LLeg = V(6, 0, -6), RLeg = V(-4, 0, 8), LKnee = V(-34), RKnee = V(-12) },
	Fall = { Waist = V(-6), LArm = V(132, 0, -34), RArm = V(118, 0, 40), LElbow = V(20), RElbow = V(26), LLeg = V(74, 0, -14), RLeg = V(86, 0, 14), LKnee = V(-16), RKnee = V(-22) },
}
for name, p in SET do
	local r, l = {}, {}
	for k, v in p do
		local side = string.sub(k, 1, 1)
		if k == "RootDrop" then
			r[k], l[k] = v, v
			continue
		end
		r[k] = v * rad(1)
		l[if side == "L" then "R" .. string.sub(k, 2) elseif k ~= "Root" and side == "R" then "L" .. string.sub(k, 2) else k] = V(v.X, -v.Y, -v.Z) * rad(1)
	end
	BodyPose.POSES["storm" .. name .. "R"], BodyPose.POSES["storm" .. name .. "L"] = r, l
end

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function out(u)
	u = math.clamp(u, 0, 1)
	return 1 - (1 - u) * (1 - u) * (1 - u)
end

-- c = what EventFilm has measured (see there); nil = no room or no model: the sky comes without a film
function EventStorm.Play(c)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local model = assets and assets:FindFirstChild("LampPost", true)
	if not (model and model:IsA("Model")) then
		return nil
	end
	local State, K, foot, view = c.State, c.K, c.Foot, c.View
	local L = K + LAST
	local h = math.clamp(c.Tall / 3, 0.7, 1.4) -- all lengths are measured in him

	-- A = into the wind, S = to the lens' side of him. The wind comes out of the storm, turned to where the lens, the post and he himself have the
	-- most room; the post must not stand between him and the player's own camera
	local function open(a, s, p) -- how much of the way from him to a place is free
		local from = foot + U * (3.2 * h)
		local way = foot + (a * p[1] + s * p[2] + U * p[3]) * h - from
		local hit = workspace:Raycast(from, way, c.Rays)
		return if hit then math.max(hit.Distance - 0.7, 0.5) / way.Magnitude else 1
	end
	local A, S, best = nil, nil, 0
	for _, deg in { 28, -28, 50, -50, 0, 80, -80, 110, -110, 140, -140, 180 } do
		local a = ANG(0, rad(deg), 0) * c.F
		for _, s in { a:Cross(U), -a:Cross(U) } do
			local worst, sum = 1, 0
			for _, p in ROOM do
				local k = open(a, s, p)
				worst, sum = math.min(worst, k), sum + k
			end
			local room = if worst < 0.5 then 0 else sum + 4 * worst - math.abs(deg) / 90 - (if math.abs(a:Dot(c.Home.LookVector)) > 0.87 then 3 else 0)
			if room > best + 0.05 then
				A, S, best = a, s, room
			end
		end
	end
	if not A then
		return nil
	end
	local N = A:Cross(U) -- his right as he faces the wind
	local near = if S:Dot(N) > 0 then "R" else "L"
	local function at(a, s, u)
		return foot + (A * a + S * s + U * u) * h
	end
	local function seen(a, s, u) -- a place for the lens, this side of whatever stands in the way
		return c.Over(at(0, 0, 3.2):Lerp(at(a, s, u), open(A, S, { a, s, u })))
	end

	------------------------------------------------------------------------------------------------ what the wind carries

	local set = Instance.new("Folder")
	set.Name = "EventStorm"
	set.Parent = FlightFilm.Room()
	local rnd = Random.new(11)
	local parts, off, of, cfs = {}, {}, {}, {} -- every part, its place in its thing, the thing: { CF }
	local AWAY = CF(foot - U * 40)
	local function own_(p, g, o)
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Parent = set
		table.insert(parts, p)
		table.insert(off, o)
		table.insert(of, g)
	end
	local function block(g, size, color, o)
		local p = Instance.new("Part")
		p.Size, p.Color, p.Material = size * h, color, Enum.Material.SmoothPlastic
		own_(p, g, CF(o.Position * h) * o.Rotation)
	end
	local things = {}
	local function lane(g, a)
		g.A, g.S, g.U = a, rnd:NextNumber(-11, 8), rnd:NextNumber(0.4, 8.6)
		if math.abs(g.S) < 1.9 then -- the middle is his and the post's
			g.S = if g.S < 0 then -1.9 else 1.9
		end
	end
	local many = if FXKit.DeviceScale < 1 then 0.6 else 1
	local WHIRL = math.floor(16 * many)
	for i = 1, math.floor(26 * many) + math.floor(13 * many) do
		local leaf = i <= math.floor(26 * many)
		local g = { CF = AWAY, Leaf = leaf, Speed = rnd:NextNumber(0.85, 1.25), Axis = V(rnd:NextNumber(-1, 1), rnd:NextNumber(-1, 1), 0.4).Unit, Spin = rnd:NextNumber(5, 10), Turn = rnd:NextNumber(0, 6), I = i }
		lane(g, rnd:NextNumber(-30, 30))
		if leaf then
			local color, k = LEAVES[i % 4 + 1], rnd:NextNumber(0.85, 1.25)
			block(g, V(0.42, 0.07, 0.42) * k, color, ANG(0, rad(45), 0))
			block(g, V(0.3, 0.075, 0.3) * k, color, CF(0, 0, -0.24 * k) * ANG(0, rad(45), 0))
			block(g, V(0.07, 0.06, 0.34) * k, color:Lerp(Color3.new(0, 0, 0), 0.35), CF(0, 0, 0.42 * k))
			if i > WHIRL then
				g.A = rnd:NextNumber(8, 30)
			end
		else
			local k = rnd:NextNumber(0.35, 0.8)
			block(g, V(1, 0.8, 0.9) * k, STONES[i % 3 + 1], CFrame.identity)
			block(g, V(0.6, 0.6, 0.7) * k, STONES[(i + 1) % 3 + 1], CF(0.4 * k, 0.16 * k, 0.2 * k))
		end
		table.insert(things, g)
	end
	local stone = { CF = AWAY }
	block(stone, V(2, 1.5, 1.7), STONES[1], CFrame.identity)
	block(stone, V(1.3, 1.2, 1.2), STONES[2], CF(0.9, -0.2, 0.5))
	block(stone, V(1, 0.9, 1.1), STONES[3], CF(-0.8, 0.3, -0.5))
	block(stone, V(1.7, 0.3, 1.5), LEAVES[1], CF(0, 0.8, 0)) -- a piece of the lawn is still on it
	local lamp = { CF = AWAY }
	local copy = model:Clone()
	copy:ScaleTo(copy:GetScale() * 1.2 * h)
	local pivot = copy:GetPivot()
	for _, d in copy:GetDescendants() do
		if d:IsA("BasePart") then
			own_(d, lamp, pivot:ToObjectSpace(d.CFrame))
			if d.Name == "LampPostGlow" then
				local light = Instance.new("PointLight")
				light.Color, light.Range, light.Brightness, light.Shadows = LAMP, 12 * h, 1.1, false
				light.Parent = d
			end
		end
	end
	copy:Destroy()

	local function wind(t) -- studs a second
		if t > K + EYE then
			return 78 * smooth((t - K - BACK) / 0.2)
		end
		return 48 * smooth((t - TORN) / 0.14) + 14 * smooth((t - SHOES) / 1) + 22 * smooth((t - K - FRONT) / 0.2)
	end
	local function lean(deg) -- with the wind
		return CFrame.fromAxisAngle(N, rad(deg))
	end
	local UPRIGHT = CFrame.lookAt(Vector3.zero, A)
	local MID = 3.6 * h
	local function lampAt(t)
		if t < RAM then -- end over end out of the storm
			local u = 1 - (t - RAM + 0.42) / 0.42
			return if u > 1 then AWAY else CF(at(POST + 38 * u, -7 * u, 13 * u - SUNK) + U * MID) * lean(-560 * u) * UPRIGHT * CF(0, -MID, 0)
		end
		local x, gone = t - RAM, t - K - BACK
		if gone > 0 then -- and off it goes, over his head
			return CF(at(POST - 3 * gone - 78 * gone * gone, 0, 17 * gone - SUNK) + U * MID) * lean(8 + 430 * gone) * UPRIGHT * CF(0, -MID, 0)
		end
		local pull = smooth((t - LIFT) / 0.4) * (if t < K + EYE then 1 else 0.4)
		return CF(at(POST, 0, -SUNK)) * lean(3 + 6 * pull + 13 * math.exp(-6 * x) * math.sin(27 * x) + (if t < K + EYE then 1.2 * math.sin(20 * t) * pull else 0)) * UPRIGHT
	end

	------------------------------------------------------------------------------------------------ him

	local ends = nil -- where his hands and feet are in his root's space: the last frame's, which is what this one draws
	local wave, windy = 0, 0
	local function slide(t) -- the wind pushes him back, then he throws himself at the post
		return CF(c.P - A * (1.5 * h * smooth((t - SIDE + 0.1) / 1.25))) * UPRIGHT
	end
	local function hang(t) -- his hands on the post, his body in the wind; his shoes scrape over the lawn until it takes them
		local turn = CFrame.fromAxisAngle(U, rad(7 * math.sin(wave * 0.45) * windy)) * UPRIGHT
			* ANG(-rad(8 + 26 * smooth((t - GRAB) / 0.45) + 60 * smooth((t - LIFT + 0.05) / 0.4) + 6 * math.sin(wave) * windy), 0, 0)
		local slip = 0.5 * smooth((t - K - SLIP) / 0.14)
		local O = ends.L:Lerp(ends.R, if near == "R" then 0.5 - slip else 0.5 + slip)
		local low = -math.min((turn * (ends.l - O)).Y, (turn * (ends.r - O)).Y)
		local high = low + (4.25 * h - low) * smooth((t - LIFT) / 0.4)
		return turn + (lampAt(t) * V(0, high + SUNK * h, 0) - turn * O)
	end
	local fall = nil
	local function hero(t)
		if t > K + HOME then
			local x, y = t - K - SEAT, 0
			if x < 0 then -- he falls on from where the cut has left him
				y = -24 * x
			elseif x < 0.24 then
				y = 0.45 * math.sin(math.pi * x / 0.24)
			end
			return CF(c.P + U * (y * h)) * c.Home
		elseif t > K + DROP then
			local x = t - K - DROP
			fall = fall or hang(K + DROP)
			return CF(fall.Position - U * (40 * h * x * x)) * fall.Rotation * ANG(rad(300 * x), 0, 0)
		elseif t > GRAB - 0.12 and ends then
			return slide(t):Lerp(hang(t), smooth((t - GRAB + 0.12) / 0.2))
		end
		return slide(t)
	end

	------------------------------------------------------------------------------------------------ the lens

	local film = nil
	local function homeLook()
		return (c.P - U * h):Lerp(view.Position + view.LookVector * 12, smooth((film.T - K - UP + 0.15) / (LAST - UP)))
	end
	local shots = {
		{ At = 0, Cam = { seen(6.6, 3.2, 0.7), seen(5.6, 2.9, 0.85) }, Look = { at(0, 0, 3), at(0, 0, 3.4) }, Mm = { 24, 25 }, Hand = 0.3, Ease = "Linear" },
		{ At = SIDE, Cam = { seen(3.6, 9.4, 1.6), seen(3, 9, 1.3) }, Look = { at(0.9, 0, 3.5), at(1.3, 0, 3.9) }, Mm = { 26, 27 }, Roll = { 3, 6 }, Hand = 0.7, Ease = "Linear" },
		{ At = SHOES, Cam = { seen(-5, 4.2, 0.6), seen(-5.6, 4.6, 0.7) }, Look = { at(-0.6, 0, 1.4), at(-1, 0, 3.2) }, Mm = 26, Roll = { 5, 9 }, Hand = 0.8, Ease = "In" },
		{ At = FLAG, Cam = { seen(3, 9.6, 1.5), seen(4, 8.6, 1.5) }, Look = { at(-0.7, 0, 4.8), at(-0.5, 0, 4.9) }, Mm = { 29, 32 }, Roll = { 8, 12 }, Hand = 0.8, Ease = "Linear" },
		{ At = K + FACE, Cam = { seen(5.6, 4.2, 3.7), seen(5, 3.9, 3.6) }, Look = { at(1, 0.2, 4.6), at(0.9, 0.3, 4.6) }, Mm = { 32, 36 }, Roll = { 7, 3 }, Hand = 0.8, Ease = "Linear" },
		{ At = K + EYE, Cam = { seen(4.2, 9.2, 1), seen(3.9, 7.4, 1.9) }, Look = { at(0.1, 0, 4.7), at(0.6, 0, 4.7) }, Mm = { 24, 26 }, Hand = 0, Ease = "InOut" },
		{ At = K + HOME, Cam = { c.Low, view.Position }, Look = homeLook, Mm = { 26, c.Lens }, Ease = "InOut" },
	}

	------------------------------------------------------------------------------------------------ light, effects, sound

	local T = FXKit.T
	local function holder(name, size, cf)
		local p = Instance.new("Part")
		p.Name, p.Size, p.CFrame, p.Transparency = name, size, cf, 1
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
		p.Parent = set
		return p
	end
	local glow = Instance.new("PointLight")
	glow.Color, glow.Brightness, glow.Shadows = BOLT, 0, false
	glow.Parent = holder("EventLight", V(0.2, 0.2, 0.2), CF(at(-1, -6, 5)))
	local air = holder("Air", V(16, 11, 4) * h, CFrame.lookAt(at(28, -7, 5.6), at(0, -7, 5.6))) -- none of it before the lens
	for _, spec in { { tex = T.line, life = NumberRange.new(0.3, 0.5), size = FXKit.seq({ 1.2, 2.6, 0.6 }, 0.3), alpha = FXKit.fade(0.5, 0.15, 0.6), speed = NumberRange.new(110, 160), spread = Vector2.new(3, 3), light = 0.3, influence = 0.5,
			orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(0), rate = 34 },
		{ tex = T.petal, life = NumberRange.new(0.5, 0.8), size = FXKit.seq({ 0.32 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.9), color = FXKit.cs(LEAVES[1], LEAVES[2]), speed = NumberRange.new(60, 95), spread = Vector2.new(7, 7), light = 0,
			influence = 1, spin = NumberRange.new(-260, 260), rate = 24 } } do
		if spec.tex then
			spec.dir, spec.shape, spec.rate = Enum.NormalId.Front, Enum.ParticleEmitterShape.Box, spec.rate * FXKit.DeviceScale
			FXKit.emitter(air, spec)
		end
	end
	-- torn clouds race by behind him: against them one sees him, black as he may be
	local torn = if T.dust then FXKit.emitter(holder("Torn", V(12, 8, 2) * h, CFrame.lookAt(at(14, -11, 5.5), at(0, -11, 5.5))), { tex = T.dust, life = NumberRange.new(0.9, 1.15), size = FXKit.seq({ 9, 16 }, 0.3),
		alpha = FXKit.fade(0.3, 0.12, 0.75), color = FXKit.cs(RGB(176, 186, 232)), speed = NumberRange.new(75, 95), spread = Vector2.new(2, 2), light = 0, influence = 0, spin = NumberRange.new(-50, 50),
		dir = Enum.NormalId.Front, shape = Enum.ParticleEmitterShape.Box, rate = 30 * FXKit.DeviceScale }) else nil
	-- the shaft of light: from over the post it falls into his face, and stands behind him as the lens sees him, soft and with a few brighter rays
	local SUNWARD = U * math.cos(rad(33)) + A * math.sin(rad(33))
	local spot = Instance.new("SpotLight")
	spot.Face, spot.Angle, spot.Range, spot.Color, spot.Brightness, spot.Shadows = Enum.NormalId.Bottom, 40, 44 * h, SUN, 0, false -- the post would lay its own on his face
	spot.Parent = holder("Shaft", V(0.2, 0.2, 0.2), CFrame.fromMatrix(at(0, 0, 4.4) + SUNWARD * (20 * h), S, SUNWARD))
	local shaft = {}
	for i, q in { { T.beamSoft, 24, 0.15 }, { T.godray, 9, 0.6 } } do
		if q[1] then
			local b, p = Instance.new("Beam"), holder("Ray", V(0.2, 0.2, 0.2), CF(at(-3.8, -10.5 - 0.3 * i, 5)))
			for k, y in { 36, -26 } do -- far into the ground: the rays fade out at their ends
				local a = Instance.new("Attachment")
				a.Position, a.Parent = SUNWARD * (y * h), p
				b["Attachment" .. k - 1], b["Width" .. k - 1] = a, q[2] * h
			end
			b.Texture, b.TextureMode, b.TextureSpeed, b.LightEmission, b.LightInfluence, b.FaceCamera, b.Segments = q[1], Enum.TextureMode.Stretch, 0.1, 0.8, 0, true, 1
			b.Color, b.Transparency, b.Enabled = ColorSequence.new(RGB(255, 226, 160)), NumberSequence.new(q[3]), false
			b.Parent = p
			table.insert(shaft, b)
		end
	end
	-- the lightning behind him, once, without a flicker: a crooked pillar of blocks out of the clouds, where the picture is free beside his feet
	local HITS = at(-24, -19.6, 0)
	local bolt, halo = {}, nil
	do
		local ground = workspace:Raycast(HITS + U * 40, U * -90, c.Rays)
		HITS = if ground then ground.Position else HITS
		local side = U:Cross(at(3.2, 9.4, 0) - HITS).Unit
		local function limb(a1, a2, w) -- from one corner of it to the next: { to the side, up }
			local from, to = HITS + side * a1[1] + U * a1[2], HITS + side * a2[1] + U * a2[2]
			for i, k in { 1, 2.3 } do -- the core and its glow
				local q = holder("Bolt", V(w * k, (to - from).Magnitude + 0.7 * w * k, w * k), CFrame.lookAt((from + to) / 2, to) * ANG(rad(-90), rad(45), 0))
				q.Material, q.Color, q.CastShadow = Enum.Material.Neon, if i == 1 then RGB(240, 250, 255) else RGB(70, 176, 255), false
				table.insert(bolt, { P = q, Clear = if i == 1 then 0 else 0.7 })
			end
		end
		local way = { { 0, -1 }, { 2.6, 4 }, { -1.4, 7 }, { 2.6, 12.5 }, { -0.4, 16 }, { 5, 23 }, { 1.4, 27.5 }, { 7.4, 37 }, { 3.4, 42 }, { 10.6, 54 }, { 6, 61 }, { 14, 77 }, { 9, 86 }, { 20, 112 } }
		for i = 2, #way do
			limb(way[i - 1], way[i], 0.36 + 0.07 * i)
		end
		for i, q in { { { -1.4, 7 }, { -4.6, 4.4 }, { -5, 0.6 } }, { { -0.4, 16 }, { -5.4, 13 }, { -5.2, 9.6 }, { -8, 7.4 } } } do
			for n = 2, #q do
				limb(q[n - 1], q[n], 0.5 - 0.08 * n)
			end
		end
		local low, top = Instance.new("Attachment"), Instance.new("Attachment")
		local p = holder("BoltGlow", V(0.2, 0.2, 0.2), CF(HITS))
		top.Position = V(0, 90, 0)
		low.Parent, top.Parent = p, p
		halo = Instance.new("Beam")
		halo.Attachment0, halo.Attachment1, halo.FaceCamera, halo.Segments, halo.Width0, halo.Width1 = low, top, true, 1, 20, 26
		halo.Texture, halo.TextureMode, halo.LightEmission, halo.LightInfluence = T.beamSoft or "", Enum.TextureMode.Stretch, 1, 0
		halo.Color, halo.Transparency, halo.Enabled = ColorSequence.new(RGB(90, 170, 255)), NumberSequence.new(0.5), false
		halo.Parent = p
	end
	FlightFilm.GroundRing("StormDust", 3, true)
	local function quake(p, radii, size, height, lens)
		return if c.Level then FlightFilm.Quake(p, radii, size, height, lens) else function() end
	end
	local ram = quake(at(POST, 0, 0), { 1.7 * h, 2.9 * h }, 1.1, 0.8, at(2, 9, 1))
	local crater = if math.abs(HITS.Y - foot.Y) < 0.3 then quake(HITS, { 4, 7, 10 }, 2.4, 3, at(2, 9, 1)) else function() end
	local plump = quake(foot, { 2.6 * h, 4 * h }, 1.3, 0.6, view.Position)

	local cues = {}
	local function cue(t, q)
		q.At = t
		table.insert(cues, q)
	end
	local function wings(t, mode)
		cue(t, { Do = function() State.CineWings = mode end })
	end
	local function sound(t, key, opts)
		cue(t, { Sfx = key, Opts = opts })
	end
	local dry = nil -- the arrival's rain, while the eye of the storm holds it back
	sound(0.02, "CueThunder", { Land = K, FadeIn = 0.4 })
	sound(0.06, "FeatherFlutter", { Volume = 0.6 })
	cue(0.3, { Do = function() FlightFilm.Light(DUSK, K - 1) end })
	sound(TORN - 0.08, "WhooshBy")
	sound(TORN, "WindHiss", { For = K + EYE - TORN + 0.45, FadeIn = 0.2, FadeOut = 0.12, Volume = 0.6 })
	sound(TORN + 0.05, "ClothRush", { Volume = 0.7 })
	wings(TORN, "flare")
	wings(SIDE, "ride")
	sound(SIDE, "TornadoLoop", { For = K + EYE - SIDE + 0.45, FadeIn = 0.5, FadeOut = 0.12, Volume = 0.6 })
	sound(STONE - 0.14, "WhooshLow")
	sound(RAM - 0.36, "WhooshBig")
	cue(RAM, { Shake = { 0.9, 0.25 }, Do = function()
		ram()
		FlightFilm.Emit("StormDust", CFrame.lookAt(at(POST, 0, 0.4), at(POST, -5, 0.4)), nil, 0.8)
		State.PlaySfx("HitMetal", { Volume = 0.6 })
		State.PlaySfx("RockDebris", { Volume = 0.5 })
	end })
	sound(GRAB - 0.1, "ClothRush")
	sound(SHOES + 0.04, "StoneTurn", { Volume = 0.6, For = 0.35, FadeOut = 0.1 })
	for i = 0, 1 do -- they scrape over the lawn
		cue(SHOES + 0.04 + 0.12 * i, { Do = function()
			FlightFilm.Emit("StormDust", CFrame.lookAt(at(-0.6 - 0.3 * i, -0.4, 0.2), at(-3, -4, 0.8)), nil, 0.2)
		end })
	end
	sound(LIFT, "WhooshFast", { Volume = 0.6 })
	cue(K - 0.12, { Do = function() FlightFilm.Light(NEW, 0.1) end }) -- a blink of dark before the flash, or all that is pale near him burns out in it
	cue(K, { Shake = { 0.4, 0.3 }, Do = function()
		if torn then
			torn:Clear() -- in the flash: they would hide where it strikes
		end
		crater()
		FlightFilm.Emit("StormDust", CFrame.lookAt(HITS + U, HITS + U - S), nil, 3)
		State.PlaySfx("BoltStrike", { Volume = 0.8 })
	end })
	cue(K + FRONT + 0.06, { Do = function()
		State.PlaySfx("ClothRush")
		State.PlaySfx("WhooshBy")
	end })
	sound(K + EYE - 0.02, "Hush", { For = BACK - EYE, To = 0.05 })
	cue(K + EYE, { Do = function()
		FlightFilm.Light(CALM, 0.12)
		local sky = workspace:FindFirstChild("EventArrival")
		local e = sky and sky:FindFirstChild("Rain", true)
		if e and e:IsA("ParticleEmitter") and e.Enabled then
			dry = e
			e.Enabled = false
			e:Clear()
		end
		for _, e2 in air:GetChildren() do
			e2:Clear()
		end
	end })
	sound(K + EYE + 0.05, "GlideShimmer", { Volume = 0.3 })
	sound(K + PLOP + 0.3, "RockDebris", { Volume = 0.45 })
	sound(K + DROP, "WhooshFast", { Volume = 0.5, Pitch = 0.8 })
	cue(K + SEAT, { Shake = { 0.5, 0.2 }, Do = function()
		plump()
		FlightFilm.Emit("StormDust", CFrame.lookAt(foot + U * 0.4, foot + U * 0.4 - c.Home.LookVector), nil, 0.7)
		State.PlaySfx("BodyThud", { Volume = 0.9 })
	end })
	cue(K + BACK, { Do = function()
		FlightFilm.Light(NEW, 0.3)
		State.PlaySfx("StormGust", { Volume = 0.5 })
		State.PlaySfx("WhooshBig", { Volume = 0.7 })
	end })
	wings(K + BACK + 0.05, "flare")
	cue(K + UP, { Do = function() FlightFilm.Day(0, LAST - UP) end })
	wings(K + UP + 0.1, nil)

	------------------------------------------------------------------------------------------------ every frame

	-- where his eyes are
	local function eyes(t)
		local x = t - K
		if t < TORN then
			return things[1].CF.Position
		elseif t < STONE - 0.3 then
			return at(12, 5, 3)
		elseif t < STONE + 0.08 then
			return stone.CF.Position
		elseif t < SHOES then
			return lampAt(math.max(t, RAM - 0.38)) * V(0, 4 * h, 0)
		elseif x < EYE + 0.2 then
			return at(9, 5, 5.5)
		elseif x < EYE + 0.45 then
			return at(3, -8, 5)
		elseif x < PLOP + 0.36 then
			return at(2.5, 3, 0)
		elseif x < DROP then
			return film.view.Position
		elseif x < BACK then
			return view.Position
		end
		return if x < UP then lampAt(t) * V(0, MID, 0) else view.Position
	end

	local still = false
	local function blow(f, dt)
		local t = f.T
		local w = wind(t)
		local lens = (f.view.Position - foot) / h
		local ls, lu = lens:Dot(S), lens.Y
		if t > K + EYE and not still then -- where they hang in the eye: round him, near the lens and far, none before his face
			still = true
			local me, eye = at(1, 0, 4.4), f.view.Position
			for _, g in things do
				for _ = 1, 40 do
					g.A, g.S, g.U = rnd:NextNumber(-10, 7), rnd:NextNumber(-14, 10), rnd:NextNumber(0.7, 9)
					local p = at(g.A, g.S, g.U)
					if not (g.A > -7.2 and g.A < 3.9 and math.abs(g.S) < (if g.A < 1.8 then 6.6 else 1.7) and g.U > 1.6) and (p - eye).Magnitude > 3 * h
						and (p - eye).Unit:Dot((me - eye).Unit) < (if g.S > 0 then 0.94 else 0.985) then
						break
					end
				end
			end
		end
		for _, g in things do
			local shift = 0
			if t < TORN and g.I <= WHIRL and g.Leaf then
				local a = g.I / WHIRL * 6.283 * 2 + 4.4 * t
				local r = 2.9 + 1.6 * (g.I % 3) / 2 - 0.5 * t
				g.A, g.S, g.U = r * math.cos(a), r * math.sin(a), 0.5 + 4.4 * (g.I - 1) / WHIRL + 0.5 * math.sin(2.3 * t + g.I)
				g.Turn += 2 * dt
			elseif still and t < K + BACK then
				if g.Leaf then
					g.U = math.max(g.U - 0.3 * dt, 0.15)
					g.Turn += 0.5 * dt
				else
					local x = math.max(t - K - PLOP - 0.012 * (g.I % 5), 0)
					shift = math.max(g.U - 60 * x * x, 0.25) - g.U
				end
			elseif t >= TORN then
				if still and not g.Leaf then
					g.U = math.min(g.U, 0.25 + 40 * (t - K - BACK))
				end
				g.A -= g.Speed * w * dt
				g.Turn += g.Spin * dt * w / 30
				if g.A < -32 and not still then
					lane(g, g.A + 64)
				end
				local ds, du = g.S - ls, g.U - lu
				local d = math.sqrt(ds * ds + du * du)
				if d < 1.1 and not still then
					g.S, g.U = ls + (if d < 0.05 then 1.1 else ds / d * 1.1), math.max(lu + du / math.max(d, 0.05) * 1.1, 0.2)
				end
			end
			g.CF = if t < TORN and g.I > WHIRL then AWAY else CF(at(g.A, g.S, g.U + shift)) * CFrame.fromAxisAngle(g.Axis, g.Turn)
		end
		local x = t - STONE
		stone.CF = if math.abs(x) < 0.4 then CF(at(-1 - 92 * x, -0.3, 7 - 14 * x * x)) * UPRIGHT * ANG(-9 * x, 0.4, 0.3) else AWAY
		lamp.CF = lampAt(t)
		for i, g in of do
			cfs[i] = g.CF * off[i]
		end
		workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
		for _, e in air:GetChildren() do
			e.Enabled = w > 5 and not still
		end
	end

	local up = {}
	film = FlightFilm.Play({
		Name = "SkyEvent",
		Mode = "Default",
		Hold = true,
		NoSigns = true,
		Alone = true,
		Busy = "SkyEvent",
		Skip = L - 0.02,
		Film = { Length = L, Shots = shots, Cues = cues, Slow = { { At = K + 0.04, Speed = 0.3, For = 0.5, In = 0.05, Out = 0.3 } } },
		Step = function(f, dt)
			local t, x = f.T, f.T - K
			dt *= f.Speed
			wave += dt * 2 * math.pi * 3.1
			windy = smooth((t - LIFT) / 0.4) * (if x > EYE then 0 else 1 + 0.5 * smooth((x - FRONT) / 0.15))
			blow(f, dt)
			c.Put(hero(t))
			FlightFilm.Lamp()
			for _, p in bolt do
				p.P.Transparency = if x < 0 then 1 else p.Clear + (1 - p.Clear) * math.clamp((x - 0.2) / 0.16, 0, 1)
			end
			halo.Enabled = x >= 0 and x < 0.3
			for _, b in shaft do
				b.Enabled = x > EYE and x < HOME
			end
			if torn then
				torn.Enabled = t > RAM and x < 0
			end
			-- he may wear black: in each picture a little light comes from the lens' side, at the strike from the lightning's
			-- and in the eye of the storm from the bright lawn under him
			local g = if t < SIDE or x > HOME then nil elseif t < SHOES then { 3.5, 6, 4.5, 16, 0.8 } elseif t < FLAG then { -4.4, 3, 1, 6.5, 7 } elseif x < 0 then { -1, 7, 2.4, 14, 2.4 }
				elseif x < FACE then { -7, -6, 6, 26, 0.5 + 0.9 * math.exp(-7 * x) } elseif x < EYE then { 5.5, 6, 5.5, 14, 0.6 } else { 2.4, 5, 1, 12, 1 }
			glow.Brightness, glow.Color = if g then g[5] else 0, if x > EYE then SUN else BOLT
			if g then
				glow.Parent.CFrame, glow.Range = CF(at(g[1], g[2], g[3])), g[4] * h
			end
			spot.Brightness = if x > EYE then 3.5 * (1 - smooth((x - BACK) / 0.3)) else 0
		end,
		Body = function(f, dt, rig)
			local t, x = f.T, f.T - K
			table.clear(up)
			if windy > 0 and x < DROP then -- he flutters from his hips to his shoes
				local k = windy
				up.Waist = V(7 * math.sin(wave - 0.7), 0, 4 * math.sin(wave * 0.5)) * rad(k)
				up.LLeg, up.RLeg = V(15 * math.sin(wave - 1.5), 0, 0) * rad(k), V(15 * math.sin(wave - 2.3), 0, 0) * rad(k)
				up.LKnee, up.RKnee = V(-9 - 9 * math.sin(wave - 2.4), 0, 0) * rad(k), V(-9 - 9 * math.sin(wave - 3.2), 0, 0) * rad(k)
			elseif t > SIDE and t < GRAB then -- small quick steps that get him nowhere
				local s = math.sin(t * 19) * smooth((t - SIDE) / 0.2)
				up.LLeg, up.RLeg = V(20 * s, 0, 0) * rad(1), V(-20 * s, 0, 0) * rad(1)
				up.LKnee, up.RKnee = V(-16 * math.max(s, 0), 0, 0) * rad(1), V(-16 * math.max(-s, 0), 0, 0) * rad(1)
			end
			local function go(name, w)
				if w > 0 then
					BodyPose.Apply(rig, BodyPose.Get(if BodyPose.POSES[name] then name else "storm" .. name .. near, rig), math.min(w, 1), up)
				end
			end
			go("stand", 1)
			if t < GRAB - 0.1 then
				go("Lean", smooth((t - TORN - 0.02) / 0.26))
				go("Duck", smooth((t - STONE + 0.26) / 0.14) * (1 - smooth((t - STONE - 0.1) / 0.18)))
			elseif x < DROP then
				go("Hug", 1)
				go("Lean", 1 - smooth((t - GRAB + 0.1) / 0.16))
				go("Flag", smooth((t - LIFT + 0.05) / 0.36))
				go("Slip", out((x - SLIP) / 0.14))
				go("Reach", smooth((x - FACE - 0.05) / 0.35) * (1 - out((x - FRONT) / 0.12)))
				go("Calm", if x > EYE then 1 else 0)
			else
				go("Calm", 1)
				go("Fall", smooth((x - DROP) / 0.2))
				go("seated", out((x - SEAT + 0.05) / 0.1))
				go("crouchSmall", 0.7 * smooth((x - UP + 0.04) / 0.16))
				go("stand", smooth((x - UP - 0.08) / 0.26))
			end
			if t < GRAB - 0.1 or x > SEAT then
				BodyPose.Ground(rig)
			end
			-- his head follows his eyes; after the fall it goes round
			local dazed = if x > SEAT then rad(math.exp(-2.2 * (x - SEAT))) else 0
			c.Watch(rig, eyes(t), dt * f.Speed * (if x > EYE and x < DROP then 11 else 15), 34, 30 + 38 * smooth((t - LIFT) / 0.4) * (if x < DROP then 1 else 0),
				V(16 * math.sin(15 * x) - 8, 0, 16 * math.cos(15 * x)) * dazed)
			ends = {
				L = c.Tip(rig, { "Root", "Waist", "LArm", "LElbow" }, 0.2 * h),
				R = c.Tip(rig, { "Root", "Waist", "RArm", "RElbow" }, 0.2 * h),
				l = c.Tip(rig, { "Root", "LLeg", "LKnee" }, 0.3 * h),
				r = c.Tip(rig, { "Root", "RLeg", "RKnee" }, 0.3 * h),
			}
		end,
		Done = function()
			set:Destroy()
			if dry then
				dry.Enabled = true
			end
			c.Land()
		end,
	})
	if not film then
		set:Destroy()
	end
	return film
end

return EventStorm
