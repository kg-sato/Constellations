--!nocheck
-- WorldBillboards (S5, Wave 1; CONTRACTS 11b). S3 builds a BillboardGui "Sign" (TextLabels Title / Sub) on every
-- station and pedestal; this fills them at 2 Hz (only signs within 120 studs of the camera, only when a value
-- changes): pedestal = pet name in rarity colour + "GIANT x2.5 - GOLDEN x2" + green "+N/s" (owned empty "FREE SPACE", owned locked "LOCKED", other
-- players' empty / locked pedestals hidden), plot banner = owner name + plot income, WingShop = next wing + cost,
-- own training pad (Day 15) = "TRAIN +N/s", own fence board = level + upgrade cost, DailyChest = timer or "READY!", Index = found
-- count. ProximityPromptService.PromptTriggered opens the matching screen or toggles Train. Pedestals have no prompt: they
-- fill themselves (Day 9, shared/PedestalPlan). Pedestal income is read from the pedestal Part attribute IncomePerSec
-- (live, ~1/s), never from the PlotSlots snapshot.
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
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))

local WorldBillboards = {}

local C = UITheme.Colors
local GREY = Color3.fromRGB(170, 178, 192)
local RANGE = 120
local NEAR_HINT = 24 -- studs from the camera within which empty / locked pedestal hints show

local ctxRef = nil
local opts = {}
local signs = {} -- BillboardGui -> info { Kind, Plot, Slot, ZoneId, Part, PlotModel } (false = not classified yet)
local started = false
local AWAY = { Aiming = true, Timing = true, Launching = true, Flying = true, Diving = true, Revealing = true } -- power / timing bars up, or off the pad

-- the LAUNCH PAD sign shows only while the player stands in the hub
local function padSignOn()
	local st = Players.LocalPlayer:GetAttribute("ActiveState")
	local fs = ctxRef and ctxRef.State and ctxRef.State.FlightState
	return (st == nil or st == "Hub") and not AWAY[fs]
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

local STATION_NAMES = { WingShop = true, DailyChest = true, LaunchPad = true, Index = true }

local function classify(sign)
	local own = sign:GetAttribute("Station")
	if own == "Train" or own == "TrainBoard" then -- Day 15: built with their kind and plot (WorldBuilder/Plots)
		return { Kind = own, Plot = tonumber(sign:GetAttribute("PlotIndex")) }
	end
	local node = sign.Parent
	local pedestal, plot, banner, station = nil, nil, false, nil
	while node and node ~= workspace do
		local n = node.Name
		if not pedestal and string.match(n, "^Pedestal_%d+$") then
			pedestal = node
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
	elseif station and station ~= "Pedestal" then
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

local function penCount(plotModel)
	local pets, open = 0, 0
	for _, d in plotModel:GetChildren() do
		if string.match(d.Name, "^Pedestal_%d+$") and d:GetAttribute("Unlocked") ~= false then
			open += 1
			pets += if (d:GetAttribute("PetSpecies") or "") ~= "" then 1 else 0
		end
	end
	return string.format("Pen %d/%d", pets, open)
end

local GIANT, COLOSSAL = Color3.fromRGB(200, 120, 255), Color3.fromRGB(255, 196, 40) -- the reveal card's size colours

-- Day 9: a third pedestal line, "GIANT x2.5 - GOLDEN x2", made on the client from the baked Sub label
local function setTags(sign, info, ped)
	local title, sub = sign:FindFirstChild("Title", true), sign:FindFirstChild("Sub", true)
	if not (title and sub) then
		return
	end
	local tags = sub.Parent:FindFirstChild("Tags")
	if not tags then
		tags = sub:Clone()
		tags.Name = "Tags"
		tags.Parent = sub.Parent
	end
	local size, mut = ped:GetAttribute("PetSize"), ped:GetAttribute("PetMut")
	local sdef, mdef = PetsConfig.Sizes[size], PetsConfig.Mutations[mut]
	local parts, color = {}, C.White
	if sdef and size ~= "Normal" then
		table.insert(parts, string.upper(size) .. " x" .. num(sdef.IncomeMult))
		color = if size == "Colossal" then COLOSSAL else GIANT
	end
	if mdef and mut ~= "None" then
		table.insert(parts, string.upper(mut) .. " x" .. num(mdef.IncomeMult))
		color = if #parts == 1 then mdef.Color else color
	end
	local on = #parts > 0 and ped:GetAttribute("PetSpecies") ~= ""
	tags.Visible = on
	setLabel(tags, table.concat(parts, " - "), color)
	if info.Tagged ~= on then
		info.Tagged = on
		for lbl, at in if on then { [title] = { 0.23, 0.46 }, [tags] = { 0.6, 0.26 }, [sub] = { 0.86, 0.26 } } else { [title] = { 0.46, 0.46 }, [sub] = { 0.84, 0.28 } } do
			lbl.AnchorPoint = Vector2.new(0.5, 0.5)
			lbl.Position, lbl.Size = UDim2.fromScale(0.5, at[1]), UDim2.fromScale(1, at[2])
		end
	end
	-- over the pet's head (the sign hangs on the pet itself, ShownTop is its height), or low over an empty nest
	local lift = if sign.Adornee ~= nil then (tonumber(ped:GetAttribute("ShownTop")) or 4) + 1.2 else 1.9
	if math.abs(sign.StudsOffset.Y - lift) > 0.05 then
		sign.StudsOffset = Vector3.new(0, lift, 0)
	end
