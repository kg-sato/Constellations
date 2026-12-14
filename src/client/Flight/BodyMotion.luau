--!strict
-- BodyMotion (client, Day 10; started by FlightClient.Start): poses other players' bodies in the air. Motor6D.Transform does
-- not replicate, so without this every other flyer is a stiff board. Flying: the same pose and wing-beat layer as the
-- local player; falling after a run: arms and legs streaming up. Anything else gives the joints back to the Animator.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local BodyPose = require(script.Parent:WaitForChild("BodyPose", 10) :: ModuleScript) :: any
local WingMotion = require(script.Parent:WaitForChild("WingMotion", 10) :: ModuleScript) :: any

local M = {}
local RANGE = 150
local State: any = nil
local rigs: { [Player]: any } = {}
local add: any = {}
local FALL_ADD: any = {}

local function release(plr: Player)
	if rigs[plr] then
		BodyPose.Release(rigs[plr])
		rigs[plr] = nil
	end
end

local function step()
	local cam = workspace.CurrentCamera
	local now = os.clock()
	local calm = State ~= nil and State.Settings.ReducedMotion == true
	for _, plr in Players:GetPlayers() do
		if plr ~= Players.LocalPlayer then
			local char = plr.Character
			local hrp = char and char:FindFirstChild("HumanoidRootPart")
			local pose = nil
			if char and cam and hrp and hrp:IsA("BasePart") and (hrp.Position - cam.CFrame.Position).Magnitude < RANGE then
				local st = plr:GetAttribute("ActiveState")
				if st == "Flying" then
					pose = "flight"
				elseif st == "Landing" and hrp.AssemblyLinearVelocity.Y < -15 then
					pose = "fallReach"
				end
			end
			if not pose then
				release(plr)
			else
				local rig = rigs[plr]
				if not rig or rig.char ~= char then
					release(plr)
					rig = BodyPose.Bind(char :: Model)
					rigs[plr] = rig
				end
				if rig and pose == "flight" then
					local cf = (hrp :: BasePart).CFrame
					local f, w, amp = WingMotion.BeatOf(plr)
					BodyPose.FlightAdd(add, now, if calm then 0 else math.clamp(cf.RightVector.Y, -0.35, 0.35), 0, 0, f, w, amp, cf:VectorToObjectSpace(Vector3.yAxis), calm)
					BodyPose.Apply(rig, BodyPose.POSES.flight, 1, add)
				elseif rig then
					for i, k in { "LArm", "RArm", "LLeg", "RLeg" } do
						FALL_ADD[k] = Vector3.new(if calm then 0 else 0.07 * math.sin(9 * now + i * 1.7), 0, 0)
					end
					BodyPose.Apply(rig, BodyPose.Get(pose, rig), 1, FALL_ADD)
				end
			end
		end
	end
end

function M.Start(state: any, wrap: ((string, any) -> any)?)
	State = state
	Players.PlayerRemoving:Connect(function(plr)
		rigs[plr] = nil
	end)
	RunService.PreSimulation:Connect(if wrap then wrap("BodyMotion", step) else step)
end

return M
