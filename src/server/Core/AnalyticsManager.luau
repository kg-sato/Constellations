--!strict
-- AnalyticsManager (S6 from Wave 3). Every AnalyticsService call is pcall-wrapped so analytics can never break
-- gameplay. API (frozen, CONTRACTS 7): LogFunnel, LogSource, LogSink, LogCustom; LogStep since 2026-12-25. Which chart answers what: CONTRACTS 7.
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

-- Onboarding funnel, each step once per player. Only steps that every player passes in this order: Roblox counts a step
-- as done when a later one arrives, so one out of order would hide where players leave (2026-12-25: the first upgrade,
-- the first pen place and section 2 left it for that; the first two are single events now, the sections a funnel of their own).
-- 2027-01-02: the two minutes between the first pet and the first own launch have steps too, and it goes on to section 3.
AnalyticsManager.FunnelSteps = {
	"Joined", -- 1, before the save is there
	"SaveLoaded", -- 2
	"IntroFlight", -- 3
	"FirstPet", -- 4
	"FirstHub", -- 5, home with it (HubServer's tick)
	"AtPad", -- 6, he has walked to the launch pad
	"FirstOwnLaunch", -- 7
	"FirstOwnLanding", -- 8
	"Section2", -- 9, the first landing there
	"Section3", -- 10
}
local NOTES = 60 -- HubAction "Note": so many a visit at most, or one cheater could use up the calls of all

local ctx: any = nil
local validTx: { [string]: boolean } = {}
local buckets: { [Player]: { [string]: Bucket } } = {}
local sessionSteps: { [Player]: { [string]: boolean } } = {} -- funnel dedupe when no profile is loaded
local here: { [Player]: { At: number, Loaded: boolean, Notes: number } } = {} -- since when he is here (os.clock), and whether his loading screen is gone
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

local function arrive(player: Player)
	here[player] = here[player] or { At = os.clock(), Loaded = false, Notes = 0 }
	AnalyticsManager.LogFunnel(player, "Joined")
end

-- "Left": how many seconds this visit took, where he was (Loading, Hub, Training, Flying, Landing = from the fall to the way home) and the
-- last step of the funnel he has done. HubServer.onLeave calls it before it ends his training; Roblox does not say whose PlayerRemoving comes first
function AnalyticsManager.Leave(player: Player)
	local h, data, early = here[player], profileOf(player), sessionSteps[player] or {}
	if not h then
		return
	end
	here[player] = nil
	local state, last = player:GetAttribute("ActiveState") or "Hub", ""
	for i, name in AnalyticsManager.FunnelSteps do
		if early[name] or data and data.FunnelSteps[name] then
			last = `{i} {name}`
		end
	end
	local where = if state ~= "Hub" then state elseif player:GetAttribute("Training") == true then "Training" elseif h.Loaded then "Hub" else "Loading"
	AnalyticsManager.LogCustom(player, "Left", math.floor(os.clock() - h.At), where, last)
end

-- HubAction "Note" { What = "Loaded" | "Shop" | "Skip", Film = the film's name }: what only his own game sees (HUDController). It changes nothing but the
-- statistics, so a made-up one does no harm.
local function onNote(player: Player, p: any): (boolean, any)
	local h, what = here[player], if type(p) == "table" then p.What else nil
	if not h or h.Notes >= NOTES then
		return false, { reason = "Bad request" }
	end
	h.Notes += 1
	if what == "Loaded" and not h.Loaded then
		h.Loaded = true
		AnalyticsManager.LogCustom(player, "LoadingSeconds", math.floor(os.clock() - h.At))
	elseif what == "Shop" then
		AnalyticsManager.LogCustom(player, "ShopOpened")
	elseif what == "Skip" and type(p.Film) == "string" and #p.Film <= 20 then
		AnalyticsManager.LogCustom(player, "FilmSkipped", 1, p.Film)
	end
	return true, nil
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
	local hub = c.Get("HubServer")
	if hub then
		hub.RegisterAction("Note", onNote)
	end
	Players.PlayerAdded:Connect(arrive)
	Players.PlayerRemoving:Connect(function(player: Player)
		AnalyticsManager.Leave(player)
		flushPlayer(player)
		buckets[player] = nil
		sessionSteps[player] = nil
	end)
	game:BindToClose(function()
		flushAll()
	end)
end

function AnalyticsManager.Start(_c: any)
	for _, player in Players:GetPlayers() do -- who came before Init
		arrive(player)
	end
	while true do
		task.wait(FLUSH_SECONDS)
		flushAll()
	end
end

-- Log a funnel step by name (no-op if already logged for this player). Step number = its index in FunnelSteps; a name
-- that is no step goes out as a custom event, also once per player.
function AnalyticsManager.LogFunnel(player: Player, stepName: string)
	local step = table.find(AnalyticsManager.FunnelSteps, stepName)
	local key = stepName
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
		if step then
			AnalyticsService:LogOnboardingFunnelStepEvent(player, step, stepName)
		else
			AnalyticsService:LogCustomEvent(player, stepName, 1)
		end
	end)
	if ok then
		(done :: any)[key] = true
		stats.Funnel += 1
		trace("F" .. (step or "-") .. ":" .. stepName)
	else
		stats.Failed += 1
	end
end

-- One step of a funnel of its own ("Sections"); the caller sees to the order and that each step comes once.
function AnalyticsManager.LogStep(player: Player, funnel: string, step: number, stepName: string)
	if not spend() then
		return
	end
	local ok = pcall(function()
		AnalyticsService:LogFunnelStepEvent(player, funnel, nil, step, stepName)
	end)
	if ok then
		stats.Funnel += 1
		trace(funnel .. step)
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

-- `what` goes along as the event's first custom field, to break it down by (for example the key of the item), `more` as the second
function AnalyticsManager.LogCustom(player: Player, eventName: string, value: number?, what: string?, more: string?)
	if type(eventName) ~= "string" or eventName == "" or not spend() then
		return
	end
	local v = if type(value) == "number" and value == value and value ~= math.huge then value else 1
	local ok = pcall(function()
		AnalyticsService:LogCustomEvent(player, eventName, v, if what then {
			[Enum.AnalyticsCustomFieldKeys.CustomField01.Name] = what, [Enum.AnalyticsCustomFieldKeys.CustomField02.Name] = more,
		} else nil)
	end)
	if ok then
		stats.Custom += 1
		trace("C:" .. eventName .. (if what then `({v} {what} {more or ""})` else ""))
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
