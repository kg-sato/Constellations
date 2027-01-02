-- Shop receipts gate (Edit datamodel, no Play, no saves): python tools/studio.py luau tools/gates/shop_receipts.luau
-- Runs MonetizationServer's and PetGachaServer's real Source against a stand-in game, ProfileManager, MarketplaceService and
-- DataStoreService, with made-up product ids (every real id is still 0), and HubServer's real trainX text with stand-in
-- upvalues. Checks the Day 22 one-time boosts: what each receipt pays, that a repeated or retried receipt pays once, that the
-- timed 2x Money is the pass for 15 minutes, that pass owners are not sold what they have, and that 2x Training doubles Flap
-- Training. 2026-12-23: the bundles, the Release Bundle's stock of 1,000 (numbers, repeats, a store that does not answer, a
-- player who leaves in the middle, the last one, two servers), the new passes, the Party Boost and the On flags; a receipt that
-- is there before the save, a store that is down for minutes, a second receipt of one bundle, and a pass Roblox cannot tell about.
-- 2026-12-26: Always Save All 3 bought at a landing, wings from a receipt in mid-flight. 2027-01-01: the Olympus Potion for Robux.
-- The training passes and the boost are its multiplier (HubServer trainX), no longer a part of trainRate. 2027-01-02: nobody is lent an unpaid pass
-- twice, a sale counts with Roblox's yes, and what the owner has switched off (OffSwitch) opens no window while its receipts are honoured.
local SSS = game:GetService("ServerScriptService")
local RS = game:GetService("ReplicatedStorage")
local tmp = Instance.new("Folder")
tmp.Name = "ShopTestTmp"
RS.Config:Clone().Parent = tmp
RS.Shared:Clone().Parent = tmp
tmp.Parent = game:GetService("ServerStorage")
local out, fails = {}, 0
local function check(name, ok, detail)
	table.insert(out, (if ok then "PASS " else "FAIL ") .. name .. (if detail then " | " .. tostring(detail) else ""))
	fails += if ok then 0 else 1
