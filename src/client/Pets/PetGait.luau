--!strict
-- PetGait (Day 10): how a pet carries itself. One Actor per rig: the caller says what the pet does this frame (studs walked,
-- degrees turned, sitting, flying, a pose), Step answers with the body's offset and sets every leg, and poseRig in
-- PetVisualController asks Solve for the hip and knee turns.
--   New(species, h, joints, parts, offsets) -> Actor
--   Step(a, dt, now, st?) -> CFrame     the body over its place on the ground; st = the pet's PetStyles handle (head, tail, ears)
--   Solve(limb, body)                   body = the parent part's frame this frame; writes limb.turnUp / limb.turnLo
--   Speed(a, fast) -> studs a second, Pose(a, name, seconds?)
-- Walking legs: the phase moves with the ground covered, and a planted foot goes back exactly as fast as the body goes
-- forward, so feet do not slide. Two-part legs are solved to put the foot where the path says.
-- Rig space: studs at the shown scale, Y up from the ground, the pet faces -Z. A turn about X is + = forward / nose up.
local M = {}

local PI, PI2 = math.pi, math.pi * 2
local rad, sin, cos, sqrt, atan2, acos, clamp = math.rad, math.sin, math.cos, math.sqrt, math.atan2, math.acos, math.clamp
local IDENT = CFrame.new()

export type Gait = {
	duty: number, -- share of the cycle a foot is down (hop: the whole pet)
	reach: number, -- foot travel while down, in leg lengths
	lift: number, -- of the swinging foot, in leg lengths
	legs: { [string]: number }, -- when each leg's step starts in the cycle
	bob: number, -- of the body, in model heights
	bobN: number, -- bobs a cycle
	pitch: number, -- degrees
	roll: number,
	cad: number, -- cycles a second at a leg length of 1.5
	hop: boolean?, -- the pet is in the air for the rest of the cycle and covers the ground there
}
local GAITS: { [string]: Gait } = {
	walk = { duty = 0.65, reach = 0.75, lift = 0.14, legs = { HL = 0, FL = 0.25, HR = 0.5, FR = 0.75 }, bob = 0.02, bobN = 2, pitch = 1.5, roll = 0.6, cad = 1.9 },
	trot = { duty = 0.5, reach = 0.88, lift = 0.2, legs = { FL = 0, HR = 0, FR = 0.5, HL = 0.5 }, bob = 0.045, bobN = 2, pitch = 2.5, roll = 1, cad = 2.6 },
	bound = { duty = 0.35, reach = 1.06, lift = 0.26, legs = { HL = 0, HR = 0.08, FL = 0.45, FR = 0.53 }, bob = 0.07, bobN = 1, pitch = 9, roll = 0, cad = 2.4 },
	hop4 = { duty = 0.34, reach = 0.8, lift = 0, legs = {}, bob = 0.28, bobN = 1, pitch = 12, roll = 0, cad = 2.2, hop = true },
	hop2 = { duty = 0.34, reach = 0.5, lift = 0, legs = {}, bob = 0.26, bobN = 1, pitch = 7, roll = 0, cad = 2.6, hop = true },
	waddle = { duty = 0.62, reach = 0.55, lift = 0.1, legs = { L = 0, R = 0.5 }, bob = 0.03, bobN = 2, pitch = 2, roll = 7, cad = 2.4 },
	stomp = { duty = 0.72, reach = 0.5, lift = 0.16, legs = { L = 0, R = 0.5 }, bob = 0.04, bobN = 2, pitch = 2, roll = 5, cad = 1.2 },
	-- insects, crabs, spiders and sprawling lizards: the legs swing round their hips, the body stays level; the legs step in two groups by turns
	scuttle = { duty = 0.6, reach = 0.5, lift = 0.2, legs = { FL = 0, MR = 0, NL = 0, HR = 0, FR = 0.5, ML = 0.5, NR = 0.5, HL = 0.5 }, bob = 0, bobN = 2, pitch = 0, roll = 0, cad = 2.4 },
	scuttle6 = { duty = 0.6, reach = 0.5, lift = 0.2, legs = { FL = 0, MR = 0, HL = 0, FR = 0.5, ML = 0.5, HR = 0.5 }, bob = 0, bobN = 2, pitch = 0, roll = 0, cad = 2.4 },
	bounce = { duty = 0.4, reach = 0.5, lift = 0, legs = {}, bob = 0.3, bobN = 1, pitch = 8, roll = 0, cad = 2, hop = true },
}

