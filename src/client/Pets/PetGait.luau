--!strict
--!optimize 2
-- PetGait (Day 10; 2026-12-27 rebuilt: "well made ... walking / movement animations"): how a pet carries itself. One Actor per rig: the caller says
-- what the pet does this frame (studs walked, degrees turned, sitting, flying, a pose), Step answers with the body's offset and sets every leg, and
-- poseRig in PetVisualController asks Solve for the hip and knee turns. How each body plan and each creature does it is data: Pets/Bodies. Head,
-- tail, wings, arms and all that hangs on it: Pets/PetBody, which reads the body's motion here (a.bx, a.by, a.bz, a.jolt, a.flap ...).
--   New(species, h, joints, parts, offsets) -> Actor
--   Step(a, dt, now) -> CFrame          the body over its place on the ground
--   Solve(limb, body)                   body = the parent part's frame this frame; writes limb.turn and limb.turnLo
--   Speed(a, fast) -> studs a second, Pose(a, name, seconds?)
-- Walking legs: the phase moves with the ground covered, and a planted foot goes back exactly as fast as the body goes forward, so feet do not slide,
-- whatever the body does over them. The body is carried by the feet that are down: up over a straight leg, over to its side, and each footfall
-- pushes it down into a spring. A foot rolls over its heel and its toes.
-- Rig space: studs at the shown scale, Y up from the ground, the pet faces -Z. A turn about X is + = forward / nose up.
local Bodies = require(script.Parent:WaitForChild("Bodies"))
local M = {}

local PI, PI2 = math.pi, math.pi * 2
local rad, sin, cos, sqrt, atan2, acos, clamp = math.rad, math.sin, math.cos, math.sqrt, math.atan2, math.acos, math.clamp
local IDENT = CFrame.new()

export type Gait = any
-- a horse's knee bends forward and its hock back, whatever its near-straight rest leg says
local HORSE = { SkyUnicorn = true, RainbowPegasus = true, AuroraStag = true, DuneCamel = true, BeamCow = true, TaurusBull = true, ZenithGiraffe = true, RadiantLlama = true }

-- what the boxes of the parts do not tell (tools/pet_stand.py measures it on the real meshes), by the pet's height: how much higher its front and its hind feet are set, and all of
-- them in a full lean; last how many degrees it leans, where its legs are too short for more
local SOLE: { [string]: { number } } = {
	RadiantLlama = { 0.002, 0.005 }, RingletSeal = { 0, -0.004 }, GravitonHippo = { -0.005, -0.006 }, LavaTortoise = { 0.004, -0.005, 0.004 }, EpochMammoth = { -0.004, 0 },
	SunScarab = { 0.003, 0.002, 0.008 }, FrostYeti = { 0.003, 0.003, 0.008 }, SnowPenguin = { 0.004, 0.004, 0.006 }, DeepjawCroc = { 0.003, 0.003, 0.007 }, FrozenHydra = { 0.001, 0.001, 0.002, 5 },
	SherbetMacaw = { -0.004, -0.004, 0, 2 }, LoomSpider = { -0.002, -0.005 }, WindBunny = { 0, 0.006 },
}
local NONE = { 0, 0 }

