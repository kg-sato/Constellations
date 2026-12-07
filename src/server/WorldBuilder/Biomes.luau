--!strict
-- Biomes (S3): workspace.GroundBiomes (Model, Persistent).
--   Biome_<z>      Classic Stud slab: ZonesConfig.GROUND_WIDTH wide, 2 thick, centre Y = GROUND_Y (top = the
--                  CorridorMath.landingPoint Y), GroundZStart -> GroundZEnd, GroundTop colour, Attachment
--                  LandingTarget at the top centre (cutscene / landing camera marker).
--   BiomeDecor_<z> GroundTrim side trims, a boundary post pair at the zone's start edge (and the last zone's end), a
--                  divider at the far end in the next zone's trim colour (caps on the first and last slab), two
--                  stepped SmoothPlastic banks per side (REF-002 / REF-008 lane walls: body + top layer), themed props
--                  near the slab edges, small props on the inner bank and two landmarks on the outer bank (decor).
-- Z-fight: trims stop 0.1 short of both slab ends (the boundary posts cover the gap); slabs of neighbouring zones only
-- touch edge to edge; trims overhang the slab sides by 0.3; banks stop 0.05 / 0.08 short of the zone edges and their
-- top layers 0.35 / 0.4 short, overhanging the bodies on the lane side; bank heights alternate per zone; every
-- trim / divider / cap / post / bank face sits at its own height or depth (see the numbers below).
local Util = require(script.Parent.Util)

type Ctx = Util.Ctx
type Prop = (m: Model, b: Vector3, rng: Random, zone: any, k: number) -> ()

local RGB = Color3.fromRGB
local Part, Cyl, Ball = Util.Part, Util.Cyl, Util.Ball
local NEON = Enum.Material.Neon
local CYL = Enum.PartType.Cylinder

local C = {
	White = RGB(250, 250, 255),
	Gold = RGB(255, 205, 70),
	Trunk = RGB(150, 100, 62),
	Leaf = RGB(95, 205, 80),
	Leaf2 = RGB(150, 228, 95),
	Silver = RGB(205, 210, 225),
	RockBlue = RGB(95, 105, 140),
	Slate = RGB(70, 78, 98),
	Slate2 = RGB(88, 98, 122),
	Copper = RGB(205, 115, 65),
	Moon = RGB(195, 198, 212),
	MoonDark = RGB(130, 132, 150),
}
local RAINBOW = { RGB(255, 110, 200), RGB(255, 215, 80), RGB(110, 230, 160), RGB(100, 190, 255) }

-- Bank colours per zone (body, top layer): dirt + grass, candy + cloud, slate, deck, regolith, nebula.
local BANKS = {
	{ Body = RGB(165, 116, 72), Top = RGB(120, 215, 75) },
	{ Body = RGB(240, 195, 235), Top = RGB(252, 250, 255) },
	{ Body = RGB(62, 68, 88), Top = RGB(92, 104, 135) },
	{ Body = RGB(196, 202, 220), Top = RGB(244, 246, 252) },
	{ Body = RGB(140, 143, 160), Top = RGB(198, 201, 214) },
	{ Body = RGB(72, 42, 128), Top = RGB(140, 85, 205) },
}

local Biomes = {}

local function toLane(b: Vector3): Vector3
	return Vector3.new(if b.X > 0 then -1 else 1, 0, 0)
end

---------------------------------------------------------------- props (b = point on the surface, k = scale)

local function tree(m: Model, b: Vector3, rng: Random, _zone: any, k: number)
	local s = rng:NextNumber(1.3, 1.8) * k
	Cyl("Trunk", b - Vector3.new(0, 0.1, 0), 5 * s, 1.4 * s, C.Trunk, m)
	Ball("Leaves", b + Vector3.new(0, 5.6 * s, 0), 6 * s, C.Leaf, m)
	Ball("Leaves", b + Vector3.new(1.3 * s, 7.6 * s, 0.6 * s), 4 * s, C.Leaf2, m)
end

