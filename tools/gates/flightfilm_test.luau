-- Self-check of src/client/Cine/SectionRoutes.luau, the camera's ways the flight films need for every section
-- (python tools/studio_lock.py <name> -- python tools/studio.py luau tools/gates/flightfilm_test.luau)
local RS = game:GetService("ReplicatedStorage")
local Routes = require(game:GetService("StarterPlayer").StarterPlayerScripts.Cine.SectionRoutes:Clone())
local Zones = require(RS.Config.ZonesConfig)
local CorridorMath = require(RS.Shared.CorridorMath)
local z, shortest = 1, math.huge
while Zones.Get(z) do
	local zone, r = Zones.Get(z), assert(Routes[z], "no ways for section " .. z)
	assert(#r.Show.Pass == 4 and #r.Show.Mid == 3, "section " .. z .. ": the opening's piece")
	if z > 1 then
		assert(#r.Race == 6 and #r.Climb == 3 and #r.Top == 3 and #r.Land == 3, "section " .. z .. ": New horizon's ways")
		for i = 2, 6 do
			assert(r.Race[i][1] > r.Race[i - 1][1], "section " .. z .. ": the race turns back at point " .. i)
		end
		assert(r.Race[6][1] <= zone.EndS - zone.StartS, "section " .. z .. ": the race leaves the section")
	end
	for _, way in { r.Race, r.Climb, r.Show.Pass } do -- the plan: every shot moves
		local a, b = way[1], way[#way]
		shortest = math.min(shortest, (CorridorMath.worldPos(b[1], b[2], b[3]) - CorridorMath.worldPos(a[1], a[2], a[3])).Magnitude)
	end
	z += 1
end
assert(shortest > 60, "a shot that hardly moves: " .. shortest)
return "FLIGHTFILM OK " .. (z - 1) .. " sections, shortest way " .. math.floor(shortest) .. " studs"
