--!strict
-- FriendServer (owner, 2026-12-25: "Friend invites / friends in server boosts luck 15% each friend"): every Roblox friend in the
-- same server gives both of them EventsConfig.FriendLuckAdd luck, from the moment one joins until one leaves. The count is the
-- player attribute FriendsHere (the HUD's Friends button shows it); RecomputeLuck asks LuckFor.
-- A friend request accepted during the visit counts from the next join.
-- Studio only: the attribute TestFriends = n on a player, set on the server, stands for n more friends.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any

local IS_STUDIO = game:GetService("RunService"):IsStudio()
local RETRY_FIRST, RETRY_MAX = 2, 60 -- seconds after a check Roblox did not answer; the gap doubles

local FriendServer = {}

local pm: any = nil -- ProfileManager
local friends: { [Player]: { [Player]: boolean } } = {} -- everyone here, each with their friends here

local function show(player: Player)
	local n = if IS_STUDIO then math.max(0, math.floor(tonumber(player:GetAttribute("TestFriends")) or 0)) else 0
	for _ in friends[player] do
		n += 1
	end
	if player:GetAttribute("FriendsHere") ~= n then
		player:SetAttribute("FriendsHere", n)
		pm.SyncAttributes(player) -- nothing before the save is there; its load works the luck out itself
	end
end

-- Asks until Roblox answers or one of the two has left: an error never counts as "not friends".
local function check(a: Player, b: Player)
	local gap = RETRY_FIRST
	while friends[a] and friends[b] do
		local ok, yes = pcall(function(): any
			return a:IsFriendsWithAsync(b.UserId)
		end)
		if ok then
			local ofA, ofB = friends[a], friends[b] -- one may have left while Roblox answered
			if yes and ofA and ofB then
				ofA[b], ofB[a] = true, true
				show(a)
				show(b)
			end
			return
		end
		if gap == RETRY_FIRST then
			warn(`[FriendServer] no answer yet whether {a.Name} and {b.Name} are friends: {yes}`)
		end
		task.wait(gap)
		gap = math.min(gap * 2, RETRY_MAX)
	end
end

local function onJoin(player: Player)
	if friends[player] then
		return
	end
	local others = {}
	for other in friends do
		table.insert(others, other)
	end
	friends[player] = {}
	show(player)
	if IS_STUDIO then
		player:GetAttributeChangedSignal("TestFriends"):Connect(function()
			if friends[player] then
				show(player)
			end
		end)
	end
	for _, other in others do
		task.spawn(check, player, other)
	end
end

local function onLeave(player: Player)
	local mine = friends[player]
	friends[player] = nil
	for other in mine or {} do
		friends[other][player] = nil
		show(other)
	end
end

function FriendServer.LuckFor(player: Player): number -- a times number
	return 1 + EventsConfig.FriendLuckAdd * (tonumber(player:GetAttribute("FriendsHere")) or 0)
end

function FriendServer.Init(c: any)
	pm = c.Get("ProfileManager")
	Players.PlayerAdded:Connect(onJoin)
	Players.PlayerRemoving:Connect(onLeave)
	for _, player in Players:GetPlayers() do
		onJoin(player)
	end
end

return FriendServer
