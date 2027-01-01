"""Checks the parts of the pet reveal that can be checked without playing it, from the files as they are on disk, in Studio's Edit
(nothing is put into the place, so it runs beside others):
    python tools/studio_lock.py --side <you> -- python tools/reveal_unit.py
count      LuckMath.CountSteps: from 1 up to N in whole numbers, each higher than the last, the last one on time; WholeOneIn's commas
reactions  BodyPose.REACTIONS: every one runs through, with and without Reduced Motion, and no joint jumps
takes      RevealWorlds/Takes.For: 60 reveals of every species, at four stages of a player's way: never the same way out or the
           same ending twice in a row, at least three of each for the common tiers"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]


def source(path):
    return studio.lstr((ROOT / path).read_text(encoding="utf-8").replace("\r\n", "\n"))


CODE = """
local made = {}
local load
function load(s, at, more)
	local f = assert(loadstring(s, '=' .. at.Name))
	more = more or {}
	more.script = more.script or at
	more.require = function(m) -- the Studio session keeps what it has once required, also after a newer one was put in
		made[m] = made[m] or load(m.Source, m)
		return made[m]
	end
	setfenv(f, setmetatable(more, { __index = getfenv() }))
	return f()
end
local out, bad = {}, {}
local Luck = load(LUCK, game.ReplicatedStorage.Shared.LuckMath)
local shortest = 9
for _, n in { 1, 2, 3, 5, 9, 10, 11, 14, 20, 30, 60, 87, 99, 100, 333, 999, 1000, 1001, 2500, 10000, 123456, 250000, 5000000, 5000000.4, 2e9, 1.284e13, 1.284e16, 1e15, 0, -4, 0/0, math.huge } do
	local steps, all = Luck.CountSteps(n)
	local goal = if n == n then math.clamp(math.floor(n + 0.5), 1, 9e15) else 1
	if steps[1].N ~= 1 or steps[1].At ~= 0 or steps[#steps].N ~= goal or math.abs(steps[#steps].At - all) > 1e-6 then table.insert(bad, 'count ' .. n .. ' starts or ends wrong') end
	for i = 2, #steps do
		if steps[i].N <= steps[i - 1].N or steps[i].N % 1 ~= 0 or steps[i].At <= steps[i - 1].At then table.insert(bad, 'count ' .. n .. ' does not rise at step ' .. i) end
		shortest = math.min(shortest, steps[i].At - steps[i - 1].At)
	end
	local words = Luck.WholeOneIn(n)
	if string.gsub(words, ',', '') ~= string.format('%.0f', goal) or string.find(words, '%d%d%d%d') then table.insert(bad, 'commas of ' .. words) end
	if n == 5 or n == 1000 or n == 5000000 then table.insert(out, string.format('1 in %s: %d numbers in %.2f s', words, #steps, all)) end
end
table.insert(out, string.format('shortest wait between two numbers %.3f s', shortest))
local Body = load(BODY, game.StarterPlayer:FindFirstChild('BodyPose', true))
local many, fastest, whose = 0, 0, ''
for name, act in Body.REACTIONS do
	many += 1
	for _, key in act do
		if type(key) == 'table' and not Body.POSES[key[1]] then table.insert(bad, name .. ' has no pose ' .. key[1]) end
	end
	for _, calm in { false, true } do
		local cur, prev = {}, nil
		local ok, err = pcall(function()
			for i = 0, math.ceil((Body.ReactSeconds(name) + 1) * 60) do
				local move = Body.React(name, i / 60, {}, cur, calm)
				assert(move == move, 'nan')
				for k, v in cur do
					assert(v == v, 'nan ' .. k)
					local turned = if prev and typeof(v) == 'Vector3' then (v - (prev[k] or Vector3.zero)).Magnitude * 60 else 0 -- (left out = at rest)
					if turned > fastest then fastest, whose = turned, name .. ' ' .. k end
				end
				prev = table.clone(cur)
			end
		end)
		if not ok then table.insert(bad, name .. ': ' .. tostring(err)) end
	end
end
if fastest > 60 then table.insert(bad, 'a joint snaps: ' .. whose) end
table.insert(out, string.format('%d reactions, the fastest joint %.0f rad/s (%s)', many, fastest, whose))
local best = 0
local Takes = load(TAKES, game.StarterPlayer:FindFirstChild('Takes', true), { game = { GetService = function(_, name)
	return if name == 'Players' then { LocalPlayer = { GetAttribute = function() return best end } } else game:GetService(name)
end } })
local Pets = load(game.ReplicatedStorage.Config.PetsConfig.Source, game.ReplicatedStorage.Config.PetsConfig)
local fewest, kinds = {}, 0
for _, row in Pets.List do
	local id, rar = row.Id, Pets.Rarities[row.Rarity]
	kinds += 1
	for _, zone in { 1, 3, 6, 12 } do
		best = zone
		local seen, was = { Exit = {}, End = {}, Zone = {} }, nil
		local env = { SpeciesId = id, Rarity = row.Rarity, Tier = rar.Tier, PetSize = Vector3.new(4, 4, 4), Data = { SizeTier = 'Normal' } }
		for i = 1, 60 do
			local t = Takes.For(env)
			if was and (t.End == was.End or t.Exit == was.Exit and rar.Tier <= 4) then
				table.insert(bad, id .. ' shows ' .. t.Exit .. ' ' .. t.End.Name .. ' twice in a row')
				break
			end
			seen.Exit[t.Exit], seen.End[t.End.Name], seen.Zone[t.Zone], was = true, true, true, t
		end
		local n = 0
		for _ in seen.End do n += 1 end
		fewest[zone] = math.min(fewest[zone] or 99, n)
		n = 0
		for _ in seen.Exit do n += 1 end
		if rar.Tier <= 4 and n < 3 then table.insert(bad, id .. ' has only ' .. n .. ' ways out') end
	end
end
if fewest[1] < 3 or fewest[12] <= fewest[1] then table.insert(bad, 'endings do not grow') end
table.insert(out, string.format('%d species: endings at section 1, 3, 6, 12: %d, %d, %d, %d', kinds, fewest[1], fewest[3], fewest[6], fewest[12]))
return (if #bad == 0 then 'REVEAL UNIT PASS' else 'REVEAL UNIT FAIL ' .. table.concat(bad, ' ; ')) .. ' | ' .. table.concat(out, ' | ')
"""

if __name__ == "__main__":
    out = studio.run(CODE.replace("LUCK", source("src/shared/LuckMath.luau")).replace("BODY", source("src/client/Flight/BodyPose.luau")).replace("TAKES", source("src/client/Pets/RevealWorlds/Takes.luau")))
    print(out[-1500:])
    sys.exit("REVEAL UNIT PASS" not in out)
