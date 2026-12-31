--!strict
-- ShopConfig (FROZEN CONTRACT, Wave 0): GDD section 3 Game Passes + Developer Products, Stardust upgrades.
-- Id = 0 means "not created on the Roblox site yet": MonetizationServer skips it and the UI shows the button disabled
-- with the fallback price. Real ids are a Morning Human Check (create passes/products in Creator Hub, paste ids here).
-- Displayed Robux prices are fetched live with MarketplaceService:GetProductInfoAsync; PriceRobux is fallback only.
-- RandomLuck = true marks items that change random pet odds or are rolled themselves (Paid Random Items policy: blocked server-side while
-- RandomItemsRestricted is true). MultiPet (more random rolls)
-- counts too. So does SaveAllThree: it sells pets of a rescue offer that the player sees only as silhouettes.
-- On = false takes an item out of the shop: no card and no purchase window. A receipt that still comes in is always honoured.
-- docs/SHOP_CHOICES.md is the owner's list of these items: what each is for and how to create it on the site.
local WingsConfig = require(script.Parent:WaitForChild("WingsConfig")) :: any

export type PassDef = { Key: string, Id: number, On: boolean, Name: string, PriceRobux: number, Desc: string, RandomLuck: boolean }
export type ProductDef = { Key: string, Id: number, On: boolean, Name: string, PriceRobux: number, Desc: string, RandomLuck: boolean }

local ShopConfig = {}

ShopConfig.Passes = {
	-- Fly & Save Pets: the pass saves all 3 pets of every landing's rescue offer (PassPerks.MultiPet.MaxPicks). While
	-- PetsConfig.RescueOffer is false it still adds its old 2 rolls a landing (PassPerks.MultiPet.ExtraPets).
	{ Key = "MultiPet", Id = 2134436201, On = true, Name = "Always Save All 3", PriceRobux = 399, Desc = "Rescue all 3 pets on every landing.", RandomLuck = true },
	{ Key = "VIP", Id = 2134414082, On = true, Name = "VIP", PriceRobux = 299, Desc = "1.5x Luck, +1 Pen Space, gold chat tag.", RandomLuck = true },
	{ Key = "DoubleStardust", Id = 2134851153, On = true, Name = "2x Money", PriceRobux = 249, Desc = "Doubles all the money you earn.", RandomLuck = false },
	{ Key = "DoubleWingPower", Id = 2134679534, On = true, Name = "2x Wing Power", PriceRobux = 199, Desc = "Doubles Wing Power from flying and training.", RandomLuck = false },
	{ Key = "AutoLaunch", Id = 2134809311, On = true, Name = "Auto-Launch", PriceRobux = 149, Desc = "Flies for you: launches, steers, picks a pet and starts again. The switch is on the launch screen.", RandomLuck = false },
	-- 2026-12-23 (owner: "Upgrade / add more gamepasses, purchases, or bundles that you think will be successful in the game")
	{ Key = "LuckyWings", Id = 2134727344, On = true, Name = "Lucky Wings", PriceRobux = 349, Desc = "2x Luck on every flight, forever.", RandomLuck = true },
	{ Key = "SkyMagnet", Id = 2134535717, On = true, Name = "Sky Magnet", PriceRobux = 199, Desc = "Catch rings and pickups from farther away, forever.", RandomLuck = false },
} :: { PassDef }

