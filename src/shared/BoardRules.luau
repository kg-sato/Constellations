--!strict
-- BoardRules (owner, 2027-01-02: "have a highest rng / rarest roll leaderboard, total cash and total power leaderboard"): the rules of the three boards
-- in the hub, without anything of Roblox's stores: Systems/LeaderboardServer ranks with them, UI/LeaderBoards writes with them,
-- tools/gates/leaderboard.luau tests them. They rank all that a player has ever done, and begin never anew.
-- A board holds one whole number a player, as an OrderedDataStore can (2^53 at most), and money and Wing Power grow past that. So every number is packed:
-- its power of ten and its first digits (Pack); the rarest pet: how rare it is in five digits, and behind it which pet it was (PackPet). The greater
-- number is always the greater packed one.
local Config = script.Parent.Parent:WaitForChild("Config")
local AirshipConfig = require(Config:WaitForChild("AirshipConfig")) :: any
local PetsConfig = require(Config:WaitForChild("PetsConfig")) :: any
local ShopConfig = require(Config:WaitForChild("ShopConfig")) :: any
local WingsConfig = require(Config:WaitForChild("WingsConfig")) :: any
local LuckMath = require(script.Parent:WaitForChild("LuckMath")) :: any

local BoardRules = {}

export type Row = { Id: number, V: number, Name: string? } -- a player's id, his packed number, his name

BoardRules.Boards = { -- from left to right
	{ Key = "Cash", Title = "Total Cash" },
	{ Key = "Rarest", Title = "Rarest Pet" },
	{ Key = "Power", Title = "Total Power" },
}
BoardRules.Shown = 8 -- places on a board: more would be too small to read on a phone

-- n as its power of ten and its first `count` digits: 1234 -> 3, 12340
local function digits(n: number, count: number): (number, number)
	n = if n == n then math.clamp(n, 1, 1e60) else 1
	local e, least = math.floor(math.log10(n)), 10 ^ (count - 1)
	local m = math.floor(n / 10 ^ e * least + 0.5)
	if m >= least * 10 then
		return e + 1, least
	end
	return e, math.max(m, least)
end

function BoardRules.Pack(n: number): number
	if not (n >= 1) then
		return 0
	end
	local e, m = digits(n, 11)
	return e * 1e11 + m
end
function BoardRules.Unpack(v: number): number
	return if v > 0 then math.floor(v % 1e11 * 10 ^ (v // 1e11 - 10) + 0.5) else 0
end

local function hash(id: string): number
	local h = 7
	for i = 1, #id do
		h = (h * 31 + string.byte(id, i)) % 100000
	end
	return h
end
BoardRules.Hash = hash
local byHash: { [number]: string } = {}
for id in PetsConfig.ById do
	byHash[hash(id)] = id
end

-- the "1 in N" on a pet's card and the pet
function BoardRules.PackPet(oneIn: number, speciesId: string): number
	local e, m = digits(oneIn, 5)
	return (e * 1e5 + m) * 1e5 + hash(speciesId)
end
function BoardRules.UnpackPet(v: number): (number, string?)
	local code = v // 1e5
	return code % 1e5 / 1e4 * 10 ^ (code // 1e5), byHash[v % 1e5]
end

-- what a board ranks of a save
function BoardRules.Value(data: any, key: string): number
	return if key == "Rarest" then data.RarestRoll else BoardRules.Pack(if key == "Cash" then data.StardustLifetime else data.WingPowerLifetime)
end

-- A save from before these counters (2027-01-02), read and mended: his money begins at what he has and what his wings, pen, tree and airship have
-- cost, his rarest pet at the best of the index. His Wing Power has had its own counter since the first training. (Week = the boards of one day, which began
-- anew every Monday.)
function BoardRules.Begin(data: any)
	local week = if type(data.Week) == "table" then data.Week else {}
	local cash, rarest = data.Stardust, 0
	for tier = 1, data.WingTier do
		cash += WingsConfig.List[tier].Cost
	end
	for _, l in ShopConfig.Ladders do
		for n = 1, data.Levels[l.Key] do
			cash += l.Costs[n]
		end
	end
	for key, up in AirshipConfig.Upgrades do
		for n = 1, tonumber(data.Airship[key]) or 1 do
			cash += up.Cost[n] or 0
		end
	end
	for id, best in data.IndexBest do
		if PetsConfig.ById[id] and type(best) == "table" then
			rarest = math.max(rarest, BoardRules.PackPet(LuckMath.ShownOneIn(nil, { SpeciesId = id, SizeTier = best.SizeTier, MutMod = best.MutMod }), id))
		end
	end
	local function of(v: any): number
		return if type(v) == "number" and v > 0 and v < math.huge then v else 0
	end
	data.StardustLifetime = math.max(data.StardustLifetime, cash, of(week.Money))
	data.RarestRoll = math.max(data.RarestRoll, rarest, if select(2, BoardRules.UnpackPet(of(week.Rarest))) then week.Rarest else 0)
	data.Week = nil
end

-- the list (the greatest first, `full` rows at most) with what the players of this server have by now in it: own[id] = his number, 0 = he is not
-- to be listed. At the same number the one who had it first stays in front
function BoardRules.Merge(list: { Row }, own: { [number]: number }, full: number): { Row }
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

return BoardRules
