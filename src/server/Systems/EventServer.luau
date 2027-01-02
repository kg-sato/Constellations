--!strict
-- EventServer (S1, Wave 2): server-wide sky events and personal engagement boosts (CONTRACTS 4, 7; GDD 2, 6A).
-- Reachable Surge: every Surge.CycleSeconds one zone in 1 .. min(#Zones, max(1, lowest BestZone of loaded players) + 1) is
-- boosted for Surge.ActiveSeconds: landings there get x Surge.LuckX luck and x Surge.StardustMult flight Stardust
-- (FlightServer asks LuckFor(player, zoneId) at landing).
-- Major Sky Events: one every MajorIntervalMin..Max seconds after the previous one ends, picked by Weight, lasting
-- MajorDurationSeconds: x (1 + LuckAdd) luck for everyone (RecomputeLuck asks LuckFor(player, 0)) and the event mutation
-- chance on every roll (PetGachaServer asks ActiveMajor). StartMajor(id?, seconds?) serves the Server Sky Event
-- product: it stacks onto a running event instead of replacing it.
-- Frostfall (EventsConfig.Frost, 2026-12-24): Boreas is the event "Frost", started by the clock at every full and half hour of its
-- season. An event that runs then waits and goes on when he leaves, and so does one bought during his visit; none of the drawn
-- ones begins so late that he would cut it short.
-- Creator Rewards curve: EventsConfig.PersonalBoosts at 480 s / 660 s of session time (Runtime.PersonalBoost*).
-- WorldEventUpdate goes to every player on each change and to each player on join. One 1 Hz loop, no per-frame work;
-- LuckFor / ActiveMajor are plain reads that never yield.
-- API (CONTRACTS 7): GetState, LuckFor, ActiveMajor, StartMajor.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig", 10) :: ModuleScript) :: any

type Info = { [string]: any }

local IS_STUDIO = RunService:IsStudio()
local MAX_ZONE: number = #ZonesConfig.List
local FIRST_SURGE_DELAY = 30 -- s after server start, then every Surge.CycleSeconds
local MAX_MAJOR_SECONDS = 2 * 3600 -- stacked Server Sky Event purchases never run an event past this from now
local SURGE = EventsConfig.Surge

local EventServer = {}

local ctx: any = nil
local pm: any = nil -- ProfileManager
local updateRemote: any = nil
local notifyRemote: any = nil
local rng = Random.new()

local surgeZone: number? = nil
local surgeEnds = 0 -- unix
local nextSurge = 0 -- unix
local major: any = nil -- the running EventsConfig.Major entry
local majorEnds = 0 -- unix
local nextMajor = 0 -- unix
local held: { Event: any, Seconds: number }? = nil -- the event that waits until Boreas has left
local stall: Instance?, stallHome: Instance? = nil, nil -- Frostfall's stand, out of the world while no season runs
local joinedAt: { [Player]: number } = {} -- os.clock() at join = session start
local boostsGiven: { [Player]: number } = {} -- PersonalBoosts handed out so far (in order)
local boostLive: { [Player]: boolean } = {} -- a personal boost was running at the last update (to announce its end)
local lastTickWarn = 0

local MAJOR_BY_ID: { [string]: any } = {}
for _, e in EventsConfig.Major do
	MAJOR_BY_ID[e.Id] = e
end

local FROST = MAJOR_BY_ID.Frost

local function majorLive(): boolean
	return major ~= nil and os.time() < majorEnds
end

local function surgeLive(): boolean
	return surgeZone ~= nil and os.time() < surgeEnds
end

local function majorInterval(): number
	return rng:NextInteger(EventsConfig.MajorIntervalMin, EventsConfig.MajorIntervalMax)
end

-- switched off by the owner while the game runs: an event's Id, "Surge" or "Boosts" (Core/OffSwitch; Frost: EventsConfig.FrostState)
local function off(name: string): boolean
	local switch = ctx and ctx.Get("OffSwitch")
	return switch ~= nil and switch.Is(name)
end

-- nil = all of them are switched off
local function pickMajor(): any
	local total = 0
	for _, e in EventsConfig.Major do
		total += if off(e.Id) then 0 else e.Weight
	end
	local x = rng:NextNumber() * total
	for _, e in EventsConfig.Major do
		x -= if off(e.Id) then 0 else e.Weight
		if x < 0 then
			return e
		end
	end
	return nil
end

-- Highest zone the Surge may pick: one past the lowest BestZone among loaded players (zone 1-2 with nobody loaded).
local function reachableTop(): number
	local lowest: number? = nil
	for _, p in Players:GetPlayers() do
		if p:GetAttribute("DataLoaded") == true then
			local z = tonumber(p:GetAttribute("BestZone")) or 0
			lowest = if lowest then math.min(lowest, z) else z
		end
	end
	return math.clamp(math.max(1, lowest or 0) + 1, 1, MAX_ZONE)
end

local function personalBoost(player: Player): Info?
	local rt = if pm then pm.Runtime(player) else nil
	local ends = if rt then tonumber(rt.PersonalBoostUntil) or 0 else 0
	if not rt or ends <= os.time() then
		return nil
	end
	return { Name = tostring(rt.PersonalBoostName or ""), LuckAdd = tonumber(rt.PersonalBoostLuck) or 0, LuckX = rt.PersonalBoostX, EndsAtUnix = ends }
end

-- CONTRACTS 4 WorldEventUpdate shape; personalBoost only for that player.
local function stateFor(player: Player?): Info
	local live, surge = majorLive(), surgeLive()
	return {
		activeEvent = if live then major.Id else nil,
		endsAtUnix = if live then majorEnds else 0,
		surgeZoneId = if surge then surgeZone else nil,
		surgeEndsAtUnix = if surge then surgeEnds else 0,
		personalBoost = if player then personalBoost(player) else nil,
	}
end

local function sendTo(player: Player)
	if updateRemote and player.Parent == Players then
		updateRemote:FireClient(player, stateFor(player))
	end
end

local function broadcast()
	for _, p in Players:GetPlayers() do
		sendTo(p)
	end
end

local function recomputeAll()
	if not pm then
		return
	end
	for _, p in Players:GetPlayers() do
		if pm.GetData(p) then
			pm.RecomputeLuck(p)
		end
	end
end

local function giveBoost(player: Player, b: any)
	local rt = pm.Runtime(player)
	local ends = os.time() + b.DurationSeconds
	rt.PersonalBoostLuck = b.LuckAdd
	rt.PersonalBoostX = b.LuckX
	rt.PersonalBoostUntil = ends
	rt.PersonalBoostName = b.Name
	pm.RecomputeLuck(player)
	boostLive[player] = true
	if notifyRemote then
		notifyRemote:FireClient(player, "Reward", {
			Text = `{b.Name}! x{b.LuckX} Luck for {b.DurationSeconds}s`,
			Name = b.Name, LuckAdd = b.LuckAdd, Seconds = b.DurationSeconds, EndsAtUnix = ends,
		})
	end
	local am = ctx and ctx.Get("AnalyticsManager")
	if am and type(am.LogCustom) == "function" then
		pcall(am.LogCustom, player, "EngagementBoost_" .. b.AtSeconds)
	end
	sendTo(player)
end

local function showStall(live: boolean)
	if stall then
		stall.Parent = if live then stallHome else ServerStorage
	end
end

local function tick()
	local now = os.time()
	local changed = false
	if surgeZone and now >= surgeEnds then
		surgeZone = nil
		changed = true
	end
	if now >= nextSurge and not off("Surge") then
		surgeZone = rng:NextInteger(1, reachableTop())
		surgeEnds = now + SURGE.ActiveSeconds
		nextSurge = now + SURGE.CycleSeconds
		changed = true
	end
	local frost = EventsConfig.FrostState(now)
	showStall(frost.Live)
	if frost.Active and major ~= FROST then
		if major and majorEnds > now then
			held = { Event = major, Seconds = majorEnds - now }
		end
		major, majorEnds = FROST, frost.EndsAt
		recomputeAll()
		changed = true
	elseif major and now >= majorEnds then
		if major == FROST then
			nextMajor = math.max(nextMajor, now + 120) -- one that had to wait for him does not come on his heels
		else
			nextMajor = now + majorInterval()
		end
		major = if held then held.Event else nil
		majorEnds = now + (if held then held.Seconds else 0)
		held = nil
		recomputeAll()
		changed = true
	elseif not major and now >= nextMajor and not (frost.Live and frost.NextAt - now < EventsConfig.MajorDurationSeconds) then
		major = pickMajor()
		if major then
			majorEnds = now + EventsConfig.MajorDurationSeconds
			recomputeAll()
			changed = true
		end
	end
	if changed then
		broadcast()
	end
	-- Creator Rewards personal boosts (session time) and their end. Studio only: ServerStorage attribute
	-- TestSessionSeconds adds that many seconds to every session (480 fires the first boost at once).
	local clock = os.clock()
	if IS_STUDIO then
		clock += tonumber(ServerStorage:GetAttribute("TestSessionSeconds")) or 0
	end
	for player, t0 in table.clone(joinedAt) do
		local given = boostsGiven[player] or 0
		local b = EventsConfig.PersonalBoosts[given + 1]
		if b and clock - t0 >= b.AtSeconds and pm and pm.GetData(player) and not off("Boosts") then
			boostsGiven[player] = given + 1
			giveBoost(player, b)
		elseif boostLive[player] and not personalBoost(player) then
			boostLive[player] = nil
			sendTo(player)
		end
	end
end

-- API ----------------------------------------------------------------------------------------------------------------

function EventServer.GetState(): Info
	return stateFor(nil)
end

-- Both answers are times numbers. zoneId 0: (the running Major's luck or 1, 1) for RecomputeLuck. zoneId >= 1: (Surge.LuckX,
-- Surge.StardustMult) when it is the live Surge zone, else (1, 1), for FlightServer at landing. The two never count the same boost twice.
function EventServer.LuckFor(_player: Player, zoneId: number): (number, number)
	if zoneId == 0 then
		local luck = if majorLive() then 1 + major.LuckAdd else 1
		return luck, 1
	end
	if surgeLive() and zoneId == surgeZone then
		return SURGE.LuckX, SURGE.StardustMult
	end
	return 1, 1
end

function EventServer.ActiveMajor(): string?
	return if majorLive() then major.Id else nil
end

-- Seconds of a bought Major that would still count (it is cut at MAX_MAJOR_SECONDS), for the shop.
function EventServer.MajorRoom(): number
	if majorLive() and major == FROST then -- it would wait for him to leave
		return MAX_MAJOR_SECONDS - (if held then held.Seconds else 0)
	end
	return MAX_MAJOR_SECONDS - (if majorLive() then majorEnds - os.time() else 0)
end

-- Starts a Major (id = EventsConfig.Major Id, else a weighted pick) for `seconds` (default MajorDurationSeconds).
-- While one runs, a call without id (or with the running id) extends it instead of replacing it. Returns the Id. Somebody has paid for
-- it, so one comes even when all of them are switched off.
function EventServer.StartMajor(id: string?, seconds: number?): string
	local dur = EventsConfig.MajorDurationSeconds
	if type(seconds) == "number" and seconds == seconds and seconds >= 1 and seconds < math.huge then
		dur = math.floor(seconds)
	end
	local now = os.time()
	local wanted = if type(id) == "string" then MAJOR_BY_ID[id] else nil
	local function drawn(): any
		return wanted or pickMajor() or MAJOR_BY_ID.Solar
	end
	if majorLive() and major == FROST and wanted ~= FROST then -- his visit is not cut short: this one follows it
		local waits = held
		held = if waits and (wanted == nil or wanted == waits.Event) then { Event = waits.Event, Seconds = math.min(waits.Seconds + dur, MAX_MAJOR_SECONDS) }
			else { Event = drawn(), Seconds = math.min(dur, MAX_MAJOR_SECONDS) }
		return (held :: any).Event.Id
	elseif majorLive() and (wanted == nil or wanted == major) then
		majorEnds = math.min(majorEnds + dur, now + MAX_MAJOR_SECONDS)
	else
		major = drawn()
		majorEnds = now + math.min(dur, MAX_MAJOR_SECONDS)
	end
	recomputeAll()
	broadcast()
	return major.Id
end

-- lifecycle ----------------------------------------------------------------------------------------------------------

local function onJoin(player: Player)
	if joinedAt[player] then
		return
	end
	joinedAt[player] = os.clock()
	sendTo(player)
end

local function onLeave(player: Player)
	joinedAt[player] = nil
	boostsGiven[player] = nil
	boostLive[player] = nil
end

function EventServer.Init(c: any)
	ctx = c
	pm = c.Get("ProfileManager")
	updateRemote = c.Remotes.Get("WorldEventUpdate")
	notifyRemote = c.Remotes.Get("Notify")
	if not pm then
		warn("[EventServer] ProfileManager missing: no personal boosts or luck refresh")
	end
	local now = os.time()
	nextSurge = now + FIRST_SURGE_DELAY
	nextMajor = now + majorInterval()
	stall = workspace:FindFirstChild("FrostStall", true)
	stallHome = stall and stall.Parent
	showStall(EventsConfig.FrostState(now).Live)
	Players.PlayerAdded:Connect(onJoin)
	Players.PlayerRemoving:Connect(onLeave)
end

function EventServer.Start(c: any)
	for _, player in Players:GetPlayers() do
		onJoin(player)
	end
	while true do
		task.wait(1)
		local t0 = c.PerfStats.Begin()
		local ok, err = pcall(tick)
		if not ok and os.clock() - lastTickWarn > 30 then
			lastTickWarn = os.clock()
			warn("[EventServer] tick failed: " .. tostring(err))
		end
		c.PerfStats.End("EventServer", t0)
	end
end

return EventServer
