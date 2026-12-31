--!strict
-- Takes (owner, 2026-12-22: "Add some variation for the reveal / fight scene as the player progresses"): which version of its
-- film a pet gets. The world stays its tier's own, so the tier is known at a glance; what changes from pet to pet is
--   Exit   how it comes out, in the four common tiers: the world's own way, or one that suits the animal (Exits.luau)
--   End    what the player and the pet do with each other while the number climbs, stops and lands, and from which side (ENDS)
--   Place  the section the player has flown in: its sky and its landmarks on the horizon (PLACES)
--   Last   the last picture, 1 to 6: where the two are and what the lens sees while the ending plays (LastPictures.luau)
--   N      one more every film: whatever else has two versions takes turns by it (env.Either, the ramp's knocks)
-- The same exit or ending never comes twice in a row, and some endings wait until the player has flown further (From).
--   For(env, want?) -> Take     want = { N, Exit, End, Zone, Way, Hush, Last }: the landing's section, and what the QA seam asks for
--   Exits(env) -> { string }    the ways out this pet can take
--   Dress(Kit, env, o)          puts the ending into a world's options (Kit.Plan's Film calls it)
--   Step(env, dt)               every frame after the world's own Step: who has left his place for the other
--   Far(env), Sky(env, own), Light(env, own), Tone(env, own)     the place, for the four common worlds
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig") :: ModuleScript) :: any

local M = {}
local V = Vector3.new
local RGB = Color3.fromRGB

