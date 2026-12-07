--!nocheck
-- ShopScreen (S5, Wave 2; REF-185): three tabs. PASSES = grid of Game Pass cards, BOOSTS = Developer Product rows,
-- UPGRADES = the two Stardust upgrades (HubAction BuyUpgrade { Upgrade }). Robux prices are fetched live once per
-- session (MarketplaceService:GetProductInfoAsync, GetProductInfo as fallback; ShopConfig PriceRobux until then).
-- Buttons: amber "R$ 299" -> HubAction PromptPurchase { Kind = "Pass" | "Product", Key } (the server prompts);
-- Id == 0 -> slate "SOON"; owned pass -> slate "OWNED"; paid random items (RandomLuck) -> disabled "UNAVAILABLE" with
-- "Not available in your region" while the RandomItemsRestricted attribute is not false (fail-closed like the
-- server), and every RandomLuck item keeps a blue VIEW ODDS link to the Odds screen.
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
	VIP = { "glyph_star", "VIP", "Gold" },
	DoubleStardust = { "icon_stardust", "x2", "Gold" },
	DoubleWingPower = { "icon_wingpower", "x2", "Sky" },
	AutoLaunch = { "icon_wings", ">>", "Lime" },
	InstantOverdrive = { "icon_overdrive", "⚡", "Gold" },
	LuckPotion15 = { "icon_luck", "🍀", "Lime" },
	StarterBundle = { "icon_gift", "🎁", "Pink" },
	ServerSkyEvent = { "glyph_star", "★", "Purple" },
	BagCapacity = { "icon_pets", "🐾", "Orange" },
	Pedestals = { "glyph_pedestal", "🏛", "Sky" },
}
local UPGRADES = {
	{ Key = "BagCapacity", Name = "Bigger Bag", Desc = "Pet bag holds 100 pets (was 50)." },
	{ Key = "Pedestals", Name = "Extra Pedestal", Desc = "+1 pedestal on your base plot." },
}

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
	local entries = {} -- { Kind, Def, Button, Holder, Note, Desc, Price, Odds }
	local promptLock = 0

	local function onBuy(e)
		if e.Kind == "Upgrade" then
			Kit.HubAction("BuyUpgrade", { Upgrade = e.Def.Key })
		elseif os.clock() >= promptLock then
			promptLock = os.clock() + 1.5
			Kit.HubAction("PromptPurchase", { Kind = e.Kind, Key = e.Def.Key })
		end
	end

	local function page(name)
		local s = Kit.scroll(body, { Name = name, Rect = { 0.5, listTop + (1 - listTop) / 2, 1, 1 - listTop } })
		s.Visible = false
		pages[name] = s
		return s
	end

	-- PASSES: grid of cards (3 columns when there is room, else 2)
	local passPage = page("Passes")
	local cols = if d.W >= 3 * 190 then 3 else 2
	local CARD_A = 1.05
	local grid = Kit.grid(passPage, cols, CARD_A)
	grid.HorizontalAlignment = Enum.HorizontalAlignment.Center
	local cardHpx = (d.W - 8) / cols / CARD_A * 0.94
	local cbh = math.max(0.2, tapPx / cardHpx)
	for i, def in ShopConfig.Passes do
		local cell = UITheme.frame(passPage, { Name = def.Key, Transparency = 1, ZIndex = passPage.ZIndex + 1, LayoutOrder = i })
		local card = UITheme.frame(cell, { Name = "Card", Size = UDim2.fromScale(0.94, 0.94), ZIndex = cell.ZIndex + 1 })
		UITheme.gradient(card, cardColors(def.Key), 90)
		UITheme.corner(card, 0.08)
		UITheme.stroke(card, 0.02, nil, Enum.ApplyStrokeMode.Border)
		UITheme.tile(card, UITheme.Images.Stripes, 0.06, 0.35, card.ZIndex)
		local iz = card.ZIndex + 2
		icon(card, def.Key, { 0.2, 0.22, 0.3, 0.3 * CARD_A }, iz)
		Kit.text(card, { Name = "Title", Text = def.Name, XAlign = Enum.TextXAlignment.Left, Rect = { 0.67, 0.2, 0.6, 0.17 }, ZIndex = iz })
		local desc = Kit.text(card, { Name = "Desc", Text = def.Desc, Rect = { 0.5, 0.53, 0.9, 0.26 }, ZIndex = iz, Stroke = 0.12 })
		local by = 0.96 - cbh / 2
		local e = { Kind = "Pass", Def = def, Desc = desc }
		if def.RandomLuck then
			e.Button = Kit.button(card, { Name = "Buy", Text = "", Kind = "Gold", Rect = { 0.3, by, 0.5, cbh }, ZIndex = iz, OnActivated = function()
				onBuy(e)
			end })
			e.Odds = Kit.button(card, { Name = "ViewOdds", Text = "VIEW ODDS", Kind = "Sky", Rect = { 0.76, by, 0.4, cbh }, ZIndex = iz, OnActivated = function()
				Kit.Open("Odds", nil)
			end })
		else
			e.Button = Kit.button(card, { Name = "Buy", Text = "", Kind = "Gold", Rect = { 0.5, by, 0.9, cbh }, ZIndex = iz, OnActivated = function()
				onBuy(e)
			end })
		end
		table.insert(entries, e)
	end

	-- BOOSTS / UPGRADES: full-width rows (icon, name + description, VIEW ODDS, price). Narrow bodies (phones) stack
	-- the price over VIEW ODDS so the name keeps a readable width.
	local stacked = d.W < 700
	local rowHpx = if stacked then math.max(d.H * 0.3, tapPx * 2.4) else math.max(d.H * 0.24, tapPx * 1.35)
	local rowA = (d.W - 8) / rowHpx
	local rbh = if stacked then math.max(0.36, tapPx / (rowHpx * 0.9)) else math.max(0.5, tapPx / (rowHpx * 0.9))
	local function rowList(name, list, kind)
		local p = page(name)
		Kit.list(p)
		for i, def in list do
			local row = Kit.row(p, def.Key, rowA, i)
			local card = UITheme.frame(row, { Name = "Card", Size = UDim2.fromScale(0.985, 0.9), ZIndex = row.ZIndex + 1 })
			UITheme.gradient(card, cardColors(def.Key), 0)
			UITheme.corner(card, 0.18)
			UITheme.stroke(card, 0.03, nil, Enum.ApplyStrokeMode.Border)
			UITheme.tile(card, UITheme.Images.Stripes, 0.05, 0.35, card.ZIndex)
			local iz = card.ZIndex + 2
			local iw = 0.8 / (rowA * 0.985 / 0.9) -- square icon, 80 % of the card height
			icon(card, def.Key, { 0.02 + iw / 2, 0.5, iw, 0.8 }, iz)
			local tx = 0.04 + iw
			local priceW = math.min(0.3, 2.6 * rbh / (rowA * 0.985 / 0.9))
			local oddsW = priceW * 0.85
			if stacked then
				priceW, oddsW = math.min(0.32, 3.2 * rbh / (rowA * 0.985 / 0.9)), math.min(0.32, 3.2 * rbh / (rowA * 0.985 / 0.9))
			end
			local besideOdds = def.RandomLuck and not stacked
			local textW = 1 - tx - priceW - 0.04 - (if besideOdds then oddsW + 0.02 else 0)
			Kit.text(card, { Name = "Title", Text = def.Name, XAlign = Enum.TextXAlignment.Left, Rect = { tx + textW / 2, 0.3, textW, 0.34 }, ZIndex = iz })
			local desc = Kit.text(card, { Name = "Desc", Text = def.Desc, XAlign = Enum.TextXAlignment.Left, Rect = { tx + textW / 2, 0.7, textW, 0.32 }, ZIndex = iz, Stroke = 0.12 })
			local e = { Kind = kind, Def = def, Desc = desc }
			local twoUp = stacked and def.RandomLuck
			e.Button = Kit.button(card, { Name = "Buy", Text = "", Kind = "Gold", Rect = { 0.98 - priceW / 2, if twoUp then 0.03 + rbh / 2 else 0.5, priceW, rbh }, ZIndex = iz, OnActivated = function()
				onBuy(e)
			end })
			if def.RandomLuck then
				local oddsRect = if twoUp then { 0.98 - priceW / 2, 0.97 - rbh / 2, priceW, rbh } else { 0.96 - priceW - oddsW / 2, 0.5, oddsW, rbh }
				e.Odds = Kit.button(card, { Name = "ViewOdds", Text = "VIEW ODDS", Kind = "Sky", Rect = oddsRect, ZIndex = iz, OnActivated = function()
					Kit.Open("Odds", nil)
				end })
			end
			table.insert(entries, e)
		end
	end
	rowList("Boosts", ShopConfig.Products, "Product")
	rowList("Upgrades", UPGRADES, "Upgrade")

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
			Kit.setButton(e.Button, text, kind, off)
			if e.Kind == "Upgrade" and not off then
				if not e.Icon then
					e.Icon = true
					Kit.buttonIcon(e.Button, "icon_stardust")
				end
			elseif e.Icon then
				e.Icon = nil
				Kit.clearButtonIcon(e.Button)
			end
			e.Desc.Text = note or def.Desc
			e.Desc.TextColor3 = if note then C.Gold else C.White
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
