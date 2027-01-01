--!strict
-- AchievementServer (owner, 2027-01-01: "lets make the achievements right now for the game"): gives the Roblox badges of AchievementsConfig.
-- Every LOOK seconds it reads the save of everyone who stands in the hub, so it catches every way to earn one, the message never covers a flight
-- or a film, and who had earned one before its badge was made gets it on the next visit. Roblox is asked once a visit which ones he has.
-- Studio gives none: the player attribute QABadges lists the keys he would have.
local BadgeService: any = game:GetService("BadgeService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local AchievementsConfig = require(Config:WaitForChild("AchievementsConfig", 10) :: ModuleScript) :: any
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any

local IS_STUDIO = game:GetService("RunService"):IsStudio()
local LOOK = 4

local AchievementServer = {}

local has: { [Player]: { [string]: boolean } } = {} -- key -> he has it, or has been given it in this visit

-- what his save says: different pets, the rarest one's tier, and whether every section of the Index is complete
local function facts(data: any): (number, number, boolean)
	local pets, tier, all = 0, 0, true
	for _, def in PetsConfig.List do
		if data.UnlockedIndexIds[def.Id] then
			pets += 1
			tier = math.max(tier, PetsConfig.Rarities[def.Rarity].Tier)
		elseif PetsConfig.NeededForIndexClear(def) then
			all = false
		end
	end
	return pets, tier, all
end

function AchievementServer.Earned(data: any): { any }
	local pets, tier, all = facts(data)
	local out = {}
	for _, a in AchievementsConfig.List do
		local n = a.Need
		if pets >= (n.Pets or 0) and data.BestZone >= (n.Zone or 0) and data.WingTier >= (n.Wings or 0) and data.TotalFlights >= (n.Flights or 0)
			and (not n.Rarity or tier >= PetsConfig.Rarities[n.Rarity].Tier) and (not n.Index or all) then
			table.insert(out, a)
		end
	end
	return out
end

-- which ones he has on Roblox; nil = no answer, ask again later
local function known(player: Player): { [string]: boolean }?
	local ids, keys = {}, {}
	for _, a in AchievementsConfig.List do
		if a.BadgeId ~= 0 then
			table.insert(ids, a.BadgeId)
			keys[a.BadgeId] = a.Key
		end
	end
	local out = {}
	local ok = #ids == 0 or pcall(function()
		for _, b in BadgeService:GetUserBadgesAsync(player.UserId, ids) do
			local key = keys[tonumber(b.BadgeId)]
			if key then
				out[key] = true
			end
		end
	end)
	return if ok then out else nil
end

local function look(player: Player, data: any)
	local earned = AchievementServer.Earned(data)
	if IS_STUDIO then
		local names = {}
		for _, a in earned do
			table.insert(names, a.Key)
		end
		player:SetAttribute("QABadges", table.concat(names, " "))
		return
	end
	local mine = has[player] or known(player)
	if not mine then
		return
	end
	has[player] = mine
	for _, a in earned do
		if a.BadgeId ~= 0 and not mine[a.Key] and player.Parent then
			local ok, err = pcall(function()
				BadgeService:AwardBadgeAsync(player.UserId, a.BadgeId)
			end)
			mine[a.Key] = true -- once a visit, also when Roblox refused: the next visit asks again
			if not ok then
				warn(`[AchievementServer] {a.Key}: {err}`)
			end
		end
	end
end

function AchievementServer.Init(c: any)
	local pm = c.Get("ProfileManager")
	Players.PlayerRemoving:Connect(function(player: Player)
		has[player] = nil
	end)
	task.spawn(function()
		while task.wait(LOOK) do
			for _, player in Players:GetPlayers() do
				local data = pm.GetData(player)
				if data and (player:GetAttribute("ActiveState") or "Hub") == "Hub" and player:GetAttribute("IntroPending") ~= true then
					local ok, err = pcall(look, player, data)
					if not ok then
						warn(`[AchievementServer] {err}`)
					end
				end
			end
		end
	end)
end

return AchievementServer
