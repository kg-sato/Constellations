--!nocheck
-- Cine/FusionWays (2026-12-24, docs/FILM_VARIETY.md section 10): the two other short stories of a merge. They take turns with the
-- comets of Cine/SetsFusion on the same set, which hands over its own tools (kit).
-- 2 "The totem": the three pets jump onto each other's backs, the tower tips over on him, he holds it up with his hands and his
-- shoulder. At his press it goes together like an accordion, the grown pet shoots up out of the light and comes down right beside him; he
-- hides in his wings, looks out, sees it, and leans back as in an armchair. The lens only goes up and down.
-- 3 "The raising" (owner, 2026-12-27, of the scuffle that was here: "Short 3 isnt that well made, too goofy"): he stands in the middle, a
-- pet before each of the three winged stones. He lifts his hands, slowly, as if the air had a weight, stones float up round him, and one pet
-- after the other turns to light and runs into the ring under his feet. At his press he throws both arms up and what he has called rises
-- out of the ring under him: he goes up on it, stands there with his wings wide open over the broken storm, and sends it on with one arm.
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local QteUI = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("QteUI"))
local Shine = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("Shine"))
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

-- a pet turns to light and back: a = how much of it. Its own shapes stay to be seen in it, a white-hot heart burns before them, and it stands
-- in a glow of its colour (filled to the full it was a yellow cut-out)
local function shine(w, m, a)
	local h = m:FindFirstChild("Silhouette")
	w.glows = w.glows or {}
	local g = w.glows[m]
	if a <= 0 then
		if h then
			w.St.pvc.SetRevealSilhouette(m, false)
		end
		if g then
			g.back.Destroy()
			g.heart.Destroy()
			w.glows[m] = nil
		end
		return
	end
	local body = m:FindFirstChild("Body", true) or m.PrimaryPart
	if not h then
		w.St.pvc.SetRevealSilhouette(m, true, w.hot:Lerp(WHITE, 0.75))
		h = m:FindFirstChild("Silhouette")
		h.FillColor = w.hot:Lerp(WHITE, 0.45)
	end
	if not g and body then
		local size = m:GetExtentsSize()
		local far, near = math.max(size.X, size.Y, size.Z), (workspace.CurrentCamera.CFrame.Position - body.Position).Unit
		local k = if m == w.pet then 0.4 else 1 -- the grown one stands in the burst's own light, and he right before it
		g = { back = Shine.Halo(body, { Color = w.hot, Size = 1.9 * far, Alpha = 0.6 * k, Offset = near * -0.4 * far }), heart = Shine.Halo(body, { Color = w.hot:Lerp(WHITE, 0.7), Size = 0.85 * far, Alpha = 0.5 * k, Star = m ~= w.pet, Offset = near * 0.6 * far }) }
		w.glows[m] = g
	end
	h.FillTransparency, h.OutlineTransparency = 1 - 0.62 * a, 1 - a
	if g then
		g.back.Show(a)
		g.heart.Show(a * a * (0.85 + 0.15 * math.sin(40 * w.Film.Real)))
	end
end

