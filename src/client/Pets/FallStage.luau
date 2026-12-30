--!strict
-- FallStage (2026-12-21, docs/FILM_PLAN.md film 1): the set, the skies and the light of the fall film. A storm canyon 900 studs
-- long: two walls of cloud 160 studs apart and 220 high over a cloud sea, a thunderhead 1,400 studs wide at its end. The pieces are
-- built of blocks (tools/art/film_clouds.py, ReplicatedStorage.Assets.Cutscene.FilmClouds); without them the film plays in open sky.
-- Client-local, anchored, no collision, no shadow, gone with the film.
-- Space: x across, y up from the sea's middle height, -Z down the canyon to the thunderhead.
--   Prepare()                  during the flight: loads the two skies
--   New(space, calm, look) -> S   builds the set in the section's colours (Pets/FallLooks)
--   S.Layout(name, z?)         "canyon" (the walls close), "fall" (a second cloud sea 330 studs under the first, no walls),
--                              "plain" (the storm's thunderhead on the crash plain's horizon at z, its underside over the plain), "none"
--   S.Deck(d)                  that underside, d studs on its way off over the horizon
--   HIGH                       studs from the crash plain (WakeSets) up to this space's origin
--   S.Sky(name?)               "Solar"; nil = the crash plain's: the section's own, or its sky in blocks (PLAIN)
--   S.Light(name?, seconds)    a row of acts() below; nil = the section's own light at once
--   S.Haze(dt)                 its haze comes in when its sky has coloured it; S.Step does it, after the film F.Idle; a big dt = now
--   S.Heat(k)                  the fire's light over the whole plain, on top of the section's own, 0..1
--   S.Shock(seconds)           the frame of a blow: no colour, light against dark, for this many real seconds
--   S.Dark(z)                  the storm's shadow has come up the canyon as far as z: the clouds beyond it are storm, the far ones paler
--   S.Rift(k)                  light breaks through the thunderhead, 0..1
--   S.Dawn(k)                  daylight from below through the storm's sea, 0..1, strongest in the middle (the fall)
--   S.Flash(k)                 lightning, 0..1: the light and the thunderhead, gone in a third of a second
--   S.Bolt(a, b, width)        a bolt of it from a down to b
--   S.Wad(i, cf, size, color?) loose cloud i (1..S.Wads) at a stage CFrame, `size` studs wide;  S.Wads0(from?) hides them (from i on)
--   S.Puff(i, cf, size, color?)   the same for the long flat ones (1..S.Puffs)
--   S.Rain(rate), S.Streaks(rate)    0..1: rain round the camera, streaks rushing past it
--   S.Step(dt, eye)            every frame; eye = the camera's CFrame in the world
--   S.Destroy()                the set gone, the section's sky and light back
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Client = (script.Parent :: Instance).Parent :: Instance
local LightingFx = require(Client:WaitForChild("Flight"):WaitForChild("LightingFx") :: ModuleScript) :: any
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit") :: ModuleScript) :: any
local CutsceneArt = require((script.Parent :: Instance):WaitForChild("CutsceneArt", 10) :: ModuleScript) :: any
local BlockFx = require((script.Parent :: Instance):WaitForChild("BlockFx", 10) :: ModuleScript) :: any
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local RevealBolt = require((script.Parent :: Instance):WaitForChild("RevealBolt", 10) :: ModuleScript) :: any
local Shine = require(Client:WaitForChild("Flight"):WaitForChild("Shine") :: ModuleScript) :: any

local M = {}

