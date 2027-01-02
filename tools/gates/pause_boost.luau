-- Pausing a boost (Edit datamodel, no Play, no saves): python tools/studio.py luau tools/gates/pause_boost.luau
-- Owner, 2027-01-01: "Make it so that clicking on a effect pauses it, only works for non event consumables". ProfileManager, HubServer,
-- MonetizationServer and PetGachaServer run from their Source with a stand-in clock, player and remotes: a paused boost stands
-- still and counts nowhere, what he buys or wins meanwhile joins its rest, it is there after a rejoin, and quick clicks win nothing.
local SSS = game:GetService("ServerScriptService")
local RS = game:GetService("ReplicatedStorage")
local tmp = Instance.new("Folder")
tmp.Name = "PauseTestTmp"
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
	local T, ShopConfig, Pets = require(tmp.ProfileTemplate), require(tmp.Config.ShopConfig), require(tmp.Config.PetsConfig)
	local now = 1767283200.0
	local signal = { Connect = function() end }
	local players = { PlayerAdded = signal, PlayerRemoving = signal, GetPlayers = function()
		return {}
	end }
	local stage = {}
	function stage:GetService(name)
		return if name == "ReplicatedStorage" then tmp elseif name == "Players" then players else game:GetService(name)
	end
	local env = {
		game = stage, script = { Parent = tmp },
		os = { clock = function()
			return now
		end, time = function()
			return math.floor(now)
		end },
		task = setmetatable({ delay = function() end }, { __index = task }),
	}
	local function load(ms, tail)
		local src, n = string.gsub(ms.Source, "\nreturn " .. ms.Name .. "%s*$", "\nreturn " .. tail .. "\n")
		assert(n == 1, ms.Name .. ": last line not found")
		local chunk = assert(loadstring(src, "=" .. ms.Name))
		setfenv(chunk, setmetatable(table.clone(env), { __index = getfenv() }))
		return chunk()
	end
	local remote = { FireClient = function() end, FireAllClients = function() end }
	local PM, reconcile, sanitize, profiles, usePm = load(SSS.Core.ProfileManager, "ProfileManager, reconcile, sanitize, profiles, function(c, r) ctx, snapshotRemote = c, r end")
	local Hub, trainX, openGifts, useHub = load(SSS.Systems.HubServer, "HubServer, trainX, openGifts, function(c, m) ctx, pm = c, m end")
	local Shop, GRANTS, pause, useShop = load(SSS.Systems.MonetizationServer, "MonetizationServer, GRANTS, onPauseBoost, function(c, m) ctx, pm = c, m end")
	local Gacha = load(SSS.Systems.PetGachaServer, "PetGachaServer")
	local mods = { ProfileManager = PM, HubServer = Hub, MonetizationServer = Shop, PetGachaServer = Gacha }
	local ctx = { Modules = mods, Get = function(name)
		return mods[name]
	end, Remotes = { Get = function()
		return remote
	end } }
	usePm(ctx, remote)
	useHub(ctx, PM)
	useShop(ctx, PM)
	Gacha.Init(ctx)

	local player, data, attrs
	local function join(save) -- as a save that is loaded: what is missing filled in, what is wrong repaired
		reconcile(save, T)
		sanitize(save)
		data, attrs = save, { RandomItemsRestricted = false }
		player = { UserId = 1, Name = "Fake", DisplayName = "Fake", Parent = players, GetAttribute = function(_, k)
			return attrs[k]
		end, SetAttribute = function(_, k, v)
			attrs[k] = v
		end }
		profiles[player] = { Data = data }
	end
	local function press(key, on)
		return (pause(player, { Key = key, On = on }))
	end
	local TRAIN, MONEY, LUCK, SAVE = "TrainBoostExpiresUnix", "MoneyBoostExpiresUnix", "PotionLuckExpiresUnix", "SaveAllCredits"

	-- the three timed ones: off while paused, on again after
	join({})
	PM.RecomputeLuck(player)
	local calm = { trainX(player, data), attrs.EffectiveLuck }
	for _, key in { TRAIN, MONEY, LUCK } do
		check(key .. ": nothing to pause, nothing to go on with", not press(key, false) and not press(key, true) and data[key] == 0 and next(data.PausedBoosts) == nil)
		ShopConfig.AddBoost(data, key, 600, now)
	end
	PM.RecomputeLuck(player)
	local rate, luck = trainX(player, data), attrs.EffectiveLuck
	check("before: all three count", rate == 2 * calm[1] and luck > calm[2] and Shop.HasPass(player, "DoubleStardust"), rate .. " " .. tostring(luck))
	for _, key in { TRAIN, MONEY, LUCK } do
		check(key .. ": pauses once", press(key, false) and not press(key, false) and data[key] == 0 and data.PausedBoosts[key] == 599, data.PausedBoosts[key])
	end
	check("paused: none of them counts", trainX(player, data) == calm[1] and attrs.EffectiveLuck == calm[2] and not Shop.HasPass(player, "DoubleStardust"))
	now += 86400
	check("paused: a day later the time stands still", data.PausedBoosts[TRAIN] == 599 and trainX(player, data) == calm[1])

	-- bought, won and given while paused
	GRANTS.TrainBoost15(player, data)
	GRANTS.LuckPotion15(player, data)
	openGifts(player, data, { { Kind = "Money", Minutes = 10 } }, 0, "Test")
	check("more of a paused one joins its rest and does not start it", data.PausedBoosts[TRAIN] == 1499 and data.PausedBoosts[LUCK] == 1499 and data.PausedBoosts[MONEY] == 1199
		and data[TRAIN] + data[LUCK] + data[MONEY] == 0, data.PausedBoosts[MONEY])

	-- he leaves and comes back: through JSON, as the store keeps it
	local http = game:GetService("HttpService")
	join(http:JSONDecode(http:JSONEncode(data)))
	now += 3600
	check("rejoin: still paused, nothing lost", data.PausedBoosts[TRAIN] == 1499 and trainX(player, data) == calm[1])
	check("goes on once, from now", press(TRAIN, true) and not press(TRAIN, true) and data[TRAIN] == now + 1499 and data.PausedBoosts[TRAIN] == nil and trainX(player, data) == rate)
	attrs.ActiveState = "Flying"
	local air = press(TRAIN, false) or press(LUCK, true)
	attrs.ActiveState = "Landing"
	air = air or press(TRAIN, false) or press(LUCK, true)
	attrs.ActiveState = nil
	check("neither pauses nor goes on in a flight or a fall (2027-01-02: one potion lasted 449 landings)", not air and data[TRAIN] == now + 1499 and data.PausedBoosts[LUCK] == 1499)
	check("the others stay paused", data[LUCK] == 0 and data.PausedBoosts[LUCK] == 1499)
	now += 1499
	check("and ends", trainX(player, data) == calm[1] and not press(TRAIN, false))
	join({ PausedBoosts = { [TRAIN] = -5, [LUCK] = 0 / 0, [MONEY] = "x", [SAVE] = 2.5, Stardust = 1e9 } })
	check("a broken save is repaired", next(data.PausedBoosts) == SAVE and next(data.PausedBoosts, SAVE) == nil and data.PausedBoosts[SAVE] == 2)

	-- quick clicks: pause at the end of a second, go on at the start of the next
	join({})
	ShopConfig.AddBoost(data, TRAIN, 60, now)
	local ran = 0
	while ran < 200 do
		now += 0.99
		ran += 0.99
		if not press(TRAIN, false) then
			break
		end
		now = math.floor(now) + 1
		press(TRAIN, true)
	end
	check("quick clicks win no time", ran <= 61, ran)

	-- Save All 3. What gets away from a landing can be called back when one of the pets was rare for its section, here the third one
	local plain, rare = { "SparkWolf", "StaticHedgehog", "CoilSnail" }, { "SparkWolf", "StaticHedgehog", "StormDragon" }
	local function land(id, pick, pets)
		local three = {}
		for i, species in pets or plain do
			three[i] = { SpeciesId = species, Rarity = Pets.ById[species].Rarity, SizeTier = "Normal", MutMod = "None", Chance = 0.1, OneIn = 10 }
		end
		local offer = Gacha.OfferLanding(player, 3, 1, id, nil, three)
		local before = 0
		for _ in data.OwnedPets do
			before += 1
		end
		if pick then
			pick()
		end
		Gacha.Choose(player, { RunId = id, Slots = { "1" } })
		local after = 0
		for _ in data.OwnedPets do
			after += 1
		end
		return after - before, offer
	end
	join({ [SAVE] = 2 })
	check("save all 3: pauses with its count", press(SAVE, false) and data[SAVE] == 0 and data.PausedBoosts[SAVE] == 2)
	check("save all 3: paused, a landing saves one pet and uses none", land("a", nil, rare) == 1 and data.PausedBoosts[SAVE] == 2)
	GRANTS.SaveAllThree(player, data) -- the two that ran away are called back
	GRANTS.SaveAllThree(player, data)
	check("save all 3: one bought for the next landing waits with them", data[SAVE] == 0 and data.PausedBoosts[SAVE] == 3, data.PausedBoosts[SAVE])
	check("save all 3: goes on", press(SAVE, true) and data[SAVE] == 3)
	check("save all 3: the next landing saves all and uses one", land("b") == 3 and data[SAVE] == 2)
	check("save all 3: paused while he chooses, it is used all the same", land("c", function()
		press(SAVE, false)
	end) == 3 and data.PausedBoosts[SAVE] == 1, data.PausedBoosts[SAVE])
	press(SAVE, true)
	check("save all 3: the last one, paused while he chooses", land("d", function()
		press(SAVE, false)
	end) == 3 and data[SAVE] == 0 and next(data.PausedBoosts) == nil)
	check("save all 3: then a landing saves one again", land("e") == 1)

	-- what a cheater sends
	join({ GodLuck = 1, DailyLuckExpiresUnix = now + 600, DailyLuckAdd = 1, Stardust = 5 })
	local odd = 0
	for _, p in { { Key = "GodLuck", On = false }, { Key = "DailyLuckExpiresUnix", On = false }, { Key = "Stardust", On = false }, { Key = TRAIN }, { Key = TRAIN, On = 1 }, { Key = 7, On = false }, {}, "x", 5 } do
		odd += if pause(player, p) then 1 else 0
	end
	check("only his own boosts, only true or false", odd == 0 and data.GodLuck == 1 and data.DailyLuckExpiresUnix == now + 600 and data.Stardust == 5 and next(data.PausedBoosts) == nil)
	check("the client may ask for it and is told", require(tmp.Shared.Remotes).HubActions.PauseBoost == true and string.find(SSS.Core.ProfileManager.Source, 'local SNAPSHOT_KEYS = {[^}]-"PausedBoosts"') ~= nil)
end)
tmp:Destroy()
if not okAll then
	fails += 1
	table.insert(out, "ERROR " .. tostring(err))
end
return (if fails == 0 then "PAUSE BOOST PASS" else "PAUSE BOOST FAIL " .. fails) .. "\n" .. table.concat(out, "\n")
