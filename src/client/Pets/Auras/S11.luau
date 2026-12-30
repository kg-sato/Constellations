--!strict
-- What goes on round the creatures of section 11, Mount Olympus, all the time (how to write one: Pets/CreatureAura)
local rgb = Color3.fromRGB
local HONEY, WHITE, POLLEN, GOLD = rgb(255, 176, 40), rgb(255, 252, 238), rgb(255, 226, 110), rgb(255, 208, 84)
local FIRE, MARBLE, BLUE, STEAM = rgb(255, 110, 50), rgb(232, 228, 220), rgb(84, 190, 255), rgb(176, 214, 255)
local BOLT, CLOUD, STORM, ROSE = rgb(255, 236, 110), rgb(236, 240, 250), rgb(96, 110, 160), rgb(255, 170, 200)
local CALM, DEEP = rgb(150, 242, 255), rgb(40, 120, 220)

return {
	AmbrosiaBee = { -- honey drips from her sting, pollen from her wings
		{ "drip", "Sting", { Shape = "glow", Color = { POLLEN, HONEY }, Size = 0.026, Fall = 0.45, Life = 1 } },
		{ "sink", "Wing", { Shape = "grains", Color = { WHITE, POLLEN }, Size = 0.03 } },
	},
	HeraldRooster = { -- the sun on its breast throws gold dust, feathers of light at its heels
		{ "rise", "Sun", { Shape = "twinkle", Color = { WHITE, GOLD }, Size = 0.04 } },
		{ "walk", "Heel", { Shape = "feather", Color = { GOLD, FIRE }, Size = 0.035, Grow = 0.6 } },
	},
	HalcyonKingfisher = { -- the sea runs off its wings, a glint on the point of its beak, spray under it that never falls
		{ "drip", "Wing", { Color = { WHITE, CALM, DEEP }, Size = 0.034, Share = 1.3 } },
		{ "hang", "Point", { Color = { WHITE, CALM }, Size = 0.045, Share = 0.5 } },
		{ "pulse", { "HeadGlow", "Rings" }, { Color = WHITE, Time = 3.4 } },
	},
	HerculesBeetle = { -- broken marble floats between its horns, golden light in the seams, dust under its weight
		{ "rise", "Lift", { Shape = "block", Color = { MARBLE, GOLD }, Size = 0.028, Grow = 0.5 } },
		{ "pulse", { "BodyGlow", "HeadGlow", "HornGlow" }, { Color = WHITE, Time = 2.8 } },
		{ "walk", "Feet", { Color = MARBLE, Size = 0.08 } },
	},
	HopliteBoar = { -- blue steam from its snout, the spears on its back hum with light, bronze sparks at the tusks
		{ "puff", "Nose", { Color = { WHITE, STEAM }, Every = 2.6, N = 7, Size = 0.038 } },
		{ "pulse", { "ShieldGlow", "HeadGlow", "SpearsLGlow", "SpearsRGlow" }, { Color = WHITE, Time = 2.4 } },
		{ "spit", "Tusk", { Color = { WHITE, GOLD }, Size = 0.022 } },
	},
	ZeusEagle = { -- the bolt in its talons strikes from end to end and spits sparks, storm cloud under its wings
		{ "arc", { "SparkL", "Bolt", "SparkR" }, { Color = { WHITE, BOLT }, Every = 0.8, Wide = 0.05, Ray = 0.075 } },
		{ "spit", "Bolt", { Color = { WHITE, BOLT }, Size = 0.026 } },
		{ "smoke", "Wing", { Shape = "dust", Color = { CLOUD, STORM }, Size = 0.07, Fall = 0.03 } },
	},
	OracleDolphin = { -- its orb shines, rose and gold ribbons behind fins and tail, bubbles of the oracle
		{ "hang", "Orb", { Color = { WHITE, GOLD }, Size = 0.045, Speed = 2 } },
		{ "trail", { "Fin", "TailTip" }, { Color = { GOLD, ROSE }, Wide = 0.045, Life = 0.7 } },
		{ "rise", "Mouth", { Shape = "bubble", Color = { WHITE, ROSE }, Size = 0.022, Grow = 1.2, Share = 0.7 } },
	},
	MarbleCerberus = { -- three throats breathe blue fire, it runs through the cracks from the paws to the heads, marble crumbles off
		{ "puff", { "MouthL", "Mouth", "MouthR" }, { Shape = "flame", Color = { WHITE, BLUE }, Every = 2.6, N = 12, Size = 0.026, Grow = 1.4 } },
		{ "pulse", { "LegHLGlow", "LegHRGlow", "BodyGlow", "LegFLGlow", "LegFRGlow", "ManeLGlow", "ManeGlow", "ManeRGlow", "HeadLGlow", "HeadGlow", "HeadRGlow" }, { Color = WHITE, Time = 2.2 } },
		{ "drip", "Heart", { Shape = "block", Color = { WHITE, MARBLE }, Size = 0.022, Fall = 0.5, Cone = 70, Life = 1 } },
	},
}
