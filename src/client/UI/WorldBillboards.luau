--!nocheck
-- WorldBillboards (S5, Wave 1; CONTRACTS 11b). S3 builds a BillboardGui "Sign" (TextLabels Title / Sub) on every
-- station and pedestal; this fills them at 2 Hz (only signs within 120 studs of the camera, only when a value
-- changes): pedestal = pet name in rarity colour + "GIANT x2.5 - GOLDEN x2" + green "+N/s" (owned empty "FREE SPACE", owned locked "LOCKED", other
-- players' empty / locked pedestals hidden), plot banner = owner name + plot income, WingShop = next wing + cost,
-- own training pinwheel (Day 15) = "+N / FLAP", training sign board (Day 19) = "WING WORKSHOP" and, on its owner's
-- client, the wind level, the pay of a flap and the upgrade's price pill (lime / red / MAXED),
-- DailyChest = timer or "READY!", Index = found count. ProximityPromptService.PromptTriggered opens the matching screen or
-- buys the Training upgrade. Pedestal income is read from the pedestal Part attribute IncomePerSec (live, ~1/s), never
-- from the PlotSlots snapshot.
-- Day 17 (owner: "Pets shouldnt automatically go into the pen, players should add it themselves"): each of the player's
-- own unlocked pen spaces gets a client-only "PenPrompt": ADD A PET opens the Pets screen to pick a pet for that space
-- (args.PlaceSlot), REMOVE PET opens it on the pet standing there, whose card has REMOVE FROM PEN. Off while training.
-- Day 16 (owner: copy Snipe for Baddies' signs): the fence board reads "STILL AIR > BREEZE" on its pale blue face (yellow
-- ">", green next name, Snipe's pill colours), station titles get an outline in a deep shade of their own colour, the
-- plot banner shows its owner's round headshot, and a pen pet's sign hides while it is ghosted for its training owner.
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
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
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

local STATION_NAMES = { WingShop = true, DailyChest = true, LaunchPad = true, Index = true, SkyTree = true }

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

-- an icon that hugs the left edge of a centred label's text (cx, w = the label's centre and width in the sign's scale).
-- TextBounds follows a text change a frame late; the next 2 Hz pass settles it.
local function hugIcon(sign, icon, label, cx, w, y)
	local px = label.AbsoluteSize.X
	if icon and px > 0 then
		local left = cx - w * (label.TextBounds.X / px) / 2
		icon.Position = UDim2.fromScale(left - (icon.AbsoluteSize.X / math.max(sign.AbsoluteSize.X, 1)) * 0.55, y)
	end
end

-- Day 15: the training sign in front of the pen. Day 19 (owner: "Make the sign for the training look better"): a station
-- sign in the hub pavilions' language (WorldBuilder/Plots: a board in the plot colour in a gold frame under a striped
-- awning). The board reads "WING WORKSHOP" (the station, board v2-07); on its owner's client, under it, the wind level and the next one ("BREEZE >
-- GUST": yellow ">", green next name), what one flap pays now and after the upgrade beside the Wing Power icon, and the
-- upgrade's price as a pill (lime = affordable, red = not yet, grey = maxed). Everybody else sees the heading, the
-- owner's wind level and the big icon. The baked Title / Sub labels are re-laid once: Title stays the level line
-- (tools/offer_probe.py reads it), the heading is a label of its own.
local INK = C.White
local PILL = { Buy = Color3.fromRGB(76, 224, 46), Short = Color3.fromRGB(215, 20, 45), Max = Color3.fromRGB(130, 132, 148) } -- LOCK_GUIDE's lime
local BOARD_PAY = { 0.57, 0.78, 0.585 } -- the pay line: centre x, width, centre y
local function boardParts(sign)
	local pill = sign:FindFirstChild("Pill")
	if pill then
		return pill, sign:FindFirstChild("Icon")
	end
	for name, at in { Title = { 0.5, 0.37, 0.94, 0.19 }, Sub = { BOARD_PAY[1], BOARD_PAY[3], BOARD_PAY[2], 0.15 } } do
		local lbl = sign:FindFirstChild(name)
		if lbl then
			lbl.Position, lbl.Size = UDim2.fromScale(at[1], at[2]), UDim2.fromScale(at[3], at[4])
			lbl.RichText = true -- the ">" and what comes after it take their own colours
		end
	end
	UITheme.label(sign, { Name = "Head", Text = "WING WORKSHOP", Size = UDim2.fromScale(0.94, 0.21), Position = UDim2.fromScale(0.5, 0.145), Stroke = 0.12 })
	local icon = UITheme.icon(sign, "icon_wingpower", { Name = "Icon", Size = UDim2.fromScale(0.4, 0.4), Position = UDim2.fromScale(0.5, 0.74), ZIndex = 3 })
	pill = UITheme.frame(sign, { Name = "Pill", Size = UDim2.fromScale(0.7, 0.24), Position = UDim2.fromScale(0.5, 0.835), Color = PILL.Buy, Visible = false })
	UITheme.corner(pill, 0.5)
	UITheme.stroke(pill, 0.05, C.Black, Enum.ApplyStrokeMode.Border)
	UITheme.gloss(pill, 0.25)
	UITheme.icon(pill, "icon_cash", { Name = "Icon", Size = UDim2.fromScale(0.26, 0.86), Position = UDim2.fromScale(0.17, 0.5), ZIndex = 3 })
	UITheme.label(pill, { Name = "Price", Text = "", Size = UDim2.fromScale(0.64, 0.74), Position = UDim2.fromScale(0.61, 0.5), ZIndex = 4, Stroke = 0.12 })
	return pill, icon
end

local function setBoard(sign, owned)
	if not sign.Enabled then
		sign.Enabled = true
	end
	local pill, wing = boardParts(sign)
	local title, sub = sign:FindFirstChild("Title"), sign:FindFirstChild("Sub")
	local names = ShopConfig.Training.Names
	if pill.Visible ~= owned then -- the icon: small beside the pay line for the owner, big under the level for everybody else
		pill.Visible = owned
		wing.Size = if owned then UDim2.fromScale(0.16, 0.16) else UDim2.fromScale(0.4, 0.4)
		wing.Position = UDim2.fromScale(0.5, 0.74)
	end
	if not owned then
		local plot = sign:FindFirstAncestorOfClass("Model")
		local taken = plot ~= nil and (tonumber(plot:GetAttribute("OwnerUserId")) or 0) ~= 0
		setLabel(title, if taken then string.upper(names[(tonumber(plot:GetAttribute("TrainLevel")) or 0) + 1] or "") else "", INK)
		setLabel(sub, "", INK)
		return
	end
	local value, n, cost, nextValue = ShopConfig.LadderValue("Training", Kit.Profile().Levels)
	local flap = Kit.trainRate() * ShopConfig.Training.FlapPay -- Wing Power a flap at Lift x1
	local icon, price = pill:FindFirstChild("Icon"), pill:FindFirstChild("Price")
	if not cost or not nextValue then
		setLabel(title, string.upper(names[n + 1] or ""), INK)
		setLabel(sub, string.format('<font color="#33C2FF">+%s</font> / FLAP', num(flap)), INK)
		pill.BackgroundColor3 = PILL.Max
		icon.Visible = false
		price.Position, price.Size = UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.86, 0.74)
		setLabel(price, "MAXED", C.White)
	else
		-- Day 16: Snipe's "REEF > PEARL": the ">" yellow and the next level green (RichText, so ">" is escaped)
		setLabel(title, string.upper(names[n + 1] or "") .. ' <font color="#FFE65A">&gt;</font> <font color="#9CFF4A">' .. string.upper(names[n + 2] or "") .. "</font>", INK)
		setLabel(sub, string.format('<font color="#33C2FF">+%s</font> <font color="#FFE65A">&gt;</font> <font color="#9CFF4A">+%s</font> / FLAP', num(flap), num(flap * nextValue / value)), INK)
		pill.BackgroundColor3 = if Kit.Num("Stardust", 0) >= cost then PILL.Buy else PILL.Short
		icon.Visible = true
		price.Position, price.Size = UDim2.fromScale(0.61, 0.5), UDim2.fromScale(0.64, 0.74)
		setLabel(price, UITheme.fmtShort(cost), C.White)
	end
	hugIcon(sign, wing, sub, BOARD_PAY[1], BOARD_PAY[2], BOARD_PAY[3])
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
		color = sdef.Pair[2]
	end
	if mdef and mut ~= "None" then
		table.insert(parts, string.upper(PetsConfig.MutLabel(mut)) .. " x" .. num(mdef.IncomeMult))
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

