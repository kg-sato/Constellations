--!strict
-- AirshipServer (owner, 2026-12-25: "Something similar to pet trips", "Build all three"): the pet airship of section 10
-- (AirshipConfig). data.Airship = { Level, Crew = { uid }, Since, Crates, Load }: with a pet aboard and room in the hold a trip
-- started at Since (unix) and brings a crate every TripSeconds, also while its owner is offline: settle() works out from the clock
-- what came in since the last look, so nothing runs for it. Load = what the crews of the waiting crates carried, added up, so
-- taking the crew off later never empties a crate. A crate is rolled when it is opened, by the pen's income of that moment.
-- A pet aboard is off limits for the pen, the merge and the bin (HubServer asks Aboard).
-- The client reads the snapshot key Airship (Offer) and the attributes ShipLevel (0 = not there yet), ShipCrates, ShipSailing.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local AirshipConfig = require(Config:WaitForChild("AirshipConfig", 10) :: ModuleScript) :: any
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any

local T = AirshipConfig.TripSeconds

type Info = { [string]: any }

local AirshipServer = {}

local pm: any = nil
local hub: any = nil
local gacha: any = nil
local notifyRemote: any = nil
local rng = Random.new()

function AirshipServer.Aboard(data: any, uid: string): boolean
	return table.find(data.Airship.Crew, uid) ~= nil
end

local function unlocked(data: any): boolean
	return data.BestZone >= AirshipConfig.UnlockZone
end

