--!strict
-- What goes on round the creatures of section 9, Cyber Mothership, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local GREEN, WHITE, STEAM, MINT = rgb(60, 255, 140), rgb(240, 255, 248), rgb(214, 232, 226), rgb(120, 255, 190)
local TEAL, VIOLET, LILAC, CYAN = rgb(60, 255, 200), rgb(190, 90, 255), rgb(226, 180, 255), rgb(90, 230, 255)
local LIME, EARTH, MOSS = rgb(90, 255, 150), rgb(120, 104, 96), rgb(96, 168, 110)

return {
	HoverBot = { -- a green jet holds it up, its cannons smoke
		{ "burn", "Jet", { Way = "Bottom", Color = { WHITE, GREEN }, Fall = 0.2, Size = 0.055 } },
		{ "puff", "Muzzle", { Color = { STEAM, GREEN }, Every = 3.6, N = 6, Size = 0.035, Fall = -0.12 } },
	},
	NeonAxolotl = { -- a wave of neon runs over it from the gills to the tail, drops of light fall from the gills
		{ "pulse", { "EarLGlow", "EarRGlow", "HeadGlow", "NeckGlow", "BodyGlow", "TailGlow", "Tail2Glow" }, { Color = WHITE, Time = 2.2 } },
		{ "drip", "Gill", { Shape = "glow", Color = { WHITE, MINT }, Size = 0.02, Fall = 0.7 } },
	},
	CyberAlien = { -- a sheet of energy between the open hands, teal light behind the blades
		{ "veil", { "PalmL", "PalmR" }, { Color = { TEAL, WHITE, TEAL }, Wide = 0.08, Sag = 0.03 } },
		{ "trail", "Blade", { Color = { WHITE, TEAL }, Wide = 0.05 } },
	},
	LaserPanther = { -- pieces of its stealth skin dissolve into sparks, laser lines behind blades and tail
		{ "rise", { "@Body", "Heart" }, { Shape = "spark", Color = { LILAC, VIOLET }, Size = 0.035, Life = 1 } },
		{ "trail", { "Blade", "TailTip" }, { Color = { LILAC, VIOLET }, Wide = 0.03, Life = 0.35 } },
	},
	CircuitCobra = { -- current climbs from the plug in its tail to the hood, leaps across it and drips from its fangs
		{ "pulse", { "TailGlow", "Coil3Glow", "Coil2Glow", "CoilGlow", "NeckGlow", "HoodLGlow", "HoodRGlow", "HeadGlow" }, { Color = WHITE, Time = 2 } },
		{ "arc", { "HoodL", "HoodR" }, { Color = { WHITE, LIME }, Every = 1.6, Wide = 0.045 } },
		{ "drip", "Fang", { Shape = "glow", Color = { WHITE, LIME }, Size = 0.018, Fall = 0.8, Share = 0.6 } },
	},
	PhotonMantis = { -- light stays behind its scythes, splinters hang at the wings, a charge runs down both arms
		{ "trail", "Tip", { Color = { WHITE, CYAN }, Wide = 0.06, Life = 0.55 } },
		{ "hang", "Wing", { Shape = "block", Color = { WHITE, CYAN }, Size = 0.032 } },
		{ "pulse", { "HaloGlow", "BodyGlow", "ArmLGlow", "ArmRGlow", "ForeLGlow", "ForeRGlow" }, { Color = WHITE, Time = 1.9 } },
	},
	BeamCow = { -- the ground under it comes loose and floats up into its ring, green snorts, lights go round it like on a saucer
		{ "rise", "Ground", { Shape = "block", Color = { MOSS, EARTH }, Size = 0.026, Grow = 0.5, Speed = 1.4, Life = 2.4 } },
		{ "puff", "Nose", { Color = { WHITE, LIME }, Every = 3, N = 6, Size = 0.03 } },
		{ "pulse", { "CrownGlow", "StarGlow", "HeadGlow", "RingGlow", "BodyGlow", "TailGlow" }, { Color = WHITE, Time = 2.4 } },
	},
	SaucerSquid = { -- a light chases round its eight arms, plasma drops from the tips, sparks go up into its hull
		{ "pulse", { "Tentacle1Glow", "Tentacle2Glow", "Tentacle3Glow", "Tentacle4Glow", "Tentacle5Glow", "Tentacle6Glow", "Tentacle7Glow", "Tentacle8Glow", "CrownGlow" }, { Color = WHITE, Time = 1.8 } },
		{ "drip", { "TipAL", "TipBR", "TipCL", "TipDR" }, { Shape = "glow", Color = { WHITE, GREEN }, Size = 0.018, Fall = 0.6 } },
		{ "rise", "Under", { Shape = "spark", Color = { WHITE, GREEN }, Size = 0.03, Speed = 1.8, Fall = 0, Cone = 70 } },
	},
}
