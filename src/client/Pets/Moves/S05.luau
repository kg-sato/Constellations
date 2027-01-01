--!strict
-- Signature moves of section 5, Lunar Crater (docs/CREATURE_MOVES.md)
-- No full turns: Reduced Motion plays a third of every angle, so each part has to come back the way it went.
local rgb = Color3.fromRGB
local SAND, CLAY, CYAN, ICE = rgb(244, 208, 156), rgb(176, 120, 112), rgb(110, 236, 255), rgb(222, 250, 255)
local MOON, PALE, GOLD = rgb(255, 226, 120), rgb(255, 250, 222), rgb(255, 200, 70)
local LILAC, DUSK = rgb(206, 186, 255), rgb(120, 94, 200)
local ACID, LIME, TEAL = rgb(190, 255, 60), rgb(232, 255, 170), rgb(60, 214, 200)
local PINK, SILVER, MINT = rgb(255, 120, 196), rgb(236, 240, 255), rgb(190, 246, 176)
local STONE, BLUE, SKY = rgb(178, 182, 204), rgb(64, 140, 255), rgb(150, 190, 255)
local VIOLET = rgb(150, 84, 255)

-- one tentacle of the jelly: folds in, snaps out, trails. a = degrees from its front to its left, late = how much it lags
local function tentacle(a: number, late: number): { { number } }
	local c, s = math.cos(math.rad(a)), math.sin(math.rad(a))
	return { { 0.42, -20 * c, 0, 20 * s }, { 0.66 + late, 36 * c, 0, -36 * s }, { 1.0 + late, 24 * c, 0, -24 * s }, { 1.4 + late, -10 * c, 0, 10 * s }, { 1.75 + late, 8 * c, 0, -8 * s } }
end

