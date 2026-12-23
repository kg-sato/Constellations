--!strict
-- PenWalk (Day 10): where each pet of a pen is. A pure function of the server clock and the pet's seed, so every client shows
-- the same pet at the same spot without a remote, also one who joins late.
--   New(plot, slot, species, half, speed, runSpeed) -> Walk
--   At(w, serverTime) -> fills w.x, w.z (plot-local), w.walked, w.moving, w.fast, w.act, w.u, w.n, w.face
-- Time is cut into 6 s slots per pet: even slots are moves, odd ones rests at the place just reached.
local WorldConfig = require((game:GetService("ReplicatedStorage"):WaitForChild("Config", 10) :: Instance):WaitForChild("WorldConfig", 10) :: ModuleScript)
local PEN = WorldConfig.Pen

local M = {}
M.SLOT = 6
local SLOT, TURN = M.SLOT, 0.35

export type Walk = {
	seed: number,
	off: number,
	terrX: number,
	terrZ: number,
	reach: number,
	half: number,
	homeX: number,
	homeZ: number,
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
	local a = (slot - 1) / 10 * 2 * math.pi + plot
	local at = WorldConfig.PedestalLayout[slot]
	local inward = math.max(0, half - PEN.Nest / 2) -- a big pet's home is beside its nest, clear of the fence
	return {
		seed = seed, off = rnd(seed, 0, 9) * 2 * SLOT, terrX = 6 * math.cos(a), terrZ = -2 + 7 * math.sin(a),
		reach = math.clamp(speed * 2.6, 5, 12), half = half,
		homeX = at.U - math.sign(at.U) * inward, homeZ = math.clamp(at.V, -17.5 + inward, 14.5 - inward),
		speed = speed, runSpeed = runSpeed, pause = pause or 0,
		n = -1, ax = 0, az = 0, bx = 0, bz = 0, dist = 0, tau = 1, home = false,
		x = 0, z = 0, walked = 0, moving = false, fast = false, act = "look", u = 0, face = nil, halt = nil,
	}
end

-- where the pet stands at the end of move slot n (even)
local function spot(w: Walk, n: number): (number, number, boolean)
	if rnd(w.seed, n, 3) < 0.18 then
		return w.homeX, w.homeZ, true
	end
	local r = w.reach * math.sqrt(rnd(w.seed, n, 1))
	local th = 2 * math.pi * rnd(w.seed, n, 2)
	local m = math.clamp(w.half - 3, 0, PEN.HalfX) -- a giant (2026-12-23) keeps to the middle
	return math.clamp(w.terrX + r * math.cos(th), -PEN.HalfX + m, PEN.HalfX - m), math.clamp(w.terrZ + r * math.sin(th), PEN.FrontZ + m, PEN.BackZ - m), false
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
		w.dist = math.sqrt((w.bx - w.ax) ^ 2 + (w.bz - w.az) ^ 2)
		w.moving = even and w.dist >= 1.5
		w.tau = math.clamp(w.dist / w.speed, 1.2, SLOT - TURN - 0.4 - w.pause)
		w.fast = w.moving and w.dist / w.tau > 1.35 * w.speed
		if w.moving then
			w.act = "move"
			w.face = math.atan2(w.ax - w.bx, w.az - w.bz)
		else
			local r = rnd(w.seed, n, 5)
			w.act = if w.home and not even then "sit" elseif r < 0.4 then "look" elseif r < 0.7 then "sit" elseif r < 0.88 then "fuss" else "trick"
			if w.act == "look" and w.face then
				w.face += (rnd(w.seed, n, 6) - 0.5) * math.rad(80)
			end
		end
	end
	w.halt = nil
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
		w.x, w.z = w.ax + (w.bx - w.ax) * s, w.az + (w.bz - w.az) * s
	else
		w.walked = 0
		w.x, w.z = w.bx, w.bz
	end
end

return M
