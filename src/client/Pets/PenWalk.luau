--!strict
-- PenWalk (Day 10): where each pet of a pen is.
-- 2026-12-28 (owner, after "have the roam instead of being still in the pen": "you're not doing it correctly, just look at other games and how they do it"): as in
-- those games every pet wanders over the whole pen all the time: it walks to a free spot in an easy curve, nose first, stands there for a moment, does
-- something and walks on. There are no rows and no homes any more, and as many go at once as want to. Those that fly go up and over the others.
-- A way is tried against the ones that stand and the ways of the ones that walk; one that has found none for a while squeezes past.
-- Every client plans for itself (the server knows nothing of it), so two players may see a pet in two places of the same pen.
--   New(plot, slot, species, half, speed, runSpeed, pause) -> Walk
--   Seat(w, place, sky, key, rock)   its size and the place it begins at (PetsConfig.PenScales); one that has begun walks on from where it is.
--                                sky = how high it flies over the others, 0 = it walks; key = what the pen was packed from; rock = the Legends' rock, if there is one
--   Pen(plot, walks) -> Pen      the walks of a pen, in the order of their slots; top = true for the ones with a show of their own (Glory)
--   At(w, serverTime) -> fills w.x, w.z (plot-local), w.walked, w.moving, w.back, w.act, w.u, w.n, w.face, w.base, w.turn
--   Glory(w) -> boolean          this slot is its own: it stands, and no other one of its kind has it
-- Time is cut into slots of 6 s, each pet's a little apart: it walks in one, or it rests in one.
local EDGE = 16.6 -- the fence stands 17 studs from the pen's middle
local TIGHT = 0.92 -- how much of a pet's box is solid: the rest is wing tips and hair (PetVisualController's crowd takes the same)

local M = {}
M.SLOT = 6
M.TIGHT = TIGHT
local SLOT = M.SLOT
local GO = SLOT - 0.6 -- seconds it walks at the most
local STEP = 0.75 -- studs from one point of a way to the next
local TRIES = 20
local PACE = 0.8 -- it strolls: this share of its own walk

type Way = { xs: { number }, zs: { number }, ys: { number }, n: number, long: number, fly: boolean, tau: number } -- tau = seconds it takes
export type Pen = { list: { any }, tops: number, calm: boolean, still: boolean }
export type Walk = {
	seed: number,
	off: number,
	half: number,
	hw: number, -- half its width and half its length
	hl: number,
	sky: number,
	free: boolean, -- the pen has room for it to run about
	top: number?, -- its place among the pen's tops, from 0
	pen: Pen?,
	key: string,
	begun: boolean,
	rock: Vector3?,
	way: Way?, -- the one it is on in this slot
	yaw: number, -- how it stands
	room: number, -- how far it may turn there
	waits: number, -- slots in a row in which it found no way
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
	back: boolean, -- it goes backwards (never since it wanders)
	home: boolean, -- it sleeps
	act: string, -- "move", "look", "sit", "fuss", "trick"
	look: number, -- how far it looks aside in this slot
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
		seed = seed, off = rnd(seed, 0, 9) * SLOT, half = half, hw = half, hl = half, sky = 0, free = false, top = nil, pen = nil, key = "", begun = false, rock = nil,
		way = nil, yaw = 0, room = 0.1, waits = 0, speed = speed, runSpeed = runSpeed, pause = pause or 0,
		n = -1, u = 0, x = 0, z = 0, lift = 0, dist = 0, walked = 0, moving = false, back = false, home = false, act = "look", look = 0, base = 0, turn = 0.1, face = nil, halt = nil,
	}
end

-- place = this pet's of PetsConfig.PenScales
function M.Seat(w: Walk, place: any, sky: number, key: string, rock: Vector3?)
	if w.key == key then
		return -- nothing has changed: it goes on as it was
	end
	w.key, w.hw, w.hl, w.sky, w.rock = key, place.W / 2, place.L / 2, sky, rock
	if not w.begun then
		w.begun, w.x, w.z, w.yaw = true, place.X, place.Z, (rnd(w.seed, 0, 2) - 0.5) * 2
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