-- Day 15: station names in Snipe's style ("Gun Shop" in a bright gradient with a dark outline). Once per sign: the
-- title's colour stays white so the gradient shows true.
local TITLE_TINT = {
	WingShop = { Color3.fromRGB(190, 246, 255), Color3.fromRGB(40, 165, 245) },
	LaunchPad = { Color3.fromRGB(255, 244, 140), Color3.fromRGB(255, 165, 35) },
	DailyChest = { Color3.fromRGB(255, 214, 240), Color3.fromRGB(255, 70, 165) },
	Index = { Color3.fromRGB(235, 210, 255), Color3.fromRGB(160, 90, 245) },
	SkyTree = { Color3.fromRGB(205, 255, 170), Color3.fromRGB(55, 190, 80) }, -- Day 23: leaf green, as the hut's pen bough
}
local function tintTitle(sign, info)
	local pair = TITLE_TINT[info.Kind]
	local title = pair and sign:FindFirstChild("Title", true)
	if title and not title:FindFirstChildOfClass("UIGradient") then
		local g = Instance.new("UIGradient")
		g.Color = ColorSequence.new(pair[1], pair[2])
		g.Rotation = 90
		g.Parent = title
		-- Day 16: Snipe's "Gun Shop" outline is a deep shade of the title's own colour, not black; the bigger Hub signs
		-- (16-17 studs) let the text grow past the old 60 / 40 px caps
		local st = title:FindFirstChildOfClass("UIStroke")
		if st then
			st.Color = UITheme.shade(pair[2], -0.62)
		end
		local lim = title:FindFirstChildOfClass("UITextSizeConstraint")
		if lim then
			lim.MaxTextSize = 110
		end
		local sub = sign:FindFirstChild("Sub", true)
		local subLim = sub and sub:FindFirstChildOfClass("UITextSizeConstraint")
		if subLim then
			subLim.MaxTextSize = 64
		end
	end
