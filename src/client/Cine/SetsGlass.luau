--!nocheck
-- Cine/SetsGlass (docs/SET_FILMS.md "12 Astral Glass"): "The frozen second". He shoots like a comet at the greatest window there is, sticks to its middle pane
-- like a fly to a windscreen, and it bursts; in that instant time stops. 57 panes, splinters, his old feathers and a drop hang in the air without a sound. Only
-- he can move. He walks over them as over stones in a brook, ducks, pokes one and it turns away ringing. In the largest he finds himself, and that one opens
-- wings he does not have. He starts back, looks at his own back, comes close, lays his finger on its finger, and time runs backwards: every pane flies home, and
-- the nine from the middle whirl round him and are his wings. The last three still hang; each shows a number before it goes home. Then time goes on.
-- Every place here is a function of film.T: that is why time can slow, stand and run back, and a skip be right.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local X = { Slot = "Glass", Once = true }
local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, UP = Color3.new(1, 1, 1), Vector3.yAxis
local rgb = Color3.fromRGB
local STARLIGHT, PALE, MINT = rgb(255, 246, 214), rgb(226, 244, 255), rgb(128, 210, 204)

do -- this film's own poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	for name, p in {
		-- he shoots along like a comet, sees himself come and tries to stop in the air
		glassDash = { Neck = D(40), LArm = D(172, 0, -8), RArm = D(158, 0, 12), LElbow = D(4), RElbow = D(14), LLeg = D(-4, 0, -4), RLeg = D(6, 0, 4), LKnee = D(-4), RKnee = D(-18) },
		glassBrakeA = { Waist = D(14), Neck = D(8), LArm = D(100, 0, -70), RArm = D(52, 0, 96), LElbow = D(30), RElbow = D(24), LLeg = D(72, 0, -14), RLeg = D(44, 0, 20), LKnee = D(-34), RKnee = D(-62) },
		glassBrakeB = { Waist = D(18), Neck = D(4), LArm = D(48, 0, -100), RArm = D(104, 0, 66), LElbow = D(26), RElbow = D(34), LLeg = D(46, 0, -20), RLeg = D(74, 0, 12), LKnee = D(-64), RKnee = D(-30) },
		-- flat on the pane, from top to toe
		glassSplat = { Waist = D(2), Neck = D(2, 10, 14), LArm = D(178, 0, -58), RArm = D(180, 0, 74), LElbow = D(6), RElbow = D(4), LLeg = D(2, 0, -34), RLeg = D(4, 0, 24), LKnee = D(-4), RKnee = D(-10) },
		-- through it behind his guard; then one eye, then both, then he lets himself down
		glassGuard = { Root = D(-8), Waist = D(-26), Neck = D(-20), LArm = D(104, 0, 20), RArm = D(94, 0, -16), LElbow = D(72), RElbow = D(84), LLeg = D(92, 0, -4), RLeg = D(58, 0, 8), LKnee = D(-104), RKnee = D(-96) },
		glassPeek = { Root = D(-4), Waist = D(-10), Neck = D(6, 0, 12), LArm = D(70, 0, -26), RArm = D(58, 0, 14), LElbow = D(84), RElbow = D(74), LLeg = D(62, 0, -8), RLeg = D(26, 0, 10), LKnee = D(-84), RKnee = D(-60) },
		glassHang = { Waist = D(6), Neck = D(10), LArm = D(26, 0, -72), RArm = D(16, 0, 62), LElbow = D(28), RElbow = D(38), LLeg = D(14, 0, -9), RLeg = D(-12, 0, 10), LKnee = D(-30), RKnee = D(-22) },
		-- on glass one walks as on ice that may not hold
		glassStepA = { RootDrop = V(0.05), Waist = D(-4, 8, 0), Neck = D(-8), LArm = D(-22, 0, -72), RArm = D(34, 0, 30), LElbow = D(24), RElbow = D(18), LLeg = D(40, 0, -3), RLeg = D(-24, 0, 3), LKnee = D(-22), RKnee = D(-18) },
		glassStepB = { RootDrop = V(0.05), Waist = D(-4, -8, 0), Neck = D(-8), LArm = D(24, 0, -84), RArm = D(-30, 0, 26), LElbow = D(18), RElbow = D(24), LLeg = D(-24, 0, -3), RLeg = D(40, 0, 3), LKnee = D(-18), RKnee = D(-22) },
		glassDuck = { RootDrop = V(0.44), Waist = D(-48), Neck = D(26, -34, 0), LArm = D(-46, 0, -34), RArm = D(4, 0, 34), LElbow = D(20), RElbow = D(46), LLeg = D(84, 0, -10), RLeg = D(44, 0, 10), LKnee = D(-92), RKnee = D(-100) },
		glassLeap = { Waist = D(-8), Neck = D(8), LArm = D(30, 0, -104), RArm = D(40, 0, 96), LElbow = D(20), RElbow = D(26), LLeg = D(58, 0, -6), RLeg = D(-36, 0, 6), LKnee = D(-40), RKnee = D(-50) },
		glassPoke = { Waist = D(-8, 20, 0), Neck = D(-2, -14, 12), LArm = D(-26, 0, -20), RArm = D(86, 0, -4), LElbow = D(58), RElbow = D(4), LLeg = D(12, 0, -6), RLeg = D(-12, 0, 6), LKnee = D(-16), RKnee = D(-6) },
		glassPoked = { Waist = D(8, 6, 0), Neck = D(10, 0, -12), LArm = D(20, 0, -36), RArm = D(52, 0, 26), LElbow = D(62), RElbow = D(106), LLeg = D(10, 0, -8), RLeg = D(-6, 0, 8), LKnee = D(-12), RKnee = D(-8) },
		-- before the one he finds in the glass
		glassSeen = { Waist = D(-3), Neck = D(-4, 0, 4), LArm = D(4, 0, -16), RArm = D(8, 0, 14), LElbow = D(16), RElbow = D(24), LLeg = D(4, 0, -6), RLeg = D(-3, 0, 6), LKnee = D(-6), RKnee = D(-4) },
		glassTilt = { Waist = D(-2, 0, 4), Neck = D(-2, 0, 15), LArm = D(6, 0, -16), RArm = D(26, 0, 66), LElbow = D(20), RElbow = D(100), LLeg = D(-3, 0, -7), RLeg = D(3, 0, 8), LKnee = D(-8), RKnee = D(-4) },
		glassStart = { RootDrop = V(0.14), Waist = D(20), Neck = D(-10), LArm = D(70, 0, -44), RArm = D(58, 0, 52), LElbow = D(64), RElbow = D(74), LLeg = D(44, 0, -10), RLeg = D(-30, 0, 12), LKnee = D(-42), RKnee = D(-30) },
		glassBack = { Waist = D(4, 34, 0), Neck = D(-12, 48, 0), LArm = D(-52, 0, -20), RArm = D(12, 0, 30), LElbow = D(56), RElbow = D(48), LLeg = D(6, 0, -8), RLeg = D(-6, 0, 8), LKnee = D(-10), RKnee = D(-8) },
		glassLean = { Waist = D(-26), Neck = D(16, 0, 10), LArm = D(-30, 0, -26), RArm = D(-22, 0, 30), LElbow = D(18), RElbow = D(24), LLeg = D(20, 0, -6), RLeg = D(-20, 0, 6), LKnee = D(-24), RKnee = D(-8) },
		glassTouch = { Waist = D(-8, 12, 0), Neck = D(2, -8, 6), LArm = D(-10, 0, -18), RArm = D(88, 0, 4), LElbow = D(20), RElbow = D(6), LLeg = D(14, 0, -6), RLeg = D(-14, 0, 6), LKnee = D(-18), RKnee = D(-6) },
		-- the glass takes him up; it closes; it opens
		glassLift = { Waist = D(12), Neck = D(16), LArm = D(20, 0, -70), RArm = D(8, 0, 62), LElbow = D(20), RElbow = D(28), LLeg = D(-8, 0, -6), RLeg = D(16, 0, 8), LKnee = D(-16), RKnee = D(-46) },
		glassShut = { Waist = D(-20), Neck = D(-24), LArm = D(46, 0, 30), RArm = D(40, 0, -30), LElbow = D(84), RElbow = D(88), LLeg = D(34, 0, 2), RLeg = D(20, 0, -2), LKnee = D(-62), RKnee = D(-50) },
		glassOpen = { Waist = D(20), Neck = D(10), LArm = D(-26, 0, -58), RArm = D(-26, 0, 58), LElbow = D(12), RElbow = D(12), LLeg = D(-12, 0, -8), RLeg = D(4, 0, 9), LKnee = D(-34), RKnee = D(-14) },
		-- over one shoulder, over the other, and then he tries them
		glassLeft = { Waist = D(6, 30, 4), Neck = D(-4, 26, 6), LArm = D(-10, 0, -50), RArm = D(30, 0, 34), LElbow = D(20), RElbow = D(56), LLeg = D(16, 0, -8), RLeg = D(-10, 0, 9), LKnee = D(-34), RKnee = D(-22) },
		glassRight = { Waist = D(8, -30, -4), Neck = D(6, -26, -6), LArm = D(6, 0, -16), RArm = D(-12, 0, 54), LElbow = D(34), RElbow = D(22), LLeg = D(-8, 0, -8), RLeg = D(20, 0, 9), LKnee = D(-20), RKnee = D(-42) },
		glassTry = { Waist = D(14), Neck = D(18), LArm = D(36, 0, -84), RArm = D(36, 0, 84), LElbow = D(26), RElbow = D(26), LLeg = D(-6, 0, -12), RLeg = D(10, 0, 12), LKnee = D(-44), RKnee = D(-20) },
		-- a window? what window? his hands behind his back, his eyes on the ceiling
		glassWho = { Waist = D(7), Neck = D(0, 0, 9), LArm = D(-40, 0, 14), RArm = D(-40, 0, -14), LElbow = D(8), RElbow = D(8), LLeg = D(3, 0, -9), RLeg = D(-3, 0, 9), LKnee = D(-3), RKnee = D(-3) },
		glassGlance = { Waist = D(-8, 12, 0), Neck = D(-14, 12, -6), LArm = D(-14, 0, -30), RArm = D(-38, 0, -10), LElbow = D(28), RElbow = D(8), LLeg = D(6, 0, -9), RLeg = D(-4, 0, 9), LKnee = D(-10), RKnee = D(-3) },
		glassSoft = { RootDrop = V(0.24), Waist = D(-14), Neck = D(8), LArm = D(-18, 0, -56), RArm = D(-18, 0, 56), LElbow = D(18), RElbow = D(18), LLeg = D(44, 0, -8), RLeg = D(28, 0, 8), LKnee = D(-66), RKnee = D(-56) },
	} do
		BodyPose.POSES[name] = p
	end
