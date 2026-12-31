--!strict
-- TunnelRules: the training flight's rules as plain numbers (2026-12-22, docs/superpowers/specs/2026-12-22-wind-tunnel-training-design.md):
-- what the wind brings next, and what a coin, a storm cloud, an answer of the server and letting go do to the run. No services
-- and no instances: `python tools/luau_gate.py tunnel_test` runs it alone. Flight/WindTunnel draws it, TrainingClient sends its flaps.
-- Places are studs across the lane from its middle (X right, Y up), times are seconds.
--   A caught coin is one of the server's flaps (HubAction "Flap"): it waits in Queue until its turn, so nothing caught is lost
--   however fast it was caught, and the server's own clock is never asked for more than it pays.
--   Owner, 2026-12-23: "rework it aswell so its easier to afk / do it mindlessly": who does not steer follows the coins by himself
--   (Idle), in an easier wind and past no storm cloud, and three coins make a flap. Only left and right are steered.
--   Owner, 2026-12-26: he always goes where the pointer is, as soon as it moves at all, and any finger on the glass steers him (Steer);
--   nobody's hand any more, he drifts back to the coins (Goal).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Config = ReplicatedStorage:WaitForChild("Config")
local ShopConfig = require(Config:WaitForChild("ShopConfig") :: ModuleScript) :: any
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig") :: ModuleScript) :: any

export type Item = { T: number, X: number, Y: number } -- T = seconds after its phrase began, when it passes the player
export type Phrase = { Seconds: number, Coins: { Item }, Storms: { Item } }
export type Run = {
	Gear: number, -- 1 .. #WIND
	Queue: number, -- flaps caught and not sent yet
	Part: number, -- thirds of the next one
	Sent: number, -- sent and not answered yet
	Gauge: number, -- flaps in the bar as the server last counted them
	Idle: boolean, -- nobody steers: he flies by himself
	Calm: boolean, -- one of his first visits: no storm clouds
	Rng: Random,
	X: number,
	Y: number,
	Shape: number,
	TouchAt: number,
	DueAt: number,
	Own: number, -- 0 .. 1: how far he has drifted from the hand's place (Rest) to his own line
	Rest: number,
}
export type Hand = {
	X: number, -- where it wants him, studs from the middle
	Pointer: boolean, -- he is where the pointer is
	MouseX: number?,
	MouseY: number?,
	Fingers: { [any]: { X: number, Free: boolean } }, -- all on the glass; Free = it steers
	Drag: number, -- pixels they have gone since the last frame
}
-- one frame of it: the keys and the stick (-1 .. 1), the pointer (nil = none here), the screen, the setting Steering Speed, where he is
export type Input = { Push: number, MouseX: number?, MouseY: number?, Width: number, Height: number, Speed: number, X: number, Dt: number }
export type Gate = { Stat: string, Level: number, Cost: number, State: string }
export type Order = { Stat: string, Level: number, Cost: number, At: number } -- a level the server was asked for (At = os.clock())

local Rules = {}

Rules.WIND = { 62, 76, 90, 104, 118, 132 } -- studs a second, one for each gear: slow enough that the next line is read long before it is there
Rules.EASY = 0.75 -- of it while he flies by himself
Rules.REACH = 22 -- how far to each side the player flies: with a gate's rim it is the whole picture (Flight/WindTunnel lookOf)
Rules.RISE = 4.5 -- how far the lines climb and sink; his height follows them
Rules.LANE = 17 -- from one gate's middle to the next one's

local STEP = 1 / ShopConfig.Training.FlapRate
local CAP = 12 -- flaps that can wait: four seconds of the server's pace
local KEEP = ShopConfig.Training.ComboGap - STEP - 0.65 -- how long the last one waits when no coin comes for a while
local THIRDS = 3 -- coins to a flap while he flies by himself: about one a second, 2.7 x standing still, where steering pays 6 x
local IDLE = 1.5 -- seconds without a hand on it
local REST = 5 -- a pointer that lies still is obeyed longer: it still shows a place
local DRIFT = 1.6 -- seconds from the hand's place to his own line
local KEYS = 56 -- studs a second the keys and the stick steer him
local DRAG = 110 -- studs he moves while a finger goes over the whole height of the screen
local SLIP = 10 -- pixels a finger that began on a button goes until it steers: a press is no steering
local OVER = 1.16 -- he flies where the pointer is: his reach is 86 % of the picture's width
local FLICK = 200 -- studs a second at most to a pointer that is somewhere else
local CLEAR = 11 -- studs between a line and a storm cloud beside it: who follows the coins is never hit
local STRIKE = 5 -- a storm cloud hits a little narrower than it looks
local TOLD = 4 -- studs a second: slower than that a hand rests
local TAU = 2 * math.pi

