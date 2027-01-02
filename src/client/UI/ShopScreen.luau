--!nocheck
-- ShopScreen. Day 22 rebuild on the owner's north star (docs/NORTH_STAR.md): the UI is Tap Simulator REBORN's, layout
-- AND look, in our own art (wings, flight, mythology; nothing copied). Measured on References/H_Lobby_UI_Lock TSR-02 /
-- TSR-03. A full-screen window (Window.Layout = "Full": the cards sit on the blurred world; Look = "TSR": ScreenManager's
-- gradient title and turned X), the section tabs in the top bar, one long list:
--   FEATURED     2026-12-27 (owner: "See the shop / widget layout for TSR? do something similar, not everything has to take up the whole width"):
--                the limited Release Bundle on two thirds with two small cards beside it; the Winter Egg (UI/EggCard), the one card as wide as
--                the page; then what is left as a deal card, tall cards and small ones side by side (line, in Build). No row is like the one
--                before it, every row is full, and a phone has the same rows
--   BOOSTS       the one-time Developer Products: the Giant Cash Pack wide, the other packs, a Save All 3 token and a Sky Event small beside it;
--                then the 15-minute boosts tall and the Party Boost wide
--   GAMEPASSES   the 2x Bundle wide (TSR-03's Hatch Bundle) beside tall passes, then four small ones, under a collection bar
-- Kinds of cards: releaseCard, dealCard (wide: words and price left, what it holds right), wideCard (the 2x Bundle), tallCard, smallCard.
-- The card (face): Kit.slab, the shared TSR tile, with its edge in a deep tone of the card's own colour (TSR-02
-- measured: the fill at 55 %), never black. Behind the content, clipped to the rounded face: on the passes and bundles a
-- drifting feather pattern, a turning sunburst and loose feathers, their pictures in a halo ring, the passes' with beating
-- feather wings. Cash, boosts, Save All and events (2026-12-26, owner: "like Tap Simulator REBORN") have only rows of their own
-- sign (Sign), drifting along the diagonal, and their picture straight on it.
-- Day 22 fixes (owner): no edge is black. "Why bubbles?" = the round cloud puffs: gone with the orbit rings and the
-- constellation (the theme is wings, flying and mythology). "The pets being shown arent the high quality ones": they
-- were the game's own models, but a turning preview in a small dark cell, often seen from behind: now whole, big,
-- from the front (petShow). The Upgrades section is gone (owner: "Why is that even in there???").
-- No fake discounts: there are no struck-out prices, and a tilted tag only says what is true.
-- Open("Shop", { Section = "Boosts" | "Passes" }) starts at that section.
-- Robux prices are fetched live once per session (ShopConfig PriceRobux until then; while Id == 0 it stands on a grey button
-- that does nothing). A card's tap -> HubAction PromptPurchase { Kind = "Pass" | "Product", Key }
-- (the server prompts and grants); owned pass -> "OWNED"; a boost a pass already gives -> "ALWAYS ON"; paid random items
-- (RandomLuck) -> "UNAVAILABLE" while the RandomItemsRestricted attribute is not false (fail-closed like the server).
-- 2026-12-23: an item whose On is false in ShopConfig has no card. Who may buy a bundle: ShopConfig.BundleBar, the server's rule.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local EggCard = require(script.Parent:WaitForChild("EggCard"))
local PetInfo = require(script.Parent:WaitForChild("PetInfo"))
local Figures = require(script.Parent:WaitForChild("Figures"))

local ShopScreen = {}
ShopScreen.Window = { Layout = "Full", Look = "TSR" } -- ScreenManager's TSR bar: the gradient title, the turned X

local C = UITheme.Colors
local hex = Color3.fromHex
local ROBUX = utf8.char(0xE002)
local SHOW_X = 0.73 -- the middle of a deal card's showcase, as a share of its width
local GAP = 0.015 -- round and between the cards, as a share of the list's width
local BUY = if UITheme.Gradients.LimeTSR then "LimeTSR" else "Lime" -- a price button's colour (TSR-02 / TSR-03 measured)

