--!strict
-- WingMotion (client; started by FlightClient.M.Start): moves every nearby player's wings with damped springs.
-- HubServer.AttachWing joins each moving wing part with a Motor6D: Day 3 voxel wings "Seg" (Inner segment on the Root at
-- the shoulder, Outer segment on its Inner at the wrist; part attributes Seg, Layer, Side), Day 2 / placeholder "Flap"
-- (driven as an Inner) and "Spin" (T5 moon ring, attribute Spin rad/s). Every joint is a 2-axis spring (flap = tip up
-- about the forward axis, sweep = tip back) chasing a per-mode target; Outer springs are softer, so they lag and whip
-- behind the Inner, and Bottom / Mid layers chase a time-shifted target with less travel, so the pairs ripple.
-- Modes (local player from ClientState.FlightState, others from their root speed):
--   idle / walk   slow sway, the outer wing drags in a turn   hop    lifted and open on a hub jump
--   charge        Launchpad scene: spread and lifted, tremble scaled by State.LaunchPower
--   launch        downstroke + whip      fly      cadence by speed, asymmetric bank roll, climb / dive
--   flare         Icarus stall (0.2 s)   freefall uneven tuck + flutter until a pet catches (State.FallCaught)
--   ride          tucked back on the mount, so the pet that made the catch is in view   hover  the summary (State.FallHover)
-- A ring / star pickup kicks every Inner joint (burst). T4 "Thrust" emitters fire while launching / flying (full flame at
-- the launch). Settings.ReducedMotion keeps every wing still, the ring unturned and the thrusters off.
-- Day 4: every wing draws a ribbon trail and a few sparkles off each Top Outer tip while launching / flying, in the
-- tier's own glow colour (client-local instances on the wing parts; off with ReducedMotion).
-- Day 8 (Flight/FXKit, each only once its texture is uploaded): the ribbon is a vfx_trail_soft strip (bright at the
-- tip, soft edges, a bright inner line) instead of a flat untextured trail; the tip sparkles are looping
-- vfx_twinkle_fb flipbooks; each Top Outer also sheds a few vfx_feather particles in the glow colour that tumble away
-- behind (3 a second per tip). Toggled with the trails, so nothing runs while walking or under ReducedMotion.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local FXKit = require(script.Parent:WaitForChild("FXKit", 10) :: ModuleScript) :: any
local T = FXKit.T

local M = {}

local WING_MODEL = "ConstellationWings" -- HubServer's wing model name
local RANGE = 150
local MAX_DT = 1 / 30
-- spring stiffness (rad/s) and damping ratio per segment: the softer Outer lags the Inner (follow-through)
local SPRING = { Inner = { w = 16, z = 0.55 }, Outer = { w = 11, z = 0.42 } }
-- per layer: seconds behind the Top, share of the Top's travel
local LAYERS: { [string]: { lag: number, amp: number } } = {
	Top = { lag = 0, amp = 1 },
	Mid = { lag = 0.07, amp = 0.85 },
	Bottom = { lag = 0.14, amp = 0.75 },
}
local BURST = 420 -- deg/s kick on a pickup

type Joint = { m: Motor6D, side: number, layer: string, seg: string, f: number, vf: number, s: number, vs: number }
type Spin = { m: Motor6D, speed: number }
type Rig = { joints: { Joint }, spins: { Spin }, thrust: { ParticleEmitter }, thrustOn: boolean, thrustRate: number, sputter: number?, tips: { Instance }, tipsOn: boolean }
local TIP_DEFAULT = Color3.fromRGB(255, 226, 150) -- T1 has no glow parts: warm white-gold

local State: any = nil
local rigs: { [Model]: Rig } = {}
local changedAt = 0
local lastState = "Hub"
local nextPrune = 0
local lastS, lastOy, speed, climb = 0, 0, 0, 0
local burstPending = false