return {
	DustArmadillo = { -- tucks head and legs under its shell, the ball springs up and drops like a boulder: a wall of moon dust
		Time = 2.2,
		Pose = {
			Body = { { 0.35, -4, 0, 0, -0.07 }, { 0.5, -5, 0, 0, -0.08 }, { 0.8, -14, 0, 0, 0.32 }, { 0.92, -20, 0, 0, 0.3 }, { 1.08, 3, 0, 0, -0.05 }, { 1.35, 4 }, { 1.75, 3 } },
			Head = { { 0.35, -30, 0, 0, -0.03, -0.05 }, { 0.92, -36, 0, 0, -0.04, -0.07 }, { 1.08, -14 }, { 1.35, 18 }, { 1.75, 14 } },
			Jaw = { { 1.15, 0 }, { 1.35, 22 }, { 1.75, 18 } },
			LegF = { { 0.5, 0 }, { 0.76, 42 }, { 0.92, 42 }, { 1.06, 0 } },
			ShinF = { { 0.5, 0 }, { 0.76, -64 }, { 0.92, -64 }, { 1.06, 0 } },
			LegH = { { 0.5, 0 }, { 0.76, 30 }, { 0.92, 30 }, { 1.06, 0 } },
			ShinH = { { 0.5, 0 }, { 0.76, -44 }, { 0.92, -44 }, { 1.06, 0 } },
			Tail = { { 0.35, -14 }, { 0.92, -26 }, { 1.1, 22 }, { 1.4, 6, 14 }, { 1.75, 4, -8 } },
			Stones = { { 0.5, 0, 0, 0, -0.03 }, { 0.92, 0, 0, 0, 0.02 }, { 1.12, 0, 0, 0, 0.12 }, { 1.6, 0, 0, 0, 0.05 } },
		},
		Shake = { { 1.35, 1.75, "Head", 3, 10 } },
		Fx = {
			{ 0.55, "burst", "Feet", { Shape = "dust", Color = SAND, N = 8, Speed = 0.8, Size = 0.14, Grow = 1.4, Life = 0.6 } },
			{ 1.06, "ring", "Feet", { Shape = "dust", Color = { SAND, CLAY }, Reach = 1.5, N = 28, Size = 0.22, Life = 0.9 } },
			{ 1.06, "ring", "Feet", { Color = { ICE, CYAN }, Reach = 1.0, N = 18, Life = 0.45 } },
			{ 1.06, "burst", "Feet", { Shape = "block", Color = { SAND, CLAY }, N = 14, Speed = 1.4, Size = 0.08, Fall = 1.6, Life = 0.9 } },
			{ 1.06, "quake", "Feet", { Strong = 0.45 } },
			{ 1.08, "flare", "Belly", { For = 0.8, Color = ICE } },
		},
		Sound = { { 0.28, "StoneTurn", 0.21 }, { 1.04, "HitCrater", 0.35 }, { 1.14, "RockDebris", 0.91 } },
	},
	SlumberKoala = { -- yawns with its arms wide and dreams float out, swats at them left and right without waking, and nods off again
		Time = 2.7,
		Pose = {
			Body = { { 0.5, 10 }, { 0.85, 11 }, { 1.18, -6, 14 }, { 1.6, -6, -14 }, { 2.05, -3, 0, 0, -0.02 } },
			Head = { { 0.5, 22, 0, 6 }, { 0.85, 24, 0, -4 }, { 1.18, -6, 10 }, { 1.6, -8, -10 }, { 2.05, -20, 0, 8 }, { 2.35, -18, 0, 8 } },
			Jaw = { { 0.15, 0 }, { 0.48, 26 }, { 0.88, 26 }, { 1.1, 0 } },
			Ear = { { 0.5, 0, 0, 14 }, { 0.85, 0, 0, 14 }, { 1.18, 0, 0, -10 }, { 1.6, 0, 0, 6 }, { 2.05, 0, 0, -12 } },
			ArmR = { { 0.5, -8, 0, 32 }, { 0.88, -14, -16, 40 }, { 1.18, 34, 36, 8 }, { 1.45, 20, 24 }, { 1.9, 4 } },
			ForeR = { { 0.5, 14 }, { 0.88, 22 }, { 1.18, -8 }, { 1.6, 0 } },
			ArmL = { { 0.5, -8, 0, -32 }, { 0.88, -10, 0, -38 }, { 1.3, -14, 16, -42 }, { 1.6, 36, -36, -8 }, { 1.9, 16, -16 } },
			ForeL = { { 0.5, 14 }, { 1.3, 20 }, { 1.6, -8 }, { 1.9, 0 } },
			Lantern = { { 0.5, 10 }, { 1.18, 0, 0, 24 }, { 1.6, 0, 0, -24 }, { 1.95, 0, 0, 12 } },
			Dreams = { { 0.85, 0, 0, 0, 0.08 }, { 1.6, 0, 0, 0, 0.06 }, { 2.1, 0, 0, 0, -0.02 } },
		},
		Fx = {
			{ 0.35, "flare", "Belly", { For = 1.0, Color = PALE } },
			{ 0.48, "breath", "Mouth", { Shape = "bubble", Color = { PALE, MOON, LILAC }, For = 0.45, N = 24, Size = 0.13, Grow = 1.6, Long = 0.8, Cone = 24, Fall = -0.35, Life = 1.3 } },
			{ 0.6, "burst", "Mouth", { Shape = "twinkle", Color = { PALE, MOON }, N = 7, Speed = 0.5, Size = 0.12, Fall = -0.3, Life = 1.2 } },
			{ 1.12, "burst", "HandR", { Shape = "streak", Color = { SILVER, LILAC }, N = 12, Speed = 1.1, Size = 0.12, Life = 0.4 } },
			{ 1.18, "burst", "HandR", { Shape = "star", Color = { PALE, MOON }, N = 8, Speed = 0.9, Size = 0.08, Fall = 0.6, Life = 0.7 } },
			{ 1.54, "burst", "HandL", { Shape = "streak", Color = { SILVER, LILAC }, N = 12, Speed = 1.1, Size = 0.12, Life = 0.4 } },
			{ 1.6, "burst", "HandL", { Shape = "star", Color = { PALE, DUSK }, N = 8, Speed = 0.9, Size = 0.08, Fall = 0.6, Life = 0.7 } },
		},
		Sound = { { 0.3, "SighOut", 0.84 }, { 1.06, "WhooshLow", 0.59 }, { 1.48, "WhooshLow", 0.59 } },
	},
	AlienJelly = { -- sinks and draws its tentacles in, then one mighty stroke: it shoots up on three rings of acid light and sinks back
		Time = 2.4,
		Pose = {
			Body = { { 0.42, 0, 0, 0, -0.1 }, { 0.7, 5, 0, 0, 0.32 }, { 0.95, 3, 0, 0, 0.36 }, { 1.4, -3, 0, 0, 0.22 }, { 1.9, 2, 0, 0, 0.06 } },
			Tentacle1 = tentacle(34, 0),
			Tentacle2 = tentacle(-34, 0),
			Tentacle3 = tentacle(82, 0.04),
			Tentacle4 = tentacle(-82, 0.04),
			Tentacle5 = tentacle(128, 0.08),
			Tentacle6 = tentacle(-128, 0.08),
			Tentacle7 = tentacle(180, 0.12),
			Veil = { { 0.42, 0, 0, 0, 0.05 }, { 0.75, 0, 0, 0, -0.06 }, { 1.4, 0, 0, 0, 0.03 } },
			Scouts = { { 0.42, 0, 0, 0, 0.04 }, { 0.75, 0, 0, 0, -0.1 }, { 1.2, 0, 0, 0, 0.05 } },
		},
		Fx = {
			{ 0.3, "flare", "Brain", { For = 1.1, Color = LIME } },
			{ 0.64, "ring", "Under", { Color = { LIME, ACID }, Reach = 1.3, N = 22, Life = 0.7, Size = 0.14 } },
			{ 0.78, "ring", "Under", { Color = { LIME, ACID, TEAL }, Reach = 1.0, N = 18, Life = 0.7, Size = 0.12 } },
			{ 0.92, "ring", "Under", { Color = { ACID, TEAL }, Reach = 0.75, N = 14, Life = 0.7, Size = 0.1 } },
			{ 0.66, "burst", "Under", { Shape = "bubble", Color = { LIME, TEAL }, N = 12, Speed = 0.7, Size = 0.12, Fall = -0.4, Life = 1.0 } },
			{ 0.72, "burst", "Eye", { Shape = "twinkle", Color = { LIME, ACID }, N = 6, Speed = 0.6, Size = 0.14, Life = 0.5 } },
		},
		Sound = { { 0.12, "BubbleRise", 0.21 }, { 0.6, "SwellRush", 0.42 }, { 0.68, "CrystalRing", 0.57 } },
	},
	LunaMoth = { -- hides behind her wings, tears them open, and four burning eyes stare at you while silver dust sinks from her tails
		Time = 2.5,
		Pose = {
			Body = { { 0.5, -10, 0, 0, -0.04 }, { 0.74, -12, 0, 0, -0.05 }, { 0.94, 12, 0, 0, 0.09 }, { 1.95, 9, 0, 0, 0.06 } },
			Head = { { 0.5, -18 }, { 0.74, -20 }, { 0.98, 14 }, { 1.95, 10 } },
			Wing = { { 0.5, 0, 46, -8 }, { 0.74, 0, 50, -10 }, { 0.94, 0, -14, 10 }, { 1.15, 0, -7, 5 }, { 1.95, 0, -8, 6 } },
			Fin = { { 0.54, 0, 30, -4 }, { 0.76, 0, 34, -4 }, { 0.99, 0, -12, 8 }, { 1.2, 0, -5, 4 }, { 1.95, 0, -6, 4 } },
			Leg1 = { { 0.5, 0, 18, -10 }, { 0.74, 0, 20, -12 }, { 0.98, 10, -14, 24 }, { 1.95, 8, -10, 18 } },
			Leg2 = { { 0.5, 0, 14, -8 }, { 0.74, 0, 16, -8 }, { 1.02, 0, -12, 18 }, { 1.95, 0, -8, 14 } },
			Ear = { { 0.5, -16 }, { 0.74, -18 }, { 0.98, 14 }, { 1.95, 8 } },
			Tail = { { 0.74, 16 }, { 1.0, -18 }, { 1.95, -10 } },
		},
		Shake = { { 1.0, 1.95, "Wing", 2, 11 } },
		Fx = {
			{ 0.8, "flare", "Eye", { For = 1.3, Color = rgb(255, 210, 236) } },
			{ 0.95, "ring", "Eye", { Color = { SILVER, PINK }, Reach = 0.5, N = 14, Life = 0.6, Size = 0.09, Up = true } },
			{ 0.95, "burst", "Eye", { Shape = "twinkle", Color = { SILVER, PINK }, N = 10, Speed = 0.7, Size = 0.13, Life = 0.6 } },
			{ 1.0, "burst", "Tail", { Shape = "grains", Color = { SILVER, MINT }, N = 14, Speed = 0.5, Size = 0.1, Fall = 0.35, Life = 1.3 } },
			{ 1.35, "burst", "Tail", { Shape = "star", Color = { SILVER, PINK }, N = 10, Speed = 0.4, Size = 0.07, Fall = 0.3, Life = 1.1 } },
		},
		Sound = { { 0.4, "FeatherFlutter", 0.73 }, { 0.88, "WingUnfurl", 0.54 }, { 0.96, "EyeOpen", 0.53 } },
	},
	MoonRabbit = { -- coils, leaps with the hammer high over its head and pounds the moon: a crescent of gold runs over the ground at you
		Time = 2.2,
		Pose = {
			Body = { { 0.38, -5, -8, 0, -0.07 }, { 0.66, 10, 0, 0, 0.26 }, { 0.8, 8, 4, 0, 0.28 }, { 0.96, -14, 6, 0, -0.05, 0.05 }, { 1.4, -11, 5, 0, -0.04, 0.04 } },
			Head = { { 0.38, 6 }, { 0.7, 10 }, { 0.96, -8 }, { 1.15, 16 }, { 1.55, 14 } },
			Jaw = { { 0.88, 0 }, { 1.0, 20 }, { 1.55, 16 } },
			ArmR = { { 0.38, -28 }, { 0.68, 112 }, { 0.82, 120 }, { 0.96, 36 }, { 1.4, 32 } },
			ForeR = { { 0.38, -8 }, { 0.68, 22 }, { 0.82, 26 }, { 0.96, -6 }, { 1.4, -4 } },
			ArmL = { { 0.38, 10 }, { 0.7, -18, 0, -24 }, { 0.96, -30, 0, -20 }, { 1.4, -26, 0, -16 } },
			LegL = { { 0.42, 0 }, { 0.68, 36 }, { 0.84, 26 }, { 0.95, 0 } },
			ShinL = { { 0.42, 0 }, { 0.68, -48 }, { 0.84, -30 }, { 0.95, 0 } },
			LegR = { { 0.42, 0 }, { 0.68, -20 }, { 0.84, -10 }, { 0.95, 0 } },
			ShinR = { { 0.42, 0 }, { 0.68, -30 }, { 0.84, -14 }, { 0.95, 0 } },
			Ear = { { 0.38, -8 }, { 0.68, 24 }, { 0.84, 20 }, { 1.0, -22 }, { 1.2, 10 }, { 1.55, 4 } },
			Scarf = { { 0.38, 8 }, { 0.68, -26 }, { 1.0, 28 }, { 1.4, 6, 10 } },
		},
		Shake = { { 0.96, 1.25, "ArmR", 3, 13 } },
		Fx = {
			{ 0.56, "burst", "Ear", { Shape = "streak", Color = { PALE, GOLD }, N = 6, Speed = 0.6, Size = 0.12, Life = 0.4 } },
			{ 0.86, "flare", "Hammer", { For = 0.8, Color = PALE } },
			{ 0.96, "breath", "Feet", { Shape = "streak", Color = { PALE, MOON, GOLD }, For = 0.22, N = 130, Size = 0.17, Grow = 1.6, Long = 1.6, Cone = 34, Life = 0.7 } },
			{ 0.96, "burst", "Hammer", { Shape = "star", Color = { PALE, GOLD }, N = 16, Speed = 1.4, Size = 0.1, Fall = 0.8, Life = 0.7 } },
			{ 0.96, "burst", "Feet", { Shape = "block", Color = { SILVER, SKY }, N = 10, Speed = 1.2, Size = 0.07, Fall = 1.6, Life = 0.8 } },
			{ 0.96, "quake", "Feet", { Strong = 0.4 } },
		},
		Sound = { { 0.56, "WhooshBig", 0.32 }, { 0.94, "HitMetal", 0.47 }, { 0.97, "BodyThud", 0.54 } },
	},
	CraterGolem = { -- hugs its heart, throws both arms wide, and a ray of cold light breaks out of its open chest while the stones fly round it
		Time = 2.6,
		Pose = {
			Body = { { 0.5, -6, 0, 0, -0.04 }, { 0.72, -7, 0, 0, -0.05 }, { 0.92, 12 }, { 1.75, 10 }, { 2.12, -4, 0, 0, -0.03 }, { 2.3, 1 } },
			Head = { { 0.5, -16 }, { 0.72, -18 }, { 0.92, 16 }, { 1.75, 14 }, { 2.12, -8 } },
			Jaw = { { 0.76, 0 }, { 0.92, 22 }, { 1.75, 20 } },
			ArmL = { { 0.5, 26, -28, 4 }, { 0.72, 30, -32, 4 }, { 0.92, 0, 18, -48 }, { 1.75, 2, 16, -44 }, { 2.12, 4 } },
			ForeL = { { 0.5, 24, -20 }, { 0.72, 26, -22 }, { 0.92, -8, 0, -14 }, { 1.75, -6, 0, -12 }, { 2.12, 0 } },
			ArmR = { { 0.5, 8, 24, -8 }, { 0.72, 10, 28, -10 }, { 0.92, -6, -20, 26 }, { 1.75, -4, -18, 24 }, { 2.12, 4 } },
			Core = { { 0.72, 0, 0, 0, 0, -0.01 }, { 0.92, 0, 0, 0, 0.01, 0.05 }, { 1.75, 0, 0, 0, 0.01, 0.05 } },
			Crown = { { 0.72, 0, 0, 0, -0.03 }, { 0.98, 0, 0, 0, 0.1 }, { 1.75, 0, 0, 0, 0.08 }, { 2.12, 0, 0, 0, -0.02 } },
			Stones = { { 0.72, 0, 0, 0, -0.03 }, { 0.98, 0, 0, 0, 0.12 }, { 1.75, 0, 0, 0, 0.1 }, { 2.12, 0, 0, 0, -0.03 } },
			Flag = { { 0.72, 10 }, { 0.95, -18 }, { 1.2, 8 }, { 1.75, -4 } },
		},
		Shake = { { 0.92, 1.7, "Core", 2, 13 }, { 0.92, 1.7, "Jaw", 2, 11 } },
		Fx = {
			{ 0.3, "flare", "Core", { For = 1.5, Color = ICE } },
			{ 0.92, "beam", "Core", { Color = CYAN, For = 0.75, Long = 1.4, Wide = 0.15 } },
			{ 0.92, "breath", "Core", { Shape = "block", Color = { ICE, STONE }, For = 0.65, N = 30, Size = 0.06, Grow = 0.7, Long = 1.5, Cone = 8 } },
			{ 0.92, "orbit", "Core", { Shape = "shard", Color = { ICE, BLUE }, N = 7, For = 1.1, Reach = 0.85, Turns = 1.3, Rise = 0.1, Size = 0.12 } },
			{ 0.92, "quake", "Feet", { Strong = 0.35 } },
			{ 2.1, "ring", "Feet", { Shape = "dust", Color = { STONE, SILVER }, Reach = 0.9, N = 18, Size = 0.16, Life = 0.7 } },
		},
		Sound = { { 0.2, "StoneRise", 0.21 }, { 0.88, "HitMagic", 0.37 }, { 2.08, "RockDebris", 0.91 } },
	},
	LunarWolf = { -- lifts the paw with the broken chain and howls; its crescent rises, and the full moon comes up behind its back
		Time = 2.8,
		Pose = {
			Body = { { 0.4, -5, 0, 0, -0.05 }, { 0.8, 12 }, { 2.0, 11 } },
			Head = { { 0.4, -16 }, { 0.8, 34, 0, 0, 0.02 }, { 1.4, 38, -7, 0, 0.02 }, { 2.0, 34, 5, 0, 0.02 }, { 2.35, -6 } },
			Jaw = { { 0.58, 0 }, { 0.82, 18 }, { 2.0, 15 }, { 2.35, 8 } },
			Ear = { { 0.4, -8 }, { 0.84, 24 }, { 2.0, 24 } },
			Mane = { { 0.4, -4 }, { 0.84, 7, 0, 0, 0.02 }, { 2.0, 6, 0, 0, 0.01 } },
			Crescent = { { 0.4, 8 }, { 0.95, -34, 0, 0, 0.1 }, { 2.0, -34, 0, 0, 0.12 } },
			LegFL = { { 0.45, 0 }, { 0.82, 40 }, { 1.4, 44 }, { 2.0, 40 }, { 2.25, 0 } },
			ShinFL = { { 0.45, 0 }, { 0.82, -58 }, { 1.1, -50 }, { 1.4, -62 }, { 2.0, -56 }, { 2.25, 0 } },
			Tail = { { 0.4, -10 }, { 0.9, 16, 8 }, { 1.4, 12, -10 }, { 2.0, 14, 8 } },
		},
		Shake = { { 0.85, 2.0, "Jaw", 2, 11 }, { 0.85, 2.0, "Mane", 3, 8 } },
		Fx = {
			{ 0.7, "flare", "Moon", { For = 1.5, Color = PALE } },
			{ 0.72, "burst", "Back", { Shape = "ember", Color = { PALE, MOON }, N = 1, Speed = 0.02, Size = 0.85, Grow = 1.15, Fall = -0.4, Life = 1.6 } },
			{ 0.84, "ring", "Mouth", { Color = { SILVER, MOON }, Reach = 0.75, N = 18, Life = 0.6, Up = true } },
			{ 1.16, "ring", "Mouth", { Color = { SILVER, VIOLET }, Reach = 0.75, N = 16, Life = 0.6, Up = true } },
			{ 1.0, "burst", "Back", { Shape = "star", Color = { PALE, MOON }, N = 14, Speed = 0.8, Size = 0.08, Fall = -0.2, Life = 1.2 } },
			{ 2.05, "burst", "Back", { Shape = "shard", Color = { PALE, MOON, VIOLET }, N = 16, Speed = 0.7, Size = 0.09, Fall = 0.7, Life = 0.7 } },
		},
		Sound = { { 0.45, "ChainRattle", 0.24 }, { 0.78, "VoiceHowl", 0.50, 0.9 }, { 0.9, "CrystalRing", 0.32 } },
	},
	SeleneSwan = { -- bows with all four wings closed like a curtain, then opens them at once: a lake of moonlight spreads under her
		Time = 2.7,
		Pose = {
			Body = { { 0.55, -10, 0, 0, -0.05 }, { 0.8, -11, 0, 0, -0.06 }, { 1.05, 9, 0, 0, 0.02 }, { 2.0, 6, 0, 0, 0.01 } }, -- (no higher: she stands while she opens them, 0.08 took her feet off the ground for a second)
			Neck = { { 0.55, -22 }, { 0.8, -24 }, { 1.08, 9 }, { 2.0, 6 } },
			Head = { { 0.55, -16 }, { 0.8, -18 }, { 1.1, 14 }, { 2.0, 9 } },
			Jaw = { { 0.95, 0 }, { 1.12, 18 }, { 1.9, 14 } },
			Wing = { { 0.55, 0, 36, -20 }, { 0.8, 0, 40, -24 }, { 1.05, 0, -12, 16 }, { 1.35, 0, -5, 7 }, { 2.0, 0, -7, 10 } },
			Fin = { { 0.6, 0, 28, -14 }, { 0.84, 0, 32, -16 }, { 1.1, 0, -10, 22 }, { 1.4, 0, -4, 12 }, { 2.0, 0, -6, 15 } },
			Ring = { { 0.8, 0, 0, 0, -0.03 }, { 1.1, 0, 0, 0, 0.05 }, { 2.0, 0, 0, 0, 0.03 } },
			Moons = { { 0.8, 0, 0, 0, -0.02 }, { 1.1, 0, 0, 0, 0.05 }, { 2.0, 0, 0, 0, 0.03 } },
			Tail = { { 0.8, -14 }, { 1.12, 20 }, { 2.0, 12 } },
		},
		Shake = { { 1.05, 1.5, "Wing", 2, 9 } },
		Fx = {
			{ 0.7, "flare", "Moon", { For = 1.5, Color = PALE } },
			{ 1.04, "ring", "Feet", { Color = { PALE, MOON, SKY }, Reach = 1.6, N = 30, Life = 1.0, Size = 0.15 } },
			{ 1.26, "ring", "Feet", { Color = { SILVER, SKY }, Reach = 1.15, N = 20, Life = 0.9, Size = 0.12 } },
			{ 1.04, "burst", "Feet", { Shape = "nebula", Color = { PALE, SKY }, N = 8, Speed = 0.7, Size = 0.4, Grow = 1.7, Life = 1.1 } },
			{ 1.05, "burst", "Wing", { Shape = "feather", Color = { SILVER, SKY }, N = 12, Speed = 1.0, Size = 0.14, Fall = 0.4, Life = 1.4 } },
			{ 1.05, "burst", "Fin", { Shape = "star", Color = { PALE, MOON }, N = 10, Speed = 0.9, Size = 0.08, Life = 0.9 } },
		},
		Sound = { { 0.45, "ClothRush", 0.77 }, { 0.98, "WingUnfurl", 0.54 }, { 1.02, "HarpGliss", 0.66 } },
	},
}
