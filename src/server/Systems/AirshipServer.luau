--!strict
-- AirshipServer (owner, 2026-12-25: "Something similar to pet trips"; 2026-12-26: "Remake the ship to have a better UI and features"): the
-- pet airship of section 10 (AirshipConfig). data.Airship = { Trip, Crew = { uid }, Since, Hold = { { T, C } }, Speed, Cargo, Cabin,
-- Treasures = { [Id] = true }, Boosts = { { M = times the money, L = times the luck?, Perfect?, Rings?, Size?, Shiny? } }, Seen }: with a pet aboard and room in the hold a trip started at Since (unix) and brings a crate every
-- Seconds, also while its owner is offline: Settle() works out from the clock what came in since the last look, so nothing runs for it.
-- A crate in the hold remembers its trip (T) and what its crew carried (C, 0 .. 1.25), so taking the crew off or sailing elsewhere never
-- changes it. What is in it is rolled when it is opened: a boost for one of his next flights, which FlightServer takes with TakeBoost at
-- a landing that counts, the oldest first. A pet aboard is off limits for the pen, the
-- merge and the bin (HubServer asks Aboard).
-- The client reads the snapshot key Airship (Offer) and the attributes ShipLook (0 = not there yet), ShipCrates, ShipPerfect, ShipSailing, ShipCrew
-- (the species aboard and their mutations, for the deck in the hub).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local AirshipConfig = require(Config:WaitForChild("AirshipConfig", 10) :: ModuleScript) :: any
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig", 10) :: ModuleScript) :: any

local At = AirshipConfig.At

type Info = { [string]: any }

local AirshipServer = {}

local pm: any = nil
local hub: any = nil
local gacha: any = nil
local shop: any = nil
local notifyRemote: any = nil
local rng = Random.new()
local knownZone: { [Player]: number } = {} -- the section up to which he has heard of the trips

function AirshipServer.Aboard(data: any, uid: string): boolean
	return table.find(data.Airship.Crew, uid) ~= nil
end

local function unlocked(data: any): boolean
	return data.BestZone >= AirshipConfig.UnlockZone
end

local function tripOf(data: any): any
	return AirshipConfig.TripOf(data.Airship.Trip, data.BestZone)
end

-- what this crew carries, 1 = FullCrew pets of the best kind; a fourth and a fifth pet add to it
local function carry(data: any): number
	local sum, zone = 0, tripOf(data).Zone
	for _, uid in data.Airship.Crew do
		local def = PetsConfig.ById[data.OwnedPets[uid].SpeciesId]
		sum += AirshipConfig.CarryOf(PetsConfig.StepOf(def), def.Section == zone)
	end
	return sum / AirshipConfig.FullCrew
end

