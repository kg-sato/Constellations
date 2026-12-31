--!strict
-- Bodies (owner, 2026-12-27: "make sure they all have well made ... walking / movement animations", the new wings are the bar): how each body plan
-- carries itself, and the small character of every creature on top. Data only: Pets/PetGait moves the body and the legs by it, Pets/PetBody the rest.
-- Learned from real animals: docs/CREATURE_WALK.md. Nothing here names a part; a creature has what it has.
--
-- A gait: duty = the share of a step a foot is down, reach = its way on the ground (leg lengths), lift = how high it swings (leg lengths), peak = when
-- (below 1 early, above 1 late), over = how far it reaches beyond its place before it comes down, legs = when each leg's step begins, cad = steps a
-- second at a leg length of 1.5, hop = in the air for the rest of the step.
-- A plan (degrees; h = shares of its height):
--   Walk, Run     its gaits            Low      h it goes lower as it walks        Acc    how far it leans back to set off and nods as it stops
--   Bob h, Pitch, Roll, Sway h, Yaw    the body over the feet that carry it: up over a straight leg, over to that side, the shoulder ahead with
--                                      its leg (Yaw below 0: against it, as one that swings its arms)
--   Settle, Rock, Quick, Damp          what each footfall does to it: a push down (h/s), a push to that side (deg/s), and the spring that takes it
--   Shift, Rise h                      hips and shoulders go with their legs: ahead with the step, up over the planted leg (a big cat's shoulder blades)
--   Level 0..1, Nod, Hold h, Carry, LookW   the head: how much it stays level, dips with each step, stays behind and darts ahead (birds), how it is
--                                      carried on the way (+ = up), how quickly it looks about
--   Tail = { stand, walk, sway, idle, hz, lag }     carried how high at rest and on the way, its swing as it walks and as it stands, how often, how late
--   Arm = { swing, bend, down }        arms: against the legs, the elbow, how far they come down from the drawn pose on the way (0..1)
--   Wing = { fold, hz, up, down, twist, glide, raise }     (raise = held that much higher in the air than drawn) closed how far when it stands (0..1), beats against its size, the beat, its glides (0..1)
--   Swim = { body, tail, fin, hz, tall }    swimmers and hoverers: the wave through the body, in the tail, out along the fins; tall = up and down as a whale does
export type Gait = { duty: number, reach: number, lift: number, peak: number, over: number, legs: { [string]: number }, cad: number, bob: number?, pitch: number?, hop: boolean? }

local M = {}

-- a walk of four beats (hind, fore of the same side, then the other side), a trot (across), a bound
local FOUR, CROSS, LEAP = { HL = 0, FL = 0.23, HR = 0.5, FR = 0.73 }, { FL = 0, HR = 0.03, FR = 0.5, HL = 0.53 }, { HL = 0, HR = 0.08, FL = 0.45, FR = 0.53 }
local TWO = { L = 0, R = 0.5 }
local MANY = { FL = 0, MR = 0.04, NL = 0.08, HR = 0.12, FR = 0.5, ML = 0.54, NR = 0.58, HL = 0.62 } -- a ripple runs down each side
local SIX = { FL = 0, MR = 0.05, HL = 0.1, FR = 0.5, ML = 0.55, HR = 0.6 }
local G: { [string]: Gait } = {
	prowl = { duty = 0.68, reach = 0.86, lift = 0.13, peak = 0.8, over = 0.1, legs = FOUR, cad = 1.6 },
	pad = { duty = 0.62, reach = 0.8, lift = 0.18, peak = 0.8, over = 0.08, legs = FOUR, cad = 1.95 },
	trot = { duty = 0.5, reach = 0.9, lift = 0.24, peak = 0.8, over = 0.08, legs = CROSS, cad = 2.6 },
	bound = { duty = 0.35, reach = 1.06, lift = 0.26, peak = 0.9, over = 0.06, legs = LEAP, cad = 2.4, bob = 0.07, pitch = 9 },
	lumber = { duty = 0.74, reach = 0.68, lift = 0.13, peak = 1.15, over = 0.04, legs = FOUR, cad = 1.35 },
	amble = { duty = 0.6, reach = 0.8, lift = 0.17, peak = 1, over = 0.05, legs = FOUR, cad = 1.9 },
	march = { duty = 0.62, reach = 0.8, lift = 0.24, peak = 0.7, over = 0.1, legs = FOUR, cad = 1.6 },
	crawl = { duty = 0.66, reach = 0.8, lift = 0.16, peak = 0.9, over = 0.05, legs = CROSS, cad = 1.7 },
	drag = { duty = 0.78, reach = 0.58, lift = 0.1, peak = 1.2, over = 0.02, legs = FOUR, cad = 1.15 },
	strut = { duty = 0.6, reach = 0.72, lift = 0.28, peak = 0.75, over = 0.14, legs = TWO, cad = 1.9 },
	stomp = { duty = 0.66, reach = 0.62, lift = 0.2, peak = 1.2, over = 0.05, legs = TWO, cad = 1.35 },
	stride = { duty = 0.62, reach = 0.72, lift = 0.17, peak = 0.9, over = 0.08, legs = TWO, cad = 1.75 },
	waddle = { duty = 0.64, reach = 0.5, lift = 0.13, peak = 1, over = 0, legs = TWO, cad = 2.2 },
	scuttle = { duty = 0.62, reach = 0.5, lift = 0.2, peak = 0.9, over = 0.05, legs = MANY, cad = 2.3 },
	scuttle6 = { duty = 0.6, reach = 0.5, lift = 0.2, peak = 0.9, over = 0.05, legs = SIX, cad = 2.4 },
	hop4 = { duty = 0.36, reach = 0.8, lift = 0, peak = 1, over = 0, legs = {}, cad = 2.1, hop = true, bob = 0.26, pitch = 12 },
	hop2 = { duty = 0.36, reach = 0.5, lift = 0, peak = 1, over = 0, legs = {}, cad = 2.4, hop = true, bob = 0.24, pitch = 8 },
	bounce = { duty = 0.42, reach = 0.5, lift = 0, peak = 1, over = 0, legs = {}, cad = 1.9, hop = true, bob = 0.24, pitch = 7 },
	glide = { duty = 0.65, reach = 0.75, lift = 0.1, peak = 1, over = 0, legs = {}, cad = 1.5 },
}
M.Gaits = G

local BASE = {
	Walk = "pad", Run = "trot", Low = 0, Acc = 0.35, Bob = 0.012, Pitch = 1.5, Roll = 1.2, Sway = 0.008, Yaw = 2, Settle = 0.05, Rock = 4, Quick = 13, Damp = 0.42,
	Shift = 0.12, Rise = 0.008, Level = 0.85, Nod = 1.5, Hold = 0, Carry = 0, LookW = 8, Look = 26,
	Tail = { stand = 0, walk = 4, sway = 9, idle = 7, hz = 0.35, lag = 0.16 }, Arm = { swing = 22, bend = 12, down = 0.55 },
	Wing = { fold = 1, hz = 1, up = 30, down = 44, twist = 14, glide = 0.4 }, Swim = { body = 5, tail = 15, fin = 13, hz = 0.65, tall = 0 },
}
local PLANS: { [string]: any } = {
	cat = { Walk = "prowl", Run = "bound", Low = 0.018, Acc = 0.3, Bob = 0.012, Pitch = 1.2, Roll = 1.6, Sway = 0.012, Yaw = 3.5, Settle = 0.03, Rock = 3, Quick = 11, Damp = 0.6, Shift = 0.2, Rise = 0.022, Level = 1, Nod = 0.6, Carry = -4, LookW = 7, Tail = { stand = 2, walk = -5, sway = 8, idle = 11, hz = 0.28, lag = 0.24 } },
	dog = { Walk = "pad", Run = "bound", Low = 0.01, Bob = 0.02, Pitch = 2, Roll = 1.4, Sway = 0.006, Yaw = 2.6, Settle = 0.05, Rock = 4, Quick = 15, Damp = 0.4, Shift = 0.14, Rise = 0.012, Nod = 2.2, Carry = -2, LookW = 11, Tail = { stand = 0, walk = 9, sway = 13, idle = 9, hz = 0.7, lag = 0.15 } },
	heavy = { Walk = "lumber", Run = "lumber", Low = 0.008, Acc = 0.22, Bob = 0.012, Pitch = 1.8, Roll = 3.4, Sway = 0.02, Yaw = 2.6, Settle = 0.12, Rock = 10, Quick = 10, Damp = 0.36, Shift = 0.13, Rise = 0.012, Level = 0.55, Nod = 3.4, Carry = -3, LookW = 5, Look = 20, Tail = { stand = 0, walk = 2, sway = 10, idle = 8, hz = 0.45, lag = 0.14 } },
	hoof = { Walk = "march", Run = "trot", Acc = 0.4, Bob = 0.019, Pitch = 1.6, Roll = 1, Sway = 0.005, Yaw = 1.8, Settle = 0.05, Rock = 3, Quick = 14, Damp = 0.42, Shift = 0.12, Rise = 0.01, Level = 0.6, Nod = 5, Carry = 4, LookW = 8, Tail = { stand = 0, walk = 7, sway = 10, idle = 12, hz = 0.5, lag = 0.2 } },
	raptor = { Walk = "strut", Run = "strut", Low = 0.012, Acc = 0.5, Bob = 0.02, Pitch = 3, Roll = 3.5, Sway = 0.018, Yaw = 6, Settle = 0.07, Rock = 6, Quick = 15, Damp = 0.42, Shift = 0.16, Rise = 0.01, Level = 1, Nod = 0, Hold = 0.035, Carry = 0, LookW = 18, Look = 38, Tail = { stand = 0, walk = 6, sway = 11, idle = 5, hz = 0.4, lag = 0.12 }, Arm = { swing = 8, bend = 6, down = 0 } },
	bird = { Walk = "stride", Run = "stride", Acc = 0.4, Bob = 0.012, Pitch = 1.6, Roll = 5, Sway = 0.02, Yaw = 5, Settle = 0.06, Rock = 7, Quick = 14, Damp = 0.45, Shift = 0.12, Rise = 0.008, Level = 1, Nod = 0, Hold = 0.028, Carry = 2, LookW = 19, Look = 42, Tail = { stand = 0, walk = 3, sway = 7, idle = 4, hz = 0.4, lag = 0.12 } },
	drake = { Walk = "prowl", Run = "trot", Low = 0.012, Acc = 0.35, Bob = 0.016, Pitch = 1.7, Roll = 2.2, Sway = 0.013, Yaw = 3.2, Settle = 0.07, Rock = 6, Quick = 11, Damp = 0.45, Shift = 0.17, Rise = 0.016, Level = 0.9, Nod = 2.2, Carry = 3, LookW = 6, Look = 34, Tail = { stand = 0, walk = 4, sway = 12, idle = 9, hz = 0.3, lag = 0.22 }, Wing = { fold = 1, hz = 0.9, up = 34, down = 48, twist = 15, glide = 0.5 } },
	wyvern = { Walk = "strut", Run = "strut", Low = 0.02, Bob = 0.016, Pitch = 3, Roll = 4.5, Sway = 0.022, Yaw = 6, Settle = 0.09, Rock = 8, Quick = 12, Damp = 0.4, Shift = 0.16, Level = 0.9, Nod = 1, Hold = 0.014, Carry = 0, LookW = 10, Look = 34, Tail = { stand = 0, walk = 5, sway = 12, idle = 8, hz = 0.35, lag = 0.18 }, Wing = { fold = 0.95, hz = 1, up = 34, down = 50, twist = 16, glide = 0.4 } },
	serpent = { Walk = "glide", Run = "glide", Bob = 0, Settle = 0, Level = 0.9, Nod = 0, Carry = 4, LookW = 6, Look = 30, Tail = { stand = 0, walk = 0, sway = 14, idle = 9, hz = 0.4, lag = 0.26 }, Swim = { body = 6, tail = 17, hz = 0.5, tall = 0 } },
	fish = { Walk = "glide", Run = "glide", Bob = 0, Settle = 0, Level = 0.5, Nod = 0, LookW = 6, Look = 14, Tail = { stand = 0, walk = 0, sway = 0, idle = 0, hz = 0.4, lag = 0.1 }, Swim = { body = 6, tail = 20, hz = 0.75, tall = 0 } },
	whale = { Walk = "glide", Run = "glide", Bob = 0, Settle = 0, Level = 0.5, Nod = 0, LookW = 4, Look = 12, Tail = { stand = 0, walk = 0, sway = 0, idle = 0, hz = 0.3, lag = 0.12 }, Swim = { body = 5, tail = 17, hz = 0.36, tall = 1 } },
	kraken = { Walk = "glide", Run = "glide", Bob = 0, Settle = 0, Level = 0.6, Nod = 0, LookW = 5, Look = 20, Swim = { body = 3, tail = 14, hz = 0.42, tall = 1 } },
	insect = { Walk = "scuttle", Run = "scuttle", Bob = 0.006, Pitch = 0.8, Roll = 1.6, Sway = 0.008, Yaw = 2.2, Settle = 0.02, Rock = 3, Quick = 20, Damp = 0.5, Shift = 0.05, Rise = 0, Level = 0.6, Nod = 1, LookW = 16, Look = 24, Tail = { stand = 0, walk = 0, sway = 5, idle = 5, hz = 0.6, lag = 0.1 }, Arm = { swing = 7, bend = 6, down = 0 }, Wing = { fold = 1, hz = 3.4, up = 18, down = 26, twist = 9, glide = 0 } },
	spider = { Walk = "scuttle", Run = "scuttle", Low = 0.02, Bob = 0.012, Pitch = 1.4, Roll = 2.2, Sway = 0.012, Yaw = 2.6, Settle = 0.03, Rock = 4, Quick = 17, Damp = 0.4, Shift = 0.04, Level = 0.5, Nod = 1.4, LookW = 20, Look = 18, Tail = { stand = 0, walk = 2, sway = 6, idle = 6, hz = 0.5, lag = 0.14 }, Arm = { swing = 9, bend = 7, down = 0 } },
	crab = { Walk = "scuttle", Run = "scuttle", Bob = 0.012, Pitch = 1, Roll = 2.8, Sway = 0.014, Yaw = 2, Settle = 0.05, Rock = 6, Quick = 15, Damp = 0.4, Shift = 0.04, Level = 0.6, Nod = 1, LookW = 14, Look = 16, Tail = { stand = 0, walk = 0, sway = 6, idle = 5, hz = 0.6, lag = 0.12 }, Arm = { swing = 7, bend = 8, down = 0 } },
	brute = { Walk = "stomp", Run = "stomp", Low = 0.015, Acc = 0.3, Bob = 0.02, Pitch = 2, Roll = 7.5, Sway = 0.048, Yaw = -8, Settle = 0.13, Rock = 11, Quick = 10.5, Damp = 0.38, Shift = 0.14, Rise = 0, Level = 0.7, Nod = 3, Carry = -2, LookW = 6, Look = 28, Tail = { stand = 0, walk = 4, sway = 12, idle = 8, hz = 0.5, lag = 0.15 }, Arm = { swing = 40, bend = 22, down = 0.85 } },
	mech = { Walk = "pad", Run = "trot", Bob = 0.01, Pitch = 1.2, Roll = 1.2, Sway = 0.006, Yaw = 1.6, Settle = 0.09, Rock = 6, Quick = 22, Damp = 0.3, Shift = 0.1, Rise = 0.008, Level = 1, Nod = 0.5, LookW = 22, Look = 34, Tail = { stand = 0, walk = 4, sway = 7, idle = 5, hz = 0.5, lag = 0.1 }, Swim = { body = 3, tail = 8, hz = 0.5, tall = 0 } },
	shell = { Walk = "drag", Run = "amble", Bob = 0.008, Pitch = 2.4, Roll = 3, Sway = 0.016, Yaw = 2.6, Settle = 0.09, Rock = 8, Quick = 9, Damp = 0.4, Shift = 0.1, Rise = 0.006, Level = 0.8, Nod = 3.4, Carry = 2, LookW = 4.5, Look = 30, Tail = { stand = 0, walk = 0, sway = 9, idle = 6, hz = 0.4, lag = 0.12 } },
	lizard = { Walk = "crawl", Run = "crawl", Low = 0.012, Bob = 0.006, Pitch = 1, Roll = 1.8, Sway = 0.012, Yaw = 6.5, Settle = 0.03, Rock = 3, Quick = 13, Damp = 0.5, Shift = 0.1, Rise = 0.004, Level = 0.7, Nod = 0.8, LookW = 13, Look = 26, Tail = { stand = 0, walk = 0, sway = 17, idle = 8, hz = 0.35, lag = 0.2 } },
	saur = { Walk = "lumber", Run = "lumber", Low = 0.01, Bob = 0.014, Pitch = 2.4, Roll = 3, Sway = 0.018, Yaw = 3.6, Settle = 0.12, Rock = 9, Quick = 10, Damp = 0.38, Shift = 0.13, Rise = 0.01, Level = 0.75, Nod = 3.2, Carry = 0, LookW = 6, Look = 30, Tail = { stand = 0, walk = 3, sway = 14, idle = 9, hz = 0.35, lag = 0.18 }, Arm = { swing = 9, bend = 8, down = 0 } },
	hopper = { Walk = "hop4", Run = "hop4", Acc = 0.3, Bob = 0, Pitch = 0, Roll = 0, Sway = 0, Yaw = 0, Settle = 0.12, Rock = 0, Quick = 15, Damp = 0.4, Shift = 0, Rise = 0, Level = 0.8, Nod = 0, LookW = 14, Look = 34, Tail = { stand = 0, walk = 0, sway = 4, idle = 8, hz = 0.8, lag = 0.16 }, Arm = { swing = 10, bend = 8, down = 0.2 } },
	blob = { Walk = "bounce", Run = "bounce", Settle = 0.1, Quick = 12, Damp = 0.28, LookW = 8, Look = 24, Arm = { swing = 16, bend = 8, down = 0.3 } },
}

-- Id = { plan, where it is at home (ground, air, both, hover), its legs in the air (fly = tucked, float = a slow paddle, gallop = running on air,
-- swim, lumber = a slow paddle under heavy beats), and its character:
--   W 0..1 weight (0.5 = as the plan): heavy steps slower, sinks deeper, settles longer        T      its tempo
--   Proud (degrees)   breast and head up          Sneak 0..1   low, head down, slower          Spring 0..1   light on its feet
--   Swag              how much it rolls and swings its hips        Lift   how high it lifts its feet        Limp = the leg that drags
-- and whatever else of the plan is its own }
local C: { [string]: any } = {
	SkyChick = { "raptor", "ground", "gallop", W = 0.1, T = 1.15, Spring = 0.6, Look = 48 }, -- a hatchling: quick, jerky, always looking about
	CloverLadybug = { "insect", "ground", "float", W = 0.75, T = 0.85 }, -- a small samurai tank
	WindBunny = { "hopper", "ground", "gallop", W = 0.2, Spring = 0.8 }, -- crouched, then gone
	CloudPuppy = { "dog", "ground", "gallop", W = 0.7, T = 0.9, Swag = 1.2 }, -- a mastiff, big paws, rolls a little
	GoldenRobin = { "bird", "air", "fly", W = 0.35, Proud = 5 }, -- a war-hawk with its breast out
	BalloonPiglet = { "heavy", "air", "float", W = 0.15, T = 1.1, Spring = 0.7 }, -- light for its bulk: the balloons carry it
	SunrisePeacock = { "raptor", "ground", "gallop", W = 0.4, T = 0.8, Proud = 8, Swag = 1.3 }, -- struts, slow and vain
	ZephyrDragonfly = { "insect", "hover", "float", W = 0.2, T = 1.2, Wing = { hz = 4.2 } }, -- darts, never quite still
	CloudSlime = { "blob", "ground", "float", W = 0.6, T = 0.9 }, -- a wobbling heap
	GumdropFrog = { "hopper", "ground", "gallop", W = 0.65, T = 0.9 }, -- squat, one hop at a time
	PrismFox = { "dog", "ground", "gallop", W = 0.15, T = 1.1, Sneak = 0.5, Tail = { lag = 0.26 } }, -- lean and low, on its toes
	SkyUnicorn = { "hoof", "ground", "gallop", W = 0.4, T = 1.05, Proud = 4 }, -- a war horse that wants to go
	SherbetMacaw = { "bird", "air", "fly", W = 0.35, T = 1.1, Swag = 1.3, Look = 48 }, -- rolls from foot to foot, curious
	RainbowPegasus = { "hoof", "air", "gallop", W = 0.35, Proud = 6, Spring = 0.3 }, -- dances more than it walks
	KaleidoChameleon = { "lizard", "ground", "float", W = 0.4, T = 0.55, Swag = 1.5, Level = 1 }, -- a slow rocking tread, feels every step
	SpectrumGlider = { "wyvern", "both", "fly", W = 0.3, Wing = { glide = 0.8 } }, -- a sail: few beats, long glides
	SparkWolf = { "dog", "ground", "gallop", W = 0.4, T = 1.1, Carry = -6 }, -- head low, a hunter's trot
	StaticHedgehog = { "heavy", "ground", "float", W = 0.3, T = 1.35 }, -- short quick steps under a heavy coat
	CoilSnail = { "shell", "ground", "float", W = 0.8, T = 0.7 }, -- glides, the house sways after it
	ThunderOwl = { "bird", "air", "fly", W = 0.55, T = 0.85, Look = 70, LookW = 22 }, -- turns its head where the body does not go
	LightningGriffin = { "drake", "both", "fly", W = 0.4, Proud = 6 }, -- an eagle in front, a lion behind
	TempestRhino = { "heavy", "ground", "float", W = 0.85, T = 0.95, Carry = -8 }, -- horn down, a ram that walks
	StormDragon = { "drake", "both", "fly", W = 0.6, Swag = 1.1, Wing = { raise = 30 } }, -- thunder in every step
	TeslaEel = { "serpent", "hover", "swim", W = 0.2, Swim = { hz = 0.8 } }, -- quick short waves
	StarHamster = { "brute", "air", "float", W = 0.15, T = 1.2, Spring = 0.5 }, -- floats along on tiptoe
	RadarBat = { "wyvern", "air", "fly", W = 0.25, T = 1.15, Look = 46, Wing = { hz = 1.4 } }, -- nervous, ears first
	MechaDog = { "mech", "ground", "gallop", W = 0.5, T = 1.05 }, -- exact steps, stops dead
	CometTadpole = { "fish", "hover", "swim", W = 0.2, Swim = { hz = 1.1, tail = 26 } }, -- all tail
	AstroCat = { "cat", "both", "float", W = 0.35, T = 0.95, Tail = { idle = 15 } }, -- weightless paws, a bored tail
	PlanetOtter = { "brute", "ground", "float", W = 0.4, T = 1.1, Swag = 1.2, Arm = { down = 0.2 } }, -- a wrestler that keeps its arms up
	OrbitDrone = { "mech", "hover", "float", W = 0.3, Swim = { hz = 0.7 } }, -- holds its place like a gyroscope
	VoyagerAlbatross = { "bird", "air", "fly", W = 0.55, T = 0.8, Swag = 1.6, Wing = { glide = 0.85, hz = 0.75 } }, -- clumsy on foot, a sail in the air
	AlienJelly = { "kraken", "hover", "float", W = 0.15, Swim = { hz = 0.55, tail = 17 } }, -- pulses and drifts
	DustArmadillo = { "heavy", "ground", "float", W = 0.45, T = 1.2 }, -- trundles, close to the ground
	SlumberKoala = { "brute", "ground", "float", W = 0.7, T = 0.65, Swag = 1.4, Carry = -9 }, -- half asleep, sways
	LunaMoth = { "insect", "hover", "float", W = 0.15, Wing = { hz = 0.8, up = 30, down = 40 } }, -- soft slow wing beats
	MoonRabbit = { "hopper", "ground", "gallop", W = 0.55, T = 0.95, Arm = { down = 0 } }, -- hops with its drum
	CraterGolem = { "brute", "ground", "gallop", W = 1, T = 0.75, Limp = "LegL", Swag = 1.1 }, -- a limping golem: the left leg drags
	LunarWolf = { "dog", "ground", "gallop", W = 0.35, Sneak = 0.6, T = 0.95 }, -- stalks, never hurries
	SeleneSwan = { "bird", "air", "fly", W = 0.45, T = 0.85, Proud = 6, Swag = 1.4 }, -- dignity that waddles
	GalaxyShark = { "fish", "hover", "swim", W = 0.65, Swim = { fin = 8, hz = 0.6, body = 7 } }, -- a hunter's slow sweep
	TwinkleSeahorse = { "serpent", "hover", "float", W = 0.2, Proud = 4, Swim = { fin = 22, hz = 0.6 } }, -- upright, sways on the spot
	DipperPelican = { "bird", "air", "fly", W = 0.6, T = 0.9, Swag = 1.5 }, -- the bag swings, the feet follow
	NovaCaterpillar = { "insect", "ground", "float", W = 0.6, T = 0.8 }, -- a ripple from ring to ring
	MeteorManta = { "fish", "hover", "swim", W = 0.6, Swim = { fin = 24, hz = 0.4, tail = 14 } }, -- flies through water
	CosmicLion = { "cat", "ground", "gallop", W = 0.6, T = 0.85, Proud = 4 }, -- a king: slow, shoulders rolling
	StarlightPhoenix = { "bird", "air", "fly", W = 0.35, Proud = 5, Wing = { hz = 0.85, glide = 0.6 } }, -- burns quietly, long beats
	NebulaDragon = { "drake", "both", "fly", W = 0.6, T = 0.85, Carry = 5 }, -- old and sure of itself
	CinderSalamander = { "lizard", "ground", "float", W = 0.45, T = 1 }, -- a low sway, the frill ticks
	AshVulture = { "raptor", "air", "fly", W = 0.5, T = 0.85, Carry = -12, Look = 50 }, -- hunched, one shoulder at a time
	BlazePanda = { "heavy", "ground", "gallop", W = 0.75, Swag = 1.35 }, -- rolls like a drum
	DuneCamel = { "hoof", "ground", "gallop", W = 0.6, T = 0.8, Swag = 2.2, Nod = 8 }, -- the ship of the desert rocks
	MagmaHound = { "dog", "ground", "gallop", W = 0.7, T = 0.9, Carry = -4 }, -- a guard dog of stone
	LavaTortoise = { "shell", "ground", "float", W = 1, T = 0.75 }, -- a mountain moves
	PlasmaRex = { "saur", "ground", "gallop", W = 0.8, T = 0.95, Swag = 1.3 }, -- every step an earthquake
	EmberWyrm = { "wyvern", "ground", "fly", W = 0.75, T = 0.7, Proud = 5, Wing = { fold = 0.45 } }, -- a king that drags its train
	RingletSeal = { "lizard", "ground", "float", W = 0.7, T = 0.8, Bob = 0.03 }, -- heaves itself along
	SnowPenguin = { "brute", "ground", "float", W = 0.35, T = 1.2, Walk = "waddle", Swag = 1.7, Arm = { down = 0 } }, -- waddles with great purpose
	HollyCardinal = { "bird", "air", "fly", W = 0.2, T = 1.2, Look = 50 }, -- light and quick
	GlacierOx = { "hoof", "ground", "gallop", W = 0.95, T = 0.8, Nod = 7, Carry = -6 }, -- pulls an unseen plough
	IcefallKoi = { "serpent", "hover", "swim", W = 0.45, Swim = { hz = 0.5 } }, -- water that swims
	FrostYeti = { "brute", "ground", "gallop", W = 0.95, T = 0.8, Swag = 1.3, Carry = -5 }, -- knuckles low, an avalanche on two legs
	CrystalWhale = { "whale", "hover", "swim", W = 1, Swim = { fin = 17 } }, -- slow as ice
	AuroraStag = { "hoof", "ground", "gallop", W = 0.3, Proud = 7, Spring = 0.35 }, -- lifts every hoof, the crown stays level
	HoverBot = { "mech", "hover", "float", W = 0.35 }, -- bobs like a cork
	NeonAxolotl = { "lizard", "ground", "float", W = 0.25, T = 1.15, Swag = 1.2 }, -- wriggles
	CyberAlien = { "brute", "ground", "gallop", W = 0.35, T = 0.9, Sneak = 0.5, Arm = { down = 0.5 } }, -- creeps on long legs
	CircuitCobra = { "serpent", "ground", "float", W = 0.55 }, -- sways before it strikes
	PhotonMantis = { "insect", "ground", "float", W = 0.3, T = 0.6, Bob = 0.02, Swag = 1.8 }, -- rocks like a leaf in the wind
	LaserPanther = { "cat", "ground", "gallop", W = 0.4, Sneak = 0.9, T = 0.9 }, -- belly to the ground
	SaucerSquid = { "kraken", "hover", "float", W = 0.45 }, -- hangs from its saucer
	BeamCow = { "hoof", "ground", "gallop", W = 0.9, T = 0.85, Nod = 6 }, -- half bull, half machine, all weight
	LureAngler = { "fish", "hover", "swim", W = 0.7, Swim = { hz = 0.5, body = 4 } }, -- hangs in the dark, one lazy stroke
	GravitonHippo = { "heavy", "ground", "float", W = 1, T = 0.85, Swag = 1.2 }, -- the ground bends to it
	VortexOctopus = { "kraken", "hover", "float", W = 0.6, Swim = { hz = 0.36 } }, -- eight arms, eight minds
	SingularitySerpent = { "serpent", "hover", "float", W = 0.7, Swim = { hz = 0.34 }, Tail = { sway = 18 } }, -- coils through a slow orbit
	UmbraRaven = { "raptor", "air", "fly", W = 0.35, T = 1.05, Swag = 1.4, Look = 52 }, -- a sly sidelong hop-walk
	QuasarPangolin = { "brute", "ground", "float", W = 0.55, T = 0.95, Carry = -6, Arm = { down = 0.15 } }, -- walks bent, claws folded
	SpiralNautilus = { "kraken", "hover", "swim", W = 0.5, Swim = { hz = 0.45, body = 6 } }, -- rocks in its shell
	VoidKitsune = { "dog", "ground", "gallop", W = 0.2, T = 0.9, Sneak = 0.3, Tail = { lag = 0.32, sway = 9 } }, -- nine tails that follow like smoke
	AmbrosiaBee = { "insect", "hover", "float", W = 0.4, Wing = { hz = 5 } }, -- a heavy hum
	HeraldRooster = { "raptor", "ground", "gallop", W = 0.45, T = 0.85, Proud = 9, Swag = 1.2 }, -- the parade marches
	HalcyonKingfisher = { "bird", "air", "fly", W = 0.2, T = 1.2, LookW = 24 }, -- a dart waiting
	HerculesBeetle = { "insect", "ground", "float", W = 1, T = 0.7 }, -- carries its horn like a cannon
	HopliteBoar = { "heavy", "ground", "gallop", W = 0.7, T = 1.1, Carry = -6 }, -- a shield wall on the march
	ZeusEagle = { "bird", "air", "fly", W = 0.7, Proud = 6, Wing = { hz = 0.75 } }, -- a throne in the air
	OracleDolphin = { "whale", "hover", "swim", W = 0.3, Swim = { hz = 0.6, tail = 5, body = 6 } }, -- a playful arc
	MarbleCerberus = { "dog", "ground", "gallop", W = 0.8, T = 0.85, Look = 34 }, -- three heads, three minds, one heavy step
	PiscesTwins = { "fish", "hover", "swim", W = 0.4, Swim = { hz = 0.6 } }, -- two that circle
	StarclawCrab = { "crab", "ground", "float", W = 0.9, T = 0.75 }, -- a castle that walks
	ScorpioScorpion = { "spider", "ground", "float", W = 0.7, T = 0.85, Tail = { sway = 4, lag = 0.22 } }, -- the sting keeps watch
	TaurusBull = { "hoof", "ground", "gallop", W = 0.85, T = 0.9, Carry = -7, Swag = 1.4 }, -- shoulders first
	PolarisBear = { "brute", "ground", "gallop", W = 0.85, T = 0.8, Swag = 1.5, Arm = { down = 0.6 } }, -- a bear on its hind legs, rocks from foot to foot
	CapricornSeagoat = { "serpent", "ground", "swim", W = 0.6, Proud = 5 }, -- sits its coil like a throne
	AriesRam = { "hoof", "ground", "gallop", W = 0.55, T = 1, Carry = -3, Proud = 2 }, -- stiff-legged and stubborn
	ZenithGiraffe = { "hoof", "ground", "gallop", W = 0.6, T = 0.75, Nod = 9, Swag = 1.5 }, -- a tower that nods with each stride
	ClockworkCuckoo = { "bird", "ground", "gallop", W = 0.3, Walk = "hop2", LookW = 26 }, -- hops like clockwork
	BygoneDodo = { "raptor", "ground", "gallop", W = 0.6, T = 0.95, Swag = 1.8, Hold = 0.05 }, -- a portly waddle, the head pumps
	PendulumAnkylo = { "saur", "ground", "float", W = 0.9, T = 0.85, Tail = { sway = 24, lag = 0.3 } }, -- the club swings like a pendulum
	DialTriceratops = { "saur", "ground", "gallop", W = 0.85, T = 0.95, Carry = -6 }, -- horns level, tramples on
	SabreCub = { "cat", "ground", "gallop", W = 0.8, T = 0.8, Swag = 1.3, Carry = -6 }, -- heavy in front, a slow slouch
	MillenniumCrane = { "raptor", "ground", "gallop", W = 0.15, T = 0.6, Lift = 1.7, Hold = 0.03, Proud = 4 }, -- lifts each foot as if out of water
	ParadoxPtero = { "wyvern", "air", "fly", W = 0.4, Wing = { glide = 0.7 } }, -- stilts on the ground, a kite in the air
	EpochMammoth = { "heavy", "ground", "float", W = 1, T = 0.7 }, -- time itself, step by step
	RelicPlesio = { "whale", "hover", "swim", W = 0.75, Look = 30, Swim = { fin = 24, tall = 0, hz = 0.4 } }, -- rows with four slow oars
	SapdropGecko = { "lizard", "ground", "float", W = 0.35, T = 1.05, Swag = 1.2 }, -- sticks and lets go
	DewdropCapybara = { "heavy", "ground", "float", W = 0.6, T = 0.9, Nod = 2 }, -- nothing hurries it
	FruitbeakToucan = { "bird", "air", "fly", W = 0.3, T = 1.1, Swag = 1.3 }, -- the beak leads
	BlossomSloth = { "brute", "hover", "float", W = 0.6, T = 0.45, Swim = { hz = 0.3 } }, -- so slow that flowers grow on it
	SunfurMonkey = { "brute", "ground", "gallop", W = 0.25, T = 1.15, Swag = 1.4, Look = 44 }, -- a swagger, the staff swings
	LanternFirefly = { "insect", "hover", "float", W = 0.3, Wing = { hz = 4 } }, -- a lamp that hovers
	LeafsailAnt = { "insect", "ground", "float", W = 0.45, T = 1.1 }, -- carries its sail steady
	CrownQuetzal = { "serpent", "air", "fly", W = 0.35, Proud = 4, Swim = { hz = 0.55 } }, -- a ribbon on the wind
	RunetailSquirrel = { "dog", "ground", "gallop", W = 0.1, T = 1.3, Spring = 0.6, Look = 46, Tail = { lag = 0.28 } }, -- stop and go
	BubblePuffer = { "fish", "hover", "float", W = 0.3, Swim = { hz = 1.3, body = 3, tail = 24 } }, -- a ball with a tiny motor
	TidepoolPlatypus = { "lizard", "ground", "float", W = 0.55, T = 1 }, -- paddles over land
	DeepjawCroc = { "lizard", "ground", "float", W = 0.85, T = 0.7, Swag = 1.25, Look = 16 }, -- the belly just clears the ground
	LanceSwordfish = { "fish", "hover", "swim", W = 0.45, Swim = { hz = 0.9, body = 4 } }, -- a thrown spear
	CoralFlamingo = { "raptor", "ground", "gallop", W = 0.15, T = 0.65, Lift = 1.6, Hold = 0.03 }, -- on stilts, picks its way
	WishingStarfish = { "crab", "ground", "float", W = 0.4, T = 0.9, Arm = { swing = 12 } }, -- cartwheels in its mind
	HarlequinShrimp = { "crab", "ground", "float", W = 0.3, T = 1.1 }, -- a dancer with clubs
	SunrayLionfish = { "fish", "hover", "swim", W = 0.35, Swim = { fin = 18, hz = 0.45, body = 4 } }, -- a banner in the current
	SirenManatee = { "whale", "hover", "float", W = 0.8, Proud = 4, Swim = { fin = 16, hz = 0.32 } }, -- a slow hymn
	DaybreakSunfish = { "fish", "hover", "swim", W = 0.6, Swim = { fin = 20, hz = 0.4, tail = 12 } }, -- sculls with two great fins
	EarthdiverBeaver = { "heavy", "ground", "float", W = 0.75, T = 0.95, Swag = 1.2, Tail = { sway = 6 } }, -- carries the world, slaps its tail
	LoomSpider = { "spider", "ground", "float", W = 0.35, T = 0.8 }, -- plucks the ground like strings
	NectarHummingbird = { "bird", "hover", "float", W = 0.05, Wing = { hz = 4.5, up = 26, down = 30, glide = 0 } }, -- stands in the air
	DawnFalcon = { "bird", "air", "fly", W = 0.6, T = 0.8, Proud = 7 }, -- a pharaoh's step
	StarhopKangaroo = { "hopper", "ground", "gallop", W = 0.65, T = 0.95, Walk = "hop2", Tail = { lag = 0.22 } }, -- boxer's bounce
	SunbaskIguana = { "lizard", "ground", "float", W = 0.75, T = 0.75, Carry = 5 }, -- too warm to hurry
	RadiantLlama = { "hoof", "ground", "gallop", W = 0.4, T = 0.85, Proud = 6, Spring = 0.25 }, -- walks as if on clouds
	SunScarab = { "insect", "ground", "float", W = 0.9, T = 0.6, Bob = 0.01 }, -- the sun moves, very slowly
	AngelCapybara = { "heavy", "both", "fly", W = 0.45, T = 0.9, Nod = 2, Carry = 2 }, -- serene
	FrostMammoth = { "heavy", "both", "lumber", W = 0.95, T = 0.75, Wing = { hz = 0.7 } }, -- snow falls off with each step
	SnowLeopard = { "cat", "both", "gallop", W = 0.35, Sneak = 0.6, Tail = { lag = 0.3, idle = 16 } }, -- silent, a tail as long as the cat
	RimeWolf = { "dog", "ground", "gallop", W = 0.45, Sneak = 0.35, Carry = -5 }, -- breath and frost, patient
	SnowOwlKnight = { "bird", "ground", "gallop", W = 0.65, T = 0.8, Proud = 6, Look = 60 }, -- armour clinks, the head turns
	KrampusRam = { "brute", "ground", "gallop", W = 0.75, T = 0.9, Swag = 1.3, Arm = { down = 0.7 } }, -- chains drag, hooves strike
	FrozenHydra = { "saur", "ground", "gallop", W = 0.9, T = 0.8, Look = 40 }, -- many heads argue, one body walks
	BlizzardTitan = { "brute", "hover", "float", W = 1, Swim = { hz = 0.3, body = 3 } }, -- a storm with fists
	AuroraWyrm = { "serpent", "hover", "swim", W = 0.6, Swim = { hz = 0.36, tail = 20 } }, -- light that flows
}

-- the plan of a creature with its character in it; what is not known gets a plan by its legs
local made: { [string]: any } = {}
function M.Of(species: string, legs: number): any
	local P = made[species]
	if P then
		return P
	end
	local c = C[species] or { if legs == 2 then "brute" elseif legs == 0 then "fish" else "dog", if legs == 0 then "hover" else "ground", if legs == 0 then "swim" else "gallop" }
	P = {}
	for _, from in { BASE, PLANS[c[1]], c } do
		for k, v in from do
			if type(k) == "string" then
				if type(v) == "table" then
					local t = P[k] and table.clone(P[k]) or {}
					for n, x in v do
						t[n] = x
					end
					P[k] = t
				else
					P[k] = v
				end
			end
		end
	end
	local k, sneak, spring, swag, proud = (P.W or 0.5) - 0.5, P.Sneak or 0, P.Spring or 0, P.Swag or 1, P.Proud or 0
	P.Tempo = (P.T or 1) * (1 - 0.3 * k) * (1 - 0.12 * sneak)
	P.Settle *= 1 + 1.4 * k
	P.Rock *= 1 + 1.2 * k
	P.Quick *= 1 - 0.35 * k
	P.Lift = (P.Lift or 1) * (1 + 0.35 * spring) * (1 - 0.3 * math.max(k, 0))
	P.Bob *= 1 + 0.9 * spring
	P.Low += 0.035 * sneak
	P.Carry += 0.8 * proud - 10 * sneak
	P.Chest = 0.35 * proud - 2 * sneak
	P.Roll *= swag
	P.Sway *= swag
	P.Yaw *= swag
	P.Plan, P.Home, P.Fly = c[1], c[2], c[3]
	made[species] = P
	return P
end

return M
