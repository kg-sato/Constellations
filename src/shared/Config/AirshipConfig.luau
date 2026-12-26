--!strict
-- AirshipConfig (owner, 2026-12-25: "Something similar to pet trips" / "Build all three"): the pet airship of section 10. Spare
-- pets are its crew; every TripSeconds it brings one crate, online and offline, until its hold is full (AirshipServer).
-- A crate's money = TripSeconds x the pen's income x Share x the crew's Carry / Slots, so a full crew of rare pets brings Share
-- times what the pen earns meanwhile. The prices of sections 10 to 16 count on it (tools/pace.py).
export type ShipLevel = { Share: number, Slots: number, Hold: number, Cost: number, Look: number }

local AirshipConfig = {}

AirshipConfig.UnlockZone = 10
AirshipConfig.TripSeconds = 300
AirshipConfig.Levels = { -- Cost = the price of this level (Stardust; level 1 comes with the section)
	{ Share = 3, Slots = 3, Hold = 6, Cost = 0, Look = 1 },
	{ Share = 3.5, Slots = 3, Hold = 7, Cost = 1.5e13, Look = 1 },
	{ Share = 4, Slots = 4, Hold = 8, Cost = 3e13, Look = 2 },
	{ Share = 4.5, Slots = 4, Hold = 9, Cost = 5e13, Look = 2 },
	{ Share = 5, Slots = 5, Hold = 10, Cost = 8e13, Look = 2 },
	{ Share = 5.5, Slots = 5, Hold = 11, Cost = 1.2e14, Look = 3 },
	{ Share = 6, Slots = 5, Hold = 12, Cost = 1.7e14, Look = 3 },
} :: { ShipLevel }

-- what a crew pet carries of its slot, by its rarity's Tier (PetsConfig.Rarities); the last one counts for every rarer pet
AirshipConfig.Carry = { 0.5, 0.6, 0.7, 0.8, 0.9, 1 }

-- what else is in a crate (weights; the rest of 100 = only money). Luck and WingPower are the 2x Luck potion's minutes and
-- seconds of his own training rate; Pet = one roll in a section he knows
AirshipConfig.Extras = {
	{ Kind = "Luck", Weight = 20, Minutes = 2 },
	{ Kind = "WingPower", Weight = 15, Seconds = 180 },
	{ Kind = "Pet", Weight = 10 },
}

function AirshipConfig.CarryOf(tier: number): number
	return AirshipConfig.Carry[math.clamp(tier, 1, #AirshipConfig.Carry)]
end

return AirshipConfig
