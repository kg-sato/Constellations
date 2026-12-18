--!nocheck
-- ShopScreen. UI LOCK (2026-12-17, References/H_Lobby_UI_Lock/LOCK_GUIDE.md): do not change this without the owner.
--   LAYOUT = Tap Simulator REBORN (TSR-02 / TSR-03). The four sections are pills INSIDE the gold header band (Shop
--   title, Featured / Upgrades / Passes / Boosts, X: Kit.headTabs); they jump the one long list below and the section
--   on screen is the lit pill. Never tabs beside the window.
--     FEATURED  a hero deal over the left two thirds (the Starter Bundle while it can still be bought, then +2 Pet
--               Drops, then the Sky Event) and two promo cards stacked in the right third
--     UPGRADES  the Stardust ladders (ShopConfig.Ladders, HubAction BuyLevel { Key }): "x8 > x16" and the price
--     PASSES    Game Passes      BOOSTS  Developer Products
--     The three lower sections are vertical cards, 3 to 5 in a row: title, picture, value, price.
--   SKIN = Throw Food For Animals (TFA-15 / TFA-16 / TFA-18): bright faces lit from the top with a soft sunburst and a
--   thin edge, dark pill tags, lime price buttons, a dark pill heading between two rules over each section. No stud
--   dots, no tilted tags.
-- Open("Shop", { Section = "Upgrades" }) starts at that section.
-- Robux prices are fetched live once per session (ShopConfig PriceRobux until then). Buttons: green price -> HubAction
-- PromptPurchase { Kind = "Pass" | "Product", Key } (the server prompts); Id == 0 -> "SOON"; owned pass -> "OWNED"; paid
-- random items (RandomLuck) -> "UNAVAILABLE" while the RandomItemsRestricted attribute is not false (fail-closed like the
-- server). Day 18: the ODDS button and the Odds screen are gone (owner's request).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local ShopScreen = {}

local C = UITheme.Colors
local hex = Color3.fromHex
local BUNDLE_WING_TIER = 2 -- mirrors MonetizationServer: the Starter Bundle is refused once the player owns tier 2
local ROBUX = utf8.char(0xE002)

-- face colours (top to bottom), icon, the value on the icon's pill tag, title, effect line
local ART = {
	MultiPet = { Face = { hex("#FF5FC8"), hex("#8E4BFF") }, Icon = "icon_pets", Mark = "x3", Title = "+2 Pets", Line = "Get 3 pets every landing!" },
	VIP = { Face = { hex("#FFE14A"), hex("#FF9A1F") }, Icon = "icon_crown", Title = "VIP", Line = "+25% luck, +1 pen space!" },
	DoubleStardust = { Face = { hex("#FFD33D"), hex("#F2A20C") }, Icon = "icon_stardust", Mark = "x2", Title = "x2 Stardust", Line = "Get x2 Stardust!" },
	DoubleWingPower = { Face = { hex("#58D6FF"), hex("#2C78F5") }, Icon = "icon_wingpower", Mark = "x2", Title = "x2 Wing Power", Line = "Train x2 faster!" },
	AutoLaunch = { Face = { hex("#8DF25A"), hex("#1FB85B") }, Icon = "icon_wings", Title = "Auto Launch", Line = "Fly again by itself!" },
	InstantOverdrive = { Face = { hex("#FFD84A"), hex("#FF7A1F") }, Icon = "icon_overdrive", Title = "Overdrive Now" },
	LuckPotion15 = { Face = { hex("#7DF27A"), hex("#12A86A") }, Icon = "icon_potion", Title = "x2 Luck 15 min" },
	StarterBundle = { Face = { hex("#FF6A9C"), hex("#FF9F2E") }, Icon = "icon_gift", Title = "Starter Bundle" },
	ServerSkyEvent = { Face = { hex("#B07BFF"), hex("#5B3DF0") }, Icon = "icon_star", Title = "Sky Event" },
}
local LADDER_ART = {
	Training = { Face = { hex("#4FC8FF"), hex("#2367E8") }, Title = "TRAINING SPEED" },
	Income = { Face = { hex("#FFC93A"), hex("#EE8A12") }, Title = "PEN INCOME" },
	Luck = { Face = { hex("#69E86B"), hex("#119A58") }, Title = "LUCKY CHARM" },
	Bag = { Face = { hex("#FF8C5A"), hex("#E0417A") }, Title = "BAG SIZE" },
	Space = { Face = { hex("#B98BFF"), hex("#6B45EA") }, Title = "PEN SPACE" },
}
local SECTIONS = { { Key = "Featured", Text = "Featured" }, { Key = "Upgrades", Text = "Upgrades" }, { Key = "Passes", Text = "Passes" }, { Key = "Boosts", Text = "Boosts" } }
-- the promo cards beside the hero deal: the first two of these that are not the hero and not an owned pass
local PROMO = { "MultiPet", "VIP", "ServerSkyEvent", "LuckPotion15", "InstantOverdrive" }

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

local function owned(key)
	return ownedCache[key] or (key == "VIP" and Kit.Attr("VIP") == true)
end

-- UI LOCK (TFA-16 / TFA-18): an offer card is a bright face lit from the top, a soft sunburst and light behind its
-- picture (at rx, ry of the face; glow = the light's size) and a crisp thin edge. No stud dots.
local function face(parent, rect, pair, rx, ry, glow)
	local f = UITheme.frame(parent, { Name = "Face", ZIndex = parent.ZIndex + 1 })
	Kit.place(f, rect[1], rect[2], rect[3], rect[4])
	UITheme.gradient(f, { UITheme.shade(pair[1], 0.1), pair[2] }, 90)
	UITheme.corner(f, 0.06)
	f.ClipsDescendants = true -- the sunburst ends at the card
	UITheme.edge(f, 0.002, 1.5, C.Black)
	UITheme.rays(f, { Alpha = 0.24, Size = 2.2, Position = UDim2.fromScale(rx, ry), Spin = 60, ZIndex = f.ZIndex })
	UITheme.glow(f, UDim2.fromScale(rx, ry), UDim2.fromScale(glow or 1.1, glow or 1.1), C.White, 0.45, f.ZIndex)
	return f
end

-- TFA-16 / TFA-18: a dark pill tag that carries a card's value
local function tag(parent, rect, z)
	local p = UITheme.frame(parent, { Name = "Tag", Color = C.Navy, Transparency = 0.25, ZIndex = z })
	Kit.place(p, rect[1], rect[2], rect[3], rect[4])
	UITheme.corner(p, 0.5)
	return p
end

local function twoTone(label, pair)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new(pair[1], pair[2])
	g.Parent = label
	return g
end

function ShopScreen.Build(body, args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local tapPx = if d.Touch then 46 else 32
	local W, H = d.W - 8, d.H -- list width and window height in px
	local scroll = Kit.scroll(body, { Name = "List", Rect = { 0.5, 0.5, 1, 1 } })
	Kit.list(scroll)
	local heads = {} -- section key -> heading row
	local entries = {} -- { Kind, Def, Button, Desc, Base, Banner, Narrow }
	local ladders = {} -- { Key, Button, Now, Next, Level, Arrow, Shown }
	local order, promptLock = 0, 0

	local function row(name, px)
		order += 1
		return Kit.row(scroll, name, W / px, order)
	end

	-- TFA-15: a section opens with its name in a dark pill between two thin rules
	local function heading(s)
		local px = math.max(0.09 * H, 24)
		local r = row("Head_" .. s.Key, px)
		heads[s.Key] = r
		for _, x in { 0.2, 0.8 } do
			UITheme.frame(r, { Name = "Rule", Color = C.White, Transparency = 0.82, Size = UDim2.fromScale(0.32, math.max(0.04, 1.2 / px)), Position = UDim2.fromScale(x, 0.5), ZIndex = r.ZIndex + 1 })
		end
		UITheme.pill(r, { Name = "Title", Color = UITheme.Surface.Row[1], Text = s.Text, Size = UDim2.fromScale(0.26, 0.78), Stroke = 0.05, Gloss = false, ZIndex = r.ZIndex + 1 })
	end

	local function buy(e)
		if os.clock() >= promptLock then
			promptLock = os.clock() + 1.5
			Kit.HubAction("PromptPurchase", { Kind = e.Kind, Key = e.Def.Key })
		end
	end

	-- the price button of a card. Day 18 (owner: "remove the drop odds page"): the ODDS button that sat beside it on paid
	-- random items (RandomLuck) went with the page. Before any of those items gets a real Id, check Roblox's paid random
	-- items policy: it may want the real odds shown before the purchase.
	local function priceRow(f, e, x0, x1, y, h, z)
		local w = x1 - x0
		e.Button = Kit.button(f, { Name = "Buy", Text = "", Kind = "Lime", Corner = 0.12, Rect = { x0 + w / 2, y, w, h }, ZIndex = z, OnActivated = function()
			buy(e)
		end })
		table.insert(entries, e)
	end

	------------------------------------------------------------------------------------------------ featured
	-- UI LOCK (TSR-02): the hero deal over the left two thirds of the row, two promo cards stacked in the right third
	heading(SECTIONS[1])
	local bannerPx = math.max(0.46 * H, tapPx * 2.7)
	local bannerRow = row("Featured", bannerPx)
	local HERO_W, SIDE_W, SIDE_H = 0.64, 0.315, 0.455 -- shares of the row (0.015 margins, 0.03 between the promo cards)
	local featKey = nil
	local function defOf(list, key)
		for _, def in list do
			if def.Key == key then
				return def
			end
		end
		return nil
	end
	local function pictures(f, list, x0, x1, z)
		local n = #list
		for i, it in list do
			local w = (x1 - x0) / n
			local cell = Kit.box(f, "Item" .. i, { x0 + (i - 0.5) * w, 0.42, w * 0.94, 0.62 }, z)
			UITheme.frame(cell, { Name = "Back", Color = C.Black, Transparency = 0.72, ZIndex = z })
			UITheme.corner(cell.Back, 0.12)
			if it.Pet then
				Kit.petPicture(Kit.viewport(cell, "View", nil, z + 1), it.Pet, "Normal", it.Mut or "None", false)
			elseif it.Wing then
				Kit.wingPicture(Kit.viewport(cell, "View", nil, z + 1), it.Wing, 1.3)
			else
				UITheme.icon(cell, it.Icon, { Name = "View", Size = UDim2.fromScale(0.86, 0.86), ZIndex = z + 1 })
			end
			local l = Kit.text(cell, { Name = "Caption", Text = it.Text, Rect = { 0.5, 0.93, 1.1, 0.26 }, ZIndex = z + 3, Stroke = 0.14 })
			if it.Color then
				l.TextColor3 = it.Color
			end
		end
	end
	local function hero(key)
		local hw, hh = HERO_W * W, 0.94 * bannerPx
		local f = face(bannerRow, { 0.015 + HERO_W / 2, 0.5, HERO_W, 0.94 }, ART[key].Face, 0.72, 0.42)
		local z = f.ZIndex + 2
		local small = hw < 380 -- a phone's hero: short captions, a two-line title and no description line
		local bh = math.max(0.25, tapPx / hh)
		local title, line
		if key == "StarterBundle" then
			title, line = "STARTER BUNDLE", "Everything to fly far on day one!"
			pictures(f, { { Wing = 2, Text = "TIER 2" }, { Pet = "StarHamster", Text = if small then "RARE" else "RARE PET", Color = Kit.rarityColor("Rare") }, { Icon = "icon_potion", Text = "LUCK" } }, 0.47, 0.98, z)
		elseif key == "MultiPet" then
			title, line = "+2 PET DROPS", "Get 3 pets every landing, forever!"
			pictures(f, { { Pet = "PrismFox", Text = "x1" }, { Pet = "StormDragon", Mut = "Golden", Text = "x2" }, { Pet = "AstroCat", Text = "x3" } }, 0.47, 0.98, z)
		else
			title, line = "SKY EVENT", "Event pets and luck for the whole server!"
			pictures(f, { { Icon = "icon_star", Text = "x6" }, { Icon = "icon_overdrive", Text = "x12" }, { Icon = "icon_luck", Text = "x30" } }, 0.47, 0.98, z)
		end
		twoTone(Kit.text(f, { Name = "Title", Text = title, Rect = if small then { 0.235, 0.31, 0.44, 0.32 } else { 0.235, 0.3, 0.44, 0.3 }, ZIndex = z + 2, Stroke = 0.12 }), { hex("#FFFBD0"), hex("#FFD93B") })
		local descBot = 0.95 - bh - 0.02 -- above the price row, which is a full tap tall on phones
		local desc = Kit.text(f, { Name = "Desc", Text = line, Rect = { 0.235, (0.45 + descBot) / 2, 0.43, math.clamp(descBot - 0.45, 0.02, 0.2) }, ZIndex = z + 2, Stroke = 0.12 })
		desc.Visible = not small -- two thirds of a phone's row has no room for the line under the title
		local isPass = defOf(ShopConfig.Passes, key)
		priceRow(f, { Banner = true, Kind = if isPass then "Pass" else "Product", Def = isPass or defOf(ShopConfig.Products, key), Desc = desc, Base = line }, 0.025, 0.45, 0.95 - bh / 2, bh, z + 2)
		-- TFA-16: the value pill sits straight on the card's top edge (UI LOCK: no tilted tags)
		UITheme.pill(bannerRow, { Name = "Tag", Kind = "Gold", Text = "BEST VALUE!", Size = UDim2.fromScale(if d.Touch then 0.27 else 0.2, 0.17), Position = UDim2.fromScale(if d.Touch then 0.16 else 0.125, 0.085), Stroke = 0.06, ZIndex = f.ZIndex + 8 })
	end
	-- a promo card: picture at the left, its title over its price. The whole card is the tap target (a full tap even on
	-- a phone, where the card is under 60 px tall); the price button only shows the state, as DailyScreen's day cards do.
	local function promo(key, i)
		local art = ART[key]
		local pass = defOf(ShopConfig.Passes, key)
		local w, h = SIDE_W * W, SIDE_H * bannerPx
		local k = h / w -- the picture is a square at the card's left: k of the card's width
		local f = face(bannerRow, { 1 - 0.015 - SIDE_W / 2, if i == 1 then 0.03 + SIDE_H / 2 else 0.97 - SIDE_H / 2, SIDE_W, SIDE_H }, art.Face, 0.02 + 0.45 * k, 0.5)
		f.Name = "Promo" .. i
		local z = f.ZIndex + 2
		UITheme.icon(f, art.Icon, { Name = "Icon", Size = UDim2.fromScale(0.86 * k, 0.86), Position = UDim2.fromScale(0.02 + 0.45 * k, 0.5), ZIndex = z })
		local x0 = 0.04 + 0.9 * k
		local tw = 0.97 - x0
		local title = Kit.text(f, { Name = "Title", Text = art.Title, Rect = { x0 + tw / 2, 0.28, tw, 0.46 }, ZIndex = z, Stroke = 0.12 })
		local e = { Banner = true, Narrow = tw * w < 110, Kind = if pass then "Pass" else "Product", Def = pass or defOf(ShopConfig.Products, key), Desc = title, Base = art.Title }
		priceRow(f, e, x0, 0.97, 0.75, 0.4, z)
		e.Button.Active = false
		local hit = Instance.new("TextButton")
		hit.Name, hit.Text, hit.AutoButtonColor, hit.BackgroundTransparency = "Hit", "", false, 1
		hit.AnchorPoint, hit.Position = Kit.CENTER, UDim2.fromScale(0.5, 0.5)
		hit.Size, hit.ZIndex = UDim2.fromScale(1, 1), z + 30
		hit.Activated:Connect(function()
			if e.Button:GetAttribute("Disabled") ~= true then
				Kit.Sfx("UIClick")
				buy(e)
			end
		end)
		hit.Parent = f
	end
	local function featured()
		local heroKey = if Kit.Num("WingTier", 1) < BUNDLE_WING_TIER then "StarterBundle" elseif not owned("MultiPet") then "MultiPet" else "ServerSkyEvent"
		local sides = {}
		for _, key in PROMO do
			if #sides < 2 and key ~= heroKey and not owned(key) then
				table.insert(sides, key)
			end
		end
		local sig = heroKey .. "|" .. table.concat(sides, "|")
		if sig == featKey then
			return
		end
		featKey = sig
		bannerRow:ClearAllChildren()
		UITheme.aspect(bannerRow, W / bannerPx).DominantAxis = Enum.DominantAxis.Width
		for i = #entries, 1, -1 do
			if entries[i].Banner then
				table.remove(entries, i)
			end
		end
		hero(heroKey)
		for i, key in sides do
			promo(key, i)
		end
	end
	featured()

	------------------------------------------------------------------------------------------------ cards
	-- UI LOCK (TSR-03 / TFA-16 / TFA-18): the lower sections are vertical cards, 3 to 5 in a row (a card is at least
	-- 150 px wide on touch, 190 px with a mouse, and never taller than the window); a short last row is centred.
	-- build(f, item, z, w, h, bh, mid): w, h = the card in px, bh = the price button's share of its height, mid = the
	-- share above the button.
	local cols = math.clamp(math.floor(W / (if d.Touch then 150 else 190)), 2, 5)
	local cw = 0.97 / cols -- one column, as a share of the row
	local cardW = cw * 0.94 * W
	local cardPx = math.clamp(cardW * 1.3, tapPx * 3.2, 0.9 * H)
	local bh = math.max(0.2, tapPx / cardPx)
	local mid = 1 - bh - 0.05
	local function cards(name, list, build)
		for i0 = 1, #list, cols do
			local r = row(name .. i0, cardPx / 0.95)
			local n = math.min(cols, #list - i0 + 1)
			for j = 1, n do
				local it = list[i0 + j - 1]
				local f = face(r, { 0.5 + (j - 0.5 - n / 2) * cw, 0.5, cw * 0.94, 0.95 }, (LADDER_ART[it.Key] or ART[it.Key]).Face, 0.5, mid * 0.5, 0.85)
				f.Name = it.Key
				build(f, it, f.ZIndex + 2)
			end
		end
	end

	------------------------------------------------------------------------------------------------ upgrades
	heading(SECTIONS[2])
	cards("Upgrades", ShopConfig.Ladders, function(f, def, z)
		Kit.text(f, { Name = "Title", Text = LADDER_ART[def.Key].Title, Rect = { 0.5, mid * 0.11, 0.92, mid * 0.2 }, ZIndex = z, Stroke = 0.12 })
		local is = mid * 0.46
		UITheme.icon(f, def.Icon, { Name = "Icon", Size = UDim2.fromScale(is * cardPx / cardW, is), Position = UDim2.fromScale(0.5, mid * 0.47), ZIndex = z })
		local u = { Key = def.Key }
		u.Level = Kit.text(f, { Name = "Level", Rect = { 0.5, mid * 0.69, 0.6, mid * 0.15 }, ZIndex = z + 4, Stroke = 0.14 })
		-- the value pill: what the ladder gives now > what the next level gives
		local pill = tag(f, { 0.5, mid * 0.88, 0.86, mid * 0.2 }, z)
		u.Now = Kit.text(pill, { Name = "Now", Rect = { 0.24, 0.5, 0.42, 0.8 }, ZIndex = z + 1, Stroke = 0.1 })
		u.Arrow = UITheme.icon(pill, "icon_chevron", { Name = "Arrow", Size = UDim2.fromScale(0.12, 0.62), ZIndex = z + 1, Fallback = { Glyph = "▶", Kind = "Slate" } })
		u.Next = Kit.text(pill, { Name = "Next", Rect = { 0.76, 0.5, 0.42, 0.8 }, ZIndex = z + 1, Stroke = 0.1 })
		twoTone(u.Next, { hex("#FFF6A0"), hex("#FFC01F") })
		u.Button = Kit.button(f, { Name = "Buy", Text = "", Kind = "Lime", Corner = 0.12, Rect = { 0.5, 0.965 - bh / 2, 0.9, bh }, ZIndex = z, OnActivated = function()
			Kit.HubAction("BuyLevel", { Key = def.Key })
		end })
		Kit.buttonIcon(u.Button, "icon_stardust", nil, 0.9 * cardW / (bh * cardPx))
		table.insert(ladders, u)
	end)

	------------------------------------------------------------------------------------------------ passes and boosts
	-- title, picture (its "x2" in a dark pill tag at the corner, TFA-18), the line of what it does when it has one, price
	local function offer(f, def, z, kind)
		local art = ART[def.Key]
		local line = art.Line
		local title = Kit.text(f, { Name = "Title", Text = art.Title, Rect = if line then { 0.5, mid * 0.1, 0.94, mid * 0.18 } else { 0.5, mid * 0.14, 0.94, mid * 0.27 }, ZIndex = z, Stroke = 0.12 })
		local is = mid * (if line then 0.42 else 0.56)
		local icon = UITheme.icon(f, art.Icon, { Name = "Icon", Size = UDim2.fromScale(is * cardPx / cardW, is), Position = UDim2.fromScale(0.5, mid * (if line then 0.43 else 0.64)), ZIndex = z })
		if art.Mark then
			local m = tag(icon, { 0.86, 0.82, 0.62, 0.4 }, z + 4)
			twoTone(Kit.text(m, { Name = "Mark", Text = art.Mark, Rect = { 0.5, 0.5, 0.8, 0.86 }, ZIndex = z + 5, Stroke = 0.13 }), { hex("#FFF6A0"), hex("#FFB41F") })
		end
		local desc = if line then Kit.text(f, { Name = "Desc", Text = line, Rect = { 0.5, mid * 0.83, 0.92, mid * 0.3 }, ZIndex = z, Stroke = 0.12 }) else title
		priceRow(f, { Kind = kind, Def = def, Desc = desc, Base = line or art.Title }, 0.05, 0.95, 0.965 - bh / 2, bh, z)
	end
	heading(SECTIONS[3])
	cards("Passes", ShopConfig.Passes, function(f, def, z)
		offer(f, def, z, "Pass")
	end)
	heading(SECTIONS[4])
	local boosts = {}
	for _, def in ShopConfig.Products do
		if def.Key ~= "StarterBundle" then -- the featured hero sells it
			table.insert(boosts, def)
		end
	end
	cards("Boosts", boosts, function(f, def, z)
		offer(f, def, z, "Product")
	end)
	row("Foot", 0.04 * H)

	------------------------------------------------------------------------------------------------ state
	local function refresh()
		featured()
		local restricted = Kit.Attr("RandomItemsRestricted") ~= false
		local dust = Kit.Num("Stardust", 0)
		local levels = Kit.Profile().Levels
		for _, u in ladders do
			local now, level, cost, nextValue = ShopConfig.LadderValue(u.Key, levels)
			u.Now.Text = ShopConfig.LadderText(u.Key, now)
			u.Now.Position = UDim2.fromScale(if nextValue then 0.24 else 0.5, 0.5) -- a full ladder: its value alone, centred
			u.Arrow.Visible, u.Next.Visible = nextValue ~= nil, nextValue ~= nil
			u.Level.Text = "LV " .. level
			if u.Shown and u.Shown < level then
				UITheme.pop(u.Now, 1.35, 0.3)
			end
			u.Shown = level
			if cost then
				u.Next.Text = ShopConfig.LadderText(u.Key, nextValue)
				Kit.setButton(u.Button, UITheme.fmtShort(cost), if dust >= cost then "Lime" else "Slate", false)
			else
				Kit.clearButtonIcon(u.Button)
				Kit.setButton(u.Button, "MAX!", "Gold", true)
			end
		end
		for _, e in entries do
			local def = e.Def
			local text, kind, off, note = nil, "Lime", false, nil
			if e.Kind == "Pass" and owned(def.Key) then
				text, off = "OWNED", true
			elseif def.Id == 0 then
				text, kind, off = "SOON", "Slate", true
			elseif def.RandomLuck and restricted then
				text, kind, off, note = "UNAVAILABLE", "Slate", true, "Not available in your region"
				if e.Narrow then -- a phone's promo card has no room for the long word or the note
					text, note = "N/A", nil
				end
			else
				text = ROBUX .. " " .. UITheme.fmt(priceCache[e.Kind .. ":" .. def.Id] or def.PriceRobux)
			end
			Kit.setButton(e.Button, text, kind, off)
			e.Desc.Text = note or e.Base
		end
	end

	-- live prices and pass ownership (async; each answer re-renders while the screen is open)
	local function later()
		if api.IsCurrent() then
			refresh()
		end
	end
	for _, list in { ShopConfig.Passes, ShopConfig.Products } do
		local kind = if list == ShopConfig.Passes then "Pass" else "Product"
		for _, def in list do
			if def.Id ~= 0 then
				fetchPrice(kind, def.Id, later)
				if kind == "Pass" then
					checkOwned(def, later)
				end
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

	------------------------------------------------------------------------------------------------ header tabs
	local function jump(key, instant)
		local y = scroll.CanvasPosition.Y + heads[key].AbsolutePosition.Y - scroll.AbsolutePosition.Y
		y = math.clamp(y, 0, math.max(0, scroll.AbsoluteCanvasSize.Y - scroll.AbsoluteWindowSize.Y))
		if instant or UITheme.Motion.reduced then
			scroll.CanvasPosition = Vector2.new(0, y)
		else
			TweenService:Create(scroll, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { CanvasPosition = Vector2.new(0, y) }):Play()
		end
	end
	-- UI LOCK: the section tabs are pills in the header band (Kit.headTabs), never beside the window. A tap jumps the
	-- list to that heading; the section at the top of the window is the lit pill. Current stays nil, so a tap on the
	-- lit pill still jumps (Kit.tabs skips the current key).
	local tabs = Kit.headTabs(body, d, SECTIONS, function(key)
		jump(key)
	end)
	local function light(key)
		tabs.Set(key)
		tabs.Current = nil
	end
	local function spy()
		local at = SECTIONS[1].Key
		local atEnd = scroll.CanvasPosition.Y >= scroll.AbsoluteCanvasSize.Y - scroll.AbsoluteWindowSize.Y - 4 and scroll.CanvasPosition.Y > 4
		for _, s in SECTIONS do
			if atEnd or heads[s.Key].AbsolutePosition.Y <= scroll.AbsolutePosition.Y + scroll.AbsoluteWindowSize.Y * 0.35 then
				at = s.Key
			end
		end
		light(at)
	end
	bag.add(scroll:GetPropertyChangedSignal("CanvasPosition"):Connect(spy))
	light(SECTIONS[1].Key)

	Kit.watch(bag, { "Levels", "MaxPedestals" }, { "Stardust", "VIP", "RandomItemsRestricted", "WingTier" }, later) -- later: not after the window closed
	refresh()
	if type(args) == "table" and heads[args.Section or ""] then
		task.delay(0.05, function() -- the list needs one layout pass before it has positions
			if api.IsCurrent() then
				jump(args.Section, true)
			end
		end)
	end
	return bag.clear
end

return ShopScreen
