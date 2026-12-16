--!nocheck
-- Sidebar (S5, Wave 1; Day 10 look): the menu buttons, each with its icon and a steady red "!" badge when something is
-- ready (one pop when it appears, never a loop). Wave 3: SetHidden(set) hides cells during the tutorial (TutorialClient
-- via HUDController.SetChromeHidden); the layout packs only the visible cells and cells that come back pop once (GDD 6A /
-- 6C HUD reveal).
-- Day 16 (owner: copy Snipe for Baddies' layout): three looks in three places. Shop and Index are Snipe's big grey
-- plates in one column at the left middle (CanvasGroup "Sidebar", so flight can fade it; touch: >= 46 px, top-left).
-- Pets is Snipe's gold backpack plate, mounted into HUDController's right column (o.Right). Wings, Gifts, Daily and
-- Settings are round minis in the Roblox top bar row like Snipe's top bar extras (CanvasGroup "Minis" in the
-- TopbarSafeInsets gui o.Top). Built once: the layout pass sizes them, so a touch switch needs no rebuild.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))

local Sidebar = {}

local ITEMS = {
	-- Day 14 (owner: "I still hate how the middle left icons look"): no tiles. A big icon with its name across its lower
	-- edge in white with a thick outline, like Snipe for Baddies' Shop and Index. Day 16: only Shop and Index keep the
	-- name; the gold plate and the minis are icons alone (Gifts no longer shows its countdown).
	Gifts = { Text = "Gifts", Icon = "icon_gift" },
	Shop = { Text = "Shop", Icon = "icon_shop" },
	Wings = { Text = "Wings", Icon = "icon_wings" },
	Pets = { Text = "Pets", Icon = "icon_pets" }, -- Fluent 3D backpack, as Snipe's gold plate
	Index = { Text = "Index", Icon = "icon_index" },
	Daily = { Text = "Daily", Icon = "icon_daily" },
	Settings = { Text = "Settings", Icon = "icon_settings", Fallback = { Glyph = "⚙", Kind = "Slate" } },
}
local BIG = { "Shop", "Index" } -- the left column, top to bottom
local MINI = { "Wings", "Gifts", "Daily", "Settings" } -- the top bar row, left to right
local ORDER = { "Shop", "Index", "Pets", "Wings", "Gifts", "Daily", "Settings" } -- Wave pops them in this order

-- cell geometry in layout units (gui height fractions).
-- Day 15 (owner, side by side with Snipe for Baddies: "ours looks really poor"): Snipe's Shop / Index buttons are about
-- 0.13 of the screen height on a solid dark plate, ours were 0.086 and bare, so the cells grow and get Snipe's plate.
-- Day 16: Snipe's measures (A_541): plate 0.13, gap 0.015; touch plates stay >= TOUCH_PX. RIM / RIM_TOP: room inside the
-- CanvasGroup (it clips) for the label, the badge and the icon poking over the top edge.
local SIZE, GAP = 0.13, 0.0154
local RIM, RIM_TOP = 0.012, 0.02
local PLATE = { Color3.fromRGB(104, 108, 122), Color3.fromRGB(46, 48, 58) } -- Snipe's plate: light grey top, near-black foot
local GOLD = { Color3.fromRGB(250, 222, 96), Color3.fromRGB(247, 174, 36) } -- Day 16: Snipe's backpack plate
local DISC = Color3.fromRGB(18, 18, 22) -- Day 16: Snipe's black top bar discs
local MINI_H = 0.8 -- Day 16: a mini is this share of the top bar's height (touch: >= TOUCH_PX while the bar allows it)

local group = nil -- CanvasGroup "Sidebar": the Shop / Index column
local minis = nil -- CanvasGroup "Minis" in the top bar gui
local minisMt = nil -- last metrics of the top bar gui
local touch = false
local cells = {} -- name -> { Cell, Button, Badge }
local hidden = {} -- name -> true while the tutorial keeps the cell away
local opts = {}

