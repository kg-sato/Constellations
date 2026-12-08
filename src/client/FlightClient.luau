--!strict
-- FlightClient (S2, Wave 1): launch pad -> aim -> timing -> launch -> flight -> dive -> landing hand-off.
-- The client flies its own character (no server physics): Humanoid.PlatformStand = true and, every frame, the
-- HumanoidRootPart gets CFrame = corridor pose * bank * forward lean and AssemblyLinearVelocity = flight velocity so it
-- replicates smoothly. Never anchored; restored on landing, return and death (runToken guards every async callback).
-- Flight math: s advances at MaxSpeed (0.4 s ramp), steering (ox, oy) with smoothing + CorridorMath.softClampOffsets,
-- swept-sphere hits (+-60 studs index window, no per-frame tables) on the SpawnPlan rings/pickups and static clouds,
-- stamina drains 1/s; at 0, past HardMaxS or at the corridor end -> FlightEnded + 1.5 s ease-in dive onto the surface
-- a downward raycast finds under CorridorMath.landingPoint, shockwave, then CutsceneClient.PlayReveal with the
-- PetDropReveal payload. Flight pose: Motor6D.Transform in PreSimulation (arms back, legs trailing, bank roll).
-- Timing (CONTRACTS 8): marker t ping-pongs 0 -> 1 in 0.5 s and back; signed offset = cycle time - 0.5 s (< 0 early,
-- > 0 late); the result is the band under the marker (LaunchUI.BandAt) and the band NAME is sent to the server, so
-- what the player sees is what the server multiplies. Fallback bands: Perfect within 0.06 s, Good within 0.16 s.
-- Input: WASD / arrows / thumbstick / left stick steer (W = climb); Space or ButtonA = LAUNCH / TAP; ButtonB = cancel
-- (aim) or dive (flight); Shift = dive now. All input is ignored (keys passed on) while UIModalOpen is true.
-- AutoTest hook per CONTRACTS 11b.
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
local FlightFolder = (script.Parent :: Instance):WaitForChild("Flight", 10) :: Instance
local FallbackLaunchUI = require(FlightFolder:WaitForChild("FallbackLaunchUI", 10) :: ModuleScript) :: any

local M = {}

local PAD_ENTER = 18
local PAD_EXIT = 20 -- hysteresis so the card does not flicker on the pad edge
local PAD_CHECK_INTERVAL = 0.1
local PRESS_DEBOUNCE = 0.12 -- LaunchUI and the CAS key may both report one Space press
local HALF_CYCLE = 0.5
local RAMP_SECONDS = 0.4
local LAUNCH_BLEND = 0.5 -- pad pose -> corridor pose
local HIT_STOP = 0.06
local FOV_PUNCH = 0.04 -- GDD 6B: 70 -> 66 in 40 ms during the hit-stop, then CameraController eases out to 80+
local PITCH = math.rad(55) -- forward lean in flight
local DIVE_PITCH = math.rad(90) -- head first at touchdown (REF-153)
local MAX_BANK = math.rad(18)
local HIT_WINDOW = 60
local TELEMETRY_INTERVAL = 0.1 -- 10 Hz
local LOW_STAMINA = 0.2
local GATE_GRACE = 1.5 -- seconds of cloud immunity after each section gate
local SLOWMO_SCALE = 0.35
local SLOWMO_SECONDS = 0.7 -- first-time section arrival
local DIVE_SECONDS = 1.5
local GROUND_WAIT = 2 -- extra seconds the dive may hold for the landing area to stream in
local GROUND_RAY_TOP = 80 -- the landing ray starts this far above the slab line (hub floor near s = 0, slab tops)
local GROUND_RAY_LEN = 160
local GROUND_RETRY = 0.1 -- seconds between landing rays while the ground streams in
local POSE_BLEND = 0.3 -- seconds to blend the flight pose in after the hit-stop
local REVEAL_WAIT = 8
local CONFIRM_TIMEOUT = 4 -- "Waiting for the server..." after this many seconds
local CONFIRM_GIVEUP = 12 -- back to the pad with "Launch failed" after this many
local AUTO_NOT_ON_PAD = 10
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
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude
rayParams.RespectCanCollide = true -- land on slabs and floors, not on non-colliding decor, clouds or VFX

