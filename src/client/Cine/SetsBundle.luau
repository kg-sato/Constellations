--!nocheck
-- Cine/SetsBundle (owner, 2026-12-27: "Bundle should have a unique section / setting where its different from the other areas or atleast
-- the lighting is different"): the pet of a bundle he has bought. A round hall in the sky, ten arches of white blocks under a dome in
-- steps, the valley's cliffs outside, all of it in golden light: it falls in through the round window over the middle, and through every arch. No other film is in here.
-- A halo as high as he is falls through the window, lands on its edge and rolls once round him; he turns after it. It runs up
-- onto the round stone in the middle and settles like a coin, faster and faster, he bent over it with his hands on his knees. It lies: a
-- held breath, and light stands in it up to the window. Down in that light comes the pet, and lands inside the ring. Last picture: the halo
-- has risen round the two of them and hangs over their heads, he beside the pet, an arm round it; its card, and what else was in the bundle.
-- A pet with an entrance of its own (Cine/BossFilm, w.Part "after") has that first, and of this film the last picture.
-- data: Pets = { the pet }, Tiles = the rest. The short film (a second bundle in one session) begins with the halo on the stone.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local Client = script.Parent.Parent
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose"))
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local Kit = require(script.Parent:WaitForChild("SetsGift")).Kit -- the pet's card and how its light comes off, as in the gift's film

local Bundle = { Slot = "Bundle" }
local R, TX = FXKit.recipe, FXKit.T
local V, CF, ANG, rad, PI = Vector3.new, CFrame.new, CFrame.Angles, math.rad, math.pi
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, GOLD, SUN, CREAM = Color3.new(1, 1, 1), Color3.fromRGB(255, 206, 92), Color3.fromRGB(255, 226, 160), Color3.fromRGB(255, 236, 206)
local GONE = CF(0, -900, 0)

local FLOOR = 0.3 -- the floor's inlays where he walks
local STAND, STONE = V(0, FLOOR, 14), V(0, 1.6, -8) -- where he waits, and the round stone's top
local PEER = V(0, FLOOR, 5.2) -- before the stone
local ROUND, RING, TUBE = 10, 5, 0.62 -- how far from him it rolls, the halo's middle line, how thick it is
local WINDOW = V(0, 75, 0)
local LATITUDE = -24
local BOW = 4 / 3 * math.tan(PI / 16) -- how far an eighth of a circle bulges, drawn as one curved beam

do -- his poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	local P = BodyPose.POSES
	P.bdUp = { Waist = D(6), Neck = D(16), LArm = D(-6, 0, -22), RArm = D(-6, 0, 22), LElbow = D(16), RElbow = D(16), LLeg = D(6, 0, -6), RLeg = D(-6, 0, 6), LKnee = D(-6), RKnee = D(-4) }
	P.bdTurn = { RootDrop = V(0.06), Waist = D(-6), Neck = D(-8), LArm = D(26, 0, -46), RArm = D(26, 0, 46), LElbow = D(34), RElbow = D(34), LLeg = D(18, 0, -12), RLeg = D(4, 0, 12), LKnee = D(-26), RKnee = D(-18) }
	P.bdPeer = { RootDrop = V(0.2), Waist = D(-46), Neck = D(26), LArm = D(62, 0, 6), RArm = D(62, 0, -6), LElbow = D(18), RElbow = D(18), LLeg = D(48, 0, -10), RLeg = D(48, 0, 10), LKnee = D(-48), RKnee = D(-48) }
	P.bdLit = { Waist = D(12), Neck = D(20), LArm = D(10, 0, -64), RArm = D(10, 0, 64), LElbow = D(26), RElbow = D(26), LLeg = D(16, 0, -8), RLeg = D(-18, 0, 8), LKnee = D(-12), RKnee = D(-10) }
	P.bdWith = { Waist = D(4, 0, -6), Neck = D(8, 12, -6), LArm = D(30, 0, -72), RArm = D(-60, 30, 30), LElbow = D(16), RElbow = D(72), LLeg = D(4, 0, -12), RLeg = D(-4, 0, 10), LKnee = D(-6), RKnee = D(-4) }
end

-- key times in scene seconds: the halo at the window, on the floor, off its round, flat on the stone; the light, the pet comes and lands,
-- its card, the last picture, the other things. What the short film leaves out lies before 0
local WHOLE = { fall = 0.35, land = 1.3, off = 3.3, flat = 5.0, light = 5.25, come = 5.35, down = 7.05, hero = 7.5, word = 7.7, won = 8.3 }
local SHORT = { fall = -9, land = -9, off = -0.75, flat = 0.95, light = 1.15, come = 1.2, down = 2.5, hero = 2.9, word = 3.0, won = 3.4 }

function Bundle.Build(w)
	local S = { shaft = {} }
	w.Prop("HeavenFloor", CF())
	for i = 0, 9 do -- ten pillars, and between them ten arches
		w.Prop("HeavenPillar", ANG(0, rad(36 * i), 0) * CF(0, 0.3, 40))
		w.Prop("HeavenArch", ANG(0, rad(36 * i + 18), 0) * CF(0, 0.3, 40 * math.cos(rad(18))))
	end
	w.Prop("HeavenDome", CF())
	w.Prop("HeavenPerch", CF(STONE.X, 0, STONE.Z))
	S.halo = {}
	for _, p in Sets.Parts(w.Prop("HeavenHalo", GONE)) do
		table.insert(S.halo, { p = p, size = p.Size, rel = (w.Space * GONE):ToObjectSpace(p.CFrame) })
		if string.find(p.Name, "Glow") then -- white-hot at its inmost edge, gold where it touches the ring
			p.Color = if string.find(p.Name, "Deep") then Color3.fromRGB(255, 176, 52) elseif string.find(p.Name, "Mid") then Color3.fromRGB(255, 224, 140) else Color3.fromRGB(255, 252, 240)
		end
	end
	S.shine = { part = Instance.new("Part"), ends = {}, beams = {} } -- its soft light, drawn: the graphics level gives the metal none on a phone
	local shine = S.shine
	shine.part.Name, shine.part.Size, shine.part.Transparency, shine.part.CFrame = "HaloShine", V(1, 1, 1), 1, w.Space * GONE
	shine.part.Anchored, shine.part.CanCollide, shine.part.CanQuery, shine.part.CanTouch, shine.part.CastShadow, shine.part.Parent = true, false, false, false, false, w.Folder
	for i = 1, 8 do
		shine.ends[i] = Instance.new("Attachment")
		shine.ends[i].Parent = shine.part
	end
	for i = 1, 8 do
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1, b.Texture = shine.ends[i], shine.ends[i % 8 + 1], TX.beamSoft or ""
		b.TextureMode, b.TextureLength, b.TextureSpeed, b.Segments, b.FaceCamera = Enum.TextureMode.Stretch, 1, 0, 8, true
		b.LightEmission, b.LightInfluence, b.Color, b.Transparency, b.Parent = 1, 0, ColorSequence.new(Color3.fromRGB(255, 206, 110)), NumberSequence.new(0.45), shine.part
		shine.beams[i] = b
	end
	S.under = w.Light(17) -- and what of it falls on the floor
	S.under.Color = Color3.fromRGB(255, 210, 120)
	-- outside: golden clouds as far as one sees, and the green cliffs of the hub's own valley in them
	w.Sea(-30, 4, CREAM, 2)
	for _, c in { { 20, 300, 0.8 }, { 118, 280, 0.7 }, { 200, 310, 0.85 }, { 285, 280, 0.75 } } do
		for _, p in Sets.Parts(w.Prop("ValleyCliff", ANG(0, rad(c[1]), 0) * CF(0, 50, c[2]), c[3])) do
			p.CastShadow = false -- its shadows are in its colours
		end
	end
	for i = 0, 9 do -- light falls in through every arch and lies on the floor before it
		local a = rad(36 * i + 18)
		local out, tall = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a))
		local b = w.Flow({ From = out * 60 + V(0, 52, 0), To = out * 17 + V(0, 0.6, 0), Side = tall, W0 = 13, W1 = 17, Tex = TX.godray or TX.beamSoft, Tile = 90, Speed = 0.02 + 0.01 * (i % 3), Alpha = 0.66, Fade = 1 })
		b.Color = ColorSequence.new(SUN)
	end
	for i, c in { { 0, 0, 13, 26 }, { 5, 4, 7, 15 }, { -6, 3, 6, 17 } } do -- and always a soft shaft from the window
		local b = w.Flow({ From = WINDOW + V(c[1], 8, 0), To = V(1.4 * c[1], 0.6, -4 + c[2]), W0 = c[3], W1 = c[4], Tex = TX.godray or TX.beamSoft, Tile = 120, Speed = 0.03 * i, Alpha = 0.76, Fade = 0.9 })
		b.Color = ColorSequence.new(SUN)
	end
	for i, c in { { 0, 11, 10 }, { 3.4, 5, 5 }, { -3.4, 5, 5 } } do -- the light that stands in the ring
		S.shaft[i] = w.Flow({ From = STONE + V(c[1], 0.2, 0), To = V(0.6 * c[1], WINDOW.Y + 10, STONE.Z), W0 = c[2], W1 = 1.5 * c[2], Tex = if i == 1 then TX.beamSoft else TX.godray or TX.beamSoft, Tile = 100, Speed = 0.25 + 0.1 * i, Alpha = if i == 1 then 0.45 else 0.3, Fade = 0.7 })
		S.shaft[i].Color = ColorSequence.new(CREAM, SUN)
	end
	S.light = w.Light(60)
	S.light.Color = SUN
	return S
