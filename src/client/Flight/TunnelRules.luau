--!strict
-- TunnelRules: the Wind Tunnel's rules as plain numbers (2026-12-22, docs/superpowers/specs/2026-12-22-wind-tunnel-training-design.md):
-- what the wind brings next, and what a feather, a storm cloud, an answer of the server and a pause do to the run. No services
-- and no instances, so tools/gates/tunnel_test.luau runs it alone. Flight/WindTunnel draws it, TrainingClient sends its feathers.
-- Places are studs across the tunnel from its middle (X right, Y up), times are seconds.
--   A caught feather is one of the server's flaps (HubAction "Flap"): it waits in Queue until its turn, so nothing caught is lost
--   however fast it was caught, and the server's own clock is never asked for more than it pays.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Config = ReplicatedStorage:WaitForChild("Config")
local ShopConfig = require(Config:WaitForChild("ShopConfig") :: ModuleScript) :: any
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig") :: ModuleScript) :: any

export type Item = { T: number, X: number, Y: number } -- T = seconds after its phrase began, when it passes the player
export type Phrase = { Seconds: number, Feathers: { Item }, Storms: { Item } }
export type Run = {
	Gear: number, -- 1 .. #WIND
	Queue: number, -- feathers caught and not sent yet
	Sent: number, -- sent and not answered yet
	Gauge: number, -- feathers in the bar as the server last counted them
	Idle: boolean, -- nobody has steered for a while: the wind calms
	First: boolean,
	Count: number, -- phrases so far
	Rng: Random,
	X: number,
	Y: number,
	Shape: number,
	TouchAt: number,
	DueAt: number,
}
export type Gate = { Stat: string, Level: number, Cost: number, State: string }

local Rules = {}

Rules.WIND = { 95, 118, 141, 164, 187, 210 } -- studs a second, one for each gear
Rules.REACH = 17 -- how far to each side the player flies
Rules.RISE = 11 -- how far up and down

local STEP = 1 / ShopConfig.Training.FlapRate
local CAP = 12 -- feathers that can wait: four seconds of the server's pace
local KEEP = ShopConfig.Training.ComboGap - STEP - 0.65 -- how long the last one waits when no feather comes for a while
local SCATTER = 3 -- of them a storm cloud blows away
local IDLE = 8
local CALM = 9 -- phrases without a storm cloud on a first visit: each lasts at least 2.4 s, so more than its first 20 s
local CLEAR = 8 -- studs between a string and a storm cloud beside it: who follows the feathers is never hit
local TAU = 2 * math.pi

function Rules.New(first: boolean, seed: number): Run
	return { Gear = 1, Queue = 0, Sent = 0, Gauge = 0, Idle = false, First = first, Count = 0, Rng = Random.new(seed), X = 0, Y = 0, Shape = 0, TouchAt = 0, DueAt = 0 }
end

-- the strings: where feather i of n hangs, from the first one at (x, y) toward the emptier side (`dir`), w = how wide it swings
type Shape = (i: number, n: number, x: number, y: number, dir: number, w: number) -> (number, number)
local SHAPES: { Shape } = {
	function(i, n, x, y, dir, w) -- a line across, sinking or climbing
		local u = i / (n - 1)
		return x + dir * 20 * w * u, y + (if y > 0 then -9 else 9) * w * u
	end,
	function(i, n, x, y, dir, w) -- a wave
		local u = i / (n - 1)
		return x + dir * 22 * w * u, y + 5.5 * w * math.sin(TAU * u)
	end,
	function(i, n, x, y, dir, w) -- a turn and a bit of a spiral that tightens
		local u = i / (n - 1)
		local r, a = 6.6 * w * (1 - 0.3 * u), TAU * 1.1 * u
		local cy = math.clamp(y, 6.6 * w - Rules.RISE, Rules.RISE - 6.6 * w)
		return x + dir * (6.6 * w - r * math.cos(a)), cy + r * math.sin(a)
	end,
	function(i, n, x, y, dir, w) -- a zigzag: three across, three back
		local leg = i / 3
		local k = leg % 2
		return x + dir * 15 * w * (if k <= 1 then k else 2 - k), y + (if y > 0 then -10 else 10) * w * i / (n - 1)
	end,
}

local function bound(x: number, most: number): number
	return math.clamp(x, -most, most)
end

local function near(a: Item, b: Item, seconds: number, studs: number): boolean
	return math.abs(a.T - b.T) <= seconds and math.sqrt((a.X - b.X) ^ 2 + (a.Y - b.Y) ^ 2) < studs
end

