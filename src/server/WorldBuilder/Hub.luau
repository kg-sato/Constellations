--!strict
-- Hub (S3): workspace.HubIsland (Model, Persistent).
-- Flush 1 (core): Classic Stud Floor, floating-island underside, rim + posts, invisible EdgeGuard, SpawnLocation,
-- runway, trees, clouds under the edges. Flush 2 (stations): LaunchPad (+ holo chevrons rising to CorridorMath.ORIGIN),
-- Shrine, WingShop, DailyChest, EggStands/Egg_<z>. Every layout coordinate comes from WorldConfig.Hub.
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
	for i, l in layers do
		local rot = if l.Diamond then CFrame.Angles(0, math.rad(45), 0) else CFrame.identity
		Part({ Name = "Underside" .. i, Size = Vector3.new(l.W, l.H, l.W), CFrame = CFrame.new(centre.X, y - l.H / 2, centre.Z) * rot, Color = l.Color, Parent = model })
		y = y - l.H + 0.12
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

	-- A few trees (trunks solid) and clouds drifting under the island edges.
	local function tree(fx: number, fz: number, s: number)
		local base = Vector3.new(centre.X + fx * hx, top - 0.1, centre.Z + fz * hz)
		Cyl("Trunk", base, 5 * s, 1.4 * s, C.Trunk, model, true)
		Ball("Leaves", base + Vector3.new(0, 5.6 * s, 0), 6 * s, C.Leaf, model)
		Ball("Leaves", base + Vector3.new(1.3 * s, 7.6 * s, 0.7 * s), 4 * s, C.Leaf2, model)
	end
	tree(-0.36, 0.84, 1.4)
	tree(0.36, 0.84, 1.3)
	tree(-0.47, 0.05, 1.2)
	tree(0.47, 0.05, 1.25)
	tree(-0.18, 0.66, 1.1)
	tree(0.2, 0.68, 1.2)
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

local function buildShrine(ctx: Ctx): Model
	local hub = ctx.WorldConfig.Hub
	local top: number = hub.TopY
	local pos: Vector3 = hub.Shrine
	local m = Util.Model("Shrine")
	local root = Util.Anchor("Root", Vector3.new(pos.X, top + 2.5, pos.Z), m)
	m.PrimaryPart = root
	local asset = Util.Asset(ctx, "Props", "Shrine")
	if asset then
		Util.Fit(asset, 9) -- footprint stays clear of egg stand 3, about 7 studs away
		local base = Vector3.new(pos.X, top, pos.Z)
		asset:PivotTo(CFrame.lookAt(base, base + Vector3.new(if pos.X < 0 then 1 else -1, 0, 0)))
		asset.Name = "Visual"
		asset.Parent = m
	else
		Cyl("Base", Vector3.new(pos.X, top - 0.2, pos.Z), 0.9, 8, C.White, m, true)
		Cyl("Step", Vector3.new(pos.X, top + 0.55, pos.Z), 0.6, 6, C.Gold, m, true)
		Part({ Name = "Obelisk", Size = Vector3.new(1.8, 6, 1.8), CFrame = CFrame.new(pos.X, top + 4, pos.Z), Color = C.ShrineTeal, Solid = true, Parent = m })
		Part({ Name = "Crystal", Size = Vector3.new(1.7, 1.7, 1.7), CFrame = CFrame.new(pos.X, top + 9.6, pos.Z) * CFrame.Angles(math.rad(45), 0, math.rad(35)), Color = C.Holo, Material = Enum.Material.Neon, Parent = m })
		for k = 0, 3 do
			local a = math.rad(45 + 90 * k)
			Ball("Orb", Vector3.new(pos.X + 2.3 * math.cos(a), top + 1.5, pos.Z + 2.3 * math.sin(a)), 0.9, C.Gold, m)
		end
	end
	Util.Prompt(root, "Shrine", "Train", "Training Shrine")
	Util.Sign(root, "TRAINING SHRINE", "TRAIN +1/s", 9, 2.6, 9.5, { Station = "Shrine" })
	return m
end