local function plain() -- the burst without its feathers: where the lens is near, one of them filled half the picture
	return FXKit.layers(Sets.Core(44, 26), R.embers(46, 90), R.twinkles(24))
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
		FX.Burst(if w.plain then "FusionPlain" else "FusionBurst", if w.plain then plain else kit.breaks, c, w.sizeColor, 1 + 0.25 * p)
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
			return FXKit.layers(R.twinkles(14), R.embers(18, 30))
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
local SHUT, WIDE, REST = { -4, -72, 0, -30 }, { -14, 10, -16, 14 }, { -14, 50, -24, 36 } -- his wings round him, open, at rest: see Actor:Bend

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
	w.nod = math.clamp(math.deg((b * head.Lo.Y - 5) / math.max(-b * head.Lo.Z, 1)), 0, 6) -- how far it bows to him
	w.float = 0
	w.room = math.min(b * reach(boxes, V(-1, 0, 0), V(-1, -1, -1) * 99, V(1, 1, 1) * 99), 5.5) + 2.2 -- it stands so far to the right of him: over him he hid it, and it him
	w.landAt = V(w.room, 0, SEAT.Z - 2)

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
			return w.P(0.45 * w.room, 1.8 + 2.4 * smooth(span(T, K.burst, K.burst + 0.4)) + (over - 1.9) * smooth(span(T, K.burst + 0.42, K.land + 0.1)), SEAT.Z + far)
		end, Look = function()
			local T = w.Film.T
			local rise = smooth(span(T, K.burst, K.burst + 0.3)) * (1 - smooth(span(T, K.burst + 0.42, K.land)))
			return w.P(0.45 * w.room + 1.2 * rise, 3.4 + 4.6 * rise, SEAT.Z - 4)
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
			pvc.MoveRevealPet(w.pet, w.Space * CF(at) * TURNED * ANG(0, -0.38 * v, 0) * ANG(math.rad(-14 * math.sin(math.pi * u) + 16 * math.sin(math.pi * v)), 0, 0), true)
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
		add("Neck", V(14 * smooth(span(T, K.hero + 0.76, K.hero + 0.94)), 58 * l, 0))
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

------------------------------------------------------------------------------------------------------------ 3: the raising