-- the ways ------------------------------------------------------------------------------------------------------------
-- half of what a pet covers across and along the pen when it is turned by yaw
local function spread(w: Walk, yaw: number): (number, number)
	local c, s = math.abs(math.cos(yaw)), math.abs(math.sin(yaw))
	return TIGHT * (w.hw * c + w.hl * s), TIGHT * (w.hl * c + w.hw * s)
end
local function over(w: Walk, x: number, z: number, yaw: number): number -- how far it reaches over the fence
	local ex, ez = spread(w, yaw)
	return math.max(0, math.abs(x) + ex - EDGE, math.abs(z) + ez - EDGE)
end
-- do two boxes, each turned as it is, lie in each other? k = how much of them counts
local function touch(x: number, z: number, yaw: number, a: Walk, ox: number, oz: number, oyaw: number, b: Walk, k: number): boolean
	local dx, dz = ox - x, oz - z
	local far = k * (math.max(a.hw, a.hl) + math.max(b.hw, b.hl)) * 1.42
	if dx * dx + dz * dz > far * far then
		return false
	end
	local c, s = math.abs(math.cos(yaw - oyaw)), math.abs(math.sin(yaw - oyaw))
	local function split(turn: number, p: Walk, q: Walk): boolean -- along the sides of p
		local co, si = math.cos(turn), math.sin(turn)
		return math.abs(dx * co - dz * si) >= k * (p.hw + q.hw * c + q.hl * s) or math.abs(dx * si + dz * co) >= k * (p.hl + q.hl * c + q.hw * s)
	end
	return not (split(yaw, a, b) or split(oyaw, b, a))
end

-- an easy curve that sets out the way it looks and ends at x, z, put on to the way it has already; false when it leaves the pen on it or turns too sharply
local function curve(w: Walk, way: Way, x: number, z: number): boolean
	local xs, zs, ys, from = way.xs, way.zs, way.ys, #way.xs
	local ax, az, ayaw = xs[from], zs[from], ys[from]
	local far = math.sqrt((x - ax) ^ 2 + (z - az) ^ 2)
	local cx, cz = ax - math.sin(ayaw) * 0.42 * far, az - math.cos(ayaw) * 0.42 * far
	local lx, lz, n = ax, az, from
	local out = over(w, ax, az, ayaw) + 0.3 -- one that stands too near the fence walks away from it
	for i = 1, 40 do
		local t = i / 40
		local px, pz = (1 - t) ^ 2 * ax + 2 * t * (1 - t) * cx + t * t * x, (1 - t) ^ 2 * az + 2 * t * (1 - t) * cz + t * t * z
		if (px - lx) ^ 2 + (pz - lz) ^ 2 >= STEP * STEP then
			local yaw = math.atan2(lx - px, lz - pz)
			local bend = (yaw - ys[n] + math.pi) % (2 * math.pi) - math.pi
			local beyond = over(w, px, pz, yaw)
			if math.abs(bend) > 0.75 or beyond > (if n - from < 6 and from == 1 then out else 0) then
				break
			end
			n += 1
			xs[n], zs[n], ys[n] = px, pz, ys[n - 1] + bend
			lx, lz = px, pz
			if i == 40 or (px - x) ^ 2 + (pz - z) ^ 2 < 1.5 * STEP * STEP then
				way.n, way.long = n - 1, (n - 1) * STEP
				return true
			end
		end
	end
	for i = n, from + 1, -1 do
		xs[i], zs[i], ys[i] = nil :: any, nil :: any, nil :: any
	end
	return false
end

