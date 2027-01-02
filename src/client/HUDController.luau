--!nocheck
-- HUDController (S5, Wave 1): mounts every Wave 1 UI piece once in Init (no yields) and wires ClientState signals and
-- LocalPlayer attributes. ScreenGuis (all ResetOnSpawn = false, CoreUISafeInsets): HUD 10, FlightHUD 11
-- (DynamicHUDController), LaunchUI 20, Toasts 30, Screens 40, RevealUI 50.
--   HUD: borderless currencies (UI/Currency), left sidebar Shop / Index / Pets / Daily with red "!" badges
--   (UI/Sidebar), top-right column: Luck pill "x1.25 LUCK" (a readout; Day 18 removed the Drop Odds page), Rested Bonus card
--   (CLAIM -> "ClaimRestedBonus");
--   event countdown chips (bottom-right on desktop, top centre on touch) from Signals.WorldEvent.
--   Toasts for Signals.Toast and HubActionResult failures (and Wave 2 successes); a ClosestUpgrade toast opens the
--   Wing Shop on tap. Wave 2 screens (UI/*Screen, shared helpers in UI/ScreenKit) register with UI/ScreenManager:
--   Wings, Index, Pets, AutoDelete, Odds, Daily, Shop, Settings.
-- Touch layout keeps every interactive element out of the bottom-left thumbstick and bottom-right jump zones: the
-- sidebar + currency block is centred in the band TOUCH_BAND of the safe-area height on the left edge.
-- DynamicHUDController fades the chrome groups (HUDController.GetChrome) during flight.
-- Wave 3: coach line (SetCoach, top centre, hub only; touch event chips and toasts move down under it; UI/NextStep writes it on a first visit),
-- SetChromeHidden (TutorialClient hides Shop / Index / Daily until the first upgrade), the teleport offer card (UI/OfferCard, in the coach pill's place) and a "Welcome back!" card next to the Rested Bonus card for 6 s after joining with RestedSeconds > 0.
-- Day 16 (owner: copy Snipe for Baddies' layout): Shop / Index plates at the left middle, the gold Pets plate at the
-- right middle with the Rested card under it, Gifts / Daily / Settings as round minis in the
-- Roblox top bar row (ScreenGui TopbarHUD 12, TopbarSafeInsets), Luck as the money stack's top row
-- and one boost line under the stack. Touch: the stack sits beside the column at the top of TOUCH_BAND.
-- While the player trains (attribute Training) they fly (the Wind Tunnel, 2026-12-22): the money, the right column, the sidebar and the
-- top bar minis are away, the dynamic island stays (on a phone in the top bar row then, the upgrade cards need the room);
-- no coach line, toasts under the tunnel's counter.
-- Day 17 (owner): Pets moved into the left column (UI/Sidebar), so the right column holds Rested only; the event line
-- became Tap Simulator REBORN's boost capsule at the top centre (round discs with their time left, see events).
-- 2027-01-01 (owner: "The top bar becomes 2 rows way too fast"; "in the top island just it has a literal vertical pipe like thing | that splits
-- between them"): one row, what belongs to the server (the events, the Surge, Frostfall), then what the player himself has on (UI/EffectsBar).
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SocialService = game:GetService("SocialService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local AirshipConfig = require(Config:WaitForChild("AirshipConfig"))
local Impact = require(script.Parent:WaitForChild("UI"):WaitForChild("Impact"))
local WindowScene = require(script.Parent:WaitForChild("UI"):WaitForChild("WindowScene"))
local TierArt = require(script.Parent:WaitForChild("UI"):WaitForChild("TierArt"))
local EventArrival = require(script.Parent:WaitForChild("Flight"):WaitForChild("EventArrival"))

local HUDController = {}

local C = UITheme.Colors
local SILENT = { RequestSnapshot = true, Note = true, SetSettings = true, PauseBoost = true, SetFtueStep = true, ReturnToHub = true, Flap = true, ChooseRescue = true, AutoFly = true, Ask = true, UseCode = true }
local WELCOME_SECONDS = 6
local TOUCH_BAND = { 0.02, 0.6 } -- free left-edge band on touch (gui height): above the dynamic thumbstick zone
local EDGE = 0.0185 -- Day 16: Snipe's side margin in layout units (A_541)
-- ScreenManager name -> { module, title, header gradient }. UI LOCK (References/H_Lobby_UI_Lock/LOCK_GUIDE.md): the
-- header colour is fixed per screen (magenta Pets / Index / Wings, gold Shop, red delete and Daily, slate Settings);
-- every window body is the same charcoal panel (the studded-slab column is gone).
local SCREENS = {
	{ "Wings", "WingShopScreen", "WINGS", "HeaderMagenta" },
	{ "Index", "IndexScreen", "PET INDEX", "HeaderMagenta" },
	{ "Pets", "PetsScreen", "PETS", "HeaderMagenta" },
	{ "AutoDelete", "AutoDeleteScreen", "AUTO DELETE", "HeaderRed" },
	{ "Daily", "DailyScreen", "DAILY REWARDS", "HeaderRed" },
	{ "Gifts", "PlaytimeScreen", "PLAYTIME GIFTS", "HeaderGreen" },
	{ "Offline", "OfflineScreen", "WELCOME BACK!", "HeaderGreen" }, -- 2026-12-23: what the time away earned; the Rested card opens it too
	{ "Shop", "ShopScreen", "SHOP", "HeaderGold" },
	{ "SkyTree", "SkyTreeScreen", "SKY TREE", "HeaderGreen" }, -- Day 23: the upgrade hut beside the Wing Shop (WorldBillboards opens it)
	{ "Frost", "FrostScreen", "FROSTFALL", "HeaderBlue" }, -- the three-week event: its stand's prompt opens it
	{ "Airship", "AirshipScreen", "AIRSHIP", "HeaderCyan" }, -- the pet airship of section 10: its dock's prompt opens it
	{ "Settings", "SettingsScreen", "SETTINGS", "HeaderSilver" },
	{ "Admin", "AdminScreen", "ADMIN", "HeaderRed" }, -- 2027-01-01: the maker's own (a row in his Settings opens it)
}

local ctxRef = nil
local M = {} -- loaded UI modules by name
HUDController.UI = M
local hud = nil
local lastMt = nil
local right = {}
local events = { Shown = {}, Bottom = 0 } -- Day 17: the boost capsule (see events)
local layout -- forward: updateEvents re-runs the layout pass when the capsule gains or loses a disc
local calm -- forward: the hub with nothing over it (Init)
local worldEvent = nil
local hubRemote = nil
local hudMode = "Hub" -- "Hub" | "Launch" | "Flight" (DynamicHUDController, from FlightState)
local coach = { H = 0, Top = 0.025 } -- tutorial pill: Group, Body, Label, Icon, IconName, Text, Top and H (layout units, H 0 = hidden), Offer (the offer card has its place), MaxW
local welcome = {} -- Rested welcome card: Group, Body, Sub, On
-- 2026-12-27 (owner: on phones popups lie on other parts of the UI): a phone's zones. The money corner has the left, the thumbs have the
-- lower corners; between them, under the boost pill, is the stage: the offer card or the luck banner, one at a time, as near to the
-- middle as it fits. While one stands there, or CALL THEM BACK or an open boost tip does, the right column slides away. Notices go under
-- all of it; where there is no room for a stack (flight, launch, training, a window) one at a time.
local stageFrom, STAGE_TO, ASIDE = 0, 0.985, { 1.15, 3 } -- the stage's edges, shares of the width; ASIDE = off the screen at the right

-- on a phone these come first; the offers and the banners after them
local function phoneBusy()
	local lp = Players.LocalPlayer
	if lastMt == nil or not lastMt.Touch then
		return lp:GetAttribute("CallBack") == true and lp:GetAttribute("CallBackDocked") ~= true -- a wide screen has room for the rest
	end
	return welcome.Past ~= true or welcome.On == true or (right.Grown ~= nil and right.Grown.Visible) or lp:GetAttribute("CallBack") == true
end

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
	if kind == "TopSpot" then
		if M.LuckBanner and type(data) == "table" then
			M.LuckBanner.Top(data)
		end
		return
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
	-- Rested card under it (the Luck line moved to the money stack). Touch starts at gui y 0.04
	-- with plates as big as the left column's, so the column ends near y 0.36, well above the jump button.
	-- Day 17 (owner: "Move the pets UI to the left with the rest"): the Pets plate left; the Rested card heads the column
	local restW, restH = (if t then 0.36 else 0.27) * k, (if t then 0.1 else 0.07) * k
	local gap = if t then 0.02 else 0.0155
	local rim = 0.012 -- room inside the group it fades in (that clips) for the card's edge
	local restedOn = right.Rested.Visible
	local grown = if right.Grown and right.Grown.Visible then right.Grown else nil -- the levels the Sky Tree grew meanwhile (OfflineScreen)
	local gw, gh = 0, 0
	if grown then
		gw, gh = M.OfflineScreen.CardSize()
		gw, gh = gw * k, gh * k
	end
	-- the hidden Rested card no longer widens the column (its empty box narrowed the coach pill on phones)
	local rw = math.max(if restedOn then restW else 0, gw) + 2 * rim
	local y3 = rim -- Rested top
	local y4 = y3 + (if restedOn then restH + gap else 0) -- the grown levels' top
	local rh = (if grown then y4 + gh elseif restedOn then y3 + restH else 0) + rim
	local top = (if t then 0.04 else 0.47 - restH / 2) - rim
	local x1 = 1 - UITheme.ux(mt, EDGE - rim)
	local xr = rw - rim
	g.Size = UDim2.fromScale(rw, rh)
	UITheme.placeU(right.Rested, rw, rh, xr - restW / 2, y3 + restH / 2, restW, restH)
	if grown then
		UITheme.placeU(grown, rw, rh, xr - gw / 2, y4 + gh / 2, gw, gh)
	end
	-- the column's footprint in gui scale (the coach pill stays left of it)
	local x0 = x1 - rw * mt.H / mt.W
	right.Rect = { x0, top, x1, top + rh }
	right.Inner = { x0 - UITheme.ux(mt, gap), x1 - UITheme.ux(mt, rim + restW + gap), top + y3 + restH / 2, restH } -- for the welcome card
end

-- at its place, or slid off the screen while a phone needs the room (layout says when); it comes back by itself
local function placeRight(mt, away)
	local r = right.Rect
	if not r then
		return
	end
	local to = UDim2.fromScale(if away then 1.1 + r[3] - r[1] else r[3], r[2])
	if to == right.To then
		return
	end
	if right.To and not (UITheme.Motion and UITheme.Motion.reduced) then
		TweenService:Create(right.Group, TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = to }):Play()
	else
		right.Group.Position = to
	end
	right.To = to
end

-- after the coach line and the boost pill have their places (2026-12-23: it took the ones they had before, and on a phone
-- it stood behind the offer card)
local function layoutWelcome(mt)
	local t = mt.Touch
	-- Rested welcome card: left of the Rested card (desktop, Day 16). On phones the Rested card sits mid-screen near the
	-- pad's spot on screen, so the card goes beside the column's top instead (sky area right of the money stack)
	local wg = welcome.Group
	if wg and right.Inner then
		local rightX, besideX, midY, restH = table.unpack(right.Inner)
		local on = welcome.On == true and not welcome.Wait and right.Rested.Visible and hudMode == "Hub" and not (t and events.Tip.Visible)
		welcome.Bottom = 0
		if not on then
			wg.Visible = false
		else
			local s = if t then mt.Soft else 1
			local wh = 0.09 * s
			local chars = utf8.len(welcome.Sub.Text) or #welcome.Sub.Text
			local ww = math.max(0.36 * s, 14 * 0.6 * chars / 0.72 / mt.H) -- the sub line fits at ~14 px
			if t then
				local topY = math.max(if coach.H > 0 then coach.Top + coach.H + 0.012 else 0.025, events.Bottom + 0.012) -- Day 17: under the boost capsule
				local room = (rightX - stageFrom) * mt.W / mt.H -- the money stack stays free
				if room < 0.9 * ww then -- the bar of effects has moved the column to the left: under it then
					rightX, topY, room = right.Rect[3], math.max(topY, right.Rect[4]), (right.Rect[3] - stageFrom) * mt.W / mt.H
				end
				ww = math.clamp(ww, wh * 2.5, math.max(wh * 2.5, room))
				wg.AnchorPoint = Vector2.new(1, 0)
				wg.Position = UDim2.fromScale(rightX, topY)
				welcome.Bottom = topY + wh
			else
				wg.AnchorPoint = Vector2.new(1, 0.5)
				wg.Position = UDim2.fromScale(besideX, midY)
				wh = restH / 0.92 -- as high as the Rested card beside it (the card fills 0.92 of its group)
			end
			wg.Size = UDim2.fromScale(ww, wh)
			if not wg.Visible then
				UITheme.fadeGroup(wg, true)
			end
		end
	end
end

-- the luck he sees, the one the rolls use (LuckMath.EffectiveLuck). In flight it climbs: times the run's own (RunLuckX: hoops, start, airship), the
-- section he is in (PetsConfig.SectionLuck) and the Surge while he is in its section
function HUDController.LuckNow()
	local v = tonumber(Players.LocalPlayer:GetAttribute("LuckShown")) or 1
	local run = ctxRef and ctxRef.State and ctxRef.State.Run
	if run then
		v *= (tonumber(Players.LocalPlayer:GetAttribute("RunLuckX")) or 1) * PetsConfig.SectionLuck[tonumber(run.ZoneId) or 1]
		local st = worldEvent
		if type(st) == "table" and st.surgeZoneId and tonumber(st.surgeZoneId) == run.ZoneId and (tonumber(st.surgeEndsAtUnix) or 0) > workspace:GetServerTimeNow() then
			v *= EventsConfig.Surge.LuckX
		end
	end
	return v
end
function HUDController.LuckWords(v)
	return if v < 10 then string.format("x%g", math.floor(10 * v + 0.5) / 10) else M.UIText.luck(v) -- in flight: one digit behind the point, it runs
end

local function updateLuck()
	if not right.LuckLabel then
		return
	end
	right.LuckLabel.Text = M.UIText.luck(HUDController.LuckNow()) -- Day 16: Snipe's luck row shows the number alone next to its clover
end

-- the friend boost in the money stack: the luck of the friends in this server (attribute FriendsHere, FriendServer)
local function updateFriends()
	if M.Currency then
		M.Currency.Friends((tonumber(Players.LocalPlayer:GetAttribute("FriendsHere")) or 0) * EventsConfig.FriendLuckAdd)
	end
end

-- and a tap on it: Roblox's own invite window
local inviting = false -- Roblox has not answered the last tap yet
local function inviteFriends()
	if inviting then
		return
	end
	inviting = true
	local ok, can = pcall(function()
		local allowed = SocialService:CanSendGameInviteAsync(Players.LocalPlayer)
		if allowed and hudMode == "Hub" and hud.Enabled then -- not over a flight or a film that began meanwhile
			SocialService:PromptGameInvite(Players.LocalPlayer)
		end
		return allowed
	end)
	inviting = false
	if not ok then
		warn("[HUDController] game invite failed: " .. tostring(can))
	end
	if not (ok and can) then
		toast("Info", { Text = "You can't send invites right now" })
	end
end

local function updateRested()
	if not right.Rested then
		return
	end
	local lp = Players.LocalPlayer -- AwaySeconds: standing still in the lobby counts too (2026-12-23)
	local secs = math.max(tonumber(lp:GetAttribute("RestedSeconds")) or 0, tonumber(lp:GetAttribute("AwaySeconds")) or 0)
	local show = secs > 0
	right.RestedSub.Text = UITheme.fmtDuration(secs) .. " saved up"
	if right.Rested.Visible ~= show then
		right.Rested.Visible = show
		if lastMt then
			layout(lastMt)
		end
	end
end

local function buildRight(parent)
	local g = UITheme.cluster(parent, "Right", Vector2.new(1, 0), "pinned to the right safe edge", 3, "fade")
	right.Group = g

	-- Day 16 (owner: copy Snipe for Baddies' layout): the Luck line is the money stack's top row (UI/Currency).
	if M.Currency and M.Currency.Luck then
		right.LuckLabel = M.Currency.Luck()
	end

	-- Rested Bonus card
	local card = UITheme.hudTile(UITheme.frame(g, { Name = "Rested", Transparency = 0.15, ZIndex = 4, Visible = false })) -- the sidebar squares' glass (2026-12-22, was flat grey in a black line)
	UITheme.corner(card, 0.2)
	UITheme.label(card, { Name = "Title", Text = "AWAY BONUS", Color = C.Gold, Glint = true, XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.443, 0.34), Position = UDim2.fromScale(0.48, 0.3), ZIndex = 6, Stroke = 0.1 })
	right.RestedSub = UITheme.label(card, { Name = "Sub", Text = "", XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.443, 0.28), Position = UDim2.fromScale(0.48, 0.7), ZIndex = 6, Glow = true })
	UITheme.icon(card, "icon_afk", { Name = "Icon", Size = UDim2.fromScale(0.26, 1.08), Position = UDim2.fromScale(0.136, 0.48), ZIndex = 6 })
	-- 0.82 high = the 46 px a finger needs on a phone (2026-12-23; 0.7 was 40 px)
	local ch = UITheme.frame(card, { Name = "ClaimHolder", Transparency = 1, Size = UDim2.fromScale(0.25, 0.82), Position = UDim2.fromScale(0.845, 0.5), ZIndex = 6 })
	UITheme.candyButton(ch, { Name = "Claim", Text = "CLAIM", Kind = "Lime", Size = UDim2.fromScale(1, 1), Corner = 0.3, Stroke = 0.08, TextStroke = 0.1, ZIndex = 7, OnActivated = function()
		if M.OfflineScreen then
			openScreen("Offline") -- 2026-12-23: the window shows what waits, and its Claim pays it
		else
			hubAction("ClaimRestedBonus", nil)
		end
	end })
	right.Rested = card
	if M.OfflineScreen then
		right.Grown = M.OfflineScreen.Card(g)
	end
end

---------------------------------------------------------------------------------------------------------- events
-- Day 17 (owner: "Have the events look like the indicator in tapping simulator reborn"): Tap Simulator REBORN lists
-- its running boosts in one dark see-through capsule at the top centre, a round icon per boost with its time left in
-- bold white across the icon's foot, no names. Ours: the Sky Event (star rimmed in its colour, or a grey clock counting
-- to the next one), the Surge (rimmed in its section's colour); the player's own boosts have UI/EffectsBar. It replaces Day 16's
-- one Snipe line under the money stack; the coach line stays above it, banners and toasts go under it.
-- Day 21 (owner: "now the dynamic island UI looks way too large" / "make the margin between the top and the island
-- smaller"): discs 0.082 -> 0.062, touch text floor 14 -> 12 px.
-- 2026-12-22 (owner: the HUD "looks a little cheaper" than the game): with one boost the pill stood upright like an egg and
-- its values hung on its rim. Now it is always a lying capsule with the values inside it, on the one edge of every HUD
-- piece, and it stands where TSR's does: in the top bar row, its top level with Roblox's own buttons.
local DISC, DISC_GAP, PILL_H, PILL_SIDE = 0.062, 0.01, 0.08, 0.022 -- layout units (touch: x the text-size scale); TSR's pill is about 12 % of the screen wide
local ISLAND_TOP, TOUCH_TEXT_PX = 0.03, 12 -- ISLAND_TOP: under the top bar row
local BAR_BUTTONS_Y = 12 -- px from the screen's edge to the top of Roblox's own top bar buttons
-- the running event (each has its own picture, the one its banner shows: UI/LuckBanner), the next one, the Surge. Left to right (owner,
-- 2026-12-27: "Make sure that the events are shone on the left side of the dynamic island"): SLOT_ORDER
local EVENT_SLOTS = { "icon_bolt", "icon_star", "icon_cash", "icon_frost", "sun", "corona" }
local EVENT_SLOT = { Storm = 1, Frost = 4, Solar = 5, Eclipse = 6 }
local SLOT_ORDER = { 4, 5, 1, 6, 2, 3 }
-- the timed boosts saved on the profile (playtime gifts, the Shop, the Daily gift), by the key that says when it ends; Add = the key of its luck
local SAVED_BOOSTS = {
	Training = { Key = "TrainBoostExpiresUnix", Sign = "pat_wing", Color = Color3.fromRGB(86, 186, 255), Title = "2x Training", X = ShopConfig.TrainBoost.Mult, Words = "Training" },
	Money = { Key = "MoneyBoostExpiresUnix", Sign = "pat_money", Color = Color3.fromRGB(92, 214, 84), Title = "2x Money", X = 2, Words = "money" },
	Luck = { Key = "PotionLuckExpiresUnix", Sign = "pat_luck", Color = Color3.fromRGB(64, 214, 92), Title = "2x Luck", X = 1 + ShopConfig.LuckPotion.LuckAdd, Words = "luck" },
	Daily = { Key = "DailyLuckExpiresUnix", Sign = "pat_luck", Color = C.Gold, Title = "Daily Luck", Add = "DailyLuckAdd", Words = "luck" },
}

-- "45s" / "2:41" / "1.5h" / "3d" (Tap Simulator REBORN's short timers)
local function shortTime(sec)
	sec = math.max(0, math.floor(tonumber(sec) or 0))
	if sec < 60 then
		return sec .. "s"
	elseif sec < 3600 then
		return UITheme.fmtClock(sec)
	end
	return if sec >= 86400 then string.format("%dd", math.ceil(sec / 86400)) else string.format("%.1fh", sec / 3600)
end
HUDController.ShortTime = shortTime

-- One boost in the pill (owner, 2026-12-21: "Look a tap simulator reborns way of making it and try to recreate their effect
-- with our themes"): the bare icon with its value over the icon's foot. A timed one is smaller, inside a ring that runs
-- down clockwise in the boost's colour. Returns { Frame, Icon, Label, Tint(color), Gauge(share left) }.
local NIGHT = Color3.fromRGB(20, 11, 52) -- the pill, the card's dark end: our violet at night instead of TSR's black
local function discIcon(parent, name, o) -- an icon, or a piece of the tiers' art (UI/TierArt)
	local a = TierArt[name]
	if not a then
		return UITheme.icon(parent, name, o)
	end
	local f = UITheme.frame(parent, { Name = o.Name, Size = o.Size, Position = o.Position, Transparency = 1, ZIndex = o.ZIndex })
	UITheme.aspect(f, 1)
	local im = Instance.new("ImageLabel")
	im.Name, im.AnchorPoint, im.Position, im.Size, im.BackgroundTransparency = "Image", Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1.24, 1.24), 1
	im.Image, im.ImageRectOffset, im.ImageRectSize, im.ZIndex = UITheme.image(a[1]) or "", Vector2.new(a[2], a[3]), Vector2.new(a[4], a[5]), o.ZIndex + 3
	im.Parent = f
	return f
end
local function boostDisc(parent, iconName, z, timed)
	local f = UITheme.frame(parent, { Name = "Disc", Transparency = 1, ZIndex = z })
	local arcs = {}
	local function ring(under, x, y, w, color, alpha)
		local im = Instance.new("ImageLabel")
		im.Name, im.AnchorPoint, im.BackgroundTransparency = "Ring", Vector2.new(0.5, 0.5), 1
		im.Image, im.ImageColor3, im.ImageTransparency = UITheme.image("ui_ring") or "", color, alpha
		im.Position, im.Size, im.ZIndex = UDim2.fromScale(x, y), UDim2.fromScale(w, 1), z + 1
		im.Parent = under
		return im
	end
	if timed then
		ring(f, 0.5, 0.5, 1, Color3.new(0, 0, 0), 0.45)
		for side = 1, 2 do -- the right half of the ring, then the left: each a clipped window on a half-lit ring that turns
			local win = UITheme.frame(f, { Name = "Half", Transparency = 1, Size = UDim2.fromScale(0.5, 1), Position = UDim2.fromScale(if side == 1 then 0.75 else 0.25, 0.5), ZIndex = z + 1 })
			win.ClipsDescendants = true
			local im = ring(win, if side == 1 then 0 else 1, 0.5, 2, C.Gold, 0)
			local g = Instance.new("UIGradient")
			local a, b = if side == 1 then 0 else 1, if side == 1 then 1 else 0
			g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, a), NumberSequenceKeypoint.new(0.5, a), NumberSequenceKeypoint.new(0.501, b), NumberSequenceKeypoint.new(1, b) })
			g.Rotation = 180
			g.Parent = im
			arcs[side] = { Image = im, Grad = g }
		end
	end
	local k = if timed then 0.66 else 1.04
	local icon = discIcon(f, iconName, { Name = "Icon", Size = UDim2.fromScale(k, k), Position = UDim2.fromScale(0.5, if timed then 0.48 else 0.46), ZIndex = z + 1 })
	local label = UITheme.label(f, { Name = "Time", Text = "", Size = UDim2.fromScale(1.4, 0.452), Position = UDim2.fromScale(0.5, 0.9), ZIndex = z + 5, Glow = true })
	return {
		Frame = f,
		Icon = icon,
		IconName = iconName,
		Label = label,
		Tint = function(color)
			for _, arc in arcs do
				arc.Image.ImageColor3 = color
			end
		end,
		Gauge = function(left)
			for side, arc in arcs do
				arc.Grad.Rotation = math.clamp(left * 360 - (side - 1) * 180, 0, 180)
			end
		end,
	}
end

local function majorById(id)
	for _, ev in EventsConfig.Major do
		if ev.Id == id then
			return ev
		end
	end
	return nil
end

-- the pill's place, given its width: its top, and on a phone its middle when it stands in the top bar row. It stands there wherever it
-- fits between Roblox's own buttons and ours (at its left on a PC, at its right on a phone; owner, 2026-12-27: "Move the dynamic island
-- up to the very top of the mobile view if there is space now"), else under the row
local function pillTop(mt, w)
	local minis = M.Sidebar and M.Sidebar.Minis()
	local row = (BAR_BUTTONS_Y - GuiService:GetGuiInset().Y) / mt.H
	if not minis or Players.LocalPlayer:GetAttribute("Training") == true then
		return row
	end
	local x, wide = hud.AbsolutePosition.X, w * mt.H
	if mt.Touch then
		local from, to = (minis.Parent :: any).AbsolutePosition.X + 8 - x, minis.AbsolutePosition.X - 8 - x
		if to - from >= wide then
			return row, math.clamp(mt.W / 2, from + wide / 2, to - wide / 2) / mt.W
		end
		return ISLAND_TOP
	end
	return if minis.AbsolutePosition.X + minis.AbsoluteSize.X > x + (mt.W - wide) / 2 - 8 then ISLAND_TOP else row
end

-- how wide the pill may get: in the top bar row, and under it
local function pillRoom(mt)
	local minis = M.Sidebar and M.Sidebar.Minis()
	local all = 0.94 * mt.W / mt.H
	if not minis or Players.LocalPlayer:GetAttribute("Training") == true then
		return all, all
	end
	local x = hud.AbsolutePosition.X
	if mt.Touch then
		return (minis.AbsolutePosition.X - (minis.Parent :: any).AbsolutePosition.X - 16) / mt.H, (STAGE_TO - stageFrom - 0.035) * mt.W / mt.H
	end
	return (mt.W - 2 * (minis.AbsolutePosition.X + minis.AbsoluteSize.X + 8 - x)) / mt.H, all
end

local function layoutEvents(mt)
	local g = events.Group
	if not g then
		return
	end
	local list = events.Shown
	local n = #list
	local s = if mt.Touch then math.clamp(TOUCH_TEXT_PX / (0.4 * DISC * mt.H), 1, 2) else 1 -- the value text stays readable
	local d, gap, pad = DISC * s, DISC_GAP * s, PILL_SIDE * s
	local w, h = 2 * pad + math.max(0, n * (d + gap) - gap), PILL_H * s
	local own, mine = M.EffectsBar, 0
	if own then
		local only = if Players.LocalPlayer:GetAttribute("Training") == true then "Training" else nil
		local row, under = pillRoom(mt)
		mine = own.Fit(row - w, d, n == 0, only) or own.Fit(under - w, d, n == 0, only) or 0
	end
	w += mine
	events.Inner.Visible = n > 0 or mine > 0
	-- 2026-12-26 (owner: "When there is a popup on the screen, make the pill place above the popup instead of below"): the pill keeps
	-- its place, the offer card and the luck banner come in right under it (layoutCoach, layout)
	local top, middle = pillTop(mt, w)
	-- the pill springs to its new width (TSR's island grows and shrinks as boosts come and go)
	local rim = math.max(0.005, 3 / mt.H, if mt.Touch then (45 / mt.H - h) / 2 else 0) -- the group it fades in clips: room for the pill's edge, and for a finger
	local target = UDim2.fromScale(w + 2 * rim, h + 2 * rim)
	if events.Inner.Visible and g.Size ~= target and not (UITheme.Motion and UITheme.Motion.reduced) and g.Size.X.Scale > 0.02 then
		TweenService:Create(g, TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = target }):Play()
	else
		g.Size = target
	end
	local cx = middle or UITheme.laneX(if mt.Touch then { stageFrom + 0.035, STAGE_TO } else nil, UITheme.ux(mt, w)) -- a phone's long pill stays off the money and the "+$" beside it
	g.Position = UDim2.fromScale(cx, top - rim)
	UITheme.placeU(events.Inner, w + 2 * rim, h + 2 * rim, w / 2 + rim, h / 2 + rim, w, h)
	for i, slot in list do
		-- Day 20 canvas (owner: "make sure its centered correctly for the icons"): the icon and the value across its foot
		-- reach 1.055 d together, and the pair is centred in the pill
		UITheme.placeU(slot.Frame, w, h, pad + d / 2 + (i - 1) * (d + gap), h / 2 - 0.0275 * d, d, d)
	end
	events.Rest = if own then own.Place(mt, pad + math.max(0, n * (d + gap) - gap), w, h) else nil
	if events.Rest then -- the effects that did not fit, opened: under their "+3", at the pill's right end
		local half = UITheme.ux(mt, events.Rest.Size.X.Scale) / 2
		events.Rest.Position = UDim2.fromScale(math.min(cx + UITheme.ux(mt, w / 2) - half, 0.99 - half), top + h + 0.012)
	end
	local r = right.Rect
	if mt.Touch and events.Inner.Visible and r and right.Rested.Visible and cx + UITheme.ux(mt, w / 2 + gap) > r[1] then -- a phone's long pill reaches the Rested card, which goes under it
		local drop = math.max(0, top + h - r[2])
		r[2], r[4] = r[2] + drop, r[4] + drop
	end
	events.S, events.W = s, w
	events.Bottom = if events.Inner.Visible and hudMode == "Hub" then top + h else 0
	events.Height = h
	events.Top = top
	if Players.LocalPlayer:GetAttribute("IslandBottom") ~= events.Bottom then
		Players.LocalPlayer:SetAttribute("IslandBottom", events.Bottom)
	end
end

-- Day 21 (owner: "There should be a ability to see events / status effects you currently have on when you hover them"):
-- hovering a boost (mouse) or tapping it (touch, 2.5 s) drops its card under the pill. 2026-12-21, TSR's card with our
-- theme: dark glass in the boost's own colour with a thin bright edge and a faint feather pattern, the icon on a burst of
-- cloud, the name, a line that fades out, "+27% rarer pets" with the number in the colour, and a clock chip.
-- events.Info[frame] = { Title, Color, Icon, Rows = { { value, words } .. }, Ends?, Soon? (Ends is when it starts), Paused?, Left? }.
local CARD = { W = 0.345, Pad = 0.018, Head = 0.092, Line = 0.02, Row = 0.036, Chip = 0.036 } -- layout units
local TIP_CORNER = 0.085
local function clearTipWorld()
	if events.TipScene then
		events.TipScene.Destroy()
		events.TipScene = nil
	end
	events.TipWorld:ClearAllChildren()
end

local function placeTip()
	local tip, frame = events.Tip, events.TipFor
	if not tip then
		return
	end
	local info = frame and not (M.EffectsBar and M.EffectsBar.InRest(frame)) and events.Info[frame]
	if not info or not frame.Visible then
		tip.Visible, events.TipShown = false, nil
		clearTipWorld()
		return
	end
	local par = tip.Parent
	local pa = par.AbsoluteSize
	if pa.X <= 0 or pa.Y <= 0 then
		return
	end
	local pad = CARD.Pad
	local tx = pad + CARD.Head * 1.16
	local w = math.max(CARD.W, tx + UITheme.wide(info.Title, 0.058) + pad, info.Wide or 0) -- 2026-12-22: every title at one size; the long ones shrank
	local y = pad + CARD.Head + CARD.Line
	local clock = if info.Paused then (if info.Left then "Paused, " .. shortTime(info.Left) .. " left" else "Paused")
		elseif not info.Ends then nil
		elseif info.Soon then "Starts in " .. shortTime(info.Ends - workspace:GetServerTimeNow())
		else shortTime(info.Ends - workspace:GetServerTimeNow()) .. " left"
	local h = y + #info.Rows * CARD.Row + (if clock then CARD.Chip + 0.008 else 0) + pad
	local s = events.S or 1
	if events.TipShown ~= frame or events.TipPaused ~= info.Paused then
		events.TipShown, events.TipPaused = frame, info.Paused
		local c = info.Color
		local lit = c:Lerp(Color3.new(1, 1, 1), 0.22)
		tip.BackgroundColor3 = Color3.new(1, 1, 1)
		events.TipFace.Color = ColorSequence.new(c:Lerp(NIGHT, 0.25), c:Lerp(NIGHT, 0.5))
		events.TipEdge.Color, events.TipLine.BackgroundColor3 = lit, lit
		events.TipPuff.ImageColor3 = c
		-- a boost: its own sign in rows, as on its card in the Shop; else its world: the sky the event brings, the section that surges
		clearTipWorld()
		if info.Sign and M.ScreenKit then
			M.ScreenKit.signs(events.TipWorld, w, h, 0.062, info.Sign, TIP_CORNER)
		else
			events.TipScene = if info.Zone then WindowScene.Section(events.TipWorld, info.Zone, TIP_CORNER) else WindowScene.Mount(events.TipWorld, info.World or "Wings", TIP_CORNER)
			WindowScene.Veil(events.TipWorld, c:Lerp(NIGHT, 0.82), TIP_CORNER, 90, { 0, 0.62, 0.3, 0.62, 0.5, 0.3, 1, 0.3 })
		end
		for name, icon in events.TipIcons do
			icon.Visible = name == info.Icon
		end
		if not events.TipIcons[info.Icon] then
			events.TipIcons[info.Icon] = discIcon(events.TipPuff, info.Icon, { Name = "Icon", Size = UDim2.fromScale(0.74, 0.74), ZIndex = 9 })
		end
		UITheme.placeU(events.TipPuff, w, h, pad + CARD.Head / 2, pad + CARD.Head / 2, CARD.Head * 1.12, CARD.Head * 1.12)
		UITheme.placeU(events.TipTitle, w, h, (tx + w - pad) / 2, pad + CARD.Head / 2, w - pad - tx, 0.058)
		UITheme.placeU(events.TipLine, w, h, w / 2, pad + CARD.Head + CARD.Line * 0.35, w - 2 * pad, 0.0035)
		for i, l in events.TipRows do
			l.Visible = info.Rows[i] ~= nil
			UITheme.placeU(l, w, h, w / 2, y + (i - 0.5) * CARD.Row, w - 2 * pad, CARD.Row * 0.86)
		end
		events.TipChip.Visible = clock ~= nil
		UITheme.pop(tip, 0.8, 0.22)
	end
	events.TipTitle.Text = info.Title
	for i, row in info.Rows do
		events.TipRows[i].Text = string.format('<font color="#%s">%s</font> %s', info.Color:Lerp(Color3.new(1, 1, 1), 0.3):ToHex(), row[1], row[2])
	end
	if clock then
		events.TipClock.Text = clock
		local cw = CARD.Chip * (1.5 + 0.36 * #clock)
		UITheme.placeU(events.TipChip, w, h, pad + cw / 2, h - pad - CARD.Chip / 2, cw, CARD.Chip)
		UITheme.placeU(events.TipChip.Clock, cw, CARD.Chip, CARD.Chip * 0.62, CARD.Chip / 2, CARD.Chip * 0.78, CARD.Chip * 0.78)
		UITheme.placeU(events.TipClock, cw, CARD.Chip, (CARD.Chip * 1.1 + cw - CARD.Chip * 0.35) / 2, CARD.Chip / 2, cw - CARD.Chip * 1.45, CARD.Chip * 0.7)
	end
	-- under the boost, kept on the screen
	local fa, fs = frame.AbsolutePosition, frame.AbsoluteSize
	local half = w * s * pa.Y / pa.X / 2
	local from = if lastMt and lastMt.Touch then math.min(stageFrom, 0.98 - 2 * half) else 0.01 -- not over a phone's money corner
	local cx = math.clamp((fa.X + fs.X / 2 - par.AbsolutePosition.X) / pa.X, half + from, 1 - half - 0.01)
	tip.Size = UDim2.fromScale(w * s, h * s)
	local ty = (events.Top or ISLAND_TOP) + (events.Height or 0.08) + 0.014
	tip.Position = UDim2.fromScale(cx, ty)
	tip.Visible = true
end

local function showTip(frame)
	if frame and M.EffectsBar and not M.EffectsBar.InRest(frame) then
		M.EffectsBar.Shut() -- one thing under the pill at a time
	end
	events.TipFor = frame
	placeTip()
	if lastMt then
		layout(lastMt) -- a phone's cards step aside for it, and back; the notices go under it
	end
end

local function peek(frame, sec) -- opens its card for a moment
	showTip(frame)
	local token = {}
	events.TipToken = token
	task.delay(sec, function()
		if events.TipToken == token then
			events.TipToken = nil
			if events.TipFor == frame then
				showTip(nil)
			end
		end
	end)
end

local function hookTip(frame, icon)
	local grow = Instance.new("UIScale")
	grow.Name = "HoverScale"
	grow.Parent = icon
	frame.MouseEnter:Connect(function()
		UITheme.spring.set(grow, 1.14, 2)
		if events.TipFor ~= frame then
			events.TipToken = nil
		end
		showTip(frame)
	end)
	frame.MouseLeave:Connect(function()
		UITheme.spring.set(grow, 1, 0)
		if events.TipFor == frame and not events.TipToken then -- a lifted finger leaves too: its card stays for its moment (peek)
			showTip(nil)
		end
	end)
	frame.InputBegan:Connect(function(io)
		if io.UserInputType == Enum.UserInputType.Touch then
			peek(frame, 2.5)
		end
	end)
end

-- What the player himself has on, for the pill's second part (UI/EffectsBar.Set): id -> data. nil while the Olympus Potion's film hides the HUD
local function ownEffects(now)
	local profile = ctxRef.State.Profile
	if ctxRef.State.CineBusy == "Potion" then
		events.Drunk = true
		return nil
	end
	local want = {}
	local function timed(id, b, x, left, paused)
		want[id] = { Key = if b.Key and ShopConfig.Pausable[b.Key] then b.Key else nil, Sign = b.Sign, Color = b.Color, Title = b.Title, Value = x .. "x", When = shortTime(left),
			Left = left, Ends = now + left, Paused = paused, Rows = { { "x" .. x, b.Words } } }
	end
	local function once(id, color, sign, title, value, count, rows) -- for the next flight or landing, or the next few
		want[id] = { Once = true, Count = count, Color = color, Sign = sign, Title = title, Value = value, When = if count > 1 then "Next " .. count else "Next", Rows = rows }
	end
	local paused = if type(profile.PausedBoosts) == "table" then profile.PausedBoosts else {}
	for id, b in SAVED_BOOSTS do
		local rest = tonumber(paused[b.Key])
		local left = rest or (tonumber(profile[b.Key]) or 0) - now
		if left > 0 then
			timed(id, b, b.X or EventsConfig.DailyLuckX(tonumber(profile[b.Add]) or 0), left, rest ~= nil)
		end
	end
	local pb = type(worldEvent) == "table" and worldEvent.personalBoost
	if type(pb) == "table" and (tonumber(pb.EndsAtUnix) or 0) > now then
		timed("Gust", { Sign = "pat_luck", Color = C.Gold, Title = if pb.Name and pb.Name ~= "" then pb.Name else "Lucky Gust", Words = "luck" }, tonumber(pb.LuckX) or 1, pb.EndsAtUnix - now, false)
	end
	local rest = tonumber(paused.SaveAllCredits)
	local saves = rest or tonumber(profile.SaveAllCredits) or 0 -- an owner of the pass always saves all three
	if saves > 0 and not string.find("," .. (Players.LocalPlayer:GetAttribute("PassesOwned") or "") .. ",", ",MultiPet,", 1, true) then
		once("SaveAll", Color3.fromHex("#FF6FA8"), "pat_paw", "Save All 3", "ALL 3", saves, { { "All 3 pets", if saves == 1 then "next landing" else "next " .. saves .. " landings" } })
		want.SaveAll.Key, want.SaveAll.Paused = "SaveAllCredits", rest ~= nil
	end
	if (tonumber(profile.GodLuck) or 0) > 0 then
		local x = LuckMath.WholeOneIn(EventsConfig.Frost.LuckMult)
		local n = profile.GodLuck -- one a rescue
		once("Potion", C.Gold, "pat_luck", "Olympus Potion", x .. "x", n, { { "x" .. x, if n == 1 then "luck, next rescue" else "luck, next " .. n .. " rescues" } })
	end
	local ship = profile.Airship
	local waiting = if type(ship) == "table" and type(ship.Boosts) == "table" then ship.Boosts else {}
	if waiting[1] then -- the next flight that counts uses the first of them
		local x, rows = tonumber(waiting[1].M) or 1, {}
		table.insert(rows, { "x" .. x, "luck, next flight" })
		for _, perk in AirshipConfig.PerksIn(waiting[1]) do
			table.insert(rows, perk.Row)
		end
		if #waiting > 1 then
			table.insert(rows, { tostring(#waiting - 1), if #waiting == 2 then "more boost" else "more boosts" })
		end
		once("Airship", C.Gold, "pat_luck", "Airship Boost", x .. "x", #waiting, rows)
	end
	for id, data in want do
		local b = events.Own[id]
		data.Icon = b.Icon
		events.Info[b.Button] = data
	end
	if events.Drunk and want.Potion then -- the film is over: the potion comes into the bar and says what it does
		events.Drunk = nil
		task.delay(0.6, function()
			UITheme.pop(events.Own.Potion.Button, 0.3, 0.6)
			peek(events.Own.Potion.Button, 3.5)
		end)
	end
	return want
end

-- inLayout: called from the layout pass (no second pass when the disc set changed)
local function updateEvents(inLayout)
	if not events.Group then
		return
	end
	local st = worldEvent
	local now = workspace:GetServerTimeNow()
	local want = {} -- slot index -> { Color, Ends, Title, Rows, Soon } (events.Info)
	if type(st) == "table" then
		local ends = tonumber(st.endsAtUnix) or 0
		if ends > now then
			local ev = st.activeEvent and majorById(st.activeEvent)
			if st.activeEvent == "Frost" then
				-- his own disc, below
			elseif st.activeEvent then
				want[EVENT_SLOT[st.activeEvent] or 1] = { World = st.activeEvent, Color = if ev then ev.Color else C.Gold, Ends = ends, Title = ev and ev.Name or "Sky Event", Rows = { { "x" .. 1 + (if ev then ev.LuckAdd else 0), "luck for everyone" } } }
			else
				want[2] = { Sign = "pat_sky", Color = C.Cyan, Ends = ends, Title = "Sky Event", Rows = { { "Luck", "for the whole server" } }, Soon = true }
			end
		end
		local surgeEnds = tonumber(st.surgeEndsAtUnix) or 0
		if st.surgeZoneId and surgeEnds > now then
			local z = ZonesConfig.Get(tonumber(st.surgeZoneId) or 0)
			want[3] = { Zone = z and z.Id, Color = if z then z.Colors.Accent else C.Cash, Ends = surgeEnds, Title = "Surge", Rows = { { if z then tostring(z.Name) else "", "" }, { "x" .. tostring(EventsConfig.Surge.StardustMult), "money" }, { "x" .. EventsConfig.Surge.LuckX, "luck" } } }
		end
	end
	local F, frost = EventsConfig.Frost, EventsConfig.FrostState(now)
	local shown = type(st) == "table" and st.activeEvent == "Frost" and (tonumber(st.endsAtUnix) or 0) or 0 -- as long as his snow lies
	local here = frost.Active or shown > now
	-- Frostfall's clock stands here all the time (owner, 2026-12-29: "Can you have the frostfall timer in the actual top bar instead of the
	-- bottom?"): how long he still stays, when he comes again, and before the season's first day when it begins
	local early = now < frost.SeasonStarts
	if here or early or (frost.Live and frost.NextAt < frost.SeasonEnds) then
		want[4] = { World = "Frost", Color = majorById("Frost").Color, Ends = if frost.Active then frost.EndsAt elseif here then shown elseif early then frost.SeasonStarts else frost.NextAt, Soon = not here, Title = if early then "FROSTFALL" else "BOREAS", Wide = 0.5,
			Full = if here then F.ActiveSeconds elseif early then nil else F.CycleSeconds - F.ActiveSeconds,
			Rows = { { "Flurry, Blizzard, Borealis", "pets" }, { "Trade them", "for Snowflakes" } } }
	end
	if here ~= events.Here then
		if events.Here ~= nil then -- he comes or goes
			UITheme.pop(events.Slots[4].Frame, 0.3, 0.45)
		end
		events.Here, events.Max[4] = here, nil
	end
	local shown, key = {}, ""
	for _, i in SLOT_ORDER do
		local slot, data = events.Slots[i], want[i]
		if data and not slot.Frame.Visible then
			UITheme.pop(slot.Frame, 0.3, 0.45) -- a boost that starts pops into the pill
		end
		slot.Frame.Visible = data ~= nil
		if data then
			table.insert(shown, slot)
			key ..= i .. ","
			-- the ring runs down from the longest time this boost has shown since it started
			local left = data.Ends - now
			events.Max[i] = math.max(events.Max[i] or 0, left, data.Full or 0)
			slot.Label.Text = shortTime(left)
			slot.Tint(data.Color)
			slot.Gauge(left / events.Max[i])
			data.Icon = slot.IconName
			events.Info[slot.Frame] = data
		else
			events.Max[i] = nil
		end
	end
	events.Shown = shown
	if M.EffectsBar then
		local own = ownEffects(now)
		if own then
			local lp = Players.LocalPlayer
			M.EffectsBar.Set(own, hud.Enabled and hudMode == "Hub" and ctxRef.State.CineBusy == nil and lp:GetAttribute("FilmShot") == nil and lp:GetAttribute("FilmName") == nil
				and not (M.SectionCard and M.SectionCard.Shown()))
			key ..= M.EffectsBar.State()
		end
		if M.EffectsBar.Late() then
			key ..= "shut"
		end
	end
	if events.TipFor then
		placeTip()
	end
	if lastMt and events.W then
		key ..= if pillTop(lastMt, events.W) == ISLAND_TOP then "_" else "" -- the top bar row lost or gained the room for it
	end
	if key ~= events.Key then
		events.Key = key
		if not inLayout and lastMt then
			layout(lastMt) -- the capsule changed width: re-place it and the banner and toasts under it
		end
	end
end

local function buildEvents(parent)
	local g = UITheme.cluster(parent, "Events", Vector2.new(0.5, 0), "pinned under the top edge (boost pill)", 3, "fade")
	events.Group = g
	-- TSR's pill: dark, a little see-through (owner, Day 20 canvas: "Make the background opacity much darker")
	local inner = UITheme.frame(g, { Name = "Capsule", Color = NIGHT, Transparency = 0.2, ZIndex = 3, Visible = false })
	UITheme.corner(inner, 0.5)
	UITheme.outline(inner, { Dark = UITheme.Look.Edge, LightAlpha = 0.32 })
	events.Inner = inner
	events.Max = {}
	events.Slots = {}
	events.Info = {}
	for i, icon in EVENT_SLOTS do
		local slot = boostDisc(inner, icon, 4, true)
		slot.Frame.Name = "Disc" .. i
		slot.Frame.Visible = false
		events.Slots[i] = slot
		hookTip(slot.Frame, slot.Icon)
	end
	if M.EffectsBar then
		events.Own = M.EffectsBar.Mount(inner, parent, { Color = NIGHT, Disc = boostDisc, Tip = hookTip, Toggle = function(key, on)
			hubAction("PauseBoost", { Key = key, On = on })
		end, Changed = function()
			if lastMt then
				layout(lastMt)
			end
		end })
	end
	-- the hover card (see placeTip, which sizes and colours it)
	local tip = UITheme.frame(parent, { Name = "EventTip", Color = Color3.new(1, 1, 1), Transparency = 0.06, Anchor = Vector2.new(0.5, 0), AnchorReason = "hangs under the boost pill", ZIndex = 6, Visible = false })
	tip.SizeConstraint = Enum.SizeConstraint.RelativeYY
	UITheme.corner(tip, TIP_CORNER)
	events.TipFace = UITheme.gradient(tip, { NIGHT, NIGHT }, 90)
	events.TipEdge = UITheme.stroke(tip, 0.014, C.White, Enum.ApplyStrokeMode.Border)
	events.TipWorld = UITheme.frame(tip, { Name = "World", Transparency = 1, ZIndex = 6 })
	local puff = Instance.new("ImageLabel")
	puff.Name, puff.AnchorPoint, puff.BackgroundTransparency, puff.Image, puff.ZIndex = "Puff", Vector2.new(0.5, 0.5), 1, UITheme.image("ui_puff") or "", 7
	puff.Parent = tip
	local line = UITheme.frame(tip, { Name = "Line", ZIndex = 7 })
	local fade = Instance.new("UIGradient")
	fade.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.55, 0.15), NumberSequenceKeypoint.new(1, 1) })
	fade.Parent = line
	events.TipPuff, events.TipLine, events.TipIcons = puff, line, {}
	local LEFT = Enum.TextXAlignment.Left
	events.TipTitle = UITheme.label(tip, { Name = "Title", Text = "", XAlign = LEFT, ZIndex = 8, Glow = true })
	events.TipRows = {}
	for i = 1, 6 do -- (an airship boost's money, luck, perks and how many more wait)
		local l = UITheme.label(tip, { Name = "Line", Text = "", Body = true, XAlign = LEFT, ZIndex = 8, Stroke = 0.05, Color = Color3.fromRGB(236, 240, 252) })
		l.RichText = true
		events.TipRows[i] = l
	end
	local chip = UITheme.frame(tip, { Name = "Chip", Color = Color3.new(0, 0, 0), Transparency = 0.5, ZIndex = 7 })
	UITheme.corner(chip, 0.5)
	UITheme.icon(chip, "icon_timer", { Name = "Clock", ZIndex = 8 })
	events.TipChip = chip
	events.TipClock = UITheme.label(chip, { Name = "Info", Text = "", Body = true, XAlign = LEFT, ZIndex = 8, Stroke = false })
	events.Tip = tip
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
	local cap = tonumber(lp:GetAttribute("BagCapacity")) or 0
	sb.SetBadge("Pets", loaded and (cap > 0 and (tonumber(lp:GetAttribute("PetCount")) or 0) >= cap or M.NextStep ~= nil and M.NextStep.PetWaits()))
	-- Day 12 playtime gifts: a badge when one is ready (Day 16: the Gifts mini has no label, so no countdown)
	local pt = M.PlaytimeScreen
	if pt then
		local ready = pt.Ready()
		local on = loaded and (tonumber(lp:GetAttribute("GiftStart")) or 0) > 0
		sb.SetBadge("Gifts", on and ready > 0)
	end
end

---------------------------------------------------------------------------------------------------------- results
-- What was in a gift, a chest or a day (HubServer's Opened), in one line. money = what the claim pays beside them (a day)
local function inside(opened, money)
	local dust, parts = tonumber(money) or 0, {}
	for _, g in if type(opened) == "table" then opened else {} do
		dust += tonumber(g.Stardust) or 0
		if g.Kind == "Potion" or g.Kind == "Money" or g.Kind == "Train" then
			local word = if g.Kind == "Money" then "Money" elseif g.Kind == "Train" then "Training" else "Luck"
			table.insert(parts, string.format("x2 %s %d min", word, tonumber(g.Minutes) or 0))
		elseif g.Kind == "Pet" and type(g.Pet) == "table" then
			local pet = PetsConfig.Get(tostring(g.Pet.SpeciesId or ""))
			table.insert(parts, if pet then pet.Name else "a pet")
		elseif g.Kind == "SaveAll" then
			table.insert(parts, "Save All 3")
		end
	end
	if dust > 0 then
		table.insert(parts, 1, "+$" .. UITheme.fmtShort(dust))
	end
	return table.concat(parts, ", ")
end

-- Wave 2 success toasts (info shapes from HubServer; every field is optional)
local function successText(action, i)
	if action == "BuyWing" then
		local def = WingsConfig.List[tonumber(i.Tier) or 0]
		return tostring(i.Name or (def and def.Name) or "New wings") .. " unlocked!"
	elseif action == "ClaimDaily" then
		local luck = if tonumber(i.LuckX) then ", x" .. i.LuckX .. " Luck" else ""
		return string.format("Day %s: %s%s!", tostring(i.Day or "?"), inside(i.Opened, i.Stardust), luck)
	elseif action == "ClaimPlaytime" and type(i.Opened) == "table" then
		return "Gift: " .. inside(i.Opened) .. "!"
	elseif action == "ClaimChest" and type(i.Opened) == "table" then
		return string.format("%s chest: %s!", string.upper(tostring(i.Chest or "")), inside(i.Opened))
	elseif action == "ClaimIndexReward" then
		return string.format("Index reward: +$%s, %s!", UITheme.fmtShort(tonumber(i.Stardust) or 0), if i.Reward == "Pedestal" then "+1 Pen Space" else string.format("+%d%% Speed", EventsConfig.IndexReward.SpeedPct))
	elseif action == "MergePets" then
		local pet = PetsConfig.Get(tostring(i.SpeciesId or ""))
		return string.format("Merged into a %s %s!", string.upper(tostring(i.SizeTier or "bigger")), if pet then pet.Name else "pet")
	elseif action == "DeletePet" and tonumber(i.Deleted) then
		return string.format("Deleted %d pet%s", i.Deleted, if i.Deleted == 1 then "" else "s")
	elseif action == "BuyLevel" then
		if i.Key == "Income" then -- the pen (the Sky Tree shows its own)
			return string.format("Pets earn %s! Bigger bag%s!", ShopConfig.LadderText("Income", tonumber(i.Value) or 1), if i.Level == ShopConfig.PenSpaceAt then ", +1 pen space" else "")
		end
		return nil
	elseif action == "FrostGift" then
		return string.format("+%d Snowflakes!", tonumber(i.Snowflakes) or 0)
	elseif action == "FrostTrade" then
		return string.format("+$%s and +%s Snowflakes!", UITheme.fmtShort(tonumber(i.Stardust) or 0), LuckMath.WholeOneIn(tonumber(i.Snowflakes) or 0))
	elseif action == "FrostBuy" then
		if type(i.Pet) == "table" then
			local pet = PetsConfig.Get(tostring(i.Pet.SpeciesId or ""))
			return (if pet then pet.Name else "Your pet") .. (if i.Id == "Freeze" then " is now " .. PetsConfig.MutLabel(i.Pet.MutMod) else " is yours") .. "!"
		elseif i.Id == "Olympus" then
			return "x" .. LuckMath.WholeOneIn(EventsConfig.Frost.LuckMult) .. " luck for your next rescue!"
		end
		return tostring(i.Name) .. (if tonumber(i.Minutes) then string.format(" for %d min!", i.Minutes) else "!")
	end
	return nil
end

-- What Frostfall gave: the potion has a film of its own, a pet gets its reveal, the rest is shown on the
-- reward tiles. Returns whether something took it (the toast then waits for it).
local function showFrost(cine, action, i, text)
	if i.Id == "Olympus" then
		M.ScreenManager.Close() -- the film plays in the hub, not under the window
		return cine.Offer(action, i, text)
	elseif type(i.Hatched) == "table" then
		return cine.Hatch(i.Hatched, text)
	elseif type(i.Pet) == "table" then
		return cine.Request("Reveal", { Title = "FROSTFALL", Pets = { i.Pet }, First = if i.Id == "Freeze" then false else nil }, { Toast = text })
	elseif action == "FrostGift" then
		return cine.Request("Pop", { Title = "FREE GIFT", Icon = "icon_gift", Tiles = { { Color = Color3.fromHex("#8FDCFF"), Icon = "icon_snowflake", Text = string.format("+%d\nSNOWFLAKES", tonumber(i.Snowflakes) or 0) } } }, { Toast = text })
	end
	local card = M.FrostScreen.Cards[i.Id]
	return cine.Request("Pop", { Title = "FROSTFALL", Icon = "icon_frost", Tiles = { { Color = card.Face[1], Icon = card.Icon, Text = i.Name .. (if i.Minutes then string.format("\n%d MIN", i.Minutes) else "") } } }, { Toast = text })
end

local function onHubResult(action, ok, info)
	-- Day 24: a Sky Tree buy shows itself (its bloom, count-up and world beat), so no toast or screen flash on top of it;
	-- a level bought anywhere else keeps both
	local quiet = action == "BuyLevel" and M.SkyTreeScreen ~= nil and type(M.SkyTreeScreen.Quiet) == "function" and M.SkyTreeScreen.Quiet()
	if ok then
		if quiet then
			return
		end
		if action == "ClaimRestedBonus" and type(info) == "table" and tonumber(info.Stardust) then
			if M.OfflineScreen and not M.OfflineScreen.Claimed(info) then
				return -- the same claim's answer once more
			end
			if info.Stardust > 0 then
				toast("Reward", { Text = "Away Bonus: +$" .. UITheme.fmtShort(info.Stardust) .. "!" })
			end
		else
			local okText, text = pcall(successText, action, if type(info) == "table" then info else {})
			-- Day 12: Cinematics may take the moment (a scene or a pop); then the toast waits for it (shown if dropped)
			local cine = ctxRef and ctxRef.Get("Cinematics")
			local okCine, took = false, false
			if cine and type(cine.Offer) == "function" then
				if (action == "FrostGift" or action == "FrostBuy") and type(info) == "table" then
					okCine, took = pcall(showFrost, cine, action, info, text)
				else
					okCine, took = pcall(cine.Offer, action, info, if okText then text else nil)
				end
			end
			if okText and text and not (okCine and took) then
				toast("Reward", { Text = text })
			end
		end
		-- Day 12: the shop's upgrade ladders and the boosts hit the camera too (the scenes bring their own)
		if action == "BuyLevel" or action == "ClaimRestedBonus" then
			Impact.Hit(0.5, UITheme.Gradients.Lime[1])
		end
		return
	end
	if SILENT[action] or (action == "Train" and M.ScreenKit and M.ScreenKit.near(M.ScreenKit.trainSpot())) then -- (he stands there: TrainingClient asks again)
		return
	end
	local text = if M.UIText then M.UIText.reason(info) else nil
	toast("Error", { Text = text or "That didn't work. Try again!" })
end

---------------------------------------------------------------------------------------------------------- coach
-- one short tutorial instruction (TutorialClient), top centre, hub only; never interactive, never red
local function buildCoach(parent)
	local g = UITheme.cluster(parent, "Coach", Vector2.new(0.5, 0), "pinned under the top edge (tutorial hint)", 6)
	g.Visible = false
	g.Interactable = false
	-- Day 15 (owner, side by side with Snipe for Baddies): Snipe's "Buy new gun" / "Shoot again" is plain big white
	-- text with a thick black outline, no pill; the blue pill read small and busy. The frame stays as the pop target.
	local body = UITheme.frame(g, { Name = "Pill", ZIndex = 7, Transparency = 1 })
	coach.Group, coach.Body = g, body
	coach.Label = UITheme.label(body, { Name = "Text", Text = "", ZIndex = 10, Glow = true })
end

local function layoutCoach(mt)
	local g = coach.Group
	if not g then
		return
	end
	local under = math.max(0.025, (events.Bottom or 0) + 0.012)
	local offerH = if M.OfferCard then M.OfferCard.Layout(mt, coach.OfferW or coach.MaxW, under, coach.Lane) else 0
	coach.Offer = offerH > 0
	if coach.Offer then -- the teleport offer takes the line's place while it shows, under the boost pill
		g.Visible = false
		coach.Top, coach.H = under, offerH
		return
	end
	-- Day 16: not over training. UI LOCK: never while a window is open (UIModalOpen); it comes back when the window closes
	local lp = Players.LocalPlayer
	local on = coach.Text ~= nil and hudMode == "Hub" and lp:GetAttribute("Training") ~= true and lp:GetAttribute("UIModalOpen") ~= true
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
	local tw = UITheme.wide(coach.Text, h)
	local two = tw > cap * 1.2
	local w = if two then cap else math.clamp(tw + h * 0.4, h * 5, cap)
	local ph = if two then h * 1.9 else h
	coach.Top = under -- the boost pill keeps its place above it
	g.Size = UDim2.fromScale(w, ph)
	g.Position = UDim2.fromScale(0.5, coach.Top)
	if coach.Icon then
		coach.Icon.Visible = false -- Snipe's line is text only
	end
	UITheme.placeU(coach.Label, w, ph, w / 2, ph / 2, w, ph)
	coach.H = ph
end

---------------------------------------------------------------------------------------------------------- welcome
local function buildWelcome(parent)
	local g = UITheme.cluster(parent, "RestedWelcome", Vector2.new(1, 0), "anchored to the Rested Bonus card", 5, "fade")
	g.Visible = false
	g.Interactable = false
	local body = UITheme.hudTile(UITheme.frame(g, { Name = "Card", Transparency = 0.1, Size = UDim2.fromScale(0.985, 0.92), ZIndex = 5 })) -- as the Rested card; inside its group, which would cut the edge
	UITheme.corner(body, 0.22)
	UITheme.gloss(body, 0.14)
	UITheme.icon(body, "icon_afk", { Name = "Icon", Size = UDim2.fromScale(0.22, 0.98), Position = UDim2.fromScale(0.12, 0.5), ZIndex = 7 })
	UITheme.label(body, { Name = "Title", Text = "WELCOME BACK!", Color = C.Gold, Glint = true, XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.72, 0.4), Position = UDim2.fromScale(0.6, 0.3), ZIndex = 7, Stroke = 0.1 })
	welcome.Sub = UITheme.label(body, { Name = "Sub", Text = "", XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.72, 0.36), Position = UDim2.fromScale(0.6, 0.71), ZIndex = 7, Glow = true })
	welcome.Group, welcome.Body = g, body
end

-- positive framing only (GDD 6C): time away banks Stardust, the Rested card next to it claims it
local function showWelcome(secs)
	if not welcome.Group or welcome.On then
		return
	end
	welcome.Sub.Text = string.format("Your pets earned money for %s!", UITheme.fmtDuration(secs))
	welcome.On = true
	if lastMt then
		layout(lastMt)
	end
	if welcome.Group.Visible then
		UITheme.pop(welcome.Body, 0.8, 0.3)
	end
	task.delay(WELCOME_SECONDS, function()
		welcome.On = false
		UITheme.fadeGroup(welcome.Group, false, 0.3)
		task.wait(0.35)
		if lastMt then
			layout(lastMt) -- the notices move up again
		end
	end)
end

---------------------------------------------------------------------------------------------------------- layout
function layout(mt) -- assigns the forward-declared local
	lastMt = mt
	local flight = hudMode == "Flight"
	local ex = UITheme.ux(mt, EDGE)
	-- Day 16 (owner: copy Snipe for Baddies' layout): the Shop / Index column at the left edge (desktop: centred on y
	-- 0.43; touch: from the top of TOUCH_BAND); the money stack bottom-left on desktop and beside the column on touch
	-- (under it would hit the thumbstick). Flight drops the Luck row; on touch the numbers take the corner the faded
	-- column leaves.
	local plate = 0
	if M.Sidebar then
		local _, w = M.Sidebar.Layout(mt, ex, if mt.Touch then TOUCH_BAND[1] else 0.43) -- 0.43: clear of the four rows under it
		plate = w
	end
	if M.Currency then
		if mt.Touch then
			local sx = if flight or plate == 0 then ex else UITheme.ux(mt, EDGE + plate * 1.2) -- (its plate stands as far off the squares as they do from each other: Sidebar.Layout)
			M.Currency.Layout(mt, sx, TOUCH_BAND[1], Vector2.new(0, 0), flight)
		else
			M.Currency.Layout(mt, ex, 0.928, Vector2.new(0, 1), flight)
		end
	end
	local cf = M.Currency and M.Currency.Frame()
	if cf then -- touch launch prep: the power card takes the top-left, the numbers wait until take-off
		cf.Visible = not (mt.Touch and hudMode == "Launch") and Players.LocalPlayer:GetAttribute("Training") ~= true
	end
	updateEvents(true) -- the boost capsule's discs and the player's own effects
	layoutRight(mt)
	-- coach pill: centred, kept between the left block (touch: the money stack beside the column) and the right column
	local sideEdge = if mt.Touch and cf and cf.Visible then cf.Position.X.Scale + M.Currency.Wide() * mt.H / mt.W else 0
	stageFrom = sideEdge + 0.012
	local rightEdge = if right.Rect then right.Rect[1] else 1
	coach.MaxW = 2 * math.max(0.15, math.min(0.5 - sideEdge, rightEdge - 0.5) - 0.012) * mt.W / mt.H
	layoutEvents(mt) -- the capsule's place; the coach line and the offer card stand under it
	local lp = Players.LocalPlayer
	local training, window, callBack = lp:GetAttribute("Training") == true, lp:GetAttribute("UIModalOpen") == true, lp:GetAttribute("CallBack") == true
	local tip = mt.Touch and events.Tip.Visible
	local open = tip or events.Rest ~= nil -- something hangs under the pill: the cards step aside
	local room = STAGE_TO - stageFrom
	local wide = 0.92 -- a PC's banner and notices
	coach.Lane = if open then ASIDE elseif mt.Touch then { stageFrom, STAGE_TO } else nil
	coach.OfferW = if mt.Touch then room * mt.W / mt.H else nil
	layoutCoach(mt)
	-- one popup at a time (owner, 2026-12-27: "make sure that there isn't any overlap when there are popups in the hud so that the ui
	-- doesnt look cluttered"): while an offer, a banner, a tip or the large CALL THEM BACK! is up, the side cards step aside and the notices wait
	local popup = coach.Offer or (M.LuckBanner ~= nil and M.LuckBanner.Bottom() > 0) or open
		or (callBack and (mt.Touch or lp:GetAttribute("CallBackDocked") ~= true))
	welcome.Wait = popup
	layoutWelcome(mt)
	local pushTop = if coach.H > 0 then coach.Top + coach.H - 0.013 else 0
	local capBottom = math.max(events.Bottom, welcome.Bottom or 0) + 0.012 -- Day 17: banners and toasts start under the boost capsule (on a phone under the welcome card)
	if M.LuckBanner then
		M.LuckBanner.SetTop(math.max(if mt.Touch then 0.06 else 0.09, 0.03 + pushTop, if mt.Touch then events.Bottom + 0.075 else capBottom), if mt.Touch then math.min(0.62, room - 0.08) else wide,
			if open then ASIDE elseif mt.Touch then { stageFrom + 0.07, STAGE_TO - 0.015 } else nil) -- the clover, the sun and the tag stand out of it
	end
	local banner = if M.LuckBanner then M.LuckBanner.Bottom() else 0 -- the toasts stack under a banner, never over it
	local away = popup
	placeRight(mt, away)
	if M.Toasts then
		local topY = math.max(banner, capBottom, if events.Tip.Visible and not mt.Touch then events.Tip.Position.Y.Scale + events.Tip.Size.Y.Scale + 0.02 else 0, if mt.Touch then (if flight then 0.165 else 0.2) else math.max(0.115, 0.04 + pushTop)) -- in flight between the section pill and the ring pays
		local lane, alone = nil, window or popup -- with a window open one notice at a time: a stack would reach up over the window's buttons
		if mt.Touch then
			local r = right.Rect
			local column = r and not away and hudMode == "Hub" and (right.Rested.Visible or (right.Grown and right.Grown.Visible))
			local foot = math.max(banner, welcome.Bottom or 0, if coach.H > 0 then coach.Top + coach.H else 0, if tip then events.Tip.Position.Y.Scale + events.Tip.Size.Y.Scale else 0, if column then r[4] else 0)
			topY = math.max(topY, foot + 0.034) -- a notice's tap box is taller than the notice
			alone = alone or hudMode ~= "Hub" or training or callBack
			lane = if hudMode ~= "Hub" or training or window then { 0.19, 0.81 } else { stageFrom, math.min(STAGE_TO, 1 - 100 / mt.W) } -- they reach down beside the jump button, 95 px from the edge
			if callBack and hudMode == "Hub" and not training and not window then -- beside CALL THEM BACK
				lane[2] = if lp:GetAttribute("CallBackDocked") == true then 0.73 else 0.66
			end
			local free = if hudMode == "Launch" and M.LaunchUI then M.LaunchUI.Free() else nil
			if window then
				topY = (BAR_BUTTONS_Y - GuiService:GetGuiInset().Y) / mt.H -- over the window, in the top bar row
			elseif free then
				lane, topY = free, free[3]
			end
		end
		-- while training its counter owns the top: toasts start under it (it hangs lower on a screen that is not wide)
		M.Toasts.SetFrame(if training and not window then math.max(topY, if mt.W / mt.H > 1.7 then 0.3 else 0.39) else topY, if lane then math.min(0.62, lane[2] - lane[1]) else wide, lane, alone)
	end
end

---------------------------------------------------------------------------------------------------------- public
-- the clusters that DynamicHUDController fades (sidebar, right column, event chips; Day 16: the top bar minis)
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
	ctx.State.DailyDue = true -- until Start knows whether a present waits (today)
	local lp = Players.LocalPlayer
	local playerGui = lp:FindFirstChildOfClass("PlayerGui") or lp:WaitForChild("PlayerGui", 10)
	if not playerGui then
		warn("[HUDController] PlayerGui missing")
		return
	end
	for _, name in { "UIText", "ScreenManager", "Toasts", "Currency", "Sidebar", "LaunchUI", "RevealUI", "WorldBillboards", "ScreenKit", "OfferCard", "LuckBanner", "AirshipCard", "PetToBag", "EffectsBar", "SectionCard", "NextStep", "AskOnce" } do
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
					M.ScreenManager.Register(s[1], { Title = s[3], Header = s[4], Build = mod.Build, Layout = mod.Window and mod.Window.Layout, Size = mod.Window and mod.Window.Size, TitleColor = mod.Window and mod.Window.TitleColor, Look = mod.Window and mod.Window.Look, Side = mod.Window and mod.Window.Side }) -- Day 20: a screen's own window shape (ScreenManager)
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
			M.Toasts.SetHeld(new == "Diving" or new == "Revealing", "Reveal") -- from the stamina-0 stall to the end of the reveal
		end)
		M.Toasts.Stale = function(kind, data) -- it waited while he bought those very wings and saw their film
			return kind == "ClosestUpgrade" and (tonumber(data.Tier) or math.huge) <= (tonumber(Players.LocalPlayer:GetAttribute("WingTier")) or 1)
		end
		M.Toasts.OnTap = function(kind, data)
			if kind == "ClosestUpgrade" then
				if ctx.State.FlightState == "Hub" then -- in the air the window would take the steering away
					openScreen("Wings")
				end
			end
		end
	end
	-- 2026-12-22: nothing drops into a film (the flight home had the rare-pet card over its hero): the banner and the toasts
	-- come when it is over. FilmShot and FilmName are Cine/Film's and Cine/FlightFilm's marks
	local me = Players.LocalPlayer
	local function filming()
		return me:GetAttribute("FilmShot") ~= nil or me:GetAttribute("FilmName") ~= nil
	end
	for _, mark in { "FilmShot", "FilmName" } do
		me:GetAttributeChangedSignal(mark):Connect(function()
			local on = filming()
			if M.Toasts then
				M.Toasts.SetHeld(on, "Film")
			end
			local banner = playerGui:FindFirstChild("LuckBanner")
			if banner then
				banner.Enabled = not on and me:GetAttribute("Training") ~= true -- one that was up already
			end
			if M.LuckBanner and not on then
				task.delay(0.35, M.LuckBanner.Wake)
			end
		end)
	end
	if M.LuckBanner then
		M.LuckBanner.Mount(playerGui, {
			CanShow = function()
				local cine = ctx.Get("Cinematics")
				return ctx.State.FlightState == "Hub" and not (M.ScreenManager and M.ScreenManager.IsOpen()) and not (cine and cine.IsPlaying())
					and me:GetAttribute("Training") ~= true -- Day 14: not over the training minigame
					and not filming() and not phoneBusy()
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
		M.Currency.Mount(hud, inviteFriends)
	end
	buildRight(hud) -- the odds button hangs on the Luck row (Day 17: Pets went to the left column, UI/Sidebar)
	if M.Sidebar then
		M.Sidebar.Mount(hud, { OnOpen = function(name)
			openScreen(name)
		end, Top = top })
	end
	if M.PetToBag and M.Sidebar then
		M.PetToBag.Mount(playerGui, { State = ctx.State, Cell = function()
			return M.Sidebar.Cell("Pets")
		end, Ready = function()
			local cine, cell = ctx.Get("Cinematics"), M.Sidebar.Cell("Pets")
			return hudMode == "Hub" and hud.Enabled and ctx.State.FlightState == "Hub" and not filming() and not (cine and cine.IsPlaying()) and me:GetAttribute("Training") ~= true
				and me:GetAttribute("UIModalOpen") ~= true and cell ~= nil and cell.Visible and M.Sidebar.Group().Visible
		end })
	end
	local function syncTop()
		top.Enabled = hud.Enabled and lp:GetAttribute("Training") ~= true
	end
	hud:GetPropertyChangedSignal("Enabled"):Connect(syncTop)
	-- away under an open window, and while the player flies in the Wind Tunnel
	local function syncColumns()
		local on = lp:GetAttribute("UIModalOpen") ~= true and lp:GetAttribute("Training") ~= true
		right.Group.Visible = on
		for _, g in { M.Sidebar and M.Sidebar.Group() or false, M.Sidebar and M.Sidebar.Minis() or false } do
			if g then
				g.Visible = on
			end
		end
	end
	lp:GetAttributeChangedSignal("Training"):Connect(function()
		local banner = playerGui:FindFirstChild("LuckBanner")
		if banner and lp:GetAttribute("Training") == true then -- one that was up lay over the upgrade buttons (2026-12-25)
			banner.Enabled = false
		elseif banner then
			banner.Enabled = lp:GetAttribute("FilmShot") == nil and lp:GetAttribute("FilmName") == nil
		end
		syncTop()
		syncColumns()
		if lastMt then
			layout(lastMt) -- coach line off / back, toasts under the training counter
		end
	end)
	for _, mark in { "CallBack", "CallBackDocked" } do
		lp:GetAttributeChangedSignal(mark):Connect(function()
			if lastMt then
				layout(lastMt)
			end
		end)
	end
	syncTop()
	-- the right column and the sidebar hide under an open window, like Snipe for Baddies' menus: on phones the window
	-- covered the sidebar's right column and cut its labels ("Wing", "Dail"). Day 16: the top bar minis too.
	local lpRight = Players.LocalPlayer
	local hudHiddenByModal = false
	-- something that turns the HUD back on while a window is still open (a run ending under it) is undone at once
	hud:GetPropertyChangedSignal("Enabled"):Connect(function()
		if hud.Enabled and lpRight:GetAttribute("UIModalOpen") == true then
			hud.Enabled, hudHiddenByModal = false, true
		end
	end)
	for _, g in { right.Group, M.Sidebar and M.Sidebar.Group(), M.Sidebar and M.Sidebar.Minis() } do
		if g then
			g:SetAttribute("HideUnderModal", true) -- DynamicHUDController's chrome fade keeps these away too
		end
	end
	lpRight:GetAttributeChangedSignal("UIModalOpen"):Connect(function()
		local open = lpRight:GetAttribute("UIModalOpen") == true
		syncColumns()
		if M.Toasts and M.Toasts.SetModal then
			M.Toasts.SetModal(open)
		end
		-- Day 20 (TSR: a window owns the screen): the whole HUD and the top bar row go while a window is open, so the
		-- money stack and the boost pill no longer sit on the window's title
		-- only undo what this hid (the reveal and the launch switch the HUD off by themselves)
		if open and hud.Enabled then
			hud.Enabled, hudHiddenByModal = false, true
		elseif not open and hudHiddenByModal then
			hud.Enabled, hudHiddenByModal = true, false
		end
		if lastMt then
			layout(lastMt) -- the coach line goes away under a window and comes back after it (layoutCoach)
		end
	end)
	buildEvents(hud)
	buildCoach(hud)
	buildWelcome(hud)
	local luckDue = false -- a sky event has come and its luck card is on its way: the offer card waits for it
	if M.OfferCard then
		M.OfferCard.Mount(hud, { State = ctx.State, OpenScreen = openScreen, HubAction = hubAction, Busy = function()
			local cine = ctx.Get("Cinematics")
			return hudMode ~= "Hub" or luckDue or ctx.State.DailyDue or (M.AirshipCard ~= nil and M.AirshipCard.Due()) or (M.ScreenManager ~= nil and M.ScreenManager.IsOpen()) or (M.LuckBanner ~= nil and M.LuckBanner.IsUp()) or (cine ~= nil and cine.IsPlaying())
				or Players.LocalPlayer:GetAttribute("Training") == true
				or phoneBusy()
		end, OnChange = function()
			if lastMt then
				layout(lastMt)
			end
		end })
	end
	function calm() -- no film, no training, no other window or card, no pet on its way into the bag
		local cine = ctx.Get("Cinematics")
		return hudMode == "Hub" and hud.Enabled and ctx.State.FlightState == "Hub" and not filming() and not (cine and cine.IsPlaying())
			and me:GetAttribute("Training") ~= true and me:GetAttribute("UIModalOpen") ~= true
			and not (M.LuckBanner and M.LuckBanner.IsUp()) and playerGui:FindFirstChild("LoadingScreen") == nil
			and not (M.AirshipCard and M.AirshipCard.Shown()) and not (M.SectionCard and M.SectionCard.Shown()) and not (M.PetToBag and M.PetToBag.Busy())
	end
	local function free() -- and no luck card due
		return calm() and not luckDue
	end
	if M.NextStep then
		M.NextStep.Mount({ State = ctx.State, Say = HUDController.SetCoach, Calm = function()
			return free() and ctx.State.DailyDue == nil and ctx.State.CineBusy == nil and me:GetAttribute("CallBack") ~= true
		end })
	end
	if M.AskOnce then
		M.AskOnce.Mount({ State = ctx.State, HubAction = hubAction, Calm = function()
			return free() and not coach.Offer and ctx.State.DailyDue == nil and ctx.State.CineBusy == nil and me:GetAttribute("CallBack") ~= true and not GuiService.MenuIsOpen
		end })
	end
	if M.AirshipCard then
		M.AirshipCard.Mount(playerGui, { State = ctx.State, Open = openScreen, HubAction = hubAction, Ready = function()
			return free() and not coach.Offer and not phoneBusy() and ctx.State.DailyDue == nil and ctx.State.CineBusy == nil and me:GetAttribute("CallBack") ~= true
		end, OnChange = function() -- one popup at a time: the notices wait for it, and a banner looks again when it has gone
			local on = M.AirshipCard.Shown()
			if M.Toasts then
				M.Toasts.SetHeld(on, "AirshipCard")
			end
			if M.LuckBanner and not on then
				task.delay(0.2, M.LuckBanner.Wake)
			end
		end })
	end
	if M.OfflineScreen then
		M.OfflineScreen.Mount({ State = ctx.State, Open = openScreen, Rows = function()
			return if M.Currency then M.Currency.Rows() else {}
		end, Relayout = function()
			if lastMt then
				layout(lastMt)
			end
		end, Ready = free })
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
	local function onWorldEvent(state)
		local id = type(state) == "table" and state.activeEvent or nil
		if id and id ~= lastMajor and M.LuckBanner then
			local ev = majorById(id)
			if ev then
				luckDue = true
				task.delay((EventArrival.HIT[id] or 0) + 0.8, function() -- the sky has its moment first (Flight/EventArrival)
					while ctx.State.DailyDue do
						task.wait(0.2)
					end
					luckDue = false
					if type(worldEvent) == "table" and worldEvent.activeEvent == id then
						M.LuckBanner.Event(ev, function() -- a bought one can make it longer meanwhile
							return if type(worldEvent) == "table" and worldEvent.activeEvent == id then (tonumber(worldEvent.endsAtUnix) or 0) - workspace:GetServerTimeNow() else 0
						end)
					end
				end)
			end
		end
		lastMajor = id
		worldEvent = state
		updateEvents()
	end
	S.WorldEvent:Connect(onWorldEvent)
	if game:GetService("RunService"):IsStudio() then -- a film's pretended event (Flight/EventSky) stands in the pill as a real one
		lp:GetAttributeChangedSignal("QASkyEvent"):Connect(function()
			local ev = majorById(lp:GetAttribute("QASkyEvent"))
			worldEvent = if ev then { activeEvent = ev.Id, endsAtUnix = workspace:GetServerTimeNow() + (if ev.Id == "Frost" then EventsConfig.Frost.ActiveSeconds else EventsConfig.MajorDurationSeconds) } else ctx.State.WorldEvent
			updateEvents()
		end)
	end
	if ctx.State.WorldEvent then
		onWorldEvent(ctx.State.WorldEvent)
	end
	S.ProfileChanged:Connect(updateBadges)
	S.ProfileChanged:Connect(function()
		updateEvents() -- a boost shows the moment it is given
	end)

	lp:GetAttributeChangedSignal("LuckShown"):Connect(updateLuck)
	lp:GetAttributeChangedSignal("RunLuckX"):Connect(updateLuck)
	lp:GetAttributeChangedSignal("FriendsHere"):Connect(updateFriends)
	lp:GetAttributeChangedSignal("RestedSeconds"):Connect(updateRested)
	lp:GetAttributeChangedSignal("AwaySeconds"):Connect(updateRested)
	for _, attr in { "DataLoaded", "PetCount", "BagCapacity" } do
		lp:GetAttributeChangedSignal(attr):Connect(updateBadges)
	end

	if M.WorldBillboards then
		M.WorldBillboards.Init(ctx, { OpenScreen = openScreen, HubAction = hubAction, Hud = hud, Words = function() -- what stands straight on the world: the coach line, and a phone's numbers
			local out = {}
			for _, f in { coach.Group, lastMt and lastMt.Touch and M.Currency and M.Currency.Frame() or nil } do
				if f.Visible and hud.Enabled then
					table.insert(out, f)
				end
			end
			return out
		end, Ready = function()
			return hudMode == "Hub" and hud.Enabled and ctx.State.FlightState == "Hub" and ctx.State.CineBusy == nil and me:GetAttribute("Training") ~= true and not filming()
				and game:GetService("ProximityPromptService").Enabled and playerGui:FindFirstChild("LoadingScreen") == nil
		end })
	end

	updateLuck()
	updateFriends()
	updateRested()
	updateBadges()
	updateEvents()
end

-- A new day's present is the first film of a join (owner, 2026-12-27: "Make it so that the dailies is the first cutscene the player
-- sees when they login on each day"). It is claimed for him when he stands in the hub; after its film the calendar opens with the day
-- stamped, and once he has closed that, all else of a join may come: until then State.DailyDue holds back every other film, window and
-- card (Cinematics' queue, EventFilm and FrostIntro, the hub tour, the luck card, the offers, the welcome). On a first visit (owner, 2027-01-01:
-- "day 1 reward should be given instantly") the calendar opens as soon as he stands in the hub after his first flight, and his tap claims day 1.
local function today(ctx)
	local lp, cine = Players.LocalPlayer, ctx.Get("Cinematics")
	local auto = lp:GetAttribute("AutoTest")
	if not cine or not M.DailyScreen or lp:GetAttribute("DataLoaded") ~= true or (type(auto) == "string" and auto ~= "")
		or game:GetService("RunService"):IsStudio() and workspace:GetAttribute("FrostShift") ~= nil and workspace:GetAttribute("QADaily") ~= true -- the tools' own Plays (tools/studio.py)
		or not select(2, M.DailyScreen.State(ctx.State.Profile, workspace:GetServerTimeNow())) then
		return
	end
	if lp:GetAttribute("IntroPending") == true or (tonumber(lp:GetAttribute("BestZone")) or 0) < 1 then
		local since = nil
		repeat
			task.wait(0.1)
			since = if calm() and ctx.State.CineBusy == nil and (tonumber(lp:GetAttribute("BestZone")) or 0) >= 1 then since or os.clock() else nil
		until since and os.clock() - since > 0.6
		if select(2, M.DailyScreen.State(ctx.State.Profile, workspace:GetServerTimeNow())) then
			openScreen("Daily")
			repeat -- and the film of what he got
				task.wait(0.3)
			until not M.ScreenManager.IsOpen() and not cine.IsPlaying()
		end
		return
	end
	local how, t0 = nil, os.clock()
	local ended = cine.Finished:Connect(function(_, h)
		how = h
	end)
	local refused = ctx.State.Signals.HubActionResult:Connect(function(action, ok)
		if action == "ClaimDaily" and not ok then
			how = "refused"
		end
	end)
	hubAction("ClaimDaily", nil)
	while not how and (cine.IsPlaying() or os.clock() - t0 < 15) do -- 15 s: he flew off, or the answer never came
		task.wait(0.1)
	end
	ended:Disconnect()
	refused:Disconnect()
	if (how == "end" or how == "skip") and not M.ScreenManager.IsOpen() then
		openScreen("Daily")
		repeat
			task.wait(0.3)
		until not M.ScreenManager.IsOpen()
	end
end

function HUDController.Start(ctx)
	if M.WorldBillboards then
		task.spawn(M.WorldBillboards.Run)
	end
	if M.OfferCard then
		task.spawn(M.OfferCard.Run)
	end
	if M.AirshipCard then
		task.spawn(M.AirshipCard.Run)
	end
	if M.NextStep then
		task.spawn(M.NextStep.Run)
	end
	if M.AskOnce then
		task.spawn(M.AskOnce.Run)
	end
	-- for the statistics, what only his own game sees (AnalyticsManager "Note"): his loading screen is gone, he opens the Shop, he skips a film
	task.spawn(function()
		local lp = Players.LocalPlayer
		while not (lp:GetAttribute("CloudsOpen") and lp:GetAttribute("DataLoaded")) do
			task.wait(0.5)
		end
		hubAction("Note", { What = "Loaded" })
	end)
	if M.ScreenManager and M.RevealUI then
		M.ScreenManager.Opened:Connect(function(name)
			if name == "Shop" then
				hubAction("Note", { What = "Shop" })
			end
		end)
		local told, toldAt = nil, 0
		M.RevealUI.SkipPressed:Connect(function()
			local lp = Players.LocalPlayer
			local kind = lp:GetAttribute("CineState")
			local film = string.gsub(lp:GetAttribute("FilmName") or (if kind and kind ~= "" then kind else "Reveal"), "%A", "") -- "Horizon 2" is Horizon
			if film ~= told or os.clock() - toldAt > 5 then -- (children tap more than once)
				told, toldAt = film, os.clock()
				hubAction("Note", { What = "Skip", Film = film })
			end
		end)
	end
	task.spawn(function() -- what a join opens, one after the other, once the save has loaded: today's present, then the Rested welcome
		local lp = Players.LocalPlayer
		local t0 = os.clock()
		-- 2026-12-23: and after the loading screen has gone, which covered most of the card's six seconds
		while (lp:GetAttribute("DataLoaded") ~= true or lp.PlayerGui:FindFirstChild("LoadingScreen")) and os.clock() - t0 < 120 do
			task.wait(0.5)
		end
		local ok, err = pcall(today, ctx)
		ctx.State.DailyDue = nil
		if not ok then
			warn("[HUDController] the daily present failed: " .. tostring(err))
		end
		task.wait(1.5)
		welcome.Past = true -- the offers may come; while the card stands, On holds them back
		local secs = tonumber(lp:GetAttribute("RestedSeconds")) or 0
		local offer = ctx.State.Profile.Offline
		if M.OfflineScreen and type(offer) == "table" and (tonumber(offer.Away) or 0) >= EventsConfig.Rested.WindowSeconds then
			M.OfflineScreen.Call() -- 2026-12-23: a longer absence opens the window; the small card stays for the short ones
		elseif lp:GetAttribute("DataLoaded") == true and secs > 0 then
			showWelcome(secs)
		end
	end)
	while true do
		task.wait(1)
		local ok, err = pcall(function()
			updateEvents()
			updateLuck() -- a flight's section and luck pickups come and go without a signal
			updateBadges()
		end)
		if not ok then
			warn("[HUDController] tick failed: " .. tostring(err))
		end
	end
end

return HUDController
