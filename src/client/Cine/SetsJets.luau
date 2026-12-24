--!nocheck
-- Cine/SetsJets (2026-12-23): the film of the Aero Jet Wings, "The launch" (docs/SET_FILMS.md). A flight deck floats over a sea of cloud in the
-- golden evening, and machines put him together: four robot arms lift the thunder wings off his back and lock the new pair on part by part. Then
-- the tests, a stat each: the turbines run up and he has to run with them (SPEED), a light goes along the wings (FLIGHT TIME), the burners fire
-- while two arms hold him by his feet (WING POWER). Red, amber, green; the catapult; over the edge the burners cough out, he stands in the air,
-- drops, and they catch. The camera is a machine's eye until the start: from above, the front, the side or behind, on rails; once it hangs between
-- two grippers, once it sits on the tip of a wing, and at the end it flies along and leans with him.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local Jets = { Slot = "Jets", Once = true }
local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, RGB, rad = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, UP, ZERO = Color3.new(1, 1, 1), Vector3.yAxis, Vector3.zero

local LAMP, OFF, CYAN = RGB(255, 222, 150), RGB(74, 64, 104), RGB(96, 232, 255)
local RED, AMBER, GREEN = RGB(255, 58, 44), RGB(255, 104, 8), RGB(64, 255, 110)
local FLAME = { WHITE, RGB(200, 248, 255), RGB(96, 226, 255), RGB(52, 160, 255), RGB(44, 96, 255) } -- a burner from the nozzle to its tip
local CLOUD, STEAM, SPARKS = RGB(255, 240, 220), RGB(255, 240, 226), { WHITE, RGB(150, 240, 255), RGB(255, 210, 120) }
-- the painted sky of the golden hour; it is not in Sets.SKIES, so its faces go into the films' sky by hand (sunset)
local GOLD = { Bk = "124466990131462", Dn = "109795172041738", Ft = "128011750037912", Lf = "105912992470724", Rt = "89453489092793", Up = "131175105331759" }

-- key times in scene seconds: everything below follows from them, so both cuts share all of it. A beat the short cut leaves out lies before 0
local WHOLE = { rings = { 0.65, 1.1, 1.55 }, rise = 2, off = 3.45, side = 4.75, lock = { 5.4, 6.6, 7.85 }, near = 5.95, front = 7.2, spin = 8.65, light = 10, burn = 11.75, drop = 13.1,
	lamps = { 13.45, 13.9, 14.35 }, go = 14.35, ride = 14.38, over = 15.58, edge = 15.65, fall = 15.75, boom = 16.05, round = 16.3, hero = 17.5, Length = 20.25 }
local SHORT = { rings = { -20, -19, -18 }, rise = -17, off = -16, side = -15, lock = { -14, -12, 0.95 }, near = -13, front = -11, spin = 1.4, light = 1.4, burn = 1.4, drop = 1.4,
	lamps = { 1.75, 2.2, 2.65 }, go = 2.65, ride = 2.68, over = 3.88, edge = 3.95, fall = 4.05, boom = 4.35, round = 4.6, hero = 4.6, Length = 7.05 }
local DECK_END = -206
local GRADE = { Saturation = -0.12, Brightness = 0.04, Contrast = -0.04, In = 0.1 } -- the game's own grading makes the painted gold mustard

do -- his poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	local P = BodyPose.POSES
	-- on the turning table: arms out for balance; then his head goes back to the eye above him
	P.jetsRide = { RootDrop = V(0.06), Waist = D(-6), Neck = D(6), LArm = D(14, 0, -38), RArm = D(14, 0, 38), LElbow = D(26), RElbow = D(26), LLeg = D(16, 0, -10), RLeg = D(16, 0, 10), LKnee = D(-32), RKnee = D(-32) }
	P.jetsUp = { Waist = D(12), Neck = D(40), LArm = D(-6, 0, -22), RArm = D(-6, 0, 22), LElbow = D(18), RElbow = D(18), LLeg = D(4, 0, -5), RLeg = D(-6, 0, 5), LKnee = D(-6), RKnee = D(-4) }
	-- between the four machines: shoulders up, hands before the chest, a look to each side
	P.jetsPeekL = { RootDrop = V(0.06), Waist = D(-8, 24, 5), Neck = D(6, 50, 6), LArm = D(58, 0, 30), RArm = D(58, 0, -30), LElbow = D(104), RElbow = D(104), LLeg = D(18, 0, 7), RLeg = D(12, 0, -7), LKnee = D(-34), RKnee = D(-26) }
	P.jetsPeekR = { RootDrop = V(0.06), Waist = D(-8, -24, -5), Neck = D(6, -50, -6), LArm = D(58, 0, 30), RArm = D(58, 0, -30), LElbow = D(104), RElbow = D(104), LLeg = D(12, 0, 7), RLeg = D(18, 0, -7), LKnee = D(-26), RKnee = D(-34) }
	-- the old pair goes up without him: one hand after it
	P.jetsAfter = { Waist = D(12, -8), Neck = D(32, 6), LArm = D(152, 0, -24), RArm = D(24, 0, 30), LElbow = D(14), RElbow = D(26), LLeg = D(-8, 0, -4), RLeg = D(8, 0, 6), LKnee = D(-2), RKnee = D(-16) }
	-- shoved from behind, belly first; then the chin goes up and the back straight
	P.jetsJolt = { RootDrop = V(0.03), Waist = D(22), Neck = D(-16), LArm = D(-40, 0, -44), RArm = D(-40, 0, 44), LElbow = D(26), RElbow = D(26), LLeg = D(-18, 0, -6), RLeg = D(26, 0, 6), LKnee = D(-8), RKnee = D(-38) }
	P.jetsStraight = { Waist = D(9), Neck = D(26), LArm = D(-14, 0, -7), RArm = D(-14, 0, 7), LElbow = D(2), RElbow = D(2), LLeg = D(0, 0, -3), RLeg = D(0, 0, 3), LKnee = D(0), RKnee = D(0) }
	-- a turbine on each side of his face: a look at the one, a look at the other, and both bang on
	P.jetsEarL = { Waist = D(4, 6), Neck = D(3, 46, 0), LArm = D(-4, 0, -9), RArm = D(-4, 0, 9), LElbow = D(8), RElbow = D(8), LLeg = D(0, 0, -3), RLeg = D(0, 0, 3), LKnee = D(0), RKnee = D(0) }
	P.jetsEarR = { Waist = D(4, -6), Neck = D(3, -46, 0), LArm = D(-4, 0, -9), RArm = D(-4, 0, 9), LElbow = D(8), RElbow = D(8), LLeg = D(0, 0, -3), RLeg = D(0, 0, 3), LKnee = D(0), RKnee = D(0) }
	P.jetsSqueeze = { RootDrop = V(0.05), Waist = D(-7), Neck = D(-7), LArm = D(34, 0, 14), RArm = D(34, 0, -14), LElbow = D(84), RElbow = D(84), LLeg = D(14, 0, 5), RLeg = D(14, 0, -5), LKnee = D(-28), RKnee = D(-28) }
	P.jetsProud = { Waist = D(10), Neck = D(2, 0, -7), LArm = D(-12, 0, -24), RArm = D(-12, 0, 24), LElbow = D(20), RElbow = D(20), LLeg = D(0, 0, -5), RLeg = D(0, 0, 5), LKnee = D(0), RKnee = D(0) }
	-- the last lock lifts him off his feet
	P.jetsToes = { Waist = D(8), Neck = D(12), LArm = D(18, 0, -58), RArm = D(18, 0, 58), LElbow = D(24), RElbow = D(24), LLeg = D(16, 0, -5), RLeg = D(-10, 0, 5), LKnee = D(-34), RKnee = D(-12) }
	-- the run on the spot (Step swings arms and legs round it)
	P.jetsRun = { Root = D(-10), Waist = D(-14), Neck = D(20), LArm = D(8, 0, -10), RArm = D(8, 0, 10), LElbow = D(86), RElbow = D(86), LLeg = D(20), RLeg = D(20), LKnee = D(-52), RKnee = D(-52) }
	-- he shows the wings to himself: arms off the body, the head after the light
	P.jetsAdmire = { Waist = D(6), Neck = D(4), LArm = D(20, 0, -52), RArm = D(20, 0, 52), LElbow = D(30), RElbow = D(30), LLeg = D(-2, 0, -7), RLeg = D(6, 0, 7), LKnee = D(-4), RKnee = D(-12) }
	-- held by the feet, flat in the air like a flag
	P.jetsFlag = { Waist = D(10), Neck = D(44), LArm = D(158, 0, -30), RArm = D(158, 0, 30), LElbow = D(12), RElbow = D(12), LLeg = D(-4, 0, -4), RLeg = D(-4, 0, 4), LKnee = D(-3), RKnee = D(-3) }
	-- a sprinter's start: on the marks, set
	P.jetsMarks = { Root = D(-52), RootDrop = V(0.44), Waist = D(-14), Neck = D(56), LArm = D(68, 0, -16), RArm = D(68, 0, 16), LElbow = D(3), RElbow = D(3), LLeg = D(112, 0, -7), RLeg = D(34, 0, 7), LKnee = D(-118), RKnee = D(-82) }
	P.jetsSet = { Root = D(-72), RootDrop = V(0.26), Waist = D(-10), Neck = D(64), LArm = D(84, 0, -16), RArm = D(84, 0, 16), LElbow = D(3), RElbow = D(3), LLeg = D(108, 0, -7), RLeg = D(44, 0, 7), LKnee = D(-84), RKnee = D(-34) }
	-- on the catapult: pressed flat, arms along the body
	P.jetsShot = { Waist = D(8), Neck = D(52), LArm = D(-58, 0, -16), RArm = D(-58, 0, 16), LElbow = D(6), RElbow = D(6), LLeg = D(-10, 0, -4), RLeg = D(-10, 0, 4), LKnee = D(-8), RKnee = D(-8) }
	-- over the edge: he runs on, on nothing; then he drops
	P.jetsAir = { Waist = D(4), Neck = D(4), LArm = D(0, 0, -62), RArm = D(0, 0, 62), LElbow = D(24), RElbow = D(24), LLeg = D(22), RLeg = D(22), LKnee = D(-58), RKnee = D(-58) }
	P.jetsDrop = { Waist = D(-16), Neck = D(34), LArm = D(158, 0, -34), RArm = D(158, 0, 34), LElbow = D(10), RElbow = D(10), LLeg = D(52, 0, -16), RLeg = D(30, 0, 16), LKnee = D(-30), RKnee = D(-54) }
	P.jetsUpward = { Waist = D(6), Neck = D(30), LArm = D(-20, 0, -14), RArm = D(-20, 0, 14), LElbow = D(6), RElbow = D(6), LLeg = D(-6, 0, -3), RLeg = D(-6, 0, 3), LKnee = D(-6), RKnee = D(-6) }
	-- the last picture: along the left wing, along the right one, a pat for the turbine behind his shoulder
	P.jetsBankL = { Waist = D(8, 14), Neck = D(24, 46, 8), LArm = D(-10, 0, -74), RArm = D(-40, 0, 26), LElbow = D(16), RElbow = D(18), LLeg = D(-12, 0, -8), RLeg = D(-18, 0, 8), LKnee = D(-18), RKnee = D(-30) }
	P.jetsBankR = { Waist = D(8, -14), Neck = D(24, -46, -8), LArm = D(-40, 0, -26), RArm = D(-10, 0, 74), LElbow = D(18), RElbow = D(16), LLeg = D(-18, 0, -8), RLeg = D(-12, 0, 8), LKnee = D(-30), RKnee = D(-18) }
	P.jetsPat = { Waist = D(6, 10), Neck = D(30, 30, 10), LArm = D(164, 0, -30), RArm = D(-30, 0, 34), LElbow = D(112), RElbow = D(16), LLeg = D(-12, 0, -8), RLeg = D(-18, 0, 8), LKnee = D(-18), RKnee = D(-30) }