-- species -> { home in the pen, gait in the pen, gait at a run, legs in the air }
-- fly = legs tucked, float = a slow paddle, gallop = running on air. A ground pet carried along in a flight gallops too.
-- lumber = a slow paddle under slow, heavy wing beats: it sags between them and tips from side to side.
local SPECIES: { [string]: { string } } = {
	SkyChick = { "ground", "waddle", "hop2", "gallop" },
	WindBunny = { "ground", "hop4", "hop4", "gallop" },
	CloudPuppy = { "ground", "walk", "trot", "gallop" },
	GoldenRobin = { "air", "waddle", "waddle", "fly" },
	CloudSlime = { "ground", "bounce", "bounce", "float" },
	PrismFox = { "ground", "walk", "bound", "gallop" },
	SkyUnicorn = { "ground", "walk", "trot", "gallop" },
	RainbowPegasus = { "air", "walk", "trot", "gallop" },
	SparkWolf = { "ground", "walk", "trot", "gallop" },
	ThunderOwl = { "air", "waddle", "waddle", "fly" },
	LightningGriffin = { "both", "walk", "trot", "fly" },
	StormDragon = { "both", "walk", "trot", "fly" },
	StarHamster = { "air", "walk", "walk", "float" },
	MechaDog = { "ground", "walk", "trot", "gallop" },
	AstroCat = { "both", "walk", "trot", "float" },
	OrbitDrone = { "hover", "walk", "walk", "float" },
	AlienJelly = { "hover", "walk", "walk", "float" },
	MoonRabbit = { "ground", "hop4", "hop4", "gallop" },
	CraterGolem = { "ground", "stomp", "stomp", "gallop" },
	LunarWolf = { "ground", "walk", "bound", "gallop" },
	CosmicLion = { "ground", "walk", "bound", "gallop" },
	GalaxyShark = { "hover", "walk", "walk", "swim" },
	StarlightPhoenix = { "air", "waddle", "waddle", "fly" },
	NebulaDragon = { "both", "walk", "trot", "fly" },
	MagmaHound = { "ground", "walk", "bound", "gallop" },
	LavaTortoise = { "ground", "walk", "walk", "float" },
	PlasmaRex = { "ground", "stomp", "stomp", "gallop" },
	EmberWyrm = { "ground", "walk", "trot", "fly" }, -- stands in the coil of its own tail: in the air it looked like a chessman on its base
	SnowPenguin = { "ground", "waddle", "waddle", "float" },
	FrostYeti = { "ground", "stomp", "stomp", "gallop" },
	CrystalWhale = { "hover", "walk", "walk", "swim" },
	AuroraStag = { "ground", "walk", "bound", "gallop" },
	HoverBot = { "hover", "walk", "walk", "float" },
	CyberAlien = { "ground", "waddle", "waddle", "gallop" },
	LaserPanther = { "ground", "walk", "bound", "gallop" },
	SaucerSquid = { "hover", "walk", "walk", "float" },
	-- Day 17 wave 1 (docs/DAY17_SECTIONS_PETS_DESIGN.md 2.1 body plans)
	CloverLadybug = { "ground", "walk", "walk", "float" },
	BalloonPiglet = { "air", "walk", "walk", "float" },
	ZephyrDragonfly = { "hover", "walk", "walk", "float" },
	SunrisePeacock = { "ground", "waddle", "waddle", "gallop" },
	GumdropFrog = { "ground", "hop4", "hop4", "gallop" },
	SherbetMacaw = { "air", "waddle", "waddle", "fly" },
	KaleidoChameleon = { "ground", "walk", "walk", "float" },
	SpectrumGlider = { "both", "walk", "trot", "fly" },
	StaticHedgehog = { "ground", "walk", "walk", "float" },
	CoilSnail = { "ground", "walk", "walk", "float" },
	TempestRhino = { "ground", "walk", "walk", "float" },
	TeslaEel = { "hover", "walk", "walk", "swim" },
	RadarBat = { "air", "waddle", "waddle", "fly" },
	CometTadpole = { "hover", "walk", "walk", "swim" },
	PlanetOtter = { "ground", "walk", "walk", "float" },
	VoyagerAlbatross = { "air", "waddle", "waddle", "fly" },
	DustArmadillo = { "ground", "walk", "walk", "float" },
	SlumberKoala = { "ground", "walk", "walk", "float" },
	LunaMoth = { "hover", "walk", "walk", "float" },
	SeleneSwan = { "air", "waddle", "waddle", "fly" },
	TwinkleSeahorse = { "hover", "walk", "walk", "float" },
	DipperPelican = { "air", "waddle", "waddle", "fly" },
	NovaCaterpillar = { "ground", "walk", "walk", "float" },
	MeteorManta = { "hover", "walk", "walk", "swim" },
	CinderSalamander = { "ground", "walk", "walk", "float" },
	AshVulture = { "air", "waddle", "waddle", "fly" },
	BlazePanda = { "ground", "walk", "trot", "gallop" },
	DuneCamel = { "ground", "walk", "trot", "gallop" },
	RingletSeal = { "ground", "walk", "walk", "float" },
	HollyCardinal = { "air", "waddle", "waddle", "fly" },
	GlacierOx = { "ground", "walk", "trot", "gallop" },
	IcefallKoi = { "hover", "walk", "walk", "swim" },
	NeonAxolotl = { "ground", "walk", "walk", "float" },
	CircuitCobra = { "ground", "walk", "walk", "float" },
	PhotonMantis = { "ground", "walk", "walk", "float" },
	BeamCow = { "ground", "walk", "trot", "gallop" },
	-- Day 17 wave 2
	LureAngler = { "hover", "walk", "walk", "swim" },
	GravitonHippo = { "ground", "walk", "walk", "float" },
	VortexOctopus = { "hover", "walk", "walk", "float" },
	SingularitySerpent = { "hover", "walk", "walk", "float" },
	UmbraRaven = { "air", "waddle", "waddle", "fly" },
	QuasarPangolin = { "ground", "walk", "walk", "float" },
	SpiralNautilus = { "hover", "walk", "walk", "swim" },
	VoidKitsune = { "ground", "walk", "bound", "gallop" },
	AmbrosiaBee = { "hover", "walk", "walk", "float" },
	HeraldRooster = { "ground", "waddle", "waddle", "gallop" },
	HalcyonKingfisher = { "air", "waddle", "waddle", "fly" },
	HerculesBeetle = { "ground", "walk", "walk", "float" },
	HopliteBoar = { "ground", "walk", "trot", "gallop" },
	ZeusEagle = { "air", "waddle", "waddle", "fly" },
	OracleDolphin = { "hover", "walk", "walk", "swim" },
	MarbleCerberus = { "ground", "walk", "bound", "gallop" },
	PiscesTwins = { "hover", "walk", "walk", "swim" },
	StarclawCrab = { "ground", "walk", "walk", "float" },
	ScorpioScorpion = { "ground", "walk", "walk", "float" },
	TaurusBull = { "ground", "walk", "trot", "gallop" },
	PolarisBear = { "ground", "stomp", "stomp", "gallop" },
	CapricornSeagoat = { "ground", "walk", "walk", "swim" }, -- sits on its coiled tail
	AriesRam = { "ground", "walk", "trot", "gallop" },
	ZenithGiraffe = { "ground", "walk", "trot", "gallop" },
	-- Day 18 wave 3
	ClockworkCuckoo = { "ground", "hop2", "hop2", "gallop" },
	BygoneDodo = { "ground", "waddle", "waddle", "gallop" },
	PendulumAnkylo = { "ground", "walk", "walk", "float" },
	DialTriceratops = { "ground", "walk", "trot", "gallop" },
	SabreCub = { "ground", "walk", "bound", "gallop" },
	MillenniumCrane = { "ground", "stomp", "stomp", "gallop" },
	ParadoxPtero = { "air", "waddle", "waddle", "fly" },
	EpochMammoth = { "ground", "walk", "walk", "float" },
	RelicPlesio = { "hover", "walk", "walk", "swim" },
	SapdropGecko = { "ground", "walk", "walk", "float" },
	DewdropCapybara = { "ground", "walk", "walk", "float" },
	FruitbeakToucan = { "air", "waddle", "waddle", "fly" },
	BlossomSloth = { "hover", "walk", "walk", "float" },
	SunfurMonkey = { "ground", "waddle", "waddle", "gallop" },
	LanternFirefly = { "hover", "walk", "walk", "float" },
	LeafsailAnt = { "ground", "walk", "walk", "float" },
	CrownQuetzal = { "air", "waddle", "waddle", "fly" },
	RunetailSquirrel = { "ground", "walk", "bound", "gallop" },
	BubblePuffer = { "hover", "walk", "walk", "float" },
	TidepoolPlatypus = { "ground", "walk", "walk", "float" },
	DeepjawCroc = { "ground", "walk", "walk", "float" },
	LanceSwordfish = { "hover", "walk", "walk", "swim" },
	CoralFlamingo = { "ground", "stomp", "stomp", "gallop" },
	WishingStarfish = { "ground", "walk", "walk", "float" },
	HarlequinShrimp = { "ground", "walk", "walk", "float" },
	SunrayLionfish = { "hover", "walk", "walk", "swim" },
	SirenManatee = { "hover", "walk", "walk", "float" },
	DaybreakSunfish = { "hover", "walk", "walk", "swim" },
	EarthdiverBeaver = { "ground", "walk", "walk", "float" },
	LoomSpider = { "ground", "walk", "walk", "float" },
	NectarHummingbird = { "hover", "walk", "walk", "float" },
	DawnFalcon = { "air", "waddle", "waddle", "fly" },
	StarhopKangaroo = { "ground", "hop2", "hop2", "gallop" },
	SunbaskIguana = { "ground", "walk", "walk", "float" },
	RadiantLlama = { "ground", "walk", "trot", "gallop" },
	SunScarab = { "ground", "walk", "walk", "float" },
	-- 2026-12-23: the limited pet of the Release Bundle
	AngelCapybara = { "both", "walk", "trot", "fly" },
	-- 2026-12-24: the pets of Frostfall
	FrostMammoth = { "both", "walk", "trot", "lumber" },
	SnowLeopard = { "both", "walk", "bound", "gallop" },
}
local ANY = { "ground", "walk", "trot", "gallop" }
local LEGLESS = { "hover", "walk", "walk", "swim" }
-- a horse's knee bends forward and its hock back, whatever its near-straight rest leg says
local HORSE = { SkyUnicorn = true, RainbowPegasus = true, AuroraStag = true, DuneCamel = true, BeamCow = true, TaurusBull = true, ZenithGiraffe = true, RadiantLlama = true }

