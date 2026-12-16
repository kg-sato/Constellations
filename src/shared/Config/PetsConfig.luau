--!strict
-- PetsConfig (FROZEN CONTRACT, Wave 0): 24 V1 pets (4 per section x 6), rarity table, size table, mutation table.
-- Day 16: 36 pets, 4 more in each of sections 7-9 (Epic, Legendary, Mythic and Secret, like section 6).
-- Day 17 (owner): 13 rarities (Sacred, Divine, Celestial, Eternal, Cosmic, Supreme between Mythic and Secret), each with
-- a card background, and section rarity windows (SectionWindows): later sections drop the low rarities.
-- Numbers from docs/Constellation_GDD.md section 2 and docs/Constellation_215_Reference_Checklist.md group D.

export type Rarity = "Common" | "Uncommon" | "Rare" | "Epic" | "Legendary" | "Mythic" | "Sacred" | "Divine" | "Celestial"
	| "Eternal" | "Cosmic" | "Supreme" | "Secret"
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
}

local PetsConfig = {}

PetsConfig.RarityOrder = {
	"Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Sacred", "Divine", "Celestial", "Eternal", "Cosmic", "Supreme", "Secret",
} :: { Rarity }

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

-- Chance: base roll weight; a section rolls only its window (SectionWindows) and the weights are renormalised there, so
-- later sections, which drop the low rarities, roll the high ones far more often. IncomeMult: pedestal Stardust/sec
-- multiplier (Secret kept at 400; the new rungs sit between Mythic and Secret). Reveal: cutscene set + seconds.
-- WakeSeconds of the new rungs: the summary time tools/reveal_time.py measured (d17) + 0.42 s, as for the old ones.
-- Color: text and accents. Bg (Day 17): the card background, top to bottom (Kit.raritySeq); Supreme's is a rainbow.
PetsConfig.Rarities = {
	Common = { Tier = 1, Chance = 0.55, IncomeMult = 1.0, Reveal = "Pop", RevealSeconds = 5.3, WakeSeconds = 9.15, Color = rgb(190, 196, 204), Bg = { rgb(96, 100, 110), rgb(40, 42, 48) } },
	Uncommon = { Tier = 2, Chance = 0.26, IncomeMult = 2.2, Reveal = "Pop", RevealSeconds = 5.8, WakeSeconds = 9.45, Color = rgb(92, 222, 92), Bg = { rgb(46, 140, 56), rgb(16, 52, 22) } },
	Rare = { Tier = 3, Chance = 0.12, IncomeMult = 5.0, Reveal = "Pop", RevealSeconds = 6.6, WakeSeconds = 9.95, Color = rgb(64, 156, 255), Bg = { rgb(34, 96, 190), rgb(12, 30, 80) } },
	Epic = { Tier = 4, Chance = 0.05, IncomeMult = 14.0, Reveal = "Pop", RevealSeconds = 7.5, WakeSeconds = 10.65, Color = rgb(176, 84, 255), Bg = { rgb(110, 46, 190), rgb(40, 14, 80) } },
	Legendary = { Tier = 5, Chance = 0.016, IncomeMult = 40.0, Reveal = "GoldBeam", RevealSeconds = 10.2, WakeSeconds = 12.65, Color = rgb(255, 196, 40), Bg = { rgb(214, 140, 24), rgb(90, 46, 6) } },
	Mythic = { Tier = 6, Chance = 0.0035, IncomeMult = 125.0, Reveal = "DarkOrbit", RevealSeconds = 12.4, WakeSeconds = 14.15, Color = rgb(255, 64, 140), Bg = { rgb(196, 36, 104), rgb(80, 10, 40) } },
	Sacred = { Tier = 7, Chance = 1 / 500, IncomeMult = 150.0, Reveal = "GoldBeam", RevealSeconds = 12.6, WakeSeconds = 14.3, Color = rgb(255, 244, 214), Bg = { rgb(246, 224, 170), rgb(150, 108, 46) } },
	Divine = { Tier = 8, Chance = 1 / 900, IncomeMult = 185.0, Reveal = "GoldBeam", RevealSeconds = 12.8, WakeSeconds = 14.4, Color = rgb(255, 140, 40), Bg = { rgb(255, 128, 36), rgb(120, 32, 8) } },
	Celestial = { Tier = 9, Chance = 1 / 1600, IncomeMult = 225.0, Reveal = "DarkOrbit", RevealSeconds = 13.1, WakeSeconds = 14.45, Color = rgb(124, 128, 255), Bg = { rgb(66, 58, 200), rgb(14, 10, 60) } },
	Eternal = { Tier = 10, Chance = 1 / 2800, IncomeMult = 270.0, Reveal = "DarkOrbit", RevealSeconds = 13.4, WakeSeconds = 14.55, Color = rgb(255, 52, 68), Bg = { rgb(206, 22, 44), rgb(70, 0, 14) } },
	Cosmic = { Tier = 11, Chance = 1 / 4500, IncomeMult = 315.0, Reveal = "Blackout", RevealSeconds = 13.7, WakeSeconds = 15.45, Color = rgb(240, 90, 255), Bg = { rgb(190, 40, 230), rgb(40, 120, 220) } },
	Supreme = { Tier = 12, Chance = 1 / 7000, IncomeMult = 360.0, Reveal = "Blackout", RevealSeconds = 13.9, WakeSeconds = 15.55, Color = rgb(255, 255, 255),
		Bg = { rgb(255, 70, 70), rgb(255, 200, 40), rgb(80, 230, 90), rgb(40, 200, 255), rgb(150, 90, 255), rgb(255, 80, 220) } },
	Secret = { Tier = 13, Chance = 1 / 10000, IncomeMult = 400.0, Reveal = "Blackout", RevealSeconds = 14.1, WakeSeconds = 15.65, Color = rgb(40, 255, 230), Bg = { rgb(8, 10, 18), rgb(0, 70, 70) } },
}