-- phase: "Hub" | "Aiming" | "Timing" | "Launching" | "Flying" | "Diving" | "Landed" | "Revealing"
-- (FlightState mirrors it, except "Landed" which stays FlightState "Diving" until the reveal starts)
local phase = "Hub"
local power = 1
local dismissed = false
local lastPress = 0
local nextPadCheck = 0
local timingStart = 0
local lastHalf = 0
local streak = 0
local pendingTiming = "Good"
local modalOn = false -- LocalPlayer UIModalOpen (ScreenManager): player input is ignored while a modal is open
local runToken = 0
local sessionStart = 0

-- run
local items: { any } = {}
local collected: { [string]: boolean } = {}
local hitIdx = 1
local clouds: { any } = {}
local cloudIdx = 1
local cloudHit: { [string]: boolean } = {}
local s, ox, oy, vx, vy = 0, 0, 0, 0, 0
local speedNow = 0
local bank = 0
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

-- dive / landing
local diveStart = 0
local diveP0, diveP1, diveP2 = Vector3.zero, Vector3.zero, Vector3.zero
local diveGround = Vector3.zero -- touchdown point: the landing ray hit, else CorridorMath.landingPoint
local groundFound = false
local nextGroundTry = 0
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
local autoPadFailed = false

local charConns: { RBXScriptConnection } = {}

-- flight pose: Motor6D name (R15 and R6) -> limb; Transform = C0rot^-1 * R * C0rot so R is in the parent part's
-- space (X right, Y up, Z back) on both rigs
local POSE_KIND: { [string]: string } = {
	LeftShoulder = "LArm", ["Left Shoulder"] = "LArm", RightShoulder = "RArm", ["Right Shoulder"] = "RArm",
	LeftElbow = "Elbow", RightElbow = "Elbow", LeftHip = "LLeg", ["Left Hip"] = "LLeg", RightHip = "RLeg",
	["Right Hip"] = "RLeg", LeftKnee = "Knee", RightKnee = "Knee", Neck = "Neck", Waist = "Waist",
}
local poseMotors: { Motor6D } = {}
local poseQ: { CFrame } = {}
local poseQi: { CFrame } = {}
local poseKinds: { string } = {}
local poseOn = false
local poseStart = 0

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

-- Day 2 P5 hero pad (Hub.luau): its PadGlow neon follows the power slider (cyan -> gold -> magenta) and its
-- PadSparks run while the player aims or times; nil = idle cyan, sparks off.
local PAD_CYAN, PAD_GOLD, PAD_MAG = Color3.fromRGB(80, 235, 255), Color3.fromRGB(255, 205, 70), Color3.fromRGB(255, 70, 220)
local padParts: { Instance }? = nil
local function padGlow(frac: number?)
	if not padParts then
		local hub = workspace:FindFirstChild("HubIsland")
		local pad = hub and hub:FindFirstChild("LaunchPad")
		if not pad then
			return
		end
		padParts = {}
		for _, d in pad:GetDescendants() do
			if (d:IsA("BasePart") and d:GetAttribute("PadGlow")) or d:IsA("ParticleEmitter") then
				table.insert(padParts :: { Instance }, d)
			end
		end
	end
	local col = PAD_CYAN
	if frac then
		local u = math.clamp((frac - 0.1) / 0.9, 0, 1)
		col = if u < 0.5 then PAD_CYAN:Lerp(PAD_GOLD, u * 2) else PAD_GOLD:Lerp(PAD_MAG, u * 2 - 1)
	end
	for _, d in padParts :: { Instance } do
		if d:IsA("ParticleEmitter") then
			d.Enabled = frac ~= nil
			d.Color = ColorSequence.new(col)
		elseif d.Parent then
			(d :: BasePart).Color = col
		end
	end
end

local function setPhase(p: string)
	phase = p
	State.SetFlightState(if p == "Landed" then "Diving" else p)
	padGlow(if p == "Aiming" or p == "Timing" then power else nil)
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

-- flight pose (client-local, procedural): arms swept back, legs trailing, torso rolls a little with the bank ----------

