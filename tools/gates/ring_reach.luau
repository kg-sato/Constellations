-- Day 5 check for the wider flight window: is each ring still reachable from the one before it, at the wing speed its
-- section is tuned for? Compares the live SpawnPlan / steering numbers with the Day 4 ones over 300 seeds.
-- Reach in the time between two rings = sideways speed x time + hit radius (the player only has to touch the ring).
local RS = game:GetService("ReplicatedStorage")
local SpawnPlan = require(RS.Shared.SpawnPlan)
local ZonesConfig = require(RS.Config.ZonesConfig)
local CorridorMath = require(RS.Shared.CorridorMath)

local function stats(label, build, steerK, steerLo, steerHi, upK, ringR, pickR)
	local rings, ringOk, picks, pickOk, sumDx, maxOx = 0, 0, 0, 0, 0, 0
	for seed = 1, 300 do
		local items = build(seed)
		local lastRing, lastPick = nil, nil
		for _, it in items do
			local zone = ZonesConfig.List[it.ZoneId]
			local speed = zone.RefSpeed
			local steer = math.clamp(speed * steerK, steerLo, steerHi)
			if it.Kind == "Ring" then
				if lastRing then
					local dt = (it.S - lastRing.S) / speed
					rings += 1
					sumDx += math.abs(it.Ox - lastRing.Ox)
					if math.abs(it.Ox - lastRing.Ox) <= steer * dt + ringR and math.abs(it.Oy - lastRing.Oy) <= steer * upK * dt + ringR then
						ringOk += 1
					end
				end
				maxOx = math.max(maxOx, math.abs(it.Ox))
				lastRing = it
			elseif it.Kind == "Pickup" then
				if lastPick and lastPick.ZoneId == it.ZoneId then
					local dt = (it.S - lastPick.S) / speed
					picks += 1
					if math.abs(it.Ox - lastPick.Ox) <= steer * dt + pickR and math.abs(it.Oy - lastPick.Oy) <= steer * upK * dt + pickR then
						pickOk += 1
					end
				end
				lastPick = it
			end
		end
	end
	return string.format("%s: ring-to-ring reachable %.1f%% (%d pairs, mean sideways step %.1f, widest ring %.1f) | pickup-to-pickup reachable %.1f%% (%d pairs)",
		label, 100 * ringOk / rings, rings, sumDx / rings, maxOx, 100 * pickOk / picks, picks)
end

-- the Day 4 generator, same random stream, with the Day 4 numbers (window 130 x 70, steps 18 / 10, radii 10 / 7)
local function oldBuild(seed)
	local rng = Random.new(seed)
	local items = {}
	local MAX_OX, MAX_OY = 65 * 0.55, 35 * 0.55
	local ox, oy, s = 0, 0, SpawnPlan.FIRST_RING_S
	while s < CorridorMath.LENGTH - 20 do
		local zoneId = ZonesConfig.ZoneAt(s)
		local zone = ZonesConfig.List[zoneId]
		ox = math.clamp(ox + rng:NextNumber(-18, 18), -MAX_OX, MAX_OX)
		oy = math.clamp(oy + rng:NextNumber(-10, 10), -MAX_OY, MAX_OY)
		table.insert(items, { Kind = "Ring", S = s, Ox = ox, Oy = oy, ZoneId = zoneId })
		s += SpawnPlan.RING_SPACING * zone.RingGapMult * rng:NextNumber(0.85, 1.25)
	end
	for _, zone in ZonesConfig.List do
		local each = zone.Pickups or SpawnPlan.PICKUPS_PER_ZONE
		for k = 1, each do
			local frac = 0.3 + ((k - 0.5) / each) * 0.55 + rng:NextNumber(-0.08, 0.08) * SpawnPlan.PICKUPS_PER_ZONE / each
			table.insert(items, { Kind = "Pickup", S = zone.StartS + (zone.EndS - zone.StartS) * frac, Ox = rng:NextNumber(-MAX_OX, MAX_OX), Oy = rng:NextNumber(-MAX_OY, MAX_OY), ZoneId = zone.Id })
		end
	end
	return items
end

local function newBuild(seed)
	local list = SpawnPlan.Build(seed)
	return list
end

return stats("Day 4 (130 x 70)", oldBuild, 0.45, 35, 110, 0.8, 10, 7) .. "\n"
	.. stats(string.format("Day 5 (%d x %d)", CorridorMath.HALF_WIDTH * 2, CorridorMath.HALF_HEIGHT * 2), newBuild, 0.6, 46, 146, 0.7, SpawnPlan.RING_RADIUS, SpawnPlan.PICKUP_RADIUS)
