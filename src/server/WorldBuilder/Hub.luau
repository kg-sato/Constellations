--!strict
-- Hub (S3): workspace.HubIsland (Model, Persistent).
-- Flush 1 (core): Classic Stud Floor, floating-island underside + hanging rocks, rim + posts, invisible EdgeGuard,
-- SpawnLocation, runway + lamps, trees, bushes, clouds under the edges. Flush 2 (stations): LaunchPad (+ holo chevrons
-- rising to CorridorMath.ORIGIN), Shrine, WingShop, DailyChest, EggStands/Egg_<z> (S4 meshes from
-- ReplicatedStorage.Assets when inserted, primitives otherwise). Every layout coordinate comes from WorldConfig.Hub.
-- The launch gateway torii over the runway end is SkyCorridor.SectionGates.Gate_1 (Corridor.luau).
-- Z-fight rule: stacked parts sink 0.08-0.15 into what they stand on, trims overhang edges by 0.3, and any two
-- same-facing faces that could overlap get different heights (see the per-part comments).
local Util = require(script.Parent.Util)

type Ctx = Util.Ctx

local RGB = Color3.fromRGB
local Part, Cyl, Ball = Util.Part, Util.Cyl, Util.Ball

local C = {
	Rim = RGB(236, 240, 248),
	Post = RGB(70, 140, 255),
	Gold = RGB(255, 205, 70),
	Dirt = RGB(165, 116, 72),
	Dirt2 = RGB(140, 98, 62),
	Rock = RGB(150, 140, 150),
	Runway = RGB(244, 246, 252),
	Arrow = RGB(70, 200, 255),
	PadRim = RGB(60, 140, 255),
	PadDisc = RGB(255, 125, 205),
	PadCentre = RGB(255, 222, 70),
	Holo = RGB(80, 235, 255),
	White = RGB(250, 250, 255),
	ShopBlue = RGB(120, 205, 255),
	ShrineTeal = RGB(110, 225, 235),
	ChestBlue = RGB(120, 205, 255),
	ChestLid = RGB(95, 180, 250),
	Trunk = RGB(150, 100, 62),
	Leaf = RGB(95, 205, 80),
	Leaf2 = RGB(150, 228, 95),
	Cloud = RGB(255, 255, 255),
	WingA = RGB(120, 210, 255),
	WingB = RGB(255, 210, 70),
	WingC = RGB(255, 120, 210),
	RockBlue = RGB(120, 126, 152),
	Lamp = RGB(255, 236, 150),
	Stone = RGB(232, 234, 242),
	ArchBlue = RGB(160, 210, 245),
}

local Hub = {}

-- V-shaped arrow pointing along cf.LookVector (local -Z). The two arms sit `lift` apart in local Y so their top and
-- bottom faces never share a plane where they cross at the tip.
local function chevron(parent: Instance, cf: CFrame, len: number, width: number, thick: number, color: Color3, material: Enum.Material?, transparency: number?, lift: number)
	local th = math.rad(35)
	for i, side in { -1, 1 } do
		Part({
			Name = "Chevron", Size = Vector3.new(width, thick, len),
			CFrame = cf * CFrame.new(side * 0.5 * len * math.sin(th), (i - 1) * lift, 0) * CFrame.Angles(0, side * th, 0),
			Color = color, Material = material, Transparency = transparency, Parent = parent,
		})
	end
end

local function eggCost(ctx: Ctx, zoneId: number): number?
	local eggs = ctx.ShopConfig and ctx.ShopConfig.Eggs
	if type(eggs) ~= "table" then
		return nil
	end
	for _, e in eggs do
		if type(e) == "table" and e.ZoneId == zoneId and type(e.Cost) == "number" then
			return e.Cost
		end
	end
	return nil
end

