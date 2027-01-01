--!strict
-- FrostTrade (2027-01-01, docs/FROSTFALL.md): which pets Boreas takes at his sleigh and what he gives for them (EventsConfig.Frost.Trade).
-- FrostServer pays by it and UI/FrostScreen shows it, so the number on a card is the number that is paid.
-- data = a player's save, or the client's copy of it.
local Config = script.Parent.Parent:WaitForChild("Config")
local EventsConfig = require(Config:WaitForChild("EventsConfig")) :: any
local PetsConfig = require(Config:WaitForChild("PetsConfig")) :: any
local LuckMath = require(script.Parent:WaitForChild("LuckMath")) :: any

local T = EventsConfig.Frost.Trade

local FrostTrade = {}
FrostTrade.MOST = 32 -- pets in one trade: a payload's list holds no more (RemoteValidator)

-- A frosty pet that is free to go: not a favourite, not one of the numbered or only sold ones, and neither in the pen nor on the airship
function FrostTrade.Can(data: any, uid: string): boolean
	local pet = data.OwnedPets[uid]
	local def = pet and PetsConfig.ById[pet.SpeciesId]
	if not def or def.Exclusive or pet.Locked or pet.Serial or not T.Look[pet.MutMod] or data.EquippedPets[1] == uid or table.find(data.Airship.Crew, uid) then
		return false
	end
	for _, rec in data.PlotSlots do
		if rec.PetUid == uid then
			return false
		end
	end
	return true
end

-- How many times the Snowflakes a pet in his pen makes of them: the best one counts (PetDef.Snow)
function FrostTrade.Bonus(data: any): number
	local most = 0
	for _, rec in data.PlotSlots do
		local pet = data.OwnedPets[rec.PetUid]
		local def = pet and PetsConfig.ById[pet.SpeciesId]
		most = math.max(most, def and def.Snow or 0)
	end
	return 1 + most
end

-- its rarity's place among those of the section it was caught in: the lowest 1, the rarest T.Chase
local function rung(def: any, zone: number?): number
	local z = if zone and PetsConfig.InWindow(zone, def.Rarity) then zone else def.Section
	local place, n = 0, 0
	for _, rarity in PetsConfig.RarityOrder do
		if PetsConfig.InWindow(z, rarity) then
			place = if rarity == def.Rarity then n else place
			n += 1
		end
	end
	return 1 + (T.Chase - 1) * place / math.max(n - 1, 1)
end

-- Snowflakes and money for one pet that Can go. bonus = Bonus(data); moneyX = 2 with 2x Money, else 1
function FrostTrade.Worth(pet: any, bonus: number, moneyX: number): (number, number)
	return math.floor(T.Look[pet.MutMod] * (T.Size[pet.SizeTier] or 1) * rung(PetsConfig.ById[pet.SpeciesId], pet.Zone) * bonus + 0.5),
		math.floor(LuckMath.PedestalIncome(pet, 0, 0) * T.Seconds * moneyX + 0.5)
end

return FrostTrade
