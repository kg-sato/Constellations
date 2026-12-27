--!strict
-- What goes on round the creatures of section 12, Astral Pantheon, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local GOLD, WHITE, TEAL, ROSE = rgb(255, 222, 104), rgb(255, 253, 244), rgb(120, 230, 220), rgb(255, 170, 190)
local CYAN, STONE, RED, CRIMSON = rgb(90, 236, 255), rgb(206, 198, 186), rgb(255, 74, 66), rgb(150, 20, 40)
local BLUE, FROST, VIOLET, FOAM = rgb(96, 214, 255), rgb(196, 226, 255), rgb(170, 120, 255), rgb(226, 255, 250)
local CORAL, SEA = rgb(255, 110, 120), rgb(40, 180, 170)

return {
	PiscesTwins = { -- bubbles in teal and rose from both tails, stars at the knot that binds them, light goes along the cord
		{ "rise", { "TailA", "TailB" }, { Shape = "bubble", Color = { TEAL, ROSE }, Size = 0.028, Grow = 1.2 } },
		{ "hang", "Knot", { Color = { WHITE, GOLD }, Size = 0.045, Share = 0.6 } },
		{ "pulse", { "BodyGlow", "HeadGlow", "CordGlow", "StarGlow", "TwinHeadGlow", "TwinGlow" }, { Color = WHITE, Time = 3 } },
	},
	StarclawCrab = { -- the beacon on its castle sends stars up, its great claw glitters, dust under the fortress
		{ "rise", "Beacon", { Shape = "star", Color = { WHITE, CYAN }, Size = 0.032, Grow = 0.4, Speed = 1.8 } },
		{ "hang", "StarClaw", { Color = { WHITE, CYAN }, Size = 0.05, Share = 0.7 } },
		{ "walk", "Feet", { Color = STONE, Size = 0.075 } },
	},
	ScorpioScorpion = { -- its red heart beats up into both stings, venom of light drops from them, star signs smoulder
		{ "pulse", { "BodyGlow", "TailLGlow", "TailRGlow", "TailL2Glow", "TailR2Glow" }, { Color = WHITE, Time = 1.9 } },
		{ "drip", "Sting", { Shape = "glow", Color = { WHITE, RED }, Size = 0.022, Fall = 0.55, Life = 1 } },
		{ "rise", "Sign", { Color = { RED, CRIMSON }, Share = 0.8 } },
	},
	TaurusBull = { -- it snorts white, stars rise from the crown between its horns, gold dust under its hooves
		{ "puff", "Nose", { Color = { WHITE, FROST }, Every = 2.8, N = 7, Size = 0.034 } },
		{ "hang", "Star", { Color = { WHITE, BLUE }, Size = 0.045 } },
		{ "walk", "Feet", { Shape = "twinkle", Color = { WHITE, GOLD }, Size = 0.04, Grow = 0.5 } },
	},
	PolarisBear = { -- the pole star burns over it, frost on its breath, snow falls from its paws
		{ "burn", "Star", { Shape = "star", Color = { WHITE, GOLD }, Size = 0.04, Fall = 0, Cone = 180 } },
		{ "puff", "Mouth", { Color = { WHITE, FROST }, Every = 3, N = 7, Size = 0.038 } },
		{ "sink", "Paw", { Color = { WHITE, FROST }, Size = 0.026 } },
	},
	CapricornSeagoat = { -- the sea runs off its fins and hooves, foam under its belly, violet stars at the horns
		{ "drip", { "Fin", "Hoof" }, { Color = { FOAM, SEA }, Size = 0.028 } },
		{ "smoke", "Belly", { Shape = "bubble", Color = { FOAM, SEA }, Size = 0.03, Grow = 1.2, Fall = 0.03, Cone = 80 } },
		{ "hang", "Horn", { Color = { WHITE, VIOLET }, Size = 0.04, Share = 0.7 } },
	},
	AriesRam = { -- both galaxy horns turn out stars, the gold of its fleece comes loose, its bell gleams with every step
		{ "hang", "Core", { Color = { WHITE, CORAL }, Size = 0.045, Speed = 2.5 } },
		{ "sink", "@Body", { Shape = "twinkle", Color = { WHITE, GOLD }, Size = 0.03 } },
		{ "pulse", { "BodyGlow", "StarGlow", "HeadGlow", "HornGlow" }, { Color = GOLD, Time = 2.8 } },
	},
	ZenithGiraffe = { -- stars fall down its long neck like water, its lanterns glow in turn, a crown of light
		{ "drip", "Crown", { Shape = "star", Color = { WHITE, BLUE }, Size = 0.024, Fall = 0.3, Life = 1.8, Cone = 60 } },
		{ "hang", "Lantern", { Color = { WHITE, GOLD }, Size = 0.032 } },
		{ "pulse", { "CrownGlow", "HeadGlow", "NeckGlow", "BodyGlow", "LanternLGlow", "LanternRGlow" }, { Color = WHITE, Time = 3 } },
	},
}