local function poseStop()
	poseOn = false
	for _, m in poseMotors do
		m.Transform = CFrame.identity -- the Animator takes the joints back next frame
	end
	table.clear(poseMotors)
	table.clear(poseQ)
	table.clear(poseQi)
	table.clear(poseKinds)
end

local function poseBegin(char: Model, at: number)
	poseStop()
	for _, d in char:GetDescendants() do
		local kind = if d:IsA("Motor6D") then POSE_KIND[d.Name] else nil
		if kind then
			local m = d :: Motor6D
			local q = m.C0.Rotation
			table.insert(poseMotors, m)
			table.insert(poseQ, q)
			table.insert(poseQi, q:Inverse())
			table.insert(poseKinds, kind)
		end
	end
	poseStart = at
	poseOn = #poseMotors > 0
end

-- RunService.PreSimulation: runs after the Animator wrote this frame's Transforms, so the pose wins.
local function stepPose(_dt: number)
	if not poseOn then
		return
	end
	local now = os.clock()
	if now < poseStart then
		return -- hit-stop: keep the frozen pad pose
	end
	local w = easeOut((now - poseStart) / POSE_BLEND)
	local b = bank / MAX_BANK -- -1..1, already 0 with ReducedMotion
	local fl = if reduced() then 0 else math.sin(now * 9) * 0.06 -- leg flutter in the wind
	local fa = if reduced() then 0 else math.sin(now * 7 + 1) * 0.03
	for i, m in poseMotors do
		local kind = poseKinds[i]
		local r: CFrame
		if kind == "LArm" then
			r = CFrame.Angles((-0.45 + fa) * w, 0, -0.3 * w)
		elseif kind == "RArm" then
			r = CFrame.Angles((-0.45 - fa) * w, 0, 0.3 * w)
		elseif kind == "Elbow" then
			r = CFrame.Angles(0.25 * w, 0, 0)
		elseif kind == "LLeg" then
			r = CFrame.Angles((-0.15 + fl) * w, 0, (-0.08 - b * 0.15) * w)
		elseif kind == "RLeg" then
			r = CFrame.Angles((-0.15 - fl) * w, 0, (0.08 - b * 0.15) * w)
		elseif kind == "Knee" then
			r = CFrame.Angles(-0.3 * w, 0, 0)
		elseif kind == "Neck" then
			r = CFrame.Angles(0.55 * w, 0, 0) -- look up along the flight path
		else
			r = CFrame.Angles(0.1 * w, 0, b * 0.12 * w) -- Waist: chest up, extra roll into the turn
		end
		m.Transform = poseQi[i] * r * poseQ[i]
	end
end

-- launch UI / pad ----------------------------------------------------------------------------------------------------

local function updateDestination()
	local tier = tonumber(attr("EquippedWingTier")) or 1
	local wp = tonumber(attr("WingPower")) or 0
	local pct = 0
	local species = attr("EquippedPetSpecies")
	if type(species) == "string" and species ~= "" then
		local ok, st = pcall(PetsConfig.EquipStatsFor, species)
		if ok and type(st) == "table" then
			pct += tonumber(st.SpeedPct) or 0
		end
	end
	if (tonumber(attr("SaluteBuffEndsUnix")) or 0) > os.time() then
		pct += EventsConfig.Salute.SpeedPct
	end
	local _, baseMaxS = LuckMath.FlightBudget(tier, power, "Good", wp, pct)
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

local function diveAction(_name: string, inputState: Enum.UserInputState, _input: InputObject): Enum.ContextActionResult
	if modalOn then
		return Enum.ContextActionResult.Pass
	end
	if inputState == Enum.UserInputState.Begin and phase == "Flying" and flightClock > RAMP_SECONDS then
		endFlight("Landed")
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
		ContextActionService:BindActionAtPriority("ConstellationCancel", cancelAction, false, high, Enum.KeyCode.ButtonB)
	else
		ContextActionService:UnbindAction("ConstellationLaunch")
		ContextActionService:UnbindAction("ConstellationCancel")
	end
end

