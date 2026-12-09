--!strict
-- HubAmbience (client; started by FlightClient.M.Start, Day 4): client-local hub effects, no server parts and no
-- per-frame script (ParticleEmitters only).
--   motes     slow star motes drifting over the whole plaza, shifting gold -> pink -> cyan over their life
--   stations  rising sparkles at the Wing Shop, Training Shrine and Daily Chest in each station's own colour
--   pad       a ring of light streaks and stars rising round the Launch Pad, so the way to fly reads from the spawn
-- Everything is off while the local player is away on a run. Settings.ReducedMotion keeps the slow motes only.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local M = {}

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local WorldConfig = require(Config:WaitForChild("WorldConfig", 10) :: ModuleScript) :: any
local okIds, UIAssetIds = pcall(function()
	return require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UIAssetIds", 5) :: ModuleScript)
end)
local function sprite(name: string, fallback: string): string
	local id = if okIds and type(UIAssetIds) == "table" then (UIAssetIds :: any)[name] else nil
	return if type(id) == "string" then id else fallback
end
local STAR = sprite("vfx_star4", "rbxasset://textures/particles/sparkles_main.dds")
local SPARK = sprite("vfx_spark", "rbxasset://textures/particles/sparkles_main.dds")
local STREAK = sprite("vfx_streak", "rbxasset://textures/particles/sparkles_main.dds")
local GOLD = Color3.fromRGB(255, 204, 70)
local PINK = Color3.fromRGB(255, 110, 205)
local CYAN = Color3.fromRGB(70, 215, 255)
local STATIONS = {
	{ Key = "WingShop", Color = CYAN },
	{ Key = "Shrine", Color = Color3.fromRGB(190, 120, 255) },
	{ Key = "DailyChest", Color = GOLD },
}
local PAD_RING, PAD_POSTS = 11, 8

type Fx = { e: ParticleEmitter, rate: number, motion: boolean }
local fx: { Fx } = {}
local State: any = nil

local function holder(name: string, size: Vector3, at: Vector3, parent: Instance): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = size
	p.Position = at
	p.Parent = parent
	return p
end

local function emitter(parent: Instance, rate: number, motion: boolean, props: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.LightEmission = 0.45 -- the plaza is bright: mostly opaque colour, so the sprites do not wash out against it
	e.LightInfluence = 0
	e.Brightness = 1.6
	e.Rate = rate
	for k, v in props do
		(e :: any)[k] = v
	end
	e.Parent = parent
	table.insert(fx, { e = e, rate = rate, motion = motion })
	return e
end

local function refresh()
	local fs = State and State.FlightState or "Hub"
	local inHub = fs == "Hub" or fs == "Aiming" or fs == "Timing"
	local still = State ~= nil and State.Settings.ReducedMotion == true
	for _, f in fx do
		f.e.Enabled = inHub and not (f.motion and still)
	end
end

function M.Start(state: any)
	State = state
	local hub = WorldConfig.Hub
	local top = hub.TopY :: number
	local folder = Instance.new("Folder")
	folder.Name = "HubAmbience"
	folder.Parent = workspace
	local fade = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.2), NumberSequenceKeypoint.new(0.75, 0.3), NumberSequenceKeypoint.new(1, 1) })
	-- motes over the plaza
	local box = holder("Motes", Vector3.new(210, 24, 210), Vector3.new(0, top + 14, 0), folder)
	emitter(box, 48, false, {
		Texture = STAR,
		Shape = Enum.ParticleEmitterShape.Box,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
		Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, GOLD), ColorSequenceKeypoint.new(0.5, PINK), ColorSequenceKeypoint.new(1, CYAN) }),
		Lifetime = NumberRange.new(6, 9),
		Speed = NumberRange.new(0.3, 1.1),
		SpreadAngle = Vector2.new(180, 180),
		Acceleration = Vector3.new(0, 0.2, 0),
		Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-25, 25),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(0.3, 1.3), NumberSequenceKeypoint.new(1, 0.3) }),
		Transparency = fade,
	})
	-- station sparkles
	for _, s in STATIONS do
		local at = hub[s.Key]
		if typeof(at) == "Vector3" then
			local p = holder("Station_" .. s.Key, Vector3.new(11, 0.2, 11), at + Vector3.new(0, 1, 0), folder)
			emitter(p, 11, true, {
				Texture = SPARK,
				Color = ColorSequence.new(Color3.new(1, 1, 1), s.Color),
				Lifetime = NumberRange.new(2, 3.2),
				Speed = NumberRange.new(3, 5.5),
				EmissionDirection = Enum.NormalId.Top,
				SpreadAngle = Vector2.new(14, 14),
				Rotation = NumberRange.new(0, 360),
				Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.4), NumberSequenceKeypoint.new(0.25, 1.6), NumberSequenceKeypoint.new(1, 0) }),
				Transparency = fade,
			})
		end
	end
	-- launch pad: a ring of rising light
	local pad = hub.LaunchPad :: Vector3
	local ring = holder("PadRing", Vector3.new(1, 1, 1), Vector3.new(pad.X, top + 0.6, pad.Z), folder)
	for i = 1, PAD_POSTS do
		local a = (i / PAD_POSTS) * math.pi * 2
		local at = Instance.new("Attachment")
		at.Position = Vector3.new(math.cos(a) * PAD_RING, 0, math.sin(a) * PAD_RING)
		at.Parent = ring
		emitter(at, 2.2, true, {
			Texture = STREAK,
			Orientation = Enum.ParticleOrientation.VelocityParallel,
			Color = ColorSequence.new(GOLD, CYAN),
			Lifetime = NumberRange.new(1.4, 2.2),
			Speed = NumberRange.new(12, 20),
			EmissionDirection = Enum.NormalId.Top,
			SpreadAngle = Vector2.new(2, 2),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 3.2), NumberSequenceKeypoint.new(1, 0.6) }),
			Transparency = fade,
		})
		emitter(at, 1.6, true, {
			Texture = STAR,
			Color = ColorSequence.new(Color3.new(1, 1, 1), GOLD),
			Lifetime = NumberRange.new(1.6, 2.6),
			Speed = NumberRange.new(4, 8),
			EmissionDirection = Enum.NormalId.Top,
			SpreadAngle = Vector2.new(10, 10),
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-90, 90),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(0.3, 1.5), NumberSequenceKeypoint.new(1, 0) }),
			Transparency = fade,
		})
	end
	refresh()
	if state and state.Signals then
		if state.Signals.FlightStateChanged then
			state.Signals.FlightStateChanged:Connect(refresh)
		end
		if state.Signals.SettingsChanged then
			state.Signals.SettingsChanged:Connect(refresh)
		end
	end
end

return M
