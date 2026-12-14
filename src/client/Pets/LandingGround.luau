--!strict
-- LandingGround (Day 9): the floating isle a reveal lands on. CutsceneClient drops the player onto it and the rolled pets
-- walk in over it. One voxel isle per section (its ground colours and props), built from parts the first time that
-- section's reveal plays and kept for the session; client-local, anchored, no collision, no query, no shadows.
-- Ground frame: origin = the landing spot on the grass, -Z = toward the pets, +X = camera right.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ZonesConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig") :: ModuleScript) :: any

local M = {}

local SIZE, CENTRE_Z = 96, -24 -- the slab: x -48..48, z -72..24
local BLACK = Color3.new(0, 0, 0)

-- props outside the pets' lanes: { asset, x, z, scale }; a missing asset is skipped
local DRESS: { { { any } } } = {
	{ { "VoxTree", -38, -50, 1 }, { "VoxTree", 37, -58, 1.15 }, { "VoxTree", -33, -12, 0.9 }, { "VoxTree", 39, -20, 1 }, { "VoxTreePink", -22, -64, 0.9 }, { "VoxTreePink", 36, 8, 0.8 } },
	{ { "VoxTreePink", -38, -50, 1 }, { "VoxTreePink", 37, -58, 1.15 }, { "VoxTreePink", -33, -12, 0.9 }, { "VoxTreePink", 39, -20, 1 }, { "VoxTree", -22, -64, 0.9 }, { "VoxTree", 36, 8, 0.8 } },
	{ { "LightningMonolith", -37, -52, 0.5 }, { "LightningMonolith", 38, -34, 0.4 }, { "StormCitadel", 24, -66, 0.5 } },
	{ { "OrbitBeacon", -37, -50, 0.6 }, { "OrbitBeacon", 38, -22, 0.45 }, { "StationModule", 30, -62, 0.5 } },
	{ { "OrbitBeacon", -37, -54, 0.5 } },
	{ { "GalaxyMonolith", -36, -54, 0.5 } },
}

local cache: { [number]: Model } = {}
local shown: Model? = nil

local function block(parent: Instance, name: string, size: Vector3, cf: CFrame, color: Color3, material: Enum.Material?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

local function build(zoneId: number): Model
	local zone = ZonesConfig.List[zoneId] or ZonesConfig.List[1]
	local top: Color3, trim: Color3, accent: Color3 = zone.Colors.GroundTop, zone.Colors.GroundTrim, zone.Colors.Accent
	-- the reveal's close cameras and bloom lift the ground: at full strength it glowed, the pale ones (4, 5) to white
	top = top:Lerp(BLACK, 0.16 + 0.3 * (0.21 * top.R + 0.72 * top.G + 0.07 * top.B))
	local rock = trim:Lerp(BLACK, 0.45)
	local rng = Random.new(9100 + zoneId)
	local m = Instance.new("Model")
	m.Name = "LandingGround" .. zoneId

	local slab = block(m, "Slab", Vector3.new(SIZE, 6, SIZE), CFrame.new(0, -3, CENTRE_Z), top)
	local hub = workspace:FindFirstChild("HubIsland")
	local floor = hub and hub:FindFirstChild("Floor")
	local studs = floor and floor:FindFirstChildWhichIsA("Texture")
	if studs then -- the hub floor's stud texture, tinted by the section's own ground colour
		local t = studs:Clone()
		t.Face = Enum.NormalId.Top
		t.Parent = slab
	end
	-- a stepped underside standing on the valley like a butte
	local y = -6
	for i, s in { { 84, 10 }, { 64, 12 }, { 44, 14 } } do
		y -= s[2]
		block(m, "Skirt", Vector3.new(s[1], s[2] + 0.12, s[1]), CFrame.new(0, y + s[2] / 2 + 0.06, CENTRE_Z), rock:Lerp(BLACK, 0.08 * i))
	end
	block(m, "Root", Vector3.new(30, 150.12, 30), CFrame.new(0, y - 74.94, CENTRE_Z), rock:Lerp(BLACK, 0.3))
	-- stepped blocks round the rim, low on the camera's side; each has its own slot, so no two overlap
	local function rim(x: number, z: number, tall: boolean)
		local w = rng:NextInteger(4, 5) * 2
		local h = if tall then rng:NextInteger(1, 4) * 4 else 2
		local tone = top:Lerp(if rng:NextNumber() < 0.5 then rock else Color3.new(1, 1, 1), rng:NextNumber(0.08, 0.3))
		block(m, "Rim", Vector3.new(w, h + 3, w), CFrame.new(x, (h - 3) / 2, z), tone)
		if h >= 12 then -- a second, narrower step on the tall ones
			block(m, "Rim", Vector3.new(w - 4, 4, w - 4), CFrame.new(x, h + 1.9, z), tone:Lerp(Color3.new(1, 1, 1), 0.12))
		end
	end
	for i = 0, 7 do
		rim(-42 + i * 12, CENTRE_Z - SIZE / 2 + 1, true)
	end
	for i = 0, 5 do
		for _, side in { -1, 1 } do
			rim(side * (SIZE / 2 - 1), CENTRE_Z - SIZE / 2 + 14 + i * 12, i < 4)
		end
	end
	for i = 0, 5 do
		rim(-40 + i * 16, CENTRE_Z + SIZE / 2 - 1, false)
	end
	-- the landing ring
	block(m, "Ring", Vector3.new(0.1, 12, 12), CFrame.new(0, 0.05, 0) * CFrame.Angles(0, 0, math.rad(90)), accent, Enum.Material.Neon).Shape = Enum.PartType.Cylinder
	block(m, "RingInner", Vector3.new(0.1, 10.4, 10.4), CFrame.new(0, 0.12, 0) * CFrame.Angles(0, 0, math.rad(90)), top:Lerp(Color3.new(1, 1, 1), 0.2)).Shape = Enum.PartType.Cylinder

	local assets = ReplicatedStorage:FindFirstChild("Assets")
	for _, d in DRESS[zoneId] or {} do
		local src = assets and assets:FindFirstChild(d[1], true)
		if src and (src:IsA("Model") or src:IsA("BasePart")) then
			local prop = src:Clone()
			local model: Model
			if prop:IsA("Model") then
				model = prop
			else
				model = Instance.new("Model")
				prop.Parent = model
			end
			model:ScaleTo(model:GetScale() * d[4])
			model:PivotTo(CFrame.Angles(0, rng:NextInteger(0, 3) * math.pi / 2, 0))
			local box, size = model:GetBoundingBox()
			model:PivotTo(CFrame.new(d[2], size.Y / 2 - box.Position.Y - 0.1, d[3]) * CFrame.new(-box.Position.X, 0, -box.Position.Z) * model:GetPivot())
			for _, p in model:GetDescendants() do
				if p:IsA("BasePart") then
					p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
				end
			end
			model.Name = "Dress"
			model.Parent = m
		end
	end
	m.WorldPivot = CFrame.new()
	return m
end

-- shows the section's isle with the landing spot at `ground`, the pets' side toward `fwd` (horizontal)
function M.Show(zoneId: number, ground: Vector3, fwd: Vector3): Model
	M.Hide()
	local id = math.clamp(math.floor(zoneId), 1, #ZonesConfig.List)
	local m = cache[id]
	if not m then
		m = build(id)
		cache[id] = m
	end
	m:PivotTo(CFrame.lookAt(ground, ground + fwd))
	m.Parent = workspace
	shown = m
	return m
end

function M.Hide()
	if shown then
		shown.Parent = nil
		shown = nil
	end
end

return M
