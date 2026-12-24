--!strict
-- FallEndings (2026-12-23, owner: "Some of our animations / cutscenes are repetitive / isnt different enough"): what comes after the fight of
-- the fall film: how he and the three clouds that hold his pets come down. They take turns, never the same twice running.
--   1 Backwards         FallFilm's own: on his back, reaching up for what he lost; the burning pile; the first landing of all gets it
--   2 Head first        he dives after the clouds, one hand on the first; wings out as a brake, over the plain like a flat stone
--   3 The falling star  from a quiet meadow: a star falls, swells, breaks into four; a hand comes over the crater's edge
--                      (Pets/FallEndingsStar)
-- The stories: docs/FILM_VARIETY.md section 1. At the end he, the crater and the clouds are where FallFilm's own `after` leaves them, and the
-- last picture is the pick's (site.Pick, site.PickAim, site.Fov).
--   Pick(landing) -> number
--   Add(K, G, which, quick) -> slow     lays its beats: 10 to 12 s, quick 5.6 to 6.6 s; slow = Film's list of slow moments, or nil.
--                                       K = FallFilm's helpers, G = those of its fall and its plain
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local function here(name: string): any
	return require((script.Parent :: Instance):WaitForChild(name, 10) :: ModuleScript)
end
local CutsceneArt, FallPoses, Meteors = here("CutsceneArt"), here("FallPoses"), here("Meteors")

local M = {}

