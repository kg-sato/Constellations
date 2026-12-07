--!nocheck
-- Sidebar (S5, Wave 1; Wave 2 sweep fixes): left-edge stack of candy buttons (master prompt 4.3, REF-182 / REF-177):
-- Shop (lime), Wings (purple), Index (sky), Pets (orange), Daily (pink) with a steady red "!" badge when something is
-- ready (one pop when it appears, never a loop). Desktop: wide pills with icon + label, then "Dynamic HUD" and
-- "Auto-Skip" pill switches (REF-182 "Slow Mode") and a SETTINGS pill. Touch: 3 x 2 square tiles (>= 46 px, sized
-- from the short screen side through metrics M) and a MORE tile; HUDController places the block inside the safe area
-- above the thumbstick zone. The children are rebuilt whenever the layout pass reports a different touch mode than
-- the one they were built for (Studio device emulation switches TouchEnabled after Mount). The Settings modal holds
-- all four switches (HudMode, ReducedMotion, AutoSkip, MusicOn). Lives in a CanvasGroup so flight can fade it out.
-- Wave 3: SetHidden(set) hides cells during the tutorial (TutorialClient via HUDController.SetChromeHidden); the
-- layout packs only the visible cells and cells that come back pop once (GDD 6A / 6C HUD reveal).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))

local Sidebar = {}

local ITEMS = {
	{ Name = "Shop", Text = "SHOP", Kind = "Lime", Icon = "icon_shop" },
	{ Name = "Wings", Text = "WINGS", Kind = "Purple", Icon = "icon_wings" },
	{ Name = "Index", Text = "INDEX", Kind = "Sky", Icon = "icon_index" },
	{ Name = "Pets", Text = "PETS", Kind = "Orange", Icon = "icon_pets" },
	{ Name = "Daily", Text = "DAILY", Kind = "Pink", Icon = "icon_daily" },
}
local SETTINGS_ITEM = { Name = "Settings", Text = "MORE", Kind = "Slate", Icon = "glyph_gear", Fallback = { Glyph = "⚙", Kind = "Slate" } }
local SETTINGS_PILL = { Name = "Settings", Text = "SETTINGS", Kind = "Slate", Icon = "glyph_gear", Fallback = { Glyph = "⚙", Kind = "Slate" } }

-- every switch (Settings modal); Sidebar = also on the desktop sidebar
Sidebar.TOGGLES = {
	{ Key = "HudMode", Text = "Dynamic HUD", Sidebar = true },
	{ Key = "ReducedMotion", Text = "Reduced Motion" },
	{ Key = "AutoSkip", Text = "Auto-Skip", Sidebar = true },
	{ Key = "MusicOn", Text = "Music" },
}
local SIDE_TOGGLES = {}
for _, t in Sidebar.TOGGLES do
	if t.Sidebar then
		table.insert(SIDE_TOGGLES, t)
	end
end

-- desktop pill / touch tile geometry (layout units; touch multiplies by M)
local PILL_W, PILL_H, PILL_GAP = 0.2, 0.062, 0.012
local TOG_W, TOG_H, TOG_GAP = 0.2, 0.042, 0.01
local TILE, TILE_GAP = 0.075, 0.014
local PAD = 0.016

local group = nil
local touch = false
local cells = {} -- name -> { Cell, Button, Badge }
local toggleRows = {} -- key -> { Row, Set } (modal rows use "Modal<key>")
local badgeOn = {} -- name -> bool, survives a rebuild
local hidden = {} -- name -> true while the tutorial keeps the cell away
local opts = {}

