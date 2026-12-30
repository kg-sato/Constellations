--!strict
-- What goes on round the creatures of section 10, Event Horizon, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local LURE, WHITE, PLUM, SLATE = rgb(255, 226, 110), rgb(255, 252, 240), rgb(140, 70, 170), rgb(92, 92, 116)
local ORANGE, PINK, YELLOW, GOLD = rgb(255, 176, 60), rgb(255, 120, 210), rgb(255, 232, 140), rgb(255, 206, 84)
local VIOLET, LILAC, NIGHT, BLUE = rgb(150, 84, 255), rgb(216, 184, 255), rgb(48, 32, 84), rgb(96, 220, 255)

return {
	LureAngler = { -- its lure glitters like a star, bubbles of the deep leave its gate of a jaw
		{ "hang", "Lure", { Color = { WHITE, LURE }, Size = 0.055 } },
		{ "rise", "Mouth", { Shape = "bubble", Color = { LURE, PLUM }, Size = 0.025, Grow = 1.2, Share = 0.7 } },
	},
	GravitonHippo = { -- gravity fails round it: crumbs rise from its stones, the hole in its maw draws the light in
		{ "rise", { "Stone1", "Stone2", "Stone3" }, { Shape = "block", Color = { ORANGE, SLATE }, Size = 0.026, Grow = 0.4 } },
		{ "pulse", { "Stone1Glow", "Stone2Glow", "Stone3Glow", "WhirlLGlow", "WhirlRGlow", "HeadGlow", "HoleGlow" }, { Color = WHITE, Time = 2.6 } },
	},
	VortexOctopus = { -- light goes down into its whirl, drops fly off the arm tips, stars hang over the vortex
		{ "pulse", { "HeadGlow", "BodyGlow", "WhirlGlow" }, { Color = PINK, Time = 2.2 } },
		{ "drip", { "Tip2", "Tip4", "Tip5", "Tip7" }, { Shape = "bubble", Color = { YELLOW, PINK }, Size = 0.022, Fall = 0.5 } },
		{ "hang", "Vortex", { Color = { WHITE, YELLOW, PINK }, Size = 0.04, Speed = 3 } },
	},
	SingularitySerpent = { -- the light on its back runs into the black hole, stars flicker at the rim, gold behind the tail
		{ "pulse", { "Tail3Glow", "Tail2Glow", "TailGlow", "BodyGlow", "HoleGlow", "DiscGlow" }, { Color = GOLD, Time = 2 } },
		{ "hang", "Hole", { Color = { LILAC, VIOLET }, Size = 0.045, Speed = 3 } },
		{ "trail", "TailTip", { Color = { WHITE, GOLD, VIOLET }, Wide = 0.04, Life = 0.7 } },
	},
	UmbraRaven = { -- black feathers with a violet glow, shadow pours off his heart, the halo flickers
		{ "sink", "Wing", { Shape = "feather", Color = { VIOLET, NIGHT }, Size = 0.036 } },
		{ "smoke", "Heart", { Color = { VIOLET, NIGHT }, Size = 0.075, Fall = 0.05, Cone = 80 } },
		{ "hang", "Halo", { Color = { LILAC, VIOLET }, Size = 0.035, Share = 0.7 } },
	},
	QuasarPangolin = { -- its quasar burns, light creeps under the scales to the tail, sparks at the long claws
		{ "burn", "Quasar", { Color = { WHITE, BLUE }, Size = 0.045 } },
		{ "pulse", { "HeadGlow", "QuasarGlow", "BodyGlow", "TailGlow", "Tail2Glow" }, { Color = WHITE, Time = 2.2 } },
		{ "spit", "Claw", { Color = { WHITE, BLUE }, Size = 0.022 } },
	},
	SpiralNautilus = { -- a galaxy of stars at the hubs of its shell, a jet behind it, gold after its blades
		{ "hang", "Hub", { Color = { WHITE, GOLD }, Size = 0.042, Speed = 2 } },
		{ "stream", "Jet", { Shape = "bubble", Color = { WHITE, ORANGE }, Size = 0.03 } },
		{ "trail", { "Blade6", "Blade7" }, { Color = { WHITE, GOLD }, Wide = 0.035, Life = 0.5 } },
	},
	VoidKitsune = { -- foxfire on its tails, a wave of light through all nine, its bell glitters
		{ "burn", { "Tip1", "Tip3", "Tip5", "Tip7", "Tip9" }, { Color = { WHITE, VIOLET, NIGHT }, Size = 0.04, Share = 1.6 } },
		{ "pulse", { "Tail4RGlow", "Tail3RGlow", "Tail2RGlow", "Tail1RGlow", "TailGlow", "Tail1LGlow", "Tail2LGlow", "Tail3LGlow", "Tail4LGlow" }, { Color = WHITE, Time = 2.6 } },
		{ "hang", "Bell", { Color = { WHITE, GOLD }, Size = 0.035, Share = 0.5 } },
	},
}
