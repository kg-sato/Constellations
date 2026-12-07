--!nocheck
-- Sidebar (S5, Wave 1): left-edge stack of candy buttons (master prompt 4.3, REF-182 / REF-177): Shop (lime), Wings
-- (purple), Index (sky), Pets (orange), Daily (pink) with a steady red "!" badge when something is ready (one pop when
-- it appears, never a loop). Desktop: wide pills with icon + label, then "Dynamic HUD" and "Auto-Skip" pill switches
-- (REF-182 "Slow Mode"). Touch: 3 x 2 square tiles kept in the top-left (out of the thumbstick zone) and a gear
-- tile that opens the Settings modal with the same switches. Lives in a CanvasGroup so flight can fade it out.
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

Sidebar.TOGGLES = {
	{ Key = "HudMode", Text = "Dynamic HUD" },
	{ Key = "AutoSkip", Text = "Auto-Skip" },
}

-- desktop pill / touch tile geometry (layout units; touch multiplies by M)
local PILL_W, PILL_H, PILL_GAP = 0.2, 0.062, 0.012
local TOG_W, TOG_H, TOG_GAP = 0.2, 0.042, 0.01
local TILE, TILE_GAP = 0.075, 0.014
local PAD = 0.016

local group = nil
local touch = false
local cells = {} -- name -> { Cell, Button, Badge }
local toggleRows = {} -- key -> { Row, Set }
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

-- one "[switch] Label" row (REF-182 Slow Mode). Returns (row, set)
local function toggleRow(parent, t, zIndex)
	local row = UITheme.frame(parent, { Name = t.Key .. "Row", Transparency = 1, ZIndex = zIndex })
	local holder = UITheme.frame(row, { Name = "Holder", Transparency = 1, Size = UDim2.fromScale(0.42, 1), Position = UDim2.fromScale(0.21, 0.5), ZIndex = zIndex + 1 })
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
	UITheme.label(row, { Name = "Text", Text = t.Text, Size = UDim2.fromScale(0.55, 0.62), Position = UDim2.fromScale(0.72, 0.5), XAlign = Enum.TextXAlignment.Left, ZIndex = zIndex + 2, Stroke = 0.1 })
	return row, set
end

-- o: { OnOpen = fn(name), OnToggle = fn(key, on), GetToggle = fn(key) -> boolean }
function Sidebar.Mount(parent, o)
	if group and group.Parent then
		return group
	end
	opts = o or {}
	touch = UserInputService.TouchEnabled
	group = UITheme.cluster(parent, "Sidebar", Vector2.new(0, 0.5), "pinned to the left safe edge", 3, true)
	local list = table.clone(ITEMS)
	if touch then
		table.insert(list, SETTINGS_ITEM)
	end
	for i, item in list do
		local cell = makeButton(item, group, not touch)
		cell.LayoutOrder = i
	end
	if not touch then
		for _, t in Sidebar.TOGGLES do
			local row, set = toggleRow(group, t, 3)
			toggleRows[t.Key] = { Row = row, Set = set }
		end
	end
	return group
end

-- layout pass (HUDController): returns the cluster height in layout units so the caller can stack under it
function Sidebar.Layout(mt, x, y)
	if not group then
		return 0
	end
	local cw, ch
	if touch then
		local k = mt.M
		local s, g, p = TILE * k, TILE_GAP * k, PAD * k
		cw, ch = p * 2.2 + 3 * s + 2 * g, p * 2 + 2 * s + g
		local names = { "Shop", "Wings", "Index", "Pets", "Daily", "Settings" }
		for i, name in names do
			local c = cells[name]
			if c then
				local col, rowi = (i - 1) % 3, (i - 1) // 3
				UITheme.placeU(c.Cell, cw, ch, p + s / 2 + col * (s + g), p + s / 2 + rowi * (s + g), s, s)
			end
		end
		group.AnchorPoint = Vector2.new(0, 0)
	else
		local n = #ITEMS
		cw = PAD + PILL_W + 0.03
		ch = PAD + n * PILL_H + (n - 1) * PILL_GAP + 0.022 + #Sidebar.TOGGLES * (TOG_H + TOG_GAP) + PAD
		for i, item in ITEMS do
			local c = cells[item.Name]
			UITheme.placeU(c.Cell, cw, ch, PAD + PILL_W / 2, PAD + PILL_H / 2 + (i - 1) * (PILL_H + PILL_GAP), PILL_W, PILL_H)
		end
		local y0 = PAD + n * PILL_H + (n - 1) * PILL_GAP + 0.022
		for i, t in Sidebar.TOGGLES do
			local r = toggleRows[t.Key]
			if r then
				UITheme.placeU(r.Row, cw, ch, PAD + TOG_W / 2, y0 + TOG_H / 2 + (i - 1) * (TOG_H + TOG_GAP), TOG_W, TOG_H)
			end
		end
		group.AnchorPoint = Vector2.new(0, 0.5)
	end
	group.Size = UDim2.fromScale(cw, ch)
	group.Position = UDim2.fromScale(x, y)
	return ch
end

function Sidebar.SetBadge(name, on)
	local c = cells[name]
	if c then
		UITheme.setBadge(c.Badge, on)
	end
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

-- Settings modal body (touch layout keeps the switches here). Returns a cleanup that forgets the rows.
function Sidebar.BuildSettings(body)
	local made = {}
	local n = #Sidebar.TOGGLES
	for i, t in Sidebar.TOGGLES do
		local row, set = toggleRow(body, t, body.ZIndex + 1)
		row.Size = UDim2.fromScale(0.62, 0.2)
		row.Position = UDim2.fromScale(0.5, 0.5 + (i - (n + 1) / 2) * 0.3)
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
