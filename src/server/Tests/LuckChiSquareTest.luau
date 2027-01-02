--!strict
-- LuckChiSquareTest (S1a, Wave 1): statistical check of LuckMath. NOT auto-run; requiring it does nothing.
--   require(game:GetService("ServerScriptService").Tests.LuckChiSquareTest).Run()   -- opts: { rolls, seed, attempts }
-- Slices (each well under 60 s): Run({ Zones = { z }, Lucks = { l } }) checks only those zones / chi-square lucks;
-- the size case runs on a full run or with Size = true. Seeds depend only on zone + luck, so a slice reproduces the
-- same case of a full run.
-- 1. Base rarity, size and every zone table (16 zones x 9 luck levels x guaranteed tiers) sum to 1 (|err| < 1e-9).
-- 2. Luck multiplies and stays in [1, LuckCap]: LuckMath.EffectiveLuck; GetZoneTable takes luck under 1, NaN and infinity for what they are worth.
-- 3. Higher luck never lowers P(tier >= t) for any t, so the top tier never drops (luck 1 -> a million, 1.15 times a step).
-- 4. Chi-square goodness of fit, dof = k - 1, PASS when chi/dof <= 2.0: every zone x luck {1, 40, 3000} (a new player's, one's in the middle, one's
--    at the end with the hoops) through LuckMath.Roll, plus the size table through LuckMath.RollSize; 1,000,000 seeded rolls per case. Pets
--    that are due fewer than 10 times in them are counted together with the next ones.
--    A correct RNG still lands above 2.0 on 6-14% of seeds at dof 2-6, so a case may retry with the next seed
--    (`attempts`, default 3); a real bias fails every seed. Every seed tried is in the report, so runs reproduce.
-- Sets workspace attributes ChiSquareReport (string) and ChiSquarePass (bool) at the end and returns the report.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

type Opts = { rolls: number?, seed: number?, attempts: number?, Zones: { number }?, Lucks: { number }?, Size: boolean? }

local THRESHOLD = 2.0 -- chi-square / dof
local SUM_EPS = 1e-9
local SAME_EPS = 1e-12
local YIELD_EVERY = 100000 -- rolls between task.wait() calls
local CHI_LUCKS = { 1, 40, 3000 }
local SUM_LUCKS = { 1, 1.25, 2.5, 10, 65, 1e3, 1e5, 1e7, 1e9 }

local LuckChiSquareTest = {}

-- n draws of sample(rng) -> category 1..k from Random.new(seed); yields every YIELD_EVERY draws.
local function draw(sample: (Random) -> number, k: number, n: number, seed: number): { number }
	local rng = Random.new(seed)
	local counts = table.create(k, 0)
	for i = 1, n do
		local c = sample(rng)
		counts[c] += 1
		if i % YIELD_EVERY == 0 then
			task.wait()
		end
	end
	return counts
end

