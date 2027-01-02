-- The boards of the week (Shared/WeekBoard, Systems/LeaderboardServer) without Play: python tools/studio.py luau tools/gates/leaderboard.luau
-- The real Sources with a stand-in clock, players and Roblox stores that count every call and can be switched off: the week's turn, caps, the number of a
-- pet, old saves, bought money, the maker's changed save, a store that fails, his place and his own moment, the calls of ten minutes with 8 players.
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
	local DAY = 24 * 3600
	local now, clock = os.time({ year = 2027, month = 1, day = 4, hour = 0 }) + 2 * DAY, 1000 -- a Wednesday
	local time = setmetatable({ time = function() return now end, clock = function() return clock end }, { __index = os })

	-- the rules -----------------------------------------------------------------------------------------------------
	local chunk = assert(loadstring(box.Shared.WeekBoard.Source, "=WeekBoard"))
	setfenv(chunk, setmetatable({ game = { GetService = function(_, n) return if n == "ReplicatedStorage" then box else game:GetService(n) end } }, { __index = getfenv() }))
	local W = chunk()
	local Pets, Luck = require(box.Config.PetsConfig), require(box.Shared.LuckMath)
	local monday = os.time({ year = 2027, month = 1, day = 4, hour = 0 })
	check("the week turns on Monday at 00:00 UTC", W.Of(monday) == W.Of(monday - 1) + 1 and W.Of(monday + 7 * DAY - 1) == W.Of(monday) and W.EndsAt(W.Of(monday)) == monday + 7 * DAY and os.date("!%A %H:%M", W.EndsAt(W.Of(now))) == "Monday 00:00")
	local d = {}
	local w = W.Get(d, now)
	w.Money, w.Pets, w.Told.Money = 50.5, 3, 1
	check("the counters stay within the week", W.Get(d, monday + 7 * DAY - 1) == w and W.Value(w, "Money") == 50)
	local n = W.Get(d, monday + 7 * DAY)
	check("and begin anew with the next one, what he was told too", n ~= w and n.Money == 0 and n.Pets == 0 and n.Rarest == 0 and next(n.Told) == nil and d.Week == n)
	d.Week = { Id = W.Of(now), Money = 0 / 0, Rarest = "x", Pets = -4 }
	local r = W.Get(d, now)
	check("broken counters are mended", r.Money == 0 and r.Rarest == 0 and r.Pets == 0 and type(r.Told) == "table")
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
	check("a pet as one number: every pet, size and look comes back, the rarer is the greater", #twice == 0 and wrong == 0 and most < W.Most, `{#rows} pets, {wrong} wrong, greatest {most}`)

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
		p.Data = {}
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
	local board = box:FindFirstChild("WeekBoards")
	local function pass(seconds) for _ = 1, seconds / 10 do clock += 10 now += 10 L.Tick() end end
	local function list(key) return Http:JSONDecode(board:GetAttribute(key)) end
	local function own(p) return p.Attrs.WeekOwn end
	local id = W.Of(now)
	local money = "WeekBoard_Money_" .. id
	stores[money] = {}
	for i = 1, 140 do stores[money]["player_" .. 1000 + i] = 200000 - 1000 * i end -- 199,000 down to 60,000
	local me = person(5, "Me")
	fire("Loaded", me)
	pass(10)
	check("the ten best with their names, the best first", #list("Money") == 10 and list("Money")[1].V == 199000 and list("Money")[1].Name == "Name1001" and list("Money")[10].V == 190000 and #list("Pets") == 0 and board:GetAttribute("EndsAt") == W.EndsAt(id))
	check("nothing yet: no place", own(me) == "0,0,0,0,0,0", own(me))
	L.Earned(me.Data, 0.25) L.Earned(me.Data, 0.75) L.Earned(me.Data, 99999)
	pass(10)
	check("not good enough for the best hundred: no place", own(me) == "100000,0,0,0,0,0", own(me))
	L.Earned(me.Data, 77500) -- 177,500: behind 22
	pass(10)
	check("his place, before the store has it", own(me) == "177500,23,0,0,0,0", own(me))
	L.Saved(me.Data, "SkyChick", 5) L.Saved(me.Data, "StormDragon", 2e6) L.Saved(me.Data, "SkyChick", 7)
	pass(10)
	local e = list("Rarest")[1]
	local one, pet = W.UnpackPet(e.V)
	check("pets: how many, and the rarest one of them", list("Pets")[1].V == 3 and e.Id == 5 and math.abs(one - 2e6) < 200 and pet == "StormDragon", `{one} {pet}`)
	check("first of two boards: one notice only, and one banner", #got == 2 and got[1].To == me and got[1].Data.Text == "You are #1 in Rarest Pet!" and got[2].Kind == "TopSpot" and got[2].Data.Board == "Rarest Pet" and got[2].To == nil, Http:JSONEncode(got[1].Data))
	pass(280)
	check("the next one not within five minutes", #got == 2)
	pass(40)
	check("then the other board, and never again", #got == 4 and got[3].Data.Text == "You are #1 in Pets Saved!" and got[3].At - got[1].At >= 300)
	pass(900)
	check("and never again", #got == 4)
	L.Earned(me.Data, 1e300)
	pass(130)
	check("no number over 9e15, and whole in the store", stores[money].player_5 == 9e15 and list("Money")[1].V == 9e15 and list("Money")[1].Name == "Me" and own(me):match("^9000000000000000,1,") ~= nil, own(me))
	check("first place after that: told once more", #got == 6 and got[5].Data.Text == "You are #1 in Richest!")

	-- a store that fails
	down = true
	local before = board:GetAttribute("Money")
	local late = person(6, "Late")
	fire("Loaded", late)
	L.Saved(late.Data, "SkyChick", 5)
	local c0 = table.clone(calls)
	pass(300)
	check("the store is down: the last list stays, tried again every half minute", board:GetAttribute("Money") == before and calls.Top - c0.Top <= 3 * 11 and calls.Top > c0.Top, calls.Top - c0.Top)
	check("and who plays here still sees his place", own(late):match(",1,2$") ~= nil, own(late))
	down = false
	pass(60)
	check("it is back: what could not be written is written", stores["WeekBoard_Pets_" .. id].player_6 == 1)

	-- the maker's panel
	local maker = person(77, "Maker")
	maker.Data = { Week = { Id = 0, Money = 0, Rarest = 0, Pets = 0, Told = {} }, TotalFlights = 9 }
	fire("Loaded", maker)
	check("the maker's save from before the boards counts as changed", maker.Data.Admin == true)
	local new = { Week = { Id = 0, Money = 0, Rarest = 0, Pets = 0, Told = {} }, TotalFlights = 0, Admin = false }
	maker.Data = new
	fire("Loaded", maker)
	L.Saved(maker.Data, "SkyChick", 5) L.Saved(maker.Data, "SkyChick", 5)
	pass(130)
	check("a new save of his counts like everybody's", new.Admin == false and stores["WeekBoard_Pets_" .. id].player_77 == 2 and #list("Pets") == 3)
	new.Admin = true
	L.Forget(maker)
	check("changed with the panel: taken off at once", stores["WeekBoard_Pets_" .. id].player_77 == nil)
	local g0 = #got
	L.Saved(maker.Data, "StormDragon", 1e12) L.Earned(maker.Data, 1e12)
	pass(700)
	fire("Releasing", maker)
	check("and it never comes back, nor is he told anything", stores["WeekBoard_Pets_" .. id].player_77 == nil and stores["WeekBoard_Rarest_" .. id].player_77 == nil and #list("Pets") == 2 and own(maker):match(",%d+,0$") ~= nil and #got == g0, own(maker))

	-- leaving, the week's turn
	L.Saved(late.Data, "SkyChick", 5)
	table.remove(people, table.find(people, late))
	fire("Releasing", late)
	check("who leaves is written at once", stores["WeekBoard_Pets_" .. id].player_6 == 2)
	check("a server that closes waits for it", type(closing) == "function")
	table.remove(people, table.find(people, maker))
	now = W.EndsAt(id) - 25
	local sam = person(8, "Sam")
	fire("Loaded", sam)
	L.Earned(sam.Data, 50)
	pass(10)
	L.Earned(sam.Data, 25)
	pass(10)
	check("the last look before Monday writes what has grown since", stores[money].player_8 == 75, stores[money].player_8)
	local old = board:GetAttribute("EndsAt")
	pass(10)
	check("Monday: empty boards, new stores, a new end", board:GetAttribute("EndsAt") == old + 7 * DAY and #list("Money") == 0 and own(me) == "0,0,0,0,0,0" and stores["WeekBoard_Money_" .. id + 1] ~= nil and stores[money].player_5 == 9e15)

	-- ten minutes with 8 players who earn all the time
	for i = 1, 7 do fire("Loaded", person(100 + i, "P" .. i)) end
	pass(120)
	local c1 = table.clone(calls)
	for _ = 1, 60 do
		for _, p in people do L.Earned(p.Data, 100) L.Saved(p.Data, "SkyChick", 5) end
		pass(10)
	end
	local raise, top = (calls.Raise - c1.Raise) / 10, (calls.Top - c1.Top) / 10
	check("requests a minute with 8 players: far under 70 writes and 21 lists", raise <= 12.5 and top <= 1.6, `{raise} writes, {top} lists, {calls.Names - c1.Names} for names in all`)

	-- who may call it -----------------------------------------------------------------------------------------------
	local PM = SSS.Core.ProfileManager.Source
	local add = assert(loadstring("local ProfileManager, callOptional, logEconomy, positive = ... " .. PM:match("(function ProfileManager%.AddStardust.-\nend\n)")))
	local P, sum = { GetData = function(p) return p.Data end, PushSnapshot = function() end }, 0
	add(P, function(_, fn, _, x) assert(fn == "Earned") sum += x end, function() end, function(x) return x > 0 end)
	local buyer = { Data = { Stardust = 0 }, SetAttribute = function() end }
	P.AddStardust(buyer, 500, "IAP", "CashPack") P.AddStardust(buyer, 20, "Gameplay", "FlightLanding") P.AddStardust(buyer, 3, "TimedReward", "Daily1")
	check("bought money does not count, all other does", sum == 23 and buyer.Data.Stardust == 523, sum)
	local callers, remote = {}, {}
	for _, m in SSS:GetDescendants() do
		if m:IsA("LuaSourceContainer") and m.Name ~= "LeaderboardServer" and m.Source:find('"LeaderboardServer"', 1, true) then table.insert(callers, m.Name) end
	end
	table.sort(callers)
	for _, word in { "OnServerEvent", "OnServerInvoke", "RegisterAction", "HubAction" } do
		if SSS.Systems.LeaderboardServer.Source:find(word, 1, true) then table.insert(remote, word) end
	end
	for action in require(box.Shared.Remotes).HubActions do
		if action:lower():find("week") or action:lower():find("board") then table.insert(remote, action) end
	end
	check("no remote leads to the numbers", #remote == 0 and table.concat(callers, " ") == "AdminServer PetGachaServer ProfileManager ServerBootstrap", table.concat(callers, " "))
	local t = SSS.Core.ProfileTemplate:Clone()
	local T = require(t)
	check("a new save has the fields", T.Week.Id == 0 and T.Week.Money == 0 and T.Admin == false)
	local pmChunk = assert(loadstring((PM:gsub("\nreturn ProfileManager%s*$", "\nreturn ProfileManager, reconcile, sanitize\n")), "=ProfileManager"))
	setfenv(pmChunk, setmetatable({ script = SSS.Core.ProfileManager }, { __index = getfenv() }))
	local _, reconcile, sanitize = pmChunk()
	local older = { OwnedPets = {}, PlotSlots = {}, Stardust = 123, TotalFlights = 40 }
	reconcile(older, T) sanitize(older)
	local wk = W.Get(older, now)
	check("a save from before the boards loads and counts from nothing", older.Stardust == 123 and older.Admin == false and wk.Money == 0 and wk.Id == W.Of(now))
end)
if not okAll then
	fails += 1
	table.insert(out, "FAIL exception " .. tostring(err))
end
return (if fails == 0 then "LEADERBOARD PASS" else "LEADERBOARD FAIL " .. fails) .. "\n" .. table.concat(out, "\n")