-- calm = one of his first two visits
function Rules.New(calm: boolean, seed: number): Run
	return { Gear = 1, Queue = 0, Part = 0, Sent = 0, Gauge = 0, Idle = true, Calm = calm, Rng = Random.new(seed), X = 0, Y = 0, Shape = 0, TouchAt = -math.huge, DueAt = 0, Own = 1, Rest = 0 }
end

function Rules.Wind(run: Run): number
	return Rules.WIND[run.Gear] * (if run.Idle then Rules.EASY else 1)
end

-- the lines: where coin i of n hangs, from the first one at x toward the emptier side (`dir`), a = how far it may swing that way; and
-- how high, -1 .. 1
type Shape = (i: number, n: number, x: number, dir: number, a: number) -> (number, number?)
local SHAPES: { Shape } = {
	function(i, n, x, dir, a) -- straight across
		return x + dir * a * i / (n - 1), nil
	end,
	function(i, n, x, dir, a) -- an S from one edge to the other
		return x + dir * a * (1 - math.cos(math.pi * i / (n - 1))) / 2, nil
	end,
	function(i, n, x, dir, a) -- a bow over a hill: out and back
		local u = math.sin(math.pi * i / (n - 1))
		return x + dir * math.min(a, 17) * u, u
	end,
	function(i, n, x, dir, a) -- a turn like a corkscrew's
		local t = TAU * i / (n - 1)
		return x + dir * 8.5 * (1 - math.cos(t)), math.sin(t)
	end,
	function(i, _, x, dir, a) -- a zigzag: three across, three back
		local k = i / 3 % 2
		return x + dir * math.min(a, 18) * (if k <= 1 then k else 2 - k), nil
	end,
}

local function bound(x: number, most: number): number
	return math.clamp(x, -most, most)
end

local function near(a: Item, b: Item, seconds: number, studs: number): boolean
	return math.abs(a.T - b.T) <= seconds and math.abs(a.X - b.X) < studs
end

