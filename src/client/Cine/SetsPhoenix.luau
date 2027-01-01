--!nocheck
-- Cine/SetsPhoenix (2026-12-23; recut 2026-12-28 after the Sandglass film, docs/WING_FILM_TEMPLATE.md): "The hatching". One place, a hall of blue ice.
-- He slides out of a tunnel on his seat, walks up to an egg as large as a house, and lays his warm hand on it. Behind the ice an eye opens and looks at
-- him, and a warm light goes on in the egg. It bursts: the grown phoenix stands up out of it with wide wings and cries. Its feathers of ice come onto
-- his back.
local Lighting = game:GetService("Lighting")
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Shine = require(Flight:WaitForChild("Shine"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local WingStage = require(script.Parent:WaitForChild("WingStage"))

local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local rgb = Color3.fromRGB
local UP = Vector3.yAxis
local SNOW, ICE, DEEP, COLD, WARM, TIP, DAWN = rgb(236, 246, 255), rgb(170, 222, 255), rgb(70, 124, 226), rgb(30, 90, 220), rgb(255, 196, 84), rgb(255, 132, 30), rgb(255, 214, 160) -- TIP is the warm one for what glows: Neon makes it yellower

WingStage.Poses({
	-- on his seat over the ice, his arms in the air
	phxSlide = { RootDrop = 1, Root = { 20 }, Waist = { -16 }, Neck = { 6 }, LArm = { 148, 0, -34 }, RArm = { 138, 0, 38 }, LElbow = { 12 }, RElbow = { 16 }, LLeg = { 108, 0, -18 }, RLeg = { 98, 0, 20 }, LKnee = { -12 }, RKnee = { -20 } },
	-- it is cold: his arms round himself, his head up at the egg
	phxColdA = { Waist = { -8, 6 }, Neck = { 14, -4 }, LArm = { 50, -10, 48 }, RArm = { 42, 10, -50 }, LElbow = { 92 }, RElbow = { 84 }, LLeg = { 32, 0, 2 }, RLeg = { -20, 0, -2 }, LKnee = { -18 }, RKnee = { -28 } },
	phxColdB = { Waist = { -8, -6 }, Neck = { 14, 4 }, LArm = { 42, -10, 50 }, RArm = { 50, 10, -48 }, LElbow = { 84 }, RElbow = { 92 }, LLeg = { -20, 0, 2 }, RLeg = { 32, 0, -2 }, LKnee = { -28 }, RKnee = { -18 } },
	-- beside the pane, his left hand flat on it; and he looks round into the eye
	phxHand = { Waist = { -2, 6, 4 }, Neck = { 8, 14 }, LArm = { 10, 0, -128 }, RArm = { 6, 0, 16 }, LElbow = { 4 }, RElbow = { 18 }, LLeg = { 4, 0, -10 }, RLeg = { -4, 0, 8 }, LKnee = { -8 }, RKnee = { -6 } },
	phxSeen = { Waist = { 6, 10, 3 }, Neck = { 18, 22 }, LArm = { 12, 0, -126 }, RArm = { -14, 0, 52 }, LElbow = { 8 }, RElbow = { 24 }, LLeg = { 6, 0, -12 }, RLeg = { -10, 0, 10 }, LKnee = { -12 }, RKnee = { -8 } },
	-- the wind of its wings at his back
	phxWind = { RootDrop = 0.12, Root = { -10 }, Waist = { -8 }, Neck = { 24 }, LArm = { -24, 0, -66 }, RArm = { -24, 0, 66 }, LElbow = { 20 }, RElbow = { 20 }, LLeg = { 44, 0, -14 }, RLeg = { -10, 0, 14 }, LKnee = { -46 }, RKnee = { -18 } },
})

-- set space: the egg stands in its nest in the middle of the hall, the tunnel comes out of the wall at +Z
local EGG, SIZE = V(0, 4, 0), 1.45
local EYE = CF(EGG + V(0, 8.4, 7.45) * SIZE) * ANG(0, rad(155), 0) -- behind the pane; it looks at him
local PANE = V(0, 8.5, 9.78) -- the middle of the front of the ice before it, in the egg's own studs; he can reach 2.5 of them round it
local BIRD, TALL = CF(-3.5, 20, -14) * ANG(0, math.pi, 0), 1.5
local SPREAD = 1.6 -- its wings; their joints lie at 3, 0 and 22, 11 (tools/art/wing_sets_phoenix.py)
local NECK, HEAD = { 4.6, 4.2, 3.6, 0.6 }, 1.35 -- studs from joint to joint, short and strong; how much larger its head is than its body
local SHUT, LOW, LOOK = { -10, -30, -50, -40, -20 }, { 8, -8, -30, -38, -22 }, { 20, -10, -34, -33, -7 } -- its neck joint by joint: folded in the egg; over him; into the lens
-- the glaciers round the hall are section 8's own: degrees from the nest's back, distance, size (their feet are deep in the floor). None stands behind the nest: the
-- egg has the sky at its back. The last three stand behind him
local ICES = { { 56, 144, 0.66 }, { -56, 144, 0.66 }, { 120, 142, 0.66 }, { -120, 142, 0.66 }, { 180, 168, 0.72 } }
local AIR = Sets.Section(8, { ClockTime = 14, Brightness = 2 }) -- its light, the sun behind the lens: the ice before us is lit

-- an eye looks along the -Z of cf; its lid: 0 shut, 158 wide open
local function eye(k, cf, s, lid)
	WingStage.Put(k[""], cf, s)
	WingStage.Put(k.GlowSpark, cf, s)
	WingStage.Put(k.Lid, cf * ANG(rad(lid), 0, 0), s)
end

local function build(w)
	local S = { bits = {}, behind = {} }
	w.Prop("PhoenixCave", CF())
	w.Prop("PhoenixNest", CF())
	for i, c in ICES do
		local at = V(c[2] * math.sin(rad(c[1])), 143.7 * c[3] - 52, -c[2] * math.cos(rad(c[1])))
		local ice = w.Prop("GlacierRing", CFrame.lookAt(at, V(0, at.Y, 0)), c[3])
		if i > 2 then
			table.insert(S.behind, ice)
		end
	end
	S.egg, S.eye, S.bird = WingStage.Kit(w, "PhoenixEgg"), WingStage.Kit(w, "PhoenixEye"), WingStage.Kit(w, "PhoenixBird")
	S.eyes, S.wings = { WingStage.Kit(w, "PhoenixEye"), WingStage.Kit(w, "PhoenixEye") }, WingStage.Kit(w, "PhoenixWings")
	S.big = { S.bird.box[1], S.wings.box[1], S.eyes[1].box[1], S.eyes[2].box[1] }
	for _, k in { S.bird, S.wings } do
		for _, e in k.all do
			if e ~= k.Head and e ~= k.Jaw then
				e.p.Color = if e.p.Name:find("Glow") then TIP elseif k == S.bird then rgb(182, 218, 255) else rgb(214, 232, 255) -- colder than it was painted
			end
		end
	end
	-- the pane, clear enough to see the eye dimly behind it; what it mirrors; the light of the cracks, which come later; and what his warm hand melts
	for name, clear in { Ice = 0.64, IceShine = 0.5 } do
		S.egg[name].p.Transparency = clear
	end
	S.egg.Ice.p.Reflectance = 0.06
	S.egg.GlowPrint.p.Color = rgb(226, 146, 62)
	S.behindCracks = {}
	for i, q in { { 66, 4.4 }, { 24, 4.2 }, { 104, 2.8 }, { -16, 3.4 } } do -- the longest ones: their way in degrees, how far
		local b = w.Flow({ From = Vector3.zero, To = V(1, 0, 0), W0 = 1.5, W1 = 0.4, Speed = 0, Tile = 60, Tex = TX.beamSoft })
		b.Color, b.Enabled = ColorSequence.new(WARM), false
		S.behindCracks[i] = { b = b, way = V(math.cos(rad(q[1])), math.sin(rad(q[1])), 0) * q[2] }
	end
	S.print = Shine.Halo(S.egg.GlowPrint.p, { Color = rgb(255, 146, 50), Size = 6, Alpha = 1 })
	S.print.Show(0)
	-- where the pieces of the shell fall: on both sides of his way, half sunk in the snow
	local rng = Random.new(5)
	for i, e in S.egg.all do
		if e ~= S.egg.Cup and e ~= S.egg.GlowCore and e ~= S.egg.GlowPrint and not e.p.Name:find("GlowCrack", 1, true) then
			local flat = V(e.pos.X, 0, e.pos.Z)
			e.out = if flat.Magnitude > 1 then flat.Unit else UP
			local a = math.atan2(e.out.X, e.out.Z)
			if math.abs(a) < 0.8 then
				a = (if i % 2 == 0 then 1 else -1) * rng:NextNumber(0.8, 1.15)
			end
			e.fall = V(math.sin(a), 0, math.cos(a)) * rng:NextNumber(42, 60) + V(0, 2, 0)
			e.turn, e.high = V(rng:NextNumber(-4, 4), rng:NextNumber(-3, 3), rng:NextNumber(-4, 4)), rng:NextNumber(16, 34)
			table.insert(S.bits, e)
		end
	end
	for _, name in { "Ice", "IceShine" } do -- the pane stays in its frame
		local e, frame = S.egg[name], S.egg.Window
		e.mid, e.out, e.fall, e.turn, e.high = frame.pos, frame.out, frame.fall, frame.turn, frame.high
	end
	-- the morning falls in between the glaciers, and snow with it
	local ray = TX.godray or TX.beamSoft
	for _, o in { { V(9, 174, -12), V(0, 3, 3), 60, 52, 0.62, DAWN }, { V(-2, 174, -6), V(2, 3, 0), 34, 30, 0.7, DAWN }, { V(-14, 170, -10), V(-34, 2, -26), 40, 46, 0.76, ICE } } do
		w.Flow({ From = o[1], To = o[2], W0 = o[3], W1 = o[4], Tex = ray, Speed = 0.02, Tile = 176, Alpha = o[5], Fade = 0.92 }).Color = ColorSequence.new(o[6])
	end
	w.Emitter(CF(0, 60, 20), V(80, 90, 90), { tex = TX.snow, rate = 26, life = NumberRange.new(5, 8), size = FXKit.seq({ 0.3 }, 0.1), alpha = FXKit.fade(0.05, 0.15, 0.8), color = ColorSequence.new(SNOW), light = 0.7,
		speed = NumberRange.new(0.4, 1.4), accel = V(0, -1, 0), spin = NumberRange.new(-40, 40) })
	S.glow = w.Light(48)
	S.glow.Color = WARM
	return S
end

local function egg(w, T)
	local K, S = w.K, w.Set
	local k = S.egg
	local warm, t = smooth(span(T, K.grab, K.answer - 0.1)), T - K.answer
	local quake = if t > 0 then 0 else rad(1.4) * span(T, K.grab + 0.25, K.answer) ^ 2
	local at = w.Space * CF(EGG) * ANG(quake * math.sin(T * 43), 0, quake * math.sin(T * 37 + 1))
	k.GlowCore.p.Color = COLD:Lerp(TIP, warm)
	k.GlowCore.p.Transparency = if t > 0 then 1 else 0
	WingStage.Put(k.Cup, at, SIZE)
	WingStage.Put(k.GlowCore, at, SIZE)
	local gap = 1.8 * span(T, K.grab + 0.2, K.answer) ^ 2 -- the light shows between the blocks
	for _, e in S.bits do
		if t < 0 then
			WingStage.Put(e, at * CF(e.out * gap + UP * (gap * 0.4)), SIZE)
		else -- out, up, over, and into the snow
			local u = math.clamp(t / 0.95, 0, 1)
			local mid = e.mid or e.pos
			local from = EGG + mid * SIZE
			local p, r = from:Lerp(e.fall, 1 - (1 - u) ^ 1.25) + V(0, 4 * e.high * u * (1 - u), 0), e.turn * u
			WingStage.Put(e, w.Space * CF(p) * ANG(r.X, r.Y, r.Z) * CF(-mid * SIZE), SIZE)
		end
	end
	-- his hand on the pane: the ice melts under it and glows, further and further
	local melt = if t > 0 then 0 else 0.35 * smooth(span(T, K.touch - 0.1, K.touch + 0.5)) + 0.65 * smooth(span(T, K.grab - 0.1, K.answer))
	S.print.Show(melt)
	k.GlowPrint.p.Transparency = if melt > 0 then 0 else 1
	local run = if t > 0 then 0 else span(T, K.grab + 0.2, K.answer - 0.12) -- the cracks run out from his hand
	for i = 1, 5 do
		local e = k["GlowCrack" .. i]
		e.p.Transparency, e.p.Color = if run * 5 > i - 1 then 0 else 1, rgb(236, 210, 170)
	end
	for _, q in S.behindCracks do
		q.b.Enabled = run > 0
	end
	if melt > 0 then
		local hand = w.Me.Model:FindFirstChild("LeftHand") or w.Me.Model:FindFirstChild("Left Arm")
		local p = if hand then at:PointToObjectSpace(hand.CFrame * V(0, if hand.Name == "LeftHand" then 0 else -0.8, 0)) / SIZE - PANE else V(-1.75, -1.5, 0)
		p = V(p.X, p.Y, 0)
		if p.Magnitude > 2.5 then
			p = p.Unit * 2.5
		end
		WingStage.Put(k.GlowPrint, at * CF((PANE + p) * SIZE), SIZE * (0.28 + 0.44 * melt)) -- hot in the middle, and a wide glow round it
		S.print.Size(4 + 5 * melt)
		for i = 1, 5 do
			WingStage.Put(k["GlowCrack" .. i], at * CF((PANE + p - V(0, 0, 0.06)) * SIZE), SIZE)
		end
		for _, q in S.behindCracks do
			local from = EGG + (PANE + p - V(0, 0, 0.5)) * SIZE
			q.b.Attachment0.Position, q.b.Attachment1.Position = from, from + q.way * SIZE * math.max(run, 0.05)
			q.b.Transparency = NumberSequence.new(0.25, 0.9)
		end
	end
	w.Show(S.eye.box, t < 0)
	eye(S.eye, at * CF(-EGG) * EYE, 1.5 * SIZE, 18 + 82 * smooth(span(T, K.grab - 0.2, K.grab + 0.1)))
	S.glow.Parent.CFrame = w.Space * CF(if t < 0 then V(-1, 15, 20) else V(-3, 16, 14))
	S.glow.Brightness = 0.6 * warm * (if t > 0 then 0.6 else 1)
end

-- it stands up out of its egg, larger and larger, its wings open; it cries, and then it looks at us
local function bird(w, T)
	local K, S = w.K, w.Set
	local k, wings, t = S.bird, S.wings, T - K.answer
	w.Show(S.big, t >= 0)
	if t < 0 then
		return
	end
	local u = 1 - (1 - math.clamp(t / 0.62, 0, 1)) ^ 2.4
	local open, call, us = smooth(span(t, 0.12, 0.72)), smooth(span(t, 0.5, 0.62)) * (1 - smooth(span(t, 1.05, 1.35))), smooth(span(T, K.up, K.hero))
	local s, beat, late = TALL * (0.62 + 0.38 * u), math.sin(T * 2.4), math.sin(T * 2.4 - 0.9)
	local at = w.Space * BIRD * CF(0, -13 * (1 - u) + 0.3 * beat, 0) * ANG(rad(34 - 24 * (1 - u)), 0, 0)
	WingStage.Put(k.Body, at, s)
	local function bend(i)
		return rad(SHUT[i] + (LOW[i] - SHUT[i]) * u + (LOOK[i] - LOW[i]) * us + (if i > 2 then 1.4 * late else 0) + (if i > 3 then 9 * call else 0))
	end
	local side, j = rad(-2.6 * us), at * CF(0, 1.6 * s, -11.6 * s)
	for i = 1, 3 do
		j *= ANG(bend(i), side, 0)
		WingStage.Put(k["Neck" .. i], j, s)
		j *= CF(0, 0, -NECK[i] * s)
	end
	local head, h = j * ANG(bend(4), side, 0) * CF(0, 0, -NECK[4] * s) * ANG(bend(5), side, 0), s * HEAD
	WingStage.Put(k.Head, head, h)
	WingStage.Put(k.Jaw, head * ANG(-rad(26 * call), 0, 0), h)
	local crest = head * ANG(rad(-24 + 24 * u + 10 * call), 0, 0)
	WingStage.Put(k.Crest, crest, h)
	WingStage.Put(k.GlowCrest, crest, h)
	for i, way in { -1, 1 } do -- its lids hang low: it is stern
		eye(S.eyes[i], head * CF(V(way * 2.18, 1.75, -4.5) * h) * ANG(0, -way * rad(52), 0), 1.18 * h, 96)
	end
	j = at * CF(0, s, 11 * s)
	for i, droop in { -4, -10, -12, -12 } do
		j *= ANG(rad(droop + beat), rad(1.5 * late * i), 0)
		WingStage.Put(k["Tail" .. i], j, s)
		if i > 2 then
			WingStage.Put(k["GlowTail" .. i], j, s)
		end
		j *= CF(0, 0, (if i == 1 then 14 else 18) * s)
	end
	-- its wings stand upright behind it, whatever its back does; before us it holds them lower, so that he is free of them
	local back = w.Space * CF(BIRD.Position - UP * (13 * (1 - u))) * BIRD.Rotation * ANG(rad(16), 0, 0) * CF(0, 9, -3)
	for n, way in { L = -1, R = 1 } do
		local arm, hand = CF(3 * way * SPREAD, 0, 0), CF(22 * way * SPREAD, 11 * SPREAD, 0)
		local inner = back * arm * ANG(0, 0, way * rad(-58 + 58 * open - 16 * us + 3 * beat)) * arm:Inverse()
		local outer = inner * hand * ANG(0, 0, way * rad(-76 + 76 * open - 8 * us + 4 * late)) * hand:Inverse() * CF(0, 0, 0.03 * way) -- (shut they lie one on the other, not in one plane)
		WingStage.Put(wings["In" .. n], inner, SPREAD)
		WingStage.Put(wings["Out" .. n], outer, SPREAD)
		WingStage.Put(wings["GlowOut" .. n], outer, SPREAD)
	end
end

return WingStage.New({
	Slot = "Phoenix", Tier = 8, Build = build,
	Light = AIR.Light, Haze = AIR.Haze, Cloud = AIR.Haze, Grade = AIR.Grade,
	Bed = "BedIce", Dust = SNOW,
	Arrive = function(u)
		return CF(-2, 0, 62 + 50 * (1 - u) ^ 1.7)
	end,
	Walk = { V(-2, 0, 62), V(-2, 0, 47) }, Touch = CF(-3.5, 9, 17.2) * ANG(0, rad(-108), 0), Floor = V(-2, 0, 42), Hang = V(4.5, 30, 48), Leap = 9,
	Pose = { arrive = "phxSlide", land = "phxSlide", walkA = "phxColdA", walkB = "phxColdB", reach = "phxHand", mine = "phxSeen" },
	Sound = { land = false, grab = "CrystalRing" },
	Grow = { From = { V(-34, 34, -2), V(24, 34, -2), V(-14, 26, 2), V(8, 26, 2) }, Colors = { ICE, SNOW, DEEP }, Tint = SNOW, Size = { 0.3, 0.9 },
		Swell = function(u)
			return 0.25 + 0.75 * smooth(u * 1.15)
		end },
	Shots = function(w, K, chest)
		return {
			arrive = { Cam = { V(7, 2.2, 56), V(5.4, 2.6, 50) }, Look = chest, Mm = { 24, 27 }, Soft = 0.12, Hand = 0.2 },
			cross = { Cam = { V(9, 11.5, 88), V(7, 9, 81) }, Look = { V(-1, 13, 0), V(-1, 14.5, 0) }, Mm = { 19.5, 21.5 }, Hand = 0.1 }, -- the hall, and he is small in it
			touch = { Cam = { V(3.6, 13.2, 27.4), V(3, 13.2, 26.2) }, Look = { V(-2.6, 15.3, 14.6), V(-2.6, 15.8, 14.6) }, Mm = { 21.5, 23 }, Hand = 0.12 }, -- his face, and the eye behind the ice
			answer = { Cam = { V(-15, 3, 66), V(-13, 4, 73) }, Look = { V(-3, 20, 0), V(-3, 28, 0) }, Mm = { 19.5, 17.8 }, Hand = 0.3 }, -- it stands up out of the egg
			grow = { Cam = { V(-14, 2.2, 60), V(-11.4, 2.8, 64) }, Look = { V(-3, 10, 42), V(-3, 11.4, 42) }, Mm = { 18.4, 17.6 }, Hand = 0.12 },
			hero = { Cam = { V(-8, 21, 73), V(-8.8, 24, 76) }, Look = WingStage.Up(w, K, V(-4, 13, 43), V(-3.4, 32.6, 45)), Mm = { 23, 24.5 }, Hand = 0.1, Ease = "Out" },
		}
	end,
	Cues = function(w, K, cue, sound, pose)
		local FX = w.FX
		pose(K.answer + 0.71, "phxWind", 0.2)
		if not w.Short then
			sound(0.02, "ClothRush", { Pitch = 0.8, Volume = 0.6 })
			for _, t in { 0.25, 0.6 } do -- snow flies from under him
				cue(t, { Do = function()
					FX.Dust({ At = w.Me.Feet.Position + UP * 0.4, N = 10, R = 1.4, Out = 12, S0 = 0.8, S1 = 3, Life = 0.7, Color = SNOW, Alpha = 0.45 })
				end })
			end
		end
		sound(K.grab + 0.28, "IceCrack", { Volume = 0.6 })
		cue(K.answer, { Sfx = "IceBurst", Opts = { Volume = 0.8 }, Do = function()
			local at = w.P(0, 18, 4)
			FX.Chunks({ At = at, N = 40, R = 12, Dir = V(0, 0.7, 0.5), Spread = 1.2, Speed = 70, Size = { 0.6, 2.4 }, Life = 1.4, G = 70, Near = 14, Colors = { ICE, SNOW, DEEP } })
			FX.Dust({ At = w.P(0, 9, 8), N = 18, R = 12, Out = 40, S0 = 4, S1 = 12, Life = 1.2, Color = SNOW, Alpha = 0.55 })
			FX.Burst("PhoenixOut", function()
				return FXKit.layers(R.twinkles(18), Sets.Core(16, 6))
			end, at, WARM, 1)
		end })
		sound(K.answer + 0.5, "PhoenixCry", { Volume = 0.8 })
		sound(K.answer + 0.4, "WingFlapBig", { Volume = 0.6, Pitch = 0.7 })
	end,
	Step = function(w, T, K)
		w.Show(w.Set.behind, T < K.cross)
		egg(w, T)
		bird(w, T)
		WingStage.Settle()
	end,
	Late = function(w, T, K) -- across this sky goes a road of ice between two golden lines, and straight pieces of it hung in the corners: it is turned so that it stays outside
		if T >= K.touch then
			Lighting.FilmSky.SkyboxOrientation = if T < K.answer - 0.14 then V(0, 20, 0) elseif T < K.grow - 0.12 then V(14.8, -10.3, 2.7) elseif T < K.up - 0.05 then V(13.7, -32, 8.4) else V(9, 0, 0)
		end
	end,
})
