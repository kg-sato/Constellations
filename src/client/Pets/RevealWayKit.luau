--!strict
-- RevealWayKit (2026-12-24): what the other ways into a pet's reveal share (RevealWays): poses in degrees, things that go from place to
-- place, his body moved by the hips, and putting everything back before the hush.
local RevealSet = require((script.Parent :: Instance):WaitForChild("RevealSet") :: ModuleScript) :: any

local M = {}

local V = Vector3.new
local RAD = math.rad(1)

local function smooth(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function seg(t: number, a: number, b: number): number
	return math.clamp((t - a) / math.max(b - a, 1e-3), 0, 1)
end
local function linear(x: number): number
	return x
end

-- a pose whose two sides are alike, in degrees. Arm and leg: forward, twist, out
local function even(arm: Vector3, elbow: number, leg: Vector3, knee: number, waist: Vector3, neck: Vector3): any
	return { RArm = arm * RAD, LArm = V(arm.X, -arm.Y, -arm.Z) * RAD, RElbow = V(elbow * RAD, 0, 0), LElbow = V(elbow * RAD, 0, 0),
		RLeg = leg * RAD, LLeg = V(leg.X, -leg.Y, -leg.Z) * RAD, RKnee = V(-knee * RAD, 0, 0), LKnee = V(-knee * RAD, 0, 0), Waist = waist * RAD, Neck = neck * RAD }
end
-- the same with some of it changed, in degrees
local function but(pose: any, changes: any): any
	local p = table.clone(pose)
	for k, v in changes do
		p[k] = v * RAD
	end
	return p
end

-- a thing that goes from place to place: go(second, place, seconds, how high the leap, easing), in the order of time
local function track(first: Vector3): (any, any)
	local list: { any } = { { At = -9, To = first, For = 0, Up = 0, Ease = smooth } }
	local function where(T: number, last: number?): Vector3
		local i = last or #list
		while i > 1 and list[i].At > T do
			i -= 1
		end
		local e = list[i]
		if i == 1 or T >= e.At + e.For then
			return e.To
		end
		local u = seg(T, e.At, e.At + e.For)
		return where(e.At, i - 1):Lerp(e.To, e.Ease(u)) + V(0, 4 * e.Up * u * (1 - u), 0)
	end
	return where, function(at: number, to: Vector3, seconds: number, up: number?, ease: any?)
		table.insert(list, { At = at, To = to, For = seconds, Up = up or 0, Ease = ease or smooth })
	end
end

-- what every way needs: his body by the hips, the place he looks at, and the end of it all
local function stage(K: any, light: any, rain: number, dim: number): any
	local env, r = K.env, K.r
	local H: any = { parts = {} }
	function H.body(hips: Vector3, rot: CFrame)
		env.AvatarAt(CFrame.new(hips) * rot * CFrame.new(0, -2, 0))
	end
	function H.back()
		env.Cloud.At(nil)
		env.Light(RevealSet.STORM_LIGHT, 0)
		env.Plain.Rain(0.35)
		r.dim = 0
		for _, p in H.parts do
			p:Destroy()
		end
		table.clear(H.parts)
		env.Wings("fold", true)
		env.Gaze(function()
			return env.Cloud.Core()
		end)
	end
	K.cue(0, { Do = function()
		env.Light(light, 0)
		env.Plain.Rain(rain)
		r.dim = dim
	end })
	return H
end
-- the last knock that has come, and how long ago
local function struck(r: any, T: number): (any, number)
	local b: any = nil
	for _, e in r.beats do
		if e.At > T then
			break
		end
		b = e
	end
	return b, if b then T - b.At else 9
end

M.smooth, M.seg, M.linear, M.even, M.but, M.track, M.stage, M.struck = smooth, seg, linear, even, but, track, stage, struck

return M
