--!strict
-- PetLife (Day 21, qa/canvas/15-pet-animations): the boards' life layer on the sculpted rigs. A port of the storyboard
-- engine (tools/pet_anim/lib.js Pet, verbs.js): every joint is a spring with its own rate, so nothing moves on one shared
-- sine; breath, saccades, weight shifts and blinks run on their own clocks; the eyes lead and the body follows.
-- Blinks show the eyelids (LidL / LidR, built hidden on Day 21) scaled down from their top edge.
--   PetLife.Map(rig)                       life role per joint (body, head, ears, tails, wings, legs, accessory, lids)
--   PetLife.New(rig, species, rarity, seed) -> actor
--   actor:Begin()                          drives back to rest; call once a step before the verbs
--   actor:Update(dt)                       springs, life clock, lids
--   PetLife.V.<verb>(actor, ...)           the boards' motion vocabulary
--   PetLife.JointCF(actor, rig, j)         local pose of one joint (pivot space, about its hinge); nil = not a life joint
--   PetLife.BodyDelta(actor, rig)          the body joint's whole delta (breath, poses, rolls) in pivot space
--   PetLife.RootCF(actor)                  the pet's own offset over its place (lift, hover, spin, moves)
--   actor:Visit()                          the Angel Capybara's bird comes to sit on its head (in a pen it comes by itself)
-- An actor works in the boards' frame and units: the pet faces +Z, +X is its left, it stands 3 studs tall (k converts
-- to the model). The model faces -Z, so positions and the X and Z turns change sign on the way out (JointCF, RootCF).
local PetLife = {}

local TAU, DEG = 2 * math.pi, math.pi / 180
local IDENT = CFrame.new()

local function clamp(x: number, a: number?, b: number?): number
	local lo, hi = a or 0, b or 1
	return if x < lo then lo elseif x > hi then hi else x
end
local function lerp(a: number, b: number, t: number): number
	return a + (b - a) * t
end
local function span(t: number, a: number, b: number): number
	return clamp((t - a) / (b - a))
end
local function sm(x: number): number
	x = clamp(x)
	return x * x * (3 - 2 * x)
end
local function bump(u: number): number
	return if u <= 0 or u >= 1 then 0 else math.sin(math.pi * u)
end
local function wrapA(a: number): number
	a = (a + math.pi) % TAU
	return a - math.pi
end
local function ezOut(u: number): number
	return 1 - (1 - clamp(u)) ^ 3
end
local function ezIn(u: number): number
	return clamp(u) ^ 3
end
local function ezIo(u: number): number
	u = clamp(u)
	return if u < 0.5 then 4 * u * u * u else 1 - (-2 * u + 2) ^ 3 / 2
end
local function hold(u: number, a: number, b: number, e: number?): number
	local w = e or 0.12
	return math.min(sm(span(u, a, a + w)), 1 - sm(span(u, b - w, b)))
end
PetLife.E = { clamp = clamp, lerp = lerp, span = span, sm = sm, bump = bump, wrapA = wrapA, out = ezOut, inn = ezIn, io = ezIo, hold = hold }

-- springs: { frequency Hz, damping ratio } (lib.js SPR)
local SPR: { [string]: { number } } = {
	hy = { 3.2, 0.62 }, hp = { 3.2, 0.62 }, hr = { 2.6, 0.5 }, face = { 0.9, 0.92 }, bp = { 2.4, 0.6 }, br = { 2.4, 0.55 },
	sq = { 4.6, 0.34 }, earL = { 4.2, 0.3 }, earR = { 4.2, 0.3 }, flick = { 3.5, 0.35 }, ty = { 2.4, 0.34 }, tp = { 2.4, 0.42 },
	wing = { 3, 0.42 }, aX = { 1.7, 0.26 }, aZ = { 1.7, 0.26 }, aY = { 1.8, 0.3 }, lidL = { 9, 1 }, lidR = { 9, 1 },
	sit = { 2.2, 0.9 }, lie = { 1.4, 0.95 }, bow = { 3, 0.75 }, rear = { 2.6, 0.62 }, lev = { 1.4, 0.85 }, jaw = { 6, 0.55 },
	tails = { 2, 0.45 }, perk = { 4.5, 0.34 }, wl = { 3, 0.45 }, wr = { 3, 0.45 },
}
-- the cheap layer (PERF board: the next 4 near pets) keeps only these on springs; the rest follow their targets
local CHEAP = { hy = true, hp = true, lidL = true, lidR = true, sq = true, lev = true }

local function blinkC(u: number): number
	return if u < 0.07 then u / 0.07 elseif u < 0.11 then 1 elseif u < 0.23 then 1 - (u - 0.11) / 0.12 else 0
end

-- body families (scenes/families.js); the sculpts' own part names decide the rest
local BUGS = { LoomSpider = 1, LeafsailAnt = 1, HerculesBeetle = 1, SunScarab = 1, ScorpioScorpion = 1, StarclawCrab = 1,
	HarlequinShrimp = 1, PhotonMantis = 1, AmbrosiaBee = 1, CloverLadybug = 1, LanternFirefly = 1, ZephyrDragonfly = 1,
	LunaMoth = 1, NovaCaterpillar = 1 }
local SERPENTS = { TeslaEel = 1, SingularitySerpent = 1, CircuitCobra = 1 }
local ROUND = { CloudSlime = 1, HoverBot = 1, OrbitDrone = 1, CoilSnail = 1, WishingStarfish = 1, PlanetOtter = 1,
	AlienJelly = 1, SaucerSquid = 1 }
local HOVERERS = { NectarHummingbird = 1, BlossomSloth = 1 }
-- how a pet on four legs sits: body pitch, front leg swing, hind leg swing, hind shin bend (degrees). SIT_FLAT: the Angel
-- Capybara's legs are too short for that and would hang over the grass; its rump rests on it, the hind feet out in front
local SIT, SIT_FLAT = { -26, -26, 62, -112 }, { -19, -19, 71, 0 }
local ACC = { Halo = 1, Halo2 = 1, Ring = 1, Crown = 1, Star = 1, Crescent = 1, Core = 1 }
local ORB = { Planet = 1, PuffL = 1, PuffR = 1 }

export type Entry = { kind: string, side: number, id: string, n: number, flop: boolean, centre: Vector3, size: Vector3 }

function PetLife.Family(species: string, names: { [string]: boolean }): string
	if BUGS[species] then
		return "bug"
	elseif SERPENTS[species] then
		return "serpent"
	elseif ROUND[species] then
		return "round"
	elseif HOVERERS[species] then
		return "flyer"
	elseif names.LegFL then
		return if names.WingL then "flyer" else "four"
	elseif names.LegL then
		return if names.WingL then "bird" elseif names.ArmL then "biped" else "bird"
	elseif names.FinL or names.Tail2 and not names.Coil then
		return "swim"
	elseif names.ArmL then
		return "biped"
	end
	return "round"
