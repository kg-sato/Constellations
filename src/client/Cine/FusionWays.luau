--!nocheck
-- Cine/FusionWays (2026-12-24, docs/FILM_VARIETY.md section 10): the two other short stories of a merge. They take turns with the
-- comets of Cine/SetsFusion on the same set, which hands over its own tools (kit).
-- 2 "The totem": the three pets jump onto each other's backs, the tower tips over on him, he holds it up with his hands and his
-- shoulder. At his press it goes together like an accordion, the grown pet shoots up out of the light and comes down over him; he hides
-- in his wings, looks out between its paws, and leans back on it as in an armchair. The lens only goes up and down.
-- 3 "The scuffle": the three race into one ball of cloud, it rolls at him and he walks backwards before it. At his press it pulls him
-- in and bursts, and he lies flat on the grown pet's head, his wings hanging, and does not know how he got there. One take, and it
-- ends low beside the pet.
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local QteUI = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("QteUI"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local R = FXKit.recipe
local V, CF, ANG = Vector3.new, CFrame.new, CFrame.Angles
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, GOLD, LAMP = Color3.new(1, 1, 1), Color3.fromRGB(255, 206, 110), Color3.fromRGB(255, 236, 208)
local MARBLE = Color3.fromRGB(226, 218, 240)
local TURNED = ANG(0, math.pi, 0)

------------------------------------------------------------------------------------------------------------ what both need

-- the boxes of a pet's parts as it stands, in its own space (front -Z, the ground 0), as they are at scale 1
local function boxesOf(m, scale)
	local base, out = m:GetPivot(), {}
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < 1 and not string.find(p.Name, "^Lid") and p.Name ~= "Root" then
			local at, half = base:PointToObjectSpace(p.Position) / scale, p.Size / (2 * scale)
			table.insert(out, { Name = p.Name, Lo = at - half, Hi = at + half })
		end
	end
	return out
end

-- how far those boxes reach along `way` (one of the axes), counting only what touches the space from lo to hi
local function reach(boxes, way, lo, hi)
	local far = 0
	for _, b in boxes do
		if b.Lo.X < hi.X and b.Hi.X > lo.X and b.Lo.Y < hi.Y and b.Hi.Y > lo.Y and b.Lo.Z < hi.Z and b.Hi.Z > lo.Z then
			far = math.max(far, b.Lo:Dot(way), b.Hi:Dot(way))
		end
	end
	return far
end

local function headOf(boxes) -- a pet without a head looks out of its body
	local head = nil
	for _, b in boxes do
		head = if b.Name == "Head" or b.Name == "Body" and not head then b else head
	end
	return head
end

-- how a pet stands on one of its own kind: how high over it and how far back. Nothing of the two is in the other, its feet are on
-- something, and it is as low as that allows
local function perch(boxes)
	local feet, a, b = {}, math.huge, -math.huge
	for _, x in boxes do
		if x.Lo.Y < 0.12 then
			table.insert(feet, x)
			a, b = math.min(a, x.Lo.Z), math.max(b, x.Hi.Z)
		end
	end
	local best, up, back = math.huge, 0, 0
	for i = -14, 18 do
		local dz, lift, floor, off = i * 0.1, 0, 0, 9
		for _, x in boxes do
			for _, y in boxes do
				if y.Lo.X < x.Hi.X - 0.1 and y.Hi.X > x.Lo.X + 0.1 and y.Lo.Z + dz < x.Hi.Z - 0.05 and y.Hi.Z + dz > x.Lo.Z + 0.05 then
					lift = math.max(lift, x.Hi.Y - y.Lo.Y)
					if x.Hi.Y > floor and table.find(feet, y) then
						floor, off = x.Hi.Y, math.max(0, x.Lo.Z - (a + b) / 2 - dz, (a + b) / 2 + dz - x.Hi.Z)
					end
				end
			end
		end
		local cost = lift + (lift - floor) + 2 * off + 0.1 * math.abs(dz)
		if cost < best then
			best, up, back = cost, lift, dz
		end
	end
	return up, back
end

-- a pet turns to light and back: a = how much of it
local function shine(w, m, a)
	local h = m:FindFirstChild("Silhouette")
	if a <= 0 then
		if h then
			w.St.pvc.SetRevealSilhouette(m, false)
		end
		return
	end
	if not h then
		w.St.pvc.SetRevealSilhouette(m, true, w.hot:Lerp(WHITE, 0.7))
		h = m:FindFirstChild("Silhouette")
		h.FillColor = w.hot:Lerp(WHITE, 0.35)
	end
	h.FillTransparency, h.OutlineTransparency = 1 - a, 1 - a
end

-- what the two films have in common: how big the pets are, the ring, the storm's sounds, the grown pet out of the burst, the words.
-- at = where the grown pet comes into the world (set space; nil = where it stands in the end), heart = the middle of the burst, high = how high the three stand on one
-- another, if they do, at scale 1
local function begin(w, kit, K, at, heart, high)
	local st, FX = w.St, w.FX
	local one = Sets.PetShape(w.small) / w.small.Scale -- it at scale 1
	local long = math.max(one.X, one.Z)
	local s = math.min(5.4 / one.Y, 7.2 / long, 11.6 / (high or one.Y)) -- a little higher than he is, or as wide as a man can still hold
	w.big.Scale = math.max(2.1 * s, math.min(w.big.Scale / w.small.Scale * s, 12 / one.Y, 20 / long))
	w.small.Scale = s
	w.kit, w.K, w.hold, w.feetAt, w.gold = kit, K, K.hold, 0, nil
	w.tall, w.wide = one.Y * w.big.Scale, long * w.big.Scale
	local cues = {}
	local function cue(t, o)
		o.At = t
		table.insert(cues, o)
	end
	local function sound(t, key, opts)
		cue(t, { Sfx = key, Opts = opts })
	end
	sound(0, "BedStorm")
	sound(0, "CueFusion", { Land = K.burst })
	sound(K.burst - 1.5, "RiserShort", { Land = 1.5, Volume = 0.6 })
	cue(K.hold - kit.Beat, { Do = function()
		w.q = QteUI.Start({ Kind = "Ring", At = UDim2.fromScale(0.5, 0.74), Beat = kit.Beat })
	end })
	sound(K.hold - 0.06, "Hush", { For = K.burst - K.hold + 0.04, To = 0.06 })
	sound(K.hold - 0.02, "Heartbeat", { Volume = 0.6, Over = true })
	cue(K.burst, { Keep = true, Do = function()
		for i, m in w.pets do
			st.pvc.RemoveRevealPet(m)
			w.pets[i] = nil
		end
		w.pet = st.pvc.SpawnAerialPet(w.big, w.Space * (at or CF(w.landAt)) * TURNED, 0, { Walk = true, GroundY = w.P(0, 0, 0).Y })
		if w.pet then
			st.pvc.SetRevealAir(w.pet, false) -- one that can fly hovers otherwise
		end
		w.lit = { 1, 1, 1 }
		Sets.Look(w.dawn, 0.2) -- day before the slow motion begins: the grown pet is seen in its own colours
	end })
	cue(K.burst, { Sfx = "HitBoom", Do = function()
		local p, c, hot = w.power, w.Space * heart, w.hot
		w.Shake(1.8 + 0.5 * p, 0.7)
		w.Flash(hot:Lerp(WHITE, 0.5), 0.26 + 0.04 * p)
		FX.Burst("FusionBurst", kit.breaks, c, w.sizeColor, 1 + 0.25 * p)
		FX.Ring({ At = w.P(heart.X, 0, heart.Z), R0 = 5, R1 = 170 + 40 * p, Sec = 0.95, H = 13 + 5 * p, Color = hot, Stones = { WHITE, MARBLE, GOLD } })
		if p >= 1 then -- struck right on the beat: the storm strikes with him
			w.Sfx("HitThunder2")
			for i = -1, 1 do
				FX.Burst("FusionBolt", kit.bolt, w.P(52 * i, 52 - 22 * i * i, -60), Color3.fromRGB(190, 170, 255), 1)
			end
		end
		for _, gem in kit.Gems do
			FX.Chunks({ At = w.Space * gem, N = 7, R = 2, Dir = V(0, 1, 0), Spread = 1, Speed = 40, Size = { 0.5, 1.5 }, Life = 1.4, G = 60, Colors = { hot, WHITE }, Glow = true })
		end
		FX.Chunks({ At = c, N = 14 + math.floor(8 * p), R = 2, Dir = V(0, 0.7, 0), Spread = 1, Speed = 90 + 30 * p, Size = { 0.4, 1.2 }, Near = 20, Life = 1, G = 60, Drag = 0.9, Colors = { hot, w.sizeColor }, Glow = true })
		FX.Chunks({ At = c, N = 18 + math.floor(8 * p), R = 3, Dir = V(0, 0.6, 0), Spread = 1, Speed = 80 + 30 * p, Size = { 0.5, 1.7 }, Near = 20, Life = 1.1, G = 70, Drag = 0.9, Colors = { hot, w.sizeColor, GOLD, w.day } })
		w.flash = 1
	end })
	sound(K.burst, "HitMagic")
	sound(K.burst, "ChoirHit")
	sound(K.burst + 0.03, "HitThunder1", { Volume = 0.7 })
	cue(K.hero, { Keep = true, Do = function()
		kit.words(st, UDim2.fromScale(0.5, 0.655))
	end })
	sound(K.hero, "Fanfare", { Volume = 0.6 })
	cue(K.hero + 0.35, { Sfx = "SparkleRise", Do = function()
		FX.Burst("FusionHero", function()
			return FXKit.layers(R.confetti(26, w.sizeColor, GOLD, 34), R.twinkles(14))
		end, w.Space * w.landAt + V(0, 0.6 * w.tall, 0), w.sizeColor, 1 + 0.3 * w.power)
	end })
	return cue, sound, cues
end

-- the film of one take or two, his poses in the track
local function film(w, kit, K, cues, shots)
	local track = {}
	for i, a in w.acts do
		track[i] = { a[1], a[2], a[4] }
	end
	return { Length = K.Length, Settle = K.hero + 0.5, Track = track, Shots = shots, Cues = cues, Look = kit.Gale,
		Slow = { { At = K.burst + 0.1, Speed = 0.19, For = 0.7, In = 0.06, Out = 0.12 } },
		Start = function()
			kit.blow(w)
		end }
end

local function lights(w, T, at) -- the set's two lights: the one of the storm goes out with the burst, the warm one shows the grown pet
	local K, S, on = w.K, w.Set, w.petAt or w.landAt
	S.light.Color, S.lamp.Color = w.hot, LAMP
	S.light.Parent.Position = w.Space * (at + V(-5, 9, 9))
	S.light.Brightness = if T < K.burst then 0.9 + 0.9 * w.flash + 1.2 * span(T, K.hold, K.burst) else 0
	S.lamp.Parent.Position = w.Space * (on + V(0.25 * w.tall + 2, 0.55 * w.tall, 0.55 * w.tall + 6))
	S.lamp.Brightness = if T < K.hold then 0 else (if T < K.burst then 0.4 else 1.7) * (1.2 + w.tall / 22) * (1 - 0.82 * smooth(span(T, K.burst + 0.22, K.burst + 0.36))) -- the storm still shades the pet in the slow motion; then the sun comes
end

local function clean(w)
	if w.bits then
		w.bits:Destroy()
		w.bits = nil
	end
end

------------------------------------------------------------------------------------------------------------ 2: the totem

-- his own poses, degrees: he waves them up, shies back, pushes, puts his shoulder to it, heaves it up, slides on his seat, rolls
-- himself up, looks out, and has it comfortable
local GUIDE = { Waist = V(8), Neck = V(20), LArm = V(118, 0, -20), RArm = V(118, 0, 20), LElbow = V(40), RElbow = V(40), LLeg = V(6, 0, -10), RLeg = V(-6, 0, 10), LKnee = V(-8), RKnee = V(-4) }
local WARDS = { Root = V(10), Waist = V(12), Neck = V(14), LArm = V(74, 0, -34), RArm = V(92, 0, 30), LElbow = V(30), RElbow = V(16), LLeg = V(34, 0, -14), RLeg = V(-14, 0, 10), LKnee = V(-40), RKnee = V(-16) }
local PUSH = { Root = V(-16), Waist = V(-8), Neck = V(8, -54), LArm = V(120, 0, -4), RArm = V(58, 0, 16), LElbow = V(10), RElbow = V(22), LLeg = V(48, 0, -8), RLeg = V(-22, 0, 8), LKnee = V(-52), RKnee = V(-10) }
local SHOVE = { Root = V(-28), Waist = V(-6), Neck = V(20, -56), LArm = V(136, 0, -8), RArm = V(64, 0, 20), LElbow = V(24), RElbow = V(40), LLeg = V(62, 0, -8), RLeg = V(-22, 0, 8), LKnee = V(-62), RKnee = V(-12) }
local HEAVE = { Root = V(-10), Waist = V(10), Neck = V(20, -40), LArm = V(140, 0, -12), RArm = V(134, 0, 12), LElbow = V(4), RElbow = V(4), LLeg = V(24, 0, -10), RLeg = V(-16, 0, 10), LKnee = V(-10), RKnee = V(-4) }
local SLIDES = { Root = V(34), RootDrop = V(1), Waist = V(-10), Neck = V(-8), LArm = V(150, 0, -46), RArm = V(132, 0, 50), LElbow = V(18), RElbow = V(10), LLeg = V(92, 0, -26), RLeg = V(74, 0, 22), LKnee = V(-14), RKnee = V(-30) }
local ROLLED = { Root = V(-4), RootDrop = V(1), Waist = V(-22), Neck = V(-2), LArm = V(84, 0, 10), RArm = V(84, 0, -10), LElbow = V(58), RElbow = V(58), LLeg = V(122, 0, -5), RLeg = V(122, 0, 5), LKnee = V(-118), RKnee = V(-118) }
local PEEKS = { Root = V(4), RootDrop = V(1), Waist = V(-10), Neck = V(6), LArm = V(48, 0, -20), RArm = V(48, 0, 20), LElbow = V(46), RElbow = V(46), LLeg = V(104, 0, -14), RLeg = V(112, 0, 12), LKnee = V(-92), RKnee = V(-104) }
local LOUNGES = { Root = V(20), RootDrop = V(1), Waist = V(4), Neck = V(4), LArm = V(-14, 0, -70), RArm = V(-14, 0, 70), LElbow = V(20), RElbow = V(20), LLeg = V(70, 0, -8), RLeg = V(108, 0, 12), LKnee = V(-4), RKnee = V(-84) }

local TOTEM = { spiral = 0.1, core = 2.4, hold = 2.8, burst = 3.14, land = 3.92, hero = 4.35, Length = 6.4 }
local FOOT, SEAT = V(6.5, 0, 1), V(0, 0, 8) -- where the lowest of them stands, and where he sits in the end
local HOPS = { false, { 0.2, 0.62 }, { 0.74, 1.24 } } -- when the second and the third jump and land
local TIPS, CATCH, DIGS = 1.36, 1.68, 2.2 -- the tower tips over, he has it, he puts his shoulder to it
local EDGE = 0.75 -- they tip over the edge of their feet
local SHUT, WIDE, REST = { -4, -72, 0, -30 }, { -14, -40, -6, -10 }, { -26, -36, -8, -8 } -- his wings round him, open, at rest: see Actor:Bend

local function totemFilm(w, kit)
	local K, st = TOTEM, w.St
	local first = st.pvc.SpawnAerialPet(w.small, w.Space * CF(0, -300, 0), 0, { Walk = true }) -- only to measure it
	local boxes = boxesOf(first, w.small.Scale)
	local up, back = perch(boxes)
	st.pvc.RemoveRevealPet(first)
	local cue, sound, cues = begin(w, kit, K, CF(FOOT), FOOT + V(0, 3, 0), 2 * up + Sets.PetShape(w.small).Y / w.small.Scale)
	local s, b = w.small.Scale, w.big.Scale
	for i = 1, 3 do
		w.pets[i] = st.pvc.SpawnAerialPet(w.small, w.Space * CF(FOOT + V(4 * i, 0, -4 * i)), 0, { Walk = true, GroundY = w.P(0, if i == 1 then 0 else -300, 0).Y }) -- the upper two throw no shadow on the air under them
		if w.pets[i] then
			st.pvc.SetRevealAir(w.pets[i], i > 1)
		end
		if i > 1 then
			cue(HOPS[i][2], { Sfx = "BodyThud", Opts = { Pitch = 1 + 0.25 * i, Volume = 0.6 }, Shake = { 0.35, 0.2 }, Do = function()
				if w.pets[i] then
					st.pvc.SetRevealAir(w.pets[i], false)
				end
			end })
		end
	end
	w.up, w.back = up * s, back * s
	-- how far out the side of the three is where he puts his hands, and how far before its middle the grown one's feet and chest are
	-- where he sits
	w.side = 0
	for i = 0, 2 do
		local off = V(0, i * up, i * back)
		w.side = math.max(w.side, s * reach(boxes, V(1, 0, 0), V(-9, 2.8 / s, -2.2 / s) - off, V(9, 5 / s, -0.4 / s) - off))
	end
	w.front = b * reach(boxes, V(0, 0, -1), V(-1.3 / b, 0, -9), V(1.3 / b, 4.4 / b, 9))
	local head = headOf(boxes)
	w.nod = math.clamp(math.deg((b * head.Lo.Y - 5) / math.max(-b * head.Lo.Z, 1)), 0, 13) -- how far it can bow to him: its jaw stays over his head
	w.float = if w.tall < 6 then 4.1 else 0 -- a flat one stays in the air over his head, or nobody would see its face
	w.landAt = V(SEAT.X, w.float, SEAT.Z - w.front - 2.1)

	sound(0, "PetGreet")
	sound(HOPS[2][1], "WhooshFast", { Volume = 0.6 })
	sound(HOPS[3][1], "WhooshBy", { Land = 0.2 })
	sound(HOPS[3][2] + 0.05, "PetYelp")
	sound(TIPS - 0.02, "WoodCreak")
	sound(TIPS, "SlideWhistleDown", { Volume = 0.6 })
	cue(CATCH, { Sfx = "BodyThud", Shake = { 0.7, 0.3 }, Do = function()
		w.FX.Dust({ At = w.Space * (FOOT + V(-w.side - 3, 0.4, 1.5)), N = 8, R = 0.8, Out = 8, S0 = 0.6, S1 = 2, Life = 0.6, Color = MARBLE, Alpha = 0.6 })
	end })
	sound(CATCH + 0.12, "HeelSkid", { Volume = 0.8 })
	sound(DIGS, "ClothRush")
	sound(DIGS + 0.2, "WoodCreak", { Pitch = 0.85 })
	sound(K.hold + 0.02, "MoonBoing")
	sound(K.burst + 0.06, "WhooshBig")
	sound(K.burst + 0.3, "WingFlapBig")
	sound(K.burst + 0.34, "PetJoy")
	sound(K.land - 0.5, "WhooshLow", { Land = 0.5 })
	cue(K.land, { Keep = true, Do = function()
		if w.pet and w.float == 0 then
			st.pvc.SetRevealAir(w.pet, false)
		end
	end })
	sound(K.land, "HitCrater", { Volume = 0.6 })
	cue(K.land, { Sfx = "LandingBoom", Shake = { 2, 0.7 }, Do = function()
		local p = w.P(w.landAt.X, 0, w.landAt.Z)
		w.quake = 1
		w.FX.Ring({ At = p, R0 = 12, R1 = 70, Sec = 0.7, H = 8, Color = w.sizeColor })
		w.FX.Chunks({ At = p, N = 24, R = 0.35 * w.wide, Dir = V(0, 1, 0), Spread = 1.1, Speed = 46, Size = { 0.4, 1.1 }, Near = 16, Life = 1.2, G = 90, Colors = { WHITE, MARBLE, GOLD } })
		w.FX.Dust({ At = p + V(0, 0.6, 0), N = 14, R = 0.45 * w.wide, Out = 26, S0 = 2, S1 = 6, Life = 0.9, Color = w.day, Alpha = 0.55, Clear = V(0, 0, 1) })
	end })
	sound(K.hero + 0.45, "PetJoy", { Pitch = 0.85 })
	sound(K.hero + 1.05, "ClothRush", { Volume = 0.7 })

	w.acts = { { 0, "reachUp", GUIDE, 0.05 }, { TIPS - 0.06, "gasp", WARDS, 0.14 }, { CATCH - 0.08, "shield", PUSH, 0.12 }, { DIGS, "fallBrace", SHOVE, 0.3 }, { K.hold + 0.01, "cheer", HEAVE, 0.09 },
		{ K.burst + 0.02, "gasp", SLIDES, 0.12 }, { K.land - 0.2, "shield", ROLLED, 0.14 }, { K.hero, "gasp", PEEKS, 0.22 }, { K.hero + 1.02, "cheer", LOUNGES, 0.32 } }
	-- the lift: up with the two that jump, down with the tower, up with the grown pet and down with it
	local far = math.clamp(1.25 * w.tall, 12, 17)
	local over = math.clamp(9 - w.tall - w.float, 0, 3) -- a low one has its face behind his head: the lens looks over him
	local top = 2 * w.up + w.tall * s / b -- how high the tower is
	local function lift(T)
		return 1.8 + 0.5 * top * smooth(span(T, 0.2, 1.14)) - (0.5 * top + 0.3) * smooth(span(T, TIPS, CATCH + 0.12)), 3.4 + (0.6 * top - 3.4) * smooth(span(T, 0.15, 1.1)) - (0.6 * top - 5.4) * smooth(span(T, TIPS, CATCH + 0.08))
	end
	return film(w, kit, K, cues, {
		{ At = 0, Cam = function()
			return w.P(5, (lift(w.Film.T)), 15.5)
		end, Look = function()
			local _, y = lift(w.Film.T)
			return w.P(FOOT.X - 4.2 - 5.1 * smooth(span(w.Film.T, TIPS, CATCH)), y, 1)
		end, Mm = 20, Hand = 0.3, Ease = "Linear", Grade = { Tint = Color3.fromRGB(222, 214, 255), Contrast = 0.12, Saturation = 0, In = 0.1 } },
		{ At = K.burst, Cam = function()
			local T = w.Film.T
			return w.P(0, 1.8 + 2.4 * smooth(span(T, K.burst, K.burst + 0.4)) + (over - 1.9) * smooth(span(T, K.burst + 0.42, K.land + 0.1)), SEAT.Z + far)
		end, Look = function()
			local T = w.Film.T
			local rise = smooth(span(T, K.burst, K.burst + 0.3)) * (1 - smooth(span(T, K.burst + 0.42, K.land)))
			return w.P(2.4 * rise, 3.4 + 4.6 * rise, SEAT.Z - 4)
		end, Mm = 18, Hand = 0.3, Ease = "Linear", Grade = { Tint = WHITE:Lerp(w.day, 0.25), Contrast = 0.1, Saturation = 0.14, In = 0.1 } },
	})
end

local function totemStep(w, film, dt)
	local T, K, kit, me, pvc = w.kit.strikes(w, film), w.K, w.kit, w.Me, w.St.pvc
	kit.sky(w, T, dt)
	lights(w, T, FOOT)
	local real = film.Real
	local press = span(T, K.hold, K.burst)
	-- the tower: it rocks when one lands on it, tips over on him, sways in his hands, and stands straight when he heaves
	local tipped = smooth(span(T, TIPS, CATCH)) * (1 - smooth(press / 0.35))
	local frame = CF(FOOT)
	for i = 1, 3 do
		local a = 0
		for j = 2, 3 do
			local t = T - HOPS[j][2]
			if t > 0 then
				a += (if j == 2 then 5 else -7) * math.sin(9 * t) * math.exp(-3 * t) * (1 - tipped)
			end
		end
		a += tipped * ((if i == 1 then 8 else 9.5) + 2 * math.sin(real * 4.3 + i * 0.9))
		frame *= CF(-EDGE, 0, 0) * ANG(0, 0, math.rad(a)) * CF(EDGE, 0, 0)
		if i == 1 then
			w.foot = frame
		end
		if w.pets[i] and T < K.burst then
			local cf, hop = frame * TURNED, HOPS[i]
			if hop and T < hop[2] then -- it comes flying: the second from behind the tower, the third past the lens
				local u = span(T, hop[1], hop[2])
				local from = if i == 2 then FOOT + V(13, 0, -9) else V(12, 1, 16)
				local at = from:Lerp(frame.Position, u) + V(0, (if i == 2 then 26 else 9) * u * (1 - u), 0)
				local way = frame.Position - from
				local yaw = math.atan2(-way.X, -way.Z)
				cf = CF(at) * ANG(0, yaw + (math.pi - yaw) * smooth(span(u, 0.45, 1)), 0) * ANG(math.rad(26 * (1 - 2 * u)), 0, 0)
			end
			pvc.MoveRevealPet(w.pets[i], w.Space * cf, true)
			shine(w, w.pets[i], span(press, 0.3, 0.75))
		end
		-- the accordion: together, once apart again like a spring, and all into one
		local f = 1 - 0.68 * smooth(span(press, 0.1, 0.42)) + 0.5 * smooth(span(press, 0.42, 0.62)) - 0.82 * smooth(span(press, 0.62, 1))
		frame *= CF(0, w.up * f, -w.back * f)
	end
	-- the grown pet: up out of the light, down round him, and its head comes down to him
	if w.pet then
		local u, v = span(T, K.burst, K.burst + 0.36), span(T, K.burst + 0.42, K.land)
		local at = FOOT:Lerp(w.landAt, smooth(span(T, K.burst + 0.1, K.land))) + V(0, 4.6 * (1 - (1 - u) ^ 2) * (1 - v * v), 0)
		w.petAt = at
		if not w.settled then
			pvc.SetRevealAir(w.pet, T < K.land or w.float > 0)
			pvc.MoveRevealPet(w.pet, w.Space * CF(at) * TURNED * ANG(math.rad(-14 * math.sin(math.pi * u) + 16 * math.sin(math.pi * v)), 0, 0), true)
			shine(w, w.pet, 1 - span(T, K.burst + 0.02, K.burst + 0.12))
			w.settled = T > K.land + 0.02
		else
			pvc.SetRevealPose(w.pet, "lean", 0.05, 7 * math.sin(math.pi * span(T, K.land, K.land + 0.4)) + w.nod * smooth(span(T, K.hero + 0.35, K.hero + 0.85)))
		end
	end

	-- him
	local x = w.extra
	table.clear(x)
	me.Extra, me.Look = x, nil
	local hand = w.foot * V(-w.side, 4, 0) -- where its side is, as high as his hands
	local yaw, at, high = -140, V(FOOT.X - w.side - 4, 0, FOOT.Z + 1.4), 0
	if T >= TIPS - 0.06 and T < K.burst then
		yaw += 50 * smooth(span(T, TIPS - 0.06, CATCH - 0.1))
		at = at:Lerp(V(hand.X - 2.35 - 0.35 * smooth(span(T, DIGS, DIGS + 0.3)), 0, at.Z), smooth(span(T, TIPS, CATCH)))
	elseif T >= K.burst then
		local fly = span(T, K.burst, K.burst + 0.34)
		w.thrown = w.thrown or w.lastAt
		at = w.thrown:Lerp(SEAT, 0.72 * fly + 0.28 * smooth(span(T, K.burst + 0.34, K.land - 0.12)))
		high, yaw = 7 * fly * (1 - fly), -90 - 90 * smooth(fly)
	end
	w.lastAt = at
	me.Feet = w.Space * CF(at + V(0, high, 0)) * ANG(0, math.rad(yaw), 0)
	kit.own(me, x, w.acts, T)
	local function add(j, v)
		x[j] = (x[j] or V()) + v * math.rad(1)
	end
	if T < TIPS then -- his arms wave them up, one after the other
		add("LArm", V(20 * math.sin(real * 13)))
		add("RArm", V(-20 * math.sin(real * 13)))
	elseif T >= CATCH and T < K.burst then
		local t = 1.6 * math.sin(real * 47) * (1 - press) -- the strain
		add("Waist", V(t))
		add("LElbow", V(2 * t))
		add("RElbow", V(-2 * t))
		if T < DIGS + 0.1 then -- his feet slip away under him
			local k = math.sin(real * 24)
			add("LLeg", V(-24 + 26 * k))
			add("RLeg", V(20 - 26 * k))
			add("LKnee", V(12 * k))
			add("RKnee", V(-16 - 16 * k))
		end
	elseif T >= K.hero and T < K.hero + 1.02 then -- left, right, up
		local l = smooth(span(T, K.hero + 0.1, K.hero + 0.24)) - 2 * smooth(span(T, K.hero + 0.44, K.hero + 0.6)) + smooth(span(T, K.hero + 0.76, K.hero + 0.92))
		add("Neck", V(26 * smooth(span(T, K.hero + 0.76, K.hero + 0.94)), 58 * l, 0))
	end
	me:Mode(if T < TIPS then "idle" elseif T < K.burst then "ride" elseif T < K.land - 0.3 then "flare" else "idle")
	-- his wings close round him before it comes down, and open low, so that they do not stand before its face
	local shut, open, rest = smooth(span(T, K.land - 0.3, K.land - 0.08)), smooth(span(T, K.hero, K.hero + 0.25)), smooth(span(T, K.hero + 1.02, K.hero + 1.34))
	if shut > 0 then
		local b = {}
		for i = 1, 4 do
			b[i] = shut * (SHUT[i] + (WIDE[i] - SHUT[i]) * open + (REST[i] - WIDE[i]) * rest)
		end
		me:Bend(b, b)
	end
end

------------------------------------------------------------------------------------------------------------ 3: the scuffle

-- where he sits on a pet's head, at scale 1: how high and how far along it, for the pets whose head's box says something else, because it
-- goes up to the tips of their ears or horns (measured on assets/models/SculptPets with a ray down on every spot of the head)
local SEATS = {}
for id, y, z in string.gmatch([[
	AuroraStag=4.59,-1.41 BalloonPiglet=3.5,-0.9 BeamCow=4.63,-1.64 BubblePuffer=5.67,-0.78 BygoneDodo=5.97,-0.95 ClockworkCuckoo=5.41,-1.48 CoilSnail=1.86,-1.1 CoralFlamingo=6.08,-1.08 CrystalWhale=2.92,-1.75
	DawnFalcon=5.11,-1.65 DialTriceratops=4.35,-1.38 DipperPelican=2.6,-0.27 EarthdiverBeaver=4.27,-2.08 EpochMammoth=6.01,-0.88 FrostYeti=5.38,-0.59 FruitbeakToucan=4,-1.24 GoldenRobin=4.69,-0.78
	GumdropFrog=3.21,-0.5 HalcyonKingfisher=3.77,-1.23 HeraldRooster=4.68,-1.89 HerculesBeetle=3.48,-1.79 HoverBot=4.32,-0.56 IcefallKoi=1.91,-0.9 KaleidoChameleon=4.24,-1.78 LanceSwordfish=2.65,-1.04
	LanternFirefly=2.53,-1.83 LeafsailAnt=3.4,-1.21 LightningGriffin=4.29,-1.38 LunaMoth=3.74,-1.61 LunarWolf=5.19,-1.77 LureAngler=2.35,0.6 MarbleCerberus=5.51,-2.22 NebulaDragon=6.62,-2.21
	OracleDolphin=3.3,-1.9 ParadoxPtero=5.33,-0.92 RadarBat=2.24,-0.28 RainbowPegasus=4.55,-0.52 RunetailSquirrel=4.64,-2.49 SabreCub=5.53,-1.53 SapdropGecko=2.44,-1.93 SingularitySerpent=4.58,-2.19
	SkyChick=2.97,-0.67 SkyUnicorn=4.19,-1.08 SparkWolf=3.45,-0.93 SpiralNautilus=5.15,-1.16 StarHamster=3.83,-0.51 StarlightPhoenix=4.92,-1.92 StaticHedgehog=2.15,-1.18 SunrayLionfish=5.29,-1.85
	SunrisePeacock=4.93,-1.43 TaurusBull=5.09,-1.49 TempestRhino=3.43,-0.5 TeslaEel=2.23,-2.55 ThunderOwl=3.65,-0.55 TidepoolPlatypus=3.09,-1.66 TwinkleSeahorse=3.15,-0.19 ZenithGiraffe=6.6,-1.53
	ZephyrDragonfly=3.63,-1.93
]], "(%w+)=([%d.]+),([-%d.]+)") do
	SEATS[id] = V(0, tonumber(y), tonumber(z))
end

-- his own poses, degrees: he calls them, wards them off, stands with his back to the stone, pokes it, is pulled in, hangs in
-- the air, falls flat on its head, looks round, looks down, and does not know
local CALLS = { Root = V(-6), Waist = V(-16), Neck = V(12), LArm = V(66, 0, -30), RArm = V(66, 0, 30), LElbow = V(28), RElbow = V(28), LLeg = V(46, 0, -16), RLeg = V(38, 0, 16), LKnee = V(-70), RKnee = V(-62) }
local WHOA = { Root = V(4), Waist = V(10), Neck = V(-4), LArm = V(62, 0, -34), RArm = V(62, 0, 34), LElbow = V(30), RElbow = V(30), LLeg = V(8, 0, -8), RLeg = V(-8, 0, 8), LKnee = V(-14), RKnee = V(-14) }
local FLAT = { Root = V(4), Waist = V(8), Neck = V(6, 40, 6), LArm = V(14, 0, -76), RArm = V(14, 0, 76), LElbow = V(12), RElbow = V(12), LLeg = V(-2, 0, -10), RLeg = V(4, 0, 10), LKnee = V(-4), RKnee = V(-8) }
local POKES = { Root = V(-4), Waist = V(-4, -14), Neck = V(4, 58, 12), LArm = V(8, 0, -70), RArm = V(88, 0, 10), LElbow = V(10), RElbow = V(4), LLeg = V(20, 0, -14), RLeg = V(14, 0, 16), LKnee = V(-34), RKnee = V(-22) }
local PULLED = { Root = V(-66), Waist = V(-6), Neck = V(30), LArm = V(150, 0, -24), RArm = V(172, 0, 6), LElbow = V(20), RElbow = V(4), LLeg = V(-12, 0, -16), RLeg = V(14, 0, 14), LKnee = V(-50), RKnee = V(-20) }
local FLUNG = { Waist = V(-6), Neck = V(-4), LArm = V(30, 0, -118), RArm = V(24, 0, 134), LElbow = V(24), RElbow = V(10), LLeg = V(74, 0, -38), RLeg = V(34, 0, 34), LKnee = V(-24), RKnee = V(-60) }
-- the last four lie on his belly: 90 and more lifts an arm off what he lies on
local SPLAT = { Neck = V(-6), LArm = V(96, 0, -74), RArm = V(100, 0, 66), LElbow = V(40), RElbow = V(64), LLeg = V(-4, 0, -20), RLeg = V(-4, 0, 16), LKnee = V(-8), RKnee = V(-14) }
local DAZED = { Waist = V(8), Neck = V(46, 26, 14), LArm = V(100, 0, -70), RArm = V(104, 0, 62), LElbow = V(46), RElbow = V(70), LLeg = V(-4, 0, -14), RLeg = V(-8, 0, 12), LKnee = V(-12), RKnee = V(-78) }
local DOWN = { Waist = V(-8), Neck = V(8, 20), LArm = V(96, 0, -58), RArm = V(96, 0, 58), LElbow = V(30), RElbow = V(30), LLeg = V(-4, 0, -14), RLeg = V(-8, 0, 12), LKnee = V(-40), RKnee = V(-60) }
local WHAT = { Waist = V(16), Neck = V(46, 28, 20), LArm = V(140, 0, -80), RArm = V(140, 0, 80), LElbow = V(88), RElbow = V(88), LLeg = V(-4, 0, -14), RLeg = V(-10, 0, 12), LKnee = V(-70), RKnee = V(-30) }

local SCUFFLE = { spiral = 0.3, core = 2.4, hold = 2.8, burst = 3.06, land = 3.52, hero = 4.25, Length = 6.4 }
local CRASH, ROLLS, BUMP = 0.85, 1.2, 2.26 -- they run into each other, it rolls at him, his back meets the stone
local BALL, MEET, END = 4.4, V(-2, 0, 3.5), V(-3.6, 0, -14.7) -- how big the ball is, where they meet, and where it has him
local STOOD, WALL = V(1, 0, -9.8), V(0.8, 0, -19.7)
local RUNS = { V(2.4, 0, 13.4), V(-17, 0, 9), V(14, 0, -4) } -- where the three come from: one from right beside the lens
local POPS = { -42, 45, -80, 28, -60, 36, -105, -25 } -- which way they look out of the ball: degrees from straight up, + = towards him

local function rolled(T)
	local u = span(T, ROLLS, BUMP)
	return u * u * (1.8 - 0.8 * u)
end
local function ballAt(T) -- the middle of the ball
	return MEET:Lerp(END, rolled(T)) + V(0, BALL - 0.5 + 0.5 * math.abs(math.sin(T * 11)), 0)
end
local function himAt(T)
	return STOOD:Lerp(WALL, rolled(T + 0.06))
end

local function scuffleFilm(w, kit)
	local K, st = SCUFFLE, w.St
	local cue, sound, cues = begin(w, kit, K, nil, ballAt(K.burst))
	w.bits = Instance.new("Folder")
	w.bits.Name = "Scuffle"
	w.bits.Parent = w.Folder
	local function bit(name, scale, color)
		return w.Cloud(name, CF(0, -300, 0), scale, color, w.bits)
	end
	w.wads, w.stars, w.dizzy = { { p = bit("Wad1", 0.56, WHITE), d = V() }, { p = bit("Wad2", 0.56, WHITE), d = V() } }, {}, {} -- two in the middle
	for i = 1, 16 do -- and the rest spread evenly over a ball
		local y = 1 - 2 * (i - 0.5) / 16
		local a, r = i * 2.4, math.sqrt(1 - y * y)
		table.insert(w.wads, { p = bit(if i % 2 == 0 then "Wad1" else "Wad2", 0.31 + 0.05 * (i % 3), WHITE), d = V(r * math.cos(a), y, r * math.sin(a)) })
	end
	for i = 1, 6 do
		w.stars[i] = { p = bit("Star", 0.24 + 0.05 * (i % 3), GOLD) }
	end
	for i = 1, 3 do
		w.dizzy[i] = bit("Star", 0.13, GOLD)
	end
	for i, from in RUNS do
		w.pets[i] = st.pvc.SpawnAerialPet(w.small, w.Space * CFrame.lookAt(from, MEET), 0, { Walk = true, GroundY = w.P(0, 0, 0).Y })
		if w.pets[i] then
			st.pvc.SetRevealAir(w.pets[i], false) -- they race on their legs
		end
	end
	local s, b = w.small.Scale, w.big.Scale
	w.mid = 0.5 * w.tall * s / b -- half as high as one of the three
	local boxes = boxesOf(w.pets[1], s)
	local head = headOf(boxes)
	local seat = SEATS[w.Data.SpeciesId]
	if not seat then -- the top of whatever is over the middle of its head
		local z = (head.Lo.Z + head.Hi.Z) / 2
		seat = V(0, 0, z)
		for _, x in boxes do
			if x.Lo.X < 0.15 and x.Hi.X > -0.15 and x.Lo.Z < z + 0.1 and x.Hi.Z > z - 0.1 then
				seat = V(0, math.max(seat.Y, x.Hi.Y), z)
			end
		end
	end
	w.seat = seat * b
	w.landAt = V(-1.6, 0, math.max(-14.2, -21 + b * reach(boxes, V(0, 0, 1), V(-1, 0, -1) * 99, V(1, 1, 1) * 99))) -- clear of the stone behind it

	for i = 1, 3 do
		sound(0.12 * i, "CloudTrot", { Pitch = 0.9 + 0.15 * i })
	end
	sound(0.1, "WhooshBy", { Land = 0.2, Volume = 0.7 })
	cue(CRASH, { Sfx = "Whack", Shake = { 0.9, 0.35 }, Do = function()
		local at = w.Space * MEET + V(0, 3, 0)
		w.FX.Puffs({ At = at, N = 6, R = 3, Out = 15, S0 = 0.03, S1 = 0.055, Life = 0.4, Color = WHITE, Flat = true })
		w.FX.Chunks({ At = at, N = 14, R = 1.5, Dir = V(0, 0.8, 0), Spread = 1, Speed = 42, Size = { 0.3, 0.8 }, Life = 0.9, G = 60, Colors = { GOLD, w.hot, WHITE } })
	end })
	sound(CRASH, "CloudHit")
	for i, t in { 1.05, 1.42, 1.8, 2.1, 2.5 } do
		sound(t, if i % 2 == 0 then "PetYelp" else "Whack", { Volume = 0.5, Pitch = 0.9 + 0.12 * i })
	end
	sound(ROLLS, "SwellRush", { Volume = 0.7 })
	cue(BUMP, { Sfx = "BodyThud", Shake = { 0.8, 0.3 }, Do = function()
		w.FX.Dust({ At = w.Space * (WALL + V(0, 0.5, -1)), N = 8, R = 1.5, Out = 8, S0 = 0.8, S1 = 2.4, Life = 0.7, Color = MARBLE, Alpha = 0.5 })
	end })
	sound(BUMP + 0.12, "TeethChatter", { Volume = 0.7 })
	sound(K.hold + 0.02, "FingerFlick")
	sound(K.hold + 0.06, "WhooshFast")
	cue(K.burst, { Do = function()
		local at = w.Space * w.landAt
		w.FX.Dust({ At = at, N = 14, R = 0.4 * w.wide, Out = 40, S0 = 2, S1 = 0.4 * w.tall, Life = 0.9, Color = w.day, Alpha = 0.55, Clear = V(0.4, 0, 0.9) })
	end })
	sound(K.burst + 0.05, "CloudShatter")
	sound(K.burst + 0.12, "ClothRush")
	cue(K.land, { Sfx = "BodyThud", Opts = { Pitch = 1.3 }, Shake = { 0.4, 0.2 } })
	sound(K.land + 0.1, "DizzyStars")
	sound(K.hero + 0.35, "PetJoy", { Pitch = 0.85 })
	sound(K.hero + 0.96, "ClothRush", { Volume = 0.6 })

	w.acts = { { 0, "cheer", CALLS, 0.05 }, { CRASH, "gasp", WHOA, 0.12 }, { BUMP - 0.04, "shield", FLAT, 0.1 }, { 2.48, "shield", POKES, 0.28 }, { K.hold + 0.04, "gasp", PULLED, 0.1 },
		{ K.burst, "gasp", FLUNG, 0.02 }, { K.land - 0.14, "gasp", SPLAT, 0.12 }, { K.hero - 0.25, "gasp", DAZED, 0.22 }, { K.hero + 0.6, "gasp", DOWN, 0.2 }, { K.hero + 1.02, "gasp", WHAT, 0.22 } }

	-- the lens runs along beside the ball and has him before it; the burst blows it back and down, and it swings round low beside the
	-- grown pet and looks up at them: its face half from the side, and his over its brow
	local top = w.landAt + V(0, w.seat.Y, -w.seat.Z)
	local high = math.clamp(w.seat.Y - b * head.Lo.Y, 3.3, 7.5) + 4.2 -- the pet's face and he on it
	local d = high / 0.6 -- both stand over the words
	local aim = w.seat.Y + 4.2 - 0.5 * high - 0.15 * d
	function w.lens(T)
		local t = math.min(T, K.burst)
		local c, h = ballAt(t - 0.08), himAt(t)
		local at = V(10.2 - 3.2 * (1 - smooth(span(T, 0, 0.9))), 2 + 1.2 * smooth(span(T, 0, 2.2)), c.Z + 10 + 6 * (1 - smooth(span(T, 0, 0.95))))
		local look = V(h.X, 4.6, h.Z):Lerp(V(c.X, 4.6, c.Z), 0.68)
		if T > K.burst then
			local u, v, e = 1 - math.exp(-26 * (T - K.burst)), smooth(span(T, K.burst + 0.3, K.hero)), smooth(span(T, K.hero - 0.3, K.Length))
			local way = math.rad(35 + 9 * e)
			at = at:Lerp(w.landAt + V(4.5, 2.2, (w.seat.Y + 12) / 1.093), u):Lerp(V(top.X, math.max(1.4, aim - 0.42 * d), top.Z) + d * V(math.sin(way), 0, math.cos(way)), v)
			look = look:Lerp(w.landAt + V(0, 0.5 * w.seat.Y + 5.6, 0), u):Lerp(V(top.X, aim, top.Z) - 0.2 * d * V(math.cos(way), 0, -math.sin(way)), v)
		end
		return at, look
	end
	local function cam()
		return w.Space * (w.lens(w.Film.T))
	end
	local function look()
		local _, at = w.lens(w.Film.T)
		return w.Space * at
	end
	-- one take: the cuts below only change the length of the lens, wide while it is blown back
	return film(w, kit, K, cues, {
		{ At = 0, Cam = cam, Look = look, Mm = 26, Hand = 0.35, Ease = "Linear", Grade = { Tint = Color3.fromRGB(226, 220, 255), Contrast = 0.12, Saturation = 0.05, In = 0.1 } },
		{ At = K.burst, Cam = cam, Look = look, Mm = { 26, 18 }, Hand = 0.35, Ease = "Out", Grade = { Tint = WHITE:Lerp(w.day, 0.25), Contrast = 0.1, Saturation = 0.14, In = 0.1 } },
		{ At = K.burst + 0.3, Cam = cam, Look = look, Mm = { 18, 20 }, Hand = 0.3, Ease = "InOut" },
		{ At = K.hero, Cam = cam, Look = look, Mm = 20, Hand = 0.3 },
	})
end

local function scuffleStep(w, film, dt)
	local T, K, kit, me, pvc = w.kit.strikes(w, film), w.K, w.kit, w.Me, w.St.pvc
	kit.sky(w, T, dt)
	local real, parts, cfs = film.Real, {}, {}
	local function put(p, cf)
		table.insert(parts, p)
		table.insert(cfs, cf)
	end
	-- the ball rolls and boils; at the press it takes him in, and at the burst it flies apart, to the sides, not over the picture
	local pull = span(T, K.hold + 0.04, K.burst - 0.02) ^ 2
	local c, gone = ballAt(math.min(T, K.burst)), math.max(0, T - K.burst)
	local press = smooth(span(T, BUMP, K.hold))
	c += V(0.4, 0, -0.5) * (press * math.sin(real * 17)) + (WALL - END) * (0.22 * pull)
	lights(w, T, c)
	local eye = w.lens(T)
	local ahead = (c - eye).Unit
	local right = ahead:Cross(V(0, 1, 0)).Unit
	local up = right:Cross(ahead)
	if T >= CRASH - 0.02 and gone < 1 then
		local grown = smooth(span(T, CRASH - 0.02, CRASH + 0.12))
		local turn = ANG(-(MEET - V(c.X, 0, c.Z)).Magnitude / BALL, 0, 0) * ANG(0, 5.5 * real, 0.9 * real)
		for i, a in w.wads do
			local dir = turn * a.d
			local at = c + dir * (grown * (BALL - 1.5 + 0.5 * math.sin(real * 9 + i * 1.7)))
			if gone > 0 then
				a.from = a.from or at
				a.way = a.way or (dir - ahead * (dir:Dot(ahead) - 0.2) + V(0.01, 0.3, 0)).Unit * (13 + 3 * (i % 4))
				at = a.from + a.way * (1 - math.exp(-11 * gone) + 0.4 * gone)
				a.p.Transparency = smooth(span(gone, 0.3 + 0.04 * (i % 5), 0.9))
			end
			if gone > 0 and i < 3 then -- the two in the middle would stand where the grown pet is
				at = V(0, -300, 0)
			end
			put(a.p, w.Space * CF(at) * turn * ANG(i, 2 * i, 0))
		end
		for i, a in w.stars do -- gold stars round its top, as after every hard knock
			local r = real * 5 + i * math.pi / 3
			local at = c + V((BALL - 0.6) * math.cos(r), 3.6 + 0.6 * math.sin(2 * r + i), (BALL - 0.6) * math.sin(r)) * grown
			if gone > 0 then
				a.from = a.from or at
				at = a.from + (a.from - c).Unit * (22 * (1 - math.exp(-7 * gone))) - V(0, 12 * gone * gone, 0)
				a.p.Transparency = smooth(span(gone, 0.6, 1))
			end
			put(a.p, w.Space * CF(at) * ANG(0, real * 4 + i, 0))
		end
	elseif gone >= 1 and w.wads[1] then
		for _, list in { w.wads, w.stars } do
			for _, a in list do
				a.p:Destroy()
			end
			table.clear(list)
		end
	end
	for i, m in w.pets do
		if T < CRASH then
			local from = RUNS[i]
			local to = MEET + (from - MEET).Unit * (0.5 * w.wide * w.small.Scale / w.big.Scale)
			local u = span(T, -0.1, CRASH)
			local at = from:Lerp(to, u * (0.75 + 0.25 * u))
			pvc.MoveRevealPet(m, w.Space * CFrame.lookAt(at, MEET), true)
			pvc.SetRevealGait(m, (at - from).Magnitude, true)
		else
			if not w.dizzy[m] then
				w.dizzy[m] = true
				pvc.SetRevealAir(m, true) -- its legs kick
			end
			-- one after the other looks out of it, head first or feet first, always with its face to the lens
			local n = real / 0.6 + i / 3
			local k, u = math.floor(n), n % 1
			local out, a, feet = smooth(span(u, 0, 0.2)) * (1 - smooth(span(u, 0.66, 0.86))), math.rad(POPS[(k * 3 + i) % #POPS + 1]), (k + i) % 3 == 0
			local way = up * math.cos(a) + right * math.sin(a)
			local stands = if feet then -way else way
			local at = c + way * (BALL - 0.9 - w.mid + (if feet then 1.9 else 3.2) * out)
			pvc.MoveRevealPet(m, w.Space * CFrame.fromMatrix(at, stands:Cross(ahead), stands, ahead) * ANG(0, 0, 0.17 * math.sin(real * 19 + i)) * CF(0, -w.mid, 0), true)
			shine(w, m, span(T, K.hold + 0.12, K.burst))
		end
	end
	if w.pet then
		shine(w, w.pet, 0.7 * (1 - span(T, K.burst + 0.02, K.burst + 0.12)))
		-- its head gives way when he comes down on it; later it looks up at him
		pvc.SetRevealPose(w.pet, "lean", 0.05, 8 * math.sin(math.pi * span(T, K.land, K.land + 0.35)) - 6 * smooth(span(T, K.hero + 0.6, K.hero + 0.9)))
		w.head = w.head or w.pet:FindFirstChild("Head", true) or w.pet:FindFirstChild("Body", true)
		w.sits = w.sits or w.head.CFrame:ToObjectSpace(w.pet:GetPivot() * CF(w.seat))
	end

	-- him
	local x = w.extra
	table.clear(x)
	me.Extra, me.Look = x, nil
	local function add(j, v)
		x[j] = (x[j] or V()) + v * math.rad(1)
	end
	if T < K.burst then
		local at = himAt(T)
		me.Feet = w.Space * CF(at:Lerp(c - V(0, 3, 0), pull)) * ANG(0, math.rad(194 - 55 * pull), 0)
		me.Grounded = pull == 0
		kit.own(me, x, w.acts, T)
		if T < CRASH then
			add("LArm", V(14 * math.sin(real * 15)))
			add("RArm", V(14 * math.sin(real * 15)))
		elseif T > ROLLS - 0.06 and T < BUMP - 0.06 then -- backwards, small quick steps, his hands before him; once he looks where he is going
			local a = (STOOD - at).Magnitude * math.pi / 1.7
			add("LLeg", V(30 * math.sin(a)))
			add("RLeg", V(-30 * math.sin(a)))
			add("LKnee", V(-24 * math.max(0, math.cos(a))))
			add("RKnee", V(-24 * math.max(0, -math.cos(a))))
			add("LArm", V(9 * math.sin(a)))
			add("RArm", V(-9 * math.sin(a)))
			add("Neck", V(0, 62 * math.sin(math.pi * span(T, 1.7, 2.15))))
		elseif T >= BUMP - 0.06 then
			local t = 1.8 * math.sin(real * 51) * (1 - pull)
			add("LKnee", V(2 * t))
			add("RKnee", V(-2 * t))
			add("Waist", V(0, 0, t))
			add("RArm", V(14 * span(T, K.hold, K.hold + 0.05) * (1 - pull)))
		end
	else -- thrown up with the burst, all arms and legs, and flat down on its head. How did he get here? He looks left, right, down over its brow
		local u = span(T, K.burst, K.land)
		local flat = smooth(span(u, 0.4, 1))
		me.Feet = w.head.CFrame * w.sits * CF(0, 20 * u * (1 - u) + 0.6 * math.sin(math.pi * span(T, K.land, K.land + 0.2)), 0) * ANG(0, math.rad(6 * flat), 0)
			* ANG(math.rad(-90 * flat - 16 * math.sin(math.pi * u)), 0, math.rad(48) * math.sin(math.pi * u) * math.cos(2.2 * u)) * CF(0, -2.4, 0.55)
		me.Grounded = false
		kit.own(me, x, w.acts, T)
		local d = 1 - span(T, K.hero, K.hero + 0.3)
		add("Neck", V(6 * math.sin(real * 7) * d, 0, 12 * math.cos(real * 7) * d))
		add("Neck", V(0, 56 * (smooth(span(T, K.hero + 0.1, K.hero + 0.24)) - 2 * smooth(span(T, K.hero + 0.34, K.hero + 0.5)) + smooth(span(T, K.hero + 0.58, K.hero + 0.7))), 0))
		for i, p in ipairs(w.dizzy) do -- three stars stay with him till he can think again
			local r = real * 5 + i * 2.09
			p.Transparency = smooth(span(T, K.hero + 0.7, K.hero + 0.95))
			put(p, if T < K.land or p.Transparency >= 1 then CF(0, -300, 0) else CF(me.Head.Position + V(1.6 * math.cos(r), 1.3 + 0.15 * math.sin(2 * r), 1.6 * math.sin(r))) * ANG(0, r, 0))
		end
	end
	me:Mode(if T < CRASH then "idle" elseif T < K.land then "flare" else "idle")
	local limp = smooth(span(T, K.land - 0.1, K.land + 0.15)) -- up there his wings hang down limp over both sides of its head, and jerk with the shrug
	if limp > 0 then
		local up = math.sin(math.pi * span(T, K.hero + 1.02, K.hero + 1.6))
		local b = { limp * (-32 + 18 * up), -2 * limp, (-40 + 12 * up) * limp, -34 * limp }
		me:Bend(b, b)
	end
	if #parts > 0 then
		workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

local Ways = {
	[2] = { Name = "The totem", Film = totemFilm, Step = totemStep, Clean = clean },
	[3] = { Name = "The scuffle", Film = scuffleFilm, Step = scuffleStep, Clean = clean },
}

return Ways
