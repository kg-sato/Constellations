-- Shop receipts gate (Edit datamodel, no Play, no saves): python tools/studio.py luau tools/gates/shop_receipts.luau
-- Runs MonetizationServer's real Source against a stand-in game, ProfileManager and MarketplaceService, with made-up
-- product ids (every real id is still 0), and HubServer's real trainRate text with stand-in upvalues. Checks the Day 22
-- one-time boosts: what each receipt pays, that a repeated or retried receipt pays once, that the timed 2x Money is
-- the pass for 15 minutes, that pass owners are not sold what they have, and that 2x Training doubles Flap Training.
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
	-- give every product and pass a made-up id, as the Creator Hub will
	for i, p in ShopConfig.Products do
		p.Id = 9000 + i
		ShopConfig.ById[p.Id] = p
	end
	for i, p in ShopConfig.Passes do
		p.Id = 8000 + i
	end
	local data = { Receipts = {}, ReceiptOrder = {}, Stardust = 0, BestZone = 0, PotionLuckExpiresUnix = 0, TrainBoostExpiresUnix = 0,
		MoneyBoostExpiresUnix = 0, SaveAllCredits = 0, WingTier = 1, EquippedWingTier = 1, OverdriveCharge = 0 }
	local player = { UserId = 1, Name = "Fake", DisplayName = "Fake", attrs = { RandomItemsRestricted = false } }
	function player:GetAttribute(k) return self.attrs[k] end
	function player:SetAttribute(k, v) self.attrs[k] = v end
	local sig = { Connect = function() end }
	local fakePlayers = { PlayerAdded = sig, PlayerRemoving = sig }
	function fakePlayers:GetPlayers() return { player } end
	function fakePlayers:GetPlayerByUserId(id) return if id == 1 then player else nil end
	player.Parent = fakePlayers
	local prompts = {}
	local market = { PromptGamePassPurchaseFinished = sig }
	function market:PromptProductPurchase(_, id) table.insert(prompts, "product " .. id) end
	function market:PromptGamePassPurchase(_, id) table.insert(prompts, "pass " .. id) end
	local allPasses = false
	local storage = {}
	function storage:GetAttribute(k) return if k == "TestGrantAllPasses" then allPasses else nil end
	function storage:GetAttributeChangedSignal() return sig end
	local stage = {}
	function stage:GetService(name)
		if name == "Players" then return fakePlayers elseif name == "MarketplaceService" then return market
		elseif name == "ServerStorage" then return storage elseif name == "ReplicatedStorage" then return tmp end
		return game:GetService(name)
	end
	local saveOk, saves = true, 0
	local pm = {}
	function pm.GetData() return data end
	function pm.AddStardust(_, n) data.Stardust += n return data.Stardust end
	function pm.SyncAttributes() end
	function pm.PushSnapshot() end
	function pm.WaitForData() return data end
	function pm.SaveNow() saves += 1 return saveOk end
	local actions = {}
	local hub = { RegisterAction = function(name, fn) actions[name] = fn end }
	local remote = { FireClient = function() end, FireAllClients = function() end }
	local ctx = { Remotes = { Get = function() return remote end } }
	function ctx.Get(name) return if name == "ProfileManager" then pm elseif name == "HubServer" then hub else nil end
	local chunk = assert(loadstring(SSS.Systems.MonetizationServer.Source, "=MonetizationServer"))
	setfenv(chunk, setmetatable({ game = stage }, { __index = getfenv() }))
	local M = chunk()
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
	-- cash packs
	check("cash: a new player's pack pays 20K", receipt("CashPack", "c1") == G and data.Stardust == 20000, data.Stardust)
	check("cash: the same receipt again is granted without paying twice", receipt("CashPack", "c1") == G and data.Stardust == 20000, data.Stardust)
	data.BestZone = 3
	check("cash: section 3 pays 20K x 8", receipt("CashPack", "c2") == G and data.Stardust == 20000 + 160000, data.Stardust)
	check("cash: the big pack pays five packs", receipt("CashPackBig", "c3") == G and data.Stardust == 180000 + 800000, data.Stardust)
	check("cash: the shop's number is the server's", EventsConfig.Gift(ShopConfig.CashPacks.CashPack, 3, 0) == 160000 and EventsConfig.Gift(ShopConfig.CashPacks.CashPackBig, 0, 0) == 100000)
	-- 2x Training
	local now = os.time()
	check("train: 15 minutes from now", receipt("TrainBoost15", "t1") == G and math.abs(data.TrainBoostExpiresUnix - (now + 900)) <= 2, data.TrainBoostExpiresUnix - now)
	check("train: the same receipt adds nothing", receipt("TrainBoost15", "t1") == G and math.abs(data.TrainBoostExpiresUnix - (now + 900)) <= 2)
	check("train: a second one adds its 15 minutes", receipt("TrainBoost15", "t2") == G and math.abs(data.TrainBoostExpiresUnix - (now + 1800)) <= 2, data.TrainBoostExpiresUnix - now)
	-- 2x Money = the pass, timed
	check("money: no pass before", M.HasPass(player, "DoubleStardust") == false and M.HasPass(player, "DoubleWingPower") == false)
	check("money: 15 minutes from now", receipt("MoneyBoost15", "m1") == G and math.abs(data.MoneyBoostExpiresUnix - (now + 900)) <= 2)
	check("money: HasPass lends 2x Money and nothing else while it runs", M.HasPass(player, "DoubleStardust") == true and M.HasPass(player, "DoubleWingPower") == false and M.HasPass(player, "VIP") == false)
	local okPass, info = actions.PromptPurchase(player, { Kind = "Pass", Key = "DoubleStardust" })
	check("money: the real pass can still be bought while the boost runs", okPass == true and prompts[#prompts] == "pass 8003", info and info.reason)
	data.MoneyBoostExpiresUnix = now - 1
	check("money: over when its time is up", M.HasPass(player, "DoubleStardust") == false)
	-- never sell what a pass already does
	allPasses = true
	local n0 = #prompts
	local ok1, i1 = actions.PromptPurchase(player, { Kind = "Product", Key = "MoneyBoost15" })
	local ok2, i2 = actions.PromptPurchase(player, { Kind = "Product", Key = "SaveAllThree" })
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
	local missing = {}
	for _, p in ShopConfig.Products do
		local before = #data.ReceiptOrder
		if p.Key ~= "StarterBundle" and p.Key ~= "ServerSkyEvent" and p.Key ~= "SaveAllThree" then -- those need other systems
			if receipt(p.Key, "all_" .. p.Key) ~= G or #data.ReceiptOrder ~= before + 1 then
				table.insert(missing, p.Key)
			end
		end
	end
	check("receipt: every stand-alone product has a grant", #missing == 0, table.concat(missing, ","))
	-- HubServer.trainRate: the real function text with stand-in upvalues
	local src = SSS.Systems.HubServer.Source
	local body = string.match(string.gsub(src, "\r\n", "\n"), "local function trainRate%(player: Player, data: any%): number\n(.-)\nend\n")
	check("train: HubServer.trainRate found", body ~= nil)
	local pass = false
	local make = assert(loadstring("local WingsConfig, EventsConfig, ShopConfig, hasPass = ...\nreturn function(player, data)\n" .. body .. "\nend", "=trainRate"))
	local trainRate = make(WingsConfig, EventsConfig, ShopConfig, function() return pass end)
	local d = { EquippedWingTier = 1, OverdriveRemaining = 0, Levels = {}, TrainBoostExpiresUnix = 0 }
	local base = trainRate(player, d)
	d.TrainBoostExpiresUnix = os.time() + 60
	local boosted = trainRate(player, d)
	pass = true
	local both = trainRate(player, d)
	d.TrainBoostExpiresUnix = os.time() - 1
	check("train: the boost doubles Flap Training, times the pass, and ends on time", base == 1 and boosted == 2 and both == 4 and trainRate(player, d) == 2, string.format("%s %s %s", base, boosted, both))
	check("train: the 6 x AFK ceiling is in rates, so the boost keeps it", ShopConfig.TrainCeiling() <= 6 + 1e-9)
end)
tmp:Destroy()
if not okAll then
	fails += 1
	table.insert(out, "ERROR " .. tostring(err))
end
return (if fails == 0 then "SHOP RECEIPTS PASS" else "SHOP RECEIPTS FAIL " .. fails) .. "\n" .. table.concat(out, "\n")