end

-- key times in scene seconds; a beat the short cut leaves out lies before 0
local WHOLE = { splat = 1.9, burst = 2.35, still = 2.85, peek = 3.3, hang = 3.75, walk = 4.45, hop = 5.2, duck = 5.52, poke = 6.35, poked = 6.51, leap = 6.95, mirror = 7.5, open = 8.35, back = 8.9, close = 10.05, touch = 10.95,
	rewind = 11.4, shut = 13.25, snap = 13.55, slow = 0.9, look = { 14.02, 15.2 }, stats = { 14.45, 15.6, 16.7 }, hero = 17.75, Length = 20.4 }
local SHORT = { splat = -9, burst = 1, still = 1.35, peek = 1.5, hang = 1.85, walk = -9, hop = -9, duck = -9, poke = -9, poked = -9, leap = -9, mirror = 2.4, open = 2.5, back = -9, close = 2.4, touch = 3.1,
	rewind = 3.38, shut = 4.25, snap = 4.4, slow = 0.2, look = { 4.42, 4.6 }, stats = { 5, 5.38, 5.76 }, hero = 6.16, Length = 7.7 }

-- ---------------------------------------------------------------------------------------------------------------------------------- places
-- the window stands in z = 0, its middle at C; outside is +Z, the hall -Z
local C, HALL, AWAY = V(0, 10, 0), CF(0, 0, -64), CF(0, -700, 0)
local MID = { Heart = V(0, 0, 0), Petal = V(0, 11.04, 0), Shield = V(0, 24.75, 0), Dart = V(0, 32, 0), Arch = V(-4.341, 38.25, 0) } -- tools/art/wing_sets_glass.py, HOME
local HANG, STAGE, HIGH = V(0, 8.6, -14.5), V(-19.3, 5.2, -18.2), V(0, 6.2, -15) -- where the burst leaves him, where he stands before the mirror, where the wings come to him
local GLASS = -14.12 -- z of the mirror's face
local HUES = { rgb(255, 214, 120), rgb(255, 150, 136), rgb(255, 124, 212), rgb(190, 118, 255), rgb(122, 134, 255), rgb(84, 190, 255), rgb(96, 232, 226) } -- from the window's top round to its foot
-- every pane: which one, its degrees from the top, 1 = the other way round, and how it hangs while time stands: x, y, z, its turns, its size (1)
local PANES = {
	{ "Heart", 0, 0, -3, 20.8, -17, -32, 24, 10 }, { "Petal", 0, 0, -3.4, 6.7, -18.2, 90, 0, 12 }, { "Petal", 45, 0, -10.6, 5.6, -19.4, 88, 4, -10 }, { "Petal", 90, 0, -19.3, 4.5, -19.6, 90, 0, 4 },
	{ "Petal", 135, 0, -10.2, 14.5, -17.8, 60, 16, 74, 0.9 }, { "Petal", 180, 0, -15.9, 10.3, -19.6, 4, 84, 6, 0.6 }, { "Petal", 225, 0, -9.5, 19.5, -8.5, -24, 18, -28 }, { "Petal", 270, 0, 5.4, 4.6, -8.2, 34, 24, 40 },
	{ "Petal", 315, 0, 7.4, 17.8, -10.5, -30, -26, 24 }, { "Shield", 22.5, 0, 10.1, 37.1, -11.7, 36, 1, -21 }, { "Shield", 67.5, 0, 26, 21.8, -13.2, 6, -36, -57 }, { "Shield", 112.5, 0, 25.5, -0.9, -2.5, 1, -9, -114 },
	{ "Shield", 157.5, 0, 10.8, -15.6, -2.5, -14, 4, -149 }, { "Shield", 202.5, 0, -10.6, -15.5, -2.5, -8, 13, 162 }, { "Shield", 247.5, 0, -19.3, 13.4, -13.5, 0, 0, 0 }, { "Shield", 292.5, 0, -31, 26.5, -7, 22, 30, 74 },
	{ "Shield", 337.5, 0, -10.4, 36.5, -5.5, 20, 5, 31 }, { "Dart", 0, 0, 1.5, 44.5, -9.5, 24, 10, 8 }, { "Dart", 45, 0, 25.4, 34.6, -9, 18, -24, -30 }, { "Dart", 90, 0, 36.7, 10.5, -8.8, -13, -19, -91 },
	{ "Dart", 135, 0, 22, -13.4, -2.5, 2, -13, -132 }, { "Dart", 180, 0, 0.3, -23, -2.5, -10, -2, 173 }, { "Dart", 225, 0, -23.6, -13.8, -2.5, 0, 16, 143 }, { "Dart", 270, 0, -33.2, 10.5, -5.4, -6, 45, 97 },
	{ "Dart", 315, 0, -25.4, 34.4, -9, 20, 22, 34 }, { "Arch", 11.25, 0, 2.9, 51.3, -4.3, 14, 9, -2 }, { "Arch", 11.25, 1, 12.2, 50.5, -1.9, -165, 14, -161 }, { "Arch", 33.75, 0, 18.9, 45.5, -2.1, 14, -6, -37 },
	{ "Arch", 33.75, 1, 25.8, 40.1, -1.9, -153, 2, -159 }, { "Arch", 56.25, 0, 15.5, 22.5, -43, 24, 30, -50 }, { "Arch", 56.25, 1, 36.4, 28.4, -4.4, -160, 25, -123 }, { "Arch", 78.75, 0, 37.4, 22.3, -1.9, -9, -28, -74 },
	{ "Arch", 78.75, 1, 40.9, 13.7, -12.3, -170, 56, -112 }, { "Arch", 101.25, 0, 41.3, 7.6, -10.1, -3, -64, -107 }, { "Arch", 101.25, 1, 36.9, -2.6, -2.5, 173, 20, -92 }, { "Arch", 123.75, 0, 36.9, -8.9, -1.9, -10, -8, -116 },
	{ "Arch", 123.75, 1, 25, 6.5, -45, -20, -34, 64 }, { "Arch", 146.25, 0, 24.8, -21, -2.5, -15, -6, -141 }, { "Arch", 146.25, 1, 18.1, -26.6, -2.4, 179, 15, -34 }, { "Arch", 168.75, 0, 12, -30, -2.5, -13, 7, -166 },
	{ "Arch", 168.75, 1, 2.7, -29.7, -2.5, 161, 11, -18 }, { "Arch", 191.25, 0, -2.5, -30.7, -2.5, -16, 8, 169 }, { "Arch", 191.25, 1, -12.9, -27, -2.5, 174, 7, -3 }, { "Arch", 213.75, 0, -18.6, -26.5, -2.2, -3, 15, 132 },
	{ "Arch", 213.75, 1, -26, -21.3, -2.5, 169, -15, 46 }, { "Arch", 236.25, 0, -29.9, -16.4, -2.5, -1, 9, 138 }, { "Arch", 236.25, 1, -31, 6, -42, 14, 40, -30 }, { "Arch", 258.75, 0, -39.2, -2.7, -2.3, -8, 8, 104 },
	{ "Arch", 258.75, 1, -41.1, 6.1, -9.1, 157, -51, 51 }, { "Arch", 281.25, 0, -40.9, 12.4, -4.1, 6, 30, 71 }, { "Arch", 281.25, 1, -40, 23.6, -2.4, 176, -13, 109 }, { "Arch", 303.75, 0, -36.4, 29.8, -3.4, 4, 27, 43 },
	{ "Arch", 303.75, 1, -24, 24.5, -40, -26, -28, 20 }, { "Arch", 326.25, 0, -24.6, 39.2, -2.7, 5, 13, 20 }, { "Arch", 326.25, 1, -18, 47, -3, -160, -1, 144 }, { "Arch", 348.75, 0, -13.1, 49.2, -2.7, 32, -2, 4 },
	{ "Arch", 348.75, 1, -4.3, 53.2, -8.4, -127, 4, 164 },
}
-- what else hangs there: x, y, z, its turns, its size, the degrees its colour has (none = a feather of his old pair)
local BITS = {
	{ 7.4, 4.9, -17.1, -69, 145, 89, 0.89, 129 }, { -9.5, 4.3, -22.9, 145, -127, -65, 1.12, 235 }, { 15, 7.5, -14.3, -140, 63, -147, 0.71, 103 }, { -3.6, 18.2, -32.3, 116, -60, 14, 1.15, 333 }, { 8.9, 25.1, -19.9, 24, 148, 74, 1.23, 32 }, { -8.4, 3.6, -10.9, 13, 12, -67, 1.27, 199 },
	{ -17.7, 4.7, -11.3, 161, 25, -61, 1, 237 }, { 9.5, 18, -24.6, 168, -167, 135, 0.82, 53 }, { 3.3, 27.9, -16.2, -54, 114, -27, 1.27, 11 }, { 7.2, 10.6, -28.6, -54, -92, 22, 1.16, 93 }, { -10.6, 5.3, -11.3, -152, 172, -24, 0.87, 207 }, { 0.9, 3, -9.6, -89, 5, -137, 0.54, 178 },
	{ 13.5, 1.8, -20.5, 126, 101, -114, 0.8, 124 }, { -5, 1.8, -9.7, -72, -179, 169, 1.27, 189 }, { 10.6, 3.2, -8.3, 19, -69, 59, 0.88, 156 }, { 0.9, 5.1, -12, 48, -132, 58, 0.66, 177 }, { -21.8, 3.5, -11, 177, 139, 11, 0.74, 234 }, { -8.9, 31.7, -8.8, -137, -4, -85, 0.62, 337 },
	{ -1.3, 7.5, -31, -120, -125, -76, 0.99, 200 }, { 25.2, 9.6, -8.9, 166, 156, -107, 0.87, 93 }, { -5.6, 4.5, -18.5, 157, -55, 53, 0.94, 201 }, { -11.1, 14.1, -15.3, 141, -164, 136, 0.88, 286 }, { 5.7, 22.2, -15.4, 178, -38, 68, 0.74, 27 }, { 24.9, 33.3, -5.4, -90, 15, 88, 0.75, 48 },
	{ 4.1, 23.5, -23.9, -173, 76, 39, 0.76, 18 }, { 1, 6.3, -31.1, -67, 22, 62, 0.59, 168 }, { 6.7, 1.7, -16, 5, 80, -103, 0.53, 151 }, { -22.8, 30.7, -9.9, -99, -108, 76, 0.6, 311 }, { 19.3, 6, -6.2, -63, -85, 7, 1.17, 128 }, { 10.6, 4.6, -16.9, 114, -96, -98, 0.58, 150 },
	{ 11.9, 9.3, -30.8, -140, 56, 176, 1.24, 98 }, { 22.3, 16.6, -9, -151, 80, 4, 1.04, 76 }, { 6.8, 19.2, -29, -4, 97, -150, 0.59, 40 }, { -0.2, 5.3, -9.5, 132, -90, 84, 0.67, 180 }, { 4, 2.8, -9.2, 44, -4, -28, 0.6, 171 }, { 18.4, 5.6, -9.6, 152, 8, 4, 0.88, 140 },
	{ -10.2, 5.4, -8.4, -69, -170, 155, 0.81, 199 }, { 1.3, 2.8, -13.7, -95, 79, -25, 1.3, 176 }, { -22.1, 35.7, -5.6, 94, 53, -70, 0.81, 318 }, { 3.4, 44.3, -9.1, -14, 81, -152, 0.92, 6 }, { 4.9, 6.5, -10.9, -105, -149, 14, 0.85, 169 }, { -26.3, 6, -9, 40, -61, -129, 0.72, 232 },
	{ -7.2, 5.5, -18.6, -75, 158, 98, 0.78, 216 }, { 1.7, 2.6, -35.6, 106, -147, 159, 0.78, 168 }, { -7.7, 1.6, -15.9, 21, -3, 55, 0.81, 214 }, { -3.5, 37.3, -8.6, 151, 94, 75, 0.54, 352 }, { -0.9, 6.7, -21.5, -43, 114, 115, 0.54, 191 }, { 25.4, 14.6, -11.6, 133, 111, 66, 0.7, 82 },
	{ 22.9, 6.5, -10.2, 167, -54, -46, 1.22, 101 }, { 14.1, 2.7, -7.4, 97, 73, -50, 0.69, 150 }, { 26.8, 18.9, -8, -119, 73, -12, 0.98, 74 }, { 11.5, 3.1, -17.2, 52, -172, -164, 0.87, 124 }, { -18.7, 16.3, -15.8, -7, 165, 131, 0.58, 286 }, { 3.2, 4.3, -20.3, -15, -67, 125, 0.91, 166 },
	{ -11.4, 37.5, -6.6, -22, 114, -21, 1.24, 337 }, { 9.5, 3.7, -9.2, 160, 85, 98, 1.04, 160 }, { -0.2, 17.4, -36.8, -144, 10, -63, 1, 358 }, { 16.9, 15.4, -14.4, 88, -129, -175, 0.95, 75 }, { -0.1, 6, -12.3, 110, 84, -180, 1.18, 180 }, { 18.1, 36.3, -8.6, -131, -164, 30, 0.86, 36 },
	{ -2.8, 14, -11.5, -88, 117, -8, 1 }, { 7.7, 14.4, -8.7, -111, -15, -172, 1 }, { 0.4, 16.6, -9.4, 113, 33, 155, 1 }, { -2.1, 17, -13.4, 28, -3, -176, 1 }, { 2, 13.3, -9.9, 29, 38, 42, 1 }, { -5.1, 11.7, -10.7, -127, 126, 136, 1 },
	{ -3, 10.1, -7.9, -86, 70, 72, 1 }, { 7.7, 9.6, -11.7, 162, 160, -18, 1 }, { -0.6, 15.8, -12.2, -11, 94, -82, 1 }, { 0.9, 13.8, -9.5, 151, -150, -146, 1 }, { 4.1, 15.1, -23, 24, -93, -180, 1 }, { -3.9, 18.2, -8.3, 85, -121, -87, 1 },
}
local DROPS = { { V(-2.8, 13.2, -17.1), 0.5 }, { V(-5.6, 14.6, -20.4), 0.7 }, { V(-16.5, 9.2, -25.5), 0.6 } }
-- his way over the panes: until when, where, how high he leaps to the next
local WALK = { { "walk", V(-1.8, 7.4, -18), 0 }, { "hop", V(-5.2, 7.4, -18.4), 0.8 }, { "duck", V(-8.4, 6.3, -19.2), 0 }, { "poke", V(-12.75, 6.3, -19.6), 0 }, { "poked", V(-12, 6.3, -19.7), 0 }, { "leap", V(-12, 6.3, -19.9), 1.9 }, { "mirror", STAGE, 0 } }
-- where the last three show their numbers, and which way they look
local SHOW = {
	whole = { CFrame.lookAt(V(-2.6, 13.8, -26), V(12.3, 12.2, -8.4)), CFrame.lookAt(V(6.3, 13.6, -24.8), V(-14.2, 12.2, -14)), CFrame.lookAt(V(11, 10.1, -17.5), V(-11, 11, -25.1)) },
	short = { CFrame.lookAt(V(6.1, 13.7, -5.7), V(-14.6, 12, -15.8)), CFrame.lookAt(V(9.7, 14, -20.2), V(-13.3, 11.4, -22.3)), CFrame.lookAt(V(11.1, 10.2, -15), V(-8.8, 10.7, -27.1)) },
}
local STATS = { { "Dart", 45 }, { "Dart", 315 }, { "Dart", 0 } }
local LAST = { { UDim2.fromScale(0.79, 0.37), -3 }, { UDim2.fromScale(0.835, 0.56), 2.5 }, { UDim2.fromScale(0.79, 0.75), -2.5 } } -- the cards beside him: three heights, three tilts
local WAIT = { LAST[1], { UDim2.fromScale(0.2, 0.28), -2 }, { UDim2.fromScale(0.2, 0.54), 2 } } -- until then: the first at the right, the others at the left, so that none goes past before him
local OUTSIDE = { ClockTime = 15, Brightness = 2.2, ExposureCompensation = 0, FogEnd = 9000, Ambient = rgb(100, 108, 146), OutdoorAmbient = rgb(110, 122, 162), AtmosphereDensity = 0, AtmosphereColor = rgb(170, 220, 240), AtmosphereDecay = rgb(60, 90, 150) }

