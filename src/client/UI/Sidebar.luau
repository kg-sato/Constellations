--!nocheck
-- Sidebar (S5, Wave 1; Day 10 look): the menu buttons, each with its icon and a steady red "!" badge when something is
-- ready (one pop when it appears, never a loop). Wave 3: SetHidden(set) hides cells during the tutorial (TutorialClient
-- via HUDController.SetChromeHidden); the layout packs only the visible cells and cells that come back pop once (GDD 6A /
-- 6C HUD reveal).
-- Day 16 (owner: copy Snipe for Baddies' layout): three looks in three places. Shop and Index are Snipe's big grey
-- plates in one column at the left middle (cluster "Sidebar", so flight can fade it; touch: >= 46 px, top-left).
-- Pets is Snipe's gold backpack plate, mounted into HUDController's right column (o.Right). Wings, Gifts, Daily and
-- Settings are round minis in the Roblox top bar row like Snipe's top bar extras (cluster "Minis" in the
-- TopbarSafeInsets gui o.Top). Built once: the layout pass sizes them, so a touch switch needs no rebuild.
-- Day 17 (owner: "Move the pets UI to the left with the rest"): Pets left the right column and is the third big
-- plate under Shop and Index, with its name like theirs.
-- UI LOCK (2026-12-17, References/H_Lobby_UI_Lock/LOCK_GUIDE.md, TFA-01 / TFA-19): every button here is the ONE HUD
-- look, UITheme.candyButton's Tile: a dark glass square (a round one in the top bar row) with a thin black edge and a
-- light ring, the icon centred in it and, on the big ones, the name in white with a thick outline over the bottom
-- edge. Never bare icons, never a grey or gradient plate: do not change it without the owner.
-- Day 22 (owner: "The top buttons and the left ones dont match thematically"; north star: Tap Simulator REBORN's HUD,
-- UI-01): the column and the top bar row are ONE button now, UITheme.hudTile: the same slate square with the same
-- edge and corner, the picture filling it and poking over its top, the name in white over its foot, the same lift on
-- hover and squash on press, and the picture leans and grows under the mouse. The top bar's are that button at the
-- bar's size (they were round bare discs). A button with its red "!" up wiggles its picture every few seconds.
-- 2026-12-21 (owner: "icons themselves are good but the coloring, text and sizes just do not look the best"; TSR's way):
-- the square is deep night violet, so every picture stands out on it (purple gift and orange paw sat on bright purple),
-- with a glow in the picture's own colour behind it; every name is the same height, in the title's letters.
-- 2026-12-22 (owner: the HUD "looks a little cheaper" than the game): the name hung half out of its square, over the edge.
-- It stands inside now, as Tap Simulator REBORN's do, and the top bar row is level with Roblox's own buttons beside it.
-- 2026-12-23 (owner: "I found the cause, its the background of the Icons in the HUD thats bad"): the dark violet squares are
-- gone. Each is solid in a bright colour of its own, as the Shop's cards, which the owner likes, with a soft light behind the
-- picture. The three sent to the owner to choose from: qa/hud/icons/choices.png.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))

local Sidebar = {}
local hex = Color3.fromHex

