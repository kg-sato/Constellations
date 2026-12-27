--!strict
-- Signature moves of section 10, Event Horizon (docs/CREATURE_MOVES.md)
-- No full turns: Reduced Motion plays a third of every angle, so each part has to come back the way it went.
local rgb = Color3.fromRGB
local WHITE, CREAM, STAR, SUN = rgb(255, 255, 255), rgb(255, 244, 214), rgb(255, 226, 110), rgb(255, 236, 160)
local GOLD, ORANGE, EMBER = rgb(255, 194, 66), rgb(255, 170, 50), rgb(238, 98, 46)
local ABYSS, PLUM, SLATE = rgb(44, 20, 40), rgb(122, 60, 130), rgb(92, 90, 128)
local PINK, VIOLET, LILAC, NIGHT = rgb(255, 120, 210), rgb(138, 70, 255), rgb(214, 180, 255), rgb(44, 28, 80)
local SKY, BLUE = rgb(170, 236, 255), rgb(96, 220, 255)

-- one arm of the kraken: drawn in, flung out, sinking back. p, r = how much of its lift is pitch and how much is roll, by where it points
local function arm(p: number, r: number): { { number } }
	return { { 0.38, -15 * p, 0, -15 * r }, { 0.8, 26 * p, 0, 26 * r }, { 1.12, 22 * p, 0, 22 * r }, { 1.36, -7 * p, 0, -7 * r }, { 1.8, 4 * p, 0, 4 * r } }
end
-- one pair of the fox's tails: shut to one with the others, then open, each pair a little after the one inside it
local function tails(n: number): { { number } }
	local open = 0.56 + 0.09 * n
	return { { 0.42, -6, 0, 15 * n }, { open - 0.08, -7, 0, 15.5 * n }, { open + 0.12, 7, 0, -7 }, { open + 0.34, 2, 0, 3 }, { 1.6 + 0.05 * n, 7, 0, 7 }, { 1.92 + 0.05 * n, -3, 0, -3 } }
end

