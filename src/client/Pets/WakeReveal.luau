--!strict
-- WakeReveal (2026-12-20, the after-fall story from the owner's v3 storyboards qa/canvas/10-motion-storyboards/v3-01 to
-- v3-11; owner: "It doesnt really make sense for a jar to be there ... the storyline is kind of hard to follow", then
-- "storm clouds"): the landing told as one story, one caption per beat. Out of stamina, the player glides with three
-- wild sky pets; thunder, and Aeolus the storm god rises behind them, breathes in and drags the pets into his storm,
-- where three little storm clouds swallow them (Pets/StormClouds). The player dashes after them; Aeolus puffs up and
-- blows, and the blast knocks the player out of the sky and takes his own clouds down with them. A grab at the gold
-- cloud misses (its lightning zaps the hand), the player crashes into a pile of the section's soft cover (Pets/WakeSets)
-- and the clouds thud down round it, one, two, three. Dazed, the player sits up, kneels by them and sees the clue: each
-- cloud's lightning and glow show its pet's real rarity colour (faint at rest, bright under the hover) round the pet's
-- black shape in its hollow. One tap picks a cloud; the player hops over to it and swipes the storm away (a tap or swipe
-- anywhere is one swipe, 1.5 s without one swipes by itself): one swipe for a Common, a swipe and a backhand for a Rare,
-- and a held push for an Epic, a third swipe for a Legendary, and now and then a fake-out where the cloud swells and its
-- lightning climbs past the true colour while the player shields, then settles back before the last swipe (never a
-- different final rarity). The freed pet lands in front and its name, odds and size come up one by one. The wind takes
-- the other clouds up and away (CALL THEM BACK beside them), the saved pet runs into a hug while the run's money and
-- distance count up, and the tailwind lifts the player home under a wind wipe.
-- The owner's standard (the Wing Forge's admire sequence): the body acts and looks, the camera follows the acting, the
-- facts come one by one on their beats. Reduced Motion keeps the story with cuts and still shots: no shake, flash,
-- hitstop, push or orbit of its own.
-- CutsceneClient owns the token, the offer's result, the purchase and the way home: it calls Step(dt) in its render
-- step and Pose() in PreSimulation, and runs Run(), which returns under the full wind wipe (then ReturnToHub).
-- Set space (WakeSets): origin = the crash pile, -Z away from the camera, +X the clouds' side. The fall frame (off()):
-- the stall's own heading, -Z ahead, +Z back toward Aeolus.
-- Time: seconds from the end of FlightClient's 0.3 s stall, so each beat in B is its board time - 0.3.
-- Landings 1 to 3 (offer.Landing) play whole; from the 4th a skip sign takes the storm to the pick, the clear to its end
-- frame and the greeting home. The pick never skips, a Legendary's clear is never cut short, and the wind taking the
-- other clouds with its CALL BACK always plays. The captions show on every landing (owner, 2026-12-20).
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
local StormClouds = require((script.Parent :: Instance):WaitForChild("StormClouds", 10) :: ModuleScript) :: any
local CutsceneArt = require((script.Parent :: Instance):WaitForChild("CutsceneArt", 10) :: ModuleScript) :: any
local RevealBeats = require((script.Parent :: Instance):WaitForChild("RevealBeats", 10) :: ModuleScript) :: any
local SizeBeat = require((script.Parent :: Instance):WaitForChild("SizeBeat", 10) :: ModuleScript) :: any

local M = {}

local rad, sin, cos, exp, clamp, PI = math.rad, math.sin, math.cos, math.exp, math.clamp, math.pi
local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local GOLD = Color3.fromRGB(255, 205, 90)
-- the boards' lenses (mm) as vertical fields of view
local MM = { [20] = 62, [24] = 53, [28] = 46, [35] = 38, [50] = 27, [65] = 21, [85] = 16 }
-- the beats up to the pick (v3-01 to v3-05), scene seconds
local B = { pets = 0.2, thunder = 1.1, looms = 1.7, suck = 2.5, swallow = 3.3, chase = 4.0, puff = 4.7, blow = 5.15, fall = 5.55,
	grab = 6.45, crash = 7.1, impact = 7.4, thud = 7.6, sitUp = 8.4, listen = 9.1, clue = 9.7, flares = 10.7, hover = 11.7, pick = 12.5 }
local THUDS = { 7.74, 7.94, 8.14 } -- the clouds thud down round the pile one after another (v3-04)
local KNEEL = Vector3.new(-1.6, 0, 6.6) -- where the player kneels for the clue and stands for the pick (set space): left of the clouds
local DROP = 20 -- studs over the pile when the picture cuts to the crash site
local WHISK, GREET, HOME = 2.8, 3.0, 1.6 -- the wind taking the other clouds (unpaid), the greeting, the tailwind to the full wipe
local LENS42 = 2 * math.deg(math.atan(12 / 42)) -- the boards' push from 35 to 42 mm (a held push, a fake-out)
local LENS32 = 2 * math.deg(math.atan(12 / 32)) -- the pick's push toward a hovered cloud (28 to 32 mm)
local VIS = 1 - 2 * 0.09 -- the frame's height between RevealUI's letterbox bars (BAR_H 0.09 top and bottom)
-- the most of the frame's height a freed pet's burst may fill (PetVFX's cover): 2026-12-20, a Legendary landing 9 studs
-- from the two-shot's lens threw its fireball and gold stars across the whole frame for half a second
local COVER = 0.6
-- one caption per story beat (RescueUI.Caption, top centre), on every landing (owner, 2026-12-20)
local SAY = { pets = "Wild sky pets!", down = "The wind knocks you down!", fell = "The storm clouds fell too!",
	clue = "Lightning colour shows how rare!", clear = "Swipe the storm away!", saved = "You saved a pet!",
	home = "The tailwind takes you home!" }
local CRACKLE = { 1, 1, 1.2, 1.2, 1.4, 1.4 } -- CloudCrackle's pitch by tier (StormClouds' own)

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