local function bindFlightKeys(on: boolean)
	if on then
		local high = Enum.ContextActionPriority.High.Value
		ContextActionService:BindActionAtPriority("ConstellationDive", diveAction, false, high, Enum.KeyCode.LeftShift, Enum.KeyCode.RightShift, Enum.KeyCode.ButtonB)
		ContextActionService:BindActionAtPriority("ConstellationSink", sinkAction, false, high, Enum.KeyCode.Space, Enum.KeyCode.ButtonA)
	else
		ContextActionService:UnbindAction("ConstellationDive")
		ContextActionService:UnbindAction("ConstellationSink")
	end
end

local function enterAim()
	setPhase("Aiming")
	uiCall("SetPhase", "Aim")
	uiCall("SetPower", power)
	updateDestination()
	bindLaunchKeys(true)
end

local function leaveAim()
	bindLaunchKeys(false)
	uiCall("SetPhase", "Hidden")
	setPhase("Hub")
end

local function backToPad()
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

local function resolveTiming(forced: string?)
	local now = os.clock()
	local p = (now - timingStart) % (2 * HALF_CYCLE)
	local offset = p - HALF_CYCLE
	local timing: string
	if forced then
		offset = AUTO_OFFSET[forced] or 0
		timing = forced
	else
		timing = bandTiming(1 - math.abs(offset) / HALF_CYCLE)
	end
	uiCall("SetMarker", 1 - math.abs(offset) / HALF_CYCLE)
	streak = if timing == "Perfect" then streak + 1 else 0
	uiCall("ShowResult", timing, offset, streak)
	State.Signals.LaunchResolved:Fire(timing, offset, streak)
	State.PlaySfx("Timing" .. timing)
	pendingTiming = timing
	bindLaunchKeys(false)
	setPhase("Launching")
	remotes.LaunchRequest:FireServer(power, timing)
	local token = runToken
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
end

onLaunchPressed = function()
	local now = os.clock()
	if (modalOn and not autoActive) or now - lastPress < PRESS_DEBOUNCE then
		return
	end
	lastPress = now
	if phase == "Aiming" then
		setPhase("Timing")
		uiCall("SetPhase", "Timing")
		timingStart = now
		lastHalf = 0
	elseif phase == "Timing" then
		resolveTiming(nil)
	end
end

onCancel = function()
	if not modalOn and (phase == "Aiming" or phase == "Timing") then
		dismissed = true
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
		lastPress = 0
		onLaunchPressed()
		-- Studio-only QATimingHold: keep the timing bar up long enough for a review screenshot
		task.wait(if RunService:IsStudio() and attr("QATimingHold") == true then 3 else 0.7)
		if runToken ~= token or phase ~= "Timing" then
			setAuto("Failed:TimingLost")
			return
		end
		resolveTiming(spec.Timing)
	end)
end

local function stepPad(now: number)
	if now < nextPadCheck then
		return
	end
	nextPadCheck = now + PAD_CHECK_INTERVAL
	local d = padDistance()
	local h = humanoid()
	local ready = attr("ActiveState") == "Hub" and attr("DataLoaded") == true and h ~= nil and h.Health > 0
	local spec = autoSpec
	local autoWaiting = spec ~= nil and not autoConsumed
	local blocked = modalOn and not autoWaiting and not autoActive -- the card returns when the modal closes
	if phase == "Hub" then
		if d > PAD_EXIT then
			dismissed = false
		end
		if ready and not blocked and d <= PAD_ENTER and (not dismissed or autoWaiting) then
			enterAim()
		elseif autoWaiting and not autoPadFailed and now - autoSince > AUTO_NOT_ON_PAD then
			autoPadFailed = true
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
	local p = (now - timingStart) % (2 * HALF_CYCLE)
	uiCall("SetMarker", 1 - math.abs(p - HALF_CYCLE) / HALF_CYCLE)
	local half = math.floor((now - timingStart + HALF_CYCLE) / (2 * HALF_CYCLE))
	if half ~= lastHalf then
		lastHalf = half
		State.PlaySfx("TimingTick") -- marker at the top of the bar (the Perfect point)
	end
end

-- flight -------------------------------------------------------------------------------------------------------------

