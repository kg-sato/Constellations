--!strict
-- LuckMath (FROZEN CONTRACT, Wave 0): single source for odds, luck, size/mutation rolls, flight reach and
-- pedestal income. Server rolls and every client readout use the SAME tables (GDD 6D.2; the "Odds" modal was removed on Day 18).
local Config = script.Parent.Parent:WaitForChild("Config")
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig")) -- Day 3: corridor length for FlightBudget
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig")) -- Wing Workshop levels in FlightBudget

local LuckMath = {}

export type Rate = { speciesId: string, rarity: string, chance: number }

LuckMath.LUCK_CAP = EventsConfig.LuckCap
local ORDER = PetsConfig.RarityOrder

-- The one luck number (owner, 2026-12-27: "make a system similar to throw food for animals where its like 2x, 4x, 5x"; 2027-01-01: the number
-- he reads is the number that counts): every boost is a times number and all of them multiply. ProfileManager.RecomputeLuck names them.
function LuckMath.EffectiveLuck(times: { [string]: number }): number
	local total = 1
	for _, x in times do
		if type(x) == "number" and x > 1 and x < math.huge then
			total *= x
		end
	end
	return math.min(total, LuckMath.LUCK_CAP)
end

-- section rewards with luck: each one adds 1 to their times number. sum = the profile's LuckAddBonus; what is more than all of them together
-- (only AdminServer gives it) counts as it is
function LuckMath.MilestoneX(sum: number): number
	local x = 1
	for _, zone in ZonesConfig.List do
		local add = zone.Breakthrough and zone.Breakthrough.LuckAdd
		if add and sum >= add - 1e-6 then
			x += 1
			sum -= add
		end
	end
	return if sum > 1e-6 then x + sum else x
end

-- Zone species: what a section can give, by rarity: its own pets first, then those of the PetsConfig.PoolBack sections before it that are
-- of one of its own rarities (owner, 2027-01-01: "make the lootpools bigger and include previous level pets to the next ones too").
local speciesCache: { [number]: { [string]: { string } } } = {}
function LuckMath.ZoneSpecies(zoneId: number): { [string]: { string } }
	local cached = speciesCache[zoneId]
	if cached then
		return cached
	end
	local out: { [string]: { string } } = {}
	for back = 0, PetsConfig.PoolBack do
		for _, p in PetsConfig.List do
			if p.Section == zoneId - back and PetsConfig.InWindow(zoneId, p.Rarity) then
				out[p.Rarity] = out[p.Rarity] or {}
				table.insert(out[p.Rarity], p.Id)
			end
		end
	end
	speciesCache[zoneId] = out
	return out
end

-- Zone pool: the first species of each rarity in ZoneSpecies (older callers and QA).
function LuckMath.ZonePool(zoneId: number): { [string]: string }
	local pool: { [string]: string } = {}
	for rarity, list in LuckMath.ZoneSpecies(zoneId) do
		pool[rarity] = list[1]
	end
	return pool
end

