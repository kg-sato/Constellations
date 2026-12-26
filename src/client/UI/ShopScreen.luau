--!nocheck
-- ShopScreen. Day 22 rebuild on the owner's north star (docs/NORTH_STAR.md): the UI is Tap Simulator REBORN's, layout
-- AND look, in our own art (wings, flight, mythology; nothing copied). Measured on References/H_Lobby_UI_Lock TSR-02 /
-- TSR-03. A full-screen window (Window.Layout = "Full": the cards sit on the blurred world; Look = "TSR": ScreenManager's
-- gradient title and turned X), the section tabs in the top bar, one long list:
--   RELEASE      2026-12-23: the limited Release Bundle as the big card on top (TSR-02's LIMITED card): its pet, alive, what
--                else it holds and how many of the 1,000 are left (ReplicatedStorage attribute Left_ReleaseBundle)
--   FEATURED     a hero over the left two thirds (turns every 5 s; arrows, dots, a drag swipes) and two promo cards
--                stacked in the right third
--   BOOSTS       the one-time Developer Products as tall cards: cash packs, 2x Training, 2x Luck, 2x Money, a Save
--                All 3 token, a Party Boost, a Sky Event
--   GAMEPASSES   the 2x Bundle as a card two wide (TSR-03's Hatch Bundle), then the passes as bigger tall cards under a
--                collection bar, each a winged emblem
-- The card (face): Kit.slab, the shared TSR tile, with its edge in a deep tone of the card's own colour (TSR-02
-- measured: the fill at 55 %), never black. Behind the content, clipped to the rounded face: on the passes and bundles a
-- drifting feather pattern, a turning sunburst and loose feathers, their pictures in a halo ring, the passes' with beating
-- feather wings. Cash, boosts, Save All and events (2026-12-26, owner: "like Tap Simulator REBORN") have only rows of their own
-- sign (Sign), drifting along the diagonal, and their picture straight on it.
-- Day 22 fixes (owner): "black borders on each edge" of the hero = the black outer stroke of every page, cut unevenly
-- by the carousel's square ClipsDescendants. The carousel no longer clips (pages swap with a pop instead of sliding
-- through a clip) and no edge is black. "Why bubbles?" = the round cloud puffs: gone with the orbit rings and the
-- constellation (the theme is wings, flying and mythology). "The pets being shown arent the high quality ones": they
-- were the game's own models, but a turning preview in a small dark cell, often seen from behind: now whole, big,
-- from the front (petShow). The Upgrades section is gone (owner: "Why is that even in there???").
-- No fake discounts: there are no struck-out prices, and a tilted tag only says what is true.
-- Open("Shop", { Section = "Boosts" | "Passes" }) starts at that section.
-- Robux prices are fetched live once per session (ShopConfig PriceRobux until then, also while Id == 0: the server
-- answers such a tap with "Coming soon"). A card's tap -> HubAction PromptPurchase { Kind = "Pass" | "Product", Key }
-- (the server prompts and grants); owned pass -> "OWNED"; a boost a pass already gives -> "ALWAYS ON"; paid random items
-- (RandomLuck) -> "UNAVAILABLE" while the RandomItemsRestricted attribute is not false (fail-closed like the server).
-- 2026-12-23: an item whose On is false in ShopConfig has no card. Who may buy a bundle: ShopConfig.BundleBar, the server's rule.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local Figures = require(script.Parent:WaitForChild("Figures"))

local ShopScreen = {}
ShopScreen.Window = { Layout = "Full", Look = "TSR" } -- ScreenManager's TSR bar: the gradient title, the turned X

local C = UITheme.Colors
local hex = Color3.fromHex
local ROBUX = utf8.char(0xE002)
local AUTO_TURN = 5 -- seconds between the hero's pages
local SHOW_X = 0.72 -- the middle of the hero's showcase, as a share of the page's width
local BUY = if UITheme.Gradients.LimeTSR then "LimeTSR" else "Lime" -- a price button's colour (TSR-02 / TSR-03 measured)

