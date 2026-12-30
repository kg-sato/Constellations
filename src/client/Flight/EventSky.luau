--!strict
-- EventSky (client, started by CorridorVFXClient): the Major Sky Event look (REF-022 Solar, REF-023 Zeus Storm,
-- REF-024 Eclipse; Frost, 2026-12-24, docs/FROSTFALL.md: Boreas' visit, a bright icy day under northern lights). While WorldEventUpdate says an event is active, the client swaps the Sky to that event's skybox
-- (tools/section_sky.py, clouds of blocks since 2026-12-22: a burning golden-hour sky with its sun /
-- a vault of thunderheads lit from inside / the black sun with its corona between violet cloud banks), hides the engine sun and moon and holds an afternoon clock and the
-- event's own haze colours through LightingFx (night zones would black the skybox out, and a zone's tinted haze
-- washed it out near the horizon), behind a short exposure dip; a client-local ColorCorrectionEffect "EventTint"
-- grades the world to match. All of it goes back when the event ends. Zeus Storm adds a sky flash with a cyan
-- lightning bolt ahead every 3-8 s (both off with ReducedMotion). Apart from those two holds it never touches the
-- Lighting / Atmosphere values LightingFx tweens per zone.
-- Day 4: the same module also owns the section skies. Every section has its own skybox (tools/section_sky.py; since
-- 2026-12-22 clouds, ground and planets of blocks, the owner: "Make sure that the artstyle for everything is the same"),
-- its own colour grade and an afternoon clock of its own; the hub wears section 1's. SetSection(zoneId) swaps them behind a
-- short bright flash at the gate (a dip on the way back to the hub). A running sky event still wins: the section
-- look waits under it and returns when the event ends. The next section's faces are preloaded on entry.
-- Day 8 (Flight/FXKit): once vfx_bolt is uploaded the Zeus Storm strike is drawn as crawling bolt-textured Beams on one
-- anchor (a soft vfx_beam_soft glow sleeve on the trunk, a vfx_flare bloom in the cloud it falls from) instead of
-- 40-60 Neon parts; same geometry, same double flicker. While the id is nil the Neon bolt runs as before.
-- 2026-12-21 (owner: "remake most if not all of the animations"): an event comes in through Flight/EventArrival, which calls
-- for the swap at its hit; the dip is for Reduced Motion, late joiners and the way back. In the hub it is a
-- film (Cine/EventFilm). Any other film has a sky of its own, so a change waits for its end.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local LightingFx = require(script.Parent:WaitForChild("LightingFx", 10) :: ModuleScript)
local FXKit = require(script.Parent:WaitForChild("FXKit", 10) :: ModuleScript) :: any
local SkyMotion = require(script.Parent:WaitForChild("SkyMotion", 10) :: ModuleScript) :: any
local EventArrival = require(script.Parent:WaitForChild("EventArrival", 10) :: ModuleScript) :: any

local EventSky = {}

