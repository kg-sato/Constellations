--!strict
-- WakeSets (Day 10): the six places a player wakes up in after a flight, one per section: a bed to lie on, a main scene,
-- a framed foreground and a far background round the Day 9 landing isle (LandingGround). Built on the client from props that
-- are already in the place, once per section, and kept for the session; anchored, no collision, no query.
-- Set frame: origin = where the player lies, on the grass; -Z = the pets and the background, +X = camera right.
--   Prepare(zoneId)            builds the section's set over a few frames (during the fall)
--   Show(zoneId, cf, reduced)  puts it at cf (cf.LookVector = the set's -Z)
--   Step(dt)                   drifting clouds, the turning ring, breathing lights; 15 times a second
--   Hide()
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ZonesConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig") :: ModuleScript) :: any
local LandingGround = require((script.Parent :: Instance):WaitForChild("LandingGround", 10) :: ModuleScript) :: any
local okIds, UIAssetIds = pcall(function()
	return require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UIAssetIds", 5) :: ModuleScript) :: any
end)

local M = {}

local RGB = Color3.fromRGB
local NEON, SMOOTH = Enum.Material.Neon, Enum.Material.SmoothPlastic
local WHITE, BLACK = Color3.new(1, 1, 1), Color3.new(0, 0, 0)

-- { asset, x, y, z, yaw, scale, kind, drift }: kind "g" stands on the ground (y = how far up), "s" hangs in the sky (y = its
-- middle), "w" a section wall that turns its front to the player (y = its top); drift = studs a second along x
type Row = { any }
local DRESS: { { Row } } = {
	{ -- 1 Breeze Valley: a meadow hilltop
		{ "VoxTree", -11, 0, -17, 20, 1.15, "g" }, { "VoxTree", 14, 0, -21, 200, 1.35, "g" }, { "VoxTree", -23, 0, -30, 90, 1.5, "g" }, { "VoxTreePink", 25, 0, -33, 0, 1.4, "g" },
		{ "Hedge", -16, 0, -7, 75, 1, "g" }, { "Hedge", 17, 0, -10, -70, 1, "g" }, { "VoxTree", 12.5, 0, 8, 40, 0.8, "g" }, { "Planter", -10, 0, 7, 15, 1, "g" },
		{ "VoxIslandBig", -140, 70, -220, 30, 1.5, "s" }, { "VoxIsland", 125, 95, -190, 200, 1.2, "s" },
		{ "FlatCumulus", -60, 55, -120, 0, 2, "s", 1.2 }, { "FlatCumulus", 40, 80, -150, 0, 2.6, "s", 1.2 }, { "FlatCumulus", 90, 48, -90, 0, 1.6, "s", 1.2 }, { "FlatCumulus", -20, 105, -60, 0, 1.8, "s", 1.2 },
	},
	{ -- 2 Rainbow Cloudlands: a cloud garden
		{ "VoxTreePink", -12, 0, -17, 20, 1.2, "g" }, { "VoxTreePink", 14, 0, -20, 200, 1.35, "g" }, { "VoxTreePink", -24, 0, -32, 90, 1.5, "g" }, { "VoxTree", 26, 0, -34, 0, 1.4, "g" },
		{ "LayeredDeck", 0, 1, -34, 0, 0.8, "g" }, { "WispyRibbon", 12, 1.5, 8.5, 12, 0.4, "g" }, { "VoxTreePink", -12, 0, 8, 0, 0.75, "g" },
		{ "RainbowArch", 0, 46, -240, 0, 1.3, "s" }, { "StarRing", -70, 110, -160, 20, 1.6, "s" }, { "StarRing", 85, 130, -190, -30, 1.3, "s" },
		{ "FlatCumulus", -75, 40, -110, 0, 2.2, "s", 1 }, { "FlatCumulus", 70, 60, -130, 0, 2.6, "s", 1 }, { "LayeredDeck", -30, 85, -170, 0, 2, "s", 0.8 },
	},
	{ -- 3 Thunder Spire: a storm ledge
		{ "LightningMonolith", -13, 0, -19, 15, 0.5, "g" }, { "TeslaCoil", 14, 0, -17, 0, 0.42, "g" }, { "BasaltSpire", -20, 0, -29, 40, 0.55, "g" }, { "BasaltSpire", 21, 0, -31, 200, 0.65, "g" },
		{ "BasaltSpire", 12.5, 0, 8, 100, 0.26, "g" }, { "BasaltSpire", -12, 0, 8.5, 10, 0.18, "g" },
		{ "StormCitadel", 95, 60, -210, -25, 2.4, "s" }, { "StormIsle", -120, 65, -190, 30, 1.8, "s" },
		{ "StormAnvil", -60, 95, -120, 0, 2.4, "s", 1.6 }, { "StormAnvil", 45, 110, -150, 0, 2.8, "s", 1.6 }, { "StormAnvil", 100, 80, -100, 0, 2, "s", 1.6 },
	},
	{ -- 4 Starlight Orbit: a station deck
		{ "StationModule", -17, 0, -22, 25, 0.6, "g" }, { "OrbitBeacon", 14, 0, -18, 0, 0.55, "g" }, { "OrbitBeacon", -22, 0, -35, 0, 0.65, "g" },
		{ "LampPost", -8.5, 0, -10, 0, 1.2, "g" }, { "LampPost", 8.5, 0, -10, 0, 1.2, "g" }, { "Crates", -12, 0, -6, 20, 0.9, "g" }, { "Crates", 13, 0, -7, -35, 0.9, "g" },
		{ "OrbitBeacon", 13, 0, 8, 0, 0.26, "g" },
		{ "FacetedPlanet", -150, 110, -380, 20, 5, "s" }, { "TrussRing", 20, 70, -280, 12, 1.2, "s" }, { "StarRing", 90, 120, -170, 0, 1.5, "s" }, { "StarRing", -60, 140, -150, 40, 1.1, "s" },
	},
	{ -- 5 Lunar Crater: the crater floor
		{ "RuinPillar", -13, 0, -18, 20, 0.6, "g" }, { "RuinPillar", 15, 0, -22, 200, 0.75, "g" }, { "MoonTempleArch", 0, 0, -36, 0, 0.75, "g" }, { "LunarAsteroid", -20, 0, -11, 30, 0.45, "g" }, { "LunarAsteroid", 19, 0, -9, 160, 0.4, "g" },
		{ "LunarAsteroid", 12, 0, 8.5, 70, 0.3, "g" }, { "RuinPillar", -12, 0, 9, 0, 0.26, "g" },
		{ "FacetedPlanet", 120, 150, -400, -20, 5.5, "s" }, { "LunarAsteroid", -70, 70, -130, 10, 1.4, "s", 0.5 }, { "LunarAsteroid", 60, 95, -160, 50, 1.8, "s", 0.5 }, { "LunarAsteroid", -120, 120, -200, 80, 2.2, "s", 0.5 },
		{ "CrystalComet", -30, 130, -190, 70, 1.6, "s" },
	},
	{ -- 6 Zodiac Nebula: a crystal garden
		{ "CrystalPagoda", -16, 0, -24, 20, 0.6, "g" }, { "GalaxyMonolith", 17, 0, -26, 0, 0.45, "g" }, { "CryoShard", -11, 0, -12, 40, 0.5, "g" }, { "CryoShard", 12, 0, -14, 200, 0.6, "g" }, { "CryoShard", 1, 0, -33, 90, 0.7, "g" },
		{ "CryoShard", 12, 0, 8, 10, 0.38, "g" }, { "CryoShard", -12.5, 0, 7.5, 130, 0.28, "g" },
		{ "ArmillaryRing", 0, 80, -290, 0, 1.1, "s" }, { "SkyTemple", -140, 70, -230, 30, 1.5, "s" }, { "VoidRift", 130, 100, -220, -30, 2.4, "s" }, { "CrystalComet", 60, 120, -170, -60, 1.6, "s" },
	},
	{ -- 7 Mars Magma Core (Day 16): a basalt shelf over the lava
		{ "BasaltSpire", -13, 0, -19, 15, 0.6, "g" }, { "BasaltSpire", 16, 0, -22, 200, 0.75, "g" }, { "LunarAsteroid", -21, 0, -12, 30, 0.5, "g" }, { "LunarAsteroid", 20, 0, -10, 160, 0.45, "g" },
		{ "BasaltSpire", 12.5, 0, 8, 100, 0.26, "g" }, { "LunarAsteroid", -12, 0, 8.5, 70, 0.3, "g" },
		{ "VolcanoMega", 120, 60, -320, -25, 1.6, "s" }, { "MagmaIsle", -110, 75, -200, 30, 1.4, "s" }, { "LunarAsteroid", -70, 70, -130, 10, 1.6, "s", 0.5 }, { "LunarAsteroid", 60, 95, -160, 50, 2, "s", 0.5 }, { "LunarAsteroid", -120, 120, -200, 80, 2.4, "s", 0.5 },
	},
	{ -- 8 Saturnian Ice Rings: an ice floe under the ring
		{ "CryoShard", -12, 0, -18, 40, 0.6, "g" }, { "CryoShard", 13, 0, -20, 200, 0.7, "g" }, { "CryoShard", 0, 0, -34, 90, 0.9, "g" }, { "CryoShard", -22, 0, -30, 10, 0.8, "g" },
		{ "CryoShard", 12, 0, 8, 10, 0.38, "g" }, { "CryoShard", -12.5, 0, 7.5, 130, 0.28, "g" },
		{ "SaturnGiant", -130, 130, -420, 15, 2.4, "s" }, { "RingHighway", 40, 90, -260, 70, 1.4, "s" }, { "CrystalComet", 80, 120, -170, -60, 1.8, "s" }, { "CrystalComet", -70, 110, -150, 40, 1.4, "s" },
	},
	{ -- 9 Cyber Mothership: the hangar deck
		{ "StationModule", -17, 0, -22, 25, 0.6, "g" }, { "OrbitBeacon", 14, 0, -18, 0, 0.55, "g" }, { "OrbitBeacon", -22, 0, -35, 0, 0.65, "g" },
		{ "LampPost", -8.5, 0, -10, 0, 1.2, "g" }, { "LampPost", 8.5, 0, -10, 0, 1.2, "g" }, { "Crates", -12, 0, -6, 20, 0.9, "g" }, { "Crates", 13, 0, -7, -35, 0.9, "g" },
		{ "Mothership", 0, 130, -380, 0, 1.8, "s" }, { "UfoSaucer", 110, 90, -200, -20, 1.4, "s" }, { "BeamRing", -90, 70, -230, 20, 1.2, "s" }, { "StarRing", -80, 120, -170, 30, 1.4, "s" }, { "StarRing", 70, 140, -150, -40, 1.1, "s" },
	},
	{ -- 10 Event Horizon (Day 17): a slab of broken hull drifting at the rim
		{ "WreckShard", -14, 0, -20, 20, 0.6, "g" }, { "WreckShard", 17, 0, -24, 200, 0.75, "g" }, { "StretchRock", -21, 0, -12, 30, 0.5, "g" }, { "StretchRock", 20, 0, -10, 160, 0.45, "g" },
		{ "StretchRock", 12.5, 0, 8, 100, 0.26, "g" }, { "PhotonOrb", -12, 0.6, 8.5, 0, 0.3, "g" },
		{ "BlackHoleMega", 0, 150, -420, 0, 2.2, "s" }, { "LensRing", -110, 90, -230, 25, 1.4, "s" }, { "LensRing", 120, 70, -260, -30, 1.1, "s" }, { "StretchRock", -70, 70, -130, 10, 1.6, "s", 0.6 }, { "StretchRock", 60, 95, -160, 50, 2, "s", 0.6 }, { "WreckShard", -120, 120, -200, 80, 2.2, "s", 0.4 },
	},
	{ -- 11 Mount Olympus: a temple terrace
		{ "ColumnRow", -15, 0, -22, 20, 0.6, "g" }, { "ColumnRow", 16, 0, -24, 200, 0.7, "g" }, { "BoltPillar", -22, 0, -34, 0, 0.6, "g" }, { "BoltPillar", 23, 0, -33, 0, 0.55, "g" },
		{ "VoxTree", -11, 0, -12, 40, 0.9, "g" }, { "Planter", 11, 0, -9, 15, 1, "g" }, { "ColumnRow", 12.5, 0, 8, 100, 0.26, "g" },
		{ "OlympusPeak", -130, 60, -340, 25, 1.7, "s" }, { "TempleIsle", 120, 85, -210, -30, 1.5, "s" }, { "TempleIsle", -60, 110, -180, 60, 1.1, "s" }, { "FlatCumulus", -70, 45, -120, 0, 2.2, "s", 1 }, { "FlatCumulus", 60, 70, -150, 0, 2.6, "s", 1 }, { "LayeredDeck", 0, 30, -200, 0, 2.4, "s", 0.8 },
	},
	{ -- 12 Astral Pantheon: the star-chart floor
		{ "GlassObelisk", -13, 0, -19, 15, 0.6, "g" }, { "GlassObelisk", 15, 0, -22, 200, 0.75, "g" }, { "GlassObelisk", 0, 0, -35, 90, 0.9, "g" }, { "StarLantern", -20, 0, -11, 0, 0.5, "g" },
		{ "StarLantern", 19, 0, -9, 0, 0.45, "g" }, { "StarLantern", 12, 0, 8, 0, 0.3, "g" }, { "GlassObelisk", -12.5, 0, 8, 130, 0.26, "g" },
		{ "PantheonDome", 0, 90, -340, 0, 1.6, "s" }, { "SignRing", -100, 100, -220, 25, 1.4, "s" }, { "SignRing", 110, 120, -240, -25, 1.2, "s" }, { "StarChartDisc", -50, 60, -160, 15, 1.3, "s" }, { "StarRing", 70, 140, -150, -40, 1.1, "s" },
	},
}
local WALLS = { "ValleyCliff", "CumulusWall", "StormWall", "OrbitHull", "CraterRim", "NebulaCrag", "MagmaCliff", "GlacierRing", "MothershipHull", "AccretionWall", "OlympusCliff", "PantheonColonnade" }
-- the horizon: x, z, how high its top stands over the grass, its scale
local HORIZON = { { -215, -190, 44, 1.3 }, { 0, -285, 62, 1.45 }, { 215, -190, 50, 1.3 } }

-- particles: texture, rate, box, its middle, colour, size, lifetime, speed (studs/s), drag down (studs/s^2), transparency
local AMBIENT: { { any } } = {
	{ "vfx_petal", 4, Vector3.new(44, 1, 34), Vector3.new(-6, 15, -8), RGB(255, 170, 215), 0.55, 7, 2, -0.5, 0.1 },
	{ "vfx_petal", 5, Vector3.new(44, 1, 34), Vector3.new(0, 16, -8), RGB(255, 205, 240), 0.6, 8, 1.6, -0.35, 0.1 },
	{ "vfx_raindrop", 10, Vector3.new(40, 1, 34), Vector3.new(0, 24, -6), RGB(190, 215, 255), 0.7, 1.6, 15, -4, 0.55 },
	{ "vfx_star4", 4, Vector3.new(40, 12, 30), Vector3.new(0, 8, -10), RGB(180, 235, 255), 0.35, 5, 0.4, 0, 0.3 },
	{ "vfx_dust", 3, Vector3.new(34, 1, 28), Vector3.new(0, 0.4, -8), RGB(225, 225, 240), 0.9, 7, 0.7, 0.05, 0.75 },
	{ "vfx_twinkle_fb", 6, Vector3.new(38, 14, 30), Vector3.new(0, 8, -10), RGB(235, 190, 255), 0.6, 3, 0.4, 0, 0.2 },
	{ "vfx_spark", 8, Vector3.new(40, 1, 32), Vector3.new(0, 0.5, -8), RGB(255, 140, 50), 0.4, 4, 3, 0.6, 0.1 }, -- 7: embers rising
	{ "vfx_dust", 6, Vector3.new(44, 1, 34), Vector3.new(0, 18, -8), RGB(235, 248, 255), 0.5, 7, 1.4, -0.4, 0.2 }, -- 8: snow
	{ "vfx_star4", 5, Vector3.new(38, 14, 30), Vector3.new(0, 8, -10), RGB(110, 255, 170), 0.35, 4, 0.5, 0, 0.25 }, -- 9: neon motes
	{ "vfx_spark", 7, Vector3.new(40, 1, 32), Vector3.new(0, 0.5, -8), RGB(255, 190, 80), 0.4, 4, 2.5, 0.5, 0.15 }, -- 10: amber sparks rising
	{ "vfx_petal", 4, Vector3.new(44, 1, 34), Vector3.new(-6, 15, -8), RGB(200, 220, 120), 0.55, 7, 2, -0.5, 0.1 }, -- 11: laurel leaves falling
	{ "vfx_star4", 5, Vector3.new(40, 12, 30), Vector3.new(0, 8, -10), RGB(255, 220, 200), 0.35, 5, 0.4, 0, 0.3 }, -- 12: rose star motes
}

type Set = { model: Model, moves: { { m: Model, at: CFrame, drift: number, spin: number } }, glows: { BasePart }, rows: number }
local cache: { [number]: Set } = {}
local shown: Set? = nil
local shownAt = CFrame.new()
local isle: Model? = nil

-- the Day 9 isle's own landing ring and trees are out of the way while a set stands on it
local function clearIsle(hide: boolean)
	if not isle then
		return
	end
	for _, d in isle:GetChildren() do
		if d.Name == "Ring" or d.Name == "RingInner" or d.Name == "Dress" then
			for _, p in if d:IsA("BasePart") then { d } else d:GetDescendants() do
				if p:IsA("BasePart") then
					p.LocalTransparencyModifier = if hide then 1 else 0
				end
			end
		end
	end
end
local calm = false
local clock, acc = 0, 0

local function quiet(p: BasePart, shadow: boolean)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, shadow
end

local function part(parent: Instance, size: Vector3, cf: CFrame, color: Color3, material: Enum.Material?, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	quiet(p, false)
	p.Size, p.CFrame, p.Color, p.Material = size, cf, color, material or SMOOTH
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	if shape then
		p.Shape = shape
	end
	p.Parent = parent
	return p
end

-- a flat round patch: w wide, its top at y
local function disc(parent: Instance, x: number, z: number, w: number, y: number, color: Color3, material: Enum.Material?): Part
	return part(parent, Vector3.new(0.3, w, w), CFrame.new(x, y - 0.15, z) * CFrame.Angles(0, 0, math.rad(90)), color, material, Enum.PartType.Cylinder)
end

-- studs in a ring round the lying player, clear of the body along z: fn(x, z, i, angle)
local function ring(n: number, r: number, rng: Random, fn: (number, number, number, number) -> ())
	for i = 1, n do
		local a = (i - 0.5 + rng:NextNumber(-0.3, 0.3)) / n * 2 * math.pi
		local k = r + rng:NextNumber(-0.5, 0.8)
		fn(math.cos(a) * k, math.sin(a) * k * 1.15, i, a)
	end
end

local function feathers(m: Model, rng: Random, n: number, color: Color3)
	ring(n, 3.4, rng, function(x, z, i)
		part(m, Vector3.new(0.22, 0.05, 0.9), CFrame.new(x, 0.2 + 0.004 * i, z) * CFrame.Angles(math.rad(rng:NextNumber(-8, 8)), rng:NextNumber(0, 6), 0), color)
	end)
end

-- where the player lies, one per section
local BED: { (Model, any, Random) -> { BasePart }? } = {
	function(m, zone, rng)
		local g: Color3 = zone.Colors.GroundTop
		disc(m, 0, -0.6, 8.6, 0.06, g:Lerp(WHITE, 0.12))
		disc(m, 0, -0.6, 6.6, 0.11, g:Lerp(WHITE, 0.24))
		local petals = { RGB(255, 255, 255), RGB(255, 226, 90), RGB(255, 160, 205) }
		ring(14, 5, rng, function(x, z, i) -- flowers: a stalk, a head, an eye
			local h = rng:NextNumber(0.5, 0.9)
			part(m, Vector3.new(0.12, h, 0.12), CFrame.new(x, h / 2, z), RGB(86, 170, 70))
			disc(m, x, z, rng:NextNumber(0.6, 0.9), h + 0.1, petals[i % 3 + 1])
		end)
		for i = 1, 8 do -- tall grass close to the camera's right
			local x, z = 5.5 + rng:NextNumber(0, 3), 6.6 + rng:NextNumber(0, 2)
			part(m, Vector3.new(0.2, 2.2, 0.06), CFrame.new(x, 0.9, z) * CFrame.Angles(math.rad(rng:NextNumber(-14, 14)), rng:NextNumber(0, 3), math.rad(rng:NextNumber(-16, 16))), RGB(96, 186, 72):Lerp(RGB(150, 220, 90), i / 8))
		end
		feathers(m, rng, 6, WHITE)
		return nil
	end,
	function(m, _, rng)
		local puff = RGB(255, 250, 255)
		disc(m, 0, -0.6, 9, 0.09, RGB(255, 214, 240))
		ring(11, 5, rng, function(x, z, i) -- a nest of cloud puffs
			local s = rng:NextNumber(1.5, 2.6)
			part(m, Vector3.new(s, s, s), CFrame.new(x, s * 0.12, z), puff:Lerp(if i % 2 == 0 then RGB(255, 200, 235) else RGB(200, 225, 255), 0.35), nil, Enum.PartType.Ball)
		end)
		feathers(m, rng, 6, RGB(255, 235, 250))
		return nil
	end,
	function(m, _, rng)
		disc(m, 0, -0.6, 10, 0.06, RGB(96, 104, 136))
		disc(m, 0, -0.6, 7.6, 0.11, RGB(112, 150, 122)) -- moss
		local glow = {}
		for i = 1, 5 do -- cracks with light in them
			local a = i / 5 * 2 * math.pi + 0.4
			local c = part(m, Vector3.new(0.14, 0.06, rng:NextNumber(2, 3.2)), CFrame.new(math.cos(a) * 4.4, 0.1, math.sin(a) * 4.4) * CFrame.Angles(0, -a + math.pi / 2 + rng:NextNumber(-0.3, 0.3), 0), RGB(120, 225, 255), NEON)
			table.insert(glow, c)
		end
		ring(8, 5.4, rng, function(x, z)
			local s = rng:NextNumber(0.6, 1.4)
			part(m, Vector3.new(s, s * 0.8, s), CFrame.new(x, s * 0.25, z) * CFrame.Angles(rng:NextNumber(-0.3, 0.3), rng:NextNumber(0, 3), 0), RGB(78, 82, 108))
		end)
		feathers(m, rng, 5, RGB(230, 235, 250))
		return glow
	end,
	function(m)
		local deck = RGB(70, 80, 108)
		part(m, Vector3.new(13, 0.24, 13), CFrame.new(0, 0, -0.6), deck)
		part(m, Vector3.new(13, 0.2, 13), CFrame.new(0, 0, -0.6) * CFrame.Angles(0, math.rad(45), 0), deck:Lerp(BLACK, 0.12))
		local rim = disc(m, 0, -0.6, 9.4, 0.16, RGB(90, 230, 255), NEON)
		disc(m, 0, -0.6, 8.9, 0.2, deck:Lerp(WHITE, 0.12))
		part(m, Vector3.new(4, 0.1, 5.4), CFrame.new(0.3, 0.22, -0.8) * CFrame.Angles(0, 0.12, 0), RGB(255, 205, 90)) -- the gold foil blanket
		for _, x in { -6, 0, 6 } do -- a railing behind the camera's feet
			part(m, Vector3.new(0.35, 2.4, 0.35), CFrame.new(x, 1.2, 10), RGB(210, 220, 240))
		end
		part(m, Vector3.new(12.4, 0.3, 0.3), CFrame.new(0, 2.3, 10), RGB(235, 240, 250))
		return { rim }
	end,
	function(m, zone, rng)
		local g: Color3 = zone.Colors.GroundTop
		disc(m, 0, -0.6, 9.6, 0.06, g:Lerp(BLACK, 0.18))
		disc(m, 0, -0.6, 7.2, 0.11, g:Lerp(WHITE, 0.12))
		ring(13, 5.6, rng, function(x, z) -- the crater's rim
			local s = rng:NextNumber(1, 2)
			part(m, Vector3.new(s, s * 0.8, s * 0.9), CFrame.new(x, s * 0.2, z) * CFrame.Angles(rng:NextNumber(-0.25, 0.25), rng:NextNumber(0, 3), rng:NextNumber(-0.25, 0.25)), RGB(176, 180, 196):Lerp(RGB(128, 132, 152), rng:NextNumber()))
		end)
		return nil
	end,
	function(m, _, rng)
		disc(m, 0, -0.6, 9.4, 0.06, RGB(96, 60, 160))
		local glow = disc(m, 0, -0.6, 7.4, 0.11, RGB(255, 110, 225), NEON)
		glow.Transparency = 0.55
		ring(12, 5.4, rng, function(x, z, i, a) -- crystals leaning outward
			local h = rng:NextNumber(0.9, 2.2)
			part(m, Vector3.new(0.5, h, 0.5), CFrame.new(x, h * 0.4, z) * CFrame.Angles(0, -a, 0) * CFrame.Angles(0, 0, math.rad(-16)) * CFrame.Angles(0, 0.8, 0), if i % 3 == 0 then RGB(120, 240, 255) else RGB(214, 130, 255), if i % 3 == 0 then NEON else SMOOTH)
		end)
		return { glow }
	end,
	function(m, _, rng) -- 7 Mars Magma Core: basalt with lava in its cracks
		disc(m, 0, -0.6, 10, 0.06, RGB(58, 40, 44))
		disc(m, 0, -0.6, 7.6, 0.11, RGB(80, 52, 50))
		local glow = {}
		for i = 1, 6 do
			local a = i / 6 * 2 * math.pi + 0.3
			local c = part(m, Vector3.new(0.16, 0.06, rng:NextNumber(2, 3.4)), CFrame.new(math.cos(a) * 4.6, 0.1, math.sin(a) * 4.6) * CFrame.Angles(0, -a + math.pi / 2 + rng:NextNumber(-0.3, 0.3), 0), RGB(255, 120, 40), NEON)
			table.insert(glow, c)
		end
		ring(9, 5.6, rng, function(x, z)
			local s = rng:NextNumber(0.7, 1.6)
			part(m, Vector3.new(s, s * 0.8, s), CFrame.new(x, s * 0.25, z) * CFrame.Angles(rng:NextNumber(-0.3, 0.3), rng:NextNumber(0, 3), 0), RGB(66, 44, 46):Lerp(RGB(110, 60, 50), rng:NextNumber()))
		end)
		return glow
	end,
	function(m, _, rng) -- 8 Saturnian Ice Rings: an ice floe with a gold ring round the bed
		disc(m, 0, -0.6, 9.6, 0.06, RGB(170, 215, 245))
		disc(m, 0, -0.6, 7.4, 0.11, RGB(225, 242, 255))
		local rim = disc(m, 0, -0.6, 8.4, 0.16, RGB(255, 210, 90), NEON)
		rim.Transparency = 0.35
		disc(m, 0, -0.6, 8.0, 0.2, RGB(225, 242, 255))
		ring(12, 5.4, rng, function(x, z, i, a) -- ice shards leaning outward
			local h = rng:NextNumber(0.8, 2)
			part(m, Vector3.new(0.5, h, 0.5), CFrame.new(x, h * 0.4, z) * CFrame.Angles(0, -a, 0) * CFrame.Angles(0, 0, math.rad(-14)) * CFrame.Angles(0, 0.8, 0), if i % 4 == 0 then RGB(140, 235, 255) else RGB(205, 238, 255), if i % 4 == 0 then NEON else SMOOTH)
		end)
		return { rim }
	end,
	function(m) -- 9 Cyber Mothership: a hangar deck with a neon rim
		local deck = RGB(44, 44, 62)
		part(m, Vector3.new(13, 0.24, 13), CFrame.new(0, 0, -0.6), deck)
		part(m, Vector3.new(13, 0.2, 13), CFrame.new(0, 0, -0.6) * CFrame.Angles(0, math.rad(45), 0), deck:Lerp(BLACK, 0.15))
		local rim = disc(m, 0, -0.6, 9.4, 0.16, RGB(90, 255, 150), NEON)
		disc(m, 0, -0.6, 8.9, 0.2, deck:Lerp(WHITE, 0.1))
		local glow = { rim }
		for _, x in { -3.5, 3.5 } do -- violet light strips either side of the bed
			table.insert(glow, part(m, Vector3.new(0.3, 0.08, 6), CFrame.new(x, 0.3, -0.6), RGB(170, 90, 255), NEON))
		end
		return glow
	end,
	function(m, _, rng) -- 10 Event Horizon (Day 17): a hull plate at the rim, amber cracks, weightless rubble
		disc(m, 0, -0.6, 10, 0.06, RGB(24, 18, 40))
		disc(m, 0, -0.6, 7.6, 0.11, RGB(40, 32, 62))
		local rim = disc(m, 0, -0.6, 8.6, 0.16, RGB(255, 184, 64), NEON)
		rim.Transparency = 0.35
		disc(m, 0, -0.6, 8.2, 0.2, RGB(40, 32, 62))
		local glow = { rim }
		for i = 1, 6 do
			local a = i / 6 * 2 * math.pi + 0.3
			table.insert(glow, part(m, Vector3.new(0.16, 0.06, rng:NextNumber(2, 3.4)), CFrame.new(math.cos(a) * 4.6, 0.25, math.sin(a) * 4.6) * CFrame.Angles(0, -a + math.pi / 2 + rng:NextNumber(-0.3, 0.3), 0), RGB(255, 170, 70), NEON))
		end
		ring(9, 5.8, rng, function(x, z)
			local s = rng:NextNumber(0.5, 1.1)
			part(m, Vector3.one * s, CFrame.new(x, rng:NextNumber(0.3, 0.9) + s / 2, z) * CFrame.Angles(rng:NextNumber(0, 3), rng:NextNumber(0, 3), rng:NextNumber(0, 3)), RGB(46, 36, 70):Lerp(RGB(90, 70, 120), rng:NextNumber()))
		end)
		return glow
	end,
	function(m, _, rng) -- 11 Mount Olympus: a marble dais with a gold inlay, a laurel wreath and white feathers
		disc(m, 0, -0.6, 9.6, 0.06, RGB(244, 240, 230))
		disc(m, 0, -0.6, 7.4, 0.11, RGB(255, 248, 228))
		local rim = disc(m, 0, -0.6, 8.4, 0.16, RGB(255, 206, 70), NEON)
		rim.Transparency = 0.35
		disc(m, 0, -0.6, 8.0, 0.2, RGB(255, 248, 228))
		ring(14, 5.2, rng, function(x, z, _, a) -- laurel leaves
			part(m, Vector3.new(0.5, 0.08, 1.1), CFrame.new(x, 0.25, z) * CFrame.Angles(0, -a + 0.6, 0), RGB(150, 190, 80):Lerp(RGB(200, 225, 110), rng:NextNumber()))
		end)
		feathers(m, rng, 6, RGB(255, 255, 250))
		return { rim }
	end,
	function(m, _, rng) -- 12 Astral Pantheon: a star-chart plate, one constellation round the body, glass prisms on the rim
		disc(m, 0, -0.6, 9.6, 0.06, RGB(14, 64, 84))
		disc(m, 0, -0.6, 7.4, 0.11, RGB(24, 84, 104))
		local rim = disc(m, 0, -0.6, 8.4, 0.16, RGB(255, 170, 140), NEON)
		rim.Transparency = 0.35
		disc(m, 0, -0.6, 8.0, 0.2, RGB(24, 84, 104))
		local glow = { rim }
		local stars = { { -3, -3.2 }, { -1.6, -3.8 }, { 0.4, -3.4 }, { 2.4, -3.9 }, { 3.2, -2 }, { 3.4, 0.6 }, { 2.6, 2.6 } }
		for i, p in stars do
			table.insert(glow, part(m, Vector3.one * 0.32, CFrame.new(p[1], 0.28, p[2]), WHITE, NEON, Enum.PartType.Ball))
			local q = stars[i + 1]
			if q then
				local a, b = Vector3.new(p[1], 0.25, p[2]), Vector3.new(q[1], 0.25, q[2])
				part(m, Vector3.new(0.07, 0.05, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b), RGB(230, 245, 255), NEON)
			end
		end
		for i = 1, 12 do
			local a = i / 12 * 2 * math.pi
			part(m, Vector3.new(0.3, rng:NextNumber(0.6, 1), 0.3), CFrame.new(math.cos(a) * 4.9, 0.4, math.sin(a) * 5.4) * CFrame.Angles(0, a, 0), RGB(200, 236, 236), Enum.Material.Glass).Transparency = 0.3
		end
		return glow
	end,
}

local function place(set: Set, assets: Instance, row: Row)
	local src = assets:FindFirstChild(row[1], true)
	if not (src and (src:IsA("Model") or src:IsA("BasePart"))) then
		return
	end
	local model: Model
	local c = src:Clone()
	if c:IsA("Model") then
		model = c
	else
		model = Instance.new("Model")
		c.Parent = model
	end
	model:ScaleTo(model:GetScale() * row[6])
	model:PivotTo(CFrame.Angles(0, math.rad(row[5]), 0))
	local box, size = model:GetBoundingBox()
	local kind = row[7]
	local y = if kind == "g" then row[3] - 0.1 + size.Y / 2 elseif kind == "w" then row[3] - size.Y / 2 else row[3]
	model:PivotTo(CFrame.new(Vector3.new(row[2], y, row[4]) - box.Position) * model:GetPivot())
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") then
			quiet(p, kind == "g" and size.Y > 2)
		elseif p:IsA("Light") then
			p.Enabled = false -- far from the hub a light takes seconds to fade in
		end
	end
	model.Name = row[1]
	model.Parent = set.model
	if row[8] or row[1] == "ArmillaryRing" then
		table.insert(set.moves, { m = model, at = model:GetPivot(), drift = row[8] or 0, spin = if row[8] then 0 else math.rad(3) })
	end
end

local function build(id: number, yield: boolean): Set
	local old = cache[id]
	if old then
		return old
	end
	local zone = ZonesConfig.List[id]
	local m = Instance.new("Model")
	m.Name = "WakeSet"
	local set: Set = { model = m, moves = {}, glows = {}, rows = 0 }
	set.glows = (BED[id] or BED[1])(m, zone, Random.new(4200 + id)) or {}
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	if assets then
		local rows = table.clone(DRESS[id] or {})
		for _, h in HORIZON do
			table.insert(rows, { WALLS[id], h[1], h[3], h[2], math.deg(math.atan2(h[1], h[2])), h[4], "w" }) -- its front (-Z) looks at the player
		end
		for i, row in rows do
			if yield and i % 5 == 0 then
				task.wait()
			end
			place(set, assets, row)
		end
	end
	local a = AMBIENT[id]
	local tex = if a and okIds and type(UIAssetIds) == "table" then UIAssetIds[a[1]] else nil
	if tex then
		local box = part(m, a[3], CFrame.new(a[4]), WHITE)
		box.Name = "Ambient"
		box.Transparency = 1
		local e = Instance.new("ParticleEmitter")
		e.Texture = tex
		e.Rate = a[2]
		e.Color = ColorSequence.new(a[5])
		e.Size = NumberSequence.new(a[6])
		e.Lifetime = NumberRange.new(a[7] * 0.7, a[7])
		e.Speed = NumberRange.new(a[8] * 0.6, a[8])
		e.Acceleration = Vector3.new(0, a[9], 0)
		e.EmissionDirection = if a[9] > 0 then Enum.NormalId.Top else Enum.NormalId.Bottom
		e.SpreadAngle = if a[1] == "vfx_raindrop" then Vector2.new(0, 0) else Vector2.new(35, 35)
		e.RotSpeed = if a[1] == "vfx_petal" then NumberRange.new(-60, 60) else NumberRange.new(0)
		e.Rotation = if a[1] == "vfx_raindrop" then NumberRange.new(0) else NumberRange.new(0, 360)
		e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.15, a[10]), NumberSequenceKeypoint.new(0.8, a[10]), NumberSequenceKeypoint.new(1, 1) })
		e.LightEmission = if id >= 4 then 0.7 else 0.1
		if string.sub(a[1], -3) == "_fb" then
			e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
			e.FlipbookMode = Enum.ParticleFlipbookMode.Loop
			e.FlipbookFramerate = NumberRange.new(12)
		end
		e.Parent = box
	end
	m.WorldPivot = CFrame.new()
	if cache[id] then -- built by somebody else while this one waited
		m:Destroy()
		return cache[id]
	end
	cache[id] = set
	return set