local function out3(u)
	return 1 - (1 - u) ^ 2.6
end
local function over(u) -- 0 .. 1 with a little more on the way
	return 1 + 2.2 * (u - 1) ^ 3 + 1.2 * (u - 1) ^ 2
end
local function hue(deg)
	deg = math.abs((deg + 180) % 360 - 180) / 30
	local i = math.min(math.floor(deg), 5)
	return HUES[i + 1]:Lerp(HUES[i + 2], deg - i)
end

-- his soles in the set, looking along -Z, and whether something carries them
local function where(K, T)
	local hit = if K.splat > 0 then K.splat else K.burst
	if T < hit then
		local u = T / hit
		local b, q = smooth(span(T, hit - 0.45, hit)), 1 - u ^ 1.15
		return CF(-5 * q, 10.2 + 9 * q * q, 1.35 + 84 * q) * ANG(rad(14 * b - 78 * (1 - b)), 0, 0) * CF(0, -3, 0), false
	elseif T < K.burst then
		return CF(0, 7.2 - 0.5 * span(T, hit + 0.1, K.burst) ^ 2, 1.35), false
	elseif T < (if K.walk > 0 then K.walk else K.mirror) then
		local e, v = out3(span(T, K.burst, K.still)), if K.walk > 0 then smooth(span(T, K.hang, K.walk)) else 0
		return CF(V(0, 6.7, 1.2):Lerp(HANG, e) + (WALK[1][2] - HANG) * v) * ANG(0, rad(95 * v), 0), false
	elseif T < K.mirror then
		local i = 1
		while i < #WALK - 1 and T >= K[WALK[i + 1][1]] do
			i += 1
		end
		local a, b = WALK[i], WALK[i + 1]
		local u = span(T, K[a[1]], K[b[1]])
		local p = a[2]:Lerp(b[2], u) + UP * (4 * a[3] * u * (1 - u))
		if a[1] == "leap" then -- round the one he has poked
			p -= V(0, 0, 10.4 * u * (1 - u))
		end
		return CF(p) * ANG(0, rad(95 + 85 * smooth(span(T, K.leap + 0.15, K.mirror))), 0), a[3] == 0
	elseif T < K.rewind then
		local shy = if K.back > 0 then 1.9 else 0
		local z = -shy * smooth(span(T, K.back + 0.08, K.back + 0.3)) + (shy + 1.75) * smooth(span(T, K.close, math.min(K.close + 0.6, K.touch - 0.1)))
		return CF(STAGE + V(0, 0, z)) * ANG(0, math.pi, 0), true
	elseif T < K.hero then
		local v = smooth(span(T, K.rewind + 0.1, K.shut - 0.25))
		local arc = math.sin(math.pi * v)
		local t = math.max(T - K.snap, 0)
		local p = (STAGE + V(0, 0, 1.75)):Lerp(HIGH, v) + V(0, 2.2 * arc + 1.2 * (1 - math.exp(-5 * t)) + 0.3 * math.sin(2.2 * t), -5 * arc)
		return CF(p) * ANG(0, math.pi * (1 - smooth(span(T, K.rewind + 0.1, K.rewind + 0.5 * (K.shut - K.rewind)))), 0), false
	end
	local d = 1 - smooth(span(T, K.hero, K.hero + 0.5))
	return CF(0, 3.4 * d, -15), d <= 0
