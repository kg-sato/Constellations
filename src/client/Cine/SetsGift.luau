--!nocheck
-- Cine/SetsGift (2026-12-21, docs/FILM_PLAN.md row 6): special delivery. A gift the size of a house falls out of the sky like a
-- meteor, past the lens and through the holes of three rings of cloud, while he looks up from a floating meadow. Ribbon chutes snap
-- open, it lands and shakes the island, a ribbon drops into his hand. He pulls, and the player with him (UI/QteUI; owner, 2026-12-22:
-- "when your pulling the box there, theres a QTE for that"): with every press he leans further back, the lid lifts and more light
-- comes out under it. Then it gives: he goes head over heels with the ribbon in his fist, the lid flies, the four walls fall open round
-- its floor, and what stood in the light leaps over the lens at him. He turns to run, too late: they come down beside him, the thump sits
-- him down on the grass, he looks up at the rarest, gets up and stands with it, an arm out to it (2026-12-29: lying under them he hid them, and was
-- sunk in the grass himself). All of them stand free on the meadow, half turned to the lens. How hard he pulled
-- (w.power, 0 to 1) is in the picture only: more light and coins, a higher leap. No cloud is in its way: it and its chutes keep over
-- 110 studs from the nearest.
-- Data: { Skin = "Gift" | "Grand", Pets, Tiles }: the three rarest pets are on the set, the rarest comes last. They are shapes of light
-- until their card says who they are, and that is the end (`who`; owner, 2026-12-26: "The present reveal shouldnt haew a seperate rarity
-- reveal"). Day 7's get their colours and their card like all others, though a reveal follows (Cinematics). Tiles = what else was in the box.
-- A later gift plays a short film: by turns this story without its beginning, and the two of Cine/GiftWays, on the same set.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local State = require(script.Parent.Parent:WaitForChild("ClientState"))
local BodyPose = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose"))
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local QteUI = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("QteUI"))
local PetCard = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("PetCard"))
local FilmSpeed = require(script.Parent:WaitForChild("FilmSpeed"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local Gift = { Slot = "Gift" }

local R, TX = FXKit.recipe, FXKit.T
local V, CF, rad = Vector3.new, CFrame.new, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, CLOUD, LAMP = Color3.new(1, 1, 1), Color3.fromRGB(246, 243, 253), Color3.fromRGB(255, 236, 208)
local AIR = Sets.Section(1, { ClockTime = 14.2, Brightness = 1.7 }) -- the light of the hub and the valley beside it
local LOOK = { Sky = 1, Turn = 0, Haze = AIR.Haze, Cloud = CLOUD, Light = AIR.Light, Grade = AIR.Grade }
-- paper, ribbon, the wings and edges on the paper, the stones in them (gold wings on gold paper read as cracks: the grand one's are white, with red stones)
local SKINS = { Gift = { Color3.fromHex("#C24BFF"), Color3.fromHex("#FFD34A"), Color3.fromRGB(250, 200, 70), Color3.fromRGB(250, 200, 70) }, Grand = { Color3.fromHex("#FFC93A"), Color3.fromHex("#EE4A5E"), Color3.fromRGB(255, 250, 240), Color3.fromHex("#EE4A5E") } }
local SPOT, STAND = V(0, 0, -20), V(-5, 0, 44) -- where it lands (its walls fall 36 studs out), and where he waits
local END = STAND + V(1, 0, 3) -- and where the rarest stands in the last picture, he beside it
local DECKS = { { 900, 206, 1.25 }, { 660, 206, 1.25 }, { 420, 252, 1.5 } } -- the rings of cloud it falls through: height, radius, size
local SEA = -150 -- the highest heads of the cloud sea; whatever stands on the horizon ends above them
local CLOTH = FXKit.tex("vfx_ribbon_strip") or TX.beamSoft
-- a ribbon is SPANS curved beams end to end and the two points of its cut end (and of its other end, once that is loose too). The first one
-- comes into his front fist at HELD of its way, runs on into the other one, and its last beam hangs loose from there
local STRANDS, SPANS = 4, 8
local HELD = (SPANS - 2) / SPANS
-- until it opens a ribbon comes out of the bow's knot, lies on the lid for its first RIM and hangs over an edge of it: the first one over
-- the edge on his side, the others over the one behind, clear of the bow's loops (they lie along X). WIDE = as broad as the bow's tails; in his
-- fist it is gathered to GATHERED
local RIM = 2 / SPANS
local OVER = { V(0, 0, 1), V(0, 0, -1), V(-0.36, 0, -1), V(0.36, 0, -1) }
local KNOT, EDGE = 6, V(0, 8.3, 0) -- how far from the middle it leaves the knot, and how high it goes over the edge, in the lid's space
local WIDE, GATHERED, LOOSE = 6.4, 0.8, 1.15 -- and LOOSE = the end that hangs out of it
local TURF = { Color3.fromRGB(96, 200, 84), Color3.fromRGB(62, 150, 70), Color3.fromRGB(150, 104, 70), Color3.fromRGB(255, 180, 220) }
local DUST, PETAL = Color3.fromRGB(240, 246, 236), Color3.fromRGB(255, 186, 222)
local COIN = FXKit.tex("rew_coin")
local function cash(d) -- coins fly only out of a present with money in it
	for _, t in d.Tiles or {} do
		if t.Count then
			return true
		end
	end
	return false
end
local TUMBLE, HOME = 0.75, 1.3 -- so long after the burst he is on his feet again, and back at his place
local PULL = 3.2 -- the longest he pulls, in real seconds
local HAUL = V(-1, 0, 64) -- where he stands while he pulls: farther off than before and after, so that the picture has the whole gift and its lid

-- the end, degrees: off he runs; the thump sits him down; he looks up at who has come; he stands with it, an arm out to it; and for joy
local RUNS = { Root = V(-14), Waist = V(-6), Neck = V(18), LArm = V(150, 0, -34), RArm = V(150, 0, 34), LElbow = V(30), RElbow = V(30), LKnee = V(-40), RKnee = V(-40) }
local function seat(neck)
	return { Root = V(14), RootDrop = V(1), Waist = V(-4), Neck = neck, LArm = V(-40, 0, -28), RArm = V(-40, 0, 28), LElbow = V(6), RElbow = V(6), LLeg = V(82, 0, -20), RLeg = V(94, 0, 18), LKnee = V(-14), RKnee = V(-48) }
end
local SITS, SEES = seat(V(6)), seat(V(18, 50, 0))
local WITH = { Waist = V(4, 0, -6), Neck = V(8, 14, -6), LArm = V(30, 0, -72), RArm = V(-60, 30, 30), LElbow = V(16), RElbow = V(72), LLeg = V(4, 0, -12), RLeg = V(-4, 0, 10), LKnee = V(-6), RKnee = V(-4) }
local JOY = { Waist = V(8), Neck = V(14), LArm = V(158, 0, -26), RArm = V(158, 0, 26), LElbow = V(10), RElbow = V(10), LLeg = V(4, 0, -14), RLeg = V(-4, 0, 14), LKnee = V(-6), RKnee = V(-6) }
local JOINTS = { "Root", "Waist", "Neck", "LArm", "RArm", "LElbow", "RElbow", "LLeg", "RLeg", "LKnee", "RKnee" }

local FRONT = -0.3 -- the front wall falls so long before the burst: it is down when time slows, or it stands before the lens all through it
local WHOLE = { pass = 0.7, down = 1.3, look = 2.4, chute = 3.6, land = 5.1, grab = 5.8, pull = 6.8, burst = 7.8, snap = 8.1, leap = 8.5, cut = 9.4, arrive = 9.6, hero = 9.6, word = 9.8, won = 10.4, named = 12.1, Length = 14.4 }
local SHORT = { pass = -9, down = -9, look = -9, chute = -0.6, land = 0.8, grab = 1.15, pull = 1.35, burst = 2.2, snap = 2.45, leap = 2.75, cut = 3.55, arrive = 3.72, hero = 3.7, word = 3.75, won = 4.1, named = 5.1, Length = 6.8 }

function Gift.Build(w)
	local S = { walls = {}, chutes = {}, cloth = {}, heads = {}, strands = {}, spans = SPANS, wrap = {}, rib = {}, orn = {}, gem = {} }
	local function skin(m)
		for key, list in { TintWrap = S.wrap, TintOrn = S.orn, TintGem = S.gem } do
			for _, p in Sets.Parts(m, key) do
				table.insert(list, p)
			end
		end
		for _, k in { "TintRib", "TintKnot" } do
			for _, p in Sets.Parts(m, k) do
				table.insert(S.rib, p)
			end
		end
		return m
	end
	local function calm(m) -- without a shadow by the engine, which costs it twice: its shadows are in its colours
		for _, p in Sets.Parts(m) do
			p.CastShadow = false
		end
		return m
	end
	calm(w.Prop("GiftIsle", CF()))
	S.low = { calm(w.Prop("GiftFlowers", CF())) } -- with the horizon: too small to be seen from over the decks
	S.band = {}
	local function tied(name, band, scale) -- with its piece of the ribbon, which goes where it goes
		local m = w.Prop(name, CF(), scale)
		table.move(Sets.Parts(w.Prop(band, CF(), scale, m), "TintRib"), 1, 9, #S.band + 1, S.band)
		return skin(m)
	end
	for i = 1, 4 do
		S.walls[i] = tied("GiftWall", "GiftBandWall")
	end
	-- the lid is a hair wider than the walls it closes over: in one plane their faces flicker
	S.floor, S.lid, S.bow = skin(w.Prop("GiftFloor", CF())), tied("GiftLid", "GiftBandLid", 1.006), skin(w.Prop("GiftBow", CF()))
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
	S.decks = table.move(clouds, 1, 8, 1, {}) -- the two upper rings of cloud: nobody sees them once the gift is through
	S.deck = table.move(clouds, 9, 12, 1, {})
	S.sea = w.Sea(SEA, 6.8, CLOUD, 2, V(-450, 0, -580)) -- more of it on the side the lens looks to
	-- round the meadow the green cliffs of the hub's valley, the first section's own, and between them what stands on the horizon
	for _, c in { { -60, 192, 0.84 }, { 74, 194, 0.8 }, { 138, 300, 1 }, { -134, 290, 0.95 } } do
		table.insert(S.low, calm(w.Prop("ValleyCliff", round(c[1], c[2], 146 * c[3] - 60) * CFrame.Angles(0, math.pi, 0), c[3])))
	end
	w.Drift(clouds, 0.6)
	table.insert(S.low, calm(w.Prop("FarPeak", round(-15, 1560, SEA + 58))))
	w.Band({ At = SPOT + V(0, 400, 0), R = 1750, H = 520, Lean = CFrame.Angles(0.03, 0, 0.02), Tex = Sets.CLOUDS, Speed = 40, Glow = 0.2 }).Set(CLOUD:Lerp(WHITE, 0.3), 0.7)
	calm(w.Prop("FarTemple", round(37, 720, 60)))
	calm(w.Prop("FarTemple", round(162, 1000, 104), 1.1)) -- over his head, when the lens looks at him from below
	calm(w.Prop("FarWings", round(-172, 1500, SEA + 62)))
	for i, c in { { 0.42, 210, 24 }, { 0.55, 330, 40 } } do -- the sun comes in slanting between the clouds
		w.Flow({ From = V(c[1] * 900, 620, -640), To = V(c[1] * 900 - 420, -140, -c[2]), W0 = c[3], W1 = 5 * c[3], Tex = TX.godray or TX.beamSoft, Tile = 900, Speed = 0.02 * i, Alpha = 0.72, Fade = 1 }).Color = ColorSequence.new(Color3.fromRGB(255, 240, 214))
	end
	for j = 1, STRANDS do
		local r = { beams = {}, ends = {}, points = {}, heads = {} }
		for i = 1, SPANS + 4 do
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
			if i > SPANS + 2 then
				r.heads[i - SPANS - 2] = b
				table.insert(S.heads, b)
			else
				r.beams[i] = b
				table.insert(S.cloth, b)
			end
		end
		S.strands[j] = r
	end
	S.bunch = {} -- the cloth where a fist closes on it: a fold through the hand and the pleats that stand out at both sides of it
	for h = 1, 2 do
		S.bunch[h] = {}
		for i, e in { { V(1.8, 0.4, 0.36), 0, 0, 0.5 }, { V(0.24, 0.8, 0.44), 0.64, 8, 0.8 }, { V(0.24, 0.8, 0.44), -0.64, -8, 0.8 }, { V(0.3, 0.6, 0.54), 0.86, -16, 0.64 }, { V(0.3, 0.6, 0.54), -0.86, 14, 0.64 } } do
			local p = Instance.new("Part")
			p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = "Pleat", true, false, false, false, false
			p.Material, p.Size, p.TopSurface, p.BottomSurface = Enum.Material.SmoothPlastic, e[1], Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
			S.bunch[h][i] = { p = p, at = CF(e[2], 0, 0) * CFrame.Angles(rad(e[3]), 0, 0), shade = e[4] }
		end
	end
	S.tufts = {} -- beds of flowers for the last pictures of GiftWays, close to the lens: without a front the meadow was one flat green
	for i, k in { 0.5, 0.46, 0.42, 0.45 } do
		S.tufts[i] = calm(w.Prop("GiftTuft", CF(), k))
	end
	for i, b in { { -36, 78, 0.5 }, { 26, 84, -0.3 }, { 50, 70, -0.8 } } do -- great flowers on the rim behind him, one at each side of his face
		calm(w.Prop("GiftTuft", CF(b[1], 0, b[2]) * CFrame.Angles(0, b[3] + (if i % 2 == 0 then math.pi else 0), 0), 2))
	end
	S.glow = w.Light(60)
	S.shafts = {} -- the light that stands in the box when it opens
	for i, a in { { 0, 0 }, { -34, 8 }, { 31, 12 }, { -15, -14 }, { 17, -10 } } do
		local dir = CFrame.Angles(0, 0, rad(-a[1])) * CFrame.Angles(rad(a[2]), 0, 0) * V(0, 1, 0)
		S.shafts[i] = w.Flow({ From = SPOT + V(0, 1, 0), To = SPOT + dir * 130, W0 = 8, W1 = 44, Tex = TX.godray or TX.beamSoft, Tile = 130, Speed = 0.12 + 0.05 * i, Alpha = 0.35, Fade = 1 })
		S.shafts[i].Enabled = false
	end
	-- what comes out under the lid while he pulls: the gap itself glows (a wide soft light in the pet's colour, a white-hot middle, and the same
	-- in the wedge the lid opens on his side), it falls on the rims, and rays come out of it
	S.seam, S.leaks = {}, {}
	for i, e in { { TX.beamSoft, 0.3 }, { TX.beamSoft, 0 }, { TX.beamSoft, 0 }, { TX.beamSoft, 0.35, true }, { TX.beamSoft, 0, true } } do
		local b = w.Flow({ From = V(-21.6, 36, 2.6), To = V(21.6, 36, 2.6), W0 = 1, Side = if e[3] then V(0, 1, 0) else nil, Tex = e[1], Speed = 0 })
		b.TextureMode, b.TextureLength, b.Segments = Enum.TextureMode.Stretch, 1, 16 -- (a beam reads its fade at the ends of its segments only)
		b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, if e[3] then e[2] else 1), NumberSequenceKeypoint.new(0.06, e[2]), NumberSequenceKeypoint.new(if e[3] then 0.6 else 0.94, e[2]), NumberSequenceKeypoint.new(1, 1) })
		S.seam[i] = b
	end
	S.rim = w.Light(26)
	for i = 1, 7 do
		S.leaks[i] = w.Flow({ From = V(0, 36, 4), To = V(0, 50, 30), W0 = 2, W1 = 12, Tex = TX.godray or TX.beamSoft, Tile = 60, Speed = 0.1 + 0.04 * i })
		S.leaks[i].Segments = 8
		S.leaks[i].Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.8), NumberSequenceKeypoint.new(0.12, 0.3), NumberSequenceKeypoint.new(1, 1) }) -- out of the glow, not out of a cut
	end
	return S
