--!nocheck
-- WorldBillboards (S5, Wave 1; CONTRACTS 11b). S3 builds a BillboardGui "Sign" (TextLabels Title / Sub) on every
-- station, pen space and plot; this fills them at 2 Hz (only signs within RANGE of the camera, only when a value changes).
-- Owner, 2026-12-21: floating text only, and only what the player needs. A pet = its name in its rarity colour, "GIANT x2.5
-- - GOLDEN x2" and "$N/s"; a plot = its owner's face, name and "$N/s"; a free plot, an empty and a locked space show
-- nothing. WingShop = next wing + cost, the player's own Workshop = "+N / COIN", DailyChest = timer or "READY!", Index =
-- found count. What a place does (go) is asked for by the big button of the place he stands at (UI/PromptUI; its word and price: look), by the
-- E key and by a tap on the place's own sign. Pet income is read from the pedestal Part
-- attribute IncomePerSec (live, ~1/s), never from the PlotSlots snapshot.
-- Owner, 2026-12-26: the pen's next level is sold at a real sign at its gate, whose writing is UI/PenBoard's; the Sky Tree in the hub stands as
-- far as its player has grown it (Flight/HubTree).
-- Day 17 (owner: "Pets shouldnt automatically go into the pen, players should add it themselves"): each of the player's
-- own unlocked pen spaces gets a client-only "PenPrompt": ADD A PET opens the Pets screen to pick a pet for that space
-- (args.PlaceSlot), REMOVE PET opens it on the pet standing there, whose card has REMOVE FROM PEN. Off while training.
-- Owner, 2026-12-23 ("Make the anme display for each of the pens Higher so its visible even with larger pets"): the owner's
-- face, name and "$N/s" hang over the tallest pet of the pen and glide there when that changes (hangBanners); one's own
-- sign is off while the camera is right in front of it.
-- Day 16 (owner: copy Snipe for Baddies' signs): station titles get an outline in a deep shade of their own colour, and a
-- pen pet's sign hides while it is ghosted for its training owner.
-- 2027-01-02: a sign fades while it lies behind a phone's money, luck and friends, where neither could be read, or behind the HUD's one line (clearNumbers).
-- Wave 3: the LAUNCH PAD sign hides while LocalPlayer ActiveState is not "Hub" (or the client is already launching),
-- so the camera never flies through it at take-off; attribute / signal listeners, no per-frame work.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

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
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local PenBoard = require(script.Parent:WaitForChild("PenBoard"))
local PromptUI = require(script.Parent:WaitForChild("PromptUI"))
local LeaderBoards = require(script.Parent:WaitForChild("LeaderBoards"))
local HubTree = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("HubTree"))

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
	if own == "Train" then -- Day 15: built with their kind and plot (WorldBuilder/Plots)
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
	local lift = if sign.Adornee ~= nil then (tonumber(ped:GetAttribute("ShownTop")) or 4) + 1.4 + sign.Size.Y.Scale / 2 else 1.9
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

-- The sign over the own training ring (2026-12-31): what the ring is for, "Fly Farther", and under it the Wing Power he has and needs for the next step.
-- Green when it is all there and new wings are missing. (Day 15 to then: "+5 / COIN", which said neither what for nor how much is left)
local function trainSign(sign, text, ready)
	local title, sub = sign:FindFirstChild("Title"), sign:FindFirstChild("Sub")
	if not title or not sub then
		return
	end
	if not sign:GetAttribute("Tall") then
		sign:SetAttribute("Tall", true)
		sign.Size = UDim2.fromScale(sign.Size.X.Scale * 1.1, sign.Size.Y.Scale * 1.9)
		title.Position, title.Size = UDim2.fromScale(0.5, 0.27), UDim2.fromScale(1, 0.5)
		sub.Position, sub.Size, sub.Visible = UDim2.fromScale(0.56, 0.75), UDim2.fromScale(0.8, 0.42), true
		for _, l in { title, sub } do
			local st, lim = l:FindFirstChildOfClass("UIStroke"), l:FindFirstChildOfClass("UITextSizeConstraint")
			if st then
				st.Color = Color3.fromRGB(8, 14, 40)
			end
			if lim then
				lim.MaxTextSize = 110
			end
		end
		UITheme.icon(sign, "icon_wingpower", { Name = "Icon", Size = UDim2.fromScale(0.18, 0.42), Position = UDim2.fromScale(0.15, 0.75), ZIndex = 3 })
	end
	setLabel(title, "FLY FARTHER", if ready then C.Cash else C.White)
	setLabel(sub, text, if ready then C.Cash else C.White)
	hugIcon(sign, sign:FindFirstChild("Icon"), sub, 0.56, 0.8, 0.75)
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
	for sign, up in hung do
		local info, part = signs[sign], partOf(sign)
		if info and part then
			local pcf, half = WorldConfig.PlotCFrame(info.Plot), sign.Size.Y.Scale / 2
			local own = pcf:PointToObjectSpace(part.Position)
			local want = math.max(0, (tonumber(info.PlotModel:GetAttribute("PenTop")) or 0) + 1 + half - (own.Y - WorldConfig.PLOT_TOP_Y))
			up = if math.abs(want - up) < 0.02 then want else up + (want - up) * math.min(1, dt * 4)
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
-- nests along the fences do not all call out at once; the closest one wins (UI/PromptUI).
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
		pr.Style = Enum.ProximityPromptStyle.Custom
		pr:SetAttribute("Station", "PenSlot")
		pr.Parent = ped
		PromptUI.Add(pr)
	end
	local text = if filled then "Remove Pet" else "Add a Pet"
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

