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

-- Wing Power price of a stat's next level.
-- shortcut: one placeholder curve for all three stats, not fitted to Wing Power income; replace it with the costs the
-- Wing Workshop cost sim (tools/playtest_sim.py) fits.
function WorkshopConfig.Cost(stat: string, nextLevel: number): number
	return 100 * 4 ^ (nextLevel - 1)
end

-- cosmetic effects, unlocked by the total of all three stats' levels (0-36); the player can switch each off
WorkshopConfig.Effects = {
	{ Id = "FeatherTrail", At = 3 },
	{ Id = "FlapBurst", At = 9 },
	{ Id = "WingAura", At = 18 },
	{ Id = "HaloWake", At = 27 },
	{ Id = "MythicPlumage", At = 36 },
}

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
