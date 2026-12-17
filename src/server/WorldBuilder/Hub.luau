--!strict
-- Hub (S3): workspace.HubIsland (Model, Persistent).
-- Flush 1 (core): Classic Stud Floor, floating-island underside + hanging rocks, rim + posts, invisible EdgeGuard,
-- SpawnLocation, runway, spawn medallion, marble walks, the back temple, clouds under the edges. Flush 2 (stations):
-- LaunchPad (+ holo chevrons rising to CorridorMath.ORIGIN), WingShop and DailyChest in their marble shrines (the chest
-- is the S4 mesh from ReplicatedStorage.Assets when inserted, primitives otherwise). Every layout coordinate comes from
-- WorldConfig.Hub and WorldConfig.Plots.
-- Day 17 (owner: "Fully go into the roman temple theme for the hub if you already decided for the front"): Gate_1 at the
-- launch edge is a Roman temple front (Corridor.luau), so the whole hub follows it: a warm marble floor, marble walks,
-- the station shrines facing each other across the back court and a temple closing the court, all in Gate_1's white
-- marble, sky-blue frieze and gold, with braziers and a laurel wreath on the temple.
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
	-- Day 17 Roman palette (Marble and Frieze are Gate_1's, Corridor.luau)
	Floor = RGB(240, 230, 212),
	Walk = RGB(252, 250, 246),
	Marble = RGB(244, 242, 248),
	Frieze = RGB(120, 186, 255),
	ShopWall = RGB(176, 222, 255),
	ChestFrieze = RGB(255, 140, 200),
	ChestWall = RGB(255, 212, 234),
	Laurel = RGB(110, 190, 85),
	Flame = RGB(255, 150, 50),
}

local Hub = {}

