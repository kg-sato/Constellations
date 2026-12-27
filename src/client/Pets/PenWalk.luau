--!strict
-- PenWalk (Day 10): where each pet of a pen is. A pure function of the server clock and the pet's seed, so every client shows
-- the same pet at the same spot without a remote, also one who joins late.
--   New(plot, slot, species, half, speed, runSpeed) -> Walk
--   Seat(w, place, places, sky)  its own place in the pen (PetsConfig.PenScales): it steps about there and comes back from every stroll.
--                                A stroll is a ring of grass nobody stands on; one that flies (sky = how high) goes over all of them
--   At(w, serverTime) -> fills w.x, w.z (plot-local), w.walked, w.moving, w.fast, w.act, w.u, w.n, w.face
-- Time is cut into 6 s slots per pet: even slots are moves, odd ones rests at the place just reached.
local EDGE = 16.5 -- the fence stands 17 studs from the pen's middle

local M = {}
M.SLOT = 6
local SLOT, TURN = M.SLOT, 0.35

type Loop = { ux: number, uz: number, far: number, wide: number, near: number, long: number, at: { number } } -- which way, half how far, how round, how much of it lies close by others (0 to 1), its length, the length after each bit
export type Walk = {
	seed: number,
	off: number,
	half: number,
	hw: number, -- half its width and half its length
	hl: number,
	homeX: number,
	homeZ: number,
	stepX: number, -- how far it may stand from there
	stepZ: number,
	turn: number, -- how far it may turn where it stands (radians)
	free: boolean, -- the pen has room for it to walk about
	sky: number, -- how high over its place it flies its rounds, 0 = it walks them
	lift: number, -- how much of that now
	loops: { Loop },
	loop: Loop?, -- the one of this slot
	speed: number,
	runSpeed: number,
	pause: number, -- seconds it stands halfway through a longer move (a Show-off's shake), 0 = walks through
	-- the slot worked out last
	n: number,
	ax: number,
	az: number,
	bx: number,
	bz: number,
	dist: number,
	tau: number,
	home: boolean, -- it rests at its own nest
	-- now
	x: number,
	z: number,
	walked: number, -- studs into this move
	moving: boolean,
	fast: boolean,
	act: string, -- "move", "look", "sit", "fuss", "trick"
	u: number, -- seconds into the slot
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
		seed = seed, off = rnd(seed, 0, 9) * 2 * SLOT, half = half, hw = half, hl = half,
		homeX = 0, homeZ = 0, stepX = 0, stepZ = 0, turn = 0.1, free = false, sky = 0, lift = 0, loops = {}, loop = nil,
		speed = speed, runSpeed = runSpeed, pause = pause or 0,
		n = -1, ax = 0, az = 0, bx = 0, bz = 0, dist = 0, tau = 1, home = false,
		x = 0, z = 0, walked = 0, moving = false, fast = false, act = "look", u = 0, face = nil, halt = nil,
	}
end

-- a stroll: straight out from home, round and back like a drop; its point at t (0 to 2 pi), from home
local BITS = 24
local function ring(c: Loop, t: number): (number, number)
	local out, side = c.far * (1 - math.cos(t)), c.far * c.wide * math.sin(t) * (1 - math.cos(t)) ^ 2
	return c.ux * out - c.uz * side, c.uz * out + c.ux * side
end

-- place = this pet's of PetsConfig.PenScales, places = all of the pen (any keys). The same for every client
function M.Seat(w: Walk, place: any, places: { [any]: any }, sky: number)
	w.homeX, w.homeZ, w.stepX, w.stepZ, w.turn, w.hw, w.hl = place.X, place.Z, place.JX, place.JZ, place.Turn, place.W / 2, place.L / 2
	w.n, w.sky, w.free = -1, sky, true
	table.clear(w.loops)
	local body = math.max(w.hw, 0.7 * w.hl) -- it turns on its way, so this much is kept free on both sides of it
	for _, far in if sky > 0 then { 7, 5 } else { 6, 4.5, 3 } do
		for i = 0, 7 do
			local c = { ux = math.sin(i * math.pi / 4), uz = -math.cos(i * math.pi / 4), far = math.min(far, w.speed * 1.1), wide = if sky > 0 then 0.5 else 0.3, near = 0, long = 0, at = { 0 } }
			local ok, near, x0, z0 = true, 0, 0, 0
			for j = 1, BITS do
				local x, z = ring(c, j / BITS * 2 * math.pi)
				c.long += math.sqrt((x - x0) ^ 2 + (z - z0) ^ 2)
				c.at[j + 1], x0, z0 = c.long, x, z
				x, z = x + place.X, z + place.Z
				ok = ok and (j == BITS or math.max(math.abs(x), math.abs(z)) + body < EDGE)
				local hit = false
				for _, o in places do
					if o ~= place and sky == 0 and j < BITS then
						local dx, dz = math.max(0, math.abs(x - o.X) - o.W / 2 - o.JX), math.max(0, math.abs(z - o.Z) - o.L / 2 - o.JZ)
						local need = if j < 4 or j > BITS - 4 then w.hw else body -- it leaves nose first, between its neighbours
						hit = hit or dx * dx + dz * dz < need * need
					end
				end
				near += if hit then 1 else 0
			end
			c.near = near / BITS
			if ok and c.near <= 0.5 then
				table.insert(w.loops, c)
			end
		end
	end
	table.sort(w.loops, function(x, y) -- the freest ways; in a full pen they pass close by the others, who step aside (PetVisualController's crowd)
		return if x.near ~= y.near then x.near < y.near else x.long > y.long
	end)
	while #w.loops > 3 or #w.loops > 1 and w.loops[#w.loops].near > w.loops[1].near + 0.1 do
		table.remove(w.loops)
	end
	w.free = sky == 0 and #w.loops > 0 and w.loops[1].near == 0
end

-- where the pet stands at the end of move slot n (even)
local function spot(w: Walk, n: number): (number, number, boolean)
	return w.homeX + w.stepX * (2 * rnd(w.seed, n, 1) - 1), w.homeZ + w.stepZ * (2 * rnd(w.seed, n, 2) - 1), rnd(w.seed, n, 3) < 0.18
end

-- its place at the share s of this slot's way
local function on(w: Walk, s: number): (number, number)
	local x, z = w.ax + (w.bx - w.ax) * s, w.az + (w.bz - w.az) * s
	local c = w.loop
	if c and s > 0 and s < 1 then
		local way, i = s * c.long, 1
		while c.at[i + 1] < way do
			i += 1
		end
		local t = (i - 1 + (way - c.at[i]) / math.max(0.001, c.at[i + 1] - c.at[i])) / BITS * 2 * math.pi
		local dx, dz = ring(c, t)
		x, z = x + dx, z + dz
	end
	return x, z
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
	if n ~= w.n then
		w.n = n
		local even = n % 2 == 0
		local at = if even then n else n - 1
		w.ax, w.az = spot(w, at - 2)
		w.bx, w.bz, w.home = spot(w, at)
		w.loop = if even and #w.loops > 0 and rnd(w.seed, n, 4) < (if w.free or w.sky > 0 then 0.55 else 0.3) then w.loops[1 + math.floor(rnd(w.seed, n, 7) * #w.loops) % #w.loops] else nil
		local c = w.loop
		w.dist = if c then c.long else math.sqrt((w.bx - w.ax) ^ 2 + (w.bz - w.az) ^ 2)
		w.moving = even and w.dist >= 1.5
		w.tau = math.clamp(w.dist / w.speed, 1.2, SLOT - TURN - 0.4 - w.pause)
		w.fast = w.moving and w.dist / w.tau > 1.35 * w.speed
		if w.moving then
			w.act = "move"
		else
			w.face = 0 -- to the gate, where people stand
			local r = rnd(w.seed, n, 5)
			w.act = if w.home and not even then "sit" elseif r < 0.4 then "look" elseif r < 0.7 then "sit" elseif r < 0.88 then "fuss" else "trick"
			if w.act == "look" then
				w.face = (rnd(w.seed, n, 6) - 0.5) * math.rad(80)
			end
		end
	end
	w.halt, w.lift = nil, 0
	if w.moving then
		local t, s = u - TURN, 0
		if w.pause > 0 and w.dist > 4 then
			local h = w.tau / 2
			s = 0.5 * ease(t / h) + 0.5 * ease((t - h - w.pause) / h)
			w.halt = if t >= h and t < h + w.pause then (t - h) / w.pause else nil
		else
			s = ease(t / w.tau)
		end
		w.walked = w.dist * s
		w.x, w.z = on(w, s)
		if w.loop and w.sky > 0 then
			local k = math.clamp(math.min(s, 1 - s) / 0.22, 0, 1)
			w.lift = w.sky * k * k * (3 - 2 * k)
		end
		if s < 0.999 then
			local x, z = on(w, s + 0.001)
			w.face = math.atan2(w.x - x, w.z - z)
		end
	else
		w.walked = 0
		w.x, w.z = w.bx, w.bz
	end
end

return M