end

-- where the halo is at scene second T, and how it lies: its middle, the way it rolls (ps), how upright it stands (90 = on its edge, 0 = flat), its size
local TURNS = 1.08 -- how often it goes round him
local function haloAt(w, T)
	local K = w.K
	if T < K.land then -- through the window, faster and faster, onto its edge
		local u = span(T, K.fall, K.land)
		local th = PI - 2 * PI * TURNS
		return V(ROUND * math.sin(th), 0, STAND.Z + ROUND * math.cos(th)):Lerp(WINDOW * V(1, 0, 1), (1 - u) ^ 1.3) + V(0, FLOOR + RING + TUBE + (WINDOW.Y + 14) * (1 - u * u), 0), th, 90, 1
	elseif T < K.off then -- once round him; it still hops a little at first
		local q = T - K.land
		local u = q / (K.off - K.land)
		local th = PI - 2 * PI * TURNS * (1 - u)
		local lean = 14 * smooth(4 * u) * smooth(4 * (1 - u))
		local hop = 2.6 * math.abs(math.sin(PI * math.min(q / 0.5, 1))) + 0.7 * math.abs(math.sin(PI * span(q, 0.5, 0.8)))
		return STAND + V(math.sin(th), 0, math.cos(th)) * (ROUND - RING * math.sin(rad(lean))) + V(0, hop + RING * math.cos(rad(lean)) + TUBE, 0), th, 90 - lean, 1
	end
	-- the other way round the stone, closer and closer, up over its edge, and down like a coin
	local u = span(T, K.off, K.flat)
	local a = -(2.5 * (K.flat - K.off) * u + 17 * u ^ 4)
	local far = (STAND.Z - ROUND - STONE.Z) * (1 - u) ^ 1.5
	local up = 90 * (1 - u ^ 2.6)
	local base = FLOOR + (STONE.Y - FLOOR) * smooth(span(far, 11.4, 9.4) * 1)
	local at = V(STONE.X, 0, STONE.Z) + V(math.sin(a), 0, math.cos(a)) * far + V(0, base + RING * math.sin(rad(up)) + TUBE, 0)
	if T > K.hero - 0.1 then -- it grows wide enough for both of them, rises round them, and closes a little once it is over their heads
		local grow, rise = smooth(span(T, K.hero - 0.1, K.hero + 0.22)), smooth(span(T, K.hero + 0.1, K.hero + 0.95))
		return STONE + V(w.mid * grow, TUBE + (w.over - TUBE) * rise, 0), a + PI + 0.5 * (T - K.hero), 14 * rise * (1 + 0.16 * math.sin(2.2 * T)), 1 + (w.clear - 1) * grow - (w.clear - w.wide) * smooth(span(T, K.hero + 0.7, K.hero + 1.15))
	end
	return at, a + PI, up, 1