end

local function updateSign(sign, info, now)
	local lp = Players.LocalPlayer
	local profile = if ctxRef then ctxRef.State.Profile else {}
	local kind = info.Kind
	if kind == "Pedestal" then
		local ped = info.Part
		local owned = info.Plot ~= nil and info.Plot == myPlot()
		local species = ped:GetAttribute("PetSpecies") or ""
		local before = info.PlotModel:FindFirstChild("Pedestal_" .. (info.Slot - 1)) -- only the first free and the first locked nest say so
		-- EMPTY / LOCKED hints show only up close: ten of them at the full sign distance overlapped each other
		info.Far = info.Far or sign.MaxDistance
		local far = if species ~= "" and ped:GetAttribute("Unlocked") ~= false then math.min(info.Far, 40) else NEAR_HINT -- ten moving labels at full range crowd the plot
		if sign.MaxDistance ~= far then
			sign.MaxDistance = far
		end
		if ped:GetAttribute("Unlocked") == false then
			setSign(sign, owned and (before == nil or before:GetAttribute("Unlocked") ~= false), "LOCKED", GREY, "Buy pen space in the Shop", GREY)
		elseif species == "" then
			setSign(sign, owned and (before == nil or (before:GetAttribute("PetSpecies") or "") ~= ""), "FREE SPACE", GREY, "Your next pet moves in", C.White)
		else
			local def = PetsConfig.Get(species)
			local rarity = ped:GetAttribute("PetRarity") or (def and def.Rarity)
			local rc = (PetsConfig.Rarities[rarity] and PetsConfig.Rarities[rarity].Color) or C.White
			local oneIn = tonumber(ped:GetAttribute("PetOneIn")) or 0
			setSign(sign, true, (def and def.Name) or species, rc, "+" .. num(ped:GetAttribute("IncomePerSec")) .. "/s"
				.. (if oneIn > 0 then "  1 in " .. LuckMath.FormatOneIn(oneIn) else ""), C.Cash)
		end
		setTags(sign, info, ped)
	elseif kind == "Banner" then
		local pm = info.PlotModel
		local ownerId = tonumber(pm:GetAttribute("OwnerUserId")) or 0
		if ownerId == 0 then
			setSign(sign, true, "FREE PLOT", GREY, "", C.White)
		else
			local owner = pm:GetAttribute("OwnerName") or "Player"
			local title = if ownerId == lp.UserId then "YOUR PEN" else tostring(owner)
			setSign(sign, true, title, if ownerId == lp.UserId then C.Gold else C.White, "+" .. num(plotIncome(pm)) .. "/s  -  " .. penCount(pm), C.Cash)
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
	elseif kind == "Train" then -- the sign over the owner's training pad: theirs only, and not over the minigame
		setSign(sign, info.Plot == myPlot() and lp:GetAttribute("Training") ~= true, "FLAP TRAINING", C.White, "TRAIN +" .. num(Kit.trainRate()) .. "/s", C.Cyan)
	elseif kind == "TrainBoard" then -- the upgrade board on the front fence: filled on its owner's client only
		if info.Plot ~= myPlot() then
			setSign(sign, true, "FLAP TRAINING", GREY, "", GREY)
		else
			local n, name, rate, button, _, off = Kit.trainUpgrade()
			setSign(sign, true, "LV " .. n .. " " .. name, C.White, rate .. "  -  " .. button, if off then C.Gold else C.Cash)
		end
	elseif kind == "DailyChest" then
		local last = tonumber(profile.LastDailyClaimUnix) or 0
		local left = last + EventsConfig.Daily.CooldownHours * 3600 - now
		if last <= 0 or left <= 0 then
			setSign(sign, true, "DAILY GIFT", C.White, "READY!", C.Cash)
		else
			setSign(sign, true, "DAILY GIFT", C.White, "in " .. UITheme.fmtDuration(left), C.White)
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

local function consider(d)
	if (d:IsA("BillboardGui") or d:IsA("SurfaceGui")) and d.Name == "Sign" then -- Day 15: the fence board is a SurfaceGui
		signs[d] = classify(d) or false
	end
end

local function forget(d)
	signs[d] = nil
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
end

-- ctx = ClientBootstrap ctx; o = { OpenScreen = fn(name, args), HubAction = fn(action, payload) }
function WorldBillboards.Init(ctx, o)
	ctxRef = ctx
	opts = o or {}
	require(script.Parent:WaitForChild("PromptUI")).Init() -- Day 14: the custom press-E look for every station prompt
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
	ProximityPromptService.PromptTriggered:Connect(function(prompt, player)
		if player ~= lp or prompt.Name ~= "Prompt" then
			return
		end
		local station = prompt:GetAttribute("Station")
		local open = opts.OpenScreen
		if station == "WingShop" and open then
			open("Wings")
		elseif station == "Train" and opts.HubAction then
			opts.HubAction("Train", { On = true })
		elseif station == "TrainUpgrade" and opts.HubAction then
			opts.HubAction("BuyLevel", { Key = "Training" })
		elseif station == "DailyChest" and open then
			open("Daily")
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
