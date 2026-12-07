--!nocheck
-- prelaunch_stage (coordinator, Edit): stages avatars with wings, pets and a lighting look in Workspace.QA_Prelaunch for
-- tools/prelaunch_shots.py. __SPEC__ is JSON: { avatars = { { pos, yaw, wing, tilt } }, pets = { { id, pos, yaw, scale } },
-- lighting = { Prop = value }, tint = { {r,g,b}, brightness, contrast, saturation } }. Every call clears the previous stage and restores the saved Lighting first;
-- { clear = true } only clears. Nothing here is saved: the shots tool clears before save_place.
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local RS = game:GetService("ReplicatedStorage")
local spec = HttpService:JSONDecode([[__SPEC__]])

-- restore lighting saved by the previous stage
local saved = Lighting:GetAttribute("QA_PrelaunchSaved")
if saved then
	for k, v in HttpService:JSONDecode(saved) do
		if type(v) == "table" then
			Lighting[k] = Color3.new(v[1], v[2], v[3])
		else
			Lighting[k] = v
		end
	end
	Lighting:SetAttribute("QA_PrelaunchSaved", nil)
end
local old = workspace:FindFirstChild("QA_Prelaunch")
if old then
	old:Destroy()
end
local oldTint = Lighting:FindFirstChild("QA_PrelaunchTint")
if oldTint then
	oldTint:Destroy()
end
if spec.clear then
	return "cleared"
end

local root = Instance.new("Folder")
root.Name = "QA_Prelaunch"
root.Parent = workspace
local function v3(t)
	return Vector3.new(t[1], t[2], t[3])
end

-- avatars: default R15 body, anchored, wings cloned rigidly onto the UpperTorso (same attach rule as HubServer)
local n = 0
for _, a in spec.avatars or {} do
	local desc = Instance.new("HumanoidDescription")
	desc.HeadColor, desc.TorsoColor = Color3.fromRGB(255, 214, 170), Color3.fromRGB(60, 140, 255)
	desc.LeftArmColor, desc.RightArmColor = Color3.fromRGB(255, 214, 170), Color3.fromRGB(255, 214, 170)
	desc.LeftLegColor, desc.RightLegColor = Color3.fromRGB(40, 50, 90), Color3.fromRGB(40, 50, 90)
	local ok, char = pcall(Players.CreateHumanoidModelFromDescription, Players, desc, Enum.HumanoidRigType.R15)
	if ok and char then
		char.Name = "Avatar"
		for _, d in char:GetDescendants() do
			if d:IsA("BasePart") then
				d.Anchored = true
			end
		end
		char.Parent = root
		char:PivotTo(CFrame.new(v3(a.pos)) * CFrame.Angles(0, math.rad(a.yaw or 0), 0) * CFrame.Angles(math.rad(-(a.tilt or 0)), 0, 0))
		local template = a.wing and RS.Assets.Wings:FindFirstChild(a.wing)
		local torso = char:FindFirstChild("UpperTorso")
		if template and torso then
			local w = template:Clone()
			local wr = w.PrimaryPart or w:FindFirstChild("Root")
			local attach = template:GetAttribute("AttachCFrame")
			attach = if typeof(attach) == "CFrame" then attach else CFrame.new(0, 0.25, 0.7)
			local delta = torso.CFrame * attach * wr.CFrame:Inverse()
			for _, d in w:GetDescendants() do
				if d:IsA("BasePart") then
					d.CFrame = delta * d.CFrame
					d.Anchored = true
				end
			end
			w.Parent = char
		end
		n += 1
	end
end

local p = 0
for _, s in spec.pets or {} do
	local t = RS.Assets.Pets:FindFirstChild(s.id)
	if t then
		local m = t:Clone()
		if s.scale and s.scale ~= 1 then
			m:ScaleTo(m:GetScale() * s.scale)
		end
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") then
				d.Anchored = true
			end
		end
		m:PivotTo(CFrame.new(v3(s.pos)) * CFrame.Angles(0, math.rad(s.yaw or 0), 0))
		m.Parent = root
		p += 1
	end
end

-- tint = the in-game Major Sky Event grade (src/client/Flight/EventSky.luau LOOKS): { rgb, brightness, contrast, saturation }
if spec.tint then
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Name = "QA_PrelaunchTint"
	cc.TintColor = Color3.fromRGB(spec.tint[1][1], spec.tint[1][2], spec.tint[1][3])
	cc.Brightness, cc.Contrast, cc.Saturation = spec.tint[2], spec.tint[3], spec.tint[4]
	cc.Parent = Lighting
end

if spec.lighting then
	local keep = {}
	for k, v in spec.lighting do
		local cur = Lighting[k]
		keep[k] = if typeof(cur) == "Color3" then { cur.R, cur.G, cur.B } else cur
		Lighting[k] = if type(v) == "table" then Color3.fromRGB(v[1], v[2], v[3]) else v
	end
	Lighting:SetAttribute("QA_PrelaunchSaved", HttpService:JSONEncode(keep))
end
return string.format("STAGED avatars=%d pets=%d", n, p)