-- Day 5 lobby props (tools/art/hub_stations.py, hub_decor.py -> Assets.Props, installed by tools/hub_props_swap.py):
-- a clone stands with its ground-centre pivot on `cf` (sunk 0.05: the meshes reach 0.1 under their origin, so no face
-- shares the floor's plane), its front (-Z) along cf.LookVector. tint colours the <Name>Tint object; solid turns on the
-- collision the swap tool baked into the main mesh (no collider parts: every part counts against the world budget).
local function prop(ctx: Ctx, name: string, cf: CFrame, parent: Instance, o: { Tint: Color3?, Solid: boolean?, Name: string? }?): Model?
	local m = Util.Asset(ctx, "Props", name)
	if not m then
		return nil
	end
	m:PivotTo(cf * CFrame.new(0, -0.05, 0))
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			if o and o.Tint and d:GetAttribute("Kind") == "tint" then
				d.Color = o.Tint
			end
			if o and o.Solid and d:GetAttribute("Collide") == true then
				d.CanCollide = true
			end
		end
	end
	m.Name = if o and o.Name then o.Name else name
	m.Parent = parent
	return m
end
Hub.Prop = prop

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

-- Day 17 (owner: "Fully go into the roman temple theme for the hub"): the hub's temples speak Gate_1's language
-- (Corridor.luau): white marble, a sky-blue frieze, gold bands, capitals and acroteria. One column: foot = its foot on
-- the step it stands on; heights over it: base -0.1..0.8, shaft 0.7..h - 0.9, gold capital h - 1..h (1 wider than the
-- shaft, so the entablature sits on gold). Base and shaft are solid, the capital is out of reach.
local function column(parent: Instance, foot: CFrame, h: number, d: number)
	Part({ Name = "ColumnBase", Size = Vector3.new(d + 0.8, 0.9, d + 0.8), CFrame = foot * CFrame.new(0, 0.35, 0), Color = C.Marble, Solid = true, Parent = parent })
	Part({ Name = "Column", Shape = Enum.PartType.Cylinder, Size = Vector3.new(h - 1.6, d, d), CFrame = foot * CFrame.new(0, 0.7 + (h - 1.6) / 2, 0) * Util.UPRIGHT, Color = C.Marble, Solid = true, Parent = parent })
	Part({ Name = "Capital", Size = Vector3.new(d + 1, 1, d + 1), CFrame = foot * CFrame.new(0, h - 0.5, 0), Color = C.Gold, Parent = parent })
end

-- A temple roof on its columns, in cf's frame (front = local -Z): architrave, frieze, gold band, cornice and a pediment
-- with a gold acroterion, from y0 (the capitals' top) over a w x d footprint centred on local Z zc. Layer heights scale
-- with s; each layer is sunk 0.1 into the one under it and has its own width and depth, so no two faces share a plane.
-- All decor (out of reach). Returns the pediment's bottom height and the Z of its front face.
local function roof(parent: Instance, cf: CFrame, y0: number, zc: number, w: number, d: number, s: number, pedH: number, frieze: Color3): (number, number)
	local y = y0 - 0.1
	for _, l in {
		{ "Architrave", 1.2, 0, C.Marble }, { "Frieze", 1.4, -0.4, frieze }, { "GoldBand", 0.4, 0.4, C.Gold }, { "Cornice", 0.9, 1.4, C.Marble },
	} :: { { any } } do
		local h = l[2] * s
		Part({ Name = l[1], Size = Vector3.new(w + l[3], h, d + l[3]), CFrame = cf * CFrame.new(0, y + h / 2, zc), Color = l[4], Parent = parent })
		y += h - 0.1
	end
	local half = (w + 1.2) / 2
	for _, sx in { -1, 1 } do -- two wedges whose tall faces meet in the middle, slopes falling to the sides (as Gate_1)
		Util.Wedge({ Name = "Pediment", Size = Vector3.new(d + 1.2, pedH, half), CFrame = cf * CFrame.new(sx * half / 2, y + pedH / 2, zc) * CFrame.Angles(0, -sx * math.pi / 2, 0), Color = C.Marble, Parent = parent })
	end
	local a = 1.4 * s
	Part({ Name = "Acroterion", Size = Vector3.new(a, a, a), CFrame = cf * CFrame.new(0, y + pedH + 0.2, zc) * CFrame.Angles(0, 0, math.rad(45)), Color = C.Gold, Parent = parent })
	return y, zc - (d + 1.2) / 2
end

-- A station shrine: a small open temple whose front (local -Z) faces the court; cf = the foot of its front centre on
-- the floor. Heights over the floor: steps -0.1..0.4 and 0.3..0.8 (walkable), four columns on the upper step (capitals
-- end at 12.8), then the roof (frieze in the station colour) up to about 21. Local X +-12, Z -3.5..12.5: the front
-- columns stand at Z -0.5, the back ones at Z 10 with the back wall (station tint) between them; the front stays open
-- between X +-7.9, so the court sees what stands inside. A gold medallion marks the pediment. Returns the step top.
local function shrine(m: Model, cf: CFrame, frieze: Color3, wall: Color3): number
	Part({ Name = "Step", Size = Vector3.new(24, 0.5, 16), CFrame = cf * CFrame.new(0, 0.15, 4.5), Color = C.Marble, Solid = true, Parent = m })
	Part({ Name = "Step", Size = Vector3.new(22, 0.5, 14.5), CFrame = cf * CFrame.new(0, 0.55, 4.85), Color = C.Marble, Solid = true, Parent = m })
	for _, x in { -9, 9 } do
		for _, z in { -0.5, 10 } do
			column(m, cf * CFrame.new(x, 0.8, z), 12, 2.2)
		end
	end
	Part({ Name = "BackWall", Size = Vector3.new(16, 12.1, 1.2), CFrame = cf * CFrame.new(0, 6.75, 10), Color = wall, Solid = true, Parent = m })
	local pedY, frontZ = roof(m, cf, 12.8, 4.75, 21.8, 13.9, 1, 4, frieze)
	Part({ Name = "Medallion", Size = Vector3.new(1.5, 1.5, 0.4), CFrame = cf * CFrame.new(0, pedY + 1.5, frontZ - 0.15) * CFrame.Angles(0, 0, math.rad(45)), Color = C.Gold, Parent = m })
	return 0.8
end

-- The temple closing the back court (cf = the floor top on its centre line, front = -Z toward the spawn): three steps
-- (tops +0.7 / 1.4 / 2.1, local Z -10 / -8.6 / -7.2 to 7.5 / 7.3 / 7.1, so no two faces share a plane), six columns 16
-- tall on the top step at local Z -4.5, a sky-blue cella wall with a gold door behind them, the roof (frieze, gold band,
-- pediment) and on it two braziers (gold bowls with neon flames, HubAmbience adds the fire) and a laurel wreath round a
-- gold star in the pediment. Steps, columns and the wall are solid, the rest is out of reach.
local function buildTemple(parent: Instance, cf: CFrame)
	local m = Util.Model("Temple", parent)
	for i, st in { { 48, 0.3, -10, 7.5 }, { 45.2, 1.0, -8.6, 7.3 }, { 42.4, 1.7, -7.2, 7.1 } } do
		Part({ Name = "Step" .. i, Size = Vector3.new(st[1], 0.8, st[4] - st[3]), CFrame = cf * CFrame.new(0, st[2], (st[3] + st[4]) / 2), Color = C.Marble, Solid = true, Parent = m })
	end
	for _, x in { -18, -10.8, -3.6, 3.6, 10.8, 18 } do
		column(m, cf * CFrame.new(x, 2.1, -4.5), 16, 2.6)
	end
	Part({ Name = "Cella", Size = Vector3.new(37.2, 16.2, 1.6), CFrame = cf * CFrame.new(0, 10.1, 3.8), Color = C.ArchBlue, Solid = true, Parent = m })
	Part({ Name = "Door", Size = Vector3.new(8, 11, 0.4), CFrame = cf * CFrame.new(0, 7.5, 2.85), Color = C.Gold, Parent = m })
	local pedY, frontZ = roof(m, cf, 18.1, -0.75, 40.8, 11.5, 1.4, 7, C.Frieze)
	for _, sx in { -1, 1 } do -- braziers on the cornice's front corners
		local at = cf * CFrame.new(sx * 20.2, pedY, -6.2)
		Cyl("BrazierBowl", at.Position - Vector3.new(0, 0.1, 0), 1.2, 2.6, C.Gold, m)
		Ball("BrazierFlame", at.Position + Vector3.new(0, 1.7, 0), 1.9, C.Flame, m, Enum.Material.Neon)
	end
	-- the wreath: open at the top like a laurel crown, 0.05 in front of the pediment
	local wreath = cf * CFrame.new(0, pedY + 2.7, frontZ - 0.3)
	Util.Arc(m, wreath, 2.1, 2.1, math.rad(115), math.rad(425), 6, 0.6, 0.5, C.Laurel)
	Part({ Name = "WreathStar", Size = Vector3.new(1.3, 1.3, 0.4), CFrame = wreath * CFrame.Angles(0, 0, math.rad(45)), Color = C.Gold, Parent = m })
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

	-- Floor: Classic Studs, top at hub.TopY. Day 17: warm marble instead of the zone's grass, so the green pens and the
	-- white temples read apart on a phone
	local floor = Part({ Name = "Floor", Size = size, CFrame = CFrame.new(centre), Color = C.Floor, Solid = true, Shadow = false, Parent = model })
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
		under:ScaleTo(under:GetScale() * size.X / 220) -- sculpted for a 220-stud floor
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
	-- slab that overhangs that edge (none does since Day 9).
	local rimFolder = Util.Folder("Rim", model)
	local rimW, out = 2, 0.3
	local ex, ez = hx + out, hz + out
	local rimBottom, rimTop = top - 0.15, top + 1.1
	local rimY, rimH = (rimBottom + rimTop) / 2, rimTop - rimBottom
	local function freeHalf(sign: number): number
		local half = ex - rimW
		for _, p in WC.Plots do
			if sign * (p.Center.Z - centre.Z) + plotHalf.Z > hz then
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
		if prop(ctx, "RimPost", CFrame.new(x, top, z), rimFolder) then
			return -- Day 5: a stud-brick post with a faceted gold cap (one mesh instead of a post and a ball)
		end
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
			if sz * (p.Center.Z - centre.Z) + plotHalf.Z > hz then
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
	for _, dz in { 6, 12 } do
		chevron(model, CFrame.new(pad.X, top + 0.24, z1 + dz), 5, 0.9, 0.22, C.Arrow, nil, nil, 0.05)
	end

	-- Day 17 (owner: "Too many small objects in the hub that you run into"): the runway lamps, trees and their solid trunks,
	-- hedges, planters, benches, flag poles, crates and star statues are gone. What stands on the floor now are a few big
	-- landmarks: the launch pad, the spawn medallion, the two station shrines and the temple at the back.

	-- Day 12 (owner: "Have something covering the starting / main base so that its not just the edge of the world"): the
	-- hub becomes the raised plaza of a big stepped-voxel island (tools/art/hub_surround.py; terraces, hills, cliffs,
	-- waterfalls, trees, islets). One decor model, origin = the floor centre at the floor top; not walkable (EdgeGuard keeps
	-- players on the floor). Its first ring sits 0.5 under the slab's bottom and its land under the launch stays 6 studs
	-- below the flight window. The under-edge clouds would sit inside its land, so they only build without it.
	local surround = Util.Asset(ctx, "Props", "HubSurround")
	if surround then
		surround:PivotTo(CFrame.new(centre.X, top, centre.Z))
		surround.Name = "Surround"
		-- Automatic fidelity picks its level from the distance to each mesh's centre (240+ studs away here), and the
		-- lower levels cut holes into the terraces beside the floor (seen 2026-12-15): keep the full mesh
		for _, d in surround:GetDescendants() do
			if d:IsA("MeshPart") then
				d.RenderFidelity = Enum.RenderFidelity.Precise
			end
		end
		surround.Parent = model
	end
	-- Day 2 P6: sculpted cloud meshes (one fused surface, flat base) replace the ball clusters; 3 balls stay as the fallback
	for i, c in if surround then {} else { { 1.22, -16, 0.2, 22 }, { 1.12, -24, -0.55, 30 }, { 0.58, -20, 1.26, 24 }, { 0.92, -29, 0.92, 30 } } do
		for _, sx in { -1, 1 } do
			local p = Vector3.new(centre.X + sx * c[1] * hx, c[2], centre.Z + c[3] * hz)
			local cl = Util.Asset(ctx, "CorridorProps", if i % 2 == 0 then "LayeredDeck" else "FlatCumulus")
			if cl then
				Util.Fit(cl, c[4])
				cl:PivotTo(CFrame.new(p) * CFrame.Angles(0, sx * (0.4 + 0.9 * i), 0))
				cl.Name = "Cloud"
				for _, d in cl:GetDescendants() do
					if d:IsA("BasePart") then
						d.CastShadow = false
					end
				end
				cl.Parent = model
			else
				Ball("Cloud", p, 9, C.Cloud, model)
				Ball("Cloud", p + Vector3.new(sx * 5, -1, 1), 7, C.Cloud, model)
				Ball("Cloud", p + Vector3.new(sx * -4.5, -1.5, -1), 6.5, C.Cloud, model)
			end
		end
	end

	-- Spawn Medallion Plaza (Day 2 P5): marble discs stepping up 0.04 at a time into gold / blue rings and a gold star
	-- around the spawn (a Roman floor mosaic now), and marble walkways out to the court and the plots. Heights over the
	-- floor top: plaza discs +0.30 .. +0.62 in 0.08 steps (above the runway's +0.22), compass bars +0.47 .. +0.53,
	-- walkways +0.16 (under the plaza discs and the temple step they tuck 0.5 into).
	local plazaR = 15
	for i, d in { { 2 * plazaR, C.Stone }, { 2 * plazaR - 5, C.Gold }, { 2 * plazaR - 6.6, C.ArchBlue }, { 12, C.Stone }, { 9, C.Gold } } do
		local disc = Cyl("Plaza", Vector3.new(spawnPos.X, top - 0.1, spawnPos.Z), 0.32 + 0.08 * i, d[1], d[2], model, true)
		disc.Material = Enum.Material.Marble
	end
	for k = 0, 3 do
		-- tops +0.47 / 0.49 / 0.51 / 0.53: over the blue ring (+0.46), under the centre discs (+0.54), each its own height
		local h, bottom = 0.57 + 0.04 * k, top - 0.1 - 0.02 * k -- bottoms staggered too
		Part({ Name = "PlazaRay", Size = Vector3.new(0.7, h, 2 * plazaR - 8), CFrame = CFrame.new(spawnPos.X, bottom + h / 2, spawnPos.Z) * CFrame.Angles(0, k * math.pi / 4, 0), Color = C.Gold, Parent = model })
	end
	-- Day 17 marble walks (top +0.16; their ends tuck 0.5 under the plaza discs and the temple's first step, the cross walks
	-- meet the frontage walks edge to edge): the spine from the plaza south between the station shrines to the temple, a
	-- cross walk from the plaza to each frontage walk, and a frontage walk along each plot column, 14.5 studs out from the
	-- pen fronts so the training rings and cameras in front of the pens stay off it (WorldConfig.Train).
	local function walk(x0: number, z0: number, x1: number, z1: number, w: number)
		Part({
			-- along X or along Z: the run length is exact (a max() with the width made short runs overlap the spines)
			Name = "Walkway", Size = if math.abs(x1 - x0) > math.abs(z1 - z0) then Vector3.new(math.abs(x1 - x0), 0.3, w) else Vector3.new(w, 0.3, math.abs(z1 - z0)),
			CFrame = CFrame.new((x0 + x1) / 2, top + 0.01, (z0 + z1) / 2), Color = C.Walk, Material = Enum.Material.Marble, Solid = true, Shadow = false, Parent = model,
		})
	end
	local templeZ = centre.Z + hz - 10 -- the temple's centre line; its first step runs from templeZ - 10 to the back rim
	walk(spawnPos.X, spawnPos.Z + plazaR - 0.5, spawnPos.X, templeZ - 9.5, 6)
	local frontX = math.abs(WC.Plots[1].Center.X) - plotHalf.X -- every pen front faces the plaza from this X
	local walkX = frontX - 14.5 - 2.5 -- frontage walk centre (5 wide)
	local zMin, zMax = math.huge, -math.huge
	for _, p in WC.Plots do
		zMin, zMax = math.min(zMin, p.Center.Z - plotHalf.Z), math.max(zMax, p.Center.Z + plotHalf.Z)
	end
	for _, sx in { -1, 1 } do
		walk(sx * (plazaR - 0.5), spawnPos.Z, sx * (walkX - 2.5), spawnPos.Z, 5)
		walk(sx * walkX, zMin, sx * walkX, zMax, 5)
	end
	buildTemple(model, CFrame.new(centre.X, top, templeZ))
	return model
end

-- LaunchPad (Day 2 P5 hero pad): three bevelled tiers with neon trim rings and a gold medallion, floor chevrons
-- pointing -Z, two angled wing pylons framing the launch line (outside the pad and ahead of it, clear of the chase
-- camera), holo chevrons, rails and boost rings rising along the corridor line, and a spark emitter. Parts with the
-- PadGlow attribute and the PadSparks emitter belong to FlightClient: it tints them with the power slider (cyan ->
-- gold -> magenta) and runs the sparks while the player aims. No prompt: FlightClient uses the distance (CONTRACTS 11b).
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
	local b = Vector3.new(pos.X, top, pos.Z)
	local function glow(p: Part): Part
		p:SetAttribute("PadGlow", true)
		return p
	end
	-- heights over the floor top: tier 1 -0.2..0.7 (trim ring 0.1..0.5, 0.4 wider), tier 2 0.52..1.1 (trim 0.75..1.0),
	-- tier 3 0.9..1.4 (trim 1.15..1.3), medallion 1.2..1.5, core 1.3..1.56, chevrons sunk 0.03 into the tier they sit on
	Cyl("Tier1", b - Vector3.new(0, 0.2, 0), 0.9, 2 * r, C.Stone, m, true)
	glow(Cyl("Trim1", b + Vector3.new(0, 0.1, 0), 0.4, 2 * r + 0.8, C.Holo, m, false, Enum.Material.Neon))
	Cyl("Tier2", b + Vector3.new(0, 0.52, 0), 0.58, 2 * r - 8, C.PadRim, m, true)
	glow(Cyl("Trim2", b + Vector3.new(0, 0.75, 0), 0.25, 2 * r - 7.2, C.Holo, m, false, Enum.Material.Neon))
	Cyl("Tier3", b + Vector3.new(0, 0.9, 0), 0.5, 2 * r - 16, C.White, m, true)
	glow(Cyl("Trim3", b + Vector3.new(0, 1.15, 0), 0.15, 2 * r - 15.2, C.Holo, m, false, Enum.Material.Neon))
	Cyl("Medallion", b + Vector3.new(0, 1.2, 0), 0.3, 10, C.PadCentre, m, true)
	glow(Cyl("Core", b + Vector3.new(0, 1.3, 0), 0.26, 5, C.Holo, m, false, Enum.Material.Neon))
	chevron(m, CFrame.new(pos.X, top + 1.47, pos.Z - 6.2), 3.4, 0.7, 0.2, C.Arrow, Enum.Material.Neon, nil, 0.05)
	chevron(m, CFrame.new(pos.X, top + 1.47, pos.Z - 8.2), 3.4, 0.7, 0.2, C.Arrow, Enum.Material.Neon, nil, 0.05)
	chevron(m, CFrame.new(pos.X, top + 1.17, pos.Z - 11.8), 3.4, 0.7, 0.2, C.Arrow, Enum.Material.Neon, nil, 0.05)
	-- wing pylons: gold foot, a white blade and a blue feather leaning out 14 degrees and forward 20 (the climb angle)
	for _, sx in { -1, 1 } do
		local foot = CFrame.new(pos.X + sx * (r + 3.5), top, pos.Z - 6)
		-- Day 5: the PadPylon mesh (a feather blade on a stud foot); its glow strip is a PadGlow part like the old edge
		local py = prop(ctx, "PadPylon", foot * CFrame.Angles(math.rad(-20), 0, -sx * math.rad(14)), m, { Solid = true })
		if py then
			for _, d in py:GetDescendants() do
				if d:IsA("BasePart") and d:GetAttribute("Kind") == "glow" then
					glow(d :: any)
				end
			end
			continue
		end
		Part({ Name = "PylonFoot", Size = Vector3.new(4, 1.6, 4), CFrame = foot * CFrame.new(0, 0.65, 0), Color = C.Gold, Solid = true, Parent = m })
		local lean = foot * CFrame.new(0, 1.3, 0) * CFrame.Angles(math.rad(-20), 0, -sx * math.rad(14))
		Util.Wedge({ Name = "PylonBlade", Size = Vector3.new(1.2, 16, 7), CFrame = lean * CFrame.new(0, 8, 0), Color = C.White, Parent = m })
		Util.Wedge({ Name = "PylonFeather", Size = Vector3.new(1, 11, 5), CFrame = lean * CFrame.new(sx * 1.3, 5.5, 1.2), Color = C.PadRim, Parent = m })
		-- neon strip on the blade's upright back edge (a wedge's slope faces -Z, its upright face +Z)
		glow(Part({ Name = "PylonEdge", Size = Vector3.new(1.4, 15.4, 0.5), CFrame = lean * CFrame.new(0, 8, 3.3), Color = C.Holo, Material = Enum.Material.Neon, Parent = m }))
	end
	for _, s in { -10, -4, 2 } do
		chevron(m, CM.frameAt(s, 0, -3), 6, 0.7, 0.25, C.Holo, Enum.Material.Neon, 0.35, 0.06)
	end
	for _, side in { -1, 1 } do
		Part({ Name = "HoloRail", Size = Vector3.new(0.35, 0.35, 16), CFrame = CM.frameAt(-4, side * 4.6, -3.4), Color = C.Holo, Material = Enum.Material.Neon, Transparency = 0.35, Parent = m })
	end
	-- holo boost rings around the flight line just past the launch torii (Gate_1 at s = 0)
	for i, s in { 9, 19, 29 } do
		local ring = Util.Model("BoostRing", m)
		Util.Arc(ring, CM.frameAt(s, 0, 0) * CFrame.Angles(0, 0, math.rad(11.25 * i)), 6.5, 6.5, 0, 2 * math.pi, 16, 0.45, 0.45, C.Holo, Enum.Material.Neon)
		for _, p in ring:GetChildren() do
			(p :: BasePart).Transparency = 0.3
		end
	end
	-- rising sparks over the pad (off until FlightClient turns them on)
	local emitPart = Part({ Name = "SparkEmitter", Size = Vector3.new(14, 0.2, 14), CFrame = CFrame.new(pos.X, top + 1.7, pos.Z), Color = C.Holo, Transparency = 1, Parent = m })
	local pe = Instance.new("ParticleEmitter")
	pe.Name = "PadSparks"
	local ok, ids = pcall(function()
		return require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UIAssetIds")) :: any
	end)
	pe.Texture = if ok and ids and ids.vfx_spark then ids.vfx_spark else "rbxasset://textures/particles/sparkles_main.dds"
	pe.Color = ColorSequence.new(C.Holo)
	pe.LightEmission = 1
	pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 0) })
	pe.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) })
	pe.Lifetime = NumberRange.new(1.2, 2.2)
	pe.Speed = NumberRange.new(4, 8)
	pe.Acceleration = Vector3.new(0, 3, 0)
	pe.EmissionDirection = Enum.NormalId.Top
	pe.SpreadAngle = Vector2.new(8, 8)
	pe.Rate = 22
	pe.Enabled = false
	pe.Parent = emitPart
	-- Day 15: station names as big as Snipe for Baddies' "Gun Shop" (9 x 2.6 studs read small from the spawn)
	-- Day 16 (owner: copy Snipe's look): bigger again and seen from across the hub (MaxDistance 140, was 65)
	Util.Sign(root, "LAUNCH PAD", "Stand here to fly", 16, 4.6, 7.0, { Station = "LaunchPad" }).MaxDistance = 140
	return m
end

-- Day 2 P5: the Wing Shop stands on its WorldConfig point (the Training Shrine across from it went on Day 15: training
-- moved to the plots); the Root (Prompt, server StationRadius 14) sits inside the visual. Their Sign hangs on an invisible SignAnchor over
-- the visual (WorldBillboards finds the station by the Model name).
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
	Util.Sign(anchor, title, sub, width, height, 1.5, { Station = station }).MaxDistance = 140 -- Day 16: read from across the hub like Snipe's "Gun Shop"
end

-- WingShop. Day 17 (owner: "put the upgraders there aswell as daily rewards so you dont run into it" and "Fully go into
-- the roman temple theme"): a marble shrine (shrine) on the east side of the back court, opening toward the spine walk
-- (local -Z = toward X 0, the frame Flight/HubAmbience and HubServer's TeleportTo assume). It replaces the Day 5
-- HubWingShop boutique mesh. Three display plinths inside (tops 2.3 over the floor at shop-frame X -5.5 / 0 / 5.5, Z 5.5,
-- decor): HubAmbience stands the next three wing tiers on them (attribute Displays). The Root (Prompt, server
-- StationRadius 14) sits at the shrine's open front.
local function buildWingShop(ctx: Ctx): Model
	local hub = ctx.WorldConfig.Hub
	local top: number = hub.TopY
	local pos: Vector3 = hub.WingShop
	local face = if pos.X >= 0 then -1 else 1
	local m = Util.Model("WingShop")
	local root = Util.Anchor("Root", Vector3.new(pos.X, top + 2.5, pos.Z), m)
	m.PrimaryPart = root
	local base = Vector3.new(pos.X, top, pos.Z)
	local cf = CFrame.lookAt(base, base + Vector3.new(face, 0, 0))
	local stepTop = shrine(m, cf, C.Frieze, C.ShopWall)
	for _, x in { -5.5, 0, 5.5 } do
		local h = 2.3 - stepTop + 0.1 -- sunk 0.1 into the step
		Part({ Name = "Display", Size = Vector3.new(2.4, h, 2.4), CFrame = cf * CFrame.new(x, 2.3 - h / 2, 5.5), Color = C.Marble, Parent = m })
	end
	m:SetAttribute("Displays", true)
	Util.Prompt(root, "WingShop", "Shop", "Wing Shop")
	signAbove(m, pos, "WING SHOP", "New wings!", 17, 4.8, top + 20, "WingShop")
	return m
end

-- DailyChest (REF-054). Day 17: it stands inside a pink-friezed marble shrine on the west side of the back court, across
-- from the Wing Shop (same frame rule: local -Z toward X 0), on the shrine's upper step 4.3 in from the open front, its
-- front toward the court. The Root (Prompt) sits at the shrine's front like the Wing Shop's.
local function buildDailyChest(ctx: Ctx): Model
	local hub = ctx.WorldConfig.Hub
	local top: number = hub.TopY
	local pos: Vector3 = hub.DailyChest
	local m = Util.Model("DailyChest")
	local root = Util.Anchor("Root", Vector3.new(pos.X, top + 2.5, pos.Z), m)
	m.PrimaryPart = root
	local foot = Vector3.new(pos.X, top, pos.Z)
	local frame = CFrame.lookAt(foot, foot + Vector3.new(if pos.X >= 0 then -1 else 1, 0, 0))
	local cf = frame * CFrame.new(0, shrine(m, frame, C.ChestFrieze, C.ChestWall), 4.3) -- the chest's foot, front toward the court
	local base = cf.Position
	-- Day 5: the HubChest mesh is the chest on its own two-step dais (lid ajar with a glowing seam, gem lock, coins)
	local asset = if prop(ctx, "HubChest", cf, m, { Solid = true, Name = "Visual" }) then nil else Util.Asset(ctx, "Props", "DailyChest")
	if m:FindFirstChild("Visual") then
		-- measured in Play (tools/hub_probe.py): a player dropped onto the chest stands on its lid, but one walking at it
		-- reached its centre, so the chest's own collision mesh does not stop a walker. Two invisible blocks do: the
		-- dais (a low step, walkable) and the chest body.
		local dais = Cyl("DaisCollide", base - Vector3.new(0, 0.1, 0), 1.05, 9.4, C.White, m, true)
		dais.Transparency = 1
		dais.CastShadow = false
		Part({ Name = "ChestCollide", Size = Vector3.new(6.4, 4.6, 4.4), CFrame = cf * CFrame.new(0, 3.2, 0), Color = C.White, Transparency = 1, Solid = true, Shadow = false, Parent = m })
	elseif asset then
		-- plinth: stand top +0.6, gold trim ring +0.0..+0.25 (0.3 wider)
		Cyl("Stand", base - Vector3.new(0, 0.1, 0), 0.7, 8, C.White, m, true)
		Cyl("StandTrim", base, 0.25, 8.6, C.Gold, m, false)
		Util.Fit(asset, 6)
		asset:PivotTo(cf * CFrame.new(0, 0.55, 0))
		asset.Name = "Visual"
		asset.Parent = m
	else
		Cyl("Stand", base - Vector3.new(0, 0.1, 0), 0.7, 8, C.White, m, true)
		Cyl("StandTrim", base, 0.25, 8.6, C.Gold, m, false)
		-- local Y from the floor top: body 0.45..2.95, lid 2.8..4.2, bands 0.4..4.3, lock 2.35..3.55
		Part({ Name = "Body", Size = Vector3.new(5, 2.5, 3.5), CFrame = cf * CFrame.new(0, 1.7, 0), Color = C.ChestBlue, Solid = true, Parent = m })
		Part({ Name = "Lid", Size = Vector3.new(5.4, 1.4, 3.9), CFrame = cf * CFrame.new(0, 3.5, 0), Color = C.ChestLid, Solid = true, Parent = m })
		for _, sx in { -1, 1 } do
			Part({ Name = "Band", Size = Vector3.new(0.6, 3.9, 4.1), CFrame = cf * CFrame.new(sx * 1.6, 2.35, 0), Color = C.Gold, Parent = m })
		end
		Part({ Name = "Lock", Size = Vector3.new(1, 1.2, 0.4), CFrame = cf * CFrame.new(0, 2.95, -2.15), Color = C.Gold, Parent = m })
	end
	Util.Prompt(root, "DailyChest", "Claim", "Daily Chest")
	signAbove(m, pos, "DAILY CHEST", "Free reward!", 14, 4.0, top + 5, "DailyChest")
	return m
end

-- Two flushes (core, stations), each built outside the DataModel, parented, then one task.wait().
function Hub.Build(ctx: Ctx): (number, number, string)
	Util.Clear(workspace, "HubIsland")
	local model = buildCore(ctx)
	model.Parent = workspace
	task.wait()
	local stations: { Instance } = { buildLaunchPad(ctx), buildWingShop(ctx), buildDailyChest(ctx) }
	for _, s in stations do
		s.Parent = model
	end
	task.wait()
	local parts, meshes = Util.Count(model)
	return parts, meshes, "HubIsland (Persistent)"
end

return Hub