local function steerInput(steerX: number): (number, number)
	if autoActive then
		-- AutoTest: aim at the first upcoming ring/pickup we can still reach laterally
		for j = hitIdx, #items do
			local it = items[j]
			local ds = it.S - s
			if ds > 250 then
				break
			end
			if ds > 3 and not collected[it.Id] then
				local reach = steerX * (ds / math.max(1, speedNow)) * 0.85 + it.Radius * 0.5
				if math.abs(it.Ox - ox) <= reach and math.abs(it.Oy - oy) <= reach * 0.8 then
					return math.clamp((it.Ox - ox) / 6, -1, 1), math.clamp((it.Oy - oy) / 6, -1, 1)
				end
			end
		end
		return 0, 0
	end
	if modalOn then
		return 0, 0
	end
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
	return math.clamp(ix, -1, 1), math.clamp(iy, -1, 1)
end

local function collect(it: any, r: any)
	collected[it.Id] = true
	local effect: any
	if it.Kind == "Ring" then
		r.Stamina += LuckMath.STAR_RING_STAMINA_SECONDS
		if r.Stamina > r.StaminaMax then
			r.StaminaMax = r.Stamina
		end
		effect = { Kind = "Ring", Amount = LuckMath.STAR_RING_STAMINA_SECONDS }
		State.PlaySfx("RingChime")
	else
		effect = { Kind = it.Effect, Amount = it.Amount }
		State.PlaySfx("PickupChime")
	end
	remotes.PickupClaim:FireServer(r.RunId, it.Id)
	State.Signals.PickupCollected:Fire(it, effect)
end

local function hitCloud(c: any, r: any, now: number)
	cloudHit[c.Id] = true
	local tier = math.max(bestZoneAtLaunch, tonumber(attr("EquippedWingTier")) or 1)
	local grace = now < gateGraceUntil
		or (now - sessionStart < EventsConfig.FirstJoinHazardGraceSeconds and State.Profile.TutorialDone ~= true)
	if grace or c.ZoneId < tier then
		-- frontier only: clouds of sections you have outgrown burst into mist (REF-172)
		local vfx = module("CorridorVFXClient")
		if vfx and type(vfx.ShatterCloud) == "function" then
			vfx.ShatterCloud(c, true)
		end
		return
	end
	r.Stamina = math.max(0, r.Stamina - SpawnPlan.CLOUD_STAMINA_PENALTY * r.StaminaMax)
	State.Signals.CloudHit:Fire(c)
	State.PlaySfx("CloudHit")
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
		if not collected[it.Id] and CorridorMath.didCrossSphere(prev, pos, CorridorMath.worldPos(it.S, it.Ox, it.Oy), it.Radius) then
			collect(it, r)
		end
		j += 1
	end
	local m = #clouds
	while cloudIdx <= m and clouds[cloudIdx].S < s - HIT_WINDOW do
		cloudIdx += 1
	end
	j = cloudIdx
	while j <= m do
		local c = clouds[j]
		if c.S > s + HIT_WINDOW then
			break
		end
		if not cloudHit[c.Id] and CorridorMath.didCrossSphere(prev, pos, CorridorMath.worldPos(c.S, c.Ox, c.Oy), c.Radius) then
			hitCloud(c, r, now)
		end
		j += 1
	end
end

local function enterZone(z: number, r: any, now: number)
	r.ZoneId = z
	local firstTime = z > bestZoneAtLaunch
	gateGraceUntil = now + GATE_GRACE
	if firstTime then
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
	State.Signals.ZoneEntered:Fire(z, firstTime)
end

-- Downward ray at (x, z) for the landing surface (slab top, or the hub floor for very short flights). Excludes the
-- character and the corridor VFX; RespectCanCollide skips decor. nil while the area has not streamed in yet.
local function groundAt(x: number, z: number): Vector3?
	local char = player.Character
	local vfxFolder = workspace:FindFirstChild("ClientCorridorVFX")
	local exclude: { Instance } = {}
	if char then
		table.insert(exclude, char)
	end
	if vfxFolder then
		table.insert(exclude, vfxFolder)
	end
	rayParams.FilterDescendantsInstances = exclude
	local hit = workspace:Raycast(Vector3.new(x, CorridorMath.GROUND_Y + GROUND_RAY_TOP, z), Vector3.new(0, -GROUND_RAY_LEN, 0), rayParams)
	return if hit then hit.Position else nil