local function rigOf(wings: Model): Rig
	local rig = rigs[wings]
	if rig then
		return rig
	end
	rig = { joints = {}, spins = {}, thrust = {}, thrustOn = false, thrustRate = 0, tips = {}, tipsOn = false }
	-- the tier's glow colour for the tip trails
	local tipColor = TIP_DEFAULT
	for _, d in wings:GetDescendants() do
		if d:IsA("BasePart") and d:GetAttribute("Kind") == "glow" then
			tipColor = d.Color
			break
		end
	end
	for _, d in wings:GetDescendants() do
		if d:IsA("Motor6D") and d.Name == "Seg" and d.Part1 and d.Part1:GetAttribute("Seg") == "Outer" and (d.Part1:GetAttribute("Layer") or "Top") == "Top"
			and not d.Part1:FindFirstChild("TipTrail") then
			-- the tip sits opposite the wrist joint across the Outer part's centre (C1 = the wrist in the part's space)
			local part = d.Part1 :: BasePart
			local tip = -d.C1.Position * 0.9
			local across = if math.abs(tip.Unit.Y) < 0.9 then tip.Unit:Cross(Vector3.yAxis).Unit else Vector3.xAxis
			local a0 = Instance.new("Attachment")
			a0.Name = "TipTrailA"
			a0.Position = tip + across * 0.45
			a0.Parent = part
			local a1 = Instance.new("Attachment")
			a1.Name = "TipTrailB"
			a1.Position = tip - across * 0.45
			a1.Parent = part
			local tr = Instance.new("Trail")
			tr.Name = "TipTrail"
			tr.Attachment0, tr.Attachment1 = a0, a1
			tr.Color = ColorSequence.new(tipColor:Lerp(Color3.new(1, 1, 1), 0.55), tipColor)
			tr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(0.6, 0.6), NumberSequenceKeypoint.new(1, 1) })
			tr.WidthScale = NumberSequence.new(1, 0.15)
			tr.Lifetime = 0.22 -- 13 studs of ribbon at the slowest flight speed; MaxLength caps the fast ones
			tr.MinLength = 0.2
			tr.MaxLength = 16 -- the chase camera sits 21 studs back: a longer ribbon swept across the whole screen at tier 6 speed
			tr.LightEmission = 0.8
			tr.LightInfluence = 0
			tr.FaceCamera = true
			if T.trail then -- Day 8: the soft strip fades along its length itself, so the alpha ramp runs lighter
				tr.Texture = T.trail
				tr.TextureMode = Enum.TextureMode.Stretch
				tr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.6, 0.4), NumberSequenceKeypoint.new(1, 1) })
				tr.WidthScale = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.3), NumberSequenceKeypoint.new(1, 0.4) })
			end
			tr.Enabled = false
			tr.Parent = part
			local e = Instance.new("ParticleEmitter")
			e.Name = "TipSpark"
			e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
			e.Color = ColorSequence.new(Color3.new(1, 1, 1), tipColor)
			e.LightEmission = 1
			e.LightInfluence = 0
			e.Rate = 24
			e.Lifetime = NumberRange.new(0.4, 0.8)
			e.Speed = NumberRange.new(0.5, 2)
			e.SpreadAngle = Vector2.new(180, 180)
			e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 0) })
			e.Transparency = NumberSequence.new(0.1, 1)
			e.Rotation = NumberRange.new(0, 360)
			if T.twinkle then -- Day 8: a looping four-point twinkle instead of the default sparkle
				e.Texture = T.twinkle
				e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
				e.FlipbookMode = Enum.ParticleFlipbookMode.Loop
				e.FlipbookFramerate = NumberRange.new(16, 24)
				e.FlipbookStartRandom = true
				e.Rate = 18
				e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.25, 0.9, 0.3), NumberSequenceKeypoint.new(1, 0) })
			end
			e.Enabled = false
			e.Parent = a0
			table.insert(rig.tips, tr)
			table.insert(rig.tips, e)
			if T.feather then -- Day 8: a few feathers shed off the tip, tumbling away behind the flyer
				local fe = FXKit.emitter(a1, {
					tex = T.feather,
					rate = 3,
					life = NumberRange.new(0.8, 1.3),
					size = FXKit.seq({ 0.7, 0.6, 0.3 }, 0.3),
					alpha = FXKit.seqT({ 0, 1, 0.15, 0.15, 0.7, 0.3, 1, 1 }),
					color = ColorSequence.new(Color3.new(1, 1, 1), tipColor),
					speed = NumberRange.new(1, 3),
					accel = Vector3.new(0, -6, 0),
					drag = 1.2,
					spin = NumberRange.new(-180, 180),
					light = 0.4,
					influence = 0.4,
					name = "TipFeather",
				})
				table.insert(rig.tips, fe)
			end
		end
	end
	for _, d in wings:GetDescendants() do
		if d:IsA("Motor6D") and (d.Name == "Seg" or d.Name == "Flap") then
			local p = d.Part1
			local layer = if p then p:GetAttribute("Layer") else nil
			local side = if p and typeof(p:GetAttribute("Side")) == "number" then p:GetAttribute("Side") :: number
				else (if d.C0.Position.X >= 0 then 1 else -1)
			local seg = if p and p:GetAttribute("Seg") == "Outer" then "Outer" else "Inner"
			table.insert(rig.joints, { m = d, side = side, layer = if type(layer) == "string" and LAYERS[layer] then layer else "Top", seg = seg, f = 0, vf = 0, s = 0, vs = 0 })
		elseif d:IsA("Motor6D") and d.Name == "Spin" then
			local p = d.Part1
			local speedAttr = if p and typeof(p:GetAttribute("Spin")) == "number" then p:GetAttribute("Spin") :: number else 1
			table.insert(rig.spins, { m = d, speed = speedAttr })
		elseif d:IsA("ParticleEmitter") and d.Name == "Thrust" then
			d.Enabled = false
			table.insert(rig.thrust, d)
		end
	end
	rigs[wings] = rig
	return rig
