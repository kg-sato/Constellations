--!nocheck
-- normalize_asset (coordinator, Edit): turns an inserted asset into a clean template under ReplicatedStorage.Assets.
-- tools/insert_assets.py fills the __PLACEHOLDERS__. CONTRACTS 9: PrimaryPart "Root", SmoothPlastic, faces -Z,
-- grounded = bottom-centre pivot, mid-air = geometric centre, no collisions/queries/touches.
local SRC_PATH = "__SRC__" -- e.g. "ServerStorage.AssetInbox.SkyChick"
local NAME = "__NAME__"
local KIND = "__KIND__" -- Pet | Wing | CorridorProp | Prop | Egg | Gate
local ASSET_ID = "__ASSETID__"
local TRIS = tonumber("__TRIS__") or 0
local ATTACH = "__ATTACH__" -- "" or "x,y,z,rx,ry,rz" (studs, degrees) relative to UpperTorso/Torso

local FOLDER = ({ Pet = "Pets", Wing = "Wings", CorridorProp = "CorridorProps", Prop = "Props", Egg = "Eggs", Gate = "CorridorProps" })[KIND]
assert(FOLDER, "unknown kind " .. KIND)
local GROUNDED = (KIND == "Pet" or KIND == "Prop" or KIND == "Egg")

local function resolve(path)
	local o = game
	for seg in string.gmatch(path, "[^.]+") do
		o = (o == game and game:GetService(seg)) or o:FindFirstChild(seg)
		if not o then
			return nil
		end
	end
	return o
end

local src = resolve(SRC_PATH)
assert(src, "inserted asset not found at " .. SRC_PATH)

-- wrap a lone MeshPart, unwrap single nested Models
local model
if src:IsA("Model") then
	model = src
else
	model = Instance.new("Model")
	src.Parent = model
end
while true do
	local kids = model:GetChildren()
	if #kids == 1 and kids[1]:IsA("Model") then
		local inner = kids[1]
		inner.Parent = nil
		model:Destroy()
		model = inner
	else
		break
	end
end

-- strip scripts that came with the asset (data only, never code)
for _, d in model:GetDescendants() do
	if d:IsA("LuaSourceContainer") then
		d:Destroy()
	end
end

local parts = {}
for _, d in model:GetDescendants() do
	if d:IsA("BasePart") then
		parts[#parts + 1] = d
		d.CanCollide = false
		d.CanTouch = false
		d.CanQuery = false
		d.Massless = true
		d.Anchored = (KIND ~= "Wing")
		d.CastShadow = (KIND == "Pet" or KIND == "Prop" or KIND == "Egg")
		if d:IsA("MeshPart") then
			if d.TextureID == "" then
				d.Material = Enum.Material.SmoothPlastic
				d.Color = Color3.new(1, 1, 1) -- S4 meshes carry vertex colours, which multiply with Color
			end
			pcall(function()
				d.RenderFidelity = Enum.RenderFidelity.Automatic -- Performance melts voxel meshes
			end)
		else
			d.Material = Enum.Material.SmoothPlastic
		end
	end
end
assert(#parts > 0, "asset has no parts")

local old = model:FindFirstChild("Root")
if old and old:IsA("BasePart") then
	old:Destroy()
end
local bbCf, bbSize = model:GetBoundingBox()
local pivotPos = GROUNDED and (bbCf.Position - Vector3.new(0, bbSize.Y / 2, 0)) or bbCf.Position
local root = Instance.new("Part")
root.Name = "Root"
root.Size = Vector3.new(0.2, 0.2, 0.2)
root.Transparency = 1
root.CanCollide = false
root.CanTouch = false
root.CanQuery = false
root.Massless = true
root.Anchored = (KIND ~= "Wing")
root.CFrame = CFrame.new(pivotPos)
root.Parent = model
-- only wings are unanchored (welded to the character); anchored kinds need no welds, and Studio draws weld markers
-- over the mesh (the "seam line" seen on the Wave 1 pets)
if KIND == "Wing" then
	for _, p in parts do
		local w = Instance.new("WeldConstraint")
		w.Part0 = root
		w.Part1 = p
		w.Parent = root
	end
end
model.PrimaryPart = root
model.WorldPivot = root.CFrame
model:PivotTo(CFrame.new())
model.Name = NAME
model:SetAttribute("Kind", KIND)
model:SetAttribute("SourceAssetId", ASSET_ID)
model:SetAttribute("Tris", TRIS)
model:SetAttribute("BBoxSize", bbSize)
if ATTACH ~= "" then
	local v = {}
	for n in string.gmatch(ATTACH, "[^,]+") do
		v[#v + 1] = tonumber(n) or 0
	end
	model:SetAttribute("AttachCFrame", CFrame.new(v[1] or 0, v[2] or 0, v[3] or 0) * CFrame.Angles(math.rad(v[4] or 0), math.rad(v[5] or 0), math.rad(v[6] or 0)))
end

local RS = game:GetService("ReplicatedStorage")
local assets = RS:FindFirstChild("Assets") or Instance.new("Folder")
assets.Name = "Assets"
assets.Parent = RS
local folder = assets:FindFirstChild(FOLDER) or Instance.new("Folder")
folder.Name = FOLDER
folder.Parent = assets
local prev = folder:FindFirstChild(NAME)
if prev then
	prev:Destroy()
end
model.Parent = folder
return string.format("OK %s/%s parts=%d bbox=%.1f,%.1f,%.1f grounded=%s", FOLDER, NAME, #parts, bbSize.X, bbSize.Y, bbSize.Z, tostring(GROUNDED))
