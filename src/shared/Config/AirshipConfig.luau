--!strict
-- AirshipConfig (owner, 2026-12-25: "Something similar to pet trips"; 2026-12-26: "Remake the ship to have a better UI and features"):
-- the pet airship of section 10. Spare pets are its crew; its owner picks where it sails, and every trip brings one crate, online and
-- offline, until its hold is full (AirshipServer).
-- 2026-12-28 (owner: "Rework the airship to boost the minigame and how it makes money instead of making a seperate money source. So maybe
-- add something there similar to the olympus potion"): a crate holds no money any more but a boost for one flight: its landing pays xM
-- (Boost), and with Luck in it the rescue is luckier. The boosts wait in line, a flight that counts uses one (FlightServer). xM is as big
-- as the crate's money was for a flight that lands as far as his best; a short flight gets less, a perfect start and rings in a row more.
-- The prices of sections 10 to 16 count on it (tools/pace.py).
export type Trip = { Key: string, Zone: number, Name: string, Words: string, Icon: string, Money: number, Gold: number?, Rainbow: number?, Treasure: number?, Prize: { [string]: any }? }

local AirshipConfig = {}

AirshipConfig.UnlockZone = 10
AirshipConfig.CrateSeconds = 300 -- a boost adds this much of the pen to a flight, however fast the ship is
AirshipConfig.BoostsMost = 24 -- so many may wait in line; then the crates stay shut until he has flown

-- what the ship can be made better at, each bought on its own (Stardust). [level] = its value; Cost[level] = the price of that level
AirshipConfig.Upgrades = {
	Speed = { Name = "Faster Trips", Icon = "icon_ship_sails", Seconds = { 300, 280, 260, 240, 220, 200 }, Cost = { 0, 1e13, 2.5e13, 5e13, 9e13, 1.4e14 } },
	Cargo = { Name = "Bigger Boosts", Icon = "icon_ship_cargo", Share = { 1.6, 1.8, 2, 2.2, 2.4, 2.6 }, Cost = { 0, 8e12, 2e13, 4.5e13, 8e13, 1.3e14 } },
	Cabin = { Name = "More Crew", Icon = "icon_ship_cabin", Slots = { 3, 4, 4, 5, 5 }, Hold = { 6, 6, 8, 8, 12 }, Cost = { 0, 1.5e13, 3.5e13, 7e13, 1.2e14 } },
} :: { [string]: any }
AirshipConfig.FullCrew = 3 -- this many best pets fill a crate; every pet more (Cabin) comes on top
AirshipConfig.Order = { "Speed", "Cargo", "Cabin" }
AirshipConfig.Looks = { 8, 13 } -- its three levels together from which it looks better (3 = all of them at 1)

-- where it can sail: a new trip with every section from 10 on. Prize is in every crate of that trip; Gold and Rainbow = how many times as
-- often those crates come; Treasure = the chance of one, and there it may be from any trip he knows
AirshipConfig.Trips = {
	{ Key = "Money", Zone = 10, Name = "Money Run", Words = "Big money for your flights", Icon = "icon_cash", Money = 1 },
	{ Key = "Luck", Zone = 11, Name = "Lucky Cruise", Words = "Money and luck for your flights", Icon = "icon_luck", Money = 0.6, Prize = { Kind = "Luck", Times = 2 } },
	{ Key = "Power", Zone = 12, Name = "Wing Camp", Words = "Wing Power in every crate", Icon = "icon_wingpower", Money = 0.6, Prize = { Kind = "WingPower", Seconds = 120 } },
	{ Key = "Pet", Zone = 13, Name = "Pet Rescue", Words = "A pet in every crate", Icon = "icon_pets", Money = 0.5, Prize = { Kind = "Pet" } },
	{ Key = "Treasure", Zone = 14, Name = "Treasure Hunt", Words = "Many more treasures", Icon = "icon_tre_compass", Money = 0.6, Treasure = 40 },
	{ Key = "Gold", Zone = 15, Name = "Golden Tide", Words = "3x more golden crates", Icon = "icon_crate_gold", Money = 1, Gold = 3 },
	{ Key = "Rainbow", Zone = 16, Name = "Rainbow Voyage", Words = "4x rainbow crates", Icon = "icon_crate_rainbow", Money = 1, Rainbow = 4 },
} :: { Trip }

-- a crate shows what it is when it is opened: Chance in percent, Mult = times the boost and the prize, Luck = so much more luck than Times
AirshipConfig.Crates = {
	{ Key = "Wood", Name = "Crate", Icon = "icon_crate", Mult = 1, Luck = 0, Chance = 0 },
	{ Key = "Gold", Name = "Golden Crate", Icon = "icon_crate_gold", Mult = 2, Luck = 1, Chance = 15 },
	{ Key = "Rainbow", Name = "Rainbow Crate", Icon = "icon_crate_rainbow", Mult = 5, Luck = 3, Chance = 3 },
}

-- what a crew pet carries of its place, by its rarity's Tier (PetsConfig.Rarities); the last one counts for every rarer pet. A pet that
-- comes from the section the ship sails to knows the way and carries Home more
AirshipConfig.Carry = { 0.5, 0.6, 0.7, 0.8, 0.9, 1 }
AirshipConfig.Home = 0.25

-- what else may be in a crate of a trip without a Prize (weights; the rest of 100 = only the money boost). Luck = times the luck of that
-- flight's rescue, WingPower = seconds of his own training rate; Pet = one roll in a section he knows
AirshipConfig.Extras = {
	{ Kind = "Luck", Weight = 15, Times = 2 },
	{ Kind = "WingPower", Weight = 15, Seconds = 120 },
	{ Kind = "Pet", Weight = 10 },
}

-- the treasures: two of every trip, each found once and kept for good; each makes every boost TreasureBonus bigger
AirshipConfig.TreasureChance = 12 -- percent a crate
AirshipConfig.TreasureBonus = 0.03
AirshipConfig.Treasures = {
	{ Id = "compass", Zone = 10, Name = "Star Compass" },
	{ Id = "pearl", Zone = 10, Name = "Black Pearl" },
	{ Id = "sandal", Zone = 11, Name = "Winged Sandal" },
	{ Id = "laurel", Zone = 11, Name = "Golden Laurel" },
	{ Id = "crown", Zone = 12, Name = "Star Crown" },
	{ Id = "harp", Zone = 12, Name = "Moon Harp" },
	{ Id = "hourglass", Zone = 13, Name = "Hourglass" },
	{ Id = "scarab", Zone = 13, Name = "Sun Scarab" },
	{ Id = "apple", Zone = 14, Name = "Golden Apple" },
	{ Id = "acorn", Zone = 14, Name = "Magic Acorn" },
	{ Id = "trident", Zone = 15, Name = "Sea Trident" },
	{ Id = "shell", Zone = 15, Name = "Pearl Shell" },
	{ Id = "egg", Zone = 16, Name = "Phoenix Egg" },
	{ Id = "feather", Zone = 16, Name = "Dawn Feather" },
}

-- what `field` is at this ship's level of the upgrade `key`; ship = { Speed, Cargo, Cabin }
function AirshipConfig.At(ship: any, key: string, field: string): number
	local list = AirshipConfig.Upgrades[key][field]
	return list[math.clamp(math.floor(tonumber(ship[key]) or 1), 1, #list)]
end

function AirshipConfig.Look(ship: any): number
	local sum, look = 0, 1
	for _, key in AirshipConfig.Order do
		sum += math.clamp(math.floor(tonumber(ship[key]) or 1), 1, #AirshipConfig.Upgrades[key].Cost)
	end
	for _, from in AirshipConfig.Looks do
		look += if sum >= from then 1 else 0
	end
	return look
end

-- the trip `key`, or the first one when it is not (or no longer) open to somebody who has reached `bestZone`
function AirshipConfig.TripOf(key: any, bestZone: number): Trip
	for _, trip in AirshipConfig.Trips do
		if trip.Key == key and bestZone >= trip.Zone then
			return trip
		end
	end
	return AirshipConfig.Trips[1]
end

function AirshipConfig.CarryOf(tier: number, home: boolean?): number
	return AirshipConfig.Carry[math.clamp(tier, 1, #AirshipConfig.Carry)] + (if home then AirshipConfig.Home else 0)
end

-- which crate it is, x = 0 to 100
function AirshipConfig.CrateAt(trip: any, x: number): any
	for i = #AirshipConfig.Crates, 2, -1 do
		local c = AirshipConfig.Crates[i]
		x -= c.Chance * (trip[c.Key] or 1)
		if x < 0 then
			return c
		end
	end
	return AirshipConfig.Crates[1]
end

-- what a crate's boost multiplies a landing's money by. carry = what its crew carried, found = how many treasures he has, flightSeconds =
-- the seconds of his pen a full flight pays (ZonesConfig.LANDING_PEN_SECONDS)
function AirshipConfig.Boost(ship: any, carry: number, trip: any, mult: number, found: number, flightSeconds: number): number
	return 1 + math.max(1, math.floor(AirshipConfig.CrateSeconds / flightSeconds * AirshipConfig.At(ship, "Cargo", "Share") * math.max(0, carry)
		* trip.Money * mult * (1 + AirshipConfig.TreasureBonus * found) + 0.5))
end

-- a trip's money on average: its Money times what its better crates add
function AirshipConfig.Worth(trip: any): number
	local mult = 1
	for i = 2, #AirshipConfig.Crates do
		local c = AirshipConfig.Crates[i]
		mult += c.Chance / 100 * (trip[c.Key] or 1) * (c.Mult - 1)
	end
	return trip.Money * mult
end

return AirshipConfig
