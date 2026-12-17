--!nonstrict
-- TrainingUI (Day 14): the Flap Training minigame's screen, Snipe for Baddies' training layout. Day 15 (owner, side by
-- side with Snipe: "ours looks really poor"): Snipe shows "RANGE: 2,858", a small "x2" chip, "+18" pops at the dummy,
-- LEAVE and the NEXT bar, and nothing else. Day 16 (owner: "remake the training setup ... to look like it"): the pieces
-- sit where Snipe has them and the hub HUD stays on round them. Top centre: "POWER: 5,013" in a blue gradient with the
-- Wing Power icon hugging the number, under it a dark chip with the lift ("x1.2") and a purple bar filling toward the
-- next ring bonus. Gains and MISS pop from the pinwheel. Snipe's "NEW EQUIPMENT!" card drops in at the top centre
-- (over the counter) when the next Training level becomes affordable, and again each time training starts: an icon
-- tile, "YOU CAN NOW TRAIN IN", the level's name, its Wing Power step, UPGRADE with the price, an X and a gold timer
-- bar; it leaves after 7.5 s. Bottom centre: a magenta LEAVE over the NEXT bar (the next whole percent of flight time,
-- then of luck, that Wing Power buys). The meter is LaunchUI's timing bar in phase "Train"; TrainingClient drives it.
--   Mount(playerGui, { Leave = fn, Upgrade = fn })  Show(on)  SetPower(n)  SetLine(text, progress?)  SetTitle(text)
--   SetUpgrade(levelText, buttonText, kind, disabled, nextName)  Gain(n, grade, ring, at)  Hint(text?)
--   SetNext(label, have, need, before)

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local TrainingUI = {}

local C = UITheme.Colors
local gui = nil
local el = {}
local shownPower = nil
local CARD_SECONDS = 7.5 -- Snipe's unlock card stays about this long
local cardFor = nil -- the level name the upgrade card last dropped in for (it drops in again only for a new one)
local cardToken = 0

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

local POWER_TEXT = { Color3.fromRGB(150, 236, 255), Color3.fromRGB(40, 160, 250) } -- Snipe's RANGE counter, in our blue
local CHIP = Color3.fromRGB(36, 26, 52)
local CARD_BODY = Color3.fromRGB(22, 20, 32) -- Snipe's near-black card body

local function powerText(n)
	return "POWER: " .. fmt(n)
end

-- an icon left of a centred label's text: the pair is centred as one, and follows the text's width
local function hug(label, icon)
	local function place()
		local p = label.Parent
		local pw = p and p.AbsoluteSize.X or 0
		if pw <= 0 then
			return
		end
		local tw, iw = label.TextBounds.X / pw, icon.AbsoluteSize.X / pw
		local left = 0.5 - (tw + iw * 1.12) / 2
		icon.Position = UDim2.fromScale(left + iw / 2, icon.Position.Y.Scale)
		label.Position = UDim2.fromScale(left + iw * 1.12 + tw / 2, label.Position.Y.Scale)
	end
	label:GetPropertyChangedSignal("TextBounds"):Connect(place)
	icon:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	place()
end

local function strokeColor(label, color)
	local s = label:FindFirstChildOfClass("UIStroke")
	if s then
		s.Color = color
	end
end

