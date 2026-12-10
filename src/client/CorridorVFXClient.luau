--!strict
-- CorridorVFXClient (S2, Wave 1): everything you see in the corridor that is not the world build.
-- Ring/pickup visuals for the run's SpawnPlan inside a sliding window (s - 50 .. s + 450) from a recycled pool
-- (Assets.CorridorProps.StarRing / Pickup_<Key> clones, else Neon primitives); collect bursts; speed lines scaled by
-- speed (off with ReducedMotion); stamina sputter under 20 % (REF-152); 0.7 s gate shatter at every section StartS;
-- local storm-cloud shatter (REF-172); landing shockwave (REF-154); zone Lighting tweens (1.2 s) during flight,
-- paused while the reveal cutscene owns Lighting, hub Lighting restored on return. Budget <= 0.6 ms/frame.
-- API: LandingShockwave(position), ShatterCloud(item, harmless), LaunchFlash(hitStopSeconds) (used by FlightClient).
-- Day 3 P6: speed-reactive wind ribbons (60 -> 250+ s/s) beside the speed lines, and per-zone ambience in a world-aligned
-- box that rides 50 studs ahead of the camera during a run (Z1 petals + sun-dust, Z2 prism sparkles + mist, Z3 rain +
-- distant sheet lightning, Z4 stardust + aurora ribbons, Z5 ice dust + shooting stars, Z6 nebula motes + cosmic rays).
-- ReducedMotion keeps only the slow motes (no streaks, rain, flashes or shooting stars).
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared", 10) :: Instance
local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local CorridorMath = require(Shared:WaitForChild("CorridorMath", 10) :: ModuleScript) :: any
local SpawnPlan = require(Shared:WaitForChild("SpawnPlan", 10) :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig", 10) :: ModuleScript) :: any
local WorldConfig = require(Config:WaitForChild("WorldConfig", 10) :: ModuleScript) :: any
local FlightFolder = (script.Parent :: Instance):WaitForChild("Flight", 10) :: Instance
local LightingFx = require(FlightFolder:WaitForChild("LightingFx", 10) :: ModuleScript) :: any

local M = {}

local AHEAD = 450
local BEHIND = 50
local RING_SEGMENTS = 12
local GATE_SHATTER_SECONDS = 0.7
local FLASH_SECONDS = 0.12 -- launch pad Highlight (GDD 6B)
local SPARKLE = "rbxasset://textures/particles/sparkles_main.dds"
local SPARK = "rbxasset://textures/particles/fire_sparks_main.dds"
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local GOLD = Color3.fromRGB(255, 205, 60)
local PALE_GOLD = Color3.fromRGB(255, 240, 170)
local CYAN = Color3.fromRGB(110, 235, 255)

type Visual = { Model: Model, Key: string, Item: any, Base: CFrame, Spin: boolean }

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
type AmbFx = { e: ParticleEmitter, rate: number, motion: boolean }
local ambFx: { [number]: { AmbFx } } = {}
local ambHolder: BasePart? = nil
local farHolder: BasePart? = nil
local starEmitter: ParticleEmitter? = nil
local flashImg: ImageLabel? = nil
local ambKey = -1
local ambZone = 0
local nextAmbEvent = 0

-- builders -----------------------------------------------------------------------------------------------------------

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
	m.Name = key
	return m
end

-- pool ---------------------------------------------------------------------------------------------------------------

local function keyFor(item: any): string
	return if item.Kind == "Ring" then "Ring" else "Pickup_" .. tostring(item.PickupKey)
end

local function acquire(item: any)
	local key = keyFor(item)
	local pool = pools[key]
	local v: Visual? = if pool then table.remove(pool) else nil
	if not v then
		v = { Model = buildVisual(key, item), Key = key, Item = item, Base = CFrame.identity, Spin = item.Kind ~= "Ring" }
	end
	local vis = v :: Visual
	vis.Item = item
	vis.Base = CorridorMath.frameAt(item.S, item.Ox, item.Oy)
	vis.Model:PivotTo(vis.Base)
	vis.Model.Parent = folder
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

local function reduced(): boolean
	return State.Settings.ReducedMotion == true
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
		local e = a:FindFirstChildOfClass("ParticleEmitter")
		if e then
			e.Enabled = false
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
	emitter(a, {
		Enabled = true,
		Rate = 28,
		Texture = SPARKLE,
		Color = ColorSequence.new(Color3.fromRGB(255, 230, 120), Color3.fromRGB(255, 140, 50)),
		Size = seq(0.6, 0.1),
		Transparency = seq(0.1, 1),
		Lifetime = NumberRange.new(0.5, 0.9),
		Speed = NumberRange.new(4, 9),
		SpreadAngle = Vector2.new(35, 35),
		EmissionDirection = Enum.NormalId.Back,
		Acceleration = Vector3.new(0, -10, 0),
		Drag = 1.5,
		RotSpeed = NumberRange.new(-120, 120),
		LightEmission = 0.6,
	})
	a.Parent = torso
	sputter = a
end

function M.ShatterCloud(item: any, harmless: boolean)
	if type(item) ~= "table" then
		return
	end
	local model = corridorChild("StormClouds", tostring(item.Id))
	if model then
		hideModel(model, hiddenParts)
	end
	local pos = CorridorMath.worldPos(item.S, item.Ox, item.Oy)
	emitAt("Mist", pos, if harmless then 12 else 10, if harmless then Color3.fromRGB(235, 240, 255) else Color3.fromRGB(150, 130, 175))
	if harmless then
		State.PlaySfx("CloudShatter")
	else
		State.Signals.CameraShake:Fire(0.8, 0.25)
	end
end

local function gateShatter(zoneId: number)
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
	emitAt("Shards", CorridorMath.worldPos(zone.StartS, 0, 0), 20, zone.Colors.Accent)
	State.PlaySfx("GateShatter")
	State.Signals.CameraShake:Fire(0.6, 0.3)
end

-- Launch release (GDD 6B): 120 ms Highlight flash on the LaunchPad, destroyed right after; the pad's and the
-- character's particles freeze (TimeScale 0) for the hit-stop. UI and audio never freeze.
function M.LaunchFlash(hitStop: number)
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
		TweenService:Create(h, TweenInfo.new(FLASH_SECONDS, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			FillTransparency = 1,
			OutlineTransparency = 1,
		}):Play()
		task.delay(FLASH_SECONDS, function()
			h:Destroy()
		end)
	end
	-- Day 3 blastoff: neon sonic shockwave across the pad, radius 6 -> 36 over 0.28 s, transparency 0.2 -> 1
	local holder = shockPart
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
	-- a star burst off the pad top: the pad's own 0.6-stud sparks read as specks from the launch camera (off under
	-- ReducedMotion)
	pcall(function()
		local pets = script.Parent:FindFirstChild("Pets")
		local mod = pets and pets:FindFirstChild("PetVFX")
		if mod and not reduced() then
			local padPos = WorldConfig.Hub.LaunchPad :: Vector3
			(require(mod) :: any).Burst(Vector3.new(padPos.X, (WorldConfig.Hub.TopY :: number) + 3, padPos.Z), PALE_GOLD, true, true)
		end
	end)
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