end

-- Day 15: Snipe's "+5 (icon) / shot" over its dummy: the Wing Power icon, the number in cyan, "/ FLAP" in white, one line.
-- Day 19: TFA-19's "+137M XP / rep": the sign is twice as big (Plots), the outline is the POWER counter's deep blue
-- and the text may grow to 110 px up close (the baked cap was 60)
local function trainSign(sign, text)
	local title, sub = sign:FindFirstChild("Title"), sign:FindFirstChild("Sub")
	if not title then
		return
	end
	if not title.RichText then
		title.RichText = true
		title.Position, title.Size = UDim2.fromScale(0.56, 0.5), UDim2.fromScale(0.86, 0.92)
		if sub then
			sub.Visible = false
		end
		local st, lim = title:FindFirstChildOfClass("UIStroke"), title:FindFirstChildOfClass("UITextSizeConstraint")
		if st then
			st.Color = Color3.fromRGB(8, 14, 40)
		end
		if lim then
			lim.MaxTextSize = 110
		end
		UITheme.icon(sign, "icon_wingpower", { Name = "Icon", Size = UDim2.fromScale(0.2, 0.72), Position = UDim2.fromScale(0.15, 0.5), ZIndex = 3 })
	end
	setLabel(title, text, C.White)
	hugIcon(sign, sign:FindFirstChild("Icon"), title, 0.56, 0.86, 0.5)
end

-- Day 16: Snipe's plot wall shows its owner's round headshot in a gold ring beside the name (B_739). One fetch per user;
-- the picture fills in on a later tick.
local thumbs = {} -- userId -> image | false while fetching | "" when it failed
local function headshot(userId)
	local t = thumbs[userId]
	if t == nil then
		thumbs[userId] = false
		task.spawn(function()
			local ok, img = pcall(Players.GetUserThumbnailAsync, Players, userId, Enum.ThumbnailType.HeadShot, Enum.ThumbnailSize.Size150x150)
			thumbs[userId] = if ok and type(img) == "string" then img else ""
		end)
	end
	return if type(t) == "string" and t ~= "" then t else nil
end

