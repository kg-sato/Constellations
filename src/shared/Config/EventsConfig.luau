--!strict
-- EventsConfig (FROZEN CONTRACT, Wave 0): 3-min Reachable Surge, 15-30 min Major Sky Events, Creator Rewards 480s/660s
-- personal boosts, Daily Streak, Island Chests, Rested Bonus. GDD sections 2 + 6.
local IS_STUDIO = game:GetService("RunService"):IsStudio()

local EventsConfig = {}

-- Reachable Surge: every CycleSeconds the server picks a zone players can reach (1..min(best zone of players)+1, at most the last zone)
-- and boosts it for ActiveSeconds: landings in that zone get +LuckAdd additive luck and x StardustMult flight Stardust.
EventsConfig.Surge = { CycleSeconds = 180, ActiveSeconds = 60, LuckAdd = 0.5, LuckX = 2, StardustMult = 2, Ref = "REF-171" }

-- Major Sky Events: one every 15..30 min, lasting DurationSeconds. While active: +LuckAdd luck for everyone and each rolled
-- pet has ModifierRollChance (or the event's own Roll) to get the event mutation (PetsConfig.Mutations[Id]; Frost: one of its Mods, by Share).
-- Frost is Boreas, Frostfall's half-hour visit (EventsConfig.Frost below): never drawn (Weight 0), EventServer starts it by the clock.
EventsConfig.MajorIntervalMin = 15 * 60
EventsConfig.MajorIntervalMax = 30 * 60
EventsConfig.MajorDurationSeconds = 180
EventsConfig.ModifierRollChance = 0.30 -- owner, 2026-12-23: "increase odds for other mutations" (was 0.20)
EventsConfig.Major = {
	{ Id = "Frost", Name = "BOREAS", Mult = 25, LuckAdd = 0, Color = Color3.fromRGB(110, 205, 255), Weight = 0, Roll = 0.6, -- his frosty pets are what the Snowflakes come from
		Mods = { { Id = "Borealis", Share = 0.05 }, { Id = "Blizzard", Share = 0.25 }, { Id = "Flurry", Share = 0.7 } } },
	{ Id = "Solar", Name = "SOLAR FLARE", Mult = 6, LuckAdd = 0.25, Sky = "REF-022", Shader = "REF-164", Color = Color3.fromRGB(255, 170, 40), Weight = 50 },
	{ Id = "Storm", Name = "ZEUS STORM", Mult = 12, LuckAdd = 0.40, Sky = "REF-023", Shader = "REF-165", Color = Color3.fromRGB(60, 220, 255), Weight = 35 },
	{ Id = "Eclipse", Name = "ECLIPSE", Mult = 30, LuckAdd = 0.60, Sky = "REF-024", Shader = "REF-166", Color = Color3.fromRGB(140, 60, 220), Weight = 15 },
}

-- FROSTFALL, the limited event (owner, 2026-12-24: "a 2 week limited event with rewards"; since 2026-12-27 three weeks, and the
-- Winter Egg goes with it: "Event and egg together"). One of the rewards is "something similar to
-- the heavenly potion in sols rng which dramatically boosts the games luck", and "a event that occurs every 30 min because of
-- the LTM"; docs/FROSTFALL.md). For Days days from StartUnix, Boreas, the winged god of the north wind, comes to every server at
-- every full and half hour (UTC) and stays ActiveSeconds. A pet saved on a flight that starts or lands while he is there can have one of
-- his three modifiers, and such a frosty pet is traded in at his sleigh for money and Snowflakes (owner, 2027-01-01: "the earning snowflakes
-- thing doesnt quite make sense. it should be like trading in pets with the snow / frozen modifier and you could sell those for money and
-- snowflakes. make the rewards / shop for that more expensive"). Every visit brings one free gift, and the Snowflakes buy the Rewards. They
-- are never sold for Robux: the egg, the potion and the two that freeze are random items.
EventsConfig.Frost = {
	Name = "FROSTFALL",
	StartUnix = 0, -- 0 = on release day, by itself (FrostServer): the first player who is no friend of the owner starts it (owner, 2026-12-31, asked whether it starts on the day he publishes: yes). Else a day in Unix time, UTC seconds
	Days = 21,
	CycleSeconds = 1800, ActiveSeconds = 300,
	Gift = 25, -- Snowflakes, once a visit
	-- what a frosty pet brings (Shared/FrostTrade): Snowflakes = Look x Size x its rung among its section's rarities (the lowest 1, the rarest
	-- Chase); money = Seconds of what it earns in the pen, as much as a pet pays that finds the bag full (three times that bought the next wings of section 2 in one visit)
	Trade = {
		Look = { Flurry = 10, Blizzard = 30, Borealis = 150 },
		Size = { Normal = 1, Big = 1.3, Large = 1.6, Huge = 2, Massive = 2.5, Gigantic = 3, Gargantuan = 3.6, Titan = 4.3, Colossal = 5 },
		Chase = 4, Seconds = 60,
	},
	LuckMult = 1000, -- the Olympus Potion: the next rescue holds one pet rolled with this many times the section's true odds
	Rewards = { -- HubAction "FrostBuy" { Id, Uid = the pet to freeze }. Once = "Season", "Visit" or "Ever": how often it can be had.
		-- Boost = the save's clock that Minutes are added to. Pass = the pass whose owners have it always
		{ Id = "Olympus", Name = "Olympus Potion", Price = 1500 },
		{ Id = "Mammoth", Name = "Frost Mammoth", Price = 7500, Pet = "FrostMammoth", Once = "Season" },
		{ Id = "Leopard", Name = "Snow Leopard", Price = 3750, Pet = "SnowLeopard", Once = "Season" },
		{ Id = "Frozen", Name = "Frozen Pet", Price = 500 }, -- a pet of the best section, always with one of the three modifiers
		{ Id = "Freeze", Name = "Freeze a Pet", Price = 1250 }, -- a pet of his own without a modifier gets one of the three for good
		{ Id = "Trail", Name = "Snow Trail", Price = 1000, Once = "Ever" }, -- snow off his wings (client/Flight/WorkshopFx); HubAction "FrostTrail" { On } switches it
		{ Id = "Money", Name = "2x Money", Price = 400, Boost = "MoneyBoostExpiresUnix", Minutes = 20, Once = "Visit", Pass = "DoubleStardust" },
		{ Id = "Training", Name = "2x Training", Price = 400, Boost = "TrainBoostExpiresUnix", Minutes = 20, Once = "Visit" },
		{ Id = "Luck", Name = "2x Luck", Price = 150, Boost = "PotionLuckExpiresUnix", Minutes = 10, Once = "Visit" },
		{ Id = "SaveAll", Name = "Save All 3", Price = 250, Once = "Visit", Pass = "MultiPet" },
		{ Id = "Egg", Name = "Winter Egg", Price = 2000 }, -- the same egg as for Robux, on its own card (UI/EggCard) (owner, 2026-12-29: "Make sure players are able ti get the winter eggs via saving up in events too")
	},
}

-- THE WINTER EGG (docs/WINTER_EGG.md; owner, 2026-12-27: "lets design and add a winter egg"): the one thing in the game that is paid
-- for with Robux and rolled, for sale as long as Frostfall runs, for Snowflakes too (Frost.Rewards, "Egg"). Parts of Whole are its chances: the server rolls them (WinterEggAt), its
-- card prints them (WinterEggPercent), gate0 adds them up. Nothing about luck may touch them, ever: Roblox wants
-- the true chances shown before the purchase, 100 percent together (docs/production/monetization/paid-random-items).
EventsConfig.WinterEgg = {
	Whole = 1000,
	Hatch = { -- the commonest first
		{ Id = "RimeWolf", Parts = 450 },
		{ Id = "SnowOwlKnight", Parts = 280 },
		{ Id = "KrampusRam", Parts = 160 },
		{ Id = "FrozenHydra", Parts = 80 },
		{ Id = "BlizzardTitan", Parts = 27 },
		{ Id = "AuroraWyrm", Parts = 3 },
	},
	Eggs = { WinterEgg1 = 1, WinterEgg3 = 3, WinterEgg10 = 10 }, -- ShopConfig product -> how many eggs it is
}

-- What hatches at the roll n, a whole number from 1 to Whole
function EventsConfig.WinterEggAt(n: number): string
	for _, h in EventsConfig.WinterEgg.Hatch do
		n -= h.Parts
		if n <= 0 then
			return h.Id
		end
	end
	error("a roll over WinterEgg.Whole")
end

-- 27 -> "2.7%": the chance itself, never rounded
function EventsConfig.WinterEggPercent(parts: number): string
	return string.format("%g%%", parts * 100 / EventsConfig.WinterEgg.Whole)
end

-- Where Frostfall stands at the UTC second `now`: the server asks with os.time(), a client with workspace:GetServerTimeNow(), and
-- both get the same answer. Cycle numbers the half hours. start: another StartUnix (gate0). The workspace attribute FrostStart
-- is the second of the release (FrostServer), 0 before it: until then the event runs, a new season every day. nil = the store has not
-- answered yet: off, or it would come back in every new server after its end. FrostOff = switched off (Core/OffSwitch). In Studio it always runs
-- (a FrostStart set there goes before StartUnix), and the workspace attribute FrostShift (seconds) moves its clock.
function EventsConfig.FrostState(now: number, start: number?): { Live: boolean, Cycle: number, Active: boolean, StartsAt: number, EndsAt: number, NextAt: number, SeasonStarts: number, SeasonEnds: number }
	local F = EventsConfig.Frost
	local set = tonumber(workspace:GetAttribute("FrostStart"))
	local from, shift = start or (if F.StartUnix > 0 and not (IS_STUDIO and set) then F.StartUnix else set or 0), 0
	if not start then
		-- before the release it runs all the time, for the owner to play it (2027-01-01: "The winter event isnt on yet so i can play it")
		from = if from == 0 and (set or IS_STUDIO) or IS_STUDIO and not set and now < from then now - now % 86400 else from
		shift = if IS_STUDIO then tonumber(workspace:GetAttribute("FrostShift")) or 0 else 0
	end
	local cycle = math.floor((now + shift) / F.CycleSeconds)
	local starts, seasonEnds = cycle * F.CycleSeconds - shift, from + F.Days * 86400
	local live = from > 0 and now >= from and now < seasonEnds and not workspace:GetAttribute("FrostOff")
	return {
		Live = live, Cycle = cycle, Active = live and now < starts + F.ActiveSeconds,
		StartsAt = starts, EndsAt = starts + F.ActiveSeconds, NextAt = starts + F.CycleSeconds, SeasonStarts = from, SeasonEnds = seasonEnds,
	}
end

-- Whether a player had a reward as often as it can be had. bought = the save's FrostBought[reward.Id], state = FrostState.
function EventsConfig.FrostHad(reward: any, bought: any, state: any): boolean
	local at, F = tonumber(bought) or 0, EventsConfig.Frost
	return (reward.Once == "Visit" and at == state.Cycle)
		or (reward.Once == "Season" and at >= math.floor((state.SeasonEnds - F.Days * 86400) / F.CycleSeconds))
		or (reward.Once == "Ever" and at > 0)
end

-- LuckX (2026-12-27, owner: luck "like 2x, 4x, 5x"): the times number of a free boost, read and counted (LuckMath.EffectiveLuck). Where there
-- is none it is 1 + LuckAdd. (DailyLuckAdd in the save stands for the day whose LuckX counts: EventsConfig.DailyLuckX.)

-- Creator Rewards curve: personal "Lucky Gust" boosts at these session seconds (GDD 6A: minute 7-8 and minute 11).
EventsConfig.PersonalBoosts = {
	{ AtSeconds = 480, LuckAdd = 0.5, LuckX = 2, DurationSeconds = 90, Name = "LUCKY GUST" },
	{ AtSeconds = 660, LuckAdd = 0.75, LuckX = 3, DurationSeconds = 90, Name = "STARFALL BOOST" },
}

-- What a gift can hold (Gifts of Daily.Rewards and Chests, and each row of Playtime), opened by HubServer's openGifts:
--   Potion / Train / Money   the Shop's 2x Luck / 2x Training / 2x Money for Minutes; an owner of the 2x Money pass gets the
--                            Money gift's BaseStardust / PenMinutes as money instead, the pass already doubles
--   Pet                      EventsConfig.GiftPet, always of this Size and Mut, the one its card shows
--   Stardust                 EventsConfig.Gift: BaseStardust or PenMinutes of pen income
--   SaveAll                  Count landings on which all three pets are saved, as the Shop's Save All 3 (the save's SaveAllCredits);
--                            for an owner of the pass that always does it, 2x Luck instead (GiftFor)
local function money(minutes: number): any
	return { Kind = "Money", Minutes = minutes, BaseStardust = 200 * minutes, PenMinutes = minutes }
