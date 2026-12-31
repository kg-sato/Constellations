--!nocheck
-- OfferCard (Day 9; Day 11 look: References/J_Announcements/snipe_unlock_cards.jpg): one card at the top centre of the
-- hub with a coloured title bar, a picture tile, the name, the price and a green button.
--   Wing    NEW WINGS!      the next wings are affordable. SHOP takes you to the Wing Shop and opens it
--   Level   MORE LUCK! (its name)  a Stardust upgrade is affordable. UPGRADE buys it on the spot, no walk and no menu (the
--           owner's note on the dummy of Snipe for Baddies); at most one a hub return. Its name, picture and numbers are the ones of
--           the Sky Tree's card and the pen's sign (Kit.Upgrade, 2026-12-31)
--   Train   TRAIN!          every third return with nothing to buy: takes you into your own training ring (Day 15: in
--           front of your pen) and starts it. Wing Workshop (board v2-07): its tile shows your pen's station turning
-- It takes the tutorial pill's place (HUDController.layoutCoach asks Layout for its height), closes by X or after
-- SHOW_SECONDS, then sleeps SLEEP_SECONDS or until the next return to the hub.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))
local Figures = require(script.Parent:WaitForChild("Figures"))
local SectionCard = require(script.Parent:WaitForChild("SectionCard"))
local AirshipCard = require(script.Parent:WaitForChild("AirshipCard"))
local SectionLook = SectionCard.LOOK

local OfferCard = {}

local C = UITheme.Colors
local hex = Color3.fromHex
local SHOW_SECONDS = 7.5
local SLEEP_SECONDS = 45
local SETTLE_SECONDS = 2.5 -- after a return to the hub, and after a new section's card, so the offer never lands on either
local TRAIN_EVERY, TRAIN_SKIP = 3, 6 -- hub returns between train offers, and after its X

-- Veil: the card's colours; new wings take their section's, as in the Wing Shop, and let it show through
local LOOK = {
	Wing = { Title = "NEW WINGS!", Head = { hex("#F03BE0"), hex("#B516C9") }, Tile = { hex("#A6F58A"), hex("#3FBF4C") }, Go = "SHOP" },
	Level = { Title = "" --[[ the upgrade's name ]], Head = { hex("#4FB4FF"), hex("#1C74E8") }, Tile = { hex("#9AD8FF"), hex("#3B8FE8") }, Go = "UPGRADE", Veil = { hex("#2C8FE0"), hex("#1A5CB8") } },
	Train = { Title = "FLY FARTHER!", Head = { hex("#FFC02E"), hex("#F08A0C") }, Tile = { hex("#FFE79A"), hex("#F0A83A") }, Go = "TRAIN", Veil = { hex("#2F80E2"), hex("#184EB0") } },
}

-- an upgrade's and the training's own sign, in rows over the whole card as on the Shop's boosts; new wings have their section
local SIGN = { Training = "pat_wing", Income = "pat_money", Luck = "pat_luck", Bag = "pat_paw", Space = "pat_paw" }

local o = {} -- Mount options: State, OpenScreen, HubAction, Busy, OnChange
local el = nil
local shown = nil -- "Wing" | "Level" | "Train" | nil
local shownId = nil -- wing tier or "<ladder><level>"
local closesAt = 0
local sleepUntil = 0
local returns, trainFrom, trainSeen, levelSeen = 0, 2, 0, -1
local WING_TILE = { [9] = { hex("#D9C6FF"), hex("#8E62E0") } } -- Cyber Mecha's green glass is lost on the green tile
local spin = nil -- the TRAIN tile's turning camera
-- how much of the new wings' section shows through the card's colours, from the picture to the words
local WING_VEIL = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.64), NumberSequenceKeypoint.new(0.3, 0.54), NumberSequenceKeypoint.new(0.5, 0.38), NumberSequenceKeypoint.new(1, 0.3) })

local function num(name)
	return tonumber(Players.LocalPlayer:GetAttribute(name)) or 0
end

-- the one next upgrade (ShopConfig.NextUpgrade) and its price
local function nextLevel()
	local key, _, cost = ShopConfig.NextUpgrade(o.State.Profile.Levels, num("MaxPedestals") >= WorldConfig.PEDESTALS_PER_PLOT)
	return key, cost