local function buildCore(ctx: Ctx): Model
	local WC = ctx.WorldConfig
	local hub = WC.Hub
	local top: number = hub.TopY
	local centre: Vector3 = hub.FloorCenter
	local size: Vector3 = hub.FloorSize
	local hx, hz = size.X / 2, size.Z / 2
	local plotHalf: Vector3 = WC.PLOT_SIZE / 2

	local model = Util.Model("HubIsland")
	Util.Stream(model, Enum.ModelStreamingMode.Persistent)

	-- Floor: Classic Studs, top at hub.TopY.
	local floor = Part({ Name = "Floor", Size = size, CFrame = CFrame.new(centre), Color = ctx.ZonesConfig.List[1].Colors.GroundTop, Solid = true, Shadow = false, Parent = model })
	Util.Studs(ctx, floor, "CheckerStud", 16)
	model.PrimaryPart = floor

	-- Floating-island underside: square / 45-degree diamond layers, each sunk 0.12 into the one above (all tops and
	-- bottoms at different heights; every layer stays inside the floor footprint and above the ground slabs).
	local layers = {
		{ W = size.X - 8, H = 6, Diamond = false, Color = C.Dirt },
		{ W = (size.X - 8) * 0.7, H = 7, Diamond = true, Color = C.Dirt2 },
		{ W = size.X * 0.58, H = 8, Diamond = false, Color = C.Dirt },
		{ W = size.X * 0.45, H = 8, Diamond = true, Color = C.Dirt2 },
		{ W = size.X * 0.29, H = 8, Diamond = false, Color = C.Dirt },
		{ W = size.X * 0.22, H = 7, Diamond = true, Color = C.Rock },
	}
	local y = centre.Y - size.Y / 2 + 0.12
	-- owner 2026-12-07 (pixel style, REF-057 divots and points): the voxel underside replaces the layers and hanging rocks
	local under = Util.Asset(ctx, "Props", "HubUnderside")
	if under then
		local _, ext = under:GetBoundingBox()
		under:PivotTo(CFrame.new(centre.X, y - ext.Y, centre.Z))
		under.Name = "Underside"
		under.Parent = model
		layers = {}
	end
	for i, l in layers do
		local rot = if l.Diamond then CFrame.Angles(0, math.rad(45), 0) else CFrame.identity
		Part({ Name = "Underside" .. i, Size = Vector3.new(l.W, l.H, l.W), CFrame = CFrame.new(centre.X, y - l.H / 2, centre.Z) * rot, Color = l.Color, Parent = model })
		y = y - l.H + 0.12
	end

	-- Hanging rocks under the floor edges (REF-026 chunky floating-island underside): tilted blocks whose tops sit
	-- inside the floor at their own heights (-1.9 - 0.004 n), yaw 10..35 degrees off the axes (never 45, the diamond
	-- layers), so no face lines up with the floor or a layer.
	local rockRng = Random.new(4242)
	local n = 0
	for side = 0, if under then -1 else 3 do
		for t = -2, 2 do
			n += 1
			local along = t * 0.4 * (hx - 12) + rockRng:NextNumber(-6, 6)
			local edge = hx - 7 - rockRng:NextNumber(0, 5)
			local px, pz = along, edge
			if side == 1 then
				px, pz = along, -edge
			elseif side == 2 then
				px, pz = edge, along
			elseif side == 3 then
				px, pz = -edge, along
			end
			local w, h = rockRng:NextNumber(9, 14), rockRng:NextNumber(10, 22)
			local topY = centre.Y - size.Y / 2 + 0.1 - 0.004 * n
			local tilt = CFrame.Angles(rockRng:NextNumber(-0.12, 0.12), math.rad(rockRng:NextNumber(10, 35)), rockRng:NextNumber(-0.12, 0.12))
			Part({ Name = "HangingRock", Size = Vector3.new(w, h, w * rockRng:NextNumber(0.75, 1)), CFrame = CFrame.new(centre.X + px, topY - h / 2, centre.Z + pz) * tilt, Color = if n % 3 == 0 then C.Dirt2 else C.RockBlue, Parent = model })
		end
	end

	-- Rim: light trim on the floor edges. Outer faces overhang the floor edge by 0.3 (never in the floor's side
	-- planes); W/E rims run full depth, N/S rims fit between them (edge contact only) and stop 0.4 short of any plot
	-- slab that overhangs that edge (plots 4 and 8 hang over +Z).
	local rimFolder = Util.Folder("Rim", model)
	local rimW, out = 2, 0.3
	local ex, ez = hx + out, hz + out
	local rimBottom, rimTop = top - 0.15, top + 1.1
	local rimY, rimH = (rimBottom + rimTop) / 2, rimTop - rimBottom
	local function freeHalf(sign: number): number
		local half = ex - rimW
		for _, p in WC.Plots do
			if sign * p.Center.Z + plotHalf.Z > hz then
				half = math.min(half, math.abs(p.Center.X) - plotHalf.X - 0.4)
			end
		end
		return half
	end
	for _, sx in { -1, 1 } do
		Part({ Name = "Rim", Size = Vector3.new(rimW, rimH, 2 * ez), CFrame = CFrame.new(centre.X + sx * (ex - rimW / 2), rimY, centre.Z), Color = C.Rim, Solid = true, Parent = rimFolder })
	end
	for _, sz in { -1, 1 } do
		local half = freeHalf(sz)
		Part({ Name = "Rim", Size = Vector3.new(2 * half, rimH, rimW), CFrame = CFrame.new(centre.X, rimY, centre.Z + sz * (ez - rimW / 2)), Color = C.Rim, Solid = true, Parent = rimFolder })
	end
	local function post(x: number, z: number, cap: boolean)
		Cyl("Post", Vector3.new(x, top - 0.1, z), 3.4, 2.2, C.Post, rimFolder, true)
		if cap then
			Ball("PostCap", Vector3.new(x, top + 3.6, z), 1.8, C.Gold, rimFolder)
		end
	end
	local px, pz = ex - rimW / 2, ez - rimW / 2
	for _, sx in { -1, 1 } do
		for _, sz in { -1, 1 } do
			post(centre.X + sx * px, centre.Z + sz * pz, true)
		end
		for _, f in { -0.5, 0, 0.5 } do
			post(centre.X + sx * px, centre.Z + f * hz, false)
		end
	end
	for _, f in { -0.67, -0.33, 0.33, 0.67 } do
		post(centre.X + f * hx, centre.Z - pz, false)
	end
	local nHalf = freeHalf(1)
	for _, sx in { -1, 1 } do
		post(centre.X + sx * (nHalf - 1.2), centre.Z + pz, true)
	end

	-- EdgeGuard: invisible walls so players cannot walk or jump off the island (jump apex ~7.2 studs). They follow
	-- the outline of the floor plus the overhanging plots. The -Z side, which flights leave over, is only 8 tall so a
	-- launch that dips early never clips it (corridor line crosses it about 17 studs up).
	local guard = Util.Folder("EdgeGuard", model)
	local function wall(x0: number, z0: number, x1: number, z1: number, height: number)
		Part({
			Name = "Guard", Size = Vector3.new(math.max(math.abs(x1 - x0), 1), height, math.max(math.abs(z1 - z0), 1)),
			CFrame = CFrame.new((x0 + x1) / 2, top + height / 2, (z0 + z1) / 2), Color = C.White, Transparency = 1,
			Solid = true, Shadow = false, Parent = guard,
		})
	end
	local GUARD_H, GUARD_H_LAUNCH = 12, 8
	local gx, gz = hx + 0.5, hz + 0.5
	wall(centre.X - gx, centre.Z - gz - 0.5, centre.X - gx, centre.Z + gz + 0.5, GUARD_H)
	wall(centre.X + gx, centre.Z - gz - 0.5, centre.X + gx, centre.Z + gz + 0.5, GUARD_H)
	for _, sz in { -1, 1 } do
		local h = if sz < 0 then GUARD_H_LAUNCH else GUARD_H
		local edgeZ = centre.Z + sz * gz
		local bumps: { { X0: number, X1: number, Far: number } } = {}
		for _, p in WC.Plots do
			if sz * p.Center.Z + plotHalf.Z > hz then
				table.insert(bumps, { X0 = p.Center.X - plotHalf.X, X1 = p.Center.X + plotHalf.X, Far = p.Center.Z + sz * (plotHalf.Z + 0.5) })
			end
		end
		table.sort(bumps, function(a, b)
			return a.X0 < b.X0
		end)
		local x = centre.X - gx - 0.5
		for _, b in bumps do
			wall(x, edgeZ, b.X0 - 0.5, edgeZ, h)
			wall(b.X0 - 0.5, centre.Z + sz * hz, b.X0 - 0.5, b.Far, h)
			wall(b.X0 - 1, b.Far, b.X1 + 1, b.Far, h)
			wall(b.X1 + 0.5, centre.Z + sz * hz, b.X1 + 0.5, b.Far, h)
			x = b.X1 + 0.5
		end
		wall(x, edgeZ, centre.X + gx + 0.5, edgeZ, h)
	end

	-- SpawnLocation at hub.Spawn: neutral, no forcefield, invisible and decal-less; top 0.1 above the floor.
	local spawn = Instance.new("SpawnLocation")
	spawn.Name = "SpawnLocation"
	spawn.Anchored = true
	spawn.Size = Vector3.new(8, 1, 8)
	spawn.CFrame = hub.Spawn * CFrame.new(0, -0.4, 0)
	spawn.Transparency = 1
	spawn.CanCollide = false
	spawn.CanTouch = false
	spawn.CanQuery = false
	spawn.CastShadow = false
	spawn.TopSurface = Enum.SurfaceType.Smooth
	spawn.BottomSurface = Enum.SurfaceType.Smooth
	spawn.Neutral = true
	spawn.Duration = 0
	spawn.Enabled = true
	spawn.Parent = model

	-- Runway from the spawn to the launch pad (top +0.22, sunk 0.08; its far end tucks 0.5 under the pad rim) with
	-- arrows pointing -Z toward the pad and the corridor.
	local spawnPos: Vector3 = hub.Spawn.Position
	local pad: Vector3 = hub.LaunchPad
	local padR: number = hub.LaunchPadRadius
	local z0, z1 = spawnPos.Z + 4.5, pad.Z + padR - 0.5
	Part({ Name = "Runway", Size = Vector3.new(12, 0.3, z0 - z1), CFrame = CFrame.new(pad.X, top + 0.07, (z0 + z1) / 2), Color = C.Runway, Solid = true, Shadow = false, Parent = model })
	local zA, zB = spawnPos.Z - 14, z1 + 8
	for k = 0, 3 do
		chevron(model, CFrame.new(pad.X, top + 0.24, zA + (zB - zA) * k / 3), 5, 0.9, 0.22, C.Arrow, nil, nil, 0.05)
	end

	-- Runway lamps (no lights: neon bulbs only, readable at any graphics quality), 8 studs either side of the centre.
	for k = 0, 3 do
		local lz = spawnPos.Z - 10 - k * 15
		for _, sx in { -1, 1 } do
			Cyl("LampPost", Vector3.new(pad.X + sx * 8, top - 0.1, lz), 4.6, 0.7, C.White, model)
			Ball("Lamp", Vector3.new(pad.X + sx * 8, top + 4.9, lz), 1.6, C.Lamp, model, Enum.Material.Neon)
		end
	end

	-- A few trees (trunks solid), bushes and clouds drifting under the island edges.
	local treeN = 0
	local function tree(fx: number, fz: number, s: number)
		local base = Vector3.new(centre.X + fx * hx, top - 0.1, centre.Z + fz * hz)
		treeN += 1
		-- owner 2026-12-07 (pixel style): voxel trees; the trunk stays as an invisible solid collider
		local v = Util.Asset(ctx, "Props", if treeN % 3 == 0 then "VoxTreePink" else "VoxTree")
		local trunk = Cyl("Trunk", base, 5 * s, 1.4 * s, C.Trunk, model, true)
		if v then
			trunk.Transparency = 1
			local _, ext = v:GetBoundingBox()
			v:ScaleTo(9.5 * s / ext.Y)
			v:PivotTo(CFrame.new(base) * CFrame.Angles(0, treeN * 1.3, 0))
			v.Name = "Tree"
			v.Parent = model
			return
		end
		Ball("Leaves", base + Vector3.new(0, 5.6 * s, 0), 6 * s, C.Leaf, model)
		Ball("Leaves", base + Vector3.new(1.3 * s, 7.6 * s, 0.7 * s), 4 * s, C.Leaf2, model)
	end
	tree(-0.36, 0.84, 1.4)
	tree(0.36, 0.84, 1.3)
	tree(-0.47, 0.05, 1.2)
	tree(0.47, 0.05, 1.25)
	tree(-0.18, 0.66, 1.1)
	tree(0.2, 0.68, 1.2)
	for _, b in { { -0.3, 0.84 }, { 0.3, 0.84 }, { -0.42, 0.1 }, { 0.42, 0.1 }, { -0.13, 0.6 }, { 0.26, 0.62 } } do
		local bp = Vector3.new(centre.X + b[1] * hx, top, centre.Z + b[2] * hz)
		-- blocky bushes (pixel style): two offset cubes, heights 0.07 apart so no faces share a plane
		Part({ Name = "Bush", Size = Vector3.new(3.6, 3.03, 3.6), CFrame = CFrame.new(bp + Vector3.new(0, 1.4, 0)) * CFrame.Angles(0, 0.3, 0), Color = C.Leaf, Parent = model })
		Part({ Name = "Bush", Size = Vector3.new(2.4, 2.1, 2.4), CFrame = CFrame.new(bp + Vector3.new(1.9, 0.9, 0.9)) * CFrame.Angles(0, 0.75, 0), Color = C.Leaf2, Parent = model })
	end
	local clouds = {
		{ 1.22, -16, 0.2 }, { 1.12, -24, -0.55 }, { -1.22, -20, -0.1 }, { -1.1, -26, 0.62 },
		{ 0.55, -22, 1.27 }, { -0.62, -18, 1.25 }, { 0.92, -30, 0.95 }, { -0.92, -28, -0.88 },
	}
	for _, c in clouds do
		local p = Vector3.new(centre.X + c[1] * hx, c[2], centre.Z + c[3] * hz)
		Ball("Cloud", p, 9, C.Cloud, model)
		Ball("Cloud", p + Vector3.new(5, -1, 1), 7, C.Cloud, model)
		Ball("Cloud", p + Vector3.new(-4.5, -1.5, -1), 6.5, C.Cloud, model)
	end
	return model
