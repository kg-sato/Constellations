--!strict
-- SpawnPlan (FROZEN CONTRACT, Wave 0): deterministic layout of a run's Star Rings and Pickups from the server's
-- pickupSeed, plus the static Storm Clouds. Server (claim validation) and client (visuals, swept-sphere hits) call the
-- same functions, so ids and positions always agree. Positions: CorridorMath.worldPos(item.S, item.Ox, item.Oy).
local Config = script.Parent.Parent:WaitForChild("Config")
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local CorridorMath = require(script.Parent:WaitForChild("CorridorMath"))

export type Kind = "Ring" | "Pickup" | "Cloud"
export type Item = {
	Id: string, -- "R<n>" ring, "P<n>" pickup, "C<n>" cloud, "F<section>L<k>" / "F<section>R<k>" a fork's luck / money lane
	Kind: Kind,
	S: number,
	Ox: number,
	Oy: number,
	Radius: number, -- swept-sphere radius (CorridorMath.didCrossSphere)
	ZoneId: number,
	Effect: string?, -- pickups: "Stardust" | "RunLuck" (ZonesConfig zone.Pickup.Effect)
	Amount: number?,
	PickupKey: string?, -- ZonesConfig zone.Pickup.Id (model name: Assets.CorridorProps.Pickup_<PickupKey>)
	Fork: boolean?, -- a fork's pickup (below)
}

local SpawnPlan = {}

-- 2026-12-22 (owner: "Make sure that as top speed upgrades increases, its still playable for the average child"): what the
-- wind of fast wings does. Rings near his way swing in to him (less while nobody steers, FlightAim.Pull), from the second pair on (the third
-- until 2027-01-01: a child had 55 rings of 100 with the fifth) and up to RING_SWING studs at tier 12's, and from WIND_SPEED (tier 7) on the storm clouds before him are blown apart and cost nothing. FlightServer asks with
-- the speed it gave the run itself, so it never takes the client's word. tools/flight_reach.py shows what it is worth.
SpawnPlan.WIND_SPEED = 280
local SWING_FROM, SWING_FULL, RING_SWING = 60, 490, 14
function SpawnPlan.Swing(speed: number): number
	return RING_SWING * math.clamp((speed - SWING_FROM) / (SWING_FULL - SWING_FROM), 0, 1)
end

-- the radius a touch is tested against: a ring's rim counts (RING_EDGE) and what it swings in at this run's speed; every
-- other item is its own radius
function SpawnPlan.HitRadius(item: { Kind: string, Radius: number }, speed: number?): number
	return if item.Kind == "Ring" then item.Radius + SpawnPlan.RING_EDGE + SpawnPlan.Swing(speed or 0) else item.Radius
end

-- Day 5 wider window: rings and pickups spread over 1.54x the width, the steering speed and the ring walk's steps grew
-- 1.33x with them, and the hit radii grew 1.2x, so a ring or a pickup is as easy to reach and to hit as before.
SpawnPlan.RING_RADIUS = 12 -- 10 until Day 5
-- Day 18 (owner: "even if the players only touch the edge of the ring for the boost, it registers"): a ring counts when
-- the body or the root of a wing touches its rim, not only when the middle of the body passes through the hole. The
-- hit sphere is the drawn ring (RING_RADIUS) plus this; the server allows the same on top of its own slack.
SpawnPlan.RING_EDGE = 6
SpawnPlan.PICKUP_RADIUS = 8.5 -- 7 until Day 5
SpawnPlan.CLOUD_RADIUS = 11
SpawnPlan.RING_SPACING = 55 -- studs between rings (x zone RingGapMult, jittered 0.85..1.25)
SpawnPlan.FIRST_RING_S = 45
SpawnPlan.PICKUPS_PER_ZONE = 3 -- Day 3: 2 -> 3 with the 1.5x sections (same pace per stud; amounts x 2/3 in ZonesConfig)
SpawnPlan.STATIC_CLOUD_SEED = 2700
SpawnPlan.MAX_OX = CorridorMath.HALF_WIDTH * 0.55
SpawnPlan.MAX_OY = CorridorMath.HALF_HEIGHT * 0.55

