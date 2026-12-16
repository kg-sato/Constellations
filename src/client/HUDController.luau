--!nocheck
-- HUDController (S5, Wave 1): mounts every Wave 1 UI piece once in Init (no yields) and wires ClientState signals and
-- LocalPlayer attributes. ScreenGuis (all ResetOnSpawn = false, CoreUISafeInsets): HUD 10, FlightHUD 11
-- (DynamicHUDController), LaunchUI 20, Toasts 30, Screens 40, RevealUI 50.
--   HUD: borderless currencies (UI/Currency), left sidebar Shop / Wings / Index / Pets / Daily with red "!" badges
--   (UI/Sidebar), top-right column: Luck pill "x1.25 LUCK" (tap: Drop Odds; Day 14 dropped VIEW ODDS), Overdrive button (fills with OverdriveCharge,
--   gentle glow pulse at 100, sends HubAction "ActivateOverdrive"), Rested Bonus card (CLAIM -> "ClaimRestedBonus");
--   event countdown chips (bottom-right on desktop, top centre on touch) from Signals.WorldEvent.
--   Toasts for Signals.Toast and HubActionResult failures (and Wave 2 successes); a ClosestUpgrade toast opens the
--   Wing Shop on tap. Wave 2 screens (UI/*Screen, shared helpers in UI/ScreenKit) register with UI/ScreenManager:
--   Wings, Index, Pets, AutoDelete, Odds, Daily, Shop, Settings.
-- Touch layout keeps every interactive element out of the bottom-left thumbstick and bottom-right jump zones: the
-- sidebar + currency block is centred in the band TOUCH_BAND of the safe-area height on the left edge.
-- DynamicHUDController fades the chrome groups (HUDController.GetChrome) during flight.
-- Wave 3: tutorial coach pill (SetCoach, top centre, hub only; touch event chips and toasts move down under it),
-- SetChromeHidden (TutorialClient hides Shop / Index / Daily until the first upgrade), Sky Salute (UI/SaluteUI: button,
-- [G] / Y, answers; TriggerSalute results go there), a salute buff chip left of the Luck pill (SaluteBuffEndsUnix
-- countdown), the teleport offer card (UI/OfferCard, in the coach pill's place) and a "Welcome back!" card next to the Rested Bonus card for 6 s after joining with RestedSeconds > 0.
-- Day 16 (owner: copy Snipe for Baddies' layout): Shop / Index plates at the left middle, the gold Pets plate at the
-- right middle with Overdrive and the Rested card under it, Wings / Gifts / Daily / Settings as round minis in the
-- Roblox top bar row (ScreenGui TopbarHUD 12, TopbarSafeInsets), Luck as the money stack's top row (tap: Drop Odds on
-- desktop) and one boost line under the stack. Touch: the stack sits beside the column at the top of TOUCH_BAND.
-- While the player trains (attribute Training) the HUD stays on: no coach line, no top bar minis, toasts from y 0.30.
local Players = game:GetService("Players")
local TextService = game:GetService("TextService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local Impact = require(script.Parent:WaitForChild("UI"):WaitForChild("Impact"))

local HUDController = {}

local C = UITheme.Colors
local SILENT = { RequestSnapshot = true, SetSettings = true, SetFtueStep = true, ReturnToHub = true, TriggerSalute = true, Flap = true }
local WELCOME_SECONDS = 6
local TOUCH_BAND = { 0.02, 0.6 } -- free left-edge band on touch (gui height): above the dynamic thumbstick zone
local EDGE = 0.0185 -- Day 16: Snipe's side margin in layout units (A_541)
local SCREENS = { -- ScreenManager name -> { module, title, header gradient, studded slab }
	{ "Wings", "WingShopScreen", "WINGS", "HeaderMagenta" },
	{ "Index", "IndexScreen", "PET INDEX", "HeaderCyan", true },
	{ "Pets", "PetsScreen", "PETS", "HeaderMagenta" },
	{ "AutoDelete", "AutoDeleteScreen", "AUTO DELETE", "HeaderRed" },
	{ "Odds", "OddsScreen", "DROP ODDS", "HeaderPurple" },
	{ "Daily", "DailyScreen", "DAILY REWARDS", "HeaderRed", true },
	{ "Gifts", "PlaytimeScreen", "PLAYTIME GIFTS", "HeaderGreen", true },
	{ "Shop", "ShopScreen", "SHOP", "HeaderGreen", true },
	{ "Settings", "SettingsScreen", "SETTINGS", "HeaderSilver", true },
}

local ctxRef = nil
local M = {} -- loaded UI modules by name
HUDController.UI = M
local hud = nil
local lastMt = nil
local right = {}
local events = { Lines = {} }
local worldEvent = nil
local hubRemote = nil
local hudMode = "Hub" -- "Hub" | "Launch" | "Flight" (DynamicHUDController, from FlightState)
local coach = { H = 0 } -- tutorial pill: Group, Body, Label, Icon, IconName, Text, H (layout units, 0 = hidden), MaxW
local welcome = {} -- Rested welcome card: Group, Body, Sub, On

local function loadUI(name)
	local folder = script.Parent:FindFirstChild("UI")
	local ms = folder and folder:FindFirstChild(name)
	if not ms then
		warn("[HUDController] missing UI module " .. name)
		return nil
	end
	local ok, mod = pcall(require, ms)
	if not ok or type(mod) ~= "table" then
		warn("[HUDController] failed to load UI." .. name .. ": " .. tostring(mod))
		return nil
	end
	return mod
end

local function hubAction(action, payload)
	task.spawn(function()
		local ok, err = pcall(function()
			hubRemote = hubRemote or ctxRef.Remotes.Get("HubAction")
			hubRemote:FireServer(action, payload)
		end)
		if not ok then
			warn("[HUDController] HubAction " .. tostring(action) .. " failed: " .. tostring(err))
		end
	end)
end
HUDController.HubAction = hubAction

local function openScreen(name, args)
	if M.ScreenManager then
		M.ScreenManager.Open(name, args)
	end
end
HUDController.OpenScreen = openScreen

local function toast(kind, data)
	if kind == "RareDrop" and type(data) == "table" and M.LuckBanner then
		-- Day 11: the odds make it a banner; a Legendary below them stays a small toast. Rare Pet Alerts filters the
		-- other players' finds only
		local banner, own, oneIn = M.LuckBanner.Wants(data)
		local alerts = ctxRef and ctxRef.State.Settings.DropAlerts
		if not own and (alerts == "Off" or (alerts == "Big" and oneIn < EventsConfig.RareDrop.Big)) then
			return
		end
		if banner then
			M.LuckBanner.Drop(data)
			return
		elseif own then
			return -- the reveal just showed it
		end
	end
	if M.Toasts then
		M.Toasts.Push(kind, data)
	end
end
HUDController.Toast = toast

---------------------------------------------------------------------------------------------------------- settings
local function settings()
	return (ctxRef and ctxRef.State.Settings) or {}
end

local function applySettings()
	if UITheme.setReducedMotion then
		UITheme.setReducedMotion(settings().ReducedMotion == true)
	end
end

---------------------------------------------------------------------------------------------------------- right column
local function layoutRight(mt)
	local g = right.Group
	if not g then
		return
	end
	local t = mt.Touch
	local k = if t then mt.M else 1
	-- 12-08 Tap Simulator REBORN pass: about a third smaller; touch buttons 0.075 u (0.07 measured 43 px on a 20:9 phone)
	-- Day 15 (side by side with Snipe for Baddies): its right-hand button is a 0.13-tall plate; our bolt and Luck line
	-- read tiny, so both grow and the bolt gets a plate again
	-- Day 16 (owner: copy Snipe for Baddies' layout): Snipe's gold backpack plate (our Pets) at the right middle, the
	-- Overdrive plate and the Rested card under it (the Luck line moved to the money stack). Touch starts at gui y 0.04
	-- with plates as big as the left column's, so the column ends near y 0.36, well above the jump button.
	local plate = if t then math.max(0.13, UITheme.TOUCH_PX / mt.H) else 0.13
	local odS = if t then plate else 0.105
	local restW, restH = (if t then 0.29 else 0.22) * k, (if t then 0.1 else 0.07) * k
	local gap = if t then 0.02 else 0.0155
	local rim = 0.012 -- room inside the CanvasGroup (it clips) for the Pets badge and the Overdrive glow
	local restedOn = right.Rested.Visible
	-- the hidden Rested card no longer widens the column (its empty box narrowed the coach pill on phones)
	local rw = math.max(plate, odS, if restedOn then restW else 0) + 2 * rim
	local y2 = rim + plate + gap -- Overdrive top
	local y3 = y2 + odS + gap -- Rested top
	local rh = (if restedOn then y3 + restH else y2 + odS) + rim
	local top = (if t then 0.04 else 0.47 - plate / 2) - rim
	local x1 = 1 - UITheme.ux(mt, EDGE - rim)
	local xr = rw - rim
	g.Size = UDim2.fromScale(rw, rh)
	g.Position = UDim2.fromScale(x1, top)
	local pets = M.Sidebar and M.Sidebar.Cell("Pets")
	if pets then
		UITheme.placeU(pets, rw, rh, xr - plate / 2, rim + plate / 2, plate, plate)
	end
	UITheme.placeU(right.OD.Holder, rw, rh, xr - odS / 2, y2 + odS / 2, odS, odS)
	UITheme.placeU(right.Rested, rw, rh, xr - restW / 2, y3 + restH / 2, restW, restH)
	-- the column's footprint in gui scale (SaluteUI keeps its button clear of it; the coach pill stays left of it)
	local x0 = x1 - rw * mt.H / mt.W
	right.Rect = { x0, top, x1, top + rh }
	-- Rested welcome card: left of the Rested card (desktop, Day 16). On phones the Rested card sits mid-screen near the
	-- pad's spot on screen, so the card goes beside the column's top instead (sky area right of the money stack)
	local wg = welcome.Group
	if wg then
		local on = welcome.On == true and restedOn and hudMode == "Hub"
		if not on then
			wg.Visible = false
		else
			local s = if t then mt.Soft else 1
			local wh = 0.09 * s
			local chars = utf8.len(welcome.Sub.Text) or #welcome.Sub.Text
			local ww = math.max(0.36 * s, 14 * 0.6 * chars / 0.72 / mt.H) -- the sub line fits at ~14 px
			if t then
				local rightX = x0 - UITheme.ux(mt, gap)
				local topY = 0.025 + (if coach.H > 0 then coach.H + 0.012 else 0)
				local cf = M.Currency and M.Currency.Frame()
				local leftX = if cf then cf.Position.X.Scale + cf.Size.X.Scale * mt.H / mt.W else 0.26
				ww = math.clamp(ww, wh * 2.5, math.max(wh * 2.5, (rightX - leftX - 0.01) * mt.W / mt.H)) -- the money stack stays free
				wg.AnchorPoint = Vector2.new(1, 0)
				wg.Position = UDim2.fromScale(rightX, topY)
			else
				wg.AnchorPoint = Vector2.new(1, 0.5)
				wg.Position = UDim2.fromScale(x1 - UITheme.ux(mt, rim + restW + gap), top + y3 + restH / 2)
			end
			wg.Size = UDim2.fromScale(ww, wh)
			if not wg.Visible then
				wg.Visible = true
				wg.GroupTransparency = 0
			end
		end
	end
end

local function updateLuck()
	if not right.LuckLabel then
		return
	end
	local v = tonumber(Players.LocalPlayer:GetAttribute("EffectiveLuck")) or 1
	local txt = if M.UIText then M.UIText.mult(v) else string.format("x%.2f", v)
	right.LuckLabel.Text = txt -- Day 16: Snipe's luck row shows the number alone next to its clover
end

local function updateOverdrive()
	local od = right.OD
	if not od then
		return
	end
	local lp = Players.LocalPlayer
	local max = EventsConfig.Overdrive.Max
	local charge = math.clamp(tonumber(lp:GetAttribute("OverdriveCharge")) or 0, 0, max)
	local remaining = tonumber(lp:GetAttribute("OverdriveRemaining")) or 0
	local state, text
	if remaining > 0 then
		state, text = "Active", UITheme.fmtClock(remaining)
	elseif charge >= max then
		state, text = "Ready", "READY!"
	else
		state, text = "Charging", string.format("%d%%", math.floor(charge / max * 100))
	end
	if od.Label.Text ~= text then
		od.Label.Text = text
	end
	od.Fill.Size = UDim2.fromScale(0.9, if state == "Charging" then 0.94 * charge / max else 0)
	od.Fill.Visible = state == "Charging" and charge > 0 and not od.Button:GetAttribute("Bare") -- bare: the % label shows the charge
	if od.State ~= state then
		od.State = state
		local pair = if state == "Active" then UITheme.Gradients.Purple elseif state == "Ready" then UITheme.Gradients.Gold else UITheme.Gradients.Slate
		od.Grad.Color = UITheme.candySeq(pair)
		if od.Bolt and od.Bolt:IsA("ImageLabel") then
			-- bare: no tile carries the state colour, so the bolt does (charging dimmed slate, ready full gold, active purple)
			od.Bolt.ImageColor3 = if state == "Active" then Color3.fromRGB(205, 150, 255) elseif state == "Ready" then Color3.new(1, 1, 1) else Color3.fromRGB(165, 175, 195)
		end
		if od.Pulse then
			od.Pulse:Cancel()
			od.Pulse = nil
		end
		od.Glow.Size = UDim2.fromScale(1.16, 1.16)
		od.Glow.Visible = state == "Ready"
		if state == "Ready" and UITheme.pulse then -- gentle glow breathing behind the button (the button keeps its press feel)
			od.Pulse = UITheme.pulse(od.Glow, { period = 1.2, scale = 1.07 })
		end
	end
end

local function onOverdrivePressed()
	local lp = Players.LocalPlayer
	local charge = tonumber(lp:GetAttribute("OverdriveCharge")) or 0
	local remaining = tonumber(lp:GetAttribute("OverdriveRemaining")) or 0
	if remaining > 0 then
		toast("Info", { Text = "Overdrive is on: " .. UITheme.fmtClock(remaining) .. " left" })
	elseif charge >= EventsConfig.Overdrive.Max then
		hubAction("ActivateOverdrive", nil)
	else
		toast("Info", { Text = string.format("Overdrive charges as you fly (%d%%)", math.floor(charge / EventsConfig.Overdrive.Max * 100)) })
	end
end

local function updateRested()
	if not right.Rested then
		return
	end
	local secs = tonumber(Players.LocalPlayer:GetAttribute("RestedSeconds")) or 0
	local show = secs > 0
	right.RestedSub.Text = UITheme.fmtDuration(secs) .. " banked"
	if right.Rested.Visible ~= show then
		right.Rested.Visible = show
		if lastMt then
			layoutRight(lastMt)
		end
	end
end

-- Sky Salute buff chip (attribute SaluteBuffEndsUnix = server os.time() when the 15 s buff ends)
local function updateBuff()
	local chip = right.Buff
	if not chip then
		return
	end
	local left = (tonumber(Players.LocalPlayer:GetAttribute("SaluteBuffEndsUnix")) or 0) - workspace:GetServerTimeNow()
	local show = left > 0
	if show then
		local txt = math.ceil(left) .. "s"
		if right.BuffLabel.Text ~= txt then
			right.BuffLabel.Text = txt
		end
	end
	if chip.Visible ~= show then
		chip.Visible = show -- Day 16: it rides after the luck number (UI/Currency places it), no column to re-pack
		if show then
			UITheme.pop(right.BuffPill, 0.5, 0.3)
		end
	end
end

local function buildRight(parent)
	local g = UITheme.cluster(parent, "Right", Vector2.new(1, 0), "pinned to the right safe edge", 3, true)
	right.Group = g

	-- Day 16 (owner: copy Snipe for Baddies' layout): the Luck line is the money stack's top row (UI/Currency). The
	-- salute buff chip rides after its number; on desktop a tap on it opens the Drop Odds (a phone row is under the
	-- 44 px tap minimum, so the layout pass hides that button on touch).
	local lf, ll = nil, nil
	if M.Currency and M.Currency.Luck then
		lf, ll = M.Currency.Luck()
	end
	right.LuckLabel = ll
	if lf then
		-- salute buff chip (hidden until a Wing Clink): icon + seconds left
		local buff = UITheme.frame(lf, { Name = "SaluteBuff", Transparency = 1, Size = UDim2.fromScale(0.3, 0.9), ZIndex = 4, Visible = false })
		buff:SetAttribute("Trail", true)
		local bp = UITheme.pill(buff, { Name = "Pill", Kind = "Gold", Size = UDim2.fromScale(1, 1), Corner = 0.5, Stroke = 0.08, ZIndex = 5 })
		local _, _, bl = UITheme.iconLabel(bp, "glyph_salute", { Name = "Row", Ratio = 2.6, IconScale = 1.15, Text = "15s", Size = UDim2.fromScale(0.86, 0.78), Stroke = 0.12, ZIndex = 7 })
		right.Buff, right.BuffPill, right.BuffLabel = buff, bp, bl
		-- Day 14 (owner: remove the VIEW button, Index goes on the left): tapping the Luck line still opens the Drop Odds
		right.ViewOdds = UITheme.candyButton(lf, { Name = "ViewOdds", Text = "", Plain = true, Size = UDim2.fromScale(0.5, 1.2), Position = UDim2.fromScale(0.25, 0.5), ZIndex = 9, OnActivated = function()
			openScreen("Odds")
		end })
	end

	-- Overdrive: slate while charging (gold fill rises inside), gold + glow at 100, purple with a timer while active
	local holder = UITheme.frame(g, { Name = "OverdriveHolder", Transparency = 1, ZIndex = 4 })
	local glow = UITheme.frame(holder, { Name = "Glow", Color = C.Gold, Transparency = if UITheme.Flags.IconPlates then 0.4 else 0.6, Size = UDim2.fromScale(1.16, 1.16), ZIndex = 4, Visible = false })
	UITheme.corner(glow, if UITheme.Flags.IconPlates then 0.3 else 0.5) -- Day 7: with no tile the ready glow is a round halo behind the bolt
	local btn = UITheme.candyButton(holder, { Name = "Overdrive", Text = "0%", Kind = "Slate", Size = UDim2.fromScale(1, 1), Corner = 0.24, Stroke = 0.05, TextStroke = 0.18, ZIndex = 5, OnActivated = onOverdrivePressed })
	local label = btn:FindFirstChild("Label")
	label.Size = UDim2.fromScale(0.94, 0.3)
	label.Position = UDim2.fromScale(0.5, 0.8)
	label.ZIndex = btn.ZIndex + 6
	local fill = UITheme.frame(btn, { Name = "Charge", Anchor = Vector2.new(0.5, 1), AnchorReason = "fills upward from the bottom", Position = UDim2.fromScale(0.5, 0.97), Size = UDim2.fromScale(0.9, 0), Color = C.Gold, Transparency = 0.3, ZIndex = btn.ZIndex + 1, Visible = false })
	UITheme.corner(fill, 0.2)
	local bareOD = btn:GetAttribute("Bare") == true
	-- bare: the bolt is the button, 0.72 of it (the icon keeps 1:1, so both axes grow); the % label overlaps its foot
	local bolt = UITheme.icon(btn, "icon_overdrive", { Name = "Bolt", Size = if bareOD then UDim2.fromScale(0.72, 0.72) else UDim2.fromScale(0.62, 0.62), Position = UDim2.fromScale(0.5, if bareOD then 0.37 else 0.4), ZIndex = btn.ZIndex + 3 })
	right.OD = { Holder = holder, Glow = glow, Button = btn, Label = label, Fill = fill, Grad = btn:FindFirstChildOfClass("UIGradient"), Bolt = if bareOD then bolt:FindFirstChild("Image") else nil }

	-- Rested Bonus card
	local card = UITheme.frame(g, { Name = "Rested", Color = C.Charcoal, ZIndex = 4, Visible = false })
	UITheme.corner(card, 0.2)
	UITheme.stroke(card, 0.04, nil, Enum.ApplyStrokeMode.Border)
	UITheme.tile(card, UITheme.Images.Stud, 0.07, 0.3, card.ZIndex)
	UITheme.label(card, { Name = "Title", Text = "RESTED BONUS", Color = C.Gold, XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.56, 0.34), Position = UDim2.fromScale(0.34, 0.3), ZIndex = 6, Stroke = 0.1 })
	right.RestedSub = UITheme.label(card, { Name = "Sub", Text = "", XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.56, 0.28), Position = UDim2.fromScale(0.34, 0.7), ZIndex = 6, Stroke = 0.1 })
	local ch = UITheme.frame(card, { Name = "ClaimHolder", Transparency = 1, Size = UDim2.fromScale(0.32, 0.7), Position = UDim2.fromScale(0.8, 0.5), ZIndex = 6 })
	UITheme.candyButton(ch, { Name = "Claim", Text = "CLAIM", Kind = "Lime", Size = UDim2.fromScale(1, 1), Corner = 0.3, Stroke = 0.08, TextStroke = 0.1, ZIndex = 7, OnActivated = function()
		if right.ClaimLock and os.clock() < right.ClaimLock then
			return
		end
		right.ClaimLock = os.clock() + 2
		hubAction("ClaimRestedBonus", nil)
	end })
	right.Rested = card
end

---------------------------------------------------------------------------------------------------------- events
-- Day 14 (owner: active effects too small, awkward place): 0.042 -> 0.048, bottom-left on desktop. Day 15: 0.44 wide
-- squeezed "SURGE RAINBOW CLOUDLANDS 0:57" to ~12 px, so 0.62. Day 16 (owner: copy Snipe for Baddies' layout): one
-- Snipe boost line, 0.04 x 0.44 under the money stack; zone and boost names shrink to their first word to fit it.
local LINE_H, LINE_W = 0.04, 0.44
local LINE_R = LINE_W / LINE_H
local LINE_TURN = 4 -- seconds each of two active boosts holds the line

local function majorById(id)
	for _, ev in EventsConfig.Major do
		if ev.Id == id then
			return ev
		end
	end
	return nil
end

local function layoutEvents(mt)
	local g = events.Group
	if not g then
		return
	end
	-- Day 16: under the money stack on every device, like Snipe's Friend Boost line under its money
	local s = if mt.Touch then math.min(mt.Soft, 1.3) else 1
	local cf = M.Currency and M.Currency.Frame()
	local x = if cf then cf.Position.X.Scale else UITheme.ux(mt, EDGE)
	local bottom = if cf then cf.Position.Y.Scale + (1 - cf.AnchorPoint.Y) * cf.Size.Y.Scale else 0.928
	g.Size = UDim2.fromScale(LINE_W * s, LINE_H * s)
	g.Position = UDim2.fromScale(x, bottom + 0.007 * s)
end

local function updateEvents()
	if not events.Group then
		return
	end
	local st = worldEvent
	local now = workspace:GetServerTimeNow()
	local a, b = nil, nil -- line 1 (timer icon): sky event; line 2 (luck icon): surge or personal boost
	if type(st) == "table" then
		local ends = tonumber(st.endsAtUnix) or 0
		if st.activeEvent then
			local ev = majorById(st.activeEvent)
			if ends > now then
				a = { (if ev then ev.Name else "SKY EVENT") .. "  " .. UITheme.fmtClock(ends - now), if ev then ev.Color else C.Gold }
			end
		elseif ends > now then
			a = { "Sky Event in " .. UITheme.fmtDuration(ends - now), C.White }
		end
		local surgeEnds = tonumber(st.surgeEndsAtUnix) or 0
		local pb = st.personalBoost
		if st.surgeZoneId and surgeEnds > now then
			local z = ZonesConfig.Get(tonumber(st.surgeZoneId) or 0)
			local zn = if z then z.ShortName else ""
			zn = string.match(zn, "^%S+") or zn -- Day 16: the one short line fits "SURGE RAINBOW 0:57" (was phones only)
			b = { "SURGE " .. zn .. "  " .. UITheme.fmtClock(surgeEnds - now), C.Cash }
		elseif type(pb) == "table" and (tonumber(pb.EndsAtUnix) or 0) > now then
			local name, add = tostring(pb.Name or "BOOST"), if M.UIText then M.UIText.luckAdd(pb.LuckAdd) else ""
			-- the same ~18-character line: "STARFALL BOOST +75% Luck" lost its end, "STARFALL +75%" fits (Day 16: everywhere)
			name, add = string.match(name, "^%S+") or name, string.match(add, "^%S+") or add
			b = { name .. " " .. add .. "  " .. UITheme.fmtClock(pb.EndsAtUnix - now), C.Gold }
		end
	end
	-- Day 16: one line; with both on they take turns every LINE_TURN seconds (the Start loop ticks every second)
	local pick = if a and b then (if math.floor(os.clock() / LINE_TURN) % 2 == 0 then 1 else 2) elseif a then 1 elseif b then 2 else 0
	for i = 1, 2 do -- (a table literal { a, b } would skip a nil first line)
		local data = if i == 1 then a else b
		local line = events.Lines[i]
		if data and i == pick then
			line.Label.Text = data[1]
			line.Label.TextColor3 = data[2]
			line.Frame.Visible = true
		else
			line.Frame.Visible = false
		end
	end
end

local function buildEvents(parent)
	local g = UITheme.cluster(parent, "Events", Vector2.new(0, 0), "under the bottom-left money stack", 3, true)
	events.Group = g
	for i, icon in { "icon_timer", "icon_luck" } do
		-- Day 16: both lines fill the one-line group and take turns; icon 1.0 so the CanvasGroup does not clip it
		local f, _, label = UITheme.iconLabel(g, icon, { Name = "Line" .. i, Ratio = LINE_R, IconScale = 1, Size = UDim2.fromScale(1, 1), Text = "", Stroke = 0.15, ZIndex = 4, Visible = false })
		events.Lines[i] = { Frame = f, Label = label }
	end
end

---------------------------------------------------------------------------------------------------------- badges
local function indexClaimable(p)
	if type(p.UnlockedIndexIds) ~= "table" then
		return false
	end
	local claimed = if type(p.ClaimedIndexRewards) == "table" then p.ClaimedIndexRewards else {}
	for _, z in ZonesConfig.List do
		if not claimed[tostring(z.Id)] then
			local all, any = true, false
			for _, def in PetsConfig.List do
				if def.Section == z.Id and PetsConfig.NeededForIndexClear(def) then
					any = true
					if not p.UnlockedIndexIds[def.Id] then
						all = false
						break
					end
				end
			end
			if all and any then
				return true
			end
		end
	end
	return false
end

local function updateBadges()
	local sb = M.Sidebar
	if not sb or not ctxRef then
		return
	end
	local lp = Players.LocalPlayer
	local p = ctxRef.State.Profile
	local loaded = lp:GetAttribute("DataLoaded") == true
	local now = workspace:GetServerTimeNow()
	local last = tonumber(p.LastDailyClaimUnix)
	local dailyReady = last ~= nil and (last <= 0 or now - last >= EventsConfig.Daily.CooldownHours * 3600)
	local claims = if type(p.IslandChestClaims) == "table" then p.IslandChestClaims else nil
	if claims and not dailyReady then
		for key, def in EventsConfig.Chests do
			if now - (tonumber(claims[key]) or 0) >= def.CooldownSeconds then
				dailyReady = true
				break
			end
		end
	end
	sb.SetBadge("Daily", loaded and dailyReady)
	sb.SetBadge("Index", loaded and indexClaimable(p))
	local nextWing = WingsConfig.List[(tonumber(lp:GetAttribute("WingTier")) or 1) + 1]
	sb.SetBadge("Wings", loaded and nextWing ~= nil and (tonumber(lp:GetAttribute("Stardust")) or 0) >= nextWing.Cost)
	local cap = tonumber(lp:GetAttribute("BagCapacity")) or 0
	sb.SetBadge("Pets", loaded and cap > 0 and (tonumber(lp:GetAttribute("PetCount")) or 0) >= cap)
	-- Day 12 playtime gifts: a badge when one is ready (Day 16: the Gifts mini has no label, so no countdown)
	local pt = M.PlaytimeScreen
	if pt then
		local ready = pt.Ready()
		local on = loaded and (tonumber(lp:GetAttribute("GiftStart")) or 0) > 0
		sb.SetBadge("Gifts", on and ready > 0)
	end
end

---------------------------------------------------------------------------------------------------------- results
-- Wave 2 success toasts (info shapes from HubServer; every field is optional)
local function successText(action, i)
	if action == "BuyWing" then
		local def = WingsConfig.List[tonumber(i.Tier) or 0]
		return tostring(i.Name or (def and def.Name) or "New wings") .. " unlocked!"
	elseif action == "ClaimDaily" then
		local luck = if tonumber(i.LuckAdd) then string.format(", +%d%% Luck", math.floor(i.LuckAdd * 100 + 0.5)) else ""
		local pet = PetsConfig.Get(tostring(if type(i.Pet) == "table" then i.Pet.SpeciesId else i.Pet or "")) -- GrantPet result or id
		return string.format("Day %s: +%s Stardust%s%s", tostring(i.Day or "?"), UITheme.fmtShort(tonumber(i.Stardust) or 0), luck, if pet then " + " .. pet.Name else "")
	elseif action == "ClaimPlaytime" and type(i.Opened) == "table" then
		local dust, parts = 0, {}
		for _, g in i.Opened do
			dust += tonumber(g.Stardust) or 0
			if g.Kind == "Overdrive" then
				table.insert(parts, string.format("+%d%% Overdrive", tonumber(g.Pct) or 0))
			elseif g.Kind == "Potion" then
				table.insert(parts, string.format("x2 Luck %d min", tonumber(g.Minutes) or 0))
			elseif g.Kind == "Pet" and type(g.Pet) == "table" then
				local pet = PetsConfig.Get(tostring(g.Pet.SpeciesId or ""))
				table.insert(parts, if pet then pet.Name else "a pet")
			end
		end
		if dust > 0 then
			table.insert(parts, 1, "+" .. UITheme.fmtShort(dust) .. " Stardust")
		end
		return "Gift: " .. table.concat(parts, ", ") .. "!"
	elseif action == "ClaimChest" then
		return string.format("%s chest: +%s Stardust!", string.upper(tostring(i.Chest or "")), UITheme.fmtShort(tonumber(i.Stardust) or 0))
	elseif action == "ClaimIndexReward" then
		return string.format("Index reward: +%s Stardust, %s!", UITheme.fmtShort(tonumber(i.Stardust) or 0), if i.Reward == "Pedestal" then "+1 Pen Space" else string.format("+%d%% Speed", EventsConfig.IndexReward.SpeedPct))
	elseif action == "MergePets" then
		local pet = PetsConfig.Get(tostring(i.SpeciesId or ""))
		return string.format("Merged into a %s %s!", string.upper(tostring(i.SizeTier or "bigger")), if pet then pet.Name else "pet")
	elseif action == "DeletePet" and tonumber(i.Deleted) then
		return string.format("Deleted %d pet%s", i.Deleted, if i.Deleted == 1 then "" else "s")
	elseif action == "BuyLevel" then
		local l = ShopConfig.LadderByKey[tostring(i.Key)]
		return if l then string.format("%s level %d!", l.Name, tonumber(i.Level) or 1) else nil
	end
	return nil
end

local function onHubResult(action, ok, info)
	if action == "TriggerSalute" then
		if M.SaluteUI then
			M.SaluteUI.OnResult(ok, info)
		end
		return
	end
	if ok then
		if action == "ClaimRestedBonus" and type(info) == "table" and tonumber(info.Stardust) then
			toast("Reward", { Text = "Rested Bonus: +" .. UITheme.fmtShort(info.Stardust) .. " Stardust!" })
		elseif action == "ActivateOverdrive" then
			local od = EventsConfig.Overdrive
			toast("Reward", { Text = string.format("OVERDRIVE! x%d Wing Power, +%d%% Luck", od.WingPowerMult, math.floor(od.LuckAdd * 100 + 0.5)) })
		else
			local okText, text = pcall(successText, action, if type(info) == "table" then info else {})
			-- Day 12: Cinematics may take the moment (a scene or a pop); then the toast waits for it (shown if dropped)
			local cine = ctxRef and ctxRef.Get("Cinematics")
			local okCine, took = false, false
			if cine and type(cine.Offer) == "function" then
				okCine, took = pcall(cine.Offer, action, info, if okText then text else nil)
			end
			if okText and text and not (okCine and took) then
				toast("Reward", { Text = text })
			end
		end
		-- Day 12: the shop's upgrade ladders and the boosts hit the camera too (the scenes bring their own)
		if action == "BuyLevel" or action == "ClaimRestedBonus" then
			Impact.Hit(0.5, UITheme.Gradients.Lime[1])
		elseif action == "ActivateOverdrive" then
			Impact.Hit(0.8, UITheme.Gradients.Purple[1])
		end
		return
	end
	if SILENT[action] then
		return
	end
	local text = if M.UIText then M.UIText.reason(info) else nil
	toast("Error", { Text = text or "That didn't work. Try again!" })
	if action == "ClaimRestedBonus" then
		right.ClaimLock = nil
	end
end

---------------------------------------------------------------------------------------------------------- coach
-- one short tutorial instruction (TutorialClient), top centre, hub only; never interactive, never red
local function buildCoach(parent)
	local g = UITheme.cluster(parent, "Coach", Vector2.new(0.5, 0), "pinned under the top edge (tutorial hint)", 6, true)
	g.Visible = false
	g.Interactable = false
	-- Day 15 (owner, side by side with Snipe for Baddies): Snipe's "Buy new gun" / "Shoot again" is plain big white
	-- text with a thick black outline, no pill; the blue pill read small and busy. The frame stays as the pop target.
	local body = UITheme.frame(g, { Name = "Pill", ZIndex = 7, Transparency = 1 })
	coach.Group, coach.Body = g, body
	coach.Label = UITheme.label(body, { Name = "Text", Text = "", ZIndex = 10, Stroke = 0.16 })
	UITheme.shadowText(coach.Label)
end

local function layoutCoach(mt)
	local g = coach.Group
	if not g then
		return
	end
	local offerH = if M.OfferCard then M.OfferCard.Layout(mt, coach.MaxW) else 0
	if offerH > 0 then -- the teleport offer takes the pill's place while it shows
		g.Visible = false
		coach.H = offerH
		return
	end
	local on = coach.Text ~= nil and hudMode == "Hub" and Players.LocalPlayer:GetAttribute("Training") ~= true -- Day 16: not over training
	g.Visible = on
	if not on then
		coach.H = 0
		return
	end
	-- Day 15: the text itself, no pill around it (Snipe's tutorial line). Day 16: Snipe's line is 0.075 of the screen
	-- (B_494), so desktop grows 0.052 -> 0.064; phones keep 0.052 x Soft
	local h = if mt.Touch then 0.052 * mt.Soft else 0.064
	local cap = math.max(h * 5, coach.MaxW or 0.6 * mt.W / mt.H)
	-- too long for the gap between the sidebar and the right cluster (phone 16:9 cut "...Go to the Wing Shop" to
	-- "...Go to the Wing"): two lines at the same size instead. One line still scales down to fit; up to 1.2x the room
	-- (text at >= 83% size) stays one line, measured on phone 16:9 where 1.36x was cut at the minimum size
	local tw = TextService:GetTextSize(coach.Text, math.max(1, h * mt.H), coach.Label.Font, Vector2.new(1e5, 1e5)).X
	local two = tw > cap * mt.H * 1.2
	local w = if two then cap else math.clamp(tw / mt.H + h * 0.4, h * 5, cap)
	local ph = if two then h * 1.9 else h
	g.Size = UDim2.fromScale(w, ph)
	g.Position = UDim2.fromScale(0.5, 0.025)
	if coach.Icon then
		coach.Icon.Visible = false -- Snipe's line is text only
	end
	UITheme.placeU(coach.Label, w, ph, w / 2, ph / 2, w, ph)
	coach.H = ph
end

---------------------------------------------------------------------------------------------------------- welcome
local function buildWelcome(parent)
	local g = UITheme.cluster(parent, "RestedWelcome", Vector2.new(1, 0), "anchored to the Rested Bonus card", 5, true)
	g.Visible = false
	g.Interactable = false
	local body = UITheme.frame(g, { Name = "Card", Color = C.Charcoal, Transparency = 0.04, ZIndex = 5 })
	UITheme.corner(body, 0.22)
	UITheme.stroke(body, 0.05, nil, Enum.ApplyStrokeMode.Border)
	UITheme.gloss(body, 0.14)
	UITheme.icon(body, "icon_stardust", { Name = "Icon", Size = UDim2.fromScale(0.2, 0.8), Position = UDim2.fromScale(0.12, 0.5), ZIndex = 7 })
	UITheme.label(body, { Name = "Title", Text = "WELCOME BACK!", Color = C.Gold, XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.72, 0.4), Position = UDim2.fromScale(0.6, 0.3), ZIndex = 7, Stroke = 0.1 })
	welcome.Sub = UITheme.label(body, { Name = "Sub", Text = "", XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.72, 0.36), Position = UDim2.fromScale(0.6, 0.71), ZIndex = 7, Stroke = 0.1 })
	welcome.Group, welcome.Body = g, body
end

-- positive framing only (GDD 6C): time away banks Stardust, the Rested card next to it claims it
local function showWelcome(secs)
	if not welcome.Group or welcome.On then
		return
	end
	local rate = math.floor((tonumber(EventsConfig.Rested.Rate) or 0.25) * 100 + 0.5)
	welcome.Sub.Text = string.format("You rested %s: +%d%% Stardust", UITheme.fmtDuration(secs), rate)
	welcome.On = true
	if lastMt then
		layoutRight(lastMt)
	end
	if welcome.Group.Visible then
		UITheme.pop(welcome.Body, 0.8, 0.3)
	end
	task.delay(WELCOME_SECONDS, function()
		welcome.On = false
		UITheme.fadeGroup(welcome.Group, false, 0.3)
	end)
end

---------------------------------------------------------------------------------------------------------- layout
local function layout(mt)
	lastMt = mt
	local flight = hudMode == "Flight"
	local ex = UITheme.ux(mt, EDGE)
	-- Day 16 (owner: copy Snipe for Baddies' layout): the Shop / Index column at the left edge (desktop: centred on y
	-- 0.47; touch: from the top of TOUCH_BAND); the money stack bottom-left on desktop and beside the column on touch
	-- (under it would hit the thumbstick). Flight drops the Luck row; on touch the numbers take the corner the faded
	-- column leaves.
	local plate = 0
	if M.Sidebar then
		local _, w = M.Sidebar.Layout(mt, ex, if mt.Touch then TOUCH_BAND[1] else 0.47)
		plate = w
	end
	if M.Currency then
		if mt.Touch then
			local sx = if flight or plate == 0 then ex else UITheme.ux(mt, EDGE + plate + 0.02)
			M.Currency.Layout(mt, sx, TOUCH_BAND[1], Vector2.new(0, 0), flight)
		else
			M.Currency.Layout(mt, ex, 0.928, Vector2.new(0, 1), flight)
		end
	end
	local cf = M.Currency and M.Currency.Frame()
	if cf then -- touch launch prep: the power card takes the top-left, the numbers wait until take-off
		cf.Visible = not (mt.Touch and hudMode == "Launch")
	end
	if right.ViewOdds then
		right.ViewOdds.Visible = not mt.Touch
	end
	layoutRight(mt)
	-- coach pill: centred, kept between the left block (touch: the money stack beside the column) and the right column
	local sideEdge = if mt.Touch and cf then cf.Position.X.Scale + cf.Size.X.Scale * mt.H / mt.W else 0
	local rightEdge = if right.Rect then right.Rect[1] else 1
	coach.MaxW = 2 * math.max(0.15, math.min(0.5 - sideEdge, rightEdge - 0.5) - 0.012) * mt.W / mt.H
	layoutCoach(mt)
	layoutEvents(mt)
	updateEvents()
	local pushTop = if coach.H > 0 then coach.H + 0.012 else 0
	if M.LuckBanner then
		M.LuckBanner.SetTop(math.max(if mt.Touch then 0.06 else 0.09, 0.03 + pushTop), if mt.Touch then 0.62 else 0.92)
	end
	if M.Toasts then
		local maxW = 0.92
		if mt.Touch then -- centred stack kept clear of the left block on both sides
			local edge = if cf and not flight then sideEdge else 0.19
			maxW = math.clamp(1 - 2 * (edge + 0.01), 0.36, 0.62)
		end
		local banner = if M.LuckBanner then M.LuckBanner.Bottom() else 0 -- the toasts stack under a banner, never over it
		local topY = math.max(banner, if mt.Touch then 0.2 + pushTop else math.max(0.115, 0.04 + pushTop))
		-- Day 16: while training, its counter and chip own the top (Snipe's RANGE line and combo chip): toasts start under them
		M.Toasts.SetFrame(if Players.LocalPlayer:GetAttribute("Training") == true then math.max(topY, 0.3) else topY, maxW)
	end
	if M.SaluteUI then
		M.SaluteUI.Layout(mt)
	end
end

---------------------------------------------------------------------------------------------------------- public
-- CanvasGroups that DynamicHUDController fades (sidebar, right column, event chips; Day 16: the top bar minis)
function HUDController.GetChrome()
	local out = {}
	for _, g in { M.Sidebar and M.Sidebar.Group(), right.Group, events.Group, M.Sidebar and M.Sidebar.Minis() } do
		if g then
			table.insert(out, g)
		end
	end
	return out
end

function HUDController.GetCurrencyRows()
	return if M.Currency then M.Currency.Rows() else {}
end

function HUDController.Gui()
	return hud
end

-- DynamicHUDController: "Hub" (standing in the hub), "Launch" (Aiming / Timing / Launching), "Flight" (Flying /
-- Diving / Revealing). Only the touch layout changes: currency rows hide during launch prep and sit top-left in flight.
function HUDController.SetMode(mode)
	mode = if mode == "Launch" or mode == "Flight" then mode else "Hub"
	if hudMode == mode then
		return
	end
	local back = hudMode == "Flight" and mode == "Hub"
	hudMode = mode
	if lastMt then
		layout(lastMt)
	end
	if back and M.Sidebar and M.Sidebar.Wave then
		task.delay(0.25, M.Sidebar.Wave) -- Day 5: the menu buttons pop back in after a run
	end
end

-- TutorialClient: one short instruction (nil hides it). icon = UITheme icon name shown at the pill's left.
function HUDController.SetCoach(text, icon)
	if text == "" then
		text = nil
	end
	if text == coach.Text and icon == coach.IconName then
		return
	end
	local wasOn = coach.Text ~= nil
	coach.Text = text
	if coach.Label then
		coach.Label.Text = text or ""
	end
	if icon ~= coach.IconName and coach.Body then
		if coach.Icon then
			coach.Icon:Destroy()
			coach.Icon = nil
		end
		if icon then
			coach.Icon = UITheme.icon(coach.Body, icon, { Name = "Icon", ZIndex = 9 })
		end
	end
	coach.IconName = icon
	if lastMt then
		local oldH = coach.H
		layoutCoach(lastMt)
		if wasOn ~= (text ~= nil) or coach.H ~= oldH then
			layout(lastMt) -- event chips / toasts move under (or back from) the pill, or follow it to two lines
		end
	end
	if text and coach.Body and coach.Group.Visible then
		UITheme.pop(coach.Body, 0.82, 0.28)
	end
end

-- TutorialClient: sidebar cells to hide ({ Shop = true, ... } or nil for none); pop = returning cells pop once
function HUDController.SetChromeHidden(set, pop)
	if M.Sidebar and M.Sidebar.SetHidden then
		M.Sidebar.SetHidden(set, pop)
		if lastMt then
			layout(lastMt)
		end
	end
end

function HUDController.Init(ctx)
	ctxRef = ctx
	local lp = Players.LocalPlayer
	local playerGui = lp:FindFirstChildOfClass("PlayerGui") or lp:WaitForChild("PlayerGui", 10)
	if not playerGui then
		warn("[HUDController] PlayerGui missing")
		return
	end
	for _, name in { "UIText", "ScreenManager", "Toasts", "Currency", "Sidebar", "LaunchUI", "RevealUI", "WorldBillboards", "ScreenKit", "SaluteUI", "OfferCard", "LuckBanner" } do
		M[name] = loadUI(name)
	end
	for _, s in SCREENS do
		M[s[2]] = loadUI(s[2])
	end
	if M.ScreenKit then
		M.ScreenKit.Setup(ctx, { HubAction = hubAction, Open = openScreen, Toast = toast })
	end
	if not UITheme.sfx then -- AudioController (S6) replaces this; until then route UI clicks through Signals.Sfx
		UITheme.sfx = function(name)
			ctx.State.PlaySfx(if name == "click" then "UIClick" else name)
		end
	end

	if M.ScreenManager then
		M.ScreenManager.Mount(playerGui, ctx)
		if M.ScreenKit then -- a screen whose module failed to load keeps its Wave 1 placeholder
			for _, s in SCREENS do
				local mod = M[s[2]]
				if mod and type(mod.Build) == "function" then
					M.ScreenManager.Register(s[1], { Title = s[3], Header = s[4], Stud = s[5], Build = mod.Build })
				end
			end
		end
		-- Studio-only QA seam (tools/screens_sweep.py): set LocalPlayer attribute QAOpenScreen to a screen name to open
		-- it, "" to close. Mouse clicks miss under device emulation, so phone layouts are opened this way.
		if game:GetService("RunService"):IsStudio() then
			local lp = game:GetService("Players").LocalPlayer
			lp:GetAttributeChangedSignal("QAOpenScreen"):Connect(function()
				local n = lp:GetAttribute("QAOpenScreen")
				if type(n) == "string" and n ~= "" then
					openScreen(n)
				else
					M.ScreenManager.Close(true)
				end
			end)
			-- QAPress = a candy button's path under PlayerGui ("Screens.Dim.Panel.Body.Tabs.Tab_Boosts") presses it
			lp:GetAttributeChangedSignal("QAPress"):Connect(function()
				local path = lp:GetAttribute("QAPress")
				local inst: Instance? = playerGui
				for part in string.gmatch(if type(path) == "string" then path else "", "[^%.]+") do
					inst = inst and inst:FindFirstChild(part)
				end
				local fn = if inst and inst ~= playerGui and UITheme.QAActions then UITheme.QAActions[inst] else nil
				if fn then
					task.spawn(fn)
				end
			end)
		end
	end
	if M.Toasts then
		M.Toasts.Mount(playerGui)
		ctx.State.Signals.FlightStateChanged:Connect(function(new)
			M.Toasts.SetHeld(new == "Diving" or new == "Revealing") -- from the stamina-0 stall to the end of the reveal
		end)
		M.Toasts.OnTap = function(kind, data)
			if kind == "ClosestUpgrade" then
				openScreen("Wings")
			elseif kind == "Salute" and M.SaluteUI then
				M.SaluteUI.Answer(data)
			end
		end
	end
	if M.LuckBanner then
		M.LuckBanner.Mount(playerGui, {
			CanShow = function()
				local cine = ctx.Get("Cinematics")
				return ctx.State.FlightState == "Hub" and not (M.ScreenManager and M.ScreenManager.IsOpen()) and not (cine and cine.IsPlaying())
					and Players.LocalPlayer:GetAttribute("Training") ~= true -- Day 14: not over the training minigame
			end,
			Sfx = ctx.State.PlaySfx,
			OnChange = function()
				if lastMt then
					layout(lastMt)
				end
			end,
		})
		ctx.State.Signals.FlightStateChanged:Connect(function(new)
			if new == "Hub" then
				task.delay(0.35, M.LuckBanner.Wake) -- after the reveal's way out
			end
		end)
		if M.ScreenManager then
			M.ScreenManager.Closed:Connect(function()
				task.delay(0.2, M.LuckBanner.Wake)
			end)
		end
	end
	if M.LaunchUI then
		M.LaunchUI.Mount(playerGui) -- idempotent: FlightClient mounts it too
	end
	if M.RevealUI then
		M.RevealUI.Mount(playerGui)
	end

	hud = UITheme.screenGui(playerGui, "HUD", 10)
	-- Day 16 (owner: copy Snipe for Baddies' layout): the minis sit in the Roblox top bar row like Snipe's extras, in
	-- their own gui. It follows the HUD gui (reveal and launch switch that off) and steps aside while training.
	local top = UITheme.screenGui(playerGui, "TopbarHUD", 12)
	top.ScreenInsets = Enum.ScreenInsets.TopbarSafeInsets
	if M.Currency then
		M.Currency.Mount(hud)
	end
	buildRight(hud) -- before the sidebar: the Pets plate mounts into the right column, the odds button onto the Luck row
	if M.Sidebar then
		M.Sidebar.Mount(hud, { OnOpen = openScreen, Right = right.Group, Top = top })
	end
	local function syncTop()
		top.Enabled = hud.Enabled and lp:GetAttribute("Training") ~= true
	end
	hud:GetPropertyChangedSignal("Enabled"):Connect(syncTop)
	lp:GetAttributeChangedSignal("Training"):Connect(function()
		syncTop()
		if lastMt then
			layout(lastMt) -- coach line off / back, toasts under the training counter
		end
	end)
	syncTop()
	-- the right column and the sidebar hide under an open window, like Snipe for Baddies' menus: on phones the window
	-- covered the sidebar's right column and cut its labels ("Wing", "Dail"). Day 16: the top bar minis too.
	local lpRight = Players.LocalPlayer
	for _, g in { right.Group, M.Sidebar and M.Sidebar.Group(), M.Sidebar and M.Sidebar.Minis() } do
		if g then
			g:SetAttribute("HideUnderModal", true) -- DynamicHUDController's chrome fade keeps these away too
		end
	end
	lpRight:GetAttributeChangedSignal("UIModalOpen"):Connect(function()
		local open = lpRight:GetAttribute("UIModalOpen") == true
		right.Group.Visible = not open
		local sg = M.Sidebar and M.Sidebar.Group()
		if sg then
			sg.Visible = not open
		end
		local mg = M.Sidebar and M.Sidebar.Minis()
		if mg then
			mg.Visible = not open
		end
	end)
	buildEvents(hud)
	buildCoach(hud)
	buildWelcome(hud)
	if M.OfferCard then
		M.OfferCard.Mount(hud, { State = ctx.State, OpenScreen = openScreen, HubAction = hubAction, Busy = function()
			local cine = ctx.Get("Cinematics")
			return hudMode ~= "Hub" or (M.ScreenManager ~= nil and M.ScreenManager.IsOpen()) or (M.LuckBanner ~= nil and M.LuckBanner.IsUp()) or (cine ~= nil and cine.IsPlaying())
				or Players.LocalPlayer:GetAttribute("Training") == true
		end, OnChange = function()
			if lastMt then
				layout(lastMt)
			end
		end })
	end
	if M.SaluteUI then
		M.SaluteUI.Mount(hud, { HubAction = hubAction, Toast = toast, State = ctx.State, RightRect = function()
			return right.Rect
		end })
	end
	UITheme.watchLayout(hud, layout)

	local S = ctx.State.Signals
	S.OpenScreen:Connect(function(name, args)
		openScreen(name, args)
	end)
	S.Toast:Connect(function(kind, data)
		toast(kind, data)
	end)
	S.HubActionResult:Connect(onHubResult)
	local lastMajor = nil
	S.WorldEvent:Connect(function(state)
		local id = type(state) == "table" and state.activeEvent or nil
		if id and id ~= lastMajor and M.LuckBanner then
			local ev = majorById(id)
			if ev then
				M.LuckBanner.Event(ev, (tonumber(state.endsAtUnix) or 0) - workspace:GetServerTimeNow())
			end
		end
		lastMajor = id
		worldEvent = state
		updateEvents()
	end)
	S.SettingsChanged:Connect(applySettings)
	S.ProfileChanged:Connect(updateBadges)

	lp:GetAttributeChangedSignal("EffectiveLuck"):Connect(updateLuck)
	lp:GetAttributeChangedSignal("OverdriveCharge"):Connect(updateOverdrive)
	lp:GetAttributeChangedSignal("OverdriveRemaining"):Connect(updateOverdrive)
	lp:GetAttributeChangedSignal("RestedSeconds"):Connect(updateRested)
	lp:GetAttributeChangedSignal("SaluteBuffEndsUnix"):Connect(updateBuff)
	for _, attr in { "Stardust", "WingTier", "DataLoaded", "PetCount", "BagCapacity" } do
		lp:GetAttributeChangedSignal(attr):Connect(updateBadges)
	end

	if M.WorldBillboards then
		M.WorldBillboards.Init(ctx, { OpenScreen = openScreen, HubAction = hubAction })
	end

	applySettings()
	updateLuck()
	updateOverdrive()
	updateRested()
	updateBuff()
	updateBadges()
	updateEvents()
end

function HUDController.Start(ctx)
	if M.WorldBillboards then
		task.spawn(M.WorldBillboards.Run)
	end
	if M.OfferCard then
		task.spawn(M.OfferCard.Run)
	end
	if M.SaluteUI then
		task.spawn(M.SaluteUI.Run, ctx and ctx.PerfStats and ctx.PerfStats.Wrap)
	end
	task.spawn(function() -- Rested welcome once per session, after the save has loaded
		local lp = Players.LocalPlayer
		local t0 = os.clock()
		while lp:GetAttribute("DataLoaded") ~= true and os.clock() - t0 < 30 do
			task.wait(0.5)
		end
		task.wait(1.5)
		local secs = tonumber(lp:GetAttribute("RestedSeconds")) or 0
		if lp:GetAttribute("DataLoaded") == true and secs > 0 then
			showWelcome(secs)
		end
	end)
	while true do
		task.wait(1)
		local ok, err = pcall(function()
			updateEvents()
			updateOverdrive()
			updateBadges()
			updateBuff()
		end)
		if not ok then
			warn("[HUDController] tick failed: " .. tostring(err))
		end
	end
end

return HUDController
