--!strict
-- AnalyticsManager (S6 from Wave 3). Every AnalyticsService call is pcall-wrapped so analytics can never break
-- gameplay. API (frozen, CONTRACTS 7): LogFunnel, LogSource, LogSink, LogCustom.
-- Economy events are aggregated per player + flow + currency + transaction type + sku and flushed every FLUSH_SECONDS
-- and on leave / shutdown (pedestal income and training pay ~1 event per second per player; the AnalyticsService budget
-- is 120 + 20 x CCU calls per minute). The flushed event carries the summed whole amount and the last committed
-- balance; fractions and failed sends stay queued for the next flush so totals are never dropped.
local AnalyticsService = game:GetService("AnalyticsService")
local Players = game:GetService("Players")

local FLUSH_SECONDS = 45
local CALLS_BASE = 120 -- AnalyticsService calls per minute per server: 120 + 20 x CCU
local CALLS_PER_PLAYER = 20

type Bucket = { flow: string, currency: string, txType: string, sku: string?, amount: number, balance: number }

local AnalyticsManager = {}

-- Progressive FTUE onboarding funnel (master prompt 5 / Tech Spec 6). Steps are logged once per player, in order.
AnalyticsManager.FunnelSteps = {
	"SpawnJoined", -- 1
	"FirstTimingLaunch", -- 2
	"FirstLandingPetDrop", -- 3
	"FirstPedestalEquip", -- 4
	"FirstUpgrade", -- 5
	"TutorialOverdrive60Awarded", -- 6
	"FirstOverdriveActivated", -- 7
	"Zone2Reached", -- 8
}

local ctx: any = nil
local validTx: { [string]: boolean } = {}
local buckets: { [Player]: { [string]: Bucket } } = {}
local sessionSteps: { [Player]: { [string]: boolean } } = {} -- funnel dedupe when no profile is loaded
local stats = { Economy = 0, Funnel = 0, Custom = 0, Failed = 0 }
local windowStart = os.clock()
local windowCalls = 0

-- Studio-only test trace: the last 40 funnel / custom event names, readable as ServerStorage attribute AnalyticsTrace
local IS_STUDIO = game:GetService("RunService"):IsStudio()
local traceList: { string } = {}
local function trace(entry: string)
	if not IS_STUDIO then
		return
	end
	table.insert(traceList, entry)
	if #traceList > 40 then
		table.remove(traceList, 1)
	end
	game:GetService("ServerStorage"):SetAttribute("AnalyticsTrace", table.concat(traceList, ","))
end

-- Call budget for the current minute (shared by every log type).
local function spend(): boolean
	local now = os.clock()
	if now - windowStart >= 60 then
		windowStart, windowCalls = now, 0
	end
	if windowCalls >= CALLS_BASE + CALLS_PER_PLAYER * #Players:GetPlayers() then
		return false
	end
	windowCalls += 1
	return true
end

local function profileOf(player: Player): any
	local pm = ctx and ctx.Get("ProfileManager")
	return pm and pm.GetData and pm.GetData(player)
end

local function flowEnum(flow: string): Enum.AnalyticsEconomyFlowType
	return if flow == "Sink" then Enum.AnalyticsEconomyFlowType.Sink else Enum.AnalyticsEconomyFlowType.Source
end

-- Sends a player's whole-number totals; keeps fractions, over-budget and failed buckets for the next flush.
local function flushPlayer(player: Player)
	local list = buckets[player]
	if not list then
		return
	end
	for key, b in list do
		local whole = math.floor(b.amount)
		if whole >= 1 then
			if not spend() then
				return
			end
			local ok = pcall(function()
				AnalyticsService:LogEconomyEvent(player, flowEnum(b.flow), b.currency, whole, math.floor(b.balance), b.txType, b.sku)
			end)
			if ok then
				b.amount -= whole
				stats.Economy += 1
			else
				stats.Failed += 1
			end
		end
		if b.amount <= 0 then
			list[key] = nil
		end
	end
end

local function flushAll()
	for player in buckets do
		flushPlayer(player)
	end
