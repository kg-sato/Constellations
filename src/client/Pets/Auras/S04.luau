--!strict
-- What goes on round the creatures of section 4, Starlight Orbit, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local CYAN, WHITE, LILAC, GOLD = rgb(60, 230, 255), rgb(245, 252, 255), rgb(190, 150, 255), rgb(255, 214, 84)
local ICE, BLUE, STEAM, VIOLET = rgb(150, 214, 255), rgb(104, 180, 255), rgb(226, 234, 244), rgb(140, 96, 255)

return {
	RadarBat = { -- its dish ears listen: an echo of light comes and goes in them, lilac wind behind the wings
		{ "pulse", { "HeadGlow", "EarLGlow", "EarRGlow" }, { Color = WHITE, Time = 1.8 } },
		{ "trail", "Wing", { Color = { LILAC, VIOLET }, Wide = 0.05 } },
	},
	CometTadpole = { -- a comet's tail of ice, gold dust on its breath
		{ "stream", "TailTip", { Shape = "block", Color = { GOLD, WHITE, ICE }, Size = 0.05, Speed = 1.5 } },
		{ "puff", "Mouth", { Shape = "star", Color = { WHITE, GOLD }, Every = 3.4, N = 5, Size = 0.026, Grow = 0.4 } },
	},
	OrbitDrone = { -- a jet holds it up, a spark goes round its four blades
		{ "burn", "JetDown", { Way = "Bottom", Color = { WHITE, CYAN }, Fall = 0.2, Size = 0.05 } },
		{ "arc", { "TipA", "TipB", "TipC", "TipD" }, { Color = { WHITE, CYAN }, Every = 2.2, Wide = 0.035 } },
	},
	StarHamster = { -- its rocket pack drops stars, its breath steams in the cold
		{ "drip", "Jet", { Shape = "star", Color = { WHITE, BLUE }, Size = 0.04, Fall = 0.5, Life = 0.9 } },
		{ "puff", "Mouth", { Color = STEAM, Every = 4.2, N = 3 } },
	},
	MechaDog = { -- steam from its flanks, its core sends light out into every plate
		{ "puff", "Vent", { Way = "Top", Color = STEAM, Every = 3, N = 6, Size = 0.045 } },
		{ "pulse", { "BodyGlow", "SeamFL", "SeamFR", "SeamHL", "SeamHR", "HeadGlow", "Tail2Glow" }, { Color = WHITE, Time = 2.4 } },
	},
	PlanetOtter = { -- its stones draw streaks through space, light drips from its paws
		{ "trail", { "Stone0", "Stone2", "Stone5" }, { Color = { WHITE, CYAN }, Wide = 0.03, Life = 0.7 } },
		{ "drip", "Paw", { Shape = "glow", Color = { WHITE, CYAN }, Size = 0.022, Fall = 0.6 } },
	},
	AstroCat = { -- a field of stars hangs in its fur, violet night behind both tails
		{ "hang", { "@Body", "Heart" }, { Color = { WHITE, CYAN }, Size = 0.04 } },
		{ "trail", "TailTip", { Color = { CYAN, VIOLET }, Wide = 0.045, Life = 0.6 } },
	},
	VoyagerAlbatross = { -- sunlight wanders over its panels, gold sinks from the tips, the dish picks up a star
		{ "pulse", { "BodyGlow", "WingLGlow", "WingRGlow", "Wing2LGlow", "Wing2RGlow", "TailGlow" }, { Color = GOLD, Time = 3.4 } },
		{ "sink", "Tip", { Shape = "twinkle", Color = { WHITE, GOLD }, Size = 0.04 } },
		{ "hang", "Dish", { Color = { WHITE, BLUE }, Size = 0.045, Share = 0.6 } },
	},
}