end

-- what the card should offer right now: kind, id (wing tier or ladder key)
local function wanted()
	local lp = Players.LocalPlayer
	if RunService:IsStudio() then -- QA seam (tools/offer_probe.py): QAOffer = a kind holds that card up
		local qa = lp:GetAttribute("QAOffer")
		if LOOK[qa or ""] then
			return qa, if qa == "Wing" then math.min(num("WingTier") + 1, #WingsConfig.List) else if qa == "Level" then nextLevel() else 0
		end
	end
	if SectionCard.Shown() or AirshipCard.Shown() then
		sleepUntil = math.max(sleepUntil, os.clock() + SETTLE_SECONDS)
	end
	local pg = lp:FindFirstChildOfClass("PlayerGui")
	if pg and pg:FindFirstChild("HomecomingMoney") then
		return nil -- the run's money is still on its way into the HUD (Cine/HomecomingFilm): it flew right over the card
	end
	if o.Busy() or o.State.FlightState ~= "Hub" or lp:GetAttribute("DataLoaded") ~= true or os.clock() < sleepUntil then
		return nil
	end
	local nextWing = WingsConfig.List[num("WingTier") + 1]
	local hub = Kit.Hub()
	if nextWing and num("Stardust") >= nextWing.Cost then
		return if Kit.near(hub.WingShop) then nil else "Wing", nextWing.Tier
	end
	-- Day 21: no tutorial any more (owner), so level and training offers no longer wait for TutorialDone
	if returns ~= levelSeen or shown == "Level" then
		local key, cost = nextLevel()
		if key and num("Stardust") >= cost then
			return "Level", key
		end
	end
	if returns >= trainFrom and returns ~= trainSeen and lp:GetAttribute("Training") ~= true and not Kit.near(Kit.trainSpot()) then
		return "Train", 0
	end
	return nil
end

local function press()
	local kind, id = shown, shownId
	if not kind then
		return
	end
	if kind == "Level" then
		o.HubAction("BuyLevel", { Key = id })
		OfferCard.Hide(SLEEP_SECONDS)
		return
	end
	OfferCard.Hide(0)
	if kind == "Wing" then
		Kit.goTo("WingShop", function()
			o.OpenScreen("Wings")
		end)
	else
		Kit.goTo("Train", function()
			o.HubAction("Train", { On = true })
		end)
	end
end

local function dismiss()
	if shown == "Train" then
		trainFrom = returns + TRAIN_SKIP
	end
	OfferCard.Hide(SLEEP_SECONDS)
end

function OfferCard.Mount(parent, opts)
	o = opts
	local g = UITheme.cluster(parent, "OfferCard", Vector2.new(0.5, 0), "pinned under the top edge (offer card)", 8)
	g.Visible = false
	-- Day 21 (owner: "The Popups are too small for upgrading wings" / "the Look of them doesnt match our UI anymore.
	-- Remake it so it looks clean"): the dark glass card of the Pets screen with the one border (UITheme.outline), the
	-- title as gradient-filled text in the offer's colour instead of a striped bar, the picture on a colour tile, 1.4 x the
	-- old size. Head stays as an invisible frame (older code places it).
	-- Day 23 (owner: too much dark, opaque background): the window chrome's look (UITheme.Look), was #101119 at 0.03
	local body = UITheme.frame(g, { Name = "Body", ZIndex = 8, Transparency = UITheme.Look.Alpha })
	UITheme.gradient(body, UITheme.Look.Chassis, 90)
	UITheme.corner(body, 0.1)
	UITheme.outline(body, { Dark = UITheme.Look.Edge, LightAlpha = UITheme.Look.Light })
	local veil = WindowScene.Veil(body, LOOK.Train.Veil, 0.1, 0, { 0, 0, 1, 0 })
	local head = UITheme.frame(body, { Name = "Head", ZIndex = 9, Transparency = 1 })
	el = { Group = g, Body = body, Head = head, VeilFill = veil.UIGradient }
	el.Title = UITheme.label(body, { Name = "Title", XAlign = Enum.TextXAlignment.Left, ZIndex = 12, Stroke = 0.11 })
	el.HeadFill = UITheme.gradient(el.Title, LOOK.Wing.Head, 90)
	local tile = UITheme.frame(body, { Name = "Tile", ZIndex = 9 })
	UITheme.corner(tile, 0.16)
	UITheme.outline(tile, { LightAlpha = 0.6 })
	el.Tile = tile
	el.TileFill = UITheme.gradient(tile, LOOK.Wing.Tile, 90)
	el.Wing = Kit.viewport(tile, "Wing", { 0.5, 0.5, 1, 0.96 }, 10) -- as wide as the tile: the beat of the wings reaches its edges
	el.Station = Kit.viewport(tile, "Station", { 0.5, 0.5, 0.96, 0.96 }, 11)
	Kit.popOut(el.Station, { Grow = 0.03, Shadow = 0.35 }) -- the menu pets' ink outline and soft shadow (PetsScreen)
	el.Name = UITheme.label(body, { Name = "Line", XAlign = Enum.TextXAlignment.Left, ZIndex = 11, Stroke = 0.1 })
	el.Name.RichText = true
	el.Price = UITheme.label(body, { Name = "Price", Color = C.Cash, XAlign = Enum.TextXAlignment.Left, ZIndex = 11, Stroke = 0.11 })
	el.Go = UITheme.candyButton(body, { Name = "Teleport", Text = "", Kind = "Lime", ZIndex = 11, Corner = 0.2, TextStroke = 0.1, OnActivated = press })
	el.Time = UITheme.frame(body, { Name = "Time", Color = C.Gold, ZIndex = 10 })
	UITheme.corner(el.Time, 0.5)
	el.X = UITheme.closeX(body, { Name = "Close", ZIndex = 14, OnActivated = dismiss })
	o.State.Signals.FlightStateChanged:Connect(function(new)
		if new == "Hub" then
			returns += 1
			sleepUntil = os.clock() + SETTLE_SECONDS
		end
		OfferCard.Tick()
	end)
end

-- height in layout units, 0 while hidden
function OfferCard.Layout(mt, maxW, top, lane)
	if not el or not shown then
		return 0
	end
	local touch = mt.Touch
	local bh = if touch then 0.075 * mt.M else 0.072 -- the button and the X keep their 46 px on touch
	local P = UITheme.POPUP -- the same box as the launch card and the luck banner
	-- Day 21: BIG = 1.4 x the old card (owner: "The Popups are too small"); touch keeps the 46 px button floor
	local BIG = 1.4
	local h = math.max(P.H * BIG * (if touch then mt.Soft else 1), bh * (if touch then 3.2 else 2.8))
	local w = math.min(h * (if touch then 2.3 else P.W / P.H), maxW or 0.9)
	el.Group.Size = UDim2.fromScale(w, h)
	local rest = UDim2.fromScale(UITheme.laneX(lane, w * mt.H / mt.W), top)
	if rest ~= el.Rest then
		if touch and el.Rest and not (UITheme.Motion and UITheme.Motion.reduced) then -- a phone's card steps aside for the open boost tip
			TweenService:Create(el.Group, TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = rest }):Play()
		else
			el.Group.Position = rest
		end
		el.Rest = rest
	end
	local pad = h * 0.06
	local hh = math.max(h * 0.25, if touch then bh * 0.9 else 0)
	UITheme.placeU(el.Head, w, h, w / 2, hh / 2, w, hh)
	local xs = if touch then bh else hh * 0.82
	UITheme.placeU(el.X, w, h, w - xs / 2 - pad * 0.4, hh / 2, xs, xs)
	local tx1 = w - xs - pad * 1.5
	UITheme.placeU(el.Title, w, h, (pad * 1.4 + tx1) / 2, hh * 0.5, tx1 - pad * 1.4, hh * 0.76)
	local bodyTop, bodyH = hh + pad, h - hh - pad * 2.4
	UITheme.placeU(el.Tile, w, h, pad + bodyH / 2, bodyTop + bodyH / 2, bodyH, bodyH)
	local x0, x1 = pad * 2.4 + bodyH, w - pad * 1.2
	local textH = bodyH - bh
	local goW = math.min(bh * 2.7, (x1 - x0) * 0.58)
	UITheme.placeU(el.Name, w, h, (x0 + x1) / 2, bodyTop + textH * 0.5, x1 - x0, textH * 0.72)
	UITheme.placeU(el.Go, w, h, x1 - goW / 2, bodyTop + bodyH - bh / 2, goW, bh)
	UITheme.placeU(el.Price, w, h, (x0 + x1 - goW - pad) / 2, bodyTop + bodyH - bh / 2, x1 - goW - pad - x0, bh * 0.72)
	UITheme.placeU(el.Time, w, h, w / 2, h - pad * 0.62, w * 0.94, pad * 0.6)
	return h
end

local function setIcon(name)
	local old = el.Tile:FindFirstChild("Icon")
	if old then
		old:Destroy()
	end
	if name then
		UITheme.icon(el.Tile, name, { Name = "Icon", Size = UDim2.fromScale(0.86, 0.86), ZIndex = 10 })
	end
end

-- the TRAIN tile (owner: the popup uses the training station's model, not the icon): the player's own Workshop in the
-- look it shows (TrainingClient hides the others), else the Props.Workshop template, turning about its middle; still under
-- Reduced Motion. false when there is no model to show
local function stopSpin()
	if spin then
		spin:Disconnect()
		spin = nil
	end
end

local function stationPicture(vf)
	stopSpin()
	vf:ClearAllChildren()
	local plots = workspace:FindFirstChild("Plots")
	local plot = plots and plots:FindFirstChild("Plot_" .. tostring(Players.LocalPlayer:GetAttribute("AssignedPlotIndex")))
	local src = plot and plot:FindFirstChild("TrainRig")
	if not src then
		local assets = ReplicatedStorage:FindFirstChild("Assets")
		local props = assets and assets:FindFirstChild("Props")
		src = props and props:FindFirstChild("Workshop")
	end
	if not (src and src:IsA("Model")) then
		return false
	end
	local m = src:Clone()
	for _, d in m:GetDescendants() do -- the Workshop's hidden looks would size the picture
		if d:IsA("BasePart") and d.Transparency >= 1 then
			d:Destroy()
		end
	end
	m:PivotTo(CFrame.new())
	local cf, size = m:GetBoundingBox()
	m.Parent = vf
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	cam.Parent = vf
	vf.CurrentCamera = cam
	-- fitted as an upright cylinder (PetVisualController's preview), so no turn crops it
	local r, t = math.max(size.X, size.Z) * 0.55, math.tan(math.rad(15))
	local dist = (math.max(r, size.Y * 0.5) / t + r) * 1.02
	local yaw = math.pi - 0.6 -- front three-quarters from the gate side, as the training camera sees it
	local function place()
		cam.CFrame = CFrame.new(cf.Position) * CFrame.Angles(0, yaw, 0) * CFrame.Angles(math.rad(-10), 0, 0) * CFrame.new(0, 0, dist)
	end
	place()
	if not (UITheme.Motion and UITheme.Motion.reduced) then
		spin = RunService.RenderStepped:Connect(function(dt)
			yaw += dt * 0.45
			place()
		end)
	end
	return true
end

local function fill(kind, id)
	local look = LOOK[kind]
	local tile = kind == "Wing" and WING_TILE[id] or look.Tile
	-- 2026-12-22 (owner: "make sure no backgrounds are stale solids"): new wings open on their own section
	if el.World then
		el.World.Destroy()
		el.World = nil
	end
	if el.Body:FindFirstChild("Art") then
		el.Body.Art:Destroy()
	end
	if kind == "Wing" then
		el.World = WindowScene.Section(el.Body, id, 0.1)
	else
		Kit.signs(el.Body, 2.5, 1, 0.3, SIGN[id] or SIGN.Training, 0.1)
		el.Body.Art.ZIndex = 2 -- over the veil
	end
	el.VeilFill.Transparency = if kind == "Wing" then WING_VEIL else NumberSequence.new(0)
	if el.Art then
		el.Art:Destroy()
	end
	el.Art = Kit.artLayer(el.Tile, 0.16)
	-- 2026-12-22, evening (owner, of the circle round the wings: "scrap that part"): no beams behind the wings, only their light
	Figures.Ground(el.Art, { W = 1, H = 1, T = 0.3, Light = UITheme.shade(tile[1], 0.5), Deep = UITheme.shade(tile[2], -0.6), Sign = if kind == "Wing" then "vfx_feather" else nil, Beams = 0 })
	local veil = if kind == "Wing" then SectionLook[id] else look.Veil
	el.VeilFill.Color = ColorSequence.new(veil[1], veil[2])
	el.HeadFill.Color = ColorSequence.new(look.Head[1]:Lerp(C.White, 0.35), look.Head[1])
	el.TileFill.Color = ColorSequence.new(tile[1], tile[2])
	el.Title.Text = look.Title
	Kit.setButton(el.Go, look.Go)
	el.Name.TextColor3 = UITheme.shade(look.Tile[1], 0.2)
	el.Wing:ClearAllChildren()
	el.Wing.Visible = kind == "Wing"
	el.Station.Visible = kind == "Train"
	if kind ~= "Train" then
		stopSpin()
		el.Station:ClearAllChildren()
	end
	if kind == "Wing" then
		setIcon(nil)
		local def = WingsConfig.List[id]
		el.Name.Text = string.upper(def.Name)
		el.Price.Text = "$" .. UITheme.fmtShort(def.Cost)
		Kit.wingPicture(el.Wing, id, 1)
	elseif kind == "Level" then
		local now, _, cost, nextValue = ShopConfig.LadderValue(id, o.State.Profile.Levels)
		local up = Kit.Upgrade(id, now, nextValue or now)
		setIcon(up.Icon)
		el.Title.Text = string.upper(up.Name) .. "!" -- (two lines beside the picture were too small to read on a phone)
		el.Name.Text = up.Now .. ' \u{2192} <font color="#7DFF3C">' .. up.After .. "</font>"
		el.Price.Text = "$" .. UITheme.fmtShort(cost or 0)
	else
		setIcon(if stationPicture(el.Station) then nil else "icon_wingpower")
		-- what for (2026-12-31): the next section he does not reach yet, as on the training's own bar
		local far = Kit.Flies(math.max(num("EquippedWingTier"), 1), WorkshopConfig.Levels(Players.LocalPlayer:GetAttribute("Workshop")).Wings)
		local nextOne = ZonesConfig.List[ZonesConfig.ZoneAt(far) + 1]
		el.Name.Text = if nextOne then "NEXT: " .. string.upper(nextOne.Name) else "FLY FASTER!"
		el.Price.Text = "FREE!"
	end
end

function OfferCard.Hide(sleep)
	if shown == "Train" then
		trainSeen = returns
		trainFrom = math.max(trainFrom, returns + TRAIN_EVERY)
	elseif shown == "Level" then
		levelSeen = returns
	end
	sleepUntil = math.max(sleepUntil, os.clock() + (sleep or 0))
	if not shown then
		return
	end
	shown = nil
	el.Group.Visible = false
	stopSpin()
	o.OnChange()
end

local function show(kind, id)
	shown, shownId = kind, id
	closesAt = os.clock() + SHOW_SECONDS
	fill(kind, id)
	el.Group.Visible = true
	o.OnChange()
	local rest = el.Rest
	local calm = UITheme.Motion and UITheme.Motion.reduced
	el.Group.Position = rest
	if not calm then
		el.Group.Position = rest - UDim2.fromScale(0, el.Group.Size.Y.Scale + 0.08)
		TweenService:Create(el.Group, TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = rest }):Play()
	end
	local bar = el.Time.Size
	TweenService:Create(el.Time, TweenInfo.new(SHOW_SECONDS, Enum.EasingStyle.Linear), { Size = UDim2.fromScale(0, bar.Y.Scale) }):Play()
	o.State.PlaySfx("Notify")
end

function OfferCard.Tick()
	if not el then
		return
	end
	local kind, id = wanted()
	if shown and (kind ~= shown or id ~= shownId) then
		OfferCard.Hide(0)
	elseif shown and os.clock() >= closesAt and not Players.LocalPlayer:GetAttribute("QAOffer") then
		OfferCard.Hide(SLEEP_SECONDS)
	elseif not shown and kind then
		show(kind, id)
	end
end

function OfferCard.Run()
	while true do
		local ok, err = pcall(OfferCard.Tick)
		if not ok then
			warn("[OfferCard] tick failed: " .. tostring(err))
		end
		task.wait(0.25)
	end
end

return OfferCard