-- WingShop: arch opening toward the runway, platform behind it with three display stands of sample wings.
local function buildWingShop(ctx: Ctx): Model
	local hub = ctx.WorldConfig.Hub
	local top: number = hub.TopY
	local pos: Vector3 = hub.WingShop
	local face = if pos.X >= 0 then -1 else 1
	local back = -face
	local m = Util.Model("WingShop")
	local root = Util.Anchor("Root", Vector3.new(pos.X, top + 2.5, pos.Z), m)
	m.PrimaryPart = root
	local asset = Util.Asset(ctx, "Props", "WingShopArch")
	if asset then
		Util.Fit(asset, 16)
		local base = Vector3.new(pos.X, top, pos.Z)
		asset:PivotTo(CFrame.lookAt(base, base + Vector3.new(face, 0, 0)))
		asset.Name = "Visual"
		asset.Parent = m
	else
		local ax = pos.X + back * 0.5
		-- platform top +0.63 (sunk 0.12); pillars sink 0.15 into it and end inside the beam (13.1..15.3)
		Part({ Name = "Platform", Size = Vector3.new(10, 0.75, 15), CFrame = CFrame.new(pos.X + back * 4.5, top + 0.255, pos.Z), Color = C.White, Solid = true, Shadow = false, Parent = m })
		for _, sz in { -1, 1 } do
			Part({ Name = "Pillar", Size = Vector3.new(1.8, 11, 1.8), CFrame = CFrame.new(ax, top + 5.98, pos.Z + sz * 6), Color = C.ShopBlue, Solid = true, Parent = m })
		end
		Part({ Name = "Beam", Size = Vector3.new(2.6, 2.2, 15.6), CFrame = CFrame.new(ax, top + 12.2, pos.Z), Color = C.Gold, Solid = true, Parent = m })
		-- white wings on the beam: each wedge's tall back edge meets the other in the middle, tips point along -Z / +Z
		for _, sz in { -1, 1 } do
			local rot = if sz < 0 then CFrame.identity else CFrame.Angles(0, math.pi, 0)
			Util.Wedge({ Name = "Wing", Size = Vector3.new(0.6, 4.2, 6.5), CFrame = CFrame.new(ax, top + 15.3, pos.Z + sz * 3.4) * rot, Color = C.White, Parent = m })
		end
		for k, col in { C.WingA, C.WingB, C.WingC } do
			local z = pos.Z + (k - 2) * 4.5
			local dx = pos.X + back * 6.5
			Cyl("Display", Vector3.new(dx, top + 0.48, z), 2.2, 2.4, C.White, m, true)
			for _, sz in { -1, 1 } do
				local rot = if sz < 0 then CFrame.identity else CFrame.Angles(0, math.pi, 0)
				Util.Wedge({ Name = "SampleWing", Size = Vector3.new(0.25, 1.8, 2.4), CFrame = CFrame.new(dx, top + 4.4, z + sz * 1.25) * rot, Color = col, Parent = m })
			end
		end
	end
	Util.Prompt(root, "WingShop", "Shop", "Wing Shop")
	Util.Sign(root, "WING SHOP", "New wings!", 10, 2.8, 16.5, { Station = "WingShop" })
	return m
end

-- DailyChest: light-blue chest with gold bands and lock, front (-Z local) toward the spawn.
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
	local asset = Util.Asset(ctx, "Props", "DailyChest")
	if asset then
		Util.Fit(asset, 6)
		asset:PivotTo(cf)
		asset.Name = "Visual"
		asset.Parent = m
	else
		-- local Y from the floor top: stand to 0.6, body 0.45..2.95, lid 2.8..4.2, bands 0.4..4.3, lock 2.35..3.55
		Cyl("Stand", base - Vector3.new(0, 0.1, 0), 0.7, 8, C.White, m, true)
		Cyl("StandTrim", base, 0.25, 8.6, C.Gold, m, false)
		Part({ Name = "Body", Size = Vector3.new(5, 2.5, 3.5), CFrame = cf * CFrame.new(0, 1.7, 0), Color = C.ChestBlue, Solid = true, Parent = m })
		Part({ Name = "Lid", Size = Vector3.new(5.4, 1.4, 3.9), CFrame = cf * CFrame.new(0, 3.5, 0), Color = C.ChestLid, Solid = true, Parent = m })
		for _, sx in { -1, 1 } do
			Part({ Name = "Band", Size = Vector3.new(0.6, 3.9, 4.1), CFrame = cf * CFrame.new(sx * 1.6, 2.35, 0), Color = C.Gold, Parent = m })
		end
		Part({ Name = "Lock", Size = Vector3.new(1, 1.2, 0.4), CFrame = cf * CFrame.new(0, 2.95, -2.15), Color = C.Gold, Parent = m })
	end
	Util.Prompt(root, "DailyChest", "Claim", "Daily Chest")
	Util.Sign(root, "DAILY CHEST", "Free reward!", 9, 2.6, 5, { Station = "DailyChest" })
	return m
end

-- EggStands/Egg_<z>: one stand per hub.EggStands entry with a placeholder egg in the zone accent colour.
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
		Cyl("Stand", Vector3.new(pos.X, top - 0.15, pos.Z), 1.6, 4, C.White, m, true)
		Cyl("StandTrim", Vector3.new(pos.X, top + 1.2, pos.Z), 0.4, 4.4, accent, m, false)
		local eggBase = Vector3.new(pos.X, top + 1.5, pos.Z)
		local asset = Util.Asset(ctx, "Eggs", "Egg_" .. z)
		if asset then
			Util.Fit(asset, 4)
			asset:PivotTo(CFrame.lookAt(eggBase, eggBase + Vector3.new(if pos.X < 0 then 1 else -1, 0, 0)))
			asset.Name = "Visual"
			asset.Parent = m
		else
			local egg = Ball("Egg", eggBase + Vector3.new(0, 1.95, 0), 3, accent, m)
			local mesh = Instance.new("SpecialMesh")
			mesh.MeshType = Enum.MeshType.Sphere
			mesh.Scale = Vector3.new(1, 1.3, 1)
			mesh.Parent = egg
		end
		local cost = eggCost(ctx, z)
		Util.Prompt(root, "Egg", "Open", zoneName .. " Egg", { ZoneId = z })
		Util.Sign(root, string.upper(zoneName) .. " EGG", if cost then Util.Short(cost) .. " Stardust" else "", 9, 2.6, 5.5, { Station = "Egg", ZoneId = z })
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