local RGB = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local PI = math.pi
local FACES = { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" }
-- the event skies (Flight/EventSky.luau SKYBOX): the golden hour
local SKY: { [string]: { string } } = {
	Solar = { "124466990131462", "109795172041738", "128011750037912", "105912992470724", "89453489092793", "131175105331759" },
	Morning = { "94969183914307", "139980563190151", "109229221167257", "93418218576837", "134675997450835", "139026259942827" },
}
-- over the crash plain: the sky of section 1 has painted round clouds, here the film's blocks stand in it (as Cine/Sets)
local PLAIN = { ["131690537424356"] = "Morning" }
local function mul(c: Color3, k: number): Color3
	return Color3.new(math.min(c.R * k, 1), math.min(c.G * k, 1), math.min(c.B * k, 1))
end
-- the light of each act, out of the section's colours: every act its own (owner's sheet, 2026-12-22: the whole middle was one purple).
-- GeographicLatitude and ClockTime place the sun: in the storm it stands high behind the player
local WARM_SHADE, HEAT = RGB(100, 72, 124), RGB(255, 150, 74)
local function acts(look: { [string]: any }): { [string]: { [string]: any } }
	local c, s, d, p = look.calm, look.storm, look.deep, look.pale
	local function row(sun: { number }, amb: Color3, out: Color3, density: number, air: Color3, decay: Color3): { [string]: any }
		return { ClockTime = sun[1], GeographicLatitude = sun[2], Brightness = sun[3], Ambient = amb, OutdoorAmbient = out, ExposureCompensation = 0, Density = density, Color = air, Decay = decay }
	end
	local calm = { 16.2, 41.7, 1.75 }
	local amb, out, air, decay = mul(c, 0.38):Lerp(WARM_SHADE, 0.3), mul(c, 0.5):Lerp(mul(WARM_SHADE, 1.2), 0.3), c:Lerp(WHITE, 0.12), mul(c, 0.86)
	return {
		calm = row(calm, amb, out, 0.22, air, decay),
		-- without its haze, while a new sky comes in: the haze takes a sky's colour half a second late and in one step
		clear = row(calm, amb, out, 0, air, decay),
		-- the storm: bright enough to follow every hand
		storm = row({ 12.7, 70, 1.7 }, mul(s, 0.85):Lerp(mul(p, 0.5), 0.25), mul(s, 1.1):Lerp(mul(p, 0.7), 0.3), 0.27, s:Lerp(p, 0.42), d:Lerp(s, 0.5)),
	}
end
local WADS, PUFFS = 30, 10
local TRIM = true -- a wall, sea or thunderhead with a hole in it = a lens in a new place saw its cut side: false brings the whole pieces back
M.HIGH = 700

local function preload(ids: { string })
	local list = {}
	for _, id in ids do
		table.insert(list, "rbxassetid://" .. id)
	end
	FXKit.load(list)
end

local loaded = false
function M.Prepare()
	if loaded then
		return
	end
	loaded = true
	task.spawn(function()
		preload(SKY.Solar)
		local sets = ReplicatedStorage:FindFirstChild("Assets") and (ReplicatedStorage :: any).Assets:FindFirstChild("FilmSets")
		FXKit.load({ sets and sets:FindFirstChild("CloudTile"), sets and sets:FindFirstChild("LandGold") })
		FXKit.load({ UITheme.asset("vfx_nebula"), UITheme.asset("ui_cloud_bank"), UITheme.asset("tier_storm") }) -- the storm in the pick's clouds
	end)
end

type Piece = { p: BasePart, off: Vector3, k: Vector3, rest: CFrame, at: { [string]: CFrame }, dark: number, sea: boolean }

