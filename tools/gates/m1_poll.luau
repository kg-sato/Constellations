--!nocheck
-- m1_poll (coordinator gate): run in the SERVER or CLIENT datamodel during Play; prints the flight-test attributes.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local p = Players.LocalPlayer or Players:GetPlayers()[1]
if not p then
	return "NO_PLAYER"
end
local keys = {
	"DataLoaded", "ActiveState", "Stardust", "WingPower", "RunsCompleted", "LastRunFinalS", "LastRunZone", "LastRunPickups",
	"LastRunStardust", "LastRunWingPower", "PetCount", "PityCounter", "BestZone", "OverdriveCharge", "EffectiveLuck",
	"ShadowScore", "AutoTest", "AutoTestState", "AutoTestPickups", "AutoTestFinalS",
	"PerfClientAvgMs", "PerfClientP95Ms", "PerfClientMaxMs", "PerfClientTop", "ClientModules",
}
local out = { (RunService:IsServer() and "SERVER" or "CLIENT") }
for _, k in keys do
	local v = p:GetAttribute(k)
	if v ~= nil then
		out[#out + 1] = k .. "=" .. tostring(v)
	end
end
for _, k in { "ServerReady", "ServerModules", "PerfServerAvgMs", "PerfServerP95Ms", "PerfServerMaxMs", "PerfServerTop", "M1Before" } do
	local v = workspace:GetAttribute(k)
	if v ~= nil then
		out[#out + 1] = k .. "=" .. tostring(v)
	end
end
return table.concat(out, " | ")
