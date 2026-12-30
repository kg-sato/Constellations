--!strict
-- RevealWayRodeo (2026-12-24, docs/FILM_VARIETY.md section 2): way 2 into a pet's reveal. By a brighter light the cloud hops away from him
-- like a hen; he goes after it on tiptoe, pounces, sits on it, and every knock from inside throws him higher. The lens is low and in front.
local RevealStage = require((script.Parent :: Instance):WaitForChild("RevealStage") :: ModuleScript) :: any
local Kit = require((script.Parent :: Instance):WaitForChild("RevealWayKit") :: ModuleScript) :: any
local Flight = ((script.Parent :: Instance).Parent :: Instance):WaitForChild("Flight")
local Shine = require(Flight:WaitForChild("Shine") :: ModuleScript) :: any
local FXKit = require(Flight:WaitForChild("FXKit") :: ModuleScript) :: any

local V, RGB, turn = Vector3.new, Color3.fromRGB, CFrame.Angles
local smooth, seg, linear, even, but, track, stage, struck = Kit.smooth, Kit.seg, Kit.linear, Kit.even, Kit.but, Kit.track, Kit.stage, Kit.struck
local PI, RAD = math.pi, math.rad(1)

local DAY = { ClockTime = 13, Brightness = 0.85, Ambient = RGB(76, 84, 108), OutdoorAmbient = RGB(108, 118, 150), ExposureCompensation = 0,
	AtmosphereDensity = 0.3, AtmosphereColor = RGB(126, 136, 174), AtmosphereDecay = RGB(82, 90, 128), Haze = 1.1 }
-- how high knock 1..6 throws him and for how long; the rarest ones like the last
local HIGH, AIR = { 0.55, 1.6, 3.3, 5.4, 10, 20 }, { 0.42, 0.62, 0.74, 0.9, 1.2, 1.5 }
local TOP = 2.85 -- the cloud's top

local RIDE = even(V(38, 0, -10), 20, V(80, 0, 25), 10, V(-8), V(8)) -- on a hopper ball: both hands on it between his legs
local PROUD = even(V(146, 0, 40), 24, V(78, 0, 30), 8, V(8), V(10))
local THROWN = even(V(112, 0, 62), 14, V(8, 0, 16), 38, V(6), V(-10))
local DOWN = even(V(134, 0, 34), 8, V(106, 0, 22), 20, V(-16), V(2)) -- seat first, arms and legs behind
local PEER = even(V(30, 0, 4), 26, V(66, 0, 40), 14, V(-34), V(4)) -- what was that? he looks between his knees
local BALL = even(V(64, 0, -12), 88, V(112, 0, 4), 112, V(-34), V(-26))
local SPLAT = even(V(20, 0, 128), 6, V(-4, 0, 48), 8, V(12), V(14))
local PEDAL = even(V(60, 0, 74), 30, V(30, 0, 8), 40, V(-10), V(-16))
local PEDAL_A = but(PEDAL, { LArm = V(150, 0, -30), RArm = V(-30, 0, 40), LLeg = V(82, 0, -6), LKnee = V(-84), RLeg = V(-22, 0, 6), RKnee = V(-30) })
local PEDAL_B = but(PEDAL, { RArm = V(150, 0, 30), LArm = V(-30, 0, -40), RLeg = V(82, 0, 6), RKnee = V(-84), LLeg = V(-22, 0, -6), LKnee = V(-30) })
local CLING = even(V(70, 0, 44), 24, V(38, 0, 46), 66, V(-30), V(34)) -- arms and legs round it
local WAVE_A = but(RIDE, { RArm = V(-6, 0, 124), RElbow = V(34), Waist = V(10, 0, 8) }) -- one hand holds, the other swings
local WAVE_B = but(RIDE, { RArm = V(34, 0, 96), RElbow = V(10), Waist = V(-26, 0, -8) })
local CREEP = even(V(22, 0, 8), 62, V(0, 0, 4), 0, V(-20), V(14)) -- on his toes, paws low: nothing before his face
local CREEP_A = but(CREEP, { LLeg = V(66, 0, -4), LKnee = V(-84), RLeg = V(-10, 0, 4), RKnee = V(-14), RArm = V(32, 0, 10) })
local CREEP_B = but(CREEP, { RLeg = V(66, 0, 4), RKnee = V(-84), LLeg = V(-10, 0, -4), LKnee = V(-14), LArm = V(32, 0, -10) })
local OVER = even(V(150, 0, 34), 22, V(-10, 0, 14), 26, V(10), V(44)) -- head first at the lens
local INNOCENT = even(V(-42, 0, -6), 34, V(0, 0, 5), 2, V(8), V(30)) -- hands behind his back, eyes on the sky
local CROUCH = even(V(-48, 0, 18), 20, V(64, 0, 10), 100, V(-38), V(26))
local DIVE = even(V(168, 0, 24), 6, V(-14, 0, 12), 24, V(16), V(38))

