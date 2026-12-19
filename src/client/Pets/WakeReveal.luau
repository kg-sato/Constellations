--!strict
-- WakeReveal (Day 10, owner: "a longer fall, 3 sec, and then the user fades / wakes up and is surrounded by the pets ...
-- humanized / animated so that it feels natural"): the landing as one scene. The player tumbles out of the sky, it goes
-- black in the clouds, and they wake up lying in a themed place (Pets/WakeSets) with the new pets leaning over them:
-- first through their own eyes (lids, blur), then the camera pulls out while the body sits up, looks round, stands and
-- greets the rarest pet. CutsceneClient owns the token, the summary and the way home; it calls Step(dt) in its render
-- step and runs Run() for the beats. docs/DAY10_PLAN.md sections G.4 and I have the tables.
-- Set space: origin = where the player lies, -Z = the head, the pets and the background, +X = camera right.
-- The clock `t` starts again in each phase: "fall" (from the end of the stall), "black", "wake" (the eyes open), "end".
-- Day 23 (owner's storyboards fall-dive, rescue-choice, rescue-save and rescue-runaway in docs/storyboards/3-landing.json;
-- the Wing Forge's admire sequence is the standard): the body acts, the camera follows the acting, and each fact shows
-- on its own beat beside what it is about. The fall: the empty wing-tip bar, a gasp and three weak flaps, the dive, half a
-- turn round the body, eyes shut, the whoomp, black. The choice: over the player's shoulder; the bubbles rise, the head
-- turns to the hovered one, a pick points at it, the save is a nod and a crouch. The save: crouch, leap, pop, a mid-air
-- hug, set down, "SAVED!". The runaway: a grey pop, its real odds, a reach after it, a look back, CALL THEM BACK by the
-- hand. Reduced Motion keeps the calm path (no gestures, no camera moves of its own).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Config = ReplicatedStorage:WaitForChild("Config")
local PetsConfig = require(Config:WaitForChild("PetsConfig") :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig") :: ModuleScript) :: any
local LuckMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LuckMath") :: ModuleScript) :: any
local Client = (script.Parent :: Instance).Parent :: Instance
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose") :: ModuleScript) :: any
local WakeSets = require((script.Parent :: Instance):WaitForChild("WakeSets", 10) :: ModuleScript) :: any
local RevealUI = require(Client:WaitForChild("UI"):WaitForChild("RevealUI") :: ModuleScript) :: any
local RevealBeats = require((script.Parent :: Instance):WaitForChild("RevealBeats", 10) :: ModuleScript) :: any
local RescueCages = require((script.Parent :: Instance):WaitForChild("RescueCages", 10) :: ModuleScript) :: any
local RescueUI = require(Client:WaitForChild("UI"):WaitForChild("RescueUI") :: ModuleScript) :: any
local SizeBeat = require((script.Parent :: Instance):WaitForChild("SizeBeat", 10) :: ModuleScript) :: any
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any

local M = {}

local rad, sin, cos, exp, clamp, PI = math.rad, math.sin, math.cos, math.exp, math.clamp, math.pi
local UP, BLACK, WHITE = Vector3.yAxis, Color3.new(0, 0, 0), Color3.new(1, 1, 1)
local GOLD = Color3.fromRGB(255, 205, 90)
local SIDE = rad(62) -- the two-shot and the pet shots look from this far round to the side
-- the eyes: seconds since they open -> lids (0 shut, 1 gone), blur, brightness. Two soft dips, never a flicker.
local LIDS = { { 0, 0 }, { 0.4, 0.3 }, { 0.65, 0.12 }, { 1.1, 0.62 }, { 1.25, 0.42 }, { 1.7, 1 }, { 1.86, 1 }, { 1.98, 0 }, { 2.04, 0 }, { 2.24, 1 } }
local BLUR = { { 0, 24 }, { 0.4, 20 }, { 0.65, 22 }, { 1.1, 10 }, { 1.7, 2 }, { 2, 0 } }
local TINT = { { 0, 0.15 }, { 0.65, 0.12 }, { 1.1, 0.06 }, { 1.7, 0 } }
local LIDS_CALM = { { 0, 0 }, { 1.2, 1 }, { 1.86, 1 }, { 1.98, 0 }, { 2.04, 0 }, { 2.24, 1 } }
local BLUR_CALM = { { 0, 16 }, { 1.5, 0 } }
local CUT = 2 -- the blink: under it the view goes from the player's eyes to the camera
local okIds, UIAssetIds = pcall(function()
	return require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UIAssetIds", 5) :: ModuleScript) :: any
end)
local function tex(name: string): string?
	return if okIds and type(UIAssetIds) == "table" then UIAssetIds[name] else nil
end

-- Day 23: the acting's poses (degrees; Neck / Waist Y + turns the head to the hero's left, X - tilts it down; RootDrop 0..1
-- lowers the hips). Added to BodyPose's table at run time, as Cine/Scenes adds the Wing Forge's, so BodyPose stays as it is.
do
	local function D(x: number, y: number?, z: number?): Vector3
		return Vector3.new(rad(x), rad(y or 0), rad(z or 0))
	end
	local P = BodyPose.POSES
	-- the fall: the stare at the empty bar, the gasp looking down, the glance down over the shoulder
	P.fallLookBar = { Waist = D(-6, 16), Neck = D(-14, 58, 8), LArm = D(25, 0, -62), RArm = D(30, 0, 58), LElbow = D(25), RElbow = D(30),
		LLeg = D(14, 0, -8), RLeg = D(-6, 0, 8), LKnee = D(-18), RKnee = D(-30) }
	P.fallLookDown = { Waist = D(-15), Neck = D(-40), LArm = D(110, 0, -60), RArm = D(120, 0, 55), LElbow = D(30), RElbow = D(25),
		LLeg = D(30, 0, -15), RLeg = D(-5, 0, 12), LKnee = D(-45), RKnee = D(-20) }
	P.fallGlance = { Waist = D(-6, 25), Neck = D(18, 72, -10), LArm = D(-25, 0, -70), RArm = D(95, 0, 40), LElbow = D(15), RElbow = D(35),
		LLeg = D(45, 0, -14), RLeg = D(30, 0, 16), LKnee = D(-35), RKnee = D(-55) }
	-- the choice: startled back from the rising bubbles, the point at a pick, set to go
	P.stepBack = { Root = D(6), Waist = D(12), Neck = D(10), LArm = D(40, 0, -12), RArm = D(40, 0, 12), LElbow = D(60), RElbow = D(60),
		LKnee = D(-12), RKnee = D(-12) }
	P.pointAt = { Root = D(-4), Waist = D(-6), Neck = D(-4), LArm = D(8, 0, -14), RArm = D(85, 0, 8), LElbow = D(18), RElbow = D(5),
		LKnee = D(-6), RKnee = D(-4) }
	P.ready = { Root = D(-6), RootDrop = Vector3.new(0.12, 0, 0), Waist = D(-8), Neck = D(-10), LArm = D(25, 0, -18), RArm = D(25, 0, 18),
		LElbow = D(45), RElbow = D(45), LLeg = D(15, 0, -6), RLeg = D(15, 0, 6), LKnee = D(-28), RKnee = D(-28) }
	-- the save: both hands up at the bubble, the hug, kneeling to set the pet down
	P.leapReach = { Root = D(-8), Waist = D(8), Neck = D(14), LArm = D(150, 0, -14), RArm = D(150, 0, 14), LElbow = D(8), RElbow = D(8),
		LLeg = D(-20, 0, -6), RLeg = D(10, 0, 6), LKnee = D(-35), RKnee = D(-60) }
	P.hug = { Root = D(4), Waist = D(-8), Neck = D(-18), LArm = D(70, 0, 25), RArm = D(70, 0, -25), LElbow = D(85), RElbow = D(85),
		LLeg = D(25, 0, -8), RLeg = D(10, 0, 8), LKnee = D(-40), RKnee = D(-25) }
	P.setDown = { Root = D(-10), RootDrop = Vector3.new(0.5, 0, 0), Waist = D(-25), Neck = D(-20), LArm = D(60, 0, -15), RArm = D(60, 0, 15),
		LElbow = D(30), RElbow = D(30), LLeg = D(-5, 0, -6), RLeg = D(75, 0, 6), LKnee = D(-100), RKnee = D(-95) }
	-- the runaway: the reach after it, then the hand drops
	P.reachAfter = { Root = D(-6), Waist = D(-8, -10), Neck = D(-8, -10), LArm = D(10, 0, -12), RArm = D(80, 0, 20), LElbow = D(20), RElbow = D(10),
		LLeg = D(-12, 0, -6), RLeg = D(22, 0, 6), LKnee = D(-8), RKnee = D(-22) }
	P.handDrop = { Root = D(2), Waist = D(-6), Neck = D(-22), LArm = D(2, 0, -6), RArm = D(6, 0, 6), LElbow = D(8), RElbow = D(10),
		LKnee = D(-5), RKnee = D(-5) }
end

-- spot = where it leans over the lying player, stand = where it greets them (set space); side = left or right of the rarest
export type Pet = { data: any, model: Model, ext: Vector3, len: number, side: number, spot: Vector3, stand: Vector3, rar: any }
export type Env = {
	state: any, pvc: any, stage: any, camera: any, fc: any, ui: (string, ...any) -> (), direct: boolean, reduced: boolean,
	from: Vector3, spot: CFrame, band: () -> (number, number), mark: (string) -> (),
	wait: (seconds: number, stop: any?) -> boolean, -- false = another reveal has taken over
	hold: number, skipped: () -> boolean, clearSkip: () -> (), light: (rarity: any?, seconds: number) -> (),
	-- Day 20 (Fly & Save Pets): result = the rescue offer's result once the server has sent it (nil until then); choose
	-- sends the pick (slots as strings); buy opens the Save All 3 purchase; auto = QA / AutoSkip picks by itself
	result: (runId: string) -> any?, choose: (runId: string, slots: { string }) -> (), buy: () -> (), auto: () -> boolean,
}

local function smooth(x: number): number
	x = clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function outCubic(x: number): number
	return 1 - (1 - clamp(x, 0, 1)) ^ 3
end
local function outBack(x: number): number -- a little past the goal and back
	x = clamp(x, 0, 1) - 1
	return 1 + 2 * x * x * x + x * x
end
local function track(keys: { { number } }, t: number): number
	local a = keys[1]
	for _, b in keys do
		if t < b[1] then
			return a[2] + (b[2] - a[2]) * smooth((t - a[1]) / (b[1] - a[1]))
		end
		a = b
	end
	return a[2]
end
-- studs fallen after t seconds: toward 60 a second, 128 at 3 s
local function fallen(t: number): number
	return 60 * (t - 0.9 * (1 - exp(-t / 0.9)))
end
-- the body in the fall: from the stall's 35 degrees back to flat on the back, with a wobble; half a turn, no somersaults.
-- Day 23: it turns on from yaw0, the stall's own heading (it swung round to the world's -Z before)
local function tumble(t: number, calm: boolean, yaw0: number): CFrame
	if calm then
		return CFrame.Angles(0, yaw0, 0) * CFrame.Angles(rad(90), 0, rad(5) * sin(t * 1.3))
	end
	local back = rad(35 + 55 * smooth((t - 0.35) / 0.95))
	local roll = rad(15) * sin(t * 2.3) * exp(-t * 0.5) + rad(8) * sin(t * 3.8)
	return CFrame.Angles(0, yaw0 + rad(20) * t, 0) * CFrame.Angles(back + rad(6) * sin(t * 5.1), 0, roll)
end

function M.New(env: Env): any
	local cfg = PetsConfig.Wake
	local State, calm, set = env.state, env.reduced, env.spot
	-- Day 23: Studio QA seam (tools/save_shots.py): QATap "skip" is the player's skip inside this scene, on the client's own
	-- clock (the reveal's skip is a tap anywhere now, which the plugin cannot send in time)
	local qaSkipped = false
	if RunService:IsStudio() then
		local skipped, clearSkip = env.skipped, env.clearSkip
		env.skipped = function(): boolean
			return qaSkipped or skipped()
		end
		env.clearSkip = function()
			qaSkipped = false
			clearSkip()
		end
	end
	local toWorld = set:VectorToWorldSpace(Vector3.zAxis)
	local char = Players.LocalPlayer.Character :: Model
	local root = char:FindFirstChild("HumanoidRootPart") :: BasePart
	local hum = char:FindFirstChildOfClass("Humanoid")
	local rig = BodyPose.Bind(char)
	local standY = (if hum and hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2) + root.Size.Y / 2
	local W: any = { Yaw = math.atan2(toWorld.X, toWorld.Z), Reach = 4, Tall = 5, Pets = 0, Focus = set * Vector3.new(0, 2.5, 1), Phase = "fall",
		R0 = root.CFrame.Rotation, Fog = Color3.fromRGB(225, 235, 250) }
	local pets: { Pet } = {} -- rarest first
	local t, total = 0, 0
	local pos = env.from
	local turn, turnFrom, turnTo, turnT, turnDur = 0, 0, 0, 1, 1 -- radians the body has turned since it lay down
	local zoneId = 1
	local dead = false
	-- Day 23: the fall's own frame, the stall's heading; off() is an offset in it (the fall's shots were made for yaw 0)
	local r0 = W.R0.LookVector * Vector3.new(1, 0, 1)
	local yaw0 = if r0.Magnitude > 0.1 then math.atan2(-r0.X, -r0.Z) else 0
	local fallRot = CFrame.Angles(0, yaw0, 0)
	local function off(x: number, y: number, z: number): Vector3
		return fallRot * Vector3.new(x, y, z)
	end
	local bodyCF = root.CFrame -- the body this frame (Step)
	-- Day 23: the gaze. gazeFn() = the set-space point the head turns to (nil: none); leanGoal 0..1 leans the body in;
	-- gY, gP, gL = the eased head yaw, pitch and lean; nodAt, glanceAt = when the nod and the glance down began (total)
	local gazeFn: (() -> Vector3?)? = nil
	local leanGoal, gY, gP, gL = 0, 0, 0, 0
	local nodAt, glanceAt = -math.huge, -math.huge
	-- Day 23 (rescue-save): the freed pet in the player's arms (Step carries it with the body); from = where it left its bubble
	local carry: { p: Pet, at: number, from: CFrame }? = nil

	local function sfx(key: string, opts: any?)
		State.PlaySfx(key, opts)
	end
	local function at(x: number, y: number, z: number): Vector3
		return set * Vector3.new(x, y, z)
	end

	-- cues: things that happen once, when the phase's clock passes their time --------------------------------------------
	local cues: { { any } } = {}
	local function run(list: { { any } }, from: number)
		cues = {}
		for _, c in list do
			if c[1] >= from then
				table.insert(cues, c)
			end
		end
		table.sort(cues, function(a, b)
			return a[1] < b[1]
		end)
	end

	local function cue(when: number, fn: () -> ()) -- Day 23: one more cue on the running list
		table.insert(cues, { when, fn })
		table.sort(cues, function(a, b)
			return a[1] < b[1]
		end)
	end

	-- the body ------------------------------------------------------------------------------------------------------------
	local from: any, cur: any, goal: any = {}, table.clone(BodyPose.Get("fallGasp", rig)), BodyPose.Get("fallGasp", rig)
	local pT, pDur, pEase = 1, 1, smooth
	local add: any = {}
	local function pose(name: string, seconds: number, ease: ((number) -> number)?)
		from, goal = table.clone(cur), BodyPose.Get(name, rig)
		pT, pDur, pEase = 0, seconds, if calm then smooth else ease or smooth
	end
	local function turnTowards(a: number, seconds: number)
		turnFrom, turnTo, turnT, turnDur = turn, a, 0, seconds
	end
	-- Day 22 (owner: "where is the saving aspect?"): the save's leaps. standAt = where the body stands (set space, on the
	-- grass); hop() throws it there in an arc over `secs` of the phase clock, `h` studs high at the top
	local standAt = Vector3.zero
	local hopFrom, hopTo, hopAt, hopDur, hopH = Vector3.zero, Vector3.zero, -1, 1, 0
	local function hop(to: Vector3, secs: number, h: number)
		hopFrom, hopTo, hopAt, hopDur, hopH = standAt, to, t, secs, h
		standAt = to
	end
	local function faceDir(dx: number, dz: number, secs: number) -- turn the shortest way to face (dx, dz), set space
		local want = math.atan2(-dx, -dz) - PI
		turnTowards(turn + ((want - turn + PI) % (2 * PI) - PI), secs)
	end
	-- Day 23: a held pet goes onto the grass in front of the player (a skip mid-hug, the end)
	local function dropCarry()
		local c = carry
		carry = nil
		if c then
			local spot = set:PointToObjectSpace((bodyCF * CFrame.new(0, 0, -(0.9 + 0.5 * c.p.len))).Position)
			env.pvc.MoveRevealPet(c.p.model, set * CFrame.lookAt(Vector3.new(spot.X, 0, spot.Z), Vector3.new(standAt.X, 0, standAt.Z + 0.01)), false)
		end
	end
	-- Day 23: the right hand on screen (0..1), for CALL THEM BACK beside it
	local function handAt(): Vector2?
		local cam = workspace.CurrentCamera
		local hand = char:FindFirstChild("RightHand") or char:FindFirstChild("Right Arm")
		if not (cam and hand and hand:IsA("BasePart")) then
			return nil
		end
		local q, on = cam:WorldToViewportPoint(hand.Position)
		local vp = cam.ViewportSize
		if not on or vp.X <= 0 then
			return nil
		end
		local top, bottom = env.band()
		local lo = math.max(0.45, top + 0.1)
		return Vector2.new(clamp(q.X / vp.X + 0.12, 0.6, 0.86), clamp(q.Y / vp.Y, lo, math.max(lo, bottom - 0.1)))
	end
	local shakeAt, strokeAt, waveAt = math.huge, math.huge, math.huge
	-- the small moving layers on top of the pose: flailing, streaming limbs, breath, weight, the groggy head, the hand
	local function layers()
		table.clear(add)
		local R = rad(1)
		if W.Phase == "fall" then
			if calm then
				return
			end
			if t < 1.3 then
				local k = if t < 0.35 then 0.5 * smooth(t / 0.35) else 1 - 0.75 * (t - 0.35) / 0.95
				local a, l, kn = sin(2 * PI * 2.2 * t), sin(2 * PI * 1.8 * t), sin(2 * PI * 1.8 * t + PI / 2)
				add.LArm = Vector3.new(55 * a, 0, 15 * sin(2 * PI * 1.4 * t)) * R * k
				add.RArm = Vector3.new(-55 * a, 0, -15 * sin(2 * PI * 1.4 * t + 1)) * R * k
				add.LLeg, add.RLeg = Vector3.new(-35 * l * R * k, 0, 0), Vector3.new(35 * l * R * k, 0, 0)
				add.LKnee, add.RKnee = Vector3.new(-15 * (1 + kn) * R * k, 0, 0), Vector3.new(-15 * (1 - kn) * R * k, 0, 0)
				add.Neck = Vector3.new(10 * sin(2 * PI * 1.1 * t), 20 * sin(2 * PI * 0.7 * t), 0) * R * k
				add.Waist = Vector3.new(8 * sin(2 * PI * 1.3 * t) * R * k, 0, 0)
			else
				for i, l in { "LArm", "RArm", "LLeg", "RLeg" } do
					add[l] = Vector3.new(4 * sin(9 * t + i * 1.7), 0, 2 * sin(7 * t + i)) * R
				end
			end
		elseif goal == BodyPose.Get("lie", rig) then
			add.Waist = Vector3.new(1.5 * R * sin(2 * PI * 0.25 * total), 0, 0)
		elseif not calm then
			add.Waist = Vector3.new(1.2 * R * sin(2 * PI * 0.3 * total), 0, 0)
			add.Root = Vector3.new(0, 0, 1.2 * R * sin(2 * PI * 0.17 * total))
			local s = total - shakeAt
			if s >= 0 and s < 0.36 then
				add.Neck = Vector3.new(0, rad(24) * sin(s / 0.36 * 2 * PI) * (1 - s / 0.5), 0)
			end
			if total > strokeAt then
				add.RElbow = Vector3.new(10 * R * sin(2 * PI * 3 * (total - strokeAt)), 0, 0)
			elseif total > waveAt then
				add.RElbow = Vector3.new(18 * R * sin(2 * PI * 3 * (total - waveAt)), 0, 0)
			end
			-- Day 23: the head turns to what the player watches and the body leans in; the nod; the glance down at the rope
			if gY ~= 0 or gP ~= 0 or gL ~= 0 then
				add.Neck = (add.Neck or Vector3.zero) + Vector3.new(gP - rad(8) * gL, 0.7 * gY, 0)
				add.Waist = (add.Waist or Vector3.zero) + Vector3.new(-rad(9) * gL, 0.3 * gY, 0)
				add.Root = (add.Root or Vector3.zero) + Vector3.new(-rad(5) * gL, 0, 0)
			end
			local nd, gd = total - nodAt, total - glanceAt
			if nd >= 0 and nd < 0.3 then
				add.Neck = (add.Neck or Vector3.zero) + Vector3.new(-rad(22) * sin(PI * nd / 0.3), 0, 0)
			end
			if gd >= 0 and gd < 0.8 then
				add.Neck = (add.Neck or Vector3.zero) + Vector3.new(-rad(30) * sin(PI * gd / 0.8), 0, 0)
			end
		end
	end
	local function headPos(): Vector3
		local h = char:FindFirstChild("Head")
		return if h and h:IsA("BasePart") then h.Position else at(0, 1, -2)
	end

	local hidden: { BasePart } = {}
	local function seen(on: boolean) -- through the player's own eyes the body is not drawn
		table.clear(hidden)
		for _, d in char:GetDescendants() do
			if d:IsA("BasePart") then
				if on then
					d.LocalTransparencyModifier = 0
				else
					table.insert(hidden, d)
				end
			end
		end
	end

	-- the camera ----------------------------------------------------------------------------------------------------------
	-- view() -> (CFrame, fov) is this shot; a new shot eases over from the last picture, carried along with the fall
	local view: (() -> (CFrame, number))? = nil
	local vFrom: CFrame?, vFov, vT, vDur = nil, 70, 1, 1
	local last: CFrame?, lastFov = nil, 70
	local function anchor(): Vector3
		return if W.Phase == "fall" then pos else Vector3.zero
	end
	local function look(fn: () -> (CFrame, number), seconds: number)
		view = fn
		vFrom = if seconds > 0 and last then last - anchor() else nil
		vFov, vT, vDur = lastFov, 0, math.max(seconds, 0.01)
	end
	local function drive(): (CFrame, number)
		local cf, fov = (view :: any)()
		if vFrom and vT < vDur then
			local u = smooth(vT / vDur)
			cf = (vFrom + anchor()):Lerp(cf, u)
			fov = vFov + (fov - vFov) * u
		end
		last, lastFov = cf, fov
		return cf, fov
	end
	-- a shot that fits a box (its middle c, its width and height, in set space) between the top bar and the pet's card,
	-- seen from `yaw` round it and `up` radians above
	local function fit(c: Vector3, w: number, h: number, yaw: number, up: number, fov: number): CFrame
		local cam = workspace.CurrentCamera
		local vp = if cam then cam.ViewportSize else Vector2.new(16, 9)
		local aspect = if vp.Y > 0 then vp.X / vp.Y else 16 / 9
		local top, bottom = env.band()
		local tall = 2 * math.tan(rad(fov) / 2)
		local d = math.max(h / ((bottom - top) * 0.86), w / (0.8 * aspect)) / tall + w * 0.25
		local dir = Vector3.new(sin(yaw) * cos(up), sin(up), cos(yaw) * cos(up))
		local cf = CFrame.lookAt(c + dir * d, c)
		cf += cf.UpVector * (((top + bottom) / 2 - 0.5) * tall * d) -- the box sits in the middle of the free band
		if cf.Position.Y < 0.8 then
			cf += UP * (0.8 - cf.Position.Y)
		end
		return set * cf
	end
	local blur: BlurEffect? = nil
	local tint: ColorCorrectionEffect? = nil
	local dof: DepthOfFieldEffect? = nil
	local function effects(on: boolean) -- on the Camera: only this player sees them
		for _, e in { blur or false, tint or false, dof or false } :: { any } do
			if e then
				e:Destroy()
			end
		end
		blur, tint, dof = nil, nil, nil
		local cam = workspace.CurrentCamera
		if on and cam then
			local b, c, d = Instance.new("BlurEffect"), Instance.new("ColorCorrectionEffect"), Instance.new("DepthOfFieldEffect")
			b.Name, c.Name, d.Name = "WakeBlur", "WakeTint", "WakeDoF"
			b.Size, d.Enabled = 0, false
			b.Parent, c.Parent, d.Parent = cam, cam, cam
			blur, tint, dof = b, c, d
		end
	end

	-- the fall ------------------------------------------------------------------------------------------------------------
	-- Day 22 (owner: "remove the whole target thing and make it something better"): nothing waits under the fall any
	-- more (Day 13's star gate read as a bullseye). The body dives through the section's own sky: long speed streaks rush
	-- up past it, section bits whip by (petals in the sky sections, stars out in space), soft wisps give depth, and just
	-- before the black a white "whoomp" flash with the thud. The emitters ride under the body (follow), so the rush never
	-- runs out.
	local deck: { { m: BasePart, off: Vector3, spin: number, follow: boolean? } } = {}
	local deckFolder: Folder? = nil
	local function buildDeck()
		local cols = (ZonesConfig.List[zoneId] or ZonesConfig.List[1]).Colors
		local accent: Color3 = cols.Accent
		local space = zoneId >= 4
		local folder = Instance.new("Folder")
		folder.Name = "WakeDive"
		local function emitterAt(y: number, size: number): Part
			local p = Instance.new("Part")
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
			p.Size, p.Transparency = Vector3.new(size, 0.2, size), 1
			local off = Vector3.new(0, y, 0)
			p.CFrame = CFrame.new(env.from + off)
			p.Parent = folder
			table.insert(deck, { m = p, off = off, spin = 0, follow = true })
			return p
		end
		local function emit(host: Part, image: string?, o: any)
			if not image then
				return
			end
			local e = Instance.new("ParticleEmitter")
			e.Texture, e.LightEmission, e.LightInfluence = image, o.Light or 0.6, 0
			e.Color = o.Color
			e.Size = o.Size
			e.Transparency = o.Alpha
			e.Lifetime, e.Speed = o.Life, o.Speed
			e.Rotation, e.RotSpeed = o.Rot or NumberRange.new(0), o.RotSpeed or NumberRange.new(0)
			e.Orientation = o.Orient or Enum.ParticleOrientation.FacingCamera
			if o.Squash then
				e.Squash = o.Squash
			end
			e.EmissionDirection, e.Rate = Enum.NormalId.Top, if calm then o.Rate * 0.25 else o.Rate
			e.Parent = host
		end
		local low = emitterAt(-46, 70)
		-- the rush: thin streaks stretched along their flight
		emit(low, tex("vfx_speedline") or tex("vfx_streak"), { Color = ColorSequence.new(WHITE, accent:Lerp(WHITE, 0.6)), Light = 0.8,
			Size = NumberSequence.new(0.9), Alpha = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.35), NumberSequenceKeypoint.new(1, 1) }),
			Life = NumberRange.new(0.45, 0.7), Speed = NumberRange.new(110, 160), Orient = Enum.ParticleOrientation.VelocityParallel,
			Squash = NumberSequence.new(-2.2), Rate = 140 })
		-- the section's bits tumbling by
		emit(low, if space then tex("vfx_star4") else (tex("vfx_petal") or tex("vfx_feather")), {
			Color = if space then ColorSequence.new(WHITE, accent:Lerp(WHITE, 0.4)) else ColorSequence.new(cols.Accent:Lerp(WHITE, 0.5), WHITE),
			Light = if space then 1 else 0.2, Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.9), NumberSequenceKeypoint.new(1, 0.5) }),
			Alpha = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.1, 0), NumberSequenceKeypoint.new(1, 0.4) }),
			Life = NumberRange.new(0.9, 1.4), Speed = NumberRange.new(45, 80), Rot = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-260, 260), Rate = 45 })
		-- soft wisps (sky) or nebula puffs (space) for depth, big and rare
		emit(emitterAt(-60, 90), if space then tex("vfx_nebula") else tex("vfx_wisp"), { Color = ColorSequence.new(if space then accent:Lerp(BLACK, 0.2) else WHITE), Light = 0.3,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 9), NumberSequenceKeypoint.new(1, 18) }),
			Alpha = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.7), NumberSequenceKeypoint.new(1, 1) }),
			Life = NumberRange.new(1, 1.5), Speed = NumberRange.new(70, 100), Rot = NumberRange.new(0, 360), Rate = 5 })
		folder.Parent = workspace
		deckFolder = folder
	end

	local function shotSide(): (CFrame, number) -- beside the stall point: the body drops through the picture
		return CFrame.lookAt(env.from + off(14, 2.5, -4), env.from:Lerp(pos, 0.8)), 66
	end
	-- Day 23 (fall-dive beat 1): a quick cut to three-quarters in front of the face, close, the empty bar beside it
	local function shotBar(): (CFrame, number)
		local y = yaw0 + rad(20) * t
		local f, r = Vector3.new(-sin(y), 0, -cos(y)), Vector3.new(cos(y), 0, -sin(y)) -- the body's front and right, flat
		local h = pos + UP * 0.9
		return CFrame.lookAt(h + (f * cos(rad(35)) - r * sin(rad(35))) * 7.5 + UP * 0.6, h - r * 0.9), 60
	end
	-- Day 23 (beat 2): up over the front, looking down past the body at the clouds it falls into
	local function shotGasp(): (CFrame, number)
		return CFrame.lookAt(pos + off(1.2, 8.5, -4.5), pos + off(0, -2, 0.5)), 72
	end
	-- Day 23 (beat 3, "low 3/4, falling with the body"): from the feet, just over the body as it lies back, so the wings
	-- (on its back, under it) stay out of the picture; the body's own heading, which turns 20 degrees a second
	local function shotUnder(): (CFrame, number)
		local fr = CFrame.Angles(0, yaw0 + rad(20) * t, 0)
		local w = if calm then 0 else sin(t * 2) * 0.4
		return CFrame.lookAt(pos + fr * Vector3.new(3.2 + w, 1.2, -7.5), pos + fr * Vector3.new(0, 1.8, 1)), 70 + 8 * smooth((t - 0.75) / 0.75)
	end
	-- Day 23 (beat 4): half a turn round the falling body from where the dive's camera stands, rising over it, as it
	-- glances down
	local ORBIT = 1.5
	local function shotOrbit(): (CFrame, number)
		local u = smooth((t - ORBIT) / 0.8)
		local fr = CFrame.Angles(0, yaw0 + rad(20) * t, 0)
		local a = math.atan2(-7.5, 3.2) + PI * u
		return CFrame.lookAt(pos + fr * Vector3.new(8.2 * cos(a), 1.2 + 2.6 * u, 8.2 * sin(a)), pos + UP * 0.6), 74 - 4 * u
	end
	local function shotClose(): (CFrame, number) -- in on the face
		local h = headPos()
		local feet = (pos - h) * Vector3.new(1, 0, 1)
		feet = if feet.Magnitude > 0.1 then feet.Unit else -Vector3.zAxis
		return CFrame.lookAt(h + UP * 3.4 + feet * 2.6, h + UP * 0.2), 70
	end

	-- Day 23 (fall-dive beat 1): the empty wing-tip bar the player stares at, beside them on screen (the HUD's own bar faded
	-- at the stall), flashing red; its own ScreenGui, gone with the gasp
	local barGui: ScreenGui? = nil
	local barTrack: Frame? = nil
	local function fallBar(on: boolean)
		if barGui then
			barGui:Destroy()
			barGui, barTrack = nil, nil
		end
		if not on then
			return
		end
		local g = Instance.new("ScreenGui")
		g.Name, g.ResetOnSpawn, g.DisplayOrder = "WakeFallBar", false, 51
		g.ScreenInsets = Enum.ScreenInsets.None -- the whole viewport, as WorldToViewportPoint counts it
		local bar = UITheme.progressBar(g, { Name = "Track", Vertical = true, Kind = "Red", Corner = 0.5, Stroke = 0.16, ZIndex = 2,
			Size = UDim2.fromScale(0.035, 0.2), TrackColor = Color3.fromRGB(46, 20, 28) })
		UITheme.aspect(bar.Frame, 0.18)
		bar.Set(0.05)
		g.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
		barGui, barTrack = g, bar.Frame
	end
	-- Day 23 (beat 6): the whoomp's ring, a pale shock spreading over the white
	local function whoompRing()
		local img = tex("vfx_ring")
		if calm or not img then
			return
		end
		local g = Instance.new("ScreenGui")
		g.Name, g.ResetOnSpawn, g.DisplayOrder = "WakeWhoomp", false, 51
		g.ScreenInsets = Enum.ScreenInsets.None
		local r = Instance.new("ImageLabel")
		r.Name, r.BackgroundTransparency, r.Image = "Ring", 1, img
		r.ImageColor3 = Color3.fromRGB(170, 200, 245)
		r.AnchorPoint, r.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.6)
		r.SizeConstraint = Enum.SizeConstraint.RelativeYY -- round on every screen
		r.Size = UDim2.fromScale(0.2, 0.2)
		r.Parent = g
		g.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
		TweenService:Create(r, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1.2, 1.2), ImageTransparency = 1 }):Play()
		task.delay(0.35, function()
			g:Destroy()
		end)
	end

	-- Day 23 (owner's storyboard fall-dive): the beats after FlightClient's stall. 0 the empty bar, 0.3 a gasp and three weak
	-- flaps, 0.75 the dive, 1.5 half a turn round the body, 2.3 eyes shut, 2.7 the whoomp, 2.95 black (whole at 3.3)
	local END = cfg.Fall + cfg.Fade
	local WHOOMP, DARK = END - 0.6, END - 0.35
	local whiteOff = false -- a skip before the whoomp goes straight to black
	local FALL: { { any } } = {
		{ 0, function()
			sfx("DiveWhoosh")
			env.mark("fallBar")
			fallBar(true)
			if calm then
				pose("fallReach", 0.4)
			else
				pose("fallLookBar", 0.12, outCubic)
				look(shotBar, 0) -- a cut from the stall's chase camera
			end
		end },
		{ 0.3, function()
			env.mark("fallGasp")
			sfx("BreathIn", { Volume = 0.6, Pitch = 1.15 })
			if calm then -- one steady view beside the falling body
				look(function()
					return CFrame.lookAt(pos + off(11, 3, 2), pos), 70
				end, 0.7)
			else
				pose("fallLookDown", 0.18, outCubic)
				look(shotGasp, 0.3)
			end
		end },
		{ 0.62, function()
			fallBar(false)
		end },
		{ 0.75, function()
			env.mark("fallDive")
			State.WakePose = nil -- the wings give up: the air folds them back (WingMotion's freefall)
			pose("fallReach", 0.35)
			if not calm then
				look(shotUnder, 0) -- a cut: low beside the body, falling with it
			end
		end },
		{ ORBIT, function()
			env.mark("fallCircle")
			if not calm then
				pose("fallGlance", 0.3)
				look(shotOrbit, 0)
			end
		end },
		{ 1.9, function()
			sfx("Heartbeat", { Volume = 0.3 })
		end },
		{ 2.3, function()
			env.mark("fallBrace")
			pose("fallBrace", 0.35, outCubic)
			if not calm then
				look(shotClose, 0.35)
			end
		end },
		{ 2.4, function()
			sfx("Heartbeat", { Volume = 0.35 })
		end },
		{ WHOOMP, function()
			env.mark("fallWhoomp")
			sfx("BodyThud", { Volume = 0.5, Pitch = 0.7 })
			whoompRing()
		end },
		{ DARK, function()
			env.mark("fallBlack")
		end },
	}
	if not calm then
		for _, when in { 0.33, 0.47, 0.61 } do -- the wings try three weak flaps, and fail
			table.insert(FALL, { when, function()
				State.WakePose, State.TrainFlapAt, State.TrainAmp = "train", os.clock(), 0.4
				sfx("WingFlap", { Volume = 0.2, Pitch = 1.15 })
			end })
		end
	end

	-- the pets ------------------------------------------------------------------------------------------------------------
	local function feetOf(p: Pet): Vector3
		return p.model:GetPivot().Position
	end
	local function headOf(p: Pet): Vector3
		return feetOf(p) + UP * (0.8 * p.ext.Y)
	end
	-- walks a pet somewhere in at most `most` seconds; face = the point it turns to at the end, back = walking backwards
	local function go(p: Pet, to: Vector3, most: number, face: Vector3, back: boolean?)
		local dur = env.pvc.RevealWalkTo(p.model, to, 1, face, back)
		if dur > most then
			env.pvc.RevealWalkTo(p.model, to, dur / most, face, back)
		end
	end
	-- places for the pets in an arc round c, the rarest in the middle; gap = studs from c to a pet's front. Leaning in they
	-- stand left and right of it by turns; standing they all go on the far side, so nobody hides the rarest from the camera
	local function leanOf(p: Pet): number -- degrees a pet bows over the player: the tall ones bow deeper
		local h = 0.8 * p.ext.Y
		return if h < 1.6 then 15 elseif h > 7 then 38 else 28
	end
	local function arc(c: Vector3, gap: number, lean: boolean)
		local edge = { [-1] = 0, [1] = 0 }
		for i, p in pets do
			-- a bowing pet stands back by as much as its head comes forward, or the player would look at it from inside
			local d = gap + 0.5 * p.len + (if lean then 0.8 * p.ext.Y * sin(rad(leanOf(p))) else 0)
			local half = math.asin(clamp((0.5 * p.ext.X + 0.35) / d, 0, 0.95))
			local a = 0
			if i == 1 then
				edge[-1], edge[1] = half, half
				if lean and #pets == 1 then
					a = rad(14) -- a single pet leans in from a little to the side
				end
			else
				local side = if lean then p.side else 1
				local most = if lean then rad(105) else rad(150)
				a = edge[side] + half
				if a > most then -- no room left in the ring: it looks in over the others
					a, d = most * i / #pets, d + 4
				else
					edge[side] = a + half
				end
				a *= side
			end
			local place = c + Vector3.new(-sin(a), 0, -cos(a)) * d
			if lean then
				p.spot = place
			else
				p.stand = place
			end
		end
	end
	-- places: set-space spots to start from (the rescue's cages), facing the player; without them they walk in from far ahead
	local function spawnPets(list: { any }, places: { Vector3 }?)
		if not (env.pvc and type(env.pvc.SpawnAerialPet) == "function") then
			return
		end
		for i, data in list do
			local away = at(0, 0, -40 - 12 * i)
			local from = if places and places[i] then CFrame.lookAt(set * places[i], at(0, 0, 0)) else CFrame.lookAt(away, at(0, 0, -20))
			local ok, m = pcall(env.pvc.SpawnAerialPet, data, from, 0, { Walk = true, GroundY = set.Y, MinSpan = 3.6 })
			if ok and m then
				local _, ext = m:GetBoundingBox()
				table.insert(pets, { data = data, model = m, ext = ext, len = math.max(ext.X, ext.Z), side = if i % 2 == 0 then -1 else 1,
					spot = Vector3.zero, stand = Vector3.zero, rar = PetsConfig.Rarities[data.Rarity] or PetsConfig.Rarities.Common })
			else
				warn("[WakeReveal] pet did not spawn: " .. tostring(m))
			end
		end
	end
	local function greetSound(p: Pet, volume: number?)
		sfx("PetGreet", { Volume = volume or 0.35, Pitch = clamp(1.5 - 0.07 * p.ext.Y, 0.75, 1.4) })
	end

	-- the shots of the wake-up ----------------------------------------------------------------------------------------------
	local eye = Vector3.new(0, 1.2, -2) -- the lying player's eyes; measured once the body lies there
	-- Day 20 (Fly & Save Pets): the rescue offer's cages (RescueCages), what the waking eyes turn to (set space) and the
	-- depth of field's focus while the player chooses
	local cages: any = nil
	local cageAim: Vector3? = nil
	local focusAt: Vector3? = nil
	local cagePlaces: { Vector3 } = {} -- kept past the cages, for a call-back
	local qaSend: (() -> ())? = nil -- the choice's SAVE, for the Studio QA seam (W.QATap)
	local noticed = 0 -- 0..1: the eyes turn to the rarest pet
	local eyeFov = 70
	local function shotEyes(): (CFrame, number)
		local dir = Vector3.new(0, cos(rad(12)), sin(rad(12)))
		local p = pets[1]
		if p then
			dir = dir:Lerp((set:PointToObjectSpace(headOf(p)) - eye).Unit, 0.5 + 0.22 * smooth(noticed)).Unit
		elseif cageAim then -- the cages beyond the head
			dir = dir:Lerp((cageAim - eye).Unit, 0.55).Unit
		end
		-- +Z is up, though the pets stand behind the lying head: so their faces are upright, below the odds
		local cf = CFrame.lookAt(eye, eye + dir, Vector3.zAxis)
		if not calm then
			cf *= CFrame.Angles(rad(1.4) * sin(t * 1.9), rad(1.1) * sin(t * 1.3 + 1), rad(1.6) * sin(t * 1.1))
		end
		return set * cf, eyeFov
	end
	local function shotWide(): (CFrame, number) -- the player and everybody round them
		local w, h, z = 4, 5.5, 0
		for _, p in pets do
			w = math.max(w, math.abs(p.spot.X) + 0.5 * p.len)
			h = math.max(h, p.ext.Y + 0.5)
			z = math.min(z, p.spot.Z)
		end
		return fit(Vector3.new(0, h * 0.45, z * 0.35), 2 * w, h, rad(26), rad(17), 50), 50
	end
	-- from a standing pet toward its camera, as radians round it: the rarest from the side, with the player in the picture;
	-- the others almost from the front, from where the player stands (who is not drawn then)
	local function yawOf(p: Pet): number
		return if p == pets[1] then SIDE else math.atan2(-p.stand.X, -p.stand.Z) + rad(18)
	end
	local function camDirOf(p: Pet): Vector3
		return set:VectorToWorldSpace(Vector3.new(sin(yawOf(p)), 0, cos(yawOf(p))))
	end
	local function shotTwo(): (CFrame, number) -- the player and the rarest pet, from the side
		local p = pets[1]
		if not p then
			return fit(Vector3.new(0, 3, 0), 8, 7, rad(25), rad(8), 45), 45
		end
		local d = p.stand.Magnitude + 0.5 * p.len
		local h = math.max(6.5, p.ext.Y + 0.5)
		return fit(Vector3.new(0, h * 0.5, -d * 0.42), d + 3.5, h, SIDE, rad(9), 45), 45
	end
	-- Day 23: a vertical field of view that holds the horizontal one at +-49 degrees on any screen shape, so a shot with
	-- the player at one edge keeps them in the picture on 16:9, 20:9 and ultrawide alike
	local function wideFov(): number
		local cam = workspace.CurrentCamera
		local vp = if cam then cam.ViewportSize else Vector2.new(16, 9)
		local aspect = if vp.Y > 0 then vp.X / vp.Y else 16 / 9
		return math.clamp(2 * math.deg(math.atan(math.tan(rad(49)) / aspect)), 40, 80)
	end
	-- Day 23: the torso's heading in set space (0 = facing the cages, -Z; turned left = positive), for the shots that ride
	-- with the body so the wing nearest the camera keeps out of the picture whichever way the player turns
	local function torsoYaw(): number
		local tor = (char:FindFirstChild("UpperTorso") or root) :: BasePart
		local l = set:VectorToObjectSpace(tor.CFrame.LookVector)
		return math.atan2(-l.X, -l.Z)
	end
	-- Day 23 (owner's storyboard rescue-choice): over the player's right shoulder from beyond the right wing's tip (nearer
	-- in, behind or above, the open wings covered the bubbles: qa/save_beats/ots_*.png), turning with the torso (a camera
	-- that stood still met the wing as the player turned to a bubble): the player's head and a wing at the left, the
	-- bubbles across the rest, panning as the player turns; it pushes in a little as the player leans in. In Studio the
	-- attribute QA_OTS = "x,y,z,fov,turn,wings" moves it (x, y, z from the standing head in studs, turn in degrees to the
	-- left, then a WingMotion mode for the wings).
	local function shotOTS(): (CFrame, number)
		local x, y, z, fov, turnDeg = 7, 1.5, 4, wideFov(), 0
		if RunService:IsStudio() then
			local qa = Players.LocalPlayer:GetAttribute("QA_OTS")
			if type(qa) == "string" then
				local v = string.split(qa, ",")
				x, y, z = tonumber(v[1]) or x, tonumber(v[2]) or y, tonumber(v[3]) or z
				fov, turnDeg = tonumber(v[4]) or fov, tonumber(v[5]) or turnDeg
				if v[6] and v[6] ~= "" then
					State.WakePose = v[6]
				end
			end
		end
		local head = Vector3.new(standAt.X, standY + 1.6, standAt.Z)
		local rot = CFrame.Angles(0, torsoYaw(), 0)
		local aim = head + rot * ((cageAim or Vector3.new(0, 3, -14)) - head)
		local cf = CFrame.lookAt(head + rot * Vector3.new(x, y, z), aim) * CFrame.Angles(0, rad(turnDeg), 0)
		return set * (cf + cf.LookVector * (0.8 * gL)), fov
	end
	-- Day 21: SizeBeat's shot of a big pet growing out of its cage (place, set space): close while it is small, pulled
	-- back as it grows (SizeBeat.Grown), from the player's side
	local function shotGrow(p: Pet, place: Vector3): () -> (CFrame, number)
		local yaw = math.atan2(-place.X, -place.Z) + rad(12)
		return function()
			local f = SizeBeat.Grown()
			return fit(place + UP * (0.5 * p.ext.Y * f), (p.len * 1.15 + 1) * f + 1.5, (p.ext.Y * 1.15 + 0.6) * f + 1, yaw, rad(10), 45), 45
		end
	end
	local orbit = 0
	local function shotPet(p: Pet): () -> (CFrame, number)
		return function()
			local c = set:PointToObjectSpace(feetOf(p)) + UP * (0.5 * p.ext.Y)
			return fit(c, p.len * 1.15, p.ext.Y * 1.15 + 0.6, yawOf(p) + orbit, rad(7), 45), 45
		end
	end
	-- Day 17 (owner: "higher rarity pets should have a unique cutscene"): the pet's shot moved by its RevealBeats keys,
	-- `at` = when its odds land (the keys count from there)
	local function shotBeat(p: Pet, beat: any, at: number): () -> (CFrame, number)
		return function()
			local yaw, up, zoom, fov, roll, lift = RevealBeats.Cam(beat, t - at, calm)
			local c = set:PointToObjectSpace(feetOf(p)) + UP * ((0.5 + lift) * p.ext.Y)
			local cf = fit(c, p.len * 1.15 * zoom, (p.ext.Y * 1.15 + 0.6) * zoom, yawOf(p) + rad(yaw), rad(up), fov)
			return cf * CFrame.Angles(0, 0, rad(roll)), fov
		end
	end
	local function kitOf(p: Pet): any -- what a RevealBeats set piece needs from the scene
		local def = PetsConfig.ById[p.data.SpeciesId]
		local cols = if def then def.Colors else nil
		return { model = p.model, feet = feetOf(p), toCam = camDirOf(p), tall = p.ext.Y, len = p.len, calm = calm,
			P = if cols then cols.Primary else p.rar.Color, S = if cols then cols.Secondary else WHITE,
			A = if cols then cols.Accent else p.rar.Color, R = p.rar.Color, stage = env.stage, sfx = sfx, ui = env.ui, pvc = env.pvc }
	end
	-- Day 17: the rarest pet's moment starts when its odds land (setAt, the wake phase's clock) and lasts afterSet;
	-- beat = its RevealBeats set piece (Mythic and up), nil for the setPiece below
	local greeted = CUT + cfg.Rise + cfg.Greet -- the player stands and has greeted it
	local setAt, afterSet, landedAt = greeted, 0, 0
	local beat: any = nil

	-- what the rarest pet's rarity brings, at the end of the greeting
	local function setPiece(p: Pet, seconds: number)
		local feet = feetOf(p)
		local c = feet + UP * (0.5 * p.ext.Y)
		local col = p.rar.Color
		if p.rar.Tier == 1 then
			pcall(env.pvc.PlayRevealBurst, c + UP, "Common")
			return
		end
		local camDir = camDirOf(p)
		env.pvc.RevealArrive(p.model, camDir, seconds + 0.6)
		local st, reveal = env.stage, p.rar.Reveal
		if not st then
			return
		end
		if p.rar.Tier >= 3 then
			st.Dust(feet + UP * 0.3, WHITE, 18, 7)
		end
		st.Shockwave(feet + UP * 0.35, col, 12 + 2 * math.min(p.rar.Tier, 7), 0.6) -- Day 17: tiers past 7 keep the old Secret size
		local behind = c - camDir * (4 + p.len * 0.6)
		if reveal == "GoldBeam" then
			st.GoldRays(c, -camDir)
			st.GoldPillar(c, -camDir)
			task.delay(math.max(1, seconds - 0.8), function()
				if not dead then
					st.FadeBeams(0.6)
				end
			end)
		elseif reveal == "DarkOrbit" then
			st.RuneRing(feet + UP * 0.3, math.max(5, p.len * 0.8))
			st.Lanterns(c, math.max(5, p.len * 0.9))
			st.Nova(behind, 18, col)
		elseif reveal == "Blackout" then
			st.StarBurst(c, 10 + p.len)
			st.Nova(behind, 22, col)
			st.GodRays(c, -camDir, col, seconds)
		end
	end

	local function wakeCues(petsOnly: boolean?): { { any } }
		local p = pets[1]
		local list: { { any } } = {}
		local function put(when: number, fn: () -> ())
			table.insert(list, { when, fn })
		end
		if not petsOnly then -- Day 20: the rescue's reveal comes to a player who already stands
			put(0, function()
				sfx("WakeChime")
				env.mark("open")
			end)
			put(CUT, function() -- the blink: out of the player's head
				seen(true)
				look(function(): (CFrame, number) -- a few steps closer than the wide shot, drifting out to it
					local cf, fov = shotWide()
					return cf + cf.LookVector * (if calm then 0 else 5 * (1 - outCubic((t - CUT) / 1.2))), fov
				end, 0)
				env.mark("wide")
				if dof then
					dof.Enabled = true
				end
				pose("headUp", 0.3, outCubic)
				for _, q in pets do
					env.pvc.SetRevealPose(q.model, "perk", 0.3)
					if calm then
						go(q, set * q.stand, 0.3, at(0, 0, 0))
					else
						local away = (q.spot - eye) * Vector3.new(1, 0, 1)
						go(q, set * (q.spot + away.Unit * 1.2), 0.5, at(0, 0, 0), true)
					end
				end
			end)
			put(2.12, function()
				pose("sitUp", 0.68)
			end)
			put(2.8, function()
				shakeAt = total
			end)
			put(3, function()
				pose("lookBack", 0.22)
			end)
			put(3.22, function()
				pose("kneel", 0.3)
				turnTowards(PI, 0.75)
				look(shotTwo, 1.1)
				for _, q in pets do
					env.pvc.SetRevealPose(q.model, "stand", 0.3)
					if not calm then
						go(q, set * q.stand, 0.8, at(0, 0, 0))
					end
				end
			end)
			put(3.52, function()
				pose("stand", 0.4, outBack)
			end)
			put(3.72, function() -- the wings shake the dust off
				State.WakePose = "shake"
				sfx("WingFlap", { Volume = 0.25 })
			end)
			put(3.9, function()
				env.mark("stand")
			end)
			put(4.2, function()
				State.WakePose = "idle"
			end)
		end
		if not p then
			return list
		end
		local reveal, tier = p.rar.Reveal, p.rar.Tier
		if reveal == "GoldBeam" and env.stage then
			put(0.3, function()
				env.stage.GodRays(headOf(p), set:VectorToWorldSpace(-Vector3.zAxis), GOLD, 2)
			end)
		end
		-- Day 13 (owner: "reveal the rng slower ... a slow ramp up similar to a exponential"): the "1 in N" climbs for
		-- RevealUI.OddsSeconds with a tick on each power of ten, rising in pitch; the cards come once it has landed and held.
		-- Day 17 (owner: "it should take 5 seconds minimum, modifiers and rarity make it scale up"): the climb is 5 to 11 s
		-- now, so the rarest pet's moment waits for it to land (setAt) and the cards still hold 1.95 s or more after it;
		-- from Mythic up its RevealBeats set piece builds over the climb's last seconds and peaks as the number lands
		local oneIn = tonumber(p.data.OneIn)
		local climb = if oneIn and not p.data.Guaranteed then RevealUI.OddsSeconds(oneIn, p.data) else 0.9
		local landed = 0.7 + climb
		local cardsAt = math.max(2.85, landed + 0.8)
		beat = RevealBeats.For(p.data)
		local build = if beat then beat.Build or 0 else 0
		setAt = math.max(landed, greeted + build)
		afterSet = math.max(cfg.Extra[tier] or 0, cardsAt + 1.95 - setAt)
		landedAt = landed
		put(0.7, function()
			env.ui("ShowOdds", p.data, 0.8, climb)
			env.mark("odds")
		end)
		local shown = if oneIn then LuckMath.ShownOneIn(oneIn, p.data) else 1
		if oneIn and shown >= 10 and not p.data.Guaranteed then
			local digits = math.log10(shown) -- the climb counts up the shown N
			for k = 1, math.floor(digits) do
				put(0.7 + climb * (k / digits) ^ (1 / RevealUI.OddsCurve), function()
					sfx("TimingTick", { Pitch = 1.1 + 0.12 * k, Volume = 0.28 })
				end)
			end
		end
		put(1.1, function()
			sfx(if reveal == "GoldBeam" then "RevealLegendary" elseif reveal == "DarkOrbit" then "RevealMythic" elseif reveal == "Blackout" then "RevealSecret" else "RevealPop",
				if tier == 4 then { Pitch = 0.9 } else nil)
			env.pvc.SetRevealPose(p.model, "hop")
		end)
		put(1.3, function()
			noticed = 0.01
		end)
		put(1.45, function()
			greetSound(p)
			for i = 2, #pets do
				env.pvc.SetRevealPose(pets[i].model, "hop")
			end
		end)
		if p.rar.Reveal == "Blackout" then -- Day 17: Cosmic, Supreme and Secret (was Tier 7, Secret alone)
			put(landed, function() -- the Secret steps out of its shadow as its odds land
				env.pvc.SetRevealSilhouette(p.model, false)
				env.ui("Flash", p.rar.Color, 0.3)
			end)
		end
		if #pets > 1 then -- Day 16: one pet keeps its odds over its card, as Snipe's "LUCKY! 1 in 31" does (Settle hides them)
			put(cardsAt - 0.25, function()
				env.ui("HideOdds", 0.25)
			end)
		end
		put(cardsAt, function() -- Day 13 (owner: "have the pets be revealed in parallel"): every pet's card at once
			local list = {}
			for _, q in pets do
				table.insert(list, q.data)
			end
			env.ui("ShowPets", list)
			sfx("RevealPop", { Volume = 0.4 })
			env.mark("pet1")
		end)
		put(3.95, function()
			if 0.8 * p.ext.Y > 5.5 then
				pose("greetHigh", 0.25, outCubic)
				waveAt = total + 0.2
			else
				pose("greetLow", 0.25, outCubic)
				strokeAt = total + 0.2
				env.pvc.SetRevealPose(p.model, "nuzzle", 0.25)
			end
			greetSound(p)
		end)
		for i = 2, #pets do
			put(4.05 + 0.2 * (i - 2), function()
				env.pvc.SetRevealPose(pets[i].model, "hop")
				greetSound(pets[i], 0.2)
			end)
		end
		put(4.7, function()
			strokeAt, waveAt = math.huge, math.huge
			pose("stand", 0.25)
			env.pvc.SetRevealPose(p.model, "stand", 0.3)
		end)
		-- Day 17: while the number climbs on after the greeting the camera closes in on the pet; a beat's own camera takes
		-- over for its build
		local pushEnd = setAt - build
		if pushEnd - greeted > 0.6 then
			put(greeted, function()
				look(shotPet(p), pushEnd - greeted)
			end)
		end
		if beat then
			put(pushEnd, function()
				look(shotBeat(p, beat, setAt), if calm then 1.2 else 0.8)
			end)
			for _, c in RevealBeats.Cues(beat, setAt, function()
				return kitOf(p)
			end) do
				table.insert(list, c)
			end
		end
		return list
	end

	-- every frame, before the character and the camera are drawn -----------------------------------------------------------
	local lidsAt, veil, veilGoal, veilRate = 1, 0, 0, 0
	-- covers the screen (or uncovers it, a = 0) over `seconds`
	function W.Cover(a: number, seconds: number)
		veilGoal, veilRate = a, if seconds > 0 then 1 / seconds else 1e6 -- not math.huge: 0 * huge is not a number
	end

	function W.Step(dt: number)
		if dead then
			return
		end
		t += dt
		total += dt
		vT += dt
		while cues[1] and cues[1][1] <= t do
			local c = table.remove(cues, 1) :: any
			c[2]()
		end
		pT = math.min(pDur, pT + dt)
		BodyPose.Mix(from, goal, pEase(pT / pDur), cur)
		-- Day 23: the head eases toward what the player watches (gazeFn) and the body toward its lean (leanGoal)
		local gk = math.min(1, dt * 7)
		local gt = if gazeFn and not calm and W.Phase ~= "fall" then gazeFn() else nil
		if gt then
			local d = gt - Vector3.new(standAt.X, standY + 1.6, standAt.Z)
			local yaw = (math.atan2(-d.X, -d.Z) - (turn - PI) + PI) % (2 * PI) - PI
			gY += (clamp(yaw, -1.1, 1.1) - gY) * gk
			gP += (clamp(math.atan2(d.Y, Vector3.new(d.X, 0, d.Z).Magnitude), -0.45, 0.45) - gP) * gk
		else
			gY, gP = gY * (1 - gk), gP * (1 - gk)
		end
		gL += ((if gt then leanGoal else 0) - gL) * math.min(1, dt * 5)
		layers()
		local cf: CFrame
		if W.Phase == "fall" then
			pos = env.from - UP * fallen(math.min(t, cfg.Fall + 1)) -- late data: hang in the dark, never fall out of the world
			cf = CFrame.new(pos) * tumble(t, calm, yaw0)
			if t < 0.3 then
				cf = (W.R0 + pos):Lerp(cf, smooth(t / 0.3)) -- on from the stall's own turn
			end
			-- Day 23: the wind thins to a hiss as the eyes shut, and stops under the whoomp
			local hiss = if calm then 0 else smooth((t - 2.3) / 0.15)
			sfx("FallWind", { Volume = 0.5 * smooth(t / 0.4) * (1 - 0.75 * hiss) * (1 - smooth((t - WHOOMP) / 0.3)),
				Pitch = 0.9 + 0.35 * clamp(t / 1.2, 0, 1) + 0.4 * hiss })
			-- Day 23 (fall-dive beats 5 to 7): the iris closes with the eyes, then the white whoomp, then black (Day 22's haze
			-- of the section's fog is gone)
			if not calm and t >= 2.3 then
				local lids = 1 - 0.65 * smooth((t - 2.3) / 0.4)
				if lids ~= lidsAt then
					lidsAt = lids
					env.ui("Lids", lids)
				end
			end
			local white = if whiteOff then 0 else smooth((t - WHOOMP) / 0.06) * (if calm then 0.6 else 0.85)
			local u = smooth((t - DARK) / (END - DARK))
			veil = white + (1 - white) * u
			env.ui("Veil", veil, WHITE:Lerp(BLACK, u))
			for _, d in deck do
				d.m.CFrame = if d.follow then CFrame.new(pos + d.off) else CFrame.new(env.from + d.off + UP * (8 * t)) * CFrame.Angles(0, d.spin * dt, 0) * d.m.CFrame.Rotation
			end
			if barTrack then -- the empty bar rides beside the body on the camera's right, flashing
				local cam = workspace.CurrentCamera
				if cam then
					local q, on = cam:WorldToViewportPoint(pos + UP * 1.1 + cam.CFrame.RightVector * 3.4)
					local vp = cam.ViewportSize
					barTrack.Visible = on and vp.X > 0
					if barTrack.Visible then
						barTrack.Position = UDim2.fromScale(q.X / vp.X, q.Y / vp.Y)
					end
				end
				local edge = barTrack:FindFirstChildOfClass("UIStroke")
				if edge then
					edge.Color = Color3.fromRGB(255, 70, 70):Lerp(WHITE, if calm then 0 else 0.5 + 0.5 * sin(t * 2 * PI * 5))
				end
			end
		else
			turnT = math.min(turnDur, turnT + dt)
			turn = turnFrom + (turnTo - turnFrom) * smooth(turnT / turnDur)
			local off = standAt
			if t >= hopAt and t < hopAt + hopDur then
				local u = (t - hopAt) / hopDur
				off = hopFrom:Lerp(hopTo, u) + UP * (hopH * 4 * u * (1 - u))
			end
			pos = at(off.X, standY + off.Y, off.Z)
			cf = set * CFrame.new(off.X, standY + off.Y, off.Z) * CFrame.Angles(0, PI + turn, 0)
			if veil ~= veilGoal then
				veil = if veil < veilGoal then math.min(veilGoal, veil + dt * veilRate) else math.max(veilGoal, veil - dt * veilRate)
				env.ui("Veil", veil, BLACK)
			end
		end
		bodyCF = cf
		if W.Phase == "wake" then
			if noticed > 0 then
				noticed = math.min(1, noticed + dt / 0.5)
			end
			local lids = track(if calm then LIDS_CALM else LIDS, t)
			if lids ~= lidsAt then
				lidsAt = lids
				env.ui("Lids", lids)
			end
			if blur and tint then
				blur.Size = track(if calm then BLUR_CALM else BLUR, t)
				tint.Brightness = if calm then 0 else track(TINT, t)
			end
		end
		if env.direct then
			root.CFrame = cf
			root.AssemblyLinearVelocity = Vector3.zero
		else
			env.fc.SetHold(cf)
		end
		for _, d in hidden do
			d.LocalTransparencyModifier = 1
		end
		if #pets > 0 then
			local h = headPos()
			for _, p in pets do
				env.pvc.SetRevealLook(p.model, if W.Phase == "end" or (carry and carry.p == p) then nil else h)
			end
			if carry then -- Day 23: the freed pet flies out of its bubble into the player's arms and is held there
				local p = carry.p
				local hold = bodyCF * CFrame.new(0, 0.5 - 0.5 * p.ext.Y, -(0.6 + 0.5 * p.len)) * CFrame.Angles(0, PI, 0)
				env.pvc.MoveRevealPet(p.model, carry.from:Lerp(hold, smooth((total - carry.at) / 0.22)), true)
			end
			env.pvc.StepReveal(dt)
		end
		if dof and dof.Enabled and last then
			local d = (last.Position - (if focusAt then set * focusAt else at(0, 2, -1))).Magnitude
			dof.FocusDistance, dof.InFocusRadius, dof.NearIntensity, dof.FarIntensity = d, 0.6 * d, 0.35, 0.2
		end
		local cam = workspace.CurrentCamera
		if W.Phase ~= "fall" and cam then -- props between the camera and whoever it looks at step out of the picture
			local seeing = { pos } -- Day 23: where the body is now (it leaps and walks in the rescue)
			for _, p in pets do
				table.insert(seeing, feetOf(p) + UP * (0.5 * p.ext.Y))
			end
			local eye = if W.Phase ~= "end" and last then last.Position else cam.CFrame.Position
			if cages then
				-- Day 23: a bubble in the way of the body or a freed pet fades too (not one in front of another bubble:
				-- the picked one would ghost before its pop)
				cages.Clear(eye, seeing, if vT < 0.1 then 1 else dt)
				for i, q in cages.Place do
					table.insert(seeing, set * (q + UP * (0.5 * cages.Tall[i])))
				end
			end
			WakeSets.Clear(eye, seeing, if vT < 0.1 then 1 else dt)
		end
		if cages then -- Day 23: nothing shows before the choice's Rise (Day 21's teasers at the blink's end are gone)
			cages.Step(dt)
		end
		WakeSets.Step(dt)
		RevealBeats.Step(dt)
		SizeBeat.Step(dt)
		if env.stage then
			env.stage.Step(dt, if W.Phase == "fall" then pos else at(0, 3, -4), if W.Phase == "fall" then 85 * clamp(t / 0.8, 0, 1) else 0)
		end
	end

	-- the joints: in PreSimulation, after the Animator's own write (in the render step the idle animation wins)
	function W.Pose()
		if not dead and rig then
			BodyPose.Apply(rig, cur, smooth(total / 0.2), add)
			if W.Phase ~= "fall" then
				BodyPose.Ground(rig)
			end
		end
	end

	-- the beats ---------------------------------------------------------------------------------------------------------
	-- payloadOf() = the run's data once it has come. Returns it when the summary may show, nil when another reveal took over.
	function W.Run(payloadOf: () -> any): any
		run(FALL, 0)
		if env.stage then
			env.stage.ClearBox(CFrame.new(env.from - UP * 70), Vector3.new(44, 150, 44))
		end
		if not env.wait(0.15, payloadOf) then -- the gate below is the section's own; the data is normally here already
			return nil
		end
		local payload = payloadOf()
		if payload then
			zoneId = clamp(math.floor(tonumber(payload.ZoneId) or 1), 1, #ZonesConfig.List)
			W.Fog = ZonesConfig.List[zoneId].Colors.Fog or W.Fog
			WakeSets.Prepare(zoneId)
		end
		buildDeck()
		if not env.wait(0.45) then
			return nil
		end
		env.ui("TapSkips", true)
		env.ui("SetSkipVisible", true)
		if not env.wait(cfg.Fall + cfg.Fade + 1, function()
			return t >= cfg.Fall + cfg.Fade or env.skipped()
		end) then
			return nil
		end
		env.ui("TapSkips", false)
		env.ui("SetSkipVisible", false)
		local cut = env.skipped()
		if cut then
			cues = {}
			whiteOff = t < WHOOMP -- Day 23: straight to the black (a whoomp already showing stays)
			fallBar(false)
			State.WakePose = nil
			t = math.max(t, DARK)
			if not env.wait(0.5, function()
				return veil >= 0.999
			end) then
				return nil
			end
		end

		-- black: the body is laid in its place and the pets lean in
		env.mark("black")
		env.clearSkip()
		if not cut then
			sfx("Heartbeat", { Volume = 0.45 })
		end
		while not payloadOf() do -- late data: the dark lasts as long as it has to
			if not env.wait(1.1, payloadOf) then
				return nil
			end
			sfx("Heartbeat", { Volume = 0.45 })
		end
		local t0 = os.clock()
		payload = payloadOf()
		zoneId = clamp(math.floor(tonumber(payload.ZoneId) or 1), 1, #ZonesConfig.List)
		local list: { any } = {}
		for _, p in if type(payload.RolledPets) == "table" then payload.RolledPets else {} do
			if type(p) == "table" and type(p.SpeciesId) == "string" then
				table.insert(list, p)
			end
		end
		local function tierOf(p: any): number
			return (PetsConfig.Rarities[p.Rarity] or PetsConfig.Rarities.Common).Tier
		end
		table.sort(list, function(a: any, b: any): boolean -- rarest first; among equals the longest odds first
			local ta, tb = tierOf(a), tierOf(b)
			if ta ~= tb then
				return ta > tb
			end
			return (tonumber(a.OneIn) or 0) > (tonumber(b.OneIn) or 0)
		end)
		if deckFolder then
			deckFolder:Destroy()
			deckFolder = nil
		end
		table.clear(deck)
		if env.stage then
			env.stage.Ground()
		end
		W.Phase, t, cues = "black", 0, {}
		veil, veilGoal, lidsAt = 1, 1, 0
		env.ui("Veil", 1, BLACK)
		env.ui("Lids", 0)
		State.WakePose, State.FallVel, State.TrainFlapAt, State.TrainAmp = "lie", nil, nil, nil
		fallBar(false)
		WakeSets.Show(zoneId, set, calm)
		pose("lie", 0.01)
		seen(false)
		spawnPets(list)
		W.Pets = #list
		-- Day 20 (owner: "Fly & Save Pets"): a rescue offer wakes the player to three trapped silhouettes instead
		local offer: any = payload.Offer
		if type(offer) ~= "table" or type(offer.Slots) ~= "table" or #offer.Slots == 0 or type(offer.RunId) ~= "string" then
			offer = nil
		end
		if offer then
			cages = RescueCages.New(set, offer.Slots, calm, sfx, env.pvc) -- Day 21: pvc builds the species' silhouettes
			cagePlaces = table.clone(cages.Place)
			local c = Vector3.zero
			for _, q in cages.Place do
				c += q
			end
			cageAim = c / #cages.Place + UP * 3
		end
		effects(true)
		local top = pets[1]
		local face = Vector3.new(eye.X, 0, eye.Z)
		arc(face, 1, true)
		arc(Vector3.zero, 2.6, false)
		local tallest = 0
		for _, p in pets do
			tallest = math.max(tallest, p.ext.Y)
			env.pvc.SetRevealPose(p.model, "lean", 0.05, leanOf(p))
			go(p, set * p.spot, 0.25, set * face)
		end
		eyeFov = if offer then 74 elseif tallest > 9 then 84 elseif #pets >= 3 then 78 else 70
		look(shotEyes, 0)
		local hold = if cut then 0.35 else cfg.Black
		if top then
			env.light(top.rar, 0.2)
			if top.rar.Reveal == "Blackout" then
				env.pvc.SetRevealSilhouette(top.model, true, top.rar.Color)
				env.ui("Teaser", "The void trembles...")
				hold += cfg.SecretBlack
			end
		end
		local function left(): number
			return math.max(0.3, hold - (os.clock() - t0))
		end
		if not env.wait(left() * 0.5) then
			return nil
		end
		if not cut then
			sfx("BreathIn")
		end
		sfx("FallWind", { Stop = true })
		if zoneId <= 2 then
			sfx("AmbienceHub", { Volume = 0.16 }) -- birds over the meadow and the cloud garden
		end
		if not env.wait(math.max(0.15, hold - (os.clock() - t0))) then
			return nil
		end
		local h = set:PointToObjectSpace(headPos())
		eye = Vector3.new(h.X, math.max(0.9, h.Y + 0.3), h.Z)
		env.ui("Teaser", nil)

		env.ui("PrepareCards", #pets) -- Day 13: the shots frame the pets above all the cards' rows
		-- the eyes open
		W.Phase, t = "wake", if cut then 1.1 else 0
		run(wakeCues(), t)
		if cut then
			env.mark("open")
			if top then -- Day 17: the number still climbs to its landing, so the set piece lands with it
				env.ui("ShowOdds", top.data, 0.25, math.max(0, landedAt - t))
				noticed = 0.01
			end
		end
		W.Cover(0, 0)
		env.ui("SetSkipVisible", true)
		local stop = setAt -- Day 17: the odds have landed (was the greeting's end, 4.8 s)
		if not env.wait(stop + 2, function()
			return t >= stop or env.skipped()
		end) then
			return nil
		end

		-- Day 20 (owner: "Fly & Save Pets"): the choice. The player stands (whatever a skip left) facing the three cages;
		-- hovering or tapping one peeks at its teaser, tapping picks it, SAVE sends the pick. The server answers with
		-- what all three were (its timeout answers if nobody picks): the saved cages shatter and their pets come to the
		-- player with the usual reveal, the others crumble and their pets run off.
		-- Day 23 (owner's storyboards rescue-choice and rescue-bar): over the player's shoulder now. The bubbles rise and the
		-- player steps back; the head turns to the hovered bubble and the body leans in (with nothing hovered it looks from
		-- one to the next); a pick points at it; the save is a nod and a crouch. The bar comes up on its own beat.
		if offer then
			env.ui("SetSkipVisible", false)
			env.clearSkip()
			cues = {}
			W.Phase, t = "rescue", 0
			seen(true) -- Day 23: the body is in the picture (Day 20 to 22 the choice was through the player's eyes)
			lidsAt = 1
			env.ui("Lids", 1)
			if blur then
				blur.Size = 0
			end
			if tint then
				tint.Brightness = 0
			end
			State.WakePose = "idle"
			strokeAt, waveAt = math.huge, math.huge
			pose("stand", 0.3)
			turnTowards(PI, 0.3)
			focusAt = cageAim
			if dof then
				dof.Enabled = true
			end
			look(shotOTS, if calm then 0.8 else 0.45)
			env.mark("choice")
			cages.Rise() -- beat 1: the bubbles grow out of the air, one after another
			if not calm then -- startled, a step back
				hop(Vector3.new(0, 0, 0.5), 0.3, 0.3)
				pose("stepBack", 0.15, outCubic)
				cue(0.45, function()
					pose("stand", 0.35)
				end)
			end
			local maxPicks = math.clamp(math.floor(tonumber(offer.MaxPicks) or 1), 1, #cages.Place)
			local picks: { number } = {}
			local sent, sentAt, pointing = false, -1, 0
			local hoverSlot: number?, lookSlot: number? = nil, nil
			gazeFn = function(): Vector3? -- beats 2 and 3: the hovered bubble, else the picked one, else each in turn
				local c = cages
				if not c then
					return nil
				end
				local slot = hoverSlot or lookSlot or (1 + math.floor(total / 1.3) % #c.Place)
				local q = c.Place[slot]
				return if q then Vector3.new(q.X, c.Mid[slot] or 3, q.Z) else nil
			end
			leanGoal = 0
			cages.OnHover = function(i: number?)
				hoverSlot = i
				leanGoal = if i then 1 else 0
				if i then
					env.mark("choiceHover")
				end
			end
			local function send()
				if sent or #picks == 0 then
					return
				end
				sent, sentAt = true, t
				local slots: { string } = {}
				for _, i in picks do
					table.insert(slots, tostring(i))
				end
				env.choose(offer.RunId, slots)
				RescueUI.Hide()
				-- beat 4: a nod and a crouch to go; the chosen bubble flares with a ding
				env.mark("choiceSend")
				nodAt = total
				if cages then
					for _, i in picks do
						cages.Flare(i)
					end
				end
				sfx("RingChime", { Volume = 0.4, Pitch = 1.35 })
				if not calm then
					cue(t + 0.12, function()
						pose("ready", 0.15, outCubic)
					end)
				end
			end
			qaSend = send
			cages.OnTap = function(i: number)
				if sent then
					return
				end
				local k = table.find(picks, i)
				if k then
					table.remove(picks, k)
					cages.SetPicked(i, false)
				else
					if #picks >= maxPicks then
						cages.SetPicked(table.remove(picks, 1) :: number, false)
					end
					table.insert(picks, i)
					cages.SetPicked(i, true)
					lookSlot = i
					env.mark("choicePick")
					if not calm then -- beat 3: it points at the bubble, half turned to it, then lowers the arm
						pointing += 1
						local mine = pointing
						local q = cages.Place[i] - standAt
						pose("pointAt", 0.18, outCubic)
						turnTowards(PI + 0.5 * math.atan2(-q.X, -q.Z), 0.25)
						cue(t + 0.6, function()
							if pointing == mine and not sent then
								pose("stand", 0.3)
								turnTowards(PI, 0.4)
							end
						end)
					end
				end
				RescueUI.SetPicked(#picks)
				sfx("PickupChime", { Volume = 0.3 })
			end
			cages.OnDouble = function(i: number) -- Day 22: a double click or tap saves that one at once
				if sent then
					return
				end
				if not table.find(picks, i) then
					cages.OnTap(i)
				end
				send()
			end
			local life = tonumber(offer.Expires) or 30
			local deadline = (tonumber(payload.OfferAt) or os.clock()) + life
			cue(0.35, function() -- the bar slides up once the bubbles stand (rescue-bar beat 1)
				if not sent then
					RescueUI.Show({ MaxPicks = maxPicks, SaveAll = offer.SaveAllOffered == true, Tutorial = offer.Tutorial == true,
						Deadline = deadline, OnSave = send, OnSaveAll = env.buy, Sfx = sfx, Calm = calm })
					env.mark("choiceBar")
				end
			end)
			local glanceIn = deadline - 3 - os.clock()
			if glanceIn > 1 then -- rescue-bar beat 3: in the last seconds the player glances down at the burning rope
				cue(glanceIn, function()
					if not sent then
						glanceAt = total
					end
				end)
			end
			if env.auto() then -- QA: the first cage, after a look (captures, and time for a test receipt)
				task.delay(8, function()
					if not sent and not dead and cages and cages.OnTap then -- not once a Save All 3 has answered
						cages.OnTap(1)
						send()
					end
				end)
			end
			local result: any = nil
			if not env.wait(life + 10, function()
				result = env.result(offer.RunId)
				return result ~= nil
			end) then
				return nil
			end
			if sent and not calm and t < sentAt + 0.4 and not env.wait(sentAt + 0.4 - t) then -- the nod gets its beat
				return nil
			end
			local resultAt = os.clock()
			RescueUI.Hide()
			cages.OnTap, cages.OnDouble, cages.OnHover = nil, nil, nil
			cages.EndChoice()
			gazeFn = nil

			-- what they were
			local saved: { any } = {}
			local gone: { any } = {}
			for i, d in (if type(result) == "table" and type(result.Pets) == "table" then result.Pets else {}) :: { any } do
				if type(d) == "table" and type(d.SpeciesId) == "string" and cages.Place[i] then
					table.insert(if d.Saved then saved else gone, { slot = i, data = d })
				end
			end
			local function rarOf(d: any): any
				return PetsConfig.Rarities[d.Rarity] or PetsConfig.Rarities.Common
			end
			local function rarer(a: any, b: any): boolean -- rarest first, as a landing's pets
				local ta, tb = rarOf(a.data).Tier, rarOf(b.data).Tier
				if ta ~= tb then
					return ta > tb
				end
				return (tonumber(a.data.OneIn) or 0) > (tonumber(b.data.OneIn) or 0)
			end
			table.sort(saved, rarer)
			table.sort(gone, rarer) -- Day 23: the player reaches after the rarest runaway
			local savedList: { any } = {}
			local places: { Vector3 } = {}
			for k, q in saved do
				savedList[k], places[k] = q.data, cages.Place[q.slot]
			end
			spawnPets(savedList, places)
			W.Pets = #pets
			-- Day 22: the freed pets stay hidden inside their bubbles until the pop
			local hiddenPets: { [Instance]: any } = {}
			for _, q in pets do
				for _, d in q.model:GetDescendants() do
					if d:IsA("BasePart") or d:IsA("Decal") then
						hiddenPets[d] = d.LocalTransparencyModifier
						d.LocalTransparencyModifier = 1
					elseif d:IsA("ParticleEmitter") or d:IsA("Beam") or d:IsA("Trail") or d:IsA("Light") then
						hiddenPets[d] = d.Enabled
						d.Enabled = false
					end
				end
			end
			local function showPets() -- the pop; Day 23: also after a skip that came before it (they stayed hidden)
				for d, v in hiddenPets do
					if d.Parent then
						if d:IsA("BasePart") or d:IsA("Decal") then
							(d :: any).LocalTransparencyModifier = v
						else
							(d :: any).Enabled = v
						end
					end
				end
				table.clear(hiddenPets)
			end
			-- Day 21 (owner: "a reveal animation for larger pets, similar to the throw food for animals"): the biggest saved
			-- pet of Large or more grows out of its broken cage in pumps (SizeBeat)
			local big: number, grow: any = 0, nil
			for k, q in pets do
				local g = SizeBeat.For(q.data, calm)
				if g and (not grow or g.Rank > grow.Rank) then
					big, grow = k, g
				end
			end

			-- Day 22 (owner: "where is the saving aspect?"): the save. Day 23 (owner's storyboard rescue-save): a cut to the
			-- side; the player crouches, leaps with one big flap, dents the bubble with their fingertips and pops it (every
			-- saved bubble pops with it), catches the freed pet in a hug in mid-air, comes down with it, sets it on the
			-- grass, and "SAVED!" pops over it. A pet too big to hold, or one that grows (SizeBeat), stays where its bubble
			-- was. Reduced motion: no leap, just the pop and the label.
			local CROUCH, LEAP, REACH, POP, CATCH, SETD, SAID, SAVE = 0.15, 0.35, 0.8, 0.95, 1.2, 1.55, 1.75, 2.05
			if calm then
				POP, SAID, SAVE = 0.25, 0.45, 0.6
			end
			if #saved == 0 then
				POP, SAVE = 0, 0
			end
			local list2: { { any } } = {}
			local slot1 = if saved[1] then saved[1].slot else 1
			local flat = cages.Place[slot1] * Vector3.new(1, 0, 1)
			local mid = cages.Mid[slot1] or 3.85
			local half = (cages.Tall[slot1] or 7.25) - mid -- the bubble's radius
			local from0 = standAt
			local dir = (flat - from0) * Vector3.new(1, 0, 1)
			dir = if dir.Magnitude > 0.1 then dir.Unit else -Vector3.zAxis
			local air = flat - dir * (half + 1.2) + UP * math.max(0.4, mid - standY - 0.2) -- in front of the bubble, mid-air
			local landing = flat - dir * (half + 2.4)
			local p1 = pets[1]
			local hugP: Pet? = if p1 and not calm and not grow and p1.ext.Y <= 4.6 and p1.len <= 5 then p1 else nil
			local setSpot = if hugP then landing + dir * (0.9 + 0.5 * hugP.len) else flat
			-- the shot: side on to the leap from the outer side (a side bubble's own side; the middle one's neighbour fades,
			-- cages.Clear), panning with the leap, in on the catch, then the two of them on the grass
			local yawS = (if flat.X < -0.5 then -1 else 1) * rad(78)
			local c0 = (Vector3.new(from0.X, standY, from0.Z) + Vector3.new(flat.X, mid, flat.Z)) / 2
			local w0, h0 = (flat - from0).Magnitude + 2 * half + 4, math.max(7, mid + half + 1.5)
			local c2 = (landing + setSpot) / 2 + UP * 2.6
			local w2 = (setSpot - landing).Magnitude + 5 + (if hugP then hugP.len else 2)
			local h2 = math.max(6.5, (if hugP then hugP.ext.Y else 0) + 4)
			local function shotSave(): (CFrame, number)
				local b = set:PointToObjectSpace(bodyCF.Position)
				local u1 = if calm then 0 else smooth((t - LEAP) / 0.45) * 0.35
				local uH = if calm or not hugP then 0 else smooth((t - POP) / 0.4) -- in on the body holding the pet
				local uT = if calm then 0 else smooth((t - (if hugP then SETD else CATCH)) / 0.4) -- the two on the grass
				local wH, hH = 7 + (if hugP then hugP.len else 0), 7
				local w = w0 + (wH - w0) * uH
				local h = h0 + (hH - h0) * uH
				local k = if calm or t < POP then 0 else math.max(0, 1 - (t - POP) / 0.32) -- the pop's shake
				local cf = fit(c0:Lerp(b, u1):Lerp(b + UP * 0.3, uH):Lerp(c2, uT), w + (w2 - w) * uT, h + (h2 - h) * uT, yawS, rad(10), 48)
				return cf * CFrame.new(sin(t * 71) * 0.18 * k, cos(t * 63) * 0.18 * k, 0), 48 - 6 * k * k
			end
			if #saved > 0 then
				look(shotSave, if calm then 0.5 else 0) -- beat 1: a cut to the side, the eyes on the bubble
				if dof then
					dof.Enabled = false
				end
				faceDir(dir.X, dir.Z, 0.15)
				env.mark("saveEyes")
				if not calm then
					pose("ready", 0.12, outCubic)
					table.insert(list2, { CROUCH, function() -- beat 2: down, the wings cocked back
						env.mark("saveCrouch")
						pose("crouch", 0.15, outCubic)
						State.WakePose = "ride"
						sfx("WingFlap", { Volume = 0.15, Pitch = 0.8 })
					end })
					table.insert(list2, { LEAP, function() -- beat 3: the leap, with one big flap
						env.mark("saveLeap")
						hop(air, REACH - LEAP, 2)
						pose("leapReach", 0.2, outCubic)
						State.WakePose, State.TrainFlapAt, State.TrainAmp = "train", os.clock(), 1.4
						sfx("WingFlapBig", { Volume = 0.5 })
						sfx("DiveWhoosh", { Volume = 0.3, Pitch = 1.3 })
						if env.stage then
							env.stage.Dust(set * (from0 + UP * 0.3), WHITE, 10, 4)
						end
					end })
					table.insert(list2, { REACH, function() -- beat 4: the fingertips dent the bubble; a flap holds them up
						env.mark("saveReach")
						if cages then
							cages.Dent(slot1)
						end
						State.TrainFlapAt, State.TrainAmp = os.clock(), 0.7
					end })
				end
				table.insert(list2, { POP, function() -- beat 5: the pop
					env.mark("savePop")
					for _, q in saved do
						if cages then
							cages.Open(q.slot, true, rarOf(q.data).Color)
						end
					end
					showPets()
					if not calm then
						env.ui("Flash", rarOf(saved[1].data).Color, 0.22)
					end
					sfx("PickupChime", { Volume = 0.35, Pitch = 1 + 0.04 * (tonumber(rarOf(saved[1].data).Tier) or 1) })
					if hugP then -- out of its bubble, into the player's arms
						local feet = Vector3.new(flat.X, mid - 0.5 * hugP.ext.Y, flat.Z)
						carry = { p = hugP, at = total, from = set * CFrame.lookAt(feet, Vector3.new(from0.X, feet.Y, from0.Z)) }
						env.pvc.SetRevealPose(hugP.model, "perk", 0.1)
					end
				end })
				if not calm then
					table.insert(list2, { CATCH, function() -- beat 6: the hug, and down they come together
						env.mark("saveCatch")
						hop(landing, SETD - CATCH, 0.25)
						pose(if hugP then "hug" else "stand", 0.15, outCubic)
						State.WakePose = "hover"
						if hugP then
							greetSound(hugP, 0.35)
						end
					end })
					table.insert(list2, { SETD, function() -- beat 7: set down on the grass
						env.mark("saveSet")
						State.WakePose = "idle"
						if hugP then
							carry = nil
							pose("setDown", 0.2, outCubic)
							env.pvc.MoveRevealPet(hugP.model, set * CFrame.lookAt(setSpot, landing), false)
							env.pvc.SetRevealPose(hugP.model, "hop")
						else
							pose("stand", 0.25)
						end
					end })
					table.insert(list2, { SAVE - 0.15, function()
						pose("stand", 0.3)
						if hugP then
							env.pvc.SetRevealPose(hugP.model, "nuzzle", 0.25)
						end
					end })
				end
				table.insert(list2, { if grow then math.max(SAID, POP + grow.Secs) else SAID, function() -- "SAVED!" over the pet
					env.mark("saved")
					local q = hugP or pets[1]
					if q and cages and q.model.Parent then
						local _, ext = q.model:GetBoundingBox()
						cages.Saved(q.model, rarOf(saved[1].data).Color, ext.Y)
					end
				end })
				if grow then
					local q = pets[big]
					table.insert(list2, { POP, function()
						SizeBeat.Play(grow, { data = q.data, model = q.model, pvc = env.pvc, stage = env.stage, sfx = sfx, ui = env.ui, calm = calm })
						look(shotGrow(q, set:PointToObjectSpace(feetOf(q))), if calm then 0.6 else 0.35) -- where it came out of its cage
					end })
				end
			end

			-- Day 23 (owner's storyboard rescue-runaway): once the save is done the others' bubbles pop grey, their real
			-- odds come up over them, the player reaches after the rarest, it looks back once and runs, the hand drops, and
			-- CALL THEM BACK slides up beside the player's hand. Reduced Motion: the pops, the odds, the run, the button.
			local R = if #saved == 0 then 0.2 elseif grow then math.max(SAVE, POP + grow.Secs) else SAVE
			local ODDS, LOOKB, OFF, BACK, DONE = 0.35, 1.05, 1.85, 3.25, 3.45
			if calm then
				LOOKB, OFF, BACK, DONE = 0.8, 0.8, 1.4, 1.6
			end
			local callBack = offer.SaveAllOffered == true and offer.Tutorial ~= true and #gone > 0
			local callBackShown = false
			local function showCallBack(where: Vector2?)
				if callBackShown or not callBack or dead then
					return
				end
				callBackShown = true
				env.mark("callBack")
				-- the server takes a call-back for PetsConfig.Rescue.CallBack seconds after the result; the button ends a
				-- little before that
				local window = tonumber(PetsConfig.Rescue.CallBack) or 20
				RescueUI.ShowCallBack(math.max(3, window - 1.1 - (os.clock() - resultAt)), env.buy, where)
			end
			local runners: { any } = {}
			for k, g in gone do
				local d, slot = g.data, g.slot
				table.insert(list2, { R + 0.12 * (k - 1), function()
					if dead or not cages then
						return
					end
					if k == 1 then
						env.mark("runPop")
					end
					local shown = LuckMath.ShownOneIn(tonumber(d.OneIn) or 1, d)
					cages.Open(slot, false, rarOf(d).Color, "1 in " .. RescueCages.Commas(shown), ODDS, OFF + 0.7 - ODDS)
					local p0 = cages.Place[slot]
					local ok, m = pcall(env.pvc.SpawnAerialPet, d, CFrame.lookAt(set * p0, at(0, 0, 0)), 0, { Walk = true, GroundY = set.Y, MinSpan = 3.6 })
					if ok and m then
						local _, ext = m:GetBoundingBox()
						runners[k] = { m = m, ext = ext, p0 = p0 }
						cages.Follow(slot, m, ext.Y)
					end
				end })
			end
			local function shotRunWide(): (CFrame, number) -- the player and the bubbles that let their pets go
				local b = Vector3.zero
				for _, g in gone do
					b += cagePlaces[g.slot]
				end
				b /= math.max(1, #gone)
				local a = Vector3.new(standAt.X, 0, standAt.Z)
				return fit((a + b) / 2 + UP * 2.5, (b - a).Magnitude + 10, 7, rad(12), rad(12), 50), 50
			end
			-- over the player's shoulder at the pet looking back, from beyond that wing's tip on the open front of the lawn
			-- (nearer in, the wings filled the picture), turning with the torso as the choice's shot: the player at the
			-- edge, the pet in the middle
			local function shotRunLook(): (CFrame, number)
				local r = runners[1]
				local head = Vector3.new(standAt.X, standY + 1.6, standAt.Z)
				local q = if r and r.m.Parent then set:PointToObjectSpace(r.m:GetPivot().Position) + UP * (0.5 * r.ext.Y) else head - Vector3.zAxis * 10
				local f = CFrame.Angles(0, torsoYaw(), 0).LookVector
				local side = f:Cross(UP)
				side = if side.Z < 0 then -side else side
				return set * CFrame.lookAt(head + side * 7 - f * 4 + UP * 1.5, q), wideFov()
			end
			if #gone > 0 then
				table.insert(list2, { R, function() -- the head turns at the sound; the camera pulls out wide
					gazeFn = function(): Vector3?
						local r = runners[1]
						if r and r.m.Parent then
							return set:PointToObjectSpace(r.m:GetPivot().Position) + UP * (0.6 * r.ext.Y)
						end
						local q = cagePlaces[gone[1].slot]
						return if q then q + UP * 3 else nil
					end
					leanGoal = 0
					if not calm then
						look(shotRunWide, 0.35)
					end
				end })
				table.insert(list2, { R + ODDS, function() -- its real odds come up; the player reaches after it
					env.mark("runOdds")
					sfx("WakeChime", { Volume = 0.25, Pitch = 0.55 })
					if not calm then
						local q = cagePlaces[gone[1].slot] - standAt
						faceDir(q.X, q.Z, 0.4)
						pose("reachAfter", 0.3, outCubic)
						leanGoal = 0.6
					end
				end })
				table.insert(list2, { R + LOOKB, function() -- it looks back once, with a whimper
					env.mark("runLook")
					local r = runners[1]
					if r and r.m.Parent then
						env.pvc.SetRevealLook(r.m, headPos())
						sfx("PetGreet", { Volume = 0.22, Pitch = 0.7 })
						if not calm then
							look(shotRunLook, 0.3)
						end
					end
				end })
				table.insert(list2, { R + OFF, function() -- they run; the hand drops
					env.mark("runOff")
					for _, r in runners do
						if r.m.Parent then
							env.pvc.SetRevealLook(r.m, nil)
							local side = if r.p0.X < -0.5 then -1 elseif r.p0.X > 0.5 then 1 else (if math.random() < 0.5 then -1 else 1)
							local to = at(r.p0.X + side * 40, 0, r.p0.Z - 60)
							env.pvc.RevealWalkTo(r.m, to, 2.4, to + (to - set * r.p0).Unit * 10)
						end
					end
					if not calm then
						pose("handDrop", 1.2)
						leanGoal = 0
						look(shotRunWide, 0.4)
					end
				end })
				table.insert(list2, { R + BACK, function() -- CALL THEM BACK, beside the hand
					showCallBack(if calm then nil else handAt())
				end })
				table.insert(list2, { R + DONE, function()
					env.mark("runEnd")
					gazeFn = nil
				end })
			end
			if #saved == 0 and #gone > 0 then
				sfx("UIError", { Volume = 0.3 })
			end
			payload.RolledPets = savedList
			payload.NewIndexIds = if type(result) == "table" and type(result.NewIds) == "table" then result.NewIds else {}
			payload.Rescue = { RunId = offer.RunId, Gone = #gone, CallBack = callBack }
			arc(Vector3.zero, 2.6, false)
			local after = if #pets > 0 then wakeCues(true) else {}
			if not calm then
				table.insert(after, { 0, function() -- back to where the reveal frames the player
					if standAt.Magnitude > 0.05 then
						hop(Vector3.zero, 0.45, 0.7)
						State.WakePose = "hop"
					end
					turnTowards(PI, 0.4)
					pose("stand", 0.3)
				end })
				table.insert(after, { 0.45, function()
					State.WakePose = "idle"
				end })
			end
			table.insert(after, { 0.55, function()
				for _, q in pets do
					env.pvc.SetRevealPose(q.model, "stand", 0.3)
					go(q, set * q.stand, 1.4, at(0, 0, 0))
				end
				if #pets > 0 then -- the saved pets walk to the player: the side shot of the two, as after a wake
					look(shotTwo, if calm then 0.8 else 1.3)
				end
			end })
			table.insert(after, { 0.85, function()
				seen(true)
			end })
			table.insert(after, { 1.8, function()
				focusAt = nil
			end })
			-- the reveal waits for the save (and a big pet's growth) and the runaway
			local wait0 = if #gone > 0 then R + DONE elseif #saved > 0 then R else 0
			for _, c in after do
				c[1] += wait0
				table.insert(list2, c)
			end
			setAt += wait0
			hopAt = -1 -- the choice's step back does not play again on the new clock
			t = 0 -- the reveal's clock starts at the result
			run(list2, 0)
			top = pets[1]
			if not top then -- nothing saved (no answer, or the session lost its data): a short look at the empty cages
				setAt, afterSet = math.max(2.2, wait0 + 0.6), 0
			end
			stop = setAt
			env.ui("SetSkipVisible", true)
			if not env.wait(stop + 2, function()
				return t >= stop or env.skipped()
			end) then
				return nil
			end
			-- a skip mid-save: the body is back where it stood, a held pet on the grass, the freed pets seen, the button
			-- still offered
			dropCarry()
			standAt, hopAt = Vector3.zero, -1
			gazeFn, leanGoal = nil, 0
			showPets()
			State.WakePose, State.TrainFlapAt, State.TrainAmp = "idle", nil, nil
			showCallBack(nil)
		end

		-- the rarest pet's moment (Day 13: the others no longer get a look each; their cards came with its card)
		if top and not env.skipped() then
			local extra = cfg.Extra[top.rar.Tier] or 0
			if not beat then -- Day 17: a RevealBeats set piece has played from the cues since its build, on its own camera
				if extra > 0 then
					look(shotPet(top), 0.6)
				end
				setPiece(top, extra)
			end
			local e0 = t
			if not env.wait(afterSet, function()
				orbit = if calm or beat then 0 else rad(6) * (t - e0) -- a slow walk round it, away from the player's wings
				return env.skipped()
			end) then
				return nil
			end
		end
		env.mark("holdEnd")
		if env.hold > 0 and not env.wait(env.hold) then
			return nil
		end
		W.Settle()
		return payload
	end

	-- the end state, from wherever the scene was: standing, facing the camera, the rarest pet on one side of the player and
	-- the others on the other. W.Reach and W.Focus are for the summary's framing.
	function W.Settle()
		cues = {}
		dropCarry() -- Day 23
		gazeFn, leanGoal = nil, 0
		fallBar(false)
		if cages then
			cages.Destroy()
			cages, cageAim, focusAt = nil, nil, nil
		end
		RescueUI.Hide(true)
		W.Phase = "end"
		RevealBeats.Stop(0.5)
		SizeBeat.Stop() -- Day 21: a skip mid-growth shows the pet at its full size
		seen(true)
		effects(false)
		lidsAt = 1
		env.ui("Lids", 1)
		env.ui("HideOdds", 0.1)
		W.Cover(0, 0.2)
		State.WakePose = "idle"
		strokeAt, waveAt = math.huge, math.huge
		pose("stand", 0.3)
		turnTowards(2 * PI, 0.5)
		env.light(nil, 0.6)
		local reach, x = 4, 3.2
		for i, p in pets do
			local to: Vector3
			if i == 1 then
				env.pvc.SetRevealSilhouette(p.model, false)
				to = Vector3.new(-(2.8 + 0.5 * p.ext.X), 0, 0.5)
				reach = math.max(reach, 2.8 + p.ext.X)
			else
				to = Vector3.new(x + 0.5 * p.ext.X, 0, 0.5 - (x - 3.2) * 0.3)
				x += p.ext.X * 0.85 + 0.8
				reach = math.max(reach, x)
			end
			env.pvc.SetRevealPose(p.model, "stand", 0.2)
			go(p, set * to, 0.7, set * (to + Vector3.zAxis * 20))
		end
		W.Reach = reach
		for _, p in pets do
			W.Tall = math.max(W.Tall, p.ext.Y)
		end
	end

	-- Studio QA seam (CutsceneClient QARescueTap, tools/rescue_probe.py): "peek:n" peeks at cage n, "n" taps it, "save"
	-- presses SAVE, "double:n" double-clicks it (tools/save_shots.py), "hover:n" holds the mouse over it (0: off), "skip"
	-- skips (Day 23)
	function W.QATap(v: string)
		local peek = tonumber(string.match(v, "^peek:(%d)$"))
		local double = tonumber(string.match(v, "^double:(%d)$")) -- Day 22: the double-click save
		local hover = tonumber(string.match(v, "^hover:(%d)$")) -- Day 23
		local n = tonumber(v)
		if cages and hover then
			cages.ForceHover(if hover == 0 then nil else hover)
		elseif cages and peek then
			cages.Peek(peek)
		elseif cages and double and cages.OnTap and cages.OnDouble then
			cages.OnTap(double)
			cages.OnDouble(double)
		elseif cages and n and cages.OnTap then
			cages.Peek(n)
			cages.OnTap(n)
		elseif v == "save" and qaSend then
			qaSend()
		elseif v == "skip" then
			qaSkipped = true
		end
	end

	-- Day 20: a paid call-back saved the pets that ran away (msg = PetDropReveal Result, How "CallBack"): they come back
	-- from their cages' places to stand beside the player, with a burst each
	function W.CallBack(msg: any)
		if dead or type(msg) ~= "table" or type(msg.Pets) ~= "table" or type(msg.Saved) ~= "table" then
			return
		end
		local back: { any } = {}
		local from: { Vector3 } = {}
		for _, slot in msg.Saved do
			local d = msg.Pets[slot]
			if type(d) == "table" and type(d.SpeciesId) == "string" and cagePlaces[slot] then
				table.insert(back, d)
				table.insert(from, cagePlaces[slot])
			end
		end
		local n0 = #pets
		spawnPets(back, from)
		W.Pets = #pets
		for k = n0 + 1, #pets do
			local q = pets[k]
			local side = if (k - n0) % 2 == 1 then 1 else -1
			local to = Vector3.new(side * (W.Reach + 1.5 + 0.5 * q.ext.X), 0, 1.5)
			W.Reach = math.max(W.Reach, math.abs(to.X) + 0.5 * q.ext.X)
			W.Tall = math.max(W.Tall, q.ext.Y)
			pcall(env.pvc.PlayRevealBurst, set * (from[k - n0] + UP), q.data.Rarity)
			env.pvc.SetRevealPose(q.model, "stand", 0.2)
			go(q, set * to, 1.6, set * (to + Vector3.zAxis * 20))
		end
		env.ui("Flash", GOLD, 0.25)
		sfx("RevealLegendary", { Volume = 0.5 })
	end

	function W.Stop()
		if dead then
			return
		end
		dead = true
		effects(false)
		RevealBeats.Stop(0)
		SizeBeat.Stop()
		if char.Parent then
			seen(true)
		end
		if deckFolder then
			deckFolder:Destroy()
		end
		WakeSets.Hide()
		if cages then
			cages.Destroy()
			cages = nil
		end
		RescueUI.Hide(true)
		sfx("FallWind", { Stop = true })
		sfx("AmbienceHub", { Stop = true })
		State.WakePose, State.FallVel, State.BodyPosed, State.TrainFlapAt, State.TrainAmp = nil, nil, nil, nil, nil
		fallBar(false) -- Day 23
		carry, gazeFn = nil, nil
		if rig then
			BodyPose.Release(rig)
		end
	end

	State.BodyPosed = true -- FlightClient's own pose lets go
	State.FallVel = Vector3.new(0, -45, 0) -- what the other players' games see (BodyMotion poses a falling body)
	local cam = workspace.CurrentCamera
	if cam then
		last, lastFov = cam.CFrame, cam.FieldOfView
	end
	look(shotSide, 0.5)
	if env.camera and type(env.camera.SetCutsceneShot) == "function" then
		env.camera.SetCutsceneShot({ Focus = env.from, Yaw = 0, Distance = 12, Height = 4, Drive = drive })
	end
	return W
end

return M
