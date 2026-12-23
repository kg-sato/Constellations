--!strict
-- Lighting (S3): the hub's default look from ZonesConfig zone 1 (CorridorVFXClient tweens per zone during flight and
-- restores these Edit-built values). Creates ConstellationAtmosphere / Sky / Bloom / ColorCorrection / SunRays.
-- Removes older Constellation* children and any other Atmosphere, Sky or post effect (a template's Atmosphere or
-- DepthOfField would stack with ours); each removal is reported. Readable without shadows or post effects
-- (Graphics Quality 1 drops both): bright Brightness/OutdoorAmbient, light haze, Atmosphere Density < 0.35.
local Util = require(script.Parent.Util)

type Ctx = Util.Ctx

local LightingBuilder = {}

local PREFIX = "Constellation"

function LightingBuilder.Build(ctx: Ctx): (number, number, string)
	local L = game:GetService("Lighting")
	local zone = ctx.ZonesConfig.List[1]
	local cfg = zone.Lighting
	for _, c in L:GetChildren() do
		if string.sub(c.Name, 1, #PREFIX) == PREFIX then
			c:Destroy()
		elseif c:IsA("Atmosphere") or c:IsA("Sky") or c:IsA("PostEffect") then
			Util.Warn(ctx, string.format("removed Lighting.%s (%s) so it does not stack with the Constellation effects", c.Name, c.ClassName))
			c:Destroy()
		end
	end

	L.ClockTime = cfg.ClockTime
	L.Brightness = cfg.Brightness
	L.Ambient = cfg.Ambient
	L.OutdoorAmbient = cfg.OutdoorAmbient
	L.FogColor = zone.Colors.Fog -- Atmosphere overrides fog while it exists; kept for clients that remove it
	L.FogStart = 0
	L.FogEnd = cfg.FogEnd
	L.GlobalShadows = true -- decor never casts shadows, so only stations, plots and characters do
	L.ShadowSoftness = 0.5 -- soft-edged shadows for the pastel cartoon look (vault: Soft Pastel Cartoon Look)
	L.EnvironmentDiffuseScale = 0.5
	L.EnvironmentSpecularScale = 0.25
	L.ExposureCompensation = 0
	-- Lighting.Technology is left as the place has it (plugin security blocks setting it from a builder).

	local atmo = Instance.new("Atmosphere")
	atmo.Name = PREFIX .. "Atmosphere"
	atmo.Density = math.min(cfg.AtmosphereDensity, 0.34)
	atmo.Offset = 0.25
	atmo.Color = cfg.AtmosphereColor
	atmo.Decay = cfg.AtmosphereDecay
	atmo.Glare = 0.15
	atmo.Haze = 0 -- any haze lays one flat colour over the sky below the horizon, where sections 2 to 12 have their ground painted
	atmo.Parent = L

	-- Day 4: the place starts with section 1's painted skybox (Breeze Valley, tools/section_sky.py; ids in
	-- assets/uploads.json), so no client ever shows the engine's default sky; client Flight/EventSky swaps the six
	-- section skies and the sky events from here. The sun is painted into the faces.
	local sky = Instance.new("Sky")
	sky.Name = PREFIX .. "Sky"
	local breeze = { Bk = "102646584301247", Dn = "122170344954617", Ft = "108952584209656", Lf = "125524465803578", Rt = "88978261822122", Up = "73646435967048" }
	for face, id in breeze do
		(sky :: any)["Skybox" .. face] = "rbxassetid://" .. id
	end
	sky.CelestialBodiesShown = false
	sky.Parent = L

	local bloom = Instance.new("BloomEffect")
	bloom.Name = PREFIX .. "Bloom"
	bloom.Intensity = 0.4
	bloom.Size = 24
	bloom.Threshold = 1.15 -- neon and the sun glow, white plastic stays crisp
	bloom.Parent = L

	local grade = Instance.new("ColorCorrectionEffect")
	grade.Name = PREFIX .. "ColorCorrection"
	grade.Saturation = 0.12
	grade.Contrast = 0.05
	grade.Brightness = 0
	grade.TintColor = Color3.new(1, 1, 1)
	grade.Parent = L

	local rays = Instance.new("SunRaysEffect")
	rays.Name = PREFIX .. "SunRays"
	rays.Intensity = 0.06
	rays.Spread = 0.6
	rays.Parent = L

	task.wait()
	return 0, 0, string.format("zone 1 look (ClockTime %.1f, Atmosphere %.2f), 5 effects", cfg.ClockTime, atmo.Density)
end

return LightingBuilder