-- where he stands on each creature: the part, how far to its right, how high and how far back (its front is -Z), at the size Normal, and
-- how many degrees his legs are apart there
local SEATS = {}
-- SEATS, written by tools/art/raise_seats.py
for id, on, x, y, z, apart in string.gmatch([[
	AlienJelly=Body,0,7.06,-0.16,4 AmbrosiaBee=Head,0,6.66,-1.66,4 AngelCapybara=Head,0,10.62,-1.82,4 AriesRam=Head,0,10.02,-2.66,14 AshVulture=Head,0,6.56,-1.51,14
	AstroCat=Body,0,4.46,-0.66,4 AuroraStag=Head,0,9.01,-1.46,4 AuroraWyrm=Head,0,18.33,-1.31,4 BalloonPiglet=Body,0,4.15,-1.84,14 BeamCow=Head,0,7.13,-2.91,4
	BlazePanda=Body,0,5.91,-0.78,14 BlizzardTitan=Body,-2.31,12.15,-0.39,4 BlossomSloth=Head,1.8,8.17,-1.54,4 BubblePuffer=Body,0,7.02,-1,4 BygoneDodo=Head,0,7.1,-1.6,14
	CapricornSeagoat=Head,0,9.63,-1.05,14 CinderSalamander=Head,0,4.25,-3.4,14 CircuitCobra=Head,0,7.61,-0.4,14 ClockworkCuckoo=Head,0,5.98,-1.22,4 CloudPuppy=Body,0,3.65,1.65,4
	CloudSlime=Crown,0,5.79,-0.8,4 CloverLadybug=Head,0,2.89,-0.31,14 CoilSnail=Shell,0,2.89,-0.14,4 CometTadpole=Head,0,3.75,-3.52,4 CoralFlamingo=Body,0,8.14,0.71,14
	CosmicLion=Body,0,6.17,2.52,14 CraterGolem=Head,0,7.01,-0.64,4 CrownQuetzal=Body,-0.53,6.84,1.46,4 CrystalWhale=Body,0,3.94,1.56,4 CyberAlien=Head,-0.34,7.83,-0.36,4
	DawnFalcon=Body,-2.66,7.1,0.97,4 DaybreakSunfish=Body,0,8.09,-0.75,4 DeepjawCroc=Head,0,5.21,-3.03,14 DewdropCapybara=Body,0,5.07,-0.77,14 DialTriceratops=Body,0,5.4,2.82,14
	DipperPelican=Head,0,6.54,-0.27,4 DuneCamel=Body,0,7.02,1.21,4 DustArmadillo=Body,0,4.99,0.13,14 EarthdiverBeaver=Head,0,5.26,-3.93,4 EmberWyrm=Head,-0.51,8.82,-1.71,4
	EpochMammoth=Head,0,7.13,-0.21,4 FrostMammoth=Body,0,6.24,1.32,4 FrostYeti=Head,0,6.95,-0.51,14 FrozenHydra=Head,0,14.6,0.37,4 FruitbeakToucan=Head,0,7.67,-1.21,14
	GalaxyShark=Body,0,4.12,-2.5,14 GlacierOx=Body,0,4.44,4.01,14 GoldenRobin=Head,0,5.58,-1.5,4 GravitonHippo=Head,0,6.71,-2.06,14 GumdropFrog=Head,0,3.87,-1.34,4
	HalcyonKingfisher=Body,0,4.9,1.22,4 HarlequinShrimp=Body,0,4.76,2,14 HeraldRooster=Body,0,3.54,0.72,4 HerculesBeetle=Body,0,4.68,1.93,14 HollyCardinal=Head,-0.64,4.81,-2.21,14
	HopliteBoar=Body,0,6.16,4.08,14 HoverBot=Body,0,5.16,0.37,4 IcefallKoi=Head,0,6.1,-5.21,4 KaleidoChameleon=Head,0,5.52,-3.13,14 KrampusRam=Body,0,6.06,1.41,4
	LanceSwordfish=Body,0,8.36,-0.17,14 LanternFirefly=Body,0,7.83,0.76,4 LaserPanther=Body,0,4.17,-1.99,4 LavaTortoise=Head,0,5.85,-4.59,4 LeafsailAnt=Head,0,4.7,-2.29,14
	LightningGriffin=Body,0,3.3,0.45,4 LoomSpider=Body,0,6.08,-1.37,4 LunaMoth=Body,0,5.25,0.57,14 LunarWolf=Body,0,6.91,-1.34,14 LureAngler=Body,0,5.82,0.17,14
	MagmaHound=Body,0,6.35,-2.86,14 MarbleCerberus=Head,0,10.89,-4.6,4 MechaDog=Head,0,6.19,-1.7,4 MeteorManta=Body,0,2.17,-0.69,4 MillenniumCrane=Body,0,5.84,0.9,4
	MoonRabbit=Head,-0.78,6.28,-1.23,4 NebulaDragon=Body,0,5.23,0.27,14 NectarHummingbird=Head,0,8.52,1.35,4 NeonAxolotl=Body,0,2.72,1.18,14 NovaCaterpillar=Head,0,6.09,-1.79,4
	OracleDolphin=Body,0,8.74,-1.14,4 OrbitDrone=Body,0,5.61,-0.36,4 ParadoxPtero=Head,0,7.7,-2.79,4 PendulumAnkylo=Body,0.41,4.12,-2.16,4 PhotonMantis=Head,-0.81,7.62,-2.25,14
	PiscesTwins=Head,-0.86,7.73,-4.57,4 PlanetOtter=Head,0,7.33,-2.52,4 PlasmaRex=Head,0,9.17,-2.91,14 PolarisBear=Head,0.45,8.49,0.04,4 PrismFox=Body,0,3.52,1.74,4
	QuasarPangolin=Body,0,7.71,0.3,4 RadarBat=Head,0,4.26,-1.69,4 RadiantLlama=Body,0,7.6,3.41,14 RainbowPegasus=Body,0,3.88,0.94,4 RelicPlesio=Roof,0,7.89,0.82,14
	RimeWolf=Body,0,3.85,2.03,14 RingletSeal=Body,0,4.12,0,14 RunetailSquirrel=Head,0,5.05,-4.59,4 SabreCub=Body,0,8.92,-2.62,4 SapdropGecko=Head,0,7.35,-3.45,14
	SaucerSquid=Crown,0,8.51,-1.63,14 ScorpioScorpion=TailL2,0,8.1,-0.95,14 SeleneSwan=Body,0.47,4.04,1.02,4 SherbetMacaw=Head,0,6.58,-3.18,4 SingularitySerpent=Body,-1.61,7.37,1.54,4
	SirenManatee=Body,0,14.02,0.86,4 SkyChick=Body,0,2.64,1.34,4 SkyUnicorn=Body,0,3.3,2.25,14 SlumberKoala=Head,0,4.95,0.6,4 SnowLeopard=Body,0,5.34,-3.66,4
	SnowOwlKnight=Head,0,5.87,-1.63,14 SnowPenguin=Head,0,7.81,-0.17,4 SparkWolf=Body,0,5.05,-1.21,4 SpectrumGlider=Head,0,6.08,-3.63,4 SpiralNautilus=Body,0,10.66,2.33,4
	StarHamster=Head,0,6.75,-0.48,4 StarclawCrab=Body,0.73,2.91,-0.96,4 StarhopKangaroo=Body,-1.03,8.12,-1.54,14 StarlightPhoenix=Head,0,9.48,-0.12,4 StaticHedgehog=Head,0,3.77,-1.89,14
	StormDragon=Body,0,4.48,0.47,14 SunScarab=Body,0,7.4,3.68,14 SunbaskIguana=Head,1.11,9.17,-5.35,4 SunfurMonkey=Mane,0.56,8.37,-1.33,4 SunrayLionfish=Head,0,6.09,-4.27,4
	SunrisePeacock=Body,0,3.33,0.73,4 TaurusBull=Body,0,4.71,2.78,14 TempestRhino=Head,0,4.96,-1.44,4 TeslaEel=Head,0,6.27,-1.1,14 ThunderOwl=Head,0,4.87,0.29,4
	TidepoolPlatypus=Body,0,5.34,-0.55,4 TwinkleSeahorse=Neck,-0.69,6.17,0.82,14 UmbraRaven=Head,0,8.96,-1.62,4 VoidKitsune=Body,0,4.34,1.27,4 VortexOctopus=Head,0,8.45,0.63,4
	VoyagerAlbatross=Head,0,5.57,-1.59,4 WindBunny=Head,0,5.7,-1.27,14 WishingStarfish=Head,0,9.41,-0.72,4 ZenithGiraffe=Head,0,9.87,-0.9,4 ZephyrDragonfly=Head,0,5.96,-2.49,14
	ZeusEagle=Head,0,8.32,-1.46,4
]], "(%w+)=(%w+),([-%d.]+),([-%d.]+),([-%d.]+),(%d+)") do
	SEATS[id] = { On = on, At = V(tonumber(x), tonumber(y), tonumber(z)), Apart = tonumber(apart) }
