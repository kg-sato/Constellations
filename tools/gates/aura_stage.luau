-- tools/tier_shots.py runs this in the playing client: a stage for what a pet's rarity does to the world (Pets/TierAura).
-- MODE: build (a pet of each rarity, that wander, stand still and hop on a pen's own grass), cam:<n> (the
-- view on group n of five from 40 studs at a player's height, 0 = all of them), fly:<n> (group n in the air, the camera behind it), show (every
-- flourish now), off. The real pens are tools/gates/pens_stage.luau
local MODE = "%MODE%"
local old = workspace:FindFirstChild("QAStage")
if MODE ~= "build" and MODE ~= "off" and old then
	old:SetAttribute("Mode", MODE)
	return "STAGE " .. MODE .. " cost=" .. tostring(game:GetService("Players").LocalPlayer:GetAttribute("QAAuraCostUs"))
end
if old then
	old:Destroy()
end
local RunService = game:GetService("RunService")
local cam = workspace.CurrentCamera
if MODE == "off" then
	cam.CameraType = Enum.CameraType.Custom
	return "STAGE off"
end
local p = game:GetService("Players").LocalPlayer
local PetsConfig = require(game:GetService("ReplicatedStorage").Config.PetsConfig)
local PVC = require(p.PlayerScripts.PetVisualController)
local TierAura = require(p.PlayerScripts.Pets.TierAura)
local PETS = { Common = "SkyChick", Uncommon = "WindBunny", Rare = "CloudPuppy", Epic = "MechaDog", Legendary = "CosmicLion", Mythic = "LaserPanther",
	Sacred = "PolarisBear", Divine = "CapricornSeagoat", Celestial = "AriesRam", Eternal = "AuroraStag", Cosmic = "VoidKitsune", Supreme = "CrownQuetzal", Secret = "RunetailSquirrel", Ascended = "SirenManatee", Primordial = "SunScarab" }
local f = Instance.new("Folder")
f.Name = "QAStage"
f:SetAttribute("Mode", "cam:0")
f.Parent = workspace
local O = CFrame.new(0, 600, 3000)
local base = workspace.Plots.Plot_1.Base:Clone()
base:ClearAllChildren()
for _, x in workspace.Plots.Plot_1.Base:GetChildren() do
	if x:IsA("Texture") then
		x:Clone().Parent = base
	end
