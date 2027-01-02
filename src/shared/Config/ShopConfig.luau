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
	{ Key = "MultiPet", Id = 2134436201, On = true, Name = "Always Save All 3", PriceRobux = 199, Desc = "Rescue all 3 pets on every landing.", RandomLuck = true },
	{ Key = "VIP", Id = 2134414082, On = true, Name = "VIP", PriceRobux = 129, Desc = "1.5x Luck, +1 Pen Space, gold chat tag.", RandomLuck = true },
	{ Key = "DoubleStardust", Id = 2134851153, On = true, Name = "2x Final Money", PriceRobux = 129, Desc = "Doubles all the money you earn, forever.", RandomLuck = false },
	-- the training passes, one after the other (owner, 2027-01-01: "A popular gamepass is a really cheap 2x training that becomes 4x training
	-- thats a little mroe expensive until like 16x training that works to get people through the door ... start with 9 robux"): TrainPasses
	{ Key = "DoubleWingPower", Id = 2134679534, On = true, Name = "2x Final Training", PriceRobux = 9, Desc = "Doubles your multiplier in the training, forever.", RandomLuck = false },
	{ Key = "Training4", Id = 2136057627, On = true, Name = "4x Final Training", PriceRobux = 29, Desc = "Your multiplier in the training, 4x as big, forever.", RandomLuck = false },
	{ Key = "Training8", Id = 2136325100, On = true, Name = "8x Final Training", PriceRobux = 79, Desc = "Your multiplier in the training, 8x as big, forever.", RandomLuck = false },
	{ Key = "Training16", Id = 2136388727, On = true, Name = "16x Final Training", PriceRobux = 149, Desc = "Your multiplier in the training, 16x as big, forever.", RandomLuck = false },
	{ Key = "AutoLaunch", Id = 2134809311, On = true, Name = "Auto-Launch", PriceRobux = 59, Desc = "Flies for you: launches, steers, picks a pet and starts again. The switch is on the launch screen.", RandomLuck = false },
	-- 2026-12-23 (owner: "Upgrade / add more gamepasses, purchases, or bundles that you think will be successful in the game")
	{ Key = "LuckyWings", Id = 2134727344, On = true, Name = "2x Final Luck", PriceRobux = 149, Desc = "2x Luck on every flight, forever.", RandomLuck = true },
	{ Key = "SkyMagnet", Id = 2134535717, On = true, Name = "Sky Magnet", PriceRobux = 59, Desc = "Catch rings and pickups from farther away, forever.", RandomLuck = true }, -- (the rings are luck since 2027-01-01),
} :: { PassDef }

