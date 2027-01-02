--!strict
-- FrostServer (owner, 2026-12-24: "a 2 week limited event with rewards"; docs/FROSTFALL.md): the Snowflakes of Frostfall: the
-- frosty pets that are traded in for them, the free gift of every visit of Boreas, and what they buy (EventsConfig.Frost). His visits
-- themselves are EventServer's, the pets with his modifiers and the pet of the Olympus Potion PetGachaServer's. No action here yields, so a
-- trade or a purchase is made whole or not at all.
-- HubServer loads it, as OfflineServer: ServerBootstrap's frozen ORDER does not list it.
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local IS_STUDIO = game:GetService("RunService"):IsStudio()

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any
local ShopConfig = require(Config:WaitForChild("ShopConfig", 10) :: ModuleScript) :: any
local Shared = ReplicatedStorage:WaitForChild("Shared", 10) :: Instance
local LuckMath = require(Shared:WaitForChild("LuckMath", 10) :: ModuleScript) :: any
local FrostTrade = require(Shared:WaitForChild("FrostTrade", 10) :: ModuleScript) :: any

local F = EventsConfig.Frost
local BOUGHT = { "PotionLuckExpiresUnix", "MoneyBoostExpiresUnix", "TrainBoostExpiresUnix", "SaveAllCredits", "PausedBoosts", "Trails" } -- what a purchase can change
local rng = Random.new()

type Info = { [string]: any }

local FrostServer = {}

local pm: any = nil
local gacha: any = nil
local analytics: any = nil
local shop: any = nil -- MonetizationServer

local REWARDS: { [string]: any } = {}
for _, r in F.Rewards do
	REWARDS[r.Id] = r
end

local function no(reason: string): (boolean, Info)
	return false, { reason = reason }
end

-- Pays (n > 0) or takes (n < 0) Snowflakes. `sku` names the reason in the analytics.
local function move(player: Player, data: any, n: number, sku: string)
	data.Snowflakes += n
	pm.PushSnapshot(player, { "Snowflakes", "FrostGift", "FrostBought", "GodLuck" })
	if analytics then
		pcall(analytics[if n > 0 then "LogSource" else "LogSink"], player, "Snowflakes", math.abs(n), data.Snowflakes, if n > 0 then "Gameplay" else "Shop", sku)
	end
end

