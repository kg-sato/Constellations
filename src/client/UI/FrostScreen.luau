--!nocheck
-- FrostScreen: the window of Frostfall, the three-week event (docs/FROSTFALL.md). The stand's prompt opens it. As wide as the Shop
-- (owner, 2027-01-01: "Frostfall Ui text is extremely cramped and some parts are unreadable. Ise the whole width similar to the shop").
--   top bar      the two tabs, the player's Snowflakes and how long the event still runs
--   TRADE PETS   his frosty pets on big cards with what Boreas gives for each (Shared/FrostTrade). A tap chooses one; the bar under them
--                chooses all and trades the chosen for Snowflakes and money. Without one: a picture and the line how to get them
--   REWARDS      a list that scrolls, as the Shop's:
--     BOREAS     one wide card: when he comes or how long he stays, and at its right end his free gift, once a visit (the tab has a "!" then)
--     EGG        the Winter Egg (UI/EggCard), for Snowflakes and, for players who may buy paid random items, for Robux
--     the cards  what the Snowflakes buy, on the Shop's tall cards. The Olympus Potion is the star: first, widest, and in the
--                moving temple of the Legendary pets; the others keep the Shop's quiet faces
--     PICK       over the window, for "Freeze a Pet": his own pets that have no effect yet
-- What can be had and when comes from EventsConfig (FrostState, FrostHad). The server decides, this only shows it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local FrostTrade = require(Shared:WaitForChild("FrostTrade"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local Fx = require(script.Parent:WaitForChild("RewardFx"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))
local PetInfo = require(script.Parent:WaitForChild("PetInfo"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))
local EggCard = require(script.Parent:WaitForChild("EggCard"))

local FrostScreen = {}
FrostScreen.Window = { Look = "TSR", Size = { 0.88, 0.8 } } -- the Shop's width and height, on the winter's own scene

local C = UITheme.Colors
local hex = Color3.fromHex
local F = EventsConfig.Frost
local BUY, QUIET, HAVE = "LimeTSR", "Slate", "Gold" -- a button that can be used, one that cannot, one that is done (the Shop's OWNED)
local CORNER = 0.085 -- the Shop's cards
local ICE = hex("#BFEBFF")

local function whole(n) -- 12345 -> "12,345"; the clock of a count-up passes fractions
	return if n < 1 then "0" else LuckMath.WholeOneIn(n)
end

-- What stands side by side; an Id that EventsConfig does not sell is left out.
local ROWS = { { "Olympus", "Mammoth", "Leopard" }, { "SaveAll", "Frozen", "Freeze" }, { "Money", "Training", "Luck", "Trail" } }
local REWARDS = {}
for _, r in F.Rewards do
	REWARDS[r.Id] = r
end
-- Wide: its part of the row (1). Split: how picture, title and line share the height above the button. World: a moving scene
-- of TierScene in place of the plain face. A reward with a Pet shows the pet itself in place of an Icon. Burst: what is bought flies
-- out of the card; the others have a scene of their own.
local CARDS = {
	Olympus = { Wide = 1.35, Split = { 0.5, 0.3, 0.2 }, Face = { hex("#FFE27A"), hex("#F08A1C") }, World = "Legendary", Shade = hex("#8A3604"),
		Icon = "icon_olympus", Title = "x" .. whole(F.LuckMult) .. " LUCK", Line = "for your next rescue" },
	Mammoth = { Split = { 0.76, 0.24 }, Face = { hex("#BDEBFF"), hex("#3F86EA") } },
	Leopard = { Split = { 0.76, 0.24 }, Face = { hex("#E6E9FF"), hex("#6C7BE8") } },
	Frozen = { Split = { 0.52, 0.26, 0.22 }, Face = { hex("#A9F5F0"), hex("#2C9FD6") }, Icon = "icon_frozen", Line = "with a frost effect" },
	Freeze = { Split = { 0.52, 0.26, 0.22 }, Face = { hex("#FFE3F1"), hex("#D977D6") }, Icon = "icon_freeze", Line = "you pick the pet" },
	Trail = { Split = { 0.52, 0.26, 0.22 }, Face = { hex("#E3DAFF"), hex("#7E62EE") }, Icon = "icon_snowtrail",
		Line = "snowy wings", Burst = true },
	-- the Shop's faces, signs and pictures of the same boosts
	Money = { Split = { 0.55, 0.25, 0.2 }, Face = { hex("#E4FF5C"), hex("#3FBE3A") }, Icon = "icon_cash", Sign = "pat_money", Line = "%d min", LineW = 0.55, Burst = true },
	Training = { Split = { 0.55, 0.25, 0.2 }, Face = { hex("#FFB85C"), hex("#FF4763") }, Icon = "icon_wingpower", Sign = "pat_wing", Line = "%d min", LineW = 0.55, Burst = true },
	Luck = { Split = { 0.55, 0.25, 0.2 }, Face = { hex("#9CFF62"), hex("#0FA862") }, Icon = "icon_luck", Sign = "pat_luck", Line = "%d min", LineW = 0.55, Burst = true },
	SaveAll = { Split = { 0.55, 0.25, 0.2 }, Face = { hex("#FFB648"), hex("#FF4F8B") }, Icon = "icon_save3", Sign = "pat_paw",
		Line = "on your next landing", Burst = true },
}
FrostScreen.Cards = CARDS -- HUDController: what was bought shows as its card does

local function lasts(sec)
	return if sec >= 86400 then string.format("%dd %dh", sec // 86400, sec % 86400 // 3600) else UITheme.fmtClock(sec)
end

function FrostScreen.Build(body, _args, api)
	local d = api.Dims
	local W, H = d.W, d.H
	local tapPx = if d.Touch then 46 else 34
	local bag = Kit.bag()
	local alive = true
	bag.add(function()
		alive = false
	end)
	local burst = Fx.layer(body, 0.04, body.ZIndex + 40)
	local tick -- paints what changes, below
	local function hasPass(key) -- the passes the server knows of, as the Shop asks
		return string.find("," .. (Kit.Attr("PassesOwned") or "") .. ",", "," .. key .. ",", 1, true) ~= nil
	end

	------------------------------------------------------------------------------------------------ the buttons
	-- b = { Button, Holder, Shine, A = its width / height, Low = a label that must not change size with its clock,
	-- Act = what a tap does: nil shakes the button }
	local function paint(b, text, kind, icon, act)
		b.Act = act
		local now = text .. kind
		if b.Now == now then
			return
		end
		b.Now = now
		Kit.setButton(b.Button, text, kind)
		Kit.ownEdge(b.Button, UITheme.Gradients[kind])
		Kit.clearButtonIcon(b.Button)
		if b.Shine then
			b.Shine.Visible = kind == BUY
		end
		local label = b.Button.Label
		if icon then -- the picture right beside the words, the two in the button's middle
			Kit.buttonIcon(b.Button, icon, nil, b.A)
			local iw = 0.86 / b.A
			local tw = math.min(UITheme.wide(text, 0.64) / b.A, 0.9 - iw)
			local x = 0.5 - (iw + 0.02 + tw) / 2
			b.Button.BtnIcon.Size, b.Button.BtnIcon.Position = UDim2.fromScale(iw, 0.86), UDim2.fromScale(x + iw / 2, UITheme.LABEL_Y)
			label.Size, label.Position = UDim2.fromScale(tw, 0.64), UDim2.fromScale(x + iw + 0.02 + tw / 2, UITheme.LABEL_Y)
		else
			label.Size, label.Position = UDim2.fromScale(0.9, if b.Low then 0.5 else 0.7), UDim2.fromScale(0.5, UITheme.LABEL_Y)
		end
	end
	local asked = 0
	local function ask(action, payload)
		if os.clock() - asked > 1 then -- a double tap buys once
			asked = os.clock()
			Kit.HubAction(action, payload)
		end
	end
	local function button(parent, name, rect, z, aspect, every)
		local b = { A = aspect }
		b.Button, b.Holder = Kit.button(parent, { Name = name, Text = "...", Kind = QUIET, TSR = true, Corner = 0.3, Rect = rect, ZIndex = z, OnActivated = function()
			if b.Act then
				b.Act()
			else
				Kit.Sfx("UIError")
				UITheme.shake(b.Holder)
			end
		end })
		b.Shine = UITheme.shine(b.Button, { Alpha = 0.4, Every = every })
		return b
	end

	------------------------------------------------------------------------------------------------ the top bar
	local t = d.Tabs
	local both = 0.42 * t.W > 5.4 * t.H -- else there is room beside the tabs for the Snowflakes only; the egg's card says when it all ends
	local page, show = {}, nil -- the two pages; show(key): below
	for _, key in { "Trade", "Rewards" } do
		page[key] = Kit.box(body, key, { 0.5, 0.5, 1, 1 })
		page[key].Visible = false
	end
	local tabs, free = Kit.headTabs(body, d, { { Key = "Trade", Text = "Trade Pets" }, { Key = "Rewards", Text = "Rewards" } }, function(key)
		show(key)
	end, if both then 0.56 else 0.62)
	local ready = UITheme.badge(tabs.Buttons.Rewards, { Size = UDim2.fromScale(0.5, 0.6), Position = UDim2.fromScale(0.96, 0.08) })
	local gw = math.min(free[3] * W, t.H * (if both then 7.4 else 3.6)) -- the plaques together
	local gx = (free[1] + free[3] / 2) * W - gw
	local function plaque(name, x, w, iconName)
		local p = Kit.slab(body, { Name = name, Rect = { x / W, t.CY / H, w / W, t.H / H }, Corner = 0.5, ZIndex = body.ZIndex + 6 })
		UITheme.outline(p, { Light = C.Gold, LightAlpha = 0.9 })
		local k = t.H / w
		UITheme.icon(p, iconName, { Name = "Icon", Size = UDim2.fromScale(k * 1.4, 1.4), Position = UDim2.fromScale(k * 0.3, 0.46), ZIndex = p.ZIndex + 2 })
		local x0 = k * 1.02
		return p, Kit.text(p, { Name = "Text", Text = "...", Rect = { (x0 + 0.95) / 2, 0.5, 0.95 - x0, 0.66 }, ZIndex = p.ZIndex + 1, Stroke = 0.12 })
	end
	local purse, purseText = plaque("Snowflakes", gx + (if both then 0.26 else 0.53) * gw, (if both then 0.44 else 0.94) * gw, "icon_snowflake")
	local clock = nil
	if both then
		clock = select(2, plaque("Clock", gx + 0.78 * gw, 0.44 * gw, "icon_timer"))
	end

	------------------------------------------------------------------------------------------------ the list
	-- It cuts straight: EDGE px beside the cards keep their outlines whole, OVER px on top leave room for Boreas' head. Down it
	-- runs almost to the window's rim, and the row under the first looks out there: that shows a child that there is more.
	local top, gap = math.max(0.2 * H, 56), 0.016 * W
	local EDGE, OVER, BAR = 4, 0.16 * top, 6 -- BAR: the scroll bar, beside the cards
	local LW, under = W + 2 * EDGE, 0.35 * (d.PH - H)
	local list = Kit.scroll(page.Rewards, { Name = "List", Rect = { 0.5 + BAR / 2 / W, 0.5 + (under - OVER) / 2 / H, (LW + BAR) / W, (H + OVER + under) / H } })
	Kit.list(list)
	local rows = 0
	local function row(name, px)
		rows += 1
		return Kit.row(list, name, LW / px, rows)
	end

	------------------------------------------------------------------------------------------------ Boreas
	local headPx = OVER + top + gap
	local boreas = Kit.face(row("Head", headPx), { 0.5, (OVER + top / 2) / headPx, W / LW, top / headPx }, { hex("#7FD0FF"), hex("#2F66DE") }, W, top, nil, nil, 0.2)
	boreas.Name = "Boreas"
	local bz = boreas.ZIndex + 2
	local k = top / W
	local him = UITheme.icon(boreas, "icon_frost", { Name = "Icon", Size = UDim2.fromScale(1.2 * k, 1.2), Position = UDim2.fromScale(0.7 * k + 0.008, 0.44), ZIndex = bz })
	Kit.loop(him, 1.9, { Position = UDim2.fromScale(0.7 * k + 0.008, 0.5) })
	local giftW = math.max(0.24, 190 / W)
	local x0 = 1.4 * k + 0.02
	local titleW = 1 - giftW - 0.036 - x0
	local title = Kit.text(boreas, { Name = "Title", Rect = { x0 + titleW / 2, 0.5, titleW, 0.46 }, ZIndex = bz, Stroke = 0.15 })
	title:SetAttribute("SculptGlow", true)
	title.TextXAlignment = Enum.TextXAlignment.Left
	local line = Kit.text(boreas, { Name = "Line", Text = "Fly now and save frosty pets!", Rect = { x0 + titleW / 2, 0.76, titleW, 0.3 }, ZIndex = bz, Stroke = 0.12 })
	line.TextXAlignment = Enum.TextXAlignment.Left
	line.Visible = false
	local giftH = math.max(0.56, tapPx / top)
	local giftX = 1 - 0.018 - giftW / 2
	local gift = button(boreas, "Gift", { giftX, 0.5, giftW, giftH }, bz, giftW * W / (giftH * top), 3.2)
	gift.Low = true

	------------------------------------------------------------------------------------------------ the rewards
	-- the pet itself, alive, on a bank of the block clouds, as the Shop's Release Bundle shows its own
	local function stage(m, layer, id, y, size) -- m: the card's picture, `size` of its height at y
		local cloud = Kit.artImage(layer, "Cloud", UITheme.asset("ui_cloud_bank") or "", layer.ZIndex + 2)
		cloud.SizeConstraint = Enum.SizeConstraint.RelativeXX
		cloud.Position, cloud.Size = UDim2.fromScale(0.5, y + 0.42 * size), UDim2.fromScale(1.3, 1.3 / 4) -- the picture is 4 : 1
		local mist = Instance.new("UIGradient") -- its foot is cut straight: it dissolves above the pet's name
		mist.Rotation = 90
		mist.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.55, 0), NumberSequenceKeypoint.new(1, 1) })
		mist.Parent = cloud
		Kit.loop(cloud, 3.1, { Position = UDim2.fromScale(0.54, y + 0.4 * size) })
		local def = PetsConfig.Get(id)
		if def and Kit.HALO[def.Rarity] then -- on the art layer: the list does not cut turning rays, that layer does
			Kit.halo(layer, Kit.HALO[def.Rarity], { Position = UDim2.fromScale(0.5, y - 0.08 * size), Size = 1.2 * size, ZIndex = layer.ZIndex + 1 })
		end
		task.spawn(function() -- a frame later: the model is the heaviest part of the opening
			task.wait()
			if api.IsCurrent() then
				local vf = Kit.viewport(m, "View", { 0.5, 0.46, 1.3, 1.15 }, 3)
				Kit.popOut(vf, { Grow = 0.022 })
				Kit.petAlive(vf, id, "Normal", "None")
			end
		end)
	end
	local cards = {}
	local h = math.min(0.27 * W, 0.9 * H) -- on a low screen one row fills the window: its words stay large
	local bh = math.max(0.15, tapPx / h) -- a buy button, as a share of its card
	local a = 0.04 -- where the picture begins; the words end at 0.03 over the button
	local span = 0.955 - bh - 0.03 - a
	local function card(parent, r, x, w) -- x: px from the row's first card
		local look, i = CARDS[r.Id], #cards + 1
		local rect = { (EDGE + x + w / 2) / LW, 0.5 * h / (h + gap), w / LW, h / (h + gap) }
		local sq = h / w -- a square is sized by it
		local eh = look.Split[1] * span
		local f, layer = nil, nil
		if look.World then
			f = Kit.slab(parent, { Name = r.Id, Rect = rect, Pair = look.Face, Corner = CORNER, ZIndex = parent.ZIndex + 1 })
			Kit.ownEdge(f, look.Face)
			bag.add(TierScene.Mount(f, look.World, { Group = true, Corner = CORNER, Level = 3, Focus = Vector2.new(0.5, a + eh / 2), ZIndex = 0 }).Destroy)
			WindowScene.Veil(f, look.Shade, CORNER, 90, { 0, 1, 0.42, 1, 0.68, 0.5, 1, 0.25 }) -- the words' ground
		else
			f, layer = Kit.face(parent, rect, look.Face, w, h, if look.Sign then nil else { 0.5, a + eh / 2, 1.15 }, nil, CORNER, if look.Sign then math.max(52, 0.105 * H) else nil, look.Sign)
			f.Name = r.Id
		end
		local z = f.ZIndex + 2
		local box = Kit.box(f, "Picture", { 0.5, a + eh / 2, eh * sq, eh }, z)
		if r.Pet then
			stage(box, layer, r.Pet, a + eh / 2, eh)
			local hit = Instance.new("TextButton") -- a tap on the pet shows what it can do
			hit.Name, hit.Text, hit.BackgroundTransparency, hit.ZIndex, hit.AnchorPoint = "PetHit", "", 1, z + 5, Vector2.new(0.5, 0.5)
			hit.Position, hit.Size, hit.Parent = UDim2.fromScale(0.5, a + eh / 2), UDim2.fromScale(0.94, eh), f
			hit.Activated:Connect(function()
				Kit.Sfx("UIClick")
				PetInfo.Open(r.Pet)
			end)
		else
			local icon = UITheme.icon(box, look.Icon, { Name = "Icon", Size = UDim2.fromScale(1, 1), ZIndex = z })
			Kit.loop(icon, 1.4 + 0.2 * i, { Position = UDim2.fromScale(0.5, 0.46) })
		end
		local y, th, lh = a + eh, look.Split[2] * span, (look.Split[3] or 0) * span
		local name = Kit.text(f, { Name = "Title", Text = look.Title or r.Name, Rect = { 0.5, y + th / 2, 0.92, th * 0.92 }, ZIndex = z + 4, Stroke = 0.14 })
		name:SetAttribute("SculptGlow", look.World ~= nil)
		if look.Line then
			Kit.text(f, { Name = "Line", Text = string.format(look.Line, r.Minutes or 0), Rect = { 0.5, y + th + lh / 2, look.LineW or 0.9, lh * 0.9 }, ZIndex = z + 4, Stroke = 0.1 })
		end
		cards[i] = { Reward = r, Face = f, Picture = box, Size = math.min(w, h) * 0.9,
			Buy = button(f, "Buy", { 0.5, 0.955 - bh / 2, 0.86, bh }, z + 4, 0.86 * w / (bh * h), 3.2 + 0.7 * (i % 4)) }
	end
	local function shelf(n)
		local on, parts, x = {}, 0, 0
		for _, id in ROWS[n] do
			if REWARDS[id] then
				table.insert(on, REWARDS[id])
				parts += CARDS[id].Wide or 1
			end
		end
		if #on > 0 then
			local r = row("Row" .. n, h + gap)
			for _, reward in on do
				local w = (CARDS[reward.Id].Wide or 1) * (W - gap * (#on - 1)) / parts
				card(r, reward, x, w)
				x += w + gap
			end
		end
	end

	local function rewards() -- the page's cards: the first row at once, the others a frame later each. Made when the page is first seen
		if EggCard.Shown() then
			local px = math.max(math.min(0.4 * W, 0.92 * (H - top - gap)), tapPx * 3.75)
			EggCard.Mount(row("WinterEgg", px + gap), { (EDGE + W / 2) / LW, 0.5 * px / (px + gap), W / LW, px / (px + gap) }, W, px, { Bag = bag, IsCurrent = api.IsCurrent, TapPx = tapPx, Body = body, Dims = d })
		end
		for n = 1, #ROWS do
			if n > 1 then
				task.wait()
			end
			if alive then
				shelf(n)
				tick()
			end
		end
	end

	------------------------------------------------------------------------------------------------ pets on tiles
	-- A grid that scrolls with some of his pets (rows of Kit.ownedPets) on the bag's tiles. o = { Name, Rect, W and H (px), Cols, Shape = its width / height, Pets, Y = the middle of the picture, Look = with the pet's own effect, Dress = fn(row, tile,
	-- front): what is written on it, and what a tap does }
	local function petGrid(parent, o)
		local own, gw, gh = o.Pets, o.W, o.H
		local grid = Kit.scroll(parent, { Name = "Grid", Rect = o.Rect })
		local cols = o.Cols
		local cells, cell = Kit.cellGrid(grid, cols, o.Shape, gw, gh), (gw - 6) / cols / o.Shape
		cells.Count(#own)
		local function tile(i)
			local e = own[i]
			local rarity = e.Pet.Rarity
			local holder = UITheme.frame(grid, { Name = e.Uid, Transparency = 1, ZIndex = grid.ZIndex + 1 })
			cells.Place(holder, i)
			local b = Instance.new("TextButton")
			b.Name, b.Text, b.AutoButtonColor, b.BorderSizePixel, b.AnchorPoint, b.ZIndex = "Tile", "", false, 0, Kit.CENTER, holder.ZIndex + 1
			Kit.place(b, 0.5, 0.5, 0.94, 0.94)
			b.Parent = holder
			local t = Kit.tsrTile(b, rarity, { Corner = 0.12, Bare = true })
			local front = UITheme.frame(holder, { Name = "Front", Transparency = 1, Size = b.Size, Position = b.Position, ZIndex = b.ZIndex + 1 })
			TierScene.Mount(t.Face, rarity, { Species = e.Pet.SpeciesId, Front = front, FrontZIndex = front.ZIndex + 3, Corner = 0.09, Edge = t.Rim })
			local pop = TierScene.Pop(rarity)
			local view = Kit.viewport(front, "View", { 0.5, o.Y, pop, 1.1 * pop }, front.ZIndex + 2)
			Kit.petPicture(view, e.Pet.SpeciesId, e.Pet.SizeTier, if o.Look then e.Pet.MutMod else "None", false)
			Kit.popOut(view, { Grow = 0.03, Shadow = 0.35 })
			b.Activated:Connect(o.Dress(e, t, front))
		end
		task.spawn(function() -- the tiles in sight and one row more, two a frame
			local made = {}
			while grid.Parent do
				local n, y = 0, grid.CanvasPosition.Y
				for i = math.max(1, (y // cell) * cols + 1), math.min(#own, ((y + gh) // cell + 2) * cols) do
					if n < 2 and not made[i] then
						made[i], n = true, n + 1
						tile(i)
					end
				end
				task.wait()
			end
		end)
		return grid
	end
	local function lit(t, on) -- a tile that is chosen has a white edge
		t.Edge.Color, t.Light.Transparency = if on then C.White else t.Tone.Edge, if on then 0 else 1
	end

	------------------------------------------------------------------------------------------------ trade pets
	local barPx = math.max(0.115 * H, tapPx + 6)
	local room = H - barPx - gap -- the grid's height in px
	local cols = math.max(4, W // math.max(0.16 * W, 150))
	local shape = math.max(0.95, W / cols / (0.93 * room)) -- a whole card is in sight, on a low screen a wide one with its words larger in it
	local T = if shape > 1.1 then { { 0.105, 0.155 }, { 0.68, 0.175 }, { 0.87, 0.2 } } else { { 0.095, 0.12 }, { 0.71, 0.14 }, { 0.88, 0.16 } } -- where its three lines stand, and how high
	local bar = Kit.card(page.Trade, { Name = "Bar", Tone = "Row", Rect = { 0.5, 1 - barPx / 2 / H, 1, barPx / H }, Corner = 0.3 })
	local btnH = math.max(0.76, tapPx / barPx)
	local allW, goW = 0.21, 0.31
	local all = button(bar, "All", { 0.008 + allW / 2, 0.5, allW, btnH }, bar.ZIndex + 2, allW * W / (btnH * barPx), 5.1)
	local go = button(bar, "Trade", { 0.992 - goW / 2, 0.5, goW, btnH }, bar.ZIndex + 2, goW * W / (btnH * barPx), 3.2)
	local midX, midW = (0.008 + allW + 0.992 - goW) / 2, 0.984 - allW - goW - 0.03
	local hint = Kit.text(bar, { Name = "Hint", Text = "Tap the pets to trade", Rect = { midX, 0.5, midW, 0.5 }, Stroke = 0.12 })
	local function amount(name, icon, x)
		local w = 0.48 * midW
		local r, _, l = UITheme.iconLabel(bar, icon, { Name = name, Text = "0", Size = UDim2.fromScale(w, 0.72), Position = UDim2.fromScale(x, 0.5), Ratio = w * W / (0.72 * barPx), IconScale = 1.1, Stroke = 0.12, ZIndex = bar.ZIndex + 2 })
		return r, l
	end
	local flakeRow, flakeText = amount("GetSnowflakes", "icon_snowflake", midX - 0.25 * midW)
	local cashRow, cashText = amount("GetMoney", "icon_cash", midX + 0.25 * midW)
	Kit.textStyle(cashText, "Cash")
	local empty = Kit.box(page.Trade, "Empty", { 0.5, 0.5, 1, 1 })
	local ice = UITheme.icon(empty, "icon_frozen", { Name = "Icon", Size = UDim2.fromScale(0.62 * H / W, 0.62), Position = UDim2.fromScale(0.5, 0.4), ZIndex = empty.ZIndex + 1 })
	Kit.loop(ice, 1.9, { Position = UDim2.fromScale(0.5, 0.37) })
	local how = Kit.text(empty, { Name = "Line", Text = "", Rect = { 0.5, 0.86, 0.94, 0.15 }, Stroke = 0.13 })
	how:SetAttribute("SculptGlow", true)

	local mine, chosen, grid, stand, traded = {}, {}, nil, nil, 0 -- mine: what can be traded; chosen[Uid] = its row; stand: what the grid shows
	local function weigh() -- the bar: what he gets for the chosen
		local n, flakes, money, uids = 0, 0, 0, {}
		for uid, e in chosen do
			n, flakes, money = n + 1, flakes + e.Flakes, money + e.Money
			table.insert(uids, uid)
		end
		hint.Visible, flakeRow.Visible, cashRow.Visible = n == 0, n > 0, n > 0
		flakeText.Text, cashText.Text = "+" .. whole(flakes), "+$" .. UITheme.fmtShort(money)
		local full = n >= math.min(#mine, FrostTrade.MOST)
		paint(all, if full then "CHOOSE NONE" else "CHOOSE ALL", "Sky", nil, function()
			local left = if full then 0 else FrostTrade.MOST
			for _, e in mine do -- the ones worth most first
				chosen[e.Uid] = if left > 0 then e else nil
				left -= 1
				if e.Mark then
					e.Mark()
				end
			end
			weigh()
		end)
		if n == 0 then
			paint(go, "TRADE", QUIET)
		else
			paint(go, string.format("TRADE %d PET%s", n, if n == 1 then "" else "S"), BUY, nil, function()
				traded = os.clock()
				ask("FrostTrade", { Uids = uids })
			end)
		end
	end
	local function dress(e, t, front)
		local z = front.ZIndex + 4
		local look = PetsConfig.Mutations[e.Pet.MutMod]
		local size = if e.Pet.SizeTier == "Normal" then "" else e.Pet.SizeTier .. " "
		Kit.text(front, { Name = "Look", Text = size .. look.Name, Color = UITheme.shade(look.Color, 0.25), Rect = { 0.5, T[1][1], 0.9, T[1][2] }, ZIndex = z, Stroke = 0.16 })
		Kit.text(front, { Name = "PetName", Text = e.Def.Name, Rect = { 0.5, T[2][1], 0.92, T[2][2] }, ZIndex = z, Stroke = 0.16 })
		UITheme.icon(front, "icon_snowflake", { Name = "Snow", Size = UDim2.fromScale(0.16, T[3][2]), Position = UDim2.fromScale(0.11, T[3][1]), ZIndex = z })
		Kit.text(front, { Name = "Flakes", Text = whole(e.Flakes), XAlign = Enum.TextXAlignment.Left, Rect = { 0.35, T[3][1], 0.31, T[3][2] }, ZIndex = z, Stroke = 0.16 })
		Kit.textStyle(Kit.text(front, { Name = "Money", Text = "$" .. UITheme.fmtShort(e.Money), XAlign = Enum.TextXAlignment.Right, Rect = { 0.74, T[3][1], 0.43, T[3][2] }, ZIndex = z, Stroke = 0.16 }), "Cash")
		local check = UITheme.icon(front, "icon_check", { Name = "Chosen", Size = UDim2.fromScale(0.36, 0.36), Position = UDim2.fromScale(0.82, 0.36), ZIndex = z + 2 })
		function e.Mark()
			local on = chosen[e.Uid] ~= nil
			if on and not check.Visible then
				UITheme.pop(check, 0.5, 0.25)
			end
			check.Visible = on
			lit(t, on)
		end
		check.Visible = false
		e.Mark()
		return function()
			Kit.Sfx("UIClick")
			local n = 0
			for _ in chosen do
				n += 1
			end
			if not chosen[e.Uid] and n >= FrostTrade.MOST then
				UITheme.shake(all.Holder)
				return
			end
			chosen[e.Uid] = if chosen[e.Uid] then nil else e
			e.Mark()
			weigh()
		end
	end
	local function stock(p, now) -- what he has to trade; the grid is made anew when that changes
		mine = {}
		local bonus = FrostTrade.Bonus(p)
		local moneyX = if hasPass("DoubleStardust") or (tonumber(p.MoneyBoostExpiresUnix) or 0) > now then ShopConfig.PassPerks.DoubleStardust.StardustMult else 1
		local cold = false -- a frosty one stands in his pen
		for _, e in Kit.ownedPets() do
			cold = cold or e.Slot ~= nil and F.Trade.Look[e.Pet.MutMod] ~= nil
			if FrostTrade.Can(p, e.Uid) then
				e.Flakes, e.Money = FrostTrade.Worth(e.Pet, bonus, moneyX)
				table.insert(mine, e)
			end
		end
		table.sort(mine, function(a, b)
			if a.Flakes ~= b.Flakes then
				return a.Flakes > b.Flakes
			end
			return a.Uid < b.Uid
		end)
		local key = {}
		for i, e in mine do
			key[i] = e.Uid .. ":" .. e.Flakes .. ":" .. e.Money
		end
		local is = table.concat(key, " ")
		if is == stand then
			return cold
		end
		if stand and os.clock() - traded < 10 then -- they are gone: the Snowflakes fly
			traded = 0
			Fx.flash(bar, 0.3, bar.ZIndex + 12)
			burst({ X = 0.5, Y = room / 2 / H, Size = 0.8 * room, Bits = { "icon_snowflake", "vfx_star4", "rew_bill" }, Color = ICE, N = 24 })
		end
		stand = is
		local still = chosen
		chosen = {}
		for _, e in mine do
			chosen[e.Uid] = if still[e.Uid] then e else nil
		end
		if grid then
			grid:Destroy()
			grid = nil
		end
		bar.Visible, empty.Visible = #mine > 0, #mine == 0
		if #mine > 0 then
			grid = petGrid(page.Trade, { Rect = { 0.5, room / 2 / H, 1, room / H }, W = W, H = room, Cols = cols, Shape = shape, Pets = mine, Y = 0.4, Look = true, Dress = dress })
		end
		weigh()
		return cold
	end

	------------------------------------------------------------------------------------------------ Freeze a Pet: which one
	-- His pets without an effect, best first, on the bag's tiles with what they earn. A tap picks one, the price freezes it.
	local function pick(price)
		local p, own = Kit.Profile(), {}
		for _, e in Kit.ownedPets() do
			if e.Def and (e.Pet.MutMod or "None") == "None" then
				table.insert(own, e)
			end
		end
		local found = 0 -- the index makes every pet earn a little more
		for _ in if type(p.UnlockedIndexIds) == "table" then p.UnlockedIndexIds else {} do
			found += 1
		end
		local share = if d.Phone then { 0.97, 1 } else { 0.78, 0.92 }
		local box, close, dim = Kit.overlay(body, { Name = "Pick", W = share[1], H = share[2], TapOutside = true, Scene = "Frost" })
		local bw, bhPx = 1.04 * share[1] * W, 1.04 * share[2] * H -- the box in px
		local function rect(x, y, w, ht)
			return { (x + w / 2) / bw, (y + ht / 2) / bhPx, w / bw, ht / bhPx }
		end
		local m, line1, foot = 0.03 * bhPx, math.max(0.12 * bhPx, 34), math.max(0.11 * bhPx, tapPx)
		local head = Kit.text(box, { Name = "Title", Text = "PICK A PET TO FREEZE", Rect = rect(m, m, bw - 2 * m, line1), Stroke = 0.14 })
		head:SetAttribute("SculptGlow", true)
		local gw, gh = bw - 2 * m, bhPx - line1 - foot - 4 * m
		if #own == 0 then
			Kit.text(box, { Name = "Empty", Text = if next(p.OwnedPets or {}) then "All your pets have an effect!" else "No pets yet. Fly and save some!", Rect = rect(0.15 * bw, line1 + 2 * m + 0.4 * gh, 0.7 * bw, 0.18 * gh), Body = false })
		end
		local by, bw2 = bhPx - m - foot, math.min(0.36 * bw, 5 * foot)
		local cancel = button(box, "No", rect(bw / 2 - 0.03 * bw - bw2, by, bw2, foot), box.ZIndex + 2, bw2 / foot, 3.2)
		paint(cancel, "CANCEL", QUIET, nil, close)
		local yes = button(box, "Yes", rect(bw / 2 + 0.03 * bw, by, bw2, foot), box.ZIndex + 2, bw2 / foot, 3.2)
		paint(yes, whole(price), QUIET, "icon_snowflake")
		local chosen = nil -- the picked tile
		petGrid(box, { Rect = rect(m, line1 + 2 * m, gw, gh), W = gw, H = gh, Cols = math.max(4, gw // math.max(0.27 * bhPx, 100)), Shape = 1, Pets = own, Y = 0.45, Dress = function(e, t, front)
			local earns = Kit.PetIncome({ SpeciesId = e.Pet.SpeciesId, SizeTier = e.Pet.SizeTier }, found)
			Kit.textStyle(Kit.text(front, { Name = "Money", Text = "$" .. UITheme.fmtShort(earns) .. "/s", Rect = { 0.5, 0.85, 0.94, 0.22 }, ZIndex = front.ZIndex + 4, Stroke = 0.18 }), "Cash")
			return function()
				Kit.Sfx("UIClick")
				if chosen then
					lit(chosen, false)
				end
				chosen = t
				lit(t, true)
				head.Text = "FREEZE " .. string.upper(e.Def.Name) .. "?"
				paint(yes, whole(price), BUY, "icon_snowflake", function()
					close()
					ask("FrostBuy", { Id = "Freeze", Uid = e.Uid })
				end)
			end
		end })
		if not Fx.reduced() then -- it comes up from below, as the window did
			local rest = box.Position
			box.Position, dim.BackgroundTransparency = rest + UDim2.fromScale(0, 0.04), 1
			TweenService:Create(box, TweenInfo.new(0.34, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = rest }):Play()
			TweenService:Create(dim, TweenInfo.new(0.2), { BackgroundTransparency = 0.35 }):Play()
		end
	end

	------------------------------------------------------------------------------------------------ state
	local shown, gifted = nil, nil -- the Snowflakes and the gift as last painted
	local function pay(face, corner, from, size, bit) -- from: what the burst comes out of
		Fx.flash(face, corner, face.ZIndex + 12)
		local at = from.AbsolutePosition + from.AbsoluteSize / 2 - body.AbsolutePosition
		burst({ X = at.X / body.AbsoluteSize.X, Y = at.Y / body.AbsoluteSize.Y, Size = size, Bits = { bit, "vfx_star4", bit }, Color = ICE, N = 16 })
	end
	function tick()
		if not alive then -- a refresh queued as the window closed
			return
		end
		local p, now = Kit.Profile(), workspace:GetServerTimeNow()
		local st = EventsConfig.FrostState(now)
		local loaded = Kit.Attr("DataLoaded") == true
		local flakes = tonumber(p.Snowflakes) or 0
		local bought = if type(p.FrostBought) == "table" then p.FrostBought else {}
		if loaded and flakes ~= shown then
			if shown then
				UITheme.countTo(purseText, shown, flakes, 0.6, { Format = whole })
				UITheme.pop(purse, 1.2, 0.35)
			else
				purseText.Text = whole(flakes)
			end
			shown = flakes
		end
		local soon = now < st.SeasonStarts -- its first day is still to come
		local left = if st.Live then lasts(st.SeasonEnds - now) elseif soon then lasts(st.SeasonStarts - now) else "OVER"
		if clock then
			clock.Text = left
		end

		local again = st.Live and st.NextAt < st.SeasonEnds -- he comes once more
		if loaded and page.Trade.Visible then
			local cold = stock(p, now)
			how.Text = if not st.Live then (if soon then "Frostfall is coming soon!" else "Frostfall is over!")
				elseif cold then "Your frosty pets are in your pen!"
				elseif st.Active then "Boreas is here! Save frosty pets now!"
				elseif again then "Boreas brings frosty pets in " .. UITheme.fmtClock(st.NextAt - now)
				else "Frostfall ends soon!"
		end
		title.Text = if st.Active then "BOREAS IS HERE! " .. UITheme.fmtClock(st.EndsAt - now)
			elseif again then "BOREAS COMES IN " .. UITheme.fmtClock(st.NextAt - now)
			elseif st.Live then "FROSTFALL ENDS IN " .. UITheme.fmtClock(st.SeasonEnds - now)
			elseif soon then "FROSTFALL IS COMING SOON"
			else "FROSTFALL IS OVER"
		if line.Visible ~= st.Active then
			line.Visible = st.Active
			Kit.place(title, x0 + titleW / 2, if st.Active then 0.36 else 0.5, titleW, 0.46)
		end
		local took = tonumber(p.FrostGift) == st.Cycle
		local free = loaded and st.Active and not took
		gift.Holder.Visible = free or again
		UITheme.setBadge(ready, free)
		if free then
			paint(gift, "FREE GIFT", BUY, "icon_gift", function()
				ask("FrostGift")
			end)
		else
			paint(gift, "GIFT IN " .. UITheme.fmtClock(st.NextAt - now), QUIET)
		end
		if took and gifted == false then -- taken with the window open
			pay(boreas, 0.2, gift.Holder, top * 2, "icon_snowflake")
		end
		gifted = if loaded then took else nil

		for _, c in cards do
			local r, b = c.Reward, c.Buy
			local snows = nil -- his Snow Trail is on or off; nil while he has none
			if r.Id == "Trail" and loaded and type(p.Trails) == "table" then
				snows = p.Trails.Snow
			end
			if snows ~= nil then
				paint(b, if snows then "ON" else "OFF", if snows then BUY else QUIET, nil, function()
					ask("FrostTrail", { On = not snows })
				end)
			elseif not (loaded and st.Live) then
				paint(b, if loaded then "OVER" else "...", QUIET)
			elseif r.Pass and hasPass(r.Pass) then
				paint(b, "ALWAYS ON", HAVE)
			elseif EventsConfig.FrostHad(r, bought[r.Id], st) then
				paint(b, if r.Once == "Season" then "OWNED" else "WHEN BOREAS COMES", if r.Once == "Season" then HAVE else QUIET)
			elseif flakes < r.Price then
				paint(b, whole(flakes) .. " / " .. whole(r.Price), QUIET, "icon_snowflake")
			else
				paint(b, whole(r.Price), BUY, "icon_snowflake", function()
					if r.Id == "Freeze" then
						pick(r.Price)
					else
						ask("FrostBuy", { Id = r.Id })
					end
				end)
			end
			local had = tonumber(bought[r.Id]) or 0
			if loaded and c.Had and c.Had ~= had and CARDS[r.Id].Burst then
				pay(c.Face, CORNER, c.Picture, c.Size, CARDS[r.Id].Icon)
			end
			c.Had = if loaded then had else nil
		end
	end
	Kit.watch(bag, { "Snowflakes", "FrostGift", "FrostBought", "Trails", "OwnedPets", "PlotSlots", "EquippedPets", "Airship", "MoneyBoostExpiresUnix" }, { "DataLoaded", "PassesOwned" }, tick)
	local listed = false
	function show(key)
		for k, p in page do
			p.Visible = k == key
		end
		tabs.Set(key)
		tick()
		if key == "Rewards" and not listed then
			listed = true
			task.spawn(rewards)
		end
	end
	show("Trade")
	task.spawn(function()
		while alive do
			task.wait(1)
			local ok, err = pcall(tick)
			if not ok then
				warn("[FrostScreen] tick failed: " .. tostring(err))
			end
		end
	end)
	return bag.clear
end

return FrostScreen
