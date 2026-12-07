--!nocheck
-- HUDController (S5, Wave 1): mounts every Wave 1 UI piece once in Init (no yields) and wires ClientState signals and
-- LocalPlayer attributes. ScreenGuis (all ResetOnSpawn = false, CoreUISafeInsets): HUD 10, FlightHUD 11
-- (DynamicHUDController), LaunchUI 20, Toasts 30, Screens 40, RevealUI 50.
--   HUD: borderless currencies (UI/Currency), left sidebar Shop / Wings / Index / Pets / Daily with red "!" badges
--   (UI/Sidebar), top-right column: Luck pill "x1.25 LUCK" + VIEW ODDS, Overdrive button (fills with OverdriveCharge,
--   gentle glow pulse at 100, sends HubAction "ActivateOverdrive"), Rested Bonus card (CLAIM -> "ClaimRestedBonus");
--   event countdown chips (bottom-right on desktop, top centre on touch) from Signals.WorldEvent.
--   Toasts for Signals.Toast and HubActionResult failures; screens via UI/ScreenManager (Wave 1 placeholders).
-- Touch layout keeps every interactive element out of the bottom-left thumbstick and bottom-right jump zones.
-- DynamicHUDController fades the chrome groups (HUDController.GetChrome) during flight.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))

local HUDController = {}

local C = UITheme.Colors
local SILENT = { RequestSnapshot = true, SetSettings = true, SetFtueStep = true, ReturnToHub = true }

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
	if M.Toasts then
		M.Toasts.Push(kind, data)
	end
end
HUDController.Toast = toast

---------------------------------------------------------------------------------------------------------- settings
local function settings()
	return (ctxRef and ctxRef.State.Settings) or {}
end

local function getToggle(key)
	local s = settings()
	if key == "HudMode" then
		return s.HudMode == "Dynamic"
	end
	return s[key] == true
end

local function onToggle(key, on)
	if key == "HudMode" then
		hubAction("SetSettings", { HudMode = if on then "Dynamic" else "Standard" })
	else
		hubAction("SetSettings", { [key] = on == true })
	end
end

local function applySettings()
	if UITheme.setReducedMotion then
		UITheme.setReducedMotion(settings().ReducedMotion == true)
	end
	if M.Sidebar then
		M.Sidebar.SyncToggles(getToggle)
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
	local pillW, pillH = 0.26 * k, (if t then 0.065 else 0.078) * k
	local odS = (if t then 0.085 else 0.095) * k
	local oddsW, oddsH = (if t then 0.17 else 0.15) * k, (if t then 0.07 else 0.05) * k
	local restW, restH = 0.29 * k, (if t then 0.1 else 0.092) * k
	local gap, edge, top = 0.014 * k, 0.01 * k, 0.045 * k
	local rw = math.max(pillW, odS + gap + oddsW, restW) + 0.06 * k
	local xr = rw - edge
	local y2 = top + pillH + gap
	local restedOn = right.Rested.Visible
	local y3 = y2 + odS + gap
	local rh = (if restedOn then y3 + restH else y2 + odS) + 0.02 * k
	g.Size = UDim2.fromScale(rw, rh)
	g.Position = UDim2.fromScale(1 - UITheme.ux(mt, 0.012), 0.025)
	-- row 1: Luck pill, clover breaking out of its top-left corner (REF-175)
	UITheme.placeU(right.Luck, rw, rh, xr - pillW / 2, top + pillH / 2, pillW, pillH)
	local cs = pillH * 1.45
	UITheme.placeU(right.Clover, rw, rh, xr - pillW + cs * 0.3, top + pillH * 0.3, cs, cs)
	-- row 2: Overdrive button, VIEW ODDS
	UITheme.placeU(right.OddsHolder, rw, rh, xr - oddsW / 2, y2 + odS / 2, oddsW, oddsH)
	UITheme.placeU(right.OD.Holder, rw, rh, xr - oddsW - gap - odS / 2, y2 + odS / 2, odS, odS)
	-- row 3: Rested Bonus card
	UITheme.placeU(right.Rested, rw, rh, xr - restW / 2, y3 + restH / 2, restW, restH)