export type Limb = {
	up: number, -- rig part indexes of the upper and the lower part
	lo: number?,
	front: boolean,
	side: number,
	key: string,
	heel: boolean, -- a flat foot hinged at the heel, on the ground (rabbits, the hamster)
	out: number, -- a leg that stands out to the side: how far its foot is from its hip; 0 = a leg under the body
	hip: Vector3,
	knee: Vector3,
	fx: number, -- rest foot point: the bottom centre of the lowest part
	fy: number,
	fz: number,
	wz: number, -- where it steps about while it walks: the middle of the left and the right foot, on the ground, so that a paw set forward or raised at rest does not limp
	wy: number,
	sole: number, -- see SOLE
	lone: boolean, -- drawn lifted beside one that stands: it is put down too
	toe: number, -- half its foot's length
	L1: number,
	L2: number, -- 0 = a one-part leg
	up0: number, -- rest directions from straight down, + = forward
	lo0: number,
	bend: number, -- +1 the knee is ahead of the hip-foot line, -1 behind it
	-- this frame: its place in the step, how much it carries, the hip's own shift, the foot's wanted place, how far the leg is its own (1) instead of on
	-- the ground (0), its own turns
	q: number,
	m: number,
	rise: number,
	shift: number,
	tilt: number,
	roll: number,
	ua: number, -- its two turns as they are, and how much of the way to the wanted ones it takes this frame
	ub: number,
	quick: number,
	ty: number,
	tz: number,
	free: number,
	a: number,
	b: number,
	turn: CFrame,
	turnLo: number,
	w: number, -- how much it walks
	deep: number, -- how far the whole of it is let down, so that its feet are on the ground
}
export type Actor = {
	species: string,
	h: number,
	plan: any, -- Bodies.Of
	limbs: { Limb },
	up: { [number]: Limb },
	lo: { [number]: Limb },
	L: number, -- mean leg length
	legs: number, -- 5 legs out to the sides (four, six or eight), 4 two-part legs, 3 four one-part ones, 2 two legs, 0 none
	frontZ: number, -- where the front feet stand
	backZ: number,
	wide: number, -- from the middle to the feet
	belly: number, -- clear height under the body
	sink: { [Gait]: number }, -- how far the body comes down in a gait, so straight legs reach the ends of their steps
	fit: { [Gait]: number }, -- the share of the gait's reach it takes
	home: string,
	walk: Gait,
	run: Gait,
	fly: string,
	-- what the pet does this frame (set by the caller)
	ds: number, -- studs walked since the last Step
	dyaw: number, -- radians turned since the last Step (+ = left)
	fast: boolean,
	stride: number?, -- studs a cycle, when a move is fitted to whole steps
	air: number, -- 0 on the ground .. 1 flying
	flown: number, -- 0..1 how fast it is carried along by a flight, where it covers no ground
	sit: number, -- 0 stand, 1 sit, 2 lie
	loose: boolean, -- a trick plays: the legs go with the body
	calm: boolean, -- Reduced Motion: poses only, no steps, hops or sway
	film: boolean?, -- it stands in a film, seen from near: it breathes deeper, shifts its weight more often, its spread wings and its head are never still
	look: boolean, -- the head follows lookY / lookP (radians against the pet's own front)
	lookY: number,
	lookP: number,
	-- what PetBody reads: the body's turn, how fast it turns, what shakes it, its wings' beat, its swimming stroke
	w: number, -- how much it walks (0..1)
	ph: number,
	v: number,
	acc: number, -- how hard it sets off (+) or stops (-), about -1..1
	turn: number, -- radians a second
	bx: number,
	by: number,
	bz: number,
	jolt: number, -- its up and down, heights a second
	flap: number, -- the wings: 1 up .. -1 down
	flapV: number, -- + = on the way up
	power: number, -- how much they beat (0 = a glide)
	stroke: number, -- the swimmers' wave (radians)
	[string]: any,
}

local function smooth(x: number): number
	return x * x * (3 - 2 * x)
end
local function toward(x: number, want: number, step: number): number
	return if x < want then math.min(want, x + step) else math.max(want, x - step)
end
-- a damped spring, a step of dt (a long one counts as 1/20 s: what is seldom posed is far away)
local function spring(x: number, v: number, goal: number, w: number, z: number, dt: number): (number, number)
	v += (w * w * (goal - x) - 2 * z * w * v) * dt
	return x + v * dt, v
end

-- a hopping body at phase p: up (heights), pitch (radians), ahead of the even pace (strides), how deep it crouches (0..1)
local function hopAt(g: Gait, p: number): (number, number, number, number)
	local d, pitch = g.duty, rad(g.pitch or 8)
	if p < d then
		local u = p / d
		local s = smooth(u)
		return 0, pitch * (2 * s - 1) * 0.6, 0.12 * s - p, sin(PI * clamp(u * 1.15, 0, 1)) -- it comes down into its legs, gathers, and is off
	end
	local u = (p - d) / (1 - d)
	return 4 * u * (1 - u) * (g.bob or 0.25), pitch * cos(PI * u) * 0.6, 0.12 + 0.88 * u - p, -0.35 * sin(PI * u)
end

-- a foot at its own phase q: forward of its rest place and up (leg lengths)
local function footAt(g: Gait, q: number): (number, number)
	if q < g.duty then
		return (0.5 - q / g.duty) * g.reach, 0
	end
	local u = (q - g.duty) / (1 - g.duty)
	return (smooth(u) - 0.5 + g.over * sin(PI * clamp((u - 0.45) / 0.55, 0, 1))) * g.reach, g.lift * sin(PI * (u + 1.2 * (1 - g.peak) * u * (1 - u)))
end

function M.New(species: string, h: number, joints: { [number]: any }, parts: { BasePart }, offsets: { CFrame }): Actor
	local byName: { [string]: number } = {}
	for i, p in parts do
		byName[p.Name] = i
	end
	local function foot(i: number): Vector3
		return (offsets[i] * CFrame.new(0, -parts[i].Size.Y / 2, 0)).Position
	end
	local bodyI = byName.Body
	local midZ = if bodyI then offsets[bodyI].Position.Z else 0
	local limbs: { Limb }, up: { [number]: Limb }, lo: { [number]: Limb } = {}, {}, {}
	local sum, frontZ, backZ, wide, two, splayed = 0, 0, 0, 0, false, 0
	for name, i in byName do
		local tag = string.match(name, "^Leg([FHMN]?[LR])$")
		local j = if tag then joints[i] else nil
		if tag and j then
			local shin = byName["Shin" .. tag]
			local sj = if shin then joints[shin] else nil
			local hip: Vector3 = j.p
			local f = foot(if sj then shin else i)
			local front = if #tag == 2 then string.sub(tag, 1, 1) == "F" else hip.Z < midZ
			local l: Limb = {
				up = i, lo = if sj then shin else nil, front = front, side = if hip.X >= 0 then 1 else -1, key = tag,
				heel = hip.Y - f.Y < 0.14 * h and not sj,
				out = 0, hip = hip, knee = hip, fx = f.X, fy = f.Y, fz = f.Z, wz = f.Z, wy = f.Y, lone = false, toe = 0, sole = (SOLE[species] or NONE)[if front then 1 else 2] * h,
				L1 = 1, L2 = 0, up0 = 0, lo0 = 0, bend = 1,
				q = 0, m = 0, rise = 0, shift = 0, tilt = 0, roll = 0, ua = 0, ub = 0, quick = 1, ty = f.Y, tz = f.Z, free = 0, a = 0, b = 0, turn = IDENT, turnLo = 0, deep = 0, w = 0,
			}
			if sj then
				two = true
				local knee: Vector3 = sj.p
				l.knee = knee
				l.L1 = math.max(0.05, sqrt((knee.Y - hip.Y) ^ 2 + (knee.Z - hip.Z) ^ 2))
				l.L2 = math.max(0.05, sqrt((f.Y - knee.Y) ^ 2 + (f.Z - knee.Z) ^ 2))
				l.up0 = atan2(hip.Z - knee.Z, hip.Y - knee.Y)
				l.lo0 = atan2(knee.Z - f.Z, knee.Y - f.Y)
				local off = l.up0 - atan2(hip.Z - f.Z, hip.Y - f.Y)
				l.bend = if HORSE[species] then (if front then 1 else -1) elseif math.abs(off) < 0.03 then (if front then -1 else 1) else math.sign(off)
				lo[shin] = l
			else
				l.L1 = math.max(0.05, sqrt((f.Y - hip.Y) ^ 2 + (f.Z - hip.Z) ^ 2))
				l.up0 = atan2(hip.Z - f.Z, hip.Y - f.Y)
			end
			local foot0 = if sj then shin else i
			local out = math.abs(offsets[foot0].Position.X) + parts[foot0].Size.X / 2 - math.abs(hip.X)
			if #tag == 2 and out > 0.8 * (hip.Y - f.Y) then
				l.out, l.L1, l.L2, splayed = out, out, 0, splayed + 1
			end
			table.insert(limbs, l)
			up[i] = l
			sum += if l.heel then 0.16 * h else l.L1 + l.L2
			-- the foot's outer edge, not its middle: a rolled fat foot (Day 11 pets) dips its edge first
			frontZ, backZ = math.min(frontZ, f.Z), math.max(backZ, f.Z)
			wide = math.max(wide, math.abs(f.X) + parts[if sj then shin else i].Size.X / 2)
			l.toe = math.min(0.42 * parts[foot0].Size.Z, 0.16 * h, 0.4 * (hip.Y - f.Y))
		end
	end
	for _, l in limbs do
		for _, o in limbs do
			if o ~= l and o.front == l.front and o.side ~= l.side then
				l.wz = if o.fy < l.fy - 0.05 * h then o.fz elseif l.fy < o.fy - 0.05 * h then l.fz else (l.fz + o.fz) / 2 -- one is drawn lifted: where the other stands
			end
		end
	end
	local n = #limbs
	local P = Bodies.Of(species, n)
	local frontY, backY = h, h -- the lower front and hind foot at rest: one paw may be raised, a pair in the air hangs
	for _, l in limbs do
		if l.front then
			frontY = math.min(frontY, l.fy)
		else
			backY = math.min(backY, l.fy)
		end
	end
	local low, flipper = math.min(frontY, backY), false
	for _, l in limbs do
		l.wy = low
		local pair = if l.front then frontY else backY
		l.lone = pair < low + 0.05 * h and l.fy > low + 0.006 * h -- (a pair that hangs, as of one that sits up, goes on hanging)
		local long = math.abs(l.fz - l.hip.Z)
		if l.lone and l.L2 == 0 and long > l.hip.Y - l.fy then -- a flipper that lies behind it turns about its root: its tip comes down further than its middle
			flipper = true
			l.wy = l.fy - (l.fy - low) * long / (long + parts[l.up].Size.Z / 2)
		end
	end
	local hangs = (frontY < h and frontY > 0.05 * h) or (backY < h and backY > 0.05 * h)
	-- the parts decide where it is at home, whatever the table says: without legs it hovers or lies on the ground, with legs and no wings it
	-- walks, with both it does either
	local home, wings = P.Home, byName.WingL ~= nil or byName.WingFL ~= nil
	if n == 0 then
		home = if home == "ground" then "ground" else "hover"
	elseif hangs and home ~= "ground" then
		home = "hover" -- modelled in the air: it never stands
	elseif not wings then
		home = "ground"
	elseif home == "hover" then
		home = "both"
	end
	local G = Bodies.Gaits
	local walk, run = G[P.Walk], G[P.Run]
	local side = n >= 4 and splayed >= n / 2
	if n > 4 then
		walk = if n == 6 then G.scuttle6 else G.scuttle
		run = walk
	end
	for _, l in limbs do
		l.out = if side then math.max(l.out, 0.5 * sum / n) else 0
	end
	if n == 2 and walk.legs.FL then -- the body decides: on two legs a four-legged gait would move both feet at once
		walk, run = G.stride, G.stride
	elseif n > 2 and walk.legs.L then
		walk, run = G.pad, G.trot
	end
	local L = if n > 0 then sum / n else 0.35 * h
	-- how far the body comes down so that its legs reach the ends of their steps; one on stilts takes shorter steps instead of going down on its knees
	local sink: { [Gait]: number }, fit: { [Gait]: number } = {}, {}
	for _, g in { walk, run } do
		local part, most = 1.1, 1e9
		while most > (if n == 2 then 0.07 else 0.13) * L and part > 0.45 do
			part -= 0.1
			most = 0
			for _, l in limbs do
				if l.L2 > 0 and not g.hop and l.out == 0 and l.fy < l.wy + 0.05 * h then -- (one drawn lifted is shorter: its hip gives the rest)
					for _, e in { -0.5, 0.5 } do
						local dz = l.hip.Z - (l.wz - e * g.reach * part * L)
						local full = 0.985 * (l.L1 + l.L2)
						most = math.max(most, l.hip.Y - l.wy - sqrt(math.max(0, full * full - dz * dz)))
					end
				end
			end
		end
		sink[g], fit[g] = most, part
	end
	return {
		-- 2027-01-01 (owner: "floating on their feet instead of being planted"): where a tail, a wing or a belly is drawn lower than the feet, the ground is under the feet all the same
		ground = if n == 0 or home == "hover" then 0 else clamp(low, -0.04 * h, 0.06 * h), down = 0, pawAt = 4 + 5 * math.random(), paw = -1,
		species = species, h = h, plan = P, limbs = limbs, up = up, lo = lo, L = L, sink = sink, fit = fit,
		legs = if n == 0 then 0 elseif side then 5 elseif two then 4 elseif n >= 4 then 3 else 2,
		frontZ = frontZ, backZ = backZ, wide = wide, belly = if bodyI then math.max(0, offsets[bodyI].Position.Y - parts[bodyI].Size.Y / 2) else 0,
		home = home, walk = walk, run = run, fly = if n == 0 and P.Fly ~= "float" then "swim" else P.Fly,
		ds = 0, dyaw = 0, fast = false, stride = nil, air = 0, flown = 0, sit = 0, loose = false, calm = false, look = false, lookY = 0, lookP = 0,
		g = walk, old = walk, mix = 1, ph = 0, seed = math.random() * 10, w = 0, k = 0, turn = 0, v = 0, sitW = 0, lieW = 0, looseW = 0,
		acc = 0, was = 0, bx = 0, by = 0, bz = 0, jolt = 0, flap = 0, flapV = 0, power = 0, stroke = math.random() * PI2, squash = 1, lastY = 0,
		sy = 0, vy = 0, sr = 0, vr = 0, sp = 0, vp = 0, lx = 0, vx = 0, live = 0.35, gallop = math.random(), rest = 1, restAt = 0, phWas = 0, beat = math.random(), glide = 0, beats = 0,
		lean = 0, perk = 0, nuz = 0, wantLean = 0, wantPerk = 0, wantNuz = 0, poseSec = 0.4, leanDeg = (SOLE[species] or NONE)[4] or if flipper then 1 else 28, sole = SOLE[species] or NONE, hopT = -1,
	} :: any
end

function M.Stride(a: Actor, fast: boolean): number
	local g = if fast then a.run else a.walk
	return if g.hop then 1.1 * math.max(a.L, 0.3 * a.h) / g.duty * g.reach else g.reach * a.fit[g] * a.L / g.duty
end

-- a leg of the far twin, which is one piece without a knee, after so many studs of its way
function M.Afar(a: Actor, l: Limb, walked: number): CFrame
	local f, up = footAt(a.walk, (walked / M.Stride(a, false) - (a.walk.legs[l.key] or 0)) % 1)
	f *= a.fit[a.walk]
	if l.out > 0 then
		return CFrame.Angles(0, l.side * math.atan(f * a.L / l.out), 0.5 * l.side * up)
	end
	return CFrame.new(0, 0.6 * up * a.L, 0) * CFrame.Angles(math.atan(f), 0, 0)
end

-- how fast the pet walks (or flies) by itself; longer legs step slower
function M.Speed(a: Actor, fast: boolean): number
	if a.air > 0.5 or a.home == "hover" then
		return (if fast then 8 else 4.5) * sqrt(a.h / 4) * a.plan.Tempo
	end
	local g = if fast then a.run else a.walk
	return M.Stride(a, fast) * g.cad * a.plan.Tempo / sqrt(math.max(0.4, a.L) / 1.5)
end

-- a one-part leg's own turn while the pet hops
local function hopTurn(g: Gait, l: Limb, p: number): number
	if p < g.duty then
		return 0
	end
	local u = (p - g.duty) / (1 - g.duty)
	if l.heel then -- the foot rolls off its toes, then comes round to land flat
		return if u < 0.5 then -rad(48) * sin(PI2 * u) else -rad(14) * sin(PI2 * u)
	elseif l.key == "L" or l.key == "R" then
		return -rad(38) * sin(PI * u)
	end
	return -rad(34) * sin(PI2 * u) -- front legs fold back off the ground, then reach for it
end

-- a leg in the air
local function airTurn(a: Actor, l: Limb, now: number): (number, number)
	local t = now + a.seed
	local at = (if l.front then 0 else 0.5) + (if l.side > 0 then 0 else 0.12)
	if a.fly == "fly" then
		local s = rad(4) * sin(PI2 * (0.5 * t + at))
		if l.L2 == 0 then
			return -rad(46 + 14 * a.v) + s, 0
		end
		if l.front and #a.limbs > 2 then -- drawn up under the chest
			return (if l.bend > 0 then rad(34) else -rad(30)) + s, -l.bend * rad(66)
		end
		return -rad(38 + 22 * a.v) + s, -l.bend * rad(40 - 24 * a.v) -- the faster, the longer they lie behind it
	elseif a.fly == "gallop" then
		local amp = if a.home == "air" then 18 else 24
		return rad(amp) * sin(PI2 * (a.gallop + at)), if l.L2 == 0 then 0 else -l.bend * rad(16) * (1 + sin(PI2 * (a.gallop + at) + 1.9))
	end
	return rad(12) * sin(PI2 * (0.8 * t + at)), if l.L2 == 0 then 0 else -l.bend * rad(14)
end

function M.Pose(a: Actor, name: string, seconds: number?)
	a.poseSec = math.max(0.05, seconds or 0.4)
	if name == "hop" then
		a.hopT = 0
		return
	end
	a.wantLean = if name == "lean" then 1 else 0
	a.wantPerk = if name == "perk" then 1 else 0
	a.wantNuz = if name == "nuzzle" then 1 else 0
	a.sit = if name == "sit" then 1 else 0
end

local HOP = 0.5 -- seconds of one hop on the spot

function M.Step(a: Actor, dt: number, now: number): CFrame
	dt = math.max(dt, 1e-3)
	local sdt = math.min(dt, 0.05)
	local P = a.plan
	local H, L, t = a.h, a.L, now + a.seed
	local air = smooth(clamp(a.air, 0, 1))
	local ds = if a.calm then 0 else a.ds -- < 0: it goes backwards
	a.turn += (clamp(a.dyaw / dt, -6, 6) - a.turn) * math.min(1, dt * 8)
	local moving = math.abs(ds) > 1e-5
	local spins = not moving and not a.calm and math.abs(a.turn) > 0.4
	local speed = math.abs(ds) / dt
	a.v += ((if moving then math.min(1, speed / 6) else a.flown) - a.v) * math.min(1, dt * 5)
	local own = M.Speed(a, false)
	a.acc += (clamp((speed - a.was) / dt / (3 * own), -1.5, 1.5) - a.acc) * math.min(1, dt * 10)
	a.was = speed

	-- the step cycle
	local g: Gait = if a.fast then a.run else a.walk
	if a.w <= 0 then
		a.g, a.old, a.mix, a.ph = g, g, 1, a.ph
		if moving then
			a.vy -= 0.5 * P.Acc * H -- it gathers itself before it goes
		end
	elseif g ~= a.g then
		a.old, a.g, a.mix = a.g, g, 0
	end
	a.mix = math.min(1, a.mix + dt / 0.25)
	a.w = clamp(a.w + (if moving or spins then dt / 0.22 else -dt / 0.3), 0, 1)
	a.k += ((if moving then 1 else 0.22) - a.k) * math.min(1, dt * 12)
	local stride = a.stride or M.Stride(a, a.fast)
	local reach = a.k * stride / M.Stride(a, a.fast)
	local over = speed / stride / 3.4 -- no legs faster than 3.4 cycles a second: longer steps instead, then some slide
	if over > 1 then
		stride *= over
		reach *= math.min(1.5, over)
	end
	a.ph = (a.ph + (if moving then ds / stride else math.abs(a.turn) * dt)) % 1
	local walks = smooth(a.w)
	local w = walks * (1 - air)
	a.live += ((if moving then 1 else 0.35) - a.live) * math.min(1, dt * 9)
	local lively = a.live
	local x, y, z, pitch, roll, yaw = 0, 0, 0, 0, 0, 0
	g = a.g

	-- the feet that are down carry the body
	local up, crouch = 0, 0
	if g.hop then
		local lift, turn, ahead, deep = hopAt(g, a.ph)
		y += lift * H * w * lively
		pitch += turn * w * lively
		z = if moving then -ahead * stride * w else 0
		up, crouch = lift / (g.bob or 0.25), deep
		y -= 0.16 * L * math.max(deep, 0) * w * lively
		if a.ph < a.phWas then
			a.vy -= 2.5 * P.Settle * H * w -- it lands
		end
	elseif #a.limbs > 0 then
		local side, front, hind, ahead = 0, 0, 0, 0
		for _, l in a.limbs do
			local q = (a.ph - (g.legs[l.key] or 0)) % 1
			local limp = P.Limp == "Leg" .. l.key
			if math.abs(q - l.q) > 0.5 and w > 0.3 then -- it comes down (or, on the way back, goes up): the body sinks onto it
				local much = lively * (if limp then 2.2 else 1) / (if #a.limbs > 4 then 2 else 1)
				a.vy -= 2.5 * P.Settle * H * much
				a.vr -= rad(3 * P.Rock) * l.side * much
				a.vp += rad(1.6 * P.Rock) * (if #a.limbs < 4 then -1 elseif l.front then -1 else 1) * much
			end
			l.q = q
			local fwd, lift = footAt(g, q)
			local m = if q < g.duty then sin(PI * q / g.duty) else 0
			if a.mix < 1 and not a.old.hop then
				local f1, l1 = footAt(a.old, (a.ph - (a.old.legs[l.key] or 0)) % 1)
				f1 *= a.fit[a.old] / a.fit[g]
				fwd, lift = f1 + (fwd - f1) * a.mix, l1 + (lift - l1) * a.mix
			end
			if limp then
				lift *= 0.45
			end
			l.m = m
			side += l.side * m
			if l.front then
				front = math.max(front, m)
			else
				hind = math.max(hind, m)
			end
			ahead += l.side * fwd / g.reach * (if #a.limbs == 2 or l.front then 1 else 0.4)
			fwd *= a.fit[g]
			l.tz, l.ty = fwd * L * reach * w, math.min(lift * P.Lift * L, 1.2 * l.L1 + 0.1 * L) * w * lively * (if l.front and l.bend < 0 then 0.75 else 1) -- an elbow that bends back lifts the toes
			l.shift, l.rise = P.Shift * fwd * L * reach * w, P.Rise * H * (m - 0.35) * w
		end
		if #a.limbs == 2 then
			up = math.max(front, hind) * 2 - 1
			pitch += rad(P.Pitch) * up * w * lively
		else
			up = front + hind - 1
			pitch += rad(P.Pitch) * (front - hind) * w * lively
			side *= 0.5
		end
		y += P.Bob * H * up * w * lively
		x += P.Sway * H * side * w * lively
		roll -= rad(P.Roll) * side * w * lively
		yaw += rad(P.Yaw) * ahead * w * lively
		y -= (a.sink[a.old] + (a.sink[g] - a.sink[a.old]) * a.mix) * w * a.k + P.Low * H * w
	elseif a.home == "ground" then
		y += 0.004 * H * sin(PI2 * 2 * a.ph) * w
	end
	a.phWas = a.ph

	-- what springs in it: the footfalls, setting off and stopping, the weight that goes from foot to foot while it stands
	local still = (1 - w) * (1 - air) * (1 - smooth(a.sitW))
	if not a.calm then
		a.sy, a.vy = spring(a.sy, a.vy, 0, P.Quick, P.Damp, sdt)
		a.sr, a.vr = spring(a.sr, a.vr, 0, P.Quick * 0.8, P.Damp, sdt)
		a.sp, a.vp = spring(a.sp, a.vp, rad(12 * P.Acc) * a.acc * (1 - air) + rad(P.Chest) * (1 - 0.5 * w), P.Quick * 0.7, 0.5, sdt)
		a.restAt -= dt
		if a.restAt <= 0 then
			a.rest, a.restAt = -math.sign(a.rest) * (0.5 + 0.5 * math.random()), if a.film then 1.5 + 2 * math.random() else 2.6 + 4.5 * math.random()
		end
		a.lx, a.vx = spring(a.lx, a.vx, a.rest, 3.2, 0.7, sdt)
		local breath = sin(t * 1.9 / sqrt(math.max(0.6, H / 6)))
		y += a.sy + (if a.film then 0.014 else 0.009) * H * breath * still
		roll += a.sr
		pitch += a.sp + rad(if a.film then 1.7 else 0.8) * breath * still
		if #a.limbs > 0 and a.legs ~= 5 then
			x += 0.02 * H * a.lx * still
			roll -= rad(2.3) * a.lx * still
			yaw += rad(1.8) * a.lx * still
		end
		-- a turn: it leans into it, and the chest comes after the head
		roll += clamp(a.turn * (0.02 + 0.05 * a.v), -0.13, 0.13) * w
		yaw -= clamp(a.turn * 0.06, -0.14, 0.14) * w
	end

	-- sitting and lying down
	a.sitW = toward(a.sitW, if a.sit >= 1 then 1 else 0, dt / 0.5)
	a.lieW = toward(a.lieW, if a.sit >= 2 then 1 else 0, dt / 0.6)
	local sit, lie = smooth(a.sitW) * (1 - air), smooth(a.lieW) * (1 - air)
	local drop = 0
	if a.legs == 4 and #a.limbs >= 4 then
		drop = L * 0.42 * sit
		z += 0.1 * L * sit * (1 - lie)
		pitch += rad(14) * sit * (1 - lie)
		drop += (math.max(drop, math.min(0.8 * L, a.belly - 0.02 * H)) - drop) * lie
	elseif a.legs == 3 then -- up on the hind feet
		pitch += rad(11) * sit
		y += sin(rad(11) * sit) * a.backZ
	elseif a.legs == 2 or a.legs == 4 then
		drop = 0.3 * L * sit
		pitch -= rad(6) * sit
	end
	y -= drop

	-- the wings' beat: fast down, slow up; a big one glides now and then on its way
	local W, swims = P.Wing, a.fly == "swim" or #a.limbs == 0
	if air > 0 then
		local hz = clamp(0.42 * sqrt(4 / H) * 2.5, 0.5, 2) * W.hz * (1 + 0.25 * a.v)
		local want = 1
		if a.glide > 0 then
			a.glide -= dt
			want = 0.06
		end
		a.power += ((if a.calm then 0.25 else want) - a.power) * math.min(1, dt * 5)
		local b = a.beat + hz * dt
		if b >= 1 then
			a.beats += 1
			if a.glide <= 0 and W.glide > 0 and a.v > 0.3 and a.beats > 2 + 5 * math.random() and math.random() < W.glide then
				a.glide, a.beats = 0.8 + 1.6 * W.glide * math.random() * sqrt(H / 8), 0
			end
		end
		b %= 1
		a.beat = b
		a.gallop += (1.1 + 0.8 * a.v) * dt
		local f, v = 0, 0
		if b < 0.38 then
			f, v = cos(PI * b / 0.38), -sin(PI * b / 0.38) * 1.3
		else
			f, v = -cos(PI * (b - 0.38) / 0.62), sin(PI * (b - 0.38) / 0.62) * 0.8
		end
		a.flap, a.flapV = f, v
		if not a.calm then
			local heavy = a.fly == "lumber" and 1.6 or 1
			y += (0.035 * H * sin(1.3 * t / sqrt(H / 8)) - 0.024 * H * heavy * sin(PI2 * b + 0.9) * a.power * (if swims then 0 else 1)) * air
			pitch += (rad(2.5) * heavy * sin(PI2 * b - 0.3) * a.power * (if swims then 0 else 1)) * air
			roll += rad(1.6) * heavy * sin(0.9 * t) * air
		end
		pitch -= rad(8) * a.v * air
		roll += clamp(a.turn * 0.24, -0.4, 0.4) * air
		yaw -= clamp(a.turn * 0.08, -0.16, 0.16) * air
	else
		a.flap, a.flapV, a.power, a.beats = 0, 0, 0, 0
	end
	-- the swimmers' wave: it starts at the head and grows down the body
	local S = P.Swim
	a.stroke = (a.stroke + PI2 * S.hz * (0.5 + 0.9 * a.v) * dt) % PI2
	if #a.limbs == 0 and not a.calm then
		local much = rad(S.body) * (0.45 + 0.55 * a.v)
		if a.home == "ground" then
			yaw += 0.5 * much * sin(a.stroke) * w
		elseif S.tall > 0 then
			pitch += much * sin(a.stroke)
			y += 0.022 * H * sin(a.stroke + 1.3)
		else
			yaw += much * sin(a.stroke)
			roll += 0.5 * much * sin(a.stroke + 1)
		end
	end

	-- poses
	local ps = dt / a.poseSec
	a.lean, a.perk, a.nuz = toward(a.lean, a.wantLean, ps), toward(a.perk, a.wantPerk, ps), toward(a.nuz, a.wantNuz, ps)
	local lean, perk, nuz = smooth(a.lean), smooth(a.perk), smooth(a.nuz)
	local tuck = 0
	if a.hopT >= 0 then
		a.hopT += dt
		local u = a.hopT / HOP
		if u >= 1 or a.calm then
			a.hopT = -1
		else
			local arc = 4 * u * (1 - u)
			y += 0.3 * H * arc
			pitch += rad(8) * cos(PI * u) * math.min(1, arc * 3)
			tuck = math.min(1, arc * 2)
		end
	end
	local body = CFrame.new(x, y, z) * CFrame.Angles(pitch, yaw, roll)
	if lean > 0 then
		local deg = -rad(math.min(a.leanDeg, if a.legs == 5 then 3 elseif #a.limbs >= 4 then 6 else 8)) * lean -- (28 degrees put the feet of most into the ground, and the chin of a low one)
		local about = if air > 0.5 then CFrame.new(0, 0.5 * H, 0) else CFrame.new(0, 0, a.frontZ)
		body = about * CFrame.Angles(deg, 0, 0) * about:Inverse() * body
		pitch += deg
	end
	if nuz > 0 then
		body *= CFrame.Angles(-rad(if a.legs == 5 then 2 elseif a.leanDeg < 6 then 1 else 3) * nuz, 0, 0)
	end

	-- a pet without legs squashes and stretches instead
	if a.legs == 0 and a.home == "ground" then
		local q = if g.hop and w > 0 then 0.16 * math.max(up, 0) - 0.16 * math.max(crouch, 0) else 0.055 * sin(PI2 * a.ph) -- a snail draws itself together and stretches
		a.squash = (1 + (if a.calm then 0 else q * w + clamp(2 * a.sy / H, -0.12, 0.12))) * (1 - 0.22 * sit)
	end

	-- the legs
	a.looseW = toward(a.looseW, if a.loose then 1 else 0, dt * 7)
	local free = math.max(air, smooth(a.looseW), tuck)
	-- a paw that is drawn lifted stands on the ground like the others, and is lifted again now and then, for a moment (a model's raised paw that never came down read as a toy)
	a.pawAt -= dt
	if a.pawAt <= 0 then
		a.paw, a.pawAt = if a.film then -1 else 0, 6 + 6 * math.random() -- (in a film all its feet stay on the ground)
	end
	a.paw = if a.paw >= 0 and a.paw < 1 then a.paw + dt / 0.8 else -1
	local stood = 1 - (if a.paw >= 0 and not a.calm then sin(PI * clamp(a.paw, 0, 1)) ^ 0.7 else 0)
	local deep = a.ground * (1 - air)
	a.down = deep
	for _, l in a.limbs do
		local own_ = if g.hop and w > 0 then hopTurn(g, l, a.ph) * w * lively else 0
		if g.hop then
			l.tz, l.ty, l.shift, l.rise, l.m = 0, 0, 0, 0, 0
		end
		if lie > 0 then
			l.tz += (if l.front then 0.6 else 0.15) * L * lie
		end
		-- over its heel as it comes down, over its toes as it leaves
		-- (toes up: its heel would go into the ground, and a forepaw has hardly any behind the leg; toes down: the toes)
		l.roll += ((if l.tilt > 0 then (if l.front then 0.4 else 0.8) else -1) * sin(clamp(l.tilt, -0.7, 0.7)) * l.toe * (1 - air) - l.roll) * math.min(1, dt * 14)
		local set = if l.lone then math.max(w, stood) else w
		l.ty += l.fy + (l.wy - l.fy) * set + l.roll + (l.sole + ((a.sole :: any)[3] or 0) * a.h * lean) * (1 - air) - deep
		l.tz = l.fz + (l.wz - l.fz) * set - l.tz
		l.deep, l.w = deep, w
		l.free, l.a, l.b, l.quick = free, 0, 0, 1 - math.exp(-26 * dt)
		if g.hop and w > 0 then
			local planted = if a.ph < g.duty then smooth(clamp((lively - 0.4) / 0.5, 0, 1)) else 0 -- its feet stay where they came down, the body is held over them
			l.free = math.max(free, w * (1 - planted))
			l.a = own_
			l.tz += (l.fz + z - l.tz) * planted
		elseif l.heel and sit > 0 then
			l.free = math.max(free, sit) -- goes with the body
		elseif #a.limbs == 2 and sit > 0 then
			l.free = math.max(free, sit)
			l.a = rad(44) * sit
		end
		if air > 0 then
			local ua, ub = airTurn(a, l, now)
			if a.calm then
				ua, ub = ua * 0.3, ub * 0.3
			end
			l.a += (ua - l.a) * air
			l.b += (ub - l.b) * air
		end
		if tuck > 0 and air <= 0 then
			l.a += (if l.front then rad(24) else -rad(30)) * tuck
			l.b -= l.bend * rad(50) * tuck
		end
	end

	a.jolt = clamp((y - a.lastY) / dt / H, -3, 3)
	a.lastY, a.bx, a.by, a.bz = y, pitch, yaw, roll
	a.perkW, a.nuzW, a.sits = perk, nuz, sit
	return CFrame.new(0, -deep, 0) * (if a.calm and air <= 0 and lean <= 0 and sit <= 0 then IDENT else body)
end

-- the hip and knee turns that put the foot where it is wanted; body = the parent part's frame, so the foot stays where it is while the body moves
function M.Solve(l: Limb, body: CFrame)
	if l.free >= 1 then
		l.ua += (l.a - l.ua) * l.quick
		l.ub += (l.b - l.ub) * l.quick
		l.turn, l.turnLo = if l.out > 0 then CFrame.Angles(0, 0, -0.25 * l.side) * CFrame.Angles(0.5 * l.ua, 0, 0) else CFrame.Angles(l.ua, 0, 0), if l.out > 0 then 0 else l.ub
		return
	end
	local p = body:PointToObjectSpace(Vector3.new(l.fx, l.ty, l.tz))
	local hip = l.hip + Vector3.new(0, l.rise, -l.shift)
	local k = 1 - l.free
	if l.out > 0 then -- round the hip, to wherever its foot stands; what it is too short or too long, the hip gives
		local from, to = Vector3.new(l.fx, l.fy, l.fz) - l.hip, p - hip
		local axis = from:Cross(to)
		local s = axis.Magnitude
		local turn = if s > 1e-4 then CFrame.fromAxisAngle(axis / s, atan2(s, from:Dot(to)) * k) else IDENT
		l.turn = turn + (to - (turn * from)) * k + (hip - l.hip)
		l.turnLo = 0
		return
	end
	if l.heel then
		l.turn = CFrame.Angles(l.a * l.free - 1.2 * (l.ty + l.deep - l.fy), 0, 0) + (p - Vector3.new(l.fx, l.fy, l.fz)) * k -- toes down while the foot is up
		l.turnLo = 0
		return
	end
	-- aside first: the leg stays over its foot while the body rocks and sways
	local dy, dz = math.max(hip.Y - p.Y, 0.3 * (l.L1 + l.L2)), hip.Z - p.Z -- a foot lifted as high as the hip would throw the leg over
	local aside = clamp(atan2(p.X - hip.X, dy) - atan2(l.fx - l.hip.X, l.hip.Y - l.fy), -0.5, 0.5)
	local base = atan2(dz, dy)
	local ua, ub, off = 0, 0, 0
	local far = sqrt(dy * dy + dz * dz)
	if l.L2 == 0 then
		ua = base - l.up0
		off = clamp(far - l.L1, -0.4 * l.L1, 0.4 * l.L1) -- a leg without a knee: what it is too short or too long, the hip gives inside the body
	else
		local L1, L2 = l.L1, l.L2
		local d = clamp(far, math.abs(L1 - L2) + 0.02, L1 + L2 - 0.005)
		local up = base + l.bend * acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1))
		local lo = up - l.bend * (PI - acos(clamp((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1)))
		-- a foot is one piece with its shin: a shin that leans much would stand on its heel or its toes. So it leans no more than a foot rolls,
		-- and the hip slides for it inside the body, as a shoulder blade does
		local lean = lo - l.lo0
		local up_ = 0.32 * clamp((l.ty + l.deep - l.wy - l.roll) / l.L1, 0, 0.8)
		local nose = math.asin(clamp(body.LookVector.Y, -1, 1)) -- against the ground, not against a body that leans or bows
		local want = clamp(lean + nose, -rad(4 + 12 * l.w) - 3 * up_, rad(4 + 7 * l.w)) - nose -- (standing, a foot lies flat)
		-- the knee over such a shin; it stays below the hip, or a high step would throw the thigh over (a spider's is above it anyway)
		local least = math.min(0.4, cos(l.up0) - 0.1) * L1
		local kx, ky = p.Z + L2 * sin(l.lo0 + want), p.Y + L2 * cos(l.lo0 + want)
		local slide = math.abs(sqrt((hip.Z - kx) ^ 2 + (hip.Y - ky) ^ 2) - L1)
		local most = (0.36 + 0.6 * up_) * L1
		lo = l.lo0 + lean + (want - lean) * (if slide > most then most / slide else 1)
		kx, ky = p.Z + L2 * sin(lo), p.Y + L2 * cos(lo)
		local gx, gy = hip.Z - kx, math.max(hip.Y - ky, least)
		up = atan2(gx, gy)
		base, off = up, sqrt(gx * gx + gy * gy) - L1
		up = l.up0 + (up - l.up0 + PI) % PI2 - PI
		ua, ub = up - l.up0, (lo - up) - (l.lo0 - l.up0)
	end
	-- no joint snaps: where the knee would jump from one side to the other it takes a few frames, the foot keeps its place all the same
	local f = l.free
	l.tilt = ua + ub + math.asin(clamp(body.LookVector.Y, -1, 1))
	l.ua += (ua + (l.a - ua) * f - l.ua) * l.quick
	l.ub += (ub + (l.b - ub) * f - l.ub) * l.quick
	local turn = CFrame.Angles(l.ua, 0, 0)
	if math.abs(aside * k) > 0.01 then
		turn = CFrame.Angles(0, 0, aside * k) * turn
	end
	local move = Vector3.new(0, l.rise - off * cos(base), -l.shift - off * sin(base)) * k
	l.turnLo = l.ub
	if f <= 0 then -- and exactly there: a foot on the ground does not slide
		local gx, gy, gz = l.fx - l.hip.X, l.fy - l.hip.Y, l.fz - l.hip.Z
		if l.L2 > 0 then -- the shin about the knee
			local c, s, kn = cos(l.ub), sin(l.ub), l.knee
			local y, z = l.fy - kn.Y, l.fz - kn.Z
			gy, gz = y * c - z * s + kn.Y - l.hip.Y, y * s + z * c + kn.Z - l.hip.Z
		end
		local miss = p - (turn * Vector3.new(gx, gy, gz) + l.hip + move)
		local much = miss.Magnitude
		move += if much > 0.8 * l.L1 then miss * (0.8 * l.L1 / much) else miss
	end
	l.turn = turn + move
end

return M
