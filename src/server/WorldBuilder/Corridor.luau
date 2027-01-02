--!strict
-- Corridor (S3): workspace.SkyCorridor (Folder) along CorridorMath (20-degree climb from ORIGIN, 2,700 studs).
--   SectionGates/Gate_<z>  themed arch framing the 130 x 70 flight tunnel at each zone StartS (Model, Persistent).
--                          Gate_1 is the launch gateway: an upright torii (REF-059: vermilion pillars, blue flared roof,
--                          windmill on top) standing on the hub floor near its -Z edge; its lowest beam clears the
--                          flight window where the climb crosses it. Assets.CorridorProps.ArchGate_<z> replaces the
--                          primitives when inserted (Gate_1 upright on the hub floor, the others tilted with the climb).
--   FloatingDecor/Zone_<z> per zone, outside the flight volume (one Model each, Atomic): framing Beats every ~100
--                          studs (paired side props, rings / arches round the tunnel), 12+ themed clusters with
--                          small accents, and 2 far mega-landmarks 150-300 studs off the corridor line
--                          SectionWalls lines both sides, SectionFloor lies below, and the section ends in GateWall_<z + 1>:
--                          a wall of its own matter across the corridor with the next gate in its middle (2026-12-26)
--                          (all of that is built; Calm.luau leaves about a third of it standing, 2026-12-31)
--   StormClouds/<Id>       one grey-purple cluster per SpawnPlan.StormClouds() entry (Model, Persistent)
-- Everything here is decor (no collide / touch / query / shadow) except Gate_1's footings and pillars. Frame space:
-- CorridorMath.frameAt(s) * CFrame.new(x, y, -d) = worldPos(s + d, x, y); gate parts stay outside |x| <= HALF_WIDTH,
-- |y| <= HALF_HEIGHT.
-- Z-fight: chained blocks (Util.Arc, Util.Zigzag) give neighbours different depths; stacked parts sink into each other
-- with their own top / bottom heights (numbers in the comments).
local Util = require(script.Parent.Util)
local Calm = require(script.Parent.Calm)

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

local HUB_CLEAR_S = 70 -- no floating decor before this s (the hub island and the launch area)
local DECOR_SPACING = 24 -- studs of corridor per floating decor cluster
local GATE1_EDGE_INSET = 9 -- Gate_1 stands this far inside the hub floor's -Z edge (clear of the rim and its posts)

local Corridor = {}

local function dp(parent: Instance, name: string, size: Vector3, cf: CFrame, color: Color3, material: Enum.Material?, shape: Enum.PartType?, transparency: number?): Part
	return Util.Part({ Name = name, Size = size, CFrame = cf, Color = color, Material = material, Shape = shape, Transparency = transparency, Voxel = true, Parent = parent })
end

local CTX: Ctx? = nil -- set by Corridor.Build (asset lookups from the decor builders)

-- Day 2 P6: one sculpted cloud mesh (FlatCumulus / LayeredDeck / WispyRibbon / StormAnvil, flat base, baked top-light
-- gradient) about 2.2r wide, tinted `color`; the old 4-ball cluster stays as the fallback while the mesh is missing.
local function puff(parent: Instance, cf: CFrame, r: number, color: Color3, color2: Color3, transparency: number?, variant: string?): Model?
	local a = CTX and Util.Asset(CTX, "CorridorProps", variant or "FlatCumulus")
	if a then
		Util.Fit(a, 2.2 * r)
		for _, d in a:GetDescendants() do
			if d:IsA("BasePart") and d.Transparency < 1 then -- the invisible Root stays invisible
				d.Color = color
				d.Transparency = transparency or 0
				d.CastShadow = false
			end
		end
		a.Name = "Puff"
		a:PivotTo(cf)
		a.Parent = parent
		return a
	end
	dp(parent, "Puff", Vector3.one * (1.2 * r), cf, color, nil, BALL, transparency)
	dp(parent, "Puff", Vector3.one * (0.9 * r), cf * CFrame.new(0.62 * r, -0.12 * r, 0.1 * r), color2, nil, BALL, transparency)
	dp(parent, "Puff", Vector3.one * (0.85 * r), cf * CFrame.new(-0.6 * r, -0.1 * r, -0.12 * r), color2, nil, BALL, transparency)
	dp(parent, "Puff", Vector3.one * (0.8 * r), cf * CFrame.new(0.05 * r, 0.42 * r, -0.05 * r), color, nil, BALL, transparency)
	return nil
end

