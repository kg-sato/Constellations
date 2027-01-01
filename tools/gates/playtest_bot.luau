--!nocheck
-- playtest_bot (Client datamodel, during Play; started by tools/playtest_bot.py): plays the game like a person who does
-- not stand still: walks (path finding, real collisions), launches, flies, watches the reveal, goes to the shop when it
-- can pay, claims the freebies. Every event goes to ReplicatedStorage.BotLog as one JSON line.
local OPT = OPTIONS -- { minutes, seed, perfect, miss, train = the most seconds of training after a flight, while his wings have a level left (nil: none), full = he also
-- opens each window, buys training upgrades, takes index rewards and event goods, sails the pet airship, and stops when he has every section and every wing }
local Players, RS, Run = game:GetService("Players"), game:GetService("ReplicatedStorage"), game:GetService("RunService")
local Http, Path, Log = game:GetService("HttpService"), game:GetService("PathfindingService"), game:GetService("LogService")
local p = Players.LocalPlayer
local R = RS:WaitForChild("Remotes")
local function cfg(n)
	return require(RS.Config[n]) -- in place: some tables read their neighbours
end
local World, Wings, Shop = cfg("WorldConfig"), cfg("WingsConfig"), cfg("ShopConfig")
local Events = cfg("EventsConfig")
local FrostTrade = require(RS.Shared.FrostTrade)
local Luck = require(RS.Shared.LuckMath)
local rng = Random.new(OPT.seed)

local old = RS:FindFirstChild("BotLog")
if old then
	old:Destroy()
end
local book = Instance.new("Folder")
book.Name = "BotLog"
book.Parent = RS
local t0, n = os.clock(), 0
local spent = { walk = 0, aim = 0, fly = 0, reveal = 0, shop = 0, train = 0, other = 0 }
local mode = "other"
local function say(kind, text, data)
	n += 1
	local v = Instance.new("StringValue")
	v.Name = tostring(n)
	v.Value = Http:JSONEncode({ t = math.floor((os.clock() - t0) * 10) / 10, k = kind, x = text, d = data })
	v.Parent = book
end
local function attr(name)
	return p:GetAttribute(name)
end
local function num(name)
	return tonumber(attr(name)) or 0
end

-- what the server tells the player ---------------------------------------------------------------------------------
local prof = { PlotSlots = {}, Levels = {}, ClaimedIndexRewards = {}, UnlockedIndexIds = {}, OwnedPets = {} }
local last = {} -- HubActionResult by action
local conns = {}
local function on(sig, fn)
	table.insert(conns, sig:Connect(fn))
end
on(R.ProfileSnapshot.OnClientEvent, function(s)
	for k, v in s do
		prof[k] = v
	end
end)
on(R.HubActionResult.OnClientEvent, function(a, ok, info)
	last[a] = { ok = ok, info = info, t = os.clock() }
	if not ok then
		say("refused", a .. ": " .. tostring(info and info.reason))
	end
end)
on(R.LaunchRejected.OnClientEvent, function(r)
	say("refused", "Launch: " .. tostring(r))
end)
on(R.Notify.OnClientEvent, function(kind, d)
	if kind ~= "RareDrop" then
		say("toast", kind .. ": " .. tostring(type(d) == "table" and (d.Text or d.Name) or ""))
	end
end)
local reveal = nil
on(R.PetDropReveal.OnClientEvent, function(finalS, zone, rolled, newIds, brk)
	if type(finalS) == "table" then -- the pick's result (CONTRACTS 13); the landing itself brings no pets
		rolled = {}
		for _, r in finalS.Pets do
			if r.Saved then
				table.insert(rolled, r)
			end
		end
		finalS, zone = num("LastRunFinalS"), num("LastRunZone")
	end
	reveal = { pets = rolled, zone = zone, seen = {}, t = os.clock() }
	for _, r in rolled do
		say("pet", r.SpeciesId, { rarity = r.Rarity, size = r.SizeTier, mut = r.MutMod, oneIn = r.OneIn, new = r.IsNew, zone = zone, s = math.floor(finalS), full = r.BagFull })
	end
	if type(brk) == "table" and brk.ZoneId then
		say("section", tostring(brk.ZoneId) .. " " .. tostring(brk.Name))
	end
end)
on(Log.MessageOut, function(m, t)
	if t == Enum.MessageType.MessageError and not string.find(m, "TeamCreate") then
		say("error", string.sub(m, 1, 220))
	end
end)

