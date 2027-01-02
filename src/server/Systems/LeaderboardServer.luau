--!strict
-- LeaderboardServer (owner, 2027-01-02: "add a physical leaderboard to incite competition on the main map"): the three boards of the week in the hub, the
-- best of all servers: money earned, the rarest pet saved, pets saved. Rules and the counters in the save: Shared/WeekBoard (data.Week); the
-- frame: WorldBuilder/Hub buildLeaderboard; the writing: client UI/LeaderBoards.
-- Counted here and nowhere else: ProfileManager.AddStardust calls Earned for all money but bought packs, PetGachaServer.savePet calls Saved for every
-- pet of a landing. No remote leads here. A save the maker has changed with his panel (AdminServer, data.Admin) is in no list until he starts over.
-- The stores: one OrderedDataStore a board and week, key player_<UserId>. A number is written when it has grown, every WRITE seconds at most,
-- when he leaves and once more just before Monday; the best FULL are read every READ seconds (one page a board). With 8 players that is 12 writes and 1.5 lists a
-- minute, of 70 and 21 that Roblox allows. Every call in pcall; what fails is tried again RETRY seconds later and the last good list stays up.
-- Studio reaches no live store (that switch stays off): a stand-in in memory with made-up players takes its place there.
-- To the clients: ReplicatedStorage.WeekBoards, attributes Money, Rarest, Pets (JSON, the best 10: { { Id, V, Name } }) and EndsAt (unix); for each
-- player the attribute WeekOwn = "his number,his place" for the three boards in a row (place 0 = not placed yet).
-- His moment: when he comes into the best 10 or takes the first place, one notice, never two within PRIDE seconds, and each once a board and week
-- (Week.Told); a first place also goes to everybody in the server as a banner (Notify "TopSpot").
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserService = game:GetService("UserService")

local WeekBoard = require(ReplicatedStorage:WaitForChild("Shared", 10):WaitForChild("WeekBoard", 10) :: ModuleScript) :: any

local BOARDS = WeekBoard.Boards
local READ, WRITE, RETRY, LOOK, PRIDE = 120, 120, 30, 10, 300 -- seconds
local FULL = 100 -- one page: so a place up to #100 is exact, and nothing is asked for a place beyond it

local LeaderboardServer = {}

type Row = { Id: number, V: number, Name: string? }
type Store = { Top: (key: string, week: number) -> { Row }, Raise: (key: string, week: number, id: number, v: number) -> (), Forget: (key: string, week: number, id: number) -> (), Names: (ids: { number }) -> { [number]: string } }

local pm: any = nil
local notifyRemote: any = nil
local out: Folder? = nil -- ReplicatedStorage.WeekBoards
local week = 0
local tops: { [string]: { Row } } = {} -- board -> the last good list of the store
local merged: { [string]: { Row } } = {} -- with this server's players as they are now
local fresh: { [string]: boolean } = {} -- board -> this week's list has been read
local nextRead: { [string]: number } = {} -- board -> os.clock()
local sent: { [Player]: { [string]: { V: number, At: number } } } = {} -- what the store has of him, and when he was written last
local told: { [Player]: number } = {} -- os.clock() of his last notice
local names: { [number]: string } = {}
local forgotten: { [number]: { [string]: boolean } } = {} -- id -> the boards he still has to be taken off
local writing = 0
local forget: () -> ()

-- the stores ---------------------------------------------------------------------------------------------------------

local function key(id: number): string
	return "player_" .. id
end

local function live(): Store
	local kinds = {} :: { [string]: OrderedDataStore }
	local function of(board: string, w: number): OrderedDataStore
		local name = `WeekBoard_{board}_{w}`
		kinds[name] = kinds[name] or DataStoreService:GetOrderedDataStore(name)
		return kinds[name]
	end
	return {
		Top = function(board, w)
			local list = {}
			for _, e in of(board, w):GetSortedAsync(false, FULL):GetCurrentPage() do
				local id = tonumber(string.match(e.key, "%-?%d+$"))
				if id then
					table.insert(list, { Id = id, V = e.value })
				end
			end
			return list
		end,
		Raise = function(board, w, id, v)
			of(board, w):UpdateAsync(key(id), function(old) -- a late write of the server he has left never lowers it
				return if type(old) == "number" and old >= v then nil else v
			end)
		end,
		Forget = function(board, w, id)
			of(board, w):RemoveAsync(key(id))
		end,
		Names = function(ids)
			local got = {}
			for _, u in UserService:GetUserInfosByUserIdsAsync(ids) do
				got[u.Id] = u.DisplayName
			end
			return got
		end,
	}
end

-- Studio only: 24 made-up players; the numbers of a week in the middle of the game
local MADE_UP = { "SkyKing_Leo", "MiaFlies", "CloudHopper", "Zoomer77", "PetQueenAva", "WingMaster", "NoahTheBrave", "StarryLuna", "TurboTim", "FeatherFox", "BlueComet", "Ellie_Wings",
	"RocketRay", "SunnySam", "CaptainOtter", "LuckyLena", "DragonDan", "BubbleBee", "FrostyFinn", "JumpyJoe", "MoonMax", "PixelPia", "WindyWill", "TinyTom" }
