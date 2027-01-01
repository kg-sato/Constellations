--!nocheck
-- Cine/Sets (2026-12-21, docs/FILM_PLAN.md rows 3 to 6): what the four hub films share. A film plays on a set of its own far from
-- the map, with a copy of the player's character in it. The real one stands held in the hub the whole time, so other players
-- never see it leave and the server hears nothing.
--   Sets.Ready()            the models (Assets.FilmSets, tools/film_sets_swap.py) are in the place
--   Sets.Preload()          loads them and the sky faces ahead of the first film
--   Sets.Run(st, F, short)  plays film module F for a Cinematics stage: up through a cloud in the hub, the film, down through a
--                           cloud onto the same spot. Yields; returns "end" | "skip" | "abort"
-- A film module (SetsForge, SetsFusion, SetsHall, SetsGift, ...; how to write one: docs/SET_FILMS.md) returns
--   Slot                    its place in SLOTS
--   Once                    true: its set is taken down after the film (a pair of wings is bought once)
--   Must                    true: without its models no film: were they not there after 2.5 s behind the cloud, Run returns "late" and the cloud stays shut
--   Build(w)                once a session: the props, into w.Folder; what it needs later goes in the table it returns (w.Set)
--   Film(w)                 every run: this run's colours, pets and wings; returns Film.new's options without Space, Calm, Sfx
--                           and Shake, plus Track = the actor's poses (Actor:Step), Look = { Sky = section number, Turn = degrees, Light = LightingFx target, Haze =
--                           colour of the clouds on the horizon, Cloud = colour of the cloud between hub and set }, Settle = the
--                           scene second a skip goes to, and Start() = what happens behind that cloud, just before the film; Look.Load = more
--                           pictures to wait for, From = the second it opens at, Cut = true: a skip ends it at once
--   Step(w, film, dt)       once a frame, before the bodies: everything it moves, from film.T (dt is scene time)
--   Late(w, film)           optional, after the bodies: what hangs on them (their parts are where this frame shows them)
--   Door(w)                 optional, the same while he leaves the hub
--   Clean(w)                takes away what Film put in
-- Films that follow each other (Cine/BossFilm): st.within = it begins behind the shut cloud of the one before it, st.goesOn = it ends behind one, for the next;
-- st.part = which part of its story it plays (w.Part).
-- w (World): Space, Folder, Set, Data, St, Short, Calm, Me (the actor), FX, Sfx(key, opts), Shake(m, s), Flash(color, strength), P(x,
-- y, z) a world point, Prop(name, cf, scale, parent) a model standing in the set (cf in set space), Cloud(name, cf, scale, color) and
-- Sea(top, size, color) the films' block clouds, Light(range) a PointLight on a part of its own, moved by its Parent, Flow(o) a stream of
-- fire and Emitter(cf, size, spec) particles that belong to the set.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local LightingFx = require(Flight:WaitForChild("LightingFx"))
local WingMotion = require(Flight:WaitForChild("WingMotion"))
local WingRig = require(Flight:WaitForChild("WingRig"))
local Film = require(script.Parent:WaitForChild("Film"))
local CloudCover = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("CloudCover"))
local CutsceneArt = require(script.Parent.Parent:WaitForChild("Pets"):WaitForChild("CutsceneArt"))
local State = require(script.Parent.Parent:WaitForChild("ClientState"))

local Sets = {}

do -- the landing on one knee, a fist on the stone (Forge and Hall)
	local function D(x, y, z)
		return Vector3.new(math.rad(x), math.rad(y or 0), math.rad(z or 0))
	end
	-- the last pictures: chest out, chin up, feet apart, both fists on the hips; or leaning into one fist thrown up and out, clear of
	-- the head: straight up beside it the arm was one more salute (owner, 2026-12-22: "Use the salute animation less")
	BodyPose.POSES.heroHips = { Waist = D(9), Neck = D(7), LArm = D(-60, -30, -30), RArm = D(-60, 30, 30), LElbow = D(72), RElbow = D(72), LLeg = D(2, 0, -13), RLeg = D(-2, 0, 13), LKnee = D(-3), RKnee = D(-3) }
	BodyPose.POSES.heroRise = { Waist = D(12, 8, -9), Neck = D(12, -10, 4), LArm = D(-60, -30, -30), RArm = D(170, 0, 46), LElbow = D(72), RElbow = D(6), LLeg = D(6, 0, -18), RLeg = D(-8, 0, 16), LKnee = D(-8), RKnee = D(-4) }
	-- one hand up for the ribbon that comes down, his face free beside the arm
	-- he looks up in wonder: arms half open, his hands clear of his face
	BodyPose.POSES.awe = { Waist = D(5), Neck = D(3), LArm = D(24, 0, -40), RArm = D(24, 0, 40), LElbow = D(38), RElbow = D(38), LLeg = D(-3, 0, -7), RLeg = D(5, 0, 7), LKnee = D(-4), RKnee = D(-8) }
	BodyPose.POSES.catchRibbon = { Waist = D(6, -8), Neck = D(24, -14), LArm = D(-12, 0, -22), RArm = D(156, 0, 12), LElbow = D(28), RElbow = D(10), LLeg = D(-4, 0, -8), RLeg = D(10, 0, 8), LKnee = D(-6), RKnee = D(-10) }
	BodyPose.POSES.filmLand = { Root = D(-20), RootDrop = Vector3.new(0.56, 0, 0), Waist = D(-24, -8), Neck = D(30, 6), LArm = D(-48, 0, -46), RArm = D(66, 0, 4), LElbow = D(16), RElbow = D(6), LLeg = D(-5, 0, -8), RLeg = D(76, 0, 12), LKnee = D(-100), RKnee = D(-95) }
end

local SLOTS = { Forge = Vector3.new(9000, 3000, 0), Hall = Vector3.new(9000, 3000, 6000), Fusion = Vector3.new(9000, 3000, -6000), Gift = Vector3.new(-9000, 3000, -6000), CallBack = Vector3.new(-9000, 3000, 6000), Bundle = Vector3.new(-9000, 3000, 0), Egg = Vector3.new(-9000, 3000, 12000), Boss = Vector3.new(9000, 3000, 12000) }
local WING_SETS = { "Rainbow", "Thunder", "Jets", "Moon", "Stars", "Phoenix", "Arcade", "Ravens", "Olympus", "Glass", "Tomb", "Grove", "Lagoon", "Dawn" } -- a film each (Cine/Scenes); their models carry the name as Pack
local WING_TIER = { Rainbow = 2, Thunder = 3, Jets = 4, Moon = 5, Stars = 6, Forge = 7, Phoenix = 8, Arcade = 9, Ravens = 10, Olympus = 11, Glass = 12, Tomb = 13, Grove = 14, Lagoon = 15, Dawn = 16,
	Egg = 0 } -- (no wings: its models load at the door of its film, for few ever see it)
for _, n in WING_SETS do
	SLOTS[n] = SLOTS.Forge -- never more than one of them stands
end
local IS_STUDIO = RunService:IsStudio()
local WHITE = Color3.new(1, 1, 1)
local UP = Vector3.yAxis
local WINGS, HELD = "ConstellationWings", "ConstellationWingsHeld"
local PVC = nil -- PetVisualController, from the stage

