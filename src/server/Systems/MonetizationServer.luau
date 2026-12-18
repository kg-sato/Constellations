--!strict
-- MonetizationServer (S1, Wave 2): Game Passes, Developer Products and the PromptPurchase HubAction (CONTRACTS 4, 7).
-- Passes: one ownership check per player on join (UserOwnsGamePassAsync, 3 tries with backoff; an API failure stays
-- "unknown" and is retried a few rounds, never cached as "not owned"), refreshed by PromptGamePassPurchaseFinished.
-- HasPass / PassPerk answer from that cache and never yield (HubServer's 1 Hz tick and RecomputeLuck call them).
-- Id == 0 = not created on the site yet = not owned. Benefits are re-derived, never stacked: VIP attribute, the VIP
-- pedestal (ProfileManager.MaxPedestals + HubServer.RefreshPedestals) and VIP luck (RecomputeLuck reads PassPerk).
-- Studio test hook: only in Studio, ServerStorage attribute TestGrantAllPasses = true makes every pass owned.
-- Products: the one ProcessReceipt. Unknown product / absent player / unloaded data / receipt in flight ->
-- NotProcessedYet. Grant + Receipts[PurchaseId] + ReceiptOrder happen in one non-yielding step, then PurchaseGranted
-- only after ProfileManager.SaveNow confirms; a failed save returns NotProcessedYet and the in-memory record makes the
-- retry idempotent. PromptPurchase refuses Id == 0 ("Coming soon") and paid random items (RandomLuck) while the
-- player's RandomItemsRestricted attribute is not false (PolicyService, fail-closed in ProfileManager).
-- Fly & Save Pets: the SaveAllThree product (GRANTS, CONTRACTS 13) saves all three pets of a landing's rescue offer;
-- Studio: TestReceipt = "SaveAllThree:<id>" runs it against the first player's offer.
-- Day 22 one-time boosts (ShopConfig.CashPacks / TrainBoost / MoneyBoost): CashPack and CashPackBig pay money at once,
-- TrainBoost15 and MoneyBoost15 push a saved expiry time 15 minutes on (a second one adds its time, as the luck potion).
-- HubServer's trainRate reads the first; the second answers here: HasPass("DoubleStardust") is true while it runs.
-- API (CONTRACTS 7): HasPass, PassPerk.
local Players = game:GetService("Players")
local MarketplaceService = game:GetService("MarketplaceService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local ShopConfig = require(Config:WaitForChild("ShopConfig", 10) :: ModuleScript) :: any
local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any
local WingsConfig = require(Config:WaitForChild("WingsConfig", 10) :: ModuleScript) :: any

type Info = { [string]: any }
type Grant = (Player, any) -> { string }

local IS_STUDIO = RunService:IsStudio()
local TEST_ATTRIBUTE = "TestGrantAllPasses"
local PASS_TRIES = 3 -- per UserOwnsGamePassAsync query, 2 s then 4 s apart
local PASS_ROUNDS = 5 -- rounds for passes whose query kept failing...
local PASS_ROUND_GAP = 30 -- ...this many seconds apart
local DATA_WAIT = 100 -- s; ProfileManager gives up loading after 90 s
local BUNDLE_PET = "CloudPuppy" -- Starter Bundle "Rare pet"
local BUNDLE_WING_TIER = 2
local SERVER_EVENT_SECONDS = 900 -- "Server Sky Event (15m)"

local MonetizationServer = {}

local ctx: any = nil
local pm: any = nil -- ProfileManager
local notifyRemote: any = nil
local owned: { [Player]: { [string]: boolean } } = {} -- pass key -> true / false (confirmed); missing key = unknown
local inFlight: { [string]: boolean } = {} -- PurchaseId -> a ProcessReceipt call is running for it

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

-- the pass itself: bought, or every pass under the Studio test attribute
local function ownsPass(player: Player, key: string): boolean
	if not PASS_BY_KEY[key] then
		return false
	end
	if IS_STUDIO and ServerStorage:GetAttribute(TEST_ATTRIBUTE) == true then
		return true
	end
	local cache = owned[player]
	return cache ~= nil and cache[key] == true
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
	if pm and pm.GetData(player) then
		pm.SyncAttributes(player)
		pm.PushSnapshot(player, { "MaxPedestals" })
	end
	-- trim the VIP pedestal only once VIP ownership is known: a failed Marketplace check must not unseat a VIP's pet
	local vip, cache = PASS_BY_KEY.VIP, owned[player]
	if vip == nil or vip.Id == 0 or (cache ~= nil and cache.VIP ~= nil) or (IS_STUDIO and ServerStorage:GetAttribute(TEST_ATTRIBUTE) == true) then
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

-- Join: query every live pass, apply the benefits once the profile loads, then retry unknown answers a few rounds.
local function onJoin(player: Player)
	if owned[player] then
		return
	end
	local cache: { [string]: boolean } = {}
	owned[player] = cache
	for round = 1, PASS_ROUNDS do
		local unknown = false
		for _, def in ShopConfig.Passes do
			if def.Id ~= 0 and cache[def.Key] == nil then
				local res = queryPass(player, def.Id)
				if owned[player] ~= cache then
					return -- left while querying
				end
				if res == nil then
					unknown = true
				elseif cache[def.Key] == nil then -- a purchase during the query already set true
					cache[def.Key] = res
				end
			end
		end
		if round == 1 and not (pm and pm.WaitForData(player, DATA_WAIT)) then
			return
		end
		applyPasses(player)
		if not unknown then
			return
		end
		task.wait(PASS_ROUND_GAP)
		if owned[player] ~= cache then
			return
		end
	end
	warn(`[MonetizationServer] pass ownership still unknown for {player.Name} after {PASS_ROUNDS} rounds`)
end

local function onPassPurchaseFinished(player: Player, passId: number, purchased: boolean)
	local def = PASS_BY_ID[passId]
	local cache = owned[player]
	if not purchased or not def or not cache then
		return
	end
	cache[def.Key] = true
	applyPasses(player)
	callOptional("AnalyticsManager", "LogCustom", player, "Purchase_" .. def.Key)
	notify(player, "Reward", { Text = def.Name .. " unlocked!", Key = def.Key })
end

-- products -----------------------------------------------------------------------------------------------------------

-- a timed boost runs from now, or from the end of the one still running
local function addTime(data: any, field: string, seconds: number)
	data[field] = math.max(os.time(), data[field]) + seconds
end

local function addPotion(data: any)
	addTime(data, "PotionLuckExpiresUnix", ShopConfig.LuckPotion.Seconds)
end

-- Cash Pack / Big Cash Pack: the pack's base x the best section's gift multiplier (the Shop prints the same number)
local function cashPack(key: string): Grant
	return function(player: Player, data: any): { string }
		local amount = EventsConfig.Gift(ShopConfig.CashPacks[key], data.BestZone, 0)
		assert(amount > 0, "cash pack pays nothing")
		pm.AddStardust(player, amount, "IAP", key)
		return { "Stardust" }
	end
end

-- Each grant runs with loaded data, never yields, and errors (if it must) before it mutates, so a failure leaves the
-- save untouched and the receipt NotProcessedYet. Returns the snapshot keys it changed.
local GRANTS: { [string]: Grant } = {
	InstantOverdrive = function(_player: Player, data: any): { string }
		data.OverdriveCharge = EventsConfig.Overdrive.Max
		return { "OverdriveCharge" }
	end,
	LuckPotion15 = function(_player: Player, data: any): { string }
		addPotion(data)
		return { "PotionLuckExpiresUnix" }
	end,
	StarterBundle = function(player: Player, data: any): { string }
		local gacha = ctx.Get("PetGachaServer")
		assert(gacha and type(gacha.GrantPet) == "function", "PetGachaServer missing")
		gacha.GrantPet(player, BUNDLE_PET) -- first: the only step that could error; a full bag pays Stardust instead
		local tier = math.min(BUNDLE_WING_TIER, #WingsConfig.List)
		data.WingTier = math.max(data.WingTier, tier)
		data.EquippedWingTier = math.max(data.EquippedWingTier, tier)
		addPotion(data)
		return { "WingTier", "EquippedWingTier", "PotionLuckExpiresUnix" }
	end,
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
			data.SaveAllCredits += 1
		end
		return { "SaveAllCredits" }
	end,
	CashPack = cashPack("CashPack"),
	CashPackBig = cashPack("CashPackBig"),
	TrainBoost15 = function(_player: Player, data: any): { string }
		addTime(data, "TrainBoostExpiresUnix", ShopConfig.TrainBoost.Seconds)
		return { "TrainBoostExpiresUnix" }
	end,
	MoneyBoost15 = function(_player: Player, data: any): { string }
		addTime(data, "MoneyBoostExpiresUnix", ShopConfig.MoneyBoost.Seconds)
		return { "MoneyBoostExpiresUnix" }
	end,
}

-- Presentation after a recorded grant; errors here never block the save.
local function afterGrant(player: Player, def: any, keys: { string }, robux: any)
	pm.SyncAttributes(player) -- wing tiers, Overdrive charge and RecomputeLuck (potion)
	pm.PushSnapshot(player, keys)
	if def.Key == "StarterBundle" then
		callOptional("HubServer", "AttachWing", player)
	end
	callOptional("AnalyticsManager", "LogCustom", player, "Purchase_" .. def.Key, tonumber(robux))
	if def.Key == "SaveAllThree" then
		callOptional("AnalyticsManager", "LogCustom", player, "SaveAllBought") -- the rescue funnel's name for it
	end
	notify(player, "Reward", { Text = def.Name .. "!", Key = def.Key })
	if def.Key == "ServerSkyEvent" and notifyRemote then
		notifyRemote:FireAllClients("Info", { Text = player.DisplayName .. " started a Sky Event for this server!" })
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
	local data = if player and pm then pm.GetData(player) else nil
	if not player or not data then
		return NOT_YET
	end
	local id = tostring(receipt.PurchaseId)
	if inFlight[id] then
		return NOT_YET
	end
	inFlight[id] = true
	local ok, saved = pcall(function(): boolean
		if not data.Receipts[id] then
			-- grant + record in one step with no yield between them
			local keys = grant(player, data)
			data.Receipts[id] = { ProductId = receipt.ProductId, Unix = os.time() }
			table.insert(data.ReceiptOrder, id)
			while #data.ReceiptOrder > EventsConfig.ReceiptOrderCap do
				local old = table.remove(data.ReceiptOrder, 1)
				if old then
					data.Receipts[old] = nil -- long since acknowledged; Roblox never re-sends it
				end
			end
			local okAfter, err = pcall(afterGrant, player, def, keys, receipt.CurrencySpent)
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
	if def.Id == 0 then
		return false, { reason = "Coming soon" }
	end
	if def.RandomLuck and player:GetAttribute("RandomItemsRestricted") ~= false then
		return false, { reason = "Not available in your region" }
	end
	if kind == "Pass" and ownsPass(player, key) then
		return false, { reason = "You already own this pass" }
	end
	-- never sell a part the player already has: the boost is the pass for 15 minutes, the token is what the pass does
	if (key == "MoneyBoost15" and ownsPass(player, ShopConfig.MoneyBoost.Pass)) or (key == "SaveAllThree" and ownsPass(player, "MultiPet")) then
		return false, { reason = "Your pass already does this" }
	end
	local data = pm and pm.GetData(player)
	if key == "StarterBundle" and data and data.WingTier >= BUNDLE_WING_TIER then
		-- the bundle's wing would be worth nothing: never sell a part the player already has
		return false, { reason = "The Starter Bundle is for new flyers" }
	end
	local okPrompt, err = pcall(function()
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
	if key == "SaveAllThree" then
		-- the purchase window can stay open longer than the rescue lasts: PetGachaServer notes when it was asked for
		callOptional("PetGachaServer", "SaveAllPrompted", player)
	end
	return true, { Kind = kind, Key = key }
end

-- lifecycle ----------------------------------------------------------------------------------------------------------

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
		owned[player] = nil
	end)
	local hub = c.Get("HubServer")
	if hub and type(hub.RegisterAction) == "function" then
		hub.RegisterAction("PromptPurchase", onPromptPurchase)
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
	end
end

function MonetizationServer.Start(_c: any)
	for _, player in Players:GetPlayers() do
		task.spawn(onJoin, player)
	end
end

return MonetizationServer