end

-- where a pane is, and its size
local function still(w, e, T) -- while time stands
	local K = w.K
	local u = out3(span(T, K.burst, K.still))
	local cf, t = e.home:Lerp(e.hang, u), if e.step then T - (K[e.step] or 0) else -1
	if e.step and K[e.step] > 0 and t > 0 then
		if e.step == "poke" then -- it turns, rises and rings on
			local far = 1 - math.exp(-1.1 * t)
			cf = CF(V(1.5, 9, 7.5) * far) * cf * ANG(0, rad(330 * far + 8 * t), 0)
		else -- one he has stepped on gives a little
			cf = CF(0, -0.5 * math.exp(-3.4 * t) * math.sin(9 * t), 0) * cf
		end
	end
	return cf, 1 + (e.small - 1) * u
end
local function paneAt(w, e, T)
	local K = w.K
	if T < K.burst then
		return e.home, 1
	elseif T < K.rewind then
		return still(w, e, T)
	elseif e.n then -- the nine from the middle: like the leaves of a book that stands open all round him, turning, until it shuts on his back
		local v = span(T, K.rewind + 0.02 * e.n, K.shut)
		if v >= 1 then
			return AWAY, 1
		end
		local from, k = still(w, e, K.rewind)
		local c = where(K, T).Position + V(0, 3.4, 0)
		k += (0.3 - k) * smooth(v)
		if e.n == 0 then
			return from:Lerp(CF(c + V(0, 9 * (1 - v), 1.2)) * ANG(0, 7 * v, 0), smooth(math.min(v * 2, 1))), k
		end
		local leaf = CF(c) * ANG(0, rad(45 * e.n + 560 * v ^ 1.7), 0) * CF(0, 3.2 * math.sin(e.n * 2.4) * (1 - v), -(9.5 * (1 - smooth(span(v, 0.15, 1))) + 4.3 * k + 0.2)) * ANG(0, math.pi / 2, 0)
		return from:Lerp(leaf, smooth(span(v, 0, 0.42))), k
	elseif e.stat then -- the last three hang on until their number is due
		local s = K.stats[e.stat]
		if T < s + 0.66 then
			local u = out3(span(T, s - 0.5, s))
			return e.hang:Lerp(w.show[e.stat], u) * ANG(0, 2 * math.pi * (1 - u), 0), 1 - 0.38 * u
		end
		local u = span(T, s + 0.66, s + 1) ^ 2
		return w.show[e.stat]:Lerp(e.home, u), 0.62 + 0.38 * u
	end
	local v = span(T, K.rewind + 0.1, K.rewind + (K.shut - K.rewind) * e.order) ^ 2.2
	return e.hang:Lerp(e.home, v) * ANG(0, 0, 2.1 * v * (1 - v) * e.spin), 1
end

-- ------------------------------------------------------------------------------------------------------------------------ the set
local function piece(m) -- a model and where its parts lie in it
	local q, at = { m = m, k = 1 }, m:GetPivot()
	for _, p in Sets.Parts(m) do
		table.insert(q, { p = p, rel = at:ToObjectSpace(p.CFrame), size = p.Size })
	end
	return q
end
local function put(b, q, cf, k)
	for _, e in ipairs(q) do
		if k ~= q.k then
			e.p.Size = e.size * k
		end
		table.insert(b.parts, e.p)
		table.insert(b.cfs, cf * (e.rel.Rotation + e.rel.Position * k))
	end
	q.k = k
end
local function move(b)
	if #b.parts > 0 then
		workspace:BulkMoveTo(b.parts, b.cfs, Enum.BulkMoveMode.FireCFrameChanged)
		table.clear(b.parts)
		table.clear(b.cfs)
	end
end
local function clear(q, a) -- how see-through a pane's glass is
	if q.a ~= a then
		q.a = a
		for _, p in q.tint do
			p.Transparency = a
		end
	end
