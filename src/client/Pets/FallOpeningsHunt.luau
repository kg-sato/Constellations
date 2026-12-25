--!strict
-- FallOpeningsHunt (2026-12-23): opening 3 of the fall film (Pets/FallOpenings, docs/FILM_VARIETY.md section 1). It begins in the middle of a
-- chase: walls of black cloud race by, hands shoot out of them, far ahead the round light of the evening gets smaller; it was his mouth.
--   Add(K, O, quick)   lays its beats. K = FallFilm's helpers, O = FallOpenings' own things (copies, light, the giant)
local RGB, WHITE = Color3.fromRGB, Color3.new(1, 1, 1)
local rad, sin, cos, clamp, exp, PI = math.rad, math.sin, math.cos, math.clamp, math.exp, math.pi

local function V(x: number, y: number?, z: number?): Vector3
	return Vector3.new(x, y or 0, z or 0)
end
local function D(x: number, y: number?, z: number?): Vector3 -- degrees
	return Vector3.new(x, y or 0, z or 0) * rad(1)
end

-- his own body in this one, as in FallPoses: arms + x forward and up, knees - bend
local POSES: { [string]: { [string]: Vector3 } } = {
	-- the hunt: flat out, a look back under his arm, the brakes, thrown aside by the hand's wind
	dash = { Waist = D(10), Neck = D(50), LArm = D(-30, 0, -14), RArm = D(-30, 0, 14), LElbow = D(10), RElbow = D(10), LLeg = D(-8, 0, -4), RLeg = D(-14, 0, 4), LKnee = D(-8), RKnee = D(-22) },
	under = { Waist = D(-18, -14), Neck = D(-62, 26), LArm = D(96, 0, -84), RArm = D(-20, 0, 24), LElbow = D(20), RElbow = D(20), LLeg = D(16, 0, -10), RLeg = D(-14, 0, 8), LKnee = D(-40), RKnee = D(-14) },
	brakes = { Waist = D(-16), Neck = D(16), LArm = D(88, 0, -54), RArm = D(88, 0, 54), LElbow = D(22), RElbow = D(22), LLeg = D(66, 0, -26), RLeg = D(56, 0, 28), LKnee = D(-24), RKnee = D(-34) },
	below = { Waist = D(-24, 12), Neck = D(-30), LArm = D(74, 0, -20), RArm = D(92, 0, 8), LElbow = D(14), RElbow = D(4), LLeg = D(16, 0, -18), RLeg = D(-26, 0, 16), LKnee = D(-64), RKnee = D(-30) },
}
local CUP = CFrame.fromMatrix(Vector3.zero, V(0, 0, -1), V(1), V(0, -1)) -- a hand held out flat: the palm up, the fingers to the right
local SPEED = 170 -- studs a second the walls race by
local MOUTH = 14 -- the giant's size at the end of the way
local LINE = 5 -- where his teeth meet, in his own units

local M = {}

