--!strict
-- RevealStage (Day 3): the Aerial Fall FX rig for the Icarus freefall -> Saved by Pets cutscene
-- (docs/DAY3_CUTSCENE_SPEC.md). Everything plays in open sky around the falling player: no dais, no far set, no teleport
-- (the Day 2 boxed stages 3,000 studs behind the hub are gone). Client-local parts under workspace.AerialFX, all anchored,
-- non-colliding, not touchable or queryable, no shadows.
--   Begin(tier, reduced)            pools recycled past the falling player: vertical speedlines, constellations (Day 13,
--                                   they were cloud chunks; gold for Legendary, violet for Mythic) and, for Secret, prismatic shards.
--   Step(dt, centre, v)             moves the pools upward around `centre` at the virtual fall speed v (studs/s).
--   Shockwave(pos, color, r, secs)  flat ring of blocks growing outward.  Comet(p0, p1, p2, color, secs) glowing streak + trail.
--   GoldRays(c) GoldPillar(c, away) RuneRing(pos, r) Lightning(c) Fissures(c, toCam) Orb(c, r) Nova(c, r)
--   RainbowBeams(c, away) Lanterns(c, r)  tier set pieces placed around the catch spot.
--   Bolt(a, b, color, width)        Day 17: one aimed strike from a to b (RevealBeats); drawn by RevealBolt.
--   Fit(model, tier)                3-point light rig from the pet's final-size box (key camera side above, coloured
--                                   rim behind, soft fill from below).
--   Day 4 rarity ladder: Star(color) a guardian star circling the falling player, StarColor(color, rank) one rung up
--   (recolour, tighter and faster orbit, sparkle burst), StarPos(), StarEnd(); Pulse(centre, color, rank) rings the
--   player falls through; Tint(color) recolours the speedlines; Shift(tier) turns the neutral fall into a tier's set
--   (cloud tints, Secret shards) when the ladder reaches that tier.
--   End()                           destroys everything.
-- ReducedMotion: no flicker, no spin on the set pieces; the pools still drift (they carry the fall) but slower.
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RevealBolt = require((script.Parent :: Instance):WaitForChild("RevealBolt") :: ModuleScript) :: any

local okIds, UIAssetIds = pcall(function()
	return require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UIAssetIds", 5) :: ModuleScript)
end)
local function tex(name: string): string?
	return if okIds and type(UIAssetIds) == "table" then UIAssetIds[name] else nil
end
local STAR_TEX, SPARK_TEX = tex("vfx_star4"), tex("vfx_spark")
-- Day 7 textures (tools/art/vfx_textures.py --day7, uploaded by tools/vfx_upload.py). Each set piece below checks its
-- own texture and keeps its Day 6 Part / adornment version while that id is nil, so before the upload nothing changes.
local FX = {
	burst = tex("vfx_burst_fb"), -- 4x4 flipbook fireball
	smoke = tex("vfx_smoke_fb"), -- 4x4 flipbook smoke puff
	ring = tex("vfx_cubering"), -- a flat ring laid of blocks
	cubeglow = tex("vfx_cubeglow_fb"), -- 2x2 sheet: a cube in the halo of the old ember
	bolt = tex("vfx_bolt_long"), -- Beam strip, tiles along its length
	shard = tex("vfx_shard"),
	flare = tex("vfx_flare"),
	line = tex("vfx_speedline"),
	ember = tex("vfx_ember"),
}
-- Day 8 textures (tools/art/vfx_textures.py --day8). Each Day 8 layer below checks its own id and adds nothing while
-- it is nil, so before the upload the reveals look exactly as on Day 7.
local FX8 = {
	rune = tex("vfx_rune_ring"), -- flat summoning circle
	vortex = tex("vfx_vortex"), -- four-arm spiral
	godray = tex("vfx_godray"), -- Beam strip of soft rays
	zap = tex("vfx_lightning_fb"), -- 4x4 flipbook electric spark (Random)
	nebula = tex("vfx_nebula"),
	twinkle = tex("vfx_twinkle_fb"), -- 4x4 flipbook sparkle (Loop)
	flame = tex("vfx_flame_fb"), -- 4x4 flipbook flame lick (Loop)
	wisp = tex("vfx_wisp"),
}

local M = {}

local WHITE = Color3.new(1, 1, 1)
local GOLD = Color3.fromRGB(255, 200, 70)
local CYAN = Color3.fromRGB(80, 230, 255)
local MAG = Color3.fromRGB(255, 70, 210)
local NEON = Enum.Material.Neon
local BALL = Enum.PartType.Ball
local CYL = Enum.PartType.Cylinder

local RIG: { [string]: { Color3 } } = {
	Pop = { Color3.fromRGB(255, 248, 236), Color3.fromRGB(200, 226, 255), Color3.fromRGB(220, 235, 255) },
	GoldBeam = { Color3.fromRGB(255, 246, 226), Color3.fromRGB(255, 200, 90), Color3.fromRGB(200, 226, 255) },
	DarkOrbit = { Color3.fromRGB(240, 232, 255), MAG, Color3.fromRGB(120, 210, 255) },
	Blackout = { Color3.fromRGB(255, 248, 236), CYAN, Color3.fromRGB(255, 210, 150) },
}
-- Day 4: the hero close-up holds the pet at a third of the screen for seconds; at the Day 3 powers (0.6 to 1) the rig
-- washed the bright vertex colours to pale glare there, so the day tiers run it low and the night tiers at half
local RIG_POWER: { [string]: number } = { Blackout = 0.5, Pop = 0.28, DarkOrbit = 0.5, GoldBeam = 0.32 } -- cream armour bloomed to white at full power; the cyan Storm Dragon washed to white-cyan under the Mythic rig
-- Day 13: the constellations that pass the falling player in place of the cloud chunks: star colour, line colour
local STAR_TINT: { [string]: { Color3 } } = {
	Pop = { WHITE, Color3.fromRGB(120, 215, 255) },
	GoldBeam = { Color3.fromRGB(255, 240, 190), Color3.fromRGB(255, 190, 70) },
	DarkOrbit = { Color3.fromRGB(255, 190, 240), Color3.fromRGB(190, 110, 255) },
	Blackout = { Color3.fromRGB(200, 255, 250), CYAN },
}
local PRISM = { Color3.fromRGB(120, 240, 255), Color3.fromRGB(255, 140, 230), Color3.fromRGB(190, 150, 255), Color3.fromRGB(255, 236, 150) }

type Mover = { part: BasePart, off: Vector3, k: number, spin: number }

local root: Folder? = nil
local anchor: Part? = nil -- adornee for ring adornments
local lines: { Mover } = {}
local clouds: { { parts: { BasePart }, offs: { Vector3 }, rots: { CFrame }?, centre: Vector3, k: number, out: number? } } = {}
local shards: { Mover } = {}
local spinners: { { part: BasePart, pivot: CFrame, off: CFrame, rate: number, t: number } } = {} -- orbit pivot * spin * off
local reducedMode = false
local tierNow = "Pop"
type Star = { part: BasePart, emit: ParticleEmitter?, trail: Trail, ang: number, r: number, rate: number, y: number }
local star: Star? = nil
-- Day 7 speedlines: four emitter slabs round a square hole under the player (the old 26 neon sticks re-placed every
-- frame). Particles are locked to the slabs, which follow the player; TimeScale carries the virtual fall speed, so the
-- slow-mo beats and the catch slow and freeze the lines smoothly instead of teleporting them
type LineRig = { parts: { BasePart }, offs: { Vector3 }, emit: { ParticleEmitter }, len: number, ts: number? }
local lineRig: LineRig? = nil
local LINE_VMAX = 136 -- VIRTUAL_V 85 x the 1.6 clamp in CutsceneClient: the fastest the lines are ever asked to move
local rng = Random.new()
local SPAN = 70 -- pool items wrap within +-SPAN studs of the player vertically

