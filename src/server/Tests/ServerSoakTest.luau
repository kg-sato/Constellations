--!strict
-- ServerSoakTest (S6, Wave 3): 2-player server soak, Studio only. ServerBootstrap calls Run(ctx) when
-- StudioTestService:GetTestArgs() == "Soak". Start it from the coordinator (Edit datamodel, plugin context):
--   StudioTestService:ExecuteMultiplayerTestAsync(2, "Soak")   -- yields until EndTest, returns the JSON report
-- Steps: wait for 2 players with DataLoaded; flight 1 for both (on the LaunchPad, AutoTest "1:Perfect", wait for
-- RunsCompleted + 1 and ActiveState "Hub", rewards > 0); hub actions through HubServer.RunAction (ClaimDaily,
-- PlaceBest, SetPedestals slot 1, CollectAll after 5 s); a salute exchange both ways inside the
-- window (both buffed); 2 more flights each, both players in parallel; then ShadowScore, ScriptContext errors,
-- PerfServer* attributes and AnalyticsManager.Stats. Ends with StudioTestService:EndTest(json) (also printed with the
-- prefix "[SoakTest] "). Every wait has a timeout and a watchdog ends the test before 5 minutes.
-- Result: "PASS" (all checks), "PARTIAL" (no failures, but some steps skipped because a module/API is missing),
-- "FAIL" (see Failures).
local HttpService = game:GetService("HttpService")
local LogService = game:GetService("LogService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ScriptContext = game:GetService("ScriptContext")

local DEADLINE = 280 -- s from Run(): everything stops and the report is sent (watchdog at DEADLINE + 10)
local FLIGHT_TIMEOUT = 80 -- a round with its fall, fight, pick and reveal, the films at double speed
local WAY_HOME = 9 -- s after a round in which the client still plays the greeting and the way to his pens
local AUTOTEST = "1:Perfect"
local EXTRA_FLIGHTS = 2
local SERVER_P95_BUDGET = 5.0 -- ms per frame (CONTRACTS 3)
local OK_FAIL_REASONS = { -- refusals that are correct game behaviour in a reused Studio profile
	["Daily reward not ready yet"] = true,
	["Your pet bag is full"] = true,
}

local SoakTest = {}

local function num(v: any): number
	return if type(v) == "number" then v else 0
end

local function stateOf(p: Player): string
	return tostring(p:GetAttribute("ActiveState") or "Hub")
end

-- Copies the scalar fields of a handler's info table (enough for the report, always JSON-safe).
local function scalars(info: any): any
	if type(info) ~= "table" then
		return if info == nil then nil else tostring(info)
	end
	local out = {}
	for k, v in info do
		local t = type(v)
		if type(k) == "string" and (t == "string" or t == "number" or t == "boolean") then
			out[k] = v
		elseif type(k) == "string" and t == "table" then
			out[k] = "#" .. #v
		end
	end
	return out
end

function SoakTest.Run(ctx: any)
	local t0 = os.clock()
	local sts = game:GetService("StudioTestService") :: any
	local report: { [string]: any } = {
		Result = "FAIL",
		Flights = {},
		Hub = {},
		Salute = {},
		ShadowScore = {},
		Errors = 0,
		ErrorSamples = {},
		Warnings = 0,
		WarningSamples = {},
		Failures = {},
		Skipped = {},
	}
	local failures: { string } = report.Failures
	local skipped: { string } = report.Skipped
	local finished = false
	local conns: { RBXScriptConnection } = {}

	local function left(): number
		return DEADLINE - (os.clock() - t0)
	end

	-- Polls cond every 0.25 s until it is true, the timeout passes or the global deadline is reached.
	local function waitFor(cond: () -> boolean, timeout: number): boolean
		local stopAt = os.clock() + math.max(0, math.min(timeout, left()))
		while not cond() do
			if os.clock() >= stopAt or finished then
				return cond()
			end
			task.wait(0.25)
		end
		return true
	end

	table.insert(conns, ScriptContext.Error:Connect(function(message: string, trace: string)
		report.Errors += 1
		if #report.ErrorSamples < 6 then
			table.insert(report.ErrorSamples, string.sub(tostring(message) .. " | " .. tostring(trace), 1, 240))
		end
	end))
	table.insert(conns, LogService.MessageOut:Connect(function(message: string, kind: Enum.MessageType)
		if kind == Enum.MessageType.MessageWarning then
			report.Warnings += 1
			if #report.WarningSamples < 6 then
				table.insert(report.WarningSamples, string.sub(message, 1, 240))
			end
		end
	end))

	local function finish(why: string?)
		if finished then
			return
		end
		finished = true
		for _, c in conns do
			c:Disconnect()
		end
		if why then
			table.insert(failures, why)
		end
		for _, p in Players:GetPlayers() do
			report.ShadowScore[p.Name] = num(p:GetAttribute("ShadowScore"))
			p:SetAttribute("AutoTest", nil)
		end
		report.Perf = {
			AvgMs = workspace:GetAttribute("PerfServerAvgMs"),
			P95Ms = workspace:GetAttribute("PerfServerP95Ms"),
			MaxMs = workspace:GetAttribute("PerfServerMaxMs"),
			Top = workspace:GetAttribute("PerfServerTop"),
		}
		report.Modules = workspace:GetAttribute("ServerModules")
		local am = ctx.Get("AnalyticsManager")
		if am and type(am.Stats) == "function" then
			local ok, s = pcall(am.Stats)
			report.Analytics = if ok then s else tostring(s)
		end
		-- final checks
		if report.Errors > 0 then
			table.insert(failures, report.Errors .. " server script error(s)")
		end
		for name, score in report.ShadowScore do
			if score > 0 then
				table.insert(failures, name .. " ShadowScore " .. score .. " (a real remote was rejected)")
			end
		end
		local p95 = tonumber(report.Perf.P95Ms)
		if p95 and p95 >= SERVER_P95_BUDGET then
			table.insert(failures, string.format("server p95 %.2f ms >= %.1f ms", p95, SERVER_P95_BUDGET))
		end
		report.Seconds = math.floor((os.clock() - t0) * 10) / 10
		report.Result = if #failures > 0 then "FAIL" elseif #skipped > 0 then "PARTIAL" else "PASS"
		local okJson, json = pcall(HttpService.JSONEncode, HttpService, report)
		local out = if okJson then json else ('{"Result":"FAIL","Failures":["report encode: ' .. tostring(json) .. '"]}')
		print("[SoakTest] " .. out)
		pcall(function()
			sts:EndTest(out)
		end)
	end

	task.delay(DEADLINE + 10, function()
		finish("watchdog: soak still running after " .. (DEADLINE + 10) .. " s")
	end)

	-- world positions
	local config = ReplicatedStorage:WaitForChild("Config", 10)
	local worldMS = config and config:WaitForChild("WorldConfig", 10)
	if not (worldMS and worldMS:IsA("ModuleScript")) then
		finish("Config.WorldConfig missing")
		return
	end
	local WorldConfig = require(worldMS :: ModuleScript) :: any
	local hubDef = WorldConfig.Hub
	local pad: Vector3 = hubDef.LaunchPad
	local meet = hubDef.Spawn.Position + Vector3.new(0, 3, 8)

	local function teleport(p: Player, pos: Vector3): boolean
		local char = p.Character
		if not char or not char:FindFirstChild("HumanoidRootPart") then
			return false
		end
		char:PivotTo(CFrame.lookAt(pos, pos + Vector3.new(0, 0, -1)))
		return true
	end

	-- 1. players + data
	if not waitFor(function(): boolean
		return #Players:GetPlayers() >= 2
	end, 60) then
		table.insert(failures, "only " .. #Players:GetPlayers() .. " player(s) joined within 60 s")
	end
	local players = Players:GetPlayers()
	table.sort(players, function(a: Player, b: Player): boolean
		return a.UserId < b.UserId
	end)
	report.Players = #players
	if #players == 0 then
		finish(nil)
		return
	end
	if not waitFor(function(): boolean
		for _, p in players do
			local char = p.Character
			if p:GetAttribute("DataLoaded") ~= true or not char or not char:FindFirstChild("HumanoidRootPart") then
				return false
			end
		end
		return true
	end, 30) then
		finish("DataLoaded / character not ready within 30 s")
		return
	end
	-- every client must have finished ClientBootstrap (it fires RequestSnapshot last; HubServer sets ClientReady) before
	-- the first AutoTest flight: a fixed 2 s wait let a slow-loading client miss its flights
	if not waitFor(function(): boolean
		for _, p in players do
			if p:GetAttribute("ClientReady") ~= true then
				return false
			end
		end
		return true
	end, 45) then
		local late = {}
		for _, p in players do
			if p:GetAttribute("ClientReady") ~= true then
				table.insert(late, p.Name)
			end
		end
		report.ClientNotReady = late
		finish("client never finished loading within 45 s: " .. table.concat(late, ", "))
		return
	end
	task.wait(1) -- FlightClient.Start runs in its own thread right after the bootstrap's last line
	local hub = ctx.Get("HubServer")
	local runAction = if hub and type(hub.RunAction) == "function" then hub.RunAction else nil
	if runAction then
		for _, p in players do
			pcall(runAction, p, "SetSettings", { FastCutscenes = true })
			pcall(runAction, p, "FrostSeen") -- the season's own film would play between two flights and hold him
		end
	end

	-- 2. flights
	local function flight(p: Player, n: number, side: number): { [string]: any }
		local r: { [string]: any } = { Player = p.Name, N = n, Ok = false }
		local started = os.clock()
		p:SetAttribute("AutoTest", nil)
		if not waitFor(function(): boolean
			return stateOf(p) == "Hub"
		end, 20) then
			r.Why = "not in Hub before launch: " .. stateOf(p)
			return r
		end
		if n > 1 then
			task.wait(WAY_HOME)
		end
		if not teleport(p, pad + Vector3.new(4 * side, 3, 0)) then
			r.Why = "no character"
			return r
		end
		task.wait(1)
		local runs0 = num(p:GetAttribute("RunsCompleted"))
		local asks0 = num(p:GetAttribute("LaunchRequests"))
		p:SetAttribute("LastLaunchReject", nil)
		p:SetAttribute("AutoTest", AUTOTEST)
		local done = waitFor(function(): boolean
			return num(p:GetAttribute("RunsCompleted")) > runs0 and stateOf(p) == "Hub"
		end, FLIGHT_TIMEOUT)
		p:SetAttribute("AutoTest", nil)
		r.Runs = num(p:GetAttribute("RunsCompleted")) - runs0
		r.Stardust = num(p:GetAttribute("LastRunStardust"))
		r.WingPower = num(p:GetAttribute("LastRunWingPower"))
		r.FinalS = num(p:GetAttribute("LastRunFinalS"))
		r.Zone = num(p:GetAttribute("LastRunZone"))
		r.Pickups = num(p:GetAttribute("LastRunPickups"))
		r.State = stateOf(p)
		r.Seconds = math.floor((os.clock() - started) * 10) / 10
		r.Ok = done and r.Runs >= 1 and r.Stardust > 0 and r.State == "Hub"
		if not r.Ok then
			r.Why = if r.Runs < 1
				then "no landing within " .. FLIGHT_TIMEOUT .. " s (client AutoTestState is client-only: read it with m1_poll in the Client datamodel)"
				elseif r.State ~= "Hub" then "landed but never returned to Hub"
				else "landing paid no Stardust"
			-- for a client that never launches: was its character still on the pad, and is its connection alive?
			local hrp = if p.Character then p.Character:FindFirstChild("HumanoidRootPart") else nil
			r.PadDist = if hrp and hrp:IsA("BasePart") then math.floor((hrp.Position - pad).Magnitude) else -1
			r.PingMs = math.floor(p:GetNetworkPing() * 1000)
			-- 0 = the client never sent a LaunchRequest; > 0 with a reason = the server refused it
			r.LaunchRequests = num(p:GetAttribute("LaunchRequests")) - asks0
			r.LastReject = p:GetAttribute("LastLaunchReject")
		end
		return r
	end

	-- Runs jobs at once and waits for all (bounded); a job that errors or times out reports Ok = false.
	local function parallel(jobs: { () -> { [string]: any } }): { { [string]: any } }
		local results: { { [string]: any } } = {}
		local pending = #jobs
		for i, job in jobs do
			task.spawn(function()
				local ok, res = pcall(job)
				results[i] = if ok then res else { Ok = false, Why = "error: " .. tostring(res) }
				pending -= 1
			end)
		end
		waitFor(function(): boolean
			return pending == 0
		end, FLIGHT_TIMEOUT + 30)
		for i = 1, #jobs do
			results[i] = results[i] or { Ok = false, Why = "timeout" }
		end
		return results
	end

	local function flightRound(n: number)
		local jobs: { () -> { [string]: any } } = {}
		for i, p in players do
			table.insert(jobs, function(): { [string]: any }
				return flight(p, n, if i % 2 == 1 then -1 else 1)
			end)
		end
		for _, r in parallel(jobs) do
			table.insert(report.Flights, r)
			if not r.Ok then
				table.insert(failures, "flight " .. n .. " " .. tostring(r.Player) .. ": " .. tostring(r.Why))
			end
		end
	end

	flightRound(1)

	-- 3. hub actions through the server API
	local pm = ctx.Get("ProfileManager")

	local function act(p: Player, action: string, payload: any, expectOk: boolean): boolean?
		local entry: { [string]: any } = { Player = p.Name, Action = action }
		table.insert(report.Hub, entry)
		if not runAction then
			entry.Skipped = "HubServer.RunAction missing"
			return nil
		end
		local okCall, ok, info = pcall(runAction, p, action, payload)
		entry.Ok = okCall and ok == true
		entry.Info = if okCall then scalars(info) else tostring(ok)
		local reason = if okCall and type(info) == "table" then info.reason else nil
		if expectOk and not entry.Ok and not (type(reason) == "string" and OK_FAIL_REASONS[reason]) then
			table.insert(failures, p.Name .. " " .. action .. " failed: " .. tostring(reason or entry.Info))
		end
		return entry.Ok
	end

	if not runAction then
		table.insert(skipped, "hub actions + salute: HubServer.RunAction missing (contract request S6 -> S1)")
	end
	for i, p in players do
		if left() < 30 then
			break
		end
		act(p, "ClaimDaily", nil, true)
		act(p, "PlaceBest", nil, true)
		local data = if pm and type(pm.GetData) == "function" then pm.GetData(p) else nil
		local uid = ""
		if data and type(data.OwnedPets) == "table" then
			local equipped = if type(data.EquippedPets) == "table" then data.EquippedPets[1] else nil
			for petUid in data.OwnedPets do
				if petUid ~= equipped then
					uid = petUid
					break
				end
			end
		end
		act(p, "SetPedestals", { Slot = 1, Uid = uid }, true)
		teleport(p, meet + Vector3.new(if i % 2 == 1 then -3 else 3, 0, 0))
	end
	if runAction then
		task.wait(5) -- pedestal income accrues (HubServer 1 Hz tick)
		for _, p in players do
			act(p, "CollectAll", nil, true)
		end
	end

	-- 4. salute exchange (A -> B, then B answers inside the window: both buffed)
	local salute = ctx.Get("SaluteServer")
	if #players >= 2 and runAction and left() > 20 then
		local a, b = players[1], players[2]
		teleport(a, meet + Vector3.new(-3, 0, 0))
		teleport(b, meet + Vector3.new(3, 0, 0))
		task.wait(0.6)
		local ok1 = act(a, "TriggerSalute", { Target = b.UserId }, true)
		task.wait(0.4)
		local ok2 = act(b, "TriggerSalute", { Target = a.UserId }, true)
		report.Salute.Sent = ok1
		report.Salute.Answered = ok2
		if salute and type(salute.IsBuffed) == "function" then
			local okA, buffA = pcall(salute.IsBuffed, a)
			local okB, buffB = pcall(salute.IsBuffed, b)
			report.Salute.BuffedA = okA and buffA == true
			report.Salute.BuffedB = okB and buffB == true
			if not (report.Salute.BuffedA and report.Salute.BuffedB) then
				table.insert(failures, "salute exchange did not buff both players")
			end
		else
			table.insert(skipped, "salute buff check: SaluteServer.IsBuffed missing")
		end
	elseif #players < 2 then
		table.insert(skipped, "salute: needs 2 players")
	end

	-- 5. other server APIs answer without errors (nil-safe: they may not be loaded yet)
	local api: { [string]: any } = {}
	local events = ctx.Get("EventServer")
	if events and type(events.LuckFor) == "function" then
		local ok, luck, mult = pcall(events.LuckFor, players[1], 1)
		api.EventLuckFor = if ok then { Luck = luck, StardustMult = mult } else "error: " .. tostring(luck)
		if not ok then
			table.insert(failures, "EventServer.LuckFor errored")
		end
	else
		table.insert(skipped, "EventServer.LuckFor missing")
	end
	local money = ctx.Get("MonetizationServer")
	if money and type(money.HasPass) == "function" then
		local ok, has = pcall(money.HasPass, players[1], "VIP")
		api.HasVIP = if ok then has else "error: " .. tostring(has)
		if not ok then
			table.insert(failures, "MonetizationServer.HasPass errored")
		end
	else
		table.insert(skipped, "MonetizationServer.HasPass missing")
	end
	report.Api = api

	-- 6. two more flights, both players in parallel
	for n = 2, EXTRA_FLIGHTS + 1 do
		if left() < FLIGHT_TIMEOUT * 0.5 then
			table.insert(failures, "out of time before flight " .. n)
			break
		end
		flightRound(n)
	end

	finish(nil)
end

return SoakTest
