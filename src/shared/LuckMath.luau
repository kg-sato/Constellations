--!strict
-- LuckMath (FROZEN CONTRACT, Wave 0): single source for odds, additive luck, size/mutation rolls, flight reach and
-- pedestal income. Server rolls and every client readout use the SAME tables (GDD 6D.2; the "Odds" modal was removed on Day 18).
local Config = script.Parent.Parent:WaitForChild("Config")
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig")) -- Day 3: corridor length for FlightBudget
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig")) -- Wing Workshop levels in FlightBudget

local LuckMath = {}

export type Rate = { speciesId: string, rarity: string, chance: number }
export type LuckParts = {
	equippedPetLuck: number?,
	indexLuck: number?,
	skyEventLuck: number?,
	surgeLuck: number?,
	dailyLuck: number?,
	passLuck: number?,
	potionLuck: number?,
	runPickupLuck: number?,
	friendLuck: number?, -- EventsConfig.FriendLuckAdd for each friend in the server
	personalBoostLuck: number?,
	milestoneLuck: number?,
	charmLuck: number?, -- ShopConfig.Ladders "Luck"
	wingPowerLuck: number?,
}

LuckMath.LUCK_CAP = EventsConfig.LuckCap
local ORDER = PetsConfig.RarityOrder
local MAX_TIER = #ORDER

-- Additive luck (never multiplicative): 1 + sum of parts, clamped to [1, LUCK_CAP].
function LuckMath.EffectiveLuck(parts: LuckParts): number
	local total = 1
	for _, v in parts :: any do
		if type(v) == "number" and v == v and v > 0 and v < math.huge then
			total += v
		end
	end
	return math.clamp(total, 1, LuckMath.LUCK_CAP)
end

-- The luck players see (owner, 2026-12-27: "make a system similar to throw food for animals where its like 2x, 4x, 5x"): the boosts
-- of EffectiveLuck multiplied, each as its own times number, `whole` where it has one, else 1 + its part. Only shown: every roll
-- uses EffectiveLuck. In flight the HUD multiplies it by the section and the luck pickups (HUDController).
function LuckMath.ShownLuck(parts: LuckParts, whole: { [string]: number }): number
	local total = 1
	for k, v in parts :: any do
		if type(v) == "number" and v > 0 then
			total *= whole[k] or 1 + v
		end
	end
	return total
end

-- section rewards with luck: each one adds 1 to their times number. sum = the profile's LuckAddBonus
function LuckMath.MilestoneX(sum: number): number
	local x = 1
	for _, zone in ZonesConfig.List do
		local add = zone.Breakthrough and zone.Breakthrough.LuckAdd
		if add and sum >= add - 1e-6 then
			x += 1
			sum -= add
		end
	end
	return x
end

-- Flattening: w'_r = w_r * (1 + (L - 1) * rank_r / (n - 1)), then normalised to sum 1. rank / n: the rarity's place
-- in the section's window (Day 17; 0 = its lowest, Secret last); without them the global tier ladder.
-- L = 1 returns the base weights; higher L shifts weight from Common toward Secret; result always sums to 1.
function LuckMath.FlattenOdds(baseWeights: { [string]: number }, effectiveLuck: number, ranks: { [string]: number }?, n: number?): { [string]: number }
	local L = math.clamp(if effectiveLuck == effectiveLuck then effectiveLuck else 1, 1, LuckMath.LUCK_CAP)
	local out, sum = {}, 0
	for rarity, w in baseWeights do
		local f = if ranks and n and n > 1 and ranks[rarity] then ranks[rarity] / (n - 1) else (PetsConfig.Rarities[rarity].Tier - 1) / (MAX_TIER - 1)
		local v = w * (1 + (L - 1) * f)
		out[rarity] = v
		sum += v
	end
	for rarity, v in out do
		out[rarity] = v / sum
	end
	return out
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

