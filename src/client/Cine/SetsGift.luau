--!nocheck
-- Cine/SetsGift (2026-12-21, docs/FILM_PLAN.md row 6): special delivery. A gift the size of a house falls out of the sky like a
-- meteor, past the lens and through the holes of three rings of cloud, while he looks up from a floating meadow. Ribbon chutes snap
-- open, it lands and shakes the island, a ribbon drops into his hand. He pulls: the ribbons whip away in huge arcs, the lid flies,
-- the four walls fall open round its floor, and what stood in the light leaps over the lens to his side. No cloud is in its way: it
-- and its chutes keep over 110 studs from the nearest.
-- Data: { Skin = "Gift" | "Grand", Pets, Tiles }: the three rarest pets are on the set, the rarest comes last; every pet gets its card.
-- A gift's pet is given, not rolled: it has no odds, so its rarity is the word. Tiles = what else was in the box.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local Gift = { Slot = "Gift" }

local R, TX = FXKit.recipe, FXKit.T
local V, CF, rad = Vector3.new, CFrame.new, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, CLOUD, LAMP = Color3.new(1, 1, 1), Color3.fromRGB(246, 243, 253), Color3.fromRGB(255, 236, 208)
local SKINS = { Gift = { Color3.fromHex("#C24BFF"), Color3.fromHex("#FFD34A") }, Grand = { Color3.fromHex("#FFC93A"), Color3.fromHex("#EE4A5E") } }
local SPOT, STAND = V(0, 0, -20), V(-5, 0, 44) -- where it lands (its walls fall 36 studs out), and where he waits
local DECKS = { { 900, 206, 1.25 }, { 660, 206, 1.25 }, { 420, 252, 1.5 } } -- the rings of cloud it falls through: height, radius, size
local SEA = -150 -- the highest heads of the cloud sea; whatever stands on the horizon ends above them
local CLOTH = FXKit.tex("vfx_ribbon_strip") or TX.beamSoft
-- a ribbon is SPANS curved beams end to end and the two points of its cut end. The first one ends in his fist at HELD of its way,
-- the rest hangs loose from it
local STRANDS, SPANS = 4, 6
local HELD = (SPANS - 1) / SPANS
local TURF = { Color3.fromRGB(96, 200, 84), Color3.fromRGB(62, 150, 70), Color3.fromRGB(150, 104, 70), Color3.fromRGB(255, 180, 220) }
local DUST, PETAL = Color3.fromRGB(240, 246, 236), Color3.fromRGB(255, 186, 222)

local FRONT = -0.3 -- the front wall falls so long before the burst: it is down when time slows, or it stands before the lens all through it
local WHOLE = { pass = 0.7, down = 1.3, look = 2.4, chute = 3.6, land = 5.1, grab = 5.8, pull = 6.8, burst = 7.8, snap = 8.1, leap = 8.5, cut = 9.4, arrive = 9.46, hero = 9.6, word = 9.8, won = 10.4, named = 12.1, Length = 14.4 }
local SHORT = { pass = -9, down = -9, look = -9, chute = -0.6, land = 0.8, grab = 1.15, pull = 1.35, burst = 2.2, snap = 2.45, leap = 2.75, cut = 3.55, arrive = 3.61, hero = 3.7, word = 3.75, won = 4.1, named = 5.1, Length = 6.8 }

