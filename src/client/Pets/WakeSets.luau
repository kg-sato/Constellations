--!strict
-- WakeSets (2026-12-21, docs/FILM_PLAN.md film 1): the plain the player and the three storm clouds crash onto, one per
-- section: 760 studs of its stud ground with terraces, its props out to the edge, a cloud sea below and its own walls on the
-- horizon. The crater is a real hole (44 x 40, a stud and a half of torn ground round it) under a lid that goes at the
-- impact. Client-local, kept until another section's is shown; anchored, no collision, no query.
-- Set frame: origin = the crater's floor where the player lies, -Z = away from the camera, +X = camera right (the clouds).
--   Spot(plot)                 where a player's film stands: its own height, as the real character goes there too
--   Prepare(zoneId)            builds the section's plain over a few frames (while the player stalls)
--   Show(zoneId, cf, reduced)  puts it at cf (cf.LookVector = the set's -Z), whole ground
--   Visible(on)                out of the picture and back, while the film is in the clouds
--   Landmark()                 a copy of what the section is known by (the first of its sky things)
--   Crater(on)                 the impact: the lid gone, the torn slabs up
--   Step(dt)                   drifting clouds; 15 times a second
--   Clear(eye, points, dt)     props between the camera and whoever it looks at fade out
--   Site()                     in set space: { Clouds = 3 x Vector3, CloudSize, Player, Pick / PickAim = the pick's camera, Fov = its lens,
--                              Cover = the ground's 3 colours (dust, debris) }
--   Hide()
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ZonesConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig") :: ModuleScript) :: any
local CutsceneArt = require((script.Parent :: Instance):WaitForChild("CutsceneArt", 10) :: ModuleScript) :: any
local BlockFx = require((script.Parent :: Instance):WaitForChild("BlockFx", 10) :: ModuleScript) :: any
local okIds, UIAssetIds = pcall(function()
	return require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UIAssetIds", 5) :: ModuleScript) :: any
end)

local M = {}

local RGB = Color3.fromRGB
local WHITE, BLACK = Color3.new(1, 1, 1), Color3.new(0, 0, 0)
local STUDS = "rbxassetid://97279848475391" -- StudTile (assets/uploads.json): the hub floor's studs, tinted by the part
local HALF = 380 -- the plain reaches this far each way
local TOP = 2.4 -- its ground over the crater's floor (y 0)
local HOLE = { x0 = -18, x1 = 26, z0 = -16, z1 = 24 } -- the crater; the pick's camera stands inside its near edge

-- per section: the props that stand on the ground { asset, its size there }, and what hangs in the sky
-- { asset, x, y (its middle), z, yaw, scale, drift = studs a second along x }
type Row = { any }
local DRESS: { { { Row } } } = {
	{ -- 1 Breeze Valley: a meadow hilltop
		{ { "VoxTree", 1.5 }, { "VoxTreePink", 1.4 }, { "Hedge", 1 }, { "Planter", 1 } },
		{ { "VoxIslandBig", -140, 70, -220, 30, 1.5 }, { "VoxIsland", 125, 95, -190, 200, 1.2 }, { "Puff1", -108, 58, -150, 10, 1.8, 0.8 }, { "Bank", 66, 92, -190, -14, 0.44, 0.8 }, { "Puff1", 104, 48, -90, -40, 1.3, 1 }, { "Puff1", -128, 112, -60, 60, 1.5, 1 } },
	},
	{ -- 2 Rainbow Cloudlands: a cloud garden
		{ { "VoxTreePink", 1.5 }, { "VoxTree", 1.4 }, { "Puff1", 0.5 }, { "WispyRibbon", 0.4 } },
		{ { "RainbowArch", 0, 46, -240, 0, 1.3 }, { "StarRing", -70, 110, -160, 20, 1.6 }, { "StarRing", 85, 130, -190, -30, 1.3 }, { "Puff1", -108, 44, -130, 10, 1.9, 0.8 }, { "Puff1", 78, 60, -130, -20, 2.06, 1 }, { "Bank", 80, 104, -230, -14, 0.5, 0.8 } },
	},
	{ -- 3 Thunder Spire: a storm ledge
		{ { "LightningMonolith", 0.5 }, { "TeslaCoil", 0.42 }, { "BasaltSpire", 0.65 } },
		{ { "StormCitadel", 95, 60, -210, -25, 2.4 }, { "StormIsle", -120, 65, -190, 30, 1.8 }, { "Puff1", -118, 100, -140, 10, 2.26, 1 }, { "Bank", 66, 118, -190, -14, 0.56, 1 }, { "Puff1", 110, 80, -100, -40, 1.88, 1.4 } },
	},
	{ -- 4 Starlight Orbit: a station deck
		{ { "StationModule", 0.6 }, { "OrbitBeacon", 0.65 }, { "LampPost", 1.2 }, { "Crates", 0.9 } },
		{ { "FacetedPlanet", -150, 110, -380, 20, 5 }, { "TrussRing", 20, 70, -280, 12, 1.2 }, { "StarRing", 90, 120, -170, 0, 1.5 }, { "StarRing", -60, 140, -150, 40, 1.1 } },
	},
	{ -- 5 Lunar Crater: the crater floor
		{ { "RuinPillar", 0.75 }, { "MoonTempleArch", 0.75 }, { "LunarAsteroid", 0.45 } },
		{ { "FacetedPlanet", 120, 150, -400, -20, 5.5 }, { "LunarAsteroid", -70, 70, -130, 10, 1.4, 0.5 }, { "LunarAsteroid", 60, 95, -160, 50, 1.8, 0.5 }, { "LunarAsteroid", -120, 120, -200, 80, 2.2, 0.5 }, { "CrystalComet", -30, 130, -190, 70, 1.6 } },
	},
	{ -- 6 Zodiac Nebula: a crystal garden
		{ { "CrystalPagoda", 0.6 }, { "GalaxyMonolith", 0.45 }, { "CryoShard", 0.7 } },
		{ { "ArmillaryRing", 0, 80, -290, 0, 1.1 }, { "SkyTemple", -140, 70, -230, 30, 1.5 }, { "VoidRift", 130, 100, -220, -30, 2.4 }, { "CrystalComet", 60, 120, -170, -60, 1.6 } },
	},
	{ -- 7 Mars Magma Core (Day 16): a basalt shelf over the lava
		{ { "BasaltSpire", 0.75 }, { "LunarAsteroid", 0.5 } },
		{ { "VolcanoMega", 120, 60, -320, -25, 1.6 }, { "MagmaIsle", -110, 75, -200, 30, 1.4 }, { "LunarAsteroid", -70, 70, -130, 10, 1.6, 0.5 }, { "LunarAsteroid", 60, 95, -160, 50, 2, 0.5 }, { "LunarAsteroid", -120, 120, -200, 80, 2.4, 0.5 } },
	},
	{ -- 8 Saturnian Ice Rings: an ice floe under the ring
		{ { "CryoShard", 0.9 } },
		{ { "SaturnGiant", -130, 130, -420, 15, 2.4 }, { "RingHighway", 40, 90, -260, 70, 1.4 }, { "CrystalComet", 80, 120, -170, -60, 1.8 }, { "CrystalComet", -70, 110, -150, 40, 1.4 } },
	},
	{ -- 9 Cyber Mothership: the hangar deck
		{ { "StationModule", 0.6 }, { "OrbitBeacon", 0.65 }, { "LampPost", 1.2 }, { "Crates", 0.9 } },
		{ { "Mothership", 0, 130, -380, 0, 1.8 }, { "UfoSaucer", 110, 90, -200, -20, 1.4 }, { "BeamRing", -90, 70, -230, 20, 1.2 }, { "StarRing", -80, 120, -170, 30, 1.4 }, { "StarRing", 70, 140, -150, -40, 1.1 } },
	},
	{ -- 10 Event Horizon (Day 17): a slab of broken hull drifting at the rim
		{ { "WreckShard", 0.75 }, { "StretchRock", 0.5 }, { "PhotonOrb", 0.3 } },
		{ { "BlackHoleMega", 0, 150, -420, 0, 2.2 }, { "LensRing", -110, 90, -230, 25, 1.4 }, { "LensRing", 120, 70, -260, -30, 1.1 }, { "StretchRock", -70, 70, -130, 10, 1.6, 0.6 }, { "StretchRock", 60, 95, -160, 50, 2, 0.6 }, { "WreckShard", -120, 120, -200, 80, 2.2, 0.4 } },
	},
	{ -- 11 Mount Olympus: a temple terrace
		{ { "ColumnRow", 0.7 }, { "BoltPillar", 0.6 }, { "VoxTree", 0.9 }, { "Planter", 1 } },
		{ { "OlympusPeak", -130, 60, -340, 25, 1.7 }, { "TempleIsle", 120, 85, -210, -30, 1.5 }, { "TempleIsle", -60, 110, -180, 60, 1.1 }, { "Puff1", -112, 48, -130, 10, 1.9, 0.8 }, { "Puff1", 66, 74, -150, -20, 2.06, 1 }, { "Bank", 74, 34, -230, -14, 0.6, 0.8 } },
	},
	{ -- 12 Astral Pantheon: the star-chart floor
		{ { "GlassObelisk", 0.9 }, { "StarLantern", 0.5 } },
		{ { "PantheonDome", 0, 90, -340, 0, 1.6 }, { "SignRing", -100, 100, -220, 25, 1.4 }, { "SignRing", 110, 120, -240, -25, 1.2 }, { "StarChartDisc", -50, 60, -160, 15, 1.3 }, { "StarRing", 70, 140, -150, -40, 1.1 } },
	},
	{ -- 13 Chrono Sanctum: a sundial plaza in the dunes
		{ { "SundialStone", 0.55 }, { "FossilRib", 0.55 }, { "HourglassIsle", 0.45 } },
		{ { "GrandHourglass", 120, 110, -360, -15, 1.7 }, { "HourglassIsle", -120, 75, -210, 30, 1.4 }, { "CogRing", -60, 110, -190, 20, 1.6 }, { "CogRing", 70, 130, -210, -30, 1.2 } },
	},
	{ -- 14 World Tree: a mossy hollow on a branch
		{ { "LeafIsle", 0.5 }, { "LanternFruit", 0.5 }, { "VoxTree", 1.4 }, { "Hedge", 1 } },
		{ { "WorldTreeCrown", -140, 120, -400, 20, 1.8 }, { "BranchBridge", 40, 100, -230, 70, 1.6 }, { "BranchBridge", -70, 80, -170, -20, 1.2 }, { "VineHoop", 90, 120, -190, -30, 1.3 }, { "LanternFruit", -30, 60, -110, 0, 1.2, 0.3 }, { "LanternFruit", 50, 75, -130, 0, 1.5, 0.3 } },
	},
	{ -- 15 Starsea Lagoon: a sandbar in the lagoon
		{ { "ShellSpire", 0.65 }, { "ReefIsle", 0.45 }, { "PearlStar", 0.4 } },
		{ { "GreatPearl", 110, 120, -380, -20, 1.7 }, { "TideRing", -90, 90, -230, 20, 1.3 }, { "ReefIsle", -130, 70, -200, 30, 1.6 }, { "ReefIsle", 60, 60, -140, 50, 1.2, 0.4 }, { "TideRing", 30, 140, -190, 60, 1 } },
	},
	{ -- 16 First Light: the first island, the moment before sunrise
		{ { "DawnShard", 0.75 }, { "LightSeed", 0.45 }, { "FirstIsle", 0.4 } },
		{ { "NewbornSun", 0, 95, -340, 0, 1.5 }, { "FirstIsle", -130, 80, -210, 30, 1.5 }, { "FirstIsle", 120, 100, -190, -30, 1.2 }, { "HaloRing", 80, 130, -180, 40, 1.1 } },
	},
}
local WALLS = { "ValleyCliff", "CumulusWall", "StormWall", "OrbitHull", "CraterRim", "NebulaCrag", "MagmaCliff", "GlacierRing", "MothershipHull", "AccretionWall", "OlympusCliff", "PantheonColonnade",
	"DuneCanyon", "TrunkWall", "ReefWall", "RadiantWall" }
-- the horizon: degrees from -Z (+ = right), how high the wall's top stands over the ground. Through the gap left of the
-- middle the sky comes down to the ground
local HORIZON = { { -96, 96 }, { -64, 128 }, { -35, 84 }, { 25, 92 }, { 56, 140 }, { 90, 104 } }
local FAR, WALL_SCALE = 640, 1.9
-- hills of the section's own ground before that horizon, degrees and studs out: none in that gap
local HILLS = { { -112, 300, 1 }, { -78, 322, 1.25 }, { -44, 300, 1 }, { 32, 312, 1.1 }, { 62, 326, 1.35 }, { 92, 300, 1 }, { 122, 316, 1.2 } }
-- grass (or stones, where nothing grows) at the feet of the strikes' camera, which stands at (-47, 67) and looks up over the crater
local FOOT = { { -41.5, 60, 1.25 }, { -38, 66, 1.1 }, { -44.5, 56.5, 1.3 }, { -35, 58, 1.35 }, { -39, 53, 1.2 }, { -30, 63, 1.3 }, { -31, 51, 1.4 }, { -46, 49, 1.3 }, { -25, 56, 1.2 }, { -22, 46, 1.3 }, { -37, 43, 1.4 }, { -16, 52, 1.3 } }
local GRASS = { [1] = true, [2] = true, [6] = true, [11] = true, [14] = true }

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
	{ "vfx_dust", 5, Vector3.new(40, 1, 30), Vector3.new(0, 0.4, -8), RGB(255, 214, 140), 0.6, 6, 1.2, 0.3, 0.45 }, -- 13: sand rising
	{ "vfx_petal", 5, Vector3.new(44, 1, 34), Vector3.new(0, 16, -8), RGB(170, 255, 120), 0.55, 8, 1.6, -0.35, 0.1 }, -- 14: glowing leaves falling
	{ "vfx_star4", 5, Vector3.new(40, 1, 30), Vector3.new(0, 0.5, -8), RGB(210, 255, 245), 0.3, 6, 1, 0.25, 0.3 }, -- 15: pearl sparks rising
	{ "vfx_twinkle_fb", 6, Vector3.new(38, 14, 30), Vector3.new(0, 8, -10), RGB(255, 244, 200), 0.6, 3, 0.4, 0, 0.2 }, -- 16: dawn twinkles
}


type Set = { mark: Model?, model: Model, moves: { { m: Model, at: CFrame, drift: number, spin: number } }, blocks: { any }, lid: Model, torn: Model }
local cache: { [number]: Set } = {}
local shown: Set? = nil
local shownAt = CFrame.new()
local shownId = 1
local calm = false
local clock, acc = 0, 0

local function quiet(p: BasePart, shadow: boolean)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, shadow
end

local function block(parent: Instance, size: Vector3, cf: CFrame, color: Color3, studs: boolean, shadow: boolean?): Part
	local p = Instance.new("Part")
	quiet(p, shadow == true)
	p.Size, p.CFrame, p.Color = size, cf, color
	p.Material = if studs then Enum.Material.Plastic else Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	if studs then
		local t = Instance.new("Texture")
		t.Texture, t.Face = STUDS, Enum.NormalId.Top
		t.StudsPerTileU, t.StudsPerTileV = 4, 4
		t.Parent = p
	end
	p.Parent = parent
	return p
end

-- the section's ground: its top (toned down: the film's lenses and the bloom lift pale ground to white), its rock, its trim
local function colours(id: number): (Color3, Color3, Color3)
	local c = (ZonesConfig.List[id] or ZonesConfig.List[1]).Colors
	local top: Color3 = c.GroundTop
	local lum = 0.21 * top.R + 0.72 * top.G + 0.07 * top.B
	-- a nearly black one is lifted instead: the crash of section 10 hung in nothing (2026-12-23)
	top = if lum < 0.1 then top:Lerp(c.Accent, 0.3) else top:Lerp(BLACK, 0.12 + 0.26 * lum)
	return top, (c.GroundTrim :: Color3):Lerp(top, 0.45):Lerp(BLACK, 0.5), c.GroundTrim