end

-- LaunchPad: radius hub.LaunchPadRadius disc (rim / pink disc / yellow centre, tops 2.4 / 2.6 / 2.8), floor chevrons
-- pointing -Z, and holo chevrons + rails rising along the corridor line from the pad to CorridorMath.ORIGIN (s = 0).
-- No prompt: FlightClient uses the distance (CONTRACTS 11b).
local function buildLaunchPad(ctx: Ctx): Model
	local hub = ctx.WorldConfig.Hub
	local CM = ctx.CorridorMath
	local top: number = hub.TopY
	local pos: Vector3 = hub.LaunchPad
	local r: number = hub.LaunchPadRadius
	local m = Util.Model("LaunchPad")
	m:SetAttribute("Station", "LaunchPad")
	m:SetAttribute("Radius", r)
	local root = Util.Anchor("Root", Vector3.new(pos.X, top + 3, pos.Z), m)
	m.PrimaryPart = root
	local asset = Util.Asset(ctx, "Props", "LaunchPad")
	if asset then
		Util.Fit(asset, 2 * r)
		local base = Vector3.new(pos.X, top, pos.Z)
		asset:PivotTo(CFrame.lookAt(base, base - Vector3.new(0, 0, 1)))
		asset.Name = "Visual"
		asset.Parent = m
	else
		Cyl("Rim", Vector3.new(pos.X, top - 0.2, pos.Z), 0.6, 2 * r, C.PadRim, m, true)
		Cyl("Disc", Vector3.new(pos.X, top + 0.3, pos.Z), 0.3, 2 * r - 3, C.PadDisc, m, true)
		Cyl("Centre", Vector3.new(pos.X, top + 0.5, pos.Z), 0.3, 12, C.PadCentre, m, true)
		for k = 0, 2 do
			chevron(m, CFrame.new(pos.X, top + 0.62, pos.Z - 8 - 3.3 * k), 3.4, 0.7, 0.2, C.White, nil, nil, 0.05)
		end
	end
	for _, s in { -10, -4, 2 } do
		chevron(m, CM.frameAt(s, 0, -3), 6, 0.7, 0.25, C.Holo, Enum.Material.Neon, 0.35, 0.06)
	end
	for _, side in { -1, 1 } do
		Part({ Name = "HoloRail", Size = Vector3.new(0.35, 0.35, 16), CFrame = CM.frameAt(-4, side * 4.6, -3.4), Color = C.Holo, Material = Enum.Material.Neon, Transparency = 0.35, Parent = m })
	end
	Util.Sign(root, "LAUNCH PAD", "Stand here to fly", 9, 2.6, 6, { Station = "LaunchPad" })
	return m
