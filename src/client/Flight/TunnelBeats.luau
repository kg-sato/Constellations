--!nocheck
-- Flight/TunnelBeats (2026-12-24, owner: "Make sure that if there are alot of cutscenes, they are all unique, non repetitive so that its
-- never boring"): the short scenes of a training flight (docs/FILM_VARIETY.md). WAYS: the moment behind a gate when a level was bought, two
-- for each upgrade, by turns with the level: what the lens, he, his wings and the air do in it; Flight/WindTunnel flies him and only asks.
-- PEN: how he gets into the wind at his Workshop and how he comes down again, three ways each, by turns; TrainingClient has the lens there.
--   Way(stat, level) -> way         even levels the first one, odd ones the second; the LocalPlayer's QAFilmWay (1 or 2) picks one for a test
--   Build(o)                        once, with the place: what WindTunnel lends (see there)
--   Step(w, b, t)                   every frame of the moment b = w.Beat, t seconds behind the gate (under 0 = before it): his moves, the air
--                                   b.Lead = how far he is ahead of the lens then
--   Fly(b, t) Goal(b, t) Lean(b, t) Swell(b, t)   how fast; where he flies; how he lies and turns; his wings' size
--   Lens(b, home, fov, him) -> CFrame, fov   home = where the lens is without the moment: it sets out from there and comes back to it
--   Wings(w, dt)                    in PreSimulation, after the double's own joints: the wings flat or swept back, which it has no pose for
--   Quiet(w)                        the moment is over, or he let go in the middle of it: nothing of it stays
--   Next("In" | "Out") -> way       never the same twice running, and a session begins with any of them; QAFilmWay (1 to 3) picks one
--                                   for a test
--   Pen(v, t) -> CFrame             every frame of v.Short = such a way, at second t: his moves, and where he is in the spot's own space
-- Reduced Motion: the lens stays where it is, he flies on as he flies and only acts.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local FXKit = require(script.Parent:WaitForChild("FXKit"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local Beats = { BEAT = 1.75 } -- seconds
local BEAT = Beats.BEAT

local V, WHITE = Vector3.new, Color3.new(1, 1, 1)
local PI = math.pi
local HALF = math.tan(math.rad(28)) -- half the height of the picture one stud away: the moments are seen at 56 degrees
local SPAN = 10 -- studs from his middle to a tip of the wings when they are spread flat: 9 to 10.5, from tier to tier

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
local GATHER = pose({ Waist = { -30 }, Neck = { -24 }, LArm = { 66, 0, 38 }, RArm = { 66, 0, -38 }, LElbow = { 92 }, RElbow = { 92 }, LLeg = { 84, 0, -4 }, RLeg = { 70, 0, 4 }, LKnee = { -112 }, RKnee = { -100 } })
local WIDE = pose({ Waist = { 14 }, Neck = { 6 }, LArm = { -6, 0, -94 }, RArm = { -6, 0, 94 }, LElbow = { 4 }, RElbow = { 4 }, LLeg = { -4, 0, -20 }, RLeg = { -4, 0, 20 }, LKnee = { -8 }, RKnee = { -8 } })
local SEELEFT = pose({ Waist = { 6, 9, 6 }, Neck = { 2, 66, 8 }, LArm = { -4, 0, -108 }, RArm = { -10, 0, 80 }, LElbow = { 4 }, RElbow = { 14 }, LLeg = { 10, 0, -20 }, RLeg = { -14, 0, 16 }, LKnee = { -30 }, RKnee = { -8 } })
local SEERIGHT = pose({ Waist = { 6, -9, -6 }, Neck = { 2, -66, -8 }, LArm = { -10, 0, -80 }, RArm = { -4, 0, 108 }, LElbow = { 14 }, RElbow = { 4 }, LLeg = { -14, 0, -16 }, RLeg = { 10, 0, 20 }, LKnee = { -8 }, RKnee = { -30 } })
local FIST = pose({ Waist = { 6, 10 }, Neck = { 40 }, LArm = { -30, 0, -12 }, RArm = { 174, 0, 4 }, LElbow = { 62 }, RElbow = { 2 }, LLeg = { -6, 0, -3 }, RLeg = { -2, 0, 3 }, LKnee = { -44 }, RKnee = { -4 } })
local LEAF = pose({ Waist = { 12 }, Neck = { 20 }, LArm = { 2, 0, -122 }, RArm = { 2, 0, 122 }, LElbow = { 6 }, RElbow = { 6 }, LLeg = { -4, 0, -36 }, RLeg = { -4, 0, 36 }, LKnee = { -10 }, RKnee = { -10 } })
local DIP = pose({ Waist = { 0, 18 }, Neck = { 8 }, LArm = { 82, 0, -8 }, RArm = { -28, 0, 46 }, LElbow = { 6 }, RElbow = { 20 }, LLeg = { -8, 0, -5 }, RLeg = { -16, 0, 8 }, LKnee = { -14 }, RKnee = { -48 } })

-- A way: Words = where the new level stands (UI/TunnelUI Level); In, Out = seconds the lens needs to it and home, From = when it sets
-- out; Lens(t, see) = the angle round him (0 = behind him, half a turn = before him, on the side where the valley is wide), studs from
-- him, studs over him, where he is in the picture (-1 .. 1, to the right and up), degrees (56); see = { Wide (the picture's width by its
-- height), Long (1 = a phone), Far (his wings' size), Scale }; Spread = a pose of the wings (SPREADS), from when till when; More = studs he
-- flies beyond the usual. Then what he does, second by second
local CHASE, GONE = 0.6, 92 -- Speed 1: when the lens sets out after him, and how far he is by then
local WAYS = {
	WingSize = {
		{ -- round to his front quarter; he shows them, and they swell far over their new size
			Name = "Swing", Words = { 0.73 }, In = 0.42, Out = 0.4, Lean = 14,
			Lens = function(_, see)
				return 2.55, 20 * see.Far * (1 + 0.12 * see.Long), 2, -0.28, -0.34 + 0.13 * see.Long
			end,
			Swell = function(t)
				return 1 + 0.42 * (if t < 0.45 then smooth(t / 0.45) else 1 - smooth((t - 0.75) / 0.7))
			end,
			{ 0, Act = "openArms", In = 0.3, Wings = "open", Face = "laugh", Look = "Tip" },
			{ 0.8, Look = "Lens" },
		},
		{ -- the lens flies backwards before him; they shoot out to both edges of the picture and plough through the clouds
			Name = "TooWide", Words = { 0.5, Low = true, After = 0.5 }, In = 0.52, Out = 0.52, Round = true, X = 0, Pull = 8, Fly = 45, More = 55, Air = "Tufts",
			Lens = function(t)
				return PI, 21 + 9 * out((t - 0.5) / 0.3), 10 - 8 * smooth(t / 0.55), 0, 0.12
			end,
			Lean = function(t)
				return if t < 0.45 then 20 else 32
			end,
			Swell = function(t, see)
				if t < 0.5 then
					return 1 - 0.15 * smooth((t - 0.2) / 0.3)
				end
				local most = 0.78 * HALF * 30 * see.Wide / (SPAN * see.Scale)
				return 0.85 + (most - 0.85) * over((t - 0.5) / 0.3) - (most - 1) * smooth((t - 1.2) / 0.3)
			end,
			Spread = { "Flat", 0.4, 1.4 },
			{ 0, Act = GATHER, In = 0.22, Wings = "fold", Face = "wince" },
			{ 0.5, Act = WIDE, In = 0.16, Face = "laugh", Sound = "WhooshFast" },
			{ 0.76, Act = SEELEFT, In = 0.16 },
			{ 1.04, Act = SEERIGHT, In = 0.2 },
		},
	},
	TopSpeed = {
		{ -- he is gone, a dot at the end of a line of light; the lens is torn after him and finds him flying backwards, beckoning it on
			Name = "LeftBehind", Words = { 0.3 }, From = 0.72, In = 0.36, Out = 0.36, Rate = 1.2, More = GONE, Air = "Line",
			Lens = function(_, see)
				return 0, 14 * see.Far, 0.8, 0.4, -0.12
			end,
			Fly = function(t)
				local u = math.clamp((t - CHASE) / 0.42, 0, 1)
				return 14 + GONE * 6 * u * (1 - u) / 0.42
			end,
			Lead = function(t)
				return -5 * smooth(t / 0.1) * (1 - smooth((t - 0.1) / 0.1)) + GONE * (out((t - 0.1) / 0.36) - smooth((t - CHASE) / 0.42))
			end,
			Lean = function(t)
				return if t > 0.45 and t < 1.42 then 6 else 80, PI * (smooth((t - 0.45) / 0.25) + smooth((t - 1.4) / 0.3))
			end,
			Spread = { "Back", 0, 0.45 },
			{ 0, Act = "flight", In = 0.1, Wings = "fold", Face = "laugh" },
			{ 0.1, Sound = "WhooshFast" },
			{ 0.5, Act = "beckon", Wings = "beat", Look = "Lens" },
			{ CHASE, Punch = 16, Sound = "WhooshFast" },
			{ 1.4, Act = "flight", In = 0.3, Look = false },
		},
		{ -- from the side, one fist ahead, the valley a streak; he creeps to the front edge of the picture, the lens cannot keep up
			Name = "FlatOut", Words = { 0.3 }, In = 0.42, Out = 0.42, Fly = 150, Lean = 87, More = 238, Air = "Rush",
			Lens = function(t, see)
				return PI / 2, 13.5 * see.Far * (1 + 0.12 * see.Long), 0.5, 0.1 + 0.56 * smooth((t - 0.25) / 1.05), -0.34 + 0.1 * see.Long
			end,
			Spread = { "Back", 0, 1.5 },
			{ 0, Act = FIST, In = 0.2, Wings = "fold", Face = "laugh" },
			{ 0.95, Look = "Lens" },
			{ 1.36, Look = false },
		},
	},
	Glide = {
		{ -- straight from above, all fours stretched out; he turns once like a leaf over his own shadow
			Name = "Leaf", Words = { 0.76, After = 0.45 }, In = 0.5, Out = 0.46, X = 5, Y = 2, Fly = 22, More = 14, Air = "Shadow",
			Lens = function(_, see)
				return 0, 1.5, 24 * (1 + 0.1 * see.Long), -0.32, 0, 62
			end,
			Lean = function(t)
				return 88, 2 * PI * smooth((t - 0.15) / 1.3), 0.32 * math.sin(6 * t) * smooth(t / 0.3) * (1 - smooth((t - 1.2) / 0.3))
			end,
			Spread = { "Flat", 0.05, 1.4 },
			{ 0, Act = LEAF, In = 0.3, Wings = "open", Face = "laugh" },
		},
		{ -- low over the clouds, beside him and a little ahead; his hand draws a furrow of white, and he looks at that and not at the way
			Name = "HandInCloud", Words = { 0.74, After = 0.45 }, In = 0.52, Out = 0.48, Y = -11.6, Pull = 7, Till = 1.22, Fly = 46, More = 56, Air = "Furrow",
			Lens = function(t, see)
				return 2.45 - 0.35 * smooth((t - 0.4) / 0.9), 14 * see.Far * (1 + 0.12 * see.Long), 0.8, -0.3, -0.26, 64
			end,
			Spread = { "Back", 0, 1.35 },
			Lean = function(t)
				return 82, 0, 0.3 * smooth(t / 0.4) * (1 - smooth((t - 1.2) / 0.3))
			end,
			{ 0, Act = DIP, In = 0.35, Wings = "fold", Look = "Hand", Face = "awe" },
			{ 1.25, Act = "flight", In = 0.3, Look = false, Face = "laugh" },
		},
	},
}

function Beats.Way(stat, level)
	local want = if RunService:IsStudio() then Players.LocalPlayer:GetAttribute("QAFilmWay") else nil
	return WAYS[stat][want] or WAYS[stat][level % 2 + 1]
end

---------------------------------------------------------------------------------------------------- at the Workshop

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

---------------------------------------------------------------------------------------------------- where he is and how he lies

local function of(f, t)
	if type(f) == "function" then
		return f(t)
	end
	return f
end
function Beats.Fly(b, t)
	return if b.Calm then 14 else of(b.Way.Fly, t) or 14
end
-- where he flies, studs from the middle, and how hard he is drawn there; b.X = before the middle of the gate he came through
function Beats.Goal(b, t)
	local way = b.Way
	if b.Calm or b.Film or t < 0 then
		return b.X, 0, 5
	end
	return way.X or b.X, if t < (way.Till or BEAT) then way.Y or 0 else 0, way.Pull or 5
end
-- degrees he lies forward; what he is turned round the upright and rolled on top of the flight, radians
function Beats.Lean(b, t)
	local lean, turn, roll = of(b.Way.Lean, t)
	if b.Calm then
		return lean, 0, 0
	end
	return lean, turn or 0, roll or 0
end
-- his wings over their new size
function Beats.Swell(b, t)
	return (if b.Calm then WAYS.WingSize[1] else b.Way).Swell(t, b.See)
end

---------------------------------------------------------------------------------------------------- the lens

function Beats.Lens(b, home, fov, him)
	local way, t = b.Way, b.At
	if not t or b.Calm or b.Film then
		return home, fov
	end
	local k = smooth((t - (way.From or 0)) / way.In) * (1 - smooth((t - BEAT + way.Out) / way.Out))
	if k <= 0 then
		return home, fov
	end
	local a, r, h, x, y, f = way.Lens(t, b.See)
	-- round him, never through him, and he moves in the picture from the place he has there to the moment's
	local d = home.Position - him
	local a0, r0 = math.atan2(d.X, d.Z), math.sqrt(d.X * d.X + d.Z * d.Z)
	local tip, turn, roll = ((CFrame.Angles(0, a0, 0) * CFrame.Angles(math.atan2(-d.Y, r0), 0, 0)):Inverse() * home.Rotation):ToEulerAnglesYXZ()
	if way.Round and t > BEAT / 2 then -- there by one side of him, home by the other
		a0 += 2 * PI * b.Side
	end
	a, r, h, f = a0 + (a * b.Side - a0) * k, r0 + (r - r0) * k, d.Y + (h - d.Y) * k, fov + ((f or 56) - fov) * k
	local tall = math.tan(math.rad(f / 2))
	return CFrame.new(him + V(math.sin(a) * r, h, math.cos(a) * r)) * CFrame.Angles(0, a, 0) * CFrame.Angles(math.atan2(-h, r), 0, 0)
		* CFrame.fromEulerAnglesYXZ(tip * (1 - k) - math.atan(y * tall) * k, turn * (1 - k) + math.atan(x * tall * b.See.Wide) * k, roll * (1 - k)), f
end

---------------------------------------------------------------------------------------------------- his wings

-- inner flap, inner sweep, outer flap, outer sweep, in degrees, measured on the files of the twelve pairs: so far that no wing cuts through
-- another. Swept back (nothing of them is ahead of his head) the upper ones go as far as each pair can, by wing tier
local SPREADS = { Flat = { Top = { -20, -10, -6, -4 }, Mid = { -18, 2, -4, 2 }, Bottom = { -16, 14, 0, 8 } }, Back = { Top = { -54, 27, -8, 14 }, Mid = { -20, 40, -4, 10 }, Bottom = { 4, 48, 0, 6 } } }
local BACK = { { -54, 27 }, { -64, 24 }, { -62, 21 }, { -54, 27 }, { -66, 33 }, { -60, 21 }, { -38, 36 }, { -48, 33 }, { -50, 33 }, { -54, 30 }, { -50, 36 }, { -40, 42 } }

local function jointsOf(w)
	if w.JointsOf ~= w.Mine then
		w.JointsOf, w.Joints = w.Mine, {}
		local top = BACK[w.Tier]
		if top then
			SPREADS.Back.Top[1], SPREADS.Back.Top[2] = top[1], top[2]
		end
		for _, m in if w.Mine then w.Mine:GetDescendants() else {} do
			local p = m:IsA("Motor6D") and (m.Name == "Seg" or m.Name == "Flap") and m.Part1
			if p then
				local layer, side = p:GetAttribute("Layer") or "Top", p:GetAttribute("Side")
				local outer = p:GetAttribute("Seg") == "Outer"
				side = if type(side) == "number" then side elseif m.C0.Position.X >= 0 then 1 else -1
				local j = { M = m, Side = side, Tip = outer and layer == "Top" }
				for name, s in SPREADS do
					local a = s[layer] or s.Top
					j[name] = CFrame.Angles(0, -side * math.rad(a[if outer then 4 else 2]), 0) * CFrame.Angles(0, 0, side * math.rad(a[if outer then 3 else 1]))
				end
				table.insert(w.Joints, j)
			end
		end
	end
	return w.Joints or {}
end
-- the tip of his upper wing, a world point: side 1 = his right
local function tipOf(w, side)
	for _, j in jointsOf(w) do
		if j.Tip and j.Side == side then
			local p = j.M.Part1
			local at = p:GetAttribute("Tip")
			return p.CFrame * (if at then at * p.Size else -j.M.C1.Position * 0.9)
		end
	end
	return nil
end

function Beats.Wings(w, dt)
	local b = w.Beat
	local s = b and b.At and not w.Fall and b.Way.Spread
	local on = s and b.At >= s[2] and b.At < s[3]
	w.Spread = if on then s[1] else w.Spread
	w.SpreadK = (w.SpreadK or 0) + ((if on then 1 else 0) - (w.SpreadK or 0)) * (1 - math.exp(-dt * 14))
	if w.SpreadK > 0.01 then
		for _, j in jointsOf(w) do
			j.M.Transform = j.M.Transform:Lerp(j[w.Spread], w.SpreadK)
		end
	end
end

---------------------------------------------------------------------------------------------------- the air

local o, fx = nil, nil -- what WindTunnel lends: Ghost Move Put Away At Act Wings Sfx, Wire, Floor, Puffs, Puff; and what the moments have of their own
function Beats.Build(lent)
	o = lent
	local T = FXKit.T
	local a0, a1, line = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
	line.Attachment0, line.Attachment1, line.FaceCamera, line.Segments, line.LightEmission, line.LightInfluence, line.Enabled = a0, a1, true, 1, 0.8, 0, false
	a0.Parent, a1.Parent, line.Parent = o.Wire, o.Wire, o.Wire
	local shadow, dark = o.Ghost(Instance.new("Part")), Instance.new("Decal")
	shadow.Name, shadow.Size, shadow.Transparency = "LeafShadow", V(20, 0.05, 20), 1
	dark.Texture, dark.Color3, dark.Face, dark.Transparency, dark.Parent = UITheme.image("icon_wings") or "", Color3.new(0, 0, 0), Enum.NormalId.Top, 1, shadow
	local hand = o.Ghost(Instance.new("Part"))
	hand.Name, hand.Size, hand.Transparency = "FurrowHand", V(1.4, 0.2, 1.4), 1
	shadow.CFrame, hand.CFrame = o.Wire.CFrame, o.Wire.CFrame
	task.spawn(FXKit.load, { dark })
	local spray = {}
	if T.smoke then
		table.insert(spray, FXKit.emitter(hand, { name = "Furrow", tex = T.smoke, book = "once", light = 0.2, influence = 0.3, life = NumberRange.new(0.9, 1.3), size = FXKit.seq({ 1.8, 4.4 }, 0.2), alpha = FXKit.fade(0.15, 0.06, 0.5),
			speed = NumberRange.new(1, 4), drag = 1.2, accel = V(0, 2, 0), rate = 46 * FXKit.DeviceScale }))
	end
	if T.cubes then
		table.insert(spray, FXKit.emitter(hand, { name = "FurrowCubes", tex = T.cubes, book = "pick", grid = 2, light = 0.4, influence = 0, life = NumberRange.new(0.5, 0.8), size = FXKit.seq({ 0.9, 0.8, 0 }, 0.3), alpha = FXKit.seqT({ 0, 0, 0.8, 0, 1, 1 }),
			speed = NumberRange.new(12, 24), spread = Vector2.new(48, 48), accel = V(0, -60, 0), spin = NumberRange.new(-260, 260), rate = 44 * FXKit.DeviceScale }))
	end
	fx = { A = a0, B = a1, Line = line, Shadow = shadow, Dark = dark, Hand = hand, Spray = spray }
end

local function leftHand(w)
	return w.D.Model:FindFirstChild("LeftHand") or w.D.Model:FindFirstChild("Left Arm")
end

local AIR = {
	Line = function(w, b, t) -- from the place he left to him
		b.From = b.From or w.S + w.Ahead + 3
		local s, gone = w.S + w.Ahead + b.Lead, smooth((t - 0.75) / 0.3)
		fx.A.Position, fx.B.Position = o.Wire.CFrame:PointToObjectSpace(o.At(w.X, w.Y, b.From)), o.Wire.CFrame:PointToObjectSpace(o.At(w.X, w.Y, math.max(s - 2, b.From + 0.1)))
		fx.Line.Width0, fx.Line.Width1 = 3.4 * (1 - gone), 1.6 * (1 - gone)
		fx.Line.Color = ColorSequence.new(b.Color:Lerp(WHITE, 0.35), WHITE)
		fx.Line.Transparency = NumberSequence.new(0.35 + 0.65 * gone, 0.05 + 0.95 * gone)
		fx.Line.Enabled = t > 0.1 and gone < 1
	end,
	Shadow = function(w, b, t)
		local _, turn = Beats.Lean(b, t)
		fx.Dark.Transparency = 1 - 0.42 * smooth((t - 0.15) / 0.3) * (1 - smooth((t - 1.3) / 0.3))
		o.Move(fx.Shadow, CFrame.new(o.At(w.X + 9, o.Floor + 0.5, w.S + w.Ahead - 7)) * CFrame.Angles(0, turn, 0))
	end,
	Furrow = function(w, _, t)
		local hand = leftHand(w)
		for _, e in fx.Spray do
			e.Enabled = hand ~= nil and t > 0.3 and w.Y < -8
		end
		if hand then
			local p, low = hand.Position, o.At(0, o.Floor + 0.6, 0).Y
			o.Move(fx.Hand, CFrame.new(p.X, math.max(low, p.Y), p.Z))
		end
	end,
	Tufts = function(w, b, t) -- a row of cloud on either side of his way; where a tip goes through one it bursts
		local reach = 0.84 * HALF * 30 * b.See.Wide
		if not b.Tufts then
			b.Tufts = {}
			for i = 1, 12 do
				b.Tufts[i] = { Kit = o.Puffs[i].Kit, Turn = o.Puffs[i].Turn, Side = if i % 2 == 0 then 1 else -1, S = w.S + 6 * i }
			end
		end
		for i, p in b.Tufts do
			if not p.Cut then
				if t > 0.55 and t < 1.35 and p.S < w.S + 1 and p.S > w.S - 4 then
					p.Cut = true
					o.Away(p.Kit)
					FXKit.play(o.Puff, CFrame.new(o.At(p.Side * reach, w.Y + 1, p.S)), WHITE, 0.7, false, FXKit.Global)
				else
					local k = smooth((t + 0.1 - 0.02 * i) / 0.3) * (1 - smooth((t - 1.35) / 0.3))
					if k ~= p.K then
						p.K = k
						o.Put(p.Kit, CFrame.new(o.At(p.Side * (reach + 1), w.Y + 0.5, p.S)) * p.Turn, 0.26 * math.max(k, 0.01))
					end
				end
			end
		end
	end,
}

---------------------------------------------------------------------------------------------------- the moment

local LOOK = { -- what he looks at
	Lens = function()
		return o.Eye()
	end,
	Tip = function(w) -- the wing on the lens's side
		return tipOf(w, if (o.Eye() - w.At):Dot(w.D.Root.CFrame.RightVector) < 0 then -1 else 1)
	end,
	Hand = function(w)
		local hand = leftHand(w)
		return if hand then hand.Position + V(0, -1, 0) else nil
	end,
}

function Beats.Step(w, b, t)
	local size = workspace.CurrentCamera.ViewportSize
	local wide = size.X / math.max(size.Y, 1)
	b.See = b.See or { Far = w.Far, Scale = math.max(w.Scale or 1, 0.1) }
	b.See.Wide, b.See.Long = wide, math.clamp((wide - 1.78) / 0.38, 0, 1)
	b.At, b.Next = t, b.Next or 1
	b.Lead = if b.Calm or t < 0 or not b.Way.Lead then 0 else b.Way.Lead(t)
	if t < 0 or w.Fall then -- or he let go
		return
	end
	local step = b.Way[b.Next]
	while step and t >= step[1] do
		b.Next += 1
		if step.Act then
			o.Act(w, step.Act, step.In)
		end
		if step.Wings then
			o.Wings(w, step.Wings)
		end
		if step.Face then
			w.D.Face(step.Face)
		end
		if step.Look ~= nil then
			local at = LOOK[step.Look]
			w.D.Gaze(at and function()
				return at(w)
			end)
		end
		if step.Punch and not b.Calm then
			w.Punch = step.Punch
		end
		if step.Sound and not b.Calm then
			o.Sfx(step.Sound, { Volume = 0.45 })
		end
		step = b.Way[b.Next]
	end
	if AIR[b.Way.Air] and not b.Calm then
		AIR[b.Way.Air](w, b, t)
	end
end

function Beats.Quiet(w)
	w.D.Gaze(nil)
	fx.Line.Enabled, fx.Dark.Transparency = false, 1
	for _, e in fx.Spray do
		e.Enabled = false
	end
	for _, p in w.Beat and w.Beat.Tufts or {} do
		o.Away(p.Kit)
	end
end

return Beats
