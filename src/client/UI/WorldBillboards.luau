--!nocheck
-- WorldBillboards (S5, Wave 1; CONTRACTS 11b). S3 builds a BillboardGui "Sign" (TextLabels Title / Sub) on every
-- station, pen space and plot; this fills them at 2 Hz (only signs within RANGE of the camera, only when a value changes).
-- Owner, 2026-12-21: floating text only, and only what the player needs. A pet = its name in its rarity colour, "GIANT x2.5
-- - GOLDEN x2" and "$N/s"; a plot = its owner's face, name and "$N/s"; a free plot, an empty and a locked space show
-- nothing. WingShop = next wing + cost, the player's own Workshop = "+N / COIN", DailyChest = timer or "READY!", Index =
-- found count. ProximityPromptService.PromptTriggered opens the matching screen. Pet income is read from the pedestal Part
-- attribute IncomePerSec (live, ~1/s), never from the PlotSlots snapshot.
-- Owner, 2026-12-25 ("have relate to the machine in someway instead"): the windmill on the own training gate's base
-- (TrainUpgrade) sells the next level of Pen Income: its sign = what it gives + cost, its prompt names the cost and buys.
-- Day 17 (owner: "Pets shouldnt automatically go into the pen, players should add it themselves"): each of the player's
-- own unlocked pen spaces gets a client-only "PenPrompt": ADD A PET opens the Pets screen to pick a pet for that space
-- (args.PlaceSlot), REMOVE PET opens it on the pet standing there, whose card has REMOVE FROM PEN. Off while training.
-- Owner, 2026-12-23 ("Make the anme display for each of the pens Higher so its visible even with larger pets"): the owner's
-- face, name and "$N/s" hang over the tallest pet of the pen and glide there when that changes (hangBanners); one's own
-- sign is off while the camera is right in front of it.
-- Day 16 (owner: copy Snipe for Baddies' signs): station titles get an outline in a deep shade of their own colour, and a
-- pen pet's sign hides while it is ghosted for its training owner.
-- Wave 3: the LAUNCH PAD sign hides while LocalPlayer ActiveState is not "Hub" (or the client is already launching),
-- so the camera never flies through it at take-off; attribute / signal listeners, no per-frame work.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ProximityPromptService = game:GetService("ProximityPromptService")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local Sculpt = require(Shared:WaitForChild("UI"):WaitForChild("Sculpt"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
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

local STATION_NAMES = { WingShop = true, DailyChest = true, LaunchPad = true, Index = true, SkyTree = true, FrostStall = true }

local function classify(sign)
	local own = sign:GetAttribute("Station")
	if own == "Train" or own == "TrainUpgrade" then -- Day 15: built with their kind and plot (WorldBuilder/Plots)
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
	Sculpt.attach(lbl) -- the server's plain label, drawn in the title's letters
	text = UITheme.case(text)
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
		local left = cx - w * (UITheme.words(label).X / px) / 2
		icon.Position = UDim2.fromScale(left - (icon.AbsoluteSize.X / math.max(sign.AbsoluteSize.X, 1)) * 0.55, y)
	end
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
	-- over the pet's head (the sign hangs on the pet itself, ShownTop is its height over that part), or low over an empty nest
	local lift = if sign.Adornee ~= nil then (tonumber(ped:GetAttribute("ShownTop")) or 4) + 0.7 + sign.Size.Y.Scale / 2 else 1.9
	if math.abs(sign.StudsOffset.Y - lift) > 0.05 then
		sign.StudsOffset = Vector3.new(0, lift, 0)
	end
end

-- a station's name in its own colour, in the title's letters
local TITLE_PAINT = {
	WingShop = "sky",
	LaunchPad = "gold",
	DailyChest = Color3.fromRGB(255, 110, 190),
	Index = Color3.fromRGB(190, 130, 250),
	SkyTree = "cash",
	TrainUpgrade = "cash",
	FrostStall = Color3.fromRGB(140, 222, 255),
}
local function tintTitle(sign, info)
	local paint = TITLE_PAINT[info.Kind]
	local title = paint and sign:FindFirstChild("Title", true)
	if title and title:GetAttribute("SculptPaint") == nil then
		title:SetAttribute("SculptPaint", paint)
		title:SetAttribute("SculptGlow", true)
	end
end

-- Day 15: Snipe's "+5 (icon) / shot" over its dummy: the Wing Power icon, the number in cyan, "/ COIN" in white, one line.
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

-- the plot owner's round headshot over their name and $/s (TFA-19). One fetch per user; the picture fills in on a later tick.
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
		for name, at in { Title = { 0.7, 0.2 }, Sub = { 0.89, 0.17 } } do
			local l = sign:FindFirstChild(name)
			l.Position, l.Size = UDim2.fromScale(0.5, at[1]), UDim2.fromScale(1, at[2])
		end
		face = Instance.new("ImageLabel")
		face.Name = "Face"
		face.AnchorPoint = Vector2.new(0.5, 0.5)
		face.Position = UDim2.fromScale(0.5, 0.3)
		face.Size = UDim2.fromScale(1, 0.54)
		face.BackgroundColor3 = C.Charcoal
		face.BorderSizePixel = 0
		face.Image = ""
		UITheme.aspect(face, 1)
		UITheme.corner(face, 0.5)
		UITheme.stroke(face, 0.06, C.White, Enum.ApplyStrokeMode.Border)
		face.Parent = sign
	end
	local img = headshot(userId)
	if img and face.Image ~= img then
		face.Image = img
	end
end

-- the owners' signs over the pens' pets, every frame. PenTop (PetVisualController) is how high the pets reach with their
-- names: a sign glides there, and the higher it hangs, the nearer to the middle of the pen, or a giant in front of it would
-- hide it from the plaza. From the next pen the edge of the picture would cut a sign that high off: there it hangs as much
-- farther away as it takes to be in the picture. One's own is off while the camera is right in front of it
local hung = setmetatable({}, { __mode = "k" }) -- banner sign -> how far over its own part it hangs just now
local function hangBanners(dt)
	local cam = workspace.CurrentCamera
	local eye, mine = if cam then cam.CFrame.Position else Vector3.zero, myPlot()
	local calm = ctxRef and ctxRef.State and ctxRef.State.Settings and ctxRef.State.Settings.ReducedMotion == true
	for sign, up in hung do
		local info, part = signs[sign], partOf(sign)
		if info and part then
			local pcf, half = WorldConfig.PlotCFrame(info.Plot), sign.Size.Y.Scale / 2
			local own = pcf:PointToObjectSpace(part.Position)
			local want = math.max(0, (tonumber(info.PlotModel:GetAttribute("PenTop")) or 0) + 1 + half - (own.Y - WorldConfig.PLOT_TOP_Y))
			up = if calm or math.abs(want - up) < 0.02 then want else up + (want - up) * math.min(1, dt * 4)
			hung[sign] = up
			local high = math.min(1, up / 14)
			local at = pcf * Vector3.new(own.X, own.Y + up, own.Z * (1 - high))
			local flat = (at - eye) * Vector3.new(1, 0, 1)
			local far = flat.Magnitude
			local off = math.clamp(math.min((at.Y + half - eye.Y) / 0.4 - far, 1.7 * (far - 40)), 0, 20 * high)
			local to = at - part.Position + (if off > 0 then flat * (off / far) else Vector3.zero)
			if (to - sign.StudsOffsetWorldSpace).Magnitude > 0.01 then
				sign.StudsOffsetWorldSpace = to
			end
			local near = info.Plot == mine and (at - eye).Magnitude < (if info.Near then 27 else 24)
			if near ~= (info.Near == true) then
				info.Near = near
				sign.Enabled = not near and (tonumber(info.PlotModel:GetAttribute("OwnerUserId")) or 0) ~= 0
			end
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
		-- ten moving labels at full range crowd the plot; a giant's hangs higher, so it reads from farther off
		local far = 40 + 1.5 * math.max(0, (tonumber(ped:GetAttribute("ShownTop")) or 0) - 8)
		if math.abs(sign.MaxDistance - far) > 1 then
			sign.MaxDistance = far
		end
		penPrompt(ped, owned and ped:GetAttribute("Unlocked") == true and lp:GetAttribute("Training") ~= true, species ~= "")
		if species == "" or ped:GetAttribute("Unlocked") == false then
			setSign(sign, false)
		else
			local def = PetsConfig.Get(species)
			local rarity = ped:GetAttribute("PetRarity") or (def and def.Rarity)
			local rc = (PetsConfig.Rarities[rarity] and PetsConfig.Rarities[rarity].Color) or C.White
			setSign(sign, shown, (def and def.Name) or species, rc, "$" .. num(ped:GetAttribute("IncomePerSec")) .. "/s", C.Cash)
		end
		setTags(sign, info, ped)
	elseif kind == "Banner" then
		local pm = info.PlotModel
		local ownerId = tonumber(pm:GetAttribute("OwnerUserId")) or 0
		if ownerId == 0 then
			setSign(sign, false)
		else
			bannerFace(sign, ownerId)
			hung[sign] = hung[sign] or 0
			setSign(sign, info.Near ~= true, tostring(pm:GetAttribute("OwnerName") or "Player"), C.White, "$" .. num(plotIncome(pm)) .. "/s", C.Cash)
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
			trainSign(sign, string.format('<font color="#33C2FF">+%s</font> / COIN', num(Kit.trainRate() * ShopConfig.Training.FlapPay)))
		end
	elseif kind == "TrainUpgrade" then
		local _, _, cost, nextValue = ShopConfig.LadderValue("Income", profile.Levels)
		local price, enough = "$" .. UITheme.fmtShort(cost or 0), (tonumber(lp:GetAttribute("Stardust")) or 0) >= (cost or math.huge)
		setSign(sign, info.Plot == myPlot() and lp:GetAttribute("Training") ~= true, "PEN INCOME", C.White,
			if cost then ShopConfig.LadderText("Income", nextValue) .. "  " .. price else "MAXED!", if enough then C.Cash else C.Gold)
		local prompt = sign.Parent:FindFirstChild("Prompt")
		if prompt then
			prompt.ActionText, prompt.MaxActivationDistance = "BUY " .. price, if cost then WorldConfig.Train.UpgradeReach else 0.01 -- at the top it asks nobody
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
	elseif kind == "FrostStall" then -- in the world only while Frostfall runs (EventServer)
		setSign(sign, true, "FROSTFALL", C.White, "Snowflake rewards!", C.Cyan)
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
	if (d:IsA("BillboardGui") or d:IsA("SurfaceGui")) and d.Name == "Sign" then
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

-- The windmill's press: one level at the price that stands there. The next press counts when the profile has that level, or a second
-- later (it was refused)
local asked, askedAt = nil, 0
local function buyIncome()
	local _, level, cost = ShopConfig.LadderValue("Income", ctxRef.State.Profile.Levels)
	if cost and (level ~= asked or os.clock() - askedAt > 1) then
		asked, askedAt = level, os.clock()
		opts.HubAction("BuyLevel", { Key = "Income" })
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
		ctx.State.Signals.ProfileChanged:Connect(function(keys)
			if table.find(keys, "Levels") then
				WorldBillboards.Tick() -- a level was bought: its next price stands there at once
			end
		end)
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
		elseif station == "TrainUpgrade" and opts.HubAction then
			buyIncome()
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
		elseif station == "FrostStall" and open then
			open("Frost")
		elseif station == "Airship" and open then
			open("Airship")
		end
	end)
end

-- 2 Hz refresh loop (call from Start: it yields)
function WorldBillboards.Run()
	if started then
		return
	end
	started = true
	RunService.PreRender:Connect(hangBanners)
	while true do
		local ok, err = pcall(WorldBillboards.Tick)
		if not ok then
			warn("[WorldBillboards] tick failed: " .. tostring(err))
		end
		task.wait(0.5)
	end
end

return WorldBillboards
