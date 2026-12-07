--!strict
-- WingMotion (client; started by FlightClient.M.Start): flaps the two halves of every nearby player's wings.
-- HubServer.AttachWing joins the v3 wing halves (MeshParts WingL / WingR) to the wing Root with a Motor6D "Flap"
-- hinged at each half's inner edge; every frame this sets each Flap.Transform from a pose (flap = tip up, sweep = tip
-- back), eased toward its target so state changes never snap:
--   idle      slow 2.5 s breathing flap of about 4 degrees        walking    6 degrees over 1.6 s, a little sweep
--   launching two big flaps (about 25 degrees) in 0.9 s           flying     swept back 30 degrees, slow glide flap
--   landing   spread wide (Revealing, and the first second back in the Hub), settling
-- The local player follows ClientState.FlightState; others follow their root speed (fast = flying, moving = walking).
-- Settings.ReducedMotion keeps every wing still.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local M = {}

local WING_MODEL = "ConstellationWings" -- HubServer's wing model name
local RANGE = 150
local EASE = 8

type Joint = { m: Motor6D, side: number }
type Pose = { flap: number, sweep: number }

local State: any = nil
local joints: { [Model]: { Joint } } = {}
local poses: { [Model]: Pose } = {}
local changedAt = 0
local lastState = "Hub"
local nextPrune = 0

local function jointsOf(wings: Model): { Joint }
	local list = joints[wings]
	if list then
		return list
	end
	list = {}
	for _, d in wings:GetDescendants() do
		if d:IsA("Motor6D") and d.Name == "Flap" then
			table.insert(list, { m = d, side = if d.C0.Position.X >= 0 then 1 else -1 })
		end
	end
	joints[wings] = list
	return list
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
		return 18 * math.exp(-since * 2.5) + 4 * math.sin(t * math.pi * 2 / 2.5), 0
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
		for w in joints do
			if not w.Parent then
				joints[w] = nil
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
				local list = jointsOf(wings)
				if #list > 0 then
					local pose = poses[wings]
					if not pose then
						pose = { flap = 0, sweep = 0 }
						poses[wings] = pose
					end
					local tf, ts = 0, 0
					if not still then
						local mode = if plr == me then localMode(char, now) else otherMode(char)
						tf, ts = target(mode, now + plr.UserId % 7, now - changedAt)
					end
					pose.flap += (tf - pose.flap) * k
					pose.sweep += (ts - pose.sweep) * k
					local f, s = math.rad(pose.flap), math.rad(pose.sweep)
					for _, j in list do
						j.m.Transform = CFrame.Angles(0, -j.side * s, 0) * CFrame.Angles(0, 0, j.side * f)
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
