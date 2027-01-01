--!strict
-- FlightAim (2026-12-24, owner: "aim assist to help players do both the training and gameplay section"): what the setting Aim
-- Assist does in flight. FlightClient gives it the stick every frame and flies with what comes back, so the help has the lag,
-- the top speed sideways and the server checks of the child's own hand. Nothing is drawn for it.
--   rings and pickups near his line   the stick that passes nearest to their middles and strays least from the hand; the farther a
--                                     push carries him (so at high speed), the more they count against it
--   a storm cloud dead ahead          round it, on the side nearest to where he is going
-- That help (Step) comes never without a hand on the stick, never for what the hand leads away from, never the other way than it points.
-- Once he lets go of the stick the wings hold a calm line (Fly): softly back to the middle and round every storm cloud. Better wings drift a little aside for
-- rings that are nearly on that line, more with every pair from the sixth on (Auto; owner, 2026-12-26: "as you increase in upgrades, it slowly because
-- autonomous"), but always well under what a child's hand has (2027-01-01: the rings are the run's luck, "encourage players trying to do well and go
-- through the hoops"): about 30 of 100 rings with the first five pairs, 50 with the last. For the same reason the rings of fast wings swing in all the
-- way only for a hand (Pull). Only the pilot of the Auto-Launch pass and the films take everything.
-- Steer puts the hand, its help and the calm line together: a hand wins at once.
-- No Roblox types in here: `python tools/luau_gate.py flight_aim` flies it without Studio.
local FlightAim = {}

FlightAim.LAG = 7 -- 1/s: how fast he takes up the speed the stick asks for (FlightClient flies with it)

local REST, FIRM = 0.08, 0.25 -- a stick pushed less than REST gets no help, from FIRM on all of it
local SIDE = 0.3 -- an axis pushed less than this share of the other one is left to the help
local AHEAD, FADE = 0.9, 0.3 -- seconds before a thing that the help begins; it comes in over FADE
local SOON, LAST = 0.35, 0.25 -- a stick that has him at an item in SOON s goes for it as well as one that has him there just in time; no harder pull than LAST s before it
local HAND = 0.25 -- what the hand counts against an item that a full stick moves by its own touch
local ROOM = 4 -- studs beside a storm cloud that he passes it with
local EDGE_X, EDGE_Y = 84, 33 -- and he stays clear of the push-back at the corridor's edge
local CALM, FORESEE = 0.4, 1.3 -- Fly: seconds of his drift it counts in, and that it sees a storm cloud ahead
local LOOK = { 1, 1.8 } -- seconds ahead that it goes for a ring: one his hand had him at, and the pilot
local WAIT, SOFT = 0.4, 0.4 -- seconds without a hand until the wings take over, and how long that takes
local DRIFT = 14 -- studs that the last pair leaves the middle for a ring
local CALM_PULL = 0.7 -- the share of a fast ring's swing that is left without a hand
local KEPT = 1.2 -- seconds after the hand in which a ring it has lined him up with is theirs too
local BEND = 12 -- 1/s: how fast the help comes and goes

export type Aim = {
	Items: { any }, Clouds: { any }, Taken: { [string]: boolean }, Reach: (any) -> number, Costs: (any) -> boolean, -- the run, sorted by S
	Item: number, Cloud: number, -- the first of each that may still be ahead
	S: number, Ox: number, Oy: number, Vx: number, Vy: number, Speed: number, SteerX: number, SteerY: number, -- this frame; studs/s of a full stick
	HandX: number, HandY: number, BendX: number, BendY: number, Free: number, -- its own; Free = seconds without a hand
	Auto: number, -- FlightAim.Auto of his wings
}

function FlightAim.New(items: { any }, clouds: { any }, taken: { [string]: boolean }, reach: (any) -> number, costs: (any) -> boolean): Aim
	return { Items = items, Clouds = clouds, Taken = taken, Reach = reach, Costs = costs, Item = 1, Cloud = 1,
		S = 0, Ox = 0, Oy = 0, Vx = 0, Vy = 0, Speed = 1, SteerX = 1, SteerY = 1, HandX = 0, HandY = 0, BendX = 0, BendY = 0, Free = 2, Auto = 0 }
end

-- seconds of his speed that still carry him within t, and seconds of the stick's speed that holding it for t gives him
local function drift(t: number): number
	return (1 - math.exp(-FlightAim.LAG * t)) / FlightAim.LAG
end
local function held(t: number): number
	return t - drift(t)
end

-- the first storm cloud in his way within `ahead` seconds, with the stick (ux, uy): the stick between the given ends that takes him
-- round it with the least change
local function round(a: Aim, ux: number, uy: number, x0: number, x1: number, y0: number, y1: number, ahead: number): (number, number)
	for j = a.Cloud, #a.Clouds do
		local c = a.Clouds[j]
		local t = (c.S - a.S) / a.Speed
		if t > ahead then
			break
		elseif t > 0.02 and a.Costs(c) then
			local d, h, room = drift(t), held(math.min(t, SOON)), c.Radius + ROOM
			local cx, cy = a.Ox + a.Vx * d - c.Ox, a.Oy + a.Vy * d - c.Oy -- where he passes it: hands off,
			local px, py = cx + ux * a.SteerX * h, cy + uy * a.SteerY * h -- and with the stick as it is
			if px * px + py * py < room * room then
				local sx, sy, best = a.SteerX * held(t), a.SteerY * held(t), math.huge
				local b = a.Clouds[j + 1] -- one right behind it: not round the first into the second
				if b and ((b.S - c.S) / a.Speed > SOON or not a.Costs(b)) then
					b = nil
				end
				for i = 0, 15 do
					local nx = math.clamp((math.cos(i * math.pi / 8) * room - cx) / sx, x0, x1)
					local ny = math.clamp((math.sin(i * math.pi / 8) * room - cy) / sy, y0, y1)
					local x, y = cx + nx * sx, cy + ny * sy
					local cost = 10 * math.max(0, room - math.sqrt(x * x + y * y)) + math.sqrt((x - px) ^ 2 + (y - py) ^ 2)
						+ (if math.abs(x + c.Ox) > EDGE_X or math.abs(y + c.Oy) > EDGE_Y then 200 else 0)
						+ (if b and math.sqrt((x + c.Ox - b.Ox) ^ 2 + (y + c.Oy - b.Oy) ^ 2) < b.Radius + 2 then 100 else 0)
					if cost < best then
						best, ux, uy = cost, nx, ny
					end
				end
				break
			end
		end
	end
	return ux, uy
end

-- how much wings nobody steers do by themselves, 0 .. 1: nothing with the first five pairs, the same step more with each one after them
function FlightAim.Auto(wingTier: number): number
	return math.clamp((wingTier - 5) / 11, 0, 1)
end

-- how much of their way the rings swing in to him (SpawnPlan.Swing): all of it while a hand flies him, and for as long after it as a ring is still its
-- ring; then only CALM_PULL
function FlightAim.Pull(a: Aim): number
	return 1 - (1 - CALM_PULL) * math.clamp((a.Free - KEPT) / SOFT, 0, 1)
end

-- the stick nobody holds: to what the hand has just lined him up with and a little aside for the rings nearly on the calm line (a.Auto), else softly
-- back to the middle; and round the storm clouds. pilot = the Auto-Launch pass or a film flies: to every ring and the pickups beside them
function FlightAim.Fly(a: Aim, pilot: boolean): (number, number)
	local hx = math.clamp(-(a.Ox + a.Vx * CALM) / 60, -0.4, 0.4)
	local hy = math.clamp(-(a.Oy + a.Vy * CALM) / 40, -0.4, 0.4)
	local look, s, best = LOOK[if pilot then 2 else 1], math.huge, math.huge
	for j = a.Item, #a.Items do
		local it = a.Items[j]
		local t = (it.S - a.S) / a.Speed
		if t > look or it.S > s + 1 then
			break
		elseif t > 0.02 and not a.Taken[it.Id] then
			local d, h, touch = drift(t), held(math.max(t, LAST)), a.Reach(it)
			local sx, sy = a.SteerX * h, a.SteerY * h
			local nx, ny = (it.Ox - a.Ox - a.Vx * d) / sx, (it.Oy - a.Oy - a.Vy * d) / sy -- the stick that has him there just in time
			local missX, missY, far = math.max(0, math.abs(nx) - 1) * sx, math.max(0, math.abs(ny) - 1) * sy, math.max(math.abs(nx), math.abs(ny))
			if far < best and missX * missX + missY * missY < 0.5 * touch * touch -- of two side by side the nearer
				and (pilot or a.Free < KEPT and (nx * sx) ^ 2 + (ny * sy) ^ 2 < touch * touch) then
				hx, hy, s, best = math.clamp(nx, -1, 1), math.clamp(ny, -1, 1), it.S, far
			elseif a.Auto > 0 and best == math.huge and it.Kind == "Ring" then -- no farther aside than it must to touch it, or not at all
				local off = math.sqrt(it.Ox ^ 2 + it.Oy ^ 2)
				local aside = math.max(0, off - 0.9 * touch)
				if aside <= DRIFT * a.Auto then
					local k = aside / math.max(off, 1)
					hx = math.clamp((it.Ox * k - a.Ox - a.Vx * d) / sx, -1, 1)
					hy = math.clamp((it.Oy * k - a.Oy - a.Vy * d) / sy, -1, 1)
					s, best = it.S, far
				end
			end
		end
	end
	return round(a, hx, hy, -1, 1, -1, 1, FORESEE)
end

-- the stick (-1 .. 1 on both axes) as it should be flown this frame
function FlightAim.Step(a: Aim, hx: number, hy: number, dt: number): (number, number)
	local push = math.max(math.abs(hx), math.abs(hy))
	if push < REST or math.abs(hx - a.HandX) > 0.5 or math.abs(hy - a.HandY) > 0.5 then -- another push starts afresh
		a.BendX, a.BendY = 0, 0
	end
	a.HandX, a.HandY = hx, hy
	if push < REST then
		return hx, hy
	end
	local x0, x1 = if hx >= SIDE * push then 0 else -1, if hx <= -SIDE * push then 0 else 1 -- never the other way than it points
	local y0, y1 = if hy >= SIDE * push then 0 else -1, if hy <= -SIDE * push then 0 else 1

	local fx, fy = math.clamp(hx + a.BendX, x0, x1), math.clamp(hy + a.BendY, y0, y1) -- as flown now: of two items side by side the one he already goes for wins
	local wx, wy, qx, qy = HAND, HAND, HAND * hx, HAND * hy
	for j = a.Item, #a.Items do
		local it = a.Items[j]
		local t = (it.S - a.S) / a.Speed
		if t > AHEAD then
			break
		elseif t > 0.02 and not a.Taken[it.Id] then
			local d, h, touch = drift(t), held(math.max(t, LAST)), a.Reach(it)
			local sx, sy = a.SteerX * h, a.SteerY * h -- what a full stick moves him by then
			local nx, ny = (it.Ox - a.Ox - a.Vx * d) / sx, (it.Oy - a.Oy - a.Vy * d) / sy -- the stick that has him there just in time
			local ex, ey = (sx / touch) ^ 2, (sy / touch) ^ 2
			if hx * nx * ex + hy * ny * ey > 0 then -- the hand leads towards it
				local u = math.clamp((fx * nx * ex + fy * ny * ey) / (nx * nx * ex + ny * ny * ey), 1, h / held(math.clamp(t, LAST, SOON)))
				nx, ny = nx * u, ny * u
				local far = ((fx - nx) ^ 2 + (hx - nx) ^ 2) * ex + ((fy - ny) ^ 2 + (hy - ny) ^ 2) * ey -- in touches, from the line he flies and from his hand's
				local w = math.exp(-far / 3) * math.min(1, (AHEAD - t) / FADE)
				wx, wy, qx, qy = wx + w * ex, wy + w * ey, qx + w * ex * nx, qy + w * ey * ny
			end
		end
	end
	local ux, uy = math.clamp(qx / wx, x0, x1), math.clamp(qy / wy, y0, y1)
	ux, uy = round(a, ux, uy, x0, x1, y0, y1, AHEAD)

	local k, all = 1 - math.exp(-BEND * dt), math.min(1, push / FIRM)
	a.BendX += ((ux - hx) * all - a.BendX) * k
	a.BendY += ((uy - hy) * all - a.BendY) * k
	return math.clamp(hx + a.BendX, x0, x1), math.clamp(hy + a.BendY, y0, y1)
end

-- what is flown: the hand's stick (k = the setting Steering, already in hx and hy) with its help, if the setting Aim Assist is on, and
-- the calm line as soon as nobody holds it. a.SteerX, a.SteerY = without k
function FlightAim.Steer(a: Aim, hx: number, hy: number, k: number, help: boolean, dt: number): (number, number)
	a.Free = if math.max(math.abs(hx), math.abs(hy)) >= REST * k then 0 else a.Free + dt
	local own = math.clamp((a.Free - WAIT) / SOFT, 0, 1)
	if help and own < 1 then
		local sx, sy = a.SteerX, a.SteerY
		a.SteerX, a.SteerY = sx * k, sy * k
		hx, hy = FlightAim.Step(a, hx / k, hy / k, dt)
		hx, hy, a.SteerX, a.SteerY = hx * k, hy * k, sx, sy
	end
	if own > 0 then
		local x, y = FlightAim.Fly(a, false)
		hx, hy = hx + (x - hx) * own, hy + (y - hy) * own
	end
	return hx, hy
end

return FlightAim
