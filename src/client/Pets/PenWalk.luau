--!strict
-- PenWalk (Day 10): where each pet of a pen is. A pure function of the server clock and of the pets in the pen, so every client shows
-- the same pet at the same spot without a remote, also one who joins late.
-- 2026-12-27 (owner: "have the roam instead of being still in the pen"): every pet has its place in the rows (PetsConfig.PenScales) and
-- goes on trips from there, one after the other: to a free spot, a rest there, and back; one that flies also goes round over all of them.
-- Nobody walks through anybody: a way is tried stud by stud against those who stand, and two trips at once never share ground.
--   New(plot, slot, species, half, speed, runSpeed, pause) -> Walk
--   Seat(w, place, places, sky, key, rock)  its own place; sky = how high it flies its rounds, 0 = it walks; key = what the pen was packed from;
--                                rock = where the Legends' rock stands, if there is one
--   Pen(plot, walks) -> Pen      the walks of a pen, in the order of their slots; top = true for the ones with a show of their own (Glory)
--   Ready(pen) -> boolean        works out the ways of one pet a call; until all are known they stand
--   At(w, serverTime) -> fills w.x, w.z (plot-local), w.walked, w.moving, w.back, w.act, w.u, w.n, w.face, w.base, w.turn
--   Glory(w) -> boolean          this slot is its own: it stands, and no other one of its kind has it
-- Time is cut into slots of 6 s. A trip takes four: out, rest, back, rest (a flight: two in the air, two of rest). At most three of a pen
-- are on their way in a slot, in a pen of a few fewer.
local EDGE = 16.6 -- the fence stands 17 studs from the pen's middle
local TIGHT = 0.92 -- how much of a pet's box is solid: the rest is wing tips and hair (PetVisualController's crowd takes the same)

local M = {}
M.SLOT = 6
M.TIGHT = TIGHT
local SLOT, TURN, RISE = M.SLOT, 1, 1.5 -- seconds to turn to its way; to go up to its round, and down again
local GO = SLOT - TURN - 0.6 -- seconds it walks at the most
local STEP = 0.75 -- studs from one point of a way to the next
local ROUND = 96 -- slots after which every pen begins anew with all at home, so that one who joins has little to catch up on