ShopConfig.Products = {
	{ Key = "LuckPotion15", Id = 3755204195, On = true, Name = "15-Min 2x Luck", PriceRobux = 49, Desc = "2x Luck for 15 minutes.", RandomLuck = true },
	{ Key = "StarterBundle", Id = 3755204227, On = true, Name = "Starter Bundle", PriceRobux = 79, Desc = "A Mythic pet, your next wings and a Cash Pack. One per player.", RandomLuck = false },
	{ Key = "ServerSkyEvent", Id = 3755204262, On = true, Name = "Server Sky Event (15m)", PriceRobux = 99, Desc = "Starts a random Major Sky Event for everyone in this server.", RandomLuck = true },
	-- Fly & Save Pets: bought on the landing's choice bar (or just after, to call back the pets that ran away). A
	-- receipt that finds no rescue to apply to is kept as a credit (profile SaveAllCredits) for the next landing.
	{ Key = "SaveAllThree", Id = 3755204285, On = true, Name = "Save All 3", PriceRobux = 19, Desc = "Rescue all 3 pets on this landing", RandomLuck = true },
	-- Day 22 (owner: "more gamepasses that are one time things such as 20k cash, 2x training, 2x Luck"): one-time boosts,
	-- bought again any time. 2x Luck is LuckPotion15 above. What each pays: CashPacks, TrainBoost and MoneyBoost below.
	{ Key = "CashPack", Id = 3755204094, On = true, Name = "Cash Pack", PriceRobux = 29, Desc = "Money right now: 20K in the first section, more the farther you have flown.", RandomLuck = false },
	{ Key = "CashPackBig", Id = 3755204331, On = true, Name = "Big Cash Pack", PriceRobux = 99, Desc = "Five Cash Packs in one.", RandomLuck = false },
	{ Key = "CashPackHuge", Id = 3755204359, On = true, Name = "Giant Cash Pack", PriceRobux = 249, Desc = "Fifteen Cash Packs in one.", RandomLuck = false },
	{ Key = "TrainBoost15", Id = 3755204392, On = true, Name = "15-Min 2x Training", PriceRobux = 49, Desc = "Double Wing Power from training for 15 minutes.", RandomLuck = false },
	{ Key = "MoneyBoost15", Id = 3755204424, On = true, Name = "15-Min 2x Money", PriceRobux = 49, Desc = "Double money for 15 minutes.", RandomLuck = false },
	-- 2026-12-23: what each bundle holds and who may buy it: ShopConfig.Bundles below. One of each per player
	{ Key = "ReleaseBundle", Id = 3755204451, On = true, Name = "Release Bundle", PriceRobux = 499, Desc = "Angel Capybara, one of only 1,000, with a Big Cash Pack and 2 hours of 2x Training. It earns 250% of your best other pet, and your other pets earn 25% more. One per player.", RandomLuck = false },
	{ Key = "ExplorerBundle", Id = 3755204481, On = true, Name = "Explorer Bundle", PriceRobux = 199, Desc = "Your next wings, a Big Cash Pack and 1 hour of 2x Training. One per player.", RandomLuck = false },
	{ Key = "DoubleBundle", Id = 3755204504, On = true, Name = "2x Bundle", PriceRobux = 349, Desc = "2x Money and 2x Wing Power, forever.", RandomLuck = false },
	-- both timed boosts for everybody in the server, the buyer too
	{ Key = "PartyBoost", Id = 3755204536, On = true, Name = "Party Boost", PriceRobux = 149, Desc = "2x Money and 2x Training for everyone in this server for 15 minutes.", RandomLuck = false },
	-- The Winter Egg (EventsConfig.WinterEgg, docs/WINTER_EGG.md): for sale only while Frostfall runs, on its own card (UI/EggCard)
	{ Key = "WinterEgg1", Id = 3755204568, On = true, Name = "Winter Egg", PriceRobux = 79, Desc = "One Winter Egg: 45% Rime Wolf, 28% Frost Owl, 16% Krampus Ram, 8% Frozen Hydra, 2.7% Blizzard Titan, 0.3% Aurora Wyrm.", RandomLuck = true },
	{ Key = "WinterEgg3", Id = 3755204598, On = true, Name = "3 Winter Eggs", PriceRobux = 199, Desc = "Three Winter Eggs. Each: 45% Rime Wolf, 28% Frost Owl, 16% Krampus Ram, 8% Frozen Hydra, 2.7% Blizzard Titan, 0.3% Aurora Wyrm.", RandomLuck = true },
	{ Key = "WinterEgg10", Id = 3755204620, On = true, Name = "10 Winter Eggs", PriceRobux = 599, Desc = "Ten Winter Eggs. Each: 45% Rime Wolf, 28% Frost Owl, 16% Krampus Ram, 8% Frozen Hydra, 2.7% Blizzard Titan, 0.3% Aurora Wyrm.", RandomLuck = true },
	-- sold only in the window for time away (OfflineServer.Double), not on the Shop's page
	{ Key = "DoubleOffline", Id = 3755204659, On = true, Name = "2x Time-Away Bonus", PriceRobux = 49, Desc = "Doubles what you earned while you were away.", RandomLuck = false },
} :: { ProductDef }