-- what comes next: one line of coins and, for who steers, the storm clouds beside it
function Rules.Next(run: Run): Phrase
	local rng = run.Rng
	local shape = rng:NextInteger(1, #SHAPES - 1)
	run.Shape = if shape >= run.Shape and run.Shape > 0 then shape + 1 else shape -- never the same one twice in a row
	local n, gap = rng:NextInteger(8, 10), rng:NextNumber(0.26, 0.3)
	local x, y = bound(run.X + rng:NextNumber(-6, 6), Rules.REACH), run.Y
	local dir = if math.abs(x) < 4 then (if rng:NextNumber() < 0.5 then -1 else 1) elseif x > 0 then -1 else 1
	local a, climb = math.min((Rules.REACH + math.abs(x)) * rng:NextNumber(0.82, 1), 38), rng:NextNumber(-1, 1) * Rules.RISE
	local coins: { Item } = {}
	for i = 0, n - 1 do
		local fx, fy = SHAPES[run.Shape](i, n, x, dir, a)
		table.insert(coins, { T = i * gap, X = bound(fx, Rules.REACH), Y = if fy then fy * Rules.RISE else y + (climb - y) * i / (n - 1) })
	end
	run.X, run.Y = coins[n].X, coins[n].Y

	local storms: { Item } = {}
	local most = if run.Calm or run.Idle then 0 elseif run.Gear < 5 then rng:NextInteger(0, 1) else rng:NextInteger(1, 2)
	for _ = 1, most do
		for _ = 1, 10 do -- a free place beside the line; if there is none, one storm cloud fewer comes
			local f = coins[rng:NextInteger(1, n)]
			local c: Item = { T = f.T, X = f.X + rng:NextNumber(CLEAR, 18) * (if rng:NextNumber() < 0.5 then -1 else 1), Y = f.Y }
			local free = math.abs(c.X) <= Rules.REACH
			for _, g in coins do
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
	return { Seconds = n * gap + rng:NextNumber(0.32, 0.5), Coins = coins, Storms = storms }
end

function Rules.Catch(run: Run)
	run.Part += if run.Idle then 1 else THIRDS
	if run.Part >= THIRDS then
		run.Part -= THIRDS
		run.Queue = math.min(CAP, run.Queue + 1)
	end
end

-- how many flaps the bar holds: the server's, what is on its way to it, and the thirds
function Rules.Filled(run: Run): number
	return run.Gauge + run.Sent + run.Queue + run.Part / THIRDS
end

-- a storm cloud: the wind drops a gear. "never the coins he has" (2026-12-23)
function Rules.Hit(run: Run)
	run.Gear = math.max(1, run.Gear - 1)
end

-- the player steers; rest = seconds until he flies by himself again
function Rules.Touch(run: Run, now: number, rest: number?)
	run.TouchAt, run.Idle = now + (rest or IDLE) - IDLE, false
end

function Rules.Hand(): Hand
	return { X = 0, Pointer = false, Fingers = {}, Drag = 0 }
end

-- a finger comes down at x or moves there: each one steers by its own way, wherever it lies. taken = a button has it, and one that lay
-- there before the visit may hold one too
function Rules.Finger(h: Hand, finger: any, x: number, down: boolean, taken: boolean?)
	local f = h.Fingers[finger]
	if down or not f then
		h.Fingers[finger] = { X = x, Free = down and not taken }
	elseif f.Free or math.abs(x - f.X) > SLIP then
		h.Drag += x - f.X
		f.X, f.Free = x, true
	end
end

-- every frame: where he is steered to, from where he is. Whatever moved last has him, at once
function Rules.Steer(h: Hand, run: Run, now: number, i: Input)
	local x, held, moved = if run.Idle then i.X else h.X, false, false
	if i.MouseX then
		moved = h.MouseX ~= nil and (i.MouseX ~= h.MouseX or i.MouseY ~= h.MouseY)
		h.MouseX, h.MouseY = i.MouseX, i.MouseY
	end
	for _, f in h.Fingers do
		held = held or f.Free
	end
	if held or math.abs(i.Push) > 0.05 then
		h.Pointer = false
		x += i.Push * KEYS * i.Speed * i.Dt
		Rules.Touch(run, now)
	elseif moved then
		h.Pointer = true
		Rules.Touch(run, now, REST)
	end
	if h.Pointer and h.MouseX and not run.Idle then
		x += math.clamp((h.MouseX / i.Width - 0.5) * 2 * OVER * Rules.REACH - x, -FLICK * i.Dt, FLICK * i.Dt)
	end
	x += h.Drag / i.Height * DRAG * i.Speed
	h.X, h.Drag = math.clamp(x, -Rules.REACH, Rules.REACH), 0
end

-- where he flies to: to `hand`, or with none (nil) from its last place softly over to his own line
function Rules.Goal(run: Run, hand: number?, line: number, dt: number): number
	run.Own = if hand then 0 else math.min(1, run.Own + dt / DRIFT)
	run.Rest = hand or run.Rest
	return run.Rest + (line - run.Rest) * run.Own * run.Own * (3 - 2 * run.Own)
end

-- every frame: whether a flap goes to the server now. The pace holds over uneven frames; after a pause it starts afresh. dry = the
-- gates stand ahead, so no coin comes for a while: the last one waits, or the server ends the row (Lift) at every upgrade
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

-- the server's answer to a flap. A refusal ("Too fast": the network bunched two) puts it back in the queue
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

-- how far to each side coins are drawn to him, farther with bigger wings and with Aim Assist: pointing roughly the right way is enough
function Rules.Arm(sizeLevel: number, help: boolean?): number
	return 7.5 + 0.12 * sizeLevel + (if help then 1.5 else 0)
end
function Rules.Caught(dx: number, sizeLevel: number, help: boolean?): boolean
	return math.abs(dx) <= Rules.Arm(sizeLevel, help)
end
function Rules.Struck(dx: number): boolean
	return math.abs(dx) <= STRIKE
end

-- Aim Assist (owner, 2026-12-24: "help players do both the training and gameplay section"): how many studs beside his aim he flies.
-- hand = studs a second his aim moves: a part that works against it is left out. to = the line or the open gate he nearly points at: the
-- whole way there from 5 studs, less and less of it up to 13. storm = a storm cloud close ahead: a little to the side of it he is on, or,
-- right before it, to the one with more room
function Rules.Help(aim: number, hand: number, to: number?, storm: number?): number
	local function free(part: number): number
		return if math.abs(hand) > TOLD and hand * part < 0 then 0 else part
	end
	local pull, push = 0, 0
	if to then
		pull = free((to - aim) * math.clamp((13 - math.abs(to - aim)) / 8, 0, 1))
	end
	if storm then
		local d = aim - storm
		local side = if math.abs(d) < 1 then (if storm > 0 then -1 else 1) else math.sign(d)
		if math.abs(storm + side * STRIKE) > Rules.REACH then -- no way past it there
			side = -side
		end
		push = free(side * math.clamp(STRIKE + 2 - math.abs(d), 0, 4))
	end
	return push + (if pull * push < 0 then 0 else pull)
end

-- the gate (WorkshopConfig.Offers: one, his wings; three until 2026-12-29) for a player's Workshop levels, equipped wing tier and Wing Power: "open", "poor" (not enough Wing Power), "tier"
-- (waits for the next wing tier), "done" (every level bought), "asked" (one of `orders`, which wait for the server's answer: what they
-- cost is no longer there for another); and whether any of them opens
function Rules.Offer(levels: { [string]: number }, tier: number, power: number, orders: { Order }?): ({ Gate }, boolean)
	local gates, any, asked = {}, false, {}
	for _, o in orders or {} do
		if levels[o.Stat] < o.Level then
			asked[o.Stat] = true
			power -= o.Cost
		end
	end
	for _, stat in WorkshopConfig.Offers do
		local level = levels[stat]
		local cost = WorkshopConfig.WingsCost(levels, level + 1)
		local state = if asked[stat] then "asked" elseif level >= WorkshopConfig.MaxLevel then "done" elseif level >= WorkshopConfig.Cap(tier) then "tier" elseif power < cost then "poor" else "open"
		any = any or state == "open" or state == "asked"
		table.insert(gates, { Stat = stat, Level = level + 1, Cost = cost, State = state })
	end
	return gates, any
end

-- The road to the next section (2026-12-31, owner: "make more sense, be more streamline, and easy to understand"): what the bar at the foot of the
-- training shows. flies(tier, level) = how far a pair of wings goes with that level, starts[i] = where section i begins, tiers = how many pairs there are.
--   Goal   the first section he does not reach yet; nil = he reaches the last one
--   ToGo   the steps to it from where he is, one after the other: "gate" = a level of the training, "wings" = the next pair out of the Wing Shop. A level
--          while his wings allow one (WorkshopConfig.Cap), else the next pair. Without a goal: the levels that are left
--   Done   the levels of these wings that already belong to this road: without them he would not even reach the section he reaches now
export type Road = { Goal: number?, ToGo: { string }, Done: number }
function Rules.Road(tier: number, level: number, flies: (number, number) -> number, starts: { number }, tiers: number): Road
	local function reached(far: number): number
		local n = 1
		for i, s in starts do
			if far >= s then
				n = i
			end
		end
		return n
	end
	local here = reached(flies(tier, level))
	local goal: number? = if here < #starts then here + 1 else nil
	local steps: { string } = {}
	local t, l = tier, level
	while true do
		if goal and flies(t, l) >= starts[goal] then
			break
		elseif l < WorkshopConfig.Cap(t) then
			l += 1
			table.insert(steps, "gate")
		elseif goal and t < tiers then
			t += 1
			table.insert(steps, "wings")
		else
			break
		end
	end
	local done = 0
	while done < level and reached(flies(tier, level - done - 1)) == here do
		done += 1
	end
	return { Goal = goal, ToGo = steps, Done = done }
end

-- how far all three have come. Its next level is a film, every other one a popup (owner, 2026-12-24: "only cutscenes for when all 3 are
-- upgraded by 1 level")
function Rules.Lowest(levels: { [string]: number }): number
	local low = math.huge
	for _, stat in WorkshopConfig.Stats do
		low = math.min(low, levels[stat])
	end
	return low
end

-- the gates stand side by side round the middle of the lane, and there is no way past them: which one a player at x flies through, and the
-- middle of the i-th
function Rules.GateX(i: number): number
	return Rules.LANE * (i - (#WorkshopConfig.Offers + 1) / 2)
end
function Rules.Gate(x: number): number
	return math.clamp(math.floor(x / Rules.LANE + (#WorkshopConfig.Offers + 1) / 2 + 0.5), 1, #WorkshopConfig.Offers)
end

-- the one he takes by himself: the cheapest that is open
function Rules.Pick(gates: { Gate }): number
	local best, cost = math.ceil(#gates / 2), math.huge
	for i, g in gates do
		if g.State == "open" and g.Cost < cost then
			best, cost = i, g.Cost
		end
	end
	return best
end

return Rules