local function bush(m: Model, b: Vector3, rng: Random, _zone: any, k: number)
	local d = rng:NextNumber(3.5, 5) * k
	Ball("Bush", b + Vector3.new(0, 0.3 * d, 0), d, RGB(110, 215, 90), m)
	Ball("Bush", b + Vector3.new(0.45 * d, 0.2 * d, 0.2 * d), 0.7 * d, C.Leaf2, m)
end

local function flowers(m: Model, b: Vector3, rng: Random, _zone: any, k: number)
	local cols = { RGB(255, 120, 190), RGB(255, 225, 80), C.White, RGB(170, 140, 255) }
	Ball("Leaves", b + Vector3.new(0, 0.2 * k, 0), 2.6 * k, C.Leaf, m)
	for i = 1, 4 do
		local a = i * math.pi / 2 + rng:NextNumber(-0.4, 0.4)
		local r = rng:NextNumber(1.2, 2.6) * k
		Ball("Flower", b + Vector3.new(r * math.cos(a), 0.45 * k, r * math.sin(a)), 1.3 * k, cols[i], m)
	end
end

local function rock(m: Model, b: Vector3, rng: Random, _zone: any, k: number)
	local d = rng:NextNumber(3, 4.5) * k
	Ball("Rock", b + Vector3.new(0, 0.25 * d, 0), d, RGB(165, 170, 185), m)
	Ball("Rock", b + Vector3.new(0.5 * d, 0.1 * d, 0.3 * d), 0.6 * d, RGB(140, 145, 160), m)
end

-- REF-059 windmill: white tower, gold band, red dome, gold hub and four blades turned toward the lane.
local function windmill(m: Model, b: Vector3, rng: Random, _zone: any, k: number)
	local face = toLane(b)
	Cyl("Tower", b - Vector3.new(0, 0.1, 0), 14 * k, 5 * k, C.White, m)
	Cyl("Band", b + Vector3.new(0, 9 * k, 0), 0.9 * k, 5.6 * k, C.Gold, m)
	Ball("Roof", b + Vector3.new(0, 14 * k, 0), 6.4 * k, RGB(235, 90, 75), m)
	local hub = b + Vector3.new(0, 11.5 * k, 0) + face * (3.1 * k)
	Ball("Hub", hub, 3.4 * k, C.Gold, m)
	local rotor = CFrame.lookAt(hub, hub + face) * CFrame.Angles(0, 0, rng:NextNumber(0, math.pi / 2))
	local len = 9 * k
	local blades = {}
	for i = 0, 3 do
		-- blades start 1.4k out from the hub centre, so no two blades overlap; depths alternate
		table.insert(blades, Part({
			Name = "Blade", Size = Vector3.new(1.6 * k, len, (if i % 2 == 0 then 0.4 else 0.5) * k),
			CFrame = rotor * CFrame.Angles(0, 0, i * math.pi / 2) * CFrame.new(0, 1.4 * k + len / 2, 0),
			Color = if i % 2 == 0 then C.White else RGB(255, 235, 200), Parent = m,
		}))
	end
	Util.SpinBlades(blades, hub, face)
end

