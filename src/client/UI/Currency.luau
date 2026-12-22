--!nocheck
-- Currency (S5, Wave 1): borderless currency readouts (master prompt 4.3, REF-174 / REF-182): big glossy icon + big
-- FredokaOne number with a thick black stroke. Wing Power #33C2FF on top, Stardust #4DFF3B below. Numbers count up on
-- change and gains float up as "+N" (merged, at most one float per row every 1.5 s). Read-only: every piece keeps
-- Active = false so touches fall through to the thumbstick. Values come from the LocalPlayer attributes.
-- Day 16 (owner: copy Snipe for Baddies' layout): Snipe's stack. A white Luck row on top (HUDController writes it and
-- hangs the odds button and the salute buff chip on it), then Wing Power and Stardust, each with Snipe's "x2" tag right
-- after its number: Wing Power "x4" while Overdrive runs, Stardust "x2" with the gift pass.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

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
-- text, in child order (the row's width scale; the label is left-aligned)
local function trail(f, label)
	local function fit()
		local a = f.AbsoluteSize.X
		if a <= 0 then
			return
		end
		local x = label.Position.X.Scale - label.Size.X.Scale * label.AnchorPoint.X + label.TextBounds.X / a + 0.03
		for _, c in f:GetChildren() do
			if c:IsA("GuiObject") and c:GetAttribute("Trail") then
				local w = c.Size.X.Scale
				c.Position = UDim2.fromScale(x + w / 2, 0.5)
				x += w + 0.02
			end
		end
	end
	label:GetPropertyChangedSignal("TextBounds"):Connect(fit)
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
	local amount = row.Pending
	row.Pending = 0
	-- keep the float inside its ScreenGui: in flight the cluster sits at the top of the safe area, and a full rise
	-- carried the top row's "+N" into the Roblox top bar. Units are row heights; the label is centre-anchored, 0.95 tall.
	local f = row.Frame
	local sg = f:FindFirstAncestorWhichIsA("ScreenGui")
	local room = if sg then (f.AbsolutePosition.Y - sg.AbsolutePosition.Y) / math.max(f.AbsoluteSize.Y, 1) else 2
	local y0 = math.max(-0.15, 0.475 - room)
	local rise = y0 - math.max(y0 - 1.1, 0.475 - room)
	UITheme.floatUp(f, { Text = "+" .. (row.Def.Prefix or "") .. UITheme.fmtShort(amount), Color = row.Def.Color, Size = UDim2.fromScale(0.5, 0.95), Position = UDim2.fromScale(0.78, y0), Rise = rise, ZIndex = 12, Stroke = 0.1 })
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
	local lf, li, ll = UITheme.iconLabel(cluster, "icon_luck", { Name = "Luck", Ratio = ROW_W / ROW_H, IconScale = 1.22, Text = "x1", Glow = true, Stroke = if UITheme.Flags.IconPlates then 0.11 else 0.16, ZIndex = 3 })
	luck = { Frame = lf, Icon = li, Label = ll }
	trail(lf, ll)
	for i, def in ROWS do
		local f, icon, label = UITheme.iconLabel(cluster, def.Icon, {
			Name = def.Attr,
			Ratio = ROW_W / ROW_H,
			IconScale = 1.22, -- UI-01: Tap Simulator REBORN's icons stand taller than its numbers (was 0.95)
			Text = "0",
			Color = def.Color,
			Glow = true,
			Stroke = if UITheme.Flags.IconPlates then 0.11 else 0.16,
			ZIndex = 3,
		})
		-- Day 6: a dark glass capsule behind the readout, as wide as its number, so it reads over the bright hub floor
		-- (the readout stays compact and borderless in size; the capsule only gives it a ground)
		local cap = UITheme.frame(f, { Name = "Capsule", Color = UITheme.Colors.Ink, Transparency = 0.52, Anchor = Vector2.new(0, 0.5), AnchorReason = "grows right from the icon with the number's width", Size = UDim2.fromScale(0.5, 0.94), Position = UDim2.fromScale(0.07, 0.5), ZIndex = 2 })
		UITheme.corner(cap, 0.5)
		cap.Visible = UITheme.Flags.IconPlates -- Day 7: no capsule; the readout's own outline carries it
		local function fitCap()
			local a = f.AbsoluteSize
			if a.X > 0 and a.Y > 0 then
				cap.Size = UDim2.fromScale(math.clamp((a.Y * 1.25 + label.TextBounds.X) / a.X, 0.2, 1.3), 0.94)
			end
		end
		label:GetPropertyChangedSignal("TextBounds"):Connect(fitCap)
		f:GetPropertyChangedSignal("AbsoluteSize"):Connect(fitCap)
		fitCap()
		-- Day 16: Snipe's tag (purple while Overdrive runs, gold with the gift pass), shown by bind. Label 0.92 tall:
		-- on a 20:9 phone that is ~13 px, over the 12 px text floor
		local pill = UITheme.pill(f, { Name = "Mult", Kind = def.Kind, Size = UDim2.fromScale(PILL_W / ROW_W, 0.62), Text = "", Corner = 0.35, Stroke = 0.08, Gloss = false, LabelSize = UDim2.fromScale(0.9, 0.92), TextStroke = 0.12, ZIndex = 4, Visible = false })
		pill:SetAttribute("Trail", true)
		trail(f, label)
		local row = { Def = def, Frame = f, Icon = icon, Label = label, Pill = pill, Value = nil, Pending = 0, LastFloat = 0 }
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
-- Day 16: rows Luck, Wing Power, Stardust top to bottom; noLuck (flight) drops the Luck row and packs the other two.
function Currency.Layout(mt, x, y, anchor, noLuck)
	if not cluster then
		return 0
	end
	local k = if mt.Touch then math.min(mt.Soft, 1.3) else 1
	local list = { rows[1], rows[2] }
	if not noLuck then
		table.insert(list, 1, luck)
	end
	luck.Frame.Visible = not noLuck
	local total = #list * ROW_H + (#list - 1) * GAP
	for i, row in list do
		UITheme.placeU(row.Frame, ROW_W, total, ROW_W / 2, (i - 1) * (ROW_H + GAP) + ROW_H / 2, ROW_W, ROW_H)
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