end

local function wave(t: number, period: number): number
	return math.sin(t * math.pi * 2 / period)
end

-- targets in degrees: Inner (flap, sweep) and Outer relative to its Inner (flap, sweep); t = this layer's clock,
-- since = seconds since the local state changed, bank = -1..1 (fly: right side down = +1; walk / idle / hop: the turn
-- rate, turning left = +1), side = -1 left / +1 right
local function target(mode: string, t: number, since: number, side: number, bank: number): (number, number, number, number)
	if mode == "charge" then
		local pow = if State then math.clamp(tonumber(State.LaunchPower) or 1, 0.1, 1) else 1
		local u = (pow - 0.1) / 0.9
		local tremble = 3 * u * math.sin(t * math.pi * 2 * 14)
		return 15 + tremble, -10, 4 + tremble * 0.7, 8
	elseif mode == "launch" then
		if since < 0.08 then
			return 18, -12, 6, 10 -- compress: lifted high before the slam
		elseif since < 0.25 then
			return -45, 20, 14, 12 -- the downstroke; the Outer is told to trail, its spring whips it through
		end
		return 10, 25, -8, 10
	elseif mode == "fly" then
		local k = math.clamp(speed / 250, 0, 1)
		local period = 1.8 - 1.0 * k
		local amp = 8 + 6 * k
		local f = 5 + amp * wave(t, period) - side * bank * 12 + climb * 6
		local s = 30 + math.max(0, -climb) * 15 - math.max(0, climb) * 8
		return f, s, 0.5 * amp * wave(t - 0.12, period), 6
	elseif mode == "flare" then
		return 22, -25, 10, -6 -- the wide-open gasp
	elseif mode == "freefall" then
		-- inner wings fold back unevenly (left and right differ), the outer tips flutter in the buffet
		return 6 + 5 * wave(t, 0.22), 32 + 8 * side, 14 * wave(t + 0.05, 0.17) + 6 * wave(t, 0.11), 10
	elseif mode == "ride" then
		return -6 + 3 * wave(t, 1.6), 58, 6 + 2 * wave(t - 0.2, 1.6), 22
	elseif mode == "hover" then
		return 4 + 8 * wave(t, 1.1), 0, 4 * wave(t - 0.15, 1.1), 2
	elseif mode == "hop" then -- a hub jump: the wings lift and open as if to catch the air
		return 20 + 4 * wave(t, 0.35), -8 + 10 * bank * side, 10, 4
	elseif mode == "walk" then -- the wing on the outside of a turn drags back
		return 6 * wave(t, 1.6), 6 + 14 * bank * side, 3 * wave(t - 0.2, 1.6), 3 + 6 * bank * side
	elseif mode == "idle" then
		return 4 * wave(t, 2.5), 10 * bank * side, 2 * wave(t - 0.25, 2.5), 4 * bank * side
	end
	return 0, 0, 0, 0