end

-- one entry per joint the life layer poses (rig.life[j.i]); lids are joints too ("lid", side -1 left / 1 right)
function PetLife.Map(rig: any)
	local names: { [string]: boolean } = {}
	for _, p in rig.parts do
		names[p.Name] = true
	end
	local species = rig.model:GetAttribute("SpeciesId")
	local fam = PetLife.Family(if type(species) == "string" then species else "", names)
	local map: { [number]: Entry } = {}
	local lids: { number } = {}
	local legY, bodyI = 0, 0
	local birds: { [string]: BasePart } = {}
	for _, j in rig.joints do
		local part: BasePart = rig.parts[j.i]
		local nm, off = part.Name, rig.offsets[j.i]
		local e: Entry = { kind = "", side = if off.Position.X >= 0 then 1 else -1, id = "", n = 0, flop = j.motion == "flop", centre = off.Position, size = part.Size }
		local legId = string.match(nm, "^Leg([FH][LR])$") or string.match(nm, "^Leg([LR])$")
		local shinId = string.match(nm, "^Shin([FH][LR])$")
		if nm == "Body" then
			e.kind, bodyI = "body", j.i
		elseif nm == "Head" then
			e.kind = "head"
		elseif nm == "Jaw" then
			e.kind = "jaw"
		elseif nm == "Neck" or nm == "Neck2" or nm == "Neck3" then -- a creature's long neck, piece by piece
			e.kind, e.n = "neck", tonumber(string.sub(nm, 5)) or 1
		elseif nm == "EarL" or nm == "EarR" then
			e.kind = "ear"
		elseif nm == "Tail" or nm == "Tail2" or nm == "Tail3" or nm == "TailL" or nm == "TailR" then
			e.kind, e.n = "tail", if nm == "Tail2" then 2 elseif nm == "Tail3" then 3 else 1
			e.id = if nm == "TailL" or nm == "TailR" then "fan" else ""
		elseif nm == "WingL" or nm == "WingR" then
			e.kind = "wing"
		elseif nm == "FinL" or nm == "FinR" then
			e.kind = "fin"
		elseif nm == "ArmL" or nm == "ArmR" then
			e.kind = "arm"
		elseif legId then
			e.kind, e.id = if fam == "bug" then "sleg" else "leg", legId
			if #legId == 2 then
				legY = math.max(legY, (j.p :: Vector3).Y)
			end
		elseif shinId then
			e.kind, e.id = if fam == "bug" then "" else "shin", shinId
		elseif ACC[nm] and (j.motion == "spin" or j.motion == "float" or j.motion == "bob" or j.motion == "orbit") then
			e.kind = "acc"
		elseif ORB[nm] then
			e.kind = "orb"
		elseif string.sub(nm, 1, 4) == "Bird" then -- Bird, BirdWingL, BirdWingR: hidden in the head until it visits
			e.kind, e.id, e.centre = "bird", string.sub(nm, 5), j.p
			birds[nm] = part
			if nm == "Bird" then
				rig.birdI = j.i
			end
		elseif part:GetAttribute("Kind") == "lid" then
			e.kind = "lid"
			table.insert(lids, j.i)
		end
		if e.kind ~= "" then
			map[j.i] = e
		end
	end
	local k = math.max(0.3, rig.h / 3)
	rig.life = map
	rig.tail2 = names.Tail2 == true
	rig.lids = lids
	rig.fam = fam
	rig.k = k -- model studs per board stud
	rig.LH = (if legY > 0 then legY else rig.h * 0.35) / k
	rig.bodyI = bodyI
	rig.birds = if birds.Bird then birds else nil -- the Angel Capybara: a flat sit, folding wings, the bird
	if not rig.size0 then
		local s0 = {}
		for i, p in rig.parts do
			s0[i] = p.Size
		end
		rig.size0 = s0
	end
	return rig
end

-- the actor ----------------------------------------------------------------------------------------------------------
local Actor = {}
Actor.__index = Actor

local function reset(d: any)
	d.hy, d.hp, d.hr, d.look, d.bp, d.br, d.sq, d.perk, d.back = 0, 0, 0, 1, 0, 0, 1, 0, 0
	d.ty, d.tp, d.wag, d.wagHz, d.wing, d.fold, d.flap, d.flapHz = 0, 0, 0, 3, 0, 0, 0, 6
	d.wl, d.wr, d.aX, d.aZ, d.aY, d.aSpin, d.aFlip = 0, 0, 0, 0, 0, 25, 0
	d.lid, d.lidL, d.lidR, d.sit, d.lie, d.bow, d.rear, d.lev, d.jaw, d.tails = 0, -1, -1, 0, 0, 0, 0, 0, 0, 0
	d.y, d.rx, d.ry, d.rz, d.alpha, d.sx = 0, 0, 0, 0, 1, 1
	d.breath, d.breathT, d.blink, d.micro, d.tilt, d.hyAdd, d.hpAdd, d.hrAdd, d.orbit, d.swim = 1, 3.2, 1, 1, 0, 0, 0, 0, 30, 0
	table.clear(d.leg)
end

function PetLife.New(rig: any, species: string, rarity: string, seed: number?): any
	if not rig.life then
		PetLife.Map(rig)
	end
	local R = Random.new(math.floor((seed or math.random(1, 1e6)) * 7919 + 17))
	local sp: { [string]: any } = {}
	local list = {}
	for key, v in SPR do
		local s = { x = 0, v = 0, t = 0, f = v[1], z = v[2], m = 1, key = key }
		sp[key] = s
		table.insert(list, s)
	end
	sp.sq.x, sp.sq.t = 1, 1
	local a = setmetatable({
		rig = rig, fam = rig.fam, species = species, rarity = rarity, R = R, sp = sp, list = list, d = { leg = {} },
		x = 0, z = 0, px = 0, pz = 0, faceT = 0, home = 0, prz = 0, vrz = 0, H = 3, k = rig.k,
		t = 0, bph = R:NextNumber() * TAU, wph = 0, fph = 0, gph = R:NextNumber(), speed = 0, accA = 0, orbA = 0,
		vy = 0, ly = 0, y = 0, br = 0, sac1 = 0, sac2 = 0, nSac = 1 + R:NextNumber() * 2, shift = 0, nShift = 2 + R:NextNumber() * 3,
		nBlink = 0.5 + R:NextNumber() * 1.5, blinks = {}, forced = {}, lidL = 0, lidR = 0, cheap = false, stride = 1.2,
		hover = 0, plants = 0,
		fold = 0, spread = false, wig = 0, wigT = -9, nextWig = 1.5, visit = nil :: number?, from = 1, restT = 0, nextVisit = 3, calm = false, birdCF = nil :: CFrame?, birdUp = 0, birdSeen = 0, heave = 0,
	}, Actor)
	reset(a.d)
	return a
