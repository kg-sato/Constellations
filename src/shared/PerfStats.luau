--!strict
-- PerfStats (FROZEN CONTRACT, Wave 0): per-frame SCRIPT CPU for the client <= 2 ms / server < 5 ms gates.
-- tools/perf_probe.luau only measures whole-frame dt; this sums the time of every per-frame callback that game code
-- wraps with PerfStats.Wrap (RenderStepped / Heartbeat / BindToRenderStep / PreSimulation handlers).
-- Start() (called once by each bootstrap) closes a "frame" on every PostSimulation and publishes the rolling window
-- once a second as attributes, so an execute_luau probe (separate plugin VM) can read them:
--   client: Players.LocalPlayer attributes  PerfClientAvgMs, PerfClientP95Ms, PerfClientMaxMs, PerfClientTop
--   server: workspace attributes            PerfServerAvgMs, PerfServerP95Ms, PerfServerMaxMs, PerfServerTop
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local PerfStats = {}

local WINDOW = 300 -- frames (~5 s at 60 fps)
local frameAcc = 0
local nameAcc: { [string]: number } = {}
local frames: { number } = {}
local nameTotals: { [string]: number } = {}
local started = false

-- Wrap a per-frame callback: time spent inside it counts toward the current frame.
function PerfStats.Wrap(name: string, fn: (...any) -> ()): (...any) -> ()
	return function(...)
		local t0 = os.clock()
		fn(...)
		local dt = os.clock() - t0
		frameAcc += dt
		nameAcc[name] = (nameAcc[name] or 0) + dt
	end
end

-- Manual timing for code blocks: local t = PerfStats.Begin() ... PerfStats.End("Name", t)
function PerfStats.Begin(): number
	return os.clock()
end

function PerfStats.End(name: string, t0: number)
	local dt = os.clock() - t0
	frameAcc += dt
	nameAcc[name] = (nameAcc[name] or 0) + dt
end

export type Report = { avgMs: number, p95Ms: number, maxMs: number, frames: number, top: string }

function PerfStats.Report(): Report
	local n = #frames
	if n == 0 then
		return { avgMs = 0, p95Ms = 0, maxMs = 0, frames = 0, top = "" }
	end
	local sorted = table.clone(frames)
	table.sort(sorted)
	local sum = 0
	for _, v in sorted do
		sum += v
	end
	local names = {}
	for k, v in nameTotals do
		table.insert(names, { k, v / n * 1000 })
	end
	table.sort(names, function(a, b)
		return a[2] > b[2]
	end)
	local top = {}
	for i = 1, math.min(5, #names) do
		table.insert(top, string.format("%s=%.3f", names[i][1], names[i][2]))
	end
	return {
		avgMs = sum / n * 1000,
		p95Ms = sorted[math.max(1, math.floor(n * 0.95))] * 1000,
		maxMs = sorted[n] * 1000,
		frames = n,
		top = table.concat(top, " "),
	}
end

function PerfStats.Reset()
	table.clear(frames)
	table.clear(nameTotals)
	frameAcc = 0
	table.clear(nameAcc)
end

function PerfStats.Start()
	if started then
		return
	end
	started = true
	local isServer = RunService:IsServer()
	local prefix = if isServer then "PerfServer" else "PerfClient"
	local nameFrames: { { [string]: number } } = {}
	RunService.PostSimulation:Connect(function()
		table.insert(frames, frameAcc)
		local snap = table.clone(nameAcc)
		table.insert(nameFrames, snap)
		for k, v in snap do
			nameTotals[k] = (nameTotals[k] or 0) + v
		end
		if #frames > WINDOW then
			table.remove(frames, 1)
			local old = table.remove(nameFrames, 1)
			if old then
				for k, v in old do
					nameTotals[k] = (nameTotals[k] or 0) - v
				end
			end
		end
		frameAcc = 0
		table.clear(nameAcc)
	end)
	task.spawn(function()
		while true do
			task.wait(1)
			local r = PerfStats.Report()
			local target: Instance? = if isServer then workspace else Players.LocalPlayer
			if target then
				target:SetAttribute(prefix .. "AvgMs", math.floor(r.avgMs * 1000) / 1000)
				target:SetAttribute(prefix .. "P95Ms", math.floor(r.p95Ms * 1000) / 1000)
				target:SetAttribute(prefix .. "MaxMs", math.floor(r.maxMs * 1000) / 1000)
				target:SetAttribute(prefix .. "Top", r.top)
			end
		end
	end)
end

return PerfStats
