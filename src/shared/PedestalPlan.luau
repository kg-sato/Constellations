--!strict
-- PedestalPlan (Day 9): which pet stands on which pedestal. The owner asked for no manual placing, so HubServer runs this
-- after every change to the pets, the equip slot or the unlocked count. Pure: same input, same answer.
--   Who:   the top earners (LuckMath.PedestalIncome, so size and mutation count) that are not equipped.
--   Where: the biggest of them get the biggest bays (WorldConfig.PedestalLayout), the widest first.
local Config = script.Parent.Parent:WaitForChild("Config")
local PetsConfig = require(Config:WaitForChild("PetsConfig")) :: any
local WorldConfig = require(Config:WaitForChild("WorldConfig")) :: any
local LuckMath = require(script.Parent:WaitForChild("LuckMath")) :: any

local PedestalPlan = {}

-- Studs of floor the pet fills at its real size.
function PedestalPlan.Need(pet: any): number
	local size = PetsConfig.Sizes[pet.SizeTier] or PetsConfig.Sizes.Normal
	return (PetsConfig.Footprint[pet.SpeciesId] or 5) * size.Scale
end

-- [slot 1..PEDESTALS_PER_PLOT] = uid, or "" for an empty pedestal
function PedestalPlan.Plan(owned: { [string]: any }, equippedUid: string?, unlocked: number): { string }
	local list: { { uid: string, income: number, need: number, tier: number } } = {}
	for uid, pet in owned do
		local def = if type(pet) == "table" then PetsConfig.ById[pet.SpeciesId] else nil
		if def and uid ~= equippedUid then
			table.insert(list, {
				uid = uid, income = LuckMath.PedestalIncome(pet, 0, 0), need = PedestalPlan.Need(pet),
				tier = PetsConfig.Rarities[def.Rarity].Tier,
			})
		end
	end
	table.sort(list, function(a, b)
		if a.income ~= b.income then
			return a.income > b.income
		elseif a.need ~= b.need then
			return a.need > b.need
		elseif a.tier ~= b.tier then
			return a.tier > b.tier
		end
		return a.uid < b.uid
	end)
	local slots: { number } = {}
	for k = 1, math.min(unlocked, WorldConfig.PEDESTALS_PER_PLOT) do
		slots[k] = k
	end
	for k = #list, #slots + 1, -1 do
		list[k] = nil
	end
	table.sort(list, function(a, b)
		if a.need ~= b.need then
			return a.need > b.need
		elseif a.income ~= b.income then
			return a.income > b.income
		end
		return a.uid < b.uid
	end)
	local layout = WorldConfig.PedestalLayout
	table.sort(slots, function(a, b)
		if layout[a].Bay ~= layout[b].Bay then
			return layout[a].Bay > layout[b].Bay
		end
		return a < b
	end)
	local out = table.create(WorldConfig.PEDESTALS_PER_PLOT, "")
	for i, e in list do
		out[slots[i]] = e.uid
	end
	return out
end

return PedestalPlan
