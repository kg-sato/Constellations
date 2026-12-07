--!strict
-- WingsConfig (FROZEN CONTRACT, Wave 0): 6 deterministic Buyable Wing tiers.
-- Speed = corridor studs/sec, StaminaSeconds = flight seconds at 100% power before the dive.
-- Speed x StaminaSeconds ~= the end of the matching section (60x5=300, 100x6.5=650, 140x7.5=1050, 180x8.6=1548, 220x9.5=2090, 250x10=2500);
-- PERFECT timing (x1.15), Star Rings and Wing Power push past it, so T6 + Perfect reaches 2,700.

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

WingsConfig.MAX_SPEED = 250 -- hard cap from GDD (studs/sec), before Overdrive/pet speed bonuses are clamped

local function c(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

WingsConfig.List = {
	{ Tier = 1, Id = "FeatherStarter", Name = "Starter Feathers", Speed = 60, StaminaSeconds = 5.0, Cost = 0, WingPowerMult = 1.0, Refs = { Front = "REF-034", Back = "REF-035", Trail = "REF-036" }, Colors = { Primary = c(255, 250, 235), Secondary = c(255, 205, 80), Trail = c(255, 235, 170) } },
	{ Tier = 2, Id = "PrismFeathers", Name = "Prism Feathers", Speed = 100, StaminaSeconds = 6.5, Cost = 250, WingPowerMult = 1.5, Refs = { Front = "REF-037", Back = "REF-038", Trail = "REF-039" }, Colors = { Primary = c(255, 200, 240), Secondary = c(150, 220, 255), Trail = c(255, 170, 230) } },
	{ Tier = 3, Id = "ThunderWings", Name = "Thunderbolt Wings", Speed = 140, StaminaSeconds = 7.5, Cost = 3000, WingPowerMult = 2.2, Refs = { Front = "REF-040", Back = "REF-041", Trail = "REF-042" }, Colors = { Primary = c(60, 170, 255), Secondary = c(200, 240, 255), Trail = c(60, 230, 255) } },
	{ Tier = 4, Id = "AeroJets", Name = "Aero Jet Wings", Speed = 180, StaminaSeconds = 8.6, Cost = 25000, WingPowerMult = 3.2, Refs = { Front = "REF-043", Back = "REF-044", Trail = "REF-045" }, Colors = { Primary = c(245, 248, 255), Secondary = c(60, 210, 255), Trail = c(90, 230, 255) } },
	{ Tier = 5, Id = "LunarShards", Name = "Lunar Crystal Wings", Speed = 220, StaminaSeconds = 9.5, Cost = 150000, WingPowerMult = 4.5, Refs = { Front = "REF-046", Back = "REF-047", Trail = "REF-048" }, Colors = { Primary = c(190, 215, 255), Secondary = c(120, 160, 255), Trail = c(210, 225, 255) } },
	{ Tier = 6, Id = "GalaxyWings", Name = "Galaxy Starlight Wings", Speed = 250, StaminaSeconds = 10.0, Cost = 800000, WingPowerMult = 6.5, Refs = { Front = "REF-049", Back = "REF-050", Trail = "REF-051" }, Colors = { Primary = c(150, 60, 220), Secondary = c(255, 200, 70), Trail = c(220, 120, 255) } },
} :: { WingDef }

function WingsConfig.Get(tier: number): WingDef?
	return WingsConfig.List[tier]
end

return WingsConfig