end

-- a gift as this player gets it. alwaysSaves = he owns the Always Save All 3 pass
function EventsConfig.GiftFor(def: any, alwaysSaves: boolean): any
	return if def.Kind == "SaveAll" and alwaysSaves then { Kind = "Potion", Minutes = 10 * def.Count } else def
end

-- Daily Streak: 7 days, claim window resets after GraceHours. Luck starts on CLAIM (since 27 December claimed at the first login of the day, the first film he sees).
-- 2026-12-26 (owner: "increase weekly rewards so that the day 2 one is really good and the rest scales off of that"): day 1
-- welcomes, day 2 is worth coming back for, every later pet is worth more than the one before, and day 7's comes from the
-- section after the player's best.
-- 2026-12-28 (owner: "The day 1-7 ones should only have pets on 2,3, 5, and 7. Give other rewards for the other days").
-- 2026-12-30 (owner: "the rewards are too generous. have it give 1 per day"): one Save All 3 a day where it was two and three.
-- FirstMinutes (owner, 2027-01-01, after his second playtest: "day 1 reward should be given instantly"): how long after his very first join a player
-- gets day 1; the island chests start their own time then (HubServer onLoaded: "the 6 hour and daily rewards arent reloaded at the start").
EventsConfig.Daily = {
	FirstMinutes = 0,
	GraceHours = 48,
	CooldownHours = 20,
	Rewards = {
		{ Day = 1, BaseStardust = 150, PenMinutes = 5, LuckAdd = 0.10, LuckX = 2, LuckMinutes = 15, Gifts = { { Kind = "Train", Minutes = 10 } } },
		{ Day = 2, BaseStardust = 400, PenMinutes = 8, LuckAdd = 0.15, LuckX = 2, LuckMinutes = 20, Gifts = { { Kind = "Pet", Below = 2, Size = "Large", Mut = "Ruby" }, money(30) } },
		{ Day = 3, BaseStardust = 1000, PenMinutes = 12, LuckAdd = 0.20, LuckX = 3, LuckMinutes = 20, Gifts = { { Kind = "Pet", Below = 2, Size = "Large", Mut = "Diamond" }, money(35) } },
		{ Day = 4, BaseStardust = 2000, PenMinutes = 16, LuckAdd = 0.25, LuckX = 3, LuckMinutes = 25, Gifts = { { Kind = "SaveAll", Count = 1 }, money(40) } },
		{ Day = 5, BaseStardust = 3500, PenMinutes = 20, LuckAdd = 0.30, LuckX = 4, LuckMinutes = 25, Gifts = { { Kind = "Pet", Below = 1, Size = "Huge", Mut = "Diamond" }, money(45) } },
		{ Day = 6, BaseStardust = 6000, PenMinutes = 30, LuckAdd = 0.40, LuckX = 4, LuckMinutes = 30, Gifts = { { Kind = "SaveAll", Count = 1 }, money(50) } },
		{ Day = 7, BaseStardust = 15000, PenMinutes = 60, LuckAdd = 0.50, LuckX = 5, LuckMinutes = 30, Gifts = { { Kind = "Pet", Below = 1, Ahead = true, Size = "Massive", Mut = "Rainbow" }, money(60) } },
	},
}