export type Limb = {
	up: number, -- rig part indexes of the upper and the lower part
	lo: number?,
	front: boolean,
	side: number,
	key: string,
	heel: boolean, -- a flat foot hinged at the heel, on the ground (rabbits, the hamster)
	out: number, -- a leg that stands out to the side: how far its foot is from its hip; 0 = a leg under the body
	raised: Vector3?, -- such a leg whose paw is modelled in the air: from its hip to the paw, and where it stands to walk (as its partner)
	stand: Vector3?,
	down: number, -- this frame: how far it has come down, 0..1
	step: number, -- how high its foot is over the ground in this step
	fwd: number,
	turn: CFrame?, -- this frame: its turn about the hip, instead of turnUp and turnLo
	fx: number, -- rest foot point: the bottom centre of the lowest part
	fy: number,
	fz: number,
	wz: number, -- where it steps about while it walks: the middle of the left and the right foot, on the ground, so that a paw set forward or raised at rest does not limp
	wy: number,
	hy: number, -- hip
	hz: number,
	L1: number,
	L2: number, -- 0 = a one-part leg
	up0: number, -- rest directions from straight down, + = forward
	lo0: number,
	bend: number, -- +1 the knee is ahead of the hip-foot line, -1 behind it
	-- this frame: the foot's wanted place, how far the leg is its own (1) instead of on the ground (0), its own turns
	ty: number,
	tz: number,
	free: number,
	a: number,
	b: number,
	turnUp: number,
	turnLo: number,
	move: Vector3, -- a flat foot steps by moving under the body (it has no leg to swing)
}
export type Actor = {
	species: string,
	h: number,
	limbs: { Limb },
	up: { [number]: Limb },
	lo: { [number]: Limb },
	L: number, -- mean leg length
	legs: number, -- 5 legs out to the sides (four, six or eight), 4 two-part legs, 3 four one-part ones, 2 two legs, 0 none
	frontZ: number, -- where the front feet stand
	backZ: number,
	wide: number, -- from the middle to the feet
	toe: number, -- how far a foot's corner dips when its stiff leg swings 12 degrees
	belly: number, -- clear height under the body
	sink: { [Gait]: number }, -- how far the body comes down in a gait, so straight legs reach the ends of their steps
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
	sit: number, -- 0 stand, 1 sit, 2 lie
	loose: boolean, -- a trick plays: the legs go with the body
	calm: boolean, -- Reduced Motion: poses only, no steps, hops or sway
	look: boolean, -- the head follows lookY / lookP (radians against the pet's own front)
	lookY: number,
	lookP: number,
	-- state
	g: Gait,
	old: Gait,
	mix: number,
	ph: number,
	seed: number,
	w: number,
	k: number,
	turn: number,
	v: number,
	sitW: number,
	lieW: number,
	looseW: number,
	beat: number,
	wing: number, -- radians the wings are raised this frame
	squash: number, -- height factor (a pet without legs)
	headY: number,
	headP: number,
	lastY: number,
	vy: number,
	tail: number,
	tailV: number,
	ear: number,
	earV: number,
	-- poses (the wake-up): weight now, weight wanted, seconds to get there
	lean: number,
	perk: number,
	nuz: number,
	wantLean: number,
	wantPerk: number,
	wantNuz: number,
	poseSec: number,
	leanDeg: number,
	hopT: number, -- seconds into a hop, or < 0
}

local function smooth(x: number): number
	return x * x * (3 - 2 * x)
end

local function toward(x: number, want: number, step: number): number
	return if x < want then math.min(want, x + step) else math.max(want, x - step)
end

-- joints = { [part index] = { p = hinge, ... } } as makeRig collects them, all in rig space
-- the body over its feet at phase p: bob (heights), pitch, roll (radians), surge (strides ahead of the even pace)
local function bodyAt(g: Gait, p: number): (number, number, number, number)
	if g.hop then
		local d = g.duty
		if p < d then
			local u = smooth(p / d)
			return 0, rad(g.pitch) * (2 * u - 1) * 0.6, 0, 0.12 * u - p
		end
		local u = (p - d) / (1 - d)
		return 4 * u * (1 - u) * g.bob, rad(g.pitch) * cos(PI * u) * 0.6, 0, 0.12 + 0.88 * u - p
	elseif g.bobN == 1 then
		return g.bob * math.max(0, sin(PI2 * (p - 0.1))), rad(g.pitch) * cos(PI2 * (p - 0.1)), 0, 0
	end
	return g.bob * math.abs(sin(PI * g.bobN * p)), rad(g.pitch) * sin(PI2 * g.bobN * p + 0.6), rad(g.roll) * sin(PI2 * p), 0
end

-- a foot at its own phase q: forward of its rest place and up (leg lengths)
local function footAt(g: Gait, q: number): (number, number)
	if q < g.duty then
		return (0.5 - q / g.duty) * g.reach, 0
	end
	local u = (q - g.duty) / (1 - g.duty)
	return (smooth(u) - 0.5) * g.reach, g.lift * sin(PI * u)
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
	local sum, frontZ, backZ, wide, toe, two, splayed = 0, 0, 0, 0, 0, false, 0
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
				out = 0, raised = nil, stand = nil, down = 0, step = 0, fwd = 0, turn = nil,
				fx = f.X, fy = f.Y, fz = f.Z, wz = f.Z, wy = f.Y, hy = hip.Y, hz = hip.Z,
				L1 = 1, L2 = 0, up0 = 0, lo0 = 0, bend = 1,
				ty = f.Y, tz = f.Z, free = 0, a = 0, b = 0, turnUp = 0, turnLo = 0, move = Vector3.zero,
			}
			if sj then
				two = true
				local knee: Vector3 = sj.p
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
			toe = math.max(toe, parts[if sj then shin else i].Size.Z / 2 * math.sin(math.rad(12)))
		end
	end
	for _, l in limbs do
		for _, o in limbs do
			if o ~= l and o.front == l.front and o.side ~= l.side then
				l.wz = (l.fz + o.fz) / 2
			end
		end
	end
	local n = #limbs
	local s = SPECIES[species] or (if n == 0 then LEGLESS else ANY)
	local frontY, backY = h, h -- the lower front and hind foot at rest: one paw may be raised, a pair in the air hangs
	for _, l in limbs do
		if l.front then
			frontY = math.min(frontY, l.fy)
		else
			backY = math.min(backY, l.fy)
		end
	end
	local low = math.min(frontY, backY)
	for _, l in limbs do
		l.wy = low
	end
	local hangs = (frontY < h and frontY > 0.05 * h) or (backY < h and backY > 0.05 * h)
	-- the parts decide where it is at home, whatever the table says: without legs it hovers or lies on the ground, with legs and no wings it
	-- walks, with both it does either
	local home, wings = s[1], byName.WingL ~= nil or byName.WingFL ~= nil
	if n == 0 then
		home = if home == "ground" then "ground" else "hover"
	elseif hangs and home ~= "ground" then
		home = "hover" -- modelled in the air: it never stands
	elseif not wings then
		home = "ground"
	elseif home == "hover" then
		home = "both"
	end
	local walk, run = GAITS[s[2]], GAITS[s[3]]
	local side = n >= 4 and splayed > n / 2
	if side or n > 4 then
		walk = if n == 6 then GAITS.scuttle6 else GAITS.scuttle
		run = walk
	end
	for _, l in limbs do
		l.out = if side then math.max(l.out, 0.5 * sum / n) else 0
	end
	for _, l in limbs do
		if side and l.fy > l.wy + 0.25 * sum / n then
			for _, o in limbs do
				if o ~= l and #l.key == 2 and string.sub(o.key, 1, 1) == string.sub(l.key, 1, 1) then
					local hip, his = joints[l.up].p, joints[o.up].p
					l.out = o.out
					l.raised, l.stand = Vector3.new(l.fx - hip.X, l.fy - hip.Y, l.fz - hip.Z), Vector3.new(his.X - o.fx, o.fy - his.Y, o.fz - his.Z)
				end
			end
		end
	end
	if n == 2 and walk.legs.FL then -- the body decides: on two legs a four-legged gait would move both feet at once
		walk, run = GAITS.stomp, GAITS.stomp
	elseif n > 2 and walk.legs.L then
		walk, run = GAITS.walk, GAITS.trot
	end
	local L = if n > 0 then sum / n else 0.35 * h
	local sink: { [Gait]: number } = {}
	for _, g in { walk, run } do
		local most = 0
		for i = 0, 47 do
			local bob, pitch, _, surge = bodyAt(g, i / 48)
			for _, l in limbs do
				local fwd, lift = footAt(g, (i / 48 - (g.legs[l.key] or 0)) % 1)
				if l.L2 > 0 and not g.hop and lift <= 0 then
					local hip = CFrame.Angles(pitch, 0, 0) * Vector3.new(0, l.hy, l.hz)
					local dz = hip.Z - surge * g.reach * L / g.duty - (l.wz - fwd * L)
					local full = 0.985 * (l.L1 + l.L2)
					most = math.max(most, hip.Y + bob * h - l.wy - sqrt(math.max(0, full * full - dz * dz)))
				end
			end
		end
		sink[g] = if side then 0 else math.min(most, 0.32 * L)
	end
	return {
		species = species, h = h, limbs = limbs, up = up, lo = lo, L = L, sink = sink,
		legs = if n == 0 then 0 elseif side then 5 elseif two then 4 elseif n >= 4 then 3 else 2,
		frontZ = frontZ, backZ = backZ, wide = wide, toe = toe, belly = if bodyI then math.max(0, offsets[bodyI].Position.Y - parts[bodyI].Size.Y / 2) else 0,
		home = home, walk = walk, run = run, fly = if n == 0 and s[4] ~= "float" then "swim" else s[4],
		ds = 0, dyaw = 0, fast = false, stride = nil, air = 0, sit = 0, loose = false, calm = false, look = false, lookY = 0, lookP = 0,
		g = walk, old = walk, mix = 1, ph = 0, seed = math.random() * 10, w = 0, k = 0, turn = 0, v = 0, sitW = 0, lieW = 0, looseW = 0,
		beat = math.random() * PI2, wing = 0, squash = 1, headY = 0, headP = 0, lastY = 0, vy = 0, tail = 0, tailV = 0, ear = 0, earV = 0,
		lean = 0, perk = 0, nuz = 0, wantLean = 0, wantPerk = 0, wantNuz = 0, poseSec = 0.4, leanDeg = 28, hopT = -1,
	}
