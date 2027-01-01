--!strict
-- FallStage (2026-12-21, docs/FILM_PLAN.md film 1): the set, the skies and the light of the fall film. A storm canyon 900 studs
-- long: two walls of cloud 160 studs apart and 220 high over a cloud sea, a thunderhead 1,400 studs wide at its end. The pieces are
-- built of blocks (tools/art/film_clouds.py, ReplicatedStorage.Assets.Cutscene.FilmClouds); without them the film plays in open sky.
-- Client-local, anchored, no collision, no shadow, gone with the film.
-- Space: x across, y up from the sea's middle height, -Z down the canyon to the thunderhead.
--   Prepare()                  during the flight: loads the storm's sky
--   New(space, calm, look) -> S   builds the set in the section's colours (Pets/FallLooks)
--   S.Layout(name, z?)         "canyon" (the walls close), "gorge" (the same without its gates), "fall" (a second cloud sea 330 studs under the first, no walls),
--                              "plain" (the storm's thunderhead on the crash plain's horizon at z), "none"
--   HIGH                       studs from the crash plain (WakeSets) up to this space's origin
--   S.Eye(right, up)           where the bright eye of the storm stands in the sky, degrees to the right of -Z and over the horizon. The sky is the
--                              pick's (Pets/PickStage) from the first picture on (31 December: one weather)
--   S.Light(storm, right, up, key?)   how far the storm has come, 0 = the evening .. 1 = the pick's own light, and where the one strong light comes from;
--                              key = how many times as strong as usual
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
local Toward = (require(Client:WaitForChild("Cine"):WaitForChild("BossStage") :: ModuleScript) :: any).Toward
local PickStage = require((script.Parent :: Instance):WaitForChild("PickStage", 10) :: ModuleScript) :: any
local Shine = require(Client:WaitForChild("Flight"):WaitForChild("Shine") :: ModuleScript) :: any

local M = {}

local RGB = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local PI = math.pi
local function mul(c: Color3, k: number): Color3
	return Color3.new(math.min(c.R * k, 1), math.min(c.G * k, 1), math.min(c.B * k, 1))
end
-- the evening the storm comes into: one low strong light out of the section's calm colour, everything that it does not reach in deep shade
local WARM_SHADE, HEAT = RGB(112, 80, 138), RGB(255, 132, 56)
local function evening(look: { [string]: any }): { [string]: any }
	local c, s = look.calm, look.storm
	local shade = mul(c, 0.54):Lerp(WARM_SHADE, 0.45)
	return { Brightness = 3, ExposureCompensation = 0, Ambient = shade, OutdoorAmbient = shade, AtmosphereDensity = 0.3, AtmosphereColor = c:Lerp(s, 0.25), AtmosphereDecay = mul(c, 0.7):Lerp(s, 0.4) }
end
local HAZE = 1.8
local WADS, PUFFS = 30, 10
local TRIM = true -- a wall, sea or thunderhead with a hole in it = a lens in a new place saw its cut side: false brings the whole pieces back
M.HIGH = 700

local loaded = false
function M.Prepare()
	if loaded then
		return
	end
	loaded = true
	task.spawn(function()
		local sky = PickStage.NewSky()
		FXKit.load({ sky })
		sky:Destroy()
		local sets = ReplicatedStorage:FindFirstChild("Assets") and (ReplicatedStorage :: any).Assets:FindFirstChild("FilmSets")
		FXKit.load({ sets and sets:FindFirstChild("CloudTile"), sets and sets:FindFirstChild("LandGold") })
		FXKit.load({ UITheme.asset("vfx_nebula"), UITheme.asset("ui_cloud_bank"), UITheme.asset("tier_storm") }) -- the storm in the pick's clouds
	end)
end

type Piece = { p: BasePart, off: Vector3, k: Vector3, rest: CFrame, at: { [string]: CFrame }, dark: number, sea: boolean }

