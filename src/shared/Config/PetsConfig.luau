--!strict
-- PetsConfig (FROZEN CONTRACT, Wave 0): 24 V1 pets (4 per section x 6), rarity table, size table, mutation table.
-- Day 16: 36 pets, 4 more in each of sections 7-9 (Epic, Legendary, Mythic and Secret, like section 6).
-- Day 17 (owner): 13 rarities (Sacred, Divine, Celestial, Eternal, Cosmic, Supreme between Mythic and Secret), each with
-- a card background; later sections drop the low rarities.
-- 2026-12-25 (owner: "create 2-3 more rarities", "so that secrets arent in every area and that the rarer pets have higher odds
-- without modifying the rng numbers"): Ascended and Primordial above Secret; a section rolls the rarities of its own pets.
-- Numbers from docs/Constellation_GDD.md section 2 and docs/Constellation_215_Reference_Checklist.md group D.

export type Rarity = "Common" | "Uncommon" | "Rare" | "Epic" | "Legendary" | "Mythic" | "Sacred" | "Divine" | "Celestial"
	| "Eternal" | "Cosmic" | "Supreme" | "Secret" | "Ascended" | "Primordial"
	| "Starborn" -- PetsConfig.EventRarities
export type Role = "Stardust" | "WingPower" | "Speed" | "Luck"
export type PetDef = {
	Id: string,
	Name: string,
	Rarity: Rarity,
	Section: number,
	Role: Role, -- the stat this species is strongest in (Role-Locked Active Slot)
	Refs: { string },
	Colors: { Primary: Color3, Secondary: Color3, Accent: Color3 },
	Flying: boolean, -- hovers instead of walking (visual follower hint)
	Exclusive: boolean?, -- only sold, never rolled: in PetsConfig.Exclusives, not in List
	Earn: number?, -- an Exclusive's money: so many times what its owner's best other pet earns (LuckMath.PedestalIncome)
	Friend: number?, -- in the pen: all other pets there earn so much more (0.25 = 25 percent)
	Party: number?, -- while a Sky Event or Boreas is on: it earns so many times as much
	Step: number?, -- an Exclusive's rung for what it gives in a flight and carries on the airship (EquipStats, AirshipConfig.Carry), a rarity's Tier
	World: Rarity?, -- an Exclusive whose reveal plays in another rarity's world than the one its own is Like
	Snow: number?, -- in the pen: so many more Snowflakes for the pets he trades in to Boreas (the best one of the pen counts)
}

local PetsConfig = {}

PetsConfig.RarityOrder = {
	"Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Sacred", "Divine", "Celestial", "Eternal", "Cosmic", "Supreme", "Secret",
	"Ascended", "Primordial",
} :: { Rarity }

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

-- IncomeMult: pedestal Stardust/sec multiplier. Reveal: cutscene set.
-- Shown: the "1 in N" a plain Normal pet of this rarity shows, its commonest pet to its rarest (LuckMath.ShownOneIn); x10 a rung from Legendary's
-- 1,000 on (owner, 2026-12-26: "higher ones is like 10x each level"). The true chance goes by the first of the two: luck x SectionLuck to N
-- (LuckMath.GetZoneTable).
-- RevealSeconds: the whole reveal film by the clock, slow motion and the count of its "1 in N" in it (Pets/RevealFilm prints it, tools/reveal_film.py).
-- WakeSeconds: from the offer's result to the way home, the longest case; the server brings a player home by itself 5 s
-- after it (FlightServer), so too low a number cuts the reveal off. The whole reveal film (Pets/RevealFilm: the knocks before it +
-- its RevealWorlds length + slow motion) + the 10 s the two buttons stand (Wake.Ask) + the 3 s home (Pets/WakeReveal) + 2 s for the longest number.
-- Color: text and accents. Bg (Day 17): the card background, top to bottom (Kit.raritySeq); Supreme's is a rainbow.
PetsConfig.Rarities = {
	Common = { Tier = 1, Shown = { 4, 7 }, IncomeMult = 1.0, Reveal = "Pop", RevealSeconds = 22.7, WakeSeconds = 38, Color = rgb(190, 196, 204), Bg = { rgb(96, 100, 110), rgb(40, 42, 48) } },
	Uncommon = { Tier = 2, Shown = { 11, 23 }, IncomeMult = 2.2, Reveal = "Pop", RevealSeconds = 25.8, WakeSeconds = 41, Color = rgb(92, 222, 92), Bg = { rgb(46, 140, 56), rgb(16, 52, 22) } },
	Rare = { Tier = 3, Shown = { 28, 64 }, IncomeMult = 5.0, Reveal = "Pop", RevealSeconds = 29.2, WakeSeconds = 45, Color = rgb(64, 156, 255), Bg = { rgb(34, 96, 190), rgb(12, 30, 80) } },
	Epic = { Tier = 4, Shown = { 73, 187 }, IncomeMult = 14.0, Reveal = "Pop", RevealSeconds = 34.4, WakeSeconds = 50, Color = rgb(176, 84, 255), Bg = { rgb(110, 46, 190), rgb(40, 14, 80) } },
	Legendary = { Tier = 5, Shown = { 867, 2419 }, IncomeMult = 40.0, Reveal = "GoldBeam", RevealSeconds = 40.3, WakeSeconds = 56, Color = rgb(255, 196, 40), Bg = { rgb(214, 140, 24), rgb(90, 46, 6) } },
	Mythic = { Tier = 6, Shown = { 8643, 24180 }, IncomeMult = 125.0, Reveal = "DarkOrbit", RevealSeconds = 42.4, WakeSeconds = 58, Color = rgb(255, 64, 140), Bg = { rgb(196, 36, 104), rgb(80, 10, 40) } },
	Sacred = { Tier = 7, Shown = { 87316, 241870 }, IncomeMult = 180.0, Reveal = "GoldBeam", RevealSeconds = 38.1, WakeSeconds = 54, Color = rgb(255, 244, 214), Bg = { rgb(246, 224, 170), rgb(150, 108, 46) } },
	Divine = { Tier = 8, Shown = { 912467, 2483911 }, IncomeMult = 260.0, Reveal = "GoldBeam", RevealSeconds = 40.5, WakeSeconds = 56, Color = rgb(255, 196, 100), Bg = { rgb(255, 128, 36), rgb(120, 32, 8) } },
	Celestial = { Tier = 9, Shown = { 9187342, 24619733 }, IncomeMult = 380.0, Reveal = "DarkOrbit", RevealSeconds = 44, WakeSeconds = 59, Color = rgb(160, 168, 255), Bg = { rgb(66, 58, 200), rgb(14, 10, 60) } },
	Eternal = { Tier = 10, Shown = { 88_341_727, 251_906_483 }, IncomeMult = 550.0, Reveal = "DarkOrbit", RevealSeconds = 45.6, WakeSeconds = 61, Color = rgb(255, 120, 130), Bg = { rgb(206, 22, 44), rgb(70, 0, 14) } },
	Cosmic = { Tier = 11, Shown = { 936_182_457, 2_387_461_913 }, IncomeMult = 800.0, Reveal = "Blackout", RevealSeconds = 47.5, WakeSeconds = 63, Color = rgb(240, 90, 255), Bg = { rgb(190, 40, 230), rgb(40, 120, 220) } },
	Supreme = { Tier = 12, Shown = { 9_137_284_613, 24_618_273_904 }, IncomeMult = 1150.0, Reveal = "Blackout", RevealSeconds = 51.2, WakeSeconds = 67, Color = rgb(255, 255, 255),
		Bg = { rgb(255, 70, 70), rgb(255, 200, 40), rgb(80, 230, 90), rgb(40, 200, 255), rgb(150, 90, 255), rgb(255, 80, 220) } },
	Secret = { Tier = 13, Shown = { 9.26e10, 2.173e11 }, IncomeMult = 1650.0, Reveal = "Blackout", RevealSeconds = 52.8, WakeSeconds = 68, Color = rgb(40, 255, 230), Bg = { rgb(8, 10, 18), rgb(0, 70, 70) } },
	Ascended = { Tier = 14, Shown = { 9.41e11, 1.87e12 }, IncomeMult = 2400.0, Reveal = "GoldBeam", RevealSeconds = 46.7, WakeSeconds = 62, Color = rgb(206, 232, 255), Bg = { rgb(250, 252, 255), rgb(118, 156, 216) } },
	Primordial = { Tier = 15, Shown = { 1.284e13, 1.284e13 }, IncomeMult = 3500.0, Reveal = "Blackout", RevealSeconds = 48.5, WakeSeconds = 64, Color = rgb(255, 106, 40), Bg = { rgb(12, 7, 6), rgb(104, 28, 4) } },
}
-- 2026-12-29 (owner: "Make a seperate rating for event / limiteds thst dont have the same rarity as other pets", then "just have 1, and have
-- like a higher tier like timeless and eternal but something more creative"): Starborn, the one rarity of the pets that are only sold
-- (Exclusives), above all others. It has a name, colours and a moving background of its own (TierScene) and borrows the rest from a rarity of
-- the ladder (Like): its Tier, mark on the lawn, show in the pen, sounds. Rank: its place where pets are sorted, if not its Tier. How strong
-- each of them is stands in its own row (Earn, Step).
-- PetsConfig.Rarities finds it by name, but a loop over it or over RarityOrder does not: nothing ever rolls one.
PetsConfig.EventRarities = {
	Starborn = { Like = "Ascended", Rank = 16, Color = rgb(255, 238, 132), Bg = { rgb(255, 208, 84), rgb(84, 112, 255), rgb(40, 26, 140) } },
} :: { [string]: any }
for _, e in PetsConfig.EventRarities do
	for k, v in (PetsConfig.Rarities :: any)[e.Like] do
		if e[k] == nil then
			e[k] = v
		end
	end
end
setmetatable(PetsConfig.Rarities :: any, { __index = PetsConfig.EventRarities })
-- the rarity of the ladder whose things a rarity uses: its own for all but Starborn
function PetsConfig.Like(rarity: string): string
	local e = PetsConfig.EventRarities[rarity]
	return if e then e.Like else rarity
end
-- a table keyed by rarity that answers for Starborn too, with what its Like has
function PetsConfig.Likened(t: any): any
	return setmetatable(t, { __index = function(_, k)
		local e = PetsConfig.EventRarities[k]
		return if e then rawget(t, e.Like) else nil
	end })
end
-- What a landing can give (owner, 2027-01-01: "make the lootpools bigger and include previous level pets to the next ones too. Like every
-- other new section the lowest rarity is replaced with the next one"): a section's own pets and those of the PoolBack sections before it
-- that are of one of its rarities; in a rarity a pet of one section earlier comes PoolShare as often as an own one.
PetsConfig.PoolBack = 2
PetsConfig.PoolShare = 0.5
-- A section's own luck: it multiplies his in every roll there and on the HUD in flight. Fitted with tools/pace.py --odds: with the luck an average
-- player has in a section (about half of the hoops) its chase pet comes about once in 350 to 1,500 pets, and the pets are as good as they were
-- before luck came out of the hoops (1 January 2027)
PetsConfig.SectionLuck = { 1, 1.11, 1.6, 13, 110, 121, 260, 360, 1e3, 1.1e3, 1.21e3, 1.4e3, 3e3, 1.2e4, 2.5e4, 2e5 }
-- Owner, 2026-12-25: "Boost chances for mutations as you go up": what every section after the first adds to the chance of one of the six
-- Variants together
PetsConfig.VariantPerSection = 0.02

-- the lowest and the highest tier among a section's own pets, and which rarities they are (List never changes while the game runs)
local rungsOf: { [number]: { Lo: number, Hi: number, Has: { [string]: boolean } } } = {}
local function rungs(section: number): { Lo: number, Hi: number, Has: { [string]: boolean } }
	local r = rungsOf[section]
	if not r then
		r = { Lo = math.huge, Hi = 0, Has = {} }
		for _, p in PetsConfig.List do
			if p.Section == section then
				local t = PetsConfig.Rarities[p.Rarity].Tier
				r.Lo, r.Hi, r.Has[p.Rarity] = math.min(r.Lo, t), math.max(r.Hi, t), true
			end
		end
		rungsOf[section] = r
	end
	return r
end

-- Day 17: the words a mutation is shown with (its Name; Cosmic shows as Midnight), and which pets an index clear needs:
-- every pet of the section but its rarest, the chase pet, a bonus (it held back the first clear and its pen space).
function PetsConfig.MutLabel(id: string?): string
	local m = PetsConfig.Mutations[id or ""]
	return if m and m.Name then m.Name else tostring(id or "")
end
function PetsConfig.NeededForIndexClear(def: any): boolean
	return not def.Exclusive and PetsConfig.Rarities[def.Rarity].Tier < rungs(def.Section).Hi
end

-- The ladder (owner, 2026-12-26: "First area should only have up to mythic. ... have it similar to a ladder and just scale upwards so for
-- example thunder should also have sacred and divine or something else kicks down the lowest one"; 2027-01-01: "Push divines to be after
-- thunder spire": the first one is in section 4): a section rolls the rarities of its own pets, five or six in a row, and every next section adds a rarer one or drops its lowest. Common to Mythic in 1, Eternal to Primordial in
-- 16; gate0 checks List against it. The rarest of a section is its chase pet.
-- The rare rung of a section: at and above it a roll is broadcast to the server, never auto-deleted, and what pity guarantees: the two
-- rarest of the section.
function PetsConfig.RareTier(section: number): number
	return math.max(PetsConfig.Rarities.Legendary.Tier, rungs(math.clamp(section, 1, #PetsConfig.SectionIncome)).Hi - 1)
end
-- How long a landing tells a pet (owner, 2026-12-26, after Snipe For Animals: the length follows the luck, not whether he has it): the chase pet
-- of a section gets the whole film every time, a new one of the rung below it too; any other new one the short film; one he has only its picture.
-- zone = the section it was caught in (2027-01-01: later sections give older pets too), its own without one
function PetsConfig.IsChase(speciesId: string, zone: number?): boolean
	local def = PetsConfig.ById[speciesId]
	return def ~= nil and not def.Exclusive and PetsConfig.Rarities[def.Rarity].Tier >= rungs(zone or def.Section).Hi
end
function PetsConfig.GetsWholeFilm(speciesId: string, isNew: boolean, zone: number?): boolean
	local def = PetsConfig.ById[speciesId]
	if not def or PetsConfig.IsChase(speciesId, zone) then
		return def ~= nil
	end
	return isNew and (def.Exclusive == true or PetsConfig.Rarities[def.Rarity].Tier >= PetsConfig.RareTier(zone or def.Section))
end
-- the rarest rarity a player may set to auto-delete (it still only deletes where it is under the section's rare rung)
function PetsConfig.MaxAutoDeleteTier(): number
	local hi = 0
	for section = 1, #PetsConfig.SectionIncome do
		hi = math.max(hi, PetsConfig.RareTier(section) - 1)
	end
	return hi
end

function PetsConfig.InWindow(section: number, rarity: string): boolean
	return rungs(section).Has[rarity] == true
end

-- Physical size roll (petModel:ScaleTo). Chance sums to 1. StatMult multiplies the four flying-pet stats (EquipStatsFor).
-- Day 11 (the owner asked for stronger modifiers): about 1 roll in 4 is now special in some way, and three merged pets are
-- worth more than the three alone.
-- Day 17 (owner: "sizes such as big, large, huge, massive, gigantic, gargantuan, titan, collosal make it up to 20x"):
-- nine sizes. Rank = place on the ladder. Shown = how much it multiplies the shown "1 in N" (LuckMath.ShownOneIn); uneven on
-- purpose, as the mutations' (owner, 2026-12-27: "make the modifiers wierd numbers like 3.4").
-- Pair = the size word's colours, top to bottom. Massive keeps the old Giant's income and stats (saved Giants load as
-- Massive). Owner, 2026-12-23: "Make the pet size modifier higher, think max of 5x - 7x the size": Scale runs to 7
-- (was 2.5); pay, stats, chances and shown odds are untouched. A pen draws what it has room for (PetsConfig.PenScales).
PetsConfig.SizeOrder = { "Normal", "Big", "Large", "Huge", "Massive", "Gigantic", "Gargantuan", "Titan", "Colossal" }
PetsConfig.Sizes = {
	Normal = { Rank = 1, Chance = 0.70, Scale = 1.0, IncomeMult = 1, StatMult = 1, Shown = 1, Pair = { rgb(255, 255, 255), rgb(220, 224, 232) } },
	Big = { Rank = 2, Chance = 0.12, Scale = 1.35, IncomeMult = 1.5, StatMult = 1.05, Shown = 2.3, Pair = { rgb(226, 255, 236), rgb(110, 224, 150) } },
	Large = { Rank = 3, Chance = 0.07, Scale = 1.75, IncomeMult = 2, StatMult = 1.1, Shown = 3.4, Pair = { rgb(222, 244, 255), rgb(100, 190, 255) } },
	Huge = { Rank = 4, Chance = 0.045, Scale = 2.25, IncomeMult = 3, StatMult = 1.15, Shown = 4.6, Pair = { rgb(236, 220, 255), rgb(170, 110, 255) } },
	Massive = { Rank = 5, Chance = 0.03, Scale = 2.9, IncomeMult = 4, StatMult = 1.25, Shown = 6.2, Pair = { rgb(255, 243, 168), rgb(244, 185, 63) } },
	Gigantic = { Rank = 6, Chance = 0.017, Scale = 3.6, IncomeMult = 6, StatMult = 1.32, Shown = 8.3, Pair = { rgb(255, 218, 170), rgb(255, 150, 60) } },
	Gargantuan = { Rank = 7, Chance = 0.01, Scale = 4.5, IncomeMult = 8, StatMult = 1.4, Shown = 11.4, Pair = { rgb(255, 195, 154), rgb(240, 98, 46) } },
	Titan = { Rank = 8, Chance = 0.005, Scale = 5.6, IncomeMult = 11, StatMult = 1.5, Shown = 15.3, Pair = { rgb(255, 184, 206), rgb(232, 48, 106) } },
	Colossal = { Rank = 9, Chance = 0.003, Scale = 7, IncomeMult = 15, StatMult = 1.6, Shown = 19.7, Pair = { rgb(255, 255, 255), rgb(70, 224, 255) } },
}
PetsConfig.SizeAlias = { Giant = "Massive" } -- saved before Day 17's nine sizes

-- the size three matching pets merge into: the smallest worth at least the three together, else Colossal; nil at Colossal
function PetsConfig.MergeSize(tier: string): string?
	local s = PetsConfig.Sizes[tier]
	if not s or tier == "Colossal" then
		return nil
	end
	for _, k in PetsConfig.SizeOrder do
		if PetsConfig.Sizes[k].IncomeMult >= 3 * s.IncomeMult then
			return k
		end
	end
	return "Colossal"
end

-- Sky Event mutation (rolled with EventsConfig.ModifierRollChance only while that event is active).
-- Name = display name. Shown (Day 17) = how much it multiplies the shown "1 in N" (owner: "modifiers make it 2x - 10x").
-- Tier = place on the variant ladder (1 = commonest; event mutations have none). IncomeMult stays
-- a whole number: the Odds screen prints it with %d.
PetsConfig.Mutations = {
	None = { Name = "None", Shown = 1, IncomeMult = 1, StatMult = 1, Color = Color3.fromRGB(255, 255, 255) },
	Solar = { Shown = 4.4, Name = "Solar", IncomeMult = 6, StatMult = 1.4, Color = Color3.fromRGB(255, 170, 40) },
	Storm = { Shown = 6.3, Name = "Storm", IncomeMult = 12, StatMult = 1.7, Color = Color3.fromRGB(60, 220, 255) },
	Eclipse = { Shown = 9.7, Name = "Eclipse", IncomeMult = 30, StatMult = 2.2, Color = Color3.fromRGB(140, 60, 220) },
	-- Boreas' three, only while Frostfall runs (EventsConfig.Frost, 2026-12-24)
	Flurry = { Shown = 4.1, Name = "Flurry", IncomeMult = 5, StatMult = 1.4, Color = Color3.fromRGB(205, 224, 255) },
	Blizzard = { Shown = 7.2, Name = "Blizzard", IncomeMult = 10, StatMult = 1.7, Color = Color3.fromRGB(70, 160, 255) },
	Borealis = { Shown = 9.6, Name = "Borealis", IncomeMult = 25, StatMult = 2.1, Color = Color3.fromRGB(80, 255, 190) },
	-- Variants (added 2026-12-07 on the user's request): recolours of the same model, rolled on every hatch.
	-- Day 13 (owner: more and stronger modifiers): six steps, each clearly stronger. The saved ids Golden / Rainbow /
	-- Cosmic stay, and none of them got weaker.
	Golden = { Shown = 2.1, Name = "Golden", Tier = 1, IncomeMult = 3, StatMult = 1.25, Color = Color3.fromRGB(255, 196, 50) },
	Emerald = { Shown = 3.2, Name = "Emerald", Tier = 2, IncomeMult = 4, StatMult = 1.35, Color = Color3.fromRGB(30, 215, 110) },
	Ruby = { Shown = 4.3, Name = "Ruby", Tier = 3, IncomeMult = 6, StatMult = 1.45, Color = Color3.fromRGB(225, 30, 70) },
	Diamond = { Shown = 5.6, Name = "Diamond", Tier = 4, IncomeMult = 8, StatMult = 1.6, Color = Color3.fromRGB(185, 242, 255) },
	Rainbow = { Shown = 7.4, Name = "Rainbow", Tier = 5, IncomeMult = 12, StatMult = 1.8, Color = Color3.fromRGB(255, 90, 200) },
	Cosmic = { Shown = 9.8, Name = "Midnight", Tier = 6, IncomeMult = 30, StatMult = 2.2, Color = Color3.fromRGB(40, 36, 110) }, -- Day 17: shown as Midnight (Cosmic is now a rarity); the Id stays for saves
}

-- Variant roll when no event mutation hit; rarest first, chances are independent of luck and rarity.
-- Owner, 2026-12-23: "Also increase odds for other mutations": all six up, the rare ones most; just under half of all
-- pets of section 1 get one (was about 1 in 3.2), and more in every later section (VariantPerSection). The shown "1 in N" factors above are the owner's own table and stay.
PetsConfig.Variants = {
	{ Id = "Cosmic", Chance = 0.015 },
	{ Id = "Rainbow", Chance = 0.045 },
	{ Id = "Diamond", Chance = 0.06 },
	{ Id = "Ruby", Chance = 0.08 },
	{ Id = "Emerald", Chance = 0.11 },
	{ Id = "Golden", Chance = 0.16 },
}

-- Active Equip Slot stats by rarity tier (index = Tier). The species Role stat gets RoleBoost x.
-- StardustPct / WingPowerPct / SpeedPct are percent bonuses; Luck is ADDITIVE luck (+0.10 = +10%).
PetsConfig.EquipStats = {
	StardustPct = { 5, 10, 20, 40, 80, 150, 170, 190, 215, 240, 265, 285, 300, 320, 340, 425 }, -- the 16th step is the Angel Capybara's alone
	WingPowerPct = { 5, 10, 20, 40, 80, 150, 170, 190, 215, 240, 265, 285, 300, 320, 340, 425 },
	SpeedPct = { 1, 2, 3, 5, 7, 9, 10, 10, 11, 11, 12, 12, 12, 13, 13, 16 },
	Luck = { 0.01, 0.02, 0.05, 0.10, 0.20, 0.35, 0.39, 0.43, 0.47, 0.51, 0.55, 0.58, 0.60, 0.63, 0.66, 0.83 },
}
PetsConfig.RoleBoost = 1.5
PetsConfig.BaseIncomePerSec = 1 -- Stardust/sec of a Normal, unmutated Common of section 1 in the pen
-- Day 11: a pet of a later section earns this many times more than the same rarity of section 1, so every new section is
-- worth reaching and a lucky early pet does not stay the best one for ever.
-- Day 17: kept as it was. The rarity windows only drop pets a player would not keep on a pedestal; cutting these by the
-- higher average roll also cut the kept top pets and slowed wings 9 from 29 to 37 min (tools/playtest_sim.py, 8 players).
PetsConfig.SectionIncome = { 1, 2, 5, 12, 30, 80, 200, 500, 1250, 3100, 7800, 19500, 49000, 122000, 305000, 760000 } -- Day 17 and 18: 10-16 continue x 2.5
PetsConfig.IndexStardustPctPerPet = 1.5 -- Pet Index: +1.5% Stardust per unique pet

-- Floor a Normal-size pet fills (the larger of width and length, studs, from assets/models/SculptPets/*.json): the size
-- the pedestal display clamps to.
-- Day 9: seconds a landing player falls from the stall to the ground before the pets walk up (client GroundReveal; the
-- server adds it to the reveal's length). 0 brings back the aerial reveal, where the pets catch the player in the sky.
PetsConfig.RevealPlunge = 1.6
-- Day 10: how a landing plays. "Wake" = a long fall, black, and waking up among the new pets in a themed place
-- (client WakeReveal); "Ground" = Day 9; "Aerial" = Day 3. Wake's beats in seconds after the 0.45 s stall; Rarities'
-- WakeSeconds is their sum from stamina 0 to the summary for one pet (FlightServer's auto-return follows it).
PetsConfig.RevealStyle = "Wake"
-- Row, RowPet: two or more pets stand in a row after the film of the first one (Pets/AllOfThem): 4 s and 1.3 s for each pet. Ask: how long PUT IN PEN and
-- CONTINUE wait for him before the game goes on by itself (UI/PenOffer)
PetsConfig.Wake = { Fall = 3.0, Fade = 0.3, Black = 0.6, Open = 2.0, Rise = 1.9, Greet = 0.9, Row = 4, RowPet = 1.3, Ask = 10, Extra = { 0, 0.3, 0.8, 1.5, 3.5, 5.0, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 5.9 }, SecretBlack = 0.8 }

-- Fly & Save Pets (owner, 2026-12-18): a landing no longer hands its pets out. The server rolls three, shows them as
-- masked storm clouds (the pets' species, sizes and rarity tiers, no odds or variant, nor which cloud holds which) and saves only the ones the player
-- rescues: PetGachaServer.OfferLanding, HubAction "ChooseRescue", docs/CONTRACTS.md section 13. false = a landing rolls
-- and saves its pets as before.
PetsConfig.StarterPet = "BalloonPiglet" -- every new profile's first landing gives it (FlightServer); gifts skip it
PetsConfig.RescueOffer = true
-- Slots: pets in an offer. Seconds: how long the offer stays open, counted from the landing; the fall film and half a second of clouds play
-- inside it. 60 since 2027-01-01 (was 50): a choice takes two taps now, the pet and the button under it, and he may change his mind.
-- CallBack: seconds after the result in which a Save All 3 the player asks for still brings back the pets that ran away; the
-- reveal (a film of up to 53 s, then the two buttons) and the row of two saved pets (Wake.Row) play inside it; what is left is his to look at the three
-- in (UI/CallBackCard).
-- Low, Best (owner, 2026-12-27: the clouds' colours go from cloud to cloud, "the chance for the user to get the lowest one is like
-- 1/10"): which pet a cloud holds is drawn by the server (PetGachaServer.DrawOrder). Low = how often the lowest of the three is won;
-- Best = how often it is the best of the other two. One pick: best 54 %, middle 36 %, lowest 10 %.
PetsConfig.Rescue = { Slots = 3, Seconds = 60, CallBack = 120, Low = 0.1, Best = 0.6 }

-- How long or wide each pet stands in studs at the size Normal: its own size by design, the rarer the bigger (docs/CREATURES.md).
-- tools/beasts_install.py writes a creature's number when it installs it.
PetsConfig.Footprint = {
	SkyChick = 7.30, CloudSlime = 6.55, WindBunny = 5.73, PrismFox = 10.53, SparkWolf = 10.69, OrbitDrone = 6.60,
	CloudPuppy = 9.16, SkyUnicorn = 8.20, ThunderOwl = 9.40, StarHamster = 6.89, AlienJelly = 8.66, GoldenRobin = 10.09,
	LightningGriffin = 8.25, MechaDog = 7.38, MoonRabbit = 7.40, GalaxyShark = 13.60, RainbowPegasus = 12.34, CraterGolem = 8.06,
	CosmicLion = 14.49, StormDragon = 13.42, AstroCat = 12.80, LunarWolf = 13.49, StarlightPhoenix = 11.98, NebulaDragon = 15.03,
	MagmaHound = 11.44, LavaTortoise = 14.26, PlasmaRex = 12.28, EmberWyrm = 7.36, SnowPenguin = 6.28, FrostYeti = 8.56,
	CrystalWhale = 16.90, AuroraStag = 10.62, HoverBot = 7.88, CyberAlien = 9.06, LaserPanther = 11.30, SaucerSquid = 9.48,
	-- Day 17 wave 1
	CloverLadybug = 5.69, BalloonPiglet = 9.27, ZephyrDragonfly = 11.44, SunrisePeacock = 8.09, GumdropFrog = 6.04, SherbetMacaw = 11.77,
	KaleidoChameleon = 10.98, SpectrumGlider = 11.98, StaticHedgehog = 8.47, CoilSnail = 8.54, TempestRhino = 12.59, TeslaEel = 6.50,
	RadarBat = 8.97, CometTadpole = 11.03, PlanetOtter = 10.06, VoyagerAlbatross = 14.74, DustArmadillo = 9.95, SlumberKoala = 5.00,
	LunaMoth = 8.24, SeleneSwan = 10.75, TwinkleSeahorse = 6.22, DipperPelican = 9.14, NovaCaterpillar = 7.94, MeteorManta = 12.85,
	CinderSalamander = 10.36, AshVulture = 11.53, BlazePanda = 10.98, DuneCamel = 11.47, RingletSeal = 8.96, HollyCardinal = 8.79,
	GlacierOx = 10.45, IcefallKoi = 16.88, NeonAxolotl = 12.91, CircuitCobra = 9.56, PhotonMantis = 10.59, BeamCow = 14.40,
	-- Day 17 wave 2
	LureAngler = 12.65, GravitonHippo = 11.84, VortexOctopus = 8.26, SingularitySerpent = 7.99, UmbraRaven = 9.05, QuasarPangolin = 16.63,
	SpiralNautilus = 13.68, VoidKitsune = 13.11, AmbrosiaBee = 8.60, HeraldRooster = 11.25, HalcyonKingfisher = 11.70, HerculesBeetle = 12.20,
	HopliteBoar = 12.47, ZeusEagle = 17.41, OracleDolphin = 13.16, MarbleCerberus = 15.12, PiscesTwins = 14.50, StarclawCrab = 10.23,
	ScorpioScorpion = 12.93, TaurusBull = 11.54, PolarisBear = 8.65, CapricornSeagoat = 7.51, AriesRam = 10.28, ZenithGiraffe = 9.25,
	-- Day 18 wave 3
	ClockworkCuckoo = 9.15, BygoneDodo = 9.98, PendulumAnkylo = 11.98, DialTriceratops = 14.19, SabreCub = 14.49, MillenniumCrane = 13.63,
	ParadoxPtero = 15.51, EpochMammoth = 12.93, RelicPlesio = 15.08, SapdropGecko = 10.64, DewdropCapybara = 9.56, FruitbeakToucan = 13.94,
	BlossomSloth = 12.35, SunfurMonkey = 9.21, LanternFirefly = 10.57, LeafsailAnt = 13.09, CrownQuetzal = 11.31, RunetailSquirrel = 12.48,
	BubblePuffer = 8.51, TidepoolPlatypus = 13.13, DeepjawCroc = 17.61, LanceSwordfish = 18.39, CoralFlamingo = 9.32, WishingStarfish = 9.80,
	HarlequinShrimp = 13.62, SunrayLionfish = 14.74, SirenManatee = 21.94, DaybreakSunfish = 7.99, EarthdiverBeaver = 11.75, LoomSpider = 12.00,
	NectarHummingbird = 10.63, DawnFalcon = 16.07, StarhopKangaroo = 13.45, SunbaskIguana = 17.16, RadiantLlama = 13.13, SunScarab = 22.43,
	-- the Release Bundle's pet (Exclusives): its spread wings
	AngelCapybara = 23.91,
	-- the pets of Frostfall (Exclusives), their spread wings too
	FrostMammoth = 13.53, SnowLeopard = 15.10,
	RimeWolf = 12.07,
	SnowOwlKnight = 9.94,
	KrampusRam = 7.31,
	FrozenHydra = 17.47,
	BlizzardTitan = 22.63,
	AuroraWyrm = 16.05,
	WinterEgg = 6.01,
	WinterEggSmall = 4.11,
} :: { [string]: number }

-- How big a pen draws its pets (owner, 2026-12-23: sizes up to 7x) and where each one stands. Side = the longest a pet gets
-- there in studs, Wide and Deep = the pen's grass, Gap = the studs between two of them. A pet that has the room stands
-- there in its true size; past that the steps between the sizes are squeezed (Least = how far at most), never cut, so a
-- bigger size always stands bigger; when they still do not fit, all of them get smaller by one factor. Worked out only from
-- what everybody can see of the pen, so every player sees the same.
-- 2026-12-27 (big creatures: they stood in one heap): every pet has a place of its own in rows across the pen, the tallest
-- rows at the back, the largest of a row at its sides. pets: any key -> { Species, Scale, Slot?, W?, L?, H? } (studs at
-- size Normal; without them a square of its Footprint). Returns the drawn scales and the places: X, Z = plot-local studs,
-- JX, JZ = how far it may step from there, Turn = how far it may turn then (radians), W, L = its own studs across and along.
-- 2026-12-28 (owner: "look at other games and how they do it"): they wander over the whole pen now (Pets/PenWalk), so two or more are packed as if the pen
-- were smaller by Roam each way: that much grass stays free to walk on. The places are only where they begin.
PetsConfig.PenRoom = { Side = 30, Wide = 32, Deep = 32, Gap = 1.2, Least = 0.21, Roam = 0.7 }
export type PenPlace = { X: number, Z: number, JX: number, JZ: number, Turn: number, W: number, L: number }
local function penRows(list: { any }, room: any): { any }?
	local rows, deep = {}, 0
	for _, p in list do -- the longest first, each into the first row with room for it
		local into = nil
		for _, r in rows do
			if r.wide + p.w <= room.Wide then
				into = r
				break
			end
		end
		if not into then
			into = { wide = 0, deep = p.l, high = 0, slot = p.slot }
			deep += p.l
			if p.w > room.Wide or deep > room.Deep then
				return nil
			end
			table.insert(rows, into)
		end
		table.insert(into, p)
		into.wide += p.w
		into.high = math.max(into.high, p.h)
	end
	return rows
end

function PetsConfig.PenScales(pets: { [any]: { Species: string, Scale: number, Slot: number?, W: number?, L: number?, H: number? } }): ({ [any]: number }, { [any]: PenPlace })
	local room, most = PetsConfig.PenRoom, PetsConfig.Sizes.Colossal.Scale
	local side, base, drawn = room.Side, 1, {}
	local rows: { any }? = nil
	local first = next(pets)
	local pack = if first ~= nil and next(pets, first) ~= nil then { Wide = room.Wide * room.Roam, Deep = room.Deep * room.Roam } else room
	repeat
		local list = {}
		for key, p in pets do
			local foot = PetsConfig.Footprint[p.Species] or 10
			local k = math.min(base, room.Side / (foot * most ^ room.Least)) -- the longest animals: so that their Colossal fits as well
			local d = k * math.max(1, p.Scale) ^ math.clamp(math.log(side / (foot * k)) / math.log(most), room.Least, 1)
			drawn[key] = d
			table.insert(list, { key = key, slot = p.Slot or (if type(key) == "number" then key else 0), w = (p.W or foot) * d + room.Gap, l = (p.L or foot) * d + room.Gap, h = (p.H or foot) * d })
		end
		table.sort(list, function(x, y)
			if x.l ~= y.l then
				return x.l > y.l
			end
			return x.slot < y.slot
		end)
		rows = penRows(list, pack)
		if side > 3 then
			side *= 0.93
		else
			base *= 0.97
		end
	until rows or base < 0.1
	local places: { [any]: PenPlace } = {}
	local lines, deep = rows or {}, 0
	table.sort(lines, function(x, y)
		if x.high ~= y.high then
			return x.high < y.high
		end
		return x.slot < y.slot
	end)
	for _, r in lines do
		deep += r.deep
	end
	local many = 0
	for _ in pets do
		many += 1
	end
	local gapZ = math.min((room.Deep - deep) / (#lines + 1), if many < 6 then 3 else 99) -- in a pen of a few the grass before the gate stays free: they stroll there
	local z = room.Deep / 2 - deep - (#lines + 1) * gapZ
	local before: { { number } } = {}
	for n, r in lines do -- from the gate to the back
		z += gapZ
		table.sort(r, function(x, y)
			if x.w * x.h ~= y.w * y.h then
				return x.w * x.h > y.w * y.h
			end
			return x.slot < y.slot
		end)
		local line, left, right = table.create(#r), 1, #r
		for i, p in ipairs(r) do -- the largest outermost, in every other row on the other side
			if (i + n) % 2 == 0 then
				line[left] = p
				left += 1
			else
				line[right] = p
				right -= 1
			end
		end
		local gapX = (room.Wide - r.wide) / (#r + 1)
		local least, aside, turned = math.huge, 0, false
		for _, back in { false, true } do -- nobody stands right behind another of the row before: the row turned round, or half a gap aside
			for _, s in { 0, -0.5, 0.5 } do
				local at, hidden = -room.Wide / 2 + s * gapX, 0.01 * math.abs(s)
				for i = 1, #r do
					local p = line[if back then #r + 1 - i else i]
					at += gapX
					for _, q in before do
						hidden += math.max(0, math.min(at + p.w, q[2]) - math.max(at, q[1]))
					end
					at += p.w
				end
				if hidden < least - 0.001 then
					least, aside, turned = hidden, s * gapX, back
				end
			end
		end
		table.clear(before)
		local x = -room.Wide / 2 + aside
		for i = 1, #r do
			local p = line[if turned then #r + 1 - i else i]
			x += gapX
			table.insert(before, { x, x + p.w })
			local w, l, sx, sz = p.w - room.Gap, p.l - room.Gap, gapX / 2, (r.deep - p.l + gapZ) / 2 -- sx, sz: what is free on each side
			local jx, jz, turn = math.min(sx / 2, 3), math.min(sz / 2, 3), 0.06
			while turn < 1.2 do
				local c, q = math.cos(turn + 0.05), math.sin(turn + 0.05)
				if (w * c + l * q - w) / 2 > sx - jx or (l * c + w * q - l) / 2 > sz - jz then
					break
				end
				turn += 0.05
			end
			places[p.key] = { X = x + p.w / 2, Z = z + r.deep / 2, JX = jx, JZ = jz, Turn = turn, W = w, L = l }
			x += p.w
		end
		z += r.deep
	end
	return drawn, places
end

-- How big a pet is beside its player, following him and in the crater after a rescue: Normal in its own size; a bigger one 15 studs
-- long at most, or half as big again (2026-12-23, sizes up to 7x: a true Colossal hid him and stood in the lens)
function PetsConfig.BesideScale(species: string, scale: number): number
	return math.min(scale, math.max(1 + (scale - 1) / 12, 15 / (PetsConfig.Footprint[species] or 10)))
end

local function c(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

PetsConfig.List = {
	-- Section 1: Breeze Valley (Day 17: eight species, rarest last)
	{ Id = "SkyChick", Name = "Sky Chick", Rarity = "Common", Section = 1, Role = "Stardust", Refs = { "REF-104", "REF-105" }, Colors = { Primary = c(255, 226, 92), Secondary = c(255, 250, 235), Accent = c(255, 150, 40) }, Flying = false },
	{ Id = "CloverLadybug", Name = "Clover Ladybug", Rarity = "Common", Section = 1, Role = "Luck", Refs = {}, Colors = { Primary = c(232, 58, 52), Secondary = c(40, 34, 44), Accent = c(120, 230, 70) }, Flying = true },
	{ Id = "WindBunny", Name = "Wind Bunny", Rarity = "Uncommon", Section = 1, Role = "Speed", Refs = { "REF-106", "REF-107" }, Colors = { Primary = c(200, 255, 225), Secondary = c(255, 255, 255), Accent = c(255, 160, 190) }, Flying = false },
	{ Id = "CloudPuppy", Name = "Cloud Puppy", Rarity = "Rare", Section = 1, Role = "Stardust", Refs = { "REF-108", "REF-109" }, Colors = { Primary = c(250, 250, 255), Secondary = c(190, 225, 255), Accent = c(90, 70, 60) }, Flying = false },
	{ Id = "GoldenRobin", Name = "Golden Robin", Rarity = "Epic", Section = 1, Role = "WingPower", Refs = { "REF-110", "REF-111" }, Colors = { Primary = c(255, 170, 40), Secondary = c(255, 220, 90), Accent = c(255, 90, 40) }, Flying = true },
	{ Id = "BalloonPiglet", Name = "Balloon Piglet", Rarity = "Legendary", Section = 1, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 170, 196), Secondary = c(255, 236, 240), Accent = c(90, 200, 255) }, Flying = true },
	{ Id = "SunrisePeacock", Name = "Sunrise Peacock", Rarity = "Legendary", Section = 1, Role = "Luck", Refs = {}, Colors = { Primary = c(255, 196, 70), Secondary = c(250, 248, 240), Accent = c(60, 215, 230) }, Flying = false },
	{ Id = "ZephyrDragonfly", Name = "Zephyr Dragonfly", Rarity = "Mythic", Section = 1, Role = "Speed", Refs = {}, Colors = { Primary = c(60, 215, 170), Secondary = c(215, 250, 255), Accent = c(255, 235, 120) }, Flying = true },
	-- Section 2: Rainbow Cloudlands (Day 17: eight species, rarest last)
	{ Id = "CloudSlime", Name = "Cloud Slime", Rarity = "Uncommon", Section = 2, Role = "Luck", Refs = { "REF-112", "REF-113" }, Colors = { Primary = c(255, 170, 220), Secondary = c(150, 210, 255), Accent = c(255, 255, 255) }, Flying = false },
	{ Id = "GumdropFrog", Name = "Gumdrop Frog", Rarity = "Uncommon", Section = 2, Role = "Speed", Refs = {}, Colors = { Primary = c(130, 240, 190), Secondary = c(255, 170, 210), Accent = c(255, 240, 130) }, Flying = false },
	{ Id = "PrismFox", Name = "Prism Fox", Rarity = "Rare", Section = 2, Role = "Speed", Refs = { "REF-114", "REF-115" }, Colors = { Primary = c(255, 128, 100), Secondary = c(90, 230, 240), Accent = c(255, 255, 255) }, Flying = false },
	{ Id = "SkyUnicorn", Name = "Sky Unicorn", Rarity = "Rare", Section = 2, Role = "Luck", Refs = { "REF-116", "REF-117" }, Colors = { Primary = c(255, 255, 255), Secondary = c(255, 180, 230), Accent = c(255, 210, 60) }, Flying = false },
	{ Id = "SherbetMacaw", Name = "Sherbet Macaw", Rarity = "Epic", Section = 2, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 96, 84), Secondary = c(255, 214, 70), Accent = c(70, 190, 255) }, Flying = true },
	{ Id = "RainbowPegasus", Name = "Rainbow Pegasus", Rarity = "Legendary", Section = 2, Role = "WingPower", Refs = { "REF-118", "REF-119" }, Colors = { Primary = c(255, 255, 255), Secondary = c(160, 220, 255), Accent = c(255, 120, 200) }, Flying = true },
	{ Id = "KaleidoChameleon", Name = "Kaleido Chameleon", Rarity = "Mythic", Section = 2, Role = "Stardust", Refs = {}, Colors = { Primary = c(120, 225, 110), Secondary = c(70, 200, 235), Accent = c(255, 226, 90) }, Flying = false },
	{ Id = "SpectrumGlider", Name = "Spectrum Glider", Rarity = "Sacred", Section = 2, Role = "Stardust", Refs = {}, Colors = { Primary = c(190, 170, 255), Secondary = c(255, 120, 200), Accent = c(110, 230, 255) }, Flying = true },
	-- Section 3: Thunder Spire (Day 17: eight species, rarest last)
	{ Id = "StaticHedgehog", Name = "Static Hedgehog", Rarity = "Rare", Section = 3, Role = "Stardust", Refs = {}, Colors = { Primary = c(246, 226, 184), Secondary = c(72, 68, 100), Accent = c(255, 230, 40) }, Flying = false },
	{ Id = "CoilSnail", Name = "Coil Snail", Rarity = "Rare", Section = 3, Role = "Luck", Refs = {}, Colors = { Primary = c(255, 196, 120), Secondary = c(190, 120, 70), Accent = c(60, 230, 255) }, Flying = false },
	{ Id = "SparkWolf", Name = "Spark Wolf", Rarity = "Epic", Section = 3, Role = "Speed", Refs = { "REF-120", "REF-121" }, Colors = { Primary = c(60, 150, 255), Secondary = c(200, 230, 255), Accent = c(255, 230, 40) }, Flying = false },
	{ Id = "ThunderOwl", Name = "Thunder Owl", Rarity = "Epic", Section = 3, Role = "Luck", Refs = { "REF-122", "REF-123" }, Colors = { Primary = c(40, 60, 130), Secondary = c(255, 200, 60), Accent = c(60, 230, 255) }, Flying = true },
	{ Id = "LightningGriffin", Name = "Lightning Griffin", Rarity = "Legendary", Section = 3, Role = "WingPower", Refs = { "REF-124", "REF-125" }, Colors = { Primary = c(70, 150, 255), Secondary = c(255, 205, 60), Accent = c(255, 255, 255) }, Flying = true },
	{ Id = "TempestRhino", Name = "Tempest Rhino", Rarity = "Mythic", Section = 3, Role = "Speed", Refs = {}, Colors = { Primary = c(104, 128, 184), Secondary = c(216, 230, 250), Accent = c(70, 230, 255) }, Flying = false },
	{ Id = "StormDragon", Name = "Storm Dragon", Rarity = "Sacred", Section = 3, Role = "WingPower", Refs = { "REF-126", "REF-127" }, Colors = { Primary = c(60, 220, 240), Secondary = c(200, 210, 225), Accent = c(255, 240, 80) }, Flying = true },
	{ Id = "TeslaEel", Name = "Tesla Eel", Rarity = "Mythic", Section = 3, Role = "Stardust", Refs = {}, Colors = { Primary = c(255, 232, 70), Secondary = c(44, 52, 120), Accent = c(90, 240, 255) }, Flying = true },
	-- Section 4: Starlight Orbit (Day 17: eight species, rarest last)
	{ Id = "RadarBat", Name = "Radar Bat", Rarity = "Epic", Section = 4, Role = "WingPower", Refs = {}, Colors = { Primary = c(176, 160, 255), Secondary = c(240, 244, 255), Accent = c(60, 230, 255) }, Flying = true },
	{ Id = "CometTadpole", Name = "Comet Tadpole", Rarity = "Epic", Section = 4, Role = "Speed", Refs = {}, Colors = { Primary = c(140, 230, 255), Secondary = c(255, 255, 255), Accent = c(255, 226, 90) }, Flying = true },
	{ Id = "OrbitDrone", Name = "Orbit Drone", Rarity = "Legendary", Section = 4, Role = "Stardust", Refs = { "REF-128", "REF-129" }, Colors = { Primary = c(245, 248, 255), Secondary = c(60, 230, 255), Accent = c(40, 50, 70) }, Flying = true },
	{ Id = "StarHamster", Name = "Star Hamster", Rarity = "Legendary", Section = 4, Role = "Stardust", Refs = { "REF-130", "REF-131" }, Colors = { Primary = c(255, 160, 70), Secondary = c(255, 240, 215), Accent = c(170, 230, 255) }, Flying = true },
	{ Id = "MechaDog", Name = "Mecha Dog", Rarity = "Mythic", Section = 4, Role = "Speed", Refs = { "REF-132", "REF-133" }, Colors = { Primary = c(245, 248, 255), Secondary = c(40, 90, 220), Accent = c(60, 230, 255) }, Flying = false },
	{ Id = "PlanetOtter", Name = "Planet Otter", Rarity = "Mythic", Section = 4, Role = "Luck", Refs = {}, Colors = { Primary = c(64, 128, 178), Secondary = c(240, 232, 214), Accent = c(60, 230, 255) }, Flying = true },
	{ Id = "AstroCat", Name = "Astro Prowler", Rarity = "Sacred", Section = 4, Role = "Luck", Refs = { "REF-134", "REF-135" }, Colors = { Primary = c(70, 60, 120), Secondary = c(250, 250, 255), Accent = c(90, 240, 255) }, Flying = true },
	{ Id = "VoyagerAlbatross", Name = "Voyager Albatross", Rarity = "Divine", Section = 4, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 204, 84), Secondary = c(250, 250, 255), Accent = c(60, 200, 255) }, Flying = true },
	-- Section 5: Lunar Crater (Day 17: eight species, rarest last)
	{ Id = "DustArmadillo", Name = "Dust Armadillo", Rarity = "Epic", Section = 5, Role = "Speed", Refs = {}, Colors = { Primary = c(232, 200, 170), Secondary = c(150, 130, 150), Accent = c(140, 230, 255) }, Flying = false },
	{ Id = "SlumberKoala", Name = "Slumber Koala", Rarity = "Epic", Section = 5, Role = "Luck", Refs = {}, Colors = { Primary = c(176, 160, 214), Secondary = c(240, 240, 250), Accent = c(255, 226, 120) }, Flying = false },
	{ Id = "AlienJelly", Name = "Alien Jelly", Rarity = "Legendary", Section = 5, Role = "Luck", Refs = { "REF-136", "REF-137" }, Colors = { Primary = c(140, 255, 80), Secondary = c(60, 230, 255), Accent = c(255, 255, 255) }, Flying = true },
	{ Id = "LunaMoth", Name = "Luna Moth", Rarity = "Legendary", Section = 5, Role = "WingPower", Refs = {}, Colors = { Primary = c(190, 245, 170), Secondary = c(255, 250, 225), Accent = c(255, 150, 200) }, Flying = true },
	{ Id = "MoonRabbit", Name = "Moon Rabbit", Rarity = "Mythic", Section = 5, Role = "Stardust", Refs = { "REF-138", "REF-139" }, Colors = { Primary = c(235, 240, 255), Secondary = c(160, 200, 255), Accent = c(255, 220, 90) }, Flying = false },
	{ Id = "CraterGolem", Name = "Crater Golem", Rarity = "Sacred", Section = 5, Role = "Stardust", Refs = { "REF-140", "REF-141" }, Colors = { Primary = c(150, 150, 165), Secondary = c(60, 160, 255), Accent = c(140, 230, 255) }, Flying = false },
	{ Id = "LunarWolf", Name = "Lunar Wolf", Rarity = "Divine", Section = 5, Role = "Speed", Refs = { "REF-142", "REF-143" }, Colors = { Primary = c(200, 205, 235), Secondary = c(70, 60, 150), Accent = c(255, 230, 120) }, Flying = false },
	{ Id = "SeleneSwan", Name = "Selene Swan", Rarity = "Celestial", Section = 5, Role = "WingPower", Refs = {}, Colors = { Primary = c(248, 250, 255), Secondary = c(150, 190, 255), Accent = c(255, 226, 130) }, Flying = true },
	-- Section 6: Zodiac Nebula (Day 17: eight species, rarest last)
	{ Id = "TwinkleSeahorse", Name = "Twinkle Seahorse", Rarity = "Legendary", Section = 6, Role = "Luck", Refs = {}, Colors = { Primary = c(255, 124, 150), Secondary = c(150, 90, 220), Accent = c(255, 214, 90) }, Flying = true },
	{ Id = "DipperPelican", Name = "Dipper Pelican", Rarity = "Legendary", Section = 6, Role = "Stardust", Refs = {}, Colors = { Primary = c(250, 240, 246), Secondary = c(255, 176, 70), Accent = c(150, 90, 230) }, Flying = true },
	{ Id = "NovaCaterpillar", Name = "Nova Caterpillar", Rarity = "Mythic", Section = 6, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 150, 80), Secondary = c(255, 90, 190), Accent = c(255, 250, 230) }, Flying = false },
	{ Id = "MeteorManta", Name = "Meteor Manta", Rarity = "Mythic", Section = 6, Role = "Speed", Refs = {}, Colors = { Primary = c(110, 240, 200), Secondary = c(255, 250, 240), Accent = c(255, 120, 90) }, Flying = true },
	{ Id = "GalaxyShark", Name = "Galaxy Shark", Rarity = "Sacred", Section = 6, Role = "Speed", Refs = { "REF-144", "REF-145" }, Colors = { Primary = c(110, 60, 200), Secondary = c(255, 90, 200), Accent = c(255, 255, 255) }, Flying = true },
	{ Id = "CosmicLion", Name = "Cosmic Lion", Rarity = "Sacred", Section = 6, Role = "Stardust", Refs = { "REF-146", "REF-147" }, Colors = { Primary = c(255, 195, 60), Secondary = c(120, 60, 200), Accent = c(255, 120, 230) }, Flying = false },
	{ Id = "StarlightPhoenix", Name = "Starlight Phoenix", Rarity = "Divine", Section = 6, Role = "WingPower", Refs = { "REF-148", "REF-149" }, Colors = { Primary = c(255, 70, 190), Secondary = c(255, 200, 60), Accent = c(255, 255, 255) }, Flying = true },
	{ Id = "NebulaDragon", Name = "Nebula Dragon", Rarity = "Celestial", Section = 6, Role = "Luck", Refs = { "REF-150", "REF-151" }, Colors = { Primary = c(100, 50, 180), Secondary = c(255, 200, 70), Accent = c(255, 110, 240) }, Flying = true },
	-- Section 7: Mars Magma Core (Day 16) (Day 17: eight species, rarest last)
	{ Id = "CinderSalamander", Name = "Cinder Salamander", Rarity = "Legendary", Section = 7, Role = "Speed", Refs = {}, Colors = { Primary = c(255, 186, 40), Secondary = c(44, 34, 40), Accent = c(255, 96, 30) }, Flying = false },
	{ Id = "AshVulture", Name = "Ash Vulture", Rarity = "Legendary", Section = 7, Role = "WingPower", Refs = {}, Colors = { Primary = c(206, 196, 190), Secondary = c(70, 56, 60), Accent = c(255, 90, 50) }, Flying = true },
	{ Id = "BlazePanda", Name = "Blaze Panda", Rarity = "Mythic", Section = 7, Role = "Luck", Refs = {}, Colors = { Primary = c(236, 110, 50), Secondary = c(255, 240, 220), Accent = c(255, 214, 80) }, Flying = false },
	{ Id = "DuneCamel", Name = "Dune Camel", Rarity = "Mythic", Section = 7, Role = "Stardust", Refs = {}, Colors = { Primary = c(236, 180, 112), Secondary = c(150, 84, 60), Accent = c(255, 130, 40) }, Flying = false },
	{ Id = "MagmaHound", Name = "Magma Hound", Rarity = "Sacred", Section = 7, Role = "Speed", Refs = { "REF-200" }, Colors = { Primary = c(60, 40, 45), Secondary = c(255, 120, 40), Accent = c(255, 220, 80) }, Flying = false },
	{ Id = "LavaTortoise", Name = "Lava Tortoise", Rarity = "Divine", Section = 7, Role = "Stardust", Refs = { "REF-198" }, Colors = { Primary = c(90, 60, 50), Secondary = c(255, 100, 30), Accent = c(255, 200, 60) }, Flying = false },
	{ Id = "PlasmaRex", Name = "Plasma Rex", Rarity = "Celestial", Section = 7, Role = "WingPower", Refs = { "REF-200" }, Colors = { Primary = c(200, 50, 40), Secondary = c(255, 170, 60), Accent = c(255, 240, 120) }, Flying = false },
	{ Id = "EmberWyrm", Name = "Ember Wyrm", Rarity = "Eternal", Section = 7, Role = "Luck", Refs = { "REF-199" }, Colors = { Primary = c(40, 20, 30), Secondary = c(255, 90, 30), Accent = c(255, 230, 90) }, Flying = true },
	-- Section 8: Saturnian Ice Rings (Day 17: eight species, rarest last)
	{ Id = "RingletSeal", Name = "Ringlet Seal", Rarity = "Mythic", Section = 8, Role = "Luck", Refs = {}, Colors = { Primary = c(255, 240, 196), Secondary = c(236, 214, 160), Accent = c(255, 210, 90) }, Flying = false },
	{ Id = "HollyCardinal", Name = "Holly Cardinal", Rarity = "Mythic", Section = 8, Role = "WingPower", Refs = {}, Colors = { Primary = c(228, 44, 52), Secondary = c(44, 36, 48), Accent = c(240, 250, 255) }, Flying = true },
	{ Id = "GlacierOx", Name = "Glacier Ox", Rarity = "Sacred", Section = 8, Role = "Stardust", Refs = {}, Colors = { Primary = c(184, 118, 72), Secondary = c(250, 236, 214), Accent = c(150, 230, 255) }, Flying = false },
	{ Id = "IcefallKoi", Name = "Icefall Koi", Rarity = "Sacred", Section = 8, Role = "Speed", Refs = {}, Colors = { Primary = c(255, 112, 50), Secondary = c(252, 252, 255), Accent = c(255, 214, 90) }, Flying = true },
	{ Id = "SnowPenguin", Name = "Snow Penguin", Rarity = "Divine", Section = 8, Role = "Stardust", Refs = { "REF-202" }, Colors = { Primary = c(40, 60, 110), Secondary = c(245, 250, 255), Accent = c(255, 200, 60) }, Flying = false },
	{ Id = "FrostYeti", Name = "Frost Yeti", Rarity = "Divine", Section = 8, Role = "WingPower", Refs = { "REF-203" }, Colors = { Primary = c(235, 245, 255), Secondary = c(120, 200, 255), Accent = c(70, 90, 160) }, Flying = false },
	{ Id = "CrystalWhale", Name = "Crystal Whale", Rarity = "Celestial", Section = 8, Role = "Luck", Refs = { "REF-203" }, Colors = { Primary = c(120, 210, 255), Secondary = c(230, 250, 255), Accent = c(255, 215, 90) }, Flying = true },
	{ Id = "AuroraStag", Name = "Aurora Stag", Rarity = "Eternal", Section = 8, Role = "Speed", Refs = { "REF-201" }, Colors = { Primary = c(200, 230, 255), Secondary = c(90, 255, 220), Accent = c(200, 120, 255) }, Flying = false },
	-- Section 9: Cyber Mothership (Day 17: eight species, rarest last)
	{ Id = "HoverBot", Name = "Hover Bot", Rarity = "Mythic", Section = 9, Role = "Luck", Refs = { "REF-206" }, Colors = { Primary = c(230, 235, 245), Secondary = c(60, 255, 140), Accent = c(150, 80, 255) }, Flying = true },
	{ Id = "NeonAxolotl", Name = "Neon Axolotl", Rarity = "Mythic", Section = 9, Role = "Stardust", Refs = {}, Colors = { Primary = c(255, 150, 200), Secondary = c(120, 255, 170), Accent = c(255, 255, 255) }, Flying = false },
	{ Id = "CyberAlien", Name = "Cyber Alien", Rarity = "Sacred", Section = 9, Role = "Stardust", Refs = { "REF-206" }, Colors = { Primary = c(120, 240, 140), Secondary = c(60, 40, 120), Accent = c(60, 255, 200) }, Flying = false },
	{ Id = "LaserPanther", Name = "Laser Panther", Rarity = "Sacred", Section = 9, Role = "Speed", Refs = { "REF-204" }, Colors = { Primary = c(30, 30, 50), Secondary = c(170, 80, 255), Accent = c(60, 255, 150) }, Flying = false },
	{ Id = "CircuitCobra", Name = "Circuit Cobra", Rarity = "Divine", Section = 9, Role = "Luck", Refs = {}, Colors = { Primary = c(44, 34, 92), Secondary = c(90, 255, 150), Accent = c(176, 96, 255) }, Flying = false },
	{ Id = "PhotonMantis", Name = "Photon Mantis", Rarity = "Celestial", Section = 9, Role = "Speed", Refs = {}, Colors = { Primary = c(150, 255, 96), Secondary = c(226, 232, 244), Accent = c(90, 230, 255) }, Flying = false },
	{ Id = "BeamCow", Name = "Beam Cow", Rarity = "Eternal", Section = 9, Role = "WingPower", Refs = {}, Colors = { Primary = c(250, 250, 252), Secondary = c(40, 38, 60), Accent = c(90, 255, 150) }, Flying = false },
	{ Id = "SaucerSquid", Name = "Saucer Squid", Rarity = "Cosmic", Section = 9, Role = "WingPower", Refs = { "REF-205" }, Colors = { Primary = c(90, 70, 180), Secondary = c(60, 255, 160), Accent = c(255, 255, 255) }, Flying = true },
	-- Section 10: Event Horizon (Day 17 wave 2, rarest last)
	{ Id = "LureAngler", Name = "Lure Angler", Rarity = "Sacred", Section = 10, Role = "Luck", Refs = {}, Colors = { Primary = c(236, 120, 56), Secondary = c(60, 34, 60), Accent = c(255, 226, 110) }, Flying = true },
	{ Id = "GravitonHippo", Name = "Graviton Hippo", Rarity = "Sacred", Section = 10, Role = "Stardust", Refs = {}, Colors = { Primary = c(176, 186, 214), Secondary = c(255, 196, 214), Accent = c(255, 184, 64) }, Flying = false },
	{ Id = "VortexOctopus", Name = "Vortex Octopus", Rarity = "Divine", Section = 10, Role = "Stardust", Refs = {}, Colors = { Primary = c(124, 76, 232), Secondary = c(255, 120, 210), Accent = c(255, 236, 150) }, Flying = true },
	{ Id = "SingularitySerpent", Name = "Singularity Serpent", Rarity = "Divine", Section = 10, Role = "Speed", Refs = {}, Colors = { Primary = c(255, 222, 120), Secondary = c(26, 20, 40), Accent = c(150, 90, 255) }, Flying = true },
	{ Id = "UmbraRaven", Name = "Umbra Raven", Rarity = "Celestial", Section = 10, Role = "WingPower", Refs = {}, Colors = { Primary = c(34, 28, 58), Secondary = c(110, 70, 220), Accent = c(255, 190, 70) }, Flying = true },
	{ Id = "QuasarPangolin", Name = "Quasar Pangolin", Rarity = "Celestial", Section = 10, Role = "Luck", Refs = {}, Colors = { Primary = c(64, 84, 206), Secondary = c(150, 200, 255), Accent = c(255, 236, 150) }, Flying = false },
	{ Id = "SpiralNautilus", Name = "Spiral Nautilus", Rarity = "Eternal", Section = 10, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 168, 110), Secondary = c(250, 240, 226), Accent = c(255, 226, 120) }, Flying = true },
	{ Id = "VoidKitsune", Name = "Void Kitsune", Rarity = "Cosmic", Section = 10, Role = "Speed", Refs = {}, Colors = { Primary = c(246, 242, 255), Secondary = c(150, 90, 255), Accent = c(255, 200, 80) }, Flying = false },
	-- Section 11: Mount Olympus (Day 17 wave 2, rarest last)
	{ Id = "AmbrosiaBee", Name = "Ambrosia Bee", Rarity = "Sacred", Section = 11, Role = "Stardust", Refs = {}, Colors = { Primary = c(255, 206, 60), Secondary = c(60, 44, 40), Accent = c(255, 250, 235) }, Flying = true },
	{ Id = "HeraldRooster", Name = "Herald Rooster", Rarity = "Sacred", Section = 11, Role = "Speed", Refs = {}, Colors = { Primary = c(226, 88, 58), Secondary = c(255, 214, 90), Accent = c(250, 250, 245) }, Flying = false },
	{ Id = "HalcyonKingfisher", Name = "Halcyon Kingfisher", Rarity = "Divine", Section = 11, Role = "Luck", Refs = {}, Colors = { Primary = c(40, 196, 230), Secondary = c(255, 150, 70), Accent = c(250, 250, 255) }, Flying = true },
	{ Id = "HerculesBeetle", Name = "Hercules Beetle", Rarity = "Divine", Section = 11, Role = "WingPower", Refs = {}, Colors = { Primary = c(206, 196, 84), Secondary = c(44, 40, 50), Accent = c(255, 240, 200) }, Flying = false },
	{ Id = "HopliteBoar", Name = "Hoplite Boar", Rarity = "Celestial", Section = 11, Role = "Stardust", Refs = {}, Colors = { Primary = c(52, 40, 46), Secondary = c(214, 112, 62), Accent = c(70, 160, 255) }, Flying = false },
	{ Id = "ZeusEagle", Name = "Zeus Eagle", Rarity = "Eternal", Section = 11, Role = "WingPower", Refs = {}, Colors = { Primary = c(70, 120, 225), Secondary = c(250, 250, 255), Accent = c(255, 236, 110) }, Flying = true },
	{ Id = "OracleDolphin", Name = "Oracle Dolphin", Rarity = "Cosmic", Section = 11, Role = "Luck", Refs = {}, Colors = { Primary = c(255, 214, 224), Secondary = c(255, 250, 245), Accent = c(255, 206, 70) }, Flying = true },
	{ Id = "MarbleCerberus", Name = "Marble Cerberus", Rarity = "Supreme", Section = 11, Role = "Speed", Refs = {}, Colors = { Primary = c(246, 242, 234), Secondary = c(80, 170, 255), Accent = c(255, 206, 70) }, Flying = false },
	-- Section 12: Astral Pantheon (Day 17 wave 2, rarest last)
	{ Id = "PiscesTwins", Name = "Pisces Twins", Rarity = "Divine", Section = 12, Role = "Luck", Refs = {}, Colors = { Primary = c(120, 230, 220), Secondary = c(255, 170, 190), Accent = c(255, 240, 170) }, Flying = true },
	{ Id = "StarclawCrab", Name = "Starclaw Crab", Rarity = "Divine", Section = 12, Role = "Stardust", Refs = {}, Colors = { Primary = c(255, 108, 86), Secondary = c(255, 226, 200), Accent = c(120, 240, 255) }, Flying = false },
	{ Id = "ScorpioScorpion", Name = "Scorpio Scorpion", Rarity = "Celestial", Section = 12, Role = "Speed", Refs = {}, Colors = { Primary = c(96, 76, 214), Secondary = c(40, 36, 90), Accent = c(255, 70, 64) }, Flying = false },
	{ Id = "TaurusBull", Name = "Taurus Bull", Rarity = "Celestial", Section = 12, Role = "WingPower", Refs = {}, Colors = { Primary = c(246, 246, 252), Secondary = c(44, 64, 156), Accent = c(255, 206, 80) }, Flying = false },
	{ Id = "PolarisBear", Name = "Polaris Bear", Rarity = "Eternal", Section = 12, Role = "Luck", Refs = {}, Colors = { Primary = c(32, 46, 112), Secondary = c(120, 170, 255), Accent = c(255, 240, 170) }, Flying = false },
	{ Id = "CapricornSeagoat", Name = "Capricorn Seagoat", Rarity = "Eternal", Section = 12, Role = "Speed", Refs = {}, Colors = { Primary = c(40, 196, 176), Secondary = c(240, 250, 248), Accent = c(170, 120, 255) }, Flying = true },
	{ Id = "AriesRam", Name = "Aries Ram", Rarity = "Cosmic", Section = 12, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 206, 70), Secondary = c(255, 240, 212), Accent = c(255, 110, 120) }, Flying = false },
	{ Id = "ZenithGiraffe", Name = "Zenith Giraffe", Rarity = "Supreme", Section = 12, Role = "Stardust", Refs = {}, Colors = { Primary = c(255, 168, 104), Secondary = c(250, 250, 255), Accent = c(120, 230, 255) }, Flying = false },
	-- Section 13: Chrono Sanctum (rarest last)
	{ Id = "ClockworkCuckoo", Name = "Clockwork Cuckoo", Rarity = "Divine", Section = 13, Role = "Luck", Refs = {}, Colors = { Primary = c(60, 190, 200), Secondary = c(250, 244, 230), Accent = c(255, 236, 170) }, Flying = false },
	{ Id = "BygoneDodo", Name = "Bygone Dodo", Rarity = "Divine", Section = 13, Role = "Stardust", Refs = {}, Colors = { Primary = c(150, 172, 206), Secondary = c(250, 240, 220), Accent = c(255, 206, 90) }, Flying = false },
	{ Id = "PendulumAnkylo", Name = "Pendulum Ankylo", Rarity = "Celestial", Section = 13, Role = "WingPower", Refs = {}, Colors = { Primary = c(22, 108, 118), Secondary = c(200, 140, 70), Accent = c(64, 224, 200) }, Flying = false },
	{ Id = "DialTriceratops", Name = "Dial Triceratops", Rarity = "Celestial", Section = 13, Role = "Stardust", Refs = {}, Colors = { Primary = c(110, 228, 170), Secondary = c(250, 246, 230), Accent = c(60, 150, 255) }, Flying = false },
	{ Id = "SabreCub", Name = "Sabre Cub", Rarity = "Eternal", Section = 13, Role = "Speed", Refs = {}, Colors = { Primary = c(255, 214, 140), Secondary = c(255, 250, 240), Accent = c(64, 224, 200) }, Flying = false },
	{ Id = "MillenniumCrane", Name = "Millennium Crane", Rarity = "Eternal", Section = 13, Role = "Luck", Refs = {}, Colors = { Primary = c(250, 250, 252), Secondary = c(36, 36, 52), Accent = c(255, 214, 110) }, Flying = false },
	{ Id = "ParadoxPtero", Name = "Paradox Ptero", Rarity = "Cosmic", Section = 13, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 160, 70), Secondary = c(250, 240, 214), Accent = c(160, 255, 110) }, Flying = true },
	{ Id = "EpochMammoth", Name = "Epoch Mammoth", Rarity = "Supreme", Section = 13, Role = "Stardust", Refs = {}, Colors = { Primary = c(44, 36, 52), Secondary = c(255, 206, 90), Accent = c(64, 224, 200) }, Flying = false },
	{ Id = "RelicPlesio", Name = "Relic Plesio", Rarity = "Secret", Section = 13, Role = "Speed", Refs = {}, Colors = { Primary = c(90, 230, 210), Secondary = c(255, 226, 130), Accent = c(255, 255, 240) }, Flying = true },
	-- Section 14: World Tree (rarest last)
	{ Id = "SapdropGecko", Name = "Sapdrop Gecko", Rarity = "Celestial", Section = 14, Role = "Speed", Refs = {}, Colors = { Primary = c(40, 150, 235), Secondary = c(255, 236, 200), Accent = c(255, 196, 70) }, Flying = false },
	{ Id = "DewdropCapybara", Name = "Dewdrop Capybara", Rarity = "Celestial", Section = 14, Role = "Luck", Refs = {}, Colors = { Primary = c(206, 164, 110), Secondary = c(250, 236, 200), Accent = c(120, 230, 255) }, Flying = false },
	{ Id = "FruitbeakToucan", Name = "Fruitbeak Toucan", Rarity = "Eternal", Section = 14, Role = "WingPower", Refs = {}, Colors = { Primary = c(30, 34, 60), Secondary = c(255, 170, 40), Accent = c(120, 220, 90) }, Flying = true },
	{ Id = "BlossomSloth", Name = "Blossom Sloth", Rarity = "Eternal", Section = 14, Role = "Luck", Refs = {}, Colors = { Primary = c(130, 200, 124), Secondary = c(240, 232, 206), Accent = c(255, 150, 200) }, Flying = true },
	{ Id = "SunfurMonkey", Name = "Sunfur Monkey", Rarity = "Cosmic", Section = 14, Role = "Speed", Refs = {}, Colors = { Primary = c(255, 190, 70), Secondary = c(120, 180, 255), Accent = c(255, 250, 200) }, Flying = false },
	{ Id = "LanternFirefly", Name = "Lantern Firefly", Rarity = "Cosmic", Section = 14, Role = "Luck", Refs = {}, Colors = { Primary = c(190, 255, 90), Secondary = c(50, 60, 70), Accent = c(255, 240, 150) }, Flying = true },
	{ Id = "LeafsailAnt", Name = "Leafsail Ant", Rarity = "Supreme", Section = 14, Role = "Stardust", Refs = {}, Colors = { Primary = c(236, 72, 60), Secondary = c(160, 255, 90), Accent = c(255, 230, 120) }, Flying = false },
	{ Id = "CrownQuetzal", Name = "Crown Quetzal", Rarity = "Supreme", Section = 14, Role = "WingPower", Refs = {}, Colors = { Primary = c(246, 250, 244), Secondary = c(40, 200, 130), Accent = c(255, 206, 90) }, Flying = true },
	{ Id = "RunetailSquirrel", Name = "Runetail Squirrel", Rarity = "Secret", Section = 14, Role = "Stardust", Refs = {}, Colors = { Primary = c(255, 160, 60), Secondary = c(255, 244, 220), Accent = c(140, 255, 170) }, Flying = false },
	-- Section 15: Starsea Lagoon (rarest last)
	{ Id = "BubblePuffer", Name = "Bubble Puffer", Rarity = "Celestial", Section = 15, Role = "WingPower", Refs = {}, Colors = { Primary = c(124, 232, 222), Secondary = c(250, 250, 245), Accent = c(170, 120, 255) }, Flying = true },
	{ Id = "TidepoolPlatypus", Name = "Tidepool Platypus", Rarity = "Celestial", Section = 15, Role = "Stardust", Refs = {}, Colors = { Primary = c(60, 150, 196), Secondary = c(255, 176, 70), Accent = c(255, 240, 170) }, Flying = false },
	{ Id = "DeepjawCroc", Name = "Deepjaw Croc", Rarity = "Eternal", Section = 15, Role = "Speed", Refs = {}, Colors = { Primary = c(20, 110, 82), Secondary = c(200, 230, 150), Accent = c(90, 240, 255) }, Flying = false },
	{ Id = "LanceSwordfish", Name = "Lance Swordfish", Rarity = "Eternal", Section = 15, Role = "Speed", Refs = {}, Colors = { Primary = c(70, 130, 255), Secondary = c(236, 244, 255), Accent = c(255, 240, 150) }, Flying = true },
	{ Id = "CoralFlamingo", Name = "Coral Flamingo", Rarity = "Cosmic", Section = 15, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 130, 160), Secondary = c(255, 236, 230), Accent = c(255, 214, 110) }, Flying = false },
	{ Id = "WishingStarfish", Name = "Wishing Starfish", Rarity = "Cosmic", Section = 15, Role = "Luck", Refs = {}, Colors = { Primary = c(255, 236, 170), Secondary = c(255, 255, 245), Accent = c(90, 240, 255) }, Flying = false },
	{ Id = "HarlequinShrimp", Name = "Harlequin Shrimp", Rarity = "Supreme", Section = 15, Role = "Speed", Refs = {}, Colors = { Primary = c(150, 240, 96), Secondary = c(255, 140, 50), Accent = c(255, 255, 255) }, Flying = false },
	{ Id = "SunrayLionfish", Name = "Sunray Lionfish", Rarity = "Secret", Section = 15, Role = "Stardust", Refs = {}, Colors = { Primary = c(250, 246, 238), Secondary = c(255, 206, 90), Accent = c(255, 120, 110) }, Flying = true },
	{ Id = "SirenManatee", Name = "Siren Manatee", Rarity = "Ascended", Section = 15, Role = "Luck", Refs = {}, Colors = { Primary = c(22, 122, 126), Secondary = c(204, 62, 92), Accent = c(134, 255, 226) }, Flying = true },
	-- Section 16: First Light (rarest last)
	{ Id = "DaybreakSunfish", Name = "Daybreak Sunfish", Rarity = "Eternal", Section = 16, Role = "Stardust", Refs = {}, Colors = { Primary = c(190, 214, 244), Secondary = c(250, 250, 255), Accent = c(120, 160, 255) }, Flying = true },
	{ Id = "EarthdiverBeaver", Name = "Earthdiver Beaver", Rarity = "Eternal", Section = 16, Role = "Stardust", Refs = {}, Colors = { Primary = c(186, 128, 82), Secondary = c(250, 224, 180), Accent = c(130, 230, 110) }, Flying = false },
	{ Id = "LoomSpider", Name = "Loom Spider", Rarity = "Cosmic", Section = 16, Role = "Luck", Refs = {}, Colors = { Primary = c(40, 34, 92), Secondary = c(120, 100, 220), Accent = c(255, 206, 90) }, Flying = false },
	{ Id = "NectarHummingbird", Name = "Nectar Hummingbird", Rarity = "Cosmic", Section = 16, Role = "Speed", Refs = {}, Colors = { Primary = c(30, 200, 150), Secondary = c(236, 250, 246), Accent = c(190, 80, 255) }, Flying = true },
	{ Id = "DawnFalcon", Name = "Dawn Falcon", Rarity = "Supreme", Section = 16, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 150, 110), Secondary = c(250, 246, 236), Accent = c(255, 226, 120) }, Flying = true },
	{ Id = "StarhopKangaroo", Name = "Starhop Kangaroo", Rarity = "Supreme", Section = 16, Role = "Speed", Refs = {}, Colors = { Primary = c(160, 240, 225), Secondary = c(255, 246, 226), Accent = c(255, 214, 110) }, Flying = false },
	{ Id = "SunbaskIguana", Name = "Sunbask Iguana", Rarity = "Secret", Section = 16, Role = "WingPower", Refs = {}, Colors = { Primary = c(170, 250, 90), Secondary = c(255, 170, 50), Accent = c(255, 246, 190) }, Flying = false },
	{ Id = "RadiantLlama", Name = "Radiant Llama", Rarity = "Ascended", Section = 16, Role = "Luck", Refs = {}, Colors = { Primary = c(178, 54, 68), Secondary = c(238, 182, 72), Accent = c(255, 142, 112) }, Flying = false },
	{ Id = "SunScarab", Name = "Sun Scarab", Rarity = "Primordial", Section = 16, Role = "WingPower", Refs = {}, Colors = { Primary = c(58, 46, 62), Secondary = c(236, 160, 50), Accent = c(255, 112, 28) }, Flying = false },
} :: { PetDef }

-- Pets that are only sold (owner, 2026-12-23: "make a exclusive bundle on release that only has a limited amount of a certain
-- pet"). They stay out of List, so no roll, gift, daily reward, Index page or section count can ever reach them; ById and Get
-- know them, for the saves, the pens, their pay and the cards.
-- 2026-12-29 (owner: "do % scaling based off of your other pets instead of flat numbers as to not make them powercrepted. Add a special
-- trait to the capybara", "Highest level pets from ltms should give like 300% of your normal highest pets money aswell as something
-- related to events too as a perk"): Earn, Friend, Party and Snow, see PetDef. PetsConfig.Perks says them in words.
PetsConfig.Exclusives = {
	{ Id = "AngelCapybara", Name = "Angel Capybara", Rarity = "Starborn", Section = 1, Role = "Luck", Refs = {}, Colors = { Primary = c(178, 120, 76), Secondary = c(244, 216, 176), Accent = c(250, 196, 62) }, Flying = true, Exclusive = true, Step = 16, Earn = 4, Friend = 0.25, Party = 3 }, -- more than any other pet, in events too: the Aurora Wyrm beside it makes 3 x 1.25
	-- Frostfall's own (docs/FROSTFALL.md, 2026-12-24): for Snowflakes, each once a season
	{ Id = "FrostMammoth", Name = "Frost Mammoth", Rarity = "Starborn", Section = 1, Role = "Stardust", Refs = {}, Colors = { Primary = c(226, 238, 255), Secondary = c(255, 236, 208), Accent = c(120, 196, 255) }, Flying = true, Exclusive = true, Step = 8, World = "Divine", Earn = 2, Party = 2, Snow = 0.25 },
	{ Id = "SnowLeopard", Name = "Snow Leopard", Rarity = "Starborn", Section = 1, Role = "Speed", Refs = {}, Colors = { Primary = c(236, 234, 244), Secondary = c(92, 94, 136), Accent = c(150, 136, 255) }, Flying = true, Exclusive = true, Step = 7, World = "Sacred", Earn = 1.5, Party = 2 },
	-- the Winter Egg's six (docs/WINTER_EGG.md, 2026-12-27): they hatch from it and nowhere else. Their chances: EventsConfig.WinterEgg
	{ Id = "RimeWolf", Name = "Rime Wolf", Rarity = "Starborn", Section = 1, Role = "Speed", Refs = {}, Colors = { Primary = c(46, 56, 86), Secondary = c(238, 248, 255), Accent = c(110, 236, 255) }, Flying = false, Exclusive = true, Step = 4, Earn = 1, Party = 2 },
	{ Id = "SnowOwlKnight", Name = "Frost Owl", Rarity = "Starborn", Section = 1, Role = "WingPower", Refs = {}, Colors = { Primary = c(246, 250, 255), Secondary = c(58, 82, 138), Accent = c(214, 44, 52) }, Flying = true, Exclusive = true, Step = 5, Earn = 1.25, Party = 2 },
	{ Id = "KrampusRam", Name = "Krampus Ram", Rarity = "Starborn", Section = 1, Role = "Stardust", Refs = {}, Colors = { Primary = c(54, 44, 62), Secondary = c(206, 32, 44), Accent = c(62, 132, 255) }, Flying = false, Exclusive = true, Step = 6, Earn = 1.5, Party = 2 },
	{ Id = "FrozenHydra", Name = "Frozen Hydra", Rarity = "Starborn", Section = 1, Role = "Stardust", Refs = {}, Colors = { Primary = c(34, 66, 150), Secondary = c(226, 240, 252), Accent = c(150, 255, 240) }, Flying = false, Exclusive = true, Step = 8, Earn = 2, Party = 2 },
	{ Id = "BlizzardTitan", Name = "Blizzard Titan", Rarity = "Starborn", Section = 1, Role = "WingPower", Refs = {}, Colors = { Primary = c(92, 148, 214), Secondary = c(252, 254, 255), Accent = c(118, 66, 255) }, Flying = true, Exclusive = true, Step = 9, Earn = 2.5, Party = 2, Snow = 0.25 },
	{ Id = "AuroraWyrm", Name = "Aurora Wyrm", Rarity = "Starborn", Section = 1, Role = "Luck", Refs = {}, Colors = { Primary = c(38, 90, 132), Secondary = c(64, 255, 160), Accent = c(158, 100, 255) }, Flying = true, Exclusive = true, Step = 13, Earn = 3, Party = 3, Snow = 0.5 },
} :: { PetDef }

PetsConfig.ById = {} :: { [string]: PetDef }
for _, list in { PetsConfig.List, PetsConfig.Exclusives } do
	for _, p in list do
		PetsConfig.ById[p.Id] = p
	end
end

-- What an Exclusive can do, in the words of its card: { Icon, Title, Text }, its money first. Nothing for any other pet
function PetsConfig.Perks(def: PetDef): { { Icon: string, Title: string, Text: string } }
	local list = {}
	local function add(icon: string, title: string, text: string)
		table.insert(list, { Icon = icon, Title = title, Text = text })
	end
	if def.Earn then
		add("icon_cash_bag", string.format("%d%% MONEY", math.round(def.Earn * 100)), "Of what your best other pet earns!")
	end
	if def.Friend then
		add("icon_friends", "EVERYONE'S FRIEND", string.format("Your other pets earn %d%% more!", math.round(def.Friend * 100)))
	end
	if def.Party then
		add("icon_star", string.format("%dx IN EVENTS", def.Party), string.format("%d times the money during events!", def.Party))
	end
	if def.Snow then
		add("icon_snowflake", string.format("+%d%% SNOWFLAKES", math.round(def.Snow * 100)), "When you trade pets to Boreas!")
	end
	return list
end

function PetsConfig.Get(id: string): PetDef?
	return PetsConfig.ById[id]
end

-- the rung a pet stands on where a table goes by rarity: its rarity's, or its own
function PetsConfig.StepOf(def: PetDef): number
	return def.Step or PetsConfig.Rarities[def.Rarity].Tier
end

-- Equip stats of one owned pet: { StardustPct, WingPowerPct, SpeedPct, Luck }, x the size's and the modifier's StatMult.
-- sizeTier also takes the pet's scale (the client's EquippedPetScale attribute).
function PetsConfig.EquipStatsFor(speciesId: string, sizeTier: (string | number)?, mutMod: string?): { StardustPct: number, WingPowerPct: number, SpeedPct: number, Luck: number }
	local def = PetsConfig.ById[speciesId]
	if not def then
		return { StardustPct = 0, WingPowerPct = 0, SpeedPct = 0, Luck = 0 }
	end
	local t = PetsConfig.StepOf(def)
	local s = PetsConfig.EquipStats
	local mult = (PetsConfig.Mutations[mutMod or "None"] or PetsConfig.Mutations.None).StatMult
	for tier, size in PetsConfig.Sizes do
		if tier == sizeTier or size.Scale == sizeTier then
			mult *= size.StatMult
		end
	end
	local function boost(role: Role, v: number): number
		return (if def.Role == role then v * PetsConfig.RoleBoost else v) * mult
	end
	return {
		StardustPct = boost("Stardust", s.StardustPct[t]),
		WingPowerPct = boost("WingPower", s.WingPowerPct[t]),
		SpeedPct = math.min(25, boost("Speed", s.SpeedPct[t])), -- faster than this the corridor gets too hard to steer
		Luck = boost("Luck", s.Luck[t]),
	}
end

return PetsConfig
