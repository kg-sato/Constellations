--!strict
-- What goes on round the creatures of section 17, sold and event creatures, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local GOLD, WHITE, WARM = rgb(255, 222, 120), rgb(255, 253, 244), rgb(255, 238, 190)
local ICE, FROST, VIOLET, LILAC = rgb(140, 236, 255), rgb(220, 240, 255), rgb(150, 112, 255), rgb(206, 190, 255)
local CYAN, AMBER, FLAME, MINT = rgb(110, 236, 255), rgb(255, 190, 60), rgb(62, 132, 255), rgb(140, 255, 222)
local STORM, GREEN, TEAL, ROSE = rgb(118, 66, 255), rgb(110, 255, 150), rgb(60, 244, 226), rgb(255, 92, 212)

return {
	AngelCapybara = { -- white and gold feathers from its wings, dust of light round the halo, which breathes with its heart
		{ "sink", "Wing", { Shape = "feather", Color = WHITE, Size = 0.032, Speed = 3, Cone = 120, Share = 0.7 } }, -- (gold ones, falling in one line, looked like straw on the lawn)
		{ "hang", "Halo", { Color = { WHITE, GOLD }, Size = 0.04, Share = 0.7 } },
		{ "pulse", { "BodyGlow", "BodyMidGlow", "BodyHighGlow", "Wing3LGlow", "Wing3RGlow", "Wing2LGlow", "Wing2RGlow", "WingLGlow", "WingRGlow", "HaloGlow" }, { Color = WARM, Time = 4.2 } },
	},
	FrostMammoth = { -- it blows snow out of its trunk, flakes fall from its wings, mist lies on its back
		{ "puff", "Trunk", { Shape = "snow", Color = { WHITE, ICE }, Every = 3, N = 8, Size = 0.03, Grow = 0.9, Fall = 0.08 } },
		{ "sink", "Wing", { Color = { WHITE, ICE }, Size = 0.028 } },
		{ "smoke", "Back", { Color = { WHITE, FROST }, Size = 0.07, Share = 0.7 } },
	},
	SnowLeopard = { -- frost grows where it treads, powder snow behind its wings
		{ "walk", "Paw", { Shape = "snow", Color = { WHITE, LILAC, VIOLET }, Size = 0.04, Grow = 0.7 } },
		{ "trail", "Wing", { Color = { WHITE, LILAC }, Wide = 0.05, Life = 0.5 } },
	},
	RimeWolf = { -- a limited one is a boss (owner, 31 December: "Add more vfx. its a boss type"): a cold fire burns out of the ice on its back, mist creeps from under its paws, its breath freezes, rime falls out of its mane
		{ "burn", "Back", { Color = { WHITE, CYAN, FLAME }, Size = 0.07, Cone = 34, Share = 1.5 } },
		{ "smoke", "Feet", { Color = { WHITE, ICE }, Size = 0.08, Fall = 0, Share = 0.8 } },
		{ "puff", "Mouth", { Color = { WHITE, CYAN }, Every = 2.4, N = 7, Size = 0.06, Grow = 1.7 } },
		{ "sink", "@Mane", { Color = { WHITE, CYAN }, Size = 0.03, Share = 0.9 } },
		{ "pulse", { "NeedlesGlow", "HeadGlow", "JawGlow" }, { Color = WHITE, Time = 2.6 } },
	},
	SnowOwlKnight = { -- frost glitters on its wings, the light in its helmet wakes and dims
		{ "hang", "Wing", { Color = { WHITE, ICE }, Size = 0.045 } },
		{ "pulse", { "HeadGlow" }, { Color = AMBER, Time = 3.6 } },
	},
	KrampusRam = { -- blue fire licks round its lantern, sparks of it rise from the chain
		{ "burn", "Lantern", { Color = { WHITE, FLAME }, Size = 0.07 } },
		{ "rise", "Fist", { Color = { FROST, FLAME }, Size = 0.025, Share = 0.6 } },
	},
	FrozenHydra = { -- light runs through its cracks from the tail to the heads, all three breathe cold, mist lies on its back
		{ "pulse", { "Tail2Glow", "BodyGlow", "NeckLGlow", "NeckRGlow", "NeckGlow", "HeadLGlow", "HeadRGlow", "HeadGlow" }, { Color = WHITE, Time = 3.4 } },
		{ "puff", { "Mouth", "MouthL", "MouthR" }, { Color = { FROST, MINT }, Every = 3.4, N = 4, Size = 0.045, Grow = 1.5 } },
		{ "smoke", "Back", { Color = { WHITE, ICE }, Size = 0.07, Share = 0.6 } },
	},
	BlizzardTitan = { -- snow whirls up out of the storm it stands on, violet light jumps from its heart to its hands
		{ "rise", "Storm", { Shape = "snow", Color = { WHITE, LILAC }, Size = 0.04, Speed = 1.4 } },
		{ "arc", { "HandL", "Core", "HandR" }, { Color = STORM, Every = 2.4, Wide = 0.05 } },
		{ "pulse", { "CoreGlow", "BodyGlow", "ArmLGlow", "ArmRGlow", "ForeLGlow", "ForeRGlow", "HeadGlow" }, { Color = LILAC, Time = 3.2 } },
	},
	AuroraWyrm = { -- the northern lights hang between its wings and its crown, and run through its body from the tail to the head
		{ "veil", { "WingTipL", "Crown", "WingTipR" }, { Color = { GREEN, TEAL, VIOLET, ROSE }, Wide = 0.22, Sag = -0.06 } },
		{ "pulse", { "Tail2Glow", "TailGlow", "BodyGlow", "ChestGlow", "ChestMidGlow", "ChestHighGlow", "NeckGlow", "NeckHighGlow", "HeadGlow" }, { Color = TEAL, Time = 3.6 } }, -- (in white the light in its belly was a bare lamp)
		{ "rise", "Body", { Shape = "star", Color = { GREEN, TEAL, ROSE }, Size = 0.03, Share = 0.8 } },
	},
}
