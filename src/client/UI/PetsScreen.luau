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
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local TweenService = game:GetService("TweenService")

local PetsScreen = {}
-- Day 20 (owner: "Yes, follow TSR"): the window is Tap Simulator REBORN's (ScreenManager def.Look)
PetsScreen.Window = { Look = "TSR" }

local C = UITheme.Colors
local MAX_BATCH = 32
local PICTURES_PER_FRAME = 10
local TILES_PER_FRAME = 8 -- a full 50-pet bag built in one frame was a 60 ms hitch on open (tools/fullbag_probe.py)
local seen = nil -- uids already shown in an earlier open this session (nil until the first open); others get NEW

-- Day 20: a pet's number is the money it earns a second in the pen (the index bonus in; the Income ladder and the 2x
-- pass are the player's, not the pet's)
local function petIncome(pet, idx)
	return LuckMath.PedestalIncome({ SpeciesId = tostring(pet.SpeciesId), SizeTier = pet.SizeTier, MutMod = pet.MutMod }, 0, idx)
end
local function moneyText(v)
	return "$" .. UITheme.fmtShort(v) .. "/s"
end
local SORTS = { { Key = "Money", Text = "MONEY/S" }, { Key = "Rarity", Text = "RARITY" }, { Key = "Newest", Text = "NEWEST" },
	{ Key = "Size", Text = "SIZE" }, { Key = "Name", Text = "NAME" } }

local function fx(d, u) -- height units -> width fraction of the body
	return u / d.A
end

-- one grid tile: Cell (grid child) > Tile (TextButton, the rarity fill) > Inner (see-through; tools/fullbag_probe.py
-- counts the View frames under an Inner) > View, and the badges on the tile.
-- UI LOCK (TFA-12 measured: a bright fill and a border of about 3 % of the tile in the fill's deep shade, white on the
-- picked one): no dark inner plate, no dot pattern, no thick black ring.
local function makeTile(scroll, e, big, onTap)
	local cell = UITheme.frame(scroll, { Name = e.Uid, Transparency = 1, ZIndex = scroll.ZIndex + 1 })
	local b = Instance.new("TextButton")
	b.Name = "Tile"
	b.AnchorPoint = Kit.CENTER
	b.Position = UDim2.fromScale(0.5, 0.5)
	b.Size = UDim2.fromScale(0.92, 0.92)
	b.Text = ""
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.ZIndex = cell.ZIndex + 1
	b.ClipsDescendants = true -- the corner ribbon is cut at the tile edge
	b.Parent = cell
	local grad = Kit.rarityFill(b, e.Pet.Rarity)
	grad.Color = Kit.raritySeq(e.Pet.Rarity, 0, true)
	UITheme.corner(b, 0.14)
	-- Day 20 (TSR-05): light rays behind the pet; the tile clips them (tiles never rotate)
	UITheme.rays(b, { Alpha = 0.22, Size = 1.3, By = "X", Position = UDim2.fromScale(0.5, 0.46), ZIndex = b.ZIndex })
	local stroke = UITheme.stroke(b, 0.03, nil, Enum.ApplyStrokeMode.Border)
	local inner = UITheme.frame(b, { Name = "Inner", Transparency = 1, Size = UDim2.fromScale(0.94, 0.94), ZIndex = b.ZIndex + 1 })
	Kit.cellArt(inner)
	local view = Kit.viewport(inner, "View", { 0.5, 0.5, 1, 1 }, inner.ZIndex + 1)
	local z = b.ZIndex + 4
	local lock = UITheme.icon(b, "icon_lock", { Name = "Lock", Size = UDim2.fromScale(0.34, 0.34), Position = UDim2.fromScale(0.16, 0.16), ZIndex = z })
	-- Day 20: the size word under the picture and the money line at the foot, both the tile's full width and centred, so
	-- nothing is cut at the tile's edge; the modifier is the border's colour
	local mut = Kit.text(b, { Name = "Size", Text = "", Color = C.Gold, Rect = { 0.5, 0.66, 0.9, 0.13 }, ZIndex = z, Stroke = 0.14 })
	local mult = Kit.text(b, { Name = "Mult", Text = "", Color = C.Cash, Rect = { 0.5, 0.85, 0.94, 0.22 }, ZIndex = z, Stroke = 0.18 })
	-- Day 20 (TSR-05): a hero tile (a pen pet, two cells wide) also names the pet and its odds at the top
	local name = Kit.text(b, { Name = "PetName", Text = "", Rect = { 0.5, 0.24, 0.88, 0.1 }, ZIndex = z, Stroke = 0.16 })
	local odds = Kit.text(b, { Name = "Odds", Text = "", Rect = { 0.5, 0.335, 0.8, 0.085 }, ZIndex = z, Stroke = 0.16 })
	name.Visible, odds.Visible = false, false
	if UITheme.gradText then
		UITheme.gradText(mut, "Gold")
		UITheme.gradText(mult, "Cash")
		UITheme.gradText(name, "White")
		UITheme.gradText(odds, "Red")
	end
	-- Day 20 motion: tiles pop in as they are made, and lift a little under the mouse
	UITheme.pop(b, 0.6, 0.3)
	local lift = Instance.new("UIScale")
	lift.Name = "Lift"
	lift.Parent = cell
	b.MouseEnter:Connect(function()
		if UITheme.spring then
			UITheme.spring.set(lift, 1.07, 3)
		end
	end)
	b.MouseLeave:Connect(function()
		if UITheme.spring then
			UITheme.spring.set(lift, 1, 3)
		end
	end)
	local new = UITheme.pill(b, { Name = "New", Kind = "Red", Text = "NEW", Size = UDim2.fromScale(0.5, 0.2), Position = UDim2.fromScale(0.3, 0.14), ZIndex = z + 1, Visible = false })
	local ped = UITheme.pill(b, { Name = "Pedestal", Kind = "Sky", Text = "PEN", Stroke = 0.1, Size = UDim2.fromScale(0.36, 0.2), Position = UDim2.fromScale(0.8, 0.14), ZIndex = z })
	local mark = UITheme.frame(b, { Name = "Mark", Color = C.Black, Transparency = 0.45, Size = UDim2.fromScale(1, 1), ZIndex = z + 4, Visible = false })
	UITheme.corner(mark, 0.14)
	local markText = Kit.text(mark, { Name = "X", Text = "✕", Color = Color3.fromRGB(255, 80, 80), Rect = { 0.5, 0.5, 0.6, 0.6 }, ZIndex = mark.ZIndex + 1, Stroke = 0.12 })
	b.Activated:Connect(function()
		onTap(e.Uid)
	end)
	return {
		Cell = cell,
		Button = b,
		Grad = grad,
		Edge = C.Black, -- the border's colour while not selected (paintTile: the modifier's, else the rarity's deep shade)
		MultText = mult,
		New = new,
		Stroke = stroke,
		View = view,
		Lock = lock,
		Mut = mut,
		PetName = name,
		Odds = odds,
		Ped = ped,
		Mark = mark,
		MarkText = markText,
		Pictured = false,
		Key = nil,
	}
