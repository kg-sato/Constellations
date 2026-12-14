--!nocheck
-- OfferCard (Day 9, the owner's request after Throw Food For Animals): one card at the top centre of the hub. "YOU CAN NOW
-- BUY <wings>" the moment the next wing is affordable, with a TELEPORT button to the Wing Shop (its screen opens there);
-- every third return to the hub with nothing to buy it offers the Training Shrine instead and starts the training.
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
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local OfferCard = {}

local C = UITheme.Colors
local SHOW_SECONDS = 7.5
local SLEEP_SECONDS = 45
local SETTLE_SECONDS = 1.2 -- after a return to the hub, so the card never lands on the reveal's way out
local SHRINE_EVERY, SHRINE_SKIP = 3, 6 -- hub returns between shrine offers, and after its X

local o = {} -- Mount options: State, OpenScreen, HubAction, Busy, OnChange
local el = nil
local shown = nil -- "Wing" | "Shrine" | nil
local shownTier = 0
local closesAt = 0
local sleepUntil = 0
local returns, shrineFrom, shrineSeen = 0, 2, 0

local function num(name)
	return tonumber(Players.LocalPlayer:GetAttribute(name)) or 0
end

-- what the card should offer right now, with the wing tier for "Wing"
local function wanted()
	local lp = Players.LocalPlayer
	if RunService:IsStudio() then -- QA seam (tools/offer_probe.py): QAOffer = "Wing" | "Shrine" holds that card up
		local qa = lp:GetAttribute("QAOffer")
		if qa == "Wing" or qa == "Shrine" then
			return qa, math.min(num("WingTier") + 1, #WingsConfig.List)
		end
	end
	if o.Busy() or o.State.FlightState ~= "Hub" or lp:GetAttribute("DataLoaded") ~= true or os.clock() < sleepUntil then
		return nil
	end
	local nextWing = WingsConfig.List[num("WingTier") + 1]
	local hub = Kit.Hub()
	if nextWing and num("Stardust") >= nextWing.Cost then
		return if Kit.near(hub.WingShop) then nil else "Wing", nextWing.Tier
	end
	if returns >= shrineFrom and returns ~= shrineSeen and o.State.Profile.TutorialDone == true and lp:GetAttribute("Training") ~= true
		and not Kit.near(hub.Shrine) then
		return "Shrine", 0
	end
	return nil
end

local function press()
	local kind = shown
	if not kind then
		return
	end
	OfferCard.Hide(0)
	if kind == "Wing" then
		Kit.goTo("WingShop", function()
			o.OpenScreen("Wings")
		end)
	else
		Kit.goTo("Shrine", function()
			o.HubAction("Train", { On = true })
		end)
	end
end

local function dismiss()
	if shown == "Shrine" then
		shrineFrom = returns + SHRINE_SKIP
	end
	OfferCard.Hide(SLEEP_SECONDS)
end

function OfferCard.Mount(parent, opts)
	o = opts
	local g = UITheme.cluster(parent, "OfferCard", Vector2.new(0.5, 0), "pinned under the top edge (teleport offer)", 8)
	g.Visible = false
	local body = UITheme.frame(g, { Name = "Body", ZIndex = 8 })
	UITheme.gradient(body, { C.NavyTop, C.Navy }, 90)
	UITheme.corner(body, 0.24)
	UITheme.stroke(body, 0.05, C.Gold, Enum.ApplyStrokeMode.Border)
	UITheme.gloss(body, 0.12)
	el = { Group = g, Body = body }
	el.Glow = UITheme.glow(body, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.5, 0.5), C.Gold, 0.5, 9)
	el.Wing = Kit.viewport(body, "Wing", nil, 10)
	el.Shrine = UITheme.icon(body, "icon_wingpower", { Name = "Shrine", ZIndex = 10 })
	el.Top = UITheme.label(body, { Name = "Top", Color = C.Gold, XAlign = Enum.TextXAlignment.Left, ZIndex = 11, Stroke = 0.12 })
	el.Name = UITheme.label(body, { Name = "Line", XAlign = Enum.TextXAlignment.Left, ZIndex = 11, Stroke = 0.1 })
	el.Go = UITheme.candyButton(body, { Name = "Teleport", Text = "TELEPORT", Kind = "Lime", ZIndex = 11, Corner = 0.28, TextStroke = 0.1, OnActivated = press })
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
function OfferCard.Layout(mt, maxW)
	if not el or not shown then
		return 0
	end
	local touch = mt.Touch
	local bh = if touch then 0.07 * mt.M else 0.062 -- the button keeps its 46 px on touch
	local h = if touch then bh / 0.74 else 0.1
	local xs = if touch then bh else 0.05
	local w = math.clamp((maxW or 0.8) - xs, h * 4, if touch then 1 else 0.74)
	el.Group.Size = UDim2.fromScale(w, h)
	el.Group.Position = UDim2.fromScale(0.5, 0.025)
	local tight = w < h * 5.5 -- phones: a narrower button and picture, a short title and two lines of text
	local goW = math.min(bh * (if tight then 2.05 else 2.7), w * 0.42)
	local goX = w - h * 0.16 - goW / 2
	UITheme.placeU(el.Go, w, h, goX, h * 0.47, goW, bh)
	local px = if tight then h * 0.46 else h * 0.62
	UITheme.placeU(el.Wing, w, h, px, h * 0.5, h * (if tight then 0.8 else 1.05), h * 0.92)
	UITheme.placeU(el.Glow, w, h, px, h * 0.5, h * 1.3, h * 1.3)
	UITheme.placeU(el.Shrine, w, h, px, h * 0.5, h * 0.7, h * 0.7)
	local x0, x1 = if tight then h * 0.92 else h * 1.2, goX - goW / 2 - h * (if tight then 0.05 else 0.1)
	el.Top.Text = if tight then el.Short else el.Long
	UITheme.placeU(el.Top, w, h, (x0 + x1) / 2, h * (if tight then 0.22 else 0.28), x1 - x0, h * 0.28)
	UITheme.placeU(el.Name, w, h, (x0 + x1) / 2, h * (if tight then 0.61 else 0.6), x1 - x0, h * (if tight then 0.5 else 0.36))
	UITheme.placeU(el.Time, w, h, w / 2, h * 0.93, w * 0.9, h * 0.05)
	UITheme.placeU(el.X, w, h, w, if touch then h * 0.5 else h * 0.08, xs, xs) -- on touch beside the card, on PC on its corner
	if touch then
		el.X.Position = UDim2.fromScale((w + xs * 0.62) / w, 0.47)
	end
	return h
end

local function fill(kind, tier)
	local isWing = kind == "Wing"
	el.Wing.Visible, el.Shrine.Visible = isWing, not isWing
	if isWing then
		local def = WingsConfig.List[tier]
		el.Long, el.Short = "YOU CAN NOW BUY", "NEW WINGS!"
		el.Name.Text = string.format("%s - %s", def.Name, UITheme.fmtShort(def.Cost))
		el.Wing:ClearAllChildren()
		Kit.wingPicture(el.Wing, tier, 1.14)
	else
		local wing = WingsConfig.List[math.clamp(num("EquippedWingTier"), 1, #WingsConfig.List)]
		el.Long, el.Short = "TRAIN YOUR WINGS", "TRAIN!"
		el.Name.Text = string.format("+%s Wing Power per second", UITheme.fmtShort(wing.WingPowerMult))
	end
end

function OfferCard.Hide(sleep)
	if shown == "Shrine" then
		shrineSeen = returns
		shrineFrom = math.max(shrineFrom, returns + SHRINE_EVERY)
	end
	sleepUntil = math.max(sleepUntil, os.clock() + (sleep or 0))
	if not shown then
		return
	end
	shown = nil
	el.Group.Visible = false
	o.OnChange()
end

local function show(kind, tier)
	shown, shownTier = kind, tier
	closesAt = os.clock() + SHOW_SECONDS
	fill(kind, tier)
	el.Group.Visible = true
	o.OnChange()
	local rest = el.Group.Position
	local calm = UITheme.Motion and UITheme.Motion.reduced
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
	local kind, tier = wanted()
	if shown and (kind ~= shown or tier ~= shownTier) then
		OfferCard.Hide(0)
	elseif shown and os.clock() >= closesAt and not Players.LocalPlayer:GetAttribute("QAOffer") then
		OfferCard.Hide(SLEEP_SECONDS)
	elseif not shown and kind then
		show(kind, tier)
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
