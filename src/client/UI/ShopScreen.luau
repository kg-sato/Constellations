--!nocheck
-- ShopScreen (S5, Wave 2; REF-185): three tabs, PASSES (Game Passes), BOOSTS (Developer Products) and UPGRADES (the
-- two Stardust upgrades, HubAction BuyUpgrade { Upgrade }), all as the same big cards in a scrolling grid (3 columns,
-- 2 on phones): large icon, full name, one-line effect, price button at the bottom. Robux prices are fetched live
-- once per session (MarketplaceService:GetProductInfoAsync, GetProductInfo as fallback; ShopConfig PriceRobux until
-- then). Buttons: amber "R$ 299" -> HubAction PromptPurchase { Kind = "Pass" | "Product", Key } (the server prompts);
-- Id == 0 -> slate "SOON"; owned pass -> slate "OWNED"; paid random items (RandomLuck) -> disabled "UNAVAILABLE" with
-- "Not available in your region" while the RandomItemsRestricted attribute is not false (fail-closed like the
-- server), and every RandomLuck item keeps a blue VIEW ODDS link to the Odds screen.
-- REF-185 hero row (top of PASSES, the landing tab): a gold-framed pink-to-orange Starter Bundle deal card spanning
-- cols - 1 grid columns (all of them on 2-column phones) with the normal Luck Potion card in the last column; same
-- buy path and button states as the grid cards. The row collapses once WingTier >= 2 (the server refuses the bundle).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local ShopScreen = {}

local C = UITheme.Colors
local BUNDLE_WING_TIER = 2 -- mirrors MonetizationServer: the Starter Bundle is refused once the player owns tier 2

local ICONS = {
	MultiPet = { "icon_paw", "x3", "Purple" },
	VIP = { "icon_crown", "VIP", "Gold" },
	DoubleStardust = { "icon_stardust", "x2", "Gold" },
	DoubleWingPower = { "icon_wingpower", "x2", "Sky" },
	AutoLaunch = { "icon_wings", ">>", "Lime" },
	InstantOverdrive = { "icon_overdrive", "⚡", "Gold" },
	LuckPotion15 = { "icon_potion", "🍀", "Lime" },
	StarterBundle = { "icon_gift", "🎁", "Pink" },
	ServerSkyEvent = { "glyph_star", "★", "Purple" },
	BagCapacity = { "icon_pets", "🐾", "Orange" },
	Pedestals = { "glyph_pedestal", "🏛", "Sky" },
}
local UPGRADES = {
	{ Key = "BagCapacity", Name = "Bigger Bag", Desc = "Pet bag holds 100 pets (was 50)." },
	{ Key = "Pedestals", Name = "Extra Pedestal", Desc = "+1 pedestal on your base plot." },
}
-- one-line card effects (ShopConfig Desc is a sentence; it stays the fallback)
local EFFECT = {
	MultiPet = "Roll 3 pets per landing",
	VIP = "+25% Luck, +1 Pedestal",
	DoubleStardust = "x2 Stardust",
	DoubleWingPower = "x2 Wing Power",
	AutoLaunch = "Auto re-launch",
	InstantOverdrive = "Overdrive READY now",
	LuckPotion15 = "+100% Luck, 15 min",
	StarterBundle = "Tier 2 wings + Rare pet",
	ServerSkyEvent = "Sky Event for everyone",
	BagCapacity = "Bag holds 100 pets",
	Pedestals = "+1 pedestal",
}
-- hero deal contents: one short line (>= 13 px on a 20:9 phone) + item icons with captions { icon, caption, rarity }
local DEAL_LINE = "Tier 2 Wings + Rare Pet + Luck"
local DEAL_ITEMS = { { "icon_wings", "TIER 2" }, { "icon_pets", "RARE", "Rare" }, { "icon_luck", "15 MIN" } }

local priceCache = {} -- "Pass:<id>" / "Product:<id>" -> live Robux price, kept for the session
local ownedCache = {} -- pass key -> true (display only: the server re-checks every purchase)
local asked = {}

