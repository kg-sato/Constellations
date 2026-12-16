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
	-- Day 14 (owner: "I still hate how the middle left icons look"): no tiles. A big icon with its name across its lower
	-- edge in white with a thick outline, like Snipe for Baddies' Shop and Index. The gifts button shows its countdown.
	{ Name = "Gifts", Text = "Gifts", Icon = "icon_gift" },
	{ Name = "Shop", Text = "Shop", Icon = "icon_shop" },
	{ Name = "Wings", Text = "Wings", Icon = "icon_wings" },
	{ Name = "Pets", Text = "Pets", Icon = "icon_pets" },
	{ Name = "Index", Text = "Index", Icon = "icon_index" },
	{ Name = "Daily", Text = "Daily", Icon = "icon_daily" },
	{ Name = "Settings", Text = "Settings", Icon = "icon_settings", Fallback = { Glyph = "⚙", Kind = "Slate" } },
}
local ORDER = { "Gifts", "Shop", "Wings", "Pets", "Index", "Daily", "Settings" }

-- cell geometry in layout units (gui height fractions); touch multiplies by M (0.075 u: 0.07 measured 43 px on 20:9).
-- Day 14: plate-less icons read smaller than tiles, so the desktop cell grows 0.066 -> 0.086 with a tight gap.
-- Day 15 (owner, side by side with Snipe for Baddies: "ours looks really poor"): Snipe's Shop / Index buttons are about
-- 0.13 of the screen height on a solid dark plate, ours were 0.086 and bare, so the cells grow and get Snipe's plate.
local TILE, TILE_GAP = 0.08, 0.012
local DESK_TILE, DESK_GAP = 0.124, 0.014
local PAD = 0.01
local PLATE = { Color3.fromRGB(104, 108, 122), Color3.fromRGB(46, 48, 58) } -- Snipe's plate: light grey top, near-black foot

local group = nil
local touch = false
local cells = {} -- name -> { Cell, Button, Badge }
local badgeOn = {} -- name -> bool, survives a rebuild
local hidden = {} -- name -> true while the tutorial keeps the cell away
local opts = {}

local function makeButton(item, parent)
	local cell = UITheme.frame(parent, { Name = item.Name .. "Cell", Transparency = 1, ZIndex = 2 })
	local b = UITheme.candyButton(cell, { Name = item.Name, Text = item.Text, Plain = true, Size = UDim2.fromScale(1, 1), TextStroke = 0.2, ZIndex = 3 })
	-- Day 15: Snipe's plate, a solid dark grey rounded square with a black rim; the icon pokes out over its top edge and
	-- the name sits across its bottom edge. A child of the button, so it squashes with the press.
	local plate = UITheme.frame(b, { Name = "Plate", Size = UDim2.fromScale(1, 1), ZIndex = b.ZIndex })
	UITheme.gradient(plate, PLATE, 90)
	UITheme.corner(plate, 0.24)
	UITheme.stroke(plate, 0.05, nil, Enum.ApplyStrokeMode.Border)
	UITheme.gloss(plate, 0.1)
	local icon = UITheme.icon(b, item.Icon, { Name = "Icon", Size = UDim2.fromScale(1.02, 1.02), Position = UDim2.fromScale(0.5, 0.38), ZIndex = b.ZIndex + 1, Fallback = item.Fallback })
	local label = b:FindFirstChild("Label")
	if label then
		label.Size = UDim2.fromScale(1.12, 0.36)
		label.Position = UDim2.fromScale(0.5, 0.86)
		label.ZIndex = b.ZIndex + 6
		if touch and item.Name == "Settings" then -- "SETTINGS" cannot fit a 43 px phone tile at the 12 px minimum: the gear says it
			label.Visible = false
			icon.Size, icon.Position = UDim2.fromScale(0.74, 0.74), UDim2.fromScale(0.5, 0.5)
		end
	end
	local badge = UITheme.badge(b, { Size = UDim2.fromScale(0.3, 0.3), Position = UDim2.fromScale(0.88, 0.12), ZIndex = b.ZIndex + 8 })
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
	local rows = math.max(1, math.ceil(#names / cols))
	local cw, ch = p * 2.2 + cols * s + (cols - 1) * g, p * 2 + rows * s + (rows - 1) * g
	for i, name in names do
		local col, rowi = (i - 1) % cols, (i - 1) // cols
		UITheme.placeU(cells[name].Cell, cw, ch, p + s / 2 + col * (s + g), p + s / 2 + rowi * (s + g), s, s)
	end
	group.AnchorPoint = if touch then Vector2.new(0, 0) else Vector2.new(0, 0.5)
	group.Size = UDim2.fromScale(cw, ch)
	group.Position = UDim2.fromScale(x, y)
	return ch
end

-- a button's label ("2:31" / "OPEN!")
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
