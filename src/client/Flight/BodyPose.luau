--!strict
-- BodyPose (client, Day 10): the one place that poses a character's body by hand. FlightClient (launch crouch, flight,
-- stall), CutsceneClient (the fall, the wake-up, riding) and BodyMotion (other players in the air) all call it.
-- A pose maps a limb to a turn (x, y, z) in radians, in the space of the part the limb hangs from: X right, Y up, Z
-- back. +x swings a hanging limb forward and tips a standing part backward. R15 and R6 names are both covered; a pose may
-- give "Elbow" / "Knee" for both sides. "Root" turns the whole body about the hips and RootDrop.X (0..1) lowers the hips
-- toward the ground (1 = lying), without moving the HumanoidRootPart.
-- The write is Transform = C0rot^-1 * R * C0rot in PreSimulation, after the Animator (in the render step the Animator's
-- own write wins). A joint is a Motor6D, or an AnimationConstraint on avatars with Roblox's upgraded joints, where
-- Attachment0 does the work of Part0 and C0.
--
-- REACTIONS (owner, 2026-12-22: "Use the salute animation less, have more human expression / visuals"): what a person does,
-- with a wind-up, a hit and a follow-through; the owner's avatar has a painted face, so the body does the acting.
--   handsToCheeks  handsOnHead (a step back)  mouthCovered  jumpForJoy  fistPull  kneesGiveWay  leanCurious  peekFingers (over them)
--   shieldFace  bellyLaugh  reachToPet  hugPet  hugSmall (on his knees, for a small pet)  bowledOver  wipeEyes  startleJump  clapping  adoreIt  pointAtIt  backAway
-- and, 2026-12-23 (owner: "Some of our animations / cutscenes are repetitive"), so that no film needs another one's move (docs/FILM_VARIETY.md section 9):
--   sitDown (with a plump)  doubleTake  spinRound  breatheOut  shiver  tiptoe (on the spot: the film moves him)  dizzy  bow  yawnStretch  dustOff  victoryDance
--   airPunch  heelClick  starfish  pleading  cantLook  countFingers  scratchHead  shrug  leanIntoWind (on the spot)  slapKnee  wideHug (something far bigger than he)
--   crouchHide  reachUpTiptoe  beckon  chestPat  kneesKnock
-- BodyPose.React(name, t, from, out) poses `out` for the t-th second of one that set out from the pose `from`, and returns how
-- far the hips stand from their place (RootMove, studs: hops, steps back). Their single poses are in POSES too:
--   cheeks headHold spring leap fistsUp buckle kneesDown leanOver hideEyes peekOut crossArms bellyHold bellyFold handOut
--   openArms hugAir hugKneel joy yes recoil fallBack lieLaugh eyesWipe adore clapOpen clapShut pointFar startled
--   seated chestOut sagged wrapped sneakL sneakR bowed stretched brushL brushR grooveL grooveR punchUp heelsUp star plead lookAway fingers scratch shrugged
--   windL windR slapUp slapDown cheekOn crouchSmall grabUp comeOut comeIn heart kneesIn
local BodyPose = {}

export type Pose = { [string]: Vector3 }
export type Rig = { char: Model, motors: { any }, q: { CFrame }, qi: { CFrame }, kinds: { string }, knees: boolean, drop: number, rootOn: boolean, root: number, legs: { { number } }, c0: { CFrame }, c1: { CFrame }, parts: { BasePart }, floor: number }

local KIND: { [string]: string } = {
	LeftShoulder = "LArm", ["Left Shoulder"] = "LArm", RightShoulder = "RArm", ["Right Shoulder"] = "RArm",
	LeftElbow = "LElbow", RightElbow = "RElbow", LeftHip = "LLeg", ["Left Hip"] = "LLeg", RightHip = "RLeg",
	["Right Hip"] = "RLeg", LeftKnee = "LKnee", RightKnee = "RKnee", Neck = "Neck", Waist = "Waist", Root = "Root", RootJoint = "Root",
}
local BOTH: { [string]: string } = { LElbow = "Elbow", RElbow = "Elbow", LKnee = "Knee", RKnee = "Knee" }
local KINDS = { "LArm", "RArm", "LElbow", "RElbow", "LLeg", "RLeg", "LKnee", "RKnee", "Neck", "Waist", "Root", "RootDrop", "RootMove" }
local ZERO = Vector3.zero

local function V(x: number, y: number?, z: number?): Vector3
	return Vector3.new(x, y or 0, z or 0)
end

