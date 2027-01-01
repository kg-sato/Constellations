"""What Boreas' visits bring (docs/FROSTFALL.md): many good visits of five minutes, each with five flights of a player in this section, the pets of
his offers rolled and won by the game's own rules, every frosty one traded in (Shared/FrostTrade), and the free gift. Then what a week of two visits
a day comes to, and how often each reward could be bought with it. Without Studio, a few seconds.
    python tools/frost_sim.py [luck]      luck = what the odds are rolled with, his own and the hoops' together (default: see LUCK)"""
import json
import sys

import econ_local

LUCK = {2: 18, 8: 240, 16: 2900}  # by section: an average player's luck in a flight with half the hoops (the medians of tools/pace.py --odds)
CODE = """
local RS = game:GetService("ReplicatedStorage")
local Events, Pets, Luck, Frost = require(RS.Config.EventsConfig), require(RS.Config.PetsConfig), require(RS.Shared.LuckMath), require(RS.Shared.FrostTrade)
local z, luck, N, rng = %d, %g, 4000, Random.new(7)
local base = Luck.GetZoneTable(z, luck)
local TIER = {}
for r, d in Pets.Rarities do TIER[r] = d.Tier end
local visits, pets, money, all = 0, 0, 0, {}
for i = 1, N do
	local flakes = Events.Frost.Gift
	for _ = 1, 5 do
		local o = {}
		for k = 1, 3 do local r = Luck.Roll(base, rng) o[k] = { r = r, tier = TIER[r.rarity], by = rng:NextNumber() } end
		table.sort(o, function(a, b) if a.tier ~= b.tier then return a.tier > b.tier end return a.by < b.by end)
		if rng:NextNumber() >= Pets.Rescue.Best then o[1], o[2] = o[2], o[1] end -- PetGachaServer.DrawOrder
		if rng:NextNumber() < Pets.Rescue.Low then o[1] = o[3] end
		local pet = { SpeciesId = o[1].r.speciesId, SizeTier = Luck.RollSize(rng), MutMod = Luck.RollMutation(rng, "Frost", z), Zone = z }
		if Events.Frost.Trade.Look[pet.MutMod] then
			local f, m = Frost.Worth(pet, 1, 1)
			flakes, money, pets = flakes + f, money + m, pets + 1
		end
	end
	all[i] = flakes
	visits += flakes
end
table.sort(all)
local mean = visits / N
return "SIM " .. game:GetService("HttpService"):JSONEncode({ z = z, luck = luck, pets = pets / N, mean = mean, mid = all[N // 2], low = all[N // 10], high = all[N * 9 // 10], money = money / N, rewards = Events.Frost.Rewards })
"""

if __name__ == "__main__":
    runs = econ_local.many([CODE % (z, float(sys.argv[1]) if sys.argv[1:] else k) for z, k in LUCK.items()])
    got = [json.loads(r.split("SIM ", 1)[1]) for r in runs]
    print("section | luck | frosty pets a visit | Snowflakes a visit: middle (1 in 10 under .. 1 in 10 over), mean | money a visit | a week of 14 visits")
    for g in got:
        print(f"{g['z']:>7} | x{g['luck']:g} | {g['pets']:.1f} | {g['mid']:.0f} ({g['low']:.0f} .. {g['high']:.0f}), {g['mean']:.0f} | {g['money']:.3g} | {14 * g['mean']:,.0f}")
    print("\nreward | price | good visits for it, by section")
    for i, r in enumerate(got[0]["rewards"]):
        print(f"{r['Name']} | {r['Price']:,} | " + " / ".join(f"{r['Price'] / g['mean']:.1f}" for g in got))