function M.LandingShockwave(position: Vector3)
	if typeof(position) ~= "Vector3" then
		return
	end
	emitAt("Dust", position + Vector3.new(0, 0.5, 0), 18, nil)
	State.Signals.CameraShake:Fire(1.2, 0.35)
	State.PlaySfx("LandingBoom")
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
	ambZone = zoneId
	local key = zoneId * 2 + (if reduced() then 1 else 0)
	if key == ambKey then
		return
	end
	ambKey = key
	for z, list in ambFx do
		for _, a in list do
			local rate = if z == zoneId and not (a.motion and reduced()) then a.rate else 0
			a.e.Rate = rate
			a.e.Enabled = rate > 0
		end
	end
end

local function ambienceEvent(now: number)
	nextAmbEvent = now + 2.5 + math.random() * 4
	if reduced() then
		return
	end
	if ambZone == 3 and flashImg then -- sheet lightning glowing inside a far cloud bank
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
		table.insert(runItems, it)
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
			emitAt("Collect", hrp.Position, 22, Color3.fromRGB(255, 165, 80))
		end
	end
	runOn = false
	releaseAll()
	setSpeedRate(0)
	setAmbience(0)
	stopSputter()
	State.PlaySfx("StaminaSputter", { Stop = true })
end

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
	emitAt("Collect", CorridorMath.worldPos(item.S, item.Ox, item.Oy), if item.Kind == "Ring" then 14 else 18, color)
