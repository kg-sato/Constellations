-- The bonus for time away (Edit datamodel, no Play, no saves): python tools/studio.py luau tools/gates/offline_bonus.luau
-- OfflineServer, HubServer and ProfileManager run from their Source with a stand-in game, clock, player and remotes. Every rule of
-- the owner's bonus of 2026-12-23: how time is banked, what a claim pays and that it pays once, the empty pen, the Sky Tree's
-- free levels, the player who only stands in the lobby, and the bought 2x.
local SSS = game:GetService("ServerScriptService")
local RS = game:GetService("ReplicatedStorage")
local tmp = Instance.new("Folder")
tmp.Name = "OfflineTestTmp"
RS.Config:Clone().Parent = tmp
RS.Shared:Clone().Parent = tmp
SSS.Core.ProfileTemplate:Clone().Parent = tmp
tmp.Parent = game:GetService("ServerStorage")
local out, fails = {}, 0
local function check(name, ok, detail)
	table.insert(out, (if ok then "PASS " else "FAIL ") .. name .. (if detail ~= nil then " | " .. tostring(detail) else ""))
	fails += if ok then 0 else 1
end
local okAll, err = pcall(function()
	local EventsConfig, ShopConfig = require(tmp.Config.EventsConfig), require(tmp.Config.ShopConfig)
	local PetsConfig, WingsConfig = require(tmp.Config.PetsConfig), require(tmp.Config.WingsConfig)
	local WorldConfig, LuckMath = require(tmp.Config.WorldConfig), require(tmp.Shared.LuckMath)
	local T, R = require(tmp.ProfileTemplate), EventsConfig.Rested
	local clock, flush, sent, snaps, hubEvent, passes, unsure = 1000, nil, {}, {}, nil, {}, false
	local players = {}
	local stage = {}
	function stage:GetService(name)
		return if name == "ReplicatedStorage" then tmp elseif name == "Players" then players else game:GetService(name)
	end
	local env = {
		game = stage, script = { Parent = tmp },
		os = { clock = function()
			return clock
		end, time = os.time },
		task = setmetatable({ delay = function(_, fn)
			flush = fn
		end }, { __index = task }),
	}
	local function load(ms, tail) -- the module's real text, its last line handing back what the test needs
		local src, n = string.gsub(ms.Source, "\nreturn " .. ms.Name .. "%s*$", "\nreturn " .. tail .. "\n")
		assert(n == 1, ms.Name .. ": last line not found")
		local chunk = assert(loadstring(src, "=" .. ms.Name))
		setfenv(chunk, setmetatable(table.clone(env), { __index = getfenv() }))
		return chunk()
	end
	local remotes = {
		HubActionResult = { FireClient = function(_, _, ...)
			table.insert(sent, { ... })
		end },
		ProfileSnapshot = { FireClient = function(_, _, snap)
			table.insert(snaps, snap)
		end },
		HubAction = { OnServerEvent = { Connect = function(_, fn)
			hubEvent = fn
		end } },
	}
	local PM, reconcile, sanitize, profiles, usePm = load(SSS.Core.ProfileManager, "ProfileManager, reconcile, sanitize, profiles, function(c, r) ctx, snapshotRemote = c, r end")
	local Hub, actions, useHub = load(SSS.Systems.HubServer, "HubServer, actions, function(c, m) ctx, pm = c, m end")
	local Offline = load(SSS.Systems.OfflineServer, "OfflineServer")
	local mods = { ProfileManager = PM, HubServer = Hub, OfflineServer = Offline, MonetizationServer = { HasPass = function(p, key)
		return passes[key] == true or (key == "DoubleStardust" and PM.GetData(p).MoneyBoostExpiresUnix > os.time())
	end, OwnsPass = function(_, key)
		return passes[key] == true
	end, PassUnknown = function()
		return unsure
	end, PassPerk = function()
		return 0
	end } }
	local ctx = { Modules = mods, Get = function(name)
		if name == "EventServer" and not mods.EventServer then -- no event is on
			return { ActiveMajor = function() end }
		end
		return mods[name]
	end, Remotes = { Get = function(name)
		return remotes[name]
	end } }
	usePm(ctx, remotes.ProfileSnapshot)
	useHub(ctx, PM)
	Offline.Init(ctx)

	local function near(a, b)
		return math.abs(a - b) <= 1e-6 * math.max(1, math.abs(b))
	end
	local player, data, root -- a fresh player for every group of checks: save = the fields that differ from a new one
	local function join(save, pets)
		save = save or {}
		save.OwnedPets, save.PlotSlots = {}, {}
		if save.Levels then
			save.Levels.V2 = 2 -- today's levels, not an older save's (ProfileManager)
		end
		for i, species in pets or {} do
			save.OwnedPets["p" .. i] = { Uid = "p" .. i, SpeciesId = species, SizeTier = "Normal", MutMod = "None", Level = 1 }
			save.PlotSlots[i] = { PetUid = "p" .. i, PendingStardust = 0, LastTickUnix = 0 }
		end
		reconcile(save, T)
		sanitize(save)
		data, root = save, { Position = Vector3.new(0, 0, 0) }
		local attrs = {}
		player = { UserId = 1, Name = "Fake", Parent = players, Character = { FindFirstChild = function(_, name)
			return if name == "HumanoidRootPart" then root else nil
		end }, GetAttribute = function(_, k)
			return attrs[k]
		end, SetAttribute = function(_, k, v)
			attrs[k] = v
		end }
		profiles[player] = { Data = data }
		sent, snaps, passes = {}, {}, {}
	end
	local function away(seconds) -- leaves and comes back: the save's stamp, then the load's banking
		data.LastLogoutUnix = 1e9
		PM.Runtime(player).Away = PM.BankAway(data, 1e9 + seconds)
	end
	local function claim()
		local co = coroutine.create(actions.ClaimRestedBonus)
		local ran, ok, info = coroutine.resume(co, player)
		assert(ran, ok)
		return ok, info, coroutine.status(co) == "dead"
	end
	local commons = {}
	for _, def in PetsConfig.List do
		if def.Section == 1 and def.Rarity == "Common" then
			table.insert(commons, def.Id)
		end
	end
	local function keysOf(grown)
		local t = {}
		for _, g in grown do
			table.insert(t, g.Key .. g.Level)
		end
		return table.concat(t, ",")
	end

	-- banking
	check("numbers: 25 % money as before, 4 h, 2 % training, half the money for the tree, 2 levels, 10 min, 5 min", R.CapSeconds == 14400 and R.Rate == 0.25
		and R.TrainShare == 0.02 and R.TreeShare == 0.5 and R.TreeLevels == 2 and R.WindowSeconds == 600 and R.AfkSeconds == 300)
	join({ RestedSeconds = 500 })
	check("save: one from before the bonus loads with its rested time, and with nothing for the new banks", data.RestedSeconds == 500 and data.AwaySeconds == 0
		and data.TreeFund == 0 and data.OfflineDoubles == 0)
	join({ AwaySeconds = 1e9, TreeFund = 0 / 0, OfflineDoubles = -4 })
	check("save: bad numbers are repaired (cap, NaN, negative)", data.AwaySeconds == 24 * 3600 and data.TreeFund == 0 and data.OfflineDoubles == 0)
	join()
	check("bank: a first visit was never away", PM.BankAway(data, 5e8) == 0 and data.RestedSeconds == 0 and data.AwaySeconds == 0 and data.LastLogoutUnix == 5e8)
	away(720)
	check("bank: 12 minutes away are 720 s for the money and for the training and the tree", data.RestedSeconds == 720 and data.AwaySeconds == 720)
	local again = PM.BankAway(data, data.LastLogoutUnix + 3)
	check("bank: a quick second join adds its own 3 s, never the 12 minutes again", again == 3 and data.RestedSeconds == 723 and data.AwaySeconds == 723)
	check("bank: a clock that jumped back gives nothing and takes nothing", PM.BankAway(data, data.LastLogoutUnix - 5000) == 0 and data.AwaySeconds == 723)
	away(30 * 3600)
	check("bank: 30 hours away stop at the 4 hour cap", data.RestedSeconds == 14400 and data.AwaySeconds == 14400)
	data.RestedSeconds, data.AwaySeconds = 80000, 80000 -- banked when the cap was a day
	sanitize(data)
	PM.BankAway(data, data.LastLogoutUnix + 3600)
	check("bank: what an older save has banked above it stays, and nothing is added", data.RestedSeconds == 80000 and data.AwaySeconds == 80000)

	-- a claim
	join({ WingTier = 4, EquippedWingTier = 4, Levels = { Income = 2 }, TreeFund = 5000 }, { commons[1], commons[2] })
	away(3 * 3600)
	local pen = 0
	for i = 1, 2 do
		pen += LuckMath.PedestalIncome(data.OwnedPets["p" .. i], 0, 0, (ShopConfig.LadderValue("Income", data.Levels)))
	end
	local train = WingsConfig.List[4].WingPowerMult
	data.TrainBoostExpiresUnix = os.time() + 900 -- a boost that runs now was not there while away
	local offer = Offline.Offer(player)
	check("offer: money is 25 % of the pen's income", offer.Money == math.floor(pen * 10800 * 0.25), offer.Money)
	check("offer: Wing Power is 2 % of the training, without the timed boost", offer.Power == math.floor(train * 10800 * 0.02), offer.Power)
	check("offer: the tree grows by half of the money", near(offer.Growth, pen * 10800 * 0.125), offer.Growth)
	check("offer: it says how long, and that this absence opens the window", offer.Seconds == 10800 and offer.Away >= R.WindowSeconds and offer.Afk == 0)
	check("offer: asking changes nothing", data.RestedSeconds == 10800 and data.AwaySeconds == 10800 and data.TreeFund == 5000 and data.Stardust == 0)
	passes.DoubleWingPower = true
	check("offer: a training pass multiplies the training alone, no time away (2027-01-01)", Offline.Offer(player).Power == offer.Power)
	passes = {}
	data.MoneyBoostExpiresUnix = os.time() + 900
	local lent = Offline.Offer(player).Money
	passes.DoubleStardust = true
	check("offer: the 2x Money pass counts, 15 minutes of it do not", lent == offer.Money and Offline.Offer(player).Money == math.floor(pen * 2 * 10800 * 0.25), lent)
	passes, data.MoneyBoostExpiresUnix = {}, 0
	-- what the tree should grow out of a sum, worked out by hand: its next levels, `most` at the most; what stays: at most the next one's price
	local luck = ShopConfig.LadderByKey.Luck.Costs
	local function grown(level, fund, most)
		local got = {}
		while #got < most and luck[level + 1] and fund >= luck[level + 1] do
			level += 1
			fund -= luck[level]
			table.insert(got, "Luck" .. level)
		end
		return table.concat(got, ","), if luck[level + 1] then math.min(fund, luck[level + 1]) else 0, level
	end
	local cheap, fund = grown(0, 5000 + offer.Growth, 2)
	unsure = true
	local okU, infoU = claim()
	check("claim: while Roblox has not said whether he has 2x Money nothing is paid and the time stays", okU == false and infoU.reason == "Try again in a moment"
		and data.Stardust == 0 and data.RestedSeconds == 10800 and data.AwaySeconds == 10800)
	unsure = false
	local power0 = data.WingPower
	local ok, info, whole = claim()
	check("claim: pays the money and the Wing Power it showed", ok and data.Stardust == offer.Money and data.WingPower == power0 + offer.Power and info.Stardust == offer.Money
		and info.Power == offer.Power, `{data.Stardust} and {data.WingPower - power0}`)
	check("claim: the tree took its next levels and kept the rest, without the player's money", keysOf(info.Grown) == cheap and near(data.TreeFund, fund)
		and data.Stardust == offer.Money, `{keysOf(info.Grown)}, {data.TreeFund} left`)
	check("claim: done in one step without a yield, so nobody can leave in the middle of it", whole and data.RestedSeconds == 0 and data.AwaySeconds == 0)
	local before = `{data.Stardust} {data.WingPower} {data.TreeFund}`
	clock += 3
	local ok2, info2 = claim()
	check("claim: a second press gets the same answer and no second payment (a lost answer)", ok2 and info2.Id == info.Id and `{data.Stardust} {data.WingPower} {data.TreeFund}` == before)
	clock += 60
	local ok3, info3 = claim()
	check("claim: later there is nothing to claim", ok3 == false and info3.reason == "No Away Bonus yet" and `{data.Stardust} {data.WingPower} {data.TreeFund}` == before)
	flush()
	local snap = snaps[#snaps]
	check("client: the claim sends the levels and an empty offer", snap.Levels ~= nil and snap.Offline ~= nil and snap.Offline.Money == 0 and snap.Offline.Power == 0 and snap.TreeFund == nil)

	-- closed without a claim, then away again: everything adds up
	join(nil, { commons[1] })
	away(4000)
	away(5000)
	check("closed without a claim: the time waits and the next absence adds to it", data.RestedSeconds == 9000 and data.AwaySeconds == 9000)

	-- no pet in the pen
	join({ BestZone = 3 })
	away(7200)
	local empty = Offline.Offer(player)
	check("empty pen: no money yet, the training and the tree pay (one Common of the best section)", empty.NoPet and empty.Money == 0 and empty.Power > 0
		and near(empty.Growth, PetsConfig.SectionIncome[3] * 7200 * 0.125), empty.Growth)
	ok, info = claim()
	check("empty pen: the claim pays both and keeps the money's time", ok and info.Stardust == 0 and data.WingPower == empty.Power and data.RestedSeconds == 7200 and data.AwaySeconds == 0)
	clock += 60
	ok, info = claim()
	check("empty pen: after that it asks for a pet, as before", ok == false and info.reason == "Put a pet in your pen to claim your Away Bonus")
	data.OwnedPets.p1 = { Uid = "p1", SpeciesId = commons[1], SizeTier = "Normal", MutMod = "None" }
	data.PlotSlots[1].PetUid = "p1"
	data.TreeFund = 100000
	local power, grownBefore = data.WingPower, keysOf(Offline.Offer(player).Grown)
	ok, info = claim()
	check("empty pen: with a pet in it the money comes, the training and the tree are not paid twice", ok and info.Stardust == math.floor(7200 * 0.25) and data.WingPower == power
		and grownBefore == "" and #info.Grown == 0 and data.TreeFund == info.Cost, info.Stardust)

	-- the tree's levels: luck, and nothing else (2027-01-01)
	join({ TreeFund = 1e15 }, { commons[1] })
	away(700)
	local money = data.Stardust
	ok, info = claim()
	check("tree: two levels for one absence, however much is saved, and at most the next one's price stays", keysOf(info.Grown) == "Luck1,Luck2" and info.Next == "Luck" and info.NextLevel == 3
		and data.TreeFund == luck[3] and data.Levels.Luck == 2, data.TreeFund)
	check("tree: the player's money only got the bonus", data.Stardust == money + info.Stardust)
	join({ TreeFund = 100, Levels = { Luck = 3 } }, {})
	away(8 * 3600) -- the pen is empty: 1,800 of growth out of the 4 hours that count
	ok, info = claim()
	check("tree: what does not reach stays saved and is the bar toward the next level", #info.Grown == 0 and near(data.TreeFund, 1900) and info.Next == "Luck" and info.NextLevel == 4
		and info.Cost == luck[4] and info.Fund == data.TreeFund, data.TreeFund)
	join({ TreeFund = 1e15, Levels = { Luck = #luck } }, { commons[1] })
	away(3600)
	ok, info = claim()
	check("tree: with nothing left to grow it has no bar", ok and #info.Grown == 0 and info.Next == nil)
	join({ Stardust = 1000, Levels = {} }, { commons[1] })
	local spaces = data.MaxPedestals
	local bought, buy = actions.BuyLevel(player, { Key = "Income", Level = 1 })
	check("pen: a level costs its price, pays more and brings a bigger bag", bought and buy.Key == "Income" and buy.Level == 1 and buy.Value == ShopConfig.LadderByKey.Income.Values[2] and data.Stardust == 850
		and data.Levels.Income == 1 and data.BagCapacity == ShopConfig.PenBag(1) and data.MaxPedestals == spaces, data.BagCapacity)
	local twice, again2 = actions.BuyLevel(player, { Key = "Income", Level = 1 })
	check("pen: a second press on the same level buys nothing", twice == false and again2.reason == "Already bought" and data.Stardust == 850)
	local poor, why = actions.BuyLevel(player, { Key = "Luck", Level = 1 })
	check("tree: a level the player cannot pay for is refused", poor == false and why.reason == "Not enough money" and why.Cost == luck[1] and data.Stardust == 850)
	data.Stardust = 1e15
	for _ = 2, ShopConfig.PenSpaceAt do
		actions.BuyLevel(player, { Key = "Income" })
	end
	check("pen: one space more, once", data.MaxPedestals == spaces + 1 and data.Levels.Income == ShopConfig.PenSpaceAt, data.MaxPedestals)
	-- a save from before 2027-01-01: its many small steps become the last big one that gives no more than it had
	local older = { OwnedPets = {}, PlotSlots = {}, Levels = { Income = 7, Luck = 5, Training = 6, Bag = 2, Space = 1 }, BagCapacity = 200, MaxPedestals = 7, Stardust = 123 }
	reconcile(older, T)
	sanitize(older)
	local once = older.Levels.Income .. " " .. older.Levels.Luck
	sanitize(older)
	check("save: an older save's levels are turned into the new ones, once, and it keeps its bag, spaces and money", once == "3 4" and older.Levels.Income .. " " .. older.Levels.Luck == once and older.Levels.Training == nil and older.Levels.Bag == nil
		and older.BagCapacity == 200 and older.MaxPedestals == 7 and older.Stardust == 123 and ShopConfig.LadderValue("Income", older.Levels) <= 3.5, once)

	-- standing around (AFK)
	local function stand(seconds, busy)
		for _ = 1, seconds do
			clock += 1
			Offline.Tick(player, busy == true)
		end
	end
	join(nil, { commons[1] })
	stand(299)
	check("AFK: nothing under five minutes", data.AwaySeconds == 0)
	stand(131)
	check("AFK: after five minutes all of the time counts", data.AwaySeconds >= 420 and data.AwaySeconds <= 430 and player:GetAttribute("AwaySeconds") == data.AwaySeconds, data.AwaySeconds)
	local afk = Offline.Offer(player)
	check("AFK: no money, the pen pays that itself; the training and the tree pay", data.RestedSeconds == 0 and afk.Money == 0 and afk.Power == math.floor(data.AwaySeconds * 0.02)
		and near(afk.Growth, data.AwaySeconds * 0.125) and afk.Afk > 0 and afk.NoPet == false, `{afk.Power} power, {afk.Growth} growth`)
	local had = data.AwaySeconds
	root.Position = Vector3.new(10, 0, 0)
	stand(200)
	check("AFK: a step starts the five minutes again and keeps what was banked", data.AwaySeconds == had and Offline.Offer(player).Afk == 0)
	ok, info = claim()
	check("AFK: a claim pays it once", ok and info.Stardust == 0 and data.WingPower == afk.Power and data.AwaySeconds == 0)
	hubEvent(player)
	stand(290)
	hubEvent(player)
	stand(290)
	check("AFK: whoever presses something in the hub is not away", data.AwaySeconds == 0)
	stand(900, true)
	check("AFK: the training and a flight pay by themselves and do not count", data.AwaySeconds == 0)
	join(nil, { commons[1] })
	away(3 * 3600)
	claim()
	stand(330)
	afk = Offline.Offer(player)
	check("AFK: the window shows this time, not the hours that were claimed before it", afk.Away == 0 and afk.Seconds >= 300 and afk.Seconds <= 330, `{afk.Away} {afk.Seconds}`)

	-- the bought 2x
	join(nil, { commons[1] })
	away(4 * 3600)
	ok, info = claim()
	local s1, w1 = data.Stardust, data.WingPower
	clock += 30
	Offline.Double(player)
	check("2x: bought after a claim, it pays that bonus once more", data.Stardust == 2 * s1 and data.WingPower == 2 * w1 and data.OfflineDoubles == 0 and #sent == 1 and sent[1][1] == "ClaimRestedBonus"
		and sent[1][3].Stardust == info.Stardust and sent[1][3].Id ~= info.Id, data.Stardust)
	local first, left, at = grown(0, 1800, 2)
	local second, rest = grown(at, left + 1800, 2)
	check("2x: the tree grew twice as well (1,800 twice)", keysOf(info.Grown) == first and keysOf(sent[1][3].Grown) == second and near(data.TreeFund, rest),
		`{keysOf(info.Grown)} then {keysOf(sent[1][3].Grown)}, {data.TreeFund} left`)
	Offline.Double(player)
	check("2x: a second one waits for the next bonus instead of paying the same one a third time", data.Stardust == 2 * s1 and data.OfflineDoubles == 1)
	away(3600)
	offer = Offline.Offer(player)
	local plain = math.floor(3600 * 0.25 * ShopConfig.LadderValue("Income", data.Levels))
	check("2x: the waiting one shows in the next offer", offer.Times == 2 and offer.Money == 2 * plain and offer.Power == 2 * 72, offer.Money)
	local s2 = data.Stardust
	ok, info = claim()
	check("2x: and pays in the next claim, once", data.Stardust == s2 + 2 * plain and data.OfflineDoubles == 0 and info.Times == 2)
	join({ OfflineDoubles = 1 })
	away(3600)
	ok, info = claim()
	check("2x: a claim without money (empty pen) does not use it up", data.OfflineDoubles == 1 and info.Times == 1)
	join(nil, { commons[1] })
	away(3600)
	Offline.Double(player)
	check("2x: bought with a bonus waiting, it doubles that one", data.OfflineDoubles == 1 and data.Stardust == 0 and Offline.Offer(player).Money == 1800)
end)
if not okAll then
	fails += 1
	table.insert(out, "FAIL exception " .. tostring(err))
end
tmp:Destroy()
return string.format("OFFLINE BONUS %s (%d fails)\n%s", fails == 0 and "PASS" or "FAIL", fails, table.concat(out, "\n"))
