--!strict
-- MonetizationServer (S1, Wave 2): Game Passes, Developer Products and the PromptPurchase HubAction (CONTRACTS 4, 7).
-- Passes: one ownership check per player on join (UserOwnsGamePassAsync, 3 tries with backoff; an API failure stays
-- "unknown" and is retried until there is one, never cached as "not owned"), refreshed by PromptGamePassPurchaseFinished.
-- HasPass / PassPerk answer from that cache and never yield (HubServer's 1 Hz tick and RecomputeLuck call them).
-- Id == 0 = not created on the site yet = not owned. Benefits are re-derived, never stacked: VIP attribute, the VIP
-- pedestal (ProfileManager.MaxPedestals + HubServer.RefreshPedestals) and VIP luck (RecomputeLuck reads PassPerk).
-- Studio test hook: only in Studio, ServerStorage attribute TestGrantAllPasses = true makes every pass owned, and a text of
-- pass keys ("VIP,AutoLaunch") these.
-- Products: the one ProcessReceipt. Unknown product / absent player / unloaded data / receipt in flight ->
-- NotProcessedYet. Grant + Receipts[PurchaseId] + ReceiptOrder happen in one non-yielding step, then PurchaseGranted
-- only after ProfileManager.SaveNow confirms; a failed save returns NotProcessedYet and the in-memory record makes the
-- retry idempotent. PromptPurchase refuses Id == 0 ("Coming soon") and paid random items (RandomLuck) while the
-- player's RandomItemsRestricted attribute is not false (PolicyService, fail-closed in ProfileManager).
-- Fly & Save Pets: the SaveAllThree product (GRANTS, CONTRACTS 13) saves all three pets of a landing's rescue offer;
-- Studio: TestReceipt = "SaveAllThree:<id>" runs it against the first player's offer.
-- Day 22 one-time boosts (ShopConfig.CashPacks / TrainBoost / MoneyBoost): CashPack and CashPackBig pay money at once,
-- TrainBoost15 and MoneyBoost15 push a saved expiry time 15 minutes on (a second one adds its time, as the luck potion).
-- HubServer's trainX reads the first; the second answers here: HasPass("DoubleStardust") is true while it runs.
-- 2026-12-23: bundles (ShopConfig.Bundles, one of each per player, kept in the profile's Bundles) and the Release Bundle's
-- limited stock (the section "limited stock" below).
-- 2026-12-27: the Winter Egg (EventsConfig.WinterEgg) is rolled inside its grant, in the same step that writes the receipt.
-- API (CONTRACTS 7): HasPass, PassPerk.
local Players = game:GetService("Players")
local MarketplaceService = game:GetService("MarketplaceService")
local DataStoreService = game:GetService("DataStoreService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local ShopConfig = require(Config:WaitForChild("ShopConfig", 10) :: ModuleScript) :: any
local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any
local WingsConfig = require(Config:WaitForChild("WingsConfig", 10) :: ModuleScript) :: any
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any

type Info = { [string]: any }
type Grant = (Player, any, number?) -> ({ string }, { string }?) -- the save's keys it changed; the species that hatched

local IS_STUDIO = RunService:IsStudio()
local TEST_ATTRIBUTE = "TestGrantAllPasses"
local PASS_TRIES = 3 -- per UserOwnsGamePassAsync query, 2 s then 4 s apart
local PASS_ROUND_GAP = 30 -- s between two rounds for passes whose query kept failing...
local PASS_ROUNDS = 5 -- ...and after so many of them a warning
local PASS_PROOF = { 15, 30, 60, 120 } -- s from one look at Roblox to the next after a pass was bought in here
local DATA_WAIT = 100 -- s; ProfileManager gives up loading after 90 s
local SERVER_EVENT_SECONDS = 900 -- "Server Sky Event (15m)"
local STOCK_STORE = "Constellation_Limited_v1" -- Studio never touches it
local STOCK_EVERY = 45 -- s between two looks at a limited stock (owner's brief: every server at least once a minute)
local STOCK_TRIES = 40 -- a receipt asks for its number this often, 1, 2, 4 ... 30 s apart (18 minutes): Roblox sends a refused one again only when the player joins or buys something
local BUNDLE_KEYS = { "Bundles", "WingTier", "EquippedWingTier", "Stardust", "TrainBoostExpiresUnix", "PausedBoosts" }
local BUNDLE_REASON = {
	Owned = "You already have this bundle", Outgrown = "You have outgrown this bundle", Later = "This bundle opens on your next visit",
	Unread = "Not for sale right now, try again in a minute", SoldOut = "Sold out", HasPart = "You already own a part of this bundle",
}

local MonetizationServer = {}

local ctx: any = nil
local pm: any = nil -- ProfileManager
local notifyRemote: any = nil
local lastPrompt: { [Player]: number } = {} -- os.clock() of the last purchase window
local owned: { [Player]: { [string]: boolean } } = {} -- pass key -> true / false (confirmed); missing key = unknown
local inFlight: { [string]: boolean } = {} -- PurchaseId -> a ProcessReceipt call is running for it
local stockLeft: { [string]: number? } = {} -- bundle key -> how many are left; nil = not known

local PASS_BY_KEY: { [string]: any } = {}
local PASS_BY_ID: { [number]: any } = {}
local PRODUCT_BY_KEY: { [string]: any } = {}
for _, p in ShopConfig.Passes do
	PASS_BY_KEY[p.Key] = p
	if p.Id ~= 0 then
		PASS_BY_ID[p.Id] = p
	end
end
for _, p in ShopConfig.Products do
	PRODUCT_BY_KEY[p.Key] = p
end
local PASS_BUNDLE: { [string]: string } = {} -- pass key -> the bundle that holds it too
for key, b in ShopConfig.Bundles do
	for _, pass in b.Passes or {} do
		PASS_BUNDLE[pass] = key
	end
end

local function callOptional(moduleName: string, fnName: string, ...: any): any
	local m = ctx and ctx.Get(moduleName)
	local f = if type(m) == "table" then m[fnName] else nil
	if type(f) ~= "function" then
		return nil
	end
	local ok, v = pcall(f, ...)
	return if ok then v else nil
end

local function notify(player: Player, kind: string, data: Info)
	if notifyRemote and player.Parent == Players then
		notifyRemote:FireClient(player, kind, data)
	end
end

-- passes -------------------------------------------------------------------------------------------------------------

local function testPass(key: string): boolean
	local v = if IS_STUDIO then ServerStorage:GetAttribute(TEST_ATTRIBUTE) else nil
	return v == true or (type(v) == "string" and table.find(string.split(v, ","), key) ~= nil)
end

-- the pass itself: bought, held by a bought bundle, or given by the Studio test attribute
local function ownsPass(player: Player, key: string): boolean
	if not PASS_BY_KEY[key] then
		return false
	end
	if testPass(key) then
		return true
	end
	local cache = owned[player]
	if cache ~= nil and cache[key] == true then
		return true
	end
	local data = if PASS_BUNDLE[key] and pm then pm.GetData(player) else nil
	return data ~= nil and data.Bundles[PASS_BUNDLE[key]] ~= nil
end

MonetizationServer.OwnsPass = ownsPass -- without the boost: what OfflineServer pays for time away

-- a pass on sale that Roblox has not said yes or no to yet (its check runs at join, and can fail for minutes)
function MonetizationServer.PassUnknown(player: Player, key: string): boolean
	local def, cache = PASS_BY_KEY[key], owned[player]
	return def ~= nil and def.Id ~= 0 and not ownsPass(player, key) and (cache == nil or cache[key] == nil)
end

-- Owned, or lent by the timed 2x Money boost (ShopConfig.MoneyBoost): every money rule asks here, so none of them
-- needs to know about the boost. Never yields.
function MonetizationServer.HasPass(player: Player, key: string): boolean
	if ownsPass(player, key) then
		return true
	end
	if key == ShopConfig.MoneyBoost.Pass then
		local data = if pm then pm.GetData(player) else nil
		return data ~= nil and data.MoneyBoostExpiresUnix > os.time()
	end
	return false
end

-- ShopConfig.PassPerks[key][field] when the pass is owned, else nil.
function MonetizationServer.PassPerk(player: Player, key: string, field: string): number?
	if not MonetizationServer.HasPass(player, key) then
		return nil
	end
	local perks = ShopConfig.PassPerks[key]
	local v = if perks then perks[field] else nil
	return if type(v) == "number" then v else nil
end

-- Idempotent: re-derives every pass benefit from the cache. SyncAttributes writes VIP-aware MaxPedestals and
-- EffectiveLuck; RefreshPedestals returns pets on pedestals the player no longer has to the bag.
local function applyPasses(player: Player)
	if player.Parent ~= Players then
		return
	end
	player:SetAttribute("VIP", MonetizationServer.HasPass(player, "VIP"))
	local have = {}
	for _, def in ShopConfig.Passes do
		if ownsPass(player, def.Key) then
			table.insert(have, def.Key)
		end
	end
	local had = string.split(player:GetAttribute("PassesOwned") or "", ",")
	player:SetAttribute("PassesOwned", table.concat(have, ",")) -- the Shop's OWNED
	if table.find(have, "MultiPet") and not table.find(had, "MultiPet") then
		-- "every landing": the one he looks at too, and the pets that ran away a moment ago come back, as with the token
		callOptional("PetGachaServer", "SaveAll", player, true)
	end
	player:SetAttribute("CatchReach", MonetizationServer.PassPerk(player, "SkyMagnet", "Reach") or 0) -- FlightServer and FlightClient add it to a touch
	if pm and pm.GetData(player) then
		pm.SyncAttributes(player)
		pm.PushSnapshot(player, { "MaxPedestals" })
	end
	-- trim the VIP pedestal only once VIP ownership is known: a failed Marketplace check must not unseat a VIP's pet
	local vip, cache = PASS_BY_KEY.VIP, owned[player]
	if vip == nil or vip.Id == 0 or (cache ~= nil and cache.VIP ~= nil) or testPass("VIP") then
		callOptional("HubServer", "RefreshPedestals", player)
	end
end

-- true / false, or nil when every try failed (unknown: never cached as "not owned").
local function queryPass(player: Player, passId: number): boolean?
	for attempt = 1, PASS_TRIES do
		local ok, res = pcall(MarketplaceService.UserOwnsGamePassAsync, MarketplaceService, player.UserId, passId)
		if ok then
			return res == true
		end
		if attempt < PASS_TRIES and player.Parent == Players then
			task.wait(2 ^ attempt)
		end
	end
	return nil
end

-- "he bought this pass" ------------------------------------------------------------------------------------------------
-- That signal comes from the player's own game, so a cheater can send it without paying. Roblox knows better, but may still answer "no" a
-- while after a real purchase (it keeps its answers). So he has the pass at once, and it is taken back only when the last look still says
-- no. The save remembers the loan (PassLent) until Roblox has said yes: nobody is lent the same pass twice, in no later visit either, and the
-- sale is counted with that yes.

local function give(player: Player, def: any, cache: { [string]: boolean })
	cache[def.Key] = true
	applyPasses(player)
	notify(player, "Reward", { Text = def.Name .. " unlocked!", Key = def.Key })
end

-- Roblox has said yes
local function proved(player: Player, def: any)
	local data = pm.GetData(player)
	if data and data.PassLent[def.Key] then
		data.PassLent[def.Key] = nil
		callOptional("AnalyticsManager", "LogCustom", player, "Purchase_" .. def.Key, def.PriceRobux)
	end
end

local function prove(player: Player, def: any, cache: { [string]: boolean })
	local asking = "Asking" .. def.Key
	if cache[asking] then
		return
	end
	cache[asking] = true
	for _, wait in PASS_PROOF do
		task.wait(wait)
		if owned[player] ~= cache then
			return
		end
		local res = queryPass(player, def.Id)
		if owned[player] ~= cache then
			return
		elseif res then
			if not cache[def.Key] then
				give(player, def, cache)
			end
			proved(player, def)
			break
		elseif res == false and wait == PASS_PROOF[#PASS_PROOF] and cache[def.Key] then
			cache[def.Key] = false
			applyPasses(player)
			warn(`[MonetizationServer] {player.Name}: Roblox knows nothing of the pass {def.Key} that his game says he bought`)
		end
	end
	cache[asking] = nil
end

-- Join: query every live pass, apply the benefits once the profile loads, then go on asking about those without an answer.
local function onJoin(player: Player)
	if owned[player] then
		return
	end
	local cache: { [string]: boolean } = {}
	owned[player] = cache
	local has: { [string]: boolean } = {} -- Roblox's own yes (the cache also says so of a lent one)
	for round = 1, math.huge do
		local unknown = false
		for _, def in ShopConfig.Passes do
			if def.Id ~= 0 and cache[def.Key] == nil then
				-- whoever made the passes owns them all: he plays without (in the live game until ShopConfig.MakerHasPasses), so a test shows the game as a
				-- new player has it. (The receipts test puts a table in Roblox's place and is asked)
				local maker = if IS_STUDIO then typeof(MarketplaceService) == "Instance" else player.UserId == game.CreatorId and not ShopConfig.MakerHasPasses
				local res = if maker then false else queryPass(player, def.Id)
				if owned[player] ~= cache then
					return -- left while querying
				end
				if res == nil then
					unknown = true
				elseif cache[def.Key] == nil then -- a purchase during the query already set true
					cache[def.Key] = res
					has[def.Key] = res
				end
			end
		end
		if round == 1 then
			if not (pm and pm.WaitForData(player, DATA_WAIT)) then
				return
			end
			player:SetAttribute("Returning", (tonumber(pm.Runtime(player).Away) or 0) > 0) -- not the first visit: the Explorer Bundle
		end
		applyPasses(player)
		local data = pm.GetData(player)
		for _, def in ShopConfig.Passes do -- bought in an earlier visit that was over before Roblox said yes
			if data and data.PassLent[def.Key] and has[def.Key] then
				proved(player, def)
			elseif data and data.PassLent[def.Key] and has[def.Key] == false then
				task.spawn(prove, player, def, cache)
			end
		end
		if not unknown then
			return
		elseif round == PASS_ROUNDS then
			warn(`[MonetizationServer] pass ownership still unknown for {player.Name} after {PASS_ROUNDS} rounds`)
		end
		task.wait(PASS_ROUND_GAP)
		if owned[player] ~= cache then
			return
		end
	end
end

local function onPassPurchaseFinished(player: Player, passId: number, purchased: boolean)
	local def = PASS_BY_ID[passId]
	local cache = owned[player]
	if not purchased or not def or not cache or cache[def.Key] then
		return
	end
	local data = pm.WaitForData(player, DATA_WAIT)
	if not data or owned[player] ~= cache or cache[def.Key] then
		return
	end
	if not data.PassLent[def.Key] then
		data.PassLent[def.Key] = true
		give(player, def, cache)
	end
	prove(player, def, cache)
end

-- limited stock ------------------------------------------------------------------------------------------------------
-- Owner, 2026-12-23: "make a exclusive bundle on release that only has a limited amount of a certain pet". One DataStore key a
-- bundle: { Sold = n, By = { [PurchaseId] = number } }. Only a receipt raises it, so it counts paid sales, and a receipt that comes
-- again finds the number it already has. Every server looks each STOCK_EVERY seconds, and once more before it opens a purchase
-- window, and shows what is left as the ReplicatedStorage attribute "Left_<key>". No answer = not known = not for sale.
-- Somebody who paid while the last one went still gets a pet, with the next number. Studio may not use DataStores, so its stock is played: a full one, or what the
-- ServerStorage attribute TestStockLeft says; a test receipt lowers that.

local function showLeft(key: string, left: number?)
	stockLeft[key] = left
	ReplicatedStorage:SetAttribute("Left_" .. key, left)
end

local function playedLeft(key: string): number
	return tonumber(ServerStorage:GetAttribute("TestStockLeft")) or ShopConfig.Bundles[key].Stock
end

local function leftOf(key: string, record: any): number
	return math.max(0, ShopConfig.Bundles[key].Stock - (if record == nil then 0 else record.Sold))
end

local function readStock(key: string)
	if IS_STUDIO then
		showLeft(key, playedLeft(key))
		return
	end
	local ok, left = pcall(function(): any
		return leftOf(key, DataStoreService:GetDataStore(STOCK_STORE):GetAsync(key))
	end)
	if not ok then
		warn(`[MonetizationServer] the stock of {key} cannot be read, so it is not for sale: {left}`)
	end
	showLeft(key, if ok then left else nil)
end

-- this receipt's number (yields), or nil when the store does not answer or the player has left
local function takeNumber(player: Player, key: string, purchaseId: string): number?
	if IS_STUDIO then
		local left = playedLeft(key)
		ServerStorage:SetAttribute("TestStockLeft", math.max(0, left - 1))
		return ShopConfig.Bundles[key].Stock - left + 1
	end
	for try = 1, STOCK_TRIES do
		local number: number? = nil
		local ok, record = pcall(function()
			return DataStoreService:GetDataStore(STOCK_STORE):UpdateAsync(key, function(old: any)
				local rec = if type(old) == "table" then old else { Sold = 0, By = {} }
				if not rec.By[purchaseId] then
					rec.Sold += 1
					rec.By[purchaseId] = rec.Sold
				end
				number = rec.By[purchaseId]
				return rec
			end)
		end)
		if ok and number then
			showLeft(key, leftOf(key, record))
			return number
		end
		warn(`[MonetizationServer] no number for a {key} receipt (try {try}): {record}`)
		showLeft(key, nil) -- nobody else is sold one meanwhile
		if try < STOCK_TRIES then
			task.wait(math.min(2 ^ (try - 1), 30))
		end
		if player.Parent ~= Players then
			break -- the next server he joins gets the receipt
		end
	end
	return nil
end

-- products -----------------------------------------------------------------------------------------------------------

-- a timed boost runs from now, or from the end of the one still running; returns the save field that changed
local function addTime(data: any, field: string, seconds: number): string
	return ShopConfig.AddBoost(data, field, seconds, os.time())
end

-- a cash pack: its base x the best section's gift multiplier, or its minutes of pen income (the Shop prints the same number)
local function payCash(player: Player, data: any, key: string)
	local amount = EventsConfig.Gift(ShopConfig.CashPacks[key], data.BestZone, tonumber(player:GetAttribute("PenPerSec")) or 0)
	assert(amount > 0, "cash pack pays nothing")
	pm.AddStardust(player, amount, "IAP", key)
end

local function cashPack(key: string): Grant
	return function(player: Player, data: any): { string }
		payCash(player, data, key)
		return { "Stardust" }
	end
end

-- a bundle: everything ShopConfig.Bundles lists for it. number = its place in a limited stock. A second one of the same bundle
-- (we never open its window, a cheat tool can) pays what can be had twice: its cash and its training time
local function bundle(key: string): Grant
	local b = ShopConfig.Bundles[key]
	return function(player: Player, data: any, number: number?): { string }
		local again = data.Bundles[key] ~= nil
		if b.Pet and not again then -- first: the only step that can fail
			local gacha = ctx.Get("PetGachaServer")
			assert(gacha and type(gacha.GrantPet) == "function", "PetGachaServer missing")
			assert(gacha.GrantPet(player, b.Pet, nil, nil, number or true), "no pet " .. b.Pet)
		end
		data.Bundles[key] = data.Bundles[key] or number or 1
		if b.Wings and not again then
			data.WingTier = math.min(data.WingTier + 1, #WingsConfig.List)
			data.EquippedWingTier = data.WingTier
		end
		if b.Cash or again then
			payCash(player, data, b.Cash or "CashPackHuge")
		end
		if b.TrainSeconds then
			addTime(data, "TrainBoostExpiresUnix", b.TrainSeconds)
		end
		return BUNDLE_KEYS
	end
end

-- Winter Eggs: rolled here and nowhere before, so a receipt that Roblox sends again finds what hatched and rolls nothing
local function eggs(key: string): Grant
	return function(player: Player, _data: any): ({ string }, { string }?)
		local gacha = ctx.Get("PetGachaServer")
		assert(gacha and type(gacha.HatchEggs) == "function", "PetGachaServer missing")
		local hatched = gacha.HatchEggs(player, EventsConfig.WinterEgg.Eggs[key])
		assert(hatched, "no save to hatch into")
		return {}, hatched
	end
end

-- Each grant runs with loaded data, never yields, and errors (if it must) before it mutates, so a failure leaves the
-- save untouched and the receipt NotProcessedYet. Returns the snapshot keys it changed.
local GRANTS: { [string]: Grant } = {
	LuckPotion15 = function(_player: Player, data: any): { string }
		return { addTime(data, "PotionLuckExpiresUnix", ShopConfig.LuckPotion.Seconds) }
	end,
	StarterBundle = bundle("StarterBundle"),
	ExplorerBundle = bundle("ExplorerBundle"),
	ReleaseBundle = bundle("ReleaseBundle"),
	DoubleBundle = bundle("DoubleBundle"),
	ServerSkyEvent = function(_player: Player, _data: any): { string }
		local events = ctx.Get("EventServer")
		assert(events and type(events.StartMajor) == "function", "EventServer missing")
		events.StartMajor(nil, SERVER_EVENT_SECONDS) -- stacks onto a running event; recomputes everyone's luck
		return {}
	end,
	-- Fly & Save Pets: all three pets of a landing. PetGachaServer.SaveAll gives them at once when a rescue offer is
	-- open, or brings back the pets that just ran away from the last one; with neither, the purchase is banked for the
	-- next landing (SaveAllCredits), so a paid receipt always ends in its three pets.
	SaveAllThree = function(player: Player, data: any): { string }
		local gacha = ctx.Get("PetGachaServer")
		assert(gacha and type(gacha.SaveAll) == "function", "PetGachaServer missing")
		if not gacha.SaveAll(player) then
			return { ShopConfig.AddBoost(data, "SaveAllCredits", 1, os.time()) }
		end
		return {}
	end,
	CashPack = cashPack("CashPack"),
	CashPackBig = cashPack("CashPackBig"),
	CashPackHuge = cashPack("CashPackHuge"),
	TrainBoost15 = function(_player: Player, data: any): { string }
		return { addTime(data, "TrainBoostExpiresUnix", ShopConfig.TrainBoost.Seconds) }
	end,
	MoneyBoost15 = function(_player: Player, data: any): { string }
		return { addTime(data, "MoneyBoostExpiresUnix", ShopConfig.MoneyBoost.Seconds) }
	end,
	-- both boosts for everybody whose save is loaded; a boost that runs gets the time on top
	PartyBoost = function(_player: Player, _data: any): { string }
		local keys = { "MoneyBoostExpiresUnix", "TrainBoostExpiresUnix", "PausedBoosts" }
		for _, p in Players:GetPlayers() do
			local d = pm.GetData(p)
			if d then
				addTime(d, "MoneyBoostExpiresUnix", ShopConfig.MoneyBoost.Seconds)
				addTime(d, "TrainBoostExpiresUnix", ShopConfig.TrainBoost.Seconds)
				pm.PushSnapshot(p, keys)
			end
		end
		return keys
	end,
	OlympusPotion = function(_player: Player, data: any): { string }
		data.GodLuck += 1 -- on top of one that still waits for its rescue
		return { "GodLuck" }
	end,
	WinterEgg1 = eggs("WinterEgg1"),
	WinterEgg3 = eggs("WinterEgg3"),
	WinterEgg10 = eggs("WinterEgg10"),
	DoubleOffline = function(player: Player, _data: any): { string }
		local offline = ctx.Get("OfflineServer")
		assert(offline and type(offline.Double) == "function", "OfflineServer missing")
		return offline.Double(player) -- doubles the bonus just claimed or the next one
	end,
}

-- Presentation after a recorded grant; errors here never block the save.
local function afterGrant(player: Player, def: any, keys: { string }, robux: any, hatched: { string }?)
	pm.SyncAttributes(player) -- wing tiers and RecomputeLuck (potion)
	pm.PushSnapshot(player, keys)
	local b = ShopConfig.Bundles[def.Key]
	if b and b.Wings then
		task.spawn(function() -- a receipt can come in the middle of a flight, and wings are never changed on a flying character
			while player.Parent == Players and (player:GetAttribute("ActiveState") or "Hub") ~= "Hub" do
				task.wait(0.5)
			end
			callOptional("HubServer", "AttachWing", player)
		end)
	end
	if b and b.Passes then
		applyPasses(player)
	end
	callOptional("AnalyticsManager", "LogCustom", player, "Purchase_" .. def.Key, tonumber(robux))
	if def.Key == "SaveAllThree" then
		callOptional("AnalyticsManager", "LogCustom", player, "SaveAllBought") -- the rescue funnel's name for it
	end
	notify(player, "Reward", { Text = def.Name .. "!", Key = def.Key, Hatched = hatched }) -- Hatched: Cine/EggFilm shows them
	if def.Key == "ServerSkyEvent" and notifyRemote then
		notifyRemote:FireAllClients("Info", { Text = player.DisplayName
			.. (if callOptional("EventServer", "ActiveMajor") == "Frost" then "'s Sky Event starts when Boreas leaves!" else " started a Sky Event for this server!") })
	elseif def.Key == "PartyBoost" and notifyRemote then
		notifyRemote:FireAllClients("Info", { Text = player.DisplayName .. " started a Party Boost: 2x Money and 2x Training for everyone here!" })
	end
end

-- forcedDef: Studio receipt test only (products with Id 0 are not in ShopConfig.ById).
local function handleReceipt(receipt: any, forcedDef: any?): Enum.ProductPurchaseDecision
	local NOT_YET = Enum.ProductPurchaseDecision.NotProcessedYet
	local def = forcedDef or ShopConfig.ById[receipt.ProductId]
	local grant = if def then GRANTS[def.Key] else nil
	if not grant then
		warn(`[MonetizationServer] receipt for unknown product {receipt.ProductId}: left unprocessed`)
		return NOT_YET
	end
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	-- Roblox sends an unanswered receipt again as the player joins, before the save is there, and not a third time by itself
	local data = if player and pm then pm.WaitForData(player, DATA_WAIT) else nil
	local id = tostring(receipt.PurchaseId)
	while inFlight[id] do -- the same receipt twice (he rejoined this server, or bought again): the second waits for the first
		task.wait(1)
	end
	if not data or pm.GetData(player) ~= data then
		return NOT_YET
	end
	inFlight[id] = true
	local ok, saved = pcall(function(): boolean
		if not data.Receipts[id] then
			local number: number? = nil
			if ShopConfig.Bundles[def.Key] and ShopConfig.Bundles[def.Key].Stock and not data.Bundles[def.Key] then
				number = takeNumber(player, def.Key, id)
				if not number or pm.GetData(player) ~= data then
					return false -- no number, or the player left meanwhile: Roblox sends the receipt again and it keeps its number
				end
			end
			-- grant + record in one step with no yield between them
			local keys, hatched = grant(player, data, number)
			data.Receipts[id] = { ProductId = receipt.ProductId, Unix = os.time() }
			table.insert(data.ReceiptOrder, id)
			while #data.ReceiptOrder > EventsConfig.ReceiptOrderCap do
				local old = table.remove(data.ReceiptOrder, 1)
				if old then
					data.Receipts[old] = nil -- long since acknowledged; Roblox never re-sends it
				end
			end
			local okAfter, err = pcall(afterGrant, player, def, keys, receipt.CurrencySpent, hatched)
			if not okAfter then
				warn("[MonetizationServer] after-grant step failed: " .. tostring(err))
			end
		end
		return pm.SaveNow(player) == true
	end)
	inFlight[id] = nil
	if not ok then
		warn(`[MonetizationServer] receipt {id} ({def.Key}) failed: {saved}`)
		return NOT_YET
	end
	return if saved then Enum.ProductPurchaseDecision.PurchaseGranted else NOT_YET
end

local function processReceipt(receipt: any): Enum.ProductPurchaseDecision
	local ok, decision = pcall(handleReceipt, receipt)
	if ok and decision then
		return decision
	end
	warn("[MonetizationServer] ProcessReceipt error: " .. tostring(decision))
	return Enum.ProductPurchaseDecision.NotProcessedYet
end

-- Studio-only receipt test (no product ids exist yet): ServerStorage attribute TestReceipt = "<ProductKey>:<PurchaseId>"
-- runs the real receipt path for the first player; the decision lands in TestReceiptResult = "<PurchaseId>:<Decision>".
-- Re-sending the same PurchaseId (clear the attribute, set it again) must answer PurchaseGranted without a 2nd grant.
local function onTestReceipt()
	local spec = ServerStorage:GetAttribute("TestReceipt")
	local key, purchaseId = string.match(if type(spec) == "string" then spec else "", "^(%w+):([%w_%-]+)$")
	local def = if key then PRODUCT_BY_KEY[key] else nil
	local player = Players:GetPlayers()[1]
	if not def or not player or not purchaseId then
		return
	end
	local receipt = { PlayerId = player.UserId, ProductId = def.Id, PurchaseId = purchaseId, CurrencySpent = 0 }
	local ok, decision = pcall(handleReceipt, receipt, def)
	ServerStorage:SetAttribute("TestReceiptResult", purchaseId .. ":" .. (if ok then (decision :: any).Name else "Error"))
end

-- PauseBoost HubAction { Key = a field of ShopConfig.Pausable, On = boolean } (the HUD's bar of effects) -----------------
local function onPauseBoost(player: Player, p: any): (boolean, Info?)
	local key = if type(p) == "table" then p.Key else nil
	local data = if pm then pm.GetData(player) else nil
	if type(key) ~= "string" or not ShopConfig.Pausable[key] or type(p.On) ~= "boolean" or not data then
		return false, { reason = "Bad request" }
	elseif (player:GetAttribute("ActiveState") or "Hub") ~= "Hub" then -- or one potion, on only for the second of each landing, lasts twenty times as long
		return false, { reason = "You can do this at home" }
	elseif not ShopConfig.RunBoost(data, key, p.On, os.time()) then
		return false, { reason = "Nothing to pause" }
	end
	pm.SyncAttributes(player) -- the luck he sees
	pm.PushSnapshot(player, { key, "PausedBoosts" })
	return true, nil
end

-- PromptPurchase HubAction { Kind = "Pass" | "Product", Key } -------------------------------------------------------

local function onPromptPurchase(player: Player, p: any): (boolean, Info?)
	local kind = if type(p) == "table" then p.Kind else nil
	local key = if type(p) == "table" then p.Key else nil
	if type(key) ~= "string" then
		return false, { reason = "Bad request" }
	end
	local def = if kind == "Pass" then PASS_BY_KEY[key] elseif kind == "Product" then PRODUCT_BY_KEY[key] else nil
	if not def then
		return false, { reason = "Bad request" }
	end
	if not def.On then
		return false, { reason = "Not for sale" }
	end
	local switch = ctx.Get("OffSwitch")
	if switch and switch.Is(key) then
		return false, { reason = switch.WORDS }
	end
	local b = ShopConfig.Bundles[key]
	if def.Id == 0 or (b and b.Pet and not PetsConfig.ById[b.Pet]) then
		return false, { reason = "Coming soon" }
	end
	if def.RandomLuck and player:GetAttribute("RandomItemsRestricted") ~= false then
		return false, { reason = "Not available for you right now" }
	end
	if EventsConfig.WinterEgg.Eggs[key] and not EventsConfig.FrostState(os.time()).Live then
		return false, { reason = "Frostfall is over" }
	end
	if kind == "Pass" and ownsPass(player, key) then
		return false, { reason = "You already own this pass" }
	end
	-- the training passes count one by one, the best one only: a smaller one than his would do nothing
	for _, t in if kind == "Pass" then ShopConfig.TrainPasses else {} do
		if t.Key == key and t.Mult <= ShopConfig.TrainTimes(function(k: string): boolean
			return ownsPass(player, k)
		end) then
			return false, { reason = "Your pass already does this" }
		end
	end
	-- never sell a part the player already has, or may have as long as Roblox has not said: the boost is the pass for 15
	-- minutes, the token is what the pass does
	local parts = if b then b.Passes or {} elseif key == "MoneyBoost15" then { ShopConfig.MoneyBoost.Pass } elseif key == "SaveAllThree" then { "MultiPet" } else {}
	for _, pass in parts do
		if MonetizationServer.PassUnknown(player, pass) then
			return false, { reason = BUNDLE_REASON.Unread }
		end
	end
	if (key == "MoneyBoost15" and ownsPass(player, ShopConfig.MoneyBoost.Pass)) or (key == "SaveAllThree" and ownsPass(player, "MultiPet")) then
		return false, { reason = "Your pass already does this" }
	end
	if key == "ServerSkyEvent" and (callOptional("EventServer", "MajorRoom") or 0) < SERVER_EVENT_SECONDS then
		return false, { reason = "Sky Events are already running. Try later!" }
	end
	if b and b.Stock then
		readStock(key) -- yields: the last look can be STOCK_EVERY seconds old
	end
	if b then
		local data = pm and pm.GetData(player)
		local bar = if data
			then ShopConfig.BundleBar(key, {
				Bundles = data.Bundles, WingTier = data.WingTier, Returning = player:GetAttribute("Returning") == true, Left = stockLeft[key],
				OwnsPass = function(pass: string): boolean
					return ownsPass(player, pass)
				end,
			})
			else "Unread"
		if bar then
			return false, { reason = BUNDLE_REASON[bar] }
		end
	end
	if os.clock() - (lastPrompt[player] or -math.huge) < 2 then
		return false, { reason = "One moment" }
	end
	lastPrompt[player] = os.clock()
	local okPrompt, err = pcall(function()
		if IS_STUDIO and ServerStorage:GetAttribute("QANoPrompt") then
			return -- tools/shop_test.py clicks every card: Roblox's window of one would lie over the next
		end
		if kind == "Pass" then
			MarketplaceService:PromptGamePassPurchase(player, def.Id)
		else
			MarketplaceService:PromptProductPurchase(player, def.Id)
		end
	end)
	if not okPrompt then
		warn("[MonetizationServer] prompt failed: " .. tostring(err))
		return false, { reason = "The store is not available right now" }
	end
	callOptional("AnalyticsManager", "LogCustom", player, "PromptOpened", 1, key) -- beside Purchase_<key>: how many windows end in a purchase
	if key == "SaveAllThree" or key == "MultiPet" then
		-- the purchase window can stay open longer than the rescue lasts: PetGachaServer notes when it was asked for
		callOptional("PetGachaServer", "SaveAllPrompted", player, key == "SaveAllThree" and p.Next == true, key == "MultiPet")
	end
	return true, { Kind = kind, Key = key }
end

-- lifecycle ----------------------------------------------------------------------------------------------------------

-- AdminServer: every pass on or off for the maker, until he leaves (he owns them all for nothing and plays without, see onJoin)
function MonetizationServer.LendPasses(player: Player, on: boolean)
	local cache = owned[player]
	if cache then
		for key in PASS_BY_KEY do
			cache[key] = on
		end
		applyPasses(player)
	end
end

function MonetizationServer.Init(c: any)
	ctx = c
	pm = c.Get("ProfileManager")
	notifyRemote = c.Remotes.Get("Notify")
	if not pm then
		warn("[MonetizationServer] ProfileManager missing: receipts stay unprocessed")
	end
	for _, p in ShopConfig.Products do
		if not GRANTS[p.Key] then
			warn(`[MonetizationServer] product {p.Key} has no grant: its receipts stay unprocessed`)
		end
	end
	local market: any = MarketplaceService
	market.ProcessReceipt = processReceipt -- the only ProcessReceipt in the game
	MarketplaceService.PromptGamePassPurchaseFinished:Connect(onPassPurchaseFinished)
	Players.PlayerAdded:Connect(onJoin)
	Players.PlayerRemoving:Connect(function(player: Player)
		owned[player], lastPrompt[player] = nil, nil
	end)
	local hub = c.Get("HubServer")
	if hub and type(hub.RegisterAction) == "function" then
		hub.RegisterAction("PromptPurchase", onPromptPurchase)
		hub.RegisterAction("PauseBoost", onPauseBoost)
	else
		warn("[MonetizationServer] HubServer missing: PromptPurchase is not bound")
	end
	if IS_STUDIO then
		ServerStorage:GetAttributeChangedSignal(TEST_ATTRIBUTE):Connect(function()
			for player in table.clone(owned) do
				applyPasses(player)
			end
		end)
		ServerStorage:GetAttributeChangedSignal("TestReceipt"):Connect(onTestReceipt)
		ServerStorage:GetAttributeChangedSignal("TestStockLeft"):Connect(function()
			for key, b in ShopConfig.Bundles do
				if b.Stock then
					task.spawn(readStock, key)
				end
			end
		end)
	end
end

function MonetizationServer.Start(_c: any)
	for key, b in ShopConfig.Bundles do
		if b.Stock then
			task.spawn(function()
				while true do
					readStock(key)
					task.wait(STOCK_EVERY)
				end
			end)
		end
	end
	for _, player in Players:GetPlayers() do
		task.spawn(onJoin, player)
	end
end

return MonetizationServer