function Gift.Build(w)
	local S = { walls = {}, chutes = {}, cloth = {}, strands = {}, wrap = {}, rib = {} }
	local function skin(m)
		for _, p in Sets.Parts(m, "TintWrap") do
			table.insert(S.wrap, p)
		end
		for _, k in { "TintRib", "TintKnot" } do
			for _, p in Sets.Parts(m, k) do
				table.insert(S.rib, p)
			end
		end
		return m
	end
	w.Prop("GiftIsle", CF())
	S.low = { w.Prop("GiftFlowers", CF()) } -- with the horizon: too small to be seen from over the decks
	for i = 1, 4 do
		S.walls[i] = skin(w.Prop("GiftWall", CF()))
	end
	-- the lid is a hair wider than the walls it closes over: in one plane their faces flicker
	S.floor, S.lid, S.bow = skin(w.Prop("GiftFloor", CF())), skin(w.Prop("GiftLid", CF(), 1.006)), skin(w.Prop("GiftBow", CF()))
	S.star = Sets.Parts(S.floor, "GlowStar") -- in the seal under it
	for i = 1, 4 do
		local m = skin(w.Prop("GiftChute", CF()))
		local c = { m = m, parts = {} }
		for _, p in Sets.Parts(m) do
			table.insert(c.parts, { p = p, size = p.Size, rel = (w.Space:Inverse() * p.CFrame) })
		end
		S.chutes[i] = c
	end
	-- az = degrees to the right of where he looks (-Z), r = studs from where it lands
	local function round(az, r, y)
		return CF(SPOT + V(math.sin(rad(az)) * r, y, -math.cos(rad(az)) * r)) * CFrame.Angles(0, -rad(az), 0)
	end
	local clouds = {}
	local function cloud(name, cf, scale, color)
		table.insert(clouds, w.Cloud(name, cf, scale, color or CLOUD))
	end
	for d, c in DECKS do -- four banks round its way: the lens falls through the hole too
		for i = 1, 4 do
			cloud("Bank", round(90 * i + 25 * d, c[2], c[1] + 13 * ((i * 2 + d) % 3 - 1)), V(c[3], c[3] * (0.9 + 0.22 * ((i + d) % 3)), c[3]))
		end
	end
	S.sea = w.Sea(SEA, 6.8, CLOUD, 2, V(-450, 0, -580)) -- more of it on the side the lens looks to
	-- the sky round the meadow: clouds that tower out of the sea, and between them what stands on the horizon
	for i, c in { { -58, 1000, 1.5 }, { 9, 1150, 1.25 }, { 62, 1050, 1.7 }, { 122, 1000, 1.4 }, { -138, 1080, 1.6 } } do
		cloud(if i % 2 == 0 then "Tower2" else "Tower1", round(c[1], c[2], SEA + 4 + 170.2 * c[3]), c[3])
		table.insert(S.low, clouds[#clouds])
	end
	w.Drift(clouds, 0.6)
	table.insert(S.low, w.Prop("FarPeak", round(-15, 1560, SEA + 58)))
	w.Band({ At = SPOT + V(0, 400, 0), R = 1750, H = 520, Lean = CFrame.Angles(0.03, 0, 0.02), Tex = Sets.CLOUDS, Speed = 40, Glow = 0.2 }).Set(CLOUD:Lerp(WHITE, 0.3), 0.7)
	w.Prop("FarTemple", round(37, 720, 60))
	w.Prop("FarTemple", round(162, 1000, 104), 1.1) -- over his head, when the lens looks at him from below
	w.Prop("FarWings", round(-172, 1500, SEA + 62))
	for i, c in { { 0.42, 210, 24 }, { 0.55, 330, 40 } } do -- the sun comes in slanting between the clouds
		w.Flow({ From = V(c[1] * 900, 620, -640), To = V(c[1] * 900 - 420, -140, -c[2]), W0 = c[3], W1 = 5 * c[3], Tex = TX.godray or TX.beamSoft, Tile = 900, Speed = 0.02 * i, Alpha = 0.72, Fade = 1 }).Color = ColorSequence.new(Color3.fromRGB(255, 240, 214))
	end
	for j = 1, STRANDS do
		local r = { beams = {}, ends = {}, points = {} }
		for i = 1, SPANS + 2 do
			local b = w.Flow({ From = V(), To = V(0, 1, 0), W0 = 3, Side = V(1, 0, 0), Tex = CLOTH, Speed = 0 })
			b.TextureMode, b.TextureLength, b.LightEmission, b.Segments = Enum.TextureMode.Stretch, 1, 0, if i > SPANS then 1 else 6
			if i > SPANS then -- the two points have ends of their own
				table.insert(r.points, b.Attachment0)
				table.insert(r.points, b.Attachment1)
			else
				if i > 1 then
					b.Attachment0:Destroy()
					b.Attachment0 = r.ends[i]
				end
				r.ends[i], r.ends[i + 1] = b.Attachment0, b.Attachment1
			end
			r.beams[i] = b
			table.insert(S.cloth, b)
		end
		S.strands[j] = r
	end
	S.tufts = {} -- beds of flowers close to the last lens: without a front the meadow under the two was one flat green
	for i, k in { 0.5, 0.46, 0.42, 0.45 } do
		S.tufts[i] = w.Prop("GiftTuft", CF(), k)
	end
	for i, b in { { -36, 78, 0.5 }, { 26, 84, -0.3 }, { 50, 70, -0.8 } } do -- great flowers on the rim behind him, one at each side of his face
		w.Prop("GiftTuft", CF(b[1], 0, b[2]) * CFrame.Angles(0, b[3] + (if i % 2 == 0 then math.pi else 0), 0), 2)
	end
	S.glow = w.Light(60)
	S.shafts = {} -- the light that stands in the box when it opens
	for i, a in { { 0, 0 }, { -34, 8 }, { 31, 12 }, { -15, -14 }, { 17, -10 } } do
		local dir = CFrame.Angles(0, 0, rad(-a[1])) * CFrame.Angles(rad(a[2]), 0, 0) * V(0, 1, 0)
		S.shafts[i] = w.Flow({ From = SPOT + V(0, 1, 0), To = SPOT + dir * 130, W0 = 8, W1 = 44, Tex = TX.godray or TX.beamSoft, Tile = 130, Speed = 0.12 + 0.05 * i, Alpha = 0.35, Fade = 1 })
		S.shafts[i].Enabled = false
	end
	return S
end

-- the gift's height over the meadow at scene second T, and how it leans
local function fall(K, T)
	if T < K.chute then
		return 150 + 330 * (K.chute - T)
	elseif T < K.land then
		local s = 1 - span(T, K.chute, K.land)
		return 150 * s * (1 + 0.7 * s) / 1.7
	end
	local s = span(T, K.land, K.land + 0.42)
	return 5 * math.sin(math.pi * s) * (1 - s * 0.4) -- one heavy bounce
end

local function frameOf(w, T)
	local K = w.K
	local y = fall(K, T)
	local sway = if T < K.chute then 0.16 * math.sin(T * 7) else 0.2 * math.sin((T - K.chute) * 4.6) * (1 - smooth(span(T, K.land - 0.35, K.land)))
	local hop = if T > K.land and T < K.land + 0.42 then 0.06 * math.sin(math.pi * 2 * span(T, K.land, K.land + 0.42)) else 0
	local spin = if T < K.chute then (K.chute - T) * 1.5 else 0
	-- it strains against its ribbon before it opens
	local shake = if T > K.pull and T < K.burst then 0.02 * math.sin(T * 70) else 0
	return CF(SPOT + V(0, y + 0.6, 0)) * CFrame.Angles(0, spin, 0) * CFrame.Angles(sway * 0.6 + hop, 0, sway + shake)
end

-- point s (0..1) of ribbon j, set space
local function ribbon(w, T, j, s, box)
	local K = w.K
	local top = box * V(0, 50, 0)
	if T < K.land then
		local long = if T < K.chute then 96 else 30
		local a = 5 * s + T * 9 + j * 1.57
		return top + V(math.sin(a) * 9 * s + math.sin(j * 1.57) * 8 * s, long * s, math.cos(a * 0.9) * 9 * s + math.cos(j * 1.57) * 8 * s)
	end
	local a = j / STRANDS * math.pi * 2 + 0.6
	local rest
	if j == 1 then -- into his hand
		local down = smooth(span(T, K.land + 0.1, K.grab))
		local hand = w.hand or (STAND + V(1, 3.4, -1.2))
		local tight = smooth(span(T, K.pull, K.pull + 0.16))
		local u, since = math.min(s / HELD, 1), math.max(T - K.pull, 0)
		local slack, jolt = (1 - tight) * math.sin(math.pi * u), tight * math.exp(-5 * since) * math.sin(math.pi * u) * math.sin(u * 13 + since * 44) -- his jerk runs up the cloth
		local e = (s - HELD) / (1 - HELD) -- the loose end
		rest = top:Lerp(top:Lerp(hand, u) + V(3 * math.sin(u * 8 + T * 2) * slack + 0.6 * jolt, 1.7 * jolt - 11 * slack, 0), down * 0.999 + 0.001)
		if e > 0 then
			rest += V(-0.5 + 0.7 * math.sin(T * 3.1), -3, 0.5 * math.sin(T * 2.3) + 2.2 * tight) * e
		end
	else
		rest = top + V(math.sin(a) * 25 * s, -30 * s * s - 1, math.cos(a) * 25 * s)
	end
	local e = span(T, K.burst, K.burst + 1.15)
	if e <= 0 then
		return rest
	end
	-- loose: it whips out and up in a great arc and flutters down
	local o = 1 - (1 - e) ^ 3
	local r = (16 + 92 * s) * o
	local b = a + 2.6 * o * (0.4 + s) + 1.2 * math.sin(4 * s - 7 * e)
	local out = SPOT + V(math.sin(b) * r, 40 + (62 * math.sin(math.pi * math.min(1, 0.25 + 0.85 * s)) * o - 74 * e * e) * (0.5 + 0.5 * s), math.cos(b) * r)
	return rest:Lerp(out, smooth(e * 5))
end

-- lays ribbon j as cloth: one smooth curve through its joints, its flat side carried from joint to joint and slowly turned
local function drape(w, T, j, box)
	local r, K = w.Set.strands[j], w.K
	local before = ribbon(w, T, j, 0, box)
	local at, flat = before, V(1, 0, 0)
	local tight, free = smooth(span(T, K.pull, K.pull + 0.16)), smooth(span(T, K.burst, K.burst + 0.3))
	for i = 0, SPANS do
		local s = i / SPANS
		local after = if i < SPANS then ribbon(w, T, j, (i + 1) / SPANS, box) else at * 2 - before
		local way = after - before
		way = if way.Magnitude > 0.01 then way.Unit else V(0, 1, 0)
		flat -= way * flat:Dot(way)
		flat = if flat.Magnitude > 0.05 then flat.Unit else way:Cross(V(0, 0, 1)).Unit
		local held = if j == 1 then 1 - free else 0 -- the one he pulls narrows to his fist and hangs quieter
		local wide = 3 - 1.8 * held * math.min(s / HELD, 1) ^ 2
		-- pulled tight it turns its flat side to the lens beside him
		local turn = (0.9 - 0.6 * held) * math.sin(4.2 * s + 1.7 * T + 1.6 * j) + free * (4 * s + 3 * (T - K.burst)) + 1.3 * held * tight
		local cf = CFrame.fromMatrix(at, way, flat) * CFrame.Angles(turn, 0, 0)
		r.ends[i + 1].CFrame = cf
		if i > 0 then
			r.beams[i].Width1 = wide
		end
		if i < SPANS then
			local b, arm = r.beams[i + 1], (after - at).Magnitude / 3
			b.Width0, b.CurveSize0, b.CurveSize1 = wide, arm, arm
		else -- the swallow-tail
			local q = wide / 4
			for k, side in { 1, -1 } do
				local b = r.beams[SPANS + k]
				r.points[2 * k - 1].CFrame, r.points[2 * k].CFrame = cf * CF(0, side * q, 0), cf * CF(wide * 0.75, side * q * 1.9, 0)
				b.Width0, b.Width1 = 2 * q, 0.05
			end
		end
		before, at = at, after
	end
end

local function boom(size)
	return function()
		return FXKit.layers(Sets.Core(size), R.embers(24, size), R.twinkles(12))
	end
end

function Gift.Film(w)
	local K, S, me, FX, st, d = if w.Short then SHORT else WHOLE, w.Set, w.Me, w.FX, w.St, w.Data
	local skin = SKINS[d.Skin or "Gift"] or SKINS.Gift
	w.K, w.flash, w.leapt = K, 0, false
	local all = {}
	for _, p in d.Pets or {} do
		if type(p) == "table" and type(p.SpeciesId) == "string" then
			table.insert(all, p)
		end
	end
	table.sort(all, function(a, b) -- the rarest last
		return (PetsConfig.Rarities[a.Rarity] or { Tier = 0 }).Tier < (PetsConfig.Rarities[b.Rarity] or { Tier = 0 }).Tier
	end)
	local pets = table.move(all, math.max(#all - 2, 1), #all, 1, {})
	local best = pets[#pets]
	local rare = Sets.RarityColor(best and best.Rarity)
	local bestTier = (PetsConfig.Rarities[best and best.Rarity or ""] or { Tier = 1 }).Tier
	w.rare, w.skin = rare, skin
	Sets.Paint(S.wrap, skin[1])
	Sets.Paint(S.rib, skin[2])
	Sets.Paint(S.star, skin[2]:Lerp(WHITE, 0.2))
	local cloth = ColorSequence.new(skin[2]:Lerp(WHITE, 0.08))
	for _, b in S.cloth do
		b.Color = cloth
	end
	for _, b in S.shafts do
		b.Color, b.Enabled = ColorSequence.new(WHITE:Lerp(rare, 0.4), rare), false
	end
	-- it burns at the four corners of its underside, the box stays free between them
	w.fire = {}
	for i = 1, 4 do
		w.fire[i] = FX.Fire(i, { Size = 11, Color = Color3.fromRGB(255, 116, 30), Wake = 0.3, Smoke = Color3.fromRGB(122, 104, 150) })
	end
	-- the pets wait inside; larger than life like the gift, true to each other
	w.pets = {}
	local wide = 0
	local H, D = 9.3, 0 -- the tallest of them (he throws an arm up), the deepest
	for i, p in pets do
		local rp = table.clone(p)
		local real, shape = Sets.PetWidth(rp), Sets.PetShape(rp)
		local mean = math.sqrt(real * shape.Y)
		local k = math.min(math.clamp(mean * 1.6, 6.5, 11) / mean, 13.5 / math.max(real, shape.Y))
		H, D = math.max(H, shape.Y * k), math.max(D, shape.Z * k)
		rp.Scale = (tonumber(rp.Scale) or 1) * k
		local last = i == #pets
		local pw = real * k
		wide = if last then pw else wide
		w.pets[i] = { rp = rp, src = p, width = pw, tall = shape.Y * k, deep = shape.Z * k, from = SPOT + V((i - (#pets + 1) / 2) * 10, 2.6, (i % 2) * 4), at = K.leap + 0.13 * (i - 1), color = Sets.RarityColor(p.Rarity) }
	end
	w.wide = math.max(wide, 6)
	-- the best one stands at his side, the next at his other side, and the third looks over the best one's shoulder
	local third = w.pets[#pets - 2]
	local more = if third then 0.6 * third.width else 0
	for i, p in w.pets do
		p.to = STAND + (if i == #pets then V(0.5 * p.width + 3.8, 0, 0.5) elseif i == #pets - 1 then V(-0.5 * p.width - 3.4, 0, -1.5) else V(3.8 + w.wide + more - 0.5 * p.width, 0, -0.5 * (p.deep + w.pets[#pets].deep)))
	end
	-- the last picture stands over the pet's card, which takes the bottom of the screen (more of a phone's)
	local card = nil
	if st.ui.PrepareCards and st.ui.CardTop then
		st.ui.PrepareCards(math.max(#all, 1))
		card = st.ui.CardTop()
	end
	local ground = math.clamp((card or 0.56) - 0.01, 0.44, 0.62) -- how far down the screen the meadow under them lies

	local cues, shots = {}, {}
	local function shot(t, o)
		o.At = t
		table.insert(shots, o)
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
	local function gift(dy)
		return function()
			return w.Space * (SPOT + V(0, fall(K, w.Film.T) + (dy or 18), 0))
		end
	end

	sound(0, "BedSky")
	sound(0, "CueGift", { Land = K.burst })
	for _, c in DECKS do -- through the hole of each ring: the mist in it is torn away to all sides
		cue(K.chute - (c[1] - 150) / 330, { Sfx = "CloudHit", Shake = { 0.7, 0.3 }, Do = function()
			local at = w.Space * (SPOT + V(0, c[1], 0))
			FX.Dust({ At = at, N = 26, R = 44, Out = 150, S0 = 16, S1 = 62, Life = 1.2, Color = CLOUD:Lerp(skin[2], 0.12), Alpha = 0.5, Rise = 20 })
			FX.Burst("GiftDeck", function()
				return FXKit.layers(R.stars(16, 80), R.embers(16, 60))
			end, at, skin[2], 1)
		end })
	end
	for i = 1, 4 do -- the chutes, one after the other
		cue(K.chute + 0.09 * (i - 1), { Sfx = "ClothRush", Opts = { Pitch = 0.8 + 0.12 * i }, Shake = { 0.5, 0.2 }, Do = function()
			local at = w.Space * (frameOf(w, w.Film.T) * V(0, 96, 0))
			FX.Burst("GiftChute", function() -- the snap shakes the air out of the cloth
				return FXKit.layers(R.twinkles(8), Sets.Flutter(TX.feather, 9, 4, 80, WHITE))
			end, at, skin[2], 1)
			FX.Dust({ At = at, N = 10, R = 14, Out = 70, S0 = 6, S1 = 20, Life = 0.9, Color = CLOUD, Alpha = 0.55 })
		end })
	end
	sound(K.chute, "HitSub", { Volume = 0.5 })
	sound(K.land - 0.9, "GiftFall", { Land = 0.9 })
	sound(K.land - 0.18, "Hush", { For = 0.2, To = 0.25 })
	cue(K.land, { Sfx = "HitCrater", Shake = { 1.9, 0.8 }, Do = function()
		local p = w.Space * SPOT
		FX.Burst("GiftLand", function()
			return FXKit.layers(boom(58)(), Sets.Flutter(TX.petal, 22, 2, 70, PETAL))
		end, p + V(0, 3, 0), skin[2], 1)
		FX.Ring({ At = p, R0 = 24, R1 = 130, Sec = 0.8, H = 20, Color = WHITE:Lerp(skin[2], 0.5) })
		FX.Chunks({ At = p + V(0, 1, 14), N = 40, R = 22, Dir = V(0.35, 1, -0.4), Spread = 0.9, Speed = 86, Size = { 0.8, 2.6 }, Near = 14, Life = 1.7, G = 90, Colors = TURF })
		FX.Dust({ At = p + V(0, 2, 6), N = 26, R = 24, Out = 46, S0 = 6, S1 = 18, Life = 1.4, Color = DUST, Alpha = 0.45, Rise = 5, Clear = V(0, 0, 1) })
		w.flash = 0.8
	end })
	sound(K.land, "HitBoom")
	sound(K.land + 0.05, "RockDebris", { Volume = 0.6 })
	sound(K.land + 0.3, "ClothRush", { Volume = 0.5 })
	if not w.Short then
		sound(K.grab - 0.12, "Hush", { For = K.pull - K.grab + 0.1, To = 0.05 })
		sound(K.grab, "FeatherFlutter", { Volume = 0.6, Over = true }) -- heard in the silence
	end
	sound(K.pull, "RibbonUnwrap")
	sound(K.pull, "RiserReverse", { Land = K.burst - K.pull, Volume = 0.6 })
	cue(K.burst, { Keep = true, Do = function() -- from here on they are there
		for _, p in w.pets do
			p.m = p.m or st.pvc.SpawnAerialPet(p.rp, w.Space * CFrame.lookAt(p.from, STAND + V(0, 3, 0)), 0, { Walk = true, GroundY = w.P(0, 0, 0).Y })
			if p.m then
				st.pvc.SetRevealSilhouette(p.m, true, p.color)
				p.veil = p.m:FindFirstChild("Silhouette")
				if p.veil then -- made of light, not a black hole in it: its own colours come through while it flies
					p.veil.FillColor, p.veil.FillTransparency = WHITE:Lerp(p.color, 0.35), 0.25
				end
			end
		end
	end })
	cue(K.burst, { Sfx = "HitBoom", Shake = { 1.7, 0.6 }, Do = function()
		local p = w.Space * (SPOT + V(0, 26, 0))
		w.Flash(rare:Lerp(WHITE, 0.4), 0.28)
		for _, b in S.shafts do
			b.Enabled = true
		end
		FX.Burst("GiftOpen", function()
			return FXKit.layers(Sets.Core(70), R.embers(40, 90), R.confetti(40, skin[1], skin[2], 90), R.twinkles(24), Sets.Flutter(TX.petal, 26, 2.4, 90, PETAL))
		end, p, rare, 1)
		FX.Chunks({ At = p, N = 30, R = 14, Dir = V(0, 1, 0.2), Spread = 1, Speed = 130, Size = { 1, 2.6 }, Near = 20, Life = 1.1, G = 70, Drag = 0.8, Colors = { skin[1], skin[2], WHITE, rare }, Glow = false })
		w.flash = 1
	end })
	sound(K.burst, "HitMagic")
	sound(K.burst, "ChoirHit")
	for i = 1, 4 do -- the walls hit the meadow
		cue(K.burst + 0.42 + (if i == 3 then FRONT else 0.05 * i), { Sfx = "BodyThud", Opts = { Pitch = 0.6 + 0.06 * i }, Shake = { 0.55, 0.2 }, Do = function()
			local a = (i - 1) * math.pi / 2
			if i ~= 3 then -- the front one comes down between him and the light
				FX.Dust({ At = w.Space * (SPOT - V(math.sin(a) * 52, -1, math.cos(a) * 52)), N = 8, R = 12, Out = 26, S0 = 4, S1 = 10, Life = 1, Color = DUST, Alpha = 0.5, Clear = V(0, 0, 1) })
			end
		end })
	end
	for i, p in w.pets do
		cue(p.at, { Sfx = "WhooshBy", Opts = { Land = 0.35 }, Do = function()
			if p.m then
				st.pvc.SetRevealAir(p.m, true)
			end
		end })
		local arrive = p.at + K.arrive - K.leap
		cue(arrive, { Keep = true, Do = function()
			if p.m then
				st.pvc.SetRevealAir(p.m, false)
				st.pvc.SetRevealSilhouette(p.m, false)
				st.pvc.SetRevealPose(p.m, "hop")
			end
		end })
		cue(arrive, { Sfx = "LandingBoom", Opts = { Volume = 0.6 }, Shake = { 0.8, 0.3 }, Do = function()
			local at = w.Space * p.to
			FX.Burst("GiftPet", function()
				return FXKit.layers(Sets.Core(22), R.embers(18, 34), R.twinkles(10))
			end, at + V(0, 0.45 * p.tall, 0), p.color, 1)
			FX.Ring({ At = at, R0 = 0.3 * p.width, R1 = 40, Sec = 0.6, H = 7, Color = p.color })
			FX.Chunks({ At = at, N = 14, R = 2, Dir = V(0, 1, 0), Spread = 1.1, Speed = 40, Size = { 0.4, 1.1 }, Near = 14, Life = 1.1, Colors = TURF })
			FX.Dust({ At = at + V(0, 0.6, 0), N = 12, R = 0.4 * p.width, Out = 18, S0 = 1.5, S1 = 5, Life = 0.9, Color = DUST, Alpha = 0.5, Clear = V(0, 0, 1) })
			w.flash = 0.6
		end })
	end
	local set = (PetsConfig.Rarities[best and best.Rarity or ""] or { Reveal = "Pop" }).Reveal
	local lastIn = K.arrive + 0.13 * math.max(#pets - 1, 0)
	sound(lastIn + 0.02, if set == "Blackout" then "RevealSecret" elseif set == "DarkOrbit" then "RevealMythic" elseif set == "GoldBeam" then "RevealLegendary" else "PetJoy", { Volume = 0.8 })
	-- the right of the picture is theirs: the word, then the other rewards one by one
	local won, step = d.Tiles or {}, if w.Short then 0.22 else 0.3
	local named = math.max(K.named, K.won + step * (math.min(#won, 4) - 1) + (if w.Short then 1.1 else 1.4))
	if best then
		cue(K.word, { Sfx = "RevealPop", Opts = { Volume = 0.6 }, Shake = { 0.4, 0.2 }, Do = function()
			st.cine.Title({ Line1 = string.upper(best.Rarity or "") .. (if bestTier >= 5 then "!" else ""), Paint = rare, At = UDim2.fromScale(0.81, 0.16), Size = UDim2.fromScale(0.34, 0.36) })
		end })
	end
	if #won > 0 then
		cue(K.won, { Do = function()
			w.told = true
			st.cine.Won(won, step)
		end })
	end
	cue(named - 0.28, { Do = function() -- the words are gone before the cards come
		w.cleared = true
		st.cine.HideTitle()
	end })
	cue(named, { Keep = true, Do = function(film)
		if w.named or not best then
			return
		end
		w.named = true
		if not w.cleared then
			st.cine.HideTitle()
		end
		if #won > 0 and not w.told then -- the film was skipped
			st.cine.Won(won, 0)
		end
		local first = {}
		for i = #all, 1, -1 do
			table.insert(first, all[i])
		end
		if st.ui.ShowPets then
			st.ui.ShowPets(first)
		else
			st.ui.ShowPet(best, 1, 1)
		end
	end })
	cue(named, { Sfx = "Fanfare", Opts = { Volume = 0.6 }, Do = function()
		for _, p in w.pets do
			if p.m then
				st.pvc.SetRevealPose(p.m, "hop") -- its own trick jumps out of the top of the picture
			end
		end
		FX.Burst("GiftCheer", function()
			return FXKit.layers(R.confetti(30, skin[1], skin[2], 40), R.twinkles(10))
		end, w.Space * (STAND + V(3, 9, -6)), rare, 1)
	end })

	-- the last pictures: first he and his pets fill the frame, what they are right of them; then the lens draws back over the card
	local W = w.wide
	local left = if #pets > 1 then w.pets[#pets - 1].width + 3.4 else 5
	local mid = STAND.X + 0.5 * (W + 3.8 + more - left)
	local right = STAND.X + 3.8 + W + more -- where his pets end: the words stand beside it
	local near, aim = Sets.Frame({ Eye = 1.6, Mm = 24, Top = H, Front = 0.4 * D, Near = 0.45 * D, FeetAt = 0.885, TopAt = 0.125, From = (W + 3.8 + more + left) / 1.17 })
	local mm, far, low = 25, 99, 0
	while far > 29 and mm > 14 do -- the hills begin 30 studs before him: a taller pet gets a wider lens, not a longer way
		mm -= 1
		far, low = Sets.Frame({ Eye = 3.4, Mm = mm, Top = H, Front = 0.4 * D, Near = 0.45 * D, FeetAt = ground, TopAt = 0.115, From = math.max((W + 3.8 + more + left) * mm / 36, math.min(near + 7.5, 29)) }) -- room for the flowers between the two
	end
	local size = workspace.CurrentCamera.ViewportSize
	local across = 12 / mm * size.X / math.max(size.Y, 1) -- half the last picture's width, one stud before the lens
	w.beds = {}
	for i, b in { { -5, 1.2, 0.3 }, { 7, 1.7, 2.9 }, { -5, 4.7, 3.4 }, { 7, 5.3, -0.2 } } do -- way to the side (that picture looks a little to the right), studs before its lens, turn
		-- just outside that picture (half a bed is 3.4 wide) and inside the last one: the lens draws back and never has one before it
		w.beds[i] = CF(mid + b[1] + math.sign(b[1]) * b[2] * across, 0, STAND.Z + near - b[2]) * CFrame.Angles(0, b[3], 0)
	end
	local sky = { Tint = Color3.fromRGB(255, 250, 240), Contrast = 0.1, Saturation = 0.12, In = 0.1 }
	-- from behind him: the front wall comes down before his feet and the light of the box falls on him
	local open = { Pace = if w.Short then 1.3 else 1.1, Cam = { V(6, 2.4, 68), V(4.5, 5, 62) }, Look = { V(0, 27, -20), V(0, 13, -20) }, Mm = { 20, 26 }, Hand = 0.3, Ease = "InOut", Grade = { Tint = WHITE:Lerp(rare, 0.08), Contrast = 0.1, Saturation = 0.08, In = 0.15 } }
	local over = { Pace = if w.Short then 1.62 else 1.43, Cam = { V(15, 5.6, 50), V(13, 4.6, 52) }, Look = function()
		local p = w.pets[#w.pets]
		return if p and p.at0 then w.Space * p.at0 else w.P(0, 16, -20)
	end, Mm = 21, Hand = 0.4, Ease = "Linear" }
	local card2 = { Cam = { V(mid + 0.6, 2.8, STAND.Z + 0.96 * far), V(mid - 0.6, 3.4, STAND.Z + far) }, Look = { V(mid, low + 3, STAND.Z), V(mid, low, STAND.Z) }, Mm = mm, Ease = "Out", Hand = 0.15, Blend = 0.5 } -- a little high at first: on the way back the crowns stay under the bar
	local hero = { Cam = { V(mid + 4, 1.2, STAND.Z + 0.93 * near), V(mid + 1.2, 1.6, STAND.Z + near) }, Look = V(right - 0.34 * near, aim, STAND.Z), Mm = 24, Ease = "Out", Hand = 0.2, Grade = { Tint = WHITE:Lerp(rare, 0.05), Contrast = 0.06, Saturation = 0.12, In = 0.4 } }
	if w.Short then
		shot(0, { Cam = { V(-15, 2, 60), V(-11, 3, 57) }, Look = { V(0, 62, -20), V(0, 20, -20) }, Mm = 21, Hand = 0.45, Ease = "Out", Grade = sky })
		shot(K.pull - 0.05, { Pace = 1.34, Cam = { V(-20, 1.8, 53.8), V(-22.6, 2.3, 55.2) }, Look = { V(10, 15, 5), V(10.5, 15.5, 5) }, Mm = 21, Hand = 0.4 })
		shot(K.burst, open)
		shot(K.leap + 0.05, over)
		shot(K.cut, hero) -- they come down into the last picture
		shot(named - 0.3, card2)
	else
		-- 1: high over the clouds it falls past the lens
		sound(0.05, "WhooshLow")
		sound(K.pass - 0.4, "WhooshBy", { Land = 0.4 })
		cue(K.pass, { Shake = { 1.2, 0.5 } })
		local y = fall(K, K.pass)
		shot(0, { Pace = 1.2, Cam = { V(52, y - 14, 50), V(36, y - 26, 34) }, Look = gift(20), Mm = { 24, 20 }, Roll = { 0, 14 }, Hand = 0.35, Grade = sky })
		-- 2: falling beside it, through the next ring, its fire streaming up out of the picture
		sound(K.down, "DiveWhoosh")
		shot(K.down, { Pace = 1.3, Cam = function()
			local T = w.Film.T
			local u = span(T, K.down, K.look)
			local a, r = 0.45 + 0.6 * u, 104 - 22 * u
			return w.Space * (SPOT + V(math.sin(a) * r, fall(K, T) + 34 - 44 * u, math.cos(a) * r))
		end, Look = gift(26), Mm = 21, Roll = { -10, 12 }, Hand = 0.5, Ease = "Linear" })
		-- 3: his face, level with the lens, the sky and the trees behind it, and the light of the gift grows on it
		sound(K.look + 0.1, "BreathIn")
		shot(K.look, { Pace = 1.1, Cam = { STAND + V(-3.8, 4.4, -9.6), STAND + V(-2.3, 5.2, -6.8) }, Look = function()
			return me.Head.Position + V(0, 0.2, 0)
		end, Mm = { 36, 50 }, Hand = 0.5, Ease = "In" })
		-- 4: the chutes
		shot(K.chute - 0.05, { Pace = 1.4, Cam = { V(74, 128, 66), V(66, 96, 60) }, Look = gift(52), Mm = { 23, 26 }, Hand = 0.4, Roll = { 6, -4 } })
		-- 5: it lands before him
		shot(K.chute + 0.82, { Cam = { V(-16, 1.8, 61), V(-11.5, 2.8, 57) }, Look = { V(0, 74, -20), V(0, 21, -20) }, Mm = { 20, 22 }, Hand = 0.45, Ease = "InOut" })
		-- 6: a ribbon comes down into his hand
		shot(K.grab, { Pace = 1.25, Cam = { V(-3.2, 5.5, 33.2), V(-3.5, 5.7, 35) }, Look = function()
			return me.Hand.Position:Lerp(me.Head.Position, 0.5) + V(0, 0.5, 0)
		end, Mm = { 40, 47 }, Hand = 0.25, Ease = "InOut" })
		-- 7: he pulls
		shot(K.pull - 0.04, { Pace = 1.18, Cam = { V(-18.5, 1.8, 53.6), V(-22.6, 2.4, 55) }, Look = { V(9, 14, 5), V(10.5, 15.5, 5) }, Mm = { 23, 21 }, Hand = 0.4, Ease = "In" })
		shot(K.burst, open)
		shot(K.leap + 0.05, over)
		shot(K.cut, hero) -- they come down into the last picture
		shot(named - 0.3, card2)
	end
	local track = if w.Short then { { 0, "awe", 0.05 }, { K.land - 0.06, "shield", 0.1 }, { K.land + 0.2, "reachOut", 0.15 }, { K.pull, "fallBrace", 0.12 }, { K.burst, "shield", 0.08 }, { K.leap, "gasp", 0.2 }, { K.arrive, "stand", 0.15 }, { K.hero + 0.1, "heroRise", 0.3 }, { named - 0.2, "heroHips", 0.35 } }
		else { { 0, "stand", 0.01 }, { K.look + 0.4, "awe", 0.35 }, { K.chute + 0.7, "shield", 0.3 }, { K.land + 0.35, "stand", 0.3 }, { K.grab - 0.25, "catchRibbon", 0.3 }, { K.pull, "fallBrace", 0.14 }, { K.burst + 0.02, "shield", 0.1 },
			{ K.snap + 0.1, "gasp", 0.25 }, { K.arrive, "stand", 0.15 }, { K.hero + 0.1, "heroRise", 0.3 }, { named - 0.2, "heroHips", 0.35 } }
	local length = K.Length + named - K.named + (if bestTier >= 5 then 0.6 else 0)
	return {
		Length = length, Settle = math.max(named + 0.1, length - 1.9), Track = track, Shots = shots, Cues = cues,
		Slow = { { At = K.burst + 0.1, Speed = 0.2, For = if w.Short then 0.45 else 1.0, In = 0.06, Out = 0.12 } },
		Look = { Sky = 2, Turn = 0, Haze = CLOUD, Cloud = CLOUD, Light = { ClockTime = 14.2, Brightness = 1.6, ExposureCompensation = -0.14, FogEnd = 9000, Ambient = Color3.fromRGB(92, 88, 122), OutdoorAmbient = Color3.fromRGB(116, 110, 146),
			AtmosphereDensity = 0.2, AtmosphereColor = Color3.fromRGB(255, 232, 246), AtmosphereDecay = Color3.fromRGB(170, 160, 220) } },
		Start = function()
			w.named, w.told, w.hand = false, false, nil
			FX.Air({ tex = TX.petal or TX.feather, Box = V(120, 70, 120), rate = 18, life = NumberRange.new(2.6, 4.4), size = FXKit.seq({ 0.5, 0.7, 0.6 }, 0.3), alpha = FXKit.fade(0.1, 0.15, 0.6), speed = NumberRange.new(2, 7), accel = V(2, -2, 0), light = 0.2,
				spin = NumberRange.new(-90, 90), spread = Vector2.new(180, 180), color = ColorSequence.new(Color3.fromRGB(255, 196, 226)) })
			me:Mode("idle")
		end,
	}
end

function Gift.Step(w, film, dt)
	local T, K, S, me, st = film.T, w.K, w.Set, w.Me, w.St
	w.flash = math.max(0, w.flash - dt * 2.6)
	local box = frameOf(w, T)
	local world = w.Space * box
	S.floor:PivotTo(world)
	w.Show(S.low, w.Short or T >= K.down)
	w.Show(S.sea, not w.Short and (T < K.look or T >= K.chute - 0.05 and T < K.chute + 0.82)) -- from the meadow its rim hides the sea
	-- the walls fall open, the front one while he still pulls, the others one a moment after the other
	for i, m in S.walls do
		local t0 = K.burst + (if i == 3 then FRONT else 0.05 * i)
		local u = span(T, t0, t0 + 0.42)
		local o = u * u - (if i == 3 then 0.02 else 0.09) * math.sin(math.pi * span(T, t0 + 0.42, t0 + 0.75)) -- the front one hardly bounces: time is slow then, and it would hang before the lens
		m:PivotTo(world * CFrame.Angles(0, (i - 1) * math.pi / 2, 0) * CF(0, 0, -22) * CFrame.Angles(-math.pi / 2 * o, 0, 0))
	end
	-- the lid and its bow fly off over the hills
	local f = math.max(0, T - K.burst)
	local lidOn = T < K.cut
	if S.open ~= not lidOn then -- the last pictures: a free meadow behind them
		S.open = not lidOn
		for _, m in S.walls do
			m.Parent = if lidOn then w.Folder else nil
		end
		S.floor.Parent = if lidOn then w.Folder else nil
		for _, m in S.tufts do
			m.Parent = if lidOn then nil else w.Folder
		end
		for _, b in S.cloth do
			b.Enabled = lidOn
		end
	end
	if not lidOn then
		local wind = if w.Calm then 0 else 1
		for i, m in S.tufts do
			m:PivotTo(w.Space * w.beds[i] * CFrame.Angles(0.035 * wind * math.sin(T * 1.9 + i * 2), 0, 0.045 * wind * math.sin(T * 1.4 + i)))
		end
	end
	if S.lidOn ~= lidOn then
		S.lidOn = lidOn
		S.lid.Parent = if lidOn then w.Folder else nil
		S.bow.Parent = S.lid.Parent
	end
	if lidOn then
		local lid = world * CF(-46 * f, 36 + 150 * f - 62 * f * f, -34 * f) * CFrame.Angles(f * 2.6, f * 1.3, f * 3.4)
		S.lid:PivotTo(lid)
		S.bow:PivotTo(lid * CF(0, 5, 0))
	end
	-- the chutes: a rag, then a snap; when it has landed they tear loose and the wind takes them, so no cloth falls through its walls
	local loose = span(T, K.land, K.land + (if w.Short then 0.4 else 0.7))
	for i, c in S.chutes do
		local t0 = K.chute + 0.09 * (i - 1)
		local on = T >= t0 - 0.05 and loose < 1
		if c.on ~= on then
			c.on = on
			c.m.Parent = if on then w.Folder else nil
		end
		if on then
			local u = span(T, t0, t0 + 0.26)
			local e = 1 + 2.4 * (u - 1) ^ 3 + 1.4 * (u - 1) ^ 2 -- overshoots
			local wide, tall = (0.12 + 0.88 * e) * 1.25, (0.6 + 0.4 * e) * 1.25
			local a = i * math.pi / 2 + 0.78
			local cf = world * CF(0, 48 + 110 * loose * loose, 0) * CFrame.Angles(0, a, 0) * CFrame.Angles(rad(-34), 0, 0) * CFrame.Angles(0.05 * math.sin(T * 5 + i), 0, 0.05 * math.cos(T * 4 + i))
			local k = V(wide, tall, wide)
			for _, e2 in c.parts do
				e2.p.Size = e2.size * k
				e2.p.CFrame = cf * CF(e2.rel.Position * k) * e2.rel.Rotation
			end
		end
	end
	-- the fire of its fall
	local burn = T < K.chute + 0.12
	for i, f2 in w.fire do
		f2.Set(world * V(if i % 2 == 0 then 23 else -23, -6, if i > 2 then 23 else -23), burn, -Vector3.yAxis)
	end
	for i, b in S.shafts do
		if b.Enabled then
			local on = 1 - smooth(span(T, K.leap, K.arrive))
			b.Width0, b.Width1 = 8 * on, (40 + 9 * math.sin(T * 5 + i * 2)) * on
			b.Enabled = on > 0
		end
	end
	-- the ribbons
	w.hand = w.Space:Inverse() * me.Hand.Position
	if lidOn then
		for j = 1, STRANDS do
			drape(w, T, j, box)
		end
	end
	-- its light: on his face while it falls, out of the box when it opens
	local fall01 = if T < K.chute then smooth(span(T, K.look - 0.4, K.chute)) else 0
	local star = w.pets[#w.pets]
	local leaps = star and star.at0 and T >= K.leap and T < K.hero -- its shady side turned dark over the lens: a warm light leaps with it
	S.glow.Color = if leaps then LAMP elseif T < K.burst then w.skin[2] elseif T < K.leap then w.rare else LAMP:Lerp(w.rare, 0.3)
	S.glow.Parent.Position = w.Space * (if leaps then star.at0 + V(4, -0.3 * star.tall, 0.6 * star.tall + 6) elseif T < K.land - 0.2 or T >= K.grab and T < K.pull then STAND + V(3, 10, -9) elseif T < K.hero then SPOT + V(0, 16, 6) else STAND + V(3, 12, 8))
	-- low: it shines through its walls, and they turn into paper lamps with their pattern gone
	S.glow.Brightness = 2 * fall01 + (if T >= K.grab and T < K.pull then 0.9 elseif T > K.pull and T < K.burst then 0.35 elseif T >= K.leap then 0.8 elseif T >= K.burst then 0.3 else 0) + (if T >= K.burst and T < K.leap then 0.2 else 0.7) * w.flash

	-- the pets: shapes of light with a bright rim, then over the lens to his side
	for i, p in w.pets do
		if p.m and not p.done then
			local u = span(T, p.at, p.at + K.arrive - K.leap)
			local at = p.from:Lerp(p.to, u) + V(0, 25 * 4 * u * (1 - u) * 0.8, 0)
			p.at0 = at + V(0, 0.45 * p.tall, 0)
			if p.veil and u > 0 then
				p.veil.FillTransparency = 0.25 + 0.75 * smooth(u)
			end
			local face = CFrame.lookAt(V(), if u < 1 then (p.to - p.from) * V(1, 0, 1) else V(0, 0, 1)) -- lands looking at the lens
			local want = CFrame.lookAt(V(), V(if i == #w.pets then -0.25 else 0.35, 0, 1))
			st.pvc.MoveRevealPet(p.m, w.Space * CF(at) * face:Lerp(want, smooth(u)).Rotation * CFrame.Angles(0.5 * math.cos(1.5 * math.pi * u) * (if u > 0 and u < 1 then 1 else 0), 0, 0), true)
			p.done = u >= 1
		end
	end

	-- him: he looks up, is pushed back a step by the landing, and turns with his pets to the lens
	local push = 1.6 * smooth(span(T, K.land, K.land + 0.16)) * (1 - smooth(span(T, K.land + 0.3, K.grab)))
	local lean = 1.3 * smooth(span(T, K.pull, K.pull + 0.15)) * (1 - smooth(span(T, K.arrive - 0.3, K.arrive)))
	local turn = smooth(span(T, K.arrive - 0.12, K.hero + 0.25))
	me.Feet = w.Space * CF(STAND + V(0, 0, push + lean)) * CFrame.Angles(0, -rad(158) * turn, 0)
	local last = w.pets[#w.pets]
	me.Look = if T > K.look - 0.3 and T < K.chute then w.Space * (SPOT + V(0, 44, 0)) -- high enough to look up, low enough for the lens to see his face
		elseif T < K.land then w.Space * (SPOT + V(0, math.min(fall(K, T), 400) + 20, 0)) elseif T < K.pull then w.Space * (SPOT + V(0, 40, 0)) elseif T < K.leap then w.Space * (SPOT + V(0, 20, 0))
		elseif last and last.at0 then w.Space * last.at0 else nil
	if T >= K.land and T < K.land + 0.5 or T >= K.burst and T < K.snap + 0.2 then
		me:Mode("shake")
	else
		me:Mode(if T > K.hero then "flare" else "idle")
	end
end

function Gift.Clean(w)
	for _, p in w.pets do
		if p.m then
			w.St.pvc.RemoveRevealPet(p.m)
		end
	end
	table.clear(w.pets)
	if w.St.ui.ClearFilm then
		w.St.ui.ClearFilm()
	end
	w.St.ui.Hide()
end

return Gift
