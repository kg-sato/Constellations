-- Frostfall (Edit datamodel, no Play, no saves): python tools/studio.py luau tools/gates/frostfall.luau
-- FrostServer, PetGachaServer, EventServer and ProfileManager run from their Source with a stand-in clock, player and remotes
-- (docs/FROSTFALL.md): what a flight pays, the gift, every purchase, the Olympus Potion's rescue, and Boreas' visits.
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
	PetsConfig.ById.FrostMammoth = PetsConfig.ById.FrostMammoth or table.clone(PetsConfig.ById.AngelCapybara)
	local now = 1767283200 -- a full hour, UTC
	local signal = { Connect = function() end }
	local here = {}
	local players = { PlayerAdded = signal, PlayerRemoving = signal, GetPlayers = function()
		return here
	end }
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
	local Gacha, resolve, offers = load(SSS.Systems.PetGachaServer, "PetGachaServer, resolve, offers")
	local shown = nil -- the workspace attribute FrostStart
	env.workspace = { SetAttribute = function(_, _, v)
		shown = v
	end }
	local Frost, released = load(SSS.Systems.FrostServer, "FrostServer, released")
	env.workspace = nil
	local Events, tick, live = load(SSS.Systems.EventServer, "EventServer, tick, function() return if majorLive() then major.Id else nil, majorEnds end")
	local actions = {}
	local mods = { ProfileManager = PM, PetGachaServer = Gacha, FrostServer = Frost, HubServer = { RegisterAction = function(name, fn)
		actions[name] = fn
	end } }
	local ctx = { Modules = mods, Get = function(name)
		return mods[name]
	end, Remotes = { Get = function()
		return remote
	end } }
	usePm(ctx, remote)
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
	local function buy(id)
		local before = data.Snowflakes
		local ok, info = actions.FrostBuy(player, { Id = id })
		return ok, before - data.Snowflakes, info
	end
	local HOUR = now

	-- release day starts the two weeks
	local function guest(id, friend)
		return { UserId = id, IsFriendsWithAsync = function(_, other)
			return friend and other == 7
		end }
	end
	here = { guest(7, false), guest(8, true) }
	check("release: the owner and a friend who test it do not start it", released() == false and entry == nil and shown == nil)
	here[3], down = guest(9, false), true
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
	check("release: fourteen days from that second", not before.Live and first.Live and first.SeasonEnds == HOUR + 14 * 86400)
	now = HOUR

	-- what a flight pays
	join({})
	check("save: a new one has nothing of the event", data.Snowflakes == 0 and data.GodLuck == 0 and next(data.FrostBought) == nil)
	check("flight: 10, 1 more a ring or coin, 20 at most", Frost.Land(player, true, 0) == 10 and Frost.Land(player, true, 4) == 14 and Frost.Land(player, true, 99) == 20 and data.Snowflakes == 44)
	local n = 0
	for _ = 1, 20 do
		n += Frost.Land(player, true, 10)
	end
	check("flight: a visit pays 150 at most", n == 106 and data.Snowflakes == 150)
	now = HOUR + 420
	check("flight: nothing once he has left, but one that began while he was here counts", Frost.Land(player, false, 5) == 0)
	now = HOUR + 1800
	check("flight: the next visit pays again, also one that only lands in it", Frost.Land(player, false, 5) == 15)
	now = HOUR + 1800 + 330
	check("flight: began during the visit, landed after it", Frost.Land(player, true, 0) == 10)

	-- the free gift
	join({})
	now = HOUR + 600
	check("gift: only while he is here", (actions.FrostGift(player)) == false and data.Snowflakes == 0)
	now = HOUR
	local ok1, info1 = actions.FrostGift(player)
	check("gift: once a visit", ok1 == true and info1.Snowflakes == 25 and (actions.FrostGift(player)) == false and data.Snowflakes == 25)
	now = HOUR + 1800
	check("gift: again on the next one", (actions.FrostGift(player)) == true and data.Snowflakes == 50)

	-- purchases
	for _, bad in { false, {}, { Id = 5 }, { Id = "Nothing" }, { Id = "olympus" } } do
		local ok = actions.FrostBuy(player, if bad then bad else nil)
		check("buy: refuses a bad request", ok == false and data.Snowflakes == 50)
	end
	check("buy: not without the price", (buy("Olympus")) == false and data.GodLuck == 0 and data.Snowflakes == 50)
	join({ Snowflakes = 10000 })
	local ok, paid = buy("Olympus")
	check("olympus: 300, and everybody can see it", ok and paid == 300 and data.GodLuck == 1 and attrs.GodLuck == 1)
	ok, paid = buy("Olympus")
	check("olympus: not a second one while it works", not ok and paid == 0 and data.GodLuck == 1)
	ok, paid = buy("Luck")
	check("2x luck: 40 for ten minutes", ok and paid == 40 and data.PotionLuckExpiresUnix == now + 600 and attrs.EffectiveLuck == 2, attrs.EffectiveLuck)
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
	check("mammoth: 1,500, saved even into a full bag", ok and paid == 1500 and mammoth ~= nil)
	now += 5 * 1800
	ok, paid = buy("Mammoth")
	check("mammoth: once a season", not ok and paid == 0)
	local mods3 = { Flurry = 0, Blizzard = 0, Borealis = 0 }
	data.Snowflakes = 1e6
	for _ = 1, 300 do
		ok, paid, info = buy("Frozen")
		if ok and paid == 100 and info.Pet and data.OwnedPets[info.Pet.Uid] and mods3[info.Pet.MutMod] then
			mods3[info.Pet.MutMod] += 1
		end
	end
	check("frozen pet: 100, always with one of the three, always saved", mods3.Flurry + mods3.Blizzard + mods3.Borealis == 300 and mods3.Flurry > mods3.Blizzard and mods3.Blizzard > mods3.Borealis,
		mods3.Flurry .. " " .. mods3.Blizzard .. " " .. mods3.Borealis)
	local grant = Gacha.GrantFrozen
	Gacha.GrantFrozen = function()
		return nil
	end
	ok, paid = buy("Frozen")
	Gacha.GrantFrozen = grant
	check("a pet that cannot be made costs nothing", not ok and paid == 0)

	-- the potion's rescue
	local low, gods, kept, spent = 99, 0, 0, 0
	for i = 1, 200 do
		join({ Snowflakes = 300, BestZone = 12, PityCounter = 0 })
		buy("Olympus")
		local info2 = Gacha.OfferLanding(player, 1 + i % 12, 0, "run" .. i)
		local god = nil
		for k, c in offers[player].Candidates do
			if c.God then
				gods += 1
				god = c
				check("the offer tells which one it made", info2.Slots[k].God == true)
			end
		end
		if god then
			low = math.min(low, PetsConfig.Rarities[god.Rarity].Tier)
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
	check("potion: exactly one of the three, Mythic or better, used up when a pet is saved", gods == 200 and low >= 6 and kept == 200 and spent == 200, string.format("%d gods, worst tier %d", gods, low))
	join({ Snowflakes = 300 })
	buy("Olympus")
	Gacha.OfferLanding(player, 1, 0, "first", PetsConfig.StarterPet)
	resolve(player, offers[player], { 1 }, "Pick")
	check("potion: the tutorial's staged rescue does not use it up", data.GodLuck == 1)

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
