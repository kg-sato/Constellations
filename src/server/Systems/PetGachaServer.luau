--!strict
-- PetGachaServer (S1a, Wave 1): every pet roll, from ONE server Random. Landing rolls (MultiPetTier pets, +2 with the
-- MultiPet pass), the GetDropRates odds modal and direct grants (daily day 7, bundles). Pets come only from flight
-- landings (no eggs, Day 2 P1). Odds come only from LuckMath.GetZoneTable, the same table the modal shows (GDD 6D.2).
-- Pity (non-expiring PityCounter): after EventsConfig.PityMax rolls without Legendary+, the next roll in a zone that
-- has Legendary+ pets is restricted to Legendary+; any Legendary+ resets it. A pet that is auto-deleted or does not
-- fit in the bag is not saved (Uid ""); a bag-full pet pays 60 seconds of its pen income instead.
-- Fly & Save Pets (PetsConfig.RescueOffer, CONTRACTS 13): a landing rolls an offer of three pets with the same odds and
-- saves nothing. The client sees a masked copy (sizes and teasers), the player rescues MaxPicks of them, and only those
-- go through the save rules above (pity, index, auto-delete, bag, banner); the offer is always settled, by a pick, a
-- Save All 3 purchase, or the fallback when the player skips, runs out of time or leaves.
-- API (CONTRACTS 7): RollLanding, GetRates, GrantPet, HatchEggs (the Winter Egg); rescue: OfferLanding, Choose, ResolveOffer, SaveAll,
-- SaveAllPrompted, Resolved, and the pure rules gate0 checks (MaxPicks, NewOffer, MaskOffer, CleanPicks, TopPicks, DrawOrder).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared", 10) :: Instance
local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local LuckMath = require(Shared:WaitForChild("LuckMath", 10) :: ModuleScript) :: any
local Signal = require(Shared:WaitForChild("Signal", 10) :: ModuleScript) :: any
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any
local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any
local ShopConfig = require(Config:WaitForChild("ShopConfig", 10) :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig", 10) :: ModuleScript) :: any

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
	Chance: number?, -- Day 9, landing rolls only: chance of this species, size and mutation together at the roll's luck
	OneIn: number?, -- 1 / Chance
	Guaranteed: boolean?, -- pity or a guaranteed drop cut the lower rarities out of this roll
	Zone: number?, -- the section it was caught in
}
type Batch = { pets: { RolledPet }, newIds: { string }, count: number, stardust: number, paid: boolean? } -- paid: saved into a full bag too
type Info = { [string]: any }
-- One pet of a rescue offer: what was rolled, and Pet once it has been saved
type Candidate = {
	SpeciesId: string, Rarity: string, SizeTier: string, Scale: number, MutMod: string,
	Chance: number, OneIn: number, Guaranteed: boolean, Pet: RolledPet?,
}
-- Credit: a paid Save All 3 from an earlier visit makes this offer save all three. Asked: the player opened the Save
-- All 3 prompt while it still counted for this offer (SaveAllPrompted). Expires / ResolvedAt are os.clock() times.
type Offer = {
	RunId: string, Zone: number, Candidates: { Candidate }, MaxPicks: number, Tutorial: boolean, SaveAllOffered: boolean,
	Credit: boolean, Asked: boolean, Next: boolean?, Expires: number, Resolved: boolean, ResolvedAt: number,
	Draw: { number }?, -- the order in which its pets are won (DrawOrder); nil = every cloud holds the pet it shows
}

local ZONE_COUNT: number = #ZonesConfig.List
local MAX_TIER: number = #PetsConfig.RarityOrder
-- Day 17: the rare rung is per section (PetsConfig.RareTier: its two rarest): at and above
-- it a roll is broadcast, never auto-deleted, and what pity guarantees
local MAX_MULTI_PET_TIER = 4
local SAVE_ALL = (function(): any
	for _, p in ShopConfig.Products do
		if p.Key == "SaveAllThree" then
			return p
		end
	end
	error("ShopConfig has no SaveAllThree")
end)()
local BAG_FULL_SECONDS = 60 -- a pet that does not fit pays 60 seconds of its pen income
local LANDING_KEYS = { "OwnedPets", "UnlockedIndexIds", "IndexBest", "PityCounter", "RollHistory" }
local GRANT_KEYS = { "OwnedPets", "UnlockedIndexIds" }
local RESCUE_KEYS = { "OwnedPets", "UnlockedIndexIds", "IndexBest", "PityCounter", "RollHistory", "SaveAllCredits", "PausedBoosts", "GodLuck" }
local RESCUE: any = PetsConfig.Rescue
local SLOTS: number = RESCUE.Slots
-- A pick names its slots as whole numbers. RemoteValidator lets only strings through in a payload array, so a client
-- sends "1".."3"; server callers (HubServer.RunAction, gate0) may pass the numbers.
local SLOT_OF: { [any]: number } = {}
local ALL_SLOTS: { number } = {}
for i = 1, SLOTS do
	SLOT_OF[i], SLOT_OF[tostring(i)], ALL_SLOTS[i] = i, i, i
end

local PetGachaServer = {}
PetGachaServer.Resolved = Signal.new() -- (player, resultMessage) each time an offer's pets are saved; FlightServer times the return on it

