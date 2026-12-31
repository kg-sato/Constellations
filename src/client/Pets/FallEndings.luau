--!strict
-- FallEndings (2026-12-23, owner: "Some of our animations / cutscenes are repetitive / isnt different enough"): the way out of the fall film:
-- how he and the three clouds that hold his pets come down. They take turns, never the same twice running.
--   1 Backwards         FallFilm's own: four burning stars seen from the ground; the first landing of all gets it
--   2 Head first        he dives after the clouds, one hand on the first; wings out as a brake, over the plain like a flat stone.
--                     Not after FallOpenings: there he is a burning star already
--   3 The falling star  from a quiet meadow: a star falls, swells, breaks into four; a hand comes over the crater's edge
--                      (Pets/FallEndingsStar)
-- The stories: docs/FILM_VARIETY.md section 1. At the end he, the crater and the clouds are where FallFilm's own `after` leaves them, and the
-- last picture is the pick's (site.Pick, site.PickAim, site.Fov).
--   Pick(landing, burning) -> number     burning = FallOpenings came before it
--   Add(K, G, which, quick) -> slow     lays its beats: 5.5 to 6 s, quick 3 s; slow = Film's list of slow moments, or nil.
--                                       K = FallFilm's helpers, G = those of its fall and its plain
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local function here(name: string): any
	return require((script.Parent :: Instance):WaitForChild(name, 10) :: ModuleScript)
end
local CutsceneArt, FallPoses, BlockFx = here("CutsceneArt"), here("FallPoses"), here("BlockFx")

local M = {}

local COUNT = 3 -- how many of them are built
local rng = Random.new()
local before = 0
function M.Pick(landing: number, burning: boolean): number
	local force = if RunService:IsStudio() then tonumber(Players.LocalPlayer:GetAttribute("QAFallEnding")) else nil
	if force then
		return force
	end
	if landing <= 1 or COUNT == 1 then
		before = 1
	else
		local i = rng:NextInteger(1, if before > 0 then COUNT - 1 else COUNT)
		before = if before > 0 and i >= before then i + 1 else i
		if burning and before == 2 then
			before = if rng:NextNumber() < 0.5 then 1 else 3
		end
	end
	return before
end

local rad, sin, cos, clamp, PI = math.rad, math.sin, math.cos, math.clamp, math.pi
local RGB, WHITE = Color3.fromRGB, Color3.new(1, 1, 1)
local function V(x: number, y: number?, z: number?): Vector3
	return Vector3.new(x, y or 0, z or 0)
end
local function smooth(x: number): number
	x = clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function out(x: number): number
	x = clamp(x, 0, 1)
	return 1 - (1 - x) ^ 3
end
local function bump(x: number): number -- 0 up to 1 and back
	return if x > 0 and x < 1 then sin(PI * x) else 0
end

-- his own moves, in degrees as in FallPoses
type Pose = { [string]: Vector3 }
local function P(p: Pose): Pose
	for k, v in p do
		if k ~= "RootDrop" then
			p[k] = v * rad(1)
		end
	end
	return p
end
local DEG = rad(1)
-- 2: head first with his arms along his sides; one hand far ahead
local DIVE = P({ Waist = V(2), Neck = V(54), LArm = V(-16, 0, -16), RArm = V(-16, 0, 16), LElbow = V(8), RElbow = V(8), LLeg = V(-4, 0, -3), RLeg = V(-12, 0, 3), LKnee = V(-6), RKnee = V(-16) })
local REACH = P({ Waist = V(4, -16), Neck = V(44, 8), LArm = V(172, 0, -4), RArm = V(34, 0, 44), LElbow = V(3), RElbow = V(64), LLeg = V(12, 0, -8), RLeg = V(-22, 0, 8), LKnee = V(-44), RKnee = V(-14) })
-- wings and arms open, heels first; on his seat over the ground, everything he has in the air; sitting there with a head full of stars
local BRAKE = P({ Waist = V(-20), Neck = V(-14), LArm = V(58, 0, -84), RArm = V(58, 0, 84), LElbow = V(16), RElbow = V(16), LLeg = V(82, 0, -16), RLeg = V(66, 0, 16), LKnee = V(-14), RKnee = V(-26) })
local SKIM = P({ Root = V(32), RootDrop = V(1), Waist = V(-20), Neck = V(-14), LArm = V(46, 0, -98), RArm = V(58, 0, 90), LElbow = V(22), RElbow = V(16), LLeg = V(74, 0, -24), RLeg = V(56, 0, 22), LKnee = V(-22), RKnee = V(-46) })
local STARS = P({ Root = V(10), RootDrop = V(1), Waist = V(-10), Neck = V(-4), LArm = V(-34, 0, -26), RArm = V(-34, 0, 26), LElbow = V(8), RElbow = V(8), LLeg = V(84, 0, -22), RLeg = V(84, 0, 22), LKnee = V(-12), RKnee = V(-22) })
local FLUNG = P({ Waist = V(-6), Neck = V(-10), LArm = V(44, 0, -112), RArm = V(34, 0, 104), LElbow = V(26), RElbow = V(20), LLeg = V(46, 0, -34), RLeg = V(16, 0, 32), LKnee = V(-46), RKnee = V(-20) })
local CROUCH = P({ RootDrop = V(0.52), Waist = V(-30), Neck = V(24), LArm = V(30, 0, -20), RArm = V(52, 0, 14), LElbow = V(40), RElbow = V(20), LLeg = V(92, 0, -10), RLeg = V(48, 0, 10), LKnee = V(-104), RKnee = V(-110) })

