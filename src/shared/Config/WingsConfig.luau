--!strict
-- WingsConfig (FROZEN CONTRACT, Wave 0): 6 deterministic Buyable Wing tiers.
-- Speed = corridor studs/sec, StaminaSeconds = flight seconds at 100% power before the dive.
-- Speed x StaminaSeconds ~= the end of the matching section. Day 3: StaminaSeconds x 1.5 with the 1.5x corridor
-- (60x7.5=450, 100x9.75=975, 140x11.25=1575, 180x12.9=2322, 220x14.25=3135, 250x15=3750); Speed and Cost unchanged.
-- PERFECT timing (x1.15), Star Rings and Wing Power push past it, so T6 + Perfect reaches 4,050.
-- Day 13: tiers 5 and 6 cost about 8% more (6M to 6.5M, 80M to 86M): the stronger, commoner pet modifiers brought them
-- 14-19% closer in the playtest sim.

export type WingDef = {
	Tier: number,
	Id: string,
	Name: string,
	Speed: number,
	StaminaSeconds: number,
	Cost: number, -- Stardust (tier 1 is free)
	WingPowerMult: number, -- multiplies Wing Power earned from flights + training
	Refs: { Front: string, Back: string, Trail: string },
	Colors: { Primary: Color3, Secondary: Color3, Trail: Color3 },
}

local WingsConfig = {}

-- hard cap (studs/sec), before Overdrive/pet speed bonuses are clamped; Day 16: 370 with the section 7-9 wings (was 250)
WingsConfig.MAX_SPEED = 490 -- Day 17: tier 12

local function c(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

WingsConfig.List = {
	{ Tier = 1, Id = "FeatherStarter", Name = "Starter Feathers", Speed = 60, StaminaSeconds = 7.5, Cost = 0, WingPowerMult = 1.0, Refs = { Front = "REF-034", Back = "REF-035", Trail = "REF-036" }, Colors = { Primary = c(255, 250, 235), Secondary = c(255, 205, 80), Trail = c(255, 235, 170) } },
	{ Tier = 2, Id = "PrismFeathers", Name = "Prism Feathers", Speed = 100, StaminaSeconds = 9.75, Cost = 800, WingPowerMult = 1.5, Refs = { Front = "REF-037", Back = "REF-038", Trail = "REF-039" }, Colors = { Primary = c(255, 200, 240), Secondary = c(150, 220, 255), Trail = c(255, 170, 230) } },
	{ Tier = 3, Id = "ThunderWings", Name = "Thunderbolt Wings", Speed = 140, StaminaSeconds = 11.25, Cost = 20000, WingPowerMult = 2.2, Refs = { Front = "REF-040", Back = "REF-041", Trail = "REF-042" }, Colors = { Primary = c(60, 170, 255), Secondary = c(200, 240, 255), Trail = c(60, 230, 255) } },
	{ Tier = 4, Id = "AeroJets", Name = "Aero Jet Wings", Speed = 180, StaminaSeconds = 12.9, Cost = 350000, WingPowerMult = 3.2, Refs = { Front = "REF-043", Back = "REF-044", Trail = "REF-045" }, Colors = { Primary = c(245, 248, 255), Secondary = c(60, 210, 255), Trail = c(90, 230, 255) } },
	{ Tier = 5, Id = "LunarShards", Name = "Lunar Crystal Wings", Speed = 220, StaminaSeconds = 14.25, Cost = 6.5e6, WingPowerMult = 4.5, Refs = { Front = "REF-046", Back = "REF-047", Trail = "REF-048" }, Colors = { Primary = c(190, 215, 255), Secondary = c(120, 160, 255), Trail = c(210, 225, 255) } },
	{ Tier = 6, Id = "GalaxyWings", Name = "Galaxy Starlight Wings", Speed = 250, StaminaSeconds = 15.0, Cost = 86e6, WingPowerMult = 6.5, Refs = { Front = "REF-049", Back = "REF-050", Trail = "REF-051" }, Colors = { Primary = c(150, 60, 220), Secondary = c(255, 200, 70), Trail = c(220, 120, 255) } },
	-- Day 16: one tier per new section (290x17.2=4988, 330x18.5=6105, 370x19.8=7326 against ends 5100 / 6250 / 7500).
	-- Costs from tools/playtest_sim.py (average players): wings 7 / 8 / 9 at about 36 / 48 / 60 minutes; at 14e9 / 180e9
	-- the last pair was a 45-minute wall once the shop ladders had run out.
	{ Tier = 7, Id = "MagmaWings", Name = "Magma Core Wings", Speed = 290, StaminaSeconds = 17.2, Cost = 1.1e9, WingPowerMult = 9, Refs = { Front = "REF-199", Back = "REF-199", Trail = "REF-198" }, Colors = { Primary = c(55, 35, 40), Secondary = c(255, 110, 30), Trail = c(255, 170, 60) } },
	{ Tier = 8, Id = "SaturnWings", Name = "Saturn Ring Wings", Speed = 330, StaminaSeconds = 18.5, Cost = 9e9, WingPowerMult = 12.5, Refs = { Front = "REF-202", Back = "REF-202", Trail = "REF-201" }, Colors = { Primary = c(150, 225, 255), Secondary = c(255, 210, 90), Trail = c(170, 240, 255) } },
	{ Tier = 9, Id = "CyberWings", Name = "Cyber Mothership Wings", Speed = 370, StaminaSeconds = 19.8, Cost = 32e9, WingPowerMult = 17, Refs = { Front = "REF-205", Back = "REF-205", Trail = "REF-204" }, Colors = { Primary = c(40, 40, 60), Secondary = c(90, 255, 150), Trail = c(160, 90, 255) } },
	-- Day 17: tiers 10-12 (docs/DAY17_SECTIONS_PETS_DESIGN.md 1.10; costs are sim seeds)
	{ Tier = 10, Id = "HorizonWings", Name = "Event Horizon Wings", Speed = 410, StaminaSeconds = 21.1, Cost = 1.15e11, WingPowerMult = 23, Refs = { Front = "REF-208", Back = "REF-208", Trail = "REF-207" }, Colors = { Primary = c(16, 12, 28), Secondary = c(255, 184, 64), Trail = c(150, 90, 255) } },
	{ Tier = 11, Id = "OlympianWings", Name = "Olympian Wings", Speed = 450, StaminaSeconds = 22.4, Cost = 4.1e11, WingPowerMult = 31, Refs = { Front = "REF-211", Back = "REF-211", Trail = "REF-210" }, Colors = { Primary = c(248, 244, 236), Secondary = c(255, 206, 70), Trail = c(255, 236, 150) } },
	{ Tier = 12, Id = "AstralWings", Name = "Astral Glass Wings", Speed = 490, StaminaSeconds = 23.7, Cost = 1.5e12, WingPowerMult = 42, Refs = { Front = "REF-214", Back = "REF-214", Trail = "REF-213" }, Colors = { Primary = c(190, 236, 236), Secondary = c(255, 170, 140), Trail = c(255, 236, 220) } },
} :: { WingDef }

function WingsConfig.Get(tier: number): WingDef?
	return WingsConfig.List[tier]
end

return WingsConfig