local ITEMS = {
	-- Day 14 (owner: "I still hate how the middle left icons look"): no tiles. A big icon with its name across its lower
	-- edge in white with a thick outline, like Snipe for Baddies' Shop and Index. Day 16: only Shop and Index keep the
	-- name; the gold plate and the minis are icons alone (Gifts no longer shows its countdown).
	-- Face: the square's colour, top and bottom, as the Shop's cards have; the one its picture stands out on
	Gifts = { Text = "Gifts", Icon = "icon_gift", Face = { hex("#A2E98C"), hex("#34AC5E") } },
	Shop = { Text = "Shop", Icon = "icon_shop", Face = { hex("#86DCFF"), hex("#2C8BEA") } },
	Wings = { Text = "Wings", Icon = "icon_wings", Face = { hex("#FFA6D2"), hex("#E24C9A") }, Grow = 1.08 }, -- a flat picture beside full ones
	Pets = { Text = "Pets", Icon = "icon_pets", Face = { hex("#C0A6FF"), hex("#6B46E0") } },
	Index = { Text = "Index", Icon = "icon_index", Face = { hex("#FFDD70"), hex("#EF9A26") } },
	Daily = { Text = "Daily", Icon = "icon_daily", Face = { hex("#86E8E2"), hex("#1E9FBC") } },
	Settings = { Text = "Settings", Icon = "icon_settings", Fallback = { Glyph = "⚙", Kind = "Slate" }, Face = { hex("#BCC7EE"), hex("#6474B8") } },
	Frost = { Text = "Frost", Icon = "icon_frost", Face = { hex("#D6F7FF"), hex("#56BEF2") } }, -- only while Frostfall runs (SetFrost)
}
local BIG = { "Shop", "Index", "Pets" } -- the left column, top to bottom
local MINI = { "Frost", "Wings", "Gifts", "Daily", "Settings" } -- the top bar row, left to right
local ORDER = { "Shop", "Index", "Pets", "Frost", "Wings", "Gifts", "Daily", "Settings" } -- Wave pops them in this order

-- cell geometry in layout units (gui height fractions).
-- Day 15 (owner, side by side with Snipe for Baddies: "ours looks really poor"): Snipe's Shop / Index buttons are about
-- 0.13 of the screen height on a solid dark plate, ours were 0.086 and bare, so the cells grow and get Snipe's plate.
-- Day 16: Snipe's measures (A_541): plate 0.13, gap 0.015; touch plates stay >= TOUCH_PX. RIM / RIM_TOP: room inside the
-- group it fades in (it clips) for the label, the badge and the icon poking over the top edge.
local SIZE, GAP = 0.13, 0.0154
local RIM, RIM_TOP = 0.012, 0.02
local MINI_H = 0.86 -- a top bar button is this share of the bar's height (touch: >= TOUCH_PX while the bar allows it)
local MINI_PAD = 0.16 -- room at each end of the row for a badge on the button's corner (shares of a button)
local MINI_Y, MINI_ROW = 34 / 58, 1.2 -- Roblox's own round buttons stand a little under the bar's middle; the row's room in bars (it clips)

local group = nil -- cluster "Sidebar": the Shop / Index column
local minis = nil -- cluster "Minis" in the top bar gui
local minisMt = nil -- last metrics of the top bar gui
local touch = false
local cells = {} -- name -> { Cell, Button, Badge, Icon }
local hidden = {} -- name -> true while the tutorial keeps the cell away
local asked = {} -- the set of the last SetHidden
local frost = false -- Frostfall runs
local opts = {}

