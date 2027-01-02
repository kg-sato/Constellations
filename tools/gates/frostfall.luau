-- Frostfall (Edit datamodel, no Play, no saves): python tools/studio.py luau tools/gates/frostfall.luau
-- FrostServer, PetGachaServer, EventServer and ProfileManager run from their Source with a stand-in clock, player and remotes
-- (docs/FROSTFALL.md): what a frosty pet brings, the gift, every purchase, the Olympus Potion's rescue, and Boreas' visits.
local SSS = game:GetService("ServerScriptService")
local RS = game:GetService("ReplicatedStorage")
local tmp = Instance.new("Folder")
tmp.Name = "FrostTestTmp"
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
	local EventsConfig, PetsConfig = require(tmp.Config.EventsConfig), require(tmp.Config.PetsConfig)
	local T, F = require(tmp.ProfileTemplate), EventsConfig.Frost
	for _, id in { "FrostMammoth", "SnowLeopard" } do
		PetsConfig.ById[id] = PetsConfig.ById[id] or table.clone(PetsConfig.ById.AngelCapybara)
	end
	local now = 1767283200 -- a full hour, UTC
	local signal = { Connect = function() end }
	local here = {}
	local players = { PlayerAdded = signal, PlayerRemoving = signal, GetPlayers = function()
		return here
	end }
	local flush, sent = nil, {} -- ProfileManager's next send, and what every player was told of his save
	local entry, down = nil, false -- the DataStore entry of the release day, and a store that does not answer
	local store = { GetAsync = function()
		assert(not down, "down")
		return entry
	end, UpdateAsync = function(_, _, change)
		assert(not down, "down")
		entry = change(entry)
		return entry
	end }
	local stage = { CreatorId = 7 }
	function stage:GetService(name)
		return if name == "ReplicatedStorage" then tmp elseif name == "Players" then players
			elseif name == "DataStoreService" then { GetDataStore = function()
				return store
			end } else game:GetService(name)
	end
	local env = {
		game = stage, script = { Parent = tmp },
		os = { clock = function()
			return now
		end, time = function()
			return now
		end },
		task = setmetatable({ delay = function(after, fn)
			flush = if after == 0 then fn else flush
		end }, { __index = task }),
	}
	local function load(ms, tail)
		local src, n = string.gsub(ms.Source, "\nreturn " .. ms.Name .. "%s*$", "\nreturn " .. tail .. "\n")
		assert(n == 1, ms.Name .. ": last line not found")
		local chunk = assert(loadstring(src, "=" .. ms.Name))
		setfenv(chunk, setmetatable(table.clone(env), { __index = getfenv() }))
		return chunk()
	end
	local function same(a, b)
		if type(a) ~= "table" or type(b) ~= "table" then
			return a == b
		end
		for _, t in { a, b } do
			for k in t do
				if not same(a[k], b[k]) then
					return false
				end
			end
		end
		return true
	end
	local function copy(v)
		local t = if type(v) == "table" then {} else v
		for k, x in if type(v) == "table" then v else {} do
			t[k] = copy(x)
		end
		return t
	end
	local remote = { FireClient = function() end, FireAllClients = function() end }
	local PM, reconcile, sanitize, profiles, usePm = load(SSS.Core.ProfileManager, "ProfileManager, reconcile, sanitize, profiles, function(c, r) ctx, snapshotRemote = c, r end")
	local Gacha, resolve, offers = load(SSS.Systems.PetGachaServer, "PetGachaServer, resolve, offers")
	local shown = nil -- the workspace attribute FrostStart
	env.workspace = { SetAttribute = function(_, _, v)
		shown = v
	end }
	local Frost, released = load(SSS.Systems.FrostServer, "FrostServer, released")
	env.workspace = nil
	local Events, tick, live = load(SSS.Systems.EventServer, "EventServer, tick, function() return if majorLive() then major.Id else nil, majorEnds end")
	local actions, passes = {}, {}
	local mods = { ProfileManager = PM, PetGachaServer = Gacha, FrostServer = Frost, HubServer = { RegisterAction = function(name, fn)
		actions[name] = fn
	end }, MonetizationServer = { OwnsPass = function(_, key)
		return passes[key] == true
	end, PassPerk = function(_, key, field)
		return if passes[key] then require(tmp.Config.ShopConfig).PassPerks[key][field] else nil
	end } }
	local ctx = { Modules = mods, Get = function(name)
		return mods[name]
	end, Remotes = { Get = function()
		return remote
	end } }
	usePm(ctx, { FireClient = function(_, who, snap)
		sent[who] = sent[who] or {}
		for k, v in snap do
			sent[who][k] = copy(v)
		end
	end })
	Gacha.Init(ctx)
	Frost.Init(ctx)

	local player, data, attrs
	local function join(save)
		reconcile(save, T)
		sanitize(save)
		data, attrs = save, {}
		player = { UserId = 1, Name = "Fake", DisplayName = "Fake", Parent = players, GetAttribute = function(_, k)
			return attrs[k]
		end, SetAttribute = function(_, k, v)
			attrs[k] = v
		end }
		profiles[player] = { Data = data }
	end
	local function buy(id, uid)
		local before = data.Snowflakes
		local ok, info = actions.FrostBuy(player, { Id = id, Uid = uid })
		return ok, before - data.Snowflakes, info
	end
	local HOUR = now

	-- release day starts the event
	local function guest(id, friend)
		return { UserId = id, IsFriendsWithAsync = function(_, other)
			return friend and other == 7
		end }
	end
	here = { guest(7, false), guest(8, true) }
	check("release: the owner and a friend who test it do not start it", released() == false and entry == nil and shown == 0)
	here[3], down, shown = guest(9, false), true, nil
	check("release: no answer from the store, so it asks again later", released() == false and entry == nil and shown == nil)
	down = false
	check("release: the first other player starts it, to the second", released() == true and entry == HOUR and shown == HOUR)
	now, here, shown = HOUR + 5000, { guest(10, false) }, nil
	check("release: a later server with another player shows the same start", released() == true and entry == HOUR and shown == HOUR)
	here, shown = {}, nil
	check("release: an empty new server too", released() == true and shown == HOUR)
	workspace:SetAttribute("FrostStart", HOUR)
	local before, first = EventsConfig.FrostState(HOUR - 1), EventsConfig.FrostState(HOUR)
	workspace:SetAttribute("FrostStart", nil)
	check("release: its days from that second", not before.Live and first.Live and first.SeasonEnds == HOUR + EventsConfig.Frost.Days * 86400)
	now = HOUR
	do -- the live game (in Studio it always runs): what the workspace says -> whether it runs
		local world = {}
		local chunk = assert(loadstring(tmp.Config.EventsConfig.Source, "=EventsConfig"))
		setfenv(chunk, setmetatable({ script = tmp.Config.EventsConfig, workspace = { GetAttribute = function(_, k) return world[k] end },
			game = { GetService = function(_, n) return if n == "RunService" then { IsStudio = function() return false end } else game:GetService(n) end } }, { __index = getfenv() }))
		local Live = chunk()
		local function runs(start, off)
			world.FrostStart, world.FrostOff = start, off
			return Live.FrostState(HOUR).Live
		end
		check("live: before the release it runs, and in its three weeks", runs(0) and runs(HOUR) and runs(HOUR - 20 * 86400))
		check("live: off after them, and while the store has not answered", not runs(HOUR - 22 * 86400) and not runs(nil))
		check("live: off when the owner has switched it off", not runs(HOUR, true) and not runs(0, true))
	end

	join({})
	check("save: a new one has nothing of the event", data.Snowflakes == 0 and data.GodLuck == 0 and next(data.FrostBought) == nil)

	-- trading frosty pets in
	local function pet(id, mod, size, more)
		local p = { SpeciesId = id, Rarity = PetsConfig.ById[id].Rarity, SizeTier = size or "Normal", SizeMult = 1, MutMod = mod or "None" }
		for k, v in more or {} do
			p[k] = v
		end
		return p
	end
	local function trade(...)
		local flakes, money = data.Snowflakes, data.Stardust
		local ok, info = actions.FrostTrade(player, { Uids = { ... } })
		return ok, data.Snowflakes - flakes, data.Stardust - money, info
	end
	local chase = nil -- the rarest of section 1
	for _, def in PetsConfig.List do
		chase = if def.Section == 1 and (not chase or PetsConfig.Rarities[def.Rarity].Tier > PetsConfig.Rarities[chase.Rarity].Tier) then def else chase
	end
	local function bag()
		join({ PlotSlots = { { PetUid = "inpen", PendingStardust = 0 } }, Airship = { Crew = { "aboard" } }, OwnedPets = {
			a = pet("SkyChick", "Flurry"), b = pet("SkyChick", "Blizzard", "Big"), c = pet(chase.Id, "Borealis", "Colossal"), plain = pet("SkyChick"), golden = pet("SkyChick", "Golden"),
			heart = pet("SkyChick", "Flurry", nil, { Locked = true }), number = pet("SkyChick", "Flurry", nil, { Serial = 7 }), inpen = pet("SkyChick", "Flurry"), aboard = pet("SkyChick", "Flurry"), sold = pet("AngelCapybara", "Borealis") } })
	end
	bag()
	local okT, flakesT, moneyT, infoT = trade("a")
	check("trade: the commonest Flurry, 10 Snowflakes and a minute of its money", okT and flakesT == 10 and moneyT == 300 and infoT.Snowflakes == 10 and infoT.Stardust == 300 and data.OwnedPets.a == nil and attrs.PetCount == 9, flakesT .. " " .. moneyT)
	okT, flakesT, moneyT = trade("b", "c")
	check("trade: Blizzard and Big 39, the rarest Borealis and Colossal 3,000, both at once", okT and flakesT == 3039 and moneyT == 60 * (1.5 * 10 + PetsConfig.Rarities[chase.Rarity].IncomeMult * 15 * 25) and not data.OwnedPets.b and not data.OwnedPets.c, flakesT .. " " .. moneyT)
	flush()
	check("trade: the player hears of it", sent[player].Snowflakes == 3049 and sent[player].Stardust == data.Stardust and same(sent[player].OwnedPets, data.OwnedPets))
	bag()
	local clean, many = true, {}
	for i = 1, 33 do
		many[i] = "x" .. i
		data.OwnedPets[many[i]] = pet("SkyChick", "Flurry")
	end
	for what, list in { ["one without an effect"] = { "plain" }, ["a golden one"] = { "golden" }, ["a favourite"] = { "heart" }, ["a numbered one"] = { "number" }, ["one in the pen"] = { "inpen" }, ["one on the airship"] = { "aboard" },
		["one that is only sold"] = { "sold" }, ["one that is not his"] = { "nobody" }, ["one twice"] = { "a", "a" }, ["a good one and a bad one"] = { "a", "b", "plain" }, ["none"] = {}, ["33 at once"] = many, ["a number"] = { 5 } } do
		local was = copy(data)
		okT = trade(table.unpack(list))
		local right = okT == false and same(was, data)
		clean = clean and right
		if not right then
			check("trade: refuses " .. what, false)
		end
	end
	for _, bad in { false, {}, { Uids = "a" }, { Uids = { a = "b" } } } do
		clean = clean and actions.FrostTrade(player, if bad then bad else nil) == false
	end
	check("trade: refuses what may not go, and then takes none of the list", clean)
	table.remove(many)
	okT, flakesT = trade(table.unpack(many))
	check("trade: 32 at once", okT and flakesT == 320, flakesT)
	bag()
	data.OwnedPets.inpen = pet("AuroraWyrm")
	passes.DoubleStardust = true
	okT, flakesT, moneyT = trade("a", "b")
	check("trade: the Aurora Wyrm in the pen brings 50 percent more Snowflakes, 2x Money twice the money", okT and flakesT == 15 + 59 and moneyT == 2 * 60 * (5 + 15), flakesT .. " " .. moneyT)
	table.clear(passes)
	bag()
	workspace:SetAttribute("FrostStart", now - (F.Days + 6) * 86400)
	check("trade: not when the event is over", trade("a") == false and data.OwnedPets.a ~= nil)
	workspace:SetAttribute("FrostStart", nil)
	local cold, worth = 0, 0 -- a pet saved while he is here; what a frosty one of section 8 brings on average
	local roll, FrostTrade, LuckMath = Random.new(5), require(tmp.Shared.FrostTrade), require(tmp.Shared.LuckMath)
	for _ = 1, 20000 do
		cold += if F.Trade.Look[LuckMath.RollMutation(roll, "Frost", 8)] then 1 else 0
		worth += FrostTrade.Worth({ SpeciesId = LuckMath.Roll(LuckMath.GetZoneTable(8, 100), roll).speciesId, SizeTier = LuckMath.RollSize(roll), MutMod = LuckMath.EventMod(roll, "Frost"), Zone = 8 }, 1.5, 1) / 20000
	end
	check("a pet saved while he is here is frosty 60 times in 100, under another event 30", math.abs(cold / 20000 - 0.6) < 0.015 and math.abs(LuckMath.MutationChance("Storm", "Storm") - 0.3) < 1e-9, cold / 200)
	local price = {}
	for _, r in F.Rewards do
		price[r.Id] = r.Price
	end
	check("no circle: a Frozen Pet brings less than it costs, and so does any pet he freezes", worth < 0.5 * price.Frozen and worth / 1 < price.Freeze and 22 * 5 * F.Trade.Chase * 1.5 < price.Freeze, string.format("%.0f of %d", worth, price.Frozen))

	-- the free gift
	join({})
	now = HOUR + 600
	check("gift: only while he is here", (actions.FrostGift(player)) == false and data.Snowflakes == 0)
	now = HOUR
	local ok1, info1 = actions.FrostGift(player)
	check("gift: once a visit", ok1 == true and info1.Snowflakes == 25 and (actions.FrostGift(player)) == false and data.Snowflakes == 25)
	now = HOUR + 1800
	check("gift: again on the next one", (actions.FrostGift(player)) == true and data.Snowflakes == 50)

	-- the season's film
	local function had(at)
		return EventsConfig.FrostHad({ Once = "Season" }, data.FrostSeen, EventsConfig.FrostState(at))
	end
	check("film: not seen yet", not had(now))
	check("film: seen once a season, again in the next", (actions.FrostSeen(player)) == true and had(now) and had(now + 1800) and not had(now + 86400))

	-- purchases
	for _, bad in { false, {}, { Id = 5 }, { Id = "Nothing" }, { Id = "olympus" } } do
		local ok = actions.FrostBuy(player, if bad then bad else nil)
		check("buy: refuses a bad request", ok == false and data.Snowflakes == 50)
	end
	check("buy: not without the price", (buy("Olympus")) == false and data.GodLuck == 0 and data.Snowflakes == 50)
	join({ Snowflakes = 20000 })
	local ok, paid = buy("Olympus")
	check("olympus: 1,500, and everybody can see it", ok and paid == 1500 and data.GodLuck == 1 and attrs.GodLuck == 1)
	ok, paid = buy("Olympus")
	check("olympus: a second one waits behind the first", ok and paid == 1500 and data.GodLuck == 2 and attrs.GodLuck == 2)
	ok, paid = buy("Luck")
	check("2x luck: 150 for ten minutes", ok and paid == 150 and data.PotionLuckExpiresUnix == now + 600 and attrs.EffectiveLuck == 2, attrs.EffectiveLuck)
	ok, paid = buy("Luck")
	check("2x luck: once a visit", not ok and paid == 0)
	now += 1800
	ok = buy("Luck")
	check("2x luck: again on the next one", ok == true)
	data.BagCapacity, data.OwnedPets = 1, { p0 = { SpeciesId = "SkyChick", Rarity = "Common", SizeTier = "Normal", MutMod = "None" } }
	ok, paid = buy("Mammoth")
	local info
	local mammoth = nil
	for _, pet in data.OwnedPets do
		mammoth = if pet.SpeciesId == "FrostMammoth" then pet else mammoth
	end
	check("mammoth: 7,500, saved even into a full bag", ok and paid == 7500 and mammoth ~= nil)
	now += 5 * 1800
	ok, paid = buy("Mammoth")
	check("mammoth: once a season", not ok and paid == 0)
	local mods3 = { Flurry = 0, Blizzard = 0, Borealis = 0 }
	data.Snowflakes = 1e6
	for _ = 1, 300 do
		ok, paid, info = buy("Frozen")
		if ok and paid == 500 and info.Pet and data.OwnedPets[info.Pet.Uid] and mods3[info.Pet.MutMod] then
			mods3[info.Pet.MutMod] += 1
		end
	end
	check("frozen pet: 500, always with one of the three, always saved", mods3.Flurry + mods3.Blizzard + mods3.Borealis == 300 and mods3.Flurry > mods3.Blizzard and mods3.Blizzard > mods3.Borealis,
		mods3.Flurry .. " " .. mods3.Blizzard .. " " .. mods3.Borealis)
	local grant = Gacha.GrantFrozen
	Gacha.GrantFrozen = function()
		return nil
	end
	ok, paid = buy("Frozen")
	Gacha.GrantFrozen = grant
	check("a pet that cannot be made costs nothing", not ok and paid == 0)

	-- everything the Snowflakes buy: not for one too few, and what it changes reaches the player's own copy of his save
	local function chick(mod)
		return { SpeciesId = "SkyChick", Rarity = "Common", SizeTier = "Normal", SizeMult = 1, MutMod = mod or "None" }
	end
	now = HOUR
	for _, r in F.Rewards do
		join({ Snowflakes = r.Price - 1, OwnedPets = { mine = chick() } })
		local old = copy(data)
		ok = buy(r.Id, "mine")
		check(r.Id .. ": refused for one Snowflake too few", ok == false and same(old, data))
		data.Snowflakes = r.Price
		PM.PushSnapshot(player)
		flush()
		ok = buy(r.Id, "mine")
		flush()
		local missed = {}
		for k, v in sent[player] do
			if not same(v, data[k]) then
				table.insert(missed, k)
			end
		end
		check(r.Id .. ": sold for its price, and the player hears of all of it", ok == true and sent[player].Snowflakes == 0 and #missed == 0, table.concat(missed, " "))
	end

	join({ Snowflakes = 20000 })
	ok, paid, info = buy("Leopard")
	check("snow leopard: 3,750", ok and paid == 3750 and data.OwnedPets[info.Pet.Uid].SpeciesId == "SnowLeopard")
	now += 5 * 1800
	ok, paid = buy("Leopard")
	check("snow leopard: once a season", not ok and paid == 0)
	join({ Snowflakes = 5000, BagCapacity = 1, OwnedPets = { mine = chick() } })
	local hatch, bag = {}, {}
	for _ = 1, 3 do -- two are paid for, the third is not
		ok, paid, info = buy("Egg")
		if ok and paid == 2000 and #info.Hatched == 1 then
			table.insert(hatch, info.Hatched[1])
		end
	end
	for _, pet in data.OwnedPets do
		bag[pet.SpeciesId] = (bag[pet.SpeciesId] or 0) + 1
	end
	local kept = #hatch == 2 and not ok and data.Snowflakes == 1000
	for _, id in hatch do
		bag[id] = (bag[id] or 0) - 1
		kept = kept and bag[id] >= 0 and PetsConfig.ById[id].Rarity == "Starborn"
	end
	check("winter egg: 2,000, as often as he can pay, saved even into a full bag", kept, table.concat(hatch, " "))
	join({ Snowflakes = 20000 })
	for id, clock in { Money = "MoneyBoostExpiresUnix", Training = "TrainBoostExpiresUnix" } do
		data[clock] = now + 300
		ok, paid = buy(id)
		check(id .. ": 400 for twenty minutes more", ok and paid == 400 and data[clock] == now + 1500)
		ok, paid = buy(id)
		check(id .. ": once a visit", not ok and paid == 0 and data[clock] == now + 1500)
		now += 1800
		ok, paid = buy(id)
		check(id .. ": again on the next one", ok and paid == 400 and data[clock] == now + 1200)
	end
	ok, paid = buy("SaveAll")
	check("save all: 250 for one landing", ok and paid == 250 and data.SaveAllCredits == 1)
	ok, paid = buy("SaveAll")
	check("save all: once a visit", not ok and paid == 0 and data.SaveAllCredits == 1)
	join({ Snowflakes = 2000 })
	passes.DoubleStardust, passes.MultiPet = true, true
	for _, id in { "Money", "SaveAll" } do
		ok, paid = buy(id)
		check(id .. ": not sold to one whose pass always does it", not ok and paid == 0 and data.MoneyBoostExpiresUnix == 0 and data.SaveAllCredits == 0)
	end
	table.clear(passes)

	-- the snow trail
	local function switch(on)
		return (actions.FrostTrail(player, { On = on }))
	end
	check("snow trail: no switch before it is his", not switch(true) and data.Trails.Snow == nil and attrs.SnowTrail ~= true)
	ok, paid = buy("Trail")
	check("snow trail: 1,000, and everybody can see it", ok and paid == 1000 and attrs.SnowTrail == true)
	check("snow trail: off and on again", switch(false) and attrs.SnowTrail == false and switch(true) and attrs.SnowTrail == true)
	check("snow trail: refuses a bad request", not switch(nil) and not switch("on") and not switch(1) and attrs.SnowTrail == true)
	local save = copy(data)
	workspace:SetAttribute("FrostStart", now - (F.Days + 6) * 86400)
	ok, paid = buy("Luck")
	check("the event is over: nothing is sold, but the trail stays his with its switch", not ok and paid == 0 and switch(false) and data.Trails.Snow == false)
	check("the event is over: its film is not marked as seen", (actions.FrostSeen(player)) == true and data.FrostSeen == save.FrostSeen)
	workspace:SetAttribute("FrostStart", nil)
	join(save)
	now += 86400 -- the stand-in clock of Studio: a new season every day
	check("snow trail: once ever", (buy("Trail")) == false and data.Trails.Snow == true and data.Snowflakes == save.Snowflakes)

	-- Freeze a Pet
	join({ Snowflakes = 1e7, OwnedPets = { mine = chick(), cold = chick("Flurry"), gone = { SpeciesId = "Nobody", Rarity = "Common", SizeTier = "Normal", MutMod = "None" } } })
	local other = { mine2 = chick() }
	profiles[{}] = { Data = { OwnedPets = other } }
	for what, uid in { ["no pet"] = 0, ["a stranger's pet"] = "mine2", ["a pet that has an effect"] = "cold", ["a pet the game does not know"] = "gone", ["a table"] = { "mine" } } do
		local old = copy(data)
		ok = buy("Freeze", if uid == 0 then nil else uid)
		check("freeze: refuses " .. what, ok == false and same(old, data) and other.mine2.MutMod == "None")
	end
	ok, paid, info = buy("Freeze", "mine")
	local became = data.OwnedPets.mine.MutMod
	check("freeze: 1,250, and his pet has one of the three", ok and paid == 1250 and mods3[became] ~= nil and info.Pet.Uid == "mine" and info.Pet.MutMod == became, became)
	ok, paid = buy("Freeze", "mine")
	check("freeze: a pet only once", not ok and paid == 0 and data.OwnedPets.mine.MutMod == became)
	mods3 = { Flurry = 0, Blizzard = 0, Borealis = 0 }
	for _ = 1, 1000 do
		data.OwnedPets.mine.MutMod = "None"
		buy("Freeze", "mine")
		mods3[data.OwnedPets.mine.MutMod] += 1
	end
	check("freeze: the three come as often as the config says", math.abs(mods3.Flurry - 700) < 90 and math.abs(mods3.Blizzard - 250) < 80 and math.abs(mods3.Borealis - 50) < 40,
		mods3.Flurry .. " " .. mods3.Blizzard .. " " .. mods3.Borealis)

	-- the potion's rescue
	local top, gods, kept, spent = 0, 0, 0, 0
	for i = 1, 200 do
		join({ Snowflakes = 1500, BestZone = 12, PityCounter = 0 })
		buy("Olympus")
		local zone, chaseTier, shown1 = 1 + i % 12, 0, 1
		for _, r in LuckMath.GetZoneTable(zone, 1) do
			local d = PetsConfig.Rarities[r.rarity]
			if d.Tier > chaseTier then
				chaseTier, shown1 = d.Tier, d.Shown[1]
			end
		end
		local usual = math.max(shown1 / 800 / PetsConfig.SectionLuck[zone], 1) -- the luck of an average flight there
		local info2 = Gacha.OfferLanding(player, zone, usual, "run" .. i)
		local god = nil
		for k, c in offers[player].Candidates do
			if c.God then
				gods += 1
				god = c
				check("the offer tells which one it made", info2.Slots[k].God == true)
			end
		end
		if god then
			top += if PetsConfig.Rarities[god.Rarity].Tier >= chaseTier - 1 then 1 else 0
		end
		kept += data.GodLuck -- it lasts until the pets are saved
		resolve(player, offers[player], { 1 }, "Pick")
		spent += if data.GodLuck == 0 and attrs.GodLuck == 0 then 1 else 0
	end
	for i = #out, 1, -1 do -- 200 times the same line
		if string.find(out[i], "the offer tells which one it made", 1, true) and string.find(out[i], "PASS", 1, true) then
			table.remove(out, i)
		end
	end
	check("potion: exactly one of the three, nearly always of the section's two rarest rarities, used up when a pet is saved", gods == 200 and top >= 180 and kept == 200 and spent == 200, string.format("%d gods, %d of the two rarest", gods, top))
	join({ Snowflakes = 1500 })
	buy("Olympus")
	Gacha.OfferLanding(player, 1, 1, "first", PetsConfig.StarterPet)
	resolve(player, offers[player], { 1 }, "Pick")
	check("potion: the tutorial's staged rescue does not use it up", data.GodLuck == 1)
	data.GodLuck = 2 -- one for Snowflakes, one for Robux
	Gacha.OfferLanding(player, 1, 1, "second")
	resolve(player, offers[player], { 1 }, "Pick")
	local one = data.GodLuck
	Gacha.OfferLanding(player, 1, 1, "third")
	resolve(player, offers[player], { 1 }, "Pick")
	check("potion: two of them, one a rescue", one == 1 and data.GodLuck == 0 and attrs.GodLuck == 0)

	-- Boreas' visits: twelve hours, second by second
	now = HOUR + 700
	Events.Init(ctx)
	local wrong, late, visits, others, last = 0, 0, 0, 0, nil
	for _ = 1, 12 * 3600 do
		now += 1
		tick()
		local id = live()
		local state = EventsConfig.FrostState(now)
		wrong += if (id == "Frost") ~= state.Active then 1 else 0
		if id ~= last then
			visits += if id == "Frost" then 1 else 0
			others += if id and id ~= "Frost" then 1 else 0
			late += if id and id ~= "Frost" and state.NextAt - now < EventsConfig.MajorDurationSeconds then 1 else 0
		end
		last = id
	end
	check("visits: every half hour to the second, twelve hours long", wrong == 0 and visits == 24, wrong .. " seconds wrong, " .. visits .. " visits")
	check("visits: the other sky events still come, never cut short by him", others >= 12 and late == 0, others .. " others")
	now = (math.floor(now / 1800) + 1) * 1800 - 100
	tick()
	Events.StartMajor("Storm", 300)
	now += 100
	tick()
	local during = live()
	Events.StartMajor("Eclipse", 300) -- bought while he is here
	now += 299
	tick()
	local still = live()
	now += 1
	tick()
	local after, ends = live()
	check("visits: an event he interrupts, or one bought meanwhile, follows him", during == "Frost" and still == "Frost" and after == "Eclipse" and ends == now + 300, tostring(after) .. " " .. tostring(ends - now))
end)
if not okAll then
	fails += 1
	table.insert(out, "FAIL exception " .. tostring(err))
end
tmp:Destroy()
return string.format("FROSTFALL %s (%d fails)\n%s", if fails == 0 then "PASS" else "FAIL", fails, table.concat(out, "\n"))
