--!strict
-- ShopConfig (FROZEN CONTRACT, Wave 0): GDD section 3 Game Passes + Developer Products, Stardust upgrades.
-- Id = 0 means "not created on the Roblox site yet": MonetizationServer skips it and the UI shows the button disabled
-- with the fallback price. Real ids are a Morning Human Check (create passes/products in Creator Hub, paste ids here).
-- Displayed Robux prices are fetched live with MarketplaceService:GetProductInfoAsync; PriceRobux is fallback only.
-- RandomLuck = true marks items that change random pet odds (Paid Random Items policy: needs worded "Odds" button and
-- is blocked server-side while RandomItemsRestricted is true). MultiPet (more random rolls) and InstantOverdrive (Overdrive
-- adds luck) count too.

export type PassDef = { Key: string, Id: number, Name: string, PriceRobux: number, Desc: string, RandomLuck: boolean }
export type ProductDef = { Key: string, Id: number, Name: string, PriceRobux: number, Desc: string, RandomLuck: boolean }

local ShopConfig = {}

ShopConfig.Passes = {
	{ Key = "MultiPet", Id = 0, Name = "+2 Pet Drops", PriceRobux = 399, Desc = "Roll 3 pets every landing (4 after Section 5).", RandomLuck = true },
	{ Key = "VIP", Id = 0, Name = "VIP", PriceRobux = 299, Desc = "+25% Luck, +1 Pedestal, gold chat tag.", RandomLuck = true },
	{ Key = "DoubleStardust", Id = 0, Name = "2x Stardust", PriceRobux = 249, Desc = "Doubles all Stardust gains.", RandomLuck = false },
	{ Key = "DoubleWingPower", Id = 0, Name = "2x Wing Power", PriceRobux = 199, Desc = "Doubles Wing Power from flying and training.", RandomLuck = false },
	{ Key = "AutoLaunch", Id = 0, Name = "Auto-Launch & Fast Return", PriceRobux = 149, Desc = "Auto re-launch and skip the return delay.", RandomLuck = false },
} :: { PassDef }

ShopConfig.Products = {
	{ Key = "InstantOverdrive", Id = 0, Name = "Instant 100% Overdrive", PriceRobux = 29, Desc = "Fill the Overdrive bar to READY now.", RandomLuck = true },
	{ Key = "LuckPotion15", Id = 0, Name = "15-Min +100% Luck Potion", PriceRobux = 49, Desc = "+100% Luck for 15 minutes.", RandomLuck = true },
	{ Key = "StarterBundle", Id = 0, Name = "Starter Bundle", PriceRobux = 79, Desc = "Wing Tier 2 + a Rare pet + 15 min Luck Potion.", RandomLuck = true },
	{ Key = "ServerSkyEvent", Id = 0, Name = "Server Sky Event (15m)", PriceRobux = 99, Desc = "Starts a random Major Sky Event for everyone in this server.", RandomLuck = true },
} :: { ProductDef }

-- Pass perks (read by LuckMath / HubServer / PetGachaServer)
ShopConfig.PassPerks = {
	MultiPet = { ExtraPets = 2 },
	VIP = { LuckAdd = 0.25, Pedestals = 1 },
	DoubleStardust = { StardustMult = 2 },
	DoubleWingPower = { WingPowerMult = 2 },
	AutoLaunch = {},
}
ShopConfig.LuckPotion = { LuckAdd = 1.0, Seconds = 15 * 60 }

-- Stardust upgrades: HubAction "BuyUpgrade", payload { Upgrade = "BagCapacity" | "Pedestals" } (one purchase each in V1).
ShopConfig.Upgrades = {
	BagCapacity = { Cost = 5000, Value = 100 }, -- 50 -> 100 bag slots
	Pedestals = { Cost = 20000, Add = 1 }, -- +1 pedestal (GDD "+2 Stardust/VIP": 1 from Stardust + 1 from VIP)
}

-- Stardust Eggs (HubAction "BuyEgg", payload { ZoneId = n }): one roll from LuckMath.GetZoneTable(ZoneId, luck).
-- Needs ClaimedMilestones[ZoneId] (zone reached once). Hub egg stands: Workspace.HubIsland.EggStands.Egg_<ZoneId>.
ShopConfig.Eggs = {
	{ ZoneId = 1, Cost = 150 },
	{ ZoneId = 2, Cost = 1200 },
	{ ZoneId = 3, Cost = 8000 },
	{ ZoneId = 4, Cost = 50000 },
	{ ZoneId = 5, Cost = 300000 },
	{ ZoneId = 6, Cost = 1500000 },
}

ShopConfig.ById = {} :: { [number]: any }
for _, p in ShopConfig.Products do
	if p.Id ~= 0 then
		ShopConfig.ById[p.Id] = p
	end
end

return ShopConfig