-- Day 2 P7: one CorridorProps mesh fitted to a 2r bounding size and centred on cf (every CorridorProp pivots on its
-- bounding-box centre), optionally tinted (vertex colours multiply Color). nil while the asset is missing.
local function meshProp(m: Instance, name: string, cf: CFrame, r: number, tint: Color3?): Model?
	local a = CTX and Util.Asset(CTX, "CorridorProps", name)
	if not a then
		return nil
	end
	Util.Fit(a, 2 * r)
	for _, d in a:GetDescendants() do
		if d:IsA("BasePart") then
			d.CastShadow = false
			if tint then
				d.Color = tint
			end
			if (name == "TideRing" and d.Name ~= name) or name == "HaloRing" then -- round the whole tunnel their Glow was a flat white shape as Neon
				d.Material = Enum.Material.SmoothPlastic
			elseif name == "LightSeed" and d.Name ~= name then -- (Neon is some three times as bright as its colour: the lamps of First Light were bare white discs)
				d.Color = RGB(136, 72, 24)
			end
		end
	end
	a:PivotTo(cf)
	a.Parent = m
	return a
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
	-- the launch torii stands on the 220-wide hub floor and every flight leaves through its middle, so it keeps its
	-- Day 4 width when the flight window grows (Day 5: HALF_WIDTH 65 -> 100)
	local px = math.min(hw, 65) + 9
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
		dp(m, "Prism", Vector3.new(0.32 * r, r * (1.3 - 0.3 * k), 0.32 * r), CFrame.new(pos + off) * randomTilt(rng, 0.4), cols[k])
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
		-- Day 5 wider window: the opening is about 0.76 of the mesh's width, so 2 * HALF_WIDTH + 78 clears the window
		Util.FitWidth(asset, 2 * CM.HALF_WIDTH + 60, 2 * CM.HALF_WIDTH + 140, 2 * CM.HALF_WIDTH + 78)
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
		if zone.Id == 12 then -- Day 17: the Astral Pantheon crown turns slowly round the flight line (CorridorVFXClient SpinBlade)
			local blades: { BasePart } = {}
			for _, d in asset:GetDescendants() do
				if d:IsA("BasePart") and d.Transparency < 1 then
					table.insert(blades, d)
				end
			end
			Util.SpinBlades(blades, frame.Position, frame.LookVector)
		end
	else
		-- Day 18: gate1 is the launch torii, built upright on the hub floor in world space, so a later section whose mesh
		-- is missing (7 and 13 wrap to it) takes the pillared arch instead of standing a second torii on the hub
		local k = (zone.Id - 1) % #GATES + 1
		GATES[if k == 1 and zone.Id > 1 then #GATES else k](ctx, g, frame, zone)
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

-- REF-065 rainbow arch (RainbowArch mesh: four bands, cloud feet) roughly in the corridor's cross plane.
local function rainbowArc(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, rot: CFrame)
	meshProp(m, "RainbowArch", CFrame.new(pos) * rot * CFrame.Angles(0, rng:NextNumber(-0.7, 0.7), 0), r)
end

-- REF-064 / 067 pastel sky pagoda with a crystal spire (CrystalPagoda mesh), slightly off-plumb.
local function pagoda(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	meshProp(m, "CrystalPagoda", yaw(pos, rng) * CFrame.Angles(rng:NextNumber(-0.12, 0.12), 0, rng:NextNumber(-0.12, 0.12)), r)
end

-- Pastel cloud shelf (LayeredDeck).
local function cloudShelf(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	puff(m, yaw(pos, rng), r, PASTEL[rng:NextInteger(1, #PASTEL)], C.White, nil, "LayeredDeck")
end

-- REF-071 / 073 tilted faceted basalt columns with cyan rune bands (BasaltSpire mesh).
local function spire(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	meshProp(m, "BasaltSpire", CFrame.new(pos) * randomTilt(rng, 0.3), r)
end

-- Landmark: three basalt spires of falling height round one base, two storm puffs drifting past.
local function stormPeak(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	for i, k in { 1, 0.7, 0.55 } do
		local a = i * 2.4
		local off = if i == 1 then Vector3.zero else Vector3.new(math.cos(a) * 0.5 * r, -0.3 * r, math.sin(a) * 0.5 * r)
		meshProp(m, "BasaltSpire", CFrame.new(pos + off) * randomTilt(rng, 0.2), k * r)
	end
	puff(m, yaw(pos + Vector3.new(0.6 * r, 0.5 * r, 0), rng), 0.3 * r, RGB(140, 150, 190), RGB(115, 125, 170))
	puff(m, yaw(pos + Vector3.new(-0.55 * r, 0.3 * r, 0.3 * r), rng), 0.25 * r, RGB(140, 150, 190), RGB(115, 125, 170))
end

-- REF-071 floating rune monolith: a tilted basalt slab with two glowing rune strips through it (0.01r proud of each face).
local function monolith(m: Model, pos: Vector3, r: number, rng: Random, zone: any, _rot: CFrame)
	local cf = CFrame.new(pos) * CFrame.Angles(rng:NextNumber(-0.25, 0.25), rng:NextNumber(0, 2 * math.pi), rng:NextNumber(-0.25, 0.25))
	dp(m, "Slab", Vector3.new(0.7 * r, 2 * r, 0.3 * r), cf, C.Slate)
	for k, y in { 0.35, -0.1 } do
		dp(m, "Rune", Vector3.new((0.45 - 0.1 * k) * r, 0.07 * r, 0.32 * r), cf * CFrame.new(0, y * r, 0), zone.Colors.Accent, NEON)
	end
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

-- REF-090 faceted lunar asteroid cluster (three moon rocks with ice crystals, LunarAsteroid mesh), tumbled at random.
local function moonRock(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	meshProp(m, "LunarAsteroid", CFrame.new(pos) * randomTilt(rng, math.pi), r)
end

-- Landmark: a far smooth pale moon (a neon one bloomed to a white blob at night) with two asteroid moonlets.
local function bigMoon(m: Model, pos: Vector3, r: number, rng: Random, zone: any, rot: CFrame)
	dp(m, "Moon", Vector3.one * (1.6 * r), CFrame.new(pos), RGB(222, 226, 244), nil, BALL)
	for k = 1, 2 do
		local a = k * 2.6 + rng:NextNumber(0, 0.6)
		moonRock(m, pos + Vector3.new(math.cos(a) * 1.2 * r, (k - 1.5) * 0.7 * r, math.sin(a) * 1.2 * r), 0.28 * r, rng, zone, rot)
	end
end

local function iceCrystal(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	for k = 1, 3 do
		local off = Vector3.new(rng:NextNumber(-0.3, 0.3) * r, -0.1 * r * k, rng:NextNumber(-0.3, 0.3) * r)
		dp(m, "Ice", Vector3.new(0.3 * r, r * (1.4 - 0.3 * k), 0.3 * r), CFrame.new(pos + off) * randomTilt(rng, 0.5), if k == 1 then RGB(70, 150, 220) else RGB(190, 232, 255), if k == 1 then NEON else nil)
	end
end

-- Landmark: flat crater isle (rock disc top 0.15r, darker pit disc top 0.18r), a broken moon-temple arch standing on it
-- toward the corridor and an ice crystal cluster.
local function craterIsle(m: Model, pos: Vector3, r: number, rng: Random, zone: any, rot: CFrame)
	dp(m, "Rock", Vector3.new(0.3 * r, 1.6 * r, 1.6 * r), CFrame.new(pos) * UPRIGHT, RGB(200, 203, 216), nil, CYL)
	dp(m, "Under", Vector3.new(0.5 * r, 1.0 * r, 1.0 * r), CFrame.new(pos - Vector3.new(0, 0.3 * r, 0)) * UPRIGHT, RGB(160, 163, 180), nil, CYL)
	dp(m, "Pit", Vector3.new(0.32 * r, 0.6 * r, 0.6 * r), CFrame.new(pos + Vector3.new(0.3 * r, 0.02 * r, 0.1 * r)) * UPRIGHT, RGB(150, 152, 170), nil, CYL)
	local p = pos + Vector3.new(-0.2 * r, 0.15 * r + 0.42 * r, 0.3 * r)
	meshProp(m, "MoonTempleArch", CFrame.lookAt(p, p + faceCorridor(pos)), 0.42 * r)
	iceCrystal(m, pos + Vector3.new(-0.35 * r, 0.45 * r, -0.35 * r), 0.55 * r, rng, zone, rot)
end

-- Z5 small broken moon-temple arch (MoonTempleArch mesh) drifting at a tilt.
local function moonArch(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	meshProp(m, "MoonTempleArch", CFrame.new(pos) * randomTilt(rng, 0.45), r)
end

-- Z6 floating marble-and-gold ruin pillar (RuinPillar mesh), leaning.
local function ruinPillar(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	meshProp(m, "RuinPillar", CFrame.new(pos) * randomTilt(rng, 0.35), r)
end

-- Z6 crystal comet (CrystalComet mesh, head at -Z): head up the climb, tail streaming back toward the flyer.
local function comet(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, rot: CFrame)
	meshProp(m, "CrystalComet", CFrame.new(pos) * rot * CFrame.Angles(rng:NextNumber(-0.4, 0.4), rng:NextNumber(-0.7, 0.7), 0), r)
end

-- Landmark: a floating gold-floored ruin, five marble pillars of mixed height in a broken ring.
local function ruinTemple(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	dp(m, "Floor", Vector3.new(0.12 * r, 2 * r, 2 * r), CFrame.new(pos) * UPRIGHT, C.Gold, nil, CYL)
	dp(m, "Under", Vector3.new(0.3 * r, 1.5 * r, 1.5 * r), CFrame.new(pos - Vector3.new(0, 0.2 * r, 0)) * UPRIGHT, RGB(120, 90, 170), nil, CYL)
	for k = 1, 5 do
		local a = k * 2 * math.pi / 5 + rng:NextNumber(-0.2, 0.2)
		local h = rng:NextNumber(0.3, 0.5) * r -- pillar half height (Fit 2h: height is the mesh's longest side)
		meshProp(m, "RuinPillar", CFrame.new(pos + Vector3.new(math.cos(a) * 0.75 * r, 0.06 * r + h, math.sin(a) * 0.75 * r)) * CFrame.Angles(0, a, 0), h)
	end
end

local function cosmicCrystal(m: Model, pos: Vector3, r: number, rng: Random, zone: any, _rot: CFrame)
	local cols = { zone.Colors.Accent, RGB(180, 110, 255), RGB(255, 200, 90) }
	for k = 1, 3 do
		local off = Vector3.new(rng:NextNumber(-0.3, 0.3) * r, 0, rng:NextNumber(-0.3, 0.3) * r)
		dp(m, "Crystal", Vector3.new(0.34 * r, r * (1.5 - 0.35 * k), 0.34 * r), CFrame.new(pos + off) * randomTilt(rng, 0.5), cols[k], if k == 1 then NEON else nil)
	end
end

-- REF-096 cosmic crystal asteroid: a violet-tinted LunarAsteroid, tumbled.
local function asteroid(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	meshProp(m, "LunarAsteroid", CFrame.new(pos) * randomTilt(rng, math.pi), r, RGB(200, 160, 255))
end

local function nebula(m: Model, pos: Vector3, r: number, rng: Random, _zone: any, _rot: CFrame)
	puff(m, yaw(pos, rng), 1.3 * r, RGB(200, 120, 255), RGB(255, 130, 220), nil, "WispyRibbon")
end

-- Landmark (REF-097): neon star core inside three gold / neon rings of different radii (never coplanar).
local function astrolabe(m: Model, pos: Vector3, r: number, rng: Random, zone: any, _rot: CFrame)
	dp(m, "Core", Vector3.one * (0.35 * r), CFrame.new(pos), RGB(255, 240, 140), NEON, BALL)
	arc(m, CFrame.new(pos) * CFrame.Angles(rng:NextNumber(0, 0.5), rng:NextNumber(0, math.pi), 0), r, r, 0, 2 * math.pi, 8, 0.08 * r, 0.07 * r, C.Gold)
	arc(m, CFrame.new(pos) * CFrame.Angles(math.pi / 2 + rng:NextNumber(-0.3, 0.3), rng:NextNumber(0, math.pi), 0), 0.78 * r, 0.78 * r, 0, 2 * math.pi, 8, 0.07 * r, 0.06 * r, zone.Colors.Accent, NEON)
	arc(m, CFrame.new(pos) * CFrame.Angles(rng:NextNumber(0, 0.4), rng:NextNumber(0, math.pi), math.pi / 2), 0.58 * r, 0.58 * r, 0, 2 * math.pi, 8, 0.06 * r, 0.05 * r, C.Gold)
end

-- Day 3 P6 stepped stud-voxel props (tools/art/sky_props.py: one vertex-coloured mesh + one Neon glow mesh each), turned
-- at random about the world vertical; each falls back to its older primitive cousin while its asset is missing.
local function voxProp(name: string, fallback: (Model, Vector3, number, Random, any, CFrame) -> (), tilt: number)
	return function(m: Model, pos: Vector3, r: number, rng: Random, zone: any, rot: CFrame)
		local cf = CFrame.new(pos) * CFrame.Angles(rng:NextNumber(-tilt, tilt), rng:NextNumber(0, 2 * math.pi), rng:NextNumber(-tilt, tilt))
		if not meshProp(m, name, cf, r) then
			fallback(m, pos, r, rng, zone, rot)
		end
	end
end
local stormCitadel = voxProp("StormCitadel", spire, 0.05)
local lightningMonolith = voxProp("LightningMonolith", monolith, 0.12)
local stormIsle = voxProp("StormIsle", thunderRock, 0.05)
local stationModule = voxProp("StationModule", satellite, 0.35)
local facetedPlanet = voxProp("FacetedPlanet", planet, 0.3)
local orbitBeacon = voxProp("OrbitBeacon", beacon, 0.1)
local skyTemple = voxProp("SkyTemple", bigIsland, 0)
local galaxyMonolith = voxProp("GalaxyMonolith", ruinTemple, 0.08)
-- Day 16: sections 7-9 (tools/art/sky_props.py)
local magmaBoulder = voxProp("MagmaBoulder", asteroid, 0.6)
local lavaSpire = voxProp("LavaSpire", monolith, 0.08)
local magmaIsle = voxProp("MagmaIsle", thunderRock, 0.05)
local volcanoMega = voxProp("VolcanoMega", bigIsland, 0)
local ringHighway = voxProp("RingHighway", holoRing, 0.3)
local frozenComet = voxProp("FrozenComet", comet, 0.4)
local frostIsle = voxProp("FrostIsle", iceCrystal, 0.05)
local saturnGiant = voxProp("SaturnGiant", ringedPlanet, 0.3)
local beamRing = voxProp("BeamRing", holoRing, 0.35)
local ufoSaucer = voxProp("UfoSaucer", satellite, 0.15)
local techPlate = voxProp("TechPlate", satellite, 0.08)
local mothership = voxProp("Mothership", planet, 0.05)
-- Day 17: sections 10-12 (tools/art/sky_props.py; docs/DAY17_SECTIONS_PETS_DESIGN.md 1.3-1.5)
local lensRing = voxProp("LensRing", holoRing, 0.35)
local stretchRock = voxProp("StretchRock", asteroid, 0.6)
local wreckShard = voxProp("WreckShard", satellite, 0.35)
local photonOrb = voxProp("PhotonOrb", comet, 0.4)
local blackHoleMega = voxProp("BlackHoleMega", ringedPlanet, 0.3)
local templeIsle = voxProp("TempleIsle", bigIsland, 0)
local columnRow = voxProp("ColumnRow", ruinPillar, 0.05)
local boltPillar = voxProp("BoltPillar", lightningRod, 0.05)
local laurelCloud = voxProp("LaurelCloud", cloud, 0)
local olympusPeak = voxProp("OlympusPeak", stormPeak, 0)
local starChartDisc = voxProp("StarChartDisc", holoRing, 0.3)
local signRing = voxProp("SignRing", holoRing, 0.35)
local glassObelisk = voxProp("GlassObelisk", monolith, 0.08)
local starLantern = voxProp("StarLantern", beacon, 0.1)
local pantheonDome = voxProp("PantheonDome", ruinTemple, 0)
-- Day 18: sections 13-16 (tools/art/sky_props.py; docs/DAY17_SECTIONS_PETS_DESIGN.md 1.6-1.9; their megas stand upright)
local hourglassIsle = voxProp("HourglassIsle", bigIsland, 0)
local cogRing = voxProp("CogRing", holoRing, 0.35)
local fossilRib = voxProp("FossilRib", moonArch, 0.05)
local sundialStone = voxProp("SundialStone", moonRock, 0.3)
local grandHourglass = voxProp("GrandHourglass", ruinTemple, 0.15)
local branchBridge = voxProp("BranchBridge", bigIsland, 0.05)
local vineHoop = voxProp("VineHoop", holoRing, 0.3)
local leafIsle = voxProp("LeafIsle", grassIsland, 0)
local lanternFruit = voxProp("LanternFruit", balloon, 0.1)
local worldTreeCrown = voxProp("WorldTreeCrown", bigIsland, 0)
local reefIsle = voxProp("ReefIsle", candyIsle, 0.05)
local tideRing = voxProp("TideRing", holoRing, 0.3)
local shellSpire = voxProp("ShellSpire", spire, 0.08)
local pearlStar = voxProp("PearlStar", comet, 0.4)
local greatPearl = voxProp("GreatPearl", planet, 0)
local dawnShard = voxProp("DawnShard", cosmicCrystal, 0.12)
local haloRing = voxProp("HaloRing", holoRing, 0.35)
local firstIsle = voxProp("FirstIsle", grassIsland, 0)
local lightSeed = voxProp("LightSeed", beacon, 0.2)
-- First Light's mega: the sun mesh and, behind it, a soft glow sprite on one of its parts (a Gui, not a part; as
-- buildCloud's WarnGlow)
local newbornSunMesh = voxProp("NewbornSun", planet, 0)
local function newbornSun(m: Model, pos: Vector3, r: number, rng: Random, zone: any, rot: CFrame)
	newbornSunMesh(m, pos, r, rng, zone, rot)
	local body = m:FindFirstChildWhichIsA("BasePart", true)
	local ok, ids = pcall(function()
		return require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UIAssetIds")) :: any
	end)
	if body and ok and ids.vfx_glow then
		local bb = Instance.new("BillboardGui")
		bb.Name, bb.Size, bb.LightInfluence, bb.MaxDistance = "SunGlow", UDim2.fromScale(2 * r, 2 * r), 0, 3000
		local img = Instance.new("ImageLabel")
		img.Size, img.BackgroundTransparency, img.Image = UDim2.fromScale(1, 1), 1, ids.vfx_glow
		img.ImageColor3, img.ImageTransparency = RGB(255, 244, 200), 0.35
		img.Parent = bb
		bb.Parent = body
	end
end
local function rainbowMega(m: Model, pos: Vector3, r: number, rng: Random, zone: any, rot: CFrame)
	if not meshProp(m, "RainbowArch", CFrame.new(pos) * rot * CFrame.Angles(0, rng:NextNumber(-0.5, 0.5), 0), r) then
		rainbowArc(m, pos, r, rng, zone, rot)
	end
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
	CloudShelf = { Name = "CloudShelf", R = 24, Build = cloudShelf },
	RainbowArc = { Name = "RainbowArc", R = 34, Build = rainbowArc },
	GiantRainbow = { Name = "GiantRainbow", R = 70, Build = rainbowArc },
	Pagoda = { Name = "Pagoda", R = 22, Build = pagoda },
	Prism = { Name = "Prism", R = 13, Build = prism },
	Spire = { Name = "Spire", R = 22, Build = spire },
	StormPeak = { Name = "StormPeak", R = 40, Build = stormPeak },
	LightningRod = { Name = "LightningRod", R = 15, Build = lightningRod },
	StormPuff = { Name = "StormPuff", R = 15, Build = stormPuff },
	ThunderRock = { Name = "ThunderRock", R = 16, Build = thunderRock },
	Monolith = { Name = "Monolith", R = 12, Build = monolith },
	Planet = { Name = "Planet", R = 20, Build = planet },
	RingedPlanet = { Name = "RingedPlanet", R = 45, Build = ringedPlanet },
	Satellite = { Name = "Satellite", R = 12, Build = satellite },
	Beacon = { Name = "Beacon", R = 12, Build = beacon },
	HoloRing = { Name = "HoloRing", R = 22, Build = holoRing },
	Earth = { Name = "Earth", R = 60, Build = earth },
	MoonRock = { Name = "MoonRock", R = 16, Build = moonRock },
	BigMoon = { Name = "BigMoon", R = 55, Build = bigMoon },
	CraterIsle = { Name = "CraterIsle", R = 30, Build = craterIsle },
	IceCrystal = { Name = "IceCrystal", R = 13, Build = iceCrystal },
	MoonArch = { Name = "MoonArch", R = 16, Build = moonArch },
	RuinPillar = { Name = "RuinPillar", R = 16, Build = ruinPillar },
	Comet = { Name = "Comet", R = 16, Build = comet },
	RuinTemple = { Name = "RuinTemple", R = 40, Build = ruinTemple },
	CosmicCrystal = { Name = "CosmicCrystal", R = 15, Build = cosmicCrystal },
	Asteroid = { Name = "Asteroid", R = 14, Build = asteroid },
	Nebula = { Name = "Nebula", R = 22, Build = nebula },
	Astrolabe = { Name = "Astrolabe", R = 30, Build = astrolabe },
	StormCitadel = { Name = "StormCitadel", R = 24, Build = stormCitadel },
	LightningMonolith = { Name = "LightningMonolith", R = 15, Build = lightningMonolith },
	StormIsle = { Name = "StormIsle", R = 18, Build = stormIsle },
	StationModule = { Name = "StationModule", R = 15, Build = stationModule },
	FacetedPlanet = { Name = "FacetedPlanet", R = 22, Build = facetedPlanet },
	OrbitBeacon = { Name = "OrbitBeacon", R = 13, Build = orbitBeacon },
	SkyTemple = { Name = "SkyTemple", R = 60, Build = skyTemple },
	GalaxyMonolith = { Name = "GalaxyMonolith", R = 60, Build = galaxyMonolith },
	RainbowMega = { Name = "RainbowMega", R = 90, Build = rainbowMega },
	MagmaBoulder = { Name = "MagmaBoulder", R = 14, Build = magmaBoulder },
	LavaSpire = { Name = "LavaSpire", R = 15, Build = lavaSpire },
	MagmaIsle = { Name = "MagmaIsle", R = 20, Build = magmaIsle },
	VolcanoMega = { Name = "VolcanoMega", R = 60, Build = volcanoMega },
	RingHighway = { Name = "RingHighway", R = 26, Build = ringHighway },
	FrozenComet = { Name = "FrozenComet", R = 16, Build = frozenComet },
	FrostIsle = { Name = "FrostIsle", R = 20, Build = frostIsle },
	SaturnGiant = { Name = "SaturnGiant", R = 60, Build = saturnGiant },
	BeamRing = { Name = "BeamRing", R = 22, Build = beamRing },
	UfoSaucer = { Name = "UfoSaucer", R = 15, Build = ufoSaucer },
	TechPlate = { Name = "TechPlate", R = 20, Build = techPlate },
	Mothership = { Name = "Mothership", R = 60, Build = mothership },
	LensRing = { Name = "LensRing", R = 24, Build = lensRing },
	StretchRock = { Name = "StretchRock", R = 16, Build = stretchRock },
	WreckShard = { Name = "WreckShard", R = 18, Build = wreckShard },
	PhotonOrb = { Name = "PhotonOrb", R = 10, Build = photonOrb },
	BlackHoleMega = { Name = "BlackHoleMega", R = 60, Build = blackHoleMega },
	TempleIsle = { Name = "TempleIsle", R = 26, Build = templeIsle },
	ColumnRow = { Name = "ColumnRow", R = 16, Build = columnRow },
	BoltPillar = { Name = "BoltPillar", R = 15, Build = boltPillar },
	LaurelCloud = { Name = "LaurelCloud", R = 14, Build = laurelCloud },
	OlympusPeak = { Name = "OlympusPeak", R = 60, Build = olympusPeak },
	StarChartDisc = { Name = "StarChartDisc", R = 22, Build = starChartDisc },
	SignRing = { Name = "SignRing", R = 22, Build = signRing },
	GlassObelisk = { Name = "GlassObelisk", R = 14, Build = glassObelisk },
	StarLantern = { Name = "StarLantern", R = 10, Build = starLantern },
	PantheonDome = { Name = "PantheonDome", R = 60, Build = pantheonDome },
	HourglassIsle = { Name = "HourglassIsle", R = 24, Build = hourglassIsle },
	CogRing = { Name = "CogRing", R = 20, Build = cogRing },
	FossilRib = { Name = "FossilRib", R = 20, Build = fossilRib },
	SundialStone = { Name = "SundialStone", R = 12, Build = sundialStone },
	GrandHourglass = { Name = "GrandHourglass", R = 60, Build = grandHourglass },
	BranchBridge = { Name = "BranchBridge", R = 26, Build = branchBridge },
	VineHoop = { Name = "VineHoop", R = 24, Build = vineHoop },
	LeafIsle = { Name = "LeafIsle", R = 20, Build = leafIsle },
	LanternFruit = { Name = "LanternFruit", R = 12, Build = lanternFruit },
	WorldTreeCrown = { Name = "WorldTreeCrown", R = 60, Build = worldTreeCrown },
	ReefIsle = { Name = "ReefIsle", R = 22, Build = reefIsle },
	TideRing = { Name = "TideRing", R = 24, Build = tideRing },
	ShellSpire = { Name = "ShellSpire", R = 15, Build = shellSpire },
	PearlStar = { Name = "PearlStar", R = 9, Build = pearlStar },
	GreatPearl = { Name = "GreatPearl", R = 60, Build = greatPearl },
	DawnShard = { Name = "DawnShard", R = 18, Build = dawnShard },
	HaloRing = { Name = "HaloRing", R = 24, Build = haloRing },
	FirstIsle = { Name = "FirstIsle", R = 22, Build = firstIsle },
	LightSeed = { Name = "LightSeed", R = 9, Build = lightSeed },
	NewbornSun = { Name = "NewbornSun", R = 60, Build = newbornSun },
}

-- Per-zone cluster sequence (C_Sections refs); each cluster gets 0-2 small ACCENTS props of its zone round it.
local THEMES: { { Kind } } = {
	{ K.GrassIsland, K.Cloud, K.WindmillIsle, K.Balloon, K.Cloud, K.GrassIsland, K.Cloud, K.WindmillIsle, K.Balloon, K.Cloud, K.GrassIsland, K.Cloud },
	{ K.CandyCloud, K.RainbowArc, K.Prism, K.CandyIsle, K.CloudShelf, K.Pagoda, K.CandyCloud, K.CandyIsle, K.Prism, K.CloudShelf, K.Pagoda, K.Prism },
	{ K.StormCitadel, K.LightningMonolith, K.StormPuff, K.StormIsle, K.Spire, K.LightningMonolith, K.StormPuff, K.StormCitadel, K.StormIsle, K.LightningMonolith, K.Spire, K.StormPuff },
	{ K.FacetedPlanet, K.StationModule, K.OrbitBeacon, K.HoloRing, K.FacetedPlanet, K.StationModule, K.OrbitBeacon, K.FacetedPlanet, K.HoloRing, K.StationModule, K.OrbitBeacon, K.FacetedPlanet },
	{ K.MoonRock, K.IceCrystal, K.MoonRock, K.MoonArch, K.IceCrystal, K.MoonRock, K.IceCrystal, K.MoonRock, K.MoonArch, K.IceCrystal, K.MoonRock, K.IceCrystal },
	{ K.RuinPillar, K.CosmicCrystal, K.Nebula, K.Comet, K.Asteroid, K.RuinPillar, K.Comet, K.Nebula, K.CosmicCrystal, K.Asteroid, K.RuinPillar, K.Comet },
	{ K.MagmaIsle, K.MagmaBoulder, K.LavaSpire, K.MagmaBoulder, K.MagmaIsle, K.LavaSpire, K.MagmaBoulder, K.MagmaIsle, K.LavaSpire, K.MagmaBoulder, K.MagmaIsle, K.LavaSpire },
	{ K.FrostIsle, K.FrozenComet, K.RingHighway, K.IceCrystal, K.FrostIsle, K.FrozenComet, K.IceCrystal, K.RingHighway, K.FrostIsle, K.FrozenComet, K.IceCrystal, K.FrostIsle },
	{ K.TechPlate, K.UfoSaucer, K.BeamRing, K.TechPlate, K.UfoSaucer, K.BeamRing, K.TechPlate, K.UfoSaucer, K.TechPlate, K.BeamRing, K.UfoSaucer, K.TechPlate },
	{ K.StretchRock, K.LensRing, K.WreckShard, K.StretchRock, K.PhotonOrb, K.WreckShard, K.LensRing, K.StretchRock, K.WreckShard, K.StretchRock, K.LensRing, K.PhotonOrb },
	{ K.TempleIsle, K.LaurelCloud, K.ColumnRow, K.BoltPillar, K.LaurelCloud, K.TempleIsle, K.ColumnRow, K.LaurelCloud, K.BoltPillar, K.TempleIsle, K.ColumnRow, K.LaurelCloud },
	{ K.GlassObelisk, K.StarChartDisc, K.SignRing, K.StarLantern, K.GlassObelisk, K.StarChartDisc, K.StarLantern, K.SignRing, K.GlassObelisk, K.StarChartDisc, K.StarLantern, K.GlassObelisk },
	{ K.HourglassIsle, K.SundialStone, K.FossilRib, K.CogRing, K.SundialStone, K.HourglassIsle, K.FossilRib, K.SundialStone, K.CogRing, K.HourglassIsle, K.FossilRib, K.SundialStone },
	{ K.BranchBridge, K.LanternFruit, K.LeafIsle, K.VineHoop, K.LanternFruit, K.BranchBridge, K.LeafIsle, K.LanternFruit, K.VineHoop, K.BranchBridge, K.LeafIsle, K.LanternFruit },
	{ K.ReefIsle, K.PearlStar, K.ShellSpire, K.TideRing, K.PearlStar, K.ReefIsle, K.ShellSpire, K.PearlStar, K.TideRing, K.ReefIsle, K.ShellSpire, K.PearlStar },
	{ K.DawnShard, K.LightSeed, K.FirstIsle, K.HaloRing, K.LightSeed, K.DawnShard, K.FirstIsle, K.LightSeed, K.HaloRing, K.DawnShard, K.FirstIsle, K.LightSeed },
}
local ACCENTS: { Kind } = { K.Cloud, K.CandyCloud, K.StormPuff, K.MoonRock, K.IceCrystal, K.Comet, K.MagmaBoulder, K.FrozenComet, K.UfoSaucer, K.PhotonOrb, K.LaurelCloud, K.StarLantern,
	K.SundialStone, K.LanternFruit, K.PearlStar, K.LightSeed }
-- Two far mega-landmarks per zone (centred 150-300 studs off the corridor line, 2x size): { kind, side }.
local LANDMARKS: { { { any } } } = {
	{ { K.BigIsland, "L" }, { K.CloudBank, "R" } },
	{ { K.GiantRainbow, "L" }, { K.CandyIsle, "R" } },
	{ { K.StormPeak, "L" }, { K.StormPeak, "R" } },
	{ { K.FacetedPlanet, "L" }, { K.StationModule, "D" } }, -- Day 3: the stepped-voxel station, not the plain-ball Earth
	{ { K.BigMoon, "R" }, { K.CraterIsle, "L" } },
	{ { K.RuinTemple, "U" }, { K.Astrolabe, "R" } },
	{ { K.MagmaIsle, "L" }, { K.LavaSpire, "R" } },
	{ { K.RingHighway, "U" }, { K.FrostIsle, "R" } },
	{ { K.TechPlate, "D" }, { K.UfoSaucer, "L" } },
	{ { K.LensRing, "U" }, { K.WreckShard, "L" } },
	{ { K.TempleIsle, "L" }, { K.BoltPillar, "R" } },
	{ { K.StarChartDisc, "D" }, { K.GlassObelisk, "R" } },
	{ { K.HourglassIsle, "L" }, { K.FossilRib, "D" } },
	{ { K.BranchBridge, "R" }, { K.LeafIsle, "D" } },
	{ { K.ReefIsle, "D" }, { K.ShellSpire, "L" } },
	{ { K.FirstIsle, "L" }, { K.DawnShard, "R" } },
}

-- Day 3 P6: one distant mega silhouette per zone, 250-450 studs off the corridor line at 3x its kind size, for parallax
-- in fast flight: { kind, side }
local MEGAS: { { any } } = {
	{ K.SkyTemple, "R" },
	{ K.RainbowMega, "L" },
	{ K.StormCitadel, "R" },
	{ K.FacetedPlanet, "R" },
	{ K.BigMoon, "L" },
	{ K.GalaxyMonolith, "L" },
	{ K.VolcanoMega, "R" },
	{ K.SaturnGiant, "L" },
	{ K.Mothership, "U" },
	{ K.BlackHoleMega, "R" },
	{ K.OlympusPeak, "L" },
	{ K.PantheonDome, "U" },
	{ K.GrandHourglass, "R" },
	{ K.WorldTreeCrown, "L" },
	{ K.GreatPearl, "R" },
	{ K.NewbornSun, "U" },
}

-- World position of a cluster of radius r at corridor (s, ox, oy), pushed sideways if a big radius brought it into
-- the flight window. Day 3: no ground slabs, so the space under the tunnel is free for clouds and sky islands.
local function placeDecor(ctx: Ctx, s: number, ox: number, oy: number, r: number): Vector3
	local CM = ctx.CorridorMath
	local pos: Vector3 = CM.worldPos(s, ox, oy)
	local s2, ox2, oy2 = CM.toCorridor(pos)
	if math.abs(ox2) < CM.HALF_WIDTH + r + 6 and math.abs(oy2) < CM.HALF_HEIGHT + r + 6 then
		pos = CM.worldPos(s2, (if ox2 < 0 then -1 else 1) * (CM.HALF_WIDTH + r + 20), oy2)
	end
	return pos
end

-- Corridor offsets for a cluster of radius r on `slot` (Left, Right, Down, Up): gap + 0..spread studs off the window
-- edge, or (far) centred 150-300 studs off the corridor line and never closer than the window edge + r + 20.
local function slotOffsets(ctx: Ctx, slot: string, r: number, rng: Random, gap: number, spread: number, far: boolean, mega: boolean?): (number, number)
	local hw, hh = ctx.CorridorMath.HALF_WIDTH, ctx.CorridorMath.HALF_HEIGHT
	if far then
		local d = if mega then rng:NextNumber(250, 450) else rng:NextNumber(150, 300)
		if slot == "L" or slot == "R" then
			return (if slot == "L" then -1 else 1) * math.max(d, hw + r + 20), rng:NextNumber(-hh, hh + 40)
		end
		return rng:NextNumber(-hw, hw), (if slot == "D" then -1 else 1) * math.max(d, hh + r + 20)
	end
	if slot == "L" or slot == "R" then
		return (if slot == "L" then -1 else 1) * (hw + gap + r + rng:NextNumber(0, spread)), rng:NextNumber(-hh, hh + 15)
	elseif slot == "D" then
		return rng:NextNumber(-hw - 25, hw + 25), -(hh + gap + r + rng:NextNumber(0, spread * 0.8))
	end
	return rng:NextNumber(-hw, hw), hh + gap + r + rng:NextNumber(0, spread * 0.6)
end

-- Day 2 P7 framing beats, one per ~100 studs: a zone-themed frame round the tunnel in its cross plane (frame space: the
-- window is |x| <= 65, |y| <= 35, its corners 74 from the axis). Side pairs stand at |x| >= window edge + their depth
-- toward the axis and face the corridor; rings and arches keep an inner radius of 92+ round the axis; Tesla bolts arc
-- 50+ above it. Returns the beat s values (side clusters keep off them).
-- Day 17: the fitted radius (half the largest side) of each tunnel ring, so its inside clears the window corner
-- (108.5 studs from the axis): the inner radius over the fitted radius, measured on the mesh, sets it
-- (tools/art/sky_props.py "ring" rows: LensRing inner 0.762 r, SignRing 0.698 r, both 112 studs inside)
-- Day 18: sections 13-16, from the same "ring" rows (beat_r): CogRing inner 0.6946 r, VineHoop 0.6174 r, TideRing
-- 0.7714 r, HaloRing 0.8122 r, each 112 studs or more inside. RING_AXIS is the row's axis, where the hole's middle sits
-- off the pivot in fitted radii (none = on the pivot): the VineHoop's lanterns hang below its ring
-- 2026-12-26: sections 7-9, from the "ring" rows of tools/art/sky_props4.py: DragonRibs inner 0.6904 r, IceBlockRing
-- 0.6076 r, HullGate 0.6547 r, each 112 studs inside; the ribs are open below and the gate carries a bridge on top
local RING_FIT = {
	LensRing = 147, SignRing = 161, CogRing = 162, VineHoop = 182, TideRing = 146, HaloRing = 138,
	DragonRibs = 163, IceBlockRing = 185, HullGate = 172,
}
local RING_AXIS: { [string]: Vector3 } = {
	VineHoop = Vector3.new(0, 0.1556, 0),
	DragonRibs = Vector3.new(0, -0.3065, 0),
	IceBlockRing = Vector3.new(0, 0.0127, 0),
	HullGate = Vector3.new(0, -0.1343, 0),
}
local SIGNS = { "SignRing", "SignRingBull", "SignRingCrab", "SignRingScorpion" }
-- 2026-12-25: the wings that open sections 13 to 16 are about twice as fast, so everything beside the lane stands twice as far
-- apart there: as many go by in a second as before
local function stride(zone: any): number
	return if zone.Id > 12 then 1.9 else 1
end
-- Light between two points (2026-12-29, owner: "make small details like the string ... higher quality"): soft textured Beams that face the lens, as
-- Flight/Shine draws them on the client, and a burst at both tips; before, a bare Neon bar and a thin zigzag. A row of `rows` is one Beam: its picture
-- (UIAssetIds), its breadth in studs, its two colours, how see-through along its way, how fast it runs, how far it bows up, and From, To = its share of the way
type Ray = { Tex: string, Wide: number, Color: Color3, Tip: Color3, Clear: { number }, Speed: number, Bow: number, From: number?, To: Vector3?, Thin: number? }
local function lightBetween(m: Model, name: string, a: Vector3, b: Vector3, rows: { Ray }, flare: number, color: Color3): Part?
	local ok, ids = pcall(function()
		return require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UIAssetIds")) :: any
	end)
	if not ok then
		return nil
	end
	local d = b - a
	local hold = dp(m, name, Vector3.one * 0.2, CFrame.new((a + b) / 2), color, nil, nil, 1)
	hold.CastShadow, hold.CanCollide, hold.CanQuery, hold.CanTouch = false, false, false, false
	for _, r in rows do
		local x = Instance.new("Beam")
		local p, q = a + d * (r.From or 0), r.To or b
		for i, at in { p, q } do
			local way = (q - p) / 3 + Vector3.new(0, (if i == 1 then 1 else -1) * r.Bow, 0)
			local n = Instance.new("Attachment")
			n.Parent = hold
			n.WorldCFrame = CFrame.lookAlong(at, way) * CFrame.Angles(0, math.pi / 2, 0) -- a Beam leaves along X
			if i == 1 then
				x.Attachment0, x.CurveSize0 = n, way.Magnitude
			else
				x.Attachment1, x.CurveSize1 = n, way.Magnitude
			end
		end
		x.Texture, x.TextureMode, x.TextureLength, x.TextureSpeed = ids[r.Tex] or "", Enum.TextureMode.Stretch, 1, r.Speed
		x.Width0, x.Width1, x.Segments, x.FaceCamera = r.Wide, r.Wide * (r.Thin or 1), 12, true
		x.Color, x.LightEmission, x.LightInfluence = ColorSequence.new(r.Color, r.Tip), 1, 0
		local keys: { NumberSequenceKeypoint } = {}
		for i, c in r.Clear do
			keys[i] = NumberSequenceKeypoint.new((i - 1) / (#r.Clear - 1), c)
		end
		x.Transparency = NumberSequence.new(keys)
		x.Parent = hold
	end
	for _, at in { a, b } do
		local tip = dp(m, name .. "Tip", Vector3.one * 0.2, CFrame.new(at), color, nil, nil, 1)
		tip.CastShadow, tip.CanCollide, tip.CanQuery, tip.CanTouch = false, false, false, false
		local bb = Instance.new("BillboardGui")
		bb.Name, bb.Size, bb.LightInfluence, bb.MaxDistance = "Flare", UDim2.fromScale(flare, flare), 0, 1500
		for i, tex in { "vfx_glow", "vfx_star4" } do
			local img = Instance.new("ImageLabel")
			img.Size, img.AnchorPoint, img.Position = UDim2.fromScale(1.2 - 0.3 * i, 1.2 - 0.3 * i), Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
			img.BackgroundTransparency, img.Image, img.ZIndex = 1, ids[tex] or "", i
			img.ImageColor3, img.ImageTransparency = if i == 1 then color else color:Lerp(Color3.new(1, 1, 1), 0.7), if i == 1 then 0.25 else 0.1
			img.Parent = bb
		end
		bb.Parent = tip
	end
	return hold
end

local function buildBeats(ctx: Ctx, zone: any, folder: Folder, rng: Random, s0: number): { number }
	local CM = ctx.CorridorMath
	local hw, hh = CM.HALF_WIDTH, CM.HALF_HEIGHT
	local span = zone.EndS - s0
	local nb = math.max(2, math.floor(span / (100 * stride(zone))))
	local beats: { number } = {}
	for i = 1, nb do
		local s = s0 + span * (i - 0.5) / nb
		beats[i] = s
		local frame = CM.frameAt(s)
		local m = Util.Model("Beat", folder)
		Util.Stream(m, Enum.ModelStreamingMode.PersistentPerPlayer)
		local odd = i % 2 == 1
		-- two `coil` meshes either side of the ceiling with an orb on top, and a bolt arcing from orb to orb
		local function teslaPair(coil: string, orb: Color3, bolt: Color3, glow: Color3)
			for _, sx in { -1, 1 } do
				local at = frame * CFrame.new(sx * (hw + 14), hh - 4, 0) -- 40 tall: 11..51 above the axis
				meshProp(m, coil, at, 20)
				dp(m, "Orb", Vector3.one * 6, at * CFrame.new(0, 22.5, 0), orb, NEON, BALL)
			end
			local arc = Util.Model("TeslaArc", m)
			local function orbAt(sx: number): Vector3
				return (frame * CFrame.new(sx * (hw + 11), hh + 18.5, 0)).Position
			end
			local function forkEnd(x: number): Vector3
				return (frame * CFrame.new(x + rng:NextNumber(-8, 8), hh + 4 + rng:NextNumber(-6, 4), rng:NextNumber(-10, 10))).Position
			end
			local rich = orb:Lerp(glow, 0.3)
			local hold = lightBetween(arc, "Arc", orbAt(-1), orbAt(1), {
				{ Tex = "vfx_beam_long", Wide = 34, Color = rich, Tip = rich, Clear = { 0.75, 0.5, 0.45, 0.5, 0.75 }, Speed = 0.2, Bow = 9 },
				{ Tex = "vfx_bolt_long", Wide = 24, Color = bolt, Tip = bolt, Clear = { 0, 0, 0 }, Speed = 1.5, Bow = 9 },
				{ Tex = "vfx_bolt_long", Wide = 15, Color = bolt:Lerp(rich, 0.5), Tip = bolt:Lerp(rich, 0.5), Clear = { 0.1, 0.25, 0.1 }, Speed = -1.9, Bow = 5 },
				{ Tex = "vfx_bolt_long", Wide = 11, Thin = 0.3, Color = bolt, Tip = rich, Clear = { 0.1, 0.3, 0.8 }, Speed = 1.7, Bow = 2, From = 0.32, To = forkEnd(-8) },
				{ Tex = "vfx_bolt_long", Wide = 11, Thin = 0.3, Color = bolt, Tip = rich, Clear = { 0.1, 0.3, 0.8 }, Speed = 1.4, Bow = 2, From = 0.62, To = forkEnd(52) },
			}, 30, rich)
			if hold then
				local l = Instance.new("PointLight")
				l.Color, l.Brightness, l.Range, l.Shadows, l.Enabled = glow, 5, 70, false, false
				l.Parent = hold
				hold:SetAttribute("FlashSeed", rng:NextNumber()) -- the client blinks it (CorridorVFXClient hazardStep: its light, its Beams)
				game:GetService("CollectionService"):AddTag(hold, "StormFlash")
			end
		end
		-- a world-upright pair of `name` meshes (fitted radius r) at frame (±x, y, z), facing the corridor, leaning in
		local function pair(name: string, r: number, x: number, y: number, z: number, lean: number)
			for _, sx in { -1, 1 } do
				local p = (frame * CFrame.new(sx * x, y, z + rng:NextNumber(-6, 6))).Position
				meshProp(m, name, CFrame.lookAt(p, p - sx * frame.RightVector) * CFrame.Angles(0, rng:NextNumber(-0.3, 0.3), 0) * CFrame.Angles(-lean, 0, 0), r)
			end
		end
		-- Day 18: a ring prop round the tunnel, fitted to r with its hole on the flight line; spin = it turns about the
		-- flight line (CorridorVFXClient SpinBlade, as the armillary ring)
		local function tunnelRing(name: string, r: number, roll: number, spin: boolean)
			local ring = meshProp(m, name, frame * CFrame.Angles(0, 0, roll) * CFrame.new(-(RING_AXIS[name] or Vector3.zero) * r), r)
			if ring and spin then
				local parts: { BasePart } = {}
				for _, d in ring:GetDescendants() do
					if d:IsA("BasePart") then
						table.insert(parts, d)
					end
				end
				Util.SpinBlades(parts, frame.Position, frame.LookVector)
			end
		end
		if zone.Id == 1 then -- REF-057/058: tiered grass isles with their waterfall cliffs facing in, a cloud deck below
			pair("TieredIsle", 24, hw + 30, -20, 0, 0)
			local deck = (frame * CFrame.new(rng:NextNumber(-25, 25), -(hh + 32), 0)).Position
			puff(m, CFrame.new(deck) * CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), 0), 30, C.White, C.White, nil, "LayeredDeck")
		elseif zone.Id == 2 then -- REF-065/067: a rainbow arch over (odd) or under (even) the route, pastel pagodas
			-- RainbowArch: bbox 255 x 133, arc centre 59.3 below the bbox centre, inner band edge radius 97.4
			if odd then
				meshProp(m, "RainbowArch", frame * CFrame.new(0, 39.3, 0), 127.7) -- arc centre 20 below the axis
			else
				-- apex 55 below, in the cross plane like the arch above: turned along the route it showed edge-on as one pink bar
				-- from the chase cam, and its rear foot stood in the middle of the ground path
				meshProp(m, "RainbowArch", frame * CFrame.new(0, -121.3, 0), 127.7)
				pair("CrystalPagoda", 26, hw + 24, -6, 0, 0.06)
			end
		elseif zone.Id == 3 then -- REF-071/073: leaning basalt spire pairs (odd), Tesla coils arcing a bolt over the ceiling (even)
			if odd then
				pair("BasaltSpire", 30, hw + 22, -12, 0, 0.3)
			else
				teslaPair("TeslaCoil", zone.Colors.Accent, RGB(200, 240, 255), RGB(190, 230, 255))
			end
		elseif zone.Id == 4 then -- REF-084/086: an orbital truss ring round the tunnel every beat, satellites ahead of it (odd)
			meshProp(m, "TrussRing", frame * CFrame.Angles(0, 0, rng:NextNumber(-0.35, 0.35)), 113.5)
			if odd then
				for _, sx in { -1, 1 } do
					stationModule(m, (frame * CFrame.new(sx * (hw + 30), rng:NextNumber(-10, 25), -40)).Position, 13, rng, zone, frame.Rotation)
				end
			end
		elseif zone.Id == 5 then -- REF-091/093: broken moon-temple arch pairs (odd), a crater-rock ring arch with ice feet (even)
			if odd then
				pair("MoonTempleArch", 26, hw + 24, -8, 0, 0.08)
			else
				for k = 0, 8 do
					local a = math.rad(10 + 20 * k)
					meshProp(m, "LunarAsteroid", frame * CFrame.new(100 * math.cos(a), 100 * math.sin(a) - 15, rng:NextNumber(-4, 4)) * randomTilt(rng, math.pi), rng:NextNumber(11, 15))
				end
				for _, sx in { -1, 1 } do
					iceCrystal(m, (frame * CFrame.new(sx * 104, -22, 0)).Position, 13, rng, zone, frame.Rotation)
				end
			end
		elseif zone.Id == 7 then -- 2026-12-26, Mars Magma Core: a stone dragon's ribs arching over the tunnel, open below (odd),
			-- lava spires leaning in (even)
			if odd then
				tunnelRing("DragonRibs", RING_FIT.DragonRibs, rng:NextNumber(-0.08, 0.08), false)
			else
				pair("LavaSpire", 30, hw + 32, -10, 0, 0.24)
			end
		elseif zone.Id == 8 then -- 2026-12-26, Saturnian Ice Rings: a broken ring of ice blocks round the tunnel (odd), frost isles
			-- beside it (even)
			if odd then
				tunnelRing("IceBlockRing", RING_FIT.IceBlockRing, rng:NextNumber(-0.15, 0.15), false)
			else
				pair("FrostIsle", 22, hw + 34, -12, 0, 0.1)
			end
		elseif zone.Id == 9 then -- 2026-12-26, Cyber Mothership: a gate of hull plates with teal light strips round the tunnel (odd),
			-- tech plates leaning in (even)
			if odd then
				tunnelRing("HullGate", RING_FIT.HullGate, 0, false)
			else
				pair("TechPlate", 20, hw + 34, -6, 0, 0.3)
			end
		elseif zone.Id == 10 then -- Day 17, Event Horizon: a lensed gold ring round the tunnel (odd), stretched rocks leaning in (even)
			if odd then
				-- fitted so the ring's inside clears the flight window's corner (108.5 from the axis; risk 9 of the Day 17 doc)
				meshProp(m, "LensRing", frame * CFrame.Angles(0, 0, rng:NextNumber(0, math.pi)), RING_FIT.LensRing)
			else
				pair("StretchRock", 22, hw + 22, -6, 0, 0.28)
			end
		elseif zone.Id == 11 then -- Day 17, Mount Olympus: bolt pillars arcing white-gold lightning over the tunnel (odd),
			-- leaning marble colonnades over a gold cloud deck (even)
			if odd then
				teslaPair("BoltPillar", RGB(255, 214, 90), RGB(255, 246, 200), RGB(255, 236, 170))
			else
				pair("ColumnRow", 22, hw + 22, -8, 0, 0.14)
				local deck = (frame * CFrame.new(rng:NextNumber(-25, 25), -(hh + 32), 0)).Position
				puff(m, CFrame.new(deck) * CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), 0), 30, RGB(255, 236, 196), RGB(255, 214, 150), nil, "LayeredDeck")
			end
		elseif zone.Id == 12 then -- Day 17, Astral Pantheon: a zodiac sign ring round the tunnel (odd), glass obelisks leaning in (even)
			if odd then
				-- the next sign each time; the figure on top lifts the box, so the ring's centre is 0.1915 r under the pivot
				local r = RING_FIT.SignRing
				meshProp(m, SIGNS[(i // 2) % #SIGNS + 1], frame * CFrame.Angles(0, 0, rng:NextNumber(-0.15, 0.15)) * CFrame.new(0, 0.1915 * r, 0), r)
			else
				pair("GlassObelisk", 24, hw + 20, -6, 0, 0.18)
			end
		elseif zone.Id == 13 then -- Day 18, Chrono Sanctum: a brass cog turning round the tunnel (odd), fossil ribs arching in (even)
			if odd then
				tunnelRing("CogRing", RING_FIT.CogRing, rng:NextNumber(0, math.pi), true)
			else
				pair("FossilRib", 24, hw + 32, -8, 0, 0.1)
			end
		elseif zone.Id == 14 then -- Day 18, World Tree: a vine wreath round the tunnel, its lanterns hanging down (odd), a branch reaching in
			-- from each side (even)
			if odd then
				tunnelRing("VineHoop", RING_FIT.VineHoop, rng:NextNumber(-0.15, 0.15), false)
			else
				-- the branch's length (the mesh's X) lies across the route: its thin end (-X) 4 studs off the window and a little raised
				for _, sx in { -1, 1 } do
					local p = (frame * CFrame.new(sx * (hw + 34), -6, rng:NextNumber(-6, 6))).Position
					meshProp(m, "BranchBridge", CFrame.lookAt(p, p - sx * Vector3.zAxis) * CFrame.Angles(0, rng:NextNumber(-0.2, 0.2), -0.1), 30)
				end
			end
		elseif zone.Id == 15 then -- Day 18, Starsea Lagoon: a ring of water round the tunnel (odd), shell spires leaning in (even)
			if odd then
				tunnelRing("TideRing", RING_FIT.TideRing, rng:NextNumber(-0.15, 0.15), false)
			else
				pair("ShellSpire", 24, hw + 22, -6, 0, 0.18)
			end
		elseif zone.Id == 16 then -- Day 18, First Light: a gold halo turning round the tunnel (odd), dawn shards leaning in with
			-- a beam of light between their tips, 7 studs over the window (even)
			if odd then
				tunnelRing("HaloRing", RING_FIT.HaloRing, rng:NextNumber(0, math.pi), true)
			else
				local tips: { Vector3 } = {}
				for _, sx in { -1, 1 } do
					local p = (frame * CFrame.new(sx * (hw + 22), 26, rng:NextNumber(-6, 6))).Position
					local cf = CFrame.lookAt(p, p - sx * frame.RightVector) * CFrame.Angles(0, rng:NextNumber(-0.3, 0.3), 0) * CFrame.Angles(-0.2, 0, 0)
					if meshProp(m, "DawnShard", cf, 26) then
						table.insert(tips, (cf * CFrame.new(0, 26, 0)).Position) -- the mesh's top: it is fitted by its height
					end
				end
				if #tips == 2 then
					local dawn, pale = RGB(255, 206, 120), RGB(255, 250, 232)
					local hold = lightBetween(m, "Beam", tips[1], tips[2], {
						{ Tex = "vfx_beam_long", Wide = 13, Color = dawn, Tip = dawn, Clear = { 0.35, 0.6, 0.68, 0.6, 0.35 }, Speed = 0.12, Bow = 0 },
						{ Tex = "aura_ray", Wide = 4, Color = pale, Tip = pale, Clear = { 0, 0.12, 0.2, 0.12, 0 }, Speed = 0.35, Bow = 0 },
						{ Tex = "aura_ribbon", Wide = 6, Color = RGB(255, 232, 178), Tip = RGB(255, 232, 178), Clear = { 0.15, 0.45, 0.5, 0.45, 0.15 }, Speed = 0.6, Bow = 0 },
					}, 26, dawn)
					if hold then -- sparks that drift down out of it
						local across = tips[2] - tips[1]
						local dust = dp(m, "BeamDust", Vector3.new(2, 2, across.Magnitude), CFrame.lookAt((tips[1] + tips[2]) / 2, tips[2]), pale, nil, nil, 1)
						dust.CastShadow, dust.CanCollide, dust.CanQuery, dust.CanTouch = false, false, false, false
						local ids = require(game:GetService("ReplicatedStorage").Shared.UI.UIAssetIds) :: any
						local e = Instance.new("ParticleEmitter")
						e.Texture, e.Color, e.LightEmission, e.LightInfluence = ids.vfx_star4 or "", ColorSequence.new(pale, dawn), 1, 0
						e.Rate, e.Lifetime, e.Speed, e.Acceleration, e.SpreadAngle = 12, NumberRange.new(1.4, 2.6), NumberRange.new(0.5, 2.5), Vector3.new(0, -2, 0), Vector2.new(180, 180)
						e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.3, 2.2), NumberSequenceKeypoint.new(1, 0) })
						e.Shape, e.RotSpeed = Enum.ParticleEmitterShape.Box, NumberRange.new(-40, 40)
						e.Parent = dust
					end
				end
			end
		else -- section 6, REF-097/099: a golden armillary ring turning round the tunnel every beat, marble ruin pairs
			-- (odd) and crystal comets (even) just ahead of it
			local ring = meshProp(m, "ArmillaryRing", frame * CFrame.Angles(0, 0, rng:NextNumber(0, math.pi)), 101)
			local body = ring and ring:FindFirstChildWhichIsA("MeshPart", true)
			if body then
				local b = body :: BasePart
				b.Material, b.Color = NEON, RGB(175, 135, 70) -- vertex-coloured gold went rust-red under the Z6 purple night
				Util.SpinBlades({ b }, frame.Position, frame.LookVector)
			end
			if odd then
				pair("RuinPillar", 20, hw + 18, -4, -28, 0.22)
			else
				for _, sx in { -1, 1 } do
					comet(m, (frame * CFrame.new(sx * (hw + 30), hh + 20, -20)).Position, 16, rng, zone, frame.Rotation)
				end
			end
		end
	end
	return beats
end

-- Day 3 P6: the cloud sea far below the tunnel where the ground slabs used to be, so the Icarus fall looks thousands of
-- studs up: about one oversized sculpted bank per 170 studs, 200-300 studs under the axis and up to 220 off to a side,
-- world-level. Sky zones get white / pastel / storm-grey banks, space zones translucent glowing nebula shelves.
-- Persistent streaming: they are seen from far above.
local SEA: { { any } } = { -- colour, transparency, Neon, variant
	{ RGB(252, 253, 255), 0, false, "LayeredDeck" },
	{ RGB(255, 228, 245), 0, false, "FlatCumulus" },
	{ RGB(150, 165, 205), 0, false, "LayeredDeck" },
	{ RGB(80, 110, 235), 0.6, true, "LayeredDeck" },
	{ RGB(170, 180, 240), 0.55, true, "WispyRibbon" },
	{ RGB(160, 80, 230), 0.6, true, "LayeredDeck" },
	{ RGB(255, 110, 40), 0.55, true, "LayeredDeck" }, -- Day 16: lava glow
	{ RGB(150, 220, 255), 0.6, true, "WispyRibbon" }, -- ice dust
	{ RGB(90, 255, 150), 0.7, true, "LayeredDeck" }, -- neon haze
	{ RGB(255, 160, 60), 0.65, true, "WispyRibbon" }, -- Day 17: amber dust lanes
	{ RGB(255, 232, 190), 0, false, "LayeredDeck" }, -- golden cloud sea
	{ RGB(40, 170, 170), 0.6, true, "LayeredDeck" }, -- teal mist shelf
	{ RGB(240, 190, 120), 0, false, "LayeredDeck" }, -- Day 18: a dune sea
	{ RGB(40, 160, 100), 0.55, true, "LayeredDeck" }, -- canopy mist
	{ RGB(120, 240, 230), 0.5, true, "LayeredDeck" }, -- lagoon glow
	{ RGB(255, 246, 226), 0, false, "FlatCumulus" }, -- pearl cloud sea
}
local function cloudSea(ctx: Ctx, zone: any, folder: Folder, rng: Random, s0: number)
	local CM = ctx.CorridorMath
	local look = SEA[(zone.Id - 1) % #SEA + 1]
	local span = zone.EndS - s0
	local n = math.max(3, math.floor(span / 170))
	local m = Util.Model("CloudSea", folder)
	Util.Stream(m, Enum.ModelStreamingMode.Persistent)
	for i = 1, n do
		local s = s0 + span * (i - 0.5) / n + rng:NextNumber(-30, 30)
		local ox = (if i % 2 == 0 then 1 else -1) * rng:NextNumber(40, 220)
		local pos = CM.worldPos(s, ox, -(CM.HALF_HEIGHT + rng:NextNumber(200, 300)))
		local a = puff(m, CFrame.new(pos) * CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), 0), rng:NextNumber(95, 135), look[1], look[1], look[2], look[4])
		if a and look[3] then
			for _, d in a:GetDescendants() do
				if d:IsA("BasePart") and d.Transparency < 1 then
					d.Material = NEON
				end
			end
		end
	end
end

-- Day 4 section walls: both sides of the route are lined with the section's own wall mesh (tools/art/section_walls.py,
-- installed by tools/section_walls_swap.py: a 260 x 300 stepped grass cliff, pastel cloud bank, storm front, station
-- hull, crater rim or nebula crag whose detailed front faces the corridor), so the player flies up a valley of section
-- scenery instead of through open sky. The flight window, the pickups and the storm clouds are untouched (CorridorMath
-- and SpawnPlan are frozen): the walls stand about 170 studs out, well past every prop. They stand upright and step up
-- with the 20 degree climb, overlap, vary in size and distance, and leave a gap where the section's giant landmark
-- stands behind them. One Atomic model per section, so a section's walls stream in together.
local WALLS = { "ValleyCliff", "CumulusWall", "StormWall", "OrbitHull", "CraterRim", "NebulaCrag", "MagmaCliff", "GlacierRing", "MothershipHull", "AccretionWall", "OlympusCliff", "PantheonColonnade",
	"DuneCanyon", "TrunkWall", "ReefWall", "RadiantWall" }
-- Day 5 wider window: the walls stand 40 further out and are 1.2x bigger, so they fill the same share of the view
local WALL_STEP = 245 -- corridor studs between wall centres (205 until Day 5; a wall is 260 studs x its scale)
local WALL_OFF = 250 -- a wall centre's distance from the corridor line (210 until Day 5)
local WALL_CLEAR_S = 120 -- no wall before this s: the hub island
-- Day 4: each section's walls are stretched upward about their centre (top higher, foot lower), so the wedge of sky
-- left above the valley narrows and the foot meets the valley floor; more on the lower meshes and in the two sections
-- that measured the least scenery (Thunder Spire, Zodiac Nebula). Parts keep their place across and along the wall.
local WALL_TALL = { 1.25, 1.25, 1.45, 1.35, 1.4, 1.65, 1.4, 1.5, 1.45, 1.5, 1.35, 1.5, 1.4, 1.65, 1.45, 1.5 } -- Day 5: sections 5 and 6 taller (1.35 and 1.4 before) for the wider window
local function stretchUp(a: Model, tall: number)
	local pivot = a:GetPivot()
	for _, d in a:GetDescendants() do
		if d:IsA("BasePart") then
			local rel = pivot:ToObjectSpace(d.CFrame)
			local up = rel:VectorToObjectSpace(Vector3.yAxis) -- the model's up in the part's own axes
			local s, g = d.Size, tall - 1
			d.Size = Vector3.new(s.X * (1 + g * math.abs(up.X)), s.Y * (1 + g * math.abs(up.Y)), s.Z * (1 + g * math.abs(up.Z)))
			d.CFrame = pivot * (rel.Rotation + rel.Position * Vector3.new(1, tall, 1))
		end
	end
end

-- 2026-12-26 (owner: "you cant see the next section unless its through the portal"): a section ends in a wall across the
-- corridor (tools/art/gate_walls.py) that holds the next gate, and nothing of a section stands before its own gate.
local GATE_WALL_DEEP = 90 -- studs before a gate that its wall takes up beside the flight window: no floating decor there
local WALL_HALF = 138.5 -- half a side wall's length along the corridor, at scale 1
local FLOOR_HALF = 263 -- half a floor piece's length along the corridor

-- the lightning of Thunder Spire (2026-12-29; it was flat strips of one width, many of them joined to nothing): each stroke leaps from the needle of a
-- spire to a heap of cloud below it, white inside, with side branches, thinner to its end, and lights the rock round it. Two still Beams a stroke: no
-- script touches them. x and height of both ends in the numbers of StormWall in tools/art/section_walls.py; they stand just before its foremost rock (80
-- deep), behind which they are not seen from the way
local SPIRE_BOLTS = { { -65, 256, -44, 100 }, { -107, 184, -86, 58 }, { -22, 170, 3, 86 }, { 28, 238, 53, 110 }, { 75, 204, 95, 54 } }
-- and on the wall that holds the next gate, where its own four strips were (tools/art/gate_walls.py): from, to, how large
local GATE_BOLTS = { { Vector3.new(-216, 175, 18), Vector3.new(-184, -55, -12), 0.8 }, { Vector3.new(211, 103, 9), Vector3.new(229, -67, 21), 0.8 }, { Vector3.new(-204, 96, 17), Vector3.new(-150, 9, -12), 0.45 }, { Vector3.new(217, 35, 17), Vector3.new(262, -39, 21), 0.45 } }
local function spireLight(a: Model)
	local wall, gate = a:FindFirstChild("StormWall", true), a:FindFirstChild("GateWall_4Glow", true)
	local ok, ids = pcall(function()
		return require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UIAssetIds")) :: any
	end)
	if not (ok and ids.vfx_bolt_long and ids.vfx_glow) then
		return -- the model's own stay
	end
	local list: { { any } } = {} -- from, to, how large, in the world
	if wall and wall:IsA("BasePart") then
		for _, q in SPIRE_BOLTS do
			local function at(x: number, z: number): Vector3
				return wall.CFrame * (wall.Size * Vector3.new(-x / 260, (z - 145) / 290, (40 - 87) / 80))
			end
			table.insert(list, { at(q[1], q[2]), at(q[3], q[4]), wall.Size.X / 260 })
		end
	elseif gate and gate:IsA("BasePart") then
		for _, q in GATE_BOLTS do
			local function at(p: Vector3): Vector3
				return gate.CFrame * (gate.Size * Vector3.new((12 - p.X) / 462.8, (p.Y - 54.1) / 242.6, (5 - p.Z) / 37.5)) + a:GetPivot().LookVector * 14 -- its front looks back along the way
			end
			table.insert(list, { at(q[1]), at(q[2]), q[3] })
		end
	else
		return
	end
	for _, name in { "StormWallGlow", "GateWall_4Glow" } do
		local old = a:FindFirstChild(name, true)
		if old then
			old:Destroy()
		end
	end
	local hold = dp(a, "SpireLight", Vector3.one * 0.2, CFrame.new(list[1][1]), C.White, nil, nil, 1)
	hold.CastShadow, hold.CanCollide, hold.CanQuery, hold.CanTouch = false, false, false, false
	for _, q in list do
		local k: number = q[3]
		local a0: Vector3, way: Vector3 = q[1] - hold.Position, q[2] - q[1] -- (it stands upright)
		local side = way:Cross(Vector3.yAxis):Cross(way).Unit
		local function spot(at: Vector3): Attachment
			local n = Instance.new("Attachment")
			n.Position, n.Parent = at, hold
			return n
		end
		local from, to = spot(a0), spot(a0 + way)
		local fork0, fork1 = spot(a0 + way * 0.36), spot(a0 + way * 0.62 + (way.Unit:Cross(side) + side * 0.3) * 0.2 * way.Magnitude)
		-- its light on the rock, the stroke, a second finer one about it, and a branch: breadth of the picture at both ends (the line is about a tenth of it)
		for i, r in { { ids.vfx_glow, 110, 80, from, to }, { ids.vfx_bolt_long, 56, 20, from, to }, { ids.vfx_bolt_long, 30, 13, from, to }, { ids.vfx_bolt_long, 24, 6, fork0, fork1 } } do
			local x = Instance.new("Beam")
			x.Texture, x.Width0, x.Width1, x.Attachment0, x.Attachment1 = r[1], r[2] * k, r[3] * k, r[4], r[5]
			x.TextureMode, x.TextureLength, x.TextureSpeed = Enum.TextureMode.Stretch, 1, if i == 1 then 0 else 0.35 * (if i == 3 then -1.6 else 1)
			x.FaceCamera, x.Segments, x.LightEmission, x.LightInfluence, x.Brightness = true, 1, 1, 0, if i == 2 then 1.6 else 1
			x.Color = if i == 1 then ColorSequence.new(RGB(70, 150, 255)) else ColorSequence.new(RGB(235, 252, 255), RGB(130, 210, 255))
			x.Transparency = if i == 1 then NumberSequence.new(0.62) else NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(0.06, 0), NumberSequenceKeypoint.new(0.75, 0.1), NumberSequenceKeypoint.new(1, 1) })
			x.Parent = hold
		end
	end
end

-- the lamps in the walls of First Light (Neon is some three times as bright as its colour: they were bare white discs)
local function lamps(a: Model)
	local d = a:FindFirstChild("RadiantWallGlow", true)
	if d and d:IsA("BasePart") then
		d.Color = RGB(168, 128, 52)
	end
end

local function buildWalls(ctx: Ctx, zone: any, folder: Folder, megaS: number, megaSide: string)
	local CM = ctx.CorridorMath
	local name = WALLS[zone.Id]
	if not name then
		return
	end
	local rng = Random.new(7600 + zone.Id + (if zone.Id == 5 then 100 else 0)) -- (section 5: a roll without a gap beside its far gate, tools/gate_wall_check.py)
	local s0 = math.max(zone.StartS, WALL_CLEAR_S)
	local m = Util.Model("SectionWalls", folder)
	Util.Stream(m, Enum.ModelStreamingMode.PersistentPerPlayer)
	local n = math.max(2, math.ceil((zone.EndS - s0) / WALL_STEP))
	local last = { [-1] = -math.huge, [1] = -math.huge } -- where the wall before this one stands, on each side
	for i = 1, n do
		for _, sign in { -1, 1 } do
			local s = s0 + (zone.EndS - s0) * (i - 0.5) / n
			local k = rng:NextNumber(1.38, 1.8)
			local off = WALL_OFF + rng:NextNumber(-15, 25) + (k - 1) * 40
			local dy = rng:NextNumber(-30, 25)
			local turn = rng:NextNumber(-0.1, 0.1)
			-- the section's giant landmark stands 250-450 out on one side: leave the wall open in front of it
			if (if sign < 0 then "L" else "R") == megaSide and math.abs(s - megaS) < WALL_STEP * 0.55 then
				continue
			end
			if zone.Id > 1 then
				s = math.max(s, zone.StartS + 30 + WALL_HALF * k) -- a wall is upright: its foot reaches the gate, its head is 180 past it
			end
			if s - last[sign] < 90 then -- the first wall, moved on, stands here already
				continue
			end
			last[sign] = s
			local a = Util.Asset(ctx, "CorridorProps", name)
			if not a then
				Util.Warn(ctx, "section wall asset missing: " .. name)
				return
			end
			a:ScaleTo(k)
			stretchUp(a, WALL_TALL[zone.Id] or 1)
			local axis: Vector3 = CM.worldPos(s, 0, 0)
			local pos: Vector3 = CM.worldPos(s, sign * off, 0) + Vector3.new(0, dy, 0)
			local toAxis = Vector3.new(axis.X - pos.X, 0, axis.Z - pos.Z).Unit
			for _, d in a:GetDescendants() do
				if d:IsA("BasePart") then
					d.CastShadow = false
				end
			end
			a:PivotTo(CFrame.lookAt(pos, pos + toAxis) * CFrame.Angles(0, turn, 0)) -- the front (-Z) faces the corridor
			spireLight(a)
			lamps(a)
			a.Parent = m
		end
	end
	if zone.Id < #ctx.ZonesConfig.List then
		local gateWall = Util.Asset(ctx, "CorridorProps", "GateWall_" .. zone.Id + 1)
		if gateWall then
			gateWall:PivotTo(CM.frameAt(zone.EndS + 0.06) * CFrame.Angles(0, math.pi, 0)) -- built at stud scale round the gate's middle (0.06: its front lay in one plane with the gate's)
			spireLight(gateWall)
			gateWall.Parent = m
		else
			Util.Warn(ctx, "gate wall asset missing: GateWall_" .. zone.Id + 1)
		end
	end
end

-- Day 4 valley floor: the same section mesh laid on its back far under the route, its relief facing up and its plane
-- parallel to the climb, so the view down between the walls is section terrain (meadow terraces with river stripes,
-- a pastel cloud floor, a storm sea with lightning veins, a station deck, a cratered moon surface, nebula crags) and
-- not the flat haze colour the engine draws under the horizon. It replaces the sparse cloud sea, which sat lower and
-- is hidden by it. The floor's relief tops stay 100+ studs under the flight window.
local FLOOR_STEP = 470 -- corridor studs between floor pieces (a 1.8x piece covers about 540; 390 and 1.5x until Day 5)
local FLOOR_DROP = 240 -- studs from the corridor line down to a floor piece's centre plane (215 until Day 5)
local function buildFloor(ctx: Ctx, zone: any, folder: Folder)
	local CM = ctx.CorridorMath
	local name = WALLS[zone.Id]
	if not name then
		return
	end
	local rng = Random.new(7700 + zone.Id)
	local s0 = math.max(zone.StartS, WALL_CLEAR_S)
	local m = Util.Model("SectionFloor", folder)
	Util.Stream(m, Enum.ModelStreamingMode.PersistentPerPlayer)
	local frame: CFrame = CM.frameAt(s0)
	local up, fwd = frame.UpVector, frame.LookVector -- the corridor is straight: one frame for the whole zone
	local n = math.max(1, math.ceil((zone.EndS - s0) / FLOOR_STEP))
	local last = -math.huge
	for i = 1, n do
		local ox, drop = rng:NextNumber(-12, 12), FLOOR_DROP + rng:NextNumber(0, 25)
		if last + FLOOR_HALF >= zone.EndS then -- the first piece, moved on past the gate, covers this one's place
			continue
		end
		local s = math.max(s0 + (zone.EndS - s0) * (i - 0.5) / n, if zone.Id > 1 then zone.StartS + 20 + FLOOR_HALF else 0)
		last = s
		local a = Util.Asset(ctx, "CorridorProps", name)
		if not a then
			return
		end
		a:ScaleTo(1.8)
		for _, d in a:GetDescendants() do
			if d:IsA("BasePart") then
				d.CastShadow = false
			end
		end
		local pos: Vector3 = CM.worldPos(s - 0.06 * (i % 2), ox + 0.06 * (i % 2), -drop - 0.06 * (i % 2)) -- (0.06: two that overlap had terraces in one plane)
		-- front (-Z) looks up at the route, the wall's skyline edge points back down the route
		a:PivotTo(CFrame.lookAt(pos, pos + up, -fwd) * CFrame.Angles(0, 0, if i % 2 == 0 then math.pi else 0))
		spireLight(a)
		lamps(a)
		a.Parent = m
	end
end

local function buildDecor(ctx: Ctx, zone: any): Folder
	local CM = ctx.CorridorMath
	local folder = Util.Folder("Zone_" .. zone.Id)
	local rng = Random.new(7000 + zone.Id) -- fixed seed: every rebuild places the same decor
	local theme = THEMES[(zone.Id - 1) % #THEMES + 1]
	local accent = ACCENTS[(zone.Id - 1) % #ACCENTS + 1]
	local s0 = math.max(zone.StartS, HUB_CLEAR_S)
	local span = zone.EndS - s0
	local rot = CM.frameAt(s0).Rotation -- the corridor is straight: one cross-plane orientation
	local beats = buildBeats(ctx, zone, folder, rng, s0)
	local sEnd = zone.EndS - (if zone.Id < #ctx.ZonesConfig.List then GATE_WALL_DEEP else 0)
	-- one cluster: `kind` plus `accents` small accent props round it (placeDecor keeps each out of the window); zone 1
	-- mirrors side clusters to the other side (Day 2 P5: the vista behind Gate_1 is symmetric from spawn)
	local function put(kind: Kind, s: number, slot: string, gap: number, spread: number, far: boolean, accents: number, mega: boolean?)
		local r = kind.R * (if mega then 3 elseif far then 2 else rng:NextNumber(0.7, 1.35))
		-- keep clear of this zone's gate, and of the wall round the next one
		local lo, hi = math.max(s0, zone.StartS + r + 10), sEnd - r - 10
		s = if lo < hi then math.clamp(s, lo, hi) else (lo + hi) / 2
		local ox, oy = slotOffsets(ctx, slot, r, rng, gap, spread, far, mega)
		local extra = {}
		for k = 1, accents do
			local ar = accent.R * rng:NextNumber(0.35, 0.6)
			extra[k] = { ar, math.clamp(s + rng:NextNumber(-1.2, 1.2) * r, zone.StartS + 12, sEnd - 12), rng:NextNumber(-1.5, 1.5) * r, rng:NextNumber(-1, 1) * r }
		end
		for _, sign in (if zone.Id == 1 and (slot == "L" or slot == "R") then { 1, -1 } else { 1 }) do
			local m = Util.Model(kind.Name, folder)
			Util.Stream(m, if mega then Enum.ModelStreamingMode.Persistent else Enum.ModelStreamingMode.PersistentPerPlayer)
			kind.Build(m, placeDecor(ctx, s, sign * ox, oy, r), r, rng, zone, rot)
			for _, e in extra do
				accent.Build(m, placeDecor(ctx, e[2], sign * (ox + e[3]), oy + e[4], e[1]), e[1], rng, zone, rot)
			end
		end
	end
	-- one cluster per ~24 studs (at least the 12 theme kinds), side picked at random; L / R near a framing beat move
	-- above or below the tunnel
	local n = math.max(#theme, math.floor(span / (DECOR_SPACING * stride(zone))))
	for j = 1, n do
		local s = s0 + span * (j - 0.5) / n + rng:NextNumber(-0.2, 0.2) * span / n
		local roll = rng:NextNumber()
		local slot = if roll < 0.36 then "L" elseif roll < 0.72 then "R" elseif roll < 0.86 then "D" else "U"
		for _, b in beats do
			if math.abs(s - b) < 24 and (slot == "L" or slot == "R") then
				slot = if roll < 0.54 then "D" else "U"
			end
		end
		put(theme[(j - 1) % #theme + 1], s, slot, 18, 45, false, rng:NextInteger(0, 2))
	end
	for j, lm in LANDMARKS[(zone.Id - 1) % #LANDMARKS + 1] do
		put(lm[1] :: Kind, s0 + span * (if j == 1 then 0.35 else 0.75), lm[2] :: string, 30, 20, true, 0)
		if zone.Id > 12 then -- twice as long: each landmark once more, on the other side
			local over = ({ L = "R", R = "L" } :: { [string]: string })[lm[2] :: string]
			put(lm[1] :: Kind, s0 + span * (if j == 1 then 0.92 else 0.17), over or lm[2] :: string, 30, 20, true, 0)
		end
	end
	local mega = MEGAS[(zone.Id - 1) % #MEGAS + 1]
	local megaS = if zone.Id == 1 then 176 else s0 + span * 0.55
	put(mega[1] :: Kind, megaS, mega[2] :: string, 30, 20, true, 0, true)
	if zone.Id == 1 then -- its two temples frame the view from the hub: they stay where they stood before the section was longer
		for _, body in folder:GetDescendants() do
			if body.Name == "SkyTemple" and body:IsA("MeshPart") then
				local left = body.Position.X < 0
				local at = if left then CM.frameAt(167, -308, -22) else CM.frameAt(186, 317, -28.5)
				local m: any = body
				while m.Parent ~= folder do
					m = m.Parent
				end
				m:PivotTo(CFrame.new(at.Position) * CFrame.Angles(0, math.rad(if left then -151 else -19), 0) * body.CFrame:ToObjectSpace(m:GetPivot()))
			end
		end
	end
	local assets = game:GetService("ReplicatedStorage"):FindFirstChild("Assets")
	local props = assets and assets:FindFirstChild("CorridorProps")
	if WALLS[zone.Id] and props and props:FindFirstChild(WALLS[zone.Id]) then
		buildFloor(ctx, zone, folder)
	else
		cloudSea(ctx, zone, folder, rng, s0) -- no wall asset installed: the Day 3 cloud sea stays
	end
	buildWalls(ctx, zone, folder, megaS, mega[2] :: string)
	return folder
end

---------------------------------------------------------------- storm clouds

-- Day 18 (risk 14 of the Day 17 doc): each section's storm cloud look comes from this table, not from id ranges:
-- { mesh, tint, glow }. tint multiplies the mesh's vertex colours and colours its debris, glow is its Neon chunk and
-- its light (PlasmaMine only: brass in the Chrono Sanctum, so the spinning mine reads as a cog, violet-black in the
-- Starsea Lagoon as a sea urchin). Sections 6-10, 12, 14 and 16 keep the void rift, Mount Olympus the thunderhead.
-- 2026-12-29: where the walls are violet themselves (6, 9, 16) the violet rift was lost before them: there it is red, which none of the three wears
local DANGER = RGB(255, 74, 62)
local STORMS: { { any } } = {
	{ "StormAnvil" }, { "StormAnvil" }, { "StormAnvil" }, { "PlasmaMine" }, { "CryoShard" }, { "VoidRift", DANGER, RGB(255, 70, 60) },
	{ "VoidRift" }, { "VoidRift" }, { "VoidRift", DANGER, RGB(255, 70, 60) }, { "VoidRift" }, { "StormAnvil" }, { "VoidRift" },
	{ "PlasmaMine", RGB(255, 206, 120), RGB(64, 224, 200) },
	{ "VoidRift" },
	{ "PlasmaMine", RGB(70, 50, 110), RGB(255, 120, 110) },
	{ "VoidRift", DANGER, RGB(255, 70, 60) },
}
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
	local look = STORMS[zone.Id] or STORMS[#STORMS]
	local kind: string, dye: Color3?, glow: Color3? = look[1], look[2], look[3]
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
			if dye then
				body.Color = dye
			end
			light(glow or RGB(230, 90, 255), 2.5, 2.2 * R)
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
				table.insert(debris, dp(asset, "IonDebris", Vector3.new(0.22, 0.14, 0.3) * R, CFrame.new(frame.Position + off) * randomTilt(spin, 1), if k == 2 then glow or RGB(120, 240, 255) else dye or RGB(70, 78, 110), if k == 2 then NEON else nil))
			end
			if dye then
				body.Color = dye
			end
			light(glow or RGB(120, 230, 255), 2, 2.2 * R)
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
	-- 2026-12-31: what of it all stands in the sky is Calm's rule; the whole sections wait in ServerStorage.CorridorSpare
	Util.Clear(game:GetService("ServerStorage"), "CorridorSpare")
	Calm.Apply()
	-- what stands at the end of the valley for who looks from the hub (ZonesConfig.HUB_GATE_S)
	local RS = game:GetService("ReplicatedStorage")
	Util.Clear(RS, "HubGate")
	local hubGate = Util.Model("HubGate")
	local nearer = ctx.CorridorMath.DIR * (ctx.ZonesConfig.HUB_GATE_S - ctx.ZonesConfig.List[1].EndS)
	local walls: any = decor:FindFirstChild("Zone_1") and (decor :: any).Zone_1:FindFirstChild("SectionWalls")
	for _, m in { gates:FindFirstChild("Gate_2"), walls and walls:FindFirstChild("GateWall_2") } :: { Model } do
		local c = m:Clone()
		c:PivotTo(c:GetPivot() + nearer)
		c.Parent = hubGate
	end
	hubGate.Parent = RS
	local parts, meshes = Util.Count(root)
	return parts, meshes, string.format("%d gates (Gate_1 = hub launch torii), framing beats + clusters + 2 far landmarks per zone, %d storm clouds", #ctx.ZonesConfig.List, placed)
end

return Corridor