end

local function startDive()
	bindFlightKeys(false)
	setPhase("Diving")
	setAuto("Landing")
	diveStart = os.clock()
	local root = rootPart()
	diveP0 = if root then root.Position else CorridorMath.worldPos(s, ox, oy)
	local landAt = CorridorMath.landingPoint(s, ox)
	local ground = groundAt(landAt.X, landAt.Z)
	groundFound = ground ~= nil
	diveGround = ground or landAt
	nextGroundTry = diveStart + GROUND_RETRY
	diveP2 = diveGround + Vector3.new(0, rootHeight(), 0)
	diveP1 = diveP0 + CorridorMath.DIR * math.max(20, speedNow * 0.25)
	landed = false
	State.PlaySfx("DiveWhoosh")
	task.spawn(function()
		pcall(function()
			player:RequestStreamAroundAsync(landAt, 3)
		end)
	end)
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
	local scale = if now < slowUntil then SLOWMO_SCALE else 1
	local sdt = math.min(dt, 0.1) * scale
	flightClock += sdt
	speedNow = r.MaxSpeed * easeOut(flightClock / RAMP_SECONDS)

	local steerX = math.clamp(r.MaxSpeed * 0.45, 35, 110)
	local ix, iy = steerInput(steerX)
	local a = 1 - math.exp(-7 * sdt)
	vx += (ix * steerX - vx) * a
	vy += (iy * steerX * 0.8 - vy) * a
	ox += vx * sdt
	oy += vy * sdt
	ox, oy, vx, vy = CorridorMath.softClampOffsets(ox, oy, vx, vy, sdt)
	s = math.min(s + speedNow * sdt, r.HardMaxS, CorridorMath.LENGTH)
	local pos = CorridorMath.worldPos(s, ox, oy)
	checkHits(prevPos, pos, r, now)
	prevPos = pos

	r.Stamina -= sdt
	if not lowFired and r.Stamina < LOW_STAMINA * r.StaminaMax then
		lowFired = true
		State.Signals.StaminaLow:Fire()
		State.PlaySfx("StaminaSputter")
	end
	local z = ZonesConfig.ZoneAt(s)
	if z ~= r.ZoneId then
		enterZone(z, r, now)
	end

	-- pose: corridor frame * bank into the turn * forward lean; blend out of the pad pose at launch
	local rollTarget = if reduced() then 0 else math.clamp(-vx / steerX, -1, 1) * MAX_BANK
	bank += (rollTarget - bank) * (1 - math.exp(-8 * dt))
	local cf = CFrame.lookAt(pos, pos + CorridorMath.DIR, CorridorMath.UP) * CFrame.Angles(0, 0, bank) * CFrame.Angles(-PITCH, 0, 0)
	if flightClock < LAUNCH_BLEND then
		cf = startCF:Lerp(cf, easeOut(flightClock / LAUNCH_BLEND))
	end
	root.CFrame = cf
	root.AssemblyLinearVelocity = (CorridorMath.DIR * speedNow + CorridorMath.RIGHT * vx + CorridorMath.UP * vy) * scale
	root.AssemblyAngularVelocity = Vector3.zero

	r.S, r.Ox, r.Oy = s, ox, oy
	if r.Stamina < 0 then
		r.Stamina = 0
	end
	telemetryAcc += dt
	if telemetryAcc >= TELEMETRY_INTERVAL then
		telemetryAcc = 0
		remotes.UpdateFlightTelemetry:FireServer(r.RunId, s, r.Stamina)
	end
	if r.Stamina <= 0 or s >= r.HardMaxS - 0.01 or s >= CorridorMath.LENGTH - 0.01 then
		endFlight("Landed")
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