end

-- the face of an avatar that can move it (Sets.MOOD knows only the shared poses): how it looks from this second on
local AWE = { JawDrop = 0.55, LeftEyeUpperLidRaiser = 0.9, RightEyeUpperLidRaiser = 0.9, LeftOuterBrowRaiser = 1, RightOuterBrowRaiser = 1 }
local JOY = { JawDrop = 0.35, LeftLipCornerPuller = 1, RightLipCornerPuller = 1, LeftCheekRaiser = 0.6, RightCheekRaiser = 0.6 }
local STRAIN = { LeftEyeClosed = 0.5, RightEyeClosed = 0.5, LeftBrowLowerer = 1, RightBrowLowerer = 1, LeftLipStretcher = 0.7, RightLipStretcher = 0.7 }

------------------------------------------------------------------------------------------------------------ small helpers

-- how a machine moves: off at once, a stop, a small overshoot
local function over(u)
	u = math.clamp(u, 0, 1) - 1
	return 1 + 2 * u * u * u + u * u
end
local EASE = { over = over, soft = smooth, hit = function(u)
	return math.clamp(u, 0, 1) ^ 2.2
end }

local function tint(list, c) -- nothing is written while a lamp keeps its colour
	if list.c ~= c then
		list.c = c
		for _, p in ipairs(list) do
			p.Color = c
		end
	end
end

local function kick(t, k) -- up in a blink, then it dies away
	return if t <= 0 then 0 else math.min(t * 24, 1) * math.exp(-(k or 7) * t)
end

local function sunset()
	local sky = Lighting:FindFirstChild("FilmSky")
	for face, id in if sky then GOLD else {} do
		sky["Skybox" .. face] = "rbxassetid://" .. id
	end
end

-- where a part of a model stands from the model's own 0,0,0 (at = where the model was put down)
local function rest(w, at, p)
	return (w.Space * at):ToObjectSpace(p.CFrame)
end

------------------------------------------------------------------------------------------------------------ the robot arms

local SHOULDER, UPPER, FORE, GRASP = V(0, 5, 0), 11, 10, 2.7 -- as in tools/art/wing_sets_jets.py
local HINGE = CF(0.95, 0, -1.55)

-- two bones and a hand: where the joints are so that the grip holds the point `hold` and looks along `way` (set space)
local function solve(a, hold, way, open, bend)
	local from = a.at + SHOULDER
	local d = hold - way * GRASP - from
	local far, dir = math.clamp(d.Magnitude, 3.5, UPPER + FORE - 0.1), if d.Magnitude > 0.1 then d.Unit else UP
	local up = (bend or UP) - dir * dir:Dot(bend or UP)
	up = if up.Magnitude > 0.05 then up.Unit else V(-a.side, 0, 0)
	local c = (UPPER * UPPER + far * far - FORE * FORE) / (2 * UPPER * far)
	local elbow, wrist = from + (dir * c + up * math.sqrt(math.max(1 - c * c, 0))) * UPPER, from + dir * far
	local flat = V(dir.X, 0, dir.Z)
	if flat.Magnitude > 0.05 then
		a.yaw = flat
	end
	local grip = CFrame.lookAlong(wrist, way, if math.abs(way.Y) > 0.96 then V(0, 0, 1) else UP)
	local j = a.joints
	j[1], j[2], j[3], j[4] = CFrame.lookAlong(a.at, a.yaw), CFrame.lookAlong(from, elbow - from, up), CFrame.lookAlong(elbow, wrist - elbow, UP), grip
	j[5] = grip * CF(-0.95, 0, -1.55) * ANG(0, rad(open), 0) * CF(0.95, 0, 1.55)
	j[6] = grip * HINGE * ANG(0, -rad(open), 0) * HINGE:Inverse()
end

-- a move of an arm: { the second it sets out, seconds, how, where its grip goes, the way it points, how far it opens (degrees), where its elbow bends to }. Places are given
-- for the arm at the back right and mirrored for the others; a function gives a place and a way in set space
local function aim(a, key, T)
	local p, way = key[4], key[5]
	if type(p) == "function" then
		p, way = p(T, a)
	else
		p, way = V(p.X * a.side, p.Y, p.Z * a.fore), V(way.X * a.side, way.Y, way.Z * a.fore)
	end
	return p, way.Unit
end

local function arms(w, T)
	local S, K = w.Set, w.K
	for _, a in S.arms do
		local keys, n = a.keys, 1
		while keys[n + 1] and T >= keys[n + 1][1] do
			n += 1
		end
		local k, b = keys[n], keys[n - 1]
		local p, way = aim(a, k, T)
		local open = k[6] or 0
		if b and T < k[1] + k[2] then
			local u = EASE[k[3]]((T - k[1]) / k[2])
			local p0, way0 = aim(a, b, T)
			p, way, open = p0:Lerp(p, u), way0:Lerp(way, u), (b[6] or 0) + (open - (b[6] or 0)) * u
			way = if way.Magnitude > 0.05 then way.Unit else -UP
		end
		solve(a, p, way, open, k[7])
	end
	w.Show(S.near, T < K.hero)
	w.Show(S.back, T < K.over)
	w.Show(S.late, T >= K.over)
	w.Show(S.fine, T < K.front or T >= K.spin)
	for i, l in S.limbs do
		S.places[i] = w.Space * l.arm.joints[l.kind] * l.rel
	end
	workspace:BulkMoveTo(S.limbParts, S.places, Enum.BulkMoveMode.FireCFrameChanged)
end

------------------------------------------------------------------------------------------------------------ the wings in pieces