local function layout()
	if not gui then
		return
	end
	local mt = UITheme.metrics(gui)
	local s = if mt.Touch then mt.Soft else 1
	local k = if mt.Touch then mt.M else 1
	local maxW = 0.92 * mt.W / mt.H -- widest a cluster may be, in height units
	-- counter: top centre, under the top bar (Snipe's RANGE line sits at 0.2 of the height)
	local cs = if mt.Touch then math.min(s, 1.35) else 1
	el.Counter.Size = UDim2.fromScale(math.min(0.9 * cs, maxW), 0.15 * cs)
	el.Counter.Position = UDim2.fromScale(0.5, 0.095)
	-- upgrade card: top centre over the counter (Snipe's NEW EQUIPMENT! card)
	local uh = if mt.Touch then math.max(0.215 * s, 0.21 * k) else 0.215
	local uw = math.min(if mt.Touch then 2.3 * uh else 0.56, maxW)
	el.Upgrade.Size = UDim2.fromScale(uw, uh)
	el.Upgrade.Position = UDim2.fromScale(0.5, 0.025)
	el.UpBtn.Size = if mt.Touch then UDim2.fromScale(0.36, 0.34) else UDim2.fromScale(0.32, 0.3)
	el.UpBtn.Position = UDim2.fromScale(if mt.Touch then 0.79 else 0.81, 0.66)
	-- NEXT bar on the bottom edge, LEAVE right over it, the hint over LEAVE
	local nh = 0.071 * s
	el.Next.Size = UDim2.fromScale(math.min(0.826 * s, maxW), nh)
	el.Next.Position = UDim2.fromScale(0.5, 0.967)
	local lh = if mt.Touch then 0.07 * k else 0.093
	local lw = if mt.Touch then 2.8 * lh else 0.26
	local leaveBottom = 0.967 - nh - 0.016
	el.Leave.Size = UDim2.fromScale(lw, lh)
	el.Leave.Position = UDim2.fromScale(0.5, leaveBottom)
	el.Hint.Size = UDim2.fromScale(math.min(0.9 * s, maxW), 0.055 * s)
	el.Hint.Position = UDim2.fromScale(0.5, leaveBottom - lh - 0.02)
	el.FloatSize = UDim2.fromScale(0.22 * s, 0.07 * s)
end

local function hideCard()
	cardToken += 1
	if el.Upgrade then
		el.Upgrade.Visible = false
		el.Counter.Visible = true
	end
end

-- the card drops in over the counter and leaves by itself after CARD_SECONDS (or on its X)
local function showCard()
	cardToken += 1
	local tok = cardToken
	el.Upgrade.Visible = true
	el.Counter.Visible = false
	UITheme.pop(el.Upgrade.Card, 0.7, 0.3) -- the card, not the cluster: pop restores a gui's first size, and layout resizes the cluster
	el.Timer.Set(1)
	el.Timer.Set(0, CARD_SECONDS)
	task.delay(CARD_SECONDS, function()
		if cardToken == tok then
			hideCard()
		end
	end)
end

function TrainingUI.Mount(playerGui, cb)
	cb = cb or {}
	if gui and gui.Parent then
		return gui
	end
	gui = UITheme.screenGui(playerGui, "TrainingUI", 21) -- over LaunchUI (20): its buttons win over the tap catcher
	gui:ClearAllChildren()
	gui.Enabled = false

	-- counter: "POWER: 5,013" with the wing icon, the lift chip with its ring bar
	local counter = UITheme.cluster(gui, "Counter", Vector2.new(0.5, 0), "pinned under the top edge (training counter)", 5)
	el.Counter = counter
	-- the pop scales this inner frame: UITheme.pop keeps a gui's first size, and the cluster's size changes with layout
	local inner = UITheme.frame(counter, { Name = "Inner", Transparency = 1, ZIndex = 5 })
	el.CounterInner = inner
	el.Power = UITheme.label(inner, { Name = "Power", Text = powerText(0), Size = UDim2.fromScale(1, 0.6), Position = UDim2.fromScale(0.5, 0.32), ZIndex = 6, Stroke = 0.13 })
	UITheme.gradient(el.Power, POWER_TEXT, 90)
	strokeColor(el.Power, Color3.fromRGB(8, 14, 40))
	UITheme.shadowText(el.Power)
	local picon = UITheme.icon(inner, "icon_wingpower", { Name = "PowerIcon", Size = UDim2.fromScale(0.14, 0.52), Position = UDim2.fromScale(0.3, 0.32), ZIndex = 7 })
	hug(el.Power, picon)
	-- Snipe's combo chip: a dark pill with a lilac rim, the lift on the left and a bar on the right
	local chip = UITheme.pill(inner, { Name = "Chip", Color = CHIP, Size = UDim2.fromScale(0.21, 0.3), Position = UDim2.fromScale(0.5, 0.82), ZIndex = 6, Stroke = 0.1, Gloss = false })
	strokeColor(chip, Color3.fromRGB(190, 150, 255))
	el.Chip = chip
	el.Line = UITheme.label(chip, { Name = "Label", Text = "", Size = UDim2.fromScale(0.32, 0.72), Position = UDim2.fromScale(0.2, 0.5), ZIndex = 9, Stroke = 0.12 })
	el.ChipBar = UITheme.progressBar(chip, { Name = "Bar", Kind = "Purple", Size = UDim2.fromScale(0.54, 0.42), Position = UDim2.fromScale(0.68, 0.5), ZIndex = 8, TrackColor = Color3.fromRGB(20, 14, 32), Stroke = 0.1 })
	chip.Visible = false

	-- Snipe's NEW EQUIPMENT! card: magenta header with an X, an icon tile, "YOU CAN NOW TRAIN IN", the next level's
	-- name, its Wing Power step, UPGRADE with the price and a gold bar running out. Shown only while affordable.
	local up = UITheme.cluster(gui, "Upgrade", Vector2.new(0.5, 0), "pinned under the top edge (training upgrade card)", 6)
	el.Upgrade = up
	up.Visible = false
	local card = UITheme.panel(up, { Name = "Card", Color = CARD_BODY, Size = UDim2.fromScale(1, 1), ZIndex = 6, Corner = 0.08, Stroke = 0.012, Pattern = false })
	UITheme.header(card, "UPGRADE READY!", "HeaderMagenta", 0.28, 0.08)
	UITheme.closeX(card, { Name = "Close", Size = UDim2.fromScale(0.12, 0.22), Position = UDim2.fromScale(0.955, 0.14), ZIndex = 10, OnActivated = hideCard })
	local tile = UITheme.frame(card, { Name = "Tile", Size = UDim2.fromScale(0.17, 0.48), Position = UDim2.fromScale(0.105, 0.6), ZIndex = 7 })
	UITheme.aspect(tile, 1)
	UITheme.gradient(tile, UITheme.Gradients.Purple, 90)
	UITheme.corner(tile, 0.2)
	UITheme.stroke(tile, 0.06, nil, Enum.ApplyStrokeMode.Border)
	UITheme.icon(tile, "icon_wingpower", { Name = "Icon", Size = UDim2.fromScale(0.82, 0.82), ZIndex = 8 })
	UITheme.label(card, { Name = "Top", Text = "YOU CAN NOW TRAIN IN", Color = Color3.fromRGB(205, 200, 225), XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.42, 0.13), Position = UDim2.fromScale(0.42, 0.41), ZIndex = 7, Stroke = 0.1 })
	el.NextName = UITheme.label(card, { Name = "NextName", Text = "", XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.42, 0.22), Position = UDim2.fromScale(0.42, 0.59), ZIndex = 7, Stroke = 0.12 })
	el.Level = UITheme.label(card, { Name = "Level", Text = "", Color = C.Cyan, XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.42, 0.14), Position = UDim2.fromScale(0.42, 0.8), ZIndex = 7, Stroke = 0.12 })
	el.UpBtn = UITheme.candyButton(card, { Name = "UpgradeButton", Text = "UPGRADE", Kind = "Lime", Size = UDim2.fromScale(0.32, 0.3), Position = UDim2.fromScale(0.81, 0.66), Corner = 0.3, Stroke = 0.07, TextStroke = 0.11, ZIndex = 8, OnActivated = function()
		if cb.Upgrade then
			cb.Upgrade()
		end
	end })
	el.Timer = UITheme.progressBar(card, { Name = "Timer", Kind = "Gold", Size = UDim2.fromScale(0.94, 0.05), Position = UDim2.fromScale(0.5, 0.95), ZIndex = 8, TrackColor = Color3.fromRGB(40, 36, 52), Stroke = 0.04 })

	-- LEAVE (Snipe's magenta)
	local leave = UITheme.cluster(gui, "Leave", Vector2.new(0.5, 1), "pinned over the NEXT bar (training)", 5)
	el.Leave = leave
	el.LeaveBtn = UITheme.candyButton(leave, { Name = "LeaveButton", Text = "LEAVE", Kind = if UITheme.Gradients.Magenta then "Magenta" else "Pink", Size = UDim2.fromScale(1, 1), Corner = 0.3, Stroke = 0.07, TextStroke = 0.11, ZIndex = 8, OnActivated = function()
		if cb.Leave then
			cb.Leave()
		end
	end })

	-- NEXT bar: "NEXT: +6% FLIGHT TIME" left, "1,204 / 1,485" right
	local nx = UITheme.cluster(gui, "Next", Vector2.new(0.5, 1), "pinned to the bottom edge (training NEXT bar)", 5)
	el.Next = nx
	-- Day 17 (owner: "the bar shouldnt have the black border"): Stroke 0, no black outline round the NEXT bar
	el.Bar = UITheme.progressBar(nx, { Name = "Bar", Kind = "Cyan", Size = UDim2.fromScale(1, 1), Position = UDim2.fromScale(0.5, 0.5), ZIndex = 5, TrackColor = Color3.fromRGB(25, 52, 96), Stroke = 0 })
	el.NextLabel = UITheme.label(nx, { Name = "Label", Text = "", XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.62, 0.7), Position = UDim2.fromScale(0.34, 0.5), ZIndex = 9, Stroke = 0.12 })
	el.NextNum = UITheme.label(nx, { Name = "Num", Text = "", XAlign = Enum.TextXAlignment.Right, Size = UDim2.fromScale(0.34, 0.7), Position = UDim2.fromScale(0.81, 0.5), ZIndex = 9, Stroke = 0.12 })

	-- first-time hint
	local hint = UITheme.cluster(gui, "Hint", Vector2.new(0.5, 1), "pinned over the LEAVE button (training hint)", 5)
	el.Hint = hint
	el.HintText = UITheme.label(hint, { Name = "Text", Text = "", Size = UDim2.fromScale(1, 1), ZIndex = 6, Stroke = 0.16 }) -- Snipe's white tutorial line
	hint.Visible = false

	layout()
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)
	return gui
