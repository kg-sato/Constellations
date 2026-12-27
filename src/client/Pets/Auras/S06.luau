--!strict
-- What goes on round the creatures of section 6, Zodiac Nebula, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local GOLD, WHITE, PINK, VIOLET = rgb(255, 222, 110), rgb(255, 250, 235), rgb(255, 116, 206), rgb(150, 92, 255)
local ORANGE, CORAL, CRUST, CYAN = rgb(255, 150, 60), rgb(255, 112, 74), rgb(150, 40, 30), rgb(120, 236, 255)
local NEBULA, ROSE = rgb(116, 70, 230), rgb(255, 150, 180)

return {
	TwinkleSeahorse = { -- bubbles in gold and pink from its fins, a star on its lance
		{ "rise", { "FinL", "FinR", "Heart" }, { Shape = "bubble", Color = { GOLD, PINK }, Size = 0.035, Grow = 1.2 } },
		{ "hang", "Lance", { Color = { WHITE, GOLD }, Size = 0.05, Share = 0.5 } },
	},
	DipperPelican = { -- stars spill out of its throat, the seven of the Dipper glow in turn with its jaw
		{ "drip", "Mouth", { Shape = "star", Color = { WHITE, GOLD }, Size = 0.04, Fall = 0.4, Life = 1.1 } },
		{ "pulse", { "Stars", "JawGlow", "HeadGlow" }, { Color = WHITE, Time = 2.8 } },
	},
	NovaCaterpillar = { -- its hearts beat one after another toward the head, a small sun burns between its horns
		{ "pulse", { "Heart8", "Heart7", "Heart6", "Heart5", "Heart4", "Heart3", "Heart2", "Heart1" }, { Color = WHITE, Time = 2 } },
		{ "burn", "Nova", { Color = { GOLD, ORANGE, PINK }, Size = 0.045 } },
	},
	MeteorManta = { -- the stone on its tail burns, glowing crumbs break off its wings
		{ "burn", "Stone", { Color = { GOLD, CORAL, CRUST }, Size = 0.07 } },
		{ "drip", "Wing", { Shape = "ember", Color = { GOLD, CORAL, CRUST }, Size = 0.03, Fall = 0.5, Life = 1 } },
	},
	GalaxyShark = { -- a bank of nebula follows its tail, stars stream off the fins
		{ "smoke", "TailTip", { Shape = "nebula", Color = { PINK, VIOLET }, Size = 0.09 } },
		{ "stream", "Fin", { Shape = "star", Color = { WHITE, PINK }, Size = 0.04 } },
	},
	CosmicLion = { -- stars rise out of its mane, a cold flame on the tuft of its tail
		{ "rise", { "@Mane", "Mane" }, { Shape = "star", Color = { WHITE, VIOLET }, Size = 0.035, Grow = 0.4 } },
		{ "burn", "TailTip", { Color = { WHITE, CYAN, VIOLET }, Size = 0.05, Share = 0.7 } },
	},
	StarlightPhoenix = { -- its plumes are on fire, embers of rebirth from its heart, sparks of gold fall from the wings
		{ "burn", { "Plume1", "Plume3", "Plume5" }, { Color = { WHITE, GOLD, PINK }, Size = 0.05, Share = 1.4 } },
		{ "rise", "Heart", { Color = { ROSE, PINK } } },
		{ "sink", "Wing", { Shape = "twinkle", Color = { WHITE, GOLD }, Size = 0.035 } },
	},
	NebulaDragon = { -- a nebula pours from its wings, stars on its breath, a pink comet line behind the tail
		{ "smoke", "Wing", { Shape = "nebula", Color = { PINK, NEBULA }, Size = 0.085, Fall = 0.02 } },
		{ "puff", "Mouth", { Shape = "star", Color = { WHITE, PINK }, Every = 3, N = 7, Size = 0.022, Grow = 0.5 } },
		{ "trail", "TailTip", { Color = { WHITE, PINK, NEBULA }, Wide = 0.05, Life = 0.7 } },
	},
}
