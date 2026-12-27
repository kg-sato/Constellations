--!strict
-- WingStyles (data for Flight/WingRig): the postures of a folding wing, the small things it does while he stands, and the ways to fly.
-- A pair names its way to fly in its skeleton (tools/art/fold_wings.py, `style`). The owner, 2026-12-27: "when flying they have distinct ways
-- of flight similar to how a hummingbird and falcon have different flap animations ... in higher detail / more frames / more skeletons".
--
-- Every row is one pose of a whole wing, in this order (WingRig's channels):
--   Flap    degrees the wing stands up round the line of flight        Sweep   degrees its tip goes back
--   Pitch   degrees its front edge comes up
--   Arm, Elbow, Wrist, Fan   how far each joint is folded: 0 spread, 1 tucked (a little under 0 = over-stretched)
--   ELift, WLift, FLift      degrees the forearm, the hand and the fingers bend up out of the wing
--   Twist   degrees the hand turns its front edge up
--   Shoulder  0 = the shoulder as in flight, 1 = as in the tucked wing (left out = 0)
-- In a beat and in an act the row begins with its time (a share of the beat, a share of the act). Smooth curves join the rows.

local S = {}

------------------------------------------------------------------------------------------------ postures
S.Poses = {
	Stand = { 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1 },
	Walk = { 1, -2, 0, 0.97, 0.95, 0.96, 0.95, 0, 0, 2, 0, 0.98 },
	Run = { 0, 4, -26, 0.62, 0.62, 0.7, 0.72, 0, 6, 10, 0, 0.7 }, -- half open and swept back
	Rise = { 14, 6, 0, 0.2, 0.3, 0.3, 0.25, 0, -4, -6, 0, 0.3 }, -- in the air, going up
	Fall = { 24, -6, 6, 0, 0, 0, 0, 2, 8, 12, 0, 0.12 }, -- coming down: they brake
	Proud = { 10, 0, 0, 0.05, 0.06, 0.1, 0.02, 0, 3, 4, 0, 0.2 }, -- home again, or a new pair: shown once, then folded
	Coil = { -2, 4, 2, 1, 1.03, 1, 1, 0, 0, 0, 0, 1 }, -- on the launch pad, no power yet
	Ready = { 16, 2, -4, 0.55, 0.72, 0.86, 0.96, 0, 0, 0, 0, 0.62 }, -- full power: the wrists stand high, the fans still shut
	Brake = { 26, -14, 16, 0, -0.03, 0, -0.06, 2, 6, 10, 0, 0 }, -- thrown wide open against the air
	Glide = { 4, 2, 0, 0, 0, 0, 0, 1, 3, 5, 0, 0 },
	Hover = { 14, -2, 4, 0, 0.05, 0.04, 0, 2, 5, 8, 0, 0.05 },
	Ride = { 0, 2, 0, 0.94, 0.94, 0.94, 0.94, 0, 0, 2, 0, 0.94 }, -- on a pet's back
	Lie = { -4, 4, 0, 0.12, 0.2, 0.25, 0.2, 0, -4, -6, 0, 0.1 }, -- limp on the ground, or locked open in the glide-out
	Tumble = { 10, 26, 0, 0.4, 0.55, 0.5, 0.4, 0, 6, 10, 0, 0.35 }, -- the air has them
	Blown = { 34, -16, 6, 0.1, 0.15, 0.1, 0.05, 4, 14, 20, 0, 0.1 }, -- on his back in the fall: blown up round him
}

------------------------------------------------------------------------------------------------ what he does now and then (added to the posture; 0 at both ends)
-- Secs; Other = how much of it the wing on the other side does, Late = seconds later
S.Acts = {
	Resettle = { Secs = 1.7, Other = 0.8, Late = 0.09, Keys = { -- lifted a little, opened a crack and laid down again
		{ 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },
		{ 0.16, 5, -6, 0, -0.1, -0.05, -0.02, 0, 0, 0, 0, 0, -0.08 },
		{ 0.34, 9, -12, 0, -0.2, -0.2, -0.14, -0.2, 0, 3, 6, 0, -0.16 },
		{ 0.5, 6, -8, 0, -0.14, -0.2, -0.2, -0.26, 0, 0, 0, 0, -0.1 },
		{ 0.68, 0, 0, 0, -0.02, -0.06, -0.1, -0.1, 0, -3, -8, 0, 0 },
		{ 0.84, -1, 1, 0, 0.02, 0.02, 0.01, 0.03, 0, 0, 2, 0, 0.01 },
		{ 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },
	} },
	Stretch = { Secs = 3.2, Other = 0.06, Late = 0.1, Keys = { -- one wing out to its last finger, a pull at the far end, and in again joint after joint
		{ 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },
		{ 0.12, 10, -4, 0, -0.3, -0.12, -0.05, 0, 0, 0, 0, 0, -0.3 },
		{ 0.26, 22, -4, 0, -0.75, -0.6, -0.4, -0.12, 0, 0, 0, 0, -0.7 },
		{ 0.4, 24, -4, 0, -0.9, -0.94, -0.92, -0.8, 0, 2, 4, 0, -0.84 },
		{ 0.5, 25, -5, 0, -0.92, -0.98, -0.98, -1.04, 0, 5, 12, 0, -0.86 },
		{ 0.6, 23, -4, 0, -0.9, -0.95, -0.95, -0.96, 0, 3, 6, 0, -0.84 },
		{ 0.74, 14, -2, 0, -0.62, -0.72, -0.5, -0.3, 0, -2, -4, 0, -0.62 },
		{ 0.88, 3, 0, 0, -0.12, -0.16, -0.08, -0.04, 0, 0, -2, 0, -0.12 },
		{ 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },
	} },
	Shake = { Secs = 1.3, Other = -0.8, Late = 0.04, Keys = { -- like a wet dog, from the shoulders to the tips
		{ 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },
		{ 0.12, 6, -4, 0, -0.05, 0, 0, -0.06, 0, 2, 4, 0, -0.05 },
		{ 0.28, -4, 3, 0, 0.02, 0.02, 0, 0.02, 0, -2, -6, 0, 0.02 },
		{ 0.44, 5, -3, 0, -0.04, -0.03, -0.02, -0.05, 0, 2, 7, 0, -0.04 },
		{ 0.6, -3, 2, 0, 0.02, 0.02, 0.02, 0.02, 0, -1, -6, 0, 0.01 },
		{ 0.78, 2, -1, 0, 0, -0.01, -0.02, -0.03, 0, 1, 4, 0, 0 },
		{ 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },
	} },
	Shrug = { Secs = 2.4, Other = 1, Late = 0.03, Keys = { -- a deep breath: both wrists rise behind the head and sink
		{ 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },
		{ 0.2, 2, 0, -2, -0.1, 0.02, 0, 0, 0, 0, 0, 0, 0 },
		{ 0.42, 4, -2, -5, -0.24, 0.02, 0.02, 0, 0, 0, 3, 0, 0 },
		{ 0.56, 4, -2, -5, -0.24, 0.01, 0.02, -0.02, 0, 0, 3, 0, 0 },
		{ 0.76, 0, 0, 0, -0.02, 0, 0, -0.05, 0, -1, -5, 0, 0 },
		{ 0.88, -1, 0, 1, 0.03, 0.01, 0, 0.01, 0, 0, 2, 0, 0 },
		{ 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },
	} },
	Flick = { Secs = 0.9, Other = 0, Late = 0, Keys = { -- the hand opens like a fan and snaps shut
		{ 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },
		{ 0.18, 10, 0, -8, -0.04, -0.06, -0.08, -0.08, 0, 0, 0, 0, -0.03 },
		{ 0.38, 19, 0, -16, -0.06, -0.12, -0.2, -0.46, 0, 0, 2, 0, -0.05 },
		{ 0.56, 12, 0, -9, -0.03, -0.05, -0.08, -0.18, 0, 0, -5, 0, -0.03 },
		{ 0.74, 0, 0, 0, 0.01, 0.01, 0.01, 0.04, 0, 0, 3, 0, 0 },
		{ 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },
	} },
}

-- whole moves with times of their own (seconds): what they show takes the posture's place, and gives it back at the end
S.Moves = {
	Unfurl = { Secs = 0.86, Out = 0.2, Keys = { -- take-off: the wrists shoot up with shut fans, the fans crack open at the top, one great blow
		{ 0, 8, 2, -4, 0.8, 0.9, 0.95, 1, 0, 0, 0, 0, 0.8 },
		{ 0.12, 34, 4, 0, 0.35, 0.55, 0.85, 1, 2, -6, -8, 0, 0.3 },
		{ 0.24, 56, 0, 4, 0.05, 0.12, 0.5, 0.8, 4, -4, -14, 0, 0 },
		{ 0.34, 58, -4, 0, 0, -0.03, 0.02, 0.05, 4, 4, 2, 0, 0 },
		{ 0.44, 38, -8, -10, 0, -0.03, -0.02, -0.08, 2, 12, 20, 0, 0 },
		{ 0.54, 0, -12, -12, 0, -0.02, -0.02, -0.06, 0, 10, 22, 0, 0 },
		{ 0.64, -34, -12, -6, 0, 0, 0, 0, -2, 2, 10, 0, 0 },
		{ 0.74, -44, -6, 0, 0.03, 0.06, 0.05, 0, -4, -8, -8, 0, 0 },
		{ 0.86, -34, 0, 4, 0.05, 0.22, 0.18, 0.1, -6, -16, -16, 4, 0 },
	} },
	Jump = { Secs = 0.44, Out = 0.12, Keys = { -- one quick real beat
		{ 0, 10, 0, 0, 0.7, 0.75, 0.8, 0.8, 0, 0, 0, 0, 0.7 },
		{ 0.07, 34, 0, 0, 0.25, 0.35, 0.5, 0.6, 0, -4, -6, 0, 0.25 },
		{ 0.13, 44, -4, 0, 0.05, 0.08, 0.1, 0.1, 2, 4, 6, 0, 0.05 },
		{ 0.21, 8, -10, -8, 0, 0, 0, 0, 2, 10, 18, 0, 0 },
		{ 0.29, -26, -8, -4, 0, 0, 0, 0, 0, 2, 8, 0, 0 },
		{ 0.36, -28, 0, 0, 0.1, 0.18, 0.16, 0.1, -4, -10, -10, 0, 0.05 },
		{ 0.44, -8, 6, 0, 0.2, 0.32, 0.32, 0.25, -4, -10, -12, 0, 0.2 },
	} },
	Blow = { Secs = 0.62, Out = 0.16, Keys = { -- one hard downstroke of the films and of the storm (State.TrainFlapAt)
		{ 0, 40, 0, 0, 0, 0, 0, 0, 2, 6, 8, 0, 0 },
		{ 0.07, 20, -8, -8, 0, 0, 0, -0.05, 2, 12, 20, 0, 0 },
		{ 0.15, -24, -12, -8, 0, 0, 0, 0, 0, 6, 16, 0, 0 },
		{ 0.23, -42, -8, 0, 0.02, 0.04, 0.03, 0, -2, -6, -4, 0, 0 },
		{ 0.34, -24, 4, 8, 0.1, 0.36, 0.3, 0.22, -6, -18, -18, 6, 0 },
		{ 0.48, 14, 8, 6, 0.06, 0.24, 0.2, 0.14, -2, -10, -12, 0, 0 },
		{ 0.62, 24, 0, 0, 0, 0.02, 0.02, 0, 2, 2, 2, 0, 0 },
	} },
}

------------------------------------------------------------------------------------------------ the ways to fly
-- Hz      beats a second in level flight; Work: how much faster in a climb (share)
-- Down    the share of the beat at which the wing is at its lowest (the wing sound falls on its way there)
-- Glide   after so many beats { least, most } so many seconds { least, most } in this Pose; none = it never stops beating
-- Dive    the posture when he goes down or very fast (Fast = 0 .. 1: how much of it already comes with top speed alone)
-- Lean    what a turn does to the lower wing (the other one gets the opposite, by LeanUp)
-- Give    how the fingers hang on the hand: W how stiff (rad/s), Z how soon they are quiet, Lag how far they stay behind, Most degrees
-- Belly   studs the air pushes the skin out: { in a glide, in a full blow }
-- Bob     studs the body rises and sinks with a beat; Acts: which small things it does while he stands, Pace how slowly
S.Styles = {
	-- a fruit bat's beat, slowed down to the weight of a dragon: the whole skin takes the air on the way down; on the way up the elbow leads, the
	-- hand hangs, the wing is half folded, and it opens again at the top
	dragon = { Hz = 1.05, Work = 0.35, Down = 0.44, Bob = 0.42,
		Glide = { Beats = { 5, 7 }, Secs = { 0.9, 1.5 }, Pose = { 7, 0, 0, 0, 0.02, 0, -0.03, 2, 4, 7, 0 } },
		Dive = { 0, 20, -4, 0.35, 0.42, 0.45, 0.6, 0, 2, 4, 0 }, Fast = 0.12,
		Lean = { -13, 4, 0, 0.14, 0.26, 0.28, 0.34, 0, -2, 0, -4 }, LeanUp = 0.2,
		Give = { W = 13, Z = 0.42, Lag = 0.055, Most = 24 }, Belly = { 0.24, 0.62 },
		Acts = { "Resettle", "Stretch", "Shrug", "Shake", "Flick" }, Pace = 1.15,
		Beat = {
			{ 0, 47, 2, -2, 0, 0.03, 0.03, -0.02, 4, 6, 2, 0 },
			{ 0.1, 36, -5, -10, 0, 0, 0, -0.06, 3, 9, 8, -2 },
			{ 0.22, 6, -11, -12, 0, 0, 0, -0.06, 1, 9, 10, -4 },
			{ 0.34, -24, -13, -7, 0, 0, 0, -0.03, -1, 4, 6, -2 },
			{ 0.44, -37, -8, 0, 0.03, 0.08, 0.06, 0, -3, -6, -4, 2 },
			{ 0.54, -26, 5, 9, 0.1, 0.38, 0.32, 0.24, -8, -20, -12, 8 },
			{ 0.68, 4, 14, 14, 0.14, 0.58, 0.5, 0.42, -10, -24, -12, 10 },
			{ 0.81, 32, 13, 10, 0.08, 0.38, 0.36, 0.28, -3, -14, -8, 6 },
			{ 0.92, 46, 8, 3, 0.02, 0.13, 0.14, 0.08, 3, -2, -4, 2 },
		} },
	-- few deep strokes of a narrow, pointed wing, then a flat glide; the faster he is, the more it shuts, down to the stoop
	falcon = { Hz = 2.5, Work = 0.3, Down = 0.45, Bob = 0.2,
		Glide = { Beats = { 3, 4 }, Secs = { 1.1, 1.9 }, Pose = { -2, 24, -2, 0.12, 0.26, 0.22, 0.8, 0, -2, -3, 0 } },
		Dive = { -8, 40, -6, 0.62, 0.7, 0.66, 0.95, 0, -4, -4, 0 }, Fast = 0.45,
		Lean = { -26, 6, 0, 0.1, 0.16, 0.14, 0.1, 0, 0, 0, -6 }, LeanUp = 0.9,
		Give = { W = 26, Z = 0.6, Lag = 0.018, Most = 10 }, Belly = { 0.08, 0.2 },
		Acts = { "Flick", "Resettle", "Shake" }, Pace = 0.7,
		Beat = {
			{ 0, 34, 14, 0, 0.05, 0.16, 0.12, 0.7, 2, 2, 0, 0 },
			{ 0.12, 24, 8, -8, 0.03, 0.12, 0.08, 0.68, 1, 4, 3, -2 },
			{ 0.25, -2, 6, -10, 0.03, 0.12, 0.08, 0.68, 0, 5, 4, -4 },
			{ 0.36, -26, 8, -6, 0.04, 0.14, 0.1, 0.7, -1, 2, 2, -2 },
			{ 0.45, -35, 14, 0, 0.07, 0.2, 0.16, 0.74, -2, -4, -2, 2 },
			{ 0.58, -22, 25, 8, 0.13, 0.34, 0.32, 0.82, -4, -10, -5, 6 },
			{ 0.73, 8, 29, 9, 0.15, 0.36, 0.36, 0.84, -3, -10, -5, 6 },
			{ 0.88, 30, 21, 4, 0.09, 0.24, 0.22, 0.76, 1, -3, -2, 2 },
		} },
	-- a small wing that goes to the front and to the back, not up and down, and turns over at both ends: the tip draws a lying eight
	hummingbird = { Hz = 6.5, Work = 0.15, Down = 0.5, Bob = 0.05,
		Dive = { 0, 24, 0, 0.6, 0.7, 0.7, 0.8, 0, 0, 0, 0 }, Fast = 0.3,
		Lean = { -12, 4, 0, 0.04, 0.05, 0.05, 0.05, 0, 0, 0, 0 }, LeanUp = 1,
		Give = { W = 40, Z = 0.7, Lag = 0.004, Most = 8 }, Belly = { 0.04, 0.1 },
		Acts = { "Shake", "Flick", "Shake", "Resettle" }, Pace = 0.45,
		Beat = {
			{ 0, 14, 50, 4, 0.5, 0.6, 0.5, 0.66, 0, 0, -4, 0 },
			{ 0.13, 2, 34, -24, 0.48, 0.58, 0.48, 0.64, 0, 3, 4, -14 },
			{ 0.25, 10, 10, -32, 0.46, 0.56, 0.46, 0.62, 0, 4, 6, -18 },
			{ 0.38, 24, -14, -22, 0.48, 0.58, 0.48, 0.64, 0, 3, 4, -12 },
			{ 0.5, 16, -28, 6, 0.5, 0.6, 0.5, 0.66, 0, 0, -4, 0 },
			{ 0.63, 2, -12, 34, 0.51, 0.62, 0.52, 0.68, 0, -3, -6, 14 },
			{ 0.75, 10, 12, 40, 0.52, 0.62, 0.52, 0.68, 0, -4, -8, 18 },
			{ 0.88, 24, 36, 30, 0.51, 0.61, 0.51, 0.67, 0, -3, -6, 12 },
		} },
	-- an albatross: long, level, locked. One slow wave runs out to the tips
	glider = { Hz = 0.34, Work = 0.9, Down = 0.5, Bob = 0.5,
		Dive = { -4, 16, -4, 0.1, 0.14, 0.14, 0.2, 0, -2, -2, 0 }, Fast = 0.2,
		Lean = { -20, 2, 0, 0, 0.04, 0.05, 0.04, 0, -4, -4, -4 }, LeanUp = 1,
		Give = { W = 9, Z = 0.6, Lag = 0.05, Most = 16 }, Belly = { 0.2, 0.3 },
		Acts = { "Stretch", "Shrug", "Resettle" }, Pace = 1.4,
		Beat = {
			{ 0, 10, 2, 0, -0.1, -0.1, -0.04, 0.12, 1, -3, -6, 0 },
			{ 0.13, 8, 1, -1, -0.1, -0.1, -0.05, 0.1, 0, 1, -4, 0 },
			{ 0.25, 4, 0, -2, -0.1, -0.1, -0.06, 0.08, -1, 5, 2, 0 },
			{ 0.38, 0, 0, -2, -0.1, -0.1, -0.06, 0.08, -2, 6, 8, 0 },
			{ 0.5, -2, 1, -1, -0.1, -0.1, -0.05, 0.1, -2, 4, 11, 0 },
			{ 0.63, 0, 2, 1, -0.1, -0.09, -0.04, 0.12, -1, 0, 8, 0 },
			{ 0.75, 4, 3, 2, -0.1, -0.09, -0.03, 0.14, 1, -4, 1, 0 },
			{ 0.88, 8, 3, 1, -0.1, -0.1, -0.03, 0.14, 2, -5, -5, 0 },
		} },
	-- wide and soft: the wings meet over the head, fall open and drag their tips behind them like cloth
	moth = { Hz = 1.75, Work = 0.3, Down = 0.52, Bob = 0.55,
		Glide = { Beats = { 6, 9 }, Secs = { 0.35, 0.6 }, Pose = { 34, -4, 0, 0, 0, 0, -0.08, 0, 6, 10, 0 } },
		Dive = { 24, 12, 0, 0.15, 0.15, 0.2, 0.2, 0, 4, 6, 0 }, Fast = 0.1,
		Lean = { -14, 4, 0, 0.04, 0.06, 0.06, 0.06, 0, 0, 0, 0 }, LeanUp = 0.8,
		Give = { W = 9, Z = 0.5, Lag = 0.06, Most = 34 }, Belly = { 0.3, 0.75 },
		Acts = { "Flick", "Resettle", "Shrug" }, Pace = 1,
		Beat = {
			{ 0, 64, -4, 0, 0, 0.02, 0, -0.08, 4, 2, -8, 0 },
			{ 0.13, 56, -8, -6, 0, 0, 0, -0.1, 6, 14, 14, 0 },
			{ 0.26, 26, -10, -8, 0, 0, 0, -0.1, 4, 18, 22, 0 },
			{ 0.4, -10, -10, -4, 0, 0, 0, -0.1, 0, 12, 18, 0 },
			{ 0.52, -30, -4, 0, 0, 0.03, 0.03, -0.06, -4, -2, 2, 0 },
			{ 0.65, -14, 4, 6, 0.02, 0.1, 0.12, 0, -8, -18, -20, 0 },
			{ 0.78, 20, 6, 8, 0.02, 0.1, 0.14, 0.02, -6, -20, -26, 0 },
			{ 0.9, 50, 2, 4, 0, 0.05, 0.06, -0.04, 0, -10, -20, 0 },
		} },
	-- slow and silent: big round arcs, a long moment at the top and at the bottom, the wrist always ahead of the soft hand
	owl = { Hz = 0.95, Work = 0.3, Down = 0.46, Bob = 0.34,
		Glide = { Beats = { 4, 6 }, Secs = { 1.4, 2.4 }, Pose = { 12, -4, 2, 0, 0.04, 0, -0.12, 2, 3, 8, 0 } },
		Dive = { 6, 12, 0, 0.2, 0.26, 0.24, 0.2, 0, 2, 4, 0 }, Fast = 0.1,
		Lean = { -18, 4, 0, 0.05, 0.1, 0.1, 0.06, 0, 0, 0, -2 }, LeanUp = 0.8,
		Give = { W = 8, Z = 0.62, Lag = 0.06, Most = 30 }, Belly = { 0.28, 0.5 },
		Acts = { "Shrug", "Resettle", "Stretch" }, Pace = 1.4,
		Beat = {
			{ 0, 54, -2, 0, 0, 0.04, 0, -0.1, 4, 6, 6, 0 },
			{ 0.1, 50, -5, -4, 0, 0.02, 0, -0.12, 5, 10, 14, 0 },
			{ 0.24, 16, -10, -8, 0, 0, 0, -0.12, 2, 10, 18, 0 },
			{ 0.36, -28, -10, -4, 0, 0.02, 0.02, -0.1, -2, 4, 10, 0 },
			{ 0.46, -46, -4, 0, 0, 0.06, 0.05, -0.08, -5, -8, -6, 0 },
			{ 0.56, -42, 4, 5, 0.03, 0.16, 0.14, -0.04, -8, -20, -18, 4 },
			{ 0.72, 6, 8, 10, 0.05, 0.24, 0.22, 0, -6, -22, -22, 6 },
			{ 0.88, 46, 3, 5, 0.02, 0.12, 0.1, -0.06, 2, -8, -14, 2 },
		} },
	-- locked like a jet's wing: it never beats, the hands and the tips steer
	jet = { Hz = 0.5, Work = 0.4, Down = 0.5, Bob = 0.12, Still = true,
		Dive = { -8, 44, -2, 0.34, 0.44, 0.4, 0.95, 0, 0, 0, 0 }, Fast = 0.5,
		Lean = { -10, 0, 0, 0, 0, 0, 0, 0, -10, -14, -16 }, LeanUp = 1,
		Give = { W = 34, Z = 0.75, Lag = 0.006, Most = 8 }, Belly = { 0.04, 0.06 },
		Acts = { "Flick", "Shake", "Stretch" }, Pace = 0.8,
		Beat = {
			{ 0, -9, 32, -2, 0.05, 0.2, 0.14, 0.78, 0, 0, 0, 0 },
			{ 0.13, -8.6, 32, -2, 0.05, 0.2, 0.14, 0.78, 0, 1, 2, 2 },
			{ 0.25, -8, 32, -2, 0.05, 0.2, 0.14, 0.78, 0, 1.4, 3, 3 },
			{ 0.38, -8.4, 32, -2, 0.05, 0.2, 0.14, 0.78, 0, 0.6, 1, 1 },
			{ 0.5, -9, 32, -2, 0.05, 0.2, 0.14, 0.78, 0, -0.4, -1, -1 },
			{ 0.63, -9.6, 32, -2, 0.05, 0.2, 0.14, 0.78, 0, -1.2, -3, -3 },
			{ 0.75, -10, 32, -2, 0.05, 0.2, 0.14, 0.78, 0, -1, -2, -2 },
			{ 0.88, -9.5, 32, -2, 0.05, 0.2, 0.14, 0.78, 0, -0.4, -1, -1 },
		} },
}

return S