-- Roblox counts every pass as bought by the one who made it: with all of them on, his own playtest of 1 January 2027 was far too easy ("i got golden
-- tesla eel in my first ever run", "I literally skipped the first 2"). false = he plays as everybody does; true = he has them all
ShopConfig.MakerHasPasses = false

ShopConfig.Products = {
	{ Key = "LuckPotion15", Id = 3755204195, On = true, Name = "15-Min 2x Luck", PriceRobux = 19, Desc = "2x Luck for 15 minutes.", RandomLuck = true },
	{ Key = "StarterBundle", Id = 3755204227, On = true, Name = "Starter Bundle", PriceRobux = 49, Desc = "A Mythic pet, your next wings and a Cash Pack. One per player.", RandomLuck = false },
	{ Key = "ServerSkyEvent", Id = 3755204262, On = true, Name = "Server Sky Event (15m)", PriceRobux = 49, Desc = "Starts a random Major Sky Event for everyone in this server.", RandomLuck = true },
	-- Fly & Save Pets: bought on the landing's choice bar (or just after, to call back the pets that ran away). A
	-- receipt that finds no rescue to apply to is kept as a credit (profile SaveAllCredits) for the next landing.
	{ Key = "SaveAllThree", Id = 3755204285, On = true, Name = "Save All 3", PriceRobux = 9, Desc = "Rescue all 3 pets on this landing", RandomLuck = true },
	-- Day 22 (owner: "more gamepasses that are one time things such as 20k cash, 2x training, 2x Luck"): one-time boosts,
	-- bought again any time. 2x Luck is LuckPotion15 above. What each pays: CashPacks, TrainBoost and MoneyBoost below.
	{ Key = "CashPack", Id = 3755204094, On = true, Name = "Cash Pack", PriceRobux = 15, Desc = "Money right now: 20K in the first section, more the farther you have flown.", RandomLuck = false },
	{ Key = "CashPackBig", Id = 3755204331, On = true, Name = "Big Cash Pack", PriceRobux = 49, Desc = "Five Cash Packs in one.", RandomLuck = false },
	{ Key = "CashPackHuge", Id = 3755204359, On = true, Name = "Giant Cash Pack", PriceRobux = 119, Desc = "Fifteen Cash Packs in one.", RandomLuck = false },
	{ Key = "TrainBoost15", Id = 3755204392, On = true, Name = "15-Min 2x Training", PriceRobux = 9, Desc = "Doubles your multiplier in the training for 15 minutes.", RandomLuck = false },
	{ Key = "MoneyBoost15", Id = 3755204424, On = true, Name = "15-Min 2x Money", PriceRobux = 19, Desc = "Double money for 15 minutes.", RandomLuck = false },
	-- 2026-12-23: what each bundle holds and who may buy it: ShopConfig.Bundles below. One of each per player
	{ Key = "ReleaseBundle", Id = 3755204451, On = true, Name = "Release Bundle", PriceRobux = 249, Desc = "Angel Capybara, one of only 1,000, with a Big Cash Pack and 2 hours of 2x Training. It earns 400% of what your best other pet earns, and your other pets earn 25% more. One per player.", RandomLuck = false },
	{ Key = "ExplorerBundle", Id = 3755204481, On = true, Name = "Explorer Bundle", PriceRobux = 99, Desc = "Your next wings, a Big Cash Pack and 1 hour of 2x Training. One per player.", RandomLuck = false },
	{ Key = "DoubleBundle", Id = 3755204504, On = true, Name = "2x Final Bundle", PriceRobux = 199, Desc = "2x Final Money and 2x Final Luck, forever.", RandomLuck = true },
	-- both timed boosts for everybody in the server, the buyer too
	{ Key = "PartyBoost", Id = 3755204536, On = true, Name = "Party Boost", PriceRobux = 59, Desc = "2x Money and 2x Training for everyone in this server for 15 minutes.", RandomLuck = false },
	-- The Winter Egg (EventsConfig.WinterEgg, docs/WINTER_EGG.md): for sale only while Frostfall runs, on its own card (UI/EggCard)
	{ Key = "WinterEgg1", Id = 3755204568, On = true, Name = "Winter Egg", PriceRobux = 39, Desc = "One Winter Egg: 45% Rime Wolf, 28% Frost Owl, 16% Krampus Ram, 8% Frozen Hydra, 2.7% Blizzard Titan, 0.3% Aurora Wyrm.", RandomLuck = true },
	{ Key = "WinterEgg3", Id = 3755204598, On = true, Name = "3 Winter Eggs", PriceRobux = 99, Desc = "Three Winter Eggs. Each: 45% Rime Wolf, 28% Frost Owl, 16% Krampus Ram, 8% Frozen Hydra, 2.7% Blizzard Titan, 0.3% Aurora Wyrm.", RandomLuck = true },
	{ Key = "WinterEgg10", Id = 3755204620, On = true, Name = "10 Winter Eggs", PriceRobux = 299, Desc = "Ten Winter Eggs. Each: 45% Rime Wolf, 28% Frost Owl, 16% Krampus Ram, 8% Frozen Hydra, 2.7% Blizzard Titan, 0.3% Aurora Wyrm.", RandomLuck = true },
	-- Frostfall's potion for Robux (owner, 2027-01-01: "Let users buy an olympus potion too instead of having the cash bundle there"); they add up
	{ Key = "OlympusPotion", Id = 3758114780, On = true, Name = "Olympus Potion", PriceRobux = 99, Desc = "Your next rescue: a pet with 1,000x luck.", RandomLuck = true },
	-- sold only in the window for time away (OfflineServer.Double), not on the Shop's page
	{ Key = "DoubleOffline", Id = 3755204659, On = true, Name = "2x Time-Away Bonus", PriceRobux = 19, Desc = "Doubles what you earned while you were away.", RandomLuck = false },
} :: { ProductDef }

-- Pass perks (read by LuckMath / HubServer / PetGachaServer)
ShopConfig.PassPerks = {
	-- MaxPicks: pets saved from a rescue offer. ExtraPets: the old +2 rolls, read only while PetsConfig.RescueOffer is
	-- false; delete it with that flag.
	MultiPet = { MaxPicks = 3, ExtraPets = 2 },
	VIP = { LuckAdd = 0.5, Pedestals = 1 }, -- 2026-12-23: +25% until then, too little beside the other passes for its price
	DoubleStardust = { StardustMult = 2 },
	AutoLaunch = {}, -- the switch: FlightServer onAutoFly, FlightClient Auto.Set
	LuckyWings = { LuckAdd = 1.0 },
	SkyMagnet = { Reach = 9 }, -- studs added to the radius a ring or a pickup counts from: twice as far for a pickup, half as far again for a ring
}
-- The training passes: the best one he owns counts. The Shop sells only the next one. They and the TrainBoost multiply what the training pays and
-- nothing else (owner, 2027-01-01: "2x training shouldnt be 2x wing power but 2x multiplier in the training minigame"): player attribute TrainX
ShopConfig.TrainPasses = { { Key = "DoubleWingPower", Mult = 2 }, { Key = "Training4", Mult = 4 }, { Key = "Training8", Mult = 8 }, { Key = "Training16", Mult = 16 } }
function ShopConfig.TrainTimes(owns: (string) -> boolean): number
	local best = 1
	for _, p in ShopConfig.TrainPasses do
		best = if owns(p.Key) then math.max(best, p.Mult) else best
	end
	return best
end
-- the next one to sell: the first above the best he owns; nil with the last
function ShopConfig.NextTrainPass(owns: (string) -> boolean): string?
	local best = ShopConfig.TrainTimes(owns)
	for _, p in ShopConfig.TrainPasses do
		if p.Mult > best then
			return p.Key
		end
	end
	return nil
end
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
-- TrainBoost: x Mult on the multiplier of Flap Training (HubServer trainX: the tick and every flap) until the saved
-- TrainBoostExpiresUnix; it multiplies with the training pass.
ShopConfig.TrainBoost = { Mult = 2, Seconds = 15 * 60 }
-- MoneyBoost: the Pass, owned until the saved MoneyBoostExpiresUnix (MonetizationServer.HasPass), so every place that
-- doubles money for the pass doubles it for the boost. It never stacks with the pass; pass owners are not sold it.
ShopConfig.MoneyBoost = { Pass = "DoubleStardust", Seconds = 15 * 60 }

-- The boosts he owns and may pause (owner, 2027-01-01: "Make it so that clicking on a effect pauses it, only works for non event
-- consumables"), by their save field. A paused one's own field reads 0, as if he had none, so no reader has to know of it; what is left
-- (seconds, or landings) waits in data.PausedBoosts under the same name.
ShopConfig.Pausable = { TrainBoostExpiresUnix = true, MoneyBoostExpiresUnix = true, PotionLuckExpiresUnix = true, SaveAllCredits = true }

-- n seconds more of a boost (after the one that runs), or n landings more of Save All 3; a paused one gets them on top of its rest.
-- Returns the save field that changed, for the snapshot.
function ShopConfig.AddBoost(data: any, key: string, n: number, now: number): string
	local paused = data.PausedBoosts
	if paused[key] then
		paused[key] += n
		return "PausedBoosts"
	end
	data[key] = (if key == "SaveAllCredits" then data[key] else math.max(now, data[key])) + n
	return key
end

-- Pauses a boost, or lets a paused one run on. False when there is nothing to do.
function ShopConfig.RunBoost(data: any, key: string, on: boolean, now: number): boolean
	local paused = data.PausedBoosts
	local rest = paused[key]
	if on then
		if rest then
			paused[key] = nil
			ShopConfig.AddBoost(data, key, rest, now)
		end
		return rest ~= nil
	end
	local left = if key == "SaveAllCredits" then data[key] else data[key] - now - 1 -- os.time counts whole seconds: quick clicks must not win any
	if rest or left <= 0 then
		return false
	end
	paused[key], data[key] = left, 0
	return true
end

-- Bundles, one of each per player (the profile's Bundles[key] = 1, or its number out of a limited Stock). What one holds:
--   Pet = a species   Wings = the next pair above the player's best   Cash = a CashPacks key   TrainSeconds = 2x Training
--   Passes = these passes, for ever
-- and who may buy it: BelowWings = only below this wing tier; Returning = from the second visit on; Stock = how many there
-- are in the whole game (owner, 2026-12-23: "make a exclusive bundle on release that only has a limited amount of a certain pet").
ShopConfig.Bundles = {
	StarterBundle = { Pet = "ZephyrDragonfly", Wings = true, Cash = "CashPack", BelowWings = 4 },
	ExplorerBundle = { Wings = true, Cash = "CashPackBig", TrainSeconds = 60 * 60, Returning = true },
	ReleaseBundle = { Pet = "AngelCapybara", Cash = "CashPackBig", TrainSeconds = 2 * 60 * 60, Stock = 1000 },
	DoubleBundle = { Passes = { "DoubleStardust", "LuckyWings" } },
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

-- The two upgrades for money beside the wings (owner, 2027-01-01: "The upgrades for the pen and skill tree are wayy too often. should scale
-- similar to the wings where its once in a while", "a way to differentiate them so that theyre both unique"), each level at about a third of the
-- next wings' price. Bought with HubAction "BuyLevel", payload { Key, Level }. Saved in Levels[Key]. Values[1] = level 0 (nothing bought),
-- Costs[n] = price of level n. Both values are times numbers, the ones he reads.
--   Income  the pen, bought at the pen, 8 levels, in the odd sections: multiplies everything it earns, a bigger bag (PenBag), one pen space more at
--           level PenSpaceAt
--   Luck    the Sky Tree, bought at the tree: his luck, one level for every section (owner, 2027-01-01: "8 upgrades is too low for the sky tree.
--           make it like around the amount of regions we have")
-- Old = the values of the steps before that day, to read older saves (ProfileManager; the tree's: what each step is worth on the new tree). tools/pace.py plays these numbers; run it after
-- every change.
local function third(tier: number, share: number?): number -- of what these wings cost, a round number
	local raw = WingsConfig.List[tier].Cost * (share or 0.35)
	local round = 10 ^ math.floor(math.log10(raw) - 1)
	return math.floor(raw / round + 0.5) * round
end
export type LadderDef = { Key: string, Name: string, Icon: string, Values: { number }, Costs: { number }, Old: { number } }
ShopConfig.Ladders = {
	{ Key = "Income", Name = "Better Pen", Icon = "icon_cash",
		Values = { 1, 1.5, 2.2, 3, 4, 5.5, 7.5, 9.5, 12 },
		Costs = { 150, third(4), third(6), third(8), third(10), third(12), third(14), third(16) },
		Old = { 1, 1.2, 1.45, 1.75, 2.1, 2.5, 3, 3.5, 4.1, 4.8, 5.6, 6.5, 7.5, 8.7, 10, 12 } },
	{ Key = "Luck", Name = "More Luck", Icon = "icon_luck",
		Values = { 1, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 18, 20, 25 },
		Costs = { third(2), third(3), third(4), third(5), third(6), third(7), third(8), third(9), third(10), third(11), third(12), third(13), third(14), third(15), third(16), third(16, 0.6) },
		Old = { 1, 1, 2, 2, 3, 3, 5, 7, 7, 10, 10, 14, 18, 25 } },
} :: { LadderDef }
ShopConfig.LadderByKey = {} :: { [string]: LadderDef }
for _, l in ShopConfig.Ladders do
	ShopConfig.LadderByKey[l.Key] = l
end
ShopConfig.PenSpaceAt = 3
-- pets the bag holds at a level of the pen
local BAG = { 50, 75, 100, 125, 150, 200, 250, 300, 350 }
function ShopConfig.PenBag(level: number): number
	return BAG[math.clamp(level, 0, #BAG - 1) + 1]
end

-- levels = the profile's Levels map. Returns the value now, the level, and the next level's price and value (nil at the top).
function ShopConfig.LadderValue(key: string, levels: any): (number, number, number?, number?)
	local l = ShopConfig.LadderByKey[key]
	local n = if type(levels) == "table" then tonumber(levels[key]) or 0 else 0
	n = math.clamp(math.floor(n), 0, #l.Costs)
	return l.Values[n + 1], n, l.Costs[n + 1], l.Values[n + 2]
end

-- a ladder value as the player reads it: "x8", "x1.5", "x10"
function ShopConfig.LadderText(_key: string, v: number): string
	return "x" .. string.format("%g", math.floor(v * 100 + 0.5) / 100)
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
