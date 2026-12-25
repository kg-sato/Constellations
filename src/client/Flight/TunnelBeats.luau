--!nocheck
-- Flight/TunnelBeats (2026-12-24, owner: "Make sure that if there are alot of cutscenes, they are all unique, non repetitive so that its
-- never boring"): how he gets into the wind at his Workshop and how he comes down again, three ways each, by turns
-- (docs/FILM_VARIETY.md); TrainingClient has the lens there. The moments behind the gates that were here are gone (owner, the same day:
-- "only cutscenes for when all 3 are upgraded by 1 level in the training and if not its just a popup instead").
--   Next("In" | "Out") -> way       never the same twice running, and a session begins with any of them; the LocalPlayer's QAFilmWay (1 to 3)
--                                   picks one for a test
--   Pen(v, t) -> CFrame             every frame of v.Short = such a way, at second t: his moves, and where he is in the spot's own space
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Beats = {}

local V = Vector3.new

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function out(u) -- fast at once, then slower and slower
	return 1 - (1 - math.clamp(u, 0, 1)) ^ 3
end
local function over(u) -- a little past it, and back
	local e = math.clamp(u, 0, 1) - 1
	return 1 + 2.2 * e * e * e + 1.2 * e * e
end

-- his own moves, as in BodyPose.POSES: degrees, + swings a hanging limb forward and tips a standing part back
local function pose(p)
	for k, a in p do
		p[k] = V(a[1], a[2] or 0, a[3] or 0) * math.rad(1)
	end
	return p
end
local DIVE = pose({ Waist = { 4 }, Neck = { 26 }, LArm = { 176, 0, 7 }, RArm = { 176, 0, -7 }, LElbow = { 2 }, RElbow = { 2 }, LLeg = { -5, 0, -2 }, RLeg = { -9, 0, 2 }, LKnee = { -4 }, RKnee = { -10 } })
local TRUST = pose({ Waist = { 10 }, Neck = { 16 }, LArm = { 6, 0, -152 }, RArm = { 6, 0, 152 }, LElbow = { 6 }, RElbow = { 6 }, LLeg = { 3, 0, -4 }, RLeg = { -2, 0, 4 }, LKnee = { -6 }, RKnee = { -10 } })
local FLOAT = pose({ Waist = { 8 }, Neck = { 6 }, LArm = { 8, 0, -98 }, RArm = { 8, 0, 98 }, LElbow = { 14 }, RElbow = { 14 }, LLeg = { 26, 0, -14 }, RLeg = { 10, 0, 14 }, LKnee = { -34 }, RKnee = { -18 } })
local SEAT = pose({ Waist = { 8 }, Neck = { -10 }, LArm = { 158, 0, -36 }, RArm = { 150, 0, 40 }, LElbow = { 18 }, RElbow = { 26 }, LLeg = { 92, 0, -13 }, RLeg = { 84, 0, 13 }, LKnee = { -14 }, RKnee = { -24 } })
local BUMP = pose({ Waist = { -20 }, Neck = { -14, 0, 9 }, LArm = { -20, 0, -34 }, RArm = { -20, 0, 34 }, LElbow = { 10 }, RElbow = { 10 }, LLeg = { 88, 0, -17 }, RLeg = { 88, 0, 17 }, LKnee = { -8 }, RKnee = { -8 } })
local ROLL = pose({ Waist = { -22, 0, 10 }, Neck = { -24, 0, 22 }, LArm = { 172, 0, 10 }, RArm = { 62, 0, -44 }, LElbow = { 14 }, RElbow = { 74 }, LLeg = { 98, 0, -12 }, RLeg = { 54, 0, 12 }, LKnee = { -112 }, RKnee = { -88 } })
local TADA = pose({ RootDrop = { 0 }, Waist = { 3 }, Neck = { 12 }, LArm = { 10, 0, -132 }, RArm = { 10, 0, 132 }, LElbow = { 8 }, RElbow = { 8 }, LLeg = { 4, 0, -9 }, RLeg = { 4, 0, 9 }, LKnee = { -10 }, RKnee = { -10 } })

local FALL = 0.42 -- out of the wind he falls from 10 studs over the floor, and is down then
local SLIM = 0.42 -- the size of his wings on the way through the gate's ring: whole, folded, they stand 8 studs over his chest and as deep
local function fallen(t, at)
	return 10 * (1 - math.clamp(t / at, 0, 1) ^ 2)
end
-- the way through the ring, 1.4 studs before him: how far along his curve he is, and how far ahead of the spot
local function gone(t)
	local u = math.clamp((t - 0.1) / 0.7, 0, 1) ^ 1.4
	return u, -14 * u * (1 - u) - 26 * u * u
end
local function slim(t) -- drawn in at once, and whole again only behind the closed clouds
	return smooth(t / 0.1) * (1 - smooth((t - 0.54) / 0.08))
end
-- A way: At(t, v) = where he is in the spot's own space, he looks to -Z; v = the visit: D, Stand (his middle when he stands), Bar (the
-- string over the ring's middle), Top (of the gate's wings), all over the floor; Tuck(t) = his wings, 0 whole .. 1 SLIM; Land = when he is
-- down. Then what he does, second by second
local PEN = {
	In = {
		{ -- he leaps into it
			Name = "Leap",
			Tuck = function(t)
				return smooth(t / 0.1) * (1 - over((t - 0.39) / 0.17))
			end,
			At = function(t, v)
				local u = gone(t)
				local from, by, far = V(0, v.Stand, 0), V(0, v.Bar - 1.2, -8), V(0, v.Top + 8, -26)
				local way = (by - from) * (1 - u) + (far - by) * u -- the curve's direction
				return CFrame.new(from * (1 - u) ^ 2 + by * 2 * u * (1 - u) + far * u * u) * CFrame.Angles(-math.atan2(-way.Z, way.Y) * smooth(u * 3), 0, 0)
			end,
			{ 0, Act = "spring", In = 0.08 },
			{ 0.1, Act = "leap", In = 0.12 },
			{ 0.39, Wings = "beat" }, -- not before he is through: open, they would go through the gate's
			{ 0.42, Act = "flight", In = 0.2 },
		},
		{ -- head first, both arms ahead, as into a pool
			Name = "Dive", Tuck = slim,
			At = function(t, v)
				local _, z = gone(t)
				return CFrame.new(0, v.Stand + (v.Bar - 3.1 - v.Stand) * smooth((t - 0.08) / 0.15) - 1.2 * smooth((t - 0.32) / 0.4), z) * CFrame.Angles(-1.68 * smooth((t - 0.09) / 0.15), 0, 0)
			end,
			{ 0, Act = "spring", In = 0.06, Face = "wince" },
			{ 0.06, Act = DIVE, In = 0.08 },
		},
		{ -- he turns his back to it, throws up his arms and lets himself fall
			Name = "Backwards", Tuck = slim,
			At = function(t, v)
				local _, z = gone(t)
				z += 1.3 * smooth(t / 0.07) * (1 - smooth((t - 0.13) / 0.12)) -- a step back, or his wings would hit it as he turns
				return CFrame.new(0, v.Stand + 0.45 * math.sin(math.pi * math.clamp(t / 0.15, 0, 1)) + (v.Bar - 1.4 - v.Stand) * smooth((t - 0.1) / 0.16), z)
					* CFrame.Angles(0, math.pi * smooth(t / 0.16), 0) * CFrame.Angles(1.6 * smooth((t - 0.11) / 0.27), 0, 0)
			end,
			{ 0, Act = TRUST, In = 0.12, Face = "laugh" },
			{ 0.3, Act = FLOAT, In = 0.12 },
		},
	},
	Out = {
		{ -- on his feet
			Name = "Feet", Land = FALL,
			At = function(t, v)
				return CFrame.new(0, v.Stand + fallen(t, FALL), 0)
			end,
			{ -1, Act = "flail", In = 0.01, Wings = "open", Face = "awe" },
			{ FALL, Act = "spring", In = 0.07, Wings = "fold", Face = "calm" },
			{ FALL + 0.2, Act = "stand", In = 0.25 },
		},
		{ -- on his seat, legs in the air; a hop, and he stands
			Name = "Seat", Land = 0.37,
			Tuck = function(t) -- the bump squashes them too
				return 0.7 * smooth((t - 0.32) / 0.07) * (1 - over((t - 0.6) / 0.2))
			end,
			At = function(t, v)
				local up = smooth((t - 0.6) / 0.16)
				local bounce = 0.8 * math.sin(math.pi * math.clamp((t - 0.37) / 0.17, 0, 1)) + 0.5 * math.sin(math.pi * math.clamp((t - 0.62) / 0.16, 0, 1))
				return CFrame.new(0, v.Stand - 1.9 * (1 - up) + fallen(t, 0.37) + bounce, 2.7 * (1 - up)) * CFrame.Angles(0.28 * (1 - smooth((t - 0.37) / 0.06)), 0, 0)
			end,
			{ -1, Act = SEAT, In = 0.01, Wings = "open", Face = "awe" },
			{ 0.37, Act = BUMP, In = 0.05, Wings = "fold", Face = "wince" },
			{ 0.58, Act = "stand", In = 0.2, Face = "laugh" },
		},
		{ -- over his shoulder and up, arms in the air
			Name = "Shoulder", Land = 0.36,
			Tuck = function(t)
				return 1 - over((t - 0.56) / 0.2)
			end,
			At = function(t, v)
				local roll = math.pi * (math.clamp((t + 0.05) / 0.41, 0, 1) + out((t - 0.36) / 0.3))
				local low = smooth((t - 0.2) / 0.16) * (1 - smooth((t - 0.46) / 0.16))
				return CFrame.new(2.4 - 0.6 * smooth(t / 0.36) - 1.8 * smooth((t - 0.32) / 0.28), v.Stand + fallen(t, 0.36) - 0.9 * low, 2.2 * (1 - smooth((t - 0.42) / 0.26))) * CFrame.Angles(0, 0, roll)
			end,
			{ -1, Act = ROLL, In = 0.01, Wings = "fold", Face = "laugh" },
			{ 0.52, Act = TADA, In = 0.1 },
			{ 0.7, Act = "stand", In = 0.16, Face = "calm" },
		},
	},
}

local last = { In = math.random(2), Out = math.random(3) } -- no two days begin alike; only the leap is never the first, it is nearest to the long way in
function Beats.Next(kind)
	local want = if RunService:IsStudio() then Players.LocalPlayer:GetAttribute("QAFilmWay") else nil
	last[kind] = if PEN[kind][want] then want else last[kind] % 3 + 1
	return PEN[kind][last[kind]]
end

function Beats.Pen(v, t)
	local way, D = v.Short, v.D
	if v.PenOf ~= D then -- a copy of him for the way in, another one for the way out
		v.PenOf, v.Next, v.Mine = D, 1, D.Model:FindFirstChild("ConstellationWings")
		v.Scale = v.Mine and v.Mine:GetScale()
	end
	local step = way[v.Next]
	while step and t >= step[1] do
		v.Next += 1
		if step.Act then
			D.Act(step.Act, step.In)
		end
		if step.Wings then
			D.Wings(step.Wings, step[1] < 0)
		end
		if step.Face then
			D.Face(step.Face)
		end
		step = way[v.Next]
	end
	if way.Tuck and v.Mine then
		v.Mine:ScaleTo(v.Scale + (SLIM - v.Scale) * way.Tuck(t))
	end
	return way.At(t, v)
end

return Beats
