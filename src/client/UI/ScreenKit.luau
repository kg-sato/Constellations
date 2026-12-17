--!nocheck
-- ScreenKit (S5, Wave 2): shared builders for the ScreenManager modals (Wing Shop, Index, Pets, Auto-Delete, Odds,
-- Daily, Shop, Settings). Everything is Scale-only with centred anchors (UIValidate-clean by construction).
-- Layout rule: screens place children in fractions of the modal body; every tap target is at least d.T of the body
-- height (46 px on touch, from ScreenManager api.Dims). Candy buttons live in holder frames and are never resized
-- (UIMotion press feedback remembers the size a button was created with).
-- Pet pictures: static ViewportFrames built from PetVisualController.BuildPetModel (render once, cheap in grids);
-- the big inspection / wing previews use the rotating CreateViewportPreview / CreateWingPreview. Without
-- PetVisualController every picture falls back to a rarity-coloured tile with a glyph.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))

local Kit = {}

local CENTER = Vector2.new(0.5, 0.5)
local C = UITheme.Colors
Kit.CENTER = CENTER

local ctxRef = nil
local hooks = {}

-- ctx = ClientBootstrap ctx; h = { HubAction = fn(action, payload), Open = fn(name, args), Toast = fn(kind, data) }
function Kit.Setup(ctx, h)
	ctxRef = ctx
	hooks = h or {}
end

function Kit.HubAction(action, payload)
	if hooks.HubAction then
		hooks.HubAction(action, payload)
	end
end

function Kit.Open(name, args)
	if hooks.Open then
		hooks.Open(name, args)
	end
end

function Kit.Toast(kind, data)
	if hooks.Toast then
		hooks.Toast(kind, data)
	end
end

function Kit.Profile()
	return (ctxRef and ctxRef.State and ctxRef.State.Profile) or {}
end

function Kit.Attr(name)
	local lp = Players.LocalPlayer
	return lp and lp:GetAttribute(name)
end

function Kit.Num(name, default)
	local v = tonumber(Kit.Attr(name))
	if v == nil or v ~= v then
		return default or 0
	end
	return v
end

-- client mirror of the server station checks (XZ distance to a WorldConfig.Hub point, 5 % stricter so a "yes" here
-- is a yes on the server). Used to explain "walk there" locally instead of sending a request that must fail.
function Kit.near(pos)
	local hub = WorldConfig.Hub
	if typeof(pos) ~= "Vector3" or type(hub) ~= "table" or not hub.StationRadius then
		return true -- no world data: let the server decide
	end
	local char = Players.LocalPlayer.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	if not hrp then
		return false
	end
	local dx, dz = hrp.Position.X - pos.X, hrp.Position.Z - pos.Z
	return dx * dx + dz * dz <= (hub.StationRadius * 0.95) ^ 2
end

function Kit.Hub()
	return WorldConfig.Hub or {}
end

function Kit.State()
	return ctxRef and ctxRef.State
end

function Kit.Remote(name)
	local ok, r = pcall(function()
		return ctxRef.Remotes.Get(name)
	end)
	return if ok then r else nil
end