-- the new pair comes in four lots: the pack on his back, the inner blades with the big turbines, the outer blades above and below. HAND = where a
-- grip holds one (from the wings' root, right side), FROM = where it comes from, TURN = how far it is turned then
local LOCK = { A = 1, B = 2, C = 3, D = 3 }
local HAND = { A = V(0, -0.2, 1.5), B = V(2.5, 1.9, 1.9), C = V(4.3, 2.9, 2.9), D = V(2.9, -2.1, 2.8) }
local FROM = { A = V(0, 0.7, 9), B = V(3.6, 1, 1.2), C = V(8, 5, 4), D = V(8, -0.5, -3) }
local TURN = { A = 0, B = -14, C = -34, D = 26 }
local GROUP = { TopInner = "B", CoreTop = "B", BottomInner = "A", CoreBottom = "A", Mount = "A", TopOuter = "C", BottomOuter = "D" }
local NOZZLE = { { "CoreTop", V(2.08, 1.876, 1.257), V(-0.24, -0.058, 0.969), 1 }, { "CoreBottom", V(1.132, -1.337, 1.457), V(-0.484, 0.087, 0.871), 0.72 } }
local TIP = V(8.131, 6.365, 3.631)

local function mirrored(v, side)
	return V(v.X * side, v.Y, v.Z)
end

-- how far a lot still is from its place, as a turn and a shift about its hand (set space): brought quickly, a stop to aim, and slammed in
local function shift(w, g, side, T)
	local t = w.K.lock[LOCK[g]]
	if T >= t then
		return nil, w.back * (mirrored(HAND[g], side) * w.fit)
	end
	local u = 1 - 0.62 * over(span(T, t - 0.62, t - 0.36)) - 0.38 * span(T, t - 0.11, t) ^ 2
	local h = w.back * (mirrored(HAND[g], side) * w.fit)
	local to = h + mirrored(FROM[g], side) * u
	return CF(to) * ANG(0, 0, rad(TURN[g]) * side * u) * CF(-h), to
end

local function lit(e, on) -- a strip of light on the loose wings: dark glass until its light is on
	if e.isLit ~= on then
		e.isLit = on
		e.p.Material, e.p.Color = if on then Enum.Material.Neon else Enum.Material.SmoothPlastic, if on then e.color else RGB(44, 74, 104)
	end
end

-- the light that runs along a wing from the shoulder to its tip: 0 .. 1 (left first, then right)
local function run(K, T, side)
	return span(T, K.light + (if side < 0 then 0.22 else 0.96), K.light + (if side < 0 then 0.84 else 1.58))
end

local function wingsOn(w, T)
	local K, me, g = w.K, w.Me, w.new
	local on = T >= K.side and T < K.drop
	g:Show(on)
	if not on then
		return
	end
	-- flat in the air the pack tilts back up, so that the wings stand over him and the nozzles do not point at the sky
	local tilt = if T >= K.burn then rad(44) * over(span(T, K.burn + 0.2, K.burn + 0.55)) else 0
	local cf = me.Torso.CFrame * g.Attach * ANG(tilt, 0, 0)
	w.back = w.Space:ToObjectSpace(cf)
	local shiver = if T >= K.spin and T < K.light then smooth((T - K.spin) / 0.8) elseif T >= K.burn + 0.2 then 1.6 else 0
	local f = shiver * 1.6 * math.sin(T * 61)
	local spread = if T >= K.light and T < K.burn then 10 * smooth((T - K.light) / 0.4) else 0
	g:Pose(cf, f + spread * 0.5, -spread * 0.6, f * 1.6 + spread * 0.4, 0, w.fit)
	-- the lots that are on their way, and those that are not there yet
	local stage = if T >= K.front then 3 elseif T >= K.near then 2 else 1
	if stage ~= w.stage then
		w.stage = stage
		for _, e in g.all do
			e.p.Transparency = if LOCK[e.lot] <= stage then e.trans else 1
		end
	end
	if T < K.lock[3] then
		local moved = {}
		for lot, n in LOCK do
			if n <= stage and T < K.lock[n] then
				moved[lot] = { [-1] = w.Space * shift(w, lot, -1, T) * w.Space:Inverse(), [1] = w.Space * shift(w, lot, 1, T) * w.Space:Inverse() }
			end
		end
		for i, e in g.all do
			local m = moved[e.lot]
			if m then
				g.cfs[i] = m[e.at] * g.cfs[i]
			end
		end
		workspace:BulkMoveTo(g.list, g.cfs, Enum.BulkMoveMode.FireCFrameChanged)
	end
	-- its lights
	for _, e in g.all do
		if e.glow then
			local at = if e.core then K.spin + 0.25 elseif w.Short then K.lock[3] else K.light + (if e.at < 0 then 0.22 else 0.96) + (if e.outer or e.lot == "D" then 0.34 else 0.06)
			lit(e, T >= at)
		end
		if e.fan then
			e.speed = if T >= K.spin + 0.1 then 24 else 0
		end
	end
	return cf
end

-- the spark of that light, on the edge of the wing
local function spark(w, T)
	local K, S = w.K, w.Set
	local side = if T < K.light + 0.92 then -1 else 1
	local u = run(K, T, side)
	local on = T >= K.light and T < K.burn and u > 0 and u < 1
	S.spark.Transparency = if on then 0 else 1
	S.sparkTrail.Enabled = on and u < 0.97
	S.sparkLight.Brightness = if on then 2.6 else 0
	if on then
		local s = w.fit
		local a, b, c = V(0.5, 1.2, 0.2), V(2.3, 2.6, 0.7), TIP
		local v = smooth(u)
		local p = if v < 0.28 then a:Lerp(b, v / 0.28) else b:Lerp(c, (v - 0.28) / 0.72) + V(0, 0.9 * math.sin(math.pi * (v - 0.28) / 0.72), 0)
		w.lightAt = w.Space * w.back * (mirrored(p, side) * s)
		S.spark.CFrame = CF(w.lightAt) * ANG(T * 9, T * 7, 0)
	end
end

------------------------------------------------------------------------------------------------------------ the burners

-- where a nozzle is and where it blows, from the turbine's own part: the loose pair and his own have the same ones
local function nozzle(j, own, fit)
	local p = if own then j.own else j.loose
	if not p then
		return nil
	end
	return p.CFrame * (j.at * fit), p.CFrame:VectorToWorldSpace(j.way)
end

local function burners(w, T, power, back) -- power 0 .. 1.3; back = the way the air goes past him (world), it bends the flames
	local S, FX, own = w.Set, w.FX, T >= w.K.drop
	for k, j in w.jets do
		local at, way = nil, nil
		if power > 0.05 then
			at, way = nozzle(j, own, w.fit)
		end
		if at and back then
			way = (way * 0.55 + back).Unit
		end
		for i, b in S.flames[k] do
			local on = at ~= nil and power > 0.16 * i
			b.Transparency = if on then 0 else 1
			if on then
				local far = (0.2 + (i - 0.5) * 0.95 * (0.7 + 0.45 * power)) * j.size * 1.25 + 0.16 * i * math.noise(T * 31, k * 7.3, i)
				b.CFrame = CFrame.lookAlong(at + way * far, way, if math.abs(way.Y) > 0.95 then Vector3.xAxis else UP) * ANG(0, 0, T * 11 + i * 0.8 + k)
			end
		end
		if k <= 2 then
			w.fires[k].Set(if at then at + way * 0.8 else ZERO, at ~= nil and power > 0.5, if way then -way else nil)
		end
	end
end

------------------------------------------------------------------------------------------------------------ him

local HANG = CF(0, 4.7, 2.9) * ANG(rad(-84), 0, 0) -- his feet in the grippers, his head towards the runway

local function down(K, T) -- along the deck, faster and faster, and over its end: there the burners cough out, he stands in the air and drops
	if T < K.edge then
		return V(0, 3.4, DECK_END * span(T, K.go, K.edge) ^ 2)
	end
	local f = math.max(T - K.fall - 0.07, 0)
	return V(0, 3.4 - 260 * f * f, DECK_END - 24 * (1 - math.exp(-(T - K.edge) / 0.065)))
end

-- round the tower (its axis stands at 50.5, -127): in from the right over the camera's head, before it, behind it, and out past the wind sock
local ROUND = { V(128, 84, -104), V(92, 66, -146), V(54, 45, -160), V(29, 42, -150), V(25, 43, -126), V(48, 41, -102), V(74, 36, -116), V(69, 29, -146), V(45, 22, -161), V(19, 18.5, -179), V(-16, 20, -206) }

-- the last picture: he has swung out of the runway's line (28 degrees), the lens looks back along it and flies with him, ahead, on his left, a
-- little lower. So he comes three-quarters from the front, left of the middle, his near wing over the middle of the picture
local OUT = CF(0, 0, -320) * ANG(0, rad(-28), 0)
local LENS, AIM = V(-4.55, -3.14, -17.74), V(-4.55, -0.36, 2.06) -- from the middle of his way

local function heroAt(w, T)
	local t = math.max(T - w.K.hero, 0)
	local bank = smooth((t - 0.15) / 0.35) - 2 * smooth((t - 0.95) / 0.45) + 1.5 * smooth((t - 1.75) / 0.4) -- left, right, and a little left to stay
	local mid = OUT * V(0, 13, if w.Calm then 0 else -92 * t)
	return mid, bank, mid + OUT:VectorToWorldSpace(V(-bank, 0.45 * math.sin(t * 2.6) - 0.5 * math.abs(bank), 0))
end

local EXTRA = {}
local function body(w, T)
	local K, me = w.K, w.Me
	me.Flying, me.Roll, me.Grounded = false, 0, true
	table.clear(EXTRA)
	local E = EXTRA
	if T < K.side then
		local turn = 90
		for _, t in K.rings do
			turn -= 30 * over(span(T, t, t + 0.24))
		end
		me.Feet = w.Space * ANG(0, rad(turn), 0)
	elseif T < K.spin then -- every lock shoves him a little; the last one lifts him off his feet
		local shove = 0.75 * kick(T - K.lock[1], 5) + 0.25 * kick(T - K.lock[3], 6)
		local lift = 1.1 * over(span(T, K.lock[3] - 0.04, K.lock[3] + 0.14)) * (1 - smooth(span(T, K.lock[3] + 0.36, K.lock[3] + 0.56))) - 0.3 * kick(T - K.lock[2], 9)
		me.Grounded = lift < 0.03
		me.Feet = w.Space * CF(0, math.max(lift, 0), -shove)
		E.Neck = V(0, 0, 0.3 * kick(T - K.lock[2], 6) * math.sin(T * 52))
		if lift > 0.1 then -- his feet look for the floor
			E.LLeg, E.RLeg = V(0.5 * math.sin(T * 26), 0, 0), V(-0.5 * math.sin(T * 26), 0, 0)
		end
	elseif T < K.light then -- the turbines push, the arms hold: he runs on the spot, faster and faster
		local t = T - K.spin
		local a = smooth((t - 0.1) / 0.3)
		local p = if t < 1 then 6 * t + 11 * t * t else 17 + 28 * (t - 1)
		local s, c = math.sin(p), math.cos(p)
		me.Feet = w.Space * CF(0, 0.12 * a * math.abs(c), -0.5 * a + 0.05 * a * math.sin(T * 70))
		me.Grounded = false
		E.LLeg, E.RLeg = V(0.95 * a * s, 0, 0), V(-0.95 * a * s, 0, 0)
		E.LKnee, E.RKnee = V(-0.6 * a * c, 0, 0), V(0.6 * a * c, 0, 0)
		E.LArm, E.RArm = V(-0.8 * a * s, 0, 0), V(0.8 * a * s, 0, 0)
		E.Root = V(-0.12 * a, 0.1 * a * s, 0)
	elseif T < K.burn then
		me.Feet = w.Space
		me.Look = w.lightAt
	elseif T < K.drop then
		local u = over(span(T, K.burn + 0.2, K.burn + 0.55))
		local n = u * 0.09
		me.Grounded = u < 0.05
		me.Feet = w.Space * CFrame.identity:Lerp(HANG, u) * CF(n * math.sin(T * 83), n * math.sin(T * 71), 0)
		local wave = 0.09 * u * math.sin(T * 38)
		E.Waist, E.LLeg, E.RLeg = V(wave, 0, 0), V(-wave * 1.4, 0, 0), V(-wave * 1.4 + 0.05 * u * math.sin(T * 44), 0, 0)
		E.LArm, E.RArm = V(0.12 * u * math.sin(T * 41), 0, 0), V(0.12 * u * math.sin(T * 47), 0, 0)
	elseif T < K.go then
		local u = span(T, K.drop, K.drop + 0.24)
		me.Grounded = u > 0.6
		me.Feet = w.Space * (HANG * CF(0, 0, 0)):Lerp(CF(0, 0, 0.4), u * u)
		me.Look = w.P(0, 3, -40)
	elseif T < K.boom + 0.6 and T < K.round then
		local p = down(K, math.min(T, K.boom))
		local flat = smooth((T - K.go) / 0.12) * (1 - smooth((T - K.edge) / 0.08))
		me.Grounded = false
		if T >= K.boom then -- the burners catch: straight up
			local t = T - K.boom
			p += V(0, 130 * t + 700 * t * t, 0)
			me.Feet = w.Space * CF(p - V(0, me.StandY, 0)) * ANG(0, 5 * t, 0)
		elseif flat > 0.02 then
			me.Flying = flat > 0.9
			me:FlyAt(w.Space * p, V(0, 0, -1), 0, 66 * flat)
		else
			me.Feet = w.Space * CF(p - V(0, me.StandY, 0))
		end
		if T >= K.edge and T < K.boom then
			local t = T - K.edge
			local go = 1 - smooth((T - K.fall - 0.1) / 0.06)
			local s = math.sin(t * 84)
			E.LLeg, E.RLeg, E.LKnee, E.RKnee = V(1.05 * go * s, 0, 0), V(-1.05 * go * s, 0, 0), V(-0.5 * go * math.cos(t * 84), 0, 0), V(0.5 * go * math.cos(t * 84), 0, 0)
			E.LArm, E.RArm = V(-0.9 * go * s, 0, 0), V(0.9 * go * s, 0, 0)
			-- a look down, a look into the lens
			local low, lens = smooth((T - K.fall) / 0.03) * (1 - smooth((T - K.fall - 0.075) / 0.03)), smooth((T - K.fall - 0.08) / 0.03) * go
			E.Neck = V(-0.75 * low + 0.35 * lens, -0.95 * lens, 0)
		end
		w.at = p
	elseif T < K.hero then
		local p, d = w.round(span(T, K.round, K.hero - 0.02) ^ 0.94)
		me.Flying = true
		local bend = (w.lastDir or d):Cross(d).Y
		w.lastDir = d
		w.roll += (math.clamp(bend * 16, -1.2, 1.2) - w.roll) * 0.25
		me.Roll = w.roll
		me:FlyAt(w.Space * p, d, w.roll, 58)
		w.at = p
	else
		local _, bank, p = heroAt(w, T)
		me.Flying = true
		me.Roll = 0.24 * bank
		me:FlyAt(w.Space * p, OUT:VectorToWorldSpace(V(-0.1 * bank, 0.03, -1).Unit), 0.24 * bank, 52)
		w.at = p
		if T > K.hero + 2.05 then
			me.Look = workspace.CurrentCamera.CFrame.Position
		end
	end
	if T < K.light or (T >= K.burn and T < K.drop) or (T >= K.go and T < K.hero) then
		me.Look = if T >= K.rings[3] + 0.1 and T < K.rise then w.P(0, 60, 0) elseif T >= K.off + 0.4 and T < K.side then w.P(0, 16, -7) elseif T >= K.lock[2] + 0.24 and T < K.front then workspace.CurrentCamera.CFrame.Position
			else nil
	end
	me.Extra = E
end

local function face(w, T)
	local me = w.Me
	if not me.mask then
		return
	end
	local mood = nil
	for _, m in w.moods do
		if T >= m[1] then
			mood = m[2]
		end
	end
	for k, v in mood or {} do
		w.face[k] = (w.face[k] or 0) + (v - (w.face[k] or 0)) * 0.25
		me.mask[k] = w.face[k]
	end
	for k, v in w.face do
		if not mood or not mood[k] then
			w.face[k] = if v < 0.02 then nil else v * 0.75
			me.mask[k] = w.face[k] or 0
		end
	end
end

------------------------------------------------------------------------------------------------------------ the set

local function block(w, name, size, color)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Name, p.Material, p.Color, p.Size, p.Transparency = name, Enum.Material.Neon, color, size, 1
	p.CFrame, p.Parent = w.Space, w.Folder
	return p
end

local function ribbon(w, part, half, life, color)
	local t = Instance.new("Trail")
	for i, y in { half, -half } do
		local a = Instance.new("Attachment")
		a.Position, a.Parent = V(0, y, 0), part
		t["Attachment" .. (i - 1)] = a
	end
	t.Texture, t.FaceCamera, t.LightEmission, t.LightInfluence = TX.beamSoft or "", true, 0.4, 0
	t.Color, t.Lifetime, t.Transparency, t.WidthScale = color, life, FXKit.seqT({ 0, 0.1, 0.6, 0.45, 1, 1 }), FXKit.seq({ 1, 0.8, 0.2 })
	t.Enabled, t.Parent = false, part
	return t
end

function Jets.Build(w)
	local S = {}
	task.spawn(function() -- the sky's pictures, before the film needs them
		local list = {}
		for _, id in GOLD do
			table.insert(list, "rbxassetid://" .. id)
		end
		FXKit.load(list)
	end)
	local deck, table_ = w.Prop("JetsDeck", CF()), w.Prop("JetsTable", CF())
	S.table, S.sled, S.shield = table_, w.Prop("JetsSled", CF()), w.Prop("JetsShield", CF(0, -0.35, 19.6))
	S.rings, S.lane = {}, {}
	for i = 1, 3 do
		S.rings[i] = Sets.Parts(table_, "Glow" .. i)
	end
	for i = 1, 10 do
		S.lane[i] = {}
	end
	for _, p in Sets.Parts(deck, "GlowRun") do
		table.insert(S.lane[tonumber(p.Name:match("%d+$"))], p)
	end
	S.port, S.pod = Sets.Parts(deck, "GlowPort"), Sets.Parts(deck, "GlowPod")
	S.sledGlow, S.shieldGlow = Sets.Parts(S.sled, "Glow"), Sets.Parts(S.shield, "Glow")
	local tower = w.Prop("JetsTower", CF(50.5, 0, -127))
	S.top, S.tower, S.dish = Sets.Parts(tower, "GlowTop"), w.Space * CF(50.5, 0, -127), {}
	for i, p in Sets.Parts(tower, "Dish") do
		S.dish[i] = { p = p, rel = rest(w, CF(50.5, 0, -127), p) }
	end
	tint(Sets.Parts(tower, "GlowWin"), RGB(255, 226, 150))
	tint(S.port, RGB(255, 214, 140))
	tint(S.pod, CYAN)
	S.planes = {}
	for i, z in { -61, -86, -111 } do
		S.planes[i] = w.Prop("JetsPlane", CF(-38, 0, z) * ANG(0, rad(-52), 0))
	end
	-- the wind sock at the right edge of the deck
	S.sockAt = CF(20.6, 17.4, -168)
	S.sock = w.Prop("JetsSock", S.sockAt)
	S.cloth = {}
	for i = 1, 5 do
		local p = Sets.Parts(S.sock, "S" .. i)[1]
		S.cloth[i] = { p = p, rel = rest(w, S.sockAt, p) }
	end
	S.cones = {}
	for i, p in { V(-7, 0.2, 16.4), V(5.5, 0.2, 16.9), V(-15.8, 0.2, 6), V(16.6, 0.2, -4.5) } do
		S.cones[i] = { m = w.Prop("JetsCone", CF(p)), at = p, v = V((i % 2 - 0.5) * 14, 26 + 5 * i, 58 + 9 * i) }
	end
	-- the arms: every piece turns about a joint of its own
	S.arms, S.limbs, S.limbParts, S.places = {}, {}, {}, {}
	for _, at in { V(-14.5, 0, 11.5), V(14.5, 0, 11.5), V(-14.5, 0, -11.5), V(14.5, 0, -11.5) } do
		local a = { at = at, side = math.sign(at.X), fore = math.sign(at.Z), joints = {}, yaw = V(-at.X, 0, -at.Z).Unit }
		for k, name in { "JetsArmBase", "JetsArmUpper", "JetsArmFore", "JetsArmGrip" } do
			local m = w.Prop(name, CF(at))
			for _, p in Sets.Parts(m) do
				table.insert(S.limbs, { arm = a, rel = rest(w, CF(at), p), kind = if p.Name:find("FingerL") then 5 elseif p.Name:find("FingerR") then 6 else k })
				table.insert(S.limbParts, p)
			end
			if k == 4 then
				a.eye = Sets.Parts(m, "GlowEye")
			end
		end
		table.insert(S.arms, a)
	end
	S.back, S.near = { table_, S.cones[1].m, S.cones[2].m, S.cones[3].m, S.cones[4].m }, { S.sled, S.shield, S.planes[3] }
	for i, p in S.limbParts do
		table.insert(if S.limbs[i].arm.fore > 0 then S.back else S.near, p)
	end
	-- the clouds: a sea that the tower stands in, a finer one that comes through it round the deck, banks at the sides, and heads that he flies past
	w.Sea(-52, 6.8, CLOUD, 1, V(0, 0, -100), 1)
	S.fine = w.Sea(-33, 2, CLOUD, 1, V(0, 0, -110), 1)
	table.insert(S.fine, S.planes[2])
	S.late = {}
	for i, c in { { "Bank", -150, -10, 34, 0.8 }, { "Wad1", -45, -25, -14, 3.2 }, { "Wad2", 41, -23, 12, 2.7 }, { "Wad1", 47, -28, -21, 3.5 }, { "Wad2", -40, -27, 20, 2.8 }, { "Wad1", 74, -20, 78, 5 }, { "Wad2", 104, -22, 34, 6 },
		{ "Wad1", -36, -29, -214, 3.4 }, { "Wad2", -14, -36, -194, 3.2 }, { "Wad1", -62, -31, -172, 4.6 }, { "Wad2", -84, -28, -206, 5 }, { "Wad1", 92, -24, -236, 5.5 },
		{ "Wad2", 64, -6, -352, 5 }, { "Wad1", -72, -10, -392, 5.4 }, { "Wad2", 88, 0, -436, 6 }, { "Wad1", -60, -12, -474, 4.8 }, { "Wad2", 76, -8, -520, 5.4 }, { "Wad1", -90, 2, -566, 6 }, { "Wad2", 62, -10, -612, 5 } } do
		local late = c[4] < -300
		local p = w.Cloud(c[1], (if late then OUT * CF(c[2], c[3], c[4] + 320) else CF(c[2], c[3], c[4])) * ANG(0, i * 1.9, 0), c[5], CLOUD)
		if late then
			table.insert(S.late, p)
		end
	end
	-- the spark that runs along the wings, the flames, the ends of his contrails
	S.spark = block(w, "Spark", V(0.7, 0.7, 0.7), WHITE)
	S.sparkTrail = ribbon(w, S.spark, 0.42, 0.42, FXKit.cs(WHITE, CYAN))
	S.sparkLight = Instance.new("PointLight")
	S.sparkLight.Range, S.sparkLight.Color, S.sparkLight.Brightness, S.sparkLight.Shadows, S.sparkLight.Parent = 11, CYAN, 0, false, S.spark
	S.flames = {}
	for k = 1, 4 do
		S.flames[k] = {}
		for i, c in FLAME do
			local z = ({ 0.95, 1.2, 1.05, 0.8, 0.5 })[i] * (if k <= 2 then 1.15 else 0.85)
			S.flames[k][i] = block(w, "Flame", V(z, z, z * 1.35), c)
		end
	end
	S.tips = {}
	for i = 1, 2 do
		S.tips[i] = block(w, "Tip", V(0.2, 0.2, 0.2), WHITE)
		S.tips[i].Transparency = 1
		S.tips["t" .. i] = ribbon(w, S.tips[i], 0.3, 0.34, FXKit.cs(WHITE, RGB(255, 232, 210)))
	end
	-- wind for the turbines: streaks along the deck; steam out of the catapult's slot
	S.wind = w.Emitter(CF(0, 5.5, -36), V(24, 11, 2), { tex = TX.line or TX.streak, rate = 90, life = NumberRange.new(0.34, 0.5), size = FXKit.seq({ 3.4, 4.6, 3 }, 0.4), alpha = FXKit.fade(0.35, 0.15, 0.6), light = 0.5,
		speed = NumberRange.new(110, 150), dir = Enum.NormalId.Back, spread = Vector2.new(2, 2), orient = Enum.ParticleOrientation.VelocityParallel })
	S.steam = w.Emitter(CF(0, 0.4, 9), V(12, 0.3, 4), { tex = TX.dust or TX.smoke, rate = 12, life = NumberRange.new(0.8, 1.2), size = FXKit.seq({ 1, 2.6, 3.6 }, 0.3), alpha = FXKit.fade(0.6, 0.2, 0.5), light = 0.05, influence = 0.6,
		speed = NumberRange.new(3, 7), dir = Enum.NormalId.Top, spread = Vector2.new(16, 16), rot = NumberRange.new(0, 360) }) -- behind him: before him it hid him
	S.face, S.fill = w.Light(13), w.Light(34)
	return S
end

------------------------------------------------------------------------------------------------------------ what the arms do

local REST = { V(10, 2.6, 8.4), V(-0.5, -1, -0.35) }

local function armKeys(w)
	local K, me = w.K, w.Me
	local k = { {}, {}, {}, {} }
	local BACK, FRONT, ALL = { 1, 2 }, { 3, 4 }, { 1, 2, 3, 4 }
	local function add(which, t, sec, how, place, way, open, bend)
		for _, i in which do
			table.insert(k[i], { t, sec, how, place, way, open or 0, bend })
		end
	end
	local function part(lot, way, off) -- the grip on a lot of the new wings, wherever that is; off = so far from it
		return function(T, a)
			local _, h = shift(w, lot, a.side, T)
			return h + mirrored(off or ZERO, a.side), mirrored(way, a.side)
		end
	end
	local function old(_, a) -- on the old pair
		return w.oldAt * V(3.6 * a.side, 1.7, 0.9), V(-0.45 * a.side, -0.12, 0.88)
	end
	local function chin(_, a)
		local h = w.Space:PointToObjectSpace(me.Head.Position)
		return h + V(0, -0.56 * me.Head.Size.Y - 0.75, -0.8), V(0.1 * a.side, 0.7, 0.72)
	end
	local function foot(_, a) -- his ankle
		return w.Space:ToObjectSpace(me.Feet) * V(0.5 * a.side, 0.5, 0), V(-0.42 * a.side, 0.05, -0.9)
	end
	local function hip(T, a) -- on the inner blades while he runs
		return w.back * V(2.1 * a.side, 0.3, 1.3), V(-0.55 * a.side, -0.12, -0.83)
	end
	local function watch(x, y, z) -- like an animal that follows a fly
		return function(T, a)
			local p = V(x * a.side, y, z * a.fore)
			return p, w.Space:PointToObjectSpace(w.lightAt or me.Head.Position) - p
		end
	end
	local HEAD = V(0, 5, 0)
	local function stare(x, y, z)
		return function(_, a)
			local p = V(x * a.side, y, z * a.fore)
			return p, HEAD - p
		end
	end
	add(ALL, -30, 0, "soft", REST[1], REST[2])
	-- they wake, rise together, and look at him
	add(ALL, K.rise + 0.06, 0.42, "over", V(12, 23, 9.5), V(-0.2, 1, -0.15), 34)
	add(ALL, K.rise + 0.66, 0.36, "over", stare(7, 9.6, 6), nil, 12)
	add(ALL, K.rise + 1.14, 0.16, "over", stare(6.2, 8.8, 5.2), nil, 22)
	-- the front pair takes the thunder wings off his back, the others stand by
	add(FRONT, K.off, 0.36, "over", old, nil, 4)
	add(BACK, K.off, 0.4, "over", V(12, 13, 15), V(-0.6, -0.5, -0.6), 26)
	-- the pack, from behind; his chin, from the front
	add({ 1 }, K.side, 0, "soft", part("A", V(0, -0.04, -1)), nil, 8)
	add({ 1 }, K.lock[1] + 0.14, 0.3, "over", part("A", V(0, -0.04, -1), V(0, 0.8, 5)), nil, 40)
	add({ 2, 4 }, K.side, 0, "soft", V(13, 17, 14), V(-0.6, -0.5, -0.6), 26)
	add({ 3 }, K.side, 0, "soft", V(4.6, 2.4, 7.5), V(-0.3, 0.7, 0.6), 0)
	add({ 3 }, K.lock[1] + 0.12, 0.24, "over", chin, nil, 0)
	-- the inner blades
	add(BACK, K.near, 0, "soft", part("B", V(-0.8, -0.2, -0.56)), nil, 6)
	add(BACK, K.lock[2] + 0.1, 0.2, "over", part("B", V(-0.8, -0.2, -0.56), V(1.8, 0.4, 1.2)), nil, 42)
	add(FRONT, K.near, 0, "soft", V(13, 12, 10), V(-0.6, -0.5, -0.6), 26)
	-- the outer blades, all four at once
	add(BACK, K.front, 0, "soft", part("C", V(-0.66, -0.2, -0.72)), nil, 6)
	add(FRONT, K.front, 0, "soft", part("D", V(-0.62, -0.1, 0.78)), nil, 6)
	add(FRONT, K.lock[3] + 0.16, 0.26, "over", V(13, 7, 9), V(-0.7, -0.2, 0.6), 42)
	add(BACK, K.lock[3] + 0.16, 0.28, "over", V(14, 15, 11), V(-0.7, -0.5, -0.4), 42)
	-- the tests: they hold him, they watch, they hold him by the feet
	add(BACK, K.spin, 0, "soft", hip, nil, 8)
	add(FRONT, K.spin, 0, "soft", V(13, 15, 13), V(-0.5, -0.7, -0.4), 26)
	add(BACK, K.light, 0, "soft", watch(10.5, 7, 8), nil, 18)
	add(FRONT, K.light, 0, "soft", REST[1], REST[2])
	add(BACK, K.burn, 0, "soft", foot, nil, 4, V(0, 0.25, 1))
	add(FRONT, K.burn, 0.3, "over", V(6, 7.4, 11), V(-0.35, -0.05, 0.9), 46)
	-- they let go, get out of the way, and duck when it is green
	add(BACK, K.drop, 0.34, "over", V(11, 14, 13), V(-0.5, -0.6, -0.5), 46)
	add(FRONT, K.drop, 0.3, "over", V(17, 9, 13), V(-0.6, -0.4, 0.5), 40)
	add(ALL, K.go + 0.02, 0.2, "over", REST[1], REST[2])
	return k
end

------------------------------------------------------------------------------------------------------------ the film

local function stair(i) -- the cards of the last picture: stairs that rise to the right
	return UDim2.fromScale(0.5 + 0.1 * i, 0.995 - 0.195 * i)
end

local function card(w, i, at, sec, style)
	local c = w.deck.cards[i]
	c.free, c.holder.Visible = true, true
	if w.Calm then
		c.holder.Position, c.holder.Rotation = at, 0
	else
		TweenService:Create(c.holder, TweenInfo.new(sec, style or Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = at, Rotation = 0 }):Play()
	end
end

local function clank(size)
	return function()
		return FXKit.layers(R.impact(size, 1), R.embers(12, 22), if TX.spark then { n = 10, tint = "hot", spec = { tex = TX.spark, life = NumberRange.new(0.25, 0.5), size = FXKit.seq({ 0.9, 0.6, 0 }, 0.3),
			alpha = FXKit.fade(0, 0.02, 0.5), speed = NumberRange.new(14, 34), drag = 2, accel = V(0, -40, 0) } } else nil)
	end
end

function Jets.Film(w)
	local tier = w.Data.Tier or 4
	local def, was = WingsConfig.List[tier], WingsConfig.List[tier - 1]
	local K, S, me, FX = if w.Short then SHORT else WHOLE, w.Set, w.Me, w.FX
	w.K, w.def, w.Color = K, def, CYAN
	w.old, w.new = Sets.Wings(was.Tier, w.Folder), Sets.Wings(tier, w.Folder)
	w.new:Show(false)
	w.deck = w.St.cine.WingStats(w.St, tier)
	w.back, w.oldAt, w.fit, w.stage, w.roll, w.lastDir, w.lightAt, w.at, w.face = CF(0, 3.5, 0.6), CF(0, 3.5, 0.6), 1, 0, 0, nil, nil, ZERO, {}
	w.round = Sets.Curve(ROUND)
	w.moods = { { 0, AWE }, { K.lock[1], STRAIN }, { K.near, AWE }, { K.lock[2], STRAIN }, { K.lock[2] + 0.24, JOY }, { K.lock[3], AWE }, { K.spin, STRAIN }, { K.light, AWE }, { K.burn + 0.15, STRAIN }, { K.go, STRAIN }, { K.edge, AWE }, { K.boom, JOY } }
	-- which lot of the wings a part belongs to, and where its nozzles are
	w.jets = {}
	for _, e in w.new.all do
		local name = e.p.Name:gsub("Glow$", "")
		e.at = if name:sub(-1) == "L" then -1 else 1
		e.lot = GROUP[name:gsub("[LR]$", "")] or GROUP[name] or "A"
		e.core = e.p.Name:find("Core") ~= nil
		e.fan = e.core and not e.glow
		if e.fan then
			e.speed = 0
		end
		for n, z in NOZZLE do
			if e.p.Name == z[1] .. "L" or e.p.Name == z[1] .. "R" then
				local k = (n - 1) * 2 + (if e.at < 0 then 1 else 2)
				w.jets[k] = { name = e.p.Name, loose = e.p, at = e.rel0:PointToObjectSpace(mirrored(z[2], e.at)), way = e.rel0:VectorToObjectSpace(mirrored(z[3], e.at)), size = z[4] }
			end
		end
		if e.p.Name == "TopOuterL" or e.p.Name == "TopOuterR" then
			w["tip" .. e.p.Name:sub(-1)] = { name = e.p.Name, at = e.rel0:PointToObjectSpace(mirrored(TIP, e.at)) }
		end
	end
	w.fires = { FX.Fire(1, { Size = 1.5, Color = RGB(80, 200, 255), Wake = 0.25 }), FX.Fire(2, { Size = 1.5, Color = RGB(80, 200, 255), Wake = 0.25 }) }
	local keys = armKeys(w)
	for i, a in S.arms do
		a.keys = keys[i]
	end
	for i, c in S.cones do
		c.m:PivotTo(w.Space * CF(c.at) * ANG(0, i * 0.7, 0))
	end

	local shots, cues = {}, {}
	w.skies = {}
	-- Sky = how the painted sky hangs in this shot, in degrees: Y turns it (180 = its sun over the end of the deck, behind him when the lens looks
	-- him in the face), then X tips it about the world's X axis (+ = the sun, 25 up, stands lower there). A tip from the side makes the painted
	-- horizon slope, so those shots only turn it
	local function shot(o)
		table.insert(shots, o)
		table.insert(w.skies, { o.At, o.Sky or V(12, 180, 0) })
	end
	local function cue(t, o)
		if t >= 0 then
			o.At = t
			table.insert(cues, o)
		end
	end
	local function sound(t, key, opts)
		cue(t, { Sfx = key, Opts = opts })
	end
	local function world(p)
		return w.Space * p
	end
	local function T()
		return w.Film.T
	end
	local function chest()
		return me.Torso.Position
	end

	sound(0, "BedHangar")
	sound(0, "CueJets", { Land = K.boom })

	---------------------------------------------------------------- the third lock, the countdown and the start are the same in both cuts
	local function lock(i, size, lots)
		sound(K.lock[i] - 0.42, "RobotArm", { Land = 0.42, Pitch = 0.95 + 0.08 * i })
		cue(K.lock[i], { Sfx = "ClampLock", Opts = { Pitch = 0.94 + 0.06 * i }, Shake = { 0.35 + 0.15 * i, 0.22 }, Do = function()
			for _, g in lots do
				for _, side in if g == "A" then { 1 } else { -1, 1 } do
					local _, h = shift(w, g, side, K.lock[i])
					FX.Burst("JetsClank", clank(size), CF(world(h)), CYAN, 1)
				end
			end
			FX.Chunks({ At = chest() + V(0, 1, 0), N = 14, R = 1.6, Speed = 30, Size = { 0.12, 0.32 }, Life = 0.7, G = 70, Colors = SPARKS, Glow = true })
		end })
		sound(K.lock[i], "HitMetal", { Pitch = 1.1 + 0.08 * i, Volume = 0.4 })
	end
	lock(3, 4.5, { "C", "D" })
	sound(K.drop, "RobotArm")
	local function off(t, i, x) -- a card leaves the picture sideways, before the cut
		cue(t, { Do = function()
			card(w, i, UDim2.fromScale(x or 1.3, w.deck.cards[i].holder.Position.Y.Scale), 0.16, Enum.EasingStyle.Quad)
		end })
	end
	cue(K.drop + 0.2, { Sfx = "BodyThud", Opts = { Volume = 0.6 }, Shake = { 0.4, 0.2 }, Do = function()
		FX.Dust({ At = w.P(0, 0.3, 1.5), N = 8, R = 2, Out = 16, S0 = 1, S1 = 2.4, Life = 0.6, Color = STEAM, Alpha = 0.6, Clear = V(0, 0, -1) })
	end })
	sound(K.drop + 0.1, "StoneRise", { Volume = 0.5, Pitch = 1.3 })
	for i = 1, 2 do
		sound(K.lamps[i], "CountBeep")
	end
	sound(K.lamps[2] + 0.12, "Hush", { For = K.go - K.lamps[2] - 0.14, To = 0.08 })
	sound(K.go - 0.02, "CountBeep", { Pitch = 1.5 })
	cue(K.go, { Sfx = "LaunchWhoosh", Shake = { 1.4, 0.9 }, Do = function()
		me:Mode("lie")
		w.Flash(RGB(255, 238, 208), 0.1)
		w.St.punch(64, 0.25)
		FX.Dust({ At = w.P(0, 0.6, 3), N = 22, R = 2, Out = 60, S0 = 3, S1 = 10, Life = 1.1, Color = STEAM, Alpha = 0.35, Clear = V(0, 0, -1) })
		FX.Puffs({ At = w.P(0, 2, 10), N = 5, R = 3, Vel = V(0, 10, 26), Out = 12, S0 = 0.04, S1 = 0.17, Life = 1.1, Color = STEAM, Alpha = 0.1 })
	end })
	sound(K.go, "Afterburner")
	sound(K.go, "HitSub", { Volume = 0.8 })
	sound(K.ride + 0.1, "WhooshBy")
	sound(K.edge - 0.1, "WhooshFast")
	-- the burners cough out
	cue(K.fall - 0.03, { Sfx = "Hush", Opts = { For = K.boom - K.fall, To = 0.02 }, Do = function()
		FX.Dust({ At = chest() + V(0, 0, 1.5), N = 10, R = 0.6, Out = 10, S0 = 0.8, S1 = 2.6, Life = 0.5, Color = RGB(150, 140, 170), Alpha = 0.35 })
	end })
	cue(K.boom, { Sfx = "SonicBoom", Shake = { 2, 0.8 }, Do = function()
		local p = world(down(K, K.boom))
		w.Flash(RGB(255, 242, 214), 0.16)
		w.St.punch(74, 0.3)
		FX.Ring({ At = p, R0 = 4, R1 = 120, Sec = 0.75, H = 14, Color = CYAN, Floor = false })
		FX.Ring({ At = p - V(0, 5, 0), R0 = 2, R1 = 70, Sec = 0.6, H = 8, Color = WHITE, Floor = false })
		FX.Puffs({ At = p - V(0, 2, 0), N = 12, R = 6, Out = 74, S0 = 0.07, S1 = 0.3, Life = 1.2, Color = STEAM, Flat = true })
		FX.Chunks({ At = p, N = 26, R = 2, Dir = V(0, -1, 0), Spread = 0.9, Speed = 90, Size = { 0.3, 1 }, Life = 0.8, G = 40, Colors = { CYAN, WHITE }, Glow = true })
	end })
	sound(K.boom, "HitBoom", { Volume = 0.8 })
	sound(K.boom, "HitSub", { Volume = 0.8 })
	-- the last picture: a skip comes here
	cue(K.hero, { Keep = true, Do = function(film)
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = "sky", At = UDim2.fromScale(0.235, 0.75), Size = UDim2.fromScale(0.42, 0.2) })
		S.tips.t1:Clear()
		S.tips.t2:Clear()
		me:Mode("fly")
		me:Bend(nil, nil)
		for _, t in if me.Wings then me.Wings:GetDescendants() else {} do
			if t:IsA("Trail") then
				t.MaxLength = 0.5
			end
		end
		if film.T > K.hero + 0.3 then
			w.deck.final()
			for i, c in w.deck.cards do
				c.holder.Position, c.holder.Rotation = stair(i), 0
			end
		end
	end })
	sound(K.hero, "Fanfare", { Volume = 0.55 })
	sound(K.hero + 0.1, "GlideShimmer", { Volume = 0.5 })
	for i = 1, 3 do
		cue(K.hero + 0.1 + 0.28 * i, { Sfx = "CountBeep", Opts = { Pitch = 0.9 + 0.12 * i, Volume = 0.6 }, Do = function()
			w.deck.cards[i].holder.Position = stair(i - 1) -- it climbs from the stair below
			card(w, i, stair(i), 0.34)
			w.deck.count(i, 0.5)
		end })
	end

	local eye = (me.StandY or 3) + 1.6 -- the height of his eyes
	local ride = { At = K.ride, Cam = if w.Calm then V(13.5, 5, -32) else function() -- on the wing, ahead of him
		return world(w.at + V(8.4, 1.5, -7.4))
	end, Look = function()
		return world(w.at + V(-0.4, 0.9, 0.2))
	end, Mm = { 30, 22 }, Hand = 0.8, Roll = { 2, -7 }, Ease = "In", Pace = 1, Sky = V(0, 148, 0) }
	local overEdge = { At = K.over, Cam = V(9, 8.4, DECK_END - 34), Look = function()
		return world(w.at + V(0, 1 + 0.12 * math.max(0, w.at.Y), 0))
	end, Mm = { 25, 28 }, Hand = 0.35, Pace = 1, Sky = V(0, 135, 0) }
	local count = { At = K.drop, Cam = { V(0, 2.5, -25), V(0, 2.3, -19.5) }, Look = { V(0, 2.5, 0), V(0, 2.3, 0) }, Mm = 40, Ease = "InOut", Sky = V(16, 180, 0) }
	local final = { At = K.hero, Cam = function()
		return world((heroAt(w, T())) + LENS)
	end, Look = function()
		return world((heroAt(w, T())) + AIM)
	end, Mm = { 25, 27.5 }, Hand = 0.18, Ease = "Out", Pace = 1, Sky = V(6, 194, 0) }
	w.last = final
	-- he goes straight up into the sun; the lens looks down at the clouds when the sky swings there
	local function sunAbove()
		table.insert(w.skies, { K.boom - 0.02, V(-41, 157, 0) })
	end
	if w.Short then
		shot({ At = 0, Cam = { V(0, 5.4, -28), V(0, 5.4, -23) }, Look = { V(0, 5.4, 0), V(0, 5.4, 0) }, Mm = 34, Grade = GRADE })
		for i, x in { 0.15, 0.85 } do -- red, amber; green blows them away
			cue(K.lamps[i], { Do = function()
				w.deck.enter(i, UDim2.fromScale(x, 0.72), if i == 1 then "Left" else "Right", 0.22, 0)
				w.deck.count(i, 0.35)
			end })
			off(K.go - 0.08, i, if i == 1 then -0.3 else 1.3)
		end
		shot(count)
		shot(ride)
		shot(overEdge)
		sunAbove()
		shot(final)
	else
		-- 1: straight down. The table turns him into line with the rail, a ring of lamps a step
		shot({ At = 0, Cam = { V(0, 50, 5.3), V(0, 39, 4.2) }, Look = V(0, 0, 0), Mm = 28, Ease = "Linear", Grade = GRADE })
		for i, t in K.rings do
			sound(t, "CountBeep", { Pitch = 0.9 + 0.1 * i })
			cue(t, { Sfx = "RobotArm", Opts = { Volume = 0.45, Pitch = 0.7 } })
			cue(t + 0.2, { Sfx = "ClampLock", Opts = { Volume = 0.35, Pitch = 0.8 }, Shake = { 0.2, 0.15 } })
		end
		-- 2: the four arms rise and look at him
		shot({ At = K.rise, Cam = { V(0, 7.4, -47), V(0, 6.4, -33) }, Look = { V(0, 7.4, 0), V(0, 6.4, 0) }, Mm = 30, Ease = "InOut" })
		sound(K.rise + 0.06, "RobotArm", { Pitch = 0.85 })
		sound(K.rise + 0.66, "RobotArm", { Pitch = 1.1 })
		sound(K.rise + 1.14, "RobotArm", { Pitch = 1.4, Volume = 0.6 })
		-- 3: from up there, between the grippers: the thunder wings come up without him, he looks after them
		shot({ At = K.off, Cam = { V(0, 14.6, -8.6), V(0, 17.2, -10.2) }, Look = { V(0, 4.4, 0.2), V(0, 4.2, 0.2) }, Mm = 34 })
		sound(K.off + 0.3, "ClampLock", { Pitch = 1.2, Volume = 0.6 })
		cue(K.off + 0.42, { Sfx = "FeatherFlutter", Do = function()
			FX.Burst("JetsLoose", function()
				return FXKit.layers(R.embers(10, 14), if TX.lightning then { n = 5, tint = "hot", spec = { tex = TX.lightning, book = "random", life = NumberRange.new(0.2, 0.35), size = NumberSequence.new(2.2), alpha = FXKit.fade(0, 0.05, 0.5), speed = NumberRange.new(2, 8) } } else nil)
			end, CF(chest() + V(0, 0.5, 1)), was.Colors.Secondary, 1)
		end })
		sound(K.off + 0.45, "RobotArm", { Pitch = 0.9 })
		-- 4: from the side, near: the pack bangs on; his chin goes up
		shot({ At = K.side, Cam = { V(14.6, 3.7, 0.5), V(12.6, 3.7, -0.3) }, Look = { V(0, 3.7, 0.5), V(0, 3.7, -0.3) }, Mm = 35, Ease = "InOut", Sky = V(0, 115, 0) })
		lock(1, 2.4, { "A" })
		sound(K.lock[1] + 0.12, "RobotArm", { Pitch = 1.5, Volume = 0.6 })
		-- 5: his face, and a turbine on each side of it
		shot({ At = K.near, Cam = { V(0, eye, -7.8), V(0, eye, -6.7) }, Look = { V(0, eye, 0), V(0, eye, 0) }, Mm = 44, Ease = "InOut", Sky = V(15, 180, 0) })
		lock(2, 1.6, { "B" })
		-- 6: from behind, up the runway: four arms, four blades
		shot({ At = K.front, Cam = { V(0, 4.8, 21), V(0, 5.6, 26) }, Look = { V(0, 4.8, 0), V(0, 5.6, 0) }, Mm = 33, Sky = V(-12, 180, 0) })
		-- 7: low on the rail: the turbines run up, and he runs with them
		shot({ At = K.spin, Cam = { V(-1.6, 2.7, -14.2), V(1.6, 2.7, -12.4) }, Look = { V(-1.6, 2.7, 0), V(1.6, 2.7, 0) }, Mm = 26, Sky = V(13, 194, 0) })
		sound(K.spin, "TurbineSpool")
		sound(K.spin + 0.3, "WindHiss", { Volume = 0.6 })
		cue(K.spin + 0.35, { Sfx = "SpeedRush", Opts = { Volume = 0.5 }, Do = function()
			w.deck.enter(1, UDim2.fromScale(0.83, 0.62), "Right", 0.3, 0)
			w.deck.count(1, 0.7)
			w.deck.streaks(1)
		end })
		off(K.light - 0.16, 1)
		-- 8: along the wing from its tip: the light comes out along it, then goes out along the other
		shot({ At = K.light, Cam = { V(-13.6, 8.5, -5.1), V(-12.2, 7.9, -4.1) }, Look = { V(-3.5, 6.3, 2.2), V(-3, 6.1, 1.9) }, Mm = 26, Ease = "InOut", Sky = V(0, 225, 0) })
		sound(K.light + 0.2, "SparkleRise", { Volume = 0.7 })
		sound(K.light + 0.94, "SparkleRise", { Volume = 0.7, Pitch = 1.12 })
		cue(K.light + 0.16, { Do = function()
			w.deck.enter(2, UDim2.fromScale(0.81, 0.7), "Right", 0.3, 0)
			w.deck.count(2, 1.3)
		end })
		off(K.burn - 0.16, 2)
		for i, t in { K.light + 0.84, K.light + 1.58 } do
			cue(t, { Sfx = "RingChime", Opts = { Pitch = 0.9 + 0.15 * i }, Do = function()
				FX.Burst("JetsTip", function()
					return FXKit.layers(R.twinkles(10), R.embers(10, 16))
				end, w.Space * w.back * (mirrored(TIP, if i == 1 then -1 else 1) * w.fit), CYAN, 1)
			end })
		end
		-- 9: from the side: the burners
		shot({ At = K.burn, Cam = { V(25, 5.4, 1.8), V(22.5, 5.4, 0.6) }, Look = { V(0, 5.4, 1.8), V(0, 5.4, 0.6) }, Mm = 37, Sky = V(0, 115, 0) })
		sound(K.burn, "Hush", { For = 0.18, To = 0.2 })
		cue(K.burn + 0.2, { Sfx = "Afterburner", Shake = { 1.3, 1.2 }, Do = function()
			FX.Dust({ At = w.P(0, 1, 3), N = 20, R = 2, Dir = V(0, 0.18, 1), Spread = 0.45, Out = 70, S0 = 2, S1 = 7, Life = 1.1, Color = STEAM, Alpha = 0.5 })
			FX.Ring({ At = w.P(0, 0.2, 1), R0 = 2, R1 = 44, Sec = 0.5, H = 5, Color = CYAN })
		end })
		sound(K.burn + 0.2, "HitBoom", { Volume = 0.6 })
		cue(K.burn + 0.5, { Sfx = "HitMetal", Opts = { Volume = 0.5, Pitch = 0.9 }, Do = function()
			w.deck.enter(3, UDim2.fromScale(0.84, 0.32), "Right", 0.26, 0)
			w.deck.count(3, 0.5)
		end })
		off(K.drop - 0.16, 3)
		for i = 1, 2 do
			cue(K.burn + 0.45 + 0.3 * i, { Do = function()
				FX.Dust({ At = w.P(0, 1.2, 6), N = 8, R = 2, Dir = V(0, 0.2, 1), Spread = 0.4, Out = 64, S0 = 2, S1 = 6, Life = 0.9, Color = STEAM, Alpha = 0.6 })
			end })
		end
		shot(count)
		shot(ride)
		shot(overEdge)
		sunAbove()
		-- 13: from the corner of the deck: round the tower, and out over the lens past the wind sock
		sound(K.round, "WhooshBig", { Land = 0.5 })
		sound(K.hero - 0.42, "WhooshBy")
		sound(K.hero - 0.36, "ClothRush")
		shot({ At = K.round, Cam = { V(19.4, 5, -197), V(18.6, 5.3, -196) }, Look = function()
			return world(V(46, 35, -130):Lerp(w.at, 0.3 + 0.55 * smooth(span(T(), K.hero - 0.5, K.hero - 0.12))))
		end, Mm = { 25, 27 }, Hand = 0.6, Sky = V(3, 203, 0) })
		shot(final)
	end

	local track = if w.Short then { { 0, "jetsStraight", 0.01 } } else { { 0, "jetsRide", 0.01 }, { K.rings[3] + 0.12, "jetsUp", 0.22 }, { K.rise + 0.3, "jetsPeekL", 0.16 }, { K.rise + 0.72, "jetsPeekR", 0.18 }, { K.rise + 1.14, "jetsPeekL", 0.18 },
		{ K.off, "stand", 0.01 }, { K.off + 0.4, "jetsAfter", 0.3 }, { K.side, "stand", 0.01 }, { K.lock[1] - 0.02, "jetsJolt", 0.07 }, { K.lock[1] + 0.26, "jetsStraight", 0.14 },
		{ K.near, "jetsEarL", 0.01 }, { K.near + 0.32, "jetsEarR", 0.13 }, { K.lock[2] - 0.03, "jetsSqueeze", 0.05 }, { K.lock[2] + 0.24, "jetsProud", 0.16 }, { K.front, "jetsStraight", 0.01 } }
	for _, k in { { K.lock[3] - 0.03, "jetsToes", 0.1 }, { K.lock[3] + 0.48, "stand", 0.2 } } do
		table.insert(track, k)
	end
	if not w.Short then
		for _, k in { { K.spin + 0.05, "jetsRun", 0.3 }, { K.light, "jetsAdmire", 0.01 }, { K.burn, "stand", 0.01 }, { K.burn + 0.17, "jetsFlag", 0.26 } } do
			table.insert(track, k)
		end
	end
	for _, k in { { K.drop, if w.Short then "stand" else "jetsFlag", 0.01 }, { K.drop + 0.06, "jetsMarks", 0.18 }, { K.lamps[2] - 0.02, "jetsSet", 0.16 }, { K.go, "jetsShot", 0.1 }, { K.edge - 0.02, "jetsAir", 0.05 }, { K.fall + 0.13, "jetsDrop", 0.05 },
		{ K.boom, "jetsUpward", 0.05 }, { K.round, "jetsShot", 0.01 }, { K.hero + 0.02, "flight", 0.01 }, { K.hero + 0.2, "jetsBankL", 0.3 }, { K.hero + 1, "jetsBankR", 0.38 }, { K.hero + 1.72, "jetsPat", 0.3 } } do
		if not (w.Short and k[1] == K.round and k[2] == "jetsShot") then
			table.insert(track, k)
		end
	end
	return {
		Length = K.Length, Settle = K.hero + 0.95, Shots = shots, Cues = cues, Track = track, Least = 1.2,
		Slow = { { At = K.fall - 0.02, Speed = 0.2, For = if w.Short then 0.6 else 1.1, In = 0.06, Out = 0.06 } },
		Look = { Sky = 1, Turn = 0, Haze = RGB(255, 226, 206), Cloud = RGB(255, 214, 178), Light = { ClockTime = 16.4, Brightness = 2.5, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(148, 124, 128),
			OutdoorAmbient = RGB(192, 162, 160), AtmosphereDensity = 0.2, AtmosphereColor = RGB(255, 222, 186), AtmosphereDecay = RGB(222, 134, 118) } },
		Start = function()
			sunset()
			me:Wear(tier) -- only a test needs it: after a purchase he has them already
			me:ShowWings(false)
			me:Mode("idle")
			if me.Wings then
				w.fit = me.Wings:GetScale() / w.new.Model:GetScale()
				for _, j in w.jets do
					j.own = me.Wings:FindFirstChild(j.name, true)
				end
				for _, s in { "L", "R" } do
					w["tip" .. s].own = me.Wings:FindFirstChild("TopOuter" .. s, true)
				end
			end
		end,
	}