function M.Add(K: any, O: any, quick: boolean)
	local x, S, B, A, F, me, n, look = K.x, K.S, K.B, K.A, K.F, K.me, K.n, K.look
	local smooth, out3, span, rel, beat = K.smooth, K.out3, K.span, K.rel, K.beat
	local STORM, DEEP = look.storm :: Color3, look.deep :: Color3
	local function pale(k: number): Color3
		return STORM:Lerp(WHITE, k)
	end
	local WALL = { pale(0.34), pale(0.2), pale(0.44) }
	local BLACK = DEEP:Lerp(STORM, 0.4)
	local CRUMBS = { cold = { pale(0.3), pale(0.1) } }
	local EVENING = { RGB(196, 92, 122), RGB(255, 134, 74), RGB(255, 190, 92), RGB(255, 238, 190) } -- the light at the end, from its edge to its heart
	local WARM = RGB(255, 186, 110)
	local EMBER = RGB(255, 158, 104) -- the walls near it
	local LIGHT = { ClockTime = 12, GeographicLatitude = -45, Brightness = 1.5, Ambient = pale(0.25), OutdoorAmbient = pale(0.4), ExposureCompensation = 0, Density = 0.2, Color = STORM, Decay = DEEP }
	local PITCH = { ClockTime = 12, GeographicLatitude = -45, Brightness = 0, Ambient = STORM, OutdoorAmbient = STORM, ExposureCompensation = 0, Density = 0.2, Color = DEEP, Decay = DEEP } -- the light is out
	local DUSK = { Tint = WHITE:Lerp(WARM, 0.12), Contrast = 0.08, Saturation = 0.04, In = 0.05 }

	-- the way out: three rings of lumps, the inner one the hole's own edge, and the evening in it, built up in steps like a low sun
	local rim: { { it: any, a: number, base: number, z: number, w: number } } = {}
	for i, q in { { 46, 27, 0 }, { 64, 52, -14 }, { 86, 92, -4 } } do
		for j = 1, 9 do
			table.insert(rim, { it = O.Lump(i + j, if i == 1 then BLACK else pale(0.1 * i - 0.1)), a = 2 * PI * (j + 0.5 * i) / 9, base = q[2], z = q[3], w = q[1] / 10 })
		end
	end
	local sun: { { it: any, y: number, w: number, h: number, z: number } } = {}
	for i, r in { 48, 37, 26, 15 } do
		local rows = 11 - 2 * i
		for j = 1, rows do
			local y = r * ((2 * j - 1) / rows - 1)
			table.insert(sun, { it = O.Piece(nil, Vector3.zero, K.glow(EVENING[i]), true), y = y, w = 2 * math.sqrt(r * r - y * y), h = 2 * r / rows, z = 1.8 * i })
		end
	end
	-- `d` studs ahead the light, `r` = how wide the hole; `out` 0..1 = the ring blown apart
	local function way(d: number, r: number, out: number?)
		local o = out or 0
		for i, q in rim do
			if o >= 1 then
				O.Away(q.it)
				continue
			end
			local a, far = q.a + 0.4 * o, r + q.base + o * span(i, 90, 170)
			O.Put(q.it, CFrame.new(cos(a) * far, 60 + sin(a) * far, 40 - d + q.z + o * span(i + 40, 10, 70)) * CFrame.Angles(0, 0, a + PI / 2) * CFrame.Angles(o * span(i + 9, -2, 2), 2.1 * i, 0), Vector3.one * q.w * (1 - 0.55 * o))
		end
	end
	local function light(d: number, on: boolean)
		for _, q in sun do
			if on then
				O.Put(q.it, CFrame.new(0, 60 + q.y, -d - 14 + q.z), V(q.w, q.h, 5))
			else
				O.Away(q.it)
			end
		end
	end
	-- the giant whose mouth it was; and copies of his jaws, black before the light: `k` = 0 out of it, 1 shut
	local function giant(d: number)
		O.Giant(V(0, 60 - LINE * MOUTH, -d - 3.4 * MOUTH), MOUTH, 0)
	end
	local jaws: { { it: any, from: number, up: number } } = {}
	A.Place(K.SP, 1) -- at his own size, to copy them from
	for name, q in { TeethTop = { 46, 0 }, TeethLow = { -36, 1.75 }, Jaw = { -36, 1.75 } } do
		local p = A.model:FindFirstChild(name, true)
		if p and p:IsA("BasePart") then
			table.insert(jaws, { it = O.Piece(p, K.SP:PointToObjectSpace(p.Position), DEEP), from = q[1], up = q[2] })
		end
	end
	local function bite(d: number, k: number)
		local at = CFrame.new(0, 60 - LINE * MOUTH, -d - 3.4 * MOUTH) * CFrame.Angles(0, PI, 0)
		for _, q in jaws do
			O.Put(q.it, at * CFrame.new(0, q.up * MOUTH + q.from * (1 - k), 0), Vector3.one * MOUTH)
		end
	end
	local function noBite()
		for _, q in jaws do
			O.Away(q.it)
		end
	end

	-- the walls: 48 lumps on a screw round the way he flies, their round side in, and boards behind them that shut the gaps. From z0 on
	-- `long` studs of them, `gone` = how far they have come by, `d` = how far ahead the light is that shines on them; they grow in and out at
	-- the ends
	local walls: { { it: any, a: number, r: number, w: number, at: number, c: Color3, warm: number } } = {}
	for i = 1, 48 do
		local w = span(i + 50, 60, 80)
		walls[i] = { it = O.Lump(i, WALL[i % 3 + 1]), a = i * 2.399963, r = 31 + 0.6 * w, w = w / 10, at = (i - 1) / 48, c = WALL[i % 3 + 1], warm = 0 }
	end
	local boards: { any } = {}
	for i = 1, 5 do
		boards[i] = O.Piece(nil, Vector3.zero, BLACK)
	end
	local function tunnel(z0: number, long: number, gone: number, d: number?)
		for _, q in walls do
			local z = (q.at * long + gone) % long
			local k = q.w * math.max(smooth(z / 34) * smooth((long - z) / 34), 0.02)
			O.Put(q.it, CFrame.new(q.r * cos(q.a), 60 + q.r * sin(q.a), z0 + z) * CFrame.Angles(0, 0, q.a + PI / 2) * CFrame.Angles(0, 3 * q.a, 0), Vector3.one * k)
			local warm = math.floor(10 * (if d then clamp(1 - (z0 + z + d) / 260, 0, 0.8) else 0)) / 10
			if warm ~= q.warm then
				q.warm = warm
				q.it.p.Color = q.c:Lerp(EMBER, warm)
			end
		end
		for i, b in boards do
			if i < 5 then
				local turn = i * PI / 2
				O.Put(b, CFrame.new(86 * cos(turn), 60 + 86 * sin(turn), z0 + 0.5 * long) * CFrame.Angles(0, 0, turn), V(4, 176, long + 120))
			elseif not d then
				O.Put(b, CFrame.new(0, 60, z0 + long + 60), V(176, 176, 4)) -- the way they came
			else
				O.Away(b)
			end
		end
	end
	local function noTunnel()
		for _, q in walls do
			O.Away(q.it)
		end
		for _, b in boards do
			O.Away(b)
		end
	end
	local owed, crumb = 0, 0
	local function soot(dt: number, z: number, rate: number) -- crumbs of them, near enough to the lens to feel the speed
		owed += dt * rate
		while owed >= 1 do
			owed -= 1
			crumb += 1
			local a, r = crumb * 2.4, span(crumb, 9, 24)
			B.Add("Lump", { v = V(r * cos(a), 60 + r * sin(a), z), vel = V(0, 0, SPEED * 1.15), size = { 1, span(crumb + 5, 1.6, 4.4), 1 }, grow = 0.1, life = 1.3, tone = CRUMBS, spin = 0.5 })
		end
	end
	local function flutter(s: number): Vector3 -- never quite straight: he throws himself from side to side
		return V(2.6 * sin(3.1 * s) + 1.2 * sin(7.3 * s), 1.8 * sin(4.3 * s + 1) + 0.7 * sin(9.1 * s))
	end
	local AHEAD = { V(-7, 2.6, -12), V(7.6, -2.4, -10), V(0.4, 6, -15) } -- the pets before him
	local function pack(form: { Vector3 }, s: number, k: number?)
		for i = 1, n do
			K.pet(i, V(0, 60) + form[i] + V(1.2 * sin(6 * s + 2 * i), 1.1 * sin(7.5 * s + 1.7 * i), 1.4 * sin(4 * s + i)) * (k or 1), CFrame.Angles(0.16 * sin(9 * s + i), 0.12 * sin(5 * s + 2 * i), 0.3 * sin(6 * s + 1.4 * i)))
		end
	end
	local function dark()
		O.Layout("none")
		S.Dark(9999)
		S.Puffs0(DEEP)
		S.Light("storm", 0)
		O.Light(LIGHT)
	end
	local gone = 0 -- studs flown

	-- 1. in the middle of it, from ahead, back over them: black walls race by, a hand out of the left one, one out of the right, shut like
	-- gates, each a little nearer to his feet
	local function gates(real: number)
		local HIT = { { 0.7, -1, 50, 3 }, { 1.15, 1, 40, -4 }, { 1.6, -1, 32, 2 } } -- when (the clouds open before the first), out of which wall, how far behind him, how high
		local list: { { any } } = {
			{ 0, "BedStorm", { FadeIn = 0.1 } }, { 0, "CueDread" }, { 0, "GlideWind", { Volume = 0.55, Pitch = 1.35 } }, { 0.1, "WhooshBy", { Volume = 0.6 } }, { 0.3, "MonsterGrowl", { Volume = 0.6, Pitch = 0.9 } }, { 0.82, function()
				x.pose(POSES.under, 0.14)
			end }, { 0.95, K.petCry(2, 0.3, 1) }, { 1.38, function()
				x.pose(POSES.dash, 0.12, out3)
				K.sweat(6)
			end }, { 1.4, "WingFlapBig", { Volume = 0.4, Pitch = 1.25 } }, { 1.68, K.petCry(3, 0.35, 1) },
		}
		for i, q in HIT do
			table.insert(list, { q[1] - 0.14, "WhooshFast", { Volume = 0.6, Pitch = 0.8 + 0.05 * i } })
			table.insert(list, { q[1], "HitBoom", { Volume = 0.45 + 0.07 * i, Pitch = 0.95 + 0.05 * i, For = 1, FadeOut = 0.7 } })
			table.insert(list, { q[1], "Whack", { Volume = 0.4 + 0.05 * i } })
			table.insert(list, { q[1], { 0.6 + 0.2 * i, 0.25 } })
			table.insert(list, { q[1] - 0.12, function() -- the wall bursts where it comes through
				for j = 1, 7 do
					B.Add(if j % 3 == 0 then "Boom" else "Lump", { v = V(34 * q[2], 60 + q[4] + span(j + i, -14, 14), q[3] - 18), vel = V(-q[2] * span(j, 30, 70), span(j + 3 * i, -24, 24), SPEED * 0.8), size = { 2, span(j + 7, 5, 10), 0.5 }, grow = 0.25,
						life = 0.7, tone = CRUMBS, spin = 0.5 })
				end
			end })
		end
		beat("gates", real, { Mm = { 21, 22 }, Hand = 0.6, Roll = { 3, -4 }, Cam = { rel(-4, 2.2, -27), rel(2.5, 0.6, -24) }, Look = { rel(0.5, 0, 14), rel(0, 0.4, 10) }, Grade = DUSK }, function()
			dark()
			K.show(A.model, false)
			x.pose(POSES.dash, 0.05)
			x.wings("fly")
			x.gaze(nil)
			F.Flail = 0.08
		end, function(s, u, dt)
			gone += SPEED * dt
			tunnel(-76, 330, gone)
			soot(dt, -60, 20)
			local dodge = 0
			for i, q in HIT do
				local d = s - q[1] + 0.14
				if d > 0 then
					dodge += (if i % 2 == 0 then -1 else 1) * 3.4 * smooth(d / 0.14) * exp(-3 * d)
				end
				if d > 0 and not (HIT[i + 2] and s > HIT[i + 2][1] - 0.14) then
					local k, shut = 5.2, smooth((d - 0.1) / 0.09)
					local wrist = q[2] * (5.2 * k + 100 * (1 - out3(d / 0.14)))
					K.hand((i - 1) % 2 + 1, CFrame.new(wrist, 60 + q[4], q[3] + SPEED * math.max(d - 0.16, 0)) * CFrame.Angles(0, 0, q[2] * PI / 2), k, 0.06 + 0.76 * shut, shut, 0.5 * (1 - shut))
				end
			end
			me.P = V(0, 60) + flutter(s + 3) * 0.7 + V(0, dodge)
			me.R = K.lean(80 + 8 * dodge / 3.4, 0.35 * sin(3 * s))
			pack({ V(-8, 3.4, -9), V(8.6, -2.6, -7.5), V(1, 7.4, -4) }, s)
			O.Lamp(me.P + V(0, 3, -13), WARM, 0.55)
		end, list)
	end

	-- 2. from behind him: a small round light far ahead, all four fly for it, and it gets smaller. Black teeth come into it from above and
	-- below and shut it. Dark. Then lightning shows whose they are. SHUT = when; `from` = how far he still has to go; `hole` = how wide the
	-- light is, step by step; `take` = when the hand comes for the pets (the whole fight against the breath takes them itself)
	local function jaw(real: number, SHUT: number, from: number, hole: { number }, take: number)
		local FLASH = SHUT + 0.26
		local t0 = K.now()
		local GAP = 52 -- how far before the light he comes to a stand
		local bang = false
		local caught = if quick or K.fight ~= 2 then take else nil
		local list: { { any } } = {
			{ math.max(SHUT - 1.5, 0), "RiserShort", { Volume = 0.6, Land = math.min(SHUT, 1.5) } }, { SHUT - 0.04, function()
				x.pose(POSES.brakes, 0.1, out3)
				x.wings("flare")
				S.Streaks(0)
			end }, { SHUT, "GlideWind", { Stop = true, FadeOut = 0.12 } }, { SHUT, "HitBoom", { Volume = 1.1 } }, { SHUT, "TeethClack", { Over = true } }, { SHUT, "Whack", { Volume = 0.9 } }, { SHUT, "RockDebris", { Volume = 0.6 } }, { SHUT, { 2, 0.4 } }, { SHUT, function()
				O.Light(PITCH)
				S.Sky(look.night) -- its pictures take a quarter of a second to come
			end }, { SHUT + 0.03, "Hush", { For = FLASH - SHUT - 0.03, To = 0.05 } }, { FLASH, function()
				bang = true
				O.Storm(-60)
				K.strike(1)
				O.Lamp(V(5, 66, 10), look.bolt, 0.3)
				S.Bolt(V(-190, 420, -330), V(-150, 0, -300), 8)
				S.Bolt(V(210, 420, -330), V(170, 0, -300), 8)
				K.sweat(7)
				A.Set({ eyes = 0, mouth = 0, fists = 0, clench = 0, look = Vector2.new(0, -0.8) })
				x.gaze(function(): Vector3?
					return K.SP * V(0, 101, -50)
				end)
			end }, { FLASH, "HitThunder2", { Volume = 1, For = 2, FadeOut = 1.5 } }, { FLASH, "RainLoop", { Volume = 0.4 } }, { FLASH + 0.12, "HitBraam", { Volume = 0.9, For = 1.8, FadeOut = 1.3 } }, { FLASH + 0.12, { 0.8, 0.5 } },
			{ FLASH + 0.25, K.petCry(2, 0.35, 0.9) }, { FLASH + 0.3, "MonsterGrowl", { Volume = 0.7, Pitch = 0.85 } },
		}
		for i = 2, #hole do
			local t = SHUT * (i - 1) / #hole
			table.insert(list, { t, "HitSub", { Volume = 0.5 + 0.1 * i, Pitch = 1.15 - 0.08 * i } })
			table.insert(list, { t, { 0.4 + 0.2 * i, 0.2 } })
		end
		if caught then
			local grab: { { any } } = { { -0.02, "WhooshBig", { Volume = 0.8, Land = 0.28 } }, { 0.32, "HitBoom", { Volume = 0.8 } }, { 0.32, "Whack", { Volume = 0.6 } }, { 0.32, { 1.1, 0.35 } }, { 0.34, K.petCry(3, 0.5, 0.9) }, { 0.32, function()
				K.gust(V(-6, 57, 6), V(0, 8, 14), 30, 8, 3.4, 0.6)
				x.pose(POSES.below, 0.14, out3)
				x.wings("fly")
			end } }
			for _, c in grab do
				table.insert(list, { caught + c[1], c[2], c[3] })
			end
		end
		beat("jaws", real, { Mm = { 22, 23 }, Hand = 0.4, Ease = "Linear", Cam = function(): Vector3
			local s = K.clock(t0)
			return K.SP * (V(5 - 2.5 * s, 65 + 0.6 * s, 25 - 3.5 * s):Lerp(V(6, 51, 62), smooth((s - SHUT - 0.02) / 0.6)) + V(-1, 0.4, 3) * math.max(s - SHUT - 0.55, 0))
		end, Look = function(): Vector3
			return K.SP * V(0, 60, -60):Lerp(V(0, 80, -52), smooth((K.clock(t0) - SHUT - 0.02) / 0.6))
		end, Grade = DUSK }, function()
			dark()
			K.noHand(1)
			K.noHand(2)
			K.show(A.model, false)
			S.Streaks(0.8)
			x.pose(POSES.dash, 0.05)
			x.wings("fly")
			x.gaze(nil)
			F.Flail = 0.08
		end, function(s, u, dt)
			local go = clamp(s / SHUT, 0, 1)
			local d = GAP + from * (1 - go) ^ 1.25
			local v = SPEED * (1 - smooth((s - SHUT + 0.05) / 0.12))
			gone += v * dt
			local r = hole[1]
			for i = 2, #hole do
				r -= (hole[i - 1] - hole[i]) * out3((s - SHUT * (i - 1) / #hole) / 0.12)
			end
			way(d, r, smooth((s - FLASH) / 0.55) ^ 0.7)
			local k = 0.5 * smooth((s - SHUT + 0.66) / 0.5) + 0.5 * clamp((s - SHUT + 0.12) / 0.12, 0, 1) ^ 2
			if not bang then
				tunnel(-262, 320, gone, d)
				soot(dt * v / SPEED, -170, 16)
				light(d, k < 0.97)
				bite(d, k)
				O.Lamp(me.P + V(0, 4, -12), WARM, if s < SHUT then 0.55 else 0)
			else
				noBite()
				noTunnel()
				giant(d)
				A.Set({ eyes = out3((s - FLASH - 0.12) / 0.14) })
			end
			local stop = smooth((s - SHUT + 0.04) / 0.16)
			me.P = V(0, 60, -7 * go) + flutter(s + 1) * 0.35 * (1 - stop) + V(0, 0.5 * sin(3 * s), 3 * out3((s - SHUT) / 0.3))
			me.R = K.lean(82 - 88 * stop, 0.14 * sin(5 * s) * (1 - stop))
			for i = 1, n do
				local a, b = AHEAD[i], ({ V(-8, 1, 2.5), V(6.4, -3.6, 1), V(-2.6, 6.6, 3) })[i]
				K.pet(i, me.P + a:Lerp(b, stop) + V(0.8 * sin(6 * s + 2 * i), 0.8 * sin(7 * s + i), 0) * (1 - 0.6 * stop), CFrame.Angles(0.15 * sin(9 * s + i), 0, 0.25 * sin(6 * s + i)))
			end
			local t = if caught then s - caught else 0
			if t > 0 then -- a flat hand up out of the dark under them, shut like a trap; its wind throws him aside
				local size, shut = 4, smooth((t - 0.26) / 0.1)
				local palm = V(-6, 53, 6) - V(26, 46) * (1 - out3(t / 0.26)) - V(2, 5) * out3((t - 0.4) / 0.4)
				K.hand(1, CFrame.new(palm) * CUP * CFrame.new(V(0, -5.2, 2.6) * size), size, 0.08 + 0.78 * shut, shut, 0.6 - 0.5 * shut)
				for i = 1, n do
					local p = K.petOf[i]
					if p then
						K.pet(i, p.at.Position:Lerp(palm + ({ V(-4, 4, 1.5), V(4, 3.6, -1.5), V(0, 6, 1) })[i], smooth((t - 0.12) / 0.2)), CFrame.Angles(0.3 * sin(15 * t + i), 0, 0.4 * sin(13 * t + 2 * i)))
					end
				end
				me.P += V(15, 9, 4) * out3((t - 0.06) / 0.24) - V(3, 5, 1) * smooth((t - 0.62) / 0.3)
				me.R = K.lean(-6 + 50 * smooth((t - 0.5) / 0.2), -0.5 * out3((t - 0.1) / 0.25), 0.7 * smooth((t - 0.4) / 0.2))
			end
		end, list)
		if quick then
			K.more({ { 0, "BedStorm", { FadeIn = 0.1 } }, { 0, "CueDread" }, { 0, "GlideWind", { Volume = 0.55, Pitch = 1.35 } } })
		end
	end

	S.Sky("Storm") -- in every section: no blue between the black walls
	if quick then
		jaw(2, 0.8, 130, { 32, 26, 20 }, 1.24)
	else
		gates(2)
		jaw(if K.fight == 2 then 2.9 else 3.3, 1.55, 250, { 40, 32, 25, 20 }, 2.26)
	end
end

return M
