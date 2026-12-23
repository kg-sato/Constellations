--!strict
-- FallStage (2026-12-21, docs/FILM_PLAN.md film 1): the set, the skies and the light of the fall film. A storm canyon 900 studs
-- long: two walls of cloud 160 studs apart and 220 high over a cloud sea, a thunderhead 1,400 studs wide at its end. The pieces are
-- built of blocks (tools/art/film_clouds.py, ReplicatedStorage.Assets.Cutscene.FilmClouds); without them the film plays in open sky.
-- Client-local, anchored, no collision, no shadow, gone with the film.
-- Space: x across, y up from the sea's middle height, -Z down the canyon to the thunderhead.
--   Prepare()                  during the flight: loads the two skies
--   New(space, calm) -> S      builds the set
--   S.Layout(name, z?)         "canyon" (the walls close), "gap" (the +X wall broken open at its near end: the evening behind), "arena" (they open round the monster in front of z), "side" (the near
--                              wall gone, for a camera at -X), "fall" (a second cloud sea 330 studs under the first, no walls),
--                              "plain" (the storm's thunderhead on the crash plain's horizon at z, its underside over the plain), "none"
--   S.Deck(d)                  that underside, d studs on its way off over the horizon
--   HIGH                       studs from the crash plain (WakeSets) up to this space's origin
--   S.Sky(name?)               "Solar", "Storm"; nil = the crash plain's: the section's own, or its sky in blocks (PLAIN)
--   S.Light(name?, seconds)    a row of LOOKS; nil = the section's own light at once
--   S.Dark(z)                  the storm's shadow has come up the canyon as far as z: the clouds beyond it are storm
--   S.Dawn(k)                  daylight from below through the storm's sea, 0..1, strongest in the middle (the fall)
--   S.Tone(color)              the walls' colour from now on (behind the hand, which is as dark as they are)
--   S.Shade(z?, alpha)         the shadow's own edge at z: a dark sheet over the sea; nil hides it
--   S.Flash(k)                 lightning, 0..1: the light and the thunderhead, gone in a third of a second
--   S.Bolt(a, b, width)        a bolt of it from a down to b
--   S.Push(k)                  the roar: the walls pushed apart, 0..1
--   S.Swell(k)                 the thunderhead rises and comes nearer, 0..1
--   S.Wad(i, cf, size, color?) loose cloud i (1..S.Wads) at a stage CFrame, `size` studs wide;  S.Wads0(from?) hides them (from i on)
--   S.Puff(i, cf, size, color?)   the same for the long flat ones (1..S.Puffs)
--   S.Rain(rate), S.Streaks(rate)    0..1: rain round the camera, streaks rushing past it
--   S.Step(dt, eye)            every frame; eye = the camera's CFrame in the world
--   S.Destroy()                the set gone, the section's sky and light back
local ContentProvider = game:GetService("ContentProvider")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Client = (script.Parent :: Instance).Parent :: Instance
local LightingFx = require(Client:WaitForChild("Flight"):WaitForChild("LightingFx") :: ModuleScript) :: any
local CutsceneArt = require((script.Parent :: Instance):WaitForChild("CutsceneArt", 10) :: ModuleScript) :: any
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any

local M = {}

