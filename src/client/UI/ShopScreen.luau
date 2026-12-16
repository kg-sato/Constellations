--!nocheck
-- ShopScreen (Day 11, the owner's request: "the shop should look like Steal an Egg", References/I_Steal_an_Egg): ONE long
-- list under "-- SECTION --" headings instead of tabs:
--   FEATURED  one wide banner: the Starter Bundle while it can still be bought, then +2 Pet Drops, then the Sky Event
--   UPGRADES  the Stardust ladders (ShopConfig.Ladders, HubAction BuyLevel { Key }): "x8 > x16" and the price
--   PASSES    Game Passes, two per row      BOOSTS  Developer Products, three per row
-- The jump tabs stand outside the window's right edge (the section on screen is yellow). Open("Shop", { Section =
-- "Upgrades" }) starts at that section.
-- Robux prices are fetched live once per session (ShopConfig PriceRobux until then). Buttons: green price -> HubAction
-- PromptPurchase { Kind = "Pass" | "Product", Key } (the server prompts); Id == 0 -> "SOON"; owned pass -> "OWNED"; paid
-- random items (RandomLuck) -> "UNAVAILABLE" while the RandomItemsRestricted attribute is not false (fail-closed like the
-- server), and every RandomLuck item keeps an ODDS button to the Odds screen.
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

