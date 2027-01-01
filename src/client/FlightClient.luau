--!strict
-- FlightClient (S2, Wave 1): launch pad -> aim -> timing -> launch -> flight -> dive -> landing hand-off.
-- The client flies its own character (no server physics): Humanoid.PlatformStand = true and, every frame, the
-- HumanoidRootPart gets CFrame = corridor pose * bank * forward lean and AssemblyLinearVelocity = flight velocity so it
-- replicates smoothly. Never anchored; restored on landing, return and death (runToken guards every async callback).
-- Flight math: s advances at MaxSpeed (0.4 s ramp), steering (ox, oy) with smoothing + CorridorMath.softClampOffsets,
-- swept-sphere hits (+-60 studs index window, no per-frame tables) on the SpawnPlan rings/pickups and static clouds,
-- stamina drains 1/s; at 0, past HardMaxS or at the corridor end -> FlightEnded + a 0.45 s Icarus stall in open sky
-- (Day 3: no ground slabs, no landing ray): speed bleeds off and the flyer pitches back, then CutsceneClient.PlayReveal
-- plays the freefall and the pet rescue from the stall point with the PetDropReveal payload. Flight pose: Flight/BodyPose in
-- PreSimulation. Day 10: the body tilts on three springy axes (roll and nose into the turn, nose up in a climb), shared
-- as State.Tilt with the wings and the pose; position, hits and telemetry never see the tilt.
-- Timing (CONTRACTS 8): marker t ping-pongs 0 -> 1 in 0.5 s and back; signed offset = cycle time - 0.5 s (< 0 early,
-- > 0 late); the result is the band under the marker (LaunchUI.BandAt) and the band NAME is sent to the server, so
-- what the player sees is what the server multiplies. Fallback bands: Perfect within 0.06 s, Good within 0.16 s.
-- Input: WASD / arrows / thumbstick / left stick steer (W = climb); Space or ButtonA = LAUNCH / TAP; ButtonB = cancel
-- (aim) or dive (flight); Shift = dive now. All input is ignored (keys passed on) while UIModalOpen is true.
-- AutoTest hook per CONTRACTS 11b.
-- Day 17 (owner: "dont automatically spawn the player on the flying section, spawn them mid flight"): while the server
-- says IntroPending, the pad scene stays shut and, once the loading screen is ready (attribute LoadingReady), one
-- LaunchRequest asks for the intro flight; its LaunchConfirmed carries { Intro = true, StartS } and the flight starts in
-- open sky at full speed (no pad blend, ramp or launch hit-stop; clouds only burst).
-- Day 21 (owner): the flight ends when the stamina does. The stamina never promises more than the run can fly
-- (capStamina: HardMaxS, the corridor end), so the bar is empty exactly when the flight ends; Shift / ButtonB no longer
-- dive early (they ended flights with stamina left). A storm-cloud hit plays a short tumble (startTumble).
-- 2026-12-21 (owner: "Think a whole action movie scene setup"; docs/FILM_PLAN.md rows 8 to 11): the flight's films live in Cine/
-- (FlightFilm runs them): TakeoffFilm from the press of the button, HorizonFilm at a section's first arrival, OpeningFilm on the first join,
-- HomecomingFilm after the reveal. While one plays it flies the avatar: Films.Flown gives his speed, the AutoTest autopilot steers him
-- through what lies on the way, storm clouds burst harmlessly, and the stamina drains by the studs flown, so a film costs no flight.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ContextActionService = game:GetService("ContextActionService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared", 10) :: Instance
local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local CorridorMath = require(Shared:WaitForChild("CorridorMath", 10) :: ModuleScript) :: any
local SpawnPlan = require(Shared:WaitForChild("SpawnPlan", 10) :: ModuleScript) :: any
local LuckMath = require(Shared:WaitForChild("LuckMath", 10) :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig", 10) :: ModuleScript) :: any
local WorldConfig = require(Config:WaitForChild("WorldConfig", 10) :: ModuleScript) :: any
local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig", 10) :: ModuleScript) :: any
local FlightFolder = (script.Parent :: Instance):WaitForChild("Flight", 10) :: Instance
local FallbackLaunchUI = require(FlightFolder:WaitForChild("FallbackLaunchUI", 10) :: ModuleScript) :: any
local BodyPose = require(FlightFolder:WaitForChild("BodyPose", 10) :: ModuleScript) :: any
local FXKit = require(FlightFolder:WaitForChild("FXKit", 10) :: ModuleScript) :: any -- Day 8 pad twinkles
local FlightAim = require(FlightFolder:WaitForChild("FlightAim", 10) :: ModuleScript) :: any
local Films = require((script.Parent :: Instance):WaitForChild("Cine", 10):WaitForChild("FlightFilm", 10) :: ModuleScript) :: any

local M = {}

local PAD_ENTER = 18
local PAD_EXIT = 20 -- hysteresis so the card does not flicker on the pad edge
local PAD_CHECK_INTERVAL = 0.1
local PRESS_DEBOUNCE = 0.12 -- LaunchUI and the CAS key may both report one Space press
local HALF_CYCLE = 0.5
local RAMP_SECONDS = 0.4
local LAUNCH_BLEND = 0.5 -- pad pose -> corridor pose
local HIT_STOP = 0.06
-- 2026-12-22 (owner: "The launch bar, now looks a little weak, rework it"): the bar plays its hit out before he goes. Seconds
-- from the press to the take-off film and the server's call (HIT_CALM with Reduced Motion), the lens's stop, and when the bar's
-- light is down in the pad (LaunchUI's FREEZE + LIGHT)
local HIT_MOMENT: { [string]: number } = { Perfect = 0.34, Good = 0.3, Miss = 0.46 }
local HIT_CALM, HIT_FREEZE, PAD_LIGHT = 0.15, 0.08, 0.28
local FOV_PUNCH = 0.04 -- GDD 6B: 70 -> 66 in 40 ms during the hit-stop, then CameraController eases out to 80+
local PITCH = math.rad(55) -- forward lean in flight
-- Day 10 tilt: target at full input, hard cap, spring stiffness and damping per axis (under 1 = a small overshoot)
local TILT = {
	Roll = { max = math.rad(16), cap = math.rad(20), w = 9, z = 0.55 },
	Yaw = { max = math.rad(8), cap = math.rad(10), w = 7, z = 0.6 },
	Pitch = { max = math.rad(7), cap = math.rad(9), w = 8, z = 0.65 },
}
-- Day 18: items this far behind and ahead of s are swept. One frame moves up to MaxSpeed x 0.1 s (stepFlight caps dt
-- at 0.1): 81 studs at tier 16's 812 studs/s, so a fixed 60 skipped rings and clouds in a slow frame
local HIT_WINDOW = 102 -- WingsConfig.TOP_SPEED x 0.1 + 4; a number, as this file has no local register left
local WIND_LEAD, WIND_WIDE = 0.16, 10 -- the wind of fast wings is this many seconds before him, and this much wider than a cloud
local TELEMETRY_INTERVAL = 0.1 -- 10 Hz
local LOW_STAMINA = 0.2
local GATE_GRACE = 1.5 -- seconds of cloud immunity after each section gate
local SLOWMO_SCALE = 0.35
local SLOWMO_SECONDS = 0.7 -- first-time section arrival
-- the Icarus stall (DAY3_CUTSCENE_SPEC Beat 0): speed bleeds off, the flyer pitches back. 0.3 s since 2026-12-19: the
-- after-fall storyboards (qa/canvas/10-motion-storyboards/v2-01) start Aeolus's gust 0.3 s after stamina 0
local STALL_SECONDS = 0.3
local STALL_BACK = math.rad(35) -- pitched back this far at the apex
local STALL_DRAG = 6 -- 1/s: forward speed decay during the stall
local STALL_LIFT = 3 -- studs of weightless rise at the apex
local POSE_BLEND = 0.3 -- seconds to blend the flight pose in after the hit-stop
local REVEAL_WAIT = 8
local CONFIRM_TIMEOUT = 4 -- "Waiting for the server..." after this many seconds
local CONFIRM_GIVEUP = 12 -- back to the pad with "Launch failed" after this many
local AUTO_NOT_ON_PAD = 10
local INTRO_RESEND = 3 -- s between intro requests while the server still says IntroPending
local INTRO_LOAD_WAIT = 130 -- s: ask without the loading screen's LoadingReady after this (no loading screen; it waits 30 s, and up to 90 for an ad)
-- Day 21 (owner: "There should be an animation / cutscene whenever the player hits an obstacle", picked the short
-- tumble): steering locked, forward speed eased to TUMBLE_PACE and back (the stamina drains at the same pace, so a hit
-- costs no way), his body thrown about, two hard flaps to recover, and the camera swings out and back:
-- three ways, by turns (MomentsFilm.Storm). ReducedMotion: TUMBLE_CALM long and no camera swing.
local TUMBLE_SECONDS = 1.2
local TUMBLE_CALM = 0.7
local TUMBLE_PACE = 0.25
-- Wing Workshop glide-out (board v2-05): from stamina 0 the wings lock open flat and the speed eases from MaxSpeed to
-- GLIDE_END of it (smoothstep, so it averages LuckMath.GLIDE_PACE); a shimmer runs root to tip every GLIDE_SHIMMER s
local GLIDE_END = 2 * LuckMath.GLIDE_PACE - 1
local GLIDE_SHIMMER = 0.7
local GLIDE_SPREAD = 0.45 -- share of BodyPose "belly" (arms out) mixed into the flight pose while gliding
local AUTO_OFFSET: { [string]: number } = { Perfect = 0, Good = -0.11, Miss = -0.3 }
local BAND_TIMING: { [string]: string } = { Green = "Perfect", Lime = "Good", Yellow = "Good", Orange = "Miss", Red = "Miss" }
local REJECT_TEXT: { [string]: string } = {
	Loading = "Your data is still loading",
	Busy = "Finish your flight first",
	Cooldown = "Catching your breath...",
	TooFar = "Stand on the launch pad",
	NoCharacter = "Respawning...",
}

local State: any = nil
local ctx: any = nil
local ui: any = nil
local controls: any = nil
local remotes: { [string]: any } = {}
local player = Players.LocalPlayer

-- phase: "Hub" | "Aiming" | "Timing" | "Launching" | "Flying" | "Diving" | "Landed" | "Revealing"
-- (FlightState mirrors it, except "Landed" which stays FlightState "Diving" until the reveal starts)
local phase = "Hub"
local power = 1
local reenterBlockedUntil = 0 -- Day 3 Launchpad scene: no automatic re-entry for 1.5 s after Step Off
local lastPress = 0
local nextPadCheck = 0
local timingStart = 0
local lastHalf = 0
local streak = 0
local heat = 0 -- 0..1, how near the top the bar's marker is: the pad, his body, his wings and the lens answer it
local pendingTiming = "Good"
local modalOn = false -- LocalPlayer UIModalOpen (ScreenManager): player input is ignored while a modal is open
local runToken = 0
local sessionStart = 0
local introAskedAt = -math.huge
local introRun = false -- Day 17: this run is the intro flight

-- run
local items: { any } = {}
local collected: { [string]: boolean } = {}
local hitIdx = 1
local clouds: { any } = {}
local cloudIdx = 1
local cloudHit: { [string]: boolean } = {}
local s, ox, oy, vx, vy = 0, 0, 0, 0, 0
local speedNow = 0
local tilt = { Roll = 0, Yaw = 0, Pitch = 0 } -- springs; vel below
local tiltV = { Roll = 0, Yaw = 0, Pitch = 0 }
local flightClock = 0
local hitStopUntil = 0
local slowUntil = 0
local gateGraceUntil = 0
local lowFired = false
local bestZoneAtLaunch = 0
local telemetryAcc = 0
local startCF = CFrame.identity
local prevPos = Vector3.zero
local runEndedFired = false
-- Day 21: obstacle tumble (os.clock() times; tumbleUntil 0 = none)
local tumbleStart, tumbleUntil, tumbleSide = 0, 0, 1
local tumbleCam, tumbleRel, tumbleFov = false, Vector3.zero, 70
local tumbleWay: any = nil -- how this one goes (MomentsFilm's TUMBLES)
local wingsHeld = false -- the tumble holds State.CineWings
-- Wing Workshop glide-out: 0..1 through State.Run.GlideSeconds (flight time), the s it ends at, the shimmer
local gliding = false
local glideU, glideEnd, glideAt = 0, 0, 0
local glideFx: { { e: ParticleEmitter, at: number, n: number } } = {}

-- dive / landing
local diveStart = 0
local diveP0, diveV0 = Vector3.zero, Vector3.zero -- stall start position and forward velocity at stamina 0
local stallCF = CFrame.identity -- the character's held pose once the stall ends (until CutsceneClient takes over)
local landed = false
local landingCF = CFrame.identity
local revealPayload: any = nil
local handedOff = false

-- AutoTest
local autoSpec: { Power: number, Timing: string }? = nil
local autoConsumed = false
local autoSince = 0
local autoActive = false
local autoPickups = 0
local autoPress: string? = nil -- AutoTest presses by itself when the marker comes to this timing
-- The Auto-Launch pass (2026-12-25; its switch is on the launch screen). While State.AutoFly is on he launches by himself after
-- 1.5 s with a Good start, the autopilot steers until he takes the stick, the landing hurries (Pets/WakeReveal takes the
-- rarest cloud) and he is put back on the pad. Step Off or the switch ends it; a window that opens makes it wait.
local Auto: any = {
	Steer = false, -- the autopilot has the stick on this flight
	Much = 0, -- how much the wings fly by themselves on this flight, 0 .. 1 (FlightAim.Auto)
	Home = false, -- back from an automatic flight: onto the pad with him
	Aims = 0, -- how often he has stepped onto the pad
	Told = false, -- the ring streak's toast of this visit
} -- (one table: this module is at Luau's limit of 200 locals)

local charConns: { RBXScriptConnection } = {}

local poseRig: any = nil -- Flight/BodyPose rig while FlightClient poses the body
local poseAdd: any, poseMix: any = {}, { Film = {}, Pad = {} }
local poseStart = 0
local poseMode = "flight" -- "flight" | "crouch" (Launchpad scene)
local poseCoil = 0 -- how deep the crouch is, after heat
local poseFall = 0 -- 0 flying .. 1 the gasp at the end of the stall

-- Day 3 Launchpad scene (DAY3_CUTSCENE_SPEC Cutscene 1): glide onto the pad, crouch, low 3/4 rear camera, live power
-- feedback on the pad (neon, sparks, boost ring spin, FOV), walk and jump locked until Step Off or the launch
local PAD_GLIDE = 0.25
local REENTER_COOLDOWN = 1.5
local SCENE = { -- one table: this script is near the limit of 200 locals, which Studio counts sooner than the live game
	Cam = Vector3.new(5.5, 2.2, 11.5), -- camera, relative to the pad centre
	Look = Vector3.new(0, 4.5, -18),
	TouchX = 0.84, -- touch: the power card sits top-left and the launch bar beside it, so slide the camera sideways (same angle) until the avatar stands at this screen x
}
local CROUCH_DROP = 0.2 -- bent knees lift the feet a little: the root sits this much lower
local glideFrom: CFrame? = nil
local glideTo: CFrame? = nil
local glideStart = 0
local savedWalk: number? = nil
local savedJump: number? = nil
local ringParts: { BasePart } = {}
local ringOff: { CFrame } = {}
local ringCentre: { CFrame } = {}
local ringAngle = 0
local ringMoveCFs: { CFrame } = {}

-- helpers ------------------------------------------------------------------------------------------------------------

local function attr(name: string): any
	return player:GetAttribute(name)
end

local function rootPart(): BasePart?
	local char = player.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	return if hrp and hrp:IsA("BasePart") then hrp else nil
end

local function humanoid(): Humanoid?
	local char = player.Character
	return char and char:FindFirstChildOfClass("Humanoid")
end

local function reduced(): boolean
	return State.Settings.ReducedMotion == true
end

local function module(name: string): any
	return if ctx then ctx.Get(name) else nil
end

local function easeOut(u: number): number
	local v = math.clamp(u, 0, 1)
	return 1 - (1 - v) * (1 - v)
end

local function uiCall(fnName: string, ...: any)
	local u = ui
	if u and type(u[fnName]) == "function" then
		local ok, err = pcall(u[fnName], ...)
		if not ok then
			warn("[FlightClient] LaunchUI." .. fnName .. " failed: " .. tostring(err))
		end
	end
end

-- Day 2 P5 hero pad (Hub.luau): its PadGlow neon follows the power slider (cyan -> white -> rich gold) and its
-- PadSparks run while the player aims or times; nil = idle cyan, sparks off.
local PAD_CYAN, PAD_WHITE, PAD_GOLD = Color3.fromRGB(80, 235, 255), Color3.fromRGB(205, 222, 228), Color3.fromRGB(255, 190, 40)
local padParts: { Instance }? = nil
-- Day 8: a client-local companion to the pad's PadSparks once vfx_twinkle_fb is uploaded: looping four-point
-- twinkles riding the same updraft in the power colour (a few a second, scaled with power; off under ReducedMotion).
-- Kept out of padParts so the 15-80 / s spark rates never apply to it
local padTwinkle: ParticleEmitter? = nil
local padLamp: PointLight? = nil -- lights him from below as the bar's marker nears the top (heat)
local function padGlow(frac: number?)
	if not padParts then
		local hub = workspace:FindFirstChild("HubIsland")
		local pad = hub and hub:FindFirstChild("LaunchPad")
		if not pad then
			return
		end
		padParts = {}
		local sparkHost: Instance? = nil
		for _, d in pad:GetDescendants() do
			if (d:IsA("BasePart") and d:GetAttribute("PadGlow")) or d:IsA("ParticleEmitter") then
				table.insert(padParts :: { Instance }, d)
				local par = d.Parent
				if d:IsA("ParticleEmitter") and par and par:IsA("BasePart") then
					sparkHost = par
				end
			end
		end
		local tw = FXKit.T.twinkle
		if tw and sparkHost then
			padTwinkle = FXKit.emitter(sparkHost, {
				tex = tw,
				book = "loop",
				life = NumberRange.new(1.2, 2),
				size = FXKit.seq({ 0, 1.6, 0 }, 0.35),
				alpha = FXKit.seq({ 0.1, 0, 1 }),
				speed = NumberRange.new(5, 9),
				accel = Vector3.new(0, 3, 0),
				spread = Vector2.new(10, 10),
				name = "PadTwinkle",
			})
		end
		if sparkHost then
			local l = Instance.new("PointLight")
			l.Name, l.Range, l.Brightness, l.Shadows = "PadLamp", 24, 0, false
			l.Parent = sparkHost
			padLamp = l
		end
	end
	local col = PAD_CYAN
	if frac then
		local u = math.clamp((frac - 0.1) / 0.9, 0, 1)
		col = if u < 0.5 then PAD_CYAN:Lerp(PAD_WHITE, u * 2) else PAD_WHITE:Lerp(PAD_GOLD, u * 2 - 1)
	end
	local u = if frac then math.clamp((frac - 0.1) / 0.9, 0, 1) else 0
	local hot = if frac then heat else 0
	if padLamp then -- in the pad's own colour: whiter or stronger, his wings and the deck burn out
		padLamp.Color, padLamp.Brightness = col, 1.4 * hot
	end
	for _, d in padParts :: { Instance } do
		if d:IsA("ParticleEmitter") then
			d.Enabled = frac ~= nil
			d.Color = ColorSequence.new(col)
			d.Rate = (15 + 65 * u) * (1 + hot) -- updraft sparks 15 -> 80 per second, rising faster with power
			d.Speed = NumberRange.new(4 + 6 * u, 8 + 10 * u)
		elseif d.Parent then
			(d :: BasePart).Color = col
		end
	end
	local tw = padTwinkle
	if tw then
		tw.Enabled = frac ~= nil and not reduced()
		tw.Color = ColorSequence.new(Color3.new(1, 1, 1), col)
		tw.Rate = 3 + 9 * u
		tw.Speed = NumberRange.new(5 + 4 * u, 9 + 6 * u)
	end
end

local function setPhase(p: string)
	phase = p
	State.SetFlightState(if p == "Landed" then "Diving" else p)
	if p ~= "Launching" then -- the pad stays lit until the bar's light is down in it (resolveTiming)
		padGlow(if p == "Aiming" or p == "Timing" then power else nil)
	end
end

local function setAuto(state: string)
	if autoActive then
		player:SetAttribute("AutoTestState", state)
		if state == "Done" or string.sub(state, 1, 7) == "Failed:" then
			autoActive = false
		end
	end
end

local function rootHeight(): number
	local h = humanoid()
	local root = rootPart()
	if h and root and h.RigType == Enum.HumanoidRigType.R15 then
		return h.HipHeight + root.Size.Y / 2
	end
	return 3
end

local function padDistance(): number
	local root = rootPart()
	if not root then
		return math.huge
	end
	local pad = WorldConfig.Hub.LaunchPad :: Vector3
	local dx, dz = root.Position.X - pad.X, root.Position.Z - pad.Z
	return math.sqrt(dx * dx + dz * dz)
end

local function byS(a: any, b: any): boolean
	return a.S < b.S
end

-- flight pose (client-local, procedural; the poses live in Flight/BodyPose) --------------------------------------------

local function poseStop()
	if poseRig then
		BodyPose.Release(poseRig)
		poseRig = nil
	end
end

local function poseBegin(char: Model, at: number)
	poseStop()
	poseRig = BodyPose.Bind(char)
	poseStart, poseFall = at, 0
end

-- RunService.PreSimulation: runs after the Animator wrote this frame's Transforms, so the pose wins.
local function stepPose(dt: number)
	local rig = poseRig
	if not rig or State.BodyPosed then -- the wake-up cutscene has the body
		return
	end
	local now = os.clock()
	if now < poseStart then
		return -- hit-stop: keep the frozen pad pose
	end
	local w = easeOut((now - poseStart) / POSE_BLEND)
	local lean = State.FilmPose -- a film's own pose, mixed in by its weight (FlightFilm.Lean)
	if poseMode == "crouch" then -- he coils deeper as the bar's marker nears the top (TakeoffFilm's pose: it takes him from there)
		local coil = BodyPose.POSES.padCharge
		poseCoil += (0.7 * heat - poseCoil) * (1 - math.exp(-18 * dt))
		local base = if coil then BodyPose.Mix(BodyPose.POSES.crouchPad, coil, poseCoil, poseMix.Pad) else BodyPose.POSES.crouchPad
		BodyPose.Apply(rig, if lean then BodyPose.Mix(base, BodyPose.Get(lean.Name, rig), lean.W, poseMix.Film) else base, w)
		return
	end
	local pose = BodyPose.POSES.flight
	if poseFall > 0 then
		pose = BodyPose.Mix(pose, BodyPose.Get(if tumbleWay then tumbleWay.Pose else "fallGasp", rig), poseFall, poseMix)
	elseif gliding then -- Wing Workshop glide-out: the arms spread out beside the locked wings
		pose = BodyPose.Mix(pose, BodyPose.Get("belly", rig), GLIDE_SPREAD * math.min(1, glideU * 4), poseMix)
	end
	if lean then
		pose = BodyPose.Mix(pose, BodyPose.Get(lean.Name, rig), lean.W, poseMix.Film)
	end
	local root = rootPart()
	local beat, t = State.Beat, State.Tilt
	local up = if root then root.CFrame:VectorToObjectSpace(CorridorMath.UP) else Vector3.yAxis
	local on = 1 - poseFall
	BodyPose.FlightAdd(poseAdd, now, (if t then t.Roll else 0) * on, (if t then t.Pitch else 0) * on, (if t then t.Yaw else 0) * on,
		if beat then beat.f else 0, (if beat then beat.w else 0) * on, if beat then beat.amp else 0, up, reduced())
	BodyPose.Apply(rig, pose, w, poseAdd)
end

-- one frame of the three tilt springs; ux, uy = how hard the flyer is turning right / climbing, -1..1
local function stepTilt(ux: number, uy: number, dt: number, now: number)
	local calm = reduced()
	local goal = { Roll = -ux, Yaw = -ux, Pitch = uy }
	local n = math.max(1, math.ceil(dt * 60 - 0.01)) -- substeps of 1/60 s or less: stable at low frame rates
	local h = dt / n
	local out = { Roll = 0, Yaw = 0, Pitch = 0 }
	for k, T in TILT do
		local x, v, g = tilt[k], tiltV[k], if calm then 0 else goal[k] * T.max
		for _ = 1, n do
			v += (T.w * T.w * (g - x) - 2 * T.z * T.w * v) * h
			x += v * h
		end
		tilt[k], tiltV[k] = x, v
		out[k] = x
	end
	if not calm then -- a slow wander, so straight flight still floats
		out.Roll += math.rad(1) * math.sin(now * 1.95)
		out.Yaw += math.rad(0.6) * math.sin(now * 1.45 + 1.3)
	end
	for k, T in TILT do
		out[k] = math.clamp(out[k], -T.cap, T.cap)
	end
	State.Tilt = out
end

-- the body's turn away from the corridor frame: nose into the turn, roll, then the forward lean
local function tiltCF(lean: number, k: number): CFrame
	local t = State.Tilt
	if not t then
		return CFrame.Angles(-lean, 0, 0)
	end
	return CFrame.Angles(0, t.Yaw * k, 0) * CFrame.Angles(0, 0, t.Roll * k) * CFrame.Angles(-(lean - t.Pitch * k), 0, 0)
end

-- launch UI / pad ----------------------------------------------------------------------------------------------------

local function updateDestination()
	local tier = tonumber(attr("EquippedWingTier")) or 1
	local pct = tonumber(attr("SpeedPctBonus")) or 0
	local species = attr("EquippedPetSpecies")
	if type(species) == "string" and species ~= "" then
		local ok, st = pcall(PetsConfig.EquipStatsFor, species, attr("EquippedPetScale"), attr("EquippedPetMut"))
		if ok and type(st) == "table" then
			pct += tonumber(st.SpeedPct) or 0
		end
	end
	-- Wing Workshop levels as ProfileManager shows them (FlightBudget counts each up to the tier's cap), glide included
	local maxSpeed, baseMaxS = LuckMath.FlightBudget(tier, power, "Good", WorkshopConfig.Levels(attr("Workshop")), pct)
	State.LaunchSpeed = maxSpeed -- TakeoffFilm sets its marks by it before the server has answered
	uiCall("SetDestination", ZonesConfig.ZoneAt(baseMaxS), baseMaxS)
end

local onLaunchPressed: () -> () -- forward declarations (CAS handlers below call them)
local onCancel: () -> ()
local endFlight: (reason: string) -> ()

-- every bound action passes its key on to the open modal (ButtonA selects, ButtonB closes) instead of acting
local function launchAction(_name: string, inputState: Enum.UserInputState, _input: InputObject): Enum.ContextActionResult
	if modalOn then
		return Enum.ContextActionResult.Pass
	end
	if inputState == Enum.UserInputState.Begin then
		onLaunchPressed()
	end
	return Enum.ContextActionResult.Sink
end

local function cancelAction(_name: string, inputState: Enum.UserInputState, _input: InputObject): Enum.ContextActionResult
	if modalOn then
		return Enum.ContextActionResult.Pass
	end
	if inputState == Enum.UserInputState.Begin then
		onCancel()
	end
	return Enum.ContextActionResult.Sink
end

local function sinkAction(_name: string, _state: Enum.UserInputState, _input: InputObject): Enum.ContextActionResult
	return if modalOn then Enum.ContextActionResult.Pass else Enum.ContextActionResult.Sink -- no jumping / shift-lock toggles mid-flight
end

local function bindLaunchKeys(on: boolean)
	if on then
		local high = Enum.ContextActionPriority.High.Value
		ContextActionService:BindActionAtPriority("ConstellationLaunch", launchAction, false, high, Enum.KeyCode.Space, Enum.KeyCode.ButtonA)
		-- Step Off: X / ButtonB (Escape belongs to the Roblox menu and never reaches ContextActionService)
		ContextActionService:BindActionAtPriority("ConstellationCancel", cancelAction, false, high, Enum.KeyCode.X, Enum.KeyCode.ButtonB)
	else
		ContextActionService:UnbindAction("ConstellationLaunch")
		ContextActionService:UnbindAction("ConstellationCancel")
	end
end

local function bindFlightKeys(on: boolean)
	if on then
		local high = Enum.ContextActionPriority.High.Value
		-- Day 21: Shift / ButtonB dived at once and ended flights with stamina left; they are only sunk now (no shift-lock toggle)
		ContextActionService:BindActionAtPriority("ConstellationSink", sinkAction, false, high, Enum.KeyCode.Space, Enum.KeyCode.ButtonA,
			Enum.KeyCode.LeftShift, Enum.KeyCode.RightShift, Enum.KeyCode.ButtonB)
	else
		ContextActionService:UnbindAction("ConstellationSink")
	end
end

local function padCentre(): Vector3
	return WorldConfig.Hub.LaunchPad :: Vector3
end

-- floor under the pad centre (the medallion top), never the character
local function padTopY(): number
	local pad = padCentre()
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { player.Character :: Instance }
	local hit = workspace:Raycast(Vector3.new(pad.X, pad.Y + 30, pad.Z), Vector3.new(0, -60, 0), params)
	return if hit then hit.Position.Y else (WorldConfig.Hub.TopY :: number) + 1.5
end

-- the hub HUD (sidebar, currencies) steps aside so the launch controls own the screen
local function setHubHud(on: boolean)
	local hc = module("HUDController")
	local g = if hc and type(hc.Gui) == "function" then hc.Gui() else nil
	if g and g:IsA("ScreenGui") then
		g.Enabled = on
	end
end

local function lockMove(on: boolean)
	local h = humanoid()
	if not h then
		savedWalk, savedJump = nil, nil
		return
	end
	if on then
		if savedWalk == nil then
			local speed, jumpPower, jumpHeight = Films.Stride(h)
			savedWalk, savedJump = speed, if h.UseJumpPower then jumpPower else jumpHeight
		end
		h.WalkSpeed = 0
		h.JumpPower, h.JumpHeight = 0, 0
	elseif savedWalk ~= nil then
		h.WalkSpeed = savedWalk
		if h.UseJumpPower then
			h.JumpPower = savedJump or 50
		else
			h.JumpHeight = savedJump or 7.2
		end
		savedWalk, savedJump = nil, nil
	end
end

local function sceneShot()
	State.LaunchPower = power * (1 + 0.6 * heat) -- Flight/WingMotion scales the charge tremble with it
	local cam = module("CameraController")
	if not cam or type(cam.SetCutsceneShot) ~= "function" then
		return
	end
	local c = padCentre()
	local u = math.clamp((power - 0.1) / 0.9, 0, 1)
	local fov = 66 - 6 * u - 4 * heat
	local pos, look = c + SCENE.Cam, c + SCENE.Look
	local vp = workspace.CurrentCamera and workspace.CurrentCamera.ViewportSize
	if UserInputService.TouchEnabled and vp and vp.Y > 0 then
		local fwd = (look - pos).Unit
		local right = fwd:Cross(Vector3.yAxis).Unit
		local rel = c + Vector3.new(0, 3, 0) - pos -- the crouched body's middle
		local want = (2 * SCENE.TouchX - 1) * rel:Dot(fwd) * math.tan(math.rad(fov / 2)) * vp.X / vp.Y
		local shift = right * (rel:Dot(right) - want)
		pos += shift
		look += shift
	end
	cam.SetCutsceneShot({ Focus = c, Pos = pos, Look = look, Yaw = 0, Distance = 0, Height = 0, Fov = fov, Rate = 8 })
end

-- holo boost rings (Hub.luau, s = 9 / 19 / 29 on the corridor line): collected once, spun about the flight line
local function findRings()
	if #ringParts > 0 then
		return
	end
	local hub = workspace:FindFirstChild("HubIsland")
	local pad = hub and hub:FindFirstChild("LaunchPad")
	if not pad then
		return
	end
	for _, ring in pad:GetChildren() do
		if ring.Name == "BoostRing" and ring:IsA("Model") then
			local _, size = ring:GetBoundingBox()
			local centre: CFrame? = nil
			local best = math.huge
			for _, s0 in { 9, 19, 29 } do
				local f = CorridorMath.frameAt(s0, 0, 0)
				local d = (f.Position - ring:GetBoundingBox().Position).Magnitude
				if d < best then
					best, centre = d, f
				end
			end
			if centre and best < size.Magnitude then
				for _, p in ring:GetChildren() do
					if p:IsA("BasePart") then
						table.insert(ringParts, p)
						table.insert(ringOff, (centre :: CFrame):ToObjectSpace(p.CFrame))
						table.insert(ringCentre, centre :: CFrame)
					end
				end
			end
		end
	end
end

local function stepScene(dt: number, now: number)
	local root = rootPart()
	if root and glideTo and glideFrom then
		local u = math.clamp((now - glideStart) / PAD_GLIDE, 0, 1)
		root.CFrame = (glideFrom :: CFrame):Lerp(glideTo :: CFrame, easeOut(u))
		root.AssemblyLinearVelocity = Vector3.zero
		if u >= 1 then
			glideFrom = nil -- hold no more: walk and jump are locked, the humanoid stands there
		end
	end
	if #ringParts > 0 and not reduced() then
		local u = math.clamp((power - 0.1) / 0.9, 0, 1)
		ringAngle = (ringAngle + (1.2 + 3.3 * u) * dt) % (2 * math.pi)
		table.clear(ringMoveCFs)
		for i, c in ringCentre do
			ringMoveCFs[i] = c * CFrame.Angles(0, 0, ringAngle) * ringOff[i]
		end
		workspace:BulkMoveTo(ringParts, ringMoveCFs, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

function Auto.Next()
	local mine = Auto.Aims
	task.delay(1.5, function()
		if State.AutoFly and Auto.Aims == mine and phase == "Aiming" and not modalOn and not autoPress then
			autoPress = "Good"
		end
	end)
end

function Auto.Show()
	uiCall("SetAuto", string.find("," .. (attr("PassesOwned") or "") .. ",", ",AutoLaunch,", 1, true) ~= nil, State.AutoFly == true)
end

function Auto.Set(on: boolean)
	if on == (State.AutoFly == true) then
		return
	end
	State.AutoFly = on
	remotes.HubAction:FireServer("AutoFly", { On = on })
	Auto.Show()
	if on then
		Auto.Next()
	else
		autoPress = nil
	end
end

local function enterAim()
	Auto.Aims += 1
	setPhase("Aiming")
	local takeoff = Films.Load("TakeoffFilm") -- its clouds and its sky are ready before the press
	if takeoff then
		takeoff.Prepare()
	end
	Films.Load("HorizonFilm")
	-- Day 4: no flight yet (BestZone is 0 until the first landing) = the short first-launch scene
	uiCall("SetFirstRun", (tonumber(attr("BestZone")) or 0) <= 0 and (tonumber(attr("PetCount")) or 0) <= 0)
	uiCall("SetPhase", "Aim")
	uiCall("SetPower", power)
	updateDestination()
	if (tonumber(attr("PetCount")) or 0) >= (tonumber(attr("BagCapacity")) or math.huge) then
		State.Signals.Toast:Fire("Error", { Text = "Your bag is full! New pets turn into money" })
	end
	bindLaunchKeys(true)
	-- the ping-pong timing bar cycles from the start, beside the power slider (one press launches)
	timingStart = os.clock()
	lastHalf, heat, autoPress = 0, 0, nil
	Auto.Show()
	if State.AutoFly then
		Auto.Next()
	end
	local root = rootPart()
	if root then
		local pad = padCentre()
		local at = Vector3.new(pad.X, padTopY() + rootHeight() - CROUCH_DROP, pad.Z)
		glideFrom, glideTo, glideStart = root.CFrame, CFrame.lookAt(at, at - Vector3.zAxis), os.clock()
	end
	lockMove(true)
	local char = player.Character
	if char then
		poseMode = "crouch"
		poseBegin(char, os.clock())
	end
	findRings()
	local cam = module("CameraController")
	if cam then
		cam.SetMode("Cutscene")
	end
	sceneShot()
	-- DynamicHUD fades the chrome on the Aiming state change (0.25 s); switch the rest off once that fade has played
	task.delay(0.3, function()
		if phase ~= "Hub" then
			setHubHud(false)
		end
	end)
end

local function leaveAim()
	bindLaunchKeys(false)
	uiCall("SetPhase", "Hidden")
	setPhase("Hub")
	glideFrom, glideTo = nil, nil
	lockMove(false)
	poseStop()
	local cam = module("CameraController")
	if cam then
		cam.SetMode("Default")
	end
	setHubHud(true)
	reenterBlockedUntil = os.clock() + REENTER_COOLDOWN
end

local function backToPad()
	Films.Stop("Abort")
	if padDistance() <= PAD_ENTER and attr("ActiveState") == "Hub" then
		enterAim()
	else
		leaveAim()
	end
end

local function bandTiming(t: number): string
	local band: any = nil
	if ui and type(ui.BandAt) == "function" then
		local ok, b = pcall(ui.BandAt, t)
		if ok then
			band = b
		end
	end
	if not BAND_TIMING[band] then
		band = FallbackLaunchUI.BandAt(t)
	end
	return BAND_TIMING[band] or "Miss"
end

local function resolveTiming(now: number)
	local offset = (now - timingStart) % (2 * HALF_CYCLE) - HALF_CYCLE
	if Players.LocalPlayer:GetAttribute("ShipPerfect") == true then -- the airship's perk: the bar stops at its best wherever he presses
		offset = 0
	end
	local t = 1 - math.abs(offset) / HALF_CYCLE
	local timing = bandTiming(t)
	autoPress = nil
	uiCall("SetMarker", t)
	streak = if timing == "Perfect" then streak + 1 else 0
	uiCall("ShowResult", timing, offset, streak)
	State.Signals.LaunchResolved:Fire(timing, offset, streak)
	State.PlaySfx("Timing" .. timing)
	pendingTiming = timing
	bindLaunchKeys(false)
	setPhase("Launching")
	uiCall("SetPhase", "Hidden") -- the card and the buttons go; the bar stays for its hit (ShowResult)
	local token, calm = runToken, reduced()
	local cam = module("CameraController")
	if cam and not calm then
		cam.HitStop(HIT_FREEZE)
	end
	task.delay(PAD_LIGHT, function()
		if runToken ~= token or phase ~= "Launching" or calm or timing == "Miss" then
			return
		end
		heat = 1
		padGlow(1)
		FXKit.pulse(padCentre() + Vector3.new(0, 5, 0), PAD_GOLD, 50, 0.45)
		State.Signals.CameraShake:Fire(if timing == "Perfect" then 0.7 else 0.4, 0.22)
	end)
	task.delay(if calm then HIT_CALM else HIT_MOMENT[timing], function()
		if runToken ~= token or phase ~= "Launching" then
			return
		end
		padGlow(nil)
		if padTwinkle then -- Cine/TakeoffFilm's lens comes down among them
			padTwinkle:Clear()
		end
		remotes.LaunchRequest:FireServer(power, timing)
		-- the run starts at the take-off film's crack (onLaunchConfirmed)
		Films.Run("TakeoffFilm", { Timing = timing, Top = padTopY(), Flash = function()
			local vfx = module("CorridorVFXClient")
			if vfx and type(vfx.LaunchFlash) == "function" then
				vfx.LaunchFlash(0, timing, true)
			end
		end })
		-- the server always answers on a reliable remote, so a slow answer is lag: say so first, give up only much later
		-- (a confirm that still lands after giving up starts the flight anyway; the server already owns that run)
		task.delay(CONFIRM_TIMEOUT, function()
			if runToken == token and phase == "Launching" then
				State.Toast("Info", { Text = "Waiting for the server..." })
			end
		end)
		task.delay(CONFIRM_GIVEUP, function()
			if runToken == token and phase == "Launching" then
				State.Toast("Error", { Text = "Launch failed, try again" })
				setAuto("Failed:NoConfirm")
				backToPad()
			end
		end)
	end)
end

onLaunchPressed = function()
	local now = os.clock()
	if (modalOn and not autoActive) or now - lastPress < PRESS_DEBOUNCE then
		return
	end
	lastPress = now
	if phase == "Aiming" or phase == "Timing" then
		resolveTiming(now)
	end
end

onCancel = function()
	if not modalOn and (phase == "Aiming" or phase == "Timing") then
		Auto.Set(false)
		leaveAim()
	end
end

local function startAutoLaunch(spec: { Power: number, Timing: string })
	autoActive = true
	autoPickups = 0
	player:SetAttribute("AutoTestPickups", 0)
	player:SetAttribute("AutoTestFinalS", 0)
	setAuto("Launching")
	local token = runToken
	task.spawn(function()
		power = spec.Power
		uiCall("SetPower", power)
		updateDestination()
		task.wait(0.5)
		if runToken ~= token or phase ~= "Aiming" then
			setAuto("Failed:LeftPad")
			return
		end
		-- Studio-only QATimingHold: keep the scene and its timing bar up long enough for a review screenshot
		task.wait(if RunService:IsStudio() and attr("QATimingHold") == true then 3 else 0.7)
		if runToken ~= token or phase ~= "Aiming" then
			setAuto("Failed:TimingLost")
			return
		end
		autoPress = spec.Timing
	end)
end

local function stepPad(now: number)
	if now < nextPadCheck then
		return
	end
	nextPadCheck = now + PAD_CHECK_INTERVAL
	local d = padDistance()
	local h = humanoid()
	local alive = attr("ActiveState") == "Hub" and attr("DataLoaded") == true and h ~= nil and h.Health > 0
	local intro = attr("IntroPending") == true or Films.Opening == true
	local ready = alive and not intro
	local spec = autoSpec
	local autoWaiting = spec ~= nil and not autoConsumed
	local blocked = (modalOn or State.CineBusy ~= nil) and not autoWaiting and not autoActive -- the card returns when the modal (or a Day 12 scene) closes
	if phase == "Hub" then
		if intro then
			-- Day 17: the server starts the intro flight on this request (power and timing are ignored for it). The first join's
			-- film (Cine/OpeningFilm) comes before it and sends the request itself
			if alive and not Films.Opened then
				Films.Opening = true
				local film = Films.Load("OpeningFilm")
				Films.Opened = not film or film.Try(function()
					remotes.LaunchRequest:FireServer(1, "Good")
				end)
				Films.Opening = not Films.Opened
			elseif State.CineBusy ~= nil then
				return
			elseif alive and (attr("LoadingReady") == true or now - sessionStart > INTRO_LOAD_WAIT) and now - introAskedAt > INTRO_RESEND then
				introAskedAt = now
				remotes.LaunchRequest:FireServer(1, "Good")
			end
		elseif Auto.Home and ready and not blocked then
			Auto.Home = false
			local root = rootPart()
			if root and State.AutoFly then
				local pad = padCentre()
				local at = Vector3.new(pad.X, padTopY() + rootHeight(), pad.Z)
				root.CFrame = CFrame.lookAt(at, at - Vector3.zAxis)
				nextPadCheck = now
			end
		elseif ready and not blocked and d <= PAD_ENTER and (now >= reenterBlockedUntil or autoWaiting) then
			enterAim()
		elseif autoWaiting and not Auto.PadFailed and now - autoSince > AUTO_NOT_ON_PAD then
			Auto.PadFailed = true
			player:SetAttribute("AutoTestState", "Failed:NotOnPad")
		end
	elseif phase == "Aiming" or phase == "Timing" then
		if d > PAD_EXIT or not ready or blocked then
			leaveAim()
			return
		end
	end
	if spec and autoWaiting and phase == "Aiming" then
		autoConsumed = true
		startAutoLaunch(spec)
	end
end

local function stepTiming(now: number)
	local offset = (now - timingStart) % (2 * HALF_CYCLE) - HALF_CYCLE
	local t = 1 - math.abs(offset) / HALF_CYCLE
	uiCall("SetMarker", t)
	local half = math.floor((now - timingStart + HALF_CYCLE) / (2 * HALF_CYCLE))
	if half ~= lastHalf then
		lastHalf = half
		State.PlaySfx("TimingTick", { Volume = 0.7 }) -- marker at the top of the bar (the Perfect point)
	end
	local h = if reduced() then 0 else math.floor(math.clamp((t - 0.35) / 0.65, 0, 1) ^ 2 * 16 + 0.5) / 16 -- in steps: the pad has many parts
	if h ~= heat then
		heat = h
		padGlow(power)
		sceneShot()
	end
	if autoPress and offset >= AUTO_OFFSET[autoPress] and bandTiming(t) == autoPress then
		resolveTiming(now)
	end
end

-- flight -------------------------------------------------------------------------------------------------------------

-- the player's own stick and keys: right and up
function Auto.Stick(): (number, number)
	local mv = Vector3.zero
	if controls and type(controls.GetMoveVector) == "function" then
		mv = controls:GetMoveVector()
	else
		local h = humanoid()
		if h then
			mv = h.MoveDirection
		end
	end
	local ix, iy = mv.X, -mv.Z
	if not UserInputService:GetFocusedTextBox() then
		if UserInputService:IsKeyDown(Enum.KeyCode.Left) then
			ix -= 1
		end
		if UserInputService:IsKeyDown(Enum.KeyCode.Right) then
			ix += 1
		end
	end
	return ix, iy
end

-- Day 21 (owner: "the game / flying section ends before the stamina is gone"): the flight stops at HardMaxS (and the
-- corridor end) whatever the stamina says, so rings past that cap left stamina in the bar. The stamina never promises
-- more than the studs left to there at MaxSpeed: the bar empties exactly when the flight ends.
local function capS(r: any): number
	return math.min(r.HardMaxS, CorridorMath.LENGTH)
end

-- Wing Workshop: and the glide-out's studs (r.GlideS) are kept for after the stamina
local function capStamina(r: any)
	r.Stamina = math.clamp(r.Stamina, 0, math.max(0, (capS(r) - r.GlideS - s) / math.max(1, r.MaxSpeed)))
end

-- Day 21: the tumble's camera, every frame (CameraController Drive shot): from the chase view out to where its way has the lens
-- and back, looking at the flyer at the widest point
local function tumbleView(): (CFrame, number)
	local root = rootPart()
	local p = if root then root.Position else CorridorMath.worldPos(s, ox, oy)
	local u = math.clamp((os.clock() - tumbleStart) / math.max(0.01, tumbleUntil - tumbleStart), 0, 1)
	local w = math.sin(math.pi * u)
	local eye = p + tumbleWay.Eye(tumbleRel, w, tumbleSide)
	return CFrame.lookAt(eye, p + CorridorMath.DIR * (30 * (1 - w)), CorridorMath.UP) * CFrame.Angles(0, 0, tumbleWay.Tip * Films.Moments.Roll(u, tumbleSide)), tumbleFov
end

-- Day 21: the end of a tumble (or the flight it was in): the camera back to the chase cam, the wings and body let go
local function stopTumble()
	tumbleUntil = 0
	poseFall, tumbleWay = 0, nil
	if tumbleCam then
		tumbleCam = false
		local cam = module("CameraController")
		if cam and cam.GetMode() == "Cutscene" and not Films.Now() then -- a new section's film took it over at the gate
			cam.SetMode("Flight")
		end
	end
	if wingsHeld then
		wingsHeld = false
		State.CineWings, State.TrainFlapAt, State.TrainAmp = nil, nil, nil
	end
end

-- Day 21: a storm cloud hit at `cloud` starts the tumble (a second hit during one does nothing); it spins
-- away from the cloud
local function startTumble(now: number, cloud: any)
	if now < tumbleUntil then
		return
	end
	local calm = reduced()
	tumbleStart, tumbleUntil = now, now + (if calm then TUMBLE_CALM else TUMBLE_SECONDS)
	tumbleSide = if ox >= (tonumber(cloud.Ox) or 0) then -1 else 1
	tumbleWay = Films.Moments.Storm(tumbleUntil - now)
	if State.CineWings == nil or wingsHeld then
		wingsHeld = true
		State.CineWings = tumbleWay.Wings -- stepFlight turns it into the recovery flaps
	end
	State.PlaySfx("DiveWhoosh", { Volume = 0.5, Pitch = 1.3 })
	local cam = module("CameraController")
	local view = workspace.CurrentCamera
	local root = rootPart()
	if not calm and not tumbleCam and cam and view and root and cam.GetMode() == "Flight" then
		tumbleCam = true
		tumbleRel, tumbleFov = view.CFrame.Position - root.Position, view.FieldOfView
		cam.SetMode("Cutscene")
		cam.SetCutsceneShot({ Focus = root.Position, Yaw = 0, Distance = 0, Height = 0, Drive = tumbleView })
	end
end

local function collect(it: any, r: any)
	collected[it.Id] = true
	local effect: any
	if it.Kind == "Ring" then
		effect = { Kind = "Ring" } -- luck and money (FlightServer); since 2026-12-25 no more way
		State.PlaySfx("RingChime")
		Films.Moments.Ring()
	else
		effect = { Kind = it.Effect, Amount = it.Amount }
		State.PlaySfx("PickupChime")
	end
	remotes.PickupClaim:FireServer(r.RunId, it.Id)
	State.Signals.PickupCollected:Fire(it, effect)
end

-- frontier only: storm clouds of sections he has outgrown burst into mist (REF-172)
local function costly(c: any): boolean
	return c.ZoneId >= math.max(bestZoneAtLaunch, tonumber(attr("EquippedWingTier")) or 1)
end

-- how near he must pass an item to have it (CatchReach: the Sky Magnet)
local function reachOf(it: any): number
	return SpawnPlan.HitRadius(it, (State.Run :: any).MaxSpeed) + (attr("CatchReach") or 0)
end

local aim = FlightAim.New(items, clouds, collected, reachOf, function(c: any): boolean
	return (State.Run :: any).MaxSpeed < SpawnPlan.WIND_SPEED and not cloudHit[c.Id] and costly(c) and not attr("QAHit")
end)

-- the stick this frame (`aim` holds where he is): the hand's with its help, or the wings' own (Flight/FlightAim). flown = a film flies him
local function steerInput(flown: boolean, dt: number): (number, number)
	if RunService:IsStudio() and (attr("QASteerX") or attr("QASteerY")) then -- tools/tilt_probe.py
		return tonumber(attr("QASteerX")) or 0, tonumber(attr("QASteerY")) or 0
	end
	local ix, iy = 0, 0
	if not modalOn then
		ix, iy = Auto.Stick()
	end
	if Auto.Steer and math.max(math.abs(ix), math.abs(iy)) > 0.3 then
		Auto.Steer = false -- he flies the rest himself
	end
	local k = tonumber(State.Settings.SteerSpeed) or 1
	ix, iy = math.clamp(ix, -1, 1) * k, math.clamp(iy, -1, 1) * (if State.Settings.InvertY == true then -k else k)
	if gliding then -- it takes nothing: there is nothing to fly for
		return ix, iy
	elseif flown or autoActive or Auto.Steer then -- a film, AutoTest, the Auto-Launch pass
		return FlightAim.Fly(aim, 1)
	end
	return FlightAim.Steer(aim, ix, iy, k, State.Settings.AimAssist ~= false, Auto.Much, dt)
end

local function hitCloud(c: any, r: any, now: number)
	cloudHit[c.Id] = true
	local grace = now < gateGraceUntil or introRun and not attr("QAHit") -- QAHit: tools/film_lab.py's hit cases
		or (now - sessionStart < EventsConfig.FirstJoinHazardGraceSeconds and State.Profile.TutorialDone ~= true)
	if grace or not costly(c) then
		local vfx = module("CorridorVFXClient")
		if vfx and type(vfx.ShatterCloud) == "function" then
			vfx.ShatterCloud(c, true)
		end
		return
	end
	State.Signals.CloudHit:Fire(c) -- a tumble, and no way lost (owner, 2026-12-25)
	State.PlaySfx("CloudHit")
	startTumble(now, c) -- Day 21
end

local function checkHits(prev: Vector3, pos: Vector3, r: any, now: number)
	local n = #items
	while hitIdx <= n and items[hitIdx].S < s - HIT_WINDOW do
		hitIdx += 1
	end
	local j = hitIdx
	while j <= n do
		local it = items[j]
		if it.S > s + HIT_WINDOW then
			break
		end
		if not collected[it.Id] and CorridorMath.didCrossSphere(prev, pos, CorridorMath.worldPos(it.S, it.Ox, it.Oy), reachOf(it)) then
			collect(it, r)
		end
		j += 1
	end
	-- 2026-12-22 (owner: "have something like your immune to obstacles"): the wind of fast wings blows the storm clouds in his way
	-- apart before he is there (SpawnPlan.WIND_SPEED; FlightServer goes by the same)
	local wind = r.MaxSpeed >= SpawnPlan.WIND_SPEED
	local reach = if wind then math.max(HIT_WINDOW, WIND_LEAD * r.MaxSpeed) else HIT_WINDOW
	local m = #clouds
	while cloudIdx <= m and clouds[cloudIdx].S < s - HIT_WINDOW do
		cloudIdx += 1
	end
	j = cloudIdx
	while j <= m do
		local c = clouds[j]
		if c.S > s + reach then
			break
		end
		if not wind then
			if not cloudHit[c.Id] and CorridorMath.didCrossSphere(prev, pos, CorridorMath.worldPos(c.S, c.Ox, c.Oy), c.Radius) then
				hitCloud(c, r, now)
			end
		elseif not cloudHit[c.Id] and c.S > s and math.sqrt((c.Ox - ox) ^ 2 + (c.Oy - oy) ^ 2) < c.Radius + WIND_WIDE then
			cloudHit[c.Id] = true
			local vfx = module("CorridorVFXClient")
			if vfx and type(vfx.ShatterCloud) == "function" then
				vfx.ShatterCloud(c, true, r.MaxSpeed)
			end
		end
		j += 1
	end
end

local function enterZone(z: number, r: any, now: number)
	r.ZoneId = z
	local new = z > math.max(bestZoneAtLaunch, tonumber(attr("SeenZone")) or 0) -- the server raises it once it has heard of this gate
	gateGraceUntil = now + GATE_GRACE
	State.Signals.ZoneEntered:Fire(z, z > bestZoneAtLaunch)
	-- Cine/HorizonFilm: a moment of 2.6 seconds the first time in this save; in a section he knows only the gate sounds
	if z >= 2 and Films.Run("HorizonFilm", { Zone = z, First = new, Run = r }) then
		return
	end
	if new and not Films.Now() then -- (the film of the section before may still run: he is that fast)
		slowUntil = now + SLOWMO_SECONDS -- kept with ReducedMotion (GDD 6B: it only drops shake, roll and FOV shifts)
		if z >= 2 then
			-- Day 2 breakthrough micro-celebration (0.4 s): hit-stop, FOV kick and a jolt as the arch shatters
			-- (CorridorVFXClient gate shatter); DynamicHUD shows "NEW SECTION UNLOCKED". CameraController drops the FOV
			-- kick and shake with ReducedMotion.
			local cam = module("CameraController")
			if cam and type(cam.HitStop) == "function" then
				cam.HitStop(0.08)
			end
			State.Signals.FovPunch:Fire(92, 0.4)
			State.Signals.CameraShake:Fire(0.6, 0.3)
		end
	end
end

-- Wing Workshop glide-out (docs/superpowers/specs/2026-12-19-wing-workshop-design.md, board v2-05): the end of the glide
-- or of the run takes the shimmer away (stopTumble lets the held wings go)
local function stopGlide()
	if gliding then
		State.PlaySfx("GlideWind", { Stop = true }) -- the loop fades out
	end
	gliding, glideU = false, 0
	for _, f in glideFx do
		local spot = f.e.Parent
		f.e:Destroy()
		if spot and spot.Name == "GlideSpot" then
			spot:Destroy()
		end
	end
	table.clear(glideFx)
end

-- stamina 0 with a Glide level: the wings lock open flat (WingMotion "lie", held like the tumble's) with a shimmer on
-- every Top-layer segment, inner ones first; stepFlight glides on for GlideSeconds over r.GlideS studs (FlightServer
-- counted them in BaseMaxS) and takes no hits meanwhile
local function startGlide(r: any)
	stopTumble()
	gliding, glideU, glideAt = true, 0, os.clock()
	glideEnd = math.min(s + r.GlideS, capS(r))
	wingsHeld = true
	State.CineWings = "lie"
	-- board v2-05: no sputter, a soft rising chime and a wind hush that lasts the glide (the flight's WindLoop softens
	-- by itself with the speed)
	State.PlaySfx("GlideShimmer", { Volume = 0.25 })
	State.PlaySfx("GlideWind")
	local char = player.Character
	local wing = if char then char:FindFirstChild("ConstellationWings") else nil
	if not (wing and FXKit.T.twinkle) then
		return
	end
	for _, d in wing:GetDescendants() do
		local p = if d:IsA("Motor6D") and (d.Name == "Seg" or d.Name == "Flap") then d.Part1 else nil
		local tip = p and wing:GetAttribute("Skeleton") and p:GetAttribute("Tip")
		if tip then -- a folding pair: along the arm to the tip, on the bones that carry them there
			local WingRig = require(FlightFolder:WaitForChild("WingRig", 10) :: ModuleScript) :: any -- (here: this file has as many locals at its top as Luau allows)
			for i, share in { 0.3, 0.65, 1 } do
				local a = Instance.new("Attachment")
				a.Name = "GlideSpot"
				a.Parent, a.Position = WingRig.Hang(p, tip * p.Size * share)
				table.insert(glideFx, { at = 0.1 * (i - 1), n = -1, e = FXKit.emitter(a, {
					tex = FXKit.T.twinkle, book = "loop", life = NumberRange.new(0.45, 0.7), size = FXKit.seq({ 0, 1.3, 0 }, 0.3),
					alpha = FXKit.fade(0.15, 0.2, 0.6), color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(150, 230, 255)),
					locked = true, speed = NumberRange.new(0, 1.5), spin = NumberRange.new(-90, 90), zoff = 1, name = "GlideShimmer" }) })
			end
		elseif p and (p:GetAttribute("Layer") or "Top") == "Top" then
			table.insert(glideFx, { at = if p:GetAttribute("Seg") == "Outer" then 0.2 else 0, n = -1, e = FXKit.emitter(p, {
				tex = FXKit.T.twinkle, book = "loop", life = NumberRange.new(0.45, 0.7), size = FXKit.seq({ 0, 1.3, 0 }, 0.3),
				alpha = FXKit.fade(0.15, 0.2, 0.6), color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(150, 230, 255)),
				locked = true, speed = NumberRange.new(0, 1.5), spin = NumberRange.new(-90, 90), zoff = 1, name = "GlideShimmer" }) })
		end
	end
end

-- one shimmer pulse a segment every GLIDE_SHIMMER s, the outer segments 0.2 s after the inner ones (root to tip)
local function stepGlideFx(now: number)
	for _, f in glideFx do
		local n = math.floor((now - glideAt - f.at) / GLIDE_SHIMMER)
		if n > f.n then
			f.n = n
			f.e:Emit(FXKit.take(FXKit.Global, math.max(1, math.floor(4 * FXKit.DeviceScale + 0.5))))
		end
	end
end

-- stamina 0 -> the glide-out (with a Glide level) -> endFlight -> startDive (the stall) -> touchdown, which hands the
-- fall to CutsceneClient (Aeolus's gust). This is the one hand-over: the after-fall sequence starts when the glide ends.
local function startDive()
	Films.Stop("Dive") -- the server landed the run under a film
	bindFlightKeys(false)
	stopGlide()
	stopTumble() -- Day 21: the dive camera is the Flight mode's
	setPhase("Diving")
	setAuto("Landing")
	diveStart = os.clock()
	local root = rootPart()
	diveP0 = if root then root.Position else CorridorMath.worldPos(s, ox, oy)
	diveV0 = CorridorMath.DIR * speedNow
	landed = false
	-- board v3-01: out of stamina, the wings sputter and give one weak beat; the storm only comes with the thunder after
	-- the wild pets fly in (WakeReveal)
	State.PlaySfx("StaminaSputter")
	State.PlaySfx("WingFlap", { Volume = 0.3, Pitch = 0.8 })
end

endFlight = function(reason: string)
	local r = State.Run
	if phase ~= "Flying" or not r then
		return
	end
	remotes.FlightEnded:FireServer(r.RunId, s, reason)
	runEndedFired = true
	State.Signals.RunEnded:Fire(s, reason)
	startDive()
end

local function stepFlight(dt: number, now: number)
	local root = rootPart()
	local r = State.Run
	if not root or not r then
		return
	end
	if now < hitStopUntil then
		root.CFrame = startCF
		root.AssemblyLinearVelocity = Vector3.zero
		return
	end
	-- a film flies him at its own speed, on its own clock (slow motion slows him with everything else)
	local pace, filmClock = Films.Flown()
	if r.WarpTo and not pace then -- the warp launch: straight on over the sections he knows (Flight/WarpLaunch)
		local there
		s, there = Auto.Warp.Step(State, r, s, dt)
		ox, oy, vx, vy = ox * math.exp(-3 * dt), oy * math.exp(-3 * dt), 0, 0
		prevPos = CorridorMath.worldPos(s, ox, oy)
		root.CFrame = CFrame.lookAt(prevPos, prevPos + CorridorMath.DIR, CorridorMath.UP) * CFrame.Angles(-PITCH, 0, 0)
		root.AssemblyLinearVelocity, root.AssemblyAngularVelocity = CorridorMath.DIR * r.MaxSpeed, Vector3.zero
		r.S, r.Ox, r.Oy = s, ox, oy
		if there then
			r.WarpTo, flightClock = nil, math.max(flightClock, LAUNCH_BLEND)
			enterZone(ZonesConfig.ZoneAt(s), r, now)
		end
		return
	end
	if not pace then
		Auto.Warp.Guard(State, r, s)
	end
	local scale = if pace then filmClock elseif now < slowUntil then SLOWMO_SCALE else 1
	local sdt = math.min(dt, 0.1) * scale
	flightClock += sdt
	speedNow = pace or r.MaxSpeed * easeOut(flightClock / RAMP_SECONDS)

	-- Day 5 wider window (CorridorMath 200 x 84): sideways steering 1.33x faster (0.45 x speed, 35..110 before), the
	-- climb 1.17x; FlightServer STEER_MAX follows the cap
	local steerX = math.clamp(r.MaxSpeed * 0.6, 46, 146)
	if pace then
		steerX = math.min(steerX, pace * 0.4)
		gateGraceUntil = now + GATE_GRACE -- storm clouds burst harmlessly until he has the stick back for a moment
	end
	aim.S, aim.Ox, aim.Oy, aim.Vx, aim.Vy, aim.Item, aim.Cloud = s, ox, oy, vx, vy, hitIdx, cloudIdx
	aim.Speed, aim.SteerX, aim.SteerY = math.max(1, speedNow), steerX, steerX * 0.7
	local ix, iy = steerInput(pace ~= nil, sdt)
	-- Day 21: the tumble locks the steering and eases the speed to TUMBLE_PACE and back
	local tumbleU = if now < tumbleUntil then (now - tumbleStart) / math.max(0.01, tumbleUntil - tumbleStart) else -1
	local tumbleK = 1
	if tumbleU >= 0 then
		ix, iy = 0, 0
		tumbleK = 1 - (1 - TUMBLE_PACE) * math.sin(math.pi * tumbleU)
	elseif tumbleUntil > 0 then
		stopTumble()
	end
	local fwd = speedNow * tumbleK
	if gliding then -- Wing Workshop glide-out: MaxSpeed easing to GLIDE_END of it over GlideSeconds of flight time
		glideU = math.min(1, glideU + sdt / math.max(0.05, r.GlideSeconds))
		fwd = r.MaxSpeed * (1 - (1 - GLIDE_END) * glideU * glideU * (3 - 2 * glideU))
		speedNow = fwd -- the stall starts from the glide's last speed
	end
	local a = 1 - math.exp(-FlightAim.LAG * sdt)
	vx += (ix * steerX - vx) * a
	vy += (iy * steerX * 0.7 - vy) * a
	ox += vx * sdt
	oy += vy * sdt
	ox, oy, vx, vy = CorridorMath.softClampOffsets(ox, oy, vx, vy, sdt)
	s = math.min(s + fwd * sdt, if gliding then glideEnd else capS(r))
	local pos = CorridorMath.worldPos(s, ox, oy)
	if not gliding then -- the glide-out takes no hits: no pickups, rings or storm clouds
		checkHits(prevPos, pos, r, now)
	end
	prevPos = pos

	r.Stamina -= if r.WarpTo then 0 elseif pace then sdt * pace / math.max(1, r.MaxSpeed) else sdt * tumbleK -- Day 21: a tumble's slow studs cost no more stamina than flown ones (nor do a film's)
	capStamina(r)
	if not lowFired and r.Stamina < LOW_STAMINA * r.StaminaMax then
		lowFired = true
		State.Signals.StaminaLow:Fire()
		State.PlaySfx("StaminaSputter")
	end
	local z = ZonesConfig.ZoneAt(s)
	if z ~= r.ZoneId and not r.WarpTo then
		enterZone(z, r, now)
	end

	-- pose: corridor frame * the springy tilt * forward lean; blend out of the pad pose at launch. The input leads and the
	-- speed follows, so the body leans before it slides
	stepTilt(0.55 * math.clamp(vx / math.max(1, steerX), -1, 1) + 0.45 * ix, 0.55 * math.clamp(vy / math.max(1, steerX * 0.7), -1, 1) + 0.45 * iy, math.min(dt, 0.1), now)
	local cf = CFrame.lookAt(pos, pos + CorridorMath.DIR, CorridorMath.UP)
	if tumbleU >= 0 then
		-- Day 21 tumble: he is thrown about its way; the wings are the wind's for the first 40 %, then two hard downstrokes
		-- (WingMotion "train", as Flap Training) to recover
		local e = tumbleU * tumbleU * (3 - 2 * tumbleU)
		cf *= tumbleWay.Turn(e, tumbleSide)
		poseFall = tumbleWay.Much * math.sin(math.pi * tumbleU)
		if wingsHeld and tumbleU >= 0.4 then
			local flapAt = tumbleStart + (if tumbleU < 0.7 then 0.4 else 0.7) * (tumbleUntil - tumbleStart)
			if State.TrainFlapAt ~= flapAt then
				State.CineWings, State.TrainFlapAt, State.TrainAmp = "train", flapAt, 1.2
			end
		end
	else
		cf *= Films.Moments.Spin(now)
	end
	cf *= tiltCF(PITCH, 1)
	if flightClock < LAUNCH_BLEND then
		cf = startCF:Lerp(cf, easeOut(flightClock / LAUNCH_BLEND))
	end
	root.CFrame = cf
	root.AssemblyLinearVelocity = (CorridorMath.DIR * fwd + CorridorMath.RIGHT * vx + CorridorMath.UP * vy) * scale
	root.AssemblyAngularVelocity = Vector3.zero

	r.S, r.Ox, r.Oy = s, ox, oy
	telemetryAcc += dt
	if telemetryAcc >= TELEMETRY_INTERVAL then
		telemetryAcc = 0
		remotes.UpdateFlightTelemetry:FireServer(r.RunId, s, r.Stamina)
	end
	-- Day 21: capStamina makes these one moment: the stamina is 0 when s reaches the cap. Wing Workshop: with a Glide
	-- level the run glides on from there, and the stall (endFlight) comes when the glide ends
	if gliding then
		stepGlideFx(now)
		if glideU >= 1 or s >= glideEnd - 0.01 then
			endFlight("Landed")
		end
	elseif r.Stamina <= 0 or s >= capS(r) - 0.01 then
		if r.GlideS > 0 and s < capS(r) - 0.01 then
			startGlide(r)
		else
			endFlight("Landed")
		end
	end
end

-- landing / hand-off --------------------------------------------------------------------------------------------------

local function finishToHub()
	local token = runToken
	task.spawn(function()
		local t0 = os.clock()
		while attr("ActiveState") ~= "Hub" and os.clock() - t0 < 4 do
			task.wait(0.1)
		end
		if runToken ~= token then
			return
		end
		local cam = module("CameraController")
		if cam then
			cam.SetMode("Default")
		end
		local h = humanoid()
		if h and h.Health > 0 and h.PlatformStand then
			h.PlatformStand = false -- Day 3: the rescue ends in mid-air, so nothing stood the character up before
			h:ChangeState(Enum.HumanoidStateType.GettingUp)
		end
		State.Run = nil
		landed = false
		setPhase("Hub")
		setAuto("Done")
	end)
end

local function tryHandOff()
	if not landed or handedOff or not revealPayload then
		return
	end
	handedOff = true
	local cs = module("CutsceneClient")
	if cs and type(cs.PlayReveal) == "function" then
		cs.PlayReveal(revealPayload, landingCF)
		return
	end
	-- no CutsceneClient: short pause on the landing, then home
	local token = runToken
	task.delay(2, function()
		if runToken == token then
			remotes.HubAction:FireServer("ReturnToHub", nil)
			finishToHub()
		end
	end)
end

-- The stall is over: hold the flyer in open sky at the stall point and hand off to CutsceneClient, which plays the
-- Icarus freefall and the pet rescue from landingCF (position = stall point, LookVector = -Z flight direction).
local function touchdown(at: Vector3)
	landed = true
	setPhase("Landed")
	State.PlaySfx("WindLoop", { Stop = true })
	local root = rootPart()
	if root then
		stallCF = root.CFrame
		root.AssemblyLinearVelocity = Vector3.zero
		root.AssemblyAngularVelocity = Vector3.zero
	end
	landingCF = CFrame.lookAt(at, at - Vector3.zAxis)
	local cam = module("CameraController")
	if cam then
		cam.SetMode("Cutscene")
		cam.SetCutsceneShot({ Focus = at, Yaw = 0, Distance = 18, Height = 4, LookHeight = 0, Fov = 70, Rate = 3 })
	end
	local cs = module("CutsceneClient")
	if cs and type(cs.BeginFall) == "function" then
		cs.BeginFall(landingCF) -- Day 10: the fall starts at once, whether the pets' data is here or not
	end
	tryHandOff()
	local token = runToken
	task.delay(REVEAL_WAIT, function()
		if runToken == token and (phase == "Landed" or phase == "Revealing") and not handedOff then
			if phase == "Revealing" and cs then
				cs.Abort()
			end
			setAuto("Failed:NoReveal")
			remotes.HubAction:FireServer("ReturnToHub", nil)
			finishToHub()
		end
	end)
end

-- Beat 0 of the Icarus fall: forward speed decays, a small weightless rise, the body pitches from the flight lean
-- (forward) to 35 degrees back. No ground anywhere: everything happens at the stall point in the corridor.
local function stepDive(now: number)
	local root = rootPart()
	if not root then
		return
	end
	local t = now - diveStart
	local u = math.clamp(t / STALL_SECONDS, 0, 1)
	local e = u * u * (3 - 2 * u)
	local pos = diveP0 + diveV0 * ((1 - math.exp(-STALL_DRAG * t)) / STALL_DRAG) + Vector3.yAxis * (STALL_LIFT * math.sin(math.pi * 0.5 * u))
	local pitch = PITCH + (-STALL_BACK - PITCH) * e
	root.CFrame = CFrame.lookAt(pos, pos + CorridorMath.DIR, CorridorMath.UP) * tiltCF(pitch, 1 - e)
	poseFall = e
	root.AssemblyLinearVelocity = diveV0 * math.exp(-STALL_DRAG * t)
	root.AssemblyAngularVelocity = Vector3.zero
	if u >= 1 then
		touchdown(pos)
	end
end

-- After the stall and through the reveal: keep the character floating in open sky (PlatformStand stays on, so
-- gravity must be overwritten every frame, or it falls out of the world). CutsceneClient moves it with M.SetHold.
local function holdLanded()
	local root = rootPart()
	if root and attr("ActiveState") ~= "Hub" then -- the server's ReturnToHub pivot must win once it has run
		root.CFrame = stallCF
		root.AssemblyLinearVelocity = Vector3.zero
		root.AssemblyAngularVelocity = Vector3.zero
	end
end

-- run start / abort --------------------------------------------------------------------------------------------------

local function abortRun(why: string)
	Films.Stop("Abort")
	runToken += 1
	local wasRun = phase == "Flying" or phase == "Diving" or phase == "Landed" or phase == "Revealing"
	if phase == "Revealing" then
		local cs = module("CutsceneClient")
		if cs and type(cs.Abort) == "function" then
			cs.Abort()
		end
	end
	bindFlightKeys(false)
	bindLaunchKeys(false)
	stopGlide()
	stopTumble() -- Day 21 (before the camera goes Default below)
	poseStop()
	glideFrom, glideTo = nil, nil
	lockMove(false)
	setHubHud(true)
	local h = humanoid()
	if h and h.Health > 0 then
		h.PlatformStand = false
	end
	local cam = module("CameraController")
	if cam then
		cam.SetMode("Default")
	end
	if wasRun and not runEndedFired then
		State.Signals.RunEnded:Fire(s, "Aborted")
	end
	if wasRun then
		State.PlaySfx("WindLoop", { Stop = true })
	end
	runEndedFired = false
	State.Run = nil
	revealPayload = nil
	handedOff = false
	landed = false
	uiCall("SetPhase", "Hidden")
	setPhase("Hub")
	setAuto("Failed:" .. why)
end

local function beginRun(runId: any, seed: any, maxSpeed: any, baseMaxS: any, hardMaxS: any, staminaSeconds: any, intro: any, glideSeconds: any)
	if type(runId) ~= "string" or type(seed) ~= "number" or type(maxSpeed) ~= "number" or type(hardMaxS) ~= "number"
		or type(staminaSeconds) ~= "number" then
		return
	end
	local root = rootPart()
	local h = humanoid()
	if not root or not h or h.Health <= 0 then
		return
	end
	runToken += 1
	local now = os.clock()
	local padX = root.Position.X
	-- Day 17: the intro flight starts at StartS in the middle of the window, already at full speed and past the blend
	introRun = type(intro) == "table" and intro.Intro == true
	local warpTo = if type(intro) == "table" and intro.Warp then tonumber(intro.StartS) else nil -- LuckMath.WarpStart
	Auto.Steer = State.AutoFly == true and not introRun
	local tier = tonumber(attr("EquippedWingTier")) or 1
	Auto.Much = if introRun then 0 else FlightAim.Auto(tier, WorkshopConfig.Total(WorkshopConfig.Levels(attr("Workshop")), tier))
	aim.Free = 2 -- no hand yet: they have him from the first moment
	local startS = if introRun then math.max(0, tonumber(intro.StartS) or 0) else 0
	s, ox, oy, vx, vy = startS, if introRun then 0 else math.clamp(padX, -CorridorMath.HALF_WIDTH, CorridorMath.HALF_WIDTH), 0, 0, 0
	speedNow, flightClock, telemetryAcc = if introRun then maxSpeed else 0, if introRun then LAUNCH_BLEND else 0, 0
	for k in TILT do
		tilt[k], tiltV[k] = 0, 0
	end
	State.Tilt = nil
	slowUntil, gateGraceUntil = 0, 0
	stopGlide()
	stopTumble() -- Day 21
	lowFired = false
	runEndedFired = false
	landed = false
	handedOff = false
	revealPayload = nil
	startCF = root.CFrame
	prevPos = CorridorMath.worldPos(s, ox, oy)
	bestZoneAtLaunch = tonumber(attr("BestZone")) or 0

	table.clear(items)
	for _, it in SpawnPlan.Build(seed) do
		if it.S >= (warpTo or 0) then
			table.insert(items, it)
		end
	end
	table.sort(items, byS)
	table.clear(collected)
	table.clear(cloudHit)
	hitIdx, cloudIdx = 1, 1

	-- Day 21: never more stamina than the run can fly (a budget past the corridor end filled a bar that never emptied).
	-- Wing Workshop: FlightServer's 8th argument, the glide-out's seconds; its studs come after the stamina's
	local glide = math.max(0, tonumber(glideSeconds) or 0)
	local glideS = glide * maxSpeed * LuckMath.GLIDE_PACE
	local stamina0 = math.min(staminaSeconds, math.max(0, (math.min(hardMaxS, CorridorMath.LENGTH) - glideS - (warpTo or s)) / math.max(1, maxSpeed)))
	State.Run = {
		RunId = runId,
		PickupSeed = seed,
		MaxSpeed = maxSpeed,
		BaseMaxS = tonumber(baseMaxS) or 0,
		HardMaxS = hardMaxS,
		StaminaSeconds = staminaSeconds,
		StartClock = now,
		StartS = warpTo,
		WarpTo = warpTo, -- until he is there
		S = s,
		Ox = ox,
		Oy = 0,
		Stamina = stamina0,
		StaminaMax = stamina0,
		ZoneId = 1,
		Timing = pendingTiming,
		Intro = introRun, -- Day 17: TutorialClient shows the steering hint on this run
		GlideSeconds = glide, -- Wing Workshop glide-out after stamina 0
		GlideS = glideS,
	}
	glideFrom, glideTo = nil, nil
	lockMove(false)
	local film = Films.Now() -- it holds the camera and the HUD, plays the launch itself and gives everything back at its end
	if not film then
		setHubHud(true)
	end
	h.PlatformStand = true
	local char = player.Character
	if char then
		poseMode = "flight"
		poseBegin(char, if introRun or film then now else now + HIT_STOP)
	end
	uiCall("SetPhase", "Hidden")
	bindLaunchKeys(false)
	bindFlightKeys(true)
	setPhase("Flying")
	State.Signals.RunStarted:Fire(State.Run)

	-- launch juice: 60 ms hit-stop, FOV squash 70 -> 66 then out to 80..92 by speed (CameraController), pad flash.
	-- The intro flight is already under way: no hit-stop, squash, pad flash or thump
	hitStopUntil = if introRun or film then 0 else now + HIT_STOP
	local cam = module("CameraController")
	if cam and not film then
		cam.SetMode("Flight")
		if not introRun then
			cam.HitStop(HIT_STOP)
		end
	end
	if not introRun and not film then
		State.Signals.FovPunch:Fire(58, FOV_PUNCH) -- the scene's 64 -> 58 squash, then CameraController opens out to 80+
		local vfx = module("CorridorVFXClient")
		if vfx and type(vfx.LaunchFlash) == "function" then
			vfx.LaunchFlash(HIT_STOP, pendingTiming)
		end
		if pendingTiming ~= "Perfect" then -- TimingPerfect has its own zoom and flute
			State.PlaySfx("LaunchThump")
			State.PlaySfx("LaunchWhoosh")
		end
	end
	State.PlaySfx("WindLoop") -- looped; AudioController follows the flight speed, stopped on touchdown / abort
	State.Signals.ZoneEntered:Fire(1, bestZoneAtLaunch < 1)
	setAuto("Flying")
end

local function onLaunchConfirmed(...: any)
	if not Films.HoldRun(beginRun, ...) then
		beginRun(...)
	end
end

local function onLaunchRejected(reason: any)
	if phase ~= "Launching" then
		return
	end
	local why = tostring(reason)
	State.Toast(if why == "Cooldown" then "Info" else "Error", { Text = REJECT_TEXT[why] or "Can't launch right now", Reason = why })
	State.PlaySfx("UIError")
	setAuto("Failed:Rejected:" .. why)
	backToPad()
end

local function onPickupResult(runId: any, pickupId: any, ok: any, effect: any)
	local r = State.Run
	if ok == true and r and r.RunId == runId then
		autoPickups += 1
		if autoActive then
			player:SetAttribute("AutoTestPickups", autoPickups)
		end
		-- Day 21: the Money FlightServer paid for a golden ring floats up by the stamina bar
		local got = if type(effect) == "table" then effect else {}
		local money = if got.Kind == "Ring" then tonumber(got.Money) or 0 else 0
		local gain = if got.Kind == "Stardust" then tonumber(got.Amount) or 0 else money
		local luck = if got.Kind == "RunLuck" then tonumber(got.Amount) else nil
		local hud = if gain > 0 or luck then module("DynamicHUDController") else nil
		if luck and State.Run then
			State.Run.LuckPicks = (State.Run.LuckPicks or 0) + 1 -- HUDController: each is +1x on the luck he sees
		end
		if hud and type(hud.RingPay) == "function" then
			hud.RingPay(gain, got.Streak, luck)
		end
		if money > 0 then
			Films.Moments.Gold()
		end
	end
end

local function onReveal(finalS: any, zoneId: any, rolled: any, newIds: any, breakthrough: any, rewards: any, offer: any)
	if type(finalS) == "table" then -- Day 20 (Fly & Save Pets): a rescue offer's result (CONTRACTS 13), whatever the phase
		local cs = module("CutsceneClient")
		if cs and type(cs.RescueResult) == "function" then
			cs.RescueResult(finalS)
		end
		return
	end
	-- the fall has set "Revealing" already when the pets come late (a slow connection): they still count
	if phase ~= "Flying" and phase ~= "Diving" and not (landed and not handedOff) then
		return
	end
	revealPayload = {
		-- the masked rescue offer (sizes and teasers only) and when it came: its Expires counts from then
		Offer = if type(offer) == "table" and offer.Phase == "Offer" then offer else nil,
		OfferAt = os.clock(),
		FinalS = tonumber(finalS) or 0,
		ZoneId = tonumber(zoneId) or 1,
		RolledPets = if type(rolled) == "table" then rolled else {},
		NewIndexIds = if type(newIds) == "table" then newIds else {},
		Breakthrough = if type(breakthrough) == "table" then breakthrough else nil,
		Rewards = if type(rewards) == "table" then rewards else {},
	}
	if autoActive then
		player:SetAttribute("AutoTestFinalS", revealPayload.FinalS)
	end
	if phase == "Flying" then
		-- the server landed this run (watchdog): dive from here
		runEndedFired = true
		State.Signals.RunEnded:Fire(s, "Landed")
		startDive()
	elseif landed then
		tryHandOff()
	end
end

local function onActiveState()
	local st = attr("ActiveState")
	if st ~= "Hub" then
		return
	end
	if phase == "Flying" or phase == "Diving" or ((phase == "Landed" or phase == "Revealing") and not handedOff) then
		abortRun("ServerReturn")
	end
end

local function onAutoTestAttr()
	local v = attr("AutoTest")
	if type(v) ~= "string" or v == "" then
		autoSpec = nil
		autoConsumed = false
		return
	end
	local p, t = string.match(v, "^([%d%.]+):(%a+)$")
	local pw = tonumber(p)
	if not pw or not t or AUTO_OFFSET[t] == nil then
		player:SetAttribute("AutoTestState", "Failed:BadSpec")
		return
	end
	autoSpec = { Power = math.clamp(pw, 0.1, 1), Timing = t }
	autoConsumed = false
	Auto.PadFailed = false
	autoSince = os.clock()
	player:SetAttribute("AutoTestState", "Idle")
end

local function hookCharacter(char: Model)
	for _, c in charConns do
		c:Disconnect()
	end
	table.clear(charConns)
	if phase ~= "Hub" then
		abortRun("Respawned")
	end
	local h = char:WaitForChild("Humanoid", 10)
	if h and h:IsA("Humanoid") and player.Character == char then
		table.insert(charConns, h.Died:Connect(function()
			if phase ~= "Hub" then
				abortRun("Died")
			end
		end))
	end
end

-- per frame (RenderPriority.Camera - 1: the character moves before the camera follows) ----------------------------

local function step(dt: number)
	local now = os.clock()
	if phase == "Flying" then
		stepFlight(dt, now)
	elseif phase == "Diving" then
		stepDive(now)
	elseif phase == "Landed" or phase == "Revealing" then
		holdLanded()
	elseif phase == "Aiming" or phase == "Timing" then
		stepScene(dt, now)
		stepTiming(now)
		stepPad(now)
	elseif phase == "Hub" then
		stepPad(now)
	end
end

-- module -------------------------------------------------------------------------------------------------------------

-- CutsceneClient (Day 3 Icarus freefall + rescue): where the held character floats this frame. Only while the flight
-- is in its stall / reveal phases; ignored in the hub.
function M.SetHold(cf: CFrame)
	if phase == "Landed" or phase == "Revealing" then
		stallCF = cf
	end
end

-- CutsceneClient, behind the closed clouds after the reveal: the flight home. p = the run's payload, due = os.clock() when he has the stick
function M.FlyHome(p: any, pets: { any }, due: number)
	local far, best = math.floor(tonumber(p.FinalS) or 0), tonumber(p.Rewards.PrevBest)
	Films.Run("HomecomingFilm", { Pets = pets, Cash = p.Rewards.Stardust, Snow = p.Rewards.Snowflakes, Tour = introRun, Due = due,
		Far = far, Best = best ~= nil and far > 0 and p.FinalS > best })
end

function M.GetHold(): CFrame
	return stallCF
end

function M.Init(c: any)
	ctx = c
	State = c.State
	sessionStart = os.clock()
	player:GetAttributeChangedSignal("LoadingReady"):Once(function() -- what the loading screen or Roblox's ad hides is no part of his first seconds
		sessionStart = os.clock()
	end)
	Films.Init(c)
	Films.Moments = require(script.Parent:WaitForChild("Cine"):WaitForChild("MomentsFilm")) :: any -- the flight's own moments: rings, storm, low stamina
	Films.Moments.Init(c)
	Auto.Warp = require(script.Parent:WaitForChild("Flight"):WaitForChild("WarpLaunch")) :: any
	for _, name in { "LaunchRequest", "UpdateFlightTelemetry", "PickupClaim", "FlightEnded", "HubAction" } do
		remotes[name] = c.Remotes.Get(name)
	end
	c.Remotes.Get("LaunchConfirmed").OnClientEvent:Connect(onLaunchConfirmed)
	c.Remotes.Get("LaunchRejected").OnClientEvent:Connect(onLaunchRejected)
	c.Remotes.Get("PickupResult").OnClientEvent:Connect(onPickupResult)
	c.Remotes.Get("PetDropReveal").OnClientEvent:Connect(onReveal)

	for _, cl in SpawnPlan.StormClouds() do
		table.insert(clouds, cl)
	end
	table.sort(clouds, byS)

	State.Signals.FlightStateChanged:Connect(function(new: string, _old: string)
		if new == "Revealing" then
			phase = "Revealing"
		elseif new == "Hub" and phase ~= "Hub" then
			-- the reveal finished (CutsceneClient) or another system reset the flight
			bindFlightKeys(false)
			bindLaunchKeys(false)
			stopGlide() -- Wing Workshop: a glide cut short (its held wings go with the tumble's below)
			if tumbleUntil > 0 or wingsHeld then -- Day 21: a tumble cut short lets go of the wings
				stopTumble()
			end
			poseStop()
			local h = humanoid()
			if h and h.Health > 0 and h.PlatformStand then
				h.PlatformStand = false -- the mid-air rescue leaves it on (Day 3)
			end
			State.Run = nil
			landed = false
			handedOff = false
			local row = if revealPayload then tonumber(revealPayload.Rewards.Streak) or 0 else 0
			if row >= 3 and not Auto.Told then -- once a visit: what the row was good for
				Auto.Told = true
				State.Toast("Info", { Text = string.format("%d rings in a row! x%g money and luck", row, 1 + SpawnPlan.StreakBonus(row)) })
			end
			Auto.Home = State.AutoFly == true
			revealPayload = nil
			runEndedFired = false
			phase = "Hub"
		end
	end)
	State.Signals.RevealFinished:Connect(function()
		setAuto("Done")
	end)
	modalOn = attr("UIModalOpen") == true
	player:GetAttributeChangedSignal("UIModalOpen"):Connect(function()
		modalOn = attr("UIModalOpen") == true
	end)
	player:GetAttributeChangedSignal("ActiveState"):Connect(onActiveState)
	player:GetAttributeChangedSignal("AutoTest"):Connect(onAutoTestAttr)
	RunService:BindToRenderStep("ConstellationFlight", Enum.RenderPriority.Camera.Value - 1, c.PerfStats.Wrap("FlightClient", step))
	RunService.PreSimulation:Connect(c.PerfStats.Wrap("FlightClient", stepPose))
end

function M.Start(_c: any)
	-- launch UI: S5's LaunchUI, else the built-in fallback
	local pg = player:WaitForChild("PlayerGui", 10)
	local folder = (script.Parent :: Instance):FindFirstChild("UI")
	local ms = folder and folder:FindFirstChild("LaunchUI")
	if ms and ms:IsA("ModuleScript") then
		local ok, mod = pcall(require, ms)
		if ok and type(mod) == "table" and pg then
			local okMount, err = pcall(mod.Mount, pg)
			if okMount then
				ui = mod
			else
				warn("[FlightClient] LaunchUI.Mount failed, using the fallback: " .. tostring(err))
			end
		else
			warn("[FlightClient] LaunchUI failed to load, using the fallback: " .. tostring(mod))
		end
	end
	if not ui and pg then
		FallbackLaunchUI.Mount(pg)
		ui = FallbackLaunchUI
	end
	local viewCam = workspace.CurrentCamera
	if viewCam then -- a rotated or resized screen moves the touch framing of the Launchpad scene
		viewCam:GetPropertyChangedSignal("ViewportSize"):Connect(function()
			if phase == "Aiming" or phase == "Timing" then
				sceneShot()
			end
		end)
	end
	if ui then
		local function connect(sigName: string, fn: (...any) -> ())
			local sig = ui[sigName]
			if (type(sig) == "table" and type(sig.Connect) == "function") or typeof(sig) == "RBXScriptSignal" then
				sig:Connect(fn)
			else
				warn("[FlightClient] LaunchUI has no signal " .. sigName)
			end
		end
		connect("PowerChanged", function(pct: any)
			if type(pct) == "number" and pct == pct then
				power = math.clamp(pct, 0.1, 1)
				updateDestination()
				if phase == "Aiming" or phase == "Timing" then
					padGlow(power)
					sceneShot()
				end
			end
		end)
		connect("LaunchPressed", function()
			onLaunchPressed()
		end)
		connect("Cancelled", function()
			onCancel()
		end)
		connect("AutoPressed", function()
			Auto.Set(State.AutoFly ~= true)
		end)
		player:GetAttributeChangedSignal("PassesOwned"):Connect(Auto.Show)
		uiCall("SetPhase", "Hidden")
		uiCall("SetPower", power)
	end

	-- raw move vector (not camera-relative) from the default PlayerModule
	local ps = player:WaitForChild("PlayerScripts", 10)
	local pm = ps and ps:WaitForChild("PlayerModule", 10)
	if pm and pm:IsA("ModuleScript") then
		local ok, playerModule = pcall(require, pm)
		if ok and type(playerModule) == "table" and type(playerModule.GetControls) == "function" then
			local okC, c = pcall(playerModule.GetControls, playerModule)
			if okC then
				controls = c
			end
		end
	end

	player.CharacterAdded:Connect(hookCharacter)
	if player.Character then
		task.spawn(hookCharacter, player.Character)
	end
	onAutoTestAttr()

	-- wing flaps for every nearby player (started here: the client bootstrap order is frozen)
	local wm = FlightFolder:FindFirstChild("WingMotion")
	if wm and wm:IsA("ModuleScript") then
		local ok, mod = pcall(require, wm)
		if ok and type(mod) == "table" and type(mod.Start) == "function" then
			local okS, err = pcall(mod.Start, State, if _c and _c.PerfStats then _c.PerfStats.Wrap else nil)
			if not okS then
				warn("[FlightClient] WingMotion.Start failed: " .. tostring(err))
			end
		else
			warn("[FlightClient] WingMotion failed to load: " .. tostring(mod))
		end
	end
	-- Day 10: other players' bodies in the air (their flight pose does not replicate)
	local okB, bm = pcall(require, FlightFolder:WaitForChild("BodyMotion", 10))
	if okB and type(bm) == "table" then
		bm.Start(State, if _c and _c.PerfStats then _c.PerfStats.Wrap else nil)
	else
		warn("[FlightClient] BodyMotion failed to load: " .. tostring(bm))
	end
	-- Day 4: client-local hub effects (motes, station sparkles, the pad's ring of light)
	local ha = FlightFolder:FindFirstChild("HubAmbience")
	if ha and ha:IsA("ModuleScript") then
		local ok, mod = pcall(require, ha)
		if ok and type(mod) == "table" and type(mod.Start) == "function" then
			local okS, err = pcall(mod.Start, State)
			if not okS then
				warn("[FlightClient] HubAmbience.Start failed: " .. tostring(err))
			end
		else
			warn("[FlightClient] HubAmbience failed to load: " .. tostring(mod))
		end
	end
end

return M