end

-- 2026-12-23, the owner of the gifts: "they should have a smoother animation". Nothing here changes its place or its speed from one
-- frame to the next, except where it hits the ground (python tools/cine_clip.py <tag> unbox trace measures it).
-- From a (at speed va) to b (at speed vb) in d seconds; u = 0..1 of the way
local function glide(u, d, a, va, b, vb)
	return (1 + 2 * u) * (1 - u) ^ 2 * a + u * (1 - u) ^ 2 * d * va + u * u * (3 - 2 * u) * b - u * u * (1 - u) * d * vb
end

-- how long a struck thing has been on its way after q seconds: it gathers its speed in a tenth of a second, not at once
local function go(q)
	return q - 0.05 * (1 - math.exp(-q / 0.05))
end

-- the gift's height over the meadow at scene second T, and how it leans
local BRAKE = 0.35 -- the chutes take it from 330 studs a second to 90 in so long
local function fall(K, T)
	local open = K.chute + BRAKE
	if T < K.chute then
		return 150 + 330 * (K.chute - T)
	elseif T < open then
		return glide(span(T, K.chute, open), BRAKE, 150, -330, 88, -90)
	elseif T < K.land then
		return glide(span(T, open, K.land), K.land - open, 88, -90, 0, -60)
	end
	local s = span(T, K.land, K.land + 0.42)
	if s < 1 then
		return 5 * math.sin(math.pi * s) * (1 - s * 0.4) -- one heavy bounce
	end
	s = span(T, K.land + 0.42, K.land + 0.66)
	return 0.8 * math.sin(math.pi * s) * (1 - s) -- and a small one that dies away
end

local function frameOf(w, T)
	local K = w.K
	local y = fall(K, T)
	local hangs, s = smooth(span(T, K.chute, K.chute + 0.3)), span(T, K.land, K.land + 0.66)
	local sway = 0.16 * math.sin(T * 7) * (1 - hangs) + 0.2 * math.sin((T - K.chute) * 4.6) * hangs * (1 - smooth(span(T, K.land - 0.35, K.land)))
	local hop = 0.08 * math.sin(math.pi * 3 * s) * (1 - s) ^ 2
	local spin = 0.45 * (1 - span(T, K.chute, K.chute + 0.6)) ^ 2 + 1.5 * math.max(0, K.chute - T) -- the chutes stop its turning too
	return CF(SPOT + V(0, y + 0.6 + w.tug.hop, 0)) * CFrame.Angles(0, spin, 0) * CFrame.Angles(sway * 0.6 + hop, 0, sway + w.tug.rock)
end

-- the lid, set space: it opens round its back edge like a chest's the further he pulls; the burst throws it off over the hills
local function lidOf(w, T, box)
	local q = math.max(0, T - w.K.burst)
	local f = go(q) -- while it gathers speed it opens on, as fast as it did
	return box * CF(-46 * f, 36 + 150 * f - 62 * f * f, -26 - 34 * f) * CFrame.Angles(-w.tug.open - 1.9 * (q - f), 0, 0) * CF(0, 0, 26) * CFrame.Angles(f * 2.6, f * 1.3, f * 3.4)
end

