--!strict
-- WingsConfig (FROZEN CONTRACT, Wave 0): 6 deterministic Buyable Wing tiers.
-- Speed = corridor studs/sec, StaminaSeconds = flight seconds at 100% power before the dive.
-- Speed x StaminaSeconds = how far they fly without training: past their own section. Nothing else adds to it since 2026-12-25
-- (rings and the timing did, clouds took some of it), so the seconds went up by about a third that evening.
-- Day 13: tiers 5 and 6 cost about 8% more (6M to 6.5M, 80M to 86M): the stronger, commoner pet modifiers brought them
-- 14-19% closer in the playtest sim.
-- 2026-12-25 (owner: "the time it takes for each section is linear until 10, then they get a boost via the new feature and then it
-- scales linearly again"): prices and seconds were fitted together with tools/pace.py. An average player (gifts included) stays
-- 2.5, 3, 3.5, 4.5, 4.5, 4.5, 5.5, 6 minutes in sections 2-9 and, with the pet airship, 4.5, 6, 6, 6.5, 8, 8.5, 10 in sections
-- 10-16; the last wings after 85 minutes, 93 for who trains much. (Fitted again on 2026-12-26: wings 6 and 7 had opened two sections
-- each, so in the filmed playthrough one flight went past section 8. From section 8 on every section has its own pair: wings 6 end
-- in section 8, 7 in 9 ... 14 in 16, also with all their training; about half of the training levels bring them there.)
-- Tier 1 flies further than its section, so its owner sees Rainbow Cloudlands; the next pair or training open the others;
-- the ladders are in ShopConfig, the training levels in WorkshopConfig, the landing pay in ZonesConfig.LANDING_PEN_SECONDS.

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

-- the fastest pair's own speed (studs/sec), and the most a flight can have with every bonus on it. 2026-12-27: 976 (was 762), or Top Speed
-- levels and Index rewards changed nothing on the last three pairs
WingsConfig.MAX_SPEED = 610 -- tier 16
WingsConfig.TOP_SPEED = WingsConfig.MAX_SPEED * 1.6

local function c(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

WingsConfig.List = {
	{ Tier = 1, Id = "FeatherStarter", Name = "Paper Wings", Speed = 60, StaminaSeconds = 11.3, Cost = 0, WingPowerMult = 1.0, Refs = { Front = "REF-034", Back = "REF-035", Trail = "REF-036" }, Colors = { Primary = c(255, 250, 235), Secondary = c(255, 205, 80), Trail = c(255, 235, 170) } },
	{ Tier = 2, Id = "PrismFeathers", Name = "Rainbow Wings", Speed = 100, StaminaSeconds = 12, Cost = 1.4e4, WingPowerMult = 1.5, Refs = { Front = "REF-037", Back = "REF-038", Trail = "REF-039" }, Colors = { Primary = c(255, 200, 240), Secondary = c(150, 220, 255), Trail = c(255, 170, 230) } },
	{ Tier = 3, Id = "ThunderWings", Name = "Thunderbolt Wings", Speed = 140, StaminaSeconds = 14.6, Cost = 1.2e6, WingPowerMult = 2.2, Refs = { Front = "REF-040", Back = "REF-041", Trail = "REF-042" }, Colors = { Primary = c(60, 170, 255), Secondary = c(200, 240, 255), Trail = c(60, 230, 255) } },
	{ Tier = 4, Id = "AeroJets", Name = "Aero Jet Wings", Speed = 180, StaminaSeconds = 15.1, Cost = 3.6e7, WingPowerMult = 3.2, Refs = { Front = "REF-043", Back = "REF-044", Trail = "REF-045" }, Colors = { Primary = c(245, 248, 255), Secondary = c(60, 210, 255), Trail = c(90, 230, 255) } },
	{ Tier = 5, Id = "LunarShards", Name = "Lunar Crystal Wings", Speed = 220, StaminaSeconds = 15.6, Cost = 9.7e8, WingPowerMult = 4.5, Refs = { Front = "REF-046", Back = "REF-047", Trail = "REF-048" }, Colors = { Primary = c(190, 215, 255), Secondary = c(120, 160, 255), Trail = c(210, 225, 255) } },
	{ Tier = 6, Id = "GalaxyWings", Name = "Galaxy Starlight Wings", Speed = 250, StaminaSeconds = 17.9, Cost = 1.3e10, WingPowerMult = 6.5, Refs = { Front = "REF-049", Back = "REF-050", Trail = "REF-051" }, Colors = { Primary = c(150, 60, 220), Secondary = c(255, 200, 70), Trail = c(220, 120, 255) } },
	-- Day 16: one tier per new section.
	{ Tier = 7, Id = "MagmaWings", Name = "Magma Core Wings", Speed = 290, StaminaSeconds = 17.1, Cost = 5.5e10, WingPowerMult = 9, Refs = { Front = "REF-199", Back = "REF-199", Trail = "REF-198" }, Colors = { Primary = c(55, 35, 40), Secondary = c(255, 110, 30), Trail = c(255, 170, 60) } },
	{ Tier = 8, Id = "SaturnWings", Name = "Frost Phoenix Wings", Speed = 330, StaminaSeconds = 16.4, Cost = 2.3e11, WingPowerMult = 12.5, Refs = { Front = "REF-202", Back = "REF-202", Trail = "REF-201" }, Colors = { Primary = c(70, 214, 240), Secondary = c(190, 120, 255), Trail = c(160, 244, 255) } },
	{ Tier = 9, Id = "CyberWings", Name = "Cyber Mecha Wings", Speed = 370, StaminaSeconds = 16.3, Cost = 4e11, WingPowerMult = 17, Refs = { Front = "REF-205", Back = "REF-205", Trail = "REF-204" }, Colors = { Primary = c(96, 78, 190), Secondary = c(90, 255, 150), Trail = c(120, 255, 160) } },
	-- Day 17: tiers 10-12 (docs/DAY17_SECTIONS_PETS_DESIGN.md 1.10; costs are sim seeds)
	{ Tier = 10, Id = "HorizonWings", Name = "Void Raven Wings", Speed = 410, StaminaSeconds = 16.2, Cost = 4.5e12, WingPowerMult = 23, Refs = { Front = "REF-208", Back = "REF-208", Trail = "REF-207" }, Colors = { Primary = c(70, 34, 140), Secondary = c(240, 96, 255), Trail = c(190, 96, 255) } },
	{ Tier = 11, Id = "OlympianWings", Name = "Olympian Wings", Speed = 450, StaminaSeconds = 17.9, Cost = 1.8e13, WingPowerMult = 31, Refs = { Front = "REF-211", Back = "REF-211", Trail = "REF-210" }, Colors = { Primary = c(248, 244, 236), Secondary = c(255, 206, 70), Trail = c(255, 236, 150) } },
	{ Tier = 12, Id = "AstralWings", Name = "Astral Glass Wings", Speed = 490, StaminaSeconds = 19.7, Cost = 8.3e13, WingPowerMult = 42, Refs = { Front = "REF-214", Back = "REF-214", Trail = "REF-213" }, Colors = { Primary = c(190, 236, 236), Secondary = c(255, 170, 140), Trail = c(255, 236, 220) } },
	-- 2026-12-25: tiers 13-16 for the last four sections
	{ Tier = 13, Id = "ChronoWings", Name = "Sandglass Wings", Speed = 520, StaminaSeconds = 23.4, Cost = 3.9e14, WingPowerMult = 57, Refs = { Front = "", Back = "", Trail = "" }, Colors = { Primary = c(240, 150, 40), Secondary = c(64, 224, 200), Trail = c(255, 214, 140) } },
	{ Tier = 14, Id = "CanopyWings", Name = "World Tree Wings", Speed = 550, StaminaSeconds = 30.8, Cost = 4.4e15, WingPowerMult = 78, Refs = { Front = "", Back = "", Trail = "" }, Colors = { Primary = c(40, 172, 84), Secondary = c(255, 226, 104), Trail = c(196, 232, 76) } },
	{ Tier = 15, Id = "TideWings", Name = "Starsea Wings", Speed = 580, StaminaSeconds = 46.2, Cost = 5.5e15, WingPowerMult = 106, Refs = { Front = "", Back = "", Trail = "" }, Colors = { Primary = c(20, 180, 210), Secondary = c(255, 232, 150), Trail = c(190, 255, 245) } },
	{ Tier = 16, Id = "FirstLightWings", Name = "First Light Wings", Speed = 610, StaminaSeconds = 50.6, Cost = 2.2e16, WingPowerMult = 144, Refs = { Front = "", Back = "", Trail = "" }, Colors = { Primary = c(240, 60, 116), Secondary = c(255, 180, 72), Trail = c(255, 214, 160) } },
} :: { WingDef }

function WingsConfig.Get(tier: number): WingDef?
	return WingsConfig.List[tier]
end

return WingsConfig
