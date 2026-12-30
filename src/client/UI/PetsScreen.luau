--!nocheck
-- PetsScreen (S5, Wave 2; REF-179 / REF-180, master prompt 4.3 "Pet Bag & Stat Inspection Card").
--   Grid: rounded charcoal grid of rarity-bordered square tiles (static 3D picture, lock icon, GIANT / COLOSSAL
--   ribbon, mutation tag, green paw badge when equipped, "PEN" badge when it lives in the pen). Tabs All / Equipped /
--   In Pen (key Pedestals). Bottom bar: lime Equip Best (EquipBest), trash = multi-select delete mode (DeletePet { Uids } in
--   chunks of 32 after a confirm), Auto-Delete (opens "AutoDelete"; locked until AutoDeleteUnlocked), lock toggle
--   for the selected pet (LockPet), pills Equipped x/1, Pedestals x/MaxPedestals, Bag x/BagCapacity.
--   Inspection card (right column; on phones it covers the grid with a BACK button): rotating ViewportFrame, star
--   rank, name, rarity badge, size (1x / 1.75x / 2.5x), mutation, 4 stat rows from PetsConfig.EquipStatsFor and the
--   pedestal income (LuckMath.PedestalIncome); buttons Equip / Unequip, Merge x3 (MergePets) and Delete.
--   Day 17 (owner: "Pets shouldnt automatically go into the pen, players should add it themselves"): the card's pen button
--   is PLACE IN PEN (SetPedestals { Uid }: the first free space) / REMOVE FROM PEN ({ Slot, Uid = "" }) / FLIES WITH YOU
--   (equipped, off). A full pen makes it SWAP INTO PEN: the grid switches to In Pen and the pen pet tapped next goes back
--   to the bag for it. args.PlaceSlot (WorldBillboards: an empty pen space was tapped) places on that space instead;
--   args.Select (a filled one) opens on its pet.
-- UI LOCK (2026-12-17, References/H_Lobby_UI_Lock/LOCK_GUIDE.md): the LAYOUT is Tap Simulator REBORN's (TSR-05): the
--   filter pills in the header band, the grid panel on the left 68 % with its bottom row (Equip Best, trash / auto /
--   lock, the counters) inside it, the selected pet's stat card on the right 30 % at full height with Equip and Delete
--   along its foot. The SKIN is Throw Food For Animals': charcoal well, clean top-lit rarity tiles with a thin edge.
--   No purple interior, no dot pattern, no thick black rings. Do not change it without the owner.
-- Day 20 (owner: "remove pet equipping entirely", "add sorting", "Place Best in Pen", "border = modifier, background =
--   rarity, size as subtext", "no x40, pets only earn money"): tabs All / In Pen / Bag and a SORT pill (Money/s, Rarity,
--   Newest, Size, Name) in the header; a tile is its rarity fill with a modifier-coloured border (Rainbow cycles), the
--   size word under the picture and the pet's money a second at the foot; the bar's lime button is PLACE BEST (HubAction
--   PlaceBest); the card shows money / s, odds and size, with Place / Take Out, Merge, Lock and Delete.
-- Day 22 (owner's north star, docs/NORTH_STAR.md): Tap Simulator REBORN's layout AND look replace the UI LOCK skin above;
--   no phone overlay card and no BACK button any more: the stat card is the tilted 3D card beside the panel on every
--   screen (see the note at PetsScreen.Window and docs/PETS_SCREEN_PLAN.md).
-- 2026-12-25 (owner: "Have a better way of displaying which pets are currently being equipped / placed"): the pen row stands
--   over the grid: "In Your Pen 3/4", what they earn together, and one place for each pen space he owns, with its pet or a
--   plus. A plus aims Place In Pen at that space; while a pet waits for a swap the row's pets hop on gold plates. In the grid
--   every pet has one cell now, and those in the pen a lime frame and a tick (the 2 x 2 heroes and the P1 pills are gone).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local STOCK = require(Config:WaitForChild("ShopConfig")).Bundles.ReleaseBundle.Stock -- how many Angel Capybaras there are
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))
local TierMoments = require(script.Parent:WaitForChild("TierMoments"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))
-- Day 21 (qa/canvas/15-pet-animations): tells PetVisualController's live pets what the player does (tile hover and press,
-- Place in Pen, Lock, the Delete button hovered)
local function petLife(fn, ...)
	local pv = Kit.PV()
	if pv and type(pv[fn]) == "function" then
		pv[fn](...)
	end
end
local TweenService = game:GetService("TweenService")

