--!strict
-- What goes on round the creatures of section 3, Thunder Spire, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local YELLOW, WHITE, CYAN = rgb(255, 226, 60), rgb(255, 255, 240), rgb(70, 230, 255)
local MIST, NAVY, GOLD, RAIN = rgb(150, 190, 255), rgb(70, 96, 190), rgb(255, 200, 60), rgb(150, 200, 255)

return {
	StaticHedgehog = { -- arcs jump from quill to quill
		{ "arc", { "QuillFront", "QuillL", "QuillTop", "QuillR", "QuillBack" }, { Color = { WHITE, YELLOW }, Every = 1.1, Wide = 0.055 } },
	},
	CoilSnail = { -- sparks climb the coil
		{ "rise", { "Shell1", "Shell2", "ShellTop" }, { Shape = "spark", Color = { WHITE, CYAN }, Size = 0.045, Speed = 1.8, Life = 1 } },
	},
	SparkWolf = { -- lightning runs down its spine, blue mist from its muzzle
		{ "arc", { "Mane", "Back", "TailTip" }, { Color = { WHITE, YELLOW }, Every = 1.7 } },
		{ "puff", "Mouth", { Color = { MIST, NAVY }, Every = 4, N = 3 } },
	},
	ThunderOwl = { -- its bolt horns spit sparks, the orb in its talons swells and fades
		{ "spit", "Horn", { Color = { WHITE, GOLD }, Size = 0.03 } },
		{ "pulse", { "OrbGlow", "BodyGlow" }, { Color = WHITE, Time = 2.8 } },
	},
	LightningGriffin = { -- charged feathers sail down, its orb strikes over to the wings
		{ "sink", "Wing", { Shape = "feather", Color = { WHITE, CYAN }, Size = 0.04 } },
		{ "arc", { "WingL", "Orb", "WingR" }, { Color = { WHITE, CYAN }, Every = 2 } },
	},
	TempestRhino = { -- it rains out of the cloud on its back, the seams of its plates breathe light
		{ "drip", "@Cloud", { Color = { WHITE, RAIN }, Size = 0.03, Life = 0.7 } },
		{ "pulse", { "HeadGlow", "BodyGlow", "GlowLegHL", "GlowLegHR", "TailGlow" }, { Color = WHITE, Time = 3 } },
	},
	StormDragon = { -- bolts from the frill to the wings, a storm on its breath
		{ "arc", { "WingL", "FrillL", "FrillR", "WingR" }, { Color = { WHITE, YELLOW }, Every = 1.2, Wide = 0.06 } },
		{ "puff", "Mouth", { Shape = "spark", Color = { WHITE, YELLOW, CYAN }, Every = 3, N = 6, Size = 0.026, Grow = 0.4 } },
	},
	TeslaEel = { -- current runs from the tail to the jaw, leaps between its rings and drips off the fins
		{ "pulse", { "Tail3Glow", "Tail2Glow", "TailGlow", "BodyGlow", "NeckGlow", "HeadGlow" }, { Color = WHITE, Time = 2 } },
		{ "arc", { "Ring1", "Ring2", "Ring3" }, { Color = { WHITE, CYAN }, Every = 0.9, Wide = 0.06 } },
		{ "spit", "Fin", { Color = { WHITE, YELLOW }, Size = 0.03 } },
	},
}