end

-- Station visuals that are bigger than the space between the stations (Shrine ~14 tall, Wing Shop arch ~24 wide)
-- stand a few studs outward and toward +Z of their WorldConfig point, clear of the egg stands; the Root (Prompt, server
-- StationRadius 14) stays on the WorldConfig point. Their Sign hangs on an invisible SignAnchor over the visual
-- (WorldBillboards finds the station by the Model name).
local SHRINE_SHIFT, SHOP_SHIFT = Vector3.new(5, 0, 4), Vector3.new(7, 0, 4)

local function shifted(pos: Vector3, shift: Vector3): Vector3
	local out = if pos.X < 0 then -1 else 1
	return Vector3.new(pos.X + out * shift.X, pos.Y, pos.Z + shift.Z)
end

local function signAbove(m: Model, at: Vector3, title: string, sub: string, width: number, height: number, minTop: number, station: string)
	local topY = minTop
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 then
			local cf, sz = d.CFrame, d.Size -- world AABB half-height of the part
			local halfY = math.abs(cf.RightVector.Y) * sz.X / 2 + math.abs(cf.UpVector.Y) * sz.Y / 2 + math.abs(cf.LookVector.Y) * sz.Z / 2
			topY = math.max(topY, cf.Position.Y + halfY)
		end
	end
	local anchor = Util.Anchor("SignAnchor", Vector3.new(at.X, topY + 1.5, at.Z), m)
	Util.Sign(anchor, title, sub, width, height, 1.5, { Station = station })
