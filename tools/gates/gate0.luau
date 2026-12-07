-- Gate 0 (Edit datamodel): frozen contract checks. Requires fresh clones of Config + Shared so Edit-mode require
-- caching never serves stale sources. python tools/studio.py luau tools/gates/gate0.luau
local RS = game:GetService("ReplicatedStorage")
local tmp = Instance.new("Folder")
tmp.Name = "Gate0Tmp"
RS.Config:Clone().Parent = tmp
RS.Shared:Clone().Parent = tmp
tmp.Parent = game:GetService("ServerStorage")

local out, fails = {}, 0
local function check(name, ok, detail)
	table.insert(out, (ok and "PASS " or "FAIL ") .. name .. (detail and (" | " .. detail) or ""))
	if not ok then
		fails += 1
	end
end

local okAll, err = pcall(function()
	local PetsConfig = require(tmp.Config.PetsConfig)
	local WingsConfig = require(tmp.Config.WingsConfig)
	local ZonesConfig = require(tmp.Config.ZonesConfig)
	local WorldConfig = require(tmp.Config.WorldConfig)
	local EventsConfig = require(tmp.Config.EventsConfig)
	local ShopConfig = require(tmp.Config.ShopConfig)
	local LuckMath = require(tmp.Shared.LuckMath)
	local CorridorMath = require(tmp.Shared.CorridorMath)
	local SpawnPlan = require(tmp.Shared.SpawnPlan)
	local Remotes = require(tmp.Shared.Remotes)
	require(tmp.Shared.Signal)
	require(tmp.Shared.PerfStats)
	require(tmp.Shared.AudioConfig)

	check("24 V1 pets", #PetsConfig.List == 24, tostring(#PetsConfig.List))
	local perSection, ids, refs = {}, {}, {}
	for _, p in PetsConfig.List do
		perSection[p.Section] = (perSection[p.Section] or 0) + 1
		ids[p.Id] = true
		for _, r in p.Refs do
			local num = tonumber(r:match("REF%-(%d+)"))
			table.insert(refs, num)
		end
		check("pet rarity known " .. p.Id, PetsConfig.Rarities[p.Rarity] ~= nil)
	end
	local s4 = true
	for sec = 1, 6 do
		s4 = s4 and perSection[sec] == 4
	end
	check("4 pets per section x 6", s4)
	table.sort(refs)
	check("pet refs REF-104..151 contiguous", #refs == 48 and refs[1] == 104 and refs[48] == 151)
	check("6 wing tiers", #WingsConfig.List == 6)
	for i, w in WingsConfig.List do
		check("wing tier index " .. i, w.Tier == i)
	end
	check("6 sections", #ZonesConfig.List == 6)
	local prevEnd = 0
	for i, z in ZonesConfig.List do
		check("zone contiguous " .. i, z.StartS == prevEnd and z.EndS > z.StartS)
		prevEnd = z.EndS
		local gz = CorridorMath.groundZ(z.EndS)
		check("zone ground Z " .. i, math.abs(gz - z.GroundZEnd) <= 2, string.format("%.1f vs %d", gz, z.GroundZEnd))
	end
	check("corridor ends at 2700", prevEnd == 2700)
	check("8 plots", #WorldConfig.Plots == 8)
	local xs = {}
	for i, p in WorldConfig.Plots do
		xs[i] = string.format("(%d,%d)", p.Center.X, p.Center.Z)
	end
	check("plot coords", WorldConfig.Plots[1].Center.X == -85 and WorldConfig.Plots[5].Center.X == 85 and WorldConfig.Plots[4].Center.Z == 101, table.concat(xs, " "))
	local rs, ss = 0, 0
	for _, r in PetsConfig.Rarities do
		rs += r.Chance
	end
	for _, s in PetsConfig.Sizes do
		ss += s.Chance
	end
	check("rarity chances sum 1", math.abs(rs - 1) < 1e-9, string.format("%.10f", rs))
	check("size chances sum 1", math.abs(ss - 1) < 1e-9, string.format("%.10f", ss))
	for zone = 1, 6 do
		for _, L in { 1, 2, 5, 10 } do
			local t = LuckMath.GetZoneTable(zone, L)
			local sum = 0
			for _, r in t do
				sum += r.chance
				assert(ids[r.speciesId], "unknown species " .. r.speciesId)
			end
			if L == 1 or L == 10 then
				check(string.format("zone %d luck %d odds sum 1", zone, L), math.abs(sum - 1) < 1e-9, string.format("%d rarities %.10f", #t, sum))
			end
		end
	end
	-- monotonic: more luck never lowers the top-tier chance
	local lo, hi = LuckMath.GetZoneTable(6, 1), LuckMath.GetZoneTable(6, 10)
	check("luck raises Secret chance", hi[#hi].chance > lo[#lo].chance, string.format("%.6f -> %.6f", lo[#lo].chance, hi[#hi].chance))
	local items, byId = SpawnPlan.Build(12345)
	local items2 = SpawnPlan.Build(12345)
	check("SpawnPlan deterministic", items == items2 and byId.R1 ~= nil and byId.P1 ~= nil, #items .. " items")
	check("storm clouds", #SpawnPlan.StormClouds() == 38, tostring(#SpawnPlan.StormClouds()))
	local n = 0
	for _ in Remotes.Manifest do
		n += 1
	end
	check("remotes manifest", n == 15, tostring(n))
	local maxS, baseMaxS = LuckMath.FlightBudget(1, 1, "Good", 0, 0)
	check("tier1 full power reaches end of S1", math.abs(baseMaxS - 300) < 1e-6, string.format("%.1f @ %.0f s/s", baseMaxS, maxS))
	local _, b6 = LuckMath.FlightBudget(6, 1, "Perfect", 1e9, 0)
	check("tier6 perfect reaches 2700", b6 >= 2700 - 1e-6, string.format("%.1f", b6))
	check("no shop eggs", ShopConfig.Eggs == nil)
	check("pity max", EventsConfig.PityMax > 0)
end)
if not okAll then
	fails += 1
	table.insert(out, "FAIL exception " .. tostring(err))
end
tmp:Destroy()
return string.format("GATE0 %s (%d fails)\n%s", fails == 0 and "PASS" or "FAIL", fails, table.concat(out, "\n"))