-- point s (0..1) of ribbon j, set space: from the bow over the lid and down its sides, the first one into his hand
local function laid(w, T, j, s, lid)
	local K, g, q, way = w.K, w.tug, s, OVER[j]
	local edge, rest = lid * (way * 27.8 + EDGE), nil
	if q <= RIM then
		local u = q / RIM
		rest = lid * (way * (KNOT + (27.8 - KNOT) * u) + EDGE + V(0, 2.2 * math.max(0, 1 - 2 * u) ^ 2, 0))
	elseif j > 1 then
		local u = (q - RIM) / (1 - RIM)
		rest = edge + way * (0.6 + 1.2 * u * (1 + math.sin(T * 2.2 + j + 3 * u))) - V(0, 20 * u, 0)
	end
	if j == 1 then
		local hand, fist = w.hand, w.fist
		local tight, now, e = smooth(span(T, K.pull, K.pull + 0.16)), w.Film.Real, math.max(0, (q - HELD) / (1 - HELD)) -- e: behind his front fist
		if not rest then
			local u = math.min((q - RIM) / (HELD - RIM), 1)
			local bow = math.sin(math.pi * u)
			local slack, jolt = (1 - tight) * bow, bow * (g.jerk * math.sin(u * 13 + (now - g.at) * 44) + 0.12 * tight * math.sin(now * 50 + u * 21)) -- his tugs run up the cloth
			rest = edge:Lerp(hand, u) + V(3 * math.sin(u * 8 + T * 2) * slack + 0.6 * jolt, 1.7 * jolt - 9 * slack, 0)
			if e > 0 then -- it hangs from his hand; then the other fist has it too, and the end swings below that
				local a = g.sway
				local held = hand:Lerp(fist, math.min(2 * e, 1)) + V(-0.5 + 0.15 * math.sin(now * 2.3), -1.7 * math.cos(a), 0.3 - 1.7 * math.sin(a)) * math.max(0, 2 * e - 1)
				rest = (hand + V(-0.3 + 0.5 * math.sin(T * 3.1), -2.6, 0.4 * math.sin(T * 2.3)) * e):Lerp(held, tight)
			end
		end
		local free = smooth(span(T, w.hold, w.hold + 0.45))
		if free > 0 then -- it gave: all of it streams after his fist in long waves, and comes round him as he runs back
			local v, a = math.max(0, 1 - s / HELD), 6.4 * math.max(0, 1 - s / HELD) - 9 * (T - w.hold)
			local sag, back = smooth(span(T, K.burst + 0.4, K.burst + 1)), math.pi * smooth(span(T, K.burst + TUMBLE, K.burst + TUMBLE + 0.35))
			local out = hand + V((9 + 9 * math.sin(back)) * v + 3 * v * math.sin(a) + 0.5 * e * math.sin(7 * T), (14 * v - 5 * v * v) * (1 - 1.35 * sag) + 1.7 * v * math.cos(a) - 2.4 * e, -27 * v * math.cos(back) + 0.7 * e * math.cos(5 * T))
			rest = rest:Lerp(V(out.X, math.max(out.Y, 0.4), out.Z), free)
		end
		return rest
	end
	local a, e = j / STRANDS * math.pi * 2 + 0.6, span(T, K.burst, K.burst + 1.15)
	if e <= 0 then
		return rest
	end
	-- loose: it whips out and up in a great arc and flutters down
	local o = 1 - (1 - e) ^ 3
	local r = (16 + 92 * s) * o
	local b = a + 2.4 * o * (0.4 + s) + 0.8 * math.sin(4 * s - 7 * e)
	local out = SPOT + V(math.sin(b) * r, 40 + (62 * math.sin(math.pi * math.min(1, 0.25 + 0.85 * s)) * o - 74 * e * e) * (0.5 + 0.5 * s), math.cos(b) * r)
	return rest:Lerp(out, smooth(e * 5))
end

-- the same while it falls: they stream up over it, drop when the chutes brake it, and come down over the lid as it lands
local function ribbon(w, T, j, s, box, lid)
	local K = w.K
	local down = smooth(span(T, K.land, K.grab))
	if down >= 1 then
		return laid(w, T, j, s, lid)
	end
	local long, a = 96 - 66 * smooth(span(T, K.chute, K.chute + 0.35)), 5 * s + T * 9 + j * 1.57
	local air = box * V(0, 50, 0) + V(math.sin(a) * 9 * s + math.sin(j * 1.57) * 8 * s, long * s, math.cos(a * 0.9) * 9 * s + math.cos(j * 1.57) * 8 * s)
	return if down <= 0 then air else air:Lerp(laid(w, T, j, s, lid), down) + OVER[j] * (9 * math.sin(math.pi * down) * s) -- outwards round the lid's edge, not through it
end

-- lays ribbon j as cloth: one smooth curve through its joints, its flat side carried from joint to joint and slowly turned
local function drape(w, T, j, box, lid)
	local r, K = w.Set.strands[j], w.K
	local before = ribbon(w, T, j, 0, box, lid)
	local at, flat = before, OVER[j]:Cross(Vector3.yAxis)
	local tight, free = smooth(span(T, K.pull, K.pull + 0.16)), smooth(span(T, K.burst, K.burst + 0.3))
	local gone = if j == 1 then w.hold else K.burst
	local lies = smooth(span(T, K.land, K.grab)) * (1 - smooth(span(T, gone, gone + 0.15))) -- flat on the lid as far as its edge
	if j == 1 and T >= gone and r.beams[1].TextureLength == 1 then -- in the air its spans change their length: the folds keep theirs
		for i = 1, HELD * SPANS do
			r.beams[i].TextureMode, r.beams[i].TextureLength = Enum.TextureMode.Wrap, 9
		end
	end
	local flies, lens = smooth(span(T, w.hold, w.hold + 0.45)), w.Space:PointToObjectSpace(workspace.CurrentCamera.CFrame.Position)
	for i = 0, SPANS do
		local s = i / SPANS
		local after = if i < SPANS then ribbon(w, T, j, (i + 1) / SPANS, box, lid) else at * 2 - before
		local way = after - before
		way = if way.Magnitude > 0.01 then way.Unit else V(0, 1, 0)
		flat -= way * flat:Dot(way)
		flat = if flat.Magnitude > 0.05 then flat.Unit else way:Cross(V(0, 0, 1)).Unit
		local held = if j == 1 then 1 else 0 -- the one he pulls narrows to his fist and hangs quieter; the harder he pulls, the thinner it gets
		local grasp = held * smooth(span(T, K.land, K.grab)) * smooth(span(s, 0.1, HELD))
		local wide = (WIDE + (GATHERED - WIDE) * grasp) * (1 - 0.25 * held * tight * w.tug.k)
		local shows = 0
		if j == 1 then
			local e = math.max(0, (s - HELD) / (1 - HELD))
			wide += ((if e > 0 then GATHERED else 2.5 + (GATHERED - 2.5) * smooth(span(s, HELD - 0.2, HELD))) - wide) * flies
			wide += ((LOOSE - GATHERED) * (if e == 1 then 1 elseif e > 0 then 0.6 * math.max(1 - tight, flies) else 0)) * grasp
			shows = math.max(flies, if e > 0 then grasp else 0)
			if shows > 0 then -- his end of it, and all of it in the air, shows the lens its broad side
				local face = way:Cross(lens - at)
				face = if face.Magnitude > 0.05 then face.Unit else flat
				flat = flat:Lerp(if face:Dot(flat) < 0 then -face else face, shows).Unit
			end
		end
		-- pulled tight it turns its flat side to the lens beside him
		local turn = ((0.9 - 0.6 * held) * math.sin(4.2 * s + 1.7 * T + 1.6 * j) + 1.3 * held * tight) * (1 - lies * (1 - span(s, RIM - 0.05, RIM + 0.2))) + (1 - held) * free * (4 * s + 3 * (T - K.burst))
		turn += (0.55 * math.sin(5 * s - 5 * T) - turn) * shows
		local cf = CFrame.fromMatrix(at, way, flat) * CFrame.Angles(turn, 0, 0)
		r.ends[i + 1].CFrame = cf
		if i > 0 then
			r.beams[i].Width1 = wide
		else -- its other end is cut like the first one, seen as soon as it is loose
			local q, off = wide / 4, T >= gone + 0.06 and T < K.cut
			for k, side in { 1, -1 } do
				local b = r.heads[k]
				if b.Enabled ~= off then
					b.Enabled = off
				end
				if off then
					r.points[2 * k + 3].CFrame, r.points[2 * k + 4].CFrame = cf * CF(0, side * q, 0), cf * CF(-0.75 * wide, side * q * 1.9, 0)
					b.Width0, b.Width1 = 2 * q, 0.05
				end
			end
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

-- the pleats in fist h: cf = how the ribbon goes through it (set space), nil = it holds none. Without h: both away, in the ribbon's colour
local function pleats(w, h, cf)
	local c = w.skin[2]
	for i, list in w.Set.bunch do
		for _, e in if h == nil or i == h then list else {} do
			if h == nil then
				e.p.Color = Color3.new(c.R * e.shade, 0.93 * c.G * e.shade, 0.75 * c.B * e.shade)
			end
			e.p.Parent = if cf then w.Folder else nil
			if cf then
				e.p.CFrame = w.Space * cf * e.at
			end
		end
	end
end