-- look: "big" (grey plate, icon over its top, name across its foot), "gold" (the Pets plate) or "mini" (a round disc)
local function makeButton(name, parent, look)
	local item = ITEMS[name]
	local cell = UITheme.frame(parent, { Name = name .. "Cell", Transparency = 1, ZIndex = 2 })
	local b = UITheme.candyButton(cell, { Name = name, Text = item.Text, Plain = true, Size = UDim2.fromScale(1, 1), TextStroke = 0.2, ZIndex = 3 })
	-- Day 15: Snipe's plate, a solid dark grey rounded square with a black rim; the icon pokes out over its top edge and
	-- the name sits across its bottom edge. A child of the button, so it squashes with the press.
	local plate = UITheme.frame(b, { Name = "Plate", Size = UDim2.fromScale(1, 1), ZIndex = b.ZIndex, Color = if look == "mini" then DISC else nil })
	local label = b:FindFirstChild("Label")
	if look == "big" then
		UITheme.gradient(plate, PLATE, 90)
		UITheme.corner(plate, 0.24)
		UITheme.stroke(plate, 0.05, nil, Enum.ApplyStrokeMode.Border)
		UITheme.gloss(plate, 0.1)
		UITheme.icon(b, item.Icon, { Name = "Icon", Size = UDim2.fromScale(1.02, 1.02), Position = UDim2.fromScale(0.5, 0.38), ZIndex = b.ZIndex + 1, Fallback = item.Fallback })
		if label then
			label.Size = UDim2.fromScale(1.12, 0.36)
			label.Position = UDim2.fromScale(0.5, 0.86)
			label.ZIndex = b.ZIndex + 6
		end
	else
		-- Day 16: Snipe's backpack plate and its top bar discs carry the icon alone, no name
		local gold = look == "gold"
		if gold then
			UITheme.gradient(plate, GOLD, 90)
		end
		UITheme.corner(plate, if gold then 0.24 else 0.5)
		UITheme.stroke(plate, 0.05, nil, Enum.ApplyStrokeMode.Border)
		if gold then
			UITheme.gloss(plate, 0.1)
		end
		local s = if gold then 0.7 else 0.66
		UITheme.icon(b, item.Icon, { Name = "Icon", Size = UDim2.fromScale(s, s), ZIndex = b.ZIndex + 1, Fallback = item.Fallback })
		if label then
			label:Destroy()
		end
	end
	local badge = UITheme.badge(b, { Size = UDim2.fromScale(0.3, 0.3), Position = UDim2.fromScale(0.88, 0.12), ZIndex = b.ZIndex + 8 })
	b.Activated:Connect(function()
		if opts.OnOpen then
			opts.OnOpen(name)
		end
	end)
	cells[name] = { Cell = cell, Button = b, Badge = badge }
	return cell
end

-- names of the visible cells, in display order
local function visibleNames(list)
	local out = {}
	for _, name in list do
		if cells[name] and not hidden[name] then
			table.insert(out, name)
		end
	end
	return out
end