-- Day 17: the words a mutation is shown with (its Name; Cosmic shows as Midnight), and which pets an index clear needs:
-- every pet of the section but its Secret, a bonus (a 1 in 10,000 pet held back the first clear and its pen space).
function PetsConfig.MutLabel(id: string?): string
	local m = PetsConfig.Mutations[id or ""]
	return if m and m.Name then m.Name else tostring(id or "")
end
function PetsConfig.NeededForIndexClear(def: any): boolean
	return def.Rarity ~= "Secret"
end

-- Day 17 (owner: "the first 4 areas still have commons but 4+ only have uncommons and up, 8+ only have epics, 12+ only
-- have legendaries ... Sacred + begin showing up at 8+. Eternal+ begin at 12+"): read as blocks of four sections. A
-- section rolls the rarities Min..Max of the last row whose From <= its id, plus Secret (every section's chase pet).
PetsConfig.SectionWindows = {
	{ From = 1, Min = "Common", Max = "Mythic" },
	{ From = 5, Min = "Uncommon", Max = "Mythic" },
	{ From = 9, Min = "Epic", Max = "Celestial" },
	{ From = 13, Min = "Legendary", Max = "Supreme" },
}
-- Day 17: the rare rung of a section: at and above it a roll is broadcast to the server, never auto-deleted, and what
-- pity guarantees. Four rungs above the window's lowest, never below Legendary: Legendary in 1-4 (as before), Mythic
-- in 5-8, Divine in 9-12, Celestial in 13-16 (a fixed Legendary would broadcast every 1 in 5 rolls in section 9 and
-- every roll from 13 on, keep the bag full and never fire pity there). Secret is above every one of them.
function PetsConfig.RareTier(section: number): number
	local w = PetsConfig.SectionWindows[1]
	for _, row in PetsConfig.SectionWindows do
		if section >= row.From then
			w = row
		end
	end
	return math.max(PetsConfig.Rarities.Legendary.Tier, PetsConfig.Rarities[w.Min].Tier + 4)
end
-- the rarest rarity a player may set to auto-delete (it still only deletes where it is under the section's rare rung)
function PetsConfig.MaxAutoDeleteTier(): number
	local hi = 0
	for _, row in PetsConfig.SectionWindows do
		hi = math.max(hi, PetsConfig.RareTier(row.From) - 1)
	end
	return hi
end

function PetsConfig.InWindow(section: number, rarity: string): boolean
	local w = PetsConfig.SectionWindows[1]
	for _, row in PetsConfig.SectionWindows do
		if section >= row.From then
			w = row
		end
	end
	local t = PetsConfig.Rarities[rarity].Tier
	return rarity == "Secret" or (t >= PetsConfig.Rarities[w.Min].Tier and t <= PetsConfig.Rarities[w.Max].Tier)
end

-- Physical size roll (petModel:ScaleTo). Chance sums to 1. StatMult multiplies the four flying-pet stats (EquipStatsFor).
-- Day 11 (the owner asked for stronger modifiers): about 1 roll in 4 is now special in some way, and three merged pets are
-- worth more than the three alone.
PetsConfig.SizeOrder = { "Normal", "Giant", "Colossal" }
PetsConfig.Sizes = {
	Normal = { Chance = 0.83, Scale = 1.0, IncomeMult = 1, StatMult = 1 },
	Giant = { Chance = 0.14, Scale = 1.75, IncomeMult = 4, StatMult = 1.25 },
	Colossal = { Chance = 0.03, Scale = 2.5, IncomeMult = 15, StatMult = 1.6 },
}

-- Sky Event mutation (rolled with EventsConfig.ModifierRollChance only while that event is active).
-- Name = display name. Tier = place on the variant ladder (1 = commonest; event mutations have none). IncomeMult stays
-- a whole number: the Odds screen prints it with %d.
PetsConfig.Mutations = {
	None = { Name = "None", IncomeMult = 1, StatMult = 1, Color = Color3.fromRGB(255, 255, 255) },
	Solar = { Name = "Solar", IncomeMult = 6, StatMult = 1.4, Color = Color3.fromRGB(255, 170, 40) },
	Storm = { Name = "Storm", IncomeMult = 12, StatMult = 1.7, Color = Color3.fromRGB(60, 220, 255) },
	Eclipse = { Name = "Eclipse", IncomeMult = 30, StatMult = 2.2, Color = Color3.fromRGB(140, 60, 220) },
	-- Variants (added 2026-12-07 on the user's request): recolours of the same model, rolled on every hatch.
	-- Day 13 (owner: more and stronger modifiers): six steps, each clearly stronger. The saved ids Golden / Rainbow /
	-- Cosmic stay, and none of them got weaker.
	Golden = { Name = "Golden", Tier = 1, IncomeMult = 3, StatMult = 1.25, Color = Color3.fromRGB(255, 196, 50) },
	Emerald = { Name = "Emerald", Tier = 2, IncomeMult = 4, StatMult = 1.35, Color = Color3.fromRGB(30, 215, 110) },
	Ruby = { Name = "Ruby", Tier = 3, IncomeMult = 6, StatMult = 1.45, Color = Color3.fromRGB(225, 30, 70) },
	Diamond = { Name = "Diamond", Tier = 4, IncomeMult = 8, StatMult = 1.6, Color = Color3.fromRGB(185, 242, 255) },
	Rainbow = { Name = "Rainbow", Tier = 5, IncomeMult = 12, StatMult = 1.8, Color = Color3.fromRGB(255, 90, 200) },
	Cosmic = { Name = "Midnight", Tier = 6, IncomeMult = 30, StatMult = 2.2, Color = Color3.fromRGB(40, 36, 110) }, -- Day 17: shown as Midnight (Cosmic is now a rarity); the Id stays for saves
}

-- Variant roll when no event mutation hit; rarest first, chances are independent of luck and rarity.
-- Day 13: about 1 roll in 3.2 gets one (was 1 in 9); tools/playtest_sim.py keeps every section within 12 % of before.
PetsConfig.Variants = {
	{ Id = "Cosmic", Chance = 0.006 },
	{ Id = "Rainbow", Chance = 0.025 },
	{ Id = "Diamond", Chance = 0.03 },
	{ Id = "Ruby", Chance = 0.045 },
	{ Id = "Emerald", Chance = 0.07 },
	{ Id = "Golden", Chance = 0.14 },
}

-- Active Equip Slot stats by rarity tier (index = Tier). The species Role stat gets RoleBoost x.
-- StardustPct / WingPowerPct / SpeedPct are percent bonuses; Luck is ADDITIVE luck (+0.10 = +10%).
PetsConfig.EquipStats = {
	StardustPct = { 5, 10, 20, 40, 80, 150, 170, 190, 215, 240, 265, 285, 300 },
	WingPowerPct = { 5, 10, 20, 40, 80, 150, 170, 190, 215, 240, 265, 285, 300 },
	SpeedPct = { 1, 2, 3, 5, 7, 9, 10, 10, 11, 11, 12, 12, 12 },
	Luck = { 0.01, 0.02, 0.05, 0.10, 0.20, 0.35, 0.39, 0.43, 0.47, 0.51, 0.55, 0.58, 0.60 },
}
PetsConfig.RoleBoost = 1.5
PetsConfig.BaseIncomePerSec = 1 -- Stardust/sec of a Normal, unmutated Common of section 1 in the pen
-- Day 11: a pet of a later section earns this many times more than the same rarity of section 1, so every new section is
-- worth reaching and a lucky early pet does not stay the best one for ever.
-- Day 17: kept as it was. The rarity windows only drop pets a player would not keep on a pedestal; cutting these by the
-- higher average roll also cut the kept top pets and slowed wings 9 from 29 to 37 min (tools/playtest_sim.py, 8 players).
PetsConfig.SectionIncome = { 1, 2, 5, 12, 30, 80, 200, 500, 1250 }
PetsConfig.IndexStardustPctPerPet = 1.5 -- Pet Index: +1.5% Stardust per unique pet

-- Floor a Normal-size pet fills (the larger of width and length, studs, from assets/models/SculptPets/*.json): the size
-- PedestalPlan sorts by and the pedestal display clamps to.
-- Day 9: seconds a landing player falls from the stall to the ground before the pets walk up (client GroundReveal; the
-- server adds it to the reveal's length). 0 brings back the aerial reveal, where the pets catch the player in the sky.
PetsConfig.RevealPlunge = 1.6
-- Day 10: how a landing plays. "Wake" = a long fall, black, and waking up among the new pets in a themed place
-- (client WakeReveal); "Ground" = Day 9; "Aerial" = Day 3. Wake's beats in seconds after the 0.45 s stall; Rarities'
-- WakeSeconds is their sum from stamina 0 to the summary for one pet (FlightServer's auto-return follows it).
PetsConfig.RevealStyle = "Wake"
-- Day 13: PerExtraPet 0, every pet's card shows at once (no look at each extra pet any more)
PetsConfig.Wake = { Fall = 3.0, Fade = 0.3, Black = 0.6, Open = 2.0, Rise = 1.9, Greet = 0.9, PerExtraPet = 0, Extra = { 0, 0.3, 0.8, 1.5, 3.5, 5.0, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7 }, SecretBlack = 0.8 }

PetsConfig.Footprint = {
	SkyChick = 2.67, CloudSlime = 4.45, WindBunny = 3.34, PrismFox = 4.14, SparkWolf = 4.25, OrbitDrone = 4.05,
	CloudPuppy = 4.30, SkyUnicorn = 4.66, ThunderOwl = 3.29, StarHamster = 3.55, AlienJelly = 3.89, GoldenRobin = 4.17,
	LightningGriffin = 6.94, MechaDog = 5.07, MoonRabbit = 3.11, GalaxyShark = 5.50, RainbowPegasus = 8.02, CraterGolem = 5.40,
	CosmicLion = 5.94, StormDragon = 9.45, AstroCat = 5.68, LunarWolf = 6.25, StarlightPhoenix = 9.36, NebulaDragon = 11.04,
	MagmaHound = 5.71, LavaTortoise = 5.5, PlasmaRex = 6.1, EmberWyrm = 11.98, SnowPenguin = 3.93, FrostYeti = 5.05,
	CrystalWhale = 6.82, AuroraStag = 4.82, HoverBot = 5.02, CyberAlien = 3.11, LaserPanther = 6.68, SaucerSquid = 6.35,
} :: { [string]: number }

local function c(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

PetsConfig.List = {
	-- Section 1: Breeze Valley
	{ Id = "SkyChick", Name = "Sky Chick", Rarity = "Common", Section = 1, Role = "Stardust", Refs = { "REF-104", "REF-105" }, Colors = { Primary = c(255, 226, 92), Secondary = c(255, 250, 235), Accent = c(255, 150, 40) }, Flying = false },
	{ Id = "WindBunny", Name = "Wind Bunny", Rarity = "Uncommon", Section = 1, Role = "Speed", Refs = { "REF-106", "REF-107" }, Colors = { Primary = c(200, 255, 225), Secondary = c(255, 255, 255), Accent = c(255, 160, 190) }, Flying = false },
	{ Id = "CloudPuppy", Name = "Cloud Puppy", Rarity = "Rare", Section = 1, Role = "Stardust", Refs = { "REF-108", "REF-109" }, Colors = { Primary = c(250, 250, 255), Secondary = c(190, 225, 255), Accent = c(90, 70, 60) }, Flying = false },
	{ Id = "GoldenRobin", Name = "Golden Robin", Rarity = "Epic", Section = 1, Role = "WingPower", Refs = { "REF-110", "REF-111" }, Colors = { Primary = c(255, 170, 40), Secondary = c(255, 220, 90), Accent = c(255, 90, 40) }, Flying = true },
	-- Section 2: Rainbow Cloudlands
	{ Id = "CloudSlime", Name = "Cloud Slime", Rarity = "Common", Section = 2, Role = "Luck", Refs = { "REF-112", "REF-113" }, Colors = { Primary = c(255, 170, 220), Secondary = c(150, 210, 255), Accent = c(255, 255, 255) }, Flying = false },
	{ Id = "PrismFox", Name = "Prism Fox", Rarity = "Uncommon", Section = 2, Role = "Speed", Refs = { "REF-114", "REF-115" }, Colors = { Primary = c(255, 128, 100), Secondary = c(90, 230, 240), Accent = c(255, 255, 255) }, Flying = false },
	{ Id = "SkyUnicorn", Name = "Sky Unicorn", Rarity = "Rare", Section = 2, Role = "Luck", Refs = { "REF-116", "REF-117" }, Colors = { Primary = c(255, 255, 255), Secondary = c(255, 180, 230), Accent = c(255, 210, 60) }, Flying = false },
	{ Id = "RainbowPegasus", Name = "Rainbow Pegasus", Rarity = "Legendary", Section = 2, Role = "WingPower", Refs = { "REF-118", "REF-119" }, Colors = { Primary = c(255, 255, 255), Secondary = c(160, 220, 255), Accent = c(255, 120, 200) }, Flying = true },
	-- Section 3: Thunder Spire
	{ Id = "SparkWolf", Name = "Spark Wolf", Rarity = "Uncommon", Section = 3, Role = "Speed", Refs = { "REF-120", "REF-121" }, Colors = { Primary = c(60, 150, 255), Secondary = c(200, 230, 255), Accent = c(255, 230, 40) }, Flying = false },
	{ Id = "ThunderOwl", Name = "Thunder Owl", Rarity = "Rare", Section = 3, Role = "Luck", Refs = { "REF-122", "REF-123" }, Colors = { Primary = c(40, 60, 130), Secondary = c(255, 200, 60), Accent = c(60, 230, 255) }, Flying = true },
	{ Id = "LightningGriffin", Name = "Lightning Griffin", Rarity = "Epic", Section = 3, Role = "WingPower", Refs = { "REF-124", "REF-125" }, Colors = { Primary = c(70, 150, 255), Secondary = c(255, 205, 60), Accent = c(255, 255, 255) }, Flying = true },
	{ Id = "StormDragon", Name = "Storm Dragon", Rarity = "Mythic", Section = 3, Role = "WingPower", Refs = { "REF-126", "REF-127" }, Colors = { Primary = c(60, 220, 240), Secondary = c(200, 210, 225), Accent = c(255, 240, 80) }, Flying = true },
	-- Section 4: Starlight Orbit
	{ Id = "OrbitDrone", Name = "Orbit Drone", Rarity = "Uncommon", Section = 4, Role = "Stardust", Refs = { "REF-128", "REF-129" }, Colors = { Primary = c(245, 248, 255), Secondary = c(60, 230, 255), Accent = c(40, 50, 70) }, Flying = true },
	{ Id = "StarHamster", Name = "Star Hamster", Rarity = "Rare", Section = 4, Role = "Stardust", Refs = { "REF-130", "REF-131" }, Colors = { Primary = c(255, 160, 70), Secondary = c(255, 240, 215), Accent = c(170, 230, 255) }, Flying = true },
	{ Id = "MechaDog", Name = "Mecha Dog", Rarity = "Epic", Section = 4, Role = "Speed", Refs = { "REF-132", "REF-133" }, Colors = { Primary = c(245, 248, 255), Secondary = c(40, 90, 220), Accent = c(60, 230, 255) }, Flying = false },
	{ Id = "AstroCat", Name = "Astro Cat", Rarity = "Mythic", Section = 4, Role = "Luck", Refs = { "REF-134", "REF-135" }, Colors = { Primary = c(70, 60, 120), Secondary = c(250, 250, 255), Accent = c(90, 240, 255) }, Flying = true },
	-- Section 5: Lunar Crater
	{ Id = "AlienJelly", Name = "Alien Jelly", Rarity = "Rare", Section = 5, Role = "Luck", Refs = { "REF-136", "REF-137" }, Colors = { Primary = c(140, 255, 80), Secondary = c(60, 230, 255), Accent = c(255, 255, 255) }, Flying = true },
	{ Id = "MoonRabbit", Name = "Moon Rabbit", Rarity = "Epic", Section = 5, Role = "Stardust", Refs = { "REF-138", "REF-139" }, Colors = { Primary = c(235, 240, 255), Secondary = c(160, 200, 255), Accent = c(255, 220, 90) }, Flying = false },
	{ Id = "CraterGolem", Name = "Crater Golem", Rarity = "Legendary", Section = 5, Role = "Stardust", Refs = { "REF-140", "REF-141" }, Colors = { Primary = c(150, 150, 165), Secondary = c(60, 160, 255), Accent = c(140, 230, 255) }, Flying = false },
	{ Id = "LunarWolf", Name = "Lunar Wolf", Rarity = "Mythic", Section = 5, Role = "Speed", Refs = { "REF-142", "REF-143" }, Colors = { Primary = c(200, 205, 235), Secondary = c(70, 60, 150), Accent = c(255, 230, 120) }, Flying = false },
	-- Section 6: Zodiac Nebula
	{ Id = "GalaxyShark", Name = "Galaxy Shark", Rarity = "Epic", Section = 6, Role = "Speed", Refs = { "REF-144", "REF-145" }, Colors = { Primary = c(110, 60, 200), Secondary = c(255, 90, 200), Accent = c(255, 255, 255) }, Flying = true },
	{ Id = "CosmicLion", Name = "Cosmic Lion", Rarity = "Legendary", Section = 6, Role = "Stardust", Refs = { "REF-146", "REF-147" }, Colors = { Primary = c(255, 195, 60), Secondary = c(120, 60, 200), Accent = c(255, 120, 230) }, Flying = false },
	{ Id = "StarlightPhoenix", Name = "Starlight Phoenix", Rarity = "Mythic", Section = 6, Role = "WingPower", Refs = { "REF-148", "REF-149" }, Colors = { Primary = c(255, 70, 190), Secondary = c(255, 200, 60), Accent = c(255, 255, 255) }, Flying = true },
	{ Id = "NebulaDragon", Name = "Nebula Dragon", Rarity = "Secret", Section = 6, Role = "Luck", Refs = { "REF-150", "REF-151" }, Colors = { Primary = c(100, 50, 180), Secondary = c(255, 200, 70), Accent = c(255, 110, 240) }, Flying = true },
	-- Section 7: Mars Magma Core (Day 16)
	{ Id = "MagmaHound", Name = "Magma Hound", Rarity = "Epic", Section = 7, Role = "Speed", Refs = { "REF-200" }, Colors = { Primary = c(60, 40, 45), Secondary = c(255, 120, 40), Accent = c(255, 220, 80) }, Flying = false },
	{ Id = "LavaTortoise", Name = "Lava Tortoise", Rarity = "Legendary", Section = 7, Role = "Stardust", Refs = { "REF-198" }, Colors = { Primary = c(90, 60, 50), Secondary = c(255, 100, 30), Accent = c(255, 200, 60) }, Flying = false },
	{ Id = "PlasmaRex", Name = "Plasma Rex", Rarity = "Mythic", Section = 7, Role = "WingPower", Refs = { "REF-200" }, Colors = { Primary = c(200, 50, 40), Secondary = c(255, 170, 60), Accent = c(255, 240, 120) }, Flying = false },
	{ Id = "EmberWyrm", Name = "Ember Wyrm", Rarity = "Secret", Section = 7, Role = "Luck", Refs = { "REF-199" }, Colors = { Primary = c(40, 20, 30), Secondary = c(255, 90, 30), Accent = c(255, 230, 90) }, Flying = true },
	-- Section 8: Saturnian Ice Rings
	{ Id = "SnowPenguin", Name = "Snow Penguin", Rarity = "Epic", Section = 8, Role = "Stardust", Refs = { "REF-202" }, Colors = { Primary = c(40, 60, 110), Secondary = c(245, 250, 255), Accent = c(255, 200, 60) }, Flying = false },
	{ Id = "FrostYeti", Name = "Frost Yeti", Rarity = "Legendary", Section = 8, Role = "WingPower", Refs = { "REF-203" }, Colors = { Primary = c(235, 245, 255), Secondary = c(120, 200, 255), Accent = c(70, 90, 160) }, Flying = false },
	{ Id = "CrystalWhale", Name = "Crystal Whale", Rarity = "Mythic", Section = 8, Role = "Luck", Refs = { "REF-203" }, Colors = { Primary = c(120, 210, 255), Secondary = c(230, 250, 255), Accent = c(255, 215, 90) }, Flying = true },
	{ Id = "AuroraStag", Name = "Aurora Stag", Rarity = "Secret", Section = 8, Role = "Speed", Refs = { "REF-201" }, Colors = { Primary = c(200, 230, 255), Secondary = c(90, 255, 220), Accent = c(200, 120, 255) }, Flying = false },
	-- Section 9: Cyber Mothership
	{ Id = "HoverBot", Name = "Hover Bot", Rarity = "Epic", Section = 9, Role = "Luck", Refs = { "REF-206" }, Colors = { Primary = c(230, 235, 245), Secondary = c(60, 255, 140), Accent = c(150, 80, 255) }, Flying = true },
	{ Id = "CyberAlien", Name = "Cyber Alien", Rarity = "Legendary", Section = 9, Role = "Stardust", Refs = { "REF-206" }, Colors = { Primary = c(120, 240, 140), Secondary = c(60, 40, 120), Accent = c(60, 255, 200) }, Flying = false },
	{ Id = "LaserPanther", Name = "Laser Panther", Rarity = "Mythic", Section = 9, Role = "Speed", Refs = { "REF-204" }, Colors = { Primary = c(30, 30, 50), Secondary = c(170, 80, 255), Accent = c(60, 255, 150) }, Flying = false },
	{ Id = "SaucerSquid", Name = "Saucer Squid", Rarity = "Secret", Section = 9, Role = "WingPower", Refs = { "REF-205" }, Colors = { Primary = c(90, 70, 180), Secondary = c(60, 255, 160), Accent = c(255, 255, 255) }, Flying = true },
} :: { PetDef }

PetsConfig.ById = {} :: { [string]: PetDef }
for _, p in PetsConfig.List do
	PetsConfig.ById[p.Id] = p
end

function PetsConfig.Get(id: string): PetDef?
	return PetsConfig.ById[id]
end

-- Equip stats of one owned pet: { StardustPct, WingPowerPct, SpeedPct, Luck }, x the size's and the modifier's StatMult.
-- sizeTier also takes the pet's scale (the client's EquippedPetScale attribute).
function PetsConfig.EquipStatsFor(speciesId: string, sizeTier: (string | number)?, mutMod: string?): { StardustPct: number, WingPowerPct: number, SpeedPct: number, Luck: number }
	local def = PetsConfig.ById[speciesId]
	if not def then
		return { StardustPct = 0, WingPowerPct = 0, SpeedPct = 0, Luck = 0 }
	end
	local t = PetsConfig.Rarities[def.Rarity].Tier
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