-- one tug at the ribbon: the player's press (1), or he by himself while nobody presses
local function tug(w, film, power)
	local g, FX = w.tug, w.FX
	g.at, g.power, g.side = film.Real, power, -g.side
	w.Sfx("ClothRush", { Volume = (0.25 + 0.4 * g.k) * power, Pitch = 1.1 + 0.6 * g.k })
	if w.Calm then
		return
	end
	w.Me:Flap(0.4 + 0.6 * g.k * power)
	g.swing += 7 * power -- the loose end flies up
	if g.hop <= 0 then
		g.up = (7 + 11 * g.k) * power
	end
	local at = w.Space * w.box * V(math.random(-16, 16), 38 + 20 * g.open, 25)
	FX.Burst("GiftLeak", function()
		return FXKit.layers(R.twinkles(6), R.stars(5, 34))
	end, at, w.rare, 0.4 + g.k)
	FX.Chunks({ At = at, N = 2 + math.floor(3 * g.k), R = 2, Dir = V(0, 0.7, 0.8), Spread = 0.8, Speed = 34 + 30 * g.k, Size = { 0.5, 1.3 }, Near = 14, Life = 0.7, Colors = { WHITE, w.skin[2], w.rare }, Glow = true })
	FX.Dust({ At = w.Me.Feet.Position + V(0, 0.4, 0.4), N = 5, R = 0.6, Out = 10, S0 = 0.6, S1 = 2.4, Life = 0.6, Color = DUST, Alpha = 0.45, Clear = V(-1, 0, 0) })
end

-- the pull. The film's clock stands still, the front wall still up, until the ribbon gives; the picture lives on, in real seconds.
-- Returns the scene second
local function haul(w, film)
	local g, K, T, q = w.tug, w.K, film.T, w.tug.q
	local dt = film.Real - g.real
	g.real = film.Real
	if q and not g.gone and T >= w.hold then
		if not q.Done and T < K.burst then
			film.T, film.Hold, T = w.hold, 1, w.hold
			-- the swell into the burst begins two seconds before it: by the clock, or by how fast the player taps
			local took = film.Real - g.from
			local left = (K.burst - T) * w.pace + math.min(PULL - took, if g.taps > 2 then took * (1 - q.Value) / q.Value else PULL)
			if g.peak == 0 and left < 2 then
				g.peak = film.Real + left
				w.Sfx("RiserReverse", { Land = left, Volume = 0.6 })
			end
		else
			g.gone, film.Hold, w.power = true, nil, math.max(0, (q.Value - 0.25) / 0.75) -- nobody pulled: a quarter, and the burst it always had
			if q.Done then
				local left = (K.burst - T) * w.pace / FilmSpeed.Rate()
				w.Sfx("RibbonUnwrap")
				if math.abs(film.Real + left - g.peak) > 0.3 then
					w.Sfx("RiserReverse", { Land = left, Volume = 0.6 })
				end
				if q.Value >= 0.999 then -- it gives sooner than the music was told
					w.Sfx("CueGift", { Land = left })
				end
			else -- a skip, or a frame so long that it slept through it
				q:Stop()
			end
		end
	end
	local on = T >= K.pull and T < K.burst
	if g.taps > g.seen then
		g.seen = g.taps
		tug(w, film, 1)
	elseif on and not g.gone and film.Real - g.at > 0.6 then
		tug(w, film, 0.5)
	end
	local age, moves = film.Real - g.at, on and not w.Calm
	g.k += ((if q then q.Value else 0) - g.k) * math.min(1, dt * 10)
	g.legs += (g.side - g.legs) * math.min(1, dt * 12)
	g.swing += (-42 * g.sway - 3.6 * g.swing) * math.min(dt, 0.05) -- and swings out
	g.sway += g.swing * math.min(dt, 0.05)
	g.jerk = if moves then g.power * math.min(1, age * 20) * math.exp(-6 * age) else 0
	g.rock = if moves then 0.012 * (0.4 + g.k) * math.sin(film.Real * 62) + 0.05 * g.jerk * g.side * math.sin(age * 24) else 0
	if g.hop > 0 or g.up > 0 then
		g.up -= 80 * dt
		g.hop = math.max(0, g.hop + g.up * dt)
		if g.hop == 0 then
			if on and g.up < -4 then
				w.Sfx("BodyThud", { Volume = 0.2 + 0.3 * g.k, Pitch = 0.7 })
				w.FX.Dust({ At = w.Space * (SPOT + V(0, 1, 23)), N = 8, R = 14, Out = 16, S0 = 2, S1 = 6, Life = 0.7, Color = DUST, Alpha = 0.5 })
			end
			g.up = 0
		end
	end
	if T < K.burst then
		g.open = smooth(span(T, K.pull, K.pull + 0.15)) * (0.06 + 0.26 * g.k) + 0.05 * g.jerk + 0.3 * span(T, w.hold, K.burst) ^ 2
	end
	if q and not w.Calm then
		g.near += (math.min(1, 0.1 * (film.Real - g.from) + 0.7 * g.k) - g.near) * math.min(1, dt * 2.5)
	end
	return T
end

-- his body in the pull, in degrees. He stands side-on to the box as at a tug of war, so the lens sees his face and not only his wings:
-- the right arm goes out along the ribbon, the left fist holds its end to the chest, one leg is braced, the other bent under him, and
-- every tug throws the chest and the head back and the elbows in. x = what lies on top of the pose (it is "fallBrace", for its strained
-- face), e = how much of it, lean = how far back he hangs, to = the way to the box (set space)
local SIDE = rad(80)

local function strain(x, g, e, t, lean, to)
	local j, k, l, q, shake = g.jerk, g.k, 0.5 + 0.5 * g.legs, math.deg(lean), 1.2 * (0.4 + g.k) * math.sin(t * 47)
	local chest = V(-10 + 8 * j + shake, -20, 6 + 20 * j)
	local d = (CFrame.Angles(lean, SIDE, 0) * CFrame.Angles(rad(chest.X), rad(chest.Y), rad(chest.Z))):VectorToObjectSpace(to)
	local want = { Waist = chest, Neck = V(-4 + 12 * j, 6, 14 * j), RArm = V(math.deg(math.atan2(-d.Z, -d.Y)) - 26 * j - shake, 0, math.deg(math.asin(math.clamp(d.X, -1, 1)))), RElbow = V(6 + 56 * j, 0, 0),
		LArm = V(22 - 52 * j + shake, 0, 16), LElbow = V(78 + 24 * j, 0, 0), RLeg = V(6 + 6 * l, 0, 34 - q), RKnee = V(-4 - 12 * l, 0, 0), LLeg = V(50 + 10 * k - 8 * l, 0, -4 - 0.45 * q), LKnee = V(-88 - 14 * k + 14 * l, 0, 0) }
	for i, v in want do
		x[i] = (v * rad(1) - (BodyPose.POSES.fallBrace[i] or V())) * e
	end
	x.RootMove = V(0, -0.4 * e, 0) -- down until his feet stand on the meadow
end

-- a pose of his own stands in the track under the name of a shared one, for the face that goes with that name (Sets: MOOD); what his own
-- differs from it lies on top. acts = { { scene second, shared pose, own pose, seconds into it } }
local function own(me, x, acts, T)
	local n, sink = 0, 0
	for i, a in acts do
		n = if T >= a[1] then i else n
	end
	for back = 0, 1 do
		local a = acts[n - back]
		if a then
			local e = smooth((T - acts[n][1]) / acts[n][4])
			e = if back == 0 then e else 1 - e
			local shared = BodyPose.POSES[a[2]]
			for _, j in JOINTS do
				x[j] = (x[j] or V()) + ((a[3][j] or V()) * rad(1) - (shared[j] or V())) * e
			end
			sink += (a[3].RootDrop or V()).X * e
		end
	end
	x.RootMove = (x.RootMove or V()) - V(0, sink * me.rig.drop, 0)
end

-- a pet as it stands, read off its parts: half its width, its lowest point and its height, how far its feet and what else is low stand
-- out in front of its middle
local function measure(st, rp)
	local m = st.pvc.BuildPetModel(rp.SpeciesId, rp.Scale, "None", true)
	local base, boxes, b = m:GetPivot(), {}, { half = 0, low = 99, tall = 0, ahead = 0 }
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < 1 then
			local at, h = base:PointToObjectSpace(p.Position), p.Size / 2
			table.insert(boxes, { at, h })
			b.half, b.low, b.tall = math.max(b.half, math.abs(at.X) + h.X), math.min(b.low, at.Y - h.Y), math.max(b.tall, at.Y + h.Y)
		end
	end
	for _, e in boxes do
		if e[1].Y - e[2].Y < b.low + 1.3 then
			b.ahead = math.max(b.ahead, e[2].Z - e[1].Z)
		end
	end
	m:Destroy()
	return b
end

-- a pet as a shape of light, its own colours coming through a little; dark = as a shadow
local function veil(st, p, dark)
	st.pvc.SetRevealSilhouette(p.m, true, if dark then Color3.fromRGB(78, 58, 150) else p.color)
	local h = p.m:FindFirstChild("Silhouette")
	if h then
		h.FillColor, h.FillTransparency = if dark then Color3.fromRGB(8, 8, 14) else WHITE:Lerp(p.color, 0.35), if dark then 0 else 0.25
	end
	for _, d in p.m:GetDescendants() do -- its round shadow on the grass is enough: the engine's costs the pet twice
		if d:IsA("BasePart") then
			d.CastShadow = false
		end
	end
end

-- The card of a pet, right of the pile over the other rewards: it flies in from the right, the one before it leaves over the upper
-- edge, and its odds count up (still = at once)
local AT, HIGH, WIDE = Vector2.new(0.785, 0.25), 0.28, 0.37 -- its middle, its height and the most of the picture's width it takes
local EACH, COUNT = 1.05, 1.1 -- seconds from one card to the next, and the last one's count
local function leave(w, by)
	local c = w.card
	w.card = nil
	if c then
		TweenService:Create(c.Card, TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = c.Card.Position + by }):Play()
		task.delay(0.27, c.Destroy)
	end
