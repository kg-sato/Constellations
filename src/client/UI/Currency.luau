--!nocheck
-- Currency (S5, Wave 1): borderless currency readouts (master prompt 4.3, REF-174 / REF-182): big glossy icon + big
-- FredokaOne number with a thick black stroke. Wing Power #33C2FF, Stardust #4DFF3B. Numbers count up on
-- change and gains float up as "+N" (merged, at most one float per row every 1.5 s). Read-only: every piece keeps
-- Active = false so touches fall through to the thumbstick. Values come from the LocalPlayer attributes.
-- Day 16 (owner: copy Snipe for Baddies' layout): Snipe's stack. A white Luck row on top (HUDController writes it), then Wing Power and Stardust, which has Snipe's "x2" tag right
-- after its number with the gift pass.
-- 2026-12-23 (owner: "Its also hard to see the cash you have on the UI itself"): the money is the first row. In the evening (owner:
-- "Remove the backghround for the cash and make sure everything in that corner is the same size"): no plate, and all rows as high as
-- the three together allowed before (0.063 of the screen; they were 0.078, 0.052 and 0.052).
-- 2026-12-25 (owner: "Put the friend boost on the bottom left similar to the other games"): the last row is the luck of the friends in
-- this server (FriendServer) with a green plus; a tap on it opens the invite window. It was a button of the top bar row.
-- 2027-01-01 (owner: "our money is to be incremented per second but it currently isnt"): the money runs (stepMoney), with enough digits to see it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local Signal = require(Shared:WaitForChild("Signal"))

local Currency = {}
Currency.Gained = Signal.new() -- (attributeName, amount) every gain, the pen's together every DRIP_EVERY s (Dynamic HUD wakes the chrome)
Currency.Grew = Signal.new() -- the money has one digit more (UI/TierMoments shows its world behind it then)

-- layout units (desktop); touch multiplies by Soft (12-08: 0.062 tall read heavy). Day 15: Snipe's numbers are 0.043 of the
-- screen height and ours measured 0.028 in the side by side, so the desktop rows grow 0.05 -> 0.064
-- Day 16: Snipe's row pitch (A_541: rows 0.06 apart, numbers 0.043 tall) with a 0.0066 gap; touch multiplies by
-- min(Soft, 1.3). PILL_W = Snipe's tag width (its height is 0.62 of a row).
local ROW_H, ROW_W, GAP = 0.063, 0.36, 0.0066
local PILL_W, TRAIL = 0.059, 0.03 -- TRAIL = from a number to the tag after it, a share of the row's width
local FLOAT_EVERY = 1.5
local DRIP_EVERY = 5 -- s: what the pen earned floats up together, as often as it was paid before the money ran

local ROWS = {
	-- Day 16: Pill = the attribute behind the row's tag, PillText(value) = its text, nil while it is off
	{ Attr = "WingPower", Icon = "icon_wingpower", Color = UITheme.Colors.Cyan },
	{ Attr = "Stardust", Prefix = "$", Icon = "icon_cash", Color = UITheme.Colors.Cash, Pill = "GiftMult", Kind = "Gold", PillText = function(v)
		return if v >= 2 then "x" .. math.floor(v) else nil
	end },
}

local cluster = nil
local rows = {}
local money = { Has = 0, At = 0, Shown = nil, Falls = false, Digits = 1, Drawn = 0, Drip = 0, DripAt = 0 } -- Has = the server's last word and when it came
local luck = nil -- Day 16: { Frame, Icon, Label } of the Luck row
local friends = nil -- the same of the friend boost, the one row that takes taps

-- Day 16: Snipe's tags ride right after the drawn number: every child of the row marked Trail sits after the label's
-- text, in child order (the row's width scale; the label is left-aligned), gap after it. Trail = "gain" (floatGain's): it never comes
-- back toward the number as that gets shorter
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
				c.Position = UDim2.fromScale(if c:GetAttribute("Trail") == "gain" then math.max(x + w / 2, c.Position.X.Scale) else x + w / 2, 0.5)
				x += if c.Visible then w + 0.02 else 0
			end
		end
	end
	UITheme.onWords(label, fit)
	f:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	f.ChildAdded:Connect(function()
		task.defer(fit) -- the creator marks the child Trail after parenting it
	end)
	fit()
	return fit
end

local function floatGain(row)
	local now = os.clock()
	if row.Pending <= 0 or now - row.LastFloat < FLOAT_EVERY then
		return
	end
	row.LastFloat = now
	local amount = row.Pending
	row.Pending = 0
	-- 2026-12-22: a gain stands right after its own number (and its tag) and lifts within the row; it used to start a row
	-- higher and further right, over whatever the number above it was. 2026-12-29: it goes with the words that are drawn (Trail): while the
	-- number counts it reads "$2.0M", longer than the "$2M" it ends as, and the gain lay on its M
	local box = UITheme.frame(row.Frame, { Name = "Gain", Transparency = 1, Size = UDim2.fromScale(0.6, 1), Position = UDim2.fromScale(0, 0.5), ZIndex = 12 })
	box:SetAttribute("Trail", "gain")
	row.Fit()
	UITheme.floatUp(box, { Text = "+" .. (row.Def.Prefix or "") .. UITheme.fmtShort(amount), Color = row.Def.Color, XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(1, 0.66), Position = UDim2.fromScale(0.5, 0.6), Rise = 0.36, ZIndex = 12 })
	task.delay(1, box.Destroy, box)
end

-- "$945,231", from a million on three places and the unit, "$2.043M": enough digits to see it run; never more than there is
local function cash(v)
	v = math.floor(v)
	if v < 1e6 then
		return "$" .. (string.gsub(tostring(v), "(%d)(%d%d%d)$", "%1,%2"))
	end
	local unit = 1000 ^ math.floor(math.log10(v) / 3 + 1e-12)
	local n, letters = string.match(UITheme.fmtShort(unit), "^([%d%.]+)(%a*)$")
	return string.format("$%.3f", math.floor(v / unit * (tonumber(n) or 1) * 1000 + 1e-6) / 1000) .. (letters or "")
end

-- The server banks what the pen earned once a second (HubServer's tick); in between the number runs on by the attribute PenPerSec, at most one
-- second ahead of the server, and it goes back only when he spends
local function stepMoney(row, dt)
	local m, now = money, os.clock()
	if m.Shown == nil then
		return
	end
	local lp = Players.LocalPlayer
	local pen = if lp:GetAttribute("ActiveState") == "Hub" then tonumber(lp:GetAttribute("PenPerSec")) or 0 else 0
	local to = m.Has + pen * math.min(now - m.At, 1)
	local at = m.Shown + (to - m.Shown) * math.min(1, dt * 7)
	at = if math.abs(to - at) < math.max(0.5, 1e-5 * to) then to else at
	m.Falls = m.Falls and at > to + 1
	m.Shown = if m.Falls then at else math.max(at, m.Shown)
	if now < m.Drawn + 0.12 then
		return
	end
	m.Drawn = now
	local text = cash(m.Shown)
	if row.Label.Text ~= text then
		row.Label.Text = text
	end
	local digits = math.floor(math.log10(math.max(1, math.floor(m.Shown))) + 1e-9) + 1
	if digits > m.Digits then
		Currency.Grew:Fire()
	end
	m.Digits = digits
	if m.Drip > 0 and now - m.DripAt > DRIP_EVERY then
		UITheme.pop(row.Icon, 0.78, 0.3)
		row.Pending += m.Drip
		Currency.Gained:Fire(row.Def.Attr, m.Drip)
		m.Drip, m.DripAt = 0, now
		floatGain(row)
	end
end

local function bind(row)
	local lp = Players.LocalPlayer
	local runs = row.Def.Attr == "Stardust"
	local function read()
		local v = tonumber(lp:GetAttribute(row.Def.Attr)) or 0
		if v ~= v then
			v = 0
		end
		-- first value, or the profile is still loading: show it plainly (no "+12K" float on join)
		if row.Value == nil or lp:GetAttribute("DataLoaded") ~= true then
			row.Value = v
			if runs then
				money.Has, money.Shown, money.Digits = v, v, math.huge -- (the first number is no news)
				row.Label.Text = cash(v)
				return
			end
			UITheme.animate(row.Label, 0, function() end)
			row.Label.Text = (row.Def.Prefix or "") .. UITheme.fmtShort(v, true)
			return
		end
		local old = row.Value
		if v == old then
			return
		end
		row.Value = v
		if runs then
			local pen = tonumber(lp:GetAttribute("PenPerSec")) or 0
			money.Has, money.At, money.Falls = v, os.clock(), money.Falls or v < old
			if v > old and v - old <= 3 * pen + 1 then -- the pen's second (a hitch of the server pays up to three)
				money.Drip += v - old
				return
			end
		else
			UITheme.countTo(row.Label, old, v, 0.6, { Prefix = row.Def.Prefix, Format = function(n)
				return UITheme.fmtShort(n, true) -- always "2.0M": it jumped between "2M" and "2.0M" with every gain
			end })
		end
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
	if runs then
		RunService.Heartbeat:Connect(function(dt)
			stepMoney(row, dt)
		end)
	end
	-- Day 16: the row's "x2" tag
	if not row.Pill then
		return
	end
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

-- parent = the HUD ScreenGui, onFriends = a tap on the friend boost. Returns the cluster frame (HUDController positions it with Currency.Layout).
function Currency.Mount(parent, onFriends)
	if cluster and cluster.Parent then
		return cluster
	end
	cluster = UITheme.cluster(parent, "Currency", Vector2.new(0, 1), "pinned to the bottom-left safe corner", 2)
	-- Day 16: the Luck row on top (white, no attribute of its own here); Layout places every row
	local lf, li, ll = UITheme.iconLabel(cluster, "icon_luck", { Name = "Luck", Ratio = ROW_W / ROW_H, IconScale = 1.22, Text = "x1", Glow = true, Stroke = 0.16, ZIndex = 3 })
	luck = { Frame = lf, Icon = li, Label = ll }
	trail(lf, ll, TRAIL)
	local ff, fi, fl = UITheme.iconLabel(cluster, "icon_friends", { Name = "Friends", Ratio = ROW_W / ROW_H, IconScale = 1.22, Text = "Friends x1", Glow = true, Stroke = 0.16, ZIndex = 3 })
	local plus = UITheme.pill(ff, { Name = "Invite", Kind = "LimeTSR", Size = UDim2.fromScale(ROW_H / ROW_W * 0.72, 0.72), Text = "+", Corner = 0.35, Stroke = 0.08, Gloss = false, LabelSize = UDim2.fromScale(0.9, 1.1), TextStroke = 0.12, ZIndex = 4 })
	plus:SetAttribute("Trail", true)
	friends = { Frame = ff, Icon = fi, Label = fl }
	trail(ff, fl, TRAIL)
	local hit = Instance.new("TextButton")
	hit.Name, hit.Text, hit.BackgroundTransparency, hit.AutoButtonColor = "Hit", "", 1, false
	hit.AnchorPoint, hit.Position, hit.Size, hit.ZIndex = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1.15), 9
	hit.Selectable = false
	hit.Parent = ff
	friends.Hit = hit
	hit.Activated:Connect(function()
		UITheme.pop(plus, 0.8, 0.25)
		onFriends()
	end)
	for i, def in ROWS do
		local f, icon, label = UITheme.iconLabel(cluster, def.Icon, {
			Name = def.Attr,
			Ratio = ROW_W / ROW_H,
			IconScale = 1.22, -- UI-01: Tap Simulator REBORN's icons stand taller than its numbers (was 0.95)
			Text = "0",
			Color = def.Color,
			Glow = true,
			Stroke = 0.16,
			ZIndex = 3,
		})
		-- Day 16: Snipe's tag (gold with the gift pass), shown by bind. Label 0.92 tall:
		-- on a 20:9 phone that is ~13 px, over the 12 px text floor
		local pill = nil
		if def.Pill then
			pill = UITheme.pill(f, { Name = "Mult", Kind = def.Kind, Size = UDim2.fromScale(PILL_W / ROW_W, 0.62), Text = "", Corner = 0.35, Stroke = 0.08, Gloss = false, LabelSize = UDim2.fromScale(0.9, 0.92), TextStroke = 0.12, ZIndex = 4, Visible = false })
			pill:SetAttribute("Trail", true)
		end
		local row = { Def = def, Frame = f, Icon = icon, Label = label, Pill = pill, Value = nil, Pending = 0, LastFloat = 0, Fit = trail(f, label, TRAIL) }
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
-- Rows Stardust, Luck, Wing Power, friends top to bottom; noLuck (flight) keeps the money and the power.
function Currency.Layout(mt, x, y, anchor, noLuck)
	if not cluster then
		return 0
	end
	local k = if mt.Touch then math.min(mt.Soft, 1.3) else 1
	local list = if noLuck then { rows[2], rows[1] } else { rows[2], luck, rows[1], friends }
	luck.Frame.Visible, friends.Frame.Visible = not noLuck, not noLuck
	local high = if mt.Touch then math.max(1.15, UITheme.TOUCH_PX / (ROW_H * k * mt.H)) else 1.15 -- a thumb's height; the rows over it take no taps
	friends.Hit.Size, friends.Hit.Position = UDim2.fromScale(1, high), UDim2.fromScale(0.5, high / 2) -- from its own top edge down
	local total = #list * (ROW_H + GAP) - GAP
	for i, r in list do
		UITheme.placeU(r.Frame, ROW_W, total, ROW_W / 2, (i - 1) * (ROW_H + GAP) + ROW_H / 2, ROW_W, ROW_H)
	end
	cluster.AnchorPoint = anchor or Vector2.new(0, 1)
	cluster.Size = UDim2.fromScale(ROW_W * k, total * k)
	cluster.Position = UDim2.fromScale(x, y)
	return total * k -- height in layout units (gui height fractions)
end

function Currency.Frame()
	return cluster
end

-- where its longest row ends, in layout units from its left edge: a tag after the words can stand out of the row
function Currency.Wide()
	local far = 1
	for _, r in { luck, friends, table.unpack(rows) } do
		for _, c in if r.Frame.Visible then r.Frame:GetChildren() else {} do
			if c:IsA("GuiObject") and c.Visible and c:GetAttribute("Trail") == true then
				far = math.max(far, c.Position.X.Scale + c.Size.X.Scale / 2)
			end
		end
	end
	return far * cluster.Size.X.Scale
end

-- Day 16: the Luck row's value label, HUDController writes it
function Currency.Luck()
	return luck and luck.Label
end

-- the friend boost, a share (0.15 = one friend)
function Currency.Friends(share)
	local text = string.format("Friends x%g", 1 + share)
	if friends and friends.Label.Text ~= text then
		friends.Label.Text = text
		UITheme.pop(friends.Icon, 0.78, 0.3)
	end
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
