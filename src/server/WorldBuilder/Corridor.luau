--!strict
-- Corridor (S3): workspace.SkyCorridor (Folder) along CorridorMath (20-degree climb from ORIGIN, 2,700 studs).
--   SectionGates/Gate_<z>  themed arch framing the 130 x 70 flight tunnel at each zone StartS (Model, Persistent).
--                          Gate_1 is the launch gateway: an upright torii (REF-059: vermilion pillars, blue flared roof,
--                          windmill on top) standing on the hub floor near its -Z edge; its lowest beam clears the
--                          flight window where the climb crosses it. Assets.CorridorProps.ArchGate_<z> replaces the
--                          primitives when inserted (Gate_1 upright on the hub floor, the others tilted with the climb).
--   FloatingDecor/Zone_<z> 12 themed clusters + 2 landmarks per zone outside the flight volume (one Model each, Atomic)
--   StormClouds/<Id>       one grey-purple cluster per SpawnPlan.StormClouds() entry (Model, Persistent)
-- Everything here is decor (no collide / touch / query / shadow) except Gate_1's footings and pillars. Frame space:
-- CorridorMath.frameAt(s) * CFrame.new(x, y, -d) = worldPos(s + d, x, y); gate parts stay outside |x| <= HALF_WIDTH,
-- |y| <= HALF_HEIGHT.
-- Z-fight: chained blocks (Util.Arc, Util.Zigzag) give neighbours different depths; stacked parts sink into each other
-- with their own top / bottom heights (numbers in the comments).
local Util = require(script.Parent.Util)

type Ctx = Util.Ctx
type Builder = (m: Model, pos: Vector3, r: number, rng: Random, zone: any, rot: CFrame) -> ()
type Kind = { Name: string, R: number, Build: Builder }

local RGB = Color3.fromRGB
local CYL, BALL = Enum.PartType.Cylinder, Enum.PartType.Ball
local NEON = Enum.Material.Neon
local UPRIGHT = Util.UPRIGHT
local arc, zigzag = Util.Arc, Util.Zigzag

local C = {
	White = RGB(250, 250, 255),
	Cream = RGB(255, 238, 205),
	Stone = RGB(232, 234, 242),
	Gold = RGB(255, 205, 70),
	Wood = RGB(205, 140, 85),
	Vermilion = RGB(240, 95, 70),
	Marble = RGB(244, 242, 248),
	Frieze = RGB(120, 186, 255),
	Roof = RGB(70, 110, 210),
	RoofRed = RGB(235, 90, 75),
	Yellow = RGB(255, 230, 90),
	Copper = RGB(205, 115, 65),
	CopperLight = RGB(240, 175, 105),
	RockBlue = RGB(95, 105, 140),
	Slate = RGB(70, 78, 98),
	Slate2 = RGB(88, 98, 122),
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
local DECOR_SPACING = 24 -- studs of corridor per floating decor cluster
local GATE1_EDGE_INSET = 9 -- Gate_1 stands this far inside the hub floor's -Z edge (clear of the rim and its posts)

local Corridor = {}

local function dp(parent: Instance, name: string, size: Vector3, cf: CFrame, color: Color3, material: Enum.Material?, shape: Enum.PartType?, transparency: number?): Part
	return Util.Part({ Name = name, Size = size, CFrame = cf, Color = color, Material = material, Shape = shape, Transparency = transparency, Parent = parent })
end

local CTX: Ctx? = nil -- set by Corridor.Build (asset lookups from the decor builders)

-- Day 2 P6: one sculpted cloud mesh (FlatCumulus / LayeredDeck / WispyRibbon / StormAnvil, flat base, baked top-light
-- gradient) about 2.2r wide, tinted `color`; the old 4-ball cluster stays as the fallback while the mesh is missing.
local function puff(parent: Instance, cf: CFrame, r: number, color: Color3, color2: Color3, transparency: number?, variant: string?)
	local a = CTX and Util.Asset(CTX, "CorridorProps", variant or "FlatCumulus")
	if a then
		Util.Fit(a, 2.2 * r)
		for _, d in a:GetDescendants() do
			if d:IsA("BasePart") then
				d.Color = color
				d.Transparency = transparency or 0
				d.CastShadow = false
			end
		end
		a.Name = "Puff"
		a:PivotTo(cf)
		a.Parent = parent
		return
	end
	dp(parent, "Puff", Vector3.one * (1.2 * r), cf, color, nil, BALL, transparency)
	dp(parent, "Puff", Vector3.one * (0.9 * r), cf * CFrame.new(0.62 * r, -0.12 * r, 0.1 * r), color2, nil, BALL, transparency)
	dp(parent, "Puff", Vector3.one * (0.85 * r), cf * CFrame.new(-0.6 * r, -0.1 * r, -0.12 * r), color2, nil, BALL, transparency)
	dp(parent, "Puff", Vector3.one * (0.8 * r), cf * CFrame.new(0.05 * r, 0.42 * r, -0.05 * r), color, nil, BALL, transparency)
end

local function yaw(pos: Vector3, rng: Random): CFrame
	return CFrame.new(pos) * CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), 0)
end

local function randomTilt(rng: Random, tilt: number): CFrame
	return CFrame.Angles(rng:NextNumber(-tilt, tilt), rng:NextNumber(0, math.pi), rng:NextNumber(-tilt, tilt))
end

-- Horizontal direction from a decor point toward the corridor centre line (x = 0).
local function faceCorridor(pos: Vector3): Vector3
	if math.abs(pos.X) < 1 then
		return Vector3.new(0, 0, 1)
	end
	return Vector3.new(if pos.X > 0 then -1 else 1, 0, 0)
end

-- Windmill of tower height h standing at base: white tower, red dome, gold hub, four blades turned toward `face`.
-- Blades start 0.1h out from the hub centre (no two overlap) and spin in a plane 0.22h out, clear of the tower.
local function windmill(m: Instance, base: Vector3, h: number, face: Vector3, spin: number)
	local d = 0.36 * h
	dp(m, "Tower", Vector3.new(h, d, d), CFrame.new(base + Vector3.new(0, 0.48 * h, 0)) * UPRIGHT, C.White, nil, CYL)
	dp(m, "Roof", Vector3.one * (0.46 * h), CFrame.new(base + Vector3.new(0, h, 0)), C.RoofRed, nil, BALL)
	local hub = base + Vector3.new(0, 0.82 * h, 0) + face * (0.22 * h)
	dp(m, "Hub", Vector3.one * (0.24 * h), CFrame.new(hub), C.Gold, nil, BALL)
	local rotor = CFrame.lookAt(hub, hub + face) * CFrame.Angles(0, 0, spin)
	local len = 0.64 * h
	local blades = {}
	for i = 0, 3 do
		table.insert(blades, dp(m, "Blade", Vector3.new(0.11 * h, len, (if i % 2 == 0 then 0.03 else 0.036) * h), rotor * CFrame.Angles(0, 0, i * math.pi / 2) * CFrame.new(0, 0.1 * h + len / 2, 0), if i % 2 == 0 then C.White else C.Cream))
	end
	Util.SpinBlades(blades, hub, face)
end

---------------------------------------------------------------- gates (frame = CorridorMath.frameAt(zone.StartS))

