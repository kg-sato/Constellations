--!strict
-- FallPoses (2026-12-22, owner: "Use the salute animation less, have more human expression / visuals"): the hero's own poses in the fall
-- film, for Flight/BodyPose's rig. His face is painted on, so shoulders, hands, knees and the bend of his back say what he feels.
-- Degrees: arms + x forward and up, LArm z below 0 and RArm z above 0 = out to the side; elbows + bend; knees - bend; Waist - folds him
-- forward; Neck + looks up, + y looks to his left. In the air his whole body is turned by the film, so an arm at 170 reaches ahead.
local function V(x: number, y: number?, z: number?): Vector3
	return Vector3.new(x, y or 0, z or 0)
end

local POSES: { [string]: { [string]: Vector3 } } = {
	-- before: arms wide in the wind, one hand on a pet's head
	soar = { Waist = V(12), Neck = V(44), LArm = V(8, 0, -86), RArm = V(8, 0, 86), LElbow = V(12), RElbow = V(12), LLeg = V(-10, 0, -8), RLeg = V(-16, 0, 8), LKnee = V(-18), RKnee = V(-46) },
	petting = { Waist = V(12, -10), Neck = V(54, -14, 8), LArm = V(6, 0, -82), RArm = V(104, 0, 58), LElbow = V(16), RElbow = V(34), LLeg = V(-12, 0, -8), RLeg = V(-16, 0, 8), LKnee = V(-42), RKnee = V(-16) },
	-- the shadow on his back: shoulders up, everything drawn in, then the look over the shoulder
	flinch = { Waist = V(-16), Neck = V(-4), LArm = V(34, 0, -16), RArm = V(34, 0, 16), LElbow = V(118), RElbow = V(118), LLeg = V(42, 0, -6), RLeg = V(30, 0, 6), LKnee = V(-74), RKnee = V(-62) },
	-- before the eye: thrown back, hands up, knees apart
	horror = { Waist = V(16), Neck = V(20), LArm = V(72, 0, -58), RArm = V(72, 0, 58), LElbow = V(72), RElbow = V(72), LLeg = V(38, 0, -18), RLeg = V(-12, 0, 16), LKnee = V(-70), RKnee = V(-34) },
	-- after the pets: one arm, one shoulder and the whole back stretched, the legs kicking
	lunge = { Waist = V(12, 20), Neck = V(34, -14), LArm = V(-34, 0, -34), RArm = V(172, 0, 6), LElbow = V(46), RElbow = V(2), LLeg = V(30, 0, -10), RLeg = V(-26, 0, 8), LKnee = V(-78), RKnee = V(-14) },
	-- both hands round something, feet against it, pulling
	strain = { Waist = V(20), Neck = V(14, 0, 6), LArm = V(94, 0, 14), RArm = V(94, 0, -14), LElbow = V(14), RElbow = V(14), LLeg = V(76, 0, -16), RLeg = V(66, 0, 16), LKnee = V(-62), RKnee = V(-54) },
	-- a pet held tight against his chest
	clutch = { Waist = V(-14), Neck = V(-16, 0, 10), LArm = V(66, 0, 26), RArm = V(66, 0, -26), LElbow = V(84), RElbow = V(84), LLeg = V(58, 0, -8), RLeg = V(34, 0, 8), LKnee = V(-84), RKnee = V(-60) },
	-- a pet under his right arm, the left one out to keep his balance
	carry = { Waist = V(-6, 8), Neck = V(10, -14), LArm = V(34, 0, -66), RArm = V(44, 0, 44), LElbow = V(36), RElbow = V(92), LLeg = V(40, 0, -10), RLeg = V(-14, 0, 10), LKnee = V(-70), RKnee = V(-36) },
	-- a screw through the air: arms and wings in, straight as an arrow
	drill = { Waist = V(4), Neck = V(30), LArm = V(52, 0, 26), RArm = V(52, 0, -26), LElbow = V(112), RElbow = V(112), LLeg = V(-4, 0, 2), RLeg = V(-8, 0, -2), LKnee = V(-6), RKnee = V(-10) },
	-- hit: bent backwards over the blow, all four limbs left behind
	arch = { Waist = V(36), Neck = V(34), LArm = V(-58, 0, -48), RArm = V(-46, 0, 56), LElbow = V(18), RElbow = V(26), LLeg = V(-38, 0, -14), RLeg = V(-18, 0, 16), LKnee = V(-34), RKnee = V(-68) },
	-- swimming against a wind that pulls him in
	swimA = { Waist = V(6, 16), Neck = V(28), LArm = V(150, 0, -20), RArm = V(20, 0, 40), LElbow = V(20), RElbow = V(50), LLeg = V(30, 0, -8), RLeg = V(-24, 0, 8), LKnee = V(-60), RKnee = V(-16) },
	swimB = { Waist = V(6, -16), Neck = V(28), LArm = V(20, 0, -40), RArm = V(150, 0, 20), LElbow = V(50), RElbow = V(20), LLeg = V(-24, 0, -8), RLeg = V(30, 0, 8), LKnee = V(-16), RKnee = V(-60) },
	-- something is right behind him: shoulders up, hands half raised, only his head turns
	dread = { Waist = V(-10, 12), Neck = V(-4, 46), LArm = V(40, 0, -30), RArm = V(34, 0, 26), LElbow = V(104), RElbow = V(96), LLeg = V(36, 0, -8), RLeg = V(8, 0, 8), LKnee = V(-70), RKnee = V(-48) },
	-- all of him behind his crossed forearms
	wedge = { Waist = V(-26), Neck = V(-6), LArm = V(104, 0, 46), RArm = V(92, 0, -46), LElbow = V(52), RElbow = V(56), LLeg = V(54, 0, -10), RLeg = V(8, 0, 10), LKnee = V(-86), RKnee = V(-44) },
	-- thrown open: fists out, chest first
	burst = { Waist = V(20), Neck = V(20), LArm = V(30, 0, -96), RArm = V(30, 0, 96), LElbow = V(24), RElbow = V(24), LLeg = V(-10, 0, -20), RLeg = V(-10, 0, 20), LKnee = V(-30), RKnee = V(-30) },
	-- anger: fists before the chest, shoulders up, head low; the wind-up; the blow, flying behind his fist
	clench = { Waist = V(-14), Neck = V(-10), LArm = V(30, 0, -20), RArm = V(30, 0, 20), LElbow = V(116), RElbow = V(116), LLeg = V(34, 0, -12), RLeg = V(-6, 0, 12), LKnee = V(-62), RKnee = V(-34) },
	windup = { Waist = V(4, -40), Neck = V(52, 14), LArm = V(150, 0, -12), RArm = V(-58, 0, 12), LElbow = V(18), RElbow = V(96), LLeg = V(36, 0, -8), RLeg = V(-22, 0, 8), LKnee = V(-70), RKnee = V(-26) },
	punch = { Waist = V(8, 26), Neck = V(38, -18), LArm = V(-34, 0, -18), RArm = V(174, 0, 2), LElbow = V(108), RElbow = V(0), LLeg = V(-6, 0, -4), RLeg = V(20, 0, 4), LKnee = V(-10), RKnee = V(-64) },
	-- on his back, falling away from what he reaches for
	lost = { Waist = V(-14, 8), Neck = V(14), LArm = V(62, 0, -58), RArm = V(98, 0, 10), LElbow = V(38), RElbow = V(4), LLeg = V(44, 0, -16), RLeg = V(20, 0, 12), LKnee = V(-52), RKnee = V(-22) },
	-- burning: forearms before his face, then one look past them
	brace = { Waist = V(-6), Neck = V(18), LArm = V(138, 0, 26), RArm = V(130, 0, -28), LElbow = V(66), RElbow = V(70), LLeg = V(4, 0, -12), RLeg = V(-16, 0, 12), LKnee = V(-30), RKnee = V(-52) },
	-- after: down on one knee, a fist in the ground, head hanging
	fistDown = { Root = V(-10), RootDrop = V(0.58), Waist = V(-34, -10), Neck = V(-22), LArm = V(20, 0, -30), RArm = V(46, 0, 4), LElbow = V(66), RElbow = V(6), LLeg = V(92, 0, -10), RLeg = V(8, 0, 10), LKnee = V(-98), RKnee = V(-104) },
	-- one arm up after them; it sinks; hands to fists, back on his feet
	skyReach = { Root = V(-4), RootDrop = V(0.52), Waist = V(6, 6), Neck = V(26), LArm = V(30, 0, -14), RArm = V(140, 0, 12), LElbow = V(46), RElbow = V(8), LLeg = V(86, 0, -8), RLeg = V(-2, 0, 8), LKnee = V(-94), RKnee = V(-98) },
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
