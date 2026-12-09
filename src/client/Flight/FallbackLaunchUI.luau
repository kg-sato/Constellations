--!strict
-- FallbackLaunchUI (S2 helper): minimal stand-in for S5's client/UI/LaunchUI with the same API (CONTRACTS 8). Used by
-- FlightClient only when LaunchUI is missing, so flight still works. Scale-only, FredokaOne, black strokes.
-- Band edges (t = marker height 0..1; the marker moves linearly, 0.5 s up then 0.5 s down):
--   Red [0, 0.34)  Orange [0.34, 0.68)  Yellow [0.68, 0.78)  Lime [0.78, 0.88)  Green [0.88, 1]
--   Green = within 0.06 s of the top (Perfect), Yellow/Lime = within 0.16 s (Good), Orange/Red = Miss.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared", 10) :: Instance
local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local Signal = require(Shared:WaitForChild("Signal", 10) :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig", 10) :: ModuleScript) :: any

local UI = {}
UI.PowerChanged = Signal.new()
UI.LaunchPressed = Signal.new()
UI.Cancelled = Signal.new()

local EDGES = { 0.34, 0.68, 0.78, 0.88 }
local BANDS = { "Red", "Orange", "Yellow", "Lime", "Green" }
local COLORS: { [string]: Color3 } = {
	Red = Color3.fromRGB(255, 72, 72),
	Orange = Color3.fromRGB(255, 150, 40),
	Yellow = Color3.fromRGB(255, 226, 50),
	Lime = Color3.fromRGB(170, 240, 60),
	Green = Color3.fromRGB(60, 220, 90),
}
local FONT = Enum.Font.FredokaOne

local gui: ScreenGui? = nil
local card: Frame? = nil
local bar: Frame? = nil
local marker: Frame? = nil
local powerLabel: TextLabel? = nil
local destLabel: TextLabel? = nil
local launchBtn: TextButton? = nil
local resultLabel: TextLabel? = nil
local power = 0.6
local resultToken = 0

function UI.BandAt(t: number): string
	for i, e in EDGES do
		if t < e then
			return BANDS[i]
		end
	end
	return "Green"
end

local function stroke(parent: Instance, thickness: number)
	local s = Instance.new("UIStroke")
	s.Color = Color3.new(0, 0, 0)
	s.Thickness = thickness
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.Parent = parent
end

local function corner(parent: Instance, scale: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(scale, 0)
	c.Parent = parent
end

local function frame(parent: Instance, x: number, y: number, w: number, h: number, color: Color3): Frame
	local f = Instance.new("Frame")
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(x, y)
	f.Size = UDim2.fromScale(w, h)
	f.BackgroundColor3 = color
	f.BorderSizePixel = 0
	f.Parent = parent
	return f
end

local function label(parent: Instance, text: string, x: number, y: number, w: number, h: number): TextLabel
	local l = Instance.new("TextLabel")
	l.AnchorPoint = Vector2.new(0.5, 0.5)
	l.Position = UDim2.fromScale(x, y)
	l.Size = UDim2.fromScale(w, h)
	l.BackgroundTransparency = 1
	l.Font = FONT
	l.Text = text
	l.TextScaled = true
	l.TextColor3 = Color3.new(1, 1, 1)
	local c = Instance.new("UITextSizeConstraint")
	c.MinTextSize = 12
	c.Parent = l
	stroke(l, 2)
	l.Parent = parent
	return l
end

local function button(parent: Instance, text: string, color: Color3, x: number, y: number, w: number, h: number, onActivated: () -> ()): TextButton
	local b = Instance.new("TextButton")
	b.AnchorPoint = Vector2.new(0.5, 0.5)
	b.Position = UDim2.fromScale(x, y)
	b.Size = UDim2.fromScale(w, h)
	b.BackgroundColor3 = color
	b.Font = FONT
	b.Text = text
	b.TextScaled = true
	b.TextColor3 = Color3.new(1, 1, 1)
	b.AutoButtonColor = true
	corner(b, 0.3)
	local s = Instance.new("UIStroke")
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Thickness = 3
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.Parent = b
	stroke(b, 2)
	b.Activated:Connect(onActivated)
	b.Parent = parent
	return b
end

local function setPowerText()
	if powerLabel then
		powerLabel.Text = string.format("LAUNCH POWER %d%%", math.floor(power * 100 + 0.5))
	end
end

local function nudge(delta: number)
	power = math.clamp(math.floor((power + delta) * 10 + 0.5) / 10, 0.1, 1)
	setPowerText()
	UI.PowerChanged:Fire(power)
end

function UI.Mount(playerGui: Instance)
	if gui then
		return
	end
	local g = Instance.new("ScreenGui")
	g.Name = "LaunchUIFallback"
	g.ResetOnSpawn = false
	g.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	g.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets
	g.DisplayOrder = 5

	local c = frame(g, 0.2, 0.42, 0.3, 0.22, Color3.fromRGB(40, 150, 255))
	corner(c, 0.12)
	stroke(c, 3)
	powerLabel = label(c, "", 0.5, 0.2, 0.86, 0.28)
	button(c, "-", Color3.fromRGB(255, 120, 60), 0.15, 0.56, 0.2, 0.3, function()
		nudge(-0.1)
	end)
	button(c, "+", Color3.fromRGB(90, 200, 60), 0.85, 0.56, 0.2, 0.3, function()
		nudge(0.1)
	end)
	button(c, "X", Color3.fromRGB(235, 60, 60), 0.95, 0.06, 0.12, 0.22, function()
		UI.Cancelled:Fire()
	end)
	destLabel = label(c, "", 0.5, 0.86, 0.9, 0.2)
	card = c

	launchBtn = button(g, "LAUNCH!", COLORS.Lime, 0.82, 0.55, 0.16, 0.13, function()
		UI.LaunchPressed:Fire()
	end)

	local b = frame(g, 0.62, 0.45, 0.045, 0.5, Color3.fromRGB(30, 30, 40))
	corner(b, 0.5)
	stroke(b, 4)
	local lower = 0
	for i, name in BANDS do
		local upper = EDGES[i] or 1
		local band = frame(b, 0.5, 1 - (lower + upper) / 2, 0.8, upper - lower, COLORS[name])
		band.Name = name
		lower = upper
	end
	local m = frame(b, 0.5, 1, 1.6, 0.04, Color3.new(1, 1, 1))
	m.Name = "Marker"
	m.ZIndex = 3
	corner(m, 0.5)
	stroke(m, 2)
	marker = m
	label(b, "TAP TO LAUNCH!", 0.5, -0.08, 5, 0.08)
	bar = b

	local r = label(g, "", 0.5, 0.28, 0.5, 0.1)
	r.Visible = false
	resultLabel = r

	setPowerText()
	g.Parent = playerGui
	gui = g
	UI.SetPhase("Hidden")
end

function UI.SetPhase(phase: string)
	if card then
		card.Visible = phase == "Aim"
	end
	if bar then
		bar.Visible = phase == "Timing"
	end
	if launchBtn then
		launchBtn.Visible = phase == "Aim" or phase == "Timing"
		launchBtn.Text = if phase == "Timing" then "TAP!" else "LAUNCH!"
	end
end

function UI.SetPower(pct: number)
	power = math.clamp(pct, 0.1, 1)
	setPowerText()
end

function UI.SetDestination(zoneId: number, _distanceS: number)
	local zone = ZonesConfig.Get(zoneId)
	if destLabel and zone then
		destLabel.Text = "Lands in: " .. zone.ShortName
		destLabel.TextColor3 = zone.Colors.Accent
	end
end

function UI.SetMarker(t: number)
	if marker then
		marker.Position = UDim2.fromScale(0.5, 1 - math.clamp(t, 0, 1))
	end
end

function UI.ShowResult(timing: string, signedOffset: number, streak: number)
	local r = resultLabel
	if not r then
		return
	end
	resultToken += 1
	local token = resultToken
	if timing == "Perfect" then
		r.Text = if streak > 1 then string.format("PERFECT! x%d", streak) else "PERFECT!"
		r.TextColor3 = COLORS.Green
	else
		local side = if signedOffset < 0 then "TOO EARLY" else "TOO LATE"
		r.Text = (if timing == "Good" then "GOOD! " else "MISS! ") .. side
		r.TextColor3 = if timing == "Good" then COLORS.Yellow else COLORS.Red
	end
	r.Visible = true
	task.delay(1, function()
		if resultToken == token then
			r.Visible = false
		end
	end)
end

return UI
