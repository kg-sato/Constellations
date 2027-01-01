--!nocheck
-- econ_sim (Edit; run it with tools/playtest_sim.py): plays many fake players through the game's own config, odds and
-- pay rules (clones of ReplicatedStorage.Config and Shared, so the newest source counts and OVERRIDE can change numbers
-- without touching the place) and returns when each of them reaches every upgrade.
-- The rules below copy FlightServer.land, HubServer.tickPlayer / AwardBreakthroughs and PetGachaServer.OfferLanding.
-- 2026-12-25 (owner: "record every single piece of progression and a timestamp"): three pets a landing and he takes one, the
-- starter pet, the playtime gifts, the index money and the films' real lengths are played as well (before, a player here was
-- poorer than a real one). OPT.diary also returns everything that happened to a player, with its second, and his time by what
-- he does in each section (tools/progress_log.py); OPT.sessions = minutes a visit, a day apart, the next days included.
-- OPT.boostAt, OPT.boost = the section whose first arrival unlocks a feature, and what it multiplies his money by (tools/pace.py).
-- 2026-12-25 (evening): a flight starts at LuckMath.WarpStart, rings, clouds and the timing no longer change its distance, and the
-- pet airship of section 10 brings its crates (AirshipServer; OPT.ship = false plays without it).
-- 2027-01-01 (evening): no lock on the way (LuckMath.Place), the wind of the best section trains him, luck multiplies and comes out of the hoops.
-- OPT.stubborn = he trains his whole time even when the next section is open already (the hardest test that nobody skips one);
-- OPT.trainPass = the multiplier of a training pass. Returned beside the times: rolls = each landing's section and luck, skips = the sections
-- a player never landed in, the table of the rarities he met.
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
local Workshop, Ship = req("Config", "WorkshopConfig"), req("Config", "AirshipConfig")
local C = { Pets = Pets, Wings = Wings, Zones = Zones, Shop = Shop, Events = Events, Workshop = Workshop, Ship = Ship }
do
	OVERRIDE