end

function TrainingUI.Show(on)
	if gui then
		gui.Enabled = on == true
		hideCard()
		cardFor = nil -- each session opens with the card when the next level is affordable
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
		UITheme.countTo(el.Power, shownPower, n, 0.35, { Format = powerText })
	else
		el.Power.Text = powerText(n)
	end
	shownPower = n
end

-- text = the lift ("x1.2"); progress = share of the way to the next ring bonus (the chip's bar)
function TrainingUI.SetLine(text, progress)
	if el.Line then
		el.Line.Text = text or ""
		el.Chip.Visible = text ~= nil and text ~= ""
		if progress then
			el.ChipBar.Set(math.clamp(progress, 0, 1), 0.15)
		end
	end
end

-- Day 16: the level name left the screen with Snipe's layout (it is on the upgrade card and the fence sign)
function TrainingUI.SetTitle(_text) end

-- levelText "x8 > x16"; buttonText "UPGRADE 9K" / "3.2K / 9K" / "MAX"; kind "Lime" / "Slate"; nextName "THERMAL".
-- The card shows only while the button is live (affordable), like Snipe's card.
function TrainingUI.SetUpgrade(levelText, buttonText, kind, disabled, nextName)
	if not gui then
		return
	end
	el.Level.Text = levelText or ""
	el.NextName.Text = nextName or ""
	local wasOff = el.UpBtn:GetAttribute("Disabled") == true
	Kit.setButton(el.UpBtn, buttonText, kind, disabled == true)
	el.UpBtn:SetAttribute("Disabled", disabled == true)
	if disabled == true then
		if el.Upgrade.Visible then
			hideCard()
		end
	elseif cardFor ~= nextName and gui.Enabled then
		cardFor = nextName
		showCard()
	elseif wasOff and el.Upgrade.Visible then
		UITheme.pop(el.UpBtn, 0.8, 0.3) -- it just became affordable
	end
end

-- a "+29" that rises from the pinwheel (at = its screen point, Day 15) or from under the counter; a ring bonus is gold
-- and larger
function TrainingUI.Gain(n, grade, ring, at)
	if not gui or not gui.Enabled or ((tonumber(n) or 0) <= 0 and grade ~= "Miss") then
		return
	end
	local color = if ring then C.Gold elseif grade == "Perfect" then C.Timing[5] elseif grade == "Miss" then C.Timing[1] else C.Timing[4]
	local size = el.FloatSize or UDim2.fromScale(0.15, 0.05)
	if ring then
		size = UDim2.fromScale(size.X.Scale * 1.3, size.Y.Scale * 1.3)
	end
	local x, y = 0.5, 0.52
	local abs, size0 = gui.AbsolutePosition, gui.AbsoluteSize
	if typeof(at) == "Vector2" and size0.X > 0 and size0.Y > 0 then
		-- start under the counter, so the rise never runs into the lift chip
		local floor = el.Counter.Position.Y.Scale + el.Counter.Size.Y.Scale + 0.2 -- 0.16 rise + half a pop
		x, y = math.clamp((at.X - abs.X) / size0.X, 0.1, 0.9), math.clamp((at.Y - abs.Y) / size0.Y, math.min(floor, 0.6), 0.8)
	end
	local text = if (tonumber(n) or 0) <= 0 then "MISS" else (if ring then "RING! +" else "+") .. fmt(n)
	UITheme.floatUp(gui, { Text = text, Color = color, Size = size, Position = UDim2.fromScale(x + (math.random() - 0.5) * 0.08, y), Rise = if typeof(at) == "Vector2" then 0.16 else nil, ZIndex = 20, Stroke = 0.12 })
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