-- Pass perks (read by LuckMath / HubServer / PetGachaServer)
ShopConfig.PassPerks = {
	-- MaxPicks: pets saved from a rescue offer. ExtraPets: the old +2 rolls, read only while PetsConfig.RescueOffer is
	-- false; delete it with that flag.
	MultiPet = { MaxPicks = 3, ExtraPets = 2 },
	VIP = { LuckAdd = 0.5, Pedestals = 1 }, -- 2026-12-23: +25% until then, too little beside the other passes for its price
	DoubleStardust = { StardustMult = 2 },
	DoubleWingPower = { WingPowerMult = 2 },
	AutoLaunch = {}, -- the switch: FlightServer onAutoFly, FlightClient Auto.Set
	LuckyWings = { LuckAdd = 1.0 },
	SkyMagnet = { Reach = 9 }, -- studs added to the radius a ring or a pickup counts from: twice as far for a pickup, half as far again for a ring
}
ShopConfig.LuckPotion = { LuckAdd = 1.0, Seconds = 15 * 60 }
-- Day 22 one-time boosts (MonetizationServer GRANTS; the Shop shows the same numbers).
-- CashPacks: a gift def for EventsConfig.Gift(def, BestZone, PenPerSec): BaseStardust x the best section's gift multiplier, so
-- a pack is 20K for a new player, or PenMinutes of what the pen earns now if that is more. 2026-12-23: the pen minutes are new:
-- from the ninth section on a pack was worth less than a second of a full pen (tools/playtest_sim.py). Every bigger pack is
-- the smallest one a whole number of times, and cheaper for it.
ShopConfig.CashPacks = {
	CashPack = { BaseStardust = 20000, PenMinutes = 5 },
	CashPackBig = { BaseStardust = 100000, PenMinutes = 25 },
	CashPackHuge = { BaseStardust = 300000, PenMinutes = 75 },
}
-- TrainBoost: x Mult on Flap Training's Wing Power (HubServer trainRate: the tick and every flap) until the saved
-- TrainBoostExpiresUnix; it multiplies with the 2x Wing Power pass.
ShopConfig.TrainBoost = { Mult = 2, Seconds = 15 * 60 }
-- MoneyBoost: the Pass, owned until the saved MoneyBoostExpiresUnix (MonetizationServer.HasPass), so every place that
-- doubles money for the pass doubles it for the boost. It never stacks with the pass; pass owners are not sold it.
ShopConfig.MoneyBoost = { Pass = "DoubleStardust", Seconds = 15 * 60 }

