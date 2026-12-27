--!strict
-- Signature moves of section 2, Rainbow Cloudlands (docs/CREATURE_MOVES.md)
local rgb = Color3.fromRGB
local WHITE = rgb(255, 255, 255)
local LEMON, SUGAR, MINT, LIME = rgb(255, 238, 96), rgb(255, 92, 172), rgb(120, 240, 178), rgb(176, 250, 150)
local JELLY, PALE, AQUA = rgb(255, 102, 176), rgb(255, 204, 232), rgb(130, 240, 255)
local GOLD, WINE, ROSE = rgb(255, 202, 56), rgb(150, 18, 112), rgb(255, 150, 226)
local RED, ORANGE, SUN, GREEN, BLUE, VIOLET = rgb(255, 78, 96), rgb(255, 152, 52), rgb(255, 222, 74), rgb(86, 214, 122), rgb(70, 168, 255), rgb(164, 98, 250)
local PINK_L, VIOLET_L, CYAN_L = rgb(255, 120, 206), rgb(176, 140, 255), rgb(110, 232, 255)

return {
	GumdropFrog = { -- fills its throat with light, croaks so hard that sugar jumps off its back, and croaks once more
		Time = 2,
		Pose = {
			Body = { { 0.38, -7, 0, 0, -0.05 }, { 0.62, 9 }, { 0.92, 7 }, { 1.08, -4, 0, 0, -0.03 }, { 1.28, 6 }, { 1.65, 3 } },
			Head = { { 0.38, -10 }, { 0.62, 18 }, { 0.92, 15 }, { 1.08, -7 }, { 1.28, 12 }, { 1.65, 6 } },
			Jaw = { { 0.38, -12 }, { 0.62, 24 }, { 0.92, 20 }, { 1.08, -10 }, { 1.28, 16 }, { 1.65, 6 } },
			Throat = { { 0.38, -10, 0, 0, -0.02, 0.07 }, { 0.62, 6, 0, 0, 0.02, -0.02 }, { 1.08, -8, 0, 0, -0.015, 0.05 }, { 1.28, 4, 0, 0, 0.01, -0.01 } },
		},
		Shake = { { 0.62, 0.98, "Head", 3, 11 }, { 0.62, 0.98, "Throat", 5, 13 } },
		Fx = {
			{ 0.05, "flare", "Mouth", { For = 0.7 } },
			{ 0.62, "ring", "Mouth", { Color = { LEMON, SUGAR }, Reach = 0.7, N = 20, Life = 0.45, Up = true } },
			{ 0.62, "ring", "Feet", { Shape = "block", Color = { LEMON, SUGAR }, Reach = 1.3, N = 22, Size = 0.08 } },
			{ 0.62, "burst", "BackA", { Shape = "block", Color = { PALE, SUGAR }, N = 14, Speed = 1.2, Size = 0.07, Fall = 2.2, Grow = 0.8, Life = 0.9 } },
			{ 0.76, "ring", "Feet", { Shape = "block", Color = { SUGAR, MINT }, Reach = 0.95, N = 16, Size = 0.08 } },
			{ 1.28, "ring", "Feet", { Shape = "block", Color = { MINT, LEMON }, Reach = 0.8, N = 14, Size = 0.07 } },
		},
		Sound = { { 0.07, "WhooshLow", 0.37 }, { 0.6, "VoiceCroak", 0.50 }, { 1.26, "VoiceCroak", 0.28 } },
	},

	CloudSlime = { -- heaves both fists over its head, slams them down, and wobbles out while its crown hops
		Time = 2.2,
		Pose = {
			Body = { { 0.28, -4, 0, 0, -0.03 }, { 0.56, 9, 0, 0, 0.05 }, { 0.74, -6, 0, 0, -0.05 }, { 0.96, 5, 0, 0, 0.025 }, { 1.22, -3, 0, 0, -0.025 }, { 1.5, 2, 0, 0, 0.01 }, { 1.8, -1 } },
			Arm = { { 0.26, -14 }, { 0.54, 96 }, { 0.62, 98 }, { 0.75, 4 }, { 1.0, 9 }, { 1.3, 0 } },
			Head = { { 0.54, 14 }, { 0.75, -12 }, { 1.0, 8 }, { 1.3, -4 }, { 1.6, 2 } },
			Jaw = { { 0.6, 0 }, { 0.75, 20 }, { 1.2, 14 } },
			Crown = { { 0.74, 0 }, { 0.9, 0, 0, 0, 0.07 }, { 1.06, 0, 0, 0, -0.01 }, { 1.2, 0, 0, 0, 0.02 } },
			Puff = { { 0.76, 0 }, { 0.94, 0, 0, 0, 0.05 }, { 1.12, 0, 0, 0, -0.01 } },
		},
		Shake = { { 0.76, 1.4, "Head", 3, 7 }, { 0.76, 1.4, "Arm", 2, 7 } },
		Fx = {
			{ 0.15, "flare", "Core", { For = 0.6 } },
			{ 0.75, "burst", "Fist", { Shape = "block", Color = { PALE, JELLY }, N = 28, Speed = 1.4, Size = 0.1, Fall = 2.4, Grow = 0.7, Life = 0.9 } },
			{ 0.75, "ring", "Feet", { Shape = "block", Color = { JELLY, PALE }, Reach = 1.25, N = 26, Size = 0.09 } },
			{ 0.75, "quake", "Feet", { Strong = 0.3 } },
			{ 0.9, "burst", "Crown", { Shape = "smoke", Color = WHITE, N = 6, Speed = 0.5, Size = 0.18, Grow = 1.4, Life = 0.8 } },
		},
		Sound = { { 0.2, "WhooshLow", 0.37 }, { 0.74, "BodyThud", 0.54 }, { 0.78, "WaterSplash", 0.49 } },
	},

	PrismFox = { -- ducks and shakes its prisms from mane to tail, then stands still while the light breaks at the tip of its brush
		Time = 1.9,
		Pose = {
			Body = { { 0.3, -7, 0, 0, -0.05 }, { 0.8, -6, 0, 0, -0.045 }, { 1.0, 6 }, { 1.55, 5 } },
			Head = { { 0.3, -12 }, { 0.8, -10 }, { 1.0, 18 }, { 1.55, 15 } },
			Tail = { { 0.3, -8 }, { 0.8, -10 }, { 1.0, -20 }, { 1.55, -16 } },
			Ear = { { 0.3, -26 }, { 0.8, -26 }, { 1.0, 10 }, { 1.55, 6 } },
			Jaw = { { 0.3, -10 }, { 1.0, -10 }, { 1.55, -8 } },
		},
		Shake = { { 0.28, 0.82, "Head", 7, 9 }, { 0.3, 0.88, "Mane", 9, 9 }, { 0.44, 0.98, "Tail", 9, 9 } },
		Fx = {
			{ 0.36, "burst", "Mane", { Shape = "shard", Color = { WHITE, AQUA }, N = 12, Speed = 1.1, Size = 0.07, Fall = 1.4, Life = 0.7 } },
			{ 0.56, "burst", "TailMid", { Shape = "shard", Color = { WHITE, AQUA }, N = 10, Speed = 1.1, Size = 0.07, Fall = 1.4, Life = 0.7 } },
			{ 0.8, "flare", "Mouth", { For = 0.6 } },
			{ 1.0, "burst", "TailTip", { Shape = "twinkle", Color = WHITE, N = 5, Speed = 0.2, Size = 0.26, Life = 0.4 } },
			-- white light at the tip that runs through the seven colours on its way out
			{ 1.0, "ring", "TailTip", { Color = { WHITE, RED, ORANGE, SUN, GREEN, CYAN_L, BLUE, VIOLET }, Reach = 1.2, N = 34, Life = 0.85, Size = 0.15, Grow = 1, Up = true } },
		},
		Sound = { { 0.34, "GlassTap", 0.37 }, { 0.98, "CrystalRing", 0.57 }, { 1.02, "SparkleRise", 0.61 } },
	},

	SkyUnicorn = { -- rears and strikes with its forelegs, its horn draws a bow of light; it drops and stabs forward
		Time = 2.2,
		Pose = {
			Body = { { 0.25, -6, 0, 0, -0.03 }, { 0.65, 24 }, { 0.98, 23 }, { 1.18, -9 }, { 1.5, 4 }, { 1.8, 1 } },
			Neck = { { 0.25, -8 }, { 0.65, 5 }, { 0.98, 7 }, { 1.18, -14 }, { 1.5, 4 }, { 1.8, 2 } }, -- no further back: its mane would touch the banner
			Head = { { 0.65, -10 }, { 0.98, -12 }, { 1.18, 14 }, { 1.5, -4 } },
			LegFL = { { 0.3, 0 }, { 0.58, 46 }, { 0.76, 24 }, { 0.94, 46 }, { 1.16, 0 } },
			ShinFL = { { 0.3, 0 }, { 0.58, -62 }, { 0.76, -20 }, { 0.94, -60 }, { 1.16, 0 } },
			LegFR = { { 0.3, 0 }, { 0.58, 26 }, { 0.76, 46 }, { 0.94, 24 }, { 1.16, 0 } },
			ShinFR = { { 0.3, 0 }, { 0.58, -24 }, { 0.76, -62 }, { 0.94, -20 }, { 1.16, 0 } },
			Tail = { { 0.65, 14 }, { 1.18, -18 }, { 1.5, 8 } },
			Banner = { { 0.65, 6 }, { 0.98, 4 }, { 1.2, 10 }, { 1.45, -2 }, { 1.7, 2 } },
		},
		Fx = {
			{ 0.35, "breath", "HornTip", { Shape = "star", Color = { WHITE, ROSE, GOLD }, For = 0.8, N = 40, Long = 0.1, Size = 0.09, Grow = 0.3, Life = 0.9 } },
			{ 1.16, "beam", "HornTip", { Color = ROSE, For = 0.4, Long = 0.8, Wide = 0.08 } },
			{ 1.18, "ring", "Feet", { Color = { ROSE, WINE }, Reach = 1.3, N = 26 } },
			{ 1.18, "burst", "Hoof", { Shape = "block", Color = { ROSE, WINE }, N = 14, Speed = 1, Size = 0.07, Fall = 1.8, Grow = 0.7, Life = 0.7 } },
			{ 1.18, "quake", "Feet", { Strong = 0.25 } },
		},
		Sound = { { 0.3, "WhooshLow", 0.37 }, { 1.15, "BodyThud", 0.54 }, { 1.18, "CrystalRing", 0.57 } },
	},

	SherbetMacaw = { -- throws its wings back and claps them together before its beak: a clap of thunder in three colours
		Time = 2.1,
		Pose = {
			Body = { { 0.4, 12, 0, 0, 0.04, -0.06 }, { 0.65, -12, 0, 0, 0.01, 0.08 }, { 0.95, 8, 0, 0, 0.05, -0.08 }, { 1.4, 3, 0, 0, 0.02 } },
			Wing = { { 0.42, 0, -24, 24 }, { 0.65, 0, 48, -34 }, { 0.8, 0, 42, -28 }, { 1.1, 0, -8, 18 }, { 1.35, 0, 8, -22 }, { 1.6, 0, 0, 12 } },
			Head = { { 0.4, 12 }, { 0.65, -8 }, { 0.8, 12 }, { 1.3, 6 } },
			Jaw = { { 0.5, 0 }, { 0.65, 20 }, { 1.15, 18 } },
			Leg = { { 0.4, -10 }, { 0.65, 20 }, { 1.1, 6 } },
			Tail = { { 0.4, 10 }, { 0.68, -16 }, { 1.1, 12 }, { 1.5, -4 } },
			Streamers = { { 0.5, 8 }, { 0.78, -18 }, { 1.2, 12 }, { 1.6, -5 } },
		},
		Shake = { { 0.66, 1.1, "Head", 4, 10 } },
		Fx = {
			{ 0.65, "ring", "Beak", { Color = { RED, SUN, BLUE }, Reach = 0.9, N = 26, Life = 0.5, Up = true } },
			{ 0.65, "breath", "Beak", { Shape = "streak", Color = { RED, SUN, BLUE }, For = 0.35, N = 60, Long = 1.5, Size = 0.14, Grow = 1.6, Cone = 24 } },
			{ 0.66, "burst", "Claw", { Shape = "bolt", Color = { WHITE, CYAN_L }, N = 6, Speed = 0.3, Size = 0.26, Grow = 0.8, Life = 0.3 } },
			{ 0.66, "flare", "Beak", { For = 0.6 } },
			{ 0.66, "quake", "Feet", { Strong = 0.3 } },
			{ 0.7, "burst", "Wing", { Shape = "feather", Color = { RED, SUN, BLUE }, N = 14, Speed = 1.2, Size = 0.12, Fall = 0.6, Life = 1.2 } },
		},
		Sound = { { 0.3, "WingFlapBig", 0.30 }, { 0.63, "HitThunder1", 0.36 }, { 0.68, "StormGust", 0.38 } },
	},

	RainbowPegasus = { -- three heavy beats of its wings where it stands; each one lays a rainbow under its hooves; then it stamps
		Time = 2.4,
		Pose = {
			Body = { { 0.28, -4, 0, 0, -0.03 }, { 0.58, 9, 0, 0, 0.04 }, { 0.8, 4, 0, 0, 0.01 }, { 1.06, 11, 0, 0, 0.06 }, { 1.3, 4, 0, 0, 0.01 }, { 1.54, 7, 0, 0, 0.03 }, { 1.92, -4 } },
			Wing = { { 0.28, 0, -8, 32 }, { 0.56, 0, 10, -36 }, { 0.8, 0, -6, 36 }, { 1.04, 0, 12, -42 }, { 1.3, 0, -6, 28 }, { 1.52, 0, 8, -26 }, { 1.85, 0, 0, 10 } },
			Neck = { { 0.28, -7 }, { 0.6, 9 }, { 1.06, 13 }, { 1.92, -8 } },
			Head = { { 0.6, -7 }, { 1.06, -10 }, { 1.92, 6 } },
			LegFR = { { 1.5, 0 }, { 1.74, 40 }, { 1.92, 0 } },
			ShinFR = { { 1.5, 0 }, { 1.72, -46 }, { 1.92, 0 } },
			Tail = { { 0.62, 12 }, { 1.12, 16 }, { 1.95, -10 } },
			Halo = { { 0.6, 0, 0, 0, 0.02 }, { 1.1, 0, 0, 0, 0.045 }, { 1.92, 0, 0, 0, -0.01 } },
		},
		Fx = {
			{ 0.56, "ring", "Feet", { Color = { RED, ORANGE, SUN, GREEN, BLUE, VIOLET }, Reach = 0.8, N = 20, Life = 0.7, Size = 0.14, Grow = 0.9 } },
			{ 1.04, "ring", "Feet", { Color = { RED, ORANGE, SUN, GREEN, BLUE, VIOLET }, Reach = 1.4, N = 30, Life = 0.8, Size = 0.16, Grow = 0.9 } },
			{ 1.04, "burst", "Wing", { Shape = "feather", Color = { SUN, GREEN, BLUE }, N = 14, Speed = 1, Size = 0.12, Fall = 0.5, Life = 1.2 } },
			{ 1.04, "flare", "Star", { For = 0.9 } },
			{ 1.52, "ring", "Feet", { Color = { RED, ORANGE, SUN, GREEN, BLUE, VIOLET }, Reach = 1, N = 20, Life = 0.7, Size = 0.14, Grow = 0.9 } },
			{ 1.92, "burst", "HoofR", { Shape = "dust", Color = PALE, N = 6, Speed = 0.7, Size = 0.14, Grow = 1.3, Life = 0.6 } },
		},
		Sound = { { 0.5, "WingFlapBig", 0.47 }, { 0.98, "WingFlapBig", 0.47 }, { 1.05, "SparkleRise", 0.82 } },
	},

	KaleidoChameleon = { -- ducks, then rears up on its hind legs with its tongue out, and its whole sail bursts into flying glass
		Time = 2.2,
		Pose = {
			Body = { { 0.36, -9, 0, 0, -0.07 }, { 0.68, 24, 0, 0, 0.03 }, { 1.22, 22, 0, 0, 0.02 }, { 1.44, -7, 0, 0, -0.04 }, { 1.8, 2 } },
			Head = { { 0.36, -14 }, { 0.68, -10 }, { 1, -14, 10 }, { 1.22, -12, -8 }, { 1.44, 8 }, { 1.8, 3 } },
			Eye = { { 0.25, 0, 22 }, { 0.9, 0, 22 }, { 1.2, 0, -20 }, { 1.55, 0, 14 } },
			Jaw = { { 0.5, -6 }, { 0.72, 18 }, { 1.22, 16 }, { 1.44, -6 } },
			Tongue = { { 0.7, 0 }, { 0.8, 12, 0, 0, 0.03, 0.24 }, { 0.96, 12, 0, 0, 0.03, 0.24 }, { 1.1, 0 } },
			Tail = { { 0.36, -20 }, { 0.7, 30 }, { 1.2, 22 }, { 1.44, -16 }, { 1.8, 5 } },
			TilesA = { { 0.62, 0 }, { 0.84, 0, 0, 0, 0.2 }, { 1.25, 0, 0, 0, 0.16 }, { 1.75, 0 } },
			TilesB = { { 0.68, 0 }, { 0.92, 0, 0, 0, 0.28 }, { 1.35, 0, 0, 0, 0.22 }, { 1.85, 0 } },
			TilesC = { { 0.74, 0 }, { 1, 0, 0, 0, 0.2 }, { 1.45, 0, 0, 0, 0.16 }, { 1.9, 0 } },
			LegF = { { 0.42, 0 }, { 0.68, 44 }, { 1.22, 40 }, { 1.44, 0 } },
			ShinF = { { 0.42, 0 }, { 0.68, -54 }, { 1.22, -48 }, { 1.44, 0 } },
		},
		Fx = {
			{ 0.68, "burst", "SailB", { Shape = "shard", Color = { WHITE, SUN, CYAN_L }, N = 24, Speed = 1.9, Size = 0.26, Grow = 0.6, Fall = 0.5, Life = 1.1 } },
			{ 0.7, "flare", "Mouth", { For = 1.1, Color = CYAN_L } },
			{ 0.74, "burst", "SailA", { Shape = "shard", Color = { SUN, LIME }, N = 12, Speed = 1.5, Size = 0.2, Grow = 0.6, Fall = 0.5, Life = 1 } },
			{ 0.8, "burst", "SailC", { Shape = "shard", Color = { SUN, BLUE }, N = 12, Speed = 1.5, Size = 0.2, Grow = 0.6, Fall = 0.5, Life = 1 } },
			{ 0.86, "orbit", "SailA", { Shape = "shard", Color = { SUN, CYAN_L, LIME }, N = 8, For = 1.1, Reach = 0.95, Turns = 0.8, Size = 0.2 } },
			{ 1.42, "ring", "Feet", { Shape = "shard", Color = { WHITE, SUN, CYAN_L }, Reach = 1.5, N = 24, Size = 0.17, Life = 0.8 } },
			{ 1.42, "quake", "Feet", { Strong = 0.25 } },
		},
		Sound = { { 0.5, "WhooshFast", 0.60 }, { 0.68, "RevealPop", 0.27 }, { 0.8, "CrystalPing", 0.50 } },
	},

	SpectrumGlider = { -- banks to its left, banks to its right, and one great beat sends the spectrum out from its breast
		Time = 2.3,
		Pose = {
			Body = { { 0.38, 0, 8, 32, 0.02 }, { 0.5, 0, 8, 32, 0.02 }, { 0.84, 0, -8, -30, 0.02 }, { 1.02, 8, 0, -8, 0.05, -0.03 }, { 1.2, -8, 0, 0, -0.02, 0.08 }, { 1.65, 4, 0, 0, 0.02 } },
			Wing = { { 0.38, 0, 0, 7 }, { 0.84, 0, 0, 7 }, { 1.02, 0, -10, 24 }, { 1.2, 0, 16, -36 }, { 1.5, 0, 0, 14 }, { 1.8, 0, 0, -6 } },
			Neck = { { 0.42, 4, -10 }, { 0.88, 4, 10 }, { 1.03, 14 }, { 1.2, -12 }, { 1.65, -4 } },
			Head = { { 1.03, -8 }, { 1.2, 12 }, { 1.65, 6 } },
			Jaw = { { 1.03, -12 }, { 1.2, 14 }, { 1.65, 10 } },
			TailL = { { 0.5, 0, -16 }, { 0.95, 0, 16 }, { 1.25, -14 }, { 1.6, 8 } },
			TailR = { { 0.5, 0, -16 }, { 0.95, 0, 16 }, { 1.25, -14 }, { 1.6, 8 } },
			Crown = { { 1.02, -10 }, { 1.2, 12 }, { 1.65, 5 } },
			Halo = { { 1.02, 0, 0, 0, -0.01 }, { 1.22, 0, 0, 0, 0.04 }, { 1.65, 0, 0, 0, 0.01 } },
		},
		Shake = { { 1.2, 1.65, "Crown", 5, 9 } },
		Fx = {
			{ 0.1, "flare", "Chest", { For = 0.9, Color = PINK_L } },
			{ 0.15, "breath", "Tip", { Shape = "star", Color = { PINK_L, VIOLET_L, CYAN_L }, For = 0.8, N = 42, Long = 0.1, Size = 0.08, Grow = 0.3, Life = 0.8 } },
			{ 1.2, "flare", "Chest", { For = 0.8 } },
			{ 1.2, "ring", "Chest", { Color = { PINK_L, VIOLET_L, CYAN_L }, Reach = 1.5, N = 32, Life = 0.7, Size = 0.15 } },
			{ 1.2, "breath", "Mouth", { Shape = "star", Color = { WHITE, CYAN_L }, For = 0.4, N = 40, Long = 1.2, Size = 0.08, Grow = 0.4 } },
			{ 1.2, "quake", "Feet", { Strong = 0.25 } },
		},
		Sound = { { 0.3, "WhooshBy", 0.37 }, { 1.12, "WingFlapBig", 0.83 }, { 1.2, "GlideShimmer", 0.64 } },
	},
} :: { [string]: any }