end

function Actor.Begin(self: any)
	reset(self.d)
end

function Actor.Blink(self: any)
	table.insert(self.forced, self.t)
end

-- head yaw / pitch (degrees, against its body) that point the face at a point in the board frame
function Actor.Aim(self: any, px: number, py: number, pz: number): (number, number)
	local f = self.sp.face.x
	local hx, hz, hy = self.x + math.sin(f) * 0.8, self.z + math.cos(f) * 0.8, self.H * 0.72 + self.y
	local yaw = wrapA(math.atan2(px - hx, pz - hz) - f) / DEG
	local pitch = math.atan2(py - hy, math.sqrt((px - hx) ^ 2 + (pz - hz) ^ 2)) / DEG
	return clamp(yaw, -80, 80), clamp(pitch, -40, 45)
end

function Actor.MoveTo(self: any, x: number, z: number, face: boolean?)
	if face and math.abs(x - self.x) + math.abs(z - self.z) > 1e-4 then
		self.faceT = math.atan2(x - self.x, z - self.z)
	end
	self.x, self.z = x, z
end

function Actor.FaceTo(self: any, x: number, z: number)
	self.faceT = math.atan2(x - self.x, z - self.z)
end

-- a model-space point (pivot space of the pet's place, model faces -Z) in the board frame
function Actor.Board(self: any, v: Vector3): (number, number, number)
	local k = self.k
	return -v.X / k, v.Y / k, -v.Z / k
end

-- 2026-12-23: the Angel Capybara, the limited pet of the Release Bundle (tools/art/pets11/bundle.py): its own act. It sits down
-- blissfully while a small bird of blocks comes down through its halo, rests on its head and flies off again
local COME, STAY, GONE = 1.1, 3.9, 4.8 -- seconds into a visit: the bird sits, it takes off, it is out of sight
PetLife.BIRD_GONE = GONE

-- the bird t seconds into its visit; from = the side it comes from (1 / -1), h = the pet's height. Its offset from the place in
-- the head where it hides, how far its wings are raised (radians) and how much of it shows
function PetLife.BirdAt(t: number, from: number, h: number): (CFrame, number, number)
	local leaving = t > STAY
	local side = if leaving then -from else from
	local q = if leaving then span(t, STAY, GONE) ^ 1.5 else (1 - span(t, 0, COME)) ^ 1.6 -- 0 on the head .. 1 far out
	local out = sm(span(q, 0.3, 1)) -- the last third goes straight up and down, through the halo
	local p = span(t, COME, STAY) -- on the head: three small hops to look about, two pecks at a leaf
	local turn = (if leaving then -77 * sm(span(q, 0.1, 0.6)) else 100 * out) * side -- it looks where it flies
		+ 40 * sm(span(p, 0.18, 0.24)) - 70 * sm(span(p, 0.46, 0.52)) + 30 * sm(span(p, 0.76, 0.82))
	local hop = bump(span(p, 0.17, 0.25)) + bump(span(p, 0.45, 0.53)) + bump(span(p, 0.75, 0.83))
	local peck = bump(span(p, 0.32, 0.37)) + bump(span(p, 0.38, 0.43))
	local fly = sm(q / 0.06)
	local at = Vector3.new(side * 1.1 * out, 0.329 + 0.34 * math.min(1, q / 0.35) + 0.5 * out + 0.02 * hop, -0.25 * out)
	local feet = Vector3.new(0, 0.153, 0) * h -- its hinge is the top of its head, it turns on its feet
	local cf = CFrame.new(at * h - feet) * CFrame.fromEulerAnglesYXZ((12 * fly - 28 * peck) * DEG, turn * DEG, 0) * CFrame.new(feet)
	return cf, ((70 + 45 * math.sin(t * 8 * TAU)) * fly + 35 * hop) * DEG, clamp(math.min(t, GONE - t) / 0.15)
end
-- its wing's pose: arm = from the wing's hinge to the bird's
function PetLife.BirdWing(cf: CFrame, up: number, arm: Vector3, side: number): CFrame
	return CFrame.new(cf.Position + arm) * cf.Rotation * CFrame.new(-arm) * CFrame.Angles(0, 0, side * up)
end

function Actor.Visit(self: any)
	if self.rig.birds and not self.visit then
		self.visit, self.from, self.nextVisit = 0, -self.from, self.t + 24
	end
end

-- over what the director asked for this step: its wings lie folded while it stands and open when it glides or flies, its ears
-- wiggle every few seconds, and the visit
local function angel(a: any, dt: number)
	local d, rig, t = a.d, a.rig, a.t
	local air, going, calm = rig.gait.air, rig.gait.w, a.calm or rig.gait.calm -- calm: Reduced Motion
	local still = air < 0.05 and going < 0.05
	a.restT = if still then a.restT + dt else 0
	-- every second or third rest in the pen, at its start: a visit takes 5 s of a rest's 6
	if a.restT > 0.25 and a.restT < 1 and t > a.nextVisit and not (a.spread or a.cheap or calm) then
		a:Visit()
	end
	local rest, seen, v = 0, 0, a.visit
	if v then
		v = if still then v + dt else math.max(v + dt, STAY) -- it has to go: the bird leaves
		a.visit = if v < GONE then v else nil
		rest = sm(v / 0.6) * (1 - sm(span(v, STAY + 0.1, GONE)))
		local bliss = sm(span(v, COME, COME + 0.5)) * (1 - sm(span(v, STAY, STAY + 0.3)))
		local watch = rest * (1 - bliss) -- its eyes follow the bird in and out
		table.clear(d.leg)
		d.sit, d.lie, d.bow, d.rear, d.y = math.max(d.sit, rest), d.lie * (1 - rest), d.bow * (1 - rest), d.rear * (1 - rest), d.y * (1 - rest)
		d.hy = lerp(d.hy, (if v < COME then -24 else 24) * a.from * watch, rest)
		d.hp, d.hr = lerp(d.hp, 3 + 13 * watch, rest), d.hr + 4 * math.sin(v * 1.7) * bliss
		-- not quite shut: a shut lid hides the whole eye, this leaves its smiling lower rim. It starts at a third: a lid that is
		-- only just open is a thin line in front of the brow
		d.lid, d.blink = lerp(d.lid, if bliss > 0 then 0.3 + 0.5 * bliss else 0, rest), if bliss > 0 then 0 else d.blink
		d.micro, d.breathT, d.perk = d.micro * (1 - rest), 4.6, 0.5 * watch - 0.2 * bliss
		d.aY += 0.17 * rest -- the halo makes room, its front tipped up: from the front one sees the bird under it
		d.aX -= 16 * rest
		d.sq -= 0.05 * bump(span(v, COME - 0.04, COME + 0.2))
		a.birdCF, a.birdUp, seen = PetLife.BirdAt(v, a.from, rig.h)
	else
		a.birdCF = nil
	end
	if seen ~= a.birdSeen then
		a.birdSeen = seen
		for _, part in rig.birds do
			part.Transparency = 1 - seen
		end
	end
	d.aY = math.max(d.aY, -0.25) -- the halo sinks in its sleep, but not into the wreath
	if not a.spread then
		d.lev *= 1 - d.sit -- in a pen it sits on the grass
	end
	local open = math.max(sm(air * 2), 0.65 * sm(going), sm((d.lev - 0.12) / 0.15), if a.spread then 1 else 0) * (1 - rest)
	a.fold += (1 - open - a.fold) * (1 - math.exp(-5 * dt))
	d.fold = math.max(d.fold, a.fold)
	if calm then
		return
	elseif d.flap == 0 then
		d.flap, d.flapHz = 9 * (1 - a.fold), 0.9
	end
	if t > a.nextWig then
		a.wigT, a.nextWig = t, t + 2.4 + a.R:NextNumber() * 3.6
	end
	local w = t - a.wigT
	a.wig = if w < 0.5 then 0.5 * math.sin(w * 6 * TAU) * (1 - w / 0.5) else 0
end

function Actor.Update(self: any, dt: number)
	dt = math.max(dt, 1 / 240)
	local d, sp = self.d, self.sp
	self.t += dt
	local t = self.t
	if self.rig.birds then
		angel(self, dt)
	end
	self.bph += dt * TAU / d.breathT
	local br = math.sin(self.bph) * d.breath
	self.br = br
	local R = self.R
	if t > self.nSac then
		self.sac1, self.sac2 = (R:NextNumber() - 0.5) * 16, (R:NextNumber() - 0.5) * 7
		self.nSac = t + 1.3 + R:NextNumber() * 2.6
	end
	if t > self.nShift then
		self.shift = (if R:NextNumber() < 0.5 then -1 else 1) * (1.2 + R:NextNumber() * 1.6)
		self.nShift = t + 3 + R:NextNumber() * 3.5
	end
	local mic = d.micro
	sp.hy.t = (d.hy + d.hyAdd + self.sac1 * mic * 0.45) * DEG
	sp.hp.t = (d.hp + d.hpAdd + self.sac2 * mic * 0.45 + br * 1.8 * mic) * DEG
	sp.hr.t = (d.hr + d.tilt + d.hrAdd) * DEG
	sp.hy.m, sp.hp.m = d.look, d.look
	sp.bp.t = d.bp * DEG
	sp.br.t = (d.br + self.shift * mic) * DEG
	sp.sq.t = d.sq
	sp.perk.t = d.perk - d.back
	self.vrz = (d.rz - self.prz) * DEG / dt
	self.prz = d.rz
	sp.flick.t = clamp(-sp.hy.v * 0.07 - self.vrz * 0.05, -0.8, 0.8)
	local ear = sp.perk.x * 0.28 + math.min(0, sp.perk.x) * 0.7 + br * 0.04 * mic - clamp(self.vy * 0.035, -0.5, 0.5)
	sp.earL.t, sp.earR.t = ear, ear
	sp.ty.t = (d.ty + d.wag * math.sin(self.wph)) * DEG - wrapA(sp.face.v * 0.12)
	sp.ty.m = math.max(1, if d.wag ~= 0 then d.wagHz * 0.75 else 1)
	sp.tp.t = d.tp * DEG - self.vy * 0.05
	sp.wing.t, sp.wl.t, sp.wr.t = d.wing * DEG, d.wl * DEG, d.wr * DEG
	-- the accessory keeps 60 % level against the head and lags its turns
	sp.aX.t = sp.hp.x * 0.6 + sp.hp.v * 0.08 + d.aX * DEG
	sp.aZ.t = -sp.hr.x * 0.6 - sp.hr.v * 0.08 + d.aZ * DEG
	sp.aY.t = d.aY - self.vy * 0.07
	sp.lidL.t = if d.lidL >= 0 then d.lidL else d.lid
	sp.lidR.t = if d.lidR >= 0 then d.lidR else d.lid
	sp.sit.t, sp.lie.t, sp.bow.t, sp.rear.t, sp.lev.t = d.sit, d.lie, d.bow, d.rear, d.lev
	sp.jaw.t, sp.tails.t = d.jaw * DEG, d.tails
	sp.face.t = sp.face.x + wrapA(self.faceT - sp.face.x)
	-- steps of 1/120 s at most: with four a frame the stiff springs (lids, 9 Hz) blew up under 14 frames a second and threw
	-- the pet off the map
	local n = math.clamp(math.ceil(dt * 120), 1, 12)
	local h = math.min(dt, 0.1) / n
	local cheap = self.cheap
	for _, s in self.list do
		if cheap and not CHEAP[s.key] then
			s.x, s.v = s.t, 0
		elseif math.abs(s.t - s.x) > 1e-5 or math.abs(s.v) > 1e-4 then -- most of them are at rest most of the time
			local w = TAU * s.f * s.m
			local w2, c = w * w, 2 * s.z * w
			local x, v, tt = s.x, s.v, s.t
			for _ = 1, n do
				v += (w2 * (tt - x) - c * v) * h
				x += v * h
			end
			s.x, s.v = x, v
		end
	end
	-- blinks: the life clock (2.1-5.4 s, one in five doubled) plus any the script forces
	if t >= self.nBlink then
		table.insert(self.blinks, self.nBlink)
		if R:NextNumber() < 0.2 then
			table.insert(self.blinks, self.nBlink + 0.32)
		end
		self.nBlink += 2.1 + R:NextNumber() * 3.3
	end
	local bl = 0
	for _, list in { self.blinks, self.forced } do
		for i = #list, 1, -1 do
			local u = t - list[i]
			if u >= 0.3 then
				table.remove(list, i)
			elseif u >= 0 and (d.blink ~= 0 or list == self.forced) then
				bl = math.max(bl, blinkC(u))
			end
		end
	end
	self.lidL, self.lidR = clamp(math.max(sp.lidL.x, bl)), clamp(math.max(sp.lidR.x, bl))
	self.wph += dt * d.wagHz * TAU
	self.fph += dt * d.flapHz * TAU
	self.accA += dt * d.aSpin * DEG
	self.orbA += dt * d.orbit * DEG
	-- gait phase from the ground covered, so feet keep pace with the body
	local dist = math.sqrt((self.x - self.px) ^ 2 + (self.z - self.pz) ^ 2)
	self.px, self.pz = self.x, self.z
	self.speed += (dist / dt - self.speed) * (1 - math.exp(-dt * 10))
	local before = self.gph
	self.gph += dist / self.stride
	if math.floor(before * 2) ~= math.floor(self.gph * 2) then
		self.plants += 1
	end
	local y = d.y + sp.lev.x * self.H
	self.vy = (y - self.ly) / dt
	self.ly, self.y = y, y
end

-- verbs (verbs.js): each sets this step's drives over a window; u = progress 0..1, t = seconds in, s = window seconds
local V = {}
PetLife.V = V
local function legged(a: any): boolean
	return a.fam == "four" or a.fam == "flyer"
end
PetLife.Legged = legged

function V.look(a: any, px: number, py: number, pz: number, speed: number?, body: number?, dp: number?)
	local yaw, pitch = a:Aim(px, py, pz)
	local d = a.d
	d.hy, d.hp, d.look = yaw, pitch + (dp or 0), speed or 1
	if body and body ~= 0 then
		a.faceT = a.home + body * wrapA(math.atan2(px - a.x, pz - a.z) - a.home)
	end
end
function V.wag(a: any, amp: number?, hz: number?)
	a.d.wag, a.d.wagHz = amp or 22, hz or 3.5
end
-- crouch, stretch, air with tucked legs, squash on landing; true while airborne
function V.hop(a: any, u: number, h: number?, c1: number?, a1: number?, crouch: number?, land: number?): boolean
	local d, f = a.d, a.fam
	local hh, c, e = h or 0.6, c1 or 0.22, a1 or 0.8
	if u < c then
		local k = ezOut(u / c)
		d.sq, d.back, d.tp = lerp(1, crouch or 0.82, k), 0.5 * k, -12 * k
		if legged(a) then
			d.bp = 5 * k
		end
	end
	local air = u >= c and u < e
	if air then
		local x = (u - c) / (e - c)
		d.y, d.sq, d.tp = hh * 4 * x * (1 - x), if x < 0.2 then 1.18 else 1.05, 20
		local L = d.leg
		if legged(a) then
			L.FL, L.FR, L.kFL, L.kFR, L.HL, L.HR = 32, 32, 60, 60, -34, -34
		elseif f == "bird" then
			d.flap, d.flapHz, L.L, L.R = 38, 11, -30, -30
		elseif f == "biped" then
			L.L, L.R, L.ArmL, L.ArmR = 35, 12, 70, 70
		elseif f == "bug" then
			L.kFL, L.kFR, L.kHL, L.kHR = 18, 18, 18, 18
		end
	end
	if u >= e and u < e + 0.1 then
		d.sq = land or 0.82
	end
	return air
end
function V.spinHop(a: any, u: number, h: number?): boolean
	local air = V.hop(a, u, h or 0.9, 0.24, 0.8)
	a.d.ry = 360 * ezIo(span(u, 0.26, 0.78))
	if air then
		a.d.back = 0.8
	end
	return air
end
-- wet-dog shake: a direct roll at hz, decaying; ears and tail lag through their springs
function V.shake(a: any, u: number, t: number, amp: number?, hz: number?): number
	local e = math.sin(t * (hz or 8) * TAU) * (amp or 12) * (1 - clamp(u)) ^ 1.3 * sm(u / 0.08)
	a.d.rz += e
	a.d.hrAdd += -e * 0.6
	a.d.micro = 0
	return e
end
-- ears first, then the head snaps, the breath holds for a beat
function V.notice(a: any, u: number, px: number, py: number, pz: number, body: number?, dp: number?)
	local d = a.d
	d.perk = 1
	if u > 0.14 then
		V.look(a, px, py, pz, 2.3, body, dp or 4)
	end
	d.micro, d.breath, d.sq, d.tp, d.wag = 0, 0.2, 1 + 0.05 * sm((u - 0.12) / 0.2), 10, 0
end
function V.happy(a: any, u: number, h: number?)
	local d, f = a.d, a.fam
	local hh = h or 0.55
	d.perk = 0.8
	if f == "round" then
		V.hop(a, (u * 2) % 1, hh * (if u < 0.5 then 0.8 else 0.5))
		return
	elseif f == "swim" then
		d.rz, d.y, d.flap, d.flapHz = 360 * ezIo(span(u, 0.15, 0.75)), 0.5 * bump(span(u, 0.1, 0.85)), 30, 8
		return
	elseif f == "serpent" then
		d.sq, d.y, d.swim = if u < 0.25 then 0.72 else 1.08, 0.6 * bump(span(u, 0.25, 0.85)), 1
		return
	end
	V.hop(a, u, hh)
	if legged(a) then
		V.wag(a, 26, 4.5)
	end
	if f == "biped" then
		local k = 150 * hold(u, 0.1, 0.9)
		d.leg.ArmL, d.leg.ArmR = k, k
	elseif f == "bird" then
		d.flap, d.flapHz = 40, 10
	end
end
function V.sit(a: any, v: number?)
	local k, f = v or 1, a.fam
	if legged(a) or f == "biped" or f == "bird" then
		a.d.sit = k
	elseif f == "round" then
		a.d.sq = 1 - 0.08 * k
	else
		a.d.lie = 0.4 * k
	end
end
function V.sleep(a: any, u: number, side: number?, oneEye: boolean?)
	local d, f = a.d, a.fam
	local k = sm(u / 0.3)
	if legged(a) or f == "bird" or f == "bug" or f == "swim" or f == "serpent" then
		d.lie = k
	end
	if f == "round" then
		d.sq = 1 - 0.14 * k
	elseif f == "biped" then
		d.sit = k
	end
	d.lid, d.blink = sm((u - 0.2) / 0.3), 0
	d.breathT, d.breath, d.micro = 5.2, 1 + 0.9 * k, 0.04
	d.hp, d.hy, d.hr = -16 * k, (side or 24) * k, 10 * k
	d.ty, d.tp, d.back, d.wing, d.swim = 60 * k, -24 * k, 0.35 * k, if a.planted then 0 else -18 * k, 0 -- (a creature's wings stay folded: Pets/PetBody)
	if oneEye then
		d.lidL, d.lidR = math.min(1, d.lid), 0.45 * k
	end
end
-- sit, hind leg scratches behind the ear, bliss squint, then a shake
function V.scratch(a: any, u: number, t: number, s: number)
	local d = a.d
	local k = hold(u, 0.05, 0.78, 0.12)
	d.sit = hold(u, 0, 0.92, 0.1)
	d.leg.HL = 70 * k + 14 * math.sin(t * 7 * TAU) * hold(u, 0.18, 0.72, 0.05)
	d.leg.kHL = -50 * k
	d.hr, d.hy, d.hp, d.lid, d.micro = -20 * k, 28 * k, -6 * k, 0.6 * hold(u, 0.2, 0.74), 0
	d.wag, d.wagHz = 10 * k, 2
	if u > 0.76 then
		V.shake(a, (u - 0.76) / 0.24, (u - 0.76) * s, 11, 8)
	end
end
-- bird: head to its own wing, wing lifts, three nibbles
function V.preen(a: any, u: number, t: number, s: number)
	local d = a.d
	local k = hold(u, 0.05, 0.85, 0.14)
	d.hy, d.hp, d.hr, d.wl, d.micro = 72 * k, -24 * k, 12 * k, 34 * k, 0
	d.hpAdd = 9 * math.sin(t * 6 * TAU) * hold(u, 0.25, 0.7, 0.04)
	if u > 0.86 then
		V.shake(a, (u - 0.86) / 0.14, (u - 0.86) * s, 9, 9)
	end
end
-- round: squash (eyes shut), spring up, land, jiggle
function V.squish(a: any, u: number)
	local d = a.d
	if u < 0.32 then
		d.sq, d.lid = lerp(1, 0.66, ezOut(u / 0.32)), sm((u - 0.08) / 0.12)
	elseif u < 0.7 then
		local x = (u - 0.32) / 0.38
		d.sq, d.y = if x < 0.3 then 1.32 else 1.08, 0.9 * 4 * x * (1 - x)
	elseif u < 0.8 then
		d.sq = 0.8
	end
	d.micro = 0
end
-- play-bow stretch, then a yawn with eyes shut, then a shiver
function V.stretch(a: any, u: number, s: number)
	local d, f = a.d, a.fam
	local b, y = hold(u, 0.04, 0.58, 0.16), hold(u, 0.6, 0.86, 0.08)
	if legged(a) then
		d.bow, d.tp = b, 26 * b
		V.wag(a, 8 * b, 1.6)
	elseif f == "bird" then
		d.wing, d.wl, d.wr = 42 * b, 10 * b, 10 * b
	elseif f == "swim" then
		d.bp, d.flap, d.wing = -12 * b, 0, 30 * b
	elseif f == "round" then
		d.sq = 1 + 0.25 * b
	elseif f == "biped" then
		d.leg.ArmL, d.leg.ArmR = 170 * b, 170 * b
	end
	d.back, d.lid, d.hp, d.jaw, d.micro = 0.6 * b, math.max(0.85 * b, y), -8 * b + 30 * y, 28 * y, 0
	if u > 0.86 then
		V.shake(a, (u - 0.86) / 0.14, (u - 0.86) * s, 6, 10)
	end
end
-- rear (or rise), jaw open, wings flare, head up; a tremble while it holds
function V.roar(a: any, u: number, t: number)
	local d, f = a.d, a.fam
	local r, j = hold(u, 0.06, 0.74, 0.16), hold(u, 0.2, 0.8, 0.08)
	if legged(a) then
		d.rear = r
	elseif f == "biped" then
		d.leg.ArmL, d.leg.ArmR, d.leg.ArmOutL, d.leg.ArmOutR, d.bp = 125 * r, 125 * r, 40 * r, 40 * r, -10 * r
	elseif f == "swim" or f == "serpent" then
		d.bp, d.y = -24 * r, 0.4 * r
	end
	d.jaw, d.hp, d.back, d.micro = 32 * j, 26 * r, 0.75 * r, 0
	d.wing, d.flap, d.flapHz, d.tp = 24 * r, 22 * r, 3, 32 * r
	V.wag(a, 14 * r, 5)
	d.hrAdd += math.sin(t * 44) * 3.5 * j
	d.hpAdd += math.sin(t * 37) * 2 * j
end
function V.proud(a: any, k: number, side: number?)
	local d = a.d
	d.bp, d.hp, d.hy, d.tp, d.wing, d.lid, d.perk, d.micro = -8 * k, 10 * k, (side or 30) * k, 22 * k, 14 * k, 0.28 * k, 0.6 * k, 0.4
end
-- h in pet heights; legs dangle, ears float, tail droops
function V.levitate(a: any, h: number)
	local d = a.d
	d.lev = h
	local k = clamp(h * 4)
	local L = d.leg
	if legged(a) then
		L.FL, L.FR, L.HL, L.HR = -8 * k, -8 * k, -16 * k, -16 * k
		L.kFL, L.kFR, L.kHL, L.kHR = 22 * k, 22 * k, 18 * k, 18 * k
	elseif a.fam == "bug" then
		L.kFL, L.kFR, L.kHL, L.kHR = -14 * k, -14 * k, -14 * k, -14 * k
	end
	d.perk, d.tp = math.max(d.perk, 0.35 * k), -14 * k
end
-- the trust blink: lids close slowly, hold, open; the head dips with them
function V.slowBlink(a: any, u: number): number
	local d = a.d
	local l = if u < 0.36 then ezIo(u / 0.36) elseif u < 0.62 then 1 else 1 - ezIo((u - 0.62) / 0.38)
	d.lid, d.blink, d.micro = l, 0, 0
	d.hpAdd += -5 * l
	d.back = math.max(d.back, 0.2 * l)
	return l
end
-- a front paw rises toward the viewer and taps twice; head tilts between taps
function V.tap(a: any, u: number)
	local d = a.d
	local up, t1, t2 = hold(u, 0.05, 0.9, 0.12), bump(span(u, 0.28, 0.42)), bump(span(u, 0.58, 0.72))
	if legged(a) then
		d.leg.FL, d.leg.kFL, d.br, d.bp = 82 * up + 16 * (t1 + t2), -30 * up, -5 * up, -6 * up
	else
		d.ty, d.tp = 40 * up, 30 * up + 20 * (t1 + t2)
	end
	d.hrAdd += 15 * hold(u, 0.44, 0.58, 0.05)
	d.micro = 0
end
-- head down, nose bobs at 4 Hz, a paw scrapes once
function V.sniff(a: any, u: number, t: number)
	local d = a.d
	local s = hold(u, 0.03, 0.95, 0.12)
	d.hp, d.hy, d.micro, d.tp = -38 * s, 12 * math.sin(t * 1.3) * s, 0, 18 * s
	d.hpAdd += 4 * math.sin(t * 4 * TAU) * s
	V.wag(a, 9 * s, 2)
	if legged(a) then
		local sc = bump(span(u, 0.55, 0.75))
		d.leg.FL, d.leg.kFL = 22 * sc, 30 * sc
	end
end
function V.playBow(a: any, u: number, t: number)
	local d = a.d
	local b = hold(u, 0.05, 0.95, 0.12)
	if legged(a) then
		d.bow = b
	end
	d.perk, d.tp, d.sq = 1, 30 * b, 1 + 0.04 * math.sin(t * 9)
	V.wag(a, 30 * b, 5)
end
-- roll over on the ground: body roll 360, legs up mid-roll
function V.tumble(a: any, u: number)
	local d = a.d
	d.rz, d.y, d.micro = 360 * ezIo(span(u, 0.1, 0.8)), 0.25 * bump(span(u, 0.1, 0.8)), 0
	if legged(a) then
		local up = 50 * bump(span(u, 0.2, 0.7))
		d.leg.kFL, d.leg.kFR, d.leg.kHL, d.leg.kHR = up, up, up, up
	end
end

-- pose ----------------------------------------------------------------------------------------------------------------
-- the pet's own offset over its place, in model space: lift (board y), hover bob, the board moves (x, z), spin (ry)
function PetLife.RootCF(a: any): CFrame
	local d, k = a.d, a.k
	local hov = if a.hover > 0 then a.hover + math.sin(a.t * 1.7 + a.bph) * 0.07 * a.H * (if d.micro ~= 0 then d.micro else 0.3) else 0
	return CFrame.new(-a.x * k, (a.y + hov) * k, -a.z * k) * CFrame.Angles(0, a.sp.face.x + d.ry * DEG, 0)
end

-- squash and the T5 width: (x scale, y scale, z scale) about the feet
function PetLife.Scale(a: any): (number, number)
	local q = a.sp.sq.x
	local w = 1 / math.sqrt(math.max(0.2, q))
	return w, q
end

local function moving(a: any): number
	return clamp(a.speed / (a.stride * 1.6))
end

-- how much the life layer itself walks: not at all in a pen, where Pets/PetGait and Pets/PetBody do it (a.carried)
local function walks(a: any): number
	return if a.carried then 0 else moving(a)
end

function PetLife.BodyDelta(a: any, rig: any): CFrame
	local sp, d, fam, k = a.sp, a.d, a.fam, a.k
	local sit, lie, bow, rear = if a.planted then 0 else sp.sit.x, if a.planted then 0 else sp.lie.x, sp.bow.x, sp.rear.x
	local mv, g = walks(a), a.gph * TAU
	local bodyY = a.br * 0.022 * a.H * d.breath
	if rig.birds then -- sitting flat or asleep, a smaller breath lifts the body and not its feet (JointCF takes heave out of the legs)
		local down = clamp(sit + lie)
		bodyY *= 1 - 0.6 * down
		a.heave = bodyY * down * k
	end
	local bodyP, bodyR, yaw = sp.bp.x, sp.br.x, 0
	local LH = rig.LH
	if fam == "four" or fam == "flyer" then
		local flat = rig.birds ~= nil -- 0.21 + 0.25 * sit: as low as its front feet, still flat on the grass, allow at that pitch
		bodyY += -sit * (if flat then 0.21 + 0.25 * sit else LH * 0.3) - lie * LH * 0.8 - bow * LH * 0.12 + mv * 0.05 * math.abs(math.sin(g * 2))
		bodyP += ((if flat then SIT_FLAT else SIT)[1] * sit + 16 * bow - 40 * rear) * DEG + mv * 2 * DEG * math.sin(g * 2)
	elseif fam == "bird" then
		bodyY += -lie * 0.38 - sit * 0.3
		bodyR += mv * 7 * DEG * math.sin(g)
	elseif fam == "biped" then
		bodyY += -sit * 0.7 + mv * 0.06 * math.abs(math.sin(g))
		bodyR += mv * 5 * DEG * math.sin(g)
	elseif fam == "bug" then
		bodyY += -lie * 0.6 + mv * 0.03 * math.sin(g * 4)
	elseif fam == "swim" or fam == "serpent" then
		bodyR += -sp.face.v * 0.25 + d.swim * 6 * DEG * math.sin(a.t * 3)
		bodyY += -lie * 0.6
		yaw = -sp.ty.x * 0.25
	end
	a.bodyP = bodyP
	local e = rig.life[rig.bodyI]
	local c = if e then e.centre else Vector3.new(0, rig.h * 0.4, 0)
	local sz = if e then e.size.Z else rig.h
	local pz = sz * 0.38 * clamp(sit + rear + bow) -- turns about the hips (behind the centre: +Z)
	local hinge = c + Vector3.new(0, bodyY * k, pz)
	return CFrame.new(hinge) * CFrame.fromEulerAnglesYXZ(-(bodyP + d.rx * DEG), yaw, -(bodyR + d.rz * DEG)) * CFrame.new(-c - Vector3.new(0, 0, pz))
end

-- local pose of one life joint about its hinge (model axes; the model faces -Z, side = sign of the part's X)
function PetLife.JointCF(a: any, rig: any, e: Entry): CFrame?
	local kind = e.kind
	local sp, d, fam = a.sp, a.d, a.fam
	local side = e.side
	if kind == "neck" then -- it goes a part of the head's way, and a slow wave runs up it
		local w = a.t * 1.3 - e.n * 0.9
		return CFrame.fromEulerAnglesYXZ(0.3 * sp.hp.x + 0.05 * math.sin(w) * d.micro, 0.3 * sp.hy.x + 0.06 * math.sin(0.7 * w) * d.micro, 0)
	elseif kind == "head" then
		local lieH = if fam == "four" or fam == "flyer" then sp.lie.x * 12 * DEG else 0
		return CFrame.fromEulerAnglesYXZ(sp.hp.x - lieH + (a.bodyP or 0) * 0.6, sp.hy.x, -sp.hr.x)
	elseif kind == "jaw" then
		return CFrame.Angles(-sp.jaw.x, 0, 0)
	elseif kind == "ear" then
		local v = if side < 0 then sp.earL.x else sp.earR.x
		if e.flop then
			return CFrame.fromEulerAnglesYXZ(0.25 * v, 0, side * (0.9 * v + math.abs(sp.hr.v) * 0.05) - 0.7 * sp.flick.x)
		end
		return CFrame.fromEulerAnglesYXZ(-v, 0, side * (a.wig - sp.flick.x * 0.5))
	elseif kind == "tail" then
		if fam == "serpent" then
			local i = e.n
			local w = math.sin(a.t * (2 + d.swim * 2) - i * 0.9) * (0.25 + 0.35 * moving(a) + 0.2 * d.swim)
			return CFrame.Angles(0, w + (if i == 1 then sp.ty.x * 0.5 else sp.ty.x * 0.25), 0)
		end
		local fan = if e.id == "fan" then side else 0
		local wave = if fan ~= 0 then math.sin(a.t * 1.6 + fan * 0.6) * 0.12 else 0
		local swish = if fam == "swim" then math.sin(a.t * (2 + a.speed)) * (0.15 + d.swim * 0.25) else 0
		if a.carried then
			wave, swish = 0, 0
		elseif rig.tail2 and fan == 0 and fam ~= "swim" then -- a tail in pieces: a wave runs down it
			wave = 0.13 * math.sin(a.t * 1.7 - e.n * 1.0)
		end
		local pitch = sp.tp.x - (if fam == "four" then sp.sit.x * 0.4 else 0)
		return CFrame.fromEulerAnglesYXZ(-pitch, sp.ty.x + fan * sp.tails.x * 0.6 + wave + swish, 0)
	elseif kind == "wing" then
		local f = d.fold
		local flap = d.flap * math.sin(a.fph) * DEG
		local lift = side * (sp.wing.x + (if side < 0 then sp.wl.x else sp.wr.x) + flap)
		if f > 0 then
			local yaw, roll = 68, 36
			if rig.birds then -- longer wings: farther back, and level when the body leans back to sit, or their tips are in the grass
				yaw, roll = 72, 40 - 32 * clamp(sp.sit.x + sp.lie.x)
			end
			return CFrame.fromEulerAnglesYXZ(0, -side * yaw * f * DEG, -side * roll * f * DEG) * CFrame.Angles(0, 0, lift)
		end
		return CFrame.Angles(0, 0, lift)
	elseif kind == "fin" then
		return CFrame.Angles(0, 0, side * (math.sin(a.t * 2.6 - side) * (if a.carried then 0 else 0.18) + sp.wing.x + d.flap * math.sin(a.fph) * DEG))
	elseif kind == "arm" then
		local key = if side < 0 then "L" else "R"
		local walk = 16 * walks(a) * math.sin(a.gph * TAU + (if side < 0 then math.pi else 0))
		return CFrame.fromEulerAnglesYXZ((walk + (d.leg["Arm" .. key] or 0)) * DEG, 0, side * (d.leg["ArmOut" .. key] or 4) * DEG)
	elseif kind == "leg" or kind == "shin" then
		local id = e.id
		local mv, g = moving(a), a.gph * TAU
		local swing, bend, up, back = 0, 0, 0, 0
		if fam == "four" or fam == "flyer" then
			local front = string.sub(id, 1, 1) == "F"
			local off = (if id == "FL" or id == "HR" then 0 else 0.5) * TAU
			local sit, lie, bow, rear = if a.planted then 0 else sp.sit.x, if a.planted then 0 else sp.lie.x, sp.bow.x, sp.rear.x
			swing = 28 * mv * math.sin(g + off)
			bend = math.max(0, math.cos(g + off)) * 38 * mv
			local pose = if rig.birds then SIT_FLAT else SIT
			if front then
				swing += pose[2] * sit + 75 * lie + 42 * bow + 40 * rear
				bend += -20 * bow
				if rig.birds then
					up, back = 0.04 * sit * a.k - a.heave, 0.117 * sit * a.k -- under the chest, whose fur leans over it
				end
				if rear > 0.05 then
					swing += math.sin(a.t * 18) * 30 * rear
				end
			else
				swing += pose[3] * sit + 70 * lie - 16 * bow - 40 * rear
				bend += pose[4] * sit - 120 * lie
				if rig.birds then
					up = sit * (0.745 - 0.65 * sit) * a.k - a.heave -- its fat hind feet swing round over the grass, not through it
				end
			end
			swing += d.leg[id] or 0
			bend += d.leg["k" .. id] or 0
		elseif fam == "bird" then
			swing = 30 * mv * math.sin(g + (if id == "L" then 0 else math.pi)) + (d.leg[id] or 0) - sp.lie.x * 80
		elseif fam == "biped" then
			swing = 22 * mv * math.sin(g + (if id == "L" then 0 else math.pi)) + 70 * sp.sit.x + (d.leg[id] or 0)
		end
		return if kind == "leg" then CFrame.Angles(swing * DEG, 0, 0) + Vector3.new(0, up, back) else CFrame.Angles(-bend * DEG, 0, 0)
	elseif kind == "sleg" then
		local id = e.id
		local mv, g = moving(a), a.gph * TAU
		local off = (if id == "FL" or id == "HR" then 0 else 0.5) * TAU
		local swing = 20 * mv * math.sin(g * 1.5 + off) + (d.leg[id] or 0)
		local lift = math.max(0, math.cos(g * 1.5 + off)) * 18 * mv + (d.leg["k" .. id] or 0) - sp.lie.x * 18
		return CFrame.fromEulerAnglesYXZ(0, swing * DEG, side * lift * DEG)
	elseif kind == "acc" and rig.birds then -- a halo of blocks turns in its own plane, whichever way it is tipped
		return CFrame.new(0, sp.aY.x * a.k, 0) * CFrame.fromEulerAnglesYXZ(-(sp.aX.x + d.aFlip * DEG), 0, sp.aZ.x) * CFrame.Angles(0, a.accA, 0)
	elseif kind == "acc" then
		return CFrame.new(0, sp.aY.x * a.k, 0) * CFrame.fromEulerAnglesYXZ(-(sp.aX.x + d.aFlip * DEG), a.accA, sp.aZ.x)
	elseif kind == "orb" then
		return CFrame.Angles(0, a.orbA, 0)
	elseif kind == "bird" and a.birdCF then
		return if e.id == "" then a.birdCF else PetLife.BirdWing(a.birdCF, a.birdUp, rig.life[rig.birdI].centre - e.centre, side)
	end
	return nil
end

-- true while the life layer's legs should replace the walk's IK (poses that bend legs: sit, lie, bow, rear, hops)
function PetLife.OwnsLegs(a: any): boolean
	local sp = a.sp
	return (if a.planted then 0 else sp.sit.x + sp.lie.x) + sp.bow.x + sp.rear.x > 0.03 or next(a.d.leg) ~= nil or a.d.y > 0.02 or sp.lev.x > 0.01
end

return PetLife
