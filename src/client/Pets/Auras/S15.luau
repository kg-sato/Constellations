--!strict
-- What goes on round the creatures of section 15, Starsea Lagoon, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local VIOLET, WHITE, LILAC, SEA = rgb(130, 80, 255), rgb(250, 252, 255), rgb(206, 186, 255), rgb(60, 214, 255)
local GOLD, CORAL, ROSE, DEEP, LIME = rgb(255, 222, 100), rgb(255, 120, 110), rgb(255, 170, 180), rgb(40, 110, 200), rgb(170, 240, 80)

return {
	BubblePuffer = { -- violet bubbles from its mouth, its spikes flicker, a charge swells in its armour
		{ "rise", "Mouth", { Shape = "bubble", Color = { WHITE, VIOLET }, Size = 0.03, Grow = 1.3 } },
		{ "hang", { "Spike1", "Spike3", "Spike5", "Top" }, { Color = { WHITE, LILAC }, Size = 0.035 } },
		{ "pulse", { "JawGlow", "HeadGlow", "SpikesGlow" }, { Color = WHITE, Time = 2.4 } },
	},
	TidepoolPlatypus = { -- stars swim in the pool on its back, water runs off its tail, venom gleams at the spurs
		{ "rise", "Pool", { Shape = "star", Color = { WHITE, GOLD }, Size = 0.032, Grow = 0.4 } },
		{ "drip", "TailTip", { Color = { WHITE, SEA }, Size = 0.034, Cone = 40 } },
		{ "hang", "Spur", { Color = { WHITE, LIME }, Size = 0.035, Share = 0.6 } },
	},
	DeepjawCroc = { -- light runs down its ridge into the tail, water off its belly, cold mist through its teeth
		{ "pulse", { "JawGlow", "HeadGlow", "BodyGlow", "TailGlow", "Tail2Glow" }, { Color = WHITE, Time = 2 } },
		{ "drip", "Belly", { Color = { WHITE, SEA }, Size = 0.05, Cone = 60 } },
		{ "puff", "Mouth", { Color = { WHITE, SEA }, Every = 3.2, N = 7, Size = 0.053 } },
	},
	LanceSwordfish = { -- a line of light after its lance, water off its fins, stars at the guard
		{ "trail", "Tip", { Color = { WHITE, GOLD }, Wide = 0.04, Life = 0.6 } },
		{ "drip", "Wing", { Color = { WHITE, DEEP }, Size = 0.03 } },
		{ "hang", "Guard", { Color = { WHITE, GOLD }, Size = 0.04, Share = 0.7 } },
	},
	CoralFlamingo = { -- pearls of light rise from its coral crown, rose feathers fall, gold goes along neck and wings
		{ "rise", { "Coral1", "Coral3", "Coral5" }, { Shape = "bubble", Color = { GOLD, ROSE }, Size = 0.022, Grow = 1.1 } },
		{ "sink", "Wing", { Shape = "feather", Color = { CORAL, ROSE }, Size = 0.034 } },
		{ "pulse", { "NeckGlow", "HeadGlow", "CrownGlow", "WingLGlow", "WingRGlow" }, { Color = WHITE, Time = 3 } },
	},
	HarlequinShrimp = { -- bubbles boil off its hammer fists, shards of its colours fall from the tail fan, the punch loads up in its arms
		{ "rise", "Fist", { Shape = "bubble", Color = { WHITE, SEA }, Size = 0.026, Grow = 1.3, Share = 1.3 } },
		{ "sink", "Tail", { Shape = "block", Color = { LIME, CORAL, SEA }, Size = 0.028 } },
		{ "pulse", { "TailGlow", "BodyGlow", "EarLGlow", "EarRGlow", "ArmLGlow", "ArmRGlow" }, { Color = SEA, Time = 2 } },
	},
	WishingStarfish = { -- the wish in its hand burns, lines of light after its points, a glow that runs out into all five arms
		{ "burn", "Wish", { Shape = "star", Color = { WHITE, SEA }, Size = 0.036, Fall = -0.1, Cone = 90 } },
		{ "trail", { "PointArmL", "PointArmR", "PointTop" }, { Color = { WHITE, SEA }, Wide = 0.04, Life = 0.6 } },
		{ "pulse", { "BodyGlow", "HeadGlow", "ArmLGlow", "ArmRGlow", "LegLGlow", "LegRGlow", "ForeLGlow", "ForeRGlow", "ShinLGlow", "ShinRGlow" }, { Color = WHITE, Time = 2.2 } },
	},
	SunrayLionfish = { -- embers rise off the sun behind its head, the tips of its plumes twinkle, light runs from the disc out into every plume
		{ "rise", "@Sun", { Color = { GOLD, CORAL }, Size = 0.032 } },
		{ "hang", { "Ray1", "Ray2", "Ray3", "Ray4", "Ray5", "Fin" }, { Shape = "star", Color = { WHITE, GOLD }, Size = 0.036, Share = 0.8 } },
		{ "pulse", { "SunGlow", "BodyGlow", "CrownGlow", "FinLGlow", "FinRGlow", "TailGlow" }, { Color = WHITE, Time = 2.6 } },
	},
	SirenManatee = { -- a curtain of light hangs between her shoulders and the conch, drowned stars rise out of it, and its light climbs up her throat
		{ "veil", { "WingL", "Crown", "WingR" }, { Color = { SEA, ROSE }, Wide = 0.14, Sag = 0.1 } },
		{ "rise", "Crown", { Shape = "star", Color = { WHITE, GOLD, ROSE }, Size = 0.03, Grow = 0.3, Share = 1.2 } },
		{ "pulse", { "TailGlow", "BodyGlow", "BodyMidGlow", "BodyHighGlow", "BodyTopGlow", "CollarGlow", "CrownGlow" }, { Color = WHITE, Time = 3 } },
	},
}