-- what the big button says at a place: its word, its price (green when he can pay), its picture; nil = this one is not his
local function look(prompt)
	local lp, station = Players.LocalPlayer, prompt:GetAttribute("Station")
	local has = tonumber(lp:GetAttribute("Stardust")) or 0
	local function sells(text, icon, cost)
		return { Text = text, Icon = icon, Price = if cost then "$" .. UITheme.fmtShort(cost) else nil, Kind = if cost and has < cost then "Slate" else "Lime" }
	end
	if station == "WingShop" then
		local nextWing = WingsConfig.List[(tonumber(lp:GetAttribute("WingTier")) or 1) + 1]
		return sells("New Wings", "icon_wings", nextWing and nextWing.Cost)
	elseif station == "SkyTree" then
		local _, _, cost = ShopConfig.LadderValue("Luck", ctxRef.State.Profile.Levels)
		return sells(Kit.Upgrade("Luck", 0).Name, Kit.Upgrade("Luck", 0).Icon, cost)
	elseif station == "PenIncome" then
		local _, _, cost = ShopConfig.LadderValue("Income", ctxRef.State.Profile.Levels)
		return if cost and prompt:GetAttribute("PlotIndex") == myPlot() then sells(Kit.Upgrade("Income", 0).Name, Kit.Upgrade("Income", 0).Icon, cost) else nil -- (not at the top, nor at another's pen)
	elseif station == "DailyChest" then
		local left = (tonumber(ctxRef.State.Profile.LastDailyClaimUnix) or 0) + EventsConfig.Daily.CooldownHours * 3600 - workspace:GetServerTimeNow()
		return if left <= 0 then { Text = "Claim", Icon = "icon_daily", Kind = "Lime" } else { Text = "Daily Gift", Icon = "icon_daily", Price = UITheme.fmtClock(left), Kind = "Sky" }
	elseif station == "PenSlot" then
		return { Text = prompt.ActionText, Icon = "icon_paw", Kind = if prompt.ActionText == "Add a Pet" then "Lime" else "Slate" }
	elseif station == "FrostStall" then
		return { Text = "Frostfall", Icon = "icon_frost", Kind = "Sky" }
	elseif station == "Airship" then
		return { Text = "Airship", Icon = "icon_ship_sails", Kind = "Sky" }
	elseif station == "Train" then
		return { Text = "Train", Icon = "icon_wingpower", Kind = "Lime" }
	elseif station == "LaunchPad" then
		return { Text = "Fly!", Icon = "icon_wings", Kind = "Lime" }
	end
	return nil
end

-- what a place does. The ring and the launch pad begin by themselves once he stands on them: there the button puts him
local function go(station, prompt)
	local open = opts.OpenScreen
	local root = Players.LocalPlayer.Character and Players.LocalPlayer.Character:FindFirstChild("HumanoidRootPart")
	if station == "WingShop" then
		open("Wings")
	elseif station == "PenIncome" then
		PenBoard.Buy()
	elseif station == "SkyTree" then
		-- Day 23: the Sky Tree's short arrival scene, then its screen (SkyTreeScreen.Arrive)
		local ok, sky = pcall(require, script.Parent:FindFirstChild("SkyTreeScreen"))
		if ok and sky.Arrive then
			sky.Arrive(ctxRef, open)
		else
			open("SkyTree")
		end
	elseif station == "DailyChest" then
		open("Daily")
	elseif station == "FrostStall" then
		open("Frost")
	elseif station == "Airship" then
		open("Airship")
	elseif station == "PenSlot" then
		openPen(prompt.Parent)
	elseif station == "LaunchPad" and root then
		local at = WorldConfig.Hub.LaunchPad + Vector3.new(0, 3.5, 0)
		root.CFrame = CFrame.lookAt(at, at - Vector3.zAxis)
	elseif station == "Train" and root and myPlot() then
		root.CFrame = WorldConfig.TrainSpot(myPlot()) + Vector3.new(0, 3.2, 0)
		task.delay(0.25, function() -- he may have stood in the ring already
			if Players.LocalPlayer:GetAttribute("Training") ~= true then
				opts.HubAction("Train", { On = true })
			end
		end)
	end
end

-- the places without a prompt in the built world: his training ring and the launch pad
local function ownPlaces()
	local lp, foot = Players.LocalPlayer, {}
	local function spot(station, reach)
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Transparency, p.Size = "Place" .. station, true, false, false, false, 1, Vector3.one
		local pr = Instance.new("ProximityPrompt")
		pr.Name, pr.HoldDuration, pr.MaxActivationDistance, pr.RequiresLineOfSight, pr.Style = "Prompt", 0, reach, false, Enum.ProximityPromptStyle.Custom
		pr:SetAttribute("Station", station)
		pr.Parent = p
		PromptUI.Add(pr)
		foot[station] = p
		return p
	end
	local pad = spot("LaunchPad", 30) -- (its own screen comes at 18)
	pad.Position = WorldConfig.Hub.LaunchPad
	pad.Parent = workspace
	local ring = spot("Train", 13)
	local function pen()
		local plot = myPlot()
		if plot then
			ring.CFrame = WorldConfig.TrainSpot(plot) + Vector3.new(0, 3, 0)
		end
		ring.Parent = if plot then workspace else nil
	end
	lp:GetAttributeChangedSignal("AssignedPlotIndex"):Connect(pen)
	pen()
end

-- the middle of a sign on the screen, half its size there, and whether it is before the camera
local function onScreen(cam, sign, part)
	local p, seen = cam:WorldToScreenPoint(part.Position + sign.StudsOffsetWorldSpace + cam.CFrame:VectorToWorldSpace(sign.StudsOffset))
	return Vector2.new(p.X, p.Y), sign.AbsoluteSize / 2, seen
end

local FADE = TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local bases = setmetatable({}, { __mode = "k" }) -- a piece of a sign that has faded once -> how clear it is at rest
local function fade(sign, away)
	for _, d in sign:GetDescendants() do
		local prop = if d:IsA("TextLabel") then "TextTransparency" elseif d:IsA("UIStroke") then "Transparency"
			elseif d:IsA("ImageLabel") and not d:FindFirstAncestorWhichIsA("TextLabel") then "ImageTransparency" else nil -- (the sculpted letters follow their label)
		if prop then
			bases[d] = bases[d] or d[prop]
			TweenService:Create(d, FADE, { [prop] = if away then 1 else bases[d] }):Play()
		end
		if d.Name == "Face" and d:IsA("ImageLabel") then -- an owner's round picture stands on a dark disc
			TweenService:Create(d, FADE, { BackgroundTransparency = if away then 1 else 0 }):Play()
		end
	end
end
-- ten times a second; nothing to do on a PC, whose numbers stand low at the left where no sign comes, but while the HUD says a line (UI/NextStep)
local function clearNumbers()
	local cam, boxes = workspace.CurrentCamera, opts.Words()
	for sign, info in signs do
		if info and sign:IsA("BillboardGui") and (#boxes > 0 and sign.Enabled or info.Behind) then
			local part, behind = partOf(sign), false
			if #boxes > 0 and sign.Enabled and part then
				local mid, half, seen = onScreen(cam, sign, part)
				for _, box in boxes do
					local at, size = box.AbsolutePosition, box.AbsoluteSize
					behind = behind or seen and mid.X + half.X > at.X and mid.X - half.X < at.X + size.X and mid.Y + half.Y > at.Y and mid.Y - half.Y < at.Y + size.Y
				end
			end
			if behind ~= (info.Behind == true) then
				info.Behind = behind
				fade(sign, behind)
			end
		end
	end
end

-- a tap on a place's own sign, from near by
local SIGNS = { WingShop = true, SkyTree = true, DailyChest = true, FrostStall = true, Train = true, LaunchPad = true }
local SIGN_REACH, AROUND = 45, 12 -- studs from him; px a finger may miss it by
local function tapSign(at)
	local cam, char = workspace.CurrentCamera, Players.LocalPlayer.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if not (cam and root and opts.Ready()) then
		return
	end
	for sign, info in signs do
		local part = if info and SIGNS[info.Kind] and sign.Enabled then partOf(sign) else nil
		if part and sign:IsA("BillboardGui") and (part.Position - root.Position).Magnitude < SIGN_REACH then
			local mid, half, seen = onScreen(cam, sign, part)
			if seen and math.abs(at.X - mid.X) < half.X + AROUND and math.abs(at.Y - mid.Y) < half.Y + AROUND then
				UITheme.sfx("click")
				go(info.Kind)
				return
			end
		end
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
			local level, power = WorkshopConfig.Levels(lp:GetAttribute("Workshop")).Wings, tonumber(lp:GetAttribute("WingPower")) or 0
			if level >= WorkshopConfig.MaxLevel then
				trainSign(sign, "MAX!", false)
			else -- the training's own bar (UI/TunnelUI)
				local cost = WorkshopConfig.Cost(level + 1)
				trainSign(sign, UITheme.fmtShort(power) .. " / " .. UITheme.fmtShort(cost), power >= cost)
			end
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
	elseif kind == "SkyTree" then -- as over the Wing Shop: the next thing and its price, green when he can pay it
		local _, level, cost = ShopConfig.LadderValue("Luck", profile.Levels)
		if cost then
			local pays = (tonumber(lp:GetAttribute("Stardust")) or 0) >= cost
			setSign(sign, true, "SKY TREE", C.White, Kit.Upgrade("Luck", level + 1).Times .. " LUCK  $" .. UITheme.fmtShort(cost), if pays then C.Cash else C.Gold)
		else
			setSign(sign, true, "SKY TREE", C.White, Kit.Upgrade("Luck", level).Times .. " LUCK!", C.Gold)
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
	if d:IsA("ProximityPrompt") and d:GetAttribute("Station") then
		PromptUI.Add(d)
	end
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
	PenBoard.Tick()
	if ctxRef and Players.LocalPlayer:GetAttribute("DataLoaded") == true then
		HubTree.Tick((select(2, ShopConfig.LadderValue("Luck", ctxRef.State.Profile.Levels))))
	end
end

-- ctx = ClientBootstrap ctx; o = { OpenScreen = fn(name, args), HubAction = fn(action, payload), Hud = the HUD's gui, Words = fn: the frames of the HUD's words
-- that stand straight on the world, no sign behind them, Ready = fn: nothing covers the hub }
function WorldBillboards.Init(ctx, o)
	ctxRef = ctx
	opts = o or {}
	PromptUI.Init({ Hud = opts.Hud, Ready = opts.Ready, Look = look, Do = function(prompt)
		go(prompt:GetAttribute("Station"), prompt)
	end })
	PenBoard.Init(opts.HubAction)
	LeaderBoards.Init()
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
	ownPlaces()
	UserInputService.TouchTap:Connect(function(at, used)
		if at[1] and not used then
			tapSign(at[1])
		end
	end)
	UserInputService.InputBegan:Connect(function(input, used)
		if input.UserInputType == Enum.UserInputType.MouseButton1 and not used then
			tapSign(input.Position)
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
	task.spawn(function()
		while true do
			task.wait(0.1)
			local ok, err = pcall(clearNumbers)
			if not ok then
				warn("[WorldBillboards] signs behind the numbers: " .. tostring(err))
				task.wait(5)
			end
		end
	end)
	while true do
		local ok, err = pcall(WorldBillboards.Tick)
		if not ok then
			warn("[WorldBillboards] tick failed: " .. tostring(err))
		end
		task.wait(0.5)
	end
end

return WorldBillboards