-- Trade in frosty pets, all of the list or none: money and Snowflakes for each (Shared/FrostTrade), as long as the sleigh stands in the hub
local function trade(player: Player, payload: any): (boolean, Info?)
	local data = pm.GetData(player)
	local uids = if type(payload) == "table" then payload.Uids else nil
	if type(uids) ~= "table" or #uids == 0 or #uids > FrostTrade.MOST then
		return no("Bad request")
	elseif not EventsConfig.FrostState(os.time()).Live then
		return no("Frostfall is over")
	end
	local bonus = FrostTrade.Bonus(data)
	local moneyX = shop and shop.PassPerk(player, "DoubleStardust", "StardustMult") or 1
	local seen, flakes, money = {}, 0, 0
	for _, uid in uids do
		if type(uid) ~= "string" or seen[uid] or not FrostTrade.Can(data, uid) then
			return no("One of these pets can't be traded")
		end
		seen[uid] = true
		local f, m = FrostTrade.Worth(data.OwnedPets[uid], bonus, moneyX)
		flakes, money = flakes + f, money + m
	end
	for uid in seen do
		data.OwnedPets[uid] = nil
	end
	pm.PushSnapshot(player, { "OwnedPets" })
	pm.AddStardust(player, money, "Gameplay", "FrostTrade")
	move(player, data, flakes, "FrostTrade")
	pm.SyncAttributes(player) -- PetCount
	return true, { Pets = #uids, Snowflakes = flakes, Stardust = money }
end

local function gift(player: Player, _: any): (boolean, Info?)
	local data, now = pm.GetData(player), EventsConfig.FrostState(os.time())
	if not now.Active then
		return no("Boreas brings it on his next visit")
	elseif data.FrostGift == now.Cycle then
		return no("Already opened")
	end
	data.FrostGift = now.Cycle
	move(player, data, F.Gift, "BoreasGift")
	return true, { Snowflakes = F.Gift }
end

-- the season's film (Cine/FrostIntro) has begun for him
local function seen(player: Player, _: any): (boolean, Info?)
	local now = EventsConfig.FrostState(os.time())
	if now.Live then
		pm.GetData(player).FrostSeen = now.Cycle
		pm.PushSnapshot(player, { "FrostSeen" })
	end
	return true, nil
end

-- "Freeze a Pet": one of the player's own pets that has no modifier yet gets one of Boreas' three for good. Returns it as
-- PetGachaServer's grants do, or nil and why not.
local function freeze(data: any, uid: any): (Info?, string)
	local pet = if type(uid) == "string" then data.OwnedPets[uid] else nil
	if not (pet and PetsConfig.ById[pet.SpeciesId]) then
		return nil, "Pick one of your pets"
	elseif (pet.MutMod or "None") ~= "None" then
		return nil, "This pet has an effect already"
	end
	pet.MutMod = LuckMath.EventMod(rng, "Frost")
	return { Uid = uid, SpeciesId = pet.SpeciesId, Rarity = pet.Rarity, SizeTier = pet.SizeTier, Scale = pet.SizeMult,
		MutMod = pet.MutMod, IsNew = false, AutoDeleted = false, BagFull = false }, ""
end

local function buy(player: Player, payload: any): (boolean, Info?)
	local data, now = pm.GetData(player), EventsConfig.FrostState(os.time())
	local r = if type(payload) == "table" and type(payload.Id) == "string" then REWARDS[payload.Id] else nil
	if not r then
		return no("Bad request")
	elseif not now.Live then
		return no("Frostfall is over")
	elseif EventsConfig.FrostHad(r, data.FrostBought[r.Id], now) then
		return no(if r.Once == "Visit" then "Back in stock when Boreas comes" else "You have it already")
	elseif r.Pass and shop and shop.OwnsPass(player, r.Pass) then
		return no("Your pass already does this")
	elseif data.Snowflakes < r.Price then
		return no("Not enough Snowflakes")
	end
	local got: Info = { Id = r.Id, Name = r.Name, Minutes = r.Minutes }
	if r.Id == "Olympus" then
		data.GodLuck += 1
	elseif r.Boost then
		ShopConfig.AddBoost(data, r.Boost, r.Minutes * 60, os.time())
	elseif r.Id == "SaveAll" then
		ShopConfig.AddBoost(data, "SaveAllCredits", 1, os.time())
	elseif r.Id == "Trail" then
		data.Trails.Snow = true
	elseif r.Id == "Freeze" then
		local pet, why = freeze(data, payload.Uid)
		if not pet then
			return no(why)
		end
		got.Pet = pet
		pm.PushSnapshot(player, { "OwnedPets" })
	elseif r.Id == "Egg" then
		got.Hatched = gacha.HatchEggs(player, 1) -- rolled as the one for Robux is
		if not got.Hatched then
			return no("Something went wrong, try again")
		end
	else
		got.Pet = if r.Pet then gacha.GrantPet(player, r.Pet, nil, nil, true) else gacha.GrantFrozen(player)
		if not got.Pet then
			return no("Something went wrong, try again")
		end
	end
	data.FrostBought[r.Id] = now.Cycle
	move(player, data, -r.Price, "Frost" .. r.Id)
	pm.PushSnapshot(player, BOUGHT)
	pm.SyncAttributes(player) -- GodLuck, SnowTrail, a frozen companion, and the luck of all of them
	return true, got
end

-- The Snow Trail's switch: Trails.Snow is true or false once it is bought. It is his for good, so this works after the event too.
local function trail(player: Player, payload: any): (boolean, Info?)
	local data = pm.GetData(player)
	local on = if type(payload) == "table" then payload.On else nil
	if type(on) ~= "boolean" or data.Trails.Snow == nil then
		return no("Bad request")
	end
	data.Trails.Snow = on
	pm.PushSnapshot(player, { "Trails" })
	pm.SyncAttributes(player)
	return true, nil
end

-- Release day (owner, 2026-12-24, asked when Frostfall starts: "On release day"). Until the game is public only its owner and those
-- they let in can play, so the first player who is neither the owner nor a friend of theirs starts the three weeks. One DataStore
-- entry keeps that second for all servers; each shows it as the workspace attribute FrostStart, 0 while it has not begun. A date in
-- EventsConfig.Frost.StartUnix goes before it.
-- shortcut: a tester who is no friend of the owner starts it too; if that happens, set StartUnix to the real day.
local function released(): boolean
	local ok, at = pcall(function(): any
		local store, public = game:GetService("DataStoreService"):GetDataStore("Constellation_Frostfall_v1"), false
		for _, player in Players:GetPlayers() do
			public = public or (player.UserId ~= game.CreatorId and not player:IsFriendsWithAsync(game.CreatorId))
		end
		return if public then store:UpdateAsync("Start", function(old: any)
			return old or os.time()
		end) else store:GetAsync("Start")
	end)
	if not ok then
		warn(`[FrostServer] no answer yet when Frostfall starts: {at}`)
		return false
	end
	workspace:SetAttribute("FrostStart", at or 0)
	return at ~= nil
end

-- the loading screen is a winter night until the season is over (src/first/LoadingScreen.client.luau)
local function endWinter()
	local now = os.time()
	task.delay(math.max(0, EventsConfig.FrostState(now).SeasonEnds - now), function()
		local screen = ReplicatedFirst:FindFirstChild("LoadingScreen") -- its attributes come to a client together with it
		if screen then
			screen:SetAttribute("SeasonOver", true)
		end
	end)
end

function FrostServer.Init(c: any)
	pm, gacha, analytics, shop = c.Get("ProfileManager"), c.Get("PetGachaServer"), c.Get("AnalyticsManager"), c.Get("MonetizationServer")
	local hub = c.Get("HubServer")
	hub.RegisterAction("FrostGift", gift)
	hub.RegisterAction("FrostTrade", trade)
	hub.RegisterAction("FrostBuy", buy)
	hub.RegisterAction("FrostTrail", trail)
	hub.RegisterAction("FrostSeen", seen)
	if not IS_STUDIO and F.StartUnix == 0 then
		task.spawn(function()
			while not released() do
				task.wait(20)
			end
			endWinter()
		end)
	else
		endWinter()
	end
	-- Studio only: ServerStorage attribute TestFrost = Snowflakes for the first player
	if IS_STUDIO then
		local ServerStorage = game:GetService("ServerStorage")
		ServerStorage:GetAttributeChangedSignal("TestFrost"):Connect(function()
			local player = Players:GetPlayers()[1]
			local data = if player then pm.GetData(player) else nil
			if data then
				move(player, data, (tonumber(ServerStorage:GetAttribute("TestFrost")) or 0) - data.Snowflakes, "Test")
			end
		end)
	end
end

return FrostServer