-- face colours (left to right), icon, the big word on the icon, title, effect line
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
local SECTIONS = {
	{ Key = "Featured", Text = "FEATURED", Icon = "icon_gift", Color = { hex("#FFF27A"), hex("#FFC21F") } },
	{ Key = "Upgrades", Text = "UPGRADES", Icon = "icon_wingpower", Color = { hex("#8FE9FF"), hex("#2FB2FF") } },
	{ Key = "Passes", Text = "PASSES", Icon = "icon_crown", Color = { hex("#FFF27A"), hex("#FFC21F") } },
	{ Key = "Boosts", Text = "BOOSTS", Icon = "icon_potion", Color = { hex("#A7FF8A"), hex("#36D85A") } },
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

local function owned(key)
	return ownedCache[key] or (key == "VIP" and Kit.Attr("VIP") == true)
end

-- bright studded card: gradient face, a sunburst behind the picture, black outline. px = size in pixels
local function face(parent, rect, pair, raysAt, w, h)
	local f = UITheme.frame(parent, { Name = "Face", ZIndex = parent.ZIndex + 1 })
	Kit.place(f, rect[1], rect[2], rect[3], rect[4])
	UITheme.gradient(f, pair, 12)
	UITheme.corner(f, 0.05)
	f.ClipsDescendants = true -- the sunburst ends at the card
	UITheme.stroke(f, 0.016, C.Black, Enum.ApplyStrokeMode.Border)
	UITheme.tile(f, UITheme.Images.Stud, 0.1, 0.16 * h / w, f.ZIndex)
	UITheme.rays(f, { Alpha = 0.3, Size = 2.2, Position = UDim2.fromScale(raysAt, 0.42), Spin = 60, ZIndex = f.ZIndex })
	UITheme.glow(f, UDim2.fromScale(raysAt, 0.42), UDim2.fromScale(1.1, 1.1), C.White, 0.5, f.ZIndex)
	return f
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
	-- Day 16: the wide phone window has no room beside it, so the jump tabs take a column inside it, right of the list
	local tabCol = if d.Phone then math.max(tapPx, 0.15 * (d.PH or d.H)) * 1.5 / d.W else 0
	local W, H = d.W * (1 - tabCol) - 8, d.H -- list width and window height in px
	local scroll = Kit.scroll(body, { Name = "List", Rect = { (1 - tabCol) / 2, 0.5, 1 - tabCol, 1 } })
	Kit.list(scroll)
	local heads = {} -- section key -> heading row
	local entries = {} -- { Kind, Def, Button, Desc, Base }
	local ladders = {} -- { Key, Button, Now, Next, Level, Arrow, Shown }
	local order, promptLock = 0, 0

	local function row(name, px)
		order += 1
		return Kit.row(scroll, name, W / px, order)
	end

	local function heading(s)
		local r = row("Head_" .. s.Key, math.max(0.13 * H, 26))
		heads[s.Key] = r
		twoTone(Kit.text(r, { Name = "Title", Text = "-- " .. s.Text .. " --", Rect = { 0.5, 0.54, 0.8, 0.82 }, Stroke = 0.1 }), s.Color)
	end

	local function buy(e)
		if os.clock() >= promptLock then
			promptLock = os.clock() + 1.5
			Kit.HubAction("PromptPurchase", { Kind = e.Kind, Key = e.Def.Key })
		end
	end

	-- price button along the card's lower edge, with an ODDS button beside it for paid random items
	local function priceRow(f, e, x0, x1, y, h, z, px)
		local odds = e.Def.RandomLuck
		local w = x1 - x0
		-- px = the card's width: on a phone's three-a-row boost card a 0.31 ODDS button wrapped to "ODD S"
		local ow = if px and w * px < 180 then 0.42 else 0.31
		local bw = if odds then w * (0.97 - ow) else w
		e.Button = Kit.button(f, { Name = "Buy", Text = "", Kind = "Lime", Corner = 0.12, Rect = { x0 + bw / 2, y, bw, h }, ZIndex = z, OnActivated = function()
			buy(e)
		end })
		if odds then
			Kit.button(f, { Name = "ViewOdds", Text = "ODDS", Kind = "Purple", Corner = 0.12, Rect = { x1 - w * ow / 2, y, w * ow, h }, ZIndex = z, OnActivated = function()
				Kit.Open("Odds", nil)
			end })
		end
		table.insert(entries, e)
	end

	------------------------------------------------------------------------------------------------ featured
	heading(SECTIONS[1])
	local bannerPx = math.max(0.46 * H, tapPx * 2.7)
	local bannerRow = row("Featured", bannerPx)
	local bannerKey = nil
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
	local function banner()
		local key = if Kit.Num("WingTier", 1) < BUNDLE_WING_TIER then "StarterBundle" elseif not owned("MultiPet") then "MultiPet" else "ServerSkyEvent"
		if key == bannerKey then
			return
		end
		bannerKey = key
		bannerRow:ClearAllChildren()
		UITheme.aspect(bannerRow, W / bannerPx).DominantAxis = Enum.DominantAxis.Width
		for i = #entries, 1, -1 do
			if entries[i].Banner then
				table.remove(entries, i)
			end
		end
		local f = face(bannerRow, { 0.5, 0.5, 0.97, 0.94 }, ART[key].Face, 0.72, W * 0.97, bannerPx * 0.94)
		local z = f.ZIndex + 2
		local bh = math.max(0.25, tapPx / (bannerPx * 0.94))
		local title, line
		if key == "StarterBundle" then
			title, line = "STARTER BUNDLE", "Everything to fly far on day one!"
			pictures(f, { { Wing = 2, Text = "TIER 2" }, { Pet = "StarHamster", Text = "RARE PET", Color = Kit.rarityColor("Rare") }, { Icon = "icon_potion", Text = "LUCK" } }, 0.47, 0.98, z)
		elseif key == "MultiPet" then
			title, line = "+2 PET DROPS", "Get 3 pets every landing, forever!"
			pictures(f, { { Pet = "PrismFox", Text = "x1" }, { Pet = "StormDragon", Mut = "Golden", Text = "x2" }, { Pet = "AstroCat", Text = "x3" } }, 0.47, 0.98, z)
		else
			title, line = "SKY EVENT", "Event pets and luck for the whole server!"
			pictures(f, { { Icon = "icon_star", Text = "x6" }, { Icon = "icon_overdrive", Text = "x12" }, { Icon = "icon_luck", Text = "x30" } }, 0.47, 0.98, z)
		end
		twoTone(Kit.text(f, { Name = "Title", Text = title, Rect = { 0.235, 0.3, 0.44, 0.3 }, ZIndex = z + 2, Stroke = 0.12 }), { hex("#FFFBD0"), hex("#FFD93B") })
		local descBot = 0.95 - bh - 0.02 -- above the price row, which is a full tap tall on phones
		local desc = Kit.text(f, { Name = "Desc", Text = line, Rect = { 0.235, (0.45 + descBot) / 2, 0.43, math.min(0.2, descBot - 0.45) }, ZIndex = z + 2, Stroke = 0.12 })
		local isPass = defOf(ShopConfig.Passes, key)
		local e = { Banner = true, Kind = if isPass then "Pass" else "Product", Def = isPass or defOf(ShopConfig.Products, key), Desc = desc, Base = line }
		priceRow(f, e, 0.025, 0.45, 0.95 - bh / 2, bh, z + 2)
		-- the tilted yellow tag on the corner
		local tag = UITheme.frame(bannerRow, { Name = "Tag", Size = UDim2.fromScale(if d.Touch then 0.27 else 0.2, 0.19), Position = UDim2.fromScale(if d.Touch then 0.15 else 0.115, 0.09), ZIndex = f.ZIndex + 8 })
		tag.Rotation = -7
		UITheme.gradient(tag, { hex("#FFF27A"), hex("#FFC21F") }, 90)
		UITheme.corner(tag, 0.2)
		UITheme.stroke(tag, 0.09, C.Black, Enum.ApplyStrokeMode.Border)
		Kit.text(tag, { Name = "Label", Text = "BEST VALUE!", Rect = { 0.5, 0.5, 0.9, 0.78 }, ZIndex = tag.ZIndex + 1, Stroke = 0.12 })
	end
	banner()

	------------------------------------------------------------------------------------------------ upgrades
	heading(SECTIONS[2])
	local cardPx = math.max(0.36 * H, tapPx * 2.75)
	local function pair(name, list, build)
		for i = 1, #list, 2 do
			local r = row(name .. i, cardPx)
			for j = 0, 1 do
				local it = list[i + j]
				if it then
					local alone = list[i + 1] == nil -- the last odd card takes the whole row
					local w = if alone then 0.97 else 0.475
					build(r, it, { if alone then 0.5 elseif j == 0 then 0.2525 else 0.7475, 0.5, w, 0.93 }, w * W, cardPx * 0.93)
				end
			end
		end
	end
	pair("Upgrades", ShopConfig.Ladders, function(r, def, rect, w, h)
		local art = LADDER_ART[def.Key]
		-- a phone's two-a-row card (under 230 px): the title runs the full width over a smaller picture; beside a
		-- 0.46 picture "TRAINING SPEED" and "+0% > +10%" fell to the 12 px floor and were cut
		local narrow = w < 230
		local iconX = (if narrow then 0.3 else 0.46) * h / w -- the picture is a square at the card's left
		local f = face(r, rect, art.Face, iconX, w, h)
		f.Name = def.Key
		local z = f.ZIndex + 2
		local bh = math.max(0.28, tapPx / h)
		local mid = 1 - bh - 0.05
		local is, iy = (if narrow then 0.56 else 0.8) * mid, (if narrow then 0.64 else 0.53) * mid
		UITheme.icon(f, def.Icon, { Name = "Icon", Size = UDim2.fromScale(is * h / w, is), Position = UDim2.fromScale(iconX, iy), ZIndex = z })
		local tx0 = iconX + (if narrow then 0.3 else 0.4) * h / w
		local tw = 0.97 - tx0
		local ty = if narrow then mid * 0.66 else mid * 0.71
		Kit.text(f, { Name = "Title", Text = art.Title, Rect = if narrow then { 0.5, mid * 0.18, 0.94, mid * 0.3 } else { tx0 + tw / 2, mid * 0.26, tw, mid * 0.34 }, ZIndex = z, Stroke = 0.12 })
		local u = { Key = def.Key }
		u.Now = Kit.text(f, { Name = "Now", Rect = { tx0 + tw * 0.23, ty, tw * 0.44, mid * 0.48 }, ZIndex = z, Stroke = 0.1 })
		u.Arrow = UITheme.icon(f, "icon_chevron", { Name = "Arrow", Size = UDim2.fromScale(tw * 0.12, mid * 0.34), Position = UDim2.fromScale(tx0 + tw * 0.515, ty), ZIndex = z, Fallback = { Glyph = "▶", Kind = "Slate" } })
		u.Next = Kit.text(f, { Name = "Next", Rect = { tx0 + tw * 0.78, ty, tw * 0.42, mid * 0.54 }, ZIndex = z, Stroke = 0.1 })
		twoTone(u.Next, { hex("#FFF6A0"), hex("#FFC01F") })
		local bx0, bx1 = 0.03, 0.97
		u.Aspect = (bx1 - bx0) * w / (bh * h)
		u.Button = Kit.button(f, { Name = "Buy", Text = "", Kind = "Lime", Corner = 0.12, Rect = { (bx0 + bx1) / 2, 0.955 - bh / 2, bx1 - bx0, bh }, ZIndex = z, OnActivated = function()
			Kit.HubAction("BuyLevel", { Key = def.Key })
		end })
		Kit.buttonIcon(u.Button, "icon_stardust", nil, u.Aspect)
		u.Level = Kit.text(f, { Name = "Level", Rect = { iconX, if narrow then mid * 0.95 else mid * 0.86, (if narrow then 0.6 else 0.9) * h / w, mid * 0.22 }, ZIndex = z + 4, Stroke = 0.14 })
		table.insert(ladders, u)
	end)

	------------------------------------------------------------------------------------------------ passes
	heading(SECTIONS[3])
	pair("Passes", ShopConfig.Passes, function(r, def, rect, w, h)
		local art = ART[def.Key]
		local narrow = w < 230 -- as the ladders: the title over the whole width on a phone ("x2 Wing Power" was cut)
		local iconX = (if narrow then 0.3 else 0.46) * h / w
		local f = face(r, rect, art.Face, iconX, w, h)
		f.Name = def.Key
		local z = f.ZIndex + 2
		local bh = math.max(0.28, tapPx / h)
		local mid = 1 - bh - 0.05
		local is = (if narrow then 0.6 else 0.94) * mid
		local icon = UITheme.icon(f, art.Icon, { Name = "Icon", Size = UDim2.fromScale(is * h / w, is), Position = UDim2.fromScale(iconX, if narrow then mid * 0.64 else mid * 0.53), ZIndex = z })
		if art.Mark then
			twoTone(Kit.text(icon, { Name = "Mark", Text = art.Mark, Rect = { 0.76, 0.8, 0.66, 0.46 }, ZIndex = z + 5, Stroke = 0.13 }), { hex("#FFF6A0"), hex("#FFB41F") })
		end
		local tx0 = iconX + (if narrow then 0.32 else 0.42) * h / w
		local tw = 0.97 - tx0
		Kit.text(f, { Name = "Title", Text = art.Title, Rect = if narrow then { 0.5, mid * 0.18, 0.94, mid * 0.3 } else { tx0 + tw / 2, mid * 0.27, tw, mid * 0.36 }, ZIndex = z, Stroke = 0.12 })
		local wide = w > 0.6 * W -- a lone card is one line wide: keep its text under the title
		local desc = Kit.text(f, { Name = "Desc", Text = art.Line, Rect = { tx0 + tw / 2, if narrow then mid * 0.66 else mid * 0.72, tw * 0.94, mid * (if wide then 0.28 else 0.5) }, ZIndex = z, Stroke = 0.12 })
		priceRow(f, { Kind = "Pass", Def = def, Desc = desc, Base = art.Line }, 0.03, 0.97, 0.955 - bh / 2, bh, z, w)
	end)

	------------------------------------------------------------------------------------------------ boosts
	heading(SECTIONS[4])
	local boosts = {}
	for _, def in ShopConfig.Products do
		if def.Key ~= "StarterBundle" then -- the banner sells it
			table.insert(boosts, def)
		end
	end
	local boostPx = math.max(0.46 * H, tapPx * 3)
	local boostRow = row("Boosts", boostPx)
	for i, def in boosts do
		local art = ART[def.Key]
		local w, h = 0.97 / #boosts * W, boostPx * 0.93
		local f = face(boostRow, { 0.015 + (i - 0.5) * 0.97 / #boosts, 0.5, 0.95 / #boosts, 0.93 }, art.Face, 0.5, w, h)
		f.Name = def.Key
		local z = f.ZIndex + 2
		local bh = math.max(0.23, tapPx / h)
		local mid = 1 - bh - 0.04
		UITheme.icon(f, art.Icon, { Name = "Icon", Size = UDim2.fromScale(0.9, 0.7 * mid), Position = UDim2.fromScale(0.5, mid * 0.4), ZIndex = z })
		local title = Kit.text(f, { Name = "Title", Text = art.Title, Rect = { 0.5, mid * 0.86, 0.94, mid * 0.27 }, ZIndex = z + 4, Stroke = 0.13 })
		priceRow(f, { Kind = "Product", Def = def, Desc = title, Base = art.Title }, 0.04, 0.96, 0.96 - bh / 2, bh, z, w)
	end
	row("Foot", 0.04 * H)

	------------------------------------------------------------------------------------------------ state
	local function refresh()
		banner()
		local restricted = Kit.Attr("RandomItemsRestricted") ~= false
		local dust = Kit.Num("Stardust", 0)
		local levels = Kit.Profile().Levels
		for _, u in ladders do
			local now, level, cost, nextValue = ShopConfig.LadderValue(u.Key, levels)
			u.Now.Text = ShopConfig.LadderText(u.Key, now)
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

	------------------------------------------------------------------------------------------------ jump tabs
	local panel = body.Parent
	local pW, pH = d.PW or d.W / 0.94, d.PH or d.W / 0.94 / 1.55 -- the window in px (ScreenManager: body = 94 % of its width)
	local size = math.max(tapPx, 0.15 * pH)
	local tabs = {}
	local function jump(key, instant)
		local y = scroll.CanvasPosition.Y + heads[key].AbsolutePosition.Y - scroll.AbsolutePosition.Y
		y = math.clamp(y, 0, math.max(0, scroll.AbsoluteCanvasSize.Y - scroll.AbsoluteWindowSize.Y))
		if instant or UITheme.Motion.reduced then
			scroll.CanvasPosition = Vector2.new(0, y)
		else
			TweenService:Create(scroll, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { CanvasPosition = Vector2.new(0, y) }):Play()
		end
	end
	for i, s in SECTIONS do
		local holder = UITheme.frame(if d.Phone then body else panel, { Name = "Jump_" .. s.Key, Transparency = 1, ZIndex = panel.ZIndex + 8 })
		if d.Phone then
			Kit.place(holder, 1 - tabCol / 2, (i - 0.5) / #SECTIONS - 0.04, size / d.W, size / d.H)
		else
			Kit.place(holder, 1 + size * 0.62 / pW, 0.24 + (i - 1) * size * 1.22 / pH, size / pW, size / pH)
		end
		local b = UITheme.candyButton(holder, { Name = "Jump", Text = s.Text, Size = UDim2.fromScale(1, 1), ZIndex = holder.ZIndex + 1, Bare = true, OnActivated = function()
			jump(s.Key)
		end })
		UITheme.icon(b, s.Icon, { Name = "Icon", Size = UDim2.fromScale(0.86, 0.86), Position = UDim2.fromScale(0.5, 0.4), ZIndex = b.ZIndex + 1 })
		local l = b:FindFirstChild("Label")
		-- 1.7 wide: at 1.12 "FEATURED" and "UPGRADES" were cut on phones (12 px floor); the tabs have open space round them
		l.Size, l.Position, l.ZIndex = UDim2.fromScale(1.7, 0.32), UDim2.fromScale(0.5, 0.86), b.ZIndex + 6
		tabs[s.Key] = l
	end
	local function spy() -- the section at the top of the window is the yellow tab
		local at = SECTIONS[1].Key
		local atEnd = scroll.CanvasPosition.Y >= scroll.AbsoluteCanvasSize.Y - scroll.AbsoluteWindowSize.Y - 4 and scroll.CanvasPosition.Y > 4
		for _, s in SECTIONS do
			if atEnd or heads[s.Key].AbsolutePosition.Y <= scroll.AbsolutePosition.Y + scroll.AbsoluteWindowSize.Y * 0.35 then
				at = s.Key
			end
		end
		for key, l in tabs do
			l.TextColor3 = if key == at then C.Gold else C.White
		end
	end
	bag.add(scroll:GetPropertyChangedSignal("CanvasPosition"):Connect(spy))
	tabs.Featured.TextColor3 = C.Gold

	Kit.watch(bag, { "Levels", "MaxPedestals" }, { "Stardust", "VIP", "RandomItemsRestricted", "WingTier" }, refresh)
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