local function makeButton(item, parent, wide)
	local cell = UITheme.frame(parent, { Name = item.Name .. "Cell", Transparency = 1, ZIndex = 2 })
	local b = UITheme.candyButton(cell, { Name = item.Name, Text = item.Text, Kind = item.Kind, Size = UDim2.fromScale(1, 1), Corner = if wide then 0.3 else 0.22, Stroke = if wide then 0.07 else 0.06, ZIndex = 3 })
	local label = b:FindFirstChild("Label")
	if wide then
		UITheme.icon(b, item.Icon, { Name = "Icon", Size = UDim2.fromScale(0.36, 1.18), Position = UDim2.fromScale(0.16, 0.48), ZIndex = b.ZIndex + 4, Fallback = item.Fallback })
		if label then
			label.Size = UDim2.fromScale(0.6, 0.62)
			label.Position = UDim2.fromScale(0.64, 0.5)
		end
	else
		UITheme.icon(b, item.Icon, { Name = "Icon", Size = UDim2.fromScale(1, 0.62), Position = UDim2.fromScale(0.5, 0.39), ZIndex = b.ZIndex + 4, Fallback = item.Fallback })
		if label then
			label.Size = UDim2.fromScale(0.94, 0.27)
			label.Position = UDim2.fromScale(0.5, 0.81)
			label.ZIndex = b.ZIndex + 6
		end
	end
	local badge = UITheme.badge(b, { Size = UDim2.fromScale(if wide then 0.4 else 0.34, if wide then 0.4 else 0.34), Position = if wide then UDim2.fromScale(0.97, 0.12) else UDim2.fromScale(0.92, 0.1), ZIndex = b.ZIndex + 4 })
	b.Activated:Connect(function()
		if opts.OnOpen then
			opts.OnOpen(item.Name)
		end
	end)
	cells[item.Name] = { Cell = cell, Button = b, Badge = badge }
	return cell
end

-- one "[switch] Label" row (REF-182 Slow Mode). sw = switch width as a fraction of the row. Returns (row, set)
local function toggleRow(parent, t, zIndex, sw)
	sw = sw or 0.42
	local row = UITheme.frame(parent, { Name = t.Key .. "Row", Transparency = 1, ZIndex = zIndex })
	local holder = UITheme.frame(row, { Name = "Holder", Transparency = 1, Size = UDim2.fromScale(sw, 1), Position = UDim2.fromScale(sw / 2, 0.5), ZIndex = zIndex + 1 })
	local _, set = UITheme.toggle(holder, {
		Name = "Switch",
		Size = UDim2.fromScale(1, 1),
		ZIndex = zIndex + 2,
		On = if opts.GetToggle then opts.GetToggle(t.Key) else false,
		OnChanged = function(on)
			if opts.OnToggle then
				opts.OnToggle(t.Key, on)
			end
		end,
	})
	local lw = 1 - sw - 0.03
	UITheme.label(row, { Name = "Text", Text = t.Text, Size = UDim2.fromScale(lw, 0.62), Position = UDim2.fromScale(1 - lw / 2, 0.5), XAlign = Enum.TextXAlignment.Left, ZIndex = zIndex + 2, Stroke = 0.1 })
	return row, set
end

-- (re)build the buttons for one input mode inside the same CanvasGroup (GetChrome keeps its reference)
local function build(t)
	touch = t
	group:ClearAllChildren()
	table.clear(cells)
	for key in toggleRows do
		if not string.match(key, "^Modal") then
			toggleRows[key] = nil
		end
	end
	local list = table.clone(ITEMS)
	table.insert(list, if touch then SETTINGS_ITEM else SETTINGS_PILL)
	for i, item in list do
		local cell = makeButton(item, group, not touch)
		cell.LayoutOrder = i
	end
	if not touch then
		for _, tg in SIDE_TOGGLES do
			local row, set = toggleRow(group, tg, 3)
			toggleRows[tg.Key] = { Row = row, Set = set }
		end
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