end
base.Size, base.CFrame, base.Anchored = Vector3.new(150, 2, 160), O * CFrame.new(0, -1, 4), true
base.Parent = f
local GROUPS = { { 1, 2, 3, 4 }, { 5, 6, 7 }, { 8, 9, 10 }, { 11, 12, 13 }, { 14, 15 } }
local acts = {}
for i, rarity in PetsConfig.RarityOrder do
	local species = PETS[rarity]
	local row = if i <= 7 then 0 else 1
	local spot = O * CFrame.new(((if row == 0 then i - 4 else i - 11.5)) * 12.5, 0, if row == 0 then 28 else -28)
	local m = PVC.BuildPetModel(species, 1, "None", true)
	m:PivotTo(spot)
	m.Parent = f
	local _, walk = PVC.QAGait(m, CFrame.identity)
	local parts = {}
	for _, x in m:GetDescendants() do
		if x:IsA("BasePart") then
			table.insert(parts, x)
		end
	end
	table.insert(acts, { m = m, walk = walk, parts = parts, spot = spot, at = spot.Position, yaw = i * 2.4, t = i * 1.7, rarity = rarity, i = i })
	local mark = TierAura.Add(m, rarity, { Floor = O.Y }) or {} -- none below Epic
	mark.pen = rarity -- as in a pen, each alone in its own
	acts[#acts].mark = mark
end
local SPEED = 6
local cfs = {}
local flyT = 0
local function groupOf(i)
	for g, list in GROUPS do
		local k = table.find(list, i)
		if k then
			return g, k, #list
		end
	end
	return 1, 1, 1
end
local conn
conn = RunService.Heartbeat:Connect(function(dt)
	if not f.Parent then
		conn:Disconnect()
		return
	end
	dt = math.min(dt, 0.05)
	local kind, n = string.match(tostring(f:GetAttribute("Mode")), "(%a+):?(%d*)")
	local fly = kind == "fly"
	flyT = if fly then (flyT + dt) % 12 else 0
	for _, a in acts do
		a.t += dt
		local cyc = a.t % 12 -- 5 s walking, 4 s standing, then three hops and off again
		local moving = cyc < 5 or fly
		local ds = if fly then 0 elseif moving then SPEED * dt * math.min(1, cyc * 2, (5 - cyc) * 2) else 0
		-- it wanders: its heading drifts, and the farther it is from its place the more it turns home
		local home = a.spot.Position - a.at
		local turn = (math.atan2(-home.X, -home.Z) - a.yaw + math.pi) % (2 * math.pi) - math.pi
		a.yaw += (turn * math.min(1, home.Magnitude / 4.5) ^ 2 * 1.8 + math.noise(a.t * 0.5, a.i * 7.3) * 3) * ds / SPEED
		a.at += Vector3.new(-math.sin(a.yaw), 0, -math.cos(a.yaw)) * ds
		local now = a.walk(ds, dt, false)
		local hop = 0
		if cyc > 9 and not fly then
			local u = (cyc - 9) % 1 / 0.62
			hop = if u < 1 then 4 * u * (1 - u) * 1.9 else 0
		end
		local want
		local g, k, cnt = groupOf(a.i)
		if fly and g == tonumber(n) then
			want = O * CFrame.new((k - (cnt + 1) / 2) * 11 + 3 * math.sin(flyT * 1.3 + k), 46 + 2 * math.sin(flyT * 1.7 + k * 2), -200 - flyT * 62) * CFrame.Angles(0.1 * math.sin(flyT * 1.7), 0, -0.2 * math.cos(flyT * 1.3 + k))
			a.mark.floor, a.mark.pen = nil, nil
		else
			want = CFrame.new(a.at) * CFrame.Angles(0, a.yaw, 0)
			a.mark.floor, a.mark.pen = O.Y, a.rarity
		end
		local T = want * now:Inverse()
		local lift = T + Vector3.new(0, hop, 0)
		for j, x in a.parts do
			cfs[j] = (if x == a.m.PrimaryPart then T else lift) * x.CFrame
		end
		for j = #a.parts + 1, #cfs do
			cfs[j] = nil
		end
		workspace:BulkMoveTo(a.parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	end
end)
RunService:BindToRenderStep("QAStage", 3000, function()
	if not f.Parent then
		RunService:UnbindFromRenderStep("QAStage")
		return
	end
	local kind, n = string.match(tostring(f:GetAttribute("Mode")), "(%a+):?(%d*)")
	if kind == "show" then
		for _, a in acts do
			TierAura.Flourish(a.m)
		end
		f:SetAttribute("Mode", "cam:" .. (f:GetAttribute("Last") or "0"))
		return
	end
	cam.CameraType, cam.FieldOfView = Enum.CameraType.Scriptable, 50
	if kind == "fly" then
		cam.CFrame = O * CFrame.new(0, 46, -200 - flyT * 62) * CFrame.lookAt(Vector3.new(0, 7, 25), Vector3.new(0, 0, -6))
		return
	end
	f:SetAttribute("Last", n)
	local g = GROUPS[tonumber(n)]
	if not g then
		cam.CFrame = CFrame.lookAt(O * Vector3.new(0, 52, 84), O * Vector3.new(0, 0, 6))
		return
	end
	local mid = Vector3.zero
	for _, i in g do
		mid += acts[i].spot.Position / #g
	end
	cam.FieldOfView = 36
	cam.CFrame = CFrame.lookAt(mid + Vector3.new(0, 10, 39), mid + Vector3.new(0, 4, 0))
end)
return "STAGE built, bits " .. tostring(game:GetService("ReplicatedStorage").Assets.RevealWorlds:FindFirstChild("TierBits") ~= nil)