-- the top bar row (layout units of the top bar gui = shares of the bar's height): the visible minis left to right from
-- the gui's left edge, where Roblox's own buttons end
local function layoutMinis(mt)
	minisMt = mt or minisMt
	if not (minis and minisMt) then
		return
	end
	local s = if minisMt.Touch then math.min(1, math.max(MINI_H, UITheme.TOUCH_PX / minisMt.H)) else MINI_H
	local g, m = s * 0.2, (1 - s) / 2
	local names = visibleNames(MINI)
	local cw = math.max(0.01, 2 * m + #names * s + math.max(0, #names - 1) * g)
	for i, name in names do
		UITheme.placeU(cells[name].Cell, cw, 1, m + s / 2 + (i - 1) * (s + g), 0.5, s, s)
	end
	minis.Size = UDim2.fromScale(cw, 1)
	minis.Position = UDim2.fromScale(0, 0.5)
end

-- o: { OnOpen = fn(name), Right = the right column frame (gets the Pets plate), Top = the top bar ScreenGui (minis) }
function Sidebar.Mount(parent, o)
	if group and group.Parent then
		return group
	end
	opts = o or {}
	group = UITheme.cluster(parent, "Sidebar", Vector2.new(0, 0), "pinned to the left safe edge", 3, true)
	for _, name in BIG do
		makeButton(name, group, "big")
	end
	if opts.Right then
		makeButton("Pets", opts.Right, "gold")
	end
	if opts.Top then
		minis = UITheme.cluster(opts.Top, "Minis", Vector2.new(0, 0.5), "pinned to the left end of the top bar row", 3, true)
		for _, name in MINI do
			makeButton(name, minis, "mini")
		end
		UITheme.watchLayout(opts.Top, layoutMinis)
	end
	return group
end

-- layout pass (HUDController): the Shop / Index column, the plates' left edge at gui x; touch: its top at gui y,
-- desktop: its middle. Returns the column's height and width in layout units (gui height fractions; 0, 0 when every
-- plate is hidden).
function Sidebar.Layout(mt, x, y)
	if not group then
		return 0, 0
	end
	touch = mt.Touch
	local s = if touch then math.max(SIZE, UITheme.TOUCH_PX / mt.H) else SIZE
	-- Day 16: on a phone the 46 px plates touched, and Index's book (it pokes over its plate's top) sat on Shop's name
	local g = if touch then math.max(GAP * s / SIZE, 0.2 * s) else GAP * s / SIZE
	local names = visibleNames(BIG)
	local h = #names * s + math.max(0, #names - 1) * g
	local cw, ch = 2 * RIM + s, RIM_TOP + h + RIM
	for i, name in names do
		UITheme.placeU(cells[name].Cell, cw, ch, RIM + s / 2, RIM_TOP + s / 2 + (i - 1) * (s + g), s, s)
	end
	group.Size = UDim2.fromScale(cw, ch)
	group.Position = UDim2.fromScale(x - UITheme.ux(mt, RIM), (if touch then y else y - h / 2) - RIM_TOP)
	return h, if #names > 0 then s else 0
end

-- a button's label (only the Shop / Index plates still draw one)
function Sidebar.SetText(name, text)
	local c = cells[name]
	local label = c and c.Button:FindFirstChild("Label")
	if label and label.Text ~= text then
		label.Text = text
	end
end

function Sidebar.SetBadge(name, on)
	local c = cells[name]
	if c then
		UITheme.setBadge(c.Badge, on)
	end
end

-- set = { [name] = true } cells to keep hidden (nil / {} shows all). pop = cells that come back pop once. The caller
-- re-runs the layout pass afterwards (HUDController.SetChromeHidden); the top bar row re-packs here.
function Sidebar.SetHidden(set, pop)
	set = set or {}
	for name, c in cells do
		local was, now = hidden[name] == true, set[name] == true
		c.Cell.Visible = not now
		if was and not now and pop then
			UITheme.pop(c.Button, 0.4, 0.35)
		end
	end
	hidden = table.clone(set)
	layoutMinis()
end

-- Day 5: the visible buttons pop one after another (HUDController calls it when the hub HUD comes back after a run)
function Sidebar.Wave()
	if not group then
		return
	end
	local i = 0
	for _, name in ORDER do
		local c = cells[name]
		if c and not hidden[name] then
			local b = c.Button
			task.delay(i * 0.045, function()
				if b.Parent and b:GetAttribute("State") ~= "pressed" and b:GetAttribute("State") ~= "hover" then
					UITheme.pop(b, 0.6, 0.3)
				end
			end)
			i += 1
		end
	end
end

function Sidebar.Group()
	return group
end

-- Day 16: a button's cell frame (HUDController places the Pets plate in its right column)
function Sidebar.Cell(name)
	local c = cells[name]
	return c and c.Cell
end

-- Day 16: the top bar row's CanvasGroup (HUDController fades it with the chrome and hides it under windows)
function Sidebar.Minis()
	return minis
end

function Sidebar.IsTouch()
	return touch
end

return Sidebar
