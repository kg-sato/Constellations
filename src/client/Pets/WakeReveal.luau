--!strict
-- WakeReveal (2026-12-19, the after-fall remake from the owner's storyboards qa/canvas/10-motion-storyboards/v2-01 to
-- v2-10; owner: "make sure that the main cutscene when you fall is a little better made, the current one still doesnt
-- have the plotpoints we talked about"): the landing told as one story. Out of stamina, the player hangs in the air;
-- Aeolus the storm god looms out of his cloud behind them, puffs up and blows them out of the sky, and his three wind
-- jars tumble after them. The wings fail and shed feathers, the body flails, grabs at a jar and misses, and belly-flops
-- into a pile of the section's soft cover at the crash site (Pets/WakeSets); the jars thud down round it one by one.
-- Dazed, the player sits up, hears the jars rattle and kneels by them: the pick (Pets/WindJars: each jar's cracks glow
-- its pet's real rarity colour, the pressure in the jars is the fuse). The picked jar's cork is tugged out, scaled by
-- its rarity (one tug for a Common, a held breath and a gold pillar for a Legendary, now and then a fake-out whose glow
-- climbs past the true colour and settles back before the pop), its wind spouts the pet out, and its name, odds and
-- size come up one by one beside it. The other jars blow their own corks and whisk their pets away (CALL THEM BACK by
-- the raised hand), the saved pet runs into a hug while the run's money and distance count up, and the jar's wind
-- turns into the tailwind that lifts the player home under a wind wipe.
-- The owner's standard (the Wing Forge's admire sequence): the body acts and looks, the camera follows the acting, the
-- facts come one by one on their beats. Reduced Motion keeps the story with cuts and still shots: no shake, flash,
-- hitstop, push or orbit of its own.
-- CutsceneClient owns the token, the offer's result, the purchase and the way home: it calls Step(dt) in its render
-- step and Pose() in PreSimulation, and runs Run(), which returns under the full wind wipe (then ReturnToHub).
-- Set space (WakeSets): origin = the crash pile, -Z away from the camera, +X the jars' side. The fall frame (off()):
-- the stall's own heading, -Z ahead, +Z back toward Aeolus.
-- Time: seconds from the end of FlightClient's 0.3 s stall, so each beat in B is its board time - 0.3.
-- Landings 1 to 3 (offer.Landing) play whole; from the 4th a skip sign takes the storm to the pick, the uncork to its
-- end frame and the greeting home. The pick never skips, and the whisk-away and its CALL BACK always play.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = ReplicatedStorage:WaitForChild("Config")
local PetsConfig = require(Config:WaitForChild("PetsConfig") :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig") :: ModuleScript) :: any
local LuckMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LuckMath") :: ModuleScript) :: any
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local Client = (script.Parent :: Instance).Parent :: Instance
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose") :: ModuleScript) :: any
local RescueUI = require(Client:WaitForChild("UI"):WaitForChild("RescueUI") :: ModuleScript) :: any
local WakeSets = require((script.Parent :: Instance):WaitForChild("WakeSets", 10) :: ModuleScript) :: any
local WindJars = require((script.Parent :: Instance):WaitForChild("WindJars", 10) :: ModuleScript) :: any
local CutsceneArt = require((script.Parent :: Instance):WaitForChild("CutsceneArt", 10) :: ModuleScript) :: any
local RevealBeats = require((script.Parent :: Instance):WaitForChild("RevealBeats", 10) :: ModuleScript) :: any
local SizeBeat = require((script.Parent :: Instance):WaitForChild("SizeBeat", 10) :: ModuleScript) :: any

local M = {}

local rad, sin, cos, exp, clamp, PI = math.rad, math.sin, math.cos, math.exp, math.clamp, math.pi
local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local GOLD = Color3.fromRGB(255, 205, 90)
-- the boards' lenses (mm) as vertical fields of view
local MM = { [20] = 62, [24] = 53, [28] = 46, [35] = 38, [50] = 27, [65] = 21, [85] = 16 }
-- the beats up to the pick (v2-01 to v2-04), scene seconds
local B = { looms = 0, puff = 0.7, blow = 1.1, jars = 1.45, wingsFail = 1.9, flail = 2.5, grab = 3.2, rush = 3.8, belly = 4.4,
	impact = 4.75, jar1 = 5.0, jar2 = 5.3, jar3 = 5.6, sitUp = 5.9, listen = 6.7, gaze = 7.2, pick = 8.4 }
local KNEEL = Vector3.new(-1.2, 0, 6.4) -- where the player kneels for the pick (set space): the left end of the jars' arc
local DROP = 34 -- studs over the pile when the picture cuts to the crash site
local WHISK, GREET, HOME = 2.2, 3.0, 1.6 -- the whisk-away (unpaid), the greeting, the tailwind to the full wipe

-- the rarity a tier stands for
local byTier: { [number]: any } = {}
for name, r in PetsConfig.Rarities do
	byTier[r.Tier] = { name = name, r = r }
end
local function rarityOf(tier: number): (string, any)
	local e = byTier[math.floor(tier)] or byTier[1]
	return e.name, e.r
end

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
-- studs fallen after s seconds: toward 60 a second
local function fallen(s: number): number
	return 60 * (s - 0.9 * (1 - exp(-s / 0.9)))
end

-- the uncork by the picked jar's tier (boards v2-06a/b/c), seconds from UNCORK: tugs = the pulls on the cork, hold = the
-- held breath, spill = a Legendary's light spilling from the cracks, climb / stall / settle = a fake-out (the glow climbs
-- to the next tier's colour, stalls, settles back to the true one before the pop), pop, spout = the wind throws the pet
-- out, name, odds (slam = the number lands), size, done = all facts in. lens = the two-shot's push (mm-free fov) to the pop.
local function planFor(tier: number, fake: boolean, build: number, extra: number): any
	local p: any
	if tier >= 5 then
		p = if fake then { spill = 0, tugs = { 0.6 }, climb = 1.2, stall = 1.9, settle = 2.5, pop = 2.9, spout = 3.5, name = 4.4, odds = 4.9, slam = 5.55, size = 5.8, done = 6.2, lens = { MM[65], MM[85] } }
			else { spill = 0, tugs = { 0.6 }, hold = 1.2, pop = 1.8, spout = 2.4, name = 3.3, odds = 3.8, slam = 4.45, size = 4.7, done = 5.1, lens = { MM[50], MM[65] } }
	elseif tier == 4 then
		p = { tugs = { 0, 0.5 }, hold = 1.1, pop = 1.7, spout = 2.05, name = 2.8, odds = 3.25, slam = 3.78, size = 4.0, done = 4.4, lens = { MM[50], MM[65] } }
	elseif tier == 3 then
		p = { tugs = { 0, 0.5 }, pop = 1.1, spout = 1.45, name = 2.2, odds = 2.65, slam = 3.18, size = 3.4, done = 3.8, lens = { MM[50], MM[50] } }
	else
		p = { tugs = { 0 }, pop = 0.6, spout = 0.9, name = 1.4, odds = 1.8, slam = 2.04, size = 2.2, done = 2.5, lens = { MM[50], MM[50] } }
	end
	if fake and tier < 5 then -- Rare and Epic: the fake-out takes the held breath's place
		local at = p.hold or p.pop
		local shift = at + 1.7 - p.pop
		p.hold = nil
		p.climb, p.stall, p.settle = at, at + 0.7, at + 1.3
		for _, k in { "pop", "spout", "name", "odds", "slam", "size", "done" } do
			p[k] += shift
		end
		p.lens = { MM[65], MM[85] }
	end
	if build > 0 then -- Mythic and up: the RevealBeats set piece builds over the count and plays out after it lands
		p.slam = p.odds + math.max(p.slam - p.odds, build)
		p.size = p.slam + math.max(0.25, extra - 0.4)
		p.done = p.slam + math.max(0.65, extra)
	end
	return p
end

-- about one landing in four of Rare to Legendary fakes out, the same for a run every time (Studio: QA_FakeOut forces it)
local function fakeOut(runId: string, tier: number): boolean
	if tier < 3 or tier > 5 then
		return false
	end
	if RunService:IsStudio() then
		local qa = Players.LocalPlayer:GetAttribute("QA_FakeOut")
		if type(qa) == "boolean" then
			return qa
		end
	end
	local h = 0
	for i = 1, #runId do
		h = (h * 31 + string.byte(runId, i)) % 1000003
	end
	return h % 4 == 0
end

export type Pet = { data: any, model: Model, ext: Vector3, len: number, slot: number, rar: any, fly: any?, hidden: boolean }
export type Env = {
	state: any, pvc: any, stage: any, camera: any, fc: any, ui: (string, ...any) -> (), direct: boolean, reduced: boolean,
	from: Vector3, spot: CFrame, band: () -> (number, number), mark: (string) -> (),
	wait: (seconds: number, stop: any?) -> boolean, -- false = another reveal has taken over
	hold: number, skipped: () -> boolean, clearSkip: () -> (), light: (rarity: any?, seconds: number) -> (),
	-- result = the rescue offer's result once the server has sent it (nil until then); choose sends the pick (slots as
	-- strings); buy opens the Save All 3 purchase (CALL THEM BACK); auto = the AutoTest flight picks by itself
	result: (runId: string) -> any?, choose: (runId: string, slots: { string }) -> (), buy: () -> (), auto: () -> boolean,
}

function M.New(env: Env): any
	local State, calm, set = env.state, env.reduced, env.spot
	-- Studio QA seam (tools/save_shots.py): QATap "skip" is the player's skip, on the client's own clock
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
	local char = Players.LocalPlayer.Character :: Model
	local root = char:FindFirstChild("HumanoidRootPart") :: BasePart
	local hum = char:FindFirstChildOfClass("Humanoid")
	local rig = BodyPose.Bind(char)
	local standY = (if hum and hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2) + root.Size.Y / 2
	local W: any = { Phase = "storm" }
	local t, total = 0, 0
	local dead = false
	local R0 = root.CFrame.Rotation
	local r0 = R0.LookVector * Vector3.new(1, 0, 1)
	local yaw0 = if r0.Magnitude > 0.1 then math.atan2(-r0.X, -r0.Z) else 0
	local fallRot = CFrame.Angles(0, yaw0, 0)
	local function off(x: number, y: number, z: number): Vector3
		return env.from + fallRot * Vector3.new(x, y, z)
	end
	local function at(v: Vector3): Vector3
		return set * v
	end
	local function sfx(key: string, opts: any?)
		State.PlaySfx(key, opts)
	end
	local kZoom, kGlow, kLift = {}, {}, {} -- UITheme.animate keeps one running tween per key

	-- cues: things that happen once, when the phase's clock passes their time ----------------------------------------------
	local cues: { { any } } = {}
	local function sortCues()
		table.sort(cues, function(a: { any }, b: { any }): boolean
			return (a[1] :: number) < (b[1] :: number)
		end)
	end
	local function run(list: { { any } })
		cues = table.clone(list)
		sortCues()
	end
	local function cue(when: number, fn: () -> ())
		table.insert(cues, { when, fn })
		sortCues()
	end

	-- the body ---------------------------------------------------------------------------------------------------------------
	local from: any, cur: any, goal: any = {}, table.clone(BodyPose.Get("lookBackGust", rig)), BodyPose.Get("lookBackGust", rig)
	local pT, pDur, pEase = 1, 1, smooth
	local add: any = {}
	local function pose(name: string, seconds: number, ease: ((number) -> number)?)
		from, goal = table.clone(cur), BodyPose.Get(name, rig)
		pT, pDur, pEase = 0, math.max(seconds, 0.01), if calm then smooth else ease or smooth
	end
	-- where the body is: "sky" in the storm, "drop" over the crash site, "crash" in the pile, "ground" sitting, kneeling,
	-- standing (standAt = set space, y = the ground under it; turn 0 faces the camera, +Z)
	local mode = "sky"
	local standAt, lift = Vector3.zero, 0
	local turn, turnFrom, turnTo, turnT, turnDur = 0, 0, 0, 1, 1
	local hopFrom, hopTo, hopAt, hopDur, hopH = Vector3.zero, Vector3.zero, -1, 1, 0
	local blendFrom: CFrame?, blendT, blendDur = nil, 1, 1
	local bodyCF = root.CFrame
	local function setMode(m: string, seconds: number)
		mode = m
		blendFrom, blendT, blendDur = if seconds > 0 then bodyCF else nil, 0, math.max(seconds, 0.01)
	end
	local function turnTowards(a: number, seconds: number)
		turnFrom, turnTo, turnT, turnDur = turn, a, 0, math.max(seconds, 0.01)
	end
	local function faceDir(dx: number, dz: number, seconds: number) -- turn the shortest way to face (dx, dz), set space
		local want = math.atan2(-dx, -dz) - PI
		turnTowards(turn + ((want - turn + PI) % (2 * PI) - PI), seconds)
	end
	local function hop(to: Vector3, seconds: number, h: number)
		hopFrom, hopTo, hopAt, hopDur, hopH = standAt, to, total, seconds, h
		standAt = to
	end
	local function place(to: Vector3, face: Vector3?) -- a cut: the body is there at once
		standAt, hopAt = to, -1
		if face then
			faceDir(face.X - to.X, face.Z - to.Z, 0)
			turn = turnTo
			turnT = turnDur
		end
		setMode("ground", 0)
	end
	-- the moving layers on the pose: the storm's flailing, the crash's twitches, breath, the head's gaze, the wave
	local twitchAt: { [string]: number } = {}
	local waveAt = math.huge
	local gazeFn: (() -> Vector3?)? = nil
	local gY, gP = 0, 0
	local function layers()
		table.clear(add)
		local R = rad(1)
		if calm then
			return
		end
		if mode == "sky" or mode == "drop" then
			local k = if t < B.blow then 0.3 elseif t < B.wingsFail then 0.6 else 1
			local a, l = sin(2 * PI * 2.6 * total), sin(2 * PI * 2.1 * total)
			add.LArm = Vector3.new(40 * a, 0, 18 * sin(2 * PI * 1.7 * total)) * R * k
			add.RArm = Vector3.new(-40 * a, 0, -18 * sin(2 * PI * 1.5 * total + 1)) * R * k
			add.LLeg, add.RLeg = Vector3.new(-30 * l * R * k, 0, 0), Vector3.new(30 * l * R * k, 0, 0)
			add.Neck = Vector3.new(8 * sin(2 * PI * 1.2 * total), 14 * sin(2 * PI * 0.8 * total), 0) * R * k
		elseif mode == "crash" then
			local legs, arm, head = total - (twitchAt.legs or -9), total - (twitchAt.arm or -9), total - (twitchAt.head or -9)
			if legs >= 0 and legs < 0.35 then -- the first jar: the legs flinch
				local s = sin(PI * legs / 0.35)
				add.LLeg, add.RLeg = Vector3.new(-35 * s * R, 0, 0), Vector3.new(25 * s * R, 0, 0)
				add.LKnee, add.RKnee = Vector3.new(-40 * s * R, 0, 0), Vector3.new(-30 * s * R, 0, 0)
			end
			if arm >= 0 and arm < 0.6 then -- the second: a hand pops out of the pile and flops
				add.RArm = Vector3.new(-70 * sin(PI * math.min(arm / 0.25, 1)) * (1 - smooth((arm - 0.3) / 0.3)) * R, 0, 40 * R * sin(PI * arm / 0.6))
			end
			if head >= 0 and head < 0.5 then -- the third: the head pops up, dazed
				add.Neck = Vector3.new(30 * sin(PI * head / 0.5) * R, 0, 0)
				add.Waist = Vector3.new(14 * sin(PI * head / 0.5) * R, 0, 0)
			end
		else
			add.Waist = Vector3.new(1.2 * R * sin(2 * PI * 0.3 * total), 0, 0)
			if total > waveAt then
				add.RElbow = Vector3.new(18 * R * sin(2 * PI * 3 * (total - waveAt)), 0, 0)
			end
			if gY ~= 0 or gP ~= 0 then
				add.Neck = (add.Neck or Vector3.zero) + Vector3.new(gP, 0.7 * gY, 0)
				add.Waist = (add.Waist or Vector3.zero) + Vector3.new(0, 0.3 * gY, 0)
			end
		end
	end
	local function headPos(): Vector3
		local h = char:FindFirstChild("Head")
		return if h and h:IsA("BasePart") then h.Position else bodyCF.Position + UP * 1.5
	end

	-- the storm: Aeolus, the storm's grade, the feathers ------------------------------------------------------------------------
	local A: any = nil
	local aeolusAt: CFrame? = nil -- his place once he has loomed up
	local face = off(-5, 16, 38) -- where his face hangs: behind the player and above
	local tint: ColorCorrectionEffect? = nil
	local stormK, stormGoal = 0, 0
	local dof: DepthOfFieldEffect? = nil
	local function effects(on: boolean) -- on the Camera: only this player sees them
		for _, e in { tint or false, dof or false } :: { any } do
			if e then
				e:Destroy()
			end
		end
		tint, dof = nil, nil
		local cam = workspace.CurrentCamera
		if on and cam then
			local c, d = Instance.new("ColorCorrectionEffect"), Instance.new("DepthOfFieldEffect")
			c.Name, d.Name = "WakeTint", "WakeDoF"
			d.Enabled = false
			c.Parent, d.Parent = cam, cam
			tint, dof = c, d
		end
	end
	local feathers: ParticleEmitter? = nil
	local featherHost: Attachment? = nil
	local function shed(n: number)
		if calm or n <= 0 then
			return
		end
		if not feathers then
			local tor = char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso") or root
			local img = UITheme.asset("vfx_feather")
			if not (tor and img) then
				return
			end
			local col = WHITE
			local wings = char:FindFirstChild("ConstellationWings")
			for _, d in if wings then wings:GetDescendants() else {} do
				if d:IsA("BasePart") and d.Transparency < 0.5 then
					col = d.Color
					break
				end
			end
			local a = Instance.new("Attachment")
			a.Name = "WakeFeathers"
			a.Position = Vector3.new(0, 0.3, 0.6)
			a.Parent = tor
			local e = Instance.new("ParticleEmitter")
			e.Texture = img
			e.Color = ColorSequence.new(col:Lerp(WHITE, 0.35), col)
			e.LightEmission, e.LightInfluence = 0.15, 0.5
			e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 0.4) })
			e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.75, 0.15), NumberSequenceKeypoint.new(1, 1) })
			e.Lifetime, e.Speed = NumberRange.new(1.2, 2), NumberRange.new(5, 11)
			e.SpreadAngle = Vector2.new(75, 75)
			e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-300, 300)
			e.Acceleration, e.Drag = Vector3.new(0, 5, 0), 2.5
			e.Rate = 0
			e.Parent = a
			feathers, featherHost = e, a
		end
		(feathers :: ParticleEmitter):Emit(n)
	end
	-- the dazed stars round the head (a BillboardGui on it: only this player sees it)
	local stars: BillboardGui? = nil
	local function dazed(on: boolean)
		if stars then
			stars:Destroy()
			stars = nil
		end
		local head = char:FindFirstChild("Head")
		local img = UITheme.asset("vfx_star5") or UITheme.asset("vfx_star4")
		if not on or calm or not (head and head:IsA("BasePart") and img) then
			return
		end
		local g = Instance.new("BillboardGui")
		g.Name = "WakeDazed"
		g.Size = UDim2.fromScale(3.2, 1.3)
		g.StudsOffset = Vector3.new(0, 1.25, 0)
		g.LightInfluence = 0
		g.Adornee = head
		for i = 1, 3 do
			local s = Instance.new("ImageLabel")
			s.Name = "Star" .. i
			s.BackgroundTransparency = 1
			s.Image = img
			s.ImageColor3 = Color3.fromRGB(255, 226, 110)
			s.AnchorPoint = Vector2.new(0.5, 0.5)
			s.Size = UDim2.fromScale(0.2, 0.5)
			s.Parent = g
		end
		g.Parent = head
		stars = g
	end

	-- the crash site, the jars, the pets ----------------------------------------------------------------------------------------
	local site: any = nil
	local land = 1.25
	local J: any = nil -- WindJars
	local slots: { any } = {}
	local jarFall: { [number]: { at: number, h: number } } = {} -- each jar's drop onto its place (t), once over the site
	local spilt = false
	local ready = false
	local zoneId = 1
	local pets: { Pet } = {}
	local function jarPlace(i: number): Vector3
		return if J and J.Place[i] then J.Place[i] else Vector3.new(8, 0, 0)
	end
	local function petOf(slot: number): Pet?
		for _, p in pets do
			if p.slot == slot then
				return p
			end
		end
		return nil
	end
	local function feetOf(p: Pet): Vector3
		return p.model:GetPivot().Position
	end
	local function spawnPet(data: any, slot: number, cf: CFrame): Pet?
		if not (env.pvc and type(env.pvc.SpawnAerialPet) == "function") then
			return nil
		end
		local ok, m = pcall(env.pvc.SpawnAerialPet, data, cf, 0, { Walk = true, GroundY = set.Y, MinSpan = 3.6 })
		if not ok or not m then
			warn("[WakeReveal] pet did not spawn: " .. tostring(m))
			return nil
		end
		local _, ext = m:GetBoundingBox()
		local p: Pet = { data = data, model = m, ext = ext, len = math.max(ext.X, ext.Z), slot = slot, hidden = false,
			rar = PetsConfig.Rarities[data.Rarity] or PetsConfig.Rarities.Common }
		table.insert(pets, p)
		return p
	end
	local function hidePet(p: Pet, on: boolean)
		p.hidden = on
		for _, d in p.model:GetDescendants() do
			if d:IsA("BasePart") then
				d.LocalTransparencyModifier = if on then 1 else 0
			elseif d:IsA("ParticleEmitter") or d:IsA("Beam") or d:IsA("Trail") then
				d.Enabled = not on
			end
		end
	end
	-- a flight: from where the pet is to `goal` (set space, on the ground) over `dur`, `h` studs over the straight line,
	-- spinning `spin` turns; landing = what happens on arrival
	local function flyTo(p: Pet, goal: CFrame, dur: number, h: number, spin: number, landing: (() -> ())?)
		p.fly = { from = p.model:GetPivot(), goal = goal, at = total, dur = math.max(dur, 0.05), h = h, spin = spin, landing = landing }
	end
	-- a whisk-away: up out of the jar's mouth in a widening spiral, looking back at the player
	local function spiral(p: Pet, mouth: Vector3, seconds: number)
		p.fly = { spiral = mouth, at = total, dur = seconds, phase = p.slot * 2.1 }
	end
	local function stepFlights()
		for _, p in pets do
			local f = p.fly
			if not f or p.hidden then
				continue
			end
			local u = clamp((total - f.at) / f.dur, 0, 1)
			if f.spiral then
				local a = f.phase + (total - f.at) * 5.5
				local r = 0.6 + 3.2 * u
				local pos = f.spiral + Vector3.new(cos(a) * r, 1 + 26 * u ^ 1.25, sin(a) * r)
				env.pvc.MoveRevealPet(p.model, CFrame.lookAt(pos, headPos() * Vector3.new(1, 0, 1) + Vector3.new(0, pos.Y, 0)), true)
				if u >= 1 then
					p.fly = nil
					hidePet(p, true) -- out of sight: kept for a call-back
				end
			else
				local goal = set * f.goal
				local pos = f.from.Position:Lerp(goal.Position, smooth(u)) + UP * (f.h * 4 * u * (1 - u))
				local yaw = (1 - u) * f.spin * 2 * PI
				local look = goal.LookVector
				local cf = CFrame.lookAt(pos, pos + Vector3.new(look.X, 0, look.Z)) * CFrame.Angles(0, yaw, 0)
				env.pvc.MoveRevealPet(p.model, cf, true)
				if u >= 1 then
					p.fly = nil
					env.pvc.MoveRevealPet(p.model, goal, false)
					if f.landing then
						f.landing()
					end
				end
			end
		end
	end

	-- the camera ---------------------------------------------------------------------------------------------------------------
	-- view() -> (CFrame, fov) is this shot; a new one eases over from the last picture over `seconds` (0 = a cut)
	local view: (() -> (CFrame, number))? = nil
	local vFrom: CFrame?, vFov, vT, vDur = nil, 70, 1, 1
	local last: CFrame?, lastFov = nil, 70
	local shakeAmp, shakeAt, shakeFor = 0, 0, 1
	local frozenUntil = -1 -- hitstop: the picture and the body hold
	local bodyPos = env.from
	local function anchor(): Vector3 -- a blend in the sky is carried along with the fall
		return if mode == "sky" then bodyPos else Vector3.zero
	end
	local function look(fn: () -> (CFrame, number), seconds: number)
		view = fn
		vFrom = if seconds > 0 and last then last - anchor() else nil
		vFov, vT, vDur = lastFov, 0, math.max(seconds, 0.01)
	end
	local function shake(amp: number, seconds: number)
		if not calm then
			shakeAmp, shakeAt, shakeFor = amp, total, seconds
		end
	end
	local function hitstop(seconds: number)
		if not calm then
			frozenUntil = total + seconds
		end
	end
	local function flash(strength: number)
		if not calm then
			env.ui("Flash", WHITE, strength)
		end
	end
	local function drive(): (CFrame, number)
		if total < frozenUntil and last then
			return last, lastFov
		end
		local cf, fov = (view :: any)()
		if vFrom and vT < vDur then
			local u = smooth(vT / vDur)
			cf = (vFrom + anchor()):Lerp(cf, u)
			fov = vFov + (fov - vFov) * u
		end
		local s = total - shakeAt
		if shakeAmp > 0 and s < shakeFor then
			local k = shakeAmp * (1 - s / shakeFor) ^ 2
			cf *= CFrame.new(0.35 * k * sin(s * 47), 0.3 * k * sin(s * 39 + 1), 0) * CFrame.Angles(0, 0, rad(1.6) * k * sin(s * 31 + 2))
		end
		last, lastFov = cf, fov
		return cf, fov
	end
	local function aspect(): number
		local cam = workspace.CurrentCamera
		local vp = if cam then cam.ViewportSize else Vector2.new(16, 9)
		return if vp.Y > 0 then vp.X / vp.Y else 16 / 9
	end
	-- the installed site's columns and props (site.Blocks, set space boxes): a line from the eye to its subject that runs
	-- through one turns round the subject, 10 degrees at a time, until it clears (the art's front columns stand on the
	-- camera's side; the merged column mesh cannot fade one column at a time)
	local function crosses(a: Vector3, b: Vector3, lo: Vector3, hi: Vector3): boolean
		local t0, t1 = 0, 1
		for k = 1, 3 do
			local ak = if k == 1 then a.X elseif k == 2 then a.Y else a.Z
			local dk = (if k == 1 then b.X elseif k == 2 then b.Y else b.Z) - ak
			local l = (if k == 1 then lo.X elseif k == 2 then lo.Y else lo.Z) - 0.3
			local h = (if k == 1 then hi.X elseif k == 2 then hi.Y else hi.Z) + 0.3
			if math.abs(dk) < 1e-6 then
				if ak < l or ak > h then
					return false
				end
			else
				local u0, u1 = (l - ak) / dk, (h - ak) / dk
				if u0 > u1 then
					u0, u1 = u1, u0
				end
				t0, t1 = math.max(t0, u0), math.min(t1, u1)
				if t0 > t1 then
					return false
				end
			end
		end
		return true
	end
	-- `also` = more points the eye must see (a two-shot's jar and player: the 2026-12-19 capture hid jar 3 behind a column);
	-- `slide` = studs the camera then moves to its right (framed's), tested where the camera ends up: a one-stud slide
	-- after the turn put a column back in front of jar 3; `ways` = the turn directions tried (1 = round to the camera's
	-- right, -1 = to its left; default both, right first)
	local function clearEye(eye: Vector3, aim: Vector3, also: { Vector3 }?, slide: number?, ways: { number }?): Vector3
		local blocks = if site then site.Blocks else nil
		if not blocks or #blocks == 0 then
			return eye
		end
		local function blocked(e: Vector3): boolean
			if slide and slide ~= 0 then
				e += CFrame.lookAt(e, aim).RightVector * slide
			end
			for _, o in blocks do
				if crosses(e, aim, o.lo, o.hi) then
					return true
				end
				for _, q in also or {} do
					if crosses(e, q, o.lo, o.hi) then
						return true
					end
				end
			end
			return false
		end
		if not blocked(eye) then
			return eye
		end
		local rel = eye - aim
		for k = 1, 12 do
			for _, s in ways or { 1, -1 } do
				local e = aim + CFrame.Angles(0, s * rad(10 * k), 0) * rel
				if not blocked(e) then
					return e
				end
			end
		end
		return eye
	end
	-- the slide (studs to the camera's right) that puts the subject at `x` of the screen width from `dist` away
	local function slideFor(dist: number, fov: number, x: number?): number
		return if x and x ~= 0.5 then (0.5 - x) * 2 * dist * math.tan(rad(fov) / 2) * aspect() else 0
	end
	-- a shot from `eye` at `aim` (set space), slid sideways so its subject sits at `x` of the screen width (0.5 = centre)
	local function framed(eye: Vector3, aim: Vector3, fov: number, x: number?, also: { Vector3 }?): CFrame
		local slide = slideFor((aim - eye).Magnitude, fov, x) -- a turn about the aim keeps the distance, so the slide too
		eye = clearEye(eye, aim, also, slide)
		local cf = CFrame.lookAt(eye, aim)
		return set * (cf + cf.RightVector * slide)
	end
	-- the right hand on screen (0..1), for UNCORK and CALL THEM BACK beside it
	local function handAt(): Vector2
		local cam = workspace.CurrentCamera
		local hand = char:FindFirstChild("RightHand") or char:FindFirstChild("Right Arm")
		if cam and hand and hand:IsA("BasePart") then
			local q, on = cam:WorldToViewportPoint(hand.Position)
			local vp = cam.ViewportSize
			if on and vp.X > 0 then
				return Vector2.new(clamp(q.X / vp.X + 0.13, 0.34, 0.64), clamp(q.Y / vp.Y + 0.06, 0.5, 0.78))
			end
		end
		return Vector2.new(0.5, 0.7)
	end

	-- the storm's shots (v2-01, v2-02) ----------------------------------------------------------------------------------------
	-- (2026-12-19 capture: from straight ahead the spread wings hid him, so the eye sits well out to the side)
	local function shotLooms(): (CFrame, number) -- ahead of the player, low and to the side, looking back up at Aeolus
		local push = if calm then 0 else 3 * smooth(t / 0.7)
		local eye = bodyPos + fallRot * Vector3.new(11, -3, -12 + push)
		return CFrame.lookAt(eye, bodyPos:Lerp(face, 0.55)), MM[35]
	end
	local function shotPuff(): (CFrame, number) -- low and in front of him, up at his face, pushing in (clear of the wings)
		local eye = face + fallRot * Vector3.new(4, -6, -16)
		if not calm then
			eye += (face - eye).Unit * (2 * smooth((t - B.puff) / 0.4))
		end
		return CFrame.lookAt(eye, face), MM[50]
	end
	local function shotBlow(): (CFrame, number) -- side on, medium: the blast folds the player
		return CFrame.lookAt(bodyPos + fallRot * Vector3.new(11, 0.8, 1), bodyPos + fallRot * Vector3.new(0, 0, -1.5)), MM[28]
	end
	local function shotJars(): (CFrame, number) -- wide and low under the cloud: Aeolus top left, the player falling out bottom right
		return CFrame.lookAt(off(8, -3, -28), off(-2.5, 0, 14)), MM[24]
	end
	local function shotFail(): (CFrame, number) -- falling with the player, above and in front, looking down at the face; handheld
		local w = if calm then Vector3.zero else Vector3.new(0.25 * sin(total * 5.3), 0.2 * sin(total * 4.1), 0.25 * sin(total * 3.7))
		return CFrame.lookAt(bodyPos + fallRot * Vector3.new(0.8, 6, -4) + w, bodyPos), MM[28]
	end
	local function shotFlail(): (CFrame, number) -- wide, locked to the fall: the body turns over, the jars tumble alongside
		return CFrame.lookAt(bodyPos + fallRot * Vector3.new(11, 2, 4), bodyPos + fallRot * Vector3.new(0, 0.3, -1)), MM[24]
	end
	local function shotGrab(): (CFrame, number) -- close, side on, tracking: the reaching hand and the jar it misses
		return CFrame.lookAt(bodyPos + fallRot * Vector3.new(9, 1.2, -1.2), bodyPos + fallRot * Vector3.new(0, 0.8, -2.4)), MM[50]
	end
	local function shotRush(): (CFrame, number) -- over the falling back, down at the site rushing up, pushing in fast
		local k = if calm then 1 else 1 - 0.3 * smooth((t - B.rush) / 0.6)
		local eye = bodyPos + set:VectorToWorldSpace(Vector3.new(2, 7, 3.5) * k)
		return CFrame.lookAt(eye, at(Vector3.new(1.5, 0, -1))), MM[20]
	end
	local function shotWideLow(): (CFrame, number) -- wide, knee high, near the island's edge: the pile in the middle
		return framed(Vector3.new(2, land + 1.6, 21), Vector3.new(2.5, land + 2.4, -2), MM[24]), MM[24]
	end
	local function shotDazed(): (CFrame, number) -- eye level in front of the pile, medium
		return framed(Vector3.new(0.9, land + 2.3, 8.6), Vector3.new(0.6, land + 1.5, 0), MM[35]), MM[35]
	end

	-- the pick's shots (v2-05) and the uncork's (v2-06) ----------------------------------------------------------------------
	local hovered: number? = nil
	local pushK = 0
	local function shotPick(): (CFrame, number) -- low beside the player, the jars in an arc to the right; a small push on a hover
		local eye, aim = site.Pick, site.PickAim
		if hovered and not calm then
			local j = jarPlace(hovered) + UP * 1.4
			eye += (j - eye).Unit * (0.9 * pushK)
			aim = aim:Lerp(j, 0.25 * pushK)
		end
		return set * CFrame.lookAt(eye, aim), MM[28]
	end
	-- the kneel by jar i (set space): just left of it, facing it
	local function kneelBy(i: number): Vector3
		return jarPlace(i) + Vector3.new(-2.0, 0, 0.4)
	end
	-- the two-shot at jar i, in front of the kneeling player and a little left (v2-06's plan), knee high; zoom = 0..1
	-- toward the cork. From three-quarters right (until 2026-12-19) the front column stood in front of jar 3 and the
	-- turn round it put the player's wings in front of the jar.
	local zoomFov = MM[35]
	-- its eye and aim for a `base` lens, framed for a pet `tall` studs high in front of the player (the Golden Robin
	-- stands 7 studs, nearer the camera than the player) and for the player's own size: a scaled avatar kneels with its head about standY + 1.2 up, above the
	-- 6.4-stud frame that fits the default one (the 2026-12-19 capture cut the head off). The side is chosen once, with
	-- the jar and the player both in view, so the push-in never jumps round a column.
	local function twoEye(i: number, base: number, tall: number?): (Vector3, Vector3)
		local j = jarPlace(i)
		local p = kneelBy(i)
		local pt = tall or 0
		local mid = (p + j) / 2 + Vector3.new(0, math.max(1.8, 0.8 * standY, 0.5 * pt + 0.3), 0.4)
		local d = math.max(6.4, 1.75 * standY, 1.3 * pt + 1.2) / (2 * math.tan(rad(base) / 2))
		local eye = mid + Vector3.new(-0.16, 0.02, 0.99).Unit * d
		-- the whole jar (both sides and its cork) and the player's head, from where framed's widest slide (x 0.42) leaves it
		local see = { j + UP * 1.3, j + Vector3.new(1.3, 1.3, 0), j + Vector3.new(-1.3, 1.3, 0), j + UP * 2.6, p + UP * (standY + 1) }
		return clearEye(eye, mid, see, slideFor((mid - eye).Magnitude, base, 0.42)), mid
	end
	local function shotTwo(i: number, base: number, tall: number?): () -> (CFrame, number)
		local j = jarPlace(i)
		local eye, mid = twoEye(i, base, tall)
		-- the push-in ends between the cork and the player's face, both in the 85 mm close-up
		local close = (kneelBy(i) + j) / 2 + Vector3.new(0.3, standY, 0.4)
		return function()
			local z = clamp((base - zoomFov) / math.max(base - MM[85], 1), 0, 1)
			local aim = mid:Lerp(close, z)
			return framed(eye, aim, zoomFov, 0.42 + 0.08 * z), zoomFov
		end
	end
	-- the spout from low beside the jar, looking up at the pet thrown out of it, down again as it lands (Epic and up)
	local function shotSpout(i: number, p: Pet?, untilT: number): () -> (CFrame, number)
		local t0 = t
		local j = jarPlace(i)
		local eye0, aim0 = j + Vector3.new(3.4, 0.5, 6.5), j + Vector3.new(-0.6, 2.5, 1)
		local eye = clearEye(eye0, aim0, { j + UP * 1.2 }, slideFor((aim0 - eye0).Magnitude, MM[24], 0.45))
		return function()
			local u = smooth((t - t0) / math.max(untilT - t0, 0.1))
			local up = if p then set:PointToObjectSpace(feetOf(p)).Y + 0.5 * p.ext.Y else 4
			local aim = j + Vector3.new(-0.6, (if calm then 2.5 else 2.5 + math.max(0, up - 2.5) * (1 - u)), 1)
			return framed(eye, aim, MM[24], 0.45), MM[24]
		end
	end
	-- the greeting's camera side (set space, flat, unit): low in front of the player, turned round a column if one is in
	-- the way; found at the 50 mm end of the push-in, so the nearer 35 mm start is clear too and the side never changes
	-- aim = the kneeling player's head, raised for a pet taller than them; h = the frame's height there, tall enough for
	-- the pet (a big Golden Robin lost its head off the top in the 2026-12-19 capture)
	local function greetFrame(p: Pet?, base: Vector3): (Vector3, number, number)
		local tall = if p then p.ext.Y else 0
		local eyeY = if p then clamp(0.6 * tall, 0.7, 2.4) else 1
		-- standY: a scaled avatar's kneeling head stands above a small pet's frame (as in the two-shot)
		return base + Vector3.new(0.5, math.max(2.0, 0.55 * tall, 0.75 * standY), 0.3), math.max(6.6, 1.25 * tall + 1.5, 1.8 * standY), eyeY
	end
	local function greetSide(p: Pet?, base: Vector3): Vector3
		local aim, h, eyeY = greetFrame(p, base)
		local eye = aim + Vector3.new(0.35, 0, 1).Unit * (h / (2 * math.tan(rad(MM[50]) / 2)))
		eye = Vector3.new(eye.X, eyeY, eye.Z)
		local e = clearEye(eye, aim, nil, slideFor((aim - eye).Magnitude, MM[50], 0.6)) - aim
		return Vector3.new(e.X, 0, e.Z).Unit
	end
	-- a pet from low in front, at its eye level, the player beside it (the greeting), pushing in from 35 to 50 mm
	local function shotGreet(p: Pet?, base: Vector3, side: Vector3): () -> (CFrame, number)
		local t0 = t
		local aim, h, eyeY = greetFrame(p, base)
		return function()
			local fov = if calm then MM[35] else MM[35] + (MM[50] - MM[35]) * smooth((t - t0 - 0.6) / 1.1)
			local eye = aim + side * (h / (2 * math.tan(rad(fov) / 2)))
			return framed(Vector3.new(eye.X, eyeY, eye.Z), aim, fov, 0.6), fov
		end
	end
	-- a medium wide orbit round the player at eye level (the tailwind)
	local function shotOrbit(base: Vector3): () -> (CFrame, number)
		local t0 = t
		-- the first way round whose whole swing is clear of the columns (2026-12-19: by jar 3 it swung into one and stuttered)
		local c0 = base + Vector3.new(0, 2 + lift * 0.7, 0)
		local dir = 1
		for _, s in { 1, -1 } do
			local clear = true
			for k = 0, 10 do
				local e = c0 + Vector3.new(sin(0.35 + s * 0.05 * k), 0.12, cos(0.35 + s * 0.05 * k)) * 11
				if clearEye(e, c0) ~= e then
					clear = false
					break
				end
			end
			if clear then
				dir = s
				break
			end
		end
		return function()
			local a = 0.35 + (if calm then 0 else dir * 0.5 * smooth((t - t0) / 2))
			local c = base + Vector3.new(0, 2 + lift * 0.7, 0)
			return set * CFrame.lookAt(clearEye(c + Vector3.new(sin(a), 0.12, cos(a)) * 11, c), c), MM[35]
		end
	end
	-- SizeBeat's grow, close while the copy is small, pulled back as it grows (the old fit)
	local function shotGrow(p: Pet): () -> (CFrame, number)
		return function()
			local f = SizeBeat.Grown()
			local c = set:PointToObjectSpace(feetOf(p)) + UP * (0.5 * p.ext.Y * f)
			local h = (p.ext.Y * 1.15 + 0.6) * f + 1
			local d = h / (2 * math.tan(rad(MM[35]) / 2)) + p.len * 0.3
			return framed(c + Vector3.new(0.4, 0.2, 1).Unit * d, c, MM[35], 0.42), MM[35]
		end
	end
	-- Mythic and up: the pet's shot moved by its RevealBeats keys (`at` = when its odds land)
	local function shotBeat(p: Pet, beat: any, atT: number): () -> (CFrame, number)
		return function()
			local yaw, up, zoom, fov, roll, liftK = RevealBeats.Cam(beat, t - atT, calm)
			local c = set:PointToObjectSpace(feetOf(p)) + UP * ((0.5 + liftK) * p.ext.Y)
			local a = rad(20 + yaw)
			local d = ((p.ext.Y * 1.15 + 0.6) * zoom) / (2 * math.tan(rad(fov) / 2)) + p.len * 0.4
			local eye = c + Vector3.new(sin(a) * cos(rad(up)), sin(rad(up)), cos(a) * cos(rad(up))) * d
			return framed(eye, c, fov, 0.42) * CFrame.Angles(0, 0, rad(roll)), fov
		end
	end
	local function kitOf(p: Pet): any -- what a RevealBeats set piece needs from the scene
		local def = PetsConfig.ById[p.data.SpeciesId]
		local cols = if def then def.Colors else nil
		local toCam = (if last then last.Position else at(Vector3.new(0, 2, 10))) - feetOf(p)
		return { model = p.model, feet = feetOf(p), toCam = Vector3.new(toCam.X, 0, toCam.Z).Unit, tall = p.ext.Y, len = p.len, calm = calm,
			P = if cols then cols.Primary else p.rar.Color, S = if cols then cols.Secondary else WHITE,
			A = if cols then cols.Accent else p.rar.Color, R = p.rar.Color, stage = env.stage, sfx = sfx, ui = env.ui, pvc = env.pvc }
	end

	-- the wind wipe (RescueUI.Wipe), eased every frame toward wipeGoal
	local wipe, wipeGoal, wipeRate, spin = 0, 0, 4, 0
	local function wipeTo(goal: number, seconds: number)
		wipeGoal, wipeRate = goal, 1 / math.max(seconds, 0.01)
	end
	function W.Wipe(goal: number, seconds: number) -- CutsceneClient unwinds it on the hub
		wipeTo(goal, seconds)
	end

	-- every frame, before the character and the camera are drawn --------------------------------------------------------------
	local holdSky = 0 -- seconds the storm has hung on, waiting for the run's data before the cut to the site
	local clockCap: number? = nil -- the uncork's clock stops here until the server's answer has come
	local pressureFn: (() -> number)? = nil
	function W.Step(dt: number)
		if dead then
			return
		end
		total += dt
		vT += dt
		blendT += dt
		if W.Phase == "storm" and not ready and t + dt >= B.rush - 0.02 then
			holdSky += dt -- late data: the tumble goes on until it comes
		elseif clockCap and t + dt > clockCap then
			t = math.max(t, clockCap)
		else
			t += dt
		end
		while cues[1] and cues[1][1] <= t do
			local c = table.remove(cues, 1) :: any
			c[2]()
		end
		local frozen = total < frozenUntil
		if not frozen then
			pT = math.min(pDur, pT + dt)
			BodyPose.Mix(from, goal, pEase(pT / pDur), cur)
		end
		local gk = math.min(1, dt * 7)
		local gt = if gazeFn and not calm and mode == "ground" then gazeFn() else nil
		if gt then
			local d = gt - Vector3.new(standAt.X, standAt.Y + standY + 1.4, standAt.Z)
			local yaw = (math.atan2(-d.X, -d.Z) - (turn - PI) + PI) % (2 * PI) - PI
			gY += (clamp(yaw, -1.1, 1.1) - gY) * gk
			gP += (clamp(math.atan2(d.Y, Vector3.new(d.X, 0, d.Z).Magnitude), -0.45, 0.45) - gP) * gk
		else
			gY, gP = gY * (1 - gk), gP * (1 - gk)
		end
		layers()
		-- the body
		local cf: CFrame
		if mode == "sky" then
			local s = t
			local pos: Vector3
			if s < B.blow then
				pos = off(0, -0.6 * s * s, 0)
			else
				local u = s - B.blow
				pos = off(0, -0.73 - 0.92 * fallen(u) - 60 * holdSky, -16 * (1 - exp(-2.4 * u)))
			end
			local pitch, yaw, roll = rad(20 - 6 * sin(s * 3)), 0, rad(4) * sin(s * 2.1)
			if s >= B.grab then
				pitch, yaw, roll = rad(75 - 165 * smooth((s - B.grab) / 0.3)), 3 * PI + 4 * holdSky, rad(8) * sin(s * 3)
			elseif s >= B.flail then
				pitch, yaw, roll = rad(75 + 20 * sin(s * 6)), 3 * PI * smooth((s - B.flail) / (B.grab - B.flail)), rad(25) * sin(s * 4)
			elseif s >= B.wingsFail then
				pitch, roll = rad(-65 + 140 * (s - B.wingsFail) / (B.flail - B.wingsFail)), rad(10) * sin(s * 5)
			elseif s >= B.blow then
				pitch, roll = rad(20 - 85 * smooth((s - B.blow) / 0.18)), rad(12) * sin((s - B.blow) * 9) * exp(-(s - B.blow) * 2)
			end
			if calm then
				yaw, roll = 0, 0
			end
			cf = CFrame.new(pos) * fallRot * CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, roll)
			if s < 0.3 then
				cf = (R0 + pos):Lerp(cf, smooth(s / 0.3)) -- on from the stall's own pitch
			end
		elseif mode == "drop" then
			local u = clamp((t - B.rush) / (B.impact - B.rush), 0, 1)
			local pitch = rad(-90 - 30 * smooth((t - B.belly) / (B.impact - B.belly)))
			cf = set * CFrame.new(-0.4, land + 0.5 * standY + DROP * (1 - u * u), 0) * CFrame.Angles(0, PI / 2, 0)
				* CFrame.Angles(pitch, 0, if calm then 0 else rad(6) * sin(t * 7))
		elseif mode == "crash" then -- head first in the pile, legs up toward the jars
			cf = set * CFrame.new(-0.3, land + 0.55, 0) * CFrame.Angles(0, PI / 2, 0) * CFrame.Angles(rad(-150), 0, 0)
		else
			turnT = math.min(turnDur, turnT + dt)
			turn = turnFrom + (turnTo - turnFrom) * smooth(turnT / turnDur)
			local o = standAt
			if total >= hopAt and total < hopAt + hopDur then
				local u = (total - hopAt) / hopDur
				o = hopFrom:Lerp(hopTo, smooth(u)) + UP * (hopH * 4 * u * (1 - u))
			end
			cf = set * CFrame.new(o.X, o.Y + standY + lift, o.Z) * CFrame.Angles(0, PI + turn, 0)
		end
		if blendFrom and blendT < blendDur then
			cf = (blendFrom :: CFrame):Lerp(cf, smooth(blendT / blendDur))
		end
		if frozen then
			cf = bodyCF
		end
		bodyCF = cf
		bodyPos = cf.Position
		if env.direct then
			root.CFrame = cf
			root.AssemblyLinearVelocity = Vector3.zero
		else
			env.fc.SetHold(cf)
		end
		-- Aeolus looms up out of his cloud, then hangs there; the jars in his arms, then falling with the player
		if A then
			local rise = if calm then 1 else outCubic(t / 0.7)
			if aeolusAt then
				A.Place((aeolusAt :: CFrame) + UP * (9 * (rise - 1)))
			end
			A.Step(dt)
		end
		if J then
			for i = 1, #slots do
				local fall = jarFall[i]
				if mode == "sky" and A then
					local hand = A.Anchor("Jar" .. i)
					local beside = bodyPos + fallRot * (({ Vector3.new(-4, 2, 3), Vector3.new(4.5, -1, 2), Vector3.new(1.5, 4, -3) })[i] or Vector3.zero)
					local spin = CFrame.Angles(total * 3 + i, total * 2, total * 1.5 + i)
					local pos = hand
					if spilt then
						pos = hand:Lerp(beside, smooth((t - B.jars) / (B.flail - B.jars)))
						if i == 1 and t >= B.grab then -- the jar the hand reaches for: close, then slipping away
							local g = t - B.grab
							pos = bodyPos + fallRot * Vector3.new(-0.4, 1.3 + 2.2 * smooth((g - 0.35) / 0.4), -2.4 - 1.5 * smooth((g - 0.35) / 0.4))
							spin = CFrame.Angles(g * 2, 0.6, g * 1.4)
						end
					else
						spin = CFrame.Angles(0, total * 0.4, 0)
					end
					J.Air(i, CFrame.new(pos) * spin)
				elseif fall then
					local u = clamp((t - B.rush) / (fall.at - B.rush), 0, 1)
					if u < 1 then
						local p = jarPlace(i)
						J.Air(i, set * CFrame.new(p + UP * (fall.h * (1 - u * u))) * CFrame.Angles(total * 3 + i, total * 2, i))
					else
						-- landed: the uncork starts t again at 0, which put every jar back up at its drop height (the
						-- picked jar vanished from the uncork of a full landing, 2026-12-19 probe)
						jarFall[i] = nil
					end
				end
			end
			J.Pressure(if pressureFn then pressureFn() else 0)
			J.Step(dt)
		end
		-- the storm's grade: darker, colder, less saturated while it blows
		stormK += (stormGoal - stormK) * math.min(1, dt * 3)
		if tint then
			tint.Brightness = -0.06 * stormK
			tint.Contrast = 0.12 * stormK
			tint.Saturation = -0.35 * stormK
			tint.TintColor = WHITE:Lerp(Color3.fromRGB(200, 212, 240), stormK)
		end
		if stars then
			for i, s in stars:GetChildren() do
				if s:IsA("ImageLabel") then
					local a = total * 4 + i * 2.09
					s.Position = UDim2.fromScale(0.5 + 0.38 * cos(a), 0.5 + 0.22 * sin(a))
					s.ZIndex = if sin(a) > 0 then 2 else 1
				end
			end
		end
		if wipe ~= wipeGoal then
			wipe = if wipe < wipeGoal then math.min(wipeGoal, wipe + dt * wipeRate) else math.max(wipeGoal, wipe - dt * wipeRate)
			spin += dt * 4
			RescueUI.Wipe(wipe, spin)
		elseif wipe > 0 then
			spin += dt * 4
			RescueUI.Wipe(wipe, spin)
		end
		-- the pets: their flights, their heads to the player
		if #pets > 0 then
			stepFlights()
			local h = headPos()
			for _, p in pets do
				if not p.fly then
					env.pvc.SetRevealLook(p.model, h)
				end
			end
			env.pvc.StepReveal(dt)
		end
		if dof and dof.Enabled and last then
			local d = ((last :: CFrame).Position - at(site and site.PickAim or Vector3.zero)).Magnitude
			dof.FocusDistance, dof.InFocusRadius, dof.NearIntensity, dof.FarIntensity = d, 0.7 * d, 0.2, 0.25
		end
		local cam = workspace.CurrentCamera
		if mode ~= "sky" and cam and site then -- props and jars between the camera and whoever it looks at step aside
			local seeing = { bodyPos }
			for _, p in pets do
				if not p.hidden then
					table.insert(seeing, feetOf(p) + UP * (0.5 * p.ext.Y))
				end
			end
			local eye = if last then (last :: CFrame).Position else cam.CFrame.Position
			if J then
				J.Clear(eye, seeing, if vT < 0.1 then 1 else dt)
			end
			WakeSets.Clear(eye, seeing, if vT < 0.1 then 1 else dt)
		end
		WakeSets.Step(dt)
		RevealBeats.Step(dt)
		SizeBeat.Step(dt)
		if env.stage then
			local v = if mode == "sky" then 85 * clamp((t - B.blow) / 1.2, 0, 1) else 0
			env.stage.Step(dt, if mode == "sky" then bodyPos else at(Vector3.new(2, 3, -2)), v)
		end
		-- the wind under the fall: a swell as the wings fail, gone at the impact
		if mode == "sky" or mode == "drop" then
			local k = if calm then 0.5 else 1
			sfx("FallWind", { Volume = k * 0.55 * smooth((t - B.blow) / 0.8), Pitch = 0.85 + 0.35 * clamp((t - B.blow) / 2.5, 0, 1) })
		end
	end

	-- the joints: in PreSimulation, after the Animator's own write
	function W.Pose()
		if not dead and rig then
			BodyPose.Apply(rig, cur, smooth(total / 0.2), add)
			if mode == "ground" and lift < 0.05 then
				BodyPose.Ground(rig)
			end
		end
	end

	-- the beats -------------------------------------------------------------------------------------------------------------------
	local payload: any = nil
	local offer: any = nil
	local landing = 1
	local function canSkip(): boolean
		return landing >= 4
	end
	local function skipSign(on: boolean)
		env.ui("TapSkips", on)
		env.ui("SetSkipVisible", on)
		if not on then
			env.clearSkip()
		end
	end
	local function landJar(i: number)
		if not J then
			return
		end
		J.Bounce(i)
		local p = at(jarPlace(i))
		sfx("BodyThud", { Volume = 0.4, Pitch = 1.35 })
		sfx("JarRattle", { Volume = 0.55, Pitch = 0.95 + 0.05 * i })
		if env.stage and not calm then
			env.stage.Dust(p + UP * 0.2, WHITE, 6, 2.2)
		end
		twitchAt[({ "legs", "arm", "head" })[i] or "legs"] = total
	end
	-- the data has come: the crash site at the wake spot, the jars in Aeolus's arms
	local function prepare(data: any)
		payload = data
		zoneId = clamp(math.floor(tonumber(data.ZoneId) or 1), 1, #ZonesConfig.List)
		WakeSets.Show(zoneId, set, calm)
		site = WakeSets.Site()
		land = site.Land
		local o = data.Offer
		if type(o) == "table" and type(o.Slots) == "table" and #o.Slots > 0 and type(o.RunId) == "string" then
			offer = o
			landing = math.max(1, math.floor(tonumber(o.Landing) or 1))
			slots = {}
			for i, s in o.Slots do
				if i <= 3 then
					table.insert(slots, s)
				end
			end
			J = WindJars.New(set, slots, site.Jars, calm, sfx)
			for i = 1, #slots do
				J.Air(i, if A then CFrame.new(A.Anchor("Jar" .. i)) else set * CFrame.new(site.Jars[i] + UP * 60))
			end
		else
			landing = 4 -- no offer (an old save's landing): nothing to pick, the skip sign may show
		end
		ready = true
	end

	local STORM: { { any } } = {
		{ B.looms, function()
			env.mark("looms")
			sfx("StormGust", { Volume = 0.5, Pitch = 0.75 }) -- the thunder rolls in
			if A then
				A.Pose("Glare", 0.3)
				A.Flash(0.7)
			end
			stormGoal = 1
			pose("lookBackGust", 0.25, outCubic)
			State.WakePose = "flare"
			look(shotLooms, 0)
		end },
		{ B.puff, function()
			env.mark("puff")
			if A then
				A.Pose("Puff", 0.35)
			end
			sfx("BreathIn", { Volume = 0.7, Pitch = 0.7 })
			look(shotPuff, 0)
		end },
		{ B.blow, function()
			env.mark("blow")
			if A then
				A.Pose("Blow", 0.08)
				A.Flash(0.3)
			end
			sfx("StormGust", { Volume = 0.95 })
			pose("gustHit", 0.12, outCubic)
			shed(5)
			hitstop(0.05)
			flash(0.3)
			shake(0.9, 0.5)
			look(shotBlow, if calm then 0 else 0.08) -- the whip-pan
			State.WakePose, State.TrainFlapAt, State.TrainAmp = "train", os.clock(), 0.35
		end },
		{ B.blow + 0.03, function()
			sfx("CloudHit", { Volume = 0.6 })
		end },
		{ B.jars, function()
			env.mark("jarsFall")
			spilt = true
			if A then
				A.Pose("FistShake", 0.25)
			end
			look(shotJars, 0)
		end },
		{ B.jars + 0.04, function()
			sfx("JarRattle", { Volume = 0.6 })
		end },
		{ B.wingsFail, function()
			env.mark("wingsFail")
			State.WakePose, State.TrainFlapAt, State.TrainAmp = nil, nil, nil -- the wings give up and fold (WingMotion's freefall)
			pose("tumble", 0.3)
			shed(10)
			look(shotFail, 0)
		end },
		{ B.wingsFail + 0.15, function()
			sfx("WingFlap", { Volume = 0.25, Pitch = 0.65 }) -- a feather peels
		end },
		{ B.wingsFail + 0.35, function()
			sfx("WingFlap", { Volume = 0.2, Pitch = 0.6 })
			shed(6)
		end },
		{ B.flail, function()
			env.mark("flail")
			pose("flail", 0.2)
			look(shotFlail, 0)
		end },
		{ B.flail + 0.21, function()
			sfx("JarRattle", { Volume = 0.5, Pitch = 0.9 })
		end },
		{ B.grab, function()
			env.mark("grabMiss")
			pose("grabMiss", 0.25)
			sfx("DiveWhoosh", { Volume = 0.35, Pitch = 1.4 })
			look(shotGrab, 0)
		end },
		{ B.grab + 0.21, function()
			sfx("JarRattle", { Volume = 0.55 })
			sfx("PetGreet", { Volume = 0.15, Pitch = 1.5 }) -- a muffled squeak inside the jar
		end },
		{ B.rush, function() -- the cut to the crash site: the body drops onto the pile, the jars after it
			env.mark("siteRush")
			setMode("drop", 0)
			if A then
				A.Destroy()
				A = nil
			end
			stormGoal = 0
			if env.stage then
				env.stage.Ground()
			end
			for i = 1, #slots do
				jarFall[i] = { at = ({ B.jar1, B.jar2, B.jar3 })[i] or B.jar3, h = DROP + 6 + 5 * i }
			end
			sfx("DiveWhoosh", { Volume = 0.5, Pitch = 0.9 })
			look(shotRush, 0)
		end },
		{ B.belly, function()
			env.mark("bellyFlop")
			pose("belly", 0.2)
			look(shotWideLow, 0)
		end },
		{ B.impact, function()
			env.mark("impact")
			setMode("crash", 0)
			pose("crashSprawl", 0.06)
			sfx("LandingBoom", { Volume = 0.8 })
			sfx("BodyThud", { Volume = 0.6 })
			sfx("CloudShatter", { Volume = 0.35 })
			sfx("FallWind", { Stop = true })
			hitstop(0.08)
			flash(0.35)
			shake(1, 0.45)
			shed(12)
			local c = at(Vector3.new(0, land, 0))
			if env.stage then
				env.stage.Shockwave(c + UP * 0.2, WHITE, 10, 0.5)
				if not calm then
					for _, col in site.Cover do -- the pile's cover bursts out
						env.stage.Dust(c + UP * 0.6, col, 8, 4)
					end
				end
			end
		end },
		{ B.jar1, function()
			landJar(1)
		end },
		{ B.jar2, function()
			landJar(2)
		end },
		{ B.jar3, function()
			landJar(3)
		end },
		{ B.sitUp, function()
			env.mark("sitUp")
			standAt, turn, turnTo, turnT = Vector3.new(0, land - 0.35, 0), 0, 0, 1
			setMode("ground", 0.45)
			pose("sitUp", 0.45)
			State.WakePose = "ride" -- the wings tucked
			sfx("WakeChime", { Volume = 0.35 })
			look(shotDazed, 0)
		end },
		{ B.sitUp + 0.35, function()
			pose("dazedShake", 0.3)
			dazed(true)
		end },
		{ B.sitUp + 0.48, function()
			shed(1) -- a feather drifts past the nose
			sfx("WingFlap", { Volume = 0.12, Pitch = 1.7 })
		end },
		{ B.listen, function()
			env.mark("listen")
			dazed(false)
			pose("leanListen", 0.12, outCubic)
			sfx("JarRattle", { Volume = 0.5, Pitch = 1.05 })
		end },
		{ B.listen + 0.15, function()
			sfx("WindHiss", { Volume = 0.14, Pitch = 1.1 })
		end },
		{ B.listen + 0.75, function()
			sfx("WindHiss", { Stop = true })
		end },
		{ B.gaze, function()
			env.mark("gaze")
			pose("stand", 0.3)
			State.WakePose = "idle"
			hop(KNEEL, 0.55, 0.9)
			local c = (jarPlace(1) + jarPlace(2) + jarPlace(3)) / 3
			faceDir(c.X - KNEEL.X, c.Z - KNEEL.Z + 2.5, 0.5) -- toward the jars, turned a little to the camera (3/4 profile)
			look(shotPick, if calm then 0.8 else 1.2) -- the camera follows the look: right, low, beside
			if J then
				for i = 1, #slots do
					task.delay(0.1 * i, function()
						if not dead and J then
							J.Hop(i)
						end
					end)
				end
			end
		end },
		{ B.gaze + 0.55, function()
			pose("kneel", 0.3)
			State.WakePose = "ride"
		end },
		{ B.gaze + 0.72, function()
			sfx("PetGreet", { Volume = 0.12, Pitch = 1.6 }) -- muffled, from inside a jar
		end },
	}

	-- the skip of a repeat landing out of the storm: under the wind wipe to the pick's own picture
	local function skipStorm(): boolean
		env.mark("skipStorm")
		sfx("Whirl", { Volume = 0.5 })
		wipeTo(1, 0.25)
		if not env.wait(0.3) then
			return false
		end
		cues = {}
		if A then
			A.Destroy()
			A = nil
		end
		stormGoal, stormK = 0, 0
		dazed(false)
		sfx("FallWind", { Stop = true })
		if env.stage then
			env.stage.Ground()
		end
		if J then
			for i = 1, #slots do
				J.Air(i, nil)
				jarFall[i] = nil
			end
		end
		local c = (jarPlace(1) + jarPlace(2) + jarPlace(3)) / 3
		place(KNEEL, c)
		pose("kneel", 0.01)
		State.WakePose, State.TrainFlapAt, State.TrainAmp = "ride", nil, nil
		t = B.pick
		look(shotPick, 0)
		wipeTo(0, 0.3)
		return true
	end

	-- the pet's facts and the uncork ---------------------------------------------------------------------------------------------
	local function nameOf(data: any): string
		local def = PetsConfig.ById[data.SpeciesId] or (type(PetsConfig.Get) == "function" and PetsConfig.Get(tostring(data.SpeciesId)))
		return if def then def.Name else tostring(data.SpeciesId)
	end
	local function shownOf(data: any): number?
		local n = tonumber(data.OneIn)
		if not n or data.Guaranteed then
			return nil
		end
		return LuckMath.ShownOneIn(n, data)
	end

	-- builds the uncork's cues for hero jar i (p = its plan), with `also` = other picked jars that pop with it.
	-- dataOf(slot) = the result's pet for a slot (nil until the result has come: the pop waits for it).
	local heroPet: Pet? = nil
	local function uncorkCues(i: number, p: any, tier: number, dataOf: (number) -> any?, also: { number }): { { any } }
		local list: { { any } } = {}
		local function put(when: number, fn: () -> ())
			table.insert(list, { when, fn })
		end
		local _, rar = rarityOf(tier)
		local col = rar.Color
		local kneel = kneelBy(i)
		put(0, function()
			env.mark("uncork")
			zoomFov = p.lens[1]
			look(shotTwo(i, MM[50]), 0)
			place(kneel, jarPlace(i))
			pose("gripCork", 0.15)
			if J then
				J.Strain(i, 0.3)
				J.Show(i, col, 0.9)
			end
			sfx("Charge", { Volume = 0.3 })
		end)
		for k, when in p.tugs do
			put(when, function()
				env.mark("tug" .. k)
				pose("tug", 0.18, outBack)
				if J then
					J.Strain(i, 0.6 + 0.2 * k)
				end
			end)
			put(when + 0.15, function()
				sfx("CorkSqueak", { Volume = 0.55, Pitch = 0.95 + 0.12 * k })
			end)
			put(when + 0.36, function()
				pose("gripCork", 0.14)
			end)
		end
		if p.spill then
			put(p.spill, function() -- gold light spills from the cracks before the first tug
				env.mark("spill")
				if J then
					J.Show(i, col, 1)
					J.Lift(i, 0.25)
				end
				sfx("WindHiss", { Volume = 0.3, Pitch = 0.8 })
			end)
		end
		local push = function(from: number, to: number) -- the two-shot pushes in to the pop (a lens change)
			if calm or p.lens[2] == p.lens[1] then
				return
			end
			local f0 = zoomFov
			UITheme.animate(kZoom, to - from, function(u: number)
				if not dead then
					zoomFov = f0 + (p.lens[2] - f0) * smooth(u)
				end
			end)
		end
		if p.hold then
			put(p.hold, function()
				env.mark("hold")
				pose("gripCork", 0.3)
				if J then
					J.Strain(i, 1)
				end
				sfx("WindHiss", { Stop = true })
				sfx("Heartbeat", { Volume = 0.5 })
				push(p.hold, p.pop)
			end)
			put(p.hold + 0.32, function()
				sfx("Heartbeat", { Volume = 0.55 })
			end)
		elseif #p.tugs > 1 then
			put(p.tugs[2], function()
				sfx("WindHiss", { Volume = 0.25, Pitch = 1.2 }) -- a howl out of the cork
			end)
		end
		if p.climb then -- the fake-out: past the true colour, a stall, back again (never a different final rarity)
			local _, nxt = rarityOf(tier + 1)
			put(p.climb, function()
				env.mark("fakeClimb")
				sfx("WindHiss", { Stop = true })
				if J then
					J.Lift(i, 0.9)
					J.Strain(i, 1)
				end
				UITheme.animate(kGlow, 0.7, function(u: number)
					if not dead and J then
						J.Show(i, col:Lerp(nxt.Color, smooth(u)), 1)
					end
				end)
				sfx("Heartbeat", { Volume = 0.55, Pitch = 1.15 })
				push(p.climb, p.pop)
			end)
			put(p.climb + 0.3, function()
				sfx("Heartbeat", { Volume = 0.55, Pitch = 1.2 })
			end)
			put(p.stall, function()
				env.mark("fakeStall")
				if J then
					J.Strain(i, 0.4)
				end
				sfx("CorkSqueak", { Volume = 0.5, Pitch = 0.55 }) -- the cork creaks
			end)
			put(p.settle, function()
				env.mark("fakeSettle")
				UITheme.animate(kGlow, 0.4, function(u: number)
					if not dead and J then
						J.Show(i, nxt.Color:Lerp(col, smooth(u)), 1)
					end
				end)
				if J then
					J.Lift(i, 0.3)
					J.Strain(i, 0.8)
				end
				if tier >= 5 then
					sfx("RevealLegendary", { Volume = 0.45 })
				end
			end)
		end
		put(p.pop, function()
			env.mark("pop")
			local power = if tier >= 5 then 3 elseif tier >= 4 then 2 else 1
			if J then
				J.Lift(i, 0)
				J.Pop(i, power)
				for _, k in also do
					J.Pop(k, 1.5)
				end
			end
			sfx("CorkPop", { Volume = 0.6 + 0.1 * math.min(tier, 4) })
			sfx(if tier >= 5 then "RevealLegendary" else "RevealPop", if tier >= 5 then nil else { Volume = 0.5 })
			sfx("WindHiss", { Stop = true })
			pose("recoil", 0.12, outCubic)
			if tier >= 4 then
				flash(0.25)
				shake(0.5, 0.35)
			end
			local mouth = J and J.MouthAt(i) or at(jarPlace(i) + UP * 2.8)
			if tier >= 5 then -- the gold pillar out of the jar
				env.light(rar, 0.3)
				if env.stage then
					local away = (mouth - (if last then (last :: CFrame).Position else mouth + Vector3.zAxis)) * Vector3.new(1, 0, 1)
					away = if away.Magnitude > 0.1 then away.Unit else Vector3.zAxis
					env.stage.GoldRays(mouth, away)
					env.stage.GoldPillar(mouth, away)
					-- gone by the name: the two-shot looks through the pillar, and in the 2026-12-19 capture it washed the
					-- name beat out gold
					task.delay(math.max(0.8, p.name - p.pop - 0.45), function()
						if not dead and env.stage then
							env.stage.FadeBeams(0.45)
						end
					end)
				end
			end
			-- the pets out of their jars, thrown up by the wind and down beside the player
			for k, slot in { i, table.unpack(also) } do
				local data = dataOf(slot)
				if type(data) ~= "table" then
					continue
				end
				local m = J and J.MouthAt(slot) or at(jarPlace(slot) + UP * 2.8)
				local pet = spawnPet(data, slot, CFrame.lookAt(m, m + set:VectorToWorldSpace(Vector3.new(-0.3, 0, 1))))
				if pet then
					if k == 1 then
						heroPet = pet
					end
					local spot = jarPlace(slot) + Vector3.new(-0.5 - 0.1 * pet.len, 0, 1.6 + 0.35 * pet.len)
					if k == 1 then
						-- v2-06 "the pet in front, facts to its right": toward the two-shot's camera, between the player and
						-- the jar on screen (the old spot sat on the camera's line to the player and hid them)
						local eye, mid = twoEye(i, MM[50], pet.ext.Y)
						local cd = (eye - mid) * Vector3.new(1, 0, 1)
						cd = if cd.Magnitude > 0.1 then cd.Unit else Vector3.zAxis
						spot = (kneel + jarPlace(i)) / 2 + cd * (1.6 + 0.35 * pet.len) + Vector3.new(cd.Z, 0, -cd.X) * (0.5 + 0.3 * pet.len)
					end
					spot = Vector3.new(spot.X, 0, spot.Z)
					local dir = (kneel + Vector3.new(0, 0, 0.4) - spot) * Vector3.new(1, 0, 1)
					local goal = CFrame.lookAt(spot, spot + (if dir.Magnitude > 0.1 then dir.Unit else Vector3.zAxis))
					flyTo(pet, goal, p.name - p.pop - 0.05, 3 + 0.4 * pet.ext.Y, if calm then 0 else 2, function()
						env.pvc.RevealArrive(pet.model, set:VectorToWorldSpace(Vector3.new(0.5, 0, 1)), 1.2)
						pcall(env.pvc.PlayRevealBurst, feetOf(pet) + UP, pet.data.Rarity)
						env.pvc.SetRevealPose(pet.model, "hop")
					end)
				end
			end
		end)
		put(p.spout, function()
			env.mark("spout")
			sfx("WindLoop", { Volume = 0.45, Pitch = 1.2 })
			if tier >= 4 and not calm then
				look(shotSpout(i, heroPet, p.name), 0)
				pose("recoil", 0.2) -- arms out, thrown back, looking up
			end
		end)
		put(p.spout + 0.35, function()
			sfx("PetGreet", { Volume = 0.35, Pitch = 1.15 })
		end)
		put(p.spout + 0.9, function()
			sfx("WindLoop", { Stop = true })
		end)
		put(p.name, function()
			env.mark("name")
			local data = dataOf(i)
			if type(data) == "table" then
				local rName, r = rarityOf(tier)
				RescueUI.Fact("name", nameOf(data), tostring(data.Rarity or rName), (PetsConfig.Rarities[data.Rarity] or r).Color)
			end
			sfx("BannerDrop", { Volume = 0.5 })
			zoomFov = MM[50]
			look(shotTwo(i, MM[50], if heroPet then heroPet.ext.Y else nil), if calm or tier < 4 then 0 else 0.25)
			pose(if tier >= 4 then "gasp" else "sitUp", 0.25, outCubic)
			gazeFn = function(): Vector3?
				local h = heroPet
				return if h then set:PointToObjectSpace(feetOf(h)) + UP * (0.6 * h.ext.Y) else nil
			end
		end)
		put(p.odds, function()
			env.mark("odds")
			local data = dataOf(i)
			local n = if type(data) == "table" then shownOf(data) else nil
			if n then
				RescueUI.Fact("odds", n, p.slam - p.odds, function(k: number)
					sfx("TimingTick", { Pitch = 1.1 + 0.12 * k, Volume = 0.3 })
				end)
			end
		end)
		put(p.slam, function()
			env.mark("slam")
			sfx("BannerSlam", { Volume = 0.55 })
			if tier >= 5 then
				sfx("Fanfare", { Volume = 0.5 })
				pose("cheer", 0.25, outBack)
			elseif tier == 4 then
				pose("fistPump", 0.2, outBack)
			end
		end)
		put(p.size, function()
			env.mark("size")
			local data = dataOf(i)
			if type(data) == "table" then
				RescueUI.Fact("size", tostring(data.SizeTier or "Normal"))
			end
			sfx("UIClick", { Volume = 0.4 })
		end)
		put(p.done, function()
			env.mark("factsIn")
		end)
		return list
	end

	-- the whisk-away and the catch (v2-07) --------------------------------------------------------------------------------------
	local caught: { [number]: boolean } = {}
	local caughtAny = false
	local keep: { [number]: boolean } = {} -- the uncorked jars' pets: never part of a catch
	local reaching = false
	local callBackOpen = false
	local function catch(slotsBack: { number }, dataOf: (number) -> any?)
		local n = 0
		local base = standAt
		for k, slot in slotsBack do
			if caught[slot] or keep[slot] then
				continue
			end
			caught[slot] = true
			local p = petOf(slot)
			local data = dataOf(slot)
			if not p and type(data) == "table" then -- never whisked out (a late result): it comes out of the sky
				local m = at(jarPlace(slot) + UP * 28)
				p = spawnPet(data, slot, CFrame.new(m))
			end
			if not p then
				continue
			end
			local pet = p :: Pet
			n += 1
			if pet.hidden then
				hidePet(pet, false)
				env.pvc.MoveRevealPet(pet.model, at(jarPlace(slot) + UP * 26), true)
			end
			local side = if k % 2 == 1 then 1 else -1
			local spot = base + Vector3.new(1.7 * side, 0, -0.5 - 0.5 * k) -- beside and a little behind: the greeting's shot stays clear
			spot = Vector3.new(spot.X, 0, spot.Z)
			flyTo(pet, CFrame.lookAt(spot, Vector3.new(base.X, 0, base.Z + 0.01)), if calm then 0.6 else 0.9, 2, if calm then 0 else 1, function()
				pcall(env.pvc.PlayRevealBurst, feetOf(pet) + UP, pet.data.Rarity)
				env.pvc.SetRevealPose(pet.model, "hop")
			end)
		end
		if n == 0 then
			return
		end
		caughtAny = true
		env.mark("caught")
		pose("throwUp", 0.15, outCubic)
		sfx("CorkPop", { Volume = 0.5, Pitch = 0.7 })
		task.delay(0.36, function()
			if not dead then
				sfx("CorkPop", { Volume = 0.45, Pitch = 0.65 })
			end
		end)
		task.delay(if calm then 0.65 else 0.95, function()
			if dead then
				return
			end
			pose("hugClose", 0.2, outCubic)
			sfx("PetGreet", { Volume = 0.4, Pitch = 1.2 })
			sfx("Fanfare", { Volume = 0.4, Pitch = 1.15 })
			RescueUI.Tag(string.format("+%d PET%s", n, if n == 1 then "" else "S"), Vector2.new(0.42, 0.36), GOLD)
		end)
	end

	-- a paid call-back (CutsceneClient.RescueResult, How "CallBack"): the whisked pets come back down to the player
	function W.CallBack(msg: any)
		if dead or type(msg) ~= "table" or type(msg.Pets) ~= "table" or type(msg.Saved) ~= "table" then
			return
		end
		callBackOpen = false
		local back: { number } = {}
		for _, s in msg.Saved do
			local n = tonumber(s)
			if n then
				table.insert(back, n)
			end
		end
		catch(back, function(slot: number): any?
			return msg.Pets[slot]
		end)
	end

	-- Studio QA seam (CutsceneClient QARescueTap, tools/save_shots.py): "n" taps jar n, "double:n" double-taps it,
	-- "hover:n" holds the mouse over it (0: off), "uncork" (or "save") presses UNCORK, "skip" skips
	local qaUncork: (() -> ())? = nil
	function W.QATap(v: string)
		local double = tonumber(string.match(v, "^double:(%d)$"))
		local hover = tonumber(string.match(v, "^hover:(%d)$") or string.match(v, "^peek:(%d)$")) -- peek: tools/rescue_probe.py
		local n = tonumber(v)
		if J and hover then
			J.ForceHover(if hover == 0 then nil else hover)
		elseif J and double and J.OnTap and J.OnDouble then
			J.OnTap(double)
			J.OnDouble(double)
		elseif J and n and J.OnTap then
			J.OnTap(n)
		elseif (v == "uncork" or v == "save") and qaUncork then
			qaUncork()
		elseif v == "skip" then
			qaSkipped = true
		end
	end

	-- Run: the whole scene. payloadOf() = the run's data once it has come. Returns it under the full wind wipe (the way
	-- home is CutsceneClient's), nil when another reveal took over.
	function W.Run(payloadOf: () -> any): any
		effects(true)
		A = CutsceneArt.Aeolus()
		do -- upright, his front to the player, his face at `face`
			local d = (env.from - face) * Vector3.new(1, 0, 1)
			local base = CFrame.lookAt(face, face + (if d.Magnitude > 0.1 then d.Unit else Vector3.zAxis))
			A.Place(base)
			aeolusAt = base + (face - A.Anchor("Face"))
			A.Place(aeolusAt :: CFrame)
			A.model.Parent = workspace
		end
		if env.stage then
			env.stage.ClearBox(CFrame.new(env.from - UP * 60), Vector3.new(60, 140, 60))
		end
		run(STORM)
		local data = payloadOf()
		if data then
			prepare(data)
		elseif not env.wait(40, function()
			return payloadOf() ~= nil
		end) then
			return nil
		else
			data = payloadOf()
			if not data then
				return nil
			end
			prepare(data)
		end
		-- 1. the storm, the crash, the dazed sit-up: the cues play in Step; a repeat landing may skip to the pick
		if canSkip() then
			skipSign(true)
		end
		if not env.wait(B.pick + 40, function()
			return t >= B.pick or (canSkip() and env.skipped())
		end) then
			return nil
		end
		if t < B.pick and env.skipped() then
			skipSign(false)
			if not skipStorm() then
				return nil
			end
		end
		skipSign(false)
		W.Phase = "pick"
		env.mark("pick")
		sfx("WindHiss", { Stop = true })
		local rewards = if type(payload.Rewards) == "table" then payload.Rewards else {}

		-- 2. the pick (v2-05): never skipped. A tap picks a jar (the camera cuts to the player gripping its cork), UNCORK
		-- (or a second tap on it) sends the pick; the pressure in the jars is the fuse, and the server settles a pick that
		-- never came (its top jar). With the pass or a banked Save All, one jar is the hero and all three are sent.
		local result: any = nil
		local resultAt: number? = nil -- when it came: the CALL BACK window runs from there
		local hero: number? = nil
		local also: { number } = {}
		if offer then
			local maxPicks = math.clamp(math.floor(tonumber(offer.MaxPicks) or 1), 1, #slots)
			local need = if maxPicks == 2 then 2 else 1 -- three = all of them (the pass): the player still picks the one to uncork
			local picks: { number } = {}
			local sent = false
			local pickStart = os.clock()
			local life = tonumber(offer.Expires) or 30
			local deadline = if tonumber(payload.OfferAt) then (tonumber(payload.OfferAt) :: number) + life else pickStart + life
			pressureFn = function(): number
				return clamp((os.clock() - pickStart) / math.max(deadline - pickStart, 1), 0, 1)
			end
			env.ui("SetBars", false)
			RescueUI.Title(if need >= 2 then "PICK 2 JARS!" else "PICK ONE JAR!", if landing <= 1 or offer.Tutorial == true then "The glow shows what's inside!" else nil)
			sfx("BannerSlam", { Volume = 0.45 })
			if dof then
				dof.Enabled = not calm
			end
			look(shotPick, 0)
			local function tierOf(i: number): number
				return math.max(1, math.floor(tonumber(slots[i] and slots[i].Tier) or 1))
			end
			local function send()
				if sent or #picks == 0 then
					return
				end
				sent = true
				qaUncork = nil
				local list: { string } = {}
				local order = table.clone(picks)
				table.sort(order, function(a: number, b: number): boolean
					return tierOf(a) > tierOf(b)
				end)
				hero = order[1]
				for _, s in order do
					table.insert(list, tostring(s))
				end
				if maxPicks >= 3 then -- the pass or a banked Save All: all three, the picked one first
					for s = 1, #slots do
						if not table.find(order, s) then
							table.insert(list, tostring(s))
						end
					end
				else
					for k = 2, #order do
						table.insert(also, order[k])
					end
				end
				env.choose(offer.RunId, list)
				env.mark("choiceSend")
				sfx("UIClick", { Volume = 0.5 })
				sfx("Charge", { Volume = 0.35 })
			end
			qaUncork = send
			local function pickJar(i: number)
				if sent or not slots[i] then
					return
				end
				local k = table.find(picks, i)
				if k then
					return
				end
				if #picks >= need then
					J.SetPicked(table.remove(picks, 1) :: number, false)
				end
				table.insert(picks, i)
				J.SetPicked(i, true)
				sfx("UIClick", { Volume = 0.45 })
				task.delay(0.4, function()
					if not dead then
						sfx("CorkSqueak", { Volume = 0.35, Pitch = 1.3 })
					end
				end)
				env.mark("picked" .. i)
				if #picks >= need then -- the cut: kneeling at the jar, both hands on its cork, UNCORK by them
					local h = picks[#picks]
					zoomFov = MM[35]
					place(kneelBy(h), jarPlace(h))
					pose("gripCork", 0.15)
					look(shotTwo(h, MM[35]), 0)
					gazeFn = nil
					RescueUI.Uncork(handAt(), send, if need >= 2 then 2 else nil) -- follows the hand from the next frame
				end
			end
			J.Awake(true)
			J.OnHover = function(i: number?)
				hovered = i
				if i then
					gazeFn = function(): Vector3?
						return jarPlace(i) + UP * 1.6
					end
				elseif #picks == 0 then
					gazeFn = nil
				end
			end
			J.OnTap = pickJar
			J.OnDouble = function(i: number)
				pickJar(i)
				if table.find(picks, i) and #picks >= need then
					send()
				end
			end
			-- the fuse's last seconds: a heartbeat; a jar already picked uncorks itself just before the server's timeout
			local beatAt = 0
			local autoAt = if env.auto() then pickStart + 2.5 else math.huge
			if not env.wait(life + 15, function(): boolean
				if dead then
					return true
				end
				pushK += ((if hovered and #picks == 0 then 1 else 0) - pushK) * 0.08
				local now = os.clock()
				local pr = (pressureFn :: any)()
				if pr > 0.83 and now >= beatAt and not sent then
					beatAt = now + 0.75 - 0.25 * pr
					sfx("Heartbeat", { Volume = 0.35 + 0.3 * pr })
				end
				if not sent and now >= autoAt then -- QA / AutoTest: the first jar, after a look
					pickJar(1)
					if #picks < need and slots[2] then
						pickJar(2)
					end
					send()
				end
				if not sent and #picks > 0 and now >= deadline - 0.6 then
					send()
				end
				if #picks >= need then
					RescueUI.MoveUncork(handAt())
				end
				result = env.result(offer.RunId)
				if result and not resultAt then
					resultAt = now
				end
				return sent or result ~= nil
			end) then
				return nil
			end
			J.Awake(false)
			J.OnHover, J.OnTap, J.OnDouble = nil, nil, nil
			hovered, gazeFn = nil, nil
			pressureFn = nil
			RescueUI.Title(nil)
			RescueUI.Uncork(nil)
			if dof then
				dof.Enabled = false
			end
			env.ui("SetBars", true)
			for _, i in picks do
				J.SetPicked(i, false)
			end
		end

		-- 3. the uncork (v2-06): the plan by the hero jar's tier; the pop waits for the server's answer
		W.Phase = "uncork"
		local function resultNow(): any?
			if not result and offer then
				result = env.result(offer.RunId)
			end
			if result and not resultAt then
				resultAt = os.clock()
			end
			return result
		end
		local function dataOf(slot: number): any?
			local r = resultNow()
			return if r and type(r.Pets) == "table" then r.Pets[slot] else nil
		end
		local function saved(slot: number): boolean
			local r = resultNow()
			if not r or type(r.Saved) ~= "table" then
				return false
			end
			for _, s in r.Saved do
				if tonumber(s) == slot then
					return true
				end
			end
			return false
		end
		if offer and not hero then -- the timeout (or a Save All bought in the pick): the rarest saved jar is uncorked
			local r = resultNow()
			local best, bestTier = nil, -1
			for _, s in if r and type(r.Saved) == "table" then r.Saved else {} do
				local n = tonumber(s)
				local d = n and dataOf(n)
				local tier = if d then (PetsConfig.Rarities[d.Rarity] or PetsConfig.Rarities.Common).Tier else 0
				if n and slots[n] and tier > bestTier then
					best, bestTier = n, tier
				end
			end
			hero = best
		end
		local heroTier = if hero then math.max(1, math.floor(tonumber(slots[hero] and slots[hero].Tier) or 1)) else 1
		if hero then
			local h = hero :: number
			keep[h] = true
			for _, k in also do
				keep[k] = true
			end
			t = 0
			cues = {}
			-- the plan by the slot's own tier (the server's honest glow): known before the result is here
			local beat = RevealBeats.For(dataOf(h) or { Rarity = (rarityOf(heroTier)), SpeciesId = slots[h].SpeciesId })
			local extra = (PetsConfig.Wake and PetsConfig.Wake.Extra and PetsConfig.Wake.Extra[heroTier]) or 0
			local plan = planFor(heroTier, fakeOut(offer.RunId, heroTier), if beat then beat.Build or 0 else 0, extra)
			run(uncorkCues(h, plan, heroTier, dataOf, also))
			if beat then -- Mythic and up: the set piece builds over the count and lands with it
				for _, c in RevealBeats.Cues(beat, plan.slam, function(): any
					return kitOf((heroPet or pets[1]) :: Pet)
				end) do
					table.insert(cues, c)
				end
				sortCues()
				cue(plan.slam - (beat.Build or 0), function()
					local hp = heroPet
					if hp then
						look(shotBeat(hp, beat, plan.slam), if calm then 1 else 0.6)
					end
				end)
			end
			if canSkip() and heroTier < 5 then
				cue(0.3, function()
					skipSign(true)
				end)
			end
			-- the pop needs the result: until it has come the scene holds on the tugs
			clockCap = if dataOf(h) then nil else plan.pop - 0.02
			if not env.wait(plan.done + 25, function(): boolean
				if clockCap and dataOf(h) then
					clockCap = nil
				end
				return t >= plan.done or (canSkip() and heroTier < 5 and env.skipped() and dataOf(h) ~= nil) -- a skip waits for the pet
			end) then
				return nil
			end
			clockCap = nil
			-- a skip: the end frame at once (the pet out, every fact in)
			if t < plan.done and env.skipped() then
				env.mark("skipUncork")
				wipeTo(1, 0.15)
				if not env.wait(0.18) then
					return nil
				end
				cues = {}
				local d = dataOf(hero :: number)
				if J then
					J.Pop(hero :: number, 1)
					for _, k in also do
						J.Pop(k, 1)
					end
				end
				for _, slot in { hero :: number, table.unpack(also) } do
					local dd = dataOf(slot)
					if type(dd) == "table" and not petOf(slot) then
						local spot = jarPlace(slot) + Vector3.new(-0.9, 0, 2.2)
						local pet = spawnPet(dd, slot, set * CFrame.lookAt(Vector3.new(spot.X, 0, spot.Z), kneelBy(hero :: number)))
						if pet and slot == hero then
							heroPet = pet
						end
					end
				end
				for _, p in pets do -- a pet still flying lands where it was going
					local f = p.fly
					if f and f.goal then
						p.fly = nil
						env.pvc.MoveRevealPet(p.model, set * f.goal, false)
					end
				end
				RescueUI.HideFacts()
				if type(d) == "table" then
					local rName, r = rarityOf(heroTier)
					RescueUI.Fact("name", nameOf(d), tostring(d.Rarity or rName), (PetsConfig.Rarities[d.Rarity] or r).Color)
					local n = shownOf(d)
					if n then
						RescueUI.Fact("odds", n, 0)
					end
					RescueUI.Fact("size", tostring(d.SizeTier or "Normal"))
				end
				zoomFov = MM[50]
				place(kneelBy(hero :: number), jarPlace(hero :: number))
				pose("sitUp", 0.01)
				look(shotTwo(hero :: number, MM[50], if heroPet then heroPet.ext.Y else nil), 0)
				wipeTo(0, 0.25)
			end
			skipSign(false)
			-- a big pet grows out where it landed (SizeBeat), its own beat after the facts
			local hp = heroPet
			if hp and not calm then
				local g = SizeBeat.For(hp.data, calm)
				if g then
					SizeBeat.Play(g, { data = hp.data, model = hp.model, pvc = env.pvc, stage = env.stage, sfx = sfx, ui = env.ui, calm = calm })
					look(shotGrow(hp), 0.35)
					if not env.wait(g.Secs + 0.3) then
						return nil
					end
				end
			end
			-- the end frame holds a moment; a repeat landing may tap on
			if canSkip() then
				skipSign(true)
			end
			if not env.wait(if env.hold > 0 then env.hold else 0.7, function()
				return canSkip() and env.skipped()
			end) then
				return nil
			end
			skipSign(false)
			RevealBeats.Stop(0.5)
		elseif not offer then
			-- no offer (an old save's landing): the rolled pets come out of the jars' places to the player
			local list = if type(payload.RolledPets) == "table" then payload.RolledPets else {}
			place(KNEEL, KNEEL + Vector3.new(1, 0, 0))
			pose("stand", 0.2)
			for k, d in list do
				if type(d) == "table" and type(d.SpeciesId) == "string" and k <= 3 then
					local spot = site.Jars[k] + Vector3.new(-2, 0, 2)
					local pet = spawnPet(d, k, set * CFrame.lookAt(spot, KNEEL))
					if pet then
						heroPet = heroPet or pet
						pcall(env.pvc.PlayRevealBurst, feetOf(pet) + UP, d.Rarity)
					end
				end
			end
			if not env.wait(1.2) then
				return nil
			end
		end

		-- 4. the whisk-away (v2-07): the jars not uncorked blow their own corks, their pets spiral away looking back.
		-- The unsaved ones may be called back (CALL THEM BACK by the raised hand, then docked); saved ones (the pass, a
		-- banked Save All) come back down by themselves. Never skipped.
		local gone: { number } = {}
		local extra: { number } = {}
		if offer and J then
			for s = 1, #slots do
				if s ~= hero and not table.find(also, s) then
					if saved(s) then
						table.insert(extra, s)
					else
						table.insert(gone, s)
					end
				end
			end
		end
		RescueUI.HideFacts()
		gazeFn = nil
		if #gone + #extra > 0 then
			W.Phase = "whisk"
			t = 0
			cues = {}
			local away = {}
			for _, s in gone do
				table.insert(away, s)
			end
			for _, s in extra do
				table.insert(away, s)
			end
			local c = Vector3.zero
			for _, s in away do
				c += jarPlace(s)
			end
			c /= #away
			local base = standAt
			local offerBack = offer.SaveAllOffered == true and offer.Tutorial ~= true and #gone > 0
			env.mark("whisk")
			local list: { { any } } = {}
			table.insert(list, { 0, function()
				-- wide, knee high: the player whips round at the first pop
				look(function(): (CFrame, number)
					return framed(base + Vector3.new(-1.5, 1.3, 11), (base + c) / 2 + Vector3.new(0, 1.6, 0), MM[24], 0.5), MM[24]
				end, 0)
				pose("stand", 0.2)
				faceDir(c.X - base.X, c.Z - base.Z, 0.25)
			end })
			for k, s in away do
				table.insert(list, { if k == 1 then 0.12 else 0.27, function()
					env.mark("whiskPop" .. k)
					if J then
						J.Pop(s, 1.4)
					end
					sfx("CorkPop", { Volume = 0.55, Pitch = 1 + 0.06 * k })
					local d = dataOf(s) or { SpeciesId = slots[s].SpeciesId, Rarity = rarityOf(tonumber(slots[s].Tier) or 1), SizeTier = slots[s].SizeTier, Scale = slots[s].Scale }
					local m = J and J.MouthAt(s) or at(jarPlace(s) + UP * 2.8)
					local pet = petOf(s) or spawnPet(d, s, CFrame.new(m))
					if pet then
						spiral(pet, m, if calm then 1.6 else 1.9)
					end
				end })
			end
			table.insert(list, { 0.5, function()
				look(function(): (CFrame, number) -- low behind the player, up at the pets spiralling away
					return framed(base + Vector3.new(-3.6, 1.0, 5.0), c + Vector3.new(0, 7 + 6 * smooth((t - 0.5) / 1.2), 0), MM[24], 0.5), MM[24]
				end, if calm then 0 else 0.2)
				sfx("WindLoop", { Volume = 0.5, Pitch = 1.1 })
			end })
			table.insert(list, { 0.95, function()
				sfx("PetGreet", { Volume = 0.3, Pitch = 0.8 })
				task.delay(0.15, function()
					if not dead then
						sfx("PetGreet", { Volume = 0.25, Pitch = 0.75 })
					end
				end)
			end })
			table.insert(list, { 1.2, function()
				look(function(): (CFrame, number) -- low in front: the raised hand
					local fwd = Vector3.new(-sin(turn + PI), 0, -cos(turn + PI))
					local eye = base + fwd * 9 + Vector3.new(1.2, 1.2, 1.4) -- the whole reaching figure and the sky above it
					return framed(eye, base + Vector3.new(0, 3.0, 0), MM[28], 0.42), MM[28]
				end, 0)
				pose("reachUp", 0.2, outCubic)
				reaching = true
			end })
			table.insert(list, { 1.36, function()
				-- the server's window runs from its result; a purchase after it is banked for the next landing
				local left = (tonumber(PetsConfig.Rescue.CallBack) or 20) - (os.clock() - (resultAt or os.clock())) - 0.5
				if offerBack and left >= 2 then
					env.mark("callBack")
					callBackOpen = true
					sfx("Notify", { Volume = 0.5 })
					RescueUI.ShowCallBack(left, env.buy, handAt())
				end
				if #extra > 0 then -- saved all along: they come back down by themselves
					catch(extra, dataOf)
				end
			end })
			table.insert(list, { 1.9, function()
				sfx("WindLoop", { Stop = true })
			end })
			table.insert(list, { WHISK, function()
				env.mark("whiskEnd")
				if reaching and not caughtAny then
					pose("stand", 0.35) -- the hand drops
				end
				reaching = false
				if callBackOpen then
					RescueUI.DockCallBack()
				end
				if heroPet then
					env.pvc.SetRevealPose((heroPet :: Pet).model, "nuzzle", 0.3)
				end
			end })
			run(list)
			if not env.wait(WHISK + (if #extra > 0 then 1.4 else 0.3)) then
				return nil
			end
		end

		-- 5. the greeting (v2-08): the saved pet runs into a hug while the run's money and distance count up
		W.Phase = "greet"
		t = 0
		cues = {}
		env.light(nil, 0.6)
		local base = standAt
		local hp = heroPet
		local finalS = math.floor(tonumber(payload.FinalS) or 0)
		local prevBest = tonumber(rewards.PrevBest)
		local best = prevBest ~= nil and finalS > (prevBest :: number) and finalS > 0
		env.mark("greet")
		if canSkip() then
			skipSign(true)
		end
		local side = greetSide(hp, base)
		local left = Vector3.new(-side.Z, 0, side.X) -- the screen's left, seen from the greeting's camera
		local list: { { any } } = {
			{ 0, function()
				faceDir(left.X + 0.8 * side.X, left.Z + 0.8 * side.Z, 0.3) -- toward the pet, turned a little to the camera
				pose("hugLow", 0.25, outCubic)
				State.WakePose = "ride"
				look(shotGreet(hp, base, side), 0)
				if hp then
					-- beside the player on screen (v2-08: the pet near left, the player kneeling right); straight in front
					-- of the player it hid them, and at 1.1 + 0.35 x its length a 5-stud robin still hid their face
					-- (2026-12-19 captures)
					local spot = base + left * (1.4 + 0.6 * hp.len) + side * 0.7
					env.pvc.SetRevealPose(hp.model, "stand", 0.1)
					local walk = env.pvc.RevealWalkTo(hp.model, at(Vector3.new(spot.X, 0, spot.Z)), 1.4, at(Vector3.new(base.X, 0, base.Z)))
					if walk > 0.6 then
						env.pvc.RevealWalkTo(hp.model, at(Vector3.new(spot.X, 0, spot.Z)), walk / 0.6, at(Vector3.new(base.X, 0, base.Z)))
					end
					sfx("PetGreet", { Volume = 0.35 })
				end
			end },
			{ 0.6, function()
				pose("hugClose", 0.2, outCubic)
				if hp then
					env.pvc.SetRevealPose(hp.model, "nuzzle", 0.25)
					sfx("PetGreet", { Volume = 0.4, Pitch = 1.25 })
				end
			end },
			{ 1.2, function()
				env.mark("money")
				local cash = tonumber(rewards.Stardust) or 0
				if cash > 0 then
					RescueUI.Run("money", cash)
					sfx("CoinGain", { Volume = 0.45 })
				end
			end },
			{ 1.8, function()
				env.mark("distance")
				RescueUI.Run("distance", finalS)
				for k = 0, 2 do
					task.delay(0.12 * k, function()
						if not dead then
							sfx("TimingTick", { Volume = 0.28, Pitch = 1.1 + 0.1 * k })
						end
					end)
				end
			end },
		}
		if best then
			table.insert(list, { 2.47, function()
				env.mark("best")
				RescueUI.Run("best")
				sfx("BannerSlam", { Volume = 0.5 })
				sfx("Fanfare", { Volume = 0.45 })
				pose("fistPump", 0.2, outBack)
			end })
		end
		run(list)
		if not env.wait(GREET + (if env.hold > 0 then env.hold else 0), function()
			return canSkip() and env.skipped()
		end) then
			return nil
		end
		local skippedHome = canSkip() and env.skipped()
		skipSign(false)

		-- the first time in a section: its card, before the way home
		local bt = payload.Breakthrough
		if not skippedHome and type(bt) == "table" and (tonumber(bt.ZoneId) or 0) >= 2 then
			env.mark("milestone")
			env.ui("ShowMilestone", bt)
			sfx("RevealLegendary")
			pcall(env.pvc.PlayRevealBurst, bodyPos + UP * 3, "Legendary")
			if not env.wait(2.5) then
				return nil
			end
			env.ui("HideMilestone")
		end

		-- 6. the tailwind (v2-09): the jar's wind curls round the player, the feathers grow back, a wave, up and away
		W.Phase = "home"
		t = 0
		cues = {}
		RescueUI.HideRun()
		env.mark("tailwind")
		run({
			{ 0, function()
				pose("stand", 0.3)
				State.WakePose = "idle"
				faceDir(0, 1, 0.4)
				look(shotOrbit(standAt), 0)
				if J and hero then
					J.Spout(hero :: number, true, 9)
				end
				sfx("WindLoop", { Volume = 0.3 })
			end },
			{ 0.18, function()
				sfx("WingCrystal", { Volume = 0.45 })
				pcall(env.pvc.PlayRevealBurst, bodyPos + UP * 1.5, "Rare") -- the feathers grow back in a sparkle
			end },
			{ 0.6, function()
				State.WakePose = "hover"
				sfx("WingFlapBig", { Volume = 0.45 })
				pose("greetHigh", 0.25, outCubic)
				waveAt = total
			end },
			{ 0.81, function()
				sfx("LaunchWhoosh", { Volume = 0.35 })
			end },
			{ 1.3, function()
				env.mark("wipe")
				sfx("Whirl", { Volume = 0.55 })
				wipeTo(1, 0.3)
			end },
		})
		UITheme.animate(kLift, 1.6, function(u: number)
			if not dead then
				lift = if calm then 0 else 5 * smooth((u * 1.6 - 0.6) / 1)
			end
		end)
		if skippedHome then -- a tap in the greeting: straight under the wipe
			cues = {}
			sfx("Whirl", { Volume = 0.55 })
			wipeTo(1, 0.25)
			if not env.wait(0.3) then
				return nil
			end
		elseif not env.wait(HOME + 0.1, function()
			return wipe >= 0.999
		end) then
			return nil
		end
		env.mark("home")
		sfx("WindLoop", { Stop = true })
		W.Phase = "done" -- Stop leaves the full wipe up: CutsceneClient unwinds it over the hub
		return payload
	end

	function W.Stop()
		if dead then
			return
		end
		dead = true
		effects(false)
		RevealBeats.Stop(0)
		SizeBeat.Stop()
		dazed(false)
		if featherHost then
			featherHost:Destroy()
		end
		if A then
			A.Destroy()
			A = nil
		end
		if J then
			J.Destroy()
			J = nil
		end
		WakeSets.Hide()
		RescueUI.Hide(true, W.Phase == "done")
		for _, k in { "FallWind", "WindLoop", "WindHiss", "AmbienceHub" } do
			sfx(k, { Stop = true })
		end
		State.WakePose, State.FallVel, State.BodyPosed, State.TrainFlapAt, State.TrainAmp = nil, nil, nil, nil, nil
		gazeFn = nil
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
	look(shotLooms, 0)
	if env.camera and type(env.camera.SetCutsceneShot) == "function" then
		env.camera.SetCutsceneShot({ Focus = env.from, Yaw = 0, Distance = 12, Height = 4, Drive = drive })
	end
	return W
end

return M
