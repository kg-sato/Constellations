--!nocheck
-- Sidebar (S5, Wave 1; Day 10 look): left-edge grid of equal dark see-through square tiles for Wings, Pets, Index,
-- Shop, Daily and Settings, each with its icon, its label inside the tile and a steady red "!" badge when something is
-- ready (one pop when it appears, never a loop). Desktop: 2 columns; touch: 3 x 2 (>= 46 px, sized from the short screen side
-- through metrics M). HUDController places the
-- block inside the safe area (touch: above the thumbstick zone). The children are rebuilt whenever the layout pass reports a different touch mode than
-- the one they were built for (Studio device emulation switches TouchEnabled after Mount). Lives in a CanvasGroup so flight can fade it out.
-- Wave 3: SetHidden(set) hides cells during the tutorial (TutorialClient via HUDController.SetChromeHidden); the
-- layout packs only the visible cells and cells that come back pop once (GDD 6A / 6C HUD reveal).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))

local Sidebar = {}

local ITEMS = {
	-- Day 12: the playtime gifts tile spans the whole block's width over the square tiles and shows the countdown
	-- Day 12 (owner: the dark see-through tiles looked muddy): each tile is its own candy colour, picked to stand off its icon
	{ Name = "Gifts", Text = "GIFTS", Icon = "icon_gift", Wide = true, Kind = "Purple" },
	{ Name = "Wings", Text = "WINGS", Icon = "icon_wings", Kind = "Orange" },
	{ Name = "Pets", Text = "PETS", Icon = "icon_pets", Kind = "Sky" },
	{ Name = "Index", Text = "INDEX", Icon = "icon_index", Kind = "Lime" },
	{ Name = "Shop", Text = "SHOP", Icon = "icon_shop", Kind = "Pink" },
	{ Name = "Daily", Text = "DAILY", Icon = "icon_daily", Kind = "Gold" },
	{ Name = "Settings", Text = "SETTINGS", Icon = "glyph_gear", Kind = "Slate", Fallback = { Glyph = "⚙", Kind = "Slate" } },
}
local ORDER = { "Gifts", "Wings", "Pets", "Index", "Shop", "Daily", "Settings" }

-- tile geometry in layout units (gui height fractions); touch multiplies by M (0.075 u: 0.07 measured 43 px on 20:9).
-- 12-08 Tap Simulator REBORN pass: desktop tiles 0.1 -> 0.066 so the block keeps out of peripheral vision
local TILE, TILE_GAP = 0.075, 0.012
local DESK_TILE, DESK_GAP = 0.066, 0.011
local PAD = 0.01

local group = nil
local touch = false
local cells = {} -- name -> { Cell, Button, Badge }
local badgeOn = {} -- name -> bool, survives a rebuild
local hidden = {} -- name -> true while the tutorial keeps the cell away
local opts = {}

local function makeButton(item, parent)
	local cell = UITheme.frame(parent, { Name = item.Name .. "Cell", Transparency = 1, ZIndex = 2 })
	-- Day 10 (owner: equal sized buttons): six equal dark tiles; icon and label get the same boxes in each
	local b = UITheme.candyButton(cell, { Name = item.Name, Text = item.Text, Kind = item.Kind, Size = UDim2.fromScale(1, 1), Corner = 0.2, Stroke = 0.055, ZIndex = 3 })
	local wide = item.Wide == true
	local icon = UITheme.icon(b, item.Icon, { Name = "Icon", Size = UDim2.fromScale(if wide then 0.3 else 0.7, if wide then 0.86 else 0.56), Position = UDim2.fromScale(if wide then 0.18 else 0.5, if wide then 0.5 else 0.37), ZIndex = b.ZIndex + 4, Fallback = item.Fallback })
	local label = b:FindFirstChild("Label")
	if label then
		label.Size = UDim2.fromScale(if wide then 0.64 else 0.9, if wide then 0.56 else 0.26)
		label.Position = UDim2.fromScale(if wide then 0.64 else 0.5, if wide then 0.5 else 0.82)
		label.ZIndex = b.ZIndex + 6
		if touch and item.Name == "Settings" then -- "SETTINGS" cannot fit a 43 px phone tile at the 12 px minimum: the gear says it
			label.Visible = false
			icon.Size, icon.Position = UDim2.fromScale(0.74, 0.74), UDim2.fromScale(0.5, 0.5)
		end
	end
	local badge = UITheme.badge(b, { Size = UDim2.fromScale(0.34, 0.34), Position = UDim2.fromScale(0.92, 0.1), ZIndex = b.ZIndex + 4 })
	b.Activated:Connect(function()
		if opts.OnOpen then
			opts.OnOpen(item.Name)
		end
	end)
	cells[item.Name] = { Cell = cell, Button = b, Badge = badge }
	return cell
