--!nocheck
-- lineup (coordinator, Edit): clones ReplicatedStorage.Assets.<FOLDER> models into a row on a white slab far from the
-- world (Workspace.QA_Lineup) so tools/studio.py screen_capture can shoot them; "CLEAR" removes it.
-- Row centre (0, 400, 600); models face -Z, so the camera sits at -Z looking +Z.
local FOLDER = "__FOLDER__" -- Pets | Wings | Eggs | Props | CLEAR
local NAMES = "__NAMES__" -- comma list or "" for all
local old = workspace:FindFirstChild("QA_Lineup")
if old then
	old:Destroy()
end
if FOLDER == "CLEAR" then
	return "cleared"
end
local src = game:GetService("ReplicatedStorage").Assets:FindFirstChild(FOLDER)
assert(src, "no Assets." .. FOLDER)
local list = {}
if NAMES ~= "" then
	for n in string.gmatch(NAMES, "[^,]+") do
		list[#list + 1] = assert(src:FindFirstChild(n), "missing " .. n)
	end
else
	list = src:GetChildren()
	table.sort(list, function(a, b)
		return a.Name < b.Name
	end)
end
local root = Instance.new("Model")
root.Name = "QA_Lineup"
local gap = 0
for _, m in list do
	local _, size = m:GetBoundingBox()
	gap = math.max(gap, size.X + 1.5)
end
local slab = Instance.new("Part")
slab.Anchored = true
slab.Size = Vector3.new(#list * gap + 6, 1, 20)
slab.CFrame = CFrame.new(0, 399.5, 600)
slab.Color = Color3.fromRGB(235, 238, 245)
slab.Material = Enum.Material.SmoothPlastic
slab.Parent = root
for i, m in list do
	local c = m:Clone()
	local x = (i - (#list + 1) / 2) * gap
	c:PivotTo(CFrame.new(x, if FOLDER == "Wings" then 404 else 400, 600))
	c.Parent = root
end
root.Parent = workspace
return string.format("OK %d models, gap %.1f, row width %.1f", #list, gap, #list * gap)
