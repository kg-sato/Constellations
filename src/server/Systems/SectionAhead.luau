--!strict
-- SectionAhead (owner, 2026-12-27: "because your going so fast the map begins to load slowly so theres a section / a moment where
-- everything is blank"). The map is streamed: only about 1,000 studs round a player are on his device, and a section he has not
-- been to in this session is empty but for its gates. A fast flight goes through that in less than two seconds. So the sections his
-- wings will take him through load while he still stands in the hub: each piece of them is kept on his device
-- (Model.AddPersistentPlayer; for everybody else they stay as they are). What his wings no longer pass is let go again.
-- 2027-01-01: the last BEFORE sections before his start too: the warp launch dashes through them (Flight/WarpLaunch). None in Performance Mode: its tunnel
-- of light looks full without them.
-- Each section's folder says how many pieces it has (attribute "Pieces"), so the client knows when it is whole (Flight/SectionReady).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ZonesConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig")) :: any
local CorridorMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CorridorMath")) :: any

local SectionAhead = {}

local EVERY = 1.5 -- seconds between two looks at what his wings reach
local BATCH = 25 -- pieces a frame
local BEFORE = 2
local OPENING = { 1, 2, 3, 5, 7, 12 } -- the sections a new player's first film flies through (Cine/OpeningRoute)

local held: { [Player]: { [number]: boolean } } = {}

local function folder(zone: number): Instance?
	local sky = workspace:FindFirstChild("SkyCorridor")
	local decor = sky and sky:FindFirstChild("FloatingDecor")
	return if decor then decor:FindFirstChild("Zone_" .. zone) else nil
end

local function hold(player: Player, zone: number, on: boolean)
	local f = folder(zone)
	for i, m in if f then f:GetChildren() else {} do
		if m:IsA("Model") and m.ModelStreamingMode == Enum.ModelStreamingMode.PersistentPerPlayer then
			if on then
				m:AddPersistentPlayer(player)
			else
				m:RemovePersistentPlayer(player)
			end
			if i % BATCH == 0 then
				task.wait()
				if player.Parent ~= Players then
					return
				end
			end
		end
	end
end

-- a launch: what stands round the place a warp sets him down at, obstacles and all, is sent while he is still on his way there; and when it goes
-- elsewhere than his best one (less power), its sections at once
function SectionAhead.Flight(player: Player, from: number, to: number)
	if from > 0 then
		task.spawn(pcall, player.RequestStreamAroundAsync, player, CorridorMath.worldPos(from), 10)
	end
	local has = held[player] or {}
	held[player] = has
	for zone = ZonesConfig.ZoneAt(from), math.min(#ZonesConfig.List, ZonesConfig.ZoneAt(to) + 1) do
		if not has[zone] then
			has[zone] = true
			hold(player, zone, true)
		end
	end
end

-- reach(player) -> from, to: the corridor distances of the farthest flight he can start now, nil = not known yet; few = his device is in Performance Mode
function SectionAhead.Start(reach: (Player) -> (number?, number?, boolean?))
	for zone = 1, #ZonesConfig.List do
		local f = folder(zone)
		if f then
			for _, m in f:GetChildren() do
				if m:IsA("Model") and m.ModelStreamingMode == Enum.ModelStreamingMode.Atomic then
					m.ModelStreamingMode = Enum.ModelStreamingMode.PersistentPerPlayer
				end
			end
			f:SetAttribute("Pieces", #f:GetChildren())
		end
	end
	Players.PlayerRemoving:Connect(function(player)
		held[player] = nil
	end)
	task.spawn(function()
		while true do
			for _, player in Players:GetPlayers() do
				local from, to, few = reach(player)
				if from and to then
					local want: { [number]: boolean } = {}
					for zone = math.max(1, ZonesConfig.ZoneAt(from) - (if few then 0 else BEFORE)), math.min(#ZonesConfig.List, ZonesConfig.ZoneAt(to) + 1) do
						want[zone] = true
					end
					if player:GetAttribute("IntroPending") == true then
						for _, zone in OPENING do
							want[zone] = true
						end
					end
					local has = held[player] or {}
					held[player] = has
					for zone in want do
						if not has[zone] then
							has[zone] = true
							hold(player, zone, true)
						end
					end
					for zone in table.clone(has) do
						if not want[zone] and player:GetAttribute("ActiveState") == "Hub" then
							has[zone] = nil
							hold(player, zone, false)
						end
					end
				end
			end
			task.wait(EVERY)
		end
	end)
end

return SectionAhead