end

-- (re)build the buttons for one input mode inside the same CanvasGroup (GetChrome keeps its reference)
local function build(t)
	touch = t
	group:ClearAllChildren()
	table.clear(cells)
	for i, item in ITEMS do
		local cell = makeButton(item, group)
		cell.LayoutOrder = i
	end
	for name, on in badgeOn do
		local c = cells[name]
		if c and on then
			UITheme.setBadge(c.Badge, true)
		end
	end
	for name, c in cells do
		c.Cell.Visible = not hidden[name]
	end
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

-- o: { OnOpen = fn(name) }
function Sidebar.Mount(parent, o)
	if group and group.Parent then
		return group
	end
	opts = o or {}
	group = UITheme.cluster(parent, "Sidebar", Vector2.new(0, 0.5), "pinned to the left safe edge", 3, true)
	build(UserInputService.TouchEnabled)
	return group
end

-- layout pass (HUDController): returns the cluster height in layout units (gui height fractions). Touch: the block's
-- top-left corner sits at (x, y); desktop: its left-middle.
function Sidebar.Layout(mt, x, y)
	if not group then
		return 0
	end
	if mt.Touch ~= touch then
		build(mt.Touch)
	end
	-- touch: 3 columns from the top-left corner; desktop: 2 columns centred on the left edge
	local cols = if touch then 3 else 2
	local k = if touch then mt.M else 1
	local s, g, p = (if touch then TILE else DESK_TILE) * k, (if touch then TILE_GAP else DESK_GAP) * k, PAD * k
	local names = visibleNames(ORDER)
	local wideH = 0
	if names[1] == "Gifts" then -- the wide gifts tile is a row of its own on top
		table.remove(names, 1)
		wideH = s * 0.62 + g
	end
	local rows = math.max(1, math.ceil(#names / cols))
	local cw, ch = p * 2.2 + cols * s + (cols - 1) * g, p * 2 + wideH + rows * s + (rows - 1) * g
	if wideH > 0 then
		local fw = cols * s + (cols - 1) * g
		UITheme.placeU(cells.Gifts.Cell, cw, ch, p + fw / 2, p + (wideH - g) / 2, fw, wideH - g)
	end
	for i, name in names do
		local col, rowi = (i - 1) % cols, (i - 1) // cols
		UITheme.placeU(cells[name].Cell, cw, ch, p + s / 2 + col * (s + g), p + wideH + s / 2 + rowi * (s + g), s, s)
	end
	group.AnchorPoint = if touch then Vector2.new(0, 0) else Vector2.new(0, 0.5)
	group.Size = UDim2.fromScale(cw, ch)
	group.Position = UDim2.fromScale(x, y)
	return ch
end

-- a tile's label ("GIFTS 2:31" / "OPEN!")
function Sidebar.SetText(name, text)
	local c = cells[name]
	local label = c and c.Button:FindFirstChild("Label")
	if label and label.Text ~= text then
		label.Text = text
	end
end

function Sidebar.SetBadge(name, on)
	badgeOn[name] = on == true
	local c = cells[name]
	if c then
		UITheme.setBadge(c.Badge, on)
	end
end

-- set = { [name] = true } cells to keep hidden (nil / {} shows all). pop = cells that come back pop once. The caller
-- re-runs the layout pass afterwards (HUDController.SetChromeHidden).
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

function Sidebar.IsTouch()
	return touch
end

return Sidebar
