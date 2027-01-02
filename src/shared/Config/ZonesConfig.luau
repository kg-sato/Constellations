--!strict
-- ZonesConfig (FROZEN CONTRACT, Wave 0): the 6 V1 sections along the 20-degree corridor (s = 0..33,300 studs).
-- Day 3 (2026-12-08 brief): every section 1.5x longer (2,700 -> 4,050) and StardustPerStud /
-- pickup amounts x 2/3, so a run pays the same as before; the ground slabs under the corridor are gone (open sky).
-- Day 11: landing pay follows the new balance (the pen and Flap Training matter more);
-- tools/playtest_sim.py shows what a change does.
-- Corridor ranges, ground Z, rewards: docs/Constellation_V1_Tech_Spec.md section 3 + GDD section 4.
-- Day 16 (owner: add more sections, pets and wings): sections 7-9 (Update 1 of the GDD roadmap: Mars Magma Core, Saturnian
-- Ice Rings, Cyber Mothership) continue the same diagonal to 7,500 studs, each with 4 pets and its own wing tier.
-- 2027-01-02 (a new player flew 41 s in his first ten minutes, 2.5 to 7.4 s a flight): sections 1 to 5 are 900 to 1,200 studs long (450 to 825
-- before), with as many hoops, pickups, storm clouds and props a stud as they had; StardustPerStud pays a flight what it paid. All behind moved on by 2,300.
-- Pet pools are derived in LuckMath.GetZoneTable from PetsConfig (deepest-section pet of each rarity, see docs/CONTRACTS.md).