end
local function shine(beam, at, wide, alpha, color) -- a soft round light at a point of the set
	alpha = math.clamp(math.floor(alpha * 40 + 0.5) / 40, 0, 1)
	beam.Attachment0.CFrame, beam.Attachment1.CFrame = CF(at - V(wide / 2, 0, 0)), CF(at + V(wide / 2, 0, 0))
	beam.Width0, beam.Width1, beam.TextureLength = wide, wide, wide
	beam.Transparency, beam.Color, beam.Enabled = NumberSequence.new(alpha), ColorSequence.new(color), alpha < 1
end

function X.Build(w)
	local S = { batch = { parts = {}, cfs = {} }, panes = {}, bits = {}, drops = {} }
	for _, q in { { "Puff1", V(-31, -3, 74), 1 }, { "Puff2", V(29, 1, 56), 1.1 }, { "Puff1", V(42, 17, 92), 0.7 }, { "Puff2", V(-44, -12, 34), 1.3 }, { "Bank", V(-85, -36, 150), 0.9 }, { "Bank", V(110, -40, 175), 1 },
		{ "Bank", V(-150, -34, -210), 1 }, { "Bank", V(140, -30, -230), 1.1 } } do
		w.Cloud(q[1], CF(q[2]), q[3], MINT)
	end
	local function lit(m)
		Sets.Paint(Sets.Parts(m, "Glow"), STARLIGHT)
		return m
	end
	lit(w.Prop("GlassFrame", CF(C)))
	w.Prop("GlassFloor", HALL)
	for _, a in { 48, 74, 100, 126, 152, 180, 208, 234, 260, 286, 312 } do
		lit(w.Prop("GlassRib", HALL * ANG(0, rad(a + 180), 0)))
	end
	for i, q in PANES do
		local a, turned = q[2], q[3] == 1
		local home = CF(C) * ANG(0, 0, -rad(a)) * (if turned then ANG(0, math.pi, 0) else CFrame.identity) * CF(MID[q[1]])
		local e = piece(w.Prop("Glass" .. q[1], home))
		e.kind, e.deg, e.home, e.hang, e.small = q[1], a, home, CF(q[4], q[5], q[6]) * ANG(rad(q[7]), rad(q[8]), rad(q[9])), q[10] or 1
		e.tint = Sets.Parts(e.m, "Tint")
		if e.kind ~= "Heart" then
			Sets.Paint(e.tint, hue(if e.kind == "Arch" then a + (if turned then 5.6 else -5.6) else a))
		end
		clear(e, 0.34)
		local r = (home.Position - C).Magnitude
		e.r = r
		e.order, e.spin = 0.5 + 0.35 * (1 - span(r, 24, 39)) + 0.03 * (i * 7 % 5), if i % 2 == 0 then 1 else -1 -- the outer rows are home first
		if e.kind == "Heart" or e.kind == "Petal" then
			e.n = if e.kind == "Heart" then 0 else 1 + a / 45
			e.step = ({ "walk", "duck", "mirror", nil, "poke" })[e.n]
			if e.n == 0 then
				S.heart = e
			elseif e.step == "poke" then
				S.poked = e
			end
		elseif e.kind == "Shield" and a == 247.5 then
			S.mirror = e
		end
		for k, s in STATS do
			if e.kind == s[1] and a == s[2] then
				e.stat = k
				S["stat" .. k] = e
			end
		end
		S.panes[i] = e
	end
	for i, q in BITS do
		local e = piece(w.Prop(if not q[8] then "GlassFeather" elseif i % 2 == 0 then "GlassSplinterA" else "GlassSplinterB", AWAY))
		e.hang, e.turn, e.big = V(q[1], q[2], q[3]), ANG(rad(q[4]), rad(q[5]), rad(q[6])), q[7]
		if q[8] then
			Sets.Paint(Sets.Parts(e.m), hue(q[8]))
		end
		S.bits[i] = e
	end
	for i, q in DROPS do
		S.drops[i] = piece(w.Prop("GlassDrop", AWAY))
		Sets.Paint(Sets.Parts(S.drops[i].m), PALE)
	end
	S.late = piece(w.Prop("GlassSplinterB", AWAY)) -- the last one down
	Sets.Paint(Sets.Parts(S.late.m), HUES[3])
	S.crack = piece(w.Prop("GlassCrack", AWAY))
	Sets.Paint(Sets.Parts(S.crack.m), PALE)
	S.deep = piece(w.Prop("GlassDeep", AWAY))
	Sets.Paint(Sets.Parts(S.deep.m), rgb(168, 176, 226)) -- its middle is white: under this sun it burnt
	S.floorlight = Sets.Parts(w.Prop("GlassLight", HALL))
	for _, p in S.floorlight do
		p.Transparency = 1
	end
	local function glow()
		local beam = w.Flow({ From = V(-1, 0, 0), To = V(1, 0, 0), W0 = 1, Speed = 0, Tile = 1, Alpha = 1, Tex = TX.glow })
		beam.Enabled = false
		return beam
	end
	S.touch, S.dawn, S.star = glow(), glow(), glow()
	S.rings = {} -- what runs over the glass from his fingertip
	for i = 1, 2 do
		S.rings[i] = w.Flow({ From = V(-1, 0, 0), To = V(1, 0, 0), W0 = 1, Speed = 0, Tile = 1, Alpha = 1, Tex = TX.ring, Side = UP })
		S.rings[i].Enabled = false
	end
	S.rays = {} -- through the window down to the floor, in its colours
	for i, q in { { -27, 26, 6 }, { -12, 38, 1.2 }, { 11, 37, 0.8 }, { 26, 27, 1.6 }, { 30, 9, 3 } } do
		S.rays[i] = w.Flow({ From = V(q[1], q[2], -1), To = V(q[1] * 1.05, -1, -1 - 1.4 * (q[2] + 1)), W0 = 11, W1 = 17, Speed = 0.02, Tile = 90, Alpha = 0.8, Fade = 0.99, Tex = TX.beamSoft })
		S.rays[i].Color, S.rays[i].Enabled = ColorSequence.new(HUES[math.floor(q[3]) + 1]:Lerp(WHITE, 0.12)), false
	end
	S.key, S.rim = w.Light(14), w.Light(9)
	return S
end