local POSES: { [string]: Pose } = {
	-- the launch pad: knees about 25 degrees, torso forward, arms swept behind, head up sighting the first gate
	crouchPad = { LArm = V(-0.5, 0, -0.18), RArm = V(-0.5, 0, 0.18), Elbow = V(0.2), LLeg = V(0.44), RLeg = V(0.44), Knee = V(-0.75), Neck = V(0.52), Waist = V(-0.31) },
	-- flying: arms swept back, legs trailing, chest up, eyes along the path
	flight = { LArm = V(-0.45, 0, -0.3), RArm = V(-0.45, 0, 0.3), Elbow = V(0.25), LLeg = V(-0.15, 0, -0.08), RLeg = V(-0.15, 0, 0.08), Knee = V(-0.3), Neck = V(0.55), Waist = V(0.1) },
	-- falling, the pet in sight: arms reach out wide, knees tuck, chin down toward it
	brace = { LArm = V(0.6, 0, -0.9), RArm = V(0.6, 0, 0.9), Elbow = V(0.3), LLeg = V(0.55, 0, -0.25), RLeg = V(0.55, 0, 0.25), Knee = V(-0.9), Waist = V(0.12), Neck = V(-0.35) },
	-- astride a four-legged or long-bodied mount: thighs forward and apart, shins down its flanks, hands on its neck
	sit = { LArm = V(0.95, 0, 0.18), RArm = V(0.95, 0, -0.18), Elbow = V(0.55), LLeg = V(1.05, 0, -0.42), RLeg = V(1.05, 0, 0.42), Knee = V(-1.35), Waist = V(-0.22), Neck = V(0.12) },
	-- standing on an upright creature's head or a slime's top: knees soft, arms out for balance
	ride = { LArm = V(0.25, 0, -0.55), RArm = V(0.25, 0, 0.55), Elbow = V(0.35), LLeg = V(0.25, 0, -0.16), RLeg = V(0.25, 0, 0.16), Knee = V(-0.5), Waist = V(-0.12), Neck = V(0.1) },
	-- Day 9, the landing: a deep crouch that takes the drop, then plain standing on the grass
	crouch = { LArm = V(0.5, 0, -0.8), RArm = V(0.5, 0, 0.8), Elbow = V(0.5), LLeg = V(1.1, 0, -0.2), RLeg = V(1.1, 0, 0.2), Knee = V(-1.7), Waist = V(-0.45), Neck = V(0.3) },
	rest = { LArm = V(0.06, 0, -0.1), RArm = V(0.06, 0, 0.1), Elbow = V(0.2), LLeg = V(0, 0, -0.05), RLeg = V(0, 0, 0.05), Neck = V(0.05) },
}
-- Day 10, the fall and the wake-up, in degrees
for name, p in {
	fallGasp = { Waist = V(12), Neck = V(25), LArm = V(120, 0, -50), RArm = V(135, 0, 45), LElbow = V(25), RElbow = V(25), LLeg = V(35, 0, -18), RLeg = V(-10, 0, 12), LKnee = V(-40), RKnee = V(-15) },
	fallReach = { Waist = V(-10), Neck = V(-20), LArm = V(78, 0, -28), RArm = V(86, 0, 34), LElbow = V(22), RElbow = V(30), LLeg = V(52, 0, -14), RLeg = V(40, 0, 16), LKnee = V(-38), RKnee = V(-52) },
	fallBrace = { Waist = V(-22), Neck = V(-28), LArm = V(110, 0, 20), RArm = V(105, 0, -18), LElbow = V(95), RElbow = V(95), LLeg = V(75, 0, -8), RLeg = V(68, 0, 8), LKnee = V(-80), RKnee = V(-80) },
	lie = { Root = V(90), RootDrop = V(1), Waist = V(4, 0, 3), Neck = V(-8, 18), LArm = V(-5, 0, -35), RArm = V(-5, 0, 50), LElbow = V(12), RElbow = V(20), LLeg = V(4, 0, -10), RLeg = V(25, 0, 12), LKnee = V(-6), RKnee = V(-45) },
	headUp = { Root = V(82), RootDrop = V(1), Waist = V(-10), Neck = V(-30), LArm = V(-20, 0, -25), RArm = V(-20, 0, 30), LElbow = V(35), RElbow = V(35), LLeg = V(4, 0, -10), RLeg = V(25, 0, 12), LKnee = V(-6), RKnee = V(-45) },
	sitUp = { Root = V(22), RootDrop = V(1), Waist = V(-18), Neck = V(10), LArm = V(-38, 0, -18), RArm = V(-38, 0, 18), LElbow = V(8), RElbow = V(8), LLeg = V(83, 0, -10), RLeg = V(98, 0, 8), LKnee = V(-30), RKnee = V(-60) },
	lookBack = { Root = V(22), RootDrop = V(1), Waist = V(-10, 28), Neck = V(5, 60), LArm = V(-38, 0, -18), RArm = V(30, 0, 10), LElbow = V(8), RElbow = V(40), LLeg = V(83, 0, -10), RLeg = V(98, 0, 8), LKnee = V(-30), RKnee = V(-60) },
	kneel = { Root = V(-12), RootDrop = V(0.55), Waist = V(-14, 10), Neck = V(12, 25), LArm = V(25, 0, -15), RArm = V(45, 0, 8), LElbow = V(30), RElbow = V(55), LLeg = V(-5, 0, -6), RLeg = V(75, 0, 6), LKnee = V(-100), RKnee = V(-95) },
	stand = { Root = V(0), Neck = V(-4), LArm = V(5, 0, -8), RArm = V(5, 0, 8), LElbow = V(12), RElbow = V(12), LKnee = V(-4), RKnee = V(-4) },
	greetLow = { Root = V(-14), RootDrop = V(0.18), Waist = V(-12), Neck = V(-16, 0, 6), LArm = V(12, 0, -12), RArm = V(62, 0, 6), LElbow = V(25), RElbow = V(28), LLeg = V(28, 0, -6), RLeg = V(22, 0, 6), LKnee = V(-50), RKnee = V(-42) },
	greetHigh = { Root = V(4), Waist = V(6), Neck = V(22), LArm = V(8, 0, -10), RArm = V(150, 0, 14), LElbow = V(15), RElbow = V(20), LKnee = V(-4), RKnee = V(-4) },
	-- Day 12 (Cinematics): both arms up
	cheer = { Waist = V(8), Neck = V(18), LArm = V(165, 0, -22), RArm = V(165, 0, 22), LElbow = V(12), RElbow = V(12), LKnee = V(-6), RKnee = V(-6) },
	-- 2026-12-19, the after-fall remake (qa/canvas/10-motion-storyboards/v2-*). The storm gust: twisted round to look back
	-- at Aeolus with an arm up, folded in half by his blast
	lookBackGust = { Waist = V(-4, 32), Neck = V(12, 72, 6), LArm = V(35, 0, -75), RArm = V(150, 0, 28), LElbow = V(25), RElbow = V(30), LLeg = V(18, 0, -10), RLeg = V(-8, 0, 10), LKnee = V(-30), RKnee = V(-45) },
	gustHit = { Waist = V(-42), Neck = V(-18, 0, 8), LArm = V(65, 0, -25), RArm = V(55, 0, 30), LElbow = V(35), RElbow = V(40), LLeg = V(72, 0, -8), RLeg = V(64, 0, 8), LKnee = V(-25), RKnee = V(-35) },
	-- the Icarus tumble: balled up, then flailing, the stretch for a storm cloud, belly down and spread to brace for the ground
	tumble = { Waist = V(-28), Neck = V(-25), LArm = V(70, 0, -25), RArm = V(65, 0, 25), LElbow = V(95), RElbow = V(95), LLeg = V(85, 0, -10), RLeg = V(80, 0, 10), LKnee = V(-105), RKnee = V(-100) },
	flail = { Waist = V(10), Neck = V(22), LArm = V(140, 0, -75), RArm = V(95, 0, 95), LElbow = V(30), RElbow = V(20), LLeg = V(35, 0, -28), RLeg = V(-22, 0, 25), LKnee = V(-45), RKnee = V(-15) },
	grabMiss = { Waist = V(-6, 18), Neck = V(-10, 20), LArm = V(45, 0, -70), RArm = V(100, 0, 30), LElbow = V(30), RElbow = V(2), LLeg = V(25, 0, -15), RLeg = V(-12, 0, 12), LKnee = V(-40), RKnee = V(-12) },
	belly = { Waist = V(14), Neck = V(40), LArm = V(25, 0, -85), RArm = V(25, 0, 85), LElbow = V(35), RElbow = V(35), LLeg = V(-8, 0, -24), RLeg = V(-8, 0, 24), LKnee = V(-38), RKnee = V(-38) },
	-- the crash: sitting up dazed, a hand to the head (WakeReveal shakes the head no three times), and the head snapping
	-- to the clouds (the body's left, +X of the crash site) with a hand cupped to that ear
	dazedShake = { Root = V(22), RootDrop = V(1), Waist = V(-22, 0, 6), Neck = V(-10, 0, 14), LArm = V(150, 0, -30), RArm = V(-28, 0, 24), LElbow = V(120), RElbow = V(10), LLeg = V(80, 0, -14), RLeg = V(94, 0, 10), LKnee = V(-28), RKnee = V(-58) },
	leanListen = { Root = V(18), RootDrop = V(1), Waist = V(-14, 28), Neck = V(4, 58, 10), LArm = V(40, 0, -55), RArm = V(-34, 0, 22), LElbow = V(140), RElbow = V(10), LLeg = V(80, 0, -14), RLeg = V(94, 0, 10), LKnee = V(-28), RKnee = V(-58) },
	-- 2026-12-20, the storm clouds (storyboards v3, qa/canvas/10-motion-storyboards/v3-index.md): the stall's sputter,
	-- the reach after the stolen pets, the swipe that clears a cloud (wind-up, swipe, follow-through, the backhand, the
	-- two-handed push of a stubborn one), the shield of forearms when a cloud swells, and the point at the pick.
	-- RootDrop lowers the hips so the feet stay planted in the lunges.
	sputter = { Waist = V(-10), Neck = V(-18), LArm = V(-10, 0, -25), RArm = V(-10, 0, 25), LElbow = V(15), RElbow = V(15), LLeg = V(10, 0, -5), RLeg = V(14, 0, 5), LKnee = V(-25), RKnee = V(-25) },
	reachOut = { Waist = V(12, -15), Neck = V(20, -20), LArm = V(40, 0, -35), RArm = V(150, 0, 25), LElbow = V(30), RElbow = V(5), LLeg = V(-20, 0, -8), RLeg = V(-35, 0, 8), LKnee = V(-40), RKnee = V(-20) },
	swipeReady = { RootDrop = V(0.3), Waist = V(-6, -40), Neck = V(-5, 35), LArm = V(150, 0, -55), RArm = V(140, 0, -20), LElbow = V(25), RElbow = V(35), LLeg = V(-12, 0, -16), RLeg = V(18, 0, 14), LKnee = V(-30), RKnee = V(-45) },
	-- the swing turns the waist only 15 to 25 degrees toward the far side (2026-12-20 fix round: at 35 and 55 the back, and the
	-- folded wings on it, turned to the two-shot's lens on every swipe); the arms carry the swing across
	swipe = { RootDrop = V(0.35), Waist = V(-18, 15), Neck = V(-15, -10), LArm = V(60, 0, 40), RArm = V(45, 0, 70), LElbow = V(8), RElbow = V(8), LLeg = V(-20, 0, -14), RLeg = V(35, 0, 10), LKnee = V(-20), RKnee = V(-55) },
	swipeFollow = { RootDrop = V(0.2), Waist = V(-8, 25), Neck = V(0, -20), LArm = V(95, 0, 70), RArm = V(110, 0, 80), LElbow = V(20), RElbow = V(20), LLeg = V(-25, 0, -12), RLeg = V(28, 0, 12) },
	swipeBack = { Waist = V(-16, -45), LArm = V(55, 0, -75), RArm = V(50, 0, -40), LLeg = V(30, 0, -10), RLeg = V(-20, 0, 12) },
	push = { RootDrop = V(0.3), Waist = V(-20, 10), LArm = V(85, 0, -10), RArm = V(85, 0, 10), LElbow = V(10), RElbow = V(10), LLeg = V(-30, 0, -10), RLeg = V(30, 0, 8), RKnee = V(-50) },
	shield = { Root = V(10), RootDrop = V(0.25), Waist = V(8), Neck = V(-15, 0, 8), LArm = V(76, 0, 22), RArm = V(76, 0, -22), LElbow = V(82), RElbow = V(82), LLeg = V(-25, 0, -12), LKnee = V(-35), RKnee = V(-20) },
	point = { Waist = V(4, 20), Neck = V(-6, 25), LArm = V(5, 0, -8), RArm = V(80, 0, 35), RElbow = V(0) },
	gasp = { Waist = V(6), Neck = V(10), LArm = V(38, 0, 28), RArm = V(38, 0, -28), LElbow = V(140), RElbow = V(140), LKnee = V(-6), RKnee = V(-6) },
	fistPump = { Waist = V(6, -8), Neck = V(12), LArm = V(15, 0, -10), RArm = V(110, 0, 28), LElbow = V(15), RElbow = V(115), LKnee = V(-8), RKnee = V(-8) },
	-- the whisk-away: one arm high after the clouds the wind takes; the greeting on one knee
	reachUp = { Waist = V(12), Neck = V(38), LArm = V(30, 0, -32), RArm = V(176, 0, 12), LElbow = V(25), RElbow = V(4), LKnee = V(-2), RKnee = V(-2) },
	hugLow = { Root = V(-8), RootDrop = V(0.55), Waist = V(-6), Neck = V(10), LArm = V(55, 0, -72), RArm = V(55, 0, 72), LElbow = V(22), RElbow = V(22), LLeg = V(-5, 0, -6), RLeg = V(75, 0, 6), LKnee = V(-100), RKnee = V(-95) },
	hugClose = { Root = V(-6), RootDrop = V(0.55), Waist = V(-14), Neck = V(-20, 0, 10), LArm = V(70, 0, 28), RArm = V(70, 0, -28), LElbow = V(88), RElbow = V(88), LLeg = V(-5, 0, -6), RLeg = V(75, 0, 6), LKnee = V(-100), RKnee = V(-95) },
	-- 2026-12-22, the poses of the reactions below. A film usually sees him from his right: where one arm has to rise to the face
	-- or above it, it is the left one
	cheeks = { RootDrop = V(0.05), Waist = V(5), Neck = V(8), LArm = V(85, -13, 53), RArm = V(85, 13, -53), LElbow = V(128), RElbow = V(128), LLeg = V(14, 0, 4), RLeg = V(6, 0, -4), LKnee = V(-26), RKnee = V(-18) },
	headHold = { RootDrop = V(0.06), Waist = V(12), Neck = V(12), LArm = V(91, -53, -59), RArm = V(91, 53, 59), LElbow = V(100), RElbow = V(100), LLeg = V(22, 0, -8), RLeg = V(-20, 0, 8), LKnee = V(-20), RKnee = V(-14) },
	spring = { RootDrop = V(0.34), Waist = V(-36), Neck = V(24), LArm = V(-52, 0, -16), RArm = V(-52, 0, 16), LElbow = V(22), RElbow = V(22), LLeg = V(62, 0, -10), RLeg = V(62, 0, 10), LKnee = V(-98), RKnee = V(-98) },
	leap = { Waist = V(14), Neck = V(14), LArm = V(168, 0, -28), RArm = V(168, 0, 28), LElbow = V(8), RElbow = V(8), LLeg = V(-14, 0, -12), RLeg = V(24, 0, 12), LKnee = V(-70), RKnee = V(-62) },
	fistsUp = { RootDrop = V(0.02), Waist = V(8), Neck = V(12), LArm = V(146, 0, -18), RArm = V(146, 0, 18), LElbow = V(52), RElbow = V(52), LLeg = V(-10, 0, -10), RLeg = V(14, 0, 10), LKnee = V(-6), RKnee = V(-20) },
	buckle = { RootDrop = V(0.3), Waist = V(-14), Neck = V(-6), LArm = V(22, 0, -22), RArm = V(22, 0, 22), LElbow = V(12), RElbow = V(12), LLeg = V(52, 0, 6), RLeg = V(52, 0, -6), LKnee = V(-88), RKnee = V(-88) },
	kneesDown = { RootDrop = V(0.6), Waist = V(10), Neck = V(24), LArm = V(14, 0, -18), RArm = V(14, 0, 18), LElbow = V(10), RElbow = V(10), LLeg = V(-2, 0, -12), RLeg = V(-2, 0, 12), LKnee = V(-92), RKnee = V(-92) },
	leanOver = { RootDrop = V(0.04), Waist = V(-32), Neck = V(28), LArm = V(-34, 0, 14), RArm = V(-34, 0, -14), LElbow = V(18), RElbow = V(18), LLeg = V(18, 0, -4), RLeg = V(-34, 0, 4), LKnee = V(-14), RKnee = V(-34) },
	hideEyes = { RootDrop = V(0.1), Waist = V(-8), Neck = V(-10), LArm = V(100, -1, 43), RArm = V(100, 1, -43), LElbow = V(56), RElbow = V(56), LLeg = V(20, 0, 4), RLeg = V(14, 0, -4), LKnee = V(-36), RKnee = V(-30) },
	peekOut = { RootDrop = V(0.06), Waist = V(0, 8), Neck = V(10, -8, 12), LArm = V(74, -4, 48), RArm = V(66, 4, -48), LElbow = V(66), RElbow = V(74), LLeg = V(18, 0, 4), RLeg = V(8, 0, -4), LKnee = V(-30), RKnee = V(-20) },
	crossArms = { RootDrop = V(0.24), Waist = V(-22), Neck = V(-8), LArm = V(112, 4, 50), RArm = V(98, -4, -50), LElbow = V(40), RElbow = V(44), LLeg = V(42, 0, -14), RLeg = V(-30, 0, 14), LKnee = V(-50), RKnee = V(-30) },
	bellyHold = { RootDrop = V(0.04), Waist = V(18), Neck = V(20), LArm = V(15, -4, 49), RArm = V(15, 4, -49), LElbow = V(61), RElbow = V(61), LLeg = V(10, 0, -9), RLeg = V(-4, 0, 9), LKnee = V(-20), RKnee = V(-8) },
	bellyFold = { RootDrop = V(0.16), Waist = V(-38), Neck = V(6), LArm = V(26, -4, 46), RArm = V(26, 4, -46), LElbow = V(66), RElbow = V(66), LLeg = V(36, 0, -10), RLeg = V(28, 0, 10), LKnee = V(-52), RKnee = V(-44) },
	handOut = { Root = V(-12), RootDrop = V(0.5), Waist = V(-14, -12), Neck = V(20, 8), LArm = V(78, 0, 2), RArm = V(34, 0, 4), LElbow = V(12), RElbow = V(48), LLeg = V(-2, 0, -8), RLeg = V(80, 0, 10), LKnee = V(-98), RKnee = V(-86) },
	hugKneel = { Root = V(-8), RootDrop = V(0.6), Waist = V(-16), Neck = V(8, 0, 10), LArm = V(66, -6, 24), RArm = V(66, 6, -24), LElbow = V(56), RElbow = V(56), LLeg = V(6, 0, -12), RLeg = V(6, 0, 12), LKnee = V(-92), RKnee = V(-92) },
	openArms = { RootDrop = V(0.12), Waist = V(-14), Neck = V(14), LArm = V(72, 0, -62), RArm = V(72, 0, 62), LElbow = V(16), RElbow = V(16), LLeg = V(26, 0, -10), RLeg = V(8, 0, 10), LKnee = V(-40), RKnee = V(-30) },
	hugAir = { RootDrop = V(0.1), Waist = V(-12), Neck = V(4, 0, 10), LArm = V(74, -6, 24), RArm = V(74, 6, -24), LElbow = V(58), RElbow = V(58), LLeg = V(20, 0, -8), RLeg = V(12, 0, 8), LKnee = V(-34), RKnee = V(-28) },
	joy = { Waist = V(10), Neck = V(22), LArm = V(158, 0, -30), RArm = V(158, 0, 30), LElbow = V(22), RElbow = V(22), LLeg = V(-4, 0, -10), RLeg = V(-4, 0, 10), LKnee = V(-10), RKnee = V(-10) }, -- both arms up
	yes = { RootDrop = V(0.14), Waist = V(-3), Neck = V(16), LArm = V(-34, 0, -14), RArm = V(-34, 0, 14), LElbow = V(112), RElbow = V(112), LLeg = V(20, 0, -10), RLeg = V(-8, 0, 10), LKnee = V(-34), RKnee = V(-26) }, -- both fists pulled in at the waist
	recoil = { RootDrop = V(0.08), Waist = V(12), Neck = V(-2), LArm = V(52, 0, -30), RArm = V(52, 0, 30), LElbow = V(66), RElbow = V(66), LLeg = V(26, 0, -8), RLeg = V(-30, 0, 8), LKnee = V(-16), RKnee = V(-20) },
	fallBack = { Root = V(52), RootDrop = V(0.55), Waist = V(-16), Neck = V(-14), LArm = V(104, 0, -74), RArm = V(104, 0, 74), LElbow = V(20), RElbow = V(20), LLeg = V(66, 0, -16), RLeg = V(38, 0, 16), LKnee = V(-30), RKnee = V(-60) },
	lieLaugh = { Root = V(90), RootDrop = V(1), Waist = V(-10), Neck = V(-14), LArm = V(15, -4, 49), RArm = V(15, 4, -49), LElbow = V(61), RElbow = V(61), LLeg = V(76, 0, -10), RLeg = V(42, 0, 10), LKnee = V(-80), RKnee = V(-52) },
	eyesWipe = { RootDrop = V(0.06), Waist = V(-10), Neck = V(-14), LArm = V(84, -14, 44), RArm = V(84, 14, -44), LElbow = V(104), RElbow = V(104), LLeg = V(12, 0, 2), RLeg = V(4, 0, -2), LKnee = V(-22), RKnee = V(-12) }, -- both hands: one alone at the brow would be a salute
	adore = { RootDrop = V(0.05), Waist = V(4, 0, 5), Neck = V(6, 0, 13), LArm = V(64, -9, 65), RArm = V(56, 10, -62), LElbow = V(85), RElbow = V(76), LLeg = V(12, 0, 6), RLeg = V(6, 0, -5), LKnee = V(-24), RKnee = V(-16) },
	clapOpen = { Waist = V(4), Neck = V(10), LArm = V(43, -3, 10), RArm = V(43, 3, -10), LElbow = V(90), RElbow = V(90), LLeg = V(8, 0, -6), RLeg = V(-6, 0, 6), LKnee = V(-14), RKnee = V(-8) },
	clapShut = { Waist = V(-2), Neck = V(6), LArm = V(51, -6, 52), RArm = V(51, 6, -52), LElbow = V(64), RElbow = V(64), LLeg = V(14, 0, -6), RLeg = V(0, 0, 6), LKnee = V(-26), RKnee = V(-18) },
	pointFar = { Waist = V(4, -16), Neck = V(8, 10), LArm = V(104, 0, -4), RArm = V(-24, 0, 16), LElbow = V(2), RElbow = V(108), LLeg = V(8, 0, -8), RLeg = V(-10, 0, 8), LKnee = V(-10), RKnee = V(-6) },
	startled = { Waist = V(8), Neck = V(-10), LArm = V(64, 0, -78), RArm = V(64, 0, 78), LElbow = V(30), RElbow = V(30), LLeg = V(34, 0, -20), RLeg = V(20, 0, 20), LKnee = V(-62), RKnee = V(-54) },
	-- 2026-12-23, the poses of the second lot of reactions
	seated = { Root = V(10), RootDrop = V(1), Waist = V(-8), Neck = V(4), LArm = V(-34, 0, -20), RArm = V(-34, 0, 20), LElbow = V(6), RElbow = V(6), LLeg = V(84, 0, -16), RLeg = V(84, 0, 16), LKnee = V(-10), RKnee = V(-10) },
	chestOut = { Waist = V(14), Neck = V(12), LArm = V(-14, 0, -22), RArm = V(-14, 0, 22), LElbow = V(18), RElbow = V(18), LLeg = V(4, 0, -7), RLeg = V(-4, 0, 7), LKnee = V(-2), RKnee = V(-2) },
	sagged = { RootDrop = V(0.05), Waist = V(-22), Neck = V(-18), LArm = V(24, 0, -4), RArm = V(24, 0, 4), LElbow = V(8), RElbow = V(8), LLeg = V(20, 0, -6), RLeg = V(12, 0, 6), LKnee = V(-26), RKnee = V(-20) },
	wrapped = { RootDrop = V(0.07), Waist = V(-16), Neck = V(-10), LArm = V(40, -8, 52), RArm = V(34, 8, -54), LElbow = V(84), RElbow = V(78), LLeg = V(18, 0, 7), RLeg = V(12, 0, -7), LKnee = V(-34), RKnee = V(-26) },
	sneakL = { RootDrop = V(0.08), Waist = V(-22, 8), Neck = V(18, -8), LArm = V(58, 0, 6), RArm = V(70, 0, -6), LElbow = V(78), RElbow = V(70), LLeg = V(78, 0, -4), RLeg = V(12, 0, 6), LKnee = V(-86), RKnee = V(-28) },
	sneakR = { RootDrop = V(0.08), Waist = V(-22, -8), Neck = V(18, 8), LArm = V(70, 0, 6), RArm = V(58, 0, -6), LElbow = V(70), RElbow = V(78), LLeg = V(12, 0, -6), RLeg = V(78, 0, 4), LKnee = V(-28), RKnee = V(-86) },
	bowed = { RootDrop = V(0.08), Waist = V(-66), Neck = V(-6), LArm = V(48, -4, 44), RArm = V(6, 0, 74), LElbow = V(70), RElbow = V(8), LLeg = V(34, 0, -4), RLeg = V(-20, 0, 6), LKnee = V(-10), RKnee = V(-30) },
	stretched = { Waist = V(20, 0, 6), Neck = V(26, 0, 8), LArm = V(172, 0, -16), RArm = V(150, 0, 40), LElbow = V(6), RElbow = V(76), LLeg = V(-6, 0, -9), RLeg = V(-10, 0, 9), LKnee = V(-2), RKnee = V(-6) },
	brushL = { Waist = V(-16, -10), Neck = V(-22, 6), LArm = V(44, -4, 38), RArm = V(-8, 0, 20), LElbow = V(70), RElbow = V(28), LLeg = V(14, 0, -7), RLeg = V(-2, 0, 8), LKnee = V(-20), RKnee = V(-10) },
	brushR = { Waist = V(-16, 10), Neck = V(-22, -6), LArm = V(-8, 0, -20), RArm = V(44, 4, -38), LElbow = V(28), RElbow = V(70), LLeg = V(-2, 0, -8), RLeg = V(14, 0, 7), LKnee = V(-10), RKnee = V(-20) },
	grooveL = { RootDrop = V(0.08), Waist = V(4, 14, 14), Neck = V(6, -10, -10), LArm = V(150, 0, -34), RArm = V(38, 0, 26), LElbow = V(40), RElbow = V(104), LLeg = V(8, 0, -20), RLeg = V(30, 0, 8), LKnee = V(-14), RKnee = V(-54) },
	grooveR = { RootDrop = V(0.08), Waist = V(4, -14, -14), Neck = V(6, 10, 10), LArm = V(38, 0, -26), RArm = V(150, 0, 34), LElbow = V(104), RElbow = V(40), LLeg = V(30, 0, -8), RLeg = V(8, 0, 20), LKnee = V(-54), RKnee = V(-14) },
	punchUp = { Waist = V(10, 12), Neck = V(24, -6), LArm = V(176, 0, -4), RArm = V(-26, 0, 14), LElbow = V(2), RElbow = V(104), LLeg = V(-16, 0, -6), RLeg = V(58, 0, 8), LKnee = V(-14), RKnee = V(-88) },
	heelsUp = { Waist = V(4, 0, -16), Neck = V(6, 0, -10), LArm = V(18, 0, -112), RArm = V(18, 0, 112), LElbow = V(14), RElbow = V(14), LLeg = V(6, 0, 34), RLeg = V(6, 0, 42), LKnee = V(-46), RKnee = V(-46) },
	star = { Waist = V(8), Neck = V(16), LArm = V(8, 0, -132), RArm = V(8, 0, 132), LElbow = V(4), RElbow = V(4), LLeg = V(-2, 0, -46), RLeg = V(-2, 0, 46), LKnee = V(-4), RKnee = V(-4) },
	plead = { RootDrop = V(0.6), Waist = V(-8), Neck = V(22), LArm = V(62, -8, 34), RArm = V(62, 8, -34), LElbow = V(86), RElbow = V(86), LLeg = V(-2, 0, -8), RLeg = V(-2, 0, 8), LKnee = V(-92), RKnee = V(-92) },
	lookAway = { RootDrop = V(0.05), Waist = V(4, -28), Neck = V(-8, -52), LArm = V(82, 0, -10), RArm = V(92, 4, -40), LElbow = V(6), RElbow = V(70), LLeg = V(22, 0, -8), RLeg = V(-14, 0, 8), LKnee = V(-18), RKnee = V(-18) },
	fingers = { Waist = V(-6), Neck = V(-20), LArm = V(48, -4, 18), RArm = V(40, 6, -30), LElbow = V(80), RElbow = V(86), LLeg = V(6, 0, -7), RLeg = V(-4, 0, 7), LKnee = V(-10), RKnee = V(-6) },
	scratch = { Waist = V(-4, 0, 6), Neck = V(4, 10, 14), LArm = V(91, -53, -59), RArm = V(-22, 0, 34), LElbow = V(108), RElbow = V(78), LLeg = V(4, 0, -8), RLeg = V(10, 0, 9), LKnee = V(-6), RKnee = V(-22) },
	shrugged = { Waist = V(6), Neck = V(4, 0, 14), LArm = V(18, 58, -18), RArm = V(18, -58, 18), LElbow = V(86), RElbow = V(86), LLeg = V(4, 0, -9), RLeg = V(4, 0, 9), LKnee = V(-8), RKnee = V(-8) },
	windL = { Root = V(-26), RootDrop = V(0.16), Waist = V(-8, 6), Neck = V(14), LArm = V(92, 0, 30), RArm = V(-34, 0, 20), LElbow = V(66), RElbow = V(24), LLeg = V(74, 0, -5), RLeg = V(-14, 0, 5), LKnee = V(-66), RKnee = V(-10) },
	windR = { Root = V(-26), RootDrop = V(0.16), Waist = V(-8, -6), Neck = V(14), LArm = V(92, 0, 30), RArm = V(-10, 0, 20), LElbow = V(66), RElbow = V(40), LLeg = V(-14, 0, -5), RLeg = V(74, 0, 5), LKnee = V(-10), RKnee = V(-66) },
	slapUp = { RootDrop = V(0.08), Waist = V(-14), Neck = V(20), LArm = V(26, -4, 46), RArm = V(84, 0, 30), LElbow = V(66), RElbow = V(40), LLeg = V(24, 0, -12), RLeg = V(40, 0, 10), LKnee = V(-36), RKnee = V(-52) },
	slapDown = { RootDrop = V(0.14), Waist = V(-40), Neck = V(4), LArm = V(26, -4, 46), RArm = V(56, 0, 0), LElbow = V(66), RElbow = V(20), LLeg = V(32, 0, -12), RLeg = V(48, 0, 10), LKnee = V(-48), RKnee = V(-60) },
	cheekOn = { Waist = V(-6), Neck = V(0, -48, -10), LArm = V(88, 0, -54), RArm = V(88, 0, 54), LElbow = V(6), RElbow = V(6), LLeg = V(-6, 0, -8), RLeg = V(8, 0, 8), LKnee = V(-4), RKnee = V(-14) },
	crouchSmall = { RootDrop = V(0.66), Waist = V(-44), Neck = V(-16), LArm = V(118, -30, 6), RArm = V(118, 30, -6), LElbow = V(112), RElbow = V(112), LLeg = V(112, 0, -8), RLeg = V(112, 0, 8), LKnee = V(-142), RKnee = V(-142) },
	grabUp = { Waist = V(10, 0, -4), Neck = V(36), LArm = V(178, 0, -6), RArm = V(166, 0, 10), LElbow = V(2), RElbow = V(16), LLeg = V(-6, 0, -4), RLeg = V(-10, 0, 5), LKnee = V(-2), RKnee = V(-14) },
	comeOut = { RootDrop = V(0.05), Waist = V(-14, 10), Neck = V(12, -6), LArm = V(-16, 0, -20), RArm = V(84, 0, 10), LElbow = V(26), RElbow = V(6), LLeg = V(-14, 0, -7), RLeg = V(28, 0, 7), LKnee = V(-10), RKnee = V(-30) },
	comeIn = { RootDrop = V(0.03), Waist = V(4, 2), Neck = V(12, -2), LArm = V(-16, 0, -20), RArm = V(72, 0, 2), LElbow = V(26), RElbow = V(128), LLeg = V(-10, 0, -7), RLeg = V(22, 0, 7), LKnee = V(-8), RKnee = V(-24) },
	heart = { Waist = V(2), Neck = V(10), LArm = V(20, -34, 34), RArm = V(0, 0, 14), LElbow = V(112), RElbow = V(14), LLeg = V(6, 0, -7), RLeg = V(-6, 0, 7), LKnee = V(-12), RKnee = V(-8) },
	kneesIn = { RootDrop = V(0.1), Waist = V(-10), Neck = V(4), LArm = V(66, -10, 36), RArm = V(66, 10, -36), LElbow = V(104), RElbow = V(104), LLeg = V(26, 0, 10), RLeg = V(26, 0, -10), LKnee = V(-46), RKnee = V(-46) },
} :: { [string]: Pose } do
	for k, v in p do
		if k ~= "RootDrop" then
			p[k] = v * math.rad(1)
		end
	end
	POSES[name] = p
end
BodyPose.POSES = POSES

-- the reactions: { pose, seconds, how it gets there: nil soft, "out" a blow that dies away, "in" a fall, "over" past it and back;
-- Hold = seconds it stays, Hop = studs it leaves the ground on the way, Move = where the hips stand at its end (studs, +Z is
-- back), Add = degrees on top of the pose, Turn = degrees he goes round on the way (a whole one: he ends as he began) }. After the last one it goes round from number Loop, or stays.
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y, z) * math.rad(1)
end
local REACTIONS: { [string]: any } = {
	handsToCheeks = { Loop = 3, { "recoil", 0.13, "out" }, { "cheeks", 0.22, "over", Hold = 0.4 },
		{ "cheeks", 0.42, Add = { Waist = K(5, 0, 10), Neck = K(5, 0, 9), LKnee = K(-16), LLeg = K(9) } }, { "cheeks", 0.42, Add = { Waist = K(-4, 0, -10), Neck = K(0, 0, -9), RKnee = K(-16), RLeg = K(9) } } },
	handsOnHead = { Loop = 4, { "startled", 0.12, "out", Hop = 0.3 }, { "headHold", 0.24, "over", Move = V(0, 0, 0.7), Hold = 0.25 }, { "headHold", 0.35, Move = V(0, 0, 0.9) },
		{ "headHold", 0.3, Move = V(0, 0, 0.9), Add = { Neck = K(-6, 22), Waist = K(-6, 10) } }, { "headHold", 0.3, Move = V(0, 0, 0.9), Add = { Neck = K(-6, -22), Waist = K(2, -10) } } },
	mouthCovered = { Loop = 3, { "startled", 0.1, "out", Hop = 0.2 }, { "gasp", 0.18, "over", Hold = 0.5, Move = V(0, 0, 0.3), Add = { LArm = K(-12), RArm = K(-12), LElbow = K(-14), RElbow = K(-14) } }, -- (low enough that a wide sleeve leaves the eyes free)
		{ "gasp", 0.42, Move = V(0, 0, 0.1), Add = { LArm = K(-12), RArm = K(-12), LElbow = K(-14), RElbow = K(-14), Waist = K(-16), Neck = K(15, 0, 8), LKnee = K(-20), RKnee = K(-20), LLeg = K(12), RLeg = K(12) } }, { "gasp", 0.42, Move = V(0, 0, 0.3), Add = { LArm = K(-12), RArm = K(-12), LElbow = K(-14), RElbow = K(-14), Neck = K(0, 0, -6) } } },
	jumpForJoy = { Loop = 9, { "spring", 0.2, "out", Hold = 0.05 }, { "leap", 0.44, "out", Hop = 1.1 }, { "spring", 0.18, "out" }, { "joy", 0.24, "over", Hold = 0.08 },
		{ "spring", 0.16 }, { "leap", 0.36, "out", Hop = 0.75 }, { "spring", 0.17, "out" }, { "joy", 0.26, "over" },
		{ "joy", 0.42, Add = { Waist = K(0, 0, 8), LArm = K(-12), RArm = K(6) } }, { "joy", 0.42, Add = { Waist = K(0, 0, -8), LArm = K(6), RArm = K(-12) } } },
	fistPull = { Loop = 5, { "fistsUp", 0.24, "out", Hold = 0.06 }, { "yes", 0.17, "over", Hold = 0.28 }, { "fistsUp", 0.22, "out" }, { "yes", 0.17, "over", Hold = 0.2 },
		{ "yes", 0.3, Add = { Waist = K(9), Neck = K(5) } }, { "yes", 0.26, "in", Add = { Waist = K(-8), LKnee = K(-12), RKnee = K(-12), LLeg = K(7), RLeg = K(7) } } },
	kneesGiveWay = { { "stand", 0.28, Add = { Waist = K(9), Neck = K(14) } }, { "buckle", 0.3, "in" }, { "kneesDown", 0.24, "out", Hold = 0.2 },
		{ "kneesDown", 0.55, Add = { Waist = K(-24), Neck = K(-22), LArm = K(12), RArm = K(12) } }, { "kneesDown", 0.6 } },
	leanCurious = { Loop = 3, { "recoil", 0.2, Add = { Waist = K(-6) } }, { "leanOver", 0.55, Hold = 0.15 },
		{ "leanOver", 0.55, Add = { Neck = K(0, 0, 10), Waist = K(-4) } }, { "leanOver", 0.55, Add = { Neck = K(0, 0, -10) } } },
	peekFingers = { Loop = 5, { "hideEyes", 0.2, "out", Hold = 0.45 }, { "peekOut", 0.28, Hold = 0.4 }, { "hideEyes", 0.16, "out", Hold = 0.2 }, { "peekOut", 0.3, "over" },
		{ "peekOut", 0.4, Add = { LArm = K(-9), RArm = K(-9), Neck = K(5, 0, -14) } }, { "peekOut", 0.4 } },
	shieldFace = { Loop = 3, { "startled", 0.09, "out" }, { "crossArms", 0.16, "out", Move = V(0, 0, 0.35) },
		{ "crossArms", 0.3, Move = V(0, 0, 0.5), Add = { Waist = K(5), LElbow = K(8), RElbow = K(8) } }, { "crossArms", 0.3, Move = V(0, 0, 0.6), Add = { Waist = K(-4) } } },
	bellyLaugh = { Loop = 2, { "bellyHold", 0.24, "over" }, { "bellyHold", 0.13, Add = { Waist = K(-9), Neck = K(-6) } }, { "bellyHold", 0.13 }, { "bellyHold", 0.13, Add = { Waist = K(-9), Neck = K(-6) } },
		{ "bellyHold", 0.13 }, { "bellyFold", 0.28 }, { "bellyFold", 0.13, Add = { Waist = K(8), Neck = K(8) } }, { "bellyFold", 0.13 }, { "bellyFold", 0.13, Add = { Waist = K(8), Neck = K(8) } }, { "bellyHold", 0.3 } },
	reachToPet = { Loop = 3, { "buckle", 0.26, "in" }, { "handOut", 0.3, "over", Hold = 0.4 }, { "handOut", 0.28, Add = { LElbow = K(30), Waist = K(-4) } }, { "handOut", 0.28, Hold = 0.25 } },
	hugPet = { Loop = 3, { "openArms", 0.3, "out", Hold = 0.12 }, { "hugAir", 0.22, "over" }, { "hugAir", 0.45, Add = { Waist = K(-3, 0, 7), Neck = K(0, 0, 5) } }, { "hugAir", 0.45, Add = { Waist = K(0, 0, -7) } } },
	hugSmall = { Loop = 3, { "openArms", 0.28, "out", Hold = 0.05 }, { "hugKneel", 0.3, "over" }, { "hugKneel", 0.45, Add = { Waist = K(-3, 0, 7), Neck = K(0, 0, 5) } }, { "hugKneel", 0.45, Add = { Waist = K(0, 0, -7) } } }, -- on his knees, for a small pet
	bowledOver = { Loop = 6, { "startled", 0.09, "out" }, { "fallBack", 0.3, "out", Hop = 0.7, Move = V(0, 0, 1.7) }, { "lie", 0.15, "in", Move = V(0, 0, 2.2) }, { "lie", 0.14, Hop = 0.25, Move = V(0, 0, 2.3), Hold = 0.1 },
		{ "sitUp", 0.3, "over", Move = V(0, 0, 2.3), Add = { Neck = K(12) } }, { "sitUp", 0.2, Move = V(0, 0, 2.3), Add = { Neck = K(-4, 0, 16), Waist = K(-7), RLeg = K(12) } }, -- sits up at once: lying down, grass hides him
		{ "sitUp", 0.2, Move = V(0, 0, 2.3), Add = { Neck = K(-4, 0, -16), Waist = K(4), LLeg = K(12) } } },
	wipeEyes = { { "stand", 0.24, Add = { Waist = K(-8), Neck = K(-14) } }, { "eyesWipe", 0.28 }, { "eyesWipe", 0.2, Add = { LArm = K(-6, 0, -14), RArm = K(6, 0, -8), Neck = K(0, 0, 6) } }, { "eyesWipe", 0.2, Add = { LArm = K(6, 0, 8), RArm = K(-6, 0, 14), Neck = K(0, 0, -6) } },
		{ "eyesWipe", 0.2, Add = { LArm = K(-6, 0, -14), RArm = K(6, 0, -8), Neck = K(0, 0, 6) } }, { "rest", 0.36, Add = { Waist = K(8), Neck = K(14) } } },
	startleJump = { Loop = 4, { "spring", 0.07, "out" }, { "startled", 0.32, "out", Hop = 1.1, Move = V(0, 0, 0.5) }, { "recoil", 0.15, "out", Move = V(0, 0, 0.6), Hold = 0.25 }, { "recoil", 0.4, Move = V(0, 0, 0.6), Add = { Waist = K(-14), Neck = K(8) } },
		{ "recoil", 0.4, Move = V(0, 0, 0.6), Add = { Waist = K(-4), Neck = K(0, 0, 6) } } },
	clapping = { Loop = 1, { "clapOpen", 0.12 }, { "clapShut", 0.09, "in" } },
	adoreIt = { Loop = 3, { "clapOpen", 0.16, "out" }, { "adore", 0.24, "over", Hold = 0.15 }, { "adore", 0.5, Add = { Waist = K(0, 0, -12), Neck = K(0, 0, -8) } }, { "adore", 0.5 } },
	pointAtIt = { Loop = 3, { "recoil", 0.12, "out" }, { "pointFar", 0.18, "over", Hold = 0.2 }, { "pointFar", 0.15, Add = { LArm = K(9), Waist = K(3) } }, { "pointFar", 0.15, Add = { LArm = K(-5) } } },
	backAway = { Loop = 4, { "recoil", 0.22, "over", Move = V(0, 0, 0.45) }, { "recoil", 0.26, Move = V(0, 0, 0.75), Add = { LLeg = K(-46), RLeg = K(50), LKnee = K(-16), Waist = K(-6) } }, { "recoil", 0.3, Move = V(0, 0, 1) },
		{ "recoil", 0.4, Move = V(0, 0, 1), Add = { Waist = K(-12), Neck = K(8, 0, 6) } }, { "recoil", 0.4, Move = V(0, 0, 1) } },
	sitDown = { Loop = 4, { "startled", 0.12, "out" }, { "seated", 0.3, "in", Move = V(0, 0, 1) }, { "seated", 0.2, Hop = 0.28, Move = V(0, 0, 1.1), Hold = 0.35, Add = { Neck = K(-10) } },
		{ "seated", 0.5, Move = V(0, 0, 1.1), Add = { Neck = K(6, 24), Waist = K(0, 8) } }, { "seated", 0.7, Move = V(0, 0, 1.1), Add = { Neck = K(6, -24), Waist = K(0, -8) } } },
	doubleTake = { Loop = 6, { "stand", 0.25, Hold = 0.12 }, { "stand", 0.3, Hold = 0.28, Add = { Neck = K(4, -52), Waist = K(0, -12) } }, { "stand", 0.1, "out", Hold = 0.1 },
		{ "recoil", 0.12, "over", Hop = 0.15, Move = V(0, 0, 0.3), Hold = 0.2 }, { "leanOver", 0.34, "over", Hold = 0.3 },
		{ "leanOver", 0.4, Add = { Neck = K(0, 0, 9) } }, { "leanOver", 0.4, Add = { Neck = K(0, 0, -9) } } },
	spinRound = { { "spring", 0.16, "out" }, { "star", 0.62, "out", Hop = 0.5, Turn = 360 }, { "spring", 0.16, "out" }, { "joy", 0.26, "over" } },
	breatheOut = { Loop = 3, { "chestOut", 0.6, Hold = 0.15 }, { "sagged", 0.7, "out", Hold = 0.35 }, { "rest", 0.8, Add = { Waist = K(4), Neck = K(8) } }, { "rest", 0.9 } },
	shiver = { Loop = 2, { "wrapped", 0.24, "out" }, { "wrapped", 0.05, Add = { Waist = K(0, 4, 2), Neck = K(0, 5), LKnee = K(-6) } }, { "wrapped", 0.05, Add = { Waist = K(0, -4, -2), Neck = K(0, -5), RKnee = K(-6) } } },
	tiptoe = { Loop = 1, { "sneakL", 0.36, Hop = 0.06, Hold = 0.08 }, { "sneakR", 0.36, Hop = 0.06, Hold = 0.08 } },
	dizzy = { Loop = 2, { "sagged", 0.3 }, { "rest", 0.32, Add = { Waist = K(10, 0, 0), Neck = K(16, 0, 8), LArm = K(10, 0, -30), RArm = K(10, 0, 30) } }, { "rest", 0.32, Add = { Waist = K(0, 0, 16), Neck = K(0, 0, 18), LArm = K(20, 0, -20), RArm = K(0, 0, 44) } },
		{ "rest", 0.32, Add = { Waist = K(-14, 0, 0), Neck = K(-16, 0, -8), LArm = K(26, 0, -20), RArm = K(26, 0, 20), LKnee = K(-20), RKnee = K(-20), LLeg = K(12), RLeg = K(12) } }, { "rest", 0.32, Add = { Waist = K(0, 0, -16), Neck = K(0, 0, -18), LArm = K(0, 0, -44), RArm = K(20, 0, 20) } } },
	bow = { { "chestOut", 0.3, "out", Add = { RArm = K(20, 0, 60) } }, { "bowed", 0.5, Hold = 0.55 }, { "chestOut", 0.5, "over" } },
	yawnStretch = { { "sagged", 0.3 }, { "stretched", 0.7, Hold = 0.2 }, { "stretched", 0.45, Hold = 0.2, Add = { Waist = K(6, 0, -14), Neck = K(4, 0, -14), LArm = K(-10), RElbow = K(-30), RArm = K(16) } }, { "sagged", 0.35, "in" }, { "rest", 0.4 } },
	dustOff = { Loop = 5, { "brushL", 0.18 }, { "brushL", 0.12, Add = { LElbow = K(-34), LArm = K(-10) } }, { "brushR", 0.16 }, { "brushR", 0.12, Add = { RElbow = K(-34), RArm = K(-10) } },
		{ "chestOut", 0.3, "over", Hold = 0.6 }, { "chestOut", 0.6, Add = { Neck = K(-4) } } },
	victoryDance = { Loop = 2, { "spring", 0.14, "out" }, { "grooveL", 0.24, "over", Hop = 0.2 }, { "grooveR", 0.24, "over", Hop = 0.2 } },
	airPunch = { { "spring", 0.18, "out" }, { "punchUp", 0.5, "out", Hop = 1.2 }, { "spring", 0.16, "out" }, { "chestOut", 0.24, "over", Hold = 0.4 }, { "chestOut", 0.6, Add = { Neck = K(6) } } },
	heelClick = { { "spring", 0.16, "out" }, { "heelsUp", 0.24, "out", Hop = 0.4 }, { "heelsUp", 0.24, Hop = 0.35, Add = { LLeg = K(0, 0, -10) } }, { "spring", 0.14, "out" }, { "chestOut", 0.24, "over" } },
	starfish = { { "spring", 0.18, "out" }, { "star", 0.56, "out", Hop = 1.2 }, { "spring", 0.18, "out" }, { "star", 0.24, "over", Add = { LLeg = K(0, 0, 26), RLeg = K(0, 0, -26) } } },
	pleading = { Loop = 3, { "buckle", 0.24, "in" }, { "plead", 0.24, "out", Hold = 0.2 }, { "plead", 0.2, Add = { LArm = K(-10), RArm = K(-10), Neck = K(0, 0, 8) } }, { "plead", 0.2, Add = { Neck = K(4, 0, -4) } } },
	cantLook = { Loop = 2, { "lookAway", 0.24, "out", Hold = 0.6 }, { "lookAway", 0.3, Hold = 0.25, Add = { Neck = K(4, 40), Waist = K(0, 12), RArm = K(-22), RElbow = K(16) } }, { "lookAway", 0.14, "out", Hold = 0.7 } },
	countFingers = { Loop = 2, { "fingers", 0.3 }, { "fingers", 0.14, Add = { RElbow = K(-16) } }, { "fingers", 0.14 }, { "fingers", 0.14, Add = { RElbow = K(-16), RArm = K(0, 0, 6) } }, { "fingers", 0.14 },
		{ "fingers", 0.26, Hold = 0.45, Add = { Neck = K(34, 0, 12), Waist = K(6) } }, { "fingers", 0.24 } },
	scratchHead = { Loop = 2, { "scratch", 0.3, "over" }, { "scratch", 0.1, Add = { LElbow = K(-14), LArm = K(4) } }, { "scratch", 0.1 }, { "scratch", 0.1, Add = { LElbow = K(-14), LArm = K(4) } }, { "scratch", 0.1, Hold = 0.4 } },
	shrug = { Loop = 2, { "shrugged", 0.22, "over", Hold = 0.4 }, { "shrugged", 0.3, Add = { LArm = K(-6), RArm = K(-6), Neck = K(0, 0, -20) } }, { "shrugged", 0.3, "over", Hold = 0.4 } },
	leanIntoWind = { Loop = 1, { "windL", 0.5, Hold = 0.1 }, { "windR", 0.5, Hold = 0.1 } },
	slapKnee = { Loop = 2, { "bellyHold", 0.2, "over" }, { "slapUp", 0.16 }, { "slapDown", 0.09, "in", Hold = 0.05 }, { "slapUp", 0.16 }, { "slapDown", 0.09, "in", Hold = 0.12 }, { "bellyHold", 0.26 }, { "bellyHold", 0.12, Add = { Waist = K(-9), Neck = K(-6) } }, { "bellyHold", 0.12 } },
	wideHug = { Loop = 3, { "chestOut", 0.2, "out", Add = { LArm = K(40, 0, -60), RArm = K(40, 0, 60) } }, { "cheekOn", 0.3, "over", Hold = 0.4 }, { "cheekOn", 0.6, Add = { Waist = K(0, 0, 5), LLeg = K(-10) } }, { "cheekOn", 0.6, Add = { Waist = K(0, 0, -5), RLeg = K(-10) } } },
	crouchHide = { Loop = 3, { "startled", 0.08, "out" }, { "crouchSmall", 0.2, "out", Hold = 0.2 }, { "crouchSmall", 0.06, Add = { Waist = K(2, 0, 1) } }, { "crouchSmall", 0.06, Add = { Waist = K(-2, 0, -1) } } },
	reachUpTiptoe = { Loop = 2, { "spring", 0.14, "out" }, { "grabUp", 0.26, "over", Hop = 0.35 }, { "grabUp", 0.16, Add = { LArm = K(-24), RArm = K(8), RElbow = K(-12), LElbow = K(26), LKnee = K(-14), LLeg = K(8) } } },
	beckon = { Loop = 1, { "comeOut", 0.24 }, { "comeIn", 0.18, "out", Hold = 0.05 } },
	chestPat = { Loop = 3, { "startled", 0.1, "out" }, { "heart", 0.24, "over", Hold = 0.2 }, { "heart", 0.16, Add = { LElbow = K(-12), Waist = K(4) } }, { "heart", 0.14 }, { "heart", 0.16, Add = { LElbow = K(-12), Waist = K(4) } }, { "heart", 0.6, Hold = 0.2, Add = { Waist = K(-10), Neck = K(-16) } } },
	kneesKnock = { Loop = 2, { "kneesIn", 0.22, "out" }, { "kneesIn", 0.06, Add = { LLeg = K(0, 0, -12), RLeg = K(0, 0, 12) } }, { "kneesIn", 0.06, Add = { Neck = K(0, 3) } } },
}
BodyPose.REACTIONS = REACTIONS

-- R6 has no knees, elbows or waist: straight legs need their own angles
local NO_KNEES: { [string]: Pose } = {
	sit = { LLeg = V(0.35, 0, -0.5), RLeg = V(0.35, 0, 0.5) },
	sitUp = { LLeg = V(math.rad(68), 0, math.rad(-8)), RLeg = V(math.rad(68), 0, math.rad(8)) },
	lookBack = { LLeg = V(math.rad(68), 0, math.rad(-8)), RLeg = V(math.rad(68), 0, math.rad(8)) },
	kneel = { Root = V(math.rad(-8)), RootDrop = V(0.25), LLeg = V(math.rad(-30), 0, math.rad(-6)), RLeg = V(math.rad(55), 0, math.rad(6)) },
	lie = { RLeg = V(math.rad(4), 0, math.rad(12)) },
	headUp = { RLeg = V(math.rad(4), 0, math.rad(12)) },
	dazedShake = { LLeg = V(math.rad(68), 0, math.rad(-8)), RLeg = V(math.rad(68), 0, math.rad(8)) },
	leanListen = { LLeg = V(math.rad(68), 0, math.rad(-8)), RLeg = V(math.rad(68), 0, math.rad(8)) },
}
local r6Poses: { [string]: Pose } = {}

-- the named pose for this rig (R6 gets its straight-legged version)
function BodyPose.Get(name: string, rig: Rig?): Pose
	local over = if rig and not rig.knees then NO_KNEES[name] else nil
	if not over then
		return POSES[name] or POSES.rest
	end
	local p = r6Poses[name]
	if not p then
		p = table.clone(POSES[name])
		for k, v in over do
			p[k] = v
		end
		r6Poses[name] = p
	end
	return p
end

-- the two parts a joint holds and its place on the first one
local function ends(d: Instance): (Instance?, BasePart?, CFrame, CFrame)
	if d:IsA("Motor6D") then
		return d.Part0, d.Part1, d.C0, d.C1
	elseif d:IsA("AnimationConstraint") then
		local a, b = d.Attachment0, d.Attachment1
		if a and b then
			return a.Parent, b.Parent :: BasePart, a.CFrame, b.CFrame
		end
	end
	return nil, nil, CFrame.identity, CFrame.identity
end

-- how low the knees and feet come, in HumanoidRootPart space, in the pose the joints hold (rest = standing straight).
-- The ankle is left out (the poses never turn it), so the foot counts as straight under the shin.
local function lowest(rig: Rig, rest: boolean?): number
	local low = math.huge
	local function turn(i: number): CFrame
		return if rest then CFrame.identity else rig.motors[i].Transform
	end
	local hips = rig.c0[rig.root] * turn(rig.root) * rig.c1[rig.root]
	for _, leg in rig.legs do
		local cf, last = hips, rig.parts[leg[1]]
		for n, i in leg do
			local joint = cf * rig.c0[i] * turn(i)
			cf, last = joint * rig.c1[i], rig.parts[i]
			if n > 1 then
				low = math.min(low, joint.Y - last.Size.Z / 2)
			end
		end
		local foot = if #leg > 1 then 0.35 * last.Size.X else 0 -- the foot part's height under the shin
		for _, z in { -0.5, 0.5 } do
			low = math.min(low, (cf * Vector3.new(0, -last.Size.Y / 2 - foot, z * last.Size.Z)).Y)
		end
	end
	return low
end

function BodyPose.Bind(char: Model): Rig?
	local rig: Rig = { char = char, motors = {}, q = {}, qi = {}, kinds = {}, knees = false, drop = 2, rootOn = false, root = 0, legs = {}, c0 = {}, c1 = {}, parts = {}, floor = -3 }
	local hrp = char:FindFirstChild("HumanoidRootPart")
	local hum = char:FindFirstChildOfClass("Humanoid")
	local at: { [string]: number } = {}
	for _, d in char:GetDescendants() do
		local kind = KIND[d.Name]
		local part0, torso, c0, c1 = nil, nil, CFrame.identity, CFrame.identity
		if kind then
			part0, torso, c0, c1 = ends(d)
		end
		if kind and part0 and torso and (kind ~= "Root" or part0 == hrp) then
			local q = c0.Rotation
			table.insert(rig.motors, d)
			table.insert(rig.c0, c0)
			table.insert(rig.c1, c1:Inverse())
			table.insert(rig.parts, torso)
			at[kind] = #rig.motors
			table.insert(rig.q, q)
			table.insert(rig.qi, q:Inverse())
			table.insert(rig.kinds, kind)
			if kind == "LKnee" then
				rig.knees = true
			elseif kind == "Root" and hrp and hrp:IsA("BasePart") then
				-- how far the hips come down until the back lies on the ground
				local standY = (if hum and hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2) + hrp.Size.Y / 2
				rig.drop = standY + c0.Position.Y - torso.Size.Z / 2 - 0.05
			end
		end
	end
	if at.Root then
		rig.root = at.Root
		for _, side in { "L", "R" } do
			if at[side .. "Leg"] then
				table.insert(rig.legs, { at[side .. "Leg"], at[side .. "Knee"] })
			end
		end
		rig.floor = lowest(rig, true)
	end
	return if #rig.motors > 0 then rig else nil
end

-- blends every joint toward the pose by w over whatever it holds this frame; add = extra angles on top of the pose
-- (and RootMove: studs, in HumanoidRootPart space)
function BodyPose.Apply(rig: Rig, pose: Pose, w: number, add: Pose?)
	local hasRoot = pose.Root ~= nil or pose.RootDrop ~= nil or (add ~= nil and (add.Root ~= nil or add.RootMove ~= nil))
	for i, m in rig.motors do
		if m.Parent then
			local kind = rig.kinds[i]
			local a = pose[kind] or pose[BOTH[kind] or ""] or ZERO
			if add and add[kind] then
				a += add[kind]
			end
			if kind ~= "Root" then
				m.Transform = m.Transform:Lerp(rig.qi[i] * CFrame.Angles(a.X, a.Y, a.Z) * rig.q[i], w)
			elseif hasRoot then
				local move = Vector3.new(0, -(pose.RootDrop or ZERO).X * rig.drop, 0) + (if add then add.RootMove or ZERO else ZERO)
				m.Transform = m.Transform:Lerp(rig.qi[i] * (CFrame.new(move) * CFrame.Angles(a.X, a.Y, a.Z)) * rig.q[i], w)
			elseif rig.rootOn then
				m.Transform = CFrame.identity
			end
		end
	end
	rig.rootOn = hasRoot
end

-- keeps a posed body out of the ground: lifts the hips until no knee or foot is lower than the feet stand
function BodyPose.Ground(rig: Rig)
	if rig.root == 0 then
		return
	end
	local root = rig.motors[rig.root]
	local lift = rig.floor - lowest(rig)
	if lift > 0.02 and lift < 3 then
		root.Transform = rig.qi[rig.root] * CFrame.new(0, lift, 0) * rig.q[rig.root] * root.Transform
	end
end

-- out = a blended to b by t (an angle a pose leaves out counts as 0)
function BodyPose.Mix(a: Pose, b: Pose, t: number, out: Pose): Pose
	for _, k in KINDS do
		local both = BOTH[k] or ""
		local va, vb = a[k] or a[both], b[k] or b[both]
		out[k] = (if va or vb then (va or ZERO):Lerp(vb or ZERO, t) else nil) :: any
	end
	return out
end

-- a reaction's key: its pose with what lies on top, made once
local function keyPose(key: any): Pose
	if not key.Pose then
		local p = table.clone(POSES[key[1]] or POSES.rest)
		for k, v in key.Add or {} do
			p[k] = (p[k] or p[BOTH[k] or ""] or ZERO) + v
		end
		key.Pose = p
	end
	return key.Pose
end

local function ease(how: string?, u: number): number
	if how == "out" or how == "over" then
		u = u ^ 1.35 -- an arm gets going over a few frames: at full speed from the first one it snapped
	end
	if how == "out" then
		return 1 - (1 - u) ^ 3
	elseif how == "in" then
		return u * u
	elseif how == "over" then
		local v = u - 1
		return 1 + 2.7 * v * v * v + 1.7 * v * v
	end
	return u * u * (3 - 2 * u)
end

-- seconds from the start of a reaction to its last key, or to where it begins to go round
function BodyPose.ReactSeconds(name: string): number
	local act, s = REACTIONS[name], 0
	for i, key in act do
		if type(i) == "number" and i < (act.Loop or #act) then
			s += key[2] + (key.Hold or 0)
		end
	end
	return s
end

-- see REACTIONS at the top. calm (Reduced Motion): no hops, no going round
function BodyPose.React(name: string, t: number, from: Pose, out: Pose, calm: boolean?): Vector3
	local act = REACTIONS[name]
	local i, was, stood = 1, from, ZERO
	while true do
		local key = act[i]
		local pose, move = keyPose(key), key.Move or ZERO
		local len = key[2] + (key.Hold or 0)
		local last = i == #act and (calm or not act.Loop)
		if t < len or last then
			local u = math.clamp(t / key[2], 0, 1)
			BodyPose.Mix(was, pose, ease(key[3], u), out)
			if key.Turn and not calm then
				out.Root = (out.Root or ZERO) + V(0, math.rad(key.Turn) * u * u * (3 - 2 * u))
			end
			return stood:Lerp(move, u * (2 - u)) + V(0, if calm then 0 else 4 * (key.Hop or 0) * u * (1 - u), 0)
		end
		t -= len
		was, stood = pose, move
		i = if i == #act then act.Loop else i + 1
	end
end

function BodyPose.Release(rig: Rig)
	for _, m in rig.motors do
		if m.Parent then
			m.Transform = CFrame.identity -- the Animator takes the joints back next frame
		end
	end
	rig.rootOn = false
end

-- the moving layer over "flight": the body rides the wing beat and leans into the turn and the climb.
-- roll, pitch, yaw = the body's tilt in radians (FlightClient State.Tilt); f, w, amp = the wing beat (+1 wings up .. -1
-- wings down, its weight, body travel in studs); upLocal = the world's up in HumanoidRootPart space; calm = ReducedMotion
function BodyPose.FlightAdd(out: Pose, now: number, roll: number, pitch: number, yaw: number, f: number, w: number, amp: number, upLocal: Vector3, calm: boolean): Pose
	local D = math.rad(1)
	local b = roll / math.rad(18)
	local p = math.clamp(pitch / math.rad(9), -1, 1)
	local up, down = f * w, -f * w -- wings up, wings down
	local fl = if calm then 0 else math.sin(now * 9) * 0.06 -- the legs flutter in the wind
	local fa = if calm then 0 else math.sin(now * 7 + 1) * 0.03
	local arm = 4 * D * up - 6 * D * math.max(0, p) + 11 * D * math.max(0, -p)
	out.Root = V(1.5 * D * down)
	out.RootMove = upLocal * (-amp * up)
	out.Waist = V(3 * D * down, 0, 7 * D * b)
	out.Neck = V(-1.5 * D * down, math.clamp(1.5 * yaw, -0.35, 0.35))
	out.LArm = V(arm + fa, 0, -3 * D * down)
	out.RArm = V(arm - fa, 0, 3 * D * down)
	out.LLeg = V(3 * D * up + fl, 0, -b * 0.15)
	out.RLeg = V(3 * D * up - fl, 0, -b * 0.15)
	out.LKnee = V(-14 * D * math.max(0, p))
	out.RKnee = out.LKnee
	return out
end

return BodyPose