local function fetchPrice(kind, id, onPrice)
	local key = kind .. ":" .. id
	if priceCache[key] then
		onPrice(priceCache[key])
		return
	end
	task.spawn(function()
		local infoType = if kind == "Pass" then Enum.InfoType.GamePass else Enum.InfoType.Product
		local ok, info = pcall(function()
			return MarketplaceService:GetProductInfoAsync(id, infoType)
		end)
		if not ok then
			ok, info = pcall(function()
				return MarketplaceService:GetProductInfo(id, infoType)
			end)
		end
		local price = if ok and type(info) == "table" then tonumber(info.PriceInRobux) else nil
		if price then
			priceCache[key] = price
			onPrice(price)
		end
	end)
end

local function checkOwned(def, onOwned)
	if def.Id == 0 or asked[def.Key] then
		return
	end
	asked[def.Key] = true
	task.spawn(function()
		local ok, res = pcall(function()
			return MarketplaceService:UserOwnsGamePassAsync(Players.LocalPlayer.UserId, def.Id)
		end)
		if ok and res == true then
			ownedCache[def.Key] = true
			onOwned()
		elseif not ok then
			asked[def.Key] = nil -- API hiccup: ask again next time the shop opens
		end
	end)
end

local function icon(parent, key, rect, z)
	local spec = ICONS[key] or { "glyph_star", "?", "Slate" }
	return UITheme.icon(parent, spec[1], { Name = "Icon", Size = UDim2.fromScale(rect[3], rect[4]), Position = UDim2.fromScale(rect[1], rect[2]), ZIndex = z, Fallback = { Glyph = spec[2], Kind = spec[3] } })
end

local function cardColors(key)
	local spec = ICONS[key]
	local pair = UITheme.Gradients[spec and spec[3] or "Purple"] or UITheme.Gradients.Purple
	return { UITheme.shade(pair[1], -0.15), UITheme.shade(pair[2], -0.5) }
end

