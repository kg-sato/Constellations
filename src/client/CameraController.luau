--!strict
-- CameraController (S2, Wave 1): the only module that writes the camera (CONTRACTS 8).
-- Modes: "Default" (Roblox follow cam, CameraType Custom), "Flight" (chase cam on the corridor frame: behind and
-- above, pull-back and FOV 80..92 by speed, lateral lag so steering reads, max 3 deg roll; follows the character
-- down the dive), "Cutscene" (scripted shots for the landing reveal, SetCutsceneShot). Listens Signals.FovPunch and
-- Signals.CameraShake; Settings.ReducedMotion turns off shake, roll, orbit and every FOV change.
-- Runs at RenderPriority.Camera + 1, after the default camera and after FlightClient (Camera - 1) moved the character.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared", 10) :: Instance
local CorridorMath = require(Shared:WaitForChild("CorridorMath", 10) :: ModuleScript) :: any

local M = {}

export type Shot = {
	Focus: Vector3, -- point the camera looks at (LookHeight above it)
	Yaw: number, -- radians around +Y; 0 = camera on the +Z side looking toward -Z
	Distance: number,
	Height: number,
	LookHeight: number?,
	Fov: number?,
	OrbitSpeed: number?, -- radians per second (off with ReducedMotion)
	Rate: number?, -- smoothing rate (1/s); default 4
	Snap: boolean?, -- jump straight to the shot
	Side: number?, -- studs along the camera's right: camera and look point both shift, so Focus sits left of centre
	Track: (() -> Vector3)?, -- Day 3 freefall: called every frame for a moving Focus (the falling player)
	Roll: number?, -- radians of dutch tilt (off with ReducedMotion)
	Pos: Vector3?, -- Day 3 Launchpad scene: absolute camera position and look point (override the orbit framing)
	Look: Vector3?,
	KeepYaw: boolean?, -- Day 4: a reframing of the running shot keeps its orbit angle (Yaw is ignored)
	Drive: (() -> (CFrame, number))?, -- Day 10 wake-up: the caller gives the whole view and its FOV every frame
}

local BASE_FOV_DEFAULT = 70
local FLIGHT_FOV_MIN = 80
local FLIGHT_FOV_MAX = 92
local SPEED_FOR_MAX = 250
local BLEND_IN = 0.35 -- seconds from the previous camera into a new Flight/Cutscene camera
local LATERAL_RATE = 6 -- 1/s: camera follows steering with a little lag
local PULL_RATE = 3
local FOV_RATE = 5
local ROLL_MAX = math.rad(3) -- GDD comfort cap for camera roll
local LOOK_AHEAD = 30
local DIVE_OFFSET = Vector3.new(0, 18, 16)
local DIVE_LOOK = Vector3.new(0, -20, -6)
local MAX_SHAKES = 4

local State: any = nil
local mode = "Default"
local backUntil = 0 -- for these seconds after a film nobody but the player has the camera
local freezeUntil = 0
local held: CFrame? = nil -- the view as the last frame left it
local blendFrom: CFrame? = nil
local blendT = 1
local camOx, camOy = 0, 0
local camBack, camUp = 18, 6
local roll = 0
local diveBlend = 0
local lastOx = 0
local baseFov = BASE_FOV_DEFAULT
local fov = BASE_FOV_DEFAULT
local punchFrom, punchTo, punchStart, punchDur = 0, 0, 0, 0
local punching = false
local shot: Shot? = nil
local shotYaw = 0
local shotPos: Vector3? = nil
local shotLook: Vector3? = nil
local shakeMag = table.create(MAX_SHAKES, 0) :: { number }
local shakeEnd = table.create(MAX_SHAKES, 0) :: { number }
local shakeDur = table.create(MAX_SHAKES, 1) :: { number }

local function reduced(): boolean
	return State ~= nil and State.Settings ~= nil and State.Settings.ReducedMotion == true
end

local function rootPart(): BasePart?
	local char = Players.LocalPlayer.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	return if hrp and hrp:IsA("BasePart") then hrp else nil
end

local function alpha(rate: number, dt: number): number
	return 1 - math.exp(-rate * dt)
end