local function bannerFace(sign, userId)
	local face = sign:FindFirstChild("Face")
	if not face then
		face = Instance.new("ImageLabel")
		face.Name = "Face"
		face.AnchorPoint = Vector2.new(0.5, 0.5)
		face.Position = UDim2.fromScale(0.12, 0.5)
		face.Size = UDim2.fromScale(0.22, 0.88)
		face.BackgroundColor3 = C.Charcoal
		face.BorderSizePixel = 0
		face.Image = ""
		UITheme.aspect(face, 1)
		UITheme.corner(face, 0.5)
		UITheme.stroke(face, 0.06, C.Gold, Enum.ApplyStrokeMode.Border)
		face.Parent = sign
	end
	local on = userId ~= nil
	face.Visible = on
	local img = on and headshot(userId)
	if img and face.Image ~= img then
		face.Image = img
	end
	local x, w = if on then 0.61 else 0.5, if on then 0.76 else 1 -- the name and income move right of the face
	for _, name in { "Title", "Sub" } do
		local l = sign:FindFirstChild(name)
		if l and l.Position.X.Scale ~= x then
			l.Position = UDim2.new(x, 0, l.Position.Y.Scale, l.Position.Y.Offset)
			l.Size = UDim2.new(w, 0, l.Size.Y.Scale, l.Size.Y.Offset)
		end
	end
end

local ghostWatched = setmetatable({}, { __mode = "k" }) -- pedestal signs already listening to their pedestal's Ghost

-- Day 17: the local prompt on one own pen space (made, retitled or removed from the 2 Hz sign pass). Short reach so the
-- nests along the fences do not all call out at once; the closest prompt wins (ProximityPrompt OnePerButton).
local function penPrompt(ped, on, filled)
	local pr = ped:FindFirstChild("PenPrompt")
	if not on then
		if pr then
			pr:Destroy()
		end
		return
	end
	if not pr then
		pr = Instance.new("ProximityPrompt")
		pr.Name = "PenPrompt"
		pr.HoldDuration = 0
		pr.MaxActivationDistance = 7
		pr.RequiresLineOfSight = false
		pr.Style = Enum.ProximityPromptStyle.Custom -- PromptUI draws it (touch: "TAP TO ADD A PET!")
		pr:SetAttribute("Station", "PenSlot")
		pr.Parent = ped
	end
	local text = if filled then "REMOVE PET" else "ADD A PET"
	if pr.ActionText ~= text then
		pr.ActionText = text
	end
end

local function openPen(ped)
	local k = tonumber(ped and ped:GetAttribute("Slot"))
	local slots = Kit.Profile().PlotSlots
	local rec = if k and type(slots) == "table" then slots[k] else nil
	local uid = if type(rec) == "table" and type(rec.PetUid) == "string" then rec.PetUid else ""
	if uid ~= "" then
		opts.OpenScreen("Pets", { Select = uid })
	else
		opts.OpenScreen("Pets", { PlaceSlot = k })
	end
end

