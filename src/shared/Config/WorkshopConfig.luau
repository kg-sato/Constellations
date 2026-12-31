--!strict
-- WorkshopConfig (Wing Workshop, docs/superpowers/specs/2026-12-19-wing-workshop-design.md): training's Wing Power buys
-- three wing stats of 16 levels each and unlocks cosmetic wing effects. A stat's level cap is the equipped wing tier, so
-- buying a wing tier opens the next level of all three. Money buys the Sky Tree; nothing here pays money, luck or pets.

export type StatValue = { Scale: number?, StaminaPct: number?, SpeedPct: number?, GlideSeconds: number? }

local WorkshopConfig = {}

WorkshopConfig.Stats = { "WingSize", "TopSpeed", "Glide" }
WorkshopConfig.MaxLevel = 16 -- one a wing tier
-- What a player buys (owner, 2026-12-29: "upgrade is more streamlined so give players less options to diverge"): one upgrade, his wings. A level
-- of it is the next level of all three stats, which stay apart in the save and in the flight.
WorkshopConfig.Offers = { "Wings" }

function WorkshopConfig.Cap(wingTier: number): number
	return math.clamp(math.floor(wingTier), 1, WorkshopConfig.MaxLevel)
end

-- The same step at every level: +2.5 % wing scale and +1.67 % stamina, +1.67 % top speed (added to SpeedPct), +0.25 s
-- of glide-out.
function WorkshopConfig.Value(stat: string, level: number): StatValue
	local k = math.clamp(level, 0, WorkshopConfig.MaxLevel) / 12
	if stat == "WingSize" then
		return { Scale = 1 + 0.30 * k, StaminaPct = 20 * k }
	elseif stat == "TopSpeed" then
		return { SpeedPct = 20 * k }
	elseif stat == "Glide" then
		return { GlideSeconds = 3 * k }
	end
	return {}
end

-- Wing Power price of a stat's next level, the same for all three stats: level n costs about 3 minutes of the Wing Power
-- an average player earns on wing tier n (fitted by `python tools/playtest_sim.py 60 30 --workshop`, qa/workshop_sim.md); 4 to 11
-- cheaper since 2026-12-26: every pair of wings needs about half of its levels to reach its section (WingsConfig); 2 to 5 since 2026-12-29,
-- when the three stats became one upgrade: a level comes later, but as a whole (tools/pace.py)
local COSTS = { 130, 500, 2500, 12000, 55000, 220000, 600000, 1.2e6, 4e6, 12e6, 45e6, 300e6, 450e6, 650e6, 900e6, 1.3e9 }

function WorkshopConfig.Cost(stat: string, nextLevel: number): number
	return COSTS[math.clamp(math.floor(nextLevel), 1, WorkshopConfig.MaxLevel)]
end
-- the price of the wings' next level: all three stats up to it. Who had some of them before 2026-12-29 pays only for the others
function WorkshopConfig.WingsCost(levels: { [string]: number }, nextLevel: number): number
	local sum = 0
	for _, stat in WorkshopConfig.Stats do
		sum += if (levels[stat] or 0) < nextLevel then WorkshopConfig.Cost(stat, nextLevel) else 0
	end
	return sum
end

-- cosmetic effects, unlocked by the total of all three stats' levels (0-48); the player can switch each off in the Settings,
-- which show Name and Hint.
WorkshopConfig.Effects = {
	{ Id = "FeatherTrail", At = 3, Name = "Feather Trail", Hint = "A trail when you fly" },
	{ Id = "FlapBurst", At = 9, Name = "Flap Burst", Hint = "A puff on each flap" },
	{ Id = "WingAura", At = 18, Name = "Wing Aura", Hint = "Your wings glow" },
	{ Id = "HaloWake", At = 27, Name = "Halo Wake", Hint = "Star Rings leave a halo" },
	{ Id = "MythicPlumage", At = 36, Name = "Mythic Plumage", Hint = "Shining wing edges" },
}

-- What a player reads: each stat's name and a level's value ("×1.10" wings, "+6.7 %" speed, "0.75 s" glide), one source
-- for the training's cards, gates and popups and for the upgrade film.
WorkshopConfig.Names = { WingSize = "Wing Size", TopSpeed = "Top Speed", Glide = "Glide", Wings = "Fly Farther" } -- Wings = the one that is sold (2026-12-31: "Wings" is what the Wing Shop sells)

function WorkshopConfig.Shown(stat: string, level: number): string
	local v = WorkshopConfig.Value(stat, level)
	if v.Scale then
		return "\u{D7}" .. (string.gsub(string.format("%.3f", v.Scale), "0$", "")) -- ×1.075, ×1.10
	elseif v.SpeedPct then
		return string.format("+%.1f %%", v.SpeedPct)
	elseif v.GlideSeconds then
		return string.format("%.2f s", v.GlideSeconds)
	end
	return ""
end

-- a player's levels from their Workshop attribute ("size,speed,glide", ProfileManager), each 0-16; Wings = the level all three have
function WorkshopConfig.Levels(attr: any): { [string]: number }
	local parts, out = string.split(tostring(attr or ""), ","), {}
	for i, stat in WorkshopConfig.Stats do
		out[stat] = math.clamp(math.floor(tonumber(parts[i]) or 0), 0, WorkshopConfig.MaxLevel)
	end
	out.Wings = math.min(out.WingSize, out.TopSpeed, out.Glide)
	return out
end

-- all three levels together, each counted to the cap of the equipped tier: what opens the effects and the looks
function WorkshopConfig.Total(levels: { [string]: number }, wingTier: number): number
	local cap, total = WorkshopConfig.Cap(wingTier), 0
	for _, stat in WorkshopConfig.Stats do
		total += math.min(levels[stat], cap)
	end
	return total
end

-- the look of a pen's Workshop: the last of `stages` (WorldConfig.Train.Stages) whose At the owner's levels reach
function WorkshopConfig.Stage(levels: { [string]: number }, wingTier: number, stages: { any }): number
	local total, k = WorkshopConfig.Total(levels, wingTier), 1
	for i, st in stages do
		if total >= st.At then
			k = i
		end
	end
	return k
end

function WorkshopConfig.Unlocked(totalLevels: number): { string }
	local ids = {}
	for _, e in WorkshopConfig.Effects do
		if totalLevels >= e.At then
			table.insert(ids, e.Id)
		end
	end
	return ids
end

return WorkshopConfig
