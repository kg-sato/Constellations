-- wingspike stage (coordinator, Edit, THROWAWAY spike 2026-12-07): default R15 avatars in Workspace.QA_WingSpike, each
-- with one spike wing model cloned from `src` (a Workspace or ReplicatedStorage path), placed at
-- UpperTorso * CFrame(offset) * angles(rot degrees) and scaled by `scale`. The spec placeholder is JSON:
-- { { src, pos {x,y,z}, yaw, offset {x,y,z}, rot {rx,ry,rz}, scale } }
local Players = game:GetService("Players")
local Http = game:GetService("HttpService")
local spec = Http:JSONDecode(__SPEC__)

local old = workspace:FindFirstChild("QA_WingSpike")
if old then
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "QA_WingSpike"
root.Parent = workspace

local function find(path: string): Instance?
	local cur: Instance? = game
	for seg in string.gmatch(path, "[^%.]+") do
		cur = cur and cur:FindFirstChild(seg)
	end
	return cur
end

local out = {}
for i, a in spec do
	local desc = Instance.new("HumanoidDescription")
	desc.HeadColor, desc.TorsoColor = Color3.fromRGB(255, 214, 170), Color3.fromRGB(60, 140, 255)
	desc.LeftArmColor, desc.RightArmColor = Color3.fromRGB(255, 214, 170), Color3.fromRGB(255, 214, 170)
	desc.LeftLegColor, desc.RightLegColor = Color3.fromRGB(40, 50, 90), Color3.fromRGB(40, 50, 90)
	local char = Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R15)
	char.Name = "Avatar" .. i
	for _, d in char:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
		end
	end
	char.Parent = root
	char:PivotTo(CFrame.new(a.pos[1], a.pos[2], a.pos[3]) * CFrame.Angles(0, math.rad(a.yaw or 0), 0))
	local src = find(a.src)
	local torso = char:FindFirstChild("UpperTorso") :: BasePart
	if src and torso then
		local w = src:Clone() :: any
		if w:IsA("Model") then
			if a.scale and a.scale ~= 1 then
				w:ScaleTo(w:GetScale() * a.scale)
			end
			local o, r = a.offset or { 0, 0, 0 }, a.rot or { 0, 0, 0 }
			w:PivotTo(torso.CFrame * CFrame.new(o[1], o[2], o[3]) * CFrame.Angles(math.rad(r[1]), math.rad(r[2]), math.rad(r[3])))
			for _, d in w:GetDescendants() do
				if d:IsA("BasePart") then
					d.Anchored = true
					d.CanCollide = false
				end
			end
			w.Name = "SpikeWing"
			w.Parent = char
			local _, sz = w:GetBoundingBox()
			table.insert(out, string.format("%d %s size %.1f %.1f %.1f", i, a.src, sz.X, sz.Y, sz.Z))
		end
	else
		table.insert(out, string.format("%d %s MISSING", i, a.src))
	end
end
return table.concat(out, "\n")
