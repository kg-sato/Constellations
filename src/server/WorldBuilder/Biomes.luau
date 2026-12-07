--!strict
-- Biomes (S3): workspace.GroundBiomes (Model, Persistent).
--   Biome_<z>      Classic Stud slab: ZonesConfig.GROUND_WIDTH wide, 2 thick, centre Y = GROUND_Y (top = the
--                  CorridorMath.landingPoint Y), GroundZStart -> GroundZEnd, GroundTop colour, Attachment
--                  LandingTarget at the top centre (cutscene / landing camera marker).
--   BiomeDecor_<z> GroundTrim side trims, a divider at the far end in the next zone's trim colour (caps on the
--                  first and last slab), six themed props near the edges (decor, no collisions).
-- Z-fight: slabs and trims of neighbouring zones only touch edge to edge, trims overhang the slab sides by 0.3,
-- caps overhang the open ends by 0.3, and trim / divider / prop faces all sit at different heights.
local Util = require(script.Parent.Util)

type Ctx = Util.Ctx
type Prop = (m: Model, b: Vector3, rng: Random, zone: any) -> ()

local RGB = Color3.fromRGB
local Part, Cyl, Ball = Util.Part, Util.Cyl, Util.Ball
local NEON = Enum.Material.Neon

local C = {
	White = RGB(250, 250, 255),
	Gold = RGB(255, 205, 70),
	Trunk = RGB(150, 100, 62),
	Leaf = RGB(95, 205, 80),
	Leaf2 = RGB(150, 228, 95),
	Silver = RGB(205, 210, 225),
	RockBlue = RGB(95, 105, 140),
	Moon = RGB(195, 198, 212),
	MoonDark = RGB(150, 152, 168),
}

local Biomes = {}

---------------------------------------------------------------- ground props (b = point on the slab top)

local function tree(m: Model, b: Vector3, rng: Random, _zone: any)
	local s = rng:NextNumber(1.1, 1.6)
	Cyl("Trunk", b - Vector3.new(0, 0.1, 0), 5 * s, 1.4 * s, C.Trunk, m)
	Ball("Leaves", b + Vector3.new(0, 5.6 * s, 0), 6 * s, C.Leaf, m)
	Ball("Leaves", b + Vector3.new(1.2 * s, 7.4 * s, 0.6 * s), 4 * s, C.Leaf2, m)
end

local function bush(m: Model, b: Vector3, rng: Random, _zone: any)
	Ball("Bush", b + Vector3.new(0, 0.8, 0), rng:NextNumber(3.5, 5), RGB(110, 215, 90), m)
end

