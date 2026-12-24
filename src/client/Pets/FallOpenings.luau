--!strict
-- FallOpenings (2026-12-23, owner: "Some of our animations / cutscenes are repetitive / isnt different enough"): what comes before the fight
-- of the fall film: how he is found with his three pets, and how the storm gets them. They take turns, never the same twice running.
--   1 Evening       FallFilm's own: the glide, the eyes behind them; the first landing of all gets it
--   2 The soft bed  he lies down on a small cloud with his pets; it breathes: it is the tip of the giant's nose
--   3 The hunt      in the middle of a chase; the round light he flies for closes, and it was the mouth (Pets/FallOpeningsHunt)
-- The stories: docs/FILM_VARIETY.md section 1. At the end the pets are where FallFights begins: closed in the storm's hand (hands[1]); in the
-- quick cut of fight 2 (Breath) they are still round him.
--   Pick(landing) -> number    Light(which, look, full) -> Color3   of its first picture, for the clouds that open the film
--   Add(K, which, quick)       lays its beats: 14 to 16 s, quick 2.9 to 3.6 s. K = FallFilm's helpers
-- What an opening builds for itself (own) is out of the picture with the next set the film lays: the fight's, or the plain's after a skip.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Pets = script.Parent :: Instance
local CutsceneArt = require(Pets:WaitForChild("CutsceneArt") :: ModuleScript) :: any
local FXKit = require((Pets.Parent :: Instance):WaitForChild("Flight"):WaitForChild("FXKit") :: ModuleScript) :: any

local M = {}

local COUNT = 3 -- how many of them are built
local rng = Random.new()
local before = 0

