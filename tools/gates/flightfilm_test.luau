-- Self-check of src/client/Cine/SectionRoutes.luau, the camera's ways HorizonFilm needs for every section with a first arrival
-- (python tools/studio_lock.py <name> -- python tools/studio.py luau tools/gates/flightfilm_test.luau)
local RS = game:GetService("ReplicatedStorage")
local Routes = require(game:GetService("StarterPlayer").StarterPlayerScripts.Cine.SectionRoutes:Clone())
local Zones = require(RS.Config.ZonesConfig)
local CorridorMath = require(RS.Shared.CorridorMath)
local function at(q)
	return CorridorMath.worldPos(q[1], q[2], q[3])
end
local z, shortest = 2, math.huge
while Zones.Get(z) do
	local zone, r = Zones.Get(z), assert(Routes[z], "no ways for section " .. z)
	assert(#r.Race == 6 and #r.View == 3 and #r.Look == 3 and #r.Land == 3 and #r.From == 3 and #r.Ways == 40 and r.Arc > 0, "section " .. z .. ": a way is not whole")
	for i = 2, 6 do
		assert(r.Race[i][1] > r.Race[i - 1][1], "section " .. z .. ": the race turns back at point " .. i)
	end
	assert(r.Race[6][1] <= zone.EndS - zone.StartS, "section " .. z .. ": the race leaves the section")
	for _, way in { r.Race, r.View } do -- the plan: every shot moves
		shortest = math.min(shortest, (at(way[#way]) - at(way[1])).Magnitude)
	end
	z += 1
end
assert(z > 12, "sections end at " .. z - 1)
assert(shortest > 60, "a shot that hardly moves: " .. shortest)
return "FLIGHTFILM OK " .. (z - 2) .. " sections, shortest way " .. math.floor(shortest) .. " studs"
