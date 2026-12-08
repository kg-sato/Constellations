--!nocheck
-- prelaunch_stage (coordinator, Edit): stages avatars with wings, pets and a lighting look in Workspace.QA_Prelaunch for
-- tools/prelaunch_shots.py. __SPEC__ is JSON: { avatars = { { pos, yaw, wing, tilt } }, pets = { { id, pos, yaw, scale } },
-- lighting = { Prop = value }, tint = { {r,g,b}, brightness, contrast, saturation }, sky = { 6 image ids },
-- bolts = { { from, seed } }, atmo = { {r,g,b} colour, {r,g,b} decay }, flash = true }. Every call clears the previous stage and
-- restores the saved Lighting, Sky and Atmosphere first;
-- { clear = true } only clears. Nothing here is saved: the shots tool clears before save_place.
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local RS = game:GetService("ReplicatedStorage")
local spec = HttpService:JSONDecode([==[__SPEC__]==])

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
local sky = Lighting:FindFirstChildOfClass("Sky")
local savedSky = Lighting:GetAttribute("QA_PrelaunchSky")
if savedSky and sky then
	for k, v in HttpService:JSONDecode(savedSky) do
		sky[k] = v
	end
	Lighting:SetAttribute("QA_PrelaunchSky", nil)
end
local atmo = Lighting:FindFirstChildOfClass("Atmosphere")
local savedAtmo = Lighting:GetAttribute("QA_PrelaunchAtmo")
if savedAtmo and atmo then
	local t = HttpService:JSONDecode(savedAtmo)
	atmo.Color, atmo.Decay = Color3.new(t[1][1], t[1][2], t[1][3]), Color3.new(t[2][1], t[2][2], t[2][3])
	if type(t[3]) == "number" then
		atmo.Density = t[3]
	end
	Lighting:SetAttribute("QA_PrelaunchAtmo", nil)
end
-- flash = true (Day 2 P7): show the client-blinked StormFlash bolts / Tesla arcs lit for the photo; restored here
local CS = game:GetService("CollectionService")
for _, p in CS:GetTagged("StormFlash") do
	if p:IsA("BasePart") and p:GetAttribute("QA_Flash") then
		p.Transparency = 1
		p:SetAttribute("QA_Flash", nil)
	end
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

-- sky = the in-game event skybox (EventSky.luau SKYBOX ids, order Bk Dn Ft Lf Rt Up); engine sun and moon hidden
if spec.sky and sky then
	local keep = { CelestialBodiesShown = sky.CelestialBodiesShown }
	for i, f in { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" } do
		keep["Skybox" .. f] = sky["Skybox" .. f]
		sky["Skybox" .. f] = "rbxassetid://" .. spec.sky[i]
	end
	sky.CelestialBodiesShown = false
	Lighting:SetAttribute("QA_PrelaunchSky", HttpService:JSONEncode(keep))
end

-- atmo = the event's haze colours (EventSky.luau ATMO, held through LightingFx.HoldAtmosphere in game)
if spec.atmo and atmo then
	local c, d = atmo.Color, atmo.Decay
	Lighting:SetAttribute("QA_PrelaunchAtmo", HttpService:JSONEncode({ { c.R, c.G, c.B }, { d.R, d.G, d.B }, atmo.Density }))
	atmo.Color = Color3.fromRGB(spec.atmo[1][1], spec.atmo[1][2], spec.atmo[1][3])
	atmo.Decay = Color3.fromRGB(spec.atmo[2][1], spec.atmo[2][2], spec.atmo[2][3])
	if type(spec.atmo[3]) == "number" then
		atmo.Density = spec.atmo[3]
	end
end

-- bolts = Zeus Storm lightning like EventSky's: { { from = {x,y,z}, seed, steps?, len?, w? } }, Neon cyan zig-zags
for _, b in spec.bolts or {} do
	local rng = Random.new(b.seed or 1)
	local function seg(a, c, w, tr)
		local part = Instance.new("Part")
		part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
		part.Material = Enum.Material.Neon
		part.Color = Color3.fromRGB(150, 236, 255)
		part.Transparency = tr
		part.Size = Vector3.new(w, w, (c - a).Magnitude + w * 0.5)
		part.CFrame = CFrame.lookAt((a + c) / 2, c)
		part.Parent = root
	end
	-- same shape rules as EventSky.bolt (thin trunk, forks that fork again, glow sleeve on the trunk)
	local function strike(from, steps, len, w, forks, sleeve)
		local a = from
		for i = 1, steps do
			local c = a + Vector3.new((rng:NextNumber() * 2 - 1) * len * 0.75, -len * (0.6 + 0.5 * rng:NextNumber()), (rng:NextNumber() * 2 - 1) * len * 0.75)
			seg(a, c, w, 0)
			if sleeve then
				seg(a, c, w * 2.6, 0.88)
			end
			if forks > 0 and i > 1 and i < steps - 1 and rng:NextNumber() < 0.35 then
				strike(c, 4 + rng:NextInteger(0, 3), len * 0.65, w * 0.6, forks - 2, false)
			end
			a = c
		end
	end
	strike(v3(b.from), b.steps or 16, b.len or 17, b.w or 1.1, 4, true)
end

if spec.flash then
	for _, p in CS:GetTagged("StormFlash") do
		if p:IsA("BasePart") and p.Transparency >= 1 then
			p.Transparency = 0
			p:SetAttribute("QA_Flash", true)
		end
	end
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
-- a freshly inserted wing or pet texture renders grey or at a blurry low mip for its first frames (37_hero_hub_t4,
-- 38_hero_hub_t5): load every staged MeshPart before the shot, bounded so a dead asset cannot hang the run
local assets = {}
for _, d in root:GetDescendants() do
	if d:IsA("MeshPart") then
		table.insert(assets, d)
	end
end
local loaded = false
task.spawn(function()
	pcall(game:GetService("ContentProvider").PreloadAsync, game:GetService("ContentProvider"), assets)
	loaded = true
end)
local t0 = os.clock()
while not loaded and os.clock() - t0 < 8 do
	task.wait(0.1)
end
if #assets > 0 then
	task.wait(1) -- one more second for the renderer to swap in the full-size mip
end
return string.format("STAGED avatars=%d pets=%d", n, p)
