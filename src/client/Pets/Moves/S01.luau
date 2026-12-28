--!strict
-- Signature moves of section 1, Breeze Valley (docs/CREATURE_MOVES.md)
local rgb = Color3.fromRGB
local GOLD, SKY, CREAM = rgb(255, 206, 70), rgb(70, 176, 255), rgb(255, 248, 220)
local LEAF, LIME = rgb(72, 206, 62), rgb(168, 255, 84)
local MINT, PINK, WHITE = rgb(150, 250, 212), rgb(255, 128, 190), rgb(250, 255, 252)
local STORM, ICE = rgb(58, 84, 150), rgb(110, 226, 255)
local AMBER, EMBER = rgb(255, 178, 32), rgb(255, 112, 36)
local AIR, BLUE = rgb(124, 232, 255), rgb(44, 146, 246)
local DAWN, CORAL = rgb(255, 188, 40), rgb(255, 104, 84)
local JADE, LEMON = rgb(74, 226, 176), rgb(255, 240, 112)

return {
	SkyChick = { -- rears up with its wings flung open, stamps, and screeches at you
		Time = 2.1,
		Pose = {
			Body = { { 0.25, -8 }, { 0.55, 16 }, { 0.8, 16 }, { 0.95, -7 }, { 1.2, 6 }, { 1.75, 6 } },
			Head = { { 0.25, -14 }, { 0.55, 10 }, { 0.95, -12 }, { 1.2, 26 }, { 1.75, 24 } },
			Jaw = { { 1.05, 0 }, { 1.2, 18 }, { 1.75, 18 } },
			LegR = { { 0.4, 0 }, { 0.7, 42, 0, 0, 0.08 }, { 0.82, 42, 0, 0, 0.08 }, { 0.95, 0 } },
			Wing = { { 0.25, 0, -14, -16 }, { 0.55, 0, 12, 46 }, { 0.85, 0, 6, 26 }, { 1.2, 0, 18, 54 }, { 1.75, 0, 16, 48 } },
			Tail = { { 0.55, -16 }, { 1.2, 24 }, { 1.75, 20 } },
		},
		Shake = { { 1.2, 1.8, "Head", 5, 9 }, { 1.2, 1.8, "Wing", 5, 8 } },
		Fx = {
			{ 0.95, "ring", "Feet", { Color = { CREAM, SKY }, Reach = 1.2, N = 24 } },
			{ 0.95, "burst", "Feet", { Shape = "dust", Color = CREAM, N = 8, Speed = 0.9, Size = 0.16, Grow = 1.3, Life = 0.6 } },
			{ 1.2, "burst", "Wing", { Shape = "feather", Color = { GOLD, SKY }, N = 12, Speed = 1.3, Size = 0.13, Fall = 0.6, Life = 1.2 } },
			{ 1.2, "ring", "Mouth", { Color = { CREAM, SKY }, Reach = 0.55, N = 14, Life = 0.4, Size = 0.08, Up = true } },
		},
		Sound = { { 0.5, "WingFlapBig", 0.30 }, { 0.95, "BodyThud", 0.54 }, { 1.18, "PhoenixCry", 0.40, 1.3 } },
	},
	CloverLadybug = { -- crosses its sickles, throws its shields open and hangs in the air; it drops, cuts both sickles outward, the shields clap shut
		Time = 2.2,
		Pose = {
			Body = { { 0.3, -5, 0, 0, -0.05 }, { 0.62, 10, 0, 0, 0.2 }, { 0.98, 8, 0, 0, 0.24 }, { 1.16, -8, 0, 0, -0.05 }, { 1.4, 2 } },
			Head = { { 0.3, -12 }, { 0.62, 10 }, { 0.98, 6 }, { 1.16, -10 }, { 1.45, 12 }, { 1.8, 8 } },
			Wing = { { 0.3, 0, -4, -4 }, { 0.52, 0, 38, 40 }, { 0.98, 0, 34, 34 }, { 1.2, 0, -4, -5 } },
			Under = { { 0.34, 0 }, { 0.58, 0, 52, 24 }, { 0.98, 0, 48, 20 }, { 1.18, 0 } },
			Arm = { { 0.3, 10, 26 }, { 0.98, 26, 34 }, { 1.14, -12, -46, 8 }, { 1.5, -4, -26 } },
			Jaw = { { 0.98, 0 }, { 1.16, 0, -20 }, { 1.5, 0, -14 } },
		},
		Shake = { { 0.55, 1.0, "Under", 9, 14 }, { 1.2, 1.5, "Head", 3, 9 } },
		Fx = {
			{ 0.45, "flare", "Horn", { For = 0.8 } },
			{ 0.5, "burst", "Wing", { Shape = "star", Color = { LIME, LEAF }, N = 16, Speed = 1.2, Size = 0.11, Life = 0.9 } },
			{ 0.55, "orbit", "Horn", { Shape = "petal", Color = { LEAF, LIME }, N = 6, For = 0.7, Reach = 0.6, Turns = 1.1, Rise = -0.4 } },
			{ 1.12, "burst", "Arm", { Shape = "streak", Color = { WHITE, LIME }, N = 16, Speed = 2, Size = 0.16, Cone = 60, Life = 0.35 } },
			{ 1.16, "ring", "Feet", { Shape = "petal", Color = { LIME, LEAF }, Reach = 1.15, N = 22, Life = 0.7 } },
			{ 1.16, "burst", "Feet", { Shape = "dust", Color = CREAM, N = 7, Speed = 0.8, Size = 0.15, Grow = 1.4, Life = 0.6 } },
		},
		Sound = { { 0.48, "FeatherFlutter", 0.73 }, { 1.1, "WhipPan", 0.89 }, { 1.18, "ClampLock", 0.40 } },
	},
	WindBunny = { -- presses itself to the ground, shoots straight up in a whirl of wind and kicks out with both hind legs at the top
		Time = 2.1,
		Pose = {
			Body = { { 0.42, -5, 0, 0, -0.08 }, { 0.72, 8, 0, 0, 0.5 }, { 0.92, 22, 0, 0, 0.56 }, { 1.22, -4, 0, 0, -0.06 }, { 1.4, 4, 0, 0, 0.07 }, { 1.56, -2, 0, 0, -0.03 } },
			Head = { { 0.42, -12 }, { 0.72, 14 }, { 0.92, -14 }, { 1.22, -10 }, { 1.6, 8 } },
			Ear = { { 0.42, 10, 0, -14 }, { 0.72, 26, 0, -10 }, { 1.0, -20, 0, 12 }, { 1.24, 14, 0, -10 } },
			LegH = { { 0.42, 0 }, { 0.68, -34 }, { 0.78, -20 }, { 0.92, 44 }, { 1.04, 38 }, { 1.2, 0 } },
			ShinH = { { 0.42, 0 }, { 0.68, 30 }, { 0.78, -30 }, { 0.92, 34 }, { 1.04, 20 }, { 1.2, 0 } },
			LegF = { { 0.42, 18 }, { 0.7, -48 }, { 0.92, -36 }, { 1.22, 20 }, { 1.6, 8 } },
			Scarf = { { 0.42, -6 }, { 0.72, 40 }, { 0.92, 10 }, { 1.12, -50 }, { 1.4, 14 } },
			Tail = { { 0.42, -12 }, { 0.75, 24 }, { 1.24, -16 } },
		},
		Fx = {
			{ 0.12, "orbit", "Feet", { Shape = "wisp", Color = { MINT, WHITE }, N = 6, For = 0.95, Reach = 0.55, Turns = 2.4, Rise = 0.75, Size = 0.22 } },
			{ 0.46, "ring", "Feet", { Shape = "wisp", Color = { WHITE, MINT }, Reach = 0.9, N = 20, Life = 0.5, Size = 0.16 } },
			{ 0.6, "flare", "AntlerL", { For = 0.7 } },
			{ 0.9, "burst", "Foot", { Shape = "wisp", Color = { WHITE, MINT }, N = 14, Speed = 1.9, Size = 0.2, Cone = 50, Life = 0.45 } },
			{ 0.92, "burst", "Antler", { Shape = "spark", Color = { WHITE, PINK }, N = 14, Speed = 0.9, Size = 0.07, Fall = 0.8, Life = 0.7 } },
			{ 1.22, "ring", "Feet", { Color = { WHITE, MINT }, Reach = 1.25, N = 24 } },
		},
		Sound = { { 0.44, "StormGust", 0.67 }, { 0.9, "Whack", 0.24 }, { 1.22, "PawStep", 0.71 } },
	},
	CloudPuppy = { -- lifts a paw with its head low, slams it down and howls: small thunderclouds roll out of its mane
		Time = 2.5,
		Pose = {
			Body = { { 0.36, -4, 0, 0, -0.04 }, { 0.6, -3, 0, 0, -0.03 }, { 0.82, 8 }, { 1.8, 7 } },
			Head = { { 0.36, -18 }, { 0.6, -20 }, { 0.82, 34, 0, 0, 0.03 }, { 1.3, 38, 7, 0, 0.03 }, { 1.8, 34, -5, 0, 0.03 } },
			Jaw = { { 0.6, 0 }, { 0.84, 20 }, { 1.8, 18 } },
			Ear = { { 0.36, 8 }, { 0.84, -24 }, { 1.8, -22 } },
			LegFL = { { 0.1, 0 }, { 0.36, 40 }, { 0.52, 42 }, { 0.64, 0 } },
			ShinFL = { { 0.1, 0 }, { 0.36, -52 }, { 0.52, -54 }, { 0.64, 0 } },
			Mane = { { 0.36, -3, 0, 0, 0.02 }, { 0.84, 5, 0, 0, 0.045 }, { 1.8, 4, 0, 0, 0.03 } },
			Tail = { { 0.36, 12 }, { 0.84, -16, 10 }, { 1.3, -14, -10 }, { 1.8, -12, 8 } },
		},
		Shake = { { 0.84, 1.75, "Mane", 3, 9 }, { 0.66, 1.4, "Bell", 9, 7 } },
		Fx = {
			{ 0.64, "ring", "Paw", { Color = { WHITE, ICE }, Reach = 0.8, N = 20, Life = 0.5 } },
			{ 0.7, "flare", "ManeTop", { For = 0.9 } },
			{ 0.82, "burst", "Mane", { Shape = "smoke", Color = { WHITE, STORM }, N = 12, Speed = 0.8, Size = 0.32, Grow = 1.7, Life = 1.2 } },
			{ 0.84, "burst", "ManeTop", { Shape = "smoke", Color = { WHITE, STORM }, N = 6, Speed = 0.7, Size = 0.34, Grow = 1.7, Life = 1.2 } },
			{ 0.88, "ring", "Mouth", { Color = { WHITE, ICE }, Reach = 0.8, N = 16, Life = 0.5, Up = true } },
			{ 1.0, "burst", "Mane", { Shape = "bolt", Color = { WHITE, ICE }, N = 7, Speed = 0.8, Size = 0.28, Grow = 1.1, Life = 0.3 } },
			{ 1.2, "burst", "ManeTop", { Shape = "bolt", Color = { WHITE, ICE }, N = 4, Speed = 0.7, Size = 0.28, Grow = 1.1, Life = 0.3 } },
		},
		Sound = { { 0.64, "BodyThud", 0.54 }, { 0.82, "VoiceHowl", 0.50, 1.3 }, { 1, "CloudCrackle", 0.47 } },
	},
	GoldenRobin = { -- shuts its wings round itself, rises in one fast spin and bursts open in a ring of gold blades
		Time = 2.2,
		Pose = {
			Body = { { 0.3, -7, 0, 0, -0.05 }, { 0.92, 4, 720, 0, 0.3 }, { 0.921, 4, 0, 0, 0.3 }, { 1.05, 12, 0, 0, 0.32 }, { 1.4, 8, 0, 0, 0.26 }, { 1.7, -4, 0, 0, -0.03 } },
			Head = { { 0.3, -20 }, { 0.9, -12 }, { 1.03, 18 }, { 1.45, 12 } },
			Jaw = { { 0.9, 0 }, { 1.05, 20 }, { 1.45, 16 } },
			Wing = { { 0.3, 0, 24, -98 }, { 0.9, 0, 28, -102 }, { 1.03, 0, -8, 26 }, { 1.2, 0, 4, -12 }, { 1.45, 0, 0, 16 }, { 1.7, 0, 6, -8 } },
			Blades = { { 0.3, 0, 0, 0, 0, -0.03 }, { 0.92, 0 }, { 1.05, 0, 0, 10, 0.06 }, { 1.5, 0, 0, 4, 0.02 } },
			Leg = { { 0.4, 0 }, { 0.7, -20 }, { 1.05, 34 }, { 1.4, 26 }, { 1.62, 0 } },
			Tail = { { 0.3, 14 }, { 0.92, 24 }, { 1.05, -18 }, { 1.5, -8 } },
		},
		Shake = { { 1.05, 1.4, "Wing", 3, 10 } },
		Fx = {
			{ 0.32, "orbit", "Tail", { Shape = "spark", Color = { EMBER, AMBER }, N = 7, For = 0.7, Reach = 0.5, Turns = 2.6, Rise = 0.7, Size = 0.1 } },
			{ 0.95, "flare", "Chest", { For = 0.8, Color = CREAM } },
			{ 1.02, "ring", "Chest", { Shape = "feather", Color = { CREAM, AMBER }, Reach = 1.3, N = 24, Size = 0.17, Life = 0.6 } },
			{ 1.02, "burst", "Tip", { Shape = "ember", Color = { AMBER, EMBER }, N = 16, Speed = 1.3, Size = 0.08, Fall = 0.7, Life = 0.9 } },
			{ 1.04, "burst", "Chest", { Shape = "star", Color = { CREAM, EMBER }, N = 12, Speed = 1.4, Size = 0.09, Life = 0.6 } },
			{ 1.68, "burst", "Feet", { Shape = "dust", Color = CREAM, N = 6, Speed = 0.7, Size = 0.14, Grow = 1.4, Life = 0.5 } },
		},
		Sound = { { 0.32, "Whirl", 0.43 }, { 0.98, "WingUnfurl", 0.54 }, { 1.04, "PhoenixChirp", 0.60 } },
	},
	BalloonPiglet = { -- draws a huge breath, floats up under its sacs with hanging legs, lets the gas go and comes down like an anvil
		Time = 2.6,
		Pose = {
			Body = { { 0.4, 7, 0, 0, 0.02 }, { 0.95, 4, 0, 0, 0.4 }, { 1.08, -8, 0, 0, 0.42 }, { 1.22, -9, 0, 0, -0.07 }, { 1.42, 4, 0, 0, 0.03 }, { 1.7, 0, 0, 0, -0.02 } },
			Head = { { 0.4, 18 }, { 0.95, 8 }, { 1.22, -12 }, { 1.5, 14 }, { 2.0, 8 } },
			Jaw = { { 0.1, 0 }, { 0.3, 24 }, { 0.6, 20 }, { 0.8, 0 }, { 1.3, 0 }, { 1.5, 18 }, { 2.0, 14 } },
			Wing = { { 0.4, 0, 8, 18 }, { 0.95, 0, 0, 34 }, { 1.22, 0, 14, -26 }, { 1.6, 0, 0, 10 } },
			Balloons = { { 0.4, 0, 0, 0, 0.03 }, { 0.95, -4, 0, 0, 0.06 }, { 1.22, 8, 0, 0, -0.03 }, { 1.5, -4, 0, 0, 0.02 } },
			Anchor = { { 0.4, 0 }, { 0.95, 14 }, { 1.2, -40, 0, 0, 0.04 }, { 1.45, 26 }, { 1.8, -12 } },
			LegF = { { 0.45, 0 }, { 0.9, -14 }, { 1.08, 22 }, { 1.22, 0 } },
			LegH = { { 0.45, 0 }, { 0.9, 12 }, { 1.08, -10 }, { 1.22, 0 } },
		},
		Shake = { { 0.45, 1.0, "Balloons", 2, 7 } },
		Fx = {
			{ 0.15, "flare", "Mouth", { For = 0.8 } },
			{ 0.5, "burst", "Sac1", { Shape = "bubble", Color = { WHITE, AIR }, N = 8, Speed = 0.6, Size = 0.12, Fall = -0.4, Life = 0.9 } },
			{ 1.06, "burst", "Sac2", { Shape = "smoke", Color = { WHITE, AIR }, N = 7, Speed = 0.9, Size = 0.18, Grow = 1.8, Life = 0.6 } },
			{ 1.22, "ring", "Feet", { Color = { AIR, BLUE }, Reach = 1.5, N = 32, Size = 0.17, Life = 0.7 } },
			{ 1.22, "burst", "Feet", { Shape = "block", Color = { WHITE, AIR }, N = 12, Speed = 1.3, Size = 0.11, Fall = 1.8, Life = 0.7 } },
			{ 1.22, "quake", "Feet", { Strong = 0.4 } },
		},
		Sound = { { 0.1, "BreathIn", 0.37 }, { 1.02, "Pfff", 0.53 }, { 1.22, "BodyThud", 0.95 } },
	},
	SunrisePeacock = { -- folds its fan shut, snaps it open from the middle outward, and every eye sends out a ray; then the snake's head strikes
		Time = 2.7,
		Pose = {
			Body = { { 0.36, -5, 0, 0, -0.05 }, { 0.72, 9 }, { 1.4, 8 }, { 1.62, -6, 0, 0, 0, 0.05 }, { 1.95, -3 } },
			Neck = { { 0.36, -14 }, { 0.72, 14 }, { 1.4, 18 }, { 1.62, -26 }, { 1.95, -14 } },
			Head = { { 0.36, -12 }, { 0.72, -8 }, { 1.4, -14 }, { 1.62, 22 }, { 1.95, 12 } },
			Jaw = { { 1.45, 0 }, { 1.62, 24 }, { 1.95, 18 } },
			Fin = { { 0.36, 0, 0, 58 }, { 0.5, 0, 0, 60 }, { 0.72, 0, 6, -10 }, { 0.9, 0, 2, 4 }, { 1.5, 0, 4, 0 }, { 1.64, 0, 10, -5 } },
			Wing = { { 0.36, 0, 0, -6 }, { 0.72, 0, 10, 40 }, { 1.4, 0, 8, 34 }, { 1.64, 0, 0, 12 } },
			Suns = { { 0.36, 0, 0, 0, -0.02 }, { 0.72, 0, 0, 0, 0.07 }, { 1.5, 0, 0, 0, 0.06 } },
			Tail = { { 0.36, -8 }, { 0.72, 6 }, { 1.5, 4 } },
		},
		Shake = { { 0.76, 1.4, "Fin", 2, 12 } },
		Fx = {
			{ 0.66, "flare", "EyeTop", { For = 1.1 } },
			{ 0.74, "beam", "EyeTop", { Color = { DAWN, CORAL }, For = 0.8, Long = 1.2, Wide = 0.09 } },
			{ 0.82, "beam", "Eye1", { Color = { DAWN, CORAL }, For = 0.75, Long = 1.15, Wide = 0.08 } },
			{ 0.9, "beam", "Eye2", { Color = { DAWN, CORAL }, For = 0.7, Long = 1.1, Wide = 0.08 } },
			{ 0.98, "beam", "Eye3", { Color = { DAWN, CORAL }, For = 0.65, Long = 1.05, Wide = 0.07 } },
			{ 0.76, "burst", "Eye2", { Shape = "twinkle", Color = { CREAM, DAWN }, N = 20, Speed = 0.8, Size = 0.09, Fall = 0.3, Life = 1.2 } },
			{ 1.62, "breath", "Mouth", { Shape = "spark", Color = { WHITE, AIR }, For = 0.3, N = 50, Size = 0.08, Grow = 0.4, Long = 0.9, Cone = 16 } },
		},
		Sound = { { 0.62, "WingUnfurl", 0.96 }, { 0.76, "GlideShimmer", 0.64 }, { 1.6, "WhipPan", 0.56 } },
	},
	ZephyrDragonfly = { -- darts to one side and to the other, each time leaving green light behind, and stabs the lance over its own head
		Time = 2.4,
		Pose = {
			Body = { { 0.2, 4, 0, 0, 0.03, -0.04 }, { 0.42, -6, 14, 26, 0.1, 0.04, 0.42 }, { 0.72, -6, -14, -26, 0.12, 0.04, -0.42 }, { 0.98, 10, 0, 0, 0.14, -0.04 }, { 1.2, -14, 0, 0, 0.06, 0.1 }, { 1.55, 2, 0, 0, 0.04 } },
			Neck = { { 0.42, 0, -14 }, { 0.72, 0, 14 }, { 0.98, 14 }, { 1.2, -14 }, { 1.6, -6 } },
			Head = { { 0.42, 4, -12 }, { 0.72, 4, 12 }, { 0.98, -6 }, { 1.2, 10 }, { 1.6, 6 } },
			Jaw = { { 0.98, 0 }, { 1.18, 22 }, { 1.65, 16 } },
			Wing = { { 0.2, 0, -10, 14 }, { 0.42, 0, 14, -16 }, { 0.57, 0, -8, 14 }, { 0.72, 0, 14, -16 }, { 0.98, 0, -10, 18 }, { 1.2, 0, 10, -48 }, { 1.6, 0, 0, 6 } },
			Wing2 = { { 0.2, 0, 8, -12 }, { 0.42, 0, -12, 14 }, { 0.57, 0, 8, -12 }, { 0.72, 0, -12, 14 }, { 0.98, 0, 8, -10 }, { 1.2, 0, -14, -24 }, { 1.6, 0, 0, -4 } },
			LegF = { { 0.9, 0 }, { 1.12, 34 }, { 1.5, 14 } },
			Tail = { { 0.42, 6, 16 }, { 0.7, 6, -16 }, { 0.85, 8 }, { 1.02, -28 }, { 1.22, -32 }, { 1.6, -8 } },
		},
		Shake = { { 0.2, 1.0, "Wing", 5, 14 }, { 0.2, 1.0, "Wing2", 5, 13 } },
		Fx = {
			{ 0.36, "burst", "Wing", { Shape = "streak", Color = { WHITE, JADE }, N = 16, Speed = 0.9, Size = 0.2, Cone = 70, Life = 0.4 } },
			{ 0.66, "burst", "Wing2", { Shape = "streak", Color = { WHITE, JADE }, N = 16, Speed = 0.9, Size = 0.2, Cone = 70, Life = 0.4 } },
			{ 0.8, "flare", "TailTip", { For = 0.8 } },
			{ 1.2, "burst", "TailTip", { Shape = "shard", Color = { LEMON, JADE }, N = 18, Speed = 1.8, Size = 0.12, Fall = 0.5, Life = 0.7 } },
			{ 1.2, "burst", "TailTip", { Shape = "star", Color = { WHITE, LEMON }, N = 6, Speed = 0.5, Size = 0.26, Life = 0.35 } },
			{ 1.24, "ring", "Mouth", { Color = { LEMON, JADE }, Reach = 0.8, N = 18, Life = 0.45, Up = true } },
		},
		Sound = { { 0.36, "WhipPan", 0.89 }, { 0.66, "WhipPan", 0.89 }, { 1.18, "SwordTouch", 0.59 } },
	},
}