-- a sky per section (tools/section_sky.py, ids in assets/uploads.json): the first is Morning, whose clouds are blocks like the
-- sets' own; the others show the same faces as Flight/EventSky.SECTIONS
local FACES = { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" }
local SKIES = {
	{ "81802215107831", "117867123203871", "107350077360057", "98993198419946", "126471711677599", "139026259942827" },
	{ "108243489231832", "79369626158513", "91303870356175", "96720535515744", "105057014508007", "131772711083483" },
	{ "87960461994465", "108934467482555", "78593844977199", "138752133105746", "77962300202025", "110497976601912" },
	{ "139715925414616", "123945138277297", "94022188178205", "93804296172355", "108877999143311", "72642735739392" },
	{ "70702829844126", "83465928597667", "94843145047439", "93097677591902", "98175553013145", "88414355294124" },
	{ "108729495086346", "135662973678469", "70817470537503", "98978660238568", "95172885940524", "125877135014798" },
	{ "119469557035675", "87224906901737", "121562046441659", "88338944833451", "81826652795492", "114342518050261" },
	{ "103634307664325", "75091868671987", "109392935009269", "75795667178420", "126684961869938", "113091089945367" },
	{ "77330512796875", "77703455500315", "115991343462216", "111878681723615", "106897089845620", "122128179513850" },
	{ "105236091738192", "79540351398457", "93210507481931", "137750507610213", "119343909019257", "120712970254461" },
	{ "109273084674546", "112400740874631", "73481475283938", "135139397846543", "127955051636091", "137040585796167" },
	{ "106371105781476", "111366352914967", "125863215081117", "79400512279377", "121793854184569", "117256632217115" },
	{ "114132612666699", "114734785722085", "82041364659512", "137164213855313", "111958612919502", "130166485083095" },
	{ "111204155310836", "103127843898011", "132048960555045", "100829691904906", "137251354368758", "114088401604451" },
	{ "135424141163895", "134778468410291", "88459012350545", "97581562030845", "135107462044848", "91027549840416" },
	{ "120439198623932", "93232976416876", "116148785296599", "134586212348053", "133439132261740", "131135485142949" },
}

------------------------------------------------------------------------------------------------------------ small helpers

function Sets.Smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local smooth = Sets.Smooth

-- how far T is from a to b, 0..1
function Sets.Span(T, a, b)
	return math.clamp((T - a) / (b - a), 0, 1)
end

-- a smooth path through set or world points, flown at an even speed: curve(u) -> point, direction
function Sets.Curve(p)
	local n, len, total = #p, { 0 }, 0
	for i = 2, n do
		total += math.max((p[i] - p[i - 1]).Magnitude, 1e-3)
		len[i] = total
	end
	local function side(i)
		local a, b = p[math.max(i - 1, 1)], p[math.min(i + 1, n)]
		return (b - a) / math.max(len[math.min(i + 1, n)] - len[math.max(i - 1, 1)], 1e-3)
	end
	return function(u)
		local want, i = math.clamp(u, 0, 1) * total, 2
		while i < n and want > len[i] do
			i += 1
		end
		local h = len[i] - len[i - 1]
		local t = (want - len[i - 1]) / h
		local a, b, m0, m1, t2, t3 = p[i - 1], p[i], side(i - 1) * h, side(i) * h, t * t, t * t * t
		local d = (a * (6 * t2 - 6 * t) + m0 * (3 * t2 - 4 * t + 1) + b * (6 * t - 6 * t2) + m1 * (3 * t2 - 2 * t))
		return a * (2 * t3 - 3 * t2 + 1) + m0 * (t3 - 2 * t2 + t) + b * (3 * t2 - 2 * t3) + m1 * (t3 - t2), if d.Magnitude > 1e-4 then d.Unit else UP
	end, total
end

-- a colour at full light, its saturation at least s and at most `most`
function Sets.Vivid(c, s, v, most)
	local h, s0 = c:ToHSV()
	return Color3.fromHSV(h, math.clamp(s0, s or 0.7, most or 1), v or 1)
end

-- a light or a tint that leaves gold gold: without red in it a blue or green one turns gold olive
function Sets.Warm(c)
	return Color3.new(math.max(c.R, 0.96 * c.G), c.G, c.B)
end

-- the parts of a set model whose name ends in _<key...> ("Glow", "Glow2", "TintCloud"); no key = every part
function Sets.Parts(model, key)
	local out = {}
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") and (not key or p.Name:find("_" .. key, 1, true)) then
			table.insert(out, p)
		end
	end
	return out
end

-- plain stone for one mesh, in any colour: nothing else takes the painted (vertex) colours of a model away. Its picture can only be
-- given in Edit mode, so tools/film_sets_swap.py makes the piece that is copied here
function Sets.Stone(color)
	local a = ReplicatedStorage:FindFirstChild("Assets")
	local t = a and a:FindFirstChild("FilmSets") and a.FilmSets:FindFirstChild("Stone")
	if not t then
		return nil
	end
	local s = t:Clone()
	s.Color = color
	return s
end

function Sets.Paint(parts, color)
	for _, p in parts do
		p.Color = color
	end
end

-- a pet as the reveal functions want it, its rarity's colour, and how wide it stands in studs
function Sets.Pet(speciesId, sizeTier, mutMod)
	local def = PetsConfig.Get(speciesId)
	local size = PetsConfig.Sizes[sizeTier or "Normal"] or PetsConfig.Sizes.Normal
	return { Uid = "", SpeciesId = speciesId, Rarity = def and def.Rarity or "Common", SizeTier = sizeTier or "Normal", Scale = size.Scale, MutMod = mutMod or "None" }
end

function Sets.RarityColor(rarity)
	local d = PetsConfig.Rarities[rarity or ""]
	return if d then d.Color else WHITE
end

function Sets.PetWidth(rp)
	local fp = PetsConfig.Footprint and PetsConfig.Footprint[rp.SpeciesId] or 3
	local scale = tonumber(rp.Scale) or (PetsConfig.Sizes[rp.SizeTier or "Normal"] or PetsConfig.Sizes.Normal).Scale
	return math.max(fp * scale, 1.5)
end

-- its width, height and depth as it stands, read off its model: pets come in every shape
function Sets.PetShape(rp)
	local wide = Sets.PetWidth(rp)
	local a = ReplicatedStorage:FindFirstChild("Assets")
	local pets = a and a:FindFirstChild("Pets")
	local m = pets and pets:FindFirstChild(rp.SpeciesId)
	if not m or not m:IsA("Model") then
		return Vector3.new(wide, 1.1 * wide, wide)
	end
	local e = m:GetExtentsSize()
	return e * (wide / math.max(e.X, e.Z, 0.1))
end

-- Where a low lens stands, and how high it aims, so that something Top studs tall reaches from FeetAt up to TopAt of the
-- picture (shares from its top edge). Eye = height of the lens, Mm = its length, Front = how far the crown leans towards the
-- lens, Near = how far the lowest feet stand before the rest, From = the shortest distance. Returns distance, aim height.
function Sets.Frame(o)
	local half = 12 / o.Mm -- a picture is 24 mm high
	local down = math.atan((o.FeetAt - 0.5) * 2 * half)
	local up = math.atan((0.5 - o.TopAt) * 2 * half)
	local n = o.From
	while true do
		local aim = down - math.atan(o.Eye / math.max(n - (o.Near or 0), 1))
		if math.atan((o.Top - o.Eye) / math.max(n - (o.Front or 0), 1)) - aim <= up or n > o.From + 80 then
			return n, o.Eye + n * math.tan(aim)
		end
		n += 0.5
	end
end

local function assets()
	local a = ReplicatedStorage:FindFirstChild("Assets")
	return a and a:FindFirstChild("FilmSets")
end

function Sets.Ready()
	local f = assets()
	return f ~= nil and f:FindFirstChild("FarPeak") ~= nil and f:FindFirstChild("GiftFloor") ~= nil and CutsceneArt.FilmCloud("SeaFar") ~= nil
end

-- the painted strips (cloud, fire, light, cloth) and a sky's six faces
local function pictures(sky)
	local list = {}
	for _, id in SKIES[sky] or {} do
		table.insert(list, "rbxassetid://" .. id)
	end
	for _, n in { "vfx_fire_strip", "vfx_shock_strip", "vfx_cloud_strip", "vfx_curtain_strip", "vfx_ribbon_strip", "vfx_stone" } do
		table.insert(list, FXKit.tex(n))
	end
	return list
end

-- one piece at a time and none while a film runs: all at once they held a picture for a third of a second
function Sets.Preload()
	local f, me = assets(), Players.LocalPlayer
	if not f then
		return
	end
	local lists = {}
	for _, n in { 1, 2, 3, 11, 16 } do -- the skies the Fusion, Gift, Bundle and CallBack films need; the Forge and the Hall load theirs at the door
		table.insert(lists, pictures(n))
	end
	local function load(all)
		for _, list in all do
			while (me:GetAttribute("CineState") or "") ~= "" or me:GetAttribute("FilmName") do
				task.wait(0.5)
			end
			FXKit.load(list)
			task.wait(0.1)
		end
	end
	local function take(want) -- the models of the packs that are wanted
		local all = {}
		for _, m in f:GetChildren() do
			local pack = m:GetAttribute("Pack") or ""
			if want(if string.find(pack, "^Boss") then 0 else WING_TIER[pack]) then -- (a boss's come with it: Cine/BossFilm)
				local list = m:GetDescendants()
				table.insert(list, m)
				table.insert(all, list)
			end
		end
		return all
	end
	for _, list in take(function(tier)
		return tier == nil
	end) do
		table.insert(lists, list)
	end
	load(lists)
	local function next_() -- of the wings' own sets only the one he may buy next: ten of them would fill a phone's memory
		local tier = (tonumber(me:GetAttribute("WingTier")) or 1) + 1
		load(take(function(t)
			return t == tier
		end))
	end
	me:GetAttributeChangedSignal("WingTier"):Connect(next_)
	next_()
end

------------------------------------------------------------------------------------------------------------ effects
-- One kit for every film: a pool of blocks (debris with weight, things that stream to a point), shock waves, dust and flying fire
-- drawn with textures, a pool of cloud pieces, layered FXKit bursts and one layer of drifting bits round the camera. All of it
-- runs on scene time.

local FX = {}
local rng = Random.new()
local BLOCKS, PUFFS = if FXKit.DeviceScale < 1 then 64 else 110, 16
local BALL, HOME = 1, 2
local block = { part = {}, mode = {}, a = {}, b = {}, rot = {}, spin = {}, age = {}, life = {}, size = {}, fit = {}, near = {}, g = {}, drag = {}, wait = {}, done = {}, cool = {} }
local puff = { part = {}, whole = {}, pos = {}, vel = {}, rot = {}, age = {}, life = {}, s0 = {}, s1 = {}, alpha = {} }
local moveParts, moveCFs = {}, {}
local fxFolder, nextBlock, nextPuff, PUFF = nil, 0, 0, 75 -- studs across a piece of cloud at size 1
local bursts, newBursts, emitters, air, airOn, airEye, lastSpeed = {}, {}, {}, nil, false, Vector3.zero, 1
local FIRE_STRIP, SHOCK_STRIP = FXKit.tex("vfx_fire_strip") or FXKit.T.beamSoft, FXKit.tex("vfx_shock_strip") or FXKit.T.beamSoft
Sets.CLOUDS, Sets.CURTAIN = FXKit.tex("vfx_cloud_strip") or FXKit.T.beamSoft, FXKit.tex("vfx_curtain_strip") or FXKit.T.beamSoft
local ARCS, BEND, LEAN = 8, 4 / 3 * math.tan(math.pi / 16), CFrame.Angles(math.rad(22), 0, 0) -- a ring is eight curved beams that lean outward
local FADE = {} -- how see-through a ring is, by twelfths of its life
for i = 0, 12 do
	FADE[i] = NumberSequence.new(1 - 0.8 * (1 - i / 12) ^ 1.2)
end
local shocks, dusts, fires, nextShock, nextDust = {}, {}, {}, 0, 0

local function ghost(p)
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	return p
end

-- a copy of one of the films' block clouds
local function cloudPart(name)
	local src = CutsceneArt.FilmCloud(name)
	local p = ghost(if src then src:Clone() else Instance.new("Part"))
	p:ClearAllChildren()
	return p
end

local function buildFx()
	fxFolder = Instance.new("Folder")
	fxFolder.Name = "FilmFX"
	for i = 1, BLOCKS do -- broken blocks of the game with studs on them, nearly white (tools/art/film_bits.py); plain ones while that pack is missing
		local set = assets()
		local bit = set and set:FindFirstChild("FilmBit" .. (i - 1) % 3 + 1)
		local src = bit and bit:FindFirstChildWhichIsA("BasePart")
		local p = ghost(if src then src:Clone() else Instance.new("Part"))
		p.Name, p.Transparency, p.Size = "Block", 1, Vector3.one
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Parent = fxFolder
		block.part[i], block.life[i], block.age[i] = p, 0, 0
	end
	for i = 1, PUFFS do
		local p = cloudPart(if i % 2 == 0 then "Wad1" else "Wad2")
		p.Name, p.Transparency = "Puff", 1
		puff.whole[i] = p.Size * (PUFF / p.Size.X)
		p.Parent = fxFolder
		puff.part[i], puff.life[i], puff.age[i] = p, 0, 0
	end
	for k = 1, 3 do
		local p, f = ghost(Instance.new("Part")), ghost(Instance.new("Part"))
		p.Name, p.Transparency, p.Size, p.Parent = "Shock", 1, Vector3.one, fxFolder
		f.Name, f.Transparency, f.Size, f.Parent = "ShockFloor", 1, Vector3.new(1, 0.05, 1), fxFolder
		local d = Instance.new("Decal")
		d.Texture, d.Face, d.Transparency, d.Parent = FXKit.T.ringHd or "", Enum.NormalId.Top, 1, f
		local r = { part = p, floor = f, decal = d, ends = {}, turn = {}, beams = {}, life = 0, age = 0, at = 0 }
		for i = 1, ARCS do
			r.ends[i], r.turn[i] = Instance.new("Attachment"), CFrame.Angles(0, 2 * math.pi * i / ARCS, 0)
			r.ends[i].Parent = p
		end
		for i = 1, ARCS do
			local b = Instance.new("Beam")
			b.Attachment0, b.Attachment1, b.Texture = r.ends[i], r.ends[i % ARCS + 1], SHOCK_STRIP
			b.TextureMode, b.TextureLength, b.TextureSpeed, b.Segments = Enum.TextureMode.Stretch, 1, 0, 10
			b.FaceCamera, b.LightEmission, b.LightInfluence, b.Enabled, b.Parent = false, 1, 0, false, p
			r.beams[i] = b
		end
		shocks[k] = r
	end
	for k = 1, if FXKit.T.dust then 4 else 0 do -- one emitter to every side, so the dust rolls away from the spot it came from
		local p = ghost(Instance.new("Part"))
		p.Name, p.Transparency, p.Size, p.Parent = "Dust", 1, Vector3.one, fxFolder
		local d = { part = p, jets = {} }
		for i = 1, 8 do
			local a = Instance.new("Attachment")
			a.Parent = p
			local e = FXKit.emitter(a, { tex = FXKit.T.dust, life = NumberRange.new(1), size = NumberSequence.new(1), alpha = NumberSequence.new(1), light = 0, influence = 1, dir = Enum.NormalId.Front,
				spread = Vector2.new(9, 9), spin = NumberRange.new(-40, 40) })
			d.jets[i] = { a = a, e = e }
			table.insert(emitters, e)
		end
		dusts[k] = d
	end
end

-- o: At, N, R (spread of the start), Dir + Spread (0 = straight, 1 = a wide cone; no Dir = every way), Speed, Size { a, b }, Life,
-- G (gravity, studs/s2), Drag, Colors, Glow (white-hot at first, solid once it has cooled), Cool (the colour it cools to), Clear (a face: what would
-- fly between it and the lens goes the other way). Size gives three sizes: many small ones, a few large ones
function FX.Chunks(o)
	local neon = if o.Glow then Enum.Material.Neon else Enum.Material.SmoothPlastic
	for _ = 1, math.ceil((o.N or 12) * FXKit.DeviceScale) do
		nextBlock = nextBlock % BLOCKS + 1
		local k, p = nextBlock, block.part[nextBlock]
		local d = rng:NextUnitVector()
		if o.Dir then
			d = (o.Dir + d * (o.Spread or 0.5)).Unit
		end
		local dice, from = rng:NextNumber(), rng:NextUnitVector() * (o.R or 0)
		if o.Clear then
			local to = (workspace.CurrentCamera.CFrame.Position - o.Clear) * Vector3.new(1, 0, 1)
			to = if to.Magnitude > 0.1 then to.Unit else Vector3.zero
			d -= to * (d:Dot(to) + math.abs(d:Dot(to)))
			from -= to * (from:Dot(to) + math.abs(from:Dot(to)))
		end
		local s = o.Size[1] + (o.Size[2] - o.Size[1]) * (if dice < 0.5 then 0.1 elseif dice < 0.84 then 0.45 else 1) * rng:NextNumber(0.85, 1)
		block.mode[k], block.a[k], block.b[k] = BALL, o.At + from, d * o.Speed * rng:NextNumber(0.45, 1)
		block.rot[k], block.spin[k] = CFrame.Angles(rng:NextNumber(0, 6), rng:NextNumber(0, 6), 0), rng:NextUnitVector() * rng:NextNumber(2, 9)
		block.age[k], block.life[k], block.wait[k], block.g[k], block.drag[k] = 0, (o.Life or 1.6) * rng:NextNumber(0.7, 1.15), 0, o.G or 60, o.Drag or 0.4
		block.size[k], block.done[k] = Vector3.new(s, s * rng:NextNumber(0.6, 1), s * rng:NextNumber(0.6, 1)), nil
		block.fit[k], block.near[k], block.cool[k] = 1, o.Near or (if o.Glow then 8 else 5), if o.Glow then o.Cool or false else nil
		p.Material, p.Color, p.Size, p.Transparency = neon, o.Colors[rng:NextInteger(1, #o.Colors)], block.size[k], 0
	end
end

-- a shock wave: a wall of torn air that runs out from At over the ground, a line of light at its foot, and stones it throws up. o: At,
-- R0, R1, Sec, H (its height), Color, Floor (false = in the air: no line on the ground), Stones (their colours, nil = none)
function FX.Ring(o)
	nextShock = nextShock % #shocks + 1
	local r = shocks[nextShock]
	r.life, r.age, r.r0, r.r1, r.h, r.step = o.Sec, 0, o.R0, o.R1, o.H * 2, -1
	r.part.CFrame, r.floor.CFrame = CFrame.new(o.At), CFrame.new(o.At + UP * 0.15)
	r.lies = o.Floor ~= false
	local c = ColorSequence.new(WHITE:Lerp(o.Color, 0.45))
	for _, b in r.beams do
		b.Color, b.Enabled = c, true
	end
	r.decal.Color3, r.decal.Transparency = WHITE:Lerp(o.Color, 0.5), 1
	if o.Stones then
		FX.Chunks({ At = o.At, N = 16, R = o.R0, Dir = Vector3.new(0, 0.55, 0), Spread = 1, Speed = math.clamp(o.R1 / o.Sec * 0.55, 20, 130), Size = { o.H * 0.05, o.H * 0.16 }, Life = 1.3, G = 90, Colors = o.Stones })
	end
end

-- soft dust or smoke: o: At, N (all of it, 16), R, Out (speed away from At), S0, S1 (studs at birth and at the end), Life, Color, Alpha
-- (transparency at the thickest), Rise (studs/s2 upward), Dir + Spread (all of it one way; without them it rolls out over the ground),
-- Clear (the way to the lens or to him: none rolls there)
function FX.Dust(o)
	local n = #dusts > 0 and FXKit.take(FXKit.Global, (o.N or 16) * FXKit.DeviceScale) or 0
	if n < 1 then
		return
	end
	nextDust = nextDust % #dusts + 1
	local d = dusts[nextDust]
	d.part.CFrame = CFrame.new(o.At)
	local s0, s1, life, out = o.S0 or 3, o.S1 or 9, o.Life or 1.3, o.Out or 20
	local size, alpha, color = FXKit.seqT({ 0, s0, 0.3, s0 + (s1 - s0) * 0.62, 1, s1 }), FXKit.fade(o.Alpha or 0.45, 0.07, 0.3), ColorSequence.new(o.Color or WHITE)
	local lives, speeds, lift = NumberRange.new(life * 0.65, life * 1.15), NumberRange.new(out * 0.3, out), Vector3.new(0, o.Rise or 3, 0)
	for i, j in d.jets do
		local dir
		if o.Dir then
			dir = (o.Dir + rng:NextUnitVector() * (o.Spread or 0.4)).Unit
		else
			local a = (i + rng:NextNumber(-0.3, 0.3)) / #d.jets * 2 * math.pi
			dir = Vector3.new(math.sin(a), rng:NextNumber(0.04, 0.2), math.cos(a)).Unit
			if o.Clear and dir:Dot(o.Clear) > 0.3 then
				continue
			end
		end
		j.a.CFrame = CFrame.lookAlong(dir * (o.R or 0), dir)
		local e = j.e
		e.Size, e.Transparency, e.Color, e.Lifetime, e.Speed, e.Acceleration, e.Drag = size, alpha, color, lives, speeds, lift, o.Drag or 1.6
		e:Emit(math.floor(n * i / #d.jets) - math.floor(n * (i - 1) / #d.jets))
	end
end

-- a thing that flies and burns, up to four at once: a small white-hot heart in a glow of its colour, tongues of flame that stream off
-- it against its flight, a torn wake that cools to nothing, embers and smoke. Little of it is pure light: before a bright sky that
-- only makes a white blot. f = FX.Fire(k, { Size (studs across), Color, Wake (seconds), Smoke (colour, nil = none) });
-- f.Set(position, on, the way it flies) once a frame
local KINDLE = { Lick = 9, Head = 1, Core = 1 } -- a fire out of the picture is not simulated: after a cut it starts with these
local function buildFire()
	local T = FXKit.T
	local p = ghost(Instance.new("Part"))
	p.Name, p.Transparency, p.Size, p.Parent = "Fire", 1, Vector3.one, fxFolder
	local f = { part = p, on = false, em = {}, trails = {} }
	local function add(name, spec)
		if spec.tex then
			spec.name = name
			f.em[name] = FXKit.emitter(p, spec)
			table.insert(emitters, f.em[name])
		end
	end
	local one, none = NumberSequence.new(1), NumberRange.new(0)
	add("Smoke", { tex = T.smoke, book = "once", light = 0, influence = 0.6, life = NumberRange.new(0.9, 1.5), size = one, alpha = FXKit.fade(0.5, 0.15, 0.4), speed = NumberRange.new(1, 5), zoff = -2 })
	add("Lick", { tex = T.flame, book = "loop", light = 0.35, life = NumberRange.new(0.2, 0.42), size = one, alpha = FXKit.seqT({ 0, 0.5, 0.2, 0.05, 0.6, 0.25, 1, 1 }), locked = true, dir = Enum.NormalId.Back,
		spread = Vector2.new(15, 15), orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(-90) }) -- this way of standing lays a picture's width along the path: turned, the tongue's tip points back
	add("Head", { tex = T.glow, light = 0.35, life = NumberRange.new(0.2), size = one, alpha = FXKit.fade(0.55, 0.3, 0.7), speed = none, locked = true })
	add("Core", { tex = T.glow, light = 0.8, life = NumberRange.new(0.18), size = one, alpha = FXKit.fade(0.15, 0.3, 0.7), speed = none, locked = true, zoff = 0.5 })
	add("Ember", { tex = T.ember, life = NumberRange.new(0.5, 1.2), size = one, alpha = FXKit.fade(0, 0.05, 0.6), speed = NumberRange.new(4, 20), drag = 1, accel = Vector3.new(0, -8, 0) })
	for i = 1, 2 do
		local a, b, t = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Trail")
		a.Parent, b.Parent = p, p
		t.Attachment0, t.Attachment1, t.FaceCamera, t.LightEmission, t.LightInfluence, t.Enabled = a, b, true, if i == 1 then 0.35 else 0.7, 0, false
		t.Texture, t.TextureMode = if i == 1 then FIRE_STRIP else T.beamSoft or "", if i == 1 then Enum.TextureMode.Static else Enum.TextureMode.Stretch
		t.WidthScale, t.Transparency = FXKit.seq(if i == 1 then { 1, 0.8, 0.25 } else { 1, 0.4, 0 }), FXKit.seqT(if i == 1 then { 0, 0.15, 0.5, 0.4, 1, 1 } else { 0, 0.2, 0.4, 0.6, 1, 1 })
		t.Parent = p
		f.trails[i] = { t = t, a = a, b = b }
	end
	function f.Set(at, on, way)
		local gap = (workspace.CurrentCamera.CFrame.Position - at).Magnitude / f.across -- near the lens its two glows would be one white field
		local step = if gap > 5 then 1 elseif gap > 2.8 then 2 else 3
		if step ~= f.step then
			f.step = step
			for name, s in f.glows do
				if f.em[name] then
					f.em[name].Size = s[step]
				end
			end
		end
		p.CFrame = if way then CFrame.lookAlong(at, way, if math.abs(way.Y) > 0.95 then Vector3.xAxis else UP) else CFrame.new(at)
		if on ~= f.on then
			f.on = on
			for name, e in f.em do
				e.Enabled = on and (name ~= "Smoke" or f.smokes)
				if not on and not way and KINDLE[name] then -- it has burst: nothing of it hangs on where it was
					e:Clear()
				end
			end
			for _, t in f.trails do
				t.t:Clear()
				t.t.Enabled = on
			end
		end
	end
	return f
end

function FX.Fire(k, o)
	local f = fires[k] or buildFire()
	fires[k] = f
	local z, c = o.Size, o.Color
	local deep = c:Lerp(Color3.new(0, 0, 0), 0.45)
	local cool = FXKit.cs(WHITE:Lerp(c, 0.4), c, c, deep)
	f.part.Size = Vector3.one * (0.5 * z)
	f.across, f.step, f.glows = z, 1, {}
	for name, s in { Head = 2.2, Core = 0.95 } do
		f.glows[name] = { NumberSequence.new(z * s), NumberSequence.new(z * s * 0.6), NumberSequence.new(z * s * 0.3) }
	end
	local rate = FXKit.DeviceScale
	local function dress(name, size, perSec, color)
		local e = f.em[name]
		if e then
			e.Size, e.Rate, e.Color = size, perSec * rate, color
		end
	end
	f.smokes = o.Smoke ~= nil
	dress("Smoke", FXKit.seq({ z * 0.7, z * 2 }, 0.25), 9, ColorSequence.new(o.Smoke or WHITE))
	dress("Lick", FXKit.seqT({ 0, z * 0.8, 0.35, z * 1.6, 1, z * 0.5 }), 48, cool)
	dress("Head", f.glows.Head[1], 15 / rate, ColorSequence.new(c))
	dress("Core", f.glows.Core[1], 16 / rate, ColorSequence.new(WHITE:Lerp(c, 0.2)))
	if f.em.Lick then
		f.em.Lick.Speed = NumberRange.new(z * 1.6, z * 4.6)
	end
	dress("Ember", FXKit.seq({ z * 0.13, z * 0.09, 0 }, 0.4), 28, cool)
	for i, t in f.trails do
		local half = z * (if i == 1 then 0.52 else 0.13)
		t.a.Position, t.b.Position = Vector3.new(0, half, 0), Vector3.new(0, -half, 0)
		t.t.Lifetime, t.t.TextureLength = (o.Wake or 0.6) * (if i == 1 then 1 else 0.55), if i == 1 then z * 5 else 1 -- the second is stretched: there the length is how often the picture repeats
		t.t.Color = if i == 1 then cool else ColorSequence.new(WHITE:Lerp(c, 0.15), c)
	end
	return f
end

-- blocks that stream from one point to another, one after the other: o: From(), To() world points, N, Sec (each one's flight),
-- Over (seconds the starts are spread over), Arc (studs they swing out), Size { a, b }, Near (how many times its own size away from
-- the lens a block starts to shrink), Colors, Glow, Land(k, n)
function FX.Stream(o)
	local n = math.ceil(o.N * FXKit.DeviceScale)
	for i = 1, n do
		nextBlock = nextBlock % BLOCKS + 1
		local k, p = nextBlock, block.part[nextBlock]
		local s = rng:NextNumber(o.Size[1], o.Size[2])
		block.mode[k], block.a[k], block.b[k] = HOME, { From = o.From, To = o.To, Swing = rng:NextUnitVector() * (o.Arc or 10), Out = rng:NextUnitVector() * (o.R or 0), n = i, N = n }, Vector3.zero
		block.rot[k], block.spin[k] = CFrame.Angles(rng:NextNumber(0, 6), rng:NextNumber(0, 6), 0), rng:NextUnitVector() * rng:NextNumber(3, 9)
		block.age[k], block.life[k], block.wait[k] = 0, o.Sec, (i - 1) / n * (o.Over or 0.4)
		block.size[k], block.done[k] = Vector3.new(s, s * 0.7, s * 0.8), o.Land
		block.fit[k], block.near[k], block.cool[k] = 1, o.Near or (if o.Glow then 8 else 5), nil
		p.Material, p.Color, p.Size, p.Transparency = if o.Glow then Enum.Material.Neon else Enum.Material.SmoothPlastic, o.Colors[rng:NextInteger(1, #o.Colors)], block.size[k], 1
	end
end

-- pieces of cloud, dust or smoke: o: At, N, R, Vel (all of them), Out (speed away from At), S0, S1 (size at birth and at the end, 1 = 75
-- studs), Life, Color, Alpha (transparency at the thickest, 0 = solid)
function FX.Puffs(o)
	for i = 1, o.N or 4 do
		nextPuff = nextPuff % PUFFS + 1
		local k, p = nextPuff, puff.part[nextPuff]
		local d = rng:NextUnitVector()
		if o.Flat then
			local a = (i + rng:NextNumber(-0.3, 0.3)) / (o.N or 4) * 2 * math.pi
			d = Vector3.new(math.sin(a), rng:NextNumber(0, 0.15), math.cos(a))
		end
		puff.pos[k], puff.vel[k] = o.At + d * (o.R or 0), (o.Vel or Vector3.zero) + d * (o.Out or 0)
		puff.rot[k] = CFrame.Angles(0, rng:NextNumber(0, 6.28), 0)
		puff.age[k], puff.life[k], puff.s0[k], puff.s1[k], puff.alpha[k] = 0, (o.Life or 1.4) * rng:NextNumber(0.8, 1.15), (o.S0 or 0.1) * rng:NextNumber(0.8, 1.2), (o.S1 or 0.3) * rng:NextNumber(0.8, 1.2), o.Alpha or 0
		p.Color = o.Color or WHITE
	end
end

-- an FXKit burst built once a session under its name (layersFn returns FXKit layers) and played at cf
function FX.Burst(name, layersFn, cf, color, scale)
	local b = bursts[name]
	if not b then
		b = FXKit.burst(fxFolder, "Film" .. name, layersFn())
		bursts[name] = b
		table.insert(newBursts, name)
		for _, l in b.layers do
			table.insert(emitters, l.e)
		end
	end
	FXKit.play(b, if typeof(cf) == "Vector3" then CFrame.new(cf) else cf, color, scale, nil, FXKit.Global)
end

-- the heart of a big hit: a soft light and balls of fire that open and tear. Most hits are followed by slow motion, which would hold
-- a normal flash over the picture for a second and a half: the light is over in a fifth of a second. behind = studs it is drawn behind
-- its place (a light round a pet, not a veil over it)
function Sets.Core(size, behind)
	local T, out = FXKit.T, {}
	if T.glow then
		table.insert(out, { n = 1, tint = "soft", spec = { tex = T.glow, light = 0.5, life = NumberRange.new(0.2), size = FXKit.seqT({ 0, size * 0.6, 1, size * 1.3 }), alpha = FXKit.seqT({ 0, 0.15, 1, 1 }), zoff = if behind then -behind else 1 } })
	end
	if T.burst then
		table.insert(out, { n = 4, tint = "hot", spec = { tex = T.burst, book = "once", light = 0.4, life = NumberRange.new(0.3, 0.5), size = FXKit.seqT({ 0, size * 0.35, 1, size * 0.95 }), alpha = FXKit.seqT({ 0, 0.05, 0.5, 0.3, 1, 1 }),
			speed = NumberRange.new(size * 0.3, size * 0.9), drag = 3, zoff = if behind then -behind else nil } })
	end
	return out
end

-- light things that a blast throws up and that sail down turning (feathers, petals): bare blocks as large as these read as leftovers.
-- color nil = the burst's own; behind as in Sets.Core
function Sets.Flutter(tex, n, size, speed, color, behind)
	return if tex then { n = n, tint = if color then nil else "flat", spec = { tex = tex, light = 0, influence = 0, color = if color then ColorSequence.new(color) else nil,
		life = NumberRange.new(1.3, 2.3), size = FXKit.seq({ size }, size * 0.35), alpha = FXKit.fade(0, 0.05, 0.75), speed = NumberRange.new(speed * 0.3, speed), drag = 2.4,
		accel = Vector3.new(0, -11, 0), spin = NumberRange.new(-170, 170), zoff = if behind then -behind else nil } } else nil
end

-- the bits that drift through the whole picture (embers, feathers, streaks of wind): spec as FXKit.emitter, nil = off
function FX.Air(spec)
	if air then
		air:Destroy()
		air = nil
	end
	airOn = spec ~= nil
	if airOn then
		local p = ghost(Instance.new("Part"))
		p.Name, p.Transparency, p.Size = "Air", 1, spec.Box or Vector3.new(150, 90, 150)
		spec.shape, spec.style = Enum.ParticleEmitterShape.Box, Enum.ParticleEmitterShapeStyle.Volume
		spec.rate = (spec.rate or 20) * FXKit.DeviceScale
		p.Parent = fxFolder
		local e = FXKit.emitter(p, spec)
		e.Enabled = true
		air = p
	end
end

local function hideShock(r)
	r.life, r.decal.Transparency = 0, 1
	for _, b in r.beams do
		b.Enabled = false
	end
end

local function stepFx(dt, speed)
	table.clear(moveParts)
	table.clear(moveCFs)
	local eye = workspace.CurrentCamera.CFrame.Position
	local B = block
	for k = 1, BLOCKS do
		local life = B.life[k]
		if life > 0 then
			local p = B.part[k]
			if B.wait[k] > 0 then
				B.wait[k] -= dt
			else
				local age = B.age[k] + dt
				B.age[k] = age
				local u = age / life
				if u >= 1 then
					B.life[k] = 0
					p.Transparency = 1
					if B.done[k] then
						B.done[k](B.a[k].n, B.a[k].N)
						B.done[k] = nil
					end
				else
					local cf
					local mode, fit = B.mode[k], 1
					if mode == BALL then
						local v = B.b[k] * (1 - math.min(B.drag[k] * dt, 0.9)) - UP * (B.g[k] * dt)
						B.b[k] = v
						B.a[k] += v * dt
						local s = B.spin[k] * dt
						B.rot[k] *= CFrame.Angles(s.X, s.Y, s.Z)
						cf = CFrame.new(B.a[k]) * B.rot[k]
						fit = if u > 0.7 then (1 - u) / 0.3 else 1
						if u > 0.28 and B.cool[k] ~= nil then
							p.Material, p.Color, B.cool[k] = Enum.Material.SmoothPlastic, B.cool[k] or p.Color, nil
						end
					else
						local h = B.a[k]
						local w = u * u * (3 - 2 * u)
						local s = B.spin[k] * dt
						B.rot[k] *= CFrame.Angles(s.X, s.Y, s.Z)
						cf = CFrame.new((h.From() + h.Out * (1 - w)):Lerp(h.To(), w) + h.Swing * math.sin(math.pi * u)) * B.rot[k]
						p.Transparency = 0
					end
					-- a block that comes near the lens is drawn smaller, a glowing one most: none may be a flat square in the picture
					fit *= math.min((cf.Position - eye).Magnitude / (B.near[k] * B.size[k].Magnitude), 1)
					if fit ~= B.fit[k] then
						B.fit[k], p.Size = fit, B.size[k] * fit
					end
					table.insert(moveParts, p)
					table.insert(moveCFs, cf)
				end
			end
		end
	end
	local Q = puff
	for k = 1, PUFFS do
		if Q.life[k] > 0 then
			local p = Q.part[k]
			Q.age[k] += dt
			local u = Q.age[k] / Q.life[k]
			if u >= 1 then
				Q.life[k] = 0
				p.Transparency = 1
			else
				Q.vel[k] *= 1 - math.min(0.8 * dt, 0.9)
				Q.pos[k] += Q.vel[k] * dt
				local s = Q.s0[k] + (Q.s1[k] - Q.s0[k]) * (1 - (1 - u) ^ 2)
				p.Size = Q.whole[k] * s
				local gap = (Q.pos[k] - eye).Magnitude / (PUFF * s) -- and one that comes over the lens clears before it blinds it
				p.Transparency = 1 - (1 - Q.alpha[k]) * (1 - smooth((u - 0.45) / 0.55)) * smooth((gap - 0.6) / 0.6)
				table.insert(moveParts, p)
				table.insert(moveCFs, CFrame.new(Q.pos[k]) * Q.rot[k])
			end
		end
	end
	if #moveParts > 0 then
		workspace:BulkMoveTo(moveParts, moveCFs, Enum.BulkMoveMode.FireCFrameChanged)
	end
	for _, r in shocks do
		if r.life > 0 then
			r.age += dt
			local u = r.age / r.life
			if u >= 1 then
				hideShock(r)
			else
				local R = r.r0 + (r.r1 - r.r0) * (1 - (1 - u) ^ 2.6)
				local wide, bend = r.h * math.min(1, 0.25 + u * 6) * (1 - 0.75 * u * u), R * BEND
				local foot = CFrame.new(0, if r.lies then -0.09 * wide else 0, R) * LEAN -- on a floor its white line lies under it: seen, it was the hard rim of a bowl
				for i, a in r.ends do
					a.CFrame = r.turn[i] * foot
				end
				local n = math.floor(u * 12)
				for _, b in r.beams do
					b.Width0, b.Width1, b.CurveSize0, b.CurveSize1 = wide, wide, bend, bend
					if n ~= r.step then
						b.Transparency = FADE[n]
					end
				end
				r.step = n
				if r.lies then
					r.floor.Size, r.decal.Transparency = Vector3.new(R * 2.33, 0.05, R * 2.33), 0.2 + 0.8 * u -- the line sits at 0.86 of the picture
				end
			end
		end
	end
	local cut = (eye - airEye).Magnitude > 30
	airEye = eye
	if air then -- none is born at the lens, where a petal is a disc as wide as the picture, and none stays there from the shot before
		air.CFrame = workspace.CurrentCamera.CFrame * CFrame.new(0, 0, -air.Size.Z / 2 - 12)
		if cut then
			local e = air:FindFirstChildOfClass("ParticleEmitter")
			e:Clear()
			e:Emit(math.floor(e.Rate * e.Lifetime.Max * 0.5))
		end
	end
	if cut then
		for _, f in fires do
			for name, n in KINDLE do
				if f.on and f.em[name] then
					f.em[name]:Emit(n)
				end
			end
		end
	end
	if math.abs(speed - lastSpeed) > 0.04 or (speed == 1 and lastSpeed ~= 1) then -- slow motion slows the particles too
		lastSpeed = speed
		for _, e in emitters do
			e.TimeScale = speed
		end
		local e = air and air:FindFirstChildOfClass("ParticleEmitter")
		if e then
			e.TimeScale = speed
		end
	end
end

local function clearFx()
	FX.Air(nil)
	for k = 1, BLOCKS do
		block.life[k], block.done[k], block.part[k].Transparency = 0, nil, 1
	end
	for k = 1, PUFFS do
		puff.life[k], puff.part[k].Transparency = 0, 1
	end
	for _, r in shocks do
		hideShock(r)
	end
	for _, f in fires do
		f.Set(f.part.Position, false)
	end
	lastSpeed = 1
	for _, e in emitters do
		e.TimeScale = 1
		e:Clear()
	end
end

------------------------------------------------------------------------------------------------------------ wings nobody wears
-- A wing model posed by hand (WingMotion only drives worn ones): the old pair on his back, the giant pair on the anvil.

local Rig = {}
Rig.__index = Rig

function Sets.Wings(tier, parent)
	local m = PVC.BuildWingModel(tier)
	local root = m.PrimaryPart or m:FindFirstChild("Root")
	local r = setmetatable({ Model = m, tier = tier, Root = root, Attach = m:GetAttribute("AttachCFrame") or CFrame.new(0, 0.35, 0.55), Span = m:GetExtentsSize().X, all = {}, list = {}, cfs = {}, s = 1 }, Rig)
	local index = {}
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			ghost(d)
			local pivot = d:GetAttribute("Pivot")
			local seg = d:GetAttribute("Kind") == "segment" and typeof(pivot) == "Vector3"
			local rel = root.CFrame:ToObjectSpace(d.CFrame)
			local e = { p = d, rel0 = rel, rel = rel, size = d.Size, color = d.Color, mat = d.Material, trans = d.Transparency, glow = d:GetAttribute("Kind") == "glow",
				outer = d:GetAttribute("Seg") == "Outer", up = d:GetAttribute("JointParent") }
			if seg then
				local side = d:GetAttribute("Side")
				e.pivot0, e.side = pivot * m:GetScale(), if typeof(side) == "number" then side else (if rel.X >= 0 then 1 else -1)
			elseif typeof(pivot) == "Vector3" and typeof(d:GetAttribute("SpinAxis")) == "Vector3" then -- a fan, a ring: turns
				e.axis0, e.speed = CFrame.lookAlong(pivot * m:GetScale(), -d:GetAttribute("SpinAxis")), d:GetAttribute("Spin") or 1
			end
			index[d.Name] = e
			table.insert(r.all, e)
			table.insert(r.list, d)
		end
	end
	local wide = WingRig.Span(m)
	if wide then -- a folding pair: its parts stay together and its bones do the rest (Rig:Pose)
		r.fold, r.Span, r.whole = true, wide.Wide, m:GetScale()
	end
	for _, e in r.all do -- an Outer hangs from its Inner, a glow from its segment, a fan or a ring from the segment it sits on
		e.parent = if type(e.up) == "string" then index[e.up] else nil
	end
	m.Parent, r.home, r.shown = parent, parent, true
	return r
end

-- where its Root is, the bend of both sides in degrees (inner flap, inner sweep, outer flap, outer sweep) and its size; right = other four for the
-- right side (folding pairs only)
function Rig:Pose(cf, fi, si, fo, so, scale, right)
	scale = scale or 1
	if scale ~= self.s or not self.posed then
		self.s, self.posed = scale, true
		if self.fold then -- its bones have to grow with it
			self.Model:ScaleTo(self.whole * scale)
		end
		for _, e in self.all do
			e.p.Size = e.size * scale
			e.rel = e.rel0.Rotation + e.rel0.Position * scale
			e.pivot = if e.pivot0 then CFrame.new(e.pivot0 * scale) else nil
			e.axis = if e.axis0 then e.axis0.Rotation + e.axis0.Position * scale else nil
		end
	end
	for _, e in self.all do
		local turn = CFrame.identity
		if e.pivot and not self.fold then
			local f, s = if e.outer then fo else fi, if e.outer then so else si
			turn = e.pivot * CFrame.Angles(0, -e.side * math.rad(s), 0) * CFrame.Angles(0, 0, e.side * math.rad(f)) * e.pivot:Inverse()
			local up = e.parent
			if up and up.pivot and up.outer ~= e.outer then
				turn = up.pivot * CFrame.Angles(0, -up.side * math.rad(si), 0) * CFrame.Angles(0, 0, up.side * math.rad(fi)) * up.pivot:Inverse() * turn
			end
			e.turn = turn
		end
	end
	local now = os.clock()
	for i, e in self.all do
		local rel, on = e.rel, e
		while on and not on.turn do
			if on.axis then
				rel = on.axis * CFrame.Angles(0, 0, now * on.speed) * on.axis:Inverse() * rel
			end
			on = on.parent
		end
		self.cfs[i] = cf * (if on then on.turn * rel else rel)
	end
	workspace:BulkMoveTo(self.list, self.cfs, Enum.BulkMoveMode.FireCFrameChanged)
	WingMotion.Pose(self.Model, self.tier, now, "run")
	if self.fold then
		WingRig.Pose(self.Model, now, "hand", WingRig.Bend(fi, si, fo, so, true), if right then WingRig.Bend(right[1], right[2], right[3], right[4], true) else nil)
	end
end

-- a place on a bone of a folding pair, in the world: `at` in the bone's axes, scale = how much larger the pair is than its model
function Sets.OnBone(model, name, at, scale)
	local b = model:FindFirstChild(name, true)
	return if b and b:IsA("Bone") then b.TransformedWorldCFrame * (at * scale) else nil
end

function Rig:Show(on)
	if self.shown ~= on then
		self.shown = on
		self.Model.Parent = if on then self.home or self.Model.Parent else nil
	end
end

------------------------------------------------------------------------------------------------------------ the actor
-- A copy of the player's character. Its wings hang under the real character (locally) while a film runs, because WingMotion only
-- drives the wings it finds there; the real pair waits under another name.

local Actor = {}
Actor.__index = Actor
local STRAY = { TipTrail = true, TipTrailA = true, TipTrailB = true, TipSpark = true, TipGlow = true, TipGlowA = true, TipGlowB = true, TipFeather = true, WsTrail = true }

-- a head with FaceControls acts with every pose (0 .. 1); a painted face stays as it is. The copy is made in whatever moment the
-- real face was in, so without this he played a whole film in the middle of a blink
local AWE = { JawDrop = 0.5, LeftEyeUpperLidRaiser = 0.9, RightEyeUpperLidRaiser = 0.9, LeftOuterBrowRaiser = 1, RightOuterBrowRaiser = 1, LeftInnerBrowRaiser = 1, RightInnerBrowRaiser = 1 }
local JOY = { JawDrop = 0.35, LeftLipCornerPuller = 1, RightLipCornerPuller = 1, LeftCheekRaiser = 0.6, RightCheekRaiser = 0.6 }
local STRAIN = { LeftEyeClosed = 0.5, RightEyeClosed = 0.5, LeftBrowLowerer = 1, RightBrowLowerer = 1, LeftLipStretcher = 0.7, RightLipStretcher = 0.7 }
local MOOD = { gasp = AWE, awe = AWE, reachOut = AWE, reachUp = AWE, lookLeftWing = AWE, touchWing = JOY, lookOverShoulder = JOY, cheer = JOY, forgeOpen = JOY, heroRise = JOY, heroHips = JOY,
	startleJump = AWE, handsOnHead = AWE, mouthCovered = AWE, leanCurious = AWE, recoil = AWE, openArms = JOY, jumpForJoy = JOY, fistPull = JOY,
	shield = STRAIN, shieldFace = STRAIN, brace = STRAIN, belly = STRAIN, fallBrace = STRAIN, filmLand = STRAIN }

local function copyOf(char)
	local fixed, was = {}, char.Archivable
	for _, d in char:GetDescendants() do
		if not d.Archivable then
			d.Archivable = true
			table.insert(fixed, d)
		end
	end
	char.Archivable = true
	local c = char:Clone()
	char.Archivable = was
	for _, d in fixed do
		d.Archivable = false
	end
	return c
end

local function hold(parts) -- these stay out of sight; true when one was not
	local shown = false
	for _, p in parts do
		if p.LocalTransparencyModifier < 1 then
			p.LocalTransparencyModifier, shown = 1, true
		end
	end
	return shown
end

local function newActor(parent)
	local char = Players.LocalPlayer.Character
	local real = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not real or not hum then
		return nil
	end
	local c = copyOf(char)
	c.Name = "FilmHero"
	for _, d in c:GetDescendants() do
		if d:IsA("LuaSourceContainer") or d:IsA("Sound") or d:IsA("BillboardGui") or d:IsA("ForceField") or d:IsA("Highlight") or STRAY[d.Name] then
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanTouch, d.CanQuery, d.LocalTransparencyModifier = false, false, false, false, 0
		end
	end
	local root = c:FindFirstChild("HumanoidRootPart")
	root.Anchored = true
	local h = c:FindFirstChildOfClass("Humanoid")
	h.DisplayDistanceType, h.HealthDisplayType, h.BreakJointsOnDeath = Enum.HumanoidDisplayDistanceType.None, Enum.HumanoidHealthDisplayType.AlwaysOff, false
	h.EvaluateStateMachine = false -- nothing may move it but the film
	local me = setmetatable({ Model = c, Root = root, Char = char, StandY = (if hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2) + real.Size.Y / 2,
		Feet = CFrame.identity, Track = nil, Grounded = true, Flying = false, Look = nil, Breath = 1, Extra = nil, key = 0, at = 0, blend = 0.2, moved = Vector3.zero, left = Vector3.zero, add = {}, lookY = 0, lookP = 0, joints = {}, feathers = {}, mirror = {}, gone = {}, again = 0, T = 0 }, Actor)
	me.Torso = c:FindFirstChild("UpperTorso") or c:FindFirstChild("Torso") or root
	me.Head = c:FindFirstChild("Head") or root
	me.Hand = c:FindFirstChild("RightHand") or c:FindFirstChild("Right Arm") or root
	me.mask, me.look = me.Head:FindFirstChildOfClass("FaceControls"), {}
	for _, mood in { AWE, JOY, STRAIN } do
		for k in mood do
			me.look[k] = 1 -- the first step writes them all
		end
	end
	c.Parent = parent
	me.rig = BodyPose.Bind(c)
	me.cur = table.clone(BodyPose.Get("stand", me.rig))
	me.from, me.goal = table.clone(me.cur), me.cur
	local wings = c:FindFirstChild(WINGS)
	local held = char:FindFirstChild(WINGS)
	if held then
		held.Name = HELD
		me.held = held
	end
	if wings then
		me:PutOn(wings)
	end
	me.late = char.DescendantAdded:Connect(function(d) -- a bought pair comes when the film has begun (HubServer.BuyWing): it waits like the old one did
		if d.Name == WINGS and d.Parent == char and d ~= me.Wings then
			d.Name = HELD
			me.held = d
			me:Vanish(d)
		elseif me.held and d:IsDescendantOf(me.held) then -- it comes over the network piece by piece
			me:Vanish(d)
		end
	end)
	-- the game's camera script shows every part of a character again once something joins it, and the copy's wings do: held here after it
	RunService:BindToRenderStep("ConstellationFilmHide", Enum.RenderPriority.Camera.Value + 2, function()
		local shown = hold(me.gone)
		if me.wingsOn == false then
			shown = hold(me.feathers) or shown
		end
		me.again += if shown then 1 else 0
	end)
	local trunk = {} -- the engine makes the trunk of anything with a Humanoid solid: at his own place the copy shoved the real one two studs away
	for _, n in { "Head", "Torso", "UpperTorso", "LowerTorso", "HumanoidRootPart" } do
		local d = c:FindFirstChild(n)
		if d then
			table.insert(trunk, d)
		end
	end
	-- the pose goes in after the Animator, every simulation step
	me.conn = RunService.PreSimulation:Connect(function()
		for _, d in trunk do
			if d.CanCollide then
				d.CanCollide = false
			end
		end
		if me.rig then
			BodyPose.Apply(me.rig, me.cur, 1, me.add)
			if me.Grounded and not me.Flying then
				BodyPose.Ground(me.rig)
			end
		end
		for own, other in me.mirror do
			own.Transform = other.Transform
		end
	end)
	return me
end

-- a pair of wings, jointed to the copy's back already, becomes the one it wears
function Actor:PutOn(wings)
	local old = self.Wings
	self.Wings, self.joints, self.feathers, self.bent = wings, {}, {}, nil
	for _, d in wings:GetDescendants() do
		if d:IsA("BasePart") then
			table.insert(self.feathers, d)
		elseif d:IsA("Motor6D") and d.Name == "Seg" and d.Part1 then
			local side = d.Part1:GetAttribute("Side")
			side = if typeof(side) == "number" then side else (if d.C0.Position.X >= 0 then 1 else -1)
			table.insert(self.joints, { m = d, c0 = d.C0, outer = d.Part1:GetAttribute("Seg") == "Outer", side = side, left = self.Root.CFrame:PointToObjectSpace(d.Part1.Position).X < 0 })
		end
	end
	if old then
		old:Destroy()
	end
	if self.wingsOn ~= nil then
		local on = self.wingsOn
		self.wingsOn = nil
		self:ShowWings(on)
	end
	wings.Parent = self.Char
end

-- he puts on the pair of this tier. His copy came wearing the old one, so it is built here and jointed as HubServer.AttachWing does it
function Actor:Wear(tier)
	local new = PVC.BuildWingModel(tier)
	local root = new.PrimaryPart or new:FindFirstChild("Root")
	if not root or (self.Wings and self.Wings:GetAttribute("Tier") == tier) then
		new:Destroy()
		return
	end
	local scale = if self.held and self.held:IsA("Model") then math.clamp(self.held:GetScale(), 0.8, 1.6) else 1
	new:ScaleTo(new:GetScale() * scale)
	new.Name, new.PrimaryPart = WINGS, root
	new:SetAttribute("Tier", tier)
	local function weld(a, b)
		local w = Instance.new("WeldConstraint")
		w.Part0, w.Part1, w.Parent = a, b, b
	end
	local parts, by = {}, {}
	local move = self.Torso.CFrame * (new:GetAttribute("AttachCFrame") or CFrame.new(0, 0.35, 0.55)) * root.CFrame:Inverse()
	for _, d in new:GetDescendants() do
		if d:IsA("BasePart") then
			ghost(d).CFrame = move * d.CFrame
			table.insert(parts, d)
			by[d.Name] = d
		end
	end
	for _, d in parts do
		local kind, pivot, up = d:GetAttribute("Kind"), d:GetAttribute("Pivot"), by[d:GetAttribute("JointParent") or ""]
		if kind == "segment" and typeof(pivot) == "Vector3" then
			local m, at = Instance.new("Motor6D"), root.CFrame * CFrame.new(pivot * scale)
			m.Name, m.Part0, m.Part1 = "Seg", up or root, d
			m.C0, m.C1, m.Parent = m.Part0.CFrame:ToObjectSpace(at), d.CFrame:ToObjectSpace(at), d
		elseif typeof(d:GetAttribute("Spin")) == "number" then
			local m, axis = Instance.new("Motor6D"), d:GetAttribute("SpinAxis")
			local at = if typeof(axis) == "Vector3" and typeof(pivot) == "Vector3" then root.CFrame * CFrame.lookAlong(pivot * scale, -axis) else d.CFrame
			m.Name, m.Part0, m.Part1 = "Spin", up or root, d
			m.C0, m.C1, m.Parent = m.Part0.CFrame:ToObjectSpace(at), d.CFrame:ToObjectSpace(at), d
		elseif d ~= root then
			weld(if kind == "glow" and up then up else root, d)
		end
	end
	weld(self.Torso, root)
	for _, d in parts do
		d.Anchored, d.Massless = false, true
	end
	self:PutOn(new)
end

-- on the way home WingMotion has the game's own pair again, still out of sight, and the copy's pair does what that one does: the
-- two change places at the end without a jump
function Actor:Mirror()
	local held, by = self.held, {}
	for _, d in if held and held.Parent and self.Wings then held:GetDescendants() else {} do
		if d:IsA("Motor6D") and d.Part1 then
			by[d.Part1.Name] = d
		end
	end
	for _, j in self.joints do
		if not by[j.m.Part1.Name] then -- another pair (a check that plays the film alone)
			return
		end
	end
	if self.Wings and held and WingRig.Is(self.Wings) and WingRig.Is(held) then -- the bones of a folding pair do what the real one's do
		for _, b in self.Wings:GetDescendants() do
			local other = if b:IsA("Bone") then held:FindFirstChild(b.Name, true) else nil
			if other then
				self.mirror[b] = other
			end
		end
	end
	if next(by) then
		self.Wings.Name, held.Name = HELD, WINGS
		for _, j in self.joints do
			self.mirror[j.m] = by[j.m.Part1.Name]
		end
	end
end

-- flying: the body at pos leans into dir (lean degrees from upright, 55 as in the corridor) and rolls into a turn
function Actor:FlyAt(pos, dir, roll, lean)
	local up = if math.abs(dir.Y) > 0.97 then self.Root.CFrame.LookVector * math.sign(dir.Y) else UP
	self.Feet = CFrame.lookAlong(pos, dir, up) * CFrame.Angles(0, 0, roll or 0) * CFrame.Angles(-math.rad(lean or 55), 0, 0) * CFrame.new(0, -self.StandY, 0)
end

-- its wings: the WingMotion mode ("idle", "fly", "flare", "hover", "lie", "charge"), and one hard downstroke now
function Actor:Mode(mode) -- in a film about new wings they are to be seen: he stands with them open, not tucked as in the hub
	State.CineWings = if mode == "idle" and self.Shows then "show" else mode
end
function Actor:Flap(amp)
	State.TrainFlapAt, State.TrainAmp, State.CineWings = os.clock(), amp or 1, "train"
end

function Actor:ShowWings(on)
	if self.Wings and self.wingsOn ~= on then
		self.wingsOn = on
		for _, d in self.feathers do
			d.LocalTransparencyModifier = if on then 0 else 1
		end
	end
end

-- a part of the real character, or all parts under it, out of sight until the film is over; the copy's wings hang under it too
function Actor:Vanish(from)
	local function gone(d)
		if (d:IsA("BasePart") or d:IsA("Decal")) and d.LocalTransparencyModifier < 1 and not (self.Wings and d:IsDescendantOf(self.Wings)) then
			d.LocalTransparencyModifier = 1
			table.insert(self.gone, d)
		end
	end
	gone(from)
	for _, d in from:GetDescendants() do
		gone(d)
	end
end
function Actor:Appear()
	for _, d in self.gone do
		d.LocalTransparencyModifier = 0
	end
	table.clear(self.gone)
end

-- an extra bend on top of WingMotion, degrees { inner flap, inner sweep, outer flap, outer sweep } a side (nil = none).
-- WingMotion writes the joints' Transform, this turns their C0, so the two add up
function Actor:Bend(l, r)
	if not l and not r and not self.bent then
		return
	end
	self.bent = l ~= nil or r ~= nil
	if self.Wings and WingRig.Is(self.Wings) then -- a folding pair: WingMotion hands it to the driver
		State.WingBend = if self.bent then { Left = if l then WingRig.Bend(l[1], l[2], l[3], l[4]) else nil, Right = if r then WingRig.Bend(r[1], r[2], r[3], r[4]) else nil } else nil
		return
	end
	for _, j in self.joints do
		local b = if j.left then l else r
		if b then
			local f, s = b[if j.outer then 3 else 1], b[if j.outer then 4 else 2]
			j.m.C0 = j.c0 * CFrame.Angles(0, -j.side * math.rad(s), 0) * CFrame.Angles(0, 0, j.side * math.rad(f))
		else
			j.m.C0 = j.c0
		end
	end
end

-- the wing tip on one side, for a card beside it
function Actor:Tip(left)
	local best, far = nil, -1
	for _, j in self.joints do
		if j.outer and j.left == left and j.m.Part1 then
			local d = (j.m.Part1.Position - self.Root.Position).Magnitude
			if d > far then
				best, far = j.m.Part1, d
			end
		end
	end
	local s = if left then -1 else 1
	return if best then best.Position + self.Root.CFrame.RightVector * (1.4 * s) + UP * 0.8 else self.Root.CFrame * Vector3.new(3.2 * s, 2, 0.6)
end

-- What a mirror shows of him: water he stands by, a sheet of ice, a pane of glass. A second body and a second pair of wings that
-- Step(at, normal) puts every frame where a flat mirror through `at` shows them (world space; call it in the film's Late); no
-- normal = out of sight. Over or before it goes the water or the glass itself, see-through. turn = degrees he is turned about his
-- own upright axis in this mirror: a pane can show him from the side or from behind while he stands still.
-- wings (optional) = a Rig of Sets.Wings to show instead of the pair he wears: a mirror that knows more than he does
local Twin = {}
Twin.__index = Twin
function Actor:Twin(parent)
	local own = {}
	for _, d in self.Model:GetDescendants() do
		if d:IsA("BasePart") then
			table.insert(own, d)
			d:SetAttribute("Twin", #own)
		end
	end
	local c = copyOf(self.Model)
	c.Name = "FilmTwin"
	local t = setmetatable({ Model = c, me = self, body = {}, wings = {}, list = {}, cfs = {} }, Twin)
	for _, d in c:GetDescendants() do
		if d:IsA("BasePart") then
			table.insert(t.body, { p = d, of = own[d:GetAttribute("Twin")] })
		end
	end
	for _, d in c:GetDescendants() do
		if d:IsA("JointInstance") or d:IsA("WeldConstraint") or d:IsA("Constraint") or d:IsA("Animator") then
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanTouch, d.CanQuery, d.CastShadow = true, false, false, false, false
		end
	end
	local h = c:FindFirstChildOfClass("Humanoid")
	if h then
		h.EvaluateStateMachine, h.RequiresNeck = false, false
	end
	t.home = parent
	return t
end

-- the pair he wears now, or another one
function Twin:Wear(from)
	for _, e in self.wings do
		e.p:Destroy()
	end
	self.wings, self.worn = {}, from
	local by = {}
	for _, d in from:GetDescendants() do
		if d:IsA("BasePart") then
			by[d.Name] = d
		end
	end
	for name, d in by do
		local a, side, rest = name:match("^(%a-%l)([LR])(%u?.*)$") -- a mirror's left wing has the shape of the right one
		local other = side and by[a .. (if side == "L" then "R" else "L") .. rest] or d
		local p = other:Clone()
		for _, k in p:GetChildren() do
			if not k:IsA("SurfaceAppearance") then
				k:Destroy()
			end
		end
		ghost(p)
		p.LocalTransparencyModifier = 0
		p.Parent = self.Model
		-- shortcut: a mirrored folding wing shows the pose of the wing whose shape it has; give it the other one's when he moves only one
		table.insert(self.wings, { p = p, of = d, pose = if WingRig.Is(from) then other else nil })
	end
end

function Twin:Step(at, normal, turn, wings)
	if not normal then
		self.Model.Parent = nil
		return
	end
	local me = self.me
	local from = if wings then wings.Model else me.Wings
	if from and from ~= self.worn then
		self:Wear(from)
	end
	local n = normal.Unit
	local pivot = me.Root.CFrame
	local spin = if turn and turn ~= 0 then pivot * CFrame.Angles(0, math.rad(turn), 0) * pivot:Inverse() else nil
	local list, cfs = self.list, self.cfs
	table.clear(list)
	table.clear(cfs)
	local function put(e, seen)
		local cf = if spin then spin * e.of.CFrame else e.of.CFrame
		local function flip(v)
			return v - n * (2 * v:Dot(n))
		end
		local p = cf.Position
		table.insert(list, e.p)
		table.insert(cfs, CFrame.fromMatrix(p - n * (2 * (p - at):Dot(n)), -flip(cf.RightVector), flip(cf.UpVector), flip(-cf.LookVector)))
		if e.p.Size ~= e.of.Size then
			e.p.Size = e.of.Size
		end
		e.p.LocalTransparencyModifier = if seen then 0 else 1
	end
	for _, e in self.body do
		put(e, true)
	end
	for _, e in self.wings do
		put(e, wings ~= nil or me.wingsOn ~= false)
		if e.pose then
			WingRig.Copy(e.p, e.pose)
		end
	end
	if self.Model.Parent == nil then -- first to its place, then into the world: at the real one's it shoved him aside
		for i, p in list do
			p.CFrame = cfs[i]
		end
		self.Model.Parent = self.home
	end
	workspace:BulkMoveTo(list, cfs, Enum.BulkMoveMode.FireCFrameChanged)
end

function Twin:Destroy()
	self.Model:Destroy()
end

-- once a frame: Track = { { T, pose, blend seconds }, ... } picks the pose, or one of BodyPose's reactions, which goes on by itself
-- until the next; Look = a world point the head follows; Extra = a table of angles on top (radians); Flying = the body rides the
-- wing beat
function Actor:Step(dt, T)
	self.T = T
	local n = 0
	for i, k in self.Track or {} do
		if T >= k[1] then
			n = i
		end
	end
	if n ~= self.key and n > 0 then
		local k = self.Track[n]
		self.key = n
		self.from, self.goal, self.at, self.blend = table.clone(self.cur), BodyPose.Get(k[2], self.rig), k[1], math.max(k[3] or 0.25, 0.01)
		self.act, self.left = if BodyPose.REACTIONS[k[2]] then k[2] else nil, self.moved
	end
	if self.mask then
		local mood, blink = MOOD[(self.Track or {})[n] and self.Track[n][2]] or {}, T % 3.3 < 0.12
		for k, v in self.look do
			local want = if blink and (k == "LeftEyeClosed" or k == "RightEyeClosed") then 1 else mood[k] or 0
			if math.abs(want - v) > 0.004 then
				v = if math.abs(want - v) < 0.03 then want else v + (want - v) * math.min(1, dt * 16)
				self.look[k], self.mask[k] = v, v
			end
		end
	end
	self.moved = self.left * (1 - smooth((T - self.at) / 0.25)) -- where the last reaction had stepped or hopped to
	if self.act then
		self.moved += BodyPose.React(self.act, math.max(T - self.at, 0), self.from, self.cur)
	else
		BodyPose.Mix(self.from, self.goal, smooth((T - self.at) / self.blend), self.cur)
	end
	self.Root.CFrame = self.Feet * CFrame.new(0, self.StandY, 0)
	local add = self.add
	table.clear(add)
	if self.Flying then
		local f, w, amp = WingMotion.BeatOf(Players.LocalPlayer)
		BodyPose.FlightAdd(add, T, self.Roll or 0, 0, 0, f, w, amp, self.Root.CFrame:VectorToObjectSpace(UP), false)
	else -- he breathes: the chest and the arms rise and fall
		local b = math.sin(T * 2.4) * self.Breath
		add.Waist = Vector3.new(0.02 * b, 0, 0)
		add.LArm, add.RArm = Vector3.new(0, 0, -0.03 * b), Vector3.new(0, 0, 0.03 * b)
	end
	add.RootMove = (add.RootMove or Vector3.zero) + self.moved
	local wantY, wantP = 0, 0
	if self.Look then
		local d = (self.Root.CFrame * CFrame.new(0, 1.5, 0)):PointToObjectSpace(self.Look)
		wantY, wantP = math.clamp(math.atan2(-d.X, -d.Z), -1.25, 1.25), math.clamp(math.atan2(d.Y, math.sqrt(d.X * d.X + d.Z * d.Z)), -0.7, 0.95)
	end
	local a = 1 - math.exp(-dt * 8)
	self.lookY += (wantY - self.lookY) * a
	self.lookP += (wantP - self.lookP) * a
	add.Neck = (add.Neck or Vector3.zero) + Vector3.new(self.lookP * 0.7, self.lookY * 0.72, 0)
	add.Waist = (add.Waist or Vector3.zero) + Vector3.new(self.lookP * 0.3, self.lookY * 0.28, 0)
	for k, v in self.Extra or {} do
		add[k] = (add[k] or Vector3.zero) + v
	end
end

function Actor:Gone()
	self.conn:Disconnect()
	self.late:Disconnect()
	RunService:UnbindFromRenderStep("ConstellationFilmHide")
	self.rig = nil
	State.CineWings, State.TrainFlapAt, State.TrainAmp, State.WingBend = nil, nil, nil, nil
	if self.Wings then
		self.Wings:Destroy()
	end
	if self.held and self.held.Parent then
		self.held.Name = WINGS
	end
	self:Appear()
	self.Model:Destroy()
end

------------------------------------------------------------------------------------------------------------ sky and light

local filmSky, skyTurn = nil, 0
local look = nil -- what the film changed, to put back

local function setSky(n, turn)
	if not filmSky then
		filmSky = Instance.new("Sky")
		filmSky.Name, filmSky.CelestialBodiesShown = "FilmSky", false
	end
	local ids = SKIES[n] or SKIES[1]
	for i, f in FACES do
		filmSky["Skybox" .. f] = "rbxassetid://" .. ids[i]
	end
	skyTurn = turn or 0
	filmSky.SkyboxOrientation = Vector3.new(0, skyTurn, 0)
end

-- the air of section n as the game has it, for a film that plays in its world: Light (Look.Light; `with` = values to put in place of the section's),
-- Haze (the clouds on its horizon), Grade (for the first shot)
function Sets.Section(n, with)
	local zone = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig")).List[n]
	local sky = require(Flight:WaitForChild("EventSky")).SECTIONS[n]
	local light = table.clone(zone.Lighting)
	light.ClockTime, light.ExposureCompensation = sky.Clock, 0
	for k, v in with or {} do
		light[k] = v
	end
	return { Light = light, Haze = zone.Colors.Fog, Grade = { Tint = sky.Look.TintColor, Brightness = sky.Look.Brightness, Contrast = sky.Look.Contrast, Saturation = sky.Look.Saturation, In = 0.05 } }
end

-- the set's sky, light and horizon clouds; again during a film for a change on a beat
function Sets.Look(o, seconds)
	if not look then
		local tint = Lighting:FindFirstChild("EventTint")
		look = { snap = LightingFx.Capture(), sky = Lighting:FindFirstChildOfClass("Sky"), tint = tint and tint.Enabled and tint or nil, clouds = {} }
		look.held = LightingFx.SuspendClockHold(true, 0) -- (in the middle of a reveal the clock is the reveal's already)
		if look.tint then
			look.tint.Enabled = false
		end
		local f = workspace:FindFirstChild("SkyMotion")
		for _, p in if f then f:GetChildren() else {} do
			if p.Name == "SkyCloud" then
				look.clouds[p] = p.Color
			end
		end
	end
	if o.Sky then
		if look.sky then
			look.sky.Parent = nil -- EventSky keeps writing to it, so whatever it shows meanwhile is right when it comes back
		end
		setSky(o.Sky, o.Turn)
		filmSky.Parent = Lighting
	end
	if o.Light then
		LightingFx.TweenTo(o.Light, seconds or 0)
	end
	if o.Haze then
		for p in look.clouds do
			p.Color = o.Haze
		end
	end
end

local function hubLook()
	if not look then
		return
	end
	if filmSky then
		filmSky.Parent = nil
	end
	if look.sky then
		look.sky.Parent = Lighting
	end
	if look.tint then
		look.tint.Enabled = true
	end
	for p, c in look.clouds do
		p.Color = c
	end
	LightingFx.Restore(look.snap, 0)
	if not look.held then
		LightingFx.SuspendClockHold(false, 0)
	end
	look = nil
end
Sets.HubLook, Sets.Pictures = hubLook, pictures -- Flight/WindTunnel (2026-12-22) borrows a sky and its light the same way

------------------------------------------------------------------------------------------------------------ the doors
-- Between the hub and a set there is always a cloud: he leaps up into it, and dives out of it onto the spot he left. The block
-- clouds of UI/CloudCover close over the picture for it, in the light of the place they open onto.

local DOOR_IN, DOOR_OUT = 1.05, 1.0

local function doorIn(w, cam0, fov0, veil, cloud)
	local me, feet = w.Me, w.Home
	local high = not workspace:Raycast(feet.Position + UP * 7, UP * 90, w.Ray)
	local function y(T)
		return if high then 330 * Sets.Span(T, 0.4, DOOR_IN) ^ 1.7 else 0
	end
	me.Track = { { 0, "stand", 0.05 }, { 0.05, "crouchPad", 0.28 }, { 0.4, "flight", 0.16 } }
	me:Mode("charge")
	local at = function()
		return me.Feet.Position + UP * 3
	end
	local focus = (cam0.Position - at()).Magnitude
	-- the lens comes in low on the side where the player had it, clear of the wings' tips: straight to his back it went through him
	local p = feet:PointToObjectSpace(cam0.Position)
	local a0, r0, r1 = math.atan2(p.X, p.Z), math.sqrt(p.X * p.X + p.Z * p.Z), 9.2
	local front = math.abs(a0) > math.pi / 2 -- 0 is his back
	local a1 = math.clamp(if front then math.pi - math.abs(a0) else math.abs(a0), 0.38, 0.87)
	a1 = (if front then math.pi - a1 else a1) * (if a0 < 0 then -1 else 1)
	local chest = feet.Position + UP * 3
	local hit = workspace:Raycast(chest, feet * Vector3.new(math.sin(a1) * r1, 1.4, math.cos(a1) * r1) - chest, w.Ray)
	r1 = if hit then math.max(4.5, (hit.Position - chest).Magnitude - 1) else r1
	local function round(u, rise)
		local a, r = a0 + (a1 - a0) * u, r0 + (r1 - r0) * u
		return feet * Vector3.new(math.sin(a) * r, p.Y + (1.4 - p.Y) * u + rise, math.cos(a) * r)
	end
	return {
		Length = DOOR_IN, Space = feet,
		Shots = { { At = 0, Ease = "InOut", Mm = { 12 / math.tan(math.rad(fov0) / 2), 22 },
			Cam = function()
				return round(smooth(w.Film.T / 0.42), 0)
			end, Look = { function()
				return cam0.Position + cam0.LookVector * focus
			end, function()
				return at() + UP * 2
			end } },
			{ At = 0.42, Blend = 0.2, Ease = "Linear", Mm = 20, Roll = { 0, 8 }, Cam = function()
				return round(1, if high then math.max(0, y(math.max(0, me.T - 0.09)) - 6) else 0)
			end, Look = function()
				return at() + UP * (if high then 14 else 1)
			end } },
		Cues = {
			{ At = 0.02, Sfx = "ClothRush" },
			{ At = 0.38, Sfx = "WhooshBig" },
			{ At = 0.4, Shake = { 0.5, 0.3 }, Do = function()
				me:Flap(1.4)
				w.FX.Dust({ At = feet * Vector3.new(0, 0.6, 0), N = 14, R = 1.5, Out = 24, S0 = 2, S1 = 6, Life = 0.9, Alpha = 0.35 })
				w.FX.Chunks({ At = feet.Position + UP, N = 10, Dir = UP, Spread = 1.2, Speed = 26, Size = { 0.3, 0.8 }, Life = 0.8, Colors = { WHITE, cloud } })
				-- the cloud he goes into: pieces above him on every side of his way, coming down as the camera goes up; none in it, none in each other
				for i = 1, if high then 9 else 4 do
					local a = i * (if high then 2.4 else math.pi / 2)
					w.FX.Puffs({ At = feet.Position + Vector3.new(math.sin(a) * 62, if high then 40 + 30 * i else 16, math.cos(a) * 62), N = 1, S0 = 0.45, S1 = 0.6, Life = 1.6, Color = cloud, Vel = UP * -30 })
				end
			end },
			{ At = 0.5, Do = function() -- the lens sees the clouds from below: in the hub's shade they looked like boulders
				local soft = Color3.fromRGB(206, 214, 234)
				Sets.Look({ Light = { Ambient = soft, OutdoorAmbient = soft } }, 0.12)
			end },
			{ At = 0.62, Do = function()
				me:Mode("fly")
			end },
		},
		Step = function(film)
			me.Feet = feet * CFrame.new(0, y(film.T), 0)
			me.Grounded = film.T < 0.4
			me.Look = at() + UP * 60 + feet.LookVector * 10
			veil((film.T - DOOR_IN + 0.54) / 0.5, cloud)
		end,
	}
end

local function doorOut(w, cam0, fov0, veil, cloud)
	local me, feet = w.Me, w.Home
	local land = 0.66
	local high = not workspace:Raycast(feet.Position + UP * 7, UP * 90, w.Ray)
	me.Flying, me.Grounded, me.Look, me.Extra, me.key = false, true, nil, nil, 0
	me.Track = { { 0, "brace", 0.01 }, { land - 0.12, "crouch", 0.12 }, { land + 0.12, "stand", 0.22 } }
	me:ShowWings(true)
	me:Bend(nil, nil)
	me:Mode("flare")
	me:Mirror()
	local focus = (cam0.Position - feet.Position).Magnitude
	local flat = Vector3.new(cam0.Position.X - feet.X, 0, cam0.Position.Z - feet.Z)
	flat = if flat.Magnitude > 0.1 then flat.Unit else Vector3.zAxis
	return {
		Length = DOOR_OUT, Space = CFrame.new(feet.Position),
		Shots = { { At = 0, Ease = "Out", Mm = { 20, 12 / math.tan(math.rad(fov0) / 2) },
			Cam = { if high then function()
				return feet.Position + flat * 20 + UP * 125
			end else function()
				return cam0.Position + flat * 6
			end, function()
				return cam0.Position
			end }, Look = { function()
				return me.Feet.Position
			end, function()
				return cam0.Position + cam0.LookVector * focus
			end } } },
		Cues = {
			{ At = 0, Sfx = "DiveWhoosh" }, { At = 0, Do = function()
				for i = 1, if high then 7 else 4 do
					local a = i * (if high then 2.4 else math.pi / 2)
					w.FX.Puffs({ At = feet.Position + Vector3.new(math.sin(a) * 62, if high then 44 + 22 * i else 16, math.cos(a) * 62), N = 1, S0 = 0.5, S1 = 0.6, Life = 0.9, Color = cloud, Vel = UP * 60 })
				end
			end },
			{ At = land, Sfx = "BodyThud" }, { At = land, Shake = { 0.45, 0.25 }, Do = function()
				w.FX.Dust({ At = feet * Vector3.new(0, 0.6, 0), N = 14, R = 1.5, Out = 20, S0 = 2, S1 = 5, Life = 0.9, Alpha = 0.35 })
				me:Mode("idle")
			end },
		},
		Step = function(film)
			local u = Sets.Span(film.T, 0, land)
			me.Feet = feet * CFrame.new(0, (if high then 150 else 5) * (1 - u) ^ 1.5, 0)
			veil(1 - film.T / 0.7)
		end,
	}
end

------------------------------------------------------------------------------------------------------------ one film

local built = {} -- slot -> { F, Folder, Set }

-- a set that is not needed again goes, with the bursts its film brought
local function drop(slot)
	local b = built[slot]
	if not b then
		return
	end
	built[slot] = nil
	for _, name in newBursts do
		bursts[name].part:Destroy()
		bursts[name] = nil
	end
	b.Folder:Destroy()
	for i = #emitters, 1, -1 do
		if not emitters[i].Parent then
			table.remove(emitters, i)
		end
	end
end

local function world(st, F, short)
	if not fxFolder then
		buildFx()
	end
	local space = CFrame.new(SLOTS[F.Slot])
	local w = { St = st, Data = st.data, Part = st.part, Short = short, Space = space, FX = FX, Color = WHITE }
	local b = built[F.Slot]
	if b and b.F ~= F then -- tools/film_lab.py has put a newer version of the film into the running game
		drop(F.Slot)
		b = nil
	end
	table.clear(newBursts)
	if not b then
		b = { F = F, Folder = Instance.new("Folder"), bands = {}, drift = {}, rest = {}, rate = {}, where = {} }
		b.Folder.Name = "Set" .. F.Slot
		built[F.Slot] = b
	end
	w.Folder = b.Folder
	function w.P(x, y, z)
		return space * Vector3.new(x, y, z)
	end
	local made = 0
	function w.Prop(name, cf, scale, parent)
		local m = (assets():FindFirstChild(name) or ReplicatedStorage.Assets.CorridorProps:FindFirstChild(name)):Clone() -- the sections' own walls, arches and rocks too
		if scale and scale ~= 1 then
			m:ScaleTo(scale)
		end
		-- models are built on one raster, so the faces of two that touch often lay in one plane and flickered (owner, 2027-01-01): each has its origin a hair aside,
		-- up to 0.08 studs, no two of eleven in a row alike in any direction; it keeps that wherever the film moves it
		made += 1
		local hair = 0.016 * math.clamp(2 * (scale or 1), 0.2, 1)
		local aside = CFrame.new(hair * (made * 2 % 11 - 5), hair * (made * 4 % 11 - 5), hair * (made * 7 % 11 - 5))
		if m.PrimaryPart then
			m.PrimaryPart.PivotOffset *= aside
		else
			m.WorldPivot *= aside
		end
		m:PivotTo(space * cf)
		m.Parent = parent or b.Folder
		return m
	end
	-- a piece of the films' block clouds (CutsceneArt.FilmCloud): cf = the middle of its box, scale a number or a Vector3
	function w.Cloud(name, cf, scale, color, parent)
		local p = cloudPart(name)
		p.Size, p.Color, p.CFrame = p.Size * (scale or 1), color or WHITE, space * cf
		p.Parent = parent or b.Folder
		return p
	end
	-- a sea of cloud, its heads up to `top`: n x n tiles (3 x 3), or `rows` rows of n, each 300 * k studs, round `mid`. They go on in each
	-- other, so all lie the same way round. k up to 6.8: no part is longer than 2048 studs
	function w.Sea(top, k, color, n, mid, rows)
		local out = {}
		n, mid = n or 3, mid or Vector3.zero
		rows = rows or n
		for i = 0, n * rows - 1 do
			out[i + 1] = w.Cloud("SeaFar", CFrame.new(mid + Vector3.new((i % n - (n - 1) / 2) * 300 * k, top - 29.8 * k, (i // n - (rows - 1) / 2) * 300 * k)), Vector3.new(k, 0.4 * k, k), color)
		end
		return out
	end
	function w.Light(range)
		local p = ghost(Instance.new("Part"))
		p.Name, p.Transparency, p.Size = "FilmLight", 1, Vector3.one
		p.Parent = b.Folder
		local l = Instance.new("PointLight")
		l.Range, l.Shadows, l.Brightness = range, false, 0
		l.Parent = p
		return l
	end
	-- a stream of fire that belongs to the set, a flat strip or one that turns to the lens: From, To (set space), Side (the way its
	-- width lies, nil = it turns to the lens), W0, W1, Speed (tiles a second), Tile (studs), Alpha, Tex. Its colour is the caller's
	function w.Flow(o)
		local way = (o.To - o.From).Unit
		local side = o.Side or (if math.abs(way.Y) > 0.9 then Vector3.xAxis else UP)
		side = (side - way * side:Dot(way)).Unit
		if not b.flows then
			b.flows = ghost(Instance.new("Part"))
			b.flows.Name, b.flows.Transparency, b.flows.Size, b.flows.CFrame, b.flows.Parent = "Flows", 1, Vector3.one, space, b.Folder
		end
		local beam = Instance.new("Beam")
		for i, at in { o.From, o.To } do
			local a = Instance.new("Attachment")
			a.CFrame = CFrame.fromMatrix(at, way, side)
			a.Parent = b.flows
			beam["Attachment" .. (i - 1)] = a
		end
		beam.Texture, beam.TextureMode, beam.TextureLength, beam.TextureSpeed = o.Tex or FIRE_STRIP, Enum.TextureMode.Wrap, o.Tile or 30, o.Speed or 0.5
		beam.Width0, beam.Width1, beam.FaceCamera, beam.Segments = o.W0, o.W1 or o.W0, o.Side == nil, 1
		beam.LightEmission, beam.LightInfluence, beam.Transparency = 1, 0, NumberSequence.new(o.Alpha or 0, o.Fade or o.Alpha or 0)
		beam.Parent = b.flows
		return beam
	end
	-- particles that belong to the set and rise from a box standing in it: cf (set space), size, spec as FXKit.emitter
	function w.Emitter(cf, size, spec)
		local p = ghost(Instance.new("Part"))
		p.Name, p.Transparency, p.Size, p.CFrame, p.Parent = "Emitter", 1, size, space * cf, b.Folder
		spec.shape, spec.style = Enum.ParticleEmitterShape.Box, Enum.ParticleEmitterShapeStyle.Volume
		spec.rate = (spec.rate or 10) * FXKit.DeviceScale
		local e = FXKit.emitter(p, spec)
		table.insert(emitters, e)
		return e
	end
	-- a band of painted air that stands round the set and is always on its way: a ring of eight curved beams, one picture each. They do
	-- not turn to the lens: each would by itself, and seen from below the ring broke at its joints. o: At (set space), R, H (how tall),
	-- Lean (a tilt), Cone (degrees it leans in over the middle, for one that is seen from below), Tex, Speed (studs a second), Glow (0
	-- painted, 1 light)
	function w.Band(o)
		local part = ghost(Instance.new("Part"))
		part.Name, part.Transparency, part.Size = "Band", 1, Vector3.one
		part.CFrame, part.Parent = space * CFrame.new(o.At) * (o.Lean or CFrame.identity), b.Folder
		local r = { beams = {}, speed = (o.Speed or 20) * ARCS / (2 * math.pi * o.R) }
		local ends = {}
		for i = 1, ARCS do
			ends[i] = Instance.new("Attachment")
			ends[i].CFrame = CFrame.Angles(0, 2 * math.pi * i / ARCS, 0) * CFrame.new(0, 0, o.R) * CFrame.Angles(-math.rad(o.Cone or 0), 0, 0)
			ends[i].Parent = part
		end
		for i = 1, ARCS do
			local beam = Instance.new("Beam")
			beam.Attachment0, beam.Attachment1, beam.Texture = ends[i], ends[i % ARCS + 1], o.Tex
			beam.TextureMode, beam.TextureLength, beam.Segments, beam.FaceCamera = Enum.TextureMode.Stretch, 1, 8, false
			beam.Width0, beam.Width1, beam.CurveSize0, beam.CurveSize1 = o.H, o.H, BEND * o.R, BEND * o.R
			beam.LightEmission, beam.LightInfluence, beam.Parent = o.Glow or 0, 0, part
			r.beams[i] = beam
		end
		-- its colour and how much of it shows, in twentieths; nothing is written while neither changes
		function r.Set(color, shows)
			local n = math.floor(math.clamp(shows, 0, 1) * 20 + 0.5)
			if n ~= r.shows or color ~= r.color then
				r.shows, r.color = n, color
				for _, beam in r.beams do
					beam.Enabled, beam.Transparency, beam.Color = n > 0, NumberSequence.new(1 - n / 20), ColorSequence.new(color)
				end
			end
		end
		table.insert(b.bands, r)
		return r
	end
	-- puts parts or models into the set or takes them out: what no shot can see is not drawn. Nothing is written while that stays the same
	function w.Show(list, on)
		if list.on ~= on then
			list.on = on
			for _, p in ipairs(list) do
				p.Parent = if on then b.Folder else nil
			end
		end
	end
	-- clouds that wander round the middle of the set, rate in degrees a second
	function w.Drift(parts, rate)
		for _, p in parts do
			table.insert(b.drift, p)
			table.insert(b.rest, space:ToObjectSpace(p.CFrame))
			table.insert(b.rate, math.rad(rate))
		end
	end
	function w.Wander(T)
		if #b.drift > 0 then
			for i, p in b.drift do
				b.where[i] = space * CFrame.Angles(0, b.rate[i] * T, 0) * b.rest[i]
			end
			workspace:BulkMoveTo(b.drift, b.where, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end
	function w.Sfx(key, opts)
		State.PlaySfx(key, opts)
	end
	function w.Shake(m, s)
		st.shake(m, s)
	end
	if not b.Set then
		b.Set = F.Build(w) or {}
	end
	for _, r in b.bands do
		for _, beam in r.beams do
			beam.TextureSpeed = r.speed
		end
	end
	w.Set = b.Set
	return w
end

function Sets.Run(st, F, short)
	PVC = st.pvc
	local char = Players.LocalPlayer.Character
	local cam = workspace.CurrentCamera
	local cam0, fov0 = cam.CFrame, cam.FieldOfView
	local clock = os.clock()
	local w = world(st, F, short)
	local built1 = os.clock() - clock
	fxFolder.Parent, w.Folder.Parent = workspace, workspace
	local me = newActor(w.Folder)
	if not me then
		w.Folder.Parent, fxFolder.Parent = nil, nil
		return "abort"
	end
	w.Me = me
	me.Shows = w.Data.Tier ~= nil
	local root = char.HumanoidRootPart
	local dir = Vector3.new(root.CFrame.LookVector.X, 0, root.CFrame.LookVector.Z)
	w.Home = CFrame.lookAlong(root.Position - UP * me.StandY, if dir.Magnitude > 0.05 then dir.Unit else -Vector3.zAxis)
	w.Ray = RaycastParams.new()
	w.Ray.FilterDescendantsInstances = { char, w.Folder, fxFolder }
	me.Feet = w.Home

	local flash, flashFull, flashColor = 0, 0, WHITE
	local within, goesOn = st.within == true, st.reveals == true or st.goesOn == true
	local onward = false -- the last cloud of a film that the pets' reveal follows (Cinematics) stays shut, and lies over the bars
	local function veil(a, color) -- the clouds of the doors under the film's black bars (no colour = the hub's daylight), and the short light of a hit
		CloudCover.Look(color, not onward)
		if short and a > 0 then -- a film he has seen: no clouds, a gust of wind
			CloudCover.Wind(true)
		end
		CloudCover.Set(a)
		st.cine.Cloud(0, WHITE, false, flash, flashColor)
	end
	function w.Flash(color, strength)
		if not FXKit.calm(State) then
			flashFull = math.min(strength or 0.25, 0.3)
			flash, flashColor = flashFull, color or WHITE
		end
	end
	local film, step, late, broken = nil, nil, nil, false
	local times, worst, sum, frames = {}, 0, 0, 0
	-- a film that brings a pet: its last picture stands until he has pressed one of the two buttons (st.Ask, Cinematics), and while the number of its card counts
	-- (w.Counting, from scene second w.Count on) no tap and no watchdog ends it: a skip lands at the count's start
	local asks, asked, asking, askAt = st.Ask ~= nil and not goesOn, false, false, math.huge
	local hitches, part = {}, "door" -- Studio only: "<part>@<scene second>:<ms>" of every frame over a tenth of a second
	local function frame(dt)
		film:Step(dt)
		dt *= film.Rate
		flash = math.max(0, flash - dt * flashFull * 4)
		local sdt = dt * film.Speed
		step(film, sdt)
		me:Step(sdt, film.T)
		if late then
			late(w, film)
		end
		stepFx(sdt, film.Speed * film.Rate)
		st.pvc.StepReveal(sdt)
	end
	RunService:BindToRenderStep("ConstellationFilm", Enum.RenderPriority.Camera.Value - 2, st.wrap("Cine", function(dt)
		if cam.CameraType ~= Enum.CameraType.Scriptable then -- a few frames after a window has closed it is Custom again: a phone's follow camera then ran along under the film and ended it looking elsewhere
			cam.CameraType = Enum.CameraType.Scriptable
		end
		if not film or broken then
			return
		end
		local ok, err = pcall(frame, dt)
		if not ok then
			broken = true
			warn("[Sets] " .. F.Slot .. " film stopped: " .. tostring(err))
		end
		sum, frames, worst = sum + dt, frames + 1, math.max(worst, dt)
		if IS_STUDIO and dt > 0.1 and #hitches < 24 then
			table.insert(hitches, string.format("%s@%.1f:%d", part, film.T, dt * 1000))
		end
	end))
	st.cam.SetMode("Cutscene")
	st.ui.FilmSpot(true) -- the speed lines of a hit stay between the bars
	-- one film (a door or the film itself) from its options until it is over; returns whether a tap cut it, and its real seconds
	local function play(o, onSkip)
		o.Sfx, o.Shake = w.Sfx, w.Shake
		step, late = o.Step, o.Late
		film = Film.new(o)
		w.Film, st.film = film, film
		local f = film
		st.cam.SetCutsceneShot({ Focus = Vector3.zero, Yaw = 0, Distance = 10, Height = 4, Drive = function()
			return f:View()
		end })
		local limit = os.clock() + f:Seconds() + 6
		local shot, t0, hold, tapped = 0, os.clock(), nil, false
		while f.T < f.Length and not broken do
			task.wait()
			if asking or w.Counting then
				hold, limit = hold and os.clock() + 2.4, os.clock() + 6
				st.stop = if st.stop == "skip" then nil else st.stop
			end
			local n = f:Shot()
			if n ~= shot then
				shot = n
				table.insert(times, os.clock() - t0)
			end
			if st.stop == "abort" then
				break
			elseif st.stop == "skip" then
				st.stop, tapped = nil, true
				if not (onSkip and hold and asks) then -- (else the buttons are on their way)
					if not onSkip or o.Cut or hold then
						w.Sfx("FilmEnd")
						break
					end
					hold = os.clock() + 2.4 -- the longest closing cloud (Hall) takes 2.2 s
					onSkip(f)
				end
			elseif hold and os.clock() > hold then
				break
			elseif os.clock() - f.Held > limit then
				warn("[Sets] watchdog ended the " .. F.Slot .. " film")
				st.stop = "abort"
			end
		end
		if broken then
			st.stop = "abort"
		end
		f:Stop()
		return tapped, os.clock() - t0
	end

	clock = os.clock()
	local ok, o = pcall(F.Film, w)
	local built2 = os.clock() - clock
	if not ok then
		warn("[Sets] " .. F.Slot .. " film did not build: " .. tostring(o))
		RunService:UnbindFromRenderStep("ConstellationFilm")
		pcall(F.Clean, w)
		st.ui.FilmSpot(false)
		me:Gone()
		w.Folder.Parent, fxFolder.Parent = nil, nil
		return "abort"
	end
	local L = o.Look
	local cloud, length = L.Cloud or WHITE, o.Length
	-- a new copy is white for a frame or two, until its clothes are put together: it waits before the lens but under the hub's
	-- floor, and the real one stands in
	me.Root.CFrame = CFrame.new(cam0.Position + cam0.LookVector * math.min(400, (math.max(0, cam0.Y - w.Home.Y) + 16) / math.max(0.12, -cam0.LookVector.Y)))
	local given = false
	local function back(how) -- everything, whatever happened
		if given then
			return
		end
		given = true
		RunService:UnbindFromRenderStep("ConstellationFilm")
		if how ~= "abort" then
			cam.CFrame = cam0 -- the game's camera goes on looking where this one looks, and a still view of Reduced Motion may end high above him
		end
		if not w.cleaned then
			pcall(F.Clean, w)
		end
		clearFx()
		hubLook()
		st.cine.Cloud(0, WHITE, false, 0, WHITE)
		CloudCover.Look()
		CloudCover.Wind(false)
		if CloudCover.Covered() and not (goesOn and how ~= "abort") then -- a film that was cut off behind its cloud
			task.spawn(CloudCover.Open, 0.7)
		end
		st.ui.FilmSpot(false)
		me:Gone()
		w.Folder.Parent, fxFolder.Parent = nil, nil
		if F.Once then
			drop(F.Slot)
		end
	end
	st.own(function() -- also of a film that broke on its way
		back("abort")
		me:Appear()
	end)
	local since, stood = os.clock(), 0
	repeat -- what a film puts on him took a phone up to a quarter of a second until it was drawn; the window he came from hides that
		if F.Stand then
			F.Stand(w, char)
		end
		task.wait()
		stood += 1
	until stood >= 3 and (not F.Stand or os.clock() - since > 0.35)
	st.shut()
	me:Vanish(char)
	st.mark("door")
	local dressed = false
	task.spawn(function() -- while he is on the way: pictures that nothing shows between two films have left the memory again
		local list = pictures(L.Sky)
		table.move(L.Load or {}, 1, #(L.Load or {}), #list + 1, list)
		if F.Once then -- its models were never drawn before
			for _, d in w.Folder:GetDescendants() do
				if d:IsA("MeshPart") then
					table.insert(list, d)
				end
			end
		end
		FXKit.load(list)
		dressed = true
	end)
	local skipped, seconds, waited, late = false, 0, 0, false
	if not within then
		local door = doorIn(w, cam0, fov0, veil, cloud)
		door.Late = F.Door
		local signs, leave = {}, door.Step -- the hub's names and prices stay out of the picture; WorldBillboards turns its own on again twice a second
		for _, d in workspace:QueryDescendants("BillboardGui") do
			if d.Name == "Sign" and d.Enabled then
				table.insert(signs, d)
			end
		end
		function door.Step(f)
			leave(f)
			for _, g in signs do
				g.Enabled = false
			end
		end
		skipped = play(door)
		for _, g in signs do
			g.Enabled = true
		end
	end
	if st.stop ~= "abort" and not (skipped and o.Cut) then
		-- behind the cloud: the set's sky and light, the avatar at its first mark. The cloud stays shut until the pictures are there
		Sets.Look(L, 0)
		film, clock = nil, os.clock()
		repeat
			task.wait()
			waited = os.clock() - clock
		until st.stop == "abort" or st.stop and not F.Must or waited > (if F.Once then 2.5 else 0.7) or dressed and waited > 0.06
		late = F.Must == true and not dressed
	end
	if late then
		goesOn = true
	elseif st.stop ~= "abort" and not (skipped and o.Cut) then
		me.Track, me.key, me.Look, me.Grounded = o.Track, 0, nil, true
		askAt = length - 0.6
		o.Space, o.Late = w.Space, F.Late
		if o.Start then
			o.Start()
		end
		function o.Step(f, dt)
			F.Step(w, f, dt)
			w.Wander(f.T)
			if asks and not asked and not w.Counting and f.T >= askAt then
				asked, asking = true, true
				task.spawn(function()
					local ok, err = pcall(st.Ask)
					asking = false
					if not ok then
						warn("[Sets] " .. F.Slot .. " buttons: " .. tostring(err))
					end
				end)
			end
			if asking or w.Counting then
				length = math.max(length, f.T + 0.55)
				f.Length = length
			end
			-- the painted sky turns too, slower than the clouds, and stands as it was staged in the last picture
			filmSky.SkyboxOrientation = Vector3.new(0, skyTurn - 0.5 * (length - f.T), 0)
			local out = (f.T - length + 0.52) / 0.5 -- the next cloud closes over the last half second
			onward = goesOn and out > 0
			veil(math.max(1 - f.Real / 0.8, out), if out > 0 then nil else cloud)
		end
		local function settle(f)
			w.Sfx("FilmEnd")
			f:Jump(w.Count or o.Settle)
			askAt = f.T + 0.3
		end
		if skipped then -- he tapped on the way up: the film opens on its end
			table.insert(o.Cues, { At = 0, Do = settle })
		elseif o.From then
			table.insert(o.Cues, { At = 0, Do = function(f)
				f:Jump(o.From)
			end })
		end
		table.clear(times)
		sum, frames, worst, part = 0, 0, 0, "film"
		st.mark("film")
		local tapped
		tapped, seconds = play(o, settle)
		skipped = skipped or tapped
	end
	if skipped and goesOn and not late and st.stop ~= "abort" and not (film and film.Length == length and film.T >= length) then -- cut off in the middle: the cloud comes over it
		film, onward = nil, true
		CloudCover.Look(cloud)
		CloudCover.Close(0.3)
	end
	if IS_STUDIO and frames > 0 then
		local at = {}
		for i, t in times do
			at[i] = string.format("%.2f", (times[i + 1] or seconds) - t)
		end
		local line = string.format("%s %s: %.1f s, %d shots [%s], frame %.1f ms, worst %.0f ms, built in %.0f + %.0f ms, pictures %.0f ms, hidden again %d, long frames {%s}", F.Slot, if short then "short" else "whole", seconds, #times, table.concat(at, " "),
			sum / frames * 1000, worst * 1000, built1 * 1000, built2 * 1000, waited * 1000, me.again, table.concat(hitches, " "))
		print("[Film] " .. line)
		Players.LocalPlayer:SetAttribute("QAFilm", line)
	end
	local how = if st.stop == "abort" then "abort" elseif late then "late" elseif skipped then "skip" else "end"
	if how ~= "abort" then
		st.cine.HideTitle()
		F.Clean(w)
		w.cleaned = true
		clearFx()
		veil(1)
		hubLook()
		st.mark("home")
		if not goesOn then
			play(doorOut(w, cam0, fov0, veil, cloud))
		end
		if st.stop == "abort" then
			how = "abort"
		end
	end
	back(how)
	return how
end

return Sets