-- Bundles, one of each per player (the profile's Bundles[key] = 1, or its number out of a limited Stock). What one holds:
--   Pet = a species   Wings = the next pair above the player's best   Cash = a CashPacks key   TrainSeconds = 2x Training
--   Passes = these passes, for ever
-- and who may buy it: BelowWings = only below this wing tier; Returning = from the second visit on; Stock = how many there
-- are in the whole game (owner, 2026-12-23: "make a exclusive bundle on release that only has a limited amount of a certain pet").
ShopConfig.Bundles = {
	StarterBundle = { Pet = "ZephyrDragonfly", Wings = true, Cash = "CashPack", BelowWings = 4 },
	ExplorerBundle = { Wings = true, Cash = "CashPackBig", TrainSeconds = 60 * 60, Returning = true },
	ReleaseBundle = { Pet = "AngelCapybara", Cash = "CashPackBig", TrainSeconds = 2 * 60 * 60, Stock = 1000 },
	DoubleBundle = { Passes = { "DoubleStardust", "DoubleWingPower" } },
} :: { [string]: any }

-- Why this player cannot buy a bundle now, or nil. The Shop shows its card by this and the server refuses the sale by it,
-- each with its own facts: Bundles (the profile's), WingTier, Returning, OwnsPass(key), Left (nil = the stock is not known).
function ShopConfig.BundleBar(key: string, p: any): string?
	local b = ShopConfig.Bundles[key]
	if p.Bundles[key] then
		return "Owned"
	elseif (b.BelowWings and p.WingTier >= b.BelowWings) or (b.Wings and p.WingTier >= #WingsConfig.List) then
		return "Outgrown"
	elseif b.Returning and not p.Returning then
		return "Later"
	elseif b.Stock and not p.Left then
		return "Unread"
	elseif b.Stock and p.Left <= 0 then
		return "SoldOut"
	end
	for _, pass in b.Passes or {} do
		if p.OwnsPass(pass) then
			return "HasPart"
		end
	end
	return nil
end

-- Stardust upgrades (Day 11): five ladders bought one level at a time from anywhere with HubAction "BuyLevel", payload
-- { Key }. Saved in Levels[Key]. Values[1] = level 0 (nothing bought), Values[n + 1] = level n, Costs[n] = price of level n.
--   Training  Wing Power a second while Flap Training (x the wings' multiplier)
--   Income    multiplies everything the pen earns
--   Luck      additive luck
--   Bag       pets the bag holds
--   Space     pen spaces on top of the section rewards
-- tools/playtest_sim.py plays these numbers; run it after every change.
export type LadderDef = { Key: string, Name: string, Icon: string, Values: { number }, Costs: { number }, Shown: { number }? }
ShopConfig.Ladders = {
	-- the first one a new player is offered is Pet Money: he has a pet in his pen before he ever trains (2026-12-29)
	-- the names say what a player gets, in words a child of eight knows (2026-12-29); the keys stay as they are in saves and remotes
	{ Key = "Training", Name = "Faster Training", Icon = "icon_wingpower",
		Values = { 1, 2, 4, 8, 16, 32, 64, 110, 180, 290, 460, 740, 1200, 1900, 3000, 4800 },
		Costs = { 400, 600, 2500, 10000, 45000, 200000, 900000, 4e6, 18e6, 80e6, 360e6, 1.6e9, 7e9, 32e9, 140e9 } },
	{ Key = "Income", Name = "Pet Money", Icon = "icon_cash",
		Values = { 1, 1.2, 1.45, 1.75, 2.1, 2.5, 3, 3.5, 4.1, 4.8, 5.6, 6.5, 7.5, 8.7, 10, 12 },
		Costs = { 150, 1600, 6500, 28000, 120000, 500000, 2.2e6, 9e6, 40e6, 170e6, 750e6, 3.2e9, 14e9, 60e9, 250e9 } },
	{ Key = "Luck", Name = "More Luck", Icon = "icon_luck",
		Values = { 0, 0.1, 0.2, 0.35, 0.5, 0.7, 0.9, 1.1, 1.3, 1.5, 1.7, 1.9, 2.2, 2.5 },
		Shown = { 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 18, 20 }, -- the times number players read (LuckMath.ShownLuck); the odds use Values
		Costs = { 1000, 5000, 25000, 120000, 600000, 3e6, 15e6, 75e6, 375e6, 1.8e9, 9e9, 45e9, 220e9 } },
	{ Key = "Bag", Name = "Bigger Bag", Icon = "icon_pets",
		Values = { 50, 75, 100, 150, 200, 300 },
		Costs = { 2000, 15000, 150000, 1.5e6, 15e6 } },
	{ Key = "Space", Name = "Bigger Pen", Icon = "icon_pedestal",
		Values = { 0, 1 },
		Costs = { 20000 } },
} :: { LadderDef }
ShopConfig.LadderByKey = {} :: { [string]: LadderDef }
for _, l in ShopConfig.Ladders do
	ShopConfig.LadderByKey[l.Key] = l
end

-- levels = the profile's Levels map. Returns the value now, the level, and the next level's price and value (nil at the top).
function ShopConfig.LadderValue(key: string, levels: any): (number, number, number?, number?)
	local l = ShopConfig.LadderByKey[key]
	local n = if type(levels) == "table" then tonumber(levels[key]) or 0 else 0
	n = math.clamp(math.floor(n), 0, #l.Costs)
	return l.Values[n + 1], n, l.Costs[n + 1], l.Values[n + 2]
end

-- The Sky Tree is one path (owner, 2026-12-29: "make it more streamlined similar to the other games ... players no matter the age could
-- immediatly understand what to buy"): of all five ladders only the cheapest next level is for sale, here, on the pen's sign and on the offer
-- card alike. Returns its ladder's key, that level, its price, the value now and then; nil when everything is bought. penFull = the pen has
-- its last space already, so Pen Space is left out.
function ShopConfig.NextUpgrade(levels: any, penFull: boolean?): (string?, number, number, number, number)
	local key: string?, level, cost, now, after = nil, 0, math.huge, 0, 0
	for _, l in ShopConfig.Ladders do
		local v, n, c, nv = ShopConfig.LadderValue(l.Key, levels)
		if c and c < cost and not (l.Key == "Space" and penFull) then
			key, level, cost, now, after = l.Key, n + 1, c, v, nv :: number
		end
	end
	return key, level, cost, now, after
end

-- the next n upgrades in the order they will be for sale, NextUpgrade's first (the Sky Tree's "Then", 2026-12-31); fewer at the end of the path
function ShopConfig.UpNext(levels: any, penFull: boolean?, n: number): { { Key: string, Level: number, Cost: number, Now: number, After: number } }
	local at, out = if type(levels) == "table" then table.clone(levels) else {}, {}
	for _ = 1, n do
		local key, level, cost, now, after = ShopConfig.NextUpgrade(at, penFull)
		if not key then
			break
		end
		table.insert(out, { Key = key, Level = level, Cost = cost, Now = now, After = after })
		at[key] = level
	end
	return out
end

-- the Lucky Charm's times number for a value of its ladder; between two levels (a count-up) the lower one's
function ShopConfig.CharmX(v: number): number
	local l, x = ShopConfig.LadderByKey.Luck, 1
	for i, at in l.Values do
		if v >= at - 1e-6 then
			x = (l.Shown :: { number })[i]
		end
	end
	return x
end

-- a ladder value as the player reads it: "x8", "x1.45", "150", "+1"
function ShopConfig.LadderText(key: string, v: number): string
	if key == "Luck" then
		return "x" .. ShopConfig.CharmX(v)
	elseif key == "Bag" then
		return tostring(v)
	elseif key == "Space" then
		return "+" .. v
	elseif v < 1000 then
		return "x" .. string.gsub(string.format("%.2f", v), "%.?0+$", "")
	end
	return "x" .. string.gsub(string.format("%.1f", v / 1000), "%.0$", "") .. "K"
end

-- Flap Training (HubAction "Flap", at the pinwheel in front of the own pen). Day 19, "Gust Rush" (owner: "more rewarding
-- instead of a skill bar"): no meter, no timing and no grades. Every flap the server accepts pays FlapPay; FlapRate a
-- second is the most it accepts, on its own clock (HubServer actions.Flap), so holding the button is as good as
-- mashing it. GaugeFlaps flaps fill the GUST gauge: a Mega Gust, MegaPay on top; every JackpotEvery-th Mega Gust of a
-- visit is a Jackpot Gust, JackpotPay more. All pay is in seconds of the AFK training rate, times the Lift: +LiftPer
-- for every LiftStep flaps in a row, up to LiftMax; ComboGap seconds without a flap end the row.
-- The ceiling (frozen at 6 x AFK; ShopConfig.TrainCeiling, gate0 checks it). In any T seconds the server accepts at most
-- FlapRate x (T + FlapSlack) + 1 flaps, whatever the client sends. A visit of n flaps holds floor(n / GaugeFlaps) Mega
-- Gusts, so its flaps pay at most n x LiftMax x (FlapPay + MegaPay / GaugeFlaps + JackpotPay / (GaugeFlaps x
-- JackpotEvery)) seconds. With the tick's 1 a second, a visit pays at most
--   1 + 3 x 2 x (0.5 + 4 / 15 + 5 / 75)  =  1 + 3 + 1.6 + 0.4  =  6 x AFK a second,
-- plus once the 1 + FlapRate x FlapSlack = 1.9 flaps of slack: 3.2 seconds of AFK pay, however long the visit.
ShopConfig.Training = {
	FlapRate = 3, -- paid flaps a second
	FlapSlack = 0.3, -- seconds a flap may come early (network jitter, a lag spike); it shifts flaps, it never adds a rate
	FlapPay = 0.5,
	GaugeFlaps = 15,
	MegaPay = 4,
	JackpotEvery = 5,
	JackpotPay = 5,
	LiftStep = 5,
	LiftPer = 0.1,
	LiftMax = 2,
	ComboGap = 3,
	Names = { "Still Air", "Breeze", "Gust", "Updraft", "Thermal", "Crosswind", "Gale", "Squall", "Jet Stream", "Cyclone",
		"Tempest", "Monsoon", "Typhoon", "Hurricane", "Solar Wind", "Star Wind" }, -- Training level 0..15
	-- Day 15: the training pinwheel's two blade colours at each level (Snipe's dummy changes with every upgrade); from
	-- NeonFrom up the blades glow
	Blades = {
		{ Color3.fromRGB(245, 245, 250), Color3.fromRGB(185, 195, 215) }, { Color3.fromRGB(140, 235, 190), Color3.fromRGB(250, 255, 252) },
		{ Color3.fromRGB(110, 195, 255), Color3.fromRGB(250, 252, 255) }, { Color3.fromRGB(60, 205, 195), Color3.fromRGB(225, 255, 250) },
		{ Color3.fromRGB(255, 155, 60), Color3.fromRGB(255, 220, 90) }, { Color3.fromRGB(150, 225, 60), Color3.fromRGB(60, 185, 105) },
		{ Color3.fromRGB(70, 125, 255), Color3.fromRGB(150, 200, 255) }, { Color3.fromRGB(150, 100, 255), Color3.fromRGB(215, 185, 255) },
		{ Color3.fromRGB(50, 225, 255), Color3.fromRGB(25, 115, 215) }, { Color3.fromRGB(25, 165, 155), Color3.fromRGB(250, 250, 255) },
		{ Color3.fromRGB(170, 70, 230), Color3.fromRGB(255, 120, 215) }, { Color3.fromRGB(40, 60, 150), Color3.fromRGB(90, 200, 255) },
		{ Color3.fromRGB(255, 90, 170), Color3.fromRGB(255, 205, 90) }, { Color3.fromRGB(235, 50, 60), Color3.fromRGB(255, 170, 60) },
		{ Color3.fromRGB(255, 200, 40), Color3.fromRGB(255, 120, 30) }, { Color3.fromRGB(255, 255, 255), Color3.fromRGB(125, 95, 255) },
	},
	NeonFrom = 13,
}

function ShopConfig.TrainLift(streak: number): number
	local T = ShopConfig.Training
	return math.min(T.LiftMax, 1 + T.LiftPer * math.floor(streak / T.LiftStep))
end

-- the most Flap Training pays a second at full Lift, in AFK rates: the tick, the flaps, the Mega and the Jackpot Gusts
function ShopConfig.TrainCeiling(): number
	local T = ShopConfig.Training
	return 1 + T.FlapRate * T.LiftMax * (T.FlapPay + T.MegaPay / T.GaugeFlaps + T.JackpotPay / (T.GaugeFlaps * T.JackpotEvery))
end

ShopConfig.ById = {} :: { [number]: any }
for _, p in ShopConfig.Products do
	if p.Id ~= 0 then
		ShopConfig.ById[p.Id] = p
	end
end

return ShopConfig
