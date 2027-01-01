--!nocheck
-- progress_watch (Client datamodel, during Play; started by tools/progress_log.py live): writes down everything that happens to
-- the player of this Studio session, whoever plays it (the owner or tools/gates/playtest_bot.luau), with its second. It only
-- listens: the snapshot of the save, the answers to his actions and his attributes. One JSON line each in
-- ReplicatedStorage.ProgressBook, in the form of econ_sim's diary { t, k, x, d, f = flights, z = best section, day }.
local Players, RS = game:GetService("Players"), game:GetService("ReplicatedStorage")
local Http = game:GetService("HttpService")
local p = Players.LocalPlayer
local R = RS:WaitForChild("Remotes")
local Ship = require(RS.Config.AirshipConfig)
local Pets, Wings, Shop, Workshop, Zones, Events = require(RS.Config.PetsConfig), require(RS.Config.WingsConfig), require(RS.Config.ShopConfig),
	require(RS.Config.WorkshopConfig), require(RS.Config.ZonesConfig), require(RS.Config.EventsConfig)
if RS:FindFirstChild("ProgressBook") then
	return "WATCH runs already"
end
local book = Instance.new("Folder")
book.Name = "ProgressBook"
book.Parent = RS
local t0, n = os.clock(), 0
local function num(name)
	return tonumber(p:GetAttribute(name)) or 0
end
local function note(kind, text, data)
	n += 1
	local v = Instance.new("StringValue")
	v.Name = tostring(n)
	v.Value = Http:JSONEncode({ t = math.floor((os.clock() - t0) * 10) / 10, k = kind, x = text, d = data, day = 1, f = num("RunsCompleted"), z = math.max(1, num("BestZone")) })
	v.Parent = book
end

-- what the server told of the save (it sends only what changed: a new save starts empty, an old one is known from the first
-- message on); the action that a new pet comes from
local prof, from, fromAt = if num("RunsCompleted") == 0 then { OwnedPets = {}, Levels = {}, Workshop = {}, UnlockedIndexIds = {} } else {}, nil, 0
local function pets(new)
	local old = prof.OwnedPets
	if old then
		for uid, q in new do
			if not old[uid] then
				local def = Pets.ById[q.SpeciesId]
				note("pet", def and def.Name or q.SpeciesId, { rarity = q.Rarity, size = q.SizeTier, mut = q.MutMod, oneIn = q.OneIn,
					new = not (prof.UnlockedIndexIds or {})[q.SpeciesId], from = if os.clock() - fromAt < 6 then from else nil })
			end
		end
	end
end
local function levels(new)
	for _, l in Shop.Ladders do
		local was, is = (prof.Levels or {})[l.Key] or 0, new[l.Key] or 0
		for k = was + 1, if prof.Levels then is else was do
			note("tree", l.Name, { cost = l.Costs[k], n = k })
		end
	end
end
local function workshop(new)
	local function level(w) return if w then math.min(w.WingSize or 0, w.TopSpeed or 0, w.Glide or 0) else 0 end
	local was, is = level(prof.Workshop), level(new)
	for k = was + 1, if prof.Workshop then is else was do
		note("training", "Level " .. k, { cost = Workshop.Cost(k), n = k })
	end