local RGB, WHITE = Color3.fromRGB, Color3.new(1, 1, 1)
local rad, sin, cos, exp, clamp, PI = math.rad, math.sin, math.cos, math.exp, math.clamp, math.pi
local AWAY = CFrame.new(0, 4000, 4000)
local FACES = { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" }
local MOONLIT = RGB(190, 200, 236) -- the clouds in the bed's night

-- the sky of the bed's night: the one the Celestial pets come out of. Its pictures take a second to come, so they are asked for at once
local NIGHT: { string } = {}
do
	local worlds = Pets:FindFirstChild("RevealWorlds")
	local at = worlds and worlds:FindFirstChild("RareWorldArt")
	if at and at:IsA("ModuleScript") then
		NIGHT = (require(at) :: any).Sky.Night
		task.spawn(FXKit.load, NIGHT)
	end
end

local function V(x: number, y: number?, z: number?): Vector3
	return Vector3.new(x, y or 0, z or 0)
end
local function D(x: number, y: number?, z: number?): Vector3 -- degrees
	return Vector3.new(x, y or 0, z or 0) * rad(1)
end

-- his own body in this one, as in FallPoses: arms + x forward and up, knees - bend, RootDrop 1 = down on the ground
local POSES: { [string]: { [string]: Vector3 } } = {
	-- the soft bed: worn out in the air, a plump on his seat, the pillow patted, asleep on his front with a hand under his cheek
	worn = { Waist = D(-16), Neck = D(-30, 0, 6), LArm = D(16, 0, -12), RArm = D(10, 0, 12), LElbow = D(16), RElbow = D(10), LLeg = D(24, 0, -6), RLeg = D(6, 0, 6), LKnee = D(-40), RKnee = D(-26) },
	plump = { Root = D(12), RootDrop = V(1), Waist = D(-26), Neck = D(-20, 0, 10), LArm = D(-10, 0, -34), RArm = D(-10, 0, 34), LElbow = D(10), RElbow = D(10), LLeg = D(80, 0, -22), RLeg = D(84, 0, 20), LKnee = D(-6), RKnee = D(-16) },
	patUp = { RootDrop = V(0.58), Waist = D(-14, 4), Neck = D(2, 16), LArm = D(118, 0, -4), RArm = D(118, 0, 4), LElbow = D(44), RElbow = D(44), LLeg = D(4, 0, -10), RLeg = D(4, 0, 10), LKnee = D(-96), RKnee = D(-96) },
	patDown = { RootDrop = V(0.62), Waist = D(-48), Neck = D(20, 20), LArm = D(84), RArm = D(84), LElbow = D(8), RElbow = D(8), LLeg = D(10, 0, -10), RLeg = D(10, 0, 10), LKnee = D(-102), RKnee = D(-102) },
	doze = { Root = D(-86), RootDrop = V(1), Waist = D(4, 0, -4), Neck = D(50, 44, 24), LArm = D(34, 0, -40), RArm = D(168, 0, -26), LElbow = D(30), RElbow = D(112), LLeg = D(34, 0, -18), RLeg = D(-2, 0, 8), LKnee = D(-64), RKnee = D(-6) },
	-- it moves: up on his elbows, a knock on it, an ear on it
	propped = { Root = D(-78), RootDrop = V(0.98), Waist = D(34), Neck = D(24, 34), LArm = D(46, 0, -44), RArm = D(74, 0, 14), LElbow = D(30), RElbow = D(84), LLeg = D(-4, 0, -8), RLeg = D(-4, 0, 8), LKnee = D(-6), RKnee = D(-64) },
	tapUp = { Root = D(-78), RootDrop = V(0.98), Waist = D(34, 6), Neck = D(4, 40), LArm = D(46, 0, -44), RArm = D(112, 0, -14), LElbow = D(30), RElbow = D(40), LLeg = D(-4, 0, -8), RLeg = D(-4, 0, 8), LKnee = D(-30), RKnee = D(-64) },
	tapDown = { Root = D(-78), RootDrop = V(0.98), Waist = D(30, 4), Neck = D(-2, 40), LArm = D(46, 0, -44), RArm = D(88, 0, -16), LElbow = D(30), RElbow = D(10), LLeg = D(-4, 0, -8), RLeg = D(-4, 0, 8), LKnee = D(-30), RKnee = D(-64) },
	ear = { Root = D(-56), RootDrop = V(0.72), Waist = D(-26, 0, -4), Neck = D(20, 96), LArm = D(40, 0, -70), RArm = D(140, 0, 20), LElbow = D(80), RElbow = D(70), LLeg = D(62, 0, -10), RLeg = D(62, 0, 10), LKnee = D(-104), RKnee = D(-104) },
	-- eye to eye: as small as he can be, and a very small wave; then he holds on to it
	small = { Root = D(6), RootDrop = V(1), Waist = D(-20), Neck = D(10), LArm = D(74, 0, 20), RArm = D(74, 0, -20), LElbow = D(50), RElbow = D(50), LLeg = D(122, 0, -4), RLeg = D(122, 0, 4), LKnee = D(-128), RKnee = D(-128) },
	hello = { Root = D(6), RootDrop = V(1), Waist = D(-8), Neck = D(8, 0, 10), LArm = D(74, 0, 20), RArm = D(14, 0, 34), LElbow = D(50), RElbow = D(118), LLeg = D(122, 0, -4), RLeg = D(122, 0, 4), LKnee = D(-128), RKnee = D(-128) },
	hello2 = { Root = D(6), RootDrop = V(1), Waist = D(-8), Neck = D(8, 0, 10), LArm = D(74, 0, 20), RArm = D(14, 0, 56), LElbow = D(50), RElbow = D(118), LLeg = D(122, 0, -4), RLeg = D(122, 0, 4), LKnee = D(-128), RKnee = D(-128) },
	holdOn = { Root = D(-84), RootDrop = V(1), Waist = D(16), Neck = D(30), LArm = D(120, 0, -62), RArm = D(120, 0, 62), LElbow = D(20), RElbow = D(20), LLeg = D(-4, 0, -34), RLeg = D(-4, 0, 34), LKnee = D(-14), RKnee = D(-14) },
	flung = { Waist = D(14), Neck = D(20), LArm = D(30, 0, -112), RArm = D(-20, 0, 84), LElbow = D(20), RElbow = D(30), LLeg = D(20, 0, -40), RLeg = D(-20, 0, 36), LKnee = D(-30), RKnee = D(-50) },
	both = { Waist = D(16, 6), Neck = D(46), LArm = D(166, 0, -16), RArm = D(156, 0, 20), LElbow = D(4), RElbow = D(12), LLeg = D(-12, 0, -18), RLeg = D(26, 0, 14), LKnee = D(-62), RKnee = D(-22) },
}
-- what an opening builds for itself --------------------------------------------------------------------------------------------------
local CORE = 6.75 -- the height of the giant's anchor "Core" in his own units

local function own(K: any): any
	local S, A, SP = K.S, K.A, K.SP
	local L: any, air: any, sky: any = Lighting, Lighting:FindFirstChildOfClass("Atmosphere"), Lighting:FindFirstChildOfClass("Sky")
	local bulb = K.lamp:FindFirstChildOfClass("PointLight")
	local O: any = { Layout = S.Layout, Squint = 0 }
	local on = true
	local all: { any } = {}
	local moved: { [BasePart]: CFrame } = {}
	-- a copy of a piece of the films' clouds or of a model, `off` = its middle from its own origin; without one a plain block
	function O.Piece(src: BasePart?, off: Vector3, color: Color3, neon: boolean?): any
		local p: BasePart = if src then src:Clone() else Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		if neon or not src then
			p.Material = if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
		end
		p.Color, p.CFrame, p.Parent = color, SP * AWAY, K.lamp.Parent
		local it = { p = p, size = if src then src.Size else Vector3.one, off = off, k = Vector3.one, here = false }
		table.insert(all, it)
		return it
	end
	function O.Lump(i: number, color: Color3): any
		local src, off = CutsceneArt.FilmCloud(if i % 2 == 1 then "Wad1" else "Wad2")
		return O.Piece(src, off, color)
	end
	function O.Put(it: any, cf: CFrame, k: Vector3) -- its origin at a stage frame, k times its size
		if k ~= it.k then
			it.k, it.p.Size = k, it.size * k
		end
		it.here = true
		moved[it.p] = SP * cf * CFrame.new(it.off * k)
	end
	function O.Away(it: any)
		if it.here then
			it.here = false
			moved[it.p] = SP * AWAY
		end
	end
	local function move() -- all of them in one go
		local parts, cfs = {}, {}
		for p, cf in moved do
			table.insert(parts, p)
			table.insert(cfs, cf)
		end
		table.clear(moved)
		if #parts > 0 then
			workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end

	-- a light of its own: the stage's rows are the storm's
	local light: { [string]: any }? = nil
	local fresh = 0 -- seconds since the sky was changed: the haze takes its colour from it, and that needs 1.3 (as in FallStage)
	function O.Light(t: { [string]: any }?)
		light = t
	end
	function O.Lamp(v: Vector3, color: Color3, k: number)
		K.lamp.CFrame = SP * CFrame.new(v)
		if bulb and bulb.Color ~= color then
			bulb.Color = color
		end
		K.light(k)
	end
	local night = false
	function O.Night(up: boolean)
		if up and sky and NIGHT[6] then
			night, fresh = true, 0
			for i, f in FACES do
				sky["Skybox" .. f] = NIGHT[i]
			end
		elseif night then
			night = false
			S.Sky(K.look.night)
		end
	end

	-- the giant with his face to the lens, leaning back by `back` degrees. He bobs by himself: what lies on his nose would sink into it
	local at: CFrame?, size = nil, 1
	function O.Giant(v: Vector3, k: number, back: number)
		local turn = CFrame.Angles(0, PI, 0) * CFrame.Angles(rad(back), 0, 0)
		local bob = if at then (at:PointToObjectSpace(A.Anchor("Core")).Y / size - CORE) * k else 0
		local to = v - turn.UpVector * bob
		K.monster(to, PI, k, -rad(back))
		at, size = SP * CFrame.new(to) * turn, k
	end
	function O.Nose(k: number, back: number): Vector3 -- the tip of his nose from where he stands
		return CFrame.Angles(0, PI, 0) * CFrame.Angles(rad(back), 0, 0) * V(0, 7.9, -4) * k
	end

	local glow = A.Get("glow")
	local function bare() -- its own things out of the picture
		light, O.Squint = nil, 0
		O.Night(false)
		for _, it in all do
			O.Away(it)
		end
		K.light(0)
		S.Streaks(0)
		A.Set({ glow = glow, dark = 0, swing = 0 })
	end
	-- the storm's own place, as the fights stand in it
	function O.Storm(z: number)
		bare()
		O.Layout("arena", z)
		S.Dark(-9999) -- the sea had colours of its own
		S.Dark(9999)
		S.Rift(1)
		S.Rain(1)
		S.Wads0()
		S.Puffs0(K.look.pale)
		S.Light("storm", 0)
	end

	-- the film lays a set that is not this opening's: over
	local step, destroy = S.Step, S.Destroy
	S.Layout = function(name: string, z: number?)
		if on then
			on = false
			bare()
			move()
			if bulb then
				bulb.Color = K.look.bolt
			end
			A.Set({ eyes = 1, look = Vector2.zero })
		end
		O.Layout(name, z)
	end
	local pupils = A.model:FindFirstChild("Pupils", true)
	S.Step = function(dt: number, eye: CFrame?)
		step(dt, eye)
		if not on then
			return
		end
		move()
		fresh += dt
		if light then
			for k, v in light do
				if k == "Density" or k == "Color" or k == "Decay" then
					if air then
						air[k] = if k == "Density" then v * clamp((fresh - 1.3) / 0.4, 0, 1) else v
					end
				else
					L[k] = v
				end
			end
		end
		if O.Squint > 0 and pupils and A.model.Parent then -- both on his nose: they are one piece, so it gets narrower
			pupils.Size *= Vector3.new(1 - 0.42 * O.Squint, 1, 1)
		end
	end
	S.Destroy = function()
		O.Night(false)
		destroy()
	end
	return O
end

-- a thing thrown: s seconds after it left p with v
local function thrown(p: Vector3, v: Vector3, fall: number, s: number): Vector3
	return p + v * s - V(0, 0.5 * fall * s * s)
end

-- 2. the soft bed --------------------------------------------------------------------------------------------------------------------
local BED = V(0, 52, 0) -- its middle; he stands on it five studs higher
-- its lumps: their base from the middle, how many times a wad's size, turned, upside down
local LUMPS: { { any } } = {
	{ 0, -4.8, 0, 2.4, 1.7, 2.05, 0 }, { -9.5, -4.4, 2.2, 1.35, 1.25, 1.3, 0.7 }, { 9.8, -4.6, 0.6, 1.3, 1.3, 1.25, 2.1 }, { 3.5, -5.6, 7, 1.3, 1.15, 1, 3.4 },
	{ -4.5, -4.8, -7, 1.4, 1.3, 1, 4.4 }, { 0.5, -2.6, 0.5, 1.9, 0.95, 1.7, 0.4, true },
}
local GIANT = 13 -- 250 studs of him
local CUP = CFrame.fromMatrix(Vector3.zero, V(0, 0, -1), V(1), V(0, -1)) -- a hand held out flat: the palm up, the fingers to the right

local function softBed(K: any, O: any, quick: boolean)
	local x, S, B, A, F, me, n, look = K.x, K.S, K.B, K.A, K.F, K.me, K.n, K.look
	local smooth, out3, span, beat = K.smooth, K.out3, K.span, K.beat
	local pvc = x.env.pvc
	local CLOTH = RGB(236, 240, 255)
	local CRUMBS = { cold = { RGB(238, 242, 255), RGB(190, 204, 246) } }
	local AMBER = RGB(255, 214, 96) -- what his eyes throw on whoever sits between them
	local LIGHT = { ClockTime = 12, GeographicLatitude = -50, Brightness = 1.9, Ambient = RGB(128, 136, 172), OutdoorAmbient = RGB(146, 154, 192), ExposureCompensation = 0,
		Density = 0.08, Color = RGB(150, 164, 214), Decay = RGB(90, 100, 160) }
	local FRONT = table.clone(LIGHT) -- for his face: from the lens' side
	FRONT.GeographicLatitude = 48
	local BLUE = { Tint = WHITE:Lerp(RGB(170, 190, 255), 0.12), Contrast = 0.04, Saturation = 0, In = 0.05 }

	local bed: { any } = {}
	for i in LUMPS do
		bed[i] = O.Lump(i, CLOTH)
	end
	local at: Instance? = ReplicatedStorage
	for _, name in { "Assets", "RevealWorlds", "Celestial", "Moon" } do
		at = at and at:FindFirstChild(name)
	end
	local moon = if at and at:IsA("BasePart") then O.Piece(at, -((at:GetAttribute("Pivot") or Vector3.zero) :: Vector3), RGB(128, 136, 156), true) else nil -- as that world colours it: more burns its craters away
	local function moonAt(v: Vector3, r: number, eye: Vector3)
		if moon then
			O.Put(moon, CFrame.lookAt(v, eye) * CFrame.Angles(0, PI, 0), Vector3.one * (r / 324))
		end
	end

	-- whatever comes down on it dents it, and it swings back
	local knocks: { { number } } = {}
	local function knock(k: number)
		table.insert(knocks, { K.clockNow(), k })
	end
	local top = 57
	local function lay(v: Vector3, tip: CFrame?)
		local p = 0
		for _, q in knocks do
			local t = K.clockNow() - q[1]
			if t < 1.5 then
				p += q[2] * exp(-5 * t) * cos(13 * t)
			end
		end
		p = clamp(p, -0.5, 1)
		for i, q in LUMPS do
			O.Put(bed[i], CFrame.new(v) * (tip or CFrame.identity) * CFrame.new(q[1] * (1 + 0.2 * p), q[2], q[3] * (1 + 0.2 * p)) * CFrame.Angles(if q[8] then PI else 0, q[7], 0),
				V(q[4] * (1 + 0.16 * p), q[5] * (1 - 0.34 * p), q[6] * (1 + 0.16 * p)))
		end
		top = v.Y - 4.8 + 9.8 * (1 - 0.34 * p)
	end
	local function plop(v: Vector3, count: number, size: number)
		for j = 1, count do
			local a = 2 * PI * (j + K.rnd(j + count)) / count
			B.Add("Lump", { v = v, vel = V(cos(a) * span(j, 7, 13), span(j + 9, 2, 6), sin(a) * span(j + 4, 6, 11)), drag = 2.4, fall = 5, size = { 0.3, size * span(j + 2, 0.7, 1.2), 0.05 }, grow = 0.25,
				life = span(j + 5, 0.6, 1), tone = CRUMBS, spin = 0.2 })
		end
	end
	-- a pet on its own feet at v; `ground` = down on them, or up in the air again
	local function sit(i: number, v: Vector3, turn: CFrame)
		local p = K.petOf[i]
		if p then
			p.at = CFrame.new(v + V(0, 0.5 * p.tall)) * turn
			pvc.MoveRevealPet(p.m, K.SP * CFrame.new(v) * turn, true)
		end
	end
	local function ground(i: number, on: boolean, pose: string?)
		local p = K.petOf[i]
		if p then
			pvc.SetRevealAir(p.m, not on)
			pvc.SetRevealPose(p.m, pose or (if on then "sit" else "stand"), 0.25)
		end
	end
	local SEATS = { V(-6.8, -0.5, -3), V(7.6, -0.6, 0.8), V(1.6, -0.1, -4.9) } -- from the middle of its top
	local SNUG = { V(-2.6, -0.1, -4), V(4.8, -0.3, 3.4), V(2.8, -0.1, -4.4) }
	local SEEN = { -0.5, 0.5, 0 } -- turned a little to him
	local function snug(yaw: number)
		for i = 1, n do
			sit(i, V(0, top) + SNUG[i], CFrame.Angles(0, yaw + SEEN[i], 0))
		end
	end
	local function set(quiet: boolean, light: any?)
		O.Layout("arena", 5000) -- the open sea: walls and thunderhead stand far behind the lens
		S.Dark(9999)
		S.Dawn(0.6)
		S.Rift(0)
		S.Wads0()
		S.Puffs0(MOONLIT)
		S.Light("clear", 0)
		O.Light(light or LIGHT)
		if not quiet then
			for i, q in { { -170, 20, -250, 130 }, { 210, 14, -300, 150 }, { -60, 6, -470, 190 }, { 330, 24, -560, 230 }, { -360, 22, -520, 230 } } do -- banks out on the sea, for how far away the moon is
				S.Puff(i, CFrame.new(q[1], q[2], q[3]) * CFrame.Angles(0, 2 * i, 0), q[4], MOONLIT)
			end
		end
	end

	-- 1. a moon as big as a town, a cloud as small as a bed: he sinks out of the light and falls on it, his three after him
	local function drop(real: number)
		local DOWN, COME = 1.25, { 1.54, 1.76, 1.98 }
		local FROM = { V(-15, 88, -12), V(17, 92, -10), V(4, 98, -16) }
		local list: { { any } } = {
			{ 0, "BedSky", { FadeIn = 0.4 } }, { 0, "CueCalm" }, { 0.12, "WingFlapBig", { Volume = 0.3, Pitch = 0.75 } }, { 0.7, "WingFlapBig", { Volume = 0.26, Pitch = 0.7 } }, { DOWN, function()
				x.pose(POSES.plump, 0.08, out3)
				x.wings("ride")
				F.Flail = 0
				knock(1)
				plop(V(0, 56), 10, 1.5)
			end }, { DOWN, "CloudHit", { Volume = 0.5, Pitch = 0.7 } }, { DOWN + 0.05, "FeatherFlutter", { Volume = 0.35, Pitch = 0.9 } },
		}
		for i = 1, n do
			table.insert(list, { COME[i], function()
				knock(0.5)
				ground(i, true)
				plop(V(0, 56) + SEATS[i], 5, 1)
			end })
			table.insert(list, { COME[i], "CloudHit", { Volume = 0.3, Pitch = 1 + 0.14 * i } })
			table.insert(list, { COME[i] + 0.04, "PetGreet", { Volume = 0.18, Pitch = 1.1 + 0.14 * i } })
		end
		beat("bed", real, { Mm = { 27, 29 }, Hand = 0.1, Cam = { V(-8, 62.5, 44), V(-5, 62, 35) }, Look = { V(0, 65), V(0, 62.5) }, Grade = BLUE }, function()
			set(false)
			moonAt(V(34, 210, -640), 205, V(-6, 62, 44))
			x.pose(POSES.worn, 0.05)
			x.wings("hover")
			x.gaze(nil)
			F.Flail = 0.06
		end, function(s, u, dt)
			lay(BED)
			local d = smooth(s / DOWN)
			me.P = if s < DOWN then V(-9, 77, -6):Lerp(V(0, 60), d) + V(1.2 * sin(4 * s), 1.1 * math.abs(sin(5 * s))) * (1 - d) else V(0, top + 3)
			me.R = K.lean(10 * (1 - d), 0.12 * sin(4 * s) * (1 - d), PI * 0.94)
			for i = 1, n do
				local seat = V(0, top) + SEATS[i]
				local k = clamp(s - COME[i] + 1, 0, 1)
				if k < 1 then
					K.pet(i, FROM[i]:Lerp(seat + V(0, 2.6), smooth(k)) + V(sin(3 * s + i)), CFrame.Angles(0, PI, 0.2 * sin(5 * s + i)))
				else
					sit(i, seat, CFrame.Angles(0, PI + SEEN[i], 0))
				end
			end
		end, list)
	end

	-- 2. patted into shape like a pillow, and flat on it he goes; they roll up against him
	local function pillow(real: number)
		local FLOP = 0.98
		local list: { { any } } = { { 0.82, function()
			x.pose(POSES.doze, 0.2, smooth)
		end }, { FLOP, function()
			knock(0.8)
			plop(V(0.6, 56.2), 9, 0.8)
		end }, { FLOP, "CloudHit", { Volume = 0.45, Pitch = 0.75 } }, { 1.5, "WhooshLow", { Volume = 0.25, Pitch = 0.8 } }, { 1.45, "PetJoy", { Volume = 0.4 } } }
		for i, t in { 0.12, 0.36, 0.6 } do
			table.insert(list, { t, function()
				x.pose(POSES.patDown, 0.06, out3)
				knock(0.32)
				plop(V(-1.2, 57, 0.8), 4, 0.6)
			end })
			table.insert(list, { t + 0.1, function()
				x.pose(POSES.patUp, 0.12)
			end })
			table.insert(list, { t, "BodyThud", { Volume = 0.4, Pitch = 1.5 + 0.08 * i } })
			table.insert(list, { t, "CloudHit", { Volume = 0.22, Pitch = 1.6 } })
		end
		beat("pillow", real, { Mm = { 28, 30 }, Hand = 0.15, Cam = { V(-16.6, 63.6, 7.6), V(-14.4, 62.4, 6.4) }, Look = { V(0.4, 60.6, -0.8), V(0, 60, -0.7) }, Grade = BLUE }, function()
			set(false)
			moonAt(V(560, 178, -381), 185, V(-15, 63, 7)) -- from nearer his head than the next shot: the wings stand edge on, his face is free
			x.pose(POSES.patUp, 0.02)
		end, function(s, u, dt)
			lay(BED)
			me.P = V(2.4 - 2 * smooth((s - 0.82) / 0.18), top + 3)
			me.R = K.lean(0, 0, PI / 2)
			for i = 1, n do
				local k = clamp((s - 1.08 - 0.12 * i) / 0.34, 0, 1)
				sit(i, V(0, top) + SEATS[i]:Lerp(SNUG[i], smooth(k)) + V(0, 6 * k * (1 - k)), CFrame.Angles(0, PI + SEEN[i], 0))
			end
		end, list)
	end

	-- 3. it goes up and down under them. He feels it, knocks on it, lays an ear on it; it breathes out
	local function breath(real: number)
		local function rise(s: number): number
			return 1.3 * (smooth(s / 0.45) - smooth((s - 0.55) / 0.45)) + 2 * (smooth((s - 1.5) / 0.35) - smooth((s - 2) / 0.3))
		end
		local list: { { any } } = { { 0, "CueDread" }, { 0.05, "MonsterBreath", { Volume = 0.35, Pitch = 0.75, For = 1, FadeOut = 0.5 } }, { 0.42, function()
			x.pose(POSES.propped, 0.16, out3)
		end }, { 1.36, function()
			x.pose(POSES.ear, 0.2)
		end }, { 1.5, "MonsterBreath", { Volume = 0.7, Pitch = 0.7, For = 1.4, FadeOut = 0.6 } }, { 1.98, function() -- out of two holes under it
			for j = 1, 12 do
				local side = if j % 2 == 0 then 1 else -1
				B.Add("Lump", { v = V(7 * side, 48.5, 4), vel = V(side * span(j, 8, 20), span(j + 7, 2, 9), span(j + 3, 14, 30)), drag = 1.2, size = { 0.5, span(j + 5, 2, 3.8), 0.1 }, grow = 0.3, life = span(j + 2, 0.6, 1),
					wait = 0.02 * j, tone = CRUMBS, spin = 0.3 })
			end
		end }, { 1.98, "WhooshBig", { Volume = 0.35, Pitch = 1.2 } }, { 2.14, function()
			x.pose(POSES.propped, 0.06, out3)
			for i = 1, n do
				ground(i, true, "perk")
			end
		end }, { 2.14, "HitSub", { Volume = 0.5, Pitch = 1.2 } }, { 2.16, K.petCry(1, 0.2, 1) } }
		for i, t in { 0.86, 1.08 } do
			table.insert(list, { t - 0.09, function()
				x.pose(POSES.tapUp, 0.08)
			end })
			table.insert(list, { t, function()
				x.pose(POSES.tapDown, 0.04, out3)
				knock(0.1)
			end })
			table.insert(list, { t, "BodyThud", { Volume = 0.35, Pitch = 1.9 + 0.1 * i } })
		end
		beat("breath", real, { Mm = { 31, 35 }, Hand = 0.12, Soft = 0.2, Cam = { V(-9, 60.6, 8), V(-8, 60.2, 7) }, Look = { V(-0.6, 59.4, -0.6), V(-0.8, 59.2, -0.5) }, Grade = BLUE }, function()
			moonAt(V(398, 176, -551), 185, V(-10, 61, 10))
			x.pose(POSES.doze, 0.02)
		end, function(s, u, dt)
			lay(BED + V(0, rise(s)))
			me.P, me.R = V(0.4, top + 3), K.lean(0, 0, PI / 2)
			snug(PI)
		end, list)
	end

	-- 4. from right over him the lens goes back, and back, and back: the bed is the tip of a nose. The eyes open, and squint at it
	local foot = BED - O.Nose(GIANT, 72)
	local FAR = { V(-1, 72, 10), V(0, 94, 20), V(0, 138, 38), V(0, 206, 60) }
	local AIM = { V(-1, 57, -0.5), V(0, 55, -1), V(0, 51, -3), V(0, 46, -6) }
	local function lids(open: number, squint: number)
		O.Squint = squint
		A.Set({ eyes = open, look = Vector2.new(0, -0.7 * squint) })
	end
	local function asleep()
		A.Set({ eyes = 0, mouth = 0, fists = 0, swing = 0, dark = 0.45, clench = 0, look = Vector2.zero })
	end
	local function back(real: number)
		local GO, WAKE = { 0.3, 0.92, 1.5 }, 2
		local t0 = K.now()
		local function along(list: { Vector3 }): () -> Vector3
			return function(): Vector3
				local s = K.clock(t0)
				local k = smooth((s - GO[1]) / 0.22) + smooth((s - GO[2]) / 0.26) + smooth((s - GO[3]) / 0.34)
				local i = clamp(math.floor(k), 0, 2)
				return K.SP * (list[i + 1]:Lerp(list[i + 2], k - i) + V(0, 1.2 * s))
			end
		end
		beat("back", real, { Mm = 24, Hand = 0.15, Cam = along(FAR), Look = along(AIM), Grade = BLUE }, function()
			set(true)
			asleep()
		end, function(s, u, dt)
			local v = V(0, 1.6 * sin(1.9 * s))
			O.Giant(foot + v, GIANT, 72)
			lay(BED + v)
			lids(0.34 * out3((s - WAKE) / 0.1) + 0.5 * out3((s - WAKE - 0.42) / 0.14), smooth((s - WAKE - 0.36) / 0.2))
			local up = smooth((s - WAKE - 0.08) / 0.12)
			me.P, me.R = V(0.4 - 0.4 * up, top + 3 + 5 * up * (1 - up)), K.lean(0, 0, PI / 2 * (1 - up))
			snug(PI * (1 - up))
			O.Lamp(V(0, 63, -9), AMBER, 1.2 * smooth((s - WAKE) / 0.2))
		end, {
			{ GO[1] + 0.1, "HitSub", { Volume = 0.6, Pitch = 1.15 } }, { GO[2] + 0.12, "HitSub", { Volume = 0.8 } }, { GO[3] + 0.16, "HitBoom", { Volume = 0.7, Pitch = 0.8 } },
			{ GO[1] - 0.05, "WhooshLow", { Volume = 0.5, Pitch = 1.1 } }, { GO[2] - 0.05, "WhooshLow", { Volume = 0.6, Pitch = 0.95 } }, { GO[3] - 0.05, "WhooshBig", { Volume = 0.6, Pitch = 0.8 } }, { GO[3] + 0.16, { 0.4, 0.4 } },
			{ WAKE, "HitBraam", { Volume = 0.8, For = 1.6, FadeOut = 1.2 } }, { WAKE, { 0.6, 0.5 } }, { WAKE + 0.08, function()
				x.pose(POSES.small, 0.1, out3)
			end }, { WAKE + 0.1, K.petCry(2, 0.25, 1) }, { WAKE + 0.4, "MonsterGrowl", { Volume = 0.45, Pitch = 1.15, For = 0.9, FadeOut = 0.4 } },
		})
	end

	-- 5. what it sees there: very small, between two lights as big as houses. One look to the left, one to the right, a wave
	local function hello(real: number)
		local side = -1
		local list: { { any } } = { { 0, "Hush", { For = real, To = 0.12 } }, { 0.3, "Heartbeat", { Volume = 0.8 } }, { 0.85, "Heartbeat", { Volume = 0.9 } }, { 0.52, function()
			side = 1
		end } }
		for i = 0, 3 do
			table.insert(list, { 0.92 + 0.11 * i, function()
				x.pose(if i % 2 == 0 then POSES.hello else POSES.hello2, 0.1)
			end })
		end
		beat("hello", real, { Mm = { 36, 39 }, Hand = 0.15, Soft = 0.2, Cam = { V(3.2, 61.4, -11.5), V(2, 61, -10) }, Look = { V(0, 60.4, 0.6), V(0, 60.3, 0.6) }, Grade = { Tint = WHITE:Lerp(AMBER, 0.14), Contrast = 0.04, Saturation = 0, In = 0.05 } }, function()
			set(true)
			x.pose(POSES.small, 0.02)
			for i = 1, n do
				ground(i, true, "stand")
			end
			x.gaze(function(): Vector3?
				return K.SP * V(36 * side, 57, -16)
			end)
		end, function(s, u, dt)
			lay(BED)
			O.Giant(foot, GIANT, 72)
			me.P, me.R = V(0, top + 3), CFrame.identity
			for i = 1, n do -- three heads behind his back
				sit(i, V(0, top) + ({ V(-3.9, -0.1, 3.4), V(4.1, -0.1, 3.8), V(0.3, 0.2, 5.6) })[i], CFrame.Angles(0, 0.3 * sin(2.2 * s + i), 0))
			end
			O.Lamp(V(5 * side * smooth(s / 0.4), 62, -8), AMBER, 1.1)
		end, list)
	end

	-- 6. half from the side, before the moon: it draws in air, and more air; and sneezes, the four of them right across the moon
	local STAND = BED - O.Nose(GIANT, 20)
	local LENS, UPON = V(120, 62, 150), V(0, 54, -10)
	local MOON = V(-525, 290, -269)
	local function onNose(b: number)
		O.Giant(STAND, GIANT, b)
		local tip = CFrame.Angles(-rad(b - 20), 0, 0)
		local v = STAND + O.Nose(GIANT, b)
		lay(v, tip)
		me.P, me.R = v + tip * V(0, top - v.Y + 3), tip
		for i = 1, n do
			sit(i, v + tip * (V(0, top - v.Y) + ({ V(-3.4, -0.1, 1.5), V(3.6, -0.1, 1), V(0.4, -0.2, 6.6) })[i]), tip)
		end
	end
	local function haa(real: number)
		local owed = 0
		beat("haa", real, { Mm = { 25, 26 }, Hand = 0.12, Cam = LENS, Look = UPON, Grade = BLUE }, function()
			set(true, FRONT)
			moonAt(MOON, 170, LENS)
			x.gaze(nil)
			K.light(0)
			x.pose(POSES.holdOn, 0.02)
			for i = 1, n do
				ground(i, true)
			end
			A.Set({ dark = 0.2, fists = 0.1, mouth = 0.1 })
		end, function(s, u, dt)
			local a, b = smooth((s - 0.12) / 0.32), smooth((s - 0.64) / 0.36)
			onNose(20 + 8 * a + 13 * b)
			lids(0.75 - 0.35 * a - 0.35 * b, 1)
			A.Set({ mouth = 0.1 + 0.35 * a + 0.55 * b })
			if (s > 0.12 and s < 0.46) or (s > 0.64 and s < 1.02) then
				owed += dt * (if s > 0.6 then 46 else 26)
				while owed >= 1 do
					owed -= 1
					local d = V(span(math.floor(s * 997), -30, 30), span(math.floor(s * 611), -44, 40), span(math.floor(s * 389), 90, 130))
					B.Add("Lump", { v = V(0, 40, 0) + d, vel = V(-1.9 * d.X, -20 - 1.6 * d.Y, -1.75 * d.Z), size = { 1.4, 3.4, 0.2 }, grow = 0.3, life = 0.42, tone = CRUMBS, spin = 0.4 })
				end
			end
		end, {
			{ 0.1, "BreathIn", { Volume = 0.8, Pitch = 0.6 } }, { 0.12, "WhooshLow", { Volume = 0.5, Pitch = 0.9 } }, { 0.62, "BreathIn", { Volume = 1, Pitch = 0.5 } }, { 0.62, "MonsterBreath", { Volume = 0.6, Pitch = 1.1, For = 0.6, FadeOut = 0.1 } },
			{ 0.2, "RiserShort", { Volume = 0.55, Land = real - 0.2 } }, { 0.7, K.petCry(1, 0.3, 1.1) }, { real - 0.16, "Hush", { For = 0.2, To = 0.02 } },
		})
	end
	local function burst(v: Vector3, way: Vector3, wide: number, size: number)
		for j = 1, 26 do
			local d = V(span(j, -1, 1), span(j + 30, -1, 1), span(j + 60, -1, 1)) * wide
			B.Add(if j % 3 == 0 then "Boom" else "Lump", { v = v + 0.12 * d, vel = way * span(j + 90, 0.45, 1.1) + d, drag = 0.9, size = { 0.2 * size, size * span(j + 2, 0.5, 1.2), 0.1 }, grow = 0.4, life = span(j + 5, 0.6, 1), tone = CRUMBS, spin = 0.4 })
		end
	end
	local function sneezed(list: { any }, s: number, fall: number) -- him and the three: from where, how fast, how they turn
		for i = 0, n do
			local q = list[i + 1]
			local v, turn = thrown(q[1], q[2], fall, s), CFrame.Angles(q[3] * s, 0.4 * i, q[4] * s)
			if i == 0 then
				me.P, me.R = v, turn
			else
				K.pet(i, v, turn)
			end
		end
	end
	local function air()
		x.pose(POSES.flung, 0.05, out3)
		x.wings("flare")
		F.Flail = 0.7
		x.shed(9)
		for i = 1, n do
			ground(i, false)
		end
		for _, it in bed do
			O.Away(it)
		end
	end
	local function tchoo(real: number)
		beat("tchoo", real, { Mm = 26, Hand = 0.12, Cam = LENS, Look = { UPON, V(-34, 80, 20) }, Pace = 2, Grade = BLUE }, function()
			air()
			burst(V(0, 42, 4), V(-20, -16, 150), 40, 12)
		end, function(s, u, dt)
			O.Giant(STAND, GIANT, 41 - 28 * out3(s / 0.1) + 8 * smooth((s - 0.15) / 0.3))
			lids(0.04, 1)
			A.Set({ mouth = 1 - 0.7 * smooth((s - 0.12) / 0.2) })
			sneezed({ { V(0, 64, -26), V(182, 118, 318), 7, 4 }, { V(-4, 60, -28), V(153, 106, 297), -8, 6 }, { V(4, 61, -26), V(167, 150, 277), 10, -5 }, { V(0, 58, -22), V(152, 90, 242), -7, 8 } }, s, 400)
		end, {
			{ 0, "MonsterRoar", { Volume = 1, Pitch = 1.5, For = 0.8, FadeOut = 0.4 } }, { 0, "HitBoom", { Volume = 0.8 } }, { 0, "WhooshBig", { Volume = 1, Pitch = 1.3 } }, { 0, "CloudShatter", { Volume = 0.7 } }, { 0, { 1.6, 0.5 } },
			{ 0.1, K.petCry(3, 0.4, 1) }, { 0.16, "FeatherFlutter", { Volume = 0.6 } }, { real / 2 - 0.03, function()
				x.flash(0.9)
			end },
		})
	end

	-- 7. the storm is awake: off its brow, a bounce on the nose, into the hand it holds under it. He is one wing beat late
	local function slide(real: number)
		local r = real / 1.9 -- the short cut runs the same thing faster
		local stand = V(0, 84, -76) - O.Nose(GIANT, 10)
		local NOSE, PALM, k = V(0, 94.5, -72), V(0, 55, -20), 4
		local START, SHUT = { 0, 0.22, 0.44 }, 1.26
		local OFF = { V(-4.6, 0, 2), V(4.4, 0, -1), V(-0.4, 2.6, 0) }
		local list: { { any } } = {
			{ 0, "BedStorm", { FadeIn = 0.1 } }, { 0.05, "RainLoop", { Volume = 0.4 } }, { 0, "HitThunder1", { Volume = 0.8, For = 2, FadeOut = 1.5 } }, { 0.1 * r, "WhooshBy", { Volume = 0.5 } },
			{ (SHUT - 0.3) * r, "WhooshFast", { Volume = 0.6, Pitch = 0.8 } }, { (SHUT + 0.1) * r, "HitBoom", { Volume = 0.9 } }, { (SHUT + 0.1) * r, "Whack", { Volume = 0.6 } }, { (SHUT + 0.1) * r, { 1.2, 0.4 } }, { (SHUT + 0.12) * r, K.petCry(2, 0.5, 0.9) },
			{ (SHUT + 0.1) * r, function()
				K.gust(PALM + V(0, 4), V(0, 16, 10), 34, 9, 4, 0.6)
			end }, { 0.72 * r, function()
				x.pose(POSES.both, 0.12, out3)
				x.wings("flare")
				F.Flail = 0.15
			end }, { 0.72 * r, "WingUnfurl", { Volume = 0.5 } }, { 0.95 * r, function()
				x.wings("fly")
			end }, { (SHUT + 0.3) * r, "MonsterGrowl", { Volume = 0.6, For = 1.2, FadeOut = 0.6 } },
		}
		for i = 1, n do
			table.insert(list, { (START[i] + 0.22) * r, "CloudHit", { Volume = 0.4, Pitch = 1 + 0.16 * i } })
			table.insert(list, { (START[i] + 0.22) * r, K.petCry(i, 0.3, 1) })
			table.insert(list, { (START[i] + 0.7) * r, "BodyThud", { Volume = 0.5, Pitch = 0.9 + 0.12 * i } })
		end
		beat("slide", real, { Mm = { 26, 28 }, Hand = 0.35, Cam = { V(-20, 80, 27), V(-17, 77, 21) }, Look = { V(4, 72, -26), V(4, 65, -24) }, Grade = { Tint = WHITE:Lerp(look.rift, 0.1), Contrast = 0.08, Saturation = 0.04, In = 0.1 } }, function()
			O.Storm(-40)
			O.Lamp(V(14, 70, 4), look.bolt, 0.3)
			B.Cut(true)
			K.strike(0.8)
			A.Set({ eyes = 0.2, mouth = 0.2, fists = 0.15, look = Vector2.zero })
			for i = 1, n do
				ground(i, false)
			end
			if quick then
				x.pose(POSES.flung, 0.02)
			end
			x.gaze(function(): Vector3?
				return K.SP * PALM
			end)
		end, function(s, u, dt)
			s /= r
			O.Giant(stand, GIANT, 10 - 5 * smooth((s - 1.1) / 0.5))
			A.Set({ eyes = 0.2 + 0.7 * out3((s - 0.5) / 0.2), look = Vector2.new(-0.5 * smooth((s - 1.3) / 0.2), -0.7) })
			local shut = smooth((s - SHUT) / 0.13)
			K.hand(1, CFrame.new(PALM - V(0, 24 * (1 - out3((s + 0.2) / 0.5)))) * CUP * CFrame.new(V(0, -5.2, 2.6) * k), k, 0.1 + 0.75 * shut, shut, 0.6 - 0.5 * shut)
			for i = 1, n do
				local t = s - START[i]
				local v: Vector3
				if t < 0.22 then
					v = V(OFF[i].X, 122, -68):Lerp(NOSE + OFF[i], clamp(t / 0.22, 0, 1) ^ 1.6)
				elseif t < 0.7 then
					local q = (t - 0.22) / 0.48
					v = (NOSE + OFF[i]):Lerp(PALM + V(0, 3) + OFF[i], q) + V(0, 52 * q * (1 - q))
				else
					v = PALM + V(0, 3) + OFF[i] * (1 - 0.3 * shut) + V(0, 2.4 * math.abs(sin(9 * (t - 0.7))) * exp(-5 * (t - 0.7)))
				end
				local spin = if t < 0.7 then 13 * t else 9.1 + 0.4 * sin(14 * t) * (1 - shut)
				K.pet(i, v, CFrame.Angles(0, PI, 0) * CFrame.Angles(spin, 0, 0.5 * sin(9 * t + i)))
			end
			local d = out3(s / 0.75)
			me.P = V(20, 92, 6):Lerp(V(5, 77, 5), d):Lerp(V(1.5, 71.5, 4), smooth((s - 0.95) / 0.36)) + V(1.5, 1.5, 1.5) * smooth((s - SHUT - 0.12) / 0.3)
			me.R = K.lean(20 + 40 * smooth((s - 0.7) / 0.25), 6 * (1 - d), 0.8)
		end, list)
	end

	-- the short cut: they sleep on it before the moon; one flight back over all of it; it looks, and sneezes
	local function nose(real: number)
		local GO, WAKE, AIR, BLOW = 0.82, 1.3, 1.7, 1.94
		local t0 = K.now()
		local function path(a: Vector3, b: Vector3, c: Vector3): () -> Vector3
			return function(): Vector3
				local s = K.clock(t0)
				local k = smooth((s - GO) / 0.52)
				return K.SP * (a:Lerp(b, k):Lerp(b:Lerp(c, k), k) + V(0, 2 * s))
			end
		end
		beat("nose", real, { Mm = { 22, 24 }, Ease = "Linear", Hand = 0.12, Cam = path(V(-15.5, 62.5, 11), V(-8, 118, 58), V(0, 202, 58)), Look = path(V(0, 61, 0), V(0, 57, -4), V(0, 46, -6)), Grade = BLUE }, function()
			set(false)
			asleep()
			moonAt(V(620, 215, -440), 175, V(-15, 62, 11))
			x.pose(POSES.doze, 0.02)
			x.wings("ride")
			x.gaze(nil)
			F.Flail = 0
			for i = 1, n do
				ground(i, true)
			end
		end, function(s, u, dt)
			local v = V(0, 1.5 * sin(3.4 * s))
			local under = V(0, -90 * (1 - smooth((s - GO + 0.04) / 0.2))) -- until the lens looks down: his brow stood before the moon
			local a, blow = smooth((s - AIR) / 0.26), out3((s - BLOW) / 0.1)
			O.Giant(foot + v + under + V(0, 20 * blow, -16 * blow), GIANT, 72 + 8 * a - 26 * blow)
			lids((0.36 * out3((s - WAKE) / 0.08) + 0.5 * out3((s - WAKE - 0.16) / 0.1)) * (1 - 0.8 * a), smooth((s - WAKE - 0.14) / 0.12))
			A.Set({ mouth = clamp(0.9 * a, 0, 1) })
			O.Lamp(V(0, 63, -9), AMBER, 1.2 * smooth((s - WAKE) / 0.15) * (1 - blow))
			if s < BLOW then
				lay(BED + v)
				local up = smooth((s - WAKE - 0.06) / 0.1)
				me.P, me.R = V(0.4 - 0.4 * up, top + 3 + 6 * up * (1 - up)), K.lean(0, 0, PI / 2 * (1 - up))
				snug(PI * (1 - up))
			else -- up at the lens and past it
				sneezed({ { V(0, 62, 0), V(26, 430, 128), 10, 6 }, { V(-5, 60, -2), V(-120, 400, 60), -11, 7 }, { V(6, 60, 2), V(150, 420, 110), 10, -8 }, { V(1, 60, -4), V(-60, 330, 210), -9, 10 } }, s - BLOW, 60)
			end
		end, {
			{ 0, "BedSky", { FadeIn = 0.2 } }, { 0, "CueCalm" }, { 0.1, "MonsterBreath", { Volume = 0.45, Pitch = 0.75, For = 1, FadeOut = 0.4 } }, { GO - 0.05, "WhooshBig", { Volume = 0.8, Land = 0.5 } }, { GO + 0.45, "HitSub", { Volume = 0.8 } },
			{ WAKE, "HitBraam", { Volume = 0.8, For = 0.9, FadeOut = 0.4 } }, { WAKE, { 0.6, 0.3 } }, { WAKE + 0.06, function()
				x.pose(POSES.small, 0.08, out3)
			end }, { WAKE + 0.08, K.petCry(2, 0.25, 1) }, { AIR - 0.04, "BreathIn", { Volume = 1, Pitch = 0.6 } }, { BLOW - 0.1, "Hush", { For = 0.1, To = 0.02 } }, { BLOW, function()
				air()
				burst(V(0, 60, 24), V(0, 420, 90), 130, 15)
			end }, { BLOW, "MonsterRoar", { Volume = 1, Pitch = 1.5, For = 0.8, FadeOut = 0.4 } }, { BLOW, "HitBoom", { Volume = 0.8 } }, { BLOW, "CloudShatter", { Volume = 0.7 } }, { BLOW, { 1.8, 0.4 } }, { BLOW + 0.06, function()
				O.Night(false)
			end }, { real - 0.03, function()
				x.flash(0.9)
			end },
		})
	end
	-- before the fight against the breath nobody is caught yet: they tumble before the mouth that takes the next breath
	local function gasp(real: number)
		local k = 18
		beat("gasp", real, { Mm = { 24, 26 }, Hand = 0.4, Cam = { V(5, 57, 50), V(3, 59, 46) }, Look = { V(0, 66, -40), V(0, 62, -30) }, Grade = { Tint = WHITE:Lerp(look.rift, 0.1), Contrast = 0.08, Saturation = 0.04, In = 0.1 } }, function()
			O.Storm(-40)
			O.Lamp(V(3, 66, 34), look.bolt, 0.35)
			B.Cut(true)
			K.strike(0.8)
			A.Set({ eyes = 1, mouth = 0.15, fists = 0.3, look = Vector2.new(0, -0.6) })
			for i = 1, n do
				ground(i, false)
			end
		end, function(s, u, dt)
			A.Set({ mouth = 0.15 + 0.85 * smooth((s - 0.35) / 0.45) })
			O.Giant(V(0, -24, -170), k, 4 + 8 * smooth((s - 0.3) / 0.5))
			local d, pull = out3(s / 0.5), smooth((s - 0.5) / 0.5)
			me.P = V(16, 92, 34):Lerp(V(1, 61, 14), d) + V(0, 0, 8 * pull)
			me.R = K.lean(10, 7 * (1 - d), PI) -- to the lens, swimming away from it
			K.fly({ V(-9, 4, -6), V(9.5, -1, -4), V(-1, 8, -8) }, s, { V(-8, 3, -10), V(8, -2, -9), V(0, 7, -12) }, pull, 9 * (1 - d))
		end, {
			{ 0, "BedStorm", { FadeIn = 0.1 } }, { 0.05, "RainLoop", { Volume = 0.4 } }, { 0, "HitThunder1", { Volume = 0.8, For = 2, FadeOut = 1.5 } }, { 0.3, "MonsterBreath", { Volume = 0.9, Over = true } }, { 0.36, function()
				x.pose("flail", 0.15)
				x.wings("fly")
				F.Flail = 0.5
			end }, { 0.4, K.petCry(2, 0.4, 1) },
		})
	end

	if quick then
		nose(2.36)
		if K.fight == 2 then
			gasp(1)
		else
			slide(1.22)
		end
	else
		drop(2.4)
		pillow(2.1)
		breath(2.5)
		back(2.9)
		hello(1.4)
		haa(1.2)
		tchoo(1.2)
		slide(1.9)
	end
end

-------------------------------------------------------------------------------------------------------------------------------------------
function M.Pick(landing: number): number
	local force = if RunService:IsStudio() then tonumber(Players.LocalPlayer:GetAttribute("QAFallOpening")) else nil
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

function M.Light(which: number, look: any, full: boolean): Color3
	if which == 2 then
		return MOONLIT:Lerp(WHITE, 0.3)
	elseif which == 3 then
		return (look.storm :: Color3):Lerp(look.deep, 0.4)
	end
	return (if full then look.calm else look.pale):Lerp(WHITE, 0.3)
end

function M.Add(K: any, which: number, quick: boolean)
	local O = own(K)
	K.S.Sky(K.look.night)
	if which == 2 then
		O.Night(true)
		softBed(K, O, quick)
	else
		(require(Pets:WaitForChild("FallOpeningsHunt") :: ModuleScript) :: any).Add(K, O, quick)
	end
end

return M
