--!strict
-- AdminServer (owner, 2027-01-01: "add a admin panel sometime soon so i can just give myself certain numbers to test stuff"): HubAction "Admin"
-- { Do, Value?, Id?, Size?, Mut? } from UI/AdminScreen. Only the game's maker may, in the live game too, and it is asked here: a client that
-- sends it for anybody else gets "Not allowed". Every number is set, not added, and goes through no log of the economy.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any
local ShopConfig = require(Config:WaitForChild("ShopConfig", 10) :: ModuleScript) :: any
local WingsConfig = require(Config:WaitForChild("WingsConfig", 10) :: ModuleScript) :: any
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig", 10) :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig", 10) :: ModuleScript) :: any

local AdminServer = {}

local MOST = 1e15 -- of any number (what RemoteValidator lets through)
local BOOST_SECONDS, EVENT_SECONDS = 15 * 60, 5 * 60

local ctx: any = nil
local pm: any = nil
local hub: any = nil

type Info = { [string]: any }
type Do = (player: Player, data: any, n: number, p: any) -> string? -- a text = why not

local function ladder(key: string): Do
	return function(player, data, n)
		n = math.clamp(n, 0, #ShopConfig.LadderByKey[key].Costs)
		while data.Levels[key] < n do
			hub.RaiseLevel(player, key) -- with all that a bought one brings
		end
		data.Levels[key] = n
		return nil
	end
end

local DO: { [string]: Do } = {
	Stardust = function(_, data, n)
		data.Stardust = n
		return nil
	end,
	WingPower = function(_, data, n)
		data.WingPower = n
		data.WingPowerLifetime = math.max(data.WingPowerLifetime, n)
		return nil
	end,
	Snowflakes = function(_, data, n)
		data.Snowflakes = n
		return nil
	end,
	SaveAll = function(_, data, n)
		data.SaveAllCredits, data.PausedBoosts.SaveAllCredits = math.min(n, 999), nil
		return nil
	end,
	Luck = function(_, data, n) -- so much on top of the sections' times number, for good (they give it by the same field: LuckMath.MilestoneX)
		n = math.min(n, EventsConfig.LuckCap)
		local sum = 0
		for _, zone in ZonesConfig.List do
			if n >= 1 and zone.Breakthrough.LuckAdd then
				sum += zone.Breakthrough.LuckAdd
				n -= 1
			end
		end
		data.LuckAddBonus = sum + n
		return nil
	end,
	Wings = function(_, data, n)
		n = math.clamp(n, 1, #WingsConfig.List)
		data.WingTier, data.EquippedWingTier = n, n
		return nil
	end,
	Training = function(_, data, n)
		for _, stat in WorkshopConfig.Stats do
			data.Workshop[stat] = math.clamp(n, 0, WorkshopConfig.MaxLevel)
		end
		return nil
	end,
	Section = function(player, data, n)
		n = math.clamp(n, 0, #ZonesConfig.List)
		for z = n + 1, #ZonesConfig.List do
			data.ClaimedMilestones[tostring(z)] = nil
		end
		data.BestZone = math.min(data.BestZone, n)
		hub.AwardBreakthroughs(player, n) -- what the sections up to it give
		data.SeenZone = n
		player:SetAttribute("SeenZone", n)
		return nil
	end,
	Pen = ladder("Income"),
	Tree = ladder("Luck"),
	Pet = function(player, _, _, p)
		local pet = ctx.Get("PetGachaServer").GrantPet(player, p.Id, p.Size, p.Mut, true)
		return if pet then nil else "No pet with that name"
	end,
	Boosts = function(_, data)
		for key in ShopConfig.Pausable do
			if key ~= "SaveAllCredits" then
				ShopConfig.AddBoost(data, key, BOOST_SECONDS, os.time())
			end
		end
		return nil
	end,
	Rewards = function(player, data) -- the chests, the daily gift and the playtime gifts are ready now
		data.IslandChestClaims = {}
		data.LastDailyClaimUnix = if data.DailyStreak > 0 then os.time() - EventsConfig.Daily.CooldownHours * 3600 - 60 else 0
		hub.SkipGiftTime(player, 24 * 3600)
		return nil
	end,
	Event = function(_, _, _, p)
		for _, m in EventsConfig.Major do
			if m.Id == p.Id then
				ctx.Get("EventServer").StartMajor(m.Id, EVENT_SECONDS)
				return nil
			end
		end
		return "No such event"
	end,
	Passes = function(player, _, n)
		ctx.Get("MonetizationServer").LendPasses(player, n > 0)
		return nil
	end,
	StartOver = function(player)
		pm.StartOver(player)
		return nil
	end,
}

local function onAdmin(player: Player, p: any): (boolean, Info?)
	local fn = if type(p) == "table" and type(p.Do) == "string" then DO[p.Do] else nil
	if player.UserId ~= game.CreatorId then
		return false, { reason = "Not allowed" }
	elseif not fn then
		return false, { reason = "Bad request" }
	elseif player:GetAttribute("ActiveState") ~= "Hub" then -- never on a flying player: new wings and a new best section would break the run
		return false, { reason = "Land first" }
	end
	local data, v = pm.GetData(player), tonumber(p.Value) or 0
	local why = fn(player, data, math.clamp(math.floor(if v == v then v else 0), 0, MOST), p)
	if why then
		return false, { reason = why }
	end
	local boards = ctx.Get("LeaderboardServer")
	if boards and p.Do ~= "Event" then -- a changed save stands on no board of the week, until he starts over
		data.Admin = p.Do ~= "StartOver"
		boards.Forget(player)
	end
	if player.Parent and p.Do ~= "StartOver" then
		pm.SyncAttributes(player)
		pm.RecomputeLuck(player)
		if p.Do == "Wings" or p.Do == "Training" then
			hub.AttachWing(player)
		end
		hub.RefreshPedestals(player)
		pm.PushSnapshot(player, nil)
	end
	return true, { Do = p.Do }
end

function AdminServer.Init(c: any)
	ctx, pm, hub = c, c.Get("ProfileManager"), c.Get("HubServer")
	if pm and hub then
		hub.RegisterAction("Admin", onAdmin)
	end
end

return AdminServer