end

------------------------------------------------------------------------------------------------------------ once a frame

local function hangSky(w, T)
	local sky, at = Lighting:FindFirstChild("FilmSky"), nil
	for _, k in w.skies do
		if T >= k[1] then
			at = k[2]
		end
	end
	if sky and at then
		sky.SkyboxOrientation = at
	end
end

local function lamps(w, T)
	local K, S = w.K, w.Set
	local now = if T >= K.go then GREEN elseif T >= K.lamps[2] then AMBER elseif T >= K.lamps[1] then RED else nil
	for i, r in S.rings do
		tint(r, if T >= K.drop then now or OFF elseif T >= K.rings[i] then LAMP else OFF)
	end
	for i, l in S.lane do -- light runs down the runway
		tint(l, if now then now elseif T >= K.off and T < K.drop and (T * 7 - i) % 10 < 2.2 then WHITE else LAMP)
	end
	for _, a in S.arms do
		tint(a.eye, if T < K.rise + 0.5 and T >= 0 and not w.Short then OFF elseif T >= K.burn and T < K.drop then (if T * 6 % 1 < 0.5 then RED else AMBER) else now or CYAN)
	end
	tint(S.sledGlow, now or OFF)
	tint(S.shieldGlow, now or AMBER)
	tint(S.top, if T % 1 < 0.5 then RED else RGB(120, 40, 60))
	S.face.Brightness = if now and T < K.go + 0.1 then 0.5 else 0
	S.face.Color = (now or WHITE):Lerp(WHITE, 0.3)
	S.face.Parent.Position = w.P(0, 3, -6)
