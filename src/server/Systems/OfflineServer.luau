--!strict
-- OfflineServer (owner, 2026-12-23: "Also add a afk / offline bonus similar to other games, but ours should also slightly upgrade
-- the tree aswell as training while theyre offlone too"): works out and pays what the time away earned (EventsConfig.Rested).
--   Money     Rate of the pen's income for RestedSeconds, as since Day 9; with an empty pen that time stays banked
--   Training  TrainShare of what the training pays without boosts, for AwaySeconds
--   Sky Tree  TreeShare of that money, for AwaySeconds, goes into TreeFund, which pays for the cheapest next level, TreeLevels a
--             claim; what is left stays saved, up to the price of the next one (a full bar)
-- ProfileManager.BankAway banks the time offline when the save loads. Tick (HubServer, once a second) banks the time of a player
-- who only stands in the lobby, as AwaySeconds alone: the pen pays its money all the while. The snapshot key Offline (Offer) shows
-- the window what is waiting; HubAction ClaimRestedBonus pays it in one step without a yield, so a player who leaves in the middle
-- has all of it or none, and it is still banked.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any
local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any
local ShopConfig = require(Config:WaitForChild("ShopConfig", 10) :: ModuleScript) :: any
local WorldConfig = require(Config:WaitForChild("WorldConfig", 10) :: ModuleScript) :: any

local R = EventsConfig.Rested
local REPEAT_SECONDS = 15 -- a second Claim this soon after a paid one gets the same answer again: the first one was lost
local DOUBLE_SECONDS = 600 -- a 2x bought this long after a claim still doubles that one
local STILL_STUDS = 4 -- moved less than this = still standing there
local BANK_EVERY = 10 -- seconds between two bankings of a player who stands around

type Info = { [string]: any }

local OfflineServer = {}

local pm: any = nil
local hub: any = nil
local shop: any = nil -- MonetizationServer
local resultRemote: any = nil
local last: { [Player]: Info } = setmetatable({}, { __mode = "k" }) :: any -- the latest claim of the visit
local still: { [Player]: { At: Vector3, Since: number, Banked: number } } = setmetatable({}, { __mode = "k" }) :: any
local claims = 0

-- Which levels `fund` pays for, always the cheapest next one, at most `limit` of them; what stays saved; and the level that is the
-- bar's goal then (no key: the whole tree has grown). It changes nothing, so the window shows exactly what the claim will do.
local function grow(player: Player, data: any, fund: number, limit: number): ({ Info }, number, string?, number, number)
	local levels, got = table.clone(data.Levels), {}
	local penFull = pm.MaxPedestals(player) >= WorldConfig.PEDESTALS_PER_PLOT -- as HubServer's BuyLevel: no space for a full pen
	while true do
		local key: string?, level, cost = nil, 0, math.huge
		for _, l in ShopConfig.Ladders do
			local _, n, c = ShopConfig.LadderValue(l.Key, levels)
			if c and c < cost and not (l.Key == "Space" and penFull) then
				key, level, cost = l.Key, n + 1, c
			end
		end
		if not key then
			return got, 0, nil, 0, 0
		elseif #got >= limit or fund < cost then
			return got, math.min(fund, cost), key, level, cost
		end
		fund -= cost
		levels[key] = level
		table.insert(got, { Key = key, Level = level })
	end
end

local function offer(player: Player, data: any): Info
	local pen, train = hub.Rates(player)
	local away = data.AwaySeconds
	local money = math.floor(pen * data.RestedSeconds * R.Rate)
	local times = if money > 0 and data.OfflineDoubles > 0 then 2 else 1 -- a bought 2x waits for a claim with money in it
	-- with nothing in the pen the tree still grows: by what one Common pet of the best section would earn
	local zone = math.clamp(data.BestZone, 1, #PetsConfig.SectionIncome)
	local income = if pen > 0 then pen else PetsConfig.BaseIncomePerSec * PetsConfig.SectionIncome[zone]
	local growth = income * away * R.Rate * R.TreeShare
	local grown, fund, key, level, cost = grow(player, data, data.TreeFund + growth * times, if away > 0 then R.TreeLevels * times else 0)
	return {
		Seconds = math.floor(math.max(data.RestedSeconds, away)),
		Money = money * times, NoPet = pen <= 0, MoneySeconds = math.floor(data.RestedSeconds),
		Power = math.floor(train * away * R.TrainShare) * times,
		Growth = growth, Grown = grown, FundBefore = data.TreeFund, Fund = fund, Next = key, NextLevel = level, Cost = cost,
		Times = times,
	}
end

-- something a claim would pay now
local function waiting(data: any, o: Info): boolean
	return data.AwaySeconds > 0 or (data.RestedSeconds > 0 and not o.NoPet)
end

-- The banks are emptied before this runs, so nothing is ever paid twice. The grown levels take a bought level's own path.
local function pay(player: Player, data: any, money: number, power: number, grown: { Info }, fund: number)
	data.TreeFund = fund
	pm.AddStardust(player, money, "TimedReward", "RestedBonus")
	pm.AddWingPower(player, power, "RestedTraining")
	for _, g in grown do
		hub.RaiseLevel(player, g.Key)
	end
	pm.SyncAttributes(player)
	pm.PushSnapshot(player, { "RestedSeconds", "Offline" })
end

local function answer(o: Info, money: number, power: number): Info
	claims += 1
	return { Stardust = money, Seconds = o.Seconds, Power = power, Grown = o.Grown, Fund = o.Fund, Next = o.Next, NextLevel = o.NextLevel,
		Cost = o.Cost, Times = o.Times, Id = claims } -- Id: a repeated answer is the same claim (HUDController)
end

-- The snapshot key Offline: what a claim would pay now; Away = how long this visit's absence was (0 once it is claimed), Afk = how
-- long the player has only stood in the lobby. Both let the window open by itself.
function OfflineServer.Offer(player: Player): Info?
	local data = pm and pm.GetData(player)
	if not data then
		return nil
	end
	local o = offer(player, data)
	local a = still[player]
	o.Away, o.Afk = if last[player] then 0 else pm.Runtime(player).Away or 0, if a then a.Banked else 0
	return o
end

function OfflineServer.Claim(player: Player): (boolean, Info)
	if shop and (shop.PassUnknown(player, ShopConfig.MoneyBoost.Pass) or shop.PassUnknown(player, "DoubleWingPower") or shop.PassUnknown(player, "VIP")) then -- its owner would be paid half for good; the time stays banked
		return false, { reason = "Try again in a moment" }
	end
	local data = pm.GetData(player)
	local o = offer(player, data)
	local l = last[player]
	if not waiting(data, o) then
		if l and os.clock() - l.At < REPEAT_SECONDS then
			return true, l.Info
		end
		return false, { reason = if data.RestedSeconds > 0 then "Put a pet in your pen to claim your Away Bonus" else "No Away Bonus yet" }
	end
	data.AwaySeconds = 0
	if not o.NoPet then
		data.RestedSeconds = 0
	end
	if o.Times > 1 then
		data.OfflineDoubles -= 1
	end
	local info = answer(o, o.Money, o.Power)
	last[player] = { At = os.clock(), Info = info, Growth = o.Growth, Money = o.Money, Power = o.Power, Doubled = o.Times > 1 }
	pay(player, data, o.Money, o.Power, o.Grown, o.Fund)
	return true, info
end

-- The bought 2x (ShopConfig product DoubleOffline; MonetizationServer's grant calls it, so it never yields). It doubles the bonus
-- just claimed by paying it once more, or, with one still waiting or none claimed lately, the next one (saved). Returns the changed
-- snapshot keys.
function OfflineServer.Double(player: Player): { string }
	local data = pm.GetData(player)
	local l = last[player]
	if l and not l.Doubled and l.Money > 0 and os.clock() - l.At < DOUBLE_SECONDS and not waiting(data, offer(player, data)) then
		l.Doubled = true
		local grown, fund, key, level, cost = grow(player, data, data.TreeFund + l.Growth, R.TreeLevels)
		local o = { Seconds = l.Info.Seconds, Grown = grown, Fund = fund, Next = key, NextLevel = level, Cost = cost, Times = 2 }
		pay(player, data, l.Money, l.Power, grown, fund)
		resultRemote:FireClient(player, "ClaimRestedBonus", true, answer(o, l.Money, l.Power))
	else
		data.OfflineDoubles += 1
	end
	return { "Offline" }
end

-- AFK (owner: "a afk / offline bonus"): a player who stands in the lobby for AfkSeconds without a step or a hub action counts as
-- away for all of that time. busy = training or flying, which pay by themselves.
function OfflineServer.Tick(player: Player, busy: boolean)
	local data = pm.GetData(player)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if busy or not data or not root then
		still[player] = nil
		return
	end
	local now, a = os.clock(), still[player]
	if not a or (root.Position - a.At).Magnitude > STILL_STUDS then
		still[player] = { At = root.Position, Since = now, Banked = 0 }
		return
	end
	local secs = now - a.Since
	if secs >= R.AfkSeconds and secs - a.Banked >= BANK_EVERY then
		data.AwaySeconds = math.min(data.AwaySeconds + secs - a.Banked, R.CapSeconds)
		a.Banked = secs
		player:SetAttribute("AwaySeconds", data.AwaySeconds)
		pm.PushSnapshot(player, { "Offline" })
	end
end

function OfflineServer.Init(ctx: any)
	pm, hub, shop = ctx.Get("ProfileManager"), ctx.Get("HubServer"), ctx.Get("MonetizationServer")
	resultRemote = ctx.Remotes.Get("HubActionResult")
	hub.RegisterAction("ClaimRestedBonus", OfflineServer.Claim)
	ctx.Remotes.Get("HubAction").OnServerEvent:Connect(function(player: Player)
		still[player] = nil -- whoever presses something in the hub is not away
	end)
end

return OfflineServer
