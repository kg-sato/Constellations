--!strict
-- EventsConfig (FROZEN CONTRACT, Wave 0): 3-min Reachable Surge, 15-30 min Major Sky Events, Creator Rewards 480s/660s
-- personal boosts, Daily Streak, Island Chests, Rested Bonus, Salute. GDD sections 2 + 6.
local IS_STUDIO = game:GetService("RunService"):IsStudio()

local EventsConfig = {}

-- Reachable Surge: every CycleSeconds the server picks a zone players can reach (1..min(best zone of players)+1, at most the last zone)
-- and boosts it for ActiveSeconds: landings in that zone get +LuckAdd additive luck and x StardustMult flight Stardust.
EventsConfig.Surge = { CycleSeconds = 180, ActiveSeconds = 60, LuckAdd = 0.5, StardustMult = 2, Ref = "REF-171" }

-- Major Sky Events: one every 15..30 min, lasting DurationSeconds. While active: +LuckAdd luck for everyone and each rolled
-- pet has ModifierRollChance to get the event mutation (PetsConfig.Mutations[Id]; Frost: one of its Mods, by Share).
-- Frost is Boreas, Frostfall's half-hour visit (EventsConfig.Frost below): never drawn (Weight 0), EventServer starts it by the clock.
EventsConfig.MajorIntervalMin = 15 * 60
EventsConfig.MajorIntervalMax = 30 * 60
EventsConfig.MajorDurationSeconds = 180
EventsConfig.ModifierRollChance = 0.30 -- owner, 2026-12-23: "increase odds for other mutations" (was 0.20)
EventsConfig.Major = {
	{ Id = "Frost", Name = "BOREAS", Mult = 25, LuckAdd = 0, Color = Color3.fromRGB(110, 205, 255), Weight = 0,
		Mods = { { Id = "Borealis", Share = 0.05 }, { Id = "Blizzard", Share = 0.25 }, { Id = "Flurry", Share = 0.7 } } },
	{ Id = "Solar", Name = "SOLAR FLARE", Mult = 6, LuckAdd = 0.25, Sky = "REF-022", Shader = "REF-164", Color = Color3.fromRGB(255, 170, 40), Weight = 50 },
	{ Id = "Storm", Name = "ZEUS STORM", Mult = 12, LuckAdd = 0.40, Sky = "REF-023", Shader = "REF-165", Color = Color3.fromRGB(60, 220, 255), Weight = 35 },
	{ Id = "Eclipse", Name = "ECLIPSE", Mult = 30, LuckAdd = 0.60, Sky = "REF-024", Shader = "REF-166", Color = Color3.fromRGB(140, 60, 220), Weight = 15 },
}

