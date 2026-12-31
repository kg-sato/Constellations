--!strict
-- What goes on round the creatures of section 16, First Light, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local GOLD, WHITE, VIOLET, EMERALD = rgb(255, 214, 96), rgb(255, 254, 246), rgb(206, 112, 255), rgb(70, 230, 150)
local DAWN, ROSE, CLOUD, FIRE = rgb(255, 170, 90), rgb(255, 150, 214), rgb(246, 240, 255), rgb(255, 196, 70)
local MINT = rgb(150, 255, 214)
local SKY, GRASS, EARTH, BLUSH, GLASS = rgb(150, 190, 255), rgb(150, 255, 130), rgb(150, 104, 80), rgb(255, 196, 214), rgb(190, 160, 250)

return {
	DaybreakSunfish = { -- morning runs from its face to its hem again and again, stars stand in the night behind, its blades draw light
		{ "pulse", { "HeadGlow", "BodyGlow", "FinTGlow", "FinBGlow", "TailGlow" }, { Color = WHITE, Time = 3.2 } },
		{ "hang", "Night", { Color = { WHITE, SKY }, Size = 0.05, Speed = 2 } },
		{ "trail", { "BladeT", "BladeB" }, { Color = { GOLD, DAWN, SKY }, Wide = 0.05, Life = 0.6 } },
	},
	EarthdiverBeaver = { -- petals fall from its tree, green light goes through the cracks of its tail, earth under its feet
		{ "sink", "Tree", { Shape = "blossom", Color = { WHITE, BLUSH, ROSE }, Size = 0.034, Share = 1.2 } },
		{ "pulse", { "Tail2Glow", "BodyGlow", "HeadGlow" }, { Color = GRASS, Time = 3.4 } },
		{ "walk", { "PawL", "PawR", "HeelL", "HeelR" }, { Color = EARTH, Size = 0.075 } },
	},
	SunbaskIguana = { -- its nine spines charge one after another, heat rises from them, glints on the black glass of its club
		{ "pulse", { "Spine1", "Spine2", "Spine3", "Spine4", "Spine5", "Spine6", "Spine7", "Spine8", "Spine9", "StoneGlow" }, { Color = WHITE, Time = 2.6 } },
		{ "rise", { "Spine3", "Spine5", "Spine7" }, { Color = { WHITE, FIRE, DAWN }, Size = 0.03 } },
		{ "hang", "TailTip", { Color = { WHITE, GLASS }, Size = 0.045, Share = 0.6 } },
	},
	LoomSpider = { -- its web shines from leg to leg, stars sit on the knots, gold dust from the spindle
		{ "veil", { "ThreadL", "Knot4", "Knot2", "ThreadR" }, { Color = { GOLD, WHITE, GOLD }, Wide = 0.03, Sag = 0.04 } },
		{ "hang", { "Knot1", "Knot3", "Knot5" }, { Color = { WHITE, GOLD }, Size = 0.036 } },
		{ "sink", "Spindle", { Shape = "grains", Color = { WHITE, GOLD }, Size = 0.028, Share = 0.7 } },
	},
	NectarHummingbird = { -- emerald light behind its blades, nectar drips from the rapier, petals from its flowers
		{ "trail", "Wing", { Color = { WHITE, EMERALD }, Wide = 0.05, Life = 0.35 } },
		{ "drip", "RapierTip", { Shape = "glow", Color = { WHITE, GOLD }, Size = 0.018, Fall = 0.5, Share = 0.7 } },
		{ "sink", "Flower", { Shape = "blossom", Color = { WHITE, VIOLET }, Size = 0.032 } },
	},
	StarhopKangaroo = { -- its comet gloves draw lines, stars drop from its belt, moon-gold dust when it hops
		{ "trail", "Fist", { Color = { WHITE, GOLD, MINT }, Wide = 0.06, Life = 0.5 } },
		{ "drip", "Belt", { Shape = "star", Color = { WHITE, GOLD }, Size = 0.026, Fall = 0.4, Life = 1.2, Cone = 60 } },
		{ "walk", { "FootL", "FootR" }, { Shape = "twinkle", Color = { WHITE, GOLD }, Size = 0.04, Grow = 0.5 } },
	},
	DawnFalcon = { -- its sun burns, gold dust in the light of its open breast, morning runs out over both wings
		{ "burn", "Sun", { Color = { WHITE, GOLD, DAWN }, Size = 0.045, Cone = 50 } },
		{ "hang", "Heart", { Color = { WHITE, GOLD }, Size = 0.036, Speed = 3 } },
		{ "pulse", { "SunGlow", "HeadGlow", "BodyGlow", "LegLGlow", "LegRGlow", "WingLGlow", "WingRGlow" }, { Color = WHITE, Time = 3 } },
	},
	RadiantLlama = { -- clouds of rose under every hoof, a curtain of dawn between its ears, and light climbs up its neck into the gate
		{ "smoke", "Hoof", { Shape = "dust", Color = { CLOUD, ROSE }, Size = 0.045, Fall = 0 } },
		{ "veil", { "AntlerL", "AntlerR" }, { Color = { ROSE, GOLD, ROSE }, Wide = 0.12, Sag = -0.05 } },
		{ "pulse", { "BodyGlow", "NeckGlow", "NeckMidGlow", "NeckHighGlow", "ManeGlow", "ManeHighGlow", "EarLGlow", "EarRGlow", "HeadGlow" }, { Color = WHITE, Time = 3.4 } },
	},
	SunScarab = { -- the first sun burns above it, light climbs from its legs into the wings, gold grains rain from them
		{ "burn", "Sun", { Color = { WHITE, FIRE, DAWN }, Size = 0.05, Cone = 70, Share = 1.4 } },
		{ "pulse", { "ShinHLGlow", "ShinHRGlow", "ShinMLGlow", "ShinMRGlow", "ShinFLGlow", "ShinFRGlow", "BodyGlow", "HeadGlow", "HeadMawGlow", "ArmLGlow", "ArmRGlow", "CaseLGlow", "CaseRGlow", "WingLGlow", "WingRGlow", "SunGlow" }, { Color = WHITE, Time = 2.6 } },
		{ "sink", "Wing", { Shape = "grains", Color = { WHITE, GOLD }, Size = 0.026, Share = 1.2 } },
	},
}
