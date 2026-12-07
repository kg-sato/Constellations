--!nocheck
-- pet_install (coordinator, Edit): turns the Day 2 generate_mesh results into pet templates. tools/art/pet_install.py
-- fills __MAP__ = {Id: {tag, assetId, yaw}}. For each Id: find the generated Model in Workspace by its CollectionService
-- tag (or, on a re-run, the installed template), turn it by yaw degrees about Y so its face points -Z, scale its largest
-- side to the old template's largest side (keeps species sizes), put Root at the bottom centre and store it as
-- ReplicatedStorage.Assets.Pets.<Id> with KeepLook (own texture, no white SmoothPlastic override). The old template is
-- kept once in ServerStorage.QA_Keep.OldPets.
local HttpService = game:GetService("HttpService")
local CS = game:GetService("CollectionService")
local RS = game:GetService("ReplicatedStorage")
local SS = game:GetService("ServerStorage")
local MAP = HttpService:JSONDecode([==[__MAP__]==])

local pets = RS.Assets.Pets
local keep = SS:FindFirstChild("QA_Keep") or Instance.new("Folder")
keep.Name = "QA_Keep"
keep.Parent = SS
local oldPets = keep:FindFirstChild("OldPets") or Instance.new("Folder")
oldPets.Name = "OldPets"
oldPets.Parent = keep

local out = {}
for id, e in MAP do
	local current = pets:FindFirstChild(id)
	local src = nil
	for _, i in CS:GetTagged(e.tag) do
		if i:IsA("Model") and i:IsDescendantOf(workspace) then
			src = i
		end
	end
	local fresh = src ~= nil
	if not src and current and current:GetAttribute("Gen") == "Day2" then
		src = current -- re-run: only turn / rescale the installed one
	end
	if not src then
		table.insert(out, id .. " MISSING")
		continue
	end
	local body = nil
	for _, d in src:GetDescendants() do
		if d:IsA("MeshPart") and (not body or d.Size.Magnitude > body.Size.Magnitude) then
			body = d
		end
	end
	if not body then
		table.insert(out, id .. " NO MESH")
		continue
	end
	-- target size: the old (pre Day 2) template's largest side
	local ref = oldPets:FindFirstChild(id) or (if current and current:GetAttribute("Gen") ~= "Day2" then current else nil)
	local refBox = ref and ref:GetAttribute("BBoxSize")
	local target = if typeof(refBox) == "Vector3" then math.max(refBox.X, refBox.Y, refBox.Z) else 5
	if current and current:GetAttribute("Gen") ~= "Day2" and not oldPets:FindFirstChild(id) then
		current.Parent = oldPets
	elseif current and current ~= src then
		current:Destroy()
	end
	local model = Instance.new("Model")
	model.Name = id
	body.Parent = model
	body.Name = "Body"
	src:Destroy() -- the generated wrapper, or on a re-run the old installed copy (its Body has moved out)
	body.Anchored = true
	body.CanCollide, body.CanTouch, body.CanQuery, body.Massless = false, false, false, true
	body.CastShadow = true
	body.Material = Enum.Material.SmoothPlastic
	body.Color = Color3.new(1, 1, 1)
	for _, d in body:GetChildren() do
		if d:IsA("PointLight") then
			d:Destroy()
		end
	end
	if id == "AlienJelly" then -- Day 2 brief: translucent-look bell with a bioluminescent glow
		body.Transparency = 0.22
		local glow = Instance.new("PointLight")
		glow.Color = Color3.fromRGB(150, 255, 140)
		glow.Brightness = 1.2
		glow.Range = 8
		glow.Shadows = false
		glow.Parent = body
	end
	-- turn about Y, then scale
	local c = body.Position
	body.CFrame = CFrame.new(c) * CFrame.Angles(0, math.rad(e.yaw or 0), 0) * (body.CFrame - c)
	local s0 = body.Size
	local _, bb = model:GetBoundingBox()
	local k = target / math.max(bb.X, bb.Y, bb.Z)
	body.Size = s0 * k
	local cf, size = model:GetBoundingBox()
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.new(0.2, 0.2, 0.2)
	root.Transparency = 1
	root.Anchored = true
	root.CanCollide, root.CanTouch, root.CanQuery, root.CastShadow = false, false, false, false
	root.CFrame = CFrame.new(cf.Position - Vector3.new(0, size.Y / 2, 0))
	root.Parent = model
	model.PrimaryPart = root
	model:PivotTo(CFrame.new())
	model:SetAttribute("Kind", "Pet")
	model:SetAttribute("Gen", "Day2")
	model:SetAttribute("KeepLook", true)
	model:SetAttribute("SourceAssetId", tostring(e.assetId or ""))
	model:SetAttribute("BBoxSize", size)
	model.Parent = pets
	table.insert(out, string.format("%s ok size=%.1f,%.1f,%.1f", id, size.X, size.Y, size.Z))
end
table.sort(out)
return table.concat(out, "\n")
