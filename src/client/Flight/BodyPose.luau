--!strict
-- BodyPose (client, Day 10): the one place that poses a character's body by hand. FlightClient (launch crouch, flight,
-- stall), CutsceneClient (the fall, the wake-up, riding) and BodyMotion (other players in the air) all call it.
-- A pose maps a limb to a turn (x, y, z) in radians, in the space of the part the limb hangs from: X right, Y up, Z
-- back. +x swings a hanging limb forward and tips a standing part backward. R15 and R6 names are both covered; a pose may
-- give "Elbow" / "Knee" for both sides. "Root" turns the whole body about the hips and RootDrop.X (0..1) lowers the hips
-- toward the ground (1 = lying), without moving the HumanoidRootPart.
-- The write is Motor6D.Transform = C0rot^-1 * R * C0rot, after the Animator (PreSimulation or the render step).
local BodyPose = {}

export type Pose = { [string]: Vector3 }
export type Rig = { char: Model, motors: { Motor6D }, q: { CFrame }, qi: { CFrame }, kinds: { string }, knees: boolean, drop: number, rootOn: boolean }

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

function BodyPose.Bind(char: Model): Rig?
	local rig: Rig = { char = char, motors = {}, q = {}, qi = {}, kinds = {}, knees = false, drop = 2, rootOn = false }
	local hrp = char:FindFirstChild("HumanoidRootPart")
	local hum = char:FindFirstChildOfClass("Humanoid")
	for _, d in char:GetDescendants() do
		local kind = if d:IsA("Motor6D") then KIND[d.Name] else nil
		if kind and (d :: Motor6D).Part0 and (kind ~= "Root" or (d :: Motor6D).Part0 == hrp) then
			local m = d :: Motor6D
			local q = m.C0.Rotation
			table.insert(rig.motors, m)
			table.insert(rig.q, q)
			table.insert(rig.qi, q:Inverse())
			table.insert(rig.kinds, kind)
			if kind == "LKnee" then
				rig.knees = true
			elseif kind == "Root" and hrp and hrp:IsA("BasePart") then
				-- how far the hips come down until the back lies on the ground
				local standY = (if hum and hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2) + hrp.Size.Y / 2
				local torso = m.Part1
				rig.drop = standY + m.C0.Position.Y - (if torso then torso.Size.Z / 2 else 0.5) - 0.05
			end
		end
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