-- o: { OnOpen = fn(name), OnToggle = fn(key, on), GetToggle = fn(key) -> boolean }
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
	local cw, ch
	if touch then
		local k = mt.M
		local s, g, p = TILE * k, TILE_GAP * k, PAD * k
		cw, ch = p * 2.2 + 3 * s + 2 * g, p * 2 + 2 * s + g
		local names = visibleNames({ "Shop", "Wings", "Index", "Pets", "Daily", "Settings" })
		local rows = math.max(1, math.ceil(#names / 3))
		ch = p * 2 + rows * s + (rows - 1) * g
		for i, name in names do
			local col, rowi = (i - 1) % 3, (i - 1) // 3
			UITheme.placeU(cells[name].Cell, cw, ch, p + s / 2 + col * (s + g), p + s / 2 + rowi * (s + g), s, s)
		end
		group.AnchorPoint = Vector2.new(0, 0)
	else
		local itemNames = {}
		for _, item in ITEMS do
			table.insert(itemNames, item.Name)
		end
		local names = visibleNames(itemNames)
		local n = #names
		local nt = #SIDE_TOGGLES + 1 -- switches + the SETTINGS pill
		cw = PAD + PILL_W + 0.03
		ch = PAD + n * PILL_H + (n - 1) * PILL_GAP + 0.022 + nt * (TOG_H + TOG_GAP) + PAD
		for i, name in names do
			UITheme.placeU(cells[name].Cell, cw, ch, PAD + PILL_W / 2, PAD + PILL_H / 2 + (i - 1) * (PILL_H + PILL_GAP), PILL_W, PILL_H)
		end
		local y0 = PAD + n * PILL_H + (n - 1) * PILL_GAP + 0.022
		for i, t in SIDE_TOGGLES do
			local r = toggleRows[t.Key]
			if r then
				UITheme.placeU(r.Row, cw, ch, PAD + TOG_W / 2, y0 + TOG_H / 2 + (i - 1) * (TOG_H + TOG_GAP), TOG_W, TOG_H)
			end
		end
		local sc = cells.Settings
		if sc then
			local sw = TOG_W * 0.75
			UITheme.placeU(sc.Cell, cw, ch, PAD + sw / 2, y0 + TOG_H / 2 + #SIDE_TOGGLES * (TOG_H + TOG_GAP), sw, TOG_H)
		end
		group.AnchorPoint = Vector2.new(0, 0.5)
	end
	group.Size = UDim2.fromScale(cw, ch)
	group.Position = UDim2.fromScale(x, y)
	return ch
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

function Sidebar.SetToggle(key, on)
	local r = toggleRows[key]
	if r then
		r.Set(on)
	end
end

function Sidebar.Group()
	return group
end

function Sidebar.IsTouch()
	return touch
end

-- Settings modal body: the four switches in one centred column, each >= 46 px tall on touch (api.Dims.T). Full labels
-- fit here (the column is ~0.55 of the body wide). Returns a cleanup that forgets the rows.
function Sidebar.BuildSettings(body, _args, api)
	local made = {}
	local d = api and api.Dims or { A = 1.84, T = 0 }
	local n = #Sidebar.TOGGLES
	local h = math.max(0.14, d.T)
	local gap = math.clamp((0.9 - n * h) / math.max(n - 1, 1), 0.02, 0.08)
	local rowW = 0.62
	local sw = 2.1 * h / d.A / rowW -- switch track aspect ~2.1 (REF-182)
	local top = 0.5 - (n * h + (n - 1) * gap) / 2
	for i, t in Sidebar.TOGGLES do
		local row, set = toggleRow(body, t, body.ZIndex + 1, sw)
		row.Size = UDim2.fromScale(rowW, h)
		row.Position = UDim2.fromScale(0.5, top + h / 2 + (i - 1) * (h + gap))
		made[t.Key] = set
		toggleRows["Modal" .. t.Key] = { Row = row, Set = set }
	end
	return function()
		for key in made do
			toggleRows["Modal" .. key] = nil
		end
	end
end

-- keep every visible switch (sidebar + open Settings modal) in step with ClientState.Settings
function Sidebar.SyncToggles(getToggle)
	for key, r in toggleRows do
		local k = string.gsub(key, "^Modal", "")
		r.Set(getToggle(k))
	end
end

return Sidebar
