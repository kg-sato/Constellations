--!strict
-- Corridor (S3): workspace.SkyCorridor (Folder) along CorridorMath (20-degree climb from ORIGIN, 2,700 studs).
--   SectionGates/Gate_<z>  themed arch framing the 130 x 70 flight tunnel at each zone StartS (Model, Persistent)
--   FloatingDecor/Zone_<z> themed clusters outside the flight volume (one Model per cluster, Atomic streaming)
--   StormClouds/<Id>       one grey-purple cluster per SpawnPlan.StormClouds() entry (Model, Persistent)
-- Everything here is decor: no collide / touch / query / shadow. Frame space: CorridorMath.frameAt(s) * CFrame.new(x,
-- y, -d) = worldPos(s + d, x, y); gate parts stay outside |x| <= HALF_WIDTH, |y| <= HALF_HEIGHT.
-- Z-fight: chained blocks (arcs, zigzags) give neighbours different depths, so they never share a front/back plane.
local Util = require(script.Parent.Util)

type Ctx = Util.Ctx
type Builder = (m: Model, pos: Vector3, r: number, rng: Random, zone: any, rot: CFrame) -> ()
type Kind = { Name: string, R: number, Build: Builder }

local RGB = Color3.fromRGB
local CYL, BALL = Enum.PartType.Cylinder, Enum.PartType.Ball
local NEON = Enum.Material.Neon
local UPRIGHT = Util.UPRIGHT

local C = {
	White = RGB(250, 250, 255),
	Gold = RGB(255, 205, 70),
	Wood = RGB(205, 140, 85),
	Yellow = RGB(255, 230, 90),
	Blue = RGB(80, 120, 220),
	BlueDeep = RGB(55, 85, 175),
	RockBlue = RGB(95, 105, 140),
	Silver = RGB(205, 210, 225),
	Moon = RGB(255, 245, 190),
	Dirt = RGB(165, 116, 72),
	Dirt2 = RGB(140, 98, 62),
	Trunk = RGB(150, 100, 62),
	Leaf = RGB(95, 205, 80),
	CloudA = RGB(125, 115, 155),
	CloudB = RGB(150, 140, 180),
	CloudC = RGB(105, 98, 138),
	Bolt = RGB(255, 228, 90),
}
local RAINBOW = { RGB(255, 110, 200), RGB(255, 215, 80), RGB(110, 230, 160), RGB(100, 190, 255) }
local PASTEL = { RGB(255, 175, 225), RGB(215, 175, 255), RGB(175, 240, 215), RGB(255, 225, 170) }
local STARS = { RGB(255, 240, 140), RGB(255, 255, 255), RGB(255, 170, 230), RGB(170, 220, 255) }

local HUB_CLEAR_S = 70 -- no floating decor before this s (the hub island and the launch area)

local Corridor = {}

local function dp(parent: Instance, name: string, size: Vector3, cf: CFrame, color: Color3, material: Enum.Material?, shape: Enum.PartType?, transparency: number?): Part
	return Util.Part({ Name = name, Size = size, CFrame = cf, Color = color, Material = material, Shape = shape, Transparency = transparency, Parent = parent })
end

-- Chord segments of an ellipse (semi-axes a, b) in the frame's X/Y plane from angle t0 to t1 (radians). Depth
-- alternates depth / depth * 0.82 so neighbours never share a front/back plane (a full ring needs an even n).
local function arc(parent: Instance, frame: CFrame, a: number, b: number, t0: number, t1: number, n: number, thick: number, depth: number, color: Color3, material: Enum.Material?)
	for i = 0, n - 1 do
		local ta = t0 + (t1 - t0) * i / n
		local tb = t0 + (t1 - t0) * (i + 1) / n
		local pa = Vector2.new(a * math.cos(ta), b * math.sin(ta))
		local pb = Vector2.new(a * math.cos(tb), b * math.sin(tb))
		local d = pb - pa
		local mid = (pa + pb) / 2
		local dz = if i % 2 == 0 then depth else depth * 0.82
		dp(parent, "Arc", Vector3.new(d.Magnitude + thick * 0.8, thick, dz), frame * CFrame.new(mid.X, mid.Y, 0) * CFrame.Angles(0, 0, math.atan2(d.Y, d.X)), color, material)
	end
end