end

local function queue(flow: string, player: Player, currency: string, amount: number, balance: number, txType: string, sku: string?)
	if typeof(player) ~= "Instance" or not player:IsA("Player") or type(amount) ~= "number" or amount ~= amount
		or amount <= 0 or amount == math.huge or type(currency) ~= "string" then
		return
	end
	local tx = if type(txType) == "string" and validTx[txType] then txType else "Gameplay"
	local skuStr = if type(sku) == "string" and sku ~= "" then sku else nil
	local key = flow .. "|" .. currency .. "|" .. tx .. "|" .. (skuStr or "")
	local list = buckets[player]
	if not list then
		list = {}
		buckets[player] = list
	end
	local b = list[key]
	if not b then
		b = { flow = flow, currency = currency, txType = tx, sku = skuStr, amount = 0, balance = 0 }
		list[key] = b
	end
	b.amount += amount
	b.balance = if type(balance) == "number" and balance == balance and balance ~= math.huge then balance else b.balance
end

function AnalyticsManager.Init(c: any)
	ctx = c
	pcall(function()
		for _, item in Enum.AnalyticsEconomyTransactionType:GetEnumItems() do
			validTx[item.Name] = true
		end
	end)
	if next(validTx) == nil then
		validTx = { IAP = true, Shop = true, Gameplay = true, ContextualPurchase = true, TimedReward = true, Onboarding = true }
	end
	Players.PlayerRemoving:Connect(function(player: Player)
		flushPlayer(player)
		buckets[player] = nil
		sessionSteps[player] = nil
	end)
	game:BindToClose(function()
		flushAll()
	end)
end

function AnalyticsManager.Start(_c: any)
	while true do
		task.wait(FLUSH_SECONDS)
		flushAll()
	end
end

-- Log a funnel step by name (no-op if already logged for this player). Step number = its index in FunnelSteps.
function AnalyticsManager.LogFunnel(player: Player, stepName: string)
	local step = table.find(AnalyticsManager.FunnelSteps, stepName)
	if not step then
		return
	end
	local key = tostring(step)
	local data = profileOf(player)
	local done = if data and type(data.FunnelSteps) == "table" then data.FunnelSteps else nil
	if not done then
		done = sessionSteps[player]
		if not done then
			done = {}
			sessionSteps[player] = done
		end
	end
	if (done :: any)[key] then
		return
	end
	if not spend() then
		return -- not marked: the next trigger retries
	end
	local ok = pcall(function()
		AnalyticsService:LogOnboardingFunnelStepEvent(player, step, stepName)
	end)
	if ok then
		(done :: any)[key] = true
		stats.Funnel += 1
		trace("F" .. step .. ":" .. stepName)
	else
		stats.Failed += 1
	end
end

function AnalyticsManager.LogSource(player: Player, currency: string, amount: number, balance: number, txType: string, sku: string?)
	queue("Source", player, currency, amount, balance, txType, sku)
end

function AnalyticsManager.LogSink(player: Player, currency: string, amount: number, balance: number, txType: string, sku: string?)
	queue("Sink", player, currency, amount, balance, txType, sku)
end

function AnalyticsManager.LogCustom(player: Player, eventName: string, value: number?)
	if type(eventName) ~= "string" or eventName == "" or not spend() then
		return
	end
	local v = if type(value) == "number" and value == value and value ~= math.huge then value else 1
	local ok = pcall(function()
		AnalyticsService:LogCustomEvent(player, eventName, v)
	end)
	if ok then
		stats.Custom += 1
		trace("C:" .. eventName)
	else
		stats.Failed += 1
	end
end

-- Test hook (ServerSoakTest): counts of AnalyticsService calls made this session and economy buckets still queued.
function AnalyticsManager.Stats(): { [string]: number }
	local queued = 0
	for _, list in buckets do
		for _ in list do
			queued += 1
		end
	end
	return { Economy = stats.Economy, Funnel = stats.Funnel, Custom = stats.Custom, Failed = stats.Failed, Queued = queued }
end

return AnalyticsManager