-- what both of them need -------------------------------------------------------------------------------------------------------------
local FAR = CFrame.new(0, 4000, 4000) -- out of the picture, as BlockFx
local MID = V(3.75, 2, 1.6) -- the middle of the three clouds, where FallFilm turns him to at the end
local function common(K: any, G: any): any
	local x, F, J, SP, site, fire, TOP = K.x, K.F, K.J, K.SP, G.site, G.fire, G.TOP
	local C: any = { Pose = P, bump = bump, MID = MID, GOLD = RGB(200, 200, 220) } -- GOLD: a Star piece is painted gold, as Neon this shows it so

	-- pieces of the set of my own: in the film's folder, gone with it
	local box = Instance.new("Folder")
	box.Name = "FallEnding"
	box.Parent = K.lamp.Parent
	local moved: { BasePart }, to: { CFrame } = {}, {}
	function C.New(name: string, scale: Vector3, color: Color3, glow: boolean?): any -- glow = Neon, its colour as given (K.glow)
		local src, off = CutsceneArt.FilmCloud(name)
		local set = if src then nil else BlockFx.Piece(name) -- (a model of tools/art/landing_set.py)
		if set and set.Tint then
			src, off = set.Tint.p, set.Tint.off
		end
		local q: any = { off = CFrame.identity }
		if src then
			local p = src:Clone()
			p.Size, p.Color, p.CFrame = src.Size * scale, color, SP * FAR
			if glow then
				p.Material = Enum.Material.Neon
			end
			p.CastShadow = not glow
			p.Parent = box
			q.p, q.size, q.off = p, p.Size, CFrame.new(off * scale)
		end
		return q
	end
	local cleared = false
	function C.Put(q: any, cf: CFrame?) -- stage space; nil = out of the picture
		if q.p and not cleared then
			table.insert(moved, q.p)
			table.insert(to, SP * (if cf then cf * q.off else FAR))
		end
	end
	function C.Flush()
		if #moved > 0 then
			workspace:BulkMoveTo(moved, to, Enum.BulkMoveMode.FireCFrameChanged)
			table.clear(moved)
			table.clear(to)
		end
	end
	function C.Clear()
		cleared = true
		table.clear(moved)
		table.clear(to)
		box:Destroy()
	end
	local guarded = false
	function C.Guard() -- a skip: FallFilm's Settle does not know these pieces
		if not guarded then
			guarded = true
			local settle = F.Settle
			F.Settle = function()
				C.Clear()
				settle()
			end
		end
	end

	-- the middle of his body over his soles
	local root = x.limb("HumanoidRootPart")
	local hum = if root then (root.Parent :: Instance):FindFirstChildOfClass("Humanoid") else nil
	C.stand = (if hum and hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2) + (if root then root.Size.Y / 2 else 1)
	function C.Head(): Vector3 -- where his head is, stage space
		local h = x.limb("Head")
		return if h then SP:PointToObjectSpace(h.Position) else K.me.P + V(0, 2, 0)
	end

	-- FallFilm's own blow without him: its x.land() would put him on his spot at once, and he is still on his way there
	function C.Blow()
		local land = x.land
		x.land = function() end
		G.crash()
		x.land = land
	end
	function C.Burn(dt: number, k: number) -- after it: smoke, embers (k = how much of them is left)
		G.embers(k)
		G.smoulder(dt)
		local hot = fire.Glowing()
		K.S.Heat(hot)
		G.blaze.CFrame = SP * CFrame.new(G.ground(G.MIDDLE + V(0, 8, 2)))
		G.blazeLight.Brightness = math.max(4 * hot, 1.2 * k)
	end
	function C.Home() -- on his spot, on his feet: the pick's own man from here on
		x.land()
		x.face(MID, 0.01)
		x.gaze(function(): Vector3?
			return x.set * MID
		end)
	end
	function C.Hide(i: number)
		K.cloud(i, FAR.Position)
	end
	-- cloud i lies on the plain, s seconds after it struck: two small bounces, its fire going down
	function C.Lies(i: number, s: number)
		local c = site.Clouds[i]
		local h = if s < 0.3 then 1.5 * bump(s / 0.3) elseif s < 0.48 then 0.5 * bump((s - 0.3) / 0.18) else 0
		if J then
			J.Air(i, SP * CFrame.new(G.ground(V(c.X, TOP + h, c.Z))) * CFrame.Angles(0, PI, 0) * CFrame.Angles(0, 0, rad(9 * bump(s / 0.48))))
		end
		fire.Body(i, G.ground(V(c.X, TOP + h, c.Z - 1.6)), V(0, -1, 0), 1, 0.9 - 0.5 * smooth(s / 0.8))
	end
	return C