end

local function clampId(zoneId: number): number
	return math.clamp(math.floor(zoneId), 1, #DRESS)
end

local blocks: { { cf: CFrame, half: Vector3, parts: { BasePart }, a: number } } = {}

function M.Prepare(zoneId: number)
	task.spawn(build, clampId(zoneId), true)
end

function M.Show(zoneId: number, cf: CFrame, reduced: boolean): Model
	M.Hide()
	local id = clampId(zoneId)
	local set = build(id, false)
	isle = LandingGround.Show(id, cf.Position, cf.LookVector)
	clearIsle(true)
	set.model:PivotTo(cf)
	set.model.Parent = workspace
	shown, shownAt, calm, clock, acc = set, cf, reduced, 0, 0
	local drifting: { [Instance]: boolean } = {}
	for _, v in set.moves do
		drifting[v.m] = true
	end
	for _, c in set.model:GetChildren() do
		local box: CFrame?, size = nil, Vector3.zero
		if c:IsA("Model") then
			box, size = c:GetBoundingBox()
		elseif c:IsA("BasePart") then
			box, size = c.CFrame, c.Size
		end
		if box and not drifting[c] and size.Y > 1.5 then
			local parts: { BasePart } = if c:IsA("BasePart") then { c } else {}
			for _, d in c:GetDescendants() do
				if d:IsA("BasePart") then
					table.insert(parts, d)
				end
			end
			table.insert(blocks, { cf = box, half = size / 2 + Vector3.one * 0.5, parts = parts, a = 0 })
		end
	end
	return set.model
end

function M.Step(dt: number)
	local set = shown
	if not set or calm then
		return
	end
	clock += dt
	acc += dt
	if acc < 1 / 15 then
		return
	end
	acc = 0
	for _, v in set.moves do
		v.m:PivotTo(shownAt * CFrame.new(v.drift * clock, 0, 0) * v.at * CFrame.Angles(0, 0, v.spin * clock))
	end
	for _, p in set.glows do
		p.Transparency = 0.35 + 0.25 * math.sin(clock * math.pi)
	end
end

-- props in the way: every standing prop whose box a line from `eye` to one of `points` passes through fades out, and back
-- in when the way is free (dt = 1 does it at once). Flat things on the ground stay.
function M.Clear(eye: Vector3, points: { Vector3 }, dt: number)
	for _, b in blocks do
		local o = b.cf:PointToObjectSpace(eye)
		local hit = false
		for _, p in points do
			local d = b.cf:PointToObjectSpace(p) - o
			local t0, t1 = 0, 0.94
			for _, axis in { "X", "Y", "Z" } do
				local oa, da, h = (o :: any)[axis], (d :: any)[axis], (b.half :: any)[axis]
				if math.abs(da) < 1e-4 then
					if math.abs(oa) > h then
						t1 = -1
					end
				else
					local a1, a2 = (-h - oa) / da, (h - oa) / da
					t0, t1 = math.max(t0, math.min(a1, a2)), math.min(t1, math.max(a1, a2))
				end
			end
			if t0 <= t1 then
				hit = true
				break
			end
		end
		local a = math.clamp(b.a + (if hit then dt else -dt) * 7, 0, 1)
		if a ~= b.a then
			b.a = a
			for _, p in b.parts do
				p.LocalTransparencyModifier = a
			end
		end
	end
end

function M.Hide()
	for _, b in blocks do
		if b.a > 0 then
			for _, p in b.parts do
				p.LocalTransparencyModifier = 0
			end
		end
	end
	blocks = {}
	local set = shown
	if set then
		set.model.Parent = nil
		for _, v in set.moves do
			v.m:PivotTo(set.model:GetPivot() * v.at)
		end
		shown = nil
		clearIsle(false)
		isle = nil
		LandingGround.Hide()
	end
end

-- Studio only (tools/wake_sets_probe.py): the player attribute QAWakeSet = <zone> shows that set at the player's own spot
function M.QA(player: Player, spot: (number) -> CFrame)
	player:GetAttributeChangedSignal("QAWakeSet"):Connect(function()
		local z = tonumber(player:GetAttribute("QAWakeSet")) or 0
		if z < 1 then
			M.Hide()
		else
			M.Show(z, spot(tonumber(player:GetAttribute("AssignedPlotIndex")) or 1), false)
		end
	end)
end

return M
