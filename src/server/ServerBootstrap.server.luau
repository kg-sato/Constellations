--!strict
-- ServerBootstrap (Wave 0, FROZEN): creates every remote from Shared/Remotes, then loads server modules in ORDER.
-- Each module returns a table with optional Init(ctx) (synchronous, no yields: register handlers, create state) and
-- Start(ctx) (may yield; runs in its own thread). ctx.Get(name) returns another loaded module or nil, so a system that
-- depends on a later wave's module must nil-check it. Missing modules are skipped (later waves add them).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Shared = ReplicatedStorage:WaitForChild("Shared", 10)
assert(Shared, "[ServerBootstrap] ReplicatedStorage.Shared missing")
local RemotesMS = Shared:WaitForChild("Remotes", 10)
local PerfStatsMS = Shared:WaitForChild("PerfStats", 10)
assert(RemotesMS and PerfStatsMS, "[ServerBootstrap] Shared.Remotes / Shared.PerfStats missing")
local Remotes = require(RemotesMS) :: any
local PerfStats = require(PerfStatsMS) :: any

Remotes.Create()

local ORDER = {
	{ "Core", "OffSwitch" }, -- 2027-01-02: what the owner has switched off in Roblox's configs
	{ "Core", "AnalyticsManager" },
	{ "Core", "RemoteValidator" },
	{ "Core", "ProfileManager" },
	{ "Systems", "HubServer" },
	{ "Systems", "PetGachaServer" },
	{ "Systems", "FlightServer" },
	{ "Systems", "EventServer" },
	{ "Systems", "MonetizationServer" },
	{ "Systems", "FriendServer" }, -- 2026-12-25: luck for friends in the server
	{ "Systems", "AchievementServer" }, -- 2027-01-01: the Roblox badges
	{ "Systems", "AdminServer" }, -- 2027-01-01: the maker's own panel
	{ "Systems", "LeaderboardServer" }, -- 2027-01-02: the boards of the week in the hub
}

local ctx = { Remotes = Remotes, PerfStats = PerfStats, Modules = {} :: { [string]: any } }
function ctx.Get(name: string): any
	return ctx.Modules[name]
end

local loaded: { string } = {}
for _, entry in ORDER do
	local folder = ServerScriptService:FindFirstChild(entry[1])
	local ms = folder and folder:FindFirstChild(entry[2])
	if ms and ms:IsA("ModuleScript") then
		local ok, mod = pcall(require, ms)
		if ok and type(mod) == "table" then
			ctx.Modules[entry[2]] = mod
			table.insert(loaded, entry[2])
		else
			warn("[ServerBootstrap] failed to load " .. entry[2] .. ": " .. tostring(mod))
		end
	end
end

local initFailed: { [string]: boolean } = {}
for _, name in loaded do
	local mod = ctx.Modules[name]
	if type(mod.Init) == "function" then
		local ok, err = pcall(mod.Init, ctx)
		if not ok then
			initFailed[name] = true
			warn("[ServerBootstrap] Init failed " .. name .. ": " .. tostring(err))
		end
	end
end

for _, name in loaded do
	local mod = ctx.Modules[name]
	if type(mod.Start) == "function" and not initFailed[name] then
		task.spawn(function()
			local ok, err = pcall(mod.Start, ctx)
			if not ok then
				warn("[ServerBootstrap] Start failed " .. name .. ": " .. tostring(err))
			end
		end)
	end
end

PerfStats.Start()
workspace:SetAttribute("ServerModules", table.concat(loaded, ","))
workspace:SetAttribute("ServerReady", true)

-- Studio-only test hook: StudioTestService:ExecuteMultiplayerTestAsync(n, "Soak") runs Tests/ServerSoakTest (S6).
if game:GetService("RunService"):IsStudio() then
	task.spawn(function()
		local ok, args = pcall(function()
			return (game:GetService("StudioTestService") :: any):GetTestArgs()
		end)
		if ok and args == "Soak" then
			local sts = game:GetService("StudioTestService") :: any
			local tests = ServerScriptService:FindFirstChild("Tests")
			local soak = tests and tests:FindFirstChild("ServerSoakTest")
			local okReq: boolean, m: any = false, nil
			if soak and soak:IsA("ModuleScript") then
				okReq, m = pcall(require, soak)
			end
			if okReq and type(m) == "table" and type(m.Run) == "function" then
				local okRun, err = pcall(m.Run, ctx)
				if not okRun then
					warn("[ServerBootstrap] soak test failed: " .. tostring(err))
					pcall(function()
						sts:EndTest("FAIL soak error: " .. tostring(err))
					end)
				end
			else
				pcall(function()
					sts:EndTest("FAIL no ServerSoakTest.Run: " .. tostring(m))
				end)
			end
		end
	end)
end

-- Day 14: every station prompt uses the client's PromptUI look. The world is built in Studio and saved with the place,
-- so prompts built before Util.Prompt set Style = Custom are switched here (and any added later, e.g. plots).
local function customPrompt(d: Instance)
	if d:IsA("ProximityPrompt") and d:GetAttribute("Station") ~= nil then
		d.Style = Enum.ProximityPromptStyle.Custom
	end
end
for _, d in workspace:GetDescendants() do
	customPrompt(d)
end
workspace.DescendantAdded:Connect(customPrompt)