local function levelOf(data: any): any
	return AirshipConfig.Levels[math.clamp(math.floor(tonumber(data.Airship.Level) or 1), 1, #AirshipConfig.Levels)]
end

-- the share of its hold's worth this crew fills: 0 (nobody) .. 1 (every slot a Mythic or rarer)
local function carry(data: any): number
	local sum = 0
	for _, uid in data.Airship.Crew do
		local def = PetsConfig.ById[data.OwnedPets[uid].SpeciesId]
		sum += AirshipConfig.CarryOf(PetsConfig.Rarities[def.Rarity].Tier)
	end
	return sum / levelOf(data).Slots
end

-- Brings data.Airship up to `now`; returns the crates that came in. A pet that is gone from the bag is gone from the crew.
function AirshipServer.Settle(data: any, now: number): number
	local ship = data.Airship
	for i = #ship.Crew, 1, -1 do
		local pet = data.OwnedPets[ship.Crew[i]]
		if not pet or not PetsConfig.ById[pet.SpeciesId] then
			table.remove(ship.Crew, i)
		end
	end
	local room = levelOf(data).Hold - ship.Crates
	if not unlocked(data) or #ship.Crew == 0 or room <= 0 or ship.Since > now or ship.Since <= 0 then
		ship.Since = now -- it lies at the dock (or the clock went back): a trip starts afresh
		return 0
	end
	local came = math.min(room, math.floor((now - ship.Since) / T))
	if came > 0 then
		ship.Load += came * carry(data)
		ship.Crates += came
		ship.Since = if came == room then now else ship.Since + came * T
	end
	return came
end

local function sailing(data: any): boolean
	return unlocked(data) and #data.Airship.Crew > 0 and data.Airship.Crates < levelOf(data).Hold
end

-- the snapshot key Airship
function AirshipServer.Offer(player: Player): Info?
	local data = pm and pm.GetData(player)
	if not data then
		return nil
	end
	local ship = data.Airship
	return { Level = ship.Level, Crew = table.clone(ship.Crew), Crates = ship.Crates, NextAt = if sailing(data) then ship.Since + T else nil }
end

local function show(player: Player, data: any)
	player:SetAttribute("ShipLevel", if unlocked(data) then data.Airship.Level else 0)
	player:SetAttribute("ShipCrates", data.Airship.Crates)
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
	AirshipServer.Settle(data, os.time())
	return data, nil
end

-- { Crew = { uid, ... } }: the whole new crew
local function setCrew(player: Player, p: any): (boolean, Info)
	local data, why = ready(player)
	if not data then
		return fail(why :: string)
	end
	local want = if type(p) == "table" then p.Crew else nil
	if type(want) ~= "table" or #want > levelOf(data).Slots then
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

-- one crate. Money first, then what else is in it
local function open(player: Player, _p: any): (boolean, Info)
	local data, why = ready(player)
	if not data then
		return fail(why :: string)
	end
	local ship = data.Airship
	if ship.Crates < 1 then
		return fail("No crates yet")
	end
	local share = math.clamp(ship.Load / ship.Crates, 0, 1)
	if ship.Crates == levelOf(data).Hold then
		ship.Since = os.time() -- the full hold kept it at the dock until now
	end
	ship.Load = math.max(0, ship.Load - share)
	ship.Crates -= 1
	local pen, train = hub.Rates(player)
	local least = PetsConfig.BaseIncomePerSec * PetsConfig.SectionIncome[math.clamp(data.BestZone, 1, #PetsConfig.SectionIncome)]
	local money = math.floor(T * math.max(pen, least) * levelOf(data).Share * share)
	pm.AddStardust(player, money, "TimedReward", "AirshipCrate")
	local extra: Info? = nil
	local x = rng:NextNumber(0, 100)
	for _, e in AirshipConfig.Extras do
		x -= e.Weight
		if x < 0 then
			if e.Kind == "Luck" then
				data.PotionLuckExpiresUnix = math.max(os.time(), data.PotionLuckExpiresUnix) + e.Minutes * 60
				pm.SyncAttributes(player)
				pm.PushSnapshot(player, { "PotionLuckExpiresUnix" })
				extra = { Kind = "Luck", Minutes = e.Minutes }
			elseif e.Kind == "WingPower" then
				local power = math.floor(train * e.Seconds)
				pm.AddWingPower(player, power, "AirshipCrate")
				extra = { Kind = "WingPower", Amount = power }
			else
				local pet = gacha.GrantFound(player, rng:NextInteger(1, data.BestZone))
				extra = if pet then { Kind = "Pet", Pet = pet } else nil
			end
			break
		end
	end
	show(player, data)
	return true, { Money = money, Extra = extra, Crates = ship.Crates }
end

local function upgrade(player: Player, _p: any): (boolean, Info)
	local data, why = ready(player)
	if not data then
		return fail(why :: string)
	end
	local ship = data.Airship
	local to = AirshipConfig.Levels[ship.Level + 1]
	if not to then
		return fail("Already at the highest level")
	end
	if pm.SpendStardust(player, to.Cost, "Shop", "Airship") ~= true then
		return fail("Not enough money", { Cost = to.Cost })
	end
	ship.Level += 1
	show(player, data)
	return true, { Level = ship.Level }
end

function AirshipServer.Init(c: any)
	pm, hub, gacha = c.Get("ProfileManager"), c.Get("HubServer"), c.Get("PetGachaServer")
	notifyRemote = c.Remotes.Get("Notify")
	hub.RegisterAction("AirshipCrew", setCrew)
	hub.RegisterAction("AirshipOpen", open)
	hub.RegisterAction("AirshipUpgrade", upgrade)
	task.spawn(function()
		while true do
			task.wait(1)
			for _, player in Players:GetPlayers() do
				local data = pm.GetData(player)
				if data and player:GetAttribute("DataLoaded") == true then
					local came = AirshipServer.Settle(data, os.time())
					local first = unlocked(data) and (player:GetAttribute("ShipLevel") or 0) == 0
					if came > 0 or first or player:GetAttribute("ShipSailing") ~= sailing(data) then
						show(player, data)
					end
					if came > 0 and player:GetAttribute("ActiveState") == "Hub" then
						notifyRemote:FireClient(player, "Reward", { Text = if came > 1 then `Your airship brought {came} crates!` else "Your airship brought a crate!" })
					end
				end
			end
		end
	end)
end

return AirshipServer
