--!nocheck
-- DynamicHUDController (S5, Wave 1): flight HUD and chrome visibility (master prompt 4.3 "Mid-Flight Cleanup", GDD 6C).
--   Chrome (HUDController.GetChrome: sidebar, Rested column, boost pill, bar of effects) shows only in FlightState
--   "Hub"; launch prep, flight, dive and reveal fade it out. HUDController.SetMode moves the touch currency rows
--   (hidden during launch prep, top-left in flight). ScreenGui "FlightHUD" (DisplayOrder 11) shows in Flying / Diving:
--     Arrival pill (top centre): "BREEZE VALLEY  ->  RAINBOW CLOUDLANDS" in the zone accents for 2.6 s after
--       Signals.ZoneEntered (down from the top edge once no film or black bar is up, gold NEW! sticker on a first
--       visit), then only the current section.
--     Altitude bar (right edge, REF-177): the map of the flight (2026-12-31, owner: "improve the visibilty of the minigame map a bit more so users
--       intuitively know whwre to go"): the section he is in takes the middle of it, the ones behind him and those to come are pressed together
--       below and above. The next section's picture waits at its gate, his wings climb to it. A line for every gate (gold once passed), a gold line at
--       BestDistance; the part above the marker is dimmed.
--     Stamina bar (Day 10, owner): vertical, beside the character at the right wing tip, following it on screen every
--       frame. Run.Stamina / Run.StaminaMax: lime, gold under 50 %, red with a gentle shake under 20 %, its outline
--       pulsing red under 10 %.
--     Day 21: each paid golden ring floats "+$N" up from the stamina bar (DynamicHUD.RingPay, called by FlightClient).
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
local WindowScene = require(script.Parent:WaitForChild("UI"):WaitForChild("WindowScene"))
local SectionCard = require(script.Parent:WaitForChild("UI"):WaitForChild("SectionCard")) -- the sections' colours
local Toasts = require(script.Parent:WaitForChild("UI"):WaitForChild("Toasts"))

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
-- suits so slim a strip; at least SKY_W of its 1024 px show at once. Later that day ("it looks a little cheaper"): from one
-- section to the next each painting has its own side (SKY_SIDE of the pill), and a long pill shows more of it; stretched
-- over the whole pill they were blown up into loose blocks
local BAND = { 290, 300, 200, 150, 140, 150, 150, 150, 150, 150, 205, 150, 150, 150, 150, 150 }
local SKY_W, SKY_SIDE = 760, 0.6
local FLIGHT = { Flying = true } -- states that show the flight HUD (its gauges fade out at the stamina-0 stall)
local MODE = { Aiming = "Launch", Timing = "Launch", Launching = "Launch", Flying = "Flight", Diving = "Flight", Revealing = "Flight" }

-- stamina bar: wing span in studs per tier (assets/models/VoxelWings "span"); a table because the model's own extents
-- change every frame while the wings beat
local SPAN = { 15.8, 16.3, 16.3, 16.3, 15.7, 16.3, 14.3, 15.6, 15.8, 16.0, 16.2, 16.4, 18.1, 18.5, 18.7, 19.1 }
local STAMINA_W, STAMINA_H = 0.046, 0.205 -- layout units (x flight scale)
local FOLLOW_RATE = 18 -- 1/s: how quickly the bar catches up with the character on screen
local STAMINA_STEP = "ConstellationStaminaBar"

local N_ALT, N_FILL = 540, 200 -- steps of the marker, 0.5 % stamina steps
local ST_FILL = {}
local MAP_PAST, MAP_COMING, MAP_EACH = 0.17, 0.2, 0.05 -- shares of the bar: all sections behind him, all to come, and one of them if they are few
local MAP_TURN = 0.6 -- seconds the map takes to turn to the next section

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
local posIdx, stIdx = -1, -1
local stKind, stEmpty = nil, false
local barX, barY = nil, nil -- smoothed screen place of the stamina bar (nil = snap on the next frame)
local nextShake = 0
local shownZone, arrivalToken, arrivalWords = 0, 0, ""
local flightToken = 0

local function hex(c)
	return string.format("#%02X%02X%02X", math.floor(c.R * 255 + 0.5), math.floor(c.G * 255 + 0.5), math.floor(c.B * 255 + 0.5))
end

-- the smallest flight text (0.03 u) stays >= 12.5 px on phones and small windows
local function flightScale(mt)
	return math.clamp(12.5 / (0.0288 * mt.H), 1, 2)
end

---------------------------------------------------------------------------------------------------------- arrival pill
local function slideSkies(s)
	for _, k in el.Skies do
		if k.Zone then
			local q = if UITheme.Motion and UITheme.Motion.reduced then 0.5 else math.clamp((s - k.Zone.StartS) / (k.Zone.EndS - k.Zone.StartS), 0, 1.3)
			k.Image.ImageRectOffset = Vector2.new(6 + q * (1012 - k.W) / 1.3, k.Y)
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
	local w = math.clamp(UITheme.wide(arrivalWords, 0.66 * h) + 1.9 * h, h * 4, maxW)
	local cw, ch = w + h * 1.6, h * 1.45
	el.Arrival.Size = UDim2.fromScale(cw, ch)
	el.Arrival.Position = UDim2.fromScale(0.5, 0.02)
	UITheme.placeU(el.ArrivalHolder, cw, ch, cw / 2, h * 0.9, w, h)
	local side = if el.Skies[2].Zone then SKY_SIDE else 1
	for i, k in el.Skies do
		k.W = math.clamp(110 * side * w / h, SKY_W, 1000)
		local tall = k.W * h / (side * w)
		k.Image.Size, k.Image.Position = UDim2.fromScale(side, 1), UDim2.fromScale(if i == 1 then 1 - side / 2 else side / 2, 0.5)
		k.Image.ImageRectSize = Vector2.new(k.W, tall)
		k.Y = if k.Zone then BAND[k.Zone.Id] - tall / 2 else 0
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
	arrivalWords = to.ShortName
	local from = fromZone and ZonesConfig.Get(fromZone)
	if unlocked then -- first visit (Day 2 breakthrough banner)
		text = "NEW SECTION UNLOCKED: " .. text
		arrivalWords = "NEW SECTION UNLOCKED: " .. arrivalWords
	elseif from then
		text = string.format('<font color="%s">%s</font>  →  %s', nameHex(from), from.ShortName, text)
		arrivalWords = from.ShortName .. "  →  " .. arrivalWords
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
	if lastMt then
		layoutArrival(lastMt)
	end
end

local function buildArrival(parent)
	local g = UITheme.cluster(parent, "Arrival", Vector2.new(0.5, 0), "pinned under the top edge", 5, "fade")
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
		el.Skies[i] = { Image = im, Y = 0, W = SKY_W }
	end
	local cut = Instance.new("UIGradient") -- the two paintings run into each other in the middle
	cut.Rotation = 12
	cut.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.74, 0), NumberSequenceKeypoint.new(0.98, 1), NumberSequenceKeypoint.new(1, 1) })
	cut.Parent = el.Skies[2].Image
	local veil = WindowScene.Veil(body, C.White, 0.5, 0, { 0, 0.9, 0.14, 0.62, 0.3, 0.26, 0.7, 0.26, 0.86, 0.62, 1, 0.9 })
	veil.ZIndex = 3
	el.Shade = veil:FindFirstChildOfClass("UIGradient")
	local label = UITheme.label(body, { Name = "Text", Text = "", Size = UDim2.fromScale(0.92, 0.66), Position = UDim2.fromScale(0.5, UITheme.LABEL_Y), ZIndex = 9, Glow = true })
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
		local told = false -- it has shown the name in big letters: the pill does not say the same again
		while arrivalToken == tok and filmBars() do
			told = told or string.find(Players.LocalPlayer:GetAttribute("FilmName") or "", "^Horizon") ~= nil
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
		setArrival(if prev >= 1 and zoneId > prev and not told then prev else nil, zoneId, isNew and not told)
		el.NewHolder.Visible = isNew and not told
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
-- where every gate lies on the bar while he is in section c: edges[i] = the end of section i, edges[0] = 0
local edges, wantEdges, fromEdges, turnAt, mapAt = {}, {}, {}, -10, 0
local function mapFor(c)
	local n = #ZonesConfig.List
	local lo = if c <= 1 then 0 else math.min(MAP_EACH * (c - 1), MAP_PAST)
	local hi = if c >= n then 1 else 1 - math.min(MAP_EACH * (n - c), MAP_COMING)
	local out = { [0] = 0 }
	for i = 1, n do
		out[i] = if i < c then lo * i / (c - 1) elseif i == c then hi else hi + (1 - hi) * (i - c) / (n - c)
	end
	return out
