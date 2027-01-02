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
--       below and above. The next section's medallion waits at its gate in a golden ring that fills as he comes nearer and bursts as he passes; his wings climb to it. A seam for every gate (the one before him white), a gold line at
--       BestDistance; the part above the marker is dimmed.
--     Stamina bar (Day 10, owner): vertical, beside the character at the right wing tip, following it on screen every
--       frame. Run.Stamina / Run.StaminaMax: lime, gold under 50 %, red with a gentle shake under 20 %, its outline
--       pulsing red under 10 %.
--     Day 21: each money pickup floats "+$N" up from the stamina bar (DynamicHUD.RingPay, called by FlightClient).
--     Luck (top middle; 2027-01-01, owner: the hoops "gives luck multipliers for the run instead of money"): the luck his pet will be drawn with
--       (HUDController.LuckNow). Every hoop punches it up, it leaps at every gate, and it is larger and in another colour at x2, x3, x5 and x10 of what this flight has made.
--     Dash (Flight/WarpLaunch; owner: "have another system to display that instead"): while he dashes over the sections he knows there is no stamina bar. The
--       distance races up in large numbers over a row of the sections' round pictures, and each bursts into light as he goes through its gate. Then the bar comes in, full.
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
local RescueUI = require(script.Parent:WaitForChild("UI"):WaitForChild("RescueUI"))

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
local RIM = 0.86 -- a medallion's rim is a circle of this share of its picture; the landmark may stand out over it (tools/art/zone_emblems.py)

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
local dashing = false -- Flight/WarpLaunch has him: no stamina bar
local dashUp = false -- its number still stands at the top: the luck and the section's pill wait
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

local updateBest, showLuck, setDash

local function medallion(id)
	return UITheme.asset(string.format("zone_disc_%02d", id)) or ""
end

-- a section's medallion whose rim is `across` of its parent's width
local function emblem(parent, name, across, z)
	local im = Instance.new("ImageLabel")
	im.Name, im.BackgroundTransparency, im.ScaleType, im.ZIndex = name, 1, Enum.ScaleType.Fit, z
	im.AnchorPoint, im.Position, im.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(across / RIM, across / RIM)
	im.Parent = parent
	return im
end

-- how full the ring round the next section is: two halves, each with a stroke that a turning gradient uncovers, clockwise from the top
local function fillNext(q)
	local a = 2 * math.floor(q * 180 + 0.5)
	if a ~= el.NextTurn then
		el.NextTurn = a
		el.NextHalves[1].Rotation, el.NextHalves[2].Rotation = math.min(a, 180), math.max(a, 180)
		el.NextStrokes[1].Enabled, el.NextStrokes[2].Enabled = a > 0, a > 180 -- an empty half left a hair of light in the seam
	end
end

-- a picture grows from `from` to `to` times `size` and is gone: it stands for `wait` seconds, then fades in `time`
local function grow(im, size, from, to, time, wait)
	im.ImageTransparency, im.Size = 0, UDim2.fromScale(size.X.Scale * from, size.Y.Scale * from)
	TweenService:Create(im, TweenInfo.new(time + wait, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(size.X.Scale * to, size.Y.Scale * to) }):Play()
	TweenService:Create(im, TweenInfo.new(time, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, wait), { ImageTransparency = 1 }):Play()
end

local function burstNext(id) -- he has passed its gate: its medallion grows into light, and the next one comes up behind it
	if UITheme.Motion and UITheme.Motion.reduced then
		return
	end
	local color = ZonesConfig.List[id].Colors.Accent
	el.Gone.Image, el.GoneLight.ImageColor3, el.GoneRing.ImageColor3 = medallion(id), color:Lerp(C.White, 0.6), color:Lerp(C.White, 0.3)
	for _, im in { el.Gone, el.GoneLight, el.GoneRing } do
		im.Position = el.Next.Position
	end
	grow(el.Gone, el.NextSize, 1, 1.45, 0.22, 0.1)
	grow(el.GoneLight, el.NextSize, 1.2, 1.9, 0.4, 0.08)
	grow(el.GoneRing, el.NextSize, 0.9, 1.75, 0.4, 0.05)
