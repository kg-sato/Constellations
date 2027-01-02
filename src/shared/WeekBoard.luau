--!strict
-- WeekBoard (owner, 2027-01-02: "add a physical leaderboard to incite competition on the main map"): the rules of the three boards in the hub, without
-- anything of Roblox's stores: Systems/LeaderboardServer counts and ranks with them, UI/LeaderBoards writes with them, tools/gates/leaderboard.luau tests them.
-- A week begins on Monday at 00:00 UTC and everybody starts it at nothing. Every board ranks one whole number a player, as an OrderedDataStore can hold.
-- The rarest pet has to be one number too: how rare it is in five digits, and behind it which pet it was (packPet).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config", 10):WaitForChild("PetsConfig", 10) :: ModuleScript) :: any

local WeekBoard = {}

export type Week = { Id: number, Money: number, Rarest: number, Pets: number, Told: { [string]: number } }
export type Row = { Id: number, V: number, Name: string? } -- a player's id, his number, his name

WeekBoard.Boards = { -- from left to right; Key = the field of data.Week
	{ Key = "Money", Title = "Richest" },
	{ Key = "Rarest", Title = "Rarest Pet" },
	{ Key = "Pets", Title = "Pets Saved" },
}
WeekBoard.Shown = 10 -- places on a board
WeekBoard.Most = 9e15 -- above 2^53 a number is no longer whole

local SECONDS = 7 * 24 * 3600
local MONDAY = 4 * 24 * 3600 -- 5 January 1970, the first Monday

function WeekBoard.Of(unix: number): number
	return (unix - MONDAY) // SECONDS
end
function WeekBoard.EndsAt(week: number): number
	return MONDAY + (week + 1) * SECONDS
end

local function sane(v: any): number
	return if type(v) == "number" and v == v then math.clamp(v, 0, WeekBoard.Most) else 0
end

-- this week's counters of a save; last week's, and whatever is broken, are replaced by new ones
function WeekBoard.Get(data: any, now: number): Week
	local id, w = WeekBoard.Of(now), data.Week
	if type(w) ~= "table" or w.Id ~= id then
		w = { Id = id }
		data.Week = w
	end
	for _, b in WeekBoard.Boards do
		w[b.Key] = sane(w[b.Key])
	end
	w.Told = if type(w.Told) == "table" then w.Told else {}
	return w
end

-- what the board ranks: a whole number (a pen pays fractions of a coin a second, so the counter keeps them)
function WeekBoard.Value(w: Week, key: string): number
	return math.floor((w :: any)[key])
end

local function hash(id: string): number
	local h = 7
	for i = 1, #id do
		h = (h * 31 + string.byte(id, i)) % 100000
	end
	return h
end
WeekBoard.Hash = hash
local byHash: { [number]: string } = {}
for id in PetsConfig.ById do
	byHash[hash(id)] = id
end

-- "1 in N" and the pet: a rarer one is always the greater number
function WeekBoard.PackPet(oneIn: number, speciesId: string): number
	local n = if oneIn == oneIn then math.clamp(oneIn, 1, 1e60) else 1
	local e = math.floor(math.log10(n))
	local m = math.floor(n / 10 ^ e * 1e4 + 0.5)
	if m >= 1e5 then
		e, m = e + 1, 1e4
	end
	return (e * 1e5 + math.max(m, 1e4)) * 1e5 + hash(speciesId)
end
function WeekBoard.UnpackPet(v: number): (number, string?)
	local code = v // 1e5
	return code % 1e5 / 1e4 * 10 ^ (code // 1e5), byHash[v % 1e5]
end

-- the list (the greatest first, `full` rows at most) with what the players of this server have by now in it: own[id] = his number, 0 = he is not
-- to be listed. At the same number the one who had it first stays in front
function WeekBoard.Merge(list: { Row }, own: { [number]: number }, full: number): { Row }
	local out = {}
	for _, r in list do
		if own[r.Id] == nil then
			table.insert(out, r)
		end
	end
	for id, v in own do
		if v > 0 then
			table.insert(out, { Id = id, V = v })
		end
	end
	local at = {}
	for i, r in list do
		at[r.Id] = i
	end
	table.sort(out, function(a, b)
		if a.V ~= b.V then
			return a.V > b.V
		end
		local ia, ib = at[a.Id] or math.huge, at[b.Id] or math.huge
		return if ia ~= ib then ia < ib else a.Id < b.Id
	end)
	for i = #out, full + 1, -1 do
		out[i] = nil
	end
	return out
end

return WeekBoard
