--!strict
-- RevealSet (2026-12-21, docs/FILM_PLAN.md film 2): the place every pet reveal happens in, out in the sky at the film's own
-- slot: a ruined temple garden on a high island (GARDEN below says what stands where), a ring and a roof of storm cloud round it; behind
-- them a cloud sea, peaks, islands with temples and waterfalls and banks of cloud, its rain, its sky and its light. While the storm is
-- closed light wanders through its seams and it turns. RevealFilm builds the plain once a film and hands it to the worlds (env.Plain,
-- Light, Sky, Prop, Veil). Pieces: tools/art/reveal_garden.py, which reveal_worlds.py (Stage) and reveal_sets.py (Shared; Storm;
-- Floors: the paving here, the tiers' own in HeroShots.Floor) put into packs; tools/reveal_worlds_install.py installs them
-- under ReplicatedStorage.Assets.RevealWorlds; a piece that is not installed is left out.
--   New(space, calm, phone) -> S     Space, Folder, Plain (see RevealFilm's header); it may stand ready long before its film
--   S.Take()                   the film begins: the game's sky, light tweens and sky motion are put aside until Destroy
--   S.Light(values, seconds)   LightingFx.TweenTo's names, and Haze, Glare, Bloom, Rays
--   S.Sky(name | ids, orientation?)    S.Preload(names)
--   S.Glow(color, k)           the storm wall lit from inside the ring, 0..1;  S.Strike(color, angle?, k?) lightning in the wall; a strong
--                              one (k from 0.6) lights the wet stones too
--   S.Sweep()                  the small stones are gone
--   S.Pebbles(k)               a knock runs through the ground: the small stones hop k studs
--   S.Open(u, color?)          the storm parts to the horizon and is gone at 1 (from film time, so a skip lands right)
--   S.Shafts(k)                the soft beams of the day behind the plain, 0..1 (1 unless told: something great stands behind them)
--   S.Paint(group, color, k)   a group of the plain takes on another colour (Columns = all of the temple's stone, its floor with it)
--   S.Room(radius)             how far the grown pet reaches: the stones the crater threw up sink out of a big one's way
--   Plain.Free(x, z, r)        nothing of the garden, nor a big pet, stands within r studs of that spot
--   S.Wave(color, k, speed?)   a ring of light runs out over the plain: rocks and columns light up as it passes them
--   S.Prop(name, cf, scale, parent) -> Model?
--   S.Step(dt, cam)            once a frame; cam = the camera's world CFrame, which the rain follows
--   S.Destroy()
local ContentProvider = game:GetService("ContentProvider")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Client = (script.Parent :: Instance).Parent :: Instance
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit") :: ModuleScript) :: any
local LightingFx = require(Client:WaitForChild("Flight"):WaitForChild("LightingFx") :: ModuleScript) :: any
local RevealBolt = require((script.Parent :: Instance):WaitForChild("RevealBolt") :: ModuleScript) :: any

local M = {}

local V = Vector3.new
local RGB = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local T = FXKit.T

-- the skies a film can call by name, in the order Bk Dn Ft Lf Rt Up. All paint their hero toward the horizon side (-Z).
-- Morning, Crimson, Lagoon and Leaf: assets/sky_reveal/uploads.json; the others are the section and event skies (Flight/EventSky)
local SKIES: { [string]: { string } } = {
	Storm = { "76519367656828", "122401322526615", "78103545226863", "87901393993714", "133084166286673", "81009579959682" },
	Day = { "136263787290146", "104023365081810", "71216461098380", "127329326797169", "71449018602188", "130569712844600" },
	Morning = { "81802215107831", "117867123203871", "107350077360057", "98993198419946", "126471711677599", "139026259942827" },
	Gold = { "124466990131462", "109795172041738", "128011750037912", "105912992470724", "89453489092793", "131175105331759" },
	Orbit = { "139715925414616", "123945138277297", "94022188178205", "93804296172355", "108877999143311", "72642735739392" },
	Nebula = { "108729495086346", "135662973678469", "70817470537503", "98978660238568", "95172885940524", "125877135014798" },
	Thunder = { "87960461994465", "108934467482555", "78593844977199", "138752133105746", "77962300202025", "110497976601912" },
	Olympus = { "109273084674546", "112400740874631", "73481475283938", "135139397846543", "127955051636091", "137040585796167" },
	Crimson = { "120433504443565", "123931718765364", "71713346046559", "131901570105022", "94857943272720", "114054856699973" },
	Lagoon = { "91464367040371", "76281789186321", "118027143398198", "122652479733384", "132471700903364", "89980089505938" },
	Leaf = { "104343561373275", "76552072323099", "131673228957276", "94093200681121", "78273057448353", "73151092842857" },
	-- the skies of the other sections, for the films that stand where the player has flown (RevealWorlds/Takes)
	Candy = { "108243489231832", "79369626158513", "91303870356175", "96720535515744", "105057014508007", "131772711083483" },
	Moon = { "70702829844126", "83465928597667", "94843145047439", "93097677591902", "98175553013145", "88414355294124" },
	Mars = { "119469557035675", "87224906901737", "121562046441659", "88338944833451", "81826652795492", "114342518050261" },
	Rings = { "103634307664325", "75091868671987", "109392935009269", "75795667178420", "126684961869938", "113091089945367" },
	Neon = { "77330512796875", "77703455500315", "115991343462216", "111878681723615", "106897089845620", "122128179513850" },
	Rim = { "105236091738192", "79540351398457", "93210507481931", "137750507610213", "119343909019257", "120712970254461" },
	Pantheon = { "106371105781476", "111366352914967", "125863215081117", "79400512279377", "121793854184569", "117256632217115" },
	Sands = { "114132612666699", "114734785722085", "82041364659512", "137164213855313", "111958612919502", "130166485083095" },
	Boughs = { "111204155310836", "103127843898011", "132048960555045", "100829691904906", "137251354368758", "114088401604451" },
	Starsea = { "135424141163895", "134778468410291", "88459012350545", "97581562030845", "135107462044848", "91027549840416" },
	First = { "120439198623932", "93232976416876", "116148785296599", "134586212348053", "133439132261740", "131135485142949" },
}

local STONE = RGB(150, 158, 178) -- the wet rock in the storm (multiplies the piece's own colours)
local MARBLE = RGB(224, 230, 246) -- the temple's stones: lighter than the ground they lie on, so the ruin reads in the dark
local TURF = RGB(122, 132, 154)
local LEAF = RGB(104, 126, 160) -- the bushes: they are green themselves, and at night they must not glow
local WET = 0.12 -- how much of the storm's sky lies on the wet floor
local STORM = RGB(226, 230, 248) -- the storm's clouds: their light and shade are painted on the pieces, the plain's own light is too dim to model them
local FLICKER = RGB(196, 182, 255) -- the lightning that crawls over them while nothing happens
M.STONE, M.MARBLE, M.STORM = STONE, MARBLE, STORM

-- the ruined temple garden (owner, 2026-12-23: "The background / setting model for the pet reveal section needs some work, make sure its
-- fully refined aswell."): group, pack, piece, x, z, turn, scale, y, lean (the last two may be left out). A piece's front is its +Z side,
-- the one the lens comes from. The laid floor reaches 31 studs out; its paths lead to the gate, to the right, the left and the front.
-- What stands behind the pet (z < 0) is in Columns: a world that opens the view (RareWorldKit.OpenView) puts it away.
-- qa/reveal/preview.py reads these rows
local GARDEN: { { any } } = {
	{ "Columns", "Shared", "Gate", -8.5, -42, 11.5, 1 }, -- it frames the pet in the last pictures
	{ "Columns", "Shared", "Statue", 34, -49, -34, 1 }, -- she looks over the pool at the pet
	{ "Floor", "Shared", "Basin", 25, -36, -30, 1 },
	{ "Columns", "Shared", "Wall", -47, -30, 35, 1 },
	{ "Columns", "Shared", "Wall", 108, -72, -52, 1.2 },
	{ "Columns", "Shared", "Wall", -60, -132, 20, 1.3 },
	{ "Columns", "Shared", "Column", -66, -92, 6, 1, 0, -1.5 },
	{ "Columns", "Shared", "Column", 84, -118, -8, 1.1, 0, 2 },
	{ "Columns", "Shared", "Column", -152, -34, 10, 1.15, -1.2, 6 },
	{ "Columns", "Shared", "Column", 150, -20, -6, 1, -1, -5 },
	{ "Columns", "Shared", "Column", -8, -168, 0, 1.25, 0, -1 },
	{ "Columns", "Shared", "Column", -128, 104, 8, 1, 0, 2 },
	{ "Columns", "Shared", "ColumnBroken", 60, -74, -10, 1 },
	{ "Columns", "Shared", "ColumnBroken", -96, -158, 8, 1.2 },
	{ "Columns", "Shared", "ColumnBroken", 116, 84, 12, 1 },
	{ "Columns", "Shared", "ColumnBroken", 56, 128, -14, 0.95 },
	{ "Columns", "Shared", "Drum", 78, -34, 78, 0.9, 9 }, -- its side to the pet: seen from the end a fluted stone looks like a cogwheel
	{ "Columns", "Shared", "Drum", -99, -48, 22, 1, 10 },
	{ "Columns", "Shared", "Drum", 62, 34, 75, 1, 10 },
	{ "Columns", "Shared", "Drum", -66, 52, 12, 0.9, 9 },
	{ "Columns", "Shared", "Drum", 34, 92, -20, 0.8, 8 },
	{ "Columns", "Shared", "Urn", 2.6, -35.6, 0, 1 },
	{ "Columns", "Shared", "Urn", -16.4, -31.8, 10, 1 },
	{ "Columns", "Shared", "Urn", 36, 1, 20, 1.1 },
	{ "Columns", "Shared", "Urn", -34, -13, 40, 1, 2.1, 84 }, -- knocked over
	{ "Columns", "Shared", "BlockA", 13, -51, 24, 1 },
	{ "Columns", "Shared", "BlockB", -22, -52, 70, 1 },
	{ "Columns", "Shared", "BlockA", -62, -8, -35, 1.1 },
	{ "Columns", "Shared", "BlockB", 47, -9, 15, 1.2 },
	{ "Columns", "Shared", "BlockA", -40, -72, 80, 1.3 },
	{ "Columns", "Shared", "BlockB", 34, -92, -20, 1.4 },
	{ "Columns", "Shared", "Bush", -31, -48.5, 0, 0.9 },
	{ "Columns", "Shared", "Bush", 22, -60, 120, 1.1 },
	{ "Columns", "Shared", "Bush", 46, -48, 200, 1.1 },
	{ "Columns", "Shared", "Bush", -53, -39.5, 80, 1 },
	{ "Columns", "Shared", "Bush", -38, -96, 40, 1.4 },
	{ "Columns", "Shared", "Bush", 36, -78, 10, 1.2 },
	{ "Columns", "Shared", "Bush", 112, -95, 250, 1.6 },
	{ "Columns", "Shared", "Bush", -112, -22, 160, 1.4 },
	{ "Columns", "Shared", "Bush", 50, 12, 300, 1 },
	{ "Columns", "Shared", "Bush", -50, 34, 30, 1.1 },
	{ "Rubble", "Stage", "RockA", -36, -60, 30, 0.5, 2.6 },
	{ "Rubble", "Stage", "RockC", 6, -64, 80, 0.45, 1 },
	{ "Rubble", "Stage", "RockB", 57, -50, 200, 0.5, 3.4 },
	{ "Rubble", "Stage", "RockC", -44, 18, 10, 0.4, 0.9 },
	{ "Rubble", "Stage", "RockA", -72, 26, 140, 0.6, 3.2 },
	{ "Rubble", "Stage", "RockC", 44, 40, 60, 0.5, 1.1 },
	{ "Rubble", "Stage", "RockB", 86, 6, 20, 0.6, 4 },
	{ "Rubble", "Stage", "RockA", -46, -112, 250, 0.9, 5 },
	{ "Rubble", "Stage", "RockC", -90, -72, 330, 0.8, 1.9 },
	{ "Rubble", "Stage", "RockB", 30, -128, 45, 0.9, 6 },
	{ "Rubble", "Stage", "RockA", 124, -44, 100, 0.8, 4.4 },
	{ "Rubble", "Stage", "RockC", -106, 40, 210, 0.7, 1.6 },
	{ "Rubble", "Stage", "RockB", 88, 62, 310, 0.7, 4.6 },
	{ "Rubble", "Stage", "RockA", -84, 88, 20, 0.8, 4.4 },
	{ "Rubble", "Stage", "RockC", -20, 118, 150, 0.6, 1.4 },
}
-- islands of the old sky city, seen when the storm is gone: x, y, z, turn, scale. The first lies in the gate in the last picture
local ISLES: { { any } } = {
	{ "IsleA", -92, 8, -440, 10, 0.42 },
	{ "IsleB", -285, -14, -330, 40, 0.95 },
	{ "IsleA", 270, 34, -400, -30, 0.9 },
	{ "IsleB", 420, -30, -180, -62, 1 },
	{ "IsleA", -470, 20, -120, 70, 1 },
}

-- the storm's own light: dark enough that the picked cloud is the only lamp in the plain
M.STORM_LIGHT = { ClockTime = 13, Brightness = 0.55, Ambient = RGB(38, 44, 62), OutdoorAmbient = RGB(62, 72, 98), ExposureCompensation = 0,
	AtmosphereDensity = 0.24, AtmosphereColor = RGB(70, 74, 104), AtmosphereDecay = RGB(30, 32, 54), FogEnd = 100000, Haze = 0.8, Glare = 0, Rays = 0 }

local ATMO = { AtmosphereDensity = "Density", AtmosphereColor = "Color", AtmosphereDecay = "Decay", Haze = "Haze", Glare = "Glare", Offset = "Offset" }
local LIGHT = { "ClockTime", "Ambient", "OutdoorAmbient", "FogEnd", "Brightness", "ExposureCompensation" }

local function art(world: string, name: string): MeshPart?
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local root = assets and assets:FindFirstChild("RevealWorlds")
	local dir = root and root:FindFirstChild(world)
	local p = dir and dir:FindFirstChild(name)
	return if p and p:IsA("MeshPart") then p else nil
end

-- a lamp in a tier's colour: on this pale ground a yellow one burns to straw, amber stays gold
function M.LampColor(c: Color3): Color3
	local h, s = c:ToHSV()
	return if h > 0.1 and h < 0.18 then Color3.fromHSV(0.09, math.max(s, 0.86), 1) else c
end

local function still(p: BasePart)
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
end

-- a repeatable random 0..1
local function rnd(i: number, salt: number): number
	local x = math.sin(i * 127.1 + salt * 311.7) * 43758.5453
	return x - math.floor(x)
end

function M.New(space: CFrame, calm: boolean, phone: boolean): any
	local S: any = { Space = space }
	local folder = Instance.new("Folder")
	folder.Name = "RevealFilm"
	folder.Parent = workspace
	S.Folder = folder
	local plainFolder = Instance.new("Folder")
	plainFolder.Name = "Plain"

	------------------------------------------------------------------------------------------------ the plain
	local groups = { "Ground", "Floor", "Crater", "Rubble", "Columns", "Water", "Storm", "Far" }
	local Plain: any = { Home = {} }
	for _, g in groups do
		Plain[g] = {}
	end
	S.Plain = Plain
	local base: { [BasePart]: Color3 } = {}

	local function put(group: string, world: string, name: string, cf: CFrame, k: number, color: Color3?): BasePart?
		local src = art(world, name)
		if not src then
			return nil
		end
		local p = src:Clone()
		local pivot = (src:GetAttribute("Pivot") or Vector3.zero) :: Vector3
		still(p)
		p.Size = src.Size * k
		p.Color = color or WHITE
		p.CFrame = space * cf * CFrame.new(-pivot * k)
		p.Parent = plainFolder
		table.insert(Plain[group], p)
		Plain.Home[p] = p.CFrame
		base[p] = p.Color
		return p
	end
	local function turn(deg: number): CFrame
		return CFrame.Angles(0, math.rad(deg), 0)
	end

	-- still water that mirrors the sky: the pool, and puddles on the wet stones
	local function water(name: string, cf: CFrame, k: number)
		local p = put("Water", "Shared", name, cf, k, RGB(52, 64, 92))
		if p then
			p.Reflectance, p.Transparency = WET, if name == "Puddle" then 0.5 else 0 -- a puddle is a film of water: the stones show through
		end
	end

	put("Ground", "Stage", "Plain", CFrame.identity, 1, TURF)
	local core = put("Ground", "Stage", "Core", CFrame.identity, 1, TURF)
	local laid = { put("Floor", "Floors", "Paving", CFrame.identity, 1, MARBLE) } :: { BasePart } -- what lies on the middle ground and goes with it
	for _, p in laid do
		p.Reflectance = WET
	end
	local crater = put("Crater", "Shared", "Crater", CFrame.identity, 1, MARBLE)
	for i, c in GARDEN do
		if phone and c[1] == "Rubble" and i % 2 == 0 then
			continue
		end
		local cf = CFrame.new(c[4], c[8] or 0, c[5]) * turn(c[6]) * CFrame.Angles(0, 0, math.rad(c[9] or 0))
		local p = put(c[1], c[2], c[3], cf, c[7], if c[1] == "Rubble" then STONE elseif c[3] == "Bush" then LEAF else MARBLE)
		if p and not phone and c[1] == "Columns" and c[4] * c[4] + c[5] * c[5] < 80 * 80 then
			p.CastShadow = true -- the near stones throw their shadow as he and the pet do (owner, 2027-01-01: "some parts have the shading and some dont")
		end
		if p and c[3] == "Basin" then
			table.insert(laid, p)
			water("Water", cf, c[7])
		end
	end
	for i, c in { { -9, 13, 0.9 }, { 15, -16, 0.8 }, { -26, -20, 1.2 }, { 30, 18, 1.4 }, { -24, 41, 1.6 }, { 8, 40, 1.2 }, { 44, -20, 1.2 }, { -46, -15, 1.4 } } do
		water("Puddle", CFrame.new(c[1], 0.215, c[2]) * turn(47 * i), c[3]) -- over the paving and the tiers' floors (HeroShots.Run: up to 0.145), its lip at 0.165
	end
	-- beyond the laid floor its flagstones thin out into the plain, and low block mist lies farther off: from afar it was one empty blue sheet
	local laidOut: { { x: number, z: number, r: number, top: number } } = {}
	local function lay(group: string, name: string, x: number, z: number, size: Vector3, top: number, color: Color3, i: number)
		local p = put(group, "Shared", name, CFrame.identity, 1, color)
		local r, i0 = math.sqrt(size.X * size.X + size.Z * size.Z) / 2, 1
		if #laidOut == 0 then -- what lies over all of it in some world: the sea of Celestial, the cracks of Mythic
			for i, high in { 0.34, 0.4, 0.605 } do
				laidOut[i] = { x = 0, z = 0, r = 1e4, top = high }
			end
		end
		while i0 <= #laidOut do -- where two lie over each other their tops must not be one plane: they flickered (owner, 2027-01-01)
			local q = laidOut[i0]
			local meet = (x - q.x) ^ 2 + (z - q.z) ^ 2 < (r + q.r) ^ 2 and math.abs(top - q.top) < 0.034 -- (less, and the steps in the block itself meet)
			top, i0 = if meet then top + 0.035 else top, if meet then 1 else i0 + 1
		end
		table.insert(laidOut, { x = x, z = z, r = r, top = top })
		if p and group == "Floor" then -- (flagstones belong to the floor: they stay when the rubble flies, and go with it when the ground breaks)
			p.Reflectance = WET
			table.insert(laid, p)
		end
		if p then
			p.Size = size
			p.CFrame = space * CFrame.new(x, top - size.Y / 2, z) * turn(360 * rnd(i, 21))
			Plain.Home[p] = p.CFrame
		end
	end
	local before = if phone then 26 else 76
	for i = 1, before do -- and on the side the far lens stands on they reach out to its feet, with a stone among them now and then
		local r = 42 + 160 * i / before
		local a, w = math.pi * (0.12 + 0.76 * rnd(i, 31)), (15 - 0.03 * r) * (0.65 + 0.7 * rnd(i, 32))
		lay("Floor", if i % 2 == 0 then "BlockB" else "BlockA", r * math.cos(a), r * math.sin(a), V(w, if i % 6 == 0 then 4.4 else 2.4, w * (0.55 + 0.4 * rnd(i, 33))), if i % 6 == 0 then 1.5 else 0.5, MARBLE:Lerp(TURF, r / 520), i + 80)
	end
	local flags, banksLow = if phone then 14 else 30, if phone then 6 else 12
	for i = 1, flags do
		local a, u = i * 2.399, i / flags
		local r, w = 37 + 64 * u ^ 1.3, (9 - 5 * u) * (0.75 + 0.5 * rnd(i, 22))
		lay("Floor", if i % 2 == 0 then "BlockA" else "BlockB", r * math.cos(a), r * math.sin(a), V(w, 2.4, w * (0.6 + 0.35 * rnd(i, 23))), 0.55 - 0.3 * u, MARBLE:Lerp(TURF, 0.6 * u), i)
	end
	for i = 1, banksLow do
		local a, r = (i + 0.4 * rnd(i, 24)) / banksLow * 2 * math.pi, 96 + 60 * rnd(i, 25)
		lay("Crater", if i % 2 == 0 then "PuffA" else "PuffB", r * math.cos(a), r * math.sin(a), V(26 + 16 * rnd(i, 26), 13, 15 + 9 * rnd(i, 27)), 6.5, STORM:Lerp(TURF, 0.15), i + 40)
	end
	local pebbles: { { p: BasePart, home: CFrame, v: number } } = {}
	for i = 1, if phone then 9 else 16 do
		local a, r = i * 2.399, 4.6 + 0.55 * i
		local p = put("Rubble", "Stage", "Pebble", CFrame.new(r * math.cos(a), 0.2, r * math.sin(a)) * turn(360 * rnd(i, 5)), 0.02 + 0.03 * rnd(i, 6), MARBLE)
		if p then
			table.insert(pebbles, { p = p, home = p.CFrame, v = 0.6 + 0.8 * rnd(i, 7) })
		end
	end
	-- the storm: a ring of towering cloud and a roof of it, the fronts turned in
	local ring, clouds = 10, 0
	local function cloud(kind: string, cf: CFrame, k: number, color: Color3)
		local body = "Cloud" .. kind
		if phone and put("Storm", "Storm", body .. "Low", cf, k, color) or put("Storm", "Storm", body, cf, k, color) then
			clouds += 1
		end
	end
	for i = 1, ring do
		local a = (i - 0.5) / ring * 2 * math.pi
		local r = 440 + 26 * (i % 2)
		local at = V(r * math.sin(a), -80, -r * math.cos(a)) -- low enough to be seen over the island's rim from the highest lens
		cloud(if i % 2 == 0 then "A" else "B", CFrame.lookAt(at, at * V(2, 0, 2) + V(0, -80, 0)), 1.22 + 0.12 * rnd(i, 8), STORM)
	end
	for i = 1, 7 do
		local a = i / 7 * 2 * math.pi
		cloud(if i % 2 == 0 then "B" else "A", CFrame.new(-34 * math.sin(a), 292 + 9 * (i % 3), -34 * math.cos(a)) * CFrame.Angles(0, a, 0) * CFrame.Angles(math.rad(94), 0, 0), 1.5, STORM:Lerp(Color3.new(), 0.25))
	end
	put("Far", "Shared", "Sea", CFrame.new(0, -70, 0), 1, RGB(120, 132, 164))
	for _, c in { { -760, -980, 1.15 }, { 240, -1240, 1.45 }, { 960, -700, 1 } } do
		local at = V(c[1], -120, c[2])
		put("Far", "Stage", "Peak", CFrame.lookAt(at, at * V(2, 0, 2) + V(0, -120, 0)), c[3], STONE)
	end
	for i, c in ISLES do
		if not (phone and i > 3) then
			put("Far", "Stage", c[1], CFrame.new(c[2], c[3], c[4]) * turn(c[5]), c[6], STONE)
		end
	end
	-- the farthest of all are the rendered clouds (owner, 2026-12-23: "I really liked that look of the clouds, for other parts pf the
	-- game"): pictures with see-through edges that drift, x, y, z, width, studs a second
	local banks: { { p: BasePart, at: CFrame, v: number } } = {}
	local function far(name: string, size: Vector3, cf: CFrame): BasePart
		local p = Instance.new("Part")
		still(p)
		p.Name, p.Transparency, p.Size, p.CFrame, p.Parent = name, 1, size, space * cf, plainFolder
		table.insert(Plain.Far, p)
		Plain.Home[p], base[p] = p.CFrame, STONE
		return p
	end
	for _, c in { { "cover_c", -820, 170, -1380, 1000, 7 }, { "cover_a", 420, 260, -1560, 820, 5 }, { "cover_c", 1240, 130, -1080, 900, -6 }, { "cover_a", -1520, 190, -520, 820, 6 }, { "cover_c", 1560, 160, -200, 1000, -5 } } do
		local id = FXKit.tex(c[1])
		if id then
			local at = V(c[2], c[3], c[4])
			local cf = CFrame.lookAt(at, V(0, at.Y, 0))
			local p = far("Bank", V(c[5], c[5] * (if c[1] == "cover_a" then 0.75 else 0.5), 1), cf)
			local d = Instance.new("Decal")
			d.Face, d.Texture, d.Parent = Enum.NormalId.Front, id, p
			table.insert(banks, { p = p, at = p.CFrame, v = if calm then 0 else c[6] })
		end
	end
	-- and by day the light falls through them in soft shafts: foot x, z, width
	local shafts: { Beam } = {}
	if T.godray then
		local holder = far("Shafts", V(1, 1, 1), CFrame.identity)
		for i, c in { { -74, -70, 26 }, { -34, -96, 18 }, { 26, -104, 30 }, { 78, -78, 22 } } do
			local b = Instance.new("Beam")
			for n, at in { V(c[1] - 62, 150, c[2] - 40), V(c[1], -3, c[2]) } do
				local a = Instance.new("Attachment")
				a.Position, a.Parent = at, holder;
				(b :: any)["Attachment" .. (n - 1)] = a
			end
			b.Texture, b.TextureMode, b.TextureSpeed = T.godray, Enum.TextureMode.Stretch, if calm then 0 else 0.03 * (if i % 2 == 0 then 1 else -1)
			b.Width0, b.Width1, b.FaceCamera, b.LightEmission, b.LightInfluence, b.Brightness = c[3] * 0.6, c[3], true, 1, 0, 0
			b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.72), NumberSequenceKeypoint.new(0.8, 0.78), NumberSequenceKeypoint.new(1, 1) })
			b.Parent = holder
			shafts[i] = b
		end
	end

	local dry, away = 0, false -- it rains only while the storm is there, and on the plain itself
	local wet: (() -> ())? = nil
	local groupOf: { [string]: boolean } = {}
	function Plain.Show(on: boolean, group: string?)
		if group == nil and away == on then
			away = not on
			if wet then
				wet()
			end
		end
		for _, g in groups do
			if group == nil or group == g then
				groupOf[g] = on
				for _, p in Plain[g] do
					p.Parent = if on then plainFolder else nil
				end
			end
		end
	end
	function Plain.Rest()
		for p, cf in Plain.Home do
			p.CFrame = cf
			p.Color = base[p]
		end
	end
	local wide = 0 -- how far the grown pet reaches (S.Room)
	function Plain.Free(x: number, z: number, r: number): boolean
		if wide > 10 and x * x + z * z < wide * wide then
			return false
		end
		local at = space * V(x, 0, z)
		for _, g in { Plain.Columns, Plain.Water } do
			for _, p in g do
				local q, half = Plain.Home[p]:PointToObjectSpace(at), p.Size / 2
				if V(math.max(math.abs(q.X) - half.X, 0), math.max(math.abs(q.Y) - half.Y, 0), math.max(math.abs(q.Z) - half.Z, 0)).Magnitude < r then
					return false
				end
			end
		end
		return true
	end
	Plain.Show(true)
	Plain.Show(false, "Far") -- behind the wall until it opens
	plainFolder.Parent = folder

	-- a group's stones take on another colour (rock into meadow, the cloud sea into gold); k 0 = their own
	local tone: { [BasePart]: Color3 } = {}
	local painted: { [string]: { c: Color3, k: number } } = {}
	function S.Paint(group: string, color: Color3, k: number)
		if group == "Columns" then
			S.Paint("Floor", color, k)
		end
		local was = painted[group]
		if was and was.c == color and math.abs(was.k - k) < 0.004 then
			return
		end
		painted[group] = { c = color, k = k }
		for _, p in Plain[group] do
			tone[p] = base[p]:Lerp(color, k)
			p.Color = tone[p]
		end
		if group == "Far" then
			for _, b in banks do
				(b.p :: any).Decal.Color3 = tone[b.p]
			end
			for _, b in shafts do
				b.Color = ColorSequence.new(color:Lerp(WHITE, 0.6))
			end
		end
	end

	-- the storm parts: 0 = it stands round the plain, 1 = it is gone. The horizon goes first, to both sides like curtains,
	-- the roof slides away over it; `color` = what the cloud turns to as the light gets in
	local opened, openTo, restorm = 0, WHITE, false
	local low: ParticleEmitter? = nil -- the low clouds that drift by: storm too
	local beams = 1
	function S.Shafts(k: number)
		beams = k
		for _, b in shafts do
			b.Brightness = math.clamp(2 * opened - 1, 0, 1) * k
		end
	end
	function S.Room(radius: number)
		wide = radius
	end
	function S.Open(u: number, color: Color3?)
		u = math.clamp(u, 0, 1)
		if u == opened then
			return
		end
		opened, openTo, restorm = u, color or WHITE, true
		if low then
			low.LocalTransparencyModifier, low.Enabled = u, u < 0.5
		end
		for _, b in shafts do
			b.Brightness = math.clamp(2 * u - 1, 0, 1) * beams
		end
		dry = math.clamp(1.6 * u, 0, 1)
		if wet then
			wet()
		end
		for _, p in laid do -- the floor dries
			p.Reflectance = WET * (1 - u)
		end
		for _, p in Plain.Water do -- and the water has a sky to mirror
			p.Reflectance = WET + 0.4 * u
		end
		if crater and wide > 10 then
			crater.CFrame = Plain.Home[crater] * CFrame.new(0, -3 * math.min(1, 3 * u), 0)
		end
		if u > 0 and Plain.Far[1] and not Plain.Far[1].Parent then -- also when a skip jumps from closed to gone
			Plain.Show(true, "Far")
		end
		if u >= 1 then
			Plain.Show(false, "Storm")
		elseif not (Plain.Storm[1] and Plain.Storm[1].Parent) then
			Plain.Show(true, "Storm")
		end
	end
	-- how far cloud i has gone at that opening, 0..1, and which way it goes
	local function gone(i: number): (number, Vector3)
		local e: number
		local move: Vector3
		if i <= ring then
			local a = (i - 0.5) / ring * 2 * math.pi
			local late = 0.3 * (1 - math.cos(a)) / 2 -- 0 at the horizon, the wall behind the camera last
			e = math.clamp(opened * 1.3 - late, 0, 1)
			move = V((if math.sin(a) >= 0 then 1 else -1) * 640 + 420 * math.sin(a), -150, -420 * math.cos(a))
		else
			local a = (i - ring) / 7 * 2 * math.pi
			e = math.clamp(opened * 1.2, 0, 1)
			move = V(-900 * math.sin(a), 90, -900 * math.cos(a))
		end
		return e * e * (3 - 2 * e), move
	end

	------------------------------------------------------------------------------------------------ rain
	-- the drops fill a box before the lens, so a cut never shows an empty sky. It begins well in front of it: a drop close by is a glass tube
	local rainPart = Instance.new("Part")
	still(rainPart)
	rainPart.Name, rainPart.Transparency, rainPart.Size = "Rain", 1, V(92, 44, 58)
	rainPart.Parent = folder
	local rain: ParticleEmitter? = nil
	local mist: ParticleEmitter? = nil
	if T.streak then -- (2026-12-29: rows of blocks, they read as pale bars with notches) thin streaks that fade at both ends
		rain = FXKit.emitter(rainPart, { tex = T.streak, life = NumberRange.new(0.34, 0.5), size = FXKit.seq({ 1.1, 1.1 }, 0.3), alpha = FXKit.fade(0.4, 0.3, 0.6),
			color = ColorSequence.new(RGB(176, 200, 232)), speed = NumberRange.new(78, 96), spread = Vector2.new(2, 2), rot = NumberRange.new(0), light = 0.45, influence = 0.3,
			orient = Enum.ParticleOrientation.VelocityParallel, dir = Enum.NormalId.Bottom, shape = Enum.ParticleEmitterShape.Box, squash = FXKit.seq({ -1.8 }), name = "Drops" })
	end
	if T.smoke then
		-- a haze over the whole plain, and low clouds that drift by behind them
		for _, o in { { Name = "Low", Box = V(190, 2, 44), At = V(-20, 1, -96), Size = { 12, 20 }, Alpha = FXKit.fade(0.1, 0.2, 0.8), Rate = 2 }, { Name = "Mist", Box = V(150, 3, 150), At = V(0, 3, -40), Size = { 14, 26 }, Alpha = FXKit.fade(0.86, 0.3, 0.6), Rate = 5 } } do
			local m = Instance.new("Part")
			still(m)
			m.Name, m.Transparency, m.Size, m.CFrame = o.Name, 1, o.Box, space * CFrame.new(o.At)
			m.Parent = folder
			mist = FXKit.emitter(m, { tex = T.smoke, life = NumberRange.new(5, 8), size = FXKit.seq(o.Size, 0.3), alpha = o.Alpha, rate = if calm then math.floor(o.Rate / 2) else o.Rate,
				color = ColorSequence.new(RGB(120, 134, 166)), speed = NumberRange.new(3, 7), spread = Vector2.new(20, 180), book = "once", light = 0, influence = 1, dir = Enum.NormalId.Right,
				shape = Enum.ParticleEmitterShape.Box, name = o.Name });
			(mist :: ParticleEmitter).Enabled = true
			low = low or mist
		end
	end
	S.Mist = mist
	local rate, flow, rising = 0, 1, false
	local seen: CFrame? = nil
	-- time: how fast the drops move, 0 = they hang in the air
	function Plain.Rain(r: number, time: number?, up: boolean?)
		rate, flow = math.clamp(r, 0, 1), math.clamp(time or 1, 0, 1)
		if rain then
			local n = math.floor((if phone then 190 else 320) * rate * (if calm then 0.5 else 1) * (if away then 0 else 1 - dry))
			rain.Rate, rain.Enabled = n, n > 0
			rain.TimeScale = flow
			if rising ~= (up == true) then
				rising = up == true
				rain.EmissionDirection = if rising then Enum.NormalId.Top else Enum.NormalId.Bottom
			end
		end
	end
	wet = function()
		if rate > 0 then
			Plain.Rain(rate, flow, rising)
		end
	end

	------------------------------------------------------------------------------------------------ the storm's light
	local glowColor, glowK, glowWas = WHITE, 0, -1
	local strikes: { { i: number, t: number, k: number, c: Color3 } } = {}
	-- the lightning on its face (2026-12-29: it was flat one-colour strips that faded like tape): a few strokes that leap to where it flashes
	local strokes: { { b: any, t: number, k: number, again: boolean, from: Vector3, to: Vector3 } } = {}
	for i = 1, if calm then 0 elseif phone then 3 else 6 do
		local holder = Instance.new("Part")
		still(holder)
		holder.Name, holder.Transparency, holder.Size, holder.CFrame, holder.Parent = "Lightning", 1, V(0.2, 0.2, 0.2), space, folder
		strokes[i] = { b = RevealBolt.New(holder, { Forks = if phone then 1 else 3 }), t = 1, k = 0, again = false, from = Vector3.zero, to = Vector3.zero }
	end
	local nextStroke, runs = 1, 0
	local function stroke(n: number, color: Color3, k: number)
		local s, p = strokes[nextStroke], Plain.Storm[n]
		if not (s and p) then
			return
		end
		nextStroke = nextStroke % #strokes + 1
		local half, x, y = p.Size / 2, 0.8 * math.random() - 0.4, 0.1 + 0.6 * math.random()
		local across = (0.12 + 0.3 * math.random()) * (if math.random() < 0.5 then 1 else -1)
		s.b.Color(color)
		s.from = space:PointToObjectSpace(p.CFrame * V(x * half.X, y * half.Y, half.Z + 5))
		s.to = space:PointToObjectSpace(p.CFrame * V((x + across) * half.X, (y - 0.4 - 0.4 * math.random()) * half.Y, half.Z + 5))
		s.t, s.k, s.again = 0, 0.5 + 0.5 * k, false
		s.b.At(s.from, s.to, 1.6 + 1.6 * k, -s.from)
	end
	function S.Glow(color: Color3, k: number)
		glowColor, glowK = color, k
	end
	-- a strong bolt lights the wet stones as well: for as long as it flashes sunlight falls into the storm
	local boltT, boltK, bright, steady = 1, 0, M.STORM_LIGHT.Brightness, 0
	-- one stretch of the wall flashes from inside, twice, as lightning does; angle in degrees from the horizon side (-Z)
	function S.Strike(color: Color3, angle: number?, k: number?)
		if calm or clouds == 0 then
			return
		end
		local i = if angle then math.floor((angle % 360) / 360 * ring) % ring + 1 else math.random(1, ring)
		table.insert(strikes, { i = i, t = 0, k = k or 1, c = color })
		stroke(i, color, k or 1)
		if (k or 1) >= 0.6 then
			stroke(i % ring + 1, color, 0.5 * (k or 1))
		end
		if (k or 1) >= 0.6 and bright < 1 and os.clock() > steady then
			boltT, boltK = 0, k or 1
		end
	end
	local function flash(t: number): number -- a hard flash, a dip, a second one that dies away
		return if t < 0.06 then 1 elseif t < 0.11 then 0.25 elseif t < 0.17 then 0.85 else math.max(0, 0.85 - (t - 0.17) / 0.45)
	end
	-- while a knock lights the whole storm its lightning runs over the clouds the lens looks at
	local function stepStrokes(dt: number, cam: CFrame?)
		local on = groupOf.Storm and opened < 0.25
		runs -= dt
		if on and cam and #strokes > 0 and glowK > 0.15 and runs <= 0 then
			runs = 0.08 + 0.1 * math.random()
			local look = space:VectorToObjectSpace(cam.LookVector)
			local a = math.atan2(look.X, -look.Z) + 0.9 * math.random() - 0.45
			stroke(if look.Y > 0.7 and clouds > ring then math.random(ring + 1, clouds) else math.floor((a / (2 * math.pi)) % 1 * ring) % ring + 1, glowColor, glowK)
		end
		for _, s in strokes do
			if s.t < 0.62 then
				s.t += dt
				if s.t > 0.11 and not s.again then -- the second flash takes another way
					s.again = true
					s.b.At(s.from, s.to, 1.6 + 1.6 * s.k, -s.from)
				end
				s.b.Show(if on and s.t < 0.62 then s.k * flash(s.t) else 0)
			end
		end
	end
	local function stepBolt(dt: number)
		if boltT < 0.62 then
			boltT += dt
			Lighting.Brightness = bright + (if boltT < 0.62 and not FXKit.calm() then 2.4 * boltK * flash(boltT) else 0)
		end
	end
	local lit: { [number]: number } = {}
	local brewed, nextFlicker, turned, stands = 0, 0.4, {} :: { CFrame }, {} :: { CFrame }
	S.Still = false -- true = the storm holds its breath (the hush): no lightning of its own
	for i, p in Plain.Storm do
		stands[i] = space:ToObjectSpace(Plain.Home[p])
	end
	-- while it is closed the storm turns slowly, a slow light wanders from cloud to cloud and lightning crawls over one here and
	-- there; a knock sends it over the whole storm in the tier's colour (owner, 2026-12-22: no background is one stale colour)
	local function stepStorm(dt: number)
		if not groupOf.Storm then
			return
		end
		local changed = math.abs(glowK - glowWas) > 0.004 or #strikes > 0 or next(lit) ~= nil or restorm
		if opened > 0 and not changed then
			return
		end
		if opened == 0 and not calm then
			brewed += dt
			nextFlicker -= dt
			if nextFlicker <= 0 then
				nextFlicker = 0.25 + 0.5 * math.random()
				if not S.Still and glowK < 0.12 then
					S.Strike(FLICKER, nil, 0.3 + 0.2 * math.random())
				end
			end
		end
		glowWas, restorm = glowK, false
		table.clear(lit)
		for n = #strikes, 1, -1 do
			local s = strikes[n]
			s.t += dt
			if s.t > 0.62 then
				table.remove(strikes, n)
			else
				for d = -1, 1 do -- the neighbours take half of it
					local j = (s.i - 1 + d) % ring + 1
					lit[j] = math.max(lit[j] or 0, flash(s.t) * s.k * (if d == 0 then 1 else 0.4))
				end
				local roof = ring + (s.i % math.max(clouds - ring, 1)) + 1
				lit[roof] = math.max(lit[roof] or 0, flash(s.t) * s.k * 0.6)
			end
		end
		local bolt = (if #strikes > 0 then strikes[1].c else WHITE):Lerp(WHITE, 0.35)
		local back = math.clamp(1 - opened * 3, 0, 1) -- it turns back as it opens, so the horizon's gap is where the lens looks
		back = back * back * (3 - 2 * back)
		for n = 1, clouds do
			local body = Plain.Storm[n]
			local roof = n > ring
			local e, move = 0, Vector3.zero
			if opened > 0 then
				e, move = gone(n)
			end
			local u = 0.5 + 0.5 * math.sin(brewed * 0.8 + n * 2.4)
			local l, g = lit[n] or 0, glowK * (if roof then 0.5 else 0.55 + 0.45 * u)
			local power = math.max(l, g)
			-- a strong light comes from inside the cloud (Neon); a weak one only tints it: dark Neon turns into one flat blue
			local struck = power > 0.3
			local m = if struck then Enum.Material.Neon else Enum.Material.SmoothPlastic
			if body.Material ~= m then
				body.Material = m
			end
			body.Color = if struck
				then Color3.new():Lerp(glowColor:Lerp(bolt, l / power), 0.1 + 0.75 * power)
				else base[body]:Lerp(Color3.new(), 0.35 * (1 - u) * (1 - e)):Lerp(openTo, math.min(1, e * 1.6)):Lerp(if l > g then bolt else glowColor, power)
			body.Transparency = math.clamp(e * 2 - 1, 0, 1) ^ 2 -- it thins out on its way: at the end it is put away unseen
			local at = space * CFrame.new(move * e) * CFrame.Angles(0, (if roof then -0.03 else 0.018) * brewed * back, 0)
			turned[n] = at * stands[n]
		end
		workspace:BulkMoveTo(Plain.Storm, turned, Enum.BulkMoveMode.FireCFrameChanged)
	end

	-- small stones jump with a knock and fall back
	local hop, hopT = 0, 10
	function S.Sweep() -- a row of pets comes to stand where they lie: one stuck in a foot
		for _, e in pebbles do
			e.p.Transparency = 1
		end
	end
	function S.Pebbles(k: number)
		hop, hopT = if calm then 0 else k, 0
	end
	local pParts, pCFs = {}, {}
	for i, e in pebbles do
		pParts[i] = e.p
	end

	-- a ring of light running out from the middle: lamps ride on it over the ground, what it passes lights up and dies away
	local waveAt, waveK, waveSpeed, waveColor = 10, 0, 300, WHITE
	local lamps: { PointLight } = {}
	local reached: { { p: BasePart, d: number } } = {}
	for _, g in { "Columns", "Rubble", "Crater" } do
		for _, p in Plain[g] do
			table.insert(reached, { p = p, d = ((p.Position - space.Position) * V(1, 0, 1)).Magnitude })
		end
	end
	function S.Wave(color: Color3, k: number, speed: number?)
		if #lamps == 0 then
			for i = 1, if phone then 3 else 6 do
				local p = Instance.new("Part")
				still(p)
				p.Name, p.Transparency, p.Size = "WaveLamp", 1, V(1, 1, 1)
				p.Parent = folder
				local l = Instance.new("PointLight")
				l.Range, l.Brightness, l.Shadows = 60, 0, false
				l.Parent = p
				lamps[i] = l
			end
		end
		waveAt, waveK, waveColor, waveSpeed = 0, k, M.LampColor(color), speed or 300
		for _, l in lamps do
			l.Color = waveColor
		end
	end
	local function stepWave(dt: number)
		if waveAt > 2.4 then
			return
		end
		waveAt += dt
		local r = 6 + waveAt * waveSpeed
		local night = math.clamp(1.25 - 0.5 * Lighting.Brightness, 0.12, 1) -- lamps on ground the sun lights already burn it white
		for i, l in lamps do
			local a = i / #lamps * 2 * math.pi + 0.5
			local p = l.Parent :: BasePart
			p.CFrame = space * CFrame.new(r * math.sin(a), 9, -r * math.cos(a))
			-- (dim over the middle, where all of them together burnt it white; out by the end, or a slow wave leaves them standing lit)
			l.Brightness = waveK * 2.1 * night * math.max(0, 1 - r / 420) * math.clamp(r / 80, 0.08, 1) * math.clamp((2.4 - waveAt) / 0.5, 0, 1)
		end
		local done = waveAt > 2.4
		for _, e in reached do
			local since = waveAt - e.d / waveSpeed
			local u = if since < 0 or done then 0 else math.exp(-since * 3) * math.min(1, since * 14)
			e.p.Color = (tone[e.p] or base[e.p]):Lerp(waveColor, math.min(0.85, waveK * u))
		end
	end

	------------------------------------------------------------------------------------------------ sky and light
	local gameSky: Sky? = nil
	local made: { [string]: Sky } = {}
	local now: Sky? = nil
	local function skyOf(name: any): Sky?
		local ids = if type(name) == "table" then name else SKIES[name]
		if not ids then
			return nil
		end
		local key = tostring(ids[1])
		local s = made[key]
		if not s then
			s = Instance.new("Sky")
			s.Name = "RevealSky"
			local function id(x: any): string
				local t = tostring(x)
				return if string.find(t, "rbx", 1, true) then t else "rbxassetid://" .. t
			end
			s.SkyboxBk, s.SkyboxDn, s.SkyboxFt = id(ids[1]), id(ids[2]), id(ids[3])
			s.SkyboxLf, s.SkyboxRt, s.SkyboxUp = id(ids[4]), id(ids[5]), id(ids[6])
			s.CelestialBodiesShown = false
			s.StarCount = 0
			made[key] = s
		end
		return s
	end
	function S.Preload(names: { any })
		local list = {}
		for _, n in names do
			local s = skyOf(n)
			if s then
				table.insert(list, s)
			end
		end
		pcall(function()
			ContentProvider:PreloadAsync(list :: any)
		end)
	end
	function S.Sky(name: any, orientation: Vector3?)
		local s = skyOf(name)
		if not s then
			return
		end
		if gameSky then
			gameSky.Parent = nil
		end
		if now and now ~= s then
			now.Parent = nil
		end
		s.SkyboxOrientation = orientation or Vector3.zero
		s.Parent = Lighting
		now = s
	end

	local motion: Instance? = nil
	local atmo = Lighting:FindFirstChildOfClass("Atmosphere")
	local rays = Lighting:FindFirstChild("ConstellationSunRays")
	local bloom = Lighting:FindFirstChild("ConstellationBloom")
	local was: any = nil
	function S.Take()
		-- the zones' own light tweens and the sky events' holds (LightingFx) are put aside, so nothing pulls the light back
		LightingFx.Cancel()
		-- the game's own sky clouds and stars ride with the camera (Flight/SkyMotion); they stay out of the films
		motion = workspace:FindFirstChild("SkyMotion")
		if motion then
			motion.Parent = nil
		end
		gameSky = Lighting:FindFirstChildOfClass("Sky")
		was = { haze = atmo and atmo.Haze, glare = atmo and atmo.Glare, offset = atmo and atmo.Offset, rays = rays and (rays :: any).Intensity, bloom = bloom and (bloom :: any).Intensity }
	end
	-- one tween a value: a light that names only some of them must not stop the others halfway (a skip passes them all at once)
	local tweens: { [string]: Tween } = {}
	local function to(obj: Instance?, prop: string, goal: any, seconds: number)
		if not obj or goal == nil then
			return
		end
		local key = obj.Name .. prop
		if tweens[key] then
			tweens[key]:Cancel()
			tweens[key] = nil
		end
		if seconds <= 0 then
			(obj :: any)[prop] = goal
			return
		end
		local t = TweenService:Create(obj, TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), { [prop] = goal })
		tweens[key] = t
		t:Play()
	end
	function S.Light(values: { [string]: any }, seconds: number)
		if values.Brightness then
			boltT, bright, steady = 1, values.Brightness, os.clock() + seconds
		end
		values = LightingFx.Fit(values)
		for _, k in LIGHT do
			to(Lighting, k, values[k], seconds)
		end
		for k, prop in ATMO do
			to(atmo, prop, values[k], seconds)
		end
		to(rays, "Intensity", values.Rays, seconds)
		to(bloom, "Intensity", values.Bloom, seconds)
	end

	------------------------------------------------------------------------------------------------ props
	-- a copy of any installed model or mesh: "Column", "Shared/Column", "Olympus/SkyTemple"
	function S.Prop(name: string, cf: CFrame?, scale: number?, parent: Instance?): Model?
		local at: Instance? = ReplicatedStorage:FindFirstChild("Assets")
		for _, step in string.split(name, "/") do
			at = at and (at:FindFirstChild(step) or at:FindFirstChild(step, true))
		end
		if not at or not (at:IsA("Model") or at:IsA("BasePart")) then
			return nil
		end
		local model: Model
		if at:IsA("Model") then
			model = at:Clone()
		else
			model = Instance.new("Model")
			model.Name = at.Name
			local p = at:Clone() :: BasePart
			p.CFrame = CFrame.new(-((at:GetAttribute("Pivot") or Vector3.zero) :: Vector3))
			p.Parent = model
			model.PrimaryPart = p
			p.PivotOffset = CFrame.new((at:GetAttribute("Pivot") or Vector3.zero) :: Vector3)
		end
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") then
				still(d)
			elseif d:IsA("LuaSourceContainer") then
				d:Destroy()
			end
		end
		if scale and scale ~= 1 then
			model:ScaleTo(model:GetScale() * scale)
		end
		model:PivotTo(space * (cf or CFrame.identity))
		model.Parent = parent or folder
		return model
	end

	------------------------------------------------------------------------------------------------ each frame
	function S.Step(dt: number, cam: CFrame?)
		if core and laid[1] and laid[1].Parent and (not core.Parent or (core.Position - Plain.Home[core].Position).Magnitude > 4) then -- a world that breaks the plain takes the floor with it
			for _, p in laid do
				p.Parent = nil
			end
		end
		if groupOf.Far then
			for _, b in banks do
				b.at *= CFrame.new(b.v * dt, 0, 0)
				b.p.CFrame = b.at
			end
		end
		stepBolt(dt)
		stepStorm(dt)
		stepStrokes(dt, cam)
		stepWave(dt)
		if hopT < 1 and #pebbles > 0 then
			hopT += dt
			for i, e in pebbles do
				local u = math.clamp(hopT / (0.32 * e.v + 0.1), 0, 1)
				pCFs[i] = e.home * CFrame.new(0, 4 * u * (1 - u) * hop * e.v, 0) * CFrame.Angles(2 * math.pi * u, 5 * u * hop, 0) -- a whole turn over: their light is painted on, upside down they are dark
			end
			workspace:BulkMoveTo(pParts, pCFs, Enum.BulkMoveMode.FireCFrameChanged)
		end
		if cam and rain and rate > 0 then
			-- a box ahead of the lens; a cut fills it at once
			local ahead = cam.LookVector * V(1, 0, 1)
			local to = if ahead.Magnitude > 0.1 then ahead.Unit else V(0, 0, -1)
			local at = cam.Position + to * 47
			at = V(at.X, math.max(at.Y, space.Y + 14), at.Z)
			rainPart.CFrame = CFrame.lookAt(at, at + to)
			if (not seen or (seen.Position - cam.Position).Magnitude > 12) and flow > 0.5 then
				rain:Emit(math.floor(rain.Rate * 0.35))
			end
			seen = cam
		end
	end

	function S.Destroy()
		for _, t in tweens do
			t:Cancel()
		end
		for _, s in made do
			s:Destroy()
		end
		if was then -- it was taken
			if atmo then
				atmo.Haze, atmo.Glare, atmo.Offset = was.haze, was.glare, was.offset
			end
			if rays then
				(rays :: any).Intensity = was.rays
			end
			if bloom then
				(bloom :: any).Intensity = was.bloom
			end
			if gameSky then
				gameSky.Parent = Lighting
			end
		end
		if motion then
			motion.Parent = workspace
		end
		folder:Destroy()
		plainFolder:Destroy()
		for p in Plain.Home do -- the groups that were hidden have no parent to go with
			p:Destroy()
		end
	end

	return S
end

return M