end
local Luck, Spawn = req("Shared", "LuckMath"), req("Shared", "SpawnPlan")
-- seconds measured in the live game (tools/wake_probe.py, 2026-12-25; the short fall and the short films 2026-12-26): the fall up to the
-- pick (whole for the first landing in a section, the crash alone unless the section's rarest pet is in a cloud), the pick, then to the hub: a plain pet he has, the summary's pictures, what comes on top of a whole and of a short film
-- 2027-01-01: one fall of about 4 s for every landing (the first a little longer), and a tap more at the pick; the count of the "1 in N" by LuckMath.CountSteps
local FILM = { FallWhole = 6, Fall = 4, Crash = 4, Pick = 2.5, Quick = 3.1, Pictures = 0, Whole = 3.5, Short = 3.5, Takeoff = 3.5, Section = 5.7, Trained = 4, Wings = 20.7, -- (the wings: on top of shopSeconds)
	WholeLength = { Common = 7.1, Rare = 6.9 }, -- far shorter than their RevealSeconds (the server's longest wait) since 2026-12-27
	ShortLength = { Common = 4.6, Uncommon = 5.9, Rare = 6.6, Epic = 9.2, Legendary = 9.5 } } -- the films with the new creatures and wings, 2026-12-27
C.Luck = Luck
do
	LATE
end

-- what the count in a reveal takes more than the 1.5 to 6 s the lengths above were measured with
local function counting(r, size, mut)
	local n = Luck.ShownOneIn(nil, { SpeciesId = r.speciesId, SizeTier = size, MutMod = mut })
	return select(2, Luck.CountSteps(n)) - math.clamp(1.5 + 0.9 * math.log10(n / 5), 1.5, 6)
end

-- A run's speed, its stamina's distance, the glide-out's distance and seconds (LuckMath.FlightBudget)
local function budget(tier, trained, pct)
	local speed, _, stam, glide = Luck.FlightBudget(tier, 1, trained, pct)
	return speed, speed * stam, glide * speed * Luck.GLIDE_PACE, glide
end

local TIER = {}
for r, d in Pets.Rarities do
	TIER[r] = d.Tier
end
local function stats(p)
	return Pets.EquipStatsFor(p.SpeciesId, p.SizeTier, p.MutMod)
end

local lastYield = os.clock()
local function play(seed, skill)
	local rng = Random.new(seed)
	local t, dust, wp, wing, best = 0, 0, 0, 1, 0
	local pets, count, index, uid = {}, 0, {}, 0
	local peds, bag, multi, speedPct, luckAdd, minTier, pity = 4, 50, 1, 0, 0, 0, 0
	local potionEnd, dailyEnd, dailyLuck = 0, 0, 0
	local claimedIndex, chest = {}, {}
	local equipped, income, bestS = nil, 0, 0
	local log, seen, curve = {}, {}, {}
	local flights, rolls = 0, {}
	-- the diary: what he does now, his seconds by that in each section, the next round sums of money and income to report
	local diary, doing, spentBy, nextDust, nextIncome, peak = {}, "hub", {}, 1000, 10, 0
	-- this visit: its start, its number, the playtime gifts opened; the hours between the visits; his boosts; the tree's fund
	local visitAt, day, gifts, away, moneyEnd, trainEnd, fund, streakDay = 0, 1, 0, 0, 0, 0, 0, 0
	local function note(kind, text, data)
		if OPT.diary then
			table.insert(diary, { t = math.floor(t * 10) / 10, k = kind, x = text, d = data, day = if day > 1 then day else nil, f = flights, z = math.max(best, 1) })
		end
	end
	local surgeZone, surgeEnd, nextSurge = nil, 0, 30
	local major, majorEnd, nextMajor = nil, 0, rng:NextInteger(Events.MajorIntervalMin, Events.MajorIntervalMax)
	-- Frostfall (OPT.frost; FrostServer): Boreas' visits, the Snowflakes of the frosty pets he trades in (every one that finds no place in the pen),
	-- and a potion drunk as soon as they pay one
	local F, shift, flakes, visit, god = Events.Frost, if OPT.frost then rng:NextInteger(0, Events.Frost.CycleSeconds - 1) else 0, 0, -1, false
	local function frosty()
		return OPT.frost and (t + shift) % F.CycleSeconds < F.ActiveSeconds
	end
	-- the airship: its three levels, when its crate comes, the crates in the hold, what its crew carries, the treasures found.
	-- It sails where the money is best, or on OPT.trip as soon as that is open
	local ship, shipAt, crates, carry, treasures = { Speed = 1, Cargo = 1, Cabin = 1 }, math.huge, 0, 0, {}
	local boosts = {} -- the flights to come that pay more
	local function shipTrip()
		local pick = Ship.TripOf(OPT.trip, best)
		for _, trip in Ship.Trips do
			if best >= trip.Zone and pick.Key ~= OPT.trip and Ship.Worth(trip) > Ship.Worth(pick) then
				pick = trip
			end
		end
		return pick
	end
	local levels = {} -- ShopConfig.Ladders: key -> level bought
	local lv, spent, tiers = { WingSize = 0, TopSpeed = 0, Glide = 0 }, 0, {} -- Wing Workshop levels, Wing Power spent there
	local function mark(name, kind)
		if not seen[name] then
			seen[name] = true
			if kind == "goal" or kind == "wall" then
				note(kind, name)
			end
			table.insert(log, { name, math.floor(t * 10) / 10, kind, flights })
		end
	end
	-- each wing tier: seconds on it, Wing Power earned on it, today's Good flight when it was bought, its full Workshop's
	-- Good flight (every stat at the tier's cap), the Workshop price of its level and the Wing Power held when it was bought
	local function enter()
		tiers[wing] = { 0, 0, 0, math.floor(Luck.Flies(wing, wing)), Workshop.Cost(wing), math.floor(wp) }
	end
	local function trainRate() -- HubServer trainRate: standing there, without the multiplier of the training itself
		return Wings.List[wing].WingPowerMult * Workshop.WindOf(best).Mult
	end
	local function trainX()
		return (OPT.trainPass or 1) * (if t < trainEnd then Shop.TrainBoost.Mult else 1)
	end
	local function level() -- the training's level (HubServer levelUp)
		return math.min(lv.WingSize, lv.TopSpeed, lv.Glide)
	end
	local function train(n) -- ProfileManager.AddWingPower
		wp += n
		return n
	end
	local function ready() -- his next flight reaches a new section (TunnelRules.Road)
		return Luck.Place(wing, Luck.Trained(level(), wp), speedPct) >= math.max(best, 1)
	end
	local function potion(minutes) -- the 2x Luck of the chests and the new sections, as HubServer's addPotion
		potionEnd = math.max(t, potionEnd) + (minutes or 0) * 60
	end
	local function refresh()
		local eq = nil -- nobody flies along any more (Day 20), so no pet adds luck, speed or money: `equipped` stays nil
		local list = {}
		for _, p in pets do
			table.insert(list, p.inc)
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
		local spare = {} -- the crew: the rarest of the pets that are not in the pen
		for _, p in pets do
			if p.inc < (list[peds] or 0) then
				local def = Pets.ById[p.SpeciesId]
				table.insert(spare, Ship.CarryOf(TIER[def.Rarity], def.Section == shipTrip().Zone))
			end
		end
		table.sort(spare, function(a, b)
			return a > b
		end)
		carry = 0
		local slots = Ship.At(ship, "Cabin", "Slots")
		for k = 1, math.min(#spare, slots) do
			carry += spare[k] / Ship.FullCrew
		end
		income *= (1 + pct / 100) * (Shop.LadderValue("Income", levels))
		if OPT.boostAt and best >= OPT.boostAt then
			income *= OPT.boost
		end
		while income >= nextIncome do
			note("income", "", { amount = nextIncome })
			nextIncome *= 10
		end
	end
	local function pass(dt, training)
		t += dt
		dust += income * dt * (if t < moneyEnd then 2 else 1)
		peak = math.max(peak, dust)
		while dust >= nextDust do
			note("money", "", { amount = nextDust })
			nextDust *= 10
		end
		if best >= Ship.UnlockZone and OPT.ship ~= false then
			local seconds = Ship.At(ship, "Speed", "Seconds")
			shipAt = math.min(shipAt, t + seconds)
			while shipAt <= t do
				crates, shipAt = math.min(crates + 1, Ship.At(ship, "Cabin", "Hold")), shipAt + seconds
			end
		end
		local z = math.max(best, 1)
		spentBy[z] = spentBy[z] or {}
		spentBy[z][doing] = (spentBy[z][doing] or 0) + dt
		local at = tiers[wing]
		at[1] += dt
		if training then
			at[2] += train(trainRate() * trainX() * dt * (OPT.flaps or 3)) -- he flaps some of the time: three times what standing there pays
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
			note("event", major.Name)
			nextMajor = majorEnd + rng:NextInteger(Events.MajorIntervalMin, Events.MajorIntervalMax)
		end
	end
	local function luckNow() -- ProfileManager.RecomputeLuck
		local times = {
			Sections = Luck.MilestoneX(luckAdd), Tree = (Shop.LadderValue("Luck", levels)), WingPower = Luck.WingPowerLuck(wp + spent),
			Potion = if t < potionEnd then 1 + Shop.LuckPotion.LuckAdd else 1, SkyEvent = if t < majorEnd and major then 1 + major.LuckAdd else 1,
			Daily = if t < dailyEnd then dailyLuck else 1, Passes = OPT.passLuck or 1,
		}
		for _, b in Events.PersonalBoosts do
			if t - visitAt >= b.AtSeconds and t - visitAt < b.AtSeconds + b.DurationSeconds then
				times.Gust = b.LuckX
			end
		end
		return Luck.EffectiveLuck(times)
	end
	local function add(id, size, mut, from, oneIn)
		note("pet", Pets.ById[id].Name, { rarity = Pets.ById[id].Rarity, size = if size ~= "Normal" then size else nil, mut = if mut ~= "None" then mut else nil, oneIn = oneIn and math.floor(oneIn), new = if index[id] then nil else true, from = from })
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
					speedPct += Events.IndexReward.SpeedPct
				end
				claimedIndex[z] = true
				local money = Events.IndexReward.Stardust[z] or 0
				dust += money
				note("free", "index reward, section " .. z, { money = money })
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
				enter()
				pass(FILM.Wings * skill.watch)
				note("wings", nw.Name, { cost = nw.Cost, n = wing })
				mark("wings " .. wing, "buy")
				again = true
			end
			-- the pen's and the tree's next level, but never one that puts the next wings far off
			for _, l in Shop.Ladders do
				local _, n, cost = Shop.LadderValue(l.Key, levels)
				if cost and dust >= cost and (not nw or cost <= nw.Cost * OPT.side) then
					pass(OPT.menuSeconds)
					dust -= cost
					levels[l.Key] = n + 1
					note("tree", l.Name, { cost = cost, n = n + 1 })
					mark(l.Key .. " " .. n + 1, "buy")
					if l.Key == "Income" then
						bag = math.max(bag, Shop.PenBag(n + 1))
						peds = math.min(10, peds + (if n + 1 == Shop.PenSpaceAt then 1 else 0))
					end
					refresh()
					again = true
				end
			end
			local up, price = nil, math.huge -- the ship's cheapest next level
			for _, key in Ship.Order do
				local cost = Ship.Upgrades[key].Cost[ship[key] + 1]
				if cost and cost < price then
					up, price = key, cost
				end
			end
			if best >= Ship.UnlockZone and OPT.ship ~= false and up and dust >= price and (not nw or price <= nw.Cost * OPT.side) then
				pass(OPT.menuSeconds)
				dust -= price
				ship[up] += 1
				note("ship", "airship " .. up, { cost = price, n = ship[up] })
				mark("airship " .. up .. " " .. ship[up], "buy")
				refresh()
				again = true
			end
			-- Wing Workshop: the training's next level (all three stats), as soon as it is paid (HubServer levelUp)
			local n = level() + 1
			local cost = Workshop.Cost(n)
			if n <= Workshop.MaxLevel and wp >= cost then
				pass(FILM.Trained)
				wp -= cost
				spent += cost
				for _, s in Workshop.Stats do
					lv[s] = math.max(lv[s], n)
				end
				note("training", "Training", { cost = cost, n = n })
				mark("workshop " .. n, "buy")
				again = true
			end
		end
	end
	local saves = 0 -- landings on which all three are saved (the save's SaveAllCredits)
	local function openGift(g, from) -- HubServer's openGifts
		local money = nil
		if g.Kind == "SaveAll" then
			saves += g.Count
			note("free", from, { what = "Save All 3 x" .. g.Count })
			return
		end
		if g.Kind == "Stardust" then
			money = Events.Gift(g, best, income)
			dust += money
		elseif g.Kind == "Potion" then
			potion(g.Minutes)
		elseif g.Kind == "Money" then
			moneyEnd = math.max(t, moneyEnd) + g.Minutes * 60
		elseif g.Kind == "Train" then
			trainEnd = math.max(t, trainEnd) + g.Minutes * 60
		end
		note("free", from, { money = money, what = if g.Kind == "Pet" then "pet" elseif money then nil else "2x " .. (if g.Kind == "Potion" then "Luck" elseif g.Kind == "Train" then "Training" else "Money"), minutes = g.Minutes })
		if g.Kind == "Pet" then
			add(Events.GiftPet(g, best), g.Size or "Normal", g.Mut or "None", from)
			refresh()
		end
	end
	local ringP, pickP, perfect, miss = skill.ring, skill.pickup, skill.perfect, skill.miss
	enter()
	pass(OPT.joinSeconds)
	note("visit", "day 1")
	while t < OPT.minutes * 60 do
		doing = "hub"
		-- the next day (OPT.sessions): every boost has run out, the gifts and the visit's boosts start again, and the time away has
		-- paid (OfflineServer: money, Wing Power and at most TreeLevels of the Sky Tree)
		if OPT.sessions and t - visitAt >= OPT.sessions * 60 then
			local R = Events.Rested
			local gone = math.min(24 * 3600 - OPT.sessions * 60, R.CapSeconds)
			away += 24 * 3600 - OPT.sessions * 60
			visitAt, day, gifts, potionEnd, dailyEnd, moneyEnd, trainEnd, surgeEnd, majorEnd = t, day + 1, 0, 0, 0, 0, 0, 0, 0
			note("visit", "day " .. day)
			local money, power = math.floor(income * gone * R.Rate), math.floor(trainRate() * gone * R.TrainShare)
			dust += money
			train(power)
			fund += money * R.TreeShare
			local grown = {}
			while #grown < R.TreeLevels do
				local key = Shop.LadderByKey.Luck
				local _, _, cost = Shop.LadderValue("Luck", levels)
				key = if cost then key else nil
				if not key or fund < cost then
					fund = if key then math.min(fund, cost) else 0
					break
				end
				fund -= cost
				levels[key.Key] = (levels[key.Key] or 0) + 1
				table.insert(grown, key.Name .. " " .. levels[key.Key])
			end
			note("free", "welcome back", { money = money, power = power, tree = table.concat(grown, ", ") })
			refresh()
			pass(5)
		end
		-- hub: freebies, shopping, training
		if OPT.freebies then
			if day > streakDay and t >= Events.Daily.FirstMinutes * 60 then
				streakDay = day
				local d = Events.Daily.Rewards[(day - 1) % #Events.Daily.Rewards + 1]
				local money = Events.Gift(d, best, if day == 1 then 0 else income)
				dust += money
				dailyEnd, dailyLuck = t + d.LuckMinutes * 60, d.LuckX
				mark("daily", "free")
				note("free", "daily reward " .. d.Day, { money = money, luck = d.LuckAdd, minutes = d.LuckMinutes })
				for _, g in d.Gifts do
					openGift(g, "daily reward " .. d.Day)
				end
				pass(6)
			end
			while gifts < #Events.Playtime and t - visitAt >= Events.Playtime[gifts + 1].At * 60 do
				gifts += 1
				local g = Events.Playtime[gifts]
				mark("gift " .. gifts, "free")
				openGift(g, "playtime gift " .. gifts .. " (" .. g.At .. " min)")
				pass(4)
			end
			for key, ch in Events.Chests do
				if t + away - (chest[key] or 0) >= ch.CooldownSeconds then
					for _, g in Events.Chests[key].Gifts do
						openGift(g, "chest " .. key)
					end
					chest[key] = t + away
					mark("chest " .. key, "free")
					pass(3)
				end
			end
		end
		if crates > 0 then
			pass(4 + 2 * crates)
			local trip, found, power = shipTrip(), 0, 0
			for _ in treasures do
				found += 1
			end
			for _ = 1, crates do
				local crate = Ship.CrateAt(trip, rng:NextNumber(0, 100))
				local mult = crate.Mult
				local prize = trip.Prize
				if not prize then
					local x = rng:NextNumber(0, 100)
					for _, e in Ship.Extras do
						x -= e.Weight
						if x < 0 then
							prize = e
							break
						end
					end
				end
				if #boosts < Ship.BoostsMost then
					table.insert(boosts, Ship.Boost(ship, carry, trip, mult * (if prize and prize.Kind == "Luck" then prize.Times + crate.Luck else 1), found))
				end
				if prize and prize.Kind == "WingPower" then
					power += trainRate() * prize.Seconds * mult
				end
				if rng:NextNumber(0, 100) < (trip.Treasure or Ship.TreasureChance) then
					for _, tr in Ship.Treasures do
						if not treasures[tr.Id] and (tr.Zone == trip.Zone or trip.Treasure and tr.Zone <= best) then
							treasures[tr.Id] = true
							found += 1
							break
						end
					end
				end
			end
			train(power)
			note("free", "airship crates", { n = crates })
			crates = 0
		end
		doing = "shop"
		shopping()
		-- training: at most skill.train seconds a visit, until the next section is open (the foot of the training says so)
		if skill.train > 0 and flights >= 1 and level() < Workshop.MaxLevel and (OPT.stubborn or not ready()) then
			doing = "train"
			pass(OPT.shopSeconds)
			local till = t + skill.train
			while t < till and level() < Workshop.MaxLevel and (OPT.stubborn or not ready()) do
				pass(1, true)
				if wp >= Workshop.Cost(level() + 1) then
					shopping() -- (the level comes at once)
				end
			end
			doing = "shop"
			shopping()
		end
		doing = "hub"
		local leaves = t
		pass(OPT.padSeconds + FILM.Takeoff * skill.watch)
		-- flight
		flights += 1
		doing = "fly"
		local frost = frosty()
		local x = rng:NextNumber()
		local timing = if x < perfect then "Perfect" elseif x > 1 - miss then "Miss" else "Good"
		local pct = speedPct + (if equipped then stats(pets[equipped]).SpeedPct else 0)
		local speed, baseMax, glideS, glide = budget(wing, Luck.Trained(level(), wp), pct)
		local start = Luck.WarpStart(speed, math.min(baseMax + glideS, Zones.CORRIDOR_LENGTH), best)
		local reach, gain = baseMax, 0
		local row, points, total = 0, 0, 0 -- 2026-12-25: rings in a row
		for _, it in Spawn.Build(rng:NextInteger(1, 2147483646)) do
			if it.Kind == "Ring" and it.S > start and it.S <= reach then
				total += 1
				if rng:NextNumber() < ringP then
					row += 1
					points += Spawn.RingPoints(row)
				else
					row = 0
				end
			end
		end
		local runLuck, lanes = Luck.START_LUCK[timing] + Spawn.RingLuck(points, total) - 1, {} -- (a fork: one lane of the two)
		for _, it in Spawn.Build(rng:NextInteger(1, 2147483646)) do
			local lane = if it.Fork then string.sub(it.Id, -2, -2) else nil
			if lane and not lanes[it.ZoneId] then
				lanes[it.ZoneId] = if rng:NextNumber() < 0.5 then "L" else "R"
			end
			if it.Kind == "Pickup" and it.S >= start and it.S <= reach and (not lane or lanes[it.ZoneId] == lane) and rng:NextNumber() < pickP then
				if it.Effect == "RunLuck" then
					runLuck += it.Amount
				else
					gain += if lane then math.max(it.Amount, Spawn.FORK_PEN_SECONDS * income) else it.Amount
				end
			end
		end
		reach = math.min(reach + glideS, Zones.CORRIDOR_LENGTH) -- the glide-out, after everything the stamina flew past
		pass(0.5 + (if start > 0 then 3 + Luck.WARP_SECONDS else 0) + (reach - start) / speed + (1 - Luck.GLIDE_PACE) * glide) -- the glide's GLIDE_PACE x glide x speed of distance takes glide seconds
		local z = Zones.ZoneAt(reach)
		local zone = Zones.List[z]
		local surge = t < surgeEnd and surgeZone == z
		if surge then
			note("event", "landed in a Surge")
		end
		local m = (if surge then Events.Surge.StardustMult else 1) * (if t < moneyEnd then 2 else 1)
		local sail = table.remove(boosts, 1) -- the airship's boost: one flight uses one
		runLuck *= (sail or 1) * (if surge then Events.Surge.LuckX else 1)
		local paid = math.floor(gain) + math.floor(Luck.LandingPay(reach * zone.StardustPerStud * m, income * m, reach, bestS))
		dust += paid
		local record = bestS > 0 and reach > bestS
		bestS = math.max(bestS, reach)
		local petWp = if equipped then stats(pets[equipped]).WingPowerPct else 0
		local earned = math.floor(Workshop.LANDING_SECONDS * trainRate() * (1 + petWp / 100))
		tiers[wing][2] += train(earned)
		local card = 0
		for k = best + 1, z do
			local b = zone and Zones.List[k].Breakthrough
			peds = math.min(10, peds + (b.Pedestals or 0))
			potion(b.PotionMinutes)
			speedPct += b.SpeedPct or 0
			luckAdd += b.LuckAdd or 0
			multi = math.max(multi, b.MultiPetTier or 0)
			if b.GuaranteedRarityMin then
				minTier = math.max(minTier, TIER[b.GuaranteedRarityMin])
			end
			if k >= 2 then
				mark("section " .. k, "section")
				note("section", Zones.List[k].Name, { n = k })
				card = 2.5
			end
		end
		if z > best and flights > 1 then
			pass(FILM.Section * skill.watch)
		end
		local fresh = z > best
		for k = best + 1, z - 1 do
			mark("skipped section " .. k, "skip")
		end
		best = math.max(best, z)
		-- pets
		local luck = luckNow() * runLuck
		local roll = { z, luck, runLuck }
		table.insert(rolls, roll)
		local event = if t < majorEnd and major then major.Id else nil
		if frost or frosty() then
			event = "Frost"
			local v = math.floor((t + shift) / F.CycleSeconds)
			if v ~= visit then
				visit = v
				note("event", "Boreas is here (Frostfall)")
				flakes += F.Gift
			end
		end
		if flakes >= F.Rewards[1].Price then
			flakes, god = flakes - F.Rewards[1].Price, true
			mark("potion", "luck")
			note("event", "drank an Olympus Potion")
		end
		local base = Luck.GetZoneTable(z, luck)
		local multi = multi
		if saves > 0 and multi < 3 then
			saves, multi = saves - 1, 3
		end
		-- the offer (PetGachaServer.OfferLanding): three rolls, the first landing the starter pet and two plain ones; which `multi`
		-- of them he wins is a draw (PetGachaServer.DrawOrder): the lowest one time in ten
		local offered, pityNow, potion = {}, pity, god
		for i = 1, 3 do
			local rareTier = Pets.RareTier(z)
			local want = math.max(if i == 1 then minTier else 0, if pityNow >= Events.PityMax then rareTier else 0)
			local rates = if want > 1 then Luck.GetZoneTable(z, luck, want) else base
			if #rates == 0 then
				rates = base
			end
			local r = Luck.Roll(if god then Luck.GetZoneTable(z, luck * F.LuckMult) else rates, rng)
			god = false
			if flights == 1 then
				r = if i == 1 then { speciesId = Pets.StarterPet, rarity = Pets.ById[Pets.StarterPet].Rarity } else { speciesId = "SkyChick", rarity = "Common" }
			end
			pityNow = if TIER[r.rarity] >= rareTier then 0 else pityNow + 1
			table.insert(offered, { r = r, tier = TIER[r.rarity], by = rng:NextNumber() })
		end
		table.sort(offered, function(a, b)
			if a.tier ~= b.tier then
				return a.tier > b.tier
			end
			return a.by < b.by
		end)
		if not potion and multi < 3 then -- the potion's cloud shows itself, and all three are all three
			if rng:NextNumber() >= Pets.Rescue.Best then
				offered[1], offered[2] = offered[2], offered[1]
			end
			if rng:NextNumber() < Pets.Rescue.Low then
				table.insert(offered, 1, table.remove(offered))
			end
		end
		local shownPet, shownTier, plain, longer = nil, 0, true, 0
		for i = 1, multi do
			local rareTier, r, tier = Pets.RareTier(z), offered[i].r, offered[i].tier
			if tier >= minTier then
				minTier = 0
			end
			pity = if tier >= rareTier then 0 else pity + 1
			local size = Luck.RollSize(rng)
			local mut = Luck.RollMutation(rng, event, z)
			local n = 1 / math.max(Luck.RollChance(base, r.speciesId, size, mut, event, z), 1e-15)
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
			local isNew = not index[r.speciesId]
			if tier > shownTier then
				longer = counting(r, size, mut)
				shownPet, shownTier = { rarity = r.rarity, whole = Pets.GetsWholeFilm(r.speciesId, isNew, z) }, tier
			end
			plain = plain and not isNew and not Pets.IsChase(r.speciesId, z) and Pets.Sizes[size].Rank < 4 and (Pets.Mutations[mut] or Pets.Mutations.None).Shown < 6
			add(r.speciesId, size, mut, nil, n)
			if F.Trade.Look[mut] and OPT.frost and pets[uid].inc < income / peds then
				local own = {} -- the rarities of the section, for its rung (Shared/FrostTrade)
				for _, e in base do
					if own[#own] ~= e.rarity then
						table.insert(own, e.rarity)
					end
				end
				flakes += math.floor(F.Trade.Look[mut] * F.Trade.Size[size] * (1 + (F.Trade.Chase - 1) * ((table.find(own, r.rarity) or 1) - 1) / math.max(#own - 1, 1)) + 0.5)
				pets[uid] = nil
				count -= 1
			end
		end
		refresh()
		doing = "film"
		local lucky = flights == 2
		for _, o in offered do
			lucky = lucky or Pets.IsChase(o.r.speciesId, z)
		end
		local film = if plain then FILM.Quick + (if record or card > 0 then FILM.Pictures else 0)
			elseif shownPet.whole then (FILM.WholeLength[shownPet.rarity] or Pets.Rarities[shownPet.rarity].RevealSeconds) + FILM.Whole
			else (FILM.ShortLength[shownPet.rarity] or 10.3) + FILM.Short
		pass(((if flights == 1 or fresh then FILM.FallWhole elseif lucky then FILM.Fall else FILM.Crash) + film + longer + (if multi > 1 then Pets.Wake.Row + Pets.Wake.RowPet * multi else 0)) * skill.watch + FILM.Pick + card)
		doing = "hub"
		pass(OPT.returnSeconds)
		roll[4] = paid / math.max(income * (t - leaves), 1e-9) -- what the flight paid, in what the pen pays in the same time
		local m = math.floor(t / 60)
		if not curve[m] then
			curve[m] = { math.floor(income * 10) / 10, math.floor(dust), math.floor(wp), wing, best, flights, math.floor(luck * 100) / 100, math.floor(reach) }
		end
		if os.clock() - lastYield > 0.02 then
			task.wait()
			lastYield = os.clock()
		end
	end
	return log, curve, tiers, diary, spentBy, rolls
end

local out = {}
for name, skill in OPT.skills do
	local runs = {}
	for k = 1, OPT.players do
		local log, curve, tiers, diary, spentBy, rolls = play(OPT.seed + k, skill)
		local c = {}
		for m, v in curve do
			if m % OPT.curveStep == 0 then
				c[tostring(m)] = v
			end
		end
		local places = {}
		for z, by in spentBy do
			places[tostring(z)] = by
		end
		table.insert(runs, { log = log, curve = c, tiers = tiers, spent = places, rolls = rolls, diary = if OPT.diary then diary else nil })
	end
	out[name] = runs
end
box:Destroy()
return "SIM " .. game:GetService("HttpService"):JSONEncode(out)