-- watches -----------------------------------------------------------------------------------------------------------
local prev = {}
local slow, frames, worst = 0, 0, 0
on(Run.Heartbeat, function(dt)
	spent[mode] += dt
	frames += 1
	if dt > 1 / 25 then
		slow += 1
	end
	worst = math.max(worst, dt)
end)
local alive = true
task.spawn(function() -- the numbers a player watches, and whether the character is somewhere it should not be
	local nextMinute, best = 60, { income = 0 }
	while alive do
		for _, a in { "WingTier", "BestZone", "MaxPedestals" } do
			local v = attr(a)
			if prev[a] ~= nil and v ~= prev[a] then
				say("stat", a .. " " .. tostring(v))
			end
			prev[a] = v
		end
		local root = p.Character and p.Character:FindFirstChild("HumanoidRootPart")
		if root and attr("ActiveState") == "Hub" and mode ~= "reveal" then
			if root.Position.Y < World.Hub.TopY - 6 and not prev.fell then
				prev.fell = true
				say("fault", string.format("fell under the hub floor at %d, %d, %d", root.Position.X, root.Position.Y, root.Position.Z))
			elseif root.Position.Y > World.Hub.TopY then
				prev.fell = false
			end
		end
		if os.clock() - t0 >= nextMinute then
			local income = 0
			local plots = workspace:FindFirstChild("Plots")
			local plot = plots and plots:FindFirstChild("Plot_" .. tostring(attr("AssignedPlotIndex")))
			if plot then
				for _, d in plot:GetDescendants() do
					income += tonumber(d:GetAttribute("IncomePerSec")) or 0
				end
			end
			say("minute", tostring(math.floor(nextMinute / 60)), {
				dust = num("Stardust"), wp = num("WingPower"), wing = num("WingTier"), zone = num("BestZone"), flights = num("RunsCompleted"), pets = num("PetCount"),
				income = math.floor(income * 10) / 10, luck = num("EffectiveLuck"), mem = math.floor(game:GetService("Stats"):GetTotalMemoryUsageMb()),
				slow = math.floor(slow / math.max(1, frames) * 1000) / 10, worst = math.floor(worst * 1000), spent = table.clone(spent),
			})
			slow, frames, worst = 0, 0, 0
			nextMinute += 60
		end
		task.wait(0.25)
	end
end)

-- doing things ------------------------------------------------------------------------------------------------------
-- the straight way from a to b stays off the launch pad: within 18 studs of its middle the launch scene opens and holds him
local function clearOfPad(a, b)
	local p0, way = Vector2.new(a.X, a.Z), Vector2.new(b.X - a.X, b.Z - a.Z)
	local pad = Vector2.new(World.Hub.LaunchPad.X, World.Hub.LaunchPad.Z) - p0
	return (way * math.clamp(pad:Dot(way) / math.max(way:Dot(way), 1), 0, 1) - pad).Magnitude > 20
end