-- ------------------------------------------------------------------------------------------------------------------------ the film
function X.Film(w)
	local tier = w.Data.Tier or 12
	local def, old = WingsConfig.List[tier], WingsConfig.List[tier - 1]
	local K, me, FX, S = if w.Short then SHORT else WHOLE, w.Me, w.FX, w.Set
	w.K, w.lat, w.mood, w.show = K, Lighting.GeographicLatitude, {}, if w.Short then SHOW.short else SHOW.whole
	w.old, w.new = Sets.Wings(old.Tier, w.Folder), Sets.Wings(tier, w.Folder)
	w.deck = w.St.cine.WingStats(w.St, tier)
	w.twin = me:Twin(w.Folder)
	local P = w.P
	local function chest()
		return me.Torso.Position
	end
	local shots, cues = {}, {}
	local function shot(o)
		if o.At >= 0 and not (w.Short and o.Long) then
			table.insert(shots, o)
		end
	end
	local function cue(t, o)
		if t >= 0 then
			o.At = t
			table.insert(cues, o)
		end
	end
	local function sound(t, key, opts)
		cue(t, { Sfx = key, Opts = opts })
	end
	local inside = if K.splat > 0 then K.splat - 0.04 else K.burst

	sound(0, "BedGlass")
	sound(0, "WhooshBig", { Land = K.burst * 0.55 })
	cue(inside, { Keep = true, Do = function() -- outside the sun stands before the window, inside it stands before him
		local L = table.clone(OUTSIDE)
		L.Brightness, L.Ambient, L.OutdoorAmbient = 1.9, rgb(90, 92, 132), rgb(98, 104, 146)
		Lighting.GeographicLatitude = -30
		Sets.Look({ Light = L }, 0)
	end })
	cue(K.splat, { Sfx = "BodyThud", Shake = { 1.2, 0.25 } })
	sound(K.splat, "HitGlass", { Volume = 0.45, Pitch = 1.35 })
	sound(K.splat + 0.22, "CloudCrackle", { Volume = 0.35, Pitch = 1.8 })
	cue(K.burst, { Sfx = "GlassCrash", Shake = { 2.2, 0.35 }, Do = function()
		w.Flash(PALE, 0.18)
	end })
	sound(K.burst, "HitSub")
	sound(K.still - 0.05, "TimeStop") -- and then nothing but his steps
	sound(K.peek + 0.1, "BreathIn", { Volume = 0.55 })
	for i, t in { K.walk, K.walk + 0.36, K.duck, K.duck + 0.4, K.duck + 0.62, K.poked, K.mirror } do
		sound(if K.walk > 0 then t else -1, "GlassStep", { Volume = if t == K.duck or t == K.mirror then 1.1 else 0.7, Pitch = 0.92 + 0.05 * (i % 3) })
	end
	sound(K.poke, "CrystalRing")
	sound(if K.poke > 0 then K.poke + 0.3 else -1, "GlideShimmer", { Volume = 0.3, Pitch = 0.8 })
	-- the one in the glass
	sound(if K.back > 0 then K.mirror + 0.35 else -1, "BreathIn", { Volume = 0.5 })
	sound(K.open, "HarpGliss")
	sound(K.open, "CueGlass", { Land = K.snap - K.open })
	sound(if K.back > 0 then K.back + 0.1 else -1, "GlassStep", { Volume = 1 })
	sound(if K.back > 0 then K.back + 0.3 else -1, "GlassStep", { Volume = 0.6 })
	sound(if K.back > 0 then K.back + 0.12 else -1, "BreathIn", { Volume = 0.7, Pitch = 1.15 })
	sound(K.close + 0.1, "GlassStep", { Volume = 0.6 })
	sound(K.close + 0.4, "GlassStep", { Volume = 0.6, Pitch = 1.1 })
	cue(K.touch, { Sfx = "RingChime", Do = function()
		FX.Burst("GlassTouch", function() return FXKit.layers(R.twinkles(16)) end, CF(me.Hand.Position), PALE, 0.8)
	end })
	-- and back
	cue(K.rewind, { Sfx = "GlassGather", Opts = { Land = K.shut - K.rewind }, Shake = { 0.5, K.shut - K.rewind } })
	sound(K.rewind, "RiserReverse", { Land = K.shut - K.rewind })
	for i = 1, if w.Short then 4 else 9 do -- one after the other they are home
		sound(K.rewind + (K.shut - K.rewind) * (0.46 + 0.05 * i), "GlassStep", { Volume = 0.5, Pitch = 0.7 + 0.06 * i })
	end
	cue(K.shut, { Sfx = "HitGlass", Opts = { Volume = 0.5, Pitch = 1.2 }, Shake = { 0.8, 0.2 }, Do = function()
		FX.Burst("GlassShut", function() return FXKit.layers(R.twinkles(14)) end, CF(chest() + V(0, 1, 4)), HUES[1], 1)
	end })
	sound(K.shut + 0.02, "Hush", { For = K.snap - K.shut - 0.02, To = 0.1 })
	cue(K.snap, { Sfx = "WingUnfurl", Shake = { 1.1, 0.4 }, Do = function()
		FX.Burst("GlassSnap", function() return FXKit.layers(R.twinkles(26)) end, CF(chest() + V(0, 1, 5)), HUES[3], 1.7)
	end })
	sound(K.snap, "WingCrystal")
	sound(K.snap, "ChoirHit")
	cue(K.snap, { Keep = true, Do = function() -- fine glass dust in the light from here on
		FX.Air({ tex = TX.twinkle, book = "loop", rate = 11, life = NumberRange.new(2.2, 3.8), size = FXKit.seq({ 0.3, 0.6, 0.3 }, 0.5), alpha = FXKit.fade(0.1, 0.25, 0.4), color = ColorSequence.new(HUES[1], HUES[3]), light = 1, influence = 0,
			speed = NumberRange.new(0.2, 1), spread = Vector2.new(180, 180), Box = V(56, 34, 46) })
	end })
	-- the last three
	local slides = {}
	local function settle(i, to, now)
		local c, at = w.deck.cards[i], to[i]
		c.free = true
		if slides[i] then
			slides[i]:Cancel()
		end
		if now or w.Calm then
			c.holder.Position, c.holder.Rotation, c.scale.Scale = at[1], at[2], 1
		else
			slides[i] = TweenService:Create(c.holder, TweenInfo.new(0.45, Enum.EasingStyle.Quint, Enum.EasingDirection.Out), { Position = at[1], Rotation = at[2] })
			slides[i]:Play()
		end
	end
	for i, t in K.stats do
		sound(t - 0.45, "GlideShimmer", { Volume = 0.5, Pitch = 0.95 + 0.1 * i })
		cue(t, { Sfx = "CrystalRing", Opts = { Pitch = 0.9 + 0.12 * i }, Do = function()
			local e, c = S["stat" .. i], w.deck.cards[i]
			w.deck.follow(i, function()
				return e[1].p.Position
			end)
			c.holder.Rotation = 0
			w.deck.show(i, c.holder.Position, 0.15)
			w.deck.count(i, 0.55)
		end })
		cue(t + (if w.Short then 0.2 else 0.66), { Do = function()
			settle(i, WAIT)
		end })
		sound(t + 0.98, "GlassStep", { Volume = 1, Pitch = 0.8 + 0.1 * i }) -- home
	end
	for _, t in { K.stats[3] + 0.12, K.stats[3] + 0.58 } do
		cue(if w.Short and t > K.hero - 0.2 then -1 else t, { Sfx = "WingFlapBig", Shake = { 0.4, 0.2 }, Do = function()
			me:Flap(1.5)
		end })
	end
	-- the last picture; a skip comes here (then film.T is past it)
	cue(K.hero, { Keep = true, Sfx = "TimeResume", Do = function(film)
		local late = film.T > K.hero + 0.3
		me:Mode("idle")
		if late then
			w.deck.final()
		end
		for i in LAST do -- the picture changes, and they hang where they belong
			settle(i, LAST, true)
		end
	end })
	cue(K.hero + (if w.Short then 0.2 else 0.46), { Keep = true, Do = function() -- the name lands with him
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = "gold" })
	end })
	sound(K.hero, "ChoirSwell")
	cue(K.hero + 0.48, { Sfx = "GlassStep", Opts = { Volume = 1.2, Pitch = 0.85 }, Do = function()
		FX.Dust({ At = P(0, 0.2, -15), N = 12, R = 1.2, Out = 7, S0 = 0.6, S1 = 2, Life = 0.8, Color = PALE, Alpha = 0.6, Rise = 0.4 })
	end })
	if not w.Short then -- one was late
		sound(K.hero + 0.95, "CrystalPing", { Volume = 0.9, Pitch = 1.2 })
		sound(K.hero + 1.21, "CrystalPing", { Volume = 0.5, Pitch = 1.5 })
	end

	local function around(r, y, a)
		return HIGH + V(r * math.sin(rad(a)), y - HIGH.Y, r * math.cos(rad(a)))
	end
	shot({ At = 0, Cam = { V(8, 27, 110), V(3, 18.5, 68), V(-5.5, 12.2, 28) }, Look = { V(-1, 14, 0), V(0, 10.6, 0) }, Mm = 27, Hand = 0.25 })
	shot({ At = K.splat - 0.04, Cam = { V(-1.4, 10.9, -10.6), V(-1, 10.6, -9.2) }, Look = V(0, 10.1, 1), Mm = 35, Hand = 0.1 })
	-- time stands: a little less colour, until it runs again
	shot({ At = K.burst, Cam = { V(13, 13, -50), V(1, 14, -45), V(-8.4, 12.3, -25) }, Look = { V(0, 13, -4), chest }, Mm = { 19, 40 }, Ease = "InOut", Grade = { Tint = rgb(236, 244, 255), Saturation = -0.1, In = 0.3 } })
	shot({ At = K.walk, Cam = { V(3, 10.2, -37.5), V(-13.8, 9.6, -36.5) }, Look = { V(-3.4, 9.9, -18), V(-16.6, 9.3, -19) }, Mm = 31, Ease = "Linear", Hand = 0.08 })
	shot({ Long = true, At = K.mirror, Cam = { V(-9.8, 9.7, -27.6), V(-11, 9.6, -25.8) }, Look = { V(-17.6, 11, -13), V(-17.8, 10.6, -13) }, Mm = 31, Hand = 0.08 })
	shot({ At = K.back, Cam = { V(-18, 9.8, -8.2), V(-18.6, 9.9, -9.6) }, Look = V(-19.3, 9.5, -20), Mm = 36, Hand = 0.12 })
	shot({ At = K.close, Cam = { V(-29.4, 12.8, -22.5), V(-28.2, 12.2, -19.6) }, Look = { V(-19.4, 9.7, -13.6), V(-19.9, 9.4, -13.6) }, Mm = { 30, 36 }, Hand = 0.08 })
	if w.Calm then -- a lens that stands still has to stand further off: the glass flies all round him
		shot({ At = K.rewind, Cam = V(-7, 14.5, -49), Look = V(-8, 10.6, -13), Mm = 29, Grade = { In = 0.5 } })
	else
		shot({ At = K.rewind, Cam = if w.Short then { V(-10, 15, -45), V(-2.4, 9.8, -30), V(-1, 8.6, -30) } else { V(-10, 16, -58), V(-6, 13.4, -45), V(-2, 9.8, -30) }, Look = { V(-10, 12.5, -10), V(-5, 12, -10), V(0, 11, -10) }, Mm = { if w.Short then 24 else 21, 28 }, Ease = "InOut", Hand = 0.3, Grade = { In = 0.5 } })
	end
	shot({ Long = true, At = K.shut - 0.05, Cam = { V(-1.4, 9.8, -25), V(-1, 8.4, -32) }, Look = V(0, 11.4, -15), Mm = { 36, 31 }, Ease = "InOut" })
	shot({ Long = true, At = K.stats[1] - 0.15, Cam = { around(14, 12.4, 50), around(15, 11.8, 80) }, Look = { V(-0.6, 11, -15), V(-1, 10.9, -15) }, Mm = 28, Ease = "Linear", Hand = 0.06 })
	shot({ At = if w.Short then K.stats[1] - 0.15 else K.stats[2] - 0.12, Cam = { around(15.5, 12.6, if w.Short then 284 else 292), around(15, 11.4, 240), around(16, 10, 196) }, Look = { V(0, 10.8, -15), V(0.2, 10.8, -15), V(-1.6, 11, -15) }, Mm = { 28, 26 }, Ease = "Linear", Hand = 0.06 })
	shot({ At = K.hero, Cam = { V(1.2, 4.6, -32), V(0.4, 2.8, -38.5) }, Look = { V(-9, 7, 0), V(-10.8, 9.2, 0) }, Mm = { 26, 27 }, Ease = "InOut" })
	w.shots = shots

	local track, hit = { { 0, "glassDash", 0.01 } }, if K.splat > 0 then K.splat else K.burst
	local function act(t, pose, blend)
		if t >= 0 then
			table.insert(track, { t, pose, blend })
		end
	end
	for i = 0, 2 do
		act(hit - 0.45 + 0.15 * i, if i % 2 == 0 then "glassBrakeA" else "glassBrakeB", 0.12)
	end
	act(K.splat, "glassSplat", 0.03)
	act(K.burst, "glassGuard", 0.06)
	act(K.peek, "glassPeek", 0.3)
	act(K.hang, "glassHang", 0.4)
	if K.walk > 0 then
		act(K.walk - 0.1, "glassStepA", 0.2)
		act(K.walk + 0.36, "glassStepB", 0.28)
		act(K.hop - 0.04, "glassLeap", 0.14)
		act(K.duck, "glassDuck", 0.16)
		act(K.duck + 0.62, "glassStepA", 0.22)
		act(K.poke - 0.22, "glassPoke", 0.18)
		act(K.poked - 0.06, "glassPoked", 0.12)
		act(K.leap - 0.12, "glassSoft", 0.12)
		act(K.leap + 0.02, "glassLeap", 0.14)
		act(K.mirror - 0.03, "glassSoft", 0.1)
		act(K.mirror + 0.16, "glassSeen", 0.25)
		act(K.mirror + 0.42, "glassTilt", 0.22)
		act(K.open + 0.12, "glassSeen", 0.2)
		act(K.back + 0.04, "glassStart", 0.1)
		act(K.back + 0.46, "glassBack", 0.2)
	end
	act(K.close, "glassLean", if w.Short then 0.01 else 0.3)
	act(K.touch - 0.3, "glassTouch", 0.28)
	act(K.rewind + 0.1, "glassLift", 0.35)
	act(K.shut - 0.28, "glassShut", 0.25)
	act(K.snap, "glassOpen", 0.12)
	act(if w.Short then -1 else K.look[1], "glassRight", 0.3) -- both begin before the cut: the wings turn with him, and none may sweep past him right after it
	act(K.look[2], "glassLeft", 0.3)
	act(K.stats[3] - 0.12, "glassTry", 0.25)
	act(K.hero, "glassLift", 0.01)
	act(K.hero + 0.37, "glassSoft", 0.13)
	act(K.hero + 0.72, "glassWho", 0.22)
	act(if w.Short then -1 else K.hero + 0.99, "glassGlance", 0.14)
	act(if w.Short then -1 else K.hero + 1.52, "glassWho", 0.22)
	return {
		Length = K.Length, Settle = K.hero + 0.9, Shots = shots, Cues = cues, Track = track,
		Slow = { { At = K.snap + 0.05, Speed = 0.28, For = K.slow, In = 0.06, Out = 0.1 } },
		Look = { Sky = 12, Turn = 90, Haze = rgb(110, 206, 204), Cloud = rgb(208, 240, 242), Light = OUTSIDE },
		Start = function()
			me:Wear(tier)
			me:ShowWings(false)
			me:Mode("hover")
			Lighting.GeographicLatitude = 70
		end,
	}
