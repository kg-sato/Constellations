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
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local PetsScreen = {}

local C = UITheme.Colors
-- Day 13: the small tiles' modifier ribbon shows a short name; first letters clash (Ruby / Rainbow, Solar / Storm)
local SHORT_MUT = { Ruby = "RU", Rainbow = "RB", Solar = "SO", Storm = "ST" }
local MAX_BATCH = 32
local PICTURES_PER_FRAME = 10
local TILES_PER_FRAME = 8 -- a full 50-pet bag built in one frame was a 60 ms hitch on open (tools/fullbag_probe.py)
local seen = nil -- uids already shown in an earlier open this session (nil until the first open); others get NEW

-- REF-179 tile number: the pet's Stardust multiplier (rarity x section x size x variant, the same factors as PedestalIncome)
local function petMult(pet)
	local r = PetsConfig.Rarities[pet.Rarity or "Common"]
	local s = PetsConfig.Sizes[pet.SizeTier or "Normal"]
	local m = PetsConfig.Mutations[pet.MutMod or "None"]
	local d = PetsConfig.ById[tostring(pet.SpeciesId)]
	local v = (if r then r.IncomeMult else 1) * (if d then PetsConfig.SectionIncome[d.Section] else 1) * (if s then s.IncomeMult else 1) * (if m then m.IncomeMult else 1)
	return "x" .. (if v < 100 then string.format("%.1f", v) else UITheme.fmtShort(math.floor(v + 0.5)))
end

local function fx(d, u) -- height units -> width fraction of the body
	return u / d.A
end

local function pctText(v)
	local r = math.floor(v * 10 + 0.5) / 10
	return "+" .. tostring(r) .. "%"
end

