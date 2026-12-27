--!strict
-- What goes on round the creatures of section 7, Mars Magma Core, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local HOT, LAVA, EMBER, CRUST = rgb(255, 224, 96), rgb(255, 124, 30), rgb(255, 84, 34), rgb(130, 34, 20)
local ASH, SOOT, SAND, PLASMA = rgb(206, 196, 190), rgb(74, 60, 62), rgb(236, 200, 140), rgb(255, 240, 120)
local WHITE = rgb(255, 252, 226)

return {
	CinderSalamander = { -- the tip of its tail burns, embers leave its frill
		{ "burn", "TailTip", { Color = { HOT, LAVA, CRUST }, Size = 0.07 } },
		{ "rise", { "Frill", "@Frill" }, { Color = { HOT, EMBER } } },
	},
	AshVulture = { -- ash falls from its ragged wings, its collar glows on
		{ "sink", "Wing", { Shape = "grains", Color = { ASH, SOOT }, Size = 0.04 } },
		{ "rise", "Collar", { Color = { HOT, EMBER, CRUST } } },
	},
	BlazePanda = { -- both fists are on fire, and the heat climbs from them into its brow
		{ "burn", "Fist", { Color = { HOT, LAVA, EMBER }, Size = 0.065 } },
		{ "pulse", { "FistFLGlow", "FistFRGlow", "BodyGlow", "HeadGlow", "EarLGlow" }, { Color = LAVA, Time = 2.6 } },
	},
	DuneCamel = { -- both volcanoes smoke, sand rolls under its hooves
		{ "smoke", { "Hump1", "Hump2" }, { Color = { SAND, SOOT }, Size = 0.07 } },
		{ "walk", "Feet", { Color = SAND, Size = 0.09 } },
	},
	MagmaHound = { -- it breathes fire, lava drips from its chest
		{ "puff", "Mouth", { Shape = "flame", Color = { HOT, LAVA, CRUST }, Every = 2.8, N = 6, Size = 0.045, Grow = 1.4 } },
		{ "drip", "Chest", { Shape = "ember", Color = { HOT, LAVA, CRUST }, Size = 0.032, Fall = 0.7, Life = 0.9 } },
	},
	LavaTortoise = { -- the crater on its back spits lava and smokes, the ground gives dust under it
		{ "spit", "Crater", { Shape = "ember", Color = { HOT, LAVA, CRUST }, Size = 0.04, Life = 1.1, Speed = 0.9, Fall = 0.8, Share = 1.3 } },
		{ "smoke", "Crater", { Color = { ASH, SOOT }, Size = 0.085, Share = 0.7 } },
		{ "walk", "Foot", { Color = SAND, Size = 0.08 } },
	},
	PlasmaRex = { -- plasma climbs its spines from the tail to the neck and jumps between them; its throat overflows
		{ "pulse", { "Tail2SailGlow", "TailSailGlow", "BodySailGlow", "NeckSailGlow", "HeadGlow" }, { Color = LAVA, Time = 2 } },
		{ "arc", { "Spine1", "Spine2", "Spine3", "Spine4" }, { Color = { WHITE, PLASMA }, Every = 1.2, Wide = 0.06 } },
		{ "puff", "Mouth", { Shape = "flame", Color = { WHITE, PLASMA, LAVA }, Every = 3.4, N = 7, Size = 0.04, Grow = 1.4 } },
	},
	EmberWyrm = { -- a storm of embers rises from its heart and wings, a torch on its tail, black smoke from its jaws
		{ "rise", { "Heart", "WingL", "WingR" }, { Color = { HOT, EMBER, CRUST }, Size = 0.034, Speed = 1.3, Share = 1.6 } },
		{ "burn", "TailTip", { Color = { HOT, LAVA, CRUST }, Size = 0.06 } },
		{ "puff", "Mouth", { Color = { LAVA, SOOT }, Every = 3.4, N = 5, Fall = -0.1 } },
	},
}
