--!strict
-- ShopConfig (FROZEN CONTRACT, Wave 0): GDD section 3 Game Passes + Developer Products, Stardust upgrades.
-- Id = 0 means "not created on the Roblox site yet": MonetizationServer skips it and the UI shows the button disabled
-- with the fallback price. Real ids are a Morning Human Check (create passes/products in Creator Hub, paste ids here).
-- Displayed Robux prices are fetched live with MarketplaceService:GetProductInfoAsync; PriceRobux is fallback only.
-- RandomLuck = true marks items that change random pet odds (Paid Random Items policy: blocked server-side while
-- RandomItemsRestricted is true; the worded "Odds" button and the Drop Odds page were removed on Day 18 at the owner's
-- request, so check the policy's odds-disclosure rule before any of these gets a real Id). MultiPet (more random rolls) and InstantOverdrive (Overdrive
-- adds luck) count too. So does SaveAllThree: it sells pets of a rescue offer that the player sees only as silhouettes.

export type PassDef = { Key: string, Id: number, Name: string, PriceRobux: number, Desc: string, RandomLuck: boolean }
export type ProductDef = { Key: string, Id: number, Name: string, PriceRobux: number, Desc: string, RandomLuck: boolean }

local ShopConfig = {}

ShopConfig.Passes = {
	-- Fly & Save Pets: the pass saves all 3 pets of every landing's rescue offer (PassPerks.MultiPet.MaxPicks). While
	-- PetsConfig.RescueOffer is false it still adds its old 2 rolls a landing (PassPerks.MultiPet.ExtraPets).
	{ Key = "MultiPet", Id = 0, Name = "Always Save All 3", PriceRobux = 399, Desc = "Rescue all 3 pets on every landing.", RandomLuck = true },
	{ Key = "VIP", Id = 0, Name = "VIP", PriceRobux = 299, Desc = "+25% Luck, +1 Pen Space, gold chat tag.", RandomLuck = true },
	{ Key = "DoubleStardust", Id = 0, Name = "2x Money", PriceRobux = 249, Desc = "Doubles all the money you earn.", RandomLuck = false },
	{ Key = "DoubleWingPower", Id = 0, Name = "2x Wing Power", PriceRobux = 199, Desc = "Doubles Wing Power from flying and training.", RandomLuck = false },
	{ Key = "AutoLaunch", Id = 0, Name = "Auto-Launch & Fast Return", PriceRobux = 149, Desc = "Auto re-launch and skip the return delay.", RandomLuck = false },
} :: { PassDef }

ShopConfig.Products = {
	{ Key = "InstantOverdrive", Id = 0, Name = "Instant 100% Overdrive", PriceRobux = 29, Desc = "Fill the Overdrive bar to READY now.", RandomLuck = true },
	{ Key = "LuckPotion15", Id = 0, Name = "15-Min +100% Luck Potion", PriceRobux = 49, Desc = "+100% Luck for 15 minutes.", RandomLuck = true },
	{ Key = "StarterBundle", Id = 0, Name = "Starter Bundle", PriceRobux = 79, Desc = "Wing Tier 2 + a Rare pet + 15 min Luck Potion.", RandomLuck = true },
	{ Key = "ServerSkyEvent", Id = 0, Name = "Server Sky Event (15m)", PriceRobux = 99, Desc = "Starts a random Major Sky Event for everyone in this server.", RandomLuck = true },
	-- Fly & Save Pets: bought on the landing's choice bar (or just after, to call back the pets that ran away). A
	-- receipt that finds no rescue to apply to is kept as a credit (profile SaveAllCredits) for the next landing.
	{ Key = "SaveAllThree", Id = 0, Name = "Save All 3", PriceRobux = 19, Desc = "Rescue all 3 pets on this landing", RandomLuck = true },
	-- Day 22 (owner: "more gamepasses that are one time things such as 20k cash, 2x training, 2x Luck"): one-time boosts,
	-- bought again any time. 2x Luck is LuckPotion15 above. What each pays: CashPacks, TrainBoost and MoneyBoost below.
	{ Key = "CashPack", Id = 0, Name = "Cash Pack", PriceRobux = 29, Desc = "Money right now: 20K in the first section, more the further you have flown.", RandomLuck = false },
	{ Key = "CashPackBig", Id = 0, Name = "Big Cash Pack", PriceRobux = 99, Desc = "Five Cash Packs in one.", RandomLuck = false },
	{ Key = "TrainBoost15", Id = 0, Name = "15-Min 2x Training", PriceRobux = 49, Desc = "Double Wing Power from Flap Training for 15 minutes.", RandomLuck = false },
	{ Key = "MoneyBoost15", Id = 0, Name = "15-Min 2x Money", PriceRobux = 49, Desc = "Double money for 15 minutes.", RandomLuck = false },
} :: { ProductDef }