-- face colours (top to bottom), icon, the sign in rows behind it (tools/art/figure_bits.py; the passes' cards wear wings) or a
-- bundle's figure (Figures), the stat pill, title, what it does
local ART = {
	-- passes
	MultiPet = { Face = { hex("#FF74DA"), hex("#7A2BFF") }, Icon = "icon_save3", Sign = "pat_paw", Mark = "ALL 3 PETS", Title = "Save All 3", Line = "Rescue all 3 pets on every landing!" },
	VIP = { Face = { hex("#FFE55C"), hex("#FF8F1F") }, Icon = "icon_crown", Mark = "1.5x LUCK", Title = "VIP", Line = "1.5x luck and +1 pen space, forever!" },
	DoubleStardust = { Face = { hex("#A4FF6E"), hex("#10AE5A") }, Icon = "icon_cash", Sign = "pat_money", Mark = "2x MONEY", Title = "2x Final Money", Line = "Double all the money you earn, forever!" },
	-- the training passes, each hotter than the one before it
	DoubleWingPower = { Face = { hex("#8AE8FF"), hex("#2C68F5") }, Icon = "icon_wingpower", Sign = "pat_wing", Mark = "2x TRAINING", Title = "2x Final Training", Line = "Doubles your multiplier in the training, forever!" },
	Training4 = { Face = { hex("#D9A6FF"), hex("#6A2BF0") }, Icon = "icon_wingpower", Sign = "pat_wing", Mark = "4x TRAINING", Title = "4x Final Training", Line = "4x your multiplier in the training, forever!" },
	Training8 = { Face = { hex("#FFE066"), hex("#FF7A1A") }, Icon = "icon_wingpower", Sign = "pat_wing", Mark = "8x TRAINING", Title = "8x Final Training", Line = "8x your multiplier in the training, forever!" },
	Training16 = { Face = { hex("#FF7A8A"), hex("#C4102E") }, Icon = "icon_wingpower", Sign = "pat_wing", Mark = "16x TRAINING", Title = "16x Final Training", Line = "16x your multiplier in the training, forever!" },
	AutoLaunch = { Face = { hex("#7EF7E4"), hex("#0E8FB0") }, Icon = "icon_wings", Sign = "pat_wing", Mark = "AUTO FLY", Title = "Auto-Launch", Line = "Flies for you, picks a pet and goes again!" },
	LuckyWings = { Face = { hex("#F4FF7A"), hex("#5FBF1C") }, Icon = "icon_luck", Mark = "2x LUCK", Title = "2x Final Luck", Line = "2x luck on every flight, forever!" },
	SkyMagnet = { Face = { hex("#C3A8FF"), hex("#5B36E6") }, Icon = "icon_magnet", Mark = "WIDER CATCH", Title = "Sky Magnet", Line = "Catch rings and pickups from farther away!" },
	DoubleBundle = { Face = { hex("#86F28C"), hex("#1C74EE") }, Icon = "icon_star", Mark = "", Title = "2x Final Bundle", Line = "" },
	-- one-time boosts (the cash packs' pill is their amount, see mark)
	CashPack = { Face = { hex("#B6FF7C"), hex("#19B85E") }, Icon = "icon_cash_stack", Sign = "pat_cash", Mark = "", Title = "Cash Pack", Line = "Money in your pocket, right now!" },
	CashPackBig = { Face = { hex("#FFEA6E"), hex("#FF9F1C") }, Icon = "icon_cash_bag", Sign = "pat_sack", Mark = "", Title = "Big Cash Pack", Line = "Five Cash Packs in one!" },
	CashPackHuge = { Face = { hex("#FF9FE6"), hex("#9A2BEA") }, Icon = "icon_cash_hoard", Sign = "pat_hoard", Mark = "", Title = "Giant Cash Pack", Line = "Fifteen Cash Packs in one!" },
	TrainBoost15 = { Face = { hex("#FFB85C"), hex("#FF4763") }, Icon = "icon_wingpower", Sign = "pat_wing", Mark = "15 MIN", Title = "2x Training", Line = "Doubles your multiplier in the training!" },
	LuckPotion15 = { Face = { hex("#9CFF62"), hex("#0FA862") }, Icon = "icon_potion", Sign = "pat_luck", Mark = "15 MIN", Title = "2x Luck", Line = "Twice the luck!" },
	MoneyBoost15 = { Face = { hex("#E4FF5C"), hex("#3FBE3A") }, Icon = "icon_cash", Sign = "pat_money", Mark = "15 MIN", Title = "2x Money", Line = "Twice the money!" },
	SaveAllThree = { Face = { hex("#FFB648"), hex("#FF4F8B") }, Icon = "icon_save3", Sign = "pat_paw", Mark = "NEXT LANDING", Title = "Save All 3", Line = "Your next landing saves all 3 pets." },
	ServerSkyEvent = { Face = { hex("#C894FF"), hex("#4B33E8") }, Icon = "icon_star", Sign = "pat_sky", Mark = "15 MIN", Title = "Sky Event", Line = "Event pets and luck for the whole server!" },
	PartyBoost = { Face = { hex("#7DF0FF"), hex("#1A8CF0") }, Icon = "icon_bolt", Sign = "pat_party", Mark = "15 MIN", Title = "Party Boost", Line = "2x Money and 2x Training for the whole server!" },
	OlympusPotion = { Face = { hex("#FFE27A"), hex("#F08A1C") }, Icon = "icon_olympus", Sign = "pat_luck", Mark = "x1,000 LUCK", Title = "Olympus Potion", Line = "Your next rescue: a pet with 1,000x luck." },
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
-- TRAIN stands for the next training pass (ShopConfig.TrainPasses): 2x first, and as soon as he has it the card is the 4x one, up to 16x
local TRAIN = "TrainPass"
local PASSES = { "DoubleBundle", TRAIN, "MultiPet", "LuckyWings", "VIP", "DoubleStardust", "SkyMagnet", "AutoLaunch" }
-- FEATURED beside the Release Bundle and the Winter Egg: the deals (a bundle only while it can be bought, a pass until he owns it), then the
-- small cards, in this order; the last three only stand in for what he owns
local DEALS = { "StarterBundle", "ExplorerBundle", "VIP" }
local SMALL = { TRAIN, "MultiPet", "OlympusPotion", "TrainBoost15", "ServerSkyEvent", "DoubleStardust", "AutoLaunch", "PartyBoost", "LuckPotion15" }
local DEAL_FLAG = { StarterBundle = "STARTER DEAL", ExplorerBundle = "ONE PER PLAYER" }
-- a boost whose pill counts down while it runs: the profile key of its end time
local TIMED = { LuckPotion15 = "PotionLuckExpiresUnix", TrainBoost15 = "TrainBoostExpiresUnix", MoneyBoost15 = "MoneyBoostExpiresUnix" }
-- a boost a pass already gives (the server refuses the sale too)
local COVERED = { MoneyBoost15 = ShopConfig.MoneyBoost.Pass, SaveAllThree = "MultiPet" }
local GOLD_TEXT = { hex("#FFF6A0"), hex("#FFB41F") }
local LIVE_TEXT = { hex("#E6FFB0"), hex("#6CF03C") }
local FLAG = { Hot = { hex("#FF74B4"), hex("#E8186E") }, Sky = { hex("#6AD8FF"), hex("#1E78F5") }, Gold = { hex("#FFE45C"), hex("#FF9A1F") } }

local priceCache, fetchPrice, tapCard = Kit.Prices, Kit.FetchPrice, Kit.tapCard

-- the passes the server knows of (MonetizationServer: bought, or inside the 2x Bundle; it asks Roblox on join and hears every purchase)
local function owned(key)
	return string.find("," .. (Kit.Attr("PassesOwned") or "") .. ",", "," .. key .. ",", 1, true) ~= nil
end

local function trainPass()
	return ShopConfig.NextTrainPass(owned) or ShopConfig.TrainPasses[#ShopConfig.TrainPasses].Key
end

-- 15 minutes of 2x Training cost what 2x Training for ever does: they are for who has a training pass already, all others see the pass (2027-01-02)
local function trained()
	return ShopConfig.TrainTimes(owned) > 1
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
	key = if key == TRAIN then trainPass() else key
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
local function petShow(vf, speciesId, mut, foot)
	if not Kit.petPicture(vf, speciesId, "Normal", mut or "None", false, 0.98, foot) then
		return
	end
	local cam, model = vf.CurrentCamera, vf:FindFirstChildWhichIsA("Model")
	if not model then -- a picture (Pets/PetPicture) breathes and leans in place of that
		Kit.PV().RegisterTile(vf, "quiet")
		return
	end
	if not cam or reduced() then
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

-- how wide a tag must be for its words, as a share of a card w px wide; px = the tag's height in px, most = the room there is
local function snug(text, px, w, most)
	return math.min(most, (UITheme.wide(text, 0.8 * px) + 0.9 * px) / w)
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
-- w, h = the card in px; two = a phone: a name may take two lines, or stands across the panel over its picture and amount. Returns the amounts' labels.
local function contents(f, rect, items, w, h, z, two)
	local p = UITheme.frame(f, { Name = "Contents", Color = C.Black, Transparency = 0.72, ZIndex = z })
	Kit.place(p, rect[1], rect[2], rect[3], rect[4])
	UITheme.corner(p, 0.14)
	local k = rect[4] * h / (rect[3] * w) -- the panel's height / width
	local lh = 0.92 / #items
	local over = two and items[1][3] ~= nil
	local side = math.min(lh * (if over then 0.56 else 0.86), 0.25 / k) -- an icon, as a share of the panel's height
	local x = 0.04 + side * k
	local tw = 0.96 - x
	local high = lh * (if over then 0.42 elseif items[1][3] then 0.28 elseif two then 0.8 else 0.56) -- a name's line: one size for all, and the longest one fits on it
	for _, it in if two and not over then {} else items do
		high = math.min(high, (if over then 0.94 else tw) * rect[3] * w / UITheme.wide(it[2], rect[4] * h))
	end
	local out = {}
	for i, it in items do
		local y = 0.04 + (i - 0.5) * lh
		UITheme.icon(p, it[1], { Name = "Icon" .. i, Size = UDim2.fromScale(side * k, side), Position = UDim2.fromScale(0.02 + side * k / 2, if over then y + 0.22 * lh else y), ZIndex = z + 1 })
		local name = Kit.text(p, { Name = "Name" .. i, Text = it[2], Rect = if over then { 0.5, y - 0.25 * lh, 0.94, high } else { x + tw / 2, if it[3] then y - 0.19 * lh else y, tw, high }, ZIndex = z + 2, Stroke = 0.12 })
		name.TextXAlignment = Enum.TextXAlignment.Left
		if it[3] then
			out[i] = Kit.text(p, { Name = "Amount" .. i, Text = it[3], Rect = { x + tw / 2, y + (if over then 0.22 else 0.21) * lh, tw, lh * (if over then 0.44 else 0.36) }, ZIndex = z + 2, Stroke = 0.12 })
			out[i].TextXAlignment = Enum.TextXAlignment.Left
			twoTone(out[i], GOLD_TEXT)
		end
	end
	return out
end

------------------------------------------------------------------------------------------------------------ build
function ShopScreen.Build(body, args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local tapPx = if d.Touch then 46 else 34
	local W, H = d.W - 8, d.H -- list width and window height in px
	local TILE = math.max(52, 0.105 * H) -- px of the signs' pattern, the same on every card
	local narrow = W < 900 -- a phone: the same rows, but the words may take two lines and the touch floor sets the heights
	local scroll = Kit.scroll(body, { Name = "List", Rect = { 0.5, 0.5, 1, 1 } })
	Kit.list(scroll)
	local heads = {} -- section key -> heading row
	local entries = {} -- { Kind, Def, Card, Button, Desc, Base, Narrow, Check, Mark, MarkKey, Best, Save, Stock }
	local reveal = {} -- section key -> { cards } that come in the first time their section is seen
	local shown = {} -- section key -> when they began to
	local rest = {} -- what is built after the opening, one a frame
	local enter -- (section, which of its cards): set below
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
			Kit.HubAction("PromptPurchase", { Kind = e.Kind, Key = e.Def.Key, Next = true }) -- Next: Save All 3 from here is for the next landing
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
		if s.NoHead then -- it needs no title: only room for the tags that hang over its top edge, and for the pet's head, which breaks it (TSR-02)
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
	-- The rows (owner, 2026-12-27: "See the shop / widget layout for TSR? do something similar, not everything has to take up the whole width"):
	-- cards of different widths side by side, no row like the one before it, every row full; the same on a phone, only smaller. Only the Winter
	-- Egg, which has a creature, five more and three prices to show, takes a whole row.
	local function tall(share, taps) -- a row's height in px: a share of the window, never less than so many buttons
		return math.max(share * H, taps * tapPx)
	end
	-- cols = { { weight, make, ... } } from left to right. A column with two makes holds two cards, one above the other.
	-- make(row, rect, w, h): w, h = the card in px. Built later, one a frame (first = at once); section = whose cards come in with it.
	local function line(name, px, cols, section, first)
		local r = row(name, px)
		local sum, x = 0, GAP
		for _, c in cols do
			sum += c[1]
		end
		for i, c in cols do
			local w = (1 - GAP * (#cols + 1)) * c[1] / sum
			for k = 2, #c do
				local h = if #c > 2 then 0.455 else 0.94
				local rect = { x + w / 2, if #c == 2 then 0.5 elseif k == 2 then 0.03 + h / 2 else 0.97 - h / 2, w, h }
				local function make()
					local f = c[k](r, rect, w * W, h * px)
					if section and not first then
						table.insert(reveal[section], f)
						f.Visible = reduced() == true
						if shown[section] then
							enter(section, #reveal[section])
						end
					end
				end
				if first and i == 1 then
					make()
				else
					table.insert(rest, make)
				end
			end
			x += w + GAP
		end
	end
	-- a card comes in from below, one after another from when its section was first seen
	function enter(section, i)
		local f = reveal[section][i]
		if f.Visible then
			return
		end
		local to = f.Position
		task.delay(math.max(0, shown[section] + 0.05 * i - os.clock()), function()
			if f.Parent then
				f.Visible, f.Position = true, to + UDim2.fromScale(0, 0.3)
				TweenService:Create(f, TweenInfo.new(0.42, Enum.EasingStyle.Quint, Enum.EasingDirection.Out), { Position = to }):Play()
			end
		end)
	end

	-- 2026-12-23 (owner: "make a exclusive bundle on release that only has a limited amount of a certain pet"): the first card. The pet lives
	-- (Kit.petAlive) on a bank of the block clouds, its wings through the card's top edge.
	local RELEASE = "ReleaseBundle"
	local function releaseCard(r, rect, w, h)
		local inside = ShopConfig.Bundles[RELEASE]
		local art, def = ART[RELEASE], PetsConfig.Get(inside.Pet)
		local k = h / w
		local px = 0.565 -- the middle of the pet, as a share of the card's width
		local f, layer = face(r, rect, art.Face, w, h, { px, 0.45, 2.1 }, { { 0.42, 0.2, 0.16, 20 }, { 0.7, 0.78, 0.13, 250 }, { 0.985, 0.16, 0.12, 140 } })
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
		tag(f, { px, 0.9, math.min(0.92 * k, 0.33), 0.15 }, z + 6, string.upper(def.Name))
		task.spawn(function() -- a frame later: the model is the heaviest part of the opening
			task.wait()
			if api.IsCurrent() then
				local tall = if narrow then 0.94 else 0.98 -- clear of the title at its left
				local vf = Kit.viewport(m, "View", { 0.56, 0.42, tall, tall }, 3)
				Kit.popOut(vf, { Grow = 0.022 })
				Kit.petAlive(vf, inside.Pet, "Normal", "None", 0.5 + 0.43 / tall)
			end
		end)
		flag(f, "LIMITED", FLAG.Hot, z + 6, w, h)
		-- at the left, one under the other: its name, what it is, how many are left, the price
		local cw = 0.4
		local bh = math.max(0.22, tapPx / h)
		local top = 0.95 - bh
		local title = Kit.text(f, { Name = "Title", Text = art.Title, Rect = { 0.025 + cw / 2, if narrow then 0.2 else 0.23, cw, if narrow then 0.19 else 0.22 }, ZIndex = z + 2, Stroke = 0.15 })
		title:SetAttribute("SculptGlow", true)
		title.TextXAlignment = Enum.TextXAlignment.Left
		local stockY = top - 0.03 - 0.065
		local from, till = if narrow then 0.3 else 0.35, stockY - 0.075
		local desc = Kit.text(f, { Name = "Desc", Text = art.Line, Rect = { 0.025 + cw / 2, (from + till) / 2, cw, math.min(till - from, 0.2) }, ZIndex = z + 2, Stroke = 0.12 })
		desc.TextXAlignment = Enum.TextXAlignment.Left
		local amounts = contents(f, { 0.8625, (0.07 + top - 0.035) / 2, 0.25, top - 0.105 }, { { "icon_cash_bag", "Big Cash Pack", "" }, { "icon_wingpower", "2x Training", string.format("%d hours", inside.TrainSeconds / 3600) } }, w, h, z, narrow)
		local bar = UITheme.progressBar(f, { Name = "Stock", Kind = "Gold", TrackColor = deep(art.Face[2]), Size = UDim2.fromScale(0.34, 0.13), Position = UDim2.fromScale(0.025 + 0.17, stockY), ZIndex = z + 2 })
		bar.Frame:FindFirstChildOfClass("UIStroke").Color = deep(art.Face[2]) -- as every edge on a card, never black
		local left = Kit.text(bar.Frame, { Name = "Left", Text = "", Rect = { 0.5, 0.5, 0.92, 0.84 }, ZIndex = z + 6, Stroke = 0.13 })
		local e = { Kind = "Product", Def = defOf(RELEASE), Desc = desc, Base = art.Line, Mark = amounts[1], MarkKey = inside.Cash, Stock = { Bar = bar, Text = left } }
		priceButton(f, e, { 0.025 + 0.14, 0.95 - bh / 2, 0.28, bh }, z + 2)
		tapCard(f, function()
			buy(e)
		end)
		-- the pet, and the button under what is inside, as high as the price: what the pet can do (owner, 2026-12-29: "let the players view the capybaras stats before purchase")
		local function stats()
			Kit.Sfx("UIClick")
			PetInfo.Open(inside.Pet, { Text = `{ROBUX} {Kit.Prices["Product:" .. e.Def.Id] or e.Def.PriceRobux}`, Buy = function()
				buy(e)
			end })
		end
		local hit = Instance.new("TextButton")
		hit.Name, hit.Text, hit.BackgroundTransparency, hit.ZIndex, hit.AnchorPoint = "PetHit", "", 1, f.ZIndex + 41, Vector2.new(0.5, 0.5)
		hit.Position, hit.Size, hit.Parent = UDim2.fromScale(px, 0.5), UDim2.fromScale(math.min(0.95 * k, 0.28), 1), f
		hit.Activated:Connect(stats)
		Kit.button(f, { Name = "Stats", Text = "STATS", Kind = "Sky", TSR = true, Corner = 0.3, Rect = { 0.8625, 0.95 - bh / 2, 0.25, bh }, ZIndex = f.ZIndex + 42, OnActivated = stats }) -- over the card's own tap area (Kit.tapCard, + 40): below it a tap here bought the bundle
		return f
	end

	-- A small card, wider than high: the emblem at the left; the title, its stat pill (mark), its line when there is room, and the price at the right
	-- a card of the training pass: made anew with the next one when he has bought this one
	local function trainCard(maker, ...)
		local more = { ... }
		return function(r, rect, w, h)
			local key, f
			local function make()
				key = trainPass()
				f = maker(key, unpack(more))(r, rect, w, h)
				return f
			end
			bag.add(Players.LocalPlayer:GetAttributeChangedSignal("PassesOwned"):Connect(function()
				if trainPass() ~= key and f.Parent then
					for i = #entries, 1, -1 do
						if entries[i].Card == f then
							table.remove(entries, i)
						end
					end
					f:Destroy()
					make()
					refresh()
				end
			end))
			return make()
		end
	end
	local function smallCard(key, mark)
		if key == TRAIN then
			return trainCard(smallCard, mark)
		end
		return function(r, rect, w, h)
			local art = ART[key]
			local def, kind = defOf(key)
			local f = face(r, rect, art.Face, w, h, nil, nil, nil, TILE, art.Sign)
			f.Name = key
			local z = f.ZIndex + 2
			local k = h / w
			local size = math.min(0.72, 0.34 / k) -- the emblem, as a share of the card's height
			badge(square(f, "Emblem", 0.035 + size * k / 2, 0.5, size, k, z), art, false, true)
			local x0 = 0.055 + size * k
			local tw = 0.965 - x0
			local roomy = h >= (if mark then 160 else 130)
			local bh = math.max(0.3, tapPx / h)
			local pass = kind == "Pass" and not mark
			local top, y = 0.95 - bh - 0.035, if not roomy and (pass or ShopConfig.CashPacks[key]) then 0.1 else 0.06
			local parts = { { "Title", art.Title, 1.4, 0.14 } }
			if mark then
				table.insert(parts, { "Mark", art.Mark, if roomy then 1 else 1.3 })
			end
			if roomy then
				table.insert(parts, { "Line", art.Line, if w * tw < 330 then 1.5 else 1.1, 0.1 })
			end
			local sum = 0
			for _, q in parts do
				sum += q[3]
			end
			local e = { Kind = kind, Def = def, Base = art.Line, Narrow = tw * w < 110 }
			for _, q in parts do
				local high = (top - y) * q[3] / sum
				sum -= q[3]
				if q[1] == "Mark" then
					local tall_ = high * 0.86
					local tagW = snug(if ShopConfig.CashPacks[key] then cashText(key) else q[2], tall_ * h, w, tw)
					local _, l = tag(f, { x0 + tagW / 2, y + high / 2, tagW, tall_ }, z, q[2])
					e.Mark = l
				else
					local l = Kit.text(f, { Name = q[1], Text = q[2], Rect = { x0 + tw / 2, y + high / 2, tw, high * 0.92 }, ZIndex = z, Stroke = q[4] })
					l.TextXAlignment = Enum.TextXAlignment.Left
					if q[1] == "Line" then
						e.Desc = l
					end
				end
				y += high
			end
			local bw = math.min(tw, math.max(3 * bh * h, 112) / w)
			priceButton(f, e, { x0 + bw / 2, 0.95 - bh / 2, bw, bh }, z)
			if ShopConfig.CashPacks[key] then
				e.Best = flag(f, "BEST VALUE", FLAG.Hot, z + 6, w, h)
			elseif pass then -- beside boosts that end: this one does not
				flag(f, "FOREVER", FLAG.Sky, z + 6, w, h)
			elseif kind == "Pass" then
				e.Check = UITheme.icon(f, "icon_check", { Name = "Owned", Size = UDim2.fromScale(0.2 * k, 0.2), Position = UDim2.fromScale(0.03 + 0.88 * size * k, 0.8), ZIndex = z + 4 })
				e.Check.Visible = false
			end
			tapCard(f, function()
				buy(e)
			end)
			return f
		end
	end

	-- A deal card: its name, what it is and the price at the left, what it holds at the right
	-- a medal: one thing the offer holds. it = { Pet | Wing | Icon, Text }; lean = its caption's step to the side (a side medal's caption leans
	-- away from the big one in front of it); k = the card's height / width, tallPx = its height in px
	local function medal(f, cx, cy, size, z, it, tone, lean, hero, k, tallPx)
		local m = square(f, "Medal", cx, cy, size, k, z)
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
			local mid, tall = if hero then 0.32 else 0.38, if hero then 1.25 else 1
			local vf = Kit.viewport(m, "Pet", { 0.5, mid, tall, tall }, 3)
			petShow(vf, it.Pet, it.Mut, 0.5 + (0.84 - mid) / tall)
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
		local text = it.Text or (if def then string.upper(def.Rarity) else "")
		local mpx = size * tallPx -- the medal in px: a small one's caption keeps its letters
		local ch = math.max(0.2, 16.5 / mpx)
		tag(m, { 0.5 + (lean or 0), 0.88 + ch / 2, math.max(if lean then 0.96 else 1.06, snug(text, ch * mpx, mpx, 9)), ch }, 4, text, if col then { UITheme.shade(col, 0.55), UITheme.shade(col, 0.15) } else nil)
		Kit.loop(m, 1.4 + size, { Position = UDim2.fromScale(cx, cy - 0.025) }, size)
		return m
	end
	local function dealCard(key)
		return function(r, rect, w, h)
			local art = ART[key]
			local def, kind = defOf(key)
			local k = h / w
			local f, layer = face(r, rect, art.Face, w, h, if art.Sign then nil else { SHOW_X, 0.4, 1.9 }, if art.Figure or art.Sign then nil else { { 0.5, 0.16, 0.2, 20 }, { 0.44, 0.8, 0.15, 250 }, { 0.975, 0.2, 0.13, 140 } }, nil, if art.Sign then TILE else nil, art.Sign)
			if art.Figure then
				Figures.Mount(layer, art.Figure, { W = w, H = h, X = SHOW_X, Y = 0.5, Size = 0.5, Left = 0.45, Tone = art.Face[2] })
			end
			f.Name = key
			UITheme.shine(f, { Alpha = 0.14, Time = 1.1, Every = 5.5 }) -- a light band crosses it now and then, as over glass
			local z = f.ZIndex + 2
			local mark = nil
			-- three medals, the middle one big and in front (TSR-02's overlapping badges); wide = the others stand under its spread wings
			local function trio(items, wide)
				local s = math.min(1, 0.36 / k) -- they stay in the right half of a short card
				local dx, y, side = 0.52 * k * s, 0.37, 0.48 * s
				if wide then
					dx, y, side = 0.54 * k * s, 0.6, 0.42 * s
				end
				medal(f, SHOW_X - dx, y, side, z, items[1], art.Face[2], -0.08, nil, k, h)
				medal(f, SHOW_X + dx, y, side, z, items[3], art.Face[2], 0.08, nil, k, h)
				medal(f, SHOW_X, 0.45, (if wide then 0.62 else 0.68) * s, z + 1, items[2], art.Face[2], nil, true, k, h)
			end
			local b = ShopConfig.Bundles[key]
			local wing = Kit.Num("WingTier", 1) + 1 -- a bundle's wings: the next pair
			local wingText = "TIER " .. wing .. (if narrow then "" else " WINGS")
			if key == "StarterBundle" then
				trio({ { Wing = wing, Text = wingText }, { Pet = b.Pet, Text = string.upper(PetsConfig.Get(b.Pet).Rarity) .. " PET" }, { Icon = ART[b.Cash].Icon, Text = cashText(b.Cash) } }, true)
			elseif key == "ExplorerBundle" then
				trio({ { Icon = ART[b.Cash].Icon, Text = cashText(b.Cash) }, { Wing = wing, Text = wingText }, { Icon = "icon_wingpower", Text = "2x, 1 HOUR" } })
			elseif key == "MultiPet" then
				-- three pets one landing in Thunder Spire can offer together
				trio({ { Pet = "ThunderOwl" }, { Pet = "StormDragon", Bare = true }, { Pet = "LightningGriffin", Bare = true } })
			else -- one big emblem, winged unless signs stand behind it, over its stat pills
				local pills = if key == "VIP" then { art.Mark, "+1 PEN SPACE" } elseif key == "ServerSkyEvent" then { "15 MINUTES", "WHOLE SERVER" } elseif ShopConfig.CashPacks[key] then { cashText(key) } else { art.Mark }
				local under = #pills > 1 and 0.23 * w < 90 -- too narrow for two side by side
				badge(square(f, "Emblem", SHOW_X, if under then 0.31 else 0.37, math.min(if under then 0.5 else 0.6, (if art.Sign then 0.4 else 0.215) / k), k, z), art, not art.Sign, art.Sign)
				for i, text in pills do
					local _, l = tag(f, if under then { SHOW_X, 0.67 + 0.17 * (i - 1), 0.4, 0.14 } else { SHOW_X + (i - (#pills + 1) / 2) * 0.25, 0.79, if #pills > 1 then 0.23 else 0.3, 0.13 }, z + 1, text)
					mark = if ShopConfig.CashPacks[key] then l else nil
				end
			end
			if kind == "Pass" or DEAL_FLAG[key] then
				flag(f, DEAL_FLAG[key] or "FOREVER", if kind == "Pass" then FLAG.Sky else FLAG.Hot, z + 6, w, h)
			end
			local bh = math.max(0.22, tapPx / h)
			local top = 0.95 - bh
			local small = k > 0.5
			local tw = if small then (if key == "VIP" or ShopConfig.CashPacks[key] or art.Sign then 0.46 else 0.41) else 0.43 -- three medals need more room
			local big = tw * w / UITheme.wide(art.Title, 1) -- its letters in px when the name fills one line; what it is stands smaller under it
			local less = math.max(0.7 * math.min(big, (if small then 0.19 else 0.24) * h), if narrow then 15 else 12.5)
			local title = Kit.text(f, { Name = "Title", Text = art.Title, Rect = { 0.03 + tw / 2, if small then 0.21 else 0.25, tw, math.min(if small then 0.19 else 0.24, 1.15 * big / h) }, ZIndex = z + 2, Stroke = 0.15 })
			title:SetAttribute("SculptGlow", true)
			title.TextXAlignment = Enum.TextXAlignment.Left
			local from = if small then 0.32 else 0.38
			local room = top - 0.03 - from
			local desc = Kit.text(f, { Name = "Desc", Text = art.Line, Rect = { 0.03 + tw / 2, from + room / 2, tw, math.min(room, 1.08 * less * math.ceil(1.12 * UITheme.wide(art.Line, less) / (tw * w)) / h) }, ZIndex = z + 2, Stroke = 0.12 })
			desc.TextXAlignment = Enum.TextXAlignment.Left
			local e = { Kind = kind, Def = def, Desc = desc, Base = art.Line, Mark = mark }
			local bw = math.clamp(112 / w, 0.28, 0.43)
			priceButton(f, e, { 0.03 + bw / 2, 0.95 - bh / 2, bw, bh }, z + 2)
			if ShopConfig.CashPacks[key] then
				e.Best = flag(f, "BEST VALUE", FLAG.Hot, z + 6, w, h)
			end
			tapCard(f, function()
				buy(e)
			end)
			return f
		end
	end

	-- A tall card (TSR-03's pass card): the emblem, the title, the stat pill and, when there is room, the line, over the
	-- price button. winged = the emblem wears wings (the passes); the others have their sign in rows.
	local function tallCard(key, winged)
		if key == TRAIN then
			return trainCard(tallCard, winged)
		end
		return function(r, rect, w, h)
			local art = ART[key]
			local def, kind = defOf(key)
			local bh = math.max(0.16, tapPx / h)
			local top = 0.955 - bh -- the price button's top edge
			local a = 0.04
			local span = top - 0.03 - a
			local roomy = top * h >= 200 -- px above the button: under this the line goes
			local more = if key == "VIP" and not roomy then "+1 PEN SPACE" else nil -- its line says so where there is room
			local S = if roomy then { 0.46, 0.15, 0.15, 0.24 } elseif more then { 0.36, 0.21, 0.215 } else { 0.5, 0.24, 0.26 }
			local eh = S[1] * span
			local f = if winged then face(r, rect, art.Face, w, h, { 0.5, a + eh / 2, 1.15 }, { { 0.12, 0.1, 0.13, 30 }, { 0.9, 0.56, 0.11, 200 } })
				else face(r, rect, art.Face, w, h, nil, nil, nil, TILE, art.Sign)
			f.Name = key
			local z = f.ZIndex + 2
			badge(square(f, "Emblem", 0.5, a + eh / 2, eh * 0.9, h / w, z), art, winged, not winged)
			local y = a + eh
			Kit.text(f, { Name = "Title", Text = art.Title, Rect = { 0.5, y + S[2] * span / 2, 0.92, S[2] * span * 0.92 }, ZIndex = z + 1, Stroke = 0.14 })
			y += S[2] * span
			local _, mark = tag(f, { 0.5, y + S[3] * span / 2, snug("ON 00:00", S[3] * span * 0.86 * h, w, 0.86), S[3] * span * 0.86 }, z + 1, art.Mark)
			y += S[3] * span
			if more then
				tag(f, { 0.5, y + S[3] * span / 2, 0.9, S[3] * span * 0.86 }, z + 1, more)
			end
			local words = nil
			if roomy then
				words = Kit.text(f, { Name = "Line", Text = art.Line, Rect = { 0.5, y + S[4] * span / 2, 0.9, S[4] * span * 0.9 }, ZIndex = z + 1, Stroke = 0.1 })
			end
			local check = nil
			if kind == "Pass" then
				check = UITheme.icon(f, "icon_check", { Name = "Owned", Size = UDim2.fromScale(0.16 * h / w, 0.16), Position = UDim2.fromScale(0.88, 0.1), ZIndex = z + 4 })
				check.Visible = false
				if not winged then -- among the boosts that end: this one does not
					flag(f, "FOREVER", FLAG.Sky, z + 6, w, h)
				end
			end
			local e = { Kind = kind, Def = def, Desc = words, Base = art.Line, Check = check, Mark = mark }
			priceButton(f, e, { 0.5, 0.955 - bh / 2, 0.86, bh }, z + 1)
			tapCard(f, function()
				buy(e)
			end)
			return f
		end
	end
	-- a bundle of passes (TSR-03's Hatch Bundle): its passes listed at the left, their emblems and the title at the right
	local function wideCard(key)
		return function(r, rect, w, h)
			local art = ART[key]
			local def, kind = defOf(key)
			local passes = ShopConfig.Bundles[key].Passes
			local bh = math.max(0.16, tapPx / h)
			local top = 0.955 - bh
			local k = h / w
			local f = face(r, rect, art.Face, w, h, { 0.75, 0.36, 1.15 }, { { 0.55, 0.12, 0.13, 30 }, { 0.95, 0.62, 0.11, 200 } })
			f.Name = key
			local z = f.ZIndex + 2
			local items = {}
			for i, pass in passes do
				items[i] = { ART[pass].Icon, ART[pass].Title }
			end
			contents(f, { 0.28, (0.06 + top) / 2 - 0.01, 0.5, top - 0.1 }, items, w, h, z, narrow)
			local s = math.min(0.5 * top, 0.25 / k)
			for i, pass in passes do
				badge(square(f, "Emblem" .. i, 0.77 + (i - (#passes + 1) / 2) * 0.82 * s * k, 0.09 + s / 2, s, k, z + i), ART[pass], false)
			end
			Kit.text(f, { Name = "Title", Text = art.Title, Rect = { 0.765, 0.09 + s + (top - 0.09 - s) / 2, 0.42, math.min(0.26 * top, top - 0.11 - s) }, ZIndex = z + 5, Stroke = 0.14 })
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
	end

	heading(SECTIONS[1])
	do
		local function free(list)
			local out = {}
			for _, key in list do
				if defOf(key) and (key ~= "TrainBoost15" or trained()) and not owned(if key == TRAIN then trainPass() else key) and barOf(key) == nil then
					table.insert(out, key)
				end
			end
			return out
		end
		local deals, small = free(DEALS), free(SMALL)
		if #deals == 0 then -- he owns them all
			table.insert(deals, table.remove(small, table.find(small, "ServerSkyEvent") or 1))
		end
		local release = defOf(RELEASE) and PetsConfig.Get(ShopConfig.Bundles[RELEASE].Pet)
		line("Release", tall(0.44, 4.1), { { 0.645, if release then releaseCard else dealCard(table.remove(deals, 1)) }, { 0.31, smallCard(small[1]), smallCard(small[2]) } }, nil, true)
		row("ReleaseFoot", 0.03 * H)
		if EggCard.Shown() then -- right under the limited pet (owner, 2026-12-27: "make it so that the limited capybara is on the top"; docs/WINTER_EGG.md)
			local px = tall(0.46, 3.75)
			EggCard.Mount(row("WinterEgg", px), { 0.5, 0.5, 1 - 2 * GAP, 0.94 }, (1 - 2 * GAP) * W, 0.94 * px, { Bag = bag, IsCurrent = api.IsCurrent, TapPx = tapPx, Body = body, Dims = d })
		end
		local px = tall(0.4, 3.7)
		if #deals == 3 then
			line("Deals", px, { { 0.53, dealCard(deals[1]) }, { 0.44, dealCard(deals[2]) } })
			table.remove(deals, 1)
			table.remove(deals, 1)
		end
		if #deals == 2 then
			line("Featured", px, { { 0.49, dealCard(deals[1]) }, { 0.2, tallCard(deals[2], true) }, { 0.265, smallCard(small[3]), smallCard(small[4]) } })
		elseif #deals == 1 then
			line("Featured", px, { { 0.31, smallCard(small[3]), smallCard(small[4]) }, { 0.645, dealCard(deals[1]) } })
		end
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
	reveal.Boosts = {}
	-- one column for each key that is on sale: { { weight, maker, key or two keys, ... } } -> line's cols. A key that is not on sale leaves its place
	-- to its neighbours
	local function cols(list)
		local out = {}
		for _, c in list do
			local col = { c[1] }
			for i = 3, #c do
				if defOf(c[i]) then
					table.insert(col, c[2](c[i], c[2] == smallCard))
				end
			end
			if #col > 1 then
				table.insert(out, col)
			end
		end
		return out
	end
	local flat, high = tall(0.27, 2.6), tall(0.42, 3.7)
	line("Cash", tall(0.44, 5.3), cols({ { 1.5, dealCard, "CashPackHuge" }, { 1.05, smallCard, "CashPack", "CashPackBig" }, { 1.1, smallCard, "SaveAllThree", "ServerSkyEvent" } }), "Boosts")
	line("Boosts", high, cols({ { 1, tallCard, if trained() then "TrainBoost15" else TRAIN }, { 1, tallCard, "LuckPotion15" }, { 1, tallCard, "MoneyBoost15" }, { 1.75, dealCard, "PartyBoost" } }), "Boosts")
	local early = #rest

	------------------------------------------------------------------------------------------------ passes
	local collection = {} -- the collection bar's fill and count, set in refresh
	heading(SECTIONS[3], function(r)
		local cnt = Kit.text(r, { Name = "Count", Text = "", Rect = { 0.75, 0.5, 0.17, 0.5 }, ZIndex = r.ZIndex + 1, Stroke = 0.1 })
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
	reveal.Passes = {}
	local both = passCards[1] == "DoubleBundle"
	local first = {}
	for i = 1, #passCards - 4 do -- the first row: the best deal and tall cards; the other four side by side under it
		local key = passCards[i]
		first[i] = { if i == 1 then 1.75 else 1, if i > 1 then tallCard(key, true) elseif both then wideCard(key) else dealCard(key) }
	end
	line("Passes", high, first, "Passes")
	local second = {}
	for i = math.max(#passCards - 3, 1), #passCards do
		table.insert(second, { 1, smallCard(passCards[i], true) })
	end
	line("Passes2", flat, second, "Passes")
	row("Foot", 0.05 * H)

	------------------------------------------------------------------------------------------------ cards come in
	-- the first time a section's top passes 80 % of the window, its cards come in one after another
	local function popSection(key)
		if shown[key] or not reveal[key] then
			return
		end
		shown[key] = os.clock()
		for i in reveal[key] do
			enter(key, i)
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
				text, kind, off, note = "UNAVAILABLE", "Slate", true, "Not available for you right now"
				if e.Narrow then
					text, note = "N/A", nil
				end
			else
				text = ROBUX .. " " .. UITheme.fmt(priceCache[e.Kind .. ":" .. def.Id] or def.PriceRobux)
				if def.Id == 0 then -- not on the site yet
					kind, off = "Slate", true
				end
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
				count += if owned(if key == TRAIN then trainPass() else key) then 1 else 0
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
	-- the Release Bundle stands at once, then one card a frame; the passes wait until the window stands.
	-- All of it at once held the picture for 0.2 s on every opening (2026-12-23)
	task.spawn(function()
		for i, make in rest do
			task.wait(if i == early + 1 and not (type(args) == "table" and args.Section) then 0.4 else 0)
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
