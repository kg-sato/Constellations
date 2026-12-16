--!nocheck
-- econ_sim (Edit; run it with tools/playtest_sim.py): plays many fake players through the game's own config, odds and
-- pay rules (clones of ReplicatedStorage.Config and Shared, so the newest source counts and OVERRIDE can change numbers
-- without touching the place) and returns when each of them reaches every upgrade.
-- The rules below copy FlightServer.land, HubServer.tickPlayer / AwardBreakthroughs and PetGachaServer.rollPets.
local OPT = OPTIONS -- filled in by playtest_sim.py
local RS = game:GetService("ReplicatedStorage")
local old = RS:FindFirstChild("_EconSim")
if old then
	old:Destroy()
end
local box = Instance.new("Folder")
box.Name = "_EconSim"
for _, n in { "Config", "Shared" } do
	RS[n]:Clone().Parent = box
end
box.Parent = RS
local function req(folder, name)
	return require(box[folder][name])
end
local Pets, Wings, Zones, Shop, Events = req("Config", "PetsConfig"), req("Config", "WingsConfig"), req("Config", "ZonesConfig"), req("Config", "ShopConfig"), req("Config", "EventsConfig")
local C = { Pets = Pets, Wings = Wings, Zones = Zones, Shop = Shop, Events = Events }
do
	OVERRIDE
end
local Luck, Spawn = req("Shared", "LuckMath"), req("Shared", "SpawnPlan")
C.Luck = Luck
do
	LATE
end

local TIER = {}
for r, d in Pets.Rarities do
	TIER[r] = d.Tier
end
local function stats(p)
	return Pets.EquipStatsFor(p.SpeciesId, p.SizeTier, p.MutMod)
end
local function equipScore(p)
	local s, top, n = stats(p), Pets.EquipStats, #Pets.RarityOrder
	return s.StardustPct / top.StardustPct[n] + s.WingPowerPct / top.WingPowerPct[n] + s.SpeedPct / top.SpeedPct[n] + s.Luck / top.Luck[n]
end