end
local function card(w, pet, seconds, still)
	local gui = Players.LocalPlayer.PlayerGui:FindFirstChild("CineUI")
	if not gui then
		return
	end
	leave(w, UDim2.fromScale(0, -0.45))
	local p = table.clone(pet)
	p.OneIn = 1 -- the card works the shown odds out itself (LuckMath.ShownOneIn); a granted pet has none
	local c, a = PetCard.Small(gui, p), gui.AbsoluteSize
	w.card = c
	local to = UDim2.fromScale(AT.X, AT.Y)
	c.Card.Size = UDim2.fromScale(math.min(1.8 * HIGH * a.Y / math.max(a.X, 1), WIDE), HIGH)
	c.Card.Position = if still or w.Calm then to else to + UDim2.fromScale(0.42, 0)
	c.Card.Visible = true
	if c.Card.Position ~= to then
		TweenService:Create(c.Card, TweenInfo.new(0.34, Enum.EasingStyle.Back), { Position = to }):Play()
	end
	if c.Odds and still then
		c.Odds.Show(c.OneIn)
	elseif c.Odds then
		local heard = 0
		c.Odds.Count(c.OneIn, seconds / FilmSpeed.Rate(), function(i, all)
			if w.card ~= c then
				return
			elseif i >= all then
				w.Sfx("HitBoom", { Volume = 0.3 })
				w.Shake(0.5, 0.25)
			elseif os.clock() - heard > 0.05 then
				heard = os.clock()
				w.Sfx("TimingTick", { Volume = 0.16 + 0.14 * i / all, Pitch = 0.95 + 0.75 * i / all })
			end
		end)
	end
end

