--!strict
-- PreRoll (owner, 2026-12-31, asked about Roblox's notice "playtest pre-roll ads"): since 2026-12-15 Roblox may show a short video before a
-- free game, on phones first; no game can opt out (devforum.roblox.com/t/5032249). The player is in the server already and the scripts run,
-- but he sees and hears only the ad; Player.Presence says Loading until it is over. So whatever he has to see or hear waits for Wait:
-- the loading screen's way out and with it a newcomer's first film and his first seconds without hazards (LoadingScreen, LoadingReady), the
-- server's patience with a client that never asks for its first flight (FlightServer), and all sound (AudioController).
-- To try it in Studio: Player Emulator, Show Preroll Ad; or the workspace attribute QAAd = seconds since the start of Play.
local RunService = game:GetService("RunService")

local PreRoll = {}

local MAX = 90 -- s after which nobody waits any longer, whatever Presence says
local STUDIO = RunService:IsStudio()

function PreRoll.Playing(player: Player): boolean
	local test = if STUDIO then tonumber(workspace:GetAttribute("QAAd")) else nil
	return player.Presence == Enum.PlayerPresence.Loading or test ~= nil and workspace.DistributedGameTime < test
end

-- returns when the ad is over, at once without one. enough: gives up when it says so
function PreRoll.Wait(player: Player, enough: (() -> boolean)?)
	local stop = os.clock() + MAX
	while PreRoll.Playing(player) and player.Parent and os.clock() < stop and not (enough and enough()) do
		task.wait(0.1)
	end
end

return PreRoll
