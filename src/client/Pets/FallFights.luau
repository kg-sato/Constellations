--!strict
-- FallFights (2026-12-22, owner: "Add some variation for the reveal / fight scene as the player progresses", "also add QTEs somewhere
-- else in the game if possible"): the fights of the fall film. All begin where the storm's hand has taken the three pets and end with the
-- player thrown out of the sky among the three clouds that hold them, so the film before and after is the same.
--   1 Fist     he lands on the fist and pulls a pet out of it; the other hand comes down on him
--   2 Breath   between its fingers, between its palms, against its breath
--   3 Hand     he flies his fist through its palm; the lightning gets him
-- The stronger he is (section, wings), the more of them he may meet and the better he does; never the same twice running.
-- In each one ring closes (FallFilm's ask) in a slow moment: pressed in time he does it, else the storm does; both take the same time.
--   Pick(zone, wing, landing) -> number    Add(K, fight, quick)   lays its beats: 9 s, quick 3.3 s. K = FallFilm's helpers
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local FallPoses = require((script.Parent :: Instance):WaitForChild("FallPoses", 10) :: ModuleScript) :: any

local M = {}

local PI = math.pi
local rad, sin, cos, clamp, exp = math.rad, math.sin, math.cos, math.clamp, math.exp
local FIST, BREATH, HAND = 1, 2, 3
local function V(x: number, y: number, z: number): Vector3
	return Vector3.new(x, y, z)
end

local before = 0
function M.Pick(zone: number, wing: number, landing: number): number
	local force = if RunService:IsStudio() then tonumber(Players.LocalPlayer:GetAttribute("QAFallFight")) else nil
	if force then
		return force
	end
	local power = math.max(zone, wing)
	local may = if power <= 2 then { FIST, BREATH } elseif power <= 5 then { BREATH, HAND, FIST } else { HAND, BREATH }
	local i = (landing - 1) % #may + 1
	if may[i] == before then
		i = i % #may + 1
	end
	before = may[i]
	return before
end

function M.Add(K: any, fight: number, quick: boolean)
	local x, S, B, A, F, me, n, calm, look, BIG = K.x, K.S, K.B, K.A, K.F, K.me, K.n, K.calm, K.look, K.BIG
	local smooth, out3, span, rel, lean, pet, cloud, grip, monster, hand, palm, beat = K.smooth, K.out3, K.span, K.rel, K.lean, K.pet, K.cloud, K.grip, K.monster, K.hand, K.palm, K.beat
	local STORM, DEEP, PALE = look.storm :: Color3, look.deep :: Color3, look.pale :: Color3
	local HUE = { Tint = Color3.new(1, 1, 1), Contrast = 0.07, Saturation = 0.08, In = 0.08 }
	-- lightning in a beat: { second, x and z of where it strikes, its width, how bright, how loud }
	local function storm(list: { { number } }): { { any } }
		local out: { { any } } = {}
		for _, q in list do
			table.insert(out, { q[1], function()
				K.thunder(V(1.18 * q[2], 420, q[3] - 30), V(q[2], 4, q[3]), q[4], q[5], q[6])
			end })
		end
		return out
	end
	local good = false
	local PALM = { cold = { Color3.fromRGB(128, 96, 210), Color3.fromRGB(84, 62, 150) } } -- its hand, in pieces
	local function turned(yaw: number, tip: number?, roll: number?): CFrame
		return CFrame.Angles(0, yaw, 0) * CFrame.Angles(tip or 0, 0, 0) * CFrame.Angles(0, 0, roll or 0)
	end
	-- a hand with its palm down over a point, the fingers to the right, its arm out of the picture on the left
	local DOWN = CFrame.fromMatrix(Vector3.zero, V(0, 0, 1), V(1, 0, 0))
	local function over(which: number, v: Vector3, tilt: CFrame, k: number, curl: number, thumb: number, spread: number?, torn: number?)
		hand(which, CFrame.new(v) * tilt * DOWN * CFrame.new(V(0, -5.2, 2.6) * k), k, curl, thumb, spread, torn)
	end
	-- the three clouds tumble away with him: round a point, s seconds after the blow
	local function tumble(v: Vector3, s: number, wide: number)
		for i = 1, n do
			local a = i * 2.1 + 1.2 * s
			cloud(i, v + V(cos(a) * wide, 4 * sin(2 * s + i) + 3 * (i - 2), sin(a) * wide), CFrame.Angles(5 * s + i, 4 * s, 2 * s))
		end
	end
	local function face(t: { [string]: any })
		A.Set(t)
	end
	local function arena(z: number)
		S.Layout("arena", z)
		S.Dark(9999)
		S.Rift(1)
		S.Light("storm", 0)
		S.Rain(1)
		S.Puffs0(PALE)
		S.Wads0()
	end
	-- the ring's answer shows on him at once: his wings open, light on him
	local pressed = false
	local function answer(s: number, late: number)
		if not pressed and s < late and K.won() and K.answered() then
			pressed = true
			x.wings("flare")
			B.Star(me.P + V(0, 1, 0), 7, 0.25)
			K.strike(0.35)
		end
	end
	local function askFor(seconds: number, a: number, b: number): () -> () -- a, b = where on the screen the ring closes: beside him, over nothing that matters
		return function()
			pressed = false
			K.ask(seconds, UDim2.fromScale(a, b))
		end
	end

	-- 1 ==========================================================================================================================
	-- he pulls at a pet that sticks out of the fist; `C` the fist's hollow, its top 9.5 studs over it
	local C = V(0, 58, -40)
	local TOP = 9.5
	local STAND = V(5.2, TOP + 2.7, 1)
	local function fist(s: number, jolt: number, open: number?)
		local v = C + V(1.2 * sin(s * 9), 1.6 * sin(s * 7.3), 0) * jolt
		palm(1, v, V(0, 0, 1), 5, 0.74 * (1 - (open or 0)), 1 - (open or 0), 0.8 * (open or 0))
		return v
	end
	local function tug(s: number, v: Vector3, out: number) -- he leans back, the pet comes a little way out each time
		local pull = 0.5 + 0.5 * sin(s * 8)
		me.P = v + STAND + V(0.9 * pull, -0.35 * pull, 0)
		me.R = turned(PI / 2) * CFrame.Angles(rad(10 + 16 * pull), 0, rad(4) * sin(s * 11))
		pet(1, v + V(0.8 + 0.9 * pull, TOP - 0.7 + out + 0.8 * pull, 0.5), turned(-PI * 0.72, 0.1, rad(12) * sin(s * 12)))
	end
	local function onFist(real: number, name: string, first: boolean)
		beat(name, real, { Mm = { 34, 40 }, Hand = 0.7, Cam = { C + V(-13, TOP + 6, 25), C + V(-8, TOP + 4.5, 20) }, Look = { C + V(2.5, TOP + 2, -2), C + V(3.2, TOP + 3, -2) }, Grade = HUE }, function()
			arena(0)
			face({ eyes = 0.8, mouth = 0.15, fists = 0, clench = 0, dark = 0, swing = 0, look = Vector2.new(-0.4, -0.5) })
			x.pose(if first then FallPoses.lunge else FallPoses.strain, 0.05)
			x.wings("flare")
			x.gaze(nil)
			F.Flail = 0.15
			me.P = C + STAND
		end, function(s, u, dt)
			monster(V(84, -44, -300), PI + 0.2, BIG)
			local v = fist(s, 0.7)
			if s < 0.2 and first then -- he comes in over the edge and grabs hold
				me.P = v + STAND + V(26, 10, 34) * (1 - s / 0.2)
				me.R = turned(PI / 3) * lean(60 * (1 - s / 0.2))
				pet(1, v + V(0.8, TOP - 0.7, 0.5), turned(-PI * 0.72))
			else
				tug(s, v, 0.6 * u)
			end
		end, {
			{ 0.18, "Whack", { Volume = 0.6 } }, { 0.18, { 0.9, 0.25 } }, { 0.2, function()
				x.pose(FallPoses.strain, 0.1)
				K.gust(C + V(6, TOP - 1, 3), V(5, 3, 3), 12, 5, 2.4, 0.5)
			end }, { 0.45, K.petCry(1, 0.5, 1.2) }, { 0.6, "ClothRush", { Volume = 0.4 } }, { 0.75, function()
				K.sweat(6)
			end }, { 1.1, function()
				K.sweat(6)
			end },
		})
		K.more(storm({ { 0.55, 270, -440, 8, 0.6, 0.6 } }))
	end
	-- the other hand over him, slow; the ring
	local function handOver(real: number, ring: number)
		beat("ring", real, { Press = true, Pace = 3.4, Mm = { 26, 22 }, Hand = 0.25, Roll = { 0, -5 }, Ease = "InOut", Cam = { C + V(-5, TOP + 1.5, 20), C + V(-3.5, TOP + 0.5, 16.5) }, Look = { C + V(3.2, TOP + 6, 0), C + V(3.4, TOP + 8, 0) }, Grade = HUE }, function()
			S.Light("still", 0)
			x.pose(FallPoses.strain, 0.05)
			K.light(0.35)
			K.lamp.CFrame = K.SP * CFrame.new(C + V(-2, TOP + 9, 12))
			x.gaze(rel(0, 30, -4))
			F.Flail = 0.05
		end, function(s, u, dt)
			monster(V(84, -44, -300), PI + 0.2, BIG)
			local v = fist(s, 0.5)
			tug(1.4 * s, v, 0.6 + 0.9 * u)
			over(2, C + V(6, TOP + 50 - 24 * smooth(u), -4), CFrame.Angles(0, 0, rad(-24)), 6, 0.2 + 0.1 * u, 0, 0.8)
			answer(s, real / 3.4)
		end, {
			{ 0.02, askFor(ring, 0.2, 0.47) }, { 0, "Hush", { For = real / 3.4, To = 0.3 } }, { 0.03, "WhooshLow", { Volume = 0.7, Pitch = 0.55 } }, { 0.05, "Heartbeat", { Volume = 0.8 } }, { 0.25, "Heartbeat", { Volume = 0.9 } }, { 0.42, "Heartbeat", { Volume = 1 } }, { 0.1, function()
				K.sweat(5)
			end },
		})
	end
	-- pressed: the pet comes free, he drops off with it and the hand hits its own fist. Not pressed: it comes down on him, shuts, lifts him up
	local function free(real: number)
		local HIT = 0.16
		local t0 = K.now()
		beat("free", real, { Mm = { 30, 26 }, Hand = 0.8, Cam = function(): Vector3
			local s = K.clock(t0)
			if good then
				return K.SP * (C + V(-6, TOP + 2, 34):Lerp(V(4, TOP - 9, 50), smooth(s / real)))
			end
			return K.SP * (C + V(-6, TOP + 2, 34):Lerp(V(-11, TOP + 38, 25), smooth((s - 0.45) / 0.9)))
		end, Look = function(): Vector3
			return K.SP * (if good then me.P:Lerp(C + V(4, TOP + 4, 0), 0.42) else me.P + V(3, -1.5, -4))
		end, Grade = HUE }, function()
			good = K.won()
			S.Light("storm", 0)
			K.light(0)
			x.gaze(nil)
			x.pose(if good then FallPoses.carry else FallPoses.flinch, 0.08, out3)
			x.wings(if good then "fly" else "ride")
			F.Flail = 0.2
			face({ mouth = 0.1, eyes = 1, look = Vector2.new(0.4, -0.4) })
		end, function(s, u, dt)
			local hurt = if good then out3((s - HIT) / 0.25) else 0
			monster(V(84, -44, -300 - 26 * hurt), PI + 0.2, BIG, rad(-7) * hurt)
			face({ mouth = if good then 0.9 * hurt else 0.25, look = Vector2.new(0.4, if good then -0.4 else -0.4 + 0.7 * smooth(s / 0.8)) })
			local k = clamp((s - HIT) / 0.12, 0, 1)
			if good then
				-- it lies on its own fist, then snaps back up to be shaken
				local up = smooth((s - 0.5) / 0.6)
				local v = fist(s, 0.4 + 2.5 * exp(-5 * math.max(s - HIT, 0)) * k, smooth((s - HIT) / 0.35))
				over(2, C + V(4, TOP + 28 * (1 - clamp(s / HIT, 0, 1)) + 5 + 46 * up, -4 - 30 * up), CFrame.Angles(0, 0, rad(-24) * (1 - k) + rad(10) * up + rad(16) * sin(16 * s) * up), 6, 0.15, 0.2, 0.5 + 0.5 * up)
				-- he goes over backwards off the edge with it in his arms, turns once, his wings catch him
				local w = out3(s / 0.9)
				me.P = C + STAND + V(9 * w, 5 * sin(PI * clamp(s / 0.7, 0, 1)) - 15 * smooth((s - 0.2) / 1.2), 21 * w + 5 * s)
				me.R = turned(PI / 2 + (PI / 2) * smooth(s / 0.4)) * CFrame.Angles(2 * PI * smooth((s - 0.06) / 0.62), 0, 0) * lean(18 * smooth((s - 0.7) / 0.3))
				pet(1, me.P + me.R * V(2.7, -0.5, -0.9), me.R * turned(0.25, 0, 0.12 * sin(8 * s)))
				for i = 2, n do -- the two others tumble out of the open hand into the storm's lumps
					local d = math.max(s - 0.3, 0)
					local q = v + V(if i == 2 then -9 - 22 * d else 3 - 12 * d, 3 + 20 * d - 26 * d * d, 3 + 9 * d)
					pet(i, q, CFrame.Angles(6 * d, PI, 4 * d + i))
					grip(i, q, s, 0.35 + 0.4 * smooth(d / 0.7), 6)
				end
			else
				local shut = smooth((s - HIT) / 0.22)
				local lift = smooth((s - 0.55) / 0.9)
				fist(s, 0.4)
				local v = C + V(2, TOP + 32 * (1 - clamp(s / HIT, 0, 1)) + 3 + 26 * lift, -4 + 8 * lift)
				-- the palm turns up to the lens round him: his head and arms look out at its top
				palm(2, v, V(0, -1 + 1 * lift, 0.35 + 0.65 * lift).Unit, 4.2, 0.1 + 0.62 * shut, shut, 0.6 * (1 - shut))
				me.P = v + V(0.4 * sin(16 * s), 0.5 + 9.2 * lift, 1.5) + V(0.8 * sin(9 * s), 0, 0) * lift
				me.R = turned(PI + 0.3 * sin(7 * s) - 0.3, 0, 0.16 * sin(11 * s))
				pet(1, C + V(0.8, TOP - 0.7 - 4 * shut, 0.5), turned(-PI * 0.72))
			end
		end, {
			{ 0, "ClothRush", { Volume = 0.6 } }, { 0, "WhooshFast", { Volume = 0.8 } }, { 0.02, function()
				if good then
					K.petCry(1, 0.6, 1.4)()
					B.Star(C + V(1, TOP + 3, 1), 16, 0.22)
				end
			end }, { HIT, "HitBoom", { Volume = 1 } }, { HIT, "HitSub", { Volume = 0.8 } }, { HIT, { 2.2, 0.5 } }, { HIT, function()
				x.hitstop(0.05)
				B.Star(C + V(0, TOP + 2, 2), 34, 0.22)
				K.gust(C + V(0, TOP + 2, 0), V(0, 0, -10), 62, 16, 6, 0.8)
				if good then
					S.Shock(0.05)
				end
			end }, { HIT + 0.12, function()
				x.sfx(if good then "MonsterRoar" else "MonsterGrowl", { Volume = 0.8, Pitch = if good then 1.25 else 0.8, For = 1.4, FadeOut = 0.6 })
			end }, { 0.62, function()
				x.pose(if good then FallPoses.carry else "flail", 0.12)
				F.Flail = if good then 0.1 else 0.5
				K.sweat(6)
			end }, { 0.7, "WingFlapBig", { Volume = 0.8 } }, { 0.95, function()
				if good then -- he has it: one look at it, one at the storm
					x.gaze(function(): Vector3?
						return if K.petOf[1] then K.SP * K.petOf[1].at.Position else nil
					end)
					x.sfx("PetJoy", { Volume = 0.5 })
				end
			end }, { real - 0.3, function()
				x.gaze(nil)
			end },
		})
		K.more(storm({ { 0.75, -150, -430, 7, 0.65, 0.65 }, { 1.35, 210, -470, 8, 0.55, 0.6 } }))
	end
	-- the back of its hand from the side of the picture; he goes past the lens, the clouds after him
	local BURST = { { 25, -5, -21, 51, 17, 14 }, { 24, -1, -8, 64, 10, 15 }, { 23, -13, -6, 94, 0, 15 }, { 23, -1, 6, 51, 9, 8 }, { 25, -19, -22, 63, 24, 12 }, { 26, 12, -12, 91, -6, 13 }, { 23, -23, 2, 50, 17, 15 }, { 26, 12, 2, 75, -3, 9 }, { 33, 7, -20, 89, -19, 13 } } -- place and speed, from the blow: never before him, never through each other
	local function swat(real: number, name: string)
		local HIT = 0.36 * real
		local P = V(0, 66, 0)
		beat(name, real, { Mm = { 27, 22 }, Hand = 1, Roll = { 3, -9 }, Ease = "InOut", Cam = { P + V(3, -4, 28), P + V(16, -12, 34) }, Look = function(): Vector3
			return K.SP * (P + V(0, 1.5, -6)):Lerp(me.P, if me.P.X > 1 then 0.86 else 0)
		end, Grade = HUE }, function()
			S.Layout("arena", 0)
			S.Wads0()
			good = K.won()
			S.Light("storm", 0)
			K.light(0)
			x.wings(if good then "fly" else "ride")
			x.pose(if good then FallPoses.carry else "flail", 0.03)
			x.gaze(nil)
			face({ mouth = 0.7, eyes = 0.7, dark = 0, fists = 0, look = Vector2.new(0, -0.3) })
		end, function(s, u, dt)
			monster(V(-30, -46, -270), PI, BIG)
			local a = clamp(s / HIT, 0, 1)
			local d = math.max(s - HIT, 0)
			-- its hand sweeps through from the left, edge on, and on out of the picture
			local q = P + V(-120 + 114 * a * a + 50 * d, 26 * (1 - a) + 60 * d, -34 + 26 * a - 90 * d)
			hand(2, CFrame.new(q) * CFrame.Angles(0, -PI / 2, 0) * CFrame.Angles(0, 0.3 - 0.9 * a, 0.35) * CFrame.new(V(0, -5.6, 2.6) * 5), 5, 0.22, 0.5, 0.35)
			K.noHand(1)
			if d <= 0 then
				me.P = P + V(0, 1.2 * sin(5 * s), 8 * (1 - a) - 4)
				me.R = turned(PI) * lean(20)
				if good then
					pet(1, me.P + me.R * V(2.7, -0.5, -0.9), me.R * turned(0.25))
				else
					K.hidePets()
				end
				K.hidePets(2)
			else
				me.P = P + V(66 * d, -16 * d - 40 * d * d, -4 + 9 * d)
				me.R = CFrame.Angles(0, 9 * d, 0) * CFrame.Angles(0.6 + 11 * d, 0, 7 * d)
				tumble(me.P + V(-9 * d, 3, -12), d, 9 + 9 * d)
			end
			if d > 0 then -- what this storm throws bursts off its hand and flies with him, near the lens and far
				for i, q in BURST do
					K.throw(i, P + V(q[1] + q[4] * d, q[2] + q[5] * d - 34 * d * d, q[3] + q[6] * d), CFrame.Angles(6 * s + i, 5 * s, i), 1.1)
				end
			end
		end, {
			{ 0, "WhooshBig", { Volume = 1, Land = HIT } }, { HIT, "HitBoom", { Volume = 1 } }, { HIT, { 2.8, 0.6 } }, { HIT, function()
				K.loose()
				K.struck()
				K.gust(P + V(-4, 0, -8), V(40, 10, -30), 44, 14, 6, 0.7)
			end }, { HIT + 0.25, "WhooshLow", { Volume = 0.7 } }, { HIT + 0.45, "WhooshFast", { Volume = 0.8, Pitch = 0.9 } },
		})
		K.more(storm({ { HIT, 60, -400, 8, 1, 0.7 } }))
	end
	-- the chase to it: he comes at the lens from far off, screws through what the storm throws, and is past; the lens after him, to the giant
	local function dive(real: number)
		local EYE = V(9, 57, -205)
		local SPEED = 185
		local function way(s: number): Vector3
			return V(12 * sin(2.6 * s), 63 + 8 * sin(2 * s + 0.6) - 3, -14 - SPEED * s)
		end
		local t0 = K.now()
		beat("dive", real, { Mm = { 30, 25 }, Hand = 0.8, Roll = { -6, 7 }, Cam = if calm then EYE else function(): Vector3
			local s = math.max(K.clock(t0) - 1, 0)
			return K.SP * (EYE + V(-4 * s, 5 * s * s, -78 * s * s))
		end, Look = if calm then V(0, 88, -560) else function(): Vector3
			local s = K.clock(t0)
			return K.SP * way(s + 0.03) + V(0, 14 * smooth((s - 1.3) / 0.8), 0)
		end, Grade = HUE }, function()
			arena(-330)
			face({ mouth = 0.5, eyes = 0.85, fists = 0.8, clench = 1, dark = 0, swing = 0, look = Vector2.new(0, -0.5) })
			K.noHand(1)
			x.pose(FallPoses.lunge, 0.05)
			x.wings("fly")
			x.gaze(nil)
			F.Flail = 0.12
			S.Streaks(1.3)
			for i, q in { { -52, 40, -60, 60 }, { 66, 30, -20, 74 }, { -120, 90, 110, 150 }, { 150, 70, 150, 170 }, { 20, 130, 220, 150 }, { -70, 30, -290, 60 }, { 54, 86, -350, 40 }, { -44, 96, -430, 44 }, { 40, 26, -140, 30 }, { 96, 30, -440, 80 } } do
				S.Puff(i, CFrame.new(q[1], q[2], q[3]) * CFrame.Angles(0, i, 0), q[4], if i % 2 == 0 then STORM else PALE)
			end
		end, function(s, u, dt)
			monster(V(0, -46, -790), PI, BIG)
			me.P = way(s)
			local roll = 2 * PI * (smooth((s - 0.38) / 0.4) + smooth((s - 1.5) / 0.45))
			me.R = lean(82, -roll, 0.12 * cos(2.6 * s))
			-- the pets, far ahead in his fist
			K.hidePets()
			-- from its fists, down his way: one through the place he has just left, one by the lens
			for i = 1, 9 do
				local at = 0.02 + 0.24 * (i - 1)
				local w = (s - at) / 0.95
				if w > 0 and w < 1.35 then
					local from = V(if i % 2 == 0 then 176 else -176, 130, -740)
					local meet = way(at + 0.95) + V(({ 5, -9, 7, -4, 12, -7, 3, -14, 8 })[i], ({ 5, -3, 6, 7, -6, 9, -4, 3, 6 })[i], 0)
					if i == 4 then
						meet = EYE + V(8, 3.5, -4) -- 10 studs from the lens
					end
					K.throw(i, from:Lerp(meet, w), CFrame.Angles(6 * s + i, 4 * s, i), 2.1)
				else
					K.throw(i, V(0, 4000, 4000), CFrame.identity, 2.1)
				end
			end
		end, {
			{ 0, "DiveWhoosh", { Volume = 0.8 } }, { 0.4, "WhooshFast", { Volume = 0.7, Pitch = 1.2 } }, { 0.93, "WhooshBy", { Volume = 1, Pitch = 1.1 } }, { 0.98, "WhipPan", { Volume = 0.6 } }, { 0.95, { 0.8, 0.35 } }, { 1.5, "WhooshFast", { Volume = 0.6, Pitch = 1 } }, { 1.65, "WhooshBy", { Volume = 0.9, Pitch = 0.8 } }, { 1.68, { 1, 0.3 } }, { 0.6, "MonsterGrowl", { Volume = 0.6, Pitch = 0.9 } },
			{ 0, "CueChase" }, { 0.02, "WingSlam", { Volume = 0.8 } }, { 0.3, K.petCry(1, 0.35, 1) }, { 1.35, K.petCry(2, 0.35, 1) }, { 0.7, "WhooshFast", { Volume = 0.5, Pitch = 0.95 } }, { 1.2, "WhooshFast", { Volume = 0.5, Pitch = 1.05 } }, { 1.95, "WhooshFast", { Volume = 0.5, Pitch = 1.15 } },
			{ real - 0.05, function()
				S.Streaks(0)
			end },
		})
		-- left and right of his way: behind him as he comes, then before him at the giant's feet
		K.more(storm({ { 0.12, -58, 70, 3.6, 0.85, 0.7 }, { 0.52, 62, 10, 3.6, 0.85, 0.7 }, { 1.12, 62, -400, 5, 0.85, 0.7 }, { 1.54, -84, -480, 6, 0.85, 0.7 }, { 1.98, 120, -540, 7, 0.85, 0.7 } }))
	end

	-- 2 ==========================================================================================================================
	-- from behind its hand: the light between two fingers, he comes through on his side, they shut behind him
	local function fingers(real: number)
		local W, k = V(0, 46, -90), 9
		local THROUGH = 0.72 * real
		local SLIT = V(0, W.Y + 2.6 * k, W.Z - 2.6 * k) -- between its second and third finger
		beat("fingers", real, { Mm = { 30, 26 }, Hand = 0.7, Ease = "InOut", Cam = { SLIT + V(11, -13, -66), SLIT + V(7, -7, -56) }, Look = { SLIT + V(0, 3, 0), SLIT + V(0, 1, 0) }, Grade = HUE }, function()
			arena(0)
			S.Streaks(1)
			x.pose(FallPoses.drill, 0.05)
			x.wings("ride")
			x.gaze(nil)
			F.Flail = 0.05
			for i, q in { { -110, 60, 90, 110 }, { 120, 80, 130, 130 }, { 20, 130, 190, 130 }, { -60, 30, 210, 140 }, { 60, 30, 60, 60 } } do
				S.Puff(i, CFrame.new(q[1], q[2], q[3]) * CFrame.Angles(0, i, 0), q[4], PALE)
			end
			K.hidePets()
			K.away()
		end, function(s, u, dt)
			local shut = smooth((s - THROUGH - 0.04) / 0.2)
			palm(2, W + V(0, 0, 24 * (1 - smooth(s / THROUGH))), V(0, 0, 1), k, 0.02 + 0.6 * shut, 0.5 * shut, 1 - shut) -- its back to the lens
			K.show(A.model, false)
			me.P = SLIT + V(2 * sin(7 * s) * (1 - shut), 10 * (1 - smooth(s / THROUGH)) - 9 * smooth((s - THROUGH) / 0.35), 170 * (THROUGH - s) / THROUGH)
			me.R = lean(84, 2 * PI * smooth((s - 0.12 * real) / (0.4 * real)) + PI / 2 * smooth((s - 0.4 * real) / (0.15 * real)) + 1.5 * PI * smooth((s - THROUGH) / 0.4))
			for i = 1, 5 do -- what it threw at him before
				local w = (s + 0.16 * i) / 0.9
				K.throw(i, V(({ -30, 26, 12, -18, 34 })[i], SLIT.Y + ({ 16, -14, 30, -22, 10 })[i], -60 + 210 * w), CFrame.Angles(6 * s + i, 4 * s, i), 2.4)
			end
			for i = 6, 8 do -- and more from beside the lens, out through the same gap at him
				local w = (s - ({ 0.02, 0.3, 0.56 })[i - 5]) / 0.36
				if w > 0 then
					K.throw(i, V(12, 72, -185) + V(-14, 16, 85) * w, CFrame.Angles(6 * s + i, 4 * s, i), 1.3)
				end
			end
		end, {
			{ 0, "CueChase" }, { 0.02, "DiveWhoosh", { Volume = 0.7 } }, { 0.3, "WhooshFast", { Volume = 0.7, Pitch = 1.1 } }, { 0, "WhooshBig", { Volume = 0.7, Land = THROUGH } }, { THROUGH - 0.05, "WhooshBy", { Volume = 1, Pitch = 1.2 } }, { THROUGH + 0.16, "HitBoom", { Volume = 0.8, Pitch = 0.9 } }, { THROUGH + 0.16, { 1.3, 0.3 } }, { THROUGH + 0.16, function()
				K.gust(SLIT + V(0, 4, 4), V(0, 0, -20), 36, 10, 5, 0.6)
			end },
		})
		K.more(storm({ { 0.12, 74, 120, 6, 0.8, 0.7 }, { 0.62, -66, 170, 6, 0.7, 0.65 } }))
	end
	-- its two palms, he between them; he goes up through the slit as they meet
	local function clap(real: number)
		local W, k = V(0, 62, -70), 8
		local MEET = 0.48 * real
		beat("clap", real, { Mm = { 25, 28 }, Hand = 0.8, Cam = { W + V(6, 38, 60), W + V(4, 44, 64) }, Look = if calm then W + V(0, 24, 0) else function(): Vector3
			return K.SP * (W + V(0, 16, 0)):Lerp(me.P, 0.55)
		end, Grade = HUE }, function()
			arena(0)
			face({ mouth = 0.45, eyes = 0.75, fists = 0, look = Vector2.new(0, -0.4) })
			x.pose("startled", 0.08, out3)
			x.wings("flare")
			F.Flail = 0.1
			K.hidePets()
		end, function(s, u, dt)
			monster(V(0, -44, -330), PI, BIG)
			local a = clamp(s / MEET, 0, 1)
			local gap = 74 * (1 - a * a) + 3 + 22 * out3((s - MEET - 0.2) / 0.6)
			palm(2, W + V(-gap, -4, 0), V(1, 0, 0), k, 0.12, 0.1, 0.3)
			palm(1, W + V(gap, -4, 0), V(-1, 0, 0), k, 0.12, 0.1, 0.3)
			local go = math.max(s - 0.7 * MEET, 0)
			local rise = out3(go / 0.8)
			me.P = W + V(1.5 * sin(9 * s), 2 + 38 * rise, 6 + 38 * rise)
			me.R = lean(-8 * rise) * CFrame.Angles(0, 5 * PI * rise, 0) -- turns up out of it, ends with his face to the lens
		end, {
			{ 0, "WhooshBig", { Volume = 1, Pitch = 0.8, Land = MEET } }, { 0.62 * MEET, function()
				x.pose("reachUp", 0.1, out3)
				x.wings("ride")
				K.sweat(6)
			end }, { 0.7 * MEET, "WingSlam", { Volume = 0.8 } }, { 0.8 * MEET, "WhooshFast", { Volume = 0.8, Pitch = 1.2 } }, { 0.25, K.petCry(2, 0.4, 1.1) }, { MEET, "HitBoom", { Volume = 1 } }, { MEET, { 2.6, 0.5 } }, { MEET, function()
				x.hitstop(0.05)
				S.Shock(0.05)
				K.gust(W + V(0, 6, 0), V(0, 0, -16), 84, 18, 7, 0.8)
				B.Star(W + V(0, 8, 14), 40, 0.22)
			end }, { MEET + 0.24, function()
				x.pose(FallPoses.burst, 0.15, out3)
				x.wings("flare")
			end },
		})
		K.more(storm({ { MEET, 105, -330, 7, 0.8, 0.75 }, { MEET + 0.45, -96, -300, 6, 0.6, 0.6 } }))
	end
	-- before its mouth: everything goes in, he swims against it. `GOB` = the mouth's middle
	local GOB = V(0, 58, -96)
	local function mouth(v: Vector3, pitch: number) -- the giant with its mouth's middle at v, bent forward by `pitch`
		local c, d = cos(pitch), sin(pitch)
		local y, z = 4.6 * BIG, -5.2 * BIG
		monster(v - V(0, y * c + z * d, -(z * c - y * d)), PI, BIG, pitch)
	end
	-- lumps wheel round the light in his throat and into it: behind the hero it was one flat white sheet (2026-12-23). They are the
	-- wads after S.Wads, which nothing else uses
	local function gullet(s: number, pitch: number)
		local c, d = cos(pitch), sin(pitch)
		for i = 1, 14 do
			local far = i % 2 -- two wheels, the farther one smaller and faster
			local a = 2 * PI * i / 14 + (0.9 + 0.8 * far) * s
			local y, deep = (25 - 6 * far) * sin(a), 46 + 11 * far
			S.Wad(S.Wads + i, CFrame.new(GOB + V((52 - 12 * far) * cos(a), y * c + deep * d, y * d - deep * c)) * CFrame.Angles(0.9 * s + i, 0.7 * s, i), 27 - 6 * far, if far == 1 then STORM else DEEP)
		end
	end
	local function suck(real: number, name: string)
		beat(name, real, { Mm = { 27, 24 }, Hand = 0.7, Cam = { rel(8, -0.5, 15), rel(6.5, -1.5, 12) }, Look = { rel(-2, 1.5, -12), rel(-2, 2, -16) }, Grade = HUE }, function()
			arena(0)
			S.Streaks(1.4)
			face({ mouth = 1, eyes = 0.6, fists = 0.5, clench = 1, look = Vector2.new(0, -0.4) })
			x.pose(FallPoses.swimA, 0.05)
			x.wings("fly")
			F.Flail = 0.25
			x.gaze(nil)
			K.away()
			if not quick then
				K.hidePets()
			end
		end, function(s, u, dt)
			mouth(GOB, rad(8))
			gullet(s, rad(8))
			me.P = V(0, 60 + 1.2 * sin(7 * s), 26 - 9 * s - 9 * s * s)
			me.R = turned(PI) * lean(62 - 14 * u, rad(9) * sin(6 * s)) -- he swims to the lens, his feet to the mouth
			for i = 1, S.Wads do -- cloud torn off the sea and the walls, faster the nearer it is
				local t = ((s * 0.9 + i / S.Wads) % 1) ^ 1.7
				local a = i * 2.4
				local r = (44 + 60 * K.rnd(i)) * (1 - t) + 5
				local from = V(cos(a) * r, 58 + 0.6 * sin(a) * r, 66)
				S.Wad(i, CFrame.new(from:Lerp(GOB, t)) * CFrame.Angles(5 * s + i, 3 * s, i), (3 + 9 * K.rnd(i + 40)) * (1 - 0.5 * t), if i % 2 == 0 then PALE else STORM)
			end
			if quick then -- the pets go in first
				for i = 1, n do
					local t = clamp((s - 0.12 * i) / (0.62 * real), 0, 1) ^ 1.6
					if t < 1 then
						pet(i, (me.P + V(({ -8, 9, -2 })[i], ({ 2, -3, 6 })[i], -6)):Lerp(GOB, t), CFrame.Angles(9 * s * t, PI, 6 * s * t))
					else
						K.hidePets()
					end
				end
			end
		end, {
			{ 0, "WhooshBig", { Volume = 0.9, Pitch = 0.6 } }, { 0, "MonsterBreath", { Volume = 1, Pitch = 1.1 } }, { 0.05, { 0.7, real } }, { 0.1, "RiserReverse", { Volume = 0.7 } }, { 0.35 * real, "WhooshFast", { Volume = 0.6, Pitch = 0.9 } }, { 0.75 * real, "WhooshFast", { Volume = 0.6 } }, { 0.3, function()
				x.pose(FallPoses.swimB, 0.2)
				K.sweat(5)
			end }, { 0.55, function()
				x.pose(FallPoses.swimA, 0.2)
			end }, { 0.8, function()
				x.pose(FallPoses.swimB, 0.2)
				K.sweat(5)
			end }, { 1.05, function()
				x.pose(FallPoses.swimA, 0.2)
			end }, { 1.3, function()
				x.pose(FallPoses.swimB, 0.2)
			end }, { 0.15, K.petCry(1, if quick then 0.6 else 0.2, 1.1) },
		})
		K.more(storm(if quick then { { 0.4, -120, -330, 7, 0.7, 0.65 } } else { { 0.35, -120, -330, 7, 0.7, 0.65 }, { 0.95, 90, -360, 7, 0.65, 0.65 } }))
	end
	-- it holds its breath, he hangs right before its teeth and looks back at them
	local function breathHeld(real: number, ring: number)
		beat("ring", real, { Press = true, Pace = 3.4, Mm = { 30, 27 }, Hand = 0.25, Ease = "InOut", Cam = { rel(5.5, -1.5, 10.5), rel(3.5, -2, 9) }, Look = { rel(-0.6, 0.8, -4), rel(-0.4, 1, -4) }, Grade = HUE }, function()
			S.Light("still", 0)
			S.Streaks(0)
			x.pose(FallPoses.dread, 0.05)
			x.wings("ride")
			F.Flail = 0.05
			K.light(0.2)
			K.hidePets()
		end, function(s, u, dt)
			mouth(GOB, rad(8 - 14 * smooth(u)))
			face({ mouth = 0.45 + 0.55 * smooth((u - 0.6) / 0.4), eyes = 0.6 + 0.3 * u })
			me.P = V(0, 58 + 0.5 * sin(12 * s), GOB.Z + 30 + 2 * u)
			me.R = turned(PI + 0.42) * lean(6 + 8 * u)
			K.lamp.CFrame = K.SP * CFrame.new(me.P + V(4, 4, 8))
			for i = 1, 14 do -- the last lumps still drift in round its lips
				local a = i * 2.4 + 0.3 * s
				local r = 46 + 20 * K.rnd(i)
				S.Wad(i, CFrame.new(GOB + V(cos(a) * r, 0.6 * sin(a) * r, 12 + 26 * K.rnd(i + 9) * (1 - 0.6 * u))) * CFrame.Angles(i, s + i, 0), 5 + 6 * K.rnd(i + 3), if i % 2 == 0 then PALE else STORM)
			end
			S.Wads0(15)
			gullet(real + s, rad(8 - 14 * smooth(u)))
			answer(s, real / 3.4)
		end, {
			{ 0.02, askFor(ring, 0.7, 0.47) }, { 0, "Hush", { For = real / 3.4, To = 0.25 } }, { 0.04, "Heartbeat", { Volume = 0.8 } }, { 0.22, "Heartbeat", { Volume = 0.9 } }, { 0.4, "Heartbeat", { Volume = 1 } }, { 0.12, function()
				K.sweat(6)
			end },
		})
	end
	-- out with it, seen from between its teeth. Pressed: he stands in it behind his arms and it parts round him, he even gains on it.
	-- Not pressed: head over heels, smaller and smaller
	local function breath(real: number, last: boolean)
		local BLOW = if last then real - 0.62 else real + 9 -- quick: what ends it is in the same shot
		local HITS = 0.22 * real -- what it spits at him arrives
		local LENS = V(3, 57, -62)
		local dice, owed = Random.new(5), 0
		local lump: Vector3? = nil -- what he clings to
		beat("breath", real, { Mm = { 27, 24 }, Hand = 1, Roll = { -4, 5 }, Cam = { LENS, LENS + V(-3, 2, 3) }, Look = function(): Vector3
			return K.SP * (V(0, 59, 0):Lerp(me.P, 0.7))
		end, Grade = HUE }, function()
			good = K.won()
			S.Wads0()
			S.Light("storm", 0)
			S.Streaks(1.6)
			K.light(0.5)
			K.away()
			x.gaze(nil)
			x.pose(if good then FallPoses.wedge else FallPoses.arch, 0.08, out3)
			x.wings(if good then "flare" else "ride")
			F.Flail = if good then 0.08 else 0.6
			for i, q in { { -110, 60, 90, 110 }, { 120, 80, 130, 130 }, { 20, 130, 190, 130 }, { -60, 30, 210, 140 }, { 60, 30, 60, 60 } } do
				S.Puff(i, CFrame.new(q[1], q[2], q[3]) * CFrame.Angles(0, i, 0), q[4], PALE)
			end
		end, function(s, u, dt)
			local d = math.max(s - BLOW, 0)
			if good then
				me.P = V(0, 58 + 0.8 * sin(21 * s), -46 + 8 * out3(s / 0.35) - 8 * smooth((s - 0.7) / 0.5) + 8 * smooth((s - 1.3) / 0.6) + 170 * d * d + 40 * d)
				me.R = lean(26 + 10 * smooth((s - 0.7) / 0.4), rad(5) * sin(17 * s))
			else
				local hold = if last then 0 else smooth((s - 0.72) / 0.12) * (1 - smooth((s - 1.42) / 0.06))
				me.P = V(4 * sin(5 * s) * (1 - hold), 58 + 4 * sin(4 * s) * (1 - hold), -46 + 17 * out3(s / 0.7) + 7 * s + 26 * math.max(s - 1.42, 0) + 150 * d)
				me.R = CFrame.Angles(-7.5 * s, 0.4 * sin(4 * s), 3 * s):Lerp(turned(PI * 0.62) * lean(24, rad(12) * sin(13 * s)), hold)
				lump = if hold > 0.3 then me.P + V(-4.4, -0.6, 1.2) else nil
			end
			if d > 0 then
				me.R = CFrame.Angles(-9 * d, 0, 5 * d) * lean(20)
				tumble(me.P + V(0, 3, 6), d, 8 + 18 * d)
			end
			K.lamp.CFrame = K.SP * CFrame.new(me.P + V(3, 3, -8))
			owed += dt * (if calm then 14 else 44)
			while owed >= 1 do -- its spray, past the lens on every side
				owed -= 1
				local a, r = dice:NextNumber(0, 2 * PI), dice:NextNumber(5, 15)
				B.Add(if owed > 1 then "Lump" else "Bit", { v = LENS + V(r * cos(a), 0.8 * r * sin(a), -6), vel = V(16 * cos(a), 12 * sin(a), dice:NextNumber(150, 230)), size = { 1.4, dice:NextNumber(1.2, 2.4), 0.2 }, life = 0.75, tone = K.CLOUD, spin = 1 })
			end
			-- the breath: lumps past the lens to him; where he holds against it they part
			for i = 1, S.Wads do
				local t = (s * 1.7 + i / S.Wads) % 1
				local a = i * 2.4
				local z = LENS.Z - 14 + 170 * t
				local out = if good then 11 * smooth((z - me.P.Z + 26) / 24) else 4 * smooth((z - me.P.Z + 20) / 20)
				local r = 9 + 15 * K.rnd(i) + 26 * t + out
				if i == S.Wads and lump then
					S.Wad(i, CFrame.new(lump) * CFrame.Angles(0.3 * sin(9 * s), 0.6, 0.2 * sin(7 * s)), 8.5, PALE)
				elseif s < 0.3 * t then
					S.Wad(i, CFrame.new(0, 4000, 4000), 4)
				else
					S.Wad(i, CFrame.new(LENS:Lerp(me.P, math.min(1.4 * t, 1)).X + cos(a) * r, 58 + 0.75 * sin(a) * r, z) * CFrame.Angles(8 * s + i, 6 * s, i), (2.4 + 9 * t) * math.min(12 * (1 - t), 1), if i % 3 == 0 then STORM else PALE)
				end
			end
			for i = 1, 9 do -- and in it what this storm throws, big past the lens; the first straight at him, it breaks on him
				local t = (s * 1.25 + i / 9) % 1
				if i == 1 then
					if s < HITS then
						K.throw(1, (LENS + V(12, 7, -12)):Lerp(me.P + V(0, 1, -3), s / HITS), CFrame.Angles(9 * s, 7 * s, 0), 1.6)
					end
				elseif s > 0.3 * t then
					local a = i * 2.4 + 1.1
					local z = LENS.Z - 10 + 175 * t
					local r = 13 + 8 * K.rnd(i + 20) + 24 * t + (if good then 13 * smooth((z - me.P.Z + 26) / 24) else 0)
					K.throw(i, V(LENS:Lerp(me.P, math.min(1.4 * t, 1)).X + cos(a) * r, 58 + 0.75 * sin(a) * r, z), CFrame.Angles(7 * s + i, 5 * s, i), 2 * math.min(12 * (1 - t), 1))
				end
			end
		end, {
			{ 0, "MonsterRoar", { Volume = 0.9, Pitch = 0.85, For = real, FadeOut = 0.8 } }, { 0, "HitBoom", { Volume = 0.9 } }, { 0, "WhooshBig", { Volume = 0.9 } }, { 0.4 * real, "WhooshFast", { Volume = 0.8, Pitch = 1.1 } }, { 0.75 * real, "WhooshFast", { Volume = 0.7, Pitch = 0.95 } }, { 0.03, { 1.7, real } }, { 0.02, function()
				x.shed(8)
			end }, { HITS, function()
				K.shatter(1, me.P + V(0, 1, -3), V(0, 8, 40))
				x.sfx("CloudShatter", { Volume = 0.7 })
			end }, { 0.35, function()
				if good then
					K.sweat(6)
				else
					x.pose("tumble", 0.15)
				end
			end }, { 0.7, function()
				if good then -- one beat of his wings against it
					x.wings("fly")
					x.sfx("WingFlapBig", { Volume = 0.9 })
					x.sfx("LaunchWhoosh", { Volume = 0.6 })
					B.Star(me.P + V(0, 0, 4), 13, 0.2)
				else
					x.pose("hugClose", 0.12)
					x.sfx("CloudHit", { Volume = 0.6 })
				end
			end }, { 1.05, function()
				K.sweat(6)
			end }, { 1.42, function()
				if not good and not last then
					x.pose("flail", 0.1)
					x.sfx("CloudShatter", { Volume = 0.8 })
					x.shed(6)
					K.gust(me.P + V(-4, -1, 1), V(0, 0, 30), 30, 10, 4, 0.6)
				end
			end }, { math.min(BLOW, real - 0.02), function()
				if last then
					K.loose()
					K.struck()
					x.sfx("HitBoom", { Volume = 1.3 })
				end
			end },
		})
		K.more(storm(if last then { { 0.25, -70, 190, 7, 0.7, 0.45 } } else { { 0.4, -76, 190, 7, 0.75, 0.7 }, { 1.05, 84, 170, 7, 0.7, 0.65 } }))
	end
	-- the rest of it: a wall of cloud, he and the three of them in front, over the lens
	local function blown(real: number)
		local P = V(0, 62, 0)
		beat("blown", real, { Mm = { 24, 21 }, Hand = 1, Roll = { 8, -10 }, Cam = { P + V(-8, -7, 38), P + V(-9, -9, 33) }, Look = if calm then P else function(): Vector3
			return K.SP * (P + V(0, 5, -20)):Lerp(me.P, 0.5)
		end, Grade = HUE }, function()
			S.Layout("arena", 0)
			S.Puffs0()
			K.loose()
			K.struck()
			K.light(0)
			S.Streaks(1.6)
			face({ mouth = 1, eyes = 0.8 })
		end, function(s, u, dt)
			mouth(V(0, 58, -170), rad(12))
			me.P = P + V(2 * s, 6 * sin(PI * u) - 12 * s * s, -14 + 46 * s)
			me.R = CFrame.Angles(-10 * s, 0.6, 6 * s)
			tumble(me.P + V(-3, 3, -14), s, 9 + 12 * s)
			for i = 1, S.Wads do -- the wall behind them
				local a = i * 2.4
				local r = 60 * math.sqrt(K.rnd(i))
				S.Wad(i, CFrame.new(P + V(cos(a) * r, 4 + 0.7 * sin(a) * r, -100 + 78 * s + 12 * K.rnd(i + 50))) * CFrame.Angles(6 * s + i, 4 * s, i), 12 + 13 * K.rnd(i + 20), if i % 3 == 0 then DEEP elseif i % 3 == 1 then STORM else PALE)
			end
		end, {
			{ 0, "HitBoom", { Volume = 1.3 } }, { 0.02, { 2.4, 0.7 } }, { 0.05, "WhooshBig", { Volume = 0.9 } }, { 0.3, "WhooshFast", { Volume = 0.6, Pitch = 1.1 } }, { 0.5, "WhooshBy", { Volume = 0.8 } }, { 0.8, "WhooshFast", { Volume = 0.6, Pitch = 0.9 } },
		})
		K.more(storm({ { 0, -70, -330, 7, 1, 0.7 } }))
	end

	-- 3 ==========================================================================================================================
	-- enough: his fists, his shoulders; then he is off, past the lens
	local function charge(real: number)
		local GO = 0.68 * real
		beat("charge", real, { Mm = { 44, 28 }, Hand = 0.5, Ease = "In", Cam = { V(4.5, 58.5, -9.5), V(5.5, 57.5, -13) }, Look = function(): Vector3
			return K.SP * (V(0.3, 61, 0):Lerp(me.P, if me.P.Z < -1 then 0.7 else 0))
		end, Grade = HUE }, function()
			arena(0)
			x.pose(FallPoses.horror, 0.02)
			x.wings("hover")
			x.gaze(nil)
			F.Flail = 0.05
			K.hidePets()
			K.away()
			K.lamp.CFrame = K.SP * CFrame.new(3, 58, -8)
			K.light(0.3)
			for i, q in { { -110, 60, 90, 110 }, { 120, 80, 130, 130 }, { -30, 120, 190, 130 } } do
				S.Puff(i, CFrame.new(q[1], q[2], q[3]) * CFrame.Angles(0, i, 0), q[4], PALE)
			end
		end, function(s, u, dt)
			local go = math.max(s - GO, 0)
			local crouch = smooth((s - GO + 0.3) / 0.3)
			monster(V(0, -44, -420), PI, BIG)
			me.P = V(0, 60 + 0.4 * sin(5 * s) - 1.2 * crouch * (1 - clamp(go / 0.1, 0, 1)), 2 * crouch - 30 * go - 380 * go * go)
			me.R = lean(8 * smooth(s / 0.5) - 14 * crouch + 90 * out3(go / 0.12))
		end, {
			{ 0.05, "Hush", { For = GO, To = 0.3 } }, { GO, "CueChase" }, { 0.12, function()
				x.pose(FallPoses.clench, 0.35, smooth)
			end }, { 0.1, "BreathIn", { Volume = 0.7 } }, { 0.2, "ClothRush", { Volume = 0.4 } }, { GO - 0.32, function()
				x.wings("flare")
			end }, { GO - 0.3, "WingUnfurl", { Volume = 0.8 } }, { GO, "LaunchThump", { Volume = 0.9 } }, { GO, "LaunchWhoosh", { Volume = 0.9 } }, { GO, "WingSlam", { Volume = 0.8 } }, { GO + 0.2, "WhooshFast", { Volume = 0.7, Pitch = 1.2 } }, { GO, { 1.6, 0.4 } }, { GO, function()
				x.pose(FallPoses.punch, 0.08, out3)
				x.wings("ride")
				B.Star(V(0, 60, 5), 20, 0.2)
				for i = 1, 14 do -- the air breaks where he was
					local a = 2 * PI * i / 14
					B.Add("Lump", { v = V(3 * cos(a), 60 + 3 * sin(a), 6), vel = V(52 * cos(a), 52 * sin(a), 14), drag = 2.4, size = { 0.6, 2.2, 0.1 }, life = 0.6, tone = K.CLOUD, spin = 0.5 })
				end
			end },
		})
		K.more(storm({ { 0.4, -46, 190, 6, 0.8, 0.7 }, { GO, 40, 170, 6, 0.8, 0.7 } })) -- behind his back, on his shoulders
	end
	-- its palm comes up before him like a wall. `MID` = the palm's middle, where the hole will be
	local MID, KW = V(0, 66, -150), 11
	local WALL = MID + V(0, 2.2 * KW, 2.6 * KW) -- its hollow, for palm()
	local SKIN = MID.Z + 2.5 * KW -- the palm's face
	local function wall(real: number)
		beat("wall", real, { Mm = { 23, 27 }, Hand = 0.8, Roll = { 5, -4 }, Cam = { rel(8, 1, 19), rel(5.5, -3, 14) }, Look = { V(0, 72, -170), V(0, 70, -150) }, Grade = HUE }, function()
			arena(0)
			S.Streaks(1.3)
			face({ mouth = 0.4, eyes = 0.8, fists = 0.3, clench = 0, look = Vector2.new(0, -0.5) })
			x.pose(FallPoses.punch, 0.03)
			x.wings("ride")
			K.light(0.4)
			F.Flail = 0.04
			K.hidePets()
			K.noHand(1)
		end, function(s, u, dt)
			monster(V(0, -44, -390), PI, BIG)
			local up = out3(s / (0.75 * real))
			palm(2, WALL + V(0, -170 * (1 - up), 0), V(0, 0, 1), KW, 0.06, 0, 0.55 * up)
			K.spray(1, 14, V(0, 6, WALL.Z), s, 6)
			me.P = V(3 * sin(4 * s), 62 + 4 * u, 10 - 100 * u)
			me.R = lean(80, -2 * PI * smooth((s - 0.1) / (0.8 * real)))
			K.lamp.CFrame = K.SP * CFrame.new(me.P + V(3, 3, 3))
		end, {
			{ 0, "DiveWhoosh", { Volume = 0.8 } }, { 0, "WhooshBig", { Volume = 0.9, Pitch = 0.7 } }, { 0.15, "RockDebris", { Volume = 0.5 } }, { 0.1, { 1, 0.6 } }, { 0.3, "RiserShort", { Volume = 0.6, Land = real - 0.3 + 0.5 } }, { 0.4, "WhooshFast", { Volume = 0.7, Pitch = 1.1 } }, { 0.7 * real, "WhooshFast", { Volume = 0.6, Pitch = 1.25 } }, { 0.5, K.petCry(2, 0.4, 1.1) },
		})
		K.more(storm(if quick then { { 0.35, -130, -380, 7, 0.75, 0.7 } } else { { 0.3, -130, -380, 7, 0.75, 0.7 }, { 0.8, 150, -400, 7, 0.7, 0.65 } }))
	end
	-- the last few studs, slow: his fist, the wall; the ring
	local function windup(real: number, ring: number)
		beat("ring", real, { Press = true, Pace = 3.4, Mm = { 25, 29 }, Hand = 0.25, Ease = "InOut", Cam = { V(12, MID.Y - 2.5, SKIN + 7), V(10, MID.Y - 2.5, SKIN + 4.5) }, Look = { V(0, MID.Y + 1, SKIN + 8.5), V(0, MID.Y + 0.6, SKIN + 4) }, Grade = HUE }, function()
			S.Light("still", 0)
			S.Streaks(0)
			S.Wads0()
			x.pose(FallPoses.windup, 0.25)
			x.wings("ride")
			K.light(0.5)
			K.hidePets()
		end, function(s, u, dt)
			K.show(A.model, false)
			palm(2, WALL, V(0, 0, 1), KW, 0.06 + 0.1 * u, 0, 0.55)
			me.P = V(0, MID.Y, SKIN + 14 - 6 * u)
			me.R = lean(66, rad(-16) * (1 - u))
			K.lamp.CFrame = K.SP * CFrame.new(me.P + V(4, 2, -5))
			answer(s, real / 3.4)
		end, {
			{ 0.02, askFor(ring, 0.68, 0.47) }, { 0, "Hush", { For = real / 3.4, To = 0.25 } }, { 0.04, "Heartbeat", { Volume = 0.8 } }, { 0.22, "Heartbeat", { Volume = 0.9 } }, { 0.4, "Heartbeat", { Volume = 1 } },
		})
	end
	-- from behind the hand. Pressed: it bursts and he is through. Not pressed: it shuts round him, and he breaks out of its side
	local function through(real: number, last: boolean)
		local OUT = 0.5 -- not pressed: when he gets out
		local BACK = MID.Z - 2.6 * KW
		local LIGHT = { hot = { K.glow(look.bolt), K.glow(look.rift) }, glow = 1 }
		local function crack(k: number) -- he strikes from inside: light between its fingers
			if good then
				return
			end
			x.sfx("Whack", { Volume = 0.5 + 0.2 * k, Pitch = 0.9 })
			x.shake(0.8 * k, 0.2)
			B.Star(V(({ 14, -16 })[k], MID.Y + 32, MID.Z - 4), 16 + 6 * k, 0.16)
			for i = 1, 12 do
				local a = PI * i / 12
				B.Add("Bit", { v = V(26 * cos(a), MID.Y + 24 + 12 * sin(a), MID.Z), vel = V(50 * cos(a), 46 * sin(a), -34), drag = 1.5, fall = 20, size = { 3, 2, 0.1 }, life = 0.45, tone = LIGHT, spin = 1 })
			end
		end
		beat("through", real, { Mm = { 24, 27 }, Hand = 0.9, Roll = { -4, 4 }, Cam = { V(24, MID.Y - 14, BACK - 62), V(15, MID.Y - 9, BACK - 74) }, Look = function(): Vector3
			return K.SP * (MID:Lerp(me.P, if good or me.P.Z < MID.Z then 0.6 else 0.2))
		end, Grade = HUE }, function()
			good = K.won()
			S.Light("storm", 0)
			S.Wads0()
			K.light(0.5)
			K.away()
			x.pose(FallPoses.punch, 0.03)
			F.Flail = 0
			for i, q in { { -110, 60, 60, 110 }, { 120, 80, 100, 130 }, { 20, 150, 160, 130 } } do
				S.Puff(i, CFrame.new(q[1], q[2], q[3]) * CFrame.Angles(0, i, 0), q[4], PALE)
			end
		end, function(s, u, dt)
			K.show(A.model, false)
			local hurt = out3((s - 0.05) / 0.5)
			if good then
				palm(2, WALL + V(0, 0, -7 * out3(s / 0.08) + 22 * hurt), V(0, 0, 1), KW, 0.1 + 0.25 * hurt, 0.2 * hurt, 0.6 + 0.4 * hurt, if s > 0.05 then math.max(1 - 0.7 * s, 0.3) else 0, CFrame.Angles(0, 0, 0.14 * sin(14 * s) * exp(-3 * s)))
				me.P = V(4 * s, MID.Y - 1 - 5 * s, SKIN + 6 - 420 * math.min(s, 0.2) - 27 * out3((s - 0.2) / 0.8))
				me.R = lean(80 - 74 * smooth((s - 0.4) / 0.4), -4 * PI * out3(s / 0.7))
			else
				local shut = smooth(s / 0.2)
				local e = math.max(s - OUT, 0)
				local beatIn = math.max(sin((s - 0.12) * 2 * PI / 0.19), 0) * (if s < OUT then 1 else 0)
				palm(2, WALL + V(1.4 * sin(40 * s), 1.4 * sin(33 * s), 0) * (if e > 0 then exp(-6 * e) else 1), V(0, 0, 1), KW * (1 + 0.05 * beatIn), 0.1 + 0.7 * shut - 0.45 * out3(e / 0.3), shut * (1 - out3(e / 0.3)), 0.5 * (1 - shut) + 0.8 * out3(e / 0.3))
				me.P = if e <= 0 then WALL + V(0, 0, 8) else V(30, MID.Y + 14, MID.Z + 6):Lerp(V(25, MID.Y - 3, BACK - 36), out3(e / 0.55)) + V(0, 9 * sin(PI * clamp(e / 0.55, 0, 1)) - 4 * e, 0)
				me.R = CFrame.Angles(0, -0.5, 0) * lean(50 - 44 * smooth(e / 0.5), 4 * PI * out3(e / 0.55))
			end
			K.lamp.CFrame = K.SP * CFrame.new(me.P + V(3, 3, -6))
			local e = s - (if good then 0.05 else OUT)
			if e > 0 then -- the hand was full of what this storm throws: out with it, past the lens
				for i = 1, 9 do
					local a = i * 2.4 + 0.6
					local wide = 26 + 24 * K.rnd(i + 5)
					local from = if good then MID + V(6 * cos(a), 6 * sin(a), -32) else V(30 + 4 * cos(a), MID.Y + 14 + 4 * sin(a), MID.Z - 30)
					K.throw(i, from + V(cos(a) * wide * e, (sin(a) * wide + 18) * e - 22 * e * e, -(44 + 70 * K.rnd(i + 30)) * e), CFrame.Angles(5 * e + i, 4 * e, i), 1.5)
				end
			end
			if last then -- the three it held are off with the blow
				tumble(MID + V(-24, -6 - 14 * s - 20 * s * s, -44 - 12 * s), s, 12 + 5 * s)
			end
		end, {
			{ 0, "WhooshFast", { Volume = 0.8 } }, { OUT + 0.02, "WhooshFast", { Volume = 0.7, Pitch = 1.15 } }, { 0.05, function()
				if good then
					x.sfx("HitBoom", { Volume = 1 })
					x.sfx("HitBraam", { Volume = 0.7, Pitch = 1.1, For = 1.4, FadeOut = 1 })
					x.sfx("CloudShatter", { Volume = 0.9 })
					x.hitstop(0.06)
					x.shake(2.6, 0.6)
					S.Shock(0.06)
					K.strike(1)
					B.Star(V(0, MID.Y, BACK + 6), 44, 0.18)
					-- what was its palm
					for i = 1, 26 do
						local a = i * 2.4
						local r = 4 + 12 * K.rnd(i)
						B.Add(if i % 3 == 0 then "Lump" else "Boom", { v = MID + V(cos(a) * r, sin(a) * r, -20), vel = V(cos(a) * span(i, 34, 74), sin(a) * span(i + 9, 34, 74) + 10, -span(i + 4, 20, 70)), drag = 1.3, fall = 34, spin = 0.8, size = { 3, span(i + 2, 2.4, 5), 0.1 }, grow = 0.12, life = span(i + 7, 0.9, 1.6), tone = PALM })
					end
				else
					x.sfx("Whack", { Volume = 0.8, Pitch = 0.8 })
					x.sfx("HitSub", { Volume = 0.9 })
					x.shake(1.6, 0.4)
				end
			end }, { 0.15, function()
				crack(1)
			end }, { 0.34, function()
				crack(2)
			end }, { 0.4, function()
				if good then
					x.pose(FallPoses.burst, 0.2, out3)
					x.wings("flare")
				end
			end }, { OUT, function()
				if not good then
					x.sfx("HitBoom", { Volume = 0.9 })
					x.sfx("CloudShatter", { Volume = 0.8 })
					x.shake(2, 0.5)
					x.pose(FallPoses.burst, 0.12, out3)
					x.wings("flare")
					K.strike(0.7)
					B.Star(V(32, MID.Y + 14, MID.Z), 34, 0.22)
					K.gust(V(30, MID.Y + 12, MID.Z), V(16, 10, -30), 50, 16, 6, 0.8)
				end
			end },
		})
		if not last then
			K.more(storm({ { 0.95, 84, 110, 7, 0.65, 0.65 } }))
		end
		if last then -- quick: the storm's last word in the same shot
			K.more({ { real - 0.34, function()
				K.loose()
				S.Bolt(me.P + V(24, 300, -30), me.P, 2.4)
				K.struck()
				x.sfx("HitThunder1", { Volume = 1 })
				x.shake(2.6, 0.5)
			end } })
		end
	end
	-- the giant holds up his hurt hand, the other one opens, and the three clouds fall out of it to the player
	local function reel(real: number)
		beat("reel", real, { Mm = { 24, 26 }, Hand = 0.7, Cam = { V(9, 57, 27), V(6, 58, 23) }, Look = { V(4, 80, -160), V(0, 72, -140) }, Grade = HUE }, function()
			arena(0)
			K.loose()
			face({ mouth = 1, eyes = 1, fists = 0, clench = 0, look = Vector2.new(-0.8, -0.2) })
			K.light(0)
			x.wings("hover")
			x.pose(FallPoses.clench, 0.05)
			F.Flail = 0.1
		end, function(s, u, dt)
			local back = out3(s / 0.6)
			monster(V(0, -50, -300 - 40 * back), PI + 0.16 * sin(7 * s) * exp(-2 * s), BIG, rad(-10) * back)
			palm(2, V(70, 86 + 9 * sin(9 * s), -190), V(-0.35, 0, 1).Unit, 8, 0.35 + 0.1 * sin(17 * s), 0.2, 0.6, if good then 0.5 else 0, CFrame.Angles(0, 0, 0.3 + 0.12 * sin(19 * s)))
			local open = out3((s - 0.2) / 0.3)
			palm(1, V(-58, 92, -150), V(0.2, 0, 1).Unit, 6, 0.7 - 0.6 * open, 1 - open, open, 0, CFrame.Angles(0, 0, -0.5 * out3((s - 0.2) / 0.4)))
			local d = math.max(s - 0.28, 0)
			for i = 1, n do
				local w = smooth((d - 0.07 * i) / 0.85)
				local v = V(-58, 92, -140):Lerp(V(({ -8, 9, 1 })[i], ({ 60, 62, 69 })[i], ({ -9, -12, -10 })[i]), w) + V(0, 26 * sin(PI * w), 0)
				cloud(i, v, CFrame.Angles(3 * d + i, 2 * d, d))
				if w > 0.02 and w < 0.9 and not calm then
					B.Add("Lump", { v = v, vel = V(0, 6, 0), drag = 1, size = { 2.2, 1.6, 0.1 }, life = 0.5, tone = K.CLOUD, spin = 0.5 })
				end
			end
			me.P = V(-1.5, 54 + 0.6 * sin(4 * s), 5)
			me.R = lean(10)
		end, {
			{ 0, "MonsterRoar", { Volume = 1, Pitch = 1.2, For = real, FadeOut = 0.8 } }, { 0.02, { 1.6, 0.8 } }, { 0.28, "CloudHit", { Volume = 0.7 } }, { 0.3, "WhooshFast", { Volume = 0.6, Pitch = 0.9 } }, { 0.4, K.petCry(1, 0.4, 1.3) }, { 0.55, function()
				x.pose("reachOut", 0.25, smooth)
			end },
		})
		K.more(storm({ { 0.05, 230, -520, 8, 0.7, 0.7 }, { 0.7, -190, -480, 8, 0.6, 0.65 } }))
	end
	-- he has done it: a fist to the sky, he holds out his arms for them; then the storm's last word
	local function bolt(real: number)
		local HIT = real - 0.66
		local P = V(0, 62, 0)
		beat("bolt", real, { Mm = { 34, 25 }, Hand = 0.6, Ease = "In", Cam = { P + V(-6, -2.5, -14), P + V(-9, -5, -22) }, Look = function(): Vector3
			return K.SP * (P + V(0.4, 1.4, 0)):Lerp(me.P, 0.8)
		end, Grade = HUE }, function()
			S.Layout("arena", 260) -- the lens looks back the other way: walls there too
			K.away()
			S.Streaks(0)
			x.pose("fistPump", 0.1, out3)
			x.wings("hover")
			F.Flail = 0.05
			K.light(0.2)
			K.lamp.CFrame = K.SP * CFrame.new(P + V(-4, 6, -8))
		end, function(s, u, dt)
			K.show(A.model, false)
			local d = math.max(s - HIT, 0)
			me.P = P + V(0, 0.9 * math.abs(sin(7 * math.min(s, 0.6))) - 6 * d - 34 * d * d, 0) + V(-2, 0, 22) * d
			me.R = lean(4) * CFrame.Angles(2.4 * d, 0, 2 * d)
			if d <= 0 then
				local w = smooth(s / HIT)
				for i = 1, n do
					cloud(i, P + V(({ -11, 8.5, 0 })[i], ({ 13, 16, 24 })[i] - ({ 12, 15, 13 })[i] * w, ({ 3, 1, 8 })[i]), CFrame.Angles(0.4 * sin(2 * s + i), 0.6 * s, 0.3 * sin(3 * s)))
				end
			else
				tumble(me.P + V(0, 4, 3), d, 10 + 14 * d)
			end
		end, {
			{ 0, "CueHero", { Volume = 0.7 } }, { 0.05, "PetJoy", { Volume = 0.5 } }, { 0.42 * HIT, function()
				x.pose("openArms", 0.2, smooth)
				x.gaze(rel(6, 6, -4))
			end }, { HIT - 0.28, function()
				x.gaze(rel(0, 40, 6))
				x.pose("startled", 0.1, out3)
				S.Light("giant", 0.12)
			end }, { HIT - 0.28, "CloudCrackle", { Volume = 0.8 } }, { HIT, "HitThunder1", { Volume = 1 } }, { HIT, "HitBoom", { Volume = 1 } }, { HIT, { 3, 0.6 } }, { HIT, function()
				S.Bolt(P + V(20, 260, 40), P, 3.4)
				S.Bolt(P + V(-50, 300, 90), P + V(-30, -60, 80), 6)
				x.gaze(nil)
				K.struck()
				K.gust(P, V(0, -10, 10), 40, 10, 4, 0.6)
				S.Light("storm", 0.2)
			end }, { HIT + 0.25, "WhooshFast", { Volume = 0.7, Pitch = 0.9 } },
		})
	end

	-- the order: a ring nobody pressed is off the screen 0.56 s after its beat, before the cut -------------------------------------------
	if fight == FIST then
		if quick then
			onFist(0.8, "cling", true)
			handOver(1.28, 0.64)
			swat(1.25, "swat")
		else
			dive(2.4)
			onFist(1.4, "cling", true)
			handOver(1.9, 1.27)
			free(2)
			swat(1.3, "swat")
		end
	elseif fight == BREATH then
		if quick then
			suck(0.85, "suck")
			breathHeld(1.28, 0.64)
			breath(1.2, true)
		else
			fingers(1.3)
			clap(1.4)
			suck(1.4, "suck")
			breathHeld(1.9, 1.27)
			breath(1.9, false)
			blown(1.1)
		end
	else
		if quick then
			wall(0.8)
			windup(1.28, 0.64)
			through(1.25, true)
		else
			charge(1.4)
			wall(1.3)
			windup(1.9, 1.27)
			through(1.5, false)
			reel(1.3)
			bolt(1.6)
		end
	end
end

return M