end

-- his own poses, degrees: his head bowed, his hands offered, the weight in them, the throw, going up on it, over all of it, and "go"
local BOWED = { Waist = V(-10), Neck = V(-24), LArm = V(2, 0, -14), RArm = V(2, 0, 14), LElbow = V(12), RElbow = V(12), LLeg = V(4, 0, -13), RLeg = V(-4, 0, 13), LKnee = V(-6), RKnee = V(-4) }
local OFFERS = { Waist = V(2), Neck = V(6), LArm = V(24, 0, -34), RArm = V(24, 0, 34), LElbow = V(34), RElbow = V(34), LLeg = V(10, 0, -16), RLeg = V(2, 0, 16), LKnee = V(-18), RKnee = V(-12) }
local WEIGHS = { RootDrop = V(0.14), Waist = V(-8), Neck = V(14), LArm = V(44, 0, -62), RArm = V(44, 0, 62), LElbow = V(58), RElbow = V(58), LLeg = V(34, 0, -22), RLeg = V(22, 0, 22), LKnee = V(-62), RKnee = V(-50) }
local THROWS = { Waist = V(16), Neck = V(22), LArm = V(152, 0, -36), RArm = V(152, 0, 36), LElbow = V(6), RElbow = V(6), LLeg = V(-4, 0, -14), RLeg = V(2, 0, 14), LKnee = V(-4), RKnee = V(-4) }
local BORNE = { RootDrop = V(0.12), Waist = V(-14), Neck = V(16), LArm = V(-10, 0, -66), RArm = V(-10, 0, 66), LElbow = V(20), RElbow = V(20), LLeg = V(36, 0, -20), RLeg = V(28, 0, 20), LKnee = V(-62), RKnee = V(-54) }
local STANDS = { Waist = V(12), Neck = V(2), LArm = V(-16, 0, -32), RArm = V(-16, 0, 32), LElbow = V(18), RElbow = V(18), LLeg = V(4, 0, -16), RLeg = V(-4, 0, 16), LKnee = V(-4), RKnee = V(-4) }
local SENDS = { Waist = V(2, 14), Neck = V(4, -10), LArm = V(-40, 0, -30), RArm = V(88, 0, 38), LElbow = V(40), RElbow = V(2), LLeg = V(-12, 0, -14), RLeg = V(26, 0, 12), LKnee = V(-6), RKnee = V(-32) }