-- look: "big" (the column) or "mini" (the top bar row): the same button, a mini's name a little smaller in its foot
local function makeButton(name, parent, look)
	local item = ITEMS[name]
	local cell = UITheme.frame(parent, { Name = name .. "Cell", Transparency = 1, ZIndex = 2 })
	local b = UITheme.hudTile(UITheme.candyButton(cell, { Name = name, Text = item.Text, Tile = true, Size = UDim2.fromScale(1, 1), TextStroke = 0.2, ZIndex = 3 }), item.Face)
	UITheme.glow(b, UDim2.fromScale(0.5, 0.42), UDim2.fromScale(1, 1), nil, 0.6, b.ZIndex)
	-- UI-01: the picture fills the square and pokes a little over its top; the name stands over its foot, inside the edge
	local pic = 0.9 * (item.Grow or 1)
	local icon = UITheme.icon(b, item.Icon, { Name = "Icon", Size = UDim2.fromScale(pic, pic), Position = UDim2.fromScale(0.5, 0.4), ZIndex = b.ZIndex + 1, Fallback = item.Fallback })
	local label = b:FindFirstChild("Label")
	if label then
		label.Size = if look == "mini" then UDim2.fromScale(0.98, 0.302) else UDim2.fromScale(1, 0.348) -- "Settings", the longest, stands just inside its square
		label.Position = UDim2.fromScale(0.5, 0.79)
		label.ZIndex = b.ZIndex + 6
	end
	-- under the mouse the picture grows and leans (the button itself lifts and squashes through UITheme.pressFx)
	local grow = Instance.new("UIScale")
	grow.Name = "HoverScale"
	grow.Parent = icon
	local function lean(on)
		UITheme.spring.set(grow, if on then 1.12 else 1, if on then 2 else 0)
		if not (UITheme.Motion and UITheme.Motion.reduced) then
			TweenService:Create(icon, TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Rotation = if on then -7 else 0 }):Play()
		end
	end
	b.MouseEnter:Connect(function()
		lean(true)
	end)
	b.MouseLeave:Connect(function()
		lean(false)
	end)
	local badge = UITheme.badge(b, { Size = UDim2.fromScale(0.3, 0.3), Position = UDim2.fromScale(0.88, 0.12), ZIndex = b.ZIndex + 8 })
	b.Activated:Connect(function()
		if opts.OnOpen then
			opts.OnOpen(name)
		end
	end)
	cells[name] = { Cell = cell, Button = b, Badge = badge, Icon = icon }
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
	local g, m = s * 0.24, (1 - s) / 2 + s * MINI_PAD
	local names = visibleNames(MINI)
	local cw = math.max(0.01, 2 * m + #names * s + math.max(0, #names - 1) * g)
	for i, name in names do
		UITheme.placeU(cells[name].Cell, cw, MINI_ROW, m + s / 2 + (i - 1) * (s + g), MINI_ROW / 2, s, s)
		-- a name needs 12 px text: on a bar too low for it the button keeps its picture alone
		local label = cells[name].Button:FindFirstChild("Label")
		if label then
			label.Visible = s * minisMt.H >= 42
		end
	end
	minis.Size = UDim2.fromScale(cw, MINI_ROW)
	minis.Position = UDim2.fromScale(0, MINI_Y)
end

-- o: { OnOpen = fn(name), Top = the top bar ScreenGui (minis) }
function Sidebar.Mount(parent, o)
	if group and group.Parent then
		return group
	end
	opts = o or {}
	group = UITheme.cluster(parent, "Sidebar", Vector2.new(0, 0), "pinned to the left safe edge", 3, "fade")
	for _, name in BIG do
		makeButton(name, group, "big")
	end
	if opts.Top then
		minis = UITheme.cluster(opts.Top, "Minis", Vector2.new(0, 0.5), "pinned to the left end of the top bar row", 3, "fade")
		for _, name in MINI do
			makeButton(name, minis, "mini")
		end
		Sidebar.SetHidden(asked) -- the event's button waits for SetFrost
		UITheme.watchLayout(opts.Top, layoutMinis)
	end
	-- a button with something to claim asks for the eye: its picture wiggles every few seconds while its "!" is up
	task.spawn(function()
		while group and group.Parent do
			task.wait(4.5)
			for _, name in ORDER do
				local c = cells[name]
				if c and c.Badge.Visible and c.Cell.Visible and c.Button:GetAttribute("State") ~= "hover" and UITheme.wiggle then
					UITheme.wiggle(c.Icon, { deg = 10, base = 0 })
				end
			end
		end
	end)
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
	asked = set or {}
	set = table.clone(asked)
	if not frost or next(asked) ~= nil then -- no event button in a row the tutorial keeps short
		set.Frost = true
	end
	for name, c in cells do
		local was, now = hidden[name] == true, set[name] == true
		c.Cell.Visible = not now
		if was and not now and pop then
			UITheme.pop(c.Button, 0.4, 0.35)
		end
	end
	hidden = set
	layoutMinis()
end

-- Frostfall starts or ends, in the middle of a session too. Returns whether the row changed: the caller then re-runs the layout
-- pass
function Sidebar.SetFrost(on)
	if on == frost then
		return false
	end
	frost = on
	Sidebar.SetHidden(asked, true)
	return true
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

-- a button's cell frame (TutorialClient rings the Pets button)
function Sidebar.Cell(name)
	local c = cells[name]
	return c and c.Cell
end

-- Day 16: the top bar row's cluster (HUDController fades it with the chrome and hides it under windows)
function Sidebar.Minis()
	return minis
end

function Sidebar.IsTouch()
	return touch
end

return Sidebar