local lastYield = os.clock()
local function play(seed, skill)
	local rng = Random.new(seed)
	local t, dust, wp, wing, best = 0, 0, 0, 1, 0
	local pets, count, index, uid = {}, 0, {}, 0
	local peds, bag, multi, speedPct, luckAdd, minTier, pity = 4, 50, 1, 0, 0, 0, 0
	local od, odLeft, dailyEnd, dailyLuck = 0, 0, 0, 0
	local claimedIndex, chest = {}, {}
	local equipped, income = nil, 0
	local log, seen, curve = {}, {}, {}
	local surgeZone, surgeEnd, nextSurge = nil, 0, 30
	local major, majorEnd, nextMajor = nil, 0, rng:NextInteger(Events.MajorIntervalMin, Events.MajorIntervalMax)
	local flights, trainWant = 0, 0
	local levels = {} -- ShopConfig.Ladders: key -> level bought
	local function mark(name, kind)
		if not seen[name] then
			seen[name] = true
			table.insert(log, { name, math.floor(t * 10) / 10, kind, flights })
		end
	end
	local function trainRate()
		return (Shop.LadderValue("Training", levels)) * Wings.List[wing].WingPowerMult * (if odLeft > 0 then Events.Overdrive.WingPowerMult else 1)
	end
	local function refresh()
		local eq, es, ei = nil, -1, 0
		for u, p in pets do
			local s = equipScore(p)
			if s > es or s == es and p.inc < ei then
				eq, es, ei = u, s, p.inc
			end
		end
		equipped = eq
		local list = {}
		for u, p in pets do
			if u ~= eq then
				table.insert(list, p.inc)
			end
		end
		table.sort(list, function(a, b)
			return a > b
		end)
		local n = 0
		for _ in index do
			n += 1
		end
		local pct = (if eq then stats(pets[eq]).StardustPct else 0) + n * Pets.IndexStardustPctPerPet
		income = 0
		for k = 1, math.min(peds, #list) do
			income += list[k]
		end
		income *= (1 + pct / 100) * (Shop.LadderValue("Income", levels))
	end
	local function pass(dt, landing, training)
		t += dt
		dust += income * dt
		if training then
			wp += trainRate() * dt
		end
		od = math.min(Events.Overdrive.Max, od + Events.Overdrive.PerSecondOnline * dt)
		if odLeft > 0 and not landing then
			odLeft = math.max(0, odLeft - dt)
		end
		while t >= nextSurge do
			surgeZone, surgeEnd = rng:NextInteger(1, math.clamp(math.max(1, best) + 1, 1, #Zones.List)), nextSurge + Events.Surge.ActiveSeconds
			nextSurge += Events.Surge.CycleSeconds
		end
		if t >= nextMajor then
			local x, total = rng:NextNumber(), 0
			for _, e in Events.Major do
				total += e.Weight
			end
			x *= total
			for _, e in Events.Major do
				x -= e.Weight
				if x < 0 then
					major = e
					break
				end
			end
			majorEnd = nextMajor + Events.MajorDurationSeconds
			nextMajor = majorEnd + rng:NextInteger(Events.MajorIntervalMin, Events.MajorIntervalMax)
		end
	end
	local function luckNow()
		local l = 1 + luckAdd + (Shop.LadderValue("Luck", levels)) + Luck.WingPowerLuck(wp) + (if equipped then stats(pets[equipped]).Luck else 0)
		l += (if odLeft > 0 then Events.Overdrive.LuckAdd else 0) + (if t < majorEnd and major then major.LuckAdd else 0)
		l += if t < dailyEnd then dailyLuck else 0
		for _, b in Events.PersonalBoosts do
			if t >= b.AtSeconds and t < b.AtSeconds + b.DurationSeconds then
				l += b.LuckAdd
			end
		end
		return l
	end
	local function add(id, size, mut)
		if not index[id] then
			index[id] = true
			mark("new " .. Pets.ById[id].Name, "pet")
			local done = true
			for _, d in Pets.List do
				if d.Section == Pets.ById[id].Section and Pets.NeededForIndexClear(d) and not index[d.Id] then
					done = false
				end
			end
			if done then
				local z = Pets.ById[id].Section
				mark("index section " .. z .. " complete", "goal")
				if next(claimedIndex) == nil then
					peds = math.min(10, peds + 1)
				else
					speedPct += 10
				end
				claimedIndex[z] = true
			end
		end
		local p = { SpeciesId = id, SizeTier = size, MutMod = mut }
		p.inc = Luck.PedestalIncome(p, 0, 0)
		if count >= bag then -- a full bag: the player deletes the worst half of the bag
			local l = {}
			for u, q in pets do
				if u ~= equipped then
					table.insert(l, { u, q.inc })
				end
			end
			table.sort(l, function(a, b)
				return a[2] < b[2]
			end)
			for k = 1, math.floor(#l / 2) do
				pets[l[k][1]] = nil
				count -= 1
			end
			mark("bag full", "wall")
		end
		uid += 1
		pets[uid] = p
		count += 1
	end
	local function shopping()
		local again = true
		while again do
			again = false
			local nw = Wings.List[wing + 1]
			if nw and dust >= nw.Cost then
				pass(OPT.shopSeconds)
				dust -= nw.Cost
				wing += 1
				mark("wings " .. wing, "buy")
				again = true
			end
			for _, l in Shop.Ladders do
				local value, n, cost, nextValue = Shop.LadderValue(l.Key, levels)
				-- a cheaper upgrade first, but never one that puts the next wings far off; a bag only when it is filling up
				if cost and dust >= cost * (if l.Key == "Bag" and count < bag * 0.6 then 4 else 1) and (not nw or cost <= nw.Cost * OPT.side) then
					pass(OPT.menuSeconds)
					dust -= cost
					levels[l.Key] = n + 1
					mark(l.Key .. " " .. (n + 1), "buy")
					if l.Key == "Space" then
						peds = math.min(10, peds + nextValue - value)
					elseif l.Key == "Bag" then
						bag = math.max(bag, nextValue)
					end
					refresh()
					again = true
				end
			end
		end
	end
	local ringP, pickP, cloudP, perfect, miss = skill.ring, skill.pickup, skill.cloud, skill.perfect, skill.miss
	pass(OPT.joinSeconds)
	while t < OPT.minutes * 60 do
		-- hub: freebies, shopping, Overdrive, training
		if OPT.freebies then
			if not seen.daily and flights >= 3 then
				local d = Events.Daily.Rewards[1]
				dust += Events.Gift(d, best, 0)
				dailyEnd, dailyLuck = t + d.LuckMinutes * 60, d.LuckAdd
				mark("daily", "free")
				seen.daily = true
				pass(6)
			end
			for key, ch in Events.Chests do
				if flights >= 4 and t - (chest[key] or -1e9) >= ch.CooldownSeconds then
					chest[key] = t
					dust += Events.Gift(ch, best, 0)
					od = math.min(Events.Overdrive.Max, od + ch.OverdrivePct)
					mark("chest " .. key, "free")
					pass(3)
				end
			end
		end
		if flights >= 5 and not seen.tut then
			seen.tut = true
			od = math.max(od, Events.Overdrive.TutorialGrant)
		end
		shopping()
		if od >= Events.Overdrive.Max and odLeft <= 0 then
			od, odLeft = 0, Events.Overdrive.DurationSeconds
			mark("overdrive", "goal")
		end
		-- training: some seconds at the shrine after every flight
		if skill.train > 0 and flights >= 2 then
			pass(OPT.shopSeconds)
			pass(skill.train, false, true)
		end
		pass(OPT.padSeconds)
		-- flight
		flights += 1
		local x = rng:NextNumber()
		local timing = if x < perfect then "Perfect" elseif x > 1 - miss then "Miss" else "Good"
		local pct = speedPct + (if equipped then stats(pets[equipped]).SpeedPct else 0)
		local speed, baseMax = Luck.FlightBudget(wing, 1, timing, wp, pct)
		local hard = math.min(baseMax * Luck.HARD_MAX_MULT, Zones.CORRIDOR_LENGTH)
		local reach, runLuck, gain = baseMax, 0, 0
		for _, it in Spawn.Build(rng:NextInteger(1, 2147483646)) do
			if it.Kind == "Ring" and it.S <= reach and rng:NextNumber() < ringP then
				reach = math.min(hard, reach + speed * Luck.STAR_RING_STAMINA_SECONDS)
			end
		end
		for _, cl in Spawn.StormClouds() do
			if cl.S <= reach and cl.ZoneId > math.max(best, wing) and rng:NextNumber() < cloudP then
				reach = math.max(cl.S, reach - baseMax * Spawn.CLOUD_STAMINA_PENALTY)
			end
		end
		for _, it in Spawn.Build(rng:NextInteger(1, 2147483646)) do
			if it.Kind == "Pickup" and it.S <= reach and rng:NextNumber() < pickP then
				if it.Effect == "RunLuck" then
					runLuck += it.Amount
				else
					gain += it.Amount
				end
			end
		end
		pass(0.5 + reach / speed)
		local z = Zones.ZoneAt(reach)
		local zone = Zones.List[z]
		local surge = t < surgeEnd and surgeZone == z
		dust += math.floor(gain) + math.floor(reach * zone.StardustPerStud * (if surge then Events.Surge.StardustMult else 1))
		local petWp = if equipped then stats(pets[equipped]).WingPowerPct else 0
		wp += math.floor(reach * zone.WingPowerPerStud * Wings.List[wing].WingPowerMult * (if odLeft > 0 then Events.Overdrive.WingPowerMult else 1) * (1 + petWp / 100))
		od = math.min(Events.Overdrive.Max, od + Events.Overdrive.PerFlight)
		local card = 0
		for k = best + 1, z do
			local b = zone and Zones.List[k].Breakthrough
			peds = math.min(10, peds + (b.Pedestals or 0))
			od = math.min(Events.Overdrive.Max, od + (b.OverdrivePct or 0))
			speedPct += b.SpeedPct or 0
			luckAdd += b.LuckAdd or 0
			multi = math.max(multi, b.MultiPetTier or 0)
			if b.GuaranteedRarityMin then
				minTier = math.max(minTier, TIER[b.GuaranteedRarityMin])
			end
			if k >= 2 then
				mark("section " .. k, "section")
				card = 2.5
			end
		end
		best = math.max(best, z)
		-- pets
		local luck = math.clamp(luckNow() + runLuck + (if surge then Events.Surge.LuckAdd else 0), 1, Events.LuckCap)
		local event = if t < majorEnd and major then major.Id else nil
		local longest = 0
		local base = Luck.GetZoneTable(z, luck)
		for i = 1, multi do
			local rareTier = Pets.RareTier(z)
			local want = math.max(if i == 1 then minTier else 0, if pity >= Events.PityMax then rareTier else 0)
			local rates = if want > 1 then Luck.GetZoneTable(z, luck, want) else base
			if #rates == 0 then
				rates = base
			end
			local r = Luck.Roll(rates, rng)
			local tier = TIER[r.rarity]
			if tier >= minTier then
				minTier = 0
			end
			pity = if tier >= rareTier then 0 else pity + 1
			local size = Luck.RollSize(rng)
			local mut = Luck.RollMutation(rng, event)
			local n = 1 / math.max(Luck.RollChance(base, r.speciesId, size, mut, event), 1e-15)
			for _, lim in { 100, 1000, 10000, 100000 } do
				if n >= lim then
					mark("roll 1 in " .. lim, "luck")
				end
			end
			if tier >= 3 then
				mark("first " .. r.rarity, "luck")
			end
			if size ~= "Normal" then
				mark("first " .. size, "luck")
			end
			if mut ~= "None" then
				mark("first modifier", "luck")
				mark("first " .. mut, "luck")
			end
			longest = math.max(longest, Pets.Rarities[r.rarity].WakeSeconds)
			add(r.speciesId, size, mut)
		end
		refresh()
		pass(longest * skill.watch + Pets.Wake.PerExtraPet * (multi - 1) * skill.watch + card + OPT.returnSeconds, true)
		local m = math.floor(t / 60)
		if not curve[m] then
			curve[m] = { math.floor(income * 10) / 10, math.floor(dust), math.floor(wp), wing, best, flights, math.floor(luck * 100) / 100, math.floor(reach) }
		end
		if os.clock() - lastYield > 0.02 then
			task.wait()
			lastYield = os.clock()
		end
	end
	return log, curve
end

local out = {}
for name, skill in OPT.skills do
	local runs = {}
	for k = 1, OPT.players do
		local log, curve = play(OPT.seed + k, skill)
		local c = {}
		for m, v in curve do
			if m % OPT.curveStep == 0 then
				c[tostring(m)] = v
			end
		end
		table.insert(runs, { log = log, curve = c })
	end
	out[name] = runs
end
box:Destroy()
return "SIM " .. game:GetService("HttpService"):JSONEncode(out)