function ShopScreen.Build(body, _args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local tapPx = if d.Touch then 46 else 30
	local th = Kit.tap(d, 0.11)
	local listTop = th + 0.025
	local pages = {}
	local entries = {} -- { Kind, Def, Button, Desc, Odds, BtnAspect, Icon; hero deal: Line, Price }
	local promptLock = 0

	local function onBuy(e)
		if e.Kind == "Upgrade" then
			Kit.HubAction("BuyUpgrade", { Upgrade = e.Def.Key })
		elseif os.clock() >= promptLock then
			promptLock = os.clock() + 1.5
			Kit.HubAction("PromptPurchase", { Kind = e.Kind, Key = e.Def.Key })
		end
	end

	-- every tab: the same big cards in a fixed scrolling grid
	local vw, vh = d.W, (1 - listTop) * d.H -- scroll size in px
	local cols = if (vw - 6) / 3 >= 170 then 3 else 2
	local cellWpx = (vw - 6) / cols
	local cellHpx = math.max(vh / 2, tapPx / 0.28 / 0.94) -- two rows fill the page; the button stays <= 28 % of a card
	local aspect = math.clamp(cellWpx / cellHpx, 0.8, 1.5)
	local cardWpx, cardHpx = cellWpx * 0.94, cellWpx / aspect * 0.94
	local cbh = math.max(0.16, tapPx / cardHpx)
	local btnTop = 0.96 - cbh
	local effY = btnTop - 0.065
	local nameY = effY - 0.13 -- name box 0.15 tall: long names wrap to two readable lines on phones
	local iconH = nameY - 0.075 - 0.04

	-- one grid card (cell frame sized and placed by the caller's grid)
	local function addCard(p, def, kind)
		local cell = UITheme.frame(p, { Name = def.Key, Transparency = 1, ZIndex = p.ZIndex + 1 })
		local card = UITheme.frame(cell, { Name = "Card", Size = UDim2.fromScale(0.94, 0.94), ZIndex = cell.ZIndex + 1 })
		UITheme.gradient(card, cardColors(def.Key), 90)
		UITheme.corner(card, 0.08)
		UITheme.stroke(card, 0.02, nil, Enum.ApplyStrokeMode.Border)
		UITheme.tile(card, UITheme.Images.Stars, 0.14, 0.22, card.ZIndex)
		UITheme.gloss(card, 0.12)
		local iz = card.ZIndex + 2
		-- Day 6: a slow sunburst behind the product and a shaded rim
		UITheme.rays(card, { Alpha = 0.2, Size = 1.0, By = "X", Position = UDim2.fromScale(0.5, 0.04 + iconH / 2), Spin = 90, ZIndex = iz - 1 })
		UITheme.innerShade(card, 0.28, 0.1)
		UITheme.glow(card, UDim2.fromScale(0.5, 0.04 + iconH / 2), UDim2.fromScale(1.2, iconH * 1.35), C.White, 0.55, iz - 1)
		icon(card, def.Key, { 0.5, 0.04 + iconH / 2, 0.9, iconH }, iz)
		Kit.text(card, { Name = "Title", Text = def.Name, Rect = { 0.5, nameY, 0.92, 0.15 }, ZIndex = iz })
		local desc = Kit.text(card, { Name = "Desc", Text = EFFECT[def.Key] or def.Desc, Rect = { 0.5, effY, 0.92, 0.08 }, ZIndex = iz, Stroke = 0.12 })
		local by = btnTop + cbh / 2
		local e = { Kind = kind, Def = def, Desc = desc }
		local buyW = if def.RandomLuck then 0.5 else 0.9
		e.BtnAspect = buyW * cardWpx / (cbh * cardHpx)
		e.Button = Kit.button(card, { Name = "Buy", Text = "", Kind = "Gold", Rect = { if def.RandomLuck then 0.3 else 0.5, by, buyW, cbh }, ZIndex = iz, OnActivated = function()
			onBuy(e)
		end })
		if def.RandomLuck then
			e.Odds = Kit.button(card, { Name = "ViewOdds", Text = "VIEW ODDS", Kind = "Cyan", Rect = { 0.76, by, 0.4, cbh }, ZIndex = iz, OnActivated = function()
				Kit.Open("Odds", nil)
			end })
		end
		table.insert(entries, e)
		return cell
	end

	local function page(name, list, kind)
		local p = Kit.scroll(body, { Name = name, Rect = { 0.5, listTop + (1 - listTop) / 2, 1, 1 - listTop } })
		p.Visible = false
		pages[name] = p
		local grid = Kit.cellGrid(p, cols, aspect, vw, vh)
		local cells = {}
		for i, def in list do
			cells[i] = addCard(p, def, kind)
		end
		grid.Count(#cells)
		for i, cell in cells do
			grid.Place(cell, i)
		end
		return p, grid, cells
	end

	-- REF-185 hero row = grid row 1 of PASSES (scrolls away; a pinned row would leave phones no room for cards)
	local setHero = nil -- fn(on): show / collapse the hero row and re-place the pass cards under it
	do
		local p, grid, cells = page("Passes", ShopConfig.Passes, "Pass")
		local bundle, potion = nil, nil
		for _, def in ShopConfig.Products do
			if def.Key == "StarterBundle" then
				bundle = def
			elseif def.Key == "LuckPotion15" then
				potion = def
			end
		end
		if bundle then
			local span = if cols >= 3 and potion then cols - 1 else cols
			local hero = UITheme.frame(p, { Name = "Hero", Transparency = 1, ZIndex = p.ZIndex + 1 })
			local side = if span < cols then addCard(p, potion, "Product") else nil
			-- framed deal card: chunky gold rim (black outer + inner stroke) around a saturated pink -> orange face
			local hW, hH = span * cellWpx - 0.06 * cellWpx, cardHpx -- card px, same margins as the grid cards
			local rim = hH * 0.045
			local fW, fH = hW - 2 * rim, hH - 2 * rim
			local card = UITheme.frame(hero, { Name = "Deal", Size = UDim2.fromScale(1 - 0.06 / span, 0.94), ZIndex = hero.ZIndex + 1 })
			UITheme.gradient(card, { C.Gold, UITheme.Gradients.Orange[2] }, 90)
			UITheme.corner(card, 0.1)
			UITheme.stroke(card, 0.02, nil, Enum.ApplyStrokeMode.Border)
			local face = UITheme.frame(card, { Name = "Face", Size = UDim2.fromScale(fW / hW, fH / hH), ZIndex = card.ZIndex + 1 })
			UITheme.gradient(face, { Color3.fromHex("#FF3D7F"), Color3.fromHex("#FF9F1C") }, 0)
			UITheme.corner(face, 0.08)
			UITheme.stroke(face, 0.015, nil, Enum.ApplyStrokeMode.Border)
			UITheme.tile(face, UITheme.Images.Stars, 0.16, 0.2, face.ZIndex)
			UITheme.gloss(face, 0.14)
			local iz = face.ZIndex + 3
			-- right column: gold glow behind the three item icons, captions, price pill
			local glow = UITheme.frame(face, { Name = "Glow", Size = UDim2.fromScale(0.42, 0.8), Position = UDim2.fromScale(0.78, 0.4), Color = C.Gold, Transparency = 0.5, ZIndex = face.ZIndex + 2 })
			UITheme.corner(glow, 0.5)
			for i, it in DEAL_ITEMS do
				local x = 0.52 + 0.13 * i
				UITheme.icon(face, it[1], { Name = "Item" .. i, Size = UDim2.fromScale(0.12, 0.42), Position = UDim2.fromScale(x, 0.34), ZIndex = iz })
				Kit.text(face, { Name = "Caption" .. i, Text = it[2], Color = it[3] and Kit.rarityColor(it[3]), Rect = { x, 0.6, 0.125, 0.12 }, ZIndex = iz, Stroke = 0.14 })
			end
			local pill = UITheme.pill(face, { Name = "Price", Kind = "Lime", Text = "R$ " .. UITheme.fmt(bundle.PriceRobux), Size = UDim2.fromScale(0.26, 0.2), Position = UDim2.fromScale(0.78, 0.83), ZIndex = iz })
			-- left column: tilted ribbon, title, contents line, buy + VIEW ODDS (>= 46 px tall on touch)
			local ribbon = UITheme.ribbon(face, { Name = "Ribbon", Text = "BEST VALUE", Color = UITheme.Gradients.Purple[1], Size = UDim2.fromScale(0.26, 0.17), Position = UDim2.fromScale(0.17, 0.1), ZIndex = iz + 2 })
			ribbon.Rotation = -6
			Kit.text(face, { Name = "Title", Text = "STARTER BUNDLE!", Rect = { 0.31, 0.36, 0.54, 0.22 }, ZIndex = iz, Stroke = 0.12, XAlign = Enum.TextXAlignment.Left })
			local line = Kit.text(face, { Name = "Desc", Text = DEAL_LINE, Rect = { 0.31, 0.545, 0.54, 0.12 }, ZIndex = iz, Stroke = 0.12, XAlign = Enum.TextXAlignment.Left })
			local bh = math.max(0.27, tapPx / fH)
			local by = 0.95 - bh / 2
			local e = { Kind = "Product", Def = bundle, Desc = line, Line = DEAL_LINE, Price = pill:FindFirstChild("Label") }
			e.Button = Kit.button(face, { Name = "Buy", Text = "", Kind = "Gold", Rect = { 0.17, by, 0.26, bh }, ZIndex = iz, OnActivated = function()
				onBuy(e)
			end })
			if bundle.RandomLuck then
				e.Odds = Kit.button(face, { Name = "ViewOdds", Text = "VIEW ODDS", Kind = "Cyan", Rect = { 0.43, by, 0.22, bh }, ZIndex = iz, OnActivated = function()
					Kit.Open("Odds", nil)
				end })
			end
			table.insert(entries, e)

			local heroOn = nil
			setHero = function(on)
				if on == heroOn then
					return
				end
				heroOn = on
				hero.Visible = on
				if side then
					side.Visible = on
				end
				local top = if on then cols else 0 -- grid slots the hero row takes
				grid.Count(#cells + top)
				for i, cell in cells do
					grid.Place(cell, i + top)
				end
				grid.Place(hero, 1)
				hero.Size = UDim2.fromScale(span / cols, hero.Size.Y.Scale)
				hero.Position = UDim2.fromScale(span / cols / 2, hero.Position.Y.Scale)
				if side then
					grid.Place(side, cols)
				end
			end
		end
	end
	page("Boosts", ShopConfig.Products, "Product")
	page("Upgrades", UPGRADES, "Upgrade")

	local refresh
	local function robux(e)
		local price = priceCache[e.Kind .. ":" .. e.Def.Id] or e.Def.PriceRobux
		return "R$ " .. UITheme.fmt(price)
	end
	refresh = function()
		local restricted = Kit.Attr("RandomItemsRestricted") ~= false
		local p = Kit.Profile()
		local bought = if type(p.UpgradesBought) == "table" then p.UpgradesBought else {}
		local dust = Kit.Num("Stardust", 0)
		for _, e in entries do
			local def = e.Def
			local text, kind, off, note = nil, "Gold", false, nil
			if e.Kind == "Upgrade" then
				local cost = ShopConfig.Upgrades[def.Key].Cost
				if bought[def.Key] then
					text, kind, off = "OWNED", "Slate", true
				elseif dust < cost then
					text, kind, off = "NEED " .. UITheme.fmtShort(cost - dust), "Slate", true
				else
					text = UITheme.fmtShort(cost)
				end
			elseif e.Kind == "Pass" and (ownedCache[def.Key] or (def.Key == "VIP" and Kit.Attr("VIP") == true)) then
				text, kind, off = "OWNED", "Slate", true
			elseif def.Id == 0 then
				text, kind, off = "SOON", "Slate", true
			elseif def.RandomLuck and restricted then
				text, kind, off, note = "UNAVAILABLE", "Slate", true, "Not available in your region"
			elseif def.Key == "StarterBundle" and Kit.Num("WingTier", 1) >= BUNDLE_WING_TIER then
				text, kind, off, note = "NEW FLYERS", "Slate", true, "Only before your first wing upgrade"
			else
				text = robux(e)
			end
			if e.Price then -- hero deal: the pill always shows the price, so a live button just says BUY
				e.Price.Text = robux(e)
				if not off then
					text = "BUY!"
				end
			end
			Kit.setButton(e.Button, text, kind, off)
			if e.Kind == "Upgrade" and not off then
				if not e.Icon then
					e.Icon = true
					Kit.buttonIcon(e.Button, "icon_stardust", nil, e.BtnAspect)
				end
			elseif e.Icon then
				e.Icon = nil
				Kit.clearButtonIcon(e.Button)
			end
			e.Desc.Text = note or e.Line or EFFECT[def.Key] or def.Desc
			e.Desc.TextColor3 = if note then C.Gold else C.White
		end
		if setHero then
			setHero(Kit.Num("WingTier", 1) < BUNDLE_WING_TIER)
		end
	end

	-- live prices and pass ownership (async; each answer re-renders while the screen is open)
	local function later()
		if api.IsCurrent() then
			refresh()
		end
	end
	for _, e in entries do
		if e.Kind ~= "Upgrade" and e.Def.Id ~= 0 then
			fetchPrice(e.Kind, e.Def.Id, later)
			if e.Kind == "Pass" then
				checkOwned(e.Def, later)
			end
		end
	end
	bag.add(MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player, passId, purchased)
		if player ~= Players.LocalPlayer or not purchased then
			return
		end
		for _, def in ShopConfig.Passes do
			if def.Id ~= 0 and def.Id == passId then
				ownedCache[def.Key] = true
			end
		end
		later()
	end))

	local tabs = Kit.tabs(body, { { Key = "Passes", Text = "PASSES" }, { Key = "Boosts", Text = "BOOSTS" }, { Key = "Upgrades", Text = "UPGRADES" } }, { 0.5, th / 2, 0.72, th }, function(key)
		for name, s in pages do
			s.Visible = name == key
		end
	end)
	tabs.Set("Passes")
	pages.Passes.Visible = true

	Kit.watch(bag, { "UpgradesBought" }, { "Stardust", "VIP", "RandomItemsRestricted", "WingTier" }, refresh)
	refresh()
	return bag.clear
end

return ShopScreen