local function gate1Z(ctx: Ctx): number
	local hub = ctx.WorldConfig.Hub
	return hub.FloorCenter.Z - hub.FloorSize.Z / 2 + GATE1_EDGE_INSET
end

-- 1 Breeze Valley launch gateway, upright on the hub floor (world coordinates). Pillars at x = +-(HALF_WIDTH + 9).
-- Where the climb crosses the plane z = gate1Z the window top is about Y 53, so the lowest beam starts at Y 58.
-- World Y: footing floor - 0.1 .. floor + 2.9, pillar floor + 2.8 .. 66, bands floor + 7.2 / 49.2 (1.6 tall), nuki
-- 58 .. 62, plaque 61.2 .. 66.4 (gold frame 60.6 .. 67.0, thinner), shimaki 65.65 .. 69.15, roof 69.0 .. 72.2, roof
-- tips 72.1 .. 76.6 (0.5 past the roof ends, 0.2 deeper), mast 72.0 .. 78.0, rotor 6.5 in front (+Z, toward the spawn).
local function gate1(ctx: Ctx, g: Model, _frame: CFrame, _zone: any)
	local hw = ctx.CorridorMath.HALF_WIDTH
	local floorY: number = ctx.WorldConfig.Hub.TopY
	local z = gate1Z(ctx)
	local px = hw + 9
	local function at(x: number, y: number, dz: number?): CFrame
		return CFrame.new(x, y, z + (dz or 0))
	end
	local pillarBottom, pillarTop = floorY + 2.8, 66
	for _, sx in { -1, 1 } do
		-- owner 2026-12-07: "high quality, think ancient Roman pillar": a voxel Corinthian column (tools/art/vox_models.py)
		-- from the floor to the pillar top; the old pillar stays as an invisible collider so the gate blocks the same
		local col = Util.Asset(ctx, "Props", "RomanColumn")
		if col then
			local _, ext = col:GetBoundingBox()
			col:ScaleTo((pillarTop - floorY) / ext.Y)
			col:PivotTo(at(sx * px, floorY) * CFrame.Angles(0, math.rad(45), 0))
			col.Name = "Column"
			col.Parent = g
		else
			Util.Part({ Name = "Footing", Size = Vector3.new(9, 3, 9), CFrame = at(sx * px, floorY + 1.4), Color = C.Stone, Solid = true, Parent = g })
		end
		local pillar = Util.Part({
			Name = "Pillar", Shape = CYL, Size = Vector3.new(pillarTop - pillarBottom, 6.5, 6.5),
			CFrame = at(sx * px, (pillarTop + pillarBottom) / 2) * UPRIGHT, Color = C.Vermilion, Solid = true, Parent = g,
		})
		if col then
			pillar.Transparency = 1
		else
			for _, by in { floorY + 8, 50 } do
				dp(g, "Band", Vector3.new(1.6, 7.3, 7.3), at(sx * px, by) * UPRIGHT, C.Gold, nil, CYL)
			end
		end
	end
	local span = 2 * px
	if g:FindFirstChild("Column") then
		-- classical entablature on the Roman columns (owner 2026-12-07): architrave in two fasciae 66..70, a sky-blue frieze
		-- with the gold plaque 70..74, a gold band 74..74.8, the cornice 74.8..77 and a pediment 77..85 (two wedges whose
		-- tall faces meet in the middle). Each layer is a little deeper than the one under it, so no faces share a plane.
		local W = span + 14
		dp(g, "Architrave", Vector3.new(W, 2, 10.6), at(0, 67), C.Marble)
		dp(g, "Architrave", Vector3.new(W + 0.6, 2, 11.2), at(0, 69), C.Marble)
		dp(g, "Frieze", Vector3.new(W - 0.4, 4, 10.2), at(0, 72), C.Frieze)
		for k = -4, 4 do
			if k ~= 0 then
				dp(g, "Triglyph", Vector3.new(2.2, 3.4, 10.8), at(k * W / 10, 72.1), C.Marble)
			end
		end
		dp(g, "Plaque", Vector3.new(9, 3, 10.8), at(0, 72.1), C.White)
		dp(g, "PlaqueFrame", Vector3.new(10.4, 3.6, 10.5), at(0, 72.05), C.Gold)
		dp(g, "Band", Vector3.new(W + 1.2, 0.8, 12.2), at(0, 74.4), C.Gold)
		dp(g, "Cornice", Vector3.new(W + 4, 2.2, 13.4), at(0, 75.9), C.Marble)
		local half = (W + 2) / 2
		for _, sx in { -1, 1 } do
			Util.Wedge({ Name = "Pediment", Size = Vector3.new(12.2, 8, half), CFrame = at(sx * half / 2, 81) * CFrame.Angles(0, -sx * math.pi / 2, 0), Color = C.Marble, Parent = g })
		end
		dp(g, "Acroterion", Vector3.new(2.4, 2.4, 2.4), at(0, 85.9) * CFrame.Angles(0, 0, math.rad(45)), C.Gold)
		dp(g, "Mast", Vector3.new(2, 6, 2), at(0, 88.9, 1.2), C.Gold)
		dp(g, "Shaft", Vector3.new(1.2, 1.2, 6.5), at(0, 91.5, 4.3), C.Gold)
		local hubPos = Vector3.new(0, 91.5, z + 7.5)
		dp(g, "Hub", Vector3.one * 5.2, CFrame.new(hubPos), C.Gold, nil, BALL)
		local rotor = CFrame.lookAt(hubPos, hubPos + Vector3.new(0, 0, 1)) * CFrame.Angles(0, 0, math.rad(45))
		local blades = {}
		for i = 0, 3 do
			table.insert(blades, dp(g, "Blade", Vector3.new(2.4, 12, if i % 2 == 0 then 0.6 else 0.7), rotor * CFrame.Angles(0, 0, i * math.pi / 2) * CFrame.new(0, 8.2, 0), if i % 2 == 0 then C.White else C.Cream))
		end
		Util.SpinBlades(blades, hubPos, Vector3.new(0, 0, 1))
		return
	end
	dp(g, "Nuki", Vector3.new(span + 16, 4, 4.5), at(0, 60), C.Vermilion)
	dp(g, "Plaque", Vector3.new(9, 5.2, 2.2), at(0, 63.8), C.White)
	dp(g, "PlaqueFrame", Vector3.new(10.4, 6.4, 1.6), at(0, 63.8), C.Gold)
	dp(g, "Shimaki", Vector3.new(span + 22, 3.5, 6), at(0, 67.4), C.Vermilion)
	dp(g, "Kasagi", Vector3.new(span + 34, 3.2, 9), at(0, 70.6), C.Roof)
	local roofEnd = (span + 34) / 2
	for _, sx in { -1, 1 } do
		-- upturned roof tip: WedgePart whose tall back face (+Z local) turns outward (+-X)
		Util.Wedge({ Name = "RoofTip", Size = Vector3.new(9.4, 4.5, 14), CFrame = at(sx * (roofEnd + 0.5 - 7), 74.35) * CFrame.Angles(0, sx * math.pi / 2, 0), Color = C.Roof, Parent = g })
	end
	dp(g, "Mast", Vector3.new(2, 6, 2), at(0, 75), C.Gold)
	dp(g, "Shaft", Vector3.new(1.2, 1.2, 6.5), at(0, 78.5, 3.25), C.Gold)
	local hubPos = Vector3.new(0, 78.5, z + 6.5)
	dp(g, "Hub", Vector3.one * 5.2, CFrame.new(hubPos), C.Gold, nil, BALL)
	local rotor = CFrame.lookAt(hubPos, hubPos + Vector3.new(0, 0, 1)) * CFrame.Angles(0, 0, math.rad(45))
	local blades = {}
	for i = 0, 3 do
		table.insert(blades, dp(g, "Blade", Vector3.new(2.4, 12, if i % 2 == 0 then 0.6 else 0.7), rotor * CFrame.Angles(0, 0, i * math.pi / 2) * CFrame.new(0, 8.2, 0), if i % 2 == 0 then C.White else C.Cream))
	end
	Util.SpinBlades(blades, hubPos, Vector3.new(0, 0, 1))
