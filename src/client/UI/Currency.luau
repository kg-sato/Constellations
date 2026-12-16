--!nocheck
-- Currency (S5, Wave 1): borderless currency readouts (master prompt 4.3, REF-174 / REF-182): big glossy icon + big
-- FredokaOne number with a thick black stroke. Wing Power #33C2FF on top, Stardust #4DFF3B below. Numbers count up on
-- change and gains float up as "+N" (merged, at most one float per row every 1.5 s). Read-only: every piece keeps
-- Active = false so touches fall through to the thumbstick. Values come from the LocalPlayer attributes.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local Signal = require(Shared:WaitForChild("Signal"))

local Currency = {}
Currency.Gained = Signal.new() -- (attributeName, amount) every positive change (Dynamic HUD wakes the chrome)

-- layout units (desktop); touch multiplies by Soft (12-08: 0.062 tall read heavy). Day 15: Snipe's numbers are 0.043 of the
-- screen height and ours measured 0.028 in the side by side, so the desktop rows grow 0.05 -> 0.064
local ROW_H, ROW_W, GAP = 0.064, 0.36, 0.01
local FLOAT_EVERY = 1.5

local ROWS = {
	{ Attr = "WingPower", Icon = "icon_wingpower", Color = UITheme.Colors.Cyan },
	{ Attr = "Stardust", Icon = "icon_stardust", Color = UITheme.Colors.Cash },
}

local cluster = nil
local rows = {}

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
	UITheme.floatUp(f, { Text = "+" .. UITheme.fmtShort(amount), Color = row.Def.Color, Size = UDim2.fromScale(0.5, 0.95), Position = UDim2.fromScale(0.78, y0), Rise = rise, ZIndex = 12, Stroke = 0.1 })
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
			row.Label.Text = UITheme.fmtShort(v)
			return
		end
		local old = row.Value
		if v == old then
			return
		end
		row.Value = v
		UITheme.countTo(row.Label, old, v, 0.6)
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
end

-- parent = the HUD ScreenGui. Returns the cluster frame (HUDController positions it with Currency.Layout).
function Currency.Mount(parent)
	if cluster and cluster.Parent then
		return cluster
	end
	cluster = UITheme.cluster(parent, "Currency", Vector2.new(0, 1), "pinned to the bottom-left safe corner", 2)
	local total = 2 * ROW_H + GAP
	for i, def in ROWS do
		local f, icon, label = UITheme.iconLabel(cluster, def.Icon, {
			Name = def.Attr,
			Ratio = ROW_W / ROW_H,
			IconScale = 1.12,
			Size = UDim2.fromScale(1, ROW_H / total),
			Position = UDim2.fromScale(0.5, ((i - 1) * (ROW_H + GAP) + ROW_H / 2) / total),
			Text = "0",
			Color = def.Color,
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
		local row = { Def = def, Frame = f, Icon = icon, Label = label, Value = nil, Pending = 0, LastFloat = 0 }
		rows[i] = row
	end
	if Players.LocalPlayer then
		for _, row in rows do
			bind(row)
		end
	end
	return cluster
end

-- size from the layout pass; anchor = Vector2 (0,1) bottom-left on desktop or (0,0) top-left under the touch sidebar
function Currency.Layout(mt, x, y, anchor)
	if not cluster then
		return 0
	end
	local k = if mt.Touch then mt.Soft else 1
	cluster.AnchorPoint = anchor or Vector2.new(0, 1)
	cluster.Size = UDim2.fromScale(ROW_W * k, (2 * ROW_H + GAP) * k)
	cluster.Position = UDim2.fromScale(x, y)
	return (2 * ROW_H + GAP) * k -- height in layout units (gui height fractions)
end

function Currency.Frame()
	return cluster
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
