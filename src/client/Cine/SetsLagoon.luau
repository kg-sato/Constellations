--!nocheck
-- Cine/SetsLagoon (2026-12-25; recut 2026-12-28 after the Sandglass film, docs/WING_FILM_TEMPLATE.md): "The sleeper in the reef". One place, a blue hall
-- of coral under water. He dives in with a ring of bubbles and swims through the arch, small fish after him, to a giant that has slept there so long that
-- corals grow on its back. He touches the tip of its nose: beside him an eye as large as he is opens. The whole reef glows and it lifts its fins like
-- wings. Water and small sea stars come onto his back.
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local WingStage = require(script.Parent:WaitForChild("WingStage"))

local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local rgb = Color3.fromRGB
local UP = Vector3.yAxis
local FOAM, AQUA, STAR, VIOLET, GOLD, DUSK, DAY, DIM = rgb(236, 255, 255), rgb(120, 240, 240), rgb(70, 200, 255), rgb(126, 120, 255), rgb(255, 214, 96), rgb(116, 146, 206), rgb(214, 226, 244), rgb(56, 92, 164)

WingStage.Poses({
	-- head first; then flat in the water: arms ahead and knees drawn up, arms back and legs long
	lagDive = { Root = { -76 }, Waist = { 6 }, Neck = { 26 }, LArm = { 150, 0, -34 }, RArm = { 150, 0, 34 }, LElbow = { 6 }, RElbow = { 6 }, LLeg = { -4, 0, -4 }, RLeg = { 6, 0, 4 }, LKnee = { -6 }, RKnee = { -18 } },
	lagSwimA = { Root = { -72 }, Waist = { 4 }, Neck = { 46 }, LArm = { 164, 0, 6 }, RArm = { 164, 0, -6 }, LElbow = { 16 }, RElbow = { 16 }, LLeg = { 52, 0, -30 }, RLeg = { 52, 0, 30 }, LKnee = { -96 }, RKnee = { -96 } },
	lagSwimB = { Root = { -72 }, Waist = { 10 }, Neck = { 46 }, LArm = { 20, 0, -58 }, RArm = { 20, 0, 58 }, LElbow = { 8 }, RElbow = { 8 }, LLeg = { -6, 0, -8 }, RLeg = { -6, 0, 8 }, LKnee = { -8 }, RKnee = { -8 } },
	-- he floats beside its nose, one hand on it; then he sees the eye
	lagTouch = { Waist = { -2, -6, -4 }, Neck = { 2, -14 }, LArm = { 24, 0, -40 }, RArm = { 14, 0, 94 }, LElbow = { 26 }, RElbow = { 6 }, LLeg = { 26, 0, -10 }, RLeg = { -6, 0, 10 }, LKnee = { -46 }, RKnee = { -26 } },
	lagSeen = { Root = { 8 }, Waist = { 10, -8 }, Neck = { 18, -10 }, LArm = { 10, 0, -72 }, RArm = { 4, 0, 78 }, LElbow = { 22 }, RElbow = { 16 }, LLeg = { 40, 0, -14 }, RLeg = { 10, 0, 14 }, LKnee = { -62 }, RKnee = { -40 } },
	-- the water carries him back
	lagAway = { Root = { 6 }, Waist = { -10 }, Neck = { 10 }, LArm = { 56, 0, -56 }, RArm = { 56, 0, 56 }, LElbow = { 18 }, RElbow = { 18 }, LLeg = { 48, 0, -12 }, RLeg = { 32, 0, 12 }, LKnee = { -36 }, RKnee = { -44 } },
})

-- set space: the water lies at y 0. The giant sleeps at -Z with its nose toward us
local REEFS = { { -44, -34, -4, 0.3, 1.3 }, { 46, -33, -8, 1.7, 1.35 }, { -60, -14, -66, 4, 1.6 }, { 62, -16, -70, 2.2, 1.7 }, { -26, -52, 16, 5.1, 1.1 }, { 30, -54, 12, 0.8, 1.1 }, { -24, -2, -104, 2, 1.7 }, { 28, -4, -102, 3, 1.6 } }
local BED, SIZE = V(0, -37, -46), 0.86
local EYES = { R = V(17, 2.6, -25) * SIZE, L = V(-17, 2.6, -25) * SIZE } -- its left and right are the model's (tools/art/wing_sets_lagoon.py)
local FRY = { { 5, 0.5, 6 }, { -5, -1, 7 }, { 2.5, -3.4, 8 }, { 8, -2, 10 }, { -7.5, 2, 10 }, { -2, -4.4, 11 } }