local function easeOut(u: number): number
	local v = math.clamp(u, 0, 1)
	return 1 - (1 - v) * (1 - v)
end

-- decaying noise shake; translation only in Default mode (the follow cam reads camera.CFrame.LookVector)
local function shakeOffset(now: number, withRotation: boolean): CFrame?
	local amp = 0
	for i = 1, MAX_SHAKES do
		local left = shakeEnd[i] - now
		if left > 0 then
			local u = left / shakeDur[i]
			amp += shakeMag[i] * u * u
		end
	end
	if amp <= 0.001 then
		return nil
	end
	local t = now * 23
	local x = math.noise(t, 0.3, 1.7) * amp * 1.2
	local y = math.noise(1.9, t, 0.4) * amp * 1.2
	if not withRotation then
		return CFrame.new(x, y, 0)
	end
	local r = math.noise(0.7, 2.3, t) * amp * math.rad(1.5)
	return CFrame.new(x * 0.4, y * 0.4, 0) * CFrame.Angles(y * math.rad(1.2), x * math.rad(1.2), r)
end

local function onShake(magnitude: any, duration: any)
	if reduced() or type(magnitude) ~= "number" or type(duration) ~= "number" or duration <= 0 then
		return
	end
	local now = os.clock()
	local slot, soonest = 1, math.huge
	for i = 1, MAX_SHAKES do
		if shakeEnd[i] < soonest then
			slot, soonest = i, shakeEnd[i]
		end
	end
	shakeMag[slot] = math.clamp(magnitude, 0, 4)
	shakeDur[slot] = duration
	shakeEnd[slot] = now + duration
end

local function onFovPunch(target: any, duration: any)
	if reduced() or type(target) ~= "number" or type(duration) ~= "number" then
		return
	end
	punchFrom = fov
	punchTo = math.clamp(target, 40, 110)
	punchStart = os.clock()
	punchDur = math.max(0.01, duration)
	punching = true
end

local function flightCFrame(cam: Camera, hrp: BasePart, dt: number): CFrame
	local pos = hrp.Position
	local s, ox, oy = CorridorMath.toCorridor(pos)
	camOx += (ox - camOx) * alpha(LATERAL_RATE, dt)
	camOy += (oy - camOy) * alpha(LATERAL_RATE, dt)
	local speed = hrp.AssemblyLinearVelocity.Magnitude
	local k = math.clamp(speed / SPEED_FOR_MAX, 0, 1.3)
	camBack += ((16 + 10 * k) - camBack) * alpha(PULL_RATE, dt)
	camUp += ((5 + 2.5 * k) - camUp) * alpha(PULL_RATE, dt)
	local focus = CorridorMath.worldPos(s, camOx, camOy)
	local chasePos = focus - CorridorMath.DIR * camBack + CorridorMath.UP * camUp
	local chaseLook = pos + CorridorMath.DIR * LOOK_AHEAD

	-- roll from lateral speed, capped at 3 deg
	local vx = if dt > 0 then (camOx - lastOx) / dt else 0
	lastOx = camOx
	local rollTarget = if reduced() then 0 else math.clamp(-vx / 90, -1, 1) * ROLL_MAX
	roll += (rollTarget - roll) * alpha(4, dt)

	local diving = State ~= nil and State.FlightState == "Diving"
	diveBlend += ((if diving and not reduced() then 1 else 0) - diveBlend) * alpha(5, dt) -- (Reduced Motion: the lens stays behind him, no swing up over his head)
	local camPos = chasePos
	local look = chaseLook
	local up = CorridorMath.UP
	if diveBlend > 0.001 then
		camPos = chasePos:Lerp(pos + DIVE_OFFSET, diveBlend)
		look = chaseLook:Lerp(pos + DIVE_LOOK, diveBlend)
		up = CorridorMath.UP:Lerp(Vector3.yAxis, diveBlend).Unit
	end
	local cf = CFrame.lookAt(camPos, look, up)
	if diveBlend < 0.5 then
		cf *= CFrame.Angles(0, 0, roll * (1 - diveBlend * 2))
	end
	cam.Focus = CFrame.new(pos)

	-- flight FOV by speed
	if not reduced() and not punching then
		local target = FLIGHT_FOV_MIN + (FLIGHT_FOV_MAX - FLIGHT_FOV_MIN) * math.clamp(speed / SPEED_FOR_MAX, 0, 1)
		fov += (target - fov) * alpha(FOV_RATE, dt)
	end
	return cf