end

local function localMode(char: Model, now: number): string
	local fs = State and State.FlightState or "Hub"
	if fs == "Aiming" or fs == "Timing" or fs == "Launching" then
		return "charge"
	elseif fs == "Flying" then
		return if lastState == "Launching" and now - changedAt < 0.6 then "launch" else "fly"
	elseif fs == "Diving" then
		return if now - changedAt < 0.2 then "flare" else "freefall"
	elseif fs == "Revealing" then
		return if State.FallHover == true then "hover" elseif State.FallCaught == true then "ride" else "freefall"
	end
	local hum = char:FindFirstChildOfClass("Humanoid")
	local hs = hum and hum:GetState()
	if hs == Enum.HumanoidStateType.Jumping or hs == Enum.HumanoidStateType.Freefall then
		return "hop"
	end
	return if hum and hum.MoveDirection.Magnitude > 0.1 then "walk" else "idle"
end

local function otherMode(char: Model): string
	local hrp = char:FindFirstChild("HumanoidRootPart")
	local v = if hrp and hrp:IsA("BasePart") then hrp.AssemblyLinearVelocity.Magnitude else 0
	local vy = if hrp and hrp:IsA("BasePart") then hrp.AssemblyLinearVelocity.Y else 0
	return if v > 60 then "fly" elseif math.abs(vy) > 8 then "hop" elseif v > 2 then "walk" else "idle"
end

local function springStep(x: number, v: number, goal: number, w: number, z: number, dt: number): (number, number)
	v += (w * w * (goal - x) - 2 * z * w * v) * dt
	return x + v * dt, v
end