local NEUTRAL = { TintColor = Color3.new(1, 1, 1), Brightness = 0, Contrast = 0, Saturation = 0 }
local LOOKS: { [string]: { [string]: any } } = {
	Solar = { TintColor = Color3.fromRGB(255, 224, 184), Brightness = -0.03, Contrast = 0.12, Saturation = 0 },
	Storm = { TintColor = Color3.fromRGB(206, 212, 255), Brightness = -0.1, Contrast = 0.17, Saturation = -0.02 },
	Eclipse = { TintColor = Color3.fromRGB(210, 170, 255), Brightness = -0.16, Contrast = 0.18, Saturation = 0.1 },
	Frost = { TintColor = Color3.fromRGB(236, 244, 255), Brightness = -0.05, Contrast = 0.07, Saturation = 0.04 },
}
-- haze colours matched to each painting's horizon, and thin: a zone's own haze washed the sky and the land out
local ATMO: { [string]: { [string]: any } } = {
	Solar = { AtmosphereColor = Color3.fromRGB(255, 186, 108), AtmosphereDecay = Color3.fromRGB(222, 112, 56), AtmosphereDensity = 0.16 },
	Storm = { AtmosphereColor = Color3.fromRGB(84, 88, 172), AtmosphereDecay = Color3.fromRGB(44, 42, 116), AtmosphereDensity = 0.18 },
	Eclipse = { AtmosphereColor = Color3.fromRGB(222, 112, 214), AtmosphereDecay = Color3.fromRGB(140, 60, 190), AtmosphereDensity = 0.12 },
	Frost = { AtmosphereColor = Color3.fromRGB(196, 220, 250), AtmosphereDecay = Color3.fromRGB(140, 184, 236), AtmosphereDensity = 0.1 },
}
local FACES = { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" }
-- assets/sky_events (tools/section_sky.py; Image ids logged in assets/uploads.json); order Bk Dn Ft Lf Rt Up
local SKYBOX: { [string]: { string } } = {
	Solar = { "135113879015412", "85104697241132", "85929242430449", "90495922269016", "103584616939325", "119579025973269" },
	Storm = { "79335792107528", "132464734314032", "109473956085059", "107322670670947", "102150363985612", "133554378300535" },
	Eclipse = { "130262039824717", "110775868425458", "96953798254481", "89876374011907", "113522414045294", "134604602530246" },
	Frost = { "107672225048935", "101273097774192", "108125310366230", "115439165509789", "119637006806596", "119726037394286" },
}
-- Day 4 section skies (tools/section_sky.py, uploaded by tools/section_sky_upload.py; ids in assets/uploads.json);
-- order Bk Dn Ft Lf Rt Up. Clock: every custom skybox needs a daytime clock (the engine darkens it at night), so each
-- section holds its own afternoon hour for a different sun angle. Look = the colour grade over the zone's lighting.
local SECTIONS: { { Name: string, Sky: { string }, Clock: number, Look: { [string]: any } } } = {
	{ Name = "BreezeValley", Clock = 13.5, Look = { TintColor = Color3.fromRGB(255, 255, 255), Brightness = 0, Contrast = 0.02, Saturation = 0.06 },
		Sky = { "131690537424356", "140414775412101", "116090341818241", "106067600926606", "77712269256846", "127554743365544" } },
	{ Name = "RainbowCloudlands", Clock = 14.5, Look = { TintColor = Color3.fromRGB(255, 246, 252), Brightness = 0.02, Contrast = 0.02, Saturation = 0.1 },
		Sky = { "99252007787111", "79369626158513", "119750385632262", "91753035817803", "95593985809856", "89841749822734" } },
	{ Name = "ThunderSpire", Clock = 15.5, Look = { TintColor = Color3.fromRGB(244, 246, 255), Brightness = 0, Contrast = 0.1, Saturation = 0 },
		Sky = { "87960461994465", "108934467482555", "78593844977199", "138752133105746", "77962300202025", "110497976601912" } },
	{ Name = "StarlightOrbit", Clock = 12, Look = { TintColor = Color3.fromRGB(224, 232, 255), Brightness = -0.02, Contrast = 0.1, Saturation = 0.04 },
		Sky = { "139715925414616", "123945138277297", "94022188178205", "93804296172355", "108877999143311", "72642735739392" } },
	{ Name = "LunarCrater", Clock = 10.5, Look = { TintColor = Color3.fromRGB(248, 248, 255), Brightness = 0, Contrast = 0.1, Saturation = 0 },
		Sky = { "70702829844126", "83465928597667", "94843145047439", "93097677591902", "98175553013145", "88414355294124" } },
	{ Name = "ZodiacNebula", Clock = 15, Look = { TintColor = Color3.fromRGB(246, 226, 255), Brightness = -0.02, Contrast = 0.1, Saturation = 0.12 },
		Sky = { "108729495086346", "135662973678469", "70817470537503", "98978660238568", "95172885940524", "125877135014798" } },
	-- Day 16: sections 7-9 (tools/section_sky.py)
	{ Name = "MarsMagmaCore", Clock = 16.5, Look = { TintColor = Color3.fromRGB(255, 244, 236), Brightness = 0, Contrast = 0.1, Saturation = 0.02 },
		Sky = { "119469557035675", "87224906901737", "121562046441659", "88338944833451", "81826652795492", "114342518050261" } },
	{ Name = "SaturnianIceRings", Clock = 11.5, Look = { TintColor = Color3.fromRGB(248, 250, 255), Brightness = 0, Contrast = 0.08, Saturation = 0.04 },
		Sky = { "85738857831502", "75091868671987", "92025312488210", "93929845819438", "110904535288788", "73070737047904" } },
	{ Name = "CyberMothership", Clock = 13, Look = { TintColor = Color3.fromRGB(248, 248, 255), Brightness = 0, Contrast = 0.12, Saturation = 0.08 },
		Sky = { "77330512796875", "77703455500315", "115991343462216", "111878681723615", "106897089845620", "122128179513850" } },
	-- Day 17: sections 10-12 (tools/section_sky.py)
	{ Name = "EventHorizon", Clock = 14, Look = { TintColor = Color3.fromRGB(250, 242, 255), Brightness = -0.02, Contrast = 0.14, Saturation = 0.04 },
		Sky = { "105236091738192", "79540351398457", "93210507481931", "137750507610213", "119343909019257", "120712970254461" } },
	{ Name = "MountOlympus", Clock = 9.5, Look = { TintColor = Color3.fromRGB(255, 250, 236), Brightness = 0.03, Contrast = 0.04, Saturation = 0.08 },
		Sky = { "139458337823571", "112400740874631", "138097232916803", "79744772439617", "79574932369136", "84046744393215" } },
	{ Name = "AstralPantheon", Clock = 12.5, Look = { TintColor = Color3.fromRGB(244, 252, 255), Brightness = 0, Contrast = 0.1, Saturation = 0.05 },
		Sky = { "106371105781476", "111366352914967", "125863215081117", "79400512279377", "121793854184569", "117256632217115" } },
	-- Day 18: sections 13-16 (tools/section_sky.py)
	{ Name = "ChronoSanctum", Clock = 17, Look = { TintColor = Color3.fromRGB(255, 240, 222), Brightness = 0, Contrast = 0.08, Saturation = 0.06 },
		Sky = { "114132612666699", "114734785722085", "82041364659512", "137164213855313", "111958612919502", "130166485083095" } },
	{ Name = "WorldTree", Clock = 13, Look = { TintColor = Color3.fromRGB(250, 255, 244), Brightness = 0, Contrast = 0.1, Saturation = 0.04 },
		Sky = { "111204155310836", "103127843898011", "132048960555045", "100829691904906", "137251354368758", "114088401604451" } },
	{ Name = "StarseaLagoon", Clock = 11, Look = { TintColor = Color3.fromRGB(250, 255, 253), Brightness = 0, Contrast = 0.08, Saturation = 0.08 },
		Sky = { "135424141163895", "134778468410291", "88459012350545", "97581562030845", "135107462044848", "91027549840416" } },
	{ Name = "FirstLight", Clock = 8.5, Look = { TintColor = Color3.fromRGB(255, 250, 244), Brightness = 0, Contrast = 0.1, Saturation = 0.08 },
		Sky = { "120439198623932", "93232976416876", "116148785296599", "134586212348053", "133439132261740", "131135485142949" } },
}
EventSky.SECTIONS = SECTIONS :: any -- the set films light their worlds with it (Cine/Sets.Section)
local DIP = TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
local RISE = TweenInfo.new(1.6, Enum.EasingStyle.Sine, Enum.EasingDirection.Out)
local FLASH = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local SETTLE = TweenInfo.new(0.9, Enum.EasingStyle.Sine, Enum.EasingDirection.Out)
local BOLT = Color3.fromRGB(150, 236, 255)
local EVENT_CLOCK = 14 -- the engine darkens a custom skybox at night, so events hold an afternoon clock

-- one thin branched cyan bolt from high above to below the camera, somewhere ahead: a jagged trunk of short segments,
-- forks that fork again, a faint glow sleeve on the trunk; flickers twice and goes (Day 2 P6: was one thick zig-zag)
-- Day 8: the same branched strike as bolt-textured Beams: every path (trunk, forks) is a chain of attachments on one
-- anchor part; each segment's bolt texture crawls at its own speed; the trunk wears a soft glow sleeve; a flare blooms
-- where it leaves the cloud. Flickers like the Neon bolt (on 0.12 s, off 0.06 s, on 0.1 s) and goes
local function beamBolt(folder: Instance, base: Vector3, tx: string)
	local top = base + Vector3.new(0, 260, 0)
	local holder = Instance.new("Part")
	holder.Name = "Bolt"
	holder.Anchored, holder.CanCollide, holder.CanQuery, holder.CanTouch, holder.CastShadow = true, false, false, false, false
	holder.Transparency = 1
	holder.Size = Vector3.new(0.2, 0.2, 0.2)
	holder.CFrame = CFrame.new(top)
	local beams: { Beam } = {}
	local soft = FXKit.T.beamSoft
	local function point(q: Vector3): Attachment
		local a = Instance.new("Attachment")
		a.Position = q - top -- the holder sits at the top, unrotated
		a.Parent = holder
		return a
	end
	local function seg(a0: Attachment, a1: Attachment, w: number, sleeve: boolean)
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1 = a0, a1
		b.Texture = tx
		b.TextureMode = Enum.TextureMode.Stretch
		b.TextureLength = 1
		b.TextureSpeed = 1.5 + math.random() * 1.5
		b.Color = ColorSequence.new(Color3.new(1, 1, 1):Lerp(BOLT, 0.4), BOLT)
		b.LightEmission = 1
		b.LightInfluence = 0
		b.FaceCamera = true
		b.Segments = 1
		b.Width0, b.Width1 = w * 2.4, w * 2.1 -- the bolt strip carries its own glow, so it runs wider than the Neon core
		b.Parent = holder
		table.insert(beams, b)
		if sleeve and soft then
			local g = Instance.new("Beam")
			g.Attachment0, g.Attachment1 = a0, a1
			g.Texture = soft
			g.TextureMode = Enum.TextureMode.Stretch
			g.Color = ColorSequence.new(BOLT)
			g.Transparency = NumberSequence.new(0.72)
			g.LightEmission = 1
			g.LightInfluence = 0
			g.FaceCamera = true
			g.Segments = 1
			g.Width0, g.Width1 = w * 7, w * 6
			g.Parent = holder
			table.insert(beams, g)
		end
	end
	local function strike(from: Attachment, at: Vector3, steps: number, len: number, w: number, forks: number, sleeve: boolean)
		local a, pa = at, from
		for i = 1, steps do
			local b = a + Vector3.new((math.random() * 2 - 1) * len * 0.75, -len * (0.6 + 0.5 * math.random()), (math.random() * 2 - 1) * len * 0.75)
			local pb = point(b)
			seg(pa, pb, w, sleeve)
			if forks > 0 and i > 1 and i < steps - 1 and math.random() < 0.35 then
				strike(pb, b, 4 + math.random(0, 3), len * 0.65, w * 0.6, forks - 2, false)
			end
			a, pa = b, pb
		end
	end
	strike(point(top), top, 16, 17, 1.1, 4, true)
	holder.Parent = folder -- in the world before the flare's Emit (an emitter outside it emits nothing)
	local fl = FXKit.T.flare
	if fl then
		FXKit.emitter(holder, {
			tex = fl,
			life = NumberRange.new(0.25), -- inside the strike's 0.28 s
			size = FXKit.seq({ 40, 100, 30 }), -- the 100 cap
			alpha = FXKit.seq({ 0.35, 0.5, 1 }),
			color = FXKit.hot(BOLT),
			rot = NumberRange.new(0),
		}):Emit(1)
	end
	task.spawn(function()
		task.wait(0.12)
		for _, b in beams do
			b.Enabled = false
		end
		task.wait(0.06)
		for _, b in beams do
			b.Enabled = true
		end
		task.wait(0.1)
		holder:Destroy()
	end)
end

local function bolt(folder: Instance)
	local cam = workspace.CurrentCamera
	if not cam then
		return
	end
	local look = cam.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	flat = if flat.Magnitude > 0.1 then flat.Unit else Vector3.new(0, 0, -1)
	local right = flat:Cross(Vector3.yAxis)
	local base = cam.CFrame.Position + flat * (260 + math.random() * 180) + right * (math.random() * 2 - 1) * 200
	local tx = FXKit.T.bolt
	if tx then
		beamBolt(folder, base, tx)
		return
	end
	local parts: { BasePart } = {}
	local keep: { number } = {}
	local function segment(a: Vector3, b: Vector3, w: number, transparency: number)
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Material = Enum.Material.Neon
		p.Color = BOLT
		p.Transparency = transparency
		p.Size = Vector3.new(w, w, (b - a).Magnitude + w * 0.5)
		p.CFrame = CFrame.lookAt((a + b) / 2, b)
		p.Parent = folder
		table.insert(parts, p)
		table.insert(keep, transparency)
	end
	local function strike(from: Vector3, steps: number, len: number, w: number, forks: number, sleeve: boolean)
		local a = from
		for i = 1, steps do
			local b = a + Vector3.new((math.random() * 2 - 1) * len * 0.75, -len * (0.6 + 0.5 * math.random()), (math.random() * 2 - 1) * len * 0.75)
			segment(a, b, w, 0)
			if sleeve then
				segment(a, b, w * 2.6, 0.88)
			end
			if forks > 0 and i > 1 and i < steps - 1 and math.random() < 0.35 then
				strike(b, 4 + math.random(0, 3), len * 0.65, w * 0.6, forks - 2, false)
			end
			a = b
		end
	end
	strike(base + Vector3.new(0, 260, 0), 16, 17, 1.1, 4, true)
	task.spawn(function()
		task.wait(0.12)
		for _, p in parts do
			p.Transparency = 1
		end
		task.wait(0.06)
		for i, p in parts do
			p.Transparency = keep[i]
		end
		task.wait(0.1)
		for _, p in parts do
			p:Destroy()
		end
	end)
end

local setSection: ((zoneId: number?, instant: boolean?) -> ())? = nil

-- CorridorVFXClient: the section the player is in (nil or 0 = the hub, which wears section 1's sky)
function EventSky.SetSection(zoneId: number?, instant: boolean?)
	if setSection then
		setSection(zoneId, instant)
	end
end

function EventSky.Start(State: any)
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Name = "EventTint"
	for k, v in NEUTRAL do
		(cc :: any)[k] = v
	end
	cc.Parent = Lighting

	local sky = Lighting:FindFirstChildOfClass("Sky")
	local function setSky(ids: { string }?)
		if not sky or not ids or #ids < #FACES then -- Day 18: a section whose faces are not uploaded yet
			return
		end
		for i, f in FACES do
			(sky :: any)["Skybox" .. f] = "rbxassetid://" .. ids[i]
		end
		sky.CelestialBodiesShown = false -- every sky has its sun, moon or planets painted in
	end
	if sky then
		SkyMotion.Start(State, sky) -- Day 9 (owner: "make the skies animated"): sway, drifting clouds, twinkling stars
	end
	-- 2026-12-29: loaded as a Sky, two sections ahead, and already in the hub for the section his next flight reaches: until its faces were in, the old
	-- section's sky lay over the new one for a second as flat pink haze, and then the colours jumped
	local loaded: { [string]: boolean } = {}
	local function preload(ids: { string }?)
		if not ids or #ids < #FACES or loaded[ids[1]] then
			return
		end
		loaded[ids[1]] = true
		task.spawn(function()
			local s = Instance.new("Sky")
			for i, f in FACES do
				(s :: any)["Skybox" .. f] = "rbxassetid://" .. ids[i]
			end
			FXKit.load({ s })
		end)
	end

	local event: string? = nil -- running sky event (wins over the section)
	local section = 1
	local shown: string? = nil -- what the sky shows now: an event name or a section name
	local token = 0
	local bolts = Instance.new("Folder")
	bolts.Name = "EventSkyBolts"
	local function flashes(myToken: number)
		while token == myToken do
			task.wait(3 + math.random() * 5)
			if token ~= myToken then
				break
			end
			if State.Settings.ReducedMotion ~= true then
				local base = LOOKS.Storm.Brightness
				cc.Brightness = base + 0.22
				TweenService:Create(cc, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = base }):Play()
				local cam = workspace.CurrentCamera
				if cam then
					bolts.Parent = cam
					bolt(bolts)
					if math.random() < 0.45 then -- a second strike now and then, like REF-023
						task.delay(0.08, bolt, bolts)
					end
				end
			end
		end
	end

	local function wear(key: string, ids: { string }, clock: number, haze: { [string]: any }?)
		setSky(ids)
		SkyMotion.SetLook(if key == "Frost" then "Storm" else key) -- no stars by day, no clouds of its own
		LightingFx.HoldClock(clock, 0)
		LightingFx.HoldAtmosphere(haze, 0)
		EventArrival.Boreas.Visit(State, key == "Frost") -- Boreas, the snow, the white lawns
		State.PlaySfx("Boreas", { Stop = key ~= "Frost" }) -- and his music
	end

	-- how: "instant" (start-up), "dip" (events, back to the hub: dark, swap, rise) or "flash" (a section gate in flight:
	-- a short bright pulse, swap at its peak, settle)
	local function show(how: string)
		local sec = SECTIONS[section] or SECTIONS[1]
		local key = event or sec.Name
		if key == shown then
			return
		end
		shown = key
		token += 1
		local myToken = token
		local ids = if event then SKYBOX[event] else sec.Sky
		local look = if event then LOOKS[event] else sec.Look
		local function swap()
			wear(key, ids, if event then EVENT_CLOCK else sec.Clock, if event then ATMO[event] else nil)
		end
		if how == "instant" or (how == "flash" and State.Settings.ReducedMotion == true) then
			swap()
			TweenService:Create(cc, TweenInfo.new(if how == "instant" then 0.01 else 0.6), look):Play()
		elseif how == "flash" then
			local up = TweenService:Create(cc, FLASH, { Brightness = 0.26 })
			up.Completed:Connect(function()
				if token ~= myToken then
					return
				end
				swap()
				TweenService:Create(cc, SETTLE, look):Play()
			end)
			up:Play()
		else
			-- dip the exposure, swap the sky while it is dark, then rise into the new grade
			local dip = TweenService:Create(cc, DIP, { Brightness = -0.45 })
			dip.Completed:Connect(function()
				if token ~= myToken then
					return
				end
				swap()
				TweenService:Create(cc, RISE, look):Play()
				if event == "Storm" then
					task.delay(RISE.Time, flashes, myToken)
				end
			end)
			dip:Play()
		end
	end

	setSection = function(zoneId: number?, instant: boolean?)
		local z = math.clamp(math.floor(tonumber(zoneId) or 1), 1, #SECTIONS)
		if z < 1 then
			z = 1
		end
		local back = z < section -- only the return to the hub goes down
		section = z
		preload((SECTIONS[z + 1] or SECTIONS[1]).Sky)
		preload((SECTIONS[z + 2] or SECTIONS[1]).Sky)
		if not event then
			show(if instant then "instant" elseif back then "dip" else "flash")
		end
	end

	local me = Players.LocalPlayer
	local function ahead()
		local best = math.clamp(tonumber(me:GetAttribute("BestZone")) or 1, 1, #SECTIONS)
		for z = best, math.min(best + 1, #SECTIONS) do
			preload(SECTIONS[z].Sky)
		end
	end
	me:GetAttributeChangedSignal("BestZone"):Connect(ahead)
	ahead()
	local function filming(): boolean -- a film other than the event's own
		local name = me:GetAttribute("FilmName")
		return name ~= "SkyEvent" and (name ~= nil or me:GetAttribute("FilmShot") ~= nil)
	end
	local asked: string? = nil -- the event the server named last
	local heard = false -- an event already on in the first message began before this player came
	local change: (id: string?, fresh: boolean) -> ()

	local function arrive(id: string)
		preload(SKYBOX[id])
		shown = id
		token += 1
		local myToken = token
		-- required here: the film stage needs modules that come up after this one
		local stage = require(script.Parent.Parent:WaitForChild("Cine"):WaitForChild("FlightFilm") :: ModuleScript) :: any
		local film = if stage.State then stage.Run("EventFilm", { Id = id }) else nil
		EventArrival.Play(id, {
			State = State, Tint = cc, Look = LOOKS[id], Clock = if film then film.SkyClock else nil, Leap = if film then film.SkyLeap else 0,
			Sky = function()
				setSky(SKYBOX[id])
			end,
			Swap = function()
				wear(id, SKYBOX[id], EVENT_CLOCK, ATMO[id])
				State.PlaySfx("EventStart")
			end,
			Alive = function(): boolean
				return token == myToken and not filming()
			end,
			Done = function(swapped: boolean)
				if token ~= myToken then
					return
				elseif not swapped then -- a film began before the hit
					shown = nil
					change(id, false)
				elseif id == "Storm" then
					task.spawn(flashes, myToken)
				end
			end,
		})
	end

	change = function(id: string?, fresh: boolean)
		task.spawn(function()
			while filming() do
				task.wait(0.25)
			end
			if event == "Frost" and id ~= "Frost" and asked == id and not State.Settings.ReducedMotion then
				task.wait(EventArrival.Boreas.Leave()) -- he waves, breathes in the last snow and is off
			end
			if asked ~= id then
				return -- it is over again, or another one has come
			end
			event = id
			if id and fresh and not State.Settings.ReducedMotion then
				arrive(id)
			else
				show("dip")
				if id then
					State.PlaySfx("EventStart")
				end
			end
		end)
	end

	local function onEvent(ev: any)
		local active = if type(ev) == "table" and type(ev.activeEvent) == "string" and LOOKS[ev.activeEvent] then ev.activeEvent else nil
		local fresh = heard
		heard = true
		if active ~= asked then
			asked = active
			change(active, fresh)
		end
	end
	State.Signals.WorldEvent:Connect(function(ev: any)
		if (me:GetAttribute("QASkyEvent") or "") == "" then
			onEvent(ev)
		end
	end)
	if game:GetService("RunService"):IsStudio() then -- tools/film_lab.py: QASkyEvent = "Solar" | "Storm" | "Eclipse" | "Frost", "" ends it
		me:GetAttributeChangedSignal("QASkyEvent"):Connect(function()
			onEvent({ activeEvent = me:GetAttribute("QASkyEvent") })
		end)
	end

	preload(SECTIONS[1].Sky)
	task.delay(20, EventArrival.Boreas.Load) -- his meshes: every half hour he comes
	show("instant")
	if State.WorldEvent then
		onEvent(State.WorldEvent)
	end
end

return EventSky