end

function PetsScreen.Build(body, args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local overlayCard = d.H < 380 -- phones: the inspection card covers the grid
	-- UI LOCK (TSR-05): the grid panel is the left 68 % of the body, the stat card the right 30 % at full height
	local leftW = if overlayCard then 1 else 0.68
	local barH = Kit.tap(d, 0.115)
	local ebU = if d.Touch then 0.38 else 0.34 -- Place Best width (height units)
	-- the three counters share what the buttons leave of the grid panel's width; under 80 px each they move to their
	-- own row above the bar
	local narrow = (leftW - fx(d, ebU) - 3 * fx(d, barH) - 4 * fx(d, 0.02)) / 2 * d.W < 80
	local pillRowH = if narrow then 0.075 else 0
	-- Target = pen space a placed pet goes to (nil = the first free); SwapUid = the pet waiting for a pen pet to swap with
	local S = { Tab = "All", Sort = 1, Selected = nil, DeleteMode = false, Marked = {}, Token = 0, Fresh = {}, Target = type(args) == "table" and tonumber(args.PlaceSlot) or nil, SwapUid = nil }

	---------------------------------------------------------------------------------------------- header band
	-- UI LOCK: the filter pills sit in the header band after the title (Kit.headTabs keeps them under Body.Tabs); the
	-- mode line takes the rest of the band. The body below is all grid, so a phone shows two rows of pets, not one.
	-- Day 21 (owner: "What is the point of the bag feature? just remove it and only have the inventory"): one list, no
	-- All / In Pen / Bag filters; the pen pets still lead as hero tiles
	local tabs, modeRect = Kit.headTabs(body, d, { { Key = "All", Text = "Inventory" } }, function(key)
		S.Tab = key
		S.SwapUid = nil
		S.RefreshGrid()
	end, 0.62)
	tabs.Set("All")
	-- Day 20: the SORT pill at the right end of the band, the mode line between it and the tabs
	local sortW = math.min(modeRect[3] * 0.46, fx(d, modeRect[4] * 4.2))
	local sortBtn = Kit.button(body, { Name = "Sort", Text = "", Kind = "Slate", ZIndex = body.ZIndex + 6,
		Rect = { modeRect[1] + modeRect[3] / 2 - sortW / 2, modeRect[2], sortW, modeRect[4] }, OnActivated = function()
			S.Sort = S.Sort % #SORTS + 1
			Kit.Sfx("UIClick")
			S.RefreshGrid()
		end })
	-- (Day 20: no TextWrapped = false here any more: set after TextScaled it turns scaling off, which drew the label at
	-- the default 14 px, tiny on a PC; the short "⇅ MONEY/S" fits on one line as it is)
	local modeW = math.max(modeRect[3] - sortW - 0.01, 0.01)
	local modeText = Kit.text(body, { Name = "Mode", Text = "", Color = C.Gold, Rect = { modeRect[1] - modeRect[3] / 2 + modeW / 2, modeRect[2], modeW, modeRect[4] } })

	---------------------------------------------------------------------------------------------- grid
	local gridBottom = 1 - barH - 0.025 - (if narrow then pillRowH + 0.012 else 0)
	local gridBg = Kit.card(body, { Name = "GridBg", Rect = { leftW / 2, gridBottom / 2, leftW - 0.004, gridBottom }, Tone = "Well", Corner = 0.04 })
	local scroll = Kit.scroll(gridBg, { Name = "Grid", Rect = { 0.5, 0.5, 0.97, 0.95 } })
	local gridPx = leftW * d.W * 0.97 - 8
	local cols = math.clamp(math.floor(gridPx / (if d.Touch then 58 else 96)), 4, 8)
	-- Day 20 (TSR-05): the pen pets lead as hero tiles two cells wide (not on the phone overlay layout), the rest follow
	local heroOK = not overlayCard
	local cellGrid = (function(vw, vh)
		scroll.AutomaticCanvasSize = Enum.AutomaticSize.None
		local cellH = math.max(1, vw - 6) / cols -- px (6 = scroll bar inset), square cells
		local hc = math.max(1, cols // 2)
		local g = { Hero = 0, CanvasH = vh }
		function g.Count(n, hero)
			g.Hero = math.min(hero or 0, n)
			g.HeroRows = math.ceil(g.Hero / hc)
			g.CanvasH = math.max(vh, (g.HeroRows * 2 + math.ceil((n - g.Hero) / cols)) * cellH)
			scroll.CanvasSize = UDim2.new(0, 0, 0, g.CanvasH)
		end
		function g.Place(gui, i)
			if i <= g.Hero then
				local cx, r = (i - 1) % hc, (i - 1) // hc
				gui.Position = UDim2.fromScale((2 * cx + 1 + (cols - 2 * hc) / 2) / cols, (r * 2 + 1) * cellH / g.CanvasH)
				gui.Size = UDim2.fromScale(2 / cols, 2 * cellH / g.CanvasH)
			else
				local j = i - g.Hero - 1
				local cx, r = j % cols, j // cols + g.HeroRows * 2
				gui.Position = UDim2.fromScale((cx + 0.5) / cols, (r + 0.5) * cellH / g.CanvasH)
				gui.Size = UDim2.fromScale(1 / cols, cellH / g.CanvasH)
			end
		end
		g.Count(0)
		return g
	end)((leftW - 0.004) * 0.97 * d.W, gridBottom * 0.95 * d.H)
	local tilePx = gridPx / cols
	local big = tilePx >= 80
	local empty = Kit.text(gridBg, { Name = "Empty", Text = "No pets here yet. Fly and land to find some!", Rect = { 0.5, 0.6, 0.8, 0.14 }, Stroke = 0.1 })
	-- Day 5: a big paw over the empty-state line (a child of the label, so it shows and hides with it)
	UITheme.icon(empty, "icon_pets", { Name = "Paw", Size = UDim2.fromScale(0.5, 2.4), Position = UDim2.fromScale(0.5, -1.55), ZIndex = empty.ZIndex })
	empty.Visible = false

	---------------------------------------------------------------------------------------------- bottom bar
	local by = 1 - barH / 2
	local x = 0
	local function slot(wu)
		local w = fx(d, wu)
		local cx = x + w / 2
		x += w + fx(d, 0.02)
		return cx, w
	end
	local ebX, ebW = slot(ebU)
	local placeBest, placeBestHolder = Kit.button(body, { Name = "PlaceBest", Text = "Place Best", Kind = "Lime", Rect = { ebX, by, ebW, barH }, OnActivated = function()
		if S.DeleteMode then
			S.AskDelete()
		else
			Kit.HubAction("PlaceBest", nil)
		end
	end })
	placeBestHolder.Rotation = 0 -- Day 21 (owner: "You dont have to make everything slanted"); was -3 (TSR-05's lean)
	local tX, tW = slot(barH)
	-- UI LOCK: trash and lock are the one icon-button look, the dark glass square (Kit.button Tile); never bare icons
	local trash = Kit.button(body, { Name = "Trash", Text = "", Tile = true, Rect = { tX, by, tW, barH }, OnActivated = function()
		S.SetDeleteMode(not S.DeleteMode)
	end })
	UITheme.icon(trash, "icon_trash", { Name = "Icon", Size = UDim2.fromScale(0.72, 0.72), ZIndex = trash.ZIndex + 4 })
	-- tutorial (GDD 6A): Auto-Delete stays hidden until the first upgrade (FtueStep 5 / TutorialDone); the lock takes its slot
	local p0 = Kit.Profile()
	local hideAuto = false -- Day 21: no tutorial any more (owner), so AUTO shows from the start; was gated on FtueStep 5
	local _ = p0
	local aX, aW = slot(barH)
	if hideAuto then
		x -= aW + fx(d, 0.02)
	end
	local auto, autoHolder = Kit.button(body, { Name = "AutoDelete", Text = "AUTO", Kind = "Slate", Rect = { aX, by, aW, barH }, OnActivated = function()
		if Kit.Profile().AutoDeleteUnlocked == true then
			Kit.Open("AutoDelete")
		else
			Kit.Toast("Info", { Text = "Auto-Delete unlocks when you reach Thunder Spire!" })
		end
	end })
	autoHolder.Visible = not hideAuto
	local lX, lW = slot(barH)
	local lockBtn = Kit.button(body, { Name = "LockToggle", Text = "", Tile = true, Rect = { lX, by, lW, barH }, OnActivated = function()
		local e = S.Entry(S.Selected)
		if not e then
			Kit.Toast("Info", { Text = "Tap a pet first, then lock it." })
			return
		end
		Kit.HubAction("LockPet", { Uid = e.Uid, Locked = e.Pet.Locked ~= true })
	end })
	UITheme.icon(lockBtn, "icon_lock", { Name = "Icon", Size = UDim2.fromScale(0.72, 0.72), ZIndex = lockBtn.ZIndex + 4 })
	local pills = {}
	local px0 = if narrow then 0 else x
	local pw = (leftW - px0) / 2 -- the counters stay inside the grid panel: the stat card beside it is full height
	local pillW = pw * 0.94
	-- in the bar a counter is at most 0.8 of it and at least 2.6 times as wide as tall, so the number has room beside its icon
	local pillY, pillH = if narrow then 1 - barH - 0.012 - pillRowH / 2 else by, if narrow then pillRowH else math.min(barH * 0.8, pillW * d.A / 2.6)
	for i, p in { { "Pedestals", "icon_paw" }, { "Bag", "icon_pets" } } do
		local row, _, label = UITheme.iconLabel(body, p[2], { Name = p[1] .. "Pill", Ratio = math.min(pillW * d.A / pillH, 4.5), IconScale = 1, Text = "0/0", Stroke = 0.12, ZIndex = body.ZIndex + 2 })
		Kit.place(row, px0 + pw * (i - 0.5), pillY, math.min(pillW, 4.5 * pillH / d.A), pillH)
		pills[p[1]] = label
	end

	---------------------------------------------------------------------------------------------- inspection card
	local cardRect = if overlayCard then { 0.5, 0.5, 1, 1 } else { 0.85, 0.5, 0.3, 1 }
	local card = Kit.card(body, { Name = "Inspect", Rect = cardRect, Tone = "Row", Corner = 0.06, ZIndex = body.ZIndex + (if overlayCard then 30 else 3) })
	card.Active = overlayCard -- the phone overlay eats taps meant for the grid under it
	card:FindFirstChildOfClass("UIGradient"):Destroy() -- one UIGradient per frame: the rarity fill replaces the card's
	-- Day 20 (owner: "Yes, follow TSR"): TSR-05's stat card leans. Only its plate turns: a turned frame cannot clip and a
	-- ViewportFrame does not turn, so the pet, stats and buttons stay straight on it
	card.BackgroundTransparency = 1
	local plate = UITheme.frame(card, { Name = "Plate", Color = C.White, Transparency = 0, Size = UDim2.fromScale(1, 1), ZIndex = card.ZIndex })
	plate.Rotation = 0 -- Day 21 (owner: "You dont have to make everything slanted"); was -3 / -1.2
	-- Day 21 (owner: "the stats is like a 3d Menu to its side"): the card is a slab. A darker copy of the plate sits
	-- behind it, offset right and down as its thickness, and leans against the mouse (parallax); a new pet unfolds the
	-- card like a card turning (see flipIn)
	local depth = UITheme.frame(card, { Name = "Depth", Color = Color3.fromRGB(20, 22, 34), Size = UDim2.fromScale(1, 1), Position = UDim2.fromScale(0.52, 0.515), ZIndex = math.max(card.ZIndex - 1, 1) })
	UITheme.corner(depth, 0.06)
	depth.Visible = not overlayCard
	UITheme.corner(plate, 0.06)
	local oldStroke = card:FindFirstChildOfClass("UIStroke")
	if oldStroke then
		oldStroke.Parent = plate
	end
	local cardGrad = Kit.rarityFill(plate, "Common")
	-- the rim follows the card's fill: the kit's charcoal row while empty, the pet's rarity once one is picked
	local cardStroke = plate:FindFirstChildOfClass("UIStroke")
	-- Day 6: a slow sunburst and a soft light behind the pet (sized by the card's width, so they stay inside it).
	-- The phone overlay is a wide card with the pet on its left: there the light follows the card's height, or the
	-- square of rays reached past the top of a 375-point screen
	local lightAt = if overlayCard then UDim2.fromScale(0.21, 0.5) else UDim2.fromScale(0.5, 0.32)
	-- Day 21 (owner: "why is there a shadow behind the tap a pet to see its stats"): rays and light only behind a pet
	local cardRays = UITheme.rays(card, { Alpha = 0.13, Size = if overlayCard then 0.6 else 0.98, By = if overlayCard then nil else "X", Position = lightAt, Spin = 70, ZIndex = card.ZIndex })
	local cardGlow = UITheme.glow(card, lightAt, if overlayCard then UDim2.fromScale(0.36, 0.8) else UDim2.fromScale(0.9, 0.9), nil, 0.22, card.ZIndex)
	local cardSize = card.Size
	local function flipIn()
		if overlayCard or (UITheme.Motion and UITheme.Motion.reduced) then
			return
		end
		card.Size = UDim2.fromScale(cardSize.X.Scale * 0.06, cardSize.Y.Scale * 0.96)
		TweenService:Create(card, TweenInfo.new(0.34, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = cardSize }):Play()
	end
	local cardHFrac = cardRect[4]
	local hint = Kit.text(card, { Name = "Hint", Text = "Tap a pet to see its stats", Rect = { 0.5, 0.6, 0.8, 0.12 } })
	UITheme.icon(hint, "icon_pets", { Name = "Paw", Size = UDim2.fromScale(0.6, 2.8), Position = UDim2.fromScale(0.5, -1.8), ZIndex = hint.ZIndex })
	local content = nil
	local cardUid, cardKey, stopPreview = nil, nil, nil

	local function clearCard()
		if stopPreview then
			pcall(stopPreview)
			stopPreview = nil
		end
		if content then
			content:Destroy()
			content = nil
		end
		cardUid, cardKey = nil, nil
	end
	bag.add(clearCard)

	local function buildCardSkeleton(e)
		clearCard()
		content = Kit.box(card, "Content", { 0.5, 0.5, 1, 1 }, card.ZIndex + 1)
		cardUid = e.Uid
		cardKey = table.concat({ e.Pet.SpeciesId, e.Pet.SizeTier or "Normal", e.Pet.MutMod or "None" }, ":")
		local el = {}
		local bh, wide
		if overlayCard then
			wide = true
			bh = Kit.tap(d, 0.2, 1)
			el.Name = Kit.text(content, { Name = "Name", Rect = { 0.21, 0.08, 0.4, 0.12 } })
			-- one row for rarity and multiplier: beside the stars "COMMON  x1.0" wrapped on phones (0.2 of the card); the
			-- rarity word and the card's rarity colour carry what the stars said
			el.Stars = Kit.text(content, { Name = "Stars", Color = C.Gold, Rect = { 0.12, 0.19, 0.22, 0.08 } })
			el.Stars.Visible = false
			el.Tags = Kit.text(content, { Name = "Tags", Rect = { 0.21, 0.19, 0.4, 0.08 }, Stroke = 0.12 })
			el.VRect = { 0.21, 0.5, 0.4, 0.5 }
			el.BadgeY, el.BadgeX, el.BadgeW, el.BadgeH = 0.27, { 0.11, 0.31 }, 0.19, 0.075
			local vf = Kit.viewport(content, "View", el.VRect)
			stopPreview = Kit.petPreview(vf, e.Pet.SpeciesId, e.Pet.SizeTier, e.Pet.MutMod)
			Kit.button(content, { Name = "Back", Text = "BACK", Kind = "Sky", Rect = { 0.21, 1 - 0.03 - bh / 2, 0.3, bh }, OnActivated = function()
				S.Select(nil)
			end })
			el.Row1, el.Row2 = 1 - 0.03 - bh * 1.5 - 0.02, 1 - 0.03 - bh / 2
			-- the stats end above the buttons: on a 173 px phone body two full-tap rows reach up to 0.42 of the card and
			-- the fixed 0.05 to 0.49 box put the last stat row under them
			local statsBottom = el.Row1 - bh / 2 - 0.012
			el.StatsBox = Kit.box(content, "Stats", { 0.715, (0.02 + statsBottom) / 2, 0.53, statsBottom - 0.02 })
			el.ColX, el.ColW = { 0.575, 0.855 }, 0.265
		else
			wide = false
			bh = Kit.tap(d, 0.085, cardHFrac)
			el.Row2 = 0.985 - bh / 2
			el.Row1 = el.Row2 - bh - 0.015
			local statsBottom = el.Row1 - bh / 2 - 0.015
			local statsTop = statsBottom - 0.24
			el.Name = Kit.text(content, { Name = "Name", Rect = { 0.5, 0.06, 0.88, 0.085 } })
			el.Stars = Kit.text(content, { Name = "Stars", Color = C.Gold, Rect = { 0.5, 0.125, 0.6, 0.05 } })
			local tagsY = statsTop - 0.04
			-- UI LOCK (TSR-05): the rarity is a pill under the preview, the multiplier and the odds beside it
			-- Day 21: the pill alone, centred; the money line beside it repeated the MONEY / S row under it
			el.Rarity = UITheme.pill(content, { Name = "Rarity", Color = C.White, Text = "", Size = UDim2.fromScale(0.44, 0.055), Position = UDim2.fromScale(0.5, tagsY), ZIndex = content.ZIndex + 2 })
			el.Tags = Kit.text(content, { Name = "Tags", XAlign = Enum.TextXAlignment.Left, Rect = { 0.71, tagsY, 0.52, 0.055 }, Stroke = 0.12 })
			el.Tags.Visible = false
			local vTop, vBottom = 0.16, tagsY - 0.035
			el.VRect = { 0.5, (vTop + vBottom) / 2, 0.9, math.max(0.1, vBottom - vTop) }
			el.BadgeY, el.BadgeX, el.BadgeW, el.BadgeH = vTop + 0.035, { 0.27, 0.73 }, 0.42, 0.055
			local vf = Kit.viewport(content, "View", el.VRect)
			stopPreview = Kit.petPreview(vf, e.Pet.SpeciesId, e.Pet.SizeTier, e.Pet.MutMod)
			el.StatsBox = Kit.box(content, "Stats", { 0.5, (statsTop + statsBottom) / 2, 0.9, statsBottom - statsTop })
			el.ColX, el.ColW = { 0.27, 0.73 }, 0.44
		end
		-- rarity aura behind the 3D pet, and size / variant badges floating over its top corners
		local glowId = UITheme.asset("vfx_glow")
		if glowId then
			local aura = Instance.new("ImageLabel")
			aura.Name = "Aura"
			aura.AnchorPoint = Kit.CENTER
			aura.BackgroundTransparency = 1
			aura.Image = glowId
			aura.ImageTransparency = 0
			aura.ZIndex = content.ZIndex
			Kit.place(aura, el.VRect[1], el.VRect[2], el.VRect[3] * 1.4, el.VRect[4] * 1.4)
			UITheme.aspect(aura, 1)
			aura.Parent = content
			el.Aura = aura
		end
		el.SizeBadge = UITheme.pill(content, { Name = "SizeBadge", Kind = "Gold", Text = "", Size = UDim2.fromScale(el.BadgeW, el.BadgeH), Position = UDim2.fromScale(el.BadgeX[1], el.BadgeY), ZIndex = content.ZIndex + 6 })
		el.VariantBadge = UITheme.pill(content, { Name = "VariantBadge", Color = C.White, Text = "", Size = UDim2.fromScale(el.BadgeW, el.BadgeH), Position = UDim2.fromScale(el.BadgeX[2], el.BadgeY), ZIndex = content.ZIndex + 6 })
		-- stat rows (label left, value right)
		el.Stats = {}
		-- Day 21 (owner: "The numbers / stats for the pets page doesnt look good ... find our own style"): each stat is a
		-- dark glass capsule with the one border, a round gradient chip breaking out of its left end (the icon rocks), a
		-- small muted label and a big gradient-filled value; the rows slide in one after another and Money / s counts up
		local statDefs = { { "MONEY / S", C.Cash, "icon_cash", "Lime" }, { "ODDS", C.Gold, "icon_luck", "Gold" }, { "SIZE", C.White, "icon_pets", "Sky" } }
		el.Chips, el.Rows = {}, {}
		for i, sd in statDefs do
			local y = (i - 0.5) / #statDefs
			local rowBg = UITheme.frame(el.StatsBox, { Name = "Row" .. i, Color = Color3.fromRGB(12, 13, 21), Transparency = 0.2, Size = UDim2.fromScale(0.9, 0.8 / #statDefs), Position = UDim2.fromScale(0.55, y), ZIndex = el.StatsBox.ZIndex + 1 })
			UITheme.corner(rowBg, 0.5)
			UITheme.outline(rowBg, { LightAlpha = 0.16, Share = 0.0022, Min = 1 })
			local chip = UITheme.frame(rowBg, { Name = "Chip", Color = C.White, Size = UDim2.fromScale(1.25, 1.25), Position = UDim2.fromScale(0, 0.5), ZIndex = rowBg.ZIndex + 2 })
			chip.SizeConstraint = Enum.SizeConstraint.RelativeYY
			UITheme.corner(chip, 0.5)
			UITheme.gradient(chip, UITheme.Gradients[sd[4]] or UITheme.Gradients.Sky, 90)
			UITheme.outline(chip, { LightAlpha = 0.6, Share = 0.0024, Min = 1.5 })
			local icon = UITheme.icon(chip, sd[3], { Name = "Icon", Size = UDim2.fromScale(0.78, 0.78), ZIndex = chip.ZIndex + 1 })
			el.Chips[i] = icon
			Kit.text(rowBg, { Name = "Label", Text = sd[1], Color = Color3.fromRGB(170, 176, 200), XAlign = Enum.TextXAlignment.Left, Rect = { 0.3, 0.5, 0.3, 0.46 }, Stroke = 0.1 })
			el.Stats[i] = Kit.text(rowBg, { Name = "Value", Text = "", Color = sd[2], XAlign = Enum.TextXAlignment.Right, Rect = { 0.69, 0.5, 0.56, 0.86 }, Stroke = 0.12 })
			el.Rows[i] = rowBg
			if not (UITheme.Motion and UITheme.Motion.reduced) then
				rowBg.Position = UDim2.fromScale(0.75, y)
				TweenService:Create(rowBg, TweenInfo.new(0.38, Enum.EasingStyle.Quint, Enum.EasingDirection.Out, 0, false, 0.08 + (i - 1) * 0.07), { Position = UDim2.fromScale(0.55, y) }):Play()
			end
		end
		el.CountFrom = 0
		-- buttons 2 x 2. UI LOCK (TSR-05): Lock and Delete are the card's bottom row, Pen and Merge sit over them
		local function cbtn(name, row, col, onAct)
			local y = if row == 1 then el.Row1 else el.Row2
			return (Kit.button(content, { Name = name, Text = "", Kind = "Lime", Rect = { el.ColX[col], y, el.ColW, bh }, OnActivated = onAct }))
		end
		el.Pen = cbtn("Pen", 1, 1, function()
			S.CardAction("Pen")
		end)
		el.Merge = cbtn("Merge", 1, 2, function()
			S.CardAction("Merge")
		end)
		el.Lock = cbtn("Lock", 2, 1, function()
			S.CardAction("Lock")
		end)
		el.Delete = cbtn("Delete", 2, 2, function()
			S.CardAction("Delete")
		end)
		el.Wide = wide
		if UITheme.gradText then
			el.Name.Rotation = 0 -- Day 21: upright (was -3)
			UITheme.gradText(el.Name, "White")
			UITheme.gradText(el.Stats[1], "Cash")
			UITheme.gradText(el.Stats[2], "Gold")
			UITheme.gradText(el.Stats[3], "Cyan")
		end
		UITheme.pop(content, 0.9, 0.22)
		S.CardEl = el
	end

	-- 3 matching, unlocked, unequipped pets including the selected one (nil when not possible)
	local function mergeSet(e, list)
		if not e or e.Pet.Locked or not PetsConfig.MergeSize(e.Pet.SizeTier or "Normal") then
			return nil, 0
		end
		local uids = { e.Uid }
		for _, o in list do
			if o.Uid ~= e.Uid and not o.Pet.Locked and o.Pet.SpeciesId == e.Pet.SpeciesId and (o.Pet.SizeTier or "Normal") == (e.Pet.SizeTier or "Normal") and (o.Pet.MutMod or "None") == (e.Pet.MutMod or "None") then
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
		local rc = Kit.rarityColor(rarity)
		cardGrad.Color = Kit.raritySeq(rarity, 0.6, true) -- a big card: deeper than a tile, so the white text keeps its ground
		cardStroke.Color = UITheme.shade(rc, 0.3)
		depth.BackgroundColor3 = UITheme.shade(rc, -0.55)
		el.Name.Text = (if pet.Locked then "🔒 " else "") .. (if def then def.Name else tostring(pet.SpeciesId))
		el.Stars.Text = Kit.stars(rarity)
		local mutName = pet.MutMod or "None"
		local size = Kit.sizeScale(pet.SizeTier)
		local oneIn = tonumber(pet.OneIn)
		local odds = if oneIn and oneIn > 0 then "1 in " .. LuckMath.FormatOneIn(LuckMath.ShownOneIn(oneIn, pet)) else nil
		local income = petIncome(pet, S.IndexCount or 0)
		if el.Rarity then -- the rarity pill carries the word; size and variant ride the badges over the pet
			el.Rarity.BackgroundColor3 = UITheme.readable(rc)
			el.Rarity.Label.Text = string.upper(rarity)
			el.Tags.Text = moneyText(income)
			el.Tags.TextColor3 = C.Cash
		else
			el.Tags.Text = string.upper(rarity) .. "  " .. moneyText(income)
			el.Tags.TextColor3 = rc
		end
		if el.Aura then
			el.Aura.ImageColor3 = rc
		end
		local st = pet.SizeTier or "Normal"
		el.SizeBadge.Visible = st ~= "Normal"
		-- the phone overlay's badges are narrow: "COLOSSAL 2.5x" lost its "2.5x" to wrapping; the Tags line carries the multiplier
		el.SizeBadge.Label.Text = string.upper(st) .. (if overlayCard then "" else " " .. tostring(size) .. "x")
		local mdef = PetsConfig.Mutations[mutName]
		el.VariantBadge.Visible = mutName ~= "None" and mdef ~= nil
		if mdef then
			el.VariantBadge.BackgroundColor3 = UITheme.readable(mdef.Color)
			el.VariantBadge.Label.Text = string.upper(PetsConfig.MutLabel(mutName)) .. (if overlayCard then "" else " " .. tostring(mdef.IncomeMult) .. "x")
		end
		if el.CountFrom then -- Day 21: a freshly built card counts its money up once
			local from = el.CountFrom
			el.CountFrom = nil
			el.CountUntil = os.clock() + 0.75
			UITheme.countTo(el.Stats[1], from, income, 0.75, { Format = moneyText })
		elseif not (el.CountUntil and os.clock() < el.CountUntil) then
			el.Stats[1].Text = moneyText(income)
		end
		el.Stats[2].Text = odds or "-"
		el.Stats[3].Text = string.upper(st) .. " " .. tostring(size) .. "x"
		-- buttons
		Kit.setButton(el.Lock, if pet.Locked then "UNLOCK" else "LOCK", if pet.Locked then "Gold" else "Slate", false)
		if e.Slot then
			Kit.setButton(el.Pen, "TAKE OUT", "Orange", false)
		else
			Kit.setButton(el.Pen, if S.PenFull and not S.Target then "SWAP INTO PEN" else "PLACE IN PEN", "Sky", false)
		end
		local set, n = mergeSet(e, list)
		if not PetsConfig.MergeSize(pet.SizeTier or "Normal") then
			Kit.setButton(el.Merge, "MAX SIZE", "Slate", true)
		else
			Kit.setButton(el.Merge, string.format("MERGE %d/3", math.min(n, 3)), if set then "Purple" else "Slate", set == nil)
		end
		local deletable = not pet.Locked and not e.Slot
		Kit.setButton(el.Delete, "DELETE", if deletable then "Red" else "Slate", not deletable)
	end

	---------------------------------------------------------------------------------------------- data
	local entries, byUid = {}, {}
	local tiles = {}
	local pictureQueue = {}

	function S.Entry(uid)
		return uid and byUid[uid]
	end

	local function paintTile(t, e)
		local pet = e.Pet
		local key = table.concat({ tostring(pet.SpeciesId), pet.Rarity or "", pet.SizeTier or "Normal", pet.MutMod or "None" }, ":")
		if t.Key ~= key then
			t.Key = key
			t.Grad.Color = Kit.raritySeq(pet.Rarity, 0, true)
			t.PetName.Text = if e.Def then e.Def.Name else tostring(pet.SpeciesId)
			local oneIn = tonumber(pet.OneIn)
			t.Odds.Text = if oneIn and oneIn > 0 then "1 in " .. LuckMath.FormatOneIn(LuckMath.ShownOneIn(oneIn, pet)) else ""
			t.Edge = UITheme.shade(Kit.rarityColor(pet.Rarity), -0.55)
			local st = pet.SizeTier or "Normal"
			t.Mut.Visible = st ~= "Normal"
			t.Mut.Text = string.upper(st)
			local mut = pet.MutMod or "None"
			local mdef = PetsConfig.Mutations[mut]
			t.Moded = mut ~= "None" and mdef ~= nil -- the border is the modifier: Golden gold, Diamond ice, Rainbow cycles
			t.Rainbow = mut == "Rainbow"
			if t.Moded then -- a dark modifier (Midnight) is lifted so its border still reads on a dark fill
				t.Edge = if mdef.Color.R + mdef.Color.G + mdef.Color.B < 0.9 then mdef.Color:Lerp(C.White, 0.3) else mdef.Color
			end
			if t.Pictured then -- species / size / mutation changed: redraw the picture
				t.View:ClearAllChildren()
				t.Pictured = false
			end
			if not t.Pictured then
				table.insert(pictureQueue, t)
			end
		end
		t.MultText.Text = moneyText(e.Income or 0)
		t.Lock.Visible = pet.Locked == true
		t.New.Visible = S.Fresh[e.Uid] == true and not t.Lock.Visible
		t.Ped.Visible = e.Slot ~= nil
		if e.Slot then
			local pl = t.Ped:FindFirstChild("Label")
			if pl then
				pl.Text = "P" .. e.Slot
			end
		end
		local selected = S.Selected == e.Uid
		t.Selected = selected
		t.Stroke.Color = if selected then C.White else t.Edge
		t.Stroke.Thickness = if selected then 0.055 elseif t.Moded then 0.05 else 0.03
		local deletable = not pet.Locked and not e.Slot
		if S.DeleteMode then
			t.Mark.Visible = S.Marked[e.Uid] == true or not deletable
			t.MarkText.Visible = S.Marked[e.Uid] == true
		else
			t.Mark.Visible = false
		end
	end

	-- static pictures a few per frame so a full bag never hitches the open animation
	local function pump(token)
		while S.Token == token and #pictureQueue > 0 do
			for _ = 1, PICTURES_PER_FRAME do
				local t = table.remove(pictureQueue, 1)
				if not t then
					break
				end
				if t.Cell.Parent and not t.Pictured then
					t.Pictured = true
					local e = byUid[t.Cell.Name]
					if e then
						Kit.petPicture(t.View, e.Pet.SpeciesId, e.Pet.SizeTier, e.Pet.MutMod, false)
					end
				end
			end
			task.wait()
		end
	end

	local function onTap(uid)
		if S.DeleteMode then
			local e = byUid[uid]
			if e and not e.Pet.Locked and not e.Slot then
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
		S.Select(uid)
	end

	local function sizeRank(k)
		local z = PetsConfig.Sizes[k or "Normal"]
		return if z then z.Rank else 1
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
				va, vb = Kit.rarityTier(a.Pet.Rarity), Kit.rarityTier(b.Pet.Rarity)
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
			local ra, rb = Kit.rarityTier(a.Pet.Rarity), Kit.rarityTier(b.Pet.Rarity)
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
		local shown = 0
		local present = {}
		local made, more = 0, false
		for _, e in list do
			present[e.Uid] = true
			if seen and not seen[e.Uid] then
				S.Fresh[e.Uid] = true
			end
			local t = tiles[e.Uid]
			if not t then
				if made >= TILES_PER_FRAME then -- the rest next frame
					more = true
					continue
				end
				made += 1
				t = makeTile(scroll, e, big, onTap)
				tiles[e.Uid] = t
			end
			local show = S.Tab == "All" or (S.Tab == "Bag" and e.Slot == nil) or (S.Tab == "Pedestals" and e.Slot ~= nil)
			t.Cell.Visible = show
			if show then
				shown += 1
				t.Order = shown
			end
			paintTile(t, e)
		end
		-- Day 20 (TSR-05): the pen pets lead as hero tiles, in the chosen order; the rest keep theirs after them
		local hero = 0
		if heroOK and S.Tab ~= "Bag" then
			local pen, rest = {}, {}
			for _, e in list do
				local t = tiles[e.Uid]
				if t and t.Cell.Visible then
					table.insert(if e.Slot then pen else rest, t)
				end
			end
			hero = #pen
			for i, t in pen do
				t.Order = i
			end
			for i, t in rest do
				t.Order = hero + i
			end
		end
		for _, t in tiles do
			local isHero = t.Cell.Visible and t.Order ~= nil and t.Order <= hero
			t.PetName.Visible = isHero
			t.Odds.Visible = isHero and t.Odds.Text ~= ""
			-- a hero tile is twice the size: its corner badges keep a small tile's size, above the name
			t.Ped.Size = if isHero then UDim2.fromScale(0.2, 0.1) else UDim2.fromScale(0.36, 0.2)
			t.Ped.Position = if isHero then UDim2.fromScale(0.86, 0.09) else UDim2.fromScale(0.8, 0.14)
			t.Lock.Size = if isHero then UDim2.fromScale(0.17, 0.17) else UDim2.fromScale(0.34, 0.34)
			t.Lock.Position = if isHero then UDim2.fromScale(0.1, 0.1) else UDim2.fromScale(0.16, 0.16)
		end
		cellGrid.Count(shown, hero)
		for _, t in tiles do
			if t.Cell.Visible then
				cellGrid.Place(t.Cell, t.Order)
			end
		end
		for uid, t in tiles do
			if not present[uid] then
				t.Cell:Destroy()
				tiles[uid] = nil
				S.Marked[uid] = nil
			end
		end
		empty.Visible = shown == 0
		empty.Text = if S.Tab == "All" then "No pets yet. Fly and save some!" elseif S.Tab == "Bag" then "Every pet is in your pen!" else "Tap a pet, then PLACE IN PEN."
		-- pills
		local p = Kit.Profile()
		local maxPed = Kit.Num("MaxPedestals", 4)
		local placed = 0
		if type(p.PlotSlots) == "table" then
			for i, s in p.PlotSlots do
				if i <= maxPed and type(s) == "table" and type(s.PetUid) == "string" and s.PetUid ~= "" then
					placed += 1
				end
			end
		end
		pills.Pedestals.Text = string.format("%d/%d", placed, maxPed)
		S.PenFull = placed >= maxPed
		pills.Bag.Text = string.format("%d/%d", #list, Kit.Num("BagCapacity", 50))
		pills.Bag.TextColor3 = if #list >= Kit.Num("BagCapacity", 50) then Color3.fromRGB(255, 90, 90) else C.White
		-- auto-delete button state
		Kit.setButton(auto, if p.AutoDeleteUnlocked == true then "AUTO" else "🔒", if p.AutoDeleteUnlocked == true then "Sky" else "Slate")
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
		if sel then
			local key = table.concat({ sel.Pet.SpeciesId, sel.Pet.SizeTier or "Normal", sel.Pet.MutMod or "None" }, ":")
			if cardUid ~= sel.Uid or cardKey ~= key then
				local newPet = cardUid ~= sel.Uid
				buildCardSkeleton(sel)
				if newPet then
					flipIn()
				end
			end
			if cardRays then
				cardRays.Visible = true
			end
			if cardGlow then
				cardGlow.Visible = true
			end
			updateCard(sel, list)
			hint.Visible = false
			card.Visible = true
		else
			clearCard()
			S.CardEl = nil
			cardGrad.Color = UITheme.tintSeq(nil, "Row") -- empty card: the kit's charcoal row, not the Common fill
			cardStroke.Color = UITheme.tintRim(nil, "Row")
			depth.BackgroundColor3 = Color3.fromRGB(20, 22, 34)
			if cardRays then
				cardRays.Visible = false
			end
			if cardGlow then
				cardGlow.Visible = false
			end
			hint.Visible = true
			card.Visible = not overlayCard
		end
		if #pictureQueue > 0 then
			S.Token += 1
			task.spawn(pump, S.Token)
		end
		if more and not S.MorePending then
			S.MorePending = true
			task.spawn(function()
				task.wait()
				S.MorePending = false
				if S.Alive then
					S.RefreshGrid()
				end
			end)
		end
	end

	function S.Select(uid)
		S.Selected = uid
		S.RefreshGrid()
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
			if e.Slot then
				Kit.HubAction("SetPedestals", { Slot = e.Slot, Uid = "" })
			elseif S.Target then
				Kit.HubAction("SetPedestals", { Uid = e.Uid, Slot = S.Target })
			elseif S.PenFull then
				S.SwapUid = e.Uid
				S.Selected = nil -- phones: the card steps aside so the pen pets show (Day 21: they lead the one list)
				S.RefreshGrid()
			else
				Kit.HubAction("SetPedestals", { Uid = e.Uid })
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
		S.Token += 1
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
	-- the Rainbow modifier's border cycles its hue
	local UIS = game:GetService("UserInputService")
	bag.add(game:GetService("RunService").RenderStepped:Connect(function()
		-- Day 21: the slab leans against the mouse (its back plate slides the other way) and the stat chips rock
		if not overlayCard and depth.Visible then
			local m = UIS:GetMouseLocation()
			local ca, cs = card.AbsolutePosition, card.AbsoluteSize
			if cs.X > 0 then
				local mx = math.clamp((m.X - (ca.X + cs.X / 2)) / (cs.X * 2), -1, 1)
				local my = math.clamp((m.Y - 36 - (ca.Y + cs.Y / 2)) / (cs.Y * 1.5), -1, 1)
				depth.Position = UDim2.fromScale(0.52 - mx * 0.012, 0.515 - my * 0.01)
			end
		end
		local el = S.CardEl
		if el and el.Chips then
			for i, ic in el.Chips do
				ic.Rotation = math.sin(os.clock() * 2.2 + i * 1.3) * 7
			end
		end
		local hue = (os.clock() * 0.35) % 1
		for _, t in tiles do
			if t.Rainbow and not t.Selected and t.Cell.Visible then
				t.Stroke.Color = Color3.fromHSV(hue, 0.7, 1)
			end
		end
	end))
	Kit.watch(bag, { "OwnedPets", "PlotSlots", "AutoDeleteUnlocked", "UnlockedIndexIds" }, { "MaxPedestals", "BagCapacity" }, S.RefreshGrid)
	S.Alive = true
	bag.add(function()
		S.Alive = false
	end)
	if type(args) == "table" and type(args.Select) == "string" then -- Day 12: the merge scene reopens on the merged pet
		S.Select(args.Select)
	else
		S.RefreshGrid()
		-- Day 21 (TSR-05: the stat card always shows a pet): open on the first (best) pet instead of an empty card
		if not overlayCard and not S.Selected and entries[1] then
			S.Select(entries[1].Uid)
		end
	end
	return bag.clear
end

return PetsScreen