local function walk(to, near, why)
	local was = mode
	mode = "walk"
	local char = p.Character or p.CharacterAdded:Wait()
	local hum, root = char:WaitForChild("Humanoid"), char:WaitForChild("HumanoidRootPart")
	local function dist()
		local d = root.Position - to
		return Vector2.new(d.X, d.Z).Magnitude
	end
	-- Day 12: a cutscene (a wing purchase, a gift) holds the player still (Cinematics sets WalkSpeed 0 and the CineState
	-- attribute); wait it out as reveal time instead of reporting the walk as stuck
	local cineAt = os.clock()
	while ((p:GetAttribute("CineState") or "") ~= "" or p:GetAttribute("FilmName")) and os.clock() - cineAt < 100 do -- (a gift's film and its pet's reveal)
		mode = "reveal"
		task.wait(0.2)
	end
	mode = "walk"
	local start, d0, tries = os.clock(), dist(), 0
	while dist() > near and os.clock() - start < 25 and tries < 4 do
		tries += 1
		local pts
		if to ~= World.Hub.LaunchPad and tries == 1 then -- straight there as a player goes, or by way of the spawn; the pathfinder cuts across the pad
			local goal = { Position = Vector3.new(to.X, World.Hub.TopY, to.Z), Action = Enum.PathWaypointAction.Walk }
			pts = if clearOfPad(root.Position, to) then { goal } else { { Position = World.Hub.Spawn.Position, Action = Enum.PathWaypointAction.Walk }, goal }
		else
			local path = Path:CreatePath({ AgentRadius = 2, AgentHeight = 5, AgentCanJump = true })
			local ok = pcall(path.ComputeAsync, path, root.Position, Vector3.new(to.X, World.Hub.TopY, to.Z))
			pts = if ok and path.Status == Enum.PathStatus.Success then path:GetWaypoints() else nil
		end
		if not pts then
			say("fault", string.format("no walking path to %s from %d, %d", why, root.Position.X, root.Position.Z))
			pts = { { Position = Vector3.new(to.X, World.Hub.TopY, to.Z), Action = Enum.PathWaypointAction.Walk } }
		end
		for _, w in pts do
			if dist() <= near then
				break
			end
			if w.Action == Enum.PathWaypointAction.Jump then
				hum.Jump = true
			end
			hum:MoveTo(w.Position)
			local at, lastPos, moved = os.clock(), root.Position, os.clock()
			while (Vector2.new(root.Position.X, root.Position.Z) - Vector2.new(w.Position.X, w.Position.Z)).Magnitude > 3 and os.clock() - at < 6 and dist() > near do
				if (root.Position - lastPos).Magnitude > 0.7 or (p:GetAttribute("CineState") or "") ~= "" then
					lastPos, moved = root.Position, os.clock()
				elseif os.clock() - moved > 1.2 then
					local pad = World.Hub.LaunchPad
					if to ~= pad and Vector2.new(root.Position.X - pad.X, root.Position.Z - pad.Z).Magnitude < 4 then -- he came too near the pad and its launch screen is open: off it, as Step Off does
						p.Character:PivotTo(World.Hub.Spawn + Vector3.new(0, 3, 0))
						task.wait(0.5)
						break
					end
					local held = {} -- what holds him
					for _, x in p.Character:GetDescendants() do
						if x:IsA("BasePart") and x.Anchored then
							table.insert(held, x.Name)
						end
					end
					say("fault", string.format("stuck walking to %s at %d, %d | speed %g, platform %s, %s, anchored %s, root %s, y %.1f, film %s, state %s", why, root.Position.X, root.Position.Z,
						hum.WalkSpeed, tostring(hum.PlatformStand), hum:GetState().Name, table.concat(held, " "), tostring(root.AssemblyRootPart), root.Position.Y, tostring(p:GetAttribute("FilmName")), tostring(p:GetAttribute("CineState"))))
					hum.Jump = true
					break
				end
				task.wait(0.05)
			end
		end
	end
	hum:MoveTo(root.Position)
	local took = os.clock() - start
	task.wait(0.35) -- the server sees the character a moment later
	if p:GetAttribute("Training") == true then -- the ring has let him in: he flies far away by now
		mode = was
		return true
	end
	if dist() > near then
		say("fault", string.format("did not reach %s in %.0f s (%.0f studs away)", why, took, dist()))
	elseif took > 8 then
		say("note", string.format("long walk to %s: %.0f s, %.0f studs", why, took, d0))
	end
	mode = was
	return dist() <= near
end
local function act(action, payload, press) -- press = what asks for it in place of the plain request
	last[action] = nil
	if press then
		press()
	else
		R.HubAction:FireServer(action, payload or {})
	end
	local s = os.clock()
	while not last[action] and os.clock() - s < 4 do
		task.wait(0.05)
	end
	if not last[action] then
		say("fault", action .. ": no answer from the server")
	end
	return last[action] and last[action].ok, last[action] and last[action].info
end
local function shown(o)
	while o and not o:IsA("ScreenGui") do
		if o:IsA("GuiObject") and not o.Visible then
			return false
		end
		o = o.Parent
	end
	return o ~= nil and o.Enabled
end
local function texts(root)
	local out = {}
	for _, d in root:GetDescendants() do
		if d:IsA("TextLabel") and d.Text ~= "" and d.TextTransparency < 0.5 and shown(d) then
			table.insert(out, d)
		end
	end
	return out
end

