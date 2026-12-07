--!nocheck
-- WorldBillboards (S5, Wave 1; CONTRACTS 11b). S3 builds a BillboardGui "Sign" (TextLabels Title / Sub) on every
-- station and pedestal; this fills them at 2 Hz (only signs within 120 studs of the camera, only when a value
-- changes): pedestal = pet name in rarity colour + green "+N/s" (owned empty "EMPTY", owned locked "LOCKED", other
-- players' empty / locked pedestals hidden), plot banner = owner name + plot income, WingShop = next wing + cost,
-- Shrine = "TRAIN +N/s", DailyChest = timer or "READY!", Egg = price (or the section to reach first), Index = found
-- count. ProximityPromptService.PromptTriggered opens the matching screen (placeholders in Wave 1) or toggles Train,
-- and other players' pedestal prompts are disabled locally. Pedestal income is read from the pedestal Part
-- attributes IncomePerSec / Pending (live, ~1/s), never from the PlotSlots snapshot.
-- Wave 3: the LAUNCH PAD sign hides while LocalPlayer ActiveState is not "Hub" (or the client is already launching),
-- so the camera never flies through it at take-off; attribute / signal listeners, no per-frame work.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ProximityPromptService = game:GetService("ProximityPromptService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))

local WorldBillboards = {}

local C = UITheme.Colors
local GREY = Color3.fromRGB(170, 178, 192)
local RANGE = 120

local ctxRef = nil
local opts = {}
local signs = {} -- BillboardGui -> info { Kind, Plot, Slot, ZoneId, Part, PlotModel } (false = not classified yet)
local prompts = {} -- ProximityPrompt -> true
local started = false
local AWAY = { Launching = true, Flying = true, Diving = true, Revealing = true } -- client FlightStates off the pad

-- the LAUNCH PAD sign shows only while the player stands in the hub
local function padSignOn()
	local st = Players.LocalPlayer:GetAttribute("ActiveState")
	local fs = ctxRef and ctxRef.State and ctxRef.State.FlightState
	return (st == nil or st == "Hub") and not AWAY[fs]
end

local function eggCost(zoneId)
	for _, e in ShopConfig.Eggs do
		if e.ZoneId == zoneId then
			return e.Cost
		end
	end
	return nil
end

-- 1.5 -> "1.5", 4 -> "4", 1234 -> "1.2K"
local function num(v)
	v = tonumber(v) or 0
	if math.abs(v) >= 100 then
		return UITheme.fmtShort(v)
	end
	local s = string.format("%.1f", v)
	s = string.gsub(s, "%.0$", "")
	return s
end

local function partOf(sign)
	local a = sign.Adornee
	if a and a:IsA("BasePart") then
		return a
	end
	local p = sign.Parent
	if p and p:IsA("BasePart") then
		return p
	end
	if p and p:IsA("Model") then
		return p.PrimaryPart or p:FindFirstChildWhichIsA("BasePart")
	end
	if p and p:IsA("Attachment") then
		return p.Parent
	end
	return nil
end

local STATION_NAMES = { WingShop = true, Shrine = true, DailyChest = true, LaunchPad = true, Index = true }

local function classify(sign)
	local node = sign.Parent
	local pedestal, egg, plot, banner, station = nil, nil, nil, false, nil
	while node and node ~= workspace do
		local n = node.Name
		if not pedestal and string.match(n, "^Pedestal_%d+$") then
			pedestal = node
		elseif not egg and string.match(n, "^Egg_%d+$") then
			egg = node
		elseif not plot and string.match(n, "^Plot_%d+$") then
			plot = node
		elseif n == "Banner" then
			banner = true
		end
		if not station then
			local pr = node:FindFirstChild("Prompt")
			if pr and pr:IsA("ProximityPrompt") and pr:GetAttribute("Station") then
				station = pr:GetAttribute("Station")
			elseif STATION_NAMES[n] then
				station = n
			end
		end
		node = node.Parent
	end
	local plotIndex = plot and tonumber(string.match(plot.Name, "%d+"))
	if pedestal then
		return { Kind = "Pedestal", Plot = plotIndex, Slot = tonumber(string.match(pedestal.Name, "%d+")), Part = pedestal, PlotModel = plot }
	elseif banner and plot then
		return { Kind = "Banner", Plot = plotIndex, PlotModel = plot }
	elseif egg then
		return { Kind = "Egg", ZoneId = tonumber(string.match(egg.Name, "%d+")) }
	elseif station and station ~= "Pedestal" and station ~= "Egg" then
		return { Kind = station }
	end
	return nil
end

local function setLabel(lbl, text, color)
	if not lbl then
		return
	end
	if lbl.Text ~= text then
		lbl.Text = text
	end
	if color and lbl.TextColor3 ~= color then
		lbl.TextColor3 = color
	end
end

local function setSign(sign, on, title, titleColor, sub, subColor)
	if sign.Enabled ~= on then
		sign.Enabled = on
	end
	if not on then
		return
	end
	setLabel(sign:FindFirstChild("Title", true), title, titleColor or C.White)
	setLabel(sign:FindFirstChild("Sub", true), sub, subColor or C.White)
end

local function myPlot()
	return tonumber(Players.LocalPlayer:GetAttribute("AssignedPlotIndex"))
end

local function plotIncome(plotModel)
	local total = 0
	for _, d in plotModel:GetChildren() do
		if string.match(d.Name, "^Pedestal_%d+$") then
			total += tonumber(d:GetAttribute("IncomePerSec")) or 0
		end
	end
	return total
end

local function updateSign(sign, info, now)
	local lp = Players.LocalPlayer
	local profile = if ctxRef then ctxRef.State.Profile else {}
	local kind = info.Kind
	if kind == "Pedestal" then
		local ped = info.Part
		local owned = info.Plot ~= nil and info.Plot == myPlot()
		local species = ped:GetAttribute("PetSpecies") or ""
		if ped:GetAttribute("Unlocked") == false then
			setSign(sign, owned, "LOCKED", GREY, "Unlock more in the Shop", GREY)
		elseif species == "" then
			setSign(sign, owned, "EMPTY", GREY, "Place a pet here", C.White)
		else
			local def = PetsConfig.Get(species)
			local rarity = ped:GetAttribute("PetRarity") or (def and def.Rarity)
			local rc = (PetsConfig.Rarities[rarity] and PetsConfig.Rarities[rarity].Color) or C.White
			local mut = ped:GetAttribute("PetMut")
			local name = (def and def.Name) or species
			if type(mut) == "string" and mut ~= "" and mut ~= "None" then
				name = mut .. " " .. name
			end
			local sub = "+" .. num(ped:GetAttribute("IncomePerSec")) .. "/s"
			local pending = tonumber(ped:GetAttribute("Pending")) or 0
			if owned and pending >= 1 then
				sub ..= "  •  " .. UITheme.fmtShort(pending)
			end
			setSign(sign, true, name, rc, sub, C.Cash)
		end
	elseif kind == "Banner" then
		local pm = info.PlotModel
		local ownerId = tonumber(pm:GetAttribute("OwnerUserId")) or 0
		if ownerId == 0 then
			setSign(sign, true, "FREE PLOT", GREY, "", C.White)
		else
			local owner = pm:GetAttribute("OwnerName") or "Player"
			local title = if ownerId == lp.UserId then "YOUR BASE" else tostring(owner)
			setSign(sign, true, title, if ownerId == lp.UserId then C.Gold else C.White, "+" .. num(plotIncome(pm)) .. "/s", C.Cash)
		end
	elseif kind == "WingShop" then
		local tier = tonumber(lp:GetAttribute("WingTier")) or 1
		local nextWing = WingsConfig.List[tier + 1]
		if nextWing then
			local stardust = tonumber(lp:GetAttribute("Stardust")) or 0
			setSign(sign, true, string.upper(nextWing.Name), C.White, UITheme.fmtShort(nextWing.Cost) .. " Stardust", if stardust >= nextWing.Cost then C.Cash else C.Gold)
		else
			setSign(sign, true, "WING SHOP", C.White, "ALL WINGS OWNED!", C.Gold)
		end
	elseif kind == "Shrine" then
		local wing = WingsConfig.List[math.clamp(tonumber(lp:GetAttribute("EquippedWingTier")) or 1, 1, #WingsConfig.List)]
		local od = if (tonumber(lp:GetAttribute("OverdriveRemaining")) or 0) > 0 then EventsConfig.Overdrive.WingPowerMult else 1
		local rate = "+" .. num(wing.WingPowerMult * od) .. "/s"
		if lp:GetAttribute("Training") == true then
			setSign(sign, true, "TRAINING SHRINE", C.White, "TRAINING " .. rate, C.EquippedLime)
		else
			setSign(sign, true, "TRAINING SHRINE", C.White, "TRAIN " .. rate, C.Cyan)
		end
	elseif kind == "DailyChest" then
		local last = tonumber(profile.LastDailyClaimUnix) or 0
		local left = last + EventsConfig.Daily.CooldownHours * 3600 - now
		if last <= 0 or left <= 0 then
			setSign(sign, true, "DAILY GIFT", C.White, "READY!", C.Cash)
		else
			setSign(sign, true, "DAILY GIFT", C.White, "in " .. UITheme.fmtDuration(left), C.White)
		end
	elseif kind == "Egg" then
		local z = ZonesConfig.Get(info.ZoneId or 0)
		local cost = eggCost(info.ZoneId)
		if z and cost then
			local claimed = type(profile.ClaimedMilestones) == "table" and profile.ClaimedMilestones[tostring(z.Id)]
			if claimed then
				setSign(sign, true, z.ShortName .. " EGG", C.White, UITheme.fmtShort(cost) .. " Stardust", C.Gold)
			else
				setSign(sign, true, z.ShortName .. " EGG", C.White, "Reach " .. z.Name .. " first", GREY)
			end
		end
	elseif kind == "Index" then
		local found = 0
		if type(profile.UnlockedIndexIds) == "table" then
			for _ in profile.UnlockedIndexIds do
				found += 1
			end
		end
		setSign(sign, true, "PET INDEX", C.White, string.format("%d / %d found", found, #PetsConfig.List), C.Cyan)
	elseif kind == "LaunchPad" then
		setSign(sign, padSignOn(), "LAUNCH PAD", C.White, "Step on to fly!", C.Cyan)
	end
end

local function refreshPadSigns()
	local on = padSignOn()
	for sign, info in signs do
		if info and info.Kind == "LaunchPad" and sign.Parent then
			if on then
				setSign(sign, true, "LAUNCH PAD", C.White, "Step on to fly!", C.Cyan)
			elseif sign.Enabled then
				sign.Enabled = false
			end
		end
	end
end

local function applyPrompt(prompt)
	if prompt:GetAttribute("Station") ~= "Pedestal" then
		return
	end
	local pi = tonumber(prompt:GetAttribute("PlotIndex"))
	if not pi then
		local plot = prompt:FindFirstAncestorWhichIsA("Model")
		while plot and not string.match(plot.Name, "^Plot_%d+$") do
			plot = plot.Parent
		end
		pi = plot and tonumber(string.match(plot.Name, "%d+"))
	end
	local mine = myPlot()
	local on = pi ~= nil and mine ~= nil and pi == mine
	if prompt.Enabled ~= on then
		prompt.Enabled = on
	end
end

local function consider(d)
	if d:IsA("BillboardGui") and d.Name == "Sign" then
		signs[d] = classify(d) or false
	elseif d:IsA("ProximityPrompt") and d.Name == "Prompt" then
		prompts[d] = true
		applyPrompt(d)
	end
end

local function forget(d)
	signs[d] = nil
	prompts[d] = nil
end

local watched = setmetatable({}, { __mode = "k" })

-- a root that streams out and back in is the same instance with its connections still live, so watch it once
local function watchRoot(root)
	if watched[root] then
		return
	end
	watched[root] = true
	for _, d in root:GetDescendants() do
		consider(d)
	end
	root.DescendantAdded:Connect(consider)
	root.DescendantRemoving:Connect(forget)
end

function WorldBillboards.Tick()
	local now = workspace:GetServerTimeNow()
	local cam = workspace.CurrentCamera
	local camPos = cam and cam.CFrame.Position
	for sign, info in signs do
		if not sign.Parent then
			signs[sign] = nil
		else
			if info == false then -- the Prompt / parent may have streamed in after the Sign
				info = classify(sign) or false
				signs[sign] = info
			end
			if info then
				local part = partOf(sign)
				if not (camPos and part and part:IsA("BasePart") and (part.Position - camPos).Magnitude > RANGE) then
					local ok, err = pcall(updateSign, sign, info, now)
					if not ok then
						warn("[WorldBillboards] " .. sign:GetFullName() .. ": " .. tostring(err))
						signs[sign] = false
					end
				end
			end
		end
	end
	for prompt in prompts do
		if prompt.Parent then
			applyPrompt(prompt)
		else
			prompts[prompt] = nil
		end
	end
end

-- ctx = ClientBootstrap ctx; o = { OpenScreen = fn(name, args), HubAction = fn(action, payload) }
function WorldBillboards.Init(ctx, o)
	ctxRef = ctx
	opts = o or {}
	local lp = Players.LocalPlayer
	for _, name in { "HubIsland", "Plots" } do
		local root = workspace:FindFirstChild(name)
		if root then
			watchRoot(root)
		end
	end
	workspace.ChildAdded:Connect(function(child)
		if child.Name == "HubIsland" or child.Name == "Plots" then
			watchRoot(child)
		end
	end)
	lp:GetAttributeChangedSignal("ActiveState"):Connect(refreshPadSigns)
	if ctx and ctx.State and ctx.State.Signals then
		ctx.State.Signals.FlightStateChanged:Connect(refreshPadSigns)
	end
	lp:GetAttributeChangedSignal("AssignedPlotIndex"):Connect(function()
		for prompt in prompts do
			applyPrompt(prompt)
		end
	end)
	ProximityPromptService.PromptTriggered:Connect(function(prompt, player)
		if player ~= lp or prompt.Name ~= "Prompt" then
			return
		end
		local station = prompt:GetAttribute("Station")
		local open = opts.OpenScreen
		if station == "WingShop" and open then
			open("Wings")
		elseif station == "Shrine" and opts.HubAction then
			opts.HubAction("Train", { On = lp:GetAttribute("Training") ~= true })
		elseif station == "DailyChest" and open then
			open("Daily")
		elseif station == "Egg" and open then
			open("Egg", { ZoneId = tonumber(prompt:GetAttribute("ZoneId")) })
		elseif station == "Pedestal" and open then
			open("Pets", { Slot = tonumber(prompt:GetAttribute("Slot")), PlotIndex = tonumber(prompt:GetAttribute("PlotIndex")) })
		elseif station == "Index" and open then
			open("Index")
		end
	end)
end

-- 2 Hz refresh loop (call from Start: it yields)
function WorldBillboards.Run()
	if started then
		return
	end
	started = true
	while true do
		local ok, err = pcall(WorldBillboards.Tick)
		if not ok then
			warn("[WorldBillboards] tick failed: " .. tostring(err))
		end
		task.wait(0.5)
	end
end

return WorldBillboards