local PetsScreen = {}
-- Day 22 (owner's north star, docs/NORTH_STAR.md and docs/PETS_SCREEN_PLAN.md: "Where is the tilted / 3d Pets look? Where
-- is the creative UI showing stats"): Tap Simulator REBORN's Pets screen, measured on TSR-05. One layout on PC and
-- phone: the grid panel (ScreenManager Look "TSR": title, sort pill and the turned X straddle its top edge, a darker
-- turned plate behind it) and beside it the stat card, a tilted 3D card (Kit.card3D) as tall as the window. Tiles are
-- round rarity fills with rays; the bottom bar (Place Best, a tool pill, a counter pill) hangs over the panel's bottom
-- edge. The card's stats are meters that fill.
PetsScreen.Window = { Look = "TSR", Size = { 0.54, 0.7 }, Side = { Aspect = Kit.CARD3D.Aspect } }

local C = UITheme.Colors
local MAX_BATCH = 32
local FILL = 0.004 -- s of tile building a frame: a bag of 60 pets built at once stood still for 1.6 s on open
local STEP = 0.035 -- s between two tiles as the window opens: each rises into its place as it is made
local PEN = { Color3.fromHex("#A4FF6E"), Color3.fromHex("#10AE5A") } -- the pen row's face: the Shop's green
local PLACED = UITheme.TSRButton.Lime[2] -- the frame of a pet that stands in the pen
local seen = nil -- uids already shown in an earlier open this session (nil until the first open); others get NEW

-- Day 20: a pet's number is the money it earns a second in the pen; since 2026-12-29 with everything he has, so it is the number of
-- the sign over the pet, and the cards add up to the pen's
local function petIncome(pet, idx)
	return Kit.PetIncome(pet, idx)
end
local function moneyText(v)
	return "$" .. UITheme.fmtShort(v) .. "/s"
end
local SORTS = { { Key = "Money", Text = "MONEY/s" }, { Key = "Rarity", Text = "RARITY" }, { Key = "Newest", Text = "NEWEST" },
	{ Key = "Size", Text = "SIZE" }, { Key = "Name", Text = "NAME" } }
local lastSort = 1 -- kept while he plays, so the window opens as he left it

local function fx(d, u) -- height units -> width fraction of the body
	return u / d.A
end

-- a tile's parts that only some pets need, each made the first time it is wanted: with all of them a tile was 250
-- instances and 15 ms of a PC's time (measured 2026-12-22). part() shows or hides one and returns it once it exists
local PART = {
	Lock = function(t, z)
		return UITheme.icon(t.Inner, "icon_lock", { Name = "Lock", ZIndex = z })
	end,
	Mut = function(t, z) -- Day 20: the size word under the picture; the modifier is the border's colour
		return Kit.textStyle(Kit.text(t.Inner, { Name = "Size", Text = "", Color = C.Gold, Rect = { 0.5, 0.66, 0.9, 0.13 }, ZIndex = z, Stroke = 0.14 }), "Gold")
	end,
	New = function(t, z)
		return Kit.tsrPill(t.Inner, { Name = "New", Kind = "Pink", Text = "NEW", Size = UDim2.fromScale(0.5, 0.2), Position = UDim2.fromScale(0.3, 0.14), ZIndex = z + 1 })
	end,
	Plate = function(t) -- behind the tile, which shrinks a little to show it as a frame (paintTile)
		local plate = UITheme.frame(t.Cell, { Name = "Plate", Size = UDim2.fromScale(0.985, 0.985), ZIndex = t.Cell.ZIndex })
		UITheme.corner(plate, 0.18)
		return plate
	end,
	Tick = function(t, z)
		return UITheme.icon(t.Inner, "icon_check", { Name = "Tick", Size = UDim2.fromScale(0.38, 0.38), Position = UDim2.fromScale(0.87, 0.13), ZIndex = z })
	end,
	Mark = function(t, z)
		local mark = UITheme.frame(t.Inner, { Name = "Mark", Color = C.Black, Transparency = 0.45, Size = UDim2.fromScale(1, 1), ZIndex = z + 4 })
		UITheme.corner(mark, 0.16)
		t.MarkText = Kit.text(mark, { Name = "X", Text = "✕", Color = Color3.fromRGB(255, 80, 80), Rect = { 0.5, 0.5, 0.6, 0.6 }, ZIndex = mark.ZIndex + 1, Stroke = 0.12 })
		return mark
	end,
}
local function part(t, name, want)
	if want and not t[name] then
		t[name] = PART[name](t, t.Inner.ZIndex + 4)
	end
	if t[name] then
		t[name].Visible = want
	end
	return t[name]
end

-- one tile of the grid or the pen row: Cell > Tile (TextButton, the rarity fill), and over it Cell > Inner (see-through, does not
-- clip; tools/fullbag_probe.py counts the View frames under an Inner) > View, ViewInk, ViewShadow and the badges.
-- TSR-05: a round tile, its rarity's world in it (TierScene), a dark edge in the fill's deep shade (the modifier's colour
-- when the pet has one) and a light line inside it; white edge on the picked one. No dark inner plate, no pattern.
local function makeTile(parent, e, onTap, wake) -- wake: the clock time from which its world moves
	local cell = UITheme.frame(parent, { Name = e.Uid, Transparency = 1, ZIndex = parent.ZIndex + 1 })
	local b = Instance.new("TextButton")
	b.Name = "Tile"
	b.AnchorPoint = Kit.CENTER
	b.Position = UDim2.fromScale(0.5, 0.5)
	b.Size = UDim2.fromScale(0.92, 0.92)
	b.Text = ""
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.ZIndex = cell.ZIndex + 1
	b.ClipsDescendants = true -- the rays are cut at the tile's edge (tiles never turn)
	b.Parent = cell
	-- Day 24 (owner: the pet backgrounds' colours "dont match"): TSR-05's tile, Kit.tsrTile. A bright bezel in the
	-- rarity's hue on a thin deep edge, a white line inside it and a face dark at its top and foot, lit behind the pet;
	-- Inner is that face
	-- Day 27 (owner: "animated backgrounds for especially higher level pets"): every rarity's own moving world (TierScene)
	-- fills the face in place of the rays and the halo
	local tt = Kit.tsrTile(b, e.Pet.Rarity, { Corner = 0.16, Bare = true })
	-- Day 25 (owner, 2026-12-19: pets "pop out and become 3D", TSR-02 / TSR-05): the picture and everything on it sit on
	-- "Inner", a layer the tile's size over the tile that does not clip, so the pet (an ink outline and a soft shadow,
	-- Kit.popOut) stands a little taller than its tile, and a tall pet (Balloon Piglet's balloons) breaks the top edge into
	-- the gap above
	local inner = UITheme.frame(cell, { Name = "Inner", Transparency = 1, Size = b.Size, Position = b.Position, ZIndex = b.ZIndex + 1 })
	local pop = TierScene.Pop(e.Pet.Rarity) -- its world shows on both sides of it
	local view = Kit.viewport(inner, "View", { 0.5, 0.45, pop, 1.1 * pop }, inner.ZIndex + 2)
	Kit.popOut(view, { Grow = 0.03, Shadow = 0.35 })
	local scene = TierScene.Mount(tt.Face, e.Pet.Rarity, { Species = e.Pet.SpeciesId, Front = inner, FrontZIndex = inner.ZIndex + 3, Corner = 0.118, Edge = tt.Rim, After = wake })
	petLife("RegisterTile", view)
	-- Day 20: the money line at the foot, the tile's full width and centred, so nothing is cut at the tile's edge
	-- Day 24: TSR's words are flat colours in one dark teal outline (Kit.TEXT), not pastel gradients on black
	local mult = Kit.text(inner, { Name = "Mult", Text = "", Color = C.Cash, Rect = { 0.5, 0.85, 0.94, 0.22 }, ZIndex = inner.ZIndex + 4, Stroke = 0.18 })
	Kit.textStyle(mult, "Cash")
	-- motion: a tile lifts under the mouse and sinks under a press
	local lift = Instance.new("UIScale")
	lift.Name = "Lift"
	lift.Parent = cell
	local over = false
	local function spring(to, kick)
		if UITheme.spring then
			UITheme.spring.set(lift, to, kick)
		end
	end
	b.MouseEnter:Connect(function()
		over = true
		spring(1.07, 3)
		petLife("LiveTile", view, true)
	end)
	b.MouseLeave:Connect(function()
		over = false
		spring(1, 3)
		petLife("LiveTile", view, false)
	end)
	b.MouseButton1Down:Connect(function()
		spring(0.94, -0.6)
		petLife("PreviewReact", view, "press")
	end)
	b.MouseButton1Up:Connect(function()
		spring(if over then 1.07 else 1, 3)
	end)
	b.Activated:Connect(function()
		onTap(e.Uid)
	end)
	return {
		Cell = cell,
		Button = b,
		Inner = inner,
		Tile = tt,
		Scene = scene,
		Edge = C.Black, -- the border's colour while not selected (paintTile: the modifier's, else the rarity's deep shade)
		MultText = mult,
		Stroke = tt.Edge,
		Light = tt.Light,
		Line = tt.Line,
		View = view,
		Pictured = false,
		Key = nil,
	}
end

function PetsScreen.Build(body, args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local reduced = UITheme.Motion ~= nil and UITheme.Motion.reduced == true
	-- the stat card stands beside the panel (api.Side). A window without a side area keeps the body's right 30 % for it
	local side = api.Side or Kit.box(body, "SideFallback", { 0.85, 0.5, 0.3, 1 }, body.ZIndex + 3)
	local leftW = if api.Side then 1 else 0.68
	local pad = (d.PH - d.H) / 2 -- px between the body and the panel's edge
	local barH = Kit.tap(d, 0.105)
	-- TSR-05: the bottom bar hangs over the panel's bottom edge, over the last row of tiles. A phone's window ends at
	-- the safe area, so there the bar stays inside the panel and the grid ends above it
	local barBottom = if d.Phone then 1 else 1 + pad / d.H + barH * 0.45
	local by = barBottom - barH / 2
	-- Target = pen space a placed pet goes to (nil = the first free); SwapUid = the pet waiting for a pen pet to swap with;
	-- HopAt = when the pen row's pets last hopped one after another
	local S = { Alive = true, Filling = false, HopAt = -math.huge, Born = os.clock(), Sort = lastSort, Selected = nil, DeleteMode = false, Marked = {}, Fresh = {}, Target = type(args) == "table" and tonumber(args.PlaceSlot) or nil, SwapUid = nil }

	---------------------------------------------------------------------------------------------- header band
	-- Day 21 (owner: "What is the point of the bag feature? just remove it and only have the inventory"): one list, no
	-- filter tabs. TSR-05 has its sort icons after the title: the SORT pill sits there, the mode line after it
	local t = d.Tabs
	local sortW = math.min(t.H * 4.4, t.W * 0.5)
	local sortH = if d.Touch then math.max(t.H, math.min(d.HH * 0.9, 46)) else t.H -- a full tap on touch
	local sortBtn = Kit.button(body, { Name = "Sort", Text = "", Kind = "Navy", TSR = true, ZIndex = body.ZIndex + 6,
		Rect = { (t.X0 + sortW / 2) / d.W, t.CY / d.H, sortW / d.W, sortH / d.H }, OnActivated = function()
			S.Sort = S.Sort % #SORTS + 1
			lastSort = S.Sort
			Kit.Sfx("UIClick")
			S.RefreshGrid()
		end })
	local modeX0 = t.X0 + sortW + 0.012 * d.PW
	local modeW = math.max(t.X0 + t.W - modeX0, 1)
	local modeText = Kit.text(body, { Name = "Mode", Text = "", Color = C.Gold, Rect = { (modeX0 + modeW / 2) / d.W, t.CY / d.H, modeW / d.W, t.H * 0.8 / d.H } })
	Kit.textStyle(modeText, "Gold")

	---------------------------------------------------------------------------------------------- grid
	-- Day 25 (a full bag: the bar hid the bottom row's tiles, ui_probe overlaps p38 / p45 / p49): on PC too the grid
	-- ends above the bar, which still hangs over the panel's edge
	local gridBottom = (if d.Phone then 1 else barBottom) - barH - 0.025
	local gridBg = Kit.box(body, "GridBg", { leftW / 2, gridBottom / 2, leftW, gridBottom }, body.ZIndex + 1) -- TSR-05: tiles sit on the panel, no tray
	local bgW, bgH = leftW * d.W, gridBottom * d.H -- px
	local rowH = math.max(0.17 * d.H, 60) -- px the pen row takes over the grid
	local gridTop = if d.Phone then 0 else rowH -- on a phone the row lies over the head of the grid's canvas
	local scroll = Kit.scroll(gridBg, { Name = "Grid", Rect = { 0.5, (gridTop + bgH) / 2 / bgH, 1, 1 - gridTop / bgH } })
	local gridPx = bgW - 8
	local cols = math.clamp(math.floor(gridPx / (if d.Touch then 58 else 128)), 4, 8) -- TSR-05: 7 columns of 138 px on a 1080p screen
	local sizeWord = gridPx / cols >= 84 -- a phone's 60 px tile has no room for "COLOSSAL" at 12 px: the card says it
	local cellGrid = (function(vw, vh, head) -- cells are square; head = px of the canvas over the first row
		scroll.AutomaticCanvasSize = Enum.AutomaticSize.None
		local cellH = math.max(1, vw - 6) / cols -- px (6 = scroll bar inset)
		local top = head + cellH * 0.07 -- Day 25: room over the first row for the pets' heads that break their tiles' top edge
		local g = { CanvasH = vh }
		function g.Count(n)
			g.CanvasH = math.max(vh, top + math.ceil(n / cols) * cellH)
			scroll.CanvasSize = UDim2.new(0, 0, 0, g.CanvasH)
		end
		function g.At(i) -- px on the canvas: the middle of place i and half its height
			return top + ((i - 1) // cols + 0.5) * cellH, cellH / 2
		end
		function g.Place(gui, i)
			local y = g.At(i)
			gui.Position = UDim2.fromScale(((i - 1) % cols + 0.5) / cols, y / g.CanvasH)
			gui.Size = UDim2.fromScale(1 / cols, cellH / g.CanvasH)
		end
		g.Count(0)
		return g
	end)(bgW, bgH - gridTop, rowH - gridTop) -- the grid ends above the bar on every device
	local room = (bgH - rowH) / bgH -- the share of GridBg under the pen row
	local empty = Kit.text(gridBg, { Name = "Empty", Text = "No pets yet. Fly and save some!", Rect = { 0.5, 1 - 0.4 * room, 0.8, 0.14 * room }, Stroke = 0.1 })
	-- Day 5: a big paw over the empty-state line (a child of the label, so it shows and hides with it)
	UITheme.icon(empty, "icon_pets", { Name = "Paw", Size = UDim2.fromScale(0.5, 2.4), Position = UDim2.fromScale(0.5, -1.55), ZIndex = empty.ZIndex })
	empty.Visible = false

	-- a see-through button; the caller puts the picture on it
	local function bareButton(parent, name, x, w, onAct)
		local b = Instance.new("TextButton")
		b.Name = name
		b.AnchorPoint = Kit.CENTER
		b.Position = UDim2.fromScale(x, 0.5)
		b.Size = UDim2.fromScale(w, 1)
		b.BackgroundTransparency = 1
		b.Text = ""
		b.AutoButtonColor = false
		b.ZIndex = 2
		b:SetAttribute("Bare", true)
		b.Parent = parent
		if UITheme.pressFx then
			UITheme.pressFx(b)
		end
		b.Activated:Connect(onAct)
		if UITheme.QAActions then
			UITheme.QAActions[b] = onAct
		end
		return b
	end

	---------------------------------------------------------------------------------------------- the pen row
	-- One place for each pen space he owns (4 to 10). Its pet stands there in the grid's own tile before its rarity's sky as
	-- a still picture: the row adds up to ten tiles and no moving world. Ten places are wider than a phone: they scroll.
	-- On a phone the row goes up with the grid, which would show no more than a row and a half under it.
	local stripH = rowH - 6
	local gapPx, headW, fullPlace = stripH * 0.08, stripH * 1.62, math.max(stripH * 0.94, 51) -- 51: a place's tile stays a full tap in the gold frame too
	local stripW = math.min(bgW - 8, headW + 3 * gapPx + Kit.Num("MaxPedestals", 4) * fullPlace) -- as long as his pen, no empty end
	local stripX = (4 + stripW / 2) / bgW
	local strip = Kit.face(gridBg, { stripX, rowH / 2 / bgH, stripW / bgW, stripH / bgH }, PEN, stripW, stripH, nil, nil, 0.2, stripH * 0.5)
	strip.Name, strip.ZIndex = "PenRow", scroll.ZIndex + 1
	if d.Phone then
		gridBg.ClipsDescendants = true
		scroll:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
			strip.Position = UDim2.fromScale(stripX, (rowH / 2 - scroll.CanvasPosition.Y) / bgH)
		end)
	end
	local head = UITheme.frame(strip, { Name = "Head", Color = Color3.fromRGB(8, 10, 18), Transparency = 0.45, Size = UDim2.fromScale(headW / stripW, 0.84), Position = UDim2.fromScale((gapPx + headW / 2) / stripW, 0.5), ZIndex = strip.ZIndex + 1 })
	UITheme.corner(head, 0.18)
	Kit.textStyle(Kit.text(head, { Name = "Words", Text = "In Your Pen", Rect = { 0.5, 0.2, 0.9, 0.32 }, Stroke = 0.13 }), "Name")
	local penCount = Kit.textStyle(Kit.text(head, { Name = "Count", Rect = { 0.5, 0.5, 0.9, 0.32 }, Stroke = 0.13 }), "Name")
	local penSum = Kit.textStyle(Kit.text(head, { Name = "Sum", Rect = { 0.5, 0.8, 0.94, 0.32 }, Stroke = 0.13 }), "Cash")
	local placesW = stripW - headW - 3 * gapPx
	-- the lane cuts what is in it and reaches over the strip's top edge, so a hopping pet keeps its head
	local laneH, restY = 1.2, 0.7 / 1.2 -- in strip heights; the middle of the strip, in the lane
	local lane = Kit.scroll(strip, { Name = "Places", Horizontal = true, Rect = { 1 - (gapPx + placesW / 2) / stripW, 1 - laneH / 2, placesW / stripW, laneH } })
	lane.AutomaticCanvasSize = Enum.AutomaticSize.None
	lane.HorizontalScrollBarInset, lane.ScrollBarThickness = Enum.ScrollBarInset.None, 4 -- over the tiles' foot: a phone has no px for it
	local places = {} -- [k] = { Cell, Well, Edge, Free (the plus), X, Y }
	local row = {} -- [k] = the entry of the pet that stands there
	local laneW, placeW = placesW, stripH -- px of the lane's canvas and of one place
	local function layPlaces(n)
		for k = #places, n + 1, -1 do
			places[k].Cell:Destroy()
			places[k] = nil
		end
		placeW = math.clamp(placesW / n, 51, fullPlace)
		laneW = math.max(placesW, n * placeW)
		lane.CanvasSize = if laneW > placesW + 1 then UDim2.fromOffset(laneW, 0) else UDim2.new()
		for k = 1, n do
			local p = places[k]
			if not p then
				p = { Cell = UITheme.frame(lane, { Name = "Place" .. k, Transparency = 1, ZIndex = lane.ZIndex + 1 }) }
				p.Well = UITheme.frame(p.Cell, { Name = "Well", Color = Color3.fromRGB(8, 10, 18), Transparency = 0.55, Size = UDim2.fromScale(0.92, 0.92), ZIndex = 1 })
				UITheme.corner(p.Well, 0.16)
				p.Edge = UITheme.outline(p.Well, { LightAlpha = 0, Share = 0.0024, Min = 1.5 })
				p.Free = bareButton(p.Cell, "Free", 0.5, 0.92, function()
					S.Aim(k)
				end)
				p.Free.Size = p.Well.Size
				UITheme.icon(p.Free, "icon_plus", { Name = "Plus", Size = UDim2.fromScale(0.54, 0.54), ZIndex = 2 })
				places[k] = p
			end
			p.X, p.Y = (k - 0.5) * placeW / laneW, restY
			p.Cell.Position = UDim2.fromScale(p.X, p.Y)
			p.Cell.Size = UDim2.fromScale(placeW / laneW, placeW / (laneH * stripH))
		end
	end
	-- the space Place In Pen fills: the chosen one, else the first free one, as the server does; nil = a full pen
	local function nextPlace()
		if S.Target then
			return S.Target
		end
		for k = 1, #places do
			if not row[k] then
				return k
			end
		end
		return nil
	end
	local function show(k, up) -- brings place k into the lane's view; up: and on a phone the row itself
		local how = TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		TweenService:Create(lane, how, { CanvasPosition = Vector2.new(math.clamp(places[k].X * laneW - placesW / 2, 0, laneW - placesW), 0) }):Play()
		if up and d.Phone then
			TweenService:Create(scroll, how, { CanvasPosition = Vector2.zero }):Play()
		end
	end

	---------------------------------------------------------------------------------------------- bottom bar
	local zb = body.ZIndex + 8 -- over the grid
	local x = if d.Phone then 0 else -fx(d, 0.012) -- Place Best also hangs a little over the panel's left edge
	local function slot(wu)
		local w = fx(d, wu)
		local cx = x + w / 2
		x += w + fx(d, 0.02)
		return cx, w
	end
	local ebX, ebW = slot(if d.Touch then 0.38 else 0.36)
	local placeBest = Kit.button(body, { Name = "PlaceBest", Text = "Place Best", Kind = "Lime", TSR = true, ZIndex = zb, Rect = { ebX, by, ebW, barH }, OnActivated = function()
		if S.DeleteMode then
			S.AskDelete()
		else
			Kit.HubAction("PlaceBest", nil)
		end
	end })
	UITheme.shine(placeBest, { Every = 3.4 })
	-- TSR-05: the tools are bare icons in one dark pill, the counters share another (was three dark squares and bare numbers)
	local capH = if d.Touch then barH else barH * 0.84
	local function capsule(name, cx, w)
		local c = Kit.slab(body, { Name = name, Rect = { cx, by, w, capH }, Pair = Kit.TSR.Well, Foot = false, Light = 0.14, Corner = 0.3, ZIndex = zb })
		local art = Kit.artLayer(c, 0.3) -- paws drift by behind them, faint: the icons and numbers stand on it
		art.ZIndex, art.GroupTransparency = 1, 0.4
		Kit.featherTile(art, w * d.W, capH * d.H, capH * d.H, "pat_paw")
		return c
	end
	local tX, tW = slot(capH * 3.1)
	local tools = capsule("Tools", tX, tW)
	local function toolBtn(name, i, icon, onAct)
		local b = bareButton(tools, name, (i - 0.5) / 3, 1 / 3, onAct)
		if icon then
			UITheme.icon(b, icon, { Name = "Icon", Size = UDim2.fromScale(0.7, 0.7), ZIndex = 2 })
		end
		return b
	end
	local trash = toolBtn("Trash", 1, "icon_trash", function()
		S.SetDeleteMode(not S.DeleteMode)
	end)
	local trashOn = UITheme.frame(trash, { Name = "On", Color = Color3.fromRGB(238, 74, 94), Transparency = 0.35, Size = UDim2.fromScale(0.86, 0.86), ZIndex = 1, Visible = false })
	UITheme.corner(trashOn, 0.3)
	local auto = toolBtn("AutoDelete", 2, nil, function()
		if Kit.Profile().AutoDeleteUnlocked == true then
			Kit.Open("AutoDelete")
		else
			Kit.Toast("Info", { Text = "Auto-Delete unlocks when you reach Thunder Spire!" })
		end
	end)
	local autoText = Kit.text(auto, { Name = "Label", Text = "AUTO", Rect = { 0.5, 0.5, 0.92, 0.5 }, ZIndex = 2, Stroke = 0.12 })
	toolBtn("LockToggle", 3, "icon_lock", function()
		local e = S.Entry(S.Selected)
		if not e then
			Kit.Toast("Info", { Text = "Tap a pet first, then lock it." })
			return
		end
		Kit.HubAction("LockPet", { Uid = e.Uid, Locked = e.Pet.Locked ~= true })
	end)
	local pills = {}
	local cW = math.min(leftW - x, fx(d, capH * 6.4)) -- the counters keep to the right end of the bar
	local counters = capsule("Counters", leftW - cW / 2, cW)
	local both = cW * d.W >= 150 -- a narrow phone shows the bag count only
	for i, p in { { "Pedestals", "icon_paw" }, { "Bag", "icon_pets" } } do
		local w = if both then 0.44 else 0.8
		local row, _, label = UITheme.iconLabel(counters, p[2], { Name = p[1] .. "Pill", Ratio = math.clamp(w * cW * d.W / (0.66 * capH * d.H), 2.2, 4.5), IconScale = 1, Text = "0/0", Stroke = 0.12,
			Size = UDim2.fromScale(w, 0.66), Position = UDim2.fromScale(if both then 0.26 + (i - 1) * 0.49 else 0.5, 0.5), ZIndex = 2 })
		row.Visible = both or i == 2
		pills[p[1]] = label
	end

	---------------------------------------------------------------------------------------------- stat card
	-- docs/PETS_SCREEN_PLAN.md sections 3 to 5. Day 25: the card is one turned slab and its rows sit straight on its face
	-- (Kit.card3D); the pet is wider than the face, so wings and tails break the edge; the stats are meters that fill
	local card = Kit.card3D(side, { Name = "Inspect", Rect = { 0.5, 0.5, 1, 1 }, ZIndex = side.ZIndex + 3 })
	local face = card.Face
	local hcPx = math.max(card.Holder.AbsoluteSize.Y, if api.Side then d.SH else d.H * 0.9) * Kit.CARD3D.H -- the face's height in px
	local compact = hcPx < 480 -- a phone's card: no star row, taller lines, buttons a full tap high
	local NAVY = Kit.slabSeq(Kit.TSR.Box, false)
	card.Paint(NAVY, UITheme.Look.Wall)
	-- Day 21 (owner: "why is there a shadow behind the tap a pet to see its stats"): rays and light only behind a pet
	-- Day 27: the pet's rarity world (TierScene) fills the card in place of the rays, the light and the halo; while no pet
	-- is picked, the window's own scene does
	local world = nil
	local rest = Kit.box(card.Fill, "Rest", { 0.5, 0.5, 1, 1 }, 1)
	WindowScene.Mount(rest, "Pets", 0.05)
	TierScene.Card(card.Fill)
	local hint = Kit.text(face, { Name = "Hint", Text = "Tap a pet to see its stats", Rect = { 0.5, 0.6, 0.8, 0.1 }, ZIndex = 2 })
	UITheme.icon(hint, "icon_pets", { Name = "Paw", Size = UDim2.fromScale(0.6, 2.8), Position = UDim2.fromScale(0.5, -1.8), ZIndex = hint.ZIndex })
	local content = nil
	local cardUid, cardKey, stopPreview = nil, nil, nil
	local opened = os.clock()
	-- a new pet's card snaps narrow and springs open, like a card turning to face you, and a light sweeps over it
	local function flipIn()
		if reduced then
			return
		end
		card.Frame.Size = UDim2.fromScale(0.06, 0.97)
		TweenService:Create(card.Frame, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1, 1) }):Play()
		card.Sheen()
	end

	-- next: another pet takes over, the old one hops out over the new card (qa/canvas/15-pet-animations v1-03)
	local function clearCard(next)
		if next and stopPreview and S.CardEl then
			local host = Kit.box(card.Holder, "Leaving", { face.Position.X.Scale, face.Position.Y.Scale, face.Size.X.Scale, face.Size.Y.Scale }, card.Frame.ZIndex + 1)
			host.Rotation = face.Parent.Rotation
			local pv = Kit.PV()
			if pv and pv.PreviewLeave and pv.PreviewLeave(S.CardEl.View, host) then
				stopPreview = nil -- it stops with its box
			else
				host:Destroy()
			end
		end
		if stopPreview then
			pcall(stopPreview)
			stopPreview = nil
		end
		if content then
			content:Destroy()
			content = nil
		end
		if world then
			world.Destroy()
			world = nil
		end
		cardUid, cardKey = nil, nil
	end
	bag.add(clearCard)
	-- a pet that cannot be deleted: the grey button shakes its head
	local function refuse(b)
		local at = b.Position
		if reduced or b:GetAttribute("Refusing") then
			return
		end
		b:SetAttribute("Refusing", true)
		b.Position = at - UDim2.fromScale(0.02, 0)
		local tw = TweenService:Create(b, TweenInfo.new(0.063, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 2, true), { Position = at + UDim2.fromScale(0.02, 0) })
		tw.Completed:Once(function()
			b.Position = at
			b:SetAttribute("Refusing", nil)
		end)
		tw:Play()
	end

	local function buildCardSkeleton(e)
		clearCard(cardUid ~= nil and cardUid ~= e.Uid)
		content = Kit.box(face, "Content", { 0.5, 0.5, 1, 1 }, 2)
		cardUid = e.Uid
		cardKey = table.concat({ e.Pet.SpeciesId, e.Pet.SizeTier or "Normal", e.Pet.MutMod or "None" }, ":")
		local el = {}
		-- heights are shares of the face; the buttons keep a full tap on touch, the rest shares what is left
		local bh = math.max(0.078, (if d.Touch then 46 else 30) / hcPx)
		local row2 = 0.965 - bh / 2
		local row1 = row2 - bh - 0.014
		local statsBottom = row1 - bh / 2 - 0.018
		local statsH = if compact then 0.24 else 0.235
		local statsTop = statsBottom - statsH
		local tagsH = if compact then 0.062 else 0.05
		local tagsY = statsTop - 0.012 - tagsH / 2
		local nameH = if compact then 0.085 else 0.075
		local petTop = if compact then 0.03 + nameH else 0.15
		local petBottom = tagsY - tagsH / 2 - 0.012
		el.Name = Kit.text(card.Row("NameRow", 0.02 + nameH / 2, nameH, 0.86, nil, content), { Name = "Name", Rect = { 0.5, 0.5, 1, 1 }, Stroke = 0.14 })
		Kit.textStyle(el.Name, "Name")
		TierMoments.Word(el.Name, e.Pet.Rarity)
		if not compact then
			local starRow = card.Row("Stars", 0.122, 0.044, 0.52, nil, content)
			starRow.BackgroundColor3, starRow.BackgroundTransparency = Color3.fromRGB(8, 10, 16), 0.3
			UITheme.corner(starRow, 0.5)
			el.StarRow = starRow -- updateCard tints it the rarity's deep shade (TSR's rows)
			el.Stars = Kit.textStyle(Kit.text(starRow, { Name = "Text", Rect = { 0.5, 0.5, 0.9, 0.84 }, Stroke = 0.1 }), "Gold")
		end
		-- the preview fits the pet to the viewport's height, so the viewport is taller than the pet's band (TSR-05's pet
		-- fills the card's width); its see-through rest lies under the rows round it
		-- Day 25 (TSR-02's pop-out): a little bigger again, in an ink outline with a soft shadow at its feet (Kit.popOut)
		local pop = TierScene.Pop(e.Pet.Rarity)
		local vf = Kit.viewport(content, "View", { 0.5, (petTop + petBottom) / 2, 1.2 * pop, (petBottom - petTop) * (if compact then 1.8 else 1.6) * pop }, 1)
		stopPreview = Kit.petPreview(vf, e.Pet.SpeciesId, e.Pet.SizeTier, e.Pet.MutMod)
		Kit.popOut(vf, { Grow = 0.022 })
		world = TierScene.Mount(card.Fill, e.Pet.Rarity, { Species = e.Pet.SpeciesId, Group = true, Corner = 0.05, Focus = Vector2.new(0.5, 0.31), Front = content, FrontZIndex = 1 })
		el.View = vf
		-- size and modifier badges on the pet's top corners, turned like stickers; Day 25: inside the rows' margins, so
		-- the card's content keeps an even gap to both sides of its bevel
		local function badge(name, bx, tilt, kind)
			local r = card.Row(name .. "Row", petTop + 0.035, tagsH, 0.4, bx, content)
			r.Rotation += tilt
			r.ZIndex = 5
			return Kit.tsrPill(r, { Name = name, Kind = kind or "Slate", Text = "", Size = UDim2.fromScale(1, 1), ZIndex = 1 })
		end
		el.SizeBadge = if compact then nil else badge("SizeBadge", 0.27, -5, "Gold") -- a phone's card is 190 px wide: the Size line says it
		el.VariantBadge = badge("VariantBadge", 0.73, 5, nil)
		el.Rarity = Kit.tsrPill(card.Row("Tags", tagsY, tagsH, if compact then 0.74 else 0.5, nil, content), { Name = "Rarity", Kind = "Slate", Text = "", Size = UDim2.fromScale(1, 1), ZIndex = 1 })
		-- the stats: one dark glass box, three lines, each with a rocking icon, a small label, a gradient value and a meter
		local box = card.Row("Stats", (statsTop + statsBottom) / 2, statsH, 0.9, nil, content)
		box.BackgroundColor3, box.BackgroundTransparency = Color3.fromRGB(8, 10, 18), 0.3
		el.Box = box -- updateCard tints it the rarity's deep shade: TSR-05's stat rows are the card's hue, darker
		UITheme.corner(box, 0.1)
		local statDefs = { { "Money / s", "icon_cash", "Cash", "LimeTSR" }, { "Odds", "icon_luck", "Gold", "Gold" }, { "Size", "icon_pets", "Cyan" } }
		el.Stats, el.Chips, el.Bars, el.Labels, el.Pips = {}, {}, {}, {}, {}
		for i, sd in statDefs do
			local y = (i - 0.5) / #statDefs
			local row = Kit.box(box, "Row" .. i, { 0.5, y, 0.94, 0.3 }, 1)
			el.Chips[i] = UITheme.icon(row, sd[2], { Name = "Icon", Size = UDim2.fromScale(0.16, 0.78), Position = UDim2.fromScale(0.07, 0.42), ZIndex = 2 })
			if not compact then -- a phone's line is the icon and the value: a label would not fit at 12 px
				el.Labels[i] = Kit.textStyle(Kit.text(row, { Name = "Label", Text = sd[1], XAlign = Enum.TextXAlignment.Left, Rect = { 0.33, 0.3, 0.36, 0.4 }, Stroke = 0.1, ZIndex = 2 }), "Tag")
			end
			el.Stats[i] = Kit.text(row, { Name = "Value", Text = "", XAlign = Enum.TextXAlignment.Right, Rect = if compact then { 0.6, 0.38, 0.78, 0.7 } else { 0.73, 0.36, 0.52, 0.64 }, Stroke = 0.13, ZIndex = 2 })
			Kit.textStyle(el.Stats[i], sd[3])
			if sd[4] then
				el.Bars[i] = UITheme.progressBar(row, { Name = "Meter", Kind = sd[4], TrackColor = Kit.TSR.Track, Size = UDim2.fromScale(0.84, 0.15), Position = UDim2.fromScale(0.58, 0.87), Stroke = 0.2, ZIndex = 2 })
			else -- the size ladder: one pip a size, lit up to the pet's
				local n = #PetsConfig.SizeOrder
				for k = 1, n do
					local pip = UITheme.frame(row, { Name = "Pip" .. k, Color = Kit.TSR.Track, Size = UDim2.fromScale(0.84 / n * 0.82, 0.15), Position = UDim2.fromScale(0.16 + 0.84 * (k - 0.5) / n, 0.87), ZIndex = 2 })
					UITheme.corner(pip, 0.5)
					UITheme.stroke(pip, 0.2, nil, Enum.ApplyStrokeMode.Border)
					el.Pips[k] = pip
				end
			end
			if not reduced then -- the lines slide in one after another
				row.Position = UDim2.fromScale(0.72, y)
				TweenService:Create(row, TweenInfo.new(0.38, Enum.EasingStyle.Quint, Enum.EasingDirection.Out, 0, false, 0.06 + (i - 1) * 0.07), { Position = UDim2.fromScale(0.5, y) }):Play()
			end
		end
		el.Fresh = true -- updateCard counts the money up and fills the meters once
		-- buttons 2 x 2 along the card's foot: Pen and Merge, under them Lock and Delete
		local rowA = card.Row("ButtonsA", row1, bh, 0.9, nil, content)
		local rowB = card.Row("ButtonsB", row2, bh, 0.9, nil, content)
		local function cbtn(name, row, col)
			return (Kit.button(row, { Name = name, Text = "", Kind = "Lime", TSR = true, Rect = { if col == 1 then 0.245 else 0.755, 0.5, 0.48, 1 }, OnActivated = function()
				S.CardAction(name)
			end }))
		end
		el.Pen, el.Merge = cbtn("Pen", rowA, 1), cbtn("Merge", rowA, 2)
		el.Lock, el.Delete = cbtn("Lock", rowB, 1), cbtn("Delete", rowB, 2)
		local del = el.Delete.Parent -- its holder: the greyed button (Interactable = false) gets no hover of its own
		del.MouseEnter:Connect(function()
			petLife("PreviewReact", vf, "cower")
			if el.Kept then
				refuse(el.Delete)
			end
		end)
		del.MouseLeave:Connect(function()
			petLife("PreviewReact", vf, "uncower")
		end)
		S.CardEl = el
	end

	-- 3 matching, unlocked pets including the selected one, those in the bag before those in the pen (nil when not possible)
	local function mergeSet(e, list)
		if not e or e.Pet.Locked or e.Aboard or not PetsConfig.MergeSize(e.Pet.SizeTier or "Normal") then
			return nil, 0
		end
		local uids = { e.Uid }
		local order = {}
		for _, penned in { false, true } do -- a pen pet would leave its space empty
			for _, o in list do
				if (o.Slot ~= nil) == penned then
					table.insert(order, o)
				end
			end
		end
		for _, o in order do
			if o.Uid ~= e.Uid and not o.Pet.Locked and not o.Aboard and o.Pet.SpeciesId == e.Pet.SpeciesId and (o.Pet.SizeTier or "Normal") == (e.Pet.SizeTier or "Normal") and (o.Pet.MutMod or "None") == (e.Pet.MutMod or "None") then
				table.insert(uids, o.Uid)
				if #uids == 3 then
					break
				end
			end
		end
		return (if #uids == 3 then uids else nil), #uids
	end

	local function updateCard(e, list)
		local el = S.CardEl
		if not el then
			return
		end
		local pet, def = e.Pet, e.Def
		local rarity = pet.Rarity or (def and def.Rarity) or "Common"
		-- the card is the pet's rarity: a deeper fill than a tile, so the white text keeps its ground; walls in its deep shade
		-- Day 24: TSR-05's card, dark at the top and foot and bright behind the pet, its rows the hue's deep shade
		local tone = Kit.tsrTone(rarity)
		card.Paint(tone.Card, tone.Edge)
		el.Box.BackgroundColor3 = tone.Deep
		if el.StarRow then
			el.StarRow.BackgroundColor3 = tone.Deep
		end
		el.Name.Text = (if pet.Locked then "🔒 " else "") .. (if def then def.Name else tostring(pet.SpeciesId))
		if el.Stars then
			el.Stars.Text = Kit.stars(rarity)
		end
		local mutName = pet.MutMod or "None"
		local size = Kit.sizeScale(pet.SizeTier)
		local oneIn = tonumber(pet.OneIn)
		local shownIn = if oneIn and oneIn > 0 then LuckMath.ShownOneIn(oneIn, pet) else nil
		local income = petIncome(pet, S.IndexCount or 0)
		Kit.tsrPillPaint(el.Rarity, nil, UITheme.readable(tone.Hue))
		el.Rarity.Label.Text = string.upper(rarity)
		local st = pet.SizeTier or "Normal"
		if el.SizeBadge then
			el.SizeBadge.Visible = st ~= "Normal"
			el.SizeBadge.Label.Text = string.upper(st) .. " " .. tostring(size) .. "x"
		end
		local mdef = PetsConfig.Mutations[mutName]
		el.VariantBadge.Visible = mutName ~= "None" and mdef ~= nil
		if mdef then
			Kit.tsrPillPaint(el.VariantBadge, nil, UITheme.readable(mdef.Color))
			el.VariantBadge.Label.Text = string.upper(PetsConfig.MutLabel(mutName)) .. " " .. tostring(mdef.IncomeMult) .. "x"
		end
		-- the meters: this pet's share of your best earner (root scale, so a small earner still shows), and its odds on
		-- a log scale (1 in 1M fills it)
		local best = 0
		for _, o in list do
			best = math.max(best, o.Income or 0)
		end
		local share = if best > 0 then math.clamp(math.sqrt(income / best), 0.04, 1) else 0
		local luck = if shownIn then math.clamp(math.log10(math.max(shownIn, 1)) / 6, 0.04, 1) elseif pet.Serial then 1 else 0
		local rank = (PetsConfig.Sizes[st] or PetsConfig.Sizes.Normal).Rank
		local isBest = best > 0 and income >= best
		if el.Labels[1] then
			el.Labels[1].Text = if isBest then "Best earner" else "Money / s"
			el.Labels[1].TextColor3 = if isBest then Kit.TEXT.Gold[1] else Kit.TEXT.Tag[1]
		end
		local function pip(k)
			local z = PetsConfig.Sizes[PetsConfig.SizeOrder[k]]
			el.Pips[k].BackgroundColor3 = if k <= rank and z then z.Pair[2] else Kit.TSR.Track
		end
		if el.Fresh then -- a freshly built card counts its money up and fills its meters one after another
			el.Fresh = nil
			el.CountUntil = os.clock() + 0.75
			UITheme.countTo(el.Stats[1], 0, income, 0.75, { Format = moneyText })
			for i, pct in { share, luck } do
				el.Bars[i].Set(0)
				task.delay(0.1 + (i - 1) * 0.07, function()
					if S.CardEl == el then
						el.Bars[i].Set(pct, 0.5)
					end
				end)
			end
			for k = 1, math.min(rank, #el.Pips) do
				task.delay(if reduced then 0 else 0.24 + k * 0.05, function()
					if S.CardEl == el then
						pip(k)
						UITheme.pop(el.Pips[k], 0.5, 0.2)
					end
				end)
			end
		else
			if not (el.CountUntil and os.clock() < el.CountUntil) then
				el.Stats[1].Text = moneyText(income)
				el.Bars[1].Set(share)
				el.Bars[2].Set(luck)
				for k in el.Pips do
					pip(k)
				end
			end
		end
		if el.Labels[2] then
			el.Labels[2].Text = if pet.Serial then "Limited" elseif def and def.Exclusive then "Earns" else "Odds"
		end
		el.Chips[2].Visible = shownIn ~= nil -- the clover is for luck
		el.Stats[2].Text = if pet.Serial then "No. " .. LuckMath.WholeOneIn(pet.Serial) .. (if pet.Serial <= STOCK then " of " .. LuckMath.WholeOneIn(STOCK) else "")
			elseif def and def.Exclusive then string.format("%gx your best", def.Earn or 1) -- one that is only sold has no odds
			elseif shownIn then "1 in " .. LuckMath.FormatOneIn(shownIn)
			else "-"
		el.Stats[3].Text = string.upper(st) .. " " .. tostring(size) .. "x"
		-- buttons
		Kit.setButton(el.Lock, if pet.Locked then "UNLOCK" else "LOCK", if pet.Locked then "Gold" else "Slate", false)
		if e.Slot then
			Kit.setButton(el.Pen, "TAKE OUT", "Orange", false)
		elseif e.Aboard then
			Kit.setButton(el.Pen, "ON THE AIRSHIP", "Slate", true)
		else
			Kit.setButton(el.Pen, if nextPlace() then "PLACE IN PEN" else "SWAP INTO PEN", "Sky", false)
		end
		local set, n = mergeSet(e, list)
		if not PetsConfig.MergeSize(pet.SizeTier or "Normal") then
			Kit.setButton(el.Merge, "MAX SIZE", "Slate", true)
		else
			Kit.setButton(el.Merge, string.format("MERGE %d/3", math.min(n, 3)), if set then "Purple" else "Slate", set == nil)
		end
		local deletable = not pet.Locked and not pet.Serial and not e.Slot and not e.Aboard -- a numbered pet is never deleted (HubServer)
		Kit.setButton(el.Delete, "DELETE", if deletable then "Red" else "Slate", not deletable)
		el.Kept = not deletable
	end

	---------------------------------------------------------------------------------------------- data
	local entries, byUid = {}, {}
	local tiles = {} -- uid -> its tile; only the pets near the view have one (fill)
	local penTiles = {} -- uid -> its tile in the pen row, with Slot = its place there
	local order = {} -- uid -> its place in the grid

	function S.Entry(uid)
		return uid and byUid[uid]
	end

	local function paintTile(t, e)
		local pet = e.Pet
		local key = table.concat({ tostring(pet.SpeciesId), pet.Rarity or "", pet.SizeTier or "Normal", pet.MutMod or "None" }, ":")
		if t.Key ~= key then
			t.Key = key
			local tone = Kit.tsrTilePaint(t.Tile, pet.Rarity)
			t.Scene.Set(pet.Rarity, pet.SpeciesId)
			t.Edge = tone.Edge
			local mut = pet.MutMod or "None"
			local mdef = PetsConfig.Mutations[mut]
			t.Moded = mut ~= "None" and mdef ~= nil -- the border is the modifier: Golden gold, Diamond ice, Rainbow cycles
			t.Rainbow = mut == "Rainbow"
			if t.Moded then -- a dark modifier (Midnight) is lifted so its border still reads on a dark fill
				t.Edge = if mdef.Color.R + mdef.Color.G + mdef.Color.B < 0.9 then mdef.Color:Lerp(C.White, 0.3) else mdef.Color
			end
			-- Day 24: the edge is TSR's thin one, so a modifier also colours the line inside the bezel
			t.Line.Color = if t.Moded then t.Edge else C.White
			t.Line.Transparency = if t.Moded then 0 else 0.55
			if t.Pictured then -- species / size / mutation changed: redraw the picture
				t.View:ClearAllChildren()
				t.Pictured = false
			end
		end
		t.MultText.Text = moneyText(e.Income or 0)
		local st = pet.SizeTier or "Normal"
		local word = if t.Slot then placeW >= 84 else sizeWord
		local mutText = part(t, "Mut", st ~= "Normal" and (word or t.Slot ~= nil))
		if mutText then
			mutText.Text = if word then string.upper(st) else tostring(Kit.sizeScale(st)) .. "x"
			if t.Slot then -- the word has no room on a small place: its number takes the free corner
				Kit.place(mutText, if word then 0.5 else 0.7, if word then 0.66 else 0.14, if word then 0.9 else 0.64, if word then 0.13 else 0.26)
			end
		end
		local lock = part(t, "Lock", pet.Locked == true)
		if lock then
			lock.Size = UDim2.fromScale(0.34, 0.34)
			lock.Position = UDim2.fromScale(0.16, 0.16)
		end
		part(t, "New", S.Fresh[e.Uid] == true and pet.Locked ~= true and not t.Slot)
		-- in the grid: a lime frame and a tick = it stands in the pen; in the pen row: a gold frame = tap it to swap
		part(t, "Tick", e.Slot ~= nil and not t.Slot)
		local framed = if t.Slot then S.SwapUid ~= nil else e.Slot ~= nil
		local plate = part(t, "Plate", framed)
		if plate then
			plate.BackgroundColor3 = if t.Slot then C.Gold else PLACED
		end
		t.Button.Size = if framed then UDim2.fromScale(0.88, 0.88) else UDim2.fromScale(0.92, 0.92)
		t.Inner.Size = t.Button.Size
		local selected = S.Selected == e.Uid
		t.Selected = selected
		t.Stroke.Color = if selected then C.White else t.Edge
		t.Light.Transparency = if selected then 0 else 1
		local deletable = not pet.Locked and not pet.Serial and not e.Slot and not e.Aboard
		if part(t, "Mark", S.DeleteMode and (S.Marked[e.Uid] == true or not deletable)) then
			t.MarkText.Visible = S.Marked[e.Uid] == true
		end
	end

	local function onTap(uid, t) -- t: its tile in the pen row, when that was tapped
		if S.DeleteMode then
			local e = byUid[uid]
			if e and not e.Pet.Locked and not e.Pet.Serial and not e.Slot and not e.Aboard then
				S.Marked[uid] = if S.Marked[uid] then nil else true
				Kit.Sfx("UIClick")
				S.RefreshGrid()
			end
			return
		end
		if S.SwapUid then -- Day 17: the pen is full; the tapped pen pet goes back to the bag and the waiting pet takes its space
			local e, pick = byUid[uid], S.SwapUid
			S.SwapUid = nil
			if e and e.Slot and byUid[pick] then
				Kit.HubAction("SetPedestals", { Uid = pick, Slot = e.Slot })
				uid = pick
			end
		end
		S.Select(uid, t)
	end
	local function onPlaceTap(uid)
		onTap(uid, penTiles[uid])
	end

	-- the pet that still needs its tile or its picture, how far out of view it is, and its place in the pen row: the row
	-- comes first, then the grid's nearest to the view; none further than one screen
	local function nextUp()
		for k = 1, #places do
			local e = row[k]
			local t = e and penTiles[e.Uid]
			if e and not (t and t.Pictured) then
				return e.Uid, 0, k
			end
		end
		local top, h = scroll.CanvasPosition.Y, math.max(scroll.AbsoluteWindowSize.Y, 1)
		local best, bestAt, away = nil, math.huge, 0
		for uid, i in order do
			local t = tiles[uid]
			if not (t and t.Pictured) then
				local y, half = cellGrid.At(i)
				local off = math.max(0, top - y - half, y - half - top - h)
				local at = off * 1000 + i -- in the view: in the grid's order
				if off <= h and at < bestAt then
					best, bestAt, away = uid, at, off
				end
			end
		end
		return best, away
	end
	-- makes them, a few milliseconds a frame, until every pet near the view has its tile
	local function fill()
		if S.Filling then
			return
		end
		S.Filling = true
		task.spawn(function()
			while S.Alive do
				local t0, uid, off, k = os.clock(), nextUp()
				if not uid then
					break
				end
				local opening = not reduced and scroll.CanvasPosition.Y == 0
				local early = if opening then S.Born + ((k or order[uid] + S.Placed) + 2) * STEP - t0 else 0
				if early > 0 then
					task.wait(early)
					continue
				end
				repeat
					local e, t = byUid[uid], if k then penTiles[uid] else tiles[uid]
					if not t then
						local fresh = t0 - S.Born < 1.5
						if k then
							t = makeTile(places[k].Cell, e, onPlaceTap, math.huge) -- its world never starts: the still sky stays
							t.Slot = k
							t.MultText.Size = UDim2.fromScale(1.08, 0.26)
							penTiles[uid] = t
						else
							t = makeTile(scroll, e, onTap, S.Born + 1.25) -- all stand by then, so their worlds cost the opening nothing
							cellGrid.Place(t.Cell, order[uid])
							tiles[uid] = t
						end
						paintTile(t, e)
						if not reduced and (k or opening and off == 0 and fresh) then -- moved, never grown: a growing tile lays its words out again every frame
							-- a pet put in the pen later hops up into its place from under the row, one after another
							local from, wait = if k then 1.5 else 0.8, if k and not fresh then k * 0.07 else 0
							for _, g in { t.Button, t.Inner, t.Plate } do
								g.Position = UDim2.fromScale(0.5, from)
								TweenService:Create(g, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, wait), { Position = UDim2.fromScale(0.5, 0.5) }):Play()
							end
						end
					end
					t.Pictured = true
					Kit.petPicture(t.View, e.Pet.SpeciesId, e.Pet.SizeTier, e.Pet.MutMod, false)
					uid, off, k = nextUp()
				until not uid or off > 0 or os.clock() - t0 > FILL
				task.wait(if uid and off > 0 then STEP else 0) -- those outside the view have time
			end
			S.Filling = false
		end)
	end
	scroll:GetPropertyChangedSignal("CanvasPosition"):Connect(fill)

	local function sizeRank(k)
		local z = PetsConfig.Sizes[k or "Normal"]
		return if z then z.Rank else 1
	end
	local function penTotal() -- the server's own number, as on the pen's sign: with the Pen Income steps and the 2x in it
		local sum = Kit.Num("PenPerSec", 0)
		if S.PenSum ~= sum then
			UITheme.countTo(penSum, S.PenSum or sum, sum, 0.5, { Format = moneyText })
			S.PenSum = sum
		end
	end
	function S.RefreshGrid()
		local list = Kit.ownedPets()
		local idx = 0
		local unlocked = Kit.Profile().UnlockedIndexIds
		if type(unlocked) == "table" then
			for _ in unlocked do
				idx += 1
			end
		end
		S.IndexCount = idx
		for _, e in list do
			e.Income = petIncome(e.Pet, idx)
		end
		-- Day 20: the chosen order; ties go to the rarer, then the newer pet
		local key = SORTS[S.Sort].Key
		table.sort(list, function(a, b)
			local va, vb
			if key == "Money" then
				va, vb = a.Income, b.Income
			elseif key == "Rarity" then
				va, vb = Kit.petRank(a.Pet), Kit.petRank(b.Pet)
			elseif key == "Size" then
				va, vb = sizeRank(a.Pet.SizeTier), sizeRank(b.Pet.SizeTier)
			elseif key == "Newest" then
				va, vb = tonumber(a.Pet.AcquiredUnix) or 0, tonumber(b.Pet.AcquiredUnix) or 0
			else
				va, vb = (a.Def and a.Def.Name) or "", (b.Def and b.Def.Name) or ""
				if va ~= vb then
					return va < vb
				end
			end
			if va ~= vb then
				return va > vb
			end
			local ra, rb = Kit.petRank(a.Pet), Kit.petRank(b.Pet)
			if ra ~= rb then
				return ra > rb
			end
			local na, nb = tonumber(a.Pet.AcquiredUnix) or 0, tonumber(b.Pet.AcquiredUnix) or 0
			if na ~= nb then
				return na > nb
			end
			return tostring(a.Uid) < tostring(b.Uid)
		end)
		Kit.setButton(sortBtn, "⇅ " .. SORTS[S.Sort].Text, nil, false) -- "SORT: MONEY/S" drew tiny in the pill
		entries = list
		table.clear(byUid)
		for _, e in list do
			byUid[e.Uid] = e
		end
		-- the pen row
		local maxPed = Kit.Num("MaxPedestals", 4)
		if maxPed ~= #places then
			layPlaces(maxPed)
		end
		table.clear(row)
		table.clear(order)
		local placed = 0
		for i, e in list do
			order[e.Uid] = i
			if e.Slot and e.Slot <= maxPed then
				row[e.Slot] = e
				placed += 1
			end
			if seen and not seen[e.Uid] then
				S.Fresh[e.Uid] = true
			end
		end
		S.Placed = placed
		if S.Target and (row[S.Target] or not places[S.Target]) then -- something else filled it (Place Best)
			S.Target = nil
		end
		penCount.Text = string.format("%d/%d", placed, maxPed)
		penTotal()
		for k, p in places do
			p.Free.Visible = row[k] == nil
			p.Edge.Color = if S.Target == k then C.Gold else C.Ink
		end
		for uid, t in penTiles do
			local e = row[t.Slot]
			if e and e.Uid == uid then
				paintTile(t, e)
			else
				t.Cell:Destroy()
				penTiles[uid] = nil
			end
		end
		cellGrid.Count(#list)
		for uid, t in tiles do
			if byUid[uid] then
				paintTile(t, byUid[uid])
				cellGrid.Place(t.Cell, order[uid])
			else
				t.Cell:Destroy()
				tiles[uid] = nil
				S.Marked[uid] = nil
			end
		end
		fill()
		empty.Visible = #list == 0
		-- pills
		local p = Kit.Profile()
		pills.Pedestals.Text = penCount.Text
		pills.Bag.Text = string.format("%d/%d", #list, Kit.Num("BagCapacity", 50))
		pills.Bag.TextColor3 = if #list >= Kit.Num("BagCapacity", 50) then Color3.fromRGB(255, 90, 90) else C.White
		-- auto-delete: sky once it is unlocked, grey before
		autoText.TextColor3 = if p.AutoDeleteUnlocked == true then Color3.fromRGB(108, 201, 235) else Color3.fromRGB(120, 126, 146)
		trashOn.Visible = S.DeleteMode
		-- delete-mode bar
		if S.DeleteMode then
			local n = 0
			for _ in S.Marked do
				n += 1
			end
			Kit.setButton(placeBest, string.format("DELETE (%d)", n), "Red", n == 0)
			modeText.Text = "Pick pets to delete"
		else
			Kit.setButton(placeBest, "Place Best", "Lime", false)
			modeText.Text = if S.SwapUid then "Tap a pen pet to swap" elseif S.Target then "Pick a pet for your pen" else ""
		end
		-- card
		local sel = S.Selected and byUid[S.Selected]
		if S.Selected and not sel then
			S.Selected = nil
		end
		hint.Visible, rest.Visible = sel == nil, sel == nil
		if sel then
			local key = table.concat({ sel.Pet.SpeciesId, sel.Pet.SizeTier or "Normal", sel.Pet.MutMod or "None" }, ":")
			if cardUid ~= sel.Uid or cardKey ~= key then
				local newPet, another = cardUid ~= sel.Uid, cardUid ~= nil
				buildCardSkeleton(sel)
				if newPet then
					flipIn()
					if another then
						petLife("PreviewReact", S.CardEl.View, "select")
					end
				end
			end
			updateCard(sel, list)
		else
			clearCard()
			S.CardEl = nil
			card.Paint(NAVY, UITheme.Look.Wall) -- empty card: the panel's navy, no rarity
		end
	end

	function S.Select(uid, t) -- t: the tile he tapped, if it was not the grid's
		local changed = uid ~= S.Selected
		S.Selected = uid
		S.RefreshGrid()
		t = t or uid and tiles[uid]
		if t and changed then
			UITheme.pop(t.Button, 0.88, 0.22)
			local e = byUid[uid]
			if os.clock() - S.Born > 1 then -- picked by the player, not by the window as it opens
				TierMoments.Window(body, e.Pet.Rarity, e.Pet.SpeciesId, t.Button) -- Legendary and up: its world takes the window for a moment
			end
		end
	end

	-- a free place was tapped, here or in the pen itself: the card offers a pet from the bag for it
	function S.Aim(k)
		if S.DeleteMode then
			return
		end
		S.Target, S.SwapUid = k, nil
		local e = S.Entry(S.Selected)
		if not e or e.Slot or e.Aboard then
			e = nil
			for _, o in entries do
				if not o.Slot and not o.Aboard then
					e = o
					break
				end
			end
		end
		if e then
			S.Select(e.Uid)
		else
			S.Target = nil
			Kit.Toast("Info", { Text = "No more pets to place. Fly and save some!" })
		end
	end

	function S.SetDeleteMode(on)
		S.DeleteMode = on
		S.SwapUid = nil
		table.clear(S.Marked)
		if on then
			S.Selected = nil
		end
		S.RefreshGrid()
	end

	function S.AskDelete()
		local uids = {}
		for uid in S.Marked do
			table.insert(uids, uid)
		end
		if #uids == 0 then
			return
		end
		Kit.confirm(body, d, string.format("Delete %d pet%s? This can't be undone.", #uids, if #uids == 1 then "" else "s"), "DELETE", function()
			for i = 1, #uids, MAX_BATCH do
				Kit.HubAction("DeletePet", { Uids = table.move(uids, i, math.min(i + MAX_BATCH - 1, #uids), 1, {}) })
			end
			S.SetDeleteMode(false)
		end)
	end

	function S.CardAction(what)
		local e = byUid[S.Selected or ""]
		if not e then
			return
		end
		if what == "Lock" then
			if e.Pet.Locked ~= true then
				petLife("PreviewReact", S.CardEl and S.CardEl.View, "lock", S.CardEl and S.CardEl.Lock)
			end
			Kit.HubAction("LockPet", { Uid = e.Uid, Locked = e.Pet.Locked ~= true })
		elseif what == "Merge" then
			local set = mergeSet(e, entries)
			if set then
				local def = e.Def
				Kit.confirm(body, d, string.format("Merge 3 %s into one %s?", if def then def.Name else "pets", string.upper(PetsConfig.MergeSize(e.Pet.SizeTier or "Normal") or "")), "MERGE", function()
					Kit.HubAction("MergePets", { Uids = set })
				end, "Purple")
			end
		elseif what == "Pen" then
			local k = nextPlace()
			if e.Slot then
				Kit.HubAction("SetPedestals", { Slot = e.Slot, Uid = "" })
			elseif k then
				show(k)
				-- a paw flies to its place, or to the pen counter while a phone's grid is scrolled down
				local to = if d.Phone and scroll.CanvasPosition.Y > rowH / 2 then pills.Pedestals.Parent else places[k].Well
				petLife("PreviewReact", S.CardEl and S.CardEl.View, "place", S.CardEl and S.CardEl.Pen, to)
				Kit.HubAction("SetPedestals", { Uid = e.Uid, Slot = S.Target })
			else
				S.SwapUid = e.Uid -- the card keeps showing the waiting pet; the next pen pet tapped swaps with it
				S.RefreshGrid()
				show(1, true)
			end
		elseif what == "Delete" then
			local def = e.Def
			Kit.confirm(body, d, string.format("Delete %s? This can't be undone.", if def then def.Name else "this pet"), "DELETE", function()
				Kit.HubAction("DeletePet", { Uids = { e.Uid } })
				S.Selected = nil
			end)
		end
	end

	-- merge result: inspect the new pet
	local st = Kit.State()
	if st then
		bag.add(st.Signals.HubActionResult:Connect(function(action, ok, info)
			if ok and action == "SetPedestals" and type(info) == "table" then
				local e = byUid[tostring(info.Uid)]
				Kit.Toast("Reward", { Text = if info.Uid == "" then "Back in your bag" else ((e and e.Def and e.Def.Name) or "Your pet") .. " is in your pen!" })
				if S.Target then
					S.Target = nil
					S.RefreshGrid()
				end
			end
			if ok and action == "PlaceBest" then
				S.HopAt = os.clock()
				show(1, true)
				Kit.Toast("Reward", { Text = "Your best pets are in your pen!" })
			end
			if ok and action == "MergePets" and type(info) == "table" and type(info.Uid) == "string" then
				task.delay(0.1, function()
					if api.IsCurrent() then
						S.Select(info.Uid)
					end
				end)
			end
		end))
	end
	bag.add(function()
		seen = seen or {}
		for uid in byUid do -- everything shown in this open is no longer NEW next time
			seen[uid] = true
		end
	end)
	if game:GetService("RunService"):IsStudio() then -- Studio-only QA seam: LocalPlayer QAPetSelect = species id ("*" = the first pet) selects it
		local lp = game:GetService("Players").LocalPlayer
		-- QAPetAction = a card button name ("Merge", "Delete") presses it for the selected pet (the dialogs
		-- they open; taps miss under device emulation)
		bag.add(lp:GetAttributeChangedSignal("QAPetAction"):Connect(function()
			local a = lp:GetAttribute("QAPetAction")
			if type(a) == "string" and a ~= "" then
				S.CardAction(a)
			end
		end))
		bag.add(lp:GetAttributeChangedSignal("QAPetSelect"):Connect(function()
			local sp = lp:GetAttribute("QAPetSelect")
			if sp == "" then -- "" clears the pick (tools/pen_place_probe.py captures the bare grid)
				S.Select(nil)
				return
			end
			for _, e in entries do
				if e.Pet.SpeciesId == sp or sp == "*" then
					S.Select(e.Uid)
					return
				end
			end
		end))
	end
	-- per frame: the card bobs, leans to the mouse and slides in from the right at the open (its side and shadow move
	-- with it, Day 25); the stat icons rock; a Rainbow pet's border cycles its hue; the pen row hops
	local UIS = game:GetService("UserInputService")
	local allTiles = { tiles, penTiles }
	bag.add(game:GetService("RunService").RenderStepped:Connect(function()
		local now = os.clock()
		if not reduced then
			local mx, my = 0, 0
			local ca, cs = card.Holder.AbsolutePosition, card.Holder.AbsoluteSize
			if UIS.MouseEnabled and cs.X > 0 then
				local m = UIS:GetMouseLocation()
				mx = math.clamp((m.X - (ca.X + cs.X / 2)) / (cs.X * 2), -1, 1)
				my = math.clamp((m.Y - 36 - (ca.Y + cs.Y / 2)) / (cs.Y * 1.5), -1, 1)
			end
			local k = math.clamp((now - opened - 0.08) / 0.36, 0, 1) - 1 -- the open: -1 .. 0
			local slide = -(2.7 * k * k * k + 1.7 * k * k) -- Back out: 1 .. 0 with a small overshoot
			card.Frame.Position = UDim2.fromScale(0.5 + mx * 0.006 + slide * 0.14, 0.5 + math.sin(now * 1.96) * 0.004 + my * 0.004)
			card.Frame.Rotation = mx * 0.8 + slide * 6
		end
		local el = S.CardEl
		if el and not reduced then
			for i, ic in el.Chips do
				ic.Rotation = math.sin(now * 2.2 + i * 1.3) * 7
			end
		end
		local hue = (now * 0.35) % 1
		for _, set in allTiles do
			for _, t in set do
				if t.Rainbow and not t.Selected then
					t.Stroke.Color = Color3.fromHSV(hue, 0.7, 1)
					t.Line.Color = t.Stroke.Color
				end
			end
		end
		-- once after Place Best, again and again where a tap is awaited: the pets to swap with, the place a pet is picked for
		for k, p in places do
			local awaited = if S.SwapUid then row[k] ~= nil else S.Target == k
			local u = if awaited then ((now - k * 0.12) % 0.9) / 0.32 else (now - S.HopAt - k * 0.07) / 0.3
			local y = if u > 0 and u < 1 and not reduced then restY - 0.1 * math.sin(u * math.pi) else restY
			if y ~= p.Y then
				p.Y = y
				p.Cell.Position = UDim2.fromScale(p.X, y)
			end
		end
	end))
	Kit.watch(bag, { "OwnedPets", "PlotSlots", "AutoDeleteUnlocked", "UnlockedIndexIds" }, { "MaxPedestals", "BagCapacity" }, S.RefreshGrid)
	Kit.watch(bag, nil, { "PenPerSec" }, penTotal)
	bag.add(function()
		S.Alive = false
	end)
	task.spawn(function() -- now and then a light sweeps the card
		while S.Alive do
			task.wait(4.5)
			if S.Alive and S.CardEl then
				card.Sheen()
			end
		end
	end)
	if type(args) == "table" and type(args.Select) == "string" then -- Day 12: the merge scene reopens on the merged pet
		S.Select(args.Select)
	else
		S.RefreshGrid()
		if S.Target then
			S.Aim(S.Target)
		end
		-- Day 21 (TSR-05: the stat card always shows a pet): open on the first (best) pet instead of an empty card
		if not S.Selected and entries[1] then
			S.Select(entries[1].Uid)
		end
	end
	return bag.clear
end

return PetsScreen