-- the times number of the daily luck saved on a profile (DailyLuckAdd)
function EventsConfig.DailyLuckX(add: number): number
	for _, r in EventsConfig.Daily.Rewards do
		if math.abs(r.LuckAdd - add) < 1e-6 then
			return r.LuckX
		end
	end
	return 1 + add
end

-- The owner's group (2026-12-30: "require you to like the game and join our group"): the playtime gifts open for its members
-- who say that they liked the game (HubServer "GiftGate", UI/GiftGate).
EventsConfig.Group = { Id = 198526084, Name = "Daedalus Archives" }

-- Day 12 playtime gifts (HubAction "ClaimPlaytime", payload { Index = n } or {} for every ready one): a gift opens after
-- At minutes of play; the row is saved and starts again an hour after it began (HubServer GIFT_ROW_SECONDS).
-- Day 25 (owner: the gifts "look too generic, offer actually real pets instead of just the icon aswell as other better
-- rewards"): four real pets, rarer as the hour goes (they were Rare+ / Epic+ / Legendary+ rolls), fewer and bigger cash
-- gifts (about the same money in all), 2x Money and 2x Training boosts; the two 2x Luck gifts of Day 22 stay.
EventsConfig.Playtime = {
	-- PenMinutes kept small (robot day12a: 2 / 3 / 5 minutes of pen paid 7K / 158K / 4.3M and sped up a start the
	-- Day 11 roadblock report already calls too fast); the row pays about 13 minutes of pen income in an hour
	{ At = 1, Kind = "Stardust", BaseStardust = 250, PenMinutes = 1 },
	{ At = 3, Kind = "Potion", Minutes = 2 },
	{ At = 5, Kind = "Pet", Rarity = "Legendary", Rung = 0 }, -- owner 2026-12-19: Legendary at 5, Mythic at 16, then up a rung each
	{ At = 8, Kind = "Money", Minutes = 5, BaseStardust = 1000, PenMinutes = 5 },
	{ At = 12, Kind = "Stardust", BaseStardust = 3000, PenMinutes = 2.5 },
	{ At = 16, Kind = "Pet", Rarity = "Mythic", Rung = 1 },
	{ At = 20, Kind = "Train", Minutes = 10 },
	{ At = 25, Kind = "Stardust", BaseStardust = 9000, PenMinutes = 3.5 },
	{ At = 30, Kind = "Pet", Rarity = "Sacred", Rung = 2 },
	{ At = 40, Kind = "Stardust", BaseStardust = 30000, PenMinutes = 6 },
	{ At = 50, Kind = "Potion", Minutes = 10 },
	{ At = 60, Kind = "Pet", Rarity = "Divine", Rung = 3 },
}

-- The species a Pet gift gives, worked out from the pets each section has (PetsConfig.List), so the card shows the one
-- HubServer grants. Its rarity:
--   Below   so many rungs under the chase pet of the best section, or of the one after it (Ahead; the last has none after it)
--   Rarity  that one; where the best section only has rarer ones, its lowest and Rung more, so the four gifts of an hour differ
-- It comes from that section, else the nearest one below, else above, that has the rarity; a rarer one only if none does.
-- Never a section's chase pet, never the starter pet everyone already has.
function EventsConfig.GiftPet(def: any, bestZone: number): string?
	local Pets = require(script.Parent:WaitForChild("PetsConfig")) :: any
	local lo: { number }, hi: { number } = {}, {}
	for _, p in Pets.List do
		local t = Pets.Rarities[p.Rarity].Tier
		lo[p.Section], hi[p.Section] = math.min(lo[p.Section] or t, t), math.max(hi[p.Section] or t, t)
	end
	local best = math.clamp(math.floor(tonumber(bestZone) or 1) + (if def.Ahead then 1 else 0), 1, #hi)
	local want = if def.Below then hi[best] - def.Below else math.max(Pets.Rarities[def.Rarity].Tier, lo[best] + (def.Rung or 0))
	local order = {}
	for zone = best, 1, -1 do
		table.insert(order, zone)
	end
	for zone = best + 1, #hi do
		table.insert(order, zone)
	end
	for _, exact in { true, false } do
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
-- 2026-12-26 (owner: "Increase the rewrads for hourly 6 hour and daily instead of money"): boosts and pets in place of money.
-- 2026-12-28 (owner: "change the small time increment rewards to not give pets"). 2026-12-30 (owner: "remove the free choose all from hourly
-- 6 hour and daily from the bottom"): no Save All 3 in them any more, only boosts. 2027-01-01: none is open at a new player's start, each
-- begins its time at his first join.
EventsConfig.Chests = {
	["1h"] = { CooldownSeconds = 3600, Gifts = { { Kind = "Potion", Minutes = 10 }, { Kind = "Train", Minutes = 10 } } },
	["6h"] = { CooldownSeconds = 6 * 3600, Gifts = { { Kind = "Potion", Minutes = 20 }, money(15) } },
	["24h"] = { CooldownSeconds = 24 * 3600, Gifts = { { Kind = "Potion", Minutes = 45 }, { Kind = "Train", Minutes = 45 } } },
}
-- Day 18: a row for every section (10-16 continue x 2.5, about 1.5 x PetsConfig.SectionIncome as 6-9 are): with nine
-- rows a best section past 9 was paid as section 9
EventsConfig.ChestZoneMult = { 1, 3, 8, 20, 50, 120, 300, 750, 1900, 4700, 12000, 29000, 74000, 180000, 460000, 1.1e6 }

-- Day 11: what the money of a gift (Daily.Rewards, Playtime, a cash pack) pays: its base x the best section's multiplier, or PenMinutes of
-- what the pen earns if that is more. penPerSec = the player attribute PenPerSec (HubServer tick), 0 for the first
-- claim ever of the daily reward or a chest: 30 minutes of pen income in minute 5 would buy the third wings.
function EventsConfig.Gift(def: any, bestZone: number, penPerSec: number): number
	local mult = EventsConfig.ChestZoneMult[math.clamp(bestZone, 1, #EventsConfig.ChestZoneMult)]
	return math.floor(math.max(def.BaseStardust * mult, penPerSec * 60 * def.PenMinutes))
end

-- Index section cleared (HubAction "ClaimIndexReward"): the first one claimed +1 pen space, later ones +SpeedPct speed;
-- every one also Stardust[zoneId] (2026-12-25: 9-12 lowered, or section 11's alone paid for the last wings).
EventsConfig.IndexReward = { SpeedPct = 10, Stardust = { 1000, 8000, 80000, 800000, 6e6, 4e7, 5e8, 6e9, 3e10, 1e11, 4e11, 1.5e12, 5e12, 1.6e13, 5e13, 1.6e14 } }

-- Rested Bonus: offline time banks RestedSeconds (cap 24 h; owner, 2027-01-01, who was shown 4: "make it 24 so players feel rewarded"). A night's
-- money buys three pairs of wings at once; that it flies nobody over a section is LuckMath.Place's work (tools/pace.py --sessions 30); ClaimRestedBonus pays pedestal income for
-- RestedSeconds x RestedRate (positively framed, never a penalty).
-- 2026-12-23 (owner: "ours should also slightly upgrade the tree aswell as training while theyre offlone too"): the same time,
-- banked as AwaySeconds, also pays TrainShare of the training, and TreeShare of that money grows the Sky Tree (OfflineServer).
EventsConfig.Rested = {
	CapSeconds = 24 * 3600, Rate = 0.25,
	TrainShare = 0.0035, -- a day is about 5 minutes of training: with 2 % of it, or the half minute of a level more, half of all players skipped a section on their second day (simulated)
	TreeShare = 0.5, TreeLevels = 2, -- the most levels one absence gives; at most the price of the next one stays saved
	WindowSeconds = 10 * 60, -- away at least this long: the window opens by itself after joining
	AfkSeconds = 5 * 60, -- a player who only stands in the lobby this long counts as away
}

-- Plot passive income tick: banked into PlotSlots[i].PendingStardust; offline delta capped.
EventsConfig.PlotTickSeconds = 1
EventsConfig.PlotOfflineCapSeconds = 0 -- offline earnings come only through the Rested Bonus

-- Luck a Roblox friend in the same server adds, each, for both (owner, 2026-12-25: "boosts luck 15% each friend"; FriendServer).
EventsConfig.FriendLuckAdd = 0.15

-- Day 11, rare rolls (PetGachaServer -> LuckBanner): the roll's odds decide. Own = the roller's own banner from 1 in N,
-- Server = everyone in the server sees it, Big = the only ones shown with the Rare Pet Alerts setting on "Big".
EventsConfig.RareDrop = { Own = 1000, Server = 6000, Big = 60000 } -- 2027-01-01: five times as much, a section gives three times as many pets

-- First-join hazard grace (storm clouds visible but harmless).
EventsConfig.FirstJoinHazardGraceSeconds = 90

-- Pity: non-expiring. After PityMax rolls without Legendary+, the next roll in a zone that has Legendary+ pets is
-- restricted to Legendary+ (weights renormalised among those rarities).
EventsConfig.PityMax = 400
EventsConfig.PityMinRarityTier = 5 -- Legendary; Day 17: the rolls use PetsConfig.RareTier(section) (Legendary in 1-4, up to Celestial)

EventsConfig.RollHistoryCap = 50
EventsConfig.ReceiptOrderCap = 100
EventsConfig.LuckCap = 1e9 -- EffectiveLuck never exceeds this: a guard for the numbers, nobody gets near it (it was 10 until 2027-01-01)

return EventsConfig