-- Thin blocks joining consecutive points of the frame's X/Y plane; every link gets its own depth (cycle of 4), so
-- touching or crossing links never share a front/back plane.
local function zigzag(parent: Instance, frame: CFrame, pts: { Vector2 }, thick: number, color: Color3, material: Enum.Material?)
	for i = 1, #pts - 1 do
		local a, b = pts[i], pts[i + 1]
		local d = b - a
		local mid = (a + b) / 2
		local depth = thick * (0.75 + 0.1 * (i % 4))
		dp(parent, "Link", Vector3.new(d.Magnitude + thick * 0.6, thick, depth), frame * CFrame.new(mid.X, mid.Y, 0) * CFrame.Angles(0, 0, math.atan2(d.Y, d.X)), color, material)
	end
end

-- Puffy cluster of 4 balls around cf (overall radius about r).
local function puff(parent: Instance, cf: CFrame, r: number, color: Color3, color2: Color3, transparency: number?)
	dp(parent, "Puff", Vector3.one * (1.2 * r), cf, color, nil, BALL, transparency)
	dp(parent, "Puff", Vector3.one * (0.9 * r), cf * CFrame.new(0.62 * r, -0.12 * r, 0.1 * r), color2, nil, BALL, transparency)
	dp(parent, "Puff", Vector3.one * (0.85 * r), cf * CFrame.new(-0.6 * r, -0.1 * r, -0.12 * r), color2, nil, BALL, transparency)
	dp(parent, "Puff", Vector3.one * (0.8 * r), cf * CFrame.new(0.05 * r, 0.42 * r, -0.05 * r), color, nil, BALL, transparency)
end

local function yaw(pos: Vector3, rng: Random): CFrame
	return CFrame.new(pos) * CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), 0)
end

---------------------------------------------------------------- gates (frame = CorridorMath.frameAt(zone.StartS))

-- 1 Breeze Valley (s = 0, over the launch pad): wooden torii whose pillars stand on the hub floor.
local function gate1(ctx: Ctx, g: Model, frame: CFrame, zone: any)
	local hw, hh = ctx.CorridorMath.HALF_WIDTH, ctx.CorridorMath.HALF_HEIGHT
	local px, yTop = hw + 7, hh + 11
	local floorY: number = ctx.WorldConfig.Hub.TopY
	-- frame Y where a pillar meets the hub floor (frame tilted 20 degrees), sunk 1.5 studs
	local yFoot = math.max((floorY - frame.Position.Y) / frame.UpVector.Y - 1.5, -(hh + 15))
	local len = yTop - yFoot
	for _, sx in { -1, 1 } do
		dp(g, "Pillar", Vector3.new(len, 5, 5), frame * CFrame.new(sx * px, (yTop + yFoot) / 2, 0) * UPRIGHT, C.Wood, nil, CYL)
		dp(g, "Foot", Vector3.new(3.5, 8, 8), frame * CFrame.new(sx * px, yFoot + 2.5, 0) * UPRIGHT, C.Gold, nil, CYL)
		dp(g, "Tip", Vector3.one * 4.5, frame * CFrame.new(sx * (px + 12), yTop + 2.5, 0), C.Gold, nil, BALL)
	end
	dp(g, "Kasagi", Vector3.new(2 * px + 22, 5, 7), frame * CFrame.new(0, yTop + 2, 0), zone.Colors.Accent)
	dp(g, "Nuki", Vector3.new(2 * px + 8, 3, 4), frame * CFrame.new(0, hh + 4, 0), C.Gold)
	dp(g, "Plaque", Vector3.new(10, 8, 3), frame * CFrame.new(0, (hh + 4 + yTop + 2) / 2, 0), C.White)
end

-- 2 Rainbow Cloudlands: four rainbow bands (upper half-ellipses, inner edge clears the tunnel corners) on clouds.
local function gate2(ctx: Ctx, g: Model, frame: CFrame, _zone: any)
	local hw, hh = ctx.CorridorMath.HALF_WIDTH, ctx.CorridorMath.HALF_HEIGHT
	local a0, b0 = hw * 1.5, hh * 1.6
	for k, col in RAINBOW do
		arc(g, frame, a0 + (k - 1) * 5, b0 + (k - 1) * 5, 0, math.pi, 8, 5, 6.4 - 0.4 * k, col)
	end
	for _, sx in { -1, 1 } do
		puff(g, frame * CFrame.new(sx * (a0 + 7.5), -4, 0), 10, C.White, RGB(255, 235, 250))
	end
end

