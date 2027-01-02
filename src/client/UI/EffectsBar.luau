--!nocheck
-- EffectsBar (owner, 2027-01-01: "There really isnt a intuitive way showing that you have choose all 3 on the next roll and no way to
-- disable ... Make it so that clicking on a effect pauses it, only works for non event consumables."): what the player himself has on. It stands
-- in the boost pill at the top, after the server's events (owner, the same day: "when i meant a vertical bar for the abilities / effects that
-- you could pause i still meant in the top island just it has a literal vertical pipe like thing | that splits between them"): a thin upright
-- line before each effect, then its picture, what it gives and the time left. The ones he owns (ShopConfig.Pausable) come first: a click pauses
-- one (grey, a pause sign, its time stands still), the next click lets it run on.
-- One row, always: where they get too wide each becomes a small disc with its value and time on it, and what still does not fit waits behind
-- a "+3" that opens the rest under the pill.
-- HUDController says what he has (Set), how much room there is (Fit, Place), and opens the card of an effect under the mouse or finger.
local TweenService = game:GetService("TweenService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local EffectsBar = {}

-- left to right, the ones he can pause first; the picture of each
local ORDER = { "SaveAll", "Luck", "Training", "Money", "Potion", "Airship", "Gust", "Daily" }
local ICON = { SaveAll = "icon_save3", Luck = "icon_potion", Training = "icon_wingpower", Money = "icon_cash_stack", Potion = "icon_olympus", Airship = "icon_ship_sails", Gust = "icon_luck", Daily = "icon_daily" }
local BARE = { SaveAll = true, Potion = true, Airship = true } -- used once: no ring that runs down, the picture is larger instead
-- shares of a disc: the words beside it, a small effect (value and time on the disc), the line's room, the line, the "+3"
local WORDS, SMALL, SPLIT, LINE, MORE = 1.3, 1.2, 0.34, 0.05, 1
local TOUCH = 45 -- px a finger's target is high at least (44, and a hair for the rounding of two frames in one another)
local OPEN = 8 -- s the rest stays open
local GREY, GREY_TEXT, WHITE = Color3.fromRGB(150, 152, 168), Color3.fromRGB(190, 192, 204), Color3.new(1, 1, 1)
local SEEN = 0.6 -- s the bar stands before him until a used one leaves it

local bar = { Cells = {}, Since = nil, Lines = {}, Plan = nil, Open = false }

-- pill: the boost pill's glass; over: what the opened rest hangs in. o: Color, Disc(parent, icon, z, timed) and Tip(frame, icon), HUDController's;
-- Toggle(key, on); Changed(), when one has left or the rest opens
function EffectsBar.Mount(pill, over, o)
	bar.O, bar.Pill = o, pill
	local function button(name, parent)
		local b = Instance.new("TextButton")
		b.Name, b.Text, b.AutoButtonColor, b.BackgroundTransparency, b.AnchorPoint, b.ZIndex, b.Visible = name, "", false, 1, Vector2.new(0.5, 0.5), 4, false
		b.Parent = parent
		return b
	end
	for _, id in ORDER do
		local b = button(id, pill)
		local disc = o.Disc(b, ICON[id], 4, not BARE[id])
		if not BARE[id] then
			disc.Icon.Size = UDim2.fromScale(0.76, 0.76)
		end
		local cell = { Button = b, Icon = ICON[id], Disc = disc, Picture = disc.Icon:FindFirstChild("Image") }
		cell.Value = UITheme.label(b, { Name = "Value", Text = "", ZIndex = 9, Glow = true })
		cell.When = UITheme.label(b, { Name = "When", Text = "", ZIndex = 9, Glow = true })
		local sign = UITheme.frame(disc.Frame, { Name = "Pause", Color = Color3.fromRGB(24, 24, 32), Transparency = 0.7, Size = UDim2.fromScale(0.84, 0.84), ZIndex = 8, Visible = false })
		UITheme.corner(sign, 0.5)
		for _, x in { 0.37, 0.63 } do
			UITheme.corner(UITheme.frame(sign, { Name = "Line", Color = WHITE, Size = UDim2.fromScale(0.13, 0.44), Position = UDim2.fromScale(x, 0.46), ZIndex = 9 }), 0.4)
		end
		cell.Sign = sign
		bar.Cells[id] = cell
		o.Tip(b, disc.Icon)
		local function look()
			sign.Visible = cell.Data ~= nil and (cell.Data.Paused == true or cell.Hover == true)
		end
		cell.Look = look
		b.MouseEnter:Connect(function() -- what a click does; a finger has no hover
			cell.Hover = cell.Data ~= nil and cell.Data.Key ~= nil and not bar.Touch
			look()
		end)
		b.MouseLeave:Connect(function()
			cell.Hover = false
			look()
		end)
		b.Activated:Connect(function()
			local data = cell.Data
			bar.Shut = os.clock() + OPEN
			if data and data.Key and not cell.Going then
				UITheme.sfx("click")
				UITheme.pop(b, 0.84, 0.25)
				o.Toggle(data.Key, data.Paused == true)
			end
		end)
	end
	bar.More = button("More", pill)
	bar.Count = UITheme.label(bar.More, { Name = "Count", Text = "", Color = UITheme.Colors.Gold, Size = UDim2.fromScale(1, 0.56), ZIndex = 9, Glow = true })
	bar.More.Activated:Connect(function()
		UITheme.sfx("click")
		UITheme.pop(bar.More, 0.84, 0.25)
		bar.Open, bar.Shut = not bar.Open, os.clock() + OPEN
		o.Changed()
	end)
	bar.Rest = UITheme.frame(over, { Name = "RestOfEffects", Color = o.Color, Transparency = 0.12, Anchor = Vector2.new(0.5, 0), AnchorReason = "hangs under the boost pill", ZIndex = 5, Visible = false })
	bar.Rest.SizeConstraint = Enum.SizeConstraint.RelativeYY
	bar.Round = UITheme.corner(bar.Rest, 0.2)
	UITheme.outline(bar.Rest, { Dark = UITheme.Look.Edge, LightAlpha = 0.32 })
	return bar.Cells
end

-- it has been used, or its time is up: it swells and is gone
local function leave(cell)
	local b, mine = cell.Button, {}
	cell.Going = mine
	local function gone()
		cell.Going, cell.Data, cell.Max = nil, nil, nil
		b.Visible = false
	end
	local sc = b:FindFirstChild("PopScale")
	if not (sc and b.Visible and bar.Pill.Visible) or UITheme.Motion and UITheme.Motion.reduced then
		gone()
		return
	end
	local up = TweenService:Create(sc, TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = 1.22 })
	up.Completed:Connect(function()
		if cell.Going == mine then
			TweenService:Create(sc, TweenInfo.new(0.26, Enum.EasingStyle.Back, Enum.EasingDirection.In), { Scale = 0 }):Play()
			task.delay(0.28, function()
				if cell.Going == mine then
					gone()
					bar.O.Changed()
				end
			end)
		end
	end)
	up:Play()
end

-- want = id -> { Title, Value, When, Left (s) or nil, Color, Key (the save field a click pauses) or nil, Paused, Count, Once }. seen = the bar is
-- before his eyes now: what a landing has used goes only then, so that he sees it go
function EffectsBar.Set(want, seen)
	bar.Since = if seen then bar.Since or os.clock() else nil
	local calm = bar.Since ~= nil and os.clock() - bar.Since >= SEEN
	for _, id in ORDER do
		local cell, data, old = bar.Cells[id], want[id], bar.Cells[id].Data
		if cell.Going and data then
			cell.Going = nil -- a new one while the old one left
			UITheme.pop(cell.Button, 0.3, 0.45)
		end
		if old and not cell.Going and not calm and old.Once and ((data and data.Count or 0) < old.Count) then
			continue
		elseif not data then
			if old and not cell.Going then
				leave(cell)
			end
			continue
		end
		if not old or data.Once and data.Count ~= old.Count or data.Left and data.Left > old.Left + 5 then -- it came, or there is more of it
			UITheme.pop(cell.Button, 0.3, 0.45)
		end
		cell.Data = data
		local disc, paused = cell.Disc, data.Paused == true
		cell.Max = if data.Left then math.max(cell.Max or 0, data.Left) else 1
		disc.Label.Text, cell.When.Text = data.When, data.When
		cell.Value.Text = if EffectsBar.InRest(cell.Button) then data.Title else data.Value
		disc.Tint(if paused then GREY else data.Color)
		disc.Gauge((data.Left or 1) / cell.Max)
		for label, color in { [disc.Label] = WHITE, [cell.When] = WHITE, [cell.Value] = UITheme.Colors.Gold } do
			label.TextColor3 = if paused then GREY_TEXT else color
		end
		if cell.Picture then
			cell.Picture.ImageColor3 = if paused then GREY else WHITE
		end
		cell.Look()
	end
end

-- which effects stand in the bar, for HUDController's layout pass: it runs again when this changes
function EffectsBar.State()
	local key = ""
	for _, id in ORDER do
		if bar.Cells[id].Data then
			key ..= id .. ","
		end
	end
	return key
end

-- How they stand in a pill that still has `room` beside the events (layout units, d = a disc): all of them with words beside their picture, or as
-- small discs, or as many small ones as fit and the rest behind "+n". Returns the width they take, nil where not even one fits. first = no event
-- stands before them, so no line either. only = the one effect that counts here (the Wind Tunnel)
function EffectsBar.Fit(room, d, first, only)
	local list = {}
	for _, id in ORDER do
		if bar.Cells[id].Data and (only == nil or only == id) then
			table.insert(list, bar.Cells[id])
		end
	end
	local plan = { List = list, N = #list, First = first, D = d }
	bar.Plan = plan
	local function wide(n, each, more)
		return (n * each + math.max(0, n - (if first then 1 else 0)) * SPLIT + (if more then SPLIT + MORE else 0)) * d
	end
	plan.Each = 1 + WORDS
	if wide(#list, plan.Each) > room then
		plan.Each = SMALL
		while plan.N > 0 and wide(plan.N, SMALL, plan.N < #list) > room do
			plan.N -= 1
		end
		if plan.N == 0 then
			return nil
		end
	end
	return wide(plan.N, plan.Each, plan.N < #list)
end

-- puts them where Fit has planned them: x = where they begin in the pill (w wide and h high, all layout units)
function EffectsBar.Place(mt, x, w, h)
	local plan = bar.Plan
	local d = plan.D
	bar.Touch = mt.Touch
	local high = if mt.Touch then math.max(h, TOUCH / mt.H) else h
	local used = 0
	local function line()
		used += 1
		local l = bar.Lines[used]
		if not l then
			l = UITheme.frame(bar.Pill, { Name = "Split", Color = WHITE, Transparency = 0.35, ZIndex = 4 })
			bar.Lines[used] = l
		end
		l.Visible = true
		UITheme.placeU(l, w, h, x + SPLIT * d / 2, h / 2, math.max(LINE * d, 1.5 / mt.H), 0.62 * h)
		x += SPLIT * d
	end
	local function put(cell, parent, words, cw, ch, pw, ph, px, py) -- words: beside the picture, else on it
		local b, disc = cell.Button, cell.Disc
		b.Parent, b.Visible = parent, true
		UITheme.placeU(b, pw, ph, px, py, cw, ch)
		UITheme.placeU(disc.Frame, cw, ch, if words then d / 2 else cw / 2, ch / 2 - (if words then 0 else 0.0275 * d), d, d)
		disc.Label.Visible, cell.When.Visible = not words, words
		if words then
			local left, wide = 1.06 * d, cw - 1.06 * d
			UITheme.placeU(cell.Value, cw, ch, left + wide / 2, ch / 2 - 0.25 * d, wide, 0.5 * d)
			UITheme.placeU(cell.When, cw, ch, left + wide / 2, ch / 2 + 0.25 * d, wide, 0.42 * d)
		else
			UITheme.placeU(cell.Value, cw, ch, cw / 2 + 0.1 * d, ch / 2 - 0.36 * d, 1.1 * d, 0.42 * d)
		end
		cell.Value.Text = if parent == bar.Rest then cell.Data.Title else cell.Data.Value
	end
	for _, id in ORDER do
		bar.Cells[id].Button.Visible = false
	end
	for i = 1, plan.N do
		if i > 1 or not plan.First then
			line()
		end
		put(plan.List[i], bar.Pill, plan.Each > SMALL, plan.Each * d, high, w, h, x + plan.Each * d / 2, h / 2)
		x += plan.Each * d
	end
	local rest = #plan.List - plan.N
	bar.More.Visible = rest > 0
	if rest > 0 then
		line()
		bar.Count.Text = "+" .. rest
		UITheme.placeU(bar.More, w, h, x + MORE * d / 2, h / 2, (MORE + 0.3) * d, high)
	end
	for i = used + 1, #bar.Lines do
		bar.Lines[i].Visible = false
	end
	bar.Open = bar.Open and rest > 0
	bar.Rest.Visible = bar.Open
	if bar.Open then
		local each, rw, pad = math.max(1.2 * d, high), 4.6 * d, 0.25 * d
		local rh = rest * each + pad
		bar.Rest.Size = UDim2.fromScale(rw, rh)
		bar.Round.CornerRadius = UDim.new(0.3 * each / math.min(rw, rh), 0)
		for i = 1, rest do
			put(plan.List[plan.N + i], bar.Rest, true, rw - 2 * pad, each, rw, rh, rw / 2, pad / 2 + (i - 0.5) * each)
		end
	end
	return if bar.Open then bar.Rest else nil
end

-- true once the opened rest has stood long enough
function EffectsBar.Late()
	if bar.Open and os.clock() > bar.Shut then
		bar.Open = false
		return true
	end
	return false
end

function EffectsBar.Shut()
	bar.Open = false
end

function EffectsBar.InRest(frame) -- its name stands beside it: no card needed
	return bar.Rest ~= nil and frame.Parent == bar.Rest
end

return EffectsBar