return {
	LureAngler = { -- every light on it goes out; in the dark it opens its gate, the star flares up, and it has bitten already
		Time = 2.3,
		Pose = {
			Body = { { 0.45, -3, 0, 0, 0, -0.05 }, { 0.8, -6, 0, 0, -0.02, -0.1 }, { 0.98, 9, 0, 0, 0.04, 0.15 }, { 1.12, -7, 0, 0, 0.02, 0.2 }, { 1.7, 3, 0, 0, 0, 0.05 } },
			Head = { { 0.8, -5 }, { 0.98, 17 }, { 1.12, -12 }, { 1.28, -6, 11 }, { 1.44, -5, -11 }, { 1.62, -2, 6 } },
			Jaw = { { 0.45, -14 }, { 0.8, -16 }, { 0.98, 22 }, { 1.1, -25 }, { 1.62, -20 } },
			Lure = { { 0.45, 7 }, { 0.82, 10 }, { 1.0, -24 }, { 1.26, 15 }, { 1.55, -8 }, { 1.85, 4 } },
			Anchor = { { 0.82, -8 }, { 1.0, -28 }, { 1.2, 30 }, { 1.45, -18 }, { 1.75, 9 } },
			Fin = { { 0.45, 0, 10, 14 }, { 0.8, 0, 16, 22 }, { 0.98, 0, -26, -18 }, { 1.3, 0, 8, 12 }, { 1.7, 0, -4, -5 } },
			Tail = { { 0.45, 0, 12 }, { 0.8, 0, -18 }, { 0.98, 0, 22 }, { 1.28, 0, -16 }, { 1.44, 0, 14 }, { 1.8, 0, -5 } },
		},
		Fx = {
			{ 0.08, "flare", "Lure", { For = 0.8, Color = ABYSS } },
			{ 0.92, "flare", "Lure", { For = 0.8 } },
			{ 0.94, "burst", "Lure", { Shape = "star", Color = { WHITE, STAR }, N = 14, Speed = 1.4, Size = 0.1, Life = 0.6 } },
			{ 1.1, "ring", "Mouth", { Color = { CREAM, STAR, PLUM }, Reach = 0.7, N = 16, Life = 0.4, Size = 0.1, Up = true } },
			{ 1.1, "burst", "Mouth", { Shape = "block", Color = { STAR, PLUM }, N = 16, Speed = 1.3, Size = 0.09, Fall = 1.3, Life = 0.8 } },
			{ 1.1, "quake", "Feet", { Strong = 0.35 } },
			{ 1.15, "breath", "Mouth", { Shape = "bubble", Color = { CREAM, STAR }, For = 0.5, N = 26, Size = 0.06, Grow = 1.4, Long = 0.5, Cone = 40, Tilt = 60, Life = 0.9 } },
		},
		Sound = { { 0.3, "BreathIn", 0.58 }, { 1.08, "TeethClack", 0.62 }, { 1.12, "ChainRattle", 0.24 } },
	},
	GravitonHippo = { -- the slabs sink onto its back; it throws its maw open and everything rises; the jaws clap shut and everything falls
		Time = 2.3,
		Pose = {
			Body = { { 0.34, -6, 0, 0, -0.05 }, { 0.68, 11 }, { 1.05, 13 }, { 1.24, -11, 0, 0, -0.05 }, { 1.7, 3 } },
			Head = { { 0.34, -16 }, { 0.68, 15 }, { 1.05, 18 }, { 1.24, -13 }, { 1.45, -5, 8 }, { 1.65, -4, -8 }, { 1.85, -1, 4 } },
			Jaw = { { 0.34, -34 }, { 0.68, 14 }, { 1.08, 16 }, { 1.22, -46 }, { 1.75, -36 } },
			Stone1 = { { 0.34, 0, 0, 0, -0.05 }, { 0.72, 6, 8, 0, 0.17 }, { 1.05, 8, 14, 0, 0.2 }, { 1.26, -4, 0, 0, -0.06 }, { 1.5, 0, 0, 0, 0.02 } },
			Stone2 = { { 0.38, 0, 0, 0, -0.05 }, { 0.78, 0, -8, 6, 0.2 }, { 1.07, 0, -14, 9, 0.24 }, { 1.28, 0, 0, -3, -0.06 }, { 1.54, 0, 0, 0, 0.02 } },
			Stone3 = { { 0.42, 0, 0, 0, -0.04 }, { 0.84, -7, 8, 0, 0.15 }, { 1.09, -9, 14, 0, 0.19 }, { 1.3, 3, 0, 0, -0.05 }, { 1.58, 0, 0, 0, 0.02 } },
			Ear = { { 0.34, 0, 0, -18 }, { 0.7, 0, 0, 20 }, { 1.24, 0, 0, -22 }, { 1.6, 0, 0, 8 } },
			Tail = { { 0.34, 14 }, { 0.7, -34 }, { 1.24, 18 }, { 1.6, -8 } },
		},
		Fx = {
			{ 0.62, "breath", "FootF", { Shape = "block", Color = { ORANGE, SLATE }, For = 0.5, N = 34, Size = 0.07, Grow = 0.5, Long = 1.1, Cone = 12, Tilt = 90, Life = 0.8 } },
			{ 0.62, "breath", "FootH", { Shape = "block", Color = { ORANGE, SLATE }, For = 0.5, N = 30, Size = 0.06, Grow = 0.5, Long = 1, Cone = 12, Tilt = 90, Life = 0.8 } },
			{ 0.66, "flare", "Mouth", { For = 0.9, Color = CREAM } },
			{ 1.23, "ring", "Feet", { Shape = "block", Color = { ORANGE, SLATE }, Reach = 1.3, N = 24, Size = 0.1 } },
			{ 1.23, "burst", "Feet", { Shape = "dust", Color = SLATE, N = 10, Speed = 1, Size = 0.18, Grow = 1.4, Life = 0.7 } },
			{ 1.23, "quake", "Feet", { Strong = 0.5 } },
		},
		Sound = { { 0.6, "StoneRise", 0.21 }, { 1.21, "TeethClack", 0.35 }, { 1.24, "HitCrater", 0.35 } },
	},
	VortexOctopus = { -- winds itself up with its arms drawn in, whirls round with all arms flung out, stops, and holds the planet out to you
		Time = 2.4,
		Pose = {
			Body = { { 0.38, 4, 34, 0, -0.05 }, { 0.8, 0, -46, 5, 0.04 }, { 1.06, 0, -62, 4, 0.06 }, { 1.34, -9, 6, 0, 0.01, 0.1 }, { 1.8, -3, 0, 0, 0, 0.03 } },
			Head = { { 0.38, -9, 12 }, { 0.8, 7, -14 }, { 1.06, 6, -10 }, { 1.34, 12, 4 }, { 1.8, 7 } },
			Jaw = { { 1.18, 0 }, { 1.34, 24 }, { 1.85, 20 } },
			Tentacle1 = { { 0.38, -8, 0, 10 }, { 0.8, 6, 12, -20 }, { 1.06, 6, 14, -18 }, { 1.34, -24, 6 }, { 1.8, -16, 4 } },
			Tentacle2 = arm(-0.62, -0.79),
			Tentacle3 = arm(-1, 0),
			Tentacle4 = arm(-0.67, 0.74),
			Tentacle5 = arm(0.14, 0.99),
			Tentacle6 = arm(0.85, 0.53),
			Tentacle7 = arm(0.99, -0.14),
			Tentacle8 = { { 0.38, -8, 0, -10 }, { 0.8, 6, -12, 20 }, { 1.06, 6, -14, 18 }, { 1.34, 14, 10, 12 }, { 1.8, 8, 6, 6 } },
			Feel = { { 0.38, -10 }, { 0.8, 12, 0, 24 }, { 1.34, 20, 0, 8 }, { 1.8, 6 } },
			Whirl = { { 0.38, 0, -40 }, { 1.06, 0, 110 }, { 1.5, 0, 60 } },
		},
		Fx = {
			{ 0.4, "orbit", "Vortex", { Shape = "bubble", Color = { PINK, STAR }, N = 8, For = 1.05, Reach = 0.75, Turns = 1.5, Rise = 0.55, Size = 0.09 } },
			{ 0.66, "ring", "Feet", { Color = { SUN, PINK }, Reach = 1.5, N = 26, Life = 0.7 } },
			{ 0.8, "burst", "Tip3", { Shape = "bubble", Color = { PINK, LILAC }, N = 9, Speed = 1.2, Size = 0.08, Fall = 1.1, Life = 0.9 } },
			{ 0.8, "burst", "Tip6", { Shape = "bubble", Color = { PINK, LILAC }, N = 9, Speed = 1.2, Size = 0.08, Fall = 1.1, Life = 0.9 } },
			{ 1.32, "ring", "Planet", { Color = { WHITE, STAR }, Reach = 0.7, N = 18, Life = 0.5, Size = 0.09, Up = true } },
			{ 1.32, "flare", "Planet", { For = 0.8 } },
			{ 1.32, "quake", "Feet", { Strong = 0.3 } },
		},
		Sound = { { 0.45, "Whirl", 0.69 }, { 0.68, "WaterSplash", 0.49 }, { 1.3, "BubbleRise", 0.21 } },
	},
	SingularitySerpent = { -- the ring rolls in its own plane, the head comes round and bites the tail: shut, and the hole answers
		Time = 2.4,
		Pose = {
			Body = { { 0.36, 0, 0, 16 }, { 0.8, 0, 0, -26, 0.03 }, { 1.0, -4, 0, -30, 0.03 }, { 1.45, 0, 0, -10, 0.02 }, { 1.62, 8, 0, 5, 0.03 }, { 2.0, 4 } },
			Head = { { 0.36, 10, 14 }, { 0.8, 12, -12 }, { 1.0, -24, -36, -10 }, { 1.42, -22, -34, -10 }, { 1.62, 18, 4 }, { 2.0, 14 } },
			Jaw = { { 0.6, 0 }, { 0.86, 22 }, { 1.0, -20 }, { 1.42, -20 }, { 1.6, 20 }, { 2.0, 18 } },
			Tail = { { 0.36, 0, 5 }, { 0.8, 0, -4, 4 }, { 1.0, 3, -7, 6 }, { 1.42, 3, -7, 6 }, { 1.66, -4, 7, -3 }, { 2.0, 0, -2 } },
			Hole = { { 0.8, 0, 0, 0, -0.01 }, { 1.02, 0, 0, 0, 0.02 }, { 1.2, 0, 0, 0, -0.01 } },
			Disc = { { 0.36, 8 }, { 0.8, -10, 0, 8 }, { 1.02, 20, 0, -14 }, { 1.5, -8, 0, 6 } },
		},
		Shake = { { 1.62, 2.0, "Head", 3, 10 } },
		Fx = {
			{ 0.3, "flare", "TailTip", { For = 0.7, Color = SUN } },
			{ 0.34, "orbit", "Hole", { Shape = "star", Color = { LILAC, GOLD }, N = 6, For = 0.75, Reach = 0.32, Turns = 1.3, Size = 0.09 } },
			{ 1.0, "ring", "Hole", { Color = { WHITE, LILAC, VIOLET }, Reach = 1.15, N = 30, Size = 0.13, Up = true } },
			{ 1.0, "burst", "TailTip", { Shape = "spark", Color = { SUN, GOLD }, N = 16, Speed = 1.1, Size = 0.07, Fall = 0.9, Life = 0.7 } },
			{ 1.02, "flare", "Hole", { For = 0.6 } },
			{ 1.02, "quake", "Feet", { Strong = 0.4 } },
			{ 1.6, "burst", "Mouth", { Shape = "nebula", Color = { LILAC, VIOLET }, N = 7, Speed = 0.8, Size = 0.22, Grow = 1.7, Life = 0.8 } },
		},
		Sound = { { 0.3, "ClampLock", 0.14 }, { 0.99, "HitMagic", 0.21 }, { 1.58, "VoiceGrowl", 0.65, 0.85 } },
	},
	UmbraRaven = { -- shuts the cloak, sinks into his own shadow, and stands there with his wings wide open, larger than before
		Time = 2.4,
		Pose = {
			Body = { { 0.4, -14, 0, 0, -0.06 }, { 0.8, -17, 0, 0, -0.1 }, { 1.0, 13, 0, 0, 0.14 }, { 1.22, 15, 0, 0, 0.1 }, { 1.46, 9 }, { 1.85, 7 } },
			Head = { { 0.4, -20 }, { 0.8, -26 }, { 1.0, -2 }, { 1.46, 3, 8 }, { 1.85, 3, -6 } },
			Jaw = { { 0.4, -10 }, { 0.85, -12 }, { 1.02, 20 }, { 1.85, 18 } },
			Wing = { { 0.4, 0, 26, -10 }, { 0.8, 0, 34, -14 }, { 1.0, 6, -26, 34 }, { 1.22, 5, -24, 32 }, { 1.46, 4, -14, 28 }, { 1.85, 2, -8, 26 } },
			Halo = { { 0.4, 0, 0, 0, 0.02 }, { 0.8, 0, 0, 0, 0.05 }, { 1.02, 0, 0, 12, 0.04 }, { 1.5, 0, 0, -8, 0.02 }, { 1.9, 0, 0, 3 } },
			Tail = { { 0.4, 12 }, { 0.8, 16 }, { 1.0, -26 }, { 1.46, -16 } },
			Leg = { { 0.82, 0 }, { 1.0, -16 }, { 1.22, -10 }, { 1.44, 0 } },
		},
		Fx = {
			{ 0.32, "burst", "Feet", { Shape = "smoke", Color = { VIOLET, NIGHT }, N = 14, Speed = 0.55, Size = 0.26, Grow = 1.6, Life = 0.8 } },
			{ 0.98, "burst", "Wing", { Shape = "feather", Color = { LILAC, VIOLET, NIGHT }, N = 24, Speed = 1.3, Size = 0.13, Fall = 0.45, Life = 1.3 } },
			{ 0.98, "burst", "Heart", { Shape = "nebula", Color = { VIOLET, NIGHT }, N = 5, Speed = 1.1, Size = 0.22, Grow = 1.4, Life = 0.9 } },
			{ 0.98, "ring", "Feet", { Color = { LILAC, VIOLET, NIGHT }, Reach = 1.3, N = 26 } },
			{ 1.02, "burst", "Eye", { Shape = "twinkle", Color = { WHITE, LILAC }, N = 3, Speed = 0.05, Size = 0.42, Grow = 0.3, Life = 0.5 } },
			{ 1.02, "flare", "Eye", { For = 0.8 } },
		},
		Sound = { { 0.36, "ShadowStep", 0.33 }, { 0.96, "WingUnfurl", 0.54 }, { 1.06, "RavenCaw", 0.60 } },
	},
	QuasarPangolin = { -- crosses its claws and curls up under its scales, trembling with light; springs open, and the quasar fires up and down
		Time = 2.3,
		Pose = {
			Body = { { 0.3, -9, 0, 0, -0.04 }, { 0.62, -16, 0, 0, -0.08 }, { 0.92, -16, 0, 0, -0.08 }, { 1.08, 14, 0, 0, 0.02 }, { 1.65, 9 } },
			Head = { { 0.3, -12 }, { 0.62, -23 }, { 0.92, -25 }, { 1.08, 20 }, { 1.65, 14 } },
			Jaw = { { 0.3, -16 }, { 0.95, -18 }, { 1.1, 18 }, { 1.65, 14 } },
			Arm = { { 0.3, 16, 20, -8 }, { 0.62, 24, 34, -14 }, { 0.92, 24, 34, -14 }, { 1.08, 20, -34, 44 }, { 1.65, 14, -24, 32 } },
			Fore = { { 0.3, 20, 24 }, { 0.62, 34, 40 }, { 0.92, 34, 40 }, { 1.08, 24, -16, 10 }, { 1.65, 16, -10, 6 } },
			Tail = { { 0.3, -10 }, { 0.62, -21 }, { 0.92, -22 }, { 1.08, 10 }, { 1.4, -8 }, { 1.75, 3 } },
			Pearls = { { 0.62, -10 }, { 1.08, 22 }, { 1.4, -10 }, { 1.7, 5 } },
		},
		Shake = { { 0.5, 1.0, "Body", 3, 13 } },
		Fx = {
			{ 0.36, "flare", "Heart", { For = 0.65 } },
			{ 0.72, "ring", "Heart", { Color = { SKY, BLUE }, Reach = 0.9, N = 18, Life = 0.4, Size = 0.09 } },
			{ 1.06, "beam", "Quasar", { Color = BLUE, For = 0.7, Long = 1.5, Wide = 0.12, Tilt = 90 } },
			{ 1.06, "beam", "Quasar", { Color = BLUE, For = 0.7, Long = 1, Wide = 0.12, Tilt = -90 } },
			{ 1.06, "burst", "Quasar", { Shape = "star", Color = { WHITE, BLUE }, N = 20, Speed = 1.6, Size = 0.09, Life = 0.9 } },
			{ 1.06, "burst", "Claw", { Shape = "spark", Color = { WHITE, SKY }, N = 14, Speed = 1.1, Size = 0.07, Fall = 0.8, Life = 0.6 } },
			{ 1.06, "quake", "Feet", { Strong = 0.35 } },
		},
		Sound = { { 0.32, "Charge", 0.20 }, { 0.62, "ClampLock", 0.22 }, { 1.05, "HitMagic", 0.37 } },
	},
	SpiralNautilus = { -- draws into its shell, the shell rocks back on its jet, and it shoots out with every arm spread and both blades first
		Time = 2.4,
		Pose = {
			Body = { { 0.4, 9, 0, 0, 0.02, -0.05 }, { 0.78, 24, 0, 0, 0.05, -0.13 }, { 1.02, -9, 0, 0, 0.03, 0.18 }, { 1.45, -4, 0, 0, 0.02, 0.12 }, { 1.85, 3, 0, 0, 0, 0.02 } },
			Head = { { 0.4, -8, 0, 0, 0.02, -0.1 }, { 0.78, -10, 0, 0, 0.02, -0.13 }, { 1.02, 9, 0, 0, 0, 0.03 }, { 1.45, 6 } },
			Jaw = { { 0.4, -12 }, { 0.85, -12 }, { 1.02, 24 }, { 1.5, 18 } },
			Tentacle1 = { { 0.4, 0, -26, 0 }, { 0.8, 0, -32, 0 }, { 1.02, 0, 24, 18 }, { 1.5, 0, 10, 8 } },
			Tentacle2 = { { 0.4, 12, -14 }, { 0.8, 16, -18 }, { 1.02, -10, 16, 10 }, { 1.5, -4, 6, 4 } },
			Tentacle3 = { { 0.4, 22 }, { 0.8, 28 }, { 1.02, -20 }, { 1.5, -8 } },
			Tentacle4 = { { 0.4, 12, 14 }, { 0.8, 16, 18 }, { 1.02, -10, -16, -10 }, { 1.5, -4, -6, -4 } },
			Tentacle5 = { { 0.4, 0, 26, 0 }, { 0.8, 0, 32, 0 }, { 1.02, 0, -24, -18 }, { 1.5, 0, -10, -8 } },
			Tentacle6 = { { 0.4, 14, 10 }, { 0.8, 30, 16 }, { 1.02, -12, -14 }, { 1.24, 16, 8 }, { 1.6, -4, -4 } },
			Tentacle7 = { { 0.4, 14, -10 }, { 0.88, 32, -16 }, { 1.12, -12, 14 }, { 1.34, 16, -8 }, { 1.7, -4, 4 } },
		},
		Fx = {
			{ 0.3, "flare", "Rim", { For = 0.8 } },
			{ 0.6, "burst", "Hub", { Shape = "star", Color = { WHITE, STAR }, N = 14, Speed = 0.9, Size = 0.08, Life = 0.8 } },
			{ 0.84, "breath", "Jet", { Shape = "bubble", Color = { CREAM, EMBER }, For = 0.35, N = 50, Size = 0.1, Grow = 1.6, Long = 1, Cone = 14, Tilt = -160 } },
			{ 1.0, "ring", "Rim", { Color = { WHITE, GOLD }, Reach = 1, N = 26, Size = 0.12, Up = true } },
			{ 1.02, "burst", "Blade6", { Shape = "spark", Color = { SUN, EMBER }, N = 10, Speed = 1.1, Size = 0.07, Life = 0.5 } },
			{ 1.12, "burst", "Blade7", { Shape = "spark", Color = { SUN, EMBER }, N = 10, Speed = 1.1, Size = 0.07, Life = 0.5 } },
			{ 1.02, "quake", "Feet", { Strong = 0.35 } },
		},
		Sound = { { 0.34, "StoneTurn", 0.34 }, { 0.84, "BubbleRise", 0.21 }, { 1, "SwordTouch", 0.59 } },
	},
	VoidKitsune = { -- bows, nine tails shut to one; they burst open pair by pair, a fire on every tip, and its raised paw comes down
		Time = 2.6,
		Pose = {
			Body = { { 0.42, -9, 0, 0, -0.03 }, { 0.62, 6 }, { 1.0, 8 }, { 1.2, -8, 0, 0, -0.03 }, { 1.7, 3 } },
			Neck = { { 0.42, -16 }, { 0.66, 12 }, { 1.0, 14 }, { 1.2, -8 }, { 1.7, 4 } },
			Head = { { 0.42, -12 }, { 0.66, 8 }, { 1.0, 10 }, { 1.22, 2, 0, 16 }, { 1.75, 2, 0, 14 }, { 2.1, 0, 0, -4 } },
			Jaw = { { 0.42, -18 }, { 1.05, -16 }, { 1.22, 16 }, { 1.75, 12 } },
			LegFL = { { 0.6, 0 }, { 1.0, 16 }, { 1.2, -22 }, { 1.7, -18 } },
			ShinFL = { { 0.6, 0 }, { 1.0, -14 }, { 1.2, 26 }, { 1.7, 22 } },
			Ear = { { 0.42, 20, 0, -8 }, { 0.68, -5, 0, 5 }, { 1.2, 9 } },
			Bell = { { 0.42, 14 }, { 0.68, -16 }, { 1.2, 28 }, { 1.45, -20 }, { 1.75, 11 }, { 2.0, -5 } },
			Tail = { { 0.42, -8 }, { 0.5, -9 }, { 0.68, 8 }, { 0.9, 2 }, { 1.6, 7 }, { 1.92, -3 } },
			Tail1 = tails(1),
			Tail2 = tails(2),
			Tail3 = tails(3),
			Tail4 = tails(4),
		},
		Fx = {
			{ 0.54, "flare", "Tip5", { For = 0.8 } },
			{ 0.66, "burst", "Tip5", { Shape = "flame", Color = { WHITE, LILAC, VIOLET }, N = 8, Speed = 0.7, Size = 0.16, Life = 0.7 } },
			{ 1.0, "burst", "Tip1", { Shape = "flame", Color = { WHITE, LILAC, VIOLET }, N = 8, Speed = 0.7, Size = 0.16, Life = 0.7 } },
			{ 1.0, "burst", "Tip9", { Shape = "flame", Color = { WHITE, LILAC, VIOLET }, N = 8, Speed = 0.7, Size = 0.16, Life = 0.7 } },
			{ 1.0, "orbit", "Mouth", { Shape = "wisp", Color = { LILAC, VIOLET }, N = 8, For = 1.4, Reach = 0.72, Turns = 1.1, Size = 0.15 } },
			{ 1.2, "ring", "Feet", { Shape = "star", Color = { WHITE, LILAC, VIOLET }, Reach = 1.4, N = 26, Size = 0.1, Life = 0.7 } },
			{ 1.2, "burst", "Bell", { Shape = "spark", Color = { SUN, GOLD }, N = 10, Speed = 0.8, Size = 0.06, Fall = 0.6, Life = 0.7 } },
		},
		Sound = { { 0.55, "FlameCatch", 0.20 }, { 0.62, "SpiritCall", 0.64 }, { 1.2, "BellToll", 0.28 } },
	},
}
