--!strict
-- FallPoses (2026-12-22, owner: "Use the salute animation less, have more human expression / visuals"): the hero's own poses in the fall
-- film, for Flight/BodyPose's rig. His face is painted on, so shoulders, hands, knees and the bend of his back say what he feels.
-- Degrees: arms + x forward and up, LArm z below 0 and RArm z above 0 = out to the side; elbows + bend; knees - bend; Waist - folds him
-- forward; Neck + looks up, + y looks to his left. In the air his whole body is turned by the film, so an arm at 170 reaches ahead.
local function V(x: number, y: number?, z: number?): Vector3
	return Vector3.new(x, y or 0, z or 0)
end

local POSES: { [string]: { [string]: Vector3 } } = {
	-- falling, seen from the front: arms and legs left above and behind, his face open to us
	fall = { Waist = V(-8), Neck = V(12), LArm = V(128, 0, -62), RArm = V(140, 0, 58), LElbow = V(28), RElbow = V(22), LLeg = V(46, 0, -20), RLeg = V(6, 0, 18), LKnee = V(-62), RKnee = V(-34) },
	-- burning: forearms before his face, then one look past them
	brace = { Waist = V(-6), Neck = V(18), LArm = V(138, 0, 26), RArm = V(130, 0, -28), LElbow = V(66), RElbow = V(70), LLeg = V(4, 0, -12), RLeg = V(-16, 0, 12), LKnee = V(-30), RKnee = V(-52) },
	-- after: down on one knee, a fist in the ground, head hanging
	fistDown = { Root = V(-10), RootDrop = V(0.58), Waist = V(-34, -10), Neck = V(-22), LArm = V(20, 0, -30), RArm = V(46, 0, 4), LElbow = V(66), RElbow = V(6), LLeg = V(92, 0, -10), RLeg = V(8, 0, 10), LKnee = V(-98), RKnee = V(-104) },
	resolve = { Waist = V(4), Neck = V(4), LArm = V(8, 0, -18), RArm = V(8, 0, 18), LElbow = V(48), RElbow = V(48), LLeg = V(4, 0, -8), RLeg = V(-4, 0, 8), LKnee = V(-6), RKnee = V(-6) },
}
for _, p in POSES do
	for k, v in p do
		if k ~= "RootDrop" then
			p[k] = v * math.rad(1)
		end
	end
end

return POSES
