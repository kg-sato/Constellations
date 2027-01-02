-- The boards in the hub (Shared/BoardRules, Systems/LeaderboardServer) without Play: python tools/studio.py luau tools/gates/leaderboard.luau
-- The real Sources with a stand-in clock, players and Roblox stores that count every call and can be switched off: the packed numbers, old saves, bought
-- money, the maker's changed save, a store that fails, his place and his own moment, the calls of ten minutes with 8 players; and the chat's tag.
local SSS, RS = game:GetService("ServerScriptService"), game:GetService("ReplicatedStorage")
local Http = game:GetService("HttpService")
local out, fails = {}, 0
local function check(name, ok, detail)
	table.insert(out, (if ok then "PASS " else "FAIL ") .. name .. (if detail ~= nil then " | " .. tostring(detail) else ""))
	fails += if ok then 0 else 1
end
local okAll, err = pcall(function()
	local box = Instance.new("Folder") -- fresh copies: Studio keeps the first version it has required
	RS.Config:Clone().Parent, RS.Shared:Clone().Parent = box, box
	local clock = 1000
	local time = setmetatable({ clock = function() return clock end }, { __index = os })

	-- the rules -----------------------------------------------------------------------------------------------------
	local W = require(box.Shared.BoardRules)
	local Pets, Luck = require(box.Config.PetsConfig), require(box.Shared.LuckMath)
	local last, off = -1, {}
	for _, n in { 0, 0.4, 1, 2, 9, 10, 99, 100, 999, 1000, 1234, 99999, 1e6, 123456789, 99999999999, 1e11, 1.2345e12, 9e15, 1e16, 3.3e21, 1e60 } do
		local v = W.Pack(n)
		if v % 1 ~= 0 or v > 2 ^ 53 or v < last or (v == last and n >= 1) or math.abs(W.Unpack(v) - math.floor(n)) > n * 1e-10 then table.insert(off, n) end
		last = v
	end
	check("money and power as a whole number a store can hold: nothing lost under 100 billion, the greater is the greater, far past 9e15", #off == 0 and W.Unpack(W.Pack(99999999999)) == 99999999999 and W.Pack(0 / 0) == 0 and W.Pack(-5) == 0 and W.Pack(math.huge) == W.Pack(1e60), table.concat(off, " "))
	local hashes, twice, rows = {}, {}, {}
	for id, def in Pets.ById do
		if hashes[W.Hash(id)] then table.insert(twice, id) end
		hashes[W.Hash(id)] = true
		for size in Pets.Sizes do for mut in Pets.Mutations do
			local one = Luck.ShownOneIn(1, { SpeciesId = id, Rarity = def.Rarity, SizeTier = size, MutMod = mut })
			table.insert(rows, { One = one, Id = id, V = W.PackPet(one, id) })
		end end
	end
	table.sort(rows, function(a, b) return a.One < b.One end)
	local wrong, most = 0, 0
	for i, e in rows do
		local one, id = W.UnpackPet(e.V)
		most = math.max(most, e.V)
		if id ~= e.Id or math.abs(one / e.One - 1) > 1e-4 or e.V % 1 ~= 0 or Http:JSONDecode(Http:JSONEncode({ e.V }))[1] ~= e.V or (i > 1 and e.One > rows[i - 1].One * 1.0001 and e.V <= rows[i - 1].V) then
			wrong += 1
		end
	end
	check("a pet as one number: every pet, size and look comes back, the rarer is the greater", #twice == 0 and wrong == 0 and most < 2 ^ 53, `{#rows} pets, {wrong} wrong, greatest {most}`)

	-- the server ----------------------------------------------------------------------------------------------------
	local stores, calls, down = {}, { Top = 0, Raise = 0, Forget = 0, Names = 0 }, false
	local function call(kind) calls[kind] += 1 if down then error("502: API Services rejected request") end end
	local dss = { GetRequestBudgetForRequestType = function() return 50 end, GetOrderedDataStore = function(_, name)
		stores[name] = stores[name] or {}
		local s = stores[name]
		return {
			GetSortedAsync = function(_, up, page)
				call("Top")
				local list = {}
				for k, v in s do table.insert(list, { key = k, value = v }) end
				table.sort(list, function(a, b) return a.value > b.value end)
				for i = #list, page + 1, -1 do list[i] = nil end
				return { GetCurrentPage = function() return if up then {} else list end }
			end,
			UpdateAsync = function(_, k, fn)
				call("Raise")
				local v = fn(s[k])
				if v ~= nil then
					assert(type(v) == "number" and v % 1 == 0 and v <= 2 ^ 53, "not a whole number")
					s[k] = v
				end
			end,
			RemoveAsync = function(_, k) call("Forget") s[k] = nil end,
		}
	end }
	local people, got, closing = {}, {}, nil
	local function person(id, name)
		local a = { ActiveState = "Hub" }
		local p = { UserId = id, DisplayName = name, Attrs = a, GetAttribute = function(_, k) return a[k] end, SetAttribute = function(_, k, v) a[k] = v end }
		p.Data = { StardustLifetime = 0, WingPowerLifetime = 0, RarestRoll = 0, BoardTold = {} }
		table.insert(people, p)
		return p
	end
	local home = {}
	local stage = { CreatorId = 77, BindToClose = function(_, fn) closing = fn end, GetService = function(_, name)
		if name == "DataStoreService" then return dss
		elseif name == "Players" then return { GetPlayers = function() return people end }
		elseif name == "RunService" then return { IsStudio = function() return false end }
		elseif name == "UserService" then return { GetUserInfosByUserIdsAsync = function(_, ids) call("Names") local l = {} for _, i in ids do table.insert(l, { Id = i, DisplayName = "Name" .. i }) end return l end }
		elseif name == "ReplicatedStorage" then return box end
		return game:GetService(name)
	end }
	local events = { Loaded = {}, Releasing = {} }
	local function signal(k) return { Connect = function(_, fn) table.insert(events[k], fn) end } end
	local function fire(k, p) for _, fn in events[k] do fn(p, p.Data) end end
	local pm = { GetData = function(p) return p.Data end, Loaded = signal("Loaded"), Releasing = signal("Releasing") }
	local notify = { FireClient = function(_, p, kind, data) table.insert(got, { To = p, Kind = kind, Data = data, At = clock }) end, FireAllClients = function(_, kind, data) table.insert(got, { Kind = kind, Data = data, At = clock }) end }
	local src = assert(loadstring(SSS.Systems.LeaderboardServer.Source, "=LeaderboardServer"))
	setfenv(src, setmetatable({ game = stage, os = time }, { __index = getfenv() }))
	local L = src()
	L.Init({ Get = function() return pm end, Remotes = { Get = function() return notify end } })
	local board = box:FindFirstChild("Boards")
	local function pass(seconds) for _ = 1, seconds / 10 do clock += 10 L.Tick() end end
	local function earn(d, n) d.StardustLifetime += n end
	local function train(d, n) d.WingPowerLifetime += n end
	local function roll(d, id, one) d.RarestRoll = math.max(d.RarestRoll, W.PackPet(one, id)) end
	local function list(key) return Http:JSONDecode(board:GetAttribute(key)) end
	local function own(p) -- "his cash,his place,is there a pet,its place,his power,its place"
		local n = string.split(p.Attrs.BoardOwn, ",")
		return string.format("%.0f,%s,%d,%s,%.0f,%s", W.Unpack(tonumber(n[1])), n[2], math.min(tonumber(n[3]), 1), n[4], W.Unpack(tonumber(n[5])), n[6])
	end
	local cash, power = "Board_Cash", "Board_Power"
	stores[cash] = {}
	for i = 1, 140 do stores[cash]["player_" .. 1000 + i] = W.Pack(200000 - 1000 * i) end -- 199,000 down to 60,000
	local me = person(5, "Me")
	fire("Loaded", me)
	pass(10)
	check("the best with their names, the best first", #list("Cash") == W.Shown and W.Unpack(list("Cash")[1].V) == 199000 and list("Cash")[1].Name == "Name1001" and W.Unpack(list("Cash")[W.Shown].V) == 200000 - 1000 * W.Shown and #list("Power") == 0)
	check("nothing yet: no place", own(me) == "0,0,0,0,0,0", own(me))
	earn(me.Data, 0.25) earn(me.Data, 0.75) earn(me.Data, 99999)
	pass(10)
	check("not good enough for the best hundred: no place", own(me) == "100000,0,0,0,0,0", own(me))
	earn(me.Data, 77500) -- 177,500: behind 22
	pass(10)
	check("his place, before the store has it", own(me) == "177500,23,0,0,0,0", own(me))
	roll(me.Data, "SkyChick", 5) roll(me.Data, "StormDragon", 2e6) roll(me.Data, "SkyChick", 7) train(me.Data, 3)
	pass(10)
	local e = list("Rarest")[1]
	local one, pet = W.UnpackPet(e.V)
	check("his power, and the rarest of his pets", W.Unpack(list("Power")[1].V) == 3 and e.Id == 5 and math.abs(one - 2e6) < 200 and pet == "StormDragon", `{one} {pet}`)
	check("first of two boards: one notice only, and one banner", #got == 2 and got[1].To == me and got[1].Data.Text == "You are #1 in Rarest Pet!" and got[2].Kind == "TopSpot" and got[2].Data.Board == "Rarest Pet" and got[2].To == nil, Http:JSONEncode(got[1].Data))
	pass(280)
	check("the next one not within five minutes", #got == 2)
	pass(40)
	check("then the other board, and never again", #got == 4 and got[3].Data.Text == "You are #1 in Total Power!" and got[3].At - got[1].At >= 300)
	pass(900)
	check("and never again", #got == 4)
	earn(me.Data, 3e22)
	pass(130)
	check("far more money than a store can count is still whole and right there", math.abs(W.Unpack(stores[cash].player_5) / 3e22 - 1) < 1e-9 and list("Cash")[1].V == stores[cash].player_5 and list("Cash")[1].Name == "Me" and own(me):match("^%d+,1,") ~= nil, own(me))
	check("first place after that: told once more", #got == 6 and got[5].Data.Text == "You are #1 in Total Cash!")

	-- a store that fails
	down = true
	local before = board:GetAttribute("Cash")
	local late = person(6, "Late")
	fire("Loaded", late)
	train(late.Data, 1)
	local c0 = table.clone(calls)
	pass(300)
	check("the store is down: the last list stays, tried again every half minute", board:GetAttribute("Cash") == before and calls.Top - c0.Top <= 3 * 11 and calls.Top > c0.Top, calls.Top - c0.Top)
	check("and who plays here still sees his place", own(late):match(",1,2$") ~= nil, own(late))
	down = false
	pass(60)
	check("it is back: what could not be written is written", W.Unpack(stores[power].player_6) == 1)

	-- the maker's panel
	local maker = person(77, "Maker")
	fire("Loaded", maker)
	train(maker.Data, 2)
	pass(130)
	check("a save of his that the panel has not touched counts like everybody's", W.Unpack(stores[power].player_77) == 2 and #list("Power") == 3)
	maker.Data.Admin = true
	L.Forget(maker)
	check("changed with the panel: taken off at once", stores[power].player_77 == nil)
	local g0 = #got
	roll(maker.Data, "StormDragon", 1e12) earn(maker.Data, 1e12) train(maker.Data, 1e12)
	pass(700)
	fire("Releasing", maker)
	check("and it never comes back, nor is he told anything", stores[power].player_77 == nil and stores.Board_Rarest.player_77 == nil and #list("Power") == 2 and own(maker):match(",%d+,%-1$") ~= nil and #got == g0, own(maker))

	-- leaving
	train(late.Data, 1)
	table.remove(people, table.find(people, late))
	fire("Releasing", late)
	check("who leaves is written at once", W.Unpack(stores[power].player_6) == 2)
	check("a server that closes waits for it", type(closing) == "function")
	table.remove(people, table.find(people, maker))
	person(8, "Sam")

	-- ten minutes with 8 players who earn all the time
	for i = 1, 7 do fire("Loaded", person(100 + i, "P" .. i)) end
	pass(120)
	local c1 = table.clone(calls)
	for _ = 1, 60 do
		for i, p in people do earn(p.Data, 100) train(p.Data, 1) roll(p.Data, "SkyChick", 5 + clock) end
		pass(10)
	end
	local raise, top = (calls.Raise - c1.Raise) / 10, (calls.Top - c1.Top) / 10
	check("requests a minute with 8 players: far under 70 writes and 21 lists", raise <= 12.5 and top <= 1.6, `{raise} writes, {top} lists, {calls.Names - c1.Names} for names in all`)

	-- who may call it -----------------------------------------------------------------------------------------------
	local PM = SSS.Core.ProfileManager.Source
	local add = assert(loadstring("local ProfileManager, callOptional, logEconomy, positive = ... " .. PM:match("(function ProfileManager%.AddStardust.-\nend\n)")))
	local P = { GetData = function(p) return p.Data end, PushSnapshot = function() end }
	add(P, nil, function() end, function(x) return x > 0 end)
	local buyer = { Data = { Stardust = 0, StardustLifetime = 0 }, SetAttribute = function() end }
	P.AddStardust(buyer, 500, "IAP", "CashPack") P.AddStardust(buyer, 20, "Gameplay", "FlightLanding") P.AddStardust(buyer, 3, "TimedReward", "Daily1")
	check("bought money does not count, all other does", buyer.Data.StardustLifetime == 23 and buyer.Data.Stardust == 523, buyer.Data.StardustLifetime)
	local callers, remote = {}, {}
	for _, m in SSS:GetDescendants() do
		if m:IsA("LuaSourceContainer") and m.Name ~= "LeaderboardServer" and m.Source:find('"LeaderboardServer"', 1, true) then table.insert(callers, m.Name) end
	end
	table.sort(callers)
	for _, word in { "OnServerEvent", "OnServerInvoke", "RegisterAction", "HubAction" } do
		if SSS.Systems.LeaderboardServer.Source:find(word, 1, true) then table.insert(remote, word) end
	end
	for action in require(box.Shared.Remotes).HubActions do
		if action:lower():find("board") then table.insert(remote, action) end
	end
	check("no remote leads to the numbers", #remote == 0 and table.concat(callers, " ") == "AdminServer ServerBootstrap", table.concat(callers, " "))
	local t = SSS.Core.ProfileTemplate:Clone()
	local T = require(t)
	check("a new save has the fields", T.StardustLifetime == 0 and T.RarestRoll == 0 and next(T.BoardTold) == nil and T.Admin == false and T.Week == nil and T.PityCounter == nil)
	local pmChunk = assert(loadstring((PM:gsub("\nreturn ProfileManager%s*$", "\nreturn repair\n")), "=ProfileManager"))
	local core = SSS.Core:Clone() -- with the fresh copies of Shared and Config
	setfenv(pmChunk, setmetatable({ script = core.ProfileManager, game = { GetService = function(_, n) return if n == "ReplicatedStorage" then box else game:GetService(n) end } }, { __index = getfenv() }))
	local repair = pmChunk()
	local Wings, Shop, Ship = require(box.Config.WingsConfig), require(box.Config.ShopConfig), require(box.Config.AirshipConfig)
	local function num(d, key) return W.Unpack(W.Value(d, key)) end
	local saved = { OwnedPets = {}, PlotSlots = {}, Stardust = 123, WingPower = 40, WingPowerLifetime = 900, TotalFlights = 40, WingTier = 3, Levels = { V2 = 2, Income = 2, Luck = 1 },
		PityCounter = 77, Airship = { Speed = 2, Cargo = 1, Cabin = 1 }, IndexBest = { SkyChick = { OneIn = 9, SizeTier = "Normal", MutMod = "None" }, StormDragon = { OneIn = 5, SizeTier = "Huge", MutMod = "None" }, Gone = { OneIn = 9e9 } } }
	local older = repair(saved, false)
	local spent = Wings.List[2].Cost + Wings.List[3].Cost + Shop.LadderByKey.Income.Costs[1] + Shop.LadderByKey.Income.Costs[2] + Shop.LadderByKey.Luck.Costs[1] + Ship.Upgrades.Speed.Cost[2]
	local one, which = W.UnpackPet(older.RarestRoll)
	check("a save from before the boards: cash = what he has and has spent, power = its own counter, the rarest pet out of the index", older.StardustLifetime == 123 + spent and num(older, "Power") == 900
		and which == "StormDragon" and math.abs(one / Luck.ShownOneIn(nil, { SpeciesId = "StormDragon", SizeTier = "Huge", MutMod = "None" }) - 1) < 1e-4 and older.Admin == false, `{num(older, "Cash")} {one} {which}`)
	check("its pity counter goes, the save it came from is untouched", older.PityCounter == nil and older.Stardust == 123 and saved.PityCounter == 77 and saved.StardustLifetime == nil)
	older.Stardust += 1e9 -- a bought pack
	local again = repair(older, false)
	check("it begins once: a later load adds nothing, not even bought money", again.StardustLifetime == older.StardustLifetime and again.RarestRoll == older.RarestRoll)
	local day = repair({ Stardust = 5, TotalFlights = 3, Admin = false, Week = { Id = 2975, Money = 7e6, Rarest = W.PackPet(3e9, "SkyChick"), Pets = 9, Told = { Money = 1 } } }, true)
	check("a save with the boards of the week keeps what they had", day.Week == nil and num(day, "Cash") == 7e6 and select(2, W.UnpackPet(day.RarestRoll)) == "SkyChick" and next(day.BoardTold) == nil and day.Admin == false)
	local junk = repair({ Stardust = 5, TotalFlights = 1, Week = { Money = "x", Rarest = 0 / 0 }, IndexBest = { SkyChick = 4 } }, false)
	check("broken counters do no harm", num(junk, "Cash") == 5 and junk.RarestRoll == 0)
	check("the maker's save from before the boards counts as changed, a new one of his does not", repair({ TotalFlights = 9 }, true).Admin == true and repair({ TotalFlights = 0 }, true).Admin == false)
	core:Destroy()

	-- a pet of a roll counts with the number on its card, one that is given does not
	local gacha = assert(loadstring(SSS.Systems.PetGachaServer.Source, "=PetGachaServer"))
	setfenv(gacha, setmetatable({ game = { GetService = function(_, n) return if n == "ReplicatedStorage" then box else game:GetService(n) end }, warn = function() end }, { __index = getfenv() }))
	local G, roller = gacha(), person(9, "Roller")
	roller.Data = repair({ TotalFlights = 1, BestZone = 5, BagCapacity = 500 }, false)
	local gpm = { GetData = pm.GetData, Releasing = pm.Releasing, RecomputeLuck = function() return 1 end, PushSnapshot = function() end, AddStardust = function() end }
	G.Init({ Get = function(n) return if n == "ProfileManager" then gpm else nil end, Remotes = { Get = function() return notify end } })
	local best, whose = 0, nil
	for _ = 1, 60 do
		for _, p in G.RollGift(roller, 0) do
			local shown = Luck.ShownOneIn(p.OneIn, p)
			if shown > best then best, whose = shown, p.SpeciesId end
		end
	end
	local held = roller.Data.RarestRoll
	check("60 rolls: the board has the rarest card of them", held > 0 and held == W.PackPet(best, whose), `1 in {best} {whose}`)
	G.GrantPet(roller, "StormDragon", "Colossal", "Rainbow", true)
	check("a pet that is given does not count", roller.Data.RarestRoll == held)

	-- the chat ------------------------------------------------------------------------------------------------------
	local Tag = require(game.StarterPlayer.StarterPlayerScripts.ChatTag:Clone())
	local function who(a) return { GetAttribute = function(_, k) return a[k] end } end
	local bare = {}
	for z, zone in require(box.Config.ZonesConfig).List do
		local t = Tag.Of(who({ BestZone = z }))
		if not t:find("#" .. zone.Colors.Accent:ToHex(), 1, true) or #t:match(">%[(.-)%]<") > 11 then table.insert(bare, z) end
	end
	check("every section has its short word in its own colour, beside [VIP]", #bare == 0 and Tag.Of(who({ BestZone = 11, VIP = true })):match("%[Olympus%].*%[VIP%]</font> $") ~= nil, table.concat(bare, " "))
	check("no tag before his first landing, nor for a made-up section", Tag.Of(who({ BestZone = 0 })) == "" and Tag.Of(who({})) == "" and Tag.Of(who({ BestZone = 99 })) == "" and Tag.Of(who({ VIP = "yes" })) == "")
end)
if not okAll then
	fails += 1
	table.insert(out, "FAIL exception " .. tostring(err))
end
return (if fails == 0 then "LEADERBOARD PASS" else "LEADERBOARD FAIL " .. fails) .. "\n" .. table.concat(out, "\n")
