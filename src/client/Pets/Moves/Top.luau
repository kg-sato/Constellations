--!strict
-- The shows of the two rarest rarities in the pen (owner, 2026-12-27: "maybe special animations for the top 2 rarities"): longer and larger than a
-- signature move, and the same for every creature of the rarity, whatever it is built of. Any = parts it does not have are left out; the only spot
-- is "Feet". Answers = the seconds at which the mark under it swells (Pets/TierAura). When they play: Pets/PetPenLife, the act "glory".
local rgb = Color3.fromRGB
local WHITE, DAWN, SKY, GOLD = rgb(255, 255, 255), rgb(206, 226, 255), rgb(150, 190, 255), rgb(255, 226, 150)
local HOT, FIRE, EMBER, ROCK = rgb(255, 246, 190), rgb(255, 150, 40), rgb(220, 60, 14), rgb(70, 52, 60)

return {
	Ascended = { -- gathers itself, rises over the pen on opening wings and calls; light runs out from under it twice, feathers of light go up; it comes down softly
		Any = true,
		Time = 5.6,
		Answers = { 1.3, 2.6, 3.4 },
		Pose = {
			Body = { { 0.7, -6, 0, 0, -0.06 }, { 1.8, 8, 0, 0, 0.2 }, { 2.6, 13, 0, 0, 0.32 }, { 3.7, 10, 0, 0, 0.34 }, { 4.6, 3, 0, 0, 0.12 }, { 5.1, -4, 0, 0, -0.03 } },
			Neck = { { 0.7, -5 }, { 2.6, 7 }, { 3.7, 6 }, { 4.6, 0 } },
			Head = { { 0.7, -16 }, { 1.8, 2 }, { 2.6, 18 }, { 3.7, 16 }, { 4.7, 2 } },
			Jaw = { { 2.35, 0 }, { 2.6, 20 }, { 3.6, 17 }, { 4.0, 0 } },
			Wing = { { 0.7, 0, -6, -16 }, { 1.4, 0, 6, 34 }, { 2.0, 0, 0, -4 }, { 2.7, 0, 10, 44 }, { 3.8, 0, 8, 38 }, { 4.8, 0, 0, 6 } },
			Fin = { { 0.7, 0, -6, -16 }, { 1.6, 0, 6, 26 }, { 2.7, 0, 8, 34 }, { 3.8, 0, 6, 28 }, { 4.8, 0, 0, 4 } },
			Arm = { { 0.7, -8 }, { 2.6, 22, 0, 16 }, { 3.7, 18, 0, 14 }, { 4.8, 0 } },
			LegF = { { 1.1, 0 }, { 2.5, 38 }, { 3.7, 34 }, { 4.7, 0 } },
			ShinF = { { 1.1, 0 }, { 2.5, -50 }, { 3.7, -44 }, { 4.7, 0 } },
			Mane = { { 0.7, -8 }, { 2.6, 12, 4 }, { 3.7, 8, -4 }, { 4.8, -4 } },
			Tail = { { 0.7, 8 }, { 2.6, -14, 8 }, { 3.7, -10, -8 }, { 4.8, 6 } },
		},
		Fx = {
			{ 1.3, "ring", "Feet", { Shape = "star", Color = { WHITE, SKY }, Reach = 0.9, N = 20, Size = 0.1, Life = 0.9 } },
			{ 1.4, "breath", "Feet", { Shape = "feather", Color = { WHITE, DAWN, SKY }, Tilt = 90, For = 2.4, N = 10, Long = 1.1, Size = 0.09, Grow = 0.6, Cone = 34, Life = 1.5 } },
			{ 2.5, "flare", "Feet", { For = 1.8, Color = WHITE } },
			{ 2.6, "ring", "Feet", { Shape = "wisp", Color = { WHITE, GOLD, SKY }, Reach = 1.5, N = 28, Size = 0.17, Life = 1.1 } },
			{ 2.6, "orbit", "Feet", { Shape = "star", Color = { WHITE, GOLD, SKY }, N = 8, For = 2, Reach = 0.75, Turns = 1, Rise = 0.7, Size = 0.12 } },
			{ 3.4, "ring", "Feet", { Shape = "wisp", Color = { WHITE, GOLD, SKY }, Reach = 1.9, N = 30, Size = 0.17, Life = 1.2 } },
			{ 5.05, "ring", "Feet", { Shape = "feather", Color = { WHITE, DAWN }, Reach = 0.8, N = 14, Size = 0.1, Life = 0.8 } },
		},
		Sound = { { 1.1, "WingUnfurl", 0.3 }, { 2.3, "ChoirSwell", 0.45 }, { 3.4, "HarpGliss", 0.25 } },
	},
	Primordial = { -- two beats of a heart go through it and into the ground; it rears up slowly and roars, and comes down: the ring of fire runs to the fence
		Any = true,
		Time = 5.4,
		Answers = { 0.5, 1.5, 3.7 },
		Pose = {
			Body = { { 0.5, -5, 0, 0, -0.05 }, { 0.95, 0 }, { 1.5, -6, 0, 0, -0.06 }, { 2.5, 20, 0, 0, 0.08 }, { 3.35, 23, 0, 0, 0.11 }, { 3.7, -11, 0, 0, -0.05 }, { 4.5, -5, 0, 0, -0.02 } },
			Neck = { { 1.5, -5 }, { 2.6, 7 }, { 3.35, 8 }, { 3.7, -6 }, { 4.6, 0 } },
			Head = { { 0.5, -8 }, { 0.95, 0 }, { 1.5, -14 }, { 2.6, 14 }, { 3.35, 16 }, { 3.7, -12 }, { 4.4, 8 } },
			Jaw = { { 2.3, 0 }, { 2.55, 22 }, { 3.4, 20 }, { 3.7, 4 }, { 4.1, 14 }, { 4.7, 0 } },
			Wing = { { 1.5, 0, -8, -14 }, { 2.6, 0, 8, 40 }, { 3.35, 0, 10, 46 }, { 3.7, 0, 16, -14 }, { 4.6, 0, 4, 8 } },
			Fin = { { 1.5, 0, -8, -12 }, { 2.6, 0, 8, 30 }, { 3.7, 0, 0, -12 }, { 4.6, 0 } },
			Arm = { { 1.5, -10 }, { 2.7, 40, 0, 14 }, { 3.35, 44, 0, 16 }, { 3.7, -14 }, { 4.6, 0 } },
			LegF = { { 1.7, 0 }, { 2.6, 42 }, { 3.35, 46 }, { 3.7, 0 } },
			ShinF = { { 1.7, 0 }, { 2.6, -46 }, { 3.35, -52 }, { 3.7, 0 } },
			Tail = { { 1.5, 8 }, { 2.6, -14 }, { 3.35, -16 }, { 3.7, 16 }, { 4.6, -4 } },
		},
		Fx = {
			{ 0.5, "ring", "Feet", { Shape = "ember", Color = { HOT, FIRE, EMBER }, Reach = 0.8, N = 18, Size = 0.1, Life = 0.8 } },
			{ 1.5, "ring", "Feet", { Shape = "ember", Color = { HOT, FIRE, EMBER }, Reach = 1.1, N = 24, Size = 0.12, Life = 0.9 } },
			{ 1.8, "breath", "Feet", { Shape = "ember", Color = { HOT, FIRE, EMBER }, Tilt = 90, For = 1.7, N = 16, Long = 1, Size = 0.07, Grow = 0.4, Cone = 40, Life = 1.2 } },
			{ 2.5, "flare", "Feet", { For = 1.6, Color = HOT } },
			{ 3.7, "ring", "Feet", { Shape = "flame", Color = { HOT, FIRE, EMBER }, Reach = 1.6, N = 34, Size = 0.2, Life = 1.1 } },
			{ 3.7, "burst", "Feet", { Shape = "block", Color = { ROCK, EMBER }, N = 16, Speed = 1.4, Size = 0.1, Grow = 0.7, Fall = 2, Life = 1.1, Cone = 90 } },
			{ 3.7, "quake", "Feet", { Strong = 0.4 } },
		},
		Sound = { { 0.45, "Heartbeat", 0.5 }, { 1.45, "Heartbeat", 0.55 }, { 2.4, "VoiceLion", 0.45, 0.8 }, { 3.68, "HitCrater", 0.4 } },
	},
}
