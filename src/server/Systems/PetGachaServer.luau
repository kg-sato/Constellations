--!strict
-- PetGachaServer (S1a, Wave 1): every pet roll, from ONE server Random. Landing rolls (MultiPetTier pets, +2 with the
-- MultiPet pass), Stardust eggs (HubAction "BuyEgg"), the GetDropRates odds modal and direct grants (daily day 7,
-- bundles). Odds come only from LuckMath.GetZoneTable, the same table the modal shows (GDD 6D.2).
-- Pity (non-expiring PityCounter): after EventsConfig.PityMax rolls without Legendary+, the next roll in a zone that
-- has Legendary+ pets is restricted to Legendary+; any Legendary+ resets it. A pet that is auto-deleted or does not
-- fit in the bag is not saved (Uid ""); a bag-full pet pays its rarity IncomeMult x 60 Stardust instead.
-- API (CONTRACTS 7): RollLanding, RollEgg, GetRates, GrantPet.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared", 10) :: Instance
local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local LuckMath = require(Shared:WaitForChild("LuckMath", 10) :: ModuleScript) :: any
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any
local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any
local ShopConfig = require(Config:WaitForChild("ShopConfig", 10) :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig", 10) :: ModuleScript) :: any
local WorldConfig = require(Config:WaitForChild("WorldConfig", 10) :: ModuleScript) :: any

export type RolledPet = {
	Uid: string, -- "" when the pet was not saved (AutoDeleted or BagFull)
	SpeciesId: string,
	Rarity: string,
	SizeTier: string,
	Scale: number,
	MutMod: string,
	IsNew: boolean,
	AutoDeleted: boolean,
	BagFull: boolean, -- S1a addition to the CONTRACTS 4 type: bag was full, paid as Stardust
}
type Batch = { pets: { RolledPet }, newIds: { string }, count: number, stardust: number }
type Info = { [string]: any }

local ZONE_COUNT: number = #ZonesConfig.List
local MAX_TIER: number = #PetsConfig.RarityOrder
local RARE_DROP_TIER: number = PetsConfig.Rarities.Legendary.Tier -- Legendary+ is broadcast and never auto-deleted
local MAX_MULTI_PET_TIER = 4
local BAG_FULL_SECONDS = 60 -- a pet that does not fit pays IncomeMult x 60 Stardust
local LANDING_KEYS = { "OwnedPets", "UnlockedIndexIds", "PityCounter", "RollHistory" }
local GRANT_KEYS = { "OwnedPets", "UnlockedIndexIds" }

local PetGachaServer = {}

local ctx: any = nil
local pm: any = nil -- ProfileManager
local notifyRemote: any = nil
local rng = Random.new() -- the one server Random behind every pet roll

-- Calls a function of an optional (later-wave) module; nil when the module/function is missing or errors.
local function callOptional(moduleName: string, fnName: string, ...: any): any
	local m = ctx and ctx.Get(moduleName)
	local f = if type(m) == "table" then m[fnName] else nil
	if type(f) ~= "function" then
		return nil
	end
	local ok, v = pcall(f, ...)
	return if ok then v else nil
end

local function positive(v: any): number
	return if type(v) == "number" and v == v and v > 0 and v < math.huge then v else 0
end

-- Whole number in [lo, hi], else nil (rejects NaN, inf, fractions and non-numbers).
local function int(v: any, lo: number, hi: number): number?
	if type(v) ~= "number" or v ~= v or v % 1 ~= 0 or v < lo or v > hi then
		return nil
	end
	return v
end

local function countPets(data: any): number
	local n = 0
	for _ in data.OwnedPets do
		n += 1
	end
	return n
end

-- Same scheme as HubServer: "p<n>" from PetUidCounter, skipping ids already taken.
local function newUid(data: any): string
	local n = math.max(0, math.floor(tonumber(data.PetUidCounter) or 0))
	while data.OwnedPets["p" .. n] do
		n += 1
	end
	data.PetUidCounter = n + 1
	return "p" .. n
end

local function autoDeletes(data: any, rarity: string): boolean
	return data.AutoDeleteUnlocked == true and data.AutoDeleteRarities[rarity] == true
		and PetsConfig.Rarities[rarity].Tier < RARE_DROP_TIER
end

local function nearEggStand(player: Player, zone: number): boolean
	local stand = WorldConfig.Hub.EggStands[zone]
	local char = player.Character
	local hrp = if char then char:FindFirstChild("HumanoidRootPart") else nil
	if not stand or not hrp or not hrp:IsA("BasePart") then
		return false
	end
	local d = (hrp :: BasePart).Position - stand
	return d.X * d.X + d.Z * d.Z <= WorldConfig.Hub.StationRadius ^ 2
end

local function newBatch(data: any): Batch
	return { pets = {}, newIds = {}, count = countPets(data), stardust = 0 }
end

-- Unlocks the index, then saves the pet unless it is auto-deleted (never a new species) or the bag is full.
local function addPet(data: any, b: Batch, speciesId: string, rarity: string, sizeTier: string, mutMod: string, canAutoDelete: boolean): RolledPet
	local isNew = data.UnlockedIndexIds[speciesId] ~= true
	if isNew then
		data.UnlockedIndexIds[speciesId] = true
		table.insert(b.newIds, speciesId)
	end
	local scale: number = PetsConfig.Sizes[sizeTier].Scale
	local pet: RolledPet = {
		Uid = "", SpeciesId = speciesId, Rarity = rarity, SizeTier = sizeTier, Scale = scale, MutMod = mutMod,
		IsNew = isNew, AutoDeleted = false, BagFull = false,
	}
	if canAutoDelete and not isNew and autoDeletes(data, rarity) then
		pet.AutoDeleted = true
	elseif b.count >= data.BagCapacity then
		pet.BagFull = true
		b.stardust += math.floor(PetsConfig.Rarities[rarity].IncomeMult * BAG_FULL_SECONDS + 0.5)
	else
		local uid = newUid(data)
		data.OwnedPets[uid] = {
			SpeciesId = speciesId, Rarity = rarity, SizeTier = sizeTier, SizeMult = scale, MutMod = mutMod, Level = 1,
			AcquiredUnix = os.time(), Locked = false,
		}
		pet.Uid = uid
		b.count += 1
	end
	table.insert(b.pets, pet)
	return pet
end

-- The zone table restricted to Tier >= hi, else to Tier >= lo, when the zone has such pets (tiers <= 1 skipped);
-- otherwise the full table.
local function pickRates(zone: number, luck: number, hi: number, lo: number): { any }
	for _, t in { hi, lo } do
		if t > 1 then
			local rates = LuckMath.GetZoneTable(zone, luck, t)
			if #rates > 0 then
				return rates
			end
		end
	end
	return LuckMath.GetZoneTable(zone, luck)
end

-- `count` rolls. minTier > 0 restricts the FIRST roll to Tier >= minTier when the zone has such pets; the profile
-- GuaranteedMinTier clears once met (an unmet one waits for a zone that has it). Pity may restrict any roll.
-- Never yields: callers do every lookup that may yield first.
local function rollPets(player: Player, data: any, zone: number, luck: number, count: number, minTier: number, event: string?, b: Batch)
	local pityMax: number = EventsConfig.PityMax
	local pityTier: number = EventsConfig.PityMinRarityTier
	local now = os.time()
	for i = 1, count do
		local want = if i == 1 then minTier else 0
		local pity = if data.PityCounter >= pityMax then pityTier else 0
		local rate = LuckMath.Roll(pickRates(zone, luck, math.max(want, pity), math.min(want, pity)), rng)
		local tier: number = PetsConfig.Rarities[rate.rarity].Tier
		if want > 0 and tier >= data.GuaranteedMinTier then
			data.GuaranteedMinTier = 0
		end
		if tier >= pityTier then
			data.PityCounter = 0
		else
			data.PityCounter = math.min(data.PityCounter + 1, pityMax)
		end
		local sizeTier = LuckMath.RollSize(rng)
		local mutMod = LuckMath.RollMutation(rng, event)
		addPet(data, b, rate.speciesId, rate.rarity, sizeTier, mutMod, true)
		table.insert(data.RollHistory, { ZoneId = zone, SpeciesId = rate.speciesId, Rarity = rate.rarity, Unix = now })
		while #data.RollHistory > EventsConfig.RollHistoryCap do
			table.remove(data.RollHistory, 1)
		end
		if tier >= RARE_DROP_TIER and notifyRemote then
			-- UserId lets the roller's client hold its own toast until the reveal ends
			notifyRemote:FireAllClients("RareDrop", {
				Name = player.DisplayName, UserId = player.UserId, SpeciesId = rate.speciesId, Rarity = rate.rarity,
			})
		end
	end
end

local function finish(player: Player, data: any, b: Batch, keys: { string })
	if b.stardust > 0 then
		pm.AddStardust(player, b.stardust, "Gameplay", "BagFullPet")
	end
	player:SetAttribute("PetCount", b.count)
	player:SetAttribute("PityCounter", data.PityCounter)
	pm.PushSnapshot(player, keys)
end

local function activeEvent(): string?
	local id = callOptional("EventServer", "ActiveMajor")
	return if type(id) == "string" then id else nil
end

-- FlightServer at landing. extraLuck = run pickups + Surge (EventServer.LuckFor(player, zoneId)); the total luck is
-- clamped to LuckCap. guaranteedMinTier (optional) combines with the profile GuaranteedMinTier for the first roll.
function PetGachaServer.RollLanding(player: Player, zoneId: number, extraLuck: number, guaranteedMinTier: number?): ({ RolledPet }, { string })
	if not pm or type(zoneId) ~= "number" or zoneId ~= zoneId then
		return {}, {}
	end
	-- lookups that may yield come first, so nothing yields between reading and writing the save
	local multiPet = callOptional("MonetizationServer", "HasPass", player, "MultiPet") == true
	local luck = math.clamp(pm.RecomputeLuck(player) + positive(extraLuck), 1, EventsConfig.LuckCap)
	local event = activeEvent()
	local data = pm.GetData(player)
	if not data then
		return {}, {}
	end
	local zone = math.clamp(math.floor(zoneId), 1, ZONE_COUNT)
	local count = math.clamp(math.floor(data.MultiPetTier), 1, MAX_MULTI_PET_TIER)
		+ (if multiPet then ShopConfig.PassPerks.MultiPet.ExtraPets else 0)
	local minTier = data.GuaranteedMinTier
	if type(guaranteedMinTier) == "number" and guaranteedMinTier == guaranteedMinTier then
		minTier = math.max(minTier, math.clamp(math.floor(guaranteedMinTier), 0, MAX_TIER))
	end
	local b = newBatch(data)
	rollPets(player, data, zone, luck, count, minTier, event, b)
	finish(player, data, b, LANDING_KEYS)
	callOptional("AnalyticsManager", "LogFunnel", player, "FirstLandingPetDrop")
	return b.pets, b.newIds
end

-- HubAction "BuyEgg" { ZoneId }: in the hub at that zone's egg stand, zone reached once, bag not full, Stardust paid;
-- then one roll at EffectiveLuck (eggs share pity but never use the landing guarantee).
function PetGachaServer.RollEgg(player: Player, zoneId: number): (boolean, Info?)
	local zone = int(zoneId, 1, #ShopConfig.Eggs)
	local egg = if zone then ShopConfig.Eggs[zone] else nil
	if not zone or not egg or egg.ZoneId ~= zone then
		return false, { reason = "Bad request" }
	end
	if not pm then
		return false, { reason = "Your data is still loading" }
	end
	local luck = pm.RecomputeLuck(player)
	local event = activeEvent()
	local data = pm.GetData(player)
	if not data then
		return false, { reason = "Your data is still loading" }
	end
	if not data.ClaimedMilestones[tostring(zone)] then
		return false, { reason = "Fly to " .. ZonesConfig.List[zone].Name .. " first to unlock this egg" }
	end
	if player:GetAttribute("ActiveState") ~= "Hub" or not nearEggStand(player, zone) then
		return false, { reason = "Walk up to the egg stand" }
	end
	if countPets(data) >= data.BagCapacity then
		return false, { reason = "Your pet bag is full" }
	end
	if not pm.SpendStardust(player, egg.Cost, "Shop", "Egg" .. zone) then
		return false, { reason = "Not enough Stardust" }
	end
	local b = newBatch(data)
	rollPets(player, data, zone, luck, 1, 0, event, b)
	finish(player, data, b, LANDING_KEYS)
	return true, { Pets = b.pets, NewIndexIds = b.newIds, ZoneId = zone }
end

-- GetDropRates key "Zone<n>" (landing odds, + Surge luck when n is the Surge zone) or "Egg<n>". Same GetZoneTable as
-- the rolls; base (non-pity) odds plus the pity state. An unknown key returns empty rates.
function PetGachaServer.GetRates(player: Player, key: string): Info
	local kind, num = string.match(if type(key) == "string" then key else "", "^(%a+)(%d+)$")
	local n = tonumber(num)
	local zone: number? = nil
	if n and kind == "Zone" and n >= 1 and n <= ZONE_COUNT then
		zone = n
	elseif n and kind == "Egg" and ShopConfig.Eggs[n] then
		zone = ShopConfig.Eggs[n].ZoneId
	end
	local luck = if pm then pm.RecomputeLuck(player) else 1
	if zone and kind == "Zone" then
		luck += positive(callOptional("EventServer", "LuckFor", player, zone))
	end
	luck = math.clamp(luck, 1, EventsConfig.LuckCap)
	local data = pm and pm.GetData(player)
	return {
		rates = if zone then LuckMath.GetZoneTable(zone, luck) else {},
		pityRemaining = math.max(0, EventsConfig.PityMax - (if data then data.PityCounter else 0)),
		pityMax = EventsConfig.PityMax,
		luck = luck,
		rollHistory = if data then table.clone(data.RollHistory) else {},
	}
end

-- Daily day-7 pet, Starter Bundle: no roll, no auto-delete, unlocks the index; a full bag pays Stardust instead
-- (BagFull = true on the result). nil when the profile is not loaded or the species is unknown.
function PetGachaServer.GrantPet(player: Player, speciesId: string, sizeTier: string?, mutMod: string?): RolledPet?
	local def = if type(speciesId) == "string" then PetsConfig.ById[speciesId] else nil
	if not def then
		warn("[PetGachaServer] GrantPet: unknown species " .. tostring(speciesId))
		return nil
	end
	local data = pm and pm.GetData(player)
	if not data then
		return nil
	end
	local size = "Normal"
	if type(sizeTier) == "string" and PetsConfig.Sizes[sizeTier] then
		size = sizeTier
	end
	local mut = "None"
	if type(mutMod) == "string" and PetsConfig.Mutations[mutMod] then
		mut = mutMod
	end
	local b = newBatch(data)
	local pet = addPet(data, b, speciesId, def.Rarity, size, mut, false)
	finish(player, data, b, GRANT_KEYS)
	return pet
end

function PetGachaServer.Init(c: any)
	ctx = c
	pm = c.Get("ProfileManager")
	notifyRemote = c.Remotes.Get("Notify")
	if not pm then
		warn("[PetGachaServer] ProfileManager missing: no pets can be rolled")
	end
	local hub = c.Get("HubServer")
	if hub and type(hub.RegisterAction) == "function" then
		hub.RegisterAction("BuyEgg", function(player: Player, payload: any): (boolean, Info?)
			return PetGachaServer.RollEgg(player, if type(payload) == "table" then payload.ZoneId else nil)
		end)
	else
		warn("[PetGachaServer] HubServer missing: BuyEgg is not bound")
	end
	local rv = c.Get("RemoteValidator")
	if rv and type(rv.BindFunction) == "function" then
		rv.BindFunction("GetDropRates", PetGachaServer.GetRates)
	else
		warn("[PetGachaServer] RemoteValidator missing: GetDropRates is not bound")
	end
end

return PetGachaServer