end

function Jets.Step(w, film, dt)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	body(w, T)
	-- the table and its rail; the shield; the sled; the tower's dish; the wind sock; the cones
	local turn = 90
	for _, t in K.rings do
		turn -= 30 * over(span(T, t, t + 0.24))
	end
	if turn ~= w.turn then
		w.turn = turn
		S.table:PivotTo(w.Space * ANG(0, rad(turn), 0))
	end
	local up = over(span(T, K.drop + 0.12, K.drop + 0.6))
	if up ~= w.up then
		w.up = up
		S.shield:PivotTo(w.Space * CF(0, -0.35, 19.6) * ANG(rad(-62) * up, 0, 0))
	end
	local z = if T < K.drop then -20 elseif T < K.go then 1.2 else math.max(DECK_END * span(T, K.go, K.edge) ^ 2 + 1.2, -199)
	if z ~= w.sledZ then
		w.sledZ = z
		S.sled:PivotTo(w.Space * CF(0, 0, z))
	end
	for _, p in S.dish do
		p.p.CFrame = S.tower * ANG(0, T * 1.3, 0) * p.rel
	end
	local gust = math.max(kick(T - (K.hero - 0.34), 2.2), if T >= K.burn + 0.2 and T < K.drop then 0.5 else 0)
	local c = w.Space * S.sockAt * ANG(0, 0.35 + 1.1 * gust * math.sin(T * 21), 0)
	for i, p in S.cloth do
		c *= ANG(rad((1 - gust) * (if i == 1 then 24 else 9) + 3 * math.sin(T * 3 - i) - 26 * gust * math.sin(T * 27 - i * 1.1)), rad(3 * math.sin(T * 2.3 - i * 0.8) + 24 * gust * math.sin(T * 23 - i)), 0)
		p.p.CFrame = c * p.rel
		c *= CF(0, 0, 3.1)
	end
	if T >= K.burn and T < K.drop then
		local t = math.max(T - K.burn - 0.24, 0)
		for i, o in S.cones do
			if i <= 2 then
				o.m:PivotTo(w.Space * CF(o.at + o.v * t - V(0, 50 * t * t, 0)) * ANG(t * (7 + i), i * 0.7, t * 5))
			end
		end
	end
	-- the parked jets: two of them come along, one close to the lens at the picture's right edge (however wide it is), one far behind. All lean
	-- as one, so each keeps its place in the picture, clear of the cards
	if T >= K.hero then
		local size = workspace.CurrentCamera.ViewportSize
		local mid, lean = heroAt(w, T)
		w.last.Roll = -6 * lean -- the lens leans with him (not in Reduced Motion)
		for i, at in { V(2.5 - 8.9 * size.X / size.Y, -4.9, 20.35), V(-32.4, 21.2, 59.1) } do
			local _, bank = heroAt(w, T - 0.12 * i)
			local all = CFrame.fromAxisAngle((AIM - LENS).Unit, if w.Calm then 0 else rad(6 * bank))
			S.planes[i]:PivotTo(w.Space * CF(mid + LENS + all * (at + V(0, 0.7 * math.sin(T * 2.1 + i), 0))) * OUT.Rotation * ANG(0.04, 0, 0.3 * bank))
		end
	end
	S.wind.Enabled = T >= K.spin + 0.15 and T < K.light
	S.steam.Enabled = T >= K.drop + 0.1 and T < K.go
	lamps(w, T)
	local calm = T >= K.hero
	S.fill.Brightness = if calm then 1.1 else 0
	S.fill.Color = RGB(255, 226, 196)
	S.fill.Parent.Position = w.Space * (w.at + V(-4, 5, -14))
	-- his own pair takes over when the arms let go
	me:ShowWings(T >= K.drop)
	if T >= K.drop and T < K.go then
		me:Mode("idle")
	elseif T >= K.fall and T < K.boom then -- by hand: WingMotion beats in real seconds
		local u = smooth((T - K.fall - 0.1) / 0.1)
		local b = { 24 * u, 14 * u, 30 * u, 10 * u }
		me:Bend(b, b)
	else
		me:Bend(nil, nil)
	end