local function lollipop(m: Model, b: Vector3, rng: Random, _zone: any)
	local cols = { RGB(255, 120, 200), RGB(120, 220, 255), RGB(255, 215, 80) }
	Cyl("Stick", b - Vector3.new(0, 0.1, 0), 7, 0.7, C.White, m)
	Part({
		Name = "Candy", Shape = Enum.PartType.Cylinder, Size = Vector3.new(1, 5, 5),
		CFrame = CFrame.new(b + Vector3.new(0, 7.8, 0)) * CFrame.Angles(0, rng:NextNumber(0, math.pi), 0),
		Color = cols[rng:NextInteger(1, #cols)], Parent = m,
	})
end

local function candyCloud(m: Model, b: Vector3, rng: Random, _zone: any)
	local cols = { RGB(255, 175, 225), RGB(215, 175, 255), RGB(175, 240, 215) }
	local col = cols[rng:NextInteger(1, #cols)]
	Ball("Puff", b + Vector3.new(0, 1.5, 0), 6, col, m)
	Ball("Puff", b + Vector3.new(3, 1, 0.5), 4.5, C.White, m)
	Ball("Puff", b + Vector3.new(-2.8, 1.1, -0.4), 4.2, col, m)
end

local function rod(m: Model, b: Vector3, _rng: Random, zone: any)
	Cyl("Base", b - Vector3.new(0, 0.1, 0), 1, 3, C.RockBlue, m)
	Cyl("Rod", b, 10, 0.9, C.Silver, m)
	Ball("Orb", b + Vector3.new(0, 10.6, 0), 2.4, zone.Colors.Accent, m, NEON)
end

local function crystalRock(m: Model, b: Vector3, rng: Random, zone: any)
	Ball("Rock", b + Vector3.new(0, 0.6, 0), 4.2, C.RockBlue, m)
	Part({
		Name = "Crystal", Size = Vector3.new(1.6, 5, 1.6),
		CFrame = CFrame.new(b + Vector3.new(0.6, 2.8, 0.3)) * CFrame.Angles(0.25, rng:NextNumber(0, math.pi), 0.3),
		Color = zone.Colors.Accent, Material = NEON, Parent = m,
	})
end

local function beacon(m: Model, b: Vector3, _rng: Random, zone: any)
	Cyl("Pole", b - Vector3.new(0, 0.1, 0), 8, 1.1, C.Silver, m)
	Ball("Light", b + Vector3.new(0, 8.6, 0), 3, zone.Colors.Accent, m, NEON)
end

local function dish(m: Model, b: Vector3, rng: Random, _zone: any)
	-- base block: bottom 0.1 under the slab top, top 2.3 above it
	Part({ Name = "DishBase", Size = Vector3.new(2.2, 2.4, 2.2), CFrame = CFrame.new(b + Vector3.new(0, 1.1, 0)), Color = C.Silver, Parent = m })
	Part({
		Name = "Dish", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.4, 6, 6),
		CFrame = CFrame.new(b + Vector3.new(0, 3.6, 0)) * CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), math.rad(50)),
		Color = C.White, Parent = m,
	})
end

local function crater(m: Model, b: Vector3, rng: Random, _zone: any)
	Cyl("Crater", b - Vector3.new(0, 0.15, 0), 0.3, rng:NextNumber(7, 10), C.MoonDark, m) -- disc top 0.15 above the slab
end

local function moonRock(m: Model, b: Vector3, rng: Random, _zone: any)
	local d = rng:NextNumber(4, 6)
	Ball("Rock", b + Vector3.new(0, d * 0.3, 0), d, C.Moon, m)
	Ball("Spot", b + Vector3.new(d * 0.3, d * 0.55, d * 0.1), d * 0.35, C.MoonDark, m)
end

local function crystal(m: Model, b: Vector3, rng: Random, zone: any)
	local cols = { zone.Colors.Accent, RGB(180, 110, 255) }
	for k = 1, 2 do
		local h = 6 - 2 * k + rng:NextNumber(0, 1.5) + 2
		local lean = k - 1.5
		Part({
			Name = "Crystal", Size = Vector3.new(1.5, h, 1.5),
			CFrame = CFrame.new(b + Vector3.new(lean * 1.6, h / 2 - 0.4, 0)) * CFrame.Angles(0.15 * lean, rng:NextNumber(0, math.pi), 0.25 * lean),
			Color = cols[k], Material = if k == 1 then NEON else nil, Parent = m,
		})
	end
end

local function starLamp(m: Model, b: Vector3, _rng: Random, _zone: any)
	Cyl("Pole", b - Vector3.new(0, 0.1, 0), 6, 0.8, C.Gold, m)
	Ball("Star", b + Vector3.new(0, 6.8, 0), 2.6, RGB(255, 240, 140), m, NEON)
end

local PROPS: { { Prop } } = {
	{ tree, tree, bush, tree, tree, bush },
	{ lollipop, candyCloud, lollipop, lollipop, candyCloud, lollipop },
	{ rod, crystalRock, rod, rod, crystalRock, rod },
	{ beacon, dish, beacon, beacon, dish, beacon },
	{ crater, moonRock, crater, moonRock, crater, moonRock },
	{ crystal, starLamp, crystal, crystal, starLamp, crystal },
}

---------------------------------------------------------------- slabs

local function buildBiome(ctx: Ctx, i: number): (Part, Model)
	local ZC = ctx.ZonesConfig
	local zone = ZC.List[i]
	local nextZone = ZC.List[i + 1]
	local width: number = ZC.GROUND_WIDTH
	local gy: number = ZC.GROUND_Y
	local top = gy + 1
	local z0: number, z1: number = zone.GroundZStart, zone.GroundZEnd
	local len = math.abs(z0 - z1)
	local zc = (z0 + z1) / 2
	local dir = if z1 < z0 then -1 else 1 -- from the start edge toward the end edge (-Z in V1)

	local slab = Part({ Name = "Biome_" .. zone.Id, Size = Vector3.new(width, 2, len), CFrame = CFrame.new(0, gy, zc), Color = zone.Colors.GroundTop, Solid = true, Shadow = false })
	Util.Studs(ctx, slab, "CheckerStud", 16)
	slab:SetAttribute("ZoneId", zone.Id)
	slab:SetAttribute("ZoneName", zone.Name)
	local target = Instance.new("Attachment")
	target.Name = "LandingTarget"
	target.Position = Vector3.new(0, 1, 0)
	target.Parent = slab

	local decor = Util.Model("BiomeDecor_" .. zone.Id)
	decor:SetAttribute("ZoneId", zone.Id)
	local half = width / 2
	-- side trims: x faces at half - 1.7 / half + 0.3, Y top - 0.2 .. top + 0.8
	local trimBottom, trimTop = top - 0.2, top + 0.8
	for _, sx in { -1, 1 } do
		Part({ Name = "Trim", Size = Vector3.new(2, trimTop - trimBottom, len), CFrame = CFrame.new(sx * (half + 0.3 - 1), (trimTop + trimBottom) / 2, zc), Color = zone.Colors.GroundTrim, Solid = true, Shadow = false, Parent = decor })
	end
	-- caps / divider fit between the side trims (edge contact), Y top - 0.25 .. top + 0.5
	local inner = 2 * (half + 0.3 - 2)
	local capBottom, capTop = top - 0.25, top + 0.5
	local function cap(name: string, z: number, color: Color3)
		Part({ Name = name, Size = Vector3.new(inner, capTop - capBottom, 2), CFrame = CFrame.new(0, (capTop + capBottom) / 2, z), Color = color, Solid = true, Shadow = false, Parent = decor })
	end
	if i == 1 then
		cap("StartCap", z0 + dir * 0.7, zone.Colors.GroundTrim)
	end
	if nextZone then
		cap("Divider", z1, nextZone.Colors.GroundTrim)
	else
		cap("EndCap", z1 - dir * 0.7, zone.Colors.GroundTrim)
	end

	local rng = Random.new(9100 + zone.Id) -- fixed seed: identical props on every rebuild
	local props = PROPS[(zone.Id - 1) % #PROPS + 1]
	for k, prop in props do
		local side = if k % 2 == 0 then 1 else -1
		local x = side * rng:NextNumber(half - 24, half - 8)
		local z = z0 + dir * len * ((k - 0.5) / #props + rng:NextNumber(-0.06, 0.06))
		prop(Util.Model("Prop", decor), Vector3.new(x, top, z), rng, zone)
	end
	return slab, decor
end

-- One flush per zone (slab + its decor), each built outside the DataModel, then task.wait().
function Biomes.Build(ctx: Ctx): (number, number, string)
	Util.Clear(workspace, "GroundBiomes")
	local root = Util.Model("GroundBiomes")
	Util.Stream(root, Enum.ModelStreamingMode.Persistent)
	root.Parent = workspace
	local count = #ctx.ZonesConfig.List
	for i = 1, count do
		local slab, decor = buildBiome(ctx, i)
		slab.Parent = root
		decor.Parent = root
		task.wait()
	end
	local parts, meshes = Util.Count(root)
	return parts, meshes, string.format("%d slabs, top Y %.0f, LandingTarget on each", count, ctx.ZonesConfig.GROUND_Y + 1)
end

return Biomes
