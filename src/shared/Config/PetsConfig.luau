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
}

local PetsConfig = {}

PetsConfig.RarityOrder = {
	"Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Sacred", "Divine", "Celestial", "Eternal", "Cosmic", "Supreme", "Secret",
	"Ascended", "Primordial",
} :: { Rarity }

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

-- Chance: base roll weight; a section rolls only the rarities of its own pets (InWindow) and the weights are renormalised there,
-- so later sections, which drop the low rarities, roll the high ones far more often; RarityPerSection adds to that. 2026-12-25:
-- Legendary and up raised (they were .016, .0035, 1/500, 1/900, 1/1600, 1/2800, 1/4500, 1/7000, 1/10000). IncomeMult: pedestal Stardust/sec
-- multiplier (Secret kept at 400; the new rungs sit between Mythic and Secret). Reveal: cutscene set.
-- RevealSeconds: the whole reveal film by the clock, slow motion counted (Pets/RevealFilm prints it, tools/reveal_film.py).
-- WakeSeconds: from the offer's result to the way home, the longest case; the server brings a player home by itself 5 s
-- after it (FlightServer), so too low a number cuts the reveal off. 2026-12-21: the whole reveal film (Pets/RevealFilm: the
-- knocks before it + its RevealWorlds length + slow motion) + 12.3 s for the size beat, the other clouds, the greeting and home.
-- Shown (Day 17, owner's table): the "1 in N" a plain Normal pet of this rarity shows, lowest to highest section of its
-- window (LuckMath.ShownOneIn); the true chance is Chance. Color: text and accents. Bg (Day 17): the card background, top to bottom (Kit.raritySeq); Supreme's is a rainbow.
PetsConfig.Rarities = {
	Common = { Tier = 1, Shown = { 5, 5 }, Chance = 0.55, IncomeMult = 1.0, Reveal = "Pop", RevealSeconds = 21.7, WakeSeconds = 35, Color = rgb(190, 196, 204), Bg = { rgb(96, 100, 110), rgb(40, 42, 48) } },
	Uncommon = { Tier = 2, Shown = { 10, 20 }, Chance = 0.26, IncomeMult = 2.2, Reveal = "Pop", RevealSeconds = 24.8, WakeSeconds = 38, Color = rgb(92, 222, 92), Bg = { rgb(46, 140, 56), rgb(16, 52, 22) } },
	Rare = { Tier = 3, Shown = { 30, 60 }, Chance = 0.12, IncomeMult = 5.0, Reveal = "Pop", RevealSeconds = 28.3, WakeSeconds = 41, Color = rgb(64, 156, 255), Bg = { rgb(34, 96, 190), rgb(12, 30, 80) } },
	Epic = { Tier = 4, Shown = { 75, 99 }, Chance = 0.05, IncomeMult = 14.0, Reveal = "Pop", RevealSeconds = 33.5, WakeSeconds = 47, Color = rgb(176, 84, 255), Bg = { rgb(110, 46, 190), rgb(40, 14, 80) } },
	Legendary = { Tier = 5, Shown = { 1000, 1000 }, Chance = 0.022, IncomeMult = 40.0, Reveal = "GoldBeam", RevealSeconds = 39.5, WakeSeconds = 53, Color = rgb(255, 196, 40), Bg = { rgb(214, 140, 24), rgb(90, 46, 6) } },
	Mythic = { Tier = 6, Shown = { 2500, 2500 }, Chance = 0.008, IncomeMult = 125.0, Reveal = "DarkOrbit", RevealSeconds = 41.7, WakeSeconds = 56, Color = rgb(255, 64, 140), Bg = { rgb(196, 36, 104), rgb(80, 10, 40) } },
	Sacred = { Tier = 7, Shown = { 5000, 5000 }, Chance = 0.005, IncomeMult = 150.0, Reveal = "GoldBeam", RevealSeconds = 37.5, WakeSeconds = 51, Color = rgb(255, 244, 214), Bg = { rgb(246, 224, 170), rgb(150, 108, 46) } },
	Divine = { Tier = 8, Shown = { 10000, 10000 }, Chance = 0.003, IncomeMult = 185.0, Reveal = "GoldBeam", RevealSeconds = 39.6, WakeSeconds = 53, Color = rgb(255, 196, 100), Bg = { rgb(255, 128, 36), rgb(120, 32, 8) } },
	Celestial = { Tier = 9, Shown = { 250000, 250000 }, Chance = 0.0018, IncomeMult = 225.0, Reveal = "DarkOrbit", RevealSeconds = 42.3, WakeSeconds = 55, Color = rgb(160, 168, 255), Bg = { rgb(66, 58, 200), rgb(14, 10, 60) } },
	Eternal = { Tier = 10, Shown = { 500000, 500000 }, Chance = 0.0011, IncomeMult = 270.0, Reveal = "DarkOrbit", RevealSeconds = 43.1, WakeSeconds = 57, Color = rgb(255, 120, 130), Bg = { rgb(206, 22, 44), rgb(70, 0, 14) } },
	Cosmic = { Tier = 11, Shown = { 1e6, 1e6 }, Chance = 0.0007, IncomeMult = 315.0, Reveal = "Blackout", RevealSeconds = 44.2, WakeSeconds = 58, Color = rgb(240, 90, 255), Bg = { rgb(190, 40, 230), rgb(40, 120, 220) } },
	Supreme = { Tier = 12, Shown = { 2.5e6, 2.5e6 }, Chance = 0.00045, IncomeMult = 360.0, Reveal = "Blackout", RevealSeconds = 47.2, WakeSeconds = 60, Color = rgb(255, 255, 255),
		Bg = { rgb(255, 70, 70), rgb(255, 200, 40), rgb(80, 230, 90), rgb(40, 200, 255), rgb(150, 90, 255), rgb(255, 80, 220) } },
	Secret = { Tier = 13, Shown = { 5e6, 5e6 }, Chance = 0.0003, IncomeMult = 400.0, Reveal = "Blackout", RevealSeconds = 48.8, WakeSeconds = 62, Color = rgb(40, 255, 230), Bg = { rgb(8, 10, 18), rgb(0, 70, 70) } },
	Ascended = { Tier = 14, Shown = { 1e7, 1e7 }, Chance = 0.0002, IncomeMult = 450.0, Reveal = "GoldBeam", RevealSeconds = 42.7, WakeSeconds = 56, Color = rgb(206, 232, 255), Bg = { rgb(250, 252, 255), rgb(118, 156, 216) } },
	Primordial = { Tier = 15, Shown = { 2.5e7, 2.5e7 }, Chance = 0.0001, IncomeMult = 500.0, Reveal = "Blackout", RevealSeconds = 44.5, WakeSeconds = 58, Color = rgb(255, 106, 40), Bg = { rgb(12, 7, 6), rgb(104, 28, 4) } },
}
-- Owner, 2026-12-25: "Boost chances for mutations as you go up and increase natural/base pets as you increase too. Make these
-- linear." What every section after the first adds: to the weight of a rarity, this share x its place in the section (0 = the
-- lowest, 1 = the rarest); to the chance of one of the six Variants together, these points.
PetsConfig.RarityPerSection = 0.2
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

