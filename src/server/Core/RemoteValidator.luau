--!strict
-- RemoteValidator (S1a, Wave 1): steps 1-3 of the CONTRACTS section 4 validation order for every client -> server
-- remote, from one schema table: per-player sliding-window rate limit -> argument count + typeof -> finite numbers,
-- ranges, UTF-8 strings, id charsets and payload shape. Handlers bound with Bind / BindFunction then do the state
-- checks and the atomic mutate. Rejects are shadow-scored (Player attribute ShadowScore + throttled warn); V1 never
-- kicks. Handler errors are caught and logged, so one bad call never breaks the connection.
-- API (CONTRACTS 7): Bind, BindFunction, Validate, Reject.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared", 10) :: Instance
local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local Remotes = require(Shared:WaitForChild("Remotes", 10) :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig", 10) :: ModuleScript) :: any

local RemoteValidator = {}

type Spec = {
	t: string, -- "number" | "string" | "enum" | "timing" | "payload"
	min: number?,
	max: number?,
	pattern: string?,
	values: { [string]: boolean }?,
	optional: boolean?,
}
type Schema = { rate: number, args: { Spec } }

local WINDOW = 1 -- seconds of the sliding rate-limit window
local WARN_INTERVAL = 10 -- max one warn per player per 10 s
local SCORE_FLUSH_SECONDS = 0.5 -- ShadowScore attribute writes are batched so a reject flood is not re-broadcast
local ID = "^[%w_%-]+$" -- run ids (GUID without braces), pickup ids ("R12", "P3")
local PAYLOAD_STRING = "^[%w_%-]*$" -- payload values are ids/enums ("p12", "Legendary", "1h"); "" clears a pedestal
local PAYLOAD_KEY = "^[%a_][%w_]*$"
local MAX_PAYLOAD_KEYS = 16
local MAX_ARRAY = 32
local MAX_STRING = 48
local MAX_PAYLOAD_NUMBER = 1e15 -- UserIds (TriggerSalute Target) exceed 1e9
local MAX_TIMING_OFFSET = 1 -- seconds; the timing bar cycle is 1.0 s
local EPS = 1e-6
-- Day 18: follows the corridor (2.5 x its length, as 10000 was to 4,050). The literal 10000 dropped every telemetry
-- packet and every FlightEnded past 10,000 studs, so no flight could land from the end of section 11 on
local S_MAX = 2.5 * ZonesConfig.CORRIDOR_LENGTH -- generous so float noise never drops a FlightEnded

local TIMINGS = { Perfect = true, Good = true, Miss = true }

local DROP_RATE_KEYS: { [string]: boolean } = {}
for i = 1, #ZonesConfig.List do
	DROP_RATE_KEYS["Zone" .. i] = true
end

local RUN_ID: Spec = { t = "string", max = MAX_STRING, pattern = ID }

-- One schema per client -> server remote (CONTRACTS 4). rate = calls per second (~1.5-2x the legit maximum).
local SCHEMAS: { [string]: Schema } = {
	LaunchRequest = { rate = 2, args = {
		{ t = "number", min = 0.10 - EPS, max = 1.0 + EPS },
		{ t = "timing" },
	} },
	UpdateFlightTelemetry = { rate = 20, args = {
		RUN_ID,
		{ t = "number", min = -100, max = S_MAX },
		{ t = "number", min = -100, max = S_MAX },
	} },
	PickupClaim = { rate = 25, args = {
		RUN_ID,
		{ t = "string", max = MAX_STRING, pattern = ID },
	} },
	FlightEnded = { rate = 2, args = {
		RUN_ID,
		{ t = "number", min = -100, max = S_MAX },
		{ t = "enum", values = { Landed = true, Fallen = true, ManualReturn = true } },
	} },
	HubAction = { rate = 12, args = {
		{ t = "enum", values = Remotes.HubActions },
		{ t = "payload", optional = true },
	} },
	GetDropRates = { rate = 4, args = {
		{ t = "enum", values = DROP_RATE_KEYS },
	} },
}

local hits: { [Player]: { [string]: { number } } } = {}
local scores: { [Player]: number } = {}
local lastWarn: { [Player]: number } = {}
local flushQueued: { [Player]: boolean } = {}
local handlers: { [string]: (Player, ...any) -> ...any } = {}

local function finite(x: number): boolean
	return x == x and x ~= math.huge and x ~= -math.huge
end

local function validString(s: string, maxBytes: number, pattern: string): boolean
	return #s <= maxBytes and utf8.len(s) ~= nil and string.match(s, pattern) ~= nil
end

-- Payload arrays: 1..n string ids, n <= 32, no gaps, no nested tables (payload depth <= 2).
local function checkStringArray(t: any): string?
	local n = 0
	for _, v in t do
		n += 1
		if n > MAX_ARRAY or typeof(v) ~= "string" or not validString(v, MAX_STRING, PAYLOAD_STRING) then
			return "payload array"
		end
	end
	for i = 1, n do
		if t[i] == nil then
			return "payload array"
		end
	end
	return nil
end

local function checkPayload(p: any): string?
	if typeof(p) ~= "table" then
		return "payload type"
	end
	local n = 0
	for k, v in p do
		n += 1
		if n > MAX_PAYLOAD_KEYS then
			return "payload size"
		end
		if type(k) ~= "string" or #k > 32 or string.match(k, PAYLOAD_KEY) == nil then
			return "payload key"
		end
		local tv = typeof(v)
		if tv == "number" then
			if not finite(v) or math.abs(v) > MAX_PAYLOAD_NUMBER then
				return "payload number"
			end
		elseif tv == "string" then
			if not validString(v, MAX_STRING, PAYLOAD_STRING) then
				return "payload string"
			end
		elseif tv == "table" then
			local why = checkStringArray(v)
			if why then
				return why
			end
		elseif tv ~= "boolean" then
			return "payload value"
		end
	end
	return nil
end

local function checkArg(spec: Spec, v: any): string?
	if v == nil then
		return if spec.optional then nil else "missing"
	end
	local t = spec.t
	if t == "number" then
		if typeof(v) ~= "number" or not finite(v) then
			return "not a finite number"
		end
		if v < (spec.min or -math.huge) or v > (spec.max or math.huge) then
			return "out of range"
		end
	elseif t == "string" then
		if typeof(v) ~= "string" or not validString(v, spec.max or MAX_STRING, spec.pattern or ID) then
			return "bad string"
		end
	elseif t == "enum" then
		local values = spec.values
		if typeof(v) ~= "string" or #v > 32 or not values or values[v] ~= true then
			return "not allowed"
		end
	elseif t == "timing" then
		if typeof(v) == "string" then
			if not TIMINGS[v] then
				return "bad timing"
			end
		elseif typeof(v) ~= "number" or not finite(v) or math.abs(v) > MAX_TIMING_OFFSET then
			return "bad timing"
		end
	elseif t == "payload" then
		return checkPayload(v)
	end
	return nil
end

-- Sliding window: keep the call times of the last WINDOW seconds; refuse when `limit` are already in it.
local function allow(player: Player, name: string, limit: number): boolean
	local per = hits[player]
	if not per then
		per = {}
		hits[player] = per
	end
	local q = per[name]
	if not q then
		q = {}
		per[name] = q
	end
	local now = os.clock()
	while q[1] and now - q[1] >= WINDOW do
		table.remove(q, 1)
	end
	if #q >= limit then
		return false
	end
	table.insert(q, now)
	return true
end

local function flushScore(player: Player)
	flushQueued[player] = nil
	local s = scores[player]
	if s and player.Parent == Players then
		player:SetAttribute("ShadowScore", s)
	end
end

-- Steps 1-3 for one call. args = table.pack(...) of the remote's arguments (player excluded). Counts toward the
-- player's rate limit for that remote.
function RemoteValidator.Validate(player: Player, remoteName: string, args: { any }): (boolean, string?)
	local schema = SCHEMAS[remoteName]
	if not schema then
		return false, "no schema"
	end
	if not allow(player, remoteName, schema.rate) then
		return false, "rate limit"
	end
	local n = (args :: any).n or #args
	if n > #schema.args then
		return false, "too many args"
	end
	for i, spec in schema.args do
		local why = checkArg(spec, args[i])
		if why then
			return false, `arg {i}: {why}`
		end
	end
	return true, nil
end

-- Shadow score: count silently, warn at most once per player per WARN_INTERVAL, never kick (V1 logs only).
function RemoteValidator.Reject(player: Player, remoteName: string, reason: string?)
	if player.Parent ~= Players then
		return
	end
	local s = (scores[player] or 0) + 1
	scores[player] = s
	if not flushQueued[player] then
		flushQueued[player] = true
		task.delay(SCORE_FLUSH_SECONDS, flushScore, player)
	end
	local now = os.clock()
	if now - (lastWarn[player] or -math.huge) >= WARN_INTERVAL then
		lastWarn[player] = now
		warn(string.format("[RemoteValidator] %s (%d) %s rejected: %s (ShadowScore %d)", player.Name, player.UserId,
			remoteName, string.sub(tostring(reason), 1, 80), s))
	end
end

-- RemoteEvent / UnreliableRemoteEvent: validate, then handler(player, ...) inside pcall. One handler per remote.
function RemoteValidator.Bind(remoteName: string, handler: (Player, ...any) -> ())
	assert(SCHEMAS[remoteName], "[RemoteValidator] no schema for " .. remoteName)
	local remote = Remotes.Get(remoteName)
	assert(remote:IsA("RemoteEvent") or remote:IsA("UnreliableRemoteEvent"), remoteName .. " is not a RemoteEvent")
	local rebinding = handlers[remoteName] ~= nil
	handlers[remoteName] = handler
	if rebinding then
		warn("[RemoteValidator] " .. remoteName .. " bound twice; the newest handler wins")
		return
	end
	remote.OnServerEvent:Connect(function(player: Player, ...: any)
		if player.Parent ~= Players then
			return
		end
		local args = table.pack(...)
		local ok, why = RemoteValidator.Validate(player, remoteName, args)
		if not ok then
			RemoteValidator.Reject(player, remoteName, why)
			return
		end
		local success, err = pcall(handlers[remoteName], player, table.unpack(args, 1, args.n))
		if not success then
			warn(`[RemoteValidator] {remoteName} handler error: {err}`)
		end
	end)
end

-- RemoteFunction: returns nil to the caller on a reject or a handler error.
function RemoteValidator.BindFunction(remoteName: string, handler: (Player, ...any) -> any)
	assert(SCHEMAS[remoteName], "[RemoteValidator] no schema for " .. remoteName)
	local remote = Remotes.Get(remoteName)
	assert(remote:IsA("RemoteFunction"), remoteName .. " is not a RemoteFunction")
	handlers[remoteName] = handler
	remote.OnServerInvoke = function(player: Player, ...: any): any
		if player.Parent ~= Players then
			return nil
		end
		local args = table.pack(...)
		local ok, why = RemoteValidator.Validate(player, remoteName, args)
		if not ok then
			RemoteValidator.Reject(player, remoteName, why)
			return nil
		end
		local success, result = pcall(handlers[remoteName], player, table.unpack(args, 1, args.n))
		if not success then
			warn(`[RemoteValidator] {remoteName} handler error: {result}`)
			return nil
		end
		return result
	end
end

function RemoteValidator.Init(_ctx: any)
	Players.PlayerRemoving:Connect(function(player: Player)
		hits[player] = nil
		scores[player] = nil
		lastWarn[player] = nil
		flushQueued[player] = nil
	end)
end

return RemoteValidator