-- one grid tile: Cell (grid child) > Tile (TextButton, rarity ring) > Inner (dark) > View + badges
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
	local grad = Kit.rarityFill(b, e.Pet.Rarity, 0.3)
	UITheme.corner(b, 0.16)
	local stroke = UITheme.stroke(b, 0.05, nil, Enum.ApplyStrokeMode.Border)
	local inner = UITheme.frame(b, { Name = "Inner", Size = UDim2.fromScale(0.86, 0.86), ZIndex = b.ZIndex + 1 })
	local innerGrad = UITheme.gradient(inner, { C.CharcoalDeep, C.CharcoalDeep }, 90)
	UITheme.corner(inner, 0.14)
	Kit.cellArt(inner)
	local view = Kit.viewport(inner, "View", { 0.5, 0.5, 0.96, 0.96 }, inner.ZIndex + 1)
	local z = b.ZIndex + 4
	local lock = UITheme.icon(b, "icon_lock", { Name = "Lock", Size = UDim2.fromScale(0.34, 0.34), Position = UDim2.fromScale(0.16, 0.16), ZIndex = z })
	-- diagonal corner ribbon = variant (GOLDEN / RAINBOW / COSMIC / weather mutations)
	local ribbon, ribbonLabel, ribbonGrad = UITheme.ribbon(b, { Name = "VariantRibbon", Text = "", Color = C.Gold, Size = UDim2.fromScale(1, 0.2), Position = UDim2.fromScale(0.75, 0.25), ZIndex = z, Corner = 0 })
	ribbon.Rotation = 45
	ribbonLabel.Size = UDim2.fromScale(0.56, 0.8) -- only the middle of the ribbon shows inside the tile
	local mut = UITheme.pill(b, { Name = "Size", Kind = "Gold", Stroke = 0.1, Text = "", Size = UDim2.fromScale(if big then 0.5 else 0.3, if big then 0.17 else 0.22), Position = UDim2.fromScale(if big then 0.3 else 0.2, 0.62), ZIndex = z })
	local mult = Kit.text(b, { Name = "Mult", Text = "", XAlign = Enum.TextXAlignment.Left, Rect = { 0.4, 0.86, 0.68, 0.24 }, ZIndex = z, Stroke = 0.16 })
	local new = UITheme.pill(b, { Name = "New", Kind = "Red", Text = "NEW", Size = UDim2.fromScale(0.5, 0.2), Position = UDim2.fromScale(0.3, 0.14), ZIndex = z + 1, Visible = false })
	local paw = UITheme.icon(b, "icon_paw", { Name = "Equipped", Size = UDim2.fromScale(0.34, 0.34), Position = UDim2.fromScale(0.84, 0.84), ZIndex = z })
	local ped = UITheme.pill(b, { Name = "Pedestal", Kind = "Sky", Text = "PEN", Stroke = 0.1, Size = UDim2.fromScale(0.36, 0.22), Position = UDim2.fromScale(0.8, 0.86), ZIndex = z })
	local mark = UITheme.frame(b, { Name = "Mark", Color = C.Black, Transparency = 0.45, Size = UDim2.fromScale(1, 1), ZIndex = z + 4, Visible = false })
	UITheme.corner(mark, 0.16)
	local markText = Kit.text(mark, { Name = "X", Text = "✕", Color = Color3.fromRGB(255, 80, 80), Rect = { 0.5, 0.5, 0.6, 0.6 }, ZIndex = mark.ZIndex + 1, Stroke = 0.12 })
	b.Activated:Connect(function()
		onTap(e.Uid)
	end)
	return {
		Cell = cell,
		Button = b,
		Grad = grad,
		InnerGrad = innerGrad,
		RibbonGrad = ribbonGrad,
		MultText = mult,
		New = new,
		Stroke = stroke,
		View = view,
		Lock = lock,
		Ribbon = ribbon,
		RibbonLabel = ribbonLabel,
		Mut = mut,
		Paw = paw,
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
	local leftW = if overlayCard then 1 else 0.6
	local tabH = Kit.tap(d, 0.1)
	local barH = Kit.tap(d, 0.115)
	local ebU = if d.Touch then 0.38 else 0.34 -- Equip Best width (height units)
	-- the three counters share what the buttons leave; under 80 px each they move to their own row above the bar
	local narrow = (1 - fx(d, ebU) - 3 * fx(d, barH) - 4 * fx(d, 0.02)) / 3 * d.W < 80
	local pillRowH = if narrow then 0.075 else 0
	-- Target = pen space a placed pet goes to (nil = the first free); SwapUid = the pet waiting for a pen pet to swap with
	local S = { Tab = "All", Selected = nil, DeleteMode = false, Marked = {}, Token = 0, Fresh = {}, Target = type(args) == "table" and tonumber(args.PlaceSlot) or nil, SwapUid = nil }

	---------------------------------------------------------------------------------------------- top row
	local tabs = Kit.tabs(body, { { Key = "All", Text = "All" }, { Key = "Equipped", Text = "Equipped" }, { Key = "Pedestals", Text = "In Pen" } }, { leftW * 0.36, tabH / 2 + 0.005, leftW * 0.7, tabH }, function(key)
		S.Tab = key
		S.SwapUid = nil
		S.RefreshGrid()
	end)
	tabs.Set("All")
	local modeText = Kit.text(body, { Name = "Mode", Text = "", Color = C.Gold, Rect = { leftW * 0.855, tabH / 2 + 0.005, leftW * 0.27, tabH * 0.8 } })

	---------------------------------------------------------------------------------------------- grid
	local gridTop, gridBottom = tabH + 0.02, 1 - barH - 0.025 - (if narrow then pillRowH + 0.012 else 0)
	local gridBg = Kit.card(body, { Name = "GridBg", Rect = { leftW / 2, (gridTop + gridBottom) / 2, leftW - 0.005, gridBottom - gridTop + 0.01 }, Tone = "Well", Corner = 0.04, Stroke = 0.006 })
	local scroll = Kit.scroll(gridBg, { Name = "Grid", Rect = { 0.5, 0.5, 0.97, 0.95 } })
	local gridPx = leftW * d.W * 0.97 - 8
	local cols = math.clamp(math.floor(gridPx / (if d.Touch then 58 else 96)), 4, 8)
	local cellGrid = Kit.cellGrid(scroll, cols, 1, (leftW - 0.005) * 0.97 * d.W, (gridBottom - gridTop + 0.01) * 0.95 * d.H)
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
	local equipBest = Kit.button(body, { Name = "EquipBest", Text = "Equip Best", Kind = "Lime", Rect = { ebX, by, ebW, barH }, OnActivated = function()
		if S.DeleteMode then
			S.AskDelete()
		else
			Kit.HubAction("EquipBest", nil)
		end
	end })
	local tX, tW = slot(barH)
	local trash = Kit.button(body, { Name = "Trash", Text = "", Kind = "Red", Bare = true, Rect = { tX, by, tW, barH }, OnActivated = function()
		S.SetDeleteMode(not S.DeleteMode)
	end })
	UITheme.icon(trash, "icon_trash", { Name = "Icon", Size = if trash:GetAttribute("Bare") then UDim2.fromScale(1, 1) else UDim2.fromScale(0.8, 0.8), ZIndex = trash.ZIndex + 4 })
	-- tutorial (GDD 6A): Auto-Delete stays hidden until the first upgrade (FtueStep 5 / TutorialDone); the lock takes its slot
	local p0 = Kit.Profile()
	local hideAuto = p0.TutorialDone ~= true and math.max(Kit.Num("FtueStep", 0), tonumber(p0.FtueStep) or 0) < 5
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
	local lockBtn = Kit.button(body, { Name = "LockToggle", Text = "", Kind = "Gold", Bare = true, Rect = { lX, by, lW, barH }, OnActivated = function()
		local e = S.Entry(S.Selected)
		if not e then
			Kit.Toast("Info", { Text = "Tap a pet first, then lock it." })
			return
		end
		Kit.HubAction("LockPet", { Uid = e.Uid, Locked = e.Pet.Locked ~= true })
	end })
	UITheme.icon(lockBtn, "icon_lock", { Name = "Icon", Size = if lockBtn:GetAttribute("Bare") then UDim2.fromScale(1, 1) else UDim2.fromScale(0.78, 0.78), ZIndex = lockBtn.ZIndex + 4 })
	local pills = {}
	local px0 = if narrow then 0 else x
	local pw = (if narrow then leftW else 1 - px0) / 3 -- the counter row stays left of the inspection card
	local pillY, pillH = if narrow then 1 - barH - 0.012 - pillRowH / 2 else by, if narrow then pillRowH else barH * 0.8
	for i, p in { { "Equipped", "icon_check" }, { "Pedestals", "icon_paw" }, { "Bag", "icon_pets" } } do
		local w = pw * 0.94
		local row, _, label = UITheme.iconLabel(body, p[2], { Name = p[1] .. "Pill", Ratio = math.min(w * d.A / pillH, 4.5), IconScale = 1, Text = "0/0", Stroke = 0.12, ZIndex = body.ZIndex + 2 })
		Kit.place(row, px0 + pw * (i - 0.5), pillY, if narrow then math.min(w, 4.5 * pillH / d.A) else w, pillH)
		pills[p[1]] = label
	end

	---------------------------------------------------------------------------------------------- inspection card
	local cardRect = if overlayCard then { 0.5, 0.5, 1, 1 } else { leftW + (1 - leftW) / 2 + 0.004, (1 - barH - 0.02) / 2, 1 - leftW - 0.006, 1 - barH - 0.02 }
	local card = Kit.card(body, { Name = "Inspect", Rect = cardRect, Tone = "Row", Corner = 0.06, Stroke = if overlayCard then 0.008 else 0.01, ZIndex = body.ZIndex + (if overlayCard then 30 else 3) })
	card.Active = overlayCard -- the phone overlay eats taps meant for the grid under it
	card:FindFirstChildOfClass("UIGradient"):Destroy() -- one UIGradient per frame: the rarity fill replaces the card's
	local cardGrad = Kit.rarityFill(card, "Common", 0.05)
	-- Day 13: the rim follows the card's fill: the window hue while empty, the pet's rarity once one is picked
	local cardStroke = card:FindFirstChildOfClass("UIStroke")
	local accent = UITheme.accentOf(body) or UITheme.accent("HeaderMagenta")
	-- Day 6: a slow sunburst and a soft light behind the pet (sized by the card's width: the tilted card cannot clip).
	-- The phone overlay is a wide card with the pet on its left: there the light follows the card's height, or the
	-- square of rays reached past the top of a 375-point screen
	local lightAt = if overlayCard then UDim2.fromScale(0.21, 0.5) else UDim2.fromScale(0.5, 0.36)
	UITheme.rays(card, { Alpha = 0.13, Size = if overlayCard then 0.6 else 1.02, By = if overlayCard then nil else "X", Position = lightAt, Spin = 70, ZIndex = card.ZIndex })
	UITheme.glow(card, lightAt, if overlayCard then UDim2.fromScale(0.36, 0.8) else UDim2.fromScale(0.9, 0.9), nil, 0.22, card.ZIndex)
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
			el.StatsBox = Kit.box(content, "Stats", { 0.715, 0.27, 0.53, 0.44 })
			el.Row1, el.Row2 = 1 - 0.03 - bh * 1.5 - 0.02, 1 - 0.03 - bh / 2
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
			el.Tags = Kit.text(content, { Name = "Tags", Rect = { 0.5, tagsY, 0.9, 0.055 }, Stroke = 0.12 })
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
		local statDefs = { { "Stardust", C.Cash, "icon_stardust" }, { "Wing Power", C.Cyan, "icon_wingpower" }, { "Speed", C.White, "icon_speed" }, { "Luck", C.Gold, "icon_luck" }, { "In Pen", C.Cash, "icon_stardust" } }
		for i, sd in statDefs do
			local y = (i - 0.5) / #statDefs
			local rowBg = UITheme.frame(el.StatsBox, { Name = "Row" .. i, Color = C.Black, Transparency = 0.6, Size = UDim2.fromScale(1, 0.9 / #statDefs), Position = UDim2.fromScale(0.5, y), ZIndex = el.StatsBox.ZIndex + 1 })
			UITheme.corner(rowBg, 0.4)
			-- Day 6: each stat carries its icon
			UITheme.icon(rowBg, sd[3], { Name = "Icon", Size = UDim2.fromScale(0.13, 1.2), Position = UDim2.fromScale(0.075, 0.5), ZIndex = rowBg.ZIndex + 1 })
			Kit.text(rowBg, { Name = "Label", Text = sd[1], XAlign = Enum.TextXAlignment.Left, Rect = { 0.4, 0.5, 0.5, 0.8 }, Stroke = 0.12 })
			el.Stats[i] = Kit.text(rowBg, { Name = "Value", Text = "", Color = sd[2], XAlign = Enum.TextXAlignment.Right, Rect = { 0.7, 0.5, 0.54, 0.8 }, Stroke = 0.12 })
		end
		-- buttons 2 x 2
		local function cbtn(name, row, col, onAct)
			local y = if row == 1 then el.Row1 else el.Row2
			return (Kit.button(content, { Name = name, Text = "", Kind = "Lime", Rect = { el.ColX[col], y, el.ColW, bh }, OnActivated = onAct }))
		end
		el.Equip = cbtn("Equip", 1, 1, function()
			S.CardAction("Equip")
		end)
		el.Pen = cbtn("Pen", 1, 2, function()
			S.CardAction("Pen")
		end)
		el.Merge = cbtn("Merge", 2, 1, function()
			S.CardAction("Merge")
		end)
		el.Delete = cbtn("Delete", 2, 2, function()
			S.CardAction("Delete")
		end)
		el.Wide = wide
		S.CardEl = el
	end

	-- 3 matching, unlocked, unequipped pets including the selected one (nil when not possible)
	local function mergeSet(e, list)
		if not e or e.Pet.Locked or e.Equipped or not PetsConfig.MergeSize(e.Pet.SizeTier or "Normal") then
			return nil, 0
		end
		local uids = { e.Uid }
		for _, o in list do
			if o.Uid ~= e.Uid and not o.Pet.Locked and not o.Equipped and o.Pet.SpeciesId == e.Pet.SpeciesId and (o.Pet.SizeTier or "Normal") == (e.Pet.SizeTier or "Normal") and (o.Pet.MutMod or "None") == (e.Pet.MutMod or "None") then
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
		cardGrad.Color = Kit.raritySeq(rarity)
		cardStroke.Color = UITheme.shade(rc, 0.3)
		el.Name.Text = (if pet.Locked then "🔒 " else "") .. (if def then def.Name else tostring(pet.SpeciesId))
		el.Stars.Text = Kit.stars(rarity)
		local mutName = pet.MutMod or "None"
		local size = Kit.sizeScale(pet.SizeTier)
		local oneIn = tonumber(pet.OneIn)
		el.Tags.Text = string.upper(rarity) .. "  " .. petMult(pet) -- size and variant ride the badges over the pet
			.. (if oneIn and oneIn > 0 then "  |  1 in " .. LuckMath.FormatOneIn(LuckMath.ShownOneIn(oneIn, pet)) else "")
		el.Tags.TextColor3 = rc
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
		local stats = PetsConfig.EquipStatsFor(tostring(pet.SpeciesId), pet.SizeTier, pet.MutMod)
		el.Stats[1].Text = pctText(stats.StardustPct)
		el.Stats[2].Text = pctText(stats.WingPowerPct)
		el.Stats[3].Text = pctText(stats.SpeedPct)
		el.Stats[4].Text = pctText(stats.Luck * 100)
		local idx = 0
		local unlocked = Kit.Profile().UnlockedIndexIds
		if type(unlocked) == "table" then
			for _ in unlocked do
				idx += 1
			end
		end
		local income = LuckMath.PedestalIncome({ SpeciesId = tostring(pet.SpeciesId), SizeTier = pet.SizeTier, MutMod = pet.MutMod }, 0, idx)
		el.Stats[5].Text = "+" .. UITheme.fmtShort(income) .. "/s"
		-- buttons
		if e.Equipped then
			Kit.setButton(el.Equip, "UNEQUIP", "Orange", false)
		else
			Kit.setButton(el.Equip, "EQUIP", "Lime", false)
		end
		if e.Equipped then
			Kit.setButton(el.Pen, "FLIES WITH YOU", "Slate", true)
		elseif e.Slot then
			Kit.setButton(el.Pen, "REMOVE FROM PEN", "Orange", false)
		else
			Kit.setButton(el.Pen, if S.PenFull and not S.Target then "SWAP INTO PEN" else "PLACE IN PEN", "Sky", false)
		end
		local set, n = mergeSet(e, list)
		if not PetsConfig.MergeSize(pet.SizeTier or "Normal") then
			Kit.setButton(el.Merge, "MAX SIZE", "Slate", true)
		else
			Kit.setButton(el.Merge, string.format("MERGE %d/3", math.min(n, 3)), if set then "Purple" else "Slate", set == nil)
		end
		local deletable = not pet.Locked and not e.Equipped and not e.Slot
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
			local rc = Kit.rarityColor(pet.Rarity)
			t.Grad.Color = Kit.raritySeq(pet.Rarity, 0.12)
			t.InnerGrad.Color = ColorSequence.new(UITheme.shade(rc, -0.42), UITheme.shade(rc, -0.8))
			local st = pet.SizeTier or "Normal"
			t.Mut.Visible = st ~= "Normal"
			local ml = t.Mut:FindFirstChild("Label")
			if ml then
				ml.Text = if big then string.upper(st) else string.sub(st, 1, 1)
			end
			if big then -- "COLOSSAL" was cut to "COLOS" in the GIANT-sized pill: widen it rightwards, keep the left edge
				local w = math.clamp(0.1 * #st, 0.5, 0.95)
				t.Mut.Size = UDim2.fromScale(w, 0.17)
				t.Mut.Position = UDim2.fromScale(0.05 + w / 2, 0.62)
			end
			local mut = pet.MutMod or "None"
			local mdef = PetsConfig.Mutations[mut]
			t.Ribbon.Visible = mut ~= "None"
			t.RibbonLabel.Text = if big then string.upper(PetsConfig.MutLabel(mut)) else (SHORT_MUT[mut] or string.sub(PetsConfig.MutLabel(mut), 1, 1))
			UITheme.setRibbonColor(t.RibbonGrad, if mdef then UITheme.readable(mdef.Color) else C.Gold)
			t.MultText.Text = petMult(pet)
			if t.Pictured then -- species / size / mutation changed: redraw the picture
				t.View:ClearAllChildren()
				t.Pictured = false
			end
			if not t.Pictured then
				table.insert(pictureQueue, t)
			end
		end
		t.Lock.Visible = pet.Locked == true
		t.New.Visible = S.Fresh[e.Uid] == true and not t.Lock.Visible
		t.Paw.Visible = e.Equipped
		t.Ped.Visible = e.Slot ~= nil and not e.Equipped
		if e.Slot then
			local pl = t.Ped:FindFirstChild("Label")
			if pl then
				pl.Text = "P" .. e.Slot
			end
		end
		local selected = S.Selected == e.Uid
		t.Stroke.Color = if selected then C.White else C.Black
		t.Stroke.Thickness = if selected then 0.09 else 0.05
		local deletable = not pet.Locked and not e.Equipped and not e.Slot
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
			if e and not e.Pet.Locked and not e.Equipped and not e.Slot then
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

	function S.RefreshGrid()
		local list = Kit.ownedPets()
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
			local show = S.Tab == "All" or (S.Tab == "Equipped" and e.Equipped) or (S.Tab == "Pedestals" and e.Slot ~= nil)
			t.Cell.Visible = show
			if show then
				shown += 1
				t.Order = shown
			end
			paintTile(t, e)
		end
		cellGrid.Count(shown)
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
		empty.Text = if S.Tab == "All" then "No pets yet. Fly and land to find some!" elseif S.Tab == "Equipped" then "Nothing equipped. Tap a pet, then EQUIP." else "Tap a pet, then PLACE IN PEN."
		-- pills
		local p = Kit.Profile()
		local eq = if type(p.EquippedPets) == "table" then #p.EquippedPets else 0
		local maxPed = Kit.Num("MaxPedestals", 4)
		local placed = 0
		if type(p.PlotSlots) == "table" then
			for i, s in p.PlotSlots do
				if i <= maxPed and type(s) == "table" and type(s.PetUid) == "string" and s.PetUid ~= "" then
					placed += 1
				end
			end
		end
		pills.Equipped.Text = string.format("%d/1", eq)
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
			Kit.setButton(equipBest, string.format("DELETE (%d)", n), "Red", n == 0)
			modeText.Text = "Pick pets to delete"
		else
			Kit.setButton(equipBest, "Equip Best", "Lime", false)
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
				buildCardSkeleton(sel)
			end
			updateCard(sel, list)
			hint.Visible = false
			card.Visible = true
		else
			clearCard()
			S.CardEl = nil
			cardGrad.Color = UITheme.tintSeq(accent, "Row") -- empty card: the window's deep hue, not the Common grey fill
			cardStroke.Color = UITheme.tintRim(accent, "Row")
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
		if what == "Equip" then
			Kit.HubAction(if e.Equipped then "UnequipPet" else "EquipPet", { Uid = e.Uid })
		elseif what == "Merge" then
			local set = mergeSet(e, entries)
			if set then
				local def = e.Def
				Kit.confirm(body, d, string.format("Merge 3 %s into one %s?", if def then def.Name else "pets", string.upper(PetsConfig.MergeSize(e.Pet.SizeTier or "Normal") or "")), "MERGE", function()
					Kit.HubAction("MergePets", { Uids = set })
				end, "Purple")
			end
		elseif what == "Pen" then
			if e.Equipped then
				return
			elseif e.Slot then
				Kit.HubAction("SetPedestals", { Slot = e.Slot, Uid = "" })
			elseif S.Target then
				Kit.HubAction("SetPedestals", { Uid = e.Uid, Slot = S.Target })
			elseif S.PenFull then
				S.SwapUid = e.Uid
				S.Selected = nil -- phones: the card steps aside so the pen pets show
				S.Tab = "Pedestals"
				tabs.Set("Pedestals")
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
			for _, e in entries do
				if e.Pet.SpeciesId == sp or sp == "*" then
					S.Select(e.Uid)
					return
				end
			end
		end))
	end
	Kit.watch(bag, { "OwnedPets", "EquippedPets", "PlotSlots", "AutoDeleteUnlocked", "UnlockedIndexIds" }, { "MaxPedestals", "BagCapacity" }, S.RefreshGrid)
	S.Alive = true
	bag.add(function()
		S.Alive = false
	end)
	if type(args) == "table" and type(args.Select) == "string" then -- Day 12: the merge scene reopens on the merged pet
		S.Select(args.Select)
	else
		S.RefreshGrid()
	end
	return bag.clear
end

return PetsScreen
