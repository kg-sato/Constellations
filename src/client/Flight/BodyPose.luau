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
	shield = { Root = V(10), RootDrop = V(0.25), Waist = V(8), Neck = V(-15, 0, 8), LArm = V(110, 0, -20), RArm = V(110, 0, 20), LElbow = V(120), RElbow = V(120), LLeg = V(-25, 0, -12), LKnee = V(-35), RKnee = V(-20) },
	point = { Waist = V(4, 20), Neck = V(-6, 25), LArm = V(5, 0, -8), RArm = V(80, 0, 35), RElbow = V(0) },
	gasp = { Waist = V(6), Neck = V(10), LArm = V(38, 0, 28), RArm = V(38, 0, -28), LElbow = V(140), RElbow = V(140), LKnee = V(-6), RKnee = V(-6) },
	fistPump = { Waist = V(6, -8), Neck = V(12), LArm = V(15, 0, -10), RArm = V(110, 0, 28), LElbow = V(15), RElbow = V(115), LKnee = V(-8), RKnee = V(-8) },
	-- the whisk-away: one arm high after the clouds the wind takes; the greeting on one knee
	reachUp = { Waist = V(12), Neck = V(38), LArm = V(30, 0, -32), RArm = V(176, 0, 12), LElbow = V(25), RElbow = V(4), LKnee = V(-2), RKnee = V(-2) },
	hugLow = { Root = V(-8), RootDrop = V(0.55), Waist = V(-6), Neck = V(10), LArm = V(55, 0, -72), RArm = V(55, 0, 72), LElbow = V(22), RElbow = V(22), LLeg = V(-5, 0, -6), RLeg = V(75, 0, 6), LKnee = V(-100), RKnee = V(-95) },
	hugClose = { Root = V(-6), RootDrop = V(0.55), Waist = V(-14), Neck = V(-20, 0, 10), LArm = V(70, 0, 28), RArm = V(70, 0, -28), LElbow = V(88), RElbow = V(88), LLeg = V(-5, 0, -6), RLeg = V(75, 0, 6), LKnee = V(-100), RKnee = V(-95) },
} :: { [string]: Pose } do
	for k, v in p do
		if k ~= "RootDrop" then
			p[k] = v * math.rad(1)
		end
	end
	POSES[name] = p
end
BodyPose.POSES = POSES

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
