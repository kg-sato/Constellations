--!strict
-- Hub (S3): workspace.HubIsland (Model, Persistent).
-- Flush 1 (core): Classic Stud Floor, floating-island underside + hanging rocks, rim + posts, invisible EdgeGuard,
-- SpawnLocation, runway, clouds under the edges. Flush 2 (stations):
-- LaunchPad (+ arrows and hoops of cloud rising to CorridorMath.ORIGIN), WingShop and DailyChest, all three sculpted props from
-- ReplicatedStorage.Assets.Props. Every layout coordinate comes from WorldConfig.Hub and WorldConfig.Plots.
-- Day 17 (owner: "Fully go into the roman temple theme for the hub if you already decided for the front"): Gate_1 at the
-- launch edge is a Roman temple front (Corridor.luau), so the whole hub follows it: a warm marble floor, marble walks,
-- the station shrines facing each other across the back court and a temple closing the court, all in Gate_1's white
-- marble, sky-blue frieze and gold, with braziers and a laurel wreath on the temple.
-- Day 19 (owner: "remake the original island layout so it matches more with throw food for animals, where there isnt
-- anything blocking you from instantly playing the game and the shop and wing are accessible in 3 seconds near the
-- playing section"; References/H_Lobby_UI_Lock/LOCK_GUIDE.md section 2; docs/HUB_SPATIAL_BLUEPRINT.md): the floor is
-- toned stud grass again (the white marble floor washed out in the sun), marble is for the paths only, and the two
-- stations left the back court for open striped-awning pavilions beside the runway, each under a big two-sided sign
-- board. The temple stays as the back court's landmark on a terrace flush with the rim and the frontage walks. Run
-- python tools/hub_layout_check.py after any change to the layout here.
-- Day 19, second pass (owner on the review canvas: "Make the layout so the pens are all facing the launch pad and the
-- shop and gift are on the side of the launch facing them"): the hub is a theatre round the launch pad. The pens stand
-- on a half ring south of it, each facing it (WorldConfig.PenRing), a marble spoke runs from the pad to every gate, the
-- two stations stand east and west of the pad turned toward the pens, and the floor grew to hold the ring. The temple
-- and its back court are gone: the island's hills close the ring from behind (tools/art/hub_surround.py).
-- Day 20 (owner: remove the middle circle and the spokes to the plots): the spawn medallion, the runway's arrows, the
-- spokes to the pens and the walks to the stations are gone; the runway from the spawn to the pad stays.
-- 2026-12-25 (owner: "make it so that the areas around the cutscenes / detail of the map and quality checking of them is
-- much higher"): small groups of plants on the lawn, a balustrade over the rim behind the pad and stepped feet for Gate_1's
-- columns (tools/art/hub_ground.py; its stone paths are not placed: the owner took the paths away on Day 20).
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
	Runway = RGB(240, 236, 226),
	Arrow = RGB(70, 200, 255),
	PadRim = RGB(60, 140, 255),
	PadDisc = RGB(255, 125, 205),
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
	-- Day 19: toned stud grass and warm stone paths (nothing on the ground is near white: at Brightness 2.6 a white
	-- floor passes the bloom threshold and washes out), the pad's own stone, and each station's awning and board colours
	-- (the boards are dark so the client's pale title gradients read on them)
	Floor = RGB(88, 156, 62), -- renders about (112, 196, 92) in the hub's light: a warm mid green, measured on captures
	Walk = RGB(226, 218, 200),
	PadStone = RGB(206, 208, 220),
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

-- Day 19 (second pass): the footprint every station's stand keeps to, in its WorldConfig.StationCFrame frame (the layout
-- checker reads this line): 11 to each side of the station point, 1.5 in front of it, 9.5 behind
type Foot = { HalfW: number, Front: number, Back: number, SignY: number?, SignW: number? }
local STAND: Foot = { HalfW = 11, Front = -1.5, Back = 9.5 }
-- Day 23: the Sky Tree's own footprint (it stands flush beside the Wing Shop, WorldConfig.Hub.SkyTree; the checker reads it)
local TREE: Foot = { HalfW = 9, Front = -1.5, Back = 9, SignY = 16 } -- its crown tops out at 13.8: the name floats over it
-- the Daily Gift is 19 wide: with the common 22 it does not fit between the sleigh and Gate_1's column (2026-12-24)
local GIFT: Foot = { HalfW = 9.5, Front = -1.5, Back = 9.5 }
-- Frostfall's sleigh, 14.7 beside the Daily Gift: a narrower name that hangs higher, or the two run into each other from the spawn and
-- (one behind the other there) from pens 5 and 7
local FROST: Foot = { HalfW = 5, Front = -1.5, Back = 6, SignY = 19, SignW = 11.5 }
-- the airship's pier: its gangway and the ship are beyond the balustrade, over the open air
local PIER: Foot = { HalfW = 7, Front = -1.5, Back = 5.5 }

-- The plants on the lawn (2026-12-25, tools/art/hub_ground.py HubGround<kind>; its `check` and its pictures read this table): kind, degrees
-- from due south of the pad (east is positive), studs from the pad's middle, turned, size. In groups with calm lawn between them: at the
-- pens' corner posts, beside the ways to the gates, inside the ring road, beside the stands, along the balustrade. None of them collides or
-- stands in the launch lane, in a pen's walk or on a training spot, and Performance Mode draws the folder GroundPlants only from near.
local GREENS: { { any } } = {
	{ "Bush", -96.8, 82.8, 83, 0.95 },
	{ "Bush", -72.6, 82.8, 107, 1.05 },
	{ "Bush", -48.4, 82.8, 132, 0.9 },
	{ "Bush", -24.2, 82.8, 156, 1.05 },
	{ "Bush", 0, 82.8, 180, 1 },
	{ "Bush", 24.2, 82.8, 204, 0.9 },
	{ "Bush", 48.4, 82.8, 228, 1.05 },
	{ "Bush", 72.6, 82.8, 253, 0.95 },
	{ "Bush", 96.8, 82.8, 277, 1 },
	{ "Tuft", -77.4, 73, 40, 1.1 },
	{ "Tuft", -53.2, 72.6, 200, 0.95 },
	{ "Tuft", -29, 73.2, 310, 1.15 },
	{ "Tuft", 19.4, 73, 120, 1.05 },
	{ "Tuft", 43.6, 72.6, 20, 1.15 },
	{ "Tuft", 67.8, 73.2, 250, 0.95 },
	{ "Tuft", -24.2, 58.6, 75, 1.1 },
	{ "Tuft", 24.2, 58.6, 285, 1 },
	{ "Tuft", -72.6, 58.4, 160, 1 },
	{ "Tuft", 72.6, 58.4, 30, 1.1 },
	{ "Tuft", 113, 30.6, 95, 1.1 },
	{ "Tuft", -115.3, 30.4, 215, 1.1 },
	{ "Bush", 137, 42.4, 0, 1.05 },
	{ "Bush", -137, 42.4, 0, 1 },
	{ "Tuft", 122, 58.6, 60, 1 },
	{ "Bush", -100.7, 66.2, 80, 1 },
	{ "Bush", 109, 95.4, 0, 1 },
	{ "Bush", -109, 95.4, 0, 1.05 },
	{ "Tuft", 104.8, 117.5, 140, 1.1 },
	{ "Tuft", -104.8, 117.5, 10, 1 },
}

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

	-- Floor: Classic Studs, top at hub.TopY. Day 19: toned stud grass (LOCK_GUIDE section 2), darker than the pens'
	-- lime slabs, so pens, marble paths and stations all read apart; Day 17's pale marble floor washed out to white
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
		under:ScaleTo(under:GetScale() * math.min(size.X, size.Z) / 220) -- sculpted for a square 220-stud floor: it follows the floor's short side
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

	-- Rim: light trim on the floor edges. Outer faces overhang the floor edge by 0.3 (never in the floor's side planes).
	-- Day 19 (second pass): the island's hills cover the floor's two south corners behind the pen ring
	-- (tools/art/hub_surround.py: land from `seal` studs off the pad), so the rim runs along the north edge, down the
	-- west and east edges to 3 studs inside those hills and along the middle of the south edge behind the two back pens.
	local rimFolder = Util.Folder("Rim", model)
	local rimW, out = 2, 0.3
	local ex, ez = hx + out, hz + out
	local rimBottom, rimTop = top - 0.15, top + 1.1
	local rimY, rimH = (rimBottom + rimTop) / 2, rimTop - rimBottom
	local padPos: Vector3 = hub.LaunchPad
	local seal: number = WC.PenRing.Radius + plotHalf.X + 6
	local northZ = centre.Z - ez
	local sideEnd = padPos.Z + math.sqrt(seal ^ 2 - hx ^ 2) + 3 -- where the hills meet the west and east edges
	local southHalf = math.sqrt(seal ^ 2 - (centre.Z + hz - padPos.Z) ^ 2) + 3 -- and the south edge
	for _, sx in { -1, 1 } do
		Part({ Name = "Rim", Size = Vector3.new(rimW, rimH, sideEnd - northZ), CFrame = CFrame.new(centre.X + sx * (ex - rimW / 2), rimY, (northZ + sideEnd) / 2), Color = C.Rim, Solid = true, Parent = rimFolder })
	end
	-- the north rim fits between the side rims (edge contact only); the south one stands alone
	Part({ Name = "Rim", Size = Vector3.new(2 * (ex - rimW), rimH, rimW), CFrame = CFrame.new(centre.X, rimY, northZ + rimW / 2), Color = C.Rim, Solid = true, Parent = rimFolder })
	Part({ Name = "Rim", Size = Vector3.new(2 * southHalf, rimH, rimW), CFrame = CFrame.new(centre.X, rimY, centre.Z + ez - rimW / 2), Color = C.Rim, Solid = true, Parent = rimFolder })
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
		post(centre.X + sx * px, centre.Z - pz, true)
		post(centre.X + sx * px, northZ + 10, false) -- from 20 on the wall behind the pens (PenBack, below) stands on these sides
	end
	for _, f in { -0.67, -0.33, 0.33, 0.67 } do
		post(centre.X + f * hx, centre.Z - pz, false)
	end

	-- 2026-12-25: a low balustrade over the rim behind the pad, in the style of the arcade behind the pens, with a pier round
	-- every post. Its top is 3.5 over the floor and the flight crosses the edge about 17 over it. One could stand on it and
	-- jump over the launch side's low guard, so the guards below reach forward to the rim's
	-- inner face where it stands (no further: the stands keep their 10 studs of free ground behind them).
	local railed = false
	for _, sx in { -1, 1 } do
		local from = 0
		for _, f in { 0.33 * hx, 0.67 * hx, px } do
			railed = prop(ctx, "HubGroundRail", CFrame.new(centre.X + sx * (from + f) / 2, top, centre.Z - pz), rimFolder) ~= nil
			prop(ctx, "HubGroundPier", CFrame.new(centre.X + sx * f, top, centre.Z - pz), rimFolder)
			from = f
		end
		prop(ctx, "HubGroundPier", CFrame.new(centre.X + sx * px, top, northZ + 10), rimFolder)
		for _, z in { 5.5, 14.5 } do
			prop(ctx, "HubGroundRailEnd", CFrame.new(centre.X + sx * px, top, northZ + z) * CFrame.Angles(0, math.rad(90), 0), rimFolder)
		end
	end
	prop(ctx, "HubGroundPier", CFrame.new(centre.X, top, centre.Z - pz), rimFolder)

	-- EdgeGuard: invisible walls so players cannot walk or jump off the island (jump apex ~7.2 studs). The -Z side,
	-- which flights leave over, is only 8 tall so a launch that dips early never clips it (corridor line crosses it about
	-- 17 studs up).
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
	for _, sx in { -1, 1 } do
		wall(centre.X + sx * gx, centre.Z - gz - 0.5, centre.X + sx * gx, centre.Z + gz + 0.5, GUARD_H)
	end
	wall(centre.X - gx - 0.5, centre.Z - gz - (if railed then 0.5 else 0), centre.X + gx + 0.5, if railed then northZ + rimW else centre.Z - gz, GUARD_H_LAUNCH)
	for _, sx in if railed then { -1, 1 } else {} do
		wall(centre.X + sx * gx, northZ, centre.X + sx * (px - rimW / 2), northZ + 19, GUARD_H)
	end
	wall(centre.X - gx - 0.5, centre.Z + gz, centre.X + gx + 0.5, centre.Z + gz, GUARD_H)
	-- Day 19 (second pass): the ground behind the pen ring belongs to the island's hills, which do not collide. A guard
	-- runs round the back of the ring, along every pen's back edge and across the wedge between each pair of neighbours,
	-- and from the two end pens' outer corners to the side edges (those corners stand 0.3 inside the side rims), so a
	-- player who jumps a pen's fence (4 studs tall) or walks the rim's top never gets in there.
	local last: Vector3? = nil
	for _, i in { 7, 5, 3, 1, 2, 4, 6, 8 } do -- west to east round the ring; a pen's local -X corner comes first
		local pcf: CFrame = WC.PlotCFrame(i)
		for _, u in { -plotHalf.X, plotHalf.X } do
			local corner: Vector3 = pcf * Vector3.new(u, top + GUARD_H / 2, plotHalf.Z)
			if last then
				Part({ Name = "Guard", Size = Vector3.new(1, GUARD_H, (corner - last).Magnitude + 1), CFrame = CFrame.lookAt((corner + last) / 2, corner), Color = C.White, Transparency = 1, Solid = true, Shadow = false, Parent = guard })
			else
				wall(centre.X - gx, corner.Z, corner.X + 1, corner.Z, GUARD_H)
			end
			last = corner
		end
	end
	if last then
		wall(last.X - 1, last.Z, centre.X + gx, last.Z, GUARD_H)
	end

	-- Owner, 2026-12-24 ("the gaps because its a half circle kind of looks unpolished"): a garden in the wedge between each two pens,
	-- from where their front corners meet outward, half a one outside of each end pen, and behind every pen its piece of a low wall
	-- with arches (tools/art/hub_pens.py). None of it collides; a guard on either side of a garden keeps players out of the leaves:
	-- along the pen there or, outside of the end pens, round the garden's own low wall
	local pitch, tip = WC.PenRing.Pitch, math.sqrt((WC.PenRing.Radius - plotHalf.X) ^ 2 + plotHalf.X ^ 2)
	for k = -4, 4 do
		local at = CFrame.new(padPos) * CFrame.Angles(0, math.rad(k * pitch), 0) * CFrame.new(0, 0, tip)
		if prop(ctx, if k == -4 then "PenGardenL" elseif k == 4 then "PenGardenR" else "PenGarden", at, model) then
			for _, s in { -1, 1 } do
				local pen = math.abs(k + s / 2) < 4 -- does a pen stand on this side
				Part({
					Name = "Guard", Size = Vector3.new(if pen then 1 else 2, GUARD_H, 38),
					CFrame = at * CFrame.Angles(0, if pen then s * math.rad(pitch / 2) else 0, 0) * CFrame.new(0, GUARD_H / 2, 19.5),
					Color = C.White, Transparency = 1, Solid = true, Shadow = false, Parent = guard,
				})
			end
			Part({ -- the stone post at its tip
				Name = "Guard", Size = Vector3.new(2.4, GUARD_H, 2.4), CFrame = at * CFrame.new(0, GUARD_H / 2, -1.3),
				Color = C.White, Transparency = 1, Solid = true, Shadow = false, Parent = guard,
			})
		end
	end
	for i in WC.Plots do
		prop(ctx, "PenBack", WC.PlotCFrame(i) * CFrame.new(0, top + 0.02 * (i % 3), plotHalf.Z), model) -- (0.02: their corners meet, and lay in one plane)
	end

	local plants = Util.Folder("GroundPlants", model)
	for _, sx in { -1, 1 } do -- the stepped feet of Gate_1's columns (Corridor.luau GATE1_EDGE_INSET); planted toward the plaza, on the east away from the Sky Tree
		prop(ctx, "HubGroundFoot", CFrame.new(centre.X + sx * 74, top, centre.Z - hz + 9) * CFrame.Angles(0, if sx > 0 then math.rad(90) else 0, 0), model)
	end
	for _, g in GREENS do
		local at = (CFrame.new(padPos) * CFrame.Angles(0, math.rad(g[2]), 0) * CFrame.new(0, 0, g[3])).Position
		local m = prop(ctx, "HubGround" .. g[1], CFrame.new(at) * CFrame.Angles(0, math.rad(g[4]), 0), plants)
		if m then
			m:ScaleTo(m:GetScale() * g[5])
			for _, d in m:GetDescendants() do
				if d:IsA("BasePart") then
					d.CastShadow = false
				end
			end
		end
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

	-- Day 20 (owner on the canvas: "Remove the small grey path to the launch"): no runway; the floor runs on to the pad.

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
		local trees = Util.Asset(ctx, "Props", "HubSurroundTrees") -- 105 copies of five trees
		if trees then
			trees:PivotTo(CFrame.new(centre.X, top, centre.Z))
			trees.Parent = model
		end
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

	return model
end

-- LaunchPad: the sculpted pad (see below), a ribbon of arrows and hoops of cloud rising along the corridor line, and the
-- place of a lamp. Parts with the PadGlow attribute belong to FlightClient: it tints them with the power slider (cyan ->
-- gold -> magenta). No prompt: FlightClient uses the distance (CONTRACTS 11b).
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
	local function glow(p: BasePart)
		p:SetAttribute("PadGlow", true)
	end
	-- Day 19 (owner on the review canvas: "Make the model for this better"): the pad is one sculpted prop
	-- (tools/art/hub_pad.py -> Props.HubLaunchPad): a stud-brick dais with a compass deck, an approach tongue and two
	-- feather wings on the launch side. Its front (-Z) is the approach side, so it faces the spawn. Three invisible discs
	-- carry the players on its three walkable levels (tops +0.7 / 1.1 / 1.4 over the floor, the sculpt's own numbers).
	-- Its two glow objects are PadGlow parts: the core gem stays neon, the light dashes and the wings' edge strips are
	-- plain plastic, so they take the power colour without feeding the bloom (LOCK_GUIDE section 2).
	local sculpt = prop(ctx, "HubLaunchPad", CFrame.lookAt(b, b + Vector3.zAxis), m, { Name = "Visual" })
	for _, t in { { "Tier1", -0.2, 0.9, 2 * r }, { "Tier2", 0.52, 0.58, 2 * r - 8 }, { "Tier3", 0.9, 0.5, 2 * r - 16 } } :: { { any } } do
		local disc = Cyl(t[1], b + Vector3.new(0, t[2], 0), t[3], t[4], C.PadStone, m, true)
		disc.Transparency, disc.CastShadow = if sculpt then 1 else 0, false
	end
	for _, d in (if sculpt then sculpt:GetChildren() else {}) do
		if d:IsA("BasePart") and d:GetAttribute("Kind") == "glow" then
			glow(d)
			d.Color = C.Holo
			if not string.find(d.Name, "Core") then
				d.Material = Enum.Material.SmoothPlastic
			end
		end
	end
	-- The way up (owner, 2026-12-29: "make small details ... higher quality"; until then it was drawn in thin neon bars): arrows of small cubes that run up
	-- a ribbon of wind (vfx_updraft), and round the flight line, just past the launch torii (Gate_1 at s = 0), three hoops of block cloud (tools/art/hub_hoop.py) with
	-- a light in them. FlightClient turns the hoops while the player aims, Flight/HubAmbience slowly while nobody does; Cine/TakeoffFilm fades all of it by these names.
	local ok, ids = pcall(function()
		return require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UIAssetIds")) :: any
	end)
	local hold = Part({ Name = "Updraft", Size = Vector3.one, CFrame = CM.frameAt(0, 0, 0), Color = C.White, Transparency = 1, Parent = m })
	local function at(k: number, drop: number): Attachment
		local a = Instance.new("Attachment")
		a.Parent = hold
		a.WorldCFrame = CM.frameAt(k, 0, drop) * CFrame.Angles(0, math.rad(90), 0) * CFrame.Angles(math.rad(90), 0, 0) -- a beam leaves along X, its breadth lies along Y
		return a
	end
	local way = Instance.new("Beam")
	way.Name = "Way"
	way.Texture = if ok and ids and ids.vfx_updraft then ids.vfx_updraft else ""
	way.TextureMode, way.TextureLength, way.TextureSpeed = Enum.TextureMode.Wrap, 13, 0.55
	way.Color = ColorSequence.new(C.Holo, C.Holo:Lerp(Color3.new(1, 1, 1), 0.6))
	way.LightEmission, way.LightInfluence, way.Brightness = 0.12, 0, 1.3
	way.Width0, way.Width1, way.Segments = 7, 9, 8
	way.FaceCamera = true -- the wind is seen from beside the hoops too (it lay flat: from there it was a few thin lines)
	way.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.16, 0.05), NumberSequenceKeypoint.new(0.7, 0.15), NumberSequenceKeypoint.new(1, 1) })
	way.Attachment0, way.Attachment1 = at(-13, -3.2), at(34, -2.2)
	way.Parent = hold
	for i, k in { 9, 19, 29 } do
		local frame = CM.frameAt(k, 0, 0) * CFrame.Angles(0, 0, math.rad(47 * i))
		local ring = prop(ctx, "CloudHoop", frame, m, { Name = "BoostRing" })
		if ring then
			local light = Part({ Name = "Light", Size = Vector3.new(21.6, 21.6, 0.05), CFrame = frame, Color = C.White, Transparency = 1, Parent = ring })
			for _, face in { Enum.NormalId.Front, Enum.NormalId.Back } do
				local d = Instance.new("Decal")
				d.Texture, d.Face, d.Transparency = if ok and ids and ids.vfx_halo_ring then ids.vfx_halo_ring else "", face, 0.25
				d.Color3 = C.Holo:Lerp(Color3.new(1, 1, 1), 0.25)
				d.Parent = light
			end
		end
	end
	-- FlightClient hangs the pad's lamp on it
	Part({ Name = "SparkEmitter", Size = Vector3.new(14, 0.2, 14), CFrame = CFrame.new(pos.X, top + 1.7, pos.Z), Color = C.Holo, Transparency = 1, Parent = m })
	-- Day 15: station names as big as Snipe for Baddies' "Gun Shop" (9 x 2.6 studs read small from the spawn)
	-- Day 16 (owner: copy Snipe's look): bigger again and seen from across the hub (MaxDistance 140, was 65)
	Util.Sign(root, "LAUNCH PAD", "Stand here to fly", 16, 4.6, 7.0, { Station = "LaunchPad" }).MaxDistance = 140
	return m
end

-- The stations (Day 19, second pass; owner on the review canvas: "Make the shop more unique and less top heavy"): each
-- is one sculpted stand shaped like what it is (tools/art/hub_shops.py), on its WorldConfig point in its own frame
-- (WorldConfig.StationCFrame: beside the launch pad, its front toward the pens and the spawn; Flight/HubAmbience and
-- HubServer's TeleportTo use the same frame). The stand's origin is the station point: its deck runs 1.5 studs in front
-- of it and 9.5 behind (STAND). No sign board: the name floats over the stand like the pad's (a BillboardGui "Sign" on
-- SignAt; WorldBillboards finds the station by the Model name and writes its two lines). The Root (Prompt, server
-- StationRadius 14) sits on the station point. The meshes do not stop a walker (measured on the Day 5 chest), so
-- invisible blocks do: the deck (a low step, top 0.7, walkable) and whatever stands on it, each { x, y, z, sx, sy, sz }
-- in the stand's frame.
-- An empty title = no name over it.
local function stand(ctx: Ctx, name: string, asset: string, title: string, sub: string, halfW: number, blocks: { { number } }, foot: Foot?): Model
	local cf: CFrame = ctx.WorldConfig.StationCFrame(name)
	local ft: Foot = foot or STAND
	local m = Util.Model(name)
	local root = Util.Anchor("Root", (cf * CFrame.new(0, 2.5, 0)).Position, m)
	m.PrimaryPart = root
	prop(ctx, asset, cf, m, { Name = "Visual" })
	local zc = (ft.Front + ft.Back) / 2
	table.insert(blocks, 1, { 0, 0.3, zc, 2 * halfW - 0.4, 0.8, ft.Back - ft.Front - 0.4 })
	for i, b in blocks do
		Part({ Name = if i == 1 then "DeckCollide" else "Collide", Size = Vector3.new(b[4], b[5], b[6]), CFrame = cf * CFrame.new(b[1], b[2], b[3]), Color = C.White, Transparency = 1, Solid = true, Shadow = false, Parent = m })
	end
	if title ~= "" then
		local signAt = Util.Anchor("SignAt", (cf * CFrame.new(0, ft.SignY or 12.4, zc)).Position, m)
		Util.Sign(signAt, title, sub, ft.SignW or 14, 4, 0, { Station = name }).MaxDistance = 300 -- read from every pen
	end
	return m
end

-- WingShop "Wing Roost": a giant pair of wings mantling over three display plinths (tops 2.3 over the floor at stand-
-- frame X -5.5 / 0 / 5.5, Z 5.5): HubAmbience floats the next three wing tiers over them (attribute Displays). Blocks:
-- the wings and the back counter, the row of plinths, the two end counters.
local function buildWingShop(ctx: Ctx): Model
	local m = stand(ctx, "WingShop", "HubWingStand", "WING SHOP", "New wings!", 11, {
		{ 0, 4.2, 8.6, 20, 7, 1.6 }, { 0, 1.5, 5.5, 13.6, 1.7, 2.6 }, { -9.5, 1.4, 2.5, 2.8, 1.5, 3.6 }, { 9.5, 1.4, 2.5, 2.8, 1.5, 3.6 },
	})
	m:SetAttribute("Displays", true)
	Util.Prompt(m.PrimaryPart :: BasePart, "WingShop", "Shop", "Wing Shop")
	return m
end

-- DailyChest "Sky Gift": a giant winged present on a cloud cushion, its lid (the object HubGiftStandLid) floating open
-- over a glow. One block: the present.
local function buildDailyChest(ctx: Ctx): Model
	local m = stand(ctx, "DailyChest", "HubGiftStand", "DAILY GIFT", "Free reward!", GIFT.HalfW, { { 0, 4.1, 4.8, 7.6, 6, 6.4 } }, GIFT)
	Util.Prompt(m.PrimaryPart :: BasePart, "DailyChest", "Claim", "Daily Chest")
	return m
end

-- SkyTree "Sky Tree" (Day 23, owner: "Make another hut similar to the wing upgrades thats basically a skill tree to
-- upgrade there"): a feathered world tree flush beside the Wing Shop that sells luck and grows with
-- its player's level on his own screen (tools/art/hub_shops.py HubSkyTree, Flight/HubTree); its prompt opens the Sky Tree screen (WorldBillboards). Blocks: the trunk, and
-- the root flare round its back and sides (the walk-up to the hand rune on the trunk's front stays clear).
local function buildSkyTree(ctx: Ctx): Model
	local m = stand(ctx, "SkyTree", "HubSkyTree", "SKY TREE", "Upgrades!", TREE.HalfW, {
		{ 0, 5.5, 5.6, 3.4, 10, 3.4 }, { 0, 1.1, 6.4, 11, 1, 4.6 },
	}, TREE)
	Util.Prompt(m.PrimaryPart :: BasePart, "SkyTree", "Upgrade", "Sky Tree")
	return m
end

-- Frostfall (docs/FROSTFALL.md): Boreas' sleigh with its snowman merchant. The colliders: the sleigh, its load with the merchant, the ice block
local function buildFrostStall(ctx: Ctx): Model
	local m = stand(ctx, "FrostStall", "HubFrostSleigh", "FROSTFALL", "Snowflake rewards!", FROST.HalfW, {
		{ 0.1, 2.1, 3.4, 9, 3.6, 3.4 }, { -1.2, 6.2, 3.4, 5.4, 5, 2.2 }, { -3.72, 1.7, 0.74, 1.5, 2.2, 1.5 },
	}, FROST)
	Util.Prompt(m.PrimaryPart :: BasePart, "FrostStall", "Open", "Frostfall")
	return m
end

-- Airship: the pier of the pet airship (2026-12-25, tools/art/airship.py HubAirshipDock), without a name over it. The ship and the crates are
-- not here: every client shows its own (client/Flight/AirshipDock) at two invisible parts: AirshipBerth = the middle of a ship's deck, its
-- LookVector the way out; AirshipCrates = the middle of the crate pile's foot. Both blocks are 12 tall, the steps and the balustrade
-- with the anchor: from a step a jump would clear the 8 studs of the guard on this side.
local function buildAirship(ctx: Ctx): Model
	local m = stand(ctx, "Airship", "HubAirshipDock", "", "", PIER.HalfW, { { 3.6, 6, 3.3, 4.2, 12, 4 }, { 0, 6, 6.1, 14, 12, 1.6 } }, PIER)
	Util.Prompt(m.PrimaryPart :: BasePart, "Airship", "Airship", "Pet Airship")
	local cf: CFrame = ctx.WorldConfig.StationCFrame("Airship")
	for name, at in { AirshipBerth = CFrame.new(-2.42, 6.5, 23.7) * CFrame.Angles(0, math.rad(105), 0), AirshipCrates = CFrame.new(-3.4, 0.7, 2) } do
		Util.Anchor(name, cf.Position, m).CFrame = cf * at
	end
	return m
end

-- Leaderboard: the frame of the three boards of the week (tools/art/hub_board.py) on a bank of clouds beyond the balustrade. Nothing of it collides: nobody
-- gets there. The plates are see-through and carry the client's writing (UI/LeaderBoards). BOARD = their places in its frame over the floor:
-- the distance from board to board, width, height and middle of one, and of the plate with "This Week" (the layout checker reads HalfW, Front, Back too)
local BOARD = { Pitch = 16.2, W = 13.68, H = 27.6, Y = 20.45, HeadW = 25.5, HeadH = 4.03, HeadY = 38.63, HalfW = 28, Front = -3.7, Back = 4.7 }
local function buildLeaderboard(ctx: Ctx): Model
	local m = Util.Model("Leaderboard")
	local cf: CFrame = ctx.WorldConfig.StationCFrame("Leaderboard")
	prop(ctx, "HubLeaderboard", cf * CFrame.new(0, -6, 0), m, { Name = "Visual" }) -- its clouds begin 6 under the lawn
	local function plate(name: string, x: number, y: number, z: number, w: number, h: number)
		Part({ Name = "Board_" .. name, Size = Vector3.new(w, h, 0.1), CFrame = cf * CFrame.new(x, y, z), Color = C.White, Transparency = 1, Parent = m })
	end
	for i, name in { "Money", "Rarest", "Pets" } do -- Shared/WeekBoard.Boards, from a reader's left to his right
		plate(name, (2 - i) * BOARD.Pitch, BOARD.Y, 0.5, BOARD.W, BOARD.H)
	end
	plate("Head", 0, BOARD.HeadY, -0.9, BOARD.HeadW, BOARD.HeadH)
	return m
end

-- Two flushes (core, stations), each built outside the DataModel, parented, then one task.wait().
function Hub.Build(ctx: Ctx): (number, number, string)
	Util.Clear(workspace, "HubIsland")
	local model = buildCore(ctx)
	model.Parent = workspace
	task.wait()
	local stations: { Instance } = { buildLaunchPad(ctx), buildWingShop(ctx), buildDailyChest(ctx), buildSkyTree(ctx), buildFrostStall(ctx), buildAirship(ctx), buildLeaderboard(ctx) }
	for _, s in stations do
		s.Parent = model
	end
	task.wait()
	local parts, meshes = Util.Count(model)
	return parts, meshes, "HubIsland (Persistent)"
end

return Hub
