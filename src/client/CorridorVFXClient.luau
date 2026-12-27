--!strict
-- CorridorVFXClient (S2, Wave 1): everything you see in the corridor that is not the world build.
-- Ring/pickup visuals for the run's SpawnPlan inside a sliding window (s - 50 .. s + 450, at speed further) from a recycled pool
-- (Assets.CorridorProps.StarRing / Pickup_<Key> clones, else Neon primitives); collect bursts; speed lines scaled by
-- speed (off with ReducedMotion); stamina sputter under 20 % (REF-152); 0.7 s gate shatter at every section StartS;
-- local storm-cloud shatter (REF-172); landing shockwave (REF-154); zone Lighting tweens (1.2 s) during flight,
-- paused while the reveal cutscene owns Lighting, hub Lighting restored on return. Budget <= 0.6 ms/frame.
-- API: LandingShockwave(position), ShatterCloud(item, harmless, wind), LaunchFlash(hitStopSeconds) (used by FlightClient).
-- 2026-12-22 (owner: "Make sure that as top speed upgrades increases, its still playable for the average child ... have
-- something like your immune to obstacles or aim assist"): what fast wings do for him, seen as wind. Rings and coins are drawn
-- VIEW_SECONDS of flight ahead, far rings larger; a ring near his way swings in to him (SpawnPlan.Swing: the touch counts as
-- far as it swings); from SpawnPlan.WIND_SPEED a cone of wind stands before him and blows the storm clouds in his way apart.
-- Day 3 P6: speed-reactive wind ribbons (60 -> 250+ s/s) beside the speed lines, and per-zone ambience in a world-aligned
-- box that rides 50 studs ahead of the camera during a run (Z1 petals + sun-dust, Z2 prism sparkles + mist, Z3 rain +
-- distant sheet lightning, Z4 stardust + aurora ribbons, Z5 ice dust + shooting stars, Z6 nebula motes + cosmic rays).
-- ReducedMotion keeps only the slow motes (no streaks, rain, flashes or shooting stars).
-- Day 8 (Flight/FXKit, the Day 7 reveal recipe for the whole corridor): once the vfx_* textures are uploaded, the collect
-- bursts, gate shatter, storm-cloud shatter, landing shockwave and launch blast are layered bursts (flare + flipbook ring
-- + sparks / shards + twinkles + dust / smoke) on pooled holders built once in Init and fired with Emit(n) out of a
-- 900-per-second particle budget; the CylinderHandleAdornment rings became flat vfx_shock_fb flipbooks. Speed lines use
-- vfx_speedline, wind ribbons vfx_wisp, plus a rush of air specks at high speed; pickups and rings twinkle in place
-- (an emitter per pooled visual, built once). Ambience gains textured sprites per zone (petals, raindrops, snowflakes,
-- nebula puffs, twinkle flipbooks), a deep layer 230 studs ahead for parallax, a rainbow arc in Z2 and flipbook sheet
-- lightning in Z3. Every textured path checks its ids and keeps the Day 3-6 effect while one is nil. Per-frame cost
-- grows by one CFrame write (the deep box); everything else is emitters configured once.
-- Day 18 (per-section ambience): sections 13-16 (since 2026-12-26 also 4-12) have their own look (one signature effect, its own
-- motion), built in Init after the older rows: layers locked to six slabs welded round the flight lane (above, below, left, right, two
-- far), so they ride with the camera, stay out of the lane and read at any flight speed, plus riding sky Beams (caustics,
-- spectrum rays). A section whose Day 18 textures are not uploaded keeps its
-- older rows. No new per-frame work (the welds carry the slabs).
-- 2026-12-26: at fast wings' speed the gate's burst and a ring's pop were behind him before they were seen: their blocks now start
-- on a rim that rides with him, so they stay in the picture and the middle of the way stays open (GateRide, CollectRing).
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared", 10) :: Instance
local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local CorridorMath = require(Shared:WaitForChild("CorridorMath", 10) :: ModuleScript) :: any
local SpawnPlan = require(Shared:WaitForChild("SpawnPlan", 10) :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig", 10) :: ModuleScript) :: any
local WingsConfig = require(Config:WaitForChild("WingsConfig", 10) :: ModuleScript) :: any
local WorldConfig = require(Config:WaitForChild("WorldConfig", 10) :: ModuleScript) :: any
local FlightFolder = (script.Parent :: Instance):WaitForChild("Flight", 10) :: Instance
local LightingFx = require(FlightFolder:WaitForChild("LightingFx", 10) :: ModuleScript) :: any
local FXKit = require(FlightFolder:WaitForChild("FXKit", 10) :: ModuleScript) :: any
local T = FXKit.T -- Day 8 texture ids (nil until uploaded)

local M = {}

local AHEAD = 450
local VIEW_SECONDS = 3.2 -- as long as AHEAD gives tier 3's wings (140 studs/s)
local BEHIND = 50
local SWING_SECONDS = 0.4 -- before he is there
local RING_SEGMENTS = 12
local GATE_SHATTER_SECONDS = 0.7
local FLASH_SECONDS = 0.12 -- launch pad Highlight (GDD 6B)
local SPARKLE = "rbxasset://textures/particles/sparkles_main.dds"
local SPARK = "rbxasset://textures/particles/fire_sparks_main.dds"
local SMOKE = T.dust or "rbxasset://textures/particles/smoke_main.dds"
local GOLD = Color3.fromRGB(255, 205, 60)
local PALE_GOLD = Color3.fromRGB(255, 240, 170)
local CYAN = Color3.fromRGB(110, 235, 255)
local ACROSS = CorridorMath.frameAt(0, 0, 0).Rotation * CFrame.Angles(math.rad(90), 0, 0) -- a holder's Top along the way: its rim stands across it

-- Size = the model's own scale, Far = how much larger it is drawn now, Off = how far a ring has swung (Ox, Oy)
type Visual = { Model: Model, Key: string, Item: any, Base: CFrame, Spin: boolean, Fx: ParticleEmitter?, Size: number, Far: number, Off: Vector3 }

local State: any = nil
local folder: Folder? = nil
local pools: { [string]: { Visual } } = {}
local active: { Visual } = {}
local runItems: { any } = {}
local collected: { [string]: boolean } = {}
local nextIdx = 1
local runOn = false
local hubLighting: any = nil
local hiddenParts: { BasePart } = {}
local gateParts: { BasePart } = {}
local gateStart = -1
local speedHolder: BasePart? = nil
local speedEmitters: { ParticleEmitter } = {}
local speedRate = 0
local sputter: Attachment? = nil
local bursts: { [string]: ParticleEmitter } = {}
local burstParts: { [string]: BasePart } = {}
local shockPart: BasePart? = nil
local ribbonEmitters: { ParticleEmitter } = {}
local ribbonRate = 0
-- rr: the rate under ReducedMotion (Day 8: the textured motes run at about half, motion layers at 0)
-- pre (Day 18): particles a locked layer emits at once when its section starts, so it is not built up from nothing
type AmbFx = { e: ParticleEmitter, rate: number, motion: boolean, rr: number, pre: number? }
local ambFx: { [number]: { AmbFx } } = {}
local ambBeams: { [number]: { Beam } } = {} -- Day 8: per-zone sky beams (the Z2 rainbow arc)
local ambBeamSpeed: { [Beam]: number } = {} -- Day 18: a Day 18 beam's own TextureSpeed (the Z2 arc keeps 0.04)
local ambHolder: BasePart? = nil
local farHolder: BasePart? = nil
local deepHolder: BasePart? = nil -- Day 8: big sparse sprites 230 studs ahead, the far parallax layer
local starEmitter: ParticleEmitter? = nil
local flashImg: ImageLabel? = nil
local sheetEmitter: ParticleEmitter? = nil -- Day 8: flipbook sheet lightning in the far Z3 cloud bank
local airEmitters: { ParticleEmitter } = {} -- Day 8: air specks rushing past at high speed
local airRate = 0
-- Day 8 layered bursts (FXKit.burst, built in Init only when their textures are uploaded; nil = the Day 3 burst runs)
local rich: { [string]: any } = {}
local fxBudget: any = nil -- FXKit budget shared by every corridor burst
local ambKey = -1
local ambZone = 0
local nextAmbEvent = 0

-- builders -----------------------------------------------------------------------------------------------------------

local function reduced(): boolean
	return State.Settings.ReducedMotion == true
end

local function decor(p: BasePart)
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = false
end

local function holderPart(name: string): BasePart
	local p = Instance.new("Part")
	p.Name = name
	p.Size = Vector3.new(1, 1, 1)
	p.Transparency = 1
	decor(p)
	p.Parent = folder
	return p
end

local function emitter(parent: Instance, props: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.Rate = 0
	e.LightEmission = 0.8
	e.Texture = SPARKLE
	local E: any = e
	for k, v in props do
		E[k] = v
	end
	e.Parent = parent
	return e
end

local function seq(a: number, b: number): NumberSequence
	return NumberSequence.new(a, b)
end

local function burstEmitter(name: string, props: { [string]: any }): ParticleEmitter
	local p = holderPart("Burst_" .. name)
	local e = emitter(p, props)
	bursts[name] = e
	burstParts[name] = p
	return e
end

local function emitAt(name: string, position: Vector3, count: number, color: Color3?)
	local e = bursts[name]
	local p = burstParts[name]
	if not e or not p then
		return
	end
	p.CFrame = CFrame.new(position)
	if color then
		e.Color = ColorSequence.new(color)
	end
	e:Emit(count)
end

local function fallbackRing(): Model
	local m = Instance.new("Model")
	m.Name = "StarRing"
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.new(1, 1, 1)
	root.Transparency = 1
	decor(root)
	root.Parent = m
	m.PrimaryPart = root
	local r = SpawnPlan.RING_RADIUS
	local segLen = 2 * math.pi * r / RING_SEGMENTS * 1.08
	for i = 0, RING_SEGMENTS - 1 do
		local seg = Instance.new("Part")
		seg.Name = "Seg"
		seg.Material = Enum.Material.Neon
		seg.Color = if i % 2 == 0 then GOLD else PALE_GOLD
		seg.Size = Vector3.new(segLen, 1.3, 1.3)
		seg.CFrame = CFrame.Angles(0, 0, i * 2 * math.pi / RING_SEGMENTS) * CFrame.new(0, r, 0)
		decor(seg)
		seg.Parent = m
	end
	return m
end

local function fallbackPickup(item: any): Model
	local zone = ZonesConfig.Get(item.ZoneId) or ZonesConfig.List[1]
	local m = Instance.new("Model")
	m.Name = "Pickup_" .. tostring(item.PickupKey)
	local ball = Instance.new("Part")
	ball.Name = "Root"
	ball.Shape = Enum.PartType.Ball
	ball.Size = Vector3.new(4.5, 4.5, 4.5)
	ball.Material = Enum.Material.Neon
	ball.Color = zone.Colors.Accent
	decor(ball)
	ball.Parent = m
	m.PrimaryPart = ball
	local halo = Instance.new("Part")
	halo.Name = "Halo"
	halo.Shape = Enum.PartType.Cylinder
	halo.Size = Vector3.new(0.3, 8, 8)
	halo.Material = Enum.Material.Neon
	halo.Color = Color3.new(1, 1, 1)
	halo.Transparency = 0.45
	halo.CFrame = CFrame.Angles(0, 0, math.rad(90)) * CFrame.Angles(math.rad(25), 0, 0)
	decor(halo)
	halo.Parent = m
	return m
end

-- asset clone (normalised: anchored, no collisions/queries/shadows) or primitive fallback
local function buildVisual(key: string, item: any): Model
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local props = assets and assets:FindFirstChild("CorridorProps")
	local src = props and props:FindFirstChild(if item.Kind == "Ring" then "StarRing" else "Pickup_" .. tostring(item.PickupKey))
	local m: Model
	if src and src:IsA("Model") then
		m = src:Clone()
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") then
				decor(d)
				if key == "RingGlow" and d:IsA("MeshPart") then
					d.Material, d.Color = Enum.Material.Neon, Color3.fromRGB(195, 150, 80) -- full gold blew out to white
				end
			end
		end
		-- Day 16 (owner: "Make the rings glow"): two faint neon gold shells, a little outside and inside the ring, widen
		-- its bloom into a glow band (built before ScaleTo, so they scale with it)
		if item.Kind == "Ring" then
			for _, d in m:GetDescendants() do
				if d:IsA("MeshPart") and d.Parent and not string.find(d.Name, "GlowShell", 1, true) then
					for _, s in { 1.07, 0.93 } do
						local shell = d:Clone()
						shell:ClearAllChildren()
						shell.Name = "GlowShell"
						shell.Material, shell.Color, shell.Transparency = Enum.Material.Neon, GOLD, 0.72
						shell.Size = d.Size * s
						shell.CFrame = d.CFrame
						shell:SetAttribute("Extra", s < 1) -- Performance Mode draws the outer one alone
						shell.Parent = d.Parent
					end
				end
			end
		end
		-- Day 5: the meshes were modelled for a 10-stud ring and a 7-stud pickup; they grow with the hit radii
		local k = if item.Kind == "Ring" then SpawnPlan.RING_RADIUS / 10 else SpawnPlan.PICKUP_RADIUS / 7
		if math.abs(k - 1) > 0.01 then
			pcall(function()
				m:ScaleTo(m:GetScale() * k)
			end)
		end
	else
		m = if item.Kind == "Ring" then fallbackRing() else fallbackPickup(item)
	end
	if item.Kind == "Ring" then -- lit from inside: a gold pool of light on the player and the clouds as they pass through
		local light = Instance.new("PointLight")
		light.Color, light.Range, light.Brightness, light.Shadows = GOLD, SpawnPlan.RING_RADIUS * 2.2, 1.6, false
		light.Parent = m.PrimaryPart or m:FindFirstChildWhichIsA("BasePart", true)
	end
	m.Name = key
	return m
end

-- Day 8: a pickup twinkles in its zone colour from a point at its centre; a ring sheds gold twinkles round its rim (a
-- Disc emitter with ShapePartial 1 = the outer edge only, on an invisible part in the ring's plane). Built once per
-- pooled visual and carried by PivotTo; off under ReducedMotion
local function idleFx(m: Model, item: any): ParticleEmitter?
	local tw = T.twinkle
	if not tw then
		return nil
	end
	if item.Kind == "Ring" then
		local r = SpawnPlan.RING_RADIUS
		local rim = Instance.new("Part")
		rim.Name = "RimFx"
		rim.Size = Vector3.new(r * 2, r * 2, r * 2) -- the disc takes the part's X / Z extent
		rim.Transparency = 1
		decor(rim)
		rim.CFrame = m:GetPivot() * CFrame.Angles(math.rad(90), 0, 0) -- disc normal (Top) along the ring's axis
		rim.Parent = m
		return FXKit.emitter(rim, {
			tex = tw,
			book = "loop",
			rate = 12,
			life = NumberRange.new(0.6, 1),
			size = FXKit.seq({ 0, 1.5, 0 }),
			alpha = FXKit.seq({ 0.1, 0, 0.6 }),
			color = FXKit.cs(Color3.new(1, 1, 1), GOLD),
			speed = NumberRange.new(0.5, 1.5),
			shape = Enum.ParticleEmitterShape.Disc,
			style = Enum.ParticleEmitterShapeStyle.Volume,
			partial = 1,
			name = "RimTwinkle",
		})
	end
	local zone = ZonesConfig.Get(item.ZoneId) or ZonesConfig.List[1]
	local host = m.PrimaryPart or m:FindFirstChildWhichIsA("BasePart", true)
	if not host then
		return nil
	end
	local a = Instance.new("Attachment")
	a.Name = "TwinkleFx"
	a.Parent = host
	return FXKit.emitter(a, {
		tex = tw,
		book = "loop",
		rate = 5,
		life = NumberRange.new(0.7, 1.1),
		size = FXKit.seq({ 0, 2.2, 0 }),
		alpha = FXKit.seq({ 0.1, 0, 0.5 }),
		color = FXKit.cs(Color3.new(1, 1, 1), zone.Colors.Accent),
		speed = NumberRange.new(3, 6),
		drag = 2,
		name = "IdleTwinkle",
	})
end

-- pool ---------------------------------------------------------------------------------------------------------------

local function keyFor(item: any): string
	if item.Kind == "Ring" then
		return "RingGlow" -- neon gold everywhere (Day 16 glow); before that only sections 4+, where night light turned them olive
	end
	return "Pickup_" .. tostring(item.PickupKey)
end

local function acquire(item: any)
	local key = keyFor(item)
	local pool = pools[key]
	local v: Visual? = if pool then table.remove(pool) else nil
	if not v then
		local m = buildVisual(key, item)
		v = { Model = m, Key = key, Item = item, Base = CFrame.identity, Spin = item.Kind ~= "Ring", Fx = idleFx(m, item), Size = m:GetScale(), Far = 1, Off = Vector3.zero }
	end
	local vis = v :: Visual
	vis.Item = item
	vis.Base, vis.Off = CorridorMath.frameAt(item.S, item.Ox, item.Oy), Vector3.zero
	vis.Model:PivotTo(vis.Base)
	vis.Model.Parent = folder
	if vis.Fx then
		vis.Fx.Enabled = not reduced()
	end
	table.insert(active, vis)
end

local function release(i: number)
	local v = active[i]
	active[i] = active[#active]
	active[#active] = nil
	v.Model.Parent = nil
	local pool = pools[v.Key]
	if not pool then
		pool = {}
		pools[v.Key] = pool
	end
	table.insert(pool, v)
end

local function releaseAll()
	for i = #active, 1, -1 do
		release(i)
	end
end

-- world parts hidden locally (clouds, gates) ----------------------------------------------------------------------

local function hideModel(model: Instance, list: { BasePart })
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.LocalTransparencyModifier = 1
			table.insert(list, d)
		end
	end
end

local function restoreWorld()
	for _, p in hiddenParts do
		p.LocalTransparencyModifier = 0
	end
	table.clear(hiddenParts)
	for _, p in gateParts do
		p.LocalTransparencyModifier = 0
	end
	table.clear(gateParts)
	gateStart = -1
end

local function corridorChild(group: string, name: string): Instance?
	local sky = workspace:FindFirstChild("SkyCorridor")
	local g = sky and sky:FindFirstChild(group)
	return g and g:FindFirstChild(name)
end

-- effects ------------------------------------------------------------------------------------------------------------

-- Day 8: fires a layered burst if its textures were uploaded (false = the caller runs its Day 3 effect)
local function playRich(name: string, cf: CFrame, color: Color3?, scale: number?): boolean
	local b = rich[name]
	if not b then
		return false
	end
	FXKit.play(b, cf, color, scale, reduced(), fxBudget)
	return true
end

local function setSpeedRate(rate: number)
	if math.abs(rate - speedRate) < 0.05 * math.max(rate, speedRate, 1) and not (rate == 0 and speedRate ~= 0) then
		return
	end
	speedRate = rate
	for _, e in speedEmitters do
		e.Rate = rate
		e.Enabled = rate > 0
	end
end

-- the sparks stop emitting and finish their short life (no pop)
local function stopSputter()
	local a = sputter
	if a then
		sputter = nil
		for _, e in a:GetChildren() do -- Day 8: the embers and their smoke
			if e:IsA("ParticleEmitter") then
				e.Enabled = false
			end
		end
		task.delay(1, function()
			a:Destroy()
		end)
	end
end

local function startSputter()
	stopSputter()
	local char = Players.LocalPlayer.Character
	local torso = char and (char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso"))
	if not torso or not torso:IsA("BasePart") then
		return
	end
	local a = Instance.new("Attachment")
	a.Name = "ConstellationSputter"
	a.Position = Vector3.new(0, 0.4, 0.8)
	-- Day 8: hot vfx_ember sparks (a soft glow round each) instead of the default sparkle, plus grey-orange smoke
	-- wisps coughing off the wings (not under ReducedMotion)
	emitter(a, {
		Enabled = true,
		Rate = 28,
		Texture = T.ember or SPARKLE,
		Color = ColorSequence.new(Color3.fromRGB(255, 230, 120), Color3.fromRGB(255, 140, 50)),
		Size = if T.ember then FXKit.seq({ 0.9, 0.5, 0 }) else seq(0.6, 0.1),
		Transparency = seq(0.1, 1),
		Lifetime = NumberRange.new(0.5, 0.9),
		Speed = NumberRange.new(4, 9),
		SpreadAngle = Vector2.new(35, 35),
		EmissionDirection = Enum.NormalId.Back,
		Acceleration = Vector3.new(0, -10, 0),
		Drag = 1.5,
		RotSpeed = NumberRange.new(-120, 120),
		LightEmission = 0.6,
		LockedToPart = true, -- left behind they would drift into the lens, 16 studs after him
	})
	local puff = T.dust
	if puff and not reduced() then
		local e = FXKit.emitter(a, {
			tex = puff,
			rate = 7,
			life = NumberRange.new(0.5, 0.8),
			size = FXKit.seq({ 0.6, 1.8, 2.6 }),
			alpha = FXKit.seq({ 0.55, 0.7, 1 }),
			color = FXKit.cs(Color3.fromRGB(255, 190, 120), Color3.fromRGB(150, 140, 150)),
			speed = NumberRange.new(3, 6),
			spread = Vector2.new(25, 25),
			dir = Enum.NormalId.Back,
			accel = Vector3.new(0, 2, 0),
			drag = 2,
			light = 0.2,
			influence = 0.5,
			spin = NumberRange.new(-40, 40),
			locked = true,
		})
		e.Enabled = true
	end
	a.Parent = torso
	sputter = a
end

-- the cone of wind before fast wings: blocks of air stream back over it from a point before him, out round him, like the wave at a
-- ship's bow. What it blows apart goes the same way: blocks in the storm cloud's own colour, thrown out to all sides, never at the lens
local AIR, CHUNKS, CHUNK_SECONDS = 12, 36, 0.85
local CLOUD_COLORS = { StormAnvil = Color3.fromRGB(128, 110, 186), PlasmaMine = Color3.fromRGB(84, 94, 134), CryoShard = Color3.fromRGB(176, 226, 255), VoidRift = Color3.fromRGB(96, 66, 158) }
local bow: any = nil
local function buildBow()
	bow = { Air = {}, Chunks = {}, Power = 0, Shown = 0, Flare = -10 }
	for i = 1, AIR do
		bow.Air[i] = holderPart("WindBlock")
		bow.Air[i].Material = Enum.Material.Neon
	end
	for i = 1, CHUNKS do
		bow.Chunks[i] = { Part = holderPart("CloudBlock"), On = false }
	end
end
local function stepBow(run: any, at: BasePart?, now: number, dt: number)
	local b = bow
	local on = at ~= nil and run ~= nil and run.MaxSpeed >= SpawnPlan.WIND_SPEED and State.FlightState == "Flying"
		and not State.FilmAlone and not Players.LocalPlayer:GetAttribute("FilmName")
	if not b then
		if on then
			buildBow()
		end
		return
	end
	for _, c in b.Chunks do
		if c.On then
			local left = CHUNK_SECONDS - (now - c.T)
			c.On = run ~= nil and left > 0
			if c.On then
				c.P += c.V * dt
				c.Part.Size = Vector3.one * c.S * math.min(1, left / 0.25)
				c.Part.CFrame = CFrame.new(c.P) * CFrame.Angles(c.A + 5 * left, c.A + 3 * left, 0)
			else
				c.Part.Transparency = 1
			end
		end
	end
	local calm = reduced()
	local want = if on then 0.5 + 0.3 * math.clamp((run.MaxSpeed - SpawnPlan.WIND_SPEED) / 210, 0, 1) else 0
	b.Power += (want - b.Power) * (1 - math.exp(-4 * dt))
	local show = if want == 0 and b.Power < 0.02 then 0 else b.Power + (1 - b.Power) * (if calm then 0 else math.exp(-5 * math.max(0, now - b.Flare)))
	if not at or show == 0 then
		if b.Shown > 0 then
			b.Shown = 0
			for _, p in b.Air do
				p.Transparency = 1
			end
		end
		return
	end
	if b.Shown == 0 then
		local wing = WingsConfig.Get(tonumber(Players.LocalPlayer:GetAttribute("EquippedWingTier")) or 1)
		for _, p in b.Air do
			p.Color = (if wing then wing.Colors.Trail else CYAN):Lerp(Color3.new(1, 1, 1), 0.55)
		end
	end
	b.Shown = show
	local way = CFrame.lookAt(at.Position, at.Position + CorridorMath.DIR, CorridorMath.UP)
	for i, p in b.Air do
		local u = (0.618 * i + (if calm then 0 else 2.6 * now)) % 1
		p.Size = Vector3.new(0.6 + 0.6 * u, 0.35 + 0.35 * u, 3 + 5 * u)
		p.Transparency = 1 - 0.85 * show * math.sin(math.pi * u) ^ 0.6
		p.CFrame = way * CFrame.Angles(0, 0, 2.4 * i + (if calm then 0 else 0.7 * now)) * CFrame.new(2 + 11 * u ^ 0.6, 0, 27 * u - 20)
			* CFrame.Angles(0, math.atan2(6.6 * math.max(u, 0.05) ^ -0.4, 27), 0)
	end
end
local function blowApart(model: Instance?, pos: Vector3, speed: number)
	if not bow then
		return
	end
	local color = CLOUD_COLORS.StormAnvil
	for name, c in CLOUD_COLORS do
		if model and model:FindFirstChild(name, true) then
			color = c
		end
	end
	local now, turn = os.clock(), math.random() * 6
	local n = if reduced() then 4 else 12
	bow.Flare = now
	for _, c in bow.Chunks do
		if n > 0 and not c.On then
			local out = CorridorMath.RIGHT * math.cos(turn + 2.4 * n) + CorridorMath.UP * math.sin(turn + 2.4 * n)
			c.On, c.T, c.A, c.S = true, now, math.random() * 6, 2.2 + 2.6 * math.random()
			c.P = pos + out * (5 + 5 * math.random())
			c.V = out * (90 + 90 * math.random()) + CorridorMath.DIR * speed * (0.45 + 0.25 * math.random())
			c.Part.Color, c.Part.Transparency = color:Lerp(Color3.new(1, 1, 1), if n % 4 == 0 then 0.85 else 0.25 * math.random()), 0
			n -= 1
		end
	end
end

-- wind = the flyer's speed when his wind blows it apart before he is there
function M.ShatterCloud(item: any, harmless: boolean, wind: number?)
	if type(item) ~= "table" then
		return
	end
	local model = corridorChild("StormClouds", tostring(item.Id))
	if model then
		hideModel(model, hiddenParts)
	end
	local pos = CorridorMath.worldPos(item.S, item.Ox, item.Oy)
	if wind then -- its blocks fly on top of the mist below
		blowApart(model, pos, wind)
		State.Signals.CameraShake:Fire(0.25, 0.15)
	end
	-- Day 8: billowing flipbook smoke + dust; a hit crackles with lightning and sparks, a clear (harmless) shatter
	-- sparkles and rings
	if not playRich(if harmless then "CloudClear" else "CloudHit", CFrame.new(pos)) then
		emitAt("Mist", pos, if harmless then 12 else 10, if harmless then Color3.fromRGB(235, 240, 255) else Color3.fromRGB(150, 130, 175))
	end
	if harmless then
		State.PlaySfx("CloudShatter")
	else
		State.Signals.CameraShake:Fire(0.8, 0.25)
	end
end

-- a section's second colour: its trim, or its ground where the trim is nearly the accent again
local function secondColor(zone: any): Color3
	local a, b = zone.Colors.Accent :: Color3, zone.Colors.GroundTrim :: Color3
	return if Vector3.new(a.R - b.R, a.G - b.G, a.B - b.B).Magnitude > 0.24 then b else zone.Colors.GroundTop
end

local function gateShatter(zoneId: number, first: boolean?)
	local zone = ZonesConfig.Get(zoneId)
	if not zone then
		return
	end
	for _, p in gateParts do
		p.LocalTransparencyModifier = 1
		table.insert(hiddenParts, p) -- restored with the clouds on return
	end
	table.clear(gateParts)
	local gate = corridorChild("SectionGates", "Gate_" .. zoneId)
	if gate then
		for _, d in gate:GetDescendants() do
			if d:IsA("BasePart") then
				table.insert(gateParts, d)
			end
		end
	end
	gateStart = os.clock()
	if State.FilmAlone then -- Cine/TakeoffFilm: the first gate stands beside the pad, and its splinters would fly over the launch
		return
	end
	-- Day 8: the burst sits 45 studs past the gate, because at flight speed the chase camera passes the gate plane under
	-- 0.1 s after this fires: the player bursts through the shard spray a beat later instead of leaving it behind unseen
	-- 2026-12-26: at 400 studs a second that was gone in 0.16 s, so the blocks ride before the lens. Not on a first visit: its film
	-- turns the lens about, and the burst in the world is what it was made with
	local ride, run = rich.GateRide, State.Run
	if ride and not first then
		ride.layers[1].e.Color = ColorSequence.new(secondColor(zone))
		playRich("GateRide", ride.part.CFrame, zone.Colors.Accent)
		if run then -- a short light where he is a tenth of a second from now
			FXKit.pulse(CorridorMath.worldPos(zone.StartS + 0.1 * run.MaxSpeed, run.Ox, run.Oy), zone.Colors.Accent, 50, 0.25)
		end
	elseif not playRich("Gate", CorridorMath.frameAt(zone.StartS + 45, 0, 0) * CFrame.Angles(math.rad(90), 0, 0), zone.Colors.Accent) then
		emitAt("Shards", CorridorMath.worldPos(zone.StartS, 0, 0), 20, zone.Colors.Accent)
	end
	if first then -- Day 12 (V5): a first visit also lights up and throws paper
		local at = CorridorMath.worldPos(zone.StartS + 60, 0, 0)
		FXKit.pulse(at, zone.Colors.Accent, 30, 0.5)
		playRich("GateConfetti", CFrame.new(at), zone.Colors.Accent)
	end
	State.PlaySfx("GateShatter")
	if first then
		State.Signals.CameraShake:Fire(0.6, 0.3)
	end
end

-- Launch release (GDD 6B): 120 ms Highlight flash on the LaunchPad, destroyed right after; the pad's and the
-- character's particles freeze (TimeScale 0) for the hit-stop. UI and audio never freeze.
local TIMING_COLOR = { Perfect = Color3.fromRGB(255, 190, 40), Good = Color3.fromRGB(205, 222, 228), Miss = CYAN } -- the colours of the pad's power

-- film = Cine/TakeoffFilm plays: it lights the launch itself, so the flash is three frames and the bloom is left alone
function M.LaunchFlash(hitStop: number, timing: string?, film: boolean?)
	local flash = if film then 0.05 else FLASH_SECONDS
	local col = TIMING_COLOR[timing or ""] or GOLD
	local hub = workspace:FindFirstChild("HubIsland")
	local pad = hub and hub:FindFirstChild("LaunchPad")
	if pad then
		local h = Instance.new("Highlight")
		h.Name = "LaunchFlash"
		h.FillColor = PALE_GOLD
		h.OutlineColor = Color3.new(1, 1, 1)
		h.FillTransparency = 0.3
		h.OutlineTransparency = 0
		h.DepthMode = Enum.HighlightDepthMode.Occluded
		h.Adornee = pad
		h.Parent = pad
		TweenService:Create(h, TweenInfo.new(flash, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			FillTransparency = 1,
			OutlineTransparency = 1,
		}):Play()
		task.delay(flash, function()
			h:Destroy()
		end)
	end
	-- Day 3 blastoff: neon sonic shockwave across the pad, radius 6 -> 36 over 0.28 s, transparency 0.2 -> 1
	-- Day 8: two flat vfx_shock_fb rings, a dust kick off the deck and rising wisps instead of the adornment ring
	local padAt = WorldConfig.Hub.LaunchPad :: Vector3
	local holder = shockPart
	local deck = CFrame.new(padAt.X, (WorldConfig.Hub.TopY :: number) + 1.7, padAt.Z)
	if playRich("Launch", deck, col) then
		holder = nil
		-- Day 12 (V1): contact light, a screen kick and a shake after the hit-stop; a column of light up the corridor
		local up = deck.Position + Vector3.new(0, 3, 0)
		FXKit.pulse(up, col, 34, 0.3)
		if not film then
			FXKit.kick(0.2, 0.25, col)
		end
		FXKit.pillar(CFrame.lookAt(up, up + CorridorMath.DIR), col, 46, 4, 0.35)
		task.delay(math.clamp(hitStop, 0, 0.2), function()
			State.Signals.CameraShake:Fire(0.9, 0.3)
		end)
		if timing == "Perfect" and not film then
			task.delay(0.12, function()
				playRich("LaunchPerfect", deck, PALE_GOLD)
			end)
		end
	end
	if holder then
		local padPos = WorldConfig.Hub.LaunchPad :: Vector3
		holder.CFrame = CFrame.new(padPos.X, (WorldConfig.Hub.TopY :: number) + 1.7, padPos.Z)
		pcall(function()
			local ring = Instance.new("CylinderHandleAdornment")
			ring.Name = "PadShockwave"
			ring.Adornee = holder
			ring.CFrame = CFrame.Angles(math.rad(90), 0, 0)
			ring.Height = 0.4
			ring.Radius = 6
			ring.InnerRadius = 5.2
			ring.Color3 = PALE_GOLD
			ring.Transparency = 0.2
			ring.Parent = holder
			TweenService:Create(ring, TweenInfo.new(0.28, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
				Radius = 36,
				InnerRadius = 34,
				Transparency = 1,
			}):Play()
			task.delay(0.35, function()
				ring:Destroy()
			end)
		end)
	end
	local frozen: { [ParticleEmitter]: number } = {}
	local function freeze(root: Instance?)
		if not root then
			return
		end
		for _, d in root:GetDescendants() do
			if d:IsA("ParticleEmitter") and d.TimeScale > 0 then
				frozen[d] = d.TimeScale
				d.TimeScale = 0
			end
		end
	end
	freeze(pad)
	freeze(Players.LocalPlayer.Character)
	if next(frozen) then
		task.delay(math.clamp(hitStop, 0, 0.2), function()
			for e, ts in frozen do
				e.TimeScale = ts
			end
		end)
	end
end

-- the hub's own light as it was before the first flight (Cine/HomecomingFilm goes back to it)
function M.HubLight(): any
	return hubLighting
end

function M.LandingShockwave(position: Vector3)
	if typeof(position) ~= "Vector3" then
		return
	end
	State.Signals.CameraShake:Fire(1.2, 0.35)
	State.PlaySfx("LandingBoom")
	-- Day 8: a flat flipbook shock ring (radius 28 like the old adornment) with a faster inner ring, a dust skirt,
	-- thrown embers and twinkles
	if playRich("Landing", CFrame.new(position + Vector3.new(0, 0.5, 0))) then
		return
	end
	emitAt("Dust", position + Vector3.new(0, 0.5, 0), 18, nil)
	local holder = shockPart
	if not holder then
		return
	end
	holder.CFrame = CFrame.new(position + Vector3.new(0, 0.35, 0))
	pcall(function()
		local ring = Instance.new("CylinderHandleAdornment")
		ring.Name = "Shockwave"
		ring.Adornee = holder
		ring.CFrame = CFrame.Angles(math.rad(90), 0, 0)
		ring.Height = 0.5
		ring.Radius = 1.5
		ring.InnerRadius = 0.8
		ring.Color3 = GOLD
		ring.Transparency = 0.1
		ring.AlwaysOnTop = false
		ring.Parent = holder
		local tween = TweenService:Create(ring, TweenInfo.new(0.65, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Radius = 28,
			InnerRadius = 26,
			Transparency = 1,
		})
		tween:Play()
		task.delay(0.8, function()
			ring:Destroy()
		end)
	end)
end

-- signals ------------------------------------------------------------------------------------------------------------

-- zone ambience: only the current zone's emitters run; motion-heavy ones stay off under ReducedMotion
local function setAmbience(zoneId: number)
	local prev = ambZone
	ambZone = zoneId
	local key = zoneId * 2 + (if reduced() then 1 else 0)
	if key == ambKey then
		return
	end
	ambKey = key
	local still = reduced()
	local cut = prev > 0 and zoneId > 0 and prev ~= zoneId -- one section into the next (not the run's end)
	for z, list in ambFx do
		for _, a in list do
			local rate = if z ~= zoneId then 0 elseif still then a.rr else a.rate
			a.e.Rate = rate
			a.e.Enabled = rate > 0
			-- Day 18: locked layers ride with the camera, so at a gate the old section's are cleared (under the gate's
			-- flash) and the new section's start part-filled: a section lasts about 3 s at its own wing's speed
			if z == prev and cut and a.e.LockedToPart then
				a.e:Clear()
			end
			if a.pre and rate > 0 and not still then
				a.e:Emit(math.ceil(a.pre * FXKit.DeviceScale))
			end
		end
	end
	for z, list in ambBeams do
		for _, b in list do
			b.Enabled = z == zoneId
			b.TextureSpeed = if still then 0 else ambBeamSpeed[b] or 0.04
		end
	end
end

local function ambienceEvent(now: number)
	nextAmbEvent = now + 2.5 + math.random() * 4
	if reduced() then
		return
	end
	local sheet = sheetEmitter
	if ambZone == 3 and sheet then -- Day 8: one or two flipbook bolts flicker inside the far cloud bank
		sheet:Emit(math.random(1, 2))
		if flashImg then -- under them, the glow (a half-strength flicker: the bolts carry the flash)
			local img = flashImg
			task.spawn(function()
				for _, a in { 0.55, 0.9, 0.7, 1 } do
					img.ImageTransparency = a
					task.wait(0.06)
				end
			end)
		end
	elseif ambZone == 3 and flashImg then -- sheet lightning glowing inside a far cloud bank
		local img = flashImg
		task.spawn(function()
			for _, a in { 0.25, 0.85, 0.4, 1 } do
				img.ImageTransparency = a
				task.wait(0.06)
			end
		end)
	elseif ambZone == 5 and starEmitter then
		starEmitter:Emit(1)
	end
end

local function onRunStarted(run: any)
	releaseAll()
	restoreWorld()
	table.clear(collected)
	table.clear(runItems)
	local list = SpawnPlan.Build(run.PickupSeed)
	for _, it in list do
		if it.S >= (run.WarpTo or 0) then -- a warp launch flies over the others
			table.insert(runItems, it)
		end
	end
	table.sort(runItems, function(a: any, b: any): boolean
		return a.S < b.S
	end)
	nextIdx = 1
	runOn = true
	stopSputter()
	setAmbience(1)
end

-- dive start (RunEnded), abort and return to the hub
local function onRunEnded(_finalS: number?, reason: string?)
	if reason == "Landed" then -- stamina 0: a puff of exhaustion sparks off the wings as the thrust dies
		local char = Players.LocalPlayer.Character
		local hrp = char and char:FindFirstChild("HumanoidRootPart")
		if hrp and hrp:IsA("BasePart") then
			if not playRich("CollectPickup", CFrame.new(hrp.Position), Color3.fromRGB(255, 165, 80), 1.2) then
				emitAt("Collect", hrp.Position, 22, Color3.fromRGB(255, 165, 80))
			end
		end
	end
	runOn = false
	releaseAll()
	stepBow(nil, nil, 0, 1)
	setSpeedRate(0)
	setAmbience(0)
	stopSputter()
	State.PlaySfx("StaminaSputter", { Stop = true })
end

local ringChain, lastRingAt = 0, -10
local popUntil = 0 -- until then the last pickup's pop is carried along with the flyer
local lineTint = Color3.fromRGB(235, 248, 255)
local function onPickup(item: any)
	if type(item) ~= "table" then
		return
	end
	collected[item.Id] = true
	for i = #active, 1, -1 do
		if active[i].Item == item or active[i].Item.Id == item.Id then
			release(i)
		end
	end
	local zone = ZonesConfig.Get(item.ZoneId)
	local color = if item.Kind == "Ring" then GOLD elseif zone then zone.Colors.Accent else PALE_GOLD
	local at = CorridorMath.worldPos(item.S, item.Ox, item.Oy)
	-- Day 8: layered pop (flare, twinkle bloom, ring, sparks, glitter); rings and pickups have their own pooled holders,
	-- so a ring's gold never repaints a pickup's colour mid-flight
	-- Day 12 (V2): a ring through the ring's own plane, lines shot past, an FOV tick and a 0.6 s boost for the speed
	-- lines and wing trails (State.Boost). The third ring inside 2.5 s and on burns hotter and bigger.
	local scale = 1
	if item.Kind == "Ring" then
		local now = os.clock()
		local alone = now - lastRingAt > 0.6
		ringChain = if now - lastRingAt < 2.5 then ringChain + 1 else 1
		lastRingAt = now
		if ringChain >= 3 then
			scale, color = 1.12, GOLD:Lerp(PALE_GOLD, 0.4)
		end
		if State.FilmAlone or Players.LocalPlayer:GetAttribute("FilmName") then -- a film's picture has no room for it
			return
		end
		State.Boost = now
		if runOn and not reduced() then
			for _, e in speedEmitters do -- a burst of lines with the boost
				e:Emit(3)
			end
		end
		playRich("RingPlane", CorridorMath.frameAt(item.S, item.Ox, item.Oy) * CFrame.Angles(math.rad(90), 0, 0), color, scale)
		local cam = workspace.CurrentCamera
		if cam and not reduced() then
			State.Signals.FovPunch:Fire(cam.FieldOfView + 4, 0.1)
		end
		if rich.Hoop then
			rich.CollectRing.layers[1].e.Color = ColorSequence.new(if zone then zone.Colors.Accent else PALE_GOLD)
			-- fast wings take five rings a second: one hoop and one light for a row of them, or they would veil the way (Day 12)
			local run = State.Run
			if alone and run and not reduced() then
				rich.Hoop:Emit(1)
				FXKit.pulse(CorridorMath.worldPos(run.S + 0.1 * run.MaxSpeed, run.Ox, run.Oy), GOLD, 36, 0.2)
			end
		end
	end
	popUntil = os.clock() + 0.9
	if not playRich(if item.Kind == "Ring" then "CollectRing" else "CollectPickup", CFrame.new(at) * ACROSS, color, scale) then
		emitAt("Collect", at, if item.Kind == "Ring" then 14 else 18, color)
	end
end

local eventSkyMod: any = nil -- Flight/EventSky (Start): also owns the six section skies (Day 4)

local function onZone(zoneId: number, first: boolean?)
	local zone = ZonesConfig.Get(zoneId)
	if runOn then
		gateShatter(zoneId, first)
		setAmbience(zoneId)
		-- Day 12 (V3): the lines take a quarter of the section's accent
		lineTint = Color3.fromRGB(235, 248, 255):Lerp(if zone then zone.Colors.Accent else CYAN, 0.25)
		local cs = ColorSequence.new(lineTint)
		for _, e in speedEmitters do
			e.Color = cs
		end
	end
	local fs = State.FlightState
	if zone and fs ~= "Revealing" and fs ~= "Hub" then
		LightingFx.TweenTo(zone.Lighting, 1.2)
		if eventSkyMod then
			-- the section's own skybox, grade and clock at once, behind the gate's splinters (EventSky's own flash hid the way in
			-- white for half a second); the first time Cine/HorizonFilm covers the swap
			eventSkyMod.SetSection(zoneId, zoneId >= 2 and (first == true or not reduced()))
		end
	end
end

local function onFlightState(newState: string, old: string)
	if newState == "Hub" and old ~= "Hub" then
		onRunEnded()
		restoreWorld()
		if hubLighting then
			LightingFx.TweenTo(hubLighting, 1)
		end
		if eventSkyMod then
			eventSkyMod.SetSection(nil) -- the hub wears section 1's sky
		end
	end
end

-- per frame ----------------------------------------------------------------------------------------------------------

-- a ring near his way swings in to him over the last SWING_SECONDS, and back when he turns away. Only a ring that will count
-- moves, and never further than its touch does (SpawnPlan.HitRadius)
local function swingRing(v: Visual, run: any, ahead: number, swing: number, dt: number)
	local want = Vector3.zero
	if ahead < SWING_SECONDS * run.MaxSpeed then
		local way = Vector3.new(run.Ox - v.Item.Ox, run.Oy - v.Item.Oy, 0)
		local off, free = way.Magnitude, SpawnPlan.HitRadius(v.Item)
		if off > free * 0.5 and off < free + swing then
			want = way.Unit * math.min(swing, off - free * 0.5)
		end
	end
	if want == v.Off then
		return
	end
	v.Off += (want - v.Off) * (1 - math.exp(-12 * dt))
	if (want - v.Off).Magnitude < 0.05 then
		v.Off = want
	end
	v.Model:PivotTo(CorridorMath.frameAt(v.Item.S, v.Item.Ox + v.Off.X, v.Item.Oy + v.Off.Y))
end

local function step(dt: number)
	local run = State.Run
	local now = os.clock()
	if runOn and run then
		local s = run.S
		local n = #runItems
		if State.FilmAlone == "Clear" then -- Cine/HorizonFilm: the lens backs through them before his face; they are back when it has turned
			releaseAll()
			nextIdx = 1
		end
		local view = math.max(AHEAD, VIEW_SECONDS * run.MaxSpeed)
		local swing = SpawnPlan.Swing(run.MaxSpeed) + (Players.LocalPlayer:GetAttribute("CatchReach") or 0) -- the Sky Magnet pass
		local new = 3 -- a frame: at top speed forty of them come into view with the first
		while new > 0 and nextIdx <= n and runItems[nextIdx].S <= s + view and not State.FilmAlone do -- TakeoffFilm keeps the way clear until its cut
			local item = runItems[nextIdx]
			nextIdx += 1
			if not collected[item.Id] and item.S >= s - BEHIND then
				acquire(item)
				new -= 1
			end
		end
		local i = 1
		while i <= #active do
			local v = active[i]
			local ahead = v.Item.S - s
			if ahead < -BEHIND then
				release(i)
			else
				local far = if ahead > AHEAD then (ahead / AHEAD) ^ 0.6 else 1 -- drawn larger out there, or they would be specks
				if far ~= v.Far and (far == 1 or math.abs(far - v.Far) > 0.05) then
					v.Far = far
					v.Model:ScaleTo(v.Size * far)
				end
				if not v.Spin then
					if swing > 0 then
						swingRing(v, run, ahead, swing, dt)
					end
				elseif ahead < AHEAD then
					v.Model:PivotTo(v.Base * CFrame.new(0, math.sin(now * 3 + v.Item.S) * 0.6, 0) * CFrame.Angles(0, now * 2.4, 0))
				end
				i += 1
			end
		end
		-- speed lines on a holder 45 studs ahead of the camera
		local cam = workspace.CurrentCamera
		local hrpSpeed = 0
		local char = Players.LocalPlayer.Character
		local hrp = char and char:FindFirstChild("HumanoidRootPart")
		if hrp and hrp:IsA("BasePart") then
			hrpSpeed = hrp.AssemblyLinearVelocity.Magnitude
			if now < popUntil and rich.CollectRing then
				rich.CollectRing.part.CFrame = CFrame.new(hrp.Position) * ACROSS
				rich.CollectPickup.part.CFrame = rich.CollectRing.part.CFrame
			end
		end
		stepBow(run, if hrp and hrp:IsA("BasePart") then hrp else nil, now, dt)
		local holder = speedHolder
		if cam and holder then
			holder.CFrame = cam.CFrame * CFrame.new(0, 0, -45)
		end
		local k = math.clamp((hrpSpeed - 60) / 190, 0, 1)
		local flying = not reduced() and State.FlightState == "Flying"
		-- Day 12 (V3): double rate for 0.6 s after a ring (State.Boost)
		local boosted = now - (tonumber(State.Boost) or -10) < 0.6
		setSpeedRate(if flying then math.floor((4 + 16 * k) * (if boosted then 2 else 1)) else 0)
		local rib = if flying and k > 0 then math.floor(2 + 14 * k) else 0
		if rib ~= ribbonRate then
			ribbonRate = rib
			for _, e in ribbonEmitters do
				e.Rate = rib
				e.Enabled = rib > 0
			end
		end
		-- Day 8: air specks only past ~150 s/s (k 0.45), up to 13 / s per emitter at the cap
		local air = if flying and k > 0.45 then math.floor(4 + 18 * (k - 0.45)) else 0
		if air ~= airRate then
			airRate = air
			for _, e in airEmitters do
				e.Rate = air
				e.Enabled = air > 0
			end
		end
		if cam and ambZone > 0 then
			local ah, fh = ambHolder, farHolder
			if ah then
				ah.CFrame = CFrame.new(cam.CFrame.Position + cam.CFrame.LookVector * 50)
			end
			if fh then -- far off to one side and below: shooting stars and sheet lightning read as distant
				fh.CFrame = CFrame.new(cam.CFrame.Position + cam.CFrame.LookVector * 320 + cam.CFrame.RightVector * 160 + Vector3.new(0, 40, 0))
			end
			local dh = deepHolder
			if dh then -- Day 8: the deep layer, world-aligned like the near box
				dh.CFrame = CFrame.new(cam.CFrame.Position + cam.CFrame.LookVector * 230)
			end
			if now >= nextAmbEvent then
				ambienceEvent(now)
			end
		end
	end
	-- gate shatter: white flash then fade out over 0.7 s
	if gateStart > 0 then
		local u = (now - gateStart) / GATE_SHATTER_SECONDS
		local ltm = if u >= 1 then 1 else u * u
		for _, p in gateParts do
			p.LocalTransparencyModifier = ltm
		end
		if u >= 1 then
			gateStart = -1
			for _, p in gateParts do
				table.insert(hiddenParts, p)
			end
			table.clear(gateParts)
		end
	end
end

-- ambient windmills ----------------------------------------------------------------------------------------------------
-- Blades tagged "SpinBlade" by WorldBuilder (Util.SpinBlades, attributes SpinCenter/SpinAxis) turn about their hub at
-- 30 Hz, only within SPIN_RANGE of the camera, in one BulkMoveTo per tick. Streaming re-creates a blade in its built
-- pose, so its offset from the hub is read once when it appears.
local SPIN_RATE = 0.8 -- rad/s
local SPIN_TICK = 1 / 30
local SPIN_RANGE = 700
type Blade = { Center: CFrame, Axis: Vector3, Rel: CFrame }
local blades: { [BasePart]: Blade } = {}
local spinAcc = 0
local movers: { BasePart } = {}
local moverCFrames: { CFrame } = {}

local function addBlade(inst: Instance)
	if not inst:IsA("BasePart") or blades[inst] then
		return
	end
	local c, a = inst:GetAttribute("SpinCenter"), inst:GetAttribute("SpinAxis")
	if typeof(c) ~= "Vector3" or typeof(a) ~= "Vector3" then
		return
	end
	local center = CFrame.new(c)
	blades[inst] = { Center = center, Axis = a, Rel = center:Inverse() * inst.CFrame }
end

local function spinStep(dt: number)
	spinAcc += dt
	if spinAcc < SPIN_TICK then
		return
	end
	spinAcc = 0
	local cam = workspace.CurrentCamera
	if not cam then
		return
	end
	local eye = cam.CFrame.Position
	local angle = os.clock() * SPIN_RATE
	table.clear(movers)
	table.clear(moverCFrames)
	for part, b in blades do
		if (b.Center.Position - eye).Magnitude < SPIN_RANGE then
			table.insert(movers, part)
			table.insert(moverCFrames, b.Center * CFrame.fromAxisAngle(b.Axis, angle) * b.Rel)
		end
	end
	if #movers > 0 then
		workspace:BulkMoveTo(movers, moverCFrames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

local function startWindmills(perf: any)
	local CollectionService = game:GetService("CollectionService")
	for _, p in CollectionService:GetTagged("SpinBlade") do
		addBlade(p)
	end
	CollectionService:GetInstanceAddedSignal("SpinBlade"):Connect(addBlade)
	CollectionService:GetInstanceRemovedSignal("SpinBlade"):Connect(function(p: Instance)
		blades[p :: BasePart] = nil
	end)
	RunService.Heartbeat:Connect(perf.Wrap("Windmills", spinStep))
end

-- hazard lights (Day 2 P6) ------------------------------------------------------------------------------------------
-- "StormFlash" bolts (Corridor buildCloud, Z1-3) blink a double flicker on their own 2.6-4.2 s rhythm; "HazardPulse"
-- lights (Z5 cryo glow) breathe. 30 Hz, only within SPIN_RANGE; a shattered cloud (LocalTransparencyModifier 1) stays dark.
type Flash = { Seed: number, Period: number }
local flashers: { [Instance]: Flash } = {}
local hazAcc = 0

local function addFlash(inst: Instance)
	-- a shared FlashSeed (P7 Tesla arcs: one bolt, several links) makes the parts blink together
	local seed = inst:GetAttribute("FlashSeed")
	local h = if type(seed) == "number" then seed % 1 else (#inst:GetFullName() * 0.37 + (if inst:IsA("BasePart") then inst.Position.Z * 0.013 else 0)) % 1
	flashers[inst] = { Seed = h * 10, Period = 2.6 + 1.6 * h }
end

local function hazardStep(dt: number)
	hazAcc += dt
	if hazAcc < SPIN_TICK then
		return
	end
	hazAcc = 0
	local cam = workspace.CurrentCamera
	if not cam then
		return
	end
	local eye, now = cam.CFrame.Position, os.clock()
	for inst, f in flashers do
		local part = if inst:IsA("BasePart") then inst else inst.Parent
		if not (part and part:IsA("BasePart")) or (part.Position - eye).Magnitude > SPIN_RANGE then
			continue
		end
		if inst:IsA("PointLight") then -- HazardPulse
			inst.Brightness = 1.2 + 1.8 * (0.5 + 0.5 * math.sin(now * 3.2 + f.Seed))
		else -- StormFlash bolt
			local t = (now + f.Seed) % f.Period
			local on = (t < 0.08 or (t > 0.15 and t < 0.24)) and part.LocalTransparencyModifier < 1
			part.Transparency = if on then 0 else 1
			local l = part:FindFirstChildOfClass("PointLight")
			if l then
				l.Enabled = on
			end
		end
	end
end

local function startHazards(perf: any)
	local CollectionService = game:GetService("CollectionService")
	for _, tag in { "StormFlash", "HazardPulse" } do
		for _, p in CollectionService:GetTagged(tag) do
			addFlash(p)
		end
		CollectionService:GetInstanceAddedSignal(tag):Connect(addFlash)
		CollectionService:GetInstanceRemovedSignal(tag):Connect(function(p: Instance)
			flashers[p] = nil
		end)
	end
	RunService.Heartbeat:Connect(perf.Wrap("Hazards", hazardStep))
end

-- module -------------------------------------------------------------------------------------------------------------

function M.Init(c: any)
	State = c.State
	FXKit.SetState(State) -- FXKit.calm / kick / pulse read the settings from here on
	local f = workspace:FindFirstChild("ClientCorridorVFX")
	if f and f:IsA("Folder") then
		folder = f
	else
		local nf = Instance.new("Folder")
		nf.Name = "ClientCorridorVFX"
		nf.Parent = workspace
		folder = nf
	end
	hubLighting = LightingFx.Capture()

	-- speed lines: 4 point emitters around the view edge, streaks stretched along their velocity
	-- Day 8: vfx_speedline (a thin line with a bright head inside a square sprite, so no Squash) instead of the
	-- squashed fire spark; sizes vary per line
	local lineTex = T.line
	local holder = holderPart("SpeedLines")
	speedHolder = holder
	-- Day 12 (V3): 8 points on a ring of radius 15 round the view (half the rate each), so lines close in from every side
	for i = 0, 7 do
		local ang = math.rad(22.5 + 45 * i)
		local a = Instance.new("Attachment")
		a.Position = Vector3.new(15 * math.cos(ang), 11 * math.sin(ang), 0)
		a.Parent = holder
		table.insert(speedEmitters, emitter(a, {
			Texture = lineTex or SPARK,
			Color = ColorSequence.new(Color3.fromRGB(235, 248, 255)),
			LightEmission = 1,
			Size = if lineTex then FXKit.seq({ 2.4, 1.4 }, 0.35) else seq(0.18, 0.05),
			Transparency = if lineTex then FXKit.seqT({ 0, 1, 0.15, 0.3, 1, 1 }) else seq(0.25, 1),
			Squash = NumberSequence.new(if lineTex then 0 else 3),
			Rotation = NumberRange.new(-90), -- VelocityParallel lays a picture's width along the path; the line stands upright, its head at the top
			Orientation = Enum.ParticleOrientation.VelocityParallel,
			Lifetime = NumberRange.new(0.25, 0.4),
			Speed = NumberRange.new(60, 90),
			SpreadAngle = Vector2.new(14, 14),
			EmissionDirection = Enum.NormalId.Back,
		}))
	end

	-- wind ribbons: long faint streaks sweeping past the flyer, from 60 s/s up to the 250 cap
	-- Day 8: vfx_wisp (a soft S-curved core) reads as a ribbon of air instead of a stretched dot
	local wisp = T.wisp
	for _, off in { Vector3.new(10, -4, 0), Vector3.new(-10, 5, 0), Vector3.new(0, 11, 0) } do
		local a = Instance.new("Attachment")
		a.Position = off
		a.Parent = holder
		table.insert(ribbonEmitters, emitter(a, {
			Texture = wisp or SPARK,
			Color = ColorSequence.new(Color3.fromRGB(255, 255, 255), Color3.fromRGB(200, 235, 255)),
			LightEmission = 0.6,
			Size = if wisp then FXKit.seq({ 3.2, 2.2 }, 0.3) else seq(0.45, 0.2),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, if wisp then 0.62 else 0.55), NumberSequenceKeypoint.new(1, 1) }),
			Squash = NumberSequence.new(if wisp then 1.5 else 9),
			Rotation = NumberRange.new(90),
			Orientation = Enum.ParticleOrientation.VelocityParallel,
			Lifetime = NumberRange.new(0.35, 0.55),
			Speed = NumberRange.new(110, 150),
			SpreadAngle = Vector2.new(22, 22),
			EmissionDirection = Enum.NormalId.Back,
		}))
	end

	-- Day 8: air specks, tiny hot dots whipping past close to the lens once the run is past ~150 s/s
	if T.ember then
		for _, off in { Vector3.new(12, -6, 8), Vector3.new(-12, 7, 8), Vector3.new(4, -10, 8) } do
			local a = Instance.new("Attachment")
			a.Position = off
			a.Parent = holder
			table.insert(airEmitters, FXKit.emitter(a, {
				tex = T.ember,
				life = NumberRange.new(0.18, 0.3),
				size = FXKit.seq({ 0.22, 0.12 }, 0.4),
				alpha = FXKit.seqT({ 0, 1, 0.2, 0.35, 1, 1 }),
				color = ColorSequence.new(Color3.fromRGB(240, 250, 255)),
				speed = NumberRange.new(170, 230),
				spread = Vector2.new(30, 30),
				dir = Enum.NormalId.Back,
				orient = Enum.ParticleOrientation.VelocityParallel,
				squash = NumberSequence.new(2),
				rot = NumberRange.new(90),
				light = 1,
			}))
		end
	end

	-- zone ambience: a world-aligned 120 x 70 x 120 box 50 studs ahead of the camera (particles stay in world space, so
	-- flying through them gives the parallax); one far holder for shooting stars and sheet lightning
	-- Day 8: a deep 360 x 140 x 360 box 230 studs ahead carries big, sparse, faint sprites (haze, far petals, nebula
	-- banks): with the near box that gives three depths of parallax at flight speed
	local box = holderPart("Ambience")
	box.Size = Vector3.new(120, 70, 120)
	ambHolder = box
	local far = holderPart("AmbienceFar")
	farHolder = far
	local deepBox = holderPart("AmbienceDeep")
	deepBox.Size = Vector3.new(360, 140, 360)
	deepHolder = deepBox
	-- Day 18: the sections whose Day 18 look can be built (every texture it needs is uploaded). The looks are built
	-- after the older rows (day18Looks below), and `amb` drops the older rows of those sections: a section shows its
	-- Day 18 look or, while an id is nil, exactly what it showed before
	local d18: { [number]: boolean } = {
		[4] = (T.cubeglow and T.trail and T.twinkle) ~= nil,
		[5] = (T.cubes and T.grains and T.twinkle) ~= nil,
		[6] = (T.star4 and T.nebula) ~= nil,
		[7] = (T.cubeglow and T.cubes and T.beamSoft) ~= nil,
		[8] = (T.cubes and T.twinkle) ~= nil,
		[9] = (T.cubestreak and T.twinkle) ~= nil,
		[10] = (T.cubes and T.cubestreak and T.trail and T.twinkle) ~= nil,
		[11] = (T.cubefeather and T.beamSoft and T.twinkle) ~= nil,
		[12] = (T.vortex and T.grains and T.twinkle) ~= nil,
		[13] = (T.grains and T.gear and T.twinkle) ~= nil,
		[14] = (T.ember and T.petalFb and T.dust) ~= nil,
		[15] = (T.bubble and T.twinkle) ~= nil,
		[16] = (T.shard and T.trail and T.twinkle) ~= nil,
	}
	local d18On = false -- true while day18Looks itself builds
	local function amb(zoneId: number, motion: boolean, rate: number, props: { [string]: any }, host: BasePart?, rr: number?, pre: number?)
		if d18[zoneId] and not d18On then
			return
		end
		props.Shape = Enum.ParticleEmitterShape.Box
		props.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
		ambFx[zoneId] = ambFx[zoneId] or {}
		-- ReducedMotion: motion layers off; the Day 8 textured layers pass a lower rate (fewer particles), the Day 3
		-- motes keep theirs
		local still = if rr then rr elseif motion then 0 else rate
		table.insert(ambFx[zoneId], { e = emitter(host or box, props), rate = rate, motion = motion, rr = still, pre = pre })
	end
	local TW = T.twinkle
	-- Day 8: four-point vfx_twinkle_fb sparkles that bloom and fade on their own loop, sizes varied
	local function twinkles(zoneId: number, rate: number, c: ColorSequence, size: number, fall: number)
		amb(zoneId, false, rate, {
			Texture = TW,
			FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
			FlipbookMode = Enum.ParticleFlipbookMode.Loop,
			FlipbookFramerate = NumberRange.new(10, 18),
			FlipbookStartRandom = true,
			Color = c,
			LightEmission = 1,
			Size = FXKit.seq({ 0, size, size * 0.8, 0 }, 0.4),
			Transparency = FXKit.fade(0.05, 0.15, 0.75),
			Lifetime = NumberRange.new(2.2, 3.6),
			Speed = NumberRange.new(0.4, 1.6),
			SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, -fall, 0),
			Drag = 0.3,
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-30, 30),
		}, nil, rate * 0.6)
	end
	-- Day 8: the deep layer (big, faint, slow-turning sprites far ahead). At flight speed the camera runs through them
	-- within a second or two, so they stay <= 40 studs and >= 0.8 transparent: a passing haze, not a full-screen wall
	-- of overdraw on mobile
	local function deep(zoneId: number, rate: number, tx: string, c: ColorSequence, s0: number, s1: number, alpha: number, spin: number, fall: number, light: number?)
		amb(zoneId, false, rate, {
			Texture = tx,
			Color = c,
			LightEmission = light or 0.5,
			LightInfluence = 0,
			Size = FXKit.seq({ s0, s1 }, 0.3),
			Transparency = FXKit.fade(alpha, 0.3, 0.7),
			Lifetime = NumberRange.new(4, 6),
			Speed = NumberRange.new(0.5, 2),
			SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, -fall, 0),
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-spin, spin),
		}, deepBox, rate * 0.5)
	end
	local function motes(zoneId: number, rate: number, c1: Color3, c2: Color3, size: number, fall: number)
		amb(zoneId, false, rate, {
			Texture = SPARKLE,
			Color = ColorSequence.new(c1, c2),
			LightEmission = 1,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.3, size), NumberSequenceKeypoint.new(1, 0) }),
			Transparency = seq(0.1, 0.6),
			Lifetime = NumberRange.new(2.5, 4),
			Speed = NumberRange.new(0.5, 2),
			SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, -fall, 0),
			RotSpeed = NumberRange.new(-90, 90),
			Rotation = NumberRange.new(0, 360),
		})
	end
	local function streaks(zoneId: number, rate: number, c1: Color3, c2: Color3, size: number, squash: number, speed: number, alpha: number, accel: Vector3)
		amb(zoneId, true, rate, {
			Texture = SPARK,
			Color = ColorSequence.new(c1, c2),
			LightEmission = 1,
			Size = seq(size, size * 0.6),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.25, alpha), NumberSequenceKeypoint.new(1, 1) }),
			Squash = NumberSequence.new(squash),
			Rotation = NumberRange.new(90),
			Orientation = Enum.ParticleOrientation.VelocityParallel,
			Lifetime = NumberRange.new(1.2, 2),
			Speed = NumberRange.new(speed * 0.8, speed),
			SpreadAngle = Vector2.new(10, 10),
			EmissionDirection = Enum.NormalId.Bottom,
			Acceleration = accel,
		})
	end
	local function mist(zoneId: number, rate: number, c: Color3, size: number, alpha: number)
		amb(zoneId, false, rate, {
			Texture = SMOKE,
			Color = ColorSequence.new(c),
			LightEmission = 0.3,
			Size = seq(size, size * 1.6),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, alpha), NumberSequenceKeypoint.new(1, 1) }),
			Lifetime = NumberRange.new(3, 4.5),
			Speed = NumberRange.new(1, 3),
			SpreadAngle = Vector2.new(180, 180),
			RotSpeed = NumberRange.new(-15, 15),
		})
	end
	local RGB = Color3.fromRGB
	-- Z1 Breeze Valley: warm drifting petals and golden sun-dust
	if T.petal then -- Day 8: tumbling vfx_petal blossoms on a light breeze, sizes varied, lit by the sun
		amb(1, false, 14, {
			Texture = T.petal,
			Color = ColorSequence.new(RGB(255, 190, 220), RGB(255, 228, 238)),
			LightEmission = 0.3,
			LightInfluence = 0.4,
			Size = FXKit.seq({ 0.95, 0.95 }, 0.35),
			Transparency = FXKit.fade(0.05, 0.12, 0.8),
			Lifetime = NumberRange.new(3.5, 5),
			Speed = NumberRange.new(0.5, 2),
			SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(1.2, -1.2, 0),
			Drag = 0.4,
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-140, 140),
		}, nil, 9)
		deep(1, 4, T.petal, ColorSequence.new(RGB(255, 200, 228)), 2.6, 2.6, 0.25, 90, 1.2, 0.3) -- far petals
	else
		motes(1, 18, RGB(255, 185, 215), RGB(255, 235, 200), 0.6, 1.2)
	end
	if TW then
		twinkles(1, 24, ColorSequence.new(RGB(255, 225, 120), RGB(255, 245, 190)), 0.5, 0)
	else
		motes(1, 30, RGB(255, 225, 120), RGB(255, 245, 190), 0.25, 0)
	end
	if T.dust then -- Day 8: warm pollen haze far ahead
		deep(1, 2, T.dust, ColorSequence.new(RGB(255, 240, 212)), 22, 34, 0.88, 8, 0)
	end
	-- Z2 Rainbow Cloudlands: pastel prism sparkles and soft mist puffs
	if TW then
		twinkles(2, 30, FXKit.cs(RGB(255, 170, 225), RGB(200, 170, 255), RGB(150, 220, 255)), 0.75, 0)
	else
		motes(2, 34, RGB(255, 170, 225), RGB(150, 220, 255), 0.45, 0)
	end
	if T.dust then -- Day 8: noisy-edged vfx_dust puffs near, pastel cloud banks far
		amb(2, false, 3, {
			Texture = T.dust,
			Color = ColorSequence.new(RGB(255, 238, 250), RGB(236, 244, 255)),
			LightEmission = 0.3,
			Size = FXKit.seq({ 14, 22 }, 0.3),
			Transparency = FXKit.fade(0.8, 0.4, 0.6),
			Lifetime = NumberRange.new(3, 4.5),
			Speed = NumberRange.new(1, 3),
			SpreadAngle = Vector2.new(180, 180),
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-15, 15),
		}, nil, 2)
		deep(2, 3, T.dust, FXKit.cs(RGB(255, 225, 245), RGB(225, 235, 255)), 26, 38, 0.85, 6, 0, 0.35)
	else
		mist(2, 3, RGB(255, 235, 250), 14, 0.82)
	end
	-- Day 8: a faint rainbow arc far off to the right, riding with the far holder like a sky feature (Z2 only; the
	-- control points sit straight up off both ends: attachment X axis turned to world up)
	local bow = FXKit.tex("vfx_rainbow_long")
	if bow then
		local a0 = Instance.new("Attachment")
		a0.CFrame = CFrame.new(-260, -60, 0) * CFrame.Angles(0, 0, math.rad(90))
		a0.Parent = far
		local a1 = Instance.new("Attachment")
		a1.CFrame = CFrame.new(260, -60, 0) * CFrame.Angles(0, 0, math.rad(90))
		a1.Parent = far
		local b = Instance.new("Beam")
		b.Name = "RainbowArc"
		b.Attachment0, b.Attachment1 = a0, a1
		b.Texture = bow
		b.TextureMode = Enum.TextureMode.Stretch
		b.TextureLength = 1
		b.TextureSpeed = 0.04
		b.Color = ColorSequence.new(Color3.new(1, 1, 1))
		b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.62), NumberSequenceKeypoint.new(0.8, 0.62), NumberSequenceKeypoint.new(1, 1) })
		b.LightEmission = 0.5
		b.LightInfluence = 0
		b.Width0, b.Width1 = 26, 26
		b.CurveSize0, b.CurveSize1 = 230, -230 -- Beam bends to A0 + Axis0 * C0 and A1 - Axis1 * C1: both up
		b.Segments = 30
		b.FaceCamera = true
		b.Enabled = false
		b.Parent = far
		ambBeams[2] = { b }
	end
	-- Z3 Thunder Spire: diagonal rain (sheet lightning: ambienceEvent)
	if T.rain then -- Day 8: vfx_raindrop streaks (a 1:4 sprite on a square quad: Squash narrows it back)
		amb(3, true, 90, {
			Texture = T.rain,
			Color = ColorSequence.new(RGB(190, 215, 255), RGB(230, 240, 255)),
			LightEmission = 0.7,
			Size = FXKit.seq({ 1.4, 1.2 }, 0.3),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.25, 0.4), NumberSequenceKeypoint.new(1, 1) }),
			Squash = NumberSequence.new(1.6),
			Orientation = Enum.ParticleOrientation.VelocityParallel,
			Rotation = NumberRange.new(90), -- upright too, but the drop's head is at the bottom
			Lifetime = NumberRange.new(1.2, 2),
			Speed = NumberRange.new(72, 90),
			SpreadAngle = Vector2.new(10, 10),
			EmissionDirection = Enum.NormalId.Bottom,
			Acceleration = Vector3.new(35, 0, 15),
		})
	else
		streaks(3, 90, RGB(190, 215, 255), RGB(230, 240, 255), 0.12, 7, 90, 0.45, Vector3.new(35, 0, 15))
	end
	motes(3, 8, RGB(120, 230, 255), RGB(200, 245, 255), 0.25, 0)
	if T.lightning then -- Day 8: stray electric crackles in the air (a flickering flipbook: off under ReducedMotion)
		amb(3, true, 3, {
			Texture = T.lightning,
			FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
			FlipbookMode = Enum.ParticleFlipbookMode.Random,
			FlipbookFramerate = NumberRange.new(20, 30),
			Color = ColorSequence.new(RGB(170, 240, 255)),
			LightEmission = 1,
			Size = FXKit.seq({ 1.6, 1.2 }, 0.4),
			Transparency = FXKit.seqT({ 0, 0.2, 0.6, 0.3, 1, 1 }),
			Lifetime = NumberRange.new(0.2, 0.35),
			Rotation = NumberRange.new(0, 360),
		})
	end
	if T.dust then -- Day 8: slate storm-cloud banks far ahead
		deep(3, 3, T.dust, FXKit.cs(RGB(120, 118, 160), RGB(84, 86, 130)), 30, 40, 0.84, 5, 0, 0.15)
	end
	if T.lightning then -- Day 8: sheet lightning as big flipbook bolts in the far cloud bank (ambienceEvent emits)
		sheetEmitter = FXKit.emitter(far, {
			tex = T.lightning,
			book = "random",
			fps = NumberRange.new(24, 30),
			life = NumberRange.new(0.2, 0.3),
			size = FXKit.seq({ 64, 76 }, 0.3), -- with the envelope, under the 100 cap
			alpha = FXKit.seqT({ 0, 0.1, 0.5, 0.35, 1, 1 }),
			color = ColorSequence.new(RGB(200, 228, 255)),
			speed = NumberRange.new(0),
			rot = NumberRange.new(-25, 25),
			shape = Enum.ParticleEmitterShape.Box,
			name = "SheetLightning",
		})
		far.Size = Vector3.new(160, 60, 60) -- bolts (and shooting stars) start anywhere across the far bank
	end
	-- Z4 Starlight Orbit: drifting orbital stardust and cyan / blue aurora ribbons
	if TW then
		twinkles(4, 30, FXKit.cs(RGB(235, 245, 255), RGB(140, 230, 255)), 0.45, 0)
	else
		motes(4, 36, RGB(235, 245, 255), RGB(140, 230, 255), 0.22, 0)
	end
	amb(4, true, 2, {
		Texture = T.wisp or SMOKE, -- Day 8: the soft S-curved wisp reads as an aurora ribbon
		Color = ColorSequence.new(RGB(90, 240, 255), RGB(90, 130, 255)),
		LightEmission = 1,
		Size = if T.wisp then FXKit.seq({ 12, 18 }, 0.25) else seq(9, 14),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 0.78), NumberSequenceKeypoint.new(1, 1) }),
		Squash = NumberSequence.new(if T.wisp then 1.5 else 5),
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		Lifetime = NumberRange.new(3.5, 5),
		Speed = NumberRange.new(5, 8),
		SpreadAngle = Vector2.new(30, 30),
		EmissionDirection = Enum.NormalId.Right,
	})
	if T.nebula then -- Day 8: blue-cyan nebula banks far ahead
		deep(4, 2, T.nebula, FXKit.cs(RGB(110, 190, 255), RGB(90, 120, 255)), 30, 40, 0.88, 4, 0, 0.6)
	end
	-- Z5 Lunar Crater: cold ice-crystal dust (shooting stars: ambienceEvent)
	if T.snow then -- Day 8: slowly turning vfx_snowflake crystals and a few bright glints
		amb(5, false, 24, {
			Texture = T.snow,
			Color = ColorSequence.new(RGB(205, 232, 255), RGB(245, 250, 255)),
			LightEmission = 0.8,
			Size = FXKit.seq({ 0, 0.7, 0.6, 0 }, 0.4),
			Transparency = FXKit.fade(0.1, 0.15, 0.75),
			Lifetime = NumberRange.new(2.8, 4.2),
			Speed = NumberRange.new(0.4, 1.4),
			SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, -0.6, 0),
			Drag = 0.3,
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-60, 60),
		}, nil, 14)
		if TW then
			twinkles(5, 8, ColorSequence.new(RGB(230, 245, 255)), 0.55, 0)
		end
	else
		motes(5, 34, RGB(200, 230, 255), RGB(245, 250, 255), 0.3, 0.6)
	end
	if T.dust then -- Day 8: pale lunar haze far ahead
		deep(5, 2, T.dust, ColorSequence.new(RGB(214, 224, 255)), 28, 38, 0.9, 4, 0, 0.3)
	end
	-- Z6 Zodiac Nebula: glowing violet / gold nebula motes and shimmering cosmic rays
	if TW then
		twinkles(6, 24, FXKit.cs(RGB(200, 120, 255), RGB(255, 215, 120)), 0.6, 0)
	else
		motes(6, 30, RGB(200, 120, 255), RGB(255, 215, 120), 0.4, 0)
	end
	if T.nebula then -- Day 8: nebula puffs drifting near, big violet / magenta / teal banks far
		amb(6, false, 3, {
			Texture = T.nebula,
			Color = FXKit.cs(RGB(190, 120, 255), RGB(255, 120, 210)),
			LightEmission = 0.8,
			Size = FXKit.seq({ 10, 16 }, 0.3),
			Transparency = FXKit.fade(0.8, 0.3, 0.7),
			Lifetime = NumberRange.new(3.5, 5),
			Speed = NumberRange.new(0.5, 1.5),
			SpreadAngle = Vector2.new(180, 180),
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-10, 10),
		}, nil, 2)
		deep(6, 3, T.nebula, FXKit.cs(RGB(170, 100, 255), RGB(255, 110, 200), RGB(90, 220, 230)), 32, 40, 0.88, 4, 0, 0.7)
	end
	if T.wisp then -- Day 8: the cosmic rays as long soft wisps instead of squashed sparks
		amb(6, true, 4, {
			Texture = T.wisp,
			Color = ColorSequence.new(RGB(220, 160, 255), RGB(255, 220, 140)),
			LightEmission = 1,
			Size = FXKit.seq({ 4, 2.6 }, 0.3),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.25, 0.7), NumberSequenceKeypoint.new(1, 1) }),
			Squash = NumberSequence.new(2),
			Orientation = Enum.ParticleOrientation.VelocityParallel,
			Rotation = NumberRange.new(90),
			Lifetime = NumberRange.new(1.2, 2),
			Speed = NumberRange.new(9.6, 12),
			SpreadAngle = Vector2.new(10, 10),
			EmissionDirection = Enum.NormalId.Bottom,
		})
	else
		streaks(6, 4, RGB(220, 160, 255), RGB(255, 220, 140), 0.6, 14, 12, 0.7, Vector3.zero)
	end
	-- Day 16, Z7 Mars Magma Core: embers rising out of the lava and a red heat haze far ahead
	if T.flame then
		amb(7, false, 14, {
			Texture = T.flame,
			Color = FXKit.cs(RGB(255, 225, 120), RGB(255, 110, 30)),
			LightEmission = 1,
			Size = FXKit.seq({ 0, 0.7, 0.3 }, 0.3),
			Transparency = FXKit.fade(0.1, 0.2, 0.8),
			Lifetime = NumberRange.new(1.6, 2.6),
			Speed = NumberRange.new(0.6, 2),
			SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, 3, 0),
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-90, 90),
		}, nil, 10)
	else
		motes(7, 30, RGB(255, 150, 50), RGB(255, 230, 120), 0.35, -0.8)
	end
	if T.dust then
		deep(7, 2, T.dust, ColorSequence.new(RGB(255, 120, 70)), 28, 38, 0.88, 4, 0, 0.5)
	end
	-- Z8 Saturnian Ice Rings: ice crystals and gold glints off the ring
	if T.snow then
		amb(8, false, 22, {
			Texture = T.snow,
			Color = ColorSequence.new(RGB(170, 230, 255), RGB(240, 250, 255)),
			LightEmission = 0.9,
			Size = FXKit.seq({ 0, 0.8, 0.6, 0 }, 0.4),
			Transparency = FXKit.fade(0.1, 0.15, 0.75),
			Lifetime = NumberRange.new(2.8, 4.2),
			Speed = NumberRange.new(0.4, 1.4),
			SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, -0.5, 0),
			Drag = 0.3,
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-60, 60),
		}, nil, 14)
	else
		motes(8, 32, RGB(170, 230, 255), RGB(245, 250, 255), 0.3, 0.6)
	end
	if TW then
		twinkles(8, 10, FXKit.cs(RGB(255, 215, 120), RGB(200, 240, 255)), 0.55, 0)
	end
	-- Z9 Cyber Mothership: neon data motes and green beam streaks
	if TW then
		twinkles(9, 20, FXKit.cs(RGB(110, 255, 170), RGB(180, 120, 255)), 0.55, 0)
	else
		motes(9, 30, RGB(110, 255, 170), RGB(180, 120, 255), 0.35, 0)
	end
	streaks(9, 5, RGB(110, 255, 170), RGB(170, 110, 255), 0.5, 14, 12, 0.7, Vector3.zero)
	-- Day 17, Z10 Event Horizon: light pulled sideways toward the black hole, violet twinkles, an amber haze far ahead
	streaks(10, 40, RGB(255, 220, 140), RGB(255, 150, 60), 0.14, 7, 70, 0.5, Vector3.new(40, 12, 0))
	if TW then
		twinkles(10, 14, FXKit.cs(RGB(170, 120, 255), RGB(255, 255, 255)), 0.4, 0)
	else
		motes(10, 14, RGB(170, 120, 255), RGB(255, 255, 255), 0.25, 0)
	end
	if T.dust then
		deep(10, 3, T.dust, FXKit.cs(RGB(255, 170, 70), RGB(150, 90, 255)), 28, 40, 0.86, 6, 0)
	end
	-- Z11 Mount Olympus: laurel leaves drifting, gold sparkles, a warm haze
	if T.petal then
		amb(11, false, 10, {
			Texture = T.petal,
			Color = ColorSequence.new(RGB(190, 215, 110), RGB(255, 226, 130)),
			LightEmission = 0.3,
			LightInfluence = 0.4,
			Size = FXKit.seq({ 0.95, 0.95 }, 0.35),
			Transparency = FXKit.fade(0.05, 0.12, 0.8),
			Lifetime = NumberRange.new(3.5, 5),
			Speed = NumberRange.new(0.5, 2),
			SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(1.2, -1.2, 0),
			Drag = 0.4,
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-140, 140),
		}, nil, 9)
	end
	if TW then
		twinkles(11, 16, ColorSequence.new(RGB(255, 214, 90), RGB(255, 246, 200)), 0.5, 0)
	else
		motes(11, 16, RGB(255, 214, 90), RGB(255, 246, 200), 0.3, 0)
	end
	if T.dust then
		deep(11, 2, T.dust, ColorSequence.new(RGB(255, 236, 200)), 22, 34, 0.88, 8, 0)
	end
	-- Z12 Astral Pantheon: white to rose to aqua sparkles and motes, a teal haze
	if TW then
		twinkles(12, 26, FXKit.cs(RGB(255, 255, 255), RGB(255, 190, 170), RGB(150, 240, 235)), 0.5, 0)
	end
	motes(12, 10, RGB(255, 220, 200), RGB(150, 240, 235), 0.2, 0)
	if T.dust then
		deep(12, 2, T.dust, ColorSequence.new(RGB(40, 150, 160)), 30, 40, 0.88, 4, 0)
	end
	-- Day 18: the plain rows of sections 13-16, shown only while a texture of the section's Day 18 look (day18Looks
	-- below) is missing. The rates are trimmed from the design's seeds (26, 12 / 18, 16 / 20, 30 / 2 / 12) so that no
	-- new section has more particles alive than the median of sections 7-12 (102)
	-- Z13 Chrono Sanctum: gold sand rising, a few small turning brass gears, a warm sand haze far ahead
	motes(13, 24, RGB(255, 214, 140), RGB(255, 240, 200), 0.22, -0.6)
	if T.gear then
		amb(13, false, 2, {
			Texture = T.gear,
			Color = ColorSequence.new(RGB(214, 160, 80), RGB(255, 206, 120)),
			LightEmission = 0.3,
			Size = FXKit.seq({ 2.5, 2.5 }, 0.2),
			Transparency = FXKit.fade(0.2, 0.2, 0.75),
			Lifetime = NumberRange.new(3.5, 5),
			Speed = NumberRange.new(0.4, 1.2),
			SpreadAngle = Vector2.new(180, 180),
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-40, 40),
		}, nil, 1)
	else
		motes(13, 2, RGB(214, 160, 80), RGB(255, 206, 120), 0.6, 0)
	end
	if T.dust then
		deep(13, 3, T.dust, ColorSequence.new(RGB(255, 210, 150)), 26, 38, 0.86, 6, 0)
	end
	-- Z14 World Tree: glowing leaves drifting down, fireflies, a green canopy haze
	if T.petal then
		amb(14, false, 10, {
			Texture = T.petal,
			Color = ColorSequence.new(RGB(170, 255, 120), RGB(255, 226, 130)),
			LightEmission = 0.7,
			LightInfluence = 0.4,
			Size = FXKit.seq({ 0.95, 0.95 }, 0.35),
			Transparency = FXKit.fade(0.05, 0.12, 0.8),
			Lifetime = NumberRange.new(3.5, 5),
			Speed = NumberRange.new(0.5, 2),
			SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(1.2, -1.2, 0),
			Drag = 0.4,
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-140, 140),
		}, nil, 7)
	end
	if TW then
		twinkles(14, 15, ColorSequence.new(RGB(200, 255, 120), RGB(255, 240, 150)), 0.45, 0)
	else
		motes(14, 15, RGB(200, 255, 120), RGB(255, 240, 150), 0.3, 0)
	end
	if T.dust then
		deep(14, 3, T.dust, ColorSequence.new(RGB(60, 180, 120)), 26, 38, 0.86, 5, 0)
	end
	-- Z15 Starsea Lagoon: bubbles rising, a white to aqua shimmer, a sea-foam haze
	if T.bubble then
		amb(15, false, 12, {
			Texture = T.bubble,
			Color = ColorSequence.new(RGB(235, 255, 252), RGB(150, 240, 232)),
			LightEmission = 0.6,
			Size = FXKit.seq({ 0.85, 0.85 }, 0.4),
			Transparency = FXKit.fade(0.15, 0.15, 0.75),
			Lifetime = NumberRange.new(2.6, 4),
			Speed = NumberRange.new(0.4, 1.4),
			SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, 2, 0),
			Drag = 0.3,
		}, nil, 8)
	else
		motes(15, 12, RGB(235, 255, 252), RGB(150, 240, 232), 0.3, -2)
	end
	if TW then
		twinkles(15, 16, ColorSequence.new(RGB(255, 255, 255), RGB(150, 240, 232)), 0.5, 0)
	end
	if T.dust then
		deep(15, 3, T.dust, ColorSequence.new(RGB(210, 255, 245)), 26, 38, 0.88, 5, 0)
	end
	-- Z16 First Light: pastel spectrum twinkles, white-gold ribbons of light (the Z4 aurora layer), gold-white motes rising,
	-- a pearl haze
	if TW then
		twinkles(16, 22, FXKit.cs(RGB(255, 190, 200), RGB(255, 236, 170), RGB(190, 255, 210), RGB(180, 225, 255), RGB(220, 195, 255)), 0.6, 0)
	end
	amb(16, true, 1.5, {
		Texture = T.wisp or SMOKE,
		Color = ColorSequence.new(RGB(255, 255, 250), RGB(255, 226, 150)),
		LightEmission = 1,
		Size = if T.wisp then FXKit.seq({ 12, 18 }, 0.25) else seq(9, 14),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 0.78), NumberSequenceKeypoint.new(1, 1) }),
		Squash = NumberSequence.new(if T.wisp then 1.5 else 5),
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		Lifetime = NumberRange.new(3.5, 5),
		Speed = NumberRange.new(5, 8),
		SpreadAngle = Vector2.new(30, 30),
		EmissionDirection = Enum.NormalId.Right,
	})
	motes(16, 6, RGB(255, 236, 170), RGB(255, 255, 250), 0.2, -0.4)
	if T.dust then
		deep(16, 2, T.dust, ColorSequence.new(RGB(255, 248, 236)), 24, 36, 0.9, 5, 0)
	end
	-- Day 8: the shooting star is a vfx_speedline (bright head, tapering tail: a square sprite, so no Squash)
	-- 2026-12-26: 9 studs long at 320 studs it was 16 pixels, and behind the valley wall: a row of blocks 60 long now (section 5 below)
	local comet = T.cubestreak
	starEmitter = emitter(far, {
		Texture = comet or lineTex or SPARK,
		Color = ColorSequence.new(RGB(255, 255, 255), RGB(150, 230, 255)),
		LightEmission = 1,
		Size = if comet then seq(60, 30) elseif lineTex then seq(9, 4) else seq(1.4, 0.4),
		Transparency = seq(0, 1),
		LockedToPart = comet ~= nil,
		Squash = NumberSequence.new(if comet or lineTex then 0 else 22),
		Rotation = NumberRange.new(-90),
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		Lifetime = NumberRange.new(0.7, 0.9),
		Speed = NumberRange.new(240, 300),
		SpreadAngle = Vector2.new(12, 12),
		EmissionDirection = Enum.NormalId.Left,
		Acceleration = Vector3.new(0, -140, 0),
	})
	local okIds, ids = pcall(function()
		return require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UIAssetIds")) :: any
	end)
	if okIds and ids.vfx_glow then
		local bb = Instance.new("BillboardGui")
		bb.Name, bb.Size, bb.LightInfluence, bb.MaxDistance = "SheetLightning", UDim2.fromScale(260, 140), 0, 2000
		local img = Instance.new("ImageLabel")
		img.Size, img.BackgroundTransparency, img.Image = UDim2.fromScale(1, 1), 1, ids.vfx_glow
		img.ImageColor3, img.ImageTransparency = Color3.fromRGB(200, 225, 255), 1
		img.Parent = bb
		bb.Parent = far
		flashImg = img
	end

	-- Sections 4-16: one signature effect no other section has, its own motion, quiet support layers. How they are built:
	--   slabs     six invisible parts welded to the near box, in the corridor's own frame: above, below, left and right
	--             of the flight lane and two far ones. The welds carry them, so there is no extra CFrame write a frame.
	--             Nothing is emitted in the lane itself (36 studs either side of the flyer's line, about 30 above and
	--             below), so rings, pickups, storm clouds and the flyer stay clear.
	--   lane()    one layer on some slabs, LockedToPart: the particles ride with the camera and drift toward it, so a
	--             petal's tumble or a bubble's wobble reads the same at 60 and at 650 studs a second, and none are
	--             left behind out of sight (the older world-space rows were passed within 0.2 s at tier 12 speed).
	--             That is why every section runs on fewer particles alive than its older rows.
	--   skyBeam() a riding Beam between two points given in corridor terms (caustics, spectrum rays): no particles, the texture scroll is the motion.
	-- A look is built only when d18[zone] is true; otherwise the section's older rows above ran untouched. Layers marked
	-- motion are off under ReducedMotion, the others run at about half, nothing is emitted at once and the beams stop.
	local function day18Looks()
		d18On = true
		local RT, UPV, FWD = CorridorMath.RIGHT :: Vector3, CorridorMath.UP :: Vector3, CorridorMath.DIR :: Vector3
		local FRAME = CFrame.lookAt(Vector3.zero, FWD, UPV) -- X right, Y up, -Z ahead along the corridor
		-- x right, y up, ahead: the slab's centre from the box centre (the box sits 50 studs ahead of the camera, on
		-- the flyer's line). Faces: Back = toward the camera, Top = corridor up, Right = corridor right
		local function slab(name: string, x: number, y: number, ahead: number, size: Vector3): BasePart
			local p = holderPart(name)
			p.Size = size
			p.CFrame = box.CFrame * FRAME * CFrame.new(x, y, -ahead)
			local w = Instance.new("WeldConstraint")
			w.Part0, w.Part1 = box, p
			w.Parent = p
			p.Anchored = false -- from here the weld carries it whenever step() moves the box
			return p
		end
		-- the near four reach from 28 to 118 studs from the camera: closer than that they are off the screen's edge
		local sT = slab("AmbienceT", 0, 45, 23, Vector3.new(208, 30, 90))
		local sB = slab("AmbienceB", 0, -47, 23, Vector3.new(208, 30, 90))
		local sL = slab("AmbienceL", -70, -1, 23, Vector3.new(68, 62, 90))
		local sR = slab("AmbienceR", 70, -1, 23, Vector3.new(68, 62, 90))
		local fL = slab("AmbienceFarL", -190, 40, 240, Vector3.new(180, 180, 200)) -- 190 to 390 studs from the camera
		local fR = slab("AmbienceFarR", 190, 40, 240, Vector3.new(180, 180, 200))
		local ALL, SIDES, UPPER, LOWER, CAPS, FAR = { sT, sB, sL, sR }, { sL, sR }, { sT, sL, sR }, { sB, sL, sR }, { sT, sB }, { fL, fR }

		-- Sizes: nothing here is closer than about 40 studs to the camera, where one stud is 13 px on a 1080p screen
		-- (7 px at the middle of a near slab), so the shaped sprites run 3 to 6 studs to be read at all.
		-- one layer: `rate` is the whole layer's, shared between the slabs by volume. calm = the share of the rate kept
		-- under ReducedMotion (motion layers: none). pre = the share of the steady population emitted at once when the
		-- section starts (setAmbience), so a layer is there from the gate on instead of fading up for two seconds
		local function lane(zoneId: number, hosts: { BasePart }, motion: boolean, rate: number, props: { [string]: any }, calm: number?, pre: number?)
			local total = 0
			for _, h in hosts do
				total += h.Size.X * h.Size.Y * h.Size.Z
			end
			props.LockedToPart = true
			if props.LightInfluence == nil then
				props.LightInfluence = 0
			end
			local life = props.Lifetime :: NumberRange
			for _, h in hosts do
				local r = rate * h.Size.X * h.Size.Y * h.Size.Z / total
				amb(zoneId, motion, r, props, h, if motion then 0 else r * (calm or 0.5), if pre then math.floor(r * (life.Min + life.Max) * 0.5 * pre + 0.5) else nil)
			end
		end

		local function at(x: number, y: number, ahead: number): Vector3
			return RT * x + UPV * y + FWD * ahead
		end
		-- a Beam from p0 to p1 (offsets from the box centre, from at()), bent by `bow`; TextureSpeed `speed` runs p0 to p1
		local function skyBeam(zoneId: number, name: string, tx: string, p0: Vector3, p1: Vector3, bow: Vector3, w0: number, w1: number, speed: number, props: { [string]: any })
			local c0, c1 = (p1 - p0) / 3 + bow, (p1 - p0) / 3 - bow -- the curve is pulled to p0 + c0 and p1 - c1
			local function point(p: Vector3, c: Vector3): Attachment
				local a = Instance.new("Attachment")
				-- a Beam bends along its attachments' X axes: look along c, then turn X onto the look direction
				a.CFrame = CFrame.lookAt(p, p + c, if math.abs(c.Unit:Dot(UPV)) > 0.9 then RT else UPV) * CFrame.Angles(0, math.rad(90), 0)
				a.Parent = box
				return a
			end
			local b = Instance.new("Beam")
			b.Name = name
			b.Attachment0, b.Attachment1 = point(p0, c0), point(p1, c1)
			b.Texture = tx
			b.TextureSpeed = speed
			b.Width0, b.Width1 = w0, w1
			b.CurveSize0, b.CurveSize1 = c0.Magnitude, c1.Magnitude
			b.LightInfluence = 0
			b.FaceCamera = true
			b.Enabled = false
			local B: any = b
			for k, v in props do
				B[k] = v
			end
			b.Parent = box
			ambBeams[zoneId] = ambBeams[zoneId] or {}
			table.insert(ambBeams[zoneId], b)
			ambBeamSpeed[b] = speed
		end

		local G4, LOOP = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.Loop
		local VPAR, WRAP = Enum.ParticleOrientation.VelocityParallel, Enum.TextureMode.Wrap
		local N = Enum.NormalId
		local NR, V2, V3 = NumberRange.new, Vector2.new, Vector3.new
		local seqK, seqT, fade, cs = FXKit.seq, FXKit.seqT, FXKit.fade, FXKit.cs

		-- the support sparkle most sections share: vfx_twinkle_fb blooming as it drifts to the camera
		local function glints(zoneId: number, hosts: { BasePart }, rate: number, c: ColorSequence, size: number, light: number, accel: Vector3?)
			lane(zoneId, hosts, false, rate, {
				Texture = TW, FlipbookLayout = G4, FlipbookMode = LOOP, FlipbookFramerate = NR(10, 16), FlipbookStartRandom = true,
				Color = c, LightEmission = light,
				Size = seqK({ 0, size, size * 0.8, 0 }, 0.4),
				Transparency = fade(0.05, 0.15, 0.75),
				Lifetime = NR(1.1, 1.7),
				Speed = NR(5, 10), SpreadAngle = V2(30, 30), EmissionDirection = N.Back,
				Acceleration = accel or Vector3.zero,
				Rotation = NR(0, 360), RotSpeed = NR(-30, 30),
			}, 0.6, 0.4)
		end
		-- the far layer most sections share: big faint puffs 190 to 390 studs out, off to both sides
		local function haze(zoneId: number, rate: number, tx: string, c: ColorSequence, light: number, alpha: number, accel: Vector3?)
			lane(zoneId, FAR, false, rate, {
				Texture = tx, Color = c, LightEmission = light,
				Size = seqK({ 30, 38 }, 0.2),
				Transparency = fade(alpha, 0.3, 0.7),
				Lifetime = NR(3.4, 4.2),
				Speed = NR(3, 7), SpreadAngle = V2(20, 20), EmissionDirection = N.Back,
				Acceleration = accel or Vector3.zero,
				Rotation = NR(0, 360), RotSpeed = NR(-6, 6),
			}, 0.5)
		end
		-- vfx_petal_fb turning over as it comes: blossom in 1, laurel in 11, glowing leaves in 14
		local function petals(zoneId: number, hosts: { BasePart }, rate: number, c: ColorSequence, light: number, size: number, speed: number, accel: Vector3, alpha: number)
			lane(zoneId, hosts, false, rate, {
				Texture = T.petalFb, FlipbookLayout = G4, FlipbookMode = LOOP, FlipbookFramerate = NR(7, 13), FlipbookStartRandom = true,
				Color = c, LightEmission = light,
				Size = seqK({ size, size }, 0.4),
				Transparency = fade(alpha, 0.1, 0.8),
				Lifetime = NR(2, 2.8),
				Speed = NR(speed * 0.8, speed * 1.2), SpreadAngle = V2(8, 8), EmissionDirection = N.Back,
				Acceleration = accel,
				Rotation = NR(0, 360), RotSpeed = NR(-50, 50),
			}, 0.4, 0.4)
		end

		-- 2026-12-26: sections 4 to 12 shared the same drifting sparkles; each now has one thing a child can name. Particles a
		-- second and alive at once stay under section 13's 41 and section 14's 69. Bigger than those of 13-16 and mostly in the near
		-- slabs: the valley walls stand 130 studs out, small or far things are lost before them or behind them
		if d18[4] then -- Starlight Orbit: satellites flying round on their orbits, a long light behind each, and small ones blinking red
			local function orbit(name: string, p0: Vector3, p1: Vector3, bow: Vector3, speed: number)
				skyBeam(4, name, T.trail, p0, p1, bow, 18, 18, -speed, { -- the bright head runs to p0
					Color = cs(RGB(255, 255, 255), RGB(120, 220, 255)), Transparency = seqT({ 0, 1, 0.12, 0.1, 0.88, 0.1, 1, 1 }), LightEmission = 1, Brightness = 2,
					TextureMode = WRAP, TextureLength = 300, Segments = 20,
				})
			end
			orbit("OrbitA", at(118, 0, 90), at(-118, 24, 130), UPV * 105, 0.55)
			orbit("OrbitB", at(-122, 44, 170), at(116, 10, 200), UPV * 95, 0.45)
			orbit("OrbitC", at(-118, -24, 120), at(118, -48, 90), UPV * -62, 0.5)
			local function satellites(host: BasePart, rate: number, away: Enum.NormalId) -- away from the lane, in straight lines
				lane(4, { host }, false, rate, {
					Texture = T.cubeglow, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2, FlipbookMode = LOOP, FlipbookFramerate = NR(0), FlipbookStartRandom = true,
					Color = ColorSequence.new({ -- a red lamp on and off three times
						ColorSequenceKeypoint.new(0, RGB(225, 240, 255)), ColorSequenceKeypoint.new(0.18, RGB(225, 240, 255)), ColorSequenceKeypoint.new(0.2, RGB(255, 60, 70)),
						ColorSequenceKeypoint.new(0.3, RGB(255, 60, 70)), ColorSequenceKeypoint.new(0.32, RGB(225, 240, 255)), ColorSequenceKeypoint.new(0.46, RGB(225, 240, 255)),
						ColorSequenceKeypoint.new(0.48, RGB(255, 60, 70)), ColorSequenceKeypoint.new(0.58, RGB(255, 60, 70)), ColorSequenceKeypoint.new(0.6, RGB(225, 240, 255)),
						ColorSequenceKeypoint.new(0.74, RGB(225, 240, 255)), ColorSequenceKeypoint.new(0.76, RGB(255, 60, 70)), ColorSequenceKeypoint.new(0.86, RGB(255, 60, 70)),
						ColorSequenceKeypoint.new(0.88, RGB(225, 240, 255)), ColorSequenceKeypoint.new(1, RGB(225, 240, 255)),
					}),
					LightEmission = 0.8,
					Size = seqK({ 19, 19 }, 0.3),
					Transparency = fade(0.02, 0.1, 0.85),
					Lifetime = NR(2.2, 3),
					Speed = NR(12, 18), SpreadAngle = V2(3, 3), EmissionDirection = away,
					Rotation = NR(-15, 15),
				}, 0.5, 0.4)
			end
			satellites(sT, 4, N.Right)
			satellites(sL, 3, N.Left)
			satellites(sR, 3, N.Right)
			glints(4, ALL, 8, cs(RGB(255, 255, 255), RGB(140, 230, 255)), 2.4, 1)
			if T.nebula then
				haze(4, 1.2, T.nebula, cs(RGB(110, 190, 255), RGB(90, 120, 255)), 0.6, 0.8)
			end
		end
		if d18[5] then -- Lunar Crater: moon rocks and dust kicked up, hanging, sinking back, as slow as on the moon (shooting stars: ambienceEvent)
			lane(5, LOWER, false, 7, {
				Texture = T.cubes, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2, FlipbookMode = LOOP, FlipbookFramerate = NR(0), FlipbookStartRandom = true,
				Color = ColorSequence.new(RGB(255, 252, 240), RGB(226, 226, 236)), LightEmission = 0.1,
				Size = seqK({ 5.5, 5.5 }, 0.45),
				Transparency = fade(0, 0.1, 0.85),
				Lifetime = NR(2.6, 3.4),
				Speed = NR(8, 12), SpreadAngle = V2(16, 16), EmissionDirection = N.Top,
				Acceleration = V3(0, -6.5, 0), -- the top of the hop at half its life
				Rotation = NR(0, 360), RotSpeed = NR(-35, 35),
			}, 0.5, 0.45)
			lane(5, LOWER, false, 10, {
				Texture = T.grains, Color = ColorSequence.new(RGB(236, 240, 255), RGB(178, 190, 224)), LightEmission = 0.3,
				Size = seqK({ 9, 14 }, 0.35),
				Transparency = fade(0.2, 0.15, 0.6),
				Lifetime = NR(2, 2.8),
				Speed = NR(6, 10), SpreadAngle = V2(20, 20), EmissionDirection = N.Top,
				Acceleration = V3(0, -6, 0),
				Rotation = NR(0, 360), RotSpeed = NR(-12, 12),
			}, 0.5, 0.4)
			glints(5, CAPS, 4, ColorSequence.new(RGB(220, 238, 255)), 3.5, 0.8)
			if starEmitter and T.cubestreak then -- high over the lane, where the sky is open
				starEmitter.Parent = slab("AmbienceSky", 110, 150, 270, V3(140, 50, 40))
			end
			if T.dust then
				haze(5, 1.2, T.dust, ColorSequence.new(RGB(190, 204, 244)), 0.2, 0.82)
			end
		end
		if d18[6] then -- Zodiac Nebula: gold stars that stay in their place and twinkle, soft violet and pink nebula puffs behind
			lane(6, ALL, false, 15, {
				Texture = T.star4, Color = ColorSequence.new(RGB(255, 196, 40), RGB(255, 222, 90)), LightEmission = 0.35, -- on violet more glow turns gold to pink
				Size = seqK({ 0, 13, 4, 13, 4, 12, 0 }, 0.3), -- big, small, big
				Transparency = fade(0.02, 0.08, 0.9),
				Lifetime = NR(2.2, 3),
				Speed = NR(0.5, 2), SpreadAngle = V2(180, 180),
				Rotation = NR(-8, 8),
			}, 0.5, 0.45)
			lane(6, FAR, false, 2, {
				Texture = T.star4, Color = ColorSequence.new(RGB(255, 206, 60)), LightEmission = 0.35,
				Size = seqK({ 0, 30, 10, 30, 0 }, 0.3),
				Transparency = fade(0.05, 0.1, 0.9),
				Lifetime = NR(2.4, 3.2),
				Speed = NR(0.5, 2), SpreadAngle = V2(180, 180),
				Rotation = NR(-8, 8),
			}, 0.5, 0.45)
			lane(6, FAR, false, 1.6, {
				Texture = T.nebula, Color = cs(RGB(180, 110, 255), RGB(255, 120, 210), RGB(110, 210, 240)), LightEmission = 0.6,
				Size = seqK({ 50, 62 }, 0.2),
				Transparency = fade(0.6, 0.25, 0.7),
				Lifetime = NR(3.2, 4.2),
				Speed = NR(2, 5), SpreadAngle = V2(20, 20), EmissionDirection = N.Back,
				Rotation = NR(0, 360), RotSpeed = NR(-9, 9),
			}, 0.5, 0.5)
		end
		if d18[7] then -- Mars Magma Core: glowing embers shooting up, grey ash sinking between them, the glow of the lava below
			local function embers(hosts: { BasePart }, rate: number, s0: number, s1: number, lift: number)
				lane(7, hosts, false, rate, {
					Texture = T.cubeglow, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2, FlipbookMode = LOOP, FlipbookFramerate = NR(0), FlipbookStartRandom = true,
					Color = cs(RGB(255, 236, 130), RGB(255, 140, 40), RGB(255, 60, 20)), LightEmission = 1,
					Size = seqK({ 17, 14, 4 }, 0.35),
					Transparency = fade(0, 0.1, 0.8),
					Lifetime = NR(1, 1.5),
					Speed = NR(s0, s1), SpreadAngle = V2(12, 12), EmissionDirection = N.Top,
					Acceleration = V3(0, lift, 0),
					Rotation = NR(0, 360), RotSpeed = NR(-90, 90),
				}, 0.5, 0.4)
			end
			embers(SIDES, 17, 20, 34, 8)
			embers({ sB }, 7, 7, 12, 0) -- low under the lane they only lift a dozen studs
			lane(7, UPPER, false, 9, {
				Texture = T.cubes, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2, FlipbookMode = LOOP, FlipbookFramerate = NR(0), FlipbookStartRandom = true,
				Color = ColorSequence.new(RGB(172, 154, 152), RGB(104, 88, 90)), LightEmission = 0,
				Size = seqK({ 2.6, 2.2 }, 0.4),
				Transparency = fade(0.1, 0.15, 0.75),
				Lifetime = NR(2, 2.8),
				Speed = NR(2, 5), SpreadAngle = V2(50, 50), EmissionDirection = N.Bottom,
				Rotation = NR(0, 360), RotSpeed = NR(-130, 130),
			}, 0.5, 0.4)
			skyBeam(7, "LavaGlow", T.beamSoft, at(0, -84, 330), at(0, -84, -80), Vector3.zero, 280, 280, 0.3, { -- under everything he flies past
				Color = ColorSequence.new(RGB(255, 130, 40), RGB(255, 84, 24)), Transparency = seqT({ 0, 1, 0.3, 0.86, 0.6, 0.72, 1, 0.66 }), LightEmission = 1,
				TextureMode = WRAP, TextureLength = 230, Segments = 8,
			})
			if T.dust then
				haze(7, 1, T.dust, ColorSequence.new(RGB(255, 120, 70)), 0.4, 0.82)
			end
		end
		if d18[8] then -- Saturn Ice Rings: he flies over one flat ring of glittering ice blocks, all of them drifting the same way
			local ring = { slab("AmbienceRing", 0, -43, 75, V3(330, 3, 200)) }
			lane(8, ring, false, 17, {
				Texture = T.cubes, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2, FlipbookMode = LOOP, FlipbookFramerate = NR(0), FlipbookStartRandom = true,
				Color = ColorSequence.new(RGB(226, 248, 255), RGB(130, 206, 255)), LightEmission = 0.2,
				Size = seqK({ 8, 8 }, 0.45),
				Transparency = fade(0, 0.1, 0.88),
				Lifetime = NR(2, 2.8),
				Speed = NR(22, 28), SpreadAngle = V2(0, 0), EmissionDirection = N.Right,
				Rotation = NR(0, 360), RotSpeed = NR(-50, 50),
			}, 0.5, 0.5)
			glints(8, ring, 10, cs(RGB(255, 255, 255), RGB(255, 222, 130)), 9, 1) -- the glitter on them
			if T.dust then
				haze(8, 1, T.dust, ColorSequence.new(RGB(170, 220, 255)), 0.3, 0.82)
			end
		end
		if d18[9] then -- Cyber Mothership: thin lines of teal light falling straight down, each a row of blocks
			local function lines(hosts: { BasePart }, rate: number, size: number, speed: number, life: number)
				lane(9, hosts, true, rate, {
					Texture = T.cubestreak, Color = ColorSequence.new(RGB(50, 255, 220), RGB(150, 255, 236)), LightEmission = 0.7,
					Size = seqK({ size, size }, 0.35),
					Transparency = fade(0.05, 0.12, 0.7),
					Orientation = VPAR, Rotation = NR(-90), -- its head is at the top of the picture and leads
					Lifetime = NR(life * 0.85, life * 1.15),
					Speed = NR(speed * 0.8, speed * 1.2), SpreadAngle = V2(0, 0), EmissionDirection = N.Bottom,
				}, nil, 0.4)
			end
			lines(SIDES, 22, 21, 62, 0.85)
			lines(FAR, 8, 40, 130, 1.2)
			glints(9, CAPS, 7, cs(RGB(180, 120, 255), RGB(110, 255, 190)), 2.4, 1)
			if T.dust then
				haze(9, 1, T.dust, ColorSequence.new(RGB(110, 80, 200)), 0.4, 0.82)
			end
		end
		if d18[10] then -- Event Horizon: everything is drawn in long curves to the black hole's side (its landmark stands on the right)
			local hole = at(118, 84, 320)
			for i, o in { { at(-112, -10, 80), UPV * 130 }, { at(-100, 60, 30), UPV * 90 }, { at(-20, 80, 0), UPV * 60 }, { at(110, 20, 10), RT * 14 + UPV * 60 }, { at(80, -64, 40), RT * 50 - UPV * 10 } } do
				skyBeam(10, "Pull" .. i, T.trail, hole, o[1], o[2], 8, 22, -1.2, {
					Color = cs(RGB(255, 190, 80), RGB(255, 150, 90), RGB(170, 110, 255)), Transparency = seqT({ 0, 0.55, 0.12, 0.12, 0.7, 0.3, 1, 1 }), LightEmission = 1, Brightness = 2,
					TextureMode = WRAP, TextureLength = 170, Segments = 16,
				})
			end
			lane(10, { sT, sB, sR }, true, 13, { -- never from the left: it would cross the lane
				Texture = T.cubes, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2, FlipbookMode = LOOP, FlipbookFramerate = NR(0), FlipbookStartRandom = true,
				Color = ColorSequence.new(RGB(255, 190, 90), RGB(140, 90, 240)), LightEmission = 0.15,
				Size = seqK({ 7, 5.5, 1.5 }, 0.4), -- smaller as it is drawn away
				Transparency = fade(0, 0.1, 0.8),
				Lifetime = NR(1.4, 2),
				Speed = NR(3, 8), SpreadAngle = V2(20, 20), EmissionDirection = N.Back,
				Acceleration = RT * 55,
				Rotation = NR(0, 360), RotSpeed = NR(-120, 120),
			}, nil, 0.4)
			lane(10, { sT, sB, sR }, true, 9, {
				Texture = T.cubestreak, Color = ColorSequence.new(RGB(255, 226, 150), RGB(255, 150, 60)), LightEmission = 0.6,
				Size = seqK({ 14, 24 }, 0.3),
				Transparency = fade(0.05, 0.15, 0.7),
				Orientation = VPAR, Rotation = NR(-90), -- rows of blocks that bend round with their curve, head first
				Lifetime = NR(1.1, 1.6),
				Speed = NR(6, 12), SpreadAngle = V2(10, 10), EmissionDirection = N.Back,
				Acceleration = RT * 70,
			}, nil, 0.4)
			glints(10, { sL, sT, sB }, 6, cs(RGB(170, 120, 255), RGB(255, 255, 255)), 2.4, 1, RT * 8)
			if T.dust then
				haze(10, 1, T.dust, cs(RGB(255, 170, 70), RGB(150, 90, 255)), 0.4, 0.82)
			end
		end
		if d18[11] then -- Mount Olympus: golden feathers sailing down, shafts of light from above on both sides
			local function feathers(hosts: { BasePart }, rate: number, dir: Enum.NormalId, s0: number, s1: number)
				lane(11, hosts, false, rate, {
					Texture = T.cubefeather, Color = ColorSequence.new(RGB(255, 176, 30), RGB(255, 200, 60)), LightEmission = 0, -- white marble behind: colour, not glow
					Size = seqK({ 7.5, 7.5 }, 0.3), -- small enough that rings and storm clouds stay easy to see
					Transparency = fade(0, 0.1, 0.85),
					Lifetime = NR(2.4, 3.2),
					Speed = NR(s0, s1), SpreadAngle = V2(25, 25), EmissionDirection = dir,
					Rotation = NR(0, 360), RotSpeed = NR(-55, 55),
				}, 0.5, 0.45)
			end
			feathers(SIDES, 4.5, N.Bottom, 6, 11)
			feathers({ sT }, 1.2, N.Back, 8, 14) -- above the lane they only come nearer
			for i, o in { { -160, -84, 60 }, { -150, -96, 190 }, { 150, 78, 90 }, { 160, 100, 230 } } do -- x of the top, x of the foot, ahead
				skyBeam(11, "Shaft" .. i, T.beamSoft, at(o[1], 190, o[3]), at(o[2], -60, o[3]), Vector3.zero, 14, 46, 0.1, {
					Color = ColorSequence.new(RGB(255, 222, 110), RGB(255, 206, 84)), Transparency = seqT({ 0, 0.7, 0.25, 0.35, 0.65, 0.5, 1, 1 }), LightEmission = 0.1,
					TextureMode = WRAP, TextureLength = 260, Segments = 4,
				})
			end
			glints(11, ALL, 7, ColorSequence.new(RGB(255, 206, 70), RGB(255, 240, 180)), 2.4, 0.6)
			if T.dust then
				haze(11, 1, T.dust, ColorSequence.new(RGB(255, 240, 206)), 0.3, 0.82)
			end
		end
		if d18[12] then -- Astral Pantheon: spirals of teal star dust turning slowly, all the same way
			local function spirals(hosts: { BasePart }, rate: number, size: number, spin: NumberRange, alpha: number)
				lane(12, hosts, false, rate, {
					Texture = T.vortex, Color = ColorSequence.new(RGB(70, 236, 220), RGB(190, 255, 244)), LightEmission = 0.9,
					Size = seqK({ size * 0.5, size, size * 1.1 }, 0.2), -- opens as it turns
					Transparency = fade(alpha, 0.18, 0.75),
					Lifetime = NR(2.6, 3.4),
					Speed = NR(3, 7), SpreadAngle = V2(0, 0), EmissionDirection = N.Back,
					Rotation = NR(0, 360), RotSpeed = spin,
				}, 0.6, 0.5)
			end
			spirals(UPPER, 3.4, 30, NR(50, 80), 0.05)
			spirals(FAR, 1.4, 54, NR(25, 40), 0.3)
			lane(12, ALL, false, 10, {
				Texture = T.grains, Color = ColorSequence.new(RGB(130, 250, 236), RGB(230, 255, 250)), LightEmission = 0.8,
				Size = seqK({ 8, 13 }, 0.35),
				Transparency = fade(0.2, 0.15, 0.7),
				Lifetime = NR(1.8, 2.4),
				Speed = NR(5, 10), SpreadAngle = V2(20, 20), EmissionDirection = N.Back,
				Rotation = NR(0, 360), RotSpeed = NR(40, 70),
			}, 0.5, 0.4)
			glints(12, CAPS, 6, cs(RGB(255, 200, 176), RGB(255, 255, 255)), 2.4, 1)
			if T.dust then
				haze(12, 1, T.dust, ColorSequence.new(RGB(60, 180, 186)), 0.4, 0.82)
			end
		end
		if d18[13] then -- Chrono Sanctum: sand streaming upward beside the lane, brass gears turning (dusk sky: dark brass, bright sand)
			lane(13, SIDES, true, 22, {
				Texture = T.grains, Color = ColorSequence.new(RGB(255, 236, 176), RGB(255, 200, 116)), LightEmission = 0.45,
				Size = seqK({ 6.5, 9 }, 0.35),
				Transparency = seqT({ 0, 1, 0.12, 0.2, 0.7, 0.3, 1, 1 }),
				Squash = NumberSequence.new(1), Orientation = VPAR, Rotation = NR(0), -- drawn out along the stream
				Lifetime = NR(1.1, 1.5),
				Speed = NR(26, 40), SpreadAngle = V2(5, 5), EmissionDirection = N.Top,
				Acceleration = V3(0, 8, 0),
			}, nil, 0.35)
			lane(13, { sB }, false, 8, { -- low under the lane the sand only lifts a dozen studs
				Texture = T.grains, Color = ColorSequence.new(RGB(255, 236, 176), RGB(255, 200, 116)), LightEmission = 0.45,
				Size = seqK({ 5.5, 7.5 }, 0.35),
				Transparency = fade(0.25, 0.15, 0.75),
				Lifetime = NR(1, 1.4),
				Speed = NR(8, 13), SpreadAngle = V2(12, 12), EmissionDirection = N.Top,
				Rotation = NR(0, 360),
			}, 0.5, 0.4)
			local function gears(hosts: { BasePart }, rate: number, spin: NumberRange)
				lane(13, hosts, false, rate, {
					Texture = T.gear, Color = ColorSequence.new(RGB(196, 140, 70), RGB(150, 100, 48)), LightEmission = 0,
					Size = seqK({ 6.5, 6.5 }, 0.4),
					Transparency = fade(0.05, 0.15, 0.8),
					Lifetime = NR(2.2, 3),
					Speed = NR(8, 14), SpreadAngle = V2(0, 0), EmissionDirection = N.Back,
					Rotation = NR(0, 360), RotSpeed = spin,
				}, 0.6, 0.5)
			end
			gears(SIDES, 1, NR(40, 70)) -- beside the lane they turn one way,
			gears({ sT }, 0.6, NR(-70, -40)) -- above it the other
			lane(13, FAR, false, 0.9, {
				Texture = T.gear, Color = ColorSequence.new(RGB(150, 104, 56), RGB(120, 84, 48)), LightEmission = 0,
				Size = seqK({ 22, 30 }, 0.25),
				Transparency = fade(0.4, 0.2, 0.8),
				Lifetime = NR(3, 4),
				Speed = NR(3, 6), SpreadAngle = V2(0, 0), EmissionDirection = N.Back,
				Rotation = NR(0, 360), RotSpeed = NR(12, 22),
			}, 0.6, 0.5)
			glints(13, CAPS, 7, ColorSequence.new(RGB(64, 224, 200), RGB(190, 255, 240)), 2.4, 0.6) -- the turquoise accent
			if T.dust then
				haze(13, 1.2, T.dust, ColorSequence.new(RGB(255, 214, 160)), 0.3, 0.79)
			end
		end
		if d18[14] then -- World Tree: fireflies blinking and wandering, glowing leaves, lantern lights far in the canopy
			lane(14, ALL, false, 18, {
				Texture = T.ember, Color = ColorSequence.new(RGB(190, 255, 110), RGB(236, 255, 150)), LightEmission = 1,
				Size = seqK({ 3.2, 4.4, 3.2, 4.4, 3.2 }, 0.35),
				-- lit, dark, lit, dark, lit
				Transparency = seqT({ 0, 1, 0.06, 0.05, 0.22, 0.1, 0.3, 0.9, 0.42, 0.9, 0.5, 0.05, 0.68, 0.15, 0.76, 0.92, 0.86, 0.9, 0.93, 0.1, 1, 1 }),
				Lifetime = NR(1.8, 2.6),
				Speed = NR(2, 7), SpreadAngle = V2(180, 180), Drag = 1,
				Acceleration = V3(0, 0.8, 0),
			}, 0.5, 0.4)
			petals(14, UPPER, 8, ColorSequence.new(RGB(170, 255, 120), RGB(255, 226, 130)), 0.7, 4.4, 17, V3(1.5, -4, 0), 0.08)
			lane(14, FAR, false, 1.5, {
				Texture = T.glow or T.ember, Color = ColorSequence.new(RGB(255, 214, 110)), LightEmission = 1,
				Size = seqK({ 16, 24, 18 }, 0.3),
				Transparency = seqT({ 0, 1, 0.25, 0.35, 0.5, 0.55, 0.75, 0.35, 1, 1 }),
				Lifetime = NR(3, 3.8),
				Speed = NR(3, 6), SpreadAngle = V2(20, 20), EmissionDirection = N.Back,
				Acceleration = V3(0, 0.6, 0),
			}, 0.6, 0.4)
			haze(14, 1.2, T.dust, ColorSequence.new(RGB(60, 180, 120)), 0.5, 0.79)
		end
		if d18[15] then -- Starsea Lagoon: bubbles wobbling up, a net of light rippling overhead
			local function bubbles(hosts: { BasePart }, rate: number, s: number, speed: number, lift: number, life: number, alpha: number, pre: number?)
				lane(15, hosts, false, rate, {
					Texture = T.bubble, Color = ColorSequence.new(RGB(235, 255, 255), RGB(190, 245, 255)), LightEmission = 0.35,
					Size = seqK({ s * 0.4, s * 0.75, s }, 0.45), -- swells as it climbs
					Transparency = seqT({ 0, 1, 0.1, alpha, 0.88, alpha + 0.05, 1, 1 }),
					Squash = seqT({ 0, 0, 0.12, 0.28, 0.25, -0.24, 0.38, 0.2, 0.5, -0.18, 0.63, 0.14, 0.75, -0.12, 0.88, 0.08, 1, 0 }), -- the wobble
					Lifetime = NR(life * 0.85, life * 1.15),
					Speed = NR(speed * 0.7, speed * 1.3), SpreadAngle = V2(14, 14), EmissionDirection = N.Top,
					Acceleration = V3(0, lift, 0),
					Rotation = NR(-8, 8),
				}, 0.5, pre)
			end
			bubbles(SIDES, 16, 6.5, 12, 7, 1.8, 0.1, 0.4)
			bubbles({ sB }, 8, 3.4, 6, 4, 1.3, 0.1, 0.4) -- small ones low under the lane
			bubbles(FAR, 1.4, 18, 7, 2, 3, 0.5)
			glints(15, CAPS, 8, ColorSequence.new(RGB(255, 255, 255), RGB(170, 255, 240)), 2.4, 0.6)
			if T.dust then
				haze(15, 1.2, T.dust, ColorSequence.new(RGB(210, 255, 245)), 0.5, 0.81)
			end
			if T.caustic then -- two nets crossing each other overhead, one coming, one going
				skyBeam(15, "CausticA", T.caustic, at(0, 60, 320), at(0, 60, -90), Vector3.zero, 250, 250, 0.28, {
					Color = cs(RGB(170, 255, 240), RGB(255, 255, 255)), Transparency = seqT({ 0, 1, 0.3, 0.94, 0.55, 0.84, 1, 0.78 }), LightEmission = 0.8,
					TextureMode = WRAP, TextureLength = 250, Segments = 8,
				})
				skyBeam(15, "CausticB", T.caustic, at(30, 66, 320), at(30, 66, -90), Vector3.zero, 210, 210, -0.17, {
					Color = ColorSequence.new(RGB(200, 255, 250)), Transparency = seqT({ 0, 1, 0.3, 0.96, 0.55, 0.9, 1, 0.86 }), LightEmission = 0.8,
					TextureMode = WRAP, TextureLength = 160, Segments = 8,
				})
			end
		end
		if d18[16] then -- First Light: the first beam split into seven: spectrum rays fanning out round the lane, prism shards
			local SPECTRUM = { RGB(255, 90, 100), RGB(255, 160, 60), RGB(245, 215, 60), RGB(90, 215, 120), RGB(70, 190, 255), RGB(110, 120, 250), RGB(185, 105, 250) }
			for i, c in SPECTRUM do
				local a = math.rad(38.6 + (i - 1) * 360 / 7) -- none within 25 degrees of straight down (the flyer)
				-- from an oval round the lane behind the camera to the point of light far ahead: only the near third
				-- shows. A negative speed runs the pulses toward the camera, bright head first
				skyBeam(16, "Ray" .. i, T.trail, at(math.cos(a) * 90, math.sin(a) * 62, -70), at(0, 22, 620), Vector3.zero, 5, 0.6, -1.1, {
					Color = ColorSequence.new(c), Transparency = seqT({ 0, 0.3, 0.2, 0.45, 0.38, 1, 1, 1 }), LightEmission = 0.05, -- white sky: colour, not glow
					TextureMode = WRAP, TextureLength = 150, Segments = 4,
				})
			end
			lane(16, ALL, false, 14, { -- crystal slivers running through the spectrum as they come
				Texture = T.shard, Color = cs(RGB(255, 110, 120), RGB(255, 205, 70), RGB(90, 215, 130), RGB(70, 180, 255), RGB(185, 110, 250)), LightEmission = 0.1,
				Size = seqK({ 3.4, 5, 3.4 }, 0.4),
				Transparency = fade(0.1, 0.15, 0.8),
				Lifetime = NR(1.5, 2.1),
				Speed = NR(18, 26), SpreadAngle = V2(6, 6), EmissionDirection = N.Back,
				Rotation = NR(0, 360), RotSpeed = NR(-70, 70),
			}, 0.5, 0.4)
			glints(16, SIDES, 8, cs(RGB(255, 120, 150), RGB(250, 200, 70), RGB(80, 200, 255)), 2.6, 0.2)
			if T.dust then
				haze(16, 1, T.dust, ColorSequence.new(RGB(206, 196, 255)), 0.1, 0.79)
			end
		end
	end
	day18Looks()

	burstEmitter("Collect", {
		Texture = SPARKLE,
		Size = seq(1.1, 0.1),
		Transparency = seq(0, 1),
		Lifetime = NumberRange.new(0.3, 0.5),
		Speed = NumberRange.new(14, 30),
		SpreadAngle = Vector2.new(180, 180),
		Drag = 4,
		RotSpeed = NumberRange.new(-200, 200),
	})
	burstEmitter("Shards", {
		Texture = SPARK,
		Size = seq(1.6, 0.2),
		Transparency = seq(0, 1),
		Lifetime = NumberRange.new(0.5, 0.7),
		Speed = NumberRange.new(30, 60),
		SpreadAngle = Vector2.new(180, 180),
		Drag = 2,
		RotSpeed = NumberRange.new(-300, 300),
	})
	burstEmitter("Mist", {
		Texture = SMOKE,
		LightEmission = 0.2,
		Size = seq(4, 9),
		Transparency = seq(0.35, 1),
		Lifetime = NumberRange.new(0.6, 0.9),
		Speed = NumberRange.new(8, 16),
		SpreadAngle = Vector2.new(180, 180),
		Drag = 3,
	})
	burstEmitter("Dust", {
		Texture = SMOKE,
		LightEmission = 0.4,
		Color = ColorSequence.new(CYAN, GOLD),
		Size = seq(2, 6),
		Transparency = seq(0.2, 1),
		Lifetime = NumberRange.new(0.8, 1.2),
		Speed = NumberRange.new(20, 34),
		SpreadAngle = Vector2.new(80, 80),
		EmissionDirection = Enum.NormalId.Top,
		Acceleration = Vector3.new(0, -12, 0),
		Drag = 3,
	})
	shockPart = holderPart("ShockwaveHolder")

	-- Day 8 layered bursts: built once here on pooled holders, fired by playRich with Emit(n) out of one budget (900
	-- particles a second, 300 at once: a ring chain plus a gate plus a cloud never floods the screen). Each needs its
	-- core textures; while any is missing rich[name] stays nil and the Day 3 emitter / adornment above runs instead.
	-- Flat rings: VelocityPerpendicular with a tiny speed along the holder's Top lays the flipbook across that axis.
	fxBudget = FXKit.Global -- Day 12: one bucket shared with the scenes and the hub
	local fxf = folder :: Folder
	local fl, tw, em, sh, sk, du = T.flare, T.twinkle, T.ember, T.shock, T.smoke, T.dust
	local VP = Enum.ParticleOrientation.VelocityPerpendicular
	local CREEP = NumberRange.new(0.01)
	-- things thrown off the rim of a burst that rides with the lens or with him (the holder's Size is the rim's)
	local hoopTex, rider = T.cubering or T.ringHd, ambHolder
	local function rim(tx: string?, n: number, tint: string?, size: { number }, speed: NumberRange, life: NumberRange): any
		local block = tx == T.cubes
		return { n = n, tint = tint, spec = { tex = tx, locked = true, book = if block then "pick" else nil, grid = 2, light = if block then 0 else 1, life = life, size = FXKit.seq(size, 0.35),
			alpha = FXKit.seqT({ 0, 0, 0.7, 0, 1, 1 }), speed = speed, spread = Vector2.new(10, 10), drag = 1.2, spin = NumberRange.new(-260, 260),
			shape = Enum.ParticleEmitterShape.Cylinder, style = Enum.ParticleEmitterShapeStyle.Surface } }
	end
	if tw and em and sh then
		-- collect pop (<= 23 particles): a star, sparks, glitter. All of it goes on with the flyer (step): left hanging at the pickup,
		-- it was in the lens sixteen studs behind him a moment later and turned the picture white
		for _, name in { "CollectRing", "CollectPickup" } do
			local layers: { any } = {
				{ n = if name == "CollectRing" then 12 else 16, tint = "hot", spec = { tex = em, locked = true, life = NumberRange.new(0.3, 0.55), size = FXKit.seq({ 0.9, 0.5, 0 }, 0.3), alpha = FXKit.seq({ 0, 0.05, 1 }), speed = NumberRange.new(18, 36), drag = 5 } },
				{ n = 6, tint = "soft", spec = { tex = tw, locked = true, book = "loop", life = NumberRange.new(0.6, 0.9), size = FXKit.seq({ 0, 1.3, 0 }, 0.3), alpha = FXKit.seq({ 0.1, 0, 1 }), speed = NumberRange.new(8, 16), drag = 2 } },
			}
			if T.star4 then
				table.insert(layers, 1, { n = 1, tint = "hot", flash = true, spec = { tex = T.star4, locked = true, life = NumberRange.new(0.2), size = FXKit.seq({ 2, 6, 1 }), alpha = FXKit.seq({ 0.25, 0.5, 1 }), rot = NumberRange.new(0), zoff = 2 } })
			end
			-- 2026-12-26 (<= 21): a ring breaks into blocks, gold and the section's colour, thrown off a rim round him: his way stays open
			local blocks = name == "CollectRing" and T.cubes and hoopTex
			if blocks then
				for _, l in layers do -- fewer sparks and glitter beside them, still from the middle
					l.mid, l.n = true, math.min(l.n, 4)
				end
				table.insert(layers, 1, rim(T.cubes, 5, nil, { 1.2, 1.8, 1.2 }, NumberRange.new(24, 44), NumberRange.new(0.3, 0.5)))
				table.insert(layers, 2, rim(T.cubes, 6, "flat", { 1.2, 1.8, 1.2 }, NumberRange.new(24, 44), NumberRange.new(0.3, 0.5)))
				-- the hoop: from the ring's own size out of the picture (onPickup fires it, not play)
				table.insert(layers, 3, { n = 0, mid = true, spec = { tex = hoopTex, locked = true, life = NumberRange.new(0.15), size = FXKit.seq({ 24, 50 }), alpha = FXKit.seq({ 0.15, 0.4, 1 }), color = ColorSequence.new(GOLD), light = 0.2 } })
			end
			rich[name] = FXKit.burst(fxf, name, layers)
			if blocks then
				rich[name].part.Size = Vector3.new(14, 1, 14)
				rich.Hoop = rich[name].layers[3].e
			end
		end
		-- Day 12 (V2): in the ring's own plane 10 lines shot back past the flyer (no ring sprite: with a star ring every
		-- second the way was hidden behind thin white circles)
		local plane = {}
		if T.wisp then
			table.insert(plane, { n = 10, tint = "hot", flash = true, spec = { tex = T.wisp, life = NumberRange.new(0.25, 0.4), size = FXKit.seq({ 0.6, 1.2, 0.3 }, 0.3), alpha = FXKit.seq({ 0.1, 0.3, 1 }), speed = NumberRange.new(120, 180), spread = Vector2.new(14, 14), orient = Enum.ParticleOrientation.VelocityParallel, squash = NumberSequence.new(2.5), rot = NumberRange.new(90) } })
		end
		if #plane > 0 then
			rich.RingPlane = FXKit.burst(fxf, "RingPlane", plane)
		end
	end
	if sh and em and T.shard then
		-- gate shatter (<= 84): tumbling crystal shards, sparks, twinkles, a flare and a few smoke puffs
		local layers: { any } = {
			{ n = 26, tint = "soft", spec = { tex = T.shard, life = NumberRange.new(0.8, 1.4), size = FXKit.seq({ 3, 2.4, 0.6 }, 0.35), alpha = FXKit.seq({ 0, 0.1, 1 }), speed = NumberRange.new(40, 90), drag = 1.5, spin = NumberRange.new(-360, 360), accel = Vector3.new(0, -30, 0), light = 0.6 } },
			{ n = 40, tint = "hot", spec = { tex = em, life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 1.4, 0.8, 0 }, 0.3), alpha = FXKit.seq({ 0, 0.05, 1 }), speed = NumberRange.new(50, 110), drag = 3 } },
		}
		if tw then
			table.insert(layers, { n = 12, tint = "soft", spec = { tex = tw, book = "loop", life = NumberRange.new(1, 1.6), size = FXKit.seq({ 0, 2.4, 0 }, 0.3), alpha = FXKit.seq({ 0.1, 0, 1 }), speed = NumberRange.new(6, 20), drag = 1.5 } })
		end
		if fl then
			table.insert(layers, { n = 1, tint = "hot", flash = true, spec = { tex = fl, life = NumberRange.new(0.3), size = FXKit.seq({ 20, 60, 12 }), alpha = FXKit.seq({ 0.3, 0.5, 1 }), rot = NumberRange.new(0), zoff = 2 } })
		end
		if sk then
			table.insert(layers, { n = 5, tint = "soft", spec = { tex = sk, book = "once", life = NumberRange.new(1.2, 1.6), size = FXKit.seq({ 18, 30 }, 0.2), alpha = FXKit.seq({ 0.65, 0.78, 1 }), speed = NumberRange.new(8, 16), drag = 2, spin = NumberRange.new(-20, 20), light = 0.3 } })
		end
		local gc = FXKit.recipe.cubes(14, 70, 2) -- Day 12 (V5): voxel chunks of the gate
		if gc then
			table.insert(layers, gc)
		end
		rich.Gate = FXKit.burst(fxf, "Gate", layers)
		local paper = FXKit.layers(FXKit.recipe.confetti(20, Color3.fromRGB(255, 255, 255), Color3.fromRGB(255, 220, 90), 60))
		if #paper > 0 then
			paper[1].tint = "flat" -- one tone takes the section's accent
			rich.GateConfetti = FXKit.burst(fxf, "GateConfetti", paper)
		end
	end
	if T.cubes and hoopTex and em and rider then
		-- the gate he bursts through (<= 53): blocks in the section's two colours and sparks off a rim 60 studs before the lens, one
		-- ring growing past the edges of the picture, a flash of a tenth of a second. Nothing but that flash is in the middle
		local layers: { any } = {
			rim(T.cubes, 14, nil, { 5, 9, 9 }, NumberRange.new(60, 110), NumberRange.new(0.45, 0.8)), -- the second colour (gateShatter)
			rim(T.cubes, 14, "flat", { 5, 9, 9 }, NumberRange.new(60, 110), NumberRange.new(0.45, 0.8)),
			rim(em, 18, "hot", { 2.4, 1.6, 0 }, NumberRange.new(90, 150), NumberRange.new(0.3, 0.5)),
			{ n = 1, tint = "flat", mid = true, spec = { tex = hoopTex, locked = true, life = NumberRange.new(0.35), size = FXKit.seq({ 30, 78, 100 }), alpha = FXKit.seq({ 0, 0.25, 1 }), light = 0.2 } },
		}
		if fl then
			table.insert(layers, { n = 1, tint = "hot", flash = true, mid = true, spec = { tex = fl, locked = true, life = NumberRange.new(0.12), size = FXKit.seq({ 14, 34, 10 }), alpha = FXKit.seq({ 0.3, 0.5, 1 }), rot = NumberRange.new(0) } })
		end
		if tw then
			table.insert(layers, { n = 5, tint = "soft", spec = { tex = tw, locked = true, book = "loop", life = NumberRange.new(0.5, 0.8), size = FXKit.seq({ 0, 4, 0 }, 0.3), alpha = FXKit.seq({ 0.1, 0, 1 }), speed = NumberRange.new(30, 60), spread = Vector2.new(10, 10), drag = 1,
				shape = Enum.ParticleEmitterShape.Cylinder, style = Enum.ParticleEmitterShapeStyle.Surface } })
		end
		local ride = FXKit.burst(fxf, "GateRide", layers)
		ride.part.Size = Vector3.new(32, 1, 32)
		ride.part.CFrame = rider.CFrame * CFrame.new(CorridorMath.DIR * 10) * ACROSS
		local w = Instance.new("WeldConstraint") -- carried like the ambience slabs
		w.Part0, w.Part1 = rider, ride.part
		w.Parent = ride.part
		ride.part.Anchored = false
		rich.GateRide = ride
	end
	if sk and du then
		-- storm cloud, hit (<= 36): slate smoke and dust, a lightning crackle and cyan sparks
		local slate, mid = Color3.fromRGB(150, 130, 175), Color3.fromRGB(110, 100, 140)
		local hit: { any } = {
			{ n = 7, spec = { tex = sk, book = "once", life = NumberRange.new(0.9, 1.3), size = FXKit.seq({ 9, 18 }, 0.25), alpha = FXKit.seq({ 0.3, 0.5, 1 }), color = FXKit.cs(slate, mid), speed = NumberRange.new(10, 22), drag = 3, spin = NumberRange.new(-30, 30), light = 0.2 } },
			{ n = 10, spec = { tex = du, life = NumberRange.new(0.6, 1), size = FXKit.seq({ 4, 9 }, 0.3), alpha = FXKit.seq({ 0.3, 0.6, 1 }), color = ColorSequence.new(slate), speed = NumberRange.new(16, 30), drag = 4, spin = NumberRange.new(-40, 40), light = 0.2 } },
		}
		if T.lightning then
			table.insert(hit, { n = 5, flash = true, spec = { tex = T.lightning, book = "random", fps = NumberRange.new(24, 30), life = NumberRange.new(0.18, 0.3), size = FXKit.seq({ 6, 8 }, 0.3), alpha = FXKit.seq({ 0, 0.3, 1 }), color = ColorSequence.new(Color3.fromRGB(170, 240, 255)), speed = NumberRange.new(2, 6) } })
		end
		if em then
			table.insert(hit, { n = 14, spec = { tex = em, life = NumberRange.new(0.3, 0.6), size = FXKit.seq({ 0.9, 0.5, 0 }, 0.3), alpha = FXKit.seq({ 0, 0.05, 1 }), color = FXKit.hot(CYAN), speed = NumberRange.new(24, 44), drag = 4 } })
		end
		rich.CloudHit = FXKit.burst(fxf, "CloudHit", hit)
		-- storm cloud, cleared (<= 26): white smoke and dust, twinkles
		local snow = Color3.fromRGB(235, 240, 255)
		local clear: { any } = {
			{ n = 8, spec = { tex = sk, book = "once", life = NumberRange.new(0.6, 0.9), size = FXKit.seq({ 6, 12 }, 0.25), alpha = FXKit.seq({ 0.45, 0.6, 1 }), color = ColorSequence.new(snow), speed = NumberRange.new(10, 22), drag = 3, spin = NumberRange.new(-30, 30), light = 0.3 } },
			{ n = 10, spec = { tex = du, life = NumberRange.new(0.5, 0.8), size = FXKit.seq({ 3, 6 }, 0.3), alpha = FXKit.seq({ 0.45, 0.65, 1 }), color = ColorSequence.new(snow), speed = NumberRange.new(16, 30), drag = 4, spin = NumberRange.new(-40, 40), light = 0.3 } },
		}
		if tw then
			table.insert(clear, { n = 8, spec = { tex = tw, book = "loop", life = NumberRange.new(0.6, 1), size = FXKit.seq({ 0, 1.6, 0 }, 0.3), alpha = FXKit.seq({ 0.1, 0, 1 }), color = FXKit.cs(Color3.new(1, 1, 1), PALE_GOLD), speed = NumberRange.new(8, 18), drag = 3 } })
		end
		rich.CloudClear = FXKit.burst(fxf, "CloudClear", clear)
	end
	if sh and du then
		-- landing (<= 43): a gold flat ring (radius 28, as the Day 3 adornment) and a faster cyan inner ring, a flare,
		-- a dust skirt that falls back, thrown embers and twinkles
		local land: { any } = {
			{ n = 1, spec = { tex = sh, book = "once", life = NumberRange.new(0.65), size = FXKit.seq({ 56, 60 }), alpha = FXKit.seq({ 0, 0.15, 1 }), color = FXKit.hot(GOLD), speed = CREEP, spread = Vector2.zero, orient = VP } },
			{ n = 1, spec = { tex = sh, book = "once", life = NumberRange.new(0.45), size = FXKit.seq({ 30, 34 }), alpha = FXKit.seq({ 0.2, 0.4, 1 }), color = FXKit.hot(CYAN), speed = CREEP, spread = Vector2.zero, orient = VP } },
			{ n = 16, spec = { tex = du, life = NumberRange.new(0.9, 1.4), size = FXKit.seq({ 3, 8 }, 0.3), alpha = FXKit.seq({ 0.3, 0.5, 1 }), color = FXKit.cs(Color3.fromRGB(235, 248, 255), PALE_GOLD), speed = NumberRange.new(20, 38), spread = Vector2.new(85, 85), accel = Vector3.new(0, -25, 0), drag = 3.5, spin = NumberRange.new(-40, 40), light = 0.3, influence = 0.3 } },
		}
		if em then
			table.insert(land, { n = 18, spec = { tex = em, life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 1, 0.6, 0 }, 0.3), alpha = FXKit.seq({ 0, 0.05, 1 }), color = FXKit.hot(GOLD), speed = NumberRange.new(25, 45), spread = Vector2.new(70, 70), accel = Vector3.new(0, -60, 0), drag = 1 } })
		end
		if tw then
			table.insert(land, { n = 6, spec = { tex = tw, book = "loop", life = NumberRange.new(0.7, 1.1), size = FXKit.seq({ 0, 1.8, 0 }, 0.3), alpha = FXKit.seq({ 0.1, 0, 1 }), color = FXKit.cs(Color3.new(1, 1, 1), CYAN), speed = NumberRange.new(6, 14), spread = Vector2.new(60, 60), drag = 2 } })
		end
		if fl then
			table.insert(land, { n = 1, flash = true, spec = { tex = fl, life = NumberRange.new(0.2), size = FXKit.seq({ 6, 16, 4 }), alpha = FXKit.seq({ 0.3, 0.5, 1 }), color = FXKit.hot(GOLD), rot = NumberRange.new(0), zoff = 2 } })
		end
		rich.Landing = FXKit.burst(fxf, "Landing", land)
		-- launch blast (<= 40): a pale-gold flat ring across the pad (radius 36, as the Day 3 adornment) and a slower
		-- cyan one, a dust kick off the deck, rising wisps and embers
		-- Day 12 (V1): the rings grow from the feet in the timing colour; impact star
		local KR = FXKit.recipe
		local ringA, ringB = KR.ring(8, 76, 0.4, true, 0.02), KR.ring(6, 54, 0.6, true, 0.25)
		if ringA then
			ringA.tint, ringA.spec.color = nil, FXKit.hot(PALE_GOLD)
		end
		-- the star is a flash of a few frames and there is no smoke or dust: Cine/TakeoffFilm's own does that, and both together hid the
		-- launch in white
		local star = KR.impact(12)
		if star then
			star.spec.life = NumberRange.new(0.14)
		end
		local launch: { any } = FXKit.layers(
			ringA or { n = 1, spec = { tex = sh, book = "once", life = NumberRange.new(0.4), size = FXKit.seq({ 72, 76 }), alpha = FXKit.seq({ 0.1, 0.3, 1 }), color = FXKit.hot(PALE_GOLD), speed = CREEP, spread = Vector2.zero, orient = VP } },
			ringB,
			star
		)
		if T.wisp then
			table.insert(launch, { n = 8, flash = true, spec = { tex = T.wisp, life = NumberRange.new(0.4, 0.6), size = FXKit.seq({ 2, 4, 1 }, 0.3), alpha = FXKit.seq({ 0.2, 0.4, 1 }), color = FXKit.hot(PALE_GOLD), speed = NumberRange.new(40, 70), spread = Vector2.new(12, 12), orient = Enum.ParticleOrientation.VelocityParallel, squash = NumberSequence.new(1.5), rot = NumberRange.new(90) } })
		end
		if em then
			table.insert(launch, { n = 16, spec = { tex = em, life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 0.9, 0.5, 0 }, 0.3), alpha = FXKit.seq({ 0, 0.05, 1 }), color = FXKit.hot(PALE_GOLD), speed = NumberRange.new(20, 40), spread = Vector2.new(30, 30), accel = Vector3.new(0, -20, 0), drag = 1.5 } })
		end
		rich.Launch = FXKit.burst(fxf, "Launch", launch)
		-- a Perfect release: one more white ring a beat later and gold stars
		local perfect = FXKit.layers(FXKit.recipe.ring(10, 90, 0.45, true, 0.05), FXKit.recipe.stars(12, 34))
		if #perfect > 0 then
			rich.LaunchPerfect = FXKit.burst(fxf, "LaunchPerfect", perfect)
		end
	end

	local S = State.Signals
	S.RunStarted:Connect(onRunStarted)
	S.RunEnded:Connect(onRunEnded)
	S.PickupCollected:Connect(onPickup)
	S.CloudHit:Connect(function(item: any)
		M.ShatterCloud(item, false)
	end)
	S.ZoneEntered:Connect(onZone)
	S.StaminaLow:Connect(startSputter)
	S.FlightStateChanged:Connect(onFlightState)
	S.SettingsChanged:Connect(function()
		if runOn then
			setAmbience(ambZone)
		end
		for _, v in active do -- Day 8: the idle twinkles follow ReducedMotion at once
			if v.Fx then
				v.Fx.Enabled = not reduced()
			end
		end
	end)
	RunService:BindToRenderStep("ConstellationCorridorVFX", Enum.RenderPriority.Camera.Value + 2, c.PerfStats.Wrap("CorridorVFXClient", step))
	startWindmills(c.PerfStats)
	startHazards(c.PerfStats)
	local eventSky = FlightFolder:FindFirstChild("EventSky")
	if eventSky and eventSky:IsA("ModuleScript") then
		eventSkyMod = require(eventSky) :: any
		eventSkyMod.Start(State)
	end
	-- Studio-only QA seam (tools/coverage_probe.py; IsStudio is false on live servers): the workspace attribute
	-- QASection = zone id puts that section's lighting, sky and ambience on without a flight (a Studio command gets its
	-- own copy of every module, so it cannot call this module's EventSky)
	if RunService:IsStudio() then
		workspace:GetAttributeChangedSignal("QASection"):Connect(function()
			local z = tonumber(workspace:GetAttribute("QASection"))
			local zone = if z then ZonesConfig.Get(z) else nil
			if zone then
				LightingFx.TweenTo(zone.Lighting, 0)
				if eventSkyMod then
					eventSkyMod.SetSection(z, true)
				end
			end
		end)
	end
end

return M
