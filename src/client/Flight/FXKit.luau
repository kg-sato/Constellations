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
-- Pure on require (only reads UIAssetIds). Nothing here runs per frame.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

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
	burst = tex("vfx_burst_fb"), -- 4x4 flipbook fireball (OneShot)
	smoke = tex("vfx_smoke_fb"), -- 4x4 flipbook smoke puff (OneShot)
	shock = tex("vfx_shock_fb"), -- 4x4 flipbook expanding ring (OneShot)
	bolt = tex("vfx_bolt"), -- Beam strip, tiles along U
	beamSoft = tex("vfx_beam_soft"), -- Beam strip: soft light shaft with flowing bands
	shard = tex("vfx_shard"),
	flare = tex("vfx_flare"),
	line = tex("vfx_speedline"), -- head on top, tapering tail
	ember = tex("vfx_ember"),
	-- Day 8
	twinkle = tex("vfx_twinkle_fb"), -- 4x4 flipbook four-point sparkle (Loop)
	flame = tex("vfx_flame_fb"), -- 4x4 flipbook flame lick (Loop)
	lightning = tex("vfx_lightning_fb"), -- 4x4 flipbook electric spark (Loop / Random)
	wisp = tex("vfx_wisp"), -- tall soft wisp with an S-curved core line
	dust = tex("vfx_dust"), -- soft noisy puff, lit top left
	bubble = tex("vfx_bubble"),
	feather = tex("vfx_feather"),
	petal = tex("vfx_petal"),
	snow = tex("vfx_snowflake"),
	heart = tex("vfx_heart"),
	gear = tex("vfx_gear"),
	rune = tex("vfx_rune_ring"), -- flat summoning circle
	vortex = tex("vfx_vortex"),
	nebula = tex("vfx_nebula"), -- cloudy cosmic puff with star specks
	rain = tex("vfx_raindrop"), -- thin streak, bright head at the bottom
	trail = tex("vfx_trail_soft"), -- Trail / Beam strip, bright at U 0 fading to U 1
	godray = tex("vfx_godray"), -- Beam strip: soft rays
	rainbow = tex("vfx_rainbow"), -- Beam strip, COLOURED (use a white Color)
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
	book: string?, -- "once" | "loop" | "random": a 4x4 flipbook ("once" plays over each particle's life)
	fps: NumberRange?, -- loop / random flipbook frame rate
	dir: Enum.NormalId?,
	zoff: number?,
	locked: boolean?,
	shape: Enum.ParticleEmitterShape?,
	style: Enum.ParticleEmitterShapeStyle?,
	partial: number?,
	name: string?,
}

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
	e.Rotation = o.rot or NumberRange.new(0, 360)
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
	end
	if o.book then
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		if o.book == "once" then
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

-- up to n particles out of the bucket (refilled at perSec, never above cap)
function FXKit.take(b: Budget, n: number): number
	local now = os.clock()
	b.left = math.min(b.cap, b.left + (now - b.at) * b.perSec)
	b.at = now
	local k = math.max(0, math.min(math.floor(n), math.floor(b.left)))
	b.left -= k
	return k
end

-- layered bursts -------------------------------------------------------------------------------------------------------

-- tint: nil keeps the spec's colour; "flat" = the burst colour; "hot" = white core to it; "soft" = half-white to it.
-- flash: a flash / streak layer, skipped under ReducedMotion (every other layer emits half)
export type Layer = { spec: Spec, n: number, tint: string?, flash: boolean? }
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
		table.insert(built, { e = FXKit.emitter(p, l.spec), n = l.n, tint = l.tint, flash = l.flash == true, last = nil })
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
function FXKit.play(b: Burst, cf: CFrame, color: Color3?, scale: number?, reduced: boolean?, budget: Budget?): number
	b.part.CFrame = cf
	local k = (scale or 1) * (if reduced then 0.5 else 1)
	local total = 0
	for _, l in b.layers do
		if reduced and l.flash then
			continue
		end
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

return FXKit
