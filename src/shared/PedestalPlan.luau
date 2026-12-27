--!strict
-- PedestalPlan (Day 9; Day 17 owner: "Pets shouldnt automatically go into the pen, players should add it themselves"):
-- the pen rules. Nothing is planned any more: the player puts pets in and takes them out (HubAction SetPedestals in
-- HubServer), and these pure checks say what a request does, so the server and tools/gates/gate0 share one answer.
--   slots = PlotSlots ([k] = { PetUid = uid, or "" for an empty pen space, ... }), owned = OwnedPets,
--   unlocked = the pen spaces the player has (HubServer maxPed: saved MaxPedestals + VIP, never above 10).
local Config = script.Parent.Parent:WaitForChild("Config")
local PetsConfig = require(Config:WaitForChild("PetsConfig")) :: any
local WorldConfig = require(Config:WaitForChild("WorldConfig")) :: any

local PedestalPlan = {}

-- SetPedestals { Uid, Slot? }: the pen space the request fills or empties, or nil and why it is refused.
--   Uid "" + Slot   empties that space (its pet goes back to the bag).
--   Uid + Slot      puts the pet there: a pet already there goes back to the bag, the pet leaves any other space.
--   Uid, no Slot    the space it already stands on, else the first free one, else "Your pen is full".
-- Only an owned pet of a known species, never the equipped one (it flies with the player), only unlocked spaces.
function PedestalPlan.Place(slots: { any }, owned: { [string]: any }, equippedUid: string?, unlocked: number, uid: any, slot: any): (number?, string?)
	local per = WorldConfig.PEDESTALS_PER_PLOT
	if type(uid) ~= "string" or (uid == "" and slot == nil) then
		return nil, "Bad request"
	end
	if slot ~= nil and (type(slot) ~= "number" or slot ~= slot or slot % 1 ~= 0 or slot < 1 or slot > per) then
		return nil, "Bad request"
	end
	local max = math.min(unlocked, per)
	if slot and slot > max then
		return nil, "That pen space is locked"
	end
	if uid == "" then
		return slot, nil
	end
	local pet = owned[uid]
	if type(pet) ~= "table" or not PetsConfig.ById[pet.SpeciesId] then
		return nil, "You don't own that pet"
	end
	if uid == equippedUid then
		return nil, "Take that pet out first"
	end
	if slot then
		return slot, nil
	end
	local free: number? = nil
	for k = 1, max do
		local at = slots[k] and slots[k].PetUid
		if at == uid then
			return k, nil
		elseif not free and at == "" then
			free = k
		end
	end
	if not free then
		return nil, "Your pen is full"
	end
	return free, nil
end

-- Pen spaces that must go empty after a change: their pet was merged or deleted, or is equipped now. Banked Stardust
-- stays with the space.
function PedestalPlan.Stale(slots: { any }, owned: { [string]: any }, equippedUid: string?): { number }
	local out = {}
	for k, rec in slots do
		local uid = rec.PetUid
		if type(uid) == "string" and uid ~= "" and (uid == equippedUid or type(owned[uid]) ~= "table") then
			table.insert(out, k)
		end
	end
	return out
end

return PedestalPlan