end

local function putHalo(w, T)
	local at, turn, up, k = haloAt(w, T)
	local rise = T >= w.K.hero - 0.1
	-- hanging over them it leans to the lens, and does not swing that lean round with its turn
	local cf = w.Space * CF(at) * (if rise then ANG(rad(90 - up * 0.9), 0, 0) else ANG(0, turn, 0) * ANG(rad(90 - up), 0, 0))
	w.haloAt = at
	for _, h in w.Set.halo do
		h.p.Size = h.size * V(k, k, 1 + 0.4 * (k - 1))
		h.p.CFrame = cf * CF(h.rel.Position * k) * h.rel.Rotation
	end
	local S = w.Set
	S.shine.part.CFrame = cf
	if S.shine.k ~= k then
		S.shine.k = k
		local r = 4.15 * k
		for i, e in S.shine.ends do
			local a = i * PI / 4
			e.CFrame = CF(math.cos(a) * r, math.sin(a) * r, 0) * ANG(0, 0, a + PI / 2)
			local b = S.shine.beams[i]
			b.Width0, b.Width1, b.CurveSize0, b.CurveSize1 = 2.6 * k, 2.6 * k, BOW * r, BOW * r
		end
	end
	S.under.Parent.Position = w.Space * V(at.X, math.max(math.min(at.Y - RING * math.sin(rad(up)), STONE.Y + 9), FLOOR) + 1.6, at.Z)
	S.under.Brightness = 0.9