end

local function cutsceneCFrame(cam: Camera, dt: number): CFrame?
	local sh = shot
	if not sh then
		return nil
	end
	if not reduced() and sh.OrbitSpeed then
		shotYaw += sh.OrbitSpeed * dt
	end
	local drive = sh.Drive
	if drive then
		local ok, cf, f = pcall(drive)
		if not ok or typeof(cf) ~= "CFrame" then
			return nil
		end
		shotPos, shotLook = cf.Position, cf.Position + cf.LookVector * 12 -- the next plain shot eases on from here
		cam.Focus = CFrame.new(cf.Position + cf.LookVector * 12)
		if not punching then
			fov = f
		end
		return cf
	end
	local dist = sh.Distance
	local focus = sh.Focus
	if sh.Track then
		local ok, v = pcall(sh.Track)
		if ok and typeof(v) == "Vector3" then
			focus = v
		end
	end
	local side = Vector3.new(math.cos(shotYaw), 0, -math.sin(shotYaw)) * (sh.Side or 0)
	local targetPos = sh.Pos or focus + side + Vector3.new(math.sin(shotYaw) * dist, sh.Height, math.cos(shotYaw) * dist)
	local targetLook = sh.Look or focus + side + Vector3.new(0, sh.LookHeight or 2, 0)
	local a = alpha(sh.Rate or 4, dt)
	local p = shotPos or targetPos
	local l = shotLook or targetLook
	-- ease round the focus (angle, radius, height), not in a straight line: a shot change that swings the camera to
	-- the far side orbits there instead of passing through the character
	local r0, r1 = p - focus, targetPos - focus
	local h0, h1 = Vector2.new(r0.X, r0.Z).Magnitude, Vector2.new(r1.X, r1.Z).Magnitude
	if h0 > 0.5 and h1 > 0.5 then
		local a0, a1 = math.atan2(r0.X, r0.Z), math.atan2(r1.X, r1.Z)
		local ang = a0 + ((a1 - a0 + math.pi) % (2 * math.pi) - math.pi) * a
		local h = h0 + (h1 - h0) * a
		p = focus + Vector3.new(math.sin(ang) * h, r0.Y + (r1.Y - r0.Y) * a, math.cos(ang) * h)
	else
		p += (targetPos - p) * a
	end
	l += (targetLook - l) * a
	shotPos, shotLook = p, l
	cam.Focus = CFrame.new(focus)
	if not reduced() and not punching and sh.Fov then
		fov += (sh.Fov - fov) * alpha(3, dt)
	end
	local cf = CFrame.lookAt(p, l)
	if sh.Roll and not reduced() then
		cf *= CFrame.Angles(0, 0, sh.Roll)
	end
	return cf
end

