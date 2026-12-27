--!strict
-- What goes on round the creatures of section 5, Lunar Crater, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local SAND, GREY, CYAN, WHITE = rgb(226, 206, 172), rgb(150, 146, 158), rgb(120, 236, 255), rgb(250, 250, 255)
local MOON, LAVENDER, ACID, PINK = rgb(255, 230, 136), rgb(196, 176, 255), rgb(190, 255, 60), rgb(255, 120, 196)
local SILVER, GOLD, VIOLET = rgb(214, 220, 236), rgb(255, 214, 96), rgb(156, 104, 255)

return {
	DustArmadillo = { -- moon dust under its claws, its craters glow from the head to the tail
		{ "walk", "Feet", { Color = { SAND, GREY }, Size = 0.09 } },
		{ "pulse", { "HeadGlow", "BodyGlow", "TailGlow" }, { Color = WHITE, Time = 3.6 } },
	},
	SlumberKoala = { -- it breathes out dreams, sleep sinks from its claws
		{ "puff", "Mouth", { Shape = "bubble", Color = { MOON, LAVENDER }, Every = 3, N = 3, Size = 0.04, Grow = 1.5, Fall = -0.12, Life = 2 } },
		{ "sink", "Hand", { Shape = "twinkle", Color = { MOON, LAVENDER }, Size = 0.04 } },
	},
	AlienJelly = { -- acid drips from under its bell, a thought goes through its three eyes
		{ "drip", "Under", { Shape = "glow", Color = { WHITE, ACID }, Size = 0.025, Cone = 40 } },
		{ "pulse", { "Eyes", "BodyGlow", "ScoutsGlow" }, { Color = WHITE, Time = 2.6 } },
	},
	LunaMoth = { -- silver dust from her long tails, the staring eyes glitter
		{ "sink", "Tail", { Shape = "grains", Color = { WHITE, SILVER }, Size = 0.04 } },
		{ "hang", "Eye", { Color = { WHITE, PINK }, Size = 0.05, Share = 0.7 } },
	},
	MoonRabbit = { -- gold lines behind his sword ears, rice dust shines on the hammer
		{ "trail", "Ear", { Color = { WHITE, GOLD }, Wide = 0.035, Life = 0.5 } },
		{ "rise", "Hammer", { Shape = "twinkle", Color = { WHITE, GOLD }, Size = 0.035 } },
	},
	CraterGolem = { -- threads of light hold its hands to the core, crumbs of rock float up from them
		{ "veil", { "HandL", "Core", "HandR" }, { Color = { CYAN, WHITE, CYAN }, Wide = 0.05, Sag = 0.05 } },
		{ "rise", "Hand", { Shape = "block", Color = { SILVER, GREY }, Size = 0.03, Grow = 0.6 } },
	},
	LunarWolf = { -- the crescent over its head sheds light, runes burn off its back, frost on its breath
		{ "hang", "Moon", { Color = { WHITE, MOON }, Size = 0.05 } },
		{ "rise", "Back", { Shape = "wisp", Color = { LAVENDER, VIOLET }, Size = 0.045 } },
		{ "puff", "Mouth", { Color = { WHITE, SILVER }, Every = 3.8, N = 4 } },
	},
	SeleneSwan = { -- moonlight hangs from wing to wing, white feathers, silver behind her second wings
		{ "veil", { "WingL", "Moon", "WingR" }, { Color = { WHITE, MOON, WHITE }, Wide = 0.1, Sag = 0.12 } },
		{ "sink", "Wing", { Shape = "feather", Color = { WHITE, MOON }, Size = 0.035 } },
		{ "trail", "Fin", { Color = { WHITE, SILVER }, Wide = 0.04, Life = 0.5 } },
	},
}
