--!nocheck
-- DynamicHUDController (S5, Wave 1): flight HUD and chrome visibility (master prompt 4.3 "Mid-Flight Cleanup", GDD 6C).
--   Chrome (HUDController.GetChrome: sidebar, Luck / Overdrive / Rested column, event chips) shows only in FlightState
--   "Hub"; launch prep, flight, dive and reveal fade it out. HUDController.SetMode moves the touch currency rows
--   (hidden during launch prep, top-left in flight). ScreenGui "FlightHUD" (DisplayOrder 11) shows in Flying / Diving:
--     Arrival pill (top centre): "BREEZE VALLEY  ->  RAINBOW CLOUDLANDS" in the zone accents for 2.6 s after
--       Signals.ZoneEntered (down from the top edge once no film or black bar is up, gold NEW! sticker on a first
--       visit), then only the current section.
--     Altitude bar (right edge, REF-177): 0..4050 studs, zone-accent capsule, 6 section ticks (gold once passed), gold
--       BestDistance line, wing marker at ClientState.Run.S; the part above the marker is dimmed.
--     Stamina bar (Day 10, owner): vertical, beside the character at the right wing tip, following it on screen every
--       frame. Run.Stamina / Run.StaminaMax: lime, gold under 50 %, red with a gentle shake under 20 %, its outline
--       pulsing red under 10 %.
--     Overdrive chip (under the arrival pill): the countdown, only while Overdrive runs. Day 17: Tap Simulator
--       REBORN's look, a dark round capsule with the bolt disc and its time left (HUDController.BoostDisc).
--     Overdrive button (Day 17, owner: use the thunderbolt mid-flight): the hub button (HUDController.OverdriveButton)
--       bottom right, left of the jump button on touch; keys E / ButtonY. Same HubAction as the hub.
--   Day 21 (owner: "rework the charge ability", picked the in-flight burst): the Overdrive chip is gone and the flight
--     button is this file's own dash button: it fills from the flight's golden rings (attribute FlightCharge, set by
--     FlightServer), READY! at full, GO! while FlightClient.Dash runs; a tap, E or ButtonY dashes. Each paid golden ring
--     floats "+$N" up from the stamina bar (DynamicHUD.RingPay, called by FlightClient).
--   Together with the currency numbers the flight HUD stays under 12 % of the screen; the measured share is published
--   as the LocalPlayer attribute HudFlightAreaPct about 1.2 s after each take-off (warns above 12).
--   HudMode "Dynamic" (GDD 6C): the hub chrome fades to GroupTransparency 0.75 after 4 s of calm and snaps back to 0
--   on a currency gain, a hazard (cloud hit, low stamina), a failed action or any click / tap / key press.
--   Per frame: one Heartbeat accumulator ticking at <= 30 Hz (PerfStats "DynamicHUD"), precomputed UDim2 tables (no
--   per-frame allocations), properties written only when their value changes.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig")) -- Day 21: the dash charge's Max
local WindowScene = require(script.Parent:WaitForChild("UI"):WaitForChild("WindowScene"))
local SectionCard = require(script.Parent:WaitForChild("UI"):WaitForChild("SectionCard")) -- the sections' colours

local DynamicHUD = {}

local C = UITheme.Colors
local TICK = 1 / 30 -- flight HUD refresh (<= 30 Hz)
local CALM_SECONDS = 4 -- Dynamic HUD: quiet time before the hub chrome dims
local CALM_ALPHA = 0.75 -- GDD 6C
local ARRIVAL_SECONDS = 2.6 -- "A -> B" before the pill settles on the current section
local LOW_STAMINA = 0.2
local SHAKE_EVERY = 0.9
local AREA_BUDGET = 12 -- % of the screen (master prompt 4.3)
-- 2026-12-22 (owner: "make sure no backgrounds are stale solids"): the arrival pill is a window on the section's own
-- painting (zone_sky_NN, as on its card), and it slides along with the flight. BAND: the height in each painting that
-- suits so slim a strip; SKY_W of its 1024 px show at once
local BAND = { 158, 178, 175, 196, 178, 196, 150, 196, 118, 196, 128, 150 }
local SKY_W = 760
local FLIGHT = { Flying = true } -- states that show the flight HUD (its gauges fade out at the stamina-0 stall)
local MODE = { Aiming = "Launch", Timing = "Launch", Launching = "Launch", Flying = "Flight", Diving = "Flight", Revealing = "Flight" }

-- stamina bar: wing span in studs per tier (assets/models/VoxelWings "span"); a table because the model's own extents
-- change every frame while the wings beat
local SPAN = { 12.15, 12.59, 13.13, 13.48, 14.38, 15.32, 15.6, 16.0, 16.4 } -- v6b wings, Day 16 tiers 7-9
local STAMINA_W, STAMINA_H = 0.046, 0.205 -- layout units (x flight scale)
local FOLLOW_RATE = 18 -- 1/s: how quickly the bar catches up with the character on screen
local STAMINA_STEP = "ConstellationStaminaBar"

local N_ALT, N_FILL = 540, 200 -- 5-stud marker steps, 0.5 % stamina steps
local ALT_POS, ALT_COVER, ST_FILL = {}, {}, {}

local State = nil
local hud = nil -- HUDController
local ctxRef = nil -- Day 21: FlightClient (the dash) through ctx.Get
local gui = nil
local el = {}
local ticks = {}
local flightGroups = {}
local lastMt = nil
local fk = 1 -- flight HUD scale (text legibility on small screens)
local length = 4050
local chromeShown, flightShown = true, false
local dynamic, calm = false, false
local lastWake = 0
local acc = 0
local posIdx, stIdx = -1, -1
local stKind, stEmpty = nil, false -- Day 21: odSec went with the Overdrive chip
local barX, barY = nil, nil -- smoothed screen place of the stamina bar (nil = snap on the next frame)
local nextShake = 0
local shownZone, arrivalToken, arrivalChars = 0, 0, 14
local flightToken = 0

