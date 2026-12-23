--!strict
-- RevealSet (2026-12-21, docs/FILM_PLAN.md film 2): the place every pet reveal happens in, out in the sky at the film's own
-- slot: a plain of broken rock with fallen marble columns, a ring and a roof of storm cloud round it, a cloud sea and peaks
-- beyond, its rain, its sky and its light. While the storm is closed light wanders through its seams and it turns. RevealFilm builds
-- the plain once a film and hands it to the worlds (env.Plain, Light, Sky, Prop, Veil). Pieces: tools/art/reveal_worlds.py
-- (Stage) and tools/art/reveal_sets.py (Shared; Storm; Floors: the paving here, the tiers' own in HeroShots.Floor), installed by
-- tools/reveal_worlds_install.py under ReplicatedStorage.Assets.RevealWorlds; a piece that is not installed is left out.
--   New(space, calm, phone) -> S     Space, Folder, Plain (see RevealFilm's header); it may stand ready long before its film
--   S.Take()                   the film begins: the game's sky, light tweens and sky motion are put aside until Destroy
--   S.Light(values, seconds)   LightingFx.TweenTo's names, and Haze, Glare, Bloom, Rays
--   S.Sky(name | ids, orientation?)    S.Preload(names)
--   S.Glow(color, k)           the storm wall lit from inside the ring, 0..1;  S.Strike(color, angle?, k?) lightning in the wall
--   S.Pebbles(k)               a knock runs through the ground: the small stones hop k studs
--   S.Open(u, color?)          the storm parts to the horizon and is gone at 1 (from film time, so a skip lands right)
--   S.Paint(group, color, k)   a group of the plain takes on another colour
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

local M = {}

local V = Vector3.new
local RGB = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local T = FXKit.T

-- the skies a film can call by name, in the order Bk Dn Ft Lf Rt Up. All paint their hero toward the horizon side (-Z).
-- Morning, Crimson, Lagoon and Leaf: assets/sky_reveal/uploads.json; the others are the section and event skies (Flight/EventSky)
local SKIES: { [string]: { string } } = {
	Storm = { "76519367656828", "122401322526615", "78103545226863", "87901393993714", "133084166286673", "81009579959682" },
	Day = { "102646584301247", "122170344954617", "108952584209656", "125524465803578", "88978261822122", "73646435967048" },
	Morning = { "94969183914307", "139980563190151", "109229221167257", "93418218576837", "134675997450835", "139026259942827" },
	Gold = { "124466990131462", "109795172041738", "128011750037912", "105912992470724", "89453489092793", "131175105331759" },
	Orbit = { "100365241258989", "96733450972463", "134062787156967", "99678655722194", "120361230354478", "98382053113090" },
	Nebula = { "98205891871968", "108760813343912", "117995723293357", "103004671077982", "80000656589786", "75030634430255" },
	Thunder = { "103216517572406", "109361142013630", "85472402054405", "82986939316858", "136464387862610", "74310126293214" },
	Olympus = { "107765516127435", "127326203146449", "139624147352354", "93064457910715", "110615751573598", "76117144394972" },
	Crimson = { "120433504443565", "123931718765364", "71713346046559", "131901570105022", "94857943272720", "114054856699973" },
	Lagoon = { "91464367040371", "76281789186321", "118027143398198", "122652479733384", "132471700903364", "89980089505938" },
	Leaf = { "104343561373275", "76552072323099", "131673228957276", "94093200681121", "78273057448353", "73151092842857" },
	-- the skies of the other sections, for the films that stand where the player has flown (RevealWorlds/Takes)
	Candy = { "70743768091620", "119715478140870", "96520957497240", "82690339965546", "76142749110551", "99810374139379" },
	Moon = { "111504294427364", "138812003300977", "136018210753245", "106314906501938", "133966636020269", "100967476698804" },
	Mars = { "123799823674299", "126155836945346", "135959608204941", "128544996624640", "102594745107208", "84793969280952" },
	Rings = { "70495371395318", "104904930538481", "127688514423167", "123299945993704", "124506856207032", "131351526650326" },
	Neon = { "127796745054630", "115192802383283", "100655081726493", "105470712870457", "95718219914161", "96271841051960" },
	Rim = { "108960450630063", "139483068768923", "71803284986569", "98119197101230", "121587389769009", "97352743021634" },
	Pantheon = { "136465507085835", "127312588760525", "106175737164544", "127476098297466", "123826639570403", "87628071600555" },
}

local STONE = RGB(150, 158, 178) -- the wet rock in the storm (multiplies the piece's own colours)
local MARBLE = RGB(176, 180, 196)
local STORM = RGB(226, 230, 248) -- the storm's clouds: their light and shade are painted on the pieces, the plain's own light is too dim to model them
local FLICKER = RGB(196, 182, 255) -- the lightning that crawls over them while nothing happens
M.STONE, M.MARBLE, M.STORM = STONE, MARBLE, STORM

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
	local groups = { "Ground", "Crater", "Rubble", "Columns", "Water", "Storm", "Far" }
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

	put("Ground", "Stage", "Plain", CFrame.identity, 1, STONE)
	local core = put("Ground", "Stage", "Core", CFrame.identity, 1, STONE)
	local paving = put("Ground", "Floors", "Paving", CFrame.new(0, 0.05, 0), 1, STONE) -- the floor of the temple that stood here
	put("Crater", "Shared", "Crater", CFrame.identity, 1, MARBLE)
	-- the fallen temple: x, z, turn, scale. Three stand near the way the camera comes in (+X, +Z), the rest stand behind
	for i, c in { { -66, -92, 20, 1 }, { 84, -118, -30, 1.1 }, { -152, -34, 65, 1.15 }, { 150, -20, 100, 1 }, { -8, -168, 0, 1.25 }, { -128, 104, 10, 1 } } do
		put("Columns", "Shared", "Column", CFrame.new(c[1], -2, c[2]) * turn(c[3]) * CFrame.Angles(0, 0, math.rad(if i % 2 == 0 then 2.5 else -2)), c[4], MARBLE)
	end
	for _, c in { { 43, -66, 40, 1 }, { -96, -158, 0, 1.2 }, { 116, 84, 200, 1 }, { 56, 128, 130, 0.95 } } do
		put("Columns", "Shared", "ColumnBroken", CFrame.new(c[1], -2, c[2]) * turn(c[3]), c[4], MARBLE)
	end
	for _, c in { { 60, -50, 24, 0.9 }, { -76, -44, -38, 1 }, { 62, 34, 75, 1 }, { -66, 52, 12, 0.9 }, { 34, 92, -20, 0.8 } } do
		put("Columns", "Shared", "Drum", CFrame.new(c[1], 8.6 * c[4], c[2]) * turn(c[3]) * CFrame.Angles(math.rad(c[3]), 0, 0), c[4], MARBLE)
	end
	-- the rubble: big rocks out on the plain, stones round the crater (none in the +Z lane the close shots use)
	local rocks = { "RockA", "RockB", "RockC" }
	for i = 1, if phone then 14 else 22 do
		local a, r = i * 2.399, 24 + 9.5 * i * (0.8 + 0.4 * rnd(i, 1))
		local x, z = r * math.sin(a), -r * math.cos(a)
		if math.abs(x) > 16 or z < 0 then
			put("Rubble", "Stage", rocks[i % 3 + 1], CFrame.new(x, 1.5 - 2 * rnd(i, 2), z) * turn(360 * rnd(i, 3)), 0.35 + 0.9 * rnd(i, 4) * math.min(1, r / 60), STONE)
		end
	end
	local pebbles: { { p: BasePart, home: CFrame, v: number } } = {}
	for i = 1, if phone then 9 else 16 do
		local a, r = i * 2.399, 4.6 + 0.55 * i
		local p = put("Rubble", "Stage", rocks[i % 3 + 1], CFrame.new(r * math.cos(a), 0.1, r * math.sin(a)) * turn(360 * rnd(i, 5)), 0.02 + 0.03 * rnd(i, 6), RGB(196, 202, 220))
		if p then
			table.insert(pebbles, { p = p, home = p.CFrame, v = 0.6 + 0.8 * rnd(i, 7) })
		end
	end
	-- puddles: dark water that mirrors the sky
	for i, c in { { -9, 13, 0.1 }, { 14, -14, 0.13 }, { -26, -20, 0.2 }, { 30, 18, 0.22 }, { -34, 36, 0.24 }, { 6, 40, 0.17 }, { 54, -42, 0.3 }, { -62, -30, 0.32 } } do
		local p = put("Water", "Rare", "Pool", CFrame.new(c[1], 0.12 + 0.01 * i, c[2]) * turn(47 * i), c[3], RGB(52, 64, 92))
		if p then
			p.Size = V(p.Size.X, 0.4, p.Size.Z)
			p.CFrame = space * CFrame.new(c[1], -0.04 + 0.02 * i, c[2]) * turn(47 * i) -- their tops, 0.18 to 0.32, lie over the paving and the tiers' floors
			Plain.Home[p] = p.CFrame
			p.Reflectance = 0.28
		end
	end
	-- the storm: a ring of towering cloud and a roof of it, the fronts turned in. A cloud is two pieces that follow one another in
	-- Plain.Storm: its body and the lightning that crawls over its face, dark until something lights it
	local ring, clouds = 10, 0
	local function cloud(kind: string, cf: CFrame, k: number, color: Color3)
		local body = "Cloud" .. kind
		if (phone and put("Storm", "Storm", body .. "Low", cf, k, color) or put("Storm", "Storm", body, cf, k, color)) and put("Storm", "Storm", "Vein" .. kind, cf, k, FLICKER) then
			clouds += 1
		end
	end
	for i = 1, ring do
		local a = (i - 0.5) / ring * 2 * math.pi
		local r = 440 + 26 * (i % 2)
		local at = V(r * math.sin(a), -46, -r * math.cos(a))
		cloud(if i % 2 == 0 then "A" else "B", CFrame.lookAt(at, at * V(2, 0, 2) + V(0, -46, 0)), 1.12 + 0.2 * rnd(i, 8), STORM)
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

	local groupOf: { [string]: boolean } = {}
	function Plain.Show(on: boolean, group: string?)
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
	Plain.Show(true)
	Plain.Show(false, "Far") -- behind the wall until it opens
	plainFolder.Parent = folder

	-- a group's stones take on another colour (rock into meadow, the cloud sea into gold); k 0 = their own
	local tone: { [BasePart]: Color3 } = {}
	local painted: { [string]: { c: Color3, k: number } } = {}
	function S.Paint(group: string, color: Color3, k: number)
		local was = painted[group]
		if was and was.c == color and math.abs(was.k - k) < 0.004 then
			return
		end
		painted[group] = { c = color, k = k }
		for _, p in Plain[group] do
			tone[p] = base[p]:Lerp(color, k)
			p.Color = tone[p]
		end
	end

	-- the storm parts: 0 = it stands round the plain, 1 = it is gone. The horizon goes first, to both sides like curtains,
	-- the roof slides away over it; `color` = what the cloud turns to as the light gets in
	local opened, openTo, restorm = 0, WHITE, false
	local low: ParticleEmitter? = nil -- the low clouds that drift by: storm too
	function S.Open(u: number, color: Color3?)
		u = math.clamp(u, 0, 1)
		if u == opened then
			return
		end
		opened, openTo, restorm = u, color or WHITE, true
		if low then
			low.LocalTransparencyModifier, low.Enabled = u, u < 0.5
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
	-- the drops fill a box round the camera, so a cut never shows an empty sky
	local rainPart = Instance.new("Part")
	still(rainPart)
	rainPart.Name, rainPart.Transparency, rainPart.Size = "Rain", 1, V(70, 44, 70)
	rainPart.Parent = folder
	local rain: ParticleEmitter? = nil
	local mist: ParticleEmitter? = nil
	local drop = FXKit.tex("vfx_cubestreak") -- (owner, 2026-12-22: one blocky cartoon style; the drops were thin lines) little rows of blocks
	if drop or T.rain then
		rain = FXKit.emitter(rainPart, { tex = drop or T.rain, life = NumberRange.new(0.34, 0.5), size = FXKit.seq({ 1.5, 1.5 }), alpha = FXKit.fade(0.35, 0.12, 0.8),
			color = ColorSequence.new(RGB(176, 200, 232)), speed = NumberRange.new(78, 96), spread = Vector2.new(2, 2), rot = NumberRange.new(if drop then -90 else 0), light = 0.25, influence = 0.3,
			orient = Enum.ParticleOrientation.VelocityParallel, dir = Enum.NormalId.Bottom, shape = Enum.ParticleEmitterShape.Box, squash = FXKit.seq({ 1.1 }), name = "Drops" })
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
			local n = math.floor((if phone then 190 else 320) * rate * (if calm then 0.5 else 1))
			rain.Rate, rain.Enabled = n, n > 0
			rain.TimeScale = flow
			if rising ~= (up == true) then
				rising = up == true
				rain.EmissionDirection = if rising then Enum.NormalId.Top else Enum.NormalId.Bottom
			end
		end
	end

	------------------------------------------------------------------------------------------------ the storm's light
	local glowColor, glowK, glowWas = WHITE, 0, -1
	local strikes: { { i: number, t: number, k: number, c: Color3 } } = {}
	function S.Glow(color: Color3, k: number)
		glowColor, glowK = color, k
	end
	-- one stretch of the wall flashes from inside, twice, as lightning does; angle in degrees from the horizon side (-Z)
	function S.Strike(color: Color3, angle: number?, k: number?)
		if calm or clouds == 0 then
			return
		end
		local i = if angle then math.floor((angle % 360) / 360 * ring) % ring + 1 else math.random(1, ring)
		table.insert(strikes, { i = i, t = 0, k = k or 1, c = color })
	end
	local function flash(t: number): number -- a hard flash, a dip, a second one that dies away
		return if t < 0.06 then 1 elseif t < 0.11 then 0.25 elseif t < 0.17 then 0.85 else math.max(0, 0.85 - (t - 0.17) / 0.45)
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
			local body, vein = Plain.Storm[2 * n - 1], Plain.Storm[2 * n]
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
			local crawl = math.max(l, 1.2 * glowK * (if calm or math.noise(brewed * 11, n * 3.7) > -0.1 then 1 else 0.3))
			vein.Color = (if l > glowK then bolt else glowColor):Lerp(WHITE, 0.35 + 0.4 * math.min(1, crawl))
			vein.Transparency = math.clamp(math.max(1 - 1.7 * crawl, opened * 5), 0, 1)
			body.Transparency = math.clamp(e * 2 - 1, 0, 1) ^ 2 -- it thins out on its way: at the end it is put away unseen
			local at = space * CFrame.new(move * e) * CFrame.Angles(0, (if roof then -0.03 else 0.018) * brewed * back, 0)
			turned[2 * n - 1], turned[2 * n] = at * stands[2 * n - 1], at * stands[2 * n]
		end
		workspace:BulkMoveTo(Plain.Storm, turned, Enum.BulkMoveMode.FireCFrameChanged)
	end

	-- small stones jump with a knock and fall back
	local hop, hopT = 0, 10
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
			l.Brightness = waveK * 3.8 * night * math.max(0, 1 - r / 420) * math.clamp(r / 80, 0.08, 1) * math.clamp((2.4 - waveAt) / 0.5, 0, 1)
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
		if core and paving and paving.Parent and (not core.Parent or (core.Position - Plain.Home[core].Position).Magnitude > 4) then -- a world that breaks the plain takes the floor with it
			paving.Parent = nil
		end
		stepStorm(dt)
		stepWave(dt)
		if hopT < 1 and #pebbles > 0 then
			hopT += dt
			for i, e in pebbles do
				local u = math.clamp(hopT / (0.32 * e.v + 0.1), 0, 1)
				pCFs[i] = e.home * CFrame.new(0, 4 * u * (1 - u) * hop * e.v, 0) * CFrame.Angles(3 * u * e.v, 5 * u * hop, 0)
			end
			workspace:BulkMoveTo(pParts, pCFs, Enum.BulkMoveMode.FireCFrameChanged)
		end
		if cam and rain and rate > 0 then
			-- a box ahead of the lens; a cut fills it at once
			local ahead = cam.LookVector * V(1, 0, 1)
			local at = cam.Position + (if ahead.Magnitude > 0.1 then ahead.Unit * 24 else Vector3.zero)
			rainPart.CFrame = CFrame.new(at.X, math.max(at.Y, space.Y + 14), at.Z)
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