local RAISE = { spiral = 0.3, core = 2.75, hold = 3.1, burst = 3.32, land = 3.8, hero = 4.5, Length = 6.9 }
local TAKEN = { 1.8, 0.95, 2.15 } -- when each of the three turns to light: the one beside the lens first
local FROM = 15.5 -- how far from the middle they stand, each before its stone
local GO = 1.15 -- so long after K.hero his arm sends it on

local function raiseFilm(w, kit)
	local K, st, FX = RAISE, w.St, w.FX
	w.plain = true
	local cue, sound, cues = begin(w, kit, K, nil, V(0, 6, -10)) -- behind him
	w.at = {}
	for i, gem in kit.Gems do
		w.at[i] = (gem * V(1, 0, 1)).Unit * FROM
		w.pets[i] = st.pvc.SpawnAerialPet(w.small, w.Space * CFrame.lookAt(w.at[i], V()), 0, { Walk = true, GroundY = w.P(0, 0, 0).Y })
		if w.pets[i] then
			st.pvc.SetRevealAir(w.pets[i], false)
		end
	end
	local s, b = w.small.Scale, w.big.Scale
	local boxes = boxesOf(w.pets[1], s)
	w.spot = SEATS[w.Data.SpeciesId] or { On = "Body", At = V(0, tonumber(w.pets[1]:GetAttribute("SeatY")) or 0, 0), Apart = 14 } -- newer than the table
	w.seat = w.spot.At * b + V(0, 0.35, 0) -- (his soles are 0.2 under his feet, and it breathes: they were in its back)
	w.landAt = V(w.seat.X, 0, math.max(w.seat.Z, -21 + b * reach(boxes, V(0, 0, 1), V(-1, 0, -1) * 99, V(1, 1, 1) * 99))) -- clear of the stone behind it
	w.home = V(0, 0, w.landAt.Z - w.seat.Z) -- he stands where that spot will be

	for i, t in TAKEN do
		sound(t, "SpiritCall", { Volume = 0.45, Pitch = 0.8 + 0.12 * i })
		for j = 1, 2 do -- sparks leave it while it turns
			cue(t + 0.17 * j, { Do = function()
				FX.Burst("FusionTurn", function()
					return FXKit.layers(R.embers(12, 16), R.twinkles(6))
				end, w.Space * (w.at[i] + V(0, 2 + 0.35 * w.tall * s / b, 0)), w.hot, 0.8)
			end })
		end
		cue(t + 0.5, { Sfx = "CrystalRing", Opts = { Pitch = 0.8 + 0.2 * i }, Shake = { 0.4, 0.3 }, Do = function()
			local from = w.Space * (w.at[i] + V(0, 3 + 0.3 * w.tall * s / b, 0))
			w.lit[i] = 1
			if w.pets[i] then
				st.pvc.RemoveRevealPet(w.pets[i])
				w.pets[i] = nil
			end
			FX.Burst("FusionGem", function()
				return FXKit.layers(Sets.Core(14), R.embers(16, 30), R.twinkles(12))
			end, from, w.hot, 1)
			FX.Stream({ From = function()
				return from
			end, To = function()
				return w.Space * (w.home + V(0, 0.4, 0))
			end, N = 26, Sec = 0.45, Over = 0.4, Arc = 3, R = 2.2, Size = { 0.4, 1.2 }, Near = 20, Colors = { w.hot, WHITE }, Glow = true })
		end })
	end
	for i = 0, 6 do -- what lies on the marble floats up round him, more and more of it
		cue(1.1 + 0.28 * i, { Do = function()
			FX.Chunks({ At = w.Space * (w.home + V(0, 0.3, 0)), N = 3 + i, R = 8, Dir = V(0, 1, 0), Spread = 0.25, Speed = 5 + i, G = -10 - 2 * i, Drag = 0.2, Size = { 0.3, 0.8 + 0.08 * i }, Near = 14, Life = 1.1, Colors = { MARBLE, WHITE, w.hot } })
		end })
	end
	sound(0.9, "Charge", { Volume = 0.6, For = K.hold - 0.9 })
	sound(K.hold + 0.02, "WhooshBig")
	sound(K.burst + 0.06, "StoneRise")
	cue(K.land, { Sfx = "LandingBoom", Shake = { 1.5, 0.6 }, Do = function()
		local at = w.Space * (w.landAt * V(1, 0, 1))
		w.quake = 1
		FX.Ring({ At = at, R0 = 12, R1 = 70, Sec = 0.7, H = 8, Color = w.sizeColor })
		FX.Dust({ At = at + V(0, 0.6, 0), N = 16, R = 0.4 * w.wide, Out = 34, S0 = 2, S1 = 0.4 * w.tall, Life = 0.9, Color = w.day, Alpha = 0.55, Clear = V(0.2, 0, 1) })
	end })
	sound(K.land + 0.05, "WingUnfurl")
	cue(K.hero + GO, { Sfx = "WingFlapBig", Shake = { 1.1, 0.5 }, Do = function()
		w.Me:Flap(1.6)
		if w.pet then
			st.pvc.SetRevealPose(w.pet, "perk")
		end
		FX.Ring({ At = w.Space * (w.landAt + V(0, 0.7 * w.tall, 0)), R0 = 10, R1 = 90, Sec = 0.8, H = 9, Color = w.day, Floor = false })
	end })
	sound(K.hero + GO + 0.05, "PetJoy", { Pitch = 0.62, Volume = 0.9 })

	w.acts = { { 0, "stand", BOWED, 0.01 }, { 0.55, "awe", OFFERS, 0.7 }, { 1.5, "fallBrace", WEIGHS, 1.1 }, { K.hold + 0.02, "cheer", THROWS, 0.1 }, { K.burst + 0.03, "cheer", BORNE, 0.16 },
		{ K.land + 0.12, "heroRise", STANDS, 0.4 }, { K.hero + GO - 0.12, "heroRise", SENDS, 0.18 } }

	-- how the last picture stands: its face and he on it, over the words
	local top = math.max(w.seat.Y + 8.6, w.tall + 0.6) -- his open wings, or its horns if they are higher
	local rows = top + 1 - w.seat.Y + math.clamp(w.seat.Y - b * headOf(boxes).Lo.Y, 3.6, 8)
	local d = rows / 0.62
	local aim = top - 0.5 * rows - 0.12 * d
	local stormy = { Tint = Color3.fromRGB(222, 214, 255), Contrast = 0.16, Saturation = 0, In = 0.1 }
	return film(w, kit, K, cues, {
		-- 1: low past the shoulder of one of them: he in the middle, the storm round him
		{ At = 0, Pace = 1.15, Cam = { w.at[2] + V(-2.6, 2.6, 13), w.at[2] + V(-4, 2.3, 10.5) }, Look = { V(2.4, 5.6, 0), V(2, 5, 0) }, Mm = { 23, 25 }, Hand = 0.2, Ease = "InOut", Grade = stormy },
		-- 2: before him on the ground: the weight in his hands, the light that runs in under him
		{ At = 1.45, Pace = 1.1, Cam = { w.home + V(10.5, 1.4, 18), w.home + V(6.6, 1.1, 13) }, Look = { w.home + V(-5.4, 5, 0), w.home + V(-2.6, 5.2, 0) }, Mm = 22, Hand = 0.35, Ease = "InOut" },
		-- 3: the lens is thrown back and looks up as he goes up on it
		{ At = K.burst, Cam = { w.landAt + V(4, 1.6, 1.5 * w.tall + 8), w.landAt + V(7, 2, 1.8 * w.tall + 10) }, Look = { V(0, 0.45 * w.seat.Y + 3, 0), V(0, 0.62 * w.seat.Y + 4, 0) }, Mm = 21, Hand = 0.4, Ease = "Out",
			Grade = { Tint = WHITE:Lerp(w.day, 0.25), Contrast = 0.1, Saturation = 0.14, In = 0.1 } },
		-- 4: up along its side to him: from there its head is not before his face
		{ At = K.hero, Pace = 1.1, Cam = { V(0.36 * d, math.max(1.6, aim - 0.4 * d), w.home.Z + 0.8 * d), V(0.6 * d, aim, w.home.Z + 0.78 * d), V(0.74 * d, aim + 0.12 * d, w.home.Z + 0.74 * d) }, Look = { V(0, aim - 1.6, w.home.Z), V(0, aim, w.home.Z) }, Mm = 20, Hand = 0.2, Ease = "Out" },
	})