local function hex(c)
	return string.format("#%02X%02X%02X", math.floor(c.R * 255 + 0.5), math.floor(c.G * 255 + 0.5), math.floor(c.B * 255 + 0.5))
end

-- the smallest flight text (Day 17: the Overdrive chip's time, 0.09 u x 0.76 x 0.44 = 0.030 u) stays >= 12.5 px on
-- phones and small windows
local function flightScale(mt)
	return math.clamp(12.5 / (0.0288 * mt.H), 1, 2)
end

---------------------------------------------------------------------------------------------------------- arrival pill
local function slideSkies(s)
	for _, k in el.Skies do
		if k.Zone then
			local q = if UITheme.Motion and UITheme.Motion.reduced then 0.5 else math.clamp((s - k.Zone.StartS) / (k.Zone.EndS - k.Zone.StartS), 0, 1.3)
			k.Image.ImageRectOffset = Vector2.new(6 + q * 192, k.Y)
		end
	end
end

local function skyOf(id)
	return UITheme.image(string.format("zone_sky_%02d", id)) or ""
end

local function setSky(k, zone)
	k.Zone = zone
	k.Image.Visible = zone ~= nil
	if zone then
		k.Image.Image = skyOf(zone.Id)
	end
end

-- a section's name in its own colour, light enough to read on its painting
local function nameHex(zone)
	local h, s = zone.Colors.Accent:ToHSV()
	return hex(Color3.fromHSV(h, math.min(s, 0.5), 1))
end

local function layoutArrival(mt)
	local h = 0.056 * fk
	-- touch: the currency numbers sit top-left in flight, so the pill keeps to the middle 44 %
	local maxW = (if mt.Touch then 0.44 else 0.6) * mt.W / mt.H
	local w = math.clamp(h * (0.42 * arrivalChars + 1.2), h * 4, maxW)
	local cw, ch = w + h * 1.6, h * 1.45
	el.Arrival.Size = UDim2.fromScale(cw, ch)
	el.Arrival.Position = UDim2.fromScale(0.5, 0.02)
	UITheme.placeU(el.ArrivalHolder, cw, ch, cw / 2, h * 0.9, w, h)
	for _, k in el.Skies do
		k.Image.ImageRectSize = Vector2.new(SKY_W, SKY_W * h / w)
		k.Y = if k.Zone then BAND[k.Zone.Id] - SKY_W * h / w / 2 else 0
	end
	slideSkies(tonumber(State and State.Run and State.Run.S) or 0)
	UITheme.placeU(el.NewHolder, cw, ch, cw / 2 + w / 2 - h * 0.1, h * 0.42, h * 1.5, h * 0.62)
end

-- fromZone = nil shows only the current section
local function setArrival(fromZone, toZone, unlocked)
	local to = ZonesConfig.Get(tonumber(toZone) or 1) or ZonesConfig.Get(1)
	if not to then
		return
	end
	local text = string.format('<font color="%s">%s</font>', nameHex(to), to.ShortName)
	local chars = utf8.len(to.ShortName) or #to.ShortName
	local from = fromZone and ZonesConfig.Get(fromZone)
	if unlocked then -- first visit (Day 2 breakthrough banner)
		text = "NEW SECTION UNLOCKED: " .. text
		chars += 22
	elseif from then
		text = string.format('<font color="%s">%s</font>  →  %s', nameHex(from), from.ShortName, text)
		chars += (utf8.len(from.ShortName) or #from.ShortName) + 5
	end
	el.ArrivalText.Text = text
	setSky(el.Skies[1], to)
	if unlocked then
		from = nil
	end
	setSky(el.Skies[2], from) -- the section left behind, over the pill's left half
	local a, b = SectionCard.LOOK[(from or to).Id], SectionCard.LOOK[to.Id]
	el.Shade.Color = ColorSequence.new(UITheme.shade(a[2], -0.3), UITheme.shade(b[2], -0.3))
	el.Air.Color = ColorSequence.new(a[1], b[1]) -- the sections' own light until the paintings are there
	if ZonesConfig.List[to.Id + 1] then -- the next painting is fetched on the way
		local im = Instance.new("ImageLabel") -- asked with a label: an id alone answers Failure
		im.Image = skyOf(to.Id + 1)
		task.spawn(pcall, ContentProvider.PreloadAsync, ContentProvider, { im })
	end
	arrivalChars = chars
	if lastMt then
		layoutArrival(lastMt)
	end
end

local function buildArrival(parent)
	local g = UITheme.cluster(parent, "Arrival", Vector2.new(0.5, 0), "pinned under the top edge", 5, true)
	-- the holder is resized with the text; the body inside keeps Size (1, 1) so pops never drift
	local holder = UITheme.frame(g, { Name = "PillHolder", Transparency = 1, ZIndex = 5 })
	-- Day 22 (owner: the section unlocked UI's "outline looks ugly"; north star: Tap Simulator REBORN's look): TSR's dark
	-- pill with the one border (dark outside, a faint light line inside) and its pink NEW! tag, as RevealUI's section card
	-- Day 24 (owner: the unlock look should be "more clean like tap simulator reborn"): the glass look's well (the
	-- windows' own blue, a little see-through) on the look's edge alone, white words in TSR's one teal ink, and TSR-01's
	-- NEW tag (UITheme.TSRButton.Pink: no gloss, no light line, its own deep edge)
	local L = UITheme.Look
	local body = UITheme.frame(holder, { Name = "Pill", Color = C.White, ZIndex = 6 })
	el.Air = UITheme.gradient(body, L.Well or { Color3.fromHex("#171C2C"), Color3.fromHex("#131827") }, 0)
	body.BackgroundTransparency = math.min(L.WellAlpha or 0, 0.2) -- over the world: the words need their ground
	UITheme.corner(body, 0.5)
	UITheme.outline(body, { Dark = L.Edge, LightAlpha = 0 })
	el.Skies = {}
	for i = 1, 2 do
		local im = Instance.new("ImageLabel")
		im.Name, im.BackgroundTransparency, im.BorderSizePixel = "Sky" .. i, 1, 0
		im.AnchorPoint, im.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
		im.Size, im.ZIndex, im.Visible = UDim2.fromScale(1, 1), i, false
		im:SetAttribute("Decor", true)
		UITheme.corner(im, 0.5)
		im.Parent = body
		el.Skies[i] = { Image = im, Y = 0 }
	end
	local cut = Instance.new("UIGradient") -- the two paintings run into each other in the middle
	cut.Rotation = 12
	cut.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.42, 0), NumberSequenceKeypoint.new(0.58, 1), NumberSequenceKeypoint.new(1, 1) })
	cut.Parent = el.Skies[2].Image
	local veil = WindowScene.Veil(body, C.White, 0.5, 0, { 0, 0.9, 0.14, 0.62, 0.3, 0.26, 0.7, 0.26, 0.86, 0.62, 1, 0.9 })
	veil.ZIndex = 3
	el.Shade = veil:FindFirstChildOfClass("UIGradient")
	local label = UITheme.label(body, { Name = "Text", Text = "", Size = UDim2.fromScale(0.92, 0.66), ZIndex = 9, Stroke = 0.12 })
	label:FindFirstChildOfClass("UIStroke").Color = Color3.fromRGB(0, 53, 70)
	label.RichText = true
	local tagHolder = UITheme.frame(g, { Name = "NewHolder", Transparency = 1, ZIndex = 10, Visible = false })
	tagHolder.Rotation = 8
	local pink = UITheme.tsrButtonPal("Pink")
	local tag = UITheme.pill(tagHolder, { Name = "New", Color = C.White, Text = "NEW!", Size = UDim2.fromScale(1, 1), Corner = 0.4, Gloss = false, ZIndex = 11, LabelSize = UDim2.fromScale(0.8, 0.7) })
	UITheme.gradient(tag, { pink[1], pink[2] }, 90)
	UITheme.outline(tag, { Dark = pink[3], LightAlpha = 0 })
	local tl = tag:FindFirstChild("Label")
	if tl then
		tl:FindFirstChildOfClass("UIStroke").Color = pink[3]
	end
	el.Arrival, el.ArrivalHolder, el.ArrivalBody, el.ArrivalText = g, holder, body, label
	el.NewHolder = tagHolder
	table.insert(flightGroups, g)