end

-- Training Shrine (REF-029): low stone base, gold step, neon pad, two floating gold rings and a neon crystal.
local function buildShrine(ctx: Ctx): Model
	local hub = ctx.WorldConfig.Hub
	local top: number = hub.TopY
	local pos: Vector3 = hub.Shrine
	local vis = shifted(pos, SHRINE_SHIFT)
	local m = Util.Model("Shrine")
	local root = Util.Anchor("Root", Vector3.new(pos.X, top + 2.5, pos.Z), m)
	m.PrimaryPart = root
	local base = Vector3.new(vis.X, top, vis.Z)
	local face = if pos.X < 0 then 1 else -1
	local asset = Util.Asset(ctx, "Props", "Shrine")
	if asset then
		Util.Fit(asset, 14)
		asset:PivotTo(CFrame.lookAt(base, base + Vector3.new(face, 0, 0)))
		asset.Name = "Visual"
		asset.Parent = m
	else
		Cyl("Base", base - Vector3.new(0, 0.2, 0), 1.2, 11, C.Stone, m, true) -- top +1.0
		Cyl("Step", base + Vector3.new(0, 0.9, 0), 0.6, 8, C.Gold, m, true) -- top +1.5
		Cyl("Pad", base + Vector3.new(0, 1.4, 0), 0.35, 5.6, C.ShrineTeal, m, false, Enum.Material.Neon) -- top +1.75
		for k = 0, 3 do
			local a = math.rad(45 + 90 * k)
			Ball("Orb", base + Vector3.new(4.6 * math.cos(a), 1.3, 4.6 * math.sin(a)), 1.2, C.Gold, m)
		end
		local flat = CFrame.Angles(math.pi / 2, 0, 0) -- rings lie flat (frame X/Y plane -> world X/Z)
		Util.Arc(m, CFrame.new(base + Vector3.new(0, 4, 0)) * flat, 4.4, 4.4, 0, 2 * math.pi, 8, 0.7, 0.5, C.Gold)
		Util.Arc(m, CFrame.new(base + Vector3.new(0, 6.6, 0)) * CFrame.Angles(0, math.rad(22.5), 0) * flat, 3.2, 3.2, 0, 2 * math.pi, 8, 0.6, 0.45, C.Gold)
		Part({ Name = "Crystal", Size = Vector3.new(2.6, 2.6, 2.6), CFrame = CFrame.new(base + Vector3.new(0, 9.2, 0)) * CFrame.Angles(math.rad(45), 0, math.rad(35)), Color = C.Holo, Material = Enum.Material.Neon, Parent = m })
	end
	Util.Prompt(root, "Shrine", "Train", "Training Shrine")
	signAbove(m, vis, "TRAINING SHRINE", "TRAIN +1/s", 9, 2.6, top + 11, "Shrine")
	return m