-- is the ground free from point `from` of the way on? It ends where it touches nobody; k = how much of the boxes counts on the way
local function clear(w: Walk, way: Way, from: number, k: number): boolean
	local last = way.n + 1
	for _, o in (w.pen :: Pen).list do
		if o ~= w then
			local other: Way? = o.way
			local up = other ~= nil and other.fly
			if other then -- where it will stand
				local e = other.n + 1
				if touch(way.xs[last], way.zs[last], way.ys[last], w, other.xs[e], other.zs[e], other.ys[e], o, TIGHT) then
					return false
				end
			end
			for i = if way.fly then last else from, last do
				if not other then
					if touch(way.xs[i], way.zs[i], way.ys[i], w, o.x, o.z, o.yaw, o, if i == last then TIGHT else k) then
						return false
					end
				elseif not up and not way.fly then -- both walk: where is that one when this one comes by here?
					local at = M.Ease((o.u + (i - 1) * STEP / (PACE * w.speed)) / other.tau) * other.n
					local j = math.floor(at + 0.5) + 1
					if touch(way.xs[i], way.zs[i], way.ys[i], w, other.xs[j], other.zs[j], other.ys[j], o, k) then
						return false
					end
				end
			end
		end
	end
	local rock = w.rock
	if rock then
		local r = 3 + math.min(w.hw, w.hl)
		for i = if way.fly then last else from, last do
			if (way.xs[i] - rock.X) ^ 2 + (way.zs[i] - rock.Z) ^ 2 < r * r then
				return false
			end
		end
	end
	return true
end

-- a stroll of up to four curves, as long as the slot lasts
local function find(w: Walk, n: number): Way?
	local r = Random.new(w.seed * 7919 + n * 104729 + 3)
	local fly = w.sky > 0 and r:NextNumber() < 0.55
	local most = math.min(30, PACE * w.speed * (GO - w.pause)) * (0.7 + 0.3 * r:NextNumber())
	local k = TIGHT * math.max(0.5, 1 - 0.1 * w.waits)
	local way: Way = { xs = { w.x }, zs = { w.z }, ys = { w.yaw }, n = 0, long = 0, fly = fly, tau = 1 }
	local reach = EDGE - TIGHT * math.min(w.hw, w.hl)
	for leg = 1, 4 do
		local from, long, found = #way.xs, way.long, false
		for i = 1, if leg == 1 then TRIES else 14 do
			local x, z = (2 * r:NextNumber() - 1) * reach, (2 * r:NextNumber() - 1) * reach
			local dx, dz = x - way.xs[from], z - way.zs[from]
			local far = math.sqrt(dx * dx + dz * dz)
			local most_ = math.min(if i > 8 then 7 else 14, most - long + 2)
			if far > most_ then
				x, z = way.xs[from] + dx / far * most_, way.zs[from] + dz / far * most_
			end
			local turn = (math.atan2(-dx, -dz) - (if leg == 1 then w.yaw else way.ys[from]) + math.pi) % (2 * math.pi) - math.pi
			if leg == 1 then -- on the spot it turns as far as there is room, before it goes
				way.ys[1] = w.yaw + math.clamp(turn, -w.room, w.room)
				turn -= math.clamp(turn, -w.room, w.room)
			end
			if far > 2.5 and math.abs(turn) < 2.2 and curve(w, way, x, z) then
				if clear(w, way, from + 1, k) then
					found = true
					break
				end
				for j = #way.xs, from + 1, -1 do
					way.xs[j], way.zs[j], way.ys[j] = nil :: any, nil :: any, nil :: any
				end
				way.n, way.long = from - 1, long
			end
		end
		if not found or way.long > 0.85 * most then
			break
		end
	end
	way.tau = math.clamp(way.long / (PACE * w.speed), 1.2, GO - w.pause)
	return if way.n >= 3 then way else nil
end

-- how far it may turn where it stands without lying in anybody
local function room(w: Walk): number
	for _, a in { 0.9, 0.5, 0.25 } do
		local ok = true
		for _, o in if w.pen then w.pen.list else {} do
			ok = ok and (o == w or o.way ~= nil and o.moving or not (touch(w.x, w.z, w.yaw + a, w, o.x, o.z, o.yaw, o, TIGHT) or touch(w.x, w.z, w.yaw - a, w, o.x, o.z, o.yaw, o, TIGHT)))
		end
		if ok and over(w, w.x, w.z, w.yaw + a) < 0.3 and over(w, w.x, w.z, w.yaw - a) < 0.3 then
			return a
		end
	end
	return 0.1
