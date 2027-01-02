--!strict
-- OffSwitch (2027-01-02, release audit): switches things off while the game runs, without publishing and without sending anybody out. The owner
-- writes names with commas into the config "Off" on Roblox's site, and every server has it within about a minute (how, and all the names:
-- docs/CONTRACTS.md, "The off-switch"). Asked where all of a kind goes through: HubServer.dispatch (every hub action), MonetizationServer
-- onPromptPurchase (every purchase window) and EventServer (every event as it starts). A receipt that still comes in is always honoured.
-- While the config cannot be read everything is on. "Frost" is all of Frostfall: EventsConfig.FrostState reads it as the workspace attribute FrostOff.
local RETRY = 30 -- s
local KEEP = { RequestSnapshot = true, ReturnToHub = true, ChooseRescue = true, SetSettings = true } -- without these he is stuck or sees nothing

local OffSwitch = {}
OffSwitch.WORDS = "This is resting for a moment" -- what he is told

local off: { [string]: boolean } = {}

-- big or small letters, blanks and empty places do not matter
function OffSwitch.Read(text: any)
	table.clear(off)
	local names = {}
	for name in string.gmatch(if type(text) == "string" then text else "", "[%w_]+") do
		off[string.lower(name)] = true
		table.insert(names, name)
	end
	workspace:SetAttribute("FrostOff", off.frost)
	if #names > 0 then
		print("[OffSwitch] switched off: " .. table.concat(names, ", "))
	end
end

function OffSwitch.Is(name: string): boolean
	return off[string.lower(name)] == true and not KEEP[name]
end

function OffSwitch.Start(_c: any)
	while true do
		local ok, config = pcall(function(): any
			return (game:GetService("ConfigService") :: any):GetConfigAsync()
		end)
		if ok then
			config.UpdateAvailable:Connect(function()
				config:Refresh()
				OffSwitch.Read(config:GetValue("Off"))
			end)
			OffSwitch.Read(config:GetValue("Off"))
			return
		end
		warn(`[OffSwitch] Roblox's configs cannot be read, everything stays on: {config}`)
		task.wait(RETRY)
	end
end

return OffSwitch