end

-- WingShop (REF-030): light-blue arch with gold bases, capitals, inner trim and keystone on a white platform, three
-- display stands with sample wings behind it; the opening faces the runway.
local function buildWingShop(ctx: Ctx): Model
	local hub = ctx.WorldConfig.Hub
	local top: number = hub.TopY
	local pos: Vector3 = hub.WingShop
	local vis = shifted(pos, SHOP_SHIFT)
	local face = if pos.X >= 0 then -1 else 1
	local m = Util.Model("WingShop")
	local root = Util.Anchor("Root", Vector3.new(pos.X, top + 2.5, pos.Z), m)
	m.PrimaryPart = root
	local base = Vector3.new(vis.X, top, vis.Z)
	local cf = CFrame.lookAt(base, base + Vector3.new(face, 0, 0)) -- local X = arch width, -Z = toward the runway
	local asset = Util.Asset(ctx, "Props", "WingShopArch")
	if asset then
		Util.FitWidth(asset, 18, 32, 24)
		asset:PivotTo(cf)
		asset.Name = "Visual"
		asset.Parent = m
	else
		-- local Y from the floor top: platform -0.12..0.48, bases 0.35..1.95, pillars 0.4..14.4, capitals 13.6..14.8
		Part({ Name = "Platform", Size = Vector3.new(26, 0.6, 13), CFrame = cf * CFrame.new(0, 0.18, 3), Color = C.White, Solid = true, Shadow = false, Parent = m })
		for _, sx in { -1, 1 } do
			Part({ Name = "PillarBase", Size = Vector3.new(3.8, 1.6, 3.8), CFrame = cf * CFrame.new(sx * 9.5, 1.15, 0), Color = C.Gold, Solid = true, Parent = m })
			-- depth 3.2: front/back faces at +-1.6, never in the blue arc's +-1.5 / +-1.23 planes
			Part({ Name = "Pillar", Size = Vector3.new(3, 14, 3.2), CFrame = cf * CFrame.new(sx * 9.5, 7.4, 0), Color = C.ArchBlue, Solid = true, Parent = m })
			Part({ Name = "Capital", Size = Vector3.new(3.8, 1.2, 3.8), CFrame = cf * CFrame.new(sx * 9.5, 14.2, 0), Color = C.Gold, Parent = m })
		end
		local archFrame = cf * CFrame.new(0, 14.6, 0)
		Util.Arc(m, archFrame, 9.5, 6, 0, math.pi, 7, 2.6, 3, C.ArchBlue)
		Util.Arc(m, archFrame, 7.7, 4.4, 0, math.pi, 7, 0.8, 3.4, C.Gold)
		Part({ Name = "Keystone", Size = Vector3.new(3.4, 3.6, 3.8), CFrame = archFrame * CFrame.new(0, 6.4, 0), Color = C.Gold, Parent = m })
		for k, col in { C.WingA, C.WingB, C.WingC } do
			local d = cf * CFrame.new((k - 2) * 5.5, 0, 5)
			Cyl("Display", (d * CFrame.new(0, 0.4, 0)).Position, 1.8, 3, C.White, m, true)
			for _, sz in { -1, 1 } do
				local rot = if sz < 0 then CFrame.identity else CFrame.Angles(0, math.pi, 0)
				Util.Wedge({ Name = "SampleWing", Size = Vector3.new(0.25, 1.8, 2.4), CFrame = d * CFrame.new(sz * 1.25, 3.6, 0) * CFrame.Angles(0, math.pi / 2, 0) * rot, Color = col, Parent = m })
			end
		end
	end
	Util.Prompt(root, "WingShop", "Shop", "Wing Shop")
	signAbove(m, vis, "WING SHOP", "New wings!", 10, 2.8, top + 20, "WingShop")
	return m
