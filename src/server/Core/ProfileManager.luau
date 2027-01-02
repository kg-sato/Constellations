--!strict
-- ProfileManager (S1a, Wave 1): the only owner of player saves. One ProfileStore session per player (key
-- Player_<UserId>; Studio uses an isolated store, ProfileStore falls back to its in-memory mock without API access).
-- Load outcomes: Ready (session started -> migrate -> Reconcile -> sanitise), Locked / Failed (no session -> friendly
-- kick; ProfileStore never writes defaults over a save it could not read). Also: CONTRACTS 5 attributes, batched
-- ProfileSnapshot deltas (CONTRACTS 6), EffectiveLuck, fail-closed PolicyService, Rested Bonus banking and
-- SaveNow for receipts. API (CONTRACTS 7): GetData, WaitForData, Runtime, AddStardust, SpendStardust, AddWingPower,
-- SyncAttributes, PushSnapshot, RecomputeLuck, SaveNow, Loaded, Releasing; Wave 2 addition: MaxPedestals (saved + VIP);
-- Wing Workshop: SpendWingPower.
local Players = game:GetService("Players")
local PolicyService = game:GetService("PolicyService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")

local Shared = ReplicatedStorage:WaitForChild("Shared", 10) :: Instance
local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local Signal = require(Shared:WaitForChild("Signal", 10) :: ModuleScript) :: any
local BoardRules = require(Shared:WaitForChild("BoardRules", 10) :: ModuleScript) :: any
local LuckMath = require(Shared:WaitForChild("LuckMath", 10) :: ModuleScript) :: any
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any
local WingsConfig = require(Config:WaitForChild("WingsConfig", 10) :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig", 10) :: ModuleScript) :: any
local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any
local ShopConfig = require(Config:WaitForChild("ShopConfig", 10) :: ModuleScript) :: any
local SettingsConfig = require(Config:WaitForChild("SettingsConfig", 10) :: ModuleScript) :: any
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig", 10) :: ModuleScript) :: any
local ProfileTemplate = require((script.Parent :: Instance):WaitForChild("ProfileTemplate", 10) :: ModuleScript) :: any

local T: any = ProfileTemplate
local SIZES: { [string]: any } = PetsConfig.Sizes :: any
local MUTATIONS: { [string]: any } = PetsConfig.Mutations :: any

local LIVE_STORE = "Constellation_Profiles_v1"
local STUDIO_STORE = "Constellation_Profiles_Studio"
local KEY_PREFIX = "Player_"
local CURRENT_SCHEMA: number = T.Schema
local LOAD_DEADLINE = 90 -- s. A Cancel callback turns off ProfileStore's own 120 s timeout; it steals a dead lock after ~45 s
local SAVE_TIMEOUT = 10 -- s SaveNow waits for a confirmed save
local EXTRA_SAVE_GAP = 60 -- s between dirty-flag saves (ProfileStore also autosaves every 300 s)
local POLICY_ATTEMPTS = 4 -- tries (2, 4, 8 s apart) before a warning; then it asks on, in the end once a minute, and he stays restricted until an answer
local MAX_EQUIPPED = 1 -- V1: 1 Active Equip Slot
local MAX_MULTI_PET_TIER = 4
local MAX_PEDESTALS = 10

local MSG_LOCKED = "Your save is still open on another server. Please wait a moment and rejoin - your progress is safe."
local MSG_FAILED = "Roblox data servers did not answer, so your save could not load. Your progress is safe - please rejoin in a minute."
local MSG_SESSION_ENDED = "Your save was opened on another server, so this session ended. Please rejoin."
local MSG_NEWER = "A newer version of the game saved your progress. Please rejoin to reach an updated server."

-- CONTRACTS 6: top-level profile keys the client may see.
local SNAPSHOT_KEYS = {
	"Stardust", "WingPower", "WingTier", "EquippedWingTier", "MultiPetTier", "BagCapacity", "MaxPedestals",
	"OwnedPets", "EquippedPets", "UnlockedIndexIds", "IndexBest", "ClaimedIndexRewards", "AutoDeleteRarities", "AutoDeleteUnlocked",
	"PlotSlots", "RollHistory", "ClaimedMilestones", "BestZone", "BestDistance", "Levels",
	"FtueStep", "TutorialDone", "DailyStreak", "LastDailyClaimUnix",
	"DailyLuckExpiresUnix", "DailyLuckAdd", "IslandChestClaims", "PotionLuckExpiresUnix", "RestedSeconds", "Settings", "Trails",
	"SaveAllCredits", "TrainBoostExpiresUnix", "MoneyBoostExpiresUnix", "PausedBoosts", "Workshop", "WorkshopFxOff", "WingPowerLifetime", "Bundles",
	"Snowflakes", "FrostGift", "FrostBought", "GodLuck", "FrostSeen",
	"Airship", -- AirshipServer.Offer's view of the save field
	"Offline", -- not a save field: what the time away pays (OfflineServer.Offer)
}
local IS_SNAPSHOT_KEY: { [string]: boolean } = {}
for _, k in SNAPSHOT_KEYS do
	IS_SNAPSHOT_KEY[k] = true
end

-- Attributes that mirror the save field of the same name (CONTRACTS 5).
local DATA_ATTRIBUTES = {
	"Stardust", "WingPower", "WingTier", "EquippedWingTier", "MultiPetTier", "BagCapacity", "MaxPedestals",
	"RestedSeconds", "AwaySeconds", "BestZone", "SeenZone", "FtueStep",
	"GodLuck", -- every client sees the potion's glow on its drinker
	"SpeedPctBonus", -- the launch card's "Lands in"
}

-- Safe defaults set on PlayerAdded (only where still nil, so another system's earlier write is kept). Fail-closed
-- DataLoaded / RandomItemsRestricted / PaidTradingAllowed are always forced. AssignedPlotIndex 0 = not assigned yet.
local DEFAULT_ATTRIBUTES: { [string]: any } = {
	Stardust = T.Stardust, WingPower = T.WingPower, WingTier = T.WingTier, EquippedWingTier = T.EquippedWingTier,
	MultiPetTier = T.MultiPetTier, BagCapacity = T.BagCapacity, MaxPedestals = T.MaxPedestals,
	EffectiveLuck = 1, LuckShown = 1, RunLuckX = 1, TrainX = 1, AssignedPlotIndex = 0, ActiveState = "Hub",
	RestedSeconds = 0, AwaySeconds = 0, BestZone = 0, SeenZone = 0, FtueStep = 0, PetCount = 0, EquippedPetSpecies = "",
	EquippedPetScale = 1, EquippedPetMut = "None", Training = false, VIP = false, GodLuck = 0,
}

-- Dictionaries whose keys must be strings (number keys would turn them into JSON arrays). PlotSlots stays a 1..10 array.
local MAP_FIELDS = {
	"OwnedPets", "UnlockedIndexIds", "IndexBest", "ClaimedIndexRewards", "AutoDeleteRarities", "ClaimedMilestones", "Trails",
	"UpgradesBought", "Levels", "IslandChestClaims", "FunnelSteps", "Receipts", "WorkshopFxOff", "Bundles", "FrostBought",
}

-- Ordered, never edited after release: MIGRATIONS[n](data) upgrades a Schema n save to n + 1.
-- THE RULE for every later change of what an old save means (a level that counts double, a field read in another way): raise Schema in
-- ProfileTemplate and do it here, never by a mark inside the save alone. For a while after an update older servers still run: one that meets a save with a
-- higher Schema leaves it alone and sends him to a new server (MSG_NEWER); one that meets only an unknown mark drops it, and the next new server counts
-- again. (Levels.V2 is such a mark; harmless, as no server from before it was ever public.) A new field with its default needs no new Schema.
local MIGRATIONS: { [number]: (any) -> () } = {}

local ProfileManager = {}
ProfileManager.Loaded = Signal.new() -- (player, data) after the profile is Ready and attributes are synced
ProfileManager.Releasing = Signal.new() -- (player, data) on leave, before the final save; handlers must not yield

local ctx: any = nil
local ProfileStore: any = nil
local store: any = nil
local snapshotRemote: any = nil

local profiles: { [Player]: any } = {}
local runtimes: { [Player]: { [string]: any } } = {}
local handled: { [Player]: boolean } = {}
local pending: { [Player]: any } = {} -- true = full snapshot, else { [key] = true }
local flushQueued = false
local dirty: { [Player]: boolean } = {}
local lastExtraSave: { [Player]: number } = {}
local lastStoreError: { [string]: number } = {} -- profile key -> os.clock() of the latest ProfileStore error
local saveSeq = 0

local function deepCopy(v: any): any
	if type(v) ~= "table" then
		return v
	end
	local out = {}
	for k, x in v do
		out[k] = deepCopy(x)
	end
	return out
end

local function finiteNonNeg(v: any, default: number): number
	if type(v) ~= "number" or v ~= v or v == math.huge or v == -math.huge then
		return default
	end
	return math.max(0, v)
end

local function positive(n: any): boolean
	return type(n) == "number" and n == n and n > 0 and n ~= math.huge
end

local function countPets(data: any): number
	local n = 0
	for _ in data.OwnedPets do
		n += 1
	end
	return n
end

-- Pets whose species PetsConfig no longer knows stay saved untouched but are skipped by every reader.
local function knownPet(pet: any): boolean
	return type(pet) == "table" and PetsConfig.ById[pet.SpeciesId] ~= nil
end

local function equippedPet(data: any): any
	local uid = data.EquippedPets[1]
	local pet = if uid then data.OwnedPets[uid] else nil
	return if knownPet(pet) then pet else nil
end

-- ProfileStore's Reconcile rule for any table: fill missing string keys from the template, recursing into tables.
local function reconcile(target: any, template: any)
	for k, v in template do
		if type(k) == "string" then
			if target[k] == nil then
				target[k] = deepCopy(v)
			elseif type(target[k]) == "table" and type(v) == "table" then
				reconcile(target[k], v)
			end
		end
	end
end

-- Client copy of OwnedPets: unknown species hidden, unknown SizeTier / MutMod read as Normal / None.
local function readablePets(owned: any): any
	local out = {}
	for uid, pet in owned do
		if knownPet(pet) then
			local c = deepCopy(pet)
			if not SIZES[c.SizeTier] then
				c.SizeTier = "Normal"
				c.SizeMult = SIZES.Normal.Scale
			end
			if not MUTATIONS[c.MutMod] then
				c.MutMod = "None"
			end
			out[uid] = c
		end
	end
	return out
end

-- Calls a function of an optional (later-wave) module; nil when the module/function is missing or errors.
local function callOptional(moduleName: string, fnName: string, ...: any): any
	local m = ctx and ctx.Get(moduleName)
	local f = if m then m[fnName] else nil
	if type(f) ~= "function" then
		return nil
	end
	local ok, v = pcall(f, ...)
	return if ok then v else nil
end

local function logEconomy(fnName: string, player: Player, currency: string, amount: number, balance: number, txType: string, sku: string?)
	local am = ctx and ctx.Get("AnalyticsManager")
	if am and type(am[fnName]) == "function" then
		pcall(am[fnName], player, currency, amount, balance, txType, sku)
	end
end

local function stringKeys(map: any)
	local moved = {}
	for k, v in map do
		if type(k) ~= "string" then
			table.insert(moved, { k, v })
		end
	end
	for _, kv in moved do
		map[kv[1]] = nil
		map[tostring(kv[1])] = kv[2]
	end
end

local function migrate(data: any)
	local v = if type(data.Schema) == "number" then data.Schema else CURRENT_SCHEMA
	while v < CURRENT_SCHEMA do
		local step = MIGRATIONS[v]
		if step then
			step(data)
		end
		v += 1
		data.Schema = v
	end
end

-- Repairs a loaded save in place: template types, finite non-negative numbers, config ranges, dangling pet references,
-- capped logs, string map keys. Pet records are never deleted and unknown SizeTier / MutMod strings never rewritten (a
-- config rename must not wipe inventories); an unknown-species pet only leaves the equip slot / pedestal for the bag.
-- Returns how many pets have an unknown species.
local function sanitize(data: any): number
	for k, def in T do
		if type(data[k]) ~= type(def) then
			data[k] = deepCopy(def)
		elseif type(def) == "number" then
			data[k] = finiteNonNeg(data[k], def)
		end
	end
	-- Day 17 (owner: "dont automatically spawn the player on the flying section, spawn them mid flight, give them a good
	-- pet"): IntroDone = this profile's first-session intro flight and its starter pet are behind it (FlightServer saves it
	-- with the pet). Not in the frozen template: saves from before it count as done once they flew, own a pet or finished
	-- the tutorial, so returning players never see the intro or get the pet.
	if type(data.IntroDone) ~= "boolean" then
		data.IntroDone = data.TutorialDone == true or data.TotalFlights > 0 or next(data.OwnedPets) ~= nil
	end
	if data.Settings.MusicOn == false and data.Settings.MusicVolume == nil then -- the music switch of Day 1 to 10
		data.Settings.MusicVolume = 0
	end
	for k, def in SettingsConfig.Defaults do
		if type(data.Settings[k]) ~= type(def) then
			data.Settings[k] = def
		end
	end

	data.WingTier = math.clamp(math.floor(data.WingTier), 1, #WingsConfig.List)
	data.EquippedWingTier = math.clamp(math.floor(data.EquippedWingTier), 1, data.WingTier)
	data.MultiPetTier = math.clamp(math.floor(data.MultiPetTier), 1, MAX_MULTI_PET_TIER)
	data.MaxPedestals = math.clamp(math.floor(data.MaxPedestals), T.MaxPedestals, MAX_PEDESTALS)
	data.BagCapacity = math.max(math.floor(data.BagCapacity), T.BagCapacity)
	data.BestZone = math.clamp(math.floor(data.BestZone), 0, #ZonesConfig.List)
	data.SeenZone = math.clamp(math.floor(data.SeenZone), data.BestZone, #ZonesConfig.List)
	data.OverdriveCharge, data.OverdriveRemaining = nil, nil -- the charge of saves from before 2026-12-24
	data.PityCounter = nil -- of saves from before 2027-01-02 (owner: "no need for a pity system")
	data.GuaranteedMinTier = math.min(math.floor(data.GuaranteedMinTier), #PetsConfig.RarityOrder)
	data.RestedSeconds = math.min(data.RestedSeconds, 24 * 3600)
	data.AwaySeconds = math.min(data.AwaySeconds, 24 * 3600)
	data.OfflineDoubles = math.floor(data.OfflineDoubles)
	data.PetUidCounter = math.floor(data.PetUidCounter)
	data.SaveAllCredits = math.floor(data.SaveAllCredits) -- the loop above already made it finite and not negative
	for key, rest in data.PausedBoosts do
		rest = math.floor(finiteNonNeg(rest, 0))
		data.PausedBoosts[key] = if ShopConfig.Pausable[key] and rest > 0 then rest else nil
	end
	data.Landings = math.floor(data.Landings)
	data.Snowflakes = math.floor(data.Snowflakes)
	data.GodLuck = math.floor(data.GodLuck)

	for _, f in MAP_FIELDS do
		stringKeys(data[f])
	end
	-- the pen's and the tree's levels: whole and in range. A save from before 2027-01-01 had 15 and 13 small steps (and ladders for training, bag
	-- and space, which are gone): it keeps the last of the new ones that gives no more than it had. V2 = 1: the tree had 8 levels, one of them is
	-- two of the 16 it has now (V2 = 2)
	local levels = data.Levels
	local old = if levels.V2 == nil then levels else nil
	if levels.V2 == 1 then
		levels.Luck = 2 * finiteNonNeg(levels.Luck, 0)
	end
	data.Levels = { V2 = 2 }
	for _, l in ShopConfig.Ladders do
		local n = math.floor(finiteNonNeg(levels[l.Key], 0))
		if old then
			local had = l.Old[math.min(n, #l.Old - 1) + 1]
			n = 0
			while n < #l.Costs and l.Values[n + 2] <= had do
				n += 1
			end
		end
		data.Levels[l.Key] = math.min(n, #l.Costs)
	end
	data.BagCapacity = math.max(data.BagCapacity, ShopConfig.PenBag(data.Levels.Income))
	-- Wing Workshop: whole levels 0..16. Everything ever
	-- earned is at least the balance, so a save from before the lifetime total starts it at its balance.
	for _, stat in WorkshopConfig.Stats do
		data.Workshop[stat] = math.min(math.floor(finiteNonNeg(data.Workshop[stat], 0)), WorkshopConfig.MaxLevel)
	end
	data.WingPowerLifetime = math.max(data.WingPowerLifetime, data.WingPower)

	local unknown = 0
	for _, pet in data.OwnedPets do
		local def = if type(pet) == "table" then PetsConfig.ById[pet.SpeciesId] else nil
		if not def then
			unknown += 1
		else
			pet.Rarity = def.Rarity
			pet.SizeTier = PetsConfig.SizeAlias[pet.SizeTier] or pet.SizeTier -- Day 17: Giant became Massive
			if SIZES[pet.SizeTier] then
				pet.SizeMult = SIZES[pet.SizeTier].Scale
			end
			pet.Level = math.max(1, math.floor(finiteNonNeg(pet.Level, 1)))
			pet.AcquiredUnix = finiteNonNeg(pet.AcquiredUnix, 0)
			pet.Locked = pet.Locked == true
		end
	end

	-- a pet is in exactly one place: the equip slot, one pedestal, or the bag
	local used: { [string]: boolean } = {}
	local equipped = {}
	for _, uid in data.EquippedPets do
		if type(uid) == "string" and knownPet(data.OwnedPets[uid]) and not used[uid] and #equipped < MAX_EQUIPPED then
			used[uid] = true
			table.insert(equipped, uid)
		end
	end
	data.EquippedPets = equipped
	-- PlotSlots: dense array 1..10 (CONTRACTS 6); string keys "1".."10" from older saves are read too
	local slots: { any } = table.create(MAX_PEDESTALS)
	for k = 1, MAX_PEDESTALS do
		local src = data.PlotSlots[k] or data.PlotSlots[tostring(k)]
		local rec: any = if type(src) == "table" then src else {}
		local uid = rec.PetUid
		if type(uid) ~= "string" or (uid ~= "" and (not knownPet(data.OwnedPets[uid]) or used[uid])) then
			uid = ""
		elseif uid ~= "" then
			used[uid] = true
		end
		slots[k] = {
			PetUid = uid,
			PendingStardust = finiteNonNeg(rec.PendingStardust, 0),
			LastTickUnix = finiteNonNeg(rec.LastTickUnix, 0),
		}
	end
	data.PlotSlots = slots

	local history = {}
	for _, e in ipairs(data.RollHistory) do
		if type(e) == "table" then
			table.insert(history, e)
		end
	end
	while #history > EventsConfig.RollHistoryCap do
		table.remove(history, 1)
	end
	data.RollHistory = history

	local order = {}
	for _, id in ipairs(data.ReceiptOrder) do
		if type(id) == "string" then
			table.insert(order, id)
		end
	end
	while #order > EventsConfig.ReceiptOrderCap do
		local old = table.remove(order, 1)
		if old then
			data.Receipts[old] = nil -- trimmed receipts were granted long ago; Roblox never re-sends them
		end
	end
	data.ReceiptOrder = order
	return unknown
end

-- A loaded save ready for use: a copy of it, migrated, with every missing field and repaired. maker = it is his who has the admin panel.
-- Returns it and how many pets have an unknown species.
local function repair(saved: any, maker: boolean): (any, number)
	local copy = deepCopy(saved)
	migrate(copy)
	local uncounted, unmarked = copy.StardustLifetime == nil, copy.Admin == nil
	reconcile(copy, T)
	local unknown = sanitize(copy)
	if uncounted then
		BoardRules.Begin(copy)
	end
	if unmarked and maker and copy.TotalFlights > 0 then
		copy.Admin = true -- his panel is older than the boards: this save may have been changed with it
	end
	return copy, unknown
end

-- Fail-closed policy: restricted until PolicyService confirms otherwise. Studio: workspace attribute
-- DebugPolicyFail = true simulates a PolicyService outage.
local function fetchPolicy(player: Player)
	for attempt = 1, math.huge do
		local ok, info = pcall(PolicyService.GetPolicyInfoForPlayerAsync, PolicyService, player)
		if player.Parent ~= Players then
			return
		end
		local simulatedFail = RunService:IsStudio() and workspace:GetAttribute("DebugPolicyFail") == true
		if ok and type(info) == "table" and not simulatedFail then
			player:SetAttribute("RandomItemsRestricted", info.ArePaidRandomItemsRestricted ~= false)
			player:SetAttribute("PaidTradingAllowed", info.IsPaidItemTradingAllowed == true)
			return
		end
		if attempt == POLICY_ATTEMPTS then
			warn("[ProfileManager] PolicyService failed " .. POLICY_ATTEMPTS .. "x for " .. player.Name .. ": staying fail-closed until it answers")
		end
		task.wait(math.min(2 ^ attempt, 60))
	end
end

-- the same account was here a moment ago (a second device): its save is let go at the end of the step, or is still being loaded
local loading: { [number]: boolean } = {} -- UserId
local function stillOpen(player: Player): boolean
	if loading[player.UserId] then
		return true
	end
	for p in profiles do
		if p ~= player and p.UserId == player.UserId then
			return true
		end
	end
	return false
end

local function loadPlayer(player: Player)
	if handled[player] then
		return
	end
	handled[player] = true
	for name, v in DEFAULT_ATTRIBUTES do
		if player:GetAttribute(name) == nil then
			player:SetAttribute(name, v)
		end
	end
	player:SetAttribute("DataLoaded", false)
	player:SetAttribute("RandomItemsRestricted", true)
	player:SetAttribute("PaidTradingAllowed", false)
	task.spawn(fetchPolicy, player)

	local key = KEY_PREFIX .. player.UserId
	local started = os.clock()
	while stillOpen(player) and player.Parent == Players and os.clock() - started < LOAD_DEADLINE do
		task.wait()
	end
	local profile = nil
	if not stillOpen(player) then
		loading[player.UserId] = true
		local ok, got = pcall(store.StartSessionAsync, store, key, {
			Cancel = function()
				return player.Parent ~= Players or os.clock() - started > LOAD_DEADLINE
			end,
		})
		loading[player.UserId] = nil
		if ok then
			profile = got
		else
			warn(`[ProfileManager] {got}`)
		end
	end
	local failed = (lastStoreError[key] or -math.huge) >= started
	lastStoreError[key] = nil
	if player.Parent ~= Players then
		handled[player] = nil -- left while loading: releasePlayer's cleanup already ran
		if profile then
			profile:EndSession()
		end
		return
	end
	if profile == nil then
		-- Locked (another server kept the session) or Failed (DataStore errors): no session, nothing written
		if not ProfileStore.IsClosing then
			warn(`[ProfileManager] {if failed then "Failed" else "Locked"} load for {player.Name} ({key})`)
			player:Kick(if failed then MSG_FAILED else MSG_LOCKED)
		end
		return
	end
	-- Studio QA seam (tools/workshop_e2e.py): ServerStorage TestOldSave (a save as JSON) stands in for the loaded save, so
	-- an old save takes the real load path below; Studio has its own store (ProfileStore's mock without API access)
	local oldSave = if RunService:IsStudio() then game:GetService("ServerStorage"):GetAttribute("TestOldSave") else nil
	if type(oldSave) == "string" and oldSave ~= "" then
		profile.Data = game:GetService("HttpService"):JSONDecode(oldSave)
	end
	if (tonumber(profile.Data.Schema) or 0) > CURRENT_SCHEMA then
		profile:EndSession() -- untouched data, so the release write keeps the newer schema intact
		player:Kick(MSG_NEWER)
		return
	end

	profile:AddUserId(player.UserId)
	-- migrate + reconcile + repair a copy; the live table is swapped only when every step succeeded, so a throwing
	-- step ends the session with the save untouched instead of leaving it open with DataLoaded = false
	local okRepair, repaired, unknown = pcall(repair, profile.Data, player.UserId == game.CreatorId)
	if not okRepair then
		warn(`[ProfileManager] load repair failed for {player.Name} ({key}): {repaired}`)
		profile:EndSession()
		player:Kick(MSG_FAILED)
		return
	end
	local data = repaired
	profile.Data = data
	if unknown > 0 then
		warn(`[ProfileManager] {unknown} pet(s) of unknown species kept (hidden) for {player.Name}`)
	end
	ProfileManager.Runtime(player).Away = ProfileManager.BankAway(data, os.time())

	-- SaveNow sentinel: this session's id + a sequence number ride along every save in the key metadata
	profile.RobloxMetaData.SaveSession = profile.SessionLoadCount
	profile.RobloxMetaData.SaveSeq = 0

	-- every save (autosave, extra, final, shutdown) stamps the last-seen time and adds play time
	local playMark = os.clock()
	profile.OnSave:Connect(function()
		data.LastLogoutUnix = os.time()
		local c = os.clock()
		data.PlaytimeSeconds += math.max(0, c - playMark)
		playMark = c
	end)
	-- the server shuts down or another one takes the save: this fires before the last write, while PlayerRemoving may come after it
	-- (or never). On a normal leave releasePlayer has done it and cleared profiles[player]
	profile.OnLastSave:Connect(function()
		if profiles[player] == profile then
			ProfileManager.Releasing:Fire(player, data)
		end
	end)
	profile.OnSessionEnd:Connect(function()
		if profiles[player] ~= profile then
			return -- our own EndSession on leave
		end
		profiles[player] = nil
		if player.Parent == Players then
			player:SetAttribute("DataLoaded", false)
			if not ProfileStore.IsClosing then
				player:Kick(MSG_SESSION_ENDED)
			end
		end
	end)

	profiles[player] = profile
	lastExtraSave[player] = os.clock()
	ProfileManager.SyncAttributes(player)
	-- Day 17: set before DataLoaded, so FlightClient never opens the pad scene for a player whose intro flight is coming
	player:SetAttribute("IntroPending", data.IntroDone == false)
	player:SetAttribute("DataLoaded", true)
	ProfileManager.PushSnapshot(player, nil)
	ProfileManager.Loaded:Fire(player, data)
	local am = ctx.Get("AnalyticsManager")
	if am and type(am.LogFunnel) == "function" then
		pcall(am.LogFunnel, player, "SaveLoaded")
	end
end

local function releasePlayer(player: Player)
	local profile = profiles[player]
	if profile then
		ProfileManager.Releasing:Fire(player, profile.Data)
	end
	-- deferred so the other PlayerRemoving handlers of this frame still write into the final save
	task.defer(function()
		local p = profiles[player]
		profiles[player] = nil
		if p then
			p:EndSession()
		end
		runtimes[player] = nil
		pending[player] = nil
		dirty[player] = nil
		lastExtraSave[player] = nil
		handled[player] = nil
	end)
end

-- What the client sees for one snapshot key: hidden unknown pets, MaxPedestals with the VIP pedestal, the bonus for time away.
local function snapValue(player: Player, data: any, k: string): any
	if k == "OwnedPets" then
		return readablePets(data.OwnedPets)
	elseif k == "MaxPedestals" then
		return ProfileManager.MaxPedestals(player)
	elseif k == "Offline" then
		return callOptional("OfflineServer", "Offer", player)
	elseif k == "Airship" then
		return callOptional("AirshipServer", "Offer", player)
	end
	return deepCopy(data[k])
end

local function flushSnapshots()
	flushQueued = false
	local batch = pending
	pending = {}
	for player, keys in batch do
		local data = ProfileManager.GetData(player)
		if data and player.Parent == Players then
			local full = keys == true
			local snap = {}
			if not full and (data.RestedSeconds > 0 or data.AwaySeconds > 0) then
				keys.Offline = true -- pets, levels, wings and passes all change what the waiting bonus pays
			end
			if full then
				for _, k in SNAPSHOT_KEYS do
					snap[k] = snapValue(player, data, k)
				end
			else
				for k in keys do
					snap[k] = snapValue(player, data, k)
				end
			end
			snapshotRemote:FireClient(player, snap, full)
		end
	end
end

-- Live save table (mutate in place, then PushSnapshot). nil until loaded and after the session ends.
function ProfileManager.GetData(player: Player): any
	local p = profiles[player]
	return if p then p.Data else nil
end

function ProfileManager.WaitForData(player: Player, timeout: number?): any
	local deadline = os.clock() + (timeout or 10)
	while true do
		local data = ProfileManager.GetData(player)
		if data then
			return data
		end
		if os.clock() >= deadline or player.Parent ~= Players then
			return nil
		end
		task.wait(0.1)
	end
end

-- Banks the time since the save's last stamp, as of the server's clock `now`, and returns it (OfflineServer pays it). A clock
-- behind the stamp gives nothing, and neither bank passes the cap, so no clock jump and no run of quick joins adds time.
function ProfileManager.BankAway(data: any, now: number): number
	local away = if data.LastLogoutUnix > 0 then math.max(0, now - data.LastLogoutUnix) else 0
	for _, bank in { "RestedSeconds", "AwaySeconds" } do
		data[bank] = math.max(data[bank], math.min(data[bank] + away, EventsConfig.Rested.CapSeconds))
	end
	data.LastLogoutUnix = now
	return away
end

-- Unsaved per-session state, cleared on leave. Known fields (unix seconds, compared with os.time()):
-- PersonalBoostUntil, PersonalBoostLuck (+ PersonalBoostName, set by EventServer). Away = the seconds
-- this player was gone before the visit.
function ProfileManager.Runtime(player: Player): { [string]: any }
	local rt = runtimes[player]
	if not rt then
		rt = {}
		if player.Parent == Players then
			runtimes[player] = rt
		end
	end
	return rt
end

function ProfileManager.AddStardust(player: Player, n: number, txType: string, sku: string?): number
	local data = ProfileManager.GetData(player)
	if not data then
		return 0
	end
	if not positive(n) then
		return data.Stardust
	end
	data.Stardust += n
	player:SetAttribute("Stardust", data.Stardust)
	ProfileManager.PushSnapshot(player, { "Stardust" })
	if txType ~= "IAP" then
		data.StardustLifetime += n -- the hub's board counts what he earned, not what he bought
	end
	logEconomy("LogSource", player, "Stardust", n, data.Stardust, txType, sku)
	return data.Stardust
end

-- Refuses non-finite, negative and unaffordable amounts. No yields: callers check, spend and grant atomically.
function ProfileManager.SpendStardust(player: Player, n: number, txType: string, sku: string): boolean
	local data = ProfileManager.GetData(player)
	if not data or type(n) ~= "number" or n ~= n or n < 0 or n == math.huge or data.Stardust < n then
		return false
	end
	if n == 0 then
		return true
	end
	data.Stardust -= n
	player:SetAttribute("Stardust", data.Stardust)
	ProfileManager.PushSnapshot(player, { "Stardust" })
	logEconomy("LogSink", player, "Stardust", n, data.Stardust, txType, sku)
	return true
end

function ProfileManager.AddWingPower(player: Player, n: number, sku: string?): number
	local data = ProfileManager.GetData(player)
	if not data then
		return 0
	end
	if not positive(n) then
		return data.WingPower
	end
	data.WingPower += n
	data.WingPowerLifetime += n
	player:SetAttribute("WingPower", data.WingPower)
	ProfileManager.PushSnapshot(player, { "WingPower" })
	logEconomy("LogSource", player, "WingPower", n, data.WingPower, "Gameplay", sku) -- Day 14: TrainFlap / TrainAfk
	return data.WingPower
end

-- Wing Workshop purchases. Lowers the balance, never WingPowerLifetime (luck reads that). Same rules as SpendStardust.
function ProfileManager.SpendWingPower(player: Player, n: number, sku: string): boolean
	local data = ProfileManager.GetData(player)
	if not data or type(n) ~= "number" or n ~= n or n < 0 or n == math.huge or data.WingPower < n then
		return false
	end
	if n == 0 then
		return true
	end
	data.WingPower -= n
	player:SetAttribute("WingPower", data.WingPower)
	ProfileManager.PushSnapshot(player, { "WingPower" })
	logEconomy("LogSink", player, "WingPower", n, data.WingPower, "Shop", sku)
	return true
end

function ProfileManager.SyncAttributes(player: Player)
	local data = ProfileManager.GetData(player)
	if not data then
		return
	end
	for _, name in DATA_ATTRIBUTES do
		player:SetAttribute(name, data[name])
	end
	player:SetAttribute("MaxPedestals", ProfileManager.MaxPedestals(player))
	player:SetAttribute("PetCount", countPets(data))
	local pet = equippedPet(data)
	player:SetAttribute("EquippedPetSpecies", if pet then pet.SpeciesId else "")
	player:SetAttribute("EquippedPetScale", if pet then (SIZES[pet.SizeTier] or SIZES.Normal).Scale else 1)
	player:SetAttribute("EquippedPetMut", if pet and MUTATIONS[pet.MutMod] then pet.MutMod else "None")
	-- Wing Workshop, for other clients (wing size and effects): levels as "<size>,<speed>,<glide>", switched-off effects
	local w, off = data.Workshop, {}
	for id in data.WorkshopFxOff do
		table.insert(off, id)
	end
	table.sort(off)
	player:SetAttribute("Workshop", table.concat({ w.WingSize, w.TopSpeed, w.Glide }, ","))
	player:SetAttribute("WorkshopFxOff", table.concat(off, ","))
	player:SetAttribute("SnowTrail", data.Trails.Snow == true) -- Frostfall's snow off the wings (Flight/WorkshopFx)
	ProfileManager.RecomputeLuck(player)
end

-- Unlocked pedestals: saved MaxPedestals + the VIP pass pedestal (never saved, so it ends with the pass), cap 10.
-- Never yields (MonetizationServer answers from its join cache).
function ProfileManager.MaxPedestals(player: Player): number
	local data = ProfileManager.GetData(player)
	if not data then
		return T.MaxPedestals
	end
	local vip = tonumber(callOptional("MonetizationServer", "PassPerk", player, "VIP", "Pedestals")) or 0
	return math.clamp(math.floor(data.MaxPedestals + vip), T.MaxPedestals, MAX_PEDESTALS)
end

-- Queues the keys (nil = full snapshot); every call in the same frame is merged into one ProfileSnapshot next frame.
function ProfileManager.PushSnapshot(player: Player, keys: { string }?)
	if not profiles[player] then
		return
	end
	dirty[player] = true
	local p = pending[player]
	if keys == nil then
		pending[player] = true
	elseif p ~= true then
		local set = p or {}
		for _, k in keys do
			if IS_SNAPSHOT_KEY[k] then
				set[k] = true
			end
		end
		if next(set) == nil then
			return
		end
		pending[player] = set
	end
	if not flushQueued then
		flushQueued = true
		task.delay(0, flushSnapshots)
	end
end

-- His luck at home: every boost that runs as a times number, all multiplied (LuckMath.EffectiveLuck); sets the attributes. In a flight
-- RunLuckX and the section's own luck come on top (FlightServer, PetsConfig.SectionLuck).
function ProfileManager.RecomputeLuck(player: Player): number
	local data = ProfileManager.GetData(player)
	if not data then
		return 1
	end
	local now = os.time()
	local rt = runtimes[player] or {}
	local pet = equippedPet(data)
	local vip = tonumber(callOptional("MonetizationServer", "PassPerk", player, "VIP", "LuckAdd")) or 0
	local wings = tonumber(callOptional("MonetizationServer", "PassPerk", player, "LuckyWings", "LuckAdd")) or 0
	local luck = LuckMath.EffectiveLuck({
		Pet = if pet then 1 + PetsConfig.EquipStatsFor(pet.SpeciesId, pet.SizeTier, pet.MutMod).Luck else 1,
		SkyEvent = tonumber(callOptional("EventServer", "LuckFor", player, 0)) or 1,
		Daily = if data.DailyLuckExpiresUnix > now then EventsConfig.DailyLuckX(data.DailyLuckAdd) else 1,
		Vip = 1 + vip,
		LuckyWings = 1 + wings,
		Potion = if data.PotionLuckExpiresUnix > now then 1 + ShopConfig.LuckPotion.LuckAdd else 1,
		Friends = tonumber(callOptional("FriendServer", "LuckFor", player)) or 1,
		Gust = if (tonumber(rt.PersonalBoostUntil) or 0) > now then tonumber(rt.PersonalBoostX) or 1 else 1,
		Sections = LuckMath.MilestoneX(data.LuckAddBonus),
		Tree = (ShopConfig.LadderValue("Luck", data.Levels)),
		WingPower = LuckMath.WingPowerLuck(data.WingPowerLifetime), -- Wing Workshop: spending never lowers luck
	})
	player:SetAttribute("EffectiveLuck", luck)
	player:SetAttribute("LuckShown", luck) -- the same number under the name the screens read
	return luck
end

-- Saves now and yields until a save that contains every change made before this call is confirmed (or ~10 s).
-- Confirmation = the key metadata written by that save carries this session's id and a sequence >= ours, so an
-- older in-flight save, a failed save or a session lost to another server never counts.
function ProfileManager.SaveNow(player: Player): boolean
	local profile = profiles[player]
	if not profile or not profile:IsActive() then
		return false
	end
	saveSeq += 1
	local seq = saveSeq
	profile.RobloxMetaData.SaveSeq = seq
	local confirmed = false
	local conn = profile.OnAfterSave:Connect(function()
		local ok, meta = pcall(function()
			return profile.KeyInfo:GetMetadata()
		end)
		if ok and type(meta) == "table" and meta.SaveSession == profile.SessionLoadCount
			and (tonumber(meta.SaveSeq) or -1) >= seq then
			confirmed = true
		end
	end)
	dirty[player] = nil
	lastExtraSave[player] = os.clock()
	profile:Save()
	local deadline = os.clock() + SAVE_TIMEOUT
	while not confirmed and os.clock() < deadline do
		task.wait(0.1)
	end
	conn:Disconnect()
	return confirmed
end

-- AdminServer: this save begins anew. He is sent out, and is a new player at his next join
function ProfileManager.StartOver(player: Player)
	local data = ProfileManager.GetData(player)
	if data then
		table.clear(data)
		for k, v in deepCopy(T) do
			data[k] = v
		end
		player:Kick("Fresh start! Join again.")
	end
end

function ProfileManager.Init(c: any)
	ctx = c
	local module = ServerScriptService:FindFirstChild("ProfileStore")
	assert(module and module:IsA("ModuleScript"), "[ProfileManager] ServerScriptService.ProfileStore missing")
	ProfileStore = require(module) :: any -- required here, not at the top: ProfileStore starts DataStore work on require
	store = ProfileStore.New(if RunService:IsStudio() then STUDIO_STORE else LIVE_STORE, ProfileTemplate)
	ProfileStore.OnError:Connect(function(_message: string, storeName: string, key: string)
		if storeName == store.Name then
			lastStoreError[key] = os.clock()
		end
	end)
	snapshotRemote = c.Remotes.Get("ProfileSnapshot")
	Players.PlayerAdded:Connect(loadPlayer)
	Players.PlayerRemoving:Connect(releasePlayer)
end

function ProfileManager.Start(_c: any)
	for _, player in Players:GetPlayers() do
		task.spawn(loadPlayer, player)
	end
	while true do
		task.wait(1)
		local t0 = ctx.PerfStats.Begin()
		local now = os.clock()
		for player, profile in table.clone(profiles) do
			pcall(ProfileManager.RecomputeLuck, player)
			if dirty[player] and now - (lastExtraSave[player] or 0) >= EXTRA_SAVE_GAP and profile:IsActive() then
				dirty[player] = nil
				lastExtraSave[player] = now
				profile:Save()
			end
		end
		ctx.PerfStats.End("ProfileManager", t0)
	end
end

return ProfileManager