end

local function prism(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	local cols = { RGB(255, 170, 225), RGB(170, 220, 255), RGB(200, 255, 230) }
	for k = 1, 3 do
		local off = Vector3.new(rng:NextNumber(-0.35, 0.35) * r, 0, rng:NextNumber(-0.35, 0.35) * r)
		dp(m, "Prism", Vector3.new(0.32 * r, r * (1.3 - 0.3 * k), 0.32 * r), CFrame.new(pos + off) * randomTilt(rng, 0.4), cols[k], nil, nil, 0.1)
	end
end

-- 2 Rainbow Cloudlands: four rainbow bands (upper half-ellipses, inner edge clears the tunnel corners) on clouds,
-- prism crystals (REF-067) at both feet.
local function gate2(ctx: Ctx, g: Model, frame: CFrame, zone: any)
	local hw, hh = ctx.CorridorMath.HALF_WIDTH, ctx.CorridorMath.HALF_HEIGHT
	local a0, b0 = hw * 1.5, hh * 1.6
	for k, col in RAINBOW do
		arc(g, frame, a0 + (k - 1) * 5, b0 + (k - 1) * 5, 0, math.pi, 8, 5, 6.4 - 0.4 * k, col)
	end
	local rng = Random.new(600 + zone.Id)
	for _, sx in { -1, 1 } do
		puff(g, frame * CFrame.new(sx * (a0 + 7.5), -4, 0), 10, C.White, RGB(255, 235, 250))
		prism(g, (frame * CFrame.new(sx * (a0 + 3), -16, 0)).Position, 14, rng, zone, CFrame.identity)
	end
end

-- 3 Thunder Spire (REF-075): two copper tesla towers on gold bases with stacked gold coils and copper balls, cyan
-- neon bolts arcing between them above the window. Frame Y: base -55 .. -45, tower -47 .. 39, coils 12.7 .. 34.8.
local function gate3(ctx: Ctx, g: Model, frame: CFrame, zone: any)
	local hw, hh = ctx.CorridorMath.HALF_WIDTH, ctx.CorridorMath.HALF_HEIGHT
	local tx = hw + 15
	for _, sx in { -1, 1 } do
		local x = sx * tx
		dp(g, "TowerBase", Vector3.new(10, 16, 16), frame * CFrame.new(x, -hh - 15, 0) * UPRIGHT, C.Gold, nil, CYL)
		dp(g, "Tower", Vector3.new(86, 8, 8), frame * CFrame.new(x, -4, 0) * UPRIGHT, C.Copper, nil, CYL)
		for k = 0, 3 do
			dp(g, "Coil", Vector3.new(2.6, 13, 13), frame * CFrame.new(x, 14 + 6.5 * k, 0) * UPRIGHT, C.Gold, nil, CYL)
		end
		dp(g, "Orb", Vector3.one * 14, frame * CFrame.new(x, hh + 9, 0), C.CopperLight, nil, BALL)
	end
	for b = 0, 1 do
		local pts: { Vector2 } = {}
		local n = 7 + b
		for i = 0, n do
			local x = -tx + 7 + (2 * tx - 14) * i / n
			pts[i + 1] = Vector2.new(x, hh + 9 + 6 * b + (if i % 2 == 0 then -3 else 4))
		end
		zigzag(g, frame * CFrame.new(0, 0, 2 * b), pts, if b == 0 then 2 else 1.2, zone.Colors.Accent, NEON)
	end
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

-- 5 Lunar Crater (REF-091): silver elliptic ring, a neon crescent moon above it and nine stars around its top.
local function gate5(ctx: Ctx, g: Model, frame: CFrame, _zone: any)
	local hw, hh = ctx.CorridorMath.HALF_WIDTH, ctx.CorridorMath.HALF_HEIGHT
	local a, b = hw * 1.5, hh * 1.62
	arc(g, frame, a, b, 0, 2 * math.pi, 16, 6, 6, C.Silver)
	arc(g, frame * CFrame.new(0, b + 15, 0) * CFrame.Angles(0, 0, math.rad(25)), 10, 10, math.rad(-120), math.rad(120), 5, 3.2, 3, C.Moon, NEON)
	for k = 0, 8 do
		local t = math.rad(15 + k * 18.75)
		dp(g, "Star", Vector3.one * (if k % 2 == 0 then 6 else 4.5), frame * CFrame.new(math.cos(t) * a * 1.13, math.sin(t) * b * 1.13, 0), C.Yellow, NEON, BALL)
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
	-- Gate_1 keeps the primitive torii: the ~190-stud ArchGate_1 mesh upright on the hub hung its floating rock feet
	-- over the launch pad and filled the hub view (qa/shots/pad.png, 2026-12-07)
	local asset = if zone.Id ~= 1 then Util.Asset(ctx, "CorridorProps", "ArchGate_" .. zone.Id) else nil
	if asset then
		-- S4 builds the gate at stud scale (opening ~144 x 84): keep it unless it cannot frame the 130-wide window
		Util.FitWidth(asset, 2 * CM.HALF_WIDTH + 20, 320, 2 * CM.HALF_WIDTH + 45)
		if zone.Id == 1 then
			-- tilted at s = 0 the ~190-tall gate would cut through the hub island and ground slab 1, so it stands
			-- upright on the hub floor (CorridorVFXClient hides Gate_1 at launch: ZoneEntered(1) fires then)
			local _, ext = asset:GetBoundingBox()
			asset:PivotTo(CFrame.new(0, ctx.WorldConfig.Hub.TopY - 0.5 + ext.Y / 2, gate1Z(ctx))) -- upright on the hub floor
		else
			asset:PivotTo(frame)
		end
		asset.Name = "Visual"
		asset.Parent = g
	else
		GATES[(zone.Id - 1) % #GATES + 1](ctx, g, frame, zone)
	end
	return g
end

---------------------------------------------------------------- floating decor clusters (r = rough bounding radius)

-- Voxel island (tools/art/vox_models.py, owner 2026-12-07: pixel style): the template, built at radius builtR, scaled to
-- r and placed with its grass top (the bounding-box top) at pos.Y + 0.15r. nil when the asset is missing.
local function voxIsland(m: Model, name: string, builtR: number, pos: Vector3, r: number, rng: Random): Model?
	local a = CTX and Util.Asset(CTX, "Props", name)
	if not a then
		return nil
	end
	a:ScaleTo(r / builtR)
	local _, ext = a:GetBoundingBox()
	a:PivotTo(CFrame.new(pos.X, pos.Y + 0.15 * r - ext.Y, pos.Z) * CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), 0))
	a.Parent = m
	return a