-- what comes next: one string of feathers and the storm clouds beside it
function Rules.Next(run: Run): Phrase
	local rng = run.Rng
	run.Count += 1
	local shape = rng:NextInteger(1, #SHAPES - 1)
	run.Shape = if shape >= run.Shape and run.Shape > 0 then shape + 1 else shape -- never the same one twice in a row
	local n, gap = rng:NextInteger(8, 10), rng:NextNumber(0.26, 0.3)
	local w = 0.8 + 0.05 * run.Gear
	local x, y = bound(run.X + rng:NextNumber(-7, 7), 15), bound(run.Y + rng:NextNumber(-5, 5), 8)
	local dir = if math.abs(x) < 3 then (if rng:NextNumber() < 0.5 then -1 else 1) elseif x > 0 then -1 else 1
	local feathers: { Item } = {}
	for i = 0, n - 1 do
		local fx, fy = SHAPES[run.Shape](i, n, x, y, dir, w)
		table.insert(feathers, { T = i * gap, X = bound(fx, Rules.REACH), Y = bound(fy, Rules.RISE) })
	end
	run.X, run.Y = feathers[n].X, feathers[n].Y

	local storms: { Item } = {}
	local most = if run.First and run.Count <= CALM then 0 elseif run.Gear <= 2 then rng:NextInteger(0, 2) elseif run.Gear <= 4 then rng:NextInteger(1, 3) else rng:NextInteger(2, 4)
	for _ = 1, most do
		for _ = 1, 10 do -- a free place beside the string; if there is none, one storm cloud fewer comes
			local f = feathers[rng:NextInteger(1, n)]
			local a, d = rng:NextNumber(0, TAU), rng:NextNumber(CLEAR + 1, 15)
			local c: Item = { T = math.clamp(f.T + rng:NextNumber(-0.12, 0.12), 0, (n - 1) * gap), X = f.X + d * math.cos(a), Y = f.Y + d * math.sin(a) }
			local free = math.abs(c.X) <= Rules.REACH and math.abs(c.Y) <= Rules.RISE
			for _, g in feathers do
				free = free and not near(c, g, 0.5, CLEAR)
			end
			for _, s in storms do
				free = free and not near(c, s, 0.35, 13) -- they are 12 wide: two never stand in one another
			end
			if free then
				table.insert(storms, c)
				break
			end
		end
	end
	return { Seconds = n * gap + rng:NextNumber(0.32, 0.5), Feathers = feathers, Storms = storms }
end

function Rules.Catch(run: Run)
	run.Queue = math.min(CAP, run.Queue + 1)
end

-- a storm cloud: the last feathers fly off and the wind drops a gear. What is sent is paid and stays
function Rules.Hit(run: Run)
	run.Queue = math.max(0, run.Queue - SCATTER)
	run.Gear = math.max(1, run.Gear - 1)
end

-- the player steered
function Rules.Touch(run: Run, now: number)
	run.TouchAt, run.Idle = now, false
end

-- every frame: whether a feather goes to the server now. The pace holds over uneven frames; after a pause it starts afresh. dry = the
-- gates stand ahead, so none comes for a while: the last one waits, or the server ends the row (Lift) at every upgrade
function Rules.Due(run: Run, now: number, dry: boolean?): boolean
	run.Idle = now - run.TouchAt >= IDLE
	if run.Queue < 1 or now < run.DueAt then
		return false
	elseif dry and run.Queue == 1 and now < run.DueAt + KEEP and run.Gauge + run.Sent + 1 < ShopConfig.Training.GaugeFlaps then
		return false
	end
	run.DueAt = math.max(run.DueAt, now - 0.1) + STEP
	run.Queue -= 1
	run.Sent += 1
	return true
end

-- the server's answer to a feather. A refusal ("Too fast": the network bunched two) puts it back in the queue
function Rules.Answer(run: Run, ok: boolean, info: any)
	run.Sent = math.max(0, run.Sent - 1)
	if not ok then
		run.Queue = math.min(CAP, run.Queue + 1)
		return
	end
	run.Gauge = tonumber(info.Gauge) or 0
	if info.Mega then
		run.Gear = math.min(#Rules.WIND, run.Gear + 1)
	end
end

-- a feather is caught a little wider than it looks (and wider still with bigger wings), a storm cloud hits a little narrower
function Rules.Arm(sizeLevel: number): number
	return 4.7 + 0.12 * sizeLevel
end
function Rules.Caught(dx: number, dy: number, sizeLevel: number): boolean
	return math.sqrt(dx * dx + dy * dy) <= Rules.Arm(sizeLevel)
end
function Rules.Struck(dx: number, dy: number): boolean
	return math.sqrt(dx * dx + dy * dy) <= 4.1
end

-- the three gates for a player's Workshop levels, equipped wing tier and Wing Power: "open", "poor" (not enough Wing Power), "tier"
-- (waits for the next wing tier), "done" (every level bought); and whether any of them would open
function Rules.Offer(levels: { [string]: number }, tier: number, power: number): ({ Gate }, boolean)
	local gates, any = {}, false
	for _, stat in WorkshopConfig.Stats do
		local level = levels[stat]
		local cost = WorkshopConfig.Cost(stat, level + 1)
		local state = if level >= WorkshopConfig.MaxLevel then "done" elseif level >= WorkshopConfig.Cap(tier) then "tier" elseif power < cost then "poor" else "open"
		any = any or state == "open"
		table.insert(gates, { Stat = stat, Level = level + 1, Cost = cost, State = state })
	end
	return gates, any
end

-- the gate a player at x flies through: a third of the tunnel each, there is no way past them
function Rules.Gate(x: number): number
	return if x < -Rules.REACH / 2 then 1 elseif x > Rules.REACH / 2 then 3 else 2
end

return Rules
