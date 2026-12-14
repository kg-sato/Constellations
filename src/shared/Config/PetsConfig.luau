--!strict
-- PetsConfig (FROZEN CONTRACT, Wave 0): 24 V1 pets (4 per section x 6), rarity table, size table, mutation table.
-- Numbers from docs/Constellation_GDD.md section 2 and docs/Constellation_215_Reference_Checklist.md group D.

export type Rarity = "Common" | "Uncommon" | "Rare" | "Epic" | "Legendary" | "Mythic" | "Secret"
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

PetsConfig.RarityOrder = { "Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Secret" } :: { Rarity }

-- Chance: base roll chance (sums to 1). IncomeMult: pedestal Stardust/sec multiplier. Reveal: cutscene tier + seconds.
PetsConfig.Rarities = {
	Common = { Tier = 1, Chance = 0.55, IncomeMult = 1.0, Reveal = "Pop", RevealSeconds = 5.3, WakeSeconds = 9.15, Color = Color3.fromRGB(190, 196, 204) },
	Uncommon = { Tier = 2, Chance = 0.26, IncomeMult = 2.2, Reveal = "Pop", RevealSeconds = 5.8, WakeSeconds = 9.45, Color = Color3.fromRGB(92, 222, 92) },
	Rare = { Tier = 3, Chance = 0.12, IncomeMult = 5.0, Reveal = "Pop", RevealSeconds = 6.6, WakeSeconds = 9.95, Color = Color3.fromRGB(64, 156, 255) },
	Epic = { Tier = 4, Chance = 0.05, IncomeMult = 14.0, Reveal = "Pop", RevealSeconds = 7.5, WakeSeconds = 10.65, Color = Color3.fromRGB(176, 84, 255) },
	Legendary = { Tier = 5, Chance = 0.016, IncomeMult = 40.0, Reveal = "GoldBeam", RevealSeconds = 10.2, WakeSeconds = 12.65, Color = Color3.fromRGB(255, 196, 40) },
	Mythic = { Tier = 6, Chance = 0.0035, IncomeMult = 125.0, Reveal = "DarkOrbit", RevealSeconds = 12.4, WakeSeconds = 14.15, Color = Color3.fromRGB(255, 64, 140) },
	Secret = { Tier = 7, Chance = 0.0005, IncomeMult = 400.0, Reveal = "Blackout", RevealSeconds = 14.1, WakeSeconds = 15.65, Color = Color3.fromRGB(40, 255, 230) },
}

-- Physical size roll (petModel:ScaleTo). Chance sums to 1.
PetsConfig.SizeOrder = { "Normal", "Giant", "Colossal" }
PetsConfig.Sizes = {
	Normal = { Chance = 0.88, Scale = 1.0, IncomeMult = 1.0 },
	Giant = { Chance = 0.105, Scale = 1.75, IncomeMult = 2.5 },
	Colossal = { Chance = 0.015, Scale = 2.5, IncomeMult = 6.0 },
}

-- Sky Event mutation (rolled with EventsConfig.ModifierRollChance only while that event is active).
PetsConfig.Mutations = {
	None = { IncomeMult = 1, Color = Color3.fromRGB(255, 255, 255) },
	Solar = { IncomeMult = 3, Color = Color3.fromRGB(255, 170, 40) },
	Storm = { IncomeMult = 5, Color = Color3.fromRGB(60, 220, 255) },
	Eclipse = { IncomeMult = 8, Color = Color3.fromRGB(140, 60, 220) },
	-- Variants (added 2026-12-07 on the user's request): recolours of the same model, rolled on every hatch.
	Golden = { IncomeMult = 2, Color = Color3.fromRGB(255, 196, 50) },
	Rainbow = { IncomeMult = 4, Color = Color3.fromRGB(255, 90, 200) },
	Cosmic = { IncomeMult = 6, Color = Color3.fromRGB(40, 36, 110) },
}

-- Variant roll when no event mutation hit; rarest first, chances are independent of luck and rarity.
PetsConfig.Variants = {
	{ Id = "Cosmic", Chance = 0.001 },
	{ Id = "Rainbow", Chance = 0.005 },
	{ Id = "Golden", Chance = 0.025 },
}

-- Active Equip Slot stats by rarity tier (index = Tier). The species Role stat gets RoleBoost x.
-- StardustPct / WingPowerPct / SpeedPct are percent bonuses; Luck is ADDITIVE luck (+0.10 = +10%).
PetsConfig.EquipStats = {
	StardustPct = { 5, 10, 20, 40, 80, 150, 300 },
	WingPowerPct = { 5, 10, 20, 40, 80, 150, 300 },
	SpeedPct = { 1, 2, 3, 5, 7, 9, 12 },
	Luck = { 0.01, 0.02, 0.05, 0.10, 0.20, 0.35, 0.60 },
}
PetsConfig.RoleBoost = 1.5
PetsConfig.BaseIncomePerSec = 1 -- Stardust/sec of a Normal, unmutated Common on a pedestal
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
PetsConfig.Wake = { Fall = 3.0, Fade = 0.3, Black = 0.6, Open = 2.0, Rise = 1.9, Greet = 0.9, PerExtraPet = 0.9, Extra = { 0, 0.3, 0.8, 1.5, 3.5, 5.0, 5.7 }, SecretBlack = 0.8 }

PetsConfig.Footprint = {
	SkyChick = 2.85, CloudSlime = 5.82, WindBunny = 3.37, PrismFox = 4.86, SparkWolf = 5.18, OrbitDrone = 4.70,
	CloudPuppy = 4.30, SkyUnicorn = 3.54, ThunderOwl = 1.98, StarHamster = 3.51, AlienJelly = 2.98, GoldenRobin = 4.49,
	LightningGriffin = 5.00, MechaDog = 4.90, MoonRabbit = 2.02, GalaxyShark = 6.50, RainbowPegasus = 7.56, CraterGolem = 4.11,
	CosmicLion = 7.56, StormDragon = 7.54, AstroCat = 5.70, LunarWolf = 5.90, StarlightPhoenix = 7.96, NebulaDragon = 8.16,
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
} :: { PetDef }

PetsConfig.ById = {} :: { [string]: PetDef }
for _, p in PetsConfig.List do
	PetsConfig.ById[p.Id] = p
end

function PetsConfig.Get(id: string): PetDef?
	return PetsConfig.ById[id]
end

-- Equip stats of one owned pet: { StardustPct, WingPowerPct, SpeedPct, Luck }
function PetsConfig.EquipStatsFor(speciesId: string): { StardustPct: number, WingPowerPct: number, SpeedPct: number, Luck: number }
	local def = PetsConfig.ById[speciesId]
	if not def then
		return { StardustPct = 0, WingPowerPct = 0, SpeedPct = 0, Luck = 0 }
	end
	local t = PetsConfig.Rarities[def.Rarity].Tier
	local s = PetsConfig.EquipStats
	local function boost(role: Role, v: number): number
		return if def.Role == role then v * PetsConfig.RoleBoost else v
	end
	return {
		StardustPct = boost("Stardust", s.StardustPct[t]),
		WingPowerPct = boost("WingPower", s.WingPowerPct[t]),
		SpeedPct = boost("Speed", s.SpeedPct[t]),
		Luck = boost("Luck", s.Luck[t]),
	}
end

return PetsConfig