-- The word of the film, from second `at` on. all = every pet of the box, the rarest last: one after the other loses its light and gets
-- its card; a skip shows the last one's. Returns the second by which it is read
local function who(w, cue, at, all)
	local st, best = w.St, all[#all]
	if not best then
		return at
	end
	for i, pet in all do
		local t, last = at + EACH * (i - 1), i == #all
		cue(t, { Keep = true, Do = function(film)
			local still = film.T - t > 0.25 -- a skip jumped over it
			for _, p in w.pets do
				if p.src == pet and p.m then
					st.pvc.SetRevealSilhouette(p.m, false)
					if p.rainbow and not p.m:FindFirstChild("Rim") then -- its own colours, and those of the mutation run round it
						local h = Instance.new("Highlight")
						h.Name, h.FillTransparency, h.OutlineTransparency, h.DepthMode, h.Adornee, h.Parent = "Rim", 1, 0.15, Enum.HighlightDepthMode.Occluded, p.m, p.m
					end
					if not still then
						w.FX.Burst("GiftWho", function()
							return FXKit.layers(Sets.Core(14), R.embers(20, 30), R.twinkles(14))
						end, (p.m:GetBoundingBox()).Position, p.color, if last then 1 else 0.6)
					end
				end
			end
			if still and not last then
				return
			elseif not still then
				w.Sfx("RevealPop", { Volume = 0.6 })
				w.Shake(0.4, 0.2)
			end
			card(w, pet, if last then COUNT else 0.7, still)
		end })
	end
	return at + EACH * (#all - 1) + COUNT + 0.35
end

local function boom(size)
	return function()
		return FXKit.layers(Sets.Core(size), R.embers(24, size), R.twinkles(12))
	end
end

-- paper for joy: small, and up out of the ground behind them. Thrown to all sides it came as slabs before the lens and over their faces
local function paper(n, c1, c2)
	local list = R.confetti(n, c1, c2, 46)
	for _, l in list do
		l.spec.size, l.spec.dir, l.spec.spread = FXKit.seq({ 0.55 }, 0.3), Enum.NormalId.Top, Vector2.new(34, 20)
	end
	return list
end

-- a later gift has three stories, by turns: the meteor, and the two of GiftWays (docs/FILM_VARIETY.md, section 10). nil = the meteor
-- The whole film is the meteor too, so after it come the other two first; where a session begins, and which way round it goes, is luck
local turn, step = math.random(3), math.random(2)
local function pick(w)
	local want = if RunService:IsStudio() then Players.LocalPlayer:GetAttribute("QAFilmWay") else nil
	if not w.Short then
		turn = 1
	end
	if w.Calm or not (w.Short or want == 2 or want == 3) then
		return nil
	end
	turn = (turn + step - 1) % 3 + 1
	local ok, ways = pcall(function()
		local found = script.Parent:FindFirstChild("GiftWays") -- looked up at each play: the tests swap it in the running game
		return if found then require(found) else {}
	end)
	if not ok then
		warn("GiftWays:", ways)
	end
	return if ok then ways[want or turn] else nil
end

function Gift.Film(w)
	w.Way = pick(w)
	if w.Way then
		return w.Way.Film(w, Gift.Kit)
	end
	local K, S, me, FX, st, d = if w.Short then SHORT else WHOLE, w.Set, w.Me, w.FX, w.St, w.Data
	local skin = SKINS[d.Skin or "Gift"] or SKINS.Gift
	w.K, w.flash, w.leapt = K, 0, false
	w.hold, w.pace, w.power = K.burst + FRONT - 0.02, if w.Short then 1.34 else 1.18, 0
	-- k = how far the ribbon has come, jerk = the last tug dying away, legs = the one in front, hop, up, rock = the box, open = the lid
	w.tug = { k = 0, jerk = 0, power = 0, at = -9, side = 1, legs = 1, taps = 0, seen = 0, hop = 0, up = 0, rock = 0, open = 0, near = 0, real = 0, from = 0, peak = 0, sway = 0, swing = 0, gone = false }
	w.extra = {}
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
	w.rare, w.skin, w.cash = rare, skin, cash(d)
	for i, list in { S.wrap, S.rib, S.orn, S.gem } do
		Sets.Paint(list, skin[i])
	end
	Sets.Paint(S.star, skin[2]:Lerp(WHITE, 0.2))
	local cloth = ColorSequence.new(Color3.new(skin[2].R, 0.93 * skin[2].G, 0.75 * skin[2].B):Lerp(WHITE, 0.08)) -- as warm as the band on the box, which has the scene's light
	for _, list in { S.cloth, S.heads } do
		for _, b in list do
			b.Color = cloth
		end
	end
	for i = 1, SPANS do -- the two short ones at his fists: their folds as large as on the long ones
		local b = S.strands[1].beams[i]
		b.TextureMode, b.TextureLength = if i > SPANS - 2 then Enum.TextureMode.Wrap else Enum.TextureMode.Stretch, if i > SPANS - 2 then 4 else 1
	end
	pleats(w)
	for _, b in S.shafts do
		b.Color, b.Enabled = ColorSequence.new(WHITE:Lerp(rare, 0.4), rare), false
	end
	for i, b in S.seam do
		b.Color, b.Enabled = ColorSequence.new(WHITE:Lerp(rare, if i == 1 or i == 4 then 0.75 else 0.1)), false
	end
	S.rim.Color, S.rim.Brightness = WHITE:Lerp(rare, 0.45), 0
	for _, b in S.leaks do
		b.Color, b.Enabled = ColorSequence.new(WHITE:Lerp(rare, 0.3), rare), false
	end
	-- it burns at the four corners of its underside, the box stays free between them
	w.fire = {}
	for i = 1, 4 do
		w.fire[i] = FX.Fire(i, { Size = 11, Color = Color3.fromRGB(255, 116, 30), Wake = 0.3, Smoke = Color3.fromRGB(122, 104, 150) })
	end
	-- the pets wait inside; larger than life like the gift, the rarest twice as big as the other two
	w.pets = {}
	for i, p in pets do
		local rp, last = table.clone(p), i == #pets
		local rainbow = rp.MutMod == "Rainbow" -- painted by the mutation it is one flat colour: here its own colours, and its rim runs through them
		rp.MutMod = if rainbow then "None" else rp.MutMod
		local real, shape = Sets.PetWidth(rp), Sets.PetShape(rp)
		local mean = math.sqrt(real * shape.Y)
		local size = math.clamp(mean * 1.6, 7, 9) * (if last then 1 else 0.55)
		local k = math.min(size / mean, 1.2 * size / math.max(real, shape.Y))
		rp.Scale = (tonumber(rp.Scale) or 1) * k
		w.pets[i] = { rp = rp, src = p, rainbow = rainbow, box = measure(st, rp), width = real * k, tall = shape.Y * k, deep = shape.Z * k, from = SPOT + V((i - (#pets + 1) / 2) * 10, 2.6, (i % 2) * 4), at = K.leap + 0.13 * (i - 1), color = Sets.RarityColor(p.Rarity) }
	end
	local star = w.pets[#pets]
	-- from the left: the third, he, the rarest, the second; all on the grass, nobody before anybody, the rarest three-quarters to the lens and
	-- half to him. How far the row reaches to both sides of the rarest, how high, and how far it leans to the lens
	local left, right, H, D = 2, 2, 6.4, 0
	w.mark = END
	for i = #w.pets, 1, -1 do
		local p, b = w.pets[i], w.pets[i].box
		p.turn = math.rad(if p == star then -15 elseif i == #w.pets - 1 then -18 else 18)
		local out = b.half * math.cos(p.turn) + 0.5 * p.deep * math.abs(math.sin(p.turn))
		if p == star then
			p.to, H, D = END - V(0, b.low, 0), math.max(H, b.tall - b.low), 0.4 * p.deep
			w.mark = END + V(-out - 2.2, 0, -0.6)
			left, right = out + 4.6, out
		elseif i == #w.pets - 1 then
			p.to = END + V(right + out + 0.4, -b.low, 1)
			right += 2 * out + 0.4
		else
			p.to = END + V(-left - out - 0.2, -b.low, 0.6)
			left += 2 * out + 0.2
		end
	end
	-- when he starts to run, when the first comes down and he with it, and when the rarest does
	w.flee, w.flat = if w.Calm then K.cut else math.max(K.burst + HOME, K.cut - 0.2), if w.Calm then K.cut else K.arrive
	local sits = K.arrive + 0.13 * math.max(#pets - 1, 0)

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
	cue(0, { Sfx = "CueGift", Real = true, Opts = { Land = (K.pull + K.burst - w.hold) * w.pace + PULL * FilmSpeed.Rate() } }) -- as if nobody pressed; it is aimed again when the ribbon gives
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
	cue(K.pull, { Sfx = "RibbonUnwrap", Do = function(film)
		local g = w.tug
		g.from = film.Real
		g.q = QteUI.Start({ Kind = "Mash", At = UDim2.fromScale(0.5, 0.74), Seconds = PULL, Need = 10, OnTap = function()
			g.taps += 1
		end })
	end })
	cue(K.burst, { Keep = true, Do = function() -- from here on they are there
		for _, p in w.pets do
			p.m = p.m or st.pvc.SpawnAerialPet(p.rp, w.Space * CFrame.lookAt(p.from, STAND + V(0, 3, 0)), 0, { Walk = true, GroundY = w.P(0, 0, 0).Y })
			if p.m then
				veil(st, p)
			end
		end
	end })
	cue(K.burst, { Sfx = "HitBoom", Do = function()
		local p, k = w.Space * (SPOT + V(0, 26, 0)), w.power
		if not w.Calm then
			w.Shake(1.7 + 0.5 * k, 0.6)
		end
		w.Flash(rare:Lerp(WHITE, 0.4), 0.28 + 0.03 * k)
		for _, b in S.shafts do
			b.Enabled = true
		end
		FX.Burst("GiftOpen", function()
			return FXKit.layers(Sets.Core(70), R.embers(40, 90), R.confetti(40, skin[1], skin[2], 90), R.twinkles(24), Sets.Flutter(TX.petal, 26, 2.4, 90, PETAL))
		end, p, rare, 1 + 0.35 * k)
		if COIN and w.cash then
			FX.Burst("GiftCoins", function()
				return FXKit.layers({ n = 28, spec = { tex = COIN, light = 0, influence = 0, color = ColorSequence.new(WHITE), life = NumberRange.new(1.2, 2), size = FXKit.seq({ 2.4 }, 0.8), alpha = FXKit.fade(0, 0.03, 0.85),
					speed = NumberRange.new(40, 120), drag = 1.4, accel = V(0, -55, 0), spin = NumberRange.new(-300, 300) } })
			end, p, nil, 0.4 + 1 * k)
		end
		FX.Chunks({ At = p, N = 30 + math.floor(26 * k), R = 14, Dir = V(0, 1, 0.2), Spread = 1, Speed = 130 + 35 * k, Size = { 1, 2.6 }, Near = 20, Life = 1.1, G = 70, Drag = 0.8, Colors = { skin[1], skin[2], WHITE, rare }, Glow = false })
		if k > 0.9 then -- pulled with all he had
			FX.Ring({ At = w.Space * SPOT, R0 = 30, R1 = 150, Sec = 0.8, H = 18, Color = rare })
		end
		w.flash = 1
	end })
	sound(K.burst, "HitMagic")
	sound(K.burst, "ChoirHit")
	for _, t in { K.burst + TUMBLE + 0.1, w.flee } do
		cue(t, { Do = function()
			if not w.Calm then
				me:Flap(1)
			end
		end })
	end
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
				st.pvc.SetRevealPose(p.m, "hop")
			end
		end })
		cue(arrive, { Sfx = "LandingBoom", Opts = { Volume = 0.6 }, Shake = { 0.8, 0.3 }, Do = function()
			local at = w.Space * (p.to * V(1, 0, 1)) -- the grass round them
			FX.Burst("GiftPet", function()
				return FXKit.layers(Sets.Core(12), R.embers(18, 34), R.twinkles(10))
			end, at + V(0, p.to.Y + 0.45 * p.tall, 0), p.color, if p == star then 1 else 0.5)
			if p == star then
				FX.Ring({ At = at, R0 = 2, R1 = 9, Sec = 0.4, H = 2.4, Color = p.color }) -- it ends before the lens
			end
			FX.Chunks({ At = at, N = 14, R = 2, Dir = V(0, 1, 0), Spread = 1.1, Speed = 40, Size = { 0.4, 1.1 }, Near = 14, Life = 1.1, Colors = TURF })
			FX.Dust({ At = at + V(0, 0.6, 0), N = 12, R = 0.4 * p.width, Out = 18, S0 = 1.5, S1 = 5, Life = 0.9, Color = DUST, Alpha = 0.5, Clear = V(0, 0, 1) })
			w.flash = 0.6
		end })
	end
	local set = (PetsConfig.Rarities[best and best.Rarity or ""] or { Reveal = "Pop" }).Reveal
	sound(K.arrive, "BodyThud", { Pitch = 0.8 })
	sound(sits + 0.02, if set == "Blackout" then "RevealSecret" elseif set == "DarkOrbit" then "RevealMythic" elseif set == "GoldBeam" then "RevealLegendary" else "PetJoy", { Volume = 0.8 })
	-- the right of the picture is theirs: the word, then the other rewards one by one
	local won, step = d.Tiles or {}, if w.Short then 0.22 else 0.3
	local named = math.max(K.named, who(w, cue, K.word, all), K.won + step * (math.min(#won, 4) - 1) + (if w.Short then 1.1 else 1.4)) -- all of it is read: they cheer
	if #won > 0 then
		cue(K.won, { Keep = true, Do = function()
			st.cine.Won(won, step)
		end })
	end
	cue(named, { Sfx = "Fanfare", Opts = { Volume = 0.6 }, Do = function()
		for _, p in w.pets do
			if p.m then
				st.pvc.SetRevealPose(p.m, "stand")
				st.pvc.SetRevealPose(p.m, "hop") -- for joy, on his back; its own trick jumps out of the top of the picture
			end
		end
		FX.Burst("GiftCheer", function()
			return FXKit.layers(paper(30, skin[1], skin[2]), R.twinkles(10))
		end, w.Space * (END + V(2, 2, -11)), rare, 1)
	end })
	-- each of them hops once when it has landed, and all of them for joy at the end
	for _, t in { sits + 0.5, named + 0.5 } do
		cue(t, { Sfx = "BodyThud", Opts = { Volume = 0.6, Pitch = 0.7 }, Shake = { 0.35, 0.2 }, Do = function()
			FX.Dust({ At = w.Space * (END + V(0, 0.5, 0)), N = 9, R = 3, Out = 15, S0 = 1, S1 = 3.6, Life = 0.8, Color = DUST, Alpha = 0.5, Clear = V(0, 0, 1) })
		end })
	end
	-- the thump sat him down; it calls him, he looks up at it, and gets up
	w.gives = sits + (if w.Short then 0.7 else 1.1)
	sound(w.gives, "ClothRush", { Volume = 0.5 })
	if star and not w.Short then
		sound(sits + 0.9, "PetGreet", { Volume = 0.6 })
	end

	-- the last picture, the lens as high as half the rarest, so that no snout hides an eye: the whole row, left of what they are
	local mid, whole = END.X + (right - left) / 2, right + left
	local size = workspace.CurrentCamera.ViewportSize
	local wide, eye = 12 / 21 * size.X / math.max(size.Y, 1), math.clamp(0.5 * H, 3.2, 5) -- half a picture's width, one stud before the lens
	local near, aim = Sets.Frame({ Eye = eye, Mm = 21, Top = H + 0.6, Front = D, Near = D + 1, FeetAt = 0.87, TopAt = 0.15, From = math.max(13, whole / (0.98 * wide) + 2) })
	local sky = { Tint = Color3.fromRGB(255, 250, 240), Contrast = 0.1, Saturation = 0.12, In = 0.1 }
	-- he pulls, seen from his side: the lens creeps in the further the ribbon comes
	local function creep(a, b)
		return function()
			return w.Space * a:Lerp(b, w.tug.near)
		end
	end
	local pulls = { Pace = w.pace, Cam = creep(V(-13, 1.7, 70), V(-11, 1.2, 72.5)), Look = creep(V(21, 17, 20), V(25, 17, 29)), Mm = 18, Hand = 0.4 }
	-- from behind him: the front wall comes down before his feet, and the light throws him past the lens head over heels
	local open = { Pace = if w.Short then 1.3 else 1.1, Cam = { V(3, 2.2, 71), V(1, 4, 67) }, Look = { V(0, 27, -20), V(0, 13, -20) }, Mm = { 20, 24 }, Hand = 0.3, Ease = "InOut", Grade = { Tint = WHITE:Lerp(rare, 0.08), Contrast = 0.1, Saturation = 0.08, In = 0.15 } }
	local over = { Pace = if w.Short then 1.62 else 1.43, Cam = { V(15, 5.6, 50), V(13, 4.6, 52) }, Look = function()
		local p = w.pets[#w.pets]
		return if p and p.at0 then (w.Space * p.at0):Lerp(me.Head.Position, 0.6 * smooth(span(w.Film.T, K.cut - 0.6, K.cut - 0.1))) else w.P(0, 16, -20) -- at last on both: it comes down on him
	end, Mm = 21, Hand = 0.4, Ease = "Linear" }
	local hero = { Cam = { V(mid - 2.6, eye - 1, END.Z + near + 1.6), V(mid + 0.6, eye, END.Z + near) }, Look = V(mid + 0.24 * wide * near, aim, END.Z), Mm = 21, Ease = "Out", Hand = 0.2, Grade = { Tint = WHITE:Lerp(rare, 0.05), Contrast = 0.06, Saturation = 0.12, In = 0.4 } }
	if w.Short then
		shot(0, { Cam = { V(-15, 2, 60), V(-11, 3, 57) }, Look = { V(0, 62, -20), V(0, 20, -20) }, Mm = 21, Hand = 0.45, Ease = "Out", Grade = sky })
		shot(K.pull - 0.05, pulls)
		shot(K.burst, open)
		shot(K.leap + 0.05, over)
		shot(K.cut, hero) -- he runs at the lens, they come down on him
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
		end, Mm = { 36, 50 }, Hand = 0.5, Ease = "Linear" }) -- never still
		-- 4: the chutes
		shot(K.chute - 0.05, { Pace = 1.4, Cam = { V(74, 128, 66), V(66, 96, 60) }, Look = gift(52), Mm = { 23, 26 }, Hand = 0.4, Roll = { 6, -4 } })
		-- 5: it lands before him
		shot(K.chute + 0.82, { Cam = { V(-16, 1.8, 61), V(-11.5, 2.8, 57) }, Look = { V(0, 74, -20), V(0, 21, -20) }, Mm = { 20, 22 }, Hand = 0.45, Ease = "InOut" })
		-- 6: a ribbon comes down into his hand
		shot(K.grab, { Pace = 1.25, Cam = { V(-3.2, 5.5, 33.2), V(-3.5, 5.7, 35) }, Look = function()
			return me.Hand.Position:Lerp(me.Head.Position, 0.5) + V(0, 0.5, 0)
		end, Mm = { 40, 47 }, Hand = 0.25, Ease = "InOut" })
		shot(K.pull - 0.05, pulls)
		shot(K.burst, open)
		shot(K.leap + 0.05, over)
		shot(K.cut, hero) -- he runs at the lens, they come down on him
	end
	local track = if w.Short then { { 0, "awe", 0.05 }, { K.land + 0.01, "startleJump" }, { K.land + 0.36, "reachOut", 0.15 } }
		else { { 0, "stand", 0.01 }, { K.look + 0.4, "awe", 0.35 }, { K.chute + 0.7, "shield", 0.3 }, { K.land + 0.01, "startleJump" }, { K.grab - 0.25, "catchRibbon", 0.3 } }
	table.insert(track, { K.pull, "fallBrace", 0.14 })
	for _, k in if w.Calm then { { K.burst + 0.02, "shield", 0.1 }, { K.snap + 0.1, "gasp", 0.25 } }
		-- the ribbon gives, the light folds him in half, he kicks, rolls up, lands in a crouch and jumps at his pets
		else { { w.hold + 0.03, "startled", 0.1 }, { K.burst, "gustHit", 0.07 }, { K.burst + 0.24, "flail", 0.12 }, { K.burst + 0.5, "tumble", 0.1 }, { K.burst + TUMBLE - 0.06, "spring", 0.08 }, { K.burst + TUMBLE + 0.1, "leap", 0.12 }, { K.burst + HOME, "cheer", 0.1 } } do
		table.insert(track, k)
	end
	w.acts = if w.Calm then { { K.cut, "cheer", WITH, 0.01 } } else { { w.flee, "gasp", RUNS, 0.12 }, { w.flat, "gasp", SITS, 0.1 }, { sits + 0.4, "gasp", SEES, 0.2 }, { w.gives, "cheer", WITH, 0.32 } }
	table.insert(w.acts, { named, "cheer", JOY, 0.16 })
	table.insert(w.acts, { named + 0.85, "cheer", WITH, 0.35 })
	for _, a in w.acts do
		table.insert(track, { a[1], a[2], a[4] })
	end
	local length = K.Length + named - K.named
	return {
		Length = length, Settle = length - 1.9, Track = track, Shots = shots, Cues = cues, -- a skip leaves the time to read the card and the tiles
		Slow = { { At = K.burst + 0.1, Speed = 0.2, For = if w.Short then 0.45 else 1.0, In = 0.06, Out = 0.12 },
			{ At = K.cut + 0.01, Speed = 0.35, For = 0.25, In = 0.05, Out = 0.06 } }, -- he runs at the lens and they hang over him: time to see it before they land
		Look = LOOK,
		Start = function()
			FX.Air({ tex = TX.petal or TX.feather, Box = V(120, 70, 120), rate = 18, life = NumberRange.new(2.6, 4.4), size = FXKit.seq({ 0.5, 0.7, 0.6 }, 0.3), alpha = FXKit.fade(0.1, 0.15, 0.6), speed = NumberRange.new(2, 7), accel = V(2, -2, 0), light = 0.2,
				spin = NumberRange.new(-90, 90), spread = Vector2.new(180, 180), color = ColorSequence.new(Color3.fromRGB(255, 196, 226)) })
			me:Mode("idle")
		end,
	}
end

function Gift.Step(w, film, dt)
	if w.Way then
		return w.Way.Step(w, film, dt)
	end
	local T, K, S, me, st, g = haul(w, film), w.K, w.Set, w.Me, w.St, w.tug
	w.flash = math.max(0, w.flash - dt * 2.6)
	local box = frameOf(w, T)
	local world, lid = w.Space * box, lidOf(w, T, box)
	w.box = box
	S.floor:PivotTo(world)
	w.Show(S.low, w.Short or T >= K.down)
	w.Show(S.decks, not w.Short and T < K.look)
	w.Show(S.deck, not w.Short and T < K.land)
	w.Show(S.sea, not w.Short and (T < K.look or T >= K.chute - 0.05 and T < K.chute + 0.82)) -- from the meadow its rim hides the sea
	-- the walls fall open, the front one while he still pulls, the others one a moment after the other
	for i, m in S.walls do
		local t0 = K.burst + (if i == 3 then FRONT else 0.05 * i)
		local u = span(T, t0, t0 + 0.42)
		local b = span(T, t0 + 0.42, t0 + 0.9)
		local o = u * u - (if i == 3 then 0.03 else 0.14) * math.sin(math.pi * b) * (1 - b) -- the front one hardly bounces: time is slow then, and it would hang before the lens
		m:PivotTo(world * CFrame.Angles(0, (i - 1) * math.pi / 2, 0) * CF(0, 0, -22) * CFrame.Angles(-math.pi / 2 * o, 0, 0))
	end
	local lidOn = T < K.cut
	if S.open ~= not lidOn then -- the last picture: a free meadow behind them
		S.open = not lidOn
		for _, m in S.walls do
			m.Parent = if lidOn then w.Folder else nil
		end
		S.floor.Parent = if lidOn then w.Folder else nil
		for _, m in S.tufts do
			m.Parent = nil
		end
		for _, b in S.cloth do
			b.Enabled = lidOn
		end
	end
	if S.lidOn ~= lidOn then
		S.lidOn = lidOn
		S.lid.Parent = if lidOn then w.Folder else nil
		S.bow.Parent = S.lid.Parent
	end
	if lidOn then
		S.lid:PivotTo(w.Space * lid)
		S.bow:PivotTo(w.Space * lid * CF(0, 5, 0))
	end
	-- the light under it
	local gap = 52 * math.sin(g.open) - 4 -- its rim comes down so far over the walls
	local shine = if T >= K.pull and T < K.burst then math.clamp(gap / 2, 0, 1) * (1 - smooth(span(T, w.hold + 0.02, w.hold + 0.2))) else 0
	for i, b in S.seam do
		b.Enabled = shine > 0
		if shine > 0 then
			local wide, beat = ({ 2.6 * gap + 8, 1.7 * gap + 2.2, 1.1 * gap + 1, 2 * gap + 5, 1.3 * gap + 1 })[i] * shine, 1 + 0.25 * g.jerk
			if i <= 3 then
				b.Attachment0.Position, b.Attachment1.Position = box * V(-24, 36 + 0.5 * gap, 22.6), box * V(24, 36 + 0.5 * gap, 22.6)
				b.Width0, b.Width1 = wide * beat, wide * beat
			else -- the wedge: as wide as the lid stands open at the front, nothing at its hinge
				b.Attachment0.CFrame, b.Attachment1.CFrame = box * CF(-22.3, 36 + 0.5 * gap, 22.6) * CFrame.Angles(0, math.pi / 2, 0), box * CF(-22.3, 36, -16) * CFrame.Angles(0, math.pi / 2, 0)
				b.Width0, b.Width1 = wide * beat, 0.6
			end
		end
	end
	S.rim.Parent.Position, S.rim.Brightness = world * V(-4, 38 + 0.5 * gap, 31), (1.2 + 1.6 * g.k + g.jerk) * shine
	for i, b in S.leaks do
		b.Enabled = shine > 0
		if shine > 0 then
			local x, sway = (i - 4) / 3, if w.Calm then 0 else math.sin(film.Real * 1.9 + i * 2)
			local from = box * V(19 * x, 36 + 0.5 * gap, 22.8)
			b.Attachment0.Position, b.Attachment1.Position = from, from + V(0.75 * x + 0.1 * sway, 0.5 - 0.1 * sway, 1) * (24 + 34 * g.k + 10 * g.jerk)
			b.Width0, b.Width1 = 0.7 * gap * shine, (5 + 9 * g.k) * shine
		end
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
	w.lid = lid
	local stand = if T >= K.pull - 0.05 and T < K.burst then HAUL else STAND
	-- its light: on his face while it falls, out of the box when it opens
	local fall01 = if T < K.chute then smooth(span(T, K.look - 0.4, K.chute)) else 0
	local star = w.pets[#w.pets]
	local leaps = star and star.at0 and T >= K.leap and T < K.hero -- its shady side turned dark over the lens: a warm light leaps with it
	S.glow.Color = if leaps then LAMP elseif T < K.pull then w.skin[2] elseif T < K.leap then w.rare else LAMP:Lerp(w.rare, 0.3)
	S.glow.Parent.Position = w.Space * (if leaps then star.at0 + V(4, -0.3 * star.tall, 0.6 * star.tall + 6) elseif T < K.land - 0.2 or T >= K.grab and T < K.pull then STAND + V(3, 10, -9) elseif T >= K.pull and T < K.burst then SPOT + V(-4, 26, 62) elseif T < K.hero then SPOT + V(0, 16, 6) else END + V(-1, 7, 10)) -- at the end from beside the lens
	-- low: it shines through its walls, and they turn into paper lamps with their pattern gone
	S.glow.Brightness = 2 * fall01 + (if T >= K.grab and T < K.pull then 0.9 elseif T >= K.pull and T < K.burst then 0.35 + 1.25 * g.k elseif T >= K.leap then 0.8 elseif T >= K.burst then 0.3 else 0) + (if T >= K.burst and T < K.leap then 0.2 else 0.7) * w.flash

	-- the pets: shapes of light with a bright rim, then over the lens and down on him
	for _, p in w.pets do
		local rim = p.rainbow and p.m and (p.m:FindFirstChild("Rim") or p.m:FindFirstChild("Silhouette"))
		if rim then
			rim.OutlineColor = Color3.fromHSV(0.25 * film.Real % 1, 0.7, 1)
		end
		if p.m and not p.done then
			local q, long = T - p.at, K.arrive - K.leap
			local u = if q > 0 then math.min(go(q) / go(long), 1) else 0
			local at = p.from:Lerp(p.to, u) + V(0, 80 * u * (1 - u) * (1 + 0.3 * w.power), 0)
			p.at0 = at + V(0, 0.45 * p.tall, 0)
			local face = CFrame.lookAt(V(), if u < 1 then (p.to - p.from) * V(1, 0, 1) else V(0, 0, 1)) -- lands looking at the lens
			local want = CFrame.lookAt(V(), V(math.sin(p.turn), 0, math.cos(p.turn)))
			local off = smooth(6 * u) -- it leans back, pushes off, and dives
			local pitch = -0.2 * smooth(span(q, -0.22, 0)) * (1 - off) + 0.5 * math.cos(1.5 * math.pi * u) * off
			st.pvc.MoveRevealPet(p.m, w.Space * CF(at) * face:Lerp(want, smooth(u)).Rotation * CFrame.Angles(pitch, 0, 0), true)
			p.done = u >= 1
		end
	end

	-- him: he looks up, is pushed back a step by the landing, hangs on the ribbon with his whole weight, goes over backwards with it, comes
	-- up running, sees what comes, runs the other way, and lies under it
	local push = if T >= K.pull - 0.05 then 0 else 1.6 * smooth(span(T, K.land, K.land + 0.16)) * (1 - smooth(span(T, K.land + 0.3, K.land + 0.7)))
	local tight, give = smooth(span(T, K.pull, K.pull + 0.15)), if w.Calm then 0 else span(T, w.hold, K.burst) ^ 2
	local lean, side = tight * (0.14 + (if w.Calm then 0.2 else 0.6) * g.k + 0.14 * g.jerk) + 0.4 * give, SIDE * tight * (1 - smooth(span(T, K.burst, K.burst + 0.3)))
	local back = tight * (1.3 + (if w.Calm then 0.8 else 1.9) * g.k + 0.3 * g.jerk) + 1.2 * give
	local x, high = w.extra, 0
	table.clear(x)
	me.Extra = x
	if T >= K.burst then -- the light takes him off his feet; whoever wants less motion sees him only step back
		local gone = 1 - smooth(span(T, K.leap, K.cut))
		local run = span(T, K.burst + TUMBLE + 0.1, K.burst + HOME)
		lean, back = if w.Calm then lean * (1 - smooth(span(T, K.burst, K.burst + 0.2))) else 0, if w.Calm then back * gone else 12 * (1 - run * (1.5 - 0.5 * run * run))
		if not w.Calm then
			high = 10 * run * (1 - run)
		end
	end
	local fly = if w.Calm then 1 else span(T, K.burst, K.burst + TUMBLE)
	if T >= K.burst and fly < 1 then
		local H, tip = me.StandY, 0.54 + 0.6 * g.k -- as far back as he leaned
		local y, z = H * math.cos(tip), 2.5 + 1.9 * g.k + H * math.sin(tip)
		y += (H - y) * fly + (18 + 6 * w.power) * fly * (1 - fly)
		z += (12 - z) * (1 - (1 - fly) ^ 2)
		me.Feet = w.Space * CF(STAND + V(0, y, z)) * CFrame.Angles(tip + (2 * math.pi - tip) * glide(fly, 1, 0, 0.8, 1, 0.2), side, 0) * CF(0, -H, 0)
		local kick = 0.45 * math.sin(math.pi * span(T, K.burst + 0.1, K.burst + 0.6)) * math.sin(T * 26)
		x.LArm, x.RArm, x.LLeg, x.RLeg = V(kick, 0, 0), V(-kick, 0, 0), V(-kick, 0, 0), V(kick, 0, 0)
	elseif T >= w.flee then -- he runs for it; the thump throws him up and sits him down there, half turned to who has come
		local q = if w.Calm then 1 else span(T, w.flat, w.flat + 0.3)
		me.Feet = w.Space * CF(if w.Calm then w.mark else STAND:Lerp(w.mark, span(T, w.flee, w.flat)) + V(0, 7 * q * (1 - q), 0)) * CFrame.Angles(0, if w.Calm then math.pi + 0.3 else math.pi * smooth(span(T, w.flee, w.flee + 0.16)) + 0.3 * q, 0)
	else
		me.Feet = w.Space * CF(stand + V(0, high, push + back)) * CFrame.Angles(lean, side, 0)
	end
	if tight > 0 and T < K.burst then
		strain(x, g, tight * (if w.Calm then 1 else 1 - smooth(span(T, w.hold + 0.03, w.hold + 0.13))), if w.Calm then 0 else film.Real, lean, (lid * V(0, 8.7, 26.9) - stand - V(0, 4.3, back + 2)).Unit)
	end
	-- the end: his poses, his legs as he runs, and his head when he is content
	own(me, x, w.acts, T)
	if T >= w.flee then
		if T < w.flat then
			local s = V(0.9 * math.sin(T * 26))
			x.LLeg, x.RLeg = x.LLeg + s, x.RLeg - s
		end
		local idle = smooth(span(T, w.acts[#w.acts][1], w.acts[#w.acts][1] + 0.6)) * math.sin(T * 2.6)
		x.Neck += V(0, 0.05 * idle, 0.07 * idle)
	end
	local last = w.pets[#w.pets]
	me.Look = if T >= w.flee then nil elseif T > K.look - 0.3 and T < K.chute then w.Space * (SPOT + V(0, 44, 0)) -- high enough to look up, low enough for the lens to see his face
		elseif T < K.land then w.Space * (SPOT + V(0, math.min(fall(K, T), 400) + 20, 0)) elseif T < K.pull then w.Space * (SPOT + V(0, 40, 0)) elseif T < K.burst + (if w.Calm then 0 else TUMBLE) then nil elseif T < K.leap then w.Space * (SPOT + V(0, 20, 0))
		elseif last and last.at0 then w.Space * last.at0 else nil
	if T >= K.land and T < K.land + 0.5 or T >= K.burst and T < K.burst + TUMBLE then
		me:Mode("shake")
	elseif w.Calm or T < K.pull or T >= w.flat then -- in between they beat with every tug, once more as he jumps up, and as he runs
		me:Mode("idle")
	end
	local back2 = if T < w.flee then 0 elseif w.Calm then 1 else smooth(span(T, w.flat - 0.1, w.flat + 0.1)) -- beside them his wings lie back: spread, they stood before the pets
	local bend = if back2 > 0 then { -14 * back2, 50 * back2, -24 * back2, 36 * back2 } elseif tight > 0 and T < K.burst then { -14 * tight, 50 * tight, -24 * tight, 36 * tight } else nil -- (as he pulls they lie back: a large pair stood before his hands and the ribbon in them)
	me:Bend(bend, bend)
end

-- the ribbons, when he stands as he will be seen: a frame later they hung beside his hand
function Gift.Late(w, film)
	if w.Way then
		return w.Way.Late(w, film)
	end
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	if not w.lid then
		return
	end
	if T < K.cut then
		local set = w.Space:Inverse()
		w.hand, w.fist = set * me.Hand.Position, set * (me.Model:FindFirstChild("LeftHand") or me.Model:FindFirstChild("Left Arm") or me.Hand).Position
		for j = 1, STRANDS do
			drape(w, T, j, w.box, w.lid)
		end
	end
	if T >= K.cut then
		for _, b in S.heads do -- (what was left of the ribbons hung in the air as small triangles)
			b.Enabled = false
		end
		local sky = Lighting:FindFirstChild("FilmSky") -- its white sun stood right behind the rarest and washed it out: here they stand against blue
		if sky and not (w.Calm and w.turned) then
			w.turned = true
			sky.SkyboxOrientation += V(0, 80, 0)
		end
	end
	pleats(w, 1, if T >= K.grab - 0.04 and T < K.cut then S.strands[1].ends[SPANS - 1].CFrame else nil)
	pleats(w, 2, if T >= K.pull + 0.1 and T < w.hold + 0.06 then S.strands[1].ends[SPANS].CFrame else nil)
end

function Gift.Clean(w)
	leave(w, UDim2.fromScale(0.42, 0))
	for _, b in w.Set.heads do
		b.Enabled = false
	end
	w.Set.rim.Brightness = 0
	pleats(w)
	if w.Way then
		return w.Way.Clean(w)
	end
	if w.tug.q then
		w.tug.q:Stop()
	end
	for _, p in w.pets do
		if p.m then
			w.St.pvc.RemoveRevealPet(p.m)
		end
	end
	table.clear(w.pets)
end

Gift.Kit = { LOOK = LOOK, own = own, veil = veil, pleats = pleats, paper = paper, who = who, leave = leave, measure = measure, SKINS = SKINS, PULL = PULL, TURF = TURF, DUST = DUST, PETAL = PETAL, COIN = COIN, cash = cash } -- what GiftWays plays with, and SetsBundle its card

return Gift
