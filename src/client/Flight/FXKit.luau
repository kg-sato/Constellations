--!strict
-- FXKit (client, Day 8): the shared particle kit for the flight / hub effects (CorridorVFXClient, EventSky,
-- HubAmbience, WingMotion, FlightClient, TutorialClient). Same recipe as the Day 7 reveal kit (Pets/RevealStage,
-- Pets/PetVFX): textured ParticleEmitters and Beams instead of script-moved Neon parts, 4x4 flipbooks, alpha / size
-- envelopes as NumberSequences, layered bursts (flash, flipbook ring, sparks, embers, smoke) and a particle budget.
--   T                 every vfx_* texture id by short name (nil until tools/vfx_upload.py has put it in UIAssetIds);
--                     callers check the ids they need and keep their Day 3-7 effect while any is nil
--   seq / seqT / fade NumberSequence helpers (evenly spaced values, explicit time-value pairs, fade in-hold-out)
--   cs / hot          ColorSequence helpers (evenly spaced colours, white-hot core to a colour)
--   emitter(p, spec)  one ParticleEmitter from a typed Spec (off, Rate 0 unless given)
--   burst(...)        a layered burst on one pooled holder part: emitters built once, then play() moves the holder and
--                     calls Emit(n) per layer (no instances made per burst)
--   budget / take     a token bucket (particles per second with a cap), so a run of bursts can never flood the screen
-- Day 12 (docs/DAY12_PLAN.md C.1): Spec.grid (2/4/8) and book "pick" (one still random frame), Spec.inward, one shared
-- bucket FXKit.Global, FXKit.DeviceScale (0.7 on phones, 0.5 in Performance Mode), calm, low, kick (bloom + colour lift), pulse (pooled light),
-- pillar (pooled beam), recipe (named layers: impact, ring, cubes, confetti, stars, embers, smoke, twinkles) and, in
-- Studio, the LocalPlayer attribute QAFxPeak (most particles emitted in one second).
-- Pure on require (only reads UIAssetIds). Nothing here runs per frame.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Lighting = game:GetService("Lighting")
local UserInputService = game:GetService("UserInputService")
local ContentProvider = game:GetService("ContentProvider")

local okIds, UIAssetIds = pcall(function()
	return require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UIAssetIds", 5) :: ModuleScript)
end)

local FXKit = {}

-- the id for a vfx_* texture name, nil while it is not uploaded
function FXKit.tex(name: string): string?
	if okIds and type(UIAssetIds) == "table" then
		local id = (UIAssetIds :: any)[name]
		if type(id) == "string" and id ~= "" then
			return id
		end
	end
	return nil
end

