--!nocheck
-- LaunchUI (S5, Wave 1; CONTRACTS 8): REF-174 launch power card + REF-175 vertical timing bar, driven by FlightClient.
--   Mount(playerGui)  SetPhase("Hidden"|"Aim"|"Timing")  SetPower(pct)  SetDestination(zoneId, distanceS)
--   SetMarker(t)  ShowResult(timing, signedOffset, streak)  Signals: PowerChanged(pct), LaunchPressed(), Cancelled()
-- Aim: power card (wing icon, LAUNCH POWER, value, MAX, X; sky-blue segmented track, white knob with a blue dot,
-- drag with mouse/touch, gamepad DPad / L1 / R1 while the card shows) + big lime LAUNCH button. Timing: tall 5-band capsule, white marker
-- pill, "+Power" readout, TAP TO LAUNCH! and a full-screen tap catcher (only in Timing, so it never overlaps the
-- card or LAUNCH). Hidden while a modal is open (LocalPlayer attribute UIModalOpen). Space / ButtonA belong to
-- FlightClient: this module never binds them. Day 17: during Aim a click or tap anywhere off the buttons and the
-- power card launches too (the same LaunchPressed as the LAUNCH button).
-- Wave 3 (GDD 6B): 2+ Perfects in a row show a gold "FLAWLESS?" sticker on the power card and "FLAWLESS? TAP!" on
-- the timing caption; Good and missed stops add the signed direction (TOO EARLY / TOO LATE) under GOOD! or MISS!.
--
-- Timing math shared with FlightClient / FlightServer (|offset| = seconds from the Green centre; the marker rises for
-- HALF_CYCLE s then falls, so marker t = 1 - |offset| / HALF_CYCLE):
--   Perfect |offset| <= 0.06 s  <=>  t >= 0.88 (Green)
--   Good    |offset| <= 0.16 s  <=>  0.68 <= t < 0.88 (Yellow 0.68-0.78, Lime 0.78-0.88)
--   Miss    otherwise           <=>  t < 0.68 (Orange 0.34-0.68, Red 0-0.34)
-- LaunchUI.BandAt(t) -> ("Red"|"Orange"|"Yellow"|"Lime"|"Green", bandIndex 1..5 bottom -> top, timing); FlightClient
-- sends that band NAME to the server. LaunchUI.TimingFor(offset) -> timing.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local ContextActionService = game:GetService("ContextActionService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local Signal = require(Shared:WaitForChild("Signal"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))

local LaunchUI = {}
LaunchUI.PowerChanged = Signal.new() -- (pct) the player moved the slider / MAX / DPad
LaunchUI.LaunchPressed = Signal.new() -- () LAUNCH during Aim, tap during Timing
LaunchUI.Cancelled = Signal.new() -- () X button

LaunchUI.MIN_POWER = 0.10
LaunchUI.HALF_CYCLE = 0.5
LaunchUI.PERFECT_OFFSET = 0.06
LaunchUI.GOOD_OFFSET = 0.16
LaunchUI.BandEdges = { 0, 0.34, 0.68, 0.78, 0.88, 1.0 } -- band i spans [BandEdges[i], BandEdges[i + 1])
LaunchUI.BandNames = { "Red", "Orange", "Yellow", "Lime", "Green" }
LaunchUI.BandTiming = { "Miss", "Miss", "Good", "Good", "Perfect" }

local TIMING_MULT = { Perfect = 1.15, Good = 1.0, Miss = 0.8 }
do
	local ok, LuckMath = pcall(function()
		return require(Shared:WaitForChild("LuckMath"))
	end)
	if ok and type(LuckMath) == "table" and type(LuckMath.TIMING_MULT) == "table" then
		TIMING_MULT = LuckMath.TIMING_MULT
	end
end

local function bandIndex(t)
	t = math.clamp(tonumber(t) or 0, 0, 1)
	for i = 5, 2, -1 do
		if t >= LaunchUI.BandEdges[i] then
			return i
		end
	end
	return 1
end
LaunchUI.BandIndex = bandIndex

function LaunchUI.BandAt(t)
	local i = bandIndex(t)
	return LaunchUI.BandNames[i], i, LaunchUI.BandTiming[i]
end

function LaunchUI.TimingFor(offset)
	local a = math.abs(tonumber(offset) or math.huge)
	if a <= LaunchUI.PERFECT_OFFSET then
		return "Perfect"
	elseif a <= LaunchUI.GOOD_OFFSET then
		return "Good"
	end
	return "Miss"
end

function LaunchUI.MarkerFor(offset)
	return 1 - math.min(1, math.abs(tonumber(offset) or 1) / LaunchUI.HALF_CYCLE)
end

local CENTER = Vector2.new(0.5, 0.5)
local C = UITheme.Colors

-- "+15%" / "+0%" / "-20%" readouts per band, from LuckMath.TIMING_MULT
local READOUT_TEXT, READOUT_COLOR = {}, {}
for i = 1, 5 do
	local p = math.floor(((TIMING_MULT[LaunchUI.BandTiming[i]] or 1) - 1) * 100 + 0.5)
	READOUT_TEXT[i] = (if p >= 0 then "+" else "") .. tostring(p) .. "%"
	READOUT_COLOR[i] = C.Timing[i]
end
local readouts = READOUT_TEXT -- Day 14: Flap Training swaps in its own set (SetReadouts)

local gui = nil
local touch = false
local phase = "Hidden"
local power = 1.0
local markerT = -1
local lastBand = 0
local dragging = nil
local resultToken = 0
local tapPulse = nil
local perfectStreak = 0 -- consecutive Perfect launches (from ShowResult); 2+ shows the FLAWLESS? prompt (GDD 6B)
-- Day 4 first launch: a player who has never flown gets LAUNCH, the timing bar and a tap hint; the power card (slider,
-- MAX, X, destination) waits for the second launch, when there is something to choose
local firstRun = false
local tapAim = nil -- the hint's place above LAUNCH (layout)
local el = {} -- built instances

-- card internals are laid out in card-height units (h = 1, w = ratio r) and stored as scale
local function cplace(gui_, r, x, y, w, h)
	gui_.Position = UDim2.fromScale(x / r, y)
	gui_.Size = UDim2.fromScale(w / r, h)
end

local function updateVisibility()
	if not gui then
		return
	end
	local lp = Players.LocalPlayer
	gui.Enabled = not (lp and lp:GetAttribute("UIModalOpen") == true)
	el.Card.Visible = phase == "Aim" and not firstRun
	el.Launch.Visible = phase == "Aim"
	el.StepOff.Visible = phase == "Aim"
	-- Day 3 Launchpad scene: the bar cycles beside the slider; Day 14: and it is Flap Training's meter
	el.Timing.Visible = phase == "Timing" or phase == "Aim" or phase == "Train"
	el.Tap.Visible = phase == "Timing" or (phase == "Aim" and firstRun)
	el.Tap.Position = if phase == "Aim" and firstRun and tapAim then tapAim else UDim2.fromScale(0.5, 0.86)
	if phase == "Aim" and firstRun then -- also after a rebuild (the touch mode flipped): the new label has the default text
		el.TapLabel.Text = "TAP LAUNCH TO FLY!"
	end
	el.Catcher.Visible = phase == "Timing" or phase == "Train"
end

local PAD_ACTION = "S5_LaunchPowerPad"
local PAD_KEYS = { Enum.KeyCode.DPadLeft, Enum.KeyCode.DPadRight, Enum.KeyCode.DPadDown, Enum.KeyCode.DPadUp, Enum.KeyCode.ButtonL1, Enum.KeyCode.ButtonR1 }
local PAD_DOWN = { [Enum.KeyCode.DPadLeft] = true, [Enum.KeyCode.DPadDown] = true, [Enum.KeyCode.ButtonL1] = true }
local function padAdjust(_, state, input)
	-- only while the power card is on screen (a modal disables the gui and keeps DPad for menu navigation)
	if state ~= Enum.UserInputState.Begin or phase ~= "Aim" or not (gui and gui.Enabled) then
		return Enum.ContextActionResult.Pass
	end
	local d = if PAD_DOWN[input.KeyCode] then -0.05 else 0.05
	local pct = math.clamp(math.floor((power + d) * 100 + 0.5) / 100, LaunchUI.MIN_POWER, 1)
	if pct ~= power then
		LaunchUI.SetPower(pct)
		LaunchUI.PowerChanged:Fire(pct)
	end
	return Enum.ContextActionResult.Sink
end

local function setFromX(x)
	local track = el.Track
	local a, s = track.AbsolutePosition.X, track.AbsoluteSize.X
	if s <= 0 then
		return
	end
	local frac = math.clamp((x - a) / s, 0, 1)
	local pct = math.floor((LaunchUI.MIN_POWER + (1 - LaunchUI.MIN_POWER) * frac) * 100 + 0.5) / 100
	if pct ~= power then
		LaunchUI.SetPower(pct)
		LaunchUI.PowerChanged:Fire(pct)
	end
end

-- card size in layout units (touch multiplies by M): wider on touch so MAX / X reach 46 px and the title still fits
local CARD = UITheme.POPUP

local builtTouch = nil -- input mode the elements were built for

local function build()
	touch = UserInputService.TouchEnabled
	builtTouch = touch
	local r = if touch then CARD.TouchW / CARD.TouchH else CARD.W / CARD.H -- card width / height
	el.Ratio = r

	-- full-screen tap catcher (Timing only; under everything else in this gui)
	local catcher = Instance.new("TextButton")
	catcher.Name = "TapCatcher"
	catcher.AnchorPoint = CENTER
	catcher.Position = UDim2.fromScale(0.5, 0.5)
	catcher.Size = UDim2.fromScale(1, 1)
	catcher.BackgroundTransparency = 1
	catcher.Text = ""
	catcher.AutoButtonColor = false
	catcher.Selectable = false
	catcher.ZIndex = 1
	catcher.Visible = false
	catcher.Parent = gui
	catcher.Activated:Connect(function()
		if phase == "Timing" or phase == "Train" then -- Train: TrainingClient takes the tap (FlightClient ignores it in the hub)
			LaunchUI.LaunchPressed:Fire()
		end
	end)
	el.Catcher = catcher

	-------------------------------------------------------------------------------------------------- power card
	local card = UITheme.cluster(gui, "PowerCard", Vector2.new(0, 1), "pinned bottom-left above the currencies (REF-174)", 5)
	el.Card = card
	-- Day 2 P8 (REF-185 chrome): glossy navy card with a thin glowing edge instead of the stud panel
	local body = UITheme.frame(card, { Name = "Body", ZIndex = 5 })
	body.BackgroundTransparency = 0.06
	UITheme.corner(body, 0.14)
	-- Day 13 (owner: the near-black popups looked dull): a purple body in the wing-card recipe with a lighter rim, and a
	-- saturated purple bar behind the top row (cyan and gold power text and the cyan fill read best on purple)
	local accent = UITheme.accent("HeaderPurple")
	UITheme.tint(body, accent, "Body", { Stroke = 0.012, Gloss = false, StarScale = 0.12 })
	WindowScene.Mount(body, "Wings", 0.14) -- the flight over the clouds it leads to
	WindowScene.Veil(body, UITheme.shade(accent, -0.45), 0.14, 90, { 0, 0.3, 1, 0.5 })
	UITheme.gloss(body, 0.08)
	el.CardBody = body

	-- top row, left to right: [wing icon] LAUNCH POWER  85%  [MAX] [X]  (card-height units; row >= 46 px on touch)
	local pad, row = 0.07, if touch then 0.305 else 0.24 -- 0.29 gave 43 px on a 780x360 phone
	local topY = pad + row / 2
	UITheme.header(body, "", "HeaderPurple", pad * 1.5 + row, 0.14) -- the bar ends above the track
	local iconS = row * 1.25
	local icon = UITheme.icon(body, "icon_wingpower", { Name = "Icon", ZIndex = 7 })
	cplace(icon, r, pad + iconS / 2, topY, iconS, iconS)
	local xl = pad + iconS + 0.03

	local xr = r - pad
	local xHolder = UITheme.frame(body, { Name = "CloseHolder", Transparency = 1, ZIndex = 8 })
	cplace(xHolder, r, xr - row / 2, topY, row, row)
	UITheme.closeX(xHolder, { Size = UDim2.fromScale(1, 1), ZIndex = 9, OnActivated = function()
		if phase == "Aim" then
			LaunchUI.Cancelled:Fire()
		end
	end })
	xr -= row + 0.04

	local maxW = row * 2
	local maxHolder = UITheme.frame(body, { Name = "MaxHolder", Transparency = 1, ZIndex = 8 })
	cplace(maxHolder, r, xr - maxW / 2, topY, maxW, row)
	UITheme.candyButton(maxHolder, { Name = "Max", Text = "MAX", Kind = "Gold", Size = UDim2.fromScale(1, 1), Corner = 0.3, Stroke = 0.08, TextStroke = 0.1, ZIndex = 9, OnActivated = function()
		if phase == "Aim" and power < 1 then
			LaunchUI.SetPower(1)
			LaunchUI.PowerChanged:Fire(1)
		end
	end })
	xr -= maxW + 0.04

	local span = xr - xl
	local titleW = span * 0.72
	local title = UITheme.label(body, { Name = "Title", Text = "LAUNCH POWER", XAlign = Enum.TextXAlignment.Left, ZIndex = 8, Stroke = 0.1 })
	cplace(title, r, xl + titleW / 2, topY, titleW, row * 0.56)
	local valueW = span - titleW - 0.02
	local value = UITheme.label(body, { Name = "Value", Text = "100%", Color = C.Cyan, XAlign = Enum.TextXAlignment.Left, ZIndex = 8, Stroke = 0.1 })
	cplace(value, r, xr - valueW / 2, topY, valueW, row * 0.7)
	el.Value = value

	-- segmented track + knob
	local trackY, trackH = pad + row + 0.17, 0.15
	local track = UITheme.frame(body, { Name = "Track", Color = UITheme.shade(accent, -0.72), ZIndex = 7 })
	cplace(track, r, r / 2, trackY, r - 2 * (pad + 0.12), trackH)
	UITheme.corner(track, 0.5)
	UITheme.stroke(track, 0.16, nil, Enum.ApplyStrokeMode.Border)
	el.Track = track
	local fill = UITheme.frame(track, { Name = "Fill", Anchor = Vector2.new(0, 0.5), AnchorReason = "fill grows from the track's left end", Position = UDim2.fromScale(0, 0.5), Size = UDim2.fromScale(1, 1), ZIndex = 8 })
	UITheme.gradient(fill, UITheme.Gradients.Cyan, 90)
	UITheme.corner(fill, 0.5)
	local hl = UITheme.frame(fill, { Name = "Highlight", Color = C.White, Transparency = 0.5, Size = UDim2.fromScale(0.98, 0.38), Position = UDim2.fromScale(0.5, 0.26), ZIndex = 9 })
	UITheme.corner(hl, 0.5)
	local hg = Instance.new("UIGradient")
	hg.Rotation = 90
	hg.Transparency = NumberSequence.new(0.1, 1)
	hg.Parent = hl
	el.Fill = fill
	for i = 1, 9 do
		UITheme.frame(track, { Name = "Tick" .. i, Color = C.Black, Transparency = 0.45, Size = UDim2.fromScale(0.007, 0.62), Position = UDim2.fromScale(i / 10, 0.5), ZIndex = 9 })
	end
	local knob = UITheme.frame(track, { Name = "Knob", Color = C.White, Size = UDim2.fromScale(0.3, 2.05), Position = UDim2.fromScale(1, 0.5), ZIndex = 11 })
	UITheme.aspect(knob, 1)
	UITheme.corner(knob, 0.5)
	UITheme.stroke(knob, 0.1, nil, Enum.ApplyStrokeMode.Border)
	el.KnobGlow = UITheme.glow(knob, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(2.3, 2.3), C.Cyan, 0.75, 10)
	local dot = UITheme.frame(knob, { Name = "Dot", Size = UDim2.fromScale(0.44, 0.44), ZIndex = 12 })
	UITheme.gradient(dot, UITheme.Gradients.Cyan, 90)
	UITheme.corner(dot, 0.5)
	el.Knob = knob

	local minL = UITheme.label(body, { Name = "Min", Text = "MIN", Color = C.White, XAlign = Enum.TextXAlignment.Left, ZIndex = 8, Stroke = 0.08 })
	cplace(minL, r, pad + 0.12 + 0.2, trackY + 0.165, 0.4, 0.09)
	local maxL = UITheme.label(body, { Name = "MaxText", Text = "MAX", Color = C.White, XAlign = Enum.TextXAlignment.Right, ZIndex = 8, Stroke = 0.08 })
	cplace(maxL, r, r - pad - 0.12 - 0.2, trackY + 0.165, 0.4, 0.09)

	-- drag area: covers the track row only (starts below the MAX / X row, so the buttons never overlap it)
	local hitTop = pad + row + 0.02
	local hitH = trackY + 0.17 - hitTop
	local hit = Instance.new("TextButton")
	hit.Name = "SliderHit"
	hit.AnchorPoint = CENTER
	hit.BackgroundTransparency = 1
	hit.Text = ""
	hit.AutoButtonColor = false
	hit.ZIndex = 13
	hit.Parent = body
	cplace(hit, r, r / 2, hitTop + hitH / 2, r - 2 * pad, hitH)
	hit.InputBegan:Connect(function(input)
		if phase ~= "Aim" then
			return
		end
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			dragging = input
			setFromX(input.Position.X)
		end
	end)

	local dest = UITheme.label(body, { Name = "Destination", Text = "Lands in: BREEZE VALLEY", XAlign = Enum.TextXAlignment.Left, ZIndex = 8, Stroke = 0.09 })
	dest.RichText = true
	cplace(dest, r, r / 2, 1 - pad - 0.075, r - 2 * pad, 0.14)
	el.Dest = dest
	-- "FLAWLESS?" gold sticker on the destination row (2+ Perfects in a row); the destination text gives it room
	local fw = 0.95
	local flawless = UITheme.frame(body, { Name = "FlawlessHolder", Transparency = 1, ZIndex = 9, Visible = false })
	cplace(flawless, r, r - pad - fw / 2, 1 - pad - 0.075, fw, 0.19)
	flawless.Rotation = -5
	el.Flawless = flawless
	el.FlawlessPill = UITheme.pill(flawless, { Name = "Flawless", Kind = "Gold", Text = "FLAWLESS?", Size = UDim2.fromScale(1, 1), Corner = 0.5, Stroke = 0.1, ZIndex = 10, LabelSize = UDim2.fromScale(0.84, 0.72) })
	el.DestFull, el.DestShort = { r / 2, r - 2 * pad }, { pad + (r - 2 * pad - fw - 0.04) / 2, r - 2 * pad - fw - 0.04 }

	-------------------------------------------------------------------------------------------------- LAUNCH button
	local launch = UITheme.cluster(gui, "LaunchHolder", Vector2.new(0.5, 1), "pinned to the bottom centre, clear of thumbstick and jump", 5)
	el.Launch = launch
	local inner = UITheme.frame(launch, { Name = "Inner", Transparency = 1, ZIndex = 5 })
	el.LaunchInner = inner
	local launchBtn = UITheme.candyButton(inner, { Name = "Launch", Text = "LAUNCH!", Kind = "Lime", Size = UDim2.fromScale(1, 1), Corner = 0.3, Stroke = 0.07, TextStroke = 0.11, ZIndex = 6, OnActivated = function()
		if phase == "Aim" then
			LaunchUI.LaunchPressed:Fire()
		end
	end })
	UITheme.shine(launchBtn, { Every = 2.2 }) -- Day 5: the one button that starts a run catches a highlight now and then

	-- Day 3 Launchpad scene: labelled Step Off (X / ButtonB) right of LAUNCH, clear of the thumbstick and jump zones
	local stepOff = UITheme.cluster(gui, "StepOffHolder", Vector2.new(0, 1), "pinned right of the LAUNCH button", 5)
	el.StepOff = stepOff
	UITheme.candyButton(stepOff, { Name = "StepOff", Text = if touch then "STEP OFF" else "STEP OFF (X)", Kind = "Red", Size = UDim2.fromScale(1, 1), Corner = 0.3, Stroke = 0.08, TextStroke = 0.1, ZIndex = 6, OnActivated = function()
		if phase == "Aim" then
			LaunchUI.Cancelled:Fire()
		end
	end })

	-------------------------------------------------------------------------------------------------- timing bar
	local timing = UITheme.cluster(gui, "Timing", nil, nil, 4)
	el.Timing = timing
	local bar = Instance.new("CanvasGroup") -- clips the bands to the capsule's rounded ends
	bar.Name = "Bar"
	bar.AnchorPoint = CENTER
	bar.BackgroundColor3 = C.White
	bar.BorderSizePixel = 0
	bar.ZIndex = 4
	bar.Parent = timing
	UITheme.corner(bar, 0.5)
	el.Bar = bar
	local e = LaunchUI.BandEdges
	for i = 1, 5 do
		local lo, hi = e[i], e[i + 1]
		local band = UITheme.frame(bar, { Name = LaunchUI.BandNames[i], Size = UDim2.fromScale(1, hi - lo), Position = UDim2.fromScale(0.5, 1 - (lo + hi) / 2), ZIndex = 4 })
		local c = C.Timing[i]
		UITheme.gradient(band, { UITheme.shade(c, 0.22), UITheme.shade(c, -0.08) }, 90)
	end
	-- soft vertical sheen down the left side of the capsule (REF-175)
	local sheen = UITheme.frame(bar, { Name = "Sheen", Color = C.White, Transparency = 0.72, Size = UDim2.fromScale(0.3, 0.97), Position = UDim2.fromScale(0.3, 0.5), ZIndex = 7 })
	UITheme.corner(sheen, 0.5)
	local sg = Instance.new("UIGradient")
	sg.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1) })
	sg.Parent = sheen
	local marker = UITheme.frame(timing, { Name = "Marker", Color = C.White, ZIndex = 9 })
	el.MarkerGlow = UITheme.glow(marker, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1.4, 4), C.White, 0.7, 8)
	-- slow breathing glow on the knob and the marker (static under Reduced Motion)
	if not (UITheme.Motion and UITheme.Motion.reduced) then
		for _, g in { el.KnobGlow, el.MarkerGlow } do
			if g then
				TweenService:Create(g, TweenInfo.new(0.9, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { ImageTransparency = 0.7 }):Play()
			end
		end
	end
	UITheme.corner(marker, 0.5)
	UITheme.stroke(marker, 0.12, nil, Enum.ApplyStrokeMode.Border)
	el.Marker = marker
	local readout = UITheme.label(timing, { Name = "Readout", Text = READOUT_TEXT[1], Color = READOUT_COLOR[1], XAlign = Enum.TextXAlignment.Left, ZIndex = 10, Stroke = 0.11 })
	el.Readout = readout

	local tap = UITheme.cluster(gui, "Tap", nil, nil, 6)
	el.Tap = tap
	el.TapLabel = UITheme.label(tap, { Name = "Text", Text = "TAP TO LAUNCH!", Size = UDim2.fromScale(1, 1), ZIndex = 6, Stroke = 0.11 })

	-------------------------------------------------------------------------------------------------- result pop
	local result = UITheme.cluster(gui, "Result", nil, nil, 12)
	result.Visible = false
	el.Result = result
	el.ResultText = UITheme.label(result, { Name = "Text", Text = "", Size = UDim2.fromScale(1, 0.68), Position = UDim2.fromScale(0.5, 0.34), ZIndex = 12, Stroke = 0.12 })
	el.Streak = UITheme.label(result, { Name = "Streak", Text = "", Color = C.Gold, Size = UDim2.fromScale(0.7, 0.3), Position = UDim2.fromScale(0.5, 0.85), ZIndex = 12, Stroke = 0.12 })
end

-- timing cluster internals in layout units (u = gui height): bar 0.5 u tall
local TIM = { W = 0.46, H = 0.62, BarW = 0.085, BarH = 0.5, BarTop = 0.04 }
local timingScale = 1

local function placeMarker()
	local s = timingScale
	local tw, th = TIM.W * s, TIM.H
	local barW = TIM.BarW * s
	local y = TIM.BarTop + (1 - math.max(markerT, 0)) * TIM.BarH
	el.Marker.Position = UDim2.fromScale(0.5, y / th)
	el.Readout.Position = UDim2.fromScale((tw / 2 + barW * 0.78 + 0.085 * s) / tw, y / th)
end

local function layout(mt)
	if mt.Touch ~= builtTouch then -- Studio device emulation flips TouchEnabled after Mount: rebuild for the new mode
		local destText = el.Dest and el.Dest.Text
		gui:ClearAllChildren()
		build()
		if destText then
			el.Dest.Text = destText
		end
		LaunchUI.SetPower(power)
		updateVisibility()
	end
	touch = mt.Touch
	local k = if mt.Touch then mt.M else 1
	-- power card (the card's width / height ratio is fixed at build time; only the size changes here)
	local cw = (if touch then CARD.TouchW else CARD.W) * k
	local ch = cw / el.Ratio
	local maxW = 0.62 * mt.W / mt.H
	if cw > maxW then
		ch *= maxW / cw
		cw = maxW
	end
	local card = el.Card
	card.Size = UDim2.fromScale(cw, ch)
	if mt.Touch then
		card.AnchorPoint = Vector2.new(0, 0)
		card.Position = UDim2.fromScale(UITheme.ux(mt, 0.014), 0.03)
	else
		card.AnchorPoint = Vector2.new(0, 1)
		card.Position = UDim2.fromScale(UITheme.ux(mt, 0.016), 0.83)
	end
	-- LAUNCH button (bottom centre; on touch nudged right of the thumbstick zone, left of the jump button)
	local lw, lh = (if mt.Touch then 0.28 else 0.32) * k, (if mt.Touch then 0.095 else 0.1) * k
	el.Launch.Size = UDim2.fromScale(math.min(lw, 0.5 * mt.W / mt.H), lh)
	el.Launch.Position = UDim2.fromScale(if mt.Touch then 0.6 else 0.5, 0.975)
	local sw, sh = lh * 1.9, lh * (if mt.Touch then 0.8 else 0.62) -- touch: keep the tap target >= 44 px on phones
	local launchRight = (if mt.Touch then 0.6 else 0.5) + math.min(lw, 0.5 * mt.W / mt.H) * mt.H / mt.W / 2
	el.StepOff.Size = UDim2.fromScale(sw, sh)
	el.StepOff.Position = UDim2.fromScale(launchRight + 0.012, 0.975)
	-- timing bar
	local s = if mt.Touch then mt.Soft else 1
	timingScale = s
	local tw, th = TIM.W * s, TIM.H
	el.Timing.Size = UDim2.fromScale(tw, th)
	-- touch: the power card sits top-left; on 16:9 phones its right edge reached past the bar and hid the green band
	local tx = if mt.Touch then math.max(0.6, UITheme.ux(mt, 0.014 + cw + TIM.BarW * s / 2 + 0.03)) else 0.6
	-- touch: LAUNCH and the first-run hint above it sit under the bar; lift the bar so its foot and the marker's readout
	-- stay clear of the hint (on a 20:9 phone the hint covered the "-20%" readout)
	local tapY = 0.975 - lh - 0.012 - 0.05 * s
	local ty = 0.44
	if mt.Touch then
		ty = math.clamp(tapY - 0.05 * s - 0.04 * s - (TIM.BarTop + TIM.BarH - TIM.H / 2), 0.34, 0.44)
	end
	if phase == "Train" then -- Day 14: the training meter sits right of centre, clear of the counter and the LEAVE button
		-- Day 16: right of the pinwheel in Snipe's shoulder shot (its wheel ends at 0.61 of the width) and of the upgrade card
		tx, ty = if mt.Touch then math.max(0.76, 0.5 + 0.45 * mt.H / mt.W + 0.045) else 0.72, if mt.Touch then 0.44 else 0.47
	end
	el.Timing.Position = UDim2.fromScale(tx, ty)
	local barW = TIM.BarW * s
	local barY = TIM.BarTop + TIM.BarH / 2
	UITheme.placeU(el.Bar, tw, th, tw / 2, barY, barW, TIM.BarH)
	el.Marker.Size = UDim2.fromScale(barW * 1.5 / tw, 0.034 * s / th)
	el.Readout.Size = UDim2.fromScale(0.16 * s / tw, 0.07 * s / th)
	placeMarker()
	el.Tap.Size = UDim2.fromScale(math.min(0.75 * s, 0.9 * mt.W / mt.H), 0.1 * s)
	tapAim = UDim2.fromScale(if mt.Touch then 0.6 else 0.5, tapY)
	el.Tap.Position = if phase == "Aim" and firstRun then tapAim else UDim2.fromScale(0.5, 0.86)
	el.Result.Size = UDim2.fromScale(0.55 * s, 0.13 * s)
	-- 0.27: at 0.1 the result sat on the flight section pill (DynamicHUD Arrival, top centre), which pops at the same launch;
	-- 0.2 still touched it on phones, where the pop is drawn larger
	el.Result.Position = UDim2.fromScale(0.6, 0.27)
	if phase == "Train" then -- under the training counter, off the bar's green band (it would hide the target every beat)
		el.Result.Size = UDim2.fromScale(0.5 * s, 0.11 * s)
		el.Result.Position = UDim2.fromScale(0.5, if mt.Touch then 0.31 else 0.215)
	end
end

function LaunchUI.Mount(playerGui)
	if gui and gui.Parent then
		return gui
	end
	gui = UITheme.screenGui(playerGui, "LaunchUI", 20)
	gui:ClearAllChildren()
	build()
	UITheme.watchLayout(gui, layout)
	LaunchUI.SetPower(power)
	LaunchUI.SetMarker(0)
	local lp = Players.LocalPlayer
	if lp then
		lp:GetAttributeChangedSignal("UIModalOpen"):Connect(updateVisibility)
	end
	UserInputService.InputChanged:Connect(function(input)
		if not dragging then
			return
		end
		if input == dragging or (input.UserInputType == Enum.UserInputType.MouseMovement and dragging.UserInputType == Enum.UserInputType.MouseButton1) then
			setFromX(input.Position.X)
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if dragging and (input == dragging or (input.UserInputType == Enum.UserInputType.MouseButton1 and dragging.UserInputType == Enum.UserInputType.MouseButton1)) then
			dragging = nil
		end
	end)
	-- Day 17 (owner: "if you click space, or leftclick it works aswell without hovering the button"): during Aim a
	-- click or tap anywhere fires LaunchPressed. Buttons (LAUNCH, STEP OFF, other guis) mark the input processed and
	-- keep it, so nothing fires twice; the power card's area (slider, MAX, X) never launches. FlightClient debounces.
	UserInputService.InputBegan:Connect(function(input, processed)
		local t = input.UserInputType
		if processed or phase ~= "Aim" or not gui.Enabled or (t ~= Enum.UserInputType.MouseButton1 and t ~= Enum.UserInputType.Touch) then
			return
		end
		local c = el.Card -- read here: a touch-mode rebuild replaces it
		if c and c.Visible then
			local a, s, p = c.AbsolutePosition, c.AbsoluteSize, input.Position
			if p.X >= a.X and p.X <= a.X + s.X and p.Y >= a.Y and p.Y <= a.Y + s.Y then
				return
			end
		end
		LaunchUI.LaunchPressed:Fire()
	end)
	updateVisibility()
	return gui
end

function LaunchUI.SetPhase(p)
	if p ~= "Aim" and p ~= "Timing" and p ~= "Train" then
		p = "Hidden"
	end
	local prev = phase
	phase = p
	dragging = nil
	if prev == "Train" and p ~= "Train" then
		perfectStreak = 0 -- training never lights the launch card's FLAWLESS? sticker
	end
	if not gui then
		return
	end
	if (p == "Train") ~= (prev == "Train") then
		layout(UITheme.metrics(gui)) -- the bar and the result pop move for training
	end
	if p == "Aim" then
		ContextActionService:BindActionAtPriority(PAD_ACTION, padAdjust, false, Enum.ContextActionPriority.High.Value, table.unpack(PAD_KEYS))
	else
		ContextActionService:UnbindAction(PAD_ACTION)
	end
	if tapPulse then
		tapPulse:Cancel()
		tapPulse = nil
		el.TapLabel.Size = UDim2.fromScale(1, 1)
	end
	updateVisibility()
	-- FLAWLESS? prompt: sticker on the power card, and the timing caption asks for one more
	local flawless = perfectStreak >= 2
	if el.Flawless and el.Flawless.Visible ~= (flawless and p == "Aim") then
		el.Flawless.Visible = flawless and p == "Aim"
		local d = if el.Flawless.Visible then el.DestShort else el.DestFull
		el.Dest.Position = UDim2.fromScale(d[1] / el.Ratio, el.Dest.Position.Y.Scale)
		el.Dest.Size = UDim2.fromScale(d[2] / el.Ratio, el.Dest.Size.Y.Scale)
		if el.Flawless.Visible then
			UITheme.pop(el.FlawlessPill, 0.6, 0.3)
		end
	end
	el.TapLabel.Text = if p == "Aim" and firstRun then "TAP LAUNCH TO FLY!" elseif flawless then "FLAWLESS? TAP!" else "TAP TO LAUNCH!"
	if p == "Aim" and prev ~= "Aim" then
		UITheme.pop(el.CardBody, 0.85, 0.25)
		UITheme.pop(el.LaunchInner, 0.7, 0.3)
		if firstRun and UITheme.pulse then -- the hint breathes until the first tap
			task.delay(0.3, function()
				if phase == "Aim" and firstRun and not tapPulse then
					tapPulse = UITheme.pulse(el.TapLabel, { period = 0.7, scale = 1.06 })
				end
			end)
		end
	elseif p == "Timing" then
		LaunchUI.SetMarker(0)
		UITheme.pop(el.TapLabel, 0.7, 0.25)
		if UITheme.pulse then
			task.delay(0.3, function()
				if phase == "Timing" and not tapPulse then
					tapPulse = UITheme.pulse(el.TapLabel, { period = 0.55, scale = 1.05 })
				end
			end)
		end
	end
end

-- FlightClient, before SetPhase("Aim"): true while the player has never flown
function LaunchUI.SetFirstRun(on)
	firstRun = on == true
	if gui then
		updateVisibility()
	end
end

function LaunchUI.SetPower(pct)
	pct = math.clamp(tonumber(pct) or 1, LaunchUI.MIN_POWER, 1)
	if pct ~= pct then
		pct = 1
	end
	power = pct
	if not gui then
		return
	end
	local frac = (pct - LaunchUI.MIN_POWER) / (1 - LaunchUI.MIN_POWER)
	el.Knob.Position = UDim2.fromScale(frac, 0.5)
	el.Fill.Size = UDim2.fromScale(math.max(frac, 0.04), 1)
	el.Value.Text = string.format("%d%%", math.floor(pct * 100 + 0.5))
	el.Value.TextColor3 = if pct >= 0.995 then C.Gold else C.Cyan
end

function LaunchUI.SetDestination(zoneId, distanceS)
	if not gui then
		return
	end
	local z = ZonesConfig.Get(tonumber(zoneId) or 0) or ZonesConfig.Get(ZonesConfig.ZoneAt(tonumber(distanceS) or 0))
	if not z then
		return
	end
	local c = z.Colors.Accent
	local hexc = string.format("#%02X%02X%02X", math.floor(c.R * 255 + 0.5), math.floor(c.G * 255 + 0.5), math.floor(c.B * 255 + 0.5))
	el.Dest.Text = string.format('Lands in: <font color="%s">%s</font>', hexc, z.ShortName)
end

-- t: 0 = bottom .. 1 = top (called every frame by FlightClient: cheap, text only changes with the band)
function LaunchUI.SetMarker(t)
	t = math.clamp(tonumber(t) or 0, 0, 1)
	if math.abs(t - markerT) < 0.0015 then
		return
	end
	markerT = t
	if not gui then
		return
	end
	placeMarker()
	local band = bandIndex(t)
	if band ~= lastBand then
		lastBand = band
		el.Readout.Text = readouts[band]
		el.Readout.TextColor3 = READOUT_COLOR[band]
	end
end

-- "PERFECT!" (+ "xN STREAK!" from 2 in a row) | "GOOD!" + "TOO EARLY" / "TOO LATE" | "MISS!" + "TOO EARLY" / "TOO LATE".
-- signedOffset < 0 = stopped before the Green centre (GDD 6B signed feedback)
function LaunchUI.ShowResult(timing, signedOffset, streak)
	local n = tonumber(streak) or 0
	perfectStreak = if timing == "Perfect" then n else 0
	if not gui then
		return
	end
	local off = tonumber(signedOffset) or 0
	local text, color
	local sub, subColor = "", C.Gold
	if timing == "Perfect" then
		text, color = "PERFECT!", C.Timing[5]
		sub = if n >= 2 then string.format("x%d STREAK!", n) else ""
	elseif timing == "Good" then
		text, color = "GOOD!", C.Timing[4]
		sub, subColor = if off < 0 then "TOO EARLY" elseif off > 0 then "TOO LATE" else "", C.White
	else
		text, color = "MISS!", C.Timing[1]
		sub, subColor = if off < 0 then "TOO EARLY" else "TOO LATE", C.White
	end
	if phase == "Train" then -- Day 15: training says it in the pop at the pinwheel and the meter's own readout (Snipe)
		el.Result.Visible = false
		return
	end
	el.ResultText.Text = text
	el.ResultText.TextColor3 = color
	el.Streak.Text = sub
	el.Streak.TextColor3 = subColor
	el.Result.Visible = true
	UITheme.pop(el.ResultText, 0.5, 0.3)
	resultToken += 1
	local tok = resultToken
	task.delay(0.8, function() -- gone before Cine/TakeoffFilm is at his face
		if resultToken == tok and el.Result then
			el.Result.Visible = false
		end
	end)
end

-- Day 14: five texts beside the marker, bottom band to top band (nil = the launch's "+15%" set)
function LaunchUI.SetReadouts(texts)
	readouts = if type(texts) == "table" and #texts == 5 then texts else READOUT_TEXT
	lastBand = 0 -- the next SetMarker rewrites the text
end

function LaunchUI.GetPower()
	return power
end

function LaunchUI.GetPhase()
	return phase
end

return LaunchUI