local RGB = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local PI = math.pi
local FACES = { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" }
-- the event skies (Flight/EventSky.luau SKYBOX): the golden hour and the storm
local SKY: { [string]: { string } } = {
	Solar = { "124466990131462", "109795172041738", "128011750037912", "105912992470724", "89453489092793", "131175105331759" },
	Storm = { "76519367656828", "122401322526615", "78103545226863", "87901393993714", "133084166286673", "81009579959682" },
	Morning = { "94969183914307", "139980563190151", "109229221167257", "93418218576837", "134675997450835", "139026259942827" },
}
-- over the crash plain: the sky of section 1 has painted round clouds, here the film's blocks stand in it (as Cine/Sets)
local PLAIN = { ["102646584301247"] = "Morning" }
-- the light of each act; the clouds' own colours are GOLD and STORM below. GeographicLatitude and ClockTime place the sun: in the
-- storm it stands high in front of the monster's face, which looks to +Z
local LOOKS: { [string]: { [string]: any } } = {
	gold = { ClockTime = 16.2, GeographicLatitude = 41.7, Brightness = 1.75, Ambient = RGB(96, 74, 96), OutdoorAmbient = RGB(128, 96, 118), ExposureCompensation = 0,
		Density = 0.22, Color = RGB(255, 220, 182), Decay = RGB(240, 170, 130) },
	storm = { ClockTime = 12.7, GeographicLatitude = 70, Brightness = 1.5, Ambient = RGB(88, 70, 112), OutdoorAmbient = RGB(118, 98, 150), ExposureCompensation = 0,
		Density = 0.3, Color = RGB(122, 104, 164), Decay = RGB(70, 54, 108) },
	-- the storm with hardly any sun: after a cut the sun lights what is near without its shadows for half a second
	still = { ClockTime = 12.7, GeographicLatitude = 70, Brightness = 0.3, Ambient = RGB(104, 86, 132), OutdoorAmbient = RGB(134, 114, 168), ExposureCompensation = 0,
		Density = 0.3, Color = RGB(122, 104, 164), Decay = RGB(70, 54, 108) },
	-- before the monster shows: his shape only just against the thunderhead
	dread = { ClockTime = 12.7, GeographicLatitude = 70, Brightness = 0.35, Ambient = RGB(58, 48, 84), OutdoorAmbient = RGB(76, 64, 110), ExposureCompensation = 0,
		Density = 0.34, Color = RGB(84, 70, 124), Decay = RGB(48, 38, 82) },
}
-- the gold without its haze, while a new sky comes in: the haze takes a sky's colour half a second late and in one step
LOOKS.clear = table.clone(LOOKS.gold)
LOOKS.clear.Density = 0
local FLASH = { Ambient = RGB(190, 186, 250), OutdoorAmbient = RGB(214, 210, 255), Brightness = 1.6, ExposureCompensation = 0.25 }
local GOLD, STORM, BOLT, DAY = RGB(252, 210, 164), RGB(98, 86, 140), RGB(236, 228, 255), RGB(212, 224, 255)
local HEAD_GOLD, HEAD_STORM, HEAD_FLASH = RGB(196, 176, 196), RGB(58, 50, 98), RGB(196, 194, 255)
local WADS, PUFFS = 30, 10
M.HIGH = 700

local function preload(ids: { string })
	local list = {}
	for _, id in ids do
		table.insert(list, "rbxassetid://" .. id)
	end
	pcall(function()
		ContentProvider:PreloadAsync(list)
	end)
end

local loaded = false
function M.Prepare()
	if loaded then
		return
	end
	loaded = true
	task.spawn(function()
		preload(SKY.Solar)
		preload(SKY.Storm)
		pcall(function() -- the cover sheet's billows, the storm in the pick's clouds
			ContentProvider:PreloadAsync({ UITheme.asset("vfx_nebula"), UITheme.asset("ui_cloud_bank"), UITheme.asset("tier_storm") })
		end)
	end)
end

type Piece = { p: BasePart, off: Vector3, k: Vector3, rest: CFrame, at: { [string]: CFrame }, dark: number, sea: boolean }

function M.New(space: CFrame, calm: boolean): any
	M.Prepare()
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

	-- a piece of the set: its middle is `off` from its own origin, which stands at `rest`
	local function piece(name: string, k: Vector3, rest: CFrame): Piece?
		local src, off = CutsceneArt.FilmCloud(name)
		if not src then
			return nil
		end
		local p = src:Clone()
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Size = src.Size * k
		p.Color = GOLD
		p.Parent = folder
		local it: Piece = { p = p, off = off * k, k = k, rest = rest, at = {}, dark = 0, sea = false }
		p.CFrame = space * rest * CFrame.new(it.off)
		return it
	end
	local walls: { { it: Piece, side: number } } = {}
	local AWAY = CFrame.new(0, -4000, 0)
	-- the walls: five a side, one behind the other; in the arena they stand wide apart round the monster and look at the player
	local ARENA = { { 150, 60, 0 }, { 250, -130, 14 }, { 345, -340, 34 }, { 480, -570, 48 }, { 600, -820, 62 } }
	for _, side in { -1, 1 } do
		for i = 1, 5 do
			local k = Vector3.new(0.98 + 0.05 * (i % 2), 0.82 + 0.07 * ((i * 2 + side) % 3), 0.92)
			local yaw = side * PI / 2
			local z = 150 - 255 * (i - 1) - (if side > 0 then 90 else 0)
			local it = piece(if (i + (side + 1) / 2) % 2 == 0 then "Tower1" else "Tower2", k, CFrame.new(0, -14, z) * CFrame.Angles(0, yaw, 0))
			if it then
				local front = it.p.Size.Z / 2 - it.off.Z -- its foremost block stands on the canyon's edge
				it.rest = CFrame.new(side * (80 + front), 0, 0) * it.rest
				it.at.canyon = it.rest
				it.at.side = if side < 0 then AWAY else it.rest
				it.at.gap = if side > 0 and i <= 2 then CFrame.new(({ 330, 500 })[i], 0, ({ 60, 150 })[i]) * it.rest else it.rest
				local a = ARENA[i]
				it.at.arena = CFrame.new(side * (a[1] - 40 + front), -14, a[2]) * CFrame.Angles(0, yaw - side * math.rad(a[3]), 0)
				table.insert(pieces, it)
				table.insert(walls, { it = it, side = side })
			end
		end
	end
	local deck: { Piece } = {}
	-- the sea: fine tiles down the middle, twice as large at the sides, three times at the end
	for _, t in { { 0, 0, 300, 1 }, { 0, 0, 0, 1 }, { 0, 0, -300, 1 }, { 0, 0, -600, 1 }, { 0, 0, -900, 1 }, { 0, -30, -1500, 3 },
		{ -450, -15, 150, 2 }, { 450, -15, 150, 2 }, { -450, -15, -450, 2 }, { 450, -15, -450, 2 }, { -450, -15, -1050, 2 }, { 450, -15, -1050, 2 } } do
		local it = piece(if t[4] > 1 then "SeaFar" else "Sea", Vector3.one * t[4], CFrame.new(t[1], t[2], t[3]))
		if it then
			it.sea = true
			it.at.canyon, it.at.arena, it.at.side, it.at.gap = if t[4] == 2 then AWAY else it.rest, it.rest, it.rest, it.rest -- in the canyon the walls hide the sides
			it.at.fall = it.rest + Vector3.new(0, -330, 450)
			table.insert(pieces, it)
			if t[4] == 2 then -- upside down over the crash plain, its mounds hanging down to 300 studs over the ground
				it.at.plain = CFrame.new(600 * (#deck % 3 - 1), -M.HIGH + 358, if #deck < 3 then 200 else -400) * CFrame.Angles(PI, 0, 0)
				table.insert(deck, it)
			end
		end
	end
	-- two gates of the old sky temple across the canyon; past the break in its wall the first stands out on the sea
	for _, t in { { "Arch", -190 }, { "ArchBroken", -520 } } do
		local it = piece(t[1] :: string, Vector3.one, CFrame.new(0, -6, t[2] :: number))
		if it then
			it.at.canyon = it.rest
			it.at.gap = if t[1] == "Arch" then CFrame.new(230, -10, 230) * CFrame.Angles(0, math.rad(33), 0) else it.rest
			table.insert(pieces, it)
		end
	end
	local head = piece("Thunderhead", Vector3.one, CFrame.new(0, -20, -1560))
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
	local wads, puffs = pool({ "Wad1", "Wad2" }, WADS), pool({ "Puff1", "Puff2" }, PUFFS)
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

	-- the storm's shadow on the sea: a dark sheet with three thinner strips as its edge, hidden once it has passed
	local shade: { Part } = {}
	for i = 0, 3 do
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Material = Enum.Material.SmoothPlastic
		p.Color = RGB(34, 26, 62)
		p.Size = if i == 0 then Vector3.new(1000, 1, 1400) else Vector3.new(1000, 1, 34)
		p.Transparency = 1
		p.CFrame = space * AWAY
		p.Parent = folder
		shade[i + 1] = p
	end

	-- where everything stands -------------------------------------------------------------------------------------------------
	local layout, layoutZ, push, swell, deckAt = "none", 0, 0, 0, -1
	local moveP, moveC = table.create(32), table.create(32)
	local function arrange()
		table.clear(moveP)
		table.clear(moveC)
		for _, it in pieces do
			local at = it.at[layout] or AWAY
			if layout == "arena" and not it.sea then
				at = CFrame.new(0, 0, layoutZ) * at
			end
			table.insert(moveP, it.p)
			table.insert(moveC, space * at * CFrame.new(it.off))
		end
		workspace:BulkMoveTo(moveP, moveC, Enum.BulkMoveMode.FireCFrameChanged)
		if push > 0 then
			for _, w in walls do
				w.it.p.CFrame += space:VectorToWorldSpace(Vector3.new(w.side * 34 * push, 10 * push, 0))
			end
		end
		if head then
			local at = AWAY
			if layout == "plain" then
				at = CFrame.new(layoutZ * 0.7, -M.HIGH - 60, layoutZ) -- the crash plain's storm: on the left, its slope ends behind the monster
			elseif layout ~= "none" then
				at = CFrame.new(0, -30 + 70 * swell, -1560 + 260 * swell + (if layout == "arena" then layoutZ else 0))
			end
			local k = 1 + 0.12 * swell
			head.p.Size = (head.p.Size / head.k.X) * k
			head.k = Vector3.one * k
			head.p.CFrame = space * at * CFrame.new(head.off * k)
		end
	end
	function S.Layout(name: string, z: number?)
		layout, layoutZ, push, deckAt = name, z or 0, 0, -1
		arrange()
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
	end
	function S.Push(k: number)
		if math.abs(k - push) > 0.01 then
			push = k
			arrange()
		end
	end
	function S.Swell(k: number)
		if math.abs(k - swell) > 0.01 then
			swell = k
			arrange()
		end
	end

	-- light and sky -------------------------------------------------------------------------------------------------------------
	local headDark, flash = 0, 0
	local function headColor()
		if head then
			head.p.Color = HEAD_GOLD:Lerp(HEAD_STORM, headDark):Lerp(HEAD_FLASH, math.min(1, flash) * 0.85)
		end
	end
	function S.Dark(z: number)
		for _, it in pieces do
			local at = it.at[layout]
			if at then
				local k = math.clamp((z - at.Z) / 190 + 0.5, 0, 1)
				if math.abs(k - it.dark) > 0.02 or (k ~= it.dark and (k == 0 or k == 1)) then
					it.dark = k
					it.p.Color = GOLD:Lerp(STORM, k)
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
	function S.Tone(color: Color3)
		for _, w in walls do
			w.it.p.Color = color
		end
	end
	-- the sheet: its edge at z, seen until it has gone past `gone`
	function S.Shade(z: number?, alpha: number)
		for i, p in shade do
			p.Transparency = if z then 1 - alpha * ({ 0.62, 0.46, 0.3, 0.15 })[i] else 1
			p.CFrame = space * (if z then CFrame.new(0, 27, if i == 1 then z - 700 else z + 34 * (i - 2) + 17) else AWAY)
		end
	end
	local worn: string? = nil -- the first face of the film's own sky, while it is up
	function S.Sky(name: string?)
		local ids = SKY[name or plain or ""]
		worn = if ids then "rbxassetid://" .. ids[1] else nil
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
	function S.Light(name: string?, seconds: number)
		if not name then
			goal, flash = nil, 0
			if held then
				held = false
				LightingFx.SuspendClockHold(false, 0)
			end
			LightingFx.TweenTo(snap, 0)
			L.GeographicLatitude = lat
			return
		end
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
		local clear = if age < 1.7 then math.clamp((age - 1.3) / 0.4, 0, 1) else 1
		age += dt
		if lt >= ldur and flash <= 0 and clear >= 1 then
			return
		end
		lt += dt
		local u = math.clamp(lt / ldur, 0, 1)
		u = u * u * (3 - 2 * u)
		local f = flash
		flash = if flash < 0.02 then 0 else flash * math.exp(-dt * 8.5)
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
	-- lightning: a jagged path with two side arms, seen twice within a third of a second
	local rng = Random.new()
	local bolts: { { parts: { Part }, t: number } } = {}
	function S.Bolt(a: Vector3, b: Vector3, width: number)
		if calm then
			return
		end
		local parts: { Part } = {}
		local function arm(p0: Vector3, p1: Vector3, n: number, w0: number, w1: number): { Vector3 }
			local jag, at = 0.42 * (p1 - p0).Magnitude / n, { p0 }
			for i = 1, n do
				local q = if i == n then p1 else p0:Lerp(p1, i / n) + Vector3.new(rng:NextNumber(-jag, jag), rng:NextNumber(-jag, jag) * 0.4, rng:NextNumber(-jag, jag) * 0.5)
				local w = w0 + (w1 - w0) * i / n
				local p = box(Vector3.new(w, w, (q - at[i]).Magnitude + 0.5 * w))
				p.Material, p.Color, p.Transparency = Enum.Material.Neon, BOLT, 0
				p.CFrame = space * CFrame.lookAt((at[i] + q) / 2, q)
				table.insert(parts, p)
				at[i + 1] = q
			end
			return at
		end
		local at = arm(a, b, 9, width, 0.7 * width)
		for _, i in { 4, 6 } do
			arm(at[i], at[i] + Vector3.new(rng:NextNumber(-1, 1), -1.1, rng:NextNumber(-0.5, 0.5)) * 0.2 * (b - a).Magnitude, 4, 0.5 * width, 0.15 * width)
		end
		table.insert(bolts, { parts = parts, t = 0 })
	end
	function S.Bolts0() -- none left standing when the film ends or is skipped
		for _, o in bolts do
			for _, p in o.parts do
				p:Destroy()
			end
		end
		table.clear(bolts)
	end
	local function flicker(dt: number)
		for i = #bolts, 1, -1 do
			local o = bolts[i]
			o.t += dt
			local over = o.t > 0.32
			for _, p in o.parts do
				if over then
					p:Destroy()
				else
					p.Transparency = if o.t < 0.06 then 0 elseif o.t < 0.1 then 1 else math.clamp((o.t - 0.22) / 0.1, 0, 1)
				end
			end
			if over then
				table.remove(bolts, i)
			end
		end
	end
	local line = UITheme.asset("vfx_speedline")
	if line then
		local b = box(Vector3.new(70, 1, 70))
		rainBox = b
		rain = emitter(b, line, { Color = RGB(196, 200, 255), Size = NumberSequence.new(4.6), Alpha = NumberSequence.new(0.5), Life = NumberRange.new(0.45, 0.55), Speed = NumberRange.new(110, 130), Face = Enum.NormalId.Bottom })
	end
	if line and not calm then
		-- four slabs round the camera's axis, 90 studs ahead, blowing back past the lens
		for _, q in { { 0, 17, 60, 16 }, { 0, -17, 60, 16 }, { 24, 0, 18, 22 }, { -24, 0, 18, 22 } } do
			local b = box(Vector3.new(q[3], q[4], 1))
			table.insert(streaks, { p = b, off = CFrame.new(q[1], q[2], -90), e = emitter(b, line, { Color = RGB(214, 214, 255), Size = NumberSequence.new(13),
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
		light(dt)
		flicker(dt)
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
		if goal then
			S.Light(nil, 0)
		end
		folder:Destroy()
	end
	return S
end

return M