-- his moves in the endings (the signs of the angles: Flight/BodyPose; the others the endings name are that file's own)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.danceOle = { RootDrop = V(-0.07), Waist = K(12, -10, -4), Neck = K(10, 10, 8), LArm = K(38, 0, 44), RArm = K(170, 0, 24), LElbow = K(30), RElbow = K(8, 0, -72), LLeg = K(-6, 0, -6), RLeg = K(20, 0, 4), LKnee = K(-4), RKnee = K(-44) }
BodyPose.POSES.danceSwayL = { RootDrop = V(-0.06), Waist = K(4, 16, 14), Neck = K(6, -6, -16), LArm = K(24, 0, -70), RArm = K(34, 0, -44), LElbow = K(20), RElbow = K(34), LLeg = K(26, 0, 4), RLeg = K(2, 0, 18), LKnee = K(-48), RKnee = K(-6) }
BodyPose.POSES.danceSwayR = { RootDrop = V(-0.06), Waist = K(4, -16, -14), Neck = K(6, 6, 16), LArm = K(34, 0, 44), RArm = K(24, 0, 70), LElbow = K(34), RElbow = K(20), LLeg = K(2, 0, -18), RLeg = K(26, 0, -4), LKnee = K(-6), RKnee = K(-48) }
BodyPose.POSES.danceStuck = { RootDrop = V(-0.06), Waist = K(4, 0, 18), Neck = K(6, 0, -18), LArm = K(10, 0, -66), RArm = K(10, 0, 124), LElbow = K(10), RElbow = K(10), LLeg = K(8, 0, 6), RLeg = K(20, 0, 52), LKnee = K(-14), RKnee = K(-30) }
BodyPose.POSES.danceUp = { RootDrop = V(-0.04), Waist = K(8, -8, -14), Neck = K(14, 0, 12), LArm = K(-10, 0, -46), RArm = K(10, 0, 138), LElbow = K(14, 0, 86), RElbow = K(4), LLeg = K(24, 0, -4), RLeg = K(4, 0, 26), LKnee = K(-46), RKnee = K(-4) }
BodyPose.POSES.danceDown = { RootDrop = V(-0.06), Waist = K(-8, 20, 6), Neck = K(14, -8, -6), LArm = K(-10, 0, -46), RArm = K(26, 0, -44), LElbow = K(14, 0, 86), RElbow = K(4), LLeg = K(4, 0, -14), RLeg = K(24, 0, 14), LKnee = K(-6), RKnee = K(-46) }
BodyPose.POSES.tiredNod = { RootDrop = V(-0.06), Waist = K(-16, 0, 6), Neck = K(-40, 0, 12), LArm = K(20, 0, -3), RArm = K(20, 0, 3), LElbow = K(6), RElbow = K(6), LLeg = K(20, 0, -5), RLeg = K(12, 0, 5), LKnee = K(-32), RKnee = K(-22) }
BodyPose.POSES.reliefFan = { RootDrop = V(-0.08), Waist = K(10, 0, 5), Neck = K(8, 0, 4), LArm = K(77, 1, 9), RArm = K(10, 0, -24), LElbow = K(63), RElbow = K(62), LLeg = K(18, 0, -5), RLeg = K(8, 0, 8), LKnee = K(-32), RKnee = K(-20) }
BodyPose.POSES.clumsyTrip = { RootDrop = V(0.02), Root = K(-26), Waist = K(-14), Neck = K(30), LArm = K(140, 0, -44), RArm = K(-60, 0, 40), LElbow = K(10), RElbow = K(10), LLeg = K(62, 0, -6), RLeg = K(-34, 0, 8), LKnee = K(-54), RKnee = K(-50) }
BodyPose.POSES.proudHips = { RootDrop = V(-0.06), Waist = K(14), Neck = K(12), LArm = K(-10, 0, -46), RArm = K(-10, 0, 46), LElbow = K(14, 0, 86), RElbow = K(14, 0, -86), LLeg = K(0, 0, -14), RLeg = K(0, 0, 14), LKnee = K(-2), RKnee = K(-2) }
BodyPose.POSES.proudNails = { RootDrop = V(-0.07), Waist = K(10, 0, -4), Neck = K(-4, 14, -10), LArm = K(48, -10, 57), RArm = K(-10, 0, 46), LElbow = K(40), RElbow = K(14, 0, -86), LLeg = K(-4, 0, -8), RLeg = K(14, 0, 8), LKnee = K(-2), RKnee = K(-20) }
BodyPose.POSES.proudFold = { RootDrop = V(-0.08), Waist = K(12, 0, 3), Neck = K(16, 0, 4), LArm = K(32, 0, 52), RArm = K(57, -2, -54), LElbow = K(14), RElbow = K(14), LLeg = K(-6, 0, -9), RLeg = K(18, 0, 9), LKnee = K(-2), RKnee = K(-12) }
BodyPose.POSES.proudDrop = { RootDrop = V(-0.05), Waist = K(-26), Neck = K(20), LArm = K(26, 0, 3), RArm = K(26, 0, -3), LElbow = K(3), RElbow = K(3), LLeg = K(30, 0, -6), RLeg = K(24, 0, 6), LKnee = K(-50), RKnee = K(-42) }
BodyPose.POSES.doubtPinch = { RootDrop = V(-0.08), Waist = K(0, 6), Neck = K(6, -10, 6), LArm = K(60, 6, 66), RArm = K(42, 0, 2), LElbow = K(4), RElbow = K(14), LLeg = K(10, 0, -7), RLeg = K(-4, 0, 7), LKnee = K(-18), RKnee = K(-6) }
BodyPose.POSES.doubtNo = { RootDrop = V(-0.10), Waist = K(8), Neck = K(4), LArm = K(34, 0, -40), RArm = K(34, 0, 40), LElbow = K(18), RElbow = K(18), LLeg = K(14, 0, -9), RLeg = K(-12, 0, 9), LKnee = K(-20), RKnee = K(-10) }
BodyPose.POSES.sumFingers = { RootDrop = V(-0.08), Waist = K(-6), Neck = K(-18, 0, 4), LArm = K(55, 8, 41), RArm = K(41, 5, -35), LElbow = K(7), RElbow = K(53), LLeg = K(6, 0, -7), RLeg = K(-4, 0, 7), LKnee = K(-10), RKnee = K(-6) }
BodyPose.POSES.sumToes = { RootDrop = V(-0.04), Waist = K(-10, 0, -4), Neck = K(4, 0, 6), LArm = K(56, 3, 40), RArm = K(20, 0, -6), LElbow = K(4), RElbow = K(8), LLeg = K(6, 0, -2), RLeg = K(100, 0, -4), LKnee = K(-12), RKnee = K(-34) }
BodyPose.POSES.sumGotIt = { RootDrop = V(-0.09), Waist = K(8, 10, 2), Neck = K(10, -4, -6), LArm = K(174, 0, -4), RArm = K(-24, 0, 16), LElbow = K(2), RElbow = K(34), LLeg = K(-4, 0, -6), RLeg = K(12, 0, 6), LKnee = K(-2), RKnee = K(-36) }
BodyPose.POSES.shyToe = { RootDrop = V(-0.07), Waist = K(-4, -16, -5), Neck = K(-10, -10, 8), LArm = K(30, -4, 24), RArm = K(30, 4, -24), LElbow = K(14), RElbow = K(14), LLeg = K(3, 0, 5), RLeg = K(26, -24, -2), LKnee = K(-4), RKnee = K(-46) }
BodyPose.POSES.shySleeve = { RootDrop = V(-0.08), Waist = K(8, 14), Neck = K(6, -14, 8), LArm = K(92, 0, 34), RArm = K(-14, 0, 12), LElbow = K(4, 0, 58), RElbow = K(20), LLeg = K(12, 0, 5), RLeg = K(-10, 0, -3), LKnee = K(-24), RKnee = K(-8) }
BodyPose.POSES.shyTips = { RootDrop = V(-0.07), Waist = K(0, 0, 4), Neck = K(10, 8, -16), LArm = K(43, -4, 43), RArm = K(43, 4, -43), LElbow = K(39), RElbow = K(39), LLeg = K(18, 0, 9), RLeg = K(14, 0, -9), LKnee = K(-30), RKnee = K(-24) }
BodyPose.REACTIONS.danceOle = { Loop = 2, { "danceOle", 0.2, "over", Hop = 0.12 }, { "danceOle", 0.12, Add = { RLeg = K(26), RKnee = K(-22) } }, { "danceOle", 0.08, "in", Hold = 0.12 } }
BodyPose.REACTIONS.danceSway = { Loop = 1, { "danceSwayL", 0.24, "over", Hold = 0.06 }, { "danceSwayR", 0.24, "over", Hold = 0.06 } }
BodyPose.REACTIONS.danceStuck = { Loop = 2, { "danceStuck", 0.14, "out", Hop = 0.1 }, { "danceStuck", 0.09, Add = { Waist = K(0, 0, 5), RLeg = K(0, 0, 5) } }, { "danceStuck", 0.09, Add = { Waist = K(0, 0, -5), RArm = K(0, 0, 8) } } }
BodyPose.REACTIONS.danceDisco = { Loop = 3, { "spring", 0.13, "out" }, { "danceUp", 0.3, "over", Hop = 0.8 }, { "danceDown", 0.2, "over", Hold = 0.12 }, { "danceUp", 0.2, "over", Hop = 0.1, Hold = 0.12 } }
BodyPose.REACTIONS.tiredYawn = { Loop = 2, { "stretched", 0.28, "out" }, { "stretched", 0.4, Add = { Waist = K(6, 0, -16), Neck = K(4, 0, -16), LArm = K(-10), RElbow = K(-30), RArm = K(16) } }, { "stretched", 0.4 } }
BodyPose.REACTIONS.tiredNod = { Loop = 1, { "tiredNod", 0.7, "in", Hold = 0.12 }, { "stand", 0.1, "out", Hop = 0.1, Hold = 0.3, Add = { Waist = K(8), Neck = K(16), LArm = K(20, 0, -18), RArm = K(20, 0, 18) } }, { "stand", 0.23 } }
BodyPose.REACTIONS.reliefFan = { Loop = 2, { "reliefFan", 0.2, "out", Move = V(0, 0, 0.3) }, { "reliefFan", 0.1, Move = V(0, 0, 0.3), Add = { LArm = K(0, 0, -36), Waist = K(0, 0, -5) } }, { "reliefFan", 0.1, Move = V(0, 0, 0.3) } }
BodyPose.REACTIONS.clumsyTrip = { { "clumsyTrip", 0.15, "out", Hop = 0.25, Move = V(0, 0, -0.5) }, { "clumsyTrip", 0.13, Move = V(0, 0, -0.7), Add = { LArm = K(-190), RArm = K(200) } }, { "clumsyTrip", 0.13, Move = V(0, 0, -0.5), Add = { Root = K(18), Waist = K(20) } }, { "startled", 0.14, "out" }, { "stand", 0.25 } }
BodyPose.REACTIONS.proudHips = { { "proudHips", 0.2, "over", Hop = 0.1, Hold = 0.12 }, { "proudHips", 0.14, Add = { Neck = K(-22) } }, { "proudHips", 0.16, "over" } }
BodyPose.REACTIONS.proudNails = { Loop = 2, { "proudNails", 0.2 }, { "proudNails", 0.09, Add = { LArm = K(0, 0, -14) } }, { "proudNails", 0.09 }, { "proudNails", 0.09, Add = { LArm = K(0, 0, -14) } }, { "proudNails", 0.09 }, { "proudNails", 0.22, "over", Hold = 0.5, Add = { LArm = K(26, 0, -34), Neck = K(10, 6, -6) } } }
BodyPose.REACTIONS.proudFold = { Loop = 2, { "proudFold", 0.22, "over", Hold = 0.2 }, { "proudFold", 0.18, Add = { Neck = K(-18), RLeg = K(10) } }, { "proudFold", 0.18 } }
BodyPose.REACTIONS.proudDrop = { { "proudDrop", 0.16, "in" }, { "proudDrop", 0.2, Add = { Waist = K(-5), LArm = K(8), RArm = K(8) } } }
BodyPose.REACTIONS.doubtTwice = { Loop = 3, { "stand", 0.13, "out", Hold = 0.1, Add = { Neck = K(4, 62), Waist = K(0, 16) } }, { "recoil", 0.13, "over", Hop = 0.2, Hold = 0.16 }, { "leanOver", 0.24, "over", Hold = 0.3 }, { "leanOver", 0.3, Add = { Neck = K(0, 0, 9) } } }
BodyPose.REACTIONS.doubtPinch = { Loop = 1, { "doubtPinch", 0.2, "out", Hold = 0.1 }, { "doubtPinch", 0.08, Hold = 0.06, Add = { LArm = K(0, 0, 8), Neck = K(-6) } }, { "startled", 0.12, "out", Hop = 0.35 }, { "startled", 0.16, "out", Hold = 0.2, Add = { Waist = K(8), LArm = K(-12), RArm = K(-12) } } }
BodyPose.REACTIONS.doubtNo = { Loop = 1, { "doubtNo", 0.15, Add = { Neck = K(0, 26) } }, { "doubtNo", 0.15, Add = { Neck = K(0, -26), LArm = K(0, 0, 66), RArm = K(0, 0, -66) } } }
BodyPose.REACTIONS.sumFingers = { Loop = 2, { "sumFingers", 0.26, "out" }, { "sumFingers", 0.1, Add = { RArm = K(14, 0, 4) } }, { "sumFingers", 0.1, "in" }, { "sumFingers", 0.1, Add = { RArm = K(14, 0, 12) } }, { "sumFingers", 0.1, "in", Add = { RArm = K(0, 0, 8) } }, { "sumFingers", 0.22, Hold = 0.35, Add = { Neck = K(34, 0, 10), Waist = K(8) } }, { "sumFingers", 0.2 } }
BodyPose.REACTIONS.sumToes = { Loop = 2, { "sumToes", 0.28, "out" }, { "sumToes", 0.12, Add = { LArm = K(-10) } }, { "sumToes", 0.08, "in", Add = { LArm = K(0, 0, 6) } }, { "sumToes", 0.12, Hop = 0.12, Add = { LArm = K(-10, 0, 6) } }, { "sumToes", 0.08, "in" } }
BodyPose.REACTIONS.sumGotIt = { Loop = 3, { "spring", 0.12, "out" }, { "sumGotIt", 0.22, "over", Hop = 0.4, Hold = 0.55 }, { "clapOpen", 0.13, Add = { LArm = K(-20), RArm = K(-20), LElbow = K(-22), RElbow = K(-22) } }, { "clapShut", 0.09, "in", Add = { LArm = K(-14), RArm = K(-14), LElbow = K(-16), RElbow = K(-16) } } }
BodyPose.REACTIONS.shyToe = { Loop = 1, { "shyToe", 0.26, "over", Hold = 0.06 }, { "shyToe", 0.3, "over", Hold = 0.06, Add = { Waist = K(0, 30, 10), Neck = K(6, 8, -14), RLeg = K(0, 46, 0), LArm = K(0, 0, -4), RArm = K(0, 0, -4) } } }
BodyPose.REACTIONS.shyPlead = { Loop = 3, { "buckle", 0.24, "in" }, { "plead", 0.24, "out", Hold = 0.2, Add = { LArm = K(-26), RArm = K(-26), Neck = K(-6) } }, { "plead", 0.2, Add = { LArm = K(-36), RArm = K(-36), Neck = K(-6, 0, 8) } }, { "plead", 0.2, Add = { LArm = K(-26), RArm = K(-26), Neck = K(-2, 0, -4) } } }
BodyPose.REACTIONS.shySleeve = { Loop = 2, { "shySleeve", 0.15, "out", Move = V(0, 0, 0.2) }, { "shySleeve", 0.35, Move = V(0, 0, 0.2), Add = { LArm = K(-8), Neck = K(4, 0, 4) } }, { "shySleeve", 0.12, "out", Move = V(0, 0, 0.2), Hold = 0.2 } }
BodyPose.REACTIONS.shyBurst = { Loop = 6, { "spring", 0.16, "out" }, { "star", 0.5, "out", Hop = 1.1 }, { "spring", 0.15, "out" }, { "star", 0.2, "over", Hold = 0.4, Add = { LLeg = K(0, 0, 26), RLeg = K(0, 0, -26) } }, { "shyTips", 0.24, "out", Hold = 0.2 }, { "shyTips", 0.16, Add = { LArm = K(0, 0, -12), RArm = K(0, 0, 12) } }, { "shyTips", 0.12, "in", Hold = 0.15 } }
-- and his face in those the Kit does not know (else calm)
local FACE: { [string]: string } = {
	danceOle = "laugh", danceSway = "laugh", spinRound = "laugh", danceStuck = "awe", danceDisco = "laugh", tiredYawn = "awe", clumsyTrip = "awe", reachUpTiptoe = "awe",
	reliefFan = "awe", chestPat = "awe", dizzy = "awe", proudHips = "laugh", proudNails = "laugh", proudDrop = "awe", airPunch = "laugh", doubtTwice = "awe", doubtPinch = "wince", doubtNo = "awe",
	slapKnee = "laugh", sumToes = "awe", sumGotIt = "laugh", cantLook = "wince", shyPlead = "awe", shySleeve = "awe", shyBurst = "laugh",
}

-- the sections: their skies (hours of the day where there are two), the colour of the air, and what stands on the horizon:
-- asset, x, y (its middle), z, yaw, times its size. The first two stand behind the pet in the pictures of the two; the third hangs high
-- in the one gap of the wide pictures, so the place is known there too
local ISLE = "RevealWorlds/Stage/IsleC" -- the sky section's tiered isle, built in the garden's style (owner, 2026-12-23: "make sure its fully refined aswell.")
local PLACES: { any } = {
	{ Skies = { "Morning", "Gold" }, Air = RGB(190, 220, 255), Far = { { ISLE, -270, 44, -560, 24, 1.15 }, { ISLE, 190, 96, -640, -40, 0.85 }, { ISLE, 330, 200, -560, 40, 1.1 } } },
	{ Skies = { "Candy" }, Air = RGB(255, 206, 236), Far = { { "CrystalPagoda", -270, 40, -540, 20, 3.2 }, { "RainbowArch", 70, 20, -640, 0, 1.5 }, { "CrystalPagoda", 330, 190, -560, -30, 4.6 } } },
	{ Skies = { "Thunder" }, Air = RGB(120, 160, 236), Far = { { "StormCitadel", -260, 50, -540, 20, 3.6 }, { "StormIsle", 190, 70, -600, -30, 2.8 }, { "StormAnvil", 330, 205, -560, 10, 6 } } },
	{ Skies = { "Orbit" }, Air = RGB(120, 140, 220), Far = { { "FacetedPlanet", -280, 100, -560, 20, 4.4 }, { "OrbitBeacon", 180, 90, -540, 0, 4.4 }, { "StationModule", 330, 205, -560, -30, 5.6 } } },
	{ Skies = { "Moon" }, Air = RGB(150, 164, 224), Far = { { "MoonTempleArch", -250, 30, -540, 20, 3.4 }, { "LunarAsteroid", 170, 110, -540, 30, 4 }, { "LunarAsteroid", 330, 205, -560, 80, 7 } } },
	{ Skies = { "Nebula" }, Air = RGB(196, 140, 236), Far = { { "ArmillaryRing", 40, 90, -640, 0, 1 }, { "GalaxyMonolith", -260, 40, -540, 20, 2.4 }, { "SkyTemple", 330, 200, -560, -30, 2.3 } } },
	{ Skies = { "Mars" }, Air = RGB(255, 150, 104), Far = { { "VolcanoMega", -270, 40, -560, 20, 2.8 }, { "MagmaIsle", 190, 90, -560, -30, 3 }, { "MagmaIsle", 330, 205, -560, 40, 4.4 } } },
	{ Skies = { "Rings" }, Air = RGB(168, 212, 255), Far = { { "SaturnGiant", -280, 120, -580, 16, 4.6 }, { "FrostIsle", 190, 50, -540, -30, 3 }, { "FrozenComet", 330, 215, -560, -60, 7 } } },
	{ Skies = { "Neon" }, Air = RGB(168, 120, 236), Far = { { "Mothership", -250, 130, -580, 0, 3 }, { "UfoSaucer", 180, 100, -520, -20, 4.4 }, { "BeamRing", 330, 205, -560, 20, 3.4 } } },
	{ Skies = { "Rim" }, Air = RGB(150, 104, 196), Far = { { "BlackHoleMega", -260, 120, -580, 0, 4 }, { "LensRing", 190, 80, -560, 25, 2.6 }, { "WreckShard", 330, 205, -560, 30, 4.4 } } },
	{ Skies = { "Olympus", "Gold" }, Air = RGB(255, 232, 190), Far = { { "OlympusPeak", -270, 40, -580, 25, 2 }, { "TempleIsle", 180, 90, -560, -30, 2.6 }, { "TempleIsle", 330, 205, -560, -40, 3.4 } } },
	{ Skies = { "Pantheon" }, Air = RGB(120, 206, 204), Far = { { "PantheonDome", -260, 60, -580, 0, 2.8 }, { "SignRing", 190, 90, -560, -25, 2.8 }, { "SignRing", 330, 205, -560, 25, 3.6 } } },
	{ Skies = { "Sands" }, Air = RGB(240, 178, 130), Far = { { "GrandHourglass", -260, 60, -580, 20, 2.6 }, { "CogRing", 190, 90, -560, -25, 3.2 }, { "HourglassIsle", 330, 205, -560, 30, 4.4 } } },
	{ Skies = { "Boughs" }, Air = RGB(96, 190, 140), Far = { { "WorldTreeCrown", -270, 60, -580, 0, 1.8 }, { "VineHoop", 190, 90, -560, -25, 3 }, { "LeafIsle", 330, 205, -560, 30, 4.4 } } },
	{ Skies = { "Starsea" }, Air = RGB(130, 226, 220), Far = { { "GreatPearl", -260, 60, -580, 20, 2.8 }, { "TideRing", 190, 90, -560, -25, 3 }, { "ReefIsle", 330, 205, -560, 30, 3.8 } } },
	{ Skies = { "First" }, Air = RGB(255, 240, 220), Far = { { "NewbornSun", -260, 90, -580, 0, 2.6 }, { "HaloRing", 190, 90, -560, -25, 3 }, { "FirstIsle", 330, 205, -560, 30, 3.8 } } },
}

-- the endings, in beats: Hero = the first picture of the two, Count = the number sets off, Race = it still climbs (a rare pet's
-- takes long: he goes from one act to the other), Stop = it seems to have stopped, Land = it lands, Then = some seconds after that. A beat = { his act (Flight/BodyPose), Pet = the pet's answer, Mark = marks at
-- his head, PetMark = at the pet's }. Near = how far from the pet's side he waits, studs (else at his mark); Land.Near = he runs
-- up to it; Land.Leap = it jumps at him (no pet that would fill the picture: Small). Low = the act for a pet he has to kneel to.
-- Up = the two of them look up at the number until it lands. Side -1 = the lens goes round them the other way, and comes down from
-- higher up (never to his left: there his wings stand before him)
-- Each is a little story with a temper of its own, and no act is in two of them
local ENDS: { any } = {
	-- the dancer: ole, sways with the ticks, turns on his toes, is stuck in mid-step, and lets go
	{ Name = "joy", Hero = { "danceOle", Pet = "perk" }, Count = { "danceSway", Up = true }, Race = { "spinRound", Up = true }, Stop = { "danceStuck", Mark = "sweat" }, Land = { "danceDisco", Pet = "hop", PetMark = "hearts" } },
	-- the tired one: stretches, holds a hand out to it, nods off on his feet, and has found his pillow
	{ Name = "hug", Near = 2, Side = -1, Hero = { "tiredYawn", Pet = "perk" }, Count = { "reachToPet", Pet = "nuzzle" }, Race = { "tiredNod", Up = true }, Land = { "hugPet", Low = "hugSmall", Near = 0.8, Pet = "nuzzle", PetMark = "hearts" } },
	-- the clumsy one: trips over his feet, dusts himself off as if nothing had been, jumps after the number, and is bowled over
	{ Name = "bowled", Near = 1.8, Small = true, Hero = { "clumsyTrip", Pet = "perk" }, Count = { "dustOff", Pet = "lean" }, Race = { "reachUpTiptoe", Up = true }, Land = { "bowledOver", Leap = true, Pet = "hop", Mark = "stars" } },
	-- the one who has to sit down: fans himself, his heart, his head goes round, and his legs give way
	{ Name = "relief", Side = -1, Hero = { "reliefFan", Pet = "perk" }, Count = { "chestPat", Up = true }, Race = { "dizzy", Up = true }, Stop = { nil, Mark = "sweat" }, Land = { "kneesGiveWay", Pet = "hop" }, Then = { "wipeEyes", After = 1.6, Pet = "nuzzle", PetMark = "hearts" } },
	-- the proud one: hands on his hips, polishes his nails, waits with folded arms, drops them all, and leaps after all
	{ Name = "cheer", From = 2, Hero = { "proudHips", Pet = "hop" }, Count = { "proudNails", Up = true }, Race = { "proudFold", Up = true, Pet = "perk" }, Stop = { "proudDrop", Mark = "sweat" }, Land = { "airPunch", Pet = "trick" } },
	-- the one who cannot believe it: looks twice, pinches himself, no and no again, and slaps his knee
	{ Name = "belly", From = 3, Near = 2.6, Side = -1, Hero = { "doubtTwice", Pet = "hop", Mark = "shock" }, Count = { "doubtPinch", Pet = "lean", Up = true }, Race = { "doubtNo", Up = true }, Land = { "slapKnee", Pet = "trick" } },
	-- the one who does the sum: that one there, on his fingers, on his toes, and has got it
	{ Name = "clap", From = 4, Near = 2.6, Hero = { "pointAtIt", Pet = "perk" }, Count = { "sumFingers" }, Race = { "sumToes", Up = true, Pet = "perk" }, Land = { "sumGotIt", Pet = "hop", PetMark = "hearts" } },
	-- the shy one: cannot look, turns the tip of one foot in the ground, begs on his knees, peeps over his sleeve, and for once bursts out
	{ Name = "shy", From = 5, Side = -1, Hero = { "cantLook", Pet = "perk" }, Count = { "shyToe", Up = true }, Race = { "shyPlead", Up = true }, Stop = { "shySleeve", Mark = "sweat" }, Land = { "shyBurst", Pet = "trick" } },
}

-- animals that dig; the flyers and the big ones are told by PetsConfig
local DIGS = { StaticHedgehog = true, DustArmadillo = true, CoilSnail = true, CloverLadybug = true, StarHamster = true, WindBunny = true, MoonRabbit = true, PrismFox = true, SparkWolf = true, CinderSalamander = true, MagmaHound = true, MechaDog = true }

function M.Exits(env: any): { string }
	local id = env.SpeciesId
	if env.Tier > 4 then
		return { "own" }
	elseif DIGS[id] then
		return { "dig", "peek", "own", "break" }
	elseif PetsConfig.Get(id) and PetsConfig.Get(id).Flying then
		return { "burst", "own", "peek" }
	elseif (PetsConfig.Footprint[id] or 8) >= 12 then
		return { "break", "own", "burst" }
	end
	return { "peek", "own", "break", "burst" }
end

local function pictures(): any -- (looked up at every film: a test puts a newer one in)
	return require((script.Parent :: Instance):FindFirstChild("LastPictures") :: ModuleScript)
end

local turn: { [string]: number } = {} -- N of each rarity
local last: { Exit: string?, End: string? } = {} -- what the last film showed

function M.For(env: any, want: any?): any
	local q = want or {}
	local best = tonumber(Players.LocalPlayer:GetAttribute("BestZone")) or 0
	local def = PetsConfig.Get(env.SpeciesId)
	local n = tonumber(q.N) or (turn[env.Rarity] or math.random(0, 23)) + 1
	turn[env.Rarity] = n
	-- the next one of the list that was not shown last
	local function pick(list: { any }, k: number, was: any): any
		local one = list[k % #list + 1]
		return if one == was and #list > 1 then list[(k + 1) % #list + 1] else one
	end
	local exit = q.Exit or pick(M.Exits(env), n, last.Exit)
	local ends = {}
	for _, e in ENDS do
		if e.Name == q.End then
			ends = { e }
			break
		elseif best >= (e.From or 0) and not (e.Small and env.PetSize.Y > 6.5) then
			table.insert(ends, e)
		end
	end
	local ending = pick(ends, n + n // #ends, last.End) -- (a step on every round: the same two do not always meet)
	last.Exit, last.End = exit, ending
	local zone = math.clamp(math.floor(tonumber(q.Zone) or (def and def.Section) or best), 1, #PLACES)
	local place = PLACES[zone]
	return { N = n, Exit = exit, End = ending, Zone = zone, Place = place, Way = q.Way, Hush = q.Hush, Last = q.Last or pictures().Pick(env),
		Sky = if env.Tier == 1 or n % 2 == 1 then place.Skies[(n // 2) % #place.Skies + 1] else nil } -- a Common's sky is always the section's, the others' every second time
end

-- the place ------------------------------------------------------------------------------------------------------------------

-- the section's landmarks, behind the storm until it opens
function M.Far(env: any)
	for i, c in env.Take.Place.Far do
		if not (env.Phone and i == 2) then
			env.Prop(c[1], CFrame.new(c[2], c[3], c[4]) * CFrame.Angles(0, math.rad(c[5]), 0), c[6])
		end
	end
	if env.Take.Sky then
		env.Set.Preload({ env.Take.Sky })
	end
end
function M.Sky(env: any, own: string): string
	return env.Take.Sky or own
end
-- a colour of the world's own far things, in the section's air
function M.Tone(env: any, own: Color3): Color3
	return if env.Take.Sky then own:Lerp(env.Take.Place.Air, 0.45) else own
end
function M.Light(env: any, own: { [string]: any }): { [string]: any }
	if not env.Take.Sky then
		return own
	end
	local air, v = env.Take.Place.Air, table.clone(own)
	v.AtmosphereColor, v.AtmosphereDecay = air, air:Lerp(Color3.new(), 0.3)
	v.Ambient, v.OutdoorAmbient = v.Ambient:Lerp(air, 0.16), v.OutdoorAmbient:Lerp(air, 0.24)
	return v
end

-- the ending -----------------------------------------------------------------------------------------------------------------

-- how far a pet reaches to him once it has turned to him: he holds its body, its tail or fan and its wings are behind it
local TO_HIM = V(math.cos(0.8), 0, -math.sin(0.8)) -- in its own space
local function reach(env: any): number
	local home: CFrame, far = env.Pet:GetPivot(), 0
	for _, part in env.Pet:GetDescendants() do
		if part:IsA("BasePart") and part.Transparency < 1 then
			local behind = part.Name:find("^Tail") or part.Name:find("^Wing") and env.SpeciesId ~= "ZephyrDragonfly" -- (its wings lie level, at his height)
			if not behind then
				local at = home:ToObjectSpace(part.CFrame)
				far = math.max(far, at.Position:Dot(TO_HIM) + 0.5 * at:VectorToObjectSpace(TO_HIM):Abs():Dot(part.Size))
			end
		end
	end
	return far
end

-- `near` studs beside the pet. At arm's length he stands right by it, else a step behind it with his chest half to the lens, as an
-- actor does: his face shows, and both hands
local function spot(env: any, near: number): CFrame
	local s, p = env.PetSize, env.Marks.Pet
	local by = near < 1.4
	local half = 0.5 * math.max(s.X, s.Z)
	local at = p + V(-(if by then math.min(half, reach(env)) else half) - near, 0, if by then 0 else -1.2)
	return CFrame.lookAt(at, at + V(1, 0, if by then 0.3 else 0.7))
end

function M.Dress(Kit: any, env: any, o: any)
	local take = env.Take
	local e = take.End
	local A = env.Marks.Avatar
	local function eyes(): Vector3
		local at = if take.Spot then take.Spot.Position else A
		return at + V(0, env.Avatar.Height * 0.86, 0)
	end
	local function crown(): Vector3 -- over the pet's head
		return env.At((take.PetAt or env.Marks.Pet) + V(0, env.PetSize.Y * 0.8, 0.3))
	end
	local function each() -- they look at each other
		env.PetLook(eyes())
		env.Gaze(function(): Vector3
			return (take.PetAt or env.Marks.Pet) + V(0, env.PetSize.Y * 0.6, 0)
		end)
	end
	local function play(b: any)
		if not b then
			return
		end
		if b.Up then
			local number = env.Marks.Pet + V(0.5 * env.PetSize.X + 5, 4.5, 3) -- where it stands in the picture
			env.PetLook(number)
			env.Gaze(number)
		elseif b == e.Hero or b == e.Land then
			each()
		end
		if b[1] then
			local act = if b.Low and env.PetSize.Y < 4.6 then b.Low else b[1]
			Kit.Act(env, act, 0.25)
			if FACE[act] then
				env.Face(FACE[act])
			end
		end
		if b.Near and not take.Live then
			take.Run = { t = 0, secs = 0.32, from = take.Spot or CFrame.lookAt(A, env.Marks.Pet), to = spot(env, b.Near) }
		end
		if (b.Near or b.Leap) and not take.Live then
			take.Turn, take.Leap = 0, b.Leap
		end
		if b.Pet == "trick" then
			env.PetTrick()
		elseif b.Pet then
			env.PetPose(b.Pet, 1.4)
		end
		if b.Mark then
			env.Mark(b.Mark)
		end
		if b.PetMark then
			env.Mark(b.PetMark, crown)
		end
	end
	local told: { [string]: boolean } = {}
	env.OnBeat = function(beat: string)
		if told[beat] then
			return
		end
		told[beat] = true
		play(e[beat])
		if beat == "Count" and env.Tier > 4 then
			for i = 1, 3 do
				env.After(1.45 * i, function()
					if not told.Stop and not told.Land then
						play(if i % 2 == 1 then e.Race else e.Count)
					end
				end)
			end
		elseif beat == "Land" and e.Then then
			env.After(e.Then.After, function()
				play(e.Then)
			end)
		end
	end
	table.insert(o.Cues, { if o.LookUp then "two" else "hero", 0, Do = function() -- (from Legendary up `hero` is what he sees himself, from its foot: LookUp)
		take.Spot = if e.Near or env.Tier <= 6 then spot(env, e.Near or 2.9) else CFrame.lookAt(A, A + V(1, 0, 0.7))
		play(e.Hero)
	end })
	table.insert(o.Cues, { "hero", 0.3, Do = function() -- its signature move, in the picture that is its own: in most last ones he sits on it or it on him
		if o.LookUp then
			return -- the giant does it there
		end
		env.PetLook(env.Marks.Pet + V(3, env.PetSize.Y * 0.8, 24)) -- to the lens side: a hound breathed its fire over him
		env.PetMove(true)
	end })
	if e.Side == -1 and env.Tier <= 4 then -- (the higher worlds set the sky behind the pet for the lens they have)
		for _, name in { "hero", "two" } do
			local c = o.Shots[name].Cam
			c[1], c[2] = c[2] + V(0, 2.2, 0), c[1]
		end
	end
	pictures().Dress(Kit, env, o)
end

function M.Step(env: any, dt: number)
	local take = env.Take
	if take.Live then -- the last picture is on, and is one of LastPictures'
		pictures().Step(env, dt)
		return
	end
	local run = take.Run
	if run then
		run.t = math.min(1, run.t + dt / run.secs)
		take.Spot = run.from:Lerp(run.to, run.t * run.t * (3 - 2 * run.t))
	end
	if take.Spot then
		env.AvatarAt(take.Spot)
	end
	if take.Turn then -- it turns to him, or crouches for a tenth of a second and is in his arms
		take.Turn = math.min(1, take.Turn + dt / 0.42)
		local u = math.clamp((take.Turn - 0.24) / 0.76, 0, 1)
		take.PetAt = env.Marks.Pet + (if take.Leap then V(-1.5 * u, 6.8 * u * (1 - u), 0.3 * u) else Vector3.zero)
		env.PetAt(CFrame.lookAt(take.PetAt, take.PetAt + V(-math.sin(0.8 * u), 0, math.cos(0.8 * u))))
	end
end

return M
