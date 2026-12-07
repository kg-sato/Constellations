--!nocheck
-- m1_start (coordinator gate, run in the SERVER datamodel during Play): waits for the first player's data, puts the
-- character on the LaunchPad and sets the AutoTest attribute (CONTRACTS 11b). Returns immediately; poll with m1_poll.
-- The AutoTest spec defaults to "1:Perfect"; edit AUTOTEST below for other runs.
local AUTOTEST = "1:Perfect"
local Players = game:GetService("Players")
local HttpService = game:GetService("HttpService")
local p = Players:GetPlayers()[1]
if not p then
	return "NO_PLAYER"
end
local t0 = os.clock()
while not p:GetAttribute("DataLoaded") and os.clock() - t0 < 20 do
	task.wait(0.25)
end
if not p:GetAttribute("DataLoaded") then
	return "DATA_NOT_LOADED"
end
local char = p.Character or p.CharacterAdded:Wait()
local WorldConfig = require(game:GetService("ReplicatedStorage"):WaitForChild("Config", 10):WaitForChild("WorldConfig", 10))
p:SetAttribute("AutoTest", nil)
char:PivotTo(CFrame.new(WorldConfig.Hub.LaunchPad + Vector3.new(0, 4, 0)))
task.wait(1.5)
workspace:SetAttribute("M1Before", HttpService:JSONEncode({
	Stardust = p:GetAttribute("Stardust"),
	WingPower = p:GetAttribute("WingPower"),
	Runs = p:GetAttribute("RunsCompleted") or 0,
	State = p:GetAttribute("ActiveState"),
	Clock = os.clock(),
}))
p:SetAttribute("AutoTest", AUTOTEST)
return "STARTED " .. AUTOTEST .. " state=" .. tostring(p:GetAttribute("ActiveState"))