end

local function filmBars()
	local lp = Players.LocalPlayer
	local bars = lp.PlayerGui:FindFirstChild("RevealBars")
	return lp:GetAttribute("FilmName") ~= nil or (bars ~= nil and bars.Enabled)
end

local function onZoneEntered(zoneId, firstTime)
	if not el.Arrival then
		return
	end
	zoneId = tonumber(zoneId) or 1
	local prev = shownZone
	shownZone = zoneId
	arrivalToken += 1
	local tok = arrivalToken
	local isNew = firstTime == true and zoneId > 1
	task.defer(function() -- a new section's film starts right behind this signal
		while arrivalToken == tok and filmBars() do
			el.Arrival.Visible = false -- neither under a film's black bars nor half behind one that slides out
			repeat
				task.wait()
			until not filmBars()
			task.wait(0.3) -- the next film may start right behind this one
		end
		if arrivalToken ~= tok then
			return
		end
		el.Arrival.Visible = flightShown
		setArrival(if prev >= 1 and zoneId > prev then prev else nil, zoneId, isNew)
		el.NewHolder.Visible = isNew
		if flightShown and not (UITheme.Motion and UITheme.Motion.reduced) then -- down from behind the screen's top edge
			local at, inset = el.Arrival.Position, game:GetService("GuiService"):GetGuiInset().Y
			el.Arrival.Position = at - UDim2.fromScale(0, at.Y.Scale + el.Arrival.Size.Y.Scale + inset / math.max(gui.AbsoluteSize.Y, 1))
			TweenService:Create(el.Arrival, TweenInfo.new(0.4, Enum.EasingStyle.Back), { Position = at }):Play()
		end
		task.wait(ARRIVAL_SECONDS)
		if arrivalToken == tok then
			el.NewHolder.Visible = false
			setArrival(nil, shownZone)
		end
	end)
end