local function touchdown(ground: Vector3)
	landed = true
	setPhase("Landed")
	poseStop()
	State.PlaySfx("WindLoop", { Stop = true })
	local root = rootPart()
	local h = humanoid()
	local stand = ground + Vector3.new(0, rootHeight(), 0)
	if root then
		root.CFrame = CFrame.lookAt(stand, stand + Vector3.zAxis) -- upright, facing the reveal camera (+Z)
		root.AssemblyLinearVelocity = Vector3.zero
		root.AssemblyAngularVelocity = Vector3.zero
	end
	if h then
		h.PlatformStand = false
		h:ChangeState(Enum.HumanoidStateType.GettingUp)
	end
	landingCF = CFrame.lookAt(ground, ground - Vector3.zAxis)
	local vfx = module("CorridorVFXClient")
	if vfx and type(vfx.LandingShockwave) == "function" then
		vfx.LandingShockwave(ground)
	end
	local cam = module("CameraController")
	if cam then
		cam.SetMode("Cutscene")
		cam.SetCutsceneShot({ Focus = ground + Vector3.new(0, 0, 3), Yaw = 0, Distance = 16, Height = 6, LookHeight = 2.5, Fov = 60, Rate = 3 })
	end
	tryHandOff()
	local token = runToken
	task.delay(REVEAL_WAIT, function()
		if runToken == token and phase == "Landed" and not handedOff then
			setAuto("Failed:NoReveal")
			remotes.HubAction:FireServer("ReturnToHub", nil)
			finishToHub()
		end
	end)
end

local function stepDive(now: number)
	local root = rootPart()
	if not root then
		return
	end
	if not groundFound and now >= nextGroundTry then
		-- the landing area streamed in late: retarget the dive onto the real surface
		nextGroundTry = now + GROUND_RETRY
		local g = groundAt(diveGround.X, diveGround.Z)
		if g then
			groundFound = true
			diveGround = g
			diveP2 = g + Vector3.new(0, rootHeight(), 0)
		end
	end
	local u = math.clamp((now - diveStart) / DIVE_SECONDS, 0, 1)
	local e = u * u -- ease-in
	local a, b = 1 - e, e
	local pos = diveP0 * (a * a) + diveP1 * (2 * a * b) + diveP2 * (b * b)
	local tangent = (diveP1 - diveP0) * (2 * a) + (diveP2 - diveP1) * (2 * b)
	local dir = if tangent.Magnitude > 1e-3 then tangent.Unit else -Vector3.yAxis
	local pitch = PITCH + (DIVE_PITCH - PITCH) * u
	root.CFrame = CFrame.lookAt(pos, pos + dir, CorridorMath.UP) * CFrame.Angles(-pitch, 0, 0)
	root.AssemblyLinearVelocity = tangent * (2 * u / DIVE_SECONDS)
	root.AssemblyAngularVelocity = Vector3.zero
	if u >= 1 and (groundFound or now - diveStart > DIVE_SECONDS + GROUND_WAIT) then
		touchdown(diveGround)
	end
end

-- run start / abort --------------------------------------------------------------------------------------------------

local function abortRun(why: string)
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
	poseStop()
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

