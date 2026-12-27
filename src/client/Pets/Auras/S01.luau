--!strict
-- What goes on round the creatures of section 1, Breeze Valley, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local GOLD, SKY, CREAM, WHITE = rgb(255, 206, 70), rgb(70, 176, 255), rgb(255, 248, 220), rgb(250, 255, 252)
local LIME, MINT, STORM, ICE = rgb(168, 255, 84), rgb(150, 250, 212), rgb(74, 100, 170), rgb(110, 226, 255)
local EMBER, AMBER, AIR = rgb(255, 112, 36), rgb(255, 178, 32), rgb(124, 232, 255)
local CORAL, DAWN, LEMON, JADE = rgb(255, 104, 84), rgb(255, 188, 40), rgb(255, 240, 112), rgb(74, 226, 176)

return {
	SkyChick = { -- gold down comes loose from its wings
		{ "sink", "Wing", { Shape = "feather", Color = { GOLD, SKY }, Size = 0.045 } },
	},
	CloverLadybug = { -- its clover horn glitters with luck
		{ "hang", "Horn", { Color = { WHITE, LIME }, Size = 0.055, Speed = 1.6 } },
	},
	WindBunny = { -- the wind never leaves its antlers
		{ "stream", "Antler", { Color = { WHITE, MINT }, Size = 0.055 } },
	},
	CloudPuppy = { -- small thunder clouds roll out of its mane
		{ "smoke", { "ManeL", "ManeR", "ManeTop" }, { Shape = "dust", Color = { WHITE, STORM }, Size = 0.06, Fall = -0.02 } },
	},
	GoldenRobin = { -- molten feathers: embers from its breast, gold behind its wing tips
		{ "rise", "Chest", { Color = { GOLD, EMBER } } },
		{ "trail", "Tip", { Color = { AMBER, EMBER }, Wide = 0.04 } },
	},
	BalloonPiglet = { -- the valves let off air, and the sacs glow with each breath
		{ "puff", { "Sac1", "Sac2", "Sac3" }, { Way = "Top", Color = { WHITE, AIR }, Every = 3.2, N = 6, Size = 0.04 } },
		{ "pulse", { "BalloonsGlow" }, { Color = WHITE, Time = 3.2 } },
	},
	SunrisePeacock = { -- warm dust of light sinks from its fan, dawn goes over the burning eyes from one side to the other
		{ "sink", { "Eye2L", "Eye4L", "EyeTop", "Eye2R", "Eye4R" }, { Shape = "glow", Color = { DAWN, CORAL }, Size = 0.018 } },
		{ "pulse", { "FinLGlow", "TailGlow", "FinRGlow" }, { Color = DAWN, Time = 3.6 } },
	},
	ZephyrDragonfly = { -- lemon streaks behind four wings, splinters of green glass round its lance
		{ "trail", "Wing", { Color = { LEMON, JADE }, Wide = 0.05, Life = 0.35 } },
		{ "hang", "TailTip", { Shape = "block", Color = { LEMON, JADE }, Size = 0.04 } },
	},
}