local tex = FXKit.tex
FXKit.T = {
	-- Day 5 sprites
	star4 = tex("vfx_star4"),
	spark = tex("vfx_spark"),
	streak = tex("vfx_streak"),
	glow = tex("vfx_glow"),
	ring = tex("vfx_ring"),
	-- Day 7
	burst = tex("vfx_burst_fb"), -- 4x4 flipbook ball of light, bright blocks thrown out of it (OneShot)
	smoke = tex("vfx_smoke_fb"), -- 4x4 flipbook puff of block cloud (OneShot)
	shock = tex("vfx_shock_fb"), -- 4x4 flipbook expanding ring (OneShot)
	-- strips for Beams and Trails: the length runs down the picture, so these are the turned ones
	bolt = tex("vfx_bolt_long"),
	beamSoft = tex("vfx_beam_long"), -- soft light shaft with flowing bands
	shard = tex("vfx_shard"),
	flare = tex("vfx_flare"),
	line = tex("vfx_speedline"), -- head on top, tapering tail
	ember = tex("vfx_ember"),
	-- Day 8
	twinkle = tex("vfx_twinkle_fb"), -- 4x4 flipbook four-point sparkle (Loop)
	flame = tex("vfx_flame_fb"), -- 4x4 flipbook flame lick of blocks (Loop)
	lightning = tex("vfx_lightning_fb"), -- 4x4 flipbook electric spark (Loop / Random)
	wisp = tex("vfx_wisp"), -- tall soft wisp with an S-curved core line
	dust = tex("vfx_dust"), -- a small block cloud
	bubble = tex("vfx_bubble"),
	feather = tex("vfx_feather"),
	petal = tex("vfx_petal"),
	snow = tex("vfx_snowflake"),
	heart = tex("vfx_heart"),
	gear = tex("vfx_gear"),
	rune = tex("vfx_rune_ring"), -- flat summoning circle
	vortex = tex("vfx_vortex"),
	nebula = tex("vfx_nebula"), -- a soft bank of gas with blocks in its bright heart
	rain = tex("vfx_raindrop"), -- thin streak, bright head at the bottom
	trail = tex("vfx_trail_long"), -- Trail / Beam strip, bright at its top, which lies at the moving end (Attachment0 of a Beam)
	godray = tex("vfx_godray"), -- Beam strip: soft rays
	rainbow = tex("vfx_rainbow"), -- Beam strip, COLOURED (use a white Color)
	-- Day 12
	impact = tex("vfx_impact_fb"), -- 4x4 flipbook toon hit star (OneShot)
	confetti = tex("vfx_confetti_fb"), -- 4x4 flipbook paper strip flipping (Loop), shaded: light 0
	cubes = tex("vfx_cubes_fb"), -- 2x2 sheet of shaded voxel cubes (book "pick", grid 2), light 0
	ringHd = tex("vfx_ring_hd"), -- sharp ring sprite, grown by Size
	star5 = tex("vfx_star5"), -- shaded gold-ready five-point star, light 0
	-- Day 18 (section ambience, tools/art/vfx_textures.py --day18)
	petalFb = tex("vfx_petal_fb"), -- 4x4 flipbook blossom petal turning over (Loop)
	grains = tex("vfx_grains"), -- a loose clump of fine grains (sand, ice dust)
	caustic = tex("vfx_caustic"), -- Beam strip, tiles in U: water light net
	-- the block family drawn for the reveal films (tools/art/reveal_sparks.py), in the flight too since 2026-12-26: one blocky style
	cubeglow = tex("vfx_cubeglow_fb"), -- 2x2 sheet of cubes in a halo (book "pick", grid 2); the cube is a quarter of the picture
	cubestreak = tex("vfx_cubestreak"), -- a row of blocks getting smaller, head on top (VelocityParallel: rot -90)
	cubering = tex("vfx_cubering"), -- a flat ring laid of blocks, grown by Size
	cubefeather = tex("vfx_cubefeather"), -- a feather laid of blocks
}

-- sequences ----------------------------------------------------------------------------------------------------------

-- evenly spaced keypoints over the particle life (one value = constant). `env` (0..0.5) gives each particle its own
-- random +- share of every value (the keypoint Envelope), so one emitter makes a spread of sizes
function FXKit.seq(points: { number }, env: number?): NumberSequence
	local n = #points
	local e = math.clamp(env or 0, 0, 0.5)
	if n <= 1 then
		local v = points[1] or 0
		points = { v, v }
		n = 2
	end
	local kp = table.create(n)
	for i, v in points do
		kp[i] = NumberSequenceKeypoint.new((i - 1) / (n - 1), v, math.abs(v) * e)
	end
	return NumberSequence.new(kp)
end

-- explicit pairs { t0, v0, t1, v1, ... } (t from 0 to 1)
function FXKit.seqT(tv: { number }): NumberSequence
	local kp = {}
	for i = 1, #tv - 1, 2 do
		table.insert(kp, NumberSequenceKeypoint.new(tv[i], tv[i + 1]))
	end
	return NumberSequence.new(kp)
end

-- alpha envelope: invisible -> `peak` by `fin`, held to `fout`, gone at the end (no particle pops in or out)
function FXKit.fade(peak: number, fin: number?, fout: number?): NumberSequence
	local a, b = fin or 0.2, fout or 0.7
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(a, peak),
		NumberSequenceKeypoint.new(math.max(b, a + 0.01), peak),
		NumberSequenceKeypoint.new(1, 1),
	})
end

-- evenly spaced colours over the life
function FXKit.cs(...: Color3): ColorSequence
	local c = { ... }
	local n = #c
	if n <= 1 then
		return ColorSequence.new(c[1] or Color3.new(1, 1, 1))
	end
	local kp = table.create(n)
	for i, v in c do
		kp[i] = ColorSequenceKeypoint.new((i - 1) / (n - 1), v)
	end
	return ColorSequence.new(kp)