local function updateSign(sign, info, now)
	local lp = Players.LocalPlayer
	local profile = if ctxRef then ctxRef.State.Profile else {}
	local kind = info.Kind
	tintTitle(sign, info)
	if kind == "Pedestal" then
		local ped = info.Part
		local owned = info.Plot ~= nil and info.Plot == myPlot()
		local species = ped:GetAttribute("PetSpecies") or ""
		local before = info.PlotModel:FindFirstChild("Pedestal_" .. (info.Slot - 1)) -- only the first free and the first locked nest say so
		-- Day 16: PetVisualController ghosts a pen pet that stands in its training owner's shot; its sign goes with it
		local shown = ped:GetAttribute("Ghost") ~= true
		if not ghostWatched[sign] then
			ghostWatched[sign] = true
			ped:GetAttributeChangedSignal("Ghost"):Connect(function()
				local cur = signs[sign]
				if cur and sign.Parent then
					pcall(updateSign, sign, cur, workspace:GetServerTimeNow())
				end
			end)
		end
		-- EMPTY / LOCKED hints show only up close: ten of them at the full sign distance overlapped each other
		info.Far = info.Far or sign.MaxDistance
		local far = if species ~= "" and ped:GetAttribute("Unlocked") ~= false then math.min(info.Far, 40) else NEAR_HINT -- ten moving labels at full range crowd the plot
		if sign.MaxDistance ~= far then
			sign.MaxDistance = far
		end
		penPrompt(ped, owned and ped:GetAttribute("Unlocked") == true and lp:GetAttribute("Training") ~= true, species ~= "")
		if ped:GetAttribute("Unlocked") == false then
			setSign(sign, shown and owned and (before == nil or before:GetAttribute("Unlocked") ~= false), "LOCKED", GREY, "Buy pen space in the Shop", GREY)
		elseif species == "" then
			setSign(sign, shown and owned and (before == nil or (before:GetAttribute("PetSpecies") or "") ~= ""), "FREE SPACE", GREY, "Walk up to add a pet", C.White)
		else
			local def = PetsConfig.Get(species)
			local rarity = ped:GetAttribute("PetRarity") or (def and def.Rarity)
			local rc = (PetsConfig.Rarities[rarity] and PetsConfig.Rarities[rarity].Color) or C.White
			local oneIn = tonumber(ped:GetAttribute("PetOneIn")) or 0
			setSign(sign, shown, (def and def.Name) or species, rc, "+" .. num(ped:GetAttribute("IncomePerSec")) .. "/s"
				.. (if oneIn > 0 then "  1 in " .. LuckMath.FormatOneIn(LuckMath.ShownOneIn(oneIn, { SpeciesId = species, Rarity = rarity, SizeTier = ped:GetAttribute("PetSize"), MutMod = ped:GetAttribute("PetMut") })) else ""), C.Cash)
		end
		setTags(sign, info, ped)
	elseif kind == "Banner" then
		local pm = info.PlotModel
		local ownerId = tonumber(pm:GetAttribute("OwnerUserId")) or 0
		bannerFace(sign, if ownerId ~= 0 then ownerId else nil)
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
			-- Day 15: the shop's name stays big like Snipe's "Gun Shop"; the next wings and their price go under it
			setSign(sign, true, "WING SHOP", C.White, string.upper(nextWing.Name) .. "  $" .. UITheme.fmtShort(nextWing.Cost), if stardust >= nextWing.Cost then C.Cash else C.Gold)
		else
			setSign(sign, true, "WING SHOP", C.White, "ALL WINGS OWNED!", C.Gold)
		end
	elseif kind == "Train" then -- over the owner's training pinwheel, Snipe's "+5 / shot": theirs only, not over the minigame
		local on = info.Plot == myPlot() and lp:GetAttribute("Training") ~= true
		if sign.Enabled ~= on then
			sign.Enabled = on
		end
		if on then
			trainSign(sign, string.format('<font color="#33C2FF">+%s</font> / FLAP', num(Kit.trainRate() * ShopConfig.Training.FlapPay)))
		end
	elseif kind == "TrainBoard" then -- the training station's sign board: the upgrade on its owner's client only
		setBoard(sign, info.Plot == myPlot())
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
	elseif kind == "SkyTree" then -- Day 23: the upgrade hut; how many upgrades the player can buy right now
		local ok, sky = pcall(require, script.Parent:FindFirstChild("SkyTreeScreen"))
		local ready, left = 0, 1
		if ok and sky.Ready then
			ready, left = sky.Ready(profile.Levels, tonumber(lp:GetAttribute("Stardust")) or 0)
		end
		if left == 0 then
			setSign(sign, true, "SKY TREE", C.White, "ALL MAXED!", C.Gold)
		elseif ready > 0 then
			setSign(sign, true, "SKY TREE", C.White, ready .. (if ready == 1 then " UPGRADE READY!" else " UPGRADES READY!"), C.Cash)
		else
			setSign(sign, true, "SKY TREE", C.White, "Upgrades!", C.White)
		end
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
		if player == lp and prompt.Name == "PenPrompt" and opts.OpenScreen then
			openPen(prompt.Parent)
			return
		end
		if player ~= lp or prompt.Name ~= "Prompt" then
			return
		end
		local station = prompt:GetAttribute("Station")
		local open = opts.OpenScreen
		if station == "WingShop" and open then
			open("Wings")
		elseif station == "TrainUpgrade" and open then
			open("Workshop") -- Wing Workshop: the station's prompt opens its screen (Tailwind is bought in the Sky Tree)
		elseif station == "SkyTree" and open then
			-- Day 23: the Sky Tree's short arrival scene, then its screen (SkyTreeScreen.Arrive)
			local ok, sky = pcall(require, script.Parent:FindFirstChild("SkyTreeScreen"))
			if ok and sky.Arrive then
				sky.Arrive(ctxRef, open)
			else
				open("SkyTree")
			end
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
