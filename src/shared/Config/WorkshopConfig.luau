--!strict
-- WorkshopConfig (Wing Workshop, docs/superpowers/specs/2026-12-19-wing-workshop-design.md): training's Wing Power buys
-- three wing stats of 16 levels each and unlocks cosmetic wing effects, whatever his wings are (no cap since 2027-01-01). Money buys the
-- Sky Tree; nothing here pays money, luck or pets.

export type StatValue = { Scale: number?, StaminaPct: number?, SpeedPct: number?, GlideSeconds: number? }

local WingsConfig = require(script.Parent:WaitForChild("WingsConfig")) :: any

local WorkshopConfig = {}

WorkshopConfig.Stats = { "WingSize", "TopSpeed", "Glide" }
WorkshopConfig.MaxLevel = 16
-- One level is the next level of all three stats, which stay apart in the save and in the flight. Nobody buys it (2027-01-01): the training
-- gives it as soon as its Wing Power is there (HubServer levelUp).

-- The wind of his training (owner, 2027-01-01: "newer sections / higher levels of the trainer give better rewards like the treadmill and trainers in
-- other games"): the one of the best section he has landed in, for nothing and at once. It multiplies all the Wing Power the training pays.
WorkshopConfig.Winds = {
	{ Name = "Breeze", Mult = 1 }, { Name = "Gust", Mult = 3 }, { Name = "Updraft", Mult = 10 }, { Name = "Thermal", Mult = 30 },
	{ Name = "Crosswind", Mult = 100 }, { Name = "Gale", Mult = 300 }, { Name = "Squall", Mult = 1e3 }, { Name = "Jet Stream", Mult = 3e3 },
	{ Name = "Cyclone", Mult = 1e4 }, { Name = "Tempest", Mult = 3e4 }, { Name = "Monsoon", Mult = 1e5 }, { Name = "Typhoon", Mult = 3e5 },
	{ Name = "Hurricane", Mult = 1e6 }, { Name = "Solar Wind", Mult = 3e6 }, { Name = "Star Wind", Mult = 1e7 }, { Name = "First Wind", Mult = 3e7 },
}
-- his wind and its number; bestZone 0 = he has not landed yet
function WorkshopConfig.WindOf(bestZone: number): ({ Name: string, Mult: number }, number)
	local n = math.clamp(math.floor(bestZone), 1, #WorkshopConfig.Winds)
	return WorkshopConfig.Winds[n], n
end

-- a landing pays so many seconds of standing in the training, without passes: flying does not train for him (ZonesConfig had it per stud)
WorkshopConfig.LANDING_SECONDS = 20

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

-- Wing Power of the next level, all three stats together: TrainMinutes(n) of training with wings n and the wind of section n - 1, at three times
-- what standing there pays (a player who flaps some of the time; ShopConfig.TrainCeiling is six). So every level he trains ahead of his wings and
-- his wind takes about 4.4 times as long: that keeps the sections in their order, no lock does. 2027-01-01 (owner: "Make the training requirements to reach each
-- section higher too. I literally skipped the first 2 from just trianing for 2 min"): 0.6 minutes for the first, 1.2 for the second, 2.5 for the third (or
-- the 16x pass leaps over section 2 and 3). 2027-01-02, with the longer sections (tools/pace.py TARGET): 7 minutes at section 10, 8.6 for the last.
function WorkshopConfig.TrainMinutes(level: number): number
	return if level < 3 then 0.6 * level else 1 + 0.6 * math.min(level, 10) + 0.4 * math.max(level - 12, 0)
end
function WorkshopConfig.Cost(nextLevel: number): number
	local n = math.clamp(math.floor(nextLevel), 1, WorkshopConfig.MaxLevel)
	local raw = WorkshopConfig.TrainMinutes(n) * 60 * 3 * WingsConfig.List[n].WingPowerMult * WorkshopConfig.WindOf(n - 1).Mult
	local round = 10 ^ math.floor(math.log10(raw) - 1)
	return math.floor(raw / round + 0.5) * round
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

-- all three levels together: what opens the effects and the looks
function WorkshopConfig.Total(levels: { [string]: number }): number
	local total = 0
	for _, stat in WorkshopConfig.Stats do
		total += levels[stat]
	end
	return total
end

-- the look of a pen's Workshop: the last of `stages` (WorldConfig.Train.Stages) whose At the owner's levels reach
function WorkshopConfig.Stage(levels: { [string]: number }, stages: { any }): number
	local total, k = WorkshopConfig.Total(levels), 1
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