end

-- Voxel tree standing at base (bottom-centre pivot), height h.
local function voxTree(m: Model, base: CFrame, h: number, pink: boolean): boolean
	local a = CTX and Util.Asset(CTX, "Props", if pink then "VoxTreePink" else "VoxTree")
	if not a then
		return false
	end
	local _, ext = a:GetBoundingBox()
	a:ScaleTo(h / ext.Y)
	a:PivotTo(base)
	a.Parent = m
	return true
end

-- REF-057 floating grass isle: grass / dirt / rock tiers and two round trees. Island top = pos.Y + 0.15r.
local function grassIsland(m: Model, pos: Vector3, r: number, rng: Random, zone: any, _rot: CFrame)
	if voxIsland(m, "VoxIsland", 22, pos, r, rng) then
		for i, t in { Vector3.new(0.4, 0, 0.15), Vector3.new(-0.35, 0, -0.4) } do
			voxTree(m, CFrame.new(pos + Vector3.new(t.X * r, 0.15 * r - 0.05 * r, t.Z * r)) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0), 0.55 * r, i == 2 and rng:NextNumber() < 0.5)
		end
		return
	end
	local cf = yaw(pos, rng)
	dp(m, "Grass", Vector3.new(0.3 * r, 2 * r, 2 * r), cf * UPRIGHT, zone.Colors.GroundTop, nil, CYL)
	dp(m, "Dirt", Vector3.new(0.45 * r, 1.7 * r, 1.7 * r), cf * CFrame.new(0, -0.33 * r, 0) * UPRIGHT, C.Dirt, nil, CYL)
	dp(m, "Rock", Vector3.new(0.5 * r, 0.95 * r, 0.95 * r), cf * CFrame.new(0, -0.72 * r, 0) * UPRIGHT, C.Dirt2, nil, CYL)
	for _, t in { Vector3.new(0.5, 0, 0.2), Vector3.new(-0.42, 0, -0.5) } do
		local base = cf * CFrame.new(t.X * r, 0.15 * r, t.Z * r)
		dp(m, "Trunk", Vector3.new(0.4 * r, 0.1 * r, 0.1 * r), base * CFrame.new(0, 0.18 * r, 0) * UPRIGHT, C.Trunk, nil, CYL)
		dp(m, "Leaves", Vector3.one * (0.42 * r), base * CFrame.new(0, 0.55 * r, 0), C.Leaf, nil, BALL)
	end
end

-- Breeze Valley windmill hill: grass isle with a windmill turned toward the corridor.
local function windmillIsle(m: Model, pos: Vector3, r: number, rng: Random, zone: any, rot: CFrame)
	grassIsland(m, pos, r, rng, zone, rot)
	windmill(m, pos + Vector3.new(0, 0.13 * r, 0), 0.75 * r, faceCorridor(pos), rng:NextNumber(0, 1.5))
end

-- Landmark: big grass isle with a raised hill, a windmill on the hill and hanging rocks underneath.
local function bigIsland(m: Model, pos: Vector3, r: number, rng: Random, zone: any, rot: CFrame)
	if voxIsland(m, "VoxIslandBig", 40, pos, r, rng) then
		local top = pos.Y + 0.15 * r - 0.05 * r
		windmill(m, Vector3.new(pos.X - 0.2 * r, top, pos.Z + 0.1 * r), 0.7 * r, faceCorridor(pos), rng:NextNumber(0, 1.5))
		for i, t in { Vector3.new(0.35, 0, -0.3), Vector3.new(0.3, 0, 0.35), Vector3.new(-0.45, 0, -0.35) } do
			voxTree(m, CFrame.new(pos.X + t.X * r, top, pos.Z + t.Z * r) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0), 0.4 * r, i == 2)
		end
		return
	end
	grassIsland(m, pos, r, rng, zone, rot)
	local hill = pos + Vector3.new(-0.25 * r, 0, 0.1 * r)
	dp(m, "Hill", Vector3.new(0.22 * r, 1.1 * r, 1.1 * r), CFrame.new(hill + Vector3.new(0, 0.24 * r, 0)) * UPRIGHT, (zone.Colors.GroundTop :: Color3):Lerp(Color3.new(1, 1, 1), 0.15), nil, CYL)
	windmill(m, hill + Vector3.new(0, 0.33 * r, 0), 0.55 * r, faceCorridor(pos), rng:NextNumber(0, 1.5))
	for k = 1, 3 do
		local a = k * 2.1
		dp(m, "HangRock", Vector3.new(0.22 * r, 0.5 * r, 0.22 * r), CFrame.new(pos + Vector3.new(math.cos(a) * 0.42 * r, -0.62 * r, math.sin(a) * 0.42 * r)) * CFrame.Angles(0.2, a, 0.15), C.Dirt2)
	end
end

