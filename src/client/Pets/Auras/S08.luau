--!strict
-- What goes on round the creatures of section 8, Saturnian Ice Rings, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local WHITE, ICE, DEEP, FROST = rgb(250, 254, 255), rgb(150, 232, 255), rgb(60, 120, 230), rgb(214, 238, 255)
local GOLD, RED, AMBER = rgb(255, 214, 96), rgb(236, 60, 70), rgb(255, 190, 90)
local MINT, BLUE, VIOLET = rgb(96, 255, 206), rgb(84, 160, 255), rgb(176, 120, 255)

return {
	RingletSeal = { -- cold breath between its tusks, gold dust round its ring
		{ "puff", "Mouth", { Color = { WHITE, FROST }, Every = 3.4, N = 5 } },
		{ "hang", { "@Ring", "Ring" }, { Color = { WHITE, GOLD }, Size = 0.04 } },
	},
	HollyCardinal = { -- red feathers fall from its wings, ice glitters on its crest
		{ "sink", "Wing", { Shape = "feather", Color = { RED, WHITE }, Size = 0.04 } },
		{ "hang", "Crest", { Shape = "snow", Color = { WHITE, ICE }, Size = 0.035, Share = 0.7 } },
	},
	GlacierOx = { -- it snorts frost out of both nostrils, its lanterns swing between warm and cold
		{ "puff", "Nose", { Color = { WHITE, FROST }, Every = 2.6, N = 6, Size = 0.045 } },
		{ "pulse", { "LanternLGlow", "LanternRGlow" }, { Color = AMBER, Time = 3.4 } },
	},
	IcefallKoi = { -- water runs off its veil fins, its pearl shines
		{ "drip", "Fin", { Color = { WHITE, DEEP }, Size = 0.035 } },
		{ "hang", "Pearl", { Color = { WHITE, GOLD }, Size = 0.05, Share = 0.5 } },
	},
	SnowPenguin = { -- it snows out of its crown, a cold edge follows its wing blades, breath in the frost
		{ "sink", "Crown", { Color = { WHITE, ICE }, Size = 0.03, Share = 1.3, Speed = 3 } },
		{ "trail", "Blade", { Color = { WHITE, ICE }, Wide = 0.045 } },
		{ "puff", "Mouth", { Color = { WHITE, FROST }, Every = 4.2, N = 4 } },
	},
	FrostYeti = { -- steam from its jaws, ice crumbs off its fists, snow under its feet
		{ "puff", "Mouth", { Color = { WHITE, FROST }, Every = 2.8, N = 6, Size = 0.055 } },
		{ "sink", "Hand", { Shape = "shard", Color = { WHITE, DEEP }, Size = 0.03, Fall = 0.3 } },
		{ "walk", "Feet", { Color = WHITE, Size = 0.085 } },
	},
	CrystalWhale = { -- crystals leap out of its blowhole, mist rolls off the fins, gold wanders through its body
		{ "spit", "Blow", { Shape = "shard", Color = { WHITE, DEEP }, Size = 0.04, Life = 1, Fall = 0.8 } },
		{ "smoke", "Fin", { Color = { WHITE, FROST }, Size = 0.07, Fall = 0.02 } },
		{ "pulse", { "HeadGlow", "HeadCore", "BodyGlow", "RingGlow", "FinLGlow", "FinRGlow" }, { Color = WHITE, Time = 3.4 } },
	},
	AuroraStag = { -- northern lights hang between its antlers and shed frost, its runes burn off in mint
		{ "veil", { "AntlerL", "Aurora", "AntlerR" }, { Color = { MINT, BLUE, VIOLET }, Wide = 0.17, Sag = 0.1 } },
		{ "sink", "Aurora", { Color = { WHITE, MINT }, Size = 0.026, Speed = 2.5 } },
		{ "rise", "Runes", { Shape = "twinkle", Color = { WHITE, MINT }, Size = 0.032 } },
	},
}