type Box = { number } -- least x, least z, most x, most z
type Trip = { xs: { number }, zs: { number }, ys: { number }, n: number, long: number, box: Box, dir: number, about: boolean, turn: number, far: number, fly: boolean }
type Other = { x: number, z: number, w: number, l: number }
export type Pen = { list: { any }, seed: number, n: number, tops: number, ready: boolean, calm: boolean, still: boolean }
export type Walk = {
	seed: number,
	off: number,
	half: number,
	hw: number, -- half its width and half its length
	hl: number,
	homeX: number,
	homeZ: number,
	sky: number,
	free: boolean, -- the pen has room for it to run about
	top: number?, -- its place among the pen's tops, from 0
	pen: Pen?,
	key: string,
	others: { Other },
	room: number, -- how far it may turn at home (radians)
	trips: { Trip }?,
	trip: Trip?, -- the one it is on, and the slot in which it began
	from: number,
	last: number,
	tight: number, -- until this slot somebody passes close by its place
	speed: number,
	runSpeed: number,
	pause: number, -- seconds it stands halfway through a longer move (a Show-off's shake), 0 = walks through
	-- now
	n: number,
	u: number, -- seconds into the slot
	x: number,
	z: number,
	lift: number,
	dist: number,
	walked: number, -- studs into this move
	moving: boolean,
	back: boolean, -- it goes backwards
	home: boolean, -- it sleeps at its own nest
	act: string, -- "move", "look", "sit", "fuss", "trick"
	look: number, -- how far it looks aside in this slot
	wait: number, -- this slot's share of the time it could wait before it sets out
	base: number, -- the way it stands there, and how far it may turn from it
	turn: number,
	face: number?, -- the yaw it wants (plot-local)
	halt: number?, -- 0..1 through that pause, nil outside it
}

local function rnd(seed: number, n: number, k: number): number
	return Random.new(seed * 7919 + n * 104729 + k * 31):NextNumber()
end
M.Rnd = rnd

function M.New(plot: number, slot: number, species: string, half: number, speed: number, runSpeed: number, pause: number?): Walk
	local sum = 0
	for i = 1, #species do
		sum += string.byte(species, i)
	end
	local seed = plot * 1000 + slot * 37 + sum % 997
	return {
		seed = seed, off = rnd(seed, 0, 9), half = half, hw = half, hl = half, homeX = 0, homeZ = 0, sky = 0, free = false, top = nil, pen = nil, key = "",
		others = {}, room = 0.1, trips = nil, trip = nil, from = 0, last = 0, tight = 0, speed = speed, runSpeed = runSpeed, pause = pause or 0,
		n = -1, u = 0, x = 0, z = 0, lift = 0, dist = 0, walked = 0, moving = false, back = false, home = false, act = "look", look = 0, wait = 0, base = 0, turn = 0.1, face = nil, halt = nil,
	}
end

-- place = this pet's of PetsConfig.PenScales, places = all of the pen (any keys). The same for every client
function M.Seat(w: Walk, place: any, places: { [any]: any }, sky: number, key: string, rock: Vector3?)
	if w.key == key then
		return -- nothing has changed: it goes on as it was
	end
	w.key = key
	w.homeX, w.homeZ, w.hw, w.hl, w.sky = place.X, place.Z, place.W / 2, place.L / 2, sky
	w.n, w.free, w.pen, w.trips, w.trip, w.room = -1, false, nil, nil, nil, 0.1
	table.clear(w.others)
	for _, o in places do
		if o ~= place then
			table.insert(w.others, { x = o.X, z = o.Z, w = TIGHT * o.W / 2, l = TIGHT * o.L / 2 })
		end
	end
	if rock then
		table.insert(w.others, { x = rock.X, z = rock.Z, w = 3, l = 3 })
	end
end

-- the ways ------------------------------------------------------------------------------------------------------------
-- half of what a pet covers across and along the pen when it is turned by yaw
local function spread(w: Walk, yaw: number): (number, number)
	local c, s = math.abs(math.cos(yaw)), math.abs(math.sin(yaw))
	return TIGHT * (w.hw * c + w.hl * s), TIGHT * (w.hl * c + w.hw * s)
end
-- does it stand there without touching the fence or anybody at home? turned = how far those may have turned meanwhile
local function fits(w: Walk, x: number, z: number, yaw: number, turned: number?): boolean
	local ex, ez = spread(w, yaw)
	if math.abs(x) + ex > EDGE or math.abs(z) + ez > EDGE then
		return false
	end
	local c, s = math.cos(yaw), math.sin(yaw)
	local ac, as = math.abs(c), math.abs(s)
	local tc, ts = 1, 0
	if turned then
		tc, ts = if turned < math.pi / 2 then math.cos(turned) else 0, math.sin(math.min(turned, math.pi / 2))
	end
	for _, o in w.others do
		local dx, dz, ow, ol = o.x - x, o.z - z, math.max(o.w, o.w * tc + o.l * ts), math.max(o.l, o.l * tc + o.w * ts)
		if math.abs(dx) < ex + ow and math.abs(dz) < ez + ol and math.abs(dx * c - dz * s) < TIGHT * w.hw + ow * ac + ol * as and math.abs(dx * s + dz * c) < TIGHT * w.hl + ow * as + ol * ac then
			return false
		end
	end
	return true
end
-- how far it may turn there to both sides; all = the others turn as far as it does
local function about(w: Walk, x: number, z: number, yaw: number, all: boolean): number
	local a = 0
	while a < math.pi and fits(w, x, z, yaw + a + 0.1, if all then a + 0.1 else nil) and fits(w, x, z, yaw - a - 0.1, if all then a + 0.1 else nil) do
		a += 0.1
	end
	return math.min(a, math.pi)
end
local function widen(b: Box, x: number, z: number, ex: number, ez: number)
	b[1], b[2], b[3], b[4] = math.min(b[1], x - ex), math.min(b[2], z - ez), math.max(b[3], x + ex), math.max(b[4], z + ez)
end
local function apart(a: Box, b: Box): boolean
	return a[1] >= b[3] or b[1] >= a[3] or a[2] >= b[4] or b[2] >= a[4]
end

-- which way it sets out (1 = nose first, -1 = backwards), how far round it goes on the way, and how wide that turn is
local WAYS = { { 1, 0, 1 } }
for _, r in { 3, 7 } do
	for _, a in { 0.5, 1, 1.6, 2.4, 3.1 } do
		table.insert(WAYS, { 1, a, r })
		table.insert(WAYS, { 1, -a, r })
	end
end
for _, a in { 0, 0.5, -0.5 } do
	table.insert(WAYS, { -1, a, 7 })
end

local function walks(w: Walk): { Trip }
	local got: { Trip } = {}
	local most = math.floor(math.min(16, w.speed * GO) / STEP)
	for _, way in WAYS do
		local dir, round, r = way[1], way[2], way[3]
		local x, z, yaw, n = w.homeX, w.homeZ, 0, 0
		local xs, zs, ys = { x }, { z }, { 0 }
		while n < most do
			local turned = math.min(math.abs(round), (n + 1) * STEP / r) * math.sign(round)
			local mid = (yaw + turned) / 2
			local nx, nz = x - dir * STEP * math.sin(mid), z - dir * STEP * math.cos(mid)
			if not fits(w, nx, nz, turned) then
				break
			end
			n, x, z, yaw = n + 1, nx, nz, turned
			table.insert(xs, x)
			table.insert(zs, z)
			table.insert(ys, yaw)
		end
		if n >= 2 then
			table.insert(got, { xs = xs, zs = zs, ys = ys, n = n, long = n * STEP, box = { 99, 99, -99, -99 }, dir = dir, about = false, turn = 0, far = math.sqrt((x - w.homeX) ^ 2 + (z - w.homeZ) ^ 2), fly = false })
		end
	end
	table.sort(got, function(a, b)
		return if a.far ~= b.far then a.far > b.far else a.ys[a.n + 1] > b.ys[b.n + 1]
	end)
	local kept: { Trip } = {}
	for _, t in got do -- the farthest, and others that end somewhere else
		local x, z = t.xs[t.n + 1], t.zs[t.n + 1]
		local new = #kept < 5
		for _, k in kept do
			new = new and (k.xs[k.n + 1] - x) ^ 2 + (k.zs[k.n + 1] - z) ^ 2 > 4
		end
		if new then
			local yaw = t.ys[t.n + 1]
			t.turn = about(w, x, z, yaw, false)
			t.about = t.turn >= 3.1 and w.room >= 3.1 and t.dir == 1 -- there and at home it can turn right round: it comes back nose first
			for i = 1, t.n + 1 do
				widen(t.box, t.xs[i], t.zs[i], spread(w, t.ys[i]))
			end
			for _, a in { t.turn, -t.turn, t.turn / 2, -t.turn / 2 } do
				widen(t.box, x, z, spread(w, yaw + a))
			end
			table.insert(kept, t)
		end
	end
	return kept
end

-- a flight: straight out from home, round and back like a drop, over everybody
local function flights(w: Walk, got: { Trip })
	local before = #got
	local r = TIGHT * math.sqrt(w.hw * w.hw + w.hl * w.hl)
	for _, far in { 7, 5, 3.5, 2.5 } do
		for i = 0, 7 do
			local ux, uz = math.sin(i * math.pi / 4), -math.cos(i * math.pi / 4)
			local t: Trip = { xs = { w.homeX }, zs = { w.homeZ }, ys = {}, n = 0, long = 0, box = { 99, 99, -99, -99 }, dir = 1, about = false, turn = 0, far = far, fly = true }
			for j = 1, 200 do -- a point every stud
				local a = j / 200 * 2 * math.pi
				local out, side = far * (1 - math.cos(a)), 0.5 * far * math.sin(a) * (1 - math.cos(a)) ^ 2
				local x, z = w.homeX + ux * out - uz * side, w.homeZ + uz * out + ux * side
				if j == 200 or (x - t.xs[#t.xs]) ^ 2 + (z - t.zs[#t.zs]) ^ 2 >= 1 then
					table.insert(t.xs, x)
					table.insert(t.zs, z)
					widen(t.box, x, z, r, r)
				end
			end
			t.n = #t.xs - 1
			t.long = t.n
			local b = t.box
			local over = 0 -- a giant that fills the pen may hang over the fence a little up there
			for k = 1, 4 do
				over = math.max(over, math.abs(b[k]) - EDGE)
			end
			if over <= 1.5 then
				table.insert(got, t)
			end
		end
		if #got >= before + 3 then
			break
		end
	end
end

-- the pen -------------------------------------------------------------------------------------------------------------
function M.Pen(plot: number, list: { Walk }): Pen
	local pen: Pen = { list = list, seed = plot * 1000 + 7, n = -1, tops = 0, ready = false, calm = false, still = false }
	for _, w in list do
		w.pen = pen
		if w.top then
			w.top = pen.tops
			pen.tops += 1
		end
	end
	return pen
end

function M.Ready(pen: Pen): boolean
	for _, w in pen.list do
		if not w.trips then
			w.room = about(w, w.homeX, w.homeZ, 0, true)
			local trips = walks(w)
			if w.sky > 0 then
				flights(w, trips)
			end
			w.trips = trips
			w.free = w.sky == 0 and #pen.list <= 4 and w.room >= 3.1 and #trips > 0 and trips[1].far > 8
			return false
		end
	end
	pen.ready = true
	return true
end

-- a top one's own slot: one in four, and never two of them at once
local function gloryAt(pen: Pen, top: number, n: number): boolean
	return n % 4 == top % 4 and n // 4 % math.ceil(pen.tops / 4) == top // 4
end
function M.Glory(w: Walk): boolean
	local pen = w.pen
	return pen ~= nil and w.top ~= nil and not w.moving and gloryAt(pen, w.top, w.n)
end

-- how many are on their way in slot n
local function going(pen: Pen, n: number): number
	local many = 0
	for _, w in pen.list do
		many += if w.trip and (n == w.from or n == w.from + (if w.trip.fly then 1 else 2)) then 1 else 0
	end
	return many
end

-- who begins a trip in slot n: the ones that have waited longest, more or less, if there is ground for them
local function begin(pen: Pen, n: number)
	local most = if pen.calm then 1 else math.min(3, math.ceil(#pen.list / 3))
	local best: { { any } } = {}
	for i, w in pen.list do
		if not w.trip and #(w.trips :: { Trip }) > 0 then
			table.insert(best, { w, n - w.last + 6 * rnd(w.seed, n, 4), i })
		end
	end
	table.sort(best, function(a, b)
		return if a[2] ~= b[2] then a[2] > b[2] else a[3] < b[3]
	end)
	for _, c in best do
		local w: Walk = c[1]
		local own = if w.top then (w.top - n) % 4 else 3 -- where its own slot falls in the trip: into a rest
		local trips = w.trips :: { Trip }
		local first = math.floor(rnd(w.seed, n, 7) * #trips)
		for i = 1, #trips do
			local t = trips[(first + i) % #trips + 1]
			local ok = going(pen, n) < most and going(pen, n + (if t.fly then 1 else 2)) < most and (if t.fly then own >= 2 else own % 2 == 1)
			for _, o in pen.list do
				local trip = o.trip
				ok = ok and not (trip and trip.fly == t.fly and not apart(trip.box, t.box))
			end
			if ok then
				w.trip, w.from, w.last = t, n, n
				if not t.fly then
					for _, o in pen.list do -- those it passes stand straight meanwhile
						local r = TIGHT * math.sqrt(o.hw * o.hw + o.hl * o.hl)
						if o ~= w and not apart(t.box, { o.homeX - r, o.homeZ - r, o.homeX + r, o.homeZ + r }) then
							o.tight = n + 4
						end
					end
				end
				break
			end
		end
	end
end

local function advance(pen: Pen, n: number)
	local first = n // ROUND * ROUND
	if n < pen.n - 1 or pen.n < first - 1 then
		pen.n = first - 1
		for _, w in pen.list do
			w.trip, w.last, w.tight = nil, first - math.floor(12 * rnd(w.seed, first, 5)), 0
		end
	end
	while pen.n < n do
		pen.n += 1
		for _, w in pen.list do
			if w.trip and pen.n - w.from >= 4 then
				w.trip = nil
			end
		end
		if pen.n % ROUND < ROUND - 4 and (not pen.calm or pen.n % 8 == 0) then
			begin(pen, pen.n)
		end
	end
end

-- speeds up over the first 15 % of the way and slows down over the last 15 %
local function ease(x: number): number
	x = math.clamp(x, 0, 1)
	local a, v = 0.15, 1 / 0.85
	if x < a then
		return 0.5 * v * x * x / a
	elseif x > 1 - a then
		return 1 - 0.5 * v * (1 - x) * (1 - x) / a
	end
	return v * (x - a / 2)
end
M.Ease = ease

function M.At(w: Walk, serverTime: number)
	local T = serverTime + w.off
	local n = math.floor(T / SLOT)
	local u = T - n * SLOT
	w.u = u
	local pen = w.pen
	local trip: Trip? = nil
	if pen and pen.ready and not pen.still then
		advance(pen, n)
		trip = w.trip
	end
	local k = if trip then n - w.from else -1
	trip = if k >= 0 and k < 4 then trip else nil
	w.moving = trip ~= nil and (k == 0 or k == (if trip.fly then 1 else 2))
	if n ~= w.n then
		w.n = n
		w.home = (k < 0 or k == 3) and rnd(w.seed, n, 3) < 0.18
		local r = rnd(w.seed, n, 5)
		w.act = if w.moving then "move" elseif w.home or r >= 0.4 and r < 0.7 then "sit" elseif r < 0.4 then "look" elseif r < 0.88 then "fuss" else "trick"
		w.look, w.wait = if w.act == "look" then (rnd(w.seed, n, 6) - 0.5) * math.rad(80) else 0, rnd(w.seed, n, 8)
	end
	w.halt, w.lift, w.back, w.walked, w.dist = nil, 0, false, 0, 0
	w.x, w.z, w.base, w.turn = w.homeX, w.homeZ, 0, if n < w.tight then 0 else w.room
	if trip and trip.fly and w.moving then
		local t, long = u + k * SLOT, 2 * SLOT - 1.6
		local rise = math.clamp(math.min(t, long - t) / RISE, 0, 1)
		local s = ease((t - 0.8 * RISE) / (long - 1.6 * RISE)) * trip.n
		local i = math.min(math.floor(s), trip.n - 1)
		w.lift = w.sky * rise * rise * (3 - 2 * rise)
		w.x, w.z = trip.xs[i + 1] + (trip.xs[i + 2] - trip.xs[i + 1]) * (s - i), trip.zs[i + 1] + (trip.zs[i + 2] - trip.zs[i + 1]) * (s - i)
		w.dist, w.walked = trip.long, trip.long * s / trip.n
		w.face = if s > 0.5 and s < trip.n - 0.5 then math.atan2(trip.xs[i + 1] - trip.xs[i + 2], trip.zs[i + 1] - trip.zs[i + 2]) else nil
		w.moving = s < trip.n
		return
	elseif trip and not trip.fly and k < 3 then
		local s = if k == 1 then 1 else 0
		if w.moving then
			local tau = math.clamp(trip.long / w.speed, 1.2, GO - w.pause)
			local t = u - TURN - w.wait * (GO - w.pause - tau) -- they do not all set out at once
			if w.pause > 0 and trip.long > 4 then
				local h = tau / 2
				s = 0.5 * ease(t / h) + 0.5 * ease((t - h - w.pause) / h)
				w.halt = if t >= h and t < h + w.pause then (t - h) / w.pause else nil
			else
				s = ease(t / tau)
			end
			w.dist, w.walked, w.back = trip.long, trip.long * s, (k == 0) == (trip.dir == -1) and not (k == 2 and trip.about)
			s = if k == 2 then 1 - s else s
		end
		local at = s * trip.n
		local i = math.min(math.floor(at), trip.n - 1)
		local f = at - i
		w.x, w.z = trip.xs[i + 1] + (trip.xs[i + 2] - trip.xs[i + 1]) * f, trip.zs[i + 1] + (trip.zs[i + 2] - trip.zs[i + 1]) * f
		w.base = trip.ys[i + 1] + (trip.ys[i + 2] - trip.ys[i + 1]) * f + (if k == 2 and trip.about then math.pi else 0)
		w.turn = if w.moving then 0 else trip.turn
	end
	w.face = w.base + w.look
end

return M