local function chiPerDof(counts: { number }, probs: { number }, n: number): number
	local chi = 0
	for i, p in probs do
		local d = counts[i] - n * p
		chi += d * d / (n * p)
	end
	return chi / (#probs - 1)
end

local function sameTable(a: { any }, b: { any }): boolean
	if #a ~= #b then
		return false
	end
	for i, r in a do
		if r.speciesId ~= b[i].speciesId or math.abs(r.chance - b[i].chance) > SAME_EPS then
			return false
		end
	end
	return true
end

function LuckChiSquareTest.Run(opts: Opts?): string
	local o: Opts = opts or {}
	local rolls = math.max(1, math.floor(o.rolls or 1000000))
	local baseSeed = math.floor(o.seed or 20261206)
	local attempts = math.clamp(math.floor(o.attempts or 3), 1, 10)
	local zoneList: { number } = {}
	for _, z in o.Zones or { 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16 } do
		if type(z) == "number" and z % 1 == 0 and z >= 1 and z <= 16 then
			table.insert(zoneList, z)
		end
	end
	local chiLucks: { number } = {}
	for _, l in o.Lucks or CHI_LUCKS do
		if type(l) == "number" and l == l and l >= 1 and l <= 1e9 then
			table.insert(chiLucks, l)
		end
	end
	local runSize = if o.Size ~= nil then o.Size == true else o.Zones == nil and o.Lucks == nil
	local zoneText = table.concat(zoneList, ",")
	local lines: { string } = {
		string.format("LuckChiSquareTest rolls=%d seed=%d attempts=%d zones=%s lucks=%s size=%s PASS at chi/dof <= %.1f",
			rolls, baseSeed, attempts, zoneText, table.concat(chiLucks, ","), tostring(runSize), THRESHOLD),
	}
	local pass = true
	local cases, casesPassed = 0, 0
	local function record(good: boolean, text: string)
		pass = pass and good
		table.insert(lines, (if good then "[PASS] " else "[FAIL] ") .. text)
	end

	local ok, err = pcall(function()
		local Shared = ReplicatedStorage:WaitForChild("Shared", 10) :: Instance
		local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
		local LuckMath = require(Shared:WaitForChild("LuckMath", 10) :: ModuleScript) :: any
		local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any
		local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any
		local cap: number = EventsConfig.LuckCap
		local maxTier: number = #PetsConfig.RarityOrder
		local function tierOf(rarity: string): number
			return PetsConfig.Rarities[rarity].Tier
		end

		-- 1. sums
		local maxErr, tables, badEntries = 0, 0, 0
		local sizes = 0
		for _, s in PetsConfig.Sizes do
			sizes += s.Chance
		end
		maxErr = math.abs(sizes - 1)
		for _, z in zoneList do
			for _, luck in SUM_LUCKS do
				for t = 1, maxTier do
					local rates = LuckMath.GetZoneTable(z, luck, if t > 1 then t else nil)
					if #rates > 0 then
						tables += 1
						local sum = 0
						for _, r in rates do
							if not (r.chance > 0 and r.chance <= 1 + SUM_EPS) or tierOf(r.rarity) < t then
								badEntries += 1
							end
							sum += r.chance
						end
						maxErr = math.max(maxErr, math.abs(sum - 1))
					elseif t == 1 then
						badEntries += 1 -- the unrestricted table is never empty
					end
				end
			end
		end
		record(maxErr < SUM_EPS and badEntries == 0, string.format(
			"sums: size + %d zone tables sum to 1 (max |err| %.1e, bad entries %d)", tables, maxErr, badEntries))

		-- 2. luck clamp
		local clampFails: { string } = {}
		if LuckMath.LUCK_CAP ~= cap then
			table.insert(clampFails, "LUCK_CAP ~= EventsConfig.LuckCap")
		end
		local partCases: { { any } } = {
			{ {}, 1 },
			{ { Pet = -5 }, 1 },
			{ { Potion = 0 / 0 }, 1 },
			{ { Potion = math.huge }, 1 },
			{ { Friends = 1.5, Potion = 2 }, 3 },
			{ { Tree = 25, Sections = 10, Potion = 2, Daily = 5 }, 2500 },
			{ { A = 1e5, B = 1e5 }, cap },
		}
		for i, c in partCases do
			local v = LuckMath.EffectiveLuck(c[1])
			if math.abs(v - c[2]) > SAME_EPS then
				table.insert(clampFails, string.format("EffectiveLuck case %d = %s", i, tostring(v)))
			end
		end
		for _, z in zoneList do
			local low, high = LuckMath.GetZoneTable(z, 1), LuckMath.GetZoneTable(z, 1e15)
			for _, luck in { 0, 0.5, -5, 0 / 0, -math.huge } do
				if not sameTable(LuckMath.GetZoneTable(z, luck), low) then
					table.insert(clampFails, string.format("zone %d luck %s ~= luck 1", z, tostring(luck)))
				end
			end
			for _, luck in { 1e16, math.huge } do
				if not sameTable(LuckMath.GetZoneTable(z, luck), high) then
					table.insert(clampFails, string.format("zone %d luck %s ~= the most", z, tostring(luck)))
				end
			end
		end
		record(#clampFails == 0, "luck multiplies, from 1 to " .. cap .. (if #clampFails > 0 then ": " .. table.concat(clampFails, "; ") else ""))

		-- 3. monotone tails
		local monoFails: { string } = {}
		for _, z in zoneList do
			local prev: { number }? = nil
			for step = 0, 99 do
				local luck = 1.15 ^ step
				local tail = table.create(maxTier, 0)
				for _, r in LuckMath.GetZoneTable(z, luck) do
					for t = 1, tierOf(r.rarity) do
						tail[t] += r.chance
					end
				end
				if prev then
					for t = 2, maxTier do
						if tail[t] < prev[t] - SAME_EPS then
							table.insert(monoFails, string.format("zone %d tier>=%d drops at luck %.2f", z, t, luck))
						end
					end
				end
				prev = tail
			end
		end
		record(#monoFails == 0, "higher luck never lowers P(tier >= t) or the top tier, zones " .. zoneText .. ", luck 1 to a million"
			.. (if #monoFails > 0 then ": " .. table.concat(monoFails, "; ") else ""))

		-- 4. chi-square
		-- caseId fixes the seeds (zone * 100 + luck * 4, size 999), so slices and full runs roll the same numbers
		local function chiCase(label: string, caseId: number, probs: { number }, sample: (Random) -> number)
			cases += 1
			local tries: { string } = {}
			local good = false
			for a = 0, attempts - 1 do
				local seed = baseSeed + 1000 * caseId + a
				local ratio = chiPerDof(draw(sample, #probs, rolls, seed), probs, rolls)
				table.insert(tries, string.format("%.3f (seed %d)", ratio, seed))
				if ratio <= THRESHOLD then
					good = true
					break
				end
			end
			if good then
				casesPassed += 1
			end
			record(good, string.format("%s k=%d chi/dof %s", label, #probs, table.concat(tries, ", ")))
		end
		for _, z in zoneList do
			for _, luck in chiLucks do
				local rates = LuckMath.GetZoneTable(z, luck)
				local index: { [any]: number } = {}
				local probs: { number } = {}
				local sorted = table.clone(rates)
				table.sort(sorted, function(a, b)
					return a.chance < b.chance
				end)
				for _, r in sorted do
					if #probs == 0 or probs[#probs] * rolls >= 10 then
						table.insert(probs, 0)
					end
					index[r] = #probs
					probs[#probs] += r.chance
				end
				chiCase(string.format("Zone%d luck %g", z, luck), z * 100 + math.floor(luck * 4 + 0.5), probs, function(rng: Random): number
					return index[LuckMath.Roll(rates, rng)]
				end)
			end
		end
		if runSize then
			local sizeIndex: { [string]: number } = {}
			local sizeProbs: { number } = {}
			for i, k in PetsConfig.SizeOrder do
				sizeIndex[k] = i
				sizeProbs[i] = PetsConfig.Sizes[k].Chance
			end
			chiCase("Size", 999, sizeProbs, function(rng: Random): number
				return sizeIndex[(LuckMath.RollSize(rng))]
			end)
		end
	end)
	if not ok then
		record(false, "error: " .. tostring(err))
	end
	table.insert(lines, string.format("RESULT: %s (%d/%d chi-square cases passed)", if pass then "PASS" else "FAIL", casesPassed, cases))
	local report = table.concat(lines, "\n")
	workspace:SetAttribute("ChiSquareReport", report)
	workspace:SetAttribute("ChiSquarePass", pass)
	print(report)
	return report
end

return LuckChiSquareTest