end
local function onMap(s)
	for i, z in ZonesConfig.List do
		if s < z.EndS or i == #ZonesConfig.List then
			return edges[i - 1] + (edges[i] - edges[i - 1]) * math.clamp((s - z.StartS) / (z.EndS - z.StartS), 0, 1)
		end
	end
	return 1
end

local updateBest

local function drawMap()
	local list = ZonesConfig.List
	local kps = { ColorSequenceKeypoint.new(0, list[#list].Colors.Accent) } -- rotation 90: top (time 0) to bottom (time 1)
	for i = #list, 1, -1 do
		table.insert(kps, ColorSequenceKeypoint.new(math.clamp(1 - (edges[i - 1] + edges[i]) / 2, 0.004 * (#list - i + 1), 1 - 0.004 * i), list[i].Colors.Accent))
	end
	table.insert(kps, ColorSequenceKeypoint.new(1, list[1].Colors.Accent))
	el.MapGradient.Color = ColorSequence.new(kps)
	for i, t in ticks do
		t.Frame.Position = UDim2.fromScale(0.5, 1 - edges[i])
	end
	if mapAt > 0 and mapAt < #list then
		el.Next.Position = UDim2.new(el.Next.Position.X, UDim.new(el.TrackTop + (1 - edges[mapAt]) * el.TrackHigh, 0))
	end
	updateBest()
end

local function turnMap(c, now)
	if c ~= mapAt then
		local first = mapAt == 0
		mapAt = c
		fromEdges = if first then mapFor(c) else table.clone(edges)
		wantEdges = mapFor(c)
		turnAt = now
		el.Next.Visible = c < #ZonesConfig.List
		if el.Next.Visible then
			el.NextPicture.Image = UITheme.asset(string.format("zone_%02d", c + 1)) or ""
			el.NextRim.Color = ZonesConfig.List[c + 1].Colors.Accent
			if not first then
				UITheme.pop(el.Next, 0.5, 0.5)
			end
			for i = c + 1, math.min(c + 3, #ZonesConfig.List) do -- the next three are here before their window opens (a picture that is shown nowhere is not fetched)
				if not el.Dots[i] then
					local dot = Instance.new("ImageLabel")
					dot.Name, dot.Image = "Dot" .. i, UITheme.asset(string.format("zone_%02d", i)) or ""
					dot.Size, dot.ImageTransparency, dot.BackgroundTransparency = UDim2.fromScale(0.004, 0.004), 0.98, 1
					dot.Position, dot.Parent = UDim2.fromScale(0.5, 0.5), el.Next
					el.Dots[i] = dot
				end
			end
		end
	end
	local u = math.clamp((now - turnAt) / MAP_TURN, 0, 1)
	if u < 1 or edges[0] == nil or el.Turned ~= c then
		local k = if UITheme.Motion and UITheme.Motion.reduced then 1 else u * u * (3 - 2 * u)
		for i = 0, #ZonesConfig.List do
			edges[i] = fromEdges[i] + (wantEdges[i] - fromEdges[i]) * k
		end
		el.Turned = if u >= 1 then c else nil
		drawMap()
	end
end

local function buildAltitude(parent)
	local g = UITheme.cluster(parent, "Altitude", Vector2.new(1, 0.5), "pinned to the right safe edge", 4, "fade")
	local track = UITheme.frame(g, { Name = "Track", Color = C.White, ZIndex = 4 })
	local list = ZonesConfig.List
	local grad = Instance.new("UIGradient") -- the sections' accents, bottom to top (drawMap)
	grad.Rotation = 90
	grad.Parent = track
	UITheme.corner(track, 0.5)
	-- 2026-12-22 (owner: the HUD "looks a little cheaper" than the game): it had black lines and a grey veil that made mud of
	-- the sections' colours; now the edge and the night violet of every other HUD piece
	local rim = UITheme.frame(track, { Name = "Edge", Transparency = 1, ZIndex = 8 })
	UITheme.corner(rim, 0.5)
	UITheme.outline(rim, { Dark = UITheme.Look.Edge, LightAlpha = 0.3, Bevel = false })
	local cover = UITheme.frame(track, { Name = "Unreached", Color = Color3.fromRGB(26, 12, 66), Transparency = 0.38, Anchor = Vector2.new(0.5, 0), AnchorReason = "dims the bar from the top down to the marker", Position = UDim2.fromScale(0.5, 0), Size = UDim2.fromScale(1, 1), ZIndex = 5 })
	UITheme.corner(cover, 0.5)
	for i, z in list do
		local t = UITheme.frame(track, { Name = "Tick" .. i, Color = C.White, Size = UDim2.fromScale(0.92, 0.007), ZIndex = 7, Visible = i < #list })
		ticks[i] = { Frame = t, EndS = z.EndS, Reached = false }
	end
	local best = UITheme.frame(track, { Name = "Best", Color = C.Gold, Size = UDim2.fromScale(1.5, 0.014), ZIndex = 8, Visible = false })
	UITheme.stroke(best, 0.4, UITheme.Look.Edge, Enum.ApplyStrokeMode.Border)
	local marker = UITheme.icon(track, "icon_wings", { Name = "Marker", Size = UDim2.fromScale(2.1, 2.1), Position = UDim2.fromScale(0.5, 1), ZIndex = 12 })
	-- the next section at its gate: its picture in a round window
	local nxt = UITheme.frame(g, { Name = "Next", Color = UITheme.Look.Edge, ZIndex = 9 })
	UITheme.aspect(nxt, 1)
	UITheme.corner(nxt, 0.5)
	local pic = Instance.new("ImageLabel")
	pic.Name, pic.BackgroundTransparency, pic.ScaleType, pic.ZIndex = "Picture", 1, Enum.ScaleType.Fit, 10
	pic.AnchorPoint, pic.Position, pic.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.96, 0.96)
	pic.Parent = nxt
	local ring = Instance.new("UIStroke")
	ring.ApplyStrokeMode, ring.Thickness, ring.Color = Enum.ApplyStrokeMode.Border, 2, C.White
	ring.Parent = nxt
	el.Altitude, el.Track, el.Cover, el.Best, el.Marker = g, track, cover, best, marker
	el.MapGradient, el.Next, el.NextPicture, el.NextRim, el.Dots = grad, nxt, pic, ring, {}
	table.insert(flightGroups, g)
end

local function layoutAltitude(mt)
	local w, disc = 0.03 * fk, 0.088 * fk
	local side = 0.017 * fk -- his wings are wider than the bar
	local cw = disc + 0.006 * fk + w + side
	local ch = if mt.Touch then 0.5 else 0.56 -- touch ends above the jump button
	local pad = 0.036 * fk -- room for the marker and the picture at both ends (the group it fades in clips)
	el.Altitude.Size = UDim2.fromScale(cw, ch)
	el.Altitude.Position = UDim2.fromScale(1 - UITheme.ux(mt, if mt.Touch then 0.006 else 0.028), if mt.Touch then 0.43 else 0.47)
	local h = ch - 2 * pad
	UITheme.placeU(el.Track, cw, ch, cw - side - w / 2, ch / 2, w, h)
	UITheme.placeU(el.Next, cw, ch, disc / 2, ch / 2, disc * 0.94, disc * 0.94)
	el.TrackTop, el.TrackHigh, el.MapWide = pad / ch, h / ch, w + 2 * side
	el.NextRim.Thickness = math.max(2, 0.0035 * (if workspace.CurrentCamera then workspace.CurrentCamera.ViewportSize.Y else 720))
	el.Turned = nil
	posIdx = -1
end

local function updateAltitude(s)
	s = tonumber(s) or 0
	if s ~= s then
		s = 0
	end
	slideSkies(s)
	turnMap(ZonesConfig.ZoneAt(s), os.clock())
	local i = math.clamp(math.floor(onMap(s) * N_ALT + 0.5), 0, N_ALT)
	if i ~= posIdx then
		posIdx = i
		el.Marker.Position = UDim2.fromScale(0.5, 1 - i / N_ALT)
		el.Cover.Size = UDim2.fromScale(1, 1 - i / N_ALT)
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

function updateBest()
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
		el.Best.Position = UDim2.fromScale(0.5, 1 - (if edges[0] then onMap(best) else best / length))
	end
end

---------------------------------------------------------------------------------------------------------- stamina bar
local function buildStamina(parent)
	local g = UITheme.cluster(parent, "StaminaBar", nil, nil, 4, "fade")
	local holder = UITheme.frame(g, { Name = "Holder", Transparency = 1, ZIndex = 4 }) -- the shake moves this, the follow moves the cluster
	local bar = UITheme.progressBar(holder, { Name = "Track", Vertical = true, Kind = "Lime", Corner = 0.5, Stroke = 0.16, ZIndex = 5 })
	-- Day 17 (owner: "Remove the wing icon next to the flight stamina"): no icon under the bar
	el.Stamina, el.StHolder, el.StBar = g, holder, bar
	el.StStroke = bar.Frame:FindFirstChildOfClass("UIStroke")
	el.StStroke.Transparency = 1 -- Day 17 (owner: "the bar shouldnt have the black border"): outline only as the low pulse
	el.StPulse = TweenService:Create(el.StStroke, TweenInfo.new(0.35, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Color = C.Red })
	table.insert(flightGroups, g)
	-- Day 21: the "+$N" of a ring (DynamicHUD.RingPay); a CanvasGroup so one fade covers all of it, higher than its line so the light round the
	-- letters is not cut. It rides along over the bar
	el.Pays = UITheme.cluster(parent, "RingPays", nil, nil, 4) -- under the section pill (5): on a phone they rose over its words
	do
		local pg = UITheme.cluster(el.Pays, "RingPay", nil, nil, 12, true)
		pg.Size = UDim2.fromScale(4.6, 1.7)
		pg.Position = UDim2.fromScale(0.5, 0.5)
		pg.Visible = false
		local pl = UITheme.label(pg, { Name = "Text", Text = "", Color = C.EquippedLime, Size = UDim2.fromScale(1, 1 / 1.7), ZIndex = 13, Glow = true })
		el.Pay = { Group = pg, Label = pl }
	end
end

local function layoutStamina(mt)
	el.Stamina.Size = UDim2.fromScale(STAMINA_W * fk, STAMINA_H * fk)
	local w = math.max(0.020 * fk, 9 / mt.H) / fk
	UITheme.placeU(el.StBar.Frame, STAMINA_W, STAMINA_H, STAMINA_W / 2, 0.085, w, 0.165)
	el.Pays.Size = UDim2.fromScale(0.2 * fk, 0.048 * fk) -- one line of the ring pays (>= 12 px on a phone through fk)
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
	x = math.clamp(x, UITheme.ux(mt, 0.03) + half, el.Altitude.Position.X.Scale - UITheme.ux(mt, 0.02 + (el.MapWide or 0.06 * fk)) - half)
	local yMax = if mt.Touch then (if x > 0.78 then 0.58 else 0.7) else 0.84
	y = math.clamp(y, 0.16, math.max(0.16, yMax))
	if barX then
		local a = 1 - math.exp(-FOLLOW_RATE * dt)
		barX += (x - barX) * a
		barY += (y - barY) * a
	else
		barX, barY = x, y
	end
	el.Stamina.Position = UDim2.fromScale(barX, barY)
	local payY = barY - (el.Stamina.Size.Y.Scale + el.Pays.Size.Y.Scale) / 2
	if mt.Touch then
		payY = math.max(payY, Toasts.Foot() + el.Pays.Size.Y.Scale / 2)
	end
	if el.Arrival.Visible then -- the newest pay stays in sight below the section pill (and a phone's notice), the older ones pass behind it
		local pill = el.ArrivalBody
		payY = math.max(payY, (pill.AbsolutePosition.Y + pill.AbsoluteSize.Y - gui.AbsolutePosition.Y) / gui.AbsoluteSize.Y + el.Pays.Size.Y.Scale / 2)
	end
	el.Pays.Position = UDim2.fromScale(barX, payY)
end

local function followOn(on)
	RunService:UnbindFromRenderStep(STAMINA_STEP)
	barX = nil
	if on then
		RunService:BindToRenderStep(STAMINA_STEP, Enum.RenderPriority.Camera.Value + 2, followCharacter)
	end
end

local stHit = 0 -- until then the bar is red from a hit. It takes no stamina (owner, 2026-12-25: "a tumble, and no way lost"), so no piece of it goes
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
	local kind = if os.clock() < stHit or f < LOW_STAMINA then "Red" elseif f < 0.5 then "Gold" else "Lime"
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
	local sum = absArea(el.ArrivalHolder) + absArea(el.Track) + absArea(el.Marker) + absArea(el.Next) + absArea(el.Stamina)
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
	local me = Players.LocalPlayer
	local modal = me:GetAttribute("UIModalOpen") == true or me:GetAttribute("Training") == true -- in the Wind Tunnel too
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
			if run.WarpTo then -- the dash over the sections he knows: no name until he is there, and then the last one he raced through
				el.Arrival.Visible, shownZone = false, math.max(1, ZonesConfig.ZoneAt(run.S) - 1)
			end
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
	-- precomputed values: the 30 Hz tick only indexes these
	for i = 0, N_FILL do
		ST_FILL[i] = UDim2.fromScale(1, i / N_FILL)
	end

	gui = UITheme.screenGui(playerGui, "FlightHUD", 11)
	buildArrival(gui)
	buildAltitude(gui)
	buildStamina(gui)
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
	S.CloudHit:Connect(function()
		wake()
		if flightShown then
			stHit = os.clock() + 0.45
			UITheme.pop(el.StHolder, 1.7, 0.5)
		end
	end)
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

	-- what a press under an open window or in the training faded away comes back after it
	for _, mark in { "UIModalOpen", "Training" } do
		lp:GetAttributeChangedSignal(mark):Connect(function()
			if lp:GetAttribute(mark) ~= true and chromeShown then
				calm, lastWake = false, os.clock()
				applyChrome(0.12)
			end
		end)
	end

	lastWake = os.clock()
	onSettings()
	onFlightState(State.FlightState)
	updateBest()
end

-- Day 21 (owner: "make sure players are being rewarded for hitting the golden rings"): "+$N" rises from the top of
-- the stamina bar and fades; FlightClient calls it with the Money FlightServer paid.
-- 2026-12-25: streak = rings taken in a row ("x5  +$N"); luck = a luck pickup, in place of the money ("+1x LUCK").
local LUCK = Color3.fromRGB(214, 178, 255)
-- 2026-12-31 (owner: "too many things going on"): one line that counts up where it stands (three rose over one another before). A luck
-- pickup is rare: it keeps the line for LUCK_STAYS seconds, the rings' money goes on counting at the bottom left.
local LUCK_STAYS, luckUntil = 0.7, 0
function DynamicHUD.RingPay(amount, streak, luck)
	local p, now = el.Pay, os.clock()
	if not p or not flightShown or not el.StHolder.Visible or (not luck and now < luckUntil) then
		return
	end
	luckUntil = if luck then now + LUCK_STAYS else 0
	local g = p.Group
	p.Label.Text = if luck then "+1x LUCK"
		else (if (streak or 0) >= 2 then "x" .. streak .. "  " else "") .. "+$" .. UITheme.fmtShort(amount)
	p.Label.TextColor3 = if luck then LUCK elseif (streak or 0) >= 2 then C.Gold else C.EquippedLime
	if p.Fade then
		p.Fade:Cancel()
	end
	g.GroupTransparency = 0
	g.Visible = true
	p.Fade = TweenService:Create(g, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.8), { GroupTransparency = 1 })
	p.Fade:Play()
	if not (UITheme.Motion and UITheme.Motion.reduced) then
		UITheme.pop(p.Label, 0.85, 0.15)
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