local function onLaunchConfirmed(runId: any, seed: any, maxSpeed: any, baseMaxS: any, hardMaxS: any, staminaSeconds: any)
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
	s, ox, oy, vx, vy = 0, math.clamp(padX, -CorridorMath.HALF_WIDTH, CorridorMath.HALF_WIDTH), 0, 0, 0
	speedNow, bank, flightClock, telemetryAcc = 0, 0, 0, 0
	slowUntil, gateGraceUntil = 0, 0
	lowFired = false
	runEndedFired = false
	landed = false
	handedOff = false
	revealPayload = nil
	startCF = root.CFrame
	prevPos = CorridorMath.worldPos(0, ox, oy)
	bestZoneAtLaunch = tonumber(attr("BestZone")) or 0

	table.clear(items)
	for _, it in SpawnPlan.Build(seed) do
		table.insert(items, it)
	end
	table.sort(items, byS)
	table.clear(collected)
	table.clear(cloudHit)
	hitIdx, cloudIdx = 1, 1

	State.Run = {
		RunId = runId,
		PickupSeed = seed,
		MaxSpeed = maxSpeed,
		BaseMaxS = tonumber(baseMaxS) or 0,
		HardMaxS = hardMaxS,
		StaminaSeconds = staminaSeconds,
		StartClock = now,
		S = 0,
		Ox = ox,
		Oy = 0,
		Stamina = staminaSeconds,
		StaminaMax = staminaSeconds,
		ZoneId = 1,
		Timing = pendingTiming,
	}
	h.PlatformStand = true
	local char = player.Character
	if char then
		poseBegin(char, now + HIT_STOP)
	end
	uiCall("SetPhase", "Hidden")
	bindLaunchKeys(false)
	bindFlightKeys(true)
	setPhase("Flying")
	State.Signals.RunStarted:Fire(State.Run)

	-- launch juice: 60 ms hit-stop, FOV squash 70 -> 66 then out to 80..92 by speed (CameraController), pad flash
	hitStopUntil = now + HIT_STOP
	local cam = module("CameraController")
	if cam then
		cam.SetMode("Flight")
		cam.HitStop(HIT_STOP)
	end
	State.Signals.FovPunch:Fire(66, FOV_PUNCH)
	local vfx = module("CorridorVFXClient")
	if vfx and type(vfx.LaunchFlash) == "function" then
		vfx.LaunchFlash(HIT_STOP)
	end
	if pendingTiming ~= "Perfect" then
		State.PlaySfx("LaunchThump") -- TimingPerfect already pairs a thump
	end
	State.PlaySfx("LaunchWhoosh")
	State.PlaySfx("WindLoop") -- looped; AudioController follows the flight speed, stopped on touchdown / abort
	State.Signals.ZoneEntered:Fire(1, bestZoneAtLaunch < 1)
	setAuto("Flying")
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

local function onPickupResult(runId: any, _pickupId: any, ok: any, _effect: any)
	local r = State.Run
	if ok == true and r and r.RunId == runId then
		autoPickups += 1
		if autoActive then
			player:SetAttribute("AutoTestPickups", autoPickups)
		end
	end
end

local function onReveal(finalS: any, zoneId: any, rolled: any, newIds: any, breakthrough: any, rewards: any)
	if phase ~= "Flying" and phase ~= "Diving" and phase ~= "Landed" then
		return
	end
	revealPayload = {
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
	if phase == "Flying" or phase == "Diving" or (phase == "Landed" and not handedOff) then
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
	autoPadFailed = false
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
	elseif phase == "Timing" then
		stepTiming(now)
		stepPad(now)
	elseif phase == "Hub" or phase == "Aiming" then
		stepPad(now)
	end
end

-- module -------------------------------------------------------------------------------------------------------------

function M.Init(c: any)
	ctx = c
	State = c.State
	sessionStart = os.clock()
	for _, name in { "LaunchRequest", "UpdateFlightTelemetry", "PickupClaim", "FlightEnded", "HubAction" } do
		remotes[name] = c.Remotes.Get(name)
	end
	c.Remotes.Get("LaunchConfirmed").OnClientEvent:Connect(onLaunchConfirmed)
	c.Remotes.Get("LaunchRejected").OnClientEvent:Connect(onLaunchRejected)
	c.Remotes.Get("PickupResult").OnClientEvent:Connect(onPickupResult)
	c.Remotes.Get("PetDropReveal").OnClientEvent:Connect(onReveal)

	local sorted: { any } = {}
	for _, cl in SpawnPlan.StormClouds() do
		table.insert(sorted, cl)
	end
	table.sort(sorted, byS)
	clouds = sorted

	State.Signals.FlightStateChanged:Connect(function(new: string, _old: string)
		if new == "Revealing" then
			phase = "Revealing"
		elseif new == "Hub" and phase ~= "Hub" then
			-- the reveal finished (CutsceneClient) or another system reset the flight
			bindFlightKeys(false)
			bindLaunchKeys(false)
			poseStop()
			State.Run = nil
			landed = false
			handedOff = false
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
				end
			end
		end)
		connect("LaunchPressed", function()
			onLaunchPressed()
		end)
		connect("Cancelled", function()
			onCancel()
		end)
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
			local okS, err = pcall(mod.Start, State)
			if not okS then
				warn("[FlightClient] WingMotion.Start failed: " .. tostring(err))
			end
		else
			warn("[FlightClient] WingMotion failed to load: " .. tostring(mod))
		end
	end
end

return M