return function(K: any): any
	local env, r, n, cue, sfx, act = K.env, K.r, K.n, K.cue, K.sfx, K.act
	local short = K.short
	local H = stage(K, DAY, 0.12, 0)
	local m = env.Either(1, -1) -- the side the chase comes from
	local W: any = { Back = H.back }

	-- the cloud: { second, seconds, to x, to z } a hop
	local cloud, hop = track(V(if short then 0 else -23 * m, 0, if short then 0 else -8))
	if not short then
		for i, h in { { 0.1, -19, -6.2 }, { 0.56, -15, -3.8 }, { 1.02, -11, -1.6 }, { 1.48, -7, 0 }, { 3.54, 0, 0 } } do
			hop(h[1], V(h[2] * m, 0, h[3]), if i == 5 then 0.42 else 0.34, if i == 5 then 2.4 else 1.5, linear)
			sfx(h[1], "FeatherFlutter", 0.25, 1.35 + 0.05 * i)
			sfx(h[1] + 0.34, "CloudHit", 0.34, 1.5 + 0.06 * i)
			cue(h[1] + 0.34, { Do = function()
				env.Cloud.Knock(0.5, 0.4)
				RevealStage.Dust(env.At(V(h[2] * m, 0.2, h[3])), RGB(190, 196, 220), 4, 1.6, 0.4)
			end })
		end
	end
	local AWAY, BACK = 0.44 * PI * m, -0.3 * PI * m -- it runs from him; it looks round
	local function cloudAt(T: number): CFrame
		local p = cloud(T)
		local yaw, nod, roll = 0, 0, 0
		if not short and T < 4 then
			yaw = AWAY + (BACK - AWAY) * (smooth(seg(T, 2.46, 2.6)) - smooth(seg(T, 3.12, 3.28)))
			yaw *= 1 - smooth(seg(T, 3.6, 3.94))
			nod = -0.9 * (cloud(T + 0.05).Y - cloud(T - 0.05).Y) -- up with its head going up, down with its head coming down
			roll = 0.05 * math.sin(T * 23) * seg(p.Y, 0.3, 0)
		end
		local b, since = struck(r, T)
		if b then
			p += V(0.1 * r.flash * math.sin(T * 47), 2.2 * b.P * smooth(seg(since, 0, 0.1)) * (1 - smooth(seg(since, 0.1, 0.3))), 0)
		end
		if b and b.For and b.For > 1.1 then -- he is up there a while: it looks up after him and shuffles about to catch him
			local wait = smooth(seg(since, 0.3, 0.45)) * (1 - smooth(seg(since, b.For - 0.12, b.For - 0.02)))
			nod -= 0.5 * wait
			p += V(1.1 * wait * math.sin(since * 9), 0.35 * wait * math.abs(math.sin(since * 18)), 0)
			roll -= 0.1 * wait * math.cos(since * 9)
		end
		local down = if b and b.For then b.At + b.For else 0
		local wild = smooth(seg(T, math.max(r.shakeAt - 0.05, down + 0.06), math.max(r.shakeAt, down + 0.1) + 0.35))
		if wild > 0 and not short then
			local q = T * 2 * PI * 2.3
			nod += wild * 0.36 * math.sin(q)
			yaw += wild * 0.6 * math.sin(q * 0.31)
			roll += wild * 0.16 * math.sin(q * 0.5 + 1)
			p += V(0.5 * wild * math.sin(q * 0.31), 0.9 * wild * math.max(0, math.sin(q + 1.2)), 0)
		end
		return CFrame.new(p) * turn(0, yaw, 0) * turn(nod, 0, roll)
	end

	-- his hips and how he is turned
	local walk, go = track(V(-29 * m, 2, -9))
	go(0.1, V(-14.2 * m, 1.95, -0.6), 2, 0, function(x)
		return 1 - (1 - x) ^ 1.3
	end)
	go(2.1, V(-12 * m, 1.95, 0.6), 0.4) -- up to it
	go(3.2, V(-12.2 * m, 1.35, 0.6), 0.3) -- he crouches
	local LEAP, SIT = 3.6, 4.14
	local function seat(T: number): (Vector3, CFrame)
		local c = cloudAt(T)
		local b, since = struck(r, T)
		local dent = 0
		if b then
			dent = math.exp(-9 * since) * (0.4 + 0.6 * b.P) + (if b.For and since > b.For then 0.5 * math.exp(-9 * (since - b.For)) else 0)
		elseif not short then
			dent = 0.8 * math.exp(-8 * math.max(T - SIT, 0))
		end
		return c * V(0, TOP * (1 - 0.3 * math.min(dent, 1)) + 0.5, -0.15), c.Rotation * turn(0, PI, 0)
	end
	local function height(T: number): (number, number, any) -- how far above it, how much of the flight is over, the knock
		local b, since = struck(r, T)
		if not b then
			return if short then 9 * (1 - seg(T, 0, 0.46) ^ 2) else 0, 1, nil
		elseif short then -- no time to land between two: each knock finds him in the air and sends him on
			local step = 0.55 + 0.62 * math.min(b.K, 8)
			local u = seg(since, 0, if b.K == n then 0.44 else 0.31)
			local from = if b.K == 1 then 0 else 0.42 * (b.K - 1) ^ 1.35
			local to = if b.K == n then 0 else 0.42 * b.K ^ 1.35
			return from + (to - from) * u + 4 * step * u * (1 - u), u, b
		end
		local u = seg(since, 0, b.For)
		return 4 * b.High * u * (1 - u), u, b
	end
	-- high up he is alone before the dark roof (2026-12-29: a black lump in empty blue): a light of the knock's colour stands behind him, its rim
	-- falls on his wings, and streaks of the air run down past him
	local sky = Instance.new("Part")
	sky.Name, sky.Anchored, sky.CanCollide, sky.CanQuery, sky.CanTouch, sky.CastShadow = "SkyLight", true, false, false, false, false
	sky.Transparency, sky.Size, sky.CFrame, sky.Parent = 1, V(22, 3, 9), env.AtCF(CFrame.new(0, -40, 0)), env.Folder
	table.insert(H.parts, sky)
	local halo, rimmed = Shine.Halo(sky, { Size = 17, Alpha = 0.6 }), nil :: Color3?
	halo.Show(0)
	local rim = Instance.new("PointLight")
	rim.Brightness, rim.Range, rim.Shadows, rim.Parent = 0, 13, false, sky
	local air = if FXKit.T.streak then FXKit.emitter(sky, { tex = FXKit.T.streak, rot = NumberRange.new(0), life = NumberRange.new(0.3, 0.45), size = FXKit.seq({ 2, 2 }, 0.3), alpha = FXKit.fade(0.45, 0.25, 0.6), speed = NumberRange.new(46, 70), spread = Vector2.new(2, 2),
		light = 0.7, orient = Enum.ParticleOrientation.VelocityParallel, dir = Enum.NormalId.Bottom, shape = Enum.ParticleEmitterShape.Box, squash = FXKit.seq({ -1.7 }), name = "Air" }) else nil
	-- and up there small clouds hang between the pillars, with lightning in them
	local clouds: { { p: Model, tint: BasePart } } = {}
	local bolts, struckAt = {}, -9
	for i, c in if short or n < 6 then {} else { { -30, 60, -34, 1.7 }, { 27, 72, -40, 2 }, { -6, 88, -58, 2.4 }, { 40, 48, -66, 1.8 }, { -44, 84, -70, 2.2 } } do
		local m = if env.Phone and i > 3 then nil else env.Prop(if i % 2 == 0 then "Shared/PuffA" else "Shared/PuffB", CFrame.new(c[1], c[2], c[3]) * turn(0.3 * i, i, 0), c[4])
		local p = m and m:FindFirstChildWhichIsA("BasePart", true)
		if m and p then
			m.Parent = nil
			table.insert(clouds, { p = m, tint = p })
			table.insert(H.parts, m)
		end
	end
	for i = 1, if #clouds > 0 then 2 else 0 do
		bolts[i] = Shine.Bolt(env.Folder, env.At(V(0, 60, -30)), env.At(V(0, 61, -30)), { Width = 7, Forks = 3 })
		table.insert(H.parts, bolts[i])
	end
	local function strike(j: number) -- from cloud to cloud behind him
		if #clouds < 3 then
			return
		end
		struckAt = r.clock or 0
		for i, b in bolts do
			local a, z = clouds[(j + i) % #clouds + 1].tint.Position, clouds[(j + 2 * i + 1) % #clouds + 1].tint.Position
			b.Color(r.color:Lerp(Color3.fromRGB(150, 190, 255), 0.4))
			b.At(a, if (a - z).Magnitude < 1 then a - V(0, 50, 0) else z)
			b.Strike(0.5)
		end
	end
	local function high(at: Vector3, y: number)
		local k = smooth(seg(y, 5, 11))
		if k == 0 and rim.Brightness == 0 then
			return
		end
		if rimmed ~= r.color then
			rimmed = r.color
			halo.Color(r.color)
			rim.Color = r.color:Lerp(Color3.new(1, 1, 1), 0.35)
			if air then
				air.Color = ColorSequence.new(r.color:Lerp(Color3.new(1, 1, 1), 0.55))
			end
		end
		local middle = env.At(at + V(0, 0.8, 0)) -- behind him as the lens sees him
		sky.CFrame = env.Space.Rotation + middle + (middle - (workspace.CurrentCamera :: Camera).CFrame.Position).Unit * 5
		halo.Show(k)
		rim.Brightness = 3 * k
		local flash = math.max(0, 1 - 2.2 * ((r.clock or 0) - struckAt))
		for _, c in clouds do
			c.p.Parent = if k > 0 then env.Folder else nil
			c.tint.Color = RGB(128, 134, 196):Lerp(r.color, 0.18):Lerp(Color3.new(1, 1, 1), 0.7 * flash)
		end
		if air then
			air.Rate, air.Enabled = 34 * k, k > 0.05
		end
	end
	function W.Move(T: number)
		local c = cloudAt(T)
		env.Cloud.At(c)
		r.lampAt = c.Position + V(-0.5, 2.9, 1.6)
		if not short and T < SIT then
			local hips, rot = walk(T), turn(0, -PI / 2 * m, 0)
			if T >= LEAP then
				local u = seg(T, LEAP, SIT)
				local to, face = seat(T)
				hips = hips:Lerp(to, u) + V(0, 4 * 2.3 * u * (1 - u), 0)
				rot = rot:Lerp(face, smooth(seg(u, 0.72, 1))) * turn(-1.1 * math.sin(PI * math.min(u * 1.25, 1)), 0, 0)
			end
			H.body(hips, rot)
			return
		end
		local hips, rot = seat(T)
		local y, u, b = height(T)
		local k = if b then b.K else 0
		hips += V(0, y, 0)
		high(hips, y)
		if u < 1 and k > 0 then
			if k == 4 then -- once over
				rot *= turn(-2 * PI * smooth(u), 0, 0)
			elseif k == 5 then
				rot *= turn(0.25 * math.sin(u * 9), 0.5 * math.sin(u * 5), 0.3 * math.sin(u * 7))
			elseif k >= 6 then
				rot *= turn(0, 4 * PI * u, 0.35 * math.sin(u * 8))
			end
		end
		if not short then -- thrown off at the very end, head first at the lens
			local off = seg(T, r.hushAt - 0.3, r.hushAt + 0.03)
			hips = hips:Lerp(V(0.1 * m, 2.7, 3.5), off) + V(0, 4 * 0.7 * off * (1 - off), 0)
			rot = rot:Lerp(turn(0, PI, 0) * turn(-1.5, 0, 0.12 * m), smooth(math.min(1, off * 1.4)))
		end
		H.body(hips, rot)
	end

	-- the camera's points: the seat, and him, but never quite as fast as he is
	local function at(x: number, y: number, z: number): Vector3
		return V(x * m, y, z)
	end
	local function watch(share: number, y: number?): () -> Vector3
		local low = env.At(V(0, 3.9 + (y or 0), 0))
		return function()
			return low:Lerp(K.head() + V(0, y or 0, 0), share)
		end
	end
	local function shot(o: any)
		table.insert(K.shots, o)
	end

	function W.Hit(second: number, k: number, quick: boolean?)
		local i = math.min(k, 6)
		local b = r.beats[#r.beats]
		b.High, b.For = if quick then 0.4 + 0.55 * k else HIGH[i] + (if k > 6 then 3 else 0), if quick or short then 0.34 else AIR[i]
		sfx(second + 0.02, if k >= 5 then "WhooshBig" else "WhooshFast", 0.25 + 0.4 * b.P, 1.25 - 0.3 * b.P)
		if short then
			act(second + 0.01, if k % 2 == 1 then THROWN else SPLAT, 0.09, "open")
			if k == n then
				act(second + 0.2, DOWN, 0.1)
			end
			return
		end
		if k >= 6 then -- the sky he flies up to answers
			for j = 0, math.floor((b.For - 0.45) / 0.42) do
				cue(second + 0.26 + 0.42 * j, { Do = function()
					strike(j)
				end })
			end
		end
		local land = second + b.For
		if quick or k <= 2 then
			act(second + 0.02, THROWN, 0.08, if k == 1 then nil else "open")
		elseif k == 3 then
			act(second + 0.02, THROWN, 0.08, "open")
			act(second + 0.24, SPLAT, 0.14)
		elseif k == 4 then
			act(second + 0.02, BALL, 0.1, "fold")
		else
			for j = 0, math.floor(b.For * 0.75 / 0.15) do -- he runs on air
				act(second + 0.04 + 0.15 * j, if j % 2 == 0 then PEDAL_A else PEDAL_B, 0.14, if j == 0 then "beat" else nil)
			end
		end
		act(land - 0.3 * b.For, DOWN, 0.12)
		cue(land, { Do = function()
			env.Act(if quick or k ~= 1 then RIDE else PEER, if k == 1 then 0.2 else 0.08)
			env.Wings("fold")
			env.Cloud.Knock(0.5 + 0.3 * b.P, 0.4)
			RevealStage.Dust(env.At(V(0, 0.3, 0)), RGB(196, 202, 224), 4, 1.6 + 1.6 * b.P, 0.4)
		end })
		sfx(land, "CloudHit", 0.3 + 0.35 * b.P, 1.35 - 0.3 * b.P)
		if k >= 3 then
			sfx(land, "BodyThud", 0.25 + 0.4 * b.P, 1.2)
		end
	end

	function W.Open(): number
		sfx(0, "BedStorm", 0.7)
		sfx(0, "CueGift", 0.9, 1, { Land = 5.2, FadeIn = 0.6 }) -- its tune begins as he lands on it
		cue(0.42, { Do = function() -- the first hops are only heard
			env.Veil(0)
		end })
		-- low by the way: it comes hopping past, and behind it, on tiptoe, he
		shot({ At = 0, Mm = { 25, 27 }, Hand = 0.25, Cam = { at(-16.5, 0.9, 5.6), at(-8.5, 1, 9) }, Look = function()
			local T = r.clock or 0
			return env.At(cloud(T):Lerp(walk(T), 0.5) + V(0, 1.4, 0))
		end, Grade = { Tint = RGB(250, 248, 255), Contrast = 0.1, Saturation = 0.08, In = 0.05 } })
		for i = 0, 7 do
			act(0.05 + 0.27 * i, if i % 2 == 0 then CREEP_A else CREEP_B, 0.22)
			sfx(0.3 + 0.27 * i, "LaunchThump", 0.12, 2.1 + 0.2 * (i % 2))
		end
		-- it looks round: he was never here
		shot({ At = 2.1, Mm = { 29, 32 }, Hand = 0.2, Soft = 0.15, Cam = { at(-9.6, 2.3, 10.4), at(-9.6, 2.5, 9.6) }, Look = { at(-9.9, 3.3, 0), at(-9.9, 3.3, 0) } })
		sfx(2.46, "WhipPan", 0.35, 1.3)
		sfx(2.6, "Hush", 1, 1, { For = 0.6, To = 0.12 })
		cue(2.52, { Do = function()
			env.Act(INNOCENT, 0.1)
			env.Gaze(at(-14, 12, 9))
			env.Face("laugh")
			r.flash = 0.5
		end })
		cue(3.16, { Do = function()
			env.Act(CROUCH, 0.24)
			env.Face("awe")
			env.Gaze(function()
				return env.Cloud.Core()
			end)
		end })
		-- the pounce, slow, from the ground on the far side
		shot({ At = 3.5, Mm = 24, Hand = 0.3, Cam = { at(-2.2, 0.5, 7.4), at(3.4, 0.6, 5.6) }, Look = function()
			return K.head():Lerp(env.At(V(0, 2, 0)), 0.35)
		end })
		act(LEAP - 0.04, DIVE, 0.12, "open")
		sfx(LEAP, "WhooshFast", 0.6, 0.9)
		sfx(LEAP, "WingFlapBig", 0.7)
		act(SIT - 0.12, DOWN, 0.1)
		cue(SIT, { Shake = { 0.4, 0.2 }, Do = function()
			env.Act(RIDE, 0.08)
			env.Wings("fold")
			env.Cloud.Knock(1, 1)
			env.Gaze(at(1.4, 1.4, 12))
			RevealStage.Dust(env.At(V(0, 0.3, 0)), RGB(200, 206, 228), 9, 3.4, 0.35)
			env.Set.Pebbles(0.7)
		end })
		sfx(SIT, "CloudHit", 0.75, 0.95)
		sfx(SIT, "BodyThud", 0.6, 1.1)
		return 4.3
	end
	local SHOTS: { any } = {
		{ Mm = { 27, 31 }, Hand = 0.25, Cam = { at(1.8, 0.8, 11), at(0.9, 0.9, 10) }, Look = { at(0, 4.2, 0), at(0, 4.4, 0) } },
		{ Mm = { 40, 46 }, Hand = 0.35, Soft = 0.2, Cam = { at(-4.8, 1.4, 9), at(-3.8, 1.7, 8) }, Look = watch(0.6, 0.15) },
		{ Mm = 30, Hand = 0.3, Roll = { -5, 4 }, Cam = { at(0.9, 13.6, 4.4), at(0.5, 13.2, 3.6) }, Look = watch(0.8, -0.8) },
		{ Mm = 30, Hand = 0.4, Cam = { at(9.6, 1.4, 10.4), at(7.6, 1.8, 11.6) }, Look = watch(0.55) },
		{ Mm = { 30, 34 }, Hand = 0.25, Cam = { at(4.6, 1.6, 12.4), at(6.4, 13, 13.4), at(6.8, 15.5, 13) }, Look = watch(0.92, -0.6) },
		{ Mm = { 24, 27 }, Hand = 0.12, Cam = { V(-15, 3.6, 84), V(-10, 3, 62) }, Look = { V(0, 14, 0), V(0, 12, 0) } },
	}
	function W.Shot(k: number, t: number)
		local o = table.clone(SHOTS[k])
		o.At = t
		shot(o)
		if k == 1 then -- got it!
			act(t + 0.08, PROUD, 0.14)
			cue(t + 0.1, { Do = function()
				env.Face("laugh")
			end })
			cue(t + 0.6, { Do = function()
				env.Face("awe")
				env.Mark("shock")
				env.Gaze(V(0, 0.5, 2.4))
			end })
		elseif k == 3 then -- he comes up to the lens and hangs there for a moment
			cue(t + 0.3, { Do = function()
				env.Gaze(V(0.6 * m, 13.4, 4))
				env.Face("awe")
			end })
		elseif k == 2 or k == 4 then
			act(t - 0.04, RIDE, 0.02)
			cue(t, { Do = function()
				env.Gaze(at(1, 1.4, 12))
			end })
		elseif k == 5 then
			cue(t + 0.7, { Do = function() -- and looks down
				env.Gaze(V(0, 0, 3))
				env.Mark("sweat")
			end })
		end
	end
	function W.Fast(t: number)
		shot({ At = t, Mm = { 26, 30 }, Hand = 0.4, Cam = { at(2.6, 0.8, 12.4), at(1.2, 0.9, 11) }, Look = watch(0.4) })
	end
	function W.Dark(t: number, hardest: number) -- it hums under him, and he holds on for dear life
		shot({ At = t, Mm = { 48, 60 }, Hand = 0.35, Soft = 0.15, Cam = { at(1.6, 2, 11), at(0.8, 2.6, 8.8) }, Look = function()
			local h = K.head()
			local up = seg(r.clock or 0, hardest, hardest + 0.12) -- the last knock takes the lens along
			local low = env.At(V(0, 3.4 + 2.2 * smooth(seg(r.clock or 0, t + 0.2, t + 0.5)), 0)).Y -- (he is still on his way down)
			return V(h.X, math.min(h.Y, low) * (1 - up) + h.Y * up, h.Z)
		end })
		act(t + 0.42, CLING, 0.2)
		cue(t + 0.4, { Do = function()
			env.Face("wince")
			env.Mark("sweat")
			env.Gaze(at(0.8, 2.4, 12))
		end })
	end
	function W.Shake(t: number, len: number) -- it bucks: one hand holds, the other swings
		shot({ At = t, Mm = { 26, 34 }, Ease = "In", Hand = 0.45, Roll = { 0, -7 }, Cam = { at(-1.6, 0.8, 11.4), at(-0.4, 0.9, 9) }, Look = function()
			return watch(0.3 + 0.65 * smooth(seg(r.clock or 0, t + len - 0.3, t + len - 0.14)))() -- and up with him as he comes
		end })
		cue(t, { Do = function()
			env.Gaze(at(0, 1.6, 12))
			env.Face("laugh")
		end })
		local from = t + (if n >= 6 then 0.5 else 0.04)
		for i = 0, math.floor((t + len - 0.4 - from) / 0.2) do
			act(from + 0.2 * i, if i % 2 == 0 then WAVE_A else WAVE_B, 0.18, if i == 0 then "open" else nil)
		end
		act(t + len - 0.3, OVER, 0.14)
		cue(t + len - 0.28, { Do = function()
			env.Face("awe")
		end })
		sfx(t + len - 0.26, "WhooshFast", 0.7, 0.85)
	end
	function W.Short(): (number) -> ()
		shot({ At = 0, Mm = { 27, 31 }, Hand = 0.4, Cam = { at(2.4, 0.8, 12), at(1.2, 0.9, 10.4) }, Look = watch(0.4),
			Grade = { Tint = RGB(250, 248, 255), Contrast = 0.1, Saturation = 0.08 } })
		act(0, DOWN, 0.01, "open")
		act(0.44, RIDE, 0.08)
		cue(0.46, { Do = function()
			env.Cloud.Knock(0.9, 0.8)
			env.Gaze(at(1, 1.4, 12))
			RevealStage.Dust(env.At(V(0, 0.3, 0)), RGB(200, 206, 228), 7, 3, 0.35)
		end })
		sfx(0.44, "CloudHit", 0.7, 1)
		sfx(0, "BedStorm", 0.7)
		return function(at4: number)
			shot({ At = at4, Mm = 24, Hand = 0.5, Cam = { at(-5.4, 1.2, 12.4), at(-4.2, 6.5, 14.4) }, Look = watch(0.8) })
		end
	end
	return W
end
