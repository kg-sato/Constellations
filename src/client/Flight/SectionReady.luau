--!strict
-- SectionReady (2026-12-27): is a section of the sky whole on this device? The server sends the pieces of those his wings reach while he
-- stands in the hub (Systems/SectionAhead); here their models and pictures are fetched too before he sees them, all sections at once and the
-- farthest first (2027-01-01: one after the other from section 1 on, the goal of a flight came last, and no flight could wait for it).
--   Here(zone)   its pieces are on this device     Is(zone)   and their models and pictures too: Flight/WarpLaunch goes by it
local ContentProvider = game:GetService("ContentProvider")

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ZonesConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig")) :: any

local SectionReady = {}

local fetched: { [number]: boolean } = {} -- false = on its way

local function folder(zone: number): Instance?
	local sky = workspace:FindFirstChild("SkyCorridor")
	local decor = sky and sky:FindFirstChild("FloatingDecor")
	return if decor then decor:FindFirstChild("Zone_" .. zone) else nil
end

function SectionReady.Here(zone: number): boolean
	local f = folder(zone)
	local pieces = f and f:GetAttribute("Pieces")
	return f ~= nil and (type(pieces) ~= "number" or #f:GetChildren() >= pieces)
end

function SectionReady.Is(zone: number): boolean
	return fetched[zone] == true and SectionReady.Here(zone)
end

task.spawn(function()
	while true do
		for zone = #ZonesConfig.List, 1, -1 do
			local f = folder(zone)
			if f and fetched[zone] == nil and SectionReady.Here(zone) then
				fetched[zone] = false
				task.spawn(function()
					pcall(ContentProvider.PreloadAsync, ContentProvider, { f })
					fetched[zone] = true
				end)
			end
		end
		task.wait(0.5)
	end
end)

return SectionReady
