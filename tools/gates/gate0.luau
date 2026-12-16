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
	local PedestalPlan = require(tmp.Shared.PedestalPlan)
	require(tmp.Shared.Signal)
	require(tmp.Shared.PerfStats)
	require(tmp.Shared.AudioConfig)

	-- Day 16: sections 7-9 brought 12 more pets, 3 wing tiers and a 7,500-stud corridor
	check("36 pets", #PetsConfig.List == 36, tostring(#PetsConfig.List))
	local perSection, ids, refs = {}, {}, {}
	for _, p in PetsConfig.List do
		perSection[p.Section] = (perSection[p.Section] or 0) + 1
		ids[p.Id] = true
		for _, r in p.Refs do
			local num = tonumber(r:match("REF%-(%d+)"))
			if p.Section <= 6 then
				table.insert(refs, num)
			else
				check("pet ref in REF-198..215 " .. p.Id, num ~= nil and num >= 198 and num <= 215)
			end
		end
		check("pet rarity known " .. p.Id, PetsConfig.Rarities[p.Rarity] ~= nil)
	end
	local s4 = true
	for sec = 1, 9 do
		s4 = s4 and perSection[sec] == 4
	end
	check("4 pets per section x 9", s4)
	table.sort(refs)
	check("pet refs REF-104..151 contiguous", #refs == 48 and refs[1] == 104 and refs[48] == 151)
	check("9 wing tiers", #WingsConfig.List == 9)
	for i, w in WingsConfig.List do
		check("wing tier index " .. i, w.Tier == i)
	end
	check("9 sections", #ZonesConfig.List == 9)
	local prevEnd = 0
	for i, z in ZonesConfig.List do
		check("zone contiguous " .. i, z.StartS == prevEnd and z.EndS > z.StartS)
		prevEnd = z.EndS
	end
	check("corridor ends at 7500", prevEnd == 7500 and ZonesConfig.CORRIDOR_LENGTH == 7500 and CorridorMath.LENGTH == 7500)
	-- Day 3 1.5x stretch: same reward per run. Old (Day 2) ends, rates and pickup amounts; new = 1.5x length, 2/3 rates.
	local OLD = {
		{ 300, 0.5, 0.05, 25 }, { 650, 1.5, 0.12, 0.10 }, { 1050, 4, 0.3, 400 },
		{ 1550, 10, 0.7, 0.15 }, { 2100, 25, 1.6, 12000 }, { 2700, 60, 3.5, 0.25 },
	}
	local refT = { 7.5, 9.75, 11.25, 12.9, 14.25, 15.0, 17.2, 18.5, 19.8 }
	local clouds = { 0, 6, 10, 12, 14, 15, 16, 17, 18 }
	-- sections 7-9 have no Day 2 values: their ends and pickup totals as set on Day 16
	local NEW = { [7] = { 5100 / 1.5, 0, 0, 90000 }, [8] = { 6250 / 1.5, 0, 0, 0.30 }, [9] = { 7500 / 1.5, 0, 0, 1.2e6 } }
	for i, z in ZonesConfig.List do
		local o = OLD[i] or NEW[i]
		check("zone " .. i .. " end x1.5", math.abs(z.EndS - o[1] * 1.5) < 1e-6, tostring(z.EndS))
		-- Day 11: landing pay follows the new balance (tools/playtest_sim.py); a deeper section always pays more
		local before = ZonesConfig.List[i - 1]
		check("zone " .. i .. " pays more than the one before", before == nil or z.StardustPerStud > before.StardustPerStud and z.WingPowerPerStud > before.WingPowerPerStud)
		check("zone " .. i .. " pickups per run kept", math.abs(z.Pickup.Amount * SpawnPlan.PICKUPS_PER_ZONE - o[4] * 2) < 1e-6,
			string.format("%d x %.4f", SpawnPlan.PICKUPS_PER_ZONE, z.Pickup.Amount))
		check("zone " .. i .. " RefFlightTime", z.RefFlightTime == refT[i] and z.StormClouds == clouds[i])
		if z.Pickup.Effect == "Stardust" then -- what the server pays: whole Stardust with the fraction carried
			for _, mult in { 1, 2 } do
				local paid, carry = 0, 0
				for _ = 1, SpawnPlan.PICKUPS_PER_ZONE do
					local whole
					whole, carry = SpawnPlan.payPickup(z.Pickup.Amount * mult, carry)
					paid += whole
				end
				check("zone " .. i .. " pickup Stardust paid x" .. mult, paid == o[4] * 2 * mult, tostring(paid))
			end
		end
	end
	check("no GroundBiomes in workspace", workspace:FindFirstChild("GroundBiomes") == nil)
	check("no ground slab API", CorridorMath.groundZ == nil and ZonesConfig.GROUND_Y == nil)
	local stam = { 7.5, 9.75, 11.25, 12.9, 14.25, 15.0, 17.2, 18.5, 19.8 }
	local speed = { 60, 100, 140, 180, 220, 250, 290, 330, 370 }
	for i, w in WingsConfig.List do
		check("wing " .. i .. " stamina x1.5, speed kept", w.StaminaSeconds == stam[i] and w.Speed == speed[i])
	end
	-- Day 11 ladders, modifiers and settings
	local SettingsConfig = require(tmp.Config.SettingsConfig)
	for _, l in ShopConfig.Ladders do
		check("ladder " .. l.Key .. " has one value more than prices", #l.Values == #l.Costs + 1)
		for n = 1, #l.Costs do
			check("ladder " .. l.Key .. " " .. n .. " goes up", l.Values[n + 1] > l.Values[n] and l.Costs[n] > (l.Costs[n - 1] or 0))
		end
		local v, n, cost, nextValue = ShopConfig.LadderValue(l.Key, {})
		check("ladder " .. l.Key .. " starts at level 0", v == l.Values[1] and n == 0 and cost == l.Costs[1] and nextValue == l.Values[2])
		local top, m, none = ShopConfig.LadderValue(l.Key, { [l.Key] = 999 })
		check("ladder " .. l.Key .. " stops at the top", top == l.Values[#l.Values] and m == #l.Costs and none == nil)
	end
	check("merging 3 pets never loses income", PetsConfig.Sizes.Giant.IncomeMult >= 3 and PetsConfig.Sizes.Colossal.IncomeMult >= 3 * PetsConfig.Sizes.Giant.IncomeMult)
	local plain, buffed = PetsConfig.EquipStatsFor("SkyChick"), PetsConfig.EquipStatsFor("SkyChick", "Giant", "Golden")
	check("size and modifier raise the flying pet's stats", math.abs(buffed.Luck / plain.Luck - PetsConfig.Sizes.Giant.StatMult * PetsConfig.Mutations.Golden.StatMult) < 1e-9)
	check("the pet's scale works like its size name", PetsConfig.EquipStatsFor("SkyChick", 1.75, "Golden").Luck == buffed.Luck)
	check("settings refuse wrong values", SettingsConfig.Clean("MusicVolume", 0 / 0) == nil and SettingsConfig.Clean("MusicVolume", 9) == 1
		and SettingsConfig.Clean("DropAlerts", "x") == nil and SettingsConfig.Clean("ShowMyPet", 1) == nil and SettingsConfig.Clean("Nope", true) == nil)
	for k, v in SettingsConfig.Defaults do
		check("setting " .. k .. " accepts its default", k == "MusicOn" or SettingsConfig.Clean(k, v) == v)
	end
	check("8 plots", #WorldConfig.Plots == 8)
	local xs = {}
	for i, p in WorldConfig.Plots do
		xs[i] = string.format("(%d,%d)", p.Center.X, p.Center.Z)
	end
	check("plot coords", WorldConfig.Plots[1].Center == Vector3.new(-66, 1, -58) and WorldConfig.Plots[2].Center.X == 66 and WorldConfig.Plots[8].Center == Vector3.new(69, 1, 38), table.concat(xs, " "))
	local hubC, floorC, floorH, ph = WorldConfig.Hub, WorldConfig.Hub.FloorCenter, WorldConfig.Hub.FloorSize / 2, WorldConfig.PLOT_SIZE.X / 2
	local fits = #WorldConfig.PedestalLayout == WorldConfig.PEDESTALS_PER_PLOT
	for i, a in WorldConfig.Plots do
		local dx, dz = a.Center.X - floorC.X, a.Center.Z - floorC.Z
		fits = fits and math.abs(dx) + ph <= floorH.X - 2 and math.abs(dz) + ph <= floorH.Z - 2
		local px, pz = math.max(0, math.abs(hubC.LaunchPad.X - a.Center.X) - ph), math.max(0, math.abs(hubC.LaunchPad.Z - a.Center.Z) - ph)
		fits = fits and math.sqrt(px * px + pz * pz) >= hubC.LaunchPadRadius + 6
		for j = i + 1, #WorldConfig.Plots do
			local b = WorldConfig.Plots[j].Center
			fits = fits and (math.abs(a.Center.X - b.X) >= 2 * ph or math.abs(a.Center.Z - b.Z) >= 2 * ph)
		end
	end
	check("plots on the floor, apart, clear of the pad", fits)
	local rs, ss = 0, 0
	for _, r in PetsConfig.Rarities do
		rs += r.Chance
	end
	for _, s in PetsConfig.Sizes do
		ss += s.Chance
	end
	-- Day 17: Chance is a base weight renormalised per section window, so it need not sum to 1; it must fall with tier
	local falls = #PetsConfig.RarityOrder == 13
	for i = 2, #PetsConfig.RarityOrder do
		local a, b = PetsConfig.Rarities[PetsConfig.RarityOrder[i - 1]], PetsConfig.Rarities[PetsConfig.RarityOrder[i]]
		falls = falls and b.Tier == i and b.Chance < a.Chance and b.IncomeMult > a.IncomeMult and b.Bg ~= nil
	end
	check("13 rarities, chance falls and income rises with tier", falls, string.format("sum %.4f", rs))
	local win = PetsConfig.InWindow
	check("windows: 1-4 Common, 5-8 Uncommon+, 9-12 Epic+ Sacred..Celestial, 13+ Legendary+, Secret everywhere",
		win(4, "Common") and not win(5, "Common") and win(5, "Uncommon") and not win(9, "Rare") and win(9, "Epic") and win(9, "Sacred")
			and not win(8, "Sacred") and win(12, "Celestial") and not win(12, "Eternal") and win(13, "Supreme") and not win(13, "Epic")
			and win(1, "Secret") and win(16, "Secret"), "")
	check("size chances sum 1", math.abs(ss - 1) < 1e-9, string.format("%.10f", ss))
	for zone = 1, #ZonesConfig.List do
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
	local none1 = LuckMath.RollChance(LuckMath.GetZoneTable(1, 1), LuckMath.ZonePool(1).Common, "Normal", "None")
	check("1 in N: common normal in section 1", math.abs(none1 - 0.55 / 0.98 * PetsConfig.Sizes.Normal.Chance * LuckMath.MutationChance("None")) < 1e-9 and LuckMath.FormatOneIn(1 / none1) == "3.1", LuckMath.FormatOneIn(1 / none1))
	local best = LuckMath.RollChance(lo, LuckMath.ZonePool(6).Secret, "Colossal", "Cosmic")
	local w6 = 0
	for rarity in LuckMath.ZoneSpecies(6) do
		w6 += PetsConfig.Rarities[rarity].Chance
	end
	check("1 in N: Secret Colossal Cosmic (section 6 window)", math.abs(best - PetsConfig.Rarities.Secret.Chance / w6 * PetsConfig.Sizes.Colossal.Chance * LuckMath.MutationChance("Cosmic")) < 1e-12 and LuckMath.FormatOneIn(1 / best) == "25M", LuckMath.FormatOneIn(1 / best))
	local shownC, shownS = LuckMath.ShownOneIn(nil, { Rarity = "Common" }), LuckMath.ShownOneIn(nil, { Rarity = "Secret", SizeTier = "Normal", MutMod = "None" })
	local shownBig = LuckMath.ShownOneIn(nil, { Rarity = "Secret", SizeTier = "Colossal", MutMod = "Cosmic" })
	check("shown 1 in N: 100x the rarity's base (Common 182, Secret 1M), size and mutation on top", math.abs(shownC - 100 / 0.55) < 1e-6 and math.abs(shownS - 1e6) < 1e-3
		and math.abs(shownBig - 1e6 * PetsConfig.Sizes.Normal.Chance / PetsConfig.Sizes.Colossal.Chance * LuckMath.MutationChance("None") / LuckMath.MutationChance("Cosmic")) < 1, string.format("%.0f %.0f %s", shownC, shownS, LuckMath.FormatOneIn(shownBig)))
	check("1 in N: text", LuckMath.FormatOneIn(999.7) == "1K" and LuckMath.FormatOneIn(1) == "1" and LuckMath.FormatOneIn(25340) == "25.3K" and LuckMath.FormatOneIn(120000) == "120K", LuckMath.FormatOneIn(999.7) .. " " .. LuckMath.FormatOneIn(25340) .. " " .. LuckMath.FormatOneIn(120000))
	for _, ev in { false, "Storm" } do
		local e = if ev then ev else nil
		local sum = LuckMath.MutationChance("None", e) + (if ev then LuckMath.MutationChance(ev, e) else 0)
		for _, v in PetsConfig.Variants do
			sum += LuckMath.MutationChance(v.Id, e)
		end
		check("mutation chances sum 1, event " .. tostring(ev), math.abs(sum - 1) < 1e-9, tostring(sum))
	end
	check("luck raises Secret chance", hi[#hi].chance > lo[#lo].chance, string.format("%.6f -> %.6f", lo[#lo].chance, hi[#hi].chance))
	local items, byId = SpawnPlan.Build(12345)
	local items2 = SpawnPlan.Build(12345)
	check("SpawnPlan deterministic", items == items2 and byId.R1 ~= nil and byId.P1 ~= nil, #items .. " items")
	check("storm clouds", #SpawnPlan.StormClouds() == 57 + 16 + 17 + 18, tostring(#SpawnPlan.StormClouds()))
	check("3 pickups per zone", SpawnPlan.PICKUPS_PER_ZONE == 3)
	local n = 0
	for _ in Remotes.Manifest do
		n += 1
	end
	check("remotes manifest", n == 15, tostring(n))
	local maxS, baseMaxS = LuckMath.FlightBudget(1, 1, "Good", 0, 0)
	check("tier1 full power reaches end of S1 (450)", math.abs(baseMaxS - 450) < 1e-6, string.format("%.1f @ %.0f s/s", baseMaxS, maxS))
	local _, b6 = LuckMath.FlightBudget(6, 1, "Perfect", 1e9, 0)
	check("tier6 perfect reaches 4050", b6 >= 4050 - 1e-6, string.format("%.1f", b6))
	local _, b9 = LuckMath.FlightBudget(9, 1, "Perfect", 1e9, 0)
	check("tier9 perfect reaches 7500", b9 >= 7500 - 1e-6, string.format("%.1f", b9))
	for t = 7, 9 do -- each new tier's own full-power flight ends inside its own section, like tiers 1-6
		local _, bt = LuckMath.FlightBudget(t, 1, "Good", 0, 0)
		check("tier" .. t .. " good reaches into section " .. t, ZonesConfig.ZoneAt(bt) == t, string.format("%.1f", bt))
	end
	check("no shop eggs", ShopConfig.Eggs == nil)
	check("pity max", EventsConfig.PityMax > 0)
	-- Day 10: the pen
	local pen = WorldConfig.Pen
	local nests = type(pen) == "table"
	for _, slot in WorldConfig.PedestalLayout do
		nests = nests and math.abs(slot.U) <= 17.5 and math.abs(slot.V) <= 17.5 and slot.Bay == WorldConfig.PedestalLayout[1].Bay
			and math.abs(slot.U) - pen.Nest / 2 > pen.HalfX
	end
	check("pen: nests inside the fence, outside the walk zone, equal bays", nests)
	-- Day 9: automatic pedestals
	local bag = {}
	for i, id in { "SkyChick", "WindBunny", "CloudPuppy", "GoldenRobin", "CloudSlime", "PrismFox", "SkyUnicorn", "RainbowPegasus", "SparkWolf", "ThunderOwl" } do
		bag["p" .. i] = { SpeciesId = id, SizeTier = "Normal", MutMod = "None" }
	end
	bag.big = { SpeciesId = "SkyChick", SizeTier = "Colossal", MutMod = "Cosmic" } -- 36x a Sky Chick
	bag.nebula = { SpeciesId = "NebulaDragon", SizeTier = "Normal", MutMod = "None" }
	bag.mystery = { SpeciesId = "NotAPet", SizeTier = "Normal" }
	local plan = PedestalPlan.Plan(bag, "nebula", 4)
	local have = table.concat(plan, ",")
	local top4 = {}
	for uid, pet in bag do
		if uid ~= "nebula" and uid ~= "mystery" then
			table.insert(top4, { uid, LuckMath.PedestalIncome(pet, 0, 0) })
		end
	end
	table.sort(top4, function(a, b)
		return a[2] > b[2]
	end)
	local right = #plan == 10 and plan[5] == "" and plan[10] == ""
	local widest, widestUid = 0, ""
	for k = 1, 4 do
		right = right and bag[plan[k]] ~= nil and LuckMath.PedestalIncome(bag[plan[k]], 0, 0) >= top4[4][2]
		if right and PedestalPlan.Need(bag[plan[k]]) > widest then
			widest, widestUid = PedestalPlan.Need(bag[plan[k]]), plan[k]
		end
	end
	check("pedestals: top 4 earners, equipped pet out, widest first", right and plan[1] == widestUid and not table.find(plan, "nebula"), have)
	check("pedestals: same answer twice, empty bag, all ten", table.concat(PedestalPlan.Plan(bag, "nebula", 4), ",") == have
		and table.concat(PedestalPlan.Plan({}, nil, 4), "") == "" and not table.find(PedestalPlan.Plan(bag, nil, 10), ""))
	for _, def in PetsConfig.List do
		if not PetsConfig.Footprint[def.Id] then
			check("footprint " .. def.Id, false)
		end
	end
	-- Day 14: the Training Shrine minigame
	local T = ShopConfig.Training
	check("training: Flap whitelisted", Remotes.HubActions.Flap == true)
	check("training: Perfect < Good < half a cycle", T.PerfectOffset < T.GoodOffset and T.GoodOffset < T.Period / 2)
	check("training: ceiling <= 6 x AFK", 1 + T.PerfectPay * T.LiftMax + T.RingPay * T.LiftMax / T.RingEvery <= 6 + 1e-9)
	check("training: 16 names", #T.Names == 16)
	local c, o = ShopConfig.TrainPhase(1000.5)
	check("training: phase", c == 1000 and math.abs(o) < 1e-9, c .. " " .. o)
	check("training: grades", ShopConfig.TrainGrade(0.06) == "Perfect" and ShopConfig.TrainGrade(-0.16) == "Good" and ShopConfig.TrainGrade(0.17) == "Miss")
	check("training: lift", ShopConfig.TrainLift(0) == 1 and math.abs(ShopConfig.TrainLift(5) - 1.1) < 1e-9 and ShopConfig.TrainLift(500) == T.LiftMax)
	local k1, p1, n1, b1 = LuckMath.NextPowerStep(0)
	check("training: next step", k1 == "Flight" and p1 == 1 and math.abs(n1 - 58.49) < 0.01 and b1 == 0 and LuckMath.NextPowerStep(1e7) == "Luck" and LuckMath.NextPowerStep(1e12) == nil, tostring(n1))
	-- Day 15 (second pass): training inside the own pen, Snipe's dummy in our theme: the pinwheel by the gate, the ring
	-- round the trainee's spot, the sign on the front fence (plot-local, WorldConfig.Train)
	check("training: no hub shrine point", (WorldConfig.Hub :: any).Shrine == nil)
	local TR, Pen = WorldConfig.Train, WorldConfig.Pen
	local edge = ph - 1 -- the fence line
	local function clearOfNests(x, z, r)
		for _, s in WorldConfig.PedestalLayout do
			local dx = math.max(math.abs(x - s.U) - Pen.Nest / 2, 0)
			local dz = math.max(math.abs(z - s.V) - Pen.Nest / 2, 0)
			if dx * dx + dz * dz < r * r then
				return false
			end
		end
		return true
	end
	check("training: ring inside the pen, clear of the gate path and the nests", math.abs(TR.Spot.X) - TR.Ring >= Pen.Gate / 2
		and math.abs(TR.Spot.X) + TR.Ring <= edge - 1 and TR.Spot.Z - TR.Ring > -(edge - 1) and clearOfNests(TR.Spot.X, TR.Spot.Z, TR.Ring + 0.2))
	local rigL = WorldConfig.PlotCFrame(1):ToObjectSpace(WorldConfig.TrainRig(1))
	local rigOk = clearOfNests(rigL.X, rigL.Z, 1.8)
	for _, c in { { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } } do
		local p = rigL * Vector3.new(c[1] * 1.8, 0, c[2] * 1.8)
		rigOk = rigOk and math.abs(p.X) >= Pen.Gate / 2 and p.Z > -(edge - 0.5) and clearOfNests(p.X, p.Z, 0.01)
	end
	check("training: pinwheel pedestal inside the front fence, clear of the gate path and the nests", rigOk)
	check("training: sign on the front fence between the gate and the corner post", math.abs(TR.Sign.X) - TR.SignWidth / 2 - 0.15 >= Pen.Gate / 2
		and math.abs(TR.Sign.X) + TR.SignWidth / 2 + 0.15 <= edge - 0.4 and TR.Sign.Z > -edge and TR.Sign.Z < -(edge - 1))
	local spotsOk = TR.Cam.Y >= 3 and TR.Cam.Y <= 7 and math.abs(TR.Spot.X + TR.Cam.X) <= edge - 1 and math.abs(TR.Spot.Z + TR.Cam.Z) <= edge - 1
	for i in WorldConfig.Plots do
		local s = WorldConfig.TrainSpot(i).Position
		for j = i + 1, #WorldConfig.Plots do
			spotsOk = spotsOk and (s - WorldConfig.TrainSpot(j).Position).Magnitude > 2 * hubC.StationRadius
		end
	end
	check("training: camera at shoulder height inside the pen, 8 spots over 2 station radii apart", spotsOk)
	local hubIsland, plotsFolder = workspace:FindFirstChild("HubIsland"), workspace:FindFirstChild("Plots")
	check("world: no Shrine in the hub (python tools/build_world.py Hub Plots)", hubIsland ~= nil and hubIsland:FindFirstChild("Shrine") == nil)
	local built = plotsFolder ~= nil
	for i in WorldConfig.Plots do
		local m = plotsFolder and plotsFolder:FindFirstChild("Plot_" .. i)
		local head = m and m:FindFirstChild("TrainRig") and m.TrainRig:FindFirstChild("TrainHead")
		local ring, root, face = m and m:FindFirstChild("TrainRing"), m and m:FindFirstChild("TrainRoot"), m and m:FindFirstChild("TrainSignFace")
		local pr = face and face:FindFirstChild("Prompt", true)
		local blades = 0
		for _, d in (if head then head:GetChildren() else {}) do
			blades += if d:GetAttribute("Blade") then 1 else 0
		end
		built = built and head ~= nil and blades == 4 and ring ~= nil and #ring:GetChildren() == 12 and root ~= nil and root:FindFirstChild("Prompt") == nil
			and root:FindFirstChild("Sign") ~= nil and root.Sign:GetAttribute("Station") == "Train" and face ~= nil and face:FindFirstChild("Sign") ~= nil
			and face.Sign:GetAttribute("Station") == "TrainBoard" and pr ~= nil and pr.Enabled == false and pr:GetAttribute("Station") == "TrainUpgrade"
			and m:FindFirstChild("TrainPad") == nil and m:FindFirstChild("TrainBoard") == nil
	end
	check("world: every pen has its pinwheel (4 blades), 12-dash ring, +N sign and fence sign with its prompt off", built)
end)
if not okAll then
	fails += 1
	table.insert(out, "FAIL exception " .. tostring(err))
end
tmp:Destroy()
return string.format("GATE0 %s (%d fails)\n%s", fails == 0 and "PASS" or "FAIL", fails, table.concat(out, "\n"))