end

-- 2. Head first ----------------------------------------------------------------------------------------------------------------------
local function headFirst(K: any, G: any, C: any, quick: boolean): { any }?
	local x, S, B, J, F, me, n, SP = K.x, K.S, K.B, K.J, K.F, K.me, K.n, K.SP
	local beat, rnd, span, clock = K.beat, K.rnd, K.span, K.clock
	local ground, site, fire, TOP, DIRT, DUST, stand = G.ground, G.site, G.fire, G.TOP, G.DIRT, G.DUST, C.stand
	-- his way over the plain: D the way he goes, R its right side, d = studs still to go to his spot. WakeSets keeps it free of props
	local D, R, UP = V(0.5744, 0, -0.8185), V(0.8185, 0, 0.5744), V(0, 1, 0)
	local function at(d: number, side: number, h: number): Vector3
		return ground(site.Player - D * d + R * side + V(0, TOP + h, 0))
	end
	-- the dive: 60 degrees steep. DOWN = along it, OVER = up from it; PRONE = he lies along it, his breast to the ground
	local DOWN = (D * 0.5 - UP * 0.866).Unit
	local OVER = R:Cross(DOWN)
	local PRONE = CFrame.fromMatrix(Vector3.zero, R, DOWN, OVER)
	local SPEED = 135
	local FLOOR = ground(V(0, TOP, 0)).Y
	local SOIL = { cold = { DIRT[1], DIRT[1]:Lerp(DIRT[2], 0.4) } }
	local DUSTY = { cold = { DUST:Lerp(WHITE, 0.2), DUST, DUST:Lerp(DIRT[2], 0.35) } }

	-- the furrow: dark ground where he touches, clods thrown up on both sides of it
	local marks: { any } = {}
	local deep = DIRT[2]:Lerp(Color3.new(), 0.45)
	for j, d in { 152, 102, 64 } do
		table.insert(marks, { q = C.New("Bit", V(4.4 - 0.5 * j, 0.34, 8 - j), deep), d = d, at = at(d, 0, 0) })
	end
	for j = 0, 7 do
		local d = 36 - 4.6 * j
		table.insert(marks, { q = C.New("Bit", V(3.7, 0.36, 5.2), deep), d = d - 2, at = at(d, 0, 0.02 * (j % 2)) })
		for side = -1, 1, 2 do
			local k = span(5 * j + side, 0.26, 0.5) * (if j >= 5 and side == 1 then 0.4 else 1) -- small where they lie before the next lens
			table.insert(marks, { q = C.New(if (j + side) % 3 == 0 then "Clod1" else "Clod2", V(1, 1, 1) * k, SOIL.cold[j % 2 + 1]), d = d - 3, at = at(d + span(j + 9, -1.4, 1.4), side * span(j + 3 * side, 2, 2.7), 0.7 * k),
				turn = CFrame.Angles(span(j, -0.5, 0.5), 6 * rnd(j + side), side * -0.5) })
		end
	end
	local FLAT = CFrame.lookAt(Vector3.zero, D)
	local function furrow(d: number) -- as far as he has come
		for _, q in marks do
			if not q.on and d <= q.d then
				q.on = true
				C.Put(q.q, CFrame.new(q.at) * FLAT * (q.turn or CFrame.identity))
			end
		end
	end
	-- the stars round his head: k = how far they have flown off it
	local stars: { any } = {}
	for i = 1, 5 do
		stars[i] = C.New("Star", V(1, 1, 1) * 0.21, C.GOLD, true)
	end
	local function dizzy(t: number, k: number)
		local h = C.Head() + V(0, 1.2, 0)
		for i, q in stars do
			local a = 2 * PI * i / 5 + 5.5 * t
			local o = V(cos(a), 0.16 * sin(2 * a), sin(a))
			local v = h + o * (1.7 + 11 * k) + V(0, 5 * k - 16 * k * k, 0)
			C.Put(q, if t > 0.07 * i and k < 0.75 then CFrame.lookAt(v, v + V(o.X, 0, o.Z)) * CFrame.Angles(0, 0, 3 * t + i) else nil)
		end
	end

	-- a. the lens falls with the three clouds and looks back up: out of the storm's eye he comes down after them like an arrow, nearer and nearer (31 December; from
	-- his shoulder one saw a bare plain). His hand is on the first one when the lightning goes between
	local BESIDE = { { 1.6, -2.4, 0 }, { -11, 4, -5 }, { 11.5, -3, -10 } } -- right of the first one's way, over it, ahead of it
	local function bolt(v: Vector3, a: Vector3, b: Vector3, width: number) -- from v + a to v + b, across the picture
		K.strike(1)
		S.Bolt(v + a, v + b, width)
		x.flash(0.1)
	end
	local function dive(real: number)
		local from = at(290, 0, 176)
		local HIT = 0.74 * real
		local wide, back, gap = 0, 0, 30
		local function by(a: number, b: number, c: number, lag: number?): () -> Vector3 -- a = ahead of the first cloud
			return function(): Vector3
				return SP * (me.P + DOWN * (gap + a + back * (lag or 0)) + R * b + OVER * c)
			end
		end
		beat("dive", real, { Lamp = from + DOWN * 34 + R * 9 + OVER * 2, Mm = { 24, 30 }, Hand = 0.9, Roll = { -12, 7 }, Cam = { by(15, 5, -3, 1), by(12, 5.5, -2.4, 1) }, Look = { by(-6, 0, 0.6), by(-6, 0.4, 0.6) } }, function()
			C.Guard()
			G.burning() -- the plain; the clouds without their shapes
			K.air({ Storm = 0.8, Eye = { -147, 64 }, Sun = { -120, 50 }, Shafts = { { from - DOWN * 170 + R * 30, from + DOWN * 60 + R * 12, 90, 0.5 } }, Near = "fall" })
			x.pose(DIVE, 0.02)
			F.Flail = 0.12
			F.Wind = 190
			K.light(0.4)
		end, function(s, u, dt)
			me.P = from + DOWN * SPEED * s
			local off = math.max(s - HIT, 0)
			back = 26 * off -- the blow: the lens falls away from him, he is seen turning over
			me.R = PRONE * CFrame.Angles(0, 0.16 * sin(5 * s) - 5 * off, 0) * CFrame.Angles(4 * off, 0, 0)
			gap = 30 - 25.2 * smooth(s / (0.55 * real))
			K.lamp.CFrame = SP * CFrame.new(me.P + DOWN * (gap + 4) + R * 9 + OVER * 2)
			for i = 1, n do
				local q = BESIDE[i]
				local v = me.P + DOWN * (gap + q[3] + (if i == 1 then 150 * off else 30 * off)) + R * (q[1] + (if i == 1 then 0.1 * (gap - 4.8) - 34 * off else 0)) + OVER * (q[2] - (if i == 1 then 0.12 * (gap - 4.8) else 0)) -- (he is seen past the first one)
				if i > 1 or gap > 8 then
					v += V(sin(3 * s + 2 * i), sin(4 * s + i), cos(3.4 * s + i)) * 0.8
				end
				K.cloud(i, v, CFrame.Angles(1.6 * s + i, 2.2 * s + i + 9 * off, s))
			end
			wide += dt * 26 -- the wind tears bits off them: they fly up past the lens
			while wide >= 1 and off == 0 do
				wide -= 1
				local j = math.floor(97 * s) % 90
				local q = BESIDE[j % math.max(n, 1) + 1]
				B.Add("Lump", { v = me.P + DOWN * (gap + q[3] - 2) + R * (q[1] + span(j, -2, 2)) + OVER * (q[2] + span(j + 7, -2, 2)), vel = DOWN * 30 + R * span(j + 13, -9, 9), size = { 0.8, span(j + 20, 0.8, 1.7), 0.1 }, grow = 0.4, life = 0.42, tone = if j % 2 == 0 then K.CLOUD else K.DARK, spin = 0.5 })
			end
		end, {
			{ 0, "DiveWhoosh", { Volume = 0.8 } }, { 0.02, "FallWind", { Volume = 0.6, Pitch = 1.2 } }, { 0.08, "ClothRush", { Volume = 0.6 } }, { 0, { 0.5, real } },
			{ 0.5 * real, "WhooshLow", { Volume = 0.6, Pitch = 1.2 } }, { 0.3 * real, function()
				x.pose(REACH, 0.2, out)
			end }, { 0.45 * real, K.petCry(1, 0.35, 1) }, { HIT - 0.16, "CloudHit", { Volume = 0.6 } }, { HIT, function()
				local v = me.P + DOWN * 5
				bolt(v, R * 13 + OVER * 10, R * -11 - OVER * 9, 0.5)
				x.pose(FallPoses.arch, 0.05)
				F.Flail = 1
			end }, { HIT + 0.07, function() -- they fall past it: it strikes again beside them
				bolt(me.P + DOWN * 9, R * 9 + OVER * 12, R * -14 + OVER * 2, 0.4)
			end }, { HIT + 0.15, function()
				bolt(me.P + DOWN * 14, R * 16 - OVER * 6, R * -9 + OVER * 9, 0.5)
			end }, { HIT, "HitThunder1", { Volume = 0.9, For = 2, FadeOut = 1.5 } }, { HIT, { 1.4, 0.35 } }, { HIT + 0.02, "CloudCrackle", { Volume = 0.7 } },
		})
	end

	-- b. the lens goes backward before him, low over the grass: he throws his wings open, comes down on his seat and skips after it like a
	-- flat stone, turning; what every touch throws up is left standing behind him. He sits there; it gets light, and he looks up. `from` =
	-- the second of the course it begins at
	local TOUCH = { { 0.75, 150, 0 }, { 1.25, 100, 9 }, { 1.7, 62, 6 }, { 2.05, 34, 3.4 } } -- when, how far from his spot, how high he came to it
	local STOP, CUT = 2.7, 2.65
	local TURNS = rad(694) -- until he sits with his face to the lens
	local function course(t: number): (number, number) -- how far he has to go, how high he is
		if t < TOUCH[1][1] then
			local w = t / TOUCH[1][1]
			return 232 - 82 * w, 54 * (1 - w) ^ 1.5
		end
		for i = 2, #TOUCH do
			local a, b = TOUCH[i - 1], TOUCH[i]
			if t < b[1] then
				local w = (t - a[1]) / (b[1] - a[1])
				return a[2] + (b[2] - a[2]) * w, 4 * b[3] * w * (1 - w)
			end
		end
		return 34 * (1 - math.min((t - TOUCH[4][1]) / (STOP - TOUCH[4][1]), 1)) ^ 2, 0
	end
	local function turned(t: number): CFrame
		return FLAT * CFrame.Angles(0, TURNS * (1 - (1 - clamp((t - TOUCH[1][1]) / (STOP - TOUCH[1][1]), 0, 1)) ^ 1.7), 0)
	end
	local function splash(d: number, k: number, i: number)
		local v = at(d, 0, 0.4)
		for j = 1, 6 do
			B.Add("Clod", { v = v + R * span(j + i, -2, 2), vel = (D * span(j + 3 * i, -10, 16) + R * span(3 * j + i, -30, 30) + UP * span(5 * j + i, 30, 56)) * k, fall = 80, size = { 0.2, 0.44 * k * span(7 * j + i, 0.7, 1.2), 0.3 * k }, life = 1.6, tone = SOIL, spin = 0.8, floor = FLOOR })
		end
		for j = 1, 14 do
			local a = 2 * PI * j / 14
			B.Add(if j % 3 == 0 then "Boom" else "Lump", { v = v, vel = (R * cos(a) * 20 + D * 14 * sin(a) + UP * (if j % 2 == 0 then span(j + i, 34, 62) else span(j + i, 8, 26))) * k, drag = 2.2, fall = 9, size = { 0.7, span(j + 4 * i, 1.6, 2.9) * k, 0.1 }, grow = 0.3, life = span(j + 2 * i, 1.1, 1.7), tone = DUSTY, spin = 0.3 })
		end
		if x.env.stage then
			x.env.stage.Dust(SP * v, DUST, 10, 7)
		end
	end
	local function skip(from: number)
		local real = CUT - from
		local t0 = K.now()
		local owed, no = 0, 0
		local live, seat = table.clone(SKIM), table.clone(STARS)
		seat.Neck = V(20) * DEG
		local d0, h0 = course(from)
		beat("skip", real, { Lamp = at(d0, -8, stand + h0 + 3) + D * 6, Mm = { 24, 30 }, Hand = 0.7, Roll = { 7, -4 }, Cam = function(): Vector3
			local t = clock(t0) + from
			return SP * at(course(t) - 25 + 11 * smooth((t - 0.6) / 1.3), 8.4 - 1.6 * smooth(t / 2.3), 1.5 + 0.7 * smooth((t - 0.7) / 0.5))
		end, Look = function(): Vector3
			local d, h = course(clock(t0) + from)
			return SP * at(d + 2, 0, 3.6 + h * 0.8)
		end }, function()
			if quick then -- it begins here
				C.Guard()
				G.burning()
			end
			B.Cut(true)
			S.Bolts0()
			-- the lens looks back the way he came: the storm's eye stands behind him, what he throws up is bright at its edges
			K.air({ Storm = 0.88, Eye = { -147, 17 }, Sun = { -138, 19 }, Shafts = { { at(420, 90, 150), at(90, 10, -4), 90, 0.55 } }, Mist = { { at(210, -160, 6), at(210, 160, 6), 26, 0.8 }, { at(120, -90, 3), at(120, 90, 3), 12, 0.5 } }, Near = "plain" })
			F.Wind = 0
			if x.env.stage then
				x.env.stage.Ground()
			end
			K.light(0.4)
			for i = 1, n do
				C.Hide(i)
			end
			x.gaze(nil)
			x.pose(if quick then live else DIVE, 0.02)
			x.wings(if quick then "flare" else "ride")
			F.Flail = if quick then 0.35 else 0.2
		end, function(s, u, dt)
			local t = s + from
			local d, h = course(t)
			me.P = at(d, 0, stand + h)
			me.R = turned(t) * CFrame.Angles(rad(-128 * (1 - smooth((t - 0.16) / 0.4))), 0, 0)
			live.Root = V(32 + 10 * sin(9 * t), 0, 9 * sin(7 * t)) * DEG
			K.lamp.CFrame = SP * CFrame.new(me.P + D * 6 - R * 8 + UP * 3)
			furrow(d)
			if t > TOUCH[4][1] then -- the ploughing: dirt off both sides of him
				owed += dt * 46
				while owed >= 1 do
					owed -= 1
					no += 1
					local side = if no % 2 == 0 and t < 2.2 then 1 else -1 -- in the end none toward the next lens
					B.Add(if no % 3 == 0 then "Clod" else "Lump", { v = at(d, side * 1.6, 0.4), vel = D * span(no, 6, 26) + R * side * span(no + 5, 8, 18) + UP * span(no + 9, 10, 24), fall = 70, size = if no % 3 == 0 then { 0.12, span(no, 0.16, 0.3), 0.2 } else { 0.5, span(no, 0.8, 1.5), 0.1 }, life = 0.8, tone = if no % 3 == 0 then SOIL else DUSTY, spin = 0.8, floor = FLOOR })
				end
			end
			local k = clamp(1 - (real - s) / 0.45, 0, 1) -- the light of what comes down on him, before its thunder
			G.blaze.CFrame = SP * CFrame.new(ground(site.Clouds[1] + V(0, TOP + 5, 1)))
			G.blazeLight.Brightness = 2.4 * k * k
			S.Heat(0.5 * k * k)
			C.Flush()
		end, (function()
			local list: { { any } } = { { real - 0.5, "WhooshBig", { Volume = 0.9, Land = 0.5 } }, { real - 0.36, function()
				x.pose(seat, 0.2, smooth)
				F.Flail = 0.1
				x.gaze(function(): Vector3?
					return SP * ground(site.Clouds[1] + V(8, 60, 6))
				end)
			end } }
			if not quick then
				for _, c in { { 0, "FallWind", { Stop = true, FadeOut = 0.5 } }, { 0, "WhooshBig", { Volume = 0.8, Land = 0.68 - from } }, { 0, function()
					x.pose(BRAKE, 0.2, out)
					x.wings("flare")
					F.Flail = 0.35
				end }, { 0, "WingSlam", { Volume = 0.9 } }, { 0.66 - from, "WhooshBy", { Volume = 1, Pitch = 1.1 } }, { 0.6 - from, function()
					x.pose(live, 0.14, out)
				end } } :: { { any } } do
					table.insert(list, c)
				end
			end
			for i, q in TOUCH do
				if q[1] < from then
					continue
				end
				local k = if i == 1 then 1 elseif i == 2 then 0.85 elseif i == 3 then 0.7 else 0.6
				table.insert(list, { q[1] - from, function()
					splash(q[2], k, i)
				end })
				table.insert(list, { q[1] - from, { 1.5 * k, 0.3 } })
				table.insert(list, { q[1] - from, "BodyThud", { Volume = 1, Pitch = 0.9 + 0.13 * i } })
				table.insert(list, { q[1] - from, "StoneSkip", { Pitch = 0.86 + 0.16 * i } })
				table.insert(list, { q[1] - from, "HitSub", { Volume = 0.7 * k, Pitch = 1 + 0.12 * i } })
				table.insert(list, { q[1] - from + 0.02, if i == 4 then "RockDebris" else "WhooshFast", { Volume = 0.6, Pitch = 0.9 + 0.12 * i } })
			end
			return list
		end)())
	end

	-- c. from high over him: the three clouds break the ground open under him, he shoots up out of the fire at the lens, on his back, and hangs
	-- there for a moment, his stars still round his head, the crater far below him
	local function crash(real: number)
		local PEAK, UPS = 60, 0.4
		local t0 = K.now()
		beat("crash", real, { Lamp = ground(site.Player + V(7, TOP + stand + 5, 4)), Mm = { 26, 24 }, Hand = 0.7, Roll = { 10, -9 }, Ease = "Out", Cam = { ground(V(-3, PEAK + 6, 14)), ground(V(-3.6, PEAK + 9.5, 12.5)) }, Look = function(): Vector3
			return SP * me.P:Lerp(ground(V(-1, 0, 4)), 0.17 - 0.12 * smooth(clock(t0) / 0.5))
		end }, function()
			S.Wads0()
			C.Blow()
			K.air({ Storm = 0.94, Eye = { 0, 60 }, Sun = { 100, 30 }, Near = "fall", Tint = WHITE }) -- he hangs dark before the fire he comes out of
			x.gaze(function(): Vector3?
				return SP * ground(V(-3.4, PEAK + 9.5, 13))
			end)
			x.pose(FLUNG, 0.05, out)
			x.wings("flare")
			F.Flail = 0.7
			K.light(0.45)
			for _, q in marks do -- the furrow's end was where the crater is now
				if q.d < 24 then
					C.Put(q.q)
				end
			end
		end, function(s, u, dt)
			C.Burn(dt, 1 - 0.4 * smooth(s / 1.6))
			me.P = ground(site.Player + V(0.8 * s, TOP + stand + (PEAK - TOP - stand) * (1 - (1 - s / UPS) ^ 2), 3.6 * s))
			me.R = CFrame.Angles(0, PI - 0.5 + 1.6 * s, 0) * CFrame.Angles(rad(72) + 0.3 * sin(5 * s), 0, 0)
			K.lamp.CFrame = SP * CFrame.new(me.P + V(7, 5, 4))
			dizzy(1 + s, 0)
			for i = 1, n do
				local c = site.Clouds[i]
				fire.Body(i, ground(V(c.X, TOP, c.Z - 2)), V(0, -1, 0), 1.5, 1 - 0.55 * smooth(s / 1.6))
			end
			C.Flush()
		end, {
			{ 0, "HitCrater", { Volume = 1.15 } }, { 0, "LandingBoom", { Volume = 0.6 } }, { 0.01, { 3, 1 } }, { 0.1, "WhooshBig", { Volume = 0.8, Pitch = 1.1 } }, { 0.12, "RockDebris", { Volume = 0.8 } }, { 0.2, "ClothRush", { Volume = 0.6 } }, { 0.25, "DizzyStars" },
			{ real * 0.55, "Hush", { For = 0.5, To = 0.15 } },
		})
	end

	-- d. close to his face: he lands on his seat, shakes the stars off, sees the three of them and gets up. Its last picture is the pick's
	local function rest(real: number)
		local k = real / 1.7 -- its times are those of 1.7 s
		local DROP, SHED, UPS, STAND = 0.15 * k, 0.4 * k, 0.84 * k, 1.2 * k
		local live = table.clone(STARS)
		local seat, stands = CFrame.lookAt(Vector3.zero, V(2.1, 0, 6.9)), CFrame.lookAt(Vector3.zero, V(MID.X - site.Player.X, 0, MID.Z - site.Player.Z))
		local home = false
		beat("rest", real, { Lamp = ground(site.Player + V(8, 4, 5)), Mm = { 32, 12 / math.tan(rad(site.Fov) / 2) }, Hand = 0, Ease = "InOut", Cam = { ground(V(-2.2, 2.4, 14.8)), ground(V(-1.2, 2.8, 15.8)), ground(site.Pick) }, Look = { ground(V(-3.9, 2.5, 7.5)), ground(V(-1.8, 3.4, 5)), ground(site.PickAim) } }, function()
			G.smoke(true)
			fire.Cut()
			K.air(G.LAST)
			x.pose(live, 0.04)
			x.wings("ride")
			x.gaze(function(): Vector3?
				return SP * ground(V(-2, 3.4, 15))
			end)
			F.Flail = 0.1
			K.light(0.5)
		end, function(s, u, dt)
			C.Burn(dt, 0.6 * (1 - smooth((u - 0.4) / 0.4)))
			if J then
				for i = 1, n do
					J.Shape(i, smooth((s - 0.2) / 0.35))
				end
			end
			F.Breath = 1 - 0.7 * smooth((u - 0.6) / 0.3)
			K.light(0.5 * (1 - smooth((u - 0.7) / 0.3)))
			K.lamp.CFrame = SP * CFrame.new(ground(site.Player + V(8, 4, 5)))
			if home then
				F.Body = nil
			else
				local h = if s < DROP then 12 * (1 - (s / DROP) ^ 2) else 1.1 * bump((s - DROP) / (0.2 * k)) + 0.35 * bump((s - DROP - 0.2 * k) / (0.12 * k))
				local w = smooth((s - UPS) / (STAND - UPS))
				local wet = smooth((s - SHED) / 0.06) * (1 - smooth((s - SHED - 0.26 * k) / 0.08))
				me.P = ground(site.Player + V(0, stand + h + 0.35 * bump(w), 0))
				me.R = seat:Lerp(stands, w)
				live.Neck = V(-2, 44 * wet * sin(44 * s) + 40 * smooth((s - SHED - 0.3 * k) / 0.14), 12 * wet * cos(44 * s)) * DEG
				local off = s - SHED - 0.08
				dizzy(2 + s, math.max(off, 0) * 2.4)
			end
			C.Flush()
		end, {
			{ DROP, "BodyThud", { Volume = 1 } }, { DROP, { 0.8, 0.25 } }, { DROP, function()
				for j = 1, 10 do
					local a = 2 * PI * j / 10
					B.Add("Lump", { v = ground(site.Player + V(1.4 * cos(a), 0.4, 1.4 * sin(a))), vel = V(12 * cos(a), 4, 12 * sin(a)), drag = 3, size = { 0.4, span(j, 0.7, 1.2), 0.1 }, life = 0.6, tone = DUSTY, spin = 0.3 })
				end
			end }, { SHED, "FeatherFlutter", { Volume = 0.8, Pitch = 1.2 } }, { SHED + 0.06, "SparkleRise", { Volume = 0.35, Pitch = 1.5, For = 0.6, FadeOut = 0.3 } }, { 0.3 * k, "CueAftermath" }, { SHED + 0.3 * k, "CloudCrackle", { Volume = 0.4 } },
			{ UPS, function()
				x.pose(CROUCH, 0.5 * (STAND - UPS), out)
			end }, { UPS + 0.5 * (STAND - UPS), function()
				x.pose(FallPoses.resolve, 0.6 * (STAND - UPS), smooth)
				x.wings("idle")
			end }, { UPS, "ClothRush", { Volume = 0.3 } }, { STAND, function()
				home = true
				C.Home()
			end }, { real * 0.94, C.Clear },
		})
	end

	if quick then
		skip(CUT - 1)
	else
		dive(1.05)
		skip(0.42)
	end
	local slow = K.now()
	crash(0.58)
	rest(if quick then 1.1 else 1.35)
	return { { At = slow + 0.24, Speed = 0.24, For = if quick then 0.2 else 0.3, In = 0.05, Out = 0.15 } }
end

function M.Add(K: any, G: any, which: number, quick: boolean): { any }?
	local C = common(K, G)
	if which == 2 then
		return headFirst(K, G, C, quick)
	end
	local star = (script.Parent :: Instance):FindFirstChild("FallEndingsStar") -- looked up for every film: a test puts a newer one in (tools/film_lab.py)
	return (require(star :: ModuleScript) :: any).Add(K, G, C, quick)
end

return M