end

function M.Stride(a: Actor, fast: boolean): number
	local g = if fast then a.run else a.walk
	return if g.hop then 1.1 * math.max(a.L, 0.3 * a.h) / g.duty * g.reach else g.reach * a.L / g.duty
end

-- how fast the pet walks (or flies) by itself; longer legs step slower
function M.Speed(a: Actor, fast: boolean): number
	if a.air > 0.5 or a.home == "hover" then
		return (if fast then 8 else 4.5) * sqrt(a.h / 4)
	end
	local g = if fast then a.run else a.walk
	return M.Stride(a, fast) * g.cad / sqrt(math.max(0.4, a.L) / 1.5)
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
			return -rad(46) + s, 0
		end
		return (if l.front then rad(16) else -rad(38)) + s, -l.bend * rad(if l.front then 66 else 40)
	elseif a.fly == "gallop" then
		local r = 1.1 + 0.8 * a.v
		local amp = if a.home == "air" then 18 else 24
		return rad(amp) * sin(PI2 * (r * t + at)), if l.L2 == 0 then 0 else -l.bend * rad(16) * (1 + sin(PI2 * (r * t + at) + 1.9))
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

function M.Step(a: Actor, dt: number, now: number, st: any): CFrame
	dt = math.max(dt, 1e-3)
	local H, L, t = a.h, a.L, now + a.seed
	local air = smooth(clamp(a.air, 0, 1))
	local ds = if a.calm then 0 else a.ds
	a.turn += (clamp(a.dyaw / dt, -6, 6) - a.turn) * math.min(1, dt * 8)
	local moving = ds > 1e-5
	local spins = not moving and not a.calm and math.abs(a.turn) > 0.4
	local speed = ds / dt
	a.v += ((if moving then math.min(1, speed / 6) else 0) - a.v) * math.min(1, dt * 5)

	-- the step cycle
	local g = if a.fast then a.run else a.walk
	if a.w <= 0 then
		a.g, a.old, a.mix, a.ph = g, g, 1, 0
	elseif g ~= a.g then
		a.old, a.g, a.mix = a.g, g, 0
	end
	a.mix = math.min(1, a.mix + dt / 0.25)
	a.w = clamp(a.w + (if moving or spins then dt / 0.2 else -dt / 0.25), 0, 1)
	a.k += ((if moving then 1 else 0.22) - a.k) * math.min(1, dt * 12)
	local stride = a.stride or M.Stride(a, a.fast)
	local reach = a.k * stride / M.Stride(a, a.fast)
	local over = speed / stride / 3.4 -- no legs faster than 3.4 cycles a second: longer steps instead, then some slide
	if over > 1 then
		stride *= over
		reach *= math.min(1.5, over)
	end
	a.ph = (a.ph + (if moving then ds / stride else math.abs(a.turn) * dt)) % 1
	local w = smooth(a.w) * (1 - air)
	local bob, pitch, roll, surge = bodyAt(a.g, a.ph)
	if a.mix < 1 then
		local b1, p1, r1, s1 = bodyAt(a.old, a.ph)
		local m = a.mix
		bob, pitch, roll, surge = b1 + (bob - b1) * m, p1 + (pitch - p1) * m, r1 + (roll - r1) * m, s1 + (surge - s1) * m
	end
	local lively = if moving then 1 else 0.35
	local x, y, z = 0, bob * H * w * lively, if moving then -surge * stride * w else 0
	pitch *= w * lively
	local calmer = math.min(1, 3 / L) -- the longer the legs, the less it rolls: the sway drags its planted feet sideways
	roll *= w * lively * calmer
	y -= (a.sink[a.old] + (a.sink[a.g] - a.sink[a.old]) * a.mix) * w * a.k
	local yaw = rad(0.6) * sin(PI2 * a.ph) * w * calmer -- more would drag the planted feet sideways

	if a.legs == 2 or a.legs == 3 and a.g.hop then
		y += a.toe * w -- Day 11: a chunky foot's toe and heel corners dip as the stiff leg swings
		y += 0.012 * H * w + math.abs(sin(roll)) * a.wide + math.abs(sin(pitch)) * (0.2 * L + math.max(math.abs(a.frontZ), math.abs(a.backZ))) -- a stiff leg cannot give way: the waddle or the hop goes over the foot, not through the ground
	end

	-- sitting and lying down
	a.sitW = toward(a.sitW, if a.sit >= 1 then 1 else 0, dt / 0.5)
	a.lieW = toward(a.lieW, if a.sit >= 2 then 1 else 0, dt / 0.6)
	local sit, lie = smooth(a.sitW) * (1 - air), smooth(a.lieW) * (1 - air)
	local drop = 0
	if a.legs == 4 then
		drop = L * 0.42 * sit
		z += 0.1 * L * sit * (1 - lie)
		pitch += rad(14) * sit * (1 - lie)
		drop += (math.max(drop, math.min(0.8 * L, a.belly - 0.02 * H)) - drop) * lie
	elseif a.legs == 3 then -- up on the hind feet
		pitch += rad(11) * sit
		y += sin(rad(11) * sit) * a.backZ
	elseif a.legs == 2 then
		drop = 0.3 * L * sit
		pitch -= rad(6) * sit
	end
	y -= drop

	-- standing: the weight goes from side to side over planted feet
	local still = (1 - w) * (1 - sit) * (1 - air)
	if not a.calm and a.legs ~= 5 then
		x += 0.012 * H * sin(PI2 * 0.35 * t) * still
		roll += rad(1.2) * sin(PI2 * 0.35 * t) * still
	end

	-- flying: hover, lean into the way, bank into a turn, wings on the beat
	if air > 0 then
		local heavy = a.fly == "lumber"
		local f = clamp(2.5 * sqrt(4 / H), 1.2, 3.2) * (1 + 0.3 * a.v) * (if heavy then 0.65 else 1)
		a.beat = (a.beat + PI2 * f * dt) % PI2
		local beat = sin(a.beat + 0.35 * sin(a.beat)) -- the downstroke is the quick half
		a.wing = if a.calm then 0 elseif a.fly == "swim" then rad(9) * sin(PI2 * 0.5 * t) else (rad(30) * beat + rad(6)) * air
		if not a.calm then
			y += (0.04 * H * sin(2.2 * t) - (if a.fly == "fly" then 0.025 * H * beat elseif heavy then 0.05 * H * beat else 0)) * air
			if heavy then
				roll += rad(4.5) * sin(1.5 * t) * air
				pitch += rad(4) * sin(a.beat + 0.8) * air
			end
		end
		pitch -= rad(8) * a.v * air
		roll += clamp(a.turn * 0.22, -0.35, 0.35) * air
		if a.fly == "swim" and not a.calm then
			yaw += rad(6) * sin(PI2 * 0.7 * t) * air
		end
	else
		a.wing = 0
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
		local deg = -rad(a.leanDeg) * lean
		local about = if air > 0.5 then CFrame.new(0, 0.5 * H, 0) else CFrame.new(0, 0, a.frontZ)
		body = about * CFrame.Angles(deg, 0, 0) * about:Inverse() * body
		pitch += deg
	end
	if nuz > 0 then
		body *= CFrame.Angles(-rad(6) * nuz, 0, 0)
	end

	-- a pet without legs squashes and stretches instead
	if a.legs == 0 and a.home == "ground" then
		local q = if a.g.hop and w > 0 then 4 * math.max(0, bob / a.g.bob) * 0.06 - 0.1 * (if bob <= 0 then sin(PI * a.ph / a.g.duty) else 0) else 0
		a.squash = (1 + (if a.calm then 0 else q) * w) * (1 - 0.22 * sit)
	end

	-- the legs
	a.looseW = toward(a.looseW, if a.loose then 1 else 0, dt * 7)
	local free = math.max(air, smooth(a.looseW), tuck)
	for _, l in a.limbs do
		local fwd, lift, own = 0, 0, 0
		if w > 0 then
			if a.g.hop then
				own = hopTurn(a.g, l, a.ph) * w * lively
			else
				fwd, lift = footAt(a.g, (a.ph - (a.g.legs[l.key] or 0)) % 1)
				if a.mix < 1 then
					local f1, l1 = 0, 0
					if not a.old.hop then
						f1, l1 = footAt(a.old, (a.ph - (a.old.legs[l.key] or 0)) % 1)
					end
					fwd, lift = f1 + (fwd - f1) * a.mix, l1 + (lift - l1) * a.mix
				end
				fwd, lift = fwd * L * reach * w, lift * L * w * (if moving then 1 else 0.6)
			end
		end
		if lie > 0 then
			fwd += (if l.front then 0.6 else 0.15) * L * lie
		end
		l.ty, l.tz = l.fy + (l.wy - l.fy) * w + lift, l.fz + (l.wz - l.fz) * w - fwd
		l.free, l.fwd, l.down, l.step = free, fwd, w, lift
		l.a, l.b = 0, 0
		if a.g.hop and w > 0 then
			l.free = 1 -- turns about its own hinge, not aimed at a spot
			l.a = own
		elseif l.heel and (sit > 0 or lean > 0) then
			l.free = math.max(free, sit, lean) -- goes with the body
		elseif a.legs == 2 and sit > 0 then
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

	-- what follows the body: a level head that looks into a turn, a late tail, loose ears
	local look = math.min(1, dt * 8)
	a.headY += ((if a.look then clamp(a.lookY, -0.87, 0.87) else clamp(a.turn * 0.25, -0.5, 0.5)) - a.headY) * look
	a.headP += ((if a.look then clamp(a.lookP, -0.61, 0.61) else 0) - a.headP) * look
	local vy = (y - a.lastY) / dt / H
	a.lastY = y
	local e = math.min(dt, 1 / 30)
	a.tailV += (-a.tail * 81 - a.tailV * 6.3 - vy * 16) * e
	a.tail = clamp(a.tail + a.tailV * e, -0.5, 0.5)
	a.earV += (-a.ear * 196 - a.earV * 8.4 - vy * 40) * e
	a.ear = clamp(a.ear + a.earV * e, -0.5, 0.5)
	if st and not st.dead then
		st.headP += a.headP - (if a.look then 0.9 else 0.6) * pitch + 0.2 * perk
		st.headY += a.headY
		st.headR += 0.2 * nuz
		st.tailY += clamp(-a.turn * 0.12, -0.4, 0.4) + 0.12 * w * sin(PI2 * a.ph) + (if a.calm then 0.1 else 0.3) * nuz * sin(t * 16)
			- (if a.fly == "swim" then rad(16) * sin(PI2 * 0.7 * t - 1.1) * air else 0)
		st.tailP += a.tail + 0.25 * perk
		st.earP += a.ear + 0.25 * perk
		st.wingR += a.wing
	end
	return if a.calm and air <= 0 and lean <= 0 and sit <= 0 then IDENT else body