-- Brings data.Airship up to `now`; returns the crates that came in. A pet that is gone from the bag is gone from the crew.
function AirshipServer.Settle(data: any, now: number): number
	local ship = data.Airship
	if ship.Level then -- a save of the first ship (2026-12-25): one level for everything, its crates only counted
		for _, key in AirshipConfig.Order do
			ship[key] = math.max(ship[key], math.clamp(ship.Level, 1, #AirshipConfig.Upgrades[key].Cost))
		end
		for _ = 1, ship.Crates or 0 do
			table.insert(ship.Hold, { T = "Money", C = (ship.Load or 0) / ship.Crates })
		end
		ship.Level, ship.Crates, ship.Load = nil, nil, nil
	end
	for i = #ship.Crew, 1, -1 do
		local pet = data.OwnedPets[ship.Crew[i]]
		if not pet or not PetsConfig.ById[pet.SpeciesId] then
			table.remove(ship.Crew, i)
		end
	end
	local room = At(ship, "Cabin", "Hold") - #ship.Hold
	if not unlocked(data) or #ship.Crew == 0 or room <= 0 or ship.Since > now or ship.Since <= 0 then
		ship.Since = now -- it lies at the dock (or the clock went back): a trip starts afresh
		return 0
	end
	local seconds = At(ship, "Speed", "Seconds")
	local came = math.min(room, math.floor((now - ship.Since) / seconds))
	if came > 0 then
		local key, share = tripOf(data).Key, carry(data)
		for _ = 1, came do
			table.insert(ship.Hold, { T = key, C = share })
		end
		ship.Since = if came == room then now else ship.Since + came * seconds
	end
	return came
end

local function sailing(data: any): boolean
	return unlocked(data) and #data.Airship.Crew > 0 and #data.Airship.Hold < At(data.Airship, "Cabin", "Hold")
end

-- the snapshot key Airship
function AirshipServer.Offer(player: Player): Info?
	local data = pm and pm.GetData(player)
	if not data then
		return nil
	end
	local ship = data.Airship
	return {
		Trip = tripOf(data).Key,
		Crew = table.clone(ship.Crew),
		Crates = #ship.Hold,
		NextAt = if sailing(data) then ship.Since + At(ship, "Speed", "Seconds") else nil,
		Speed = ship.Speed,
		Cargo = ship.Cargo,
		Cabin = ship.Cabin,
		Treasures = table.clone(ship.Treasures),
		Boosts = table.clone(ship.Boosts),
		New = if unlocked(data) and ship.Seen ~= true then true else nil, -- its card is still to come (UI/AirshipCard)
	}
end

local function show(player: Player, data: any)
	local ship = data.Airship
	local crew = {}
	for _, uid in ship.Crew do
		local pet = data.OwnedPets[uid]
		if pet then
			table.insert(crew, pet.SpeciesId .. ":" .. tostring(pet.MutMod or "None"))
		end
	end
	player:SetAttribute("ShipCrew", table.concat(crew, ","))
	player:SetAttribute("ShipLook", if unlocked(data) then AirshipConfig.Look(ship) else 0)
	player:SetAttribute("ShipCrates", #ship.Hold)
	player:SetAttribute("ShipPerfect", ship.Boosts[1] ~= nil and ship.Boosts[1].Perfect == true) -- the launch bar stops at its best (FlightClient)
	player:SetAttribute("ShipSailing", sailing(data))
	pm.PushSnapshot(player, { "Airship" })
end

local function fail(reason: string, extra: Info?): (boolean, Info)
	local info: Info = extra or {}
	info.reason = reason
	return false, info
end

local function ready(player: Player): (any, string?)
	local data = pm.GetData(player)
	if not unlocked(data) then
		return nil, "Reach section " .. AirshipConfig.UnlockZone .. " first"
	end
	if AirshipServer.Settle(data, os.time()) > 0 then
		show(player, data) -- also when the action itself is refused
	end
	return data, nil
end

-- { Crew = { uid, ... } }: the whole new crew
local function setCrew(player: Player, p: any): (boolean, Info)
	local data, why = ready(player)
	if not data then
		return fail(why :: string)
	end
	local want = if type(p) == "table" then p.Crew else nil
	if type(want) ~= "table" or #want > At(data.Airship, "Cabin", "Slots") then
		return fail("Bad request")
	end
	local crew: { string } = {}
	for i = 1, #want do
		local uid = want[i]
		local pet = if type(uid) == "string" then data.OwnedPets[uid] else nil
		if not pet or not PetsConfig.ById[pet.SpeciesId] or table.find(crew, uid) then
			return fail("Bad request")
		end
		if hub.InPen(data, uid) then
			return fail("That pet is in your pen")
		end
		table.insert(crew, uid)
	end
	local ship = data.Airship
	if #ship.Crew == 0 then
		ship.Since = os.time()
	end
	ship.Crew = crew
	show(player, data)
	return true, { Crew = table.clone(crew) }
end

-- { Trip = key }: where it sails from now on; the trip under way brings the new one's crate
local function setTrip(player: Player, p: any): (boolean, Info)
	local data, why = ready(player)
	if not data then
		return fail(why :: string)
	end
	local key = if type(p) == "table" then p.Trip else nil
	local trip = AirshipConfig.TripOf(key, data.BestZone)
	if trip.Key ~= key then
		return fail("Reach that section first")
	end
	data.Airship.Trip = trip.Key
	show(player, data)
	return true, { Trip = trip.Key }
end

-- a treasure he has not found yet: one of the crate's own trip, on a Treasure Hunt one of any trip he knows
local function findTreasure(data: any, trip: any): string?
	if rng:NextNumber(0, 100) >= (trip.Treasure or AirshipConfig.TreasureChance) then
		return nil
	end
	local missing = {}
	for _, t in AirshipConfig.Treasures do
		if not data.Airship.Treasures[t.Id] and (t.Zone == trip.Zone or trip.Treasure and t.Zone <= data.BestZone) then
			table.insert(missing, t.Id)
		end
	end
	return if #missing > 0 then missing[rng:NextInteger(1, #missing)] else nil
end

-- one of AirshipConfig.Extras by weight, nil = nothing more; perks = only what a flight uses
local function another(perks: boolean): any
	local all = 0
	for _, e in AirshipConfig.Extras do
		all += if perks and not AirshipConfig.Perks[e.Kind] then 0 else e.Weight
	end
	local x = rng:NextNumber(0, if perks then all else 100)
	for _, e in AirshipConfig.Extras do
		if not perks or AirshipConfig.Perks[e.Kind] then
			x -= e.Weight
			if x < 0 then
				return e
			end
		end
	end
	return nil
end

-- takes the oldest crate out of the hold and gives what is in it: { Tier, Boost = { M, L?, a perk? }, Extra?, Treasure? }
local function openOne(player: Player, data: any): Info
	local ship = data.Airship
	if #ship.Hold >= At(ship, "Cabin", "Hold") then
		ship.Since = os.time() -- the full hold kept it at the dock until now
	end
	local own = table.remove(ship.Hold, 1)
	local trip = AirshipConfig.TripOf(own.T, data.BestZone)
	local tier = AirshipConfig.CrateAt(trip, rng:NextNumber(0, 100))
	local found = 0
	for _ in ship.Treasures do
		found += 1
	end
	local _, train = hub.Rates(player)
	local boost: Info = { M = AirshipConfig.Boost(ship, own.C, trip, tier.Mult, found, ZonesConfig.LANDING_PEN_SECONDS) }
	table.insert(ship.Boosts, boost)

	local give = trip.Prize or another(false)
	local perk = if give and AirshipConfig.Perks[give.Kind] then give
		elseif trip.Prize and rng:NextNumber(0, 100) < AirshipConfig.PrizeExtra then another(true) else nil
	if perk then
		boost[perk.Kind] = AirshipConfig.PerkOf(perk.Kind, table.find(AirshipConfig.Crates, tier) or 1)
	end
	local extra: Info? = nil
	if give and give.Kind == "Luck" then
		boost.L = give.Times + tier.Luck
	elseif give and give.Kind == "WingPower" then
		local power = math.min(math.floor(train * give.Seconds * tier.Mult), pm.WingPowerRoom(player))
		pm.AddWingPower(player, power, "AirshipCrate")
		extra = { Kind = "WingPower", Amount = power }
	elseif give and give.Kind == "Pet" then
		local pet = gacha.GrantFound(player, if trip.Prize then data.BestZone else rng:NextInteger(1, data.BestZone))
		extra = if pet then { Kind = "Pet", Pet = pet } else nil
	end
	local treasure = findTreasure(data, trip)
	if treasure then
		ship.Treasures[treasure] = true
	end
	return { Tier = tier.Key, Boost = boost, Extra = extra, Treasure = treasure }
end

-- the boost that the next flight that counts will use; FlightServer looks at it when he launches
function AirshipServer.NextBoost(player: Player): Info?
	local data = pm and pm.GetData(player)
	return if data then data.Airship.Boosts[1] else nil
end

-- a landing that counts uses the oldest boost: { M, L?, a perk? }, nil when none waits
function AirshipServer.TakeBoost(player: Player): Info?
	local data = pm and pm.GetData(player)
	if not data or #data.Airship.Boosts == 0 then
		return nil
	end
	local boost = table.remove(data.Airship.Boosts, 1)
	show(player, data)
	return boost
end

-- { All = true? }: one crate, or every crate in the hold -> { Got = { what was in each }, Crates = how many are left }
local function open(player: Player, p: any): (boolean, Info)
	local data, why = ready(player)
	if not data then
		return fail(why :: string)
	end
	local hold = data.Airship.Hold
	if #hold < 1 then
		return fail("No crates yet")
	end
	local room = AirshipConfig.BoostsMost - #data.Airship.Boosts
	if room < 1 then
		return fail("Fly first! Your boosts are full")
	end
	if shop and shop.TrainUnknown(player) then -- as OfflineServer.Claim: never half for good
		return fail("Try again in a moment")
	end
	local got = {}
	for i = 1, if type(p) == "table" and p.All == true then math.min(#hold, room) else 1 do
		got[i] = openOne(player, data)
	end
	pm.SyncAttributes(player)
	show(player, data)
	return true, { Got = got, Crates = #hold }
end

-- { Key = the one the player saw }: the ship's next upgrade (AirshipConfig.NextUpgrade)
local function upgrade(player: Player, p: any): (boolean, Info)
	local data, why = ready(player)
	if not data then
		return fail(why :: string)
	end
	local key = if type(p) == "table" then p.Key else nil
	if type(key) ~= "string" or not table.find(AirshipConfig.Order, key) then
		return fail("Bad request")
	end
	local ship = data.Airship
	local cost = AirshipConfig.Upgrades[key].Cost[ship[key] + 1]
	if not cost then
		return fail("Already at the highest level")
	end
	if key ~= AirshipConfig.NextUpgrade(ship) then
		return fail("Another upgrade comes first")
	end
	if pm.SpendStardust(player, cost, "Shop", "Airship" .. key) ~= true then
		return fail("Not enough money", { Cost = cost })
	end
	ship[key] += 1
	show(player, data)
	return true, { Key = key, Level = ship[key] }
end

-- its card stands before him (UI/AirshipCard): once in a save
local function seen(player: Player, _: any): (boolean, Info?)
	local data = pm.GetData(player)
	if unlocked(data) then
		data.Airship.Seen = true
		pm.PushSnapshot(player, { "Airship" })
	end
	return true, nil
end

-- once a second for each player: crates that came in, his first look at the ship, a new trip's news
local function look(player: Player)
	local data = pm.GetData(player)
	if data and player:GetAttribute("DataLoaded") == true then
		local came = AirshipServer.Settle(data, os.time())
		local first = unlocked(data) and (player:GetAttribute("ShipLook") or 0) == 0
		if came > 0 or first or player:GetAttribute("ShipSailing") ~= sailing(data) then
			show(player, data)
		end
		local best = data.BestZone
		knownZone[player] = knownZone[player] or best
		if player:GetAttribute("ActiveState") == "Hub" then
			if came > 0 then
				notifyRemote:FireClient(player, "Reward", { Text = if came > 1 then `Your airship brought {came} crates!` else "Your airship brought a crate!" })
			end
			if best > knownZone[player] then
				for _, trip in AirshipConfig.Trips do
					if trip.Zone > math.max(knownZone[player], AirshipConfig.UnlockZone) and trip.Zone <= best then -- the first one comes with the ship's own card
						notifyRemote:FireClient(player, "Reward", { Text = `New airship trip: {trip.Name}!` })
					end
				end
				knownZone[player] = best
			end
		end
	end
end

function AirshipServer.Init(c: any)
	pm, hub, gacha, shop = c.Get("ProfileManager"), c.Get("HubServer"), c.Get("PetGachaServer"), c.Get("MonetizationServer")
	notifyRemote = c.Remotes.Get("Notify")
	hub.RegisterAction("AirshipCrew", setCrew)
	hub.RegisterAction("AirshipTrip", setTrip)
	hub.RegisterAction("AirshipOpen", open)
	hub.RegisterAction("AirshipUpgrade", upgrade)
	hub.RegisterAction("AirshipSeen", seen)
	Players.PlayerRemoving:Connect(function(player: Player)
		knownZone[player] = nil
	end)
	task.spawn(function()
		while true do
			task.wait(1)
			for _, player in Players:GetPlayers() do
				task.spawn(look, player) -- an error in one player's save stops nobody else's ship
			end
		end
	end)
end

return AirshipServer