function M.New(space: CFrame, calm: boolean, look: { [string]: any }): any
	M.Prepare()
	local LOOKS = acts(look)
	local GOLD, STORM, PALE, RIFT, DAY = look.calm, look.storm, look.pale, look.rift, (look.calm :: Color3):Lerp(WHITE, 0.45)
	local HEAD_GOLD, HEAD_STORM, HEAD_FLASH = GOLD:Lerp(mul(STORM, 1.25), 0.42), (look.deep :: Color3):Lerp(STORM, 0.15), (look.bolt :: Color3):Lerp(RIFT, 0.35)
	local FLASH = { Ambient = mul(look.bolt, 0.76), OutdoorAmbient = mul(look.bolt, 0.86), Brightness = 1.6, ExposureCompensation = 0.25 }
	local folder = Instance.new("Folder")
	folder.Name = "FallStage"
	local S: any = { Space = space, Wads = WADS, Puffs = PUFFS }
	local pieces: { Piece } = {}
	local snap = LightingFx.Capture()
	local sky = Lighting:FindFirstChildOfClass("Sky") :: any
	local home: { string } = {}
	if sky then
		for i, f in FACES do
			home[i] = sky["Skybox" .. f]
		end
	end
	local plain = if home[1] then PLAIN[string.match(home[1], "%d+") or ""] else nil
	if plain then
		task.spawn(preload, SKY[plain])
	end

	-- a piece of the set: its middle is `off` from its own origin, which stands at `rest`. `trimmed` = the same piece without the faces no
	-- lens of the film ever sees (tools/art/film_props.py), a third of the set's triangles
	local function piece(name: string, k: Vector3, rest: CFrame, trimmed: string?): Piece?
		local src, off = nil, Vector3.zero
		if TRIM and trimmed then
			src, off = CutsceneArt.FilmCloud(trimmed)
		end
		if not src then
			src, off = CutsceneArt.FilmCloud(name)
		end
		if not src then
			return nil
		end
		local p = src:Clone()
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Size = src.Size * k
		p.Color = GOLD
		-- small soft cubes laid over its great faces (2026-12-29: one bare block filled half a picture): a picture that tiles, tools/film_sets_swap.py
		local sets = ReplicatedStorage:FindFirstChild("Assets") and (ReplicatedStorage :: any).Assets:FindFirstChild("FilmSets")
		local skin = if trimmed and sets then sets:FindFirstChild("CloudTile") else nil
		if skin then
			skin:Clone().Parent = p
		end
		p.Parent = folder
		local it: Piece = { p = p, off = off * k, k = k, rest = rest, at = {}, dark = 0, sea = false }
		p.CFrame = space * rest * CFrame.new(it.off)
		return it
	end
	local walls = 0
	local AWAY = CFrame.new(0, 4000, 4000) -- high up behind the lens: no shot of the film looks there
	-- the walls: five a side, one behind the other
	for _, side in { -1, 1 } do
		for i = 1, 5 do
			local k = Vector3.new(0.98 + 0.05 * (i % 2), 0.82 + 0.07 * ((i * 2 + side) % 3), 0.92)
			local yaw = side * PI / 2
			local z = 150 - 255 * (i - 1) - (if side > 0 then 90 else 0)
			local it = piece(if (i + (side + 1) / 2) % 2 == 0 then "Tower1" else "Tower2", k, CFrame.new(0, -14, z) * CFrame.Angles(0, yaw, 0), "Wall" .. walls + 1)
			if it then
				local front = it.p.Size.Z / 2 - it.off.Z -- its foremost block stands on the canyon's edge
				it.rest = CFrame.new(side * (80 + front), 0, 0) * it.rest
				it.at.canyon = it.rest
				table.insert(pieces, it)
				walls += 1
			end
		end
	end
	local deck: { Piece } = {}
	-- the sea: fine tiles down the middle, twice as large at the sides, three times at the end
	for i, t in { { 0, 0, 300, 1 }, { 0, 0, 0, 1 }, { 0, 0, -300, 1 }, { 0, 0, -600, 1 }, { 0, 0, -900, 1 }, { 0, -30, -1500, 3 },
		{ -450, -15, 150, 2 }, { 450, -15, 150, 2 }, { -450, -15, -450, 2 }, { 450, -15, -450, 2 }, { -450, -15, -1050, 2 }, { 450, -15, -1050, 2 } } do
		local it = piece(if t[4] > 1 then "SeaFar" else "Sea", Vector3.one * t[4], CFrame.new(t[1], t[2], t[3]), "Sea" .. i)
		if it then
			it.sea = true
			it.at.canyon = if t[4] == 2 then AWAY else it.rest -- in the canyon the walls hide the sides
			it.at.fall = it.rest + Vector3.new(0, -330, 450)
			table.insert(pieces, it)
			if t[4] == 2 then -- upside down over the crash plain, its mounds hanging down to 300 studs over the ground
				it.at.plain = CFrame.new(600 * (#deck % 3 - 1), -M.HIGH + 358, if #deck < 3 then 200 else -400) * CFrame.Angles(PI, 0, 0)
				table.insert(deck, it)
			end
		end
	end
	-- two gates of the old sky temple across the canyon
	local golds: { { p: BasePart, at: CFrame } } = {}
	for _, t in { { "Arch", -190 }, { "ArchBroken", -520 } } do
		local it = piece(t[1] :: string, Vector3.one, CFrame.new(0, -6, t[2] :: number))
		if it then
			it.at.canyon = it.rest
			table.insert(pieces, it)
			local gold = BlockFx.Piece(if t[1] == "Arch" then "LandGold" else "LandGoldB") -- its gold stones (tools/art/landing_set.py), laid over the tinted ones
			if gold then
				local g = gold.GlowGold
				g.p.Parent = folder
				table.insert(golds, { p = g.p, at = it.rest * CFrame.new(g.off) })
			end
		end
	end
	local head = piece("Thunderhead", Vector3.one, CFrame.new(0, -20, -1560), "Head1")
	if head then
		head.p.Color = HEAD_GOLD
	end
	local function pool(names: { string }, n: number): { { p: BasePart, w: number, size: Vector3, off: Vector3, k: number } }
		local out = {}
		for i = 1, n do
			local src, off = CutsceneArt.FilmCloud(names[(i - 1) % #names + 1])
			if src then
				local p = src:Clone()
				p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
				p.CFrame = space * AWAY
				p.Parent = folder
				table.insert(out, { p = p, w = src.Size.X, size = src.Size, off = off, k = 1 })
			end
		end
		return out
	end
	local wads, puffs = pool({ "Wad1", "Wad2" }, WADS + 14), pool({ "Puff1", "Puff2" }, PUFFS)
	local function loose(list: any, i: number, cf: CFrame, size: number, color: Color3?)
		local w = list[i]
		if not w then
			return
		end
		local k = size / w.w
		if math.abs(k - w.k) > 0.02 * w.k then
			w.k = k
			w.p.Size = w.size * k
		end
		if color and w.p.Color ~= color then
			w.p.Color = color
		end
		w.p.CFrame = space * cf * CFrame.new(w.off * w.k)
	end
	function S.Wad(i: number, cf: CFrame, size: number, color: Color3?)
		loose(wads, i, cf, size, color)
	end
	function S.Puff(i: number, cf: CFrame, size: number, color: Color3?)
		loose(puffs, i, cf, size, color)
	end
	function S.Wads0(from: number?)
		for i = from or 1, #wads do
			wads[i].p.CFrame = space * AWAY
		end
	end
	function S.Puffs0(color: Color3?) -- with the colour of their next shot: given on screen, a new colour shows frames late
		for _, w in puffs do
			w.p.CFrame = space * AWAY
			if color then
				w.p.Color = color
			end
		end
	end

	-- where everything stands -------------------------------------------------------------------------------------------------
	local layout, layoutZ, deckAt = "none", 0, -1
	local headDark, headRift, flash = 0, 0, 0
	local function headColor()
		if head then
			head.p.Color = HEAD_GOLD:Lerp(HEAD_STORM, headDark):Lerp(RIFT, 0.85 * headRift):Lerp(HEAD_FLASH, math.min(1, flash) * 0.85)
		end
	end
	local moveP, moveC = table.create(32), table.create(32)
	local function arrange()
		table.clear(moveP)
		table.clear(moveC)
		for _, it in pieces do
			local at = it.at[layout] or AWAY
			table.insert(moveP, it.p)
			table.insert(moveC, space * at * CFrame.new(it.off))
		end
		for _, g in golds do
			table.insert(moveP, g.p)
			table.insert(moveC, space * (if layout == "canyon" then g.at else AWAY))
		end
		workspace:BulkMoveTo(moveP, moveC, Enum.BulkMoveMode.FireCFrameChanged)
		if head then
			local at = AWAY
			if layout == "plain" then
				at = CFrame.new(layoutZ * 0.7, -M.HIGH - 60, layoutZ) -- the crash plain's storm, on the left
			elseif layout ~= "none" then
				at = CFrame.new(0, -30, -1560)
			end
			head.p.CFrame = space * at * CFrame.new(head.off)
		end
	end
	function S.Layout(name: string, z: number?)
		layout, layoutZ, deckAt = name, z or 0, -1
		arrange()
		headColor()
		folder.Parent = workspace
	end
	function S.Deck(d: number)
		if d == deckAt or layout ~= "plain" then
			return
		end
		deckAt = d
		for _, it in deck do
			it.p.Color = STORM
			it.p.CFrame = space * (if d > 2600 then AWAY else CFrame.new(0, 0.1 * d, -d) * it.at.plain) * CFrame.new(it.off)
		end
		-- a row of banks under its edge: the painted clouds behind it have gaps and the sky turns slowly, so a blue corner that looked like
		-- a hole came up now here, now there (2026-12-23)
		for i = 0, 3 do
			S.Puff(PUFFS - i, if d > 2600 then AWAY else CFrame.new(880 + 25 * (i % 2), 278 + 5 * i * i - M.HIGH + 0.1 * d, 230 - 210 * i - d) * CFrame.Angles(0, PI / 2 + PI * (i % 2), 0), 390, STORM)
		end
	end
	-- light and sky -------------------------------------------------------------------------------------------------------------
	local shock: ColorCorrectionEffect?, shockLeft = nil, 0
	function S.Rift(k: number)
		if math.abs(k - headRift) > 0.02 or (k ~= headRift and (k == 0 or k == 1)) then
			headRift = k
			headColor()
		end
	end
	function S.Dark(z: number)
		for _, it in pieces do
			local at = it.at[layout]
			if at then
				local k = math.clamp((z - at.Z) / 190 + 0.5, 0, 1)
				if math.abs(k - it.dark) > 0.02 or (k ~= it.dark and (k == 0 or k == 1)) then
					it.dark = k
					it.p.Color = GOLD:Lerp(STORM:Lerp(PALE, 0.62 * math.clamp((-at.Z - 180) / 760, 0, 1)), k)
				end
			end
		end
		local k = math.clamp((z + 1500) / 500, 0, 1)
		if k ~= headDark then
			headDark = k
			headColor()
		end
	end
	function S.Dawn(k: number)
		for _, it in pieces do
			if it.sea then
				it.p.Color = STORM:Lerp(DAY, k * (if math.abs(it.rest.Position.X) < 1 then 1 else 0.35))
			end
		end
	end
	local worn: string? = nil -- the first face of the film's own sky, while it is up
	local fresh, waits = math.huge, false -- seconds since the sky was changed; the plain's haze waits for its colour
	function S.Sky(name: string?)
		local ids = SKY[name or plain or ""]
		local before = worn
		worn = if ids then "rbxassetid://" .. ids[1] else nil
		if worn ~= before then
			fresh = 0
		end
		if sky then
			for i, f in FACES do
				sky["Skybox" .. f] = if ids then "rbxassetid://" .. ids[i] else home[i]
			end
		end
	end
	local air = Lighting:FindFirstChildOfClass("Atmosphere") :: any
	local from: { [string]: any }, now: { [string]: any }, goal: { [string]: any }? = {}, {}, nil
	local lt, ldur, held = 1, 1, false
	local age = 0 -- the haze takes its colour from the sky, and a new sky needs 1.3 s to reach it: until then there is none
	local L: any = Lighting
	local lat = L.GeographicLatitude -- LightingFx does not know it
	-- the short cut and a skip change to the plain's sky and light in one step: no haze there until that sky has coloured it (1.3 s)
	function S.Haze(dt: number)
		fresh += dt
		if waits and air then
			local k = math.clamp((fresh - 1.3) / 0.4, 0, 1)
			air.Density, waits = snap.AtmosphereDensity * k, k < 1
		end
	end
	function S.Light(name: string?, seconds: number)
		if not name then
			goal, flash = nil, 0
			if held then
				held = false
				LightingFx.SuspendClockHold(false, 0)
			end
			LightingFx.TweenTo(snap, 0)
			L.GeographicLatitude = lat
			waits = fresh < 1.3
			S.Haze(0)
			return
		end
		waits = false
		LightingFx.Cancel()
		if not held then
			held = true
			LightingFx.SuspendClockHold(true, 0)
		end
		if not goal then
			now = { ClockTime = L.ClockTime, GeographicLatitude = L.GeographicLatitude, Brightness = L.Brightness, Ambient = L.Ambient, OutdoorAmbient = L.OutdoorAmbient, ExposureCompensation = L.ExposureCompensation,
				Density = if air then air.Density else 0, Color = if air then air.Color else WHITE, Decay = if air then air.Decay else WHITE }
		end
		from, goal, lt, ldur = table.clone(now), LOOKS[name], 0, math.max(seconds, 0.001)
	end
	function S.Flash(k: number)
		if not calm then
			flash = math.max(flash, k)
		end
	end
	local function light(dt: number)
		local g = goal
		if not g then
			return
		end
		local clear = math.clamp((math.min(age, fresh) - 1.3) / 0.4, 0, 1) -- fresh too: the storm's new sky left the old one's orange in it, all brown (2026-12-23)
		age += dt
		if lt >= ldur and flash <= 0 and clear >= 1 then
			return
		end
		lt += dt
		local u = math.clamp(lt / ldur, 0, 1)
		u = u * u * (3 - 2 * u)
		local f = if shock then 0 else flash -- lightning waits for the blow's own frame: both at once left nothing but white (2026-12-23)
		if not shock then
			flash = if flash < 0.02 then 0 else flash * math.exp(-dt * 8.5)
		end
		for k, v in g do
			local a = from[k]
			local x = if typeof(v) == "Color3" then a:Lerp(v, u) else a + (v - a) * u
			now[k] = x
			local add = (FLASH :: any)[k]
			if add and f > 0 then
				x = if typeof(x) == "Color3" then x:Lerp(add, 0.75 * f) else x + add * f
			end
			if k == "Density" or k == "Color" or k == "Decay" then
				if air then
					air[k] = if k == "Density" then x * clear else x
				end
			else
				L[k] = x
			end
		end
		if f > 0 then
			headColor()
		end
	end

	-- the crash: warm light on everything, not only within a lamp's 60 studs; and the one frame without colour
	local homeAmb, homeOut, heat = L.Ambient, L.OutdoorAmbient, 0
	function S.Heat(k: number)
		if goal or k == heat then
			return
		end
		heat = k
		L.Ambient, L.OutdoorAmbient = homeAmb:Lerp(HEAT, 0.6 * k), homeOut:Lerp(HEAT, 0.6 * k)
	end
	function S.Shock(seconds: number)
		if calm then
			return
		end
		if not shock then
			local e = Instance.new("ColorCorrectionEffect")
			local o: Color3 = L.OutdoorAmbient
			e.Name, e.Saturation, e.Contrast = "FallShock", -1, 0.9
			e.Brightness = -0.9 * math.max(0.21 * o.R + 0.72 * o.G + 0.07 * o.B - 0.4, 0) -- in a bright section all of it went white (Olympus, 2026-12-23)
			e.Parent = Lighting
			shock = e
		end
		shockLeft = seconds
	end

	-- weather: boxes that travel with the camera ---------------------------------------------------------------------------------
	local rain: ParticleEmitter? = nil
	local streaks: { { p: Part, e: ParticleEmitter, off: CFrame } } = {}
	local rainBox: Part? = nil
	local function box(size: Vector3): Part
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Transparency, p.Size = 1, size
		p.CFrame = space * AWAY
		p.Parent = folder
		return p
	end
	local function emitter(p: Part, image: string, o: any): ParticleEmitter
		local e = Instance.new("ParticleEmitter")
		e.Texture = image
		e.Color, e.Size, e.Transparency = ColorSequence.new(o.Color), o.Size, o.Alpha
		e.Lifetime, e.Speed = o.Life, o.Speed
		e.LightEmission, e.LightInfluence = 0.7, 0
		e.SpreadAngle, e.Rotation = Vector2.zero, NumberRange.new(-90) -- the picture stands upright, head on top; the way of flight is a particle's x
		e.Orientation = Enum.ParticleOrientation.VelocityParallel
		e.EmissionDirection, e.LockedToPart, e.Rate = o.Face, true, 0
		e.Parent = p
		return e
	end
	-- lightning: a white-hot thread with real bends and branches in a glow of the storm's colour (Pets/RevealBolt), a flash where it strikes;
	-- seen twice within a third of a second. Three strokes that take turns
	local hue, sat = (look.bolt :: Color3):ToHSV()
	local VIVID = Color3.fromHSV(hue, math.clamp(2.6 * sat + 0.15, 0, 0.85), 1)
	local bolts: { { hold: Part, foot: Part, b: any, halo: any, t: number } } = {}
	local boltNo = 0
	if not calm then
		for i = 1, 3 do
			local hold, foot = box(Vector3.one * 0.2), box(Vector3.one * 0.2)
			local b = RevealBolt.New(hold, { Links = 11, Forks = 4 })
			b.Color(VIVID)
			local halo = Shine.Halo(foot, { Color = VIVID, Star = true, Alpha = 0.9 })
			halo.Show(0)
			bolts[i] = { hold = hold, foot = foot, b = b, halo = halo, t = 1 }
		end
	end
	function S.Bolt(a: Vector3, b: Vector3, width: number)
		if #bolts == 0 then
			return
		end
		boltNo = boltNo % #bolts + 1
		local o, mid, cam = bolts[boltNo], (a + b) / 2, workspace.CurrentCamera
		o.hold.CFrame, o.foot.CFrame, o.t = space * CFrame.new(mid), space * CFrame.new(b), 0
		o.b.At(a - mid, b - mid, 0.5 * width, if cam then space:PointToObjectSpace(cam.CFrame.Position) - mid else nil)
		o.halo.Size(20 * width)
	end
	function S.Bolts0() -- none left standing when the film ends or is skipped
		for _, o in bolts do
			o.t = 1
			o.b.Show(0)
			o.halo.Show(0)
		end
	end
	local function flicker(dt: number)
		for _, o in bolts do
			if o.t < 1 then
				o.t = if o.t > 0.34 then 1 else o.t + dt
				local k = if o.t < 0.06 then 1 elseif o.t < 0.09 then 0 else 1 - math.clamp((o.t - 0.2) / 0.13, 0, 1)
				o.b.Show(k)
				o.halo.Show(k * math.clamp(1.4 - 5 * o.t, 0, 1))
			end
		end
	end
	local line = UITheme.asset("vfx_speedline")
	if line then
		local b = box(Vector3.new(70, 1, 70))
		rainBox = b
		rain = emitter(b, line, { Color = PALE:Lerp(WHITE, 0.45), Size = NumberSequence.new(4.6), Alpha = NumberSequence.new(0.5), Life = NumberRange.new(0.45, 0.55), Speed = NumberRange.new(110, 130), Face = Enum.NormalId.Bottom })
	end
	if line and not calm then
		-- four slabs round the camera's axis, 90 studs ahead, blowing back past the lens
		for _, q in { { 0, 17, 60, 16 }, { 0, -17, 60, 16 }, { 24, 0, 18, 22 }, { -24, 0, 18, 22 } } do
			local b = box(Vector3.new(q[3], q[4], 1))
			table.insert(streaks, { p = b, off = CFrame.new(q[1], q[2], -90), e = emitter(b, line, { Color = PALE:Lerp(WHITE, 0.6), Size = NumberSequence.new(13),
				Alpha = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.45), NumberSequenceKeypoint.new(1, 0.7) }),
				Life = NumberRange.new(0.38, 0.46), Speed = NumberRange.new(230, 270), Face = Enum.NormalId.Back }) })
		end
	end
	function S.Rain(rate: number)
		if rain then
			rain.Rate = 170 * rate * (if calm then 0.4 else 1)
		end
	end
	function S.Streaks(rate: number)
		for _, s in streaks do
			s.e.Rate = 26 * rate
		end
	end

	function S.Step(dt: number, eye: CFrame?)
		S.Haze(dt)
		light(dt)
		flicker(dt)
		if shock then
			shockLeft -= dt
			if shockLeft <= 0 then
				shock:Destroy()
				shock = nil
			end
		end
		if rain and rain.Rate == 0 then
			rain:Clear() -- it ends on a cut: the last drops, and those of the frame after, fell through the next shot's sun
		end
		if eye then
			if rainBox then
				rainBox.CFrame = CFrame.new(eye.Position + eye.LookVector * Vector3.new(26, 0, 26) + Vector3.new(0, 28, 0))
			end
			for _, s in streaks do
				s.p.CFrame = eye * s.off
			end
		end
	end
	local gone = false
	function S.Destroy()
		if gone then
			return
		end
		gone = true
		if worn and sky and sky.SkyboxBk == worn then -- else the hub has its sky up by now
			for i, f in FACES do
				sky["Skybox" .. f] = home[i]
			end
		end
		S.Heat(0)
		if goal then
			S.Light(nil, 0)
		end
		S.Haze(9)
		if shock then
			shock:Destroy()
		end
		folder:Destroy()
	end
	return S
end

return M