local function cloud(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	puff(m, yaw(pos, rng), r, C.White, RGB(240, 248, 255), nil, if rng:NextNumber() < 0.35 then "WispyRibbon" else "FlatCumulus")
end

local function cloudBank(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	puff(m, yaw(pos, rng), r, C.White, RGB(240, 248, 255), nil, "LayeredDeck")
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

-- Pastel cloud island with two lollipops (REF-064).
local function candyIsle(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	puff(m, yaw(pos, rng), 0.6 * r, PASTEL[rng:NextInteger(1, #PASTEL)], C.White)
	for _, ox in { -0.3, 0.32 } do
		local b = pos + Vector3.new(ox * r, 0.25 * r, rng:NextNumber(-0.2, 0.2) * r)
		dp(m, "Stick", Vector3.new(0.5 * r, 0.05 * r, 0.05 * r), CFrame.new(b + Vector3.new(0, 0.25 * r, 0)) * UPRIGHT, C.White, nil, CYL)
		dp(m, "Candy", Vector3.new(0.07 * r, 0.36 * r, 0.36 * r), CFrame.new(b + Vector3.new(0, 0.62 * r, 0)) * CFrame.Angles(0, rng:NextNumber(0, math.pi), 0), RAINBOW[rng:NextInteger(1, #RAINBOW)], nil, CYL)
	end
end

-- REF-065 rainbow arc in the corridor's cross plane, `bands` bands of n segments, cloud puffs at the feet.
local function rainbowBands(m: Model, pos: Vector3, r: number, rot: CFrame, bands: number, n: number)
	local frame = CFrame.new(pos) * rot * CFrame.new(0, -0.3 * r, 0)
	local w = 0.36 / bands -- band thickness as a fraction of r
	for k = 1, bands do
		local shrink = (k - 1) * w * r
		arc(m, frame, 0.95 * r - shrink, 0.75 * r - shrink, 0, math.pi, n, w * r, (0.16 - 0.015 * k) * r, RAINBOW[(k - 1) % #RAINBOW + 1])
	end
	for _, sx in { -1, 1 } do
		dp(m, "Puff", Vector3.one * (0.3 * r), frame * CFrame.new(sx * 0.83 * r, 0, 0), C.White, nil, BALL)
		dp(m, "Puff", Vector3.one * (0.22 * r), frame * CFrame.new(sx * 0.98 * r, -0.05 * r, 0.08 * r), C.White, nil, BALL)
	end
end

local function rainbowArc(m: Model, pos: Vector3, r: number, _rng: Random, _zone: any, rot: CFrame)
	rainbowBands(m, pos, r, rot, 3, 5)
end

local function giantRainbow(m: Model, pos: Vector3, r: number, _rng: Random, _zone: any, rot: CFrame)
	rainbowBands(m, pos, r, rot, 4, 7)
end

-- REF-072 storm peak: `count` slate blocks with glowing cyan moss caps (0.06w wider, 0.025r above each top) over a
-- tilted base rock.
local function peaks(m: Model, pos: Vector3, r: number, rng: Random, zone: any, count: number)
	for i = 1, count do
		local h = r * rng:NextNumber(0.9, 1.6) * (1 - 0.12 * (i - 1))
		local w = r * rng:NextNumber(0.28, 0.4)
		local a = i * 2.4
		local off = if i == 1 then Vector3.zero else Vector3.new(math.cos(a), 0, math.sin(a)) * (0.32 * r)
		local cf = CFrame.new(pos + off + Vector3.new(0, h * 0.1 - 0.15 * r * (i - 1), 0)) * CFrame.Angles(rng:NextNumber(-0.12, 0.12), rng:NextNumber(0, math.pi), rng:NextNumber(-0.12, 0.12))
		dp(m, "Peak", Vector3.new(w, h, w), cf, if i % 2 == 0 then C.Slate2 else C.Slate)
		dp(m, "Moss", Vector3.new(w * 1.12, 0.09 * r, w * 1.12), cf * CFrame.new(0, h / 2 - 0.02 * r, 0), zone.Colors.Accent, NEON)
	end
	dp(m, "BaseRock", Vector3.new(0.5 * r, 0.6 * r, 0.5 * r), CFrame.new(pos - Vector3.new(0, 0.55 * r, 0)) * CFrame.Angles(0.3, rng:NextNumber(0, math.pi), 0.25), C.Slate)
end

local function spire(m: Model, pos: Vector3, r: number, rng: Random, zone: any, _rot: CFrame)
	peaks(m, pos, r, rng, zone, 3)
end

local function stormPeak(m: Model, pos: Vector3, r: number, rng: Random, zone: any, _rot: CFrame)
	peaks(m, pos, r, rng, zone, 5)
	puff(m, yaw(pos + Vector3.new(0.6 * r, 0.5 * r, 0), rng), 0.3 * r, RGB(140, 150, 190), RGB(115, 125, 170))
	puff(m, yaw(pos + Vector3.new(-0.55 * r, 0.3 * r, 0.3 * r), rng), 0.25 * r, RGB(140, 150, 190), RGB(115, 125, 170))
end

local function lightningRod(m: Model, pos: Vector3, r: number, rng: Random, zone: any, rot: CFrame)
	local cf = yaw(pos, rng)
	dp(m, "Rock", Vector3.new(0.3 * r, 0.7 * r, 0.7 * r), cf * CFrame.new(0, -0.8 * r, 0) * UPRIGHT, C.RockBlue, nil, CYL)
	dp(m, "Rod", Vector3.new(1.5 * r, 0.1 * r, 0.1 * r), cf * UPRIGHT, C.Silver, nil, CYL)
	dp(m, "Orb", Vector3.one * (0.3 * r), cf * CFrame.new(0, 0.8 * r, 0), zone.Colors.Accent, NEON, BALL)
	local pts = { Vector2.new(0.15 * r, 0.75 * r), Vector2.new(0.45 * r, 0.45 * r), Vector2.new(0.3 * r, 0.25 * r), Vector2.new(0.6 * r, -0.05 * r) }
	zigzag(m, CFrame.new(pos) * rot, pts, 0.07 * r, zone.Colors.Accent, NEON)
end

local function stormPuff(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	puff(m, yaw(pos, rng), r, C.White, C.White, nil, "StormAnvil")
end

-- REF-074 crackling thunder rock: slate boulder inside a tilted cyan neon ring.
local function thunderRock(m: Model, pos: Vector3, r: number, rng: Random, zone: any, _rot: CFrame)
	dp(m, "Boulder", Vector3.one * (1.1 * r), CFrame.new(pos), C.Slate2, nil, BALL)
	arc(m, CFrame.new(pos) * CFrame.Angles(rng:NextNumber(0.3, 0.7), rng:NextNumber(0, math.pi), 0), 0.85 * r, 0.85 * r, 0, 2 * math.pi, 8, 0.08 * r, 0.06 * r, zone.Colors.Accent, NEON)
end

local function planet(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	local cols = { RGB(255, 160, 80), RGB(170, 120, 255), RGB(80, 220, 200), RGB(255, 120, 160) }
	dp(m, "Planet", Vector3.one * (1.2 * r), CFrame.new(pos), cols[rng:NextInteger(1, #cols)], nil, BALL)
	dp(m, "Ring", Vector3.new(0.05 * r, 2 * r, 2 * r), CFrame.new(pos) * CFrame.Angles(rng:NextNumber(-0.5, 0.5), rng:NextNumber(0, math.pi), 0) * UPRIGHT, RGB(255, 235, 180), nil, CYL)
end

-- Landmark: big ringed planet with a two-tone ring (thicknesses 0.03r / 0.04r) and a small moon.
local function ringedPlanet(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	local tilt = CFrame.new(pos) * CFrame.Angles(rng:NextNumber(-0.4, 0.4), rng:NextNumber(0, math.pi), rng:NextNumber(0.2, 0.4))
	dp(m, "Planet", Vector3.one * (1.1 * r), CFrame.new(pos), RGB(255, 170, 90), nil, BALL)
	dp(m, "Ring", Vector3.new(0.03 * r, 2 * r, 2 * r), tilt * UPRIGHT, RGB(255, 225, 160), nil, CYL)
	dp(m, "RingInner", Vector3.new(0.04 * r, 1.55 * r, 1.55 * r), tilt * UPRIGHT, RGB(255, 195, 120), nil, CYL)
	dp(m, "Moon", Vector3.one * (0.22 * r), CFrame.new(pos + Vector3.new(0.85 * r, 0.5 * r, 0.2 * r)), C.White, nil, BALL)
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

-- REF-082 orbital holo-ring: thin cyan neon ring roughly facing the corridor.
local function holoRing(m: Model, pos: Vector3, r: number, rng: Random, zone: any, rot: CFrame)
	arc(m, CFrame.new(pos) * rot * CFrame.Angles(0, rng:NextNumber(-0.6, 0.6), 0), r, r, 0, 2 * math.pi, 10, 0.06 * r, 0.05 * r, zone.Colors.Accent, NEON)
end

local function earth(m: Model, pos: Vector3, r: number, _rng: Random, _zone: any, _rot: CFrame)
	dp(m, "Ocean", Vector3.one * (2 * r), CFrame.new(pos), RGB(70, 150, 255), nil, BALL)
	for _, d in { Vector3.new(0.6, 0.3, 0.74), Vector3.new(-0.7, -0.1, 0.7), Vector3.new(0.1, -0.5, -0.86) } do
		dp(m, "Land", Vector3.one * (0.75 * r), CFrame.new(pos + d.Unit * 0.7 * r), RGB(110, 210, 90), nil, BALL)
	end
	dp(m, "Ice", Vector3.one * (0.6 * r), CFrame.new(pos + Vector3.new(0, 0.78 * r, 0)), C.White, nil, BALL)
end

-- REF-088 cratered moon rock: pale sphere (diameter 1.6r) with `craters` darker crater balls on its surface.
local function crateredRock(m: Model, pos: Vector3, r: number, rng: Random, craters: number)
	dp(m, "Rock", Vector3.one * (1.6 * r), CFrame.new(pos), RGB(205, 208, 222), nil, BALL)
	for _ = 1, craters do
		local d = Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1))
		if d.Magnitude < 0.2 then
			d = Vector3.new(1, 0.3, 0)
		end
		dp(m, "Crater", Vector3.one * (rng:NextNumber(0.3, 0.45) * r), CFrame.new(pos + d.Unit * 0.68 * r), RGB(165, 168, 186), nil, BALL)
	end
end

local function moonRock(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	crateredRock(m, pos, r, rng, 3)
end

local function bigMoon(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	crateredRock(m, pos, r, rng, 6)
end

local function iceCrystal(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	for k = 1, 3 do
		local off = Vector3.new(rng:NextNumber(-0.3, 0.3) * r, -0.1 * r * k, rng:NextNumber(-0.3, 0.3) * r)
		dp(m, "Ice", Vector3.new(0.3 * r, r * (1.4 - 0.3 * k), 0.3 * r), CFrame.new(pos + off) * randomTilt(rng, 0.5), RGB(190, 232, 255), if k == 1 then NEON else nil, nil, if k == 1 then 0 else 0.15)
	end
end

-- Landmark: flat crater isle (rock disc top 0.15r, darker pit disc top 0.18r) with an ice crystal cluster.
local function craterIsle(m: Model, pos: Vector3, r: number, rng: Random, zone: any, rot: CFrame)
	dp(m, "Rock", Vector3.new(0.3 * r, 1.6 * r, 1.6 * r), CFrame.new(pos) * UPRIGHT, RGB(200, 203, 216), nil, CYL)
	dp(m, "Under", Vector3.new(0.5 * r, 1.0 * r, 1.0 * r), CFrame.new(pos - Vector3.new(0, 0.3 * r, 0)) * UPRIGHT, RGB(160, 163, 180), nil, CYL)
	dp(m, "Pit", Vector3.new(0.32 * r, 0.6 * r, 0.6 * r), CFrame.new(pos + Vector3.new(0.3 * r, 0.02 * r, 0.1 * r)) * UPRIGHT, RGB(150, 152, 170), nil, CYL)
	iceCrystal(m, pos + Vector3.new(-0.35 * r, 0.45 * r, -0.1 * r), 0.55 * r, rng, zone, rot)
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

-- Landmark (REF-098): seven big star nodes linked by gold neon lines in the corridor's cross plane.
local function constellation(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, rot: CFrame)
	local frame = CFrame.new(pos) * rot * CFrame.Angles(0, rng:NextNumber(-0.5, 0.5), 0)
	local pts: { Vector2 } = {}
	for k = 1, 7 do
		local a = (k - 1) / 7 * 2 * math.pi + rng:NextNumber(-0.3, 0.3)
		local d = rng:NextNumber(0.35, 0.95) * r
		pts[k] = Vector2.new(math.cos(a) * d, math.sin(a) * d * 0.7)
		dp(m, "Star", Vector3.one * (rng:NextNumber(0.07, 0.12) * r), frame * CFrame.new(pts[k].X, pts[k].Y, 0), STARS[rng:NextInteger(1, #STARS)], NEON, BALL)
	end
	zigzag(m, frame, pts, 0.025 * r, RGB(255, 225, 120), NEON)
end

local function cosmicCrystal(m: Model, pos: Vector3, r: number, rng: Random, zone: any, _rot: CFrame)
	local cols = { zone.Colors.Accent, RGB(180, 110, 255), RGB(255, 200, 90) }
	for k = 1, 3 do
		local off = Vector3.new(rng:NextNumber(-0.3, 0.3) * r, 0, rng:NextNumber(-0.3, 0.3) * r)
		dp(m, "Crystal", Vector3.new(0.34 * r, r * (1.5 - 0.35 * k), 0.34 * r), CFrame.new(pos + off) * randomTilt(rng, 0.5), cols[k], if k == 1 then NEON else nil)
	end
end

-- REF-096 cosmic crystal asteroid: purple rock with gold and magenta neon crystals pointing out of it.
local function asteroid(m: Model, pos: Vector3, r: number, rng: Random, zone: any, _rot: CFrame)
	dp(m, "Rock", Vector3.one * (1.2 * r), CFrame.new(pos), RGB(95, 60, 150), nil, BALL)
	local cols = { RGB(255, 200, 90), zone.Colors.Accent }
	for i = 1, 4 do
		local dir = Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(-0.6, 1), rng:NextNumber(-1, 1))
		if dir.Magnitude < 0.2 then
			dir = Vector3.new(0.3, 1, 0) -- never straight up (CFrame.lookAt needs a non-vertical look)
		end
		dir = dir.Unit
		dp(m, "Crystal", Vector3.new(0.16 * r, 0.5 * r, 0.16 * r), CFrame.lookAt(pos + dir * 0.6 * r, pos + dir * 2 * r) * CFrame.Angles(-math.pi / 2, 0, 0), cols[i % 2 + 1], NEON)
	end
end

local function nebula(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	puff(m, yaw(pos, rng), 1.3 * r, RGB(200, 120, 255), RGB(255, 130, 220), 0.35, "WispyRibbon")
end

-- Landmark (REF-097): neon star core inside three gold / neon rings of different radii (never coplanar).
local function astrolabe(m: Model, pos: Vector3, r: number, rng: Random, zone: any, _rot: CFrame)
	dp(m, "Core", Vector3.one * (0.35 * r), CFrame.new(pos), RGB(255, 240, 140), NEON, BALL)
	arc(m, CFrame.new(pos) * CFrame.Angles(rng:NextNumber(0, 0.5), rng:NextNumber(0, math.pi), 0), r, r, 0, 2 * math.pi, 8, 0.08 * r, 0.07 * r, C.Gold)
	arc(m, CFrame.new(pos) * CFrame.Angles(math.pi / 2 + rng:NextNumber(-0.3, 0.3), rng:NextNumber(0, math.pi), 0), 0.78 * r, 0.78 * r, 0, 2 * math.pi, 8, 0.07 * r, 0.06 * r, zone.Colors.Accent, NEON)
	arc(m, CFrame.new(pos) * CFrame.Angles(rng:NextNumber(0, 0.4), rng:NextNumber(0, math.pi), math.pi / 2), 0.58 * r, 0.58 * r, 0, 2 * math.pi, 8, 0.06 * r, 0.05 * r, C.Gold)
end

local K: { [string]: Kind } = {
	GrassIsland = { Name = "GrassIsland", R = 22, Build = grassIsland },
	WindmillIsle = { Name = "WindmillIsle", R = 26, Build = windmillIsle },
	BigIsland = { Name = "BigIsland", R = 40, Build = bigIsland },
	Cloud = { Name = "Cloud", R = 15, Build = cloud },
	CloudBank = { Name = "CloudBank", R = 32, Build = cloudBank },
	Balloon = { Name = "Balloon", R = 11, Build = balloon },
	CandyCloud = { Name = "CandyCloud", R = 16, Build = candyCloud },
	CandyIsle = { Name = "CandyIsle", R = 20, Build = candyIsle },
	RainbowArc = { Name = "RainbowArc", R = 32, Build = rainbowArc },
	GiantRainbow = { Name = "GiantRainbow", R = 55, Build = giantRainbow },
	Prism = { Name = "Prism", R = 13, Build = prism },
	Spire = { Name = "Spire", R = 22, Build = spire },
	StormPeak = { Name = "StormPeak", R = 40, Build = stormPeak },
	LightningRod = { Name = "LightningRod", R = 15, Build = lightningRod },
	StormPuff = { Name = "StormPuff", R = 15, Build = stormPuff },
	ThunderRock = { Name = "ThunderRock", R = 16, Build = thunderRock },
	Planet = { Name = "Planet", R = 20, Build = planet },
	RingedPlanet = { Name = "RingedPlanet", R = 45, Build = ringedPlanet },
	Satellite = { Name = "Satellite", R = 12, Build = satellite },
	Beacon = { Name = "Beacon", R = 12, Build = beacon },
	HoloRing = { Name = "HoloRing", R = 22, Build = holoRing },
	Earth = { Name = "Earth", R = 60, Build = earth },
	MoonRock = { Name = "MoonRock", R = 18, Build = moonRock },
	BigMoon = { Name = "BigMoon", R = 55, Build = bigMoon },
	CraterIsle = { Name = "CraterIsle", R = 30, Build = craterIsle },
	IceCrystal = { Name = "IceCrystal", R = 13, Build = iceCrystal },
	MiniMoon = { Name = "MiniMoon", R = 15, Build = miniMoon },
	StarCluster = { Name = "StarCluster", R = 22, Build = starCluster },
	Constellation = { Name = "Constellation", R = 60, Build = constellation },
	CosmicCrystal = { Name = "CosmicCrystal", R = 15, Build = cosmicCrystal },
	Asteroid = { Name = "Asteroid", R = 16, Build = asteroid },
	Nebula = { Name = "Nebula", R = 22, Build = nebula },
	Astrolabe = { Name = "Astrolabe", R = 30, Build = astrolabe },
}

-- Per-zone cluster sequence (C_Sections refs) and the side each slot sits on (Left, Right, Down, Up).
local THEMES: { { Kind } } = {
	{ K.GrassIsland, K.Cloud, K.WindmillIsle, K.Balloon, K.Cloud, K.GrassIsland, K.Cloud, K.WindmillIsle, K.Balloon, K.Cloud, K.GrassIsland, K.Cloud },
	{ K.CandyCloud, K.RainbowArc, K.Prism, K.CandyIsle, K.CandyCloud, K.Prism, K.CandyCloud, K.CandyIsle, K.Prism, K.RainbowArc, K.CandyCloud, K.Prism },
	{ K.Spire, K.LightningRod, K.StormPuff, K.ThunderRock, K.Spire, K.StormPuff, K.LightningRod, K.Spire, K.ThunderRock, K.StormPuff, K.Spire, K.LightningRod },
	{ K.Planet, K.Satellite, K.Beacon, K.HoloRing, K.Planet, K.Satellite, K.Beacon, K.Planet, K.HoloRing, K.Satellite, K.Beacon, K.Planet },
	{ K.MoonRock, K.IceCrystal, K.MoonRock, K.MiniMoon, K.IceCrystal, K.MoonRock, K.IceCrystal, K.MoonRock, K.MiniMoon, K.IceCrystal, K.MoonRock, K.IceCrystal },
	{ K.StarCluster, K.CosmicCrystal, K.Nebula, K.Asteroid, K.StarCluster, K.CosmicCrystal, K.StarCluster, K.Nebula, K.Asteroid, K.StarCluster, K.CosmicCrystal, K.Nebula },
}
local SLOTS = { "L", "R", "D", "R", "L", "U", "R", "L", "D", "L", "R", "U" }
-- Two landmarks per zone: { kind, slot } at 35 % and 75 % of the zone.
local LANDMARKS: { { { any } } } = {
	{ { K.BigIsland, "L" }, { K.CloudBank, "R" } },
	{ { K.GiantRainbow, "L" }, { K.CandyIsle, "R" } },
	{ { K.StormPeak, "L" }, { K.StormPeak, "R" } },
	{ { K.RingedPlanet, "L" }, { K.Earth, "D" } },
	{ { K.BigMoon, "R" }, { K.CraterIsle, "L" } },
	{ { K.Constellation, "U" }, { K.Astrolabe, "R" } },
}

-- World position of a cluster of radius r at corridor (s, ox, oy): lifted clear of the ground biomes, then pushed
-- sideways if the lift (or a big radius) brought it into the flight window.
local function placeDecor(ctx: Ctx, s: number, ox: number, oy: number, r: number): Vector3
	local CM = ctx.CorridorMath
	local groundTop: number = ctx.ZonesConfig.GROUND_Y + 1
	local pos: Vector3 = CM.worldPos(s, ox, oy)
	if pos.Y - r < groundTop + 16 then -- clear of the ground slabs and their banks (bank tops ~13.4 above)
		pos = Vector3.new(pos.X, groundTop + 16 + r, pos.Z)
	end
	local s2, ox2, oy2 = CM.toCorridor(pos)
	if math.abs(ox2) < CM.HALF_WIDTH + r + 6 and math.abs(oy2) < CM.HALF_HEIGHT + r + 6 then
		pos = CM.worldPos(s2, (if ox2 < 0 then -1 else 1) * (CM.HALF_WIDTH + r + 20), oy2)
	end
	return pos
end

local function slotOffsets(ctx: Ctx, slot: string, r: number, rng: Random, gap: number, spread: number): (number, number)
	local hw, hh = ctx.CorridorMath.HALF_WIDTH, ctx.CorridorMath.HALF_HEIGHT
	if slot == "L" or slot == "R" then
		return (if slot == "L" then -1 else 1) * (hw + gap + r + rng:NextNumber(0, spread)), rng:NextNumber(-hh, hh + 15)
	elseif slot == "D" then
		return rng:NextNumber(-hw - 25, hw + 25), -(hh + gap + r + rng:NextNumber(0, spread * 0.8))
	end
	return rng:NextNumber(-hw, hw), hh + gap + r + rng:NextNumber(0, spread * 0.6)
end

local function buildDecor(ctx: Ctx, zone: any): Folder
	local CM = ctx.CorridorMath
	local folder = Util.Folder("Zone_" .. zone.Id)
	local rng = Random.new(7000 + zone.Id) -- fixed seed: every rebuild places the same decor
	local theme = THEMES[(zone.Id - 1) % #THEMES + 1]
	local s0 = math.max(zone.StartS, HUB_CLEAR_S)
	local span = zone.EndS - s0
	local rot = CM.frameAt(s0).Rotation -- the corridor is straight: one cross-plane orientation
	local function put(kind: Kind, s: number, slot: string, gap: number, spread: number)
		local r = kind.R * rng:NextNumber(0.85, 1.2)
		-- keep clear of this zone's gate and the next one
		local lo, hi = math.max(s0, zone.StartS + r + 10), zone.EndS - r - 10
		s = if lo < hi then math.clamp(s, lo, hi) else (lo + hi) / 2
		local ox, oy = slotOffsets(ctx, slot, r, rng, gap, spread)
		local m = Util.Model(kind.Name, folder)
		Util.Stream(m, Enum.ModelStreamingMode.Atomic)
		kind.Build(m, placeDecor(ctx, s, ox, oy, r), r, rng, zone, rot)
		-- Day 2 P5: the vista behind Gate_1 is symmetric from spawn - every side cluster in zone 1 gets a mirror twin
		if zone.Id == 1 and (slot == "L" or slot == "R") then
			local twin = Util.Model(kind.Name, folder)
			Util.Stream(twin, Enum.ModelStreamingMode.Atomic)
			kind.Build(twin, placeDecor(ctx, s, -ox, oy, r), r, rng, zone, rot)
		end
	end
	-- one cluster per ~24 studs (at least the 12 theme kinds), so the long space sections are as busy as Breeze Valley
	local n = math.max(#theme, math.floor(span / DECOR_SPACING))
	for j = 1, n do
		local s = s0 + span * (j - 0.5) / n + rng:NextNumber(-0.2, 0.2) * span / n
		put(theme[(j - 1) % #theme + 1], s, SLOTS[(j - 1) % #SLOTS + 1], 18, 45)
	end
	for j, lm in LANDMARKS[(zone.Id - 1) % #LANDMARKS + 1] do
		put(lm[1] :: Kind, s0 + span * (if j == 1 then 0.35 else 0.75), lm[2] :: string, 30, 20)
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
	-- Day 2 P6: the visual follows the biome (hitbox, position and drain are SpawnPlan / FlightServer, unchanged):
	-- Z1-3 StormAnvil + blinking branched bolt, Z4 spinning plasma mine + ion debris, Z5 cryo-meteorite with an amber
	-- warning glow, Z6 spinning void rift facing the flyer. Client: CorridorVFXClient (SpinBlade, StormFlash, HazardPulse).
	local CS = game:GetService("CollectionService")
	local kind = if zone.Id >= 6 then "VoidRift" elseif zone.Id == 5 then "CryoShard" elseif zone.Id == 4 then "PlasmaMine" else "StormAnvil"
	local asset = Util.Asset(ctx, "CorridorProps", kind) or Util.Asset(ctx, "CorridorProps", "StormCloud")
	if asset then
		-- the mesh, not the asset's invisible Root part: it carries the lights and is what spins
		local body = (asset:FindFirstChildWhichIsA("MeshPart", true) or asset.PrimaryPart) :: BasePart
		local function light(color: Color3, brightness: number, range: number): PointLight
			local l = Instance.new("PointLight")
			l.Color, l.Brightness, l.Range, l.Shadows = color, brightness, range, false
			l.Parent = body
			return l
		end
		local spin = Random.new(math.floor(item.S * 100))
		if kind == "VoidRift" then
			Util.Fit(asset, 2.3 * R)
			asset:PivotTo(frame * CFrame.Angles(0, math.pi, 0)) -- mesh front (-Z) turned to face the incoming flyer
			light(RGB(230, 90, 255), 2.5, 2.2 * R)
			Util.SpinBlades({ body }, frame.Position, frame.LookVector)
		elseif kind == "CryoShard" then
			Util.Fit(asset, 2 * R)
			asset:PivotTo(frame * randomTilt(spin, 0.6))
			-- amber warning halo: a soft glow sprite behind the rock (a neon shell ball read as a brown disc)
			local ok, ids = pcall(function()
				return require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UIAssetIds")) :: any
			end)
			if ok and ids.vfx_glow then
				local bb = Instance.new("BillboardGui")
				bb.Name, bb.Size, bb.LightInfluence, bb.MaxDistance = "WarnGlow", UDim2.fromScale(3.2 * R, 3.2 * R), 0, 900
				local img = Instance.new("ImageLabel")
				img.Size, img.BackgroundTransparency, img.Image = UDim2.fromScale(1, 1), 1, ids.vfx_glow
				img.ImageColor3, img.ImageTransparency = RGB(255, 140, 50), 0.25
				img.Parent = bb
				bb.Parent = body
			end
			CS:AddTag(light(RGB(255, 150, 70), 2, 2.4 * R), "HazardPulse")
		elseif kind == "PlasmaMine" then
			Util.Fit(asset, 1.7 * R)
			local axis = (frame.UpVector + frame.RightVector * spin:NextNumber(-0.6, 0.6)).Unit
			asset:PivotTo(frame * randomTilt(spin, 0.5))
			local debris = { body }
			for k = 1, 3 do
				local a = k * 2.1 + spin:NextNumber(0, 0.5)
				local off = frame.RightVector * math.cos(a) * 1.15 * R + frame.LookVector * math.sin(a) * 1.15 * R
				table.insert(debris, dp(asset, "IonDebris", Vector3.new(0.22, 0.14, 0.3) * R, CFrame.new(frame.Position + off) * randomTilt(spin, 1), if k == 2 then RGB(120, 240, 255) else RGB(70, 78, 110), if k == 2 then NEON else nil))
			end
			light(RGB(120, 230, 255), 2, 2.2 * R)
			Util.SpinBlades(debris, frame.Position, axis)
		else
			Util.Fit(asset, 2 * R)
			asset:PivotTo(frame * CFrame.Angles(0, spin:NextNumber(0, 2 * math.pi), 0))
			local bolt = Util.Asset(ctx, "CorridorProps", "BoltBranch")
			if bolt then
				Util.Fit(bolt, 1.1 * R)
				local _, ext = asset:GetBoundingBox()
				bolt:PivotTo(frame * CFrame.new(spin:NextNumber(-0.2, 0.2) * R, -0.35 * ext.Y - 0.5 * R, 0) * CFrame.Angles(0, spin:NextNumber(0, 2 * math.pi), 0))
				for _, d in bolt:GetDescendants() do
					if d:IsA("MeshPart") then
						d.Material, d.Color, d.Transparency, d.CastShadow = NEON, RGB(200, 240, 255), 1, false
						CS:AddTag(d, "StormFlash") -- hidden until the client blinks it
						local l = Instance.new("PointLight")
						l.Color, l.Brightness, l.Range, l.Shadows, l.Enabled = RGB(190, 230, 255), 6, 3 * R, false, false
						l.Parent = d
					end
				end
				bolt.Name = "Bolt"
				bolt.Parent = asset
			end
		end
		asset.Name = "Visual"
		asset.Parent = m
		m.PrimaryPart = asset.PrimaryPart or body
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
	CTX = ctx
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
	return parts, meshes, string.format("%d gates (Gate_1 = hub launch torii), 12 clusters + 2 landmarks per zone, %d storm clouds", #ctx.ZonesConfig.List, placed)
end

return Corridor