end

local function updateLuck()
	if not right.LuckLabel then
		return
	end
	local v = tonumber(Players.LocalPlayer:GetAttribute("EffectiveLuck")) or 1
	local txt = if M.UIText then M.UIText.mult(v) else string.format("x%.2f", v)
	right.LuckLabel.Text = txt .. " LUCK"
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
	od.Fill.Visible = state == "Charging" and charge > 0
	if od.State ~= state then
		od.State = state
		local pair = if state == "Active" then UITheme.Gradients.Purple elseif state == "Ready" then UITheme.Gradients.Gold else UITheme.Gradients.Slate
		od.Grad.Color = ColorSequence.new(pair[1], pair[2])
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

local function buildRight(parent)
	local g = UITheme.cluster(parent, "Right", Vector2.new(1, 0), "pinned to the top-right safe corner", 3, true)
	right.Group = g

	local pill = UITheme.pill(g, { Name = "Luck", Kind = "Luck", Text = "x1 LUCK", Corner = 0.5, Stroke = 0.08, ZIndex = 4, LabelSize = UDim2.fromScale(0.6, 0.66) })
	local pg = pill:FindFirstChildOfClass("UIGradient")
	if pg then
		pg.Rotation = 0 -- purple -> magenta left to right (REF-175)
	end
	local ll = pill:FindFirstChild("Label")
	if ll then
		ll.Position = UDim2.fromScale(0.655, 0.5)
	end
	right.Luck, right.LuckLabel = pill, ll
	right.Clover = UITheme.icon(g, "icon_luck", { Name = "Clover", ZIndex = 8 })

	right.OddsHolder = UITheme.frame(g, { Name = "OddsHolder", Transparency = 1, ZIndex = 4 })
	UITheme.candyButton(right.OddsHolder, { Name = "ViewOdds", Text = "VIEW ODDS", Kind = "Sky", Size = UDim2.fromScale(1, 1), Corner = 0.35, Stroke = 0.08, TextStroke = 0.1, ZIndex = 5, OnActivated = function()
		openScreen("Odds")
	end })

	-- Overdrive: slate while charging (gold fill rises inside), gold + glow at 100, purple with a timer while active
	local holder = UITheme.frame(g, { Name = "OverdriveHolder", Transparency = 1, ZIndex = 4 })
	local glow = UITheme.frame(holder, { Name = "Glow", Color = C.Gold, Transparency = 0.4, Size = UDim2.fromScale(1.16, 1.16), ZIndex = 4, Visible = false })
	UITheme.corner(glow, 0.3)
	local btn = UITheme.candyButton(holder, { Name = "Overdrive", Text = "0%", Kind = "Slate", Size = UDim2.fromScale(1, 1), Corner = 0.24, Stroke = 0.07, TextStroke = 0.12, ZIndex = 5, OnActivated = onOverdrivePressed })
	local label = btn:FindFirstChild("Label")
	label.Size = UDim2.fromScale(0.94, 0.3)
	label.Position = UDim2.fromScale(0.5, 0.8)
	label.ZIndex = btn.ZIndex + 6
	local fill = UITheme.frame(btn, { Name = "Charge", Anchor = Vector2.new(0.5, 1), AnchorReason = "fills upward from the bottom", Position = UDim2.fromScale(0.5, 0.97), Size = UDim2.fromScale(0.9, 0), Color = C.Gold, Transparency = 0.3, ZIndex = btn.ZIndex + 1, Visible = false })
	UITheme.corner(fill, 0.2)
	UITheme.icon(btn, "icon_overdrive", { Name = "Bolt", Size = UDim2.fromScale(0.62, 0.62), Position = UDim2.fromScale(0.5, 0.4), ZIndex = btn.ZIndex + 3 })
	right.OD = { Holder = holder, Glow = glow, Button = btn, Label = label, Fill = fill, Grad = btn:FindFirstChildOfClass("UIGradient") }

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
local LINE_R = 0.34 / 0.042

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
	local s = if mt.Touch then mt.Soft else 1
	g.Size = UDim2.fromScale(0.34 * s, (2 * 0.042 + 0.01) * s)
	if mt.Touch then
		g.AnchorPoint = Vector2.new(0.5, 0)
		g.Position = UDim2.fromScale(0.5, 0.025)
	else
		g.AnchorPoint = Vector2.new(1, 1)
		g.Position = UDim2.fromScale(1 - UITheme.ux(mt, 0.012), 0.975)
	end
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
			b = { "SURGE " .. (if z then z.ShortName else "") .. "  " .. UITheme.fmtClock(surgeEnds - now), C.Cash }
		elseif type(pb) == "table" and (tonumber(pb.EndsAtUnix) or 0) > now then
			local add = if M.UIText then M.UIText.luckAdd(pb.LuckAdd) else ""
			b = { tostring(pb.Name or "BOOST") .. " " .. add .. "  " .. UITheme.fmtClock(pb.EndsAtUnix - now), C.Gold }
		end
	end
	local touch = lastMt and lastMt.Touch
	local shown = {}
	for i = 1, 2 do -- (a table literal { a, b } would skip a nil first line)
		local data = if i == 1 then a else b
		local line = events.Lines[i]
		if data then
			line.Label.Text = data[1]
			line.Label.TextColor3 = data[2]
			line.Frame.Visible = true
			table.insert(shown, line)
		else
			line.Frame.Visible = false
		end
	end
	-- desktop stacks up from the bottom-right corner, touch stacks down from the top centre
	local total = 2 * 0.042 + 0.01
	for j, line in shown do
		local slot = if touch then j else (2 - #shown + j)
		line.Frame.Position = UDim2.fromScale(0.5, ((slot - 1) * 0.052 + 0.021) / total)
	end
end

local function buildEvents(parent)
	local g = UITheme.cluster(parent, "Events", Vector2.new(1, 1), "pinned to the bottom-right safe corner (top centre on touch)", 3, true)
	events.Group = g
	local total = 2 * 0.042 + 0.01
	for i, icon in { "icon_timer", "icon_luck" } do
		local f, _, label = UITheme.iconLabel(g, icon, { Name = "Line" .. i, Ratio = LINE_R, IconScale = 1.05, Size = UDim2.fromScale(1, 0.042 / total), Text = "", Stroke = 0.12, ZIndex = 4, Visible = false })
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
				if def.Section == z.Id then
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
	local last = tonumber(p.LastDailyClaimUnix)
	sb.SetBadge("Daily", loaded and last ~= nil and (last <= 0 or workspace:GetServerTimeNow() - last >= EventsConfig.Daily.CooldownHours * 3600))
	sb.SetBadge("Index", loaded and indexClaimable(p))
	local nextWing = WingsConfig.List[(tonumber(lp:GetAttribute("WingTier")) or 1) + 1]
	sb.SetBadge("Wings", loaded and nextWing ~= nil and (tonumber(lp:GetAttribute("Stardust")) or 0) >= nextWing.Cost)
end

---------------------------------------------------------------------------------------------------------- results
local function onHubResult(action, ok, info)
	if ok then
		if action == "ClaimRestedBonus" and type(info) == "table" and tonumber(info.Stardust) then
			toast("Reward", { Text = "Rested Bonus: +" .. UITheme.fmtShort(info.Stardust) .. " Stardust!" })
		elseif action == "ActivateOverdrive" then
			local od = EventsConfig.Overdrive
			toast("Reward", { Text = string.format("OVERDRIVE! x%d Wing Power, +%d%% Luck", od.WingPowerMult, math.floor(od.LuckAdd * 100 + 0.5)) })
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

---------------------------------------------------------------------------------------------------------- layout
local function layout(mt)
	lastMt = mt
	local ml = UITheme.ux(mt, 0.012)
	if mt.Touch then
		local sideH = if M.Sidebar then M.Sidebar.Layout(mt, ml, 0.025) else 0
		if M.Currency then
			-- flight / reveal hide the sidebar, so the numbers move up into the empty top-left corner
			M.Currency.Layout(mt, ml, if hudMode == "Flight" then 0.025 else 0.025 + sideH + 0.025, Vector2.new(0, 0))
		end
	else
		if M.Sidebar then
			M.Sidebar.Layout(mt, 0, 0.47)
		end
		if M.Currency then
			M.Currency.Layout(mt, ml, 0.975, Vector2.new(0, 1))
		end
	end
	local cf = M.Currency and M.Currency.Frame()
	if cf then -- touch launch prep: the power card takes the top-left, the numbers wait until take-off
		cf.Visible = not (mt.Touch and hudMode == "Launch")
	end
	layoutRight(mt)
	layoutEvents(mt)
	updateEvents()
	if M.Toasts then
		M.Toasts.SetFrame(if mt.Touch then 0.2 else 0.115, if mt.Touch then 0.62 else 0.92)
	end
end

---------------------------------------------------------------------------------------------------------- public
-- CanvasGroups that DynamicHUDController fades (sidebar, right column, event chips)
function HUDController.GetChrome()
	local out = {}
	for _, g in { M.Sidebar and M.Sidebar.Group(), right.Group, events.Group } do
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
	hudMode = mode
	if lastMt then
		layout(lastMt)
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
	for _, name in { "UIText", "ScreenManager", "Toasts", "Currency", "Sidebar", "LaunchUI", "RevealUI", "WorldBillboards" } do
		M[name] = loadUI(name)
	end
	if not UITheme.sfx then -- AudioController (S6) replaces this; until then route UI clicks through Signals.Sfx
		UITheme.sfx = function(name)
			ctx.State.PlaySfx(if name == "click" then "UIClick" else name)
		end
	end

	if M.ScreenManager then
		M.ScreenManager.Mount(playerGui, ctx)
		M.ScreenManager.Register("Settings", { Title = "SETTINGS", Header = "HeaderBlue", Build = function(body)
			return if M.Sidebar then M.Sidebar.BuildSettings(body) else nil
		end })
	end
	if M.Toasts then
		M.Toasts.Mount(playerGui)
	end
	if M.LaunchUI then
		M.LaunchUI.Mount(playerGui) -- idempotent: FlightClient mounts it too
	end
	if M.RevealUI then
		M.RevealUI.Mount(playerGui)
	end

	hud = UITheme.screenGui(playerGui, "HUD", 10)
	if M.Currency then
		M.Currency.Mount(hud)
	end
	if M.Sidebar then
		M.Sidebar.Mount(hud, { OnOpen = openScreen, OnToggle = onToggle, GetToggle = getToggle })
	end
	buildRight(hud)
	buildEvents(hud)
	UITheme.watchLayout(hud, layout)

	local S = ctx.State.Signals
	S.OpenScreen:Connect(function(name, args)
		openScreen(name, args)
	end)
	S.Toast:Connect(function(kind, data)
		toast(kind, data)
	end)
	S.HubActionResult:Connect(onHubResult)
	S.WorldEvent:Connect(function(state)
		worldEvent = state
		updateEvents()
	end)
	S.SettingsChanged:Connect(applySettings)
	S.ProfileChanged:Connect(updateBadges)

	lp:GetAttributeChangedSignal("EffectiveLuck"):Connect(updateLuck)
	lp:GetAttributeChangedSignal("OverdriveCharge"):Connect(updateOverdrive)
	lp:GetAttributeChangedSignal("OverdriveRemaining"):Connect(updateOverdrive)
	lp:GetAttributeChangedSignal("RestedSeconds"):Connect(updateRested)
	for _, attr in { "Stardust", "WingTier", "DataLoaded" } do
		lp:GetAttributeChangedSignal(attr):Connect(updateBadges)
	end

	if M.WorldBillboards then
		M.WorldBillboards.Init(ctx, { OpenScreen = openScreen, HubAction = hubAction })
	end

	applySettings()
	updateLuck()
	updateOverdrive()
	updateRested()
	updateBadges()
	updateEvents()
end

function HUDController.Start(_ctx)
	if M.WorldBillboards then
		task.spawn(M.WorldBillboards.Run)
	end
	while true do
		task.wait(1)
		local ok, err = pcall(function()
			updateEvents()
			updateOverdrive()
			updateBadges()
		end)
		if not ok then
			warn("[HUDController] tick failed: " .. tostring(err))
		end
	end
end

return HUDController