local ctx: any = nil
local pm: any = nil -- ProfileManager
local notifyRemote: any = nil
local revealRemote: any = nil
local rng = Random.new() -- the one server Random behind every pet roll
local offers: { [Player]: Offer } = {} -- the latest rescue offer of each player: open, or resolved and kept for a call-back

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

local function times(v: any): number -- a times number of luck
	return if type(v) == "number" and v == v and v > 1 and v < math.huge then v else 1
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

local function autoDeletes(data: any, rarity: string, zone: number): boolean
	return data.AutoDeleteUnlocked == true and data.AutoDeleteRarities[rarity] == true
		and PetsConfig.Rarities[rarity].Tier < PetsConfig.RareTier(zone)
end

local function newBatch(data: any): Batch
	return { pets = {}, newIds = {}, count = countPets(data), stardust = 0 }
end

-- Unlocks the index, then saves the pet unless it is auto-deleted (never a new species) or the bag is full.
local function addPet(data: any, b: Batch, speciesId: string, rarity: string, sizeTier: string, mutMod: string, canAutoDelete: boolean, zone: number?): RolledPet
	local def = PetsConfig.ById[speciesId] or {}
	local sold = def.Exclusive == true -- a bundle's own pet has no place in the index, so it counts for none
	local isNew = not sold and data.UnlockedIndexIds[speciesId] ~= true
	if isNew then
		data.UnlockedIndexIds[speciesId] = true
		table.insert(b.newIds, speciesId)
	end
	local scale: number = PetsConfig.Sizes[sizeTier].Scale
	local pet: RolledPet = {
		Uid = "", SpeciesId = speciesId, Rarity = rarity, SizeTier = sizeTier, Scale = scale, MutMod = mutMod,
		IsNew = isNew, AutoDeleted = false, BagFull = false, Zone = zone,
	}
	if canAutoDelete and not b.paid and zone and not isNew and autoDeletes(data, rarity, zone) and not EventsConfig.Frost.Trade.Look[mutMod] then -- what was bought is kept, and a frosty one: Boreas pays for it
		pet.AutoDeleted = true
	elseif b.count >= data.BagCapacity and not b.paid then
		pet.BagFull = true
		b.stardust += math.floor(LuckMath.PedestalIncome(pet, 0, 0) * BAG_FULL_SECONDS + 0.5)
	else
		local uid = newUid(data)
		data.OwnedPets[uid] = {
			SpeciesId = speciesId, Rarity = rarity, SizeTier = sizeTier, SizeMult = scale, MutMod = mutMod, Level = 1,
			AcquiredUnix = os.time(), Locked = false,
			Zone = if zone ~= def.Section then zone else nil, -- caught in a later section than its own: its "1 in N" is that one's (LuckMath.ShownOneIn)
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

-- One roll that saves nothing: species (want > 0 restricts it to Tier >= want when the zone has such pets, and a pity
-- count at PityMax to the zone's rare rung), size, mutation and the chance of the three together. base = the zone's
-- unrestricted table. A landing saves it at once (rollPets); a rescue offer keeps it until the player picks.
local function rollOne(zone: number, luck: number, base: { any }, want: number, pityCount: number, event: string?): any
	local pity = if pityCount >= EventsConfig.PityMax then PetsConfig.RareTier(zone) else 0
	local rates = pickRates(zone, luck, math.max(want, pity), math.min(want, pity))
	local rate = LuckMath.Roll(rates, rng)
	local sizeTier = LuckMath.RollSize(rng)
	local mutMod = LuckMath.RollMutation(rng, event, zone)
	local chance: number = LuckMath.RollChance(base, rate.speciesId, sizeTier, mutMod, event, zone)
	return {
		SpeciesId = rate.speciesId, Rarity = rate.rarity, SizeTier = sizeTier, MutMod = mutMod,
		Chance = chance, OneIn = 1 / math.max(chance, 1e-15), Guaranteed = #rates < #base, Zone = zone,
	}
end

-- The Olympus Potion's pet: the same roll with EventsConfig.Frost.LuckMult times the luck, size and modifier as ever. Its odds
-- are those of an ordinary roll, so the banners tell the server how rare it is.
local function rollGod(zone: number, luck: number, base: { any }, event: string?): any
	local rate = LuckMath.Roll(LuckMath.GetZoneTable(zone, luck * EventsConfig.Frost.LuckMult), rng)
	local sizeTier = LuckMath.RollSize(rng)
	local mutMod = LuckMath.RollMutation(rng, event, zone)
	local chance: number = LuckMath.RollChance(base, rate.speciesId, sizeTier, mutMod, event, zone)
	return {
		SpeciesId = rate.speciesId, Rarity = rate.rarity, SizeTier = sizeTier, MutMod = mutMod,
		Chance = chance, OneIn = 1 / math.max(chance, 1e-15), Guaranteed = false, God = true, Zone = zone,
	}
end

-- Saves one rolled pet (rollOne's table, or a rescue candidate). want = the tier this roll was guaranteed: the profile
-- GuaranteedMinTier clears once met (an unmet one waits for a zone that has it). Only here do the pity counter, the
-- index, auto-delete, the bag, the roll history and the rare-drop banner see a roll, so a pet that is not saved
-- touches none of them.
local function savePet(player: Player, data: any, zone: number, c: any, b: Batch, want: number): RolledPet
	local pityMax: number = EventsConfig.PityMax
	local pityTier: number = PetsConfig.RareTier(zone) -- Day 17: per section (was EventsConfig.PityMinRarityTier, Legendary)
	local tier: number = PetsConfig.Rarities[c.Rarity].Tier
	local oneIn: number = c.OneIn
	if want > 0 and tier >= data.GuaranteedMinTier then
		data.GuaranteedMinTier = 0
	end
	if tier >= pityTier then
		data.PityCounter = 0
	else
		data.PityCounter = math.min(data.PityCounter + 1, pityMax)
	end
	local pet = addPet(data, b, c.SpeciesId, c.Rarity, c.SizeTier, c.MutMod, true, zone)
	pet.Chance, pet.OneIn, pet.Guaranteed = c.Chance, oneIn, c.Guaranteed
	callOptional("LeaderboardServer", "Saved", data, c.SpeciesId, LuckMath.ShownOneIn(oneIn, c))
	-- Day 11: the odds stay with the pet (bag, pen) and the index keeps each species' rarest roll
	local saved = data.OwnedPets[pet.Uid]
	if saved then
		saved.OneIn = math.floor(oneIn * 10 + 0.5) / 10
	end
	local best = data.IndexBest[c.SpeciesId]
	if type(best) ~= "table" or (tonumber(best.OneIn) or 0) < oneIn then
		data.IndexBest[c.SpeciesId] = { OneIn = math.floor(oneIn * 10 + 0.5) / 10, SizeTier = c.SizeTier, MutMod = c.MutMod, Zone = zone }
	end
	table.insert(data.RollHistory, { ZoneId = zone, SpeciesId = c.SpeciesId, Rarity = c.Rarity, Unix = os.time() })
	while #data.RollHistory > EventsConfig.RollHistoryCap do
		table.remove(data.RollHistory, 1)
	end
	if notifyRemote and (tier >= pityTier or oneIn >= EventsConfig.RareDrop.Own) then
		-- UserId lets the roller's client hold its own banner until the reveal ends
		local drop = {
			Name = player.DisplayName, UserId = player.UserId, SpeciesId = c.SpeciesId, Rarity = c.Rarity,
			SizeTier = c.SizeTier, MutMod = c.MutMod, OneIn = oneIn, Zone = zone,
		}
		if tier >= pityTier or oneIn >= EventsConfig.RareDrop.Server then
			notifyRemote:FireAllClients("RareDrop", drop)
		else
			notifyRemote:FireClient(player, "RareDrop", drop)
		end
	end
	return pet
end

-- `count` rolls, each saved at once. minTier > 0 restricts the FIRST roll to Tier >= minTier when the zone has such
-- pets. Pity may restrict any roll. Never yields: callers do every lookup that may yield first.
local function rollPets(player: Player, data: any, zone: number, luck: number, count: number, minTier: number, event: string?, b: Batch)
	local base = LuckMath.GetZoneTable(zone, luck)
	for i = 1, count do
		local want = if i == 1 then minTier else 0
		savePet(player, data, zone, rollOne(zone, luck, base, want, data.PityCounter, event), b, want)
	end
end

local function finish(player: Player, data: any, b: Batch, keys: { string })
	if b.stardust > 0 then
		pm.AddStardust(player, b.stardust * (callOptional("MonetizationServer", "PassPerk", player, "DoubleStardust", "StardustMult") or 1), "Gameplay", "BagFullPet")
	end
	player:SetAttribute("PetCount", b.count)
	player:SetAttribute("PityCounter", data.PityCounter)
	pm.PushSnapshot(player, keys)
	callOptional("HubServer", "AutoPlace", player)
end

local function activeEvent(): string?
	local id = callOptional("EventServer", "ActiveMajor")
	return if type(id) == "string" then id else nil
end

-- FlightServer at landing. runLuck = the run's own luck as a times number (RunLuckX, times the Surge); it multiplies the player's.
-- guaranteedMinTier (optional) combines with the profile GuaranteedMinTier for the first roll.
function PetGachaServer.RollLanding(player: Player, zoneId: number, runLuck: number, guaranteedMinTier: number?): ({ RolledPet }, { string })
	if not pm or type(zoneId) ~= "number" or zoneId ~= zoneId then
		return {}, {}
	end
	-- lookups that may yield come first, so nothing yields between reading and writing the save
	local multiPet = callOptional("MonetizationServer", "HasPass", player, "MultiPet") == true
	local luck = pm.RecomputeLuck(player) * times(runLuck)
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
	callOptional("AnalyticsManager", "LogFunnel", player, "FirstPet")
	return b.pets, b.newIds
end

-- Day 12 playtime gift: one roll in the player's best section at their luck, the roll at least minTier (Rare 3, Epic 4,
-- Legendary 5) when the section has such a pet. Same banners, index and bag rules as a landing.
function PetGachaServer.RollGift(player: Player, minTier: number): ({ RolledPet }, { string })
	if not pm then
		return {}, {}
	end
	local luck = pm.RecomputeLuck(player)
	local event = activeEvent()
	local data = pm.GetData(player)
	if not data then
		return {}, {}
	end
	local zone = math.clamp(math.floor(tonumber(data.BestZone) or 1), 1, ZONE_COUNT)
	local b = newBatch(data)
	rollPets(player, data, zone, luck, 1, math.clamp(math.floor(minTier), 0, MAX_TIER), event, b)
	finish(player, data, b, LANDING_KEYS)
	return b.pets, b.newIds
end

-- rescue offers (Fly & Save Pets, CONTRACTS 13) ---------------------------------------------------------------------
-- The five functions below are pure (no player, no save), so tools/gates/gate0 runs them as they are.

-- How many pets a player saves from an offer: MultiPetTier, all of them with the MultiPet pass. The second value is
-- true when a banked Save All 3 (SaveAllCredits) is what makes it all of them; a credit is never spent on a landing
-- that saves all three anyway.
function PetGachaServer.MaxPicks(multiPetTier: number, hasPass: boolean, credits: number): (number, boolean)
	local picks = math.clamp(math.floor(multiPetTier), 1, SLOTS)
	if hasPass then
		picks = math.clamp(ShopConfig.PassPerks.MultiPet.MaxPicks, picks, SLOTS)
	end
	if picks < SLOTS and credits > 0 then
		return SLOTS, true
	end
	return picks, false
end

-- The offer kept on the server for one landing. rolled = SLOTS tables of rollOne's shape.
function PetGachaServer.NewOffer(runId: string, zone: number, rolled: { any }, maxPicks: number, tutorial: boolean, saveAllOffered: boolean): Offer
	local list: { Candidate } = {}
	for i = 1, SLOTS do
		local c = rolled[i]
		list[i] = {
			SpeciesId = c.SpeciesId, Rarity = c.Rarity, SizeTier = c.SizeTier, MutMod = c.MutMod,
			Scale = (PetsConfig.Sizes[c.SizeTier] or PetsConfig.Sizes.Normal).Scale,
			Chance = c.Chance, OneIn = c.OneIn, Guaranteed = c.Guaranteed == true, God = c.God == true,
		}
	end
	return {
		RunId = runId, Zone = zone, Candidates = list, MaxPicks = maxPicks, Tutorial = tutorial, SaveAllOffered = saveAllOffered,
		Credit = false, Asked = false, Expires = os.clock() + RESCUE.Seconds, Resolved = false, ResolvedAt = 0,
	}
end

-- All the client may know while the offer is open: each storm cloud's pet species and size, and its rarity tier. Every table
-- here is new and every field is copied by name, so nothing else of a candidate (rarity name, variant, odds) can ride
-- along to a client that reads its memory; gate0 checks the keys and the values.
function PetGachaServer.MaskOffer(offer: Offer): Info
	local slots = {}
	for i, c in offer.Candidates do
		-- the clouds' lightning and glow show these three tiers and their hollows these three shapes. Since 2026-12-27 both
		-- wander from cloud to cloud: which cloud holds which is decided by the draw when he picks, and is not in here
		local rar = PetsConfig.Rarities[c.Rarity] or PetsConfig.Rarities.Common
		-- God (2026-12-24): the one the Olympus Potion rolled, so that the player can see which it is
		slots[i] = { Slot = i, SpeciesId = c.SpeciesId, SizeTier = c.SizeTier, Scale = c.Scale, Tier = rar.Tier, God = c.God or nil }
	end
	return {
		Phase = "Offer", RunId = offer.RunId, MaxPicks = offer.MaxPicks, SaveAllOffered = offer.SaveAllOffered,
		Tutorial = offer.Tutorial, Expires = math.max(0, offer.Expires - os.clock()), Slots = slots,
	}
end

-- The slots a ChooseRescue payload { RunId, Slots } picks, or nil when it is anything but 1..maxPicks different slots
-- of this run's offer. Reads at most maxPicks + 1 entries, whatever the client sent.
function PetGachaServer.CleanPicks(payload: any, runId: string, maxPicks: number): { number }?
	if type(payload) ~= "table" or payload.RunId ~= runId or type(payload.Slots) ~= "table" then
		return nil
	end
	local n = 0
	for _ in payload.Slots do
		n += 1
		if n > maxPicks then
			return nil
		end
	end
	local picks: { number } = {}
	local seen: { [number]: boolean } = {}
	for i = 1, n do
		local slot = SLOT_OF[payload.Slots[i]]
		if not slot or seen[slot] then
			return nil
		end
		seen[slot] = true
		picks[i] = slot
	end
	return if n > 0 then picks else nil
end

-- The fallback's picks (skip, timeout, leaving): the n best by rarity, then by odds, then the lower slot.
function PetGachaServer.TopPicks(candidates: { any }, n: number): { number }
	local order: { number } = {}
	for i in candidates do
		order[i] = i
	end
	table.sort(order, function(a: number, b: number): boolean
		local ca, cb = candidates[a], candidates[b]
		local ta: number, tb: number = PetsConfig.Rarities[ca.Rarity].Tier, PetsConfig.Rarities[cb.Rarity].Tier
		if ta ~= tb then
			return ta > tb
		elseif ca.OneIn ~= cb.OneIn then
			return ca.OneIn > cb.OneIn
		end
		return a < b
	end)
	return table.move(order, 1, math.min(n, #order), 1, {})
end

-- The order in which an offer's pets are won, from two numbers 0..1. The clouds' colours wander, so no pick is a sure one: the
-- lowest pet comes first one time in ten (RESCUE.Low) and else last, and of the other two the better one is first more often.
function PetGachaServer.DrawOrder(candidates: { any }, low: number, best: number): { number }
	local order = PetGachaServer.TopPicks(candidates, SLOTS)
	if best >= RESCUE.Best then
		order[1], order[2] = order[2], order[1]
	end
	if low < RESCUE.Low then
		table.insert(order, 1, table.remove(order) :: number)
	end
	return order
end

-- A Normal pet with no variant, as the first landing's offer stages it. Chance is what such a pet has in a roll of
-- this table; Guaranteed says it was placed, not rolled.
local function staged(base: { any }, speciesId: string, event: string?): any
	local chance: number = LuckMath.RollChance(base, speciesId, "Normal", "None", event)
	return {
		SpeciesId = speciesId, Rarity = PetsConfig.ById[speciesId].Rarity, SizeTier = "Normal", MutMod = "None",
		Chance = chance, OneIn = 1 / math.max(chance, 1e-15), Guaranteed = true,
	}
end

-- The first landing's offer: FlightServer's starter pet and two different Common or Uncommon pets of section 1, so a
-- new player's first rescue is simple and always ends with a pet.
local function tutorialOffer(base: { any }, starterId: string, event: string?): { any }
	local low: { string } = {}
	for _, r in base do
		if PetsConfig.Rarities[r.rarity].Tier <= PetsConfig.Rarities.Uncommon.Tier and r.speciesId ~= starterId then
			table.insert(low, r.speciesId)
		end
	end
	local list = { staged(base, starterId, event) }
	while #list < SLOTS do
		-- section 1 has three such pets; should a later edit leave fewer, the starter fills the gap
		table.insert(list, staged(base, if #low > 0 then table.remove(low, rng:NextInteger(1, #low)) :: string else starterId, event))
	end
	return list
end

-- Saves these slots of an offer (the ones not saved before) and returns the species new to the index. Never yields.
-- paid = a Save All 3 saves them: a full bag does not turn away what was bought, nor the Olympus Potion's pet.
local function saveSlots(player: Player, data: any, offer: Offer, slots: { number }, paid: boolean?): { string }
	local b = newBatch(data)
	for _, slot in slots do
		local c = offer.Candidates[slot]
		if not c.Pet then
			b.paid = paid or c.God
			-- the tutorial's three are staged, not rolled: saved like a granted pet (no pity, roll history or banner)
			local pet = if offer.Tutorial then addPet(data, b, c.SpeciesId, c.Rarity, c.SizeTier, c.MutMod, false)
				else savePet(player, data, offer.Zone, c, b, data.GuaranteedMinTier)
			c.Pet = pet
			-- a saved pet goes to the bag: the player puts it in the pen (owner, Day 17 and again 2026-12-21)
		end
	end
	finish(player, data, b, RESCUE_KEYS)
	return b.newIds
end

-- PetDropReveal { Phase = "Result" }: what all three were, now that it no longer matters, and which of them this
-- message saved. Then Resolved, for FlightServer.
local function sendResult(player: Player, data: any, offer: Offer, saved: { number }, newIds: { string }, how: string)
	local pets = {}
	for i, c in offer.Candidates do
		local pet = c.Pet
		pets[i] = {
			Saved = pet ~= nil, Uid = if pet then pet.Uid else "", SpeciesId = c.SpeciesId, Rarity = c.Rarity,
			SizeTier = c.SizeTier, Scale = c.Scale, MutMod = c.MutMod,
			-- of a pet that ran away: whether the index still lacks it
			IsNew = if pet then pet.IsNew else data ~= nil and data.UnlockedIndexIds[c.SpeciesId] ~= true,
			AutoDeleted = pet ~= nil and pet.AutoDeleted, BagFull = pet ~= nil and pet.BagFull,
			OneIn = c.OneIn, Chance = c.Chance, Guaranteed = c.Guaranteed, Zone = offer.Zone,
		}
	end
	local msg = {
		Phase = "Result", RunId = offer.RunId, Saved = saved, Pets = pets, NewIds = newIds, How = how,
		CalledBack = if how == "CallBack" then true else nil,
	}
	if revealRemote and how ~= "Leave" and player.Parent == Players then
		revealRemote:FireClient(player, msg)
	end
	PetGachaServer.Resolved:Fire(player, msg)
end

-- Settles an open offer: saves the picked slots, or without picks as many by the same draw. Never yields.
local function resolve(player: Player, offer: Offer, picks: { number }?, how: string)
	if offer.Resolved then
		return
	end
	offer.Resolved = true
	offer.ResolvedAt = os.clock()
	local data = pm.GetData(player)
	local saved: { number } = {}
	local newIds: { string } = {}
	if data then -- without save data (the session was lost) nothing can be saved; the run still goes on
		local draw = offer.Draw
		if draw and picks then -- the pets he has won go into the clouds he took, in the order he took them
			local slots, list = table.clone(picks), table.clone(offer.Candidates)
			for i = 1, SLOTS do
				if not table.find(slots, i) then
					table.insert(slots, i)
				end
			end
			for n, slot in slots do
				list[slot] = offer.Candidates[draw[n]]
			end
			offer.Candidates = list
		end
		-- a banked Save All 3 saves all three whatever was picked; waiting the timer out is no way to a sure best one
		saved = if picks and not offer.Credit then table.clone(picks)
			elseif draw and not picks then table.move(draw, 1, offer.MaxPicks, 1, {})
			else PetGachaServer.TopPicks(offer.Candidates, offer.MaxPicks)
		table.sort(saved) -- slot order, so pity counts the saved pets one after the other as it counted a landing's rolls
		if offer.Credit then
			-- taken here, in the step that saves the pets, so a crash between the landing and the choice cannot cost it
			local paused = data.PausedBoosts
			if paused.SaveAllCredits then -- he paused them after this landing had taken one
				paused.SaveAllCredits = if paused.SaveAllCredits > 1 then paused.SaveAllCredits - 1 else nil
			else
				data.SaveAllCredits = math.max(0, data.SaveAllCredits - 1)
			end
		end
		for _, c in offer.Candidates do
			if c.God then -- the potion as well
				data.GodLuck = math.max(0, data.GodLuck - 1)
				player:SetAttribute("GodLuck", data.GodLuck)
			end
		end
		if offer.Tutorial then
			data.IntroDone = true -- with the pet, in one save: a profile gets its first rescue once (as FlightServer.grantStarter)
		end
		newIds = saveSlots(player, data, offer, saved, how == "SaveAll" or offer.Credit)
		callOptional("AnalyticsManager", "LogFunnel", player, "FirstPet")
	end
	if how == "Pick" then
		callOptional("AnalyticsManager", "LogCustom", player, "RescuePicked", #saved)
	elseif how == "Timeout" then
		callOptional("AnalyticsManager", "LogCustom", player, "RescueTimeout")
	end
	sendResult(player, data, offer, saved, newIds, how)
end

-- What the airship's perk makes of a rolled pet. Its odds stay those of an ordinary roll of such a pet, as the Olympus Potion's do
function PetGachaServer.Bless(c: any, perk: any, zone: number, base: { any }, event: string?)
	local least = PetsConfig.Sizes[perk.Size]
	if least and PetsConfig.Sizes[c.SizeTier].Rank < least.Rank then
		c.SizeTier = perk.Size
	end
	if perk.Shiny and c.MutMod == "None" then
		c.MutMod = LuckMath.RollVariant(rng)
	end
	c.Chance = LuckMath.RollChance(base, c.SpeciesId, c.SizeTier, c.MutMod, event, zone)
	c.OneIn = 1 / math.max(c.Chance, 1e-15)
end

-- FlightServer at a paid landing when PetsConfig.RescueOffer is on, in place of RollLanding: rolls the three candidates
-- with a landing's odds (luck x runLuck, see RollLanding, event, the profile's guaranteed tier and pity: read, not changed), keeps them for this
-- run and returns the masked offer for the client, or nil when there is no profile to roll for. starterId: the first
-- landing's tutorial offer (one pick, no Save All). forced: FlightServer's Studio-only TestRoll list, which takes the
-- first slots as it is. frost: a flight that began while Boreas was here rolls his modifiers after he has left too. A drunk
-- Olympus Potion (GodLuck) rolls one of the three. perk: the airship's boost of this flight: Size = no candidate is smaller, Shiny = none
-- without a colour.
function PetGachaServer.OfferLanding(player: Player, zoneId: number, runLuck: number, runId: string, starterId: string?, forced: { any }?, frost: boolean?, perk: any?): Info?
	if not pm or type(zoneId) ~= "number" or zoneId ~= zoneId or type(runId) ~= "string" then
		return nil
	end
	-- lookups that may yield come first, so nothing yields between reading the save and keeping the offer
	local multiPet = callOptional("MonetizationServer", "HasPass", player, "MultiPet") == true
	local luck = pm.RecomputeLuck(player) * times(runLuck)
	local event = if frost then "Frost" else activeEvent()
	local data = pm.GetData(player)
	if not data then
		return nil
	end
	PetGachaServer.ResolveOffer(player, "Skip") -- FlightServer settles an offer before the next landing; this only keeps a slip there from losing pets
	local tutorial = starterId ~= nil and PetsConfig.ById[starterId] ~= nil
	local zone = if tutorial then 1 else math.clamp(math.floor(zoneId), 1, ZONE_COUNT)
	local base = LuckMath.GetZoneTable(zone, luck)
	local list: { any } = if tutorial then tutorialOffer(base, starterId :: string, event) else {}
	-- pity as the three rolls of one landing saw it: a counter at PityMax forces one candidate, not all three. The saved
	-- counter moves only when a pet is saved (savePet), so a forced pet that runs away leaves it at PityMax.
	local pityCount: number = data.PityCounter
	for i = 1, SLOTS do
		local c = if forced and forced[i] then forced[i] else list[i]
		if not c then
			c = rollOne(zone, luck, base, if i == 1 then data.GuaranteedMinTier else 0, pityCount, event)
		end
		pityCount = if PetsConfig.Rarities[c.Rarity].Tier >= PetsConfig.RareTier(zone) then 0 else math.min(pityCount + 1, EventsConfig.PityMax)
		list[i] = c
	end
	if data.GodLuck > 0 and not tutorial and not (forced and forced[SLOTS]) then
		list[SLOTS] = rollGod(zone, luck, base, event)
	end
	if perk and not tutorial and not forced then
		for _, c in list do
			PetGachaServer.Bless(c, perk, zone, base, event)
		end
	end
	if not forced then
		rng:Shuffle(list) -- or the guaranteed, the pity or the starter pet would always be the first silhouette
	end
	local maxPicks, credit = 1, false
	if not tutorial then
		maxPicks, credit = PetGachaServer.MaxPicks(data.MultiPetTier, multiPet, data.SaveAllCredits)
	end
	-- Save All 3 sells hidden pets, a paid random item: not offered where the policy restricts those (fail-closed, as
	-- MonetizationServer's prompt), nor while it is not for sale, nor in the tutorial, nor when the landing saves all three already
	local saveAll = not tutorial and maxPicks < SLOTS and player:GetAttribute("RandomItemsRestricted") == false and SAVE_ALL.On
	local offer = PetGachaServer.NewOffer(runId, zone, list, maxPicks, tutorial, saveAll)
	offer.Credit = credit
	-- the potion's pet is his, so its golden cloud shows itself and nothing wanders; a tool's list (forced) stays as it is too. Where all
	-- three are saved the cloud he takes holds the best one: its reveal is the one he sees
	local god = false
	for _, c in offer.Candidates do
		god = god or (c :: any).God == true
	end
	if not god and not forced then
		offer.Draw = if maxPicks >= SLOTS then PetGachaServer.TopPicks(offer.Candidates, SLOTS)
			else PetGachaServer.DrawOrder(offer.Candidates, rng:NextNumber(), rng:NextNumber())
	end
	offers[player] = offer
	callOptional("AnalyticsManager", "LogCustom", player, "RescueOfferShown", if saveAll then 1 else 0) -- 1: Save All 3 was for sale
	-- 2026-12-19: the saved count of landings: the client plays the first three whole and knows from it what a click may skip
	data.Landings = math.floor(data.Landings) + 1
	local info = PetGachaServer.MaskOffer(offer)
	info.Landing = data.Landings
	return info
end

-- HubAction "ChooseRescue" { RunId, Slots } (FlightServer registers it and checks that the run is in its landing): the
-- picked slots are saved, the others run away.
function PetGachaServer.Choose(player: Player, payload: any): (boolean, Info?)
	local offer = offers[player]
	if not pm or not offer or offer.Resolved then
		return false, { reason = "Too late" } -- timed out, skipped or answered already: a second pick changes nothing
	end
	local picks = PetGachaServer.CleanPicks(payload, offer.RunId, offer.MaxPicks)
	if not picks then
		return false, { reason = "Bad request" }
	end
	resolve(player, offer, picks, "Pick")
	return true, { RunId = offer.RunId }
end

-- The fallback, when a run ends with its offer still open: FlightServer's timeout ("Timeout"), ReturnToHub or a
-- respawn ("Skip"), and leaving ("Leave", below). Saves MaxPicks pets by the offer's draw, so no run loses its reward.
function PetGachaServer.ResolveOffer(player: Player, how: string?)
	local offer = offers[player]
	if pm and offer and not offer.Resolved then
		resolve(player, offer, nil, how or "Skip")
	end
end

-- MonetizationServer's Save All 3 receipt (it runs with loaded data and must not yield). "Saved": the open offer was
-- settled with all three. "CalledBack": the pets that ran away from the last offer were saved, because the receipt
-- came within Rescue.CallBack seconds of its result or the player had asked for it in time (SaveAllPrompted). nil:
-- nothing to apply it to, and the caller banks a credit.
function PetGachaServer.SaveAll(player: Player): string?
	local offer = offers[player]
	local data = pm and pm.GetData(player)
	if not offer or not data or offer.Tutorial then
		return nil
	end
	if not offer.Resolved then
		if offer.MaxPicks >= SLOTS then
			return nil -- this landing saves all three already: the purchase waits for the next one
		end
		resolve(player, offer, ALL_SLOTS, "SaveAll")
		return "Saved"
	end
	if offer.Next or (not offer.Asked and os.clock() - offer.ResolvedAt >= RESCUE.CallBack) then
		return nil
	end
	local back: { number } = {}
	for i, c in offer.Candidates do
		if not c.Pet then
			table.insert(back, i)
		end
	end
	if #back == 0 then
		return nil
	end
	local newIds = saveSlots(player, data, offer, back, true)
	callOptional("AnalyticsManager", "LogCustom", player, "RescueCalledBack", #back)
	sendResult(player, data, offer, back, newIds, "CallBack")
	return "CalledBack"
end

-- MonetizationServer, each time it opens the Save All 3 prompt. Roblox's purchase window can stay open far longer
-- than the call-back window, so what counts is when the player asked: the newest prompt decides whether its receipt
-- belongs to this offer (asked while it was open or within Rescue.CallBack seconds of its result) or is a credit.
-- forNext: the Shop's card, which promises the next landing.
function PetGachaServer.SaveAllPrompted(player: Player, forNext: boolean?)
	local offer = offers[player]
	if offer then
		offer.Next = forNext == true
		offer.Asked = not offer.Tutorial and (not offer.Resolved or os.clock() - offer.ResolvedAt < RESCUE.CallBack)
	end
end

-- GetDropRates key "Zone<n>" (landing odds, + Surge luck when n is the Surge zone). Same GetZoneTable as
-- the rolls; base (non-pity) odds plus the pity state. An unknown key returns empty rates.
-- event = the sky event that is on, picks = how many pets of a landing he saves, sureTier = the rarity tier his next landing is
-- promised (0 = none): for a list of the true chances (docs/parked/OddsCard.luau).
function PetGachaServer.GetRates(player: Player, key: string): Info
	local kind, num = string.match(if type(key) == "string" then key else "", "^(%a+)(%d+)$")
	local n = tonumber(num)
	local zone: number? = nil
	if n and kind == "Zone" and n >= 1 and n <= ZONE_COUNT then
		zone = n
	end
	local luck = if pm then pm.RecomputeLuck(player) else 1
	if zone and kind == "Zone" then
		luck *= times(callOptional("EventServer", "LuckFor", player, zone))
	end
	local multiPet = callOptional("MonetizationServer", "HasPass", player, "MultiPet") == true
	local data = pm and pm.GetData(player)
	return {
		rates = if zone then LuckMath.GetZoneTable(zone, luck) else {},
		pityRemaining = math.max(0, EventsConfig.PityMax - (if data then data.PityCounter else 0)),
		pityMax = EventsConfig.PityMax,
		luck = luck,
		rollHistory = if data then table.clone(data.RollHistory) else {},
		event = activeEvent(),
		picks = if data then (PetGachaServer.MaxPicks(data.MultiPetTier, multiPet, data.SaveAllCredits)) else 1,
		sureTier = if data then data.GuaranteedMinTier else 0,
	}
end

-- Gifts' and bundles' pets: no roll, no auto-delete, unlocks the index; without `paid` a full bag pays Stardust instead
-- (BagFull = true on the result). nil when the profile is not loaded or the species is unknown.
-- paid (2026-12-23) = bought with Robux, or a gift waited for (2026-12-25: a Divine is not lost to a full bag), so it is saved even into a full bag: true, or a limited pet's number (Serial), which
-- also locks it: there is no second one, and no merge and no delete shall take it by accident.
function PetGachaServer.GrantPet(player: Player, speciesId: string, sizeTier: string?, mutMod: string?, paid: (boolean | number)?): RolledPet?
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
	local count = b.count
	if paid then
		b.count = 0
	end
	local pet = addPet(data, b, speciesId, def.Rarity, size, mut, false)
	if paid then
		b.count = count + 1
		if type(paid) == "number" then
			data.OwnedPets[pet.Uid].Serial, data.OwnedPets[pet.Uid].Locked = paid, true
		end
	end
	finish(player, data, b, GRANT_KEYS)
	return pet
end

-- Frostfall's frozen pet (FrostServer): one roll of the best section at the player's luck, always with one of Boreas' three
-- modifiers. It was paid for with Snowflakes, so it is saved as a bought one is: never auto-deleted, into a full bag too.
function PetGachaServer.GrantFrozen(player: Player): RolledPet?
	local data = pm and pm.GetData(player)
	if not data then
		return nil
	end
	local zone = math.clamp(math.floor(data.BestZone), 1, ZONE_COUNT)
	local luck = pm.RecomputeLuck(player)
	local c = rollOne(zone, luck, LuckMath.GetZoneTable(zone, luck), 0, 0, nil)
	return PetGachaServer.GrantPet(player, c.SpeciesId, c.SizeTier, LuckMath.EventMod(rng, "Frost"), true)
end

-- A pet out of an airship crate (AirshipServer): one roll of `zone` at the player's luck, kept as a gift is.
function PetGachaServer.GrantFound(player: Player, zone: number): RolledPet?
	local luck = pm.RecomputeLuck(player)
	local c = rollOne(zone, luck, LuckMath.GetZoneTable(zone, luck), 0, 0, nil)
	return PetGachaServer.GrantPet(player, c.SpeciesId, c.SizeTier, c.MutMod, true)
end

-- The Winter Egg (EventsConfig.WinterEgg; MonetizationServer's grant and FrostServer's sale, so it never yields): n eggs, each rolled by itself, all in size
-- Normal and without a modifier. No luck, pass, potion, friend or event has a part in it. Bought, so a full bag takes them too. Returns the species
-- in the order they hatched, or nil when there is no save: then nothing was rolled.
function PetGachaServer.HatchEggs(player: Player, n: number): { string }?
	local data = pm and pm.GetData(player)
	if not data then
		return nil
	end
	local b, ids = newBatch(data), {}
	b.paid = true
	for i = 1, n do
		ids[i] = EventsConfig.WinterEggAt(rng:NextInteger(1, EventsConfig.WinterEgg.Whole))
		addPet(data, b, ids[i], PetsConfig.ById[ids[i]].Rarity, "Normal", "None", false)
	end
	finish(player, data, b, GRANT_KEYS)
	return ids
end

function PetGachaServer.Init(c: any)
	ctx = c
	pm = c.Get("ProfileManager")
	notifyRemote = c.Remotes.Get("Notify")
	revealRemote = c.Remotes.Get("PetDropReveal")
	if not pm then
		warn("[PetGachaServer] ProfileManager missing: no pets can be rolled")
	else
		-- leaving with an offer still open: Releasing fires before the final save, so the fallback's pets are in it
		pm.Releasing:Connect(function(player: Player, _data: any)
			PetGachaServer.ResolveOffer(player, "Leave")
			offers[player] = nil
		end)
	end
	local rv = c.Get("RemoteValidator")
	if rv and type(rv.BindFunction) == "function" then
		rv.BindFunction("GetDropRates", PetGachaServer.GetRates)
	else
		warn("[PetGachaServer] RemoteValidator missing: GetDropRates is not bound")
	end
end

return PetGachaServer
