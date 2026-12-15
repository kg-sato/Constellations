--!strict
-- Hub (S3): workspace.HubIsland (Model, Persistent).
-- Flush 1 (core): Classic Stud Floor, floating-island underside + hanging rocks, rim + posts, invisible EdgeGuard,
-- SpawnLocation, runway + lamps, trees, bushes, clouds under the edges. Flush 2 (stations): LaunchPad (+ holo chevrons
-- rising to CorridorMath.ORIGIN), Shrine, WingShop, DailyChest (S4 meshes from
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

	-- Runway lamps (no lights: neon bulbs only, readable at any graphics quality), 8 studs either side of the centre.
	for _, dz in { 5.5, 13.5 } do
		local lz = z1 + dz
		for _, sx in { -1, 1 } do
			-- Day 5: a lantern post (LampPost + its Neon LampPostGlow) when the prop is installed
			if not prop(ctx, "LampPost", CFrame.new(pad.X + sx * 8, top, lz), model) then
				Cyl("LampPost", Vector3.new(pad.X + sx * 8, top - 0.1, lz), 4.6, 0.7, C.White, model)
				Ball("Lamp", Vector3.new(pad.X + sx * 8, top + 4.9, lz), 1.6, C.Lamp, model, Enum.Material.Neon)
			end
		end
	end

	-- Trees (trunks solid), bushes and clouds under the island edges. Day 2 P5: every one is a mirrored pair across
	-- X = 0 with the same scale and colour; yaws and side offsets mirror too (sx).
	local function tree(x: number, z: number, s: number, pink: boolean, yaw: number)
		local base = Vector3.new(x, top - 0.1, z)
		-- owner 2026-12-07 (pixel style): voxel trees; the trunk stays as an invisible solid collider
		local v = Util.Asset(ctx, "Props", if pink then "VoxTreePink" else "VoxTree")
		local trunk = Cyl("Trunk", base, 5 * s, 1.4 * s, C.Trunk, model, true)
		if v then
			trunk.Transparency = 1
			local _, ext = v:GetBoundingBox()
			v:ScaleTo(9.5 * s / ext.Y)
			v:PivotTo(CFrame.new(base) * CFrame.Angles(0, yaw, 0))
			v.Name = "Tree"
			v.Parent = model
			return
		end
		local side = if x < 0 then -1 else 1
		Ball("Leaves", base + Vector3.new(0, 5.6 * s, 0), 6 * s, C.Leaf, model)
		Ball("Leaves", base + Vector3.new(side * 1.3 * s, 7.6 * s, 0.7 * s), 4 * s, C.Leaf2, model)
	end
	-- Day 9: behind the fences and on the launch edge, clear of the plots, the lane and Gate_1's pillars (+-74, -101)
	for i, t in {
		{ 94, -58, 1.05, false }, { 94, -12, 1.15, true }, { 46, 75, 1.35, false },
		{ 92, 75, 1.22, true }, { 54, -94, 1.15, true }, { 92, -94, 1.2, false },
	} :: { { any } } do
		for _, sx in { -1, 1 } do
			tree(sx * t[1], t[2], t[3], t[4], sx * i * 1.3)
		end
	end
	for _, b in { { 12, 76 }, { 69, 68 }, { 94, -35 } } do
		for _, sx in { -1, 1 } do
			local bp = Vector3.new(sx * b[1], top, b[2])
			-- Day 5: a trimmed stud hedge with flowers; the two offset cubes stay as the fallback
			if not prop(ctx, "Hedge", CFrame.new(bp) * CFrame.Angles(0, sx * 0.3, 0), model, { Solid = true }) then
				-- blocky bushes (pixel style): two offset cubes, heights 0.07 apart so no faces share a plane
				Part({ Name = "Bush", Size = Vector3.new(3.6, 3.03, 3.6), CFrame = CFrame.new(bp + Vector3.new(0, 1.4, 0)) * CFrame.Angles(0, sx * 0.3, 0), Color = C.Leaf, Parent = model })
				Part({ Name = "Bush", Size = Vector3.new(2.4, 2.1, 2.4), CFrame = CFrame.new(bp + Vector3.new(sx * 1.9, 0.9, 0.9)) * CFrame.Angles(0, sx * 0.75, 0), Color = C.Leaf2, Parent = model })
			end
		end
	end
	-- Day 5 lobby dressing (mirrored pairs across X = 0, clear of the walkways): planters at the plaza's corners, benches
	-- beside the Daily Chest, pennants at the pad approach and behind the plaza, crates either side of the chest and two
	-- star statues facing the spawn before the pad.
	local chestAt: Vector3 = hub.DailyChest
	local FLAGS = { RGB(255, 120, 205), RGB(80, 215, 255), RGB(255, 205, 70) }
	for _, sx in { -1, 1 } do
		for _, dz in { -10, 10 } do
			prop(ctx, "Planter", CFrame.new(sx * 18.5, top, spawnPos.Z + dz), model, { Solid = true })
		end
		local turn = CFrame.Angles(0, math.pi, 0)
		prop(ctx, "Bench", CFrame.new(sx * 10, top, chestAt.Z - 9), model, { Solid = true }) -- faces the plaza (-Z)
		prop(ctx, "FlagPole", CFrame.new(pad.X + sx * (padR + 8), top, pad.Z + 14) * (if sx < 0 then turn else CFrame.identity), model, { Tint = FLAGS[if sx < 0 then 1 else 2] })
		prop(ctx, "FlagPole", CFrame.new(sx * 20, top, spawnPos.Z + 18) * (if sx < 0 then turn else CFrame.identity), model, { Tint = FLAGS[3] })
		prop(ctx, "Crates", CFrame.new(chestAt.X + sx * 10.5, top, chestAt.Z + 3) * CFrame.Angles(0, sx * 0.5, 0), model, { Solid = true })
		prop(ctx, "StarStatue", CFrame.new(pad.X + sx * 14.5, top, pad.Z + padR + 11) * turn, model, { Solid = true }) -- front toward the spawn (+Z)
	end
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
	-- around the spawn, a smaller medallion under the Daily Chest, and stone walkways out to the stations and plots.
	-- Heights over the floor top: plaza discs +0.30 .. +0.62 in 0.08 steps (above the runway's +0.22), compass bars +0.47 .. +0.53, chest
	-- medallion +0.14 (under the chest trim), walkways +0.16 (under the runway, plaza, station platforms and plot slabs
	-- they tuck 0.5 into; the frontage walks meet the lane edge to edge).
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
	local chest: Vector3 = hub.DailyChest
	local chestDisc = Cyl("ChestMedallion", Vector3.new(chest.X, top - 0.1, chest.Z), 0.24, 14, C.Stone, model, true)
	chestDisc.Material = Enum.Material.Marble
	local WALK = RGB(214, 220, 236)
	local function walk(x0: number, z0: number, x1: number, z1: number, w: number)
		Part({
			-- along X or along Z: the run length is exact (a max() with the width made short runs overlap the spines)
			Name = "Walkway", Size = if math.abs(x1 - x0) > math.abs(z1 - z0) then Vector3.new(math.abs(x1 - x0), 0.3, w) else Vector3.new(w, 0.3, math.abs(z1 - z0)),
			CFrame = CFrame.new((x0 + x1) / 2, top + 0.01, (z0 + z1) / 2), Color = WALK, Solid = true, Shadow = false, Parent = model,
		})
	end
	walk(chest.X, spawnPos.Z + plazaR - 0.5, chest.X, chest.Z - 6.5, 5) -- plaza -> chest medallion
	-- Day 9: a frontage walk along the open side of the west and east plots, ending at the south lane before plots 5-8
	local p1, p5 = WC.Plots[1].Center, WC.Plots[5].Center
	local frontX = math.abs(p1.X) - plotHalf.X - 3
	local laneZ = p5.Z - plotHalf.Z - 3
	local laneEnd = math.abs(WC.Plots[8].Center.X) + plotHalf.X + 1
	for _, sx in { -1, 1 } do
		local station: Vector3 = if sx < 0 then hub.Shrine else hub.WingShop
		walk(sx * (plazaR - 0.5), station.Z, sx * (math.abs(station.X) - 4), station.Z, 5) -- plaza -> station front
		walk(sx * frontX, p1.Z - plotHalf.Z, sx * frontX, laneZ - 2.5, 5)
	end
	walk(-laneEnd, laneZ, laneEnd, laneZ, 5)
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
	Util.Sign(root, "LAUNCH PAD", "Stand here to fly", 9, 2.6, 6, { Station = "LaunchPad" })
	return m
end

-- Day 2 P5: Shrine and Wing Shop stand on their mirrored WorldConfig points (the egg stands are gone, so no shift);
-- the Root (Prompt, server StationRadius 14) sits inside the visual. Their Sign hangs on an invisible SignAnchor over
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
	Util.Sign(anchor, title, sub, width, height, 1.5, { Station = station })
end

-- Training Shrine (Day 2 P5: REF-029 grown to the Wing Shop's weight): a sky-temple pavilion on the shop arch's
-- 26 x 13 platform - four marble pillars with gold bases and capitals, a stepped teal / white / gold roof, a glass
-- crystal spire with a neon core up to the arch's height, and two gold rings counter-spinning around the spire
-- (client side, CorridorVFXClient SpinBlade). The opening faces the runway.
local function buildShrine(ctx: Ctx): Model
	local hub = ctx.WorldConfig.Hub
	local top: number = hub.TopY
	local pos: Vector3 = hub.Shrine
	local m = Util.Model("Shrine")
	local root = Util.Anchor("Root", Vector3.new(pos.X, top + 2.5, pos.Z), m)
	m.PrimaryPart = root
	local base = Vector3.new(pos.X, top, pos.Z)
	local face = if pos.X < 0 then 1 else -1
	local cf = CFrame.lookAt(base, base + Vector3.new(face, 0, 0)) -- local X = width, -Z = toward the runway
	-- Day 5: the HubShrine mesh is the whole pavilion (stud platform and step, four fluted pillars, the tiered roof with
	-- a flat socket at 17.2, the training dais with its rune ring, tablets, braziers and banners). The crystal spire and
	-- the spinning rings below stay parts: the client spins the rings. The primitives are the fallback.
	if not prop(ctx, "HubShrine", cf, m, { Solid = true, Name = "Visual" }) then
		-- local Y from the floor top: platform -0.12..0.48, step -0.1..0.3, neon pad 0.4..0.62, bases 0.35..1.95,
		-- pillars 0.4..14.4, capitals 13.6..14.8, trim 14.7..15.1, roof 14.6..15.8 / 15.6..16.6 / 16.5..17.3, spire 17.2..23.2,
		-- tip to ~25.4; rings at 19.6 and 22.2
		Part({ Name = "Platform", Size = Vector3.new(26, 0.6, 13), CFrame = cf * CFrame.new(0, 0.18, 3), Color = C.White, Solid = true, Shadow = false, Parent = m })
		Part({ Name = "Step", Size = Vector3.new(12, 0.4, 2.4), CFrame = cf * CFrame.new(0, 0.1, -4.5), Color = C.Gold, Solid = true, Shadow = false, Parent = m })
		local padCF = cf * CFrame.new(0, 0, 3.5)
		Cyl("Pad", padCF.Position + Vector3.new(0, 0.4, 0), 0.22, 7, C.ShrineTeal, m, false, Enum.Material.Neon)
		for k = 0, 3 do
			local a = math.rad(45 + 90 * k)
			Ball("Orb", padCF.Position + Vector3.new(4.6 * math.cos(a), 1.3, 4.6 * math.sin(a)), 1.2, C.Gold, m)
		end
		for _, sx in { -1, 1 } do
			for _, z in { 0, 7 } do
				Part({ Name = "PillarBase", Size = Vector3.new(3.8, 1.6, 3.8), CFrame = cf * CFrame.new(sx * 9.5, 1.15, z), Color = C.Gold, Solid = true, Parent = m })
				Part({ Name = "Pillar", Size = Vector3.new(3, 14, 3.2), CFrame = cf * CFrame.new(sx * 9.5, 7.4, z), Color = C.Stone, Solid = true, Parent = m })
				Part({ Name = "Capital", Size = Vector3.new(3.8, 1.2, 3.8), CFrame = cf * CFrame.new(sx * 9.5, 14.2, z), Color = C.Gold, Parent = m })
			end
		end
		Part({ Name = "RoofTrim", Size = Vector3.new(24.6, 0.4, 12.6), CFrame = cf * CFrame.new(0, 14.9, 3.5), Color = C.Gold, Parent = m })
		Part({ Name = "Roof", Size = Vector3.new(24, 1.2, 12), CFrame = cf * CFrame.new(0, 15.2, 3.5), Color = C.ShrineTeal, Parent = m })
		Part({ Name = "Roof", Size = Vector3.new(18, 1, 9), CFrame = cf * CFrame.new(0, 16.1, 3.5), Color = C.White, Parent = m })
		Part({ Name = "Roof", Size = Vector3.new(11, 0.8, 6), CFrame = cf * CFrame.new(0, 16.9, 3.5), Color = C.Gold, Parent = m })
	end
	local spire = cf * CFrame.new(0, 20.2, 3.5) * CFrame.Angles(0, math.rad(45), 0)
	Part({ Name = "Spire", Size = Vector3.new(2.4, 6, 2.4), CFrame = spire, Color = C.Holo, Material = Enum.Material.Glass, Transparency = 0.15, Parent = m })
	Part({ Name = "SpireCore", Size = Vector3.new(1.2, 5.4, 1.2), CFrame = spire, Color = C.Holo, Material = Enum.Material.Neon, Parent = m })
	Part({ Name = "SpireTip", Size = Vector3.new(1.7, 1.7, 1.7), CFrame = cf * CFrame.new(0, 24, 3.5) * CFrame.Angles(math.rad(45), 0, math.rad(35.26)), Color = C.Holo, Material = Enum.Material.Neon, Parent = m })
	local flat = CFrame.Angles(math.pi / 2, 0, 0) -- rings lie flat (frame X/Y plane -> world X/Z)
	for i, spec in { { 19.6, 3.8, 1 }, { 22.2, 2.9, -1 } } do
		local ring = Util.Model("SpinRing" .. i, m)
		local c = (cf * CFrame.new(0, spec[1], 3.5)).Position
		Util.Arc(ring, CFrame.new(c) * flat, spec[2], spec[2], 0, 2 * math.pi, 12, 0.5, 0.4, C.Gold)
		local blades: { BasePart } = {}
		for _, p in ring:GetChildren() do
			table.insert(blades, p :: BasePart)
		end
		Util.SpinBlades(blades, c, Vector3.new(0, spec[3], 0))
	end
	Util.Prompt(root, "Shrine", "Train", "Training Shrine")
	signAbove(m, pos, "TRAINING SHRINE", "TRAIN +1/s", 9, 2.6, top + 11, "Shrine")
	return m
end

-- WingShop (REF-030): light-blue arch with gold bases, capitals, inner trim and keystone on a white platform, three
-- display stands with sample wings behind it; the opening faces the runway.
local function buildWingShop(ctx: Ctx): Model
	local hub = ctx.WorldConfig.Hub
	local top: number = hub.TopY
	local pos: Vector3 = hub.WingShop
	local face = if pos.X >= 0 then -1 else 1
	local m = Util.Model("WingShop")
	local root = Util.Anchor("Root", Vector3.new(pos.X, top + 2.5, pos.Z), m)
	m.PrimaryPart = root
	local base = Vector3.new(pos.X, top, pos.Z)
	local cf = CFrame.lookAt(base, base + Vector3.new(face, 0, 0)) -- local X = arch width, -Z = toward the runway
	-- Day 5: the HubWingShop mesh is the whole boutique (arch with a winged crest, awning, shelves, three display
	-- plinths, lanterns, bunting, crates); the client stands real wing tiers over the plinths (Flight/HubAmbience)
	local asset = if prop(ctx, "HubWingShop", cf, m, { Solid = true, Name = "Visual" }) then nil else Util.Asset(ctx, "Props", "WingShopArch")
	if m:FindFirstChild("Visual") then
		m:SetAttribute("Displays", true)
	elseif asset then
		Util.FitWidth(asset, 18, 32, 24)
		-- the S4 arch mesh opens along its local -X: turn it so the opening faces the runway like the shrine's
		asset:PivotTo(cf * CFrame.Angles(0, -math.pi / 2, 0))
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
	signAbove(m, pos, "WING SHOP", "New wings!", 10, 2.8, top + 20, "WingShop")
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
	signAbove(m, pos, "DAILY CHEST", "Free reward!", 9, 2.6, top + 5, "DailyChest")
	return m
end

-- Two flushes (core, stations), each built outside the DataModel, parented, then one task.wait().
function Hub.Build(ctx: Ctx): (number, number, string)
	Util.Clear(workspace, "HubIsland")
	local model = buildCore(ctx)
	model.Parent = workspace
	task.wait()
	local stations: { Instance } = { buildLaunchPad(ctx), buildShrine(ctx), buildWingShop(ctx), buildDailyChest(ctx) }
	for _, s in stations do
		s.Parent = model
	end
	task.wait()
	local parts, meshes = Util.Count(model)
	return parts, meshes, "HubIsland (Persistent)"
end

return Hub
