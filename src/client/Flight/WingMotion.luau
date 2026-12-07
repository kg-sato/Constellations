--!strict
-- WingMotion (client; started by FlightClient.M.Start): moves every nearby player's wings.
-- HubServer.AttachWing joins each moving wing part to the wing Root with a Motor6D: "Flap" (Day 2 X rig parts TopL/TopR,
-- BottomL/BottomR, T6 MidL/MidR, attribute Layer; older WingL / WingR halves count as Top) or "Spin" (T5 moonstone ring,
-- attribute Spin rad/s on the part). Every frame each Flap.Transform follows a pose (flap = tip up, sweep = tip back),
-- eased toward its target so state changes never snap; Bottom and Mid follow the Top a beat later with less travel, so the
-- pair ripples:
--   idle      slow 2.5 s breathing flap of about 4 degrees        walking    6 degrees over 1.6 s, a little sweep
--   launching two big flaps (about 25 degrees) in 0.9 s           flying     swept back 30 degrees, glide plus a beat
--   landing   brake: tips forward and spread wide, settling (Revealing, and the first second back in the Hub)
-- T4 ParticleEmitters named "Thrust" fire only while launching / flying. The local player follows
-- ClientState.FlightState; others follow their root speed (fast = flying, moving = walking).
-- Settings.ReducedMotion keeps every wing still, the ring unturned and the thrusters off.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local M = {}

local WING_MODEL = "ConstellationWings" -- HubServer's wing model name
local RANGE = 150
local EASE = 8
-- per layer: seconds behind the Top, share of the Top's travel
local LAYERS: { [string]: { lag: number, amp: number } } = {
	Top = { lag = 0, amp = 1 },
	Mid = { lag = 0.07, amp = 0.85 },
	Bottom = { lag = 0.14, amp = 0.75 },
}

type Joint = { m: Motor6D, side: number, layer: string }
type Spin = { m: Motor6D, speed: number }
type Rig = { flaps: { Joint }, layers: { [string]: boolean }, spins: { Spin }, thrust: { ParticleEmitter }, thrustOn: boolean }
type Pose = { flap: number, sweep: number }

local State: any = nil
local rigs: { [Model]: Rig } = {}
local poses: { [Model]: { [string]: Pose } } = {}
local changedAt = 0
local lastState = "Hub"
local nextPrune = 0

local function rigOf(wings: Model): Rig
	local rig = rigs[wings]
	if rig then
		return rig
	end
	rig = { flaps = {}, layers = {}, spins = {}, thrust = {}, thrustOn = false }
	for _, d in wings:GetDescendants() do
		if d:IsA("Motor6D") and d.Name == "Flap" then
			local p = d.Part1
			local layer = if p then p:GetAttribute("Layer") else nil
			local side = if p and typeof(p:GetAttribute("Side")) == "number" then p:GetAttribute("Side") :: number
				else (if d.C0.Position.X >= 0 then 1 else -1)
			local name = if type(layer) == "string" and LAYERS[layer] then layer else "Top"
			table.insert(rig.flaps, { m = d, side = side, layer = name })
			rig.layers[name] = true
		elseif d:IsA("Motor6D") and d.Name == "Spin" then
			local p = d.Part1
			local speed = if p and typeof(p:GetAttribute("Spin")) == "number" then p:GetAttribute("Spin") :: number else 1
			table.insert(rig.spins, { m = d, speed = speed })
		elseif d:IsA("ParticleEmitter") and d.Name == "Thrust" then
			d.Enabled = false
			table.insert(rig.thrust, d)
		end
	end
	rigs[wings] = rig
	return rig
end

