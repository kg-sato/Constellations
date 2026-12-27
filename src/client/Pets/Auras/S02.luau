--!strict
-- What goes on round the creatures of section 2, Rainbow Cloudlands, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local PINK, WHITE, MINT, YELLOW = rgb(255, 128, 190), rgb(255, 250, 255), rgb(130, 246, 200), rgb(255, 238, 96)
local RED, ORANGE, GREEN, CYAN, BLUE, VIOLET = rgb(255, 84, 92), rgb(255, 164, 60), rgb(96, 230, 120), rgb(110, 232, 255), rgb(76, 132, 255), rgb(176, 124, 255)
local GOLD = rgb(255, 206, 84)

return {
	CloudSlime = { -- jelly drips from its fists
		{ "drip", "Fist", { Shape = "bubble", Color = { WHITE, PINK }, Size = 0.04 } },
	},
	GumdropFrog = { -- the sugar on its back glitters
		{ "hang", { "BackA", "BackB", "BackC" }, { Color = { WHITE, PINK, MINT }, Size = 0.05, Speed = 1.5 } },
	},
	PrismFox = { -- its shards break the light: chips that run through the seven colours
		{ "sink", { "TailTip", "TailMid", "Mane" }, { Shape = "block", Color = { RED, YELLOW, GREEN, BLUE, VIOLET }, Size = 0.035 } },
	},
	SkyUnicorn = { -- its mane burns off backwards like a flame of sugar
		{ "stream", "Mane", { Shape = "flame", Color = { WHITE, PINK, GOLD }, Size = 0.05 } },
	},
	SherbetMacaw = { -- feathers in three colours, blue thunder between its talons
		{ "sink", "Wing", { Shape = "feather", Color = { RED, YELLOW, BLUE }, Size = 0.04 } },
		{ "arc", { "ClawL", "ClawR" }, { Color = { WHITE, CYAN }, Every = 1.8, Wide = 0.04 } },
	},
	RainbowPegasus = { -- a rainbow behind each wing, stars where it treads
		{ "trail", "Wing", { Color = { RED, YELLOW, GREEN, CYAN, VIOLET }, Wide = 0.09, Life = 0.5 } },
		{ "walk", "Hoof", { Shape = "star", Color = { YELLOW, PINK, CYAN }, Size = 0.035, Grow = 0.3, Speed = 1.5 } },
	},
	KaleidoChameleon = { -- glass tiles leave its sail, the colours on its flank change places
		{ "rise", { "SailA", "SailB", "SailC" }, { Shape = "block", Color = { YELLOW, CYAN, GREEN }, Size = 0.035, Grow = 0.5 } },
		{ "pulse", { "TilesAGlow", "TilesBGlow", "TilesCGlow", "EyeLGlow", "EyeRGlow" }, { Color = CYAN, Time = 2.6 } },
	},
	SpectrumGlider = { -- the spectrum runs over its wings from the root to the tip, two ribbons behind its tails
		{ "pulse", { "WingLGlow", "WingRGlow", "WingLGlow2", "WingRGlow2", "WingLGlow3", "WingRGlow3" }, { Color = WHITE, Time = 2.4 } },
		{ "trail", "TailTip", { Color = { PINK, VIOLET, CYAN }, Wide = 0.05, Life = 0.6 } },
	},
}