-- 3 Thunder Spire: two tesla-coil towers with a neon zigzag bolt between their orbs.
local function gate3(ctx: Ctx, g: Model, frame: CFrame, zone: any)
	local hw, hh = ctx.CorridorMath.HALF_WIDTH, ctx.CorridorMath.HALF_HEIGHT
	local tx = hw + 15
	for _, sx in { -1, 1 } do
		local x = sx * tx
		dp(g, "TowerBase", Vector3.new(10, 14, 14), frame * CFrame.new(x, -hh - 15, 0) * UPRIGHT, C.BlueDeep, nil, CYL)
		dp(g, "Tower", Vector3.new(86, 7, 7), frame * CFrame.new(x, -4, 0) * UPRIGHT, C.Blue, nil, CYL)
		for k = 0, 2 do
			dp(g, "Coil", Vector3.new(2.5, 11, 11), frame * CFrame.new(x, 6 + 10 * k, 0) * UPRIGHT, zone.Colors.Accent, NEON, CYL)
		end
		dp(g, "Orb", Vector3.one * 12, frame * CFrame.new(x, hh + 8, 0), zone.Colors.Accent, NEON, BALL)
	end
	local pts: { Vector2 } = {}
	for i = 0, 6 do
		pts[i + 1] = Vector2.new(-tx + 2 * tx * i / 6, hh + 8 + (if i % 2 == 0 then 0 else 7))
	end
	zigzag(g, frame, pts, 1.6, C.Bolt, NEON)
	dp(g, "Base", Vector3.new(2 * tx, 4, 6), frame * CFrame.new(0, -hh - 13, 0), C.BlueDeep)
end

-- 4 Starlight Orbit: hexagon portal (white frame + neon inner hexagon) with star balls on the corners.
local function gate4(ctx: Ctx, g: Model, frame: CFrame, zone: any)
	local hw, hh = ctx.CorridorMath.HALF_WIDTH, ctx.CorridorMath.HALF_HEIGHT
	local R, V = hw + 45, hh + 27
	local function hex(k: number): { Vector2 }
		return {
			Vector2.new(R, 0) * k, Vector2.new(R / 2, V) * k, Vector2.new(-R / 2, V) * k, Vector2.new(-R, 0) * k,
			Vector2.new(-R / 2, -V) * k, Vector2.new(R / 2, -V) * k, Vector2.new(R, 0) * k,
		}
	end
	zigzag(g, frame, hex(1), 6, C.White)
	zigzag(g, frame, hex(0.93), 1.8, zone.Colors.Accent, NEON)
	local corners = hex(1)
	for i = 1, 6 do
		dp(g, "Star", Vector3.one * 6, frame * CFrame.new(corners[i].X, corners[i].Y, 0), C.Yellow, NEON, BALL)
	end
end

-- 5 Lunar Crater: silver elliptic ring, a neon crescent moon above it and four stars.
local function gate5(ctx: Ctx, g: Model, frame: CFrame, _zone: any)
	local hw, hh = ctx.CorridorMath.HALF_WIDTH, ctx.CorridorMath.HALF_HEIGHT
	local a, b = hw * 1.5, hh * 1.62
	arc(g, frame, a, b, 0, 2 * math.pi, 16, 6, 6, C.Silver)
	arc(g, frame * CFrame.new(0, b + 15, 0) * CFrame.Angles(0, 0, math.rad(25)), 10, 10, math.rad(-120), math.rad(120), 5, 3.2, 3, C.Moon, NEON)
	for _, s in { { -0.55, 1.08 }, { 0.6, 1.1 }, { -1.08, 0.45 }, { 1.06, 0.5 } } do
		dp(g, "Star", Vector3.one * 3.5, frame * CFrame.new(s[1] * a, s[2] * b, 0), C.Yellow, NEON, BALL)
	end
end

-- 6 Zodiac Nebula: white pillars with gold caps, a gold arch, a neon inner arch and a four-point star on top.
local function gate6(ctx: Ctx, g: Model, frame: CFrame, zone: any)
	local hw, hh = ctx.CorridorMath.HALF_WIDTH, ctx.CorridorMath.HALF_HEIGHT
	local px, top = hw + 17, hh + 5
	for _, sx in { -1, 1 } do
		dp(g, "Pillar", Vector3.new(8, 2 * hh + 20, 8), frame * CFrame.new(sx * px, -5, 0), C.White)
		dp(g, "Cap", Vector3.new(10.5, 4, 10.5), frame * CFrame.new(sx * px, top + 1, 0), C.Gold)
		dp(g, "Cap", Vector3.new(10.5, 4, 10.5), frame * CFrame.new(sx * px, -hh - 16, 0), C.Gold)
	end
	local archFrame = frame * CFrame.new(0, top, 0)
	arc(g, archFrame, px, 34, 0, math.pi, 8, 5, 6, C.Gold)
	arc(g, archFrame, px - 8, 26, 0, math.pi, 8, 2.2, 3, zone.Colors.Accent, NEON)
	local star = archFrame * CFrame.new(0, 44, 0)
	dp(g, "StarBar", Vector3.new(2.5, 15, 2), star, C.Gold)
	dp(g, "StarBar", Vector3.new(15, 2.5, 2.4), star, C.Gold)
	dp(g, "StarCore", Vector3.new(6, 6, 3), star * CFrame.Angles(0, 0, math.rad(45)), C.Yellow, NEON)