local function flight()
	if not walk(World.Hub.LaunchPad, 14, "the launch pad") then
		return false
	end
	mode = "aim"
	local s = os.clock()
	reveal = nil
	local x = rng:NextNumber()
	local timing = if x < OPT.perfect then "Perfect" elseif x > 1 - OPT.miss then "Miss" else "Good"
	local runs = num("RunsCompleted")
	p:SetAttribute("AutoTest", nil)
	task.wait(0.1)
	while (attr("DataLoaded") ~= true or attr("IntroPending") == true or p:GetAttribute("FilmName")) and os.clock() - s < 60 do -- the first join's film asks for its flight itself
		task.wait(0.05)
	end
	s = os.clock()
	p:SetAttribute("AutoTest", "1:" .. timing)
	while attr("ActiveState") ~= "Flying" and os.clock() - s < 15 do
		task.wait(0.05)
	end
	if attr("ActiveState") ~= "Flying" then
		say("fault", "the launch did not start: " .. tostring(attr("AutoTestState")))
		p:SetAttribute("AutoTest", nil)
		return false
	end
	local aim = os.clock() - s
	mode = "fly"
	s = os.clock()
	while attr("ActiveState") == "Flying" and os.clock() - s < 60 do
		task.wait(0.05)
	end
	local fly = os.clock() - s
	mode = "reveal"
	s = os.clock()
	local gui = p.PlayerGui:FindFirstChild("RevealUI")
	local odds, first, under, inside = 0, nil, 0, {}
	while attr("ActiveState") ~= "Hub" and os.clock() - s < 120 do -- the fall, the fight, the pick and three reveals
		if gui then
			for _, d in texts(gui) do
				if string.find(string.lower(d.Text), "1 in") then -- (UI/OddsCount writes the number itself digit by digit beside it)
					odds += 1
					first = first or os.clock() - s
				end
			end
		end
		local cam = workspace.CurrentCamera.CFrame.Position
		for _, part in workspace:GetPartBoundsInRadius(cam, 0.2) do
			local me = game:GetService("Players").LocalPlayer.Character -- waking up starts inside your own head
			if part.Transparency < 0.5 and part.LocalTransparencyModifier < 0.5 and not (me and part:IsDescendantOf(me)) then
				under += 1
				local nm = part.Parent.Name .. "." .. part.Name
				inside[nm] = (inside[nm] or 0) + 1
				break
			end
		end
		task.wait(0.1)
	end
	local rv = os.clock() - s
	if attr("ActiveState") ~= "Hub" then
		say("fault", "the reveal did not end after 120 s")
	end
	if reveal and #reveal.pets > 0 and odds == 0 then
		say("fault", "no 1 in N number anywhere in this reveal")
	elseif not reveal then
		say("fault", "a flight ended without pets")
	end
	if under > 5 then
		local top, most = "", 0
		for nm, c in inside do
			if c > most then
				top, most = nm, c
			end
		end
		say("fault", string.format("the cutscene camera sat inside %s for about %.1f s", top, under / 10))
	end
	p:SetAttribute("AutoTest", nil)
	-- the way home (owner, 2026-12-26: "shouldnt be longer than 3 seconds to get back"), from the end of the reveal until he has the stick
	local back, film = os.clock(), false
	while os.clock() - back < 10 and (attr("FilmName") or not film and os.clock() - back < 2) do
		film = film or attr("FilmName") ~= nil
		task.wait(0.05)
	end
	local home = if film then os.clock() - back else nil
	if home and home > 3.5 and runs > 0 then
		say("fault", string.format("the way home took %.1f s", home))
	end
	while (p.Character == nil or (p.Character:GetPivot().Position - World.Hub.LaunchPad).Magnitude > 120) and os.clock() - back < 10 do
		task.wait(0.05)
	end
	say("flight", tostring(num("RunsCompleted")), { timing = timing, aim = aim, fly = fly, reveal = rv, home = home, odds = first, s = num("LastRunFinalS"), zone = num("LastRunZone"), dust = num("LastRunStardust"), wp = num("LastRunWingPower"), picks = num("LastRunPickups") })
	if num("RunsCompleted") == runs then
		say("fault", "the flight did not count")
	end
	mode = "other"
	return true
end

