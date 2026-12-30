--!strict
-- What goes on round the creatures of section 13, Chrono Sanctum, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local BRASS, WHITE, PALE, EARTH = rgb(224, 160, 70), rgb(255, 252, 240), rgb(255, 236, 170), rgb(150, 130, 112)
local GOLD, LEAF, TEAL, BLUE = rgb(255, 206, 90), rgb(130, 200, 90), rgb(64, 224, 200), rgb(70, 140, 255)
local AMBER, FROST, LIME = rgb(255, 160, 40), rgb(210, 236, 255), rgb(170, 255, 120)

return {
	ClockworkCuckoo = { -- cogs spring out of its gable, the works in its breast tick with light, time falls from the wings
		{ "spit", "Gable", { Shape = "gear", Color = { PALE, BRASS }, Size = 0.032, Life = 1.1, Fall = 0.7, Speed = 0.8 } },
		{ "pulse", { "PendulumGlow", "BodyGlow", "GableGlow", "HeadGlow", "WingLGlow", "WingRGlow" }, { Color = WHITE, Time = 2 } },
		{ "sink", "Wing", { Shape = "grains", Color = { PALE, BRASS }, Size = 0.032 } },
	},
	BygoneDodo = { -- old earth falls from its beak, leaves of a lost world turn green round it, dust at its feet
		{ "drip", "Beak", { Shape = "block", Color = { EARTH, GOLD }, Size = 0.022, Fall = 0.5, Life = 0.9 } },
		{ "sink", { "@Body", "Crest" }, { Shape = "leaf", Color = { LEAF, GOLD }, Size = 0.035 } },
		{ "walk", "Feet", { Color = EARTH, Size = 0.08 } },
	},
	PendulumAnkylo = { -- its pendulum draws a line of time, sparks jump off the great wheel, brass smoke from the works
		{ "trail", "Disc", { Color = { WHITE, TEAL }, Wide = 0.08, Life = 0.8 } },
		{ "spit", "Wheel", { Color = { WHITE, GOLD }, Size = 0.026 } },
		{ "smoke", "Wheel", { Color = { PALE, EARTH }, Size = 0.06, Share = 0.6 } },
	},
	SabreCub = { -- the signs on its flanks burn off in turquoise, amber dust under its paws, breath of the ice age
		{ "rise", "Sign", { Shape = "wisp", Color = { WHITE, TEAL }, Size = 0.04 } },
		{ "walk", "Paw", { Shape = "block", Color = { PALE, AMBER }, Size = 0.032, Grow = 0.6 } },
		{ "puff", "Mouth", { Color = { WHITE, FROST }, Every = 3, N = 7, Size = 0.034 } },
	},
	DialTriceratops = { -- its little sun burns, blue hours go round the frill, light sinks off the dial
		{ "burn", "Sun", { Color = { WHITE, GOLD, BRASS }, Size = 0.04 } },
		{ "pulse", { "HeadGlow", "FrillGlow", "BodyGlow", "SunGlow" }, { Color = WHITE, Time = 3 } },
		{ "sink", "Dial", { Shape = "twinkle", Color = { WHITE, BLUE }, Size = 0.032, Speed = 2 } },
	},
	MillenniumCrane = { -- feathers fall from its screens, gold twinkles at its crown, the painted suns brighten from wing to wing
		{ "sink", "Screen", { Shape = "feather", Color = { WHITE, GOLD }, Size = 0.034 } },
		{ "hang", "Crown", { Color = { WHITE, GOLD }, Size = 0.034, Share = 0.6 } },
		{ "pulse", { "WingRGlow", "HeadGlow", "RingGlow", "WingLGlow" }, { Color = WHITE, Time = 3.2 } },
	},
	ParadoxPtero = { -- each wing tip draws the way it came, light streams off the wings that were, brass dust climbs out of the burst dial
		{ "trail", "Wing", { Color = { WHITE, LIME }, Wide = 0.05, Life = 0.6 } },
		{ "stream", "Wing", { Color = { WHITE, LIME }, Size = 0.05 } },
		{ "rise", "Dial", { Shape = "gear", Color = { PALE, BRASS }, Size = 0.028, Share = 0.6 } },
	},
	EpochMammoth = { -- sand that rises out of its hourglass, a cloud of breath from the trunk, the light goes from the glass to the tusks
		{ "rise", "Sand", { Shape = "grains", Color = { WHITE, TEAL }, Size = 0.034 } },
		{ "puff", "Trunk", { Color = { WHITE, FROST }, Every = 4.2, N = 6, Size = 0.045 } },
		{ "pulse", { "GlassGlow", "Crown", "HaloGlow", "Halo2Glow", "HeadGlow", "TusksGlow" }, { Color = WHITE, Time = 2.6 } },
	},
	RelicPlesio = { -- water runs out of the drowned temple, bubbles leave the star signs, the heart of light beats through neck and flippers
		{ "drip", "Temple", { Color = { WHITE, TEAL }, Size = 0.034, Cone = 40 } },
		{ "rise", { "Sign1", "Sign2" }, { Shape = "bubble", Color = { WHITE, TEAL }, Size = 0.03 } },
		{ "pulse", { "CoreGlow", "BodyGlow", "NeckGlow", "Neck2Glow", "CrownGlow", "FinLGlow", "FinRGlow" }, { Color = WHITE, Time = 3.4 } },
	},
}