end

local function drawMap()
	local list = ZonesConfig.List
	local kps = { ColorSequenceKeypoint.new(0, list[#list].Colors.Accent) } -- rotation 90: top (time 0) to bottom (time 1)
	for i = #list, 1, -1 do
		table.insert(kps, ColorSequenceKeypoint.new(math.clamp(1 - (edges[i - 1] + edges[i]) / 2, 0.004 * (#list - i + 1), 1 - 0.004 * i), list[i].Colors.Accent))
	end
	table.insert(kps, ColorSequenceKeypoint.new(1, list[1].Colors.Accent))
	el.MapGradient.Color = ColorSequence.new(kps)
	for i, t in ticks do
		t.Position = UDim2.fromScale(0.5, 1 - edges[i])
	end
	if mapAt > 0 and mapAt < #list then
		el.Next.Position = UDim2.new(el.Next.Position.X, UDim.new(el.TrackTop + (1 - edges[mapAt]) * el.TrackHigh, 0))
	end
	updateBest()
end

local function turnMap(c, now)
	if c ~= mapAt then
		local first = mapAt == 0
		if not first and c == mapAt + 1 and not dashing then -- in a dash the row bursts already
			burstNext(c)
		end
		mapAt = c
		fromEdges = if first then mapFor(c) else table.clone(edges)
		wantEdges = mapFor(c)
		turnAt = now
		for i, t in ticks do
			t.BackgroundColor3 = if i == c then C.White else UITheme.Look.Edge
		end
		el.Next.Visible = c < #ZonesConfig.List
		if el.Next.Visible then
			el.NextPicture.Image = medallion(c + 1)
			if not first then
				UITheme.pop(el.Next, 0.5, 0.5)
			end
			for i = c + 1, math.min(c + 3, #ZonesConfig.List) do -- the next three are here before their window opens (a picture that is shown nowhere is not fetched)
				if not el.Dots[i] then
					local dot = Instance.new("ImageLabel")
					dot.Name, dot.Image = "Dot" .. i, medallion(i)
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
	local cover = UITheme.frame(track, { Name = "Unreached", Color = Color3.fromRGB(26, 12, 66), Transparency = 0.48, Anchor = Vector2.new(0.5, 0), AnchorReason = "dims the bar from the top down to the marker", Position = UDim2.fromScale(0.5, 0), Size = UDim2.fromScale(1, 1), ZIndex = 5 })
	UITheme.corner(cover, 0.5)
	for i in list do
		ticks[i] = UITheme.frame(track, { Name = "Tick" .. i, Color = UITheme.Look.Edge, Size = UDim2.fromScale(0.92, 0.006), ZIndex = 7, Visible = i < #list }) -- white for all, they were a bar code over the sections' colours
	end
	local best = UITheme.frame(track, { Name = "Best", Color = C.Gold, Size = UDim2.fromScale(1.5, 0.014), ZIndex = 8, Visible = false })
	UITheme.stroke(best, 0.4, UITheme.Look.Edge, Enum.ApplyStrokeMode.Border)
	local marker = UITheme.icon(track, "icon_wings", { Name = "Marker", Size = UDim2.fromScale(2.1, 2.1), Position = UDim2.fromScale(0.5, 1), ZIndex = 12 })
	-- the next section at its gate: its medallion on a dark round plate, whose free edge is the track of the ring that fills
	local nxt = UITheme.frame(g, { Name = "Next", Color = UITheme.Look.Edge, ZIndex = 9 })
	UITheme.aspect(nxt, 1)
	UITheme.corner(nxt, 0.5)
	el.NextHalves, el.NextStrokes = {}, {}
	for k = 1, 2 do -- right, left
		local half = UITheme.frame(nxt, { Name = "Half" .. k, Transparency = 1, Position = UDim2.fromScale(if k == 1 then 0.75 else 0.25, 0.5), Size = UDim2.fromScale(0.5, 1), ZIndex = 10 })
		half.ClipsDescendants = true
		local circle = UITheme.frame(half, { Name = "Circle", Transparency = 1, Position = UDim2.fromScale(if k == 1 then 0 else 1, 0.5), Size = UDim2.fromScale(1.64, 0.82), ZIndex = 10 })
		UITheme.corner(circle, 0.5)
		local stroke, turn = Instance.new("UIStroke"), Instance.new("UIGradient")
		stroke.ApplyStrokeMode, stroke.Color, stroke.Parent = Enum.ApplyStrokeMode.Border, C.Gold, circle
		turn.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.499, 0), NumberSequenceKeypoint.new(0.501, 1), NumberSequenceKeypoint.new(1, 1) })
		turn.Parent = stroke
		el.NextHalves[k], el.NextStrokes[k] = turn, stroke
	end
	local pic = emblem(nxt, "Picture", 0.8, 11)
	el.Gone, el.GoneLight, el.GoneRing = emblem(g, "Passed", 1, 12), emblem(g, "PassedLight", 1, 13), emblem(g, "PassedRing", 1, 13)
	el.GoneLight.Image, el.GoneRing.Image = UITheme.asset("vfx_glow") or "", UITheme.asset("vfx_ring") or ""
	for _, im in { el.Gone, el.GoneLight, el.GoneRing } do
		im.ImageTransparency = 1
		im:SetAttribute("Decor", true)
	end
	el.Altitude, el.Track, el.Cover, el.Best, el.Marker = g, track, cover, best, marker
	el.MapGradient, el.Next, el.NextPicture, el.Dots = grad, nxt, pic, {}
	table.insert(flightGroups, g)
end

local function layoutAltitude(mt)
	local w, disc = 0.03 * fk, 0.1 * fk
	local room = 0.35 * disc -- beside the medallion, for its burst
	local side = 0.017 * fk -- his wings are wider than the bar
	local cw = room + disc + 0.006 * fk + w + side
	local ch = if mt.Touch then 0.5 else 0.56 -- touch ends above the jump button
	local pad = 0.036 * fk -- room for the marker and the picture at both ends (the group it fades in clips)
	el.Altitude.Size = UDim2.fromScale(cw, ch)
	el.Altitude.Position = UDim2.fromScale(1 - UITheme.ux(mt, if mt.Touch then 0.006 else 0.028), if mt.Touch then 0.43 else 0.47)
	local h = ch - 2 * pad
	UITheme.placeU(el.Track, cw, ch, cw - side - w / 2, ch / 2, w, h)
	UITheme.placeU(el.Next, cw, ch, room + disc / 2, ch / 2, disc, disc)
	el.NextSize = UDim2.fromScale(0.8 / RIM * disc / cw, 0.8 / RIM * disc / ch)
	el.TrackTop, el.TrackHigh, el.MapWide = pad / ch, h / ch, w + 2 * side
	for _, stroke in el.NextStrokes do
		stroke.Thickness = 0.07 * disc * (if workspace.CurrentCamera then workspace.CurrentCamera.ViewportSize.Y else 720)
	end
	el.Turned = nil
	posIdx = -1
end

local function updateAltitude(s)
	s = tonumber(s) or 0
	if s ~= s then
		s = 0
	end
	slideSkies(s)
	local at = ZonesConfig.ZoneAt(s)
	turnMap(at, os.clock())
	local z = ZonesConfig.List[at]
	fillNext(math.clamp((s - z.StartS) / (z.EndS - z.StartS), 0, 1))
	local i = math.clamp(math.floor(onMap(s) * N_ALT + 0.5), 0, N_ALT)
	if i ~= posIdx then
		posIdx = i
		el.Marker.Position = UDim2.fromScale(0.5, 1 - i / N_ALT)
		el.Cover.Size = UDim2.fromScale(1, 1 - i / N_ALT)
		el.Cover.Visible = i < N_ALT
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
	el.StHolder.Visible = p.Z > 0 and not dashing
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

---------------------------------------------------------------------------------------------------------- luck
-- what this flight has made of his luck so far (RunLuckX) -> how large, and the letters' paint
local LUCK_STEPS = {
	{ 1, 0.066, C.White }, { 2, 0.076, C.EquippedLime }, { 3, 0.086, Color3.fromRGB(120, 226, 255) }, { 5, 0.098, Color3.fromRGB(226, 150, 255) }, { 10, 0.114, "gold" },
}
local luckStep, luckSeen = 0, 0
local function buildLuck(parent)
	local g = UITheme.cluster(parent, "RunLuck", nil, nil, 5, "fade")
	local hold = UITheme.frame(g, { Name = "Hold", Transparency = 1, ZIndex = 5 })
	local flare = Instance.new("ImageLabel") -- the light behind it at a gate and at a new step
	flare.Name, flare.BackgroundTransparency, flare.Image, flare.ImageTransparency = "Flare", 1, UITheme.asset("vfx_glow") or "", 1
	flare.AnchorPoint, flare.Position, flare.Size, flare.ZIndex = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 2.6), 4
	flare:SetAttribute("Decor", true)
	flare.Parent = hold
	el.Luck, el.LuckHold, el.LuckFlare = g, hold, flare
	el.LuckText = UITheme.label(hold, { Name = "Text", Text = "", ZIndex = 6, Glow = true })
	table.insert(flightGroups, g)
end

local function layoutLuck()
	local h = 0.114 * fk
	el.Luck.Size = UDim2.fromScale(6.4 * h, h)
	el.Luck.Position = UDim2.fromScale(0.5, 0.02 + 0.056 * 1.45 * fk + 0.5 * h + 0.004) -- under the section's pill
	luckStep = 0
end

-- from = how much larger it is for a moment (nil: nobody has earned anything, it only says what is so)
function showLuck(from)
	local run = State.Run
	if not el.Luck or not run or not flightShown or dashUp then
		return
	end
	local made, now = tonumber(Players.LocalPlayer:GetAttribute("RunLuckX")) or 1, hud.LuckNow()
	local step = 1
	for i, s in LUCK_STEPS do
		if made >= s[1] - 0.001 then
			step = i
		end
	end
	local up = step > luckStep and luckStep > 0
	if step ~= luckStep then
		luckStep = step
		local s = LUCK_STEPS[step]
		el.LuckText.Size = UDim2.fromScale(1, s[2] / LUCK_STEPS[#LUCK_STEPS][2])
		if type(s[3]) == "string" then
			UITheme.gradText(el.LuckText, "Gold")
		else
			el.LuckText.TextColor3 = s[3]
			el.LuckText:SetAttribute("SculptPaint", s[3])
		end
		el.LuckFlare.ImageColor3 = if type(s[3]) == "string" then C.Gold else s[3]
	end
	local was = luckSeen
	luckSeen = now
	local leap = up or (from or 0) > 1.4
	if not from or was <= 0 then
		UITheme.animate(el.LuckText, 0, function()
			el.LuckText.Text = hud.LuckWords(now) .. " LUCK"
		end)
	else
		UITheme.countTo(el.LuckText, was, now, if leap then 0.45 else 0.18, { Format = hud.LuckWords, Suffix = " LUCK" })
	end
	if from then
		UITheme.pop(el.LuckHold, if leap then 1.7 else from, if leap then 0.45 else 0.26)
		if leap then
			el.LuckFlare.ImageTransparency = 0.1
			TweenService:Create(el.LuckFlare, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { ImageTransparency = 1 }):Play()
		end
	end
end

---------------------------------------------------------------------------------------------------------- dash
local DISC_DARK = Color3.fromRGB(104, 96, 150) -- still to come: in shade, and yet one sees what it is
local DISCS = #ZonesConfig.List
local DISC = 0.13 -- the largest they are (x flight scale)
local LAST = 0.5 -- seconds the number stands once he is there
local dash = { Lit = 0, At = -1, Ends = 0, Going = false, Wide = 1 }
local function buildDash(parent)
	local g = UITheme.cluster(parent, "Dash", nil, nil, 6)
	g.Visible = false
	local number = UITheme.label(g, { Name = "Distance", Text = "", ZIndex = 9, Glow = true })
	UITheme.gradText(number, "Gold")
	local row = UITheme.frame(g, { Name = "Row", Transparency = 1, ZIndex = 6 })
	el.Dash, el.DashNumber, el.DashRow, el.Discs = g, number, row, {}
	-- a picture is only there once it has been drawn: a pixel of each from the launch pad on, so the row is whole in the dash's first frame
	local early = UITheme.screenGui(parent.Parent, "DashPictures", -100)
	early.Enabled = false
	el.Early = early
	for i = 1, DISCS do
		local f = UITheme.frame(row, { Name = "Section" .. i, Transparency = 1, ZIndex = 7, Visible = false })
		UITheme.aspect(f, 1)
		local light = emblem(f, "Light", 1, 9)
		light.Image = UITheme.asset("vfx_glow") or ""
		light:SetAttribute("Decor", true)
		local pic = emblem(f, "Picture", 1, 8)
		pic.Image = medallion(i)
		local dot = Instance.new("ImageLabel")
		dot.Name, dot.BackgroundTransparency, dot.ImageTransparency = "Dot" .. i, 1, 0.98
		dot.Image, dot.Size, dot.Position = medallion(i), UDim2.fromOffset(2, 2), UDim2.fromScale(0.5, 0.5)
		dot.Parent = early
		el.Discs[i] = { Frame = f, Picture = pic, Light = light }
	end
end

local function layoutDash(mt)
	local h = 0.15 * fk
	local wide = math.min(0.94 * mt.W / mt.H - 0.24 * fk, 1.72 * fk) -- clear of the map at the right, on both sides alike
	local high = h + 0.13 * fk
	el.Dash.Size = UDim2.fromScale(wide, high)
	el.Dash.Position = UDim2.fromScale(0.5, 0.03 + high / 2)
	UITheme.placeU(el.DashNumber, wide, high, wide / 2, h / 2, wide, h)
	UITheme.placeU(el.DashRow, wide, high, wide / 2, h + 0.065 * fk, wide, DISC * fk)
	dash.Wide = wide
end

local function lightDisc(i, quiet)
	local d, color = el.Discs[i], ZonesConfig.List[i].Colors.Accent
	d.Picture.ImageColor3, d.Light.ImageColor3 = C.White, color:Lerp(C.White, 0.3)
	if quiet then
		return
	end
	UITheme.pop(d.Frame, 1.75, 0.4)
	grow(d.Light, UDim2.fromScale(1, 1), 1.8, 3.4, 0.45, 0.06) -- over the picture: under it nobody saw the light
	UITheme.pop(el.DashNumber, 1.16, 0.2)
end

function setDash(run)
	local on = run ~= nil and run.WarpTo ~= nil -- from the take-off on: no bar that goes again
	if on and not dashing then
		local n = ZonesConfig.ZoneAt(run.WarpTo)
		dash.Lit = ZonesConfig.ZoneAt(run.S)
		local size = math.min(DISC * fk, 0.86 * dash.Wide / n) -- a row of 2 and one of 15 fit
		for i, d in el.Discs do
			d.Frame.Visible = i <= n
			d.Frame.Size = UDim2.fromScale(size / dash.Wide, size / (DISC * fk))
			d.Frame.Position = UDim2.fromScale(0.5 + (i - (n + 1) / 2) * 1.16 * size / dash.Wide, 0.5)
			d.Picture.ImageColor3, d.Light.ImageTransparency = DISC_DARK, 1
			if i <= dash.Lit then
				lightDisc(i, true)
			end
		end
		dash.Going = false
	elseif dashing and not on then -- he is there: one last beat of it, then the bar, full
		UITheme.pop(el.DashNumber, 1.35, 0.35)
		UITheme.pop(el.StHolder, 0.2, 0.45)
		dash.Ends = os.clock() + LAST
	end
	dashing = on
	if on and not dashUp then
		dashUp = true
		UITheme.fadeGroup(el.Dash, true, 0)
		el.LuckHold.Visible, el.Arrival.Visible = false, false
	elseif dashUp and not on and os.clock() > dash.Ends then
		dashUp = false
		UITheme.fadeGroup(el.Dash, false, 0.12)
		el.LuckHold.Visible, el.Arrival.Visible = true, true
		luckSeen = 0
		showLuck(1.3)
	end
	if on then
		if run.Warp and not dash.Going then -- he shoots off
			dash.Going = true
			UITheme.pop(el.Dash, 0.5, 0.35)
		end
		local z = ZonesConfig.ZoneAt(run.S)
		for i = dash.Lit + 1, math.min(z, DISCS) do
			lightDisc(i)
		end
		dash.Lit = math.max(dash.Lit, z)
	end
	if on and math.floor(run.S) ~= dash.At then
		dash.At = math.floor(run.S)
		el.DashNumber.Text = RescueUI.Commas(dash.At) .. " m" -- every digit: it races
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
	local luck = UITheme.words(el.LuckText)
	local sum = luck.X * luck.Y + absArea(el.ArrivalHolder) + absArea(el.Track) + absArea(el.Marker) + absArea(el.Next) + absArea(el.Stamina)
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
	local run = State.Run
	updateAltitude(if run then run.S else 0)
	updateStamina(run or { Stamina = 1, StaminaMax = 1 })
	updateBest()
	shownZone = 0
	local zone = if run then tonumber(run.ZoneId) or 1 else 1
	setArrival(nil, zone)
	shownZone = zone
	el.NewHolder.Visible = false
	dashing, dashUp, luckSeen, luckStep, dash.At = false, false, 0, 0, -1
	el.Dash.Visible, el.LuckHold.Visible = false, true
	setDash(run)
	showLuck()
end

local function onFlightState(new)
	local wantChrome = new == "Hub"
	local wantFlight = FLIGHT[new] == true
	el.Early.Enabled = not wantChrome
	if hud and type(hud.SetMode) == "function" then
		hud.SetMode(MODE[new] or "Hub")
	end
	if wantFlight and not flightShown then
		flightShown = true -- (the luck is painted for a flight that shows)
		repaintFlight()
		flightShown = false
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
		if not wantFlight then
			UITheme.fadeGroup(el.Dash, false, 0)
			el.Pay.Group.Visible = false
		end
	end
end

local function layout(mt)
	lastMt = mt
	fk = flightScale(mt)
	layoutArrival(mt)
	layoutAltitude(mt)
	layoutStamina(mt)
	layoutLuck()
	layoutDash(mt)
	showLuck()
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
			setDash(run)
			if dashUp then -- the dash over the sections he knows: no name until he is there, and then the last one he raced through
				el.Arrival.Visible = false
				shownZone = if run.WarpTo then math.max(1, ZonesConfig.ZoneAt(run.S) - 1) else shownZone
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
	buildLuck(gui)
	buildDash(gui)
	for _, g in flightGroups do
		UITheme.fadeGroup(g, false)
	end
	UITheme.watchLayout(gui, layout)

	local S = State.Signals
	S.FlightStateChanged:Connect(onFlightState)
	S.ZoneEntered:Connect(onZoneEntered)
	S.ZoneEntered:Connect(function()
		task.defer(showLuck, 1.7) -- the section's own luck is in it: it leaps
	end)
	S.SettingsChanged:Connect(onSettings)
	S.ProfileChanged:Connect(function(keys)
		if type(keys) ~= "table" or table.find(keys, "BestDistance") then
			updateBest()
		end
	end)
	lp:GetAttributeChangedSignal("LuckShown"):Connect(function() -- a boost that ends or begins on the way
		showLuck()
	end)
	lp:GetAttributeChangedSignal("RunLuckX"):Connect(function()
		showLuck(1.3)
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

-- Day 21 (owner: "make sure players are being rewarded for hitting the golden rings"): "+$N" rises from the top of the stamina bar and fades; FlightClient calls it
-- with the money FlightServer paid for a pickup (the rings give luck since 2027-01-01). 2026-12-31 (owner: "too many things going on"): one line, where it stands.
function DynamicHUD.RingPay(amount)
	local p = el.Pay
	if not p or not flightShown or not el.StHolder.Visible then
		return
	end
	local g = p.Group
	p.Label.Text = "+$" .. UITheme.fmtShort(amount)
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
