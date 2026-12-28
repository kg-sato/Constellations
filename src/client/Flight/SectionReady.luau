--!strict
-- SectionReady (2026-12-27): is a section of the sky whole on this device? The server sends the pieces of those his wings reach while he
-- stands in the hub (Systems/SectionAhead); here their models and pictures are fetched too, one section after the other, before he
-- sees them. Flight/WarpLaunch keeps its clouds shut until the section behind them is ready.
local ContentProvider = game:GetService("ContentProvider")

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ZonesConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig")) :: any

local SectionReady = {}

local fetched: { [number]: boolean } = {}

local function folder(zone: number): Instance?
	local sky = workspace:FindFirstChild("SkyCorridor")
	local decor = sky and sky:FindFirstChild("FloatingDecor")
	return if decor then decor:FindFirstChild("Zone_" .. zone) else nil
end

local function whole(zone: number): boolean
	local f = folder(zone)
	local pieces = f and f:GetAttribute("Pieces")
	return f ~= nil and (type(pieces) ~= "number" or #f:GetChildren() >= pieces)
end

function SectionReady.Is(zone: number): boolean
	return whole(zone) and fetched[zone] == true
end

task.spawn(function()
	while true do
		for zone = 1, #ZonesConfig.List do
			local f = folder(zone)
			if f and not fetched[zone] and whole(zone) then
				pcall(ContentProvider.PreloadAsync, ContentProvider, { f })
				fetched[zone] = true
			end
		end
		task.wait(0.5)
	end
end)

return SectionReady