end

local function raiseStep(w, film, dt)
	local T, K, kit, me, pvc = w.kit.strikes(w, film), w.K, w.kit, w.Me, w.St.pvc
	kit.sky(w, T, dt)
	lights(w, T, w.home + V(0, -5, 0))
	for i, m in w.pets do -- each stands and looks at him, then turns to light and leaves the ground
		local u = span(T, TAKEN[i], TAKEN[i] + 0.5)
		pvc.MoveRevealPet(m, w.Space * CFrame.lookAt(w.at[i], V()) * CF(0, 3 * u * u, 0) * ANG(0, 1.4 * u * u, 0), true)
		shine(w, m, smooth(u))
	end
	local up = 1 - (1 - span(T, K.burst, K.land)) ^ 2.4
	if w.pet then -- out of the ring, light first
		if up < 1 or not w.up then
			w.up = up >= 1
			pvc.MoveRevealPet(w.pet, w.Space * CF(w.landAt - V(0, 0.92 * w.seat.Y * (1 - up), 0)) * TURNED, true)
		end
		shine(w, w.pet, 1 - span(T, K.burst + 0.05, K.burst + 0.2))
		-- it gives a little as it stands, lifts its head to him, and bows forward when he sends it on
		local go = T - K.hero - GO
		pvc.SetRevealPose(w.pet, if go > 0 then "perk" else "lean", 0.05, 5 * math.sin(math.pi * span(T, K.land, K.land + 0.4)) - 5 * smooth(span(T, K.land + 0.3, K.hero + 0.4)))
		w.head = w.head or w.pet:FindFirstChild(w.spot.On, true) or w.pet:FindFirstChild("Body", true)
		w.sits = w.sits or w.head.CFrame:ToObjectSpace(w.pet:GetPivot() * CF(w.seat))
	end

	-- him
	local x = w.extra
	table.clear(x)
	me.Extra, me.Look = x, nil
	if T < K.burst or not w.head then
		me.Feet = w.Space * CF(w.home) * TURNED -- his face to the lens
	else -- up on it, upright however it holds itself
		local on = w.head.CFrame * w.sits
		me.Feet = CF(on.Position) * w.Space.Rotation * TURNED
	end
	me.Grounded = true
	kit.own(me, x, w.acts, T)
	if T < K.hold then -- the weight of it goes through him
		local k = 1.6 * span(T, 1.5, K.hold)
		local a = V(k * math.sin(film.Real * 47)) * math.rad(1)
		x.LArm, x.RArm, x.Waist = x.LArm + a, x.RArm - a, x.Waist + 0.5 * a
	end
	local close = V(0, 0, 15 - w.spot.Apart) * math.rad(1) * smooth(span(T, K.land, K.hero)) -- his feet as near each other as its back wants them
	x.LLeg, x.RLeg = (x.LLeg or V()) + close, (x.RLeg or V()) - close
	me:Mode(if T < 0.8 then "idle" elseif T < K.hold then "charge" elseif T < K.hero + GO then "flare" else "train")
end

local Ways = {
	[2] = { Name = "The totem", Film = totemFilm, Step = totemStep },
	[3] = { Name = "The raising", Film = raiseFilm, Step = raiseStep },
}

return Ways