function M.New(space: CFrame, calm: boolean, look: { [string]: any }): any
	M.Prepare()
	local GOLD, STORM, PALE, RIFT, DAY = look.calm, look.storm, look.pale, look.rift, (look.calm :: Color3):Lerp(WHITE, 0.45)
	local HEAD_GOLD, HEAD_STORM, HEAD_FLASH = GOLD:Lerp(mul(STORM, 1.25), 0.42), (look.deep :: Color3):Lerp(STORM, 0.15), (look.bolt :: Color3):Lerp(RIFT, 0.35)
	local folder = Instance.new("Folder")
	folder.Name = "FallStage"
	local S: any = { Space = space, Wads = WADS, Puffs = PUFFS }
	local pieces: { Piece } = {}
	-- the storm's sky instead of whatever the flight ended under; that one comes back with S.Destroy
	local storm = PickStage.NewSky()
	storm.Name = "StormSky"
	local homes: { Instance } = {}
	for _, s in Lighting:GetChildren() do
		if s:IsA("Sky") then
			s.Parent = nil
			table.insert(homes, s)
		end
	end
	storm.Parent = Lighting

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
			local own = skin:Clone()
			own.Parent = p
			p:GetPropertyChangedSignal("Color"):Connect(function() -- its lights and shades are the cloud's own: white ones on a dark cloud were paving stones
				own.Color = p.Color
			end)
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
				it.at.canyon, it.at.gorge = it.rest, it.rest
				table.insert(pieces, it)
				walls += 1
			end
		end
	end
	-- the sea: fine tiles down the middle, twice as large at the sides, three times at the end
	for i, t in { { 0, 0, 300, 1 }, { 0, 0, 0, 1 }, { 0, 0, -300, 1 }, { 0, 0, -600, 1 }, { 0, 0, -900, 1 }, { 0, -30, -1500, 3 },
		{ -450, -15, 150, 2 }, { 450, -15, 150, 2 }, { -450, -15, -450, 2 }, { 450, -15, -450, 2 }, { -450, -15, -1050, 2 }, { 450, -15, -1050, 2 } } do
		local it = piece(if t[4] > 1 then "SeaFar" else "Sea", Vector3.one * t[4], CFrame.new(t[1], t[2], t[3]), "Sea" .. i)
		if it then
			it.sea = true
			it.at.canyon = if t[4] == 2 then AWAY else it.rest -- in the canyon the walls hide the sides
			it.at.gorge = it.at.canyon
			it.at.fall = it.rest + Vector3.new(0, -330, 450)
			table.insert(pieces, it)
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
	local layout, layoutZ = "none", 0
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
			elseif layout == "fall" then -- (at the canyon's end the eye of the storm stands free: the walls are dark before it)
				at = CFrame.new(0, -30, -1560)
			end
			head.p.CFrame = space * at * CFrame.new(head.off)
		end
	end
	function S.Layout(name: string, z: number?)
		layout, layoutZ = name, z or 0
		arrange()
		headColor()
		folder.Parent = workspace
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
	function S.Eye(right: number, up: number)
		PickStage.TurnSky(storm, space, right, up)
	end
	local air = Lighting:FindFirstChildOfClass("Atmosphere") :: any
	local L: any = Lighting
	local snap = LightingFx.Capture()
	local lat, diffuse = L.GeographicLatitude, L.EnvironmentDiffuseScale -- LightingFx does not know them
	local EVENING, NIGHT = evening(look), PickStage.Light(look)
	-- the storm's sky is the same grey one in all sections: haze in the section's own colour lies before it. In the last picture, which is the pick's, it clears up
	local haze, OWN, own = if air then air.Haze else 0, STORM:Lerp(RIFT, 0.4), 0
	local base: { [string]: any }? = nil
	local heat, held, stale = 0, false, false
	local fresh = 0 -- the haze takes its colour from the sky, and a new sky needs 1.3 s to reach it: until then there is none
	function S.Light(k: number, right: number, up: number, key: number?)
		if not held then
			held = true
			LightingFx.Cancel()
			LightingFx.SuspendClockHold(true, 0)
			L.EnvironmentDiffuseScale = PickStage.DIFFUSE
		end
		local now: { [string]: any } = {}
		for n, v in EVENING do
			local w = NIGHT[n]
			now[n] = if typeof(v) == "Color3" then v:Lerp(w, k) else v + (w - v) * k
		end
		-- the hour and the latitude at which the sun stands there
		local d = space:VectorToWorldSpace(Toward(right, up))
		L.ClockTime, L.GeographicLatitude = 12 - 12 * math.asin(d.X) / PI, math.deg(math.atan2(d.Z, d.Y)) + 23.5
		now.Brightness *= key or 1
		now.Own = if k < 1 then 1 else 0
		now.OwnColor = now.AtmosphereColor:Lerp(OWN, 0.7 * math.min(k / 0.3, 1))
		base, stale = now, true
	end
	function S.Flash(k: number)
		if not FXKit.calm() then
			flash = math.max(flash, k)
		end
	end
	function S.Heat(k: number) -- the crash: warm light on everything, not only within a lamp's 60 studs
		if k ~= heat then
			heat, stale = k, true
		end
	end
	local function light(dt: number)
		local b = base
		if not b then
			return
		end
		fresh += dt
		local clear = math.clamp((fresh - 1.3) / 0.4, 0, 1)
		local f = if shock then 0 else flash -- lightning waits for the blow's own frame: both at once left nothing but white (2026-12-23)
		if not shock then
			flash = if flash < 0.02 then 0 else flash * math.exp(-dt * 8.5)
		end
		local was = own
		own = math.max(b.Own, own - dt / 1.2)
		if not stale and f <= 0 and clear == b.Clear and own == was then
			return
		end
		b.Clear, stale = clear, f > 0 -- once more when it has gone
		local function lit(c: Color3): Color3
			return c:Lerp(HEAT, 0.3 * heat):Lerp(look.bolt, 0.3 * f)
		end
		for n, v in LightingFx.Fit({ Ambient = lit(b.Ambient), OutdoorAmbient = lit(b.OutdoorAmbient) }) do
			L[n] = v
		end
		L.Brightness, L.ExposureCompensation = b.Brightness + 2 * f, b.ExposureCompensation + 0.2 * f -- (it comes from behind them as the storm's light does: their edges flare up)
		if air then
			air.Density, air.Color, air.Decay, air.Haze = b.AtmosphereDensity * clear, b.AtmosphereColor:Lerp(b.OwnColor, own), b.AtmosphereDecay, haze + HAZE * own
		end
		headColor()
	end
	function S.Shock(seconds: number)
		if FXKit.calm() then
			return
		end
		if not shock then
			local e = Instance.new("ColorCorrectionEffect")
			e.Name, e.Saturation, e.Contrast = "FallShock", -1, 0.9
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
		if storm.Name == "StormSky" then -- else the pick has taken it over (PickStage.Sky)
			storm:Destroy()
		end
		for _, s in homes do
			s.Parent = Lighting
		end
		if held then
			LightingFx.SuspendClockHold(false, 0)
			LightingFx.TweenTo(snap, 0)
			L.GeographicLatitude, L.EnvironmentDiffuseScale = lat, diffuse
			if air then
				air.Haze = haze
			end
		end
		if shock then
			shock:Destroy()
		end
		folder:Destroy()
	end
	return S
end

return M