end

local GATES: { (Ctx, Model, CFrame, any) -> () } = { gate1, gate2, gate3, gate4, gate5, gate6 }

local function buildGate(ctx: Ctx, zone: any): Model
	local CM = ctx.CorridorMath
	local g = Util.Model("Gate_" .. zone.Id)
	g:SetAttribute("ZoneId", zone.Id)
	g:SetAttribute("S", zone.StartS)
	Util.Stream(g, Enum.ModelStreamingMode.Persistent)
	local frame: CFrame = CM.frameAt(zone.StartS)
	local asset = Util.Asset(ctx, "CorridorProps", "ArchGate_" .. zone.Id)
	if asset then
		Util.Fit(asset, 2 * (CM.HALF_WIDTH + 30))
		asset:PivotTo(frame)
		asset.Name = "Visual"
		asset.Parent = g
	else
		GATES[(zone.Id - 1) % #GATES + 1](ctx, g, frame, zone)
	end
	return g
end

---------------------------------------------------------------- floating decor clusters (r = rough bounding radius)

local function grassIsland(m: Model, pos: Vector3, r: number, rng: Random, zone: any, _rot: CFrame)
	local cf = yaw(pos, rng)
	dp(m, "Grass", Vector3.new(0.3 * r, 2 * r, 2 * r), cf * UPRIGHT, zone.Colors.GroundTop, nil, CYL)
	dp(m, "Dirt", Vector3.new(0.45 * r, 1.7 * r, 1.7 * r), cf * CFrame.new(0, -0.33 * r, 0) * UPRIGHT, C.Dirt, nil, CYL)
	dp(m, "Rock", Vector3.new(0.5 * r, 0.95 * r, 0.95 * r), cf * CFrame.new(0, -0.72 * r, 0) * UPRIGHT, C.Dirt2, nil, CYL)
	local t = cf * CFrame.new(0.25 * r, 0.15 * r, 0.1 * r)
	dp(m, "Trunk", Vector3.new(0.45 * r, 0.12 * r, 0.12 * r), t * CFrame.new(0, 0.22 * r, 0) * UPRIGHT, C.Trunk, nil, CYL)
	dp(m, "Leaves", Vector3.one * (0.5 * r), t * CFrame.new(0, 0.6 * r, 0), C.Leaf, nil, BALL)
end

local function cloud(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	puff(m, yaw(pos, rng), r, C.White, RGB(240, 248, 255))
end

local function balloon(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	local cf = yaw(pos, rng)
	local cols = { RGB(255, 95, 95), RGB(255, 200, 60), RGB(120, 200, 255) }
	dp(m, "Envelope", Vector3.one * (1.3 * r), cf * CFrame.new(0, 0.3 * r, 0), cols[rng:NextInteger(1, #cols)], nil, BALL)
	dp(m, "Stripe", Vector3.new(0.18 * r, 1.33 * r, 1.33 * r), cf * CFrame.new(0, 0.3 * r, 0) * UPRIGHT, C.White, nil, CYL)
	dp(m, "Basket", Vector3.new(0.3 * r, 0.25 * r, 0.3 * r), cf * CFrame.new(0, -0.75 * r, 0), C.Dirt)
	for _, sx in { -1, 1 } do
		dp(m, "Rope", Vector3.new(0.03 * r, 0.6 * r, 0.03 * r), cf * CFrame.new(sx * 0.13 * r, -0.4 * r, 0), C.Trunk)
	end
end

local function candyCloud(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	puff(m, yaw(pos, rng), r, PASTEL[rng:NextInteger(1, #PASTEL)], C.White)
end

local function rainbowArc(m: Model, pos: Vector3, r: number, _rng: Random, _zone: any, rot: CFrame)
	local frame = CFrame.new(pos) * rot * CFrame.new(0, -0.3 * r, 0)
	for k = 1, 3 do
		local shrink = (k - 1) * 0.12 * r
		arc(m, frame, 0.95 * r - shrink, 0.75 * r - shrink, 0, math.pi, 6, 0.12 * r, (0.16 - 0.015 * k) * r, RAINBOW[k])
	end
	for _, sx in { -1, 1 } do
		dp(m, "Puff", Vector3.one * (0.3 * r), frame * CFrame.new(sx * 0.83 * r, 0, 0), C.White, nil, BALL)
		dp(m, "Puff", Vector3.one * (0.22 * r), frame * CFrame.new(sx * 0.98 * r, -0.05 * r, 0.08 * r), C.White, nil, BALL)
	end
end

local function randomTilt(rng: Random, tilt: number): CFrame
	return CFrame.Angles(rng:NextNumber(-tilt, tilt), rng:NextNumber(0, math.pi), rng:NextNumber(-tilt, tilt))
end

local function prism(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	local cols = { RGB(255, 170, 225), RGB(170, 220, 255), RGB(200, 255, 230) }
	for k = 1, 3 do
		local off = Vector3.new(rng:NextNumber(-0.35, 0.35) * r, 0, rng:NextNumber(-0.35, 0.35) * r)
		dp(m, "Prism", Vector3.new(0.32 * r, r * (1.3 - 0.3 * k), 0.32 * r), CFrame.new(pos + off) * randomTilt(rng, 0.4), cols[k], nil, nil, 0.1)
	end
end

local function spire(m: Model, pos: Vector3, r: number, rng: Random, zone: any, _rot: CFrame)
	local cf = yaw(pos, rng)
	dp(m, "Rock", Vector3.new(0.35 * r, 0.9 * r, 0.9 * r), cf * CFrame.new(0, -0.85 * r, 0) * UPRIGHT, C.RockBlue, nil, CYL)
	dp(m, "Spire", Vector3.new(0.8 * r, 0.6 * r, 0.6 * r), cf * CFrame.new(0, -0.3 * r, 0) * UPRIGHT, C.BlueDeep, nil, CYL)
	dp(m, "Spire", Vector3.new(0.7 * r, 0.42 * r, 0.42 * r), cf * CFrame.new(0, 0.35 * r, 0) * UPRIGHT, C.Blue, nil, CYL)
	dp(m, "Spire", Vector3.new(0.55 * r, 0.25 * r, 0.25 * r), cf * CFrame.new(0, 0.9 * r, 0) * UPRIGHT, RGB(110, 150, 240), nil, CYL)
	dp(m, "Moss", Vector3.new(0.12 * r, 0.7 * r, 0.7 * r), cf * CFrame.new(0, -0.66 * r, 0) * UPRIGHT, zone.Colors.Accent, NEON, CYL)
	dp(m, "Tip", Vector3.one * (0.22 * r), cf * CFrame.new(0, 1.2 * r, 0), zone.Colors.Accent, NEON, BALL)
end

local function lightningRod(m: Model, pos: Vector3, r: number, rng: Random, zone: any, rot: CFrame)
	local cf = yaw(pos, rng)
	dp(m, "Rock", Vector3.new(0.3 * r, 0.7 * r, 0.7 * r), cf * CFrame.new(0, -0.8 * r, 0) * UPRIGHT, C.RockBlue, nil, CYL)
	dp(m, "Rod", Vector3.new(1.5 * r, 0.1 * r, 0.1 * r), cf * UPRIGHT, C.Silver, nil, CYL)
	dp(m, "Orb", Vector3.one * (0.3 * r), cf * CFrame.new(0, 0.8 * r, 0), zone.Colors.Accent, NEON, BALL)
	local pts = { Vector2.new(0.15 * r, 0.75 * r), Vector2.new(0.45 * r, 0.45 * r), Vector2.new(0.3 * r, 0.25 * r), Vector2.new(0.6 * r, -0.05 * r) }
	zigzag(m, CFrame.new(pos) * rot, pts, 0.07 * r, C.Bolt, NEON)
end

local function stormPuff(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	puff(m, yaw(pos, rng), r, RGB(140, 150, 190), RGB(115, 125, 170))
end

local function planet(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	local cols = { RGB(255, 160, 80), RGB(170, 120, 255), RGB(80, 220, 200), RGB(255, 120, 160) }
	dp(m, "Planet", Vector3.one * (1.2 * r), CFrame.new(pos), cols[rng:NextInteger(1, #cols)], nil, BALL)
	dp(m, "Ring", Vector3.new(0.05 * r, 2 * r, 2 * r), CFrame.new(pos) * CFrame.Angles(rng:NextNumber(-0.5, 0.5), rng:NextNumber(0, math.pi), 0) * UPRIGHT, RGB(255, 235, 180), nil, CYL)
end

local function satellite(m: Model, pos: Vector3, r: number, rng: Random, zone: any, _rot: CFrame)
	local cf = CFrame.new(pos) * randomTilt(rng, 0.4)
	dp(m, "Body", Vector3.new(0.45 * r, 0.45 * r, 0.7 * r), cf, C.Silver)
	for _, sx in { -1, 1 } do
		dp(m, "Panel", Vector3.new(0.9 * r, 0.04 * r, 0.42 * r), cf * CFrame.new(sx * 0.66 * r, 0, 0), RGB(70, 130, 255))
	end
	dp(m, "Dish", Vector3.new(0.06 * r, 0.5 * r, 0.5 * r), cf * CFrame.new(0, 0, -0.42 * r) * CFrame.Angles(0, math.pi / 2, 0), C.White, nil, CYL)
	dp(m, "Light", Vector3.one * (0.1 * r), cf * CFrame.new(0, 0.3 * r, 0), zone.Colors.Accent, NEON, BALL)
end

local function beacon(m: Model, pos: Vector3, r: number, _rng: Random, zone: any, _rot: CFrame)
	dp(m, "Pole", Vector3.new(1.4 * r, 0.1 * r, 0.1 * r), CFrame.new(pos) * UPRIGHT, C.Silver, nil, CYL)
	dp(m, "Ring", Vector3.new(0.06 * r, 0.6 * r, 0.6 * r), CFrame.new(pos + Vector3.new(0, 0.45 * r, 0)) * UPRIGHT, C.Gold, nil, CYL)
	dp(m, "Light", Vector3.one * (0.32 * r), CFrame.new(pos + Vector3.new(0, 0.75 * r, 0)), zone.Colors.Accent, NEON, BALL)
end

local function earth(m: Model, pos: Vector3, r: number, _rng: Random, _zone: any, _rot: CFrame)
	dp(m, "Ocean", Vector3.one * (2 * r), CFrame.new(pos), RGB(70, 150, 255), nil, BALL)
	for _, d in { Vector3.new(0.6, 0.3, 0.74), Vector3.new(-0.7, -0.1, 0.7), Vector3.new(0.1, -0.5, -0.86) } do
		dp(m, "Land", Vector3.one * (0.75 * r), CFrame.new(pos + d.Unit * 0.7 * r), RGB(110, 210, 90), nil, BALL)
	end
	dp(m, "Ice", Vector3.one * (0.6 * r), CFrame.new(pos + Vector3.new(0, 0.78 * r, 0)), C.White, nil, BALL)
end

local function moonRock(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	dp(m, "Rock", Vector3.one * (1.6 * r), CFrame.new(pos), RGB(195, 198, 212), nil, BALL)
	for _ = 1, 3 do
		local d = Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1))
		if d.Magnitude < 0.2 then
			d = Vector3.new(1, 0.3, 0)
		end
		dp(m, "Crater", Vector3.one * (0.45 * r), CFrame.new(pos + d.Unit * 0.68 * r), RGB(160, 163, 180), nil, BALL)
	end
end

local function iceCrystal(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	for k = 1, 3 do
		local off = Vector3.new(rng:NextNumber(-0.3, 0.3) * r, -0.1 * r * k, rng:NextNumber(-0.3, 0.3) * r)
		dp(m, "Ice", Vector3.new(0.3 * r, r * (1.4 - 0.3 * k), 0.3 * r), CFrame.new(pos + off) * randomTilt(rng, 0.5), RGB(190, 232, 255), nil, nil, 0.15)
	end
end

local function miniMoon(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, rot: CFrame)
	local frame = CFrame.new(pos) * rot * CFrame.Angles(0, 0, math.rad(rng:NextNumber(0, 60)))
	arc(m, frame, 0.8 * r, 0.8 * r, math.rad(-120), math.rad(120), 5, 0.3 * r, 0.25 * r, C.Moon, NEON)
end

local function starCluster(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, rot: CFrame)
	local frame = CFrame.new(pos) * rot
	local pts: { Vector2 } = {}
	for k = 1, 5 do
		local p = Vector2.new(rng:NextNumber(-0.85, 0.85) * r, rng:NextNumber(-0.6, 0.6) * r)
		pts[k] = p
		dp(m, "Star", Vector3.one * (rng:NextNumber(0.12, 0.26) * r), frame * CFrame.new(p.X, p.Y, 0), STARS[rng:NextInteger(1, #STARS)], NEON, BALL)
	end
	zigzag(m, frame, { pts[1], pts[2], pts[3], pts[4] }, 0.04 * r, C.White, NEON) -- constellation lines
end

local function cosmicCrystal(m: Model, pos: Vector3, r: number, rng: Random, zone: any, _rot: CFrame)
	local cols = { zone.Colors.Accent, RGB(180, 110, 255), RGB(255, 200, 90) }
	for k = 1, 3 do
		local off = Vector3.new(rng:NextNumber(-0.3, 0.3) * r, 0, rng:NextNumber(-0.3, 0.3) * r)
		dp(m, "Crystal", Vector3.new(0.34 * r, r * (1.5 - 0.35 * k), 0.34 * r), CFrame.new(pos + off) * randomTilt(rng, 0.5), cols[k], if k == 1 then NEON else nil)
	end
end

local function nebula(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	puff(m, yaw(pos, rng), r, RGB(200, 120, 255), RGB(255, 130, 220), 0.35)
end

local K: { [string]: Kind } = {
	GrassIsland = { Name = "GrassIsland", R = 14, Build = grassIsland },
	Cloud = { Name = "Cloud", R = 10, Build = cloud },
	Balloon = { Name = "Balloon", R = 7, Build = balloon },
	CandyCloud = { Name = "CandyCloud", R = 11, Build = candyCloud },
	RainbowArc = { Name = "RainbowArc", R = 22, Build = rainbowArc },
	Prism = { Name = "Prism", R = 9, Build = prism },
	Spire = { Name = "Spire", R = 14, Build = spire },
	LightningRod = { Name = "LightningRod", R = 10, Build = lightningRod },
	StormPuff = { Name = "StormPuff", R = 10, Build = stormPuff },
	Planet = { Name = "Planet", R = 14, Build = planet },
	Satellite = { Name = "Satellite", R = 8, Build = satellite },
	Beacon = { Name = "Beacon", R = 8, Build = beacon },
	Earth = { Name = "Earth", R = 50, Build = earth },
	MoonRock = { Name = "MoonRock", R = 12, Build = moonRock },
	IceCrystal = { Name = "IceCrystal", R = 9, Build = iceCrystal },
	MiniMoon = { Name = "MiniMoon", R = 10, Build = miniMoon },
	StarCluster = { Name = "StarCluster", R = 14, Build = starCluster },
	CosmicCrystal = { Name = "CosmicCrystal", R = 10, Build = cosmicCrystal },
	Nebula = { Name = "Nebula", R = 14, Build = nebula },
}

-- Per-zone cluster sequence (C_Sections refs) and the side each slot sits on (Left, Right, Down, Up).
local THEMES: { { Kind } } = {
	{ K.GrassIsland, K.Cloud, K.GrassIsland, K.Balloon, K.Cloud, K.GrassIsland, K.Cloud, K.GrassIsland },
	{ K.CandyCloud, K.RainbowArc, K.CandyCloud, K.Prism, K.CandyCloud, K.Prism, K.CandyCloud, K.CandyCloud },
	{ K.Spire, K.LightningRod, K.StormPuff, K.Spire, K.LightningRod, K.Spire, K.StormPuff, K.LightningRod },
	{ K.Planet, K.Satellite, K.Beacon, K.Planet, K.Satellite, K.Planet, K.Beacon, K.Earth },
	{ K.MoonRock, K.IceCrystal, K.MoonRock, K.MiniMoon, K.MoonRock, K.IceCrystal, K.MoonRock, K.IceCrystal },
	{ K.StarCluster, K.CosmicCrystal, K.Nebula, K.StarCluster, K.CosmicCrystal, K.StarCluster, K.Nebula, K.StarCluster },
}
local SLOTS = { "L", "R", "D", "R", "L", "U", "R", "L" }

local function buildDecor(ctx: Ctx, zone: any): Folder
	local CM = ctx.CorridorMath
	local hw, hh = CM.HALF_WIDTH, CM.HALF_HEIGHT
	local groundTop: number = ctx.ZonesConfig.GROUND_Y + 1
	local folder = Util.Folder("Zone_" .. zone.Id)
	local rng = Random.new(7000 + zone.Id) -- fixed seed: every rebuild places the same decor
	local theme = THEMES[(zone.Id - 1) % #THEMES + 1]
	local s0 = math.max(zone.StartS, HUB_CLEAR_S)
	local span = zone.EndS - s0
	for j, kind in theme do
		local r = kind.R * rng:NextNumber(0.85, 1.2)
		local s = s0 + span * (j - 0.5) / #theme + rng:NextNumber(-0.2, 0.2) * span / #theme
		-- keep clear of this zone's gate and the next one
		local lo, hi = math.max(s0, zone.StartS + r + 10), zone.EndS - r - 10
		s = if lo < hi then math.clamp(s, lo, hi) else (lo + hi) / 2
		local slot = SLOTS[(j - 1) % #SLOTS + 1]
		local ox: number, oy: number = 0, 0
		if slot == "L" or slot == "R" then
			ox = (if slot == "L" then -1 else 1) * (hw + 18 + r + rng:NextNumber(0, 45))
			oy = rng:NextNumber(-hh, hh + 15)
		elseif slot == "D" then
			ox = rng:NextNumber(-hw - 25, hw + 25)
			oy = -(hh + 18 + r + rng:NextNumber(0, 35))
		else
			ox = rng:NextNumber(-hw, hw)
			oy = hh + 18 + r + rng:NextNumber(0, 25)
		end
		local pos: Vector3 = CM.worldPos(s, ox, oy)
		if pos.Y - r < groundTop + 8 then
			pos = Vector3.new(pos.X, groundTop + 8 + r, pos.Z) -- never sink into the ground biomes
		end
		local m = Util.Model(kind.Name, folder)
		Util.Stream(m, Enum.ModelStreamingMode.Atomic)
		kind.Build(m, pos, r, rng, zone, CM.frameAt(s).Rotation)
	end
	return folder
end

---------------------------------------------------------------- storm clouds

local function buildCloud(ctx: Ctx, item: any, zone: any): Model
	local CM = ctx.CorridorMath
	local m = Util.Model(item.Id)
	Util.Stream(m, Enum.ModelStreamingMode.Persistent)
	for _, key in { "S", "Ox", "Oy", "Radius", "ZoneId" } do
		m:SetAttribute(key, item[key])
	end
	local R: number = item.Radius
	local frame: CFrame = CM.frameAt(item.S, item.Ox, item.Oy)
	local asset = Util.Asset(ctx, "CorridorProps", "StormCloud")
	if asset then
		Util.Fit(asset, 2 * R)
		asset:PivotTo(frame)
		asset.Name = "Visual"
		asset.Parent = m
		m.PrimaryPart = asset.PrimaryPart
	else
		local tint = (zone.Colors.Accent :: Color3):Lerp(C.CloudA, 0.8)
		local root = dp(m, "Root", Vector3.one * (1.25 * R), frame, C.CloudA, nil, BALL)
		dp(m, "Puff", Vector3.one * (0.9 * R), frame * CFrame.new(0.6 * R, 0.08 * R, 0.1 * R), C.CloudB, nil, BALL)
		dp(m, "Puff", Vector3.one * (0.85 * R), frame * CFrame.new(-0.58 * R, 0.02 * R, -0.12 * R), tint, nil, BALL)
		dp(m, "Puff", Vector3.one * (0.8 * R), frame * CFrame.new(0.05 * R, 0.45 * R, 0.05 * R), C.CloudB, nil, BALL)
		dp(m, "Puff", Vector3.one * (0.7 * R), frame * CFrame.new(-0.1 * R, -0.35 * R, 0.3 * R), C.CloudC, nil, BALL)
		local bolt = { Vector2.new(0.1 * R, -0.35 * R), Vector2.new(-0.15 * R, -0.75 * R), Vector2.new(0.18 * R, -0.95 * R), Vector2.new(-0.05 * R, -1.3 * R) }
		zigzag(m, frame, bolt, 0.12 * R, C.Bolt, NEON)
		m.PrimaryPart = root
	end
	return m
end

-- One flush per zone (gate + decor + that zone's clouds), each built outside the DataModel, then task.wait().
function Corridor.Build(ctx: Ctx): (number, number, string)
	Util.Clear(workspace, "SkyCorridor")
	local root = Util.Folder("SkyCorridor")
	local gates = Util.Folder("SectionGates", root)
	local decor = Util.Folder("FloatingDecor", root)
	local clouds = Util.Folder("StormClouds", root)
	root.Parent = workspace
	local plan = ctx.SpawnPlan.StormClouds()
	local placed = 0
	for _, zone in ctx.ZonesConfig.List do
		local gate = buildGate(ctx, zone)
		local zoneDecor = buildDecor(ctx, zone)
		local zoneClouds: { Model } = {}
		for _, item in plan do
			if item.ZoneId == zone.Id then
				table.insert(zoneClouds, buildCloud(ctx, item, zone))
			end
		end
		gate.Parent = gates
		zoneDecor.Parent = decor
		for _, c in zoneClouds do
			c.Parent = clouds
		end
		placed += #zoneClouds
		task.wait()
	end
	if placed ~= #plan then
		Util.Warn(ctx, string.format("placed %d of %d planned storm clouds (ZoneId outside ZonesConfig.List)", placed, #plan))
	end
	local parts, meshes = Util.Count(root)
	return parts, meshes, string.format("%d gates, %d storm clouds", #ctx.ZonesConfig.List, placed)
end

return Corridor