end

local WHITE = Color3.new(1, 1, 1)

-- a white-hot core cooling to `c` (k = how much of `c` is already in the core)
function FXKit.hot(c: Color3, k: number?): ColorSequence
	return ColorSequence.new(WHITE:Lerp(c, k or 0.35), c)
end

-- emitters -----------------------------------------------------------------------------------------------------------

export type Spec = {
	tex: string,
	life: NumberRange,
	size: NumberSequence,
	alpha: NumberSequence,
	color: ColorSequence?,
	rate: number?,
	speed: NumberRange?,
	drag: number?,
	light: number?, -- LightEmission (default 1)
	influence: number?, -- LightInfluence (default 0)
	brightness: number?,
	spread: Vector2?,
	rot: NumberRange?,
	spin: NumberRange?,
	accel: Vector3?,
	orient: Enum.ParticleOrientation?,
	squash: NumberSequence?,
	book: string?, -- "once" | "loop" | "random" | "pick": a flipbook ("once" plays over each particle's life, "pick" = one still frame)
	grid: number?, -- 2, 4 (default) or 8 frames a side
	inward: boolean?, -- shape emission pulls in (ShapeInOut Inward)
	fps: NumberRange?, -- loop / random flipbook frame rate
	dir: Enum.NormalId?,
	zoff: number?,
	locked: boolean?,
	shape: Enum.ParticleEmitterShape?,
	style: Enum.ParticleEmitterShapeStyle?,
	partial: number?,
	name: string?,
}

-- VelocityParallel lays a picture's width along the path. These stand upright: turned so, their bright head leads
-- (measured 2026-12-22: the line's head is at the top of its picture, the raindrop's at the bottom)
local UPRIGHT: { [string]: number } = { [FXKit.T.line or "line"] = -90, [FXKit.T.rain or "rain"] = 90, [FXKit.T.wisp or "wisp"] = 90 }

function FXKit.emitter(parent: Instance, o: Spec): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.Rate = o.rate or 0
	e.Texture = o.tex
	e.Lifetime = o.life
	e.Size = o.size
	e.Transparency = o.alpha
	e.Color = o.color or ColorSequence.new(WHITE)
	e.Speed = o.speed or NumberRange.new(0)
	e.Drag = o.drag or 0
	e.LightEmission = o.light or 1
	e.LightInfluence = o.influence or 0
	e.Brightness = o.brightness or 1
	e.SpreadAngle = o.spread or Vector2.new(180, 180)
	local turn = if o.orient == Enum.ParticleOrientation.VelocityParallel and (not o.rot or o.rot.Min == o.rot.Max) then UPRIGHT[o.tex or ""] else nil
	e.Rotation = if turn then NumberRange.new(turn) else o.rot or NumberRange.new(0, 360)
	e.RotSpeed = o.spin or NumberRange.new(0)
	e.Acceleration = o.accel or Vector3.zero
	e.Orientation = o.orient or Enum.ParticleOrientation.FacingCamera
	e.EmissionDirection = o.dir or Enum.NormalId.Top
	e.ZOffset = o.zoff or 0
	e.LockedToPart = o.locked == true
	if o.squash then
		e.Squash = o.squash
	end
	if o.shape then
		e.Shape = o.shape
		e.ShapeStyle = o.style or Enum.ParticleEmitterShapeStyle.Volume
		if o.partial then
			e.ShapePartial = o.partial
		end
		if o.inward then
			e.ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward
		end
	end
	if o.book then
		e.FlipbookLayout = if o.grid == 2 then Enum.ParticleFlipbookLayout.Grid2x2
			elseif o.grid == 8 then Enum.ParticleFlipbookLayout.Grid8x8
			else Enum.ParticleFlipbookLayout.Grid4x4
		if o.book == "pick" then
			e.FlipbookMode = Enum.ParticleFlipbookMode.Loop
			e.FlipbookFramerate = NumberRange.new(0)
			e.FlipbookStartRandom = true
		elseif o.book == "once" then
			e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		else
			e.FlipbookMode = if o.book == "random" then Enum.ParticleFlipbookMode.Random else Enum.ParticleFlipbookMode.Loop
			e.FlipbookFramerate = o.fps or NumberRange.new(16, 24)
			e.FlipbookStartRandom = true -- a field of looping sparkles never blinks in step
		end
	end
	if o.name then
		e.Name = o.name
	end
	e.Parent = parent
	return e
end

-- budget -------------------------------------------------------------------------------------------------------------

export type Budget = { perSec: number, cap: number, left: number, at: number }

function FXKit.budget(perSec: number, cap: number): Budget
	return { perSec = perSec, cap = cap, left = cap, at = os.clock() }
end

-- Day 12: one bucket for the corridor, the scenes and the hub
FXKit.Global = FXKit.budget(900, 300)
-- phones draw fewer particles (the counts of every play are multiplied by this), Performance Mode fewer still
FXKit.Phone = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled or RunService:IsStudio() and workspace:GetAttribute("QAPhone") == true -- (Studio's phones keep the PC's keyboard)
FXKit.DeviceScale = 1
function FXKit.SetLow(on: boolean) -- client/PerformanceMode
	FXKit.DeviceScale = if on then 0.5 elseif FXKit.Phone then 0.7 else 1
	FXKit.Global.perSec, FXKit.Global.cap = if on then 450 else 900, if on then 150 else 300
end
FXKit.SetLow(false)

local IS_STUDIO = RunService:IsStudio()
local peakSec, peakN, peakMax = 0, 0, 0

-- up to n particles out of the bucket (refilled at perSec, never above cap)
function FXKit.take(b: Budget, n: number): number
	local now = os.clock()
	b.left = math.min(b.cap, b.left + (now - b.at) * b.perSec)
	b.at = now
	local k = math.max(0, math.min(math.floor(n), math.floor(b.left)))
	b.left -= k
	if IS_STUDIO and k > 0 then -- QAFxPeak: the most particles emitted in any one second
		local sec = math.floor(now)
		if sec ~= peakSec then
			peakSec, peakN = sec, 0
		end
		peakN += k
		if peakN > peakMax then
			peakMax = peakN
			local lp = Players.LocalPlayer
			if lp then
				lp:SetAttribute("QAFxPeak", peakMax)
			end
		end
	end
	return k
end

-- the State that calm / kick / pulse read (ClientState); set once by any controller
local state: any = nil
function FXKit.SetState(s: any)
	state = s
end

-- Performance Mode (the setting LowEffects): fewer of everything, but the same action
function FXKit.low(): boolean
	return state ~= nil and state.Settings.LowEffects == true
end

-- Reduce Shakes (the setting ReducedMotion; 2027-01-01, owner: "is there a way to change it so the cutscenes still play on reduce motion?"): no camera shake, no
-- camera roll, no flash or strobe over the whole screen, no FOV punch. Only what does one of these asks here: every film, menu and effect plays as without it
function FXKit.calm(s: any?): boolean
	local st = s or state
	local set = st and st.Settings
	return set ~= nil and set.ReducedMotion == true
end

-- a short bloom and colour lift (strength 0..1). Never within 0.5 s of the last one, never when calm.
local lastKick = 0
local kickCC: ColorCorrectionEffect? = nil
local bloomBase: number? = nil
function FXKit.kick(strength: number, seconds: number?, color: Color3?)
	local now = os.clock()
	if now - lastKick < 0.5 or FXKit.calm() then
		return
	end
	lastKick = now
	local s = math.clamp(strength, 0, 1)
	local d = math.max(seconds or 0.3, 0.1)
	if not kickCC or not kickCC.Parent then
		local cc = Instance.new("ColorCorrectionEffect")
		cc.Name = "FxKick"
		cc.Parent = Lighting
		kickCC = cc
	end
	local cc = kickCC :: ColorCorrectionEffect
	cc.Brightness, cc.Saturation = 0.06 * s, 0.15 * s
	cc.TintColor = if color then Color3.new(1, 1, 1):Lerp(color, 0.12 * s) else Color3.new(1, 1, 1)
	TweenService:Create(cc, TweenInfo.new(d, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = 0, Saturation = 0, TintColor = Color3.new(1, 1, 1) }):Play()
	local bloom = Lighting:FindFirstChild("ConstellationBloom")
	if bloom and bloom:IsA("BloomEffect") then
		bloomBase = bloomBase or bloom.Intensity
		bloom.Intensity = (bloomBase :: number) + 0.5 * s
		TweenService:Create(bloom, TweenInfo.new(d, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Intensity = bloomBase }):Play()
	end
end

-- pooled parts in a client folder (lights and beams)
local fxFolder: Folder? = nil
local function folder(): Folder
	if not fxFolder or not fxFolder.Parent then
		local f = Instance.new("Folder")
		f.Name = "FXKitPool"
		f.Parent = workspace
		fxFolder = f
	end
	return fxFolder :: Folder
end
local function holder(name: string): BasePart
	local p = Instance.new("Part")
	p.Name = name
	p.Size = Vector3.new(0.2, 0.2, 0.2)
	p.Transparency = 1
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.Parent = folder()
	return p
end

-- one of two pooled PointLights (no shadows), brightness 3 -> 0 over `seconds`
local lights: { PointLight } = {}
local nextLight = 0
function FXKit.pulse(pos: Vector3, color: Color3, range: number, seconds: number)
	nextLight = nextLight % 2 + 1
	local l = lights[nextLight]
	if not l or not l.Parent or not (l.Parent :: Instance).Parent then
		local n = Instance.new("PointLight")
		n.Shadows = false
		n.Parent = holder("FxPulse" .. nextLight)
		lights[nextLight] = n
		l = n
	end
	local p = l.Parent :: BasePart
	p.CFrame = CFrame.new(pos)
	l.Color, l.Range, l.Brightness = color, math.clamp(range, 2, 60), 3
	TweenService:Create(l, TweenInfo.new(math.max(seconds, 0.05), Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = 0 }):Play()
end

-- one pooled Beam (vfx_beam_soft, scrolling) along cf's LookVector: narrows from `width` and fades over `seconds`
local pillarBeam: Beam? = nil
local pillarToken = 0
function FXKit.pillar(cf: CFrame, color: Color3, length: number, width: number, seconds: number)
	local t = FXKit.T.beamSoft
	if not t then
		return
	end
	if not pillarBeam or not pillarBeam.Parent or not (pillarBeam.Parent :: Instance).Parent then
		local p = holder("FxPillar")
		local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
		a0.Parent, a1.Parent = p, p
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1 = a0, a1
		b.Texture = t
		b.TextureMode = Enum.TextureMode.Stretch
		b.TextureSpeed = 1.5
		b.LightEmission, b.LightInfluence = 1, 0
		b.FaceCamera = true
		b.Segments = 2
		b.Enabled = false
		b.Parent = p
		pillarBeam = b
	end
	local b = pillarBeam :: Beam
	local p = b.Parent :: BasePart
	p.CFrame = cf
	local a0, a1 = b.Attachment0 :: Attachment, b.Attachment1 :: Attachment
	a0.Position, a1.Position = Vector3.zero, Vector3.new(0, 0, -length)
	b.Color = ColorSequence.new(Color3.new(1, 1, 1):Lerp(color, 0.4), color)
	b.Enabled = true
	pillarToken += 1
	local tok = pillarToken
	local t0 = os.clock()
	local conn: RBXScriptConnection? = nil
	conn = RunService.Heartbeat:Connect(function()
		local u = math.clamp((os.clock() - t0) / math.max(seconds, 0.05), 0, 1)
		if tok ~= pillarToken or u >= 1 then
			if tok == pillarToken then
				b.Enabled = false
			end
			if conn then
				conn:Disconnect()
			end
			return
		end
		local w = width * (1 - 0.85 * u)
		b.Width0, b.Width1 = w, w * 0.35
		b.Transparency = NumberSequence.new(0.15 + 0.85 * u * u, 0.6 + 0.4 * u)
	end)
end

-- recipes: named layers, so every module builds bursts from the same parts. Each returns nil while its texture is
-- missing; FXKit.layers drops the nils. Sizes in studs, speeds in studs a second.
local VP = Enum.ParticleOrientation.VelocityPerpendicular
local R = {}
FXKit.recipe = R

function R.impact(size: number, n: number?): Layer?
	local t = FXKit.T.impact
	return if t then { n = n or 1, tint = "hot", spec = { tex = t, book = "once", life = NumberRange.new(0.32), size = FXKit.seqT({ 0, size * 0.55, 0.4, size, 1, size * 1.08 }),
		alpha = FXKit.seqT({ 0, 0, 0.7, 0.1, 1, 1 }), rot = NumberRange.new(0, 360), zoff = 1 } } else nil
end

-- a ring grown from `from` to `to` studs over `seconds`; flat = lies across the holder's Top (the floor) instead of
-- facing the camera
function R.ring(from: number, to: number, seconds: number, flat: boolean?, alpha: number?): Layer?
	local t = FXKit.T.ringHd or FXKit.T.ring
	local a = alpha or 0.05
	return if t then { n = 1, tint = "soft", spec = { tex = t, life = NumberRange.new(seconds), size = FXKit.seqT({ 0, math.min(from, 100), 1, math.min(to, 100) }),
		alpha = FXKit.seqT({ 0, a, 0.55, a + (1 - a) * 0.35, 1, 1 }), rot = NumberRange.new(0, 360),
		orient = if flat then VP else nil, speed = if flat then NumberRange.new(0.01) else nil, spread = if flat then Vector2.zero else nil } } else nil
end

function R.cubes(n: number, speed: number, size: number?): Layer?
	local t = FXKit.T.cubes
	local s = size or 1
	return if t then { n = n, tint = "flat", spec = { tex = t, book = "pick", grid = 2, light = 0, influence = 0, life = NumberRange.new(0.7, 1.15),
		size = FXKit.seq({ s, s * 0.9, 0 }, 0.3), alpha = FXKit.seqT({ 0, 0, 0.8, 0, 1, 1 }), speed = NumberRange.new(speed * 0.55, speed),
		drag = 1.5, accel = Vector3.new(0, -60, 0), spin = NumberRange.new(-260, 260) } } else nil
end

-- paper in two tones (two layers)
function R.confetti(n: number, c1: Color3, c2: Color3, speed: number?): { Layer }
	local t = FXKit.T.confetti
	if not t then
		return {}
	end
	local function one(c: Color3, k: number): Layer
		return { n = k, spec = { tex = t, book = "loop", fps = NumberRange.new(14, 24), light = 0, influence = 0, color = ColorSequence.new(c),
			life = NumberRange.new(1.4, 2.2), size = FXKit.seq({ 0.9 }, 0.3), alpha = FXKit.fade(0, 0.04, 0.8),
			speed = NumberRange.new((speed or 28) * 0.5, speed or 28), drag = 2.6, accel = Vector3.new(0, -14, 0), spin = NumberRange.new(-200, 200) } }
	end
	return { one(c1, math.ceil(n / 2)), one(c2, math.floor(n / 2)) }
end

function R.stars(n: number, speed: number?): Layer?
	local t = FXKit.T.star5 or FXKit.T.star4
	return if t then { n = n, tint = "flat", spec = { tex = t, light = if FXKit.T.star5 then 0 else 1, influence = 0, life = NumberRange.new(0.9, 1.4),
		size = FXKit.seq({ 1.3, 1, 0 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.75), speed = NumberRange.new((speed or 22) * 0.45, speed or 22),
		drag = 2, accel = Vector3.new(0, -18, 0), spin = NumberRange.new(-120, 120) } } else nil
end

function R.embers(n: number, speed: number?): Layer?
	local t = FXKit.T.ember
	return if t then { n = n, tint = "hot", spec = { tex = t, life = NumberRange.new(0.5, 1.0), size = FXKit.seq({ 0.45, 0.25, 0 }, 0.3),
		alpha = FXKit.fade(0, 0.05, 0.6), speed = NumberRange.new((speed or 30) * 0.4, speed or 30), drag = 3, accel = Vector3.new(0, 6, 0) } } else nil
end

function R.smoke(n: number, size: number): Layer?
	local t = FXKit.T.smoke
	return if t then { n = n, tint = "soft", spec = { tex = t, book = "once", light = 0.2, influence = 0.3, life = NumberRange.new(1.1, 1.7),
		size = FXKit.seq({ size * 0.5, size }, 0.2), alpha = FXKit.fade(0.45, 0.1, 0.5), speed = NumberRange.new(3, 8), drag = 1.2, accel = Vector3.new(0, 2, 0) } } else nil
end

function R.twinkles(n: number): Layer?
	local t = FXKit.T.twinkle
	return if t then { n = n, tint = "soft", spec = { tex = t, book = "loop", life = NumberRange.new(0.8, 1.4), size = FXKit.seq({ 0.6, 1.2, 0.4 }, 0.3),
		alpha = FXKit.fade(0, 0.15, 0.7), speed = NumberRange.new(2, 7), drag = 1, accel = Vector3.new(0, 4, 0) } } else nil
end

-- a list of layers and layer lists, nils dropped
function FXKit.layers(...: any): { Layer }
	local out = {}
	for i = 1, select("#", ...) do
		local v = select(i, ...)
		if type(v) == "table" then
			if v.spec then
				table.insert(out, v)
			else
				for _, l in v do
					table.insert(out, l)
				end
			end
		end
	end
	return out
end

-- layered bursts -------------------------------------------------------------------------------------------------------

-- tint: nil keeps the spec's colour; "flat" = the burst colour; "hot" = white core to it; "soft" = half-white to it.
-- flash: a flash / streak layer
-- mid: from the holder's middle, where the other layers start on its rim (2026-12-26: a ring round thrown blocks)
export type Layer = { spec: Spec, n: number, tint: string?, flash: boolean?, mid: boolean? }
export type Built = { e: ParticleEmitter, n: number, tint: string?, flash: boolean, last: Color3? }
export type Burst = { part: BasePart, layers: { Built } }

function FXKit.burst(parent: Instance, name: string, layers: { Layer }): Burst
	local p = Instance.new("Part")
	p.Name = "FX_" .. name
	p.Size = Vector3.new(1, 1, 1)
	p.Transparency = 1
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.Parent = parent
	local built: { Built } = {}
	for _, l in layers do
		local host: Instance = p
		if l.mid then
			host = Instance.new("Attachment")
			host.Parent = p
		end
		table.insert(built, { e = FXKit.emitter(host, l.spec), n = l.n, tint = l.tint, flash = l.flash == true, last = nil })
	end
	return { part = p, layers = built }
end

local function tintOf(mode: string, c: Color3): ColorSequence
	if mode == "hot" then
		return ColorSequence.new(WHITE:Lerp(c, 0.35), c)
	elseif mode == "soft" then
		return ColorSequence.new(WHITE:Lerp(c, 0.5), c)
	end
	return ColorSequence.new(c)
end

-- emits every layer at `cf` (the holder's Top is the emission axis: flat rings lie across it). `scale` multiplies the
-- counts; `budget` caps the total. Particles live in world space, so the holder can move on at once. Returns the count.
-- (_ was Reduced Motion, which halved it: nothing does now)
function FXKit.play(b: Burst, cf: CFrame, color: Color3?, scale: number?, _: boolean?, budget: Budget?): number
	b.part.CFrame = cf
	local k = (scale or 1) * FXKit.DeviceScale
	local total = 0
	for _, l in b.layers do
		local n = math.max(if l.n >= 1 then 1 else 0, math.floor(l.n * k + 0.5))
		if budget then
			n = FXKit.take(budget, n)
		end
		if n > 0 then
			if color and l.tint and l.last ~= color then
				l.last = color
				l.e.Color = tintOf(l.tint, color)
			end
			l.e:Emit(n)
			total += n
		end
	end
	return total
end

-- pictures (ids or instances) are in memory when this returns. A bare id string has no type and is always refused (measured 2026-12-22),
-- so each goes into an ImageLabel
function FXKit.load(list: { any })
	local out: { Instance } = {}
	for _, v in list do
		if type(v) == "string" then
			local im = Instance.new("ImageLabel")
			im.Image = v
			v = im
		end
		table.insert(out, v)
	end
	pcall(ContentProvider.PreloadAsync, ContentProvider, out)
end

return FXKit