-- Day 17 (owner: "the first 4 areas still have commons but 4+ only have uncommons and up, 8+ only have epics, 12+ only
-- have legendaries ... Sacred + begin showing up at 8+. Eternal+ begin at 12+"): read as blocks of four sections, and List keeps
-- to it. 2026-12-25: a section rolls the rarities of its own pets and no others; its rarest is its chase pet, and that one climbs
-- one rung every two sections (owner: "rework the scaling for secrets so it fits into the other sections"): Sacred 1-2, Divine 3-4,
-- Celestial 5-6, Eternal 7-8, Cosmic 9-10, Supreme 11-12, Secret 13-14, then Ascended 15 and Primordial 16.
-- Day 17: the rare rung of a section: at and above it a roll is broadcast to the server, never auto-deleted, and what
-- pity guarantees. Four rungs above the window's lowest, never below Legendary: Legendary in 1-4 (as before), Mythic
-- in 5-8, Divine in 9-12, Celestial in 13-16 (a fixed Legendary would broadcast every 1 in 5 rolls in section 9 and
-- every roll from 13 on, keep the bag full and never fire pity there).
function PetsConfig.RareTier(section: number): number
	return math.max(PetsConfig.Rarities.Legendary.Tier, rungs(math.clamp(section, 1, #PetsConfig.SectionIncome)).Lo + 4)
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
-- nine sizes. Rank = place on the ladder. Shown = how much it multiplies the shown "1 in N" (LuckMath.ShownOneIn).
-- Pair = the size word's colours, top to bottom. Massive keeps the old Giant's income and stats (saved Giants load as
-- Massive). Owner, 2026-12-23: "Make the pet size modifier higher, think max of 5x - 7x the size": Scale runs to 7
-- (was 2.5); pay, stats, chances and shown odds are untouched. A pen draws what it has room for (PetsConfig.PenScales).
PetsConfig.SizeOrder = { "Normal", "Big", "Large", "Huge", "Massive", "Gigantic", "Gargantuan", "Titan", "Colossal" }
PetsConfig.Sizes = {
	Normal = { Rank = 1, Chance = 0.70, Scale = 1.0, IncomeMult = 1, StatMult = 1, Shown = 1, Pair = { rgb(255, 255, 255), rgb(220, 224, 232) } },
	Big = { Rank = 2, Chance = 0.12, Scale = 1.35, IncomeMult = 1.5, StatMult = 1.05, Shown = 2, Pair = { rgb(226, 255, 236), rgb(110, 224, 150) } },
	Large = { Rank = 3, Chance = 0.07, Scale = 1.75, IncomeMult = 2, StatMult = 1.1, Shown = 3, Pair = { rgb(222, 244, 255), rgb(100, 190, 255) } },
	Huge = { Rank = 4, Chance = 0.045, Scale = 2.25, IncomeMult = 3, StatMult = 1.15, Shown = 4, Pair = { rgb(236, 220, 255), rgb(170, 110, 255) } },
	Massive = { Rank = 5, Chance = 0.03, Scale = 2.9, IncomeMult = 4, StatMult = 1.25, Shown = 6, Pair = { rgb(255, 243, 168), rgb(244, 185, 63) } },
	Gigantic = { Rank = 6, Chance = 0.017, Scale = 3.6, IncomeMult = 6, StatMult = 1.32, Shown = 8, Pair = { rgb(255, 218, 170), rgb(255, 150, 60) } },
	Gargantuan = { Rank = 7, Chance = 0.01, Scale = 4.5, IncomeMult = 8, StatMult = 1.4, Shown = 11, Pair = { rgb(255, 195, 154), rgb(240, 98, 46) } },
	Titan = { Rank = 8, Chance = 0.005, Scale = 5.6, IncomeMult = 11, StatMult = 1.5, Shown = 15, Pair = { rgb(255, 184, 206), rgb(232, 48, 106) } },
	Colossal = { Rank = 9, Chance = 0.003, Scale = 7, IncomeMult = 15, StatMult = 1.6, Shown = 20, Pair = { rgb(255, 255, 255), rgb(70, 224, 255) } },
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
	Solar = { Shown = 4, Name = "Solar", IncomeMult = 6, StatMult = 1.4, Color = Color3.fromRGB(255, 170, 40) },
	Storm = { Shown = 6, Name = "Storm", IncomeMult = 12, StatMult = 1.7, Color = Color3.fromRGB(60, 220, 255) },
	Eclipse = { Shown = 10, Name = "Eclipse", IncomeMult = 30, StatMult = 2.2, Color = Color3.fromRGB(140, 60, 220) },
	-- Boreas' three, only while Frostfall runs (EventsConfig.Frost, 2026-12-24)
	Flurry = { Shown = 4, Name = "Flurry", IncomeMult = 5, StatMult = 1.4, Color = Color3.fromRGB(205, 224, 255) },
	Blizzard = { Shown = 7, Name = "Blizzard", IncomeMult = 10, StatMult = 1.7, Color = Color3.fromRGB(70, 160, 255) },
	Borealis = { Shown = 10, Name = "Borealis", IncomeMult = 25, StatMult = 2.1, Color = Color3.fromRGB(80, 255, 190) },
	-- Variants (added 2026-12-07 on the user's request): recolours of the same model, rolled on every hatch.
	-- Day 13 (owner: more and stronger modifiers): six steps, each clearly stronger. The saved ids Golden / Rainbow /
	-- Cosmic stay, and none of them got weaker.
	Golden = { Shown = 2, Name = "Golden", Tier = 1, IncomeMult = 3, StatMult = 1.25, Color = Color3.fromRGB(255, 196, 50) },
	Emerald = { Shown = 3, Name = "Emerald", Tier = 2, IncomeMult = 4, StatMult = 1.35, Color = Color3.fromRGB(30, 215, 110) },
	Ruby = { Shown = 4, Name = "Ruby", Tier = 3, IncomeMult = 6, StatMult = 1.45, Color = Color3.fromRGB(225, 30, 70) },
	Diamond = { Shown = 5, Name = "Diamond", Tier = 4, IncomeMult = 8, StatMult = 1.6, Color = Color3.fromRGB(185, 242, 255) },
	Rainbow = { Shown = 7, Name = "Rainbow", Tier = 5, IncomeMult = 12, StatMult = 1.8, Color = Color3.fromRGB(255, 90, 200) },
	Cosmic = { Shown = 10, Name = "Midnight", Tier = 6, IncomeMult = 30, StatMult = 2.2, Color = Color3.fromRGB(40, 36, 110) }, -- Day 17: shown as Midnight (Cosmic is now a rarity); the Id stays for saves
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
	StardustPct = { 5, 10, 20, 40, 80, 150, 170, 190, 215, 240, 265, 285, 300, 320, 340 },
	WingPowerPct = { 5, 10, 20, 40, 80, 150, 170, 190, 215, 240, 265, 285, 300, 320, 340 },
	SpeedPct = { 1, 2, 3, 5, 7, 9, 10, 10, 11, 11, 12, 12, 12, 13, 13 },
	Luck = { 0.01, 0.02, 0.05, 0.10, 0.20, 0.35, 0.39, 0.43, 0.47, 0.51, 0.55, 0.58, 0.60, 0.63, 0.66 },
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
-- Row, RowPet: two or more pets stand in a row after the film of the first one (Pets/AllOfThem): 4 s and 0.8 s for each pet
PetsConfig.Wake = { Fall = 3.0, Fade = 0.3, Black = 0.6, Open = 2.0, Rise = 1.9, Greet = 0.9, Row = 4, RowPet = 0.8, Extra = { 0, 0.3, 0.8, 1.5, 3.5, 5.0, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 5.9 }, SecretBlack = 0.8 }

-- Fly & Save Pets (owner, 2026-12-18): a landing no longer hands its pets out. The server rolls three, shows them as
-- masked storm clouds (the pet's species, size and rarity tier, no odds or variant) and saves only the ones the player
-- rescues: PetGachaServer.OfferLanding, HubAction "ChooseRescue", docs/CONTRACTS.md section 13. false = a landing rolls
-- and saves its pets as before.
PetsConfig.StarterPet = "BalloonPiglet" -- every new profile's first landing gives it (FlightServer); gifts skip it
PetsConfig.RescueOffer = true
-- Slots: pets in an offer. Seconds: how long the offer stays open, counted from the landing; the fall film (18.5 s at most, and
-- half a second of clouds before it) plays inside it, so the pick itself keeps its 30 s fuse.
-- CallBack: seconds after the result in which a Save All 3 the player asks for still brings back the pets that ran away; the
-- reveal (a film of up to 49 s) and the row of two saved pets (Wake.Row) play inside it; WakeReveal shows the offer 10 s at most.
PetsConfig.Rescue = { Slots = 3, Seconds = 50, CallBack = 72 }

PetsConfig.Footprint = {
	SkyChick = 2.67, CloudSlime = 4.45, WindBunny = 3.34, PrismFox = 4.14, SparkWolf = 4.25, OrbitDrone = 4.05,
	CloudPuppy = 4.30, SkyUnicorn = 4.66, ThunderOwl = 3.29, StarHamster = 3.55, AlienJelly = 3.89, GoldenRobin = 4.17,
	LightningGriffin = 6.94, MechaDog = 5.07, MoonRabbit = 3.11, GalaxyShark = 5.50, RainbowPegasus = 8.02, CraterGolem = 5.40,
	CosmicLion = 5.94, StormDragon = 9.45, AstroCat = 5.68, LunarWolf = 6.25, StarlightPhoenix = 9.36, NebulaDragon = 11.04,
	MagmaHound = 5.71, LavaTortoise = 5.5, PlasmaRex = 6.1, EmberWyrm = 11.98, SnowPenguin = 3.93, FrostYeti = 5.05,
	CrystalWhale = 6.82, AuroraStag = 4.82, HoverBot = 5.02, CyberAlien = 3.11, LaserPanther = 6.68, SaucerSquid = 6.35,
	-- Day 17 wave 1
	CloverLadybug = 4.46, BalloonPiglet = 3.6, ZephyrDragonfly = 7.49, SunrisePeacock = 9.36, GumdropFrog = 2.75, SherbetMacaw = 5.0,
	KaleidoChameleon = 5.8, SpectrumGlider = 6.7, StaticHedgehog = 3.3, CoilSnail = 3.3, TempestRhino = 4.99, TeslaEel = 6.7,
	RadarBat = 3.18, CometTadpole = 3.3, PlanetOtter = 5.3, VoyagerAlbatross = 9.13, DustArmadillo = 3.6, SlumberKoala = 3.37,
	LunaMoth = 5.61, SeleneSwan = 6.57, TwinkleSeahorse = 2.17, DipperPelican = 3.6, NovaCaterpillar = 4.3, MeteorManta = 4.6,
	CinderSalamander = 3.6, AshVulture = 3.42, BlazePanda = 4.73, DuneCamel = 4.3, RingletSeal = 3.6, HollyCardinal = 2.79,
	GlacierOx = 4.64, IcefallKoi = 4.3, NeonAxolotl = 5.3, CircuitCobra = 4.75, PhotonMantis = 5.55, BeamCow = 5.38,
	-- Day 17 wave 2
	LureAngler = 5.3, GravitonHippo = 5.3, VortexOctopus = 5.82, SingularitySerpent = 6.3, UmbraRaven = 9.63, QuasarPangolin = 6.5,
	SpiralNautilus = 6.4, VoidKitsune = 7.62, AmbrosiaBee = 4.93, HeraldRooster = 5.3, HalcyonKingfisher = 5.7, HerculesBeetle = 6.3,
	HopliteBoar = 5.14, ZeusEagle = 11.22, OracleDolphin = 6.6, MarbleCerberus = 8.88, PiscesTwins = 6.39, StarclawCrab = 7.18,
	ScorpioScorpion = 5.7, TaurusBull = 6.3, PolarisBear = 5.21, CapricornSeagoat = 6.3, AriesRam = 6.6, ZenithGiraffe = 4.33,
	-- Day 18 wave 3
	ClockworkCuckoo = 5.8, BygoneDodo = 6.3, PendulumAnkylo = 6.4, DialTriceratops = 6.5, SabreCub = 6.6, MillenniumCrane = 5.68,
	ParadoxPtero = 9.87, EpochMammoth = 7.0, RelicPlesio = 7.4, SapdropGecko = 5.8, DewdropCapybara = 6.3, FruitbeakToucan = 6.4,
	BlossomSloth = 6.5, SunfurMonkey = 4.7, LanternFirefly = 6.7, LeafsailAnt = 5.22, CrownQuetzal = 6.68, RunetailSquirrel = 7.4,
	BubblePuffer = 5.54, TidepoolPlatypus = 6.3, DeepjawCroc = 6.4, LanceSwordfish = 6.5, CoralFlamingo = 4.12, WishingStarfish = 6.7,
	HarlequinShrimp = 6.8, SunrayLionfish = 7.81, SirenManatee = 7.4, DaybreakSunfish = 3.94, EarthdiverBeaver = 6.3, LoomSpider = 6.4,
	NectarHummingbird = 7.75, DawnFalcon = 8.97, StarhopKangaroo = 6.7, SunbaskIguana = 6.8, RadiantLlama = 4.82, SunScarab = 7.4,
	-- the Release Bundle's pet (Exclusives): its spread wings
	AngelCapybara = 10.29,
	-- the pets of Frostfall (Exclusives), their spread wings too
	FrostMammoth = 8.49, SnowLeopard = 8.66,
} :: { [string]: number }

-- How big a pen draws its pets (owner, 2026-12-23: sizes up to 7x). Side = the longest a pet gets there in studs, Floor =
-- the square studs a pen's pets may cover together. A pet that has the room stands there in its true size; past that the
-- steps between the sizes are squeezed (Least = how far at most), never cut, so a bigger size always stands bigger. Worked
-- out only from what everybody can see of the pen, so every player sees the same. pets: any key -> { Species, Scale }.
PetsConfig.PenRoom = { Side = 26, Floor = 1000, Least = 0.21 }
function PetsConfig.PenScales(pets: { [any]: { Species: string, Scale: number } }): { [any]: number }
	local room, top = PetsConfig.PenRoom, math.log(PetsConfig.Sizes.Colossal.Scale)
	local side, drawn = room.Side, {}
	repeat
		local floor = 0
		for key, p in pets do
			local foot = PetsConfig.Footprint[p.Species] or 5
			drawn[key] = math.max(1, p.Scale) ^ math.clamp(math.log(side / foot) / top, room.Least, 1)
			floor += (foot * drawn[key]) ^ 2
		end
		side *= 0.93
	until floor <= room.Floor or side < 3
	return drawn
end

-- How big a pet is beside its player, following him and in the crater after a rescue: 10 studs long at most; the longest
-- animals still grow by half (2026-12-23, sizes up to 7x: a true Colossal hid him and stood in the lens)
function PetsConfig.BesideScale(species: string, scale: number): number
	return math.min(scale, math.max(1 + (scale - 1) / 12, 10 / (PetsConfig.Footprint[species] or 5)))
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
	{ Id = "ZephyrDragonfly", Name = "Zephyr Dragonfly", Rarity = "Mythic", Section = 1, Role = "Speed", Refs = {}, Colors = { Primary = c(60, 215, 170), Secondary = c(215, 250, 255), Accent = c(255, 235, 120) }, Flying = true },
	{ Id = "SunrisePeacock", Name = "Sunrise Peacock", Rarity = "Sacred", Section = 1, Role = "Luck", Refs = {}, Colors = { Primary = c(255, 196, 70), Secondary = c(250, 248, 240), Accent = c(60, 215, 230) }, Flying = false },
	-- Section 2: Rainbow Cloudlands (Day 17: eight species, rarest last)
	{ Id = "CloudSlime", Name = "Cloud Slime", Rarity = "Common", Section = 2, Role = "Luck", Refs = { "REF-112", "REF-113" }, Colors = { Primary = c(255, 170, 220), Secondary = c(150, 210, 255), Accent = c(255, 255, 255) }, Flying = false },
	{ Id = "GumdropFrog", Name = "Gumdrop Frog", Rarity = "Common", Section = 2, Role = "Speed", Refs = {}, Colors = { Primary = c(130, 240, 190), Secondary = c(255, 170, 210), Accent = c(255, 240, 130) }, Flying = false },
	{ Id = "PrismFox", Name = "Prism Fox", Rarity = "Uncommon", Section = 2, Role = "Speed", Refs = { "REF-114", "REF-115" }, Colors = { Primary = c(255, 128, 100), Secondary = c(90, 230, 240), Accent = c(255, 255, 255) }, Flying = false },
	{ Id = "SkyUnicorn", Name = "Sky Unicorn", Rarity = "Rare", Section = 2, Role = "Luck", Refs = { "REF-116", "REF-117" }, Colors = { Primary = c(255, 255, 255), Secondary = c(255, 180, 230), Accent = c(255, 210, 60) }, Flying = false },
	{ Id = "SherbetMacaw", Name = "Sherbet Macaw", Rarity = "Epic", Section = 2, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 96, 84), Secondary = c(255, 214, 70), Accent = c(70, 190, 255) }, Flying = true },
	{ Id = "RainbowPegasus", Name = "Rainbow Pegasus", Rarity = "Legendary", Section = 2, Role = "WingPower", Refs = { "REF-118", "REF-119" }, Colors = { Primary = c(255, 255, 255), Secondary = c(160, 220, 255), Accent = c(255, 120, 200) }, Flying = true },
	{ Id = "KaleidoChameleon", Name = "Kaleido Chameleon", Rarity = "Mythic", Section = 2, Role = "Stardust", Refs = {}, Colors = { Primary = c(120, 225, 110), Secondary = c(70, 200, 235), Accent = c(255, 226, 90) }, Flying = false },
	{ Id = "SpectrumGlider", Name = "Spectrum Glider", Rarity = "Sacred", Section = 2, Role = "Stardust", Refs = {}, Colors = { Primary = c(190, 170, 255), Secondary = c(255, 120, 200), Accent = c(110, 230, 255) }, Flying = true },
	-- Section 3: Thunder Spire (Day 17: eight species, rarest last)
	{ Id = "StaticHedgehog", Name = "Static Hedgehog", Rarity = "Common", Section = 3, Role = "Stardust", Refs = {}, Colors = { Primary = c(246, 226, 184), Secondary = c(72, 68, 100), Accent = c(255, 230, 40) }, Flying = false },
	{ Id = "CoilSnail", Name = "Coil Snail", Rarity = "Common", Section = 3, Role = "Luck", Refs = {}, Colors = { Primary = c(255, 196, 120), Secondary = c(190, 120, 70), Accent = c(60, 230, 255) }, Flying = false },
	{ Id = "SparkWolf", Name = "Spark Wolf", Rarity = "Uncommon", Section = 3, Role = "Speed", Refs = { "REF-120", "REF-121" }, Colors = { Primary = c(60, 150, 255), Secondary = c(200, 230, 255), Accent = c(255, 230, 40) }, Flying = false },
	{ Id = "ThunderOwl", Name = "Thunder Owl", Rarity = "Rare", Section = 3, Role = "Luck", Refs = { "REF-122", "REF-123" }, Colors = { Primary = c(40, 60, 130), Secondary = c(255, 200, 60), Accent = c(60, 230, 255) }, Flying = true },
	{ Id = "LightningGriffin", Name = "Lightning Griffin", Rarity = "Epic", Section = 3, Role = "WingPower", Refs = { "REF-124", "REF-125" }, Colors = { Primary = c(70, 150, 255), Secondary = c(255, 205, 60), Accent = c(255, 255, 255) }, Flying = true },
	{ Id = "TempestRhino", Name = "Tempest Rhino", Rarity = "Legendary", Section = 3, Role = "Speed", Refs = {}, Colors = { Primary = c(104, 128, 184), Secondary = c(216, 230, 250), Accent = c(70, 230, 255) }, Flying = false },
	{ Id = "StormDragon", Name = "Storm Dragon", Rarity = "Mythic", Section = 3, Role = "WingPower", Refs = { "REF-126", "REF-127" }, Colors = { Primary = c(60, 220, 240), Secondary = c(200, 210, 225), Accent = c(255, 240, 80) }, Flying = true },
	{ Id = "TeslaEel", Name = "Tesla Eel", Rarity = "Divine", Section = 3, Role = "Stardust", Refs = {}, Colors = { Primary = c(255, 232, 70), Secondary = c(44, 52, 120), Accent = c(90, 240, 255) }, Flying = true },
	-- Section 4: Starlight Orbit (Day 17: eight species, rarest last)
	{ Id = "RadarBat", Name = "Radar Bat", Rarity = "Common", Section = 4, Role = "WingPower", Refs = {}, Colors = { Primary = c(176, 160, 255), Secondary = c(240, 244, 255), Accent = c(60, 230, 255) }, Flying = true },
	{ Id = "CometTadpole", Name = "Comet Tadpole", Rarity = "Common", Section = 4, Role = "Speed", Refs = {}, Colors = { Primary = c(140, 230, 255), Secondary = c(255, 255, 255), Accent = c(255, 226, 90) }, Flying = true },
	{ Id = "OrbitDrone", Name = "Orbit Drone", Rarity = "Uncommon", Section = 4, Role = "Stardust", Refs = { "REF-128", "REF-129" }, Colors = { Primary = c(245, 248, 255), Secondary = c(60, 230, 255), Accent = c(40, 50, 70) }, Flying = true },
	{ Id = "StarHamster", Name = "Star Hamster", Rarity = "Rare", Section = 4, Role = "Stardust", Refs = { "REF-130", "REF-131" }, Colors = { Primary = c(255, 160, 70), Secondary = c(255, 240, 215), Accent = c(170, 230, 255) }, Flying = true },
	{ Id = "MechaDog", Name = "Mecha Dog", Rarity = "Epic", Section = 4, Role = "Speed", Refs = { "REF-132", "REF-133" }, Colors = { Primary = c(245, 248, 255), Secondary = c(40, 90, 220), Accent = c(60, 230, 255) }, Flying = false },
	{ Id = "PlanetOtter", Name = "Planet Otter", Rarity = "Legendary", Section = 4, Role = "Luck", Refs = {}, Colors = { Primary = c(64, 128, 178), Secondary = c(240, 232, 214), Accent = c(60, 230, 255) }, Flying = true },
	{ Id = "AstroCat", Name = "Astro Cat", Rarity = "Mythic", Section = 4, Role = "Luck", Refs = { "REF-134", "REF-135" }, Colors = { Primary = c(70, 60, 120), Secondary = c(250, 250, 255), Accent = c(90, 240, 255) }, Flying = true },
	{ Id = "VoyagerAlbatross", Name = "Voyager Albatross", Rarity = "Divine", Section = 4, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 204, 84), Secondary = c(250, 250, 255), Accent = c(60, 200, 255) }, Flying = true },
	-- Section 5: Lunar Crater (Day 17: eight species, rarest last)
	{ Id = "DustArmadillo", Name = "Dust Armadillo", Rarity = "Uncommon", Section = 5, Role = "Speed", Refs = {}, Colors = { Primary = c(232, 200, 170), Secondary = c(150, 130, 150), Accent = c(140, 230, 255) }, Flying = false },
	{ Id = "SlumberKoala", Name = "Slumber Koala", Rarity = "Uncommon", Section = 5, Role = "Luck", Refs = {}, Colors = { Primary = c(176, 160, 214), Secondary = c(240, 240, 250), Accent = c(255, 226, 120) }, Flying = false },
	{ Id = "AlienJelly", Name = "Alien Jelly", Rarity = "Rare", Section = 5, Role = "Luck", Refs = { "REF-136", "REF-137" }, Colors = { Primary = c(140, 255, 80), Secondary = c(60, 230, 255), Accent = c(255, 255, 255) }, Flying = true },
	{ Id = "LunaMoth", Name = "Luna Moth", Rarity = "Rare", Section = 5, Role = "WingPower", Refs = {}, Colors = { Primary = c(190, 245, 170), Secondary = c(255, 250, 225), Accent = c(255, 150, 200) }, Flying = true },
	{ Id = "MoonRabbit", Name = "Moon Rabbit", Rarity = "Epic", Section = 5, Role = "Stardust", Refs = { "REF-138", "REF-139" }, Colors = { Primary = c(235, 240, 255), Secondary = c(160, 200, 255), Accent = c(255, 220, 90) }, Flying = false },
	{ Id = "CraterGolem", Name = "Crater Golem", Rarity = "Legendary", Section = 5, Role = "Stardust", Refs = { "REF-140", "REF-141" }, Colors = { Primary = c(150, 150, 165), Secondary = c(60, 160, 255), Accent = c(140, 230, 255) }, Flying = false },
	{ Id = "LunarWolf", Name = "Lunar Wolf", Rarity = "Mythic", Section = 5, Role = "Speed", Refs = { "REF-142", "REF-143" }, Colors = { Primary = c(200, 205, 235), Secondary = c(70, 60, 150), Accent = c(255, 230, 120) }, Flying = false },
	{ Id = "SeleneSwan", Name = "Selene Swan", Rarity = "Celestial", Section = 5, Role = "WingPower", Refs = {}, Colors = { Primary = c(248, 250, 255), Secondary = c(150, 190, 255), Accent = c(255, 226, 130) }, Flying = true },
	-- Section 6: Zodiac Nebula (Day 17: eight species, rarest last)
	{ Id = "TwinkleSeahorse", Name = "Twinkle Seahorse", Rarity = "Uncommon", Section = 6, Role = "Luck", Refs = {}, Colors = { Primary = c(255, 124, 150), Secondary = c(150, 90, 220), Accent = c(255, 214, 90) }, Flying = true },
	{ Id = "DipperPelican", Name = "Dipper Pelican", Rarity = "Uncommon", Section = 6, Role = "Stardust", Refs = {}, Colors = { Primary = c(250, 240, 246), Secondary = c(255, 176, 70), Accent = c(150, 90, 230) }, Flying = true },
	{ Id = "NovaCaterpillar", Name = "Nova Caterpillar", Rarity = "Rare", Section = 6, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 150, 80), Secondary = c(255, 90, 190), Accent = c(255, 250, 230) }, Flying = false },
	{ Id = "MeteorManta", Name = "Meteor Manta", Rarity = "Rare", Section = 6, Role = "Speed", Refs = {}, Colors = { Primary = c(110, 240, 200), Secondary = c(255, 250, 240), Accent = c(255, 120, 90) }, Flying = true },
	{ Id = "GalaxyShark", Name = "Galaxy Shark", Rarity = "Epic", Section = 6, Role = "Speed", Refs = { "REF-144", "REF-145" }, Colors = { Primary = c(110, 60, 200), Secondary = c(255, 90, 200), Accent = c(255, 255, 255) }, Flying = true },
	{ Id = "CosmicLion", Name = "Cosmic Lion", Rarity = "Legendary", Section = 6, Role = "Stardust", Refs = { "REF-146", "REF-147" }, Colors = { Primary = c(255, 195, 60), Secondary = c(120, 60, 200), Accent = c(255, 120, 230) }, Flying = false },
	{ Id = "StarlightPhoenix", Name = "Starlight Phoenix", Rarity = "Mythic", Section = 6, Role = "WingPower", Refs = { "REF-148", "REF-149" }, Colors = { Primary = c(255, 70, 190), Secondary = c(255, 200, 60), Accent = c(255, 255, 255) }, Flying = true },
	{ Id = "NebulaDragon", Name = "Nebula Dragon", Rarity = "Celestial", Section = 6, Role = "Luck", Refs = { "REF-150", "REF-151" }, Colors = { Primary = c(100, 50, 180), Secondary = c(255, 200, 70), Accent = c(255, 110, 240) }, Flying = true },
	-- Section 7: Mars Magma Core (Day 16) (Day 17: eight species, rarest last)
	{ Id = "CinderSalamander", Name = "Cinder Salamander", Rarity = "Uncommon", Section = 7, Role = "Speed", Refs = {}, Colors = { Primary = c(255, 186, 40), Secondary = c(44, 34, 40), Accent = c(255, 96, 30) }, Flying = false },
	{ Id = "AshVulture", Name = "Ash Vulture", Rarity = "Uncommon", Section = 7, Role = "WingPower", Refs = {}, Colors = { Primary = c(206, 196, 190), Secondary = c(70, 56, 60), Accent = c(255, 90, 50) }, Flying = true },
	{ Id = "BlazePanda", Name = "Blaze Panda", Rarity = "Rare", Section = 7, Role = "Luck", Refs = {}, Colors = { Primary = c(236, 110, 50), Secondary = c(255, 240, 220), Accent = c(255, 214, 80) }, Flying = false },
	{ Id = "DuneCamel", Name = "Dune Camel", Rarity = "Rare", Section = 7, Role = "Stardust", Refs = {}, Colors = { Primary = c(236, 180, 112), Secondary = c(150, 84, 60), Accent = c(255, 130, 40) }, Flying = false },
	{ Id = "MagmaHound", Name = "Magma Hound", Rarity = "Epic", Section = 7, Role = "Speed", Refs = { "REF-200" }, Colors = { Primary = c(60, 40, 45), Secondary = c(255, 120, 40), Accent = c(255, 220, 80) }, Flying = false },
	{ Id = "LavaTortoise", Name = "Lava Tortoise", Rarity = "Legendary", Section = 7, Role = "Stardust", Refs = { "REF-198" }, Colors = { Primary = c(90, 60, 50), Secondary = c(255, 100, 30), Accent = c(255, 200, 60) }, Flying = false },
	{ Id = "PlasmaRex", Name = "Plasma Rex", Rarity = "Mythic", Section = 7, Role = "WingPower", Refs = { "REF-200" }, Colors = { Primary = c(200, 50, 40), Secondary = c(255, 170, 60), Accent = c(255, 240, 120) }, Flying = false },
	{ Id = "EmberWyrm", Name = "Ember Wyrm", Rarity = "Eternal", Section = 7, Role = "Luck", Refs = { "REF-199" }, Colors = { Primary = c(40, 20, 30), Secondary = c(255, 90, 30), Accent = c(255, 230, 90) }, Flying = true },
	-- Section 8: Saturnian Ice Rings (Day 17: eight species, rarest last)
	{ Id = "RingletSeal", Name = "Ringlet Seal", Rarity = "Uncommon", Section = 8, Role = "Luck", Refs = {}, Colors = { Primary = c(255, 240, 196), Secondary = c(236, 214, 160), Accent = c(255, 210, 90) }, Flying = false },
	{ Id = "HollyCardinal", Name = "Holly Cardinal", Rarity = "Uncommon", Section = 8, Role = "WingPower", Refs = {}, Colors = { Primary = c(228, 44, 52), Secondary = c(44, 36, 48), Accent = c(240, 250, 255) }, Flying = true },
	{ Id = "GlacierOx", Name = "Glacier Ox", Rarity = "Rare", Section = 8, Role = "Stardust", Refs = {}, Colors = { Primary = c(184, 118, 72), Secondary = c(250, 236, 214), Accent = c(150, 230, 255) }, Flying = false },
	{ Id = "IcefallKoi", Name = "Icefall Koi", Rarity = "Rare", Section = 8, Role = "Speed", Refs = {}, Colors = { Primary = c(255, 112, 50), Secondary = c(252, 252, 255), Accent = c(255, 214, 90) }, Flying = true },
	{ Id = "SnowPenguin", Name = "Snow Penguin", Rarity = "Epic", Section = 8, Role = "Stardust", Refs = { "REF-202" }, Colors = { Primary = c(40, 60, 110), Secondary = c(245, 250, 255), Accent = c(255, 200, 60) }, Flying = false },
	{ Id = "FrostYeti", Name = "Frost Yeti", Rarity = "Legendary", Section = 8, Role = "WingPower", Refs = { "REF-203" }, Colors = { Primary = c(235, 245, 255), Secondary = c(120, 200, 255), Accent = c(70, 90, 160) }, Flying = false },
	{ Id = "CrystalWhale", Name = "Crystal Whale", Rarity = "Mythic", Section = 8, Role = "Luck", Refs = { "REF-203" }, Colors = { Primary = c(120, 210, 255), Secondary = c(230, 250, 255), Accent = c(255, 215, 90) }, Flying = true },
	{ Id = "AuroraStag", Name = "Aurora Stag", Rarity = "Eternal", Section = 8, Role = "Speed", Refs = { "REF-201" }, Colors = { Primary = c(200, 230, 255), Secondary = c(90, 255, 220), Accent = c(200, 120, 255) }, Flying = false },
	-- Section 9: Cyber Mothership (Day 17: eight species, rarest last)
	{ Id = "HoverBot", Name = "Hover Bot", Rarity = "Epic", Section = 9, Role = "Luck", Refs = { "REF-206" }, Colors = { Primary = c(230, 235, 245), Secondary = c(60, 255, 140), Accent = c(150, 80, 255) }, Flying = true },
	{ Id = "NeonAxolotl", Name = "Neon Axolotl", Rarity = "Epic", Section = 9, Role = "Stardust", Refs = {}, Colors = { Primary = c(255, 150, 200), Secondary = c(120, 255, 170), Accent = c(255, 255, 255) }, Flying = false },
	{ Id = "CyberAlien", Name = "Cyber Alien", Rarity = "Legendary", Section = 9, Role = "Stardust", Refs = { "REF-206" }, Colors = { Primary = c(120, 240, 140), Secondary = c(60, 40, 120), Accent = c(60, 255, 200) }, Flying = false },
	{ Id = "LaserPanther", Name = "Laser Panther", Rarity = "Mythic", Section = 9, Role = "Speed", Refs = { "REF-204" }, Colors = { Primary = c(30, 30, 50), Secondary = c(170, 80, 255), Accent = c(60, 255, 150) }, Flying = false },
	{ Id = "CircuitCobra", Name = "Circuit Cobra", Rarity = "Sacred", Section = 9, Role = "Luck", Refs = {}, Colors = { Primary = c(44, 34, 92), Secondary = c(90, 255, 150), Accent = c(176, 96, 255) }, Flying = false },
	{ Id = "PhotonMantis", Name = "Photon Mantis", Rarity = "Divine", Section = 9, Role = "Speed", Refs = {}, Colors = { Primary = c(150, 255, 96), Secondary = c(226, 232, 244), Accent = c(90, 230, 255) }, Flying = false },
	{ Id = "BeamCow", Name = "Beam Cow", Rarity = "Celestial", Section = 9, Role = "WingPower", Refs = {}, Colors = { Primary = c(250, 250, 252), Secondary = c(40, 38, 60), Accent = c(90, 255, 150) }, Flying = false },
	{ Id = "SaucerSquid", Name = "Saucer Squid", Rarity = "Cosmic", Section = 9, Role = "WingPower", Refs = { "REF-205" }, Colors = { Primary = c(90, 70, 180), Secondary = c(60, 255, 160), Accent = c(255, 255, 255) }, Flying = true },
	-- Section 10: Event Horizon (Day 17 wave 2, rarest last)
	{ Id = "LureAngler", Name = "Lure Angler", Rarity = "Epic", Section = 10, Role = "Luck", Refs = {}, Colors = { Primary = c(236, 120, 56), Secondary = c(60, 34, 60), Accent = c(255, 226, 110) }, Flying = true },
	{ Id = "GravitonHippo", Name = "Graviton Hippo", Rarity = "Epic", Section = 10, Role = "Stardust", Refs = {}, Colors = { Primary = c(176, 186, 214), Secondary = c(255, 196, 214), Accent = c(255, 184, 64) }, Flying = false },
	{ Id = "VortexOctopus", Name = "Vortex Octopus", Rarity = "Legendary", Section = 10, Role = "Stardust", Refs = {}, Colors = { Primary = c(124, 76, 232), Secondary = c(255, 120, 210), Accent = c(255, 236, 150) }, Flying = true },
	{ Id = "SingularitySerpent", Name = "Singularity Serpent", Rarity = "Mythic", Section = 10, Role = "Speed", Refs = {}, Colors = { Primary = c(255, 222, 120), Secondary = c(26, 20, 40), Accent = c(150, 90, 255) }, Flying = true },
	{ Id = "UmbraRaven", Name = "Umbra Raven", Rarity = "Sacred", Section = 10, Role = "WingPower", Refs = {}, Colors = { Primary = c(34, 28, 58), Secondary = c(110, 70, 220), Accent = c(255, 190, 70) }, Flying = true },
	{ Id = "QuasarPangolin", Name = "Quasar Pangolin", Rarity = "Divine", Section = 10, Role = "Luck", Refs = {}, Colors = { Primary = c(64, 84, 206), Secondary = c(150, 200, 255), Accent = c(255, 236, 150) }, Flying = false },
	{ Id = "SpiralNautilus", Name = "Spiral Nautilus", Rarity = "Celestial", Section = 10, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 168, 110), Secondary = c(250, 240, 226), Accent = c(255, 226, 120) }, Flying = true },
	{ Id = "VoidKitsune", Name = "Void Kitsune", Rarity = "Cosmic", Section = 10, Role = "Speed", Refs = {}, Colors = { Primary = c(246, 242, 255), Secondary = c(150, 90, 255), Accent = c(255, 200, 80) }, Flying = false },
	-- Section 11: Mount Olympus (Day 17 wave 2, rarest last)
	{ Id = "AmbrosiaBee", Name = "Ambrosia Bee", Rarity = "Epic", Section = 11, Role = "Stardust", Refs = {}, Colors = { Primary = c(255, 206, 60), Secondary = c(60, 44, 40), Accent = c(255, 250, 235) }, Flying = true },
	{ Id = "HeraldRooster", Name = "Herald Rooster", Rarity = "Epic", Section = 11, Role = "Speed", Refs = {}, Colors = { Primary = c(226, 88, 58), Secondary = c(255, 214, 90), Accent = c(250, 250, 245) }, Flying = false },
	{ Id = "HalcyonKingfisher", Name = "Halcyon Kingfisher", Rarity = "Legendary", Section = 11, Role = "Luck", Refs = {}, Colors = { Primary = c(40, 196, 230), Secondary = c(255, 150, 70), Accent = c(250, 250, 255) }, Flying = true },
	{ Id = "HerculesBeetle", Name = "Hercules Beetle", Rarity = "Mythic", Section = 11, Role = "WingPower", Refs = {}, Colors = { Primary = c(206, 196, 84), Secondary = c(44, 40, 50), Accent = c(255, 240, 200) }, Flying = false },
	{ Id = "HopliteBoar", Name = "Hoplite Boar", Rarity = "Sacred", Section = 11, Role = "Stardust", Refs = {}, Colors = { Primary = c(52, 40, 46), Secondary = c(214, 112, 62), Accent = c(70, 160, 255) }, Flying = false },
	{ Id = "ZeusEagle", Name = "Zeus Eagle", Rarity = "Divine", Section = 11, Role = "WingPower", Refs = {}, Colors = { Primary = c(70, 120, 225), Secondary = c(250, 250, 255), Accent = c(255, 236, 110) }, Flying = true },
	{ Id = "OracleDolphin", Name = "Oracle Dolphin", Rarity = "Celestial", Section = 11, Role = "Luck", Refs = {}, Colors = { Primary = c(255, 214, 224), Secondary = c(255, 250, 245), Accent = c(255, 206, 70) }, Flying = true },
	{ Id = "MarbleCerberus", Name = "Marble Cerberus", Rarity = "Supreme", Section = 11, Role = "Speed", Refs = {}, Colors = { Primary = c(246, 242, 234), Secondary = c(80, 170, 255), Accent = c(255, 206, 70) }, Flying = false },
	-- Section 12: Astral Pantheon (Day 17 wave 2, rarest last)
	{ Id = "PiscesTwins", Name = "Pisces Twins", Rarity = "Epic", Section = 12, Role = "Luck", Refs = {}, Colors = { Primary = c(120, 230, 220), Secondary = c(255, 170, 190), Accent = c(255, 240, 170) }, Flying = true },
	{ Id = "StarclawCrab", Name = "Starclaw Crab", Rarity = "Epic", Section = 12, Role = "Stardust", Refs = {}, Colors = { Primary = c(255, 108, 86), Secondary = c(255, 226, 200), Accent = c(120, 240, 255) }, Flying = false },
	{ Id = "ScorpioScorpion", Name = "Scorpio Scorpion", Rarity = "Legendary", Section = 12, Role = "Speed", Refs = {}, Colors = { Primary = c(96, 76, 214), Secondary = c(40, 36, 90), Accent = c(255, 70, 64) }, Flying = false },
	{ Id = "TaurusBull", Name = "Taurus Bull", Rarity = "Mythic", Section = 12, Role = "WingPower", Refs = {}, Colors = { Primary = c(246, 246, 252), Secondary = c(44, 64, 156), Accent = c(255, 206, 80) }, Flying = false },
	{ Id = "PolarisBear", Name = "Polaris Bear", Rarity = "Sacred", Section = 12, Role = "Luck", Refs = {}, Colors = { Primary = c(32, 46, 112), Secondary = c(120, 170, 255), Accent = c(255, 240, 170) }, Flying = false },
	{ Id = "CapricornSeagoat", Name = "Capricorn Seagoat", Rarity = "Divine", Section = 12, Role = "Speed", Refs = {}, Colors = { Primary = c(40, 196, 176), Secondary = c(240, 250, 248), Accent = c(170, 120, 255) }, Flying = true },
	{ Id = "AriesRam", Name = "Aries Ram", Rarity = "Celestial", Section = 12, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 206, 70), Secondary = c(255, 240, 212), Accent = c(255, 110, 120) }, Flying = false },
	{ Id = "ZenithGiraffe", Name = "Zenith Giraffe", Rarity = "Supreme", Section = 12, Role = "Stardust", Refs = {}, Colors = { Primary = c(255, 168, 104), Secondary = c(250, 250, 255), Accent = c(120, 230, 255) }, Flying = false },
	-- Section 13: Chrono Sanctum (rarest last)
	{ Id = "ClockworkCuckoo", Name = "Clockwork Cuckoo", Rarity = "Legendary", Section = 13, Role = "Luck", Refs = {}, Colors = { Primary = c(60, 190, 200), Secondary = c(250, 244, 230), Accent = c(255, 236, 170) }, Flying = false },
	{ Id = "BygoneDodo", Name = "Bygone Dodo", Rarity = "Mythic", Section = 13, Role = "Stardust", Refs = {}, Colors = { Primary = c(150, 172, 206), Secondary = c(250, 240, 220), Accent = c(255, 206, 90) }, Flying = false },
	{ Id = "PendulumAnkylo", Name = "Pendulum Ankylo", Rarity = "Sacred", Section = 13, Role = "WingPower", Refs = {}, Colors = { Primary = c(22, 108, 118), Secondary = c(200, 140, 70), Accent = c(64, 224, 200) }, Flying = false },
	{ Id = "DialTriceratops", Name = "Dial Triceratops", Rarity = "Divine", Section = 13, Role = "Stardust", Refs = {}, Colors = { Primary = c(110, 228, 170), Secondary = c(250, 246, 230), Accent = c(60, 150, 255) }, Flying = false },
	{ Id = "SabreCub", Name = "Sabre Cub", Rarity = "Celestial", Section = 13, Role = "Speed", Refs = {}, Colors = { Primary = c(255, 214, 140), Secondary = c(255, 250, 240), Accent = c(64, 224, 200) }, Flying = false },
	{ Id = "MillenniumCrane", Name = "Millennium Crane", Rarity = "Eternal", Section = 13, Role = "Luck", Refs = {}, Colors = { Primary = c(250, 250, 252), Secondary = c(36, 36, 52), Accent = c(255, 214, 110) }, Flying = false },
	{ Id = "ParadoxPtero", Name = "Paradox Ptero", Rarity = "Cosmic", Section = 13, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 160, 70), Secondary = c(250, 240, 214), Accent = c(160, 255, 110) }, Flying = true },
	{ Id = "EpochMammoth", Name = "Epoch Mammoth", Rarity = "Supreme", Section = 13, Role = "Stardust", Refs = {}, Colors = { Primary = c(44, 36, 52), Secondary = c(255, 206, 90), Accent = c(64, 224, 200) }, Flying = false },
	{ Id = "RelicPlesio", Name = "Relic Plesio", Rarity = "Secret", Section = 13, Role = "Speed", Refs = {}, Colors = { Primary = c(90, 230, 210), Secondary = c(255, 226, 130), Accent = c(255, 255, 240) }, Flying = true },
	-- Section 14: World Tree (rarest last)
	{ Id = "SapdropGecko", Name = "Sapdrop Gecko", Rarity = "Legendary", Section = 14, Role = "Speed", Refs = {}, Colors = { Primary = c(40, 150, 235), Secondary = c(255, 236, 200), Accent = c(255, 196, 70) }, Flying = false },
	{ Id = "DewdropCapybara", Name = "Dewdrop Capybara", Rarity = "Mythic", Section = 14, Role = "Luck", Refs = {}, Colors = { Primary = c(206, 164, 110), Secondary = c(250, 236, 200), Accent = c(120, 230, 255) }, Flying = false },
	{ Id = "FruitbeakToucan", Name = "Fruitbeak Toucan", Rarity = "Sacred", Section = 14, Role = "WingPower", Refs = {}, Colors = { Primary = c(30, 34, 60), Secondary = c(255, 170, 40), Accent = c(120, 220, 90) }, Flying = true },
	{ Id = "BlossomSloth", Name = "Blossom Sloth", Rarity = "Divine", Section = 14, Role = "Luck", Refs = {}, Colors = { Primary = c(130, 200, 124), Secondary = c(240, 232, 206), Accent = c(255, 150, 200) }, Flying = true },
	{ Id = "SunfurMonkey", Name = "Sunfur Monkey", Rarity = "Celestial", Section = 14, Role = "Speed", Refs = {}, Colors = { Primary = c(255, 190, 70), Secondary = c(120, 180, 255), Accent = c(255, 250, 200) }, Flying = false },
	{ Id = "LanternFirefly", Name = "Lantern Firefly", Rarity = "Eternal", Section = 14, Role = "Luck", Refs = {}, Colors = { Primary = c(190, 255, 90), Secondary = c(50, 60, 70), Accent = c(255, 240, 150) }, Flying = true },
	{ Id = "LeafsailAnt", Name = "Leafsail Ant", Rarity = "Cosmic", Section = 14, Role = "Stardust", Refs = {}, Colors = { Primary = c(236, 72, 60), Secondary = c(160, 255, 90), Accent = c(255, 230, 120) }, Flying = false },
	{ Id = "CrownQuetzal", Name = "Crown Quetzal", Rarity = "Supreme", Section = 14, Role = "WingPower", Refs = {}, Colors = { Primary = c(246, 250, 244), Secondary = c(40, 200, 130), Accent = c(255, 206, 90) }, Flying = true },
	{ Id = "RunetailSquirrel", Name = "Runetail Squirrel", Rarity = "Secret", Section = 14, Role = "Stardust", Refs = {}, Colors = { Primary = c(255, 160, 60), Secondary = c(255, 244, 220), Accent = c(140, 255, 170) }, Flying = false },
	-- Section 15: Starsea Lagoon (rarest last)
	{ Id = "BubblePuffer", Name = "Bubble Puffer", Rarity = "Legendary", Section = 15, Role = "WingPower", Refs = {}, Colors = { Primary = c(124, 232, 222), Secondary = c(250, 250, 245), Accent = c(170, 120, 255) }, Flying = true },
	{ Id = "TidepoolPlatypus", Name = "Tidepool Platypus", Rarity = "Mythic", Section = 15, Role = "Stardust", Refs = {}, Colors = { Primary = c(60, 150, 196), Secondary = c(255, 176, 70), Accent = c(255, 240, 170) }, Flying = false },
	{ Id = "DeepjawCroc", Name = "Deepjaw Croc", Rarity = "Sacred", Section = 15, Role = "Speed", Refs = {}, Colors = { Primary = c(20, 110, 82), Secondary = c(200, 230, 150), Accent = c(90, 240, 255) }, Flying = false },
	{ Id = "LanceSwordfish", Name = "Lance Swordfish", Rarity = "Divine", Section = 15, Role = "Speed", Refs = {}, Colors = { Primary = c(70, 130, 255), Secondary = c(236, 244, 255), Accent = c(255, 240, 150) }, Flying = true },
	{ Id = "CoralFlamingo", Name = "Coral Flamingo", Rarity = "Celestial", Section = 15, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 130, 160), Secondary = c(255, 236, 230), Accent = c(255, 214, 110) }, Flying = false },
	{ Id = "WishingStarfish", Name = "Wishing Starfish", Rarity = "Eternal", Section = 15, Role = "Luck", Refs = {}, Colors = { Primary = c(255, 236, 170), Secondary = c(255, 255, 245), Accent = c(90, 240, 255) }, Flying = false },
	{ Id = "HarlequinShrimp", Name = "Harlequin Shrimp", Rarity = "Cosmic", Section = 15, Role = "Speed", Refs = {}, Colors = { Primary = c(150, 240, 96), Secondary = c(255, 140, 50), Accent = c(255, 255, 255) }, Flying = false },
	{ Id = "SunrayLionfish", Name = "Sunray Lionfish", Rarity = "Supreme", Section = 15, Role = "Stardust", Refs = {}, Colors = { Primary = c(250, 246, 238), Secondary = c(255, 206, 90), Accent = c(255, 120, 110) }, Flying = true },
	{ Id = "SirenManatee", Name = "Siren Manatee", Rarity = "Ascended", Section = 15, Role = "Luck", Refs = {}, Colors = { Primary = c(190, 240, 255), Secondary = c(255, 170, 200), Accent = c(255, 236, 150) }, Flying = true },
	-- Section 16: First Light (rarest last)
	{ Id = "DaybreakSunfish", Name = "Daybreak Sunfish", Rarity = "Legendary", Section = 16, Role = "Stardust", Refs = {}, Colors = { Primary = c(190, 214, 244), Secondary = c(250, 250, 255), Accent = c(120, 160, 255) }, Flying = true },
	{ Id = "EarthdiverBeaver", Name = "Earthdiver Beaver", Rarity = "Mythic", Section = 16, Role = "Stardust", Refs = {}, Colors = { Primary = c(186, 128, 82), Secondary = c(250, 224, 180), Accent = c(130, 230, 110) }, Flying = false },
	{ Id = "LoomSpider", Name = "Loom Spider", Rarity = "Sacred", Section = 16, Role = "Luck", Refs = {}, Colors = { Primary = c(40, 34, 92), Secondary = c(120, 100, 220), Accent = c(255, 206, 90) }, Flying = false },
	{ Id = "NectarHummingbird", Name = "Nectar Hummingbird", Rarity = "Divine", Section = 16, Role = "Speed", Refs = {}, Colors = { Primary = c(30, 200, 150), Secondary = c(236, 250, 246), Accent = c(190, 80, 255) }, Flying = true },
	{ Id = "DawnFalcon", Name = "Dawn Falcon", Rarity = "Celestial", Section = 16, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 150, 110), Secondary = c(250, 246, 236), Accent = c(255, 226, 120) }, Flying = true },
	{ Id = "StarhopKangaroo", Name = "Starhop Kangaroo", Rarity = "Eternal", Section = 16, Role = "Speed", Refs = {}, Colors = { Primary = c(160, 240, 225), Secondary = c(255, 246, 226), Accent = c(255, 214, 110) }, Flying = false },
	{ Id = "SunbaskIguana", Name = "Sunbask Iguana", Rarity = "Cosmic", Section = 16, Role = "WingPower", Refs = {}, Colors = { Primary = c(170, 250, 90), Secondary = c(255, 170, 50), Accent = c(255, 246, 190) }, Flying = false },
	{ Id = "RadiantLlama", Name = "Radiant Llama", Rarity = "Supreme", Section = 16, Role = "Luck", Refs = {}, Colors = { Primary = c(252, 250, 246), Secondary = c(255, 206, 90), Accent = c(255, 120, 200) }, Flying = false },
	{ Id = "SunScarab", Name = "Sun Scarab", Rarity = "Primordial", Section = 16, Role = "WingPower", Refs = {}, Colors = { Primary = c(255, 196, 50), Secondary = c(40, 30, 60), Accent = c(255, 250, 200) }, Flying = false },
} :: { PetDef }