end
local okAll, err = pcall(function()
	local ShopConfig = require(tmp.Config.ShopConfig)
	local EventsConfig = require(tmp.Config.EventsConfig)
	local WingsConfig = require(tmp.Config.WingsConfig)
	local PetsConfig = require(tmp.Config.PetsConfig)
	-- give every product and pass a made-up id, as the Creator Hub will
	for i, p in ShopConfig.Products do
		p.Id = 9000 + i
		ShopConfig.ById[p.Id] = p
	end
	for i, p in ShopConfig.Passes do
		p.Id = 8000 + i
	end
	local function newData() -- a fresh save: the real template, a new copy each time
		local t = SSS.Core.ProfileTemplate:Clone()
		t.Parent = tmp
		return require(t)
	end
	local saves_, joined = {}, nil -- player -> its save; the PlayerAdded handler
	local fakePlayers = { PlayerAdded = { Connect = function(_, fn) joined = joined or fn end }, PlayerRemoving = { Connect = function() end } }
	local list = {}
	local function newPlayer(id)
		local p = { UserId = id, Name = "Fake" .. id, DisplayName = "Fake" .. id, attrs = { RandomItemsRestricted = false }, Parent = fakePlayers }
		function p:GetAttribute(k) return self.attrs[k] end
		function p:SetAttribute(k, v) self.attrs[k] = v end
		saves_[p] = newData()
		list[id] = p
		return p, saves_[p]
	end
	local player, data = newPlayer(1)
	local sig = { Connect = function() end }
	function fakePlayers:GetPlayers() return list end
	function fakePlayers:GetPlayerByUserId(id) return list[id] end
	local prompts, bought, mute = {}, {}, {} -- mute: a user Roblox gives no answer about
	local passDone = nil -- the handler of "he bought a pass", which his own game sends
	local market = { PromptGamePassPurchaseFinished = { Connect = function(_, fn) passDone = fn end } }
	function market:UserOwnsGamePassAsync(userId, passId)
		if mute[userId] then error("503") end
		return bought[userId .. ":" .. passId] == true
	end
	function market:PromptProductPurchase(_, id) table.insert(prompts, "product " .. id) end
	function market:PromptGamePassPurchase(_, id) table.insert(prompts, "pass " .. id) end
	local allPasses, changed = false, {}
	local storage = {}
	local played = nil -- ServerStorage's TestStockLeft
	function storage:GetAttribute(k) return if k == "TestGrantAllPasses" then allPasses elseif k == "TestStockLeft" then played else nil end
	function storage:SetAttribute(k, v)
		assert(k == "TestStockLeft", k)
		played = v
		changed.TestStockLeft()
	end
	function storage:GetAttributeChangedSignal(name) return { Connect = function(_, fn) changed[name] = fn end } end
	-- the limited stock's DataStore: one shelf that every "server" shares; down = Roblox does not answer
	local shelf, down, onUpdate = nil, false, nil
	local function copy(v)
		return if type(v) == "table" then game:GetService("HttpService"):JSONDecode(game:GetService("HttpService"):JSONEncode(v)) else v
	end
	local dss = {}
	function dss:GetDataStore()
		return {
			GetAsync = function() if down then error("502: API Services rejected request") end return copy(shelf) end,
			UpdateAsync = function(_, _, fn)
				if down then error("502: API Services rejected request") end
				shelf = copy(fn(copy(shelf)))
				if onUpdate then onUpdate() end
				return copy(shelf)
			end,
		}
	end
	local studio = true -- what the server under test is told it runs in: only a live one uses the DataStore
	local runs = { IsStudio = function() return studio end }
	local stage = {}
	function stage:GetService(name)
		if name == "Players" then return fakePlayers elseif name == "MarketplaceService" then return market
		elseif name == "ServerStorage" then return storage elseif name == "ReplicatedStorage" then return tmp
		elseif name == "DataStoreService" then return dss elseif name == "RunService" then return runs end
		return game:GetService(name)
	end
	local saveOk, saves = true, 0
	local pm = { Releasing = sig }
	function pm.GetData(p) return saves_[p] end
	function pm.AddStardust(p, n) saves_[p].Stardust += n return saves_[p].Stardust end
	function pm.SyncAttributes() end
	function pm.RecomputeLuck() return 1 end
	function pm.PushSnapshot() end
	local late = {} -- player -> the save that is still on its way
	function pm.WaitForData(p)
		if late[p] then saves_[p], late[p] = late[p], nil end
		return saves_[p]
	end
	function pm.Runtime(p) return { Away = p.away } end
	function pm.SaveNow() saves += 1 return saveOk end
	local actions, told, majors, doubles, winged = {}, {}, 0, 0, 0
	local hub = { RegisterAction = function(name, fn) actions[name] = fn end, AttachWing = function() winged += 1 end }
	local remote = { FireClient = function() end, FireAllClients = function(_, _, info) table.insert(told, info.Text) end }
	local sales = {} -- "Purchase_<key>" -> how often it was counted
	local modules = { AnalyticsManager = { LogCustom = function(_, name) sales[name] = (sales[name] or 0) + 1 end }, ProfileManager = pm, HubServer = hub, EventServer = { StartMajor = function() majors += 1 end },
		OfflineServer = { Double = function() doubles += 1 return { "Offline" } end } }
	local ctx = { Remotes = { Get = function() return remote end } }
	function ctx.Get(name) return modules[name] end
	local loop = nil -- the live server's look at the stock, asleep between two of them: task.spawn(loop) = 45 s later
	local onWait = nil
	local waits = 0
	local quick = setmetatable({ wait = function(s) -- no real seconds between two tries
		waits += 1
		assert(waits < 5000, "it waits for ever") -- (or Studio stands still for five minutes)
		if s == 45 then
			loop = coroutine.running()
			coroutine.yield()
		elseif onWait then
			onWait(s)
		end
	end }, { __index = task })
	local ahead = 0 -- MonetizationServer's clock: `ask` puts it on, a purchase window may open every 2 seconds
	local clock = setmetatable({ clock = function() return os.clock() + ahead end }, { __index = os })
	local function load(name)
		local chunk = assert(loadstring(SSS.Systems[name].Source, "=" .. name))
		setfenv(chunk, setmetatable({ game = stage, task = quick, warn = function() end, os = if name == "MonetizationServer" then clock else os }, { __index = getfenv() }))
		return chunk()
	end
	modules.PetGachaServer = load("PetGachaServer")
	modules.PetGachaServer.Init(ctx)
	local M = load("MonetizationServer")
	M.Init(ctx)
	local function id(key)
		for _, p in ShopConfig.Products do
			if p.Key == key then return p.Id end
		end
	end
	local function receipt(key, purchaseId, userId)
		return market.ProcessReceipt({ PlayerId = userId or 1, ProductId = id(key) or 1, PurchaseId = purchaseId, CurrencySpent = 0 }).Name
	end
	local G, N = "PurchaseGranted", "NotProcessedYet"
	local function ask(p, key, kind) -- the purchase window: true, or the server's reason for refusing it
		local n = #prompts
		ahead += 3
		local ok, info = actions.PromptPurchase(p, { Kind = kind or "Product", Key = key })
		return if ok then #prompts == n + 1 else info.reason
	end
	do
		local first, second = ask(player, "CashPack"), select(2, actions.PromptPurchase(player, { Kind = "Product", Key = "CashPack" }))
		check("prompt: a second window right after the first is refused", first == true and second.reason == "One moment" and ask(player, "CashPack") == true)
	end
	-- the stand-in for the limited pet until its own data is there
	local realPet = PetsConfig.ById.AngelCapybara ~= nil
	check("release: Angel Capybara is in PetsConfig", realPet)
	if not realPet then
		PetsConfig.ById.AngelCapybara = table.clone(PetsConfig.ById.PhotonMantis)
	end
	-- cash packs
	check("cash: a new player's pack pays 20K", receipt("CashPack", "c1") == G and data.Stardust == 20000, data.Stardust)
	check("cash: the same receipt again is granted without paying twice", receipt("CashPack", "c1") == G and data.Stardust == 20000, data.Stardust)
	data.BestZone = 3
	check("cash: section 3 pays 20K x 8", receipt("CashPack", "c2") == G and data.Stardust == 20000 + 160000, data.Stardust)
	check("cash: the big pack pays five packs", receipt("CashPackBig", "c3") == G and data.Stardust == 180000 + 800000, data.Stardust)
	check("cash: the shop's number is the server's", EventsConfig.Gift(ShopConfig.CashPacks.CashPack, 3, 0) == 160000 and EventsConfig.Gift(ShopConfig.CashPacks.CashPackBig, 0, 0) == 100000)
	player.attrs.PenPerSec = 1e6
	check("cash: a pack is never less than its minutes of pen income", receipt("CashPack", "c4") == G and data.Stardust == 980000 + 3e8, data.Stardust)
	data.Stardust, player.attrs.PenPerSec = 980000, nil
	local packs, better = { "CashPack", "CashPackBig", "CashPackHuge" }, true
	for i = 2, 3 do
		local a, b, small = ShopConfig.CashPacks[packs[i - 1]], ShopConfig.CashPacks[packs[i]], ShopConfig.CashPacks.CashPack
		local pa, pb
		for _, p in ShopConfig.Products do
			pa = if p.Key == packs[i - 1] then p.PriceRobux else pa
			pb = if p.Key == packs[i] then p.PriceRobux else pb
		end
		better = better and pb / b.BaseStardust < pa / a.BaseStardust and b.BaseStardust / small.BaseStardust == b.PenMinutes / small.PenMinutes
	end
	check("cash: every bigger pack is cheaper money, five and fifteen packs in both its numbers", better)
	-- 2x Training
	local now = os.time()
	check("train: 15 minutes from now", receipt("TrainBoost15", "t1") == G and math.abs(data.TrainBoostExpiresUnix - (now + 900)) <= 2, data.TrainBoostExpiresUnix - now)
	check("train: the same receipt adds nothing", receipt("TrainBoost15", "t1") == G and math.abs(data.TrainBoostExpiresUnix - (now + 900)) <= 2)
	check("train: a second one adds its 15 minutes", receipt("TrainBoost15", "t2") == G and math.abs(data.TrainBoostExpiresUnix - (now + 1800)) <= 2, data.TrainBoostExpiresUnix - now)
	-- 2x Money = the pass, timed
	check("money: no pass before", M.HasPass(player, "DoubleStardust") == false and M.HasPass(player, "DoubleWingPower") == false)
	check("money: 15 minutes from now", receipt("MoneyBoost15", "m1") == G and math.abs(data.MoneyBoostExpiresUnix - (now + 900)) <= 2)
	check("money: HasPass lends 2x Money and nothing else while it runs", M.HasPass(player, "DoubleStardust") == true and M.HasPass(player, "DoubleWingPower") == false and M.HasPass(player, "VIP") == false)
	ahead += 3
	local okPass, info = actions.PromptPurchase(player, { Kind = "Pass", Key = "DoubleStardust" })
	check("money: the real pass can still be bought while the boost runs", okPass == true and prompts[#prompts] == "pass 8003", info and info.reason)
	data.MoneyBoostExpiresUnix = now - 1
	check("money: over when its time is up", M.HasPass(player, "DoubleStardust") == false)
	-- never sell what a pass already does
	allPasses = true
	local n0 = #prompts
	ahead += 3
	local ok1, i1 = actions.PromptPurchase(player, { Kind = "Product", Key = "MoneyBoost15" })
	local ok2, i2 = actions.PromptPurchase(player, { Kind = "Product", Key = "SaveAllThree" })
	ahead += 3
	local ok3 = actions.PromptPurchase(player, { Kind = "Product", Key = "TrainBoost15" })
	check("prompt: pass owners are not sold 2x Money or Save All 3, and still get 2x Training", ok1 == false and ok2 == false and i1.reason == "Your pass already does this" and i2.reason == i1.reason and ok3 == true and #prompts == n0 + 1)
	allPasses = false
	-- the receipt rules still hold for the new products
	check("receipt: an unknown product stays unprocessed", market.ProcessReceipt({ PlayerId = 1, ProductId = 123, PurchaseId = "u1", CurrencySpent = 0 }).Name == N)
	check("receipt: an absent player stays unprocessed", receipt("CashPack", "a1", 2) == N and data.Stardust == 980000)
	saveOk = false
	check("receipt: a failed save is not granted to Roblox", receipt("CashPackBig", "f1") == N and data.Stardust == 980000 + 800000, data.Stardust)
	saveOk = true
	check("receipt: its retry is granted and pays nothing more", receipt("CashPackBig", "f1") == G and data.Stardust == 1780000, data.Stardust)
	local early, earlyData = newPlayer(6)
	saves_[early], late[early] = nil, earlyData
	check("receipt: one that is there before the save waits for it", receipt("CashPack", "w1", 6) == G and earlyData.Stardust == 20000, earlyData.Stardust)
	-- 2026-12-23: the new items. `other` stands in the same server
	local other, otherData = newPlayer(2)
	check("save: Bundles is a saved key, empty by default", type(otherData.Bundles) == "table" and next(otherData.Bundles) == nil)
	other.away = 0
	joined(other)
	check("bundle: a first visit is not sold the Explorer Bundle", other.attrs.Returning == false and ask(other, "ExplorerBundle") == "This bundle opens on your next visit")
	-- Starter Bundle: the pet, the next wings, a Cash Pack; once; not from wings 4 on
	local function petOf(d, species)
		for _, p in d.OwnedPets do
			if p.SpeciesId == species then return p end
		end
	end
	local function fillBag(d)
		d.BagCapacity = 1
		d.OwnedPets.full = { SpeciesId = "CloudPuppy", Rarity = "Rare", SizeTier = "Normal", SizeMult = 1, MutMod = "None", Level = 1, AcquiredUnix = 0, Locked = false }
	end
	check("starter: a new player is sold it", ask(other, "StarterBundle") == true)
	fillBag(otherData)
	check("starter: a Mythic pet, saved into a full bag, wings 2 worn and a Cash Pack", receipt("StarterBundle", "s1", 2) == G and petOf(otherData, "ZephyrDragonfly") ~= nil and PetsConfig.ById.ZephyrDragonfly.Rarity == "Mythic"
		and otherData.WingTier == 2 and otherData.EquippedWingTier == 2 and otherData.Stardust == 20000 and winged == 1, otherData.Stardust)
	check("starter: one per player, and the same receipt gives nothing more", ask(other, "StarterBundle") == "You already have this bundle"
		and receipt("StarterBundle", "s1", 2) == G and otherData.WingTier == 2 and otherData.Stardust == 20000)
	local function count(d)
		local n = 0
		for _ in d.OwnedPets do n += 1 end
		return n
	end
	local petsBefore = count(otherData)
	check("starter: a second one, bought past our window, pays its cash and no second pet or wings", receipt("StarterBundle", "s2", 2) == G and count(otherData) == petsBefore
		and otherData.WingTier == 2 and otherData.Bundles.StarterBundle == 1 and otherData.Stardust == 40000, otherData.Stardust)
	otherData.Stardust = 20000
	otherData.Bundles, otherData.WingTier = {}, 4
	check("starter: not from wings 4 on", ask(other, "StarterBundle") == "You have outgrown this bundle")
	-- Explorer Bundle: from the second visit on
	local third, thirdData = newPlayer(3)
	third.away, thirdData.WingTier, thirdData.EquippedWingTier, thirdData.BestZone = 50000, 5, 3, 2
	joined(third)
	check("explorer: a second visit is sold it", third.attrs.Returning == true and ask(third, "ExplorerBundle") == true)
	check("explorer: wings 6 worn, a Big Cash Pack and an hour of 2x Training", receipt("ExplorerBundle", "e1", 3) == G and thirdData.WingTier == 6 and thirdData.EquippedWingTier == 6
		and thirdData.Stardust == 300000 and math.abs(thirdData.TrainBoostExpiresUnix - os.time() - 3600) <= 2 and ask(third, "ExplorerBundle") == "You already have this bundle")
	thirdData.Bundles, thirdData.WingTier = {}, #WingsConfig.List
	check("explorer: not to a player with every pair of wings", ask(third, "ExplorerBundle") == "You have outgrown this bundle")
	-- 2x Bundle: both passes for ever, and nobody buys a part twice
	check("2x bundle: gives both passes, shown as owned, and nothing else", ask(third, "DoubleBundle") == true and receipt("DoubleBundle", "d1", 3) == G and M.HasPass(third, "DoubleStardust") and M.HasPass(third, "LuckyWings")
		and not M.HasPass(third, "VIP") and third.attrs.PassesOwned == "DoubleStardust,LuckyWings", third.attrs.PassesOwned)
	check("2x bundle: its owner is sold neither pass nor 15 minutes of one", ask(third, "DoubleStardust", "Pass") == "You already own this pass" and ask(third, "LuckyWings", "Pass") == "You already own this pass"
		and ask(third, "MoneyBoost15") == "Your pass already does this" and ask(third, "DoubleBundle") == "You already have this bundle")
	bought["4:8009"] = true -- 2x Final Luck
	local fourth, fourthData = newPlayer(4)
	joined(fourth)
	check("2x bundle: the owner of one of its passes is not sold it", fourth.attrs.PassesOwned == "LuckyWings" and ask(fourth, "DoubleBundle") == "You already own a part of this bundle", fourth.attrs.PassesOwned)
	-- a pass bought in the game: his own game says so, Roblox has the last word (its "no" may be an old answer)
	local buyer, faker = newPlayer(41), newPlayer(42)
	joined(buyer)
	joined(faker)
	local looks, atOnce = 0, nil
	sales = {}
	onWait = function()
		looks += 1
		atOnce = if looks == 1 then M.OwnsPass(buyer, "VIP") else atOnce
		if looks == 2 then bought["41:8002"] = true end
	end
	passDone(buyer, 8002, true)
	check("pass: his at once, and it stays when Roblox says yes a little later", atOnce == true and looks == 2 and M.OwnsPass(buyer, "VIP") and buyer.attrs.VIP == true, looks)
	check("pass: one sale, counted with that yes", sales.Purchase_VIP == 1 and saves_[buyer].PassLent.VIP == nil, sales.Purchase_VIP)
	looks = 0
	onWait = function() looks += 1 end
	passDone(faker, 8002, true)
	local taken = looks == 4 and not M.OwnsPass(faker, "VIP") and faker.attrs.VIP == false
	local again = false
	onWait = function() again = again or M.OwnsPass(faker, "VIP") end
	passDone(faker, 8002, true)
	check("pass: one that Roblox knows nothing of is taken back, and does not come again", taken and not again and not M.OwnsPass(faker, "VIP"), looks)
	local back, backData = newPlayer(42) -- the same save at the next visit: his game says it again as he joins
	backData.PassLent = saves_[faker].PassLent
	again = false
	onWait = function() again = again or M.OwnsPass(back, "VIP") end
	joined(back)
	passDone(back, 8002, true)
	check("pass: nor at the next visit, and none of it is a sale", not again and not M.OwnsPass(back, "VIP") and sales.Purchase_VIP == 1, sales.Purchase_VIP)
	saves_[back], list[42] = nil, faker
	bought["42:8002"] = true
	passDone(faker, 8002, true)
	check("pass: his after all when he really buys it", M.OwnsPass(faker, "VIP"))
	mute[41], onWait = true, nil
	passDone(buyer, 8010, true)
	check("pass: Roblox gives no answer = he keeps it", M.OwnsPass(buyer, "SkyMagnet"))
	mute[41] = nil
	passDone(buyer, 8001, false)
	check("pass: a closed window gives nothing", not M.OwnsPass(buyer, "MultiPet"))
	local unsure, unsureData = newPlayer(7)
	mute[7] = true
	onWait = function(s) if s == 30 then coroutine.yield() end end -- it asks for as long as he is here: the half minute between two rounds
	local asking = coroutine.create(joined)
	coroutine.resume(asking, unsure)
	local wait_ = "Not for sale right now, try again in a minute"
	check("2x bundle: not sold, nor 15 minutes of a pass, while Roblox cannot say who has one", M.PassUnknown(unsure, "DoubleStardust") and ask(unsure, "DoubleBundle") == wait_ and ask(unsure, "MoneyBoost15") == wait_
		and ask(unsure, "TrainBoost15") == true and not M.PassUnknown(third, "DoubleStardust") and not M.PassUnknown(fourth, "DoubleStardust"))
	unsureData.MoneyBoostExpiresUnix = os.time() + 60
	check("money: the 15 minutes are not the pass itself", M.HasPass(unsure, "DoubleStardust") == true and M.OwnsPass(unsure, "DoubleStardust") == false and M.OwnsPass(third, "DoubleStardust") == true)
	local price = {}
	for _, p in ShopConfig.Passes do price[p.Key] = p.PriceRobux end
	for _, p in ShopConfig.Products do price[p.Key] = p.PriceRobux end
	for _ = 1, 40 do coroutine.resume(asking) end -- twenty minutes without an answer
	mute[7], bought["7:8002"] = nil, true
	local before_ = M.OwnsPass(unsure, "VIP")
	coroutine.resume(asking)
	onWait = nil
	check("pass: Roblox answers after twenty minutes: his own pass is there", not before_ and M.OwnsPass(unsure, "VIP") and coroutine.status(asking) == "dead")
	modules.OffSwitch = { WORDS = "resting", Is = function(name) return name == "CashPack" or name == "VIP" end }
	local money_ = data.Stardust
	check("switched off: no window, in plain words; the rest is for sale", ask(player, "CashPack") == "resting" and ask(player, "VIP", "Pass") == "resting" and ask(player, "CashPackBig") == true)
	check("switched off: a receipt that still comes in is honoured", receipt("CashPack", "off1") == G and data.Stardust > money_)
	modules.OffSwitch = nil
	check("2x bundle: cheaper than its two passes", price.DoubleBundle < price.DoubleStardust + price.LuckyWings)
	-- 2027-01-01: the training passes, 2x 4x 8x 16x, one after the other
	local trainer = newPlayer(43)
	joined(trainer)
	local function times(p) return ShopConfig.TrainTimes(function(k) return M.HasPass(p, k) end) end
	local function nextOne(p) return ShopConfig.NextTrainPass(function(k) return M.HasPass(p, k) end) end
	local steps, dearer, was = times(trainer) == 1, true, 0
	for i, t in ShopConfig.TrainPasses do
		steps = steps and nextOne(trainer) == t.Key and ask(trainer, t.Key, "Pass") == true
		dearer = dearer and price[t.Key] > was and t.Mult == 2 ^ i
		was = price[t.Key]
		onWait = function() bought["43:" .. 8003 + i] = true end
		passDone(trainer, 8003 + i, true)
		steps = steps and times(trainer) == t.Mult
	end
	onWait = nil
	check("training passes: 2x, 4x, 8x, 16x, each sold after the one before, 9 Robux to start", steps and dearer and nextOne(trainer) == nil and price.DoubleWingPower == 9, times(trainer))
	local jumper = newPlayer(44)
	joined(jumper)
	onWait = function() bought["44:8006"] = true end
	passDone(jumper, 8006, true)
	onWait = nil
	check("training passes: with 8x the smaller ones are not sold, 16x is", times(jumper) == 8 and ask(jumper, "DoubleWingPower", "Pass") == "Your pass already does this" and ask(jumper, "Training4", "Pass") == "Your pass already does this"
		and ask(jumper, "Training16", "Pass") == true and nextOne(jumper) == "Training16", times(jumper))
	-- the new passes
	check("passes: 2x Final Luck and Sky Magnet do nothing before they are bought", M.PassPerk(buyer, "LuckyWings", "LuckAdd") == nil and fourth.attrs.CatchReach == 0)
	allPasses = true
	changed.TestGrantAllPasses()
	check("passes: Lucky Wings add 100% luck, VIP 50%, the magnet 9 studs", M.PassPerk(fourth, "LuckyWings", "LuckAdd") == 1 and M.PassPerk(fourth, "VIP", "LuckAdd") == 0.5 and fourth.attrs.CatchReach == 9)
	allPasses = false
	changed.TestGrantAllPasses()
	third.attrs.RandomItemsRestricted = true
	check("policy: luck is not sold where paid random items are not allowed; the bundles are", ask(third, "LuckyWings", "Pass") == "Not available for you right now" and ask(third, "VIP", "Pass") == "Not available for you right now" and ask(third, "CashPackHuge") == true)
	third.attrs.RandomItemsRestricted = false
	-- Party Boost: everybody here, once a receipt
	local t0 = os.time()
	for _, d in saves_ do d.MoneyBoostExpiresUnix, d.TrainBoostExpiresUnix = 0, 0 end
	otherData.MoneyBoostExpiresUnix = t0 + 600
	local okParty = receipt("PartyBoost", "p1", 3) == G and receipt("PartyBoost", "p1", 3) == G
	local all = true
	for p, d in saves_ do
		all = all and math.abs(d.TrainBoostExpiresUnix - t0 - 900) <= 2 and math.abs(d.MoneyBoostExpiresUnix - t0 - (if p == other then 1500 else 900)) <= 2
	end
	check("party: 15 minutes of both boosts for everybody, once, on top of what runs, and the server hears who", okParty and all and told[#told] == "Fake3 started a Party Boost: 2x Money and 2x Training for everyone here!", told[#told])
	check("time away: the 2x calls OfflineServer once a receipt", receipt("DoubleOffline", "o1") == G and receipt("DoubleOffline", "o1") == G and doubles == 1)
	-- the Release Bundle's stock: played in Studio, then a live server and its DataStore
	local LEFT = "Left_ReleaseBundle"
	local _, fifthData = newPlayer(5)
	played = 1
	changed.TestStockLeft()
	check("release: Studio plays the stock TestStockLeft says, and a test receipt lowers it", tmp:GetAttribute(LEFT) == 1 and receipt("ReleaseBundle", "s1", 5) == G and petOf(fifthData, "AngelCapybara").Serial == 1000
		and played == 0 and receipt("ReleaseBundle", "s1", 5) == G and played == 0 and shelf == nil)
	tmp:SetAttribute(LEFT, nil)
	studio = false
	local live = load("MonetizationServer")
	live.Init(ctx)
	check("release: the stock is looked at before a window opens", tmp:GetAttribute(LEFT) == nil and ask(fourth, "ReleaseBundle") == true and tmp:GetAttribute(LEFT) == 1000)
	down = true
	live.Start()
	check("release: not for sale while the store does not answer", tmp:GetAttribute(LEFT) == nil and ask(fourth, "ReleaseBundle") == "Not for sale right now, try again in a minute")
	down = false
	task.spawn(loop)
	check("release: 1,000 at the start, and the window opens", tmp:GetAttribute(LEFT) == 1000 and ask(fourth, "ReleaseBundle") == true)
	fillBag(fourthData)
	check("release: No. 1, saved into a full bag, locked, with its Big Cash Pack and two hours of training", receipt("ReleaseBundle", "r1", 4) == G and petOf(fourthData, "AngelCapybara") ~= nil and petOf(fourthData, "AngelCapybara").Serial == 1
		and petOf(fourthData, "AngelCapybara").Locked == true and fourthData.Bundles.ReleaseBundle == 1 and fourthData.Stardust == 100000 and math.abs(fourthData.TrainBoostExpiresUnix - t0 - 900 - 7200) <= 3)
	check("release: 999 left, and one per player", tmp:GetAttribute(LEFT) == 999 and ask(fourth, "ReleaseBundle") == "You already have this bundle")
	fourthData.OwnedPets = {}
	check("release: the same receipt again counts nothing and gives nothing", receipt("ReleaseBundle", "r1", 4) == G and shelf.Sold == 1 and next(fourthData.OwnedPets) == nil)
	down = true
	check("release: the store down in the middle of a sale: nothing given, asked again later", receipt("ReleaseBundle", "r2", 3) == N and thirdData.Bundles.ReleaseBundle == nil and thirdData.Receipts.r2 == nil)
	check("release: and nobody else is sold one meanwhile", tmp:GetAttribute(LEFT) == nil)
	down = false
	onUpdate = function() saves_[third] = nil end -- the player leaves while the number is on its way
	check("release: a player who left in the middle keeps the number", receipt("ReleaseBundle", "r2", 3) == N and shelf.Sold == 2 and thirdData.Bundles.ReleaseBundle == nil)
	onUpdate, saves_[third] = nil, thirdData
	check("release: and gets that pet when the receipt comes back", receipt("ReleaseBundle", "r2", 3) == G and shelf.Sold == 2 and petOf(thirdData, "AngelCapybara").Serial == 2 and thirdData.Bundles.ReleaseBundle == 2)
	local waited = 0
	down, onWait = true, function(s) -- the store is back after five minutes
		waited += s
		down = waited < 300
	end
	check("release: a store that is down for minutes is waited for", receipt("ReleaseBundle", "r5", 6) == G and petOf(earlyData, "AngelCapybara").Serial == 3 and tmp:GetAttribute(LEFT) == 997 and waited >= 300, waited)
	onWait = nil
	local cashBefore = earlyData.Stardust
	check("release: a second one, bought past our window, takes no number and gives no second pet", receipt("ReleaseBundle", "r6", 6) == G and shelf.Sold == 3 and count(earlyData) == 1 and earlyData.Bundles.ReleaseBundle == 3
		and earlyData.Stardust == cashBefore + 100000, earlyData.Stardust)
	shelf.Sold = 1000 -- sold out elsewhere since the last look
	check("release: a last look at the stock before the window opens", tmp:GetAttribute(LEFT) == 997 and ask(other, "ReleaseBundle") == "Sold out")
	shelf.Sold = 999 -- other servers sold 996
	task.spawn(loop)
	check("release: what other servers sold is seen here", tmp:GetAttribute(LEFT) == 1 and ask(other, "ReleaseBundle") == true)
	check("release: the last one is No. 1,000", receipt("ReleaseBundle", "r3", 2) == G and petOf(otherData, "AngelCapybara").Serial == 1000 and tmp:GetAttribute(LEFT) == 0)
	check("release: sold out, no window opens", ask(player, "ReleaseBundle") == "Sold out")
	check("release: who paid while the last one went still gets one", receipt("ReleaseBundle", "r4", 1) == G and petOf(data, "AngelCapybara").Serial == 1001 and tmp:GetAttribute(LEFT) == 0)
	-- Save All 3 bought with a full bag: the pets are saved, not turned into money
	do
		local full, fullData = newPlayer(8)
		fillBag(fullData)
		modules.PetGachaServer.OfferLanding(full, 3, 1, "run8")
		local money = fullData.Stardust
		check("save all 3: a full bag still gets the three pets it paid for", receipt("SaveAllThree", "f1", 8) == G and count(fullData) == 4 and fullData.Stardust == money and fullData.SaveAllCredits == 0, count(fullData))
	end
	do
		local p, d = newPlayer(9)
		joined(p)
		modules.PetGachaServer.OfferLanding(p, 3, 1, "run9")
		allPasses = "MultiPet"
		changed.TestGrantAllPasses()
		check("always save 3: bought with the three pets in front of him, it saves them all", count(d) == 3 and p.attrs.PassesOwned == "MultiPet" and not M.HasPass(p, "VIP"), count(d))
		allPasses = false
		changed.TestGrantAllPasses()
		modules.PetGachaServer.OfferLanding(p, 3, 1, "run10")
		modules.PetGachaServer.Choose(p, { RunId = "run10", Slots = { "2" } })
		local picked = count(d)
		allPasses = "VIP,MultiPet"
		changed.TestGrantAllPasses()
		check("always save 3: bought just after the pick, it brings the other two back, once", picked == 4 and count(d) == 6 and M.HasPass(p, "VIP"), count(d))
		changed.TestGrantAllPasses()
		check("always save 3: and never a second time", count(d) == 6 and d.SaveAllCredits == 0, count(d))
		allPasses = false
		changed.TestGrantAllPasses()
		local before, during = winged, nil
		p.attrs.ActiveState = "Flying"
		onWait = function() during, p.attrs.ActiveState = winged, "Hub" end -- he lands
		check("starter: a receipt in mid-flight puts the wings on after the landing", receipt("StarterBundle", "fly9", 9) == G and d.EquippedWingTier == 2 and during == before and winged == before + 1, during)
		onWait = nil
	end
	-- CALL THEM BACK (owner, 2027-01-02: only for a pet that is rare for the section, here section 3): what the result tells the client, and where a receipt goes
	do
		local p, d = newPlayer(53)
		joined(p)
		local told2, was = nil, remote.FireClient
		remote.FireClient = function(_, _, msg) told2 = if type(msg) == "table" and msg.Phase == "Result" then msg else told2 end
		local function land(id, ...)
			local three = {}
			for i, species in { ... } do
				three[i] = { SpeciesId = species, Rarity = PetsConfig.ById[species].Rarity, SizeTier = "Normal", MutMod = "None", Chance = 0.1, OneIn = 10 }
			end
			local had = count(d)
			told2 = nil
			local offer = modules.PetGachaServer.OfferLanding(p, 3, 1, id, nil, three)
			modules.PetGachaServer.Choose(p, { RunId = id, Slots = if offer.MaxPicks == 3 then { "1", "2", "3" } else { "1" } }) -- (as the client does)
			return count(d) - had, told2 and told2.CanCallBack
		end
		local got, shown = land("back1", "SparkWolf", "LightningGriffin", "CoilSnail")
		check("call back: nothing is offered when none of those that got away was rare for the section", got == 1 and shown == nil, shown)
		check("call back: a receipt that comes in all the same is kept for the next landing", receipt("SaveAllThree", "b1", 53) == G and count(d) == 1 and d.SaveAllCredits == 1, d.SaveAllCredits)
		got, shown = land("back2", "SparkWolf", "LightningGriffin", "CoilSnail")
		check("call back: and that one saves all three, rare or not, and uses it up", got == 3 and shown == nil and d.SaveAllCredits == 0, got)
		got, shown = land("back3", "SparkWolf", "StormDragon", "CoilSnail")
		check("call back: offered when a rare one got away", got == 1 and shown == true, shown)
		check("call back: then a receipt brings them back", receipt("SaveAllThree", "b2", 53) == G and count(d) == 7 and d.SaveAllCredits == 0, count(d))
		got, shown = land("back4", "StormDragon", "LightningGriffin", "CoilSnail")
		check("call back: not for a rare one he has saved himself", got == 1 and shown == nil, shown)
		allPasses = "MultiPet"
		changed.TestGrantAllPasses()
		check("call back: the pass bought now brings them back, rare or not", count(d) == 10, count(d))
		modules.MonetizationServer = M -- (an offer asks it for the pass)
		got = land("back5", "SparkWolf", "LightningGriffin", "CoilSnail")
		modules.MonetizationServer = nil
		check("call back: and with the pass every landing saves all three", got == 3, got)
		allPasses = false
		changed.TestGrantAllPasses()
		d.MultiPetTier = 2
		got, shown = land("back6", "SparkWolf", "LightningGriffin", "StormDragon")
		check("call back: he may still pick two, and the rare one that got away is offered", shown == true, tostring(got) .. " " .. tostring(shown))
		remote.FireClient = was
	end
	-- 2027-01-01, the Olympus Potion: what the one for Snowflakes does, one on top of another, each receipt once
	do
		local p, d = newPlayer(52)
		check("olympus: a window opens, also while one waits for its rescue", ask(p, "OlympusPotion") == true and receipt("OlympusPotion", "o_1", 52) == G and d.GodLuck == 1 and ask(p, "OlympusPotion") == true, d.GodLuck)
		check("olympus: the same receipt again adds nothing, another one does", receipt("OlympusPotion", "o_1", 52) == G and d.GodLuck == 1 and receipt("OlympusPotion", "o_2", 52) == G and d.GodLuck == 2, d.GodLuck)
		saveOk = false
		local first = receipt("OlympusPotion", "o_3", 52)
		saveOk = true
		check("olympus: a save that fails asks Roblox to come again, and the retry adds nothing", first == N and d.GodLuck == 3 and receipt("OlympusPotion", "o_3", 52) == G and d.GodLuck == 3, d.GodLuck)
		local left = {}
		for i = 1, 3 do
			modules.PetGachaServer.OfferLanding(p, 3, 1, "god" .. i)
			modules.PetGachaServer.Choose(p, { RunId = "god" .. i, Slots = { "1" } })
			left[i] = d.GodLuck
		end
		check("olympus: each of them goes with one rescue", table.concat(left, " ") == "2 1 0", table.concat(left, " "))
		p.attrs.RandomItemsRestricted = true
		local shut = ask(p, "OlympusPotion")
		p.attrs.RandomItemsRestricted = nil
		check("olympus: not sold where paid random items are not allowed, or while that is unknown", shut == "Not available for you right now" and ask(p, "OlympusPotion") == shut)
		p.attrs.RandomItemsRestricted = false
		local def = nil
		for _, q in ShopConfig.Products do def = if q.Key == "OlympusPotion" then q else def end
		local was = def.Id
		def.Id = 0
		check("olympus: no window before it is on the site", ask(p, "OlympusPotion") == "Coming soon")
		def.Id = was
	end
	-- 2026-12-27, the Winter Egg: rolled inside the receipt, once; nothing about luck in it
	local egger, eggData = newPlayer(51)
	local toasts = {}
	remote.FireClient = function(_, _, kind, info) -- NotifyClient(kind, info)
		if kind == "Reward" and info.Hatched then
			table.insert(toasts, info)
		end
	end
	local function hatched(d)
		local n, wrong = 0, 0
		for _, p in d.OwnedPets do
			local def = PetsConfig.ById[p.SpeciesId]
			for _, h in EventsConfig.WinterEgg.Hatch do
				if h.Id == p.SpeciesId then
					n += 1
					wrong += if p.SizeTier == "Normal" and p.MutMod == "None" and p.Rarity == def.Rarity then 0 else 1
				end
			end
		end
		return n, wrong
	end
	check("egg: sold in Frostfall", ask(egger, "WinterEgg1") == true and ask(egger, "WinterEgg3") == true and ask(egger, "WinterEgg10") == true)
	check("egg: one receipt, one pet, and its player is told which", receipt("WinterEgg1", "w_1", 51) == G and hatched(eggData) == 1 and #toasts == 1 and #toasts[1].Hatched == 1 and toasts[1].Key == "WinterEgg1", hatched(eggData))
	check("egg: the same receipt again hatches nothing more", receipt("WinterEgg1", "w_1", 51) == G and hatched(eggData) == 1 and #toasts == 1, hatched(eggData))
	saveOk = false
	local first = receipt("WinterEgg3", "w_3", 51)
	local after = hatched(eggData)
	saveOk = true
	check("egg: a save that fails asks Roblox to come again, and the retry rolls nothing new", first == N and after == 4 and receipt("WinterEgg3", "w_3", 51) == G and hatched(eggData) == 4, hatched(eggData))
	fillBag(eggData)
	check("egg: a full bag takes all ten", receipt("WinterEgg10", "w_10", 51) == G and hatched(eggData) == 14, hatched(eggData))
	saves_[egger] = nil
	check("egg: he left in the middle: not processed, nothing rolled", receipt("WinterEgg10", "w_11", 51) == N and hatched(eggData) == 14)
	saves_[egger] = eggData
	check("egg: his next visit gets it", receipt("WinterEgg10", "w_11", 51) == G and hatched(eggData) == 24)
	local frostState = EventsConfig.FrostState
	EventsConfig.FrostState = function() return { Live = false } end
	check("egg: not sold when Frostfall is over, a late receipt still hatches", ask(egger, "WinterEgg1") == "Frostfall is over" and receipt("WinterEgg1", "w_12", 51) == G and hatched(eggData) == 25)
	EventsConfig.FrostState = frostState
	local barred = true
	for _, v in { true, "?" } do -- "?" = Roblox has not answered yet
		egger.attrs.RandomItemsRestricted = if v == "?" then nil else v
		barred = barred and ask(egger, "WinterEgg1") == "Not available for you right now" and ask(egger, "WinterEgg10") == "Not available for you right now"
	end
	egger.attrs.RandomItemsRestricted = false
	check("egg: not sold where paid random items are not allowed, or while that is unknown", barred)
	egger.attrs.EffectiveLuck, egger.attrs.VIP, eggData.PotionLuckExpiresUnix = EventsConfig.LuckCap, true, os.time() + 9999
	eggData.OwnedPets = {}
	for i = 1, 400 do -- 4,000 eggs with all the luck there is
		eggData.Receipts, eggData.ReceiptOrder = {}, {}
		receipt("WinterEgg10", "many_" .. i, 51)
	end
	local seen, far = {}, {}
	for _, p in eggData.OwnedPets do
		seen[p.SpeciesId] = (seen[p.SpeciesId] or 0) + 1
	end
	for _, h in EventsConfig.WinterEgg.Hatch do
		local q = h.Parts / EventsConfig.WinterEgg.Whole
		if math.abs((seen[h.Id] or 0) - 4000 * q) > 5 * math.sqrt(4000 * q * (1 - q)) then -- five times the usual spread
			table.insert(far, h.Id)
		end
	end
	local _, wrong = hatched(eggData)
	check("egg: 4,000 of them with the highest luck fall as the card says, all Normal and plain", #far == 0 and wrong == 0 and hatched(eggData) == 4000,
		string.format("%s %s %s %s %s %s", seen.RimeWolf or 0, seen.SnowOwlKnight or 0, seen.KrampusRam or 0, seen.FrozenHydra or 0, seen.BlizzardTitan or 0, seen.AuroraWyrm or 0))
	-- its card (UI/EggCard's real Shown, with stand-ins for the game and the rest of the interface)
	do
		local ids, live, says = {}, true, false
		local env = setmetatable({
			game = { GetService = function(_, name) return if name == "ReplicatedStorage" then tmp elseif name == "RunService" then { IsStudio = function() return studio end } else game:GetService(name) end },
			script = { Parent = { WaitForChild = function(_, name) return name end } },
			require = function(m) return if typeof(m) == "Instance" and m.Name ~= "UITheme" then require(m) else { Attr = function(k) return if k == "RandomItemsRestricted" then says else nil end } end,
		}, { __index = getfenv() })
		local chunk = assert(loadstring(game:GetService("StarterPlayer").StarterPlayerScripts.UI.EggCard.Source, "=EggCard"))
		setfenv(chunk, env)
		local Card = chunk()
		local function shown(inStudio, made) -- made: how many of the three have an Id on the site
			local was, n = studio, 0
			studio = inStudio
			for _, p in ShopConfig.Products do
				if EventsConfig.WinterEgg.Eggs[p.Key] then
					n += 1
					ids[p], p.Id = p.Id, if n <= made then p.Id else 0
				end
			end
			EventsConfig.FrostState = function() return { Live = live } end
			local yes = Card.Shown()
			EventsConfig.FrostState, studio = frostState, was
			for p, id_ in ids do p.Id = id_ end
			return yes
		end
		check("egg card: the published game does not show it while a product has no Id", shown(false, 0) == false and shown(false, 1) == false and shown(false, 2) == false and shown(false, 3) == true and shown(true, 0) == true)
		says = true -- may not buy paid random items: the card stays, with the one egg for Snowflakes
		local flakesOnly = shown(false, 3) == true
		says, live = false, false
		check("egg card: a player who may not buy paid random items sees it too (the egg for Snowflakes), nobody after Frostfall", flakesOnly and shown(false, 3) == false)
	end
	-- the flags: an item that is off opens no window, and its receipts are honoured all the same
	local offPrompt, missing = {}, {}
	for _, list_ in { ShopConfig.Passes, ShopConfig.Products } do
		for _, p in list_ do
			local was = p.On
			if type(was) ~= "boolean" then table.insert(offPrompt, p.Key) end
			p.On = false
			if ask(player, p.Key, if list_ == ShopConfig.Passes then "Pass" else "Product") ~= "Not for sale" then table.insert(offPrompt, p.Key) end
			p.On = was
		end
	end
	check("flags: On is set on every item, and off means no purchase window", #offPrompt == 0, table.concat(offPrompt, ","))
	for _, p in ShopConfig.Products do
		local before = #data.ReceiptOrder
		if receipt(p.Key, "all_" .. p.Key) ~= G or #data.ReceiptOrder ~= before + 1 then
			table.insert(missing, p.Key)
		end
	end
	check("receipt: every product has a grant, those that are off too", #missing == 0 and majors == 1, table.concat(missing, ","))
	-- the save and the client's copy know the new field
	local PMS = SSS.Core.ProfileManager.Source
	check("save: ProfileManager repairs Bundles as a map, sends it to its player and adds Lucky Wings to the luck",
		string.find(PMS, 'local SNAPSHOT_KEYS = {[^}]-"Bundles"') ~= nil and string.find(PMS, 'local MAP_FIELDS = {[^}]-"Bundles"') ~= nil and string.find(PMS, '"LuckyWings", "LuckAdd"', 1, true) ~= nil)
	-- HubServer.trainX: the real function text with stand-in upvalues
	local src = SSS.Systems.HubServer.Source
	local body = string.match(string.gsub(src, "\r\n", "\n"), "local function trainX%(player: Player, data: any%): number\n(.-)\nend\n")
	check("train: HubServer.trainX found", body ~= nil)
	local pass = nil
	local make = assert(loadstring("local ShopConfig, hasPass = ...\nreturn function(player, data)\n" .. string.gsub(body, ": boolean", "") .. "\nend", "=trainX"))
	local trainX = make(ShopConfig, function(_, key) return key == pass end)
	local d = { TrainBoostExpiresUnix = 0 }
	local base = trainX(player, d)
	d.TrainBoostExpiresUnix = os.time() + 60
	local boosted = trainX(player, d)
	pass = "DoubleWingPower"
	local both = trainX(player, d)
	d.TrainBoostExpiresUnix = os.time() - 1
	pass = "Training16"
	local best = trainX(player, d)
	pass = "DoubleWingPower"
	check("train: the boost doubles the training's multiplier, times the pass, and ends on time", base == 1 and boosted == 2 and both == 4 and trainX(player, d) == 2 and best == 16, string.format("%s %s %s", base, boosted, both))
	check("train: the 6 x AFK ceiling is in rates, so the boost keeps it", ShopConfig.TrainCeiling() <= 6 + 1e-9)
end)
tmp:Destroy()
if not okAll then
	fails += 1
	table.insert(out, "ERROR " .. tostring(err))
end
return (if fails == 0 then "SHOP RECEIPTS PASS" else "SHOP RECEIPTS FAIL " .. fails) .. "\n" .. table.concat(out, "\n")
