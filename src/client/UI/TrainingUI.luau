--!nonstrict
-- TrainingUI (Day 14): the Flap Training minigame's screen, Snipe for Baddies' training layout. Top centre: the Wing
-- Power counter and one line of streak / lift / next ring. Left: the Training level and its UPGRADE button. Bottom: a
-- pink LEAVE button and the NEXT bar (the next whole percent of flight time, then of luck, that Wing Power buys). The
-- meter is LaunchUI's timing bar in phase "Train"; TrainingClient drives everything here.
--   Mount(playerGui, { Leave = fn, Upgrade = fn })  Show(on)  SetPower(n)  SetLine(text)  SetUpgrade(levelText, buttonText, kind, disabled)
--   Gain(n, grade, ring)  Hint(text?)  SetNext(label, have, need, before)

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local TrainingUI = {}

local C = UITheme.Colors
local gui = nil
local el = {}
local shownPower = nil

local function fmt(n)
	n = math.floor(tonumber(n) or 0)
	if n >= 1e9 then
		return UITheme.fmtShort(n)
	end
	local s = tostring(n)
	repeat
		local k
		s, k = string.gsub(s, "^(-?%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return s
end
TrainingUI.fmt = fmt

local function layout()
	if not gui then
		return
	end
	local mt = UITheme.metrics(gui)
	local s = if mt.Touch then mt.Soft else 1
	local k = if mt.Touch then mt.M else 1
	local maxW = 0.92 * mt.W / mt.H -- widest a cluster may be, in height units
	-- counter: top centre; on touch at the buttons' scale (at Soft the streak line fell under 12 px on a 20:9 phone)
	local cs = if mt.Touch then math.min(k, 1.35) else 1 -- 1.35: a 20:9 phone has 280 px of height for all of it
	el.Counter.Size = UDim2.fromScale(math.min(0.9 * cs, maxW), 0.15 * cs)
	el.Counter.Position = UDim2.fromScale(0.5, 0.02)
	-- upgrade block: left edge, middle
	local uw, uh = math.min(0.4 * k, 0.45 * maxW), 0.135 * k
	el.Upgrade.Size = UDim2.fromScale(uw, uh)
	el.Upgrade.Position = UDim2.fromScale(UITheme.ux(mt, if mt.Touch then 0.012 else 0.016), if mt.Touch then 0.4 else 0.47)
	-- LEAVE: bottom centre over the NEXT bar
	local lw, lh = 0.3 * k, 0.08 * k
	el.Leave.Size = UDim2.fromScale(lw, lh)
	local nh = 0.055 * s
	el.Next.Size = UDim2.fromScale(math.min(0.95 * s, maxW), nh)
	el.Next.Position = UDim2.fromScale(0.5, 0.985)
	el.Leave.Position = UDim2.fromScale(0.5, 0.985 - nh - 0.02)
	el.Hint.Size = UDim2.fromScale(math.min(0.9 * s, maxW), 0.055 * s)
	el.Hint.Position = UDim2.fromScale(0.5, 0.985 - nh - 0.02 - lh - 0.02)
	el.FloatSize = UDim2.fromScale(0.22 * s, 0.07 * s)
end

function TrainingUI.Mount(playerGui, cb)
	cb = cb or {}
	if gui and gui.Parent then
		return gui
	end
	gui = UITheme.screenGui(playerGui, "TrainingUI", 21) -- over LaunchUI (20): its buttons win over the tap catcher
	gui:ClearAllChildren()
	gui.Enabled = false

	-- counter: wing icon + the number in cyan, one line of streak / lift / ring under it
	local counter = UITheme.cluster(gui, "Counter", Vector2.new(0.5, 0), "pinned under the top edge (training counter)", 5)
	el.Counter = counter
	-- the pop scales this inner frame: UITheme.pop keeps a gui's first size, and the cluster's size changes with layout
	local inner = UITheme.frame(counter, { Name = "Inner", Transparency = 1, ZIndex = 5 })
	el.CounterInner = inner
	local _, _, num = UITheme.iconLabel(inner, "icon_wingpower", { Name = "Power", Ratio = 0.6 / 0.105, IconScale = 1.1, Size = UDim2.fromScale(0.6 / 0.9, 0.7), Position = UDim2.fromScale(0.5, 0.35), Text = "0", Color = C.Cyan, Stroke = 0.13, ZIndex = 6 })
	el.Power = num
	el.Line = UITheme.label(inner, { Name = "Line", Text = "", Size = UDim2.fromScale(1, 0.3), Position = UDim2.fromScale(0.5, 0.85), ZIndex = 6, Stroke = 0.12 })

	-- upgrade block: "LV 3 UPDRAFT  x8 > x16" over the UPGRADE button
	local up = UITheme.cluster(gui, "Upgrade", Vector2.new(0, 0.5), "pinned to the left edge (training upgrade)", 5)
	el.Upgrade = up
	local card = UITheme.panel(up, { Name = "Card", Color = Color3.fromRGB(30, 38, 66), Size = UDim2.fromScale(1, 1), ZIndex = 5, Corner = 0.18, Pattern = false })
	el.Level = UITheme.label(card, { Name = "Level", Text = "", Size = UDim2.fromScale(0.92, 0.3), Position = UDim2.fromScale(0.5, 0.2), ZIndex = 7, Stroke = 0.12 })
	el.UpBtn = UITheme.candyButton(card, { Name = "UpgradeButton", Text = "UPGRADE", Kind = "Lime", Size = UDim2.fromScale(0.9, 0.5), Position = UDim2.fromScale(0.5, 0.67), Corner = 0.3, Stroke = 0.07, TextStroke = 0.11, ZIndex = 8, OnActivated = function()
		if cb.Upgrade then
			cb.Upgrade()
		end
	end })

	-- LEAVE (pink)
	local leave = UITheme.cluster(gui, "Leave", Vector2.new(0.5, 1), "pinned over the NEXT bar (training)", 5)
	el.Leave = leave
	el.LeaveBtn = UITheme.candyButton(leave, { Name = "LeaveButton", Text = "LEAVE", Kind = "Pink", Size = UDim2.fromScale(1, 1), Corner = 0.3, Stroke = 0.07, TextStroke = 0.11, ZIndex = 8, OnActivated = function()
		if cb.Leave then
			cb.Leave()
		end
	end })

	-- NEXT bar: "NEXT: +6% FLIGHT TIME" left, "1,204 / 1,485" right
	local nx = UITheme.cluster(gui, "Next", Vector2.new(0.5, 1), "pinned to the bottom edge (training NEXT bar)", 5)
	el.Next = nx
	el.Bar = UITheme.progressBar(nx, { Name = "Bar", Kind = "Cyan", Size = UDim2.fromScale(1, 1), Position = UDim2.fromScale(0.5, 0.5), ZIndex = 5, TrackColor = Color3.fromRGB(22, 28, 50) })
	el.NextLabel = UITheme.label(nx, { Name = "Label", Text = "", XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.62, 0.7), Position = UDim2.fromScale(0.34, 0.5), ZIndex = 9, Stroke = 0.12 })
	el.NextNum = UITheme.label(nx, { Name = "Num", Text = "", XAlign = Enum.TextXAlignment.Right, Size = UDim2.fromScale(0.34, 0.7), Position = UDim2.fromScale(0.81, 0.5), ZIndex = 9, Stroke = 0.12 })

	-- first-time hint
	local hint = UITheme.cluster(gui, "Hint", Vector2.new(0.5, 1), "pinned over the LEAVE button (training hint)", 5)
	el.Hint = hint
	el.HintText = UITheme.label(hint, { Name = "Text", Text = "", Color = C.Gold, Size = UDim2.fromScale(1, 1), ZIndex = 6, Stroke = 0.13 })
	hint.Visible = false

	layout()
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)
	return gui