-- face colours (top to bottom), icon, the sign in rows behind it (tools/art/figure_bits.py; the passes' cards wear wings) or a
-- bundle's figure (Figures), the stat pill, title, what it does
local ART = {
	-- passes
	MultiPet = { Face = { hex("#FF74DA"), hex("#7A2BFF") }, Icon = "icon_pets", Sign = "pat_paw", Mark = "ALL 3 PETS", Title = "Save All 3", Line = "Rescue all 3 pets on every landing!" },
	VIP = { Face = { hex("#FFE55C"), hex("#FF8F1F") }, Icon = "icon_crown", Mark = "+50% LUCK", Title = "VIP", Line = "+50% luck and +1 pen space, forever!" },
	DoubleStardust = { Face = { hex("#A4FF6E"), hex("#10AE5A") }, Icon = "icon_cash", Sign = "pat_money", Mark = "x2 MONEY", Title = "2x Money", Line = "Double all the money you earn!" },
	DoubleWingPower = { Face = { hex("#8AE8FF"), hex("#2C68F5") }, Icon = "icon_wingpower", Mark = "x2 POWER", Title = "2x Wing Power", Line = "Double Wing Power from flying and training!" },
	AutoLaunch = { Face = { hex("#7EF7E4"), hex("#0E8FB0") }, Icon = "icon_wings", Sign = "pat_wing", Mark = "AUTO FLY", Title = "Auto Launch", Line = "Flies for you, picks the rarest pet and goes again!" },
	LuckyWings = { Face = { hex("#F4FF7A"), hex("#5FBF1C") }, Icon = "icon_luck", Mark = "+100% LUCK", Title = "Lucky Wings", Line = "+100% luck on every flight, forever!" },
	SkyMagnet = { Face = { hex("#C3A8FF"), hex("#5B36E6") }, Icon = "icon_magnet", Mark = "WIDER CATCH", Title = "Sky Magnet", Line = "Catch rings and pickups from farther away!" },
	DoubleBundle = { Face = { hex("#86F28C"), hex("#1C74EE") }, Icon = "icon_star", Mark = "", Title = "2x Bundle", Line = "" },
	-- one-time boosts (the cash packs' pill is their amount, see mark)
	CashPack = { Face = { hex("#B6FF7C"), hex("#19B85E") }, Icon = "icon_cash_stack", Sign = "pat_cash", Mark = "", Title = "Cash Pack", Line = "Money in your pocket, right now!" },
	CashPackBig = { Face = { hex("#FFEA6E"), hex("#FF9F1C") }, Icon = "icon_cash_bag", Sign = "pat_sack", Mark = "", Title = "Big Cash Pack", Line = "Five Cash Packs in one!" },
	CashPackHuge = { Face = { hex("#FF9FE6"), hex("#9A2BEA") }, Icon = "icon_cash_hoard", Sign = "pat_hoard", Mark = "", Title = "Giant Cash Pack", Line = "Fifteen Cash Packs in one!" },
	TrainBoost15 = { Face = { hex("#FFB85C"), hex("#FF4763") }, Icon = "icon_wingpower", Sign = "pat_wing", Mark = "15 MIN", Title = "2x Training", Line = "Double Wing Power from training!" },
	LuckPotion15 = { Face = { hex("#9CFF62"), hex("#0FA862") }, Icon = "icon_potion", Sign = "pat_luck", Mark = "15 MIN", Title = "2x Luck", Line = "+100% luck!" },
	MoneyBoost15 = { Face = { hex("#E4FF5C"), hex("#3FBE3A") }, Icon = "icon_cash", Sign = "pat_money", Mark = "15 MIN", Title = "2x Money", Line = "Twice the money!" },
	SaveAllThree = { Face = { hex("#FFB648"), hex("#FF4F8B") }, Icon = "icon_pets", Sign = "pat_paw", Mark = "NEXT LANDING", Title = "Save All 3", Line = "Your next landing saves all 3 pets." },
	ServerSkyEvent = { Face = { hex("#C894FF"), hex("#4B33E8") }, Icon = "icon_star", Sign = "pat_sky", Mark = "15 MIN", Title = "Sky Event", Line = "Event pets and luck for the whole server!" },
	PartyBoost = { Face = { hex("#7DF0FF"), hex("#1A8CF0") }, Icon = "icon_bolt", Sign = "pat_party", Mark = "15 MIN", Title = "Party Boost", Line = "2x Money and 2x Training for the whole server!" },
	StarterBundle = { Face = { hex("#FF6F8E"), hex("#FF8A1F") }, Icon = "icon_gift", Figure = "Balloons", Mark = "", Title = "Starter Bundle", Line = "Everything to fly far on day one!" },
	ExplorerBundle = { Face = { hex("#6BEBCB"), hex("#1470D8") }, Icon = "icon_gift", Figure = "Paper", Mark = "", Title = "Explorer Bundle", Line = "New wings, a bag of money and an hour of 2x Training!" },
	ReleaseBundle = { Face = { hex("#79D3FF"), hex("#4637EC") }, Icon = "icon_gift", Mark = "", Title = "Release Bundle", Line = "One of only 1,000 Angel Capybaras!" },
}
local SECTIONS = {
	{ Key = "Featured", Text = "Featured", Icon = "icon_star", NoHead = true },
	{ Key = "Boosts", Text = "Boosts", Icon = "icon_potion" },
	{ Key = "Passes", Text = "Gamepasses", Tab = "Passes", Icon = "icon_crown", Line = "Pay once, keep forever" },
}
local BOOSTS = { "CashPack", "CashPackBig", "CashPackHuge", "TrainBoost15", "LuckPotion15", "MoneyBoost15", "SaveAllThree", "PartyBoost", "ServerSkyEvent" }
local PASSES = { "DoubleBundle", "MultiPet", "LuckyWings", "VIP", "DoubleStardust", "DoubleWingPower", "SkyMagnet", "AutoLaunch" }
local WIDE = { DoubleBundle = 2 } -- cards that are more than one column wide
-- the hero's pages, in order (a bundle only while it can be bought; a pass once owned drops out)
local HEROES = { "StarterBundle", "ExplorerBundle", "MultiPet", "VIP", "ServerSkyEvent" }
local HERO_FLAG = { StarterBundle = "STARTER DEAL", ExplorerBundle = "ONE PER PLAYER" }
-- the promo cards beside the hero: the first two of these that are not owned
local PROMO = { "CashPackHuge", "TrainBoost15", "DoubleStardust", "AutoLaunch" }
-- a boost whose pill counts down while it runs: the profile key of its end time
local TIMED = { LuckPotion15 = "PotionLuckExpiresUnix", TrainBoost15 = "TrainBoostExpiresUnix", MoneyBoost15 = "MoneyBoostExpiresUnix" }
-- a boost a pass already gives (the server refuses the sale too)
local COVERED = { MoneyBoost15 = ShopConfig.MoneyBoost.Pass, SaveAllThree = "MultiPet" }
local GOLD_TEXT = { hex("#FFF6A0"), hex("#FFB41F") }
local LIVE_TEXT = { hex("#E6FFB0"), hex("#6CF03C") }
local FLAG = { Hot = { hex("#FF74B4"), hex("#E8186E") }, Sky = { hex("#6AD8FF"), hex("#1E78F5") }, Gold = { hex("#FFE45C"), hex("#FF9A1F") } }

local priceCache = {} -- "Pass:<id>" / "Product:<id>" -> live Robux price, kept for the session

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

-- the passes the server knows of (MonetizationServer: bought, or inside the 2x Bundle; it asks Roblox on join and hears every purchase)
local function owned(key)
	return string.find("," .. (Kit.Attr("PassesOwned") or "") .. ",", "," .. key .. ",", 1, true) ~= nil
end

-- why the player cannot buy this bundle now, nil if they can (or if it is no bundle); the server asks again with its own facts
local function barOf(key)
	return ShopConfig.Bundles[key]
		and ShopConfig.BundleBar(key, {
			Bundles = Kit.Profile().Bundles or {}, WingTier = Kit.Num("WingTier", 1), Returning = Kit.Attr("Returning") == true,
			OwnsPass = owned, Left = ReplicatedStorage:GetAttribute("Left_" .. key),
		})
end

-- an item that is on sale at all (ShopConfig On), and whether it is a pass or a product
local function defOf(key)
	for _, def in ShopConfig.Passes do
		if def.Key == key and def.On then
			return def, "Pass"
		end
	end
	for _, def in ShopConfig.Products do
		if def.Key == key and def.On then
			return def, "Product"
		end
	end
	return nil, nil
end

-- what a card's price is, live or the config's
local function priceOf(key)
	local def, kind = defOf(key)
	return def and (priceCache[kind .. ":" .. def.Id] or def.PriceRobux)
end

local function reduced()
	return UITheme.Motion and UITheme.Motion.reduced
end

local function twoTone(label, pair)
	local g = label:FindFirstChildOfClass("UIGradient") or Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new(pair[1], pair[2])
	g.Parent = label
	return g
end

------------------------------------------------------------------------------------------------------------ the look
-- the card's moving face (its feather pattern, turning sunburst and loose feathers) is the kit's since Settings wears it too
local deep, ownEdge, image, face = Kit.deep, Kit.ownEdge, Kit.artImage, Kit.face

-- a square holder, `size` of the parent's height, at (x, y); k = the parent's height / width in px
local function square(parent, name, x, y, size, k, z)
	return Kit.box(parent, name, { x, y, size * k, size }, z)
end

-- A pair of wings behind a picture (the game is wings): white feathers fanned from two shoulder points, beating slowly.
-- m = a square holder; len = one wing's length, gap = from the middle to a shoulder, both in shares of m.
local WING = { { 70, 0.78 }, { 48, 1 }, { 26, 0.96 }, { 6, 0.82 }, { -14, 0.62 } } -- a feather: its angle above the horizon, its length
local FEATHER_UP = 44 -- the feather image points up and to the right at this angle
local function wings(m, len, gap, z)
	local id = UITheme.asset("vfx_feather")
	if not id then
		return
	end
	for _, side in { -1, 1 } do
		local w = Kit.box(m, if side < 0 then "WingL" else "WingR", { 0.5 + side * gap, 0.5, len * 2, len * 2 }, z)
		w.Rotation = side * 5
		for i, ft in WING do
			local a = math.rad(ft[1])
			local im = image(w, "Feather" .. i, id, z)
			im.ImageTransparency = 0.06
			if side < 0 then -- the mirrored wing: the image flipped left to right
				im.ImageRectOffset, im.ImageRectSize = Vector2.new(256, 0), Vector2.new(-256, 256)
			end
			im.Size = UDim2.fromScale(ft[2] * 0.59, ft[2] * 0.59)
			im.Position = UDim2.fromScale(0.5 + side * math.cos(a) * ft[2] * 0.25, 0.5 - math.sin(a) * ft[2] * 0.25)
			im.Rotation = side * (FEATHER_UP - ft[1])
		end
		Kit.loop(w, 1.15, { Rotation = side * -9 })
	end
end

-- The plate under a picture: a halo ring that breathes round a disc in a deep tone of the card (TSR's ringed badge).
-- Day 25 v4 (owner, 2026-12-19: "I really liked the background halo / feather glow effect in the shop ... put more
-- effort into those and implement them elsewhere too"): the halo is the kit's now (Kit.halo, the same effect behind
-- the high-rarity pets on the Pets and Index screens): the white ring breathing at 1.3 to 1.4 of the badge as before,
-- over a soft bloom, with a ring rippling out and feathers drifting off it; no rays (the card turns its own)
local PLATE_HALO = { Power = 2, Color = C.White, Accent = C.White, NoRays = true, Bloom = 0.32 }
local function plate(m, tone, z)
	Kit.halo(m, PLATE_HALO, { Size = 1.82, ZIndex = z })
	local disc = UITheme.frame(m, { Name = "Disc", Color = deep(tone), Transparency = 0.64, Size = UDim2.fromScale(0.94, 0.94), ZIndex = z })
	UITheme.corner(disc, 0.5)
	return disc
end

-- a card's emblem in its square holder: wings (winged), plate, the icon bobbing; bare = only the icon, larger, over its own
-- soft shadow (the cards with a sign)
local function badge(m, art, winged, bare)
	if winged then
		wings(m, 0.86, 0.3, 1)
	end
	if bare then
		UITheme.glow(m, UDim2.fromScale(0.5, 0.58), UDim2.fromScale(1.7, 1.7), deep(art.Face[2]), 0.6, 2)
	else
		plate(m, art.Face[2], 2)
	end
	local icon = UITheme.icon(m, art.Icon, { Name = "Icon", Size = if bare then UDim2.fromScale(1.08, 1.08) else UDim2.fromScale(0.8, 0.8), ZIndex = 3 })
	Kit.loop(icon, 1.2, { Position = UDim2.fromScale(0.5, 0.45) })
	return icon
end

-- An advertised pet: the game's own sculpted model (PetVisualController.BuildPetModel through Kit.petPicture), whole and
-- from the front. The camera swings a little to each side, so the pet turns its head to you and never its back (the
-- turning preview the hero had before showed a Star Hamster's jetpack half the time).
local function petShow(vf, speciesId, mut)
	if not Kit.petPicture(vf, speciesId, "Normal", mut or "None", false, 0.98) then
		return
	end
	local cam, model = vf.CurrentCamera, vf:FindFirstChildWhichIsA("Model")
	if not (cam and model) or reduced() then
		return
	end
	local box = model:GetBoundingBox()
	local base = cam.CFrame
	local function at(deg)
		return CFrame.new(box.Position) * CFrame.Angles(0, math.rad(deg), 0) * CFrame.new(-box.Position) * base
	end
	cam.CFrame = at(-22)
	Kit.loop(cam, 2.8, { CFrame = at(14) })
end

-- a stat pill: TSR's dark see-through pill with gold text. Returns the pill and its label.
local function tag(parent, rect, z, text, pair)
	local p = UITheme.frame(parent, { Name = "Tag", Color = C.Black, Transparency = 0.6, ZIndex = z })
	Kit.place(p, rect[1], rect[2], rect[3], rect[4])
	UITheme.corner(p, 0.5)
	local l = Kit.text(p, { Name = "Text", Text = text or "", Rect = { 0.5, 0.5, 0.88, 0.8 }, ZIndex = z + 1, Stroke = 0.12 })
	twoTone(l, pair or GOLD_TEXT)
	return p, l
end

-- TSR's tilted tag that hangs over a card's corner ("SALE!", "BEST VALUE"); ours only says true things. right = over
-- the top right corner. wpx, hpx = the card in px.
local function flag(card, text, pair, z, wpx, hpx, right)
	local per = #text * 0.62 + 1.4 -- its width in heights
	local h = math.min(math.clamp(hpx * 0.12, 15, 36), wpx * 0.72 / per)
	local w = per * h
	local p = UITheme.frame(card, { Name = "Flag", ZIndex = z })
	Kit.place(p, if right then 1 - w / 2 / wpx - 0.012 else w / 2 / wpx + 0.012, 0.012, w / wpx, h / hpx)
	p.Rotation = if right then 4 else -4
	UITheme.gradient(p, pair, 90)
	UITheme.corner(p, 0.42)
	UITheme.edge(p, 0.0026, 1.5, deep(pair[2]))
	Kit.text(p, { Name = "Text", Text = text, Rect = { 0.5, 0.5, 0.86, 0.72 }, ZIndex = z + 1, Stroke = 0.12, Body = true, Caps = true })
	Kit.loop(p, 1.6, { Rotation = p.Rotation * 0.4 })
	return p
end

-- TSR-02's tab bar: one dark track, the lit tab a lime pill, the others plain icon and grey text (Kit.tabs draws every
-- tab as a pill)
local function tabLook(b, on)
	b.BackgroundTransparency = if on then 0 else 1
	for _, ch in b:GetChildren() do
		if ch:IsA("UIStroke") then
			ch.Enabled = on
		elseif ch.Name == "Gloss" then
			ch.Visible = on
		end
	end
	local l = b:FindFirstChild("Label")
	if l then
		l.TextColor3 = if on then C.White else C.Silver
	end
end

-- what a cash pack pays this player now (the server's own rule: ShopConfig.CashPacks through EventsConfig.Gift)
local function cashText(key)
	return "+$" .. UITheme.fmtShort(EventsConfig.Gift(ShopConfig.CashPacks[key], Kit.Num("BestZone", 0), Kit.Num("PenPerSec", 0)))
end

-- What a bundle holds, line by line on a dark see-through panel (TSR-03's Hatch Bundle). items = { { icon, name, amount? } };
-- w, h = the card in px. Returns the amounts' labels.
local function contents(f, rect, items, w, h, z)
	local p = UITheme.frame(f, { Name = "Contents", Color = C.Black, Transparency = 0.72, ZIndex = z })
	Kit.place(p, rect[1], rect[2], rect[3], rect[4])
	UITheme.corner(p, 0.14)
	local k = rect[4] * h / (rect[3] * w) -- the panel's height / width
	local lh = 0.92 / #items
	local side = math.min(lh * 0.86, 0.25 / k) -- an icon, as a share of the panel's height
	local x = 0.04 + side * k
	local tw = 0.96 - x
	local high = lh * (if items[1][3] then 0.28 else 0.56) -- a name's line: one size for all, and the longest one fits on it
	for _, it in items do
		high = math.min(high, tw * rect[3] * w / UITheme.wide(it[2], rect[4] * h))
	end
	local out = {}
	for i, it in items do
		local y = 0.04 + (i - 0.5) * lh
		UITheme.icon(p, it[1], { Name = "Icon" .. i, Size = UDim2.fromScale(side * k, side), Position = UDim2.fromScale(0.02 + side * k / 2, y), ZIndex = z + 1 })
		local name = Kit.text(p, { Name = "Name" .. i, Text = it[2], Rect = { x + tw / 2, if it[3] then y - 0.19 * lh else y, tw, high }, ZIndex = z + 2, Stroke = 0.12 })
		name.TextXAlignment = Enum.TextXAlignment.Left
		if it[3] then
			out[i] = Kit.text(p, { Name = "Amount" .. i, Text = it[3], Rect = { x + tw / 2, y + 0.21 * lh, tw, lh * 0.36 }, ZIndex = z + 2, Stroke = 0.12 })
			out[i].TextXAlignment = Enum.TextXAlignment.Left
			twoTone(out[i], GOLD_TEXT)
		end
	end
	return out
end

-- the whole card is the tap target: it lifts on hover and squashes on press (a spring on a UIScale)
local function tapCard(card, onTap)
	local sc = Instance.new("UIScale")
	sc.Name = "HoverScale"
	sc.Parent = card
	local hit = Instance.new("TextButton")
	hit.Name, hit.Text, hit.AutoButtonColor, hit.BackgroundTransparency = "Hit", "", false, 1
	hit.AnchorPoint, hit.Position, hit.Size = Kit.CENTER, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	hit.ZIndex = card.ZIndex + 40
	hit.Parent = card
	local function to(x, kick)
		if UITheme.spring then
			UITheme.spring.set(sc, x, kick)
		else
			sc.Scale = x
		end
	end
	hit.MouseEnter:Connect(function()
		if UserInputService.MouseEnabled then
			to(1.035)
		end
	end)
	hit.MouseLeave:Connect(function()
		to(1)
	end)
	hit.MouseButton1Down:Connect(function()
		to(0.96, -0.4)
	end)
	hit.MouseButton1Up:Connect(function()
		to(if UserInputService.MouseEnabled then 1.035 else 1)
	end)
	hit.Activated:Connect(onTap)
	return hit
end

-- a card pops in from a little smaller (its hover spring carries it)
local function bounce(card, from, kick)
	local sc = card:FindFirstChild("HoverScale")
	if sc and UITheme.spring and not reduced() then
		sc.Scale = from
		UITheme.spring.set(sc, 1, kick or 2)
	end
end

------------------------------------------------------------------------------------------------------------ build
function ShopScreen.Build(body, args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local tapPx = if d.Touch then 46 else 34
	local W, H = d.W - 8, d.H -- list width and window height in px
	local TILE = math.max(52, 0.105 * H) -- px of the signs' pattern, the same on every card
	local narrow = W < 900 -- a phone: the promos go under the hero and rows hold fewer cards
	local scroll = Kit.scroll(body, { Name = "List", Rect = { 0.5, 0.5, 1, 1 } })
	Kit.list(scroll)
	local heads = {} -- section key -> heading row
	local entries = {} -- { Kind, Def, Card, Button, Desc, Base, Narrow, Check, Mark, MarkKey, Best, Save, Stock }
	local reveal = {} -- section key -> { cards } that pop in the first time their section comes into view
	local shown = {} -- section key -> when they began to
	local rest = {} -- what is built after the opening, one a frame
	local order, promptLock = 0, 0

	local function row(name, px)
		order += 1
		return Kit.row(scroll, name, W / px, order)
	end

	local function buy(e)
		if e.Button and e.Button:GetAttribute("Disabled") == true then
			return
		end
		if os.clock() >= promptLock then
			promptLock = os.clock() + 1.5
			Kit.Sfx("UIClick")
			-- a puff of feathers from the card (Kit.feathers needs a layer that does not clip: the window body)
			if e.Card and Kit.feathers then
				local c, o, s = e.Card.AbsolutePosition + e.Card.AbsoluteSize / 2, body.AbsolutePosition, body.AbsoluteSize
				Kit.feathers(body, UDim2.fromScale((c.X - o.X) / s.X, (c.Y - o.Y) / s.Y), C.White, 8)
			end
			Kit.HubAction("PromptPurchase", { Kind = e.Kind, Key = e.Def.Key })
		end
	end

	-- the price button of a card (shows the state; the card is the tap target) with a shine that passes now and then
	local function priceButton(f, e, rect, z)
		e.Card = f
		e.Button = Kit.button(f, { Name = "Buy", Text = "", Kind = BUY, TSR = true, Corner = 0.3, Rect = rect, ZIndex = z })
		e.Button.Active = false
		e.Button.Selectable = false -- a gamepad selects the card (its Hit), not the price inside it
		UITheme.shine(e.Button, { Alpha = 0.4, Every = 3.2 + (#entries % 3) * 0.7 })
		table.insert(entries, e)
	end

	-- TSR-03: a section opens with its icon, its name big and a line of what it is; the right end carries `right`
	local function heading(s, right)
		if s.NoHead then -- the hero needs no title: only room for the tags that hang over its top edge
			-- Day 25: and for the hero pet's head, which breaks the card's top edge (TSR-02); the list would cut it
			heads[s.Key] = row("Head_" .. s.Key, math.max(0.06 * H, 12))
			return
		end
		local px = math.max(0.085 * H, 34)
		local r = row("Head_" .. s.Key, px)
		heads[s.Key] = r
		local ar = W / px
		UITheme.icon(r, s.Icon, { Name = "Icon", Size = UDim2.fromScale(0.86 / ar, 0.86), Position = UDim2.fromScale(0.5 / ar + 0.004, 0.5), ZIndex = r.ZIndex + 1 })
		local tw = math.min(0.3, (#s.Text * 0.52 * px * 0.7 + px * 0.2) / W)
		local title = Kit.text(r, { Name = "Title", Text = s.Text, Rect = { 1.05 / ar + tw / 2, 0.5, tw, 0.72 }, ZIndex = r.ZIndex + 1, Stroke = 0.12 })
		title.TextXAlignment = Enum.TextXAlignment.Left
		local line = Kit.text(r, { Name = "Line", Text = s.Line or "", Rect = { 1.05 / ar + tw + 0.012 + 0.2, 0.55, 0.4, 0.36 }, ZIndex = r.ZIndex + 1, Stroke = 0.1 })
		line.TextXAlignment = Enum.TextXAlignment.Left
		line.TextTransparency = 0.1
		if right then
			right(r, ar)
		end
	end

	------------------------------------------------------------------------------------------------ featured
	heading(SECTIONS[1])
	local heroPx = if narrow then math.max(0.62 * H, tapPx * 3.4) else 0.46 * H

	-- 2026-12-23 (owner: "make a exclusive bundle on release that only has a limited amount of a certain pet"): the big card on
	-- top. The pet lives (Kit.petPreview) on a bank of the block clouds, its head through the card's top edge.
	local RELEASE = "ReleaseBundle"
	local inside = ShopConfig.Bundles[RELEASE]
	if defOf(RELEASE) and PetsConfig.Get(inside.Pet) then
		local art, def = ART[RELEASE], PetsConfig.Get(inside.Pet)
		local r = row("Release", heroPx)
		local w, h = 0.97 * W, 0.94 * heroPx
		local k = h / w
		local px = if narrow then 0.575 else 0.56 -- the middle of the pet, as a share of the card's width (a phone's longer stock bar needs the room)
		local f, layer = face(r, { 0.5, 0.5, 0.97, 0.94 }, art.Face, w, h, { px, 0.45, 2.1 }, { { 0.42, 0.2, 0.16, 20 }, { 0.7, 0.78, 0.13, 250 }, { 0.985, 0.16, 0.12, 140 } })
		f.Name = "Page_" .. RELEASE
		UITheme.shine(f, { Alpha = 0.14, Time = 1.1, Every = 5.5 })
		local z = f.ZIndex + 2
		for i, c in { { "ui_cloud_bank", px, 0.93, 2.5, 0.62, 0 }, { "ui_cloud_b", px - 1.45 * k, 1.0, 1.3, 0.55, 0.12 }, { "ui_cloud_a", px + 1.5 * k, 1.02, 1.3, 0.55, 0.12 } } do
			local im = image(layer, "Cloud" .. i, UITheme.asset(c[1]) or "", layer.ZIndex + (if i == 1 then 2 else 1))
			im.Position, im.Size, im.ImageTransparency = UDim2.fromScale(c[2], c[3]), UDim2.fromScale(c[4] * k, c[5]), c[6]
			im.ScaleType = Enum.ScaleType.Fit
			Kit.loop(im, 2.6 + i * 0.5, { Position = UDim2.fromScale(c[2] + 0.03 * k * (if i == 2 then -1 else 1), c[3] - 0.02) })
		end
		local m = square(f, "Pet", px, 0.42, 1, k, z)
		Kit.halo(m, Kit.HALO[def.Rarity], { Position = UDim2.fromScale(0.5, 0.42), Size = 1.35, ZIndex = 2 })
		tag(f, { px, 0.9, (if narrow then 1 else 1.15) * k, 0.15 }, z + 6, string.upper(def.Name))
		task.spawn(function() -- a frame later: the model is the heaviest part of the opening
			task.wait()
			if api.IsCurrent() then
				local vf = Kit.viewport(m, "View", { 0.5, 0.42, 1.9, 1.2 }, 3) -- wide: its wings are spread
				bag.add(Kit.petPreview(vf, inside.Pet, "Normal", "None"))
				Kit.popOut(vf, { Grow = 0.022 })
			end
		end)
		flag(f, "LIMITED", FLAG.Hot, z + 6, w, h)
		local title = Kit.text(f, { Name = "Title", Text = art.Title, Rect = { 0.2, 0.3, 0.35, 0.27 }, ZIndex = z + 2, Stroke = 0.15 })
		title:SetAttribute("SculptGlow", true)
		title.TextXAlignment = Enum.TextXAlignment.Left
		local desc = Kit.text(f, { Name = "Desc", Text = art.Line, Rect = { 0.195, 0.51, 0.34, 0.13 }, ZIndex = z + 2, Stroke = 0.12 })
		desc.TextXAlignment = Enum.TextXAlignment.Left
		local amounts = contents(f, { 0.86, 0.5, 0.24, 0.78 }, { { "icon_cash_bag", "Big Cash Pack", "" }, { "icon_wingpower", "2x Training", string.format("%d hours", inside.TrainSeconds / 3600) } }, w, h, z)
		local bh = math.max(0.22, tapPx / h)
		local sw = if narrow then 0.24 else 0.19 -- a phone's words need the longer bar
		local bar = UITheme.progressBar(f, { Name = "Stock", Kind = "Gold", TrackColor = deep(art.Face[2]), Size = UDim2.fromScale(sw, 0.15), Position = UDim2.fromScale(0.205 + sw / 2, 0.93 - bh / 2), ZIndex = z + 2 })
		bar.Frame:FindFirstChildOfClass("UIStroke").Color = deep(art.Face[2]) -- as every edge on a card, never black
		local left = Kit.text(bar.Frame, { Name = "Left", Text = "", Rect = { 0.5, 0.5, 0.92, 0.84 }, ZIndex = z + 6, Stroke = 0.13 })
		local e = { Kind = "Product", Def = defOf(RELEASE), Desc = desc, Base = art.Line, Mark = amounts[1], MarkKey = inside.Cash, Stock = { Bar = bar, Text = left } }
		priceButton(f, e, { 0.11, 0.93 - bh / 2, 0.17, bh }, z + 2)
		tapCard(f, function()
			buy(e)
		end)
		row("ReleaseFoot", 0.05 * H) -- room for the hero pet's head under it
	end
	local heroRow = row("Featured", heroPx)
	local HERO_W = if narrow then 0.97 else 0.645
	local SIDE_W = 1 - HERO_W - 0.045
	-- no ClipsDescendants here: a square clip cut every page's edge unevenly (the owner's "black borders on each edge")
	local holder = Kit.box(heroRow, "Carousel", { 0.015 + HERO_W / 2, 0.5, HERO_W, 0.94 }, heroRow.ZIndex + 1)
	local hw, hh = HERO_W * W, 0.94 * heroPx -- a page in px
	local hk = hh / hw
	local pages, dots, page = {}, {}, 1
	local show, refresh -- (page index, direction), (from which entry): set below
	local downX, swipedAt = nil, 0

	-- a medal: one thing the offer holds, in a halo ring. it = { Pet | Wing | Icon, Text }; lean = its caption's step to
	-- the side (a side medal's caption leans away from the big one in front of it)
	local function medal(f, cx, cy, size, z, it, tone, lean, hero)
		local m = square(f, "Medal", cx, cy, size, hk, z)
		if it.Pet then
			-- Day 25 (owner, 2026-12-19: "see how theyre shop pets pop out and become 3D to add emphasis", TSR-02): a pet
			-- stands on the card itself with no ring behind it, bigger than its medal, in an ink outline with a soft
			-- shadow (Kit.popOut); the hero in front is bigger still, its feet on its caption and its head through the
			-- card's top edge
			-- Day 25 v4: a Legendary-and-up pet stands in its rarity's halo (Kit.halo; the card turns its own rays)
			local hs = not it.Bare and PetsConfig.Get(it.Pet) and Kit.HALO[PetsConfig.Get(it.Pet).Rarity]
			if hs then
				local st = table.clone(hs)
				st.NoRays = true
				Kit.halo(m, st, { Position = UDim2.fromScale(0.5, if hero then 0.36 else 0.4), Size = if hero then 1.9 else 1.4, ZIndex = 2 })
			end
			local vf = Kit.viewport(m, "Pet", if hero then { 0.5, 0.32, 2, 2 } else { 0.5, 0.38, 1.4, 1.4 }, 3)
			petShow(vf, it.Pet, it.Mut)
			Kit.popOut(vf, { Grow = 0.024 })
		elseif it.Wing then
			-- 2026-12-22, evening (owner, of the circle round the wings: "it doesnt look good so scrap that part"): no plate and
			-- no rings; their light and the feathers that drift off them stay
			Kit.halo(m, { Power = 2, Color = C.White, Accent = C.White, NoRays = true, NoRings = true, Bloom = 0.32 }, { Size = 1.82, ZIndex = 1 })
			-- the wings beat past their resting box: a wider fit keeps the tips inside the picture
			bag.add(Kit.wingPicture(Kit.viewport(m, "Wing", { 0.5, 0.48, 1.3, 1 }, 2), it.Wing, 1.3 * 0.7))
		else
			plate(m, tone, 1)
			UITheme.icon(m, it.Icon, { Name = "Icon", Size = UDim2.fromScale(0.8, 0.8), ZIndex = 2 })
		end
		local def = it.Pet and PetsConfig.Get(it.Pet)
		local col = if def then Kit.rarityColor(def.Rarity) else nil
		tag(m, { 0.5 + (lean or 0), 0.98, if lean then 0.96 else 1.06, 0.2 }, 4, it.Text or (if def then string.upper(def.Rarity) else ""), if col then { UITheme.shade(col, 0.55), UITheme.shade(col, 0.15) } else nil)
		Kit.loop(m, 1.4 + size, { Position = UDim2.fromScale(cx, cy - 0.025) }, size)
		return m
	end
	-- three medals, the middle one big and in front (TSR-02's overlapping badges); wide = the others stand under its spread wings
	local function trio(f, items, z, tone, wide)
		local dx, y, side = 0.52 * hk, 0.37, 0.48
		if wide then
			dx, y, side = 0.54 * hk, 0.6, 0.42
		end
		medal(f, SHOW_X - dx, y, side, z, items[1], tone, -0.08)
		medal(f, SHOW_X + dx, y, side, z, items[3], tone, 0.08)
		medal(f, SHOW_X, if narrow then 0.45 else 0.42, if wide then 0.62 else 0.68, z + 1, items[2], tone, nil, true) -- the phone's list cut the ears
	end
	-- one big emblem, winged unless signs stand behind it, over two stat pills
	local function winged(f, art, pills, z)
		local m = square(f, "Emblem", SHOW_X, 0.37, 0.6, hk, z)
		badge(m, art, not art.Sign, art.Sign)
		for i, text in pills do
			tag(f, { SHOW_X + (i - 1.5) * 0.25, 0.77, 0.23, 0.12 }, z + 1, text)
		end
	end

	local function heroPage(key, i)
		local art = ART[key]
		local def, kind = defOf(key)
		local f, layer = face(holder, { 0.5, 0.5, 1, 1 }, art.Face, hw, hh, if art.Sign then nil else { SHOW_X, 0.4, 1.9 }, if art.Figure or art.Sign then nil else { { 0.5, 0.16, 0.2, 20 }, { 0.44, 0.8, 0.15, 250 }, { 0.975, 0.2, 0.13, 140 } }, nil, if art.Sign then TILE else nil, art.Sign)
		if art.Figure then
			Figures.Mount(layer, art.Figure, { W = hw, H = hh, X = SHOW_X, Y = 0.5, Size = 0.5, Left = 0.45, Tone = art.Face[2] })
		end
		f.Name = "Page_" .. key
		f.Visible = i == 1
		UITheme.shine(f, { Alpha = 0.14, Time = 1.1, Every = 5.5 }) -- a light band crosses the hero now and then, as over glass
		local z = f.ZIndex + 2
		local b = ShopConfig.Bundles[key]
		local wing = Kit.Num("WingTier", 1) + 1 -- a bundle's wings: the next pair
		local wingText = "TIER " .. wing .. (if narrow then "" else " WINGS")
		if key == "StarterBundle" then
			trio(f, { { Wing = wing, Text = wingText }, { Pet = b.Pet, Text = string.upper(PetsConfig.Get(b.Pet).Rarity) .. " PET" }, { Icon = ART[b.Cash].Icon, Text = cashText(b.Cash) } }, z, art.Face[2], true)
		elseif key == "ExplorerBundle" then
			trio(f, { { Icon = ART[b.Cash].Icon, Text = cashText(b.Cash) }, { Wing = wing, Text = wingText }, { Icon = "icon_wingpower", Text = "2x, 1 HOUR" } }, z, art.Face[2])
		elseif key == "MultiPet" then
			-- three pets one landing in Thunder Spire can offer together
			trio(f, { { Pet = "ThunderOwl" }, { Pet = "StormDragon", Bare = true }, { Pet = "LightningGriffin", Bare = true } }, z, art.Face[2])
		elseif key == "VIP" then
			winged(f, art, { art.Mark, "+1 PEN SPACE" }, z)
		else
			winged(f, art, { "15 MINUTES", "WHOLE SERVER" }, z)
		end
		if kind == "Pass" or HERO_FLAG[key] then
			flag(f, HERO_FLAG[key] or "FOREVER", if kind == "Pass" then FLAG.Sky else FLAG.Hot, z + 6, hw, hh)
		end
		local title = Kit.text(f, { Name = "Title", Text = art.Title, Rect = { 0.245, 0.32, 0.43, 0.26 }, ZIndex = z + 2, Stroke = 0.15 })
		title:SetAttribute("SculptGlow", true)
		title.TextXAlignment = Enum.TextXAlignment.Left
		local desc = Kit.text(f, { Name = "Desc", Text = art.Line, Rect = { 0.235, 0.535, 0.41, 0.15 }, ZIndex = z + 2, Stroke = 0.12 })
		desc.TextXAlignment = Enum.TextXAlignment.Left
		local e = { Kind = kind, Def = def, Desc = desc, Base = art.Line }
		if def then
			local bh = math.max(0.22, tapPx / hh)
			priceButton(f, e, { 0.17, 0.93 - bh / 2, 0.28, bh }, z + 2)
			local hit = tapCard(f, function(input)
				-- a drag across the hero turns it; only a tap buys
				local dragged = downX and input and typeof(input.Position) == "Vector3" and math.abs(input.Position.X - downX) > 0.12 * holder.AbsoluteSize.X
				if not dragged and os.clock() - swipedAt > 0.3 then
					buy(e)
				end
			end)
			bag.add(hit.InputBegan:Connect(function(input)
				if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
					downX = input.Position.X
				end
			end))
			bag.add(hit.InputEnded:Connect(function(input)
				if downX and (input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1) then
					local dx = input.Position.X - downX
					downX = nil
					if math.abs(dx) > 0.12 * holder.AbsoluteSize.X then
						swipedAt = os.clock()
						show(page + (if dx < 0 then 1 else -1), if dx < 0 then 1 else -1)
					end
				end
			end))
		end
		return f
	end
	local function heroKeys()
		local out = {}
		for _, key in HEROES do
			local def = defOf(key)
			if def and not owned(key) and barOf(key) == nil then
				table.insert(out, key)
			end
		end
		if #out == 0 then
			table.insert(out, "ServerSkyEvent")
		end
		return out
	end
	local keys = heroKeys()
	pages[1] = heroPage(keys[1], 1)
	-- arrows and dots, TSR's "< o o o >" at the bottom right of the hero. A phone swipes: no arrows there.
	local arrows = not d.Touch
	local nav = Kit.box(holder, "Nav", { if arrows then 0.86 else 0.9, 0.915, if arrows then 0.25 else 0.16, 0.11 }, holder.ZIndex + 60)
	function show(i, dir)
		if #keys < 2 then
			return
		end
		local old = pages[page]
		page = (i - 1) % #keys + 1
		if not pages[page] then
			pages[page] = heroPage(keys[page], page)
			refresh()
		end
		local new = pages[page]
		for k, dot in dots do
			dot.BackgroundTransparency = if k == page then 0 else 0.55
			dot.Size = UDim2.fromScale(if k == page then 0.16 else 0.08, 0.5)
		end
		old.Visible = false
		new.Visible = true
		if reduced() then
			return
		end
		-- the new page steps in from the side it comes from and pops (no slide through a clip)
		new.Position = UDim2.fromScale(0.5 + 0.04 * dir, 0.5)
		TweenService:Create(new, TweenInfo.new(0.32, Enum.EasingStyle.Quint, Enum.EasingDirection.Out), { Position = UDim2.fromScale(0.5, 0.5) }):Play()
		bounce(new, 0.94, 1.5)
	end
	if #keys > 1 then
		local back = UITheme.frame(nav, { Name = "Back", Color = C.Black, Transparency = 0.5, ZIndex = nav.ZIndex })
		UITheme.corner(back, 0.5)
		for k = 1, #keys do
			local dot = UITheme.frame(nav, { Name = "Dot" .. k, Color = C.White, Transparency = if k == 1 then 0 else 0.55, ZIndex = nav.ZIndex + 1 })
			Kit.place(dot, 0.5 + (k - (#keys + 1) / 2) * 0.13, 0.5, if k == 1 then 0.16 else 0.08, 0.5)
			UITheme.corner(dot, 0.5)
			dots[k] = dot
		end
		if arrows then
			for _, side in { -1, 1 } do
				local b = Kit.button(nav, { Name = if side < 0 then "Prev" else "Next", Text = if side < 0 then "<" else ">", Kind = "Ghost", TSR = true, Corner = 0.5, Rect = { 0.5 + side * 0.4, 0.5, 0.16, 0.86 }, ZIndex = nav.ZIndex + 2, OnActivated = function()
					show(page + side, side)
				end })
				UITheme.aspect(b, 1)
			end
		end
		local hovering = false
		bag.add(holder.MouseEnter:Connect(function()
			hovering = true
		end))
		bag.add(holder.MouseLeave:Connect(function()
			hovering = false
		end))
		task.spawn(function()
			while api.IsCurrent() do
				task.wait(AUTO_TURN)
				if api.IsCurrent() and not hovering then
					show(page + 1, 1)
				end
			end
		end)
	end

	-- the promo cards: emblem at the left, title, line and price at the right
	local function promo(parent, key, rect, w, h)
		local art = ART[key]
		local def, kind = defOf(key)
		local f = face(parent, rect, art.Face, w, h, nil, nil, nil, TILE, art.Sign)
		f.Name = "Promo_" .. key
		local z = f.ZIndex + 2
		local k = h / w
		badge(square(f, "Emblem", 0.035 + 0.37 * k, 0.5, 0.7, k, z), art, false, true)
		local x0 = 0.07 + 0.74 * k
		local tw = 0.965 - x0
		local roomy = h >= 120
		local bh = math.max(0.3, tapPx / h)
		Kit.text(f, { Name = "Title", Text = art.Title, Rect = { x0 + tw / 2, if roomy then 0.2 else (0.93 - bh) / 2 + 0.02, tw, if roomy then 0.27 else 0.9 - bh - 0.1 }, ZIndex = z, Stroke = 0.14 })
		local line = Kit.text(f, { Name = "Line", Text = art.Line, Rect = { x0 + tw / 2, 0.45, tw, 0.2 }, ZIndex = z, Stroke = 0.1 })
		line.Visible = roomy
		local e = { Kind = kind, Def = def, Desc = line, Base = art.Line, Narrow = tw * w < 130 }
		priceButton(f, e, { x0 + tw / 2, 0.95 - bh / 2, tw, bh }, z)
		if ShopConfig.CashPacks[key] then
			e.Best = flag(f, "BEST VALUE", FLAG.Hot, z + 6, w, h, true)
		end
		tapCard(f, function()
			buy(e)
		end)
	end
	local sides = {}
	for _, key in PROMO do
		if #sides < 2 and not owned(key) and defOf(key) and not table.find(keys, key) then
			table.insert(sides, key)
		end
	end
	if narrow then
		local px = math.max(0.3 * H, tapPx * 2)
		local pr = row("Promos", px)
		for i, key in sides do
			table.insert(rest, function()
				promo(pr, key, { 0.015 + (i - 0.5) * 0.485, 0.5, 0.47, 0.9 }, 0.47 * W, 0.9 * px)
			end)
		end
	else
		for i, key in sides do
			table.insert(rest, function()
				promo(heroRow, key, { 1 - 0.015 - SIDE_W / 2, if i == 1 then 0.03 + 0.455 / 2 else 0.97 - 0.455 / 2, SIDE_W, 0.455 }, SIDE_W * W, 0.455 * heroPx)
			end)
		end
	end

	------------------------------------------------------------------------------------------------ cards
	local function popCard(key, i) -- one after another, from when their section came into view
		local sc = reveal[key][i]:FindFirstChild("HoverScale")
		if sc and not reduced() and UITheme.spring then
			sc.Scale = 0.82
			task.delay(math.max(0, shown[key] + 0.05 * i - os.clock()), function()
				if sc.Parent then
					UITheme.spring.set(sc, 1, 2)
				end
			end)
		end
	end
	-- cards in rows: n columns (a card may take more than one: WIDE), a short last row centred. build(row, key, rect, w, h, bh):
	-- w, h = the card in px, bh = the price button's share of its height.
	local function cards(name, list, cols, aspect, build)
		local cw = 0.97 / cols
		local cardPx = math.max(tapPx * 3.4, math.min(cw * 0.94 * W / aspect, 0.62 * H)) -- a short phone window: the tap floor wins
		local bh = math.max(0.16, tapPx / cardPx)
		reveal[name] = {}
		local i = 1
		while i <= #list do
			local r = row(name .. i, cardPx / 0.92)
			local first, used = i, 0
			while list[i] and used + (WIDE[list[i]] or 1) <= cols do
				used += WIDE[list[i]] or 1
				i += 1
			end
			local x = 0.5 - used * cw / 2
			for j = first, i - 1 do
				local key = list[j]
				local width = (WIDE[key] or 1) * cw
				local cx = x + width / 2
				x += width
				table.insert(rest, function()
					table.insert(reveal[name], build(r, key, { cx, 0.5, width - cw * 0.06, 0.92 }, (width - cw * 0.06) * W, cardPx, bh))
					if shown[name] then
						popCard(name, #reveal[name])
					end
				end)
			end
		end
	end

	-- A tall card (TSR-03's pass card): the emblem, the title, the stat pill and, when there is room, the line, over the
	-- price button. winged = the emblem wears wings (the passes); the others have their sign in rows.
	local function tallCard(r, key, rect, w, h, bh, winged)
		local art = ART[key]
		local def, kind = defOf(key)
		local top = 0.955 - bh -- the price button's top edge
		local a = 0.04
		local span = top - 0.03 - a
		local roomy = top * h >= 200 -- px above the button: under this the line goes
		local S = if roomy then { 0.46, 0.15, 0.15, 0.24 } else { 0.54, 0.22, 0.24 }
		local eh = S[1] * span
		local f = if winged then face(r, rect, art.Face, w, h, { 0.5, a + eh / 2, 1.15 }, { { 0.12, 0.1, 0.13, 30 }, { 0.9, 0.56, 0.11, 200 } })
			else face(r, rect, art.Face, w, h, nil, nil, nil, TILE, art.Sign)
		f.Name = key
		local z = f.ZIndex + 2
		badge(square(f, "Emblem", 0.5, a + eh / 2, eh * 0.9, h / w, z), art, winged, not winged)
		local y = a + eh
		Kit.text(f, { Name = "Title", Text = art.Title, Rect = { 0.5, y + S[2] * span / 2, 0.92, S[2] * span * 0.92 }, ZIndex = z + 1, Stroke = 0.14 })
		y += S[2] * span
		local _, mark = tag(f, { 0.5, y + S[3] * span / 2, 0.82, S[3] * span * 0.86 }, z + 1, art.Mark)
		y += S[3] * span
		local line = nil
		if roomy then
			line = Kit.text(f, { Name = "Line", Text = art.Line, Rect = { 0.5, y + S[4] * span / 2, 0.9, S[4] * span * 0.9 }, ZIndex = z + 1, Stroke = 0.1 })
		end
		local check = nil
		if kind == "Pass" then
			check = UITheme.icon(f, "icon_check", { Name = "Owned", Size = UDim2.fromScale(0.16 * h / w, 0.16), Position = UDim2.fromScale(0.88, 0.1), ZIndex = z + 4 })
			check.Visible = false
		end
		local e = { Kind = kind, Def = def, Desc = line, Base = art.Line, Check = check, Mark = mark }
		priceButton(f, e, { 0.5, 0.955 - bh / 2, 0.86, bh }, z + 1)
		if ShopConfig.CashPacks[key] then
			e.Best = flag(f, "BEST VALUE", FLAG.Hot, z + 6, w, h)
		end
		tapCard(f, function()
			buy(e)
		end)
		return f
	end
	-- a bundle of passes (TSR-03's Hatch Bundle): its passes listed at the left, their emblems and the title at the right
	local function wideCard(r, key, rect, w, h, bh)
		local art = ART[key]
		local def, kind = defOf(key)
		local passes = ShopConfig.Bundles[key].Passes
		local top = 0.955 - bh
		local k = h / w
		local f = face(r, rect, art.Face, w, h, { 0.75, 0.36, 1.15 }, { { 0.55, 0.12, 0.13, 30 }, { 0.95, 0.62, 0.11, 200 } })
		f.Name = key
		local z = f.ZIndex + 2
		local items = {}
		for i, pass in passes do
			items[i] = { ART[pass].Icon, ART[pass].Title }
		end
		contents(f, { 0.27, (0.06 + top) / 2 - 0.01, 0.48, top - 0.1 }, items, w, h, z)
		local s = 0.5 * top
		for i, pass in passes do
			badge(square(f, "Emblem" .. i, 0.75 + (i - (#passes + 1) / 2) * 0.82 * s * k, 0.07 + s / 2, s, k, z + i), ART[pass], false)
		end
		Kit.text(f, { Name = "Title", Text = art.Title, Rect = { 0.75, 0.07 + s + (top - 0.07 - s) / 2, 0.44, 0.24 * top }, ZIndex = z + 5, Stroke = 0.14 })
		local check = UITheme.icon(f, "icon_check", { Name = "Owned", Size = UDim2.fromScale(0.16 * k, 0.16), Position = UDim2.fromScale(0.94, 0.1), ZIndex = z + 8 })
		check.Visible = false
		local e = { Kind = kind, Def = def, Base = art.Line, Check = check }
		priceButton(f, e, { 0.5, 0.955 - bh / 2, 0.93, bh }, z + 1)
		e.Save = flag(f, "SAVE 00%", FLAG.Hot, z + 6, w, h, true)
		tapCard(f, function()
			buy(e)
		end)
		return f
	end
	local function have(list, wantKind)
		local out = {}
		for _, key in list do
			local def, kind = defOf(key)
			if def and (wantKind == nil or kind == wantKind) then
				table.insert(out, key)
			end
		end
		return out
	end

	------------------------------------------------------------------------------------------------ boosts
	heading(SECTIONS[2])
	local boostList = have(BOOSTS)
	cards("Boosts", boostList, if narrow then 3 else 5, 0.92, function(r, key, rect, w, h, bh)
		return tallCard(r, key, rect, w, h, bh, false)
	end)

	------------------------------------------------------------------------------------------------ passes
	local collection = {} -- the collection bar's fill and count, set in refresh
	heading(SECTIONS[3], function(r)
		local cnt = Kit.text(r, { Name = "Count", Text = "", Rect = { 0.78, 0.5, 0.12, 0.5 }, ZIndex = r.ZIndex + 1, Stroke = 0.1 })
		cnt.TextXAlignment = Enum.TextXAlignment.Right
		local track = UITheme.frame(r, { Name = "Collection", Color = if Kit.TSR then Kit.TSR.Well[2] else C.CharcoalDeep, ZIndex = r.ZIndex + 1 })
		Kit.place(track, 0.92, 0.5, 0.15, 0.36)
		UITheme.corner(track, 0.5)
		local fill = UITheme.frame(track, { Name = "Fill", Anchor = Vector2.new(0, 0.5), AnchorReason = "fill grows from its start edge", Position = UDim2.fromScale(0, 0.5), Size = UDim2.fromScale(0, 1), ZIndex = track.ZIndex + 1 })
		UITheme.gradient(fill, UITheme.Gradients.Gold, 90)
		UITheme.corner(fill, 0.5)
		collection.Count, collection.Fill = cnt, fill
	end)
	local passList = have(PASSES, "Pass")
	local passCards = have(PASSES)
	if barOf("DoubleBundle") == "HasPart" then -- never sell a pass twice
		table.remove(passCards, table.find(passCards, "DoubleBundle"))
	end
	cards("Passes", passCards, if narrow then 3 else 5, 0.9, function(r, key, rect, w, h, bh)
		return if WIDE[key] then wideCard(r, key, rect, w, h, bh) else tallCard(r, key, rect, w, h, bh, true)
	end)
	row("Foot", 0.05 * H)
	for i = 2, #keys do
		table.insert(rest, function()
			pages[i] = pages[i] or heroPage(keys[i], i)
		end)
	end

	------------------------------------------------------------------------------------------------ cards pop in
	-- the first time a section's top passes 80 % of the window, its cards pop in one after another
	local function popSection(key)
		if shown[key] or not reveal[key] then
			return
		end
		shown[key] = os.clock()
		for i in reveal[key] do
			popCard(key, i)
		end
	end
	local function revealCheck()
		for key in reveal do
			local head = heads[key]
			if head and head.AbsolutePosition.Y <= scroll.AbsolutePosition.Y + scroll.AbsoluteWindowSize.Y * 0.8 then
				popSection(key)
			end
		end
	end

	------------------------------------------------------------------------------------------------ state
	-- a card's stat pill: a cash pack's amount, a running boost's time left, banked Save All 3 tokens, or the card's own
	-- words. The second value: it is live.
	local function markText(key)
		local profile = Kit.Profile()
		if ShopConfig.CashPacks[key] then
			return cashText(key), false
		end
		local left = if TIMED[key] then (tonumber(profile[TIMED[key]]) or 0) - workspace:GetServerTimeNow() else 0
		if left > 0 then
			return "ON " .. UITheme.fmtClock(left), true
		end
		local credits = if key == "SaveAllThree" then tonumber(profile.SaveAllCredits) or 0 else 0
		if credits > 0 then
			return "x" .. credits .. " READY", true
		end
		return ART[key].Mark, false
	end
	local function marks()
		for _, e in entries do
			if e.Mark then
				local text, live = markText(e.MarkKey or e.Def.Key)
				e.Mark.Text = text
				twoTone(e.Mark, if live then LIVE_TEXT else GOLD_TEXT)
			end
		end
	end

	-- the cash pack that gives the most for its price (prices are set on the Creator Hub, so it is worked out, not written down)
	local function bestPack()
		local best, most = nil, 0
		for key, pack in ShopConfig.CashPacks do
			local price = priceOf(key)
			if price and pack.BaseStardust / price > most then
				best, most = key, pack.BaseStardust / price
			end
		end
		return best
	end

	function refresh(from)
		local restricted = Kit.Attr("RandomItemsRestricted") ~= false
		local best = bestPack()
		for i = from or 1, #entries do
			local e = entries[i]
			local def = e.Def
			local text, kind, off, note = nil, BUY, false, nil
			local bar = barOf(def.Key)
			local isOwned = bar == "Owned" or (e.Kind == "Pass" and owned(def.Key))
			if isOwned then
				text, kind, off = "OWNED", "Gold", true
			elseif bar == "SoldOut" then
				text, kind, off = "SOLD OUT", "Slate", true
			elseif bar then
				text, kind, off, note = "UNAVAILABLE", "Slate", true, "Not for sale right now"
			elseif COVERED[def.Key] and owned(COVERED[def.Key]) then
				text, kind, off, note = "ALWAYS ON", "Gold", true, "Your pass already does this!"
			elseif def.RandomLuck and restricted then
				text, kind, off, note = "UNAVAILABLE", "Slate", true, "Not available in your region"
				if e.Narrow then
					text, note = "N/A", nil
				end
			else
				text = ROBUX .. " " .. UITheme.fmt(priceCache[e.Kind .. ":" .. def.Id] or def.PriceRobux)
			end
			Kit.setButton(e.Button, text, kind, off)
			ownEdge(e.Button, UITheme.Gradients[kind])
			if e.Desc then
				e.Desc.Text = note or e.Base
			end
			if e.Check then
				e.Check.Visible = isOwned
			end
			if e.Best then
				e.Best.Visible = def.Key == best
			end
			if e.Save then -- against its passes' own prices as they are now, so it is always true
				local sum = 0
				for _, pass in ShopConfig.Bundles[def.Key].Passes do
					sum += priceOf(pass) or -math.huge -- not sold by itself: nothing to save on
				end
				local save = if sum > 0 then math.floor((1 - priceOf(def.Key) / sum) * 100) else 0
				e.Save.Visible = save > 0
				e.Save.Text.Text = "SAVE " .. save .. "%"
			end
			if e.Stock then
				local all, left = ShopConfig.Bundles[def.Key].Stock, ReplicatedStorage:GetAttribute("Left_" .. def.Key)
				local mine = (Kit.Profile().Bundles or {})[def.Key]
				local whole = LuckMath.WholeOneIn -- 1000 -> "1,000"
				e.Stock.Text.Text = if mine then "Yours: No. " .. whole(mine)
					elseif left == 0 then "All " .. whole(all) .. " sold"
					elseif left then whole(left) .. " of " .. whole(all) .. " left"
					else "Only " .. whole(all)
				e.Stock.Bar.Set(if mine then 1 else (left or all) / all)
			end
		end
		marks()
		if collection.Count then
			local count = 0
			for _, key in passList do
				count += if owned(key) then 1 else 0
			end
			collection.Count.Text = string.format("Collection %d / %d", count, #passList)
			collection.Fill.Size = UDim2.fromScale(if #passList > 0 then count / #passList else 0, 1)
			collection.Fill.Visible = count > 0
		end
	end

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
			end
		end
	end
	bag.add(ReplicatedStorage:GetAttributeChangedSignal("Left_" .. RELEASE):Connect(later))
	task.spawn(function() -- the running boosts count down
		while api.IsCurrent() do
			task.wait(1)
			if api.IsCurrent() then
				marks()
			end
		end
	end)

	------------------------------------------------------------------------------------------------ top bar tabs
	local function jump(key, instant)
		local y = scroll.CanvasPosition.Y + heads[key].AbsolutePosition.Y - scroll.AbsolutePosition.Y
		y = math.clamp(y, 0, math.max(0, scroll.AbsoluteCanvasSize.Y - scroll.AbsoluteWindowSize.Y))
		if instant or reduced() then
			scroll.CanvasPosition = Vector2.new(0, y)
		else
			TweenService:Create(scroll, TweenInfo.new(0.42, Enum.EasingStyle.Quint, Enum.EasingDirection.Out), { CanvasPosition = Vector2.new(0, y) }):Play()
		end
	end
	-- a tab jumps the list to its heading; the section at the top of the window is the lit tab (Current stays nil, so
	-- a tap on the lit tab still jumps)
	local tabs
	local function light(key)
		tabs.Set(key)
		tabs.Current = nil
		for k, b in tabs.Buttons do
			tabLook(b, k == key)
		end
	end
	local names = {}
	for i, s in SECTIONS do
		names[i] = { Key = s.Key, Text = s.Tab or s.Text }
	end
	tabs = Kit.headTabs(body, d, names, function(key)
		light(key)
		jump(key)
	end)
	if not d.Phone then -- TSR-02: every tab carries its icon (a phone's tabs are too short for one)
		local t = d.Tabs -- a pill's width / height, as Kit.headTabs lays the row out
		local aspect = math.min(#SECTIONS * 3.4 * t.H, t.W) * (1 / #SECTIONS - 0.02) / t.H
		for _, s in SECTIONS do
			Kit.buttonIcon(tabs.Buttons[s.Key], s.Icon, nil, aspect)
		end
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
		revealCheck()
	end
	bag.add(scroll:GetPropertyChangedSignal("CanvasPosition"):Connect(spy))
	light(SECTIONS[1].Key)

	Kit.watch(bag, { "PotionLuckExpiresUnix", "TrainBoostExpiresUnix", "MoneyBoostExpiresUnix", "SaveAllCredits", "Bundles" }, { "PassesOwned", "RandomItemsRestricted", "WingTier", "BestZone" }, later)
	refresh()
	-- the Release Bundle and the hero stand at once, then one card a frame; the passes and the hero's other pages wait until the window stands.
	-- All of it at once held the picture for 0.2 s on every opening (2026-12-23)
	task.spawn(function()
		for i, make in rest do
			task.wait(if i == #sides + #boostList + 1 and not (type(args) == "table" and args.Section) then 0.4 else 0)
			if not api.IsCurrent() then
				return
			end
			local n = #entries
			make()
			refresh(n + 1)
		end
	end)
	task.delay(0.05, function() -- the list needs one layout pass before it has positions
		if not api.IsCurrent() then
			return
		end
		if type(args) == "table" and heads[args.Section or ""] then
			jump(args.Section, true)
		end
		revealCheck()
	end)
	return bag.clear
end

return ShopScreen
