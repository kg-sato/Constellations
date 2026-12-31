--!strict
-- FallOpenings (2026-12-27, owner: "The boss/ big cloud cutscene just has never really looked refined but the asteroid to reveal part all is
-- fine. Can we remove the boss part and replace it with something else that makes us land like asteroids with pets?"): how he and his three
-- pets become the four burning stars that FallEndings brings down. Full films take turns, never the same twice running:
--   1 Spent     the wings run out of power in the evening; he hangs in the air for a moment, then he drops
--   2 Shower    shooting stars and what the section throws come down the canyon; one clips his wing
-- From there on: the pets dive after him, he reaches for the first one and has it (no press any more, owner, 2026-12-27: "remove the QTE to
-- make it go faster and have more autonomy"), they go through the sea of cloud together, it rolls
-- round each pet like snow round a ball, and under it the air begins to burn.
-- Since 31 December the storm of the pick stands at the end of the canyon from the first picture on and is nearer in each (Pets/FallAir): the lens is low and looks up into its
-- eye, he, his pets and the walls are dark before it, and the pets' dive is seen out of his own eyes.
--   Pick(landing) -> number
--   Add(K, which, quick)     lays its beats: about 8 s; quick 2 s, the hand and the fire. K = FallFilm's helpers
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local FallPoses = require((script.Parent :: Instance):WaitForChild("FallPoses", 10) :: ModuleScript) :: any

local M = {}

local COUNT = 2
local before = 0
function M.Pick(landing: number): number
	local force = if RunService:IsStudio() then tonumber(Players.LocalPlayer:GetAttribute("QAFallOpening")) else nil
	before = force or (if landing <= 1 then 1 else before % COUNT + 1)
	return before
end

local RGB, WHITE, UP = Color3.fromRGB, Color3.new(1, 1, 1), Vector3.yAxis
local rad, sin, cos, exp, PI = math.rad, math.sin, math.cos, math.exp, math.pi
local function V(x: number, y: number, z: number): Vector3
	return Vector3.new(x, y, z)
end

function M.Add(K: any, which: number, quick: boolean)
	local x, S, B, F, me, n, calm, look, fire, SP = K.x, K.S, K.B, K.F, K.me, K.n, K.calm, K.look, K.fire, K.SP
	local beat, more, clock, rel, lean, pet, span, smooth, out3 = K.beat, K.more, K.clock, K.rel, K.lean, K.pet, K.span, K.smooth, K.out3
	local CALM, STORM, PALE = look.calm :: Color3, look.storm :: Color3, look.pale :: Color3
	local SOFT = CALM:Lerp(WHITE, 0.22)
	local SNOW = { cold = { CALM:Lerp(WHITE, 0.45):Lerp(STORM, 0.25), CALM:Lerp(STORM, 0.35) } }
	local SMOKE = { cold = { RGB(128, 112, 156), RGB(168, 154, 190) } }
	local SIDE = if which == 2 then -1 else 1 -- the second one is seen from the other side
	local still = if calm then 0 else 1

	-- the canyon, nothing left of the shot before. storm = how far it has come, up to where in the canyon (z), the eye and the light (as FallAir has them), what is in the air
	local function evening(storm: number, z: number, eye: { number }, sun: { number }, more: { [string]: any }?)
		S.Layout(if storm > 0 then "gorge" else "canyon") -- (the gold of its gates drew the eye away from him)
		S.Dark(z)
		S.Rift(0)
		S.Wads0()
		B.Cut(true)
		local o: { [string]: any } = more or {}
		o.Storm, o.Eye, o.Sun = storm, eye, sun
		K.air(o)
	end
	local function burst(v: Vector3, tone: any, count: number, size: number, up: number) -- cloud thrown up where one of them goes through it
		for j = 1, if calm then math.ceil(count / 3) else count do
			local a = 2 * PI * j / count
			B.Add(if j % 3 == 0 then "Boom" else "Lump", { v = v + V(2 * cos(a), 0, 2 * sin(a)), vel = V(26 * cos(a), up * span(j, 0.5, 1.1), 26 * sin(a)), fall = 0.9 * math.abs(up), drag = 0.6, size = { 0.2 * size, size * span(j + 7, 0.6, 1.1), 0.1 },
				grow = 0.35, life = span(j + 3, 0.7, 1.1), tone = tone, spin = 0.4 })
		end
	end

	-- 1. low behind them: he and his three pets fly toward the gate, small and dark before the eye of the storm that has come up behind it
	local AHEAD = { V(-10, 3, -8), V(11, -1.5, -4), V(2, 8, -17) } -- none between him and the lens
	local function crane(real: number)
		beat("crane", real, { Mm = { 20, 22 }, Hand = 0.15,
			Cam = if calm then rel(3, 1, 27) else { rel(11, -7, 19), rel(4, -1, 24), rel(1, 2, 27) }, Look = if calm then rel(0, 1, -30) else { rel(-1, 1, -10), rel(0, 1, -30), rel(0, 0.5, -50) } }, function()
			K.light(0.5) -- his edges, from behind and above; there from the first picture on, for a lamp switched on this far from the hub takes a second to come
			evening(0, -60, { 0, 5 }, { 36, 14 }, { Shafts = { { V(-10, 150, -620), V(-30, 40, -40), 130, 0.6 }, { V(60, 170, -620), V(60, 40, -90), 120, 0.45 } }, Mist = { { V(-150, 14, -330), V(150, 14, -330), 54, 0.8 }, { V(-130, 14, -165), V(130, 14, -165), 44, 0.7 }, { V(-90, 6, -60), V(90, 6, -60), 24, 0.6 } } })
			x.pose(FallPoses.soar, 0.05)
			x.wings("fly")
			F.Flail = 0.08
			-- thin clouds by the camera's way up and across the player's way
			for i, q in { { 30, 34, 0, 26 }, { -30, 32, -6, 30 }, { 36, 74, -40, 22 }, { -34, 82, -60, 24 }, { -44, 46, -150, 44 }, { 46, 40, -190, 40 } } do
				S.Puff(i, CFrame.new(q[1], q[2], q[3]) * CFrame.Angles(0, i, 0), q[4], SOFT)
			end
		end, function(s, u, dt)
			me.P = V(0, 58 + 1.4 * sin(s * 1.5), -34 * s)
			K.lamp.CFrame = SP * CFrame.new(me.P + V(7, 9, -7))
			me.R = lean(66, rad(7) * sin(s * 1.3))
			K.fly(AHEAD, s)
		end, {
			{ 0.8, function()
				K.far(V(96, 250, -700), V(60, 10, -690))
			end }, { 0, "BedSky", { FadeIn = 0.4 } }, { 0, "CueCalm" }, { 0.02, "WhooshLow", { Volume = 0.6 } }, { 0.3, "GlideWind", { Volume = 0.3 } },
			{ 0.7, "PetGreet", { Volume = 0.3, Pitch = 1.3 } }, { 0.9, "WhooshBy", { Volume = 0.35, Pitch = 0.9 } }, { 1.15, "PetGreet", { Volume = 0.3, Pitch = 1.5 } },
		})
	end

	-- 2a. from ahead: the wings cough, smoke, flap at nothing. He looks at the lens. Then he is not in the picture any more
	local BEHIND = { V(-6.5, 2.6, 6), V(7, 0.4, 7.5), V(-0.5, 6.2, 11) }
	local function spent(real: number)
		local COUGH, HANG, DROP = 0.3, 0.78, 1.2
		local AT = V(0, 150, 0)
		local TURN = CFrame.Angles(0, PI, 0) -- the lens looks down the canyon, so they fly toward it
		local function eye(): Vector3
			return SP * (AT + V(4.4, -3.6, 14.6))
		end
		beat("spent", real, { Lamp = AT + V(9, 2, 7), Mm = { 30, 35 }, Hand = 0.3, Roll = { -3, 2 }, Cam = eye, Look = AT + V(0, 1, 0) }, function()
			evening(0.15, -200, { -17, 25 }, { 116, 20 }, { Shafts = { { AT + V(-40, 90, -160), AT + V(-14, -10, 2), 70, 0.5 } } })
			K.turn(TURN)
			x.pose(FallPoses.soar, 0.05)
			x.wings("fly")
			K.light(0.4) -- on his face, from one side, as the low sun
			K.lamp.CFrame = SP * CFrame.new(AT + V(9, 2, 7))
		end, function(s, u, dt)
			local lost = smooth((s - COUGH) / (HANG - COUGH))
			me.P = AT + V(0, 0.8 * lost, -7 * (1 - out3(s / HANG)))
			me.R = TURN * lean(62 - 58 * lost, still * rad(8) * sin(22 * s) * (if s > COUGH and s < HANG then 1 else 0))
			K.fly(BEHIND, s)
			local d = math.max(s - DROP, 0)
			me.P -= UP * (14 * d + 190 * d * d)
		end, {
			{ 0, "GlideWind", { Volume = 0.3 } }, { COUGH - 0.05, "WingFlap", { Volume = 0.7, Pitch = 0.7 } }, { COUGH, function()
				x.wings(nil)
				x.pose("sputter", 0.12)
			end }, { COUGH + 0.22, "WingFlap", { Volume = 0.6, Pitch = 0.6 } }, { COUGH + 0.42, "WingFlap", { Volume = 0.5, Pitch = 0.5 } }, { HANG - 0.1, "GlideWind", { Stop = true, FadeOut = 0.15 } }, { HANG, function()
				x.pose("startled", 0.1, out3)
				x.gaze(eye)
				K.sweat(6)
			end }, { HANG, "Hush", { For = DROP - HANG, To = 0.05 } }, { HANG + 0.12, K.petCry(1, 0.35, 1.1) }, { DROP, "WhooshFast", { Volume = 0.9, Pitch = 1.2 } }, { DROP, function()
				x.pose("flail", 0.08)
				F.Flail = 0.8
				burst(AT - UP * 2, SMOKE, 6, 1.6, 6)
			end }, { DROP + 0.1, K.petCry(2, 0.45, 1.1) }, { DROP + 0.2, K.petCry(3, 0.45, 1.1) },
		})
		for k = 0, 4 do -- coughs of smoke out of both wings
			more({ { COUGH + 0.1 * k, function()
				for side = -1, 1, 2 do
					B.Add("Lump", { v = me.P + V(2.4 * side, 1.4, -1.6), vel = V(5 * side, 7, -9), drag = 1.4, size = { 0.3, span(k + side, 0.9, 1.4), 0.1 }, life = 0.7, tone = SMOKE, spin = 0.4 })
				end
			end } })
		end
	end

	-- 2b. from behind him: shooting stars, and among them what this section throws; he slips past one, the next has his wing
	local STARS = { { 34, 0.1, -26 }, { -46, 0.28, 10 }, { 60, 0.42, -60 }, { -22, 0.55, -50 }, { 88, 0.7, -20 }, { -80, 0.85, -70 }, { 24, 1, 30 } } -- how far aside, the second they are level with him, how far ahead then
	local function shower(real: number)
		local HIT = 0.72 * real
		local WAY = V(-0.16, -0.5, 0.85).Unit
		local AT = V(0, 150, 0)
		local function level(aside: number, when: number, ahead: number, s: number): Vector3
			return AT + V(aside, 4, ahead) + WAY * (170 * (s - when))
		end
		beat("shower", real, { Lamp = AT + V(8, 7, 5), Mm = { 24, 28 }, Hand = 0.6, Roll = { 0, -6 }, Cam = { rel(7, -4, 24), rel(6, -5, 21) }, Look = { rel(-1, 7, -30), rel(-1, 8, -30) } }, function()
			-- they come out of the storm's eye, down over us
			evening(0.2, -200, { 4, 27 }, { 9, 28 }, { Shafts = { { AT + V(30, 130, -240), AT + V(-10, -20, -10), 110, 0.55 } }, Near = "fall" })
			K.turn(CFrame.identity)
			fire.Cut()
			x.pose(FallPoses.soar, 0.05)
			x.wings("fly")
			K.light(0.3)
		end, function(s, u, dt)
			local slip = smooth((s - 0.3 * real) / 0.25) * (1 - smooth((s - 0.55 * real) / 0.2))
			local d = math.max(s - HIT, 0)
			me.P = AT + V(-7 * slip - 14 * d, -3 * slip - 90 * d * d, 0)
			me.R = lean(64 - 40 * smooth(d / 0.2), rad(38) * slip) * CFrame.Angles(0, -still * 13 * d, 0)
			K.fly(K.WIDE, s, K.BLOWN, smooth(d / 0.3))
			K.lamp.CFrame = SP * CFrame.new(me.P + V(8, 7, 5))
			for j, q in STARS do
				fire.Rock(j, level(q[1], q[2] * real, q[3], s), WAY, 0.8 + 0.25 * (j % 3))
			end
			for j = 2, 7 do
				K.throw(j, level(span(j, -40, 44), span(j + 9, 0.2, 1) * real, span(j + 4, -20, 20), s), CFrame.Angles(5 * s + j, 4 * s, j), 1)
			end
			if d <= 0 then
				K.throw(1, me.P + V(2.6, 1.4, 0) - WAY * 170 * (HIT - s), CFrame.Angles(9 * s, 7 * s, 0), 1.1)
			end
		end, {
			{ 0, "WhooshBig", { Volume = 0.6, Land = 0.3 * real } }, { 0.3 * real, "WhooshBy", { Volume = 0.8 } }, { 0.3 * real, function()
				x.pose(FallPoses.flinch, 0.12, out3)
			end }, { 0.42 * real, K.petCry(1, 0.35, 1) }, { 0.55 * real, function()
				x.pose(FallPoses.soar, 0.15)
			end }, { 0.55 * real, "WhooshBy", { Volume = 0.7, Pitch = 1.15 } }, { HIT, "Whack", { Volume = 1.1 } }, { HIT, "FeatherFlutter", { Volume = 0.8 } }, { HIT, { 1.5, 0.35 } }, { HIT, function()
				x.hitstop(0.05)
				K.shatter(1, me.P + V(2.6, 1.4, 0), WAY * 60)
				x.shed(14)
				x.wings(nil)
				x.pose(FallPoses.arch, 0.04)
				F.Flail = 1
			end }, { HIT + 0.12, K.petCry(2, 0.45, 1.1) },
		})
	end

	-- 3. out of his own eyes: he falls on his back, the walls of the canyon close over him, and out of the bright eye above them his three pets come down after him,
	-- one after another
	local NOSE_DOWN = CFrame.Angles(-rad(76), 0, 0)
	local function dive(real: number)
		local ROUND = { { -5.5, 3.4 }, { 8, 0.6 }, { 1.5, 8 } } -- where in the picture they are (right, up)
		local TILT = 72 -- degrees over the horizon that he looks
		local function lens(): Vector3
			return SP * (me.P + me.R:VectorToWorldSpace(V(0, 1.6, -0.3)))
		end
		beat("dive", real, { Lamp = V(5, 165, 2), Mm = { 19, 22 }, Hand = 0.8, Cam = lens, Look = function(): Vector3
			return lens() + SP:VectorToWorldSpace(me.R.LookVector) * 40
		end }, function()
			evening(0.4, -60, { 0, 74 }, { 30, 66 }, { Shafts = { { V(-20, 330, -60), V(-10, 60, -16), 110, 0.6 }, { V(50, 330, -70), V(24, 70, -20), 90, 0.4 } }, Near = "fall" })
			fire.Off(true)
			K.turn(CFrame.identity)
			K.hidePets()
			K.eyes(true)
			x.gaze(nil)
			x.pose(FallPoses.soar, 0.02) -- (his arms are out of the picture: from here his sleeves were two black boards)
			x.wings(nil)
			F.Flail, F.Wind = 0.35, 70
			K.light(0.3)
			for i = 1, S.Puffs do -- clouds he falls past: they stand over him, dark at the edges of the light
				local a = i * 2.4
				S.Puff(i, CFrame.new(cos(a) * span(i, 26, 50), 172 - 9 * i, -18 + sin(a) * span(i + 3, 26, 50)) * CFrame.Angles(0, i, 0), span(i + 5, 18, 30), if i % 2 == 0 then STORM else SOFT)
			end
		end, function(s, u, dt)
			me.P = V(0, 156 - 34 * s - 22 * s * s, 0)
			me.R = CFrame.Angles(0, (0.25 - 0.5 * u) * SIDE, 0) * CFrame.Angles(rad(TILT) + 0.05 * sin(5 * s), 0, 0.05 * sin(4 * s))
			local face = CFrame.new(me.P) * me.R
			K.lamp.CFrame = SP * face * CFrame.new(5, 5, -8)
			for i = 1, n do
				local d = s - 0.08 - 0.14 * (i - 1)
				if d > 0 then
					local k = smooth(d / 1.15)
					local far = 95 - 80 * k
					local wide = 1 + 0.5 * (1 - k)
					local v = (face * CFrame.new(ROUND[i][1] * wide, 1.6 + ROUND[i][2] * wide, -far)).Position
					pet(i, v, CFrame.Angles(0, still * 2.4 * (1 - k) * (if i % 2 == 0 then -1 else 1) + PI, 0) * NOSE_DOWN)
				end
			end
		end, {
			{ 0, "CueChase" }, { 0, "FallWind", { Volume = 0.5 } }, { 0.05, "ClothRush", { Volume = 0.5 } }, { 0.14, "DiveWhoosh", { Volume = 0.8 } }, { 0.2, K.petCry(1, 0.4, 1.2) }, { 0.32, "WhooshFast", { Volume = 0.6 } }, { 0.5, "WhooshFast", { Volume = 0.6, Pitch = 1.15 } },
		})
	end

	-- 4. a breath slower, before him: his frightened face in the middle, his hand up to the first pet, the two others beside him (2026-12-29: from the
	-- side he hung at the picture's foot, his face turned away)
	local NEAR = { V(-4.4, 8.2, 0.5), V(8.2, 3.4, 1), V(-8.6, -1.6, 1) } -- where they are round him, clear of his wings
	local function reach(real: number)
		local PACE = 1.5
		beat("reach", real, { Lamp = V(10 * SIDE, 116, 8), Pace = PACE, Mm = { 28, 30 }, Hand = 0.25, Roll = { 4 * SIDE, -3 * SIDE }, Ease = "InOut", Soft = 0.3, Focus = function(): Vector3
			return SP * me.P
		end, Cam = { rel(3 * SIDE, 0.8, 19), rel(2 * SIDE, 0.4, 17) }, Look = { rel(0, 2.6, 0), rel(0, 2.4, 0) } }, function()
			evening(0.5, 100, { -8 * SIDE, 18 }, if quick then { 124 * SIDE, 22 } else { -26 * SIDE, 22 }, { Shafts = { { V(-30, 230, -300), V(-20, 80, -10), 110, 0.5 } }, Near = "fall" })
			K.eyes(false)
			K.turn(CFrame.identity)
			x.pose(FallPoses.reaching, 0.03)
			x.wings(nil)
			F.Flail, F.Wind = 0.35, 40
			K.light(0.5)
			for i = 1, S.Puffs do
				S.Puff(i, CFrame.new((if i % 2 == 0 then 1 else -1) * span(i, 24, 50), 128 - 9 * i, span(i + 3, -90, -30)) * CFrame.Angles(0, i, 0), span(i + 5, 14, 30), SOFT)
			end
			x.gaze(function(): Vector3? -- up to them, past the lens: his face stays in the picture
				return SP * (me.P + V(-2.5, 6, 8))
			end)
		end, function(s, u, dt)
			me.P = V(0, 112 - 52 * s, 0)
			me.R = CFrame.Angles(0, PI + 0.2 * SIDE, 0) * CFrame.Angles(rad(32) + 0.1 * sin(5 * s), 0, 0.1 * sin(4 * s))
			K.lamp.CFrame = SP * CFrame.new(me.P + V(10 * SIDE, 4, 8)) -- from one side
			for i = 1, n do
				local v = NEAR[i] - UP * (if i == 1 then 2 * smooth(u) else 0.8 * u) + V(0, 0.3 * sin(7 * s + i), 0)
				pet(i, me.P + v, CFrame.lookAt(v, V(0, 1.5, 6)).Rotation * CFrame.Angles(0.1 * sin(9 * s + i), 0, 0)) -- their eyes on him, their faces to the lens
			end
		end, {
			{ 0, "Hush", { For = real / PACE, To = 0.3 } }, { 0.03, "WhooshLow", { Volume = 0.6, Pitch = 0.6 } }, { 0.05, "Heartbeat", { Volume = 0.8 } }, { 0.25, "Heartbeat", { Volume = 0.9 } }, { 0.12, K.petCry(1, 0.3, 0.9) },
		})
		if quick then
			more({ { 0, "BedSky", { FadeIn = 0.2 } }, { 0, "CueChase" } })
		end
	end

	-- 5. from over them, the sea of cloud coming up. He has it, and all four turn as a star, holding on. The cloud rolls round the pets and
	-- they go through
	local function through(real: number)
		local IN = real - 0.42
		local FLOOR = 34
		local t0 = K.now()
		local function height(s: number): number
			return 100 - 34 * s - (92 - 34 * IN) * (s / IN) ^ 2
		end
		local function over(a: number, b: number, c: number): () -> Vector3
			return function(): Vector3
				return SP * V(a, math.max(height(clock(t0)) + b, FLOOR), c)
			end
		end
		local function spot(i: number, s: number): (Vector3, CFrame)
			local a = i * 2 * PI / 3 + still * 2.3 * s
			local r = 5.6 + 1.6 * (1 - out3(s / 0.35))
			return V(0, height(s), 0) + V(cos(a) * r, 0.4 * sin(4 * s + i), sin(a) * r), CFrame.Angles(0, PI / 2 - a, 0) * CFrame.Angles(-0.25, 0, 0.12 * sin(8 * s + i)) -- their noses to him
		end
		beat("through", real, { Lamp = V(3, 109, 3), Mm = { 24, 22 }, Hand = 0.7, Roll = { -6 * SIDE, 8 * SIDE }, Cam = { over(9 * SIDE, 19, 12), over(4 * SIDE, 21, 8) }, Look = function(): Vector3
			return SP * V(0, height(clock(t0)) - 1.5, 0)
		end }, function()
			evening(0.65, 9999, { 0, 60 }, { 78 * SIDE, 34 }, { Near = "fall" }) -- the light comes from one side over the clouds: each has its dark one
			x.gaze(nil)
			x.pose("belly", 0.1, out3)
			x.wings("flare")
			F.Flail, F.Wind = 0.15, 110
			K.light(0.4)
		end, function(s, u, dt)
			me.P = V(0, height(s), 0)
			S.Dawn(0.75 * smooth(s / IN)) -- what burns under the clouds shines up through them
			me.R = CFrame.Angles(0, -still * 2.3 * s, 0) * lean(86)
			K.lamp.CFrame = SP * CFrame.new(me.P + V(3, 9, 3))
			for i = 1, n do
				local v, turn = spot(i, s)
				pet(i, v, turn)
				local k = smooth((s - 0.42 * real) / (0.36 * real))
				if k > 0 then
					K.grip(i, v, 0.7 * s, k, 7, SOFT, CALM)
				end
			end
		end, {
			{ 0, function()
				K.ring(me.P, 12, 0.45, CFrame.identity, (look.rift :: Color3):Lerp(STORM, 0.5))
				B.Star(me.P + V(0, 3, 0), 12, 0.22)
				x.sfx("PetJoy", { Volume = 0.6 })
			end }, { 0, "ClothRush", { Volume = 0.6 } }, { 0.05, "WhooshBig", { Volume = 0.8, Land = IN - 0.05 } }, { 0.45 * real, "CloudCrackle", { Volume = 0.4 } }, { IN, "CloudHit", { Volume = 0.9 } }, { IN + 0.05, "HitSub", { Volume = 0.6 } }, { IN, { 1.1, 0.35 } }, { IN, function()
				burst(V(0, 12, 0), SNOW, 18, 5.5, 78)
			end },
		})
		for i = 1, n do
			more({ { IN + 0.05 * i, function()
				local v = spot(i, IN)
				burst(V(1.6 * v.X, 12, 1.6 * v.Z), SNOW, 9, 4.4, 62)
			end } })
		end
	end

	-- 6. out of the clouds' dark underside, each pet rolled up in one. The air begins to burn: one, two, three, then he. The lens is ahead of
	-- them, then they are faster than it: four stars go down toward the light
	local DOWN = V(-0.34 * SIDE, -0.9, -0.24).Unit
	local LIT = { [0] = 0.74, 0.26, 0.42, 0.58 }
	local BESIDE = { V(-10, 7, -6), V(11, 9, -3), V(1, 14, 10) }
	local function ignite(real: number)
		local SPEED = if calm then 50 else 165
		local PASS = real - 0.5
		local FROM = V(30 * SIDE, 6, 20)
		local t0 = K.now()
		local lit: { [number]: boolean } = {}
		local function at(s: number): Vector3
			return FROM + DOWN * SPEED * s
		end
		beat("ignite", real, { Mm = { 25, 30 }, Hand = 0.8, Roll = { 6 * SIDE, -9 * SIDE }, Cam = function(): Vector3
			local s = clock(t0)
			local late = if calm then 0 else math.max(s - PASS, 0)
			local along = at(math.min(s, if calm then s else PASS)) + DOWN * SPEED * 0.12 * (1 - exp(-late / 0.12))
			return SP * (along + V(17 * SIDE, -9, 25):Lerp(V(13 * SIDE, -1, 22), smooth(s / PASS)))
		end, Look = function(): Vector3
			return SP * (me.P + V(0, 5, 1))
		end }, function()
			K.loose()
			-- the hole they have fallen through shines behind them; from here on it is their own fire that lights them
			K.air({ Storm = 0.75, Eye = { -36 * SIDE, 46 }, Sun = { -40 * SIDE, 48 }, Shafts = { { FROM + V(-30 * SIDE, 110, -50), FROM + V(-10 * SIDE, -60, -10), 90, 0.6 } }, Near = "fall" })
			S.Wads0()
			B.Cut(true)
			fire.Cut()
			S.Layout("fall")
			S.Dark(9999)
			S.Rift(0.35)
			K.light(0)
			x.gaze(nil)
			x.pose(FallPoses.arch, 0.03)
			x.wings("ride")
			F.Flail, F.Wind = 0.8, 0.7 * SPEED
			for i = 1, 4 do -- the underside they come out of
				S.Puff(i, CFrame.new(FROM.X + 46 * cos(i * PI / 2 + 0.6), 30 + 4 * (i % 2), FROM.Z + 46 * sin(i * PI / 2 + 0.6)) * CFrame.Angles(0, i, 0), 96, STORM)
			end
			for i = 1, 14 do
				local a, r = i * 2.4, span(i, 12, 58)
				S.Wad(i, CFrame.new(FROM.X + r * cos(a), 21 + 5 * (i % 3), FROM.Z + r * sin(a)) * CFrame.Angles(i, i, 0), span(i + 3, 20, 30), if i % 3 == 0 then PALE else STORM)
			end
			for i = 5, S.Puffs do -- and past others on the way down, never through the lens
				S.Puff(i, CFrame.new(at(0.15 * i) + V(-SIDE * span(i, 34, 60), 0, span(i + 5, -60, -20))) * CFrame.Angles(0.2, i, 0.2), span(i + 5, 24, 40), if i % 2 == 0 then PALE else STORM)
			end
			for i = 15, 28 do
				local a = i * 1.9
				S.Wad(i, CFrame.new(at(0.1 * (i - 13)) + V(cos(a) * 30 - 16 * SIDE, 0, sin(a) * 30 - 22)) * CFrame.Angles(i, i, 0), span(i, 3, 8), STORM)
			end
			burst(FROM, { cold = { PALE, STORM } }, 14, 4.5, -90)
		end, function(s, u, dt)
			me.P = at(s)
			S.Dawn(0.7 * smooth((u - 0.1) / 0.8)) -- toward the light under the clouds
			local own = smooth((s - LIT[0]) / 0.18)
			me.R = CFrame.lookAt(Vector3.zero, DOWN, UP) * CFrame.Angles(-rad(70) + still * 5 * (1 - own) * (LIT[0] - math.min(s, LIT[0])), 0, 0.16 * sin(9 * s))
			K.blaze.CFrame = SP * CFrame.new(me.P - 4 * DOWN)
			K.blazeLight.Brightness = 3 * own
			for i = 0, n do
				local v = if i == 0 then me.P - 2 * DOWN else me.P + BESIDE[i] * V(SIDE, 1, 1) + V(sin(3 * s + i), sin(4 * s + 2 * i), cos(3 * s + i)) * still
				if i > 0 then
					K.cloud(i, v, CFrame.Angles(3 * s + i, 2 * s, s))
				end
				local k = s - LIT[i]
				if k > 0 then
					fire.Body(i, v, DOWN, if i == 0 then 1.05 else 1.5, smooth(k / 0.18))
					if not lit[i] then
						lit[i] = true
						B.Star(v, if i == 0 then 20 else 14, 0.2)
						x.sfx("FireWings", { Volume = if i == 0 then 0.9 else 0.6, Pitch = if i == 0 then 0.7 else 0.9 + 0.12 * i })
					end
				end
			end
		end, {
			{ 0, "WhooshBig", { Volume = 0.7 } }, { 0, "FallWind", { Volume = 0.6, Pitch = 1.1 } }, { LIT[1], { 0.5, 0.2 } }, { LIT[2], { 0.5, 0.2 } }, { LIT[3], { 0.6, 0.2 } }, { LIT[0], { 1.2, 0.35 } }, { LIT[0], "HitBoom", { Volume = 0.6, Pitch = 1.2 } }, { LIT[0] - 0.02, function()
				x.pose(FallPoses.brace, 0.1, out3)
				F.Flail = 0.5
			end }, { PASS, "WhooshBy", { Volume = 0.9, Pitch = 0.85 } },
		})
	end

	if quick then
		reach(0.66)
		ignite(1.3)
	else
		crane(1.4)
		if which == 2 then
			shower(1.7)
		else
			spent(1.65)
		end
		if not calm then -- (Reduced Motion: he falls away and is caught; the two shots that rush down with them are left out)
			dive(1.3)
		end
		reach(0.84)
		if not calm then
			through(1.4)
		end
		ignite(1.45)
	end
end

return M