-- the clear by the cleared cloud's tier (boards v3-07a/b/c), seconds from the wind-up: hits = when each swipe starts (a
-- swipe waits for the player's tap or swipe, 1.5 s at most, while the scene's clock holds; it lands 0.14 s later),
-- hold = a held push (Epic, a Legendary without a fake-out, Mythic and up), climb / stall / settle = a fake-out (the cloud
-- swells and its lightning climbs to the next tier's colour, stalls, settles back on the true one before the last swipe),
-- pop = the cloud bursts, freed = the pet lands in front, name, odds (slam = the number lands), size, done = all facts in;
-- lens = the two-shot's push to the pop (fov)
local function planFor(tier: number, fake: boolean, build: number, extra: number): any
	local p: any
	if fake then -- Rare to Legendary, now and then (fakeOut): three swipes round the fake-out (v3-07c)
		p = { hits = { 0.45, 0.9, 3.0 }, climb = 1.35, stall = 2.05, settle = 2.55, pop = 3.14, freed = 3.45, name = 4.15, odds = 4.65,
			slam = 5.1, size = 5.25, done = 5.75, lens = { MM[35], LENS42 } }
	elseif tier >= 5 then -- Legendary and up: a swipe, a backhand, the held push and a third swipe
		p = { hits = { 0.45, 0.9, 1.95 }, hold = 1.35, pop = 2.09, freed = 2.45, name = 3.1, odds = 3.6, slam = 4.05, size = 4.2, done = 4.7,
			lens = { MM[35], LENS42 } }
	elseif tier == 4 then -- Epic: a swipe, a backhand and the held push that bursts it (v3-07b)
		p = { hits = { 0.45, 0.9 }, hold = 1.35, pop = 1.95, freed = 2.35, name = 2.85, odds = 3.35, slam = 3.7, size = 3.85, done = 4.35,
			lens = { MM[35], LENS42 } }
	elseif tier == 3 then -- Rare: a swipe and a backhand
		p = { hits = { 0.45, 0.9 }, pop = 1.04, freed = 1.35, name = 1.85, odds = 2.35, slam = 2.7, size = 2.85, done = 3.35,
			lens = { MM[35], MM[35] } }
	else -- Common, Uncommon: one swipe (v3-07a)
		p = { hits = { 0.45 }, pop = 0.54, freed = 0.75, name = 1.35, odds = 1.85, slam = 2.2, size = 2.35, done = 2.85, lens = { MM[35], MM[35] } }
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
	local from: any, cur: any, goal: any = {}, table.clone(BodyPose.Get("sputter", rig)), BodyPose.Get("sputter", rig)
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
			-- a little while gliding with the pets, harder in the blast, flailing in the fall; the grab's reach stays readable
			local k = if t < B.blow then 0.15 elseif t < B.fall then 0.6 elseif t < B.grab then 1 else 0.35
			local a, l = sin(2 * PI * 2.6 * total), sin(2 * PI * 2.1 * total)
			add.LArm = Vector3.new(40 * a, 0, 18 * sin(2 * PI * 1.7 * total)) * R * k
			add.RArm = Vector3.new(-40 * a, 0, -18 * sin(2 * PI * 1.5 * total + 1)) * R * k
			add.LLeg, add.RLeg = Vector3.new(-30 * l * R * k, 0, 0), Vector3.new(30 * l * R * k, 0, 0)
			add.Neck = Vector3.new(8 * sin(2 * PI * 1.2 * total), 14 * sin(2 * PI * 0.8 * total), 0) * R * k
		elseif mode == "crash" then
			local legs, arm, head = total - (twitchAt.legs or -9), total - (twitchAt.arm or -9), total - (twitchAt.head or -9)
			if legs >= 0 and legs < 0.35 then -- the first cloud's thud: the legs flinch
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
	local aeolusAt: CFrame? = nil -- his place once he has risen
	local face = off(0, 10, 34) -- where his face hangs: behind the player (+Z) and above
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

	-- the crash site, the clouds, the pets ---------------------------------------------------------------------------------------
	local site: any = nil
	local land = 1.25
	local J: any = nil -- StormClouds
	local slots: { any } = {}
	local top = 1 -- the slot of the rarest pet (the first on a tie): the gold cloud the falling player grabs at
	local cloudFall: { [number]: { at: number, h: number } } = {} -- each cloud's drop onto its place (t), once over the site
	-- the clouds the wind takes: back out of the way as the player walks to the picked one (total), then up and away (v3-08)
	local drift: { [number]: { back: number, up: number?, side: number? } } = {}
	local ready = false
	local zoneId = 1
	local pets: { Pet } = {}
	local wild: { [number]: Model } = {} -- the three wild sky pets of v3-01 and v3-02, until the clouds swallow them
	local wildAt = math.huge -- when they fly in (t)
	local function cloudPlace(i: number): Vector3
		return if J and J.Place[i] then J.Place[i] else Vector3.new(2.2 + 3.8 * (i - 1), 0, 6)
	end
	-- a drifting cloud also leaves the player's line (2026-12-20: in the v6 whisk the one beside the cleared cloud hung
	-- straight behind the player and the freed pet): the clouds left of cloud h go further left, the others a little right
	local function driftSide(s: number, h: number): number
		return if cloudPlace(s).X < cloudPlace(h).X then -4.6 else 1.2
	end
	local function tierOf(i: number): number
		return math.max(1, math.floor(tonumber(slots[i] and slots[i].Tier) or 1))
	end
	local function crackPitch(i: number): number
		return CRACKLE[math.min(tierOf(i), #CRACKLE)] or 1.4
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
	-- how high a pet's top stands over the set's ground: a flyer hovers over its pivot, so its box, never less than ext.Y
	-- (2026-12-20: the v6 sheets cut a hovering Golden Robin's head at the top edge in the facts and the greeting)
	local function topOf(p: Pet): number
		local ok, cf, size = pcall(function()
			return p.model:GetBoundingBox()
		end)
		local top = if ok then set:PointToObjectSpace(cf.Position).Y + 0.5 * size.Y else 0
		return math.max(p.ext.Y, top + 0.2)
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
	-- a wild pet gone once its cloud has closed round it (its black shape stays in the cloud's hollow)
	local function dropWild(i: number)
		local m = wild[i]
		if m then
			wild[i] = nil
			env.pvc.RemoveRevealPet(m)
		end
	end
	-- a flight: from where the pet is to `goal` (set space, on the ground) over `dur`, `h` studs over the straight line,
	-- spinning `spin` turns; landing = what happens on arrival
	local function flyTo(p: Pet, goal: CFrame, dur: number, h: number, spin: number, landing: (() -> ())?)
		p.fly = { from = p.model:GetPivot(), goal = goal, at = total, dur = math.max(dur, 0.05), h = h, spin = spin, landing = landing }
	end
	local function stepFlights()
		for _, p in pets do
			local f = p.fly
			if not f or p.hidden then
				continue
			end
			local u = clamp((total - f.at) / f.dur, 0, 1)
			local goal = set * f.goal
			local pos = f.from.Position:Lerp(goal.Position, smooth(u)) + UP * (f.h * 4 * u * (1 - u))
			local yaw = (1 - u) * f.spin * 2 * PI
			local fw = goal.LookVector
			local cf = CFrame.lookAt(pos, pos + Vector3.new(fw.X, 0, fw.Z)) * CFrame.Angles(0, yaw, 0)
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
	-- `also` = more points the eye must see (a two-shot's cloud and player: the 2026-12-19 capture hid jar 3 behind a column);
	-- `slide` = studs the camera then moves to its right (framed's), tested where the camera ends up: a one-stud slide
	-- after the turn put a column back in front of jar 3; `ways` = the turn directions tried (1 = round to the camera's
	-- right, -1 = to its left; default both, right first)
	local function blockedAt(e: Vector3, aim: Vector3, also: { Vector3 }?, slide: number?): boolean
		if slide and slide ~= 0 then
			e += CFrame.lookAt(e, aim).RightVector * slide
		end
		for _, o in (if site then site.Blocks or {} else {}) do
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
	local function clearEye(eye: Vector3, aim: Vector3, also: { Vector3 }?, slide: number?, ways: { number }?): Vector3
		if not blockedAt(eye, aim, also, slide) then
			return eye
		end
		local rel = eye - aim
		for k = 1, 12 do
			for _, s in ways or { 1, -1 } do
				local e = aim + CFrame.Angles(0, s * rad(10 * k), 0) * rel
				if not blockedAt(e, aim, also, slide) then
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
	-- how far back from `aim` along `back` (set space) the eye must stand for every point of `pts` to sit inside the frame
	-- between the letterbox bars at lens `fov`, with a tenth of the half frame spare; `tall` only has to fit top to bottom
	local function fitBack(aim: Vector3, back: Vector3, fov: number, pts: { Vector3 }, tall: { Vector3 }?): number
		local f = -back.Unit
		local r = f:Cross(UP).Unit
		local u = r:Cross(f)
		local tv = 0.9 * VIS * math.tan(rad(fov) / 2)
		local th = 0.9 * math.tan(rad(fov) / 2) * aspect()
		local d = 0
		for _, p in pts do
			local q = p - aim
			d = math.max(d, math.max(math.abs(q:Dot(u)) / tv, math.abs(q:Dot(r)) / th) - q:Dot(f))
		end
		for _, p in tall or {} do
			local q = p - aim
			d = math.max(d, math.abs(q:Dot(u)) / tv - q:Dot(f))
		end
		return d
	end

	-- the storm's paths (fall frame offsets from env.from) ---------------------------------------------------------------------
	local function offV(v: Vector3): Vector3
		return env.from + fallRot * v
	end
	-- the player's path, the bob left out: gliding, the dash after the clouds (v3-02), knocked back by the blast and falling
	local function skyAt(s: number): Vector3
		if s < B.blow then
			return Vector3.new(0, -0.2 * s, 5 * smooth((s - B.chase) / (B.blow - B.chase)))
		end
		local u = s - B.blow
		return Vector3.new(0, -0.2 * B.blow - 0.92 * fallen(u), 5 - 16 * (1 - exp(-2.4 * u)))
	end
	-- the wild pets beside the player, on the screen's right (v3-01), then out ahead of them toward the storm (v3-02),
	-- where Aeolus' breath drags them back, swirling, until the clouds close round them
	-- (2026-12-20: lower, spread and nearer the camera than the first cut, where the air gait's lift put the robin on the
	-- top edge and the piglet behind the right wing; ahead of the player toward the screen's centre, never behind them)
	local WILD = { Vector3.new(-4.2, -2.9, -2.4), Vector3.new(-6.3, -2.3, -1.4), Vector3.new(-8.2, -3.2, -0.4) }
	local AHEAD = { -5, -2.5, 0 }
	local LOOMY = { 4.0, 4.6, 5.2 } -- ahead and above the player's wings, so the wide from behind sees them (v3-02)
	local function wildPos(i: number, s: number): Vector3
		local w = WILD[i] or WILD[1]
		local v = w
		local suck = 0
		if s < B.looms then
			local u = (s - wildAt) / 0.7
			if u < 1 then -- they swoop in from past the camera's right
				v = w + Vector3.new(-9, 1.5, -4) * (1 - smooth(u))
			end
		else
			suck = smooth((s - B.suck) / (B.swallow - B.suck))
			v = Vector3.new((AHEAD[i] or 0) * (1 - 0.3 * suck), (LOOMY[i] or 4.6) + 1.5 * suck, 5 + 7 * suck * suck)
			if not calm and suck > 0 then
				local a = s * 7 + i * 2.1
				v += Vector3.new(cos(a), sin(a), 0) * (2.8 * suck * (1 - suck))
			end
		end
		if not calm then
			v += Vector3.new(0, 0.25 * sin(total * 2.4 + i * 2.1) * (1 - suck), 0)
		end
		return offV(skyAt(s) + v)
	end
	-- where cloud i is in the storm (world, its pivot): closed round its pet, carried off to hang before Aeolus, blown
	-- down with the player, the gold one just out of reach in the grab
	local BESIDE = { Vector3.new(-1.5, 3.0, 2.8), Vector3.new(-2, -2.8, 1.6) } -- the others' spots beside the falling player
	local function heldAt(i: number): Vector3
		local x = 4.2 * (i - (#slots + 1) / 2)
		return if aeolusAt then (aeolusAt :: CFrame) * Vector3.new(x, 18, -13) else face + fallRot * Vector3.new(x, -13, -4)
	end
	local function besideAt(i: number): Vector3 -- fall frame, from the player
		if i == top then
			if t >= B.grab then -- close to the reaching hand, then slipping away
				local g = smooth((t - B.grab - 0.3) / 0.4)
				return Vector3.new(-0.5, 1.4 + 1.4 * g, -2.6 - 1.6 * g)
			end
			return Vector3.new(-1, 1.8, -3.4)
		end
		return BESIDE[if i < top then i else i - 1] or BESIDE[1]
	end
	local function skyCloud(i: number): CFrame
		local c = wildPos(i, math.min(t, B.swallow)) + UP * 0.2 -- round its pet
		local spin = CFrame.new()
		if t >= B.blow then
			local u = smooth((t - B.blow) / (B.fall - B.blow))
			c = heldAt(i):Lerp(bodyPos + fallRot * besideAt(i), u)
			if not calm then -- tumbling in the blast
				spin = CFrame.Angles(0.5 * sin(total * 2 + i) * u, (total * 1.6 + i) * u, 0.4 * sin(total * 1.7 + i) * u)
			end
		elseif t >= B.chase then
			c = c:Lerp(heldAt(i), smooth((t - B.chase) / (B.puff - B.chase)))
			if not calm then
				c += UP * (0.3 * sin(total * 1.8 + i))
			end
		end
		local fw = fallRot.LookVector -- its hollow toward the player
		return CFrame.lookAt(c, c + Vector3.new(fw.X, 0, fw.Z)) * spin * CFrame.new(0, -1.15, 0)
	end

	-- a world point on screen (0..1), held to the middle of the screen (CALL THEM BACK beside the clouds)
	local function screenOf(p: Vector3): Vector2
		local cam = workspace.CurrentCamera
		if cam then
			local q, on = cam:WorldToViewportPoint(p)
			local vp = cam.ViewportSize
			if on and vp.X > 0 then
				return Vector2.new(clamp(q.X / vp.X, 0.28, 0.72), clamp(q.Y / vp.Y, 0.3, 0.72))
			end
		end
		return Vector2.new(0.5, 0.6)
	end

	-- the storm's shots (v3-01 to v3-05): each holds the whole body and the whole cloud, 9 studs or more from both
	-- (2026-12-20 v3-report: the old tumble close-up was unreadable and the crash put the body across the whole frame)
	local function pathAt(): Vector3
		return offV(skyAt(t))
	end
	local function shotFly(): (CFrame, number) -- ahead of the player and a little below, back at them, the pets on the right
		local p = pathAt()
		return CFrame.lookAt(p + fallRot * Vector3.new(-2, -1.5, -11), p + fallRot * Vector3.new(-3, 0.4, 0)), MM[28]
	end
	-- wide from behind the group, easing from 24 to 28 mm: the player's back small on the left third, the pets ahead,
	-- Aeolus whole in the middle distance (2026-12-20: the first cut sat low right behind the player, whose back hid him)
	local function shotLooms(): (CFrame, number)
		local fov = if calm then MM[24] else MM[24] + (MM[28] - MM[24]) * smooth((t - B.looms) / (B.swallow - B.looms))
		-- far back and above: the wings span about 16 studs, so any nearer camera puts one across the frame
		return CFrame.lookAt(pathAt() + fallRot * Vector3.new(-7, 8, -22), face - UP * 4), fov
	end
	local function shotSwallow(): (CFrame, number) -- medium on the clouds closing round the pets, the player out of frame
		local p = pathAt()
		return CFrame.lookAt(p + fallRot * Vector3.new(3.25, 7.7, 2), p + fallRot * Vector3.new(-1.75, 6.7, 12.5)), MM[35]
	end
	local function shotChase(): (CFrame, number) -- the reverse, high over Aeolus' shoulder, down at the player dashing after them
		return CFrame.lookAt(off(9, 14, 40), pathAt() + UP * 0.5), MM[50]
	end
	local function shotSide(): (CFrame, number) -- side on and wide: Aeolus and his clouds on the left, the player on the right
		return CFrame.lookAt(off(26, 3, 19), off(0, 3, 19)), MM[28]
	end
	local function shotFall(): (CFrame, number) -- side on, falling with the player, the clouds tumbling alongside
		return CFrame.lookAt(bodyPos + fallRot * Vector3.new(14, 2, 3), bodyPos + fallRot * Vector3.new(0, 0.3, -0.5)), MM[24]
	end
	local function shotGrab(): (CFrame, number) -- a side-on medium: the whole reaching body and the gold cloud slipping away
		return CFrame.lookAt(bodyPos + fallRot * Vector3.new(22, 1.6, -2), bodyPos + fallRot * Vector3.new(-0.25, 1.05, -1.7)), MM[35]
	end
	local function shotCrash(): (CFrame, number) -- down over the pile from high up: the body drops away into it, the clouds after it
		return set * CFrame.lookAt(Vector3.new(0.5, land + DROP + 18, 5), Vector3.new(0.3, land, -0.5)), MM[28]
	end
	local function shotWideLow(): (CFrame, number) -- wide, knee high: the pile on the left, the clouds thudding down on the right
		return framed(Vector3.new(3.5, land + 1.6, 21), Vector3.new(4, land + 1.8, 1.5), MM[24]), MM[24]
	end
	-- eye level in front of the pile, medium (v3-04): the sitting player whole with head room, from a little left so the
	-- clouds stand beside them, and the clouds round them whole top to bottom (2026-12-20: from 12.5 studs straight in
	-- front the near clouds' lower halves were under the frame); the far cloud may leave by the right edge
	local function shotDazed(): (CFrame, number)
		local aim, back = Vector3.new(2.4, land + 0.4, 2.8), Vector3.new(-0.35, 0.22, 1).Unit
		local pts = { Vector3.new(0, land + 0.95 * standY + 0.5, 0), Vector3.new(-1.2, land - 0.35, 0.6), Vector3.new(1.2, land - 0.35, 0.6) }
		local tall: { Vector3 } = {}
		for k = 1, math.min(#slots, 3) do -- 3.7 wide, 2.3 tall, on the grass at the thud and a stud over it after
			for _, o in { Vector3.new(-1.9, 0, 0), Vector3.new(1.9, 0, 0), Vector3.new(-1.9, 3.4, 0), Vector3.new(1.9, 3.4, 0) } do
				table.insert(if k <= 2 then pts else tall, cloudPlace(k) + o)
			end
		end
		return framed(aim + back * fitBack(aim, back, MM[35], pts, tall), aim, MM[35]), MM[35]
	end
	local function shotListen(): (CFrame, number) -- slid to the right: the player and the gold cloud they hear
		local g = cloudPlace(top)
		return framed(Vector3.new(3.4, land + 3.2, 16), Vector3.new(0.5 * g.X, land + 1.2, 0.5 * g.Z), MM[28]), MM[28]
	end
	-- kneeling eye level, a short dolly right along the clouds; the kneeling player and all three clouds stay in frame
	-- (2026-12-20: the 6-stud dolly at 35 mm left the player half off the left edge)
	local function shotClue(): (CFrame, number)
		local x = 3.6 + (if calm then 0.5 else 1.0 * smooth((t - B.clue) / (B.hover - B.clue)))
		return framed(Vector3.new(x, 2.6, 17.5), Vector3.new(x + 0.3, 1.4, 6), MM[28]), MM[28]
	end

	-- the pick's shot (v3-06) and the clear's (v3-07) --------------------------------------------------------------------------
	local hovered: number? = nil
	local pushK = 0
	-- low and wide, the player on the left and the clouds hovering apart on the right; a small push toward a hovered cloud
	local function shotPick(): (CFrame, number)
		local eye, aim = site.Pick, site.PickAim
		local fov = MM[28]
		if hovered and not calm then
			local j = cloudPlace(hovered) + UP * 2
			eye += (j - eye).Unit * (0.9 * pushK)
			aim = aim:Lerp(j, 0.25 * pushK)
			fov += (LENS32 - MM[28]) * pushK
		end
		return set * CFrame.lookAt(eye, aim), fov
	end
	-- the clear's two-shot of cloud i: at chest height, the player left and the cloud right, 9 studs or more from both,
	-- seen from FRONT degrees in front of side on (2026-12-20 fix round: side on, or from behind where a column turned the
	-- camera, the near wing, folded or open, sat between the lens and the player and swung at it on every swipe; from the
	-- front it stays behind them); tall = the freed pet's height (it lands in front, between them) for its head room
	local FRONT = 40
	local zoomFov = MM[35]
	-- the eye (before columns turn it), the aim, the points it must see and framed's slide, the player at s, the camera
	-- `turn` radians round from +Z toward +X
	local function twoView(c: Vector3, s: Vector3, turn: number, tall: number?): (Vector3, Vector3, { Vector3 }, number)
		local pt = tall or 0
		local mid = (s + c) / 2 + Vector3.new(0, math.max(2.4, 0.5 * standY + 1, 0.5 * pt + 0.3), 0)
		-- the frame's height at the subject (2026-12-20: 9 at least, as the spread wings filled a 7.2 frame in the v6 swipe)
		local h = math.max(9, 1.75 * standY + 1.5, 1.3 * pt + 1.4)
		local d = math.max(10.5, h / VIS / (2 * math.tan(rad(MM[35]) / 2)))
		-- the whole cloud and the player's head, from where framed's slide leaves the eye
		local see = { c + UP * 1.3, c + Vector3.new(1.9, 1.3, 0), c + Vector3.new(-1.9, 1.3, 0), c + UP * 3.3, s + UP * (standY + 1) }
		return mid + Vector3.new(d * math.sin(turn), 0.4, d * math.cos(turn)), mid, see, slideFor(d, MM[35], 0.42)
	end
	-- where the player stands to clear cloud i (set space, 3.6 from it, facing it; the other clouds have drifted back) and
	-- the two-shot's turn: the first camera turn the site's columns leave clear, the player's place turned with it so the
	-- camera still sees them from FRONT degrees in front (by the 2026-12-20 site: cloud 1 at 40, 2 at 20 or 30, 3 at -30,
	-- its player behind it facing the camera's side)
	local stances: { [number]: { spot: Vector3, turn: number } } = {}
	local function stance(i: number): { spot: Vector3, turn: number }
		local st = stances[i]
		if st then
			return st
		end
		local c = cloudPlace(i)
		for _, a in { 40, 30, 50, 20, 60, 10, 0, -10, -20, -30, -40, -50, -60 } do
			local s = c + CFrame.Angles(0, rad(a - FRONT), 0) * Vector3.new(-3.6, 0, 0.3)
			local inProp = false
			for _, o in (if site then site.Blocks or {} else {}) do
				inProp = inProp or crosses(s, s + UP * 4, o.lo, o.hi)
			end
			local eye, mid, see, slide = twoView(c, s, rad(a), nil)
			if not inProp and not blockedAt(eye, mid, see, slide) then
				st = { spot = s, turn = rad(a) }
				break
			end
		end
		local got = st or { spot = c + Vector3.new(-3.6, 0, 0.3), turn = rad(FRONT) }
		stances[i] = got
		return got
	end
	local function clearSpot(i: number): Vector3
		return stance(i).spot
	end
	local function twoEye(i: number, tall: number?): (Vector3, Vector3)
		local eye, mid, see, slide = twoView(cloudPlace(i), clearSpot(i), stance(i).turn, tall)
		return clearEye(eye, mid, see, slide), mid
	end
	local function shotTwo(i: number, tall: number?): () -> (CFrame, number)
		local eye, mid = twoEye(i, tall)
		return function()
			return framed(eye, mid, zoomFov, 0.42), zoomFov
		end
	end
	-- the greeting's camera side (set space, flat, unit): low in front of the player, turned round a column if one is in
	-- the way; found at the 50 mm end of the push-in, so the nearer 35 mm start is clear too and the side never changes
	-- aim = the player's head, raised for a pet taller than them; h = the frame's height there, with head room over the
	-- pet (a Golden Robin's head touched the top edge in the v5 sheets; 2026-12-20: 10 % of the frame at least)
	local function greetFrame(p: Pet?, base: Vector3): (Vector3, number, number)
		local tall = if p then topOf(p) else 0
		for _, q in pets do -- the caught ones beside them too, a hovering flyer included
			if q ~= p and q.model and q.model.Parent then
				tall = math.max(tall, topOf(q))
			end
		end
		local eyeY = if p then clamp(0.6 * tall, 0.7, 2.4) else 1
		-- standY: a scaled avatar's head stands above a small pet's frame (as in the two-shot)
		return base + Vector3.new(0.5, math.max(2.0, 0.62 * tall, 0.75 * standY), 0.3), math.max(6.6, 1.4 * tall + 1.6, 1.8 * standY), eyeY
	end
	local function greetSide(p: Pet?, base: Vector3): Vector3
		local aim, h, eyeY = greetFrame(p, base)
		local eye = aim + Vector3.new(0.35, 0, 1).Unit * (h / VIS / (2 * math.tan(rad(MM[50]) / 2)))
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
			local eye = aim + side * (h / VIS / (2 * math.tan(rad(fov) / 2)))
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
	local holdSky = 0 -- seconds the storm has held its breath before the suck, waiting for the run's data
	local clockCap: number? = nil -- the clear's clock stops here until the server's answer has come
	local gate: number? = nil -- the clear's clock stops here until the next swipe
	local pressureFn: (() -> number)? = nil
	local function airFace(pos: Vector3): CFrame -- a cloud at a world point, turned like the landed ones (StormClouds)
		local fw = set:VectorToWorldSpace(Vector3.new(-0.3, 0, 1))
		return CFrame.lookAt(pos, pos + Vector3.new(fw.X, 0, fw.Z))
	end
	function W.Step(dt: number)
		if dead then
			return
		end
		total += dt
		vT += dt
		blendT += dt
		local cap = math.min(clockCap or math.huge, gate or math.huge)
		if W.Phase == "storm" and not ready and t + dt >= B.suck - 0.05 then
			holdSky += dt -- late data: the storm holds its breath until it comes
		elseif t + dt > cap then
			t = math.max(t, cap)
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
		pushK += ((if hovered then 1 else 0) - pushK) * math.min(1, dt * 5)
		layers()
		-- the body
		local cf: CFrame
		if mode == "sky" then
			local s = t
			local pos = offV(skyAt(s))
			if s < B.blow and not calm then
				pos += UP * (0.12 * sin(total * 2.2)) -- gliding, a little bob
			end
			-- facing ahead while gliding, round to the storm as it looms, flung back by the blast, a half turn in the fall so
			-- the grab reaches for the gold cloud
			local pitch, yaw, roll = rad(12 + 4 * sin(s * 3)), 0, rad(4) * sin(s * 2.1)
			if s >= B.grab then
				pitch, yaw, roll = rad(25), 2 * PI, rad(5) * sin(s * 3)
			elseif s >= B.fall then
				pitch, yaw, roll = rad(55 + 15 * sin(s * 4)), PI + PI * smooth((s - B.fall) / (B.grab - B.fall)), rad(15) * sin(s * 3)
			elseif s >= B.blow then
				local u = s - B.blow
				pitch, yaw, roll = rad(-25 + 80 * smooth(u / 0.18)), PI, rad(12) * sin(u * 9) * exp(-u * 2)
			elseif s >= B.chase then
				pitch, yaw = rad(12 - 37 * smooth((s - B.chase) / 0.3)), PI
			elseif s >= B.looms - 0.1 then
				yaw = PI * smooth((s - B.looms + 0.1) / 0.25)
			end
			if calm then
				yaw, roll = if s >= B.fall or s < B.looms then 0 else PI, 0
			end
			cf = CFrame.new(pos) * fallRot * CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, roll)
			if s < 0.3 then
				cf = (R0 + pos):Lerp(cf, smooth(s / 0.3)) -- on from the stall's own pitch
			end
		elseif mode == "drop" then
			local u = clamp((t - B.crash) / (B.impact - B.crash), 0, 1)
			cf = set * CFrame.new(-0.4, land + 0.5 * standY + DROP * (1 - u * u), 0) * CFrame.Angles(0, PI / 2, 0)
				* CFrame.Angles(rad(-90 - 30 * u), 0, if calm then 0 else rad(6) * sin(t * 7))
		elseif mode == "crash" then -- head first in the pile, legs up toward the clouds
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
		-- Aeolus rises behind the player from the thunder on, then hangs there
		if A then
			local rise = if calm then 1 else outCubic((t - B.thunder - 0.3) / 1.1)
			if aeolusAt then
				A.Place((aeolusAt :: CFrame) + UP * (14 * (rise - 1)))
			end
			A.Step(dt)
		end
		-- the wild pets fly with the player, looking back at the thunder
		if mode == "sky" and next(wild) ~= nil then
			local fw = fallRot.LookVector
			for i, m in wild do
				local p = wildPos(i, math.min(t, B.swallow))
				env.pvc.MoveRevealPet(m, CFrame.lookAt(p, p + Vector3.new(fw.X, 0, fw.Z)), true)
				env.pvc.SetRevealLook(m, if t >= B.thunder and t < B.suck then face else nil)
			end
		end
		-- the clouds: round the pets in the storm, falling onto the site, on their places, taken by the wind
		if J then
			for i = 1, #slots do
				local fall = cloudFall[i]
				local w = drift[i]
				if mode == "sky" then
					J.Air(i, skyCloud(i))
					if t >= B.swallow - 0.05 then -- the storm gathers each one round its pet, one after another
						J.Form(i, (t - B.swallow - 0.1 * (i - 1)) / 0.3)
					end
				elseif fall then
					local u = clamp((t - B.crash) / (fall.at - B.crash), 0, 1)
					if u < 1 then
						local tumble = if calm then CFrame.new() else CFrame.Angles(0.5 * sin(total * 3 + i), total * 2 + i, 0.4 * sin(total * 2 + i))
						J.Air(i, airFace(at(cloudPlace(i) + UP * (1 + fall.h * (1 - u * u)))) * tumble)
					else
						cloudFall[i] = nil -- its thud (landCloud) has put it on its place
					end
				elseif w then
					local back = smooth((total - w.back) / 0.8)
					local s = if w.up then total - (w.up :: number) else -1
					local up = if s > 0 then smooth(s / 0.9) else 0
					local away = if s > 1.7 then smooth((s - 1.7) / 0.6) ^ 1.5 else 0
					local p = cloudPlace(i) + Vector3.new((0.5 + (w.side or 0)) * back + 0.6 * up + 22 * away, 1 + 0.4 * back + 3.5 * up + 14 * away, -3.6 * back - 6 * away)
					J.Air(i, airFace(at(p)) * (if calm then CFrame.new() else CFrame.Angles(0, 0, 0.12 * sin(total * 2.3 + i))))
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
		if #pets > 0 or next(wild) ~= nil then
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
		if mode ~= "sky" and cam and site then -- props and clouds between the camera and whoever it looks at step aside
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
		-- the wind under the fall: a swell from the blast, gone at the impact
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
	local function flap(amp: number) -- one beat of the wings (WingMotion's training flap)
		State.WakePose, State.TrainFlapAt, State.TrainAmp = "train", os.clock(), amp
	end
	local function landCloud(i: number)
		if not (J and slots[i]) then
			return
		end
		J.Bounce(i)
		local p = at(cloudPlace(i))
		sfx("BodyThud", { Volume = 0.4, Pitch = 1.35 })
		sfx("CloudHit", { Volume = 0.45, Pitch = 0.7 })
		sfx("StormGust", { Volume = 0.16, Pitch = 1.5 }) -- a short thunder pop
		if env.stage and not calm then
			env.stage.Dust(p + UP * 0.2, WHITE, 6, 2.2)
		end
		twitchAt[({ "legs", "arm", "head" })[i] or "legs"] = total
	end
	-- a cloud closes round its pet (v3-02): its lightning bright for a moment and a crackle in its rarity's pitch, the pet
	-- gone inside it (its black shape in the hollow from here on)
	local function closeCloud(i: number)
		if not (J and slots[i]) then
			return
		end
		J.Show(i, nil, 1)
		sfx("CloudCrackle", { Volume = 0.5, Pitch = crackPitch(i) })
		cue(t + 0.2, function()
			dropWild(i)
		end)
		cue(t + 0.35, function()
			if J then
				J.Show(i)
			end
		end)
	end
	-- the clue (v3-05): cloud i flares its rarity's colour, the player's eyes on it
	local function flare(i: number): () -> ()
		return function()
			if not (J and slots[i]) then
				return
			end
			J.Show(i, nil, 1)
			J.Hop(i)
			sfx("CloudCrackle", { Volume = 0.4, Pitch = crackPitch(i) })
			gazeFn = function(): Vector3?
				return cloudPlace(i) + UP * 2
			end
			cue(t + 0.3, function()
				if J then
					J.Show(i)
				end
			end)
		end
	end
	-- the data has come: the crash site at the wake spot, the wild pets beside the player, their clouds (not formed yet)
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
			for i = 2, #slots do
				if tierOf(i) > tierOf(top) then
					top = i
				end
			end
			J = StormClouds.New(set, slots, site.Clouds, calm, sfx, env.pvc)
			for i = 1, #slots do
				J.Form(i, 0)
			end
			-- the wild pets: small, flying with the player from the start (or from now, when the data came late)
			if W.Phase == "storm" and t < B.suck and env.pvc and type(env.pvc.SpawnAerialPet) == "function" then
				wildAt = math.max(t, B.pets)
				for i, s in slots do
					local d = { SpeciesId = s.SpeciesId, Rarity = (rarityOf(tierOf(i))), SizeTier = s.SizeTier, Scale = 0.5 * (tonumber(s.Scale) or 1) }
					local ok, m = pcall(env.pvc.SpawnAerialPet, d, CFrame.new(wildPos(i, t)), 0, { Walk = true, GroundY = env.from.Y - 200 })
					if ok and m then
						pcall(env.pvc.SetRevealAir, m, true)
						wild[i] = m
					end
				end
				if next(wild) ~= nil and t > B.pets + 0.27 and t < B.looms - 0.6 then
					RescueUI.Caption(SAY.pets) -- late: the caption comes with them
				end
				for k = 1, #slots do
					cue(wildAt + 0.2 + 0.25 * k, function()
						sfx("PetGreet", { Volume = 0.15, Pitch = 1.2 + 0.1 * k }) -- three soft cheeps
					end)
				end
			end
		else
			landing = 4 -- no offer (an old save's landing): nothing to pick, the skip sign may show
		end
		ready = true
	end

	local STORM: { { any } } = {
		{ 0, function()
			env.mark("glide")
			State.WakePose = "hover"
			sfx("WindLoop", { Volume = 0.15, Pitch = 0.9 }) -- gliding, the wind ducked
		end },
		{ B.pets, function()
			env.mark("pets")
			pose("flight", 0.4)
		end },
		{ B.pets + 0.27, function()
			if next(wild) ~= nil then
				RescueUI.Caption(SAY.pets)
			end
		end },
		{ B.pets + 0.59, function() -- a wave to the pets (v3-01)
			if next(wild) ~= nil then
				pose("greetHigh", 0.25, outCubic)
			end
		end },
		{ B.thunder, function()
			env.mark("thunder")
			if A then
				A.model.Parent = workspace
				A.Pose("Glare", 0.3)
			end
			sfx("StormGust", { Volume = 0.5, Pitch = 0.75 }) -- the thunder rolls in
			sfx("WindLoop", { Volume = 0.06, Pitch = 0.9 })
			if env.stage then
				env.stage.Lightning(face + UP * 4)
			end
			flash(0.2)
			stormGoal = 1
		end },
		{ B.thunder + 0.09, function() -- a look back over the shoulder
			pose("lookBackGust", 0.25, outCubic)
		end },
		{ B.looms, function()
			env.mark("looms")
			if A then
				A.Flash(0.7)
			end
			pose("flight", 0.3) -- seen from behind, the wings hovering
			look(shotLooms, 0)
			sfx("StormGust", { Volume = 0.4, Pitch = 0.65 }) -- his thunder roll as he rises
		end },
		{ B.suck, function()
			env.mark("suck")
			if A then
				A.Pose("Puff", 0.4) -- he breathes in
			end
			sfx("BreathIn", { Volume = 0.7, Pitch = 0.6 })
			sfx("WindHiss", { Volume = 0.3, Pitch = 0.9 })
			if env.stage and not calm then
				env.stage.Implode(offV(skyAt(t) + Vector3.new(0, 2, 9)), 5, Color3.fromRGB(140, 102, 230), 0.8)
			end
		end },
		{ B.suck + 0.28, function() -- pulled by the suction: forearms up
			pose("shield", 0.2, outCubic)
		end },
		{ B.suck + 0.3, function()
			sfx("PetGreet", { Volume = 0.3, Pitch = 1.4 }) -- the pets cry out
		end },
		{ B.swallow, function()
			env.mark("swallow")
			look(shotSwallow, 0)
			sfx("WindHiss", { Stop = true })
			closeCloud(1)
		end },
		{ B.swallow + 0.1, function()
			closeCloud(2)
		end },
		{ B.swallow + 0.2, function()
			closeCloud(3)
		end },
		{ B.swallow + 0.35, function()
			if #slots > 0 then
				RescueUI.Caption(if #slots == 1 then "The storm stole a pet!" else string.format("The storm stole %d pets!", #slots))
			end
		end },
		{ B.swallow + 0.45, function()
			sfx("PetGreet", { Volume = 0.15, Pitch = 1.5 }) -- muffled, from inside
		end },
		{ B.chase, function()
			env.mark("chase")
			look(shotChase, 0)
			pose("reachOut", 0.2, outCubic)
			flap(0.8)
			sfx("WingFlapBig", { Volume = 0.45 })
		end },
		{ B.chase + 0.35, function()
			flap(0.8)
			sfx("WingFlapBig", { Volume = 0.4, Pitch = 1.1 })
		end },
		{ B.puff, function()
			env.mark("puff")
			if A then
				A.Pose("Puff", 0.35)
			end
			sfx("BreathIn", { Volume = 0.7, Pitch = 0.6 })
			pose("reachOut", 0.2) -- still reaching after the clouds
			State.WakePose = "hover"
			look(shotSide, 0)
		end },
		{ B.blow, function()
			env.mark("blow")
			if A then
				A.Pose("Blow", 0.08)
				A.Flash(0.3)
			end
			sfx("StormGust", { Volume = 0.95 })
			sfx("WindLoop", { Stop = true })
			pose("gustHit", 0.12, outCubic)
			shed(5)
			hitstop(0.05)
			flash(0.3)
			shake(0.9, 0.5)
			flap(0.35)
		end },
		{ B.blow + 0.03, function()
			sfx("CloudHit", { Volume = 0.6 })
		end },
		{ B.blow + 0.2, function()
			RescueUI.Caption(SAY.down)
		end },
		{ B.fall, function()
			env.mark("fall")
			if A then
				A.Pose("FistShake", 0.25) -- his own clouds went down too
			end
			State.WakePose, State.TrainFlapAt, State.TrainAmp = nil, nil, nil -- the wings give up and fold (WingMotion's freefall)
			pose("tumble", 0.25)
			shed(8)
			look(shotFall, 0)
		end },
		{ B.fall + 0.2, function()
			sfx("CloudCrackle", { Volume = 0.45, Pitch = 0.9 }) -- the clouds tumbling
		end },
		{ B.grab, function()
			env.mark("grabMiss")
			pose("flail", 0.15)
			sfx("DiveWhoosh", { Volume = 0.35, Pitch = 1.4 })
			look(shotGrab, 0)
		end },
		{ B.grab + 0.2, function() -- a grab at the gold cloud
			pose("grabMiss", 0.15, outCubic)
		end },
		{ B.grab + 0.52, function()
			pose("flail", 0.12, outCubic)
		end },
		{ B.grab + 0.4, function() -- its lightning zaps the reaching hand
			sfx("CloudCrackle", { Volume = 0.75, Pitch = 1.4 })
			local hand = char:FindFirstChild("RightHand") or char:FindFirstChild("Right Arm")
			if J and slots[top] and env.stage and hand and hand:IsA("BasePart") then
				env.stage.Bolt(J.CoreAt(top), hand.Position, StormClouds.Color(tierOf(top)), 0.25)
			end
		end },
		{ B.grab + 0.5, function()
			sfx("Heartbeat", { Volume = 0.5 })
		end },
		{ B.crash, function() -- the cut to the crash site: the body drops onto the pile, the clouds after it
			env.mark("crash")
			RescueUI.Caption(nil)
			setMode("drop", 0)
			pose("flail", 0.15)
			if A then
				A.Destroy()
				A = nil
			end
			stormGoal = 0
			if env.stage then
				env.stage.Ground()
			end
			for i = 1, #slots do
				cloudFall[i] = { at = THUDS[i] or THUDS[3], h = DROP + 4 + 3 * i }
				if J then
					J.Show(i)
				end
			end
			sfx("DiveWhoosh", { Volume = 0.5, Pitch = 0.9 })
			look(shotCrash, 0)
		end },
		{ B.impact, function()
			env.mark("impact")
			setMode("crash", 0)
			pose("belly", 0.06)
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
		{ B.thud, function()
			env.mark("thuds")
			look(shotWideLow, 0)
		end },
		{ THUDS[1], function()
			landCloud(1)
		end },
		{ THUDS[2], function()
			landCloud(2)
		end },
		{ THUDS[3], function()
			landCloud(3)
		end },
		{ THUDS[3] - 0.01, function()
			if #slots > 0 then
				RescueUI.Caption(SAY.fell)
			end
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
		{ B.sitUp + 0.2, function()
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
			look(shotListen, if calm then 0 else 0.5)
			sfx("CloudCrackle", { Volume = 0.3, Pitch = 1.1 })
			gazeFn = function(): Vector3?
				return cloudPlace(top) + UP * 2
			end
		end },
		{ B.listen + 0.3, function()
			sfx("PetGreet", { Volume = 0.15, Pitch = 1.5 }) -- muffled, from inside a cloud
		end },
		{ B.clue, function()
			env.mark("clue")
			RescueUI.Caption(nil)
			pose("stand", 0.2)
			State.WakePose = "hop"
			hop(KNEEL, 0.4, 0.8)
			local c = (cloudPlace(1) + cloudPlace(2) + cloudPlace(3)) / 3
			faceDir(c.X - KNEEL.X, c.Z - KNEEL.Z + 2.5, 0.4) -- toward the clouds, turned a little to the camera (3/4)
			gazeFn = nil
			look(shotClue, 0)
		end },
		{ B.clue + 0.4, function()
			pose("kneel", 0.3)
			State.WakePose = "ride"
		end },
		{ B.clue + 0.45, function() -- the pets inside: three soft crackles, one per cloud
			for k = 1, #slots do
				cue(t + 0.15 * (k - 1), function()
					sfx("CloudCrackle", { Volume = 0.22, Pitch = 0.95 + 0.05 * k })
				end)
			end
		end },
		{ B.flares, function()
			env.mark("flares")
		end },
		{ B.flares, flare(1) },
		{ B.flares + 0.33, flare(2) },
		{ B.flares + 0.67, flare(3) },
		{ B.flares + 0.1, function()
			if #slots > 0 then
				RescueUI.Caption(SAY.clue)
			end
		end },
		{ B.hover, function()
			env.mark("hover")
			look(shotPick, if calm then 0 else 0.6)
			if J and slots[top] then
				J.Show(top, nil, 1) -- the hover's own brightness, shown once
				sfx("CloudCrackle", { Volume = 0.45, Pitch = crackPitch(top) + 0.15 })
			end
			gazeFn = function(): Vector3?
				return cloudPlace(top) + UP * 2
			end
		end },
		{ B.hover + 0.32, function()
			pose("leanListen", 0.2)
		end },
		{ B.pick - 0.1, function()
			if J and slots[top] then
				J.Show(top)
			end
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
		RescueUI.Caption(nil)
		for _, k in { "FallWind", "WindLoop", "WindHiss" } do
			sfx(k, { Stop = true })
		end
		if env.stage then
			env.stage.Ground()
		end
		for i in table.clone(wild) do
			dropWild(i)
		end
		if J then
			for i = 1, #slots do
				J.Settle(i)
				J.Show(i)
				cloudFall[i] = nil
			end
		end
		local c = (cloudPlace(1) + cloudPlace(2) + cloudPlace(3)) / 3
		place(KNEEL, c + Vector3.new(0, 0, 2.5))
		pose("kneel", 0.01)
		State.WakePose, State.TrainFlapAt, State.TrainAmp = "ride", nil, nil
		gazeFn = nil
		t = B.pick
		look(shotPick, 0)
		wipeTo(0, 0.3)
		return true
	end

	-- the pet's facts and the clear ----------------------------------------------------------------------------------------------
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

	-- the clear's swipes so far (a tap or swipe anywhere: StormClouds' OnHit, or QA's "swipe"); allHits = a double tap, the
	-- AutoTest or the timeout's own pick: the swipes come by themselves
	local taps = 0
	local allHits = false
	-- builds the clear's cues for hero cloud i (p = its plan), with `also` = other picked clouds that burst with it.
	-- dataOf(slot) = the result's pet for a slot (nil until the result has come: the burst waits for it).
	local heroPet: Pet? = nil
	local function clearCues(i: number, p: any, tier: number, dataOf: (number) -> any?, also: { number }): { { any } }
		local list: { { any } } = {}
		local function put(when: number, fn: () -> ())
			table.insert(list, { when, fn })
		end
		local _, rar = rarityOf(tier)
		local col = rar.Color
		local spot = clearSpot(i)
		local pitch = crackPitch(i)
		put(0, function()
			env.mark("clear")
			zoomFov = p.lens[1]
			look(shotTwo(i), 0)
			place(spot, cloudPlace(i))
			pose("stand", 0.15)
			-- the wings stay folded through the two-shot (2026-12-20: open, the near one reached for the lens and filled
			-- the left fifth of the frame in every wind-up); the arms alone carry the swipes
			State.WakePose = "ride"
			if J then
				J.Strain(i, 0.2)
				J.Show(i, nil, 1)
				J.Swipes(true)
			end
		end)
		put(0.02, function()
			RescueUI.Caption(SAY.clear)
		end)
		put(0.27, function() -- the wind-up: the arms rise, the folded wings rustle
			pose("swipeReady", 0.18, outCubic)
			sfx("WingFlap", { Volume = 0.2, Pitch = 0.9 })
		end)
		for k, when in p.hits do
			local back = k % 2 == 0 -- every second swipe is a backhand
			-- the last swipe's contact is the burst (after a held push too: a Legendary's third swipe)
			local contact = if k == #p.hits and (not p.hold or when > p.hold) then p.pop else when + 0.14
			put(when, function()
				env.mark("swipe" .. k)
				pose(if back then "swipeBack" else "swipe", 0.12, outCubic)
				sfx("Whirl", { Volume = 0.45, Pitch = 1.2 })
			end)
			if contact ~= p.pop then
				put(contact, function()
					if J then
						J.Dent(i, if back then -1 else 1)
						J.Strain(i, 0.35 + 0.25 * k)
					end
					sfx("CloudHit", { Volume = 0.45 + 0.1 * k })
					shake(0.25 + 0.1 * k, 0.25)
				end)
			end
			put(when + 0.15, function()
				pose("swipeFollow", 0.15)
			end)
			if k < #p.hits and not (p.climb and k == 2) and not (p.hold and when + 0.33 >= p.hold) then
				put(when + 0.33, function()
					pose("swipeReady", 0.15)
				end)
			end
		end
		local push = function(from: number, to: number) -- the two-shot pushes in to the pop (35 to 42 mm)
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
		if p.hold then -- the held push: both arms into the cloud, the cloud straining
			put(p.hold, function()
				env.mark("hold")
				pose("push", 0.18, outCubic)
				if J then
					J.Strain(i, 1)
				end
				sfx("Charge", { Volume = 0.4 })
				sfx("CloudCrackle", { Volume = 0.7, Pitch = pitch })
				sfx("Heartbeat", { Volume = 0.5 })
				push(p.hold, p.pop)
			end)
			local nextHit = p.pop
			for _, h in p.hits do
				if h > p.hold then
					nextHit = math.min(nextHit, h)
				end
			end
			put(p.hold + 0.32, function()
				sfx("Heartbeat", { Volume = 0.55 })
			end)
			if nextHit < p.pop then -- a swipe still to come: ready for it
				put(nextHit - 0.18, function()
					pose("swipeReady", 0.15)
				end)
			end
		end
		if p.climb then -- the fake-out (v3-07c): the cloud swells and rises and its lightning climbs past the true colour while
			-- the player shields and steps back; it stalls, and settles back on the true colour before the last swipe
			local _, nxt = rarityOf(tier + 1)
			put(p.climb - 0.11, function()
				pose("shield", 0.15, outCubic)
				hop(spot + (spot - cloudPlace(i)).Unit * 0.6, 0.25, 0.2) -- a step back, away from the cloud
			end)
			put(p.climb, function()
				env.mark("fakeClimb")
				if J then
					J.Lift(i, 1.6)
					J.Strain(i, 1)
				end
				UITheme.animate(kGlow, 0.7, function(u: number)
					if not dead and J then
						J.Show(i, col:Lerp(nxt.Color, smooth(u)), 1)
					end
				end)
				sfx("CloudCrackle", { Volume = 0.75, Pitch = 1 }) -- a roar building
				sfx("Heartbeat", { Volume = 0.55, Pitch = 1.15 })
				push(p.climb, p.pop)
			end)
			put(p.climb + 0.3, function()
				sfx("Charge", { Volume = 0.4 })
			end)
			put(p.climb + 0.35, function()
				sfx("CloudCrackle", { Volume = 0.8, Pitch = 1.5 }) -- its pitch climbing
			end)
			put(p.stall, function()
				env.mark("fakeStall")
				if J then
					J.Strain(i, 0.4)
				end
				sfx("CloudCrackle", { Volume = 0.45, Pitch = 0.7 }) -- sputtering
			end)
			put(p.stall + 0.25, function() -- the shield comes down: a squint, a lean back in
				pose("leanListen", 0.2)
				hop(spot, 0.2, 0.1)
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
				sfx("CloudHit", { Volume = 0.7, Pitch = 0.6 }) -- the heavy thump back down
				sfx("CloudCrackle", { Volume = 0.6, Pitch = pitch })
				shake(0.5, 0.3)
			end)
			put(p.settle + 0.27, function()
				pose("swipeReady", 0.15)
			end)
		end
		put(p.pop, function()
			env.mark("pop")
			local power = if tier >= 5 then 3 elseif tier >= 4 then 2 else 1
			if J then
				J.Swipes(false)
				J.Lift(i, 0)
				J.Pop(i, power)
				for _, k in also do
					J.Pop(k, 1.5)
				end
			end
			RescueUI.Caption(nil)
			sfx("CloudShatter", { Volume = 0.5 + 0.1 * math.min(tier, 4) })
			sfx(if tier >= 5 then "RevealLegendary" else "RevealPop", if tier >= 5 then nil else { Volume = 0.5 })
			if p.hold and not p.climb and #p.hits < 3 then
				pose("stand", 0.12, outCubic) -- the push bursts it
			end
			if tier >= 4 then
				flash(0.25)
				shake(0.5, 0.35)
			end
			local core = if J then J.CoreAt(i) else at(cloudPlace(i) + UP * 2.2)
			if tier >= 5 then -- the gold pillar out of the cloud
				env.light(rar, 0.3)
				if env.stage then
					local away = (core - (if last then (last :: CFrame).Position else core + Vector3.zAxis)) * Vector3.new(1, 0, 1)
					away = if away.Magnitude > 0.1 then away.Unit else Vector3.zAxis
					env.stage.GoldRays(core, away)
					env.stage.GoldPillar(core, away)
					-- gone by the name: the two-shot looks through the pillar, and in the 2026-12-19 capture it washed the
					-- name beat out gold
					task.delay(math.max(0.8, p.name - p.pop - 0.45), function()
						if not dead and env.stage then
							env.stage.FadeBeams(0.45)
						end
					end)
				end
			end
			-- the pets out of their clouds, down in front of the player
			for k, slot in { i, table.unpack(also) } do
				local data = dataOf(slot)
				if type(data) ~= "table" then
					continue
				end
				local from = if J then J.CoreAt(slot) else at(cloudPlace(slot) + UP * 2.2)
				local pet = spawnPet(data, slot, CFrame.lookAt(from, from + set:VectorToWorldSpace(Vector3.new(-0.3, 0, 1))))
				if pet then
					if k == 1 then
						heroPet = pet
					end
					local to = cloudPlace(slot) + Vector3.new(-0.5 - 0.1 * pet.len, 0, 1.6 + 0.35 * pet.len)
					if k == 1 then
						-- v3-07 "the pet in front, between them": a step toward the two-shot's camera and beside the player on
						-- screen, where the cloud was (2026-12-20 fix round: halfway between them, the turned two-shot put it
						-- over the player)
						local eye, mid = twoEye(i, pet.ext.Y)
						local cd = (eye - mid) * Vector3.new(1, 0, 1)
						cd = if cd.Magnitude > 0.1 then cd.Unit else Vector3.zAxis
						to = spot + (-cd):Cross(UP) * (1.6 + 0.5 * pet.len) + cd * 1.2
					end
					to = Vector3.new(to.X, 0, to.Z)
					local dir = (spot - to) * Vector3.new(1, 0, 1)
					local goal = CFrame.lookAt(to, to + (if dir.Magnitude > 0.1 then dir.Unit else Vector3.zAxis))
					flyTo(pet, goal, p.freed - p.pop, 1.2 + 0.2 * pet.ext.Y, 0, function()
						env.pvc.RevealArrive(pet.model, set:VectorToWorldSpace(Vector3.new(0.5, 0, 1)), 1.2, COVER)
						pcall(env.pvc.PlayRevealBurst, feetOf(pet) + UP, pet.data.Rarity, COVER)
						env.pvc.SetRevealPose(pet.model, "hop")
					end)
				end
			end
		end)
		put(p.freed, function()
			env.mark("freed")
			sfx("PetGreet", { Volume = 0.35, Pitch = 1.15 })
		end)
		put(p.freed + 0.21, function() -- the wings stay folded for the facts (spread, the near one reaches for the lens)
			pose(if tier >= 4 then "gasp" else "stand", 0.25, outCubic)
		end)
		put(p.name, function()
			env.mark("name")
			local data = dataOf(i)
			if type(data) == "table" then
				local rName, r = rarityOf(tier)
				RescueUI.Fact("name", nameOf(data), tostring(data.Rarity or rName), (PetsConfig.Rarities[data.Rarity] or r).Color)
			end
			sfx("BannerDrop", { Volume = 0.5 })
			zoomFov = MM[35]
			look(shotTwo(i, if heroPet then topOf(heroPet) else nil), if calm or tier < 4 then 0 else 0.25)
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

	-- the wind takes the other clouds and the catch (v3-08) ---------------------------------------------------------------------
	local caught: { [number]: boolean } = {}
	local caughtAny = false
	local keep: { [number]: boolean } = {} -- the cleared clouds' pets: never part of a catch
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
			if not p and type(data) == "table" then -- its cloud bursts wherever the wind has it (off the top right once gone)
				local from = if J then J.CoreAt(slot) else at(cloudPlace(slot) + UP * 20)
				if J then
					J.Form(slot, 1)
					J.Pop(slot, 1.5)
				end
				p = spawnPet(data, slot, CFrame.new(from))
			end
			if not p then
				continue
			end
			local pet = p :: Pet
			n += 1
			local side = if k % 2 == 1 then 1 else -1
			local spot = base + Vector3.new(1.7 * side, 0, -0.5 - 0.5 * k) -- beside and a little behind: the greeting's shot stays clear
			spot = Vector3.new(spot.X, 0, spot.Z)
			flyTo(pet, CFrame.lookAt(spot, Vector3.new(base.X, 0, base.Z + 0.01)), if calm then 0.6 else 0.9, 2, if calm then 0 else 1, function()
				pcall(env.pvc.PlayRevealBurst, feetOf(pet) + UP, pet.data.Rarity, COVER)
				env.pvc.SetRevealPose(pet.model, "hop")
			end)
		end
		if n == 0 then
			return
		end
		caughtAny = true
		env.mark("caught")
		pose("reachUp", 0.15, outCubic)
		sfx("CloudShatter", { Volume = 0.5, Pitch = 1.1 })
		cue(t + 0.36, function()
			sfx("CloudShatter", { Volume = 0.45, Pitch = 1.2 })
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

	-- Studio QA seam (CutsceneClient QARescueTap, tools/save_shots.py): "n" taps cloud n, "double:n" double-taps it (picks
	-- it and swipes it clear by itself), "hover:n" holds the mouse over it (0: off), "swipe" is one swipe of the clear
	-- ("uncork" and "save" from the older tools too), "skip" skips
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
		elseif v == "swipe" or v == "uncork" or v == "save" then
			taps += 1
		elseif v == "skip" then
			qaSkipped = true
		end
	end

	-- Run: the whole scene. payloadOf() = the run's data once it has come. Returns it under the full wind wipe (the way
	-- home is CutsceneClient's), nil when another reveal took over.
	function W.Run(payloadOf: () -> any): any
		effects(true)
		A = CutsceneArt.Aeolus()
		do -- upright, his front to the player, his face at `face`; out of sight until the thunder
			local d = (env.from - face) * Vector3.new(1, 0, 1)
			local base = CFrame.lookAt(face, face + (if d.Magnitude > 0.1 then d.Unit else Vector3.zAxis))
			A.Place(base)
			aeolusAt = base + (face - A.Anchor("Face"))
			A.Place((aeolusAt :: CFrame) - UP * 14)
		end
		if env.stage then -- the corridor's props out of the storm's shots (his shoulder sits 40 studs back)
			env.stage.ClearBox(CFrame.new(offV(Vector3.new(0, -50, 15))), Vector3.new(110, 150, 110))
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
		-- 1. the storm, the crash, the clue: the cues play in Step; a repeat landing may skip to the pick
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

		-- 2. the pick (v3-06): never skipped. Up on their feet, one tap picks a cloud and sends the pick (two for a two-pick
		-- offer); a double tap also swipes it clear by itself. The wind straining the clouds is the fuse, and the server
		-- settles a pick that never came (its top cloud). With the pass or a banked Save All, the tapped cloud is the one
		-- cleared and all three are sent.
		local result: any = nil
		local resultAt: number? = nil -- when it came: the CALL BACK window runs from there
		local hero: number? = nil
		local also: { number } = {}
		local sent = false
		if offer then
			local maxPicks = math.clamp(math.floor(tonumber(offer.MaxPicks) or 1), 1, #slots)
			local need = if maxPicks == 2 then 2 else 1 -- three = all of them (the pass): the player still picks the one to clear
			local picks: { number } = {}
			local pickStart = os.clock()
			local life = tonumber(offer.Expires) or 30
			local deadline = if tonumber(payload.OfferAt) then (tonumber(payload.OfferAt) :: number) + life else pickStart + life
			pressureFn = function(): number
				return clamp((os.clock() - pickStart) / math.max(deadline - pickStart, 1), 0, 1)
			end
			env.ui("SetBars", false)
			pose("stand", 0.35) -- up on their feet
			State.WakePose = "idle"
			cue(t + 0.21, function()
				if not sent then
					RescueUI.Caption(if maxPicks >= 3 then "All 3 are yours! Free one first!"
						elseif need >= 2 then "Save two before the wind takes them!"
						else "Save one before the wind takes them!")
				end
			end)
			sfx("BannerSlam", { Volume = 0.45 })
			if dof then
				dof.Enabled = not calm
			end
			look(shotPick, 0)
			local function send()
				if sent or #picks == 0 then
					return
				end
				sent = true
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
				env.mark("tap")
				sfx("UIClick", { Volume = 0.5 })
			end
			local function pickCloud(i: number)
				if sent or not slots[i] or table.find(picks, i) then
					return
				end
				if #picks >= need then
					J.SetPicked(table.remove(picks, 1) :: number, false)
				end
				table.insert(picks, i)
				J.SetPicked(i, true)
				J.Show(i, nil, 1)
				sfx("UIClick", { Volume = 0.45 })
				sfx("CloudCrackle", { Volume = 0.5, Pitch = crackPitch(i) + 0.15 }) -- bright
				env.mark("picked" .. i)
				hovered = i
				gazeFn = function(): Vector3?
					return cloudPlace(i) + UP * 2
				end
				if #picks >= need then
					send()
				end
			end
			J.Awake(true)
			J.OnHover = function(i: number?)
				if sent then
					return
				end
				hovered = i
				if i then
					gazeFn = function(): Vector3?
						return cloudPlace(i) + UP * 2
					end
				elseif #picks == 0 then
					gazeFn = nil
				end
			end
			J.OnTap = pickCloud
			J.OnDouble = function(i: number)
				pickCloud(i)
				allHits = true
			end
			-- the fuse's last seconds: a heartbeat; a cloud already picked (one of two) is sent just before the server's timeout
			local beatAt = 0
			local autoAt = if env.auto() then pickStart + 2.5 else math.huge
			if not env.wait(life + 15, function(): boolean
				if dead then
					return true
				end
				local now = os.clock()
				local pr = (pressureFn :: any)()
				if pr > 0.83 and now >= beatAt and not sent then
					beatAt = now + 0.75 - 0.25 * pr
					sfx("Heartbeat", { Volume = 0.35 + 0.3 * pr })
				end
				if not sent and now >= autoAt then -- QA / AutoTest: the first cloud after a look, its swipes by themselves
					pickCloud(1)
					if #picks < need and slots[2] then
						pickCloud(2)
					end
					allHits = true
					send()
				end
				if not sent and #picks > 0 and now >= deadline - 0.6 then
					send()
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
			pressureFn = nil
			if dof then
				dof.Enabled = false
			end
			env.ui("SetBars", true)
			for _, i in picks do
				J.SetPicked(i, false)
			end
		end

		-- 3. the clear (v3-07): the plan by the cleared cloud's tier; the burst waits for the server's answer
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
		if offer and not hero then -- the timeout (or a Save All bought in the pick): the rarest saved cloud is cleared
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
			allHits = true -- the wind's own pick: its swipes come by themselves
		end
		local heroTier = if hero then tierOf(hero :: number) else 1
		if hero then
			local h = hero :: number
			keep[h] = true
			for _, k in also do
				keep[k] = true
			end
			-- the tap (v3-06): the player points, the others drift back on the wind, two hops to the cloud and the camera
			-- swings round to the two-shot
			local spot = clearSpot(h)
			W.Phase = "toCloud"
			t = 0
			cues = {}
			hovered = h
			RescueUI.Caption(nil)
			for s = 1, #slots do
				if s ~= h then
					drift[s] = { back = total, side = if table.find(also, s) then 0 else driftSide(s, h) }
				end
			end
			local walk: { { any } } = {
				{ 0.5, function()
					env.mark("toCloud")
					hovered = nil
					pose("stand", 0.15)
					State.WakePose = "hop"
					hop(standAt:Lerp(spot, 0.5), 0.35, 0.5)
					faceDir(spot.X - standAt.X, spot.Z - standAt.Z, 0.2)
					look(shotTwo(h), if calm then 0 else 0.8)
					sfx("WingFlap", { Volume = 0.25, Pitch = 1.2 })
				end },
				{ 0.9, function()
					hop(spot, 0.35, 0.5)
					sfx("WingFlap", { Volume = 0.25, Pitch = 1.25 })
				end },
				{ 1.25, function()
					local c = cloudPlace(h)
					faceDir(c.X - spot.X, c.Z - spot.Z, 0.15)
					State.WakePose = "ride" -- folded for the two-shot (the clear)
				end },
			}
			if sent then
				table.insert(walk, { 0.13, function()
					pose("point", 0.15, outCubic)
				end })
			end
			run(walk)
			if not env.wait(1.3) then
				return nil
			end
			-- the swipes: a tap or swipe anywhere (StormClouds' OnHit) or QA's "swipe"
			W.Phase = "clear"
			t = 0
			cues = {}
			taps = if allHits then 99 else 0
			J.OnHit = function()
				taps += 1
			end
			-- the plan by the slot's own tier (the server's honest lightning): known before the result is here
			local beat = RevealBeats.For(dataOf(h) or { Rarity = (rarityOf(heroTier)), SpeciesId = slots[h].SpeciesId })
			local extra = (PetsConfig.Wake and PetsConfig.Wake.Extra and PetsConfig.Wake.Extra[heroTier]) or 0
			local plan = planFor(heroTier, fakeOut(offer.RunId, heroTier), if beat then beat.Build or 0 else 0, extra)
			run(clearCues(h, plan, heroTier, dataOf, also))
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
			if canSkip() and heroTier < 5 then -- after the burst: before it every tap is a swipe, and a tap would skip too
				cue(plan.pop + 0.1, function()
					skipSign(true)
				end)
			end
			-- the burst needs the result: until it has come the scene holds before it
			clockCap = if dataOf(h) then nil else plan.pop - 0.02
			local waitFrom: number? = nil
			if not env.wait(plan.done + 40, function(): boolean
				if clockCap and dataOf(h) then
					clockCap = nil
				end
				-- a swipe waits for the player (1.5 s at most, then the wind swipes): the clock holds just short of it
				local nxt = plan.hits[taps + 1]
				if nxt and t >= nxt - 0.002 then
					waitFrom = waitFrom or os.clock()
					if os.clock() - (waitFrom :: number) >= 1.5 then
						taps += 1
					end
				else
					waitFrom = nil
				end
				nxt = plan.hits[taps + 1]
				gate = if nxt then nxt - 0.001 else nil
				-- a skip waits for the burst and the pet
				return t >= plan.done or (canSkip() and heroTier < 5 and t >= plan.pop and env.skipped() and dataOf(h) ~= nil)
			end) then
				return nil
			end
			clockCap, gate = nil, nil
			J.OnHit = nil
			J.Swipes(false)
			-- a skip: the end frame at once (the pet out, every fact in)
			if t < plan.done and env.skipped() then
				env.mark("skipClear")
				wipeTo(1, 0.15)
				if not env.wait(0.18) then
					return nil
				end
				cues = {}
				RescueUI.Caption(nil)
				local d = dataOf(h)
				J.Pop(h, 1)
				for _, k in also do
					J.Pop(k, 1)
				end
				for _, slot in { h, table.unpack(also) } do
					local dd = dataOf(slot)
					if type(dd) == "table" and not petOf(slot) then
						local to = cloudPlace(slot) + Vector3.new(-0.9, 0, 2.2)
						local pet = spawnPet(dd, slot, set * CFrame.lookAt(Vector3.new(to.X, 0, to.Z), spot))
						if pet and slot == h then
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
				zoomFov = MM[35]
				place(spot, cloudPlace(h))
				pose("stand", 0.01)
				State.WakePose = "ride" -- folded for the two-shot, as in the clear
				look(shotTwo(h, if heroPet then topOf(heroPet) else nil), 0)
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
			-- no offer (an old save's landing): the rolled pets come out where the clouds would be, to the player
			local list = if type(payload.RolledPets) == "table" then payload.RolledPets else {}
			place(KNEEL, KNEEL + Vector3.new(1, 0, 0))
			pose("stand", 0.2)
			for k, d in list do
				if type(d) == "table" and type(d.SpeciesId) == "string" and k <= 3 then
					local spot = site.Clouds[k] + Vector3.new(-2, 0, 2)
					local pet = spawnPet(d, k, set * CFrame.lookAt(spot, KNEEL))
					if pet then
						heroPet = heroPet or pet
						pcall(env.pvc.PlayRevealBurst, feetOf(pet) + UP, d.Rarity, COVER)
					end
				end
			end
			if not env.wait(1.2) then
				return nil
			end
		end

		-- 4. the wind takes the other clouds (v3-08): up and away, slowly and still in frame, CALL THEM BACK beside them,
		-- then off the top right. The unsaved ones may be called back (then docked); saved ones (the pass, a banked Save
		-- All) burst and come down by themselves. Never skipped.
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
			local away = table.clone(gone)
			for _, s in extra do
				table.insert(away, s)
			end
			local c = Vector3.zero -- where they hang now (set space): drifted back out of the way
			for _, s in away do
				c += set:PointToObjectSpace(J.CoreAt(s))
				drift[s] = drift[s] or { back = total, side = if hero then driftSide(s, hero) else 0 }
			end
			c /= #away
			c = Vector3.new(c.X, 0, c.Z)
			local base = standAt
			local offerBack = offer.SaveAllOffered == true and offer.Tutorial ~= true and #gone > 0
			env.mark("whisk")
			local say = if #gone == 0 then "They come back with you!"
				elseif #gone == 1 then "The wind takes the other one!"
				else string.format("The wind takes the other %d!", #gone)
			local list: { { any } } = {
				{ 0, function()
					-- the freed pet's head where it stands and at its spot beside the player (over its hover, if it flies)
					local hp = heroPet
					local heads: { Vector3 } = {}
					if hp and hp.model.Parent then
						local top, from = topOf(hp) + 0.3, set:PointToObjectSpace(feetOf(hp))
						heads = { Vector3.new(from.X, top, from.Z), Vector3.new(base.X + 2.4 + 0.5 * hp.len, top, base.Z + 0.4) }
					end
					-- wide and low: the clouds lifting away, still in frame; tilted up as far as the freed pet's head needs,
					-- with the player's feet kept in (2026-12-20: a hovering Golden Robin's head sat on the top edge for
					-- 0.3 s; backing the camera off for it instead left the player a quarter of the frame high)
					local room = math.atan(0.9 * VIS * math.tan(rad(MM[24]) / 2))
					look(function(): (CFrame, number)
						local up = 3.5 * smooth((t - 0.5) / 0.9)
						-- (2026-12-20: at knee height the grass filled the lens and the held pet hid the clouds)
						local eye, aim = base + Vector3.new(-1.5, 2.6, 13.5), (base + c) / 2 + Vector3.new(0, 2.0 + up * 0.6, 0)
						local flat = Vector3.new(aim.X - eye.X, 0, aim.Z - eye.Z)
						local dir, run = flat.Unit, flat.Magnitude
						local need = -math.pi / 2
						for _, h in heads do -- each head at most 0.9 of the half frame over the middle
							need = math.max(need, math.atan2(h.Y - eye.Y, (h - eye):Dot(dir)) - room)
						end
						need = math.min(need, math.atan2(base.Y - eye.Y, (base - eye):Dot(dir)) + room)
						local pitch = math.max(math.atan2(aim.Y - eye.Y, run), need)
						return framed(eye, Vector3.new(aim.X, eye.Y + run * math.tan(pitch), aim.Z), MM[24], 0.5), MM[24]
					end, 0)
					pose("stand", 0.2)
					faceDir(c.X - base.X, c.Z - base.Z, 0.25)
					-- the freed pet steps out from in front of the player to their right, clear of the clouds' line
					-- (2026-12-20: in the v6 whisk it stood between the camera and the player)
					if hp and hp.model.Parent then
						local to = at(base + Vector3.new(2.4 + 0.5 * hp.len, 0, 0.4))
						local face = at(Vector3.new(c.X, 0, c.Z))
						local walk = env.pvc.RevealWalkTo(hp.model, to, 1.4, face)
						if walk > 0.5 then
							env.pvc.RevealWalkTo(hp.model, to, 1.4 * walk / 0.5, face)
						end
					end
					gazeFn = function(): Vector3? -- the eyes go up with the clouds
						return c + UP * (1.8 + 3.5 * smooth((t - 0.5) / 0.9))
					end
					sfx("WindHiss", { Volume = 0.3 })
					sfx("Whirl", { Volume = 0.45 })
				end },
				{ 0.175, function()
					RescueUI.Caption(say)
				end },
				{ 0.5, function()
					env.mark("rise")
					for _, s in away do
						local d = drift[s]
						if d then
							d.up = total
						end
					end
					sfx("WindHiss", { Volume = 0.45, Pitch = 1.2 }) -- rising
				end },
				{ 0.95, function()
					sfx("PetGreet", { Volume = 0.25, Pitch = 0.8 }) -- muffled, from inside
				end },
				{ 1.2, function()
					pose("reachUp", 0.2, outCubic)
					reaching = true
				end },
				{ 1.4, function()
					RescueUI.Caption(nil)
					-- the server's window runs from its result; a purchase after it is banked for the next landing
					local left = (tonumber(PetsConfig.Rescue.CallBack) or 20) - (os.clock() - (resultAt or os.clock())) - 0.5
					if offerBack and left >= 2 then
						env.mark("callBack")
						callBackOpen = true
						sfx("Notify", { Volume = 0.5 })
						local q = screenOf(at(c + UP * 5.5))
						RescueUI.ShowCallBack(left, env.buy, Vector2.new(clamp(q.X - 0.2, 0.28, 0.72), clamp(q.Y + 0.08, 0.3, 0.72)))
					end
					if #extra > 0 then -- saved all along: they come back down by themselves
						catch(extra, dataOf)
					end
				end },
				{ 2.2, function()
					env.mark("gone")
					sfx("Whirl", { Volume = 0.5, Pitch = 1.3 })
					sfx("WindHiss", { Stop = true })
				end },
				{ WHISK, function()
					env.mark("whiskEnd")
					if reaching and not caughtAny then
						pose("stand", 0.35) -- the hand drops
					end
					reaching = false
					if callBackOpen then
						RescueUI.DockCallBack()
					end
					for _, s in away do
						if not caught[s] then
							J.Form(s, 0) -- out of sight up there; a later call-back bursts it from where it went
						end
					end
					local hp = heroPet
					if hp then -- a smile down at the saved pet
						env.pvc.SetRevealPose(hp.model, "nuzzle", 0.3)
						gazeFn = function(): Vector3?
							return set:PointToObjectSpace(feetOf(hp)) + UP * (0.6 * hp.ext.Y)
						end
					end
				end },
			}
			run(list)
			if not env.wait(WHISK + (if #extra > 0 then 1.4 else 0.3)) then
				return nil
			end
		end

		-- 5. the greeting (v3-09): the saved pet runs into a hug while the run's money and distance count up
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
		env.clearSkip() -- a tap while the wind took the clouds (that never skips) is dropped, not carried into the greeting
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
					-- beside the player on screen (the pet near left, the player right); straight in front of the player it
					-- hid them, and at 1.1 + 0.35 x its length a 5-stud robin still hid their face (2026-12-19 captures)
					local spot = base + left * (1.4 + 0.6 * hp.len) + side * 0.7
					env.pvc.SetRevealPose(hp.model, "stand", 0.1)
					local walk = env.pvc.RevealWalkTo(hp.model, at(Vector3.new(spot.X, 0, spot.Z)), 1.4, at(Vector3.new(base.X, 0, base.Z)))
					if walk > 0.6 then
						env.pvc.RevealWalkTo(hp.model, at(Vector3.new(spot.X, 0, spot.Z)), walk / 0.6, at(Vector3.new(base.X, 0, base.Z)))
					end
					sfx("PetGreet", { Volume = 0.35 })
				end
			end },
			{ 0.27, function()
				if hp then
					RescueUI.Caption(SAY.saved)
				end
				sfx("LandingChime", { Volume = 0.35 })
			end },
			{ 0.6, function()
				pose("hugClose", 0.2, outCubic)
				if hp then
					env.pvc.SetRevealPose(hp.model, "nuzzle", 0.25)
					sfx("PetGreet", { Volume = 0.4, Pitch = 1.25 })
				end
			end },
			{ 1.05, function()
				env.mark("money")
				RescueUI.Caption(nil)
				local cash = tonumber(rewards.Stardust) or 0
				if cash > 0 then
					RescueUI.Run("money", cash)
					sfx("CoinGain", { Volume = 0.45 })
				end
			end },
			{ 1.68, function()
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
			table.insert(list, { 2.19, function()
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
		RescueUI.Caption(nil)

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

		-- 6. the tailwind (v3-10): the wind curls round the player, the feathers grow back, a crouch and a launch, up and
		-- away under the wind wipe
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
				sfx("Whirl", { Volume = 0.4, Pitch = 0.8 }) -- warm
				sfx("WindLoop", { Volume = 0.3 })
			end },
			{ 0.12, function()
				RescueUI.Caption(SAY.home)
			end },
			{ 0.18, function()
				sfx("WingCrystal", { Volume = 0.45 })
				pcall(env.pvc.PlayRevealBurst, bodyPos + UP * 1.5, "Rare") -- the feathers grow back in a sparkle
			end },
			{ 0.6, function()
				env.mark("launch")
				pose("crouchPad", 0.15, outCubic)
				State.WakePose = "charge"
				sfx("WingFlapBig", { Volume = 0.45 })
			end },
			{ 0.85, function()
				pose("flight", 0.2, outCubic)
				State.WakePose = "launch"
				sfx("LaunchWhoosh", { Volume = 0.35 })
				if env.stage and not calm then
					env.stage.Dust(at(standAt + UP * 0.2), Color3.fromRGB(212, 191, 255), 8, 3) -- the tailwind's puff under the feet
				end
			end },
			{ 1.1, function()
				env.mark("wipe")
				RescueUI.Caption(nil)
				sfx("Whirl", { Volume = 0.55 })
				wipeTo(1, 0.5) -- whole at 1.6 s, home (v3-10)
			end },
		})
		UITheme.animate(kLift, 1.6, function(u: number)
			if not dead then
				lift = if calm then 0 else 6 * smooth((u * 1.6 - 0.85) / 0.75)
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
		sfx("LandingChime", { Volume = 0.3 })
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
	look(shotFly, if calm then 0 else 0.4)
	if env.camera and type(env.camera.SetCutsceneShot) == "function" then
		env.camera.SetCutsceneShot({ Focus = env.from, Yaw = 0, Distance = 12, Height = 4, Drive = drive })
	end
	return W
end

return M