local function standIn(): Store
	local all: { [string]: { [number]: number } } = {}
	local pets = require(ReplicatedStorage:WaitForChild("Config", 10):WaitForChild("PetsConfig", 10) :: ModuleScript) :: any
	local function of(board: string, w: number)
		local name = board .. w
		if not all[name] then
			local rng, list = Random.new(w), {}
			for i in MADE_UP do
				local k = 1 - (i - 1) / #MADE_UP
				list[i] = if board == "Money" then math.floor(10 ^ (3.2 + 8 * k) * rng:NextNumber(1, 2))
					elseif board == "Pets" then math.floor(4 + 320 * k * k + rng:NextInteger(0, 3))
					else WeekBoard.PackPet(math.floor(10 ^ (1 + 9 * k) * rng:NextNumber(1, 3)), pets.List[rng:NextInteger(1, #pets.List)].Id)
			end
			all[name] = list
		end
		return all[name]
	end
	return {
		Top = function(board, w)
			local list = {}
			for id, v in of(board, w) do
				table.insert(list, { Id = id, V = v })
			end
			table.sort(list, function(a, b)
				return a.V > b.V
			end)
			return list
		end,
		Raise = function(board, w, id, v)
			local s = of(board, w)
			s[id] = math.max(s[id] or 0, v)
		end,
		Forget = function(board, w, id)
			of(board, w)[id] = nil
		end,
		Names = function(want)
			local got = {}
			for _, id in want do
				got[id] = MADE_UP[id]
			end
			return got
		end,
	}
end

local store: Store = (nil :: any)

-- enough requests left for one more, so that a save never waits behind a board
local function room(kind: Enum.DataStoreRequestType): boolean
	if RunService:IsStudio() then
		return true
	end
	local ok, n = pcall(DataStoreService.GetRequestBudgetForRequestType, DataStoreService, kind)
	return ok and n >= 5
end

-- counting -----------------------------------------------------------------------------------------------------------

function LeaderboardServer.Earned(data: any, n: number)
	local w = WeekBoard.Get(data, os.time())
	w.Money = math.min(w.Money + n, WeekBoard.Most)
end

-- a pet of a landing, with the "1 in N" that its card shows
function LeaderboardServer.Saved(data: any, speciesId: string, oneIn: number)
	local w = WeekBoard.Get(data, os.time())
	w.Pets += 1
	w.Rarest = math.max(w.Rarest, WeekBoard.PackPet(oneIn, speciesId))
end

-- AdminServer: this save counts for no board any more (or begins anew): what stands there of it goes
function LeaderboardServer.Forget(player: Player)
	local left = {}
	for _, b in BOARDS do
		left[b.Key] = true
	end
	forgotten[player.UserId] = left
	sent[player] = nil
	writing += 1
	task.spawn(function() -- at once: he may be the last one here, and the server closes behind him
		forget()
		writing -= 1
	end)
end

-- writing ------------------------------------------------------------------------------------------------------------

local function write(player: Player, data: any, now: number, all: boolean?)
	if data.Admin then
		return
	end
	local w, had = WeekBoard.Get(data, os.time()), sent[player] or {}
	sent[player] = had
	for _, b in BOARDS do
		local v, last = WeekBoard.Value(w, b.Key), had[b.Key]
		if v > 0 and (not last or v > last.V and (all or now - last.At >= WRITE)) and (all or room(Enum.DataStoreRequestType.OrderedWrite)) and not (forgotten[player.UserId] or {})[b.Key] then
			local was = if last then last.V else 0
			had[b.Key] = { V = v, At = now }
			writing += 1
			task.spawn(function()
				if not pcall(store.Raise, b.Key, w.Id, player.UserId, v) and had[b.Key].V == v then
					had[b.Key] = { V = was, At = now - WRITE + RETRY }
				end
				writing -= 1
			end)
		end
	end
end

forget = function()
	for id, left in table.clone(forgotten) do
		for board in table.clone(left) do
			if room(Enum.DataStoreRequestType.OrderedRemove) and pcall(store.Forget, board, week, id) then
				left[board] = nil
				nextRead[board] = 0
			end
		end
		if next(left) == nil then
			forgotten[id] = nil
		end
	end
end

-- reading and showing ------------------------------------------------------------------------------------------------

local function read(now: number)
	for _, b in BOARDS do
		if now >= (nextRead[b.Key] or 0) and room(Enum.DataStoreRequestType.OrderedList) then
			local w = week
			local ok, list = pcall(store.Top, b.Key, w)
			nextRead[b.Key] = now + (if ok then READ else RETRY)
			if ok and w == week then
				tops[b.Key], fresh[b.Key] = list, true
			end
		end
	end
end

local function nameThem()
	local want, seen = {}, {}
	for _, p in Players:GetPlayers() do
		names[p.UserId] = p.DisplayName
	end
	for _, b in BOARDS do
		for i, r in merged[b.Key] do
			if i <= WeekBoard.Shown and not names[r.Id] and not seen[r.Id] then
				seen[r.Id] = true
				table.insert(want, r.Id)
			end
		end
	end
	if #want > 0 then
		local ok, got = pcall(store.Names, want)
		for id, name in if ok then got else {} do
			names[id] = name
		end
	end
end

local function set(inst: Instance, attr: string, v: any)
	if inst:GetAttribute(attr) ~= v then
		inst:SetAttribute(attr, v)
	end
end

local function loaded(): { { P: Player, D: any, W: any } }
	local list = {}
	for _, p in Players:GetPlayers() do
		local data = pm.GetData(p)
		if data then
			table.insert(list, { P = p, D = data, W = WeekBoard.Get(data, os.time()) })
		end
	end
	return list
end

local function place(list: { Row }, id: number): number
	for i, r in list do
		if r.Id == id then
			return i
		end
	end
	return 0
end

local function show()
	local here = loaded()
	for _, b in BOARDS do
		local own = {}
		for id in forgotten do
			own[id] = 0
		end
		for _, h in here do
			own[h.P.UserId] = if h.D.Admin then 0 else WeekBoard.Value(h.W, b.Key)
		end
		merged[b.Key] = if fresh[b.Key] then WeekBoard.Merge(tops[b.Key], own, FULL) else {} -- before the first answer nobody has a place
	end
	nameThem()
	local folder = out :: Folder
	set(folder, "EndsAt", WeekBoard.EndsAt(week))
	for _, b in BOARDS do
		local rows = {}
		for i, r in merged[b.Key] do
			if i <= WeekBoard.Shown then
				table.insert(rows, { Id = r.Id, V = r.V, Name = names[r.Id] or "..." })
			end
		end
		set(folder, b.Key, HttpService:JSONEncode(rows))
	end
	for _, h in here do
		local own = {}
		for _, b in BOARDS do
			table.insert(own, string.format("%d,%d", WeekBoard.Value(h.W, b.Key), place(merged[b.Key], h.P.UserId)))
		end
		set(h.P, "WeekOwn", table.concat(own, ","))
	end
end

-- his moment ---------------------------------------------------------------------------------------------------------

local function pride(now: number)
	for _, h in loaded() do
		if not h.D.Admin and h.P:GetAttribute("ActiveState") == "Hub" and now - (told[h.P] or -math.huge) >= PRIDE then
			local best, at = nil, math.huge
			for _, b in BOARDS do
				local i = place(merged[b.Key], h.P.UserId)
				local mark = if i == 1 then 1 elseif i > 0 and i <= WeekBoard.Shown then WeekBoard.Shown else math.huge
				if mark < (h.W.Told[b.Key] or math.huge) and i < at then
					best, at = b, i
				end
			end
			if best then
				told[h.P] = now
				h.W.Told[best.Key] = if at == 1 then 1 else WeekBoard.Shown
				notifyRemote:FireClient(h.P, "Reward", { Text = `You are #{at} in {best.Title}!`, Life = 5 })
				if at == 1 then
					notifyRemote:FireAllClients("TopSpot", { Name = h.P.DisplayName, UserId = h.P.UserId, Board = best.Title })
				end
			end
		end
	end
end

-- lifecycle ----------------------------------------------------------------------------------------------------------

function LeaderboardServer.Tick()
	local now = os.clock()
	local w = WeekBoard.Of(os.time())
	if w ~= week then -- Monday: everybody begins anew
		week = w
		table.clear(tops)
		table.clear(fresh)
		table.clear(nextRead)
		table.clear(sent)
	end
	forget()
	local last = WeekBoard.EndsAt(week) - os.time() <= LOOK -- the last look of the week: whatever has grown
	for _, h in loaded() do
		write(h.P, h.D, now, last)
	end
	read(now)
	show()
	pride(now)
end

function LeaderboardServer.Init(c: any)
	pm = c.Get("ProfileManager")
	notifyRemote = c.Remotes.Get("Notify")
	store = if RunService:IsStudio() then standIn() else live()
	local folder = Instance.new("Folder")
	folder.Name = "WeekBoards"
	folder.Parent = ReplicatedStorage
	out = folder
	pm.Loaded:Connect(function(player: Player, data: any)
		-- the maker's panel is older than these boards: his save from then may have been changed with it
		if player.UserId == game.CreatorId and data.Week.Id == 0 and data.TotalFlights > 0 then
			data.Admin = true
		end
	end)
	pm.Releasing:Connect(function(player: Player, data: any)
		write(player, data, os.clock(), true)
		sent[player], told[player] = nil, nil
	end)
	game:BindToClose(function() -- the last numbers of a server that shuts down
		local t0 = os.clock()
		task.wait(0.5)
		while writing > 0 and os.clock() - t0 < 10 do
			task.wait(0.1)
		end
	end)
end

function LeaderboardServer.Start(_c: any)
	while true do
		local ok, err = pcall(LeaderboardServer.Tick)
		if not ok then
			warn("[LeaderboardServer] " .. tostring(err))
		end
		task.wait(math.clamp(WeekBoard.EndsAt(week) - os.time() - 2, 1, LOOK)) -- two seconds before Monday too
	end
end

return LeaderboardServer