local function step(rawDt: number)
	local dt = math.min(rawDt, MAX_DT)
	local now = os.clock()
	if now >= nextPrune then -- wings are re-cloned on every equip / respawn: drop the dead ones
		nextPrune = now + 2
		for w in rigs do
			if not w.Parent then
				rigs[w] = nil
			end
		end
	end
	-- the local flight's speed and climb from the run's corridor distance and vertical offset (smoothed)
	local run = State and State.Run
	if run and rawDt > 0 then
		local sp = math.max(0, ((tonumber(run.S) or 0) - lastS) / rawDt)
		local cl = math.clamp(((tonumber(run.Oy) or 0) - lastOy) / rawDt / 40, -1, 1)
		local a = 1 - math.exp(-rawDt * 4)
		speed += (sp - speed) * a
		climb += (cl - climb) * a
		lastS, lastOy = tonumber(run.S) or 0, tonumber(run.Oy) or 0
	else
		lastS, lastOy, speed, climb = 0, 0, 0, 0
	end
	local cam = workspace.CurrentCamera
	local camPos = if cam then cam.CFrame.Position else Vector3.zero
	local still = State ~= nil and State.Settings.ReducedMotion == true
	local burst = burstPending and not still
	burstPending = false
	local me = Players.LocalPlayer
	for _, plr in Players:GetPlayers() do
		local char = plr.Character
		local wings = char and char:FindFirstChild(WING_MODEL)
		if char and wings and wings:IsA("Model") then
			local root = wings.PrimaryPart
			if root and (root.Position - camPos).Magnitude <= RANGE then
				local rig = rigOf(wings)
				local mode = if still then "still" elseif plr == me then localMode(char, now) else otherMode(char)
				local since = now - changedAt
				local hrp = char:FindFirstChild("HumanoidRootPart")
				local bank = 0
				if hrp and hrp:IsA("BasePart") then
					if mode == "fly" then
						bank = math.clamp(-hrp.CFrame.RightVector.Y * 2.5, -1, 1)
					elseif mode == "walk" or mode == "idle" or mode == "hop" then
						bank = math.clamp(hrp.AssemblyAngularVelocity.Y / 5, -1, 1)
					end
				end
				local t0 = now + plr.UserId % 7
				for _, j in rig.joints do
					local L = LAYERS[j.layer]
					local fi, si, fo, so = target(mode, t0 - L.lag, since - L.lag, j.side, bank)
					local gf, gs = if j.seg == "Outer" then fo else fi, if j.seg == "Outer" then so else si
					gf *= L.amp
					gs *= L.amp
					if still then
						j.f, j.vf, j.s, j.vs = 0, 0, 0, 0
					else
						local sp = SPRING[j.seg]
						if burst and plr == me and j.seg == "Inner" then
							j.vf += BURST * L.amp
						end
						j.f, j.vf = springStep(j.f, j.vf, gf, sp.w, sp.z, dt)
						j.s, j.vs = springStep(j.s, j.vs, gs, sp.w, sp.z, dt)
					end
					local f, s = math.rad(j.f), math.rad(j.s)
					j.m.Transform = CFrame.Angles(0, -j.side * s, 0) * CFrame.Angles(0, 0, j.side * f)
				end
				for _, spn in rig.spins do
					spn.m.Transform = if mode == "still" then CFrame.new() else CFrame.Angles(0, 0, now * spn.speed)
				end
				local on = mode == "fly" or mode == "launch"
				local rate = if mode == "launch" then 140 else 60
				if not on and rig.thrustOn and (mode == "flare" or rig.sputter) then
					-- stamina 0: the T4 thrusters sputter out over 0.25 s instead of cutting at once ("flare" lasts only 0.2 s)
					rig.sputter = rig.sputter or now + 0.25
					if now < rig.sputter then
						on, rate = true, 18
					end
				else
					rig.sputter = nil
				end
				local tipsOn = mode == "fly" or mode == "launch"
				if tipsOn ~= rig.tipsOn then
					rig.tipsOn = tipsOn
					for _, t in rig.tips do
						(t :: any).Enabled = tipsOn
					end
				end
				if on ~= rig.thrustOn or (on and rate ~= rig.thrustRate) then
					rig.thrustOn, rig.thrustRate = on, rate
					for _, e in rig.thrust do
						e.Enabled = on
						e.Rate = rate
					end
				end
			end
		end
	end
end

-- wrap: PerfStats.Wrap, so the wing physics counts in the client script budget
function M.Start(state: any, wrap: ((string, any) -> any)?)
	State = state
	if state and state.Signals then
		if state.Signals.FlightStateChanged then
			state.Signals.FlightStateChanged:Connect(function(_new: string, old: string)
				lastState = old
				changedAt = os.clock()
			end)
		end
		if state.Signals.PickupCollected then
			state.Signals.PickupCollected:Connect(function()
				burstPending = true
			end)
		end
	end
	RunService.PreSimulation:Connect(if wrap then wrap("WingMotion", step) else step)
end

return M
