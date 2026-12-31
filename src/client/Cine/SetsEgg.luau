--!nocheck
-- Cine/SetsEgg (docs/WINTER_EGG.md; owner, 2026-12-27: "Go to a seperate location to make a whole setting / cutscene location for the eggs"):
-- Winter Eggs hatch on the top of the highest peak, at night. Built like the wing films (docs/WING_FILM_TEMPLATE.md): one place in the blue of
-- the night and the white of ice, the green of the northern lights as its accent; one big thing at its end, the two wings of ice; quiet pictures.
--   1 He comes up, small, towards the egg in its nest of ice. 2 He lays his hand on it, and it answers three times: a knock, a crack, more light.
--   3 The light runs out of the nest through the cracks in the ground and up the wings of ice, and the sky wakes. 4 It opens, and the
--   creature stands there with its name, its rarity and its chance.
-- As the rarest egg bursts, the mountain becomes the world of that rarity (28 December; the owner: "Have the area transform to how the actual reveals
-- for mingame pets look"): WORLDS below says which seconds of that world's own reveal play here (Pets/RevealPlace). The new ground runs out from the
-- creature's feet, the wings of ice sink before the new horizon, and ice shoots up at both edges, where it stays. Until that world is built the ice stays.
-- A boss (31 December: Aurora Wyrm, Blizzard Titan, Frozen Hydra) has an entrance of its own in place of that world (Cine/BossFilm, w.Part): "before" ends in the light
-- of its egg; "after", for three or ten, is the last picture alone, all of them on the mountain; "late", its models did not come in time, goes on from the burst as told above.
-- Three: the two others stand beside it and open first. Ten: nine in a half circle open one after the other, the rarest last, in a picture
-- of its own; all of them stand in the new world with it, the wolves and owls at the back as their far twins (2,500 triangles in place of 10,000).
-- A click goes to the last picture. Reduced Motion: the same pictures, still; the world changes with a cut. data.Pets = what the server has rolled and saved.
-- Since 28 December in the look of the icy section, 8 (docs/FILM_KIT.md): studded plates and steps, its own walls round it, its light.
-- Models: tools/art/film_sets_egg.py. Studio: tools/film_lab.py <worker> egg1 egg1_AuroraWyrm egg3 egg10 pack=Egg
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Config = ReplicatedStorage:WaitForChild("Config")
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local Client = script.Parent.Parent
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose"))
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local PetCard = require(Client:WaitForChild("UI"):WaitForChild("PetCard"))
local RevealPlace = require(Client:WaitForChild("Pets"):WaitForChild("RevealPlace"))
local Shine = require(Client:WaitForChild("Flight"):WaitForChild("Shine"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local measure = require(script.Parent:WaitForChild("SetsGift")).Kit.measure

local Egg = { Slot = "Egg" }
local R, TX = FXKit.recipe, FXKit.T
local V, CF, ANG, RGB, rad, PI = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad, math.pi
local smooth, span = Sets.Smooth, Sets.Span
local U, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local ICE, MINT, VIOLET, ASLEEP, GOLD = RGB(150, 240, 255), RGB(70, 255, 150), RGB(168, 120, 255), RGB(44, 78, 164), RGB(252, 228, 84)
local DULL = RGB(150, 160, 208)
local GONE = CF(0, -900, 0)
local AIR = Sets.Section(8, { ClockTime = 15.6, Brightness = 1.25 }) -- the light of section 8, with the sun up: its own low one stood behind every wall
-- the section's own walls: degrees from -Z toward +X, distance, height of the middle, size. Its road lies in the ground; the far one has two peaks
-- with a dip between them, and what hatches stands before that dip
local WALLS = { { -84, 76, 18, 0.42 }, { 84, 76, 18, 0.42 }, { 0, 380, 14, 1 } }

local TOP = 2.9 -- the round stone
local NEST = V(0, TOP, -4) -- the rarest egg's
local SIDES = { [3] = { V(-16.5, 0, 4), V(16.5, 0, 4) }, [10] = {} } -- where the others stand
for i, a in { -106, -84, -62, -41, -19, 23, 46, 69, 93 } do
	SIDES[10][i] = V(24 * math.sin(rad(a)), 0, 1 - 17.5 * math.cos(rad(a)))
end
-- by the number of eggs: the size of the others, the longest side of theirs and of the rarest creature
local ROW = { [1] = { Side = 1, Pet = 9, Star = 12 }, [3] = { Side = 0.92, Pet = 10.5, Star = 12.5 }, [10] = { Side = 0.72, Pet = 7.4, Star = 10.5 } }
-- the seconds: his hand on it and its three answers, the light, the shot of the opening, the first egg, the next ones, the rarest, the words, the end
local TIMES = {
	[1] = { Near = 1.5, Taps = { 2.1, 2.58, 3.06 }, Answer = 3.45, Open = 4.65, Star = 4.85, Word = 5.5, End = 8 },
	[3] = { Near = 1.5, Taps = { 2.05, 2.5, 2.95 }, Answer = 3.25, Open = 4.45, First = 4.65, Each = 0.55, Star = 5.8, Word = 6.35, End = 8.6 },
	[10] = { Near = 1.5, Taps = { 2.0, 2.45, 2.9 }, Answer = 3.1, Open = 4.3, First = 4.5, Each = 0.2, Last = 6.75, Star = 7.0, Word = 7.6, End = 10.2 },
}

-- what the burst makes of the place, by the rarest creature. From = the rarity whose reveal world it is; Way = the seconds of that world's own film: from this second after the burst on it is
-- there { second, shot, second in it, times as fast } (Reduced Motion: its last shot, "two", from the change on); Stand = when the creature stands up in it; More = how
-- much longer the film is; Cue = its music, where the world does not begin it by itself; Air = the colour its light leaves on the ice that stays; Grade =
-- the colours of the picture, for those of the night on the mountain; Tone = other colours for pieces of that world
local WORLDS = {
	RimeWolf = { From = "Epic", Way = { { 0, "tear", 1.1, 1.6 }, { 1.4, "two", 0, 1 } }, Stand = 0, More = 0.4, Cue = "CueEpic", Air = RGB(206, 160, 255), Grade = { Tint = RGB(240, 214, 255), Contrast = 0.12, Saturation = 0.06 } },
	SnowOwlKnight = { From = "Legendary", Way = { { 0, "stair", 0.1, 1.9 }, { 1.8, "two", 0, 1 } }, Stand = 0.1, More = 0.7, Cue = "CueLegendary", Air = RGB(255, 244, 224), Grade = { Contrast = 0.14, Saturation = 0.12, Brightness = -0.03 } },
	KrampusRam = { From = "Mythic", Way = { { 0, "eclipse", 1, 1.1 }, { 1.6, "wings", 0.45, 1.3 }, { 2.7, "two", 0, 1 } }, Stand = 0.2, More = 1, Air = RGB(255, 140, 110), Grade = { Contrast = 0.06, Saturation = 0.04 }, Dim = 0.95 }, -- (Dim: its wings of fire swallow a dark creature's outline, so the air behind its head is smoke)
	FrozenHydra = { From = "Divine", Way = { { 0, "fall", 0.75, 1.7 }, { 1.05, "two", 0, 1 } }, Stand = 0.3, More = 1, Cue = "CueEpic", Air = RGB(255, 226, 196) },
	BlizzardTitan = { From = "Celestial", Way = { { 0, "moonrise", 0, 1.6 }, { 1.3, "aurora", 0.2, 0.7 } }, Stand = 0.4, More = 1.2, Cue = "CueCalm", Air = RGB(150, 190, 255), Tone = { moon = RGB(92, 102, 144) } }, -- (the Titan is as pale as its moon)
	AuroraWyrm = { From = "Secret", Way = { { -0.9, "crack", 0.2, 1.9 }, { 0, "fall", 0, 2.4 }, { 0.75, "bow", 0.7, 2.1 }, { 1.5, "pour", 0.1, 2.6 }, { 2.4, "two", 0, 1 } }, Stand = 2, More = 1.5, Air = RGB(120, 230, 220) },
}
-- the ice that shoots up at the edges of the new world: x, z, turn, size, seconds after the burst
local EDGES = { { -33, -21, 20, 3.2, 0.3 }, { 36, -25, 130, 3.4, 0.38 }, { -47, -2, 250, 2.6, 0.45 }, { 49, 0, 70, 2.7, 0.5 }, { -24, -40, 80, 2.2, 0.4 }, { 27, -44, 200, 2.3, 0.47 } }

do -- his poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	local P = BodyPose.POSES
	P.egWalk = { Waist = D(-4), Neck = D(10), LElbow = D(34), RElbow = D(34) }
	P.egHand = { RootDrop = V(0.04), Waist = D(-9, 8), Neck = D(6), LArm = D(-8, 0, -16), LElbow = D(28), RArm = D(88, 0, -8), RElbow = D(8), LLeg = D(16, 0, -4), LKnee = D(-14), RLeg = D(-12, 0, 6), RKnee = D(-6) }
	P.egOh = { RootDrop = V(0.06), Waist = D(8, 6), Neck = D(-4), LArm = D(30, 0, -34), LElbow = D(56), RArm = D(74, 0, 10), RElbow = D(30), LLeg = D(20, 0, -6), LKnee = D(-20), RLeg = D(-14, 0, 8), RKnee = D(-12) }
	P.egSky = { Waist = D(12), Neck = D(26), LArm = D(-10, 0, -52), LElbow = D(22), RArm = D(-10, 0, 52), RElbow = D(22), LLeg = D(10, 0, -8), RLeg = D(-10, 0, 8), LKnee = D(-8), RKnee = D(-6) }
	P.egStep = { RootDrop = V(0.1), Waist = D(14, -8), Neck = D(4), LArm = D(38, 0, -70), LElbow = D(34), RArm = D(56, 0, 44), RElbow = D(48), LLeg = D(28, 0, -12), LKnee = D(-30), RLeg = D(-18, 0, 12), RKnee = D(-16) }
	P.egShow = { Waist = D(6, -10), Neck = D(8, -12), LArm = D(-14, 0, -20), LElbow = D(60), RArm = D(64, 0, 62), RElbow = D(14), LLeg = D(-3, 0, -9), RLeg = D(5, 0, 9), RKnee = D(-8) }
end

local function model(name)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	return assets and assets:FindFirstChild("Pets") and assets.Pets:FindFirstChild(name)
end

-- an egg of one size, every piece where it belongs from the middle of its foot. Its four shells hang on their hinges
local function build(src, scale, into)
	local egg, foot = {}, src:GetPivot()
	for _, d in src:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 then
			local p, joint = d:Clone(), d:FindFirstChild("Joint")
			local rest = foot:ToObjectSpace(d.CFrame)
			local hinge = if joint then foot:PointToObjectSpace(joint.WorldPosition) * scale else Vector3.zero
			p:ClearAllChildren()
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
			p.Size, p.CFrame, p.Parent = d.Size * scale, GONE, into
			local kind = string.match(d.Name, "^Shell") or string.match(d.Name, "^Core") or string.match(d.Name, "^Star") or "Body"
			local out = hinge * V(1, 0, 1)
			table.insert(egg, { P = p, Size = p.Size, Rest = rest.Rotation + rest.Position * scale, Hinge = hinge, Kind = kind, Out = if out.Magnitude > 0.1 then out.Unit else U, Glow = d.Material == Enum.Material.Neon })
		end
	end
	return egg
end

function Egg.Build(w)
	local S = { near = {}, veins = {}, sink = {}, edges = {}, stay = {} } -- sink = what goes down behind the change, edges = the ice that comes up at its edges, stay = the walls beside it
	local summit, veins, crown = w.Prop("EggSummit", CF()), w.Prop("EggVeins", CF()), w.Prop("EggCrown", CF(0, 0, -5), 1.14)
	S.ice = {}
	-- parts that go `deep` studs down between two seconds after the burst, and are taken out then
	local function sinks(from, to, deep, models)
		local g = { From = from, To = to, Deep = deep }
		for _, m in models do
			for _, p in if m:IsA("BasePart") then { m } else m:GetChildren() do
				if p:IsA("BasePart") then
					table.insert(g, p)
				end
			end
		end
		g.Home = {}
		for i, p in ipairs(g) do
			g.Home[i] = p.CFrame
		end
		table.insert(S.sink, g)
	end
	sinks(0.1, 0.62, 64, { crown })
	sinks(0.32, 0.75, 15, { summit, veins }) -- the round stone under their feet stays until the new ground has come up to it
	for _, p in crown:GetChildren() do
		if p:IsA("BasePart") and not string.find(p.Name, "Glow") then
			table.insert(S.ice, p)
		end
	end
	for i, key in { "GlowV1", "GlowV2", "GlowA", "GlowB", "GlowC", "GlowD", "GlowE" } do -- the way of the light, from the nest outward
		S.veins[i] = Sets.Parts(if i <= 2 then veins else crown, key)
	end
	S.heart = Sets.Parts(veins, "GlowV0") -- the first ones, round the nest: in the colour of what is in the egg
	table.insert(S.near, w.Prop("EggLedge", CF(-12.5, 0, 29) * ANG(0, rad(12), 0))) -- close to the lens in the first picture, in the way of the others
	S.cores = {}
	local flowers = {}
	local function small(name, x, z, turn, scale)
		local m = w.Prop(name, CF(x, -0.1, z) * ANG(0, rad(turn), 0), scale)
		for _, p in m:GetChildren() do
			if p:IsA("BasePart") then
				table.insert(if string.find(p.Name, "Glow") then S.cores else S.ice, p)
			end
		end
		return m
	end
	for _, c in { { -27, 21, 30, 1.1 }, { 25, 24, -50, 1.3 }, { 36, 9, 80, 1.5 }, { -37, 6, 140, 1.4 }, { -22, -24, 200, 1.1 }, { 24, -23, 20, 1 }, { 13, 36, 110, 0.8 } } do
		small("EggCluster", c[1], c[2], c[3], c[4])
	end
	for _, c in { { 6, 30, 0, 1 }, { 8.4, 28, 50, 0.8 }, { -5.5, 20, 20, 1.1 }, { -7.6, 21.6, 80, 0.8 }, { 10, 15.5, 130, 1 }, { 19, 15, 200, 1.15 }, { -16, 14, 70, 1 }, { -18, 12.4, 0, 0.8 }, { 21, 17, 30, 0.8 }, { 3.8, 21, 100, 0.8 } } do
		table.insert(flowers, small("EggFlower", c[1], c[2], c[3], c[4]))
	end
	sinks(0, 0.3, 4, flowers)
	for i, c in EDGES do
		local parts = {}
		for _, p in small("EggCluster", c[1], c[2], c[3], c[4]):GetChildren() do
			if p:IsA("BasePart") then
				table.insert(parts, p)
			end
		end
		S.edges[i] = { Parts = parts, At = c[5], High = 9.2 * c[4], Home = {} }
		for n, p in ipairs(parts) do
			S.edges[i].Home[n] = p.CFrame
		end
		w.Show(parts, false)
	end
	for i, m in WALLS do
		local a = rad(m[1])
		local at = V(m[2] * math.sin(a), m[3], -m[2] * math.cos(a))
		local wall = w.Prop("GlacierRing", CFrame.lookAt(at, V(0, m[3], 0)), m[4])
		if i == 3 then
			sinks(0.05, 0.6, 170, { wall })
		else
			for _, p in wall:GetChildren() do
				if p:IsA("BasePart") and not string.find(p.Name, "Glow") then
					table.insert(S.stay, p)
				end
			end
		end
	end
	S.sea = w.Sea(-78, 4, AIR.Haze, 2)
	w.Drift(S.sea, 0.25)
	-- the northern lights: two curtains, one behind the other
	S.lights = {
		{ w.Band({ At = V(0, 190, 0), R = 640, H = 430, Tex = Sets.CURTAIN, Speed = 16, Glow = 1 }), MINT, 0.16, 0.95 },
		{ w.Band({ At = V(0, 280, 0), R = 780, H = 460, Lean = ANG(0, rad(130), 0), Tex = Sets.CURTAIN, Speed = -11, Glow = 1 }), VIOLET, 0.12, 0.8 },
	}
	S.light = w.Light(46)
	S.high = w.Light(60)
	S.high.Parent.Position = w.P(0, 26, -20)
	S.high.Color = MINT:Lerp(WHITE, 0.5)
	return S
end

-- a creature at the back: its far twin, one mesh and one for what glows, its wings closed if it stands
local function twin(e, into)
	local dir = ReplicatedStorage.Assets:FindFirstChild("PetsFar")
	local src = dir and dir:FindFirstChild(e.Id)
	if not src then
		return nil
	end
	local m = src:Clone()
	m:ScaleTo(m:GetScale() * e.Scale)
	local folds = false
	for _, p in m:GetChildren() do
		folds = folds or string.find(p.Name, "Shut") ~= nil
	end
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
			if folds and p ~= m.PrimaryPart and (string.find(p.Name, "Shut") ~= nil) == (e.Flying == true) then
				p.Transparency = 1
			end
		end
	end
	m:PivotTo(GONE)
	m.Parent = into
	return m
end

-- how high the ground is: the paving, and the three steps of the round stone
local function ground(x, z)
	local r = math.sqrt(x * x + z * z)
	return 0.9 * smooth((13.6 - r) / 0.8) + smooth((11.8 - r) / 0.8) + smooth((10 - r) / 0.8)
end

-- the creature the film is about: the rarest, of several the last
function Egg.Boss(pets)
	local best, tier = nil, -1
	for _, p in pets do
		local own = WORLDS[p.SpeciesId]
		local t = own and PetsConfig.Rarities[own.From].Tier or 0
		if t >= tier then
			best, tier = p, t
		end
	end
	return best
end

function Egg.Film(w)
	local me, FX, st, S = w.Me, w.FX, w.St, w.Set
	local before, after = w.Part == "before", w.Part == "after"
	local eggs = {}
	for i, p in w.Data.Pets or {} do
		local def = PetsConfig.Get(p.SpeciesId)
		local rar = PetsConfig.Rarities[WORLDS[def.Id].From] -- all six are Starborn: the light in the egg tells them apart
		eggs[i] = { Id = def.Id, Name = def.Name, Rarity = def.Rarity, Tier = rar.Tier, Color = rar.Color, Flying = def.Flying, I = i }
	end
	table.sort(eggs, function(a, b)
		return if a.Tier ~= b.Tier then a.Tier < b.Tier else a.I < b.I
	end)
	local n = #eggs
	local size = if n > 3 then 10 elseif n > 1 then 3 else 1
	local K, row, star = table.clone(TIMES[size]), ROW[size], eggs[n]
	local W = WORLDS[star.Id]
	local late = if w.Calm or after then 0 else W.Stand
	K.Word, K.End = K.Word + late, K.End + W.More
	if before then -- (its words come in its own film)
		K.Word, K.End = 99, K.Star + 1.1
	elseif after then -- long enough to read the cards
		K.End = K.Word + (if n > 3 then 4.5 else 3.9)
	end
	K.Change = if w.Calm then K.Last or (if n == 1 then K.Open else K.Star) else K.Star -- Reduced Motion: with the cut
	w.K, w.eggs, w.star, w.cards = K, eggs, star, {}
	for i, e in eggs do
		local rare = e == star
		e.S = if rare then 1 else row.Side
		e.At = if rare then NEST else SIDES[size][i]
		e.Turn = if rare or size == 3 then 0 else math.atan2(-e.At.X, 24 - e.At.Z) -- its open side: to the lens
		e.Pop = if rare then K.Star else K.First + K.Each * (i - 1)
		e.Stand = e.Pop + (if rare then late else 0) -- it comes out of the egg
		e.Src = model(if n > 1 then "WinterEggSmall" else "WinterEgg") or model("WinterEgg")
		e.Parts = build(e.Src, e.S, w.Folder)
		-- what breaks out of it: white-hot in the middle, soft towards its edge, rays through the cracks (it was a flat patch of one colour)
		local seed = Instance.new("Part")
		seed.Name, seed.Anchored, seed.CanCollide, seed.CanQuery, seed.CanTouch, seed.Transparency = "EggLight", true, false, false, false, 1
		seed.Size, seed.CFrame, seed.Parent = Vector3.one * 0.2, w.Space * CF(e.At + V(0, 3 * e.S, 0.9)), w.Folder
		e.Seed, e.Glow, e.White, e.Rays = seed, Shine.Halo(seed, { Color = e.Color, Size = 9 * e.S, Alpha = 0.95, Star = true }), Shine.Halo(seed, { Color = e.Color:Lerp(WHITE, 0.85), Size = 4.4 * e.S, Alpha = 1 }), {}
		e.Glow.Show(0)
		e.White.Show(0)
		for k = 1, if n > 3 or FXKit.DeviceScale < 1 then 0 else 6 do
			local a = rad(60 * k + 17 * i)
			local from = e.At + V(0.5 * math.cos(a) * e.S, 3 * e.S + 0.7 * math.sin(a) * e.S, 0.8)
			e.Rays[k] = Shine.Shaft(w.Folder, w.Space * from, w.Space * (from + V(math.cos(a), math.sin(a), 0.25) * (5.4 + 1.6 * (k % 3)) * e.S), { Color = e.Color, Width = 0.7 * e.S, Spread = 3.4, Alpha = 0.85 })
			e.Rays[k].Show(0)
		end
		e.Nest = w.Prop("EggNest", CF(e.At) * ANG(0, e.Turn, 0), if rare then 1 else 0.98 * e.S)
		e.Scale = math.min(1, (if rare then row.Star else row.Pet) / (PetsConfig.Footprint[e.Id] or 10))
		e.Rp = { SpeciesId = e.Id, Rarity = "Common", Scale = e.Scale, MutMod = "None" } -- (Common: no reveal effect of the landing's)
		e.Far = size == 10 and not rare and e.Tier <= 5
	end
	-- the last picture: the rarest before its nest, he left of it
	local b = measure(st, star.Rp)
	if size == 3 and b.tall - b.low > 9.6 then -- an upright one, close to the lens: its head stays in the picture
		star.Scale *= 9.6 / (b.tall - b.low)
		star.Rp.Scale = star.Scale
		b = measure(st, star.Rp)
	end
	local out = math.clamp(b.half, 2.5, 6.5)
	local x0 = if size == 3 then 1 else 1.4
	-- of three it stands in front of the others, largest and free in the middle, he at the side behind it (still on the round stone)
	star.To = V(x0, TOP - b.low + (if star.Flying then 0.5 else 0), if size == 3 then 8.5 else 3.2)
	w.beside = if size == 3 then V(-math.clamp(out + 5, 7.6, 8.9), 0, 3.6) else V(x0 - out - 2.6, 0, 5)
	if W.Dim then
		w.smoke = Instance.new("Part")
		w.smoke.Name, w.smoke.Anchored, w.smoke.CanCollide, w.smoke.CanQuery, w.smoke.CanTouch, w.smoke.Transparency = "Smoke", true, false, false, false, 1
		w.smoke.Size, w.smoke.CFrame, w.smoke.Parent = Vector3.one, w.Space * CF(star.To + V(0, 0.85 * (b.tall - b.low), -4)), w.Folder
		w.dim = {}
		for i, k in { 3.4, 2.2 } do
			w.dim[i] = Shine.Halo(w.smoke, { Color = RGB(22, 3, 9), Size = k * (b.tall - b.low), Alpha = W.Dim })
			w.dim[i].Show(0)
		end
	end
	for _, e in eggs do
		if e ~= star then
			local d = CFrame.Angles(0, e.Turn, 0).LookVector * -1
			e.To = e.At + d * 1.7 * e.S + V(0, 0.42 * e.S + (if e.Flying then 0.7 * e.Scale else 0), 0)
			e.Up = TOP - 0.42 * e.S -- the new ground lies as high as the round stone: it lifts them
		end
	end
	local feet = V(star.To.X, TOP + 0.03, star.To.Z)
	w.place = if before or after then nil else RevealPlace.New({ Space = w.Space * CF(feet), Rarity = W.From, SpeciesId = star.Id, Scale = star.Scale, Size = V(2 * b.half, b.tall - b.low, 2 * b.half), Avatar = w.beside - V(feet.X, 0, feet.Z), Down = TOP, Tone = W.Tone,
		Way = if w.Calm then { { K.Change - K.Star, "two", 0, 1 } } else W.Way, Pvc = st.pvc, Calm = w.Calm, Phone = FXKit.DeviceScale < 1, Many = n > 1, Sfx = w.Sfx, Shake = w.Shake })
	w.W = W

	local cues, shots = {}, {}
	local function cue(t, o)
		o.At = t
		table.insert(cues, o)
	end
	local function sound(t, key, opts)
		cue(t, { Sfx = key, Opts = opts })
	end
	local function shot(t, o)
		o.At = t
		table.insert(shots, o)
	end

	------------------------------------------------------------------------------------------------ what sounds, flies and comes

	sound(0, "BedIce")
	sound(0, "CueWonder", { Land = K.Answer })
	for i = 0, 3 do
		sound(0.25 + 0.34 * i, "SnowStep", { Volume = 0.35, Pitch = 1 + 0.06 * (i % 2) })
	end
	for i, t in K.Taps do
		sound(t, "GlassTap", { Volume = 0.55, Pitch = 0.7 + 0.1 * i })
		cue(t + 0.03, { Sfx = "IceCrack", Opts = { Volume = 0.18 + 0.05 * i, Pitch = 1 + 0.08 * i }, Do = function()
			FX.Burst("EggCrack", function()
				return FXKit.layers(R.cubes(7, 12, 0.3), R.twinkles(6))
			end, w.Space * CF(star.At + V(-0.8, 3.6, 2)), star.Color, 0.8)
		end })
	end
	sound(K.Answer, "ChoirSwell", { Volume = 0.5 })
	sound(K.Answer + 0.1, "CrystalGrow", { Volume = 0.4 })
	for i = 1, #S.veins do -- the light arrives
		sound(K.Answer + 0.13 * i, "CrystalPing", { Volume = 0.22, Pitch = 0.8 + 0.09 * i })
	end
	for i, e in eggs do
		local rare = e == star
		local loud = if rare then 0.6 else 0.3
		cue(0.12 + 0.07 * i, { Keep = true, Do = function() -- one after the other: built all at once they held the picture
			if e.Far then
				e.Doll = e.Doll or twin(e, w.Folder)
			end
			if not e.Pet and not e.Doll and not (rare and before) then
				e.Pet = st.pvc.SpawnAerialPet(e.Rp, w.Space * GONE, 0, { Walk = true, GroundY = (w.Space * GONE).Y })
			end
		end })
		cue(e.Pop, { Sfx = if rare then "IceBurst" else "IceCrack", Opts = { Volume = loud, Pitch = if rare then 1 else 1 + 0.04 * i }, Shake = if rare then { 0.5, 0.25 } else nil, Do = function()
			FX.Burst("EggOpen", function()
				return FXKit.layers(R.cubes(16, 24, 0.6), R.embers(18, 30), R.twinkles(14))
			end, w.Space * CF(e.At + V(0, 3.4 * e.S, 0.5)), e.Color, 0.9 * e.S)
			if rare then
				w.Flash(e.Color:Lerp(WHITE, 0.5), 0.14)
			end
		end })
		cue(e.Stand + 0.5, { Do = function() -- it sets its feet down
			FX.Dust({ At = w.Space * (e.To * V(1, 0, 1) + V(0, ground(e.To.X, e.To.Z) + 0.3, 0)), N = if rare then 12 else 5, R = 1, Out = 13 * e.S, S0 = 0.8, S1 = 3 * e.S, Life = 0.8, Color = WHITE, Alpha = 0.5 })
		end })
		if rare or n <= 3 then -- its own move; of ten the rarest one's
			cue(e.Stand + 0.62, { Keep = true, Do = function()
				if e.Pet then
					st.pvc.PlayPetTrick(e.Pet)
				end
			end })
		end
	end
	if W.Cue then
		sound(K.Star, W.Cue)
	end
	sound(K.Star + 0.35, "CrystalGrow", { Volume = 0.35 }) -- the ice at the edges
	sound(star.Stand + 0.5, if star.Tier >= 6 then "ChoirHit" else "SparkleRise", { Volume = 0.4 })

	------------------------------------------------------------------------------------------------ the words: name, rarity, chance

	local tall = b.tall - b.low
	local gui = Players.LocalPlayer.PlayerGui:FindFirstChild("CineUI")
	local kinds, count = {}, {}
	for _, e in eggs do
		if not count[e.Id] then
			table.insert(kinds, e)
		end
		count[e.Id] = (count[e.Id] or 0) + 1
	end
	local chance = {}
	for _, h in EventsConfig.WinterEgg.Hatch do
		chance[h.Id] = EventsConfig.WinterEggPercent(h.Parts)
	end
	local view = workspace.CurrentCamera.ViewportSize
	local across = view.X / math.max(view.Y, 1)
	local touch = UserInputService.TouchEnabled -- there the skip button stands in the picture, low at the right: no words under it
	local function card(e, to, high, from)
		local c = gui and PetCard.Small(gui, { SpeciesId = e.Id, Rarity = e.Rarity, SizeTier = "Normal", MutMod = "None" })
		if not c then
			return
		end
		table.insert(w.cards, c)
		c.Card.PetName.Text = (if count[e.Id] > 1 then count[e.Id] .. "x " else "") .. c.Card.PetName.Text
		c.Card.PetName.Position, c.Card.Rarity.Position = UDim2.fromScale(0.5, 0.26), UDim2.fromScale(0.5, 0.52)
		UITheme.label(c.Card, { Name = "Chance", Text = chance[e.Id], Color = GOLD, Size = UDim2.fromScale(0.9, 0.25), Position = UDim2.fromScale(0.5, 0.76), ZIndex = 7, Stroke = 0.12 })
		c.Card.Size, c.Card.Position, c.Card.Visible = UDim2.fromScale(1.8 * high / across, high), to, true
		if not w.Calm then
			c.Card.Position = to + from
			TweenService:Create(c.Card, TweenInfo.new(0.34, Enum.EasingStyle.Back), { Position = to }):Play()
		end
	end
	if size ~= 3 then
		cue(K.Word, { Keep = true, Sfx = "RevealPop", Opts = { Volume = 0.4 }, Do = function()
			card(star, UDim2.fromScale(0.785, if size == 1 then 0.5 else 0.38), 0.3, UDim2.fromScale(0.42, 0))
		end })
	end
	if size > 1 then -- the others' under the picture
		if size == 10 then
			table.remove(kinds, table.find(kinds, star))
		end
		local high = math.min(if touch then 0.17 else 0.2, (if touch then 0.8 else 0.94) * across / (#kinds * 1.8 * 1.05))
		for i, e in kinds do
			local rare = e == star
			local x = (if touch then 0.435 else 0.5) + (i - (#kinds + 1) / 2) * 1.8 * 1.05 * high / across
			if size == 3 and #kinds == 3 then -- each under its creature
				x = ({ 0.19, if touch then 0.76 else 0.81, 0.5 })[i]
			end
			cue(if rare then K.Word else math.min(e.Pop + 0.45, K.Word), { Keep = true, Sfx = "RevealPop", Opts = { Volume = if rare then 0.4 else 0.2 }, Do = function()
				card(e, UDim2.fromScale(x, 0.9 - high / 2), high, UDim2.fromScale(0, 0.3))
			end })
		end
	end

	------------------------------------------------------------------------------------------------ the pictures

	local crown = 0 -- how far it rises out of the picture in its own move
	local function follow(at)
		return function()
			local top = if star.Down and star.Pet then w.Space:PointToObjectSpace((star.Pet:GetBoundingBox()).Position).Y + star.Pet:GetExtentsSize().Y / 2 - TOP - 1.1 * tall else 0
			crown += (math.max(top, 0) - crown) * 0.08
			return w.Space * (at + V(0, 0.3 * crown, 0))
		end
	end
	-- 1: from the last step up: the whole place, he small in it, at its end the two wings of ice
	shot(0, { Cam = { V(6.4, 6.2, 51), V(5.2, 5.6, 46) }, Look = { V(-0.4, 17.5, -14), V(-0.4, 15.5, -14) }, Mm = { 19, 20 }, Hand = 0.12, Ease = "InOut", Grade = AIR.Grade })
	-- 2: close: his face, his hand on the ice
	shot(K.Near, { Cam = { V(3.4, 7, 9), V(2, 6.8, 7.2) }, Look = { V(-2, 6.3, -3.6), V(-1.9, 6.3, -3.8) }, Mm = { 28, 31 }, Hand = 0.12, Ease = "InOut" })
	-- 3: low and wide: the light runs, the sky wakes
	shot(K.Answer, { Cam = { V(12, 3, 24), V(10.4, 4, 29) }, Look = { V(-1, 12, -14), V(-1, 20, -14) }, Mm = { 18, 17 }, Hand = 0.15, Ease = "InOut" })
	if size == 1 then
		-- 4: the two of them, the sky between the wings behind them; the right third is the card's
		local half = 0.5 * (star.To.X + out - w.beside.X) + 1.6
		local mid = 0.5 * (star.To.X + out + w.beside.X - 1.4)
		local near, aim = Sets.Frame({ Eye = 2, Mm = 23, Top = 1.1 * tall, Front = b.ahead, Near = 3.4, FeetAt = 0.87, TopAt = 0.13, From = math.max(14, half * 23 / 12 / (0.6 * across)) })
		local side = 0.17 * across * 12 / 23 * near
		shot(K.Open, { Cam = { V(mid + 1, TOP + 1.6, star.To.Z + near + 3), V(mid, TOP + 2, star.To.Z + near) }, Look = follow(V(mid + side, TOP + aim, star.To.Z)), Mm = 23, Hand = 0.1, Ease = "Out" })
	elseif size == 3 then
		-- 4: all three, each in its nest; the words under them
		local near = math.max(27, 24 * 21 / 12 / (0.92 * across))
		shot(K.Open, { Cam = { V(2, 8, 5 + near), V(0, 7, 2 + near) }, Look = { V(0, 3.4, 0), V(0, 3.2, 0) }, Mm = { 21, 21.5 }, Hand = 0.1, Ease = "InOut" })
		if w.Calm then -- the cut that the world changes with
			shot(K.Change, { Cam = V(0, 7, 2 + near), Look = V(0, 3.2, 0), Mm = 21.5 })
		end
	else
		-- 4: over the half circle while one after the other opens
		shot(K.Open, { Cam = { V(-6, 14.5, 32), V(5, 13, 31) }, Look = { V(-2, 1.4, -4), V(1.6, 1.4, -4) }, Mm = { 21, 21.5 }, Hand = 0.1, Ease = "InOut" })
		-- 5: the rarest alone, the others behind it
		local near, aim = Sets.Frame({ Eye = 2.4, Mm = 22, Top = 1.1 * tall, Front = b.ahead, Near = 3.4, FeetAt = if touch then 0.6 else 0.68, TopAt = 0.12, From = 16 })
		shot(K.Last, { Cam = { V(3, TOP + 2.2, star.To.Z + near + 2.5), V(1.4, TOP + 2.4, star.To.Z + near) }, Look = follow(V(2.4, TOP + aim, star.To.Z)), Mm = 22, Hand = 0.1, Ease = "Out" })
	end

	if w.place then
		cue(K.Change, { Keep = true, Do = function()
			local g = table.clone(W.Grade or {})
			g.In = 0.5
			shots[#shots].Grade = g
		end })
	end

	return {
		Length = K.End, Settle = K.Word + 0.5, From = if after then K.Word + 0.5 elseif w.Part == "late" then K.Star - 0.05 else nil, Cut = before, Shots = shots, Cues = cues,
		Track = { { -99, "stand", 0.01 }, { 0, "egWalk", 0.02 }, { K.Near + 0.1, "egHand", 0.4 }, { K.Taps[1] + 0.06, "egOh", 0.14 }, { K.Taps[1] + 0.3, "egHand", 0.16 }, { K.Taps[3] + 0.04, "egOh", 0.14 },
			{ K.Answer, "egSky", 0.3 }, { K.Star - 0.05, "egStep", 0.16 }, { K.Star + 0.75, "egShow", 0.3 } },
		Look = { Sky = 5, Turn = 180, Haze = AIR.Haze, Cloud = RGB(196, 206, 246), Light = AIR.Light },
		Start = function()
			FX.Air({ tex = TX.snow or TX.twinkle, Box = V(90, 50, 90), rate = 46, life = NumberRange.new(4, 6), size = FXKit.seq({ 0.34, 0.46, 0.4 }, 0.25), alpha = FXKit.fade(0.05, 0.12, 0.3), speed = NumberRange.new(0.5, 2), accel = V(-0.5, -2, 0.3), light = 0.4,
				spin = NumberRange.new(-50, 50), spread = Vector2.new(180, 180), color = ColorSequence.new(WHITE) })
			me:Mode("idle")
		end,
	}
end

local function bump(t, a, b)
	return if t > a and t < b then math.sin(PI * (t - a) / (b - a)) else 0
end

-- an egg at scene second T: three knocks from inside, each a crack and more light, then its shells fold open and are light
local function pose(w, e, T)
	local K, x = w.K, T - e.Pop
	if e.Gone and x > 1.1 then
		return
	end
	e.Gone = x > 1.1
	local crack, lean = 0, 0
	for i, q in K.Taps do
		crack += smooth((T - q) / 0.1) / 3
		lean += 0.05 * math.sin(24 * (T - q)) * bump(T, q, q + 0.4) * (if (i + e.I) % 2 == 0 then -1 else 1)
	end
	lean += 0.05 * math.sin(40 * T) * smooth((x + 0.35) / 0.3) * (if x < 0 then 1 else 0)
	local s = e.S
	local base = w.Space * CF(e.At + V(0, 0.4 * s, 0)) * ANG(0, PI + e.Turn + rad(20), 0) * ANG(0, 0, if w.Calm then 0 else lean)
	local open = rad(4) * crack + rad(96) * smooth(x / 0.5)
	-- its light: a glimmer in the cracks, a burst as it opens, gone when the shells are
	local shine = (if x < 0 then 0.42 * crack * smooth((x + 0.9) / 0.6) else 1 - smooth((x - 0.12) / 0.55))
	if shine ~= e.Shone then
		e.Shone = shine
		e.Glow.Show(shine)
		e.White.Show(shine)
		e.Glow.Size((7 + 7 * smooth(x / 0.2)) * s)
		for k, ray in e.Rays do
			ray.Show(shine * (0.75 + 0.25 * math.sin(20 * T + 2 * k)))
		end
	end
	local away = smooth((x - 0.35) / 0.5)
	for _, q in e.Parts do
		local cf, hide = base, false
		if q.Kind == "Shell" then
			cf = cf * CF(q.Hinge + q.Out * 1.6 * s * smooth(x / 0.5)) * CFrame.fromAxisAngle(U:Cross(q.Out), open) * CF(-q.Hinge)
			hide = away >= 1
			if x > 0 then
				q.P.Size = q.Size * math.max(1 - away, 0.02)
			end
		elseif q.Kind == "Body" and e ~= w.star then -- (the rarest one's foot stays behind it, broken)
			hide = away >= 1
			if x > 0 then
				q.P.Size = q.Size * math.max(1 - away, 0.02)
			end
		elseif q.Kind == "Core" then
			q.P.Size = q.Size * (1 - 0.7 * smooth(x / 0.2)) -- the glow takes over from it
			q.P.Transparency = smooth((x + 0.02) / 0.16)
			hide = x > 0.16
		elseif q.Kind == "Star" then
			cf = cf + U * (14 * math.max(x, 0) ^ 1.4 + 0.1 * math.sin(3 * T + e.I) * (if w.Calm then 0 else 1))
			q.P.Transparency = smooth((x - 0.3) / 0.5)
			hide = x > 0.82
		end
		if q.Glow then
			q.P.Color = ICE:Lerp(e.Color, crack)
		end
		q.P.CFrame = if hide then w.Space * GONE else cf * q.Rest
	end
end

-- the mountain makes room: `x` seconds after the burst (below 0: it is as it was)
local function turn(w, x)
	local S, calm = w.Set, w.Calm
	for _, g in S.sink do
		local u = if x < 0 then 0 elseif calm then 1 else span(x, g.From, g.To)
		if g.U ~= u then
			g.U = u
			w.Show(g, u < 1)
			for i, p in ipairs(g) do
				p.CFrame = g.Home[i] - V(0, g.Deep * u * u, 0)
			end
		end
	end
	for _, g in S.edges do
		local u = if x < 0 then 0 elseif calm then 1 else span(x, g.At, g.At + 0.42)
		if g.U ~= u then
			g.U = u
			w.Show(g.Parts, u > 0)
			local q = u - 1
			for i, p in ipairs(g.Parts) do -- a little too far, and back
				p.CFrame = g.Home[i] - V(0, g.High * -(2.4 * q * q * q + 1.4 * q * q), 0)
			end
		end
	end
	w.Show(S.sea, x < (if calm then 0 else 1.5)) -- until the new ground has come as far as one can see
end

function Egg.Step(w, film, dt)
	local K, me, T, S, st, star, place = w.K, w.Me, film.T, w.Set, w.St, w.star, w.place
	w.Show(S.near, T < K.Near)
	-- the world of the rarest one
	local first = if w.Calm then K.Change - K.Star else w.W.Way[1][1]
	local on = place ~= nil and T - K.Star >= first - RevealPlace.AHEAD and place.Step(T - K.Star, dt, film) and T >= K.Change
	local x = if on then T - K.Change else -1
	local rise = if not on then 0 elseif w.Calm then 1 else RevealPlace.Rise(x)
	turn(w, x)
	if w.dim then
		for _, d in w.dim do
			d.Show(if on then smooth(x / 0.7) else 0)
		end
	end
	for _, e in w.eggs do
		pose(w, e, T)
		local t = T - e.Stand
		local up = if e.Up then rise else 0
		if (e.Pet or e.Doll) and t >= 0 and not (e.Down and e.Rose == up) then -- out of the light, over the rim of its nest, down before it
			local u = if w.Calm then 1 else math.min(t / 0.5, 1)
			local p = (e.At + V(0, 2 * e.S, 0)):Lerp(e.To, smooth(u)) + U * (3.4 * e.S * math.sin(PI * u) + (if e.Up then e.Up * up + 1.6 * math.sin(PI * up) else 0))
			local cf = w.Space * CF(p) * ANG(0, PI + e.Turn + (if e == star then -0.22 else 0), 0) * ANG(rad(9) * math.sin(2 * PI * u), 0, 0)
			if e.Doll then
				e.Doll:PivotTo(cf)
			else
				st.pvc.MoveRevealPet(e.Pet, cf, true)
			end
			e.Down, e.Rose = u >= 1, up
		end
		if e ~= star and rise == 1 and e.Nest.Parent then -- it lies under the new ground
			e.Nest.Parent = nil
		end
	end

	-- the light: a little of it with every knock, then it runs from the nest outward and up the wings, and the sky wakes
	local crack = 0
	for _, q in K.Taps do
		crack += smooth((T - q) / 0.12) / 3
	end
	for _, p in S.heart do
		p.Color = ASLEEP:Lerp(star.Color, crack)
	end
	for i, parts in S.veins do
		local on = math.max(if i == 1 then 0.4 * crack else 0, smooth((T - K.Answer - 0.12 * (i - 1)) / 0.4))
		on *= if w.Calm then 1 else 0.92 + 0.08 * math.sin(2.6 * T - 0.9 * i)
		-- just before the burst the colour of what comes runs through them, up from the nest
		local c = ASLEEP:Lerp((if i <= 2 then MINT:Lerp(WHITE, 0.2) else MINT):Lerp(star.Color, smooth((T - K.Star + 0.75 - 0.06 * i) / 0.3)), on)
		for _, p in parts do
			p.Color = c
		end
	end
	local sky = smooth((T - K.Answer - 0.35) / 1.1)
	local new = if x < 0 then 0 elseif w.Calm then 1 else smooth(x / 0.5) -- how much of the change has come
	for _, p in S.cores do
		p.Color = ASLEEP:Lerp(MINT, sky):Lerp(star.Color, new)
	end
	for _, l in S.lights do
		l[1].Set(l[2], (l[3] + (l[4] - l[3]) * sky) * (1 - new))
	end
	for _, p in S.ice do -- the light goes through the ice: it was dull before
		p.Color = DULL:Lerp(WHITE, sky):Lerp(w.W.Air, new) -- (what stays of it stands in the new light, and so do the walls)
	end
	if S.new ~= new then
		S.new = new
		for _, p in S.stay do
			p.Color = WHITE:Lerp(w.W.Air, new)
		end
	end
	S.high.Brightness = 0.22 * sky * (1 - new)
	local lit = smooth((T - K.Star) / 0.3)
	S.light.Parent.Position = w.Space * (if lit > 0 then star.To + V(-2, 7, 9) else star.At + V(-1.5, 4.4, 4.6))
	S.light.Color = ICE:Lerp(star.Color:Lerp(WHITE, 0.45), crack):Lerp(WHITE, 0.8 * lit)
	S.light.Brightness = 0.2 + 0.2 * crack * (1 - lit)

	-- him: up the path, to the egg, a step back from the light, and beside what has hatched
	local x = {}
	local at, yaw
	local hand = V(-3.7, 0, -2.7)
	local function walk(speed)
		local a = speed * T
		x.LLeg, x.RLeg, x.LKnee, x.RKnee = V(0.55 * math.sin(a)), V(-0.55 * math.sin(a)), V(-0.35 - 0.35 * math.cos(a)), V(-0.35 + 0.35 * math.cos(a))
		x.LArm, x.RArm = V(-0.4 * math.sin(a), 0, -0.1), V(0.4 * math.sin(a), 0, 0.1)
	end
	if T < K.Near then
		at, yaw = V(-0.4, 0, 27):Lerp(V(-1.8, 0, 13.5), T / K.Near), 0.1
		if not w.Calm then
			walk(10)
		end
	elseif T < K.Answer then
		local u = smooth((T - K.Near) / 0.4)
		at, yaw = V(-5.4, 0, -1.7):Lerp(hand, u), -PI / 2 + 0.36
		if u < 1 and not w.Calm then
			walk(9)
		end
	elseif T < K.Star - 0.05 or T < (K.Last or 0) then
		at, yaw = hand:Lerp(V(-6.4, 0, 1.4), smooth((T - K.Answer) / 0.5)), -PI / 2 + 0.36 + 0.5 * smooth((T - K.Answer) / 0.4)
	else
		local u = if K.Last then 1 else smooth((T - K.Star + 0.05) / 0.45)
		at, yaw = V(-6.4, 0, 1.4):Lerp(w.beside, u), -PI / 2 + 0.86 + (-PI + 0.2 + PI / 2 - 0.86) * u -- to the lens, half to it
	end
	me.Feet = w.Space * CF(at.X, ground(at.X, at.Z), at.Z) * ANG(0, yaw, 0)
	me.Look = w.Space * (if T < K.Near then V(0, 6, -4) elseif T < K.Answer then star.At + V(0, 3.4, 0.6) elseif T < K.Star then V(4, 34, -40)
		elseif T < K.Star + 1.3 then star.To + V(0, 4.5, 1) else V(at.X + 2, 7, 30))
	me.Extra = x
	me:Mode(if T >= K.Star and T < K.Star + 0.6 then "flare" else "idle")
	local fold = if T >= K.Near then { 6, 40, -8, 30 } else nil -- not before the egg, nor before what comes out of it
	me:Bend(fold, fold)
end

function Egg.Clean(w)
	w.Me:Bend(nil, nil)
	if w.place then
		w.place.Destroy()
		w.place = nil
	end
	turn(w, -1) -- the mountain stands again
	for _, c in w.cards or {} do
		c.Destroy()
	end
	for _, e in w.eggs or {} do
		if e.Pet then
			w.St.pvc.RemoveRevealPet(e.Pet)
			e.Pet = nil
		end
		if e.Doll then
			e.Doll:Destroy()
		end
		for _, q in e.Parts do
			q.P:Destroy()
		end
		e.Seed:Destroy()
		for _, ray in e.Rays do
			ray.Destroy()
		end
		e.Nest:Destroy()
	end
	if w.smoke then
		w.smoke:Destroy()
	end
	w.cards, w.eggs, w.smoke, w.dim = nil, nil, nil, nil
end

return Egg