end

-- DailyChest (REF-054): white plinth with a gold trim; chest front (-Z local) toward the spawn.
local function buildDailyChest(ctx: Ctx): Model
	local hub = ctx.WorldConfig.Hub
	local top: number = hub.TopY
	local pos: Vector3 = hub.DailyChest
	local spawnPos: Vector3 = hub.Spawn.Position
	local m = Util.Model("DailyChest")
	local root = Util.Anchor("Root", Vector3.new(pos.X, top + 2.5, pos.Z), m)
	m.PrimaryPart = root
	local base = Vector3.new(pos.X, top, pos.Z)
	local toward = Vector3.new(spawnPos.X, top, spawnPos.Z)
	local cf = if (toward - base).Magnitude > 0.1 then CFrame.lookAt(base, toward) else CFrame.new(base)
	-- plinth: stand top +0.6, gold trim ring +0.0..+0.25 (0.3 wider)
	Cyl("Stand", base - Vector3.new(0, 0.1, 0), 0.7, 8, C.White, m, true)
	Cyl("StandTrim", base, 0.25, 8.6, C.Gold, m, false)
	local asset = Util.Asset(ctx, "Props", "DailyChest")
	if asset then
		Util.Fit(asset, 6)
		asset:PivotTo(cf * CFrame.new(0, 0.55, 0))
		asset.Name = "Visual"
		asset.Parent = m
	else
		-- local Y from the floor top: body 0.45..2.95, lid 2.8..4.2, bands 0.4..4.3, lock 2.35..3.55
		Part({ Name = "Body", Size = Vector3.new(5, 2.5, 3.5), CFrame = cf * CFrame.new(0, 1.7, 0), Color = C.ChestBlue, Solid = true, Parent = m })
		Part({ Name = "Lid", Size = Vector3.new(5.4, 1.4, 3.9), CFrame = cf * CFrame.new(0, 3.5, 0), Color = C.ChestLid, Solid = true, Parent = m })
		for _, sx in { -1, 1 } do
			Part({ Name = "Band", Size = Vector3.new(0.6, 3.9, 4.1), CFrame = cf * CFrame.new(sx * 1.6, 2.35, 0), Color = C.Gold, Parent = m })
		end
		Part({ Name = "Lock", Size = Vector3.new(1, 1.2, 0.4), CFrame = cf * CFrame.new(0, 2.95, -2.15), Color = C.Gold, Parent = m })
	end
	Util.Prompt(root, "DailyChest", "Claim", "Daily Chest")
	signAbove(m, pos, "DAILY CHEST", "Free reward!", 9, 2.6, top + 5, "DailyChest")
	return m