-- Wing Power a second while Flap Training, as HubServer's tick pays it (without the 2x pass)
function Kit.trainRate()
	local wing = WingsConfig.List[math.clamp(Kit.Num("EquippedWingTier", 1), 1, #WingsConfig.List)]
	local od = if Kit.Num("OverdriveRemaining", 0) > 0 then EventsConfig.Overdrive.WingPowerMult else 1
	return (ShopConfig.LadderValue("Training", Kit.Profile().Levels)) * wing.WingPowerMult * od
end

-- Day 15: where the local player trains, the ring by the pinwheel in their own pen (nil before a plot is assigned)
function Kit.trainSpot()
	local plot = Kit.Num("AssignedPlotIndex", 0)
	return if WorldConfig.Plots[plot] then WorldConfig.TrainSpot(plot).Position else nil
end

-- the Training ladder as the player reads it: level, wind name, "x8 > x16", the button text and kind, and whether it is
-- off. One source for the training screen's upgrade card and the fence board.
function Kit.trainUpgrade()
	local value, n, cost, nextValue = ShopConfig.LadderValue("Training", Kit.Profile().Levels)
	local rate = ShopConfig.LadderText("Training", value) .. (if nextValue then " > " .. ShopConfig.LadderText("Training", nextValue) else "")
	local name, stardust = string.upper(ShopConfig.Training.Names[n + 1] or ""), Kit.Num("Stardust", 0)
	if not cost then
		return n, name, rate, "MAX", "Slate", true
	elseif stardust >= cost then
		return n, name, rate, "UPGRADE " .. UITheme.fmtShort(cost), "Lime", false
	end
	return n, name, rate, UITheme.fmtShort(stardust) .. " / " .. UITheme.fmtShort(cost), "Slate", true
end

-- Day 9: teleport to a hub station ("WingShop", or Day 15 "Train" = the own training ring) behind a short white flash, then run after() once the
-- character stands there. The server checks and moves; a refusal shows its usual toast.
local going = false
function Kit.goTo(station, after)
	local st, lp = Kit.State(), Players.LocalPlayer
	local pos = if station == "Train" then Kit.trainSpot() else Kit.Hub()[station]
	if going or not st or typeof(pos) ~= "Vector3" then
		return
	end
	if Kit.near(pos) then
		if after then
			after()
		end
		return
	end
	going = true
	local calm = st.Settings.ReducedMotion == true
	local gui = Instance.new("ScreenGui")
	gui.Name = "TeleportFlash"
	gui.ScreenInsets = Enum.ScreenInsets.None
	gui.DisplayOrder = 90
	gui.ResetOnSpawn = false
	local veil = UITheme.frame(gui, { Name = "Veil", Color = if calm then UITheme.Colors.Black else UITheme.Colors.White, Transparency = 1 })
	gui.Parent = lp:FindFirstChildOfClass("PlayerGui")
	TweenService:Create(veil, TweenInfo.new(0.12), { BackgroundTransparency = if calm then 0.6 else 0 }):Play()
	local reply = nil
	local conn = st.Signals.HubActionResult:Connect(function(action, ok)
		if action == "TeleportTo" then
			reply = ok == true
		end
	end)
	task.spawn(function()
		task.wait(0.12)
		Kit.HubAction("TeleportTo", { Station = station })
		local t0 = os.clock()
		while os.clock() - t0 < 1.5 and reply ~= false and not (reply and Kit.near(pos)) do
			task.wait()
		end
		conn:Disconnect()
		local root = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
		local there = reply == true and Kit.near(pos)
		if there and root then -- look at the station too: the default camera keeps the turn it is given
			Kit.Sfx("LaunchWhoosh")
			local dir = (pos - root.Position) * Vector3.new(1, 0, 1)
			if dir.Magnitude > 0.1 then
				workspace.CurrentCamera.CFrame = CFrame.lookAt(root.Position - dir.Unit * 13 + Vector3.new(0, 6, 0), root.Position + Vector3.new(0, 2, 0))
			end
		end
		TweenService:Create(veil, TweenInfo.new(0.25), { BackgroundTransparency = 1 }):Play()
		going = false
		if there and after then
			after()
		end
		task.wait(0.3)
		gui:Destroy()
	end)
end

local function pv()
	local m = ctxRef and ctxRef.Get and ctxRef.Get("PetVisualController")
	return if type(m) == "table" then m else nil
end
Kit.PV = pv

function Kit.Sfx(key)
	local st = Kit.State()
	if st then
		st.PlaySfx(key)
	end
end

---------------------------------------------------------------------------------------------------------- lifetime
-- connection bag for one open screen: add(conn) / add(fn) (called on clear) ; clear()
function Kit.bag()
	local list = {}
	local b = {}
	function b.add(x)
		table.insert(list, x)
		return x
	end
	function b.clear()
		for i = #list, 1, -1 do
			local x = list[i]
			if type(x) == "function" then
				pcall(x)
			elseif x then
				pcall(function()
					x:Disconnect()
				end)
			end
		end
		table.clear(list)
	end
	return b
end

-- run fn whenever any of the profile keys or LocalPlayer attributes change (coalesced to once per frame)
function Kit.watch(bag, keys, attrs, fn)
	local queued = false
	local function kick()
		if queued then
			return
		end
		queued = true
		task.defer(function()
			queued = false
			local ok, err = pcall(fn)
			if not ok then
				warn("[ScreenKit] refresh failed: " .. tostring(err))
			end
		end)
	end
	local st = Kit.State()
	if st and keys then
		local want = {}
		for _, k in keys do
			want[k] = true
		end
		bag.add(st.Signals.ProfileChanged:Connect(function(changed)
			if type(changed) ~= "table" then
				kick()
				return
			end
			for _, k in changed do
				if want[k] then
					kick()
					return
				end
			end
		end))
	end
	local lp = Players.LocalPlayer
	if lp and attrs then
		for _, a in attrs do
			bag.add(lp:GetAttributeChangedSignal(a):Connect(kick))
		end
	end
	return kick
end

---------------------------------------------------------------------------------------------------------- layout
function Kit.place(gui, x, y, w, h)
	gui.Position = UDim2.fromScale(x, y)
	gui.Size = UDim2.fromScale(w, h)
end

-- smallest tap height as a fraction of a container that is fracOfBody of the body height
function Kit.tap(d, frac, fracOfBody)
	return math.max(frac, d.T / (fracOfBody or 1))
end

-- transparent container. rect = { x, y, w, h } centre + size in parent fractions
function Kit.box(parent, name, rect, z)
	local f = UITheme.frame(parent, { Name = name, Transparency = 1, ZIndex = z or (parent.ZIndex + 1) })
	if rect then
		Kit.place(f, rect[1], rect[2], rect[3], rect[4])
	end
	return f
end

-- rounded sub-card. o: Name, Rect, Tone, Color, Corner, Stroke, Stud, ZIndex, Accent. Tones (Day 10): a bright face
-- ("Silver", "Lime", "Sky", "Purple", "Gold", "Pink", "Green"), "Row" (list rows) or "Well" (the tray behind a grid).
-- Day 13: inside a window (UIAccent attribute, or o.Accent) Row and Well are deep tints of the header hue with a lighter
-- same-hue rim and faint stars; elsewhere they stay dark (Row with a light outline). An explicit Color wins over Silver.
function Kit.card(parent, o)
	o = o or {}
	local f = UITheme.frame(parent, { Name = o.Name or "Card", ZIndex = o.ZIndex or (parent.ZIndex + 1), LayoutOrder = o.LayoutOrder })
	if o.Rect then
		Kit.place(f, o.Rect[1], o.Rect[2], o.Rect[3], o.Rect[4])
	end
	local tone = o.Tone or (if o.Color then nil else "Silver")
	local dark = tone == "Row" or tone == "Well"
	local accent = if dark then o.Accent or UITheme.accentOf(parent) else nil
	if accent then
		UITheme.corner(f, o.Corner or 0.08)
		UITheme.tint(f, accent, tone, { Stroke = math.min(o.Stroke or (if tone == "Row" then 0.02 else 0.008), 0.03) })
	else
		local pair = if dark then { C.CharcoalDeep, C.CharcoalDeep } elseif tone then UITheme.Gradients["Card" .. tone] else { UITheme.shade(o.Color, 0.12), o.Color }
		UITheme.gradient(f, pair, 90)
		UITheme.corner(f, o.Corner or 0.08)
		if tone ~= "Well" then
			UITheme.stroke(f, if tone == "Row" then 0.02 else math.min(o.Stroke or 0.025, 0.03), if tone == "Row" then C.RowLine else C.Black, Enum.ApplyStrokeMode.Border)
		end
	end
	if o.Stud == true then
		UITheme.tile(f, UITheme.Images.Stud, 0.06, o.StudScale or 0.12, f.ZIndex)
	end
	if o.Shade ~= false and (dark or not tone) then -- Day 6: wells look recessed (nil until the texture is uploaded)
		UITheme.innerShade(f, o.Shade or 0.3, o.ShadeEdge or 0.12)
	end
	return f
end

-- Day 6: the art behind a picture in a rarity cell: a dot pattern, a soft light behind the model and an inner shade.
-- Colour-free (white and black at low alpha), so it suits every rarity fill and survives a refill. Once per frame.
function Kit.cellArt(gui, o)
	if gui:GetAttribute("CellArt") then
		return
	end
	gui:SetAttribute("CellArt", true)
	o = o or {}
	UITheme.pattern(gui, "ui_dots_tile", o.Dots or 0.1, o.DotScale or 0.45, gui.ZIndex)
	UITheme.glow(gui, UDim2.fromScale(0.5, 0.56), UDim2.fromScale(1.15, 1.15), nil, o.Glow or 0.32, gui.ZIndex)
	UITheme.innerShade(gui, o.Shade or 0.4, o.ShadeEdge or 0.28)
end

function Kit.text(parent, o)
	o = o or {}
	local l = UITheme.label(parent, { Name = o.Name or "Text", Text = o.Text or "", Color = o.Color, XAlign = o.XAlign, ZIndex = o.ZIndex or (parent.ZIndex + 2), Stroke = o.Stroke or 0.1, MaxText = o.MaxText })
	if o.Rect then
		Kit.place(l, o.Rect[1], o.Rect[2], o.Rect[3], o.Rect[4])
	end
	return l
end

---------------------------------------------------------------------------------------------------------- buttons
-- candy button inside a holder. o: Name, Text, Kind, Rect, OnActivated, Icon (UIAssetIds name), Fallback, ZIndex,
-- Corner, LayoutOrder. Returns (button, holder).
function Kit.button(parent, o)
	o = o or {}
	local holder = UITheme.frame(parent, { Name = (o.Name or "Button") .. "Holder", Transparency = 1, ZIndex = o.ZIndex or (parent.ZIndex + 1), LayoutOrder = o.LayoutOrder })
	if o.Rect then
		Kit.place(holder, o.Rect[1], o.Rect[2], o.Rect[3], o.Rect[4])
	end
	local b = UITheme.candyButton(holder, { Name = o.Name or "Button", Text = o.Text or "", Kind = o.Kind or "Lime", Size = UDim2.fromScale(1, 1), ZIndex = holder.ZIndex + 1, Corner = o.Corner or 0.26, Stroke = o.Stroke or 0.07, TextStroke = o.TextStroke or 0.11, Bare = o.Bare, OnActivated = o.OnActivated })
	if o.Icon then
		Kit.buttonIcon(b, o.Icon, o.Fallback)
	end
	return b, holder
end

-- put an icon on the left of a candy button (label moves right); IconAspect = button width / height
function Kit.buttonIcon(b, iconName, fallback, aspect)
	local old = b:FindFirstChild("BtnIcon")
	if old then
		old:Destroy()
	end
	local a = aspect or 3
	local iw = math.min(0.4, 0.95 / a)
	UITheme.icon(b, iconName, { Name = "BtnIcon", Size = UDim2.fromScale(iw, 0.86), Position = UDim2.fromScale(0.04 + iw / 2, UITheme.LABEL_Y), ZIndex = b.ZIndex + 4, Fallback = fallback })
	local l = b:FindFirstChild("Label")
	if l then
		l.Size = UDim2.fromScale(0.9 - iw - 0.04, 0.64)
		l.Position = UDim2.fromScale(0.04 + iw + (0.9 - iw - 0.04) / 2 + 0.02, UITheme.LABEL_Y)
	end
end

function Kit.clearButtonIcon(b)
	local old = b:FindFirstChild("BtnIcon")
	if old then
		old:Destroy()
		local l = b:FindFirstChild("Label")
		if l then
			l.Size = UDim2.fromScale(0.86, 0.66)
			l.Position = UDim2.fromScale(0.5, UITheme.LABEL_Y)
		end
	end
end

-- update a candy button: text, gradient kind and disabled state (nil leaves a field as it is)
function Kit.setButton(b, text, kind, disabled)
	if not b then
		return
	end
	local l = b:FindFirstChild("Label")
	if l and text ~= nil and l.Text ~= text then
		l.Text = text
	end
	if kind then
		local g = b:FindFirstChildOfClass("UIGradient")
		local pair = UITheme.Gradients[kind]
		if g and pair and b:GetAttribute("Kind") ~= kind then
			g.Color = UITheme.candySeq(pair)
			b:SetAttribute("Kind", kind)
		end
	end
	if disabled ~= nil then
		if UITheme.setDisabled then
			UITheme.setDisabled(b, disabled)
		else
			b.Interactable = not disabled
		end
	end
end

-- REF-185 tab switcher: a dark pill track with ghost tabs and one glowing lime active pill. names = { { Key, Text } },
-- rect on parent. Returns { Set(key), Buttons }
function Kit.tabs(parent, names, rect, onSelect, z)
	local row = Kit.box(parent, "Tabs", rect, z)
	row.BackgroundTransparency = 0
	row.BackgroundColor3 = C.Slate
	UITheme.corner(row, 0.5)
	-- Day 13: in a window the track and the idle tabs take its header hue (a deep well, mid-tone pills)
	local accent = UITheme.accentOf(parent)
	local ghost = "Ghost"
	if accent then
		UITheme.gradient(row, { accent, accent }, 90).Color = UITheme.tintSeq(accent, "Well")
		ghost = "Ghost" .. accent:ToHex()
		UITheme.Gradients[ghost] = UITheme.Gradients[ghost] or { UITheme.shade(accent, -0.28), UITheme.shade(accent, -0.48) }
	end
	UITheme.stroke(row, 0.04, if accent then UITheme.tintRim(accent, "Well") else C.Black, Enum.ApplyStrokeMode.Border)
	local n = #names
	local t = { Buttons = {}, Current = nil }
	for i, it in names do
		local b = Kit.button(row, {
			Name = "Tab_" .. tostring(it.Key),
			Text = it.Text,
			Kind = ghost,
			Rect = { (i - 0.5) / n, 0.5, 1 / n - 0.02, 1 },
			Corner = 0.5,
			Stroke = 0.04,
			OnActivated = function()
				if t.Current ~= it.Key then
					t.Set(it.Key)
					onSelect(it.Key)
				end
			end,
		})
		t.Buttons[it.Key] = b
	end
	function t.Set(key)
		t.Current = key
		for k, b in t.Buttons do
			Kit.setButton(b, nil, if k == key then "Lime" else ghost)
		end
	end
	-- one text size for the row: each label scaled on its own, so on phones a short "PETS" came out twice the size of
	-- "BONUSES" beside it. Cap every label at the largest size the tightest label still fits.
	local queued = false
	local function evenText()
		queued = false
		local labels, size = {}, 100
		for _, b in t.Buttons do
			local l = b:FindFirstChild("Label")
			local c = l and l:FindFirstChildOfClass("UITextSizeConstraint")
			if c and l.AbsoluteSize.X > 1 and l.AbsoluteSize.Y > 1 then
				local w, h = l.AbsoluteSize.X, l.AbsoluteSize.Y
				local base = c:GetAttribute("BaseMax") or c.MaxTextSize -- the label's own cap, kept across re-runs
				c:SetAttribute("BaseMax", base)
				local lo, hi = c.MinTextSize, base
				while lo < hi do
					local mid = (lo + hi + 1) // 2
					local fit = TextService:GetTextSize(l.Text, mid, l.Font, Vector2.new(w, 1e4))
					if fit.X <= w and fit.Y <= h then
						lo = mid
					else
						hi = mid - 1
					end
				end
				size = math.min(size, lo)
				table.insert(labels, c)
			end
		end
		for _, c in labels do
			c.MaxTextSize = math.max(c.MinTextSize, math.min(c:GetAttribute("BaseMax"), size))
		end
	end
	row:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		if not queued then
			queued = true
			task.defer(evenText)
		end
	end)
	task.defer(evenText)
	return t
end

---------------------------------------------------------------------------------------------------------- scrolling
-- vertical (default) or horizontal ScrollingFrame with an automatic canvas. o: Name, Rect, Horizontal, ZIndex
function Kit.scroll(parent, o)
	o = o or {}
	local s = Instance.new("ScrollingFrame")
	s.Name = o.Name or "Scroll"
	s.AnchorPoint = CENTER
	s.BackgroundTransparency = 1
	s.BorderSizePixel = 0
	s.ZIndex = o.ZIndex or (parent.ZIndex + 1)
	s.ScrollBarThickness = 6
	s.ScrollBarImageColor3 = C.White
	s.ScrollBarImageTransparency = 0.35
	s.Selectable = false
	if o.Horizontal then
		s.ScrollingDirection = Enum.ScrollingDirection.X
		s.AutomaticCanvasSize = Enum.AutomaticSize.X
		s.CanvasSize = UDim2.new() -- 0 = the window size; Scale would be measured against the parent (see Kit.cellGrid)
		s.HorizontalScrollBarInset = Enum.ScrollBarInset.ScrollBar
	else
		s.ScrollingDirection = Enum.ScrollingDirection.Y
		s.AutomaticCanvasSize = Enum.AutomaticSize.Y
		s.CanvasSize = UDim2.new() -- 0 = the window width; Scale 1 meant the parent's width and cut the right edge
		s.VerticalScrollBarInset = Enum.ScrollBarInset.ScrollBar
	end
	if o.Rect then
		Kit.place(s, o.Rect[1], o.Rect[2], o.Rect[3], o.Rect[4])
	end
	s.Parent = parent
	return s
end

-- fixed grid inside a vertical scroll, no layout objects: cells get Scale positions against an explicit CanvasSize,
-- so their size never depends on the automatic canvas (a UIGridLayout with Scale cells in an auto-sized canvas
-- shrinks them to fit). vw, vh = scroll size in px; aspect = cell w / h. Returns { Count(n), Place(gui, i) }:
-- call Count with the number of shown cells first, then Place each (1-based order).
function Kit.cellGrid(scroll, cols, aspect, vw, vh)
	scroll.AutomaticCanvasSize = Enum.AutomaticSize.None
	local cellH = math.max(1, vw - 6) / cols / aspect -- px (6 = scroll bar inset)
	local g = { CanvasH = vh }
	function g.Count(n)
		g.CanvasH = math.max(vh, math.max(1, math.ceil(n / cols)) * cellH)
		-- CanvasSize Scale is measured against the scroll's PARENT, not its window, so a Scale canvas came out wider
		-- than the window and cut the last column; X = 0 makes the canvas exactly the window width, Y is plain px
		scroll.CanvasSize = UDim2.new(0, 0, 0, g.CanvasH)
	end
	function g.Place(gui, i)
		local c, r = (i - 1) % cols, (i - 1) // cols
		gui.Position = UDim2.fromScale((c + 0.5) / cols, (r + 0.5) * cellH / g.CanvasH)
		gui.Size = UDim2.fromScale(1 / cols, cellH / g.CanvasH)
	end
	g.Count(0)
	return g
end

-- vertical or horizontal list (no padding: rows inset their own content)
function Kit.list(scroll, horizontal)
	local l = Instance.new("UIListLayout")
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.FillDirection = if horizontal then Enum.FillDirection.Horizontal else Enum.FillDirection.Vertical
	l.HorizontalAlignment = if horizontal then Enum.HorizontalAlignment.Left else Enum.HorizontalAlignment.Center
	l.VerticalAlignment = if horizontal then Enum.VerticalAlignment.Center else Enum.VerticalAlignment.Top
	l.Padding = UDim.new(0, 0)
	l.Parent = scroll
	return l
end

-- list row with a fixed aspect (w / h) and full canvas width; horizontal lists use height-dominant cells
function Kit.row(scroll, name, aspect, order, horizontal)
	local r = UITheme.frame(scroll, { Name = name, Transparency = 1, ZIndex = scroll.ZIndex + 1, LayoutOrder = order or 0 })
	r.Size = if horizontal then UDim2.fromScale(0.3, 1) else UDim2.fromScale(1, 1) -- the aspect sets the height (0.3 squeezed the rows of a short phone list)
	local a = UITheme.aspect(r, aspect)
	a.DominantAxis = if horizontal then Enum.DominantAxis.Height else Enum.DominantAxis.Width
	return r
end

---------------------------------------------------------------------------------------------------------- pets
function Kit.rarityColor(r)
	local def = PetsConfig.Rarities[r or ""]
	return if def then def.Color else C.CharcoalLight
end

function Kit.rarityTier(r)
	local def = PetsConfig.Rarities[r or ""]
	return if def then def.Tier else 0
end

function Kit.sizeScale(sizeTier)
	local s = PetsConfig.Sizes[sizeTier or "Normal"]
	return if s then s.Scale else 1
end

-- Day 17: the rarity's card background (PetsConfig.Rarities[r].Bg, top to bottom, evenly spaced); k lifts it toward white
function Kit.raritySeq(rarity, k)
	local def = PetsConfig.Rarities[rarity or ""]
	local cols = if def and def.Bg then def.Bg else { UITheme.shade(Kit.rarityColor(rarity), 0.25), UITheme.shade(Kit.rarityColor(rarity), -0.12) }
	local keys = {}
	for i, c in cols do
		table.insert(keys, ColorSequenceKeypoint.new((i - 1) / (#cols - 1), if k and k > 0 then UITheme.shade(c, k) else c))
	end
	return ColorSequence.new(keys)
end

-- rarity gradient background on a frame (light top, deep bottom)
function Kit.rarityFill(gui, rarity, k)
	local g = UITheme.gradient(gui, { C.White, C.White }, 90)
	g.Color = Kit.raritySeq(rarity, k and k - 0.25)
	return g
end

function Kit.viewport(parent, name, rect, z)
	local vf = Instance.new("ViewportFrame")
	vf.Name = name or "View"
	vf.AnchorPoint = CENTER
	vf.BackgroundTransparency = 1
	vf.BorderSizePixel = 0
	vf.ZIndex = z or (parent.ZIndex + 1)
	vf.Ambient = Color3.fromRGB(220, 220, 230)
	vf.LightColor = Color3.fromRGB(255, 255, 255)
	vf.LightDirection = Vector3.new(-0.5, -1, -0.7)
	if rect then
		Kit.place(vf, rect[1], rect[2], rect[3], rect[4])
	else
		vf.Position = UDim2.fromScale(0.5, 0.5)
		vf.Size = UDim2.fromScale(1, 1)
	end
	vf.Parent = parent
	return vf
end

local PITCH = math.rad(-12)

-- Day 6: camera distance that fits a model's BOX into a frame of the given aspect for this yaw and pitch (the eight
-- corners are projected). The old fit used the bounding sphere, which left a pet at about half the size of its cell.
local function fitDistance(size, yaw, pitch, aspect, fov)
	local t = math.tan(math.rad(fov / 2))
	local inv = (CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0)):Inverse()
	local need = 0
	for sx = -1, 1, 2 do
		for sy = -1, 1, 2 do
			for sz = -1, 1, 2 do
				local c = inv * Vector3.new(sx * size.X / 2, sy * size.Y / 2, sz * size.Z / 2)
				need = math.max(need, c.Z + math.abs(c.Y) / t, c.Z + math.abs(c.X) / (t * aspect))
			end
		end
	end
	return math.max(need, 0.5)
end
Kit.fitDistance = fitDistance

-- static camera fitted to a model (render-once preview for grids). aspect = viewport w / h (default 1). zoom = share
-- of the fitting distance (default 1.08 = the whole model with a margin; under 1 = a closer portrait that lets wing
-- tips and tails run off the frame, as pet cells do in the reference UIs); a portrait also aims a little above centre,
-- toward the head.
local function frameModel(vf, model, yaw, aspect, zoom)
	model:PivotTo(CFrame.new())
	local cf, size = model:GetBoundingBox()
	model.Parent = vf
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	cam.Parent = vf
	vf.CurrentCamera = cam
	local z = zoom or 1.08
	local dist = fitDistance(size, yaw, PITCH, math.max(aspect or 1, 0.2), 30) * z
	local aim = cf.Position + Vector3.new(0, if z < 1 then size.Y * 0.05 else 0, 0)
	cam.CFrame = CFrame.new(aim) * CFrame.Angles(0, yaw, 0) * CFrame.Angles(PITCH, 0, 0) * CFrame.new(0, 0, dist)
end

local function glyphFallback(vf, text)
	local old = vf.Parent:FindFirstChild("Glyph_" .. vf.Name)
	if old then -- a repaint of the same viewport replaces its glyph
		old:Destroy()
	end
	local l = UITheme.label(vf.Parent, { Name = "Glyph_" .. vf.Name, Text = text or "?", Size = vf.Size, Position = vf.Position, ZIndex = vf.ZIndex + 1, Stroke = 0.1 })
	l.Size = UDim2.fromScale(vf.Size.X.Scale * 0.6, vf.Size.Y.Scale * 0.6)
	return l
end

-- static pet picture. silhouette = dark #181A22 shape (locked index entries). zoom: see frameModel (default 0.74, a
-- portrait: Day 6, pets fill their cells). Returns true when a model was placed.
function Kit.petPicture(vf, speciesId, sizeTier, mutMod, silhouette, zoom)
	local m = pv()
	local def = PetsConfig.Get(tostring(speciesId or ""))
	if m and type(m.BuildPetModel) == "function" and def then
		local ok, model = pcall(m.BuildPetModel, def.Id, 1, if silhouette then "None" else (mutMod or "None"), true)
		if ok and typeof(model) == "Instance" and model:IsA("Model") then
			if silhouette then
				vf.Ambient = C.Locked
				vf.LightColor = Color3.new(0, 0, 0)
				vf.ImageColor3 = Color3.fromRGB(70, 74, 90)
			end
			local ok2 = pcall(frameModel, vf, model, math.pi - 0.45, 1, zoom or 0.74)
			if ok2 then
				local old = vf.Parent and vf.Parent:FindFirstChild("Glyph_" .. vf.Name)
				if old then
					old:Destroy()
				end
				return true
			end
			model:Destroy()
		end
	end
	glyphFallback(vf, if silhouette or not def then "?" else string.sub(def.Name, 1, 1))
	return false
end

-- rotating preview through PetVisualController (inspection card, egg reveal). Returns a cleanup function.
function Kit.petPreview(vf, speciesId, sizeTier, mutMod)
	local m = pv()
	if m and type(m.CreateViewportPreview) == "function" and PetsConfig.Get(tostring(speciesId or "")) then
		local ok, stop = pcall(m.CreateViewportPreview, vf, speciesId, 1, mutMod or "None")
		if ok and type(stop) == "function" then
			return stop
		end
	end
	local def = PetsConfig.Get(tostring(speciesId or ""))
	local l = glyphFallback(vf, if def then string.sub(def.Name, 1, 1) else "?")
	return function()
		l:Destroy()
	end
end

function Kit.wingPreview(vf, tier)
	local m = pv()
	if m and type(m.CreateWingPreview) == "function" then
		local ok, stop = pcall(m.CreateWingPreview, vf, tier)
		if ok and type(stop) == "function" then
			return stop
		end
	end
	local l = glyphFallback(vf, "🕊")
	return function()
		l:Destroy()
	end
end

-- box fit (not a bounding sphere) so wide, flat models such as wings fill the frame. aspect = viewport w / h in px.
local function frameTight(vf, model, yaw, aspect)
	model:PivotTo(CFrame.new())
	local cf, size = model:GetBoundingBox()
	model.Parent = vf
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	cam.Parent = vf
	vf.CurrentCamera = cam
	local t = math.tan(math.rad(15))
	local w = math.abs(size.X * math.cos(yaw)) + math.abs(size.Z * math.sin(yaw))
	local dist = math.max(size.Y / 2 / t, w / 2 / (t * math.max(aspect or 1, 0.2))) * 1.08 + size.Z / 2
	cam.CFrame = CFrame.new(cf.Position) * CFrame.Angles(0, yaw, 0) * CFrame.Angles(PITCH * 0.5, 0, 0) * CFrame.new(0, 0, dist)
end

-- static wing picture from ReplicatedStorage.Assets.Wings.<WingsConfig Id> (Model or MeshPart), framed tight; falls
-- back to the rotating PetVisualController preview. Returns a cleanup function.
function Kit.wingPicture(vf, tier, aspect)
	local def = WingsConfig.List[tier]
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local folder = assets and assets:FindFirstChild("Wings")
	local src = def and folder and folder:FindFirstChild(def.Id)
	if src and (src:IsA("Model") or src:IsA("BasePart")) then
		local model = src:Clone()
		if model:IsA("BasePart") then -- a bare mesh: wrap it so PivotTo / GetBoundingBox work
			local wrap = Instance.new("Model")
			model.Parent = wrap
			model = wrap
		end
		if pcall(frameTight, vf, model, 0.3, aspect) then
			return function() end
		end
		model:Destroy()
	end
	return Kit.wingPreview(vf, tier)
end

-- static model clone from ReplicatedStorage.Assets.<folder>.<name> (eggs); false when missing
function Kit.assetPicture(vf, folder, name, yaw)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local f = assets and assets:FindFirstChild(folder)
	local src = f and f:FindFirstChild(name)
	if not (src and src:IsA("Model")) then
		return false
	end
	local ok = pcall(function()
		frameModel(vf, src:Clone(), yaw or (math.pi - 0.45))
	end)
	return ok
end

-- "★★★" rank for a rarity tier (1..7)
function Kit.stars(rarity)
	return string.rep("★", math.clamp(Kit.rarityTier(rarity), 1, 7)) -- Day 17: 13 rarities; the row still fits 7 stars
end

-- owned pet records sorted best-first: { Uid, Pet, Def, Equipped, Slot }
function Kit.ownedPets()
	local p = Kit.Profile()
	local owned = if type(p.OwnedPets) == "table" then p.OwnedPets else {}
	local eq = if type(p.EquippedPets) == "table" then p.EquippedPets else {}
	local slots = if type(p.PlotSlots) == "table" then p.PlotSlots else {}
	local slotOf = {}
	for i, s in slots do
		if type(s) == "table" and type(s.PetUid) == "string" and s.PetUid ~= "" then
			slotOf[s.PetUid] = i
		end
	end
	local eqSet = {}
	for _, u in eq do
		eqSet[u] = true
	end
	local list = {}
	for uid, pet in owned do
		if type(pet) == "table" then
			table.insert(list, { Uid = uid, Pet = pet, Def = PetsConfig.Get(tostring(pet.SpeciesId)), Equipped = eqSet[uid] == true, Slot = slotOf[uid] })
		end
	end
	local function sizeRank(k)
		local s = PetsConfig.Sizes[k]
		return if s then s.Rank else 1
	end
	table.sort(list, function(a, b)
		local ua = if a.Equipped then 2 elseif a.Slot then 1 else 0
		local ub = if b.Equipped then 2 elseif b.Slot then 1 else 0
		if ua ~= ub then
			return ua > ub
		end
		local ra, rb = Kit.rarityTier(a.Pet.Rarity), Kit.rarityTier(b.Pet.Rarity)
		if ra ~= rb then
			return ra > rb
		end
		local sa, sb = sizeRank(a.Pet.SizeTier), sizeRank(b.Pet.SizeTier)
		if sa ~= sb then
			return sa > sb
		end
		local na, nb = (a.Def and a.Def.Name) or "", (b.Def and b.Def.Name) or ""
		if na ~= nb then
			return na < nb
		end
		return tostring(a.Uid) < tostring(b.Uid)
	end)
	return list, slotOf, eqSet
end

---------------------------------------------------------------------------------------------------------- overlays
-- dim overlay inside a modal body with a centred dark card. o: Name, W, H (card size in body fractions), Title,
-- TapOutside (tap on the dim closes).
-- Returns (card, close). The overlay eats taps behind it.
function Kit.overlay(body, o)
	o = o or {}
	local dim = Instance.new("TextButton")
	dim.Name = o.Name or "Overlay"
	dim.AnchorPoint = CENTER
	dim.Position = UDim2.fromScale(0.5, 0.5)
	dim.Size = UDim2.fromScale(1.04, 1.04)
	dim.Text = ""
	dim.AutoButtonColor = false
	dim.BackgroundColor3 = C.Black
	dim.BackgroundTransparency = 0.35
	dim.BorderSizePixel = 0
	dim.ZIndex = body.ZIndex + 40
	dim.Selectable = false
	dim:SetAttribute("ModalBackdrop", true) -- tools/gates/ui_probe.luau: buttons under it are covered, not tap conflicts
	dim.Parent = body
	UITheme.corner(dim, 0.03)
	local card = Kit.card(dim, { Name = "Card", Rect = { 0.5, 0.5, o.W or 0.6, o.H or 0.6 }, Tone = "Row", Corner = 0.04, ZIndex = dim.ZIndex + 1 })
	card.Active = true
	if o.Title then
		UITheme.header(card, o.Title, o.Header or "HeaderBlue", 0.2, 0.04)
	end
	local closed = false
	local function close()
		if closed then
			return
		end
		closed = true
		dim:Destroy()
	end
	if o.TapOutside then -- the card is Active, so only taps on the dim around it close
		dim.Activated:Connect(close)
	end
	return card, close, dim
end

-- yes / no confirm. d = body dims. Calls onYes once when YES is pressed. yesKind: button colour (default Red, for
-- deletes; a merge is not a loss)
function Kit.confirm(body, d, text, yesText, onYes, yesKind)
	local h = math.max(0.62, math.min(0.9, d.T * 2 + 0.36))
	local card, close = Kit.overlay(body, { Name = "Confirm", W = 0.62, H = h, TapOutside = true })
	local bh = Kit.tap(d, 0.13, h) * 1.0
	Kit.text(card, { Name = "Question", Text = text, Rect = { 0.5, (1 - bh - 0.1) / 2 + 0.03, 0.88, 1 - bh - 0.22 } })
	local by = 1 - 0.06 - bh / 2
	Kit.button(card, { Name = "No", Text = "CANCEL", Kind = "Slate", Rect = { 0.27, by, 0.4, bh }, OnActivated = close })
	Kit.button(card, {
		Name = "Yes",
		Text = yesText or "YES",
		Kind = yesKind or "Red",
		Rect = { 0.73, by, 0.4, bh },
		OnActivated = function()
			close()
			onYes()
		end,
	})
	return close
end

return Kit