-- Pass perks (read by LuckMath / HubServer / PetGachaServer)
ShopConfig.PassPerks = {
	-- MaxPicks: pets saved from a rescue offer. ExtraPets: the old +2 rolls, read only while PetsConfig.RescueOffer is
	-- false; delete it with that flag.
	MultiPet = { MaxPicks = 3, ExtraPets = 2 },
	VIP = { LuckAdd = 0.25, Pedestals = 1 },
	DoubleStardust = { StardustMult = 2 },
	DoubleWingPower = { WingPowerMult = 2 },
	AutoLaunch = {},
}
ShopConfig.LuckPotion = { LuckAdd = 1.0, Seconds = 15 * 60 }
-- Day 22 one-time boosts (MonetizationServer GRANTS; the Shop shows the same numbers).
-- CashPacks: a gift def for EventsConfig.Gift(def, BestZone, 0): BaseStardust x the best section's gift multiplier, so a
-- pack is 20K for a new player and stays worth buying later. The 2x Money pass does not double it (bought, not earned).
ShopConfig.CashPacks = {
	CashPack = { BaseStardust = 20000, PenMinutes = 0 },
	CashPackBig = { BaseStardust = 100000, PenMinutes = 0 },
}
-- TrainBoost: x Mult on Flap Training's Wing Power (HubServer trainRate: the tick and every flap) until the saved
-- TrainBoostExpiresUnix; it multiplies with the 2x Wing Power pass.
ShopConfig.TrainBoost = { Mult = 2, Seconds = 15 * 60 }
-- MoneyBoost: the Pass, owned until the saved MoneyBoostExpiresUnix (MonetizationServer.HasPass), so every place that
-- doubles money for the pass doubles it for the boost. It never stacks with the pass; pass owners are not sold it.
ShopConfig.MoneyBoost = { Pass = "DoubleStardust", Seconds = 15 * 60 }

-- Stardust upgrades (Day 11): five ladders bought one level at a time from anywhere with HubAction "BuyLevel", payload
-- { Key }. Saved in Levels[Key]. Values[1] = level 0 (nothing bought), Values[n + 1] = level n, Costs[n] = price of level n.
--   Training  Wing Power a second while Flap Training (x the wings' multiplier)
--   Income    multiplies everything the pen earns
--   Luck      additive luck
--   Bag       pets the bag holds
--   Space     pen spaces on top of the section rewards
-- tools/playtest_sim.py plays these numbers; run it after every change.
export type LadderDef = { Key: string, Name: string, Icon: string, Values: { number }, Costs: { number } }
ShopConfig.Ladders = {
	-- Wing Workshop (design 2026-12-19): the key stays "Training" in saves and remotes; players read the ladder as Tailwind
	{ Key = "Training", Name = "Tailwind", Icon = "icon_wingpower",
		Values = { 1, 2, 4, 8, 16, 32, 64, 110, 180, 290, 460, 740, 1200, 1900, 3000, 4800 },
		Costs = { 150, 600, 2500, 9000, 32000, 110000, 380000, 1.1e6, 2.8e6, 7e6, 17e6, 42e6, 100e6, 240e6, 600e6 } },
	{ Key = "Income", Name = "Pen Income", Icon = "icon_cash",
		Values = { 1, 1.2, 1.45, 1.75, 2.1, 2.5, 3, 3.5, 4.1, 4.8, 5.6, 6.5, 7.5, 8.7, 10, 12 },
		Costs = { 400, 1600, 6000, 22000, 75000, 260000, 800000, 2e6, 5e6, 12.5e6, 30e6, 75e6, 180e6, 450e6, 1.1e9 } },
	{ Key = "Luck", Name = "Lucky Charm", Icon = "icon_luck",
		Values = { 0, 0.1, 0.2, 0.35, 0.5, 0.7, 0.9, 1.1, 1.3, 1.5, 1.7, 1.9, 2.2, 2.5 },
		Costs = { 1000, 5000, 25000, 110000, 450000, 1.5e6, 4e6, 10e6, 25e6, 60e6, 150e6, 360e6, 900e6 } },
	{ Key = "Bag", Name = "Bag Size", Icon = "icon_pets",
		Values = { 50, 75, 100, 150, 200, 300 },
		Costs = { 2000, 15000, 150000, 1.5e6, 15e6 } },
	{ Key = "Space", Name = "Pen Space", Icon = "icon_pedestal",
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

-- a ladder value as the player reads it: "x8", "x1.45", "+35%", "150", "+1"
function ShopConfig.LadderText(key: string, v: number): string
	if key == "Luck" then
		return string.format("+%d%%", math.floor(v * 100 + 0.5))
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
