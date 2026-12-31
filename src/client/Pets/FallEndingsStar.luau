--!strict
-- FallEndingsStar (2026-12-23): the fall film's third ending, "The falling star" (Pets/FallEndings has the other one and what both need).
-- From the ground: a quiet meadow of the section, one flower close to the lens. A star falls out of the clouds, swells, breaks into four.
-- The lens does not move until the blow throws it over. Then smoke and embers, the same flower with half its petals, and a hand that
-- comes over the crater's edge (the short cut: he gets up in the middle of it).
--   Add(K, G, C, quick) -> slow      K, G = FallFilm's, C = FallEndings' common()
local M = {}

local rad, sin, cos, clamp, PI, exp = math.rad, math.sin, math.cos, math.clamp, math.pi, math.exp
local RGB, WHITE = Color3.fromRGB, Color3.new(1, 1, 1)
local DEG = rad(1)

function M.Add(K: any, G: any, C: any, quick: boolean): { any }?
	local x, S, B, J, F, me, n, SP, V, smooth, out3 = K.x, K.S, K.B, K.J, K.F, K.me, K.n, K.SP, K.V, K.smooth, K.out3
	local beat, rnd, span, clock, bump = K.beat, K.rnd, K.span, K.clock, C.bump
	local ground, site, fire, TOP, DIRT, DUST, stand = G.ground, G.site, G.fire, G.TOP, G.DIRT, G.DUST, C.stand
	local FallPoses = require((script.Parent :: Instance):WaitForChild("FallPoses", 10) :: ModuleScript) :: any
	-- his own moves: hanging from the edge by one hand; back on his feet, arms out to them; running
	local HANG = C.Pose({ Waist = V(0, 0, 0), Neck = V(6, 0, 0), LArm = V(20, 0, -8), RArm = V(172, 0, 8), LElbow = V(30, 0, 0), RElbow = V(6, 0, 0), LLeg = V(20, 0, -6), RLeg = V(-6, 0, 6), LKnee = V(-50, 0, 0), RKnee = V(-20, 0, 0) })
	local THERE = C.Pose({ RootDrop = V(0.12, 0, 0), Waist = V(-12, 0, 0), Neck = V(10, 0, 0), LArm = V(82, 0, -34), RArm = V(70, 0, 40), LElbow = V(20, 0, 0), RElbow = V(26, 0, 0), LLeg = V(36, 0, -8), RLeg = V(-20, 0, 8), LKnee = V(-50, 0, 0), RKnee = V(-26, 0, 0) })
	local DUSTY = { cold = { DUST:Lerp(WHITE, 0.2), DUST, DUST:Lerp(DIRT[2], 0.35) } }
	local SOIL = { cold = { DIRT[1], DIRT[1]:Lerp(DIRT[2], 0.4) } }
	local SOOT = { cold = { RGB(112, 102, 132), RGB(142, 132, 162), RGB(172, 164, 190) } }
	local PETAL = { cold = { RGB(255, 244, 250), RGB(255, 206, 226) } }

	-- the flower: two stem pieces, two leaves, the middle, eight petals. lean = degrees it bends toward `to`, left = petals it has
	local GREEN = RGB(104, 176, 92)
	local stems, leaves, petals = {}, {}, {}
	for i = 1, 3 do
		stems[i] = C.New("Bit", V(0.13, 0.72, 0.13), GREEN)
	end
	for i = 1, 2 do
		leaves[i] = C.New("Bit", V(0.62, 0.1, 0.26), GREEN:Lerp(WHITE, 0.12))
	end
	local heart = C.New("Bit", V(0.44, 0.44, 0.26), RGB(255, 206, 72))
	for i = 1, 8 do
		petals[i] = C.New("Bit", V(0.32, 0.5, 0.13), if i % 2 == 0 then RGB(255, 246, 250) else RGB(255, 222, 236))
	end
	local function flower(v: Vector3, lean: number, to: number, left: number, flutter: number): CFrame
		local cf = CFrame.new(ground(v)) * CFrame.Angles(0, to, 0)
		for i, q in stems do
			cf *= CFrame.Angles(rad(lean / 3), 0, 0)
			C.Put(q, cf * CFrame.new(0, 0.3, 0))
			if i <= 2 then
				C.Put(leaves[i], cf * CFrame.new(0, 0.34, 0) * CFrame.Angles(0, if i == 1 then 0.5 else 3.4, 0.5 + 0.012 * flutter * sin(flutter)) * CFrame.new(0.32, 0, 0))
			end
			cf *= CFrame.new(0, 0.62, 0)
		end
		cf *= CFrame.Angles(rad(58 + lean * 0.35), 0, 0) -- its face, to the lens and a little up
		C.Put(heart, cf * CFrame.new(0, 0.06, 0) * CFrame.Angles(rad(90), 0, 0))
		for i, q in petals do
			local a = 2 * PI * i / 8
			C.Put(q, if i <= left then cf * CFrame.Angles(0, a, 0) * CFrame.new(0, 0, 0.42) * CFrame.Angles(rad(90) + rad(12) + 0.1 * sin(flutter + i), 0, 0) else nil)
		end
		return cf
	end
	-- grass round the lens, a butterfly on the flower
	local grass: { any } = {}
	local BLADE = site.Cover[1]:Lerp(GREEN, 0.55):Lerp(WHITE, 0.22) -- the blades are darker toward their roots by themselves
	for i, q in { { -2.9, 37.6, 0.62 }, { -4.6, 36.2, 0.8 }, { 0.9, 36.4, 0.74 }, { 2.2, 34.6, 0.9 }, { -2.2, 33, 0.7 }, { -6.6, 33, 0.95 }, { 5, 31.6, 1 } } do
		local tone = BLADE:Lerp(site.Cover[2], 0.3 * rnd(i))
		local tuft = C.New("LandGrass" .. 1 + i % 2, V(1, 1, 1) * q[3], tone)
		grass[i] = { q = if tuft.p then tuft else C.New("Tuft" .. 1 + i % 2, V(1, 1, 1) * q[3], tone), at = V(q[1], TOP - 0.05, q[2]), turn = 2.4 * i }
	end
	local function lawn(lean: number)
		for i, q in grass do
			C.Put(q.q, CFrame.new(ground(q.at)) * CFrame.Angles(rad(lean) + 0.03 * sin(i), 0, 0) * CFrame.Angles(0, q.turn, 0))
		end
	end
	local moth = { C.New("Bit", V(0.07, 0.07, 0.3), RGB(60, 44, 80)), C.New("Bit", V(0.3, 0.03, 0.34), RGB(255, 190, 84)), C.New("Bit", V(0.3, 0.03, 0.34), RGB(255, 190, 84)) }
	local function butterfly(cf: CFrame?, s: number, hz: number)
		if not cf then
			for _, q in moth do
				C.Put(q)
			end
			return
		end
		C.Put(moth[1], cf)
		for i = 1, 2 do
			local side = if i == 1 then -1 else 1
			C.Put(moth[i + 1], cf * CFrame.Angles(0, 0, side * (0.75 + 0.65 * sin(2 * PI * hz * s))) * CFrame.new(side * 0.17, 0, 0))
		end
	end

	-- a. the meadow -------------------------------------------------------------------------------------------------------------------
	local EYE = V(-2.5, TOP + 1.05, 41)
	local BLOOM = V(-0.95, TOP, 37.4)
	local HIGH = V(-172, 178, -430) -- where the star leaves the clouds
	local HOME = site.Player + V(0, TOP + 2.5, 0)
	local star = C.New("Star", V(5, 5, 3), C.GOLD, true)
	local FAN = { [0] = V(0, 6, 0), V(-44, 12, 0), V(34, 26, 0), V(84, 4, 0) } -- how the four of them open out on the way
	local gusts: { number } = {}
	local function wind(s: number): number -- degrees the grass bends in what the blows send over the plain
		local sum = 0
		for _, t in gusts do
			local d = s - t - 0.1
			if d > 0 then
				sum += 30 * exp(-3.4 * d) * math.min(d / 0.06, 1) * (0.75 + 0.25 * cos(16 * d))
			end
		end
		return math.min(sum, 52)
	end
	local function meadow(real: number)
		local SPLIT = if quick then 0.38 else 0.52
		local hits: { number } = if quick then { 0.98, 0.84, 0.69 } else { 1.42, 1.22, 1 }
		local R0, R1 = 0.8, 0.5
		local OFF = 0.3 -- the butterfly has seen it
		local t0 = K.now()
		beat("meadow", real, { Lamp = ground(EYE + V(-1.5, 2.6, -1)), Mm = 28, Hand = 0, Cam = ground(EYE), Look = ground(EYE + V(0, 7, -40)) }, function()
			C.Guard()
			G.burning() -- the section's own plain; he and the clouds burn
			-- the star falls out of the storm's eye; the flower stands dark before it, with a bright edge
			K.air({ Storm = 0.8, Eye = { -20, 24 }, Sun = { -24, 22 }, Shafts = { { ground(V(-150, 170, -400)), ground(V(-10, 0, -10)), 110, 0.5 } }, Mist = { { ground(V(-160, 6, -120)), ground(V(160, 6, -120)), 30, 0.8 }, { ground(V(-70, 3, -10)), ground(V(70, 3, -10)), 10, 0.5 } }, Near = "plain" })
			K.light(0.4)
			K.lamp.CFrame = SP * CFrame.new(ground(EYE + V(-1.5, 2.6, -1)))
			x.gaze(nil)
			lawn(0)
		end, function(s, u, dt)
			local bend = wind(s)
			lawn(3 * sin(1.7 * s) + bend)
			local top = flower(BLOOM, 9 + 3 * sin(1.9 * s + 0.6) + bend, PI * 0.06, 8, if bend > 4 then 40 * s else 3 * s)
			if s < OFF then
				butterfly(top * CFrame.new(0.02, 0.24, 0.05) * CFrame.Angles(0.2, 2.4, 0), s, 0.9)
			elseif s < OFF + 0.8 then
				local w = (s - OFF) / 0.8
				butterfly(CFrame.lookAt(ground(BLOOM + V(-3.4 * w, 2.2 + 2.6 * w + 0.16 * sin(17 * w), 0.4 - 2.6 * w)), ground(BLOOM + V(-9, 7, -4))), s, 7)
			else
				butterfly(nil, 0, 0)
			end
			local r
			if s < SPLIT then
				local w = s / SPLIT
				r = R0 + (R1 - R0) * w ^ 1.4
				local v = HOME:Lerp(HIGH, r)
				local dir = (HOME - HIGH).Unit
				me.P, me.R = ground(v), CFrame.lookAt(Vector3.zero, dir)
				local k = smooth(s / 0.3)
				fire.Body(0, ground(v), dir, 1.6 + 2.8 * r * (0.55 + 0.9 * w), k)
				C.Put(star, if k > 0.05 then CFrame.lookAt(ground(v), ground(EYE)) * CFrame.Angles(0, 0, 1.4 * s) else nil)
				for i = 1, n do
					C.Hide(i)
				end
			else
				C.Put(star)
				local split = HOME:Lerp(HIGH, R1)
				for i = 0, n do
					local hit = if i == 0 then real + 0.01 else hits[i]
					local goal = if i == 0 then HOME else V(site.Clouds[i].X, TOP + 2, site.Clouds[i].Z)
					local w = (s - SPLIT) / (hit - SPLIT)
					if w < 1 then
						local function way(q: number): Vector3
							return ground(split:Lerp(goal, q ^ 1.35) + (FAN[i] or FAN[1]) * sin(PI * math.min(q, 1)))
						end
						local v = way(w)
						local dir = (way(w + 0.02) - v).Unit
						fire.Body(i, v, dir, 1.4 + 2.2 * (1 - w) * R1 + (if i == 0 then 0.4 else 0))
						if i == 0 then
							me.P, me.R = v + 2 * dir, CFrame.lookAt(Vector3.zero, dir) * CFrame.Angles(rad(-70), 0, 0)
							G.blaze.CFrame = SP * CFrame.new(ground(BLOOM + V(-2, 5, -5)))
							G.blazeLight.Brightness = 3 * w ^ 3
							S.Heat(0.6 * w ^ 3)
						else
							K.cloud(i, v, CFrame.Angles(5 * s + i, 4 * s, 3 * s))
						end
					else
						C.Lies(i, s - hit)
					end
				end
			end
			C.Flush()
		end, (function()
			local list: { { any } } = { { 0, "RainLoop", { Stop = true, FadeOut = 0.2 } }, { 0, "GlideWind", { Stop = true, FadeOut = 0.2 } }, { 0, "FallWind", { Stop = true, FadeOut = 0.2 } }, { 0, "MeadowBed" }, { 0, "StarWhistle", { Land = SPLIT } },
				{ 0, "SparkleRise", { Volume = 0.35, Pitch = 1.2, For = SPLIT, FadeOut = 0.4 } }, { SPLIT - 0.1, "WhooshBig", { Volume = 0.9, Land = real - SPLIT + 0.1 } }, { OFF, "FeatherFlutter", { Volume = 0.2, Pitch = 1.8 } },
				{ SPLIT, function()
					local v = ground(HOME:Lerp(HIGH, R1))
					B.Star(v, 64, 0.34)
					K.strike(0.5)
				end }, { SPLIT + 0.12, "HitBoom", { Volume = 0.5, Pitch = 0.8 } } }
			for i = 1, n do
				local c = site.Clouds[i]
				table.insert(list, { hits[i], function()
					x.flash(0.1)
					fire.Hit(ground(V(c.X, TOP, c.Z)), 0.9, DIRT)
					table.insert(gusts, clock(t0))
				end })
				table.insert(list, { hits[i], "HitBoom", { Volume = 0.8, Pitch = 1.25 - 0.08 * i } })
				table.insert(list, { hits[i], { 1 + 0.25 * (3 - i), 0.3 } })
			end
			return list
		end)())
	end

	-- b. the blow throws the lens over: back and up with the fire growing before it, then head over heels: sky, the plain upside down, earth;
	-- and it lies in the grass at the crater's edge
	local LIE = V(2.9, TOP + 0.8, 32.2) -- where it comes to lie, clear of the glowing cracks (Meteors)
	local EDGE = V(4.4, TOP + 1.7, 24.4) -- what it looks at there
	local TILT = 13
	local BENT = V(4.65, TOP, 29.3) -- the flower beside it
	local function tumble(real: number)
		local t0 = K.now()
		local TURN, DOWN, OVER = 0.2, 0.8, 0.56 -- parts of the beat: it begins to turn, it lies; between them it is somewhere else, looking at the ground
		local UP0, UP1 = 9.9, 366.6 -- degrees it looks up at the start and at the end, once round
		local YAW = -math.atan2(EDGE.X - LIE.X, LIE.Z - EDGE.Z)
		local function up(w: number): number
			local turn = smooth((w - TURN) / (DOWN - TURN))
			return UP0 - 11 * smooth(w / TURN) * (1 - turn) + (UP1 - UP0) * turn -- down to the fire as the lens rises, then round
		end
		local function lens(w: number): Vector3
			if w < OVER then
				local k = out3(w / OVER)
				return ground(EYE + V(5 * k, 17 * sin(0.5 * PI * math.min(w / 0.4, 1)), 40 * k))
			end
			local k = math.min((w - OVER) / (DOWN - OVER), 1)
			return ground(LIE + V(0, 7 * (1 - k * k) + 0.55 * bump((w - DOWN) / 0.13), 4 * (1 - k)))
		end
		local shot: any = { Mm = { 24, 35 }, Hand = 0, Roll = 0, Ease = "Out", Cam = function(): Vector3
			return SP * lens(clamp(clock(t0) / real, 0, 1))
		end, Look = function(): Vector3
			local w = clamp(clock(t0) / real, 0, 1)
			return SP * (lens(w) + (CFrame.Angles(0, YAW * smooth((w - TURN) / 0.4), 0) * CFrame.Angles(rad(up(w)), 0, 0)).LookVector * 30)
		end }
		beat("tumble", real, shot, function()
			S.Wads0()
			K.air(G.LAST) -- (from here to the pick the lens never cuts)
			butterfly(nil, 0, 0)
			if quick then
				G.crash()
			else
				C.Blow()
				me.P, me.R = ground(V(3.6, -14, 20)), CFrame.Angles(0, PI, 0) -- under the crater until his hand comes up
				x.pose(HANG, 0.02)
				F.Flail = 0
			end
			for _, q in petals do
				if q.p then
					q.p.Color = q.p.Color:Lerp(RGB(150, 128, 150), 0.42) -- soot
				end
			end
			for j = 1, 26 do -- petals, blades and crumbs of the ground go with the lens
				local a = 2 * PI * rnd(j)
				local v = ground(EYE + V(5 * cos(a), span(j + 4, -0.6, 3), -5 - 6 * rnd(j + 9)))
				B.Add(if j % 5 == 0 then "Clod" else "Bit", { v = v, vel = V(span(j + 2, -9, 9), span(j + 6, 9, 26), span(j + 11, 8, 26)), drag = 0.5, fall = 26, size = if j % 5 == 0 then { 0.1, span(j, 0.12, 0.3), 0.1 } else { 0.2, span(j, 0.3, 0.6), 0.1 }, life = span(j + 21, 0.55, 1), tone = if j % 5 == 0 then SOIL elseif j % 2 == 0 then PETAL else { cold = { BLADE, GREEN } }, spin = 1.4, near = j % 5 ~= 0 })
			end
		end, function(s, u, dt)
			if quick then
				F.Body = nil
			end
			local at = up(u)
			shot.Roll = (if at > 95.74 and at < 275.73 then 180 else 0) - 11 * smooth(u / TURN) + (TILT + 11) * smooth((u - TURN) / (DOWN - TURN)) -- Film keeps its own up: past straight up and straight down it is turned round
			C.Burn(dt, 1)
			lawn(40 * exp(-2.4 * s))
			flower(BENT, 62 + 16 * exp(-3 * s) * sin(20 * s), PI * 0.2, 5, 6 * s)
			for i = 1, n do
				local c = site.Clouds[i]
				fire.Body(i, ground(V(c.X, TOP, c.Z - 2)), V(0, -1, 0), 1.5, 1 - 0.55 * smooth(s / 1.6))
			end
			C.Flush()
		end, {
			{ 0, "BedSky" }, { 0, "HitCrater", { Volume = 1.15 } }, { 0, "LandingBoom", { Volume = 0.6 } }, { 0.01, { 2.4, 0.8 } }, { 0.05, "WhipPan", { Volume = 0.8, Pitch = 0.8 } }, { 0.12, "RockDebris", { Volume = 0.8 } }, { 0.4 * real, "WhooshBy", { Volume = 0.7, Pitch = 0.8 } },
			{ 0.8 * real, "BodyThud", { Volume = 0.7 } }, { 0.8 * real, { 1.2, 0.25 } }, { 0.82 * real, "Hush", { For = 0.5, To = 0.1 } },
		})
	end

	-- c. it lies there. Smoke, embers, a petal falls. A hand comes over the edge, the other one, then he himself; he coughs twice --------
	local RIM = TOP + 0.95
	local slabs: { any } = {}
	for i, q in { { 0.5, 1.9, 0.12 }, { 2.8, 2.7, -0.05 }, { 5.5, 2.9, 0.04 }, { 8.1, 2.4, -0.1 } } do
		slabs[i] = { q = C.New("Bit", V(q[2], 1.5, 1.5), DIRT[1]:Lerp(DIRT[2], 0.15 * i)), at = CFrame.new(ground(V(q[1], RIM - 0.69 + q[3], 24.55 + q[3]))) * CFrame.Angles(0, q[3], q[3] * 0.5) }
	end
	local live = table.clone(HANG) -- his pose now, for this shot and the next
	local GRAB = V(1.9, RIM + 0.16, 24.2) -- his right hand's place on the edge
	local function hand(real: number)
		local ONE, TWO, PULL, OVER, COUGH, AGAIN = 0.2, 0.44, 0.56, 0.95, 1.08, 1.36
		local function soot(big: number): () -> ()
			return function()
				local v = C.Head() + V(0, -0.36, 0.75) -- one puff after the other out of his mouth and past the lens, the first the biggest
				for j = 1, 6 do
					B.Add("Lump", { v = v, vel = V(span(j, -8.4, -6.6), span(j + 5, -2.6, -1.2), 7) * (0.2 + 0.14 * j) * big, drag = 2.6, fall = -1, size = { 0.05, (0.05 + 0.034 * j) * big, 0.04 }, grow = 0.6, life = 0.5 + 0.08 * j, tone = SOOT, spin = 0.4, near = true })
				end
			end
		end
		beat("hand", real, { Lamp = ground(V(10, RIM + 3, 28)), Mm = { 35, 40 }, Hand = 0.12, Roll = { TILT, TILT - 3 }, Cam = { ground(LIE), ground(LIE + V(0.1, 0.05, -0.7)) }, Look = { ground(EDGE), ground(EDGE + V(-0.4, 0.2, 0)) }, Soft = 0.25, Focus = ground(V(3.6, RIM + 1, 24)) }, function()
			G.smoke(true)
			fire.Cut()
			x.pose(live, 0.01)
			x.wings("ride")
			K.light(0.5) -- on his face, from one side; behind him is the storm
			K.lamp.CFrame = SP * CFrame.new(ground(V(10, RIM + 3, 28)))
			for _, q in slabs do
				C.Put(q.q, q.at)
			end
			x.gaze(nil)
		end, function(s, u, dt)
			C.Burn(dt, 1 - 0.3 * u)
			lawn(2 * sin(1.4 * s))
			flower(BENT, 62 + 2.5 * sin(1.3 * s), PI * 0.2, if s < ONE + 0.1 then 5 else 4, 2 * s)
			-- up: the arms go from over his head to before his breast, and since the hands stay on the edge it is he who rises
			local pull = 0.16 * smooth((s - TWO) / (PULL - TWO)) + 0.84 * smooth((s - PULL) / (OVER - PULL))
			local cough = bump((s - COUGH) / 0.24) + bump((s - AGAIN) / 0.24)
			local breath = sin(7 * s) * smooth((s - OVER) / 0.2)
			local arm, elbow = 172 - 150 * pull, 6 + 72 * math.min(pull * 1.7, 1)
			live.RArm, live.RElbow = V(arm, 0, 8 - 4 * pull) * DEG, V(elbow, 0, 0) * DEG
			local two = smooth((s - TWO + 0.17) / 0.15) -- the left hand comes after, from behind his head: swung up before him it would go through the edge
			live.LArm, live.LElbow = V(arm, 0, -8 - 26 * bump(two) + 4 * pull) * DEG, V(elbow + 125 * (1 - two), 0, 0) * DEG
			live.Waist = V(-10 * pull - 20 * cough + 2 * breath, 0, 6 * bump((s - PULL) / (OVER - PULL))) * DEG
			live.Neck = V(10 - 6 * pull - 30 * cough + 14 * smooth((s - AGAIN - 0.26) / 0.2), 0, 10 * bump((s - PULL) / (OVER - PULL))) * DEG
			me.R = CFrame.Angles(0, PI, 0) * CFrame.Angles(rad(-9 * pull), 0, 0)
			local up = smooth((s - ONE + 0.16) / 0.12)
			local hold = K.handAt("Right") - me.P
			me.P = ground(GRAB) - hold + V(0, -2.6 * (1 - up) + 0.5 * bump((s - ONE + 0.12) / 0.13), 0)
			C.Flush()
		end, {
			{ 0.1, "CueAftermath" }, { ONE, "Whack", { Volume = 0.35, Pitch = 0.8 } }, { ONE, { 0.3, 0.15 } }, { ONE, function()
				for j = 1, 6 do
					B.Add("Lump", { v = ground(GRAB + V(0.24 * j - 0.84, 0, 0.3)), vel = V(1.4 * j - 4.9, span(5 * j, 2, 5), span(3 * j + 1, 1, 5)), drag = 2, fall = 12, size = { 0.06, span(j, 0.08, 0.18), 0.04 }, life = 0.6, tone = DUSTY, near = true })
				end
				B.Add("Bit", { v = ground(BENT + V(-0.3, 1.1, -0.3)), vel = V(-0.5, 0.3, -0.2), fall = 1.6, size = { 0.3, 0.3, 0.26 }, life = 1.4, tone = PETAL, spin = 0.5, near = true })
			end }, { TWO, "BodyThud", { Volume = 0.35, Pitch = 1.3 } }, { TWO, { 0.3, 0.15 } }, { PULL, "ClothRush", { Volume = 0.4 } }, { PULL + 0.1, "RockDebris", { Volume = 0.3, Pitch = 1.3 } }, { OVER, "BreathIn", { Volume = 0.6 } },
			{ COUGH, soot(1) }, { COUGH, "SmallCough" }, { AGAIN, soot(0.8) }, { AGAIN, "SmallCough", { Volume = 0.8, Pitch = 1.1 } },
		})
	end

	-- d. a crackle behind him: he looks over his shoulder, there they are. He lets go and runs to them; the lens gets up after him, over
	-- the edge, and stands where the pick begins. The short cut: he is where he hit, and gets up
	local function see(real: number)
		local LOOK, LET, DOWN, STOP, HOME_AT = 0.04, 0.24, 0.42, 0.98, 1.28
		local p0, r0 = Vector3.zero, CFrame.identity
		local LAND = V(3, 0, 20.4) -- where his feet touch the crater's floor
		local along = (site.Player - LAND)
		local ahead = CFrame.lookAt(Vector3.zero, along)
		local toThem = CFrame.lookAt(Vector3.zero, V(C.MID.X - site.Player.X, 0, C.MID.Z - site.Player.Z))
		local home = quick
		local t0 = K.now()
		beat("see", real, { Mm = { 40, 12 / math.tan(rad(site.Fov) / 2) }, Hand = 0, Roll = { TILT - 3, 0 }, Ease = "InOut", Cam = function(): Vector3
			local w = smooth(clock(t0) / (0.96 * real))
			local a, b, c, d = LIE + V(0.1, 0.05, -0.7), V(10, 14, 38), V(7, 8, 23), site.Pick
			return SP * ground(a * (1 - w) ^ 3 + b * (3 * w * (1 - w) ^ 2) + c * (3 * w * w * (1 - w)) + d * w ^ 3)
		end, Look = { ground(EDGE + V(-0.4, 0.2, 0)), ground(V(2, 2.4, 16)), ground(V(0.4, 3.2, 5)), ground(site.PickAim) } }, function()
			p0, r0 = me.P, me.R
			if quick then
				G.smoke(true)
				fire.Cut()
			end
			x.gaze(function(): Vector3?
				return SP * ground(site.Clouds[math.clamp(n, 1, 2)] + V(0, 3, 0))
			end)
		end, function(s, u, dt)
			C.Burn(dt, 0.7 * (1 - smooth((u - 0.35) / 0.4)))
			K.light(0.5 * (1 - smooth(u / 0.7)))
			if J then
				for i = 1, n do
					J.Shape(i, smooth((s - 0.05) / 0.3))
				end
			end
			F.Breath = 1 - 0.7 * smooth((u - 0.7) / 0.25)
			lawn(2 * sin(1.4 * s))
			flower(BENT, 62, PI * 0.2, 4, 0)
			if home then
				F.Body = nil
			elseif s < LET then
				live.Waist = V(-10, -26 * smooth((s - LOOK) / 0.2), 0) * DEG
				me.P, me.R = p0, r0
			elseif s < DOWN then -- down the wall, round to them
				local w = (s - LET) / (DOWN - LET)
				local v = p0:Lerp(ground(LAND + V(0, stand, 0)), smooth(w))
				me.P = Vector3.new(v.X, p0.Y + (ground(V(0, stand, 0)).Y - p0.Y) * w * w, v.Z)
				me.R = CFrame.Angles(0, PI - 1.02 * PI * smooth(w), 0)
			elseif s < STOP then
				local w = (s - DOWN) / (STOP - DOWN)
				local a = 2 * PI * 3.1 * (s - DOWN)
				me.P = ground(LAND + along * (0.8 * w + 0.2 * w * (2 - w)) + V(0, stand + 0.32 * math.abs(sin(a)), 0))
				me.R = ahead
				live.LLeg, live.RLeg = V(16 + 54 * sin(a), 0, -3) * DEG, V(16 - 54 * sin(a), 0, 3) * DEG
				live.LKnee, live.RKnee = V(-34 - 44 * math.max(-cos(a), 0), 0, 0) * DEG, V(-34 - 44 * math.max(cos(a), 0), 0, 0) * DEG
				live.LArm, live.RArm = V(10 - 58 * sin(a), 0, -14) * DEG, V(10 + 58 * sin(a), 0, 14) * DEG
				live.LElbow, live.RElbow = V(78, 0, 0) * DEG, V(78, 0, 0) * DEG
				live.Waist, live.Neck = V(-14, 0, 0) * DEG, V(10, 0, 0) * DEG
			else
				local w = smooth((s - STOP) / 0.22)
				me.P = ground(site.Player + V(0, stand, 0))
				me.R = ahead:Lerp(toThem, w)
			end
			C.Flush()
		end, {
			{ LOOK, "CloudCrackle", { Volume = 0.6 } }, { real * 0.9, C.Clear },
		})
		if quick then
			K.more({ { 0, "CueAftermath" }, { 0.25, function()
				x.pose(FallPoses.resolve, 0.5, smooth)
				x.wings("idle")
				x.face(C.MID, 0.4)
			end }, { 0.25, "ClothRush", { Volume = 0.25 } } })
			return
		end
		K.more({
			{ LET, "ClothRush", { Volume = 0.5 } }, { LET, function()
				live.LLeg, live.RLeg, live.LKnee, live.RKnee = V(40, 0, -8) * DEG, V(20, 0, 8) * DEG, V(-70, 0, 0) * DEG, V(-50, 0, 0) * DEG
				live.LArm, live.RArm, live.Neck = V(70, 0, -60) * DEG, V(60, 0, 60) * DEG, V(8, 0, 0) * DEG
				x.pose(live, 0.1)
			end }, { DOWN, "BodyThud", { Volume = 0.5, Pitch = 1.2 } }, { DOWN, { 0.4, 0.2 } }, { DOWN + 0.3 * (STOP - DOWN), "BodyThud", { Volume = 0.25, Pitch = 1.6 } }, { DOWN + 0.65 * (STOP - DOWN), "BodyThud", { Volume = 0.25, Pitch = 1.5 } },
			{ STOP, function()
				x.pose(THERE, 0.18, out3)
				x.wings("idle")
			end }, { STOP, "FeatherFlutter", { Volume = 0.4 } }, { HOME_AT - 0.24, function()
				x.pose(FallPoses.resolve, 0.4, smooth)
			end }, { HOME_AT, function()
				home = true
				C.Home()
			end },
		})
	end

	meadow(if quick then 1.1 else 1.6)
	local slow = K.now()
	tumble(if quick then 0.85 else 1)
	if not quick then
		hand(1.75)
	end
	see(if quick then 1.05 else 1.6)
	return { { At = slow + 0.1, Speed = 0.3, For = 0.12, In = 0.05, Out = 0.15 } }
end

return M
