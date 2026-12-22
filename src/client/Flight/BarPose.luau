--!nonstrict
-- BarPose (2026-12-21): a body on the Workshop's bar. The body holds any BodyPose; the arms are worked out so that both
-- hands stay on the bar, the elbows folding as the body comes nearer. TrainingClient hangs every trainee with it and
-- Cine/WorkshopFilm pulls, floats and lifts the player with it. Angles in radians, as BodyPose has them.

local BarPose = {}

-- a dead hang: the whole body leans a little toward the bar (wings and all: the lower feathers go back from the posts),
-- the legs trail
local LEAN = math.rad(-10)
BarPose.HANG = { Root = Vector3.new(LEAN, 0, 0), Neck = Vector3.new(-LEAN, 0, 0), LLeg = Vector3.new(-0.12, 0, -0.05), RLeg = Vector3.new(-0.04, 0, 0.05), LKnee = Vector3.new(-0.3, 0, 0), RKnee = Vector3.new(-0.5, 0, 0) }

local ZERO = Vector3.zero

local function pitch(v: Vector3): number -- which way a limb points in the body's side plane: 0 = down, + = forward
	return math.atan2(-v.Z, -v.Y)
end
local function length(v: Vector3): number
	return math.sqrt(v.Y * v.Y + v.Z * v.Z)
end

-- the chest in HumanoidRootPart space while the body holds `pose`
local function chestOf(h, pose, move: Vector3?): CFrame
	local b = h.Rig
	local function link(i, turn: CFrame) -- the joint i with its first part held still
		return b.c0[i] * (b.qi[i] * turn * b.q[i]) * b.c1[i]
	end
	local r, w = pose.Root or ZERO, pose.Waist or ZERO
	local drop = Vector3.new(0, -(pose.RootDrop or ZERO).X * b.drop, 0) + (move or ZERO)
	local cf = link(h.Hips, CFrame.new(drop) * CFrame.Angles(r.X, r.Y, r.Z))
	return if h.Waist then cf * link(h.Waist, CFrame.Angles(w.X, w.Y, w.Z)) else cf
end

-- a body for the bar, from BodyPose.Bind: per arm the shoulder on the chest and the two bones to the middle of the hand at
-- rest (R6: one straight arm). Up = from the middle of the HumanoidRootPart to a bar the straight arms hold, `behind` studs
-- in front of it. nil = not a body with arms.
function BarPose.Body(b, behind: number)
	if not b then
		return nil
	end
	local at = {}
	for i, kind in b.kinds do
		at[kind] = i
	end
	if not at.Root then
		return nil
	end
	local h = { Rig = b, Hips = at.Root, Waist = at.Waist, Arms = {}, Up = 0 }
	for _, side in { "L", "R" } do
		local shoulder, elbow = at[side .. "Arm"], at[side .. "Elbow"]
		local hand = b.char:FindFirstChild(if side == "L" then "LeftHand" else "RightHand")
		if not shoulder then
			return nil
		end
		local arm = { S = b.c0[shoulder].Position, A = ZERO, B = ZERO }
		if elbow and hand and hand:IsA("BasePart") then
			arm.A = b.q[shoulder] * (b.c1[shoulder] * b.c0[elbow].Position)
			arm.B = b.q[elbow] * (b.c1[elbow] * b.parts[elbow].CFrame:PointToObjectSpace(hand.Position))
		else
			arm.A = b.q[shoulder] * (b.c1[shoulder] * Vector3.new(0, 0.3 - b.parts[shoulder].Size.Y / 2, 0))
		end
		h.Arms[side] = arm
	end
	local a = h.Arms.L
	local s = chestOf(h, BarPose.HANG) * a.S
	local reach, off = 0.97 * (length(a.A) + length(a.B)), -behind - s.Z
	h.Up = s.Y + math.sqrt(math.max(reach * reach - off * off, 0.04))
	return h
end

-- both hands of body h on the bar while it holds `pose` and its HumanoidRootPart is at `root`: angles to add to the pose
-- (one table, reused). The bar runs along the body's X axis through `bar`.
local out = {}
function BarPose.Reach(h, root: CFrame, bar: Vector3, pose, move: Vector3?)
	local to = chestOf(h, pose, move):PointToObjectSpace(root:PointToObjectSpace(bar))
	for side, arm in h.Arms do
		local v = to - arm.S
		local a, b = length(arm.A), length(arm.B)
		local d = math.clamp(length(v), math.abs(a - b) + 0.05, a + b - 0.01)
		local fold, bend = 0, 0 -- the shoulder's corner of the triangle (bone, bone, shoulder to bar), the elbow's turn
		if b > 0 then
			fold = math.acos(math.clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1))
			bend = math.pi - math.acos(math.clamp((a * a + b * b - d * d) / (2 * a * b), -1, 1))
		end
		out[side .. "Arm"] = Vector3.new(pitch(v) - fold - pitch(arm.A), 0, 0) - (pose[side .. "Arm"] or ZERO)
		out[side .. "Elbow"] = Vector3.new(bend + pitch(arm.A) - pitch(arm.B), 0, 0) - (pose[side .. "Elbow"] or pose.Elbow or ZERO)
	end
	return out
end

return BarPose
