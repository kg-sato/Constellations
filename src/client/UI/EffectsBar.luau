--!nocheck
-- EffectsBar (owner, 2027-01-01: "There really isnt a intuitive way showing that you have choose all 3 on the next roll and no way to
-- disable. Make a vertical bar on the top for 1 time use effects and timed ones and have that there. Make it so that clicking on a effect
-- pauses it, only works for non event consumables."): what the player himself has on, one disc under the other in a standing capsule of the
-- boost pill's glass, at the right of the screen's top. Each disc has its picture, what it gives over its foot and under it the time left,
-- or when it is used. The ones he owns (ShopConfig.Pausable) are at the top: a click pauses one (grey, a pause sign, its time stands
-- still), the next click lets it run on. The pill keeps what belongs to the server.
-- HUDController says what he has (Set), where the bar may stand (Layout), and opens the card of an effect under the mouse or finger.
local TweenService = game:GetService("TweenService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local EffectsBar = {}

-- top to bottom, the ones he can pause first; the picture of each
local ORDER = { "SaveAll", "Luck", "Training", "Money", "Potion", "Airship", "Gust", "Daily" }
local ICON = { SaveAll = "icon_save3", Luck = "icon_potion", Training = "icon_wingpower", Money = "icon_cash_stack", Potion = "icon_olympus", Airship = "icon_ship_sails", Gust = "icon_luck", Daily = "icon_daily" }
local BARE = { SaveAll = true, Potion = true, Airship = true } -- used once: no ring that runs down, the picture is larger instead
local DISC, TOUCH_DISC = 0.06, 36 -- layout units; on a phone at least this many px: its disc, its value and its time are what a finger hits
local WIDE, FOOT, LINE, PAD, GAP = 1.66, 1.19, 0.38, 0.16, 0.12 -- shares of the disc: the capsule's width, where the words begin, a line of them, the capsule's edge, between two effects
local GREY, GREY_TEXT = Color3.fromRGB(150, 152, 168), Color3.fromRGB(190, 192, 204)
local SEEN = 0.6 -- s the bar stands before him until a used one leaves it

local bar = { Cells = {}, Since = nil }

-- o: Disc(parent, icon, z, timed) and Tip(frame, icon), HUDController's; Toggle(key, on); Changed(), when one has left
function EffectsBar.Mount(parent, o)
	bar.O = o
	local g = UITheme.cluster(parent, "Effects", Vector2.new(1, 0), "pinned to the right of the screen's top", 3, "fade")
	local inner = UITheme.frame(g, { Name = "Capsule", Color = o.Color, Transparency = 0.2, ZIndex = 3, Visible = false })
	bar.Round = UITheme.corner(inner, 0.3)
	UITheme.outline(inner, { Dark = UITheme.Look.Edge, LightAlpha = 0.32 })
	g.Size = UDim2.new()
	bar.Group, bar.Inner = g, inner
	for _, id in ORDER do
		local b = Instance.new("TextButton")
		b.Name, b.Text, b.AutoButtonColor, b.BackgroundTransparency, b.AnchorPoint, b.ZIndex, b.Visible = id, "", false, 1, Vector2.new(0.5, 0.5), 4, false
		b.Parent = inner
		local disc = o.Disc(b, ICON[id], 4, not BARE[id])
		disc.Label.Position = UDim2.fromScale(0.5, 0.98) -- under the picture, which is larger than in the pill
		if not BARE[id] then
			disc.Icon.Size = UDim2.fromScale(0.76, 0.76)
		end
		local cell = { Button = b, Icon = ICON[id], Disc = disc, Picture = disc.Icon:FindFirstChild("Image") }
		cell.When = UITheme.label(b, { Name = "When", Text = "", ZIndex = 9, Glow = true })
		cell.Count = UITheme.label(disc.Frame, { Name = "Count", Text = "", Color = UITheme.Colors.Gold, Size = UDim2.fromScale(0.7, 0.44), Position = UDim2.fromScale(0.94, 0.12), ZIndex = 10, Glow = true })
		local sign = UITheme.frame(disc.Frame, { Name = "Pause", Color = Color3.fromRGB(24, 24, 32), Transparency = 0.7, Size = UDim2.fromScale(0.84, 0.84), ZIndex = 8, Visible = false })
		UITheme.corner(sign, 0.5)
		for _, x in { 0.37, 0.63 } do
			UITheme.corner(UITheme.frame(sign, { Name = "Line", Color = Color3.new(1, 1, 1), Size = UDim2.fromScale(0.13, 0.44), Position = UDim2.fromScale(x, 0.46), ZIndex = 9 }), 0.4)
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
			if data and data.Key and not cell.Going then
				UITheme.sfx("click")
				UITheme.pop(b, 0.84, 0.25)
				o.Toggle(data.Key, data.Paused == true)
			end
		end)
	end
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
	if not (sc and b.Visible and bar.Group.Visible) or UITheme.Motion and UITheme.Motion.reduced then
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

-- want = id -> { Value, When, Left (s) or nil, Color, Key (the save field a click pauses) or nil, Paused, Count, Once }. seen = the bar is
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
		disc.Label.Text, cell.When.Text = data.Value, data.When
		cell.Count.Text = if data.Once and data.Count > 1 then "x" .. data.Count else ""
		disc.Tint(if paused then GREY else data.Color)
		disc.Gauge((data.Left or 1) / cell.Max)
		disc.Label.TextColor3 = if paused then GREY_TEXT else Color3.new(1, 1, 1)
		cell.When.TextColor3 = disc.Label.TextColor3
		if cell.Picture then
			cell.Picture.ImageColor3 = if paused then GREY else Color3.new(1, 1, 1)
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

-- right, top and foot: the place it may take (shares of the gui). More than fits goes into a second column at its left. only = the one
-- effect that counts here (the Wind Tunnel). Returns its left edge, or nil when nothing stands in it
function EffectsBar.Layout(mt, right, top, foot, only)
	bar.Touch = mt.Touch
	local d = math.max(DISC, if mt.Touch then TOUCH_DISC / mt.H else 0)
	local w, pad = WIDE * d, PAD * d
	local list = {}
	for _, id in ORDER do
		local cell = bar.Cells[id]
		cell.Button.Visible = cell.Data ~= nil and (only == nil or only == id)
		if cell.Button.Visible then
			table.insert(list, { Cell = cell, H = (FOOT + LINE * (if cell.Data.Once then 2 else 1)) * d })
		end
	end
	bar.Inner.Visible = #list > 0
	if #list == 0 then
		bar.Group.Size = UDim2.new() -- what looks for room beside it finds nothing (Tutorial/ObjectiveBanner)
		return nil
	end
	local function fill(room) -- the columns when each may be so high, and how high the highest is
		local cols, y, tall = {}, math.huge, 0
		for _, at in list do
			if y + at.H > room then
				table.insert(cols, {})
				y = 0
			end
			at.Y = y
			table.insert(cols[#cols], at)
			tall = math.max(tall, y + at.H)
			y += at.H + GAP * d
		end
		return cols, tall
	end
	local cols, tall = fill(foot - top - 2 * pad)
	while true do -- as many columns as it takes, each about as high as the others
		local even, low = fill(tall - 0.001)
		if #even > #cols or low >= tall then
			break
		end
		cols, tall = even, low
	end
	fill(tall)
	local W, H, rim = #cols * w, tall + 2 * pad, math.max(0.005, 3 / mt.H) -- rim: the group it fades in clips
	local g, size = bar.Group, UDim2.fromScale(W + 2 * rim, H + 2 * rim)
	if g.Size ~= size and g.Size.X.Scale > 0 and not (UITheme.Motion and UITheme.Motion.reduced) then
		TweenService:Create(g, TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = size }):Play()
	else
		g.Size = size
	end
	g.Position = UDim2.fromScale(right + UITheme.ux(mt, rim), top - rim)
	UITheme.placeU(bar.Inner, W + 2 * rim, H + 2 * rim, W / 2 + rim, H / 2 + rim, W, H)
	bar.Round.CornerRadius = UDim.new(0.46 * d / math.min(W, H), 0)
	for n, col in cols do
		for _, at in col do
			local b = at.Cell.Button
			UITheme.placeU(b, W, H, W - (n - 0.5) * w, pad + at.Y + at.H / 2, w, at.H)
			UITheme.placeU(at.Cell.Disc.Frame, w, at.H, w / 2, d / 2, d, d)
			UITheme.placeU(at.Cell.When, w, at.H, w / 2, (at.H + FOOT * d) / 2, w - 0.1 * d, at.H - FOOT * d)
		end
	end
	return right - UITheme.ux(mt, W)
end

function EffectsBar.Group()
	return bar.Group
end

return EffectsBar