-- The true chance of a section's rarities without luck: every one a smaller share of the one below it, so that the rarest comes once in
-- PetsConfig.ChaseOneIn(section) pets (2027-01-01, owner: "the odds are also too high i got golden tesla eel in my first ever run").
local baseCache: { [number]: { [string]: number } } = {}
function LuckMath.BaseOdds(zoneId: number): { [string]: number }
	local out = baseCache[zoneId]
	if not out then
		local list = {}
		for _, rarity in ORDER do
			if LuckMath.ZoneSpecies(zoneId)[rarity] then
				table.insert(list, rarity)
			end
		end
		local function weight(q: number, i: number): number
			return q ^ ((i - 1) ^ 1.35)
		end
		local function sum(q: number): number
			local s = 0
			for i = 1, #list do
				s += weight(q, i)
			end
			return s
		end
		local lo, hi, want = 0, 1, 1 / PetsConfig.ChaseOneIn(zoneId)
		for _ = 1, 50 do
			local q = (lo + hi) / 2
			if weight(q, #list) / sum(q) < want then
				lo = q
			else
				hi = q
			end
		end
		out = {}
		for i, rarity in list do
			out[rarity] = weight(lo, i) / sum(lo)
		end
		baseCache[zoneId] = out
	end
	return out
end

-- Per-species table for a zone at a luck level. minTier (optional) = a guarantee (pity, a section's first landing): the rarities under it
-- are cut out and their chance goes to the lowest one that is left, so a guarantee gives what it says and nothing above it comes
-- oftener; an empty list if nothing qualifies. Sorted by tier. Chances sum to 1. In a rarity the section's own pets come oftener
-- than the older ones (PetsConfig.PoolShare).
function LuckMath.GetZoneTable(zoneId: number, effectiveLuck: number, minTier: number?): { Rate }
	local z = math.clamp(zoneId, 1, #ZonesConfig.List)
	local species = LuckMath.ZoneSpecies(z)
	local ranks, n = {}, 0
	for _, rarity in ORDER do
		if species[rarity] then
			ranks[rarity] = n
			n += 1
		end
	end
	local flat = LuckMath.FlattenOdds(LuckMath.BaseOdds(z), effectiveLuck, ranks, n)
	local rates: { Rate } = {}
	local cut = 0
	for _, rarity in ORDER do
		if not flat[rarity] then
			continue
		elseif PetsConfig.Rarities[rarity].Tier < (minTier or 1) then
			cut += flat[rarity]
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
			table.insert(rates, { speciesId = id, rarity = rarity, chance = (flat[rarity] + cut) * share(id) / sum })
		end
		cut = 0
	end
	return rates
end

-- The Olympus Potion (EventsConfig.Frost.LuckMult): every rarity of the section gets `mult` times its true chance, the rarest
-- first, each out of what the rarer ones left. x1,000: the section's chase pet for sure where that is no Secret or rarer, and
-- otherwise about every second time or more (gate0 prints it).
function LuckMath.GodTable(zoneId: number, mult: number): { Rate }
	local true_: { [string]: number } = {}
	local rates = LuckMath.GetZoneTable(zoneId, 1)
	for _, r in rates do
		true_[r.rarity] = (true_[r.rarity] or 0) + r.chance
	end
	local left, take = 1, {} :: { [string]: number }
	for i = #ORDER, 1, -1 do
		local rarity = ORDER[i]
		if true_[rarity] then
			take[rarity] = math.min(true_[rarity] * mult, left)
			left -= take[rarity]
		end
	end
	local out: { Rate } = {}
	for _, r in rates do
		if take[r.rarity] > 0 then
			table.insert(out, { speciesId = r.speciesId, rarity = r.rarity, chance = take[r.rarity] * r.chance / true_[r.rarity] })
		end
	end
	return out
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
for _, e in EventsConfig.Major do
	EVENT_MODS[e.Id] = e.Mods or { { Id = e.Id, Share = 1 } }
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
	if activeEvent and EVENT_MODS[activeEvent] and rng:NextNumber() < EventsConfig.ModifierRollChance then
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
	local q = if mods then EventsConfig.ModifierRollChance else 0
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

-- rates = the zone table the player rolls from, section = that zone. A species outside it (QA lists) uses its rarity's chance at home.
function LuckMath.RollChance(rates: { Rate }, speciesId: string, sizeTier: string, mut: string, activeEvent: string?, section: number?): number
	local def = PetsConfig.ById[speciesId]
	local p = if def and not def.Exclusive then LuckMath.BaseOdds(def.Section)[def.Rarity] else 0
	for _, r in rates do
		if r.speciesId == speciesId then
			p = r.chance
			break
		end
	end
	return p * LuckMath.SizeChance(sizeTier) * LuckMath.MutationChance(mut, activeEvent, section)
end

-- Day 16 (owner: "just say the odds are different from what they are. Its for added effect, only paid eggs need
-- correct odds"): every "1 in N" the reveal, bag, pen signs, index and banners print is a shown N, not the true one.
-- Day 17 (owner: "The default for commons should be 1in5 ... Secret should be 1in 5mil", "It should be exponential"):
-- shown N = the pet's own N, times the size's and the mutation's Shown multipliers (2.1x-19.7x), a whole number.
-- 2027-01-01 (owner: "Have our rarities max out at around 1 in 10 million ... lowest rarity in world tree is like only 1 in 40 instead of
-- whatever it was in the section that was 5 before it"): the N is the section's, not the rarity's: from PetsConfig.ShownLow(section) for its
-- lowest rarity to ShownHigh(section) for its rarest, in even steps; the pets of one rarity lie a little apart (owner, 2026-12-27: "not all
-- rarity pets are the same odds"), the older ones of a pool commoner. Zone = where it was caught, its own section without one.
-- pet = { Rarity or SpeciesId, SizeTier, MutMod, Zone }; without a known rarity, the true n. Rolls, saves and the RareDrop thresholds keep the true
-- N, and the Odds screen (FormatChance) keeps the true percentages: Robux luck items (VIP, potions) put pet rolls under
-- Roblox's paid random items rule. A paid egg must print true odds.
local function ownN(def: any, zone: number?): number
	local z = math.clamp(zone or def.Section, 1, #ZonesConfig.List)
	if not PetsConfig.InWindow(z, def.Rarity) then
		z = def.Section
	end
	local lo, hi = PetsConfig.ShownLow(z), PetsConfig.ShownHigh(z)
	local place, n = 0, 0 -- its rarity's place in the section's ladder
	for _, rarity in ORDER do
		if PetsConfig.InWindow(z, rarity) then
			place = if rarity == def.Rarity then n else place
			n += 1
		end
	end
	local list = LuckMath.ZoneSpecies(z)[def.Rarity]
	local at = table.find(list, def.Id) or 1 -- the section's own come first in it
	local off = 0.36 * (1 - at) / math.max(#list, 2) -- of a step: the older, the commoner
	off += 0.05 * ((math.sin(127.1 * at + 311.7 * place + 74.7 * z) * 43758.5453) % 1 - 0.5) -- uneven, but the same every time
	off *= if place == 0 then 0.4 else 1
	return math.floor(math.max(lo * (hi / lo) ^ ((place + off) / math.max(n - 1, 1)), 2) + 0.5)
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
	local base = if def and not def.Exclusive then ownN(def, pet.Zone) else PetsConfig.ShownHigh(#ZonesConfig.List) -- the pets that are only sold are not in the list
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

-- that count: every number it shows and the second it comes at, and how long it all takes (1 in 5 1.5 s, 1 in 1,000 3.6 s,
-- millions 6 s). Number by number at first, then in leaps that grow and shrink again, number by number once more up to a place
-- where it seems to stop; a breath later it races on and lands on n
function LuckMath.CountSteps(n: number): ({ { At: number, N: number } }, number)
	n = if n == n then math.clamp(math.floor(n + 0.5), 1, MOST) else 1
	if n == 1 then
		return { { At = 0, N = 1 } }, 0
	end
	local seconds = math.clamp(1.5 + 0.9 * math.log10(n / 5), 1.5, 6)
	local rest = if n <= 10 then n - 1 else math.ceil(0.72 * n) -- where it seems to stop
	local list, o = { 1 }, 1
	while o <= (rest - 1) / 2 do -- the way down to the rest is the way up from 1, mirrored
		table.insert(list, 1 + o)
		if rest - o ~= 1 + o then
			table.insert(list, rest - o)
		end
		o = if o < 6 then o + 1 else math.ceil(o * 1.5)
	end
	if rest > 1 then
		table.insert(list, rest)
	end
	table.sort(list)
	local steps: { { At: number, N: number } }, at = {}, 0
	local function gap(i: number): number -- slow, quicker with every step, never too quick to be seen
		return math.max(0.3 * 0.85 ^ (i - 1), 0.045)
	end
	for i, v in list do
		if i > 1 then
			at += math.max(gap(i - 1), gap(#list + 1 - i))
		end
		table.insert(steps, { At = at, N = v })
	end
	at += 0.45 + 0.06 * math.log10(n) -- the breath
	if n > 10 then
		for _, u in { 0.12, 0.3, 0.55, 0.8 } do
			local v = math.floor(rest + (n - rest) * u)
			if v > steps[#steps].N and v < n then
				table.insert(steps, { At = at, N = v })
				at += 0.05
			end
		end
	end
	table.insert(steps, { At = at, N = n })
	for _, s in steps do
		s.At *= seconds / at
	end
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

-- Wing Power pays for ever, in even steps: every 10 times as much gives +0.12 luck (at most +1). Day 11: the old curve
-- was all but full at 20,000, so training stopped being worth it. Wing Workshop: luck reads the lifetime total, so
-- spending never lowers it, and the hidden flight-time bonus (+5% a step, at most +25%) is gone: the Workshop's stats
-- replace it.
local function powerSteps(wingPower: number): number
	return math.log10(1 + math.max(0, wingPower) / 100)
end
function LuckMath.WingPowerLuck(lifetimeWingPower: number): number
	return math.min(1, 0.12 * powerSteps(lifetimeWingPower))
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

-- 2026-12-25 (owner: "How do we make it so that the user has to care less about being good at the minigame?"): wings and training
-- alone decide how far a flight goes. The launch's timing only adds to the landing's luck and money, as the ring streak does
LuckMath.TIMING_BONUS = { Perfect = 0.15, Good = 0.05, Miss = 0 }
-- Wing Workshop glide-out: the speed eases from maxSpeed to 40 % of it (smoothstep), so a glide of g seconds flies
-- g x maxSpeed x GLIDE_PACE studs
LuckMath.GLIDE_PACE = 0.7

-- a Workshop level for the flight: 0 when missing or not a number, never past the wing tier's cap
local function workshopLevel(workshop: any, stat: string, cap: number): number
	local v = if type(workshop) == "table" then tonumber(workshop[stat]) else nil
	return if v and v == v then math.clamp(math.floor(v), 0, cap) else 0
end

-- Where a flight ends (owner, 2027-01-01: "make sure that the game is balanced so that the user has to train to get to the next section but
-- cant skip and not play 1 section"). Training level n flies into section n, and level n needs the wings n: so every section asks for its
-- wings and its training, one after the other. best = the last section he has landed in (nil: not looked at): never further than the one
-- after it. New wings that are not trained yet fly to just before the next gate; speedPct (Index rewards, sections) only flies deeper in.
LuckMath.REACH = { First = 0.6, Trained = 0.55, Most = 0.93 } -- share of the section: before any training, at its level, at most
local function reach(wingTier: number, level: number, speedPct: number, best: number?): number
	local ahead = if best then math.max(best, 0) + 1 else #ZonesConfig.List
	local n = math.clamp(math.min(level, ahead), 1, #ZonesConfig.List)
	local R = LuckMath.REACH
	local share = if level < 1 and wingTier < 2 then R.First
		elseif level == 1 or wingTier > level or level > ahead then R.Most
		else math.min(R.Trained * (1 + speedPct / 100), R.Most)
	local zone = ZonesConfig.List[n]
	return zone.StartS + share * (zone.EndS - zone.StartS)
end

-- Server launch budget. speedPct = pet + milestone speed bonuses (percent). workshop = the saved training levels { WingSize, TopSpeed,
-- Glide }, which rise together; each counts up to the wing tier's cap. Top Speed adds to speedPct (under the TOP_SPEED cap), Glide is the
-- part of the way that is flown after the stamina. best: see reach.
-- Returns maxSpeed, baseMaxS (stamina and glide studs), staminaSeconds and glideSeconds.
function LuckMath.FlightBudget(wingTier: number, powerPct: number, _timing: string, workshop: { WingSize: number, TopSpeed: number, Glide: number }?, speedPct: number, best: number?): (number, number, number, number)
	local wing = WingsConfig.List[math.clamp(wingTier, 1, #WingsConfig.List)]
	local cap = WorkshopConfig.Cap(wingTier)
	local size, top, glide = workshopLevel(workshop, "WingSize", cap), workshopLevel(workshop, "TopSpeed", cap), workshopLevel(workshop, "Glide", cap)
	local more = if speedPct == speedPct then math.max(0, speedPct) else 0
	local maxSpeed = math.min(wing.Speed * (1 + (more + (WorkshopConfig.Value("TopSpeed", top).SpeedPct or 0)) / 100), WingsConfig.TOP_SPEED)
	local baseMaxS = reach(wing.Tier, math.min(size, top, glide), more, best) * math.clamp(powerPct, 0.10, 1.0)
	local glideSeconds = math.min(WorkshopConfig.Value("Glide", glide).GlideSeconds or 0, 0.3 * baseMaxS / maxSpeed)
	return maxSpeed, baseMaxS, baseMaxS / maxSpeed - glideSeconds * LuckMath.GLIDE_PACE, glideSeconds
end

-- How far a pair of wings flies (studs) with every stat at `level`: the one number a player reads about wings, in the Wing Shop and in the
-- training (2026-12-29). Index rewards come on top of it
function LuckMath.Flies(wingTier: number, level: number): number
	return (select(2, LuckMath.FlightBudget(wingTier, 1, "Good", { WingSize = level, TopSpeed = level, Glide = level }, 0)))
end

-- The warp launch (owner, 2026-12-25: "speed it up so that when users reach like zone 14 they dont spend 1 min getting there"):
-- the corridor distance a flight starts at. WARP_LEAD seconds before the gate of the section it will reach, but never past the
-- first one he has not flown into yet (seenZone), and never with less than WARP_FLIGHT seconds left to fly. 0 = he flies all of
-- it, also when a warp would save less than WARP_MIN seconds. WARP_SECONDS = how long the client takes over the way there.
LuckMath.WARP_WAIT = 3 -- seconds more that the dash may take while the section at its end loads (Flight/WarpLaunch)
LuckMath.WARP_SECONDS, LuckMath.WARP_LEAD, LuckMath.WARP_FLIGHT, LuckMath.WARP_MIN = 2.6, 1.5, 7.5, 3 -- with the takeoff's 3.5 s about 14 s in all; the Lunar Crater is the first section with a dash before it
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