-- Pets that are only sold (owner, 2026-12-23: "make a exclusive bundle on release that only has a limited amount of a certain
-- pet"). They stay out of List, so no roll, gift, daily reward, Index page or section count can ever reach them; ById and Get
-- know them, for the saves, the pens, their pay and the cards. Section only sets that pay.
PetsConfig.Exclusives = {
	{ Id = "AngelCapybara", Name = "Angel Capybara", Rarity = "Divine", Section = 1, Role = "Luck", Refs = {}, Colors = { Primary = c(178, 120, 76), Secondary = c(244, 216, 176), Accent = c(250, 196, 62) }, Flying = true, Exclusive = true },
	-- Frostfall's own (docs/FROSTFALL.md, 2026-12-24): for Snowflakes, each once a season
	{ Id = "FrostMammoth", Name = "Frost Mammoth", Rarity = "Divine", Section = 1, Role = "Stardust", Refs = {}, Colors = { Primary = c(226, 238, 255), Secondary = c(255, 236, 208), Accent = c(120, 196, 255) }, Flying = true, Exclusive = true },
	{ Id = "SnowLeopard", Name = "Snow Leopard", Rarity = "Sacred", Section = 1, Role = "Speed", Refs = {}, Colors = { Primary = c(236, 234, 244), Secondary = c(92, 94, 136), Accent = c(150, 136, 255) }, Flying = true, Exclusive = true },
} :: { PetDef }

PetsConfig.ById = {} :: { [string]: PetDef }
for _, list in { PetsConfig.List, PetsConfig.Exclusives } do
	for _, p in list do
		PetsConfig.ById[p.Id] = p
	end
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