end

local eventSkyMod: any = nil -- Flight/EventSky (Start): also owns the six section skies (Day 4)

local function onZone(zoneId: number)
	if runOn then
		gateShatter(zoneId)
		setAmbience(zoneId)
	end
	local zone = ZonesConfig.Get(zoneId)
	local fs = State.FlightState
	if zone and fs ~= "Revealing" and fs ~= "Hub" then
		LightingFx.TweenTo(zone.Lighting, 1.2)
		if eventSkyMod then
			eventSkyMod.SetSection(zoneId) -- the section's own skybox, grade and clock, behind a flash at the gate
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

local function step(_dt: number)
	local run = State.Run
	local now = os.clock()
	if runOn and run then
		local s = run.S
		local n = #runItems
		while nextIdx <= n and runItems[nextIdx].S <= s + AHEAD do
			local item = runItems[nextIdx]
			nextIdx += 1
			if not collected[item.Id] and item.S >= s - BEHIND then
				acquire(item)
			end
		end
		local i = 1
		while i <= #active do
			local v = active[i]
			if v.Item.S < s - BEHIND then
				release(i)
			else
				if v.Spin then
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
		end
		local holder = speedHolder
		if cam and holder then
			holder.CFrame = cam.CFrame * CFrame.new(0, 0, -45)
		end
		local k = math.clamp((hrpSpeed - 60) / 190, 0, 1)
		local flying = not reduced() and State.FlightState == "Flying"
		setSpeedRate(if flying then math.floor(8 + 32 * k) else 0)
		local rib = if flying and k > 0 then math.floor(2 + 14 * k) else 0
		if rib ~= ribbonRate then
			ribbonRate = rib
			for _, e in ribbonEmitters do
				e.Rate = rib
				e.Enabled = rib > 0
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
	local holder = holderPart("SpeedLines")
	speedHolder = holder
	for _, off in { Vector3.new(14, 2, 0), Vector3.new(-14, 2, 0), Vector3.new(7, 9, 0), Vector3.new(-7, -8, 0) } do
		local a = Instance.new("Attachment")
		a.Position = off
		a.Parent = holder
		table.insert(speedEmitters, emitter(a, {
			Texture = SPARK,
			Color = ColorSequence.new(Color3.fromRGB(235, 248, 255)),
			LightEmission = 1,
			Size = seq(0.18, 0.05),
			Transparency = seq(0.25, 1),
			Squash = NumberSequence.new(3),
			Orientation = Enum.ParticleOrientation.VelocityParallel,
			Lifetime = NumberRange.new(0.25, 0.4),
			Speed = NumberRange.new(60, 90),
			SpreadAngle = Vector2.new(14, 14),
			EmissionDirection = Enum.NormalId.Back,
		}))
	end

	-- wind ribbons: long faint streaks sweeping past the flyer, from 60 s/s up to the 250 cap
	for _, off in { Vector3.new(10, -4, 0), Vector3.new(-10, 5, 0), Vector3.new(0, 11, 0) } do
		local a = Instance.new("Attachment")
		a.Position = off
		a.Parent = holder
		table.insert(ribbonEmitters, emitter(a, {
			Texture = SPARK,
			Color = ColorSequence.new(Color3.fromRGB(255, 255, 255), Color3.fromRGB(200, 235, 255)),
			LightEmission = 0.6,
			Size = seq(0.45, 0.2),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.55), NumberSequenceKeypoint.new(1, 1) }),
			Squash = NumberSequence.new(9),
			Orientation = Enum.ParticleOrientation.VelocityParallel,
			Lifetime = NumberRange.new(0.35, 0.55),
			Speed = NumberRange.new(110, 150),
			SpreadAngle = Vector2.new(22, 22),
			EmissionDirection = Enum.NormalId.Back,
		}))
	end

	-- zone ambience: a world-aligned 120 x 70 x 120 box 50 studs ahead of the camera (particles stay in world space, so
	-- flying through them gives the parallax); one far holder for shooting stars and sheet lightning
	local box = holderPart("Ambience")
	box.Size = Vector3.new(120, 70, 120)
	ambHolder = box
	local far = holderPart("AmbienceFar")
	farHolder = far
	local function amb(zoneId: number, motion: boolean, rate: number, props: { [string]: any })
		props.Shape = Enum.ParticleEmitterShape.Box
		props.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
		ambFx[zoneId] = ambFx[zoneId] or {}
		table.insert(ambFx[zoneId], { e = emitter(box, props), rate = rate, motion = motion })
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
	motes(1, 18, RGB(255, 185, 215), RGB(255, 235, 200), 0.6, 1.2)
	motes(1, 30, RGB(255, 225, 120), RGB(255, 245, 190), 0.25, 0)
	-- Z2 Rainbow Cloudlands: pastel prism sparkles and soft mist puffs
	motes(2, 34, RGB(255, 170, 225), RGB(150, 220, 255), 0.45, 0)
	mist(2, 3, RGB(255, 235, 250), 14, 0.82)
	-- Z3 Thunder Spire: diagonal rain (sheet lightning: ambienceEvent)
	streaks(3, 90, RGB(190, 215, 255), RGB(230, 240, 255), 0.12, 7, 90, 0.45, Vector3.new(35, 0, 15))
	motes(3, 8, RGB(120, 230, 255), RGB(200, 245, 255), 0.25, 0)
	-- Z4 Starlight Orbit: drifting orbital stardust and cyan / blue aurora ribbons
	motes(4, 36, RGB(235, 245, 255), RGB(140, 230, 255), 0.22, 0)
	amb(4, true, 2, {
		Texture = SMOKE,
		Color = ColorSequence.new(RGB(90, 240, 255), RGB(90, 130, 255)),
		LightEmission = 1,
		Size = seq(9, 14),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 0.78), NumberSequenceKeypoint.new(1, 1) }),
		Squash = NumberSequence.new(5),
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		Lifetime = NumberRange.new(3.5, 5),
		Speed = NumberRange.new(5, 8),
		SpreadAngle = Vector2.new(30, 30),
		EmissionDirection = Enum.NormalId.Right,
	})
	-- Z5 Lunar Crater: cold ice-crystal dust (shooting stars: ambienceEvent)
	motes(5, 34, RGB(200, 230, 255), RGB(245, 250, 255), 0.3, 0.6)
	-- Z6 Zodiac Nebula: glowing violet / gold nebula motes and shimmering cosmic rays
	motes(6, 30, RGB(200, 120, 255), RGB(255, 215, 120), 0.4, 0)
	streaks(6, 4, RGB(220, 160, 255), RGB(255, 220, 140), 0.6, 14, 12, 0.7, Vector3.zero)
	starEmitter = emitter(far, {
		Texture = SPARK,
		Color = ColorSequence.new(RGB(255, 255, 255), RGB(150, 230, 255)),
		LightEmission = 1,
		Size = seq(1.4, 0.4),
		Transparency = seq(0, 1),
		Squash = NumberSequence.new(22),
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
