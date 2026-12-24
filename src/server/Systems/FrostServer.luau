--!strict
-- FrostServer (owner, 2026-12-24: "a 2 week limited event with rewards"; docs/FROSTFALL.md): the Snowflakes of Frostfall, the free
-- gift of every visit of Boreas and what the Snowflakes buy (EventsConfig.Frost). His visits themselves are EventServer's, his
-- modifiers and the pet of the Olympus Potion PetGachaServer's. Nothing here yields, so a purchase is made whole or not at all.
-- HubServer loads it, as OfflineServer: ServerBootstrap's frozen ORDER does not list it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any

local F = EventsConfig.Frost

type Info = { [string]: any }

local FrostServer = {}

local pm: any = nil
local gacha: any = nil
local analytics: any = nil

local REWARDS: { [string]: any } = {}
for _, r in F.Rewards do
	REWARDS[r.Id] = r
end

local function no(reason: string): (boolean, Info)
	return false, { reason = reason }
end

-- Pays (n > 0) or takes (n < 0) Snowflakes. `sku` names the reason in the analytics.
local function move(player: Player, data: any, n: number, sku: string)
	data.Snowflakes += n
	pm.PushSnapshot(player, { "Snowflakes", "FrostGift", "FrostBought", "GodLuck", "PotionLuckExpiresUnix" })
	if analytics then
		pcall(analytics[if n > 0 then "LogSource" else "LogSink"], player, "Snowflakes", math.abs(n), data.Snowflakes, if n > 0 then "Gameplay" else "Shop", sku)
	end
end

-- FlightServer at a paid landing. frost = the flight began while Boreas was here. Returns the Snowflakes it paid.
function FrostServer.Land(player: Player, frost: boolean, claims: number): number
	local data, now = pm.GetData(player), EventsConfig.FrostState(os.time())
	if not data or not (frost or now.Active) then
		return 0
	end
	if data.FrostCycle ~= now.Cycle then
		data.FrostCycle, data.FrostEarned = now.Cycle, 0
	end
	local S = F.Snow
	local n = math.min(S.PerRun + S.PerClaim * math.clamp(claims, 0, S.MaxClaims), S.MaxPerVisit - data.FrostEarned)
	if n <= 0 then
		return 0
	end
	data.FrostEarned += n
	move(player, data, n, "BoreasFlight")
	return n
end

local function gift(player: Player, _: any): (boolean, Info?)
	local data, now = pm.GetData(player), EventsConfig.FrostState(os.time())
	if not now.Active then
		return no("Boreas brings it on his next visit")
	elseif data.FrostGift == now.Cycle then
		return no("Already opened")
	end
	data.FrostGift = now.Cycle
	move(player, data, F.Snow.Gift, "BoreasGift")
	return true, { Snowflakes = F.Snow.Gift }
end

local function buy(player: Player, payload: any): (boolean, Info?)
	local data, now = pm.GetData(player), EventsConfig.FrostState(os.time())
	local r = if type(payload) == "table" and type(payload.Id) == "string" then REWARDS[payload.Id] else nil
	if not r then
		return no("Bad request")
	elseif not now.Live then
		return no("Frostfall is over")
	elseif EventsConfig.FrostHad(r, data.FrostBought[r.Id], now) then
		return no(if r.Once == "Visit" then "Back in stock when Boreas comes" else "You have it already")
	elseif r.Id == "Olympus" and data.GodLuck > 0 then
		return no("Save a pet first, the potion still works")
	elseif data.Snowflakes < r.Price then
		return no("Not enough Snowflakes")
	end
	local got: Info = { Id = r.Id }
	if r.Id == "Olympus" then
		data.GodLuck = 1
	elseif r.Minutes then
		data.PotionLuckExpiresUnix = math.max(os.time(), data.PotionLuckExpiresUnix) + r.Minutes * 60
		got.Minutes = r.Minutes
	else
		got.Pet = if r.Pet then gacha.GrantPet(player, r.Pet, nil, nil, true) else gacha.GrantFrozen(player)
		if not got.Pet then
			return no("Something went wrong, try again")
		end
	end
	data.FrostBought[r.Id] = now.Cycle
	move(player, data, -r.Price, "Frost" .. r.Id)
	pm.SyncAttributes(player) -- GodLuck, and the luck of the 2x
	return true, got
end

function FrostServer.Init(c: any)
	pm, gacha, analytics = c.Get("ProfileManager"), c.Get("PetGachaServer"), c.Get("AnalyticsManager")
	local hub = c.Get("HubServer")
	hub.RegisterAction("FrostGift", gift)
	hub.RegisterAction("FrostBuy", buy)
	-- Studio only: ServerStorage attribute TestFrost = Snowflakes for the first player
	if game:GetService("RunService"):IsStudio() then
		local ServerStorage = game:GetService("ServerStorage")
		ServerStorage:GetAttributeChangedSignal("TestFrost"):Connect(function()
			local player = game:GetService("Players"):GetPlayers()[1]
			local data = if player then pm.GetData(player) else nil
			if data then
				move(player, data, (tonumber(ServerStorage:GetAttribute("TestFrost")) or 0) - data.Snowflakes, "Test")
			end
		end)
	end
end

return FrostServer
