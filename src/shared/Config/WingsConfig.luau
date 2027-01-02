--!strict
-- WingsConfig (FROZEN CONTRACT, Wave 0): 6 deterministic Buyable Wing tiers.
-- Speed = corridor studs/sec. A new pair flies half a section farther, a training level does too (LuckMath.Place, 2027-01-01): a section
-- needs about its wings and its training; nobody is stopped, but to skip one costs far more time than to fly it.
-- Prices are fitted with tools/pace_fit.py to the minutes a section should take (TARGET in tools/pace.py); the pen's and the tree's levels are
-- in ShopConfig, the training's in WorkshopConfig, the landing pay in ZonesConfig.LANDING_PEN_SECONDS.
-- 2026-12-25 (owner: "the time it takes for each section is linear until 10, then they get a boost via the new feature and then it
-- scales linearly again").

export type WingDef = {
	Tier: number,
	Id: string,
	Name: string,
	Speed: number,
	Cost: number, -- Stardust (tier 1 is free)
	WingPowerMult: number, -- multiplies Wing Power earned from flights + training
	Refs: { Front: string, Back: string, Trail: string },
	Colors: { Primary: Color3, Secondary: Color3, Trail: Color3 },
}

local WingsConfig = {}

-- the fastest pair's own speed (studs/sec), and the most a flight can have with every bonus on it. 2026-12-27: 976 (was 762), or Top Speed
-- levels and Index rewards changed nothing on the last three pairs
WingsConfig.MAX_SPEED = 610 -- tier 16
WingsConfig.TOP_SPEED = WingsConfig.MAX_SPEED * 1.6

local function c(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

WingsConfig.List = {
	{ Tier = 1, Id = "FeatherStarter", Name = "Paper Wings", Speed = 60, Cost = 0, WingPowerMult = 1.0, Refs = { Front = "REF-034", Back = "REF-035", Trail = "REF-036" }, Colors = { Primary = c(255, 250, 235), Secondary = c(255, 205, 80), Trail = c(255, 235, 170) } },
	{ Tier = 2, Id = "PrismFeathers", Name = "Rainbow Wings", Speed = 100, Cost = 1.3e3, WingPowerMult = 1.5, Refs = { Front = "REF-037", Back = "REF-038", Trail = "REF-039" }, Colors = { Primary = c(255, 200, 240), Secondary = c(150, 220, 255), Trail = c(255, 170, 230) } },
	{ Tier = 3, Id = "ThunderWings", Name = "Thunderbolt Wings", Speed = 140, Cost = 5.7e4, WingPowerMult = 2.2, Refs = { Front = "REF-040", Back = "REF-041", Trail = "REF-042" }, Colors = { Primary = c(60, 170, 255), Secondary = c(200, 240, 255), Trail = c(60, 230, 255) } },
	{ Tier = 4, Id = "AeroJets", Name = "Aero Jet Wings", Speed = 180, Cost = 3.6e5, WingPowerMult = 3.2, Refs = { Front = "REF-043", Back = "REF-044", Trail = "REF-045" }, Colors = { Primary = c(245, 248, 255), Secondary = c(60, 210, 255), Trail = c(90, 230, 255) } },
	{ Tier = 5, Id = "LunarShards", Name = "Lunar Crystal Wings", Speed = 220, Cost = 2.6e6, WingPowerMult = 4.5, Refs = { Front = "REF-046", Back = "REF-047", Trail = "REF-048" }, Colors = { Primary = c(190, 215, 255), Secondary = c(120, 160, 255), Trail = c(210, 225, 255) } },
	{ Tier = 6, Id = "GalaxyWings", Name = "Galaxy Starlight Wings", Speed = 250, Cost = 2.7e7, WingPowerMult = 6.5, Refs = { Front = "REF-049", Back = "REF-050", Trail = "REF-051" }, Colors = { Primary = c(150, 60, 220), Secondary = c(255, 200, 70), Trail = c(220, 120, 255) } },
	-- Day 16: one tier per new section.
	{ Tier = 7, Id = "MagmaWings", Name = "Magma Core Wings", Speed = 290, Cost = 3.2e8, WingPowerMult = 9, Refs = { Front = "REF-199", Back = "REF-199", Trail = "REF-198" }, Colors = { Primary = c(55, 35, 40), Secondary = c(255, 110, 30), Trail = c(255, 170, 60) } },
	{ Tier = 8, Id = "SaturnWings", Name = "Frost Phoenix Wings", Speed = 330, Cost = 1.5e9, WingPowerMult = 12.5, Refs = { Front = "REF-202", Back = "REF-202", Trail = "REF-201" }, Colors = { Primary = c(70, 214, 240), Secondary = c(190, 120, 255), Trail = c(160, 244, 255) } },
	{ Tier = 9, Id = "CyberWings", Name = "Cyber Mecha Wings", Speed = 370, Cost = 8.5e9, WingPowerMult = 17, Refs = { Front = "REF-205", Back = "REF-205", Trail = "REF-204" }, Colors = { Primary = c(96, 78, 190), Secondary = c(90, 255, 150), Trail = c(120, 255, 160) } },
	-- Day 17: tiers 10-12 (docs/DAY17_SECTIONS_PETS_DESIGN.md 1.10; costs are sim seeds)
	{ Tier = 10, Id = "HorizonWings", Name = "Void Raven Wings", Speed = 410, Cost = 2.9e10, WingPowerMult = 23, Refs = { Front = "REF-208", Back = "REF-208", Trail = "REF-207" }, Colors = { Primary = c(70, 34, 140), Secondary = c(240, 96, 255), Trail = c(190, 96, 255) } },
	{ Tier = 11, Id = "OlympianWings", Name = "Olympian Wings", Speed = 450, Cost = 1.4e11, WingPowerMult = 31, Refs = { Front = "REF-211", Back = "REF-211", Trail = "REF-210" }, Colors = { Primary = c(248, 244, 236), Secondary = c(255, 206, 70), Trail = c(255, 236, 150) } },
	{ Tier = 12, Id = "AstralWings", Name = "Astral Glass Wings", Speed = 490, Cost = 4.3e11, WingPowerMult = 42, Refs = { Front = "REF-214", Back = "REF-214", Trail = "REF-213" }, Colors = { Primary = c(190, 236, 236), Secondary = c(255, 170, 140), Trail = c(255, 236, 220) } },
	-- 2026-12-25: tiers 13-16 for the last four sections
	{ Tier = 13, Id = "ChronoWings", Name = "Sandglass Wings", Speed = 520, Cost = 1.9e12, WingPowerMult = 57, Refs = { Front = "", Back = "", Trail = "" }, Colors = { Primary = c(240, 150, 40), Secondary = c(64, 224, 200), Trail = c(255, 214, 140) } },
	{ Tier = 14, Id = "CanopyWings", Name = "World Tree Wings", Speed = 550, Cost = 6.2e12, WingPowerMult = 78, Refs = { Front = "", Back = "", Trail = "" }, Colors = { Primary = c(40, 172, 84), Secondary = c(255, 226, 104), Trail = c(196, 232, 76) } },
	{ Tier = 15, Id = "TideWings", Name = "Starsea Wings", Speed = 580, Cost = 1.8e13, WingPowerMult = 106, Refs = { Front = "", Back = "", Trail = "" }, Colors = { Primary = c(20, 180, 210), Secondary = c(255, 232, 150), Trail = c(190, 255, 245) } },
	{ Tier = 16, Id = "FirstLightWings", Name = "First Light Wings", Speed = 610, Cost = 5.4e13, WingPowerMult = 144, Refs = { Front = "", Back = "", Trail = "" }, Colors = { Primary = c(240, 60, 116), Secondary = c(255, 180, 72), Trail = c(255, 214, 160) } },
} :: { WingDef }

function WingsConfig.Get(tier: number): WingDef?
	return WingsConfig.List[tier]
end

return WingsConfig