-- the reef round the basin is section 15's own: degrees from behind the giant, distance, size (its feet are deep in the ground). The last three stand behind him
local WALLS = { { 0, 164, 0.52 }, { 60, 158, 0.52 }, { -60, 158, 0.52 }, { 120, 158, 0.52 }, { -120, 158, 0.52 }, { 180, 158, 0.52 } }
local AIR = Sets.Section(15, { ClockTime = 14, Brightness = 2, AtmosphereDensity = 0.36 }) -- its light, a little more water before the far things

local function build(w)
	local S = { reef = {}, stars = {}, kelp = {}, fry = {}, shoal = {}, rays = {}, behind = {} }
	for i, c in WALLS do
		local at = V(c[2] * math.sin(rad(c[1])), -26, -c[2] * math.cos(rad(c[1])))
		local wall = w.Prop("ReefWall", CFrame.lookAt(at, V(0, at.Y, 0)), c[3])
		if i > 3 then
			table.insert(S.behind, wall)
		end
	end
	local function rock(name, cf, s)
		local m = w.Prop(name, cf, s)
		for _, p in Sets.Parts(m) do
			table.insert(if p.Name:find("Glow") then S.stars else S.reef, p)
			if p.Name:find("Kelp") then
				table.insert(S.kelp, { p = p, at = m:GetPivot(), rel = m:GetPivot():ToObjectSpace(p.CFrame), wide = if name == "LagoonArch" then 0.5 else 2.6 })
			end
		end
	end
	rock("LagoonDeep", CF(0, -4, 0))
	rock("LagoonArch", CF(0, -50, -6))
	rock("LagoonArch", CF(0, -46, 56) * ANG(0, math.pi, 0), 1.1)
	for _, r in REEFS do
		rock("LagoonReef", CF(r[1], r[2], r[3]) * ANG(0, r[4], 0), r[5])
	end
	S.skin = WingStage.Kit(w, "LagoonSkin") -- the scales, scars and barnacles on its snout and lids
	S.giant, S.ring, S.up = WingStage.Kit(w, "LagoonGiant"), WingStage.Kit(w, "LagoonRing"), WingStage.Kit(w, "LagoonRing")
	for i in FRY do
		S.fry[i] = WingStage.Kit(w, "LagoonFry")
		S.shoal[i] = S.fry[i].box[1]
	end
	local ray = TX.godray or TX.beamSoft
	for i, c in { { -46, -14, 26 }, { -14, 4, 20 }, { 20, -20, 30 }, { 50, 6, 22 }, { 2, 34, 18 } } do -- the sun falls in slanting shafts
		local b = w.Flow({ From = V(c[1], 0, c[2]), To = V(c[1] - 20, -68, c[2] - 8), W0 = c[3] * 0.7, W1 = c[3] * 1.5, Tex = ray, Speed = 0.02 * (if i % 2 == 0 then 1 else -1), Tile = 80, Alpha = 0.72, Fade = 0.96 })
		b.Color = ColorSequence.new(FOAM)
		S.rays[i] = b
	end
	w.Emitter(CF(0, -52, 0), V(80, 16, 80), { tex = TX.bubble or TX.glow, rate = 14, life = NumberRange.new(4, 7), size = FXKit.seq({ 0.45 }, 0.25), alpha = FXKit.fade(0.1, 0.25, 0.85), color = ColorSequence.new(FOAM), light = 0.6,
		speed = NumberRange.new(2, 5), accel = V(0, 1, 0), dir = Enum.NormalId.Top, spread = Vector2.new(14, 14) })
	S.glow, S.below = w.Light(30), w.Light(60)
	S.glow.Color, S.below.Color = GOLD, AQUA
	S.below.Parent.CFrame = w.Space * CF(0, -48, 6)
	return S
end

