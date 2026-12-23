--!nocheck
-- Currency (S5, Wave 1): borderless currency readouts (master prompt 4.3, REF-174 / REF-182): big glossy icon + big
-- FredokaOne number with a thick black stroke. Wing Power #33C2FF, Stardust #4DFF3B. Numbers count up on
-- change and gains float up as "+N" (merged, at most one float per row every 1.5 s). Read-only: every piece keeps
-- Active = false so touches fall through to the thumbstick. Values come from the LocalPlayer attributes.
-- Day 16 (owner: copy Snipe for Baddies' layout): Snipe's stack. A white Luck row on top (HUDController writes it and
-- hangs the odds button and the salute buff chip on it), then Wing Power and Stardust, each with Snipe's "x2" tag right
-- after its number: Wing Power "x4" while Overdrive runs, Stardust "x2" with the gift pass.
-- 2026-12-23 (owner: "Its also hard to see the cash you have on the UI itself"): green letters on green grass, the last of three
-- equal rows. The money is the first row now, half as high again, on a solid plate that hugs its number (the owner on 2026-12-22, on
-- the Sky Tree's: "way too wide").
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local Signal = require(Shared:WaitForChild("Signal"))
local EventsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("EventsConfig"))

local Currency = {}
Currency.Gained = Signal.new() -- (attributeName, amount) every positive change (Dynamic HUD wakes the chrome)

-- layout units (desktop); touch multiplies by Soft (12-08: 0.062 tall read heavy). Day 15: Snipe's numbers are 0.043 of the
-- screen height and ours measured 0.028 in the side by side, so the desktop rows grow 0.05 -> 0.064
-- Day 16: Snipe's row pitch (A_541: rows 0.06 apart, numbers 0.043 tall) -> 0.052 rows with a 0.0066 gap; touch
-- multiplies by min(Soft, 1.3). PILL_W = Snipe's tag width (its height is 0.032 of the screen = 0.62 of a row).
local ROW_H, ROW_W, GAP = 0.052, 0.36, 0.0066
local CASH_H, CASH_TEXT, CASH_END = 0.078, 0.86, 0.018 -- the money's plate, its number's share of that, the room after the number
local PILL_W = 0.049
local FLOAT_EVERY = 1.5

local OD_MULT = "x" .. tostring(EventsConfig.Overdrive.WingPowerMult)
local ROWS = {
	-- Day 16: Pill = the attribute behind the row's tag, PillText(value) = its text, nil while it is off
	{ Attr = "WingPower", Icon = "icon_wingpower", Color = UITheme.Colors.Cyan, Pill = "OverdriveRemaining", Kind = "Purple", PillText = function(v)
		return if v > 0 then OD_MULT else nil
	end },
	{ Attr = "Stardust", Prefix = "$", Icon = "icon_cash", Color = UITheme.Colors.Cash, Pill = "GiftMult", Kind = "Gold", PillText = function(v)
		return if v >= 2 then "x" .. math.floor(v) else nil
	end },
}

local cluster = nil
local rows = {}
local luck = nil -- Day 16: { Frame, Icon, Label } of the Luck row

-- Day 16: Snipe's tags ride right after the drawn number: every child of the row marked Trail sits after the label's
-- text, in child order (the row's width scale; the label is left-aligned), gap after it
local function trail(f, label, gap)
	local function fit()
		local a = f.AbsoluteSize.X
		if a <= 0 then
			return
		end
		local x = label.Position.X.Scale - label.Size.X.Scale * label.AnchorPoint.X + UITheme.words(label).X / a + gap
		for _, c in f:GetChildren() do
			if c:IsA("GuiObject") and c:GetAttribute("Trail") then
				local w = c.Size.X.Scale
				c.Position = UDim2.fromScale(x + w / 2, 0.5)
				x += w + 0.02
			end
		end
	end
	UITheme.onWords(label, fit)
	f:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	f.ChildAdded:Connect(function()
		task.defer(fit) -- the creator marks the child Trail after parenting it
	end)
	fit()
end

local function floatGain(row)
	local now = os.clock()
	if row.Pending <= 0 or now - row.LastFloat < FLOAT_EVERY then
		return
	end
	row.LastFloat = now
	local amount, l = row.Pending, row.Label
	row.Pending = 0
	-- 2026-12-22: a gain stands right after its own number (and its tag) and lifts within the row; it used to start a row
	-- higher and further right, over whatever the number above it was
	local x = l.Position.X.Scale - l.Size.X.Scale / 2 + UITheme.wide((row.Def.Prefix or "") .. UITheme.fmtShort(row.Value), row.High * l.Size.Y.Scale) / ROW_W + row.Gap + 0.01
	local k = ROW_H / row.High -- as big beside every row
	if row.Pill.Visible then
		x += row.Pill.Size.X.Scale + 0.02
	end
	UITheme.floatUp(row.Frame, { Text = "+" .. (row.Def.Prefix or "") .. UITheme.fmtShort(amount), Color = row.Def.Color, XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.6, 0.78 * k), Position = UDim2.fromScale(x + 0.3, 0.5 + 0.12 * k), Rise = 0.42 * k, ZIndex = 12 })
end

local function bind(row)
	local lp = Players.LocalPlayer
	local function read()
		local v = tonumber(lp:GetAttribute(row.Def.Attr)) or 0
		if v ~= v then
			v = 0
		end
		-- first value, or the profile is still loading: show it plainly (no "+12K" float on join)
		if row.Value == nil or lp:GetAttribute("DataLoaded") ~= true then
			row.Value = v
			UITheme.animate(row.Label, 0, function() end)
			row.Label.Text = (row.Def.Prefix or "") .. UITheme.fmtShort(v)
			return
		end
		local old = row.Value
		if v == old then
			return
		end
		row.Value = v
		UITheme.countTo(row.Label, old, v, 0.6, { Prefix = row.Def.Prefix })
		if v > old then
			UITheme.pop(row.Icon, 0.78, 0.3) -- Day 5: the icon bounces with every gain
			row.Pending += v - old
			Currency.Gained:Fire(row.Def.Attr, v - old)
			floatGain(row)
			if row.Pending > 0 then -- throttled: show the merged gain once the window ends
				task.delay(FLOAT_EVERY + 0.05, function()
					floatGain(row)
				end)
			end
		end
	end
	lp:GetAttributeChangedSignal(row.Def.Attr):Connect(read)
	read()
	-- Day 16: the row's "x2" tag
	local pl = row.Pill:FindFirstChild("Label")
	local function readPill()
		local text = row.Def.PillText(tonumber(lp:GetAttribute(row.Def.Pill)) or 0)
		row.Pill.Visible = text ~= nil
		if text and pl and pl.Text ~= text then
			pl.Text = text
		end
	end
	lp:GetAttributeChangedSignal(row.Def.Pill):Connect(readPill)
	readPill()
end

-- parent = the HUD ScreenGui. Returns the cluster frame (HUDController positions it with Currency.Layout).
function Currency.Mount(parent)
	if cluster and cluster.Parent then
		return cluster
	end
	cluster = UITheme.cluster(parent, "Currency", Vector2.new(0, 1), "pinned to the bottom-left safe corner", 2)
	-- Day 16: the Luck row on top (white, no attribute of its own here); Layout places every row
	local lf, li, ll = UITheme.iconLabel(cluster, "icon_luck", { Name = "Luck", Ratio = ROW_W / ROW_H, IconScale = 1.22, Text = "x1", Glow = true, Stroke = 0.16, ZIndex = 3 })
	luck = { Frame = lf, Icon = li, Label = ll }
	trail(lf, ll, 0.03)
	for i, def in ROWS do
		local high = if def.Attr == "Stardust" then CASH_H else ROW_H
		local f, icon, label = UITheme.iconLabel(cluster, def.Icon, {
			Name = def.Attr,
			Ratio = ROW_W / high,
			IconScale = 1.22, -- UI-01: Tap Simulator REBORN's icons stand taller than its numbers (was 0.95)
			Text = "0",
			Color = def.Color,
			Glow = true,
			Stroke = 0.16,
			ZIndex = 3,
		})
		local gap = 0.03
		if high == CASH_H then
			label.Size = UDim2.fromScale(label.Size.X.Scale, CASH_TEXT)
			gap += CASH_END / ROW_W
			local plate = UITheme.hudTile(UITheme.frame(f, { Name = "Plate", Anchor = Vector2.new(0, 0.5), AnchorReason = "grows right with the number", Position = UDim2.fromScale(0, 0.5), Size = UDim2.fromScale(0.5, 1), ZIndex = 0 })) -- (under UI/TierMoments' pulse, which opens round the number)
			UITheme.corner(plate, 0.5)
			local wide = 0
			local function fit()
				local a = f.AbsoluteSize.X
				if a > 0 then
					local to = 1 - label.Size.X.Scale + UITheme.words(label).X / a + CASH_END / ROW_W
					if math.abs(to - wide) * a > 1 then -- a counting number's digits are not all as wide: it glides after them
						wide = to
						TweenService:Create(plate, TweenInfo.new(if UITheme.Motion and UITheme.Motion.reduced then 0 else 0.15), { Size = UDim2.fromScale(to, 1) }):Play()
					end
				end
			end
			UITheme.onWords(label, fit)
			f:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
			fit()
		end
		-- Day 16: Snipe's tag (purple while Overdrive runs, gold with the gift pass), shown by bind. Label 0.92 tall:
		-- on a 20:9 phone that is ~13 px, over the 12 px text floor
		local pill = UITheme.pill(f, { Name = "Mult", Kind = def.Kind, Size = UDim2.fromScale(PILL_W / ROW_W, 0.62 * ROW_H / high), Text = "", Corner = 0.35, Stroke = 0.08, Gloss = false, LabelSize = UDim2.fromScale(0.9, 0.92), TextStroke = 0.12, ZIndex = 4, Visible = false })
		pill:SetAttribute("Trail", true)
		trail(f, label, gap)
		local row = { Def = def, Frame = f, Icon = icon, Label = label, Pill = pill, High = high, Gap = gap, Value = nil, Pending = 0, LastFloat = 0 }
		rows[i] = row
	end
	if Players.LocalPlayer then
		for _, row in rows do
			bind(row)
		end
	end
	return cluster
end

-- size from the layout pass; anchor = Vector2 (0,1) bottom-left on desktop or (0,0) top-left beside the touch column.
-- Rows Stardust, Luck, Wing Power top to bottom; noLuck (flight) drops the Luck row and packs the other two.
function Currency.Layout(mt, x, y, anchor, noLuck)
	if not cluster then
		return 0
	end
	local k = if mt.Touch then math.min(mt.Soft, 1.3) else 1
	local list = if noLuck then { rows[2], rows[1] } else { rows[2], luck, rows[1] }
	luck.Frame.Visible = not noLuck
	local total = CASH_H + GAP + (#list - 1) * (ROW_H + GAP) -- (twice the gap under the plate: the icons stand taller than their rows)
	UITheme.placeU(rows[2].Frame, ROW_W, total, ROW_W / 2, CASH_H / 2, ROW_W, CASH_H)
	for i = 2, #list do
		UITheme.placeU(list[i].Frame, ROW_W, total, ROW_W / 2, total - (#list - i) * (ROW_H + GAP) - ROW_H / 2, ROW_W, ROW_H)
	end
	cluster.AnchorPoint = anchor or Vector2.new(0, 1)
	cluster.Size = UDim2.fromScale(ROW_W * k, total * k)
	cluster.Position = UDim2.fromScale(x, y)
	return total * k -- height in layout units (gui height fractions)
end

function Currency.Frame()
	return cluster
end

-- Day 16: the Luck row's frame and value label. HUDController writes the text and hangs the odds button and the
-- salute buff chip on the frame (a child marked Trail rides after the number).
function Currency.Luck()
	return luck and luck.Frame, luck and luck.Label
end

-- rows for the flight HUD area audit (read-only frames)
function Currency.Rows()
	local out = {}
	for _, row in rows do
		table.insert(out, row.Frame)
	end
	return out
end

return Currency