end

function TrainingUI.Show(on)
	if gui then
		gui.Enabled = on == true
		if on then
			layout() -- the input mode may have changed since Mount (Studio device emulation flips TouchEnabled late)
			UITheme.pop(el.CounterInner, 0.7, 0.3)
		end
	end
end

function TrainingUI.SetPower(n)
	if not gui then
		return
	end
	n = tonumber(n) or 0
	if shownPower and n > shownPower and gui.Enabled then
		UITheme.countTo(el.Power, shownPower, n, 0.35, { Format = fmt })
	else
		el.Power.Text = fmt(n)
	end
	shownPower = n
end

function TrainingUI.SetLine(text)
	if el.Line then
		el.Line.Text = text or ""
	end
end

-- levelText "LV 3 UPDRAFT  x8 > x16"; buttonText "UPGRADE 9K" / "3.2K / 9K" / "MAX"; kind "Lime" / "Slate"
function TrainingUI.SetUpgrade(levelText, buttonText, kind, disabled)
	if not gui then
		return
	end
	el.Level.Text = levelText or ""
	local wasOff = el.UpBtn:GetAttribute("Disabled") == true
	Kit.setButton(el.UpBtn, buttonText, kind, disabled == true)
	el.UpBtn:SetAttribute("Disabled", disabled == true)
	if wasOff and not disabled then
		UITheme.pop(el.UpBtn, 0.8, 0.3) -- it just became affordable
	end
end

-- a "+29" that rises from the pinwheel (at = its screen point, Day 15) or from under the counter; a ring bonus is gold
-- and larger
function TrainingUI.Gain(n, grade, ring, at)
	if not gui or not gui.Enabled or (tonumber(n) or 0) <= 0 then
		return
	end
	local color = if ring then C.Gold elseif grade == "Perfect" then C.Timing[5] else C.Timing[4]
	local size = el.FloatSize or UDim2.fromScale(0.15, 0.05)
	if ring then
		size = UDim2.fromScale(size.X.Scale * 1.3, size.Y.Scale * 1.3)
	end
	local x, y = 0.5, 0.52
	local abs, size0 = gui.AbsolutePosition, gui.AbsoluteSize
	if typeof(at) == "Vector2" and size0.X > 0 and size0.Y > 0 then
		x, y = math.clamp((at.X - abs.X) / size0.X, 0.1, 0.9), math.clamp((at.Y - abs.Y) / size0.Y, 0.2, 0.8)
	end
	UITheme.floatUp(gui, { Text = (if ring then "RING! +" else "+") .. fmt(n), Color = color, Size = size, Position = UDim2.fromScale(x + (math.random() - 0.5) * 0.08, y), Rise = if typeof(at) == "Vector2" then 0.16 else nil, ZIndex = 20, Stroke = 0.12 })
end

function TrainingUI.Hint(text)
	if not el.Hint then
		return
	end
	el.Hint.Visible = text ~= nil and text ~= ""
	el.HintText.Text = text or ""
end

-- label "NEXT: +6% FLIGHT TIME"; have / need / before = Wing Power now, at the next step and at the step before it
function TrainingUI.SetNext(label, have, need, before)
	if not el.Bar then
		return
	end
	el.NextLabel.Text = label or ""
	if not need then
		el.NextNum.Text = ""
		el.Bar.Set(1)
		return
	end
	el.NextNum.Text = fmt(have) .. " / " .. fmt(math.ceil(need))
	el.Bar.Set(math.clamp((have - (before or 0)) / math.max(need - (before or 0), 1e-9), 0, 1), 0.25)
end

return TrainingUI
