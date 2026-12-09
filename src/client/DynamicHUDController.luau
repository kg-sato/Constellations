--!nocheck
-- DynamicHUDController (S5, Wave 1): flight HUD and chrome visibility (master prompt 4.3 "Mid-Flight Cleanup", GDD 6C).
--   Chrome (HUDController.GetChrome: sidebar, Luck / Overdrive / Rested column, event chips) shows only in FlightState
--   "Hub"; launch prep, flight, dive and reveal fade it out. HUDController.SetMode moves the touch currency rows
--   (hidden during launch prep, top-left in flight). ScreenGui "FlightHUD" (DisplayOrder 11) shows in Flying / Diving:
--     Arrival pill (top centre): "BREEZE VALLEY  ->  RAINBOW CLOUDLANDS" in the zone accents for 2.6 s after
--       Signals.ZoneEntered (pop, gold NEW! sticker on a first visit), then only the current section.
--     Altitude bar (right edge, REF-177): 0..4050 studs, zone-accent capsule, 6 section ticks (gold once passed), gold
--       BestDistance line, wing marker at ClientState.Run.S; the part above the marker is dimmed.
--     Stamina bar + Overdrive bar (bottom centre, REF-176): stamina = Run.Stamina / Run.StaminaMax, red with a gentle
--       shake under 20 %; Overdrive shows the charge %, READY! or the active countdown (x4 POWER 1:23).
--   Together with the currency numbers the flight HUD stays under 12 % of the screen; the measured share is published
--   as the LocalPlayer attribute HudFlightAreaPct about 1.2 s after each take-off (warns above 12).
--   HudMode "Dynamic" (GDD 6C): the hub chrome fades to GroupTransparency 0.75 after 4 s of calm and snaps back to 0
--   on a currency gain, a hazard (cloud hit, low stamina), a failed action or any click / tap / key press.
--   Per frame: one Heartbeat accumulator ticking at <= 30 Hz (PerfStats "DynamicHUD"), precomputed UDim2 tables (no
--   per-frame allocations), properties written only when their value changes.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))

local DynamicHUD = {}

local C = UITheme.Colors
local TICK = 1 / 30 -- flight HUD refresh (<= 30 Hz)
local CALM_SECONDS = 4 -- Dynamic HUD: quiet time before the hub chrome dims
local CALM_ALPHA = 0.75 -- GDD 6C
local ARRIVAL_SECONDS = 2.6 -- "A -> B" before the pill settles on the current section
local LOW_STAMINA = 0.2
local SHAKE_EVERY = 0.9
local AREA_BUDGET = 12 -- % of the screen (master prompt 4.3)
local FLIGHT = { Flying = true } -- states that show the flight HUD (its gauges fade out at the stamina-0 stall)
local MODE = { Aiming = "Launch", Timing = "Launch", Launching = "Launch", Flying = "Flight", Diving = "Flight", Revealing = "Flight" }

-- bottom bars geometry in layout units (x flight scale): stamina row, gap, Overdrive row
local BW, SH, BGAP, OH = 0.62, 0.034, 0.01, 0.05
local BH = SH + BGAP + OH

local N_ALT, N_FILL, N_OD = 540, 200, 100 -- 5-stud marker steps, 0.5 % stamina steps, 1 % Overdrive steps
local ALT_POS, ALT_COVER, ST_FILL, OD_FILL, OD_TEXT = {}, {}, {}, {}, {}
local SEQ = {}

local State = nil
local hud = nil -- HUDController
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
local posIdx, stIdx, odIdx = -1, -1, -1
local stLow, odState, odSec = nil, nil, -1
local nextShake = 0
local shownZone, arrivalToken, arrivalChars = 0, 0, 14
local flightToken = 0

local function hex(c)
	return string.format("#%02X%02X%02X", math.floor(c.R * 255 + 0.5), math.floor(c.G * 255 + 0.5), math.floor(c.B * 255 + 0.5))
end

local function seq(pair)
	return ColorSequence.new(pair[1], pair[2])
end

-- the smallest flight text (Overdrive caption: 0.04 u pill x 0.72) stays >= 12.5 px on phones and small windows
local function flightScale(mt)
	return math.clamp(12.5 / (0.0288 * mt.H), 1, 2)
end