local function part(size: Vector3, cf: CFrame, color: Color3, material: Enum.Material?, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	if shape then
		p.Shape = shape
	end
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = root
	return p
end

local function fadeOut(p: Instance, seconds: number, props: { [string]: any }?)
	local goal: { [string]: any } = props or {}
	if p:IsA("BasePart") and goal.Transparency == nil then
		goal.Transparency = 1
	end
	pcall(function()
		TweenService:Create(p, TweenInfo.new(seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), goal):Play()
	end)
	task.delay(seconds + 0.05, function()
		p:Destroy()
	end)
end

-- Day 7 particle kit -------------------------------------------------------------------------------------------------
-- Burst counts come out of a per-reveal budget (reset in Begin): the Secret set (nova, shockwave, orb shatter) and the
-- Mythic triple nova stay well under it, a stray extra call can never flood the screen
local BUDGET = 950 -- Day 8: 700 + the summon, implosion, zap, nebula and twinkle layers
local budget = BUDGET

local function take(n: number): number
	local k = math.max(0, math.min(math.floor(n), budget))
	budget -= k
	return k
end

local function seqOf(points: { number }): NumberSequence
	-- evenly spaced keypoints over the particle life
	local kp = {}
	for i, v in points do
		table.insert(kp, NumberSequenceKeypoint.new((i - 1) / (#points - 1), v))
	end
	return NumberSequence.new(kp)
end

type EmitSpec = {
	tex: string,
	life: NumberRange,
	size: NumberSequence,
	alpha: NumberSequence,
	color: ColorSequence,
	speed: NumberRange?,
	drag: number?,
	light: number?,
	influence: number?,
	spread: Vector2?,
	rot: NumberRange?,
	spin: NumberRange?,
	accel: Vector3?,
	orient: Enum.ParticleOrientation?,
	book: boolean?, -- a 4x4 flipbook played once over each particle's life
	loop: string?, -- Day 8: a 4x4 flipbook that loops ("loop") or jumps to a random frame ("random"); "pick" = one of a 2x2 sheet each
	fps: NumberRange?,
	dir: Enum.NormalId?,
	zoff: number?,
	locked: boolean?,
}

local function emitterOf(parent: Instance, o: EmitSpec): ParticleEmitter
	if o.tex == FX.ember and FX.cubeglow then -- (owner, 2026-12-22: one blocky cartoon style) a spark is a cube in the same halo
		o = table.clone(o)
		o.tex, o.loop = FX.cubeglow, "pick"
	end
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.Rate = 0
	e.Texture = o.tex
	e.Lifetime = o.life
	e.Size = o.size
	e.Transparency = o.alpha
	e.Color = o.color
	e.Speed = o.speed or NumberRange.new(0)
	e.Drag = o.drag or 0
	e.LightEmission = o.light or 1
	e.LightInfluence = o.influence or 0
	e.SpreadAngle = o.spread or Vector2.new(180, 180)
	e.Rotation = o.rot or NumberRange.new(0, 360)
	e.RotSpeed = o.spin or NumberRange.new(0)
	e.Acceleration = o.accel or Vector3.zero
	e.Orientation = o.orient or Enum.ParticleOrientation.FacingCamera
	e.EmissionDirection = o.dir or Enum.NormalId.Top
	e.ZOffset = o.zoff or 0
	e.LockedToPart = o.locked == true
	if o.book then
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	elseif o.loop == "pick" then
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2
		e.FlipbookMode = Enum.ParticleFlipbookMode.Loop
		e.FlipbookFramerate = NumberRange.new(0)
		e.FlipbookStartRandom = true
	elseif o.loop then
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		e.FlipbookMode = if o.loop == "random" then Enum.ParticleFlipbookMode.Random else Enum.ParticleFlipbookMode.Loop
		e.FlipbookFramerate = o.fps or NumberRange.new(18, 26)
		e.FlipbookStartRandom = true
	end
	e.Parent = parent
	return e
end

-- an invisible anchor at `cf` that emits `n` particles of each spec once and cleans itself up
local function emitOnce(cf: CFrame, specs: { { spec: EmitSpec, n: number } })
	if not root then
		return
	end
	local a = part(Vector3.new(0.2, 0.2, 0.2), cf, WHITE)
	a.Transparency = 1
	local longest = 0
	for _, s in specs do
		local n = take(s.n)
		if n > 0 then
			emitterOf(a, s.spec):Emit(n)
			longest = math.max(longest, s.spec.life.Max)
		end
	end
	task.delay(longest + 0.3, function()
		a:Destroy()
	end)
end

-- fades a Beam or ParticleEmitter (NumberSequence transparency, not tweenable) through a tweened NumberValue
local function fadeSeq(obj: Beam | ParticleEmitter, from: number, to: number, seconds: number, destroy: boolean?)
	local nv = Instance.new("NumberValue")
	nv.Value = from
	-- the object's own alpha envelope (fade-in, hold, fade-out over its life or length) is kept and scaled, not
	-- flattened to one value
	local base = ((obj :: any).Transparency :: NumberSequence).Keypoints
	local function apply()
		if obj.Parent then
			local k = 1 - math.clamp(nv.Value, 0, 1)
			local kps = table.create(#base)
			for i, kp in base do
				kps[i] = NumberSequenceKeypoint.new(kp.Time, 1 - (1 - kp.Value) * k, kp.Envelope)
			end
			(obj :: any).Transparency = NumberSequence.new(kps)
		end
	end
	apply()
	nv.Changed:Connect(apply)
	TweenService:Create(nv, TweenInfo.new(seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Value = to }):Play()
	task.delay(seconds + 0.05, function()
		nv:Destroy()
		if destroy then
			obj:Destroy()
		end
	end)
end

-- a jagged electric line through `pts` drawn as bolt-textured Beams on one holder; the segments light up one after
-- another over `grow` seconds (the strike travels instead of popping in whole), crawl, then fade over `fade`
local function boltPath(pts: { Vector3 }, color: Color3, width: number, grow: number, hold: number, fade: number, name: string?)
	local tx = FX.bolt
	if not root or not tx or #pts < 2 then
		return
	end
	local holder = part(Vector3.new(0.2, 0.2, 0.2), CFrame.new(pts[1]), WHITE)
	holder.Transparency = 1
	holder.Name = name or "Bolt"
	local atts: { Attachment } = {}
	for _, q in pts do
		local at = Instance.new("Attachment")
		at.Position = q - pts[1] -- the holder sits at pts[1], unrotated
		at.Parent = holder
		table.insert(atts, at)
	end
	local n = #pts - 1
	for i = 1, n do
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1 = atts[i], atts[i + 1]
		b.Texture = tx
		b.TextureMode = Enum.TextureMode.Stretch
		b.TextureLength = 1
		b.TextureSpeed = rng:NextNumber(1.5, 3) * (if reducedMode then 0.3 else 1) -- the fork crawls along the segment
		b.Color = ColorSequence.new(WHITE:Lerp(color, 0.35), color)
		b.LightEmission = 1
		b.LightInfluence = 0
		b.FaceCamera = true
		b.Segments = 1
		b.Width0 = width
		b.Width1 = width * 0.85
		b.Transparency = NumberSequence.new(1)
		b.Parent = holder
		task.delay(grow * (i - 1) / n, function()
			if b.Parent then
				b.Transparency = NumberSequence.new(0)
				task.delay(math.max(0, hold - grow * (i - 1) / n), function()
					if b.Parent then
						fadeSeq(b, 0, 1, fade)
					end
				end)
			end
		end)
	end
	task.delay(grow + hold + fade + 0.1, function()
		holder:Destroy()
	end)
end

local grounded = false -- Day 9: this reveal plays on the ground (Ground), so nothing rushes past any more

-- Day 13: a star's four-point glint (camera-facing, `size` studs), drawn over its neon ball
local function glint(p: BasePart, size: number, color: Color3)
	if not STAR_TEX then
		return
	end
	local bb = Instance.new("BillboardGui")
	bb.Name = "Glint"
	bb.Size = UDim2.fromScale(size, size)
	bb.LightInfluence = 0
	bb.Adornee = p
	local img = Instance.new("ImageLabel")
	img.BackgroundTransparency = 1
	img.Size = UDim2.fromScale(1, 1)
	img.Image = STAR_TEX
	img.ImageColor3 = color
	img.Rotation = rng:NextNumber(0, 45)
	img.Parent = bb
	bb.Parent = p
end

-- pools ---------------------------------------------------------------------------------------------------------------

local function ring(r0: number, r1: number): Vector3
	local a = rng:NextNumber(0, math.pi * 2)
	local r = rng:NextNumber(r0, r1)
	return Vector3.new(math.cos(a) * r, rng:NextNumber(-SPAN, SPAN), math.sin(a) * r)
end

-- Day 12: the stage alone (folder, anchor, budget) for the hub scenes of Cinematics: no speed lines, no clouds
function M.Open(tier: string, reduced: boolean)
	M.End()
	tierNow = tier
	reducedMode = reduced
	grounded = false
	local f = Instance.new("Folder")
	f.Name = "AerialFX"
	f.Parent = workspace
	root = f
	anchor = part(Vector3.new(0.2, 0.2, 0.2), CFrame.new(), WHITE)
	;(anchor :: Part).Transparency = 1
	budget = BUDGET
end

function M.Begin(tier: string, reduced: boolean)
	M.Open(tier, reduced)
	-- vertical speedlines: thin bright streaks rushing up past the player (the "wind tunnel")
	local lineColor = if tier == "DarkOrbit" then Color3.fromRGB(200, 210, 255) elseif tier == "Blackout" then Color3.fromRGB(190, 240, 255) else WHITE
	budget = BUDGET
	local lineTex = FX.line
	if lineTex then
		-- slabs cover 4..22 studs out (the Day 6 ring) less the corners' extra reach; ~45 lines in view at full speed
		-- (Day 6: 26). Life 1.0-1.15 s at 0.85-1 x LINE_VMAX carries a line through the +-SPAN column
		local rig: LineRig = { parts = {}, offs = {}, emit = {}, len = 12 }
		-- the fifth slab is the full column: it emits 26 lines once so the fall opens with lines everywhere, as Day 6 did
		for i, slab in { { Vector3.new(0, 0, 13), Vector3.new(44, 0.2, 18) }, { Vector3.new(0, 0, -13), Vector3.new(44, 0.2, 18) }, { Vector3.new(13, 0, 0), Vector3.new(18, 0.2, 8) }, { Vector3.new(-13, 0, 0), Vector3.new(18, 0.2, 8) }, { Vector3.new(0, SPAN * 0.85, 0), Vector3.new(40, SPAN * 1.7, 40) } } do
			local off = slab[1] - Vector3.new(0, SPAN, 0)
			local p = part(slab[2], CFrame.new(off), WHITE)
			p.Transparency = 1
			local e = emitterOf(p, {
				tex = lineTex,
				life = NumberRange.new(1.0, 1.15),
				size = NumberSequence.new(12),
				alpha = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.1, 0.3), NumberSequenceKeypoint.new(0.8, 0.4), NumberSequenceKeypoint.new(1, 1) }),
				color = ColorSequence.new(lineColor),
				speed = NumberRange.new(LINE_VMAX * 0.85, LINE_VMAX),
				spread = Vector2.zero,
				rot = NumberRange.new(0),
				orient = Enum.ParticleOrientation.FacingCameraWorldUp,
				dir = Enum.NormalId.Top,
				locked = true,
			})
			e.TimeScale = 0
			if i <= 4 then
				e.Rate = 40 * (slab[2].X * slab[2].Z) / 1872 -- 40 a second in all, shared by area
				e.Enabled = true
			else
				e:Emit(26)
			end
			table.insert(rig.parts, p)
			table.insert(rig.offs, off)
			table.insert(rig.emit, e)
		end
		lineRig = rig
	end
	for _ = 1, (if lineTex then 0 else 26) do
		local off = ring(4, 22)
		local p = part(Vector3.new(0.12, 10, 0.12), CFrame.new(off), lineColor, NEON)
		p.Transparency = 0.45
		table.insert(lines, { part = p, off = off, k = rng:NextNumber(1.0, 1.6), spin = 0 })
	end
	-- Day 13 (owner: "can it not spawn in clouds when falling down and have something else instead?"): constellations
	-- rush past instead of cloud chunks: four to six neon stars with a glint each, joined by thin lines. A constellation is
	-- one entry of `clouds`, so Step, Shift, Ground, BlowClouds and ClearClouds drive it as they drove a chunk.
	local tint = STAR_TINT[tier] or STAR_TINT.Pop
	for _ = 1, (if tier == "Blackout" then 4 else 7) do
		local centre = ring(18, 48)
		local parts, offs, rots, pts = {}, {}, {}, {}
		local n = rng:NextInteger(4, 6)
		for i = 1, n do
			local o = Vector3.new(rng:NextNumber(-8, 8), rng:NextNumber(-7, 7), rng:NextNumber(-5, 5))
			local s = rng:NextNumber(0.7, 1.5)
			local p = part(Vector3.one * s, CFrame.new(centre + o), tint[1], NEON, Enum.PartType.Ball)
			glint(p, s * 4, tint[1])
			pts[i] = o
			table.insert(parts, p)
			table.insert(offs, o)
			table.insert(rots, CFrame.identity)
		end
		for i = 2, n do -- a path through the stars, now and then a branch back to an earlier one
			local a, b = pts[if i > 2 and rng:NextNumber() < 0.3 then rng:NextInteger(1, i - 2) else i - 1], pts[i]
			local rot = CFrame.lookAt(Vector3.zero, b - a).Rotation
			local p = part(Vector3.new(0.14, 0.14, (b - a).Magnitude), CFrame.new(centre + (a + b) / 2) * rot, tint[2], NEON)
			p.Transparency = 0.4
			table.insert(parts, p)
			table.insert(offs, (a + b) / 2)
			table.insert(rots, rot)
		end
		table.insert(clouds, { parts = parts, offs = offs, rots = rots, centre = centre, k = rng:NextNumber(0.55, 0.85) })
	end
	-- Secret: giant translucent prismatic crystal shards shooting upward
	if tier == "Blackout" then
		M.Shards()
	end
end

function M.Shards()
	if not root or grounded or #shards > 0 then
		return
	end
	for i = 1, 14 do
		local off = ring(9, 34)
		local h = rng:NextNumber(5, 12)
		local p = part(Vector3.new(h * 0.32, h, h * 0.32), CFrame.new(off) * CFrame.Angles(0, math.rad(45), 0), PRISM[(i % #PRISM) + 1], Enum.Material.Glass)
		p.Transparency = 0.25
		table.insert(shards, { part = p, off = off, k = rng:NextNumber(1.1, 1.7), spin = rng:NextNumber(-1.5, 1.5) })
	end
end

-- Day 4: the fall starts neutral ("Pop") so the clouds do not give the rarity away; when the ladder reaches a tier its
-- set arrives: clouds turn to the tier tint over half a second, the Secret void thins them and brings the shards
-- fade the neon light planes and pillars ("Beam" parts) out: the gold rays when the ladder climbs past Legendary (they
-- hung in the night sky as yellow bars), and at the catch, where the pet's own backdrop takes over
function M.FadeBeams(seconds: number)
	for _, b in (if root then root:GetChildren() else {}) do
		if b.Name == "Beam" and b:IsA("BasePart") then
			b.Name = "BeamOut"
			fadeOut(b, seconds)
		end
	end
end

function M.Shift(tier: string)
	if not root or tier == tierNow then
		return
	end
	if tierNow == "GoldBeam" then
		M.FadeBeams(0.4)
	end
	tierNow = tier
	local tint = STAR_TINT[tier] or STAR_TINT.Pop
	for ci, c in clouds do
		for _, p in c.parts do
			local isStar = (p :: Part).Shape == Enum.PartType.Ball
			local goal: { [string]: any } = { Color = if isStar then tint[1] else tint[2] }
			local gone = tier == "Blackout" and ci > 3 -- the Secret void thins them
			if gone then
				goal.Transparency = 1
			end
			TweenService:Create(p, TweenInfo.new(0.5), goal):Play()
			local bb = p:FindFirstChild("Glint")
			local img = bb and bb:FindFirstChildOfClass("ImageLabel")
			if img then
				TweenService:Create(img, TweenInfo.new(0.5), { ImageColor3 = tint[1], ImageTransparency = if gone then 1 else 0 }):Play()
			end
		end
	end
	if tier == "Blackout" then
		M.Shards()
	end
end

-- recolour the speedlines (one ladder rung)
function M.Tint(color: Color3)
	local c = color:Lerp(WHITE, 0.35)
	for _, m in lines do
		m.part.Color = c
	end
	if lineRig then
		for _, e in lineRig.emit do
			e.Color = ColorSequence.new(c)
		end
	end
end

-- two rings a little under the player: the fall carries the player through them
function M.Pulse(centre: Vector3, color: Color3, rank: number)
	M.Shockwave(centre - Vector3.new(0, 9, 0), color, 15 + rank * 2, 0.55)
	M.Shockwave(centre - Vector3.new(0, 15, 0), color:Lerp(WHITE, 0.5), 10 + rank * 2, 0.45)
end

-- the guardian star: a bright point with a sparkle trail circling the falling player (moved in Step)
function M.Star(color: Color3)
	if not root or star then
		return
	end
	local p = part(Vector3.new(1.3, 1.3, 1.3), CFrame.new(0, -500, 0), color:Lerp(WHITE, 0.4), NEON, BALL)
	local a0 = Instance.new("Attachment")
	a0.Position = Vector3.new(0, 0.6, 0)
	a0.Parent = p
	local a1 = Instance.new("Attachment")
	a1.Position = Vector3.new(0, -0.6, 0)
	a1.Parent = p
	local tr = Instance.new("Trail")
	tr.Attachment0, tr.Attachment1 = a0, a1
	tr.Color = ColorSequence.new(color:Lerp(WHITE, 0.5), color)
	tr.Transparency = NumberSequence.new(0.05, 1)
	tr.Lifetime = 0.5
	tr.LightEmission = 1
	tr.FaceCamera = true
	tr.WidthScale = NumberSequence.new(1, 0.1)
	tr.Parent = p
	local e: ParticleEmitter? = nil
	if STAR_TEX then
		local pe = Instance.new("ParticleEmitter")
		pe.Texture = STAR_TEX
		pe.Rate = if reducedMode then 8 else 22
		pe.Lifetime = NumberRange.new(0.35, 0.7)
		pe.Speed = NumberRange.new(0.5, 2.5)
		pe.SpreadAngle = Vector2.new(180, 180)
		pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.1), NumberSequenceKeypoint.new(1, 0) })
		pe.Transparency = NumberSequence.new(0, 0.7)
		pe.Rotation = NumberRange.new(0, 360)
		pe.RotSpeed = NumberRange.new(-160, 160)
		pe.LightEmission = 1
		pe.LightInfluence = 0
		pe.Color = ColorSequence.new(WHITE, color)
		pe.Parent = p
		e = pe
	end
	star = { part = p, emit = e, trail = tr, ang = rng:NextNumber(0, math.pi * 2), r = 11, rate = 2.6, y = -1 }
end

-- one rung up the ladder: new colour, a tighter and faster orbit, a sparkle burst
function M.StarColor(color: Color3, rank: number)
	local s = star
	if not s then
		return
	end
	s.part.Color = color:Lerp(WHITE, 0.4)
	s.trail.Color = ColorSequence.new(color:Lerp(WHITE, 0.5), color)
	s.r = math.max(6, 11 - rank * 0.7)
	s.rate = 2.6 + rank * 0.55
	local sz = 1.3 + rank * 0.12
	s.part.Size = Vector3.new(sz, sz, sz)
	if s.emit then
		s.emit.Color = ColorSequence.new(WHITE, color)
		s.emit:Emit(math.min(10 + rank * 3, 30))
	end
end

function M.StarPos(): Vector3?
	return if star and star.part.Parent then star.part.Position else nil
end

function M.StarEnd()
	local s = star
	star = nil
	if s then
		if s.emit then
			s.emit.Enabled = false
		end
		s.part.Transparency = 1
		task.delay(0.8, function()
			s.part:Destroy()
		end)
	end
end

local moveParts: { BasePart } = {}
local moveCFs: { CFrame } = {}
local LENS_FADE = 6 -- studs past a piece's bounding sphere over which it fades back in

-- a cloud puff or shard rising through the chase camera filled the screen for a frame (a flash in the Secret fall):
-- fade each piece out as its bounding sphere nears the lens
local function lensFade(p: BasePart, at: Vector3, eye: Vector3?)
	if not eye then
		return
	end
	local u = 1 - ((at - eye).Magnitude - p.Size.Magnitude * 0.5) / LENS_FADE
	local ltm = if u <= 0 then 0 elseif u >= 1 then 1 else u
	if p.LocalTransparencyModifier ~= ltm then
		p.LocalTransparencyModifier = ltm
	end
end

-- starAt: what the guardian star circles (Day 9: the rarest pet's shape on the ground); default the player
function M.Step(dt: number, centre: Vector3, v: number, starAt: Vector3?)
	if not root then
		return
	end
	table.clear(moveParts)
	table.clear(moveCFs)
	local k = if reducedMode then 0.6 else 1
	local len = math.clamp(v * 0.14, 2, 16)
	local cam = workspace.CurrentCamera
	local eye = if cam then cam.CFrame.Position else nil
	for _, m in lines do
		local y = m.off.Y + v * m.k * k * dt
		if y > SPAN then
			local o = ring(4, 22)
			y = -SPAN + (y - SPAN)
			m.off = Vector3.new(o.X, y, o.Z)
		else
			m.off = Vector3.new(m.off.X, y, m.off.Z)
		end
		if math.abs(m.part.Size.Y - len) > 0.5 then
			m.part.Size = Vector3.new(0.12, len, 0.12)
		end
		table.insert(moveParts, m.part)
		table.insert(moveCFs, CFrame.new(centre + m.off))
	end
	for _, c in clouds do
		local out = c.out
		if out then -- blown outward from the player (BlowClouds), easing off
			local h = Vector3.new(c.centre.X, 0, c.centre.Z)
			if h.Magnitude > 0.1 then
				c.centre += h.Unit * out * dt
			end
			c.out = if out > 1 then out * math.exp(-1.5 * dt) else nil
		end
		local y = c.centre.Y + v * c.k * k * dt
		if y > SPAN + 20 then
			local o = ring(18, 48)
			c.centre = Vector3.new(o.X, -SPAN - 20, o.Z)
		else
			c.centre = Vector3.new(c.centre.X, y, c.centre.Z)
		end
		for i, p in c.parts do
			local at = centre + c.centre + c.offs[i]
			lensFade(p, at, eye)
			table.insert(moveParts, p)
			table.insert(moveCFs, if c.rots then CFrame.new(at) * c.rots[i] else CFrame.new(at))
		end
	end
	for _, m in shards do
		local y = m.off.Y + v * m.k * k * dt
		if y > SPAN then
			local o = ring(9, 34)
			m.off = Vector3.new(o.X, -SPAN, o.Z)
		else
			m.off = Vector3.new(m.off.X, y, m.off.Z)
		end
		lensFade(m.part, centre + m.off, eye)
		table.insert(moveParts, m.part)
		table.insert(moveCFs, CFrame.new(centre + m.off) * CFrame.Angles(0, os.clock() * m.spin, 0.15))
	end
	local lr = lineRig
	if lr then
		local ts = math.clamp(v * k / LINE_VMAX, 0, 1)
		local tsChanged = math.abs((lr.ts or -1) - ts) > 0.01
		lr.ts = ts
		for i, p in lr.parts do
			if tsChanged then
				lr.emit[i].TimeScale = ts
			end
			table.insert(moveParts, p)
			table.insert(moveCFs, CFrame.new(centre + lr.offs[i]))
		end
		if math.abs(lr.len - len) > 0.5 then -- the lines shorten in the slow-mo beats, as the Day 6 sticks did
			lr.len = len
			for _, e in lr.emit do
				e.Size = NumberSequence.new(len)
			end
		end
	end
	local st = star
	if st and st.part.Parent then
		st.ang += st.rate * (if reducedMode then 0.5 else 1) * dt
		local at = (starAt or centre) + Vector3.new(math.cos(st.ang) * st.r, st.y + math.sin(st.ang * 0.7) * 1.6, math.sin(st.ang) * st.r)
		table.insert(moveParts, st.part)
		table.insert(moveCFs, CFrame.new(at))
	end
	for i = #spinners, 1, -1 do
		local s = spinners[i]
		if not s.part.Parent then
			table.remove(spinners, i)
		else
			s.t += dt
			table.insert(moveParts, s.part)
			table.insert(moveCFs, s.pivot * CFrame.Angles(0, if reducedMode then 0 else s.t * s.rate, 0) * s.off)
		end
	end
	if #moveParts > 0 then
		workspace:BulkMoveTo(moveParts, moveCFs, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- the fall is over: speedlines and shards fade, the clouds drift on slowly
function M.Calm()
	M.StarEnd()
	for _, m in lines do
		fadeOut(m.part, 0.35)
	end
	local lr = lineRig
	lineRig = nil
	if lr then
		for i, e in lr.emit do
			e.Enabled = false
			fadeSeq(e, 0.3, 1, 0.35)
			local p = lr.parts[i]
			task.delay(0.45, function()
				p:Destroy()
			end)
		end
	end
	for _, m in shards do
		fadeOut(m.part, 0.5)
	end
	table.clear(lines)
	table.clear(shards)
end

-- Day 9, the landing: the fall's lines end at once and its cloud chunks fade; the set pieces play on the ground from here
-- (cloudsOnly: the flash through the cloud bank, still falling: the lines stay)
function M.Ground(cloudsOnly: boolean?)
	grounded = true
	if not cloudsOnly then
		M.Calm()
	end
	for _, c in clouds do
		for _, p in c.parts do
			fadeOut(p, 0.3)
			task.delay(0.35, function()
				p:Destroy()
			end)
		end
	end
	table.clear(clouds)
end

-- dust kicked up at `pos` on the ground: n puffs thrown outward over about r studs
function M.Dust(pos: Vector3, color: Color3, n: number, r: number, clear: number?) -- clear: how much shows through it
	local tx = FX.smoke
	if not tx then
		return
	end
	emitOnce(CFrame.new(pos), {
		{
			n = if reducedMode then math.ceil(n / 3) else n,
			spec = {
				tex = tx,
				life = NumberRange.new(0.4, 0.75),
				book = true,
				size = seqOf({ r * 0.2, r * 0.45, r * 0.5 }),
				alpha = seqOf(if clear then { clear, clear + 0.15, 1 } else { 0.05, 0.05, 0.3 }), -- (block cloud since 2026-12-22: solid, it breaks up by itself)
				color = ColorSequence.new(color:Lerp(WHITE, 0.55)),
				light = 0,
				influence = 1,
				speed = NumberRange.new(r * 1.2, r * 2.6),
				drag = 4,
				spread = Vector2.new(78, 78),
				accel = Vector3.new(0, 2, 0),
			},
		},
	})
end

-- corridor decor inside the box goes invisible for this reveal (End brings it back). Landmarks over 150 studs stay.
local cleared: { BasePart } = {}
function M.ClearBox(cf: CFrame, size: Vector3)
	local corridor = workspace:FindFirstChild("SkyCorridor")
	local h = size * 0.5
	for _, d in (if corridor then corridor:GetDescendants() else {}) do
		if d:IsA("BasePart") and d.LocalTransparencyModifier < 0.01 and math.max(d.Size.X, d.Size.Y, d.Size.Z) < 150 then
			local lp = cf:PointToObjectSpace(d.Position)
			local out = Vector3.new(math.max(math.abs(lp.X) - h.X, 0), math.max(math.abs(lp.Y) - h.Y, 0), math.max(math.abs(lp.Z) - h.Z, 0))
			if out.Magnitude < d.Size.Magnitude * 0.5 then
				d.LocalTransparencyModifier = 1
				table.insert(cleared, d)
			end
		end
	end
end

-- Secret catch: the cloud chunks round the player are blasted outward, then drift on
function M.BlowClouds(speed: number)
	for _, c in clouds do
		c.out = speed * c.k
	end
end

-- hero orbit: push the cloud chunks inside `radius` (horizontal, from the player) out past it, so the orbiting camera
-- never passes behind one (the dark Mythic puffs covered the mount in the recorded 360 degree orbit)
function M.ClearClouds(radius: number)
	for _, c in clouds do
		local h = Vector3.new(c.centre.X, 0, c.centre.Z).Magnitude
		if h < radius then
			-- BlowClouds motion: speed `out` decays at exp(-1.5 t) and stops under 1, so it travels (out - 1) / 1.5
			c.out = math.max(c.out or 0, (radius - h) * 1.5 + 1)
		end
	end
end

-- one-shot effects ------------------------------------------------------------------------------------------------------

-- flat ring expanding outward in the horizontal plane (a cloud / arcane shockwave)
-- One flat particle (VelocityPerpendicular with a tiny upward speed lies it in the ring's plane) swells to `radius` and thins out over
-- `seconds`, plus a faint camera-facing halo. Laid of blocks since 2026-12-22 (owner: one blocky cartoon style; tools/art/reveal_sparks.py)
local function shockFX(pos: Vector3, color: Color3, radius: number, seconds: number, tilt: CFrame?)
	local tx = FX.ring :: string
	emitOnce(CFrame.new(pos) * (tilt or CFrame.identity), {
		{
			n = 1,
			spec = {
				tex = tx,
				life = NumberRange.new(seconds),
				size = seqOf({ radius * 0.35, radius * 1.4, radius * 1.9, radius * 2.1, radius * 2.2 }), -- the ring ends at 0.9 of the picture's half width
				alpha = seqOf({ 0, 0.05, 0.2, 0.6, 1 }),
				color = ColorSequence.new(WHITE:Lerp(color, 0.5), color),
				speed = NumberRange.new(0.01),
				spread = Vector2.zero,
				rot = NumberRange.new(0, 360),
				orient = Enum.ParticleOrientation.VelocityPerpendicular,
			},
		},
		{
			n = 1,
			spec = {
				tex = tx,
				life = NumberRange.new(seconds * 0.8),
				size = seqOf({ radius * 0.3, radius * 1.15, radius * 1.6, radius * 1.8, radius * 1.9 }),
				alpha = seqOf({ 0.55, 0.6, 0.75, 0.9, 1 }),
				color = ColorSequence.new(color),
				rot = NumberRange.new(0, 360),
			},
		},
	})
end

function M.Shockwave(pos: Vector3, color: Color3, radius: number, seconds: number, tilt: CFrame?)
	local a = anchor
	if not a then
		return
	end
	if FX.ring then
		shockFX(pos, color, radius, seconds, tilt)
		return
	end
	local h = Instance.new("CylinderHandleAdornment")
	h.Adornee = a
	h.CFrame = CFrame.new(pos - a.Position) * (tilt or CFrame.identity) * CFrame.Angles(math.rad(90), 0, 0)
	h.Height = 0.35
	h.Radius = 1.5
	h.InnerRadius = 0.9
	h.Color3 = color
	h.Transparency = 0.15
	h.AlwaysOnTop = false
	h.ZIndex = 0
	h.Parent = a
	fadeOut(h, seconds, { Radius = radius, InnerRadius = radius * 0.92, Transparency = 1 })
end

-- glowing streak with a trail along a quadratic curve p0 -> p1 -> p2; returns after `seconds`
function M.Comet(p0: Vector3, p1: Vector3, p2: Vector3, color: Color3, seconds: number)
	if not root then
		return
	end
	local head = part(Vector3.new(1.6, 1.6, 1.6), CFrame.new(p0), color:Lerp(WHITE, 0.35), NEON, BALL)
	local a0 = Instance.new("Attachment")
	a0.Position = Vector3.new(0, 0.7, 0)
	a0.Parent = head
	local a1 = Instance.new("Attachment")
	a1.Position = Vector3.new(0, -0.7, 0)
	a1.Parent = head
	local tr = Instance.new("Trail")
	tr.Attachment0, tr.Attachment1 = a0, a1
	tr.Color = ColorSequence.new(color:Lerp(WHITE, 0.5), color)
	tr.Transparency = NumberSequence.new(0.05, 1)
	tr.Lifetime = 0.35
	tr.LightEmission = 1
	tr.FaceCamera = true
	tr.WidthScale = NumberSequence.new(1, 0.2)
	tr.Parent = head
	local t0 = os.clock()
	while os.clock() - t0 < seconds and head.Parent do
		local u = math.clamp((os.clock() - t0) / seconds, 0, 1)
		local e = 1 - (1 - u) ^ 2
		local a, b = 1 - e, e
		head.CFrame = CFrame.new(p0 * (a * a) + p1 * (2 * a * b) + p2 * (b * b))
		RunService.RenderStepped:Wait()
	end
	head.Transparency = 1
	task.delay(0.4, function()
		head:Destroy()
	end)
end

-- Legendary: diagonal volumetric gold sunbeam planes stabbing down through the clouds around the player
-- behind (Day 9): only the rays on that side, so none stands between the camera and the pet
function M.GoldRays(c: Vector3, behind: Vector3?)
	for i = 1, 6 do
		local a = (i / 6) * math.pi * 2 + 0.3
		if behind and Vector3.new(math.cos(a), 0, math.sin(a)):Dot(behind) < 0.2 then
			continue
		end
		local pos = c + Vector3.new(math.cos(a) * 26, 10, math.sin(a) * 26)
		local p = part(Vector3.new(3.5, 90, 0.4), CFrame.new(pos) * CFrame.Angles(0, -a, math.rad(22)), GOLD, NEON)
		p.Name = "Beam"
		p.Transparency = 1
		TweenService:Create(p, TweenInfo.new(0.8), { Transparency = 0.72 }):Play()
	end
end

-- Legendary: radiant gold pillar shooting up from below, >= 12 studs behind the catch spot, <= 0.45 opacity
function M.GoldPillar(c: Vector3, away: Vector3)
	local base = c + away.Unit * 14
	local p = part(Vector3.new(160, 7, 7), CFrame.new(base - Vector3.new(0, 140, 0)) * CFrame.Angles(0, 0, math.rad(90)), GOLD, NEON, CYL)
	p.Name = "Beam"
	p.Transparency = 0.62
	TweenService:Create(p, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { CFrame = CFrame.new(base) * CFrame.Angles(0, 0, math.rad(90)) }):Play()
	-- Day 4: the pillar belongs to the catch; through the long hero close-up it stood as a white wall behind the pet
	task.delay(1.4, function()
		if p.Parent then
			TweenService:Create(p, TweenInfo.new(0.8), { Transparency = 1 }):Play()
		end
	end)
end

-- Mythic: a glowing magenta / cyan rune circle in the horizontal plane (two counter-spinning rings + rune marks)
function M.RuneRing(pos: Vector3, r: number)
	local a = anchor
	if not a then
		return
	end
	for k, col in { MAG, CYAN } do
		local h = Instance.new("CylinderHandleAdornment")
		h.Adornee = a
		h.CFrame = CFrame.new(pos - a.Position) * CFrame.Angles(math.rad(90), 0, 0)
		h.Height = 0.25
		h.Radius = r * (if k == 1 then 1 else 0.72)
		h.InnerRadius = h.Radius - 0.5
		h.Color3 = col
		h.Transparency = 0.1
		h.Parent = a
		task.delay(2.2, function()
			fadeOut(h, 0.6)
		end)
	end
	-- the outer band of marks turns one way, the inner band the other, so the two rings read as counter-spinning
	for _, band in { { n = 8, at = 0.86, w = 1, rate = 0.9 }, { n = 6, at = 0.58, w = 0.7, rate = -1.3 } } do
		for i = 1, band.n do
			local off = CFrame.Angles(0, (i / band.n) * math.pi * 2, 0) * CFrame.new(r * band.at, 0, 0)
			local mark = part(Vector3.new(r * 0.07, 0.2, r * 0.16) * band.w, CFrame.new(pos) * off, if i % 2 == 0 then CYAN else MAG, NEON)
			table.insert(spinners, { part = mark, pivot = CFrame.new(pos), off = off, rate = band.rate, t = 0 })
			task.delay(2.2, function()
				fadeOut(mark, 0.6)
			end)
		end
	end
end

-- Mythic: forked cyan / magenta lightning streak flashing vertically through the depth
function M.Lightning(c: Vector3)
	if reducedMode then
		return
	end
	local a = rng:NextNumber(0, math.pi * 2)
	local r = rng:NextNumber(16, 34)
	local p = c + Vector3.new(math.cos(a) * r, 40, math.sin(a) * r)
	local col = if rng:NextNumber() < 0.5 then CYAN else MAG
	if FX.bolt then
		-- Day 7: the fork strikes down over 0.06 s as bolt-textured Beams that crawl and flicker, a side branch splits off
		-- half the time, and a small spark spray lights where the strike ends
		local pts = { p }
		for _ = 1, 7 do
			p = p + Vector3.new(rng:NextNumber(-4, 4), -rng:NextNumber(9, 14), rng:NextNumber(-4, 4))
			table.insert(pts, p)
		end
		boltPath(pts, col, 2.4, 0.06, 0.1, 0.16)
		if rng:NextNumber() < 0.5 then
			local q = pts[rng:NextInteger(2, 4)]
			local br = { q }
			for _ = 1, 3 do
				q = q + Vector3.new(rng:NextNumber(-6, 6), -rng:NextNumber(5, 9), rng:NextNumber(-6, 6))
				table.insert(br, q)
			end
			boltPath(br, col:Lerp(WHITE, 0.3), 1.4, 0.05, 0.08, 0.14)
		end
		if FX.ember then
			emitOnce(CFrame.new(p), {
				{
					n = 8,
					spec = {
						tex = FX.ember :: string,
						life = NumberRange.new(0.25, 0.5),
						size = seqOf({ 0.9, 0 }),
						alpha = NumberSequence.new(0),
						color = ColorSequence.new(WHITE, col),
						speed = NumberRange.new(8, 18),
						drag = 5,
					},
				},
			})
		end
		local zp = FX8.zap
		if zp then -- Day 8: a flipbook spark crackles where the strike lands
			emitOnce(CFrame.new(p), {
				{
					n = 2,
					spec = {
						tex = zp,
						loop = "random",
						fps = NumberRange.new(26, 30),
						life = NumberRange.new(0.12, 0.22),
						size = seqOf({ 5, 7, 3 }),
						alpha = seqOf({ 0, 0.1, 1 }),
						color = ColorSequence.new(WHITE, col),
						rot = NumberRange.new(0, 360),
					},
				},
			})
		end
		return
	end
	for _ = 1, 7 do
		local q = p + Vector3.new(rng:NextNumber(-4, 4), -rng:NextNumber(9, 14), rng:NextNumber(-4, 4))
		local seg = part(Vector3.new(0.35, 0.35, (q - p).Magnitude), CFrame.lookAt((p + q) / 2, q), col:Lerp(WHITE, 0.3), NEON)
		fadeOut(seg, 0.22)
		p = q
	end
end

-- Day 17 (owner: "after eternal each pet should have their own unique cutscene"): one aimed strike from `a` down to `b`
-- for RevealBeats (the Tesla Eel's thunderhead, the Marble Cerberus' three thunders), jagged on the way, sparks where it
-- lands. Nothing under ReducedMotion, as Lightning.
function M.Bolt(a: Vector3, b: Vector3, color: Color3, width: number?)
	if reducedMode or not root then
		return
	end
	-- (2026-12-29: it was a chain of short pictures of a spark, squeezed together: along the ground that lay like dry grass) a real stroke with bends,
	-- forks and thin ends, which flares up, flickers once and dies away
	local holder = part(Vector3.new(0.2, 0.2, 0.2), CFrame.new(a), WHITE)
	holder.Transparency, holder.Name = 1, "Bolt"
	local bolt = RevealBolt.New(holder, { Links = 8, Forks = 3 })
	local thick = 0.09 + 0.12 * (width or 2.4)
	local out = (workspace.CurrentCamera :: Camera).CFrame.Position - (a + b) / 2
	bolt.Color(color)
	bolt.At(Vector3.zero, b - a, thick, out)
	bolt.Show(1)
	task.delay(0.1, function()
		if holder.Parent then
			bolt.At(Vector3.zero, b - a, 0.8 * thick, out)
			for i = 5, 0, -1 do
				bolt.Show(i / 6)
				task.wait(0.05)
			end
		end
		holder:Destroy()
	end)
	if FX.ember then
		emitOnce(CFrame.new(b), {
			{
				n = 10,
				spec = {
					tex = FX.ember :: string,
					life = NumberRange.new(0.25, 0.55),
					size = seqOf({ math.clamp((width or 2.4) * 0.4, 0.16, 0.9), 0 }), -- a thin bolt before a long lens throws small sparks
					alpha = NumberSequence.new(0),
					color = ColorSequence.new(WHITE, color),
					speed = NumberRange.new(8, 18),
					drag = 5,
				},
			},
		})
	end
end

-- Mythic catch: crystal lanterns orbiting the edge of the rune sanctuary halo
function M.Lanterns(c: Vector3, r: number)
	for i = 1, 6 do
		local off = CFrame.Angles(0, (i / 6) * math.pi * 2, 0) * CFrame.new(r, math.sin(i) * 1.5, 0)
		local lp = part(Vector3.new(0.7, 1.2, 0.7), CFrame.new(c) * off, Color3.fromRGB(165, 125, 255), NEON)
		lp.Transparency = 0.3
		-- the lanterns belong to the catch beat: gone before the hero orbit, where a near one blew out to a white slab
		task.delay(1.6, function()
			fadeOut(lp, 0.5)
		end)
		local pl = Instance.new("PointLight")
		pl.Color = Color3.fromRGB(190, 160, 255)
		pl.Range = 10
		pl.Brightness = 1.2
		pl.Parent = lp
		table.insert(spinners, { part = lp, pivot = CFrame.new(c), off = off, rate = -0.6, t = 0 })
	end
end

-- Secret: jagged glowing cyan / prismatic sky-fissure cracks spider-webbing in a plane facing the camera
function M.Fissures(c: Vector3, toCam: Vector3, reach: number)
	local fwd = Vector3.new(toCam.X, 0, toCam.Z)
	fwd = if fwd.Magnitude > 0.01 then fwd.Unit else Vector3.zAxis
	local right = Vector3.yAxis:Cross(fwd).Unit
	local plane = c - fwd * 18
	if FX.bolt then
		-- Day 7: each crack races outward over 0.25 s as a crawling bolt-textured Beam chain, holds, then fades
		for k = 1, 6 do
			local a = (k / 6) * math.pi * 2 + rng:NextNumber(-0.3, 0.3)
			local dir = (right * math.cos(a) + Vector3.yAxis * math.sin(a)).Unit
			local p = plane + dir * 3
			local pts = { p }
			for _ = 1, 5 do
				p = p + dir * (reach / 5) + (right * rng:NextNumber(-2, 2) + Vector3.yAxis * rng:NextNumber(-2, 2))
				table.insert(pts, p)
			end
			boltPath(pts, PRISM[rng:NextInteger(1, #PRISM)]:Lerp(CYAN, 0.4), 1.8, 0.25, 1.6, 0.5)
		end
		if FX.flare then -- a cold flash where the cracks meet
			emitOnce(CFrame.new(plane), {
				{
					n = 1,
					spec = {
						tex = FX.flare :: string,
						life = NumberRange.new(0.45),
						size = seqOf({ 4, 14, 6 }),
						alpha = seqOf({ 0.2, 0.4, 1 }),
						color = ColorSequence.new(CYAN:Lerp(WHITE, 0.5)),
						rot = NumberRange.new(0),
					},
				},
			})
		end
		return
	end
	for k = 1, 6 do
		local a = (k / 6) * math.pi * 2 + rng:NextNumber(-0.3, 0.3)
		local dir = (right * math.cos(a) + Vector3.yAxis * math.sin(a)).Unit
		local p = plane + dir * 3
		for _ = 1, 5 do
			local q = p + dir * (reach / 5) + (right * rng:NextNumber(-2, 2) + Vector3.yAxis * rng:NextNumber(-2, 2))
			local seg = part(Vector3.new(0.4, 0.4, (q - p).Magnitude), CFrame.lookAt((p + q) / 2, q), PRISM[rng:NextInteger(1, #PRISM)]:Lerp(CYAN, 0.4), NEON)
			seg.Transparency = 0.1
			task.delay(1.6, function()
				fadeOut(seg, 0.5)
			end)
			p = q
		end
	end
end

-- Secret shatter: a spray of twinkling stars thrown out of the orb with the shards
function M.StarBurst(c: Vector3, r: number)
	local tw = FX8.twinkle
	if not tw or not root then
		return
	end
	local k = if reducedMode then 0.5 else 1
	emitOnce(CFrame.new(c), {
		{
			n = 60 * k,
			spec = {
				tex = tw,
				loop = "loop",
				life = NumberRange.new(0.9, 1.8),
				size = seqOf({ 1.6, 1.1, 0 }),
				alpha = seqOf({ 0, 0.1, 1 }),
				color = ColorSequence.new({ ColorSequenceKeypoint.new(0, PRISM[1]), ColorSequenceKeypoint.new(0.5, PRISM[4]), ColorSequenceKeypoint.new(1, PRISM[2]) }),
				speed = NumberRange.new(r * 3, r * 8),
				drag = 2.6,
				accel = Vector3.new(0, -3, 0),
			},
		},
	})
end

-- Secret: faceted prismatic crystal orb / cocoon around the falling player; returns { Crack, Shatter }
function M.Orb(c: Vector3, r: number): { Crack: (number) -> (), Shatter: () -> () }
	local shell = part(Vector3.new(r * 2, r * 2, r * 2), CFrame.new(c), Color3.fromRGB(170, 235, 255), Enum.Material.Glass, BALL)
	shell.Transparency = 0.55
	local facets: { BasePart } = {}
	for i = 1, 12 do
		local a, b = (i / 12) * math.pi * 2, if i % 2 == 0 then 0.5 else -0.5
		local n = Vector3.new(math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b))
		local f = part(Vector3.new(r * 0.75, r * 0.75, 0.25), CFrame.lookAt(c + n * r * 0.98, c + n * 2 * r) * CFrame.Angles(0, 0, math.rad(45)), PRISM[(i % #PRISM) + 1], Enum.Material.Glass)
		f.Transparency = 0.35
		table.insert(facets, f)
	end
	local glow = Instance.new("PointLight")
	glow.Color = CYAN
	glow.Range = r * 3
	glow.Brightness = 0.5
	glow.Parent = shell
	local cracks: { BasePart } = {}
	return {
		Crack = function(level: number)
			glow.Brightness = 0.5 + level * 2
			for _ = 1, 3 do
				local n = Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1))
				n = if n.Magnitude > 0.01 then n.Unit else Vector3.yAxis
				local t = n:Cross(Vector3.new(rng:NextNumber(-1, 1), 1, 0)).Unit
				if FX.bolt then -- Day 7: a crawling bolt line over the shell surface instead of a neon stick
					local len = r * rng:NextNumber(0.6, 1.2)
					local a0 = c + n * r * 1.01 - t * len * 0.5
					local q = { a0, a0 + t * len * 0.33 + n * 0.15, a0 + t * len * 0.66 - n * 0.1, a0 + t * len }
					boltPath(q, CYAN, 0.7, 0.08, 5, 0.3, "OrbCrack") -- held until the shatter (the orb lasts about 0.9 s)
					continue
				end
				local seg = part(Vector3.new(0.18, 0.18, r * rng:NextNumber(0.6, 1.2)), CFrame.lookAt(c + n * r * 1.01, c + n * r * 1.01 + t), CYAN, NEON)
				table.insert(cracks, seg)
			end
		end,
		Shatter = function()
			for _, f in facets do
				local dir = (f.Position - c)
				dir = if dir.Magnitude > 0.01 then dir.Unit else Vector3.yAxis
				fadeOut(f, 0.7, { CFrame = f.CFrame + dir * r * 3 * (if reducedMode then 0.4 else 1), Transparency = 1 })
			end
			for _, s in cracks do
				fadeOut(s, 0.3)
			end
			fadeOut(shell, 0.25)
			if root then
				for _, d in root:GetChildren() do -- the Day 7 bolt cracks: gone with the shell
					if d.Name == "OrbCrack" then
						d:Destroy()
					end
				end
			end
			local sh, em = FX.shard, FX.ember
			if sh and em then
				-- Day 7: the shell bursts into tumbling crystal shards and a spray of hot embers that drift and fall
				local k = if reducedMode then 0.5 else 1
				emitOnce(CFrame.new(c), {
					{
						n = 36 * k,
						spec = {
							tex = sh,
							life = NumberRange.new(0.7, 1.3),
							size = seqOf({ r * 0.45, r * 0.4, 0 }),
							alpha = seqOf({ 0.05, 0.2, 1 }),
							color = ColorSequence.new({ ColorSequenceKeypoint.new(0, PRISM[1]), ColorSequenceKeypoint.new(0.35, PRISM[2]), ColorSequenceKeypoint.new(0.7, PRISM[3]), ColorSequenceKeypoint.new(1, PRISM[4]) }),
							speed = NumberRange.new(r * 4, r * 9),
							drag = 2.2,
							light = 0.6,
							influence = 0.2,
							spin = NumberRange.new(-260, 260),
							accel = Vector3.new(0, -12, 0),
						},
					},
					{
						n = 70 * k,
						spec = {
							tex = em,
							life = NumberRange.new(0.6, 1.4),
							size = seqOf({ 0.7, 0.45, 0 }),
							alpha = seqOf({ 0, 0.1, 1 }),
							color = ColorSequence.new(WHITE, CYAN),
							speed = NumberRange.new(r * 3, r * 11),
							drag = 3,
							accel = Vector3.new(0, -6, 0),
						},
					},
				})
			end
			M.StarBurst(c, r) -- Day 8: twinkling stars thrown out with the shards (nothing before the upload)
		end,
	}
end

-- explosive nova sphere, opacity capped (never a solid white screen) and radius capped at r
function M.Nova(c: Vector3, r: number, color: Color3)
	local fb, sm, em, fl = FX.burst, FX.smoke, FX.ember, FX.flare
	if fb and sm and em and fl and root then
		-- Day 7, layered (back to front in time): a flare flash, a flipbook fireball, a flat shock ring, 60-120 sparks
		-- that fly out and drag to a stop, then soft smoke that lingers. The opacity cap stays: the fireball and smoke
		-- never go past 0.55 (0.2 under ReducedMotion), so a nova round the camera never whites out the screen
		local lo = if reducedMode then 0.8 else 0.45
		local k = if reducedMode then 0.5 else 1
		local hot = WHITE:Lerp(color, 0.35)
		emitOnce(CFrame.new(c), {
			{
				n = 1,
				spec = {
					tex = fl,
					life = NumberRange.new(0.3),
					size = seqOf({ r * 0.6, r * 1.8, r * 0.4 }),
					alpha = seqOf({ lo, lo + 0.15, 1 }),
					color = ColorSequence.new(hot),
					rot = NumberRange.new(0),
					zoff = 2,
				},
			},
			{
				n = 3,
				spec = {
					tex = fb,
					life = NumberRange.new(0.55, 0.65),
					book = true,
					size = seqOf({ r * 2, r * 2.2 }),
					alpha = seqOf({ lo, lo + 0.1, 1 }),
					color = ColorSequence.new(hot, color),
					speed = NumberRange.new(0, r * 0.3),
					spin = NumberRange.new(-40, 40),
					zoff = 1,
				},
			},
			{
				n = (60 + math.min(60, r * 2.4)) * k, -- 84 at r 10, 108 at r 20, 120 at r 26
				spec = {
					tex = em,
					life = NumberRange.new(0.5, 1.1),
					size = seqOf({ 0.8 + r * 0.02, 0.5, 0 }),
					alpha = seqOf({ 0, 0.05, 1 }),
					color = ColorSequence.new(WHITE, color),
					speed = NumberRange.new(r * 2.5, r * 5.5),
					drag = 4,
					accel = Vector3.new(0, -5, 0),
				},
			},
			{
				n = 6 * k,
				spec = {
					tex = sm,
					life = NumberRange.new(1.1, 1.5),
					book = true,
					size = seqOf({ r * 0.8, r * 1.5 }),
					alpha = seqOf({ math.max(lo, 0.55), 0.7, 1 }),
					color = ColorSequence.new(WHITE:Lerp(color, 0.3)),
					speed = NumberRange.new(r * 0.4, r * 0.9),
					drag = 2,
					light = 0.25,
					influence = 0.4,
					spin = NumberRange.new(-25, 25),
				},
			},
		})
		if FX.ring then
			shockFX(c, color, r * 1.3, 0.6, nil)
		end
		return
	end
	local s = part(Vector3.new(2, 2, 2), CFrame.new(c), color, NEON, BALL)
	s.Transparency = if reducedMode then 0.85 else 0.6
	fadeOut(s, 0.6, { Size = Vector3.new(r * 2, r * 2, r * 2), Transparency = 1 })
end

-- Secret: layered rainbow / gold light beams pouring down from behind (opacity <= 0.55)
function M.RainbowBeams(c: Vector3, away: Vector3)
	local fwd = Vector3.new(away.X, 0, away.Z)
	fwd = if fwd.Magnitude > 0.01 then fwd.Unit else -Vector3.zAxis
	local right = Vector3.yAxis:Cross(fwd).Unit
	local cols = { Color3.fromRGB(255, 110, 200), GOLD, Color3.fromRGB(110, 230, 160), Color3.fromRGB(100, 190, 255), Color3.fromRGB(190, 140, 255) }
	for i, col in cols do
		local pos = c + fwd * 30 + right * ((i - 3) * 9) + Vector3.new(0, 30, 0)
		local p = part(Vector3.new(3, 120, 3), CFrame.new(pos) * CFrame.Angles(0, 0, math.rad((i - 3) * 6)), col, NEON)
		p.Name = "Beam"
		p.Transparency = 1
		TweenService:Create(p, TweenInfo.new(0.7), { Transparency = 0.6 }):Play()
	end
end

-- Day 8 rarer-reveal layers ------------------------------------------------------------------------------------------
-- Every function here is an extra layer on top of the Day 7 set pieces: it needs its own Day 8 texture and adds nothing
-- while that id is nil. None of them waits, so no beat or reveal length changes.

-- emits once from the surface (or volume) of an invisible sphere of radius r at `pos`; inward pulls the particles to
-- the centre, so a cloud of wisps or embers collapses onto the catch point
local function sphereOnce(pos: Vector3, r: number, volume: boolean, inward: boolean, specs: { { spec: EmitSpec, n: number } })
	if not root then
		return
	end
	local a = part(Vector3.new(r * 2, r * 2, r * 2), CFrame.new(pos), WHITE)
	a.Transparency = 1
	local longest = 0
	for _, s in specs do
		local n = take(s.n)
		if n > 0 then
			local e = emitterOf(a, s.spec)
			e.Shape = Enum.ParticleEmitterShape.Sphere
			e.ShapeStyle = if volume then Enum.ParticleEmitterShapeStyle.Volume else Enum.ParticleEmitterShapeStyle.Surface
			e.ShapeInOut = if inward then Enum.ParticleEmitterShapeInOut.Inward else Enum.ParticleEmitterShapeInOut.Outward
			e:Emit(n)
			longest = math.max(longest, s.spec.life.Max)
		end
	end
	task.delay(longest + 0.3, function()
		a:Destroy()
	end)
end

local FLAT = Enum.ParticleOrientation.VelocityPerpendicular

-- a flat glyph circle at `pos` that opens out, turns and fades over `seconds`, a smaller one inside turning the other
-- way, and twinkles that rise off its rim. Rare and up: the summoning circle under the catch.
function M.Summon(pos: Vector3, r: number, color: Color3, seconds: number)
	local rune = FX8.rune
	if not rune or not root then
		return
	end
	local spin = if reducedMode then 0 else 1
	local dim = if grounded then 0.45 else 0 -- over bright grass the glowing circle burnt to white
	local life = NumberRange.new(math.max(0.6, seconds))
	emitOnce(CFrame.new(pos), {
		{
			n = 1,
			spec = {
				tex = rune,
				life = life,
				size = seqOf({ r * 1.1, r * 2, r * 2, r * 2.15 }),
				alpha = seqOf({ 1, 0.05 + dim, 0.15 + dim, 1 }),
				color = ColorSequence.new(WHITE:Lerp(color, 0.35), color),
				speed = NumberRange.new(0.01),
				spread = Vector2.zero,
				spin = NumberRange.new(28 * spin),
				orient = FLAT,
			},
		},
		{
			n = 1,
			spec = {
				tex = rune,
				life = life,
				size = seqOf({ r * 0.5, r * 1.25, r * 1.25, r * 1.3 }),
				alpha = seqOf({ 1, 0.3 + dim, 0.35 + dim, 1 }),
				color = ColorSequence.new(color:Lerp(WHITE, 0.55)),
				speed = NumberRange.new(0.01),
				spread = Vector2.zero,
				spin = NumberRange.new(-55 * spin),
				orient = FLAT,
				zoff = 0.2,
			},
		},
	})
	local tw = FX8.twinkle
	if tw and not reducedMode then
		for i = 1, 8 do
			local a = (i / 8) * math.pi * 2
			emitOnce(CFrame.new(pos + Vector3.new(math.cos(a) * r * 0.9, 0.2, math.sin(a) * r * 0.9)), {
				{
					n = 3,
					spec = {
						tex = tw,
						loop = "loop",
						life = NumberRange.new(0.9, 1.6),
						size = seqOf({ 0.4, 1.1, 0 }),
						alpha = seqOf({ 0, 0.1, 1 }),
						color = ColorSequence.new(WHITE, color),
						speed = NumberRange.new(2, 6),
						spread = Vector2.new(15, 15),
						accel = Vector3.new(0, 3, 0),
						drag = 1,
					},
				},
			})
		end
	end
end

-- a camera-facing spiral that shrinks and spins faster onto `pos` over `seconds` while wisps and embers on a sphere of
-- radius r are pulled into the middle: the sky draws in before the catch. Epic and up.
function M.Implode(pos: Vector3, r: number, color: Color3, seconds: number, toCam: Vector3?)
	local vx = FX8.vortex
	if not vx or not root then
		return
	end
	local k = if reducedMode then 0.4 else 1
	-- the spiral itself sits behind the catch (away from the camera), so it never washes out the rider or the pet
	local back = Vector3.zero
	if toCam then
		local fwd = Vector3.new(toCam.X, 0, toCam.Z)
		back = if fwd.Magnitude > 0.01 then -fwd.Unit * r else Vector3.zero
	end
	emitOnce(CFrame.new(pos + back), {
		{
			n = 1,
			spec = {
				tex = vx,
				life = NumberRange.new(seconds),
				size = seqOf({ r * 2.6, r * 2, r * 1.1, 0 }),
				alpha = seqOf({ 1, 0.45, 0.4, 0.7 }),
				color = ColorSequence.new(color, WHITE:Lerp(color, 0.3)),
				rot = NumberRange.new(0, 360),
				spin = NumberRange.new(if reducedMode then 0 else -420),
				zoff = -6,
			},
		},
	})
	local inward: { { spec: EmitSpec, n: number } } = {}
	local wisp, em = FX8.wisp, FX.ember
	if wisp then
		table.insert(inward, {
			n = 22 * k,
			spec = {
				tex = wisp,
				life = NumberRange.new(seconds * 0.8, seconds),
				size = seqOf({ 0, 2.4, 0.6 }),
				alpha = seqOf({ 1, 0.3, 1 }),
				color = ColorSequence.new(color:Lerp(WHITE, 0.4)),
				speed = NumberRange.new(r * 0.85 / seconds, r * 0.95 / seconds), -- reaches the centre, not past it
				orient = Enum.ParticleOrientation.VelocityParallel,
				rot = NumberRange.new(90), -- its picture stands upright, and this orientation lays a picture's width along the path
				light = 1,
			},
		})
	end
	if em then
		table.insert(inward, {
			n = 40 * k,
			spec = {
				tex = em,
				life = NumberRange.new(seconds * 0.7, seconds),
				size = seqOf({ 0.2, 0.7, 0.1 }),
				alpha = seqOf({ 1, 0, 0.4 }),
				color = ColorSequence.new(WHITE, color),
				speed = NumberRange.new(r * 0.85 / seconds, r * 0.95 / seconds),
			},
		})
	end
	if #inward > 0 then
		sphereOnce(pos, r, false, true, inward)
	end
end

-- Legendary: broad soft god-ray Beams pouring down from high behind the catch (away from the camera), fading in over
-- 0.5 s, held for `seconds`, then fading out. They sit behind the pet like the gold pillar, never between it and the lens.
function M.GodRays(c: Vector3, away: Vector3, color: Color3, seconds: number)
	local gr = FX8.godray
	if not gr or not root then
		return
	end
	local fwd = Vector3.new(away.X, 0, away.Z)
	fwd = if fwd.Magnitude > 0.01 then fwd.Unit else -Vector3.zAxis
	local right = Vector3.yAxis:Cross(fwd).Unit
	local holder = part(Vector3.new(0.2, 0.2, 0.2), CFrame.new(c), WHITE)
	holder.Transparency = 1
	for i = -2, 2 do
		local top = c + fwd * 34 + right * (i * 10) + Vector3.new(0, 70, 0)
		local bottom = c + fwd * 16 + right * (i * 4) - Vector3.new(0, 14, 0)
		local a0 = Instance.new("Attachment")
		a0.Parent = holder -- parented first: an unparented Attachment keeps WorldPosition as its local Position
		a0.WorldPosition = top
		local a1 = Instance.new("Attachment")
		a1.Parent = holder
		a1.WorldPosition = bottom
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1 = a0, a1
		b.Texture = gr
		b.TextureMode = Enum.TextureMode.Stretch
		b.TextureLength = 1
		b.TextureSpeed = if reducedMode then 0 else 0.08 * (if i % 2 == 0 then 1 else -1)
		b.Width0 = 10 + math.abs(i) * 2
		b.Width1 = 22 + math.abs(i) * 3
		b.FaceCamera = true
		b.LightEmission = 1
		b.LightInfluence = 0
		b.Color = ColorSequence.new(WHITE:Lerp(color, 0.5), color)
		b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.25, 0.5), NumberSequenceKeypoint.new(0.8, 0.6), NumberSequenceKeypoint.new(1, 1) })
		b.Segments = 4
		b.Parent = holder
		fadeSeq(b, 1, 0, 0.5)
		task.delay(0.5 + seconds, function()
			if b.Parent then
				fadeSeq(b, 0, 1, 0.8, true)
			end
		end)
	end
	task.delay(seconds + 1.5, function()
		holder:Destroy()
	end)
end

-- Legendary catch: a ring of flame licks rising round the pet's feet for `seconds`
function M.FireRing(pos: Vector3, r: number, color: Color3, seconds: number)
	local fl = FX8.flame
	if not fl or not root then
		return
	end
	local n = if reducedMode then 6 else 12
	for i = 1, n do
		local a = (i / n) * math.pi * 2
		emitOnce(CFrame.new(pos + Vector3.new(math.cos(a) * r, 0, math.sin(a) * r)), {
			{
				n = 2,
				spec = {
					tex = fl,
					loop = "loop",
					life = NumberRange.new(seconds * 0.6, seconds),
					size = seqOf({ 0.5, 2.6, 1.6, 0 }),
					alpha = seqOf({ 0.6, 0.1, 0.3, 1 }),
					color = ColorSequence.new(WHITE:Lerp(color, 0.4), color),
					speed = NumberRange.new(2, 4),
					spread = Vector2.new(8, 8),
					rot = NumberRange.new(-10, 10),
					accel = Vector3.new(0, 2, 0),
					drag = 1.5,
					orient = Enum.ParticleOrientation.FacingCameraWorldUp,
				},
			},
		})
	end
end

-- Mythic: electric sparks flicker on at random points inside a sphere of radius r round the catch (flipbook frames
-- jump at random, so each spark is a new jagged fork every frame)
function M.Zaps(c: Vector3, r: number, colors: { Color3 }, n: number)
	local zp = FX8.zap
	if not zp or not root or reducedMode then
		return
	end
	for i, col in colors do
		sphereOnce(c, r, true, false, {
			{
				n = math.ceil(n / #colors),
				spec = {
					tex = zp,
					loop = "random",
					fps = NumberRange.new(24, 30),
					life = NumberRange.new(0.15, 0.32),
					size = seqOf({ 3 + i, 5 + i, 2 }),
					alpha = seqOf({ 0, 0.1, 1 }),
					color = ColorSequence.new(WHITE:Lerp(col, 0.5), col),
					rot = NumberRange.new(0, 360),
				},
			},
		})
	end
end

-- Secret: soft cosmic clouds bloom in the void behind the player (away from the camera), with stars twinkling through
-- them, for `seconds`. Kept at 0.45 or more transparent and behind the catch, so they never cover the pet.
function M.Nebula(c: Vector3, toCam: Vector3, r: number, seconds: number)
	local nb = FX8.nebula
	if not nb or not root then
		return
	end
	local fwd = Vector3.new(toCam.X, 0, toCam.Z)
	fwd = if fwd.Magnitude > 0.01 then fwd.Unit else Vector3.zAxis
	local behind = c - fwd * (r + 14)
	local cols = { Color3.fromRGB(150, 90, 255), Color3.fromRGB(80, 200, 255), Color3.fromRGB(255, 110, 210) }
	local k = if reducedMode then 0.5 else 1
	for i, col in cols do
		sphereOnce(behind + Vector3.new(0, (i - 2) * 4, 0), r * 0.6, true, false, {
			{
				n = 4 * k,
				spec = {
					tex = nb,
					life = NumberRange.new(seconds * 0.8, seconds),
					size = seqOf({ r * 0.6, r * 1.3, r * 1.5 }),
					alpha = seqOf({ 1, 0.5, 0.6, 1 }),
					color = ColorSequence.new(col, col:Lerp(WHITE, 0.25)),
					speed = NumberRange.new(0.3, 1),
					rot = NumberRange.new(0, 360),
					spin = NumberRange.new(-8 * k, 8 * k),
					light = 0.8,
					zoff = -4,
				},
			},
		})
	end
	local tw = FX8.twinkle
	if tw then
		sphereOnce(behind, r, true, false, {
			{
				n = 36 * k,
				spec = {
					tex = tw,
					loop = "loop",
					fps = NumberRange.new(10, 18),
					life = NumberRange.new(seconds * 0.5, seconds),
					size = seqOf({ 0, 0.9, 0.7, 0 }),
					alpha = seqOf({ 0, 0, 1 }),
					color = ColorSequence.new(WHITE, Color3.fromRGB(200, 235, 255)),
					speed = NumberRange.new(0, 0.5),
				},
			},
		})
	end
end

-- 3-point light rig from the revealed pet's final-size box; the camera side comes from the current camera
function M.Fit(model: Model, tier: string, camDir: Vector3?)
	if not root or not model.Parent then
		return
	end
	local old = root:FindFirstChild("LightRig")
	if old then
		old:Destroy()
	end
	local cf, size = model:GetBoundingBox()
	local pivot = model:GetPivot().Position
	local final, cur = tonumber(model:GetAttribute("RevealScale")), model:GetScale()
	local k = if final and cur > 0 then final / cur else 1 -- the pet may still be popping to its final size
	local c = pivot + (cf.Position - pivot) * k
	size *= k
	local R = math.max(size.X, size.Y, size.Z)
	local rig = Instance.new("Folder")
	rig.Name = "LightRig"
	rig.Parent = root
	-- camDir: where the shot that will frame the pet puts the camera (the live camera may still be swinging there)
	local cam = workspace.CurrentCamera
	local toCam = camDir or (if cam then cam.CFrame.Position - c else Vector3.zAxis)
	toCam = Vector3.new(toCam.X, 0, toCam.Z)
	toCam = if toCam.Magnitude > 0.01 then toCam.Unit else Vector3.zAxis
	local side = Vector3.yAxis:Cross(toCam).Unit
	local col = RIG[tier] or RIG.Pop
	local pw = RIG_POWER[tier] or 1
	if tier == "Pop" then -- the day tiers keep the section's own light: in the darker sections the low rig left a dark pet dim
		pw *= 1 + 0.8 * math.clamp((2.6 - game:GetService("Lighting").Brightness) / 1.1, 0, 1)
	end
	if grounded then -- the grass throws light back, and the day sky lights the pet already
		pw *= 0.65
	end
	local aim = c + Vector3.new(0, size.Y * 0.12, 0)
	local function lamp(pos: Vector3, look: Vector3, color: Color3, brightness: number, range: number, angle: number?)
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Transparency = 1
		p.Size = Vector3.new(0.2, 0.2, 0.2)
		p.CFrame = CFrame.lookAt(pos, look)
		local l: Light
		if angle then
			local sl = Instance.new("SpotLight")
			sl.Face = Enum.NormalId.Front
			sl.Angle = angle
			l = sl
		else
			l = Instance.new("PointLight")
		end
		l.Color = color
		l.Brightness = brightness
		l.Range = math.min(60, range)
		l.Shadows = false
		l.Parent = p
		p.Parent = rig
	end
	lamp(c + toCam * (1.7 * R + 4) + side * (0.55 * R) + Vector3.new(0, 0.95 * R + 2, 0), aim, col[1], 5 * pw, math.max(24, R * 3.5), 60) -- key
	lamp(c - toCam * (1.3 * R + 3) - side * (0.2 * R) + Vector3.new(0, 0.7 * R + 1, 0), c, col[2], 3 * pw, math.max(18, R * 2.5), nil) -- rim
	lamp(c + toCam * (1.1 * R + 2) - Vector3.new(0, size.Y * 0.5 + 0.6, 0), aim, col[3], 2.5 * pw, R * 2.6 + 8, 80) -- fill
end

-- fade the 3-point rig out: it is aimed at the hero's reveal spot and over-lights the summary beside it
function M.Unfit(seconds: number)
	-- the catch's neon beams fade with the rig: behind the summary they washed out the rider, the pets and the card
	for _, b in (if root then root:GetChildren() else {}) do
		if b.Name == "Beam" and b:IsA("BasePart") then
			TweenService:Create(b, TweenInfo.new(seconds), { Transparency = 1 }):Play()
		end
	end
	-- the moonlit / void cloud tints read as dark blobs in front of the summary once its light is back to day
	if tierNow == "DarkOrbit" or tierNow == "Blackout" then
		for _, c in clouds do
			for _, p in c.parts do
				fadeOut(p, seconds)
			end
		end
		table.clear(clouds)
	end
	local rig = root and root:FindFirstChild("LightRig")
	if not rig then
		return
	end
	rig.Name = "LightRigFading"
	for _, l in rig:GetDescendants() do
		if l:IsA("Light") then
			TweenService:Create(l, TweenInfo.new(seconds), { Brightness = 0 }):Play()
		end
	end
	task.delay(seconds, function()
		rig:Destroy()
	end)
end

-- corridor props that come between the cutscene camera and the rider, or sit at the lens, fade out while they do. They
-- are CanQuery off (no ray or overlap query finds them), so each nearby part's box is tested against the camera-to-rider
-- line. Only parts that were fully visible are touched (a shattered storm cloud stays hidden), and End restores them
local OCCL_MARGIN, OCCL_NEAR = 1.5, 5
local occl: { [BasePart]: number } = {} -- part -> current fade (0..1)
local occlNear: { BasePart } = {}
local occlConn: RBXScriptConnection? = nil

local function segHitsBox(a: Vector3, b: Vector3, cf: CFrame, h: Vector3): boolean
	local p, q = cf:PointToObjectSpace(a), cf:PointToObjectSpace(b)
	local t0, t1 = 0, 1
	for _, k in { 1, 2, 3 } do
		local s = if k == 1 then p.X elseif k == 2 then p.Y else p.Z
		local e = (if k == 1 then q.X elseif k == 2 then q.Y else q.Z) - s
		local hh = if k == 1 then h.X elseif k == 2 then h.Y else h.Z
		if math.abs(e) < 1e-6 then
			if s < -hh or s > hh then
				return false
			end
		else
			local u0, u1 = (-hh - s) / e, (hh - s) / e
			if u0 > u1 then
				u0, u1 = u1, u0
			end
			t0, t1 = math.max(t0, u0), math.min(t1, u1)
			if t0 > t1 then
				return false
			end
		end
	end
	return true
end

local function stopOccluders()
	if occlConn then
		occlConn:Disconnect()
		occlConn = nil
	end
	for part in occl do
		if part.Parent then
			part.LocalTransparencyModifier = 0
		end
	end
	table.clear(occl)
	table.clear(occlNear)
end

function M.WatchOccluders(focus: () -> Vector3, wrap: ((string, any) -> any)?)
	stopOccluders()
	local corridor = workspace:FindFirstChild("SkyCorridor")
	if not corridor then
		return
	end
	local parts: { BasePart } = {}
	for _, d in corridor:GetDescendants() do
		if d:IsA("BasePart") then
			table.insert(parts, d)
		end
	end
	local nextScan = 0
	local function step(dt: number)
		local cam = workspace.CurrentCamera
		if not cam then
			return
		end
		local a, b = cam.CFrame.Position, focus()
		local now = os.clock()
		if now >= nextScan then -- candidates: parts that reach within the camera's distance of the rider
			nextScan = now + 0.4
			table.clear(occlNear)
			local reach = (a - b).Magnitude + OCCL_NEAR
			for _, d in parts do
				local faded = occl[d]
				if (faded and faded > 0) or ((faded or d.LocalTransparencyModifier < 0.01) and (d.Position - b).Magnitude - d.Size.Magnitude * 0.5 < reach) then
					table.insert(occlNear, d) -- a part still faded stays in the list until it is back
				end
			end
		end
		local k = 1 - math.exp(-14 * dt)
		for _, d in occlNear do
			local h = d.Size * 0.5
			local lp = d.CFrame:PointToObjectSpace(a)
			local outside = Vector3.new(math.max(math.abs(lp.X) - h.X, 0), math.max(math.abs(lp.Y) - h.Y, 0), math.max(math.abs(lp.Z) - h.Z, 0))
			local block = outside.Magnitude < OCCL_NEAR or segHitsBox(a, b, d.CFrame, h + Vector3.one * OCCL_MARGIN)
			local cur = occl[d] or 0
			local goal = if block then 1 else 0
			if cur ~= goal then
				cur = if math.abs(goal - cur) < 0.02 then goal else cur + (goal - cur) * k
				occl[d] = cur
				d.LocalTransparencyModifier = cur
			end
		end
	end
	occlConn = RunService.RenderStepped:Connect(if wrap then wrap("RevealOccluders", step) else step) -- PerfStats client budget
end

function M.End()
	stopOccluders()
	for _, p in cleared do
		p.LocalTransparencyModifier = 0
	end
	table.clear(cleared)
	star = nil
	lineRig = nil
	table.clear(lines)
	table.clear(clouds)
	table.clear(shards)
	table.clear(spinners)
	if root then
		root:Destroy()
		root = nil
	end
	anchor = nil
end

-- Studio only: the reveal films' test seam (Pets/RevealFilm's header) listens from the start of a session. Deferred, because
-- RevealFilm needs this module
if RunService:IsStudio() then
	task.defer(function()
		local film = (script.Parent :: Instance):FindFirstChild("RevealFilm")
		if film and film:IsA("ModuleScript") then
			(require(film) :: any).Seam()
		end
	end)
end

-- Day 2 API kept as no-ops for any old caller: the boxed far stages are gone
function M.Hide()
	M.End()
end

return M