-- What a pet of section zoneId is at this luck (owner, 2027-01-01: luck out of the hoops "will justify realy obscene rng numbers"): a rarity that
-- shows "1 in N" comes luck x PetsConfig.SectionLuck to N, from the rarest down, each out of what the rarer ones left; the section's lowest takes
-- the rest. So while a rarity is rare, twice the luck is twice the chance, and even with much luck no pet of the section is out of reach.
-- minTier (optional) = a guarantee (a section's first landing): the rarities under it are cut out and their chance goes to the lowest
-- one that is left, so a guarantee gives what it says and nothing above it comes oftener; an empty list if nothing qualifies. Sorted by tier.
-- Chances sum to 1. In a rarity the section's own pets come oftener than the older ones (PetsConfig.PoolShare).
function LuckMath.GetZoneTable(zoneId: number, luck: number, minTier: number?): { Rate }
	local z = math.clamp(zoneId, 1, #ZonesConfig.List)
	local species = LuckMath.ZoneSpecies(z)
	local have: { string } = {}
	for _, rarity in ORDER do
		if species[rarity] then
			table.insert(have, rarity)
		end
	end
	local all = (if luck == luck then math.clamp(luck, 1, 1e15) else 1) * PetsConfig.SectionLuck[z]
	local take, left = {} :: { [string]: number }, 1
	for i = #have, 1, -1 do
		local odds = all / PetsConfig.Rarities[have[i]].Shown[1]
		take[have[i]] = if i == 1 then left else left * odds / (1 + odds)
		left -= take[have[i]]
	end
	local rates: { Rate } = {}
	local cut = 0
	for _, rarity in have do
		if PetsConfig.Rarities[rarity].Tier < (minTier or 1) then
			cut += take[rarity]
			continue
		end
		local list, sum = species[rarity], 0
		local function share(id: string): number
			return PetsConfig.PoolShare ^ (z - PetsConfig.ById[id].Section)
		end
		for _, id in list do
			sum += share(id)
		end
		for _, id in list do
			table.insert(rates, { speciesId = id, rarity = rarity, chance = (take[rarity] + cut) * share(id) / sum })
		end
		cut = 0
	end
	return rates
end

-- Eggs roll from the same zone table.
LuckMath.GetEggTable = LuckMath.GetZoneTable

function LuckMath.Roll(rates: { Rate }, rng: Random): Rate
	local x = rng:NextNumber()
	local acc = 0
	for _, r in rates do
		acc += r.chance
		if x < acc then
			return r
		end
	end
	return rates[#rates]
end

function LuckMath.RollSize(rng: Random): (string, number, number)
	local x = rng:NextNumber()
	local acc = 0
	for _, k in PetsConfig.SizeOrder do
		local s = PetsConfig.Sizes[k]
		acc += s.Chance
		if x < acc then
			return k, s.Scale, s.IncomeMult
		end
	end
	return "Normal", 1, 1
end

-- what each event's modifier roll can give: its own mutation, or its Mods by their Share (Boreas has three)
local EVENT_MODS: { [string]: { { Id: string, Share: number } } } = {}
local EVENT_ROLL: { [string]: number } = {} -- how often a pet of that event has one
for _, e in EventsConfig.Major do
	EVENT_MODS[e.Id] = e.Mods or { { Id = e.Id, Share = 1 } }
	EVENT_ROLL[e.Id] = e.Roll or EventsConfig.ModifierRollChance
end

-- One of an event's modifiers, by Share.
function LuckMath.EventMod(rng: Random, event: string): string
	local mods = EVENT_MODS[event]
	local x = rng:NextNumber()
	for _, m in mods do
		x -= m.Share
		if x < 0 then
			return m.Id
		end
	end
	return mods[#mods].Id
end

-- activeEvent = EventsConfig.Major[i].Id or nil. Returns mutation id: the event mutation if it rolls, else a
-- PetsConfig.Variants recolour (likelier in later sections), else "None".
local variantSum = 0
for _, v in PetsConfig.Variants do
	variantSum += v.Chance
end
local function variantShare(section: number?): number
	return 1 + PetsConfig.VariantPerSection * (math.clamp(section or 1, 1, #ZonesConfig.List) - 1) / variantSum
end
-- a PetsConfig.Variants recolour for sure, each as often against the others as ever
function LuckMath.RollVariant(rng: Random): string
	local x = rng:NextNumber() * variantSum
	for _, v in PetsConfig.Variants do
		x -= v.Chance
		if x < 0 then
			return v.Id
		end
	end
	return PetsConfig.Variants[1].Id
end

function LuckMath.RollMutation(rng: Random, activeEvent: string?, section: number?): string
	if activeEvent and EVENT_MODS[activeEvent] and rng:NextNumber() < EVENT_ROLL[activeEvent] then
		return LuckMath.EventMod(rng, activeEvent)
	end
	local x = rng:NextNumber()
	local acc, share = 0, variantShare(section)
	for _, v in PetsConfig.Variants do
		acc += v.Chance * share
		if x < acc then
			return v.Id
		end
	end
	return "None"
end

-- Day 9: the real chance of one whole roll, for the "1 in N" on the reveal card.
function LuckMath.SizeChance(tier: string): number
	local s = PetsConfig.Sizes[tier]
	return if s then s.Chance else 0
end

-- The same two steps as RollMutation: the active event's mutation first, then the recolours from what is left.
function LuckMath.MutationChance(mut: string, activeEvent: string?, section: number?): number
	local mods = if activeEvent then EVENT_MODS[activeEvent] else nil
	local q = if activeEvent and mods then EVENT_ROLL[activeEvent] else 0
	for _, m in mods or {} do
		if m.Id == mut then
			return q * m.Share
		end
	end
	local share = variantShare(section)
	for _, v in PetsConfig.Variants do
		if v.Id == mut then
			return (1 - q) * v.Chance * share
		end
	end
	return if mut == "None" then (1 - q) * (1 - variantSum * share) else 0
end

-- Everything one pet's roll can give, each with its true chance: the species of the section, the sizes and the looks (modifiers).
-- Each of the three lists adds up to 1. For a list of the true chances (docs/parked/OddsCard.luau).
function LuckMath.Outcomes(zoneId: number, effectiveLuck: number, activeEvent: string?): ({ Rate }, { { Id: string, Chance: number } }, { { Id: string, Chance: number } })
	local sizes, looks = {}, {}
	for _, id in PetsConfig.SizeOrder do
		table.insert(sizes, { Id = id, Chance = LuckMath.SizeChance(id) })
	end
	local ids = { "None" }
	for _, v in PetsConfig.Variants do
		table.insert(ids, v.Id)
	end
	for _, m in if activeEvent then EVENT_MODS[activeEvent] or {} else {} do
		table.insert(ids, m.Id)
	end
	for _, id in ids do
		table.insert(looks, { Id = id, Chance = LuckMath.MutationChance(id, activeEvent, zoneId) })
	end
	return LuckMath.GetZoneTable(zoneId, effectiveLuck), sizes, looks
end

-- rates = the zone table the player rolls from, section = that zone. A species outside it (QA lists) uses its chance at home without luck.
function LuckMath.RollChance(rates: { Rate }, speciesId: string, sizeTier: string, mut: string, activeEvent: string?, section: number?): number
	local def = PetsConfig.ById[speciesId]
	local function of(list: { Rate }): number?
		for _, r in list do
			if r.speciesId == speciesId then
				return r.chance
			end
		end
		return nil
	end
	local p = of(rates) or (if def and not def.Exclusive then of(LuckMath.GetZoneTable(def.Section, 1)) else nil) or 0
	return p * LuckMath.SizeChance(sizeTier) * LuckMath.MutationChance(mut, activeEvent, section)
end

-- Day 16 (owner: "just say the odds are different from what they are. Its for added effect, only paid eggs need
-- correct odds"): every "1 in N" the reveal, bag, pen signs, index and banners print is a shown N, not the true one.
-- Day 17 (owner: "The default for commons should be 1in5 ... Secret should be 1in 5mil", "It should be exponential"):
-- shown N = the pet's own N, times the size's and the mutation's Shown multipliers (2.1x-19.7x), a whole number.
-- 2026-12-27 (owner: "change it so that not all rarity pets are the same odds"): a rarity's Shown range is shared out among its pets, the later
-- their section the rarer, in uneven steps, so no two pets read the same. (The night before 2027-01-01 they ended at 1 in 10 million; the owner,
-- that day, with the luck out of the hoops: "so we can revert the odds / rng numbers".)
-- pet = { Rarity or SpeciesId, SizeTier, MutMod }; without a known rarity, the true n. Rolls, saves and the RareDrop thresholds keep the true
-- N, and the Odds screen (FormatChance) keeps the true percentages: Robux luck items (VIP, potions) put pet rolls under
-- Roblox's paid random items rule. A paid egg must print true odds.
local ownN: { [string]: number } = {}
for tier, rarity in ORDER do
	local own = {}
	for _, d in PetsConfig.List do
		if d.Rarity == rarity then
			table.insert(own, d)
		end
	end
	table.sort(own, function(a, b)
		return if a.Section ~= b.Section then a.Section < b.Section else a.Id < b.Id
	end)
	local lo, hi = PetsConfig.Rarities[rarity].Shown[1], PetsConfig.Rarities[rarity].Shown[2]
	for i, d in own do
		local step = i - 1
		if i > 1 and i < #own then
			step += 0.6 * ((math.sin(127.1 * i + 311.7 * tier) * 43758.5453) % 1 - 0.5) -- repeatable, and never past its neighbour
		end
		ownN[d.Id] = math.floor(lo * (hi / lo) ^ (step / math.max(#own - 1, 1)) + 0.5)
	end
end
function LuckMath.ShownOneIn(n: number?, pet: any?): number
	local def = if type(pet) == "table" and pet.SpeciesId then PetsConfig.ById[pet.SpeciesId] else nil
	local rar = PetsConfig.Rarities[if type(pet) == "table" and pet.Rarity then pet.Rarity elseif def then def.Rarity else ""]
	if not rar then
		local v = tonumber(n) or 1
		return math.max(if v == v then v else 1, 1)
	end
	local size = PetsConfig.Sizes[if type(pet.SizeTier) == "string" then PetsConfig.SizeAlias[pet.SizeTier] or pet.SizeTier else ""]
	local mut = PetsConfig.Mutations[if type(pet.MutMod) == "string" then pet.MutMod else ""]
	local base = def and ownN[def.Id] or rar.Shown[1] -- the pets that are only sold are not in the list
	return math.floor(base * (if size then size.Shown else 1) * (if mut then mut.Shown or 1 else 1) + 0.5)
end

-- N of "1 in N": 2.1, 45, 3.21K, 133M
local ONE_IN_UNITS = { "K", "M", "B", "T", "Qa", "Qi", "Sx", "Sp", "Oc", "No", "Dc" } -- Day 18: past T, as UITheme.fmtShort
function LuckMath.FormatOneIn(n: number): string
	if n ~= n or n < 1 then
		n = 1
	end
	if n < 9.95 then
		return (string.gsub(string.format("%.1f", n), "%.0$", ""))
	elseif n < 999.5 then
		return string.format("%.0f", n)
	end
	for i, unit in ONE_IN_UNITS do
		local v = n / 1000 ^ i
		if v < 999.5 or i == #ONE_IN_UNITS then
			local s = string.format(if v < 9.995 then "%.2f" elseif v < 99.95 then "%.1f" else "%.0f", v)
			if string.find(s, ".", 1, true) then
				s = string.gsub(string.gsub(s, "0+$", ""), "%.$", "")
			end
			return s .. unit
		end
	end
	return tostring(n)
end

-- 2026-12-22 (owner: "Have a slow / count up reveal(integers only) for the 1 in x counter for the pets"): the whole number
-- with commas that a reveal counts in: 5, 2,500, 5,000,000
local MOST = 9e15 -- the last whole numbers a double holds; the rarest pet at its best is 1 in about 2,500,000,000,000,000
function LuckMath.WholeOneIn(n: number): string
	local s = string.format("%.0f", if n == n then math.clamp(math.floor(n + 0.5), 1, MOST) else 1)
	local more
	repeat
		s, more = string.gsub(s, "^(%d+)(%d%d%d)", "%1,%2")
	until more == 0
	return s
end
-- the same where there is little room (cards, lists): from ten billion on 10B, 2.5T
function LuckMath.CardOneIn(n: number): string
	return if n < 1e10 then LuckMath.WholeOneIn(n) else LuckMath.FormatOneIn(n)
end

-- that count: every number it shows and the second it comes at, and how long it all takes. A pet that is rare for its section (PetsConfig.Rung 3; owner,
-- 2027-01-01: "make the rng reveal number longer to build suspense"): thousands 5 s, millions 7 s, billions 9 s, never more than 10; one of its two lowest
-- rarities 2 to 3 s, the ones between 3 to 5 (2027-01-02). Number by number at first, then in leaps that grow and
-- shrink again, number by number once more up to a place where it seems to stop. It does that twice (a small number once): the first stop lies far below,
-- the second one close, and it is the longer one; then it races on and lands on n
local COUNT = { { 1.9, 0.06, 2, 3 }, { 2.6, 0.2, 3, 5 }, { 1.95, 0.8, 2.5, 10 } } -- by rung: seconds, more for every digit, least, most
function LuckMath.CountSeconds(n: number, rung: number?): number
	local c = COUNT[rung or 3]
	return math.clamp(c[1] + c[2] * math.log10(math.max(n, 1)), c[3], c[4])
end
function LuckMath.CountSteps(n: number): ({ { At: number, N: number } }, number)
	n = if n == n then math.clamp(math.floor(n + 0.5), 1, MOST) else 1
	if n == 1 then
		return { { At = 0, N = 1 } }, 0
	end
	local seconds, size = LuckMath.CountSeconds(n), math.log10(n)
	local stops: { { N: number, Wait: number } } = {} -- where it seems to stop, and for how long
	if n >= 100 then
		table.insert(stops, { N = math.floor(n ^ 0.55), Wait = 0.09 * seconds })
	end
	table.insert(stops, { N = if n <= 10 then n - 1 else math.ceil(0.72 * n), Wait = (if n >= 100 then 0.16 elseif n > 10 then 0.24 else 0.36) * seconds })
	local steps: { { At: number, N: number } } = { { At = 0, N = 1 } }
	local waits = 0
	local grow = 1.35 + 0.06 * size -- the leaps: a long number has no more steps than the eye can follow
	local at, held = 0, { [1] = 0 } -- seconds of the climbing alone; seconds of the stops before each step
	for k, stop in stops do
		local from, to, list, o = steps[#steps].N, stop.N, {}, 1
		while o <= (to - from) / 2 do -- the way into a stop is the way out of the one before, mirrored
			table.insert(list, from + o)
			if to - o ~= from + o then
				table.insert(list, to - o)
			end
			o = if o < 6 then o + 1 else math.ceil(o * grow)
		end
		if to > from then
			table.insert(list, to)
		end
		table.sort(list)
		local slow = if k == 1 then 0.3 else 0.16 -- it sets off again faster than it began
		for i, v in list do
			at += math.max(slow * 0.85 ^ (i - 1), 0.3 * 0.85 ^ (#list - i), 0.045)
			table.insert(steps, { At = at, N = v })
			table.insert(held, waits)
		end
		waits += stop.Wait
	end
	local last = stops[#stops].N
	for _, u in if n > 10 then { 0.12, 0.3, 0.55, 0.8 } else {} do
		local v = math.floor(last + (n - last) * u)
		if v > steps[#steps].N and v < n then
			table.insert(steps, { At = at, N = v })
			table.insert(held, waits)
			at += 0.05
		end
	end
	table.insert(steps, { At = at, N = n })
	table.insert(held, waits)
	local k = (seconds - waits) / math.max(at, 0.01)
	for i, s in steps do
		s.At = s.At * k + held[i]
	end
	steps[#steps].At = seconds -- (1 in 2 has nothing to climb)
	return steps, seconds
end

-- Odds display rounding: >= 4 decimals past the first non-zero digit (GDD 6D.2), as a percent string.
function LuckMath.FormatChance(p: number): string
	local pct = p * 100
	if pct >= 1 then
		return string.format("%.4f%%", pct)
	end
	local digits = 4
	local x = pct
	while x > 0 and x < 1 do
		x *= 10
		digits += 1
	end
	return string.format("%." .. digits .. "f%%", pct)
end

-- Wing Power pays for ever, in even steps: every 10 times as much gives +0.12 to its times number of luck (x2 at most). Day 11: the old curve
-- was all but full at 20,000, so training stopped being worth it. Wing Workshop: luck reads the lifetime total, so
-- spending never lowers it, and the hidden flight-time bonus (+5% a step, at most +25%) is gone: the Workshop's stats
-- replace it.
local function powerSteps(wingPower: number): number
	return math.log10(1 + math.max(0, wingPower) / 100)
end
function LuckMath.WingPowerLuck(lifetimeWingPower: number): number
	return 1 + math.min(1, 0.12 * powerSteps(lifetimeWingPower))
end

-- Day 14 (Training "NEXT" bar): the next Wing Power total that adds a whole percent of flight time (to +25 %), then of
-- luck (to +100 %). Returns the kind, the percent reached there, the total needed and the total of the step before it.
function LuckMath.NextPowerStep(wingPower: number): (string?, number?, number?, number?)
	local steps = powerSteps(wingPower)
	local flight = math.floor(5 * steps + 1e-9)
	if flight < 25 then
		return "Flight", flight + 1, 100 * (10 ^ ((flight + 1) / 5) - 1), 100 * (10 ^ (flight / 5) - 1)
	end
	local luck = math.floor(12 * steps + 1e-9)
	if luck < 100 then
		return "Luck", luck + 1, 100 * (10 ^ ((luck + 1) / 12) - 1), 100 * (10 ^ (luck / 12) - 1)
	end
	return nil
end

-- The luck a flight starts with (player attribute RunLuckX), by the launch's timing; the hoops add to it (SpawnPlan.RingLuck). The distance
-- never hangs on the timing (owner, 2026-12-25: "care less about being good at the minigame")
LuckMath.START_LUCK = { Perfect = 1.5, Good = 1.2, Miss = 1 }
-- Wing Workshop glide-out: the speed eases from maxSpeed to 40 % of it (smoothstep), so a glide of g seconds flies
-- g x maxSpeed x GLIDE_PACE studs
LuckMath.GLIDE_PACE = 0.7

-- How far he is trained, 0 to 16: his level and the share of the next one's Wing Power he has already, so every bit of training makes the
-- next flight a little longer. (Wing Power for more than one level can wait while he flies.)
function LuckMath.Trained(level: number, wingPower: number): number
	while level < WorkshopConfig.MaxLevel do
		local cost = WorkshopConfig.Cost(level + 1)
		if not (wingPower >= cost) then
			return level + math.max(0, if wingPower == wingPower then wingPower / cost else 0)
		end
		wingPower -= cost
		level += 1
	end
	return WorkshopConfig.MaxLevel
end

-- Where a flight ends (owner, 2027-01-01: "theres no need for hardcoding like that ... without needing hardlocks"). New wings are half a
-- section, a training level is half a section, so both together bring him to the next one, and two levels of training more do it too: what keeps
-- him from skipping a section is that a level ahead of his wings and his wind costs four times the time (WorkshopConfig.Winds). Wings more than
-- a level ahead of his training add only AHEAD of a section each, until he has trained for them: so a night's money (time away pays for 24 hours,
-- owner: "make it 24 so players feel rewarded") buys three pairs at once and still flies nearly nobody over a section (tools/pace.py --sessions 30).
-- speedPct (Index rewards, sections): at most half a section. Place = the sections flown through, its fraction the share of the last one: he
-- reaches section n from Place n - 1 on. The first one is never flown less than three quarters, and the first steps
-- count most there: a first new pair without any training still flies 36 m farther.
local AHEAD = 0.05
function LuckMath.Place(wingTier: number, trained: number, speedPct: number): number
	local untrained = math.max(wingTier - trained - 1, 0) -- what his wings are more than a level ahead of his training
	return (wingTier - 1) / 2 + trained / 2 - 0.2 - (0.5 - AHEAD) * untrained + 0.2 * math.clamp(speedPct, 0, 250) / 100
end
local function reach(wingTier: number, trained: number, speedPct: number): number
	local x = LuckMath.Place(wingTier, trained, speedPct)
	local n = math.clamp(math.floor(x) + 1, 1, #ZonesConfig.List)
	local share = if x >= 1 then 0.03 + 0.94 * (x - (n - 1)) -- (never on the very edge of a gate)
		elseif x >= -0.15 then 0.79 + 0.18 * (x + 0.15) / 1.15
		else 0.75 + 0.8 * math.max(x + 0.2, 0) -- (x = -0.2: the first wings without any training)
	local zone = ZonesConfig.List[n]
	return zone.StartS + share * (zone.EndS - zone.StartS)
end

-- Server launch budget. trained = LuckMath.Trained, speedPct = pet + milestone speed bonuses (percent); the training's Top Speed adds to it
-- (under the TOP_SPEED cap), its Glide is the part of the way that is flown after the stamina.
-- No flight is shorter than `least` seconds (WARP_FLIGHT; ARRIVAL more when a film will take them out of it): wings that are faster than his way is long fly it slower, until his training makes it longer
-- (2027-01-02: a new player's flights took 2.5 to 7.4 s, and his first new wings made them shorter).
-- Returns maxSpeed, baseMaxS (stamina and glide studs), staminaSeconds and glideSeconds.
function LuckMath.FlightBudget(wingTier: number, powerPct: number, trained: number, speedPct: number, least: number?): (number, number, number, number)
	local wing = WingsConfig.List[math.clamp(wingTier, 1, #WingsConfig.List)]
	local level = if trained == trained then math.clamp(trained, 0, WorkshopConfig.MaxLevel) else 0
	local more = if speedPct == speedPct then math.max(0, speedPct) else 0
	local way = reach(wing.Tier, level, more)
	local maxSpeed = math.min(wing.Speed * (1 + (more + (WorkshopConfig.Value("TopSpeed", level).SpeedPct or 0)) / 100), WingsConfig.TOP_SPEED, way / (least or LuckMath.WARP_FLIGHT))
	local baseMaxS = way * math.clamp(powerPct, 0.10, 1.0)
	local glideSeconds = math.min(WorkshopConfig.Value("Glide", level).GlideSeconds or 0, 0.3 * baseMaxS / maxSpeed)
	return maxSpeed, baseMaxS, baseMaxS / maxSpeed - glideSeconds * LuckMath.GLIDE_PACE, glideSeconds
end

-- How far a pair of wings flies (studs) at this training: the one number a player reads about wings, in the Wing Shop and in the
-- training (2026-12-29). Index rewards come on top of it
function LuckMath.Flies(wingTier: number, trained: number): number
	return (select(2, LuckMath.FlightBudget(wingTier, 1, trained, 0)))
end

-- The warp launch (owner, 2026-12-25: "speed it up so that when users reach like zone 14 they dont spend 1 min getting there"):
-- the corridor distance a flight starts at. WARP_LEAD seconds before the gate of the section it will reach, but never past the
-- first one he has not flown into yet (seenZone), and never with less than WARP_FLIGHT seconds left to fly. 0 = he flies all of
-- it, also when a warp would save less than WARP_MIN seconds. WARP_SECONDS = how long the client takes over the way there.
LuckMath.ARRIVAL = 2.4 -- seconds of a flight that the film of a section he enters for the first time takes (Cine/HorizonFilm)
LuckMath.WARP_WAIT = 3 -- seconds more that the dash may take while the section at its end loads (Flight/WarpLaunch)
LuckMath.WARP_SECONDS, LuckMath.WARP_LEAD, LuckMath.WARP_FLIGHT, LuckMath.WARP_MIN = 2.6, 1.5, 12, 3 -- WARP_FLIGHT: 7.5 until 2027-01-01 (owner: "its not as satisfying seen the same stamina bar be drained over just that tiny bit")
function LuckMath.WarpStart(maxSpeed: number, baseMaxS: number, seenZone: number): number
	local zone = ZonesConfig.List[math.min(ZonesConfig.ZoneAt(baseMaxS), seenZone + 1, #ZonesConfig.List)]
	local s = math.min(zone.StartS - LuckMath.WARP_LEAD * maxSpeed, baseMaxS - LuckMath.WARP_FLIGHT * maxSpeed)
	return if s >= LuckMath.WARP_MIN * maxSpeed then s else 0
end

-- A landing's money: `base` (the studs' own pay), or LANDING_PEN_SECONDS of the pen's money if that is more, less when he
-- came less far than his best before (`best`).
function LuckMath.LandingPay(base: number, penPerSec: number, finalS: number, best: number): number
	return math.floor(math.max(0, base, penPerSec * ZonesConfig.LANDING_PEN_SECONDS * math.clamp(finalS / math.max(best, 1), 0, 1)))
end

-- Pedestal income (Stardust/sec) of one owned pet record { SpeciesId, SizeTier, MutMod }: rarity x section x size x
-- modifier, then the percent bonuses and incomeMult (the "Income" ladder). A pet that is only sold (PetsConfig.Exclusives) earns
-- Earn times `best` (LuckMath.BestIncome: its owner's best other pet), so it is never left behind; its size and its modifier add
-- to that by their small StatMult, for both are in `best` already.
function LuckMath.PedestalIncome(pet: { SpeciesId: string, SizeTier: string?, MutMod: string? }, stardustPct: number?, indexCount: number?, incomeMult: number?, best: number?): number
	local def = PetsConfig.ById[pet.SpeciesId]
	if not def then
		return 0
	end
	local size = PetsConfig.Sizes[pet.SizeTier or "Normal"] or PetsConfig.Sizes.Normal
	local mut = PetsConfig.Mutations[pet.MutMod or "None"] or PetsConfig.Mutations.None
	local pct = (stardustPct or 0) + (indexCount or 0) * PetsConfig.IndexStardustPctPerPet
	local own = if def.Exclusive
		then (def.Earn or 1) * math.max(best or 0, PetsConfig.BaseIncomePerSec) * size.StatMult * mut.StatMult
		else PetsConfig.BaseIncomePerSec * PetsConfig.Rarities[def.Rarity].IncomeMult * PetsConfig.SectionIncome[def.Section] * size.IncomeMult * mut.IncomeMult
	return own * (1 + pct / 100) * (incomeMult or 1)
end

-- What the best pet of a bag (OwnedPets) earns by itself, without the ones that are only sold; for a bag without another pet what a
-- Common of the best section would
function LuckMath.BestIncome(owned: { [string]: any }, bestZone: number?): number
	local best = PetsConfig.BaseIncomePerSec * PetsConfig.SectionIncome[math.clamp(bestZone or 1, 1, #PetsConfig.SectionIncome)]
	for _, pet in owned do
		local def = PetsConfig.ById[pet.SpeciesId]
		if def and not def.Exclusive then
			best = math.max(best, LuckMath.PedestalIncome(pet))
		end
	end
	return best
end

return LuckMath