---------------------------------------------------------------------------------------------------------- arrival pill
local function layoutArrival(mt)
	local h = 0.056 * fk
	-- touch: the currency numbers sit top-left in flight, so the pill keeps to the middle 44 %
	local maxW = (if mt.Touch then 0.44 else 0.6) * mt.W / mt.H
	local w = math.clamp(h * (0.42 * arrivalChars + 1.2), h * 4, maxW)
	local cw, ch = w + h * 1.6, h * 1.45
	el.Arrival.Size = UDim2.fromScale(cw, ch)
	el.Arrival.Position = UDim2.fromScale(0.5, 0.02)
	UITheme.placeU(el.ArrivalHolder, cw, ch, cw / 2, h * 0.9, w, h)
	UITheme.placeU(el.NewHolder, cw, ch, cw / 2 + w / 2 - h * 0.1, h * 0.42, h * 1.5, h * 0.62)
end

-- fromZone = nil shows only the current section
local function setArrival(fromZone, toZone, unlocked)
	local to = ZonesConfig.Get(tonumber(toZone) or 1) or ZonesConfig.Get(1)
	if not to then
		return
	end
	local text = string.format('<font color="%s">%s</font>', hex(to.Colors.Accent), to.ShortName)
	local chars = utf8.len(to.ShortName) or #to.ShortName
	local from = fromZone and ZonesConfig.Get(fromZone)
	if unlocked then -- first visit (Day 2 breakthrough banner)
		text = "NEW SECTION UNLOCKED: " .. text
		chars += 22
	elseif from then
		text = string.format('<font color="%s">%s</font>  →  %s', hex(from.Colors.Accent), from.ShortName, text)
		chars += (utf8.len(from.ShortName) or #from.ShortName) + 5
	end
	el.ArrivalText.Text = text
	arrivalChars = chars
	if lastMt then
		layoutArrival(lastMt)
	end
end

local function buildArrival(parent)
	local g = UITheme.cluster(parent, "Arrival", Vector2.new(0.5, 0), "pinned under the top edge", 5, true)
	-- the holder is resized with the text; the body inside keeps Size (1, 1) so pops never drift
	local holder = UITheme.frame(g, { Name = "PillHolder", Transparency = 1, ZIndex = 5 })
	local body = UITheme.frame(holder, { Name = "Pill", Color = C.Charcoal, Transparency = 0.1, ZIndex = 6 })
	UITheme.corner(body, 0.5)
	UITheme.stroke(body, 0.08, nil, Enum.ApplyStrokeMode.Border)
	UITheme.gloss(body, 0.12)
	local label = UITheme.label(body, { Name = "Text", Text = "", Size = UDim2.fromScale(0.92, 0.66), ZIndex = 9, Stroke = 0.12 })
	label.RichText = true
	local tagHolder = UITheme.frame(g, { Name = "NewHolder", Transparency = 1, ZIndex = 10, Visible = false })
	tagHolder.Rotation = 8
	local tag = UITheme.pill(tagHolder, { Name = "New", Kind = "Gold", Text = "NEW!", Size = UDim2.fromScale(1, 1), Corner = 0.5, Stroke = 0.1, ZIndex = 11, LabelSize = UDim2.fromScale(0.8, 0.7) })
	el.Arrival, el.ArrivalHolder, el.ArrivalBody, el.ArrivalText = g, holder, body, label
	el.NewHolder, el.NewPill = tagHolder, tag
	table.insert(flightGroups, g)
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
	setArrival(if prev >= 1 and zoneId > prev then prev else nil, zoneId, isNew)
	el.NewHolder.Visible = isNew
	if flightShown then
		UITheme.pop(el.ArrivalBody, 0.72, 0.32)
		if isNew then
			UITheme.pop(el.NewPill, 0.4, 0.35)
		end
	end
	task.delay(ARRIVAL_SECONDS, function()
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

---------------------------------------------------------------------------------------------------------- bottom bars
-- slim REF-176 bar: dark track, candy fill growing from the left (no stud tile at this height)
local function makeBar(parent, z)
	local track = UITheme.frame(parent, { Name = "Bar", Color = C.CharcoalDeep, Transparency = 0.12, ZIndex = z })
	UITheme.corner(track, 0.5)
	UITheme.stroke(track, 0.14, nil, Enum.ApplyStrokeMode.Border)
	local fill = UITheme.frame(track, { Name = "Fill", Anchor = Vector2.new(0, 0.5), AnchorReason = "fill grows from the left edge", Position = UDim2.fromScale(0, 0.5), Size = UDim2.fromScale(0, 1), ZIndex = z + 1, Visible = false })
	local grad = UITheme.gradient(fill, UITheme.Gradients.Sky, 90)
	UITheme.corner(fill, 0.5)
	UITheme.gloss(fill, 0.25)
	return track, fill, grad
end

local function buildBars(parent)
	local g = UITheme.cluster(parent, "Bars", Vector2.new(0.5, 1), "pinned above the bottom safe edge", 4, true)
	-- stamina row: wing icon + bar
	local st = UITheme.frame(g, { Name = "Stamina", Transparency = 1, ZIndex = 4 })
	UITheme.icon(st, "icon_wings", { Name = "Icon", Size = UDim2.fromScale(0.034 / BW, 1), Position = UDim2.fromScale(0.025 / BW, 0.5), ZIndex = 8 })
	local stTrack, stFill, stGrad = makeBar(st, 5)
	stTrack.Size = UDim2.fromScale(0.564 / BW, 0.53)
	stTrack.Position = UDim2.fromScale(0.338 / BW, 0.5)
	-- Overdrive row: bolt + segmented bar + centred caption pill
	local od = UITheme.frame(g, { Name = "Overdrive", Transparency = 1, ZIndex = 4 })
	UITheme.icon(od, "icon_overdrive", { Name = "Bolt", Size = UDim2.fromScale(0.05 / BW, 1), Position = UDim2.fromScale(0.025 / BW, 0.5), ZIndex = 9 })
	local odTrack, odFill, odGrad = makeBar(od, 5)
	odTrack.Size = UDim2.fromScale(0.564 / BW, 0.4)
	odTrack.Position = UDim2.fromScale(0.338 / BW, 0.5)
	for i = 1, 9 do
		UITheme.frame(odTrack, { Name = "Seg" .. i, Color = C.Black, Transparency = 0.55, Size = UDim2.fromScale(0.004, 0.62), Position = UDim2.fromScale(i / 10, 0.5), ZIndex = 8 })
	end
	local cap = UITheme.pill(od, { Name = "Caption", Kind = "Slate", Text = "OVERDRIVE 0%", Size = UDim2.fromScale(0.3 / BW, 0.8), Position = UDim2.fromScale(0.338 / BW, 0.5), Corner = 0.5, Stroke = 0.09, ZIndex = 10, LabelSize = UDim2.fromScale(0.9, 0.72) })
	el.Bars, el.StHolder, el.StFill, el.StGrad = g, st, stFill, stGrad
	el.OdHolder, el.OdFill, el.OdGrad = od, odFill, odGrad
	el.CapGrad, el.CapText = cap:FindFirstChildOfClass("UIGradient"), cap:FindFirstChild("Label")
	table.insert(flightGroups, g)
end

local function layoutBars(mt)
	local k = math.min(fk, 0.9 * mt.W / mt.H / BW)
	el.Bars.Size = UDim2.fromScale(BW * k, BH * k)
	el.Bars.Position = UDim2.fromScale(0.5, 0.975)
	UITheme.placeU(el.StHolder, BW, BH, BW / 2, SH / 2, BW, SH)
	UITheme.placeU(el.OdHolder, BW, BH, BW / 2, SH + BGAP + OH / 2, BW, OH)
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
		el.StFill.Size = ST_FILL[i]
		el.StFill.Visible = i > 0
	end
	local low = f < LOW_STAMINA
	if low ~= stLow then
		stLow = low
		el.StGrad.Color = if low then SEQ.Red else SEQ.Sky
	end
	if low and f > 0 and State.FlightState == "Flying" then
		local now = os.clock()
		if now >= nextShake then
			nextShake = now + SHAKE_EVERY
			if UITheme.shake then
				UITheme.shake(el.StHolder) -- 0.24 s wiggle, once per SHAKE_EVERY (not per frame)
			end
		end
	end
end

local function updateOverdrive()
	if not el.OdFill or not el.CapText then
		return
	end
	local lp = Players.LocalPlayer
	local od = EventsConfig.Overdrive
	local max = math.max(1, tonumber(od.Max) or 100)
	local charge = tonumber(lp:GetAttribute("OverdriveCharge")) or 0
	local remaining = tonumber(lp:GetAttribute("OverdriveRemaining")) or 0
	charge = if charge ~= charge then 0 else math.clamp(charge, 0, max)
	remaining = if remaining ~= remaining then 0 else math.max(0, remaining)
	local state, frac
	if remaining > 0 then
		state, frac = "Active", math.clamp(remaining / math.max(1, tonumber(od.DurationSeconds) or 120), 0, 1)
	elseif charge >= max then
		state, frac = "Ready", 1
	else
		state, frac = "Charging", charge / max
	end
	local i = math.floor(frac * N_OD + 0.5)
	if i ~= odIdx then
		odIdx = i
		el.OdFill.Size = OD_FILL[i]
		el.OdFill.Visible = i > 0
	end
	if state ~= odState then
		odState = state
		odSec = -1
		el.OdGrad.Color = SEQ.OdFill[state]
		if el.CapGrad then
			el.CapGrad.Color = SEQ.Cap[state]
		end
	end
	local text = nil
	if state == "Active" then
		local sec = math.floor(remaining)
		if sec ~= odSec then -- at most once per second
			odSec = sec
			text = string.format("x%d POWER %s", tonumber(od.WingPowerMult) or 4, UITheme.fmtClock(sec))
		end
	elseif state == "Ready" then
		text = "OVERDRIVE READY!"
	else
		text = OD_TEXT[math.clamp(math.floor(charge / max * 100), 0, 99)]
	end
	if text and el.CapText.Text ~= text then
		el.CapText.Text = text
	end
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
	local sum = absArea(el.ArrivalHolder) + absArea(el.Track) + absArea(el.Marker) + absArea(el.StHolder) + absArea(el.OdHolder)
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
				sum += value.TextBounds.X * value.TextBounds.Y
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
	for _, g in hud.GetChrome() do
		UITheme.fadeGroup(g, chromeShown, time, alpha)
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
	posIdx, stIdx, odIdx, stLow, odState = -1, -1, -1, nil, nil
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
		for _, g in flightGroups do
			UITheme.fadeGroup(g, wantFlight, 0.25)
		end
	end
end

local function layout(mt)
	lastMt = mt
	fk = flightScale(mt)
	layoutArrival(mt)
	layoutAltitude(mt)
	layoutBars(mt)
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
	elseif dynamic and chromeShown and not calm and os.clock() - lastWake >= CALM_SECONDS then
		calm = true
		applyChrome(0.6)
	end
end

---------------------------------------------------------------------------------------------------------- lifecycle
function DynamicHUD.Init(ctx)
	State = ctx.State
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
		ST_FILL[i] = UDim2.fromScale(i / N_FILL, 1)
	end
	for i = 0, N_OD do
		OD_FILL[i] = UDim2.fromScale(i / N_OD, 1)
	end
	for i = 0, 99 do
		OD_TEXT[i] = "OVERDRIVE " .. i .. "%"
	end
	local G = UITheme.Gradients
	SEQ.Sky, SEQ.Red = seq(G.Sky), seq(G.Red)
	SEQ.OdFill = { Charging = seq(G.Gold), Ready = seq(G.Lime), Active = seq(G.Luck) }
	SEQ.Cap = { Charging = seq(G.Slate), Ready = seq(G.Gold), Active = seq(G.Luck) }

	gui = UITheme.screenGui(playerGui, "FlightHUD", 11)
	buildArrival(gui)
	buildAltitude(gui)
	buildBars(gui)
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
	lp:GetAttributeChangedSignal("OverdriveCharge"):Connect(updateOverdrive)
	lp:GetAttributeChangedSignal("OverdriveRemaining"):Connect(updateOverdrive)

	lastWake = os.clock()
	onSettings()
	onFlightState(State.FlightState)
	updateOverdrive()
	updateBest()
end

function DynamicHUD.Start(ctx)
	if not gui then
		return
	end
	local wrap = if ctx.PerfStats and ctx.PerfStats.Wrap then ctx.PerfStats.Wrap else UITheme.wrap
	RunService.Heartbeat:Connect(wrap("DynamicHUD", step))
end

return DynamicHUD