---------------------------------------------------------------------------------------------------------- altitude bar
local function buildAltitude(parent)
	local g = UITheme.cluster(parent, "Altitude", Vector2.new(1, 0.5), "pinned to the right safe edge", 4, true)
	local track = UITheme.frame(g, { Name = "Track", Color = C.White, ZIndex = 4 })
	-- zone accents bottom -> top; a rotation-90 UIGradient runs top (time 0) -> bottom (time 1)
	local list = ZonesConfig.List
	local kps = { ColorSequenceKeypoint.new(0, list[#list].Colors.Accent) }
	for i = #list, 1, -1 do
		local z = list[i]
		table.insert(kps, ColorSequenceKeypoint.new(math.clamp(1 - (z.StartS + z.EndS) / 2 / length, 0.01, 0.99), z.Colors.Accent))
	end
	table.insert(kps, ColorSequenceKeypoint.new(1, list[1].Colors.Accent))
	local grad = Instance.new("UIGradient")
	grad.Rotation = 90
	grad.Color = ColorSequence.new(kps)
	grad.Parent = track
	UITheme.corner(track, 0.5)
	UITheme.stroke(track, 0.16, nil, Enum.ApplyStrokeMode.Border)
	local cover = UITheme.frame(track, { Name = "Unreached", Color = C.CharcoalDeep, Transparency = 0.3, Anchor = Vector2.new(0.5, 0), AnchorReason = "dims the bar from the top down to the marker", Position = UDim2.fromScale(0.5, 0), Size = UDim2.fromScale(1, 1), ZIndex = 5 })
	UITheme.corner(cover, 0.5)
	for i, z in list do
		local t = UITheme.frame(track, { Name = "Tick" .. i, Color = C.White, Size = UDim2.fromScale(0.62, 0.62), Position = UDim2.fromScale(0.5, 1 - z.EndS / length), ZIndex = 7 })
		UITheme.aspect(t, 1)
		UITheme.corner(t, 0.5)
		UITheme.stroke(t, 0.22, nil, Enum.ApplyStrokeMode.Border)
		ticks[i] = { Frame = t, EndS = z.EndS, Reached = false }
	end
	local best = UITheme.frame(track, { Name = "Best", Color = C.Gold, Size = UDim2.fromScale(1.8, 0.012), ZIndex = 8, Visible = false })
	UITheme.stroke(best, 0.35, nil, Enum.ApplyStrokeMode.Border)
	local marker = UITheme.icon(track, "icon_wings", { Name = "Marker", Size = UDim2.fromScale(2.4, 2.4), Position = UDim2.fromScale(0.5, 1), ZIndex = 10 })
	el.Altitude, el.Track, el.Cover, el.Best, el.Marker = g, track, cover, best, marker
	table.insert(flightGroups, g)
end

local function layoutAltitude(mt)
	local cw = 0.06 * fk
	local ch = if mt.Touch then 0.46 else 0.52 -- touch ends above the jump button
	local pad = 0.032 * fk -- room for the marker at both ends (the CanvasGroup clips)
	el.Altitude.Size = UDim2.fromScale(cw, ch)
	el.Altitude.Position = UDim2.fromScale(1 - UITheme.ux(mt, 0.006), if mt.Touch then 0.44 else 0.47)
	UITheme.placeU(el.Track, cw, ch, cw / 2, ch / 2, 0.022 * fk, ch - 2 * pad)
end

local function updateAltitude(s)
	s = tonumber(s) or 0
	if s ~= s then
		s = 0
	end
	slideSkies(s)
	local i = math.clamp(math.floor(s / length * N_ALT + 0.5), 0, N_ALT)
	if i ~= posIdx then
		posIdx = i
		el.Marker.Position = ALT_POS[i]
		el.Cover.Size = ALT_COVER[i]
		el.Cover.Visible = i < N_ALT
	end
	for _, t in ticks do
		local reached = s >= t.EndS
		if reached ~= t.Reached then
			t.Reached = reached
			t.Frame.BackgroundColor3 = if reached then C.Gold else C.White
		end
	end
end

local function updateBest()
	if not el.Best or not State then
		return
	end
	local best = tonumber(State.Profile and State.Profile.BestDistance) or 0
	if best ~= best then
		best = 0
	end
	best = math.clamp(best, 0, length)
	el.Best.Visible = best > 1
	if best > 1 then
		el.Best.Position = UDim2.fromScale(0.5, 1 - best / length)
	end
end

---------------------------------------------------------------------------------------------------------- stamina bar
local function buildStamina(parent)
	local g = UITheme.cluster(parent, "StaminaBar", nil, nil, 4, true)
	local holder = UITheme.frame(g, { Name = "Holder", Transparency = 1, ZIndex = 4 }) -- the shake moves this, the follow moves the cluster
	local bar = UITheme.progressBar(holder, { Name = "Track", Vertical = true, Kind = "Lime", Corner = 0.5, Stroke = 0.16, ZIndex = 5 })
	-- Day 17 (owner: "Remove the wing icon next to the flight stamina"): no icon under the bar
	el.Stamina, el.StHolder, el.StBar = g, holder, bar
	el.StStroke = bar.Frame:FindFirstChildOfClass("UIStroke")
	el.StStroke.Transparency = 1 -- Day 17 (owner: "the bar shouldnt have the black border"): outline only as the low pulse
	el.StPulse = TweenService:Create(el.StStroke, TweenInfo.new(0.35, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Color = C.Red })
	table.insert(flightGroups, g)
	-- Overdrive chip. Day 17 (owner: events like Tap Simulator REBORN's): a dark round capsule with the bolt disc
	-- Day 21: gone with the 120 s Overdrive boost (the charge buys a dash now)
	-- Day 21: three "+$N" ring-pay labels taken in turn (DynamicHUD.RingPay); CanvasGroups so one fade covers the stroke
	el.Pay, el.PayNext = {}, 1
	for i = 1, 3 do
		local pg = UITheme.cluster(parent, "RingPay" .. i, nil, nil, 12, true)
		pg.Visible = false
		local pl = UITheme.label(pg, { Name = "Text", Text = "", Color = C.EquippedLime, ZIndex = 13, Stroke = 0.14 })
		table.insert(el.Pay, { Group = pg, Label = pl })
	end
end

local function layoutStamina(mt)
	el.Stamina.Size = UDim2.fromScale(STAMINA_W * fk, STAMINA_H * fk)
	local w = math.max(0.020 * fk, 9 / mt.H) / fk
	UITheme.placeU(el.StBar.Frame, STAMINA_W, STAMINA_H, STAMINA_W / 2, 0.085, w, 0.165)
	for _, p in el.Pay do -- Day 21: ring-pay text, ~0.034 u tall (>= 12 px on a phone through fk)
		p.Group.Size = UDim2.fromScale(0.2 * fk, 0.048 * fk)
	end
	barX = nil
end

-- render step while the flight HUD shows (bound just after the camera, so the bar reads this frame's view)
local function followCharacter(dt)
	local char = Players.LocalPlayer.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	local cam = workspace.CurrentCamera
	local mt = lastMt
	if not hrp or not cam or not mt or gui.AbsoluteSize.X <= 0 then
		return
	end
	local tier = math.clamp(tonumber(Players.LocalPlayer:GetAttribute("EquippedWingTier")) or 1, 1, #SPAN)
	local reach = 0.45 * (SPAN[tier] or SPAN[#SPAN]) + 1 -- just past the swept wing tip
	local world = hrp.Position + cam.CFrame.RightVector * reach + cam.CFrame.UpVector * 0.6
	local p = cam:WorldToScreenPoint(world)
	el.StHolder.Visible = p.Z > 0
	local x = (p.X - gui.AbsolutePosition.X) / gui.AbsoluteSize.X
	local y = (p.Y - gui.AbsolutePosition.Y) / gui.AbsoluteSize.Y
	if x ~= x or y ~= y then
		return
	end
	-- guards for the launch blend and the dive: inside the screen, left of the altitude bar, off the jump button
	local half = UITheme.ux(mt, STAMINA_W * fk) / 2
	x = math.clamp(x, UITheme.ux(mt, 0.03) + half, 1 - UITheme.ux(mt, 0.026 + 0.06 * fk) - half)
	local yMax = if mt.Touch then (if x > 0.78 then 0.58 else 0.7) else 0.84
	local od = el.OdRect -- Day 17: and above the flight Overdrive button when the bar reaches over its column
	if od and x + half > od[1] - 0.01 then
		yMax = math.min(yMax, od[2] - STAMINA_H * fk / 2 - 0.01)
	end
	y = math.clamp(y, 0.16, math.max(0.16, yMax))
	if barX then
		local a = 1 - math.exp(-FOLLOW_RATE * dt)
		barX += (x - barX) * a
		barY += (y - barY) * a
	else
		barX, barY = x, y
	end
	el.Stamina.Position = UDim2.fromScale(barX, barY)
end

local function followOn(on)
	RunService:UnbindFromRenderStep(STAMINA_STEP)
	barX = nil
	if on then
		RunService:BindToRenderStep(STAMINA_STEP, Enum.RenderPriority.Camera.Value + 2, followCharacter)
	end
end

local function updateStamina(run)
	local mx = tonumber(run.StaminaMax) or 0
	local f = if mx > 0 then (tonumber(run.Stamina) or 0) / mx else 1
	if f ~= f then
		f = 0
	end
	f = math.clamp(f, 0, 1)
	local i = math.floor(f * N_FILL + 0.5)
	if i ~= stIdx then
		stIdx = i
		el.StBar.Fill.Size = ST_FILL[i]
		el.StBar.Fill.Visible = i > 0
	end
	local kind = if f < LOW_STAMINA then "Red" elseif f < 0.5 then "Gold" else "Lime"
	if kind ~= stKind then
		stKind = kind
		el.StBar.SetKind(kind)
	end
	local reduced = UITheme.Motion and UITheme.Motion.reduced
	local empty = f < 0.1 and not reduced
	if empty ~= stEmpty then
		stEmpty = empty
		if empty then
			el.StStroke.Transparency = 0
			el.StPulse:Play()
		else
			el.StPulse:Cancel()
			el.StStroke.Color = C.Black
			el.StStroke.Transparency = 1
		end
	end
	if kind == "Red" and f > 0 and State.FlightState == "Flying" then
		local now = os.clock()
		if now >= nextShake then
			nextShake = now + SHAKE_EVERY
			if UITheme.shake then
				UITheme.shake(el.StHolder) -- 0.24 s wiggle, once per SHAKE_EVERY (not per frame)
			end
		end
	end
end

-- Day 21: the dash button from this flight's ring charge (attribute FlightCharge) and FlightClient's State.DashUntil:
-- Charging "N%" over a rising gold fill, READY! in gold with a breathing glow, GO! in purple while the dash runs.
-- Writes only on change (called at 30 Hz while the flight HUD shows).
local function updateOverdrive()
	local od = el.Od
	if not od then
		return
	end
	local max = EventsConfig.Overdrive.Max
	local charge = math.clamp(tonumber(Players.LocalPlayer:GetAttribute("FlightCharge")) or 0, 0, max)
	local state, text
	if State and os.clock() < (tonumber(State.DashUntil) or 0) then
		state, text = "Active", "GO!"
	elseif charge >= max then
		state, text = "Ready", "READY!"
	else
		state, text = "Charging", string.format("%d%%", math.floor(charge / max * 100))
	end
	if od.Label.Text ~= text then
		od.Label.Text = text
	end
	local fill = if state == "Charging" then 0.9 * charge / max else 0
	if od.FillK ~= fill then
		od.FillK = fill
		od.Fill.Size = UDim2.fromScale(0.86, fill)
		od.Fill.Visible = fill > 0
	end
	if od.State ~= state then
		od.State = state
		-- UI LOCK: the square keeps the one HUD look in every state; its ring, its label and the bolt carry the state
		local c = if state == "Active" then UITheme.Gradients.Purple[1] elseif state == "Ready" then C.Gold else C.White
		od.Ring.Color = c
		od.Ring.Transparency = if state == "Charging" then 0.55 else 0
		od.Label.TextColor3 = c
		if od.Bolt and od.Bolt:IsA("ImageLabel") then
			od.Bolt.ImageColor3 = if state == "Active" then Color3.fromRGB(205, 150, 255) elseif state == "Ready" then Color3.new(1, 1, 1) else Color3.fromRGB(165, 175, 195)
		end
		if od.Pulse then
			od.Pulse:Cancel()
			od.Pulse = nil
		end
		od.Glow.Size = UDim2.fromScale(1.16, 1.16)
		od.Glow.Visible = state == "Ready"
		if state == "Ready" and UITheme.pulse then
			od.Pulse = UITheme.pulse(od.Glow, { period = 1.2, scale = 1.07 })
		end
	end
end

-- Day 21: the dash (FlightClient.Dash checks phase and charge; FlightServer grants it). Not charged yet: a hint toast,
-- at most one per 1.5 s.
local hintAt = 0
local function pressOd()
	local fc = ctxRef and ctxRef.Get("FlightClient")
	if not (fc and type(fc.Dash) == "function") then
		return
	end
	local ok, why = fc.Dash()
	if ok then
		updateOverdrive()
		if el.Od then
			UITheme.pop(el.Od.Holder, 0.8, 0.25)
		end
	elseif why == "Charging" and os.clock() - hintAt > 1.5 and hud and type(hud.Toast) == "function" then
		hintAt = os.clock()
		local charge = tonumber(Players.LocalPlayer:GetAttribute("FlightCharge")) or 0
		hud.Toast("Info", { Text = string.format("Fly through golden rings to charge your dash (%d%%)", math.floor(charge / EventsConfig.Overdrive.Max * 100)) })
	end
end

---------------------------------------------------------------------------------------------------------- overdrive button
-- Day 17 (owner: "You should be able to use thunderbolt midflight, have it as a button"): the hub's Overdrive button
-- on the flight HUD with the same press (HubAction "ActivateOverdrive", which HubServer takes mid-flight). Touch: left
-- of the jump button, under the right thumb and off the thumbstick; desktop: bottom right under the altitude bar.
-- Keys E / ButtonY with a small key tag (none on touch).
local OD_KEYS = { [Enum.KeyCode.E] = true, [Enum.KeyCode.ButtonY] = true }

-- Day 21: built here (HUDController's hub Overdrive button and its builder are gone), same look: the one HUD Tile with a
-- gold fill, the bolt, the state label over the bottom edge and a glow behind it
local function buildOdButton(parent)
	local g = UITheme.cluster(parent, "OdButton", nil, nil, 6, true)
	local holder = UITheme.frame(g, { Name = "DashHolder", Transparency = 1, Size = UDim2.fromScale(0.84, 0.84), ZIndex = 4 }) -- room inside the CanvasGroup (it clips) for the READY glow
	local glow = UITheme.frame(holder, { Name = "Glow", Color = C.Gold, Transparency = 0.4, Size = UDim2.fromScale(1.16, 1.16), ZIndex = 4, Visible = false })
	UITheme.corner(glow, 0.3)
	local btn = UITheme.candyButton(holder, { Name = "Dash", Text = "0%", Tile = true, Size = UDim2.fromScale(1, 1), TextStroke = 0.18, ZIndex = 5, OnActivated = pressOd })
	UITheme.hudTile(btn) -- Day 22: the hub buttons' slate square (UI/Sidebar), so the flight button is the same family
	local label = btn:FindFirstChild("Label")
	label.Size = UDim2.fromScale(1.08, 0.32) -- over the bottom edge, as the hub column's names
	label.Position = UDim2.fromScale(0.5, 0.88)
	label.ZIndex = btn.ZIndex + 6
	local fill = UITheme.frame(btn, { Name = "Charge", Anchor = Vector2.new(0.5, 1), AnchorReason = "fills upward from the bottom", Position = UDim2.fromScale(0.5, 0.95), Size = UDim2.fromScale(0.86, 0), Color = C.Gold, Transparency = 0.45, ZIndex = btn.ZIndex + 1, Visible = false })
	UITheme.corner(fill, 0.16)
	local bolt = UITheme.icon(btn, "icon_overdrive", { Name = "Bolt", Size = UDim2.fromScale(0.74, 0.74), Position = UDim2.fromScale(0.5, 0.42), ZIndex = btn.ZIndex + 3 })
	local od = { Holder = holder, Glow = glow, Button = btn, Label = label, Fill = fill, Ring = btn.Rim:FindFirstChildOfClass("UIStroke"), Bolt = bolt:FindFirstChild("Image") }
	od.Key = UITheme.pill(g, { Name = "Key", Kind = "Slate", Text = "E", Size = UDim2.fromScale(0.34, 0.34), Position = UDim2.fromScale(0.83, 0.17), Corner = 0.5, Stroke = 0.12, ZIndex = 16, LabelSize = UDim2.fromScale(0.7, 0.72) })
	od.Group = g
	el.Od = od
	table.insert(flightGroups, g)
end

-- E on a keyboard, Y on a gamepad, no tag on a touch screen
local function keyHint()
	local od = el.Od
	if not od then
		return
	end
	local pad = string.match(UserInputService:GetLastInputType().Name, "^Gamepad") ~= nil
	od.Key.Visible = pad or not UserInputService.TouchEnabled
	od.Key:FindFirstChild("Label").Text = if pad then "Y" else "E"
end

-- Roblox's jump button in absolute px, or its default spot before TouchGui builds it (as SaluteUI)
local function jumpRect()
	local pg = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	local tg = pg and pg:FindFirstChild("TouchGui")
	local jb = tg and tg:FindFirstChild("JumpButton", true)
	if jb and jb:IsA("GuiObject") and jb.AbsoluteSize.X > 0 then
		return jb.AbsolutePosition, jb.AbsoluteSize
	end
	local gp, gs = gui.AbsolutePosition, gui.AbsoluteSize
	local small = math.min(gs.X, gs.Y) <= 500
	local size = if small then 70 else 120
	return gp + gs - Vector2.new(if small then 95 else 170, if small then 90 else 210), Vector2.new(size, size)
end

local function layoutOdButton(mt)
	local od = el.Od
	if not od then
		return
	end
	local s = if mt.Touch then 0.085 * mt.M else 0.1 -- touch: >= 46 px through M, the Salute button's size
	local cx, cy
	if mt.Touch then
		local jp, js = jumpRect()
		local gp = gui.AbsolutePosition
		cx = (jp.X - 12 - s * mt.H / 2 - gp.X) / mt.W
		cy = math.min((jp.Y + js.Y / 2 - gp.Y) / mt.H, 0.98 - s / 2)
	else
		cx, cy = 1 - UITheme.ux(mt, 0.012 + s / 2), 0.86
	end
	od.Group.Size = UDim2.fromScale(s, s)
	od.Group.Position = UDim2.fromScale(cx, cy)
	el.OdRect = { cx - UITheme.ux(mt, s / 2), cy - s / 2 } -- left and top edges (gui scale) for the stamina bar's guard
end

---------------------------------------------------------------------------------------------------------- area audit
local function absArea(g)
	if not g or not g.Visible then
		return 0
	end
	local s = g.AbsoluteSize
	return s.X * s.Y
end

-- share of the screen covered by the flight HUD + currency numbers (icon + text bounds; the rows have no background)
local function measureArea()
	if not gui or not flightShown then
		return
	end
	local sz = gui.AbsoluteSize
	local total = sz.X * sz.Y
	if total <= 0 then
		return
	end
	local sum = absArea(el.ArrivalHolder) + absArea(el.Track) + absArea(el.Marker) + absArea(el.Stamina) + absArea(el.Od and el.Od.Group) -- Day 21: no Overdrive chip
	if el.NewHolder.Visible then
		sum += absArea(el.NewHolder)
	end
	local cur = hud and hud.UI and hud.UI.Currency
	local cf = cur and cur.Frame()
	if cf and cf.Visible then
		for _, row in cur.Rows() do
			local icon, value = row:FindFirstChild("Icon"), row:FindFirstChild("Value")
			sum += absArea(icon)
			if value and value:IsA("TextLabel") then
				local words = UITheme.words(value)
				sum += words.X * words.Y
			end
		end
	end
	local pct = math.floor(sum / total * 1000 + 0.5) / 10
	Players.LocalPlayer:SetAttribute("HudFlightAreaPct", pct)
	if pct > AREA_BUDGET then
		warn(string.format("[DynamicHUD] flight HUD covers %.1f%% of the screen (budget %d%%)", pct, AREA_BUDGET))
	end
end

---------------------------------------------------------------------------------------------------------- chrome
local function applyChrome(time)
	if not hud or type(hud.GetChrome) ~= "function" then
		return
	end
	local alpha = if calm then CALM_ALPHA else 0
	-- Day 16: groups HUDController puts away under an open window stay away; a tap in the window woke the chrome and
	-- brought the sidebar, the Pets plate and the top bar minis back over it
	local modal = Players.LocalPlayer:GetAttribute("UIModalOpen") == true
	for _, g in hud.GetChrome() do
		UITheme.fadeGroup(g, chromeShown and not (modal and g:GetAttribute("HideUnderModal") == true), time, alpha)
	end
end

-- Dynamic HUD: something happened, bring the calm chrome back to full strength
local function wake()
	lastWake = os.clock()
	if calm then
		calm = false
		if chromeShown then
			applyChrome(0.12)
		end
	end
end

local function onSettings()
	local s = State.Settings or {}
	local d = s.HudMode == "Dynamic"
	if d ~= dynamic then
		dynamic = d
		lastWake = os.clock()
		if calm then
			calm = false
			applyChrome(0.2)
		end
	end
end

-- repaint every flight element from scratch (take-off, or the HUD appearing mid-run)
local function repaintFlight()
	posIdx, stIdx, stKind = -1, -1, nil
	for _, t in ticks do
		t.Reached = nil
	end
	local run = State.Run
	updateAltitude(if run then run.S else 0)
	updateStamina(run or { Stamina = 1, StaminaMax = 1 })
	updateOverdrive()
	updateBest()
	shownZone = 0
	local zone = if run then tonumber(run.ZoneId) or 1 else 1
	setArrival(nil, zone)
	shownZone = zone
	el.NewHolder.Visible = false
end

local function onFlightState(new)
	local wantChrome = new == "Hub"
	local wantFlight = FLIGHT[new] == true
	if hud and type(hud.SetMode) == "function" then
		hud.SetMode(MODE[new] or "Hub")
	end
	if wantFlight and not flightShown then
		repaintFlight()
		if lastMt then
			layoutOdButton(lastMt) -- Day 17: the jump button may have been built (or moved) since the last layout
		end
		local sm = hud and hud.UI and hud.UI.ScreenManager
		if sm and sm.IsOpen() then
			sm.Close(true)
		end
		flightToken += 1
		local tok = flightToken
		task.delay(1.2, function()
			if tok == flightToken then
				measureArea()
			end
		end)
	end
	if wantChrome ~= chromeShown then
		chromeShown = wantChrome
		calm = false
		lastWake = os.clock()
		applyChrome(0.25)
	end
	if wantFlight ~= flightShown then
		flightShown = wantFlight
		updateOverdrive()
		followOn(wantFlight)
		for _, g in flightGroups do
			UITheme.fadeGroup(g, wantFlight, if g == el.Arrival and not wantFlight then 0 else 0.25) -- the landing's bars slide in over it
		end
	end
end

local function layout(mt)
	lastMt = mt
	fk = flightScale(mt)
	layoutArrival(mt)
	layoutAltitude(mt)
	layoutStamina(mt)
	layoutOdButton(mt)
end

-- Heartbeat (PerfStats "DynamicHUD"): <= 30 Hz, table lookups and on-change writes only
local function step(dt)
	acc += dt
	if acc < TICK * 0.95 then
		return
	end
	acc = 0
	if flightShown then
		local run = State.Run
		if run then
			updateAltitude(run.S)
			updateStamina(run)
		end
		updateOverdrive() -- Day 21: READY! -> GO! -> back to 0 % follows State.DashUntil
	elseif dynamic and chromeShown and not calm and os.clock() - lastWake >= CALM_SECONDS then
		calm = true
		applyChrome(0.6)
	end
end

---------------------------------------------------------------------------------------------------------- lifecycle
function DynamicHUD.Init(ctx)
	State = ctx.State
	ctxRef = ctx
	hud = ctx.Get("HUDController")
	local lp = Players.LocalPlayer
	local playerGui = lp:FindFirstChildOfClass("PlayerGui") or lp:WaitForChild("PlayerGui", 10)
	if not playerGui then
		warn("[DynamicHUD] PlayerGui missing")
		return
	end
	length = 0
	for _, z in ZonesConfig.List do
		length = math.max(length, tonumber(z.EndS) or 0)
	end
	if length <= 0 then
		length = 4050
	end
	-- precomputed values: the 30 Hz tick only indexes these tables
	for i = 0, N_ALT do
		ALT_POS[i] = UDim2.fromScale(0.5, 1 - i / N_ALT)
		ALT_COVER[i] = UDim2.fromScale(1, 1 - i / N_ALT)
	end
	for i = 0, N_FILL do
		ST_FILL[i] = UDim2.fromScale(1, i / N_FILL)
	end

	gui = UITheme.screenGui(playerGui, "FlightHUD", 11)
	buildArrival(gui)
	buildAltitude(gui)
	buildStamina(gui)
	buildOdButton(gui)
	for _, g in flightGroups do
		UITheme.fadeGroup(g, false)
	end
	UITheme.watchLayout(gui, layout)

	local S = State.Signals
	S.FlightStateChanged:Connect(onFlightState)
	S.ZoneEntered:Connect(onZoneEntered)
	S.SettingsChanged:Connect(onSettings)
	S.ProfileChanged:Connect(function(keys)
		if type(keys) ~= "table" or table.find(keys, "BestDistance") then
			updateBest()
		end
	end)
	S.PickupCollected:Connect(function(_, effect)
		if type(effect) == "table" and effect.Kind == "Ring" and flightShown then
			UITheme.pop(el.StHolder, 0.25, 0.3) -- a ring refills stamina
		end
	end)
	S.CloudHit:Connect(wake)
	S.StaminaLow:Connect(wake)
	S.HubActionResult:Connect(function(_, ok)
		if not ok then
			wake()
		end
	end)
	local cur = hud and hud.UI and hud.UI.Currency
	if cur and cur.Gained then
		cur.Gained:Connect(wake)
	end
	UserInputService.InputBegan:Connect(function(input)
		local t = input.UserInputType
		if t ~= Enum.UserInputType.MouseMovement and t ~= Enum.UserInputType.MouseWheel then
			wake()
		end
	end)
	lp:GetAttributeChangedSignal("FlightCharge"):Connect(updateOverdrive) -- Day 21: the flight's ring charge
	-- Day 17: E / ButtonY press the flight Overdrive button (SaluteUI's G / Y act in the hub only)
	UserInputService.InputBegan:Connect(function(input, processed)
		if not processed and flightShown and OD_KEYS[input.KeyCode] then
			pressOd() -- Day 21: the dash
		end
	end)
	UserInputService.LastInputTypeChanged:Connect(keyHint)
	keyHint()

	lastWake = os.clock()
	onSettings()
	onFlightState(State.FlightState)
	updateOverdrive()
	updateBest()
end

-- Day 21 (owner: "make sure players are being rewarded for hitting the golden rings"): "+$N" rises from the top of
-- the stamina bar and fades (fade only with ReducedMotion); FlightClient calls it with the Money FlightServer paid.
function DynamicHUD.RingPay(amount)
	local pay = el.Pay
	if not pay or not flightShown or not el.StHolder.Visible then
		return
	end
	local n = el.PayNext
	local p = pay[n]
	el.PayNext = n % #pay + 1
	local g = p.Group
	local top = el.Stamina.Position.Y.Scale - el.Stamina.Size.Y.Scale / 2 - g.Size.Y.Scale / 2
	local from = UDim2.fromScale(el.Stamina.Position.X.Scale, top)
	p.Label.Text = "+$" .. UITheme.fmtShort(amount)
	g.Position = from
	g.GroupTransparency = 0
	g.Visible = true
	if p.Move then
		p.Move:Cancel()
		p.Fade:Cancel()
	end
	local still = UITheme.Motion and UITheme.Motion.reduced
	local roof = (el.ArrivalBody.AbsolutePosition.Y + el.ArrivalBody.AbsoluteSize.Y - gui.AbsolutePosition.Y) / gui.AbsoluteSize.Y + g.Size.Y.Scale / 2 -- the section pill's foot
	local rise = if still then 0 else math.clamp(top - roof, 0, 0.06)
	for i = 1, #pay - 1 do -- the ones before it make room: each a line above the one that came after it
		local o = pay[(n - 1 - i) % #pay + 1]
		if o.Move then
			o.Move:Cancel()
			local up = rise + 0.85 * i * g.Size.Y.Scale
			o.Group.Visible = o.Group.Visible and top - up >= roof -- high on a phone's screen there is no room for it
			o.Move = TweenService:Create(o.Group, TweenInfo.new(if still then 0 else 0.9, Enum.EasingStyle.Quint, Enum.EasingDirection.Out), { Position = from - UDim2.fromScale(0, up) })
			o.Move:Play()
		end
	end
	p.Move = TweenService:Create(g, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = from - UDim2.fromScale(0, rise) })
	p.Fade = TweenService:Create(g, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.4), { GroupTransparency = 1 })
	p.Move:Play()
	p.Fade:Play()
	if not still then
		UITheme.pop(p.Label, 0.6, 0.2)
	end
end

function DynamicHUD.Start(ctx)
	if not gui then
		return
	end
	local wrap = if ctx.PerfStats and ctx.PerfStats.Wrap then ctx.PerfStats.Wrap else UITheme.wrap
	RunService.Heartbeat:Connect(wrap("DynamicHUD", step))
end

return DynamicHUD
