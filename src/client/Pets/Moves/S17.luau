--!strict
-- Signature moves of the sold and the event creatures (docs/CREATURE_MOVES.md)
-- No full turns: Reduced Motion plays a third of every angle, so each part has to come back the way it went.
local rgb = Color3.fromRGB
local WHITE, PALE, SKY, BLUE = rgb(248, 254, 255), rgb(184, 234, 255), rgb(92, 192, 252), rgb(28, 112, 222)
local VIOLET, LILAC = rgb(140, 104, 255), rgb(226, 214, 255)
local GOLD, SUN = rgb(255, 204, 70), rgb(255, 238, 176)

return {
	AngelCapybara = { -- bows its head with its wings laid down, then opens them to their full width; the halo rises and warm light goes out
		Time = 2.7,
		Pose = {
			Body = { { 0.45, -5, 0, 0, -0.03 }, { 0.68, -5, 0, 0, -0.03 }, { 1.0, 7 }, { 1.95, 5 } },
			Head = { { 0.45, -18 }, { 0.68, -19 }, { 1.0, 13 }, { 1.95, 10 } },
			Wing = { { 0.45, 0, 14, -34 }, { 0.68, 0, 16, -38 }, { 1.0, 0, -8, 20 }, { 1.3, 0, -4, 12 }, { 1.95, 0, -5, 15 } },
			Halo = { { 0.45, 0, 0, 0, -0.02 }, { 0.68, 0, 0, 0, -0.02 }, { 1.02, 0, 70, 0, 0.06 }, { 1.95, 0, 95, 0, 0.05 }, { 2.4, 0, 20 } },
			Ear = { { 0.45, -14 }, { 1.0, 12 }, { 1.95, 8 } },
			Tail = { { 0.45, -10 }, { 1.0, 16 }, { 1.95, 10 } },
		},
		Fx = {
			{ 0.6, "flare", "Halo", { For = 1.3, Color = WHITE } },
			{ 0.98, "burst", "Halo", { Shape = "twinkle", Color = { WHITE, SUN }, N = 12, Speed = 0.9, Size = 0.12, Life = 0.9 } },
			{ 1.0, "ring", "Feet", { Color = { WHITE, SUN, GOLD }, Reach = 1.3, N = 26, Life = 0.8 } },
			{ 1.0, "burst", "Wing", { Shape = "feather", Color = { WHITE, SUN }, N = 16, Speed = 0.9, Size = 0.11, Grow = 0.8, Fall = 0.35, Life = 1.5 } },
			{ 1.05, "ring", "Heart", { Color = { WHITE, GOLD }, Reach = 0.7, N = 16, Life = 0.6, Size = 0.09, Up = true } },
			{ 1.1, "orbit", "Halo", { Shape = "star", Color = { SUN, GOLD }, N = 6, For = 1.3, Reach = 0.35, Turns = 0.8, Rise = 0.08, Size = 0.07 } },
		},
		Sound = { { 0.9, "WingUnfurl", 0.35 }, { 1.0, "ChoirHit", 0.25 }, { 1.05, "HarpGliss", 0.2 } },
	},
	FrostMammoth = { -- lifts its trunk, trumpets till its whole head trembles, and comes down on both feet; snow whirls round it
		Time = 2.6,
		Pose = {
			Body = { { 0.32, -4, 0, 0, -0.03 }, { 0.66, 12 }, { 1.05, 15 }, { 1.24, -5, 0, 0, -0.03 }, { 1.75, 2 } },
			Head = { { 0.32, -12 }, { 0.66, 16 }, { 1.05, 18 }, { 1.24, -6 }, { 1.75, 5 } },
			Trunk = { { 0.32, -14 }, { 0.66, -7 }, { 1.05, -9 }, { 1.4, -12 }, { 1.8, 3 } },
			Jaw = { { 0.45, 0 }, { 0.66, 20 }, { 1.1, 20 }, { 1.3, 0 } },
			Ear = { { 0.32, 0, 10 }, { 0.66, 0, -26 }, { 1.05, 0, -22 }, { 1.3, 0, 12 }, { 1.75, 0, -6 } },
			Wing = { { 0.32, 0, 12, -26 }, { 0.66, 0, -8, 24 }, { 1.05, 0, -6, 28 }, { 1.26, 0, 14, -22 }, { 1.75, 0, 2, 8 } },
			LegF = { { 0.6, 0 }, { 0.92, 34 }, { 1.08, 32 }, { 1.24, 0 } },
			ShinF = { { 0.6, 0 }, { 0.92, -44 }, { 1.08, -42 }, { 1.24, 0 } },
			Tail = { { 0.4, 10, 14 }, { 0.9, 26, -10 }, { 1.24, -8 }, { 1.7, 8, 8 } },
		},
		Shake = { { 0.66, 1.1, "Trunk", 2, 13 }, { 0.66, 1.1, "Head", 2, 13 } },
		Fx = {
			{ 0.64, "ring", "Trunk", { Color = { WHITE, PALE, SKY }, Reach = 0.75, N = 18, Life = 0.5, Up = true } },
			{ 0.66, "breath", "Trunk", { Shape = "snow", Color = { WHITE, PALE }, For = 0.45, N = 50, Size = 0.08, Grow = 1.3, Long = 1.1, Cone = 24, Life = 0.8 } },
			{ 0.8, "orbit", "Back", { Shape = "snow", Color = { WHITE, PALE }, N = 8, For = 1.5, Reach = 0.75, Turns = 1.3, Rise = -0.25, Size = 0.1 } },
			{ 1.24, "ring", "Feet", { Shape = "shard", Color = { WHITE, SKY, BLUE }, Reach = 1.25, N = 24, Size = 0.13, Life = 0.7 } },
			{ 1.24, "burst", "Feet", { Shape = "smoke", Color = { WHITE, PALE }, N = 9, Speed = 0.9, Size = 0.22, Grow = 1.5, Life = 0.7 } },
			{ 1.24, "quake", "Feet", { Strong = 0.45 } },
		},
		Sound = { { 0.62, "TrumpetCall", 0.4 }, { 1.23, "SnowBurst", 0.4 }, { 1.24, "BodyThud", 0.35 } },
	},
	SnowLeopard = { -- two silent steps that leave prints of violet frost, a crouch, and a leap with its wings open; it lands and looks back at you
		Time = 2.5,
		Pose = {
			Body = { { 0.2, -3, 0, 0, -0.05 }, { 0.52, -5, 0, 0, -0.06, 0.02 }, { 0.74, -7, 0, 0, -0.08, -0.05 }, { 0.92, 18, 0, 0, 0.16, 0.12 }, { 1.08, 0, 0, 0, 0.2, 0.2 }, { 1.24, -12, 0, 0, 0, 0.18 }, { 1.5, 2, 0, 0, -0.02, 0.12 }, { 2.0, 1, 0, 0, 0, 0.04 } },
			Head = { { 0.2, 4 }, { 0.52, 6 }, { 0.74, 10 }, { 0.92, -6 }, { 1.24, 14 }, { 1.55, 6, 26 }, { 2.0, 5, 22 } },
			Jaw = { { 0.8, 0 }, { 0.94, 14 }, { 1.24, 12 }, { 1.5, 0 } },
			LegFL = { { 0.05, 0 }, { 0.17, 28 }, { 0.28, 0 }, { 0.78, 0 }, { 0.94, 44 }, { 1.12, 40 }, { 1.24, 0 } },
			ShinFL = { { 0.05, 0 }, { 0.17, -38 }, { 0.28, 0 }, { 0.78, 0 }, { 0.94, -20 }, { 1.24, 0 } },
			LegFR = { { 0.3, 0 }, { 0.42, 28 }, { 0.53, 0 }, { 0.78, 0 }, { 0.94, 38 }, { 1.12, 36 }, { 1.24, 0 } },
			ShinFR = { { 0.3, 0 }, { 0.42, -38 }, { 0.53, 0 }, { 0.78, 0 }, { 0.94, -16 }, { 1.24, 0 } },
			LegH = { { 0.76, 0 }, { 0.96, -38 }, { 1.1, -30 }, { 1.26, 0 } },
			Wing = { { 0.2, 0, 8, -20 }, { 0.74, 0, 14, -28 }, { 0.94, 0, -10, 24 }, { 1.1, 0, -6, 12 }, { 1.26, 0, 4, 22 }, { 1.7, 0, 2, 4 } },
			Tail = { { 0.2, -6, 12 }, { 0.52, -6, -12 }, { 0.74, -12 }, { 0.98, 18 }, { 1.3, -14 }, { 1.7, 6, -14 }, { 2.1, 3, 8 } },
		},
		Fx = {
			{ 0.28, "burst", "PawFL", { Shape = "shard", Color = { WHITE, LILAC, VIOLET }, N = 7, Speed = 0.35, Size = 0.09, Life = 0.9 } },
			{ 0.53, "burst", "PawFR", { Shape = "shard", Color = { WHITE, LILAC, VIOLET }, N = 7, Speed = 0.35, Size = 0.09, Life = 0.9 } },
			{ 0.9, "breath", "Wing", { Shape = "snow", Color = { WHITE, LILAC }, For = 0.35, N = 56, Size = 0.07, Grow = 1.2, Long = 0.25, Cone = 40, Life = 0.7 } },
			{ 1.24, "ring", "Feet", { Color = { WHITE, LILAC, VIOLET }, Reach = 1, N = 22 } },
			{ 1.24, "burst", "PawF", { Shape = "shard", Color = { WHITE, LILAC, VIOLET }, N = 16, Speed = 0.9, Size = 0.12, Fall = 1.2, Life = 0.8 } },
			{ 1.5, "flare", "TailTip", { For = 0.8, Color = WHITE } },
		},
		Sound = { { 0.27, "SnowStep", 0.3 }, { 0.52, "SnowStep", 0.3 }, { 1.22, "IceCrack", 0.3 } },
	},
}