end
R.ProfileSnapshot.OnClientEvent:Connect(function(s)
	if type(s.OwnedPets) == "table" then
		pets(s.OwnedPets)
	end
	if type(s.Levels) == "table" then
		levels(s.Levels)
	end
	if type(s.Workshop) == "table" then
		workshop(s.Workshop)
	end
	for k, v in s do
		prof[k] = v
	end
end)
local FREE = { ClaimDaily = "daily reward", ClaimChest = "chest", ClaimPlaytime = "playtime gift", ClaimIndexReward = "index reward", ClaimRestedBonus = "welcome back", FrostBuy = "Frostfall shop" }
R.HubActionResult.OnClientEvent:Connect(function(action, ok, info)
	if ok and action == "AirshipOpen" then -- (the airship's notes as econ_sim writes them)
		local money = 0
		for _, g in info.Got do
			money += g.Money
		end
		from, fromAt = "airship crates", os.clock()
		note("free", "airship crates", { money = money, n = #info.Got })
	elseif ok and action == "AirshipUpgrade" then
		note("ship", "airship " .. info.Key, { cost = Ship.Upgrades[info.Key].Cost[info.Level], n = info.Level })
	end
	if not FREE[action] or not ok then
		return
	end
	from, fromAt = FREE[action], os.clock()
	info = if type(info) == "table" then info else {}
	for _, g in info.Opened or {} do
		note("free", if g.Index then `playtime gift {g.Index} ({Events.Playtime[g.Index].At} min)` else FREE[action] .. " " .. tostring(info.Day or info.Chest), { money = g.Stardust, minutes = g.Minutes,
			what = if g.Kind == "Pet" then (if g.Pet then g.Pet.Rarity else "no") .. " pet" elseif g.Minutes then "2x " .. (if g.Kind == "Potion" then "Luck" elseif g.Kind == "Train" then "Training" else "Money") else nil })
	end
	if action ~= "ClaimPlaytime" and action ~= "ClaimChest" then
		note("free", FREE[action] .. (if info.Day then " " .. info.Day elseif info.ZoneId then ", section " .. info.ZoneId elseif info.Id and action == "FrostBuy" then ": " .. tostring(info.Id) else ""), { money = info.Stardust, power = info.Power })
	end
end)
local major, surge = nil, nil
R.WorldEventUpdate.OnClientEvent:Connect(function(e)
	if e.activeEvent and e.activeEvent ~= major then
		for _, m in Events.Major do
			if m.Id == e.activeEvent then
				note("event", m.Name)
			end
		end
	end
	if e.surgeZoneId and e.surgeZoneId ~= surge then
		note("event", "Surge in section " .. e.surgeZoneId)
	end
	major, surge = e.activeEvent, e.surgeZoneId
end)
R.LaunchRejected.OnClientEvent:Connect(function(r)
	note("refused", tostring(r))
end)

-- ten times a second: what he does now (his seconds by that, in each section), and the numbers that grow
local spent, was, nextDust, nextIncome, best, wing = {}, os.clock(), 1000, 10, nil, nil
local phase = nil
local place = Instance.new("StringValue")
place.Name = "Spent"
place.Parent = book
note("visit", "day 1")
task.spawn(function()
	while book.Parent do
		task.wait(0.1)
		local now = os.clock()
		local dt = now - was
		was = now
		local state = tostring(p:GetAttribute("ActiveState"))
		local film = (p:GetAttribute("CineState") or "") ~= "" or p:GetAttribute("FilmName") ~= nil
		local doing = if film or state == "Landing" then "film" elseif state == "Flying" then "fly" elseif p:GetAttribute("Training") == true then "train"
			elseif p:GetAttribute("UIModalOpen") == true then "shop" else "hub"
		local z = tostring(math.max(1, num("BestZone")))
		local now2 = doing .. (if film then " " .. tostring(p:GetAttribute("FilmName") or p:GetAttribute("CineState")) else "")
		if now2 ~= phase then -- (the clips of the recording are cut by these)
			phase = now2
			note("do", now2)
		end
		spent[z] = spent[z] or {}
		spent[z][doing] = (spent[z][doing] or 0) + dt
		if p:GetAttribute("DataLoaded") == true then
			if best and num("BestZone") > best then
				for k = best + 1, num("BestZone") do
					if k > 1 then
						note("section", Zones.List[k].Name, { n = k })
					end
				end
			end
			best = num("BestZone")
			if wing and num("WingTier") > wing then
				local w = Wings.List[num("WingTier")]
				note("wings", w.Name, { cost = w.Cost, n = num("WingTier") })
			end
			wing = num("WingTier")
			while num("Stardust") >= nextDust do
				note("money", "", { amount = nextDust })
				nextDust *= 10
			end
			while num("PenPerSec") >= nextIncome do
				note("income", "", { amount = nextIncome })
				nextIncome *= 10
			end
		end
		if n % 5 == 0 or now % 2 < 0.1 then
			place.Value = Http:JSONEncode(spent)
		end
	end
end)
return "WATCH started"
