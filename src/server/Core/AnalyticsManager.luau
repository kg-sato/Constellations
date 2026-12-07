--!strict
-- AnalyticsManager (Wave 0 stub; Subagent 6 owns it from Wave 3). Every AnalyticsService call is pcall-wrapped so
-- analytics can never break gameplay. API (frozen): LogFunnel, LogSource, LogSink, LogCustom.
local AnalyticsService = game:GetService("AnalyticsService")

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

function AnalyticsManager.Init(c: any)
	ctx = c
end

local function profileOf(player: Player): any
	local pm = ctx and ctx.Get("ProfileManager")
	return pm and pm.GetData and pm.GetData(player)
end

-- Log a funnel step by name (no-op if already logged for this player).
function AnalyticsManager.LogFunnel(player: Player, stepName: string)
	local step = table.find(AnalyticsManager.FunnelSteps, stepName)
	if not step then
		return
	end
	local data = profileOf(player)
	if data then
		local key = tostring(step)
		if data.FunnelSteps[key] then
			return
		end
		data.FunnelSteps[key] = true
	end
	pcall(function()
		AnalyticsService:LogOnboardingFunnelStepEvent(player, step, stepName)
	end)
end

function AnalyticsManager.LogSource(player: Player, currency: string, amount: number, balance: number, txType: string, sku: string?)
	if amount <= 0 or amount ~= amount then
		return
	end
	pcall(function()
		AnalyticsService:LogEconomyEvent(player, Enum.AnalyticsEconomyFlowType.Source, currency, amount, balance, txType, sku)
	end)
end

function AnalyticsManager.LogSink(player: Player, currency: string, amount: number, balance: number, txType: string, sku: string?)
	if amount <= 0 or amount ~= amount then
		return
	end
	pcall(function()
		AnalyticsService:LogEconomyEvent(player, Enum.AnalyticsEconomyFlowType.Sink, currency, amount, balance, txType, sku)
	end)
end

function AnalyticsManager.LogCustom(player: Player, eventName: string, value: number?)
	pcall(function()
		AnalyticsService:LogCustomEvent(player, eventName, value or 1)
	end)
end

return AnalyticsManager