-- FROSTFALL, the limited event (owner, 2026-12-24: "a 2 week limited event with rewards", one of them "something similar to
-- the heavenly potion in sols rng which dramatically boosts the games luck", and "a event that occurs every 30 min because of
-- the LTM"; docs/FROSTFALL.md). For Days days from StartUnix, Boreas, the winged god of the north wind, comes to every server at
-- every full and half hour (UTC) and stays ActiveSeconds. A flight that starts or lands while he is there pays Snowflakes
-- (PerRun, PerClaim more for each ring or pickup up to MaxClaims, at most MaxPerVisit a visit) and can give one of his three
-- modifiers. Every visit brings one free gift, and the Snowflakes buy the Rewards. They are never sold for Robux: the potion
-- and the two that freeze are random items.
EventsConfig.Frost = {
	Name = "FROSTFALL",
	StartUnix = 0, -- 0 = on release day, by itself (owner, 2026-12-24; FrostServer); or a date as Unix time in UTC seconds
	Days = 14,
	CycleSeconds = 1800, ActiveSeconds = 300,
	Snow = { PerRun = 10, PerClaim = 1, MaxClaims = 10, MaxPerVisit = 150, Gift = 25 },
	LuckMult = 1000, -- the Olympus Potion: the next rescue holds one pet rolled with this many times the section's true odds
	Rewards = { -- HubAction "FrostBuy" { Id, Uid = the pet to freeze }. Once = "Season", "Visit" or "Ever": how often it can be had.
		-- Boost = the save's clock that Minutes are added to. Pass = the pass whose owners have it always
		{ Id = "Olympus", Name = "Olympus Potion", Price = 300 },
		{ Id = "Mammoth", Name = "Frost Mammoth", Price = 1500, Pet = "FrostMammoth", Once = "Season" },
		{ Id = "Leopard", Name = "Snow Leopard", Price = 750, Pet = "SnowLeopard", Once = "Season" },
		{ Id = "Frozen", Name = "Frozen Pet", Price = 100 }, -- a pet of the best section, always with one of the three modifiers
		{ Id = "Freeze", Name = "Freeze a Pet", Price = 250 }, -- a pet of his own without a modifier gets one of the three for good
		{ Id = "Trail", Name = "Snow Trail", Price = 200, Once = "Ever" }, -- snow off his wings (client/Flight/WorkshopFx); HubAction "FrostTrail" { On } switches it
		{ Id = "Money", Name = "2x Money", Price = 80, Boost = "MoneyBoostExpiresUnix", Minutes = 20, Once = "Visit", Pass = "DoubleStardust" },
		{ Id = "Training", Name = "2x Training", Price = 80, Boost = "TrainBoostExpiresUnix", Minutes = 20, Once = "Visit" },
		{ Id = "Luck", Name = "2x Luck", Price = 40, Boost = "PotionLuckExpiresUnix", Minutes = 10, Once = "Visit" },
		{ Id = "SaveAll", Name = "Save All 3", Price = 50, Once = "Visit", Pass = "MultiPet" },
	},
}

-- Where Frostfall stands at the UTC second `now`: the server asks with os.time(), a client with workspace:GetServerTimeNow(), and
-- both get the same answer. Cycle numbers the half hours. start: another StartUnix (gate0). The workspace attribute FrostStart
-- is the second of the release (FrostServer), nil before it. In Studio the event always runs,
-- and the workspace attribute FrostShift (seconds) moves its clock.
function EventsConfig.FrostState(now: number, start: number?): { Live: boolean, Cycle: number, Active: boolean, StartsAt: number, EndsAt: number, NextAt: number, SeasonEnds: number }
	local F = EventsConfig.Frost
	local from, shift = start or (if F.StartUnix > 0 then F.StartUnix else tonumber(workspace:GetAttribute("FrostStart")) or 0), 0
	if IS_STUDIO and not start then
		from = if from > 0 then from else now - now % 86400
		shift = tonumber(workspace:GetAttribute("FrostShift")) or 0
	end
	local cycle = math.floor((now + shift) / F.CycleSeconds)
	local starts, seasonEnds = cycle * F.CycleSeconds - shift, from + F.Days * 86400
	local live = from > 0 and now >= from and now < seasonEnds
	return {
		Live = live, Cycle = cycle, Active = live and now < starts + F.ActiveSeconds,
		StartsAt = starts, EndsAt = starts + F.ActiveSeconds, NextAt = starts + F.CycleSeconds, SeasonEnds = seasonEnds,
	}
end

-- Whether a player had a reward as often as it can be had. bought = the save's FrostBought[reward.Id], state = FrostState.
function EventsConfig.FrostHad(reward: any, bought: any, state: any): boolean
	local at, F = tonumber(bought) or 0, EventsConfig.Frost
	return (reward.Once == "Visit" and at == state.Cycle)
		or (reward.Once == "Season" and at >= math.floor((state.SeasonEnds - F.Days * 86400) / F.CycleSeconds))
		or (reward.Once == "Ever" and at > 0)
end

-- Creator Rewards curve: personal "Lucky Gust" boosts at these session seconds (GDD 6A: minute 7-8 and minute 11).
EventsConfig.PersonalBoosts = {
	{ AtSeconds = 480, LuckAdd = 0.5, DurationSeconds = 90, Name = "LUCKY GUST" },
	{ AtSeconds = 660, LuckAdd = 0.75, DurationSeconds = 90, Name = "STARFALL BOOST" },
}

-- Daily Streak: 7 days, claim window resets after GraceHours. Luck starts on CLAIM (never on join).
EventsConfig.Daily = {
	GraceHours = 48,
	CooldownHours = 20,
	Rewards = {
		{ Day = 1, BaseStardust = 150, PenMinutes = 5, LuckAdd = 0.10, LuckMinutes = 15 },
		{ Day = 2, BaseStardust = 400, PenMinutes = 8, LuckAdd = 0.10, LuckMinutes = 15 },
		{ Day = 3, BaseStardust = 1000, PenMinutes = 12, LuckAdd = 0.15, LuckMinutes = 20 },
		{ Day = 4, BaseStardust = 2000, PenMinutes = 16, LuckAdd = 0.15, LuckMinutes = 20 },
		{ Day = 5, BaseStardust = 3500, PenMinutes = 20, LuckAdd = 0.20, LuckMinutes = 25 },
		{ Day = 6, BaseStardust = 6000, PenMinutes = 30, LuckAdd = 0.25, LuckMinutes = 30 },
		{ Day = 7, BaseStardust = 15000, PenMinutes = 60, LuckAdd = 0.50, LuckMinutes = 30, PetSpeciesId = "GoldenRobin" },
	},
}

-- Day 12 playtime gifts (HubAction "ClaimPlaytime", payload { Index = n } or {} for every ready one): a gift opens after
-- At minutes in this server visit; leaving starts the row again (nothing saved, so nothing to farm by rejoining).
-- Kind: Stardust (EventsConfig.Gift: BaseStardust or PenMinutes of pen income), Potion (the Shop's luck potion for
-- Minutes), Money / Train (the Shop's 2x Money / 2x Training boost for Minutes; a 2x Money pass owner gets the gift's
-- BaseStardust / PenMinutes as money instead, the pass already doubles), Pet (EventsConfig.GiftPet: a real pet of the
-- gift's Rarity from the best section, the one its card shows).
-- Day 25 (owner: the gifts "look too generic, offer actually real pets instead of just the icon aswell as other better
-- rewards"): four real pets, rarer as the hour goes (they were Rare+ / Epic+ / Legendary+ rolls), fewer and bigger cash
-- gifts (about the same money in all), 2x Money and 2x Training boosts; the two 2x Luck gifts of Day 22 stay.
EventsConfig.Playtime = {
	-- PenMinutes kept small (robot day12a: 2 / 3 / 5 minutes of pen paid 7K / 158K / 4.3M and sped up a start the
	-- Day 11 roadblock report already calls too fast); the row pays about 13 minutes of pen income in an hour
	{ At = 1, Kind = "Stardust", BaseStardust = 250, PenMinutes = 1 },
	{ At = 3, Kind = "Potion", Minutes = 2 },
	{ At = 5, Kind = "Pet", Rarity = "Legendary" }, -- owner 2026-12-19: Legendary at 5, Mythic at 16, then up a rung each
	{ At = 8, Kind = "Money", Minutes = 5, BaseStardust = 1000, PenMinutes = 5 },
	{ At = 12, Kind = "Stardust", BaseStardust = 3000, PenMinutes = 2.5 },
	{ At = 16, Kind = "Pet", Rarity = "Mythic" },
	{ At = 20, Kind = "Train", Minutes = 10 },
	{ At = 25, Kind = "Stardust", BaseStardust = 9000, PenMinutes = 3.5 },
	{ At = 30, Kind = "Pet", Rarity = "Sacred" },
	{ At = 40, Kind = "Stardust", BaseStardust = 30000, PenMinutes = 6 },
	{ At = 50, Kind = "Potion", Minutes = 10 },
	{ At = 60, Kind = "Pet", Rarity = "Divine" },
}

-- The pet a Pet gift gives: a species of the gift's Rarity from the best section, else the nearest section below it,
-- else the nearest above it; a rarer one only when no section has that rarity. Never a section's chase pet, never the
-- starter pet everyone already has. Sacred and Divine live only in sections 9-12, so an early player's 30 and 60
-- minute gifts come from there. The card shows this pet turning and HubServer grants the same one. nil only if no
-- section has such a pet.
function EventsConfig.GiftPet(def: any, bestZone: number): string?
	local Pets = require(script.Parent:WaitForChild("PetsConfig")) :: any
	local want = Pets.Rarities[def.Rarity].Tier
	local best, top = math.max(1, math.floor(tonumber(bestZone) or 1)), 0
	for _, p in Pets.List do
		top = math.max(top, p.Section)
	end
	local order = {}
	for zone = best, 1, -1 do
		table.insert(order, zone)
	end
	for zone = best + 1, top do
		table.insert(order, zone)
	end
	for _, exact in { true, false } do -- the gift's own rarity from the nearest section first, a rarer one only if none
		for _, zone in order do
			local pick, tier = nil, math.huge
			for _, p in Pets.List do
				local t = Pets.Rarities[p.Rarity].Tier
				if p.Section == zone and (if exact then t == want else t > want) and t < tier and p.Id ~= Pets.StarterPet
					and Pets.NeededForIndexClear(p) then
					pick, tier = p.Id, t
				end
			end
			if pick then
				return pick
			end
		end
	end
	return nil
end

-- Island Chests (HubAction "ClaimChest", payload { Chest = "1h" | "6h" | "24h" }), claimable anywhere in the hub.
-- PotionMinutes: 2x Luck (the Shop's luck potion) on top of the money.
EventsConfig.Chests = {
	["1h"] = { CooldownSeconds = 3600, BaseStardust = 60, PenMinutes = 3, PotionMinutes = 1 },
	["6h"] = { CooldownSeconds = 6 * 3600, BaseStardust = 250, PenMinutes = 10, PotionMinutes = 2 },
	["24h"] = { CooldownSeconds = 24 * 3600, BaseStardust = 800, PenMinutes = 30, PotionMinutes = 4 },
}
-- Day 18: a row for every section (10-16 continue x 2.5, about 1.5 x PetsConfig.SectionIncome as 6-9 are): with nine
-- rows a best section past 9 was paid as section 9
EventsConfig.ChestZoneMult = { 1, 3, 8, 20, 50, 120, 300, 750, 1900, 4700, 12000, 29000, 74000, 180000, 460000, 1.1e6 }

-- Day 11: what a gift (a Daily.Rewards or Chests entry) pays: its base x the best section's multiplier, or PenMinutes of
-- what the pen earns if that is more. Before, the three chests paid 5,050 in the first minutes (the second wings cost
-- 800) and next to nothing an hour later. penPerSec = the player attribute PenPerSec (HubServer tick), 0 for the first
-- claim ever of a chest or of the daily reward: 30 minutes of pen income in minute 5 would buy the third wings.
function EventsConfig.Gift(def: any, bestZone: number, penPerSec: number): number
	local mult = EventsConfig.ChestZoneMult[math.clamp(bestZone, 1, #EventsConfig.ChestZoneMult)]
	return math.floor(math.max(def.BaseStardust * mult, penPerSec * 60 * def.PenMinutes))
end

-- Index section cleared (HubAction "ClaimIndexReward"): the first one claimed +1 pen space, later ones +SpeedPct speed;
-- every one also Stardust[zoneId] (2026-12-25: 9-12 lowered, or section 11's alone paid for the last wings).
EventsConfig.IndexReward = { SpeedPct = 10, Stardust = { 1000, 8000, 80000, 800000, 6e6, 4e7, 5e8, 6e9, 3e10, 1e11, 4e11, 1.5e12, 5e12, 1.6e13, 5e13, 1.6e14 } }

-- Rested Bonus: offline time banks RestedSeconds (cap 24 h); ClaimRestedBonus pays pedestal income for
-- RestedSeconds x RestedRate (positively framed, never a penalty).
-- 2026-12-23 (owner: "ours should also slightly upgrade the tree aswell as training while theyre offlone too"): the same time,
-- banked as AwaySeconds, also pays TrainShare of the training, and TreeShare of that money grows the Sky Tree (OfflineServer).
EventsConfig.Rested = {
	CapSeconds = 24 * 3600, Rate = 0.25,
	TrainShare = 0.02, -- a night is about 11 minutes of training; 10 % paid the Wing Workshop two or three wings ahead (simulated)
	TreeShare = 0.5, TreeLevels = 2, -- the most levels one absence gives; at most the price of the next one stays saved
	WindowSeconds = 10 * 60, -- away at least this long: the window opens by itself after joining
	AfkSeconds = 5 * 60, -- a player who only stands in the lobby this long counts as away
}

-- Plot passive income tick: banked into PlotSlots[i].PendingStardust; offline delta capped.
EventsConfig.PlotTickSeconds = 1
EventsConfig.PlotOfflineCapSeconds = 0 -- offline earnings come only through the Rested Bonus

-- Sky Salute / Wing Clink ([G]): reply within WindowSeconds -> both get BuffSeconds of +LuckAdd luck and +SpeedPct speed.
EventsConfig.Salute = { WindowSeconds = 2.5, BuffSeconds = 15, LuckAdd = 0.10, SpeedPct = 10, CooldownSeconds = 20, RemoteCooldownSeconds = 12 }

-- Luck a Roblox friend in the same server adds, each, for both (owner, 2026-12-25: "boosts luck 15% each friend"; FriendServer).
EventsConfig.FriendLuckAdd = 0.15

-- Day 11, rare rolls (PetGachaServer -> LuckBanner): the roll's odds decide. Own = the roller's own banner from 1 in N,
-- Server = everyone in the server sees it, Big = the only ones shown with the Rare Pet Alerts setting on "Big".
EventsConfig.RareDrop = { Own = 200, Server = 1000, Big = 10000 }

-- First-join hazard grace (storm clouds visible but harmless).
EventsConfig.FirstJoinHazardGraceSeconds = 90

-- Pity: non-expiring. After PityMax rolls without Legendary+, the next roll in a zone that has Legendary+ pets is
-- restricted to Legendary+ (weights renormalised among those rarities).
EventsConfig.PityMax = 400
EventsConfig.PityMinRarityTier = 5 -- Legendary; Day 17: the rolls use PetsConfig.RareTier(section) (Legendary in 1-4, up to Celestial)

EventsConfig.RollHistoryCap = 50
EventsConfig.ReceiptOrderCap = 100
EventsConfig.LuckCap = 10 -- EffectiveLuck never exceeds this (UI shows luck boosts Disabled at cap)

return EventsConfig
