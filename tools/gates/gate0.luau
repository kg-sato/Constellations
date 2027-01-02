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
	-- 2026-12-25: 16 sections, eight pets each in 1-12, nine in 13-16
	check("132 pets", #PetsConfig.List == 132, tostring(#PetsConfig.List))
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
	local s8 = true
	for sec = 1, #ZonesConfig.List do
		s8 = s8 and perSection[sec] == (if sec > 12 then 9 else 8)
	end
	check("8 pets a section, 9 from section 13 on", s8)
	table.sort(refs)
	check("pet refs REF-104..151 contiguous", #refs == 48 and refs[1] == 104 and refs[48] == 151)
	check("one wing tier per section", #WingsConfig.List == #ZonesConfig.List)
	for i, w in WingsConfig.List do
		check("wing tier index " .. i, w.Tier == i)
	end
	check("16 sections", #ZonesConfig.List == 16) -- Day 18: sections 13-16
	-- Day 17 (risk 4 of the design doc): per-section tables wrap or clamp silently, so each must have a row per section
	check("SectionIncome per section", #PetsConfig.SectionIncome == #ZonesConfig.List)
	check("IndexReward per section", #EventsConfig.IndexReward.Stardust == #ZonesConfig.List)
	check("ChestZoneMult per section", #EventsConfig.ChestZoneMult == #ZonesConfig.List)
	-- 2026-12-23: the bonus for time away stays a present (owner: "slightly upgrade the tree aswell as training"); the rules
	-- themselves are tested by gates/offline_bonus.luau
	local rested = EventsConfig.Rested
	check("Rested: 24 h of a quarter of the pen", rested.CapSeconds == 24 * 3600 and rested.Rate == 0.25)
	check("Rested: training and tree stay slight", rested.TrainShare > 0 and rested.TrainShare <= 0.1 and rested.TreeShare > 0 and rested.TreeShare <= 0.5 and rested.TreeLevels <= 2)
	check("Rested: the window after 10 minutes, standing still counts after 5", rested.WindowSeconds == 600 and rested.AfkSeconds == 300)
	-- Day 25: every Pet gift names a pet of at least its rarity for every best section (HubServer grants it), never a chase or
	-- the starter pet; 2026-12-26: also those of the days and the chests, and every day's pet is worth more than the day before's
	local giftBad = {}
	local function giftPet(name, def, zone)
		local pet = PetsConfig.Get(EventsConfig.GiftPet(def, zone) or "")
		if not (pet and PetsConfig.Sizes[def.Size or "Normal"] and PetsConfig.Mutations[def.Mut or "None"] and (not def.Rarity or PetsConfig.Rarities[pet.Rarity].Tier >= PetsConfig.Rarities[def.Rarity].Tier) and pet.Id ~= PetsConfig.StarterPet and PetsConfig.NeededForIndexClear(pet)) then
			table.insert(giftBad, name .. " in section " .. zone)
			return 0
		end
		return LuckMath.PedestalIncome({ SpeciesId = pet.Id, SizeTier = def.Size, MutMod = def.Mut })
	end
	for zone = 1, #ZonesConfig.List do
		for i, def in EventsConfig.Playtime do
			if def.Kind == "Pet" then
				giftPet("playtime " .. i, def, zone)
			end
		end
		for key, chest in EventsConfig.Chests do
			for _, def in chest.Gifts do
				if def.Kind == "Pet" then
					giftPet("chest " .. key, def, zone)
				end
			end
		end
		local before = 0
		for day, r in EventsConfig.Daily.Rewards do
			for _, def in r.Gifts do
				if def.Kind == "Pet" then
					local worth = giftPet("day " .. day, def, zone)
					if worth <= before then
						table.insert(giftBad, "day " .. day .. " is no better than the day before in section " .. zone)
					end
					before = worth
				end
			end
		end
	end
	local petDays, petChests = {}, 0
	for day, r in EventsConfig.Daily.Rewards do
		for _, def in r.Gifts do
			if def.Kind == "Pet" then
				table.insert(petDays, day)
			end
		end
	end
	for _, chest in EventsConfig.Chests do
		for _, def in chest.Gifts do
			petChests += if def.Kind == "Pet" then 1 else 0
		end
	end
	check("daily: pets on days 2, 3, 5 and 7 only, none in a chest", table.concat(petDays, ",") == "2,3,5,7" and petChests == 0, table.concat(petDays, ",") .. " / " .. petChests)
	check("pet gifts resolve in every section, each day's better than the one before", #giftBad == 0, table.concat(giftBad, ", "))
	local prevEnd = 0
	for i, z in ZonesConfig.List do
		check("zone contiguous " .. i, z.StartS == prevEnd and z.EndS > z.StartS)
		prevEnd = z.EndS
	end
	check("corridor ends at 33300", prevEnd == 33300 and ZonesConfig.CORRIDOR_LENGTH == 33300 and CorridorMath.LENGTH == 33300)
	-- where the sections end since 2027-01-02 (the first five twice to one and a half times as long); what follows: the pickups' amounts of Day 2 (x 2/3 since Day 3)
	local ENDS = { 900, 1950, 3100, 4300, 5450, 6350, 7400, 8550, 9800, 11150, 12600, 14150, 17300, 21300, 26600, 33300 }
	local OLD = {
		{ 300, 0.5, 0.05, 25 }, { 650, 1.5, 0.12, 0.10 }, { 1050, 4, 0.3, 400 },
		{ 1550, 10, 0.7, 0.15 }, { 2100, 25, 1.6, 12000 }, { 2700, 60, 3.5, 0.25 },
	}
	local refT = { 7.5, 9.75, 11.25, 12.9, 14.25, 15.0, 17.2, 18.5, 19.8, 21.1, 22.4, 23.7, 24.5, 27.5, 35.1, 39.9 }
	local clouds = { 0, 12, 19, 19, 20, 15, 16, 17, 18, 18, 18, 18, 27, 33, 41, 48 }
	-- sections 7-9 have no Day 2 values: their ends and pickup totals as set on Day 16
	local NEW = { [7] = { 5100 / 1.5, 0, 0, 90000 }, [8] = { 6250 / 1.5, 0, 0, 0.30 }, [9] = { 7500 / 1.5, 0, 0, 1.2e6 },
		[10] = { 8850 / 1.5, 0, 0, 0.35 }, [11] = { 10300 / 1.5, 0, 0, 1.2e7 }, [12] = { 11850 / 1.5, 0, 0, 0.40 },
		-- Day 18: sections 13-16 (docs/DAY17_SECTIONS_PETS_DESIGN.md 1.11; the Stardust pickups are sim seeds)
		[13] = { 15000 / 1.5, 0, 0, 1.05e8 }, [14] = { 19000 / 1.5, 0, 0, 0.45 }, [15] = { 24300 / 1.5, 0, 0, 9.5e8 }, [16] = { 31000 / 1.5, 0, 0, 0.50 } }
	for i, z in ZonesConfig.List do
		local o = OLD[i] or NEW[i]
		check("zone " .. i .. " end", z.EndS == ENDS[i], tostring(z.EndS))
		-- Day 11: landing pay follows the new balance (tools/playtest_sim.py); a deeper section always pays more
		local before = ZonesConfig.List[i - 1]
		check("zone " .. i .. " pays more than the one before", before == nil or z.StardustPerStud > before.StardustPerStud)
		check("zone " .. i .. " pickups per run kept (money); luck the same in every section (2027-01-01)", if z.Pickup.Effect == "RunLuck" then z.Pickup.Amount == 0.5 else math.abs(z.Pickup.Amount * SpawnPlan.PICKUPS_PER_ZONE - o[4] * 2) < 1e-6,
			string.format("%d x %.4f", SpawnPlan.PICKUPS_PER_ZONE, z.Pickup.Amount))
		check("zone " .. i .. " RefFlightTime", z.RefFlightTime == refT[i] and z.StormClouds == clouds[i])
		if z.Pickup.Effect == "Stardust" then -- what the server pays: whole Stardust with the fraction carried
			for _, mult in { 1, 2 } do
				local paid, carry = 0, 0
				for _, it in (SpawnPlan.Build(1)) do
					if it.ZoneId ~= i or it.Kind ~= "Pickup" or it.Fork then
						continue
					end
					local whole
					whole, carry = SpawnPlan.payPickup(it.Amount * mult, carry)
					paid += whole
				end
				check("zone " .. i .. " pickup Stardust paid x" .. mult, paid == o[4] * 2 * mult, tostring(paid))
			end
		end
	end
	check("no GroundBiomes in workspace", workspace:FindFirstChild("GroundBiomes") == nil)
	check("no ground slab API", CorridorMath.groundZ == nil and ZonesConfig.GROUND_Y == nil)
	local speed = { 60, 100, 140, 180, 220, 250, 290, 330, 370, 410, 450, 490, 520, 550, 580, 610 }
	check("MAX_SPEED is the fastest wing's", WingsConfig.MAX_SPEED == speed[#speed], tostring(WingsConfig.MAX_SPEED))
	for i, w in WingsConfig.List do
		check("wing " .. i .. " speed, dearer than the pair before", w.Speed == speed[i] and (i == 1 or w.Cost > WingsConfig.List[i - 1].Cost))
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
	-- 2027-01-01: one luck number: every boost is a times number, all multiply, and the rolls use what the HUD shows
	check("sky tree: a level for every section", #ShopConfig.LadderByKey.Luck.Costs == #ZonesConfig.List and ShopConfig.LadderByKey.Luck.Values[1] == 1
		and ShopConfig.LadderText("Luck", 2.5) == "x2.5" and ShopConfig.LadderText("Luck", 10) == "x10" and ShopConfig.LadderText("Income", 7.5) == "x7.5")
	local sum, count = 0, 1
	for _, z in ZonesConfig.List do
		if z.Breakthrough and z.Breakthrough.LuckAdd then
			sum += z.Breakthrough.LuckAdd
			count += 1
			check("luck: section " .. z.Id .. "'s reward adds 1", LuckMath.MilestoneX(sum) == count)
		end
	end
	check("luck: the boosts multiply, nothing lowers it, no cap at 10", LuckMath.EffectiveLuck({ Daily = EventsConfig.DailyLuckX(0.5), Passes = 3, Potion = 2, Friends = 1, Odd = 0.2, Bad = 0 / 0 }) == 5 * 3 * 2
		and LuckMath.EffectiveLuck({}) == 1 and LuckMath.EffectiveLuck({ A = 25, B = 10, C = 100 }) == 25000)
	local mergeOk, chanceSum = PetsConfig.MergeSize("Colossal") == nil, 0
	for i, k in PetsConfig.SizeOrder do
		local s, into = PetsConfig.Sizes[k], PetsConfig.MergeSize(k)
		chanceSum += s.Chance
		mergeOk = mergeOk and s.Rank == i and (k == "Colossal" or (into ~= nil and PetsConfig.Sizes[into].Rank > s.Rank
			and (into == "Colossal" or PetsConfig.Sizes[into].IncomeMult >= 3 * s.IncomeMult)))
	end
	check("nine sizes; merging 3 pets never loses income below the top", #PetsConfig.SizeOrder == 9 and mergeOk and math.abs(chanceSum - 1) < 1e-9
		and PetsConfig.MergeSize("Normal") == "Huge" and PetsConfig.SizeAlias.Giant == "Massive")
	local plain, buffed = PetsConfig.EquipStatsFor("SkyChick"), PetsConfig.EquipStatsFor("SkyChick", "Massive", "Golden")
	check("size and modifier raise the flying pet's stats", math.abs(buffed.Luck / plain.Luck - PetsConfig.Sizes.Massive.StatMult * PetsConfig.Mutations.Golden.StatMult) < 1e-9)
	check("the pet's scale works like its size name", PetsConfig.EquipStatsFor("SkyChick", PetsConfig.Sizes.Massive.Scale, "Golden").Luck == buffed.Luck)
	-- owner, 2026-12-23: "think max of 5x - 7x the size", "increase odds for other mutations"
	local wantScale, scalesOk = { 1, 1.35, 1.75, 2.25, 2.9, 3.6, 4.5, 5.6, 7 }, true
	for i, k in PetsConfig.SizeOrder do
		scalesOk = scalesOk and PetsConfig.Sizes[k].Scale == wantScale[i]
	end
	check("the nine sizes run from 1x to 7x", scalesOk)
	local wantChance, chancesOk = { Golden = 0.16, Emerald = 0.11, Ruby = 0.08, Diamond = 0.06, Rainbow = 0.045, Cosmic = 0.015 }, #PetsConfig.Variants == 6
	for _, v in PetsConfig.Variants do
		chancesOk = chancesOk and v.Chance == wantChance[v.Id]
	end
	check("the six mutations' chances, an event's own at 0.30", chancesOk and EventsConfig.ModifierRollChance == 0.30)
	-- what a pen draws: alone a pet has the pen's whole room; in a pen of all nine sizes each stands bigger than the one before
	local penBad, penRoom = {}, PetsConfig.PenRoom
	for _, def in PetsConfig.List do
		local foot = PetsConfig.Footprint[def.Id]
		local alone = PetsConfig.PenScales({ { Species = def.Id, Scale = 7 } })[1]
		local nine = {}
		for i, scale in wantScale do
			nine[i] = { Species = def.Id, Scale = scale }
		end
		local drawn = PetsConfig.PenScales(nine)
		local ok = foot ~= nil and alone <= 7 and alone * foot <= penRoom.Side + 0.01 and (alone == 7 or alone * foot > penRoom.Side - 0.01) and drawn[1] >= 0.2 and drawn[1] <= 1 -- since they have room to wander, nine of the widest creature in nine sizes begin at about 0.24
		for i = 2, #drawn do
			ok = ok and drawn[i] > drawn[i - 1] * 1.04 and drawn[i] <= wantScale[i]
		end
		if not ok then
			table.insert(penBad, def.Id)
		end
	end
	check("a pen draws every size, each bigger than the one before, in the room it has", #penBad == 0, table.concat(penBad, ", "))
	-- 2026-12-23: the Release Bundle's pet is only sold: no roll, no gift and no index page gives it, and it earns by its owner's best section
	local sold, leaks = PetsConfig.Get("AngelCapybara"), {}
	for z = 1, #ZonesConfig.List do
		for _, list in LuckMath.ZoneSpecies(z) do
			if table.find(list, "AngelCapybara") then
				table.insert(leaks, "rolled in " .. z)
			end
		end
		for rarity in PetsConfig.Rarities do
			if EventsConfig.GiftPet({ Rarity = rarity }, z) == "AngelCapybara" then
				table.insert(leaks, "gift " .. z)
			end
		end
	end
	for _, def in PetsConfig.List do
		if def.Exclusive then
			table.insert(leaks, "List")
		end
	end
	check("the limited pet is only sold", sold ~= nil and sold.Exclusive == true and not PetsConfig.NeededForIndexClear(sold) and #leaks == 0, table.concat(leaks, ", "))
	-- 2026-12-27: the Winter Egg (EventsConfig.WinterEgg): 100 percent exactly, what is shown is what is rolled, and its six come from nowhere else
	do
		local egg, sum, counts, faults, shown = EventsConfig.WinterEgg, 0, {}, {}, 0
		local want = { "Starborn", "Starborn", "Starborn", "Starborn", "Starborn", "Starborn" }
		for i, h in egg.Hatch do
			local def = PetsConfig.ById[h.Id]
			sum += h.Parts
			shown += tonumber((string.gsub(EventsConfig.WinterEggPercent(h.Parts), "%%", ""))) :: number
			if h.Parts < 1 or h.Parts % 1 ~= 0 or not def or def.Exclusive ~= true or def.Rarity ~= want[i] or table.find(PetsConfig.List, def) or PetsConfig.NeededForIndexClear(def) then
				table.insert(faults, h.Id)
			end
		end
		for n = 1, egg.Whole do -- every roll the server can make, once
			local id = EventsConfig.WinterEggAt(n)
			counts[id] = (counts[id] or 0) + 1
		end
		for _, h in egg.Hatch do
			if counts[h.Id] ~= h.Parts then
				table.insert(faults, h.Id .. " rolled " .. tostring(counts[h.Id]))
			end
			for _, p in ShopConfig.Products do
				if egg.Eggs[p.Key] and not string.find(p.Desc, EventsConfig.WinterEggPercent(h.Parts) .. " " .. PetsConfig.ById[h.Id].Name, 1, true) then
					table.insert(faults, p.Key .. " does not name " .. h.Id)
				end
			end
		end
		check("winter egg: the chances are 100 percent together, the shown ones are the rolled ones", #egg.Hatch == 6 and sum == egg.Whole and math.abs(shown - 100) < 1e-9 and #faults == 0, table.concat(faults, ", "))
		local sold_ = {}
		for _, p in ShopConfig.Products do
			if egg.Eggs[p.Key] then
				table.insert(sold_, egg.Eggs[p.Key] .. (if p.RandomLuck == true then "" else " not marked as a paid random item"))
			end
		end
		check("winter egg: 1, 3 and 10 eggs, all marked as paid random items", table.concat(sold_, ",") == "1,3,10", table.concat(sold_, ","))
	end
	local function earns(id, best)
		return LuckMath.PedestalIncome({ SpeciesId = id }, 0, 0, 1, best)
	end
	-- 2026-12-29: the pets that are only sold earn a share of their owner's best other pet
	local bag = { a = { SpeciesId = "ZeusEagle", SizeTier = "Big", MutMod = "Golden" }, b = { SpeciesId = "SkyChick" }, c = { SpeciesId = "AuroraWyrm", SizeTier = "Normal" } }
	local best = LuckMath.BestIncome(bag, 3)
	check("the best other pet is the best one he found, its size and modifier in", best == LuckMath.PedestalIncome(bag.a), best)
	check("a bag without another pet counts as a Common of the best section", LuckMath.BestIncome({ c = bag.c }, 4) == PetsConfig.SectionIncome[4])
	check("the best pet of an event earns 300 percent of it, the capybara 400, every other pet what it always does", earns("AuroraWyrm", best) == 3 * best
		and earns("AngelCapybara", best) == 4 * best and earns("ZeusEagle", 1) == earns("ZeusEagle", best))
	-- 2026-12-29 (owner: "scale the capybara so its a higher rating than all pets"): whatever is on and whoever stands beside it
	local capy, over, odd = PetsConfig.Get("AngelCapybara"), {}, {}
	for _, p in PetsConfig.ById do
		if p ~= capy and ((p.Earn or 1) * (1 + capy.Friend) >= capy.Earn or (p.Earn or 1) * (p.Party or 1) * (1 + capy.Friend) >= capy.Earn * capy.Party
			or PetsConfig.EquipStatsFor(p.Id).Luck >= PetsConfig.EquipStatsFor(capy.Id).Luck) then
			table.insert(over, p.Id)
		end
		if (p.Exclusive == true) ~= (PetsConfig.EventRarities[p.Rarity] ~= nil) then
			table.insert(odd, p.Id)
		end
	end
	for _, p in ShopConfig.Products do -- 2027-01-02: the text before the purchase said 250 %, the pet and its card 400 %
		if p.Key == "ReleaseBundle" then
			check("the Release Bundle's text says what its pet earns and gives", string.find(p.Desc, string.format("%d%%", capy.Earn * 100), 1, true) ~= nil
				and string.find(p.Desc, string.format("%d%%", capy.Friend * 100), 1, true) ~= nil, p.Desc)
		end
	end
	check("no pet is worth more than the capybara, in an event and out of one", #over == 0, table.concat(over, ", "))
	check("Starborn is for the pets that are only sold, and those have no other rarity", #odd == 0, table.concat(odd, ", "))
	check("Starborn stands above every other rarity, and no roll can find it", PetsConfig.Rarities.Starborn.Rank > PetsConfig.Rarities.Primordial.Tier
		and rawget(PetsConfig.Rarities, "Starborn") == nil and table.find(PetsConfig.RarityOrder, "Starborn") == nil)
	local bare = {}
	for _, p in PetsConfig.Exclusives do
		if not p.Earn or #PetsConfig.Perks(p) < 2 or p.Id ~= "AngelCapybara" and not p.Party then
			table.insert(bare, p.Id)
		end
	end
	check("every pet that is only sold has its share and a perk", #bare == 0, table.concat(bare, ", "))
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
	-- Day 19 (second pass): the pens stand on a half ring round the launch pad, south of it, each facing it; odd = west
	local hubC, floorC, floorH, ph = WorldConfig.Hub, WorldConfig.Hub.FloorCenter, WorldConfig.Hub.FloorSize / 2, WorldConfig.PLOT_SIZE.X / 2
	local ring, ringOk = WorldConfig.PenRing, true
	for i, p in WorldConfig.Plots do
		local toPad = Vector3.new(hubC.LaunchPad.X - p.Center.X, 0, hubC.LaunchPad.Z - p.Center.Z)
		ringOk = ringOk and math.abs(toPad.Magnitude - ring.Radius) < 1e-3 and p.Facing:Dot(toPad.Unit) > 0.9999
			and (p.Center.X < 0) == (i % 2 == 1) and p.Center.Z > hubC.LaunchPad.Z
	end
	check("plot coords: on the ring, facing the pad, odd pens west", ringOk and (WorldConfig.Plots[1].Center - Vector3.new(-21.52, 1, 25.38)).Magnitude < 0.05, table.concat(xs, " "))
	-- on the floor: every corner inside the rim (its inner face is 1.7 in from the floor's edge); apart: neighbours' front
	-- corners do not cross; clear of the pad: the pen fronts stand 6 studs or more off its rim
	local fits = #WorldConfig.PedestalLayout == WorldConfig.PEDESTALS_PER_PLOT
	for i in WorldConfig.Plots do
		local cf = WorldConfig.PlotCFrame(i)
		for _, c in { cf * Vector3.new(-ph, 0, -ph), cf * Vector3.new(ph, 0, -ph), cf * Vector3.new(ph, 0, ph), cf * Vector3.new(-ph, 0, ph) } do
			fits = fits and math.abs(c.X - floorC.X) <= floorH.X - 1.75 and math.abs(c.Z - floorC.Z) <= floorH.Z - 1.75
		end
	end
	fits = fits and (ring.Radius - ph) * math.tan(math.rad(ring.Pitch / 2)) >= ph and ring.Radius - ph >= hubC.LaunchPadRadius + 6
	check("plots on the floor, apart, clear of the pad", fits)
	local ss = 0
	for _, s in PetsConfig.Sizes do
		ss += s.Chance
	end
	local falls = #PetsConfig.RarityOrder == 15
	for i = 2, #PetsConfig.RarityOrder do
		local a, b = PetsConfig.Rarities[PetsConfig.RarityOrder[i - 1]], PetsConfig.Rarities[PetsConfig.RarityOrder[i]]
		falls = falls and b.Tier == i and b.IncomeMult > a.IncomeMult and b.Bg ~= nil
	end
	check("15 rarities, income rises with tier", falls)
	local win = PetsConfig.InWindow
	-- 2026-12-26 (owner: "First area should only have up to mythic ... have it similar to a ladder and just scale upwards"): every section adds
	-- the next rarer rarity or drops its lowest one, five or six in a row, with one rarest pet, its chase pet
	local windowsOk, chase, ladder, lastLo, lastHi = true, {}, true, 1, 5
	for zone = 1, #ZonesConfig.List do
		local lo, hi, count, need = 99, 0, {}, 0
		for _, d in PetsConfig.List do
			if d.Section == zone then
				local t = PetsConfig.Rarities[d.Rarity].Tier
				lo, hi, count[t] = math.min(lo, t), math.max(hi, t), (count[t] or 0) + 1
				need += if PetsConfig.NeededForIndexClear(d) then 1 else 0
			end
		end
		local size = 0
		for _, n in count do
			size += n
		end
		for t = lo, hi do
			windowsOk = windowsOk and (count[t] or 0) >= 1
		end
		windowsOk = windowsOk and count[hi] == 1 and need == size - 1 and size >= 8 and hi - lo >= 4 and hi - lo <= 5 and PetsConfig.RareTier(zone) == math.max(5, hi - 1)
		ladder = ladder and lo - lastLo >= 0 and lo - lastLo <= 1 and hi - lastHi >= 0 and hi - lastHi <= 1 and lo + hi > lastLo + lastHi
		lastLo, lastHi = lo, hi
		table.insert(chase, string.format("%d %s-%s", zone, PetsConfig.RarityOrder[lo], PetsConfig.RarityOrder[hi]))
	end
	check("sections: five or six rarities in a row, one chase pet each", windowsOk, table.concat(chase, ", "))
	check("the ladder: Mythic in 1, one step up every section, Primordial in 16", ladder and lastHi == 15 and PetsConfig.InWindow(1, "Mythic") and not PetsConfig.InWindow(1, "Sacred"), table.concat(chase, ", "))
	check("the ladder: no Divine before section 4", not PetsConfig.InWindow(3, "Divine") and PetsConfig.InWindow(4, "Divine"))
	-- 2027-01-01: a rarity comes luck x SectionLuck to N; a section gives the pets of the two before it too, and its own ones of a rarity
	-- oftener; no pet of a section is ever out of reach; the share of pets with a mutation rises in even steps
	local function byRarity(t)
		local sums = {}
		for _, r in t do
			sums[r.rarity] = (sums[r.rarity] or 0) + r.chance
		end
		return sums
	end
	local stepsOk, growOk = true, #PetsConfig.SectionLuck == #ZonesConfig.List and PetsConfig.SectionLuck[1] >= 1
	for zone = 1, #ZonesConfig.List do
		local t = LuckMath.GetZoneTable(zone, 2)
		local sums, oldest, chaseIs = byRarity(t), zone, t[#t].rarity
		for _, r in t do
			local home = PetsConfig.ById[r.speciesId].Section
			oldest = math.min(oldest, home)
			stepsOk = stepsOk and home >= zone - 2 and (home == zone or r.chance < sums[r.rarity] / 2) and r.chance > 0
		end
		local odds = 2 * PetsConfig.SectionLuck[zone] / PetsConfig.Rarities[chaseIs].Shown[1]
		stepsOk = stepsOk and math.abs(sums[chaseIs] - odds / (1 + odds)) < 1e-12 and (zone < 3 or oldest == zone - 2) and #t >= (if zone > 2 then 18 else 8) and math.abs(1 - LuckMath.MutationChance("None", nil, zone) - (0.47 + 0.02 * (zone - 1))) < 1e-9
		stepsOk = stepsOk and math.abs(byRarity(LuckMath.GetZoneTable(zone, 4))[chaseIs] / sums[chaseIs] - 2) < 0.01 -- twice the luck, twice the chance
		growOk = growOk and (zone == 1 or PetsConfig.SectionLuck[zone] > PetsConfig.SectionLuck[zone - 1])
	end
	check("odds: luck x the section's own to N, the older pets, twice the luck twice the chance, mutations in even steps", stepsOk)
	check("odds: every section's own luck is more than the one before it", growOk)
	local sure = byRarity(LuckMath.GetZoneTable(3, 1, PetsConfig.Rarities.Legendary.Tier))
	local free = byRarity(LuckMath.GetZoneTable(3, 1))
	check("odds: a guarantee gives its rarity and nothing above it oftener", math.abs(sure.Sacred - free.Sacred) < 1e-12 and sure.Legendary > 0.95 and sure.Epic == nil)
	local rolledVariants, vr = 0, Random.new(5)
	for _ = 1, 4000 do
		rolledVariants += if LuckMath.RollMutation(vr, nil, 12) ~= "None" then 1 else 0
	end
	check("RollMutation follows it (69 % in section 12)", math.abs(rolledVariants / 4000 - 0.69) < 0.03, string.format("%.3f", rolledVariants / 4000))
	check("size chances sum 1", math.abs(ss - 1) < 1e-9, string.format("%.10f", ss))
	for zone = 1, #ZonesConfig.List do
		for _, L in { 1, 10, 1e4, 1e9 } do
			local t = LuckMath.GetZoneTable(zone, L)
			local sum = 0
			for _, r in t do
				sum += r.chance
				assert(ids[r.speciesId], "unknown species " .. r.speciesId)
			end
			if L == 1 or L == 1e9 then
				check(string.format("zone %d luck %g odds sum 1", zone, L), math.abs(sum - 1) < 1e-9, string.format("%d rarities %.10f", #t, sum))
			end
		end
	end
	-- monotonic: more luck never lowers the top-tier chance
	local lo, hi = LuckMath.GetZoneTable(6, 1), LuckMath.GetZoneTable(6, 10)
	local none1 = LuckMath.RollChance(LuckMath.GetZoneTable(1, 1), LuckMath.ZonePool(1).Common, "Normal", "None")
	-- Day 17: two Commons in section 1 share the rarity's chance; Normal is 0.70 of rolls (nine sizes)
	check("1 in N: common normal in section 1", math.abs(none1 - byRarity(LuckMath.GetZoneTable(1, 1)).Common / 2 * PetsConfig.Sizes.Normal.Chance * LuckMath.MutationChance("None")) < 1e-9, LuckMath.FormatOneIn(1 / none1))
	local best = LuckMath.RollChance(LuckMath.GetZoneTable(4, 1), LuckMath.ZonePool(4).Divine, "Colossal", "Cosmic", nil, 4)
	check("1 in N: Divine Colossal Cosmic (section 4)", math.abs(best - byRarity(LuckMath.GetZoneTable(4, 1)).Divine * PetsConfig.Sizes.Colossal.Chance * LuckMath.MutationChance("Cosmic", nil, 4)) < 1e-12, LuckMath.FormatOneIn(1 / best))
	-- 2027-01-01 (owner: "we can revert the odds / rng numbers"): every pet has the N of its own, in the range of its rarity, 4 to 12.84 trillion
	local function shown(id, zone, size, mut)
		return LuckMath.ShownOneIn(nil, { SpeciesId = id, Zone = zone, SizeTier = size, MutMod = mut })
	end
	local odd, seenN, before = {}, {}, 0
	for _, rarity in PetsConfig.RarityOrder do
		local range = PetsConfig.Rarities[rarity].Shown
		if range[1] <= before or range[2] < range[1] then
			table.insert(odd, rarity)
		end
		before = range[2]
	end
	for _, p in PetsConfig.List do
		local n, range = shown(p.Id), PetsConfig.Rarities[p.Rarity].Shown
		if n < range[1] or n > range[2] or seenN[n] and n > 100 or n ~= shown(p.Id, 16) then
			table.insert(odd, p.Id .. " " .. n)
		end
		seenN[n] = true
	end
	check("shown 1 in N: each pet in its rarity's range, no two big ones alike, the same wherever it was caught", #odd == 0, table.concat(odd, ", "))
	check("shown 1 in N: from 4 to 12.84 trillion, size x19.7 and Midnight x9.8 on top", PetsConfig.Rarities.Common.Shown[1] == 4 and PetsConfig.Rarities.Primordial.Shown[1] == 1.284e13
		and math.abs(shown("SunScarab", 16, "Colossal", "Cosmic") / shown("SunScarab") - 19.7 * 9.8) < 0.01 and LuckMath.WholeOneIn(2e15) == "2,000,000,000,000,000")
	check("1 in N: text", LuckMath.FormatOneIn(999.7) == "1K" and LuckMath.FormatOneIn(1) == "1" and LuckMath.FormatOneIn(25340) == "25.3K" and LuckMath.FormatOneIn(120000) == "120K", LuckMath.FormatOneIn(999.7) .. " " .. LuckMath.FormatOneIn(25340) .. " " .. LuckMath.FormatOneIn(120000))
	for _, ev in { false, "Storm" } do
		local e = if ev then ev else nil
		local sum = LuckMath.MutationChance("None", e, #ZonesConfig.List) + (if ev then LuckMath.MutationChance(ev, e, #ZonesConfig.List) else 0)
		for _, v in PetsConfig.Variants do
			sum += LuckMath.MutationChance(v.Id, e, #ZonesConfig.List)
		end
		check("mutation chances sum 1, event " .. tostring(ev), math.abs(sum - 1) < 1e-9, tostring(sum))
	end
	-- Frostfall (docs/FROSTFALL.md): the clock, the potion's odds, Boreas' three modifiers, how often a reward can be had
	local F, day1 = EventsConfig.Frost, 1767283200
	local function at(sec, start)
		return EventsConfig.FrostState(day1 + sec, start or day1)
	end
	local first, sixth = at(0), at(5 * 1800 + 299)
	check("frostfall: its days, 5 minutes every half hour, never without a start", not at(-1).Live and first.Active and sixth.Active and sixth.Cycle == first.Cycle + 5
		and not at(5 * 1800 + 300).Active and at(5 * 1800 + 300).NextAt == day1 + 6 * 1800 and at(F.Days * 86400 - 1).Live and not at(F.Days * 86400).Live and not at(0, 0).Live)
	check("frostfall: a visit reward is back next visit, a season one next season", EventsConfig.FrostHad({ Once = "Visit" }, first.Cycle, first) and not EventsConfig.FrostHad({ Once = "Visit" }, first.Cycle, sixth)
		and EventsConfig.FrostHad({ Once = "Season" }, first.Cycle, sixth) and not EventsConfig.FrostHad({ Once = "Season" }, first.Cycle - 1, sixth) and not EventsConfig.FrostHad({}, first.Cycle, first)
		and not EventsConfig.FrostHad({ Once = "Season" }, nil, first))
	for zone = 1, #ZonesConfig.List do
		-- at the luck that makes the chase pet 1 in 800 (what an average player has there), the potion gives it about every second time
		local top = LuckMath.GetZoneTable(zone, 1)
		local chaseRarity = top[#top].rarity
		local usual = math.max(PetsConfig.Rarities[chaseRarity].Shown[1] / 800 / PetsConfig.SectionLuck[zone], 1)
		local god = byRarity(LuckMath.GetZoneTable(zone, usual * F.LuckMult))
		local two = god[chaseRarity] + god[PetsConfig.RarityOrder[PetsConfig.Rarities[chaseRarity].Tier - 1]]
		check("olympus potion, section " .. zone, god[chaseRarity] > 0.5 and two > 0.9, string.format("%s %.1f %%, it or the rarity below %.1f %%", chaseRarity, god[chaseRarity] * 100, two * 100))
	end
	local boreas, seenMods, modRng = LuckMath.MutationChance("None", "Frost"), {}, Random.new(7)
	for _, v in PetsConfig.Variants do
		boreas += LuckMath.MutationChance(v.Id, "Frost")
	end
	for _, id in { "Flurry", "Blizzard", "Borealis" } do
		boreas += LuckMath.MutationChance(id, "Frost")
	end
	for _ = 1, 4000 do
		local id = LuckMath.EventMod(modRng, "Frost")
		seenMods[id] = (seenMods[id] or 0) + 1
	end
	check("frostfall: his modifiers' chances sum 1, and every one is rolled by its share", math.abs(boreas - 1) < 1e-9 and math.abs(LuckMath.MutationChance("Flurry", "Frost") - 0.42) < 1e-9
		and LuckMath.MutationChance("Flurry") == 0 and LuckMath.MutationChance("Flurry", "Storm") == 0 and math.abs(seenMods.Flurry / 4000 - 0.7) < 0.03 and math.abs(seenMods.Borealis / 4000 - 0.05) < 0.015)
	check("luck raises the chase pet's chance", hi[#hi].chance > lo[#lo].chance, string.format("%.6f -> %.6f", lo[#lo].chance, hi[#hi].chance))
	check("friend luck: +15 % for each friend in the server", EventsConfig.FriendLuckAdd == 0.15)
	local items, byId = SpawnPlan.Build(12345)
	local items2 = SpawnPlan.Build(12345)
	check("SpawnPlan deterministic", items == items2 and byId.R1 ~= nil and byId.P1 ~= nil, #items .. " items")
	check("storm clouds", #SpawnPlan.StormClouds() == 85 + 16 + 17 + 18 + 18 * 3 + 27 + 33 + 41 + 48, tostring(#SpawnPlan.StormClouds()))
	check("3 pickups per zone, up to 6 in the long first ones", SpawnPlan.PICKUPS_PER_ZONE == 3 and byId.P60 ~= nil and byId.P61 == nil and byId.P6.ZoneId == 1 and byId.P7.ZoneId == 2, "P60 = 27 in the first five, 33 after them")
	local n = 0
	for _ in Remotes.Manifest do
		n += 1
	end
	check("remotes manifest", n == 14, tostring(n))
	-- 2027-01-01 (owner: "theres no need for hardcoding like that ... without needing hardlocks"): new wings are half a section, a training level is half
	-- a section, every bit of training counts, nothing stops anybody
	local WorkshopConfig = require(tmp.Config.WorkshopConfig)
	local function ends(wing, trained, pct)
		local maxSpeed, s, stam, glide = LuckMath.FlightBudget(wing, 1, trained, pct or 0)
		return ZonesConfig.ZoneAt(s), s, math.abs(maxSpeed * (stam + glide * LuckMath.GLIDE_PACE) - s) < 1e-6 and stam > 1
	end
	check("flight: the first one flies three quarters of section 1, its training brings him farther, wings 2 alone not to section 2", ends(1, 0) == 1 and select(2, ends(1, 0)) == 675 and select(2, ends(1, 1)) >= 770 and ends(1, 2.5) == 2 and ends(2, 0) == 1 and ends(2, 1) == 1 and ends(2, 1.5) == 2)
	local gateOk = {}
	for t = 2, #WingsConfig.List do
		local z, _, sums = ends(t, t)
		local two = math.min(t + 2, WorkshopConfig.MaxLevel)
		if not (z == t and sums and ends(t, t - 1) == t - 1 and ends(t, t - 0.5) == t and ends(t - 1, t) == t - 1 and ends(t, two) == math.min(t + (two - t) // 2, 16) and ends(16, t) <= t + 1 and ends(t, t, 1000) == t
			and math.abs(LuckMath.Place(t, t, 0) - LuckMath.Place(t - 1, t - 1, 0) - 1) < 1e-9) then
			table.insert(gateOk, tostring(t))
		end
	end
	check("flight: new wings and a training level are one section, half a level on untrained wings opens it, two levels of training ahead open one more, far better wings alone never more than one, bonuses go deeper in only", #gateOk == 0, table.concat(gateOk, ", "))
	-- 2027-01-02 (a new player flew 2.5 to 7.4 s a flight, and his first new wings made it shorter): the take-off film costs at most 2.5 s of these
	local brief, nearer, quicker, seconds = {}, {}, {}, LuckMath.WARP_FLIGHT
	for tier = 1, #WingsConfig.List do
		for k = 4 * math.max(tier - 2, 0), 4 * math.min(tier + 1, WorkshopConfig.MaxLevel) do
			for _, pct in { 0, 40 } do
				local function flown(w)
					local v, s = LuckMath.FlightBudget(w, 1, k / 4, pct)
					local from = LuckMath.WarpStart(v, s, 16)
					return (s - from) / v, s, v
				end
				local name = string.format("%d+%.2f", tier, k / 4)
				local a, sa, va = flown(tier)
				if a < seconds - 1e-6 or a > seconds + LuckMath.WARP_MIN + 1e-6 then
					table.insert(brief, name)
				end
				if tier < #WingsConfig.List then
					local b, sb, vb = flown(tier + 1)
					if sb <= sa + (if k < 4 * tier then 5 elseif tier == 1 then 60 else 200) then
						table.insert(nearer, name)
					end
					if vb < va or b < 0.8 * a or k >= 4 * tier and b < 0.85 * a then
						table.insert(quicker, name)
					end
				end
			end
		end
	end
	check("flight: 12 to 15 s of way in every flight, whatever the wings and the training", #brief == 0, table.concat(brief, " "))
	check("flight: new wings always fly farther and faster, trained for them at least 200 studs (the first 60) and about as long as before", #nearer + #quicker == 0, table.concat(nearer, " ") .. " | " .. table.concat(quicker, " "))
	check("training: its wind is the best section's, each about three times the one before", (function()
		for n, w in WorkshopConfig.Winds do
			local row, at = WorkshopConfig.WindOf(n)
			if row ~= w or at ~= n or n > 1 and (w.Mult / WorkshopConfig.Winds[n - 1].Mult < 2.9 or w.Mult / WorkshopConfig.Winds[n - 1].Mult > 3.4) then
				return false
			end
		end
		return #WorkshopConfig.Winds == #ZonesConfig.List and WorkshopConfig.WindOf(0) == WorkshopConfig.Winds[1] and WorkshopConfig.WindOf(99) == WorkshopConfig.Winds[16]
	end)())
	check("training: a level ahead of wings and wind takes at least four times as long", (function()
		for n = 3, WorkshopConfig.MaxLevel do -- (the second costs 3 times: both its wind and the first's are the first)
			local pay = WingsConfig.List[n - 1].WingPowerMult * WorkshopConfig.WindOf(n - 2).Mult -- what he makes a second when level n - 1 is due
			if WorkshopConfig.Cost(n) / pay < 4 * WorkshopConfig.TrainMinutes(n) * 180 * 0.98 then
				return false
			end
		end
		return true
	end)())
	check("training: every level takes longer than the one before", (function()
		for n = 2, WorkshopConfig.MaxLevel do
			if WorkshopConfig.TrainMinutes(n) <= WorkshopConfig.TrainMinutes(n - 1) or WorkshopConfig.Cost(n) <= WorkshopConfig.Cost(n - 1) then
				return false
			end
		end
		return true
	end)())
	local function owns(...)
		local list = { ... }
		return function(key)
			return table.find(list, key) ~= nil
		end
	end
	local marked, unmarked = { MultiPet = true, VIP = true, LuckyWings = true, SkyMagnet = true, LuckPotion15 = true, ServerSkyEvent = true, SaveAllThree = true, DoubleBundle = true }, {}
	for _, list in { ShopConfig.Passes, ShopConfig.Products } do
		for _, p in list do
			if marked[p.Key] and p.RandomLuck ~= true then
				table.insert(unmarked, p.Key)
			end
		end
	end
	check("shop: everything that changes what a landing rolls is marked as a paid random item (the Sky Magnet too: its rings are luck)", #unmarked == 0, table.concat(unmarked, ", "))
	check("training passes: the best one counts, the Shop sells the next one", ShopConfig.TrainTimes(owns()) == 1 and ShopConfig.NextTrainPass(owns()) == "DoubleWingPower"
		and ShopConfig.TrainTimes(owns("DoubleWingPower", "Training4")) == 4 and ShopConfig.NextTrainPass(owns("DoubleWingPower", "Training4")) == "Training8"
		and ShopConfig.NextTrainPass(owns("Training16")) == nil and ShopConfig.TrainTimes(owns("Training16")) == 16)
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
	-- Day 17 (owner: "Pets shouldnt automatically go into the pen, players should add it themselves"): the manual pen
	-- rules HubServer's SetPedestals uses (shared/PedestalPlan.Place / Stale); Day 9's automatic plan is gone
	local bag = {
		a = { SpeciesId = "SkyChick", SizeTier = "Normal", MutMod = "None" },
		b = { SpeciesId = "WindBunny", SizeTier = "Normal", MutMod = "None" },
		c = { SpeciesId = "CloudPuppy", SizeTier = "Giant", MutMod = "None" },
		eq = { SpeciesId = "NebulaDragon", SizeTier = "Normal", MutMod = "None" },
		mystery = { SpeciesId = "NotAPet", SizeTier = "Normal" },
	}
	local function spaces(list)
		local s = {}
		for k = 1, WorldConfig.PEDESTALS_PER_PLOT do
			s[k] = { PetUid = list[k] or "", PendingStardust = 0, LastTickUnix = 0 }
		end
		return s
	end
	local P = PedestalPlan.Place
	local four = spaces({ "a" }) -- 4 unlocked spaces, "a" on the first, "eq" equipped
	check("pen: first free space, the space it stands on, a chosen space, emptying one", P(four, bag, "eq", 4, "b") == 2
		and P(four, bag, "eq", 4, "a") == 1 and P(four, bag, "eq", 4, "b", 4) == 4 and P(four, bag, "eq", 4, "", 1) == 1)
	check("pen: refuses the equipped pet, a pet not owned, an unknown species", select(2, P(four, bag, "eq", 4, "eq")) == "Take that pet out first"
		and select(2, P(four, bag, "eq", 4, "zz")) == "You don't own that pet" and select(2, P(four, bag, "eq", 4, "mystery")) == "You don't own that pet")
	check("pen: refuses locked and malformed spaces", select(2, P(four, bag, "eq", 4, "b", 5)) == "That pen space is locked"
		and P(four, bag, "eq", 4, "b", 0) == nil and P(four, bag, "eq", 4, "b", 1.5) == nil and P(four, bag, "eq", 4, "b", 0 / 0) == nil
		and P(four, bag, "eq", 4, "b", "1") == nil and P(four, bag, "eq", 10, "b", 11) == nil and P(four, bag, "eq", 4, 7) == nil and P(four, bag, "eq", 4, "") == nil)
	check("pen: a full pen says so, a chosen space still swaps", select(2, P(spaces({ "a", "b" }), bag, "eq", 2, "c")) == "Your pen is full"
		and P(spaces({ "a", "b" }), bag, "eq", 2, "c", 2) == 2)
	local stale = PedestalPlan.Stale(spaces({ "a", "gone", "eq", "", "b" }), bag, "eq")
	check("pen: merged, deleted or equipped pets leave their space", table.concat(stale, ",") == "2,3", table.concat(stale, ","))
	check("pen: no auto-fill, SetPedestals whitelisted", PedestalPlan.Plan == nil and Remotes.HubActions.SetPedestals == true and Remotes.HubActions.PutInPen == true)
	-- Day 20: no pet equipping; Place Best in Pen instead
	check("pets: no equip actions, PlaceBest whitelisted", Remotes.HubActions.PlaceBest == true and Remotes.HubActions.EquipPet == nil
		and Remotes.HubActions.UnequipPet == nil and Remotes.HubActions.EquipBest == nil)
	for _, def in PetsConfig.List do
		if not PetsConfig.Footprint[def.Id] then
			check("footprint " .. def.Id, false)
		end
	end
	-- Day 21 eyelids (tools/art/sculpt.py _lids): every sculpted pet has LidL and LidR (more heads: LidL2, LidR2, ...),
	-- hidden at rest (open eyes), Motion follow on the jointed part its eye sits on (the one with that eye's Face or Glow
	-- piece), and a Joint attachment on the lid's top edge for the blink. NO_LIDS: a brain under a glass dome, and the eggs
	local NO_LIDS: { [string]: boolean } = { AlienJelly = true, WinterEgg = true, WinterEggSmall = true }
	local lidBad, lidPets, lidParts = {}, 0, 0
	for _, m in game:GetService("ReplicatedStorage").Assets.Pets:GetChildren() do
		if m:GetAttribute("Rig") == "Creature" and not NO_LIDS[m.Name] then
			lidPets += 1
			if not (m:FindFirstChild("LidL") and m:FindFirstChild("LidR")) then
				table.insert(lidBad, m.Name .. " has no LidL/LidR")
			end
			for _, l in m:GetChildren() do
				if string.match(l.Name, "^Lid[LR]%d*$") then
					lidParts += 1
					local par = m:FindFirstChild(tostring(l:GetAttribute("JointParent")))
					local j = l:FindFirstChild("Joint")
					local ok = l:IsA("MeshPart") and l.Transparency == 1 and l:GetAttribute("Kind") == "lid" and l:GetAttribute("Motion") == "follow"
						and par ~= nil and par:IsA("BasePart") and type(par:GetAttribute("Motion")) == "string"
						and (m:FindFirstChild(par.Name .. "Face") ~= nil or m:FindFirstChild(par.Name .. "Glow") ~= nil)
						and j ~= nil and j:IsA("Attachment") and math.abs(j.WorldPosition.Y - (l.Position.Y + l.Size.Y / 2)) < 0.1
					if not ok then
						table.insert(lidBad, m.Name .. "." .. l.Name)
					end
				end
			end
		end
	end
	check("pets: eyelids on every sculpted pet, hidden at rest, on the part their eye sits on", #lidBad == 0 and lidPets > 0,
		string.format("%d pets, %d lids%s", lidPets, lidParts, if #lidBad > 0 then ", bad: " .. table.concat(lidBad, ", ") else ""))
	-- Day 14: the Flap Training minigame. Day 19 ("Gust Rush"): no meter and no grades; the server's clock spaces the
	-- paid flaps, a full GUST gauge is a Mega Gust and every JackpotEvery-th one a Jackpot Gust
	local T = ShopConfig.Training
	check("training: Flap whitelisted", Remotes.HubActions.Flap == true)
	check("training: no timing bar left (Period, grades, stamps)", (T :: any).Period == nil and (T :: any).PerfectPay == nil and (T :: any).MaxLag == nil
		and (ShopConfig :: any).TrainGrade == nil and (ShopConfig :: any).TrainPhase == nil)
	check("training: rules are whole and positive", T.FlapRate >= 1 and T.FlapRate <= 5 and T.FlapSlack >= 0 and T.FlapSlack <= 1 / T.FlapRate and T.FlapPay > 0
		and T.GaugeFlaps >= 2 and T.GaugeFlaps % 1 == 0 and T.JackpotEvery >= 2 and T.JackpotEvery % 1 == 0 and T.MegaPay > 0 and T.JackpotPay > 0 and T.ComboGap > 1 / T.FlapRate)
	-- the frozen ceiling: the tick's 1 + flaps + Mega Gusts + Jackpot Gusts, all at full Lift, a second. Counted here from
	-- the table itself (not from TrainCeiling) by playing the server's rule for an hour at the top rate.
	local flaps, paid, megas = T.FlapRate * 3600, 0, 0
	for flap = 1, flaps do
		paid += T.FlapPay * T.LiftMax
		if flap % T.GaugeFlaps == 0 then
			megas += 1
			paid += (T.MegaPay + (if megas % T.JackpotEvery == 0 then T.JackpotPay else 0)) * T.LiftMax
		end
	end
	check("training: ceiling <= 6 x AFK", 1 + paid / 3600 <= 6 + 1e-9 and math.abs(1 + paid / 3600 - ShopConfig.TrainCeiling()) < 1e-6, string.format("%.4f / %.4f", 1 + paid / 3600, ShopConfig.TrainCeiling()))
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
	-- Day 17 (owner: "Training should be infront of the pen not inside of it"): ring, station and camera in front of the
	-- front fence, inside the strip before the walk (out), clear of the gate path
	local out = ph + 14.5
	check("training: ring in front of the pen, clear of the gate path", math.abs(TR.Spot.X) - TR.Ring >= Pen.Gate / 2
		and math.abs(TR.Spot.X) + TR.Ring <= ph and TR.Spot.Z + TR.Ring < -ph and TR.Spot.Z - TR.Ring > -out)
	-- Owner, 2026-12-21: the Workshop's floor (its steps and the clouds beside them, tools/art/hub_portal.py), and since
	-- 2026-12-26 the pen's sign on the other side of the way in, in front of the slab's edge, clear of the gate path
	local rigL = WorldConfig.PlotCFrame(1):ToObjectSpace(WorldConfig.TrainRig(1))
	local rigOk = true
	local function clear(at, hx, hz)
		for _, c in { { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } } do
			local p = at + Vector3.new(c[1] * hx, 0, c[2] * hz)
			rigOk = rigOk and math.abs(p.X) >= Pen.Gate / 2 and p.Z < -ph - 0.15 and p.Z > -out
		end
	end
	clear(rigL.Position, 5.95, 3.4)
	check("training: the Workshop in front of the fence, clear of the gate path", rigOk)
	local PS = WorldConfig.PenSign
	clear(PS.At, 3.9, 1)
	check("pen sign: in front of the fence beside the way in, away from the training, its prompt out of reach from the training ring",
		rigOk and PS.At.X * TR.Rig.X < 0 and (PS.At - TR.Spot).Magnitude > TR.Ring + PS.Reach and PS.Reach > 10)
	local behind = TR.Spot - TR.Rig
	check("training: the trainee hangs just behind the bar, so their wings beat behind the posts", behind.X == 0 and behind.Z >= 1.2 and behind.Z <= 1.6)
	local spotsOk = TR.Cam.Y >= 3 and TR.Cam.Y <= 7 and math.abs(TR.Spot.X + TR.Cam.X) <= ph and TR.Spot.Z + TR.Cam.Z < -ph
	for i in WorldConfig.Plots do
		local s = WorldConfig.TrainSpot(i).Position
		for j = i + 1, #WorldConfig.Plots do
			spotsOk = spotsOk and (s - WorldConfig.TrainSpot(j).Position).Magnitude > 2 * hubC.StationRadius
		end
	end
	check("training: camera at shoulder height in front of the pen, 8 spots over 2 station radii apart", spotsOk)
	local hubIsland, plotsFolder = workspace:FindFirstChild("HubIsland"), workspace:FindFirstChild("Plots")
	check("world: no Shrine in the hub (python tools/build_world.py Hub Plots)", hubIsland ~= nil and hubIsland:FindFirstChild("Shrine") == nil)
	-- What the code holds on to: PenStations' looks (TrainRig: one Model a look of WorldConfig.Train.Stages with
	-- its <Look>, <Look>Glow, <Look>Swirl, <Look>SpinA, <Look>SpinB, <Look>WingL and <Look>WingR, the first shown and the others hidden;
	-- Fence: the same with WorldConfig.PenLooks), WorldBillboards' "+N / COIN", and UI/PenBoard's
	-- sign (PenSign with its see-through Board that a click finds, the prompt at PenSignPrompt); and that the station is decor
	-- within the part budget (7 parts a look and TrainRoot).
	-- Owner, 2026-12-21 (asked more than three times): no other signs, boards or plot numbers in a pen or at its station
	local built, decor, most, signs, fenced = plotsFolder ~= nil, true, 0, {}, plotsFolder ~= nil
	for i in WorldConfig.Plots do
		local m = plotsFolder and plotsFolder:FindFirstChild("Plot_" .. i)
		local rig = m and m:FindFirstChild("TrainRig")
		local root, foot, sign = m and m:FindFirstChild("TrainRoot"), m and m:FindFirstChild("PenSignPrompt"), m and m:FindFirstChild("PenSign")
		local pr, board = foot and foot:FindFirstChild("Prompt"), sign and sign:FindFirstChild("Board")
		local looks = rig ~= nil
		for k, stage in TR.Stages do
			local look = rig and rig:FindFirstChild(stage.Look)
			local main, glow, wind = look and look:FindFirstChild(stage.Look), look and look:FindFirstChild(stage.Look .. "Glow"), look and look:FindFirstChild(stage.Look .. "Swirl")
			local ring = look and look:GetAttribute("Ring") -- the height of the ring's middle and the radius it is open
			looks = looks and main ~= nil and main:IsA("BasePart") and glow ~= nil and glow:IsA("BasePart") and wind ~= nil and wind:IsA("BasePart")
				and main.Transparency == (if k == 1 then 0 else 1) and glow.Transparency == main.Transparency and wind.Transparency == main.Transparency
				and ring ~= nil and math.abs(wind.Position.Y - WorldConfig.PLOT_TOP_Y - ring.X) < 0.05
				and typeof(look:GetAttribute("Hinge")) == "Vector3"
				and stage.Bar - ring.X > 0 and stage.Bar - ring.X < 0.85 * ring.Y -- the string crosses the ring in its upper half
		end
		for k, stage in TR.Stages do
			for _, name in { "SpinA", "SpinB", "WingL", "WingR" } do
				local p = looks and rig[stage.Look]:FindFirstChild(stage.Look .. name)
				looks = p ~= nil and p ~= false and p:IsA("BasePart") and p.Transparency == (if k == 1 then 0 else 1)
			end
		end
		for k, step in WorldConfig.PenLooks do
			local look = m and m:FindFirstChild("Fence") and m.Fence:FindFirstChild(step.Look)
			fenced = fenced and look ~= nil and look:IsA("Model")
			for _, d in (if look then look:GetDescendants() else {}) do
				fenced = fenced and (not d:IsA("BasePart") or not d.CanCollide and d.Transparency == (if k == 1 then 0 else 1))
			end
		end
		local signAt = WorldConfig.PlotCFrame(i) * (PS.At + Vector3.new(0, WorldConfig.PLOT_TOP_Y, 0))
		local total = 0
		for _, d in (if m then m:GetDescendants() else {}) do
			if d:IsA("SurfaceGui") or string.match(d.Name, "^TrainSign") or d.Name == "BannerVisual" or (d:IsA("TextLabel") and string.match(string.lower(d.Text), "plot")) then
				table.insert(signs, d:GetFullName())
			end
			if d:IsA("BasePart") and (string.sub(d.Name, 1, 5) == "Train" or (rig ~= nil and d:IsDescendantOf(rig))) then
				total += 1
				decor = decor and not d.CanCollide
			end
		end
		most = math.max(most, total)
		built = built and looks and board ~= nil and (sign:GetPivot().Position - signAt).Magnitude < 0.05 and board.Transparency == 1 and board.CanQuery and not board.CanCollide
			and sign:FindFirstChild("PenSign") ~= nil and sign:FindFirstChild("PenSignTint") ~= nil
			and root ~= nil and root:FindFirstChild("Prompt") == nil
			and root:FindFirstChild("Sign") ~= nil and root.Sign:GetAttribute("Station") == "Train"
			and pr ~= nil and pr.Enabled == false and pr:GetAttribute("Station") == "PenIncome" and pr.MaxActivationDistance <= PS.Reach
			and ((foot.Position - signAt) * Vector3.new(1, 0, 1)).Magnitude < 2
	end
	check("world: every pen has its Workshop (every look, the first shown), floating +N, and its sign with the prompt off", built)
	check("world: every pen has its fence (every look, the first shown), nothing of it collides", fenced)
	local steps, filled = ShopConfig.LadderByKey.Income.Costs, {}
	check("fence: its looks come with levels Pen Income has", WorldConfig.PenLooks[1].At == 0 and WorldConfig.PenLooks[#WorldConfig.PenLooks].At <= #steps)
	for _, d in (if hubIsland then hubIsland:GetChildren() else {}) do
		filled[d.Name] = (filled[d.Name] or 0) + 1
	end
	check("world: a garden between each two pens, half a one outside of the end pens, a wall behind each (python tools/build_world.py Hub)",
		filled.PenGarden == 7 and filled.PenGardenL == 1 and filled.PenGardenR == 1 and filled.PenBack == 8)
	check("world: no signs, boards or plot numbers in any pen or at its station", #signs == 0, signs[1])
	check("world: the training station is decor (nothing collides), 7 parts a look and 1 more at most", decor and most <= 7 * #TR.Stages + 1, tostring(most))
	-- Fly & Save Pets (PetsConfig.RescueOffer): the rescue offer's rules. PetGachaServer's pure functions run here from
	-- its Source with this gate's fresh Config and Shared (a stand-in `game` hands it tmp as ReplicatedStorage), so they
	-- need no Play and no cached require can serve an old copy.
	local SSS = game:GetService("ServerScriptService")
	local RC = PetsConfig.Rescue
	check("rescue: the flag is a boolean; 3 slots, a timer that leaves the pick 30 s after the 19 s film, a call-back window",
		type(PetsConfig.RescueOffer) == "boolean" and type(RC) == "table" and RC.Slots == 3 and RC.Seconds >= 49 and RC.CallBack > 0)
	local saveAll = nil
	for _, p in ShopConfig.Products do
		saveAll = if p.Key == "SaveAllThree" then p else saveAll
	end
	check("rescue: ChooseRescue whitelisted; Save All 3 is a 19 Robux product marked as a paid random item; the pass saves all 3",
		Remotes.HubActions.ChooseRescue == true and saveAll ~= nil and saveAll.PriceRobux == 9 and saveAll.RandomLuck == true
			and ShopConfig.PassPerks.MultiPet.MaxPicks == RC.Slots)
	local template = SSS.Core.ProfileTemplate:Clone()
	template.Parent = tmp
	check("rescue: SaveAllCredits is a saved key, 0 by default", require(template).SaveAllCredits == 0)
	check("rescue: Landings is a saved key, 0 by default (the first three landings play the whole after-fall scene)", require(template).Landings == 0)
	local stage = { GetService = function(_, name)
		return if name == "ReplicatedStorage" then tmp else game:GetService(name)
	end }
	local chunk = assert(loadstring(SSS.Systems.PetGachaServer.Source, "=PetGachaServer"))
	setfenv(chunk, setmetatable({ game = stage }, { __index = getfenv() }))
	local Gacha = chunk()
	-- the airship's perks: no pet smaller than the boost says, a bigger one stays, none without a colour, the odds those of such a pet
	local baseT, blessed = LuckMath.GetZoneTable(1, 1), true
	for i, size in PetsConfig.SizeOrder do
		local c = { SpeciesId = baseT[1].speciesId, SizeTier = size, MutMod = if i == 2 then "Solar" else "None" }
		Gacha.Bless(c, { Size = "Large", Shiny = true }, 1, baseT, nil)
		local plain = { SpeciesId = baseT[1].speciesId, SizeTier = size, MutMod = "None" }
		Gacha.Bless(plain, { M = 5 }, 1, baseT, nil)
		blessed = blessed and c.SizeTier == (if i < 3 then "Large" else size) and c.MutMod ~= "None" and (i ~= 2 or c.MutMod == "Solar") and c.OneIn > 1
			and plain.SizeTier == size and plain.MutMod == "None"
	end
	check("airship: big and shiny pets", blessed)
	-- every species three at a time, with every size and variant: what MaskOffer sends for it
	local function keysOf(t)
		local ks = {}
		for k in t do
			table.insert(ks, tostring(k))
		end
		table.sort(ks)
		return table.concat(ks, ",")
	end
	local muts = { "None", "Golden", "Emerald", "Ruby", "Diamond", "Rainbow", "Cosmic", "Solar", "Storm", "Eclipse" }
	local keysOk, valuesOk, sizeOk, tierOk, made = true, true, true, true, 0
	for pass = 1, 8 do
		for i = 1, #PetsConfig.List - 2, 3 do
			local fake = {}
			for j = 1, 3 do
				made += 1
				local def = PetsConfig.List[i + j - 1]
				local oneIn = math.floor(1 + (made * 7919 % 9973) ^ 2.2) + 0.37 -- 1 to about 600M, never a whole number
				fake[j] = { SpeciesId = def.Id, Rarity = def.Rarity, SizeTier = PetsConfig.SizeOrder[made % #PetsConfig.SizeOrder + 1],
					MutMod = muts[made % #muts + 1], OneIn = oneIn, Chance = 1 / oneIn, Guaranteed = made % 5 == 0 }
			end
			local mask = Gacha.MaskOffer(Gacha.NewOffer("run" .. made, 1, fake, pass % 3 + 1, pass == 8, pass % 2 == 0))
			keysOk = keysOk and keysOf(mask) == "Expires,MaxPicks,Phase,RunId,SaveAllOffered,Slots,Tutorial" and keysOf(mask.Slots) == "1,2,3"
				and mask.Phase == "Offer" and mask.MaxPicks == pass % 3 + 1 and mask.Tutorial == (pass == 8) and mask.SaveAllOffered == (pass % 2 == 0)
				and math.abs(mask.Expires - RC.Seconds) < 1
			for k, v in mask do
				valuesOk = valuesOk and (k == "Slots" or type(v) ~= "table")
			end
			for s, slot in mask.Slots do
				local c = fake[s]
				keysOk = keysOk and keysOf(slot) == "Scale,SizeTier,Slot,SpeciesId,Tier" and slot.Slot == s and slot.SpeciesId == c.SpeciesId
				for k, v in slot do -- Day 21: the species is shown as a silhouette; nothing else of the pet is
					valuesOk = valuesOk and type(v) ~= "table" and (k == "SpeciesId" or v ~= c.SpeciesId) and v ~= c.Rarity and v ~= c.MutMod and v ~= c.OneIn and v ~= c.Chance
				end
				sizeOk = sizeOk and slot.SizeTier == c.SizeTier and slot.Scale == PetsConfig.Sizes[c.SizeTier].Scale
				tierOk = tierOk and slot.Tier == PetsConfig.Rarities[c.Rarity].Tier
			end
		end
	end
	check("rescue: a masked offer has only Phase, RunId, MaxPicks, SaveAllOffered, Tutorial, Expires and 3 slots of Slot, SpeciesId, SizeTier, Scale, Tier", keysOk, made .. " pets")
	check("rescue: a masked offer carries no rarity name, variant, odds or table of the pets (the species only as its own key)", valuesOk)
	check("rescue: a masked slot shows the pet's real size", sizeOk)
	check("rescue: a masked slot's Tier is its pet's real rarity tier", tierOk)
	local tiny = Gacha.NewOffer("t", 1, { { SpeciesId = "?", Rarity = "?", SizeTier = "Normal", MutMod = "None", OneIn = 1.01, Chance = 0.99 },
		{ SpeciesId = "SkyChick", Rarity = "Common", SizeTier = "Normal", MutMod = "None", OneIn = 2, Chance = 0.5 },
		{ SpeciesId = "SkyChick", Rarity = "Common", SizeTier = "?", MutMod = "?", OneIn = 0 / 0, Chance = 0 } }, 1, false, false)
	local tinyMask = Gacha.MaskOffer(tiny)
	check("rescue: a pet of an unknown rarity masks as tier 1 (Common)", tinyMask.Slots[1].Tier == 1 and tinyMask.Slots[2].Tier == 1)
	-- ChooseRescue { RunId, Slots }: 1..MaxPicks different slots of 1..3 for this run, nothing else
	local C, nan = Gacha.CleanPicks, 0 / 0
	local badPicks = { { false }, { 5 }, { "x" }, { {} }, { { RunId = "r" } }, { { RunId = "other", Slots = { 1 } } }, { { Slots = { 1 } } },
		{ { RunId = "r", Slots = {} } }, { { RunId = "r", Slots = { 1, 1 } } }, { { RunId = "r", Slots = { 1, "1" } } }, { { RunId = "r", Slots = { 1, 2, 3 } }, 2 },
		{ { RunId = "r", Slots = { 1, 2 } }, 1 }, { { RunId = "r", Slots = { 1, 2, 3, 1 } } }, { { RunId = "r", Slots = { 0 } } }, { { RunId = "r", Slots = { 4 } } },
		{ { RunId = "r", Slots = { -1 } } }, { { RunId = "r", Slots = { 1.5 } } }, { { RunId = "r", Slots = { nan } } }, { { RunId = "r", Slots = { math.huge } } },
		{ { RunId = "r", Slots = { "a" } } }, { { RunId = "r", Slots = { "1.0" } } }, { { RunId = "r", Slots = { "01" } } }, { { RunId = "r", Slots = { true } } },
		{ { RunId = "r", Slots = { {} } } }, { { RunId = "r", Slots = { [2] = 1 } } }, { { RunId = "r", Slots = { a = 1 } } }, { { RunId = "r", Slots = "1" } },
		{ { RunId = "r", Slots = 1 } }, { { RunId = nan, Slots = { 1 } } }, { { RunId = 7, Slots = { 1 } } } }
	local accepted = {}
	for i, b in badPicks do
		if C(b[1], "r", b[2] or 3) ~= nil then
			table.insert(accepted, i)
		end
	end
	check("rescue: bad picks refused (no payload, wrong run, duplicates, too many, out of range, non-integers, holes)", C(nil, "r", 3) == nil and #accepted == 0,
		#badPicks .. " payloads, accepted: " .. table.concat(accepted, ","))
	check("rescue: good picks accepted, as numbers or as the strings a client must send", table.concat(C({ RunId = "r", Slots = { 2 } }, "r", 1) or {}, ",") == "2"
		and table.concat(C({ RunId = "r", Slots = { "3", "1" } }, "r", 2) or {}, ",") == "3,1" and table.concat(C({ RunId = "r", Slots = { 2, "3", 1 } }, "r", 3) or {}, ",") == "2,3,1")
	local picksOk = true
	for _, c in { { 1, false, 0, 1, false }, { 2, false, 0, 2, false }, { 3, false, 0, 3, false }, { 4, false, 0, 3, false }, { 0, false, 0, 1, false },
		{ 1, true, 0, 3, false }, { 2, true, 4, 3, false }, { 1, false, 1, 3, true }, { 2, false, 9, 3, true }, { 3, false, 2, 3, false } } do
		local picks, credit = Gacha.MaxPicks(c[1], c[2], c[3])
		picksOk = picksOk and picks == c[4] and credit == c[5]
	end
	check("rescue: MaxPicks is MultiPetTier 1..3, 3 with the pass, 3 on a credit (a credit is not spent where 3 are saved anyway)", picksOk)
	local three = { { Rarity = "Common", OneIn = 900 }, { Rarity = "Legendary", OneIn = 50 }, { Rarity = "Common", OneIn = 12 } }
	local even = { { Rarity = "Rare", OneIn = 5 }, { Rarity = "Rare", OneIn = 5 }, { Rarity = "Rare", OneIn = 5 } }
	check("rescue: the fallback takes the best by rarity, then by odds, then the lower slot", table.concat(Gacha.TopPicks(three, 1), ",") == "2"
		and table.concat(Gacha.TopPicks(three, 2), ",") == "2,1" and table.concat(Gacha.TopPicks(three, 3), ",") == "2,1,3" and table.concat(Gacha.TopPicks(even, 2), ",") == "1,2")
	local first, two, whole, n = { 0, 0, 0 }, 0, true, 0
	for a = 0.5, 99.5 do -- a hundred by a hundred even draws of three (slot 2 the best, slot 1 the middle one)
		for b = 0.5, 99.5 do
			local d = Gacha.DrawOrder(three, a / 100, b / 100)
			n += 1
			first[d[1]] += 1
			two += if d[3] == 3 then 0 else 1
			whole = whole and #d == 3 and d[1] ~= d[2] and d[2] ~= d[3] and d[1] ~= d[3]
		end
	end
	check("rescue: the draw wins the lowest pet 1 time in 10, with one pick and with two, and the best one more often than the middle one",
		whole and first[3] == 0.1 * n and two == 0.1 * n and first[2] == 0.54 * n and first[1] == 0.36 * n, table.concat(first, ",") .. " of " .. n)
	-- Wing Workshop (docs/superpowers/specs/2026-12-19-wing-workshop-design.md): Wing Power buys three wing stats of 12
	-- levels, whatever his wings are, and cosmetic effects; the hidden Wing Power reach bonus is gone
	check("workshop: Wing Power adds no hidden flight time (LuckMath.WingPowerReachMult removed)", LuckMath.WingPowerReachMult == nil)
	local Workshop = require(tmp.Config.WorkshopConfig)
	check("workshop: 3 stats (WingSize, TopSpeed, Glide), a level a section, no cap by the wings", (Workshop :: any).Cap == nil and table.concat(Workshop.Stats, ",") == "WingSize,TopSpeed,Glide" and Workshop.MaxLevel == #WingsConfig.List)
	local size12, speed12, glide12 = Workshop.Value("WingSize", 12), Workshop.Value("TopSpeed", 12), Workshop.Value("Glide", 12)
	check("workshop: level 12 = 1.30x wings and +20% stamina, +20% top speed, a 3 s glide", math.abs(size12.Scale - 1.30) < 1e-9
		and math.abs(size12.StaminaPct - 20) < 1e-9 and math.abs(speed12.SpeedPct - 20) < 1e-9 and math.abs(glide12.GlideSeconds - 3) < 1e-9,
		string.format("%.4f, %.4f, %.4f, %.4f", size12.Scale, size12.StaminaPct, speed12.SpeedPct, glide12.GlideSeconds))
	local rising = true
	for _, stat in Workshop.Stats do
		for n = 2, Workshop.MaxLevel do
			local was, now = Workshop.Value(stat, n - 1), Workshop.Value(stat, n)
			rising = rising and next(now) ~= nil and Workshop.Cost(n) > Workshop.Cost(n - 1)
			for k, v in now do
				rising = rising and v > was[k]
			end
		end
	end
	check("workshop: every value and cost rises from the first level to the last", rising)
	local at = {}
	for _, e in Workshop.Effects do
		table.insert(at, e.At)
	end
	check("workshop: effects unlock at 3/9/18/27/36 total levels, all 5 at 36", table.concat(at, "/") == "3/9/18/27/36"
		and #Workshop.Unlocked(2) == 0 and #Workshop.Unlocked(35) == 4 and #Workshop.Unlocked(36) == 5)
	local function look(size, speed, glide)
		return Workshop.Stage({ WingSize = size, TopSpeed = speed, Glide = glide }, WorldConfig.Train.Stages)
	end
	check("workshop: the pen's Workshop grows at the 9th, 18th, 27th and 36th level", look(0, 0, 0) == 1 and look(3, 3, 2) == 1
		and look(3, 3, 3) == 2 and look(6, 6, 5) == 2 and look(6, 6, 6) == 3 and look(9, 9, 9) == 4 and look(12, 12, 11) == 4 and look(12, 12, 12) == 5)
	-- Wing Power is a currency: ProfileManager runs from its Source like PetGachaServer above, hands back its load repair
	-- (reconcile + sanitize) for this check, and reads a test save through GetData
	local pmSrc, swaps = SSS.Core.ProfileManager.Source:gsub("\nreturn ProfileManager%s*$", "\nreturn ProfileManager, reconcile, sanitize\n")
	local pmChunk = assert(loadstring(pmSrc, "=ProfileManager"))
	setfenv(pmChunk, setmetatable({ game = stage, script = { Parent = tmp } }, { __index = getfenv() }))
	local PM, reconcile, sanitize = pmChunk()
	local PT = require(template)
	local save = { WingPower = 900 } -- a save from before the Workshop: a balance, no lifetime, no levels
	reconcile(save, PT)
	sanitize(save)
	check("workshop: an old save loads with lifetime = its Wing Power and every level 0", swaps == 1 and save.WingPowerLifetime == 900
		and save.Workshop.WingSize == 0 and save.Workshop.TopSpeed == 0 and save.Workshop.Glide == 0, tostring(save.WingPowerLifetime))
	do
		local old = { BestZone = 5 }
		reconcile(old, PT)
		sanitize(old)
		check("section films: an old save has seen those of every section it landed in", old.SeenZone == 5, old.SeenZone)
	end
	PM.GetData = function()
		return save
	end
	local fp = { SetAttribute = function() end }
	local luck = PM.RecomputeLuck(fp)
	local spent = PM.SpendWingPower(fp, 901, "Test") or PM.SpendWingPower(fp, -1, "Test") or PM.SpendWingPower(fp, 0 / 0, "Test")
		or PM.SpendWingPower(fp, math.huge, "Test") or PM.SpendWingPower(fp, "5", "Test")
	check("workshop: SpendWingPower refuses more than the balance, negative, NaN, inf and a string; a spend of 0 is true and changes nothing",
		not spent and PM.SpendWingPower(fp, 0, "Test") == true and save.WingPower == 900)
	check("workshop: a spend lowers the balance, not the lifetime, so luck stays", PM.SpendWingPower(fp, 900, "Test") == true
		and save.WingPower == 0 and save.WingPowerLifetime == 900 and luck > 1 and PM.RecomputeLuck(fp) == luck, string.format("luck %.3f", luck))
	save.Workshop = { WingSize = 99, TopSpeed = -2, Glide = 0 / 0 }
	reconcile(save, PT)
	sanitize(save)
	PM.AddWingPower(fp, 50)
	check("workshop: a reload keeps the lifetime and repairs levels to 0..16; AddWingPower raises balance and lifetime", save.WingPowerLifetime == 950
		and save.WingPower == 50 and save.Workshop.WingSize == Workshop.MaxLevel and save.Workshop.TopSpeed == 0 and save.Workshop.Glide == 0)
	do -- 2027-01-01: Wing Power is never refused, however much he has; and older saves keep what they had: an 8-level tree is as far up the new
		-- one (two levels for one, once), levels and Wing Power stay, the first ladders become the step that is worth no more
		local held = table.clone(save)
		save.Workshop, save.WingPower = { WingSize = 2, TopSpeed = 1, Glide = 2 }, Workshop.Cost(2) - 10
		PM.AddWingPower(fp, 1e9)
		check("training: Wing Power is never refused", save.WingPower == Workshop.Cost(2) - 10 + 1e9, tostring(save.WingPower))
		for k, v in held do
			save[k] = v
		end
		local eight = { Levels = { V2 = 1, Income = 5, Luck = 6 }, Workshop = { WingSize = 7, TopSpeed = 7, Glide = 7 }, WingPower = 12345, WingPowerLifetime = 99999, WingTier = 5, EquippedWingTier = 5, Stardust = 777, BestZone = 8, LuckAddBonus = 0.5 }
		reconcile(eight, PT)
		sanitize(eight)
		local once = eight.Levels.Luck == 12 and eight.Levels.Income == 5 and eight.Levels.V2 == 2
		sanitize(eight)
		local first = { Levels = { Income = 15, Luck = 13, Training = 9 } }
		reconcile(first, PT)
		sanitize(first)
		local top = { Levels = { V2 = 1, Income = 8, Luck = 8 } }
		reconcile(top, PT)
		sanitize(top)
		check("saves: an 8-level tree counts double once, levels and Wing Power stay", once and eight.Levels.Luck == 12 and eight.Levels.Income == 5 and eight.Workshop.Glide == 7 and eight.WingPower == 12345
			and eight.WingPowerLifetime == 99999 and eight.Stardust == 777 and eight.LuckAddBonus == 0.5 and top.Levels.Luck == 16 and top.Levels.Income == 8 and first.Levels.Luck == 16 and first.Levels.Income == 8,
			string.format("%d %d, %d %d", eight.Levels.Luck, top.Levels.Luck, first.Levels.Luck, first.Levels.Income))
	end
	-- The training's levels (HubServer levelUp, HubAction WorkshopFx): HubServer runs from its Source the same way, its last line also
	-- handing back the action table, a setter for its ProfileManager and levelUp, which gives the test save its levels
	local hsSrc, hsSwaps = SSS.Systems.HubServer.Source:gsub("\nreturn HubServer%s*$", "\nreturn actions, function(m) pm = m end, levelUp, trainRate\n")
	local hsChunk = assert(loadstring(hsSrc, "=HubServer"))
	setfenv(hsChunk, setmetatable({ game = stage }, { __index = getfenv() }))
	local acts, usePm, levelUp, trainRate = hsChunk()
	usePm(PM)
	check("training: nobody buys a level (no HubAction WorkshopBuy); WorkshopFx is a whitelisted hub action", hsSwaps == 1 and Remotes.HubActions.WorkshopBuy == nil and acts.WorkshopBuy == nil
		and Remotes.HubActions.WorkshopFx == true and acts.WorkshopFx ~= nil and type(levelUp) == "function")
	local attrs = {}
	local buyer = { SetAttribute = function(_, k, v)
		attrs[k] = v
	end, GetAttribute = function(_, k)
		return attrs[k]
	end }
	local cost1, cost2 = Workshop.Cost(1), Workshop.Cost(2)
	save.EquippedWingTier, save.Workshop, save.WingPower, save.WingPowerLifetime = 1, { WingSize = 0, TopSpeed = 0, Glide = 1 }, cost1 - 1, 5000
	check("training: no level before its Wing Power is there", levelUp(buyer, save) == false and save.WingPower == cost1 - 1 and save.Workshop.WingSize == 0)
	save.WingPower = cost1 + 7
	attrs.ActiveState = "Flying"
	check("training: no level outside the hub, nothing spent (it re-attaches the wings)", levelUp(buyer, save) == false and save.WingPower == cost1 + 7 and save.Workshop.WingSize == 0)
	attrs.ActiveState = nil
	check("training: the level comes by itself, all three stats at once, for its price and not out of the lifetime; the Workshop attribute shows it", levelUp(buyer, save) == true
		and save.Workshop.WingSize == 1 and save.WingPower == 7 and save.WingPowerLifetime == 5000 and attrs.Workshop == "1,1,1", tostring(attrs.Workshop))
	save.WingPower = cost2
	check("training: the next level comes whatever his wings are", levelUp(buyer, save) == true and attrs.Workshop == "2,2,2" and save.WingPower == 0 and levelUp(buyer, save) == false)
	check("training: standing there pays wings x wind of his best section", trainRate({ EquippedWingTier = 3, BestZone = 4 }) == WingsConfig.List[3].WingPowerMult * 30 and trainRate({ EquippedWingTier = 1, BestZone = 0 }) == 1)
	save.EquippedWingTier, save.Workshop = 1, { WingSize = 1, TopSpeed = 1, Glide = 1 }
	save.WingPower = 7
	-- 2027-01-01 (owner: the pen's and the tree's upgrades "should scale similar to the wings where its once in a while"): the tree once a section ("make it
	-- around the amount of regions we have"), the pen every other one, each cheaper than the next wings
	local pen_, tree = ShopConfig.LadderByKey.Income.Costs, ShopConfig.LadderByKey.Luck.Costs
	local turns = #ShopConfig.Ladders == 2 and #pen_ == 8 and #tree == 16 and tree[16] < WingsConfig.List[16].Cost
	for n = 1, 15 do
		turns = turns and tree[n] < WingsConfig.List[n + 1].Cost / 2 and tree[n] > WingsConfig.List[n + 1].Cost / 4 and tree[n] < tree[n + 1] and (n > 8 or pen_[n] < WingsConfig.List[2 * n].Cost)
	end
	check("upgrades: the tree once a section, the pen every other one, cheaper than the wings", turns)
	save.Workshop.TopSpeed = 1 -- 3 levels in all: Feather Trail is unlocked, Wing Aura (18) is not
	local fxBad = acts.WorkshopFx(buyer, { Id = "Nope", On = false }) or acts.WorkshopFx(buyer, { Id = "FeatherTrail", On = "off" })
		or acts.WorkshopFx(buyer, { Id = "WingAura", On = false })
	local fxOff = acts.WorkshopFx(buyer, { Id = "FeatherTrail", On = false }) and save.WorkshopFxOff.FeatherTrail == true and attrs.WorkshopFxOff == "FeatherTrail"
	local fxOn = acts.WorkshopFx(buyer, { Id = "FeatherTrail", On = true }) and save.WorkshopFxOff.FeatherTrail == nil and attrs.WorkshopFxOff == ""
	check("workshop: an unlocked effect switches off and on, in an attribute for other clients; an unknown or locked one is refused",
		not fxBad and fxOff and fxOn)
	-- where a flight ends: see "flight:" above. Top Speed makes it faster, Glide is the last part of the same way
	local function near(a, b)
		return type(a) == "number" and type(b) == "number" and math.abs(a - b) < 1e-6
	end
	local function lv(size, speed, glide)
		return { WingSize = size, TopSpeed = speed, Glide = glide }
	end
	local function endOf(tier, trained, speed)
		return (select(2, LuckMath.FlightBudget(tier, 1, trained, speed or 0)))
	end
	local longer = true
	for tier = 1, 16 do
		for k = 1, 320 do -- a twentieth of a level at a time
			longer = longer and (endOf(tier, k / 20) > endOf(tier, (k - 1) / 20))
		end
	end
	check("flight budget: every bit of training makes the next flight longer, with every pair", longer)
	local fb0 = table.pack(LuckMath.FlightBudget(6, 1, 0, 0))
	check("flight budget: half the power flies half as far", near((select(2, LuckMath.FlightBudget(6, 0.5, 6, 0))), endOf(6, 6) / 2))
	local fast = LuckMath.FlightBudget(12, 1, 12, 200)
	local last = #WingsConfig.List
	check("every Top Speed level still makes the last wings faster, with every section's speed reward on them", LuckMath.FlightBudget(last, 1, last, 30) > LuckMath.FlightBudget(last, 1, last - 1, 30) + 1)
	local junk = table.pack(LuckMath.FlightBudget(6, 1, 0 / 0, 0))
	check("flight budget: Top Speed adds to SpeedPct under the TOP_SPEED cap; a training that is no number counts as 0",
		near(fast, WingsConfig.TOP_SPEED) and table.concat(junk, ",") == table.concat(fb0, ","), tostring(fast))
	check("landing pay: the studs' own money, or 90 s of the pen at his best distance, half of it at half the way",
		LuckMath.LandingPay(434.6, 0, 620, 0) == 434 and LuckMath.LandingPay(434, 100, 620, 500) == 9000 and LuckMath.LandingPay(434, 100, 300, 600) == 4500 and LuckMath.LandingPay(434, 1, 300, 600) == 434)
	local g6 = table.pack(LuckMath.FlightBudget(6, 1, 6.5, 0))
	check("flight budget: the glide is the last part of the way, and the seconds add up to it", g6.n == 4 and g6[4] > 0 and g6[4] <= WorkshopConfig.Value("Glide", 6.5).GlideSeconds + 1e-9
		and near(g6[1] * (g6[3] + g6[4] * LuckMath.GLIDE_PACE), g6[2]), table.concat(g6, ", "))
	-- FlightServer runs from its Source the same way: its last line hands back the launch and landing handlers, the run
	-- table and a setter for its context and LaunchConfirmed remote. Two stand-in players with wings 6, training 6 and half of the next
	-- level's Wing Power launch from the pad; their characters are moved to the claimed distance before FlightEnded.
	local fsSrc, fsSwaps = SSS.Systems.FlightServer.Source:gsub("\nreturn FlightServer%s*$",
		"\nreturn { onLaunch = onLaunch, onEnded = onEnded, runs = runs, onPickup = onPickup, onTelemetry = onTelemetry, stillFlying = stillFlying }, function(c, r, k) ctx, remoteConfirmed, clouds = c or ctx, r or remoteConfirmed, k or clouds end\n")
	local fsChunk = assert(loadstring(fsSrc, "=FlightServer"))
	setfenv(fsChunk, setmetatable({ game = stage, script = SSS.Systems.FlightServer }, { __index = getfenv() }))
	local FS, useCtx = fsChunk()
	local rejects, confirmed = {}, {}
	local flySave = { EquippedWingTier = 6, Workshop = lv(6, 6, 6), WingPower = Workshop.Cost(7) / 2, TutorialDone = true, IntroDone = true, BestZone = 6 }
	local nop = function() end
	useCtx({ Get = function(name)
		if name == "ProfileManager" then
			return { GetData = function()
				return flySave
			end, AddStardust = nop, AddWingPower = nop, PushSnapshot = nop }
		elseif name == "RemoteValidator" then
			return { Reject = function(_, _, why)
				table.insert(rejects, why)
			end }
		end
		return nil
	end }, { FireClient = function(_, _, ...)
		table.insert(confirmed, table.pack(...))
	end })
	local function flyer(attrs)
		local char, hrp = Instance.new("Model"), Instance.new("Part")
		hrp.Name, hrp.Anchored, hrp.Position, hrp.Parent = "HumanoidRootPart", true, WorldConfig.Hub.LaunchPad, char
		Instance.new("Humanoid").Parent = char
		local p = { Name = "Flyer", UserId = 0, Character = char, GetAttribute = function(_, k)
			return attrs[k]
		end, SetAttribute = function(_, k, v)
			attrs[k] = v
		end }
		table.clear(rejects)
		return p, char, hrp
	end
	local function fly(claim)
		local attrs = { DataLoaded = true, BestZone = 6 }
		local p, char, hrp = flyer(attrs)
		FS.onLaunch(p, 1, "Good")
		local run = FS.runs[p]
		if not run then
			return nil, attrs.LastLaunchReject
		end
		run.StartClock -= 600 -- a flight long enough for any reach and landing-time check
		hrp.Position = CorridorMath.worldPos(claim, 0, 0)
		FS.onEnded(p, run.RunId, claim, "Landed")
		char:Destroy()
		return run, table.concat(rejects, ",")
	end
	local honestS = endOf(6, 6.5)
	local honest, hWhy = fly(honestS)
	local glideArg = confirmed[1] and confirmed[1][8]
	check("flight server: a landing at the end of the glide, half a level of Wing Power counted, is accepted and paid in full; LaunchConfirmed sends the glide",
		fsSwaps == 1 and honest ~= nil and near(honest.FinalS, honestS) and hWhy == "" and near(glideArg, g6[4]),
		string.format("final %s of %.1f, glide arg %s, rejects '%s'", tostring(honest and honest.FinalS), honestS, tostring(glideArg), tostring(hWhy)))
	local cheatS = honestS + 400 -- the client claims a longer way
	local cheat, cWhy = fly(cheatS)
	check("flight server: a claim of a longer way than wings and training fly is clamped to the run's budget and shadow-scored (LandingBeyondReach)",
		cheat ~= nil and near(cheat.FinalS, honestS) and string.find(tostring(cWhy), "LandingBeyondReach", 1, true) ~= nil,
		string.format("final %s of %.1f claimed, rejects '%s'", tostring(cheat and cheat.FinalS), cheatS, tostring(cWhy)))
	-- the warp launch (2026-12-25): never past the first section he has not seen, never with under 12 s left, or not at all
	do
		local function at(tier, seen)
			local v, s = LuckMath.FlightBudget(tier, 1, tier, 0)
			return LuckMath.WarpStart(v, s, seen), v, s
		end
		local near1, v1 = at(16, 16)
		local new1 = at(16, 9)
		local _, vs, ss = at(16, 16)
		check("warp launch: tier 16 starts before its own section, a player who knows 9 sections before the tenth, tier 1 not at all",
			near1 <= ZonesConfig.List[16].StartS and near1 > ZonesConfig.List[13].StartS and new1 == ZonesConfig.List[10].StartS - LuckMath.WARP_LEAD * v1 and at(1, 16) == 0
				and (ss - near1) / vs >= LuckMath.WARP_FLIGHT - 1e-6, string.format("%.0f, %.0f, %.0f", near1, new1, at(1, 16)))
		flySave.EquippedWingTier, flySave.Workshop, flySave.WingPower = 12, lv(12, 12, 12), 0
		fly(endOf(12, 12))
		local d = confirmed[#confirmed]
		check("warp launch: the dash costs no stamina: what LaunchConfirmed sends is the way from where it ends", d[7] ~= nil and d[7].Warp == true and near(d[6], (endOf(12, 12) - d[7].StartS) / d[3] - d[8] * LuckMath.GLIDE_PACE), tostring(d[6]))
		flySave.EquippedWingTier, flySave.Workshop, flySave.WingPower = 2, lv(2, 2, 2), 0
		local np, nChar = flyer({ DataLoaded = true, BestZone = 1 })
		FS.onLaunch(np, 1, "Good")
		local nr = FS.runs[np]
		check("flight server: the first flight into a section is as much longer as its film takes", nr ~= nil and near(nr.BaseMaxS / nr.MaxSpeed, LuckMath.WARP_FLIGHT + LuckMath.ARRIVAL), nr and nr.BaseMaxS / nr.MaxSpeed)
		nChar:Destroy()
		flySave.EquippedWingTier, flySave.Workshop, flySave.WingPower = 6, lv(6, 6, 6), Workshop.Cost(7) / 2
	end
	-- the airship: trips by the clock, a full hold waits, a clock that goes back or an empty crew brings nothing
	do
		local own = SSS.Systems.AirshipServer:Clone() -- on this copy of the config: Studio keeps the one it required first
		own.Source = string.gsub(own.Source, 'ReplicatedStorage:WaitForChild%("Config", 10%)', "script.Parent.Config")
		own.Parent = tmp
		local Air = require(own)
		local T = 300
		local function ship(o)
			local data = { BestZone = 10, OwnedPets = { p1 = { SpeciesId = "SkyChick" } }, Airship = { Trip = "Money", Crew = { "p1" }, Since = 1000, Hold = {}, Speed = 1, Cargo = 1, Cabin = 1, Treasures = {}, Boosts = {} } }
			for k, v in o or {} do
				if data.Airship[k] ~= nil then data.Airship[k] = v else data[k] = v end
			end
			return data
		end
		local d1, d2, d3, d4, d5 = ship(), ship(), ship({ Crew = {} }), ship({ BestZone = 9 }), ship({ Crew = { "gone", "p1" } })
		local c1, c2 = Air.Settle(d1, 1000 + 2 * T + 50), Air.Settle(d2, 1000 + 100 * T)
		check("airship: two trips and a bit bring two crates and go on; a hold of six is full after any time away",
			c1 == 2 and d1.Airship.Since == 1000 + 2 * T and math.abs(d1.Airship.Hold[2].C - 0.5 / 3) < 1e-9 and c2 == 6 and #d2.Airship.Hold == 6 and Air.Settle(d2, 1000 + 200 * T) == 0,
			string.format("%d, %d, carried %.3f", c1, c2, d1.Airship.Hold[1].C))
		check("airship: no crew, too early a section or a clock that goes back bring nothing; a pet that is gone leaves the crew",
			Air.Settle(d3, 9e9) == 0 and Air.Settle(d4, 9e9) == 0 and Air.Settle(ship(), 5) == 0 and Air.Settle(d5, 1000 + T) == 1 and #d5.Airship.Crew == 1)
		-- More Crew never makes a crate worth less: the same pets carry the same, one more pet adds to it
		local few, more = ship({ Cabin = 5 }), ship({ Cabin = 5, Crew = { "p1", "p2" }, OwnedPets = { p1 = { SpeciesId = "SkyChick" }, p2 = { SpeciesId = "SkyChick" } } })
		Air.Settle(few, 1000 + T)
		Air.Settle(more, 1000 + T)
		check("airship: more places never make a crate smaller", few.Airship.Hold[1].C == d1.Airship.Hold[1].C and more.Airship.Hold[1].C == 2 * d1.Airship.Hold[1].C)
		-- a crate keeps its own trip; a faster ship brings more; the first ship's save is taken over
		local d6, d7 = ship({ BestZone = 16, Trip = "Luck" }), ship({ Speed = 6 })
		Air.Settle(d6, 1000 + T)
		d6.Airship.Trip = "Rainbow"
		Air.Settle(d6, 1000 + 2 * T)
		local d8 = ship()
		d8.Airship.Level, d8.Airship.Crates, d8.Airship.Load = 7, 2, 1.5
		d8.Airship.Boosts = { { M = 7 }, { M = 5, L = 3, Size = "Big" }, { M = 9, Rings = 4 } }
		Air.Settle(d8, 1000)
		Air.Settle(d8, 1000)
		local b = d8.Airship.Boosts
		check("airship: boosts that waited in an older save are luck, the luck beside them in it", b[1].M == 7 and b[2].M == 15 and b[2].L == nil and b[2].Size == "Big" and b[3].M == 9 and b[3].Rings == nil)
		check("airship: a crate keeps the trip it came from; a faster ship brings more; the old save becomes the new one",
			d6.Airship.Hold[1].T == "Luck" and d6.Airship.Hold[2].T == "Rainbow" and Air.Settle(d7, 1000 + 2 * T) == 3
				and d8.Airship.Level == nil and d8.Airship.Load == nil and #d8.Airship.Hold == 2 and d8.Airship.Hold[1].C == 0.75 and d8.Airship.Speed == 6 and d8.Airship.Cabin == 5)
		-- the numbers: every list as long as its prices, dearer and better by level; the trips by section, two treasures each; the odds add up
		local A = require(tmp.Config.AirshipConfig)
		local good = true
		for _, key in A.Order do
			local up = A.Upgrades[key]
			for field, list in up do
				if type(list) == "table" then
					good = good and #list == #up.Cost
					for i = 2, #list do
						good = good and (if field == "Seconds" then list[i] < list[i - 1] elseif field == "Slots" or field == "Hold" then list[i] >= list[i - 1] else list[i] > list[i - 1])
					end
				end
			end
		end
		for i, trip in A.Trips do
			local own = 0
			for _, t in A.Treasures do
				own += if t.Zone == trip.Zone then 1 else 0
			end
			good = good and trip.Zone == A.UnlockZone + i - 1 and own == 2 and A.TripOf(trip.Key, trip.Zone) == trip and A.TripOf(trip.Key, trip.Zone - 1) == A.Trips[1]
			local sum = 0
			for x = 0, 9999 do
				sum += A.CrateAt(trip, x / 100).Mult / 10000
			end
			good = good and math.abs(sum * trip.Share * (if trip.Key == "Luck" then 2 else 1) - A.Worth(trip)) < 0.01
		end
		-- 2026-12-28: a crate is a boost for one flight: never under x2, more with every level, treasure and better crate, and the flights take them oldest first
		local one, trip = {}, A.Trips[1]
		local small, big, rich, rare = A.Boost(one, 0, trip, 1, 0), A.Boost(one, 1, trip, 1, 0), A.Boost({ Cargo = 6 }, 1, trip, 1, 14), A.Boost(one, 1, trip, 5, 0)
		check("airship: a crate's boost", small == 2 and big == 9 and rich > big and rare == 41, string.format("%d %d %d %d", small, big, rich, rare))
		local perks, weights = A.PerksIn({ M = 9, Size = A.PerkOf("Size", 2), Perfect = A.PerkOf("Perfect", 1), Shiny = A.PerkOf("Shiny", 1) }), 0
		for _, e in A.Extras do
			weights += e.Weight
		end
		check("airship: the perks of a boost in words, a better crate has a better one, the weights leave crates with only the boost",
			#perks == 3 and perks[1].Name == "PERFECT START" and perks[2].Name == "LARGE PETS" and perks[2].Row[1] == "Large" and perks[3].Name == "SHINY PETS"
				and #A.PerksIn({ M = 5 }) == 0 and A.PerkOf("Luck", 1) == nil and weights < 100, weights .. " " .. (perks[2] and perks[2].Name or ""))
		check("airship: levels, trips, treasures and crate odds fit together", good and #A.Treasures == 14 and A.Look({}) == 1 and A.Look({ Speed = 6, Cargo = 6, Cabin = 5 }) == 3)
	end
	-- the watchdog's live test: stamina 0 keeps a run in the air for its own glide-out (1.5 s + 8 s slack), not longer, and
	-- a run without a glide not at all
	local gp = flyer({ DataLoaded = true })
	FS.onLaunch(gp, 1, "Good")
	local gr = FS.runs[gp]
	if gr then
		gr.CurrentMaxS, gr.HardMaxS = 1e4, 1e4 -- (a save without a section flies in the first one only)
		local t = os.clock()
		local full = FS.stillFlying(gr, t)
		FS.onTelemetry(gp, gr.RunId, 1, 0)
		local gliding, after = FS.stillFlying(gr, t + 5), FS.stillFlying(gr, t + 10)
		FS.onTelemetry(gp, gr.RunId, 1, 3)
		local again = FS.stillFlying(gr, t + 60)
		gr.GlideS = 0
		FS.onTelemetry(gp, gr.RunId, 1, 0)
		check("flight server: a run at stamina 0 counts as flying only while its own glide-out lasts",
			full and gliding and not after and again and not FS.stillFlying(gr, t), string.format("%s %s %s %s", tostring(full), tostring(gliding), tostring(after), tostring(again)))
		flySave.SeenZone = 2
		gr.LastTelemetryClock -= 600
		FS.onTelemetry(gp, gr.RunId, 3125, 3)
		local seen = flySave.SeenZone
		flySave.SeenZone = 9
		FS.onTelemetry(gp, gr.RunId, 3145, 3)
		check("section films: the farthest section he flew into is remembered before he lands, and never lowered", seen == 4 and gp:GetAttribute("SeenZone") == 4 and flySave.SeenZone == 9, seen)
		FS.runs[gp] = nil
	else
		check("flight server: a run at stamina 0 counts as flying only while its own glide-out lasts", false, "no run: " .. table.concat(rejects, ","))
	end
	-- a pad launch: a pickup in reach is paid while the avatar still stands on the pad for the server, for 1.5 s only
	local tp = flyer({ DataLoaded = true })
	FS.onLaunch(tp, 1, "Good")
	local tr, paid = FS.runs[tp], {}
	if tr then
		tr.MaxSpeed, tr.CurrentMaxS, tr.HardMaxS = 612.5, 1e4, 1e4
		for n = 1, 60 do
			for _, id in { "P" .. n, "R" .. n } do
				local it = SpawnPlan.Find(tr.Seed, id)
				if it and it.S > 300 and it.S < 700 and #paid < 2 then
					table.insert(paid, id)
				end
			end
		end
	end
	if tr and #paid == 2 then
		tr.StartClock = os.clock() - 1.2
		FS.onPickup(tp, tr.RunId, paid[1])
		tr.StartClock = os.clock() - 1.7
		FS.onPickup(tp, tr.RunId, paid[2])
		check("flight server: a pickup claimed before the take-off replicates is paid; 1.5 s later one the avatar is nowhere near is refused (OffPath)",
			tr.Claimed[paid[1]] == true and not tr.Claimed[paid[2]] and string.find(table.concat(rejects, ","), "OffPath " .. paid[2], 1, true) ~= nil,
			table.concat(paid, ",") .. " | " .. table.concat(rejects, ","))
		FS.runs[tp] = nil
	else
		check("flight server: a pickup claimed before the take-off replicates is paid; 1.5 s later one the avatar is nowhere near is refused (OffPath)",
			false, tr and "fewer than 2 pickups between 300 and 700 studs" or "no run: " .. table.concat(rejects, ","))
	end
	-- 2026-12-25: rings in a row (three, one left out, two more), and the lanes of the forks
	local rp, _, rRoot = flyer({ DataLoaded = true })
	FS.onLaunch(rp, 1, "Good")
	local rr = FS.runs[rp]
	if rr then
		rr.CurrentMaxS, rr.HardMaxS = 1e4, 1e4
		for _, n in { 1, 2, 3, 5, 6 } do
			rr.StartClock = os.clock() - 1e3
			local it = SpawnPlan.Find(rr.Seed, "R" .. n)
			rRoot.Position = CorridorMath.worldPos(it.S, it.Ox, it.Oy)
			FS.onPickup(rp, rr.RunId, it.Id)
		end
		check("flight server: a ring left out ends a streak, the longest one counts", rr.Rings == 5 and rr.Streak == 2 and rr.BestStreak == 3, string.format("%d rings, %d, best %d", rr.Rings, rr.Streak, rr.BestStreak))
		local want = LuckMath.START_LUCK.Good + SpawnPlan.RingLuck(1 + 1.25 + 1.5 + 1 + 1.25, SpawnPlan.RingsOn(rr.Seed, rr.StartS, rr.BaseMaxS - rr.GlideS)) - 1
		check("flight server: its hoops are the run's luck (RunLuckX), on top of what the start gave", rr.RingsAhead > 5 and math.abs(rp:GetAttribute("RunLuckX") - want) < 0.006, string.format("x%s of %d hoops", tostring(rp:GetAttribute("RunLuckX")), rr.RingsAhead))
		FS.runs[rp] = nil
	else
		check("flight server: a ring left out ends a streak, the longest one counts", false, "no run: " .. table.concat(rejects, ","))
	end
	do
		local near, lanes = 0, 0
		local list, byId = SpawnPlan.Build(77)
		for z = SpawnPlan.FORK_FROM, #ZonesConfig.List do
			for k = 1, SpawnPlan.FORK_EACH do
				local l, r = byId["F" .. z .. "L" .. k], byId["F" .. z .. "R" .. k]
				if l and r and l.Effect == "RunLuck" and r.Effect == "Stardust" and r.Ox - l.Ox > 3 * SpawnPlan.PICKUP_RADIUS and l.S == r.S then
					lanes += 1
				end
				for _, it in list do
					if l and it.Kind == "Ring" and math.abs(it.S - l.S) < 30 then
						near += 1
					end
				end
			end
		end
		check("forks: a luck lane and a money lane in every section from FORK_FROM on, no ring in them", lanes == 3 * (#ZonesConfig.List - SpawnPlan.FORK_FROM + 1) and near == 0, lanes .. " pairs, " .. near .. " rings near")
		-- 2027-01-01 (owner: luck for the run out of the hoops): x10 for (nearly) all, about x4 for half of them here and there, x2.5 for a third
		local function luckOf(n, share, seed)
			local rng, points, row, sum = Random.new(seed), 0, 0, 0
			for _ = 1, 400 do
				points, row = 0, 0
				for _ = 1, n do
					row = if rng:NextNumber() < share then row + 1 else 0
					points += if row > 0 then SpawnPlan.RingPoints(row) else 0
				end
				sum += SpawnPlan.RingLuck(points, n) / 400
			end
			return sum
		end
		local none, third, half, all = luckOf(20, 0, 1), luckOf(20, 1 / 3, 2), luckOf(20, 0.5, 3), luckOf(20, 1, 4)
		local rowOfTen = 0
		for k = 1, 10 do
			rowOfTen += SpawnPlan.RingPoints(k)
		end
		check("hoops: x1 with none, x2.5 for a third, x4 for half, x10 for all, more for ten in a row than for ten here and there", math.abs(none - 1) < 1e-6 and math.abs(third - 2.5) < 0.5 and math.abs(half - 4) < 0.5 and math.abs(all - 10) < 1e-6
			and SpawnPlan.RingLuck(rowOfTen, 20) > 5 and math.abs(luckOf(4, 1, 5) - 10) < 1e-6 and SpawnPlan.RingLuck(0, 0) == 1, string.format("%.2f %.2f %.2f %.2f", none, third, half, all))
	end
	-- a dash: nothing that lies before its end, and nothing at all before his body is there (2027-01-02: a cheater whose body stayed on the pad had it all)
	do
		flySave.EquippedWingTier, flySave.Workshop, flySave.WingPower = 12, lv(12, 12, 12), 0
		local p, char, root = flyer({ DataLoaded = true, BestZone = 16 })
		FS.onLaunch(p, 1, "Good")
		local run = FS.runs[p]
		local behind, ahead
		for _, it in if run then (SpawnPlan.Build(run.Seed)) else {} do
			if it.Kind == "Ring" and it.S < run.StartS - 100 then
				behind = it
			elseif it.Kind == "Ring" and it.S > run.StartS + 30 and (not ahead or it.S < ahead.S) then
				ahead = it
			end
		end
		if behind and ahead then
			run.StartClock -= 4
			FS.onPickup(p, run.RunId, behind.Id)
			local first = rejects[#rejects]
			task.spawn(FS.onPickup, p, run.RunId, ahead.Id)
			task.wait(3.3) -- FlightServer ARRIVE_WAIT
			check("flight server: a hoop behind a dash's start is refused, and one before him while his body stays on the pad", not run.Claimed[behind.Id] and first == "BehindStart" and not run.Claimed[ahead.Id]
				and string.find(tostring(rejects[#rejects]), "OffPath " .. ahead.Id, 1, true) ~= nil and run.Rings == 0, table.concat(rejects, ","))
			task.spawn(FS.onPickup, p, run.RunId, ahead.Id)
			task.wait(0.3)
			local early = run.Claimed[ahead.Id]
			root.Position = CorridorMath.worldPos(ahead.S + 5, ahead.Ox, ahead.Oy)
			task.wait(0.2)
			check("flight server: his body comes a moment later than in his own game: the hoop is his then", not early and run.Claimed[ahead.Id] == true and run.Rings == 1)
		else
			check("flight server: a dash with hoops behind and before its start", false, run and run.StartS or "no run: " .. table.concat(rejects, ","))
		end
		FS.runs[p] = nil
		char:Destroy()
		flySave.EquippedWingTier, flySave.Workshop, flySave.WingPower = 6, lv(6, 6, 6), Workshop.Cost(7) / 2
	end
	-- the intro starts in the air: a ring claimed while the avatar still stands at the spawn on the server is paid as soon as
	-- the avatar is there; from then on a ring it is nowhere near is refused
	flySave.IntroDone = false
	local ip, iChar, iRoot = flyer({ DataLoaded = true, IntroPending = true })
	FS.onLaunch(ip, 1, "Good")
	local intro = FS.runs[ip]
	if intro then
		intro.StartClock -= 2
		task.spawn(FS.onPickup, ip, intro.RunId, "R1")
		local early, r1 = #rejects, SpawnPlan.Find(intro.Seed, "R1")
		iRoot.Position = CorridorMath.worldPos(math.max(r1.S, intro.StartS) + 5, r1.Ox, r1.Oy)
		task.wait(0.2)
		FS.onPickup(ip, intro.RunId, "R3")
		check("flight server: the intro's first ring, claimed before the avatar's jump replicates, is paid; after it a far ring is refused (OffPath)",
			intro.Claimed.R1 == true and early == 0 and not intro.Claimed.R3 and string.find(table.concat(rejects, ","), "OffPath R3", 1, true) ~= nil,
			table.concat(rejects, ","))
	else
		check("flight server: the intro flight starts", false, "no run")
	end
	iChar:Destroy()
	flySave.IntroDone = true
end)
do -- a set that only tools/film_lab.py has put into its test game is missing for the players (2026-12-25)
	local sets, missing = game:GetService("ReplicatedStorage").Assets.FilmSets:GetChildren(), {}
	local src = game:GetService("StarterPlayer").StarterPlayerScripts:FindFirstChild("Sets", true).Source
	for name in string.gmatch(string.match(src, "WING_SETS = (%b{})"), '"(%a+)"') do
		local found = false
		for _, m in sets do
			found = found or string.sub(m.Name, 1, #name) == name
		end
		if not found then
			table.insert(missing, name)
		end
	end
	check("every wing film's set is in the place", #missing == 0, table.concat(missing, " "))
end
do -- the list of the true chances (LuckMath.Outcomes) are the ones that are rolled
	local L = require(tmp.Shared.LuckMath) -- the copy of this run: Studio keeps the first version it has read
	local bad = {}
	for zone = 1, 16 do
		for _, luck in { 1, 10 } do
			for _, event in { "none", "Solar", "Storm", "Eclipse", "Frost" } do
				local on = if event == "none" then nil else event
				local pets, sizes, looks = L.Outcomes(zone, luck, on)
				local sum = { 0, 0, 0 }
				for i, list in { pets, sizes, looks } do
					for _, e in list :: any do
						sum[i] += e.Chance or e.chance
					end
				end
				local same = L.RollChance(pets, pets[1].speciesId, sizes[1].Id, looks[1].Id, on, zone)
				local mine = pets[1].chance * sizes[1].Chance * looks[1].Chance
				if math.abs(sum[1] - 1) > 1e-6 or math.abs(sum[2] - 1) > 1e-6 or math.abs(sum[3] - 1) > 1e-6 or math.abs(same - mine) > 1e-9 then
					table.insert(bad, string.format("%d/%d/%s %.4f %.4f %.4f %.2g %.2g", zone, luck, event, sum[1], sum[2], sum[3], same, mine))
				end
			end
		end
	end
	check("the odds list sums to 100% and matches the roll", #bad == 0, table.concat(bad, ", ", 1, math.min(#bad, 6)))
end
if not okAll then
	fails += 1
	table.insert(out, "FAIL exception " .. tostring(err))
end
tmp:Destroy()
return string.format("GATE0 %s (%d fails)\n%s", fails == 0 and "PASS" or "FAIL", fails, table.concat(out, "\n"))