end

function Jets.Late(w, film)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	hangSky(w, T)
	-- the thunder wings: on his back, then up and away in the grippers
	local on = T < K.side
	w.old:Show(on)
	if on then
		local back = me.Torso.CFrame * w.old.Attach
		local u = smooth(span(T, K.off + 0.42, K.off + 1.22))
		if T < K.off + 0.42 then
			w.oldAt = w.Space:ToObjectSpace(back)
		else
			w.oldAt = CF(w.oldAt.Position):Lerp(CF(0, 3.5 + 13 * u * (0.45 + 0.55 * u), 0.7 + 1.5 * math.min(u * 3, 1)), 1) * ANG(0.16 * math.sin(T * 9) * (1 - u), 0, 0.05 * math.sin(T * 13))
		end
		local f = if T < K.off + 0.42 then 6 + 4 * math.sin(T * 2.2) else 10 - 34 * u + 6 * math.sin(T * 17) * (1 - u)
		w.old:Pose(w.Space * w.oldAt, f, 0, f * 0.8, 8)
	end
	wingsOn(w, T)
	spark(w, T)
	arms(w, T)
	local power, air = 0, nil
	if T >= K.burn + 0.18 and T < K.drop then
		power = 1.1 * over(span(T, K.burn + 0.18, K.burn + 0.36))
	elseif T >= K.go and T < K.fall then
		power, air = 1.2, V(0, 0, 1)
	elseif T >= K.boom and T < K.round then
		power, air = 1.3, V(0, -1.6, 0)
	elseif T >= K.round and T < K.hero then
		power, air = 1.2, -(w.lastDir or V(0, 0, -1))
	elseif T >= K.hero then
		power, air = 0.85, -OUT.LookVector
	end
	burners(w, T, power, air)
	-- vapour from the ends of his wings
	local trails = T >= K.round and T < K.hero and not w.Calm
	for i, s in { "L", "R" } do
		local t = w["tip" .. s]
		if t.own and T >= K.go then
			S.tips[i].Position = t.own.CFrame * (t.at * w.fit)
		end
		S.tips["t" .. i].Enabled = trails
	end
	face(w, T)
end

function Jets.Stand(w, char) -- in the hub, before he goes up: he still wears the thunder wings
	local me, back = w.Me, char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
	if me.held then
		me:Vanish(me.held)
	end
	if back then
		w.old:Pose(back.CFrame * w.old.Attach, 12, 0, 6, 0)
	end
end
function Jets.Door(w)
	w.Me:ShowWings(false)
	w.old:Pose(w.Me.Torso.CFrame * w.old.Attach, 12, 0, 6, 0)
end

function Jets.Clean(w)
	for _, r in { w.old, w.new } do
		r.Model:Destroy()
	end
	if w.deck then
		w.deck.hide()
	end
end

return Jets
