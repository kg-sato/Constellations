--!strict
-- ClientBootstrap (Wave 0, FROZEN): hydrates ClientState from server remotes, then loads client controllers in ORDER.
-- Each controller is a ModuleScript sibling returning { Init: (ctx) -> ()?, Start: (ctx) -> ()? }.
-- Init runs synchronously (create UI, connect signals; no yields); Start runs in its own thread. Missing modules are
-- skipped (later waves add them). ctx.Get(name) returns another loaded controller or nil.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Remotes = require(Shared:WaitForChild("Remotes"))
local PerfStats = require(Shared:WaitForChild("PerfStats"))
local ClientState = require(script.Parent:WaitForChild("ClientState"))

local ORDER = {
	"AudioController",
	"CameraController",
	"PetVisualController",
	"CorridorVFXClient",
	"CutsceneClient",
	"FlightClient",
	"HUDController",
	"DynamicHUDController",
	"TutorialClient",
}

-- server -> client plumbing (before controllers load, so queued events are not lost)
local S = ClientState.Signals
Remotes.Get("ProfileSnapshot").OnClientEvent:Connect(function(snap: { [string]: any }, full: boolean?)
	if type(snap) ~= "table" then
		return
	end
	if full then
		table.clear(ClientState.Profile)
	end
	local keys = {}
	for k, v in snap do
		ClientState.Profile[k] = v
		table.insert(keys, k)
	end
	if type(snap.Settings) == "table" then
		for k, v in snap.Settings do
			(ClientState.Settings :: any)[k] = v
		end
		S.SettingsChanged:Fire(ClientState.Settings)
	end
	S.ProfileChanged:Fire(keys)
end)
Remotes.Get("Notify").OnClientEvent:Connect(function(kind: string, data: any)
	S.Toast:Fire(kind, if type(data) == "table" then data else {})
end)
Remotes.Get("HubActionResult").OnClientEvent:Connect(function(action: string, ok: boolean, info: any)
	S.HubActionResult:Fire(action, ok, info)
end)
Remotes.Get("WorldEventUpdate").OnClientEvent:Connect(function(state: any)
	S.WorldEvent:Fire(state)
end)
Remotes.Get("PlayerSaluted").OnClientEvent:Connect(function(source: Player, boosted: boolean)
	S.Saluted:Fire(source, boosted)
end)

local ctx = { State = ClientState, Remotes = Remotes, PerfStats = PerfStats, Modules = {} :: { [string]: any } }
function ctx.Get(name: string): any
	return ctx.Modules[name]
end

local loaded: { string } = {}
for _, name in ORDER do
	local ms = script.Parent:FindFirstChild(name)
	if ms and ms:IsA("ModuleScript") then
		local ok, mod = pcall(require, ms)
		if ok and type(mod) == "table" then
			ctx.Modules[name] = mod
			table.insert(loaded, name)
		else
			warn("[ClientBootstrap] failed to load " .. name .. ": " .. tostring(mod))
		end
	end
end

for _, name in loaded do
	local mod = ctx.Modules[name]
	if type(mod.Init) == "function" then
		local ok, err = pcall(mod.Init, ctx)
		if not ok then
			warn("[ClientBootstrap] Init failed " .. name .. ": " .. tostring(err))
		end
	end
end

for _, name in loaded do
	local mod = ctx.Modules[name]
	if type(mod.Start) == "function" then
		task.spawn(function()
			local ok, err = pcall(mod.Start, ctx)
			if not ok then
				warn("[ClientBootstrap] Start failed " .. name .. ": " .. tostring(err))
			end
		end)
	end
end

PerfStats.Start()
ClientState.Player:SetAttribute("ClientModules", table.concat(loaded, ","))
-- ask for a full snapshot in case the join snapshot raced the listeners above
Remotes.Get("HubAction"):FireServer("RequestSnapshot", nil)
