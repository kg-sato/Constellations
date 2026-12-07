--!nocheck
-- pet_lineup24 (coordinator, Edit): all 24 pet templates in workspace.QA_Pets24 at y 300, 3 rows of 8, each turned so a
-- correctly built pet (front = -Z) faces +Z, toward a camera on +Z. Returns one line per pet with its row/column, so a
-- capture from (x, 306, 40) shows every face; a pet showing its back is built facing +Z. CLEAR removes the folder.
local MODE = "__MODE__" -- "" or "CLEAR"
local old = workspace:FindFirstChild("QA_Pets24")
if old then
	old:Destroy()
end
if MODE == "CLEAR" then
	return "cleared"
end
local PetsConfig = require(game.ReplicatedStorage.Config.PetsConfig:Clone())
local root = Instance.new("Folder")
root.Name = "QA_Pets24"
root.Parent = workspace
local floor = Instance.new("Part")
floor.Anchored, floor.Size, floor.Color = true, Vector3.new(90, 1, 40), Color3.fromRGB(205, 215, 230)
floor.CFrame = CFrame.new(0, 299.5, -10)
floor.Parent = root
local out = {}
for i, def in PetsConfig.List do
	local t = game.ReplicatedStorage.Assets.Pets:FindFirstChild(def.Id)
	local col, row = (i - 1) % 8, (i - 1) // 8
	local pos = Vector3.new((col - 3.5) * 10, 300, -row * 12)
	if t then
		local m = t:Clone()
		local cf, size = m:GetBoundingBox()
		local s = 5 / math.max(size.X, size.Y, size.Z)
		m:ScaleTo(m:GetScale() * s)
		m:PivotTo(CFrame.new(pos) * CFrame.Angles(0, math.pi, 0))
		local _, sz = m:GetBoundingBox()
		m:PivotTo(m:GetPivot() + Vector3.new(0, 300 - (m:GetBoundingBox().Position.Y - sz.Y / 2), 0))
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") then
				d.Anchored = true
			end
		end
		m.Parent = root
		table.insert(out, string.format("%d %s r%d c%d", i, def.Id, row, col))
	else
		table.insert(out, string.format("%d %s MISSING", i, def.Id))
	end
end
return table.concat(out, "\n")