local COUNT = 3 -- how many of them are built
local rng = Random.new()
local before = 0
function M.Pick(landing: number): number
	local force = if RunService:IsStudio() then tonumber(Players.LocalPlayer:GetAttribute("QAFallEnding")) else nil
	if force then
		return force
	end
	if landing <= 1 or COUNT == 1 then
		before = 1
	else
		local i = rng:NextInteger(1, if before > 0 then COUNT - 1 else COUNT)
		before = if before > 0 and i >= before then i + 1 else i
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
-- 2: out of the tumble he hangs in the wind and shakes it off; head first with his arms along his sides; one hand far ahead
local DAZED = P({ Waist = V(-10), Neck = V(-8), LArm = V(26, 0, -52), RArm = V(22, 0, 56), LElbow = V(46), RElbow = V(40), LLeg = V(24, 0, -16), RLeg = V(6, 0, 16), LKnee = V(-50), RKnee = V(-34) })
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
local COME = V(0.24, 1, -0.2).Unit -- up along the way the clouds come down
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
	function C.Burn(dt: number, k: number) -- after it: smoke, embers (k = how much of them is left), the giant on his way
		G.goAway(dt)
		G.embers(k)
		G.smoulder(dt)
		local hot = fire.Glowing()
		K.S.Heat(hot)
		G.blaze.CFrame = SP * CFrame.new(G.ground(G.MIDDLE + V(0, 8, 2)))
		G.blazeLight.Brightness = math.max(1.8 * hot, 0.6 * k)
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
	-- cloud i comes down on the plain, `left` seconds before it strikes; s = any running clock
	function C.Comet(i: number, left: number, s: number)
		if left > 0.75 then
			return C.Hide(i)
		end
		local c = site.Clouds[i]
		local v = G.ground(V(c.X, TOP + 2, c.Z) + COME * 210 * left)
		fire.Body(i, v, -COME, 1.35)
		K.cloud(i, v, CFrame.Angles(5 * s + i, 4 * s, 3 * s))
	end
	-- and lies there, s seconds after it struck: two small bounces, its fire going down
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

	-- the eyes in the hollow: white, pupil, glint, twice
	local eyes: { any } = {}
	if not quick then
		for i = 1, 2 do
			eyes[i] = { white = C.New("Bit", V(0.62, 0.86, 0.24), K.glow(RGB(236, 240, 255)), true), pupil = C.New("Bit", V(0.34, 0.5, 0.16), RGB(30, 20, 56)), glint = C.New("Bit", V(0.13, 0.16, 0.1), K.glow(WHITE), true) }
		end
	end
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

	-- a. from below, for the first time: the blow still turns him; he opens his wings, shakes his head like a wet dog, sees them far
	-- under him, folds up and shoots past the lens
	local function shake(real: number)
		local t0 = K.now()
		local AWAKE, GO = 0.27 * real, 0.74 * real
		local live = table.clone(DAZED)
		local function ride(s: number): Vector3
			return V(0, -40 - 46 * s, 0)
		end
		beat("shake", real, { Mm = { 24, 28 }, Hand = 0.6, Roll = { -16, 5 }, Cam = function(): Vector3
			return SP * (ride(clock(t0)) + V(4, -13.5, 7.5))
		end, Look = function(): Vector3
			return SP * me.P
		end, Grade = { Tint = WHITE, Contrast = 0.07, Saturation = 0.08, In = 0.05 } }, function()
			C.Guard()
			K.away()
			B.Cut(true)
			S.Wads0()
			S.Rain(0)
			S.Streaks(0)
			S.Layout("fall")
			S.Light("storm", 0)
			S.Dark(9999)
			S.Rift(1)
			K.light(0.7)
			for i = 1, S.Puffs do -- the storm he was thrown out of, over him
				local a, r = i * 2.4, span(i, 16, 62)
				S.Puff(i, CFrame.new(r * cos(a), span(i + 3, -14, 12), r * sin(a)) * CFrame.Angles(0.3, i, 0.2), span(i + 5, 34, 52), if i % 3 == 0 then K.look.pale else K.look.storm)
			end
			for i = 10, 24 do -- small ones go up past the lens and him
				local a, r = i * 1.9, span(i, 9, 20)
				S.Wad(i, CFrame.new(r * cos(a), -56 - 6 * (i - 9), r * sin(a)) * CFrame.Angles(i, i, 0), span(i, 2.4, 6), if i % 3 == 0 then K.look.pale else K.look.storm)
			end
			x.gaze(nil)
			x.wings(nil)
			F.Flail = 1
		end, function(s, u, dt)
			local w = math.max(s - GO, 0)
			me.P = ride(s) + V(0, -430 * w * w, 0)
			local wet = smooth((s - AWAKE - 0.04) / 0.08) * (1 - smooth((s - GO + 0.24) / 0.12))
			local lean = 58 - 300 * (1 - out(s / AWAKE)) + 116 * smooth(w / 0.2)
			me.R = K.lean(lean, 0.7 * (1 - out(s / AWAKE)) + 0.1 * wet * sin(44 * s), PI - 0.35)
			live.Neck = V(-8 + 6 * wet, 46 * wet * sin(44 * s), 16 * wet * cos(44 * s)) * DEG
			live.Waist = V(-10, -18 * wet * sin(44 * s - 0.7)) * DEG
			F.Wind = 60
			K.lamp.CFrame = SP * CFrame.new(ride(s) + V(1, -7, 5))
			for i = 1, n do -- his three, away from him and down past the lens
				local a = i * 2.1 + 0.4
				K.cloud(i, ride(s) + V(9 * cos(a) - 2, 3 - 6 * i - 70 * s * s - 6 * s, 10 * sin(a) - 4), CFrame.Angles(3 * s + i, 3 * s, 2 * s))
			end
		end, {
			{ 0, "FallWind", { Volume = 0.6, Pitch = 1.1 } }, { 0, "ClothRush", { Volume = 0.6 } }, { AWAKE - 0.08, "WingUnfurl", { Volume = 0.7 } }, { AWAKE - 0.08, function()
				x.pose(live, 0.16, out)
				x.wings("hover")
				F.Flail = 0.25
			end }, { AWAKE + 0.03, "FeatherFlutter", { Volume = 0.9, Pitch = 1.15 } }, { AWAKE + 0.08, function()
				K.sweat(7)
				x.shed(6)
			end }, { AWAKE + 0.24, function()
				K.sweat(6)
			end }, { GO - 0.18, function() -- there they are
				x.gaze(function(): Vector3?
					return SP * (me.P + V(-6, -200, 30))
				end)
			end }, { GO - 0.1, "BreathIn", { Volume = 0.5 } }, { GO, "DiveWhoosh", { Volume = 0.9 } }, { GO, function()
				x.pose(DIVE, 0.12, out)
				x.wings("ride")
				F.Flail = 0.1
			end }, { GO + 0.15, "WhooshBy", { Volume = 0.9, Pitch = 1.1 } }, { GO + 0.15, { 0.6, 0.3 } },
		})
	end

	-- b. with him, at his shoulder: he goes down like an arrow, the plain comes up, the three clouds are nearer and nearer. grab = the quick film's: the
	-- hand is on the first one here already, and the lightning goes between
	local BESIDE = { { 0.5, -1, 0 }, { -8, 5, 15 }, { 10, 1, 22 } } -- right of the first one's way, over it, ahead of it
	local function bolt(v: Vector3, a: Vector3, b: Vector3, width: number) -- from v + a to v + b, across the picture
		K.strike(1)
		S.Bolt(v + a, v + b, width)
		x.flash(0.3)
	end
	local function dive(real: number, grab: boolean)
		local t0 = K.now()
		local from = if grab then at(290, 0, 176) else at(317, 0, 285)
		local HIT = if grab then 0.74 * real else 99
		local wide, back = 0, 0
		local function by(a: number, b: number, c: number, lag: number?): () -> Vector3
			return function(): Vector3
				return SP * (me.P + DOWN * (a - back * (lag or 0)) + R * b + OVER * c)
			end
		end
		beat("dive", real, { Mm = { 24, 30 }, Hand = 0.9, Roll = { -12, 7 }, Cam = { by(-11, 7, 1.5, 1), by(-6.5, 5.6, 0.6, 1) }, Look = { by(20, -3, 1), by(13, -2, 1.5) }, Grade = G.DAY }, function()
			C.Guard()
			G.burning() -- the plain; the clouds without their shapes
			x.pose(DIVE, 0.02)
			F.Flail = 0.12
			F.Wind = 190
			K.light(0.45)
		end, function(s, u, dt)
			G.goAway(dt)
			me.P = from + DOWN * SPEED * s
			local off = math.max(s - HIT, 0)
			back = 34 * off -- the blow: the lens falls behind him, he is seen turning over
			me.R = PRONE * CFrame.Angles(0, 0.16 * sin(5 * s) - 5 * off, 0) * CFrame.Angles(4 * off, 0, 0)
			K.lamp.CFrame = SP * CFrame.new(me.P + DOWN * 3 + R * 6 + OVER * 4)
			local gap = if grab then 30 - 25.2 * smooth(s / (0.55 * real)) else 46 - 39.4 * (0.4 * u + 0.6 * smooth(u))
			for i = 1, n do
				local q = BESIDE[i]
				local v = me.P + DOWN * (gap + q[3] + (if i == 1 then 150 * off else 30 * off)) + R * (q[1] + (if i == 1 then -34 * off else 0)) + OVER * q[2]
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
			{ 0, if grab then "DiveWhoosh" else "WhooshFast", { Volume = 0.8 } }, { 0.02, "FallWind", { Volume = 0.6, Pitch = 1.2 } }, { 0.08, "ClothRush", { Volume = 0.6 } }, { 0, { 0.5, real } },
			{ 0.5 * real, "WhooshLow", { Volume = 0.6, Pitch = 1.2 } }, { (if grab then 0.3 else 0.5) * real, function()
				x.pose(REACH, 0.2, out)
			end }, { (if grab then 0.45 else 0.75) * real, K.petCry(1, 0.35, 1) },
		})
		if grab then
			K.more({ { HIT - 0.16, "CloudHit", { Volume = 0.6 } }, { HIT, function()
				local v = me.P + DOWN * 5
				bolt(v, R * 13 + OVER * 10, R * -11 - OVER * 9, 0.5)
				B.Star(v + DOWN * 4, 11, 0.12)
				x.pose(FallPoses.arch, 0.05)
				F.Flail = 1
			end }, { HIT + 0.07, function() -- they fall past it: it strikes again beside them
				bolt(me.P + DOWN * 9, R * 9 + OVER * 12, R * -14 + OVER * 2, 0.4)
			end }, { HIT + 0.15, function()
				bolt(me.P + DOWN * 14, R * 16 - OVER * 6, R * -9 + OVER * 9, 0.5)
			end }, { HIT, "HitThunder1", { Volume = 0.9, For = 2, FadeOut = 1.5 } }, { HIT, { 1.4, 0.35 } }, { HIT + 0.02, "CloudCrackle", { Volume = 0.7 } } })
		end
	end

	-- c. slow, from his side: his hand on the edge of the first cloud, and in the dark of its hollow two eyes open. The lightning goes
	-- between them
	local function eye(real: number)
		local PACE = 3.2
		local len = real / PACE
		local HIT = 0.84 * len
		local from = at(226, 0, 127)
		local TURN = CFrame.lookAt(Vector3.zero, R * 0.8 - DOWN * 0.6, OVER) -- its hollow looks at him and past him at the lens
		local mid = if J then J.Mid[1] else 1.9
		local grip, rest = from, Vector3.zero
		local live = table.clone(REACH)
		local function by(a: number, b: number, c: number): () -> Vector3 -- round his hand
			return function(): Vector3
				return SP * (grip + DOWN * a + R * b + OVER * c)
			end
		end
		beat("eye", real, { Pace = PACE, Mm = { 32, 37 }, Hand = 0.5, Roll = { 5, -7 }, Soft = 0.3, Cam = { by(-1.6, 15, 2.4), by(-1, 13.4, 1.2) }, Look = { by(-0.6, 0, 0.4), by(-0.4, 0, 0.1) } }, function()
			B.Cut(true)
			S.Streaks(0)
			K.light(0.8)
			for i = 2, n do
				C.Hide(i)
			end
			x.pose(live, 0.01)
			F.Flail, F.Wind = 0.05, 60
			x.gaze(function(): Vector3?
				return SP * (grip + DOWN * 2 + R * 0.6)
			end)
		end, function(s, u, dt)
			G.goAway(dt)
			local off = math.max(s - HIT, 0)
			local go = from + DOWN * SPEED * s
			local turn = TURN * CFrame.Angles(0.05 * sin(30 * s), 0, 0.06 * sin(24 * s)) * CFrame.Angles(14 * off, 0, 9 * off)
			local v = go + DOWN * 2.2 + (DOWN * 44 - OVER * 12) * off
			K.cloud(1, v, CFrame.Angles(0, -PI, 0) * turn)
			grip = go + DOWN * 2.2 + TURN * V(1.72, -0.2, -0.95)
			me.R = PRONE * CFrame.Angles(0, rad(-38), 0) * CFrame.Angles(0.04 * sin(26 * s) + 11 * off, 0, 0)
			live.RArm = V(-46 + 8 * sin(20 * s), 0, 14) * DEG -- back along his side, never between the lens and his face
			if off == 0 then
				rest = grip - me.R * (me.R:Inverse() * (K.handAt("Left") - me.P)) - go -- his hand stays on it
				me.P = go + rest - DOWN * 1.8 * (1 - smooth(u / 0.12))
			else
				me.P = go + rest - DOWN * 40 * off + OVER * 14 * off
			end
			K.lamp.CFrame = SP * CFrame.new(grip + R * 5 + OVER * 3)
			-- the eyes: shut, open, a blink, wide
			local open = smooth((u - 0.2) / 0.07) * (1 - bump((u - 0.42) / 0.09)) * (1 + 0.2 * smooth((u - 0.6) / 0.08))
			local hollow = CFrame.new(v) * turn * CFrame.new(0, 1.5 - mid, -0.34)
			for i, e in eyes do
				local side = if i == 1 then -0.46 else 0.46
				local k = math.max(open, 0.07)
				if e.white.p then
					e.white.p.Size = e.white.size * V(1, k, 1)
					e.pupil.p.Size = e.pupil.size * V(1, k, 1)
				end
				C.Put(e.white, hollow * CFrame.new(side, 0, 0))
				C.Put(e.pupil, if open > 0.2 then hollow * CFrame.new(side + 0.09, -0.02, -0.12) else nil)
				C.Put(e.glint, if open > 0.7 then hollow * CFrame.new(side + 0.17, 0.14, -0.21) else nil)
			end
			C.Flush()
		end, {
			{ 0, "WhooshLow", { Volume = 0.7, Pitch = 0.8 } }, { 0.1 * len, "CloudHit", { Volume = 0.6 } }, { 0.12 * len, { 0.4, 0.2 } }, { 0.24 * len, "PetGreet", { Volume = 0.8, Pitch = 1.2 } }, { 0.36 * len, "Heartbeat", { Volume = 0.7 } },
			{ 0.6 * len, "CloudCrackle", { Volume = 0.6 } }, { HIT, function()
				bolt(grip + DOWN * 0.6 - R * 1.5, OVER * 13 - DOWN * 5, OVER * -13 + DOWN * 5, 0.8)
				B.Star(grip - R * 3, 11, 0.06)
				x.pose(FallPoses.arch, 0.05)
				F.Flail = 0.6
			end }, { HIT, "HitThunder1", { Volume = 1, For = 2, FadeOut = 1.5 } }, { HIT, { 1.6, 0.4 } }, { HIT + 0.01, K.petCry(1, 0.5, 1) }, { HIT + 0.02, "WhooshFast", { Volume = 0.7 } },
		})
	end

	-- d. the lens goes backward before him, low over the grass: he throws his wings open, comes down on his seat and skips after it like a
	-- flat stone, three times, turning; what every touch throws up is left standing behind him. `from` = the second of the course it begins at
	local TOUCH = { { 0.75, 150, 0 }, { 1.25, 100, 9 }, { 1.7, 62, 6 }, { 2.05, 34, 3.4 } } -- when, how far from his spot, how high he came to it
	local STOP, CUT = 2.9, 2.45
	local TURNS = rad(201.3 + 720) -- until he sits with his face to the next shot's lens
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
		local live = table.clone(SKIM)
		beat("skip", real, { Mm = { 24, 30 }, Hand = 0.7, Roll = { 7, -4 }, Cam = function(): Vector3
			local t = clock(t0) + from
			return SP * at(course(t) - 25 + 11 * smooth((t - 0.6) / 1.3), 8.4 - 1.6 * smooth(t / 2.3), 2.3 + 0.9 * smooth((t - 0.7) / 0.5))
		end, Look = function(): Vector3
			local d, h = course(clock(t0) + from)
			return SP * at(d + 2, 0, 2.6 + h * 0.8)
		end, Grade = G.DAY }, function()
			B.Cut(true)
			S.Streaks(0)
			F.Wind = 0
			if x.env.stage then
				x.env.stage.Ground()
			end
			K.light(0.6)
			for i = 1, n do
				C.Hide(i)
			end
			for _, e in eyes do
				C.Put(e.white)
				C.Put(e.pupil)
				C.Put(e.glint)
			end
			x.gaze(nil)
			x.pose(DIVE, 0.02)
			x.wings("ride")
			F.Flail = 0.2
		end, function(s, u, dt)
			G.goAway(dt)
			local t = s + from
			local d, h = course(t)
			me.P = at(d, 0, stand + h)
			me.R = turned(t) * CFrame.Angles(rad(-128 * (1 - smooth((t - 0.16) / 0.4))), 0, 0)
			live.Root = V(32 + 10 * sin(9 * t), 0, 9 * sin(7 * t)) * DEG
			K.lamp.CFrame = SP * CFrame.new(me.P + D * 7 + R * 4 + UP * 3)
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
			C.Flush()
		end, (function()
			local list: { { any } } = { { 0, "FallWind", { Stop = true, FadeOut = 0.5 } }, { 0, "WhooshBig", { Volume = 0.8, Land = 0.68 - from } } }
			local OPEN = math.max(0.2 - from, 0)
			table.insert(list, { OPEN, function()
				x.pose(BRAKE, 0.2, out)
				x.wings("flare")
				F.Flail = 0.35
			end })
			table.insert(list, { OPEN, "WingSlam", { Volume = 0.9 } })
			table.insert(list, { 0.66 - from, "WhooshBy", { Volume = 1, Pitch = 1.1 } })
			table.insert(list, { 0.6 - from, function()
				x.pose(live, 0.14, out)
			end })
			for i, q in TOUCH do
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

	-- e. still, before him: he slides in on his seat and stops, five stars round his head. One cloud comes down beside him, one behind
	-- that: he hops at each. The last one comes down right behind him
	local function thud(v: Vector3, i: number) -- one of them comes down: fire and dust away from the lens, never between it and him
		fire.Hit(v + V(2, 0, -7), 0.22, DIRT)
		B.Star(v + V(0, 5, -3), 30, 0.2)
		for j = 1, 9 do
			B.Add("Boom", { v = v + V(span(j + i, -2.4, 2.4), span(j + 5, 0.5, 3), -1.5), vel = V(span(j + 9, -13, 13), span(j + 2 * i, 12, 32), -span(j + 14, 4, 16)), drag = 2.2, fall = -4, size = { 1, span(j + 3 * i, 2, 3.4), 0.1 }, grow = 0.35, life = span(j + 20, 0.7, 1.2), tone = Meteors.VIOLET.fire, spin = 0.25 })
		end
		for j = 1, 12 do
			local a = PI * (j - 0.5) / 12
			B.Add(if j % 4 == 0 then "Clod" else "Lump", { v = v + V(3 * cos(a), 0.8, -2 * sin(a)), vel = V(40 * cos(a), if j % 4 == 0 then 34 else 6, -34 * sin(a) - 4), drag = if j % 4 == 0 then 0.3 else 2.4, fall = if j % 4 == 0 then 70 else 0, size = if j % 4 == 0 then { 0.2, 0.34, 0.2 } else { 0.9, span(j + i, 1.5, 2.5), 0.1 }, grow = 0.35, life = span(j + 7 * i, 0.8, 1.2), tone = if j % 4 == 0 then SOIL else DUSTY, spin = 0.4, floor = FLOOR })
		end
	end
	local function sit(real: number)
		local AT = if quick then { 0.57, 0.99 } else { 0.85, 1.47 }
		local hits: { [number]: number } = { real, AT[2], AT[1] }
		local live = table.clone(STARS)
		local target: Vector3? = nil
		beat("sit", real, { Mm = { 28, 33 }, Hand = 0.25, Ease = "Out", Cam = { ground(V(-4.4, TOP + 1.7, 24)), ground(V(-5.6, TOP + 1.5, 19.5)) }, Look = { ground(V(-5.4, TOP + 2.3, 9)), ground(V(-2.2, TOP + 2.6, 5)) } }, function()
			fire.Cut()
			K.light(0.7)
			x.pose(live, 0.3, smooth)
			x.wings("ride")
			F.Flail = 0.3
			x.gaze(function(): Vector3?
				return target
			end)
		end, function(s, u, dt)
			G.goAway(dt)
			local t = CUT + s
			local d = course(t)
			local hop, jolt, aside = 0, 0, 0
			for i = 2, n do -- he goes up with each of them, and round to it
				local w = (s - hits[i]) / 0.36
				if w > 0 then
					local big = if i == 2 then 1.6 else 1
					hop += if w < 1 then 4 * big * w * (1 - w) else 0
					jolt += bump(w * 0.8)
					aside += (if i == 2 then -0.1 else 0.55) * smooth(w)
				end
			end
			local back = 5 * smooth((t - STOP) / 0.2) * (1 - smooth((t - STOP - 0.2) / 0.3)) -- the stop throws him forward and back
			me.P = at(d, 0, stand + hop)
			me.R = turned(t) * CFrame.Angles(0, aside, 0)
			local calm = smooth((t - STOP + 0.25) / 0.3)
			local drunk = calm * (1 - smooth((s - hits[2] + 0.1) / 0.2))
			live.Neck = V(-4 + 11 * drunk * sin(8 * t) + 22 * smooth((s - real + 0.34) / 0.2), 0, 17 * drunk * cos(8 * t)) * DEG
			live.Root = V(10 + 20 * (1 - calm) - 3 * back, 0, 6 * drunk * cos(8 * t + 0.6)) * DEG
			live.LArm, live.RArm = V(-34 + 110 * jolt, 0, -26 - 46 * jolt) * DEG, V(-34 + 110 * jolt, 0, 26 + 46 * jolt) * DEG
			live.LLeg, live.RLeg = V(84 + 20 * jolt, 0, -22 - 12 * jolt) * DEG, V(84 + 26 * jolt, 0, 22 + 12 * jolt) * DEG
			K.lamp.CFrame = SP * CFrame.new(ground(site.Player + V(1, TOP + 5, 7)))
			furrow(d)
			if t > STOP - 0.3 then
				dizzy(t - STOP + 0.3, 0)
			end
			for i = 1, n do
				if s < hits[i] then
					C.Comet(i, hits[i] - s, s)
				else
					C.Lies(i, s - hits[i])
				end
			end
			if s > real - 0.45 then -- its light on the ground before its thunder
				local k = (s - real + 0.45) / 0.45
				G.blaze.CFrame = SP * CFrame.new(ground(site.Clouds[1] + V(0, TOP + 5, 1)))
				G.blazeLight.Brightness = 2.4 * k * k
				S.Heat(0.5 * k * k)
			end
			C.Flush()
		end, (function()
			local list: { { any } } = { { 0, "RockDebris", { Volume = 0.5, Pitch = 1.2 } }, { STOP - CUT, "BodyThud", { Volume = 0.6, Pitch = 1.2 } }, { STOP - CUT, "DizzyStars" }, { real - 0.5, "WhooshBig", { Volume = 0.9, Land = 0.5 } }, { real - 0.34, function()
				target = SP * ground(site.Clouds[1] + V(8, 60, 6))
			end } }
			for i = 2, n do
				local c = site.Clouds[i]
				table.insert(list, { hits[i] - 0.22, "WhooshFast", { Volume = 0.6, Pitch = 0.8 } })
				table.insert(list, { hits[i], "HitBoom", { Volume = 0.8, Pitch = 1.3 - 0.1 * i } })
				table.insert(list, { hits[i], { 1.1, 0.3 } })
				table.insert(list, { hits[i], function()
					x.flash(0.15)
					thud(ground(V(c.X, TOP, c.Z)), i)
					target = SP * ground(V(c.X, TOP + 2.5, c.Z))
				end })
				table.insert(list, { hits[i] + 0.36, "BodyThud", { Volume = 0.6, Pitch = 1.3 } })
			end
			return list
		end)())
	end

	-- f. from high over him: the last cloud breaks the ground open under him, he shoots up out of the fire at the lens, on his back, and hangs
	-- there for a moment, his stars still round his head, the crater far below him
	local function crash(real: number)
		local PEAK, UPS = 60, 0.4
		local t0 = K.now()
		beat("crash", real, { Mm = { 26, 24 }, Hand = 0.7, Roll = { 10, -9 }, Ease = "Out", Cam = { ground(V(-3, PEAK + 6, 14)), ground(V(-3.6, PEAK + 9.5, 12.5)) }, Look = function(): Vector3
			return SP * me.P:Lerp(ground(V(-1, 0, 4)), 0.17 - 0.12 * smooth(clock(t0) / 0.5))
		end, Grade = { Tint = WHITE, Contrast = 0.08, Saturation = 0.1, In = 0.02 } }, function()
			S.Wads0()
			C.Blow()
			x.gaze(function(): Vector3?
				return SP * ground(V(-3.4, PEAK + 9.5, 13))
			end)
			x.pose(FLUNG, 0.05, out)
			x.wings("flare")
			F.Flail = 0.7
			K.light(0.7)
			for _, q in marks do -- the furrow's end was where the crater is now
				if q.d < 24 then
					C.Put(q.q)
				end
			end
		end, function(s, u, dt)
			C.Burn(dt, 1 - 0.4 * smooth(s / 1.6))
			me.P = ground(site.Player + V(0.8 * s, TOP + stand + (PEAK - TOP - stand) * (1 - (1 - s / UPS) ^ 2), 3.6 * s))
			me.R = CFrame.Angles(0, PI - 0.5 + 1.6 * s, 0) * CFrame.Angles(rad(72) + 0.3 * sin(5 * s), 0, 0)
			K.lamp.CFrame = SP * CFrame.new(me.P + V(1, 6, 5))
			dizzy(1 + s, 0)
			for i = 1, n do
				local c = site.Clouds[i]
				fire.Body(i, ground(V(c.X, TOP, c.Z - 2)), V(0, -1, 0), 1.5, 1 - 0.55 * smooth(s / 1.6))
			end
			C.Flush()
		end, {
			{ 0, "HitCrater", { Volume = 1.15 } }, { 0, "LandingBoom", { Volume = 0.6 } }, { 0.01, { 3, 1 } }, { 0.1, "WhooshBig", { Volume = 0.8, Pitch = 1.1 } }, { 0.12, "RockDebris", { Volume = 0.8 } }, { 0.2, "ClothRush", { Volume = 0.6 } },
			{ real * 0.55, "Hush", { For = 0.5, To = 0.15 } },
		})
	end

	-- g. close to his face: he lands on his seat, shakes the stars off, sees the three of them and gets up. Its last picture is the pick's
	local function rest(real: number)
		local k = if quick then 0.72 else 1
		local DROP, SHED, UPS, STAND = 0.15 * k, 0.4 * k, 0.84 * k, 1.2 * k
		local live = table.clone(STARS)
		local seat, stands = CFrame.lookAt(Vector3.zero, V(2.1, 0, 6.9)), CFrame.lookAt(Vector3.zero, V(MID.X - site.Player.X, 0, MID.Z - site.Player.Z))
		local home = false
		beat("rest", real, { Mm = { 32, 12 / math.tan(rad(site.Fov) / 2) }, Hand = 0, Ease = "InOut", Cam = { ground(V(-2.2, 2.4, 14.8)), ground(V(-1.2, 2.8, 15.8)), ground(site.Pick) }, Look = { ground(V(-3.9, 2.5, 7.5)), ground(V(-1.8, 3.4, 5)), ground(site.PickAim) }, Grade = { Tint = WHITE, In = 0.3 } }, function()
			G.smoke(true)
			fire.Cut()
			x.pose(live, 0.04)
			x.wings("ride")
			x.gaze(function(): Vector3?
				return SP * ground(V(-2, 3.4, 15))
			end)
			F.Flail = 0.1
			K.light(0.6)
		end, function(s, u, dt)
			C.Burn(dt, 0.6 * (1 - smooth((u - 0.4) / 0.4)))
			if J then
				for i = 1, n do
					J.Shape(i, smooth((s - 0.2) / 0.35))
				end
			end
			F.Breath = 1 - 0.7 * smooth((u - 0.6) / 0.3)
			K.light(0.6 * (1 - smooth((u - 0.7) / 0.3)))
			K.lamp.CFrame = SP * CFrame.new(ground(site.Player + V(3, 5, 7)))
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

	local slow: number
	if quick then
		G.looksBack(4.9)
		dive(1.05, true)
		skip(0.42)
		sit(1.35)
		slow = K.now()
		crash(0.58)
		rest(1.2)
		return { { At = slow + 0.24, Speed = 0.24, For = 0.3, In = 0.05, Out = 0.15 } }
	end
	G.looksBack(7)
	shake(1.25)
	dive(1.3, false)
	eye(1.35)
	skip(0.12)
	sit(2.05)
	slow = K.now()
	crash(0.78)
	rest(1.75)
	return { { At = slow + 0.3, Speed = 0.24, For = 0.45, In = 0.06, Out = 0.2 } }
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