end

function Bundle.Film(w)
	local K, me, FX, st, d = if w.Short then SHORT else WHOLE, w.Me, w.FX, w.St, w.Data
	w.K, w.pets, w.flash = K, {}, 0
	local all = {}
	for _, p in d.Pets or {} do
		if type(p) == "table" and type(p.SpeciesId) == "string" and #all == 0 then
			all[1] = p
			local rp = table.clone(p)
			local real, shape = Sets.PetWidth(rp), Sets.PetShape(rp)
			local mean = math.sqrt(real * shape.Y)
			rp.Scale = (tonumber(rp.Scale) or 1) * math.min(9.4 / mean, 11 / math.max(real, shape.Y))
			w.pets[1] = { rp = rp, src = p, box = Kit.measure(st, rp), color = Sets.RarityColor(p.Rarity) }
		end
	end
	local pet = w.pets[1]
	local b = pet and pet.box or { half = 4, low = 0, tall = 8, ahead = 3 }
	local color = pet and pet.color or GOLD
	-- the last picture: the pet a little right of the stone's middle, he left of it, close enough for his hand to lie on it
	local out = math.min(b.half, 6.2)
	w.to = V(1.6, STONE.Y - b.low, STONE.Z)
	w.beside = V(w.to.X - out - 1.6, STONE.Y, STONE.Z + 1.2)
	w.mid = (w.to.X + out + w.beside.X - 1.6) / 2
	w.wide = math.max(1.1, 0.42 * (w.to.X + out - w.beside.X + 3) / RING)
	w.clear = math.max(w.wide, (math.max(math.abs(w.beside.X - w.mid) + 2.2, w.to.X + out - w.mid) + 0.4) / (RING - 0.95)) -- past his shoulders and its sides
	w.over = math.max(b.tall - b.low, 6.4) + 1.6 + 0.2 * RING * w.wide -- its near side hangs lower

	local cues, shots = {}, {}
	local function cue(t, o)
		if t >= 0 then
			o.At = t
			table.insert(cues, o)
		end
	end
	local function sound(t, key, opts)
		cue(t, { Sfx = key, Opts = opts })
	end
	local function shot(t, o)
		if t >= 0 then
			o.At = t
			table.insert(shots, o)
		end
	end
	sound(0, "BedTemple")
	if w.Part ~= "after" then
		sound(0, "CueWonder", { Land = K.light })
	end
	sound(K.fall, "GiftFall", { Land = K.land - K.fall, Volume = 0.35, Pitch = 1.5 })
	cue(K.land, { Sfx = "CrystalRing", Opts = { Pitch = 0.8 }, Shake = { 0.6, 0.3 }, Do = function()
		local at = w.Space * (haloAt(w, K.land) * V(1, 0, 1) + V(0, FLOOR, 0))
		FX.Burst("BundleTouch", function()
			return FXKit.layers(R.embers(18, 34), R.twinkles(12))
		end, at + V(0, 0.6, 0), GOLD, 1)
		FX.Dust({ At = at + V(0, 0.4, 0), N = 12, R = 1, Out = 18, S0 = 1, S1 = 4, Life = 0.9, Color = CREAM, Alpha = 0.55 })
	end })
	sound(K.land + 0.5, "RingChime", { Volume = 0.5 })
	sound(K.land + 0.3, "Whirl", { Volume = 0.35, For = K.off - K.land })
	for i, u in { 0.3, 0.5, 0.65, 0.76, 0.85, 0.92, 0.97 } do -- it rattles as a coin does, quicker and higher
		sound(K.off + (K.flat - K.off) * u, "RingChime", { Volume = 0.3 + 0.03 * i, Pitch = 0.8 + 0.09 * i })
	end
	cue(K.flat, { Sfx = "BodyThud", Opts = { Volume = 0.4, Pitch = 1.4 }, Shake = { 0.3, 0.2 } })
	sound(K.flat - 0.02, "Hush", { For = K.light - K.flat, To = 0.1 })
	cue(K.light, { Sfx = "HitMagic", Shake = { 1.1, 0.5 }, Do = function()
		w.flash = 1
		w.Flash(CREAM, 0.16)
		FX.Burst("BundleLight", function()
			return FXKit.layers(R.embers(40, 70), R.twinkles(22), Sets.Flutter(TX.feather, 22, 1.5, 34, CREAM))
		end, w.Space * (STONE + V(0, 1.5, 0)), GOLD, 1)
		FX.Ring({ At = w.Space * (STONE + V(0, 0.4, 0)), R0 = 5, R1 = 34, Sec = 0.8, H = 5, Color = GOLD })
	end })
	sound(K.light, "ChoirSwell", { Volume = 0.9 })
	sound(K.come + 0.2, "WingFlapBig", { Volume = 0.6 })
	sound(K.come + 0.9, "WingFlapBig", { Volume = 0.5 })
	cue(K.come, { Keep = true, Do = function()
		if pet and not pet.m then
			pet.m = st.pvc.SpawnAerialPet(pet.rp, w.Space * (CF(w.to) + V(0, 60, 0)) * ANG(0, PI, 0), 0, { Walk = true, GroundY = w.P(0, STONE.Y, 0).Y })
			if pet.m then -- in its own colours: a shape of light was not to be seen in all that light
				st.pvc.SetRevealAir(pet.m, true)
			end
		end
	end })
	cue(K.down, { Keep = true, Do = function()
		if pet and pet.m then
			st.pvc.SetRevealAir(pet.m, false)
			st.pvc.SetRevealPose(pet.m, "hop")
		end
	end })
	cue(K.down, { Sfx = "LandingBoom", Opts = { Volume = 0.6 }, Shake = { 0.8, 0.3 }, Do = function()
		FX.Dust({ At = w.Space * (STONE + V(0, 0.4, 0)), N = 14, R = 3, Out = 20, S0 = 1.5, S1 = 5, Life = 0.9, Color = CREAM, Alpha = 0.55 })
		FX.Burst("BundleDown", function()
			return FXKit.layers(R.embers(20, 34), R.twinkles(12), Sets.Flutter(TX.feather, 14, 1.4, 30, CREAM))
		end, w.Space * (STONE + V(0, 2, 0)), color, 1)
	end })
	sound(K.hero, "SparkleRise")
	-- the right of the picture is the pet's card and, under it, what else he bought
	local won, step = d.Tiles or {}, 0.3
	local named = math.max(Kit.who(w, cue, K.word, all), K.won + step * (math.min(#won, 4) - 1) + 1.2)
	if #won > 0 then
		cue(K.won, { Keep = true, Do = function()
			st.cine.Won(won, step)
		end })
	end
	cue(named, { Sfx = "Fanfare", Opts = { Volume = 0.6 }, Do = function()
		if pet and pet.m then
			st.pvc.SetRevealPose(pet.m, "stand")
			st.pvc.SetRevealPose(pet.m, "hop")
		end
		FX.Burst("BundleCheer", function()
			return FXKit.layers(Kit.paper(30, GOLD, WHITE), R.twinkles(12))
		end, w.Space * (STONE + V(w.mid, 1, -9)), GOLD, 1) -- (behind them)
	end })
	sound(named + 0.1, "PetJoy", { Volume = 0.6 })
	w.named = named

	local warm = { Tint = Color3.fromRGB(255, 243, 216), Contrast = 0.08, Saturation = 0.1, In = 0.1 }
	local function halo(dy)
		return function()
			return w.Space * (haloAt(w, w.Film.T) + V(0, dy or 0, 0))
		end
	end
	-- 1: low on the floor behind him: up to the window, and down with what falls through it
	shot(if w.Short then -1 else 0, { Cam = { V(11, 1.8, 31), V(8.5, 2.6, 28) }, Look = function()
		return w.Space * V(0, 42, -4):Lerp(haloAt(w, w.Film.T), smooth(span(w.Film.T, 0.2, K.land)))
	end, Mm = { 17, 19 }, Hand = 0.2, Ease = "InOut", Grade = warm })
	-- 2: before him, low: it rolls once between us and him and once behind him, the arches with it
	shot(K.land + 0.35, { Cam = { V(-15, 2.4, 1), V(-17, 3.4, 8) }, Look = { STAND + V(0, 5, 0), STAND + V(1, 4.4, -2) }, Mm = 22, Hand = 0.25, Ease = "InOut" })
	-- 3: over the stone from behind it: the ring settles, his face bent down to it
	shot(math.max(K.off + 0.55, 0), { Cam = { V(-8.6, 6, -21.5), V(-5.4, 6.6, -19.5) }, Look = { V(0.4, 3.6, -5), V(0, 3.9, -3) }, Mm = { 29, 36 }, Hand = 0.2, Ease = "InOut", Grade = warm })
	-- 4: from the floor beside them, he left, the stone right: the light stands up to the window and the pet comes down in it
	shot(K.light, { Cam = { V(18, 1.2, 0.5), V(16, 1.8, -0.5) }, Look = function()
		local at = if pet and w.petAt then w.petAt + V(0, 0.45 * b.tall, 0) else V(0, 26, STONE.Z)
		return w.Space * V(0, math.clamp(at.Y, 6, 15), -2.4)
	end, Mm = { 16, 19 }, Hand = 0.25, Ease = "InOut" })
	-- 5: the two of them under the halo, left of the card
	local top = STONE.Y + w.over + 0.3 * RING * w.wide + 0.8
	local size = workspace.CurrentCamera.ViewportSize
	local across = size.X / math.max(size.Y, 1)
	local half = 0.5 * (w.to.X + out - w.beside.X) + 3.4
	local near, aim = Sets.Frame({ Eye = 4.2, Mm = 24, Top = top, Front = b.ahead, Near = 5, FeetAt = 0.86, TopAt = 0.13, From = math.max(16, half * 24 / 12 / (0.6 * across)) })
	local shift = 0.19 * across * 0.5 * near -- the group stands in the left two thirds
	shot(K.hero, { Cam = { V(w.mid - 5, 3, STONE.Z + near + 2), V(w.mid + 1, 4.2, STONE.Z + near) }, Look = V(w.mid + shift, aim, STONE.Z), Mm = 24, Ease = "Out", Hand = 0.15, Grade = { Tint = Color3.fromRGB(255, 246, 226), Contrast = 0.06, Saturation = 0.12, In = 0.4 } })

	local track = { { -99, "stand", 0.01 } }
	for _, k in { { 0, if w.Short then "bdPeer" else "bdUp", 0.02 }, { K.land - 0.1, "bdTurn", 0.2 }, { K.off + 0.7, "bdPeer", 0.4 }, { K.light + 0.04, "bdLit", 0.2 }, { K.hero, "bdWith", 0.02 }, { named + 0.05, "cheer", 0.2 }, { named + 0.8, "bdWith", 0.35 } } do
		if k[1] >= 0 then
			table.insert(track, k)
		end
	end
	local length = named + 1.5
	return {
		Length = length, Settle = math.max(K.word + 0.4, length - 2), From = if w.Part == "after" then K.hero else nil, Shots = shots, Cues = cues, Track = track,
		Look = { Sky = 11, Turn = 180, Haze = CREAM, Cloud = CREAM, Light = { ClockTime = 12.6, Brightness = 1.3, ExposureCompensation = -0.2, FogEnd = 9000, Ambient = Color3.fromRGB(126, 98, 70), OutdoorAmbient = Color3.fromRGB(150, 120, 88),
			AtmosphereDensity = 0.24, AtmosphereColor = Color3.fromRGB(255, 226, 168), AtmosphereDecay = Color3.fromRGB(226, 160, 88) } },
		Start = function()
			w.lat = Lighting.GeographicLatitude
			Lighting.GeographicLatitude = LATITUDE
			FX.Air({ tex = TX.feather or TX.twinkle, Box = V(70, 50, 70), rate = 12, life = NumberRange.new(3, 5), size = FXKit.seq({ 0.6, 0.9, 0.7 }, 0.3), alpha = FXKit.fade(0.1, 0.15, 0.6), speed = NumberRange.new(1, 4), accel = V(0, -1.6, 0), light = 0.3,
				spin = NumberRange.new(-60, 60), spread = Vector2.new(180, 180), color = ColorSequence.new(CREAM) })
			me:Mode("idle")
		end,
	}
end

function Bundle.Step(w, film, dt)
	local K, me, T, S, st = w.K, w.Me, film.T, w.Set, w.St
	w.flash = math.max(0, w.flash - 1.6 * dt)
	putHalo(w, T)

	local lit = smooth(span(T, K.light, K.light + 0.2)) * (1 - 0.6 * smooth(span(T, K.down, K.hero)))
	for i, b in S.shaft do
		b.Enabled = lit > 0
		if lit > 0 then
			local wide = (if i == 1 then 11 else 5) * lit * (1 + 0.06 * math.sin(3 * T + 2 * i) + 0.5 * w.flash)
			b.Width0, b.Width1 = wide, 1.5 * wide
		end
	end
	S.light.Parent.Position = w.Space * (if T < K.hero then STONE + V(0, 7, 5) else V(w.mid - 2, 9, STONE.Z + 13))
	S.light.Brightness = 0.3 + 0.5 * lit + 0.5 * w.flash

	local pet = w.pets[1]
	if pet and pet.m and T < K.down + 0.05 then -- down in the light, slower and slower, once round
		local u = span(T, K.come, K.down)
		local e = 1 - (1 - u) ^ 2.1
		w.petAt = w.to + V(-w.to.X * (1 - span(T, K.hero - 0.1, K.hero)), 62 * (1 - e), 0)
		st.pvc.MoveRevealPet(pet.m, w.Space * CF(w.petAt) * ANG(0, PI + (if w.Calm then 0 else 2 * PI * (1 - e)), 0), true)
	elseif pet and pet.m and T >= K.hero and not w.set then
		w.set, w.petAt = true, w.to
		st.pvc.MoveRevealPet(pet.m, w.Space * CF(w.to) * ANG(0, PI - 0.2, 0), true)
	end

	-- him: he looks up, turns after it as it rolls round him, goes to the stone after it, and stands beside the pet at the end
	local x = {}
	local h = w.haloAt
	if T < K.hero then
		local go = smooth(span(T, K.off + 0.15, K.off + 0.95))
		local at = STAND:Lerp(PEER, go)
		local d = (if T >= K.off + 0.1 then STONE else h) - at
		local want = math.atan2(-d.X, -d.Z)
		if T < K.land then
			want = 0
		end
		w.yaw = w.yaw or want
		w.yaw += ((want - w.yaw + PI) % (2 * PI) - PI) * (1 - math.exp(-7 * dt))
		local back = 1.6 * smooth(span(T, K.light, K.light + 0.25)) -- the light sets him back a step
		me.Feet = w.Space * CF(at + V(0, 0, back)) * ANG(0, w.yaw, 0)
		if go > 0 and go < 1 then -- his steps
			local a = 11 * (T - K.off)
			x.LLeg, x.RLeg = V(0.5 * math.sin(a)), V(-0.5 * math.sin(a))
		elseif T > K.land and T < K.off then -- small steps on the spot
			local a = 13 * (T - K.land)
			x.LLeg, x.RLeg = V(0.22 * math.sin(a)), V(-0.22 * math.sin(a))
		end
		me.Look = w.Space * (if T >= K.come and w.petAt then w.petAt + V(0, 4, 0) elseif T < K.land then V(h.X, math.min(h.Y, 40), h.Z - 8) else h)
	else
		me.Feet = w.Space * CF(w.beside) * ANG(0, PI + 0.16, 0) -- towards the lens
		me.Look = if T > K.hero + 0.3 and T < K.hero + 1.3 then w.Space * h elseif T < w.named then w.Space * (w.to + V(0, 5, 3)) else nil
	end
	me.Extra = x
	me:Mode(if T >= K.light and T < K.hero then "flare" else "idle")
	local fold = if T >= K.hero then { 6, 40, -8, 30 } else nil -- not before the pet
	me:Bend(fold, fold)
end

function Bundle.Clean(w)
	Kit.leave(w, UDim2.fromScale(0.42, 0))
	if w.lat then
		Lighting.GeographicLatitude, w.lat = w.lat, nil
	end
	w.Me:Bend(nil, nil)
	for _, p in w.pets or {} do
		if p.m then
			w.St.pvc.RemoveRevealPet(p.m)
			p.m = nil
		end
	end
	for _, b in w.Set.shaft do
		b.Enabled = false
	end
end

return Bundle
