--!strict
-- SaluteServer (S1, Wave 2): Sky Salute / Wing Clink, the zero-voice hub co-op (GDD 6C; CONTRACTS 4, 7).
-- HubAction TriggerSalute { Target? }: one salute per Salute.CooldownSeconds per player. Target = that UserId when the
-- player is in this server within RANGE studs; with no Target, someone whose salute to you is still inside the
-- window (so [G] answers them), else the nearest player within RANGE. The target gets PlayerSaluted(source, false).
-- A salute back within Salute.WindowSeconds gives both Runtime.SaluteBuffUntil = now + BuffSeconds (+ the
-- SaluteBuffEndsUnix attribute and RecomputeLuck; FlightServer reads IsBuffed for the speed bonus) and
-- PlayerSaluted(other, true) to both. A reply skips the cooldown check (so answering never fails) but starts it.
-- API (CONTRACTS 7): IsBuffed.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any

type Info = { [string]: any }
type Pending = { target: Player, at: number }

local RANGE = 25 -- studs between the two characters
local SALUTE = EventsConfig.Salute

local SaluteServer = {}

local ctx: any = nil
local pm: any = nil -- ProfileManager
local salutedRemote: any = nil
local lastSalute: { [Player]: number } = {} -- os.clock() of the player's last salute
local pending: { [Player]: Pending } = {} -- the player's latest salute, waiting for an answer

local function rootPos(player: Player): Vector3?
	local char = player.Character
	local hrp = if char then char:FindFirstChild("HumanoidRootPart") else nil
	return if hrp and hrp:IsA("BasePart") then hrp.Position else nil
end

local function inRange(a: Player, b: Player): boolean
	local pa, pb = rootPos(a), rootPos(b)
	return pa ~= nil and pb ~= nil and (pa - pb).Magnitude <= RANGE
end

-- True when `from` saluted `to` less than WindowSeconds ago and is still waiting.
local function waiting(from: Player, to: Player, now: number): boolean
	local s = pending[from]
	return s ~= nil and s.target == to and now - s.at <= SALUTE.WindowSeconds
end

local function pickTarget(source: Player, payload: any, now: number): Player?
	local want = if type(payload) == "table" then payload.Target else nil
	if want ~= nil then
		local p = if type(want) == "number" then Players:GetPlayerByUserId(want) else nil
		return if p and p ~= source and inRange(source, p) then p else nil
	end
	for other in pending do
		if other ~= source and other.Parent == Players and waiting(other, source, now) and inRange(source, other) then
			return other
		end
	end
	local pos = rootPos(source)
	if not pos then
		return nil
	end
	local best: Player? = nil
	local bestDist = RANGE
	for _, p in Players:GetPlayers() do
		local q = if p ~= source then rootPos(p) else nil
		if q and (q - pos).Magnitude <= bestDist then
			best, bestDist = p, (q - pos).Magnitude
		end
	end
	return best
end

local function buff(player: Player, other: Player, ends: number)
	pm.Runtime(player).SaluteBuffUntil = ends
	player:SetAttribute("SaluteBuffEndsUnix", ends)
	pm.RecomputeLuck(player)
	salutedRemote:FireClient(player, other, true)
	local am = ctx.Get("AnalyticsManager")
	if am and type(am.LogCustom) == "function" then
		pcall(am.LogCustom, player, "SaluteBuff")
	end
end

local function onTriggerSalute(source: Player, payload: any): (boolean, Info?)
	local now = os.clock()
	local target = pickTarget(source, payload, now)
	if not target then
		return false, { reason = "Nobody close enough to salute" }
	end
	local reply = waiting(target, source, now)
	local left = SALUTE.CooldownSeconds - (now - (lastSalute[source] or -math.huge))
	if not reply and left > 0 then
		return false, { reason = `Salute ready in {math.ceil(left)}s`, Seconds = math.ceil(left) }
	end
	lastSalute[source] = now
	if reply then
		pending[target] = nil
		local ends = os.time() + SALUTE.BuffSeconds
		buff(source, target, ends)
		buff(target, source, ends)
		return true, { Target = target.UserId, Boosted = true, EndsAtUnix = ends }
	end
	pending[source] = { target = target, at = now }
	salutedRemote:FireClient(target, source, false)
	return true, { Target = target.UserId, Boosted = false }
end

function SaluteServer.IsBuffed(player: Player): boolean
	local rt = if pm then pm.Runtime(player) else nil
	return rt ~= nil and (tonumber(rt.SaluteBuffUntil) or 0) > os.time()
end

function SaluteServer.Init(c: any)
	ctx = c
	pm = c.Get("ProfileManager")
	salutedRemote = c.Remotes.Get("PlayerSaluted")
	Players.PlayerRemoving:Connect(function(player: Player)
		lastSalute[player] = nil
		pending[player] = nil
	end)
	local hub = c.Get("HubServer")
	if pm and hub and type(hub.RegisterAction) == "function" then
		hub.RegisterAction("TriggerSalute", onTriggerSalute)
	else
		warn("[SaluteServer] ProfileManager or HubServer missing: TriggerSalute is not bound")
	end
end

return SaluteServer