local claimed = { chest = {} }
local Workshop, Pets, Zones, Ship = cfg("WorkshopConfig"), cfg("PetsConfig"), cfg("ZonesConfig"), cfg("AirshipConfig")
-- what lay in a gift, a chest or a day: { Kind, Minutes | Stardust | Pet } each
local function inside(opened)
	local out = {}
	for _, g in opened or {} do
		if g.Kind == "Pet" and not g.Pet then
			say("fault", "a gift without its pet")
		end
		table.insert(out, if g.Pet then g.Pet.Rarity .. " " .. g.Pet.SpeciesId elseif g.Minutes then `2x {g.Kind} {g.Minutes} min` else tostring(g.Stardust) .. " money")
	end
	return table.concat(out, ", ")
end
local opened = {}
local function window(name, again) -- OPT.full: the window as a player sees it, the first time he needs it; returns what closes it
	if not OPT.full or (opened[name] and not again) then
		return function() end
	end
	opened[name] = true
	p:SetAttribute("QAOpenScreen", name)
	task.wait(if again then 1.2 else 3)
	return function()
		task.wait(1)
		p:SetAttribute("QAOpenScreen", "")
		task.wait(0.3)
	end
end
local function extras()
	for _, z in Zones.List do
		local all = not (prof.ClaimedIndexRewards or {})[tostring(z.Id)]
		for _, def in Pets.List do
			if def.Section == z.Id and Pets.NeededForIndexClear(def) and not (prof.UnlockedIndexIds or {})[def.Id] then
				all = false
				break
			end
		end
		if all then
			local close = window("Index", true)
			if act("ClaimIndexReward", { ZoneId = z.Id }) then
				say("free", "index reward " .. z.Id)
			end
			close()
		end
	end
	local state = Events.FrostState(workspace:GetServerTimeNow())
	if state.Active and claimed.frost ~= state.Cycle and num("RunsCompleted") >= 3 then
		claimed.frost = state.Cycle
		local close = window("Frost", true)
		act("FrostGift")
		close()
	end
	local cold = {}
	for uid in if state.Live then prof.OwnedPets or {} else {} do
		if #cold < FrostTrade.MOST and FrostTrade.Can(prof, uid) then
			table.insert(cold, uid)
		end
	end
	if #cold > 0 then
		local close = window("Frost", true)
		if act("FrostTrade", { Uids = cold }) then
			say("free", "traded " .. #cold .. " frosty pets")
		end
		close()
	end
	local good = if claimed.frozen then Events.Frost.Rewards[1] else Events.Frost.Rewards[4] -- the potion; a frozen pet first
	if (tonumber(prof.Snowflakes) or 0) >= good.Price then
		local close = window("Frost", true)
		if act("FrostBuy", { Id = good.Id }) then
			claimed.frozen = true
			say("buy", "Frostfall: " .. good.Id)
		end
		close()
	end
	if num("PetCount") >= 2 then
		window("Pets")()
	end
end
-- the pet airship, from section 10 on (the prices count on it): opens what came, sails where it pays most, takes the best of the pets that
-- are not in the pen aboard, and buys its cheapest level when that is little beside the next wings, as in econ_sim
local function airship()
	local s, best = prof.Airship, num("BestZone")
	if not s or num("ShipLook") == 0 then
		return
	end
	local close = window("Airship", s.Crates > 0)
	if s.Crates > 0 and act("AirshipOpen", { All = true }) then
		local money, got = 0, last.AirshipOpen.info.Got
		for _, g in got do
			money += g.Money
		end
		say("free", #got .. " airship crates", { Stardust = money })
	end
	local trip = Ship.TripOf(s.Trip, best)
	for _, t in Ship.Trips do
		if best >= t.Zone and Ship.Worth(t) > Ship.Worth(trip) then
			trip = t
		end
	end
	if trip.Key ~= s.Trip then
		act("AirshipTrip", { Trip = trip.Key })
	end
	local function carries(uid)
		local def = Pets.ById[prof.OwnedPets[uid].SpeciesId]
		return Ship.CarryOf(Pets.Rarities[def.Rarity].Tier, def.Section == trip.Zone)
	end
	local pen, spare, crew = {}, {}, {}
	for _, slot in prof.PlotSlots do
		pen[slot.PetUid or ""] = true
	end
	for uid in prof.OwnedPets do
		if not pen[uid] then
			table.insert(spare, uid)
		end
	end
	table.sort(spare, function(a, b)
		local x, y = carries(a), carries(b)
		return if x == y then a < b else x > y
	end)
	local now, new = 0, 0
	for _, uid in s.Crew do
		now += if prof.OwnedPets[uid] then carries(uid) else 0
	end
	for k = 1, math.min(#spare, Ship.At(s, "Cabin", "Slots")) do
		crew[k] = spare[k]
		new += carries(spare[k])
	end
	if new > now + 0.01 then
		act("AirshipCrew", { Crew = crew })
	end
	local up, price = nil, math.huge
	for _, key in Ship.Order do
		local cost = Ship.Upgrades[key].Cost[s[key] + 1]
		if cost and cost < price then
			up, price = key, cost
		end
	end
	local w = Wings.List[num("WingTier") + 1]
	if up and num("Stardust") >= price and (not w or price <= w.Cost * 0.6) and act("AirshipUpgrade", { Key = up }) then
		say("buy", "airship " .. up, { cost = price })
	end
	close()
end
-- the next upgrade is sold at the sign beside the way into his pen: he walks there and presses its prompt
local function buyAtPen(key)
	local plots = workspace:FindFirstChild("Plots")
	local plot = plots and plots:FindFirstChild("Plot_" .. tostring(attr("AssignedPlotIndex")))
	local foot = plot and plot:FindFirstChild("PenSignPrompt")
	local prompt = foot and foot:FindFirstChild("Prompt")
	if not prompt then
		say("fault", "no sign at his pen")
	elseif walk(foot.Position, 9, "the pen's sign") then
		task.wait(0.6) -- the board wakes up twice a second
		local ok = act("BuyLevel", nil, function()
			prompt:InputHoldBegin()
			task.wait(prompt.HoldDuration + 0.1)
			prompt:InputHoldEnd()
		end)
		if last.BuyLevel then
			return ok
		end
	end
	return act("BuyLevel", { Key = key }) -- the fault is written down; the game goes on
end
local function free(most) -- OPT.full: he stands in the hub and no film or window is up
	local s = os.clock()
	mode = "reveal"
	while os.clock() - s < most and (attr("DataLoaded") ~= true or attr("IntroPending") == true or attr("ActiveState") ~= "Hub" or attr("FilmName") or (attr("CineState") or "") ~= "") do
		task.wait(0.1)
	end
end
local function hub()
	if OPT.full then
		free(60)
		extras()
	end
	mode = "shop"
	-- wings
	while true do
		local w = Wings.List[num("WingTier") + 1]
		if not w or num("Stardust") < w.Cost then
			break
		end
		if not walk(World.Hub.WingShop, 9, "the Wing Shop") then
			break
		end
		local close = window("Wings", true)
		local ok = act("BuyWing", { Tier = w.Tier })
		if ok then
			say("buy", w.Name, { cost = w.Cost })
			task.wait(1.5)
		end
		close()
		if not ok then
			break
		end
	end
	for _, l in Shop.Ladders do -- the pen's next level at its sign, the tree's in its window
		local w = Wings.List[num("WingTier") + 1]
		local _, level, cost = Shop.LadderValue(l.Key, prof.Levels)
		if cost and num("Stardust") >= cost and (not w or cost <= w.Cost * 0.6) and (if l.Key == "Income" then buyAtPen(l.Key) else act("BuyLevel", { Key = l.Key })) then
			if l.Key ~= "Income" then
				window("SkyTree")()
			end
			say("buy", l.Name .. " " .. level + 1, { cost = cost })
			prof.Levels[l.Key] = level + 1
			task.wait(0.3)
		end
	end
	if not claimed.daily and os.time() - (tonumber(prof.LastDailyClaimUnix) or 0) >= Events.Daily.CooldownHours * 3600 then
		claimed.daily = true
		local close = window("Daily")
		if act("ClaimDaily") then
			local got = last.ClaimDaily.info
			say("free", "daily reward: " .. inside(got.Opened), { Stardust = got.Stardust })
		end
		close()
	end
	for _, c in { "1h", "6h", "24h" } do
		if os.time() >= math.max(claimed.chest[c] or 0, ((prof.IslandChestClaims or {})[c] or 0) + Events.Chests[c].CooldownSeconds) then
			local close = window("Daily", true)
			local ok = act("ClaimChest", { Chest = c })
			close()
			local info = if last.ClaimChest then last.ClaimChest.info else {}
			claimed.chest[c] = (info.NextUnix or os.time() + 60) + 2
			if ok then
				say("free", "chest " .. c .. ": " .. inside(info.Opened))
				if OPT.full then -- a gift's film starts a moment later
					task.wait(0.8)
					free(100)
					mode = "shop"
				end
			end
		end
	end
	-- Day 12 playtime gifts: a player opens them as they come (the tile says OPEN!)
	local giftStart = num("GiftStart")
	local nextGift = Events.Playtime[(claimed.gifts or 0) + 1]
	if giftStart > 0 and nextGift and workspace:GetServerTimeNow() - giftStart >= nextGift.At * 60 then
		claimed.gifts = (claimed.gifts or 0) + 1
		window("Gifts")()
		if act("ClaimPlaytime", {}) then
			for _, g in (last.ClaimPlaytime.info and last.ClaimPlaytime.info.Opened or {}) do
				claimed.gifts = math.max(claimed.gifts, g.Index)
				say("free", "gift " .. g.Index .. ": " .. inside({ g }), { Stardust = g.Stardust })
			end
		end
	end
	if num("PetCount") > 0 then
		act("PlaceBest") -- Day 20: no equipping; the best pets fill the pen
	end
	if OPT.full then
		airship()
	end
	mode = "other"
end

-- his next flight does not reach a new section yet (the bar at the foot of the training)
local function short(): boolean
	local level = Workshop.Levels(p:GetAttribute("Workshop")).Wings
	return level < Workshop.MaxLevel and Luck.Place(num("EquippedWingTier"), Luck.Trained(level, num("WingPower")), num("SpeedPctBonus")) < math.max(num("BestZone"), 1)
end

local function train()
	local spot = World.TrainSpot(num("AssignedPlotIndex")).Position
	if not walk(spot, 5, "the training") then
		return
	end
	p:SetAttribute("QATrain", "auto") -- a hand that never misses
	local before = num("WingPower")
	if act("Train", { On = true }) then
		mode = "train"
		local s = os.clock()
		while os.clock() - s < OPT.train and short() do
			mode = if p:GetAttribute("FilmName") then "reveal" else "train"
			task.wait(0.1)
		end
		p:SetAttribute("QATrain", "leave") -- the Leave button; a film that runs plays to its end first
		s = os.clock()
		while os.clock() - s < 40 and (p:GetAttribute("QATrain") or p:GetAttribute("FilmName")) do
			task.wait(0.2)
		end
		task.wait(5) -- the way out
		say("train", tostring(OPT.train), { wp = num("WingPower") - before })
	end
	p:SetAttribute("QATrain", nil)
	mode = "other"
end

task.spawn(function()
	local ok, err = xpcall(function()
		if OPT.full then -- the opening's flight starts itself; at its end he picks a pet
			local s = os.clock()
			while num("RunsCompleted") < 1 and os.clock() - s < 200 do
				local state = attr("ActiveState")
				if state and state ~= "Hub" and state ~= "Flying" and not attr("AutoTest") then
					p:SetAttribute("AutoTest", "pick")
				end
				task.wait(0.2)
			end
			while attr("ActiveState") ~= "Hub" and os.clock() - s < 200 do
				task.wait(0.2)
			end
			p:SetAttribute("AutoTest", nil)
			free(60)
		end
		while os.clock() - t0 < OPT.minutes * 60 and not (OPT.full and num("BestZone") >= #Zones.List and num("WingTier") >= #Wings.List) do
			hub()
			if OPT.full then -- a gift's film starts a moment after its window
				task.wait(0.8)
				free(100)
			end
			if OPT.train and num("RunsCompleted") >= 1 and short() then
				train()
			end
			if not flight() then
				task.wait(2)
			end
		end
	end, debug.traceback)
	if not ok then
		say("fault", "bot stopped: " .. tostring(err))
	end
	alive = false
	for _, c in conns do
		c:Disconnect()
	end
	say("end", "done", spent)
	local done = Instance.new("BoolValue")
	done.Name = "Done"
	done.Parent = book
end)
return "BOT started"