end

function X.Step(w, film)
	local T, K, me, S, b = film.T, w.K, w.Me, w.Set, w.Set.batch
	local at, stands = where(K, T)
	me.Feet, me.Grounded = w.Space * at, stands
	local lens = if film.view then film.view.Position else w.P(0, 14, 60)
	me.Look = if T >= K.hang and K.walk > 0 and T < K.hang + 0.45 then w.Space * DROPS[1][1]
		elseif T >= K.hang and T < K.walk then w.P(-12, 10, -19)
		elseif T >= K.walk and T < K.poke - 0.2 then w.Space * (at.Position + V(-9, 3, -8)) -- half to the lens, so that his face can be read
		elseif T >= K.poke - 0.2 and T < K.leap + 0.1 then w.Space * V(S.poked.at.X, S.poked.at.Y, -22.6)
		elseif T >= K.mirror and T < K.rewind and not (K.back > 0 and T >= K.back + 0.46 and T < K.close) then w.P(STAGE.X, 9.7, -11)
		elseif T >= K.look[1] and T < K.look[2] then me:Tip(false)
		elseif T >= K.look[2] and T < K.stats[3] - 0.12 then me:Tip(true)
		elseif not w.Short and T >= K.hero + 0.97 and T < K.hero + 1.5 then w.P(-4.6, 0.4, -17.6)
		elseif T >= K.stats[3] then lens
		else nil
	for _, e in S.panes do
		local cf, k = paneAt(w, e, T)
		if cf ~= e.at or k ~= e.k then
			e.at = cf
			put(b, e, w.Space * cf, k)
		end
		if e ~= S.heart and (e ~= S.mirror or T >= K.rewind) then
			local a = 0.34
			if e.step and T < K.rewind then -- what he has stepped on stays bright
				a = if K.walk > 0 and T >= K[e.step] then 0.12 else a
			elseif T >= K.snap then -- the whole window answers his wings, and once more when time goes on
				local t = if T < K.hero then T - K.snap else T - K.hero
				a -= 0.32 * math.max(0, 1 - math.abs(t * 62 - e.r) / 13)
			end
			clear(e, math.floor(a * 25 + 0.5) / 25)
		end
	end
	local gone = span(T, K.rewind + 0.15, K.shut)
	local back = at.Position + V(0, 3.6, 1)
	for i, e in S.bits do
		local cf, k = AWAY, e.big
		if T >= K.burst and T < K.rewind + 0.15 then
			cf = CF(C:Lerp(e.hang, out3(span(T, K.burst, K.still)))) * e.turn
		elseif T >= K.rewind and T < K.shut then -- round him and in
			local v = gone ^ 1.6
			local r = e.hang - back
			cf = CF(back + ANG(0, 4 * v, 0) * (r * (1 - v))) * e.turn * ANG(5 * v, 7 * v, 0)
			k *= 1 - 0.7 * v
		end
		if cf ~= e.at then
			e.at = cf
			put(b, e, w.Space * cf, k)
		end
	end
	for i, e in S.drops do
		local q = DROPS[i]
		local cf = if T >= K.burst and T < K.rewind + 0.6 and K.walk > 0 then CF(C:Lerp(q[1], out3(span(T, K.burst, K.still))) + UP * (30 * span(T, K.rewind, K.rewind + 0.6) ^ 2)) else AWAY
		if cf ~= e.at then
			e.at = cf
			put(b, e, w.Space * cf, q[2])
		end
	end
	local fall = T - K.hero - 0.35 -- the late one falls, bounces once and lies there
	if fall > 0 and not w.Short then
		local y = if fall < 0.6 then 18 - 50 * fall * fall else math.max(0, 5 * (fall - 0.6) - 19 * (fall - 0.6) ^ 2)
		local u = math.min(fall / 0.86, 1)
		put(b, S.late, w.Space * CF(-4.6 - 0.5 * u, 0.2 + y, -17.6) * ANG(rad(90 + 540 * (1 - u)), rad(300 * (1 - u)), 0.6), 0.8)
	elseif S.late.away ~= true then
		S.late.away = true
		put(b, S.late, w.Space * AWAY, 0.8)
	end
	local cracks = T >= K.splat and T < K.burst and K.splat > 0
	if cracks or S.cracked then
		S.cracked = cracks
		put(b, S.crack, w.Space * (if cracks then CF(C + UP * 1.7) else AWAY), if cracks then 0.35 + 0.65 * math.floor(span(T, K.splat, K.burst - 0.12) * 4) / 4 else 1)
	end
	move(b)
	clear(S.heart, if K.splat > 0 and T >= K.splat - 0.06 and T < K.burst then 0.8 elseif T < K.burst then 0.4 else 0.55)
	local lit = if T < K.burst then 0.7 elseif T < K.rewind then 0 else span(T, K.shut - 0.5, K.shut)
	for _, p in S.floorlight do
		p.Transparency = 1 - 0.5 * math.floor(lit * 10) / 10
	end
	for i, r in S.rays do
		r.Enabled = T >= K.shut
	end
	me:ShowWings(T >= K.stats[1] - 0.15)
	-- the sun of the hall stands before him: he has a light of his own only where he turns away from it. The other one is the glass's: behind him while time
	-- stands, and then what falls through the wing he looks at, on his face
	local mid, head = me.Torso.Position, me.Head.Position
	local to, looks = (lens - mid).Unit, T >= K.stats[1] - 0.15 and T < K.hero
	-- (a light that moves arrives some frames late: this one has its place and goes on just before the cut, the other is out around it)
	S.key.Parent.Position, S.key.Brightness, S.key.Color = w.P(-22.9, 11.2, -16.2), if K.back > 0 and T >= K.back - 0.06 and T < K.close then 1.5 else 0, STARLIGHT
	S.rim.Parent.Position = if looks and me.Look then head + (me.Look - head).Unit * 2.2 + to * 1.6 else mid - to * 3 + UP * 3
	S.rim.Brightness, S.rim.Color = if T < K.burst or T >= K.hero or math.abs(T - K.back) < 0.12 then 0 elseif looks then 1.5 elseif T < K.shut then 0.9 else 0, hue(T * 100)
