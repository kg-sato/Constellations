--!nocheck
-- Sidebar (S5, Wave 1; Wave 2 sweep fixes; Day 2 P8 REF-176): left-edge grid of glossy rounded-square icon buttons
-- Wings (purple), Pets (orange), Index (sky), Shop (lime), Daily (pink) and Settings, each with a gradient, a top
-- specular highlight, its label riding over the bottom edge and a steady red "!" badge when something is ready (one
-- pop when it appears, never a loop). Desktop: 2 columns; touch: 3 x 2 (>= 46 px, sized from the short screen side
-- through metrics M). The Dynamic HUD / Auto-Skip switches live in the Settings modal only. HUDController places the
-- block inside the safe area (touch: above the thumbstick zone). The children are rebuilt whenever the layout pass reports a different touch mode than
-- the one they were built for (Studio device emulation switches TouchEnabled after Mount). The Settings modal holds
-- all four switches (HudMode, ReducedMotion, AutoSkip, MusicOn). Lives in a CanvasGroup so flight can fade it out.
-- Wave 3: SetHidden(set) hides cells during the tutorial (TutorialClient via HUDController.SetChromeHidden); the
-- layout packs only the visible cells and cells that come back pop once (GDD 6A / 6C HUD reveal).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local TextService = game:GetService("TextService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))

local Sidebar = {}

local ITEMS = {
	{ Name = "Wings", Text = "WINGS", Kind = "Purple", Icon = "icon_wings" },
	{ Name = "Pets", Text = "PETS", Kind = "Orange", Icon = "icon_pets" },
	{ Name = "Index", Text = "INDEX", Kind = "Sky", Icon = "icon_index" },
	{ Name = "Shop", Text = "SHOP", Kind = "Lime", Icon = "icon_shop" },
	{ Name = "Daily", Text = "DAILY", Kind = "Pink", Icon = "icon_daily" },
	{ Name = "Settings", Text = "MORE", Kind = "Slate", Icon = "glyph_gear", Fallback = { Glyph = "⚙", Kind = "Slate" } },
}
local ORDER = { "Wings", "Pets", "Index", "Shop", "Daily", "Settings" }

-- every switch, all in the Settings modal
Sidebar.TOGGLES = {
	{ Key = "HudMode", Text = "Dynamic HUD" },
	{ Key = "ReducedMotion", Text = "Reduced Motion" },
	{ Key = "AutoSkip", Text = "Auto-Skip" },
	{ Key = "MusicOn", Text = "Music" },
}

-- tile geometry in layout units (gui height fractions); touch multiplies by M (0.075 u: 0.07 measured 43 px on 20:9).
-- 12-08 Tap Simulator REBORN pass: desktop tiles 0.1 -> 0.066 so the block keeps out of peripheral vision
local TILE, TILE_GAP = 0.075, 0.012
local DESK_TILE, DESK_GAP = 0.066, 0.011
local PAD = 0.01

local group = nil
local touch = false
local cells = {} -- name -> { Cell, Button, Badge }
local toggleRows = {} -- key -> { Row, Set } (modal rows use "Modal<key>")
local badgeOn = {} -- name -> bool, survives a rebuild
local hidden = {} -- name -> true while the tutorial keeps the cell away
local opts = {}

local function makeButton(item, parent)
	local cell = UITheme.frame(parent, { Name = item.Name .. "Cell", Transparency = 1, ZIndex = 2 })
	local b = UITheme.candyButton(cell, { Name = item.Name, Text = item.Text, Kind = item.Kind, Size = UDim2.fromScale(1, 1), Corner = 0.24, Stroke = 0.06, ZIndex = 3, Bare = true })
	local bare = b:GetAttribute("Bare") == true
	if not bare then
		UITheme.shadow(b, { Drop = 0.08, Alpha = 0.45, Edge = 0.3 }) -- Day 6: the tile floats over the bright hub
		-- REF-176 top specular highlight: a soft white band fading down from the top edge
		local spec = UITheme.frame(b, { Name = "Spec", Color = UITheme.Colors.White, Transparency = 0.45, Size = UDim2.fromScale(0.86, 0.34), Position = UDim2.fromScale(0.5, 0.2), ZIndex = b.ZIndex + 2 })
		UITheme.corner(spec, 0.5)
		local sg = Instance.new("UIGradient")
		sg.Rotation = 90
		sg.Transparency = NumberSequence.new(0, 1)
		sg.Parent = spec
	end
	-- Day 7: without the tile the icon is the button, so it takes the tile's room (the label still rides under it)
	UITheme.icon(b, item.Icon, { Name = "Icon", Size = if bare then UDim2.fromScale(1, 0.8) else UDim2.fromScale(0.92, 0.66), Position = UDim2.fromScale(0.5, if bare then 0.4 else 0.42), ZIndex = b.ZIndex + 4, Fallback = item.Fallback })
	local label = b:FindFirstChild("Label")
	if label then -- the label rides over the bottom edge
		label.Size = UDim2.fromScale(1.06, 0.3)
		label.Position = UDim2.fromScale(0.5, 0.9)
		label.ZIndex = b.ZIndex + 6
		if bare then -- no tile behind it: a heavier outline keeps it readable over the bright hub
			local st = label:FindFirstChildOfClass("UIStroke")
			if st then
				st.Thickness *= 1.4
			end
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
	local labels, longest = {}, nil
	for i, t in Sidebar.TOGGLES do
		local row, set = toggleRow(body, t, body.ZIndex + 1, sw)
		row.Size = UDim2.fromScale(rowW, h)
		row.Position = UDim2.fromScale(0.5, top + h / 2 + (i - 1) * (h + gap))
		-- Day 5: each switch sits on its own navy card, so the screen is four clear rows and not loose text
		local card = UITheme.frame(body, { Name = t.Key .. "Card", Size = UDim2.fromScale(rowW + 0.09, h + math.min(gap * 0.6, 0.035)), Position = row.Position, Color = UITheme.Colors.CharcoalLight, ZIndex = body.ZIndex })
		UITheme.corner(card, 0.28)
		UITheme.stroke(card, 0.02, UITheme.Colors.Edge, Enum.ApplyStrokeMode.Border).Transparency = 0.55
		made[t.Key] = set
		toggleRows["Modal" .. t.Key] = { Row = row, Set = set }
		local l = row:FindFirstChild("Text")
		table.insert(labels, l)
		if not longest or #t.Text > #longest.Text then
			longest = l
		end
	end
	-- one size for all four labels: on phones (taller rows) TextScaled shrank only the longest, "Reduced Motion"
	local function fit()
		local w = longest.AbsoluteSize.X
		if w <= 0 then
			return
		end
		local b = TextService:GetTextSize(longest.Text, 100, longest.Font, Vector2.new(1e5, 1e5))
		local size = math.clamp(math.floor(100 * w / math.max(b.X, 1) * 0.92), 12, 100)
		for _, l in labels do
			local c = l:FindFirstChildOfClass("UITextSizeConstraint")
			if c then
				c.MaxTextSize = size
			end
		end
	end
	local conn = longest:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
	return function()
		conn:Disconnect()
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
