-- tools/tier_shots.py runs this in the playing client: Pets/TierAura on the pens' real pets and UI/TierMoments on the real
-- windows. The game's own are used through its seam (QATierGame, UI/TierMoments); a game that has none wired in yet gets
-- copies of both. MODE: watch (before the pens are filled, so the stand-ins below get their tier), cam:<plot>:<near|far|hub|above|eye>,
-- names:<on|off> (a name of each rarity side by side, moving as over the pens' pets), arrive:<Rarity>, income:<Rarity>,
-- window:<Rarity>:<Species> (the Pets window must be open), off
local MODE = "%MODE%"
local p = game:GetService("Players").LocalPlayer
if MODE ~= "watch" then
	p:SetAttribute("QATierDo", MODE .. "#" .. os.clock())
	return "PENS " .. MODE .. " auras=" .. tostring(p:GetAttribute("QAAuras")) .. " costUs=" .. tostring(p:GetAttribute("QAAuraCostUs")) .. " parts=" .. #workspace.TierAuraFX:GetChildren()
end
local RunService = game:GetService("RunService")
local W = require(game:GetService("ReplicatedStorage").Config.WorldConfig)
local TierAura = require(p.PlayerScripts.Pets.TierAura)
local TierMoments = require(p.PlayerScripts.UI.TierMoments)
local WindowScene = require(p.PlayerScripts.UI.WindowScene)
local UITheme = require(game:GetService("ReplicatedStorage").Shared.UI.UITheme)
local PetsConfig = require(game:GetService("ReplicatedStorage").Config.PetsConfig)
local NAMES = { "SkyChick", "WindBunny", "CloudPuppy", "GalaxyShark", "CosmicLion", "StormDragon", "PolarisBear", "ZeusEagle", "AriesRam", "SpiralNautilus", "NebulaDragon", "AuroraStag", "VoidKitsune" }
local wired = p:GetAttribute("QATierGame") ~= nil
local turn = 0
local function game_(cmd) -- the same command twice is still a change
	turn += 1
	p:SetAttribute("QATierGame", cmd .. ":" .. turn)
end
local STAND = { SpiralNautilus = "Eternal", NebulaDragon = "Cosmic", AuroraStag = "Supreme" } -- no species has these tiers yet
local pens, fly = workspace.PetVisuals.Pedestals, workspace.PetVisuals.Followers
for _, f in { pens, fly } do
	local function mark(m)
		m:SetAttribute("TierAura", STAND[m.Name] or m:GetAttribute("TierAura"))
		task.defer(function() -- the wiring takes these out: the tier's own things stand in their place
			local old = m:FindFirstChild("RaritySparkle", true)
			if old then
				old:Destroy()
			end
		end)
	end
	f.ChildAdded:Connect(mark)
	for _, m in f:GetChildren() do
		mark(m)
	end
end
if not wired then
	TierAura.Watch(pens, true)
	TierAura.Watch(fly)
	TierMoments.Start({})
end
task.spawn(function() -- and these: the pen code's rings and glows on the grass
	if wired then
		return
	end
	local ids = require(game:GetService("ReplicatedStorage").Shared.UI.UIAssetIds)
	while task.wait(0.05) do
		local fx = workspace:FindFirstChild("PetLifeFX")
		for _, x in if fx then fx:GetChildren() else {} do
			local d = x:IsA("BasePart") and x:FindFirstChildOfClass("Decal")
			if d and (d.Texture == ids.vfx_ring or d.Texture == ids.vfx_glow) then
				d.Texture = ""
			end
		end
	end
end)
local cam = workspace.CurrentCamera
local view = nil
RunService:BindToRenderStep("QAPens", 3000, function()
	local cf = if type(view) == "function" then view(os.clock()) else view
	if cf then
		cam.CameraType, cam.FieldOfView = Enum.CameraType.Scriptable, 60
		cam.CFrame = cf
	end
end)
local function run(cmd)
	local a = string.split(string.split(cmd, "#")[1], ":")
	local plot = if a[1] == "cam" then tonumber(a[2]) else p:GetAttribute("QATierPlot")
	plot = if W.Plots[plot or 0] then plot else p:GetAttribute("AssignedPlotIndex") or 1 -- cam:0:off gives the camera back
	local f = W.PlotCFrame(plot)
	if a[1] == "names" then
		local old = p.PlayerGui:FindFirstChild("QATiers")
		if old then
			old:Destroy()
		end
		if a[2] == "on" then
			local g = Instance.new("ScreenGui")
			g.Name, g.IgnoreGuiInset, g.DisplayOrder, g.ZIndexBehavior = "QATiers", true, 900, Enum.ZIndexBehavior.Sibling
			local back = UITheme.frame(g, { Name = "Back", Color = Color3.fromRGB(84, 46, 160), Size = UDim2.fromScale(1, 1) })
			g.Parent = p.PlayerGui
			WindowScene.Mount(back, "Pets", 0)
			for i, n in NAMES do
				local def = PetsConfig.Get(n)
				local rarity = STAND[n] or def.Rarity
				local x, y = (i - 1) % 3, (i - 1) // 3
				local l = UITheme.label(back, { Name = rarity, Text = def.Name, Color = UITheme.Rarity[rarity], Size = UDim2.fromScale(0.28, 0.115), Position = UDim2.fromScale(if i == 13 then 0.5 else 0.19 + 0.31 * x, 0.13 + 0.185 * y), ZIndex = 5, Stroke = 0.13, MaxText = 110 })
				l:SetAttribute("Rarity", rarity)
				if not wired then
					TierMoments.Word(l, rarity)
				end
			end
			if wired then
				game_("names")
			end
		end
	elseif a[1] == "cam" then
		p:SetAttribute("QATierPlot", plot)
		if a[3] == "near" then
			view = function(t)
				return CFrame.lookAt(f * (CFrame.Angles(0, 0.38 * math.sin(t * 0.55), 0) * Vector3.new(3, 14 + 2.5 * math.sin(t * 0.4), -31)), f * Vector3.new(0, 1, -1))
			end
		elseif a[3] == "far" then
			view = CFrame.lookAt(f * Vector3.new(-6, 26, -62), f * Vector3.new(0, 3, 0))
		elseif a[3] == "above" then
			view = CFrame.lookAt(f * Vector3.new(0, 36, -9), f * Vector3.new(0, 2, -0.5))
		elseif a[3] == "eye" then -- a player who stands at the fence
			view = function(t)
				return CFrame.lookAt(f * Vector3.new(5 * math.sin(t * 0.4), 7.5, -25), f * Vector3.new(0, 3, 0))
			end
		elseif a[3] == "hub" then -- a player who stands near the launch pad
			view = CFrame.lookAt(f * Vector3.new(0, 9, -86), f * Vector3.new(0, 24, 0))
		else
			view = nil
			cam.CameraType = Enum.CameraType.Custom
		end
	elseif a[1] == "arrive" then
		if wired then
			game_("arrive:" .. plot .. ":" .. a[2])
		else
			TierAura.Arrive(plot, a[2])
		end
	elseif a[1] == "income" and wired then
		game_("income:" .. a[2] .. ":" .. a[3])
	elseif a[1] == "income" then
		for _, r in p.PlayerGui:GetDescendants() do
			if r.Name == "Stardust" and r:IsA("GuiObject") and r.Parent.Name == "Currency" then
				TierMoments.Income(r, a[2], a[3])
			end
		end
	elseif a[1] == "window" and wired then -- picked as by a tap: a tile of that species must be in the bag
		p:SetAttribute("QAPetSelect", "none")
		p:SetAttribute("QAPetSelect", a[3])
	elseif a[1] == "window" then
		for _, b in p.PlayerGui:GetDescendants() do
			if b.Name == "Body" and b.Parent.Name == "Panel" and b:FindFirstChild("GridBg") then
				local tile
				for _, t in b.GridBg:GetDescendants() do
					if t.Name == "Tile" and (not tile or t.AbsolutePosition.X + t.AbsolutePosition.Y < tile.AbsolutePosition.X + tile.AbsolutePosition.Y) then
						tile = t
					end
				end
				TierMoments.Window(b, a[2], a[3], tile)
			end
		end
	end
end
p:GetAttributeChangedSignal("QATierDo"):Connect(function()
	local ok, e = pcall(run, p:GetAttribute("QATierDo"))
	if not ok then
		warn("[pens_stage] " .. tostring(e))
	end
end)
return "PENS watching " .. #pens:GetChildren() .. " pets, me at pen " .. tostring(p:GetAttribute("AssignedPlotIndex"))
