--!nocheck
-- wing_cost (Client, during Play; tools/fold_clips.py cost): what the driver of the folding wings costs: his own pair and five more copies of it stand in the
-- world and are driven for 240 frames each way. Milliseconds a frame on this computer, and bones moved.
local p = game:GetService("Players").LocalPlayer
local RS = game:GetService("RunService")
local worn = p.Character:FindFirstChild("ConstellationWings")
local folder = Instance.new("Folder")
folder.Parent = p.PlayerScripts
for _, n in { "WingStyles", "WingRig" } do
	p.PlayerScripts.Flight[n]:Clone().Parent = folder
end
local WR = require(folder.WingRig)
local set = {}
for i = 1, 6 do
	local m = worn:Clone()
	m.Name = "CostWings"
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
		end
	end
	m.Parent = workspace
	m:PivotTo(p.Character.HumanoidRootPart.CFrame * CFrame.new(16 * (i - 3), 10, -40))
	set[i] = WR.Of(m)
end
-- six as the game drives them: his own every frame, three near ones 30 times a second, two further off 15 times with fewer bones
local function crowd(mode)
	local all, worst, due = 0, 0, { 0, 0, 0, 0, 0, 0 }
	for _ = 1, 240 do
		local dt = RS.PreSimulation:Wait()
		local t0 = os.clock()
		for i = 1, 6 do
			due[i] += dt
			if i == 1 or due[i] >= (if i <= 4 then 1 / 31 else 1 / 16) then
				WR.Step(set[i], { Mode = mode, Fast = 0.4 }, due[i], os.clock(), i <= 4)
				due[i] = 0
			else
				WR.Hold(set[i])
			end
		end
		local t = (os.clock() - t0) * 1000
		all += t
		worst = math.max(worst, t)
	end
	return string.format("%.3f ms (worst %.2f)", all / 240, worst)
end
local function go(n, mode, full, every)
	local I, all, worst, frames, due = {}, 0, 0, 0, {}
	for _ = 1, 240 do
		local dt = RS.PreSimulation:Wait()
		local now, t = os.clock(), os.clock()
		for i = 1, n do
			local f = i == 1 or full
			due[i] = (due[i] or 0) + dt
			if i == 1 or due[i] > (every or 0) then
				I.Mode, I.Fast, I.Go, I.Legs = mode, 0.4, if mode == "hub" then 1 else 0, math.sin(15 * now)
				WR.Step(set[i], I, due[i], now, f)
				due[i] = 0
			else
				WR.Hold(set[i])
			end
		end
		t = (os.clock() - t) * 1000
		all += t
		worst = math.max(worst, t)
		frames += 1
	end
	return string.format("%.3f ms (worst %.2f)", all / frames, worst)
end
local bones = 0
for _, d in worn:GetDescendants() do
	if d:IsA("Bone") then
		bones += 1
	end
end
local say = { bones .. " bones a pair", "1 flying " .. go(1, "fly", true), "1 running " .. go(1, "hub", true), "1 standing-ish ride " .. go(1, "ride", true), "own and three near, as in the game " .. go(4, "fly", true, 1 / 31), "6 players flying, as the game drives them " .. crowd("fly"), "6 flying, five in Performance Mode " .. go(6, "fly", false, 1 / 16),
	"6 flying, all in full every frame " .. go(6, "fly", true, 0) }
for _, d in workspace:GetChildren() do
	if d.Name == "CostWings" then
		d:Destroy()
	end
end
folder:Destroy()
return table.concat(say, " | ")