end

local function assets(): Instance?
	return ReplicatedStorage:FindFirstChild("Assets")
end

-- a copy of an installed prop, `scale` times its size, turned, its bottom centre (or its middle) at `at`
local function prop(name: string, scale: number, yaw: number, at: Vector3, middle: boolean?): (Model?, Vector3)
	local from = assets()
	local src: Instance? = (CutsceneArt.FilmCloud(name)) or (from and from:FindFirstChild(name, true))
	if not (src and (src:IsA("Model") or src:IsA("BasePart"))) then
		return nil, Vector3.zero
	end
	local c = src:Clone()
	local model: Model
	if c:IsA("Model") then
		model = c
	else
		model = Instance.new("Model")
		c.Parent = model
	end
	model:ScaleTo(model:GetScale() * scale)
	model:PivotTo(CFrame.Angles(0, yaw, 0))
	local box, size = model:GetBoundingBox()
	model:PivotTo(CFrame.new(at + Vector3.new(0, if middle then 0 else size.Y / 2 - 0.1, 0) - box.Position) * model:GetPivot())
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") then
			quiet(p, false)
		elseif p:IsA("Light") then
			p.Enabled = false -- far from the hub a light takes seconds to fade in
		end
	end
	model.Name = name
	return model, size
end

local function build(id: number, yield: boolean): Set
	local old = cache[id]
	if old then
		return old
	end
	local rng = Random.new(5200 + id)
	local m = Instance.new("Model")
	m.Name = "WakeSet"
	m.WorldPivot = CFrame.new()
	local lid, torn = Instance.new("Model"), Instance.new("Model")
	lid.Name, torn.Name = "Lid", "Torn"
	lid.WorldPivot, torn.WorldPivot = CFrame.new(), CFrame.new()
	local set: Set = { mark = nil, model = m, moves = {}, blocks = {}, lid = lid, torn = torn }
	local top, rock, trim = colours(id)
	local count = 0
	local function breathe()
		count += 1
		if yield and count % 6 == 0 then
			task.wait()
		end
	end
	-- the ground round the hole: a layer of studs on rock
	local h = HOLE
	for _, r in { { -HALF, HALF, -HALF, h.z0 }, { -HALF, HALF, h.z1, HALF }, { -HALF, h.x0, h.z0, h.z1 }, { h.x1, HALF, h.z0, h.z1 } } do
		local x, z, w, d = (r[1] + r[2]) / 2, (r[3] + r[4]) / 2, r[2] - r[1], r[4] - r[3]
		block(m, Vector3.new(w, 1.2, d), CFrame.new(x, TOP - 0.6, z), top, true)
		block(m, Vector3.new(w, 60, d), CFrame.new(x, TOP - 31.2, z), rock, false)
	end
	local mid, w, d = Vector3.new((h.x0 + h.x1) / 2, 0, (h.z0 + h.z1) / 2), h.x1 - h.x0, h.z1 - h.z0
	block(m, Vector3.new(w, 4, d), CFrame.new(mid.X, -2, mid.Z), rock:Lerp(top, 0.25), true)
	block(lid, Vector3.new(w, TOP - 0.02, d), CFrame.new(mid.X, TOP / 2 + 0.01, mid.Z), top, true)
	-- the torn ground: slabs thrown up and out all round, low where the pick's camera stands
	local n = 26
	for i = 1, n do
		local a = (i + rng:NextNumber(-0.3, 0.3)) / n * 2 * math.pi
		local e = Vector3.new(math.cos(a), 0, math.sin(a))
		local at = mid + Vector3.new(e.X * (w / 2 + 1.5), 0, e.Z * (d / 2 + 1.5))
		local near = at.Z > 12 and math.abs(at.X - 1) < 15 -- behind and beside the camera
		local size = Vector3.new(rng:NextNumber(7, 11), rng:NextNumber(2.4, 3.6), rng:NextNumber(5, 8))
		local tilt = if near then 6 else rng:NextNumber(16, 38)
		local cf = CFrame.lookAt(at + Vector3.new(0, if near then 0.6 else rng:NextNumber(1.4, 2.6), 0), at + e + Vector3.new(0, if near then 0.6 else 2, 0))
		cf = CFrame.lookAt(cf.Position, cf.Position + e) * CFrame.Angles(math.rad(tilt), rng:NextNumber(-0.25, 0.25), math.rad(rng:NextNumber(-9, 9)))
		local plate = BlockFx.Piece("LandSlab" .. i % 3 + 1) -- a broken plate with its studs, torn rock under it (tools/art/landing_set.py)
		for key, q in plate or {} do
			local k = size / Vector3.new(9, 3, 6.5)
			quiet(q.p, true)
			q.p.Size, q.p.CFrame = q.size * k, cf * CFrame.new(q.off * k)
			q.p.Color = if key == "TintTop" then top:Lerp(if i % 2 == 0 then BLACK else WHITE, 0.08) else rock:Lerp(top, 0.25)
			q.p.Parent = torn
		end
		if not plate then
			block(torn, size, cf, if i % 3 == 0 then rock:Lerp(top, 0.2) else top:Lerp(if i % 2 == 0 then BLACK else WHITE, 0.08), i % 3 ~= 0, true)
		end
	end
	for i = 1, 14 do -- loose stones on the crater's floor and its rim
		local a = rng:NextNumber(0, 2 * math.pi)
		local at = mid + Vector3.new(math.cos(a) * rng:NextNumber(0.72, 0.92) * w / 2, 0, math.sin(a) * rng:NextNumber(0.72, 0.92) * d / 2)
		if not (at.Z > 6 and math.abs(at.X - 1) < 12) then
			local s = rng:NextNumber(0.8, 2.2)
			block(torn, Vector3.new(s * 1.3, s, s), CFrame.new(at + Vector3.new(0, s * 0.35, 0)) * CFrame.Angles(rng:NextNumber(-0.4, 0.4), rng:NextNumber(0, 6), rng:NextNumber(-0.4, 0.4)), if i % 2 == 0 then rock else top, false, true)
		end
	end
	-- the crater's floor is broken too, never one plain sheet: low plates split outward from where the player hit, crumbs between
	-- them; none higher than a shoe and none where the player stands (Site().Player)
	local chip = Random.new(900 + id) -- its own dice: the plain's props stay where they are
	for i = 1, 26 do
		local a, r = i * 2.399, 4.5 + 15 * math.sqrt(i / 26)
		local e = Vector3.new(math.cos(a), 0, math.sin(a))
		local at = Vector3.new(1 + e.X * r * 1.1, 0, 2 + e.Z * r)
		if at.X > h.x0 + 3 and at.X < h.x1 - 3 and at.Z > h.z0 + 3 and at.Z < h.z1 - 3 and Vector2.new(at.X + 4.3, at.Z - 7.5).Magnitude > 4.5 then
			local size = Vector3.new(chip:NextNumber(2.2, 4.2), 0.7, chip:NextNumber(3, 5.6))
			local cf = CFrame.lookAt(at, at - e) * CFrame.Angles(math.rad(chip:NextNumber(4, 7)), chip:NextNumber(-0.3, 0.3), math.rad(chip:NextNumber(-3, 3))) * CFrame.new(0, -0.18, 0)
			block(torn, size, cf, ({ top, rock:Lerp(BLACK, 0.18), rock:Lerp(top, 0.6) })[i % 3 + 1], true, true)
			local s = chip:NextNumber(0.3, 0.7)
			block(torn, Vector3.new(1.3, 0.8, 1) * s, CFrame.new(at + e:Cross(Vector3.yAxis) * chip:NextNumber(2.2, 3) + Vector3.new(0, 0.25 * s, 0)) * CFrame.Angles(0.3, i, 0.2), if i % 2 == 0 then rock else top, false, true)
		end
	end
	lid.Parent, torn.Parent = m, m
	-- the ground is not one plain sheet: raised plates of it, each on a darker kerb that shows as its edge (2026-12-29: level with the ground
	-- they looked like see-through sheets of paper). No two of them lie over each other
	local laid: { Vector3 } = {}
	for i = 1, 40 do
		local wide, deep = 4 * chip:NextInteger(4, 8), 4 * chip:NextInteger(4, 7) -- whole studs
		local reach = 0.5 * math.sqrt(wide * wide + deep * deep) + 3
		local a, r = i * 2.399 + 1, 46 + reach + 240 * (i / 40) ^ 0.9
		local at = Vector3.new(4 + math.sin(a) * r, reach, 4 - math.cos(a) * r)
		local free = #laid < 18
		for _, q in laid do
			free = free and Vector2.new(at.X - q.X, at.Z - q.Z).Magnitude > reach + q.Y
		end
		if free then
			table.insert(laid, at)
			local cf, tone = CFrame.new(at.X, TOP, at.Z) * CFrame.Angles(0, math.rad(15 * chip:NextInteger(-1, 1)), 0), top:Lerp(if i % 2 == 0 then BLACK else WHITE, 0.06)
			block(m, Vector3.new(wide + 2.4, 2, deep + 2.4), cf * CFrame.new(0, -0.65, 0), rock:Lerp(top, 0.45), false)
			block(m, Vector3.new(wide, 2, deep), cf * CFrame.new(0, -0.1, 0), tone, true, true)
		end
	end
	-- free of the pick's and the comet shot's cameras (FallFilm), and of what they look at
	local function free(x: number, z: number, r: number): boolean
		local toLine = math.sqrt(math.max(math.abs(x - 2) - 13, 0) ^ 2 + math.max(-30 - z, z - 46, 0) ^ 2)
		local eye, sight = Vector2.new(-145, 208), Vector2.new(147, -204) -- the comet shot's camera and its line to the crater
		local from = Vector2.new(x, z) - eye
		local toSight = (from - sight * math.clamp(from:Dot(sight) / sight:Dot(sight), 0, 1)).Magnitude
		return toLine > r and from.Magnitude > r + 26 and toSight > r + 13
	end
	-- terraces: broad steps of the same ground, higher toward the edge
	for i = 1, 15 do
		local a, r = i * 2.399 + rng:NextNumber(-0.3, 0.3), 95 + 255 * (i / 15) ^ 0.8
		local x, z = math.sin(a) * r, -math.cos(a) * r
		local wide, deep, tall = rng:NextNumber(46, 120), rng:NextNumber(40, 96), rng:NextNumber(4, 9) * (0.6 + r / 200)
		if free(x, z, 0.6 * math.max(wide, deep)) and Vector2.new(x, z).Magnitude > 0.6 * math.max(wide, deep) + 30 then
			local tone = top:Lerp(if i % 2 == 0 then BLACK else WHITE, rng:NextNumber(0.03, 0.1))
			local cf = CFrame.new(x, TOP, z) * CFrame.Angles(0, math.rad(rng:NextInteger(-2, 2) * 15), 0)
			block(m, Vector3.new(wide, tall, deep), cf * CFrame.new(0, tall / 2 - 0.5, 0), tone, true)
			if i % 3 ~= 0 then
				local t2 = tall * 0.7
				block(m, Vector3.new(wide * 0.62, t2, deep * 0.6), cf * CFrame.new(wide * 0.1, tall + t2 / 2 - 0.6, -deep * 0.08), tone:Lerp(WHITE, 0.07), true)
			end
		end
		breathe()
	end
	-- the section's props, larger the farther out they stand
	local ground, sky = DRESS[id][1], DRESS[id][2]
	for i = 1, 40 do
		local row = ground[(i - 1) % #ground + 1]
		local r = 30 + 320 * (i / 40) ^ 1.25
		local a = i * 2.399 + 0.6 + rng:NextNumber(-0.25, 0.25)
		local x, z = math.sin(a) * r, -math.cos(a) * r
		if row[1] == "ColumnRow" and z > 60 and r < 95 then -- to the right of the crash's lens: its fallen capital filled a third of the blast's picture (2026-12-23)
			x, z = x + 17, z + 8
		end
		local k = row[2] * (0.85 + 1.9 * (r / 350)) * rng:NextNumber(0.85, 1.2)
		if free(x, z, 6 * k) then
			local model, size = prop(row[1], k, rng:NextInteger(0, 7) * math.pi / 4, Vector3.new(x, TOP, z))
			if model then
				model.Parent = m
				if r < 95 then -- these may stand between a camera and the player: Clear fades them
					local parts: { BasePart } = {}
					for _, p in model:GetDescendants() do
						if p:IsA("BasePart") then
							p.CastShadow = true
							table.insert(parts, p)
						end
					end
					table.insert(set.blocks, { cf = CFrame.new(x, TOP + size.Y / 2, z), half = size / 2 + Vector3.one * 0.5, parts = parts, a = 0 })
				end
			end
		end
		breathe()
	end
	for i, row in sky do
		local model = prop(row[1], row[6] * 1.5, math.rad(row[5]), Vector3.new(row[2] * 1.5, row[3] * 1.35, row[4] * 1.5), true)
		if model then
			model.Parent = m
			if i == 1 then
				set.mark = model
			end
			if row[7] or row[1] == "ArmillaryRing" then
				table.insert(set.moves, { m = model, at = model:GetPivot(), drift = row[7] or 0, spin = if row[7] then 0 else math.rad(3) })
			end
		end
		breathe()
	end
	for _, q in HORIZON do
		local a = math.rad(q[1])
		local dir = Vector3.new(math.sin(a), 0, -math.cos(a))
		local wall, size = prop(WALLS[id], WALL_SCALE, -a + math.pi, dir * FAR, true) -- its front (-Z) looks at the player
		if wall then
			wall:PivotTo(CFrame.new(0, TOP + q[2] - size.Y / 2, 0) * wall:GetPivot())
			wall.Parent = m
		end
		breathe()
	end
	local function stand(name: string, k: number, color: Color3, cf: CFrame): BasePart? -- a piece of the films' props, its foot at cf
		local src, off = CutsceneArt.FilmCloud(name)
		if not src then
			return nil
		end
		local p = src:Clone()
		quiet(p, false)
		p.Size, p.Color, p.CFrame, p.Parent = src.Size * k, color, cf * CFrame.new(off * k), m
		return p
	end
	for i, q in HILLS do
		local a = math.rad(q[1])
		stand(if i % 2 == 0 then "Hill1" else "Hill2", q[3], top:Lerp(if i % 2 == 0 then WHITE else BLACK, 0.06 + 0.03 * (i % 3)), CFrame.new(math.sin(a) * q[2], TOP - 1, -math.cos(a) * q[2]) * CFrame.Angles(0, -a + math.pi, 0))
	end
	local tufts = {}
	for i, q in FOOT do
		tufts[i] = q
	end
	for i = 1, 26 do -- and round the crater
		local a, r = i * 2.399, 27 + 34 * chip:NextNumber()
		local x, z = 3 + math.sin(a) * r * 1.1, 3 - math.cos(a) * r
		if not (z > 12 and math.abs(x - 1) < 16) then
			table.insert(tufts, { x, z, chip:NextNumber(0.9, 1.5) })
		end
	end
	for i, q in tufts do
		local grows = GRASS[id]
		stand(if grows then "Tuft" .. (1 + i % 2) else "Clod" .. (1 + i % 2), if grows then q[3] else 0.5 * q[3], if grows then top:Lerp(WHITE, 0.1 + 0.12 * (i % 3)) else rock:Lerp(top, 0.3 + 0.2 * (i % 3)):Lerp(WHITE, 0.12),
			CFrame.new(q[1], TOP - (if grows then 0.05 else -0.35), q[2]) * CFrame.Angles(0, i * 1.7, 0))
	end
	-- the cloud sea the plain stands in, in the section's haze
	local sea, off = CutsceneArt.FilmCloud("SeaFar")
	if sea then
		local fog: Color3 = (ZonesConfig.List[id] or ZonesConfig.List[1]).Colors.Fog
		for _, x in { -1, 1 } do
			for _, z in { -1, 1 } do
				local p = sea:Clone()
				quiet(p, false)
				p.Size = sea.Size * Vector3.new(4.2, 1.6, 4.2)
				p.CFrame = CFrame.new(Vector3.new(x * 630, -70, z * 630) + off * Vector3.new(4.2, 1.6, 4.2))
				p.Color = fog:Lerp(WHITE, 0.35)
				p.Parent = m
			end
		end
	end
	local a = AMBIENT[id]
	local tex = if a and okIds and type(UIAssetIds) == "table" then UIAssetIds[a[1]] else nil
	if tex then
		local box = block(m, a[3], CFrame.new(a[4]), trim, false)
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

function M.Spot(plot: number): CFrame
	return CFrame.new(-9000, 3000 + 1500 * (plot - 1), 0)
end

function M.Prepare(zoneId: number)
	task.spawn(build, clampId(zoneId), true)
end

function M.Show(zoneId: number, cf: CFrame, reduced: boolean): Model
	M.Hide()
	shownId = clampId(zoneId)
	local set = build(shownId, false)
	for id, old in cache do
		if id ~= shownId then
			old.model:Destroy()
			old.lid:Destroy()
			old.torn:Destroy()
			cache[id] = nil
		end
	end
	shown, shownAt, calm, clock, acc = set, cf, reduced, 0, 0
	set.model:PivotTo(cf)
	M.Crater(false) -- after the set is in its place: moved before it, the lid was moved twice and the open hole showed from above
	set.model.Parent = workspace
	return set.model
end

-- out of the picture while the film is in the clouds, back for the crash
function M.Visible(on: boolean)
	local set = shown
	if set then
		set.model.Parent = if on then workspace else nil
	end
end

-- a copy of the section's landmark, for a place of its own (Pets/PickStage)
function M.Landmark(): Model?
	return if shown and shown.mark then shown.mark:Clone() else nil
end

function M.Crater(on: boolean)
	local set = shown
	if set then
		set.lid.Parent = if on then nil else set.model
		set.torn.Parent = if on then set.model else nil
		for _, m in { set.lid, set.torn } do -- one of them was away when the set was moved
			m:PivotTo(shownAt)
		end
	end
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
end

local NEAR = 9 -- studs: props closer than this to the camera fade out (Day 22)
-- props in the way: every standing prop whose box a line from `eye` to one of `points` passes through fades out, and back
-- in when the way is free (dt = 1 does it at once). Flat things on the ground stay.
function M.Clear(eye: Vector3, points: { Vector3 }, dt: number)
	for _, b in if shown then shown.blocks else {} do
		local o = b.cf:PointToObjectSpace(eye)
		-- Day 22: a prop right by the camera fills the edge of the picture even when it hides no one: it steps out too
		local near = o - Vector3.new(math.clamp(o.X, -b.half.X, b.half.X), math.clamp(o.Y, -b.half.Y, b.half.Y), math.clamp(o.Z, -b.half.Z, b.half.Z))
		local hit = near.Magnitude < NEAR
		for _, p in points do
			if hit then
				break
			end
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
	local set = shown
	if set then
		for _, b in set.blocks do
			if b.a > 0 then
				b.a = 0
				for _, p in b.parts do
					p.LocalTransparencyModifier = 0
				end
			end
		end
		set.model.Parent = nil
		shown = nil
	end
end

-- the fall's last picture (from it the lens leaves him for the pick, Pets/PickStage): the player on the left, the three clouds hovering evenly on the right (3.75 studs wide each times
-- CloudSize, tools/art/storm_blocks.py), the camera low inside the crater's near edge, looking a little up. The lens keeps the
-- same width of it on every screen, so a phone shows the clouds as large as a PC does
function M.Site(): any
	local top, rock, trim = colours(shownId)
	local cam = workspace.CurrentCamera
	local wide = if cam and cam.ViewportSize.Y > 1 then cam.ViewportSize.X / cam.ViewportSize.Y else 16 / 9
	return { Clouds = { Vector3.new(-2, 0, 1.8), Vector3.new(3.75, 0, 1.2), Vector3.new(9.5, 0, 1.8) }, CloudSize = 1.28, Player = Vector3.new(-4.3, 0, 7.5),
		Pick = Vector3.new(1.0, 3.2, 16.5), PickAim = Vector3.new(1.6, 4.45, 1.6), Fov = math.deg(2 * math.atan(math.tan(math.rad(25)) * 16 / 9 / wide)),
		Cover = { top, rock:Lerp(WHITE, 0.35), trim } }
end

-- Studio only (tools/wake_sets_probe.py): the player attribute QAWakeSet = <zone> shows that plain at the player's own spot
function M.QA(player: Player)
	player:GetAttributeChangedSignal("QAWakeSet"):Connect(function()
		local z = tonumber(player:GetAttribute("QAWakeSet")) or 0
		if z < 1 then
			M.Hide()
		else
			M.Show(z, M.Spot(tonumber(player:GetAttribute("AssignedPlotIndex")) or 1), false)
			M.Crater(true)
		end
	end)
end

return M