end

-- EggStands/Egg_<z>: white stand with a zone-colour trim and neon glow disc, egg (~6 tall) in the zone accent colour.
local function buildEggStands(ctx: Ctx): Folder
	local hub = ctx.WorldConfig.Hub
	local top: number = hub.TopY
	local folder = Util.Folder("EggStands")
	for z, pos in hub.EggStands do
		local zone = ctx.ZonesConfig.List[z]
		local accent: Color3 = if zone then zone.Colors.Accent else C.Gold
		local zoneName: string = if zone then zone.Name else ("Zone " .. z)
		local m = Util.Model("Egg_" .. z, folder)
		m:SetAttribute("ZoneId", z)
		local root = Util.Anchor("Root", Vector3.new(pos.X, top + 2.5, pos.Z), m)
		m.PrimaryPart = root
		-- glow disc -0.08..+0.12, stand -0.15..+1.45, trim +1.2..+1.6 (0.2 wider), egg base +1.55
		local glow = Cyl("Glow", Vector3.new(pos.X, top - 0.08, pos.Z), 0.2, 7.4, accent, m, false, Enum.Material.Neon)
		glow.Transparency = 0.35
		Cyl("Stand", Vector3.new(pos.X, top - 0.15, pos.Z), 1.6, 5, C.White, m, true)
		Cyl("StandTrim", Vector3.new(pos.X, top + 1.2, pos.Z), 0.4, 5.4, accent, m, false)
		local eggBase = Vector3.new(pos.X, top + 1.55, pos.Z)
		local asset = Util.Asset(ctx, "Eggs", "Egg_" .. z)
		if asset then
			Util.Fit(asset, 6)
			asset:PivotTo(CFrame.lookAt(eggBase, eggBase + Vector3.new(if pos.X < 0 then 1 else -1, 0, 0)))
			asset.Name = "Visual"
			asset.Parent = m
		else
			local egg = Ball("Egg", eggBase + Vector3.new(0, 2.5, 0), 4, accent, m)
			local mesh = Instance.new("SpecialMesh")
			mesh.MeshType = Enum.MeshType.Sphere
			mesh.Scale = Vector3.new(1, 1.3, 1)
			mesh.Parent = egg
		end
		local cost = eggCost(ctx, z)
		Util.Prompt(root, "Egg", "Open", zoneName .. " Egg", { ZoneId = z })
		Util.Sign(root, string.upper(zoneName) .. " EGG", if cost then Util.Short(cost) .. " Stardust" else "", 9, 2.6, 7.5, { Station = "Egg", ZoneId = z })
	end
	return folder
end

-- Two flushes (core, stations), each built outside the DataModel, parented, then one task.wait().
function Hub.Build(ctx: Ctx): (number, number, string)
	Util.Clear(workspace, "HubIsland")
	local model = buildCore(ctx)
	model.Parent = workspace
	task.wait()
	local stations: { Instance } = { buildLaunchPad(ctx), buildShrine(ctx), buildWingShop(ctx), buildDailyChest(ctx), buildEggStands(ctx) }
	for _, s in stations do
		s.Parent = model
	end
	task.wait()
	local parts, meshes = Util.Count(model)
	return parts, meshes, "HubIsland (Persistent), 6 egg stands"
end

return Hub