-- the giant: asleep its fins lie back along the reef; awake they stand like wings. It rises a little, and follows him up
local function giant(w, T)
	local K, k, skin = w.K, w.Set.giant, w.Set.skin
	local wake, us = smooth(span(T, K.answer + 0.05, K.answer + 1.05)), smooth(span(T, K.up, K.hero + 0.3))
	local wave, late = math.sin(T * 1.7), math.sin(T * 1.7 - 0.9)
	local cf = w.Space * CF(BED + V(7 * us, 5 * wake + 6 * us + 0.4 * wave, 0)) * ANG(0, math.pi, 0) * ANG(rad(3 * us), 0, 0)
	WingStage.Put(k.Body, cf, SIZE)
	WingStage.Put(k.GlowSkin, cf, SIZE)
	WingStage.Put(skin[""], cf, SIZE)
	WingStage.Put(skin.GlowSpots, cf, SIZE)
	for n, way in { L = -1, R = 1 } do
		-- the eye beside him opens first (it is the model's right one: the model is turned round), the other as the reef lights up
		local open = smooth(if n == "R" then span(T, K.grab - 0.16, K.grab + 0.08) else span(T, K.answer, K.answer + 0.22))
		local look = CF(EYES[n]) * ANG(0, -way * rad(42), 0)
		WingStage.Put(k["GlowEye" .. n], cf, SIZE)
		local lid = cf * look * ANG(rad(-92 + 106 * open), 0, 0) * look:Inverse()
		for _, e in { k["Lid" .. n], skin["Lid" .. n], skin["GlowLid" .. n] } do
			WingStage.Put(e, lid, SIZE)
		end
		local flap, sweep = -30 + 36 * wake + 5 * wave * wake, -62 + 58 * wake
		local root, knee = CF(V(19 * way, 2, 0) * SIZE), CF(V(43 * way, 14, 0) * SIZE)
		local fin = cf * root * ANG(0, way * rad(sweep), 0) * ANG(0, 0, way * rad(flap)) * root:Inverse()
		local tip = fin * knee * ANG(0, way * rad(-22 + 18 * wake), 0) * ANG(0, 0, way * rad(-18 + 22 * wake + 8 * late * wake)) * knee:Inverse()
		WingStage.Put(k["In" .. n], fin, SIZE)
		WingStage.Put(k["GlowIn" .. n], fin, SIZE)
		WingStage.Put(k["Out" .. n], tip, SIZE)
		WingStage.Put(k["GlowOut" .. n], tip, SIZE)
	end
end

return WingStage.New({
	Slot = "Lagoon", Tier = 15, Build = build,
	Light = AIR.Light, Haze = AIR.Haze, Cloud = AIR.Haze, Grade = AIR.Grade,
	SkyTurn = 90, Bed = "BedLagoon", Cue = "CueLagoon", Dust = rgb(150, 232, 248),
	Arrive = function(u)
		return CF(-7, -31 + 36 * (1 - u) ^ 1.6, 32 + 5 * (1 - u)) * ANG(rad(-66 * (1 - u)), 0, 0)
	end,
	Walk = { V(-7, -31, 32), V(-5, -33, 16) }, WalkStep = 0.42, Touch = CF(-1, -41, -12.4) * ANG(0, rad(115), 0), Floor = V(-3, -40, 12), Hang = V(5, -24, 18), Leap = 0,
	Pose = { arrive = "lagDive", land = "lagSwimB", walkA = "lagSwimA", walkB = "lagSwimB", reach = "lagTouch", mine = "lagSeen" },
	Sound = { land = false, grab = "BubbleRise" },
	Grow = { From = { V(-30, -34, -30), V(26, -34, -30), V(-12, -56, 0), V(10, -56, 0) }, Colors = { AQUA, STAR, VIOLET, FOAM }, Tint = AQUA,
		Swell = function(u)
			return 0.25 + 0.75 * smooth(u * 1.15)
		end },
	Shots = function(w, K, chest)
		return {
			arrive = { Cam = { V(5, -27, 13), V(3, -29, 17) }, Look = chest, Mm = { 21, 25 }, Soft = 0.12, Hand = 0.2 },
			cross = { Cam = { V(5, -24, 51), V(3.6, -26, 46) }, Look = { V(-1, -32, -20), V(-1, -33, -20) }, Mm = { 20, 22 }, Hand = 0.1 }, -- the hall, and he is small in it
			touch = { Cam = { V(-9.4, -37.8, 2.6), V(-10.4, -37.4, 1) }, Look = { V(-5.6, -36, -16), V(-6.6, -35.4, -16) }, Mm = { 20.5, 22 }, Hand = 0.12 }, -- his face, and the eye beside him
			answer = { Cam = { V(-15, -38, 34), V(-13, -37, 40) }, Look = { V(-1, -28, -34), V(-1, -26, -34) }, Mm = { 19.5, 18.2 }, Hand = 0.3 }, -- it lifts its fins
			grow = { Cam = { V(-13, -39, 26), V(-11, -38, 30) }, Look = { V(-3, -32.5, 12), V(-3, -31.5, 12) }, Mm = { 20, 18.5 }, Hand = 0.12 },
			hero = { Cam = { V(-8, -33, 42), V(-8.8, -30, 45) }, Look = WingStage.Up(w, K, V(-4, -37, 12), V(-2.4, -21.8, 14)), Mm = { 23, 24.5 }, Hand = 0.1, Ease = "Out" },
		}
	end,
	Cues = function(w, K, cue, sound, pose)
		pose(K.answer - 0.1, "lagAway", 0.3)
		if not w.Short then
			sound(0.05, "WaterSplash", { Volume = 0.6 })
			sound(0.3, "BubbleRise", { Volume = 0.6 })
		end
		sound(K.grab, "FishCall", { Volume = 0.7, Pitch = 0.6 })
		sound(K.answer + 0.1, "WhooshBig", { Volume = 0.6, Pitch = 0.7 })
		cue(K.answer + 0.1, { Do = function()
			w.FX.Burst("LagoonWake", function()
				return FXKit.layers(R.twinkles(24))
			end, w.P(0, -26, -16), STAR, 2.4)
		end })
	end,
	Step = function(w, T, K)
		local S, me = w.Set, w.Me
		if T < K.up then -- in the water nothing stands still
			me.Feet *= CF(0, 0.28 * math.sin(T * 2.1), 0) * ANG(0, 0, rad(2.5 * math.sin(T * 1.6)))
		end
		giant(w, T)
		local glow = smooth(span(T, K.answer, K.answer + 0.7))
		Sets.Paint(S.reef, DUSK:Lerp(DAY, glow))
		Sets.Paint(S.stars, DIM:Lerp(STAR, glow))
		for _, e in S.giant.all do
			e.p.Color = if e.p.Name:find("GlowEye") then rgb(255, 96, 18) elseif e.p.Name:find("Glow") then DIM:Lerp(STAR, glow) else DUSK:Lerp(DAY, glow)
		end
		for _, e in S.skin.all do -- its own spots shine a little even in its sleep: they breathe
			e.p.Color = if e.p.Name:find("Glow") then rgb(70, 150, 214):Lerp(rgb(140, 240, 255), math.max(glow, 0.3 + 0.3 * math.sin(T * 2.2))) else DUSK:Lerp(DAY, glow)
		end
		for i, k in if w.Calm then {} else S.kelp do -- the weed sways, every bed in its own time
			k.p.CFrame = k.at * ANG(rad(k.wide * math.sin(T * 1.3 + 1.7 * i)), 0, rad(k.wide * math.sin(T * 0.9 + 2.3 * i))) * k.rel
		end
		for _, b in S.rays do
			b.Brightness = 0.6 + 0.5 * glow
		end
		S.below.Brightness = 0.25 + 0.45 * glow
		S.glow.Parent.CFrame = w.Space * CF(-9, -33, -16)
		S.glow.Brightness = if T < K.answer then 1.1 * smooth(span(T, K.grab - 0.16, K.grab + 0.08)) else 0
		-- the ring of bubbles he comes through, and the one that his first beat leaves
		for _, r in { { S.ring, 0.12, V(-7, -5, 36) }, { S.up, K.up, V(-3, -38, 12) } } do
			local u = (T - r[2]) / 0.9
			w.Show(r[1].box, u >= 0 and u < 1)
			if u >= 0 and u < 1 then
				r[1][""].p.Transparency = smooth((u - 0.5) * 2)
				WingStage.PutAll(r[1], w.Space * CF(r[3] + UP * (3 * u)), 0.5 + 1.1 * u)
			end
		end
		-- the small fish behind him
		w.Show(S.behind, T < K.cross)
		w.Show(S.shoal, T >= K.cross and T < K.touch)
		if S.shoal.on then
			local come = 6 * (1 - smooth(span(T, K.cross, K.cross + 0.9)))
			for i, k in S.fry do
				local o = FRY[i]
				local at = w.Space:Inverse() * me.Feet.Position + V(o[1] + 0.5 * math.sin(T * 3 + i), 2 + o[2] + 0.4 * math.sin(T * 4 + 2 * i), o[3] + come)
				WingStage.PutAll(k, w.Space * CF(at) * ANG(0, 0.25 * math.sin(T * 16 + i), 0), 0.7 + 0.1 * (i % 3))
			end
		end
		WingStage.Settle()
	end,
})