end

-- it stands with its nose at the fence: it turns round on the spot, towards the most open grass
local function about(w: Walk): number
	return math.atan2(w.x, w.z) + (rnd(w.seed, w.n, 1) - 0.5)
end

-- the pen -------------------------------------------------------------------------------------------------------------
function M.Pen(_plot: number, list: { Walk }): Pen
	local pen: Pen = { list = list, tops = 0, calm = false, still = false }
	for _, w in list do
		w.pen, w.free = pen, w.sky == 0 and #list <= 4
		if w.top then
			w.top = pen.tops
			pen.tops += 1
		end
	end
	return pen
end

-- a top one's own slot: one in four, and never two of them at once
local function gloryAt(pen: Pen, top: number, n: number): boolean
	return n % 4 == top % 4 and n // 4 % math.ceil(pen.tops / 4) == top // 4
end
function M.Glory(w: Walk): boolean
	local pen = w.pen
	return pen ~= nil and w.top ~= nil and not w.moving and gloryAt(pen, w.top, w.n)
end

local function plan(w: Walk, n: number)
	local pen, was = w.pen, w.way
	if was then
		local e = was.n + 1
		w.x, w.z, w.yaw = was.xs[e], was.zs[e], was.ys[e]
	end
	w.n, w.way = n, nil
	if pen and not pen.still and not (w.top and gloryAt(pen, w.top, n)) and rnd(w.seed, n, 4) < (if pen.calm then 0.12 elseif was then 0.8 else 0.95) then
		w.way = find(w, n)
		if w.way then
			w.waits = 0
		else
			w.waits += 1
			w.yaw = about(w)
		end
	end
	w.moving = w.way ~= nil
	w.room = if w.moving then 0 else room(w)
	w.home = not w.moving and rnd(w.seed, n, 3) < 0.12
	local r = rnd(w.seed, n, 5)
	w.act = if w.moving then "move" elseif w.home or r >= 0.4 and r < 0.6 then "sit" elseif r < 0.4 then "look" elseif r < 0.88 then "fuss" else "trick"
	w.look = if w.act == "look" then (rnd(w.seed, n, 6) - 0.5) * math.rad(80) else 0
end

function M.At(w: Walk, serverTime: number)
	local T = serverTime + w.off
	local n = math.floor(T / SLOT)
	local u = T - n * SLOT
	w.u = u
	if n ~= w.n then
		plan(w, n)
	end
	w.halt, w.lift, w.walked, w.dist = nil, 0, 0, 0
	local way = w.way
	if not way then
		w.base, w.turn, w.face = w.yaw, w.room, w.yaw + w.look
		return
	end
	local tau = way.tau
	local s
	if w.pause > 0 and way.long > 4 and not way.fly then
		local h = tau / 2
		s = 0.5 * ease(u / h) + 0.5 * ease((u - h - w.pause) / h)
		w.halt = if u >= h and u < h + w.pause then (u - h) / w.pause else nil
	else
		s = ease(u / tau)
	end
	local at = s * way.n
	local i = math.min(math.floor(at), way.n - 1)
	local f = at - i
	w.x, w.z = way.xs[i + 1] + (way.xs[i + 2] - way.xs[i + 1]) * f, way.zs[i + 1] + (way.zs[i + 2] - way.zs[i + 1]) * f
	w.dist, w.walked = way.long, way.long * s
	w.yaw = way.ys[i + 1] + (way.ys[i + 2] - way.ys[i + 1]) * f
	w.base, w.face, w.turn = w.yaw, w.yaw, w.room
	if way.fly then
		local rise = math.sin(math.pi * s) ^ 0.7
		w.lift = w.sky * rise
	end
	if s >= 1 and w.moving then
		w.moving, w.room = false, room(w)
	end
end

return M