end

-- what a face does, for heads that have one
local MOODS = {
	awe = { JawDrop = 0.6, LeftEyeUpperLidRaiser = 1, RightEyeUpperLidRaiser = 1, LeftOuterBrowRaiser = 1, RightOuterBrowRaiser = 1, LeftInnerBrowRaiser = 1, RightInnerBrowRaiser = 1 },
	joy = { JawDrop = 0.3, LeftLipCornerPuller = 1, RightLipCornerPuller = 1, LeftCheekRaiser = 0.6, RightCheekRaiser = 0.6, LeftOuterBrowRaiser = 0.4, RightOuterBrowRaiser = 0.4 },
	hurt = { LeftBrowLowerer = 1, RightBrowLowerer = 1, LeftLipStretcher = 0.8, RightLipStretcher = 0.8 },
}
local function face(w, T)
	local K, me = w.K, w.Me
	if not me.mask then
		return
	end
	local want = MOODS[if T < K.burst - 0.5 then "awe" elseif T < K.peek then "hurt" elseif T < K.close then "awe" else "joy"]
	for _, m in MOODS do
		for k in m do
			local v = w.mood[k] or 0
			v += ((want[k] or 0) - v) * 0.2
			w.mood[k], me.mask[k] = v, v
		end
	end
end

function X.Late(w, film)
	local T, K, me, S = film.T, w.K, w.Me, w.Set
	face(w, T)
	w.old:Show(T < K.burst)
	if T < K.burst then
		local flat = if K.splat > 0 then span(T, K.splat, K.splat + 0.08) else 0
		w.old:Pose(me.Torso.CFrame * w.old.Attach, 10 * math.sin(T * 9) * (1 - flat) - 4 * flat, 26 - 36 * flat, 6, 10 - 14 * flat)
	end
	-- the new pair: in the glass first, then on him, shut like a butterfly's, then open
	local glass = T >= K.mirror and T < K.rewind and not (K.back > 0 and T >= K.back and T < K.close)
	local his = T >= K.shut and T < K.stats[1] - 0.15
	if his ~= w.his then
		w.his = his
		for _, e in w.new.all do
			e.p.LocalTransparencyModifier = if his then 0 else 1
		end
	end
	if glass or his or T < 0.2 then
		local o = if his then over(span(T, K.snap, K.snap + 0.3)) else smooth(span(T, K.open, K.open + 0.45))
		local beat = (if his then 5 else 7) * o * math.sin((T - K.open) * 3)
		w.new:Pose(me.Torso.CFrame * w.new.Attach, 62 - 66 * o + beat, 40 - 40 * o, 30 - 30 * o + 0.5 * beat, 30 - 30 * o)
	end
	if T < 0.2 then -- its picture is made while the cloud is still shut
		w.twin:Step(w.P(0, -300, 0), UP, 0, w.new)
	elseif glass then
		w.twin:Step(w.P(0, 0, GLASS), Vector3.zAxis, 0, w.new)
	else
		w.twin:Step()
	end
	if T < K.rewind then
		clear(S.mirror, if glass then 0.88 elseif T >= K.mirror then 1 else 0.34)
	end
	if glass then -- the depth behind the glass, always as large as the pane is from here
		local n = film:Shot()
		local lens = if film.shot == n and film.view then w.Space:PointToObjectSpace(film.view.Position) else w.shots[n].Cam[1]
		put(S.batch, S.deep, w.Space * CF(lens + (S.mirror.hang.Position - lens) * 1.95), 1.95)
	elseif S.deep.on then
		put(S.batch, S.deep, w.Space * AWAY, 1.95)
	end
	S.deep.on = glass
	move(S.batch)
	-- where the two fingers meet
	local t = T - K.touch
	local hand = w.Space:PointToObjectSpace(me.Hand.Position)
	shine(S.touch, V(hand.X, hand.Y, GLASS - 0.2), 2 + 9 * smooth(math.min(math.max(t, 0) / 0.4, 1)), if t > -0.05 and T < K.rewind + 0.1 then 0.3 + 0.7 * math.max(t, 0) / 0.6 else 1, PALE)
	for i, ring in S.rings do
		local v = (t - 0.14 * (i - 1)) / 0.75
		shine(ring, V(hand.X, hand.Y, GLASS - 0.12 * i), 1 + 17 * (1 - (1 - math.clamp(v, 0, 1)) ^ 2), if v > 0 and v < 1 then 0.1 + 0.9 * v else 1, if i == 1 then PALE else HUES[6])
	end
	shine(S.dawn, V(0, 12, 34), 130, if T >= K.shut then 0.82 else 1, rgb(130, 200, 255))
	local i = if T < K.stats[2] - 0.1 then 1 elseif T < K.stats[3] - 0.1 then 2 else 3
	local s = T - K.stats[i]
	shine(S.star, S["stat" .. i].at.Position, 12, if s > -0.05 and s < 0.5 then 0.5 + 0.5 * math.max(s, 0) / 0.5 else 1, STARLIGHT)
end

function X.Stand(w, char) -- in the hub, before he goes up: he still wears the old pair
	local me, back = w.Me, char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
	if me.held then
		me:Vanish(me.held)
	end
	if back then
		w.old:Pose(back.CFrame * w.old.Attach, 12, 0, 6, 0)
	end
	if w.his == nil then
		w.his = false
		for _, e in w.new.all do
			e.p.LocalTransparencyModifier = 1
		end
	end
end
function X.Door(w) -- while he rises into the cloud
	w.Me:ShowWings(false)
	w.old:Pose(w.Me.Torso.CFrame * w.old.Attach, 12, 0, 6, 0)
end

function X.Clean(w)
	if w.lat then
		Lighting.GeographicLatitude = w.lat
	end
	for _, r in { w.old, w.new } do
		r.Model:Destroy()
	end
	if w.twin then
		w.twin:Destroy()
	end
	if w.deck then
		w.deck.hide()
	end
end

return X