local function update(dt: number)
	local cam = workspace.CurrentCamera
	if not cam then
		return
	end
	local now = os.clock()
	if mode ~= "Default" and cam.CameraType ~= Enum.CameraType.Scriptable then -- something outside our code can set it to Custom (seen in Studio at the launch press): the follow camera then took the picture
		cam.CameraType = Enum.CameraType.Scriptable
		cam.CFrame = held or cam.CFrame
	elseif mode == "Default" and now < backUntil and cam.CameraType == Enum.CameraType.Scriptable then -- a late write of a film that has ended: he could not look round any more
		cam.CameraType = Enum.CameraType.Custom
	end

	-- FOV punch (ease to the target, then the mode's base FOV takes over smoothly); runs through the hit-stop
	if punching then
		local u = (now - punchStart) / punchDur
		if u >= 1 then
			punching = false
			fov = punchTo
		else
			fov = punchFrom + (punchTo - punchFrom) * easeOut(u)
		end
	end
	if now < freezeUntil then
		cam.FieldOfView = fov -- hit-stop: hold the last view, only the launch FOV squash moves
		return
	end

	local cf: CFrame? = nil
	if mode == "Flight" then
		local hrp = rootPart()
		if hrp then
			cf = flightCFrame(cam, hrp, dt)
		end
	elseif mode == "Cutscene" then
		cf = cutsceneCFrame(cam, dt)
	elseif not punching then
		fov = if math.abs(fov - baseFov) > 0.01 then fov + (baseFov - fov) * alpha(FOV_RATE, dt) else baseFov
	end
	if reduced() and not (mode == "Cutscene" and shot and shot.Drive) then -- a driven view holds one FOV a shot by itself
		fov = baseFov
	end

	if cf then
		if blendT < 1 and blendFrom then
			blendT = math.min(1, blendT + dt / BLEND_IN)
			cf = blendFrom:Lerp(cf, easeOut(blendT))
		end
		local sh = shakeOffset(now, true)
		cam.CFrame = if sh then cf * sh else cf
	elseif mode == "Default" then
		local sh = shakeOffset(now, false)
		if sh then
			cam.CFrame *= sh
		end
	end
	if math.abs(cam.FieldOfView - fov) > 0.001 then
		cam.FieldOfView = fov
	end
	held = cam.CFrame
end

-- public API ---------------------------------------------------------------------------------------------------------

function M.SetMode(newMode: string)
	if newMode ~= "Default" and newMode ~= "Flight" and newMode ~= "Cutscene" then
		warn("[CameraController] unknown mode " .. tostring(newMode))
		return
	end
	local cam = workspace.CurrentCamera
	if newMode == mode or not cam then
		mode = newMode
		return
	end
	mode = newMode
	if newMode == "Default" then
		local char = Players.LocalPlayer.Character
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		cam.CameraType = Enum.CameraType.Custom
		backUntil = os.clock() + 4
		if hum then
			cam.CameraSubject = hum
		end
		shot = nil
		shotPos, shotLook = nil, nil
		diveBlend = 0
		roll = 0
	else
		blendFrom = cam.CFrame
		blendT = 0
		cam.CameraType = Enum.CameraType.Scriptable
		if newMode == "Flight" then
			local hrp = rootPart()
			if hrp then
				local _, ox, oy = CorridorMath.toCorridor(hrp.Position)
				camOx, camOy, lastOx = ox, oy, ox
			end
			camBack, camUp = 16, 5
			diveBlend = 0
		else
			-- start the shot from the current view: the shot's Rate eases the move (no cut at the dive touchdown)
			local cf = cam.CFrame
			shotPos = cf.Position
			shotLook = cf.Position + cf.LookVector * math.max(10, (cf.Position - cam.Focus.Position).Magnitude)
		end
	end
end

function M.GetMode(): string
	return mode
end

-- the shot it shows in "Cutscene" (nil = none yet): a scene sees by it whether the camera is still its own
function M.GetShot(): Shot?
	return shot
end

-- Freeze the camera for `seconds` (launch hit-stop).
function M.HitStop(seconds: number)
	freezeUntil = os.clock() + math.clamp(seconds, 0, 0.2)
end

-- Cutscene framing (call SetMode("Cutscene") first or after; the last shot wins).
function M.SetCutsceneShot(newShot: Shot)
	if type(newShot) ~= "table" or typeof(newShot.Focus) ~= "Vector3" then
		return
	end
	shot = newShot
	if not newShot.KeepYaw then
		shotYaw = newShot.Yaw or 0
	end
	if newShot.Snap or newShot.Drive then
		shotPos, shotLook = nil, nil
		blendT = 1
	end
end

function M.Init(c: any)
	State = c.State
	local cam = workspace.CurrentCamera
	if cam then
		baseFov = cam.FieldOfView
		fov = baseFov
	end
	State.Signals.CameraShake:Connect(function(magnitude: number, duration: number)
		if State.Settings.CameraShake ~= false then
			onShake(magnitude, duration)
		end
	end)
	State.Signals.FovPunch:Connect(onFovPunch)
	RunService:BindToRenderStep("ConstellationCamera", Enum.RenderPriority.Camera.Value + 1, c.PerfStats.Wrap("CameraController", update))
end

return M