end

-- the hip and knee turns that put the foot at (ty, tz); body = the parent part's frame, so the foot stays where it is
-- while the body moves over it
function M.Solve(l: Limb, body: CFrame)
	l.move = Vector3.zero
	if l.out > 0 then -- round the hip: its foot goes back as fast as the body goes ahead, and up on its way to the next step; in the air it hangs
		local k = 1 - l.free
		l.turnUp, l.turnLo = 0, 0
		l.turn = CFrame.fromEulerAnglesYXZ(0, l.side * math.asin(clamp(l.fwd / l.out, -0.55, 0.55)) * k, l.side * (atan2(if l.raised then l.step else l.ty - l.fy, l.out) * k - 0.25 * l.free))
		if l.raised and l.stand then -- a paw held up comes down first
			local from, to = l.raised.Unit, l.stand.Unit
			local axis = from:Cross(to)
			if axis.Magnitude > 0.01 then
				l.turn = (l.turn :: CFrame) * CFrame.fromAxisAngle(axis.Unit, atan2(axis.Magnitude, from:Dot(to)) * l.down * k)
			end
		end
		return
	end
	if l.free >= 1 then
		l.turnUp, l.turnLo = l.a, l.b
		return
	end
	local p = body:PointToObjectSpace(Vector3.new(l.fx, l.ty, l.tz))
	if l.heel then
		l.move = (p - Vector3.new(l.fx, l.fy, l.fz)) * (1 - l.free)
		l.turnUp, l.turnLo = l.a * l.free - 1.2 * (l.ty - l.fy), 0 -- toes down while the foot is up
		return
	end
	local dy, dz = l.hy - p.Y, l.hz - p.Z
	local base = atan2(dz, dy)
	local ua, ub: number
	if l.L2 == 0 then
		ua, ub = base - l.up0, 0
	else
		local L1, L2 = l.L1, l.L2
		local d = clamp(sqrt(dy * dy + dz * dz), math.abs(L1 - L2) + 0.02, L1 + L2 - 0.005)
		local up = base + l.bend * acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1))
		local lo = up - l.bend * (PI - acos(clamp((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1)))
		ua, ub = up - l.up0, (lo - up) - (l.lo0 - l.up0)
	end
	local f = l.free
	l.turnUp, l.turnLo = ua + (l.a - ua) * f, ub + (l.b - ub) * f
end

return M
