--!strict
-- ClientBootstrap (Wave 0, FROZEN): hydrates ClientState from server remotes, then loads client controllers in ORDER.
-- Each controller is a ModuleScript sibling returning { Init: (ctx) -> ()?, Start: (ctx) -> ()? }.
-- Init runs synchronously (create UI, connect signals; no yields); Start runs in its own thread. Missing modules are
-- skipped (later waves add them). ctx.Get(name) returns another loaded controller or nil.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

-- Day 2 P9 race fix (owner change; the module contract is unchanged): this LocalScript can start while PlayerScripts
-- is still being filled. A 2-player soak caught a client that loaded only 2 of the 9 controllers and none of the UI
-- modules, so it never launched. Wait for the initial replication and for every StarterPlayerScripts descendant to be
-- copied here (bounded: a slow join still loads what has arrived, and says what is missing).
if not game:IsLoaded() then
	game.Loaded:Wait()
end
-- The loading screen first (owner, 2026-12-29: its clouds and glow came too late): measured in Studio, the modules below and the pictures
-- they ask for kept its own waiting for seconds. So they start when its pictures are here (LoadingScreen's LoadingArt), 3 s at most
local me, from = game:GetService("Players").LocalPlayer, os.clock()
while me:GetAttribute("LoadingArt") == false and os.clock() - from < 3 do
	task.wait()
end
local template = game:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts")
local function notCopied(): { string } -- template paths with no copy here (PlayerScripts also holds Roblox's own scripts)
	local out = {}
	if not template then
		return out
	end
	for _, d in template:GetDescendants() do
		local path, p = {}, d
		while p and p ~= template do
			table.insert(path, 1, p.Name)
			p = p.Parent
		end
		local cur: Instance? = script.Parent
		for _, name in path do
			cur = cur and cur:FindFirstChild(name)
		end
		if not cur then
			table.insert(out, table.concat(path, "."))
		end
	end
	return out
end
local copyDeadline = os.clock() + 20
local gaps = notCopied()
while #gaps > 0 and os.clock() < copyDeadline do
	task.wait(0.1)
	gaps = notCopied()
end
if #gaps > 0 then
	warn("[ClientBootstrap] PlayerScripts still missing after 20 s: " .. table.concat(gaps, ", "))
end

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Remotes = require(Shared:WaitForChild("Remotes"))
local PerfStats = require(Shared:WaitForChild("PerfStats"))
local ClientState = require(script.Parent:WaitForChild("ClientState"))
local FXKit = require(script.Parent:WaitForChild("Flight"):WaitForChild("FXKit")) :: any

local ORDER = {
	"PerformanceMode", -- first, so all that answers SettingsChanged finds the mode already switched
	"AudioController",
	"CameraController",
	"PetVisualController",
	"CorridorVFXClient",
	"CutsceneClient",
	"Cinematics",
	"FlightClient",
	"HUDController",
	"DynamicHUDController",
	"TutorialClient",
	"TrainingClient", -- Day 14: the Flap Training minigame (Day 15: at the own plot)
	"ChatTag", -- the tags before a name in the chat: best section, VIP
}

-- one a frame, so the loading screen moves on meanwhile. They only load here: nothing listens yet, and the loops below find them ready
for _, name in ORDER do
	local ms = script.Parent:FindFirstChild(name)
	if ms and ms:IsA("ModuleScript") then
		pcall(require, ms) -- a fault is reported below
		task.wait()
	end
end

-- server -> client plumbing (before controllers load, so queued events are not lost)
local S = ClientState.Signals
-- Roblox's own Reduced Motion switches our Reduce Shakes on (camera shake, roll, flashes and FOV punches; nothing else since 2027-01-01), until he uses our
-- switch in this session
local function robloxMotion()
	if GuiService.ReducedMotionEnabled and not ClientState.MotionChosen then
		(ClientState.Settings :: any).ReducedMotion = true
	end
end
robloxMotion()
GuiService:GetPropertyChangedSignal("ReducedMotionEnabled"):Connect(function()
	robloxMotion()
	S.SettingsChanged:Fire(ClientState.Settings)
end)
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
		if snap.Settings.PerfBy == "Auto" and not FXKit.Phone then -- it came on by itself on this player's phone: not here
			(ClientState.Settings :: any).LowEffects = false
		end
		robloxMotion()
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
	ClientState.WorldEvent = state -- the one a joining player gets comes before the modules listen: they read it when they start
	S.WorldEvent:Fire(state)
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

-- the airship at its pier (2026-12-25); ORDER only knows modules beside this script
do
	local ok, dock = pcall(require, (script.Parent:WaitForChild("Flight"):WaitForChild("AirshipDock", 10) :: any))
	if ok then
		ctx.Modules.AirshipDock = dock
		table.insert(loaded, "AirshipDock")
	else
		warn("[ClientBootstrap] AirshipDock failed to load: " .. tostring(dock))
	end
end
for _, name in loaded do
	local mod = ctx.Modules[name]
	if type(mod.Init) == "function" then
		local ok, err = xpcall(mod.Init, debug.traceback, ctx)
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