-- The luck of a run out of its hoops (owner, 2027-01-01: "to encourage players trying to do well and go through the hoops in the minigame make
-- it so that it gives luck multipliers for the run instead of money"). A hoop counts RingPoints: one, and a quarter more for every one
-- taken right before it, up to two from the fifth in a row on. RingLuck(points, total): x1 with none, x2.5 for about a third of the hoops on his way,
-- x4 for half of them here and there, x10 for (nearly) all. FlightServer counts; AUTO_LUCK = the most the autopilot of the pass gets.
SpawnPlan.RING_LUCK, SpawnPlan.AUTO_LUCK = 10, 3
function SpawnPlan.RingPoints(streak: number): number
	return 1 + 0.25 * (math.clamp(streak, 1, 5) - 1)
end
function SpawnPlan.RingLuck(points: number, total: number): number
	local all = 0
	for k = 1, math.min(total, 5) do
		all += SpawnPlan.RingPoints(k)
	end
	all += 2 * math.max(total - 5, 0)
	return 1 + (SpawnPlan.RING_LUCK - 1) * math.clamp(points / math.max(0.95 * all, 1), 0, 1)
end
-- the hoops of a run between two places of the corridor
function SpawnPlan.RingsOn(seed: number, from: number, to: number): number
	local n = 0
	for _, it in (SpawnPlan.Build(seed)) do
		n += if it.Kind == "Ring" and it.S > from and it.S <= to then 1 else 0
	end
	return n
end
-- A fork: from section FORK_FROM on, a little behind each gate, the rings make way for two lanes too far apart to have both:
-- luck on the left (the Prism Stars of section 2), money on the right (the Golden Feathers of section 1). A feather there pays
-- at least FORK_PEN_SECONDS of his pen.
SpawnPlan.FORK_FROM, SpawnPlan.FORK_EACH, SpawnPlan.FORK_PEN_SECONDS = 4, 3, 3
local FORK_CLEAR, FORK_AT, FORK_GAP = { 0.05, 0.29 }, 0.14, 0.05 -- shares of the section: without rings, the first pair, between pairs
local function inFork(zone: any, s: number): boolean
	local u = (s - zone.StartS) / (zone.EndS - zone.StartS)
	return zone.Id >= SpawnPlan.FORK_FROM and u > FORK_CLEAR[1] and u < FORK_CLEAR[2]
end

-- a Stardust pickup pays its whole part now and carries the fraction to the next one, so a run pays floor(sum) like
-- Day 2 (the x 2/3 amounts are not whole: three 16.67 feathers pay 16 + 17 + 17 = 50, not 3 x 16 = 48)
function SpawnPlan.payPickup(raw: number, carry: number): (number, number)
	local total = raw + carry
	local whole = math.floor(total + 1e-6)
	return whole, math.max(0, total - whole)
end

type Plan = { list: { Item }, byId: { [string]: Item } }
local cache: { [number]: Plan } = {}
local cacheOrder: { number } = {}

local function index(list: { Item }): Plan
	local byId = {}
	for _, it in list do
		byId[it.Id] = it
	end
	return { list = list, byId = byId }
end

-- Rings + pickups of one run. Cached (last 64 seeds).
function SpawnPlan.Build(seed: number): ({ Item }, { [string]: Item })
	local key = math.floor(math.abs(seed)) % 2147483647
	local hit = cache[key]
	if hit then
		return hit.list, hit.byId
	end
	local rng = Random.new(key)
	local items: { Item } = {}
	-- Star Rings: a gentle random walk so each ring is reachable from the last. It begins beside the middle: a first flight that nobody steers must not have
	-- half of its few rings (tools/gates/flight_aim.luau)
	local ox, oy = (rng:NextInteger(0, 1) * 2 - 1) * 20, 0
	local s = SpawnPlan.FIRST_RING_S
	local n = 0
	while s < CorridorMath.LENGTH - 20 do
		local zoneId = ZonesConfig.ZoneAt(s)
		local zone = ZonesConfig.List[zoneId]
		ox = math.clamp(ox + rng:NextNumber(-24, 24), -SpawnPlan.MAX_OX, SpawnPlan.MAX_OX)
		oy = math.clamp(oy + rng:NextNumber(-12, 12), -SpawnPlan.MAX_OY, SpawnPlan.MAX_OY)
		if not inFork(zone, s) then
			n += 1
			table.insert(items, { Id = "R" .. n, Kind = "Ring", S = s, Ox = ox, Oy = oy, Radius = SpawnPlan.RING_RADIUS, ZoneId = zoneId })
		end
		s += SpawnPlan.RING_SPACING * zone.RingGapMult * rng:NextNumber(0.85, 1.25)
	end
	-- Pickups: PICKUPS_PER_ZONE per section (a longer one has more of them, each worth less), between 30% and 85% of the section.
	local p = 0
	for _, zone in ZonesConfig.List do
		local each = zone.Pickups or SpawnPlan.PICKUPS_PER_ZONE
		for k = 1, each do
			p += 1
			local frac = 0.3 + ((k - 0.5) / each) * 0.55 + rng:NextNumber(-0.08, 0.08) * SpawnPlan.PICKUPS_PER_ZONE / each
			table.insert(items, {
				Id = "P" .. p, Kind = "Pickup", S = zone.StartS + (zone.EndS - zone.StartS) * frac,
				-- 0.85 of the ring band: the pickups' sideways spread grew 1.31x, in step with the 1.33x steering
				Ox = rng:NextNumber(-SpawnPlan.MAX_OX, SpawnPlan.MAX_OX) * 0.85, Oy = rng:NextNumber(-SpawnPlan.MAX_OY, SpawnPlan.MAX_OY),
				Radius = SpawnPlan.PICKUP_RADIUS, ZoneId = zone.Id, Effect = zone.Pickup.Effect,
				Amount = zone.Pickup.Amount * SpawnPlan.PICKUPS_PER_ZONE / each,
				PickupKey = zone.Pickup.Id,
			})
		end
	end
	for z = SpawnPlan.FORK_FROM, #ZonesConfig.List do
		local zone, before = ZonesConfig.List[z], ZonesConfig.List[z - 1]
		local lane = { L = if zone.Pickup.Effect == "RunLuck" then zone else before, R = if zone.Pickup.Effect == "RunLuck" then before else zone }
		local y = rng:NextNumber(-0.5, 0.5) * SpawnPlan.MAX_OY
		for side, from in lane do
			for k = 1, SpawnPlan.FORK_EACH do
				table.insert(items, {
					Id = "F" .. z .. side .. k, Kind = "Pickup", S = zone.StartS + (zone.EndS - zone.StartS) * (FORK_AT + FORK_GAP * (k - 1)),
					Ox = (if side == "L" then -0.7 else 0.7) * SpawnPlan.MAX_OX, Oy = y, Radius = SpawnPlan.PICKUP_RADIUS, ZoneId = z,
					Effect = from.Pickup.Effect, Amount = from.Pickup.Amount / 2,
					PickupKey = ZonesConfig.List[if side == "L" then 2 else 1].Pickup.Id, Fork = true,
				})
			end
		end
	end
	local plan = index(items)
	cache[key] = plan
	table.insert(cacheOrder, key)
	if #cacheOrder > 64 then
		cache[table.remove(cacheOrder, 1) :: number] = nil
	end
	return plan.list, plan.byId
end

function SpawnPlan.Find(seed: number, id: string): Item?
	local _, byId = SpawnPlan.Build(seed)
	return byId[id]
end

-- Static Storm Clouds (same every run and every server): ZonesConfig zone.StormClouds per section, never in the first
-- 15% of a section. WorldBuilder places the visuals (Workspace.SkyCorridor.StormClouds.<Id>); clients test hits.
local staticClouds: { Item }? = nil
function SpawnPlan.StormClouds(): { Item }
	if staticClouds then
		return staticClouds
	end
	local rng = Random.new(SpawnPlan.STATIC_CLOUD_SEED)
	local list: { Item } = {}
	local n = 0
	for _, zone in ZonesConfig.List do
		local len = zone.EndS - zone.StartS
		for k = 1, zone.StormClouds do
			n += 1
			local frac = 0.15 + 0.8 * ((k - 0.5) / zone.StormClouds) + rng:NextNumber(-0.04, 0.04)
			table.insert(list, {
				Id = "C" .. n, Kind = "Cloud", S = zone.StartS + len * frac,
				Ox = rng:NextNumber(-CorridorMath.HALF_WIDTH * 0.7, CorridorMath.HALF_WIDTH * 0.7),
				Oy = rng:NextNumber(-CorridorMath.HALF_HEIGHT * 0.6, CorridorMath.HALF_HEIGHT * 0.6),
				Radius = SpawnPlan.CLOUD_RADIUS, ZoneId = zone.Id,
			})
		end
	end
	staticClouds = list
	return list
end

return SpawnPlan