local function lollipop(m: Model, b: Vector3, rng: Random, _zone: any, k: number)
	local cols = { RGB(255, 120, 200), RGB(120, 220, 255), RGB(255, 215, 80), RGB(190, 140, 255) }
	local h = 8 * k
	Cyl("Stick", b - Vector3.new(0, 0.1, 0), h, 0.8 * k, C.White, m)
	local cf = CFrame.new(b + Vector3.new(0, h + 2.4 * k, 0)) * CFrame.Angles(0, rng:NextNumber(-0.5, 0.5), 0)
	Part({ Name = "Candy", Shape = CYL, Size = Vector3.new(1.2 * k, 6 * k, 6 * k), CFrame = cf, Color = cols[rng:NextInteger(1, #cols)], Parent = m })
	Part({ Name = "Swirl", Shape = CYL, Size = Vector3.new(1.3 * k, 3 * k, 3 * k), CFrame = cf, Color = C.White, Parent = m })
end

local function candyCloud(m: Model, b: Vector3, rng: Random, _zone: any, k: number)
	local cols = { RGB(255, 175, 225), RGB(215, 175, 255), RGB(175, 240, 215) }
	local col = cols[rng:NextInteger(1, #cols)]
	Ball("Puff", b + Vector3.new(0, 1.5 * k, 0), 6 * k, col, m)
	Ball("Puff", b + Vector3.new(3 * k, 1 * k, 0.5 * k), 4.5 * k, C.White, m)
	Ball("Puff", b + Vector3.new(-2.8 * k, 1.1 * k, -0.4 * k), 4.2 * k, col, m)
end

local function candyTree(m: Model, b: Vector3, rng: Random, _zone: any, k: number)
	local s = rng:NextNumber(1.2, 1.6) * k
	Cyl("Trunk", b - Vector3.new(0, 0.1, 0), 5 * s, 1.2 * s, RGB(255, 235, 245), m)
	Ball("Floss", b + Vector3.new(0, 5.8 * s, 0), 6.5 * s, RGB(255, 170, 220), m)
	Ball("Floss", b + Vector3.new(-1.2 * s, 7.8 * s, 0.5 * s), 4.4 * s, RGB(200, 175, 255), m)
end

local function prism(m: Model, b: Vector3, rng: Random, _zone: any, k: number)
	local cols = { RGB(255, 170, 225), RGB(170, 220, 255), RGB(200, 255, 230) }
	for i = 1, 3 do
		local h = (7 - 1.6 * i) * k
		local off = Vector3.new((i - 2) * 1.3 * k, h / 2 - 0.5, rng:NextNumber(-0.8, 0.8) * k)
		Part({
			Name = "Prism", Size = Vector3.new(1.5 * k, h, 1.5 * k),
			CFrame = CFrame.new(b + off) * CFrame.Angles(0.2 * (i - 2) + 0.05, rng:NextNumber(0, math.pi), 0.25 * (i - 2) + 0.05),
			Color = cols[i], Transparency = 0.15, Parent = m,
		})
	end
end

-- REF-065 rainbow arc bridge standing on the bank (bands along Z), cloud puffs at its feet.
local function rainbowArc(m: Model, b: Vector3, _rng: Random, _zone: any, k: number)
	local frame = CFrame.new(b - Vector3.new(0, 0.5, 0)) * CFrame.Angles(0, math.pi / 2, 0)
	for i, col in RAINBOW do
		local r = (13 - 2.2 * (i - 1)) * k
		Util.Arc(m, frame, r, r * 0.9, 0, math.pi, 5, 2.2 * k, (2 - 0.15 * i) * k, col)
	end
	for _, sz in { -1, 1 } do
		Ball("Puff", b + Vector3.new(0, 1.2 * k, sz * 11.5 * k), 5 * k, C.White, m)
		Ball("Puff", b + Vector3.new(0.8 * k, 0.8 * k, sz * 14 * k), 3.8 * k, RGB(255, 235, 250), m)
	end
end

-- REF-072 storm peak: three slate spires with glowing cyan moss caps.
local function stormRock(m: Model, b: Vector3, rng: Random, zone: any, k: number)
	for i = 1, 3 do
		local h = (11 - 2.5 * i + rng:NextNumber(0, 1.5)) * k
		local w = (3.4 - 0.4 * i) * k
		local off = Vector3.new(math.cos(i * 2.1) * 1.6 * k, h / 2 - 0.3, math.sin(i * 2.1) * 1.6 * k)
		local cf = CFrame.new(b + off) * CFrame.Angles(0, rng:NextNumber(0, math.pi), 0) * CFrame.Angles(0.08 * (i - 2) + 0.03, 0, 0.1 * (i - 2) + 0.03)
		Part({ Name = "Spire", Size = Vector3.new(w, h, w), CFrame = cf, Color = if i == 2 then C.Slate2 else C.Slate, Parent = m })
		-- cap: 0.15k wider each side and 0.15k above the spire top (no shared faces)
		Part({ Name = "Moss", Size = Vector3.new(w + 0.3 * k, 0.7 * k, w + 0.3 * k), CFrame = cf * CFrame.new(0, h / 2 - 0.2 * k, 0), Color = zone.Colors.Accent, Material = NEON, Parent = m })
	end
end

local function rod(m: Model, b: Vector3, _rng: Random, zone: any, k: number)
	Cyl("Base", b - Vector3.new(0, 0.1, 0), 1 * k, 3 * k, C.RockBlue, m)
	Cyl("Rod", b, 10 * k, 0.9 * k, C.Silver, m)
	Ball("Orb", b + Vector3.new(0, 10.6 * k, 0), 2.4 * k, zone.Colors.Accent, m, NEON)
end

local function crystalRock(m: Model, b: Vector3, rng: Random, zone: any, k: number)
	Ball("Rock", b + Vector3.new(0, 0.6 * k, 0), 4.2 * k, C.RockBlue, m)
	Part({
		Name = "Crystal", Size = Vector3.new(1.6 * k, 5 * k, 1.6 * k),
		CFrame = CFrame.new(b + Vector3.new(0.6 * k, 2.8 * k, 0.3 * k)) * CFrame.Angles(0.25, rng:NextNumber(0, math.pi), 0.3),
		Color = zone.Colors.Accent, Material = NEON, Parent = m,
	})
end

-- REF-075 tesla coil: gold base, copper column, gold coil rings, copper ball and a cyan neon bolt.
local function teslaTower(m: Model, b: Vector3, rng: Random, zone: any, k: number)
	Cyl("Base", b - Vector3.new(0, 0.1, 0), 2.2 * k, 6.5 * k, C.Gold, m)
	Cyl("Column", b + Vector3.new(0, 1.9 * k, 0), 13 * k, 3 * k, C.Copper, m)
	for i = 0, 2 do
		Cyl("Coil", b + Vector3.new(0, (10.2 + 1.6 * i) * k, 0), 1.1 * k, 5 * k, C.Gold, m) -- tops 11.3k / 12.9k / 14.5k, column top 14.9k
	end
	local top = b + Vector3.new(0, 16.4 * k, 0)
	Ball("Orb", top, 4.6 * k, RGB(240, 175, 105), m)
	local pts = { Vector2.new(0, 1.8 * k), Vector2.new(1.6 * k, 3.6 * k), Vector2.new(0.3 * k, 5.2 * k), Vector2.new(2.1 * k, 7.2 * k) }
	Util.Zigzag(m, CFrame.new(top) * CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), 0), pts, 0.5 * k, zone.Colors.Accent, NEON)
end

-- REF-081 space buoy: white pod with an orange band and light.
local function buoy(m: Model, b: Vector3, _rng: Random, _zone: any, k: number)
	Cyl("Pole", b - Vector3.new(0, 0.1, 0), 6 * k, 0.9 * k, C.Silver, m)
	Ball("Pod", b + Vector3.new(0, 6.6 * k, 0), 3.6 * k, C.White, m)
	Cyl("Band", b + Vector3.new(0, 6.2 * k, 0), 0.8 * k, 3.7 * k, RGB(255, 140, 50), m)
	Ball("Light", b + Vector3.new(0, 8.6 * k, 0), 1.4 * k, RGB(255, 150, 60), m, NEON)
end

local function dish(m: Model, b: Vector3, rng: Random, _zone: any, k: number)
	-- base block: bottom 0.1 under the surface
	Part({ Name = "DishBase", Size = Vector3.new(2.2 * k, 2.4 * k, 2.2 * k), CFrame = CFrame.new(b + Vector3.new(0, 1.2 * k - 0.1, 0)), Color = C.Silver, Parent = m })
	Part({
		Name = "Dish", Shape = CYL, Size = Vector3.new(0.4 * k, 6 * k, 6 * k),
		CFrame = CFrame.new(b + Vector3.new(0, 3.6 * k, 0)) * CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), math.rad(50)),
		Color = C.White, Parent = m,
	})
end

local function solar(m: Model, b: Vector3, rng: Random, _zone: any, k: number)
	Cyl("Post", b - Vector3.new(0, 0.1, 0), 3 * k, 0.8 * k, C.Silver, m)
	Part({
		Name = "Panel", Size = Vector3.new(5 * k, 0.3 * k, 3.4 * k),
		CFrame = CFrame.new(b + Vector3.new(0, 3.2 * k, 0)) * CFrame.Angles(0, rng:NextNumber(0, math.pi), math.rad(25)),
		Color = RGB(70, 130, 255), Parent = m,
	})
end

-- Big dish antenna turned up toward the lane.
local function bigDish(m: Model, b: Vector3, _rng: Random, zone: any, k: number)
	local face = toLane(b)
	Part({ Name = "Base", Size = Vector3.new(5 * k, 2.4 * k, 5 * k), CFrame = CFrame.new(b + Vector3.new(0, 1.2 * k - 0.1, 0)), Color = C.Silver, Parent = m })
	Cyl("Mast", b + Vector3.new(0, 2.1 * k, 0), 6 * k, 1.4 * k, C.White, m)
	local c = b + Vector3.new(0, 9.5 * k, 0)
	local cf = CFrame.lookAt(c, c + face + Vector3.new(0, 0.9, 0))
	Part({ Name = "Dish", Shape = CYL, Size = Vector3.new(0.6 * k, 12 * k, 12 * k), CFrame = cf * CFrame.Angles(0, math.pi / 2, 0), Color = C.White, Parent = m })
	Ball("Receiver", c + cf.LookVector * 3 * k, 1.6 * k, zone.Colors.Accent, m, NEON)
end

local function beaconTower(m: Model, b: Vector3, _rng: Random, zone: any, k: number)
	Cyl("Pole", b - Vector3.new(0, 0.1, 0), 14 * k, 1.4 * k, C.Silver, m)
	Cyl("Band", b + Vector3.new(0, 4 * k, 0), 1.2 * k, 2 * k, RGB(255, 140, 50), m)
	Cyl("Ring", b + Vector3.new(0, 10 * k, 0), 0.8 * k, 4.4 * k, C.Gold, m)
	Ball("Light", b + Vector3.new(0, 15 * k, 0), 3 * k, zone.Colors.Accent, m, NEON)
end

local function beacon(m: Model, b: Vector3, _rng: Random, zone: any, k: number)
	Cyl("Pole", b - Vector3.new(0, 0.1, 0), 8 * k, 1.1 * k, C.Silver, m)
	Ball("Light", b + Vector3.new(0, 8.6 * k, 0), 3 * k, zone.Colors.Accent, m, NEON)
end

-- REF-093 crater: light rim disc with a darker pit disc 0.1 above it (tops 0.35 / 0.45 above the surface).
local function crater(m: Model, b: Vector3, rng: Random, _zone: any, k: number)
	local d = rng:NextNumber(7, 10) * k
	Cyl("Rim", b - Vector3.new(0, 0.15, 0), 0.5, d, C.Moon, m)
	Cyl("Pit", b - Vector3.new(0, 0.17, 0), 0.62, d * 0.68, C.MoonDark, m)
end

local function moonRock(m: Model, b: Vector3, rng: Random, _zone: any, k: number)
	local d = rng:NextNumber(4, 6) * k
	Ball("Rock", b + Vector3.new(0, d * 0.3, 0), d, C.Moon, m)
	Ball("Spot", b + Vector3.new(d * 0.3, d * 0.55, d * 0.1), d * 0.35, C.MoonDark, m)
end

local function iceCrystal(m: Model, b: Vector3, rng: Random, _zone: any, k: number)
	for i = 1, 3 do
		local h = (7 - 1.5 * i) * k
		Part({
			Name = "Ice", Size = Vector3.new(1.4 * k, h, 1.4 * k),
			CFrame = CFrame.new(b + Vector3.new((i - 2) * 1.2 * k, h / 2 - 0.6, rng:NextNumber(-0.6, 0.6) * k)) * CFrame.Angles(0.22 * (i - 2) + 0.05, rng:NextNumber(0, math.pi), 0.28 * (i - 2) + 0.05),
			Color = RGB(190, 232, 255), Material = if i == 1 then NEON else nil, Transparency = if i == 1 then 0 else 0.15, Parent = m,
		})
	end
end

local function crystalCluster(m: Model, b: Vector3, rng: Random, zone: any, k: number)
	Ball("Rock", b + Vector3.new(0, 0.5 * k, 0), 5 * k, C.Moon, m)
	iceCrystal(m, b + Vector3.new(0, 1.5 * k, 0), rng, zone, k)
end

-- REF-090 lunar rover: white body, four wheels, gold top panel, mast and dish.
local function rover(m: Model, b: Vector3, _rng: Random, zone: any, k: number)
	Part({ Name = "Body", Size = Vector3.new(3.6 * k, 2 * k, 5.4 * k), CFrame = CFrame.new(b + Vector3.new(0, 2.1 * k, 0)), Color = C.White, Parent = m })
	for _, sx in { -1, 1 } do
		for _, sz in { -1, 1 } do
			Part({ Name = "Wheel", Shape = CYL, Size = Vector3.new(0.8 * k, 2.2 * k, 2.2 * k), CFrame = CFrame.new(b + Vector3.new(sx * 2.0 * k, 1.0 * k, sz * 1.8 * k)), Color = RGB(110, 112, 128), Parent = m })
		end
	end
	Part({ Name = "Panel", Size = Vector3.new(3 * k, 0.4 * k, 4 * k), CFrame = CFrame.new(b + Vector3.new(0, 3.2 * k, 0.3 * k)), Color = C.Gold, Parent = m })
	Cyl("Mast", b + Vector3.new(0, 3.3 * k, -1.9 * k), 2.2 * k, 0.4 * k, C.Silver, m)
	Ball("Light", b + Vector3.new(0, 5.6 * k, -1.9 * k), 1.2 * k, zone.Colors.Accent, m, NEON)
end

local function crystal(m: Model, b: Vector3, rng: Random, zone: any, k: number)
	local cols = { zone.Colors.Accent, RGB(180, 110, 255) }
	for i = 1, 2 do
		local h = (6 - 2 * i + rng:NextNumber(0, 1.5) + 2) * k
		local lean = i - 1.5
		Part({
			Name = "Crystal", Size = Vector3.new(1.5 * k, h, 1.5 * k),
			CFrame = CFrame.new(b + Vector3.new(lean * 1.6 * k, h / 2 - 0.4, 0)) * CFrame.Angles(0.15 * lean, rng:NextNumber(0, math.pi), 0.25 * lean),
			Color = cols[i], Material = if i == 1 then NEON else nil, Parent = m,
		})
	end
end

local function starLamp(m: Model, b: Vector3, _rng: Random, _zone: any, k: number)
	Cyl("Pole", b - Vector3.new(0, 0.1, 0), 6 * k, 0.8 * k, C.Gold, m)
	Ball("Star", b + Vector3.new(0, 6.8 * k, 0), 2.6 * k, RGB(255, 240, 140), m, NEON)
end

-- REF-096 cosmic crystal asteroid: purple rock with gold and pink neon crystals.
local function cosmicRock(m: Model, b: Vector3, rng: Random, zone: any, k: number)
	local d = 5 * k
	local c = b + Vector3.new(0, 0.35 * d, 0)
	Ball("Rock", c, d, RGB(85, 55, 140), m)
	local cols = { RGB(255, 200, 90), zone.Colors.Accent, RGB(255, 200, 90) }
	for i = 1, 3 do
		local a = i * 2.1 + rng:NextNumber(-0.3, 0.3)
		local dir = Vector3.new(math.cos(a), 0.7, math.sin(a)).Unit
		Part({ Name = "Crystal", Size = Vector3.new(0.9 * k, 2.6 * k, 0.9 * k), CFrame = CFrame.lookAt(c + dir * 0.5 * d, c + dir * d) * CFrame.Angles(-math.pi / 2, 0, 0), Color = cols[i], Material = NEON, Parent = m })
	end
end

-- REF-097 astrolabe: gold stand, neon star core, a gold ring and a smaller tilted neon ring.
local function astrolabe(m: Model, b: Vector3, rng: Random, zone: any, k: number)
	Cyl("Stand", b - Vector3.new(0, 0.1, 0), 3 * k, 4.5 * k, C.Gold, m)
	Cyl("Post", b + Vector3.new(0, 2.8 * k, 0), 3 * k, 1 * k, C.Gold, m)
	local c = b + Vector3.new(0, 11 * k, 0)
	Ball("Core", c, 3.2 * k, RGB(255, 240, 140), m, NEON)
	local yaw = rng:NextNumber(0, math.pi)
	Util.Arc(m, CFrame.new(c) * CFrame.Angles(0, yaw, 0), 6 * k, 6 * k, 0, 2 * math.pi, 8, 0.9 * k, 0.8 * k, C.Gold)
	Util.Arc(m, CFrame.new(c) * CFrame.Angles(0, yaw + math.pi / 2, math.rad(25)), 4.8 * k, 4.8 * k, 0, 2 * math.pi, 8, 0.8 * k, 0.7 * k, zone.Colors.Accent, NEON)
end

-- Per zone: 10 slab props (near the edges), 6 props on the inner banks, 2 landmarks { builder, scale } on the
-- outer banks (left, right).
local SLAB: { { Prop } } = {
	{ tree, bush, flowers, tree, rock, tree, flowers, bush, tree, rock },
	{ lollipop, candyCloud, candyTree, prism, lollipop, candyCloud, candyTree, lollipop, prism, candyCloud },
	{ rod, crystalRock, stormRock, rod, crystalRock, rod, stormRock, crystalRock, rod, crystalRock },
	{ buoy, dish, solar, beacon, solar, dish, buoy, solar, dish, beacon },
	{ crater, moonRock, iceCrystal, crater, moonRock, crater, iceCrystal, moonRock, crater, iceCrystal },
	{ crystal, starLamp, cosmicRock, crystal, starLamp, crystal, cosmicRock, starLamp, crystal, cosmicRock },
}
local BANK: { { Prop } } = {
	{ tree, tree, bush, tree, tree, flowers },
	{ candyTree, lollipop, candyTree, candyCloud, candyTree, lollipop },
	{ stormRock, rod, stormRock, crystalRock, stormRock, rod },
	{ solar, buoy, solar, dish, solar, buoy },
	{ moonRock, iceCrystal, moonRock, iceCrystal, moonRock, iceCrystal },
	{ crystal, cosmicRock, starLamp, crystal, cosmicRock, starLamp },
}
local LANDMARKS: { { { any } } } = {
	{ { windmill, 1.5 }, { windmill, 1.3 } },
	{ { rainbowArc, 1.2 }, { candyTree, 2.2 } },
	{ { teslaTower, 1.4 }, { stormRock, 2 } },
	{ { bigDish, 1.3 }, { beaconTower, 1.4 } },
	{ { rover, 1.6 }, { crystalCluster, 1.8 } },
	{ { astrolabe, 1.3 }, { cosmicRock, 2.2 } },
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
	local pal = (zone.Id - 1) % #BANKS + 1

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
	-- side trims: x faces at half - 1.7 / half + 0.3, Y top - 0.2 .. top + 0.8, ends 0.1 inside both slab ends
	local trimBottom, trimTop = top - 0.2, top + 0.8
	for _, sx in { -1, 1 } do
		Part({ Name = "Trim", Size = Vector3.new(2, trimTop - trimBottom, len - 0.2), CFrame = CFrame.new(sx * (half + 0.3 - 1), (trimTop + trimBottom) / 2, zc), Color = zone.Colors.GroundTrim, Solid = true, Shadow = false, Parent = decor })
	end
	-- boundary posts over the trim gap: x half - 2.0 .. half + 0.6, Y top - 0.3 .. top + 1.4, z edge +- 1.2
	local function posts(z: number, color: Color3)
		for _, sx in { -1, 1 } do
			Part({ Name = "EdgePost", Size = Vector3.new(2.6, 1.7, 2.4), CFrame = CFrame.new(sx * (half - 0.7), top + 0.55, z), Color = color, Solid = true, Shadow = false, Parent = decor })
		end
	end
	posts(z0, zone.Colors.GroundTrim)
	if not nextZone then
		posts(z1, zone.Colors.GroundTrim)
	end
	-- caps / divider fit between the side trims (edge contact), Y top - 0.25 .. top + 0.5, z +- 1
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

	-- Banks (lane walls): tier A x half + 0.7 .. half + 12.7, tier B x half + 12.1 .. half + 26.1 (B stands behind A).
	-- Bodies stop 0.05 (A) / 0.08 (B) short of the zone edges; top layers 1.3 thick, sunk 0.6, overhang the lane side
	-- by 0.25 and stop 0.35 / 0.4 short of the edges. Heights alternate per zone so neighbours never line up.
	local hA = 5 + 0.6 * (zone.Id % 2)
	local hB = hA + 7
	local colors = BANKS[pal]
	local function bank(sx: number, x0: number, w: number, h: number, bottom: number, bodyInset: number, topInset: number)
		local bodyTop = top + h
		Part({ Name = "Bank", Size = Vector3.new(w, bodyTop - bottom, len - 2 * bodyInset), CFrame = CFrame.new(sx * (half + x0 + w / 2), (bodyTop + bottom) / 2, zc), Color = colors.Body, Solid = true, Shadow = false, Parent = decor })
		Part({ Name = "BankTop", Size = Vector3.new(w + 0.5, 1.3, len - 2 * topInset), CFrame = CFrame.new(sx * (half + x0 + w / 2), bodyTop + 0.05, zc), Color = colors.Top, Solid = true, Shadow = false, Parent = decor })
	end
	for _, sx in { -1, 1 } do
		bank(sx, 0.7, 12, hA, gy - 1.4, 0.05, 0.35)
		bank(sx, 12.1, 14, hB, gy - 1.7, 0.08, 0.4)
	end
	local topA, topB = top + hA + 0.7, top + hB + 0.7 -- walkable top of each tier (top layer top face)

	local rng = Random.new(9100 + zone.Id) -- fixed seed: identical props on every rebuild
	local slabProps = SLAB[pal]
	for k, prop in slabProps do
		local side = if k % 2 == 0 then 1 else -1
		local x = side * rng:NextNumber(half - 26, half - 8)
		local z = z0 + dir * len * ((k - 0.5) / #slabProps + rng:NextNumber(-0.02, 0.02))
		prop(Util.Model("Prop", decor), Vector3.new(x, top, z), rng, zone, 1.2)
	end
	local bankProps = BANK[pal]
	for k, prop in bankProps do
		local side = if k % 2 == 0 then 1 else -1
		local x = side * (half + 6.7 + rng:NextNumber(-1.5, 1.5))
		local z = z0 + dir * len * ((k - 0.5) / #bankProps + rng:NextNumber(-0.03, 0.03))
		prop(Util.Model("Prop", decor), Vector3.new(x, topA, z), rng, zone, 1)
	end
	for k, lm in LANDMARKS[pal] do
		local side = if k == 1 then -1 else 1
		local z = z0 + dir * len * (if k == 1 then 0.3 else 0.7)
		local build = lm[1] :: Prop
		build(Util.Model("Landmark", decor), Vector3.new(side * (half + 19.1), topB, z), rng, zone, lm[2] :: number)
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
	return parts, meshes, string.format("%d slabs + banks, top Y %.0f, LandingTarget on each", count, ctx.ZonesConfig.GROUND_Y + 1)
end

return Biomes