-- target (flap, sweep) in degrees for a mode at time t; since = seconds since the local state last changed
local function target(mode: string, t: number, since: number): (number, number)
	if mode == "launch" then
		if since < 0.9 then
			return 25 * math.sin(since / 0.45 * math.pi * 2), 0
		end
		return 5 + 8 * math.sin(t * math.pi * 2 / 1.8), 30
	elseif mode == "fly" then
		return 5 + 8 * math.sin(t * math.pi * 2 / 1.8), 30
	elseif mode == "land" then
		local k = math.exp(-since * 2.5)
		return 18 * k + 4 * math.sin(t * math.pi * 2 / 2.5), -16 * k -- brake: spread and tips forward, then settle
	elseif mode == "walk" then
		return 6 * math.sin(t * math.pi * 2 / 1.6), 6
	end
	return 4 * math.sin(t * math.pi * 2 / 2.5), 0
end

local function localMode(char: Model, now: number): string
	local fs = State and State.FlightState or "Hub"
	if fs == "Launching" then
		return "launch"
	elseif fs == "Flying" or fs == "Diving" then
		return "fly"
	elseif fs == "Revealing" or (fs == "Hub" and lastState == "Revealing" and now - changedAt < 1.2) then
		return "land"
	end
	local hum = char:FindFirstChildOfClass("Humanoid")
	return if hum and hum.MoveDirection.Magnitude > 0.1 then "walk" else "idle"
end

local function otherMode(char: Model): string
	local hrp = char:FindFirstChild("HumanoidRootPart")
	local v = if hrp and hrp:IsA("BasePart") then hrp.AssemblyLinearVelocity.Magnitude else 0
	return if v > 60 then "fly" elseif v > 2 then "walk" else "idle"
end

local function step(dt: number)
	local now = os.clock()
	if now >= nextPrune then -- wings are re-cloned on every equip / respawn: drop the dead ones
		nextPrune = now + 2
		for w in rigs do
			if not w.Parent then
				rigs[w] = nil
				poses[w] = nil
			end
		end
	end
	local cam = workspace.CurrentCamera
	local camPos = if cam then cam.CFrame.Position else Vector3.zero
	local still = State ~= nil and State.Settings.ReducedMotion == true
	local k = 1 - math.exp(-dt * EASE)
	local me = Players.LocalPlayer
	for _, plr in Players:GetPlayers() do
		local char = plr.Character
		local wings = char and char:FindFirstChild(WING_MODEL)
		if char and wings and wings:IsA("Model") then
			local root = wings.PrimaryPart
			if root and (root.Position - camPos).Magnitude <= RANGE then
				local rig = rigOf(wings)
				local mode = if still then "still" elseif plr == me then localMode(char, now) else otherMode(char)
				local layerPoses = poses[wings]
				if not layerPoses then
					layerPoses = {}
					poses[wings] = layerPoses
				end
				local t0 = now + plr.UserId % 7
				for layer in rig.layers do -- one eased pose per layer, the lower layers a beat behind the top
					local L = LAYERS[layer]
					local pose = layerPoses[layer]
					if not pose then
						pose = { flap = 0, sweep = 0 }
						layerPoses[layer] = pose
					end
					local tf, ts = 0, 0
					if mode ~= "still" then
						tf, ts = target(mode, t0 - L.lag, now - changedAt - L.lag)
					end
					pose.flap += (tf * L.amp - pose.flap) * k
					pose.sweep += (ts * L.amp - pose.sweep) * k
				end
				for _, j in rig.flaps do
					local pose = layerPoses[j.layer]
					local f, s = math.rad(pose.flap), math.rad(pose.sweep)
					j.m.Transform = CFrame.Angles(0, -j.side * s, 0) * CFrame.Angles(0, 0, j.side * f)
				end
				for _, sp in rig.spins do
					sp.m.Transform = if mode == "still" then CFrame.new() else CFrame.Angles(0, 0, now * sp.speed)
				end
				local on = mode == "fly" or mode == "launch"
				if on ~= rig.thrustOn then
					rig.thrustOn = on
					for _, e in rig.thrust do
						e.Enabled = on
					end
				end
			end
		end
	end
end

function M.Start(state: any)
	State = state
	if state and state.Signals and state.Signals.FlightStateChanged then
		state.Signals.FlightStateChanged:Connect(function(_new: string, old: string)
			lastState = old
			changedAt = os.clock()
		end)
	end
	RunService.PreSimulation:Connect(step)
end

return M
