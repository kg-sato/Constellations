--!strict
-- What goes on round the creatures of section 14, World Tree, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local AMBER, WHITE, SAP, DEW = rgb(255, 206, 84), rgb(255, 255, 244), rgb(230, 130, 40), rgb(120, 230, 255)
local LEAF, MOSS, MANGO, PINK = rgb(168, 226, 90), rgb(92, 160, 80), rgb(255, 160, 40), rgb(255, 130, 190)
local SUN, FLAME, LIME, NIGHT = rgb(255, 244, 170), rgb(255, 176, 60), rgb(170, 255, 74), rgb(40, 90, 60)

return {
	SapdropGecko = { -- sap drips from its dewlap, a leaf comes off its tail now and then, amber light runs down its throat
		{ "drip", { "Dewlap", "Mouth" }, { Shape = "glow", Color = { WHITE, AMBER, SAP }, Size = 0.022, Fall = 0.35, Life = 1.2 } },
		{ "sink", "TailTip", { Shape = "leaf", Color = { LEAF, AMBER }, Size = 0.035 } },
		{ "pulse", { "HeadGlow", "DewlapGlow", "BodyGlow", "LeafGlow" }, { Color = WHITE, Time = 3 } },
	},
	DewdropCapybara = { -- water falls from the pool on its back on both sides, leaves from its tree, mist over the pool
		{ "drip", "Fall", { Color = { WHITE, DEW }, Size = 0.034, Share = 1.3 } },
		{ "sink", "Tree", { Shape = "leaf", Color = { LEAF, MOSS }, Size = 0.032 } },
		{ "smoke", "Pool", { Color = { WHITE, DEW }, Size = 0.06, Share = 0.5 } },
	},
	FruitbeakToucan = { -- its fruits smell so sweet that one sees it, leaves from its wings, a warm glow along the beak
		{ "rise", "Fruit", { Shape = "glow", Color = { SUN, MANGO, PINK }, Size = 0.02 } },
		{ "sink", "Wing", { Shape = "leaf", Color = { LEAF, MANGO }, Size = 0.034 } },
		{ "pulse", { "BeakGlow", "HeadGlow", "CrestGlow", "BodyGlow", "WingLGlow", "WingRGlow", "TailGlow" }, { Color = WHITE, Time = 3.2 } },
	},
	BlossomSloth = { -- petals sail from the tree on its back, pollen hangs in the branches, moss dust from its claws
		{ "sink", "Tree", { Shape = "blossom", Color = { WHITE, PINK }, Size = 0.034, Share = 1.5 } },
		{ "hang", "Tree", { Color = { WHITE, AMBER }, Size = 0.034, Speed = 2 } },
		{ "sink", "Claw", { Shape = "grains", Color = { LEAF, MOSS }, Size = 0.03, Share = 0.7 } },
	},
	SunfurMonkey = { -- a sun burns behind its head, gold after the staff, warmth rises from its fist
		{ "burn", "Halo", { Color = { WHITE, SUN, FLAME }, Size = 0.045, Cone = 60 } },
		{ "trail", { "Staff", "StaffLow" }, { Color = { WHITE, SUN }, Wide = 0.04, Life = 0.5 } },
		{ "rise", "FistR", { Color = { SUN, FLAME } } },
	},
	LeafsailAnt = { -- leaves come off its sail, light runs up the veins of the mast, acid sparks at the spear jaws
		{ "sink", "Sail", { Shape = "leaf", Color = { LIME, MOSS }, Size = 0.032, Share = 1.3 } },
		{ "pulse", { "TailGlow", "BodyGlow", "MastGlow", "SailBackGlow", "HeadGlow", "FeelerLGlow", "FeelerRGlow" }, { Color = WHITE, Time = 2.4 } },
		{ "spit", "Jaw", { Color = { WHITE, LIME }, Size = 0.02, Speed = 0.7 } },
	},
	LanternFirefly = { -- little lights leave its lantern, the marks on its wings answer, green glimmer on horn and lance
		{ "rise", "Lantern", { Shape = "glow", Color = { WHITE, LIME, NIGHT }, Size = 0.018, Speed = 1.8, Cone = 180, Share = 1.5 } },
		{ "pulse", { "TailGlow", "BodyGlow", "CaseLGlow", "CaseRGlow", "WingLGlow", "WingRGlow", "HeadGlow" }, { Color = WHITE, Time = 3 } },
		{ "hang", { "Horn", "Lance" }, { Color = { WHITE, LIME }, Size = 0.035, Share = 0.6 } },
	},
	CrownQuetzal = { -- small feathers sail from its wings, gold light trails after the plumes of its tail, a wave of light from the crown to the tail
		{ "sink", "Wing", { Shape = "feather", Color = { rgb(126, 240, 178), rgb(22, 176, 112) }, Size = 0.036 } },
		{ "trail", "TailTip", { Color = { WHITE, AMBER }, Wide = 0.05, Life = 0.6 } },
		{ "pulse", { "CrownGlow", "HeadGlow", "RuffGlow", "BodyGlow", "PlumesGlow" }, { Color = WHITE, Time = 3 } },
	},
	RunetailSquirrel = { -- its star signs light up one after the other from its face to the tip of its tail, glimmer in the fur, leaves from the crown
		{ "pulse", { "HeadGlow", "LegFLGlow", "LegFRGlow", "BodyGlow", "LegHLGlow", "LegHRGlow", "TailGlow", "Tail2Glow", "Tail3Glow", "StonesGlow" }, { Color = WHITE, Time = 2.6 } },
		{ "hang", { "TailMid", "TailTip" }, { Color = { WHITE, rgb(120, 255, 170) }, Size = 0.036, Share = 1.2 } },
		{ "sink", "CrownTop", { Shape = "leaf", Color = { rgb(150, 255, 190), MOSS }, Size = 0.032 } },
	},
}