export type Breakthrough = {
	Pedestals: number?, -- +N pedestal slots
	PotionMinutes: number?, -- N minutes of 2x Luck (the Shop's luck potion)
	GuaranteedRarityMin: string?, -- next drop guaranteed at least this rarity (first landing only)
	UnlockAutoDelete: boolean?,
	SpeedPct: number?, -- permanent +N% wing speed
	MultiPetTier: number?, -- raise MultiPetTier to at least N
	LuckAdd: number?, -- permanent additive luck
	Trail: string?, -- cosmetic trail id
}

export type ZoneDef = {
	Id: number,
	Name: string,
	ShortName: string,
	StartS: number,
	EndS: number,
	RefSpeed: number, -- wing speed (studs/sec) the section is tuned for
	RefFlightTime: number,
	StormClouds: number, -- static storm clouds placed in this section (0 = none)
	RingGapMult: number, -- spacing multiplier for Star Rings (Lunar Crater: wider gaps)
	StardustPerStud: number, -- flight reward: floor(distanceInto/landing s * this) at landing
	Pickups: number?, -- how many of them lie in it (SpawnPlan.PICKUPS_PER_ZONE if not said); together they pay what that many of Amount do
	Pickup: { Id: string, Name: string, Ref: string, Effect: "Stardust" | "RunLuck", Amount: number }, -- RunLuck: added to the run's times number of luck (RunLuckX; 2027-01-01: the same in every section, a hoop gives about as much)
	GateRef: string,
	ShatterRef: string,
	GroundRef: string,
	Colors: { Accent: Color3, GroundTop: Color3, GroundTrim: Color3, Sky: Color3, Fog: Color3 },
	Lighting: { ClockTime: number, Ambient: Color3, OutdoorAmbient: Color3, FogEnd: number, Brightness: number, AtmosphereDensity: number, AtmosphereColor: Color3, AtmosphereDecay: Color3 },
	Air: { [string]: any }, -- the light of the section as one flies through it: Lighting with more haze (HAZE below)
	Breakthrough: Breakthrough,
}

local ZonesConfig = {}

ZonesConfig.CORRIDOR_LENGTH = 33300 -- 2026-12-25: sections 13-16 (docs/DAY17_SECTIONS_PETS_DESIGN.md 1.11), made 3,150 to 6,700 long: at 1,650 to 1,950 a player with wings 10 was through all four in ten minutes; 11850 with twelve
-- where the gate to section 2 and the cliff round it stand for who looks from the hub (the end of section 1 until 2027-01-02). The real ones are twice as far
-- away, where a phone draws nothing: WorldBuilder puts a copy into ReplicatedStorage.HubGate, Flight/HubAmbience sets it up while he is in the hub
ZonesConfig.HUB_GATE_S = 450
-- 2026-12-25 (owner: no long AFK sessions): a landing as far as his best one pays at least this many seconds of his pen, so a
-- flight brings more than the same time spent waiting, in every section (LuckMath.LandingPay; about 1.5 times as much, tools/pace.py). 60 until
-- 2027-01-01: hoops, a good start and the airship pay luck now and no money
ZonesConfig.LANDING_PEN_SECONDS = 90
ZonesConfig.CARD_SECONDS = 5 -- how long the card of a section reached for the first time stays up (server budget and both reveals)
ZonesConfig.PAYOUT_SCALE = 2 / 3 -- Day 3 stretch: per-stud rates and pickup amounts x 2/3 (1 / 1.5)

local function c(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

ZonesConfig.List = {
	{
		Id = 1, Name = "Breeze Valley", ShortName = "BREEZE VALLEY", StartS = 0, EndS = 900,
		RefSpeed = 60, RefFlightTime = 7.5, StormClouds = 0, RingGapMult = 1.0, StardustPerStud = 0.165, Pickups = 6,
		Pickup = { Id = "GoldenFeather", Name = "Golden Feather", Ref = "REF-060", Effect = "Stardust", Amount = 25 * 2 / 3 },
		GateRef = "REF-059", ShatterRef = "REF-063", GroundRef = "REF-061",
		Colors = { Accent = c(120, 230, 70), GroundTop = c(110, 210, 70), GroundTrim = c(240, 240, 235), Sky = c(120, 190, 255), Fog = c(200, 230, 255) },
		Lighting = { ClockTime = 13.5, Ambient = c(120, 130, 150), OutdoorAmbient = c(170, 180, 200), FogEnd = 1400, Brightness = 2.6, ColorShift_Top = c(0, 0, 0), AtmosphereDensity = 0.28, AtmosphereColor = c(200, 228, 255), AtmosphereDecay = c(120, 170, 230) },
		Breakthrough = {},
	},
	{
		Id = 2, Name = "Rainbow Cloudlands", ShortName = "RAINBOW CLOUDLANDS", StartS = 900, EndS = 1950,
		RefSpeed = 100, RefFlightTime = 9.75, StormClouds = 12, RingGapMult = 1.0, StardustPerStud = 0.35, Pickups = 6,
		Pickup = { Id = "PrismStar", Name = "Prism Star", Ref = "REF-068", Effect = "RunLuck", Amount = 0.5 },
		GateRef = "REF-067", ShatterRef = "REF-071", GroundRef = "REF-069",
		Colors = { Accent = c(255, 120, 210), GroundTop = c(242, 172, 220), GroundTrim = c(255, 170, 225), Sky = c(255, 200, 235), Fog = c(255, 225, 245) },
		Lighting = { ClockTime = 14.5, Ambient = c(150, 130, 160), OutdoorAmbient = c(200, 180, 210), FogEnd = 1500, Brightness = 2.8, ColorShift_Top = c(0, 0, 0), AtmosphereDensity = 0.26, AtmosphereColor = c(255, 215, 240), AtmosphereDecay = c(190, 160, 255) },
		Breakthrough = { Pedestals = 1, PotionMinutes = 3 },
	},
	{
		Id = 3, Name = "Thunder Spire", ShortName = "THUNDER SPIRE", StartS = 1950, EndS = 3100,
		RefSpeed = 140, RefFlightTime = 11.25, StormClouds = 19, RingGapMult = 1.0, StardustPerStud = 0.91, Pickups = 6,
		Pickup = { Id = "SparkOrb", Name = "Lightning Spark Orb", Ref = "REF-076", Effect = "Stardust", Amount = 400 * 2 / 3 },
		GateRef = "REF-075", ShatterRef = "REF-079", GroundRef = "REF-077",
		Colors = { Accent = c(60, 220, 255), GroundTop = c(55, 60, 75), GroundTrim = c(60, 220, 255), Sky = c(70, 90, 140), Fog = c(110, 130, 170) },
		Lighting = { ClockTime = 16.8, Ambient = c(95, 95, 120), OutdoorAmbient = c(118, 118, 152), FogEnd = 1300, Brightness = 2.9, ColorShift_Top = c(30, 40, 48), AtmosphereDensity = 0.36, AtmosphereColor = c(150, 185, 240), AtmosphereDecay = c(86, 96, 170) },
		Breakthrough = { GuaranteedRarityMin = "Legendary", UnlockAutoDelete = true },
	},
	{
		Id = 4, Name = "Starlight Orbit", ShortName = "STARLIGHT ORBIT", StartS = 3100, EndS = 4300,
		RefSpeed = 180, RefFlightTime = 12.9, StormClouds = 19, RingGapMult = 1.0, StardustPerStud = 2.6, Pickups = 5,
		Pickup = { Id = "SolarCell", Name = "Solar Core Cell", Ref = "REF-084", Effect = "RunLuck", Amount = 0.5 },
		GateRef = "REF-083", ShatterRef = "REF-087", GroundRef = "REF-085",
		Colors = { Accent = c(70, 200, 255), GroundTop = c(225, 230, 240), GroundTrim = c(60, 160, 255), Sky = c(30, 50, 120), Fog = c(70, 100, 170) },
		Lighting = { ClockTime = 18.2, Ambient = c(90, 100, 150), OutdoorAmbient = c(100, 115, 170), FogEnd = 1600, Brightness = 1.8, ColorShift_Top = c(0, 0, 0), AtmosphereDensity = 0.22, AtmosphereColor = c(90, 120, 200), AtmosphereDecay = c(40, 60, 140) },
		Breakthrough = { Pedestals = 1, SpeedPct = 5 },
	},
	{
		Id = 5, Name = "Lunar Crater", ShortName = "LUNAR CRATER", StartS = 4300, EndS = 5450,
		RefSpeed = 220, RefFlightTime = 14.25, StormClouds = 20, RingGapMult = 1.4, StardustPerStud = 7.9, Pickups = 4,
		Pickup = { Id = "Moonstone", Name = "Moonstone Shard", Ref = "REF-092", Effect = "Stardust", Amount = 12000 * 2 / 3 },
		GateRef = "REF-091", ShatterRef = "REF-095", GroundRef = "REF-093",
		Colors = { Accent = c(170, 210, 255), GroundTop = c(185, 188, 200), GroundTrim = c(140, 200, 255), Sky = c(25, 25, 70), Fog = c(60, 65, 120) },
		Lighting = { ClockTime = 20.5, Ambient = c(95, 95, 130), OutdoorAmbient = c(112, 114, 158), FogEnd = 1600, Brightness = 2.9, ColorShift_Top = c(36, 30, 10), AtmosphereDensity = 0.27, AtmosphereColor = c(120, 130, 215), AtmosphereDecay = c(50, 50, 130) },
		Breakthrough = { MultiPetTier = 2 },
	},
	{
		Id = 6, Name = "Zodiac Nebula", ShortName = "ZODIAC NEBULA", StartS = 5450, EndS = 6350,
		RefSpeed = 250, RefFlightTime = 15.0, StormClouds = 15, RingGapMult = 1.2, StardustPerStud = 25,
		Pickup = { Id = "FallenStar", Name = "Fallen Star Shard", Ref = "REF-100", Effect = "RunLuck", Amount = 0.5 },
		GateRef = "REF-099", ShatterRef = "REF-103", GroundRef = "REF-101",
		Colors = { Accent = c(255, 90, 220), GroundTop = c(90, 50, 160), GroundTrim = c(255, 200, 70), Sky = c(60, 20, 100), Fog = c(110, 50, 150) },
		Lighting = { ClockTime = 0.5, Ambient = c(130, 90, 170), OutdoorAmbient = c(140, 100, 180), FogEnd = 1700, Brightness = 1.5, ColorShift_Top = c(0, 0, 0), AtmosphereDensity = 0.24, AtmosphereColor = c(150, 80, 200), AtmosphereDecay = c(80, 30, 140) },
		Breakthrough = { Pedestals = 1, LuckAdd = 0.25, Trail = "Pioneer" },
	},
	{
		Id = 7, Name = "Mars Magma Core", ShortName = "MARS MAGMA CORE", StartS = 6350, EndS = 7400,
		RefSpeed = 290, RefFlightTime = 17.2, StormClouds = 16, RingGapMult = 1.3, StardustPerStud = 73,
		Pickup = { Id = "MagmaGem", Name = "Magma Gem", Ref = "REF-198", Effect = "Stardust", Amount = 90000 * 2 / 3 },
		GateRef = "REF-199", ShatterRef = "REF-199", GroundRef = "REF-198",
		Colors = { Accent = c(255, 110, 40), GroundTop = c(90, 45, 40), GroundTrim = c(255, 140, 50), Sky = c(120, 40, 30), Fog = c(170, 70, 50) },
		Lighting = { ClockTime = 17.6, Ambient = c(110, 70, 95), OutdoorAmbient = c(132, 86, 112), FogEnd = 1600, Brightness = 2.7, ColorShift_Top = c(60, 30, 0), AtmosphereDensity = 0.33, AtmosphereColor = c(255, 160, 100), AtmosphereDecay = c(170, 50, 60) },
		Breakthrough = { SpeedPct = 5, PotionMinutes = 3 },
	},
	{
		Id = 8, Name = "Saturnian Ice Rings", ShortName = "SATURN ICE RINGS", StartS = 7400, EndS = 8550,
		RefSpeed = 330, RefFlightTime = 18.5, StormClouds = 17, RingGapMult = 1.25, StardustPerStud = 210,
		Pickup = { Id = "IceComet", Name = "Ice Comet", Ref = "REF-202", Effect = "RunLuck", Amount = 0.5 },
		GateRef = "REF-202", ShatterRef = "REF-202", GroundRef = "REF-201",
		Colors = { Accent = c(120, 225, 255), GroundTop = c(200, 235, 255), GroundTrim = c(255, 210, 90), Sky = c(30, 50, 110), Fog = c(90, 140, 200) },
		Lighting = { ClockTime = 19.5, Ambient = c(100, 115, 160), OutdoorAmbient = c(118, 138, 190), FogEnd = 1700, Brightness = 3.0, ColorShift_Top = c(44, 30, 10), AtmosphereDensity = 0.27, AtmosphereColor = c(165, 205, 255), AtmosphereDecay = c(70, 90, 190) },
		Breakthrough = { LuckAdd = 0.25 },
	},
	{
		Id = 9, Name = "Cyber Mothership", ShortName = "CYBER MOTHERSHIP", StartS = 8550, EndS = 9800,
		RefSpeed = 370, RefFlightTime = 19.8, StormClouds = 18, RingGapMult = 1.2, StardustPerStud = 600,
		Pickup = { Id = "PowerCell", Name = "Power Cell", Ref = "REF-204", Effect = "Stardust", Amount = 1.2e6 * 2 / 3 },
		GateRef = "REF-205", ShatterRef = "REF-205", GroundRef = "REF-204",
		Colors = { Accent = c(90, 255, 150), GroundTop = c(40, 40, 60), GroundTrim = c(160, 90, 255), Sky = c(20, 15, 45), Fog = c(60, 40, 110) },
		Lighting = { ClockTime = 23.5, Ambient = c(90, 88, 130), OutdoorAmbient = c(112, 110, 155), FogEnd = 1800, Brightness = 2.6, ColorShift_Top = c(20, 30, 40), AtmosphereDensity = 0.32, AtmosphereColor = c(80, 215, 205), AtmosphereDecay = c(40, 70, 140) },
		Breakthrough = { LuckAdd = 0.3, SpeedPct = 5 },
	},
	-- Day 17: sections 10-12 (docs/DAY17_SECTIONS_PETS_DESIGN.md 1.3-1.5, rows 1.11; economy values are sim seeds)
	{
		Id = 10, Name = "Event Horizon", ShortName = "EVENT HORIZON", StartS = 9800, EndS = 11150,
		RefSpeed = 410, RefFlightTime = 21.1, StormClouds = 18, RingGapMult = 1.35, StardustPerStud = 1700,
		Pickup = { Id = "GravitonCore", Name = "Graviton Core", Ref = "REF-208", Effect = "RunLuck", Amount = 0.5 },
		GateRef = "REF-208", ShatterRef = "REF-208", GroundRef = "REF-207",
		Colors = { Accent = c(150, 90, 255), GroundTop = c(24, 18, 40), GroundTrim = c(255, 184, 64), Sky = c(6, 4, 14), Fog = c(34, 20, 60) },
		Lighting = { ClockTime = 0, Ambient = c(80, 62, 115), OutdoorAmbient = c(98, 78, 140), FogEnd = 1900, Brightness = 2.5, ColorShift_Top = c(60, 36, 10), AtmosphereDensity = 0.28, AtmosphereColor = c(255, 150, 90), AtmosphereDecay = c(90, 30, 90) },
		Breakthrough = { SpeedPct = 5, PotionMinutes = 3 },
	},
	{
		Id = 11, Name = "Mount Olympus", ShortName = "MOUNT OLYMPUS", StartS = 11150, EndS = 12600,
		RefSpeed = 450, RefFlightTime = 22.4, StormClouds = 18, RingGapMult = 1.45, StardustPerStud = 4800,
		Pickup = { Id = "AmbrosiaCup", Name = "Ambrosia Cup", Ref = "REF-210", Effect = "Stardust", Amount = 1.2e7 * 2 / 3 },
		GateRef = "REF-211", ShatterRef = "REF-211", GroundRef = "REF-210",
		Colors = { Accent = c(190, 220, 90), GroundTop = c(244, 240, 230), GroundTrim = c(255, 206, 70), Sky = c(240, 206, 160), Fog = c(255, 236, 200) },
		Lighting = { ClockTime = 9.5, Ambient = c(170, 160, 140), OutdoorAmbient = c(215, 205, 180), FogEnd = 2000, Brightness = 2.9, ColorShift_Top = c(0, 0, 0), AtmosphereDensity = 0.27, AtmosphereColor = c(255, 232, 190), AtmosphereDecay = c(255, 200, 120) },
		Breakthrough = { LuckAdd = 0.3 },
	},
	{
		Id = 12, Name = "Astral Pantheon", ShortName = "ASTRAL PANTHEON", StartS = 12600, EndS = 14150,
		RefSpeed = 490, RefFlightTime = 23.7, StormClouds = 18, RingGapMult = 1.6, StardustPerStud = 13000,
		Pickup = { Id = "ZodiacSeal", Name = "Zodiac Seal", Ref = "REF-214", Effect = "RunLuck", Amount = 0.5 },
		GateRef = "REF-214", ShatterRef = "REF-214", GroundRef = "REF-213",
		Colors = { Accent = c(255, 170, 140), GroundTop = c(200, 236, 236), GroundTrim = c(255, 214, 150), Sky = c(8, 40, 60), Fog = c(18, 84, 104) },
		Lighting = { ClockTime = 21.5, Ambient = c(85, 115, 130), OutdoorAmbient = c(100, 136, 152), FogEnd = 2000, Brightness = 2.7, ColorShift_Top = c(50, 40, 10), AtmosphereDensity = 0.27, AtmosphereColor = c(80, 190, 200), AtmosphereDecay = c(20, 60, 110) },
		Breakthrough = { LuckAdd = 0.35, SpeedPct = 5 },
	},
	-- Day 18: sections 13-16 (docs/DAY17_SECTIONS_PETS_DESIGN.md 1.6-1.9, rows 1.11; lengths, clouds and rewards 2026-12-25)
	{
		Id = 13, Name = "Chrono Sanctum", ShortName = "CHRONO SANCTUM", StartS = 14150, EndS = 17300,
		RefSpeed = 520, RefFlightTime = 24.5, StormClouds = 27, RingGapMult = 1.7, StardustPerStud = 37000,
		Pickup = { Id = "SandOfTime", Name = "Sand of Time", Ref = "", Effect = "Stardust", Amount = 1.05e8 * 2 / 3 },
		GateRef = "", ShatterRef = "", GroundRef = "",
		Colors = { Accent = c(64, 224, 200), GroundTop = c(226, 186, 120), GroundTrim = c(190, 120, 60), Sky = c(120, 84, 110), Fog = c(214, 150, 110) },
		Lighting = { ClockTime = 18.4, Ambient = c(150, 120, 110), OutdoorAmbient = c(190, 150, 125), FogEnd = 2100, Brightness = 2.2, ColorShift_Top = c(0, 0, 0), AtmosphereDensity = 0.28, AtmosphereColor = c(255, 190, 130), AtmosphereDecay = c(150, 90, 90) },
		Breakthrough = { LuckAdd = 0.35 },
	},
	{
		Id = 14, Name = "World Tree", ShortName = "WORLD TREE", StartS = 17300, EndS = 21300,
		RefSpeed = 550, RefFlightTime = 27.5, StormClouds = 33, RingGapMult = 1.85, StardustPerStud = 100000,
		Pickup = { Id = "WorldSeed", Name = "World Seed", Ref = "", Effect = "RunLuck", Amount = 0.5 },
		GateRef = "", ShatterRef = "", GroundRef = "",
		Colors = { Accent = c(255, 214, 110), GroundTop = c(70, 150, 80), GroundTrim = c(120, 80, 50), Sky = c(10, 52, 40), Fog = c(24, 110, 80) },
		Lighting = { ClockTime = 22.5, Ambient = c(80, 115, 110), OutdoorAmbient = c(90, 132, 124), FogEnd = 2100, Brightness = 2.9, ColorShift_Top = c(60, 56, 0), AtmosphereDensity = 0.32, AtmosphereColor = c(150, 220, 130), AtmosphereDecay = c(30, 100, 80) },
		Breakthrough = { LuckAdd = 0.4, SpeedPct = 5 },
	},
	{
		Id = 15, Name = "Starsea Lagoon", ShortName = "STARSEA LAGOON", StartS = 21300, EndS = 26600,
		RefSpeed = 580, RefFlightTime = 35.1, StormClouds = 41, RingGapMult = 2.0, StardustPerStud = 280000,
		Pickup = { Id = "StarPearl", Name = "Star Pearl", Ref = "", Effect = "Stardust", Amount = 9.5e8 * 2 / 3 },
		GateRef = "", ShatterRef = "", GroundRef = "",
		Colors = { Accent = c(255, 120, 110), GroundTop = c(250, 236, 200), GroundTrim = c(255, 232, 150), Sky = c(40, 170, 200), Fog = c(90, 220, 215) },
		Lighting = { ClockTime = 11, Ambient = c(105, 145, 170), OutdoorAmbient = c(128, 176, 198), FogEnd = 2200, Brightness = 2.9, ColorShift_Top = c(30, 30, 10), AtmosphereDensity = 0.29, AtmosphereColor = c(130, 235, 235), AtmosphereDecay = c(30, 130, 190) },
		Breakthrough = { LuckAdd = 0.4 },
	},
	{
		Id = 16, Name = "First Light", ShortName = "FIRST LIGHT", StartS = 26600, EndS = 33300,
		RefSpeed = 610, RefFlightTime = 39.9, StormClouds = 48, RingGapMult = 2.1, StardustPerStud = 780000,
		Pickup = { Id = "FirstSpark", Name = "First Spark", Ref = "", Effect = "RunLuck", Amount = 0.5 },
		GateRef = "", ShatterRef = "", GroundRef = "",
		Colors = { Accent = c(255, 255, 250), GroundTop = c(250, 246, 236), GroundTrim = c(255, 214, 110), Sky = c(214, 206, 255), Fog = c(255, 244, 224) },
		Lighting = { ClockTime = 6.3, Ambient = c(140, 128, 165), OutdoorAmbient = c(172, 158, 196), FogEnd = 2300, Brightness = 3.0, ColorShift_Top = c(56, 40, 0), AtmosphereDensity = 0.27, AtmosphereColor = c(255, 226, 180), AtmosphereDecay = c(255, 170, 150) },
		Breakthrough = { LuckAdd = 0.5 },
	},
} :: any

-- 2026-12-31 (owner: "the flying areas has currently too many things going on"): in the flight the far things step back into the section's own haze, so that near,
-- middle and far are three tones. The films' sets keep Lighting (Cine/Sets.Section).
-- AtmosphereDensity: from 0.4 on the rings pale too. (The haze takes its colour from the painted sky; AtmosphereColor hardly shows.)
local HAZE = { 0.31, 0.335, 0.37, 0.34, 0.35, 0.35, 0.35, 0.34, 0.35, 0.335, 0.31, 0.345, 0.345, 0.36, 0.33, 0.33 }
for id, zone in ZonesConfig.List :: any do
	zone.Air = table.clone(zone.Lighting)
	zone.Air.AtmosphereDensity = HAZE[id]
	if id == 11 then -- white marble under a golden sky: the golden rings were lost before it
		zone.Air.Brightness = 2.3
	end
end

function ZonesConfig.Get(id: number): ZoneDef?
	return ZonesConfig.List[id]
end

-- Zone at corridor distance s (clamped into 1..#List).
function ZonesConfig.ZoneAt(s: number): number
	for _, z in ZonesConfig.List do
		if s < z.EndS then
			return z.Id
		end
	end
	return #ZonesConfig.List
end

return ZonesConfig
