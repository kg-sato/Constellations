--!strict
-- WorkshopConfig (Wing Workshop, docs/superpowers/specs/2026-12-19-wing-workshop-design.md): training's Wing Power buys
-- three wing stats of 12 levels each and unlocks cosmetic wing effects. A stat's level cap is the equipped wing tier, so
-- buying a wing tier opens the next level of all three. Money buys the Sky Tree; nothing here pays money, luck or pets.

export type StatValue = { Scale: number?, StaminaPct: number?, SpeedPct: number?, GlideSeconds: number? }

local WorkshopConfig = {}

WorkshopConfig.Stats = { "WingSize", "TopSpeed", "Glide" }
WorkshopConfig.MaxLevel = 12

function WorkshopConfig.Cap(wingTier: number): number
	return math.clamp(math.floor(wingTier), 1, WorkshopConfig.MaxLevel)
end

-- Linear to the level-12 values: +2.5 % wing scale and +1.67 % stamina, +1.67 % top speed (added to SpeedPct), +0.25 s
-- of glide-out a level.
function WorkshopConfig.Value(stat: string, level: number): StatValue
	local k = math.clamp(level, 0, WorkshopConfig.MaxLevel) / WorkshopConfig.MaxLevel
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
-- an average player earns on wing tier n (fitted by `python tools/playtest_sim.py 60 30 --workshop`, qa/workshop_sim.md)
local COSTS = { 130, 1100, 6300, 45000, 370000, 570000, 1.8e6, 4.6e6, 7.8e6, 13e6, 18e6, 28e6 }

function WorkshopConfig.Cost(stat: string, nextLevel: number): number
	return COSTS[math.clamp(math.floor(nextLevel), 1, WorkshopConfig.MaxLevel)]
end

-- cosmetic effects, unlocked by the total of all three stats' levels (0-36); the player can switch each off. Name and
-- Short are what the Workshop screen shows.
WorkshopConfig.Effects = {
	{ Id = "FeatherTrail", At = 3, Name = "Feather Trail", Short = "TRAIL" },
	{ Id = "FlapBurst", At = 9, Name = "Flap Burst", Short = "BURST" },
	{ Id = "WingAura", At = 18, Name = "Wing Aura", Short = "AURA" },
	{ Id = "HaloWake", At = 27, Name = "Halo Wake", Short = "HALO" },
	{ Id = "MythicPlumage", At = 36, Name = "Mythic Plumage", Short = "PLUMAGE" },
}

-- What a player reads: each stat's name and a level's value ("×1.10" wings, "+6.7 %" speed, "0.75 s" glide), one source
-- for the Workshop screen, the upgrade film, the training screen and the toast.
WorkshopConfig.Names = { WingSize = "Wing Size", TopSpeed = "Top Speed", Glide = "Glide" }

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

-- a player's levels from their Workshop attribute ("size,speed,glide", ProfileManager), each 0-12
function WorkshopConfig.Levels(attr: any): { [string]: number }
	local parts, out = string.split(tostring(attr or ""), ","), {}
	for i, stat in WorkshopConfig.Stats do
		out[stat] = math.clamp(math.floor(tonumber(parts[i]) or 0), 0, WorkshopConfig.MaxLevel)
	end
	return out
end

-- the look of a pen's Workshop: the last of `stages` (WorldConfig.Train.Stages) whose At the owner's levels reach, each stat
-- counted to the cap of the equipped tier, as the effects count them (Flight/WorkshopFx)
function WorkshopConfig.Stage(levels: { [string]: number }, wingTier: number, stages: { any }): number
	local cap, total, k = WorkshopConfig.Cap(wingTier), 0, 1
	for _, stat in WorkshopConfig.Stats do
		total += math.min(levels[stat], cap)
	end
	for i, st in stages do
		if total >= st.At then
			k = i
		end
	end
	return k
end

-- the cheapest level the equipped tier still allows (the training NEXT bar and the station sign): stat, level, Wing
-- Power price, or nil when every stat is at its cap
function WorkshopConfig.Next(levels: { [string]: number }, wingTier: number): (string?, number?, number?)
	local cap = WorkshopConfig.Cap(wingTier)
	local stat, cost = nil, math.huge
	for _, s in WorkshopConfig.Stats do
		if levels[s] < cap and WorkshopConfig.Cost(s, levels[s] + 1) < cost then
			stat, cost = s, WorkshopConfig.Cost(s, levels[s] + 1)
		end
	end
	if not stat then
		return nil, nil, nil
	end
	return stat, levels[stat] + 1, cost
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
