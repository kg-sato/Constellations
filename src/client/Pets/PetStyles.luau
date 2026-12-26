--!strict
-- PetStyles (client, Day 8): a personality per species on top of PetVisualController's joint motions.
--   Attach(model, speciesId, kind, scale?) -> Handle?   kind "Local" (own follower), "Follower", "Pedestal" or "Reveal"
--                                                       (no aura, no automatic tricks). nil for an unknown species.
--   handle:Step(now, lod, idle, flight) -> CFrame       pivot-space body offset for this frame; also fills the joint
--                                                       accent channels that Accent reads. lod 0 near, 1 mid, 2 far.
--   handle:Trick(force?) -> boolean                     play the species' signature move now (false under ReducedMotion,
--                                                       while one plays, or when the near-camera cap is full and not force)
--   handle:Sleep() / handle:Destroy()                   aura off and trick ended (Sleep) / also forgets the model
--   PetStyles.Trick(model, force?) -> boolean           the same for a model that has a handle (default force = true)
--   PetStyles.Get(speciesId) -> Style?                  the species table (tier, trick name, duration)
--   PetStyles.RoleOf(partName, motion) -> number        joint role for Accent (0 = none); PetVisualController's makeRig
--   PetStyles.Accent(handle, role, side, k) -> CFrame?  extra local pose for one joint about its hinge (nil = none)
--   PetStyles.Frame(reduced)                            once per frame, before any Step
--   PetStyles.Load() -> (alive, perSec, tricks)         aura budget in use, for PerfStats / debugging
-- Effects use the vfx_* textures (FXKit.tex): a layer whose texture is not uploaded falls back to its `alt` plain sprite
-- or is skipped, so with every id nil nothing new is drawn. Emitters are made once per pet (aura at Attach, the trick
-- burst at its first trick) and only toggled by Enabled / Rate afterwards; nothing here makes instances per frame.
local FXKit: any = nil
do
	local ok, res = pcall(function()
		return require(script.Parent.Parent:WaitForChild("Flight", 10):WaitForChild("FXKit", 10) :: ModuleScript)
	end)
	if ok then
		FXKit = res
	end
end
local PetLife = require(script.Parent:WaitForChild("PetLife") :: ModuleScript) :: any
local PetStyles = {}

-- tuning -------------------------------------------------------------------------------------------------------------

-- Day 8: aura particles per second for one pet by rarity tier (Common .. Primordial); layers split it by `amount`
local TIER_RATE = { 1.2, 2, 3, 4.2, 5.5, 7.5, 8, 8.4, 8.8, 9.2, 9.5, 9.8, 10, 10.4, 10.8 } -- 2026-12-25: 15 rarities, Primordial = 15
-- trick burst count multiplier by tier, so a Secret's move is a show and a Common's a puff
local TIER_BURST = { 0.6, 0.75, 0.9, 1, 1.25, 1.5, 1.6, 1.65, 1.7, 1.8, 1.85, 1.9, 2, 2.1, 2.2 }
local CAP_ALIVE = 450 -- estimated aura particles alive (rate x mean life) over every styled pet
local CAP_RATE = 240 -- aura particles per second over every styled pet
local MAX_TRICKS = 3 -- tricks at once near the camera (the own follower and forced tricks do not count)
local TRICK_GAP_MIN, TRICK_GAP_RAND = 8, 10 -- seconds between a pet's automatic tricks: 8 to 18
local FLIGHT_AURA = 0.35 -- the own follower in flight: a light trail, never a curtain in front of the chase camera
local MUT_AURA = 0.5 -- a mutated pet already wears PetVFX's MutationAura: ours steps back

-- types --------------------------------------------------------------------------------------------------------------

type Layer = {
	tex: string, -- vfx_* name
	alt: string?, -- plain sprite used while `tex` is not uploaded (nil: the layer waits for `tex`)
	book: string?, -- flipbook mode of `tex` ("loop" | "random" | "once"); `alt` is always a plain sprite
	amount: number, -- aura: share of the tier rate; burst: particle count at tier 4
	life: NumberRange,
	size: number, -- studs at scale 1
	grow: number?, -- end size over full size (default 0.3)
	speed: NumberRange?,
	color: ColorSequence,
	alpha: number?, -- transparency at the held peak (default 0.15)
	accel: Vector3?,
	drag: number?,
	spread: Vector2?,
	spin: NumberRange?,
	at: string?, -- "body" (its volume, default) | "feet" (a point at the pivot) | "head" | "trunk" (the tip of Trunk3)
	flat: boolean?, -- along the ground (a ring layer: see ROUND)
	light: number?, -- LightEmission (default 1; dust 0 and lit by the scene)
	late: number?, -- burst: seconds after burstAt (the second beat of a trick)
}

type Data = {
	model: Model,
	style: Style,
	own: boolean,
	auto: boolean,
	noAura: boolean,
	h: number, -- model height in studs (already scaled)
	len: number, -- model length (Z)
	s: number, -- size roll (1 / 1.75 / 2.5): particle sizes
	phase: number,
	last: number?,
	t: number,
	amp: number, -- idle amplitude, eased toward its target so walking, range and tricks never snap the pose
	trickT: number?,
	slot: boolean,
	burstDone: boolean,
	nextTrick: number,
	body: BasePart?,
	feet: Attachment?,
	aura: { ParticleEmitter },
	auraBase: { number },
	auraM: number,
	load: number,
	rate: number,
	mut: boolean,
	bursts: { ParticleEmitter }?,
	burstN: { number },
	made: { Instance },
	dead: boolean,
	-- joint accent channels (radians), cleared every Step, read by Accent
	headP: number, -- + looks up
	headY: number,
	headR: number,
	jaw: number, -- + opens
	tailY: number,
	tailP: number, -- + lifts
	tailR: number, -- rolls the whole tail to one side (+ the pet's left)
	tailC: number, -- each piece after its root, + uncurls it
	wingR: number, -- + raises (mirrored by side)
	wingP: number,
	fold: number, -- 0..1: the wings laid back along the body (the Angel Capybara)
	bird: CFrame?, -- the Angel Capybara's bird while it visits (PetLife.BirdAt) and how far its wings are raised
	birdUp: number,
	earR: number, -- + flicks out (mirrored)
	earP: number,
	legsP: number,
	armP: number, -- + swings forward / up
	armAlt: number, -- alternating by side
	spin: number, -- rings, halos, crowns, cores
	limb: number, -- tentacle wave amplitude
	thrust: number,
	maneP: number,
	maneR: number,
	trunkP: number, -- a trunk's root, + lifts it
	trunkC: number, -- each piece after it, + curls it up
}

type Style = {
	tier: number,
	trick: string,
	dur: number,
	burstAt: number,
	aims: string?, -- a Motion whose parts the trick turns by itself: their idle swing fades out for it
	idle: (Data, number, number) -> CFrame, -- (handle, clock, amplitude 0..1) -> body offset
	play: (Data, number) -> CFrame, -- (handle, progress 0..1) -> body offset
	aura: { Layer },
	burst: { Layer },
}

-- helpers ------------------------------------------------------------------------------------------------------------

local IDENT = CFrame.new()
local PI = math.pi
local PI2 = math.pi * 2
local WHITE = Color3.new(1, 1, 1)
local NR = NumberRange.new
local V = Vector3.new
local rgb = Color3.fromRGB

local function cs(a: Color3, b: Color3?): ColorSequence
	return ColorSequence.new(a, b or a)
end

local RAINBOW = ColorSequence.new({
	ColorSequenceKeypoint.new(0, rgb(255, 110, 110)),
	ColorSequenceKeypoint.new(0.25, rgb(255, 220, 90)),
	ColorSequenceKeypoint.new(0.5, rgb(110, 255, 150)),
	ColorSequenceKeypoint.new(0.75, rgb(100, 200, 255)),
	ColorSequenceKeypoint.new(1, rgb(220, 120, 255)),
})

local function clamp01(x: number): number
	return if x < 0 then 0 elseif x > 1 then 1 else x
end
local function seg(u: number, a: number, b: number): number
	return clamp01((u - a) / (b - a))
end
local function smooth(x: number): number
	x = clamp01(x)
	return x * x * (3 - 2 * x)
end
local function bell(x: number): number
	return math.sin(PI * clamp01(x))
end
local function arc(x: number): number -- a jump: 0 -> 1 -> 0, parabolic
	x = clamp01(x)
	return 4 * x * (1 - x)
end
-- a 0 -> 1 -> 0 bump `width` seconds long once every `period` seconds
local function pulse(t: number, period: number, width: number): number
	local c = t % period
	return if c < width then math.sin(PI * c / width) else 0
end
-- rotation about the point (0, y, z) of pivot space (y up from the feet, z back from the centre)
local function about(y: number, z: number, rx: number, ry: number, rz: number): CFrame
	return CFrame.new(0, y, z) * CFrame.Angles(rx, ry, rz) * CFrame.new(0, -y, -z)
end
-- servo-like hold-and-turn through `list`, one value per `period`, `trans` seconds to move between them
local function steps(t: number, period: number, list: { number }, trans: number): number
	local c = t / period
	local i = math.floor(c)
	local f = (c - i) * period
	local n = #list
	local a0 = list[(i - 1) % n + 1]
	local a1 = list[i % n + 1]
	return a0 + (a1 - a0) * smooth(f / trans)
end

local OWL_LOOK = { 0, 1.0, 0.2, -0.85, 0 }
local MECH_LOOK = { 0, 0.5, 0.5, -0.45, 0, 0.3 }

-- species ------------------------------------------------------------------------------------------------------------
-- idle(h, t, a): the always-on layer, every amplitude times `a` (lower at mid range, while walking, in flight and under
-- ReducedMotion). play(h, u): the trick over u = 0..1. Both add to the accent channels and return a body offset in the
-- pet's pivot space (feet at y 0, facing -Z), in fractions of its height so Giant and Colossal pets move in proportion.
-- Ground pets keep tricks within about a third of their height sideways so they stay on their pedestal.

local S: { [string]: Style } = {}

-- Common -------------------------------------------------------------------------------------------------------------

S.SkyChick = { -- quick double pecks and little hops; trick: a flutter jump with a twirl
	tier = 1,
	trick = "flutter twirl",
	dur = 1.4,
	burstAt = 0.15,
	idle = function(h: Data, t: number, a: number): CFrame
		local peck = pulse(t, 2.3, 0.22) + pulse(t - 0.32, 2.3, 0.22)
		local hop = pulse(t + 1.1, 3.1, 0.3)
		h.headP -= 0.55 * peck * a
		h.tailY += 0.15 * math.sin(t * 9) * a
		h.wingR += 0.25 * hop * a
		return CFrame.new(0, h.h * 0.07 * hop * a, 0) * CFrame.Angles(-0.1 * peck * a, 0, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local e = bell(seg(u, 0.05, 0.95))
		h.wingR += (0.6 + 0.45 * math.sin(u * 70)) * e
		h.tailP += 0.4 * e
		h.headP += 0.2 * e
		return CFrame.new(0, h.h * 0.4 * arc(seg(u, 0.1, 0.9)), 0) * CFrame.Angles(0, smooth(seg(u, 0.2, 0.8)) * PI2, 0)
	end,
	aura = {
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 1, life = NR(1.2, 1.8), size = 0.28, speed = NR(0.3, 0.8), accel = V(0, 0.4, 0), color = cs(rgb(255, 250, 210), rgb(255, 214, 80)) },
	},
	burst = {
		{ tex = "vfx_feather", amount = 6, life = NR(0.9, 1.4), size = 0.35, grow = 0.8, speed = NR(2, 4), drag = 3, accel = V(0, -2, 0), spin = NR(-120, 120), color = cs(rgb(255, 240, 160), rgb(255, 214, 80)), light = 0.4 },
		{ tex = "vfx_star4", amount = 5, life = NR(0.4, 0.7), size = 0.35, speed = NR(3, 5), drag = 4, color = cs(WHITE, rgb(255, 220, 90)) },
	},
}

S.CloudSlime = { -- jelly wobble and bounce; trick: a big boing with a spin and a splat wobble
	tier = 1,
	trick = "boing splat",
	dur = 1.6,
	burstAt = 0.78,
	idle = function(h: Data, t: number, a: number): CFrame
		local bounce = pulse(t, 2.6, 0.5)
		h.spin += 0.6 * math.sin(t * 0.8) * a
		return CFrame.new(0, h.h * 0.05 * bounce * a, 0) * CFrame.Angles(0.03 * math.sin(t * 2.1) * a, 0, 0.06 * math.sin(t * 3.2) * a)
	end,
	play = function(h: Data, u: number): CFrame
		local squat = -0.08 * bell(seg(u, 0, 0.2))
		local air = 0.55 * arc(seg(u, 0.2, 0.75))
		local land = seg(u, 0.75, 1)
		local wob = 0.16 * math.sin(land * PI * 5) * (1 - land) * (if land > 0 then 1 else 0)
		h.spin += 4 * bell(u)
		return CFrame.new(0, h.h * (squat + air - 0.05 * bell(land * 2)), 0)
			* CFrame.Angles(0, smooth(seg(u, 0.22, 0.72)) * PI2, wob)
	end,
	aura = {
		{ tex = "vfx_bubble", alt = "vfx_glow", amount = 1, life = NR(1.4, 2), size = 0.3, grow = 1.3, speed = NR(0.2, 0.6), accel = V(0, 0.8, 0), color = cs(rgb(255, 190, 230), rgb(170, 220, 255)), alpha = 0.3 },
	},
	burst = {
		{ tex = "vfx_bubble", alt = "vfx_glow", amount = 10, life = NR(0.6, 1), size = 0.4, grow = 1.4, speed = NR(3, 6), drag = 4, accel = V(0, 1, 0), at = "feet", color = cs(rgb(255, 190, 230), rgb(170, 220, 255)), alpha = 0.25 },
	},
}

-- Uncommon -----------------------------------------------------------------------------------------------------------

S.WindBunny = { -- double hops with ear twitches; trick: a backflip
	tier = 2,
	trick = "backflip",
	dur = 1.5,
	burstAt = 0.15,
	idle = function(h: Data, t: number, a: number): CFrame
		local c = t % 2.6
		local hop = arc(seg(c, 0, 0.28)) + 0.7 * arc(seg(c, 0.34, 0.6))
		h.earR += 0.35 * pulse(t + 0.5, 1.7, 0.18) * a
		h.earP += (0.12 * math.sin(t * 1.3) - 0.2 * hop) * a
		h.tailY += 0.2 * math.sin(t * 11) * hop * a
		return CFrame.new(0, h.h * 0.1 * hop * a, 0) * CFrame.Angles(0.06 * hop * a, 0, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local crouch = -0.05 * bell(seg(u, 0, 0.15)) - 0.04 * bell(seg(u, 0.85, 1))
		local flip = smooth(seg(u, 0.18, 0.82)) * PI2
		h.earP -= 0.6 * bell(seg(u, 0.1, 0.9))
		h.legsP += 0.4 * bell(seg(u, 0.15, 0.85))
		return CFrame.new(0, h.h * (crouch + 0.7 * arc(seg(u, 0.15, 0.85))), 0) * about(h.h * 0.5, 0, flip, 0, 0)
	end,
	aura = {
		{ tex = "vfx_wisp", alt = "vfx_streak", amount = 1, life = NR(0.9, 1.4), size = 0.45, grow = 0.6, speed = NR(1.5, 2.5), spread = Vector2.new(30, 30), accel = V(0, 0.3, 0), drag = 1, color = cs(rgb(220, 255, 235), rgb(170, 245, 215)), alpha = 0.35 },
	},
	burst = {
		{ tex = "vfx_dust", alt = "vfx_glow", amount = 6, life = NR(0.5, 0.8), size = 0.6, grow = 1.6, speed = NR(3, 5), spread = Vector2.new(80, 80), drag = 5, at = "feet", color = cs(rgb(235, 255, 245)), alpha = 0.35, light = 0.3 },
		{ tex = "vfx_wisp", alt = "vfx_streak", amount = 4, life = NR(0.5, 0.8), size = 0.6, speed = NR(4, 6), drag = 4, color = cs(rgb(200, 255, 230)), alpha = 0.3 },
	},
}

S.PrismFox = { -- slow fluffy tail swish and curious head tilts; trick: chases its tail twice round
	tier = 2,
	trick = "tail chase",
	dur = 1.8,
	burstAt = 0.5,
	idle = function(h: Data, t: number, a: number): CFrame
		h.tailY += 0.45 * math.sin(t * 1.4) * a
		h.tailP += 0.15 * a
		h.headR += 0.35 * pulse(t, 4.2, 1.2) * a
		h.earR += 0.2 * pulse(t + 2, 3.3, 0.25) * a
		return CFrame.Angles(0, 0.06 * math.sin(t * 0.7) * a, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local e = bell(u)
		h.tailP += 0.5 * e
		h.tailY += 0.5 * e
		h.headY += 0.45 * e
		return CFrame.new(0, h.h * 0.05 * math.abs(math.sin(u * PI * 8)) * e, 0) * CFrame.Angles(0, smooth(u) * PI2 * 2, -0.18 * e)
	end,
	aura = {
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 1, life = NR(1, 1.6), size = 0.3, speed = NR(0.2, 0.6), accel = V(0, 0.3, 0), color = RAINBOW },
	},
	burst = {
		{ tex = "vfx_shard", alt = "vfx_star4", amount = 10, life = NR(0.5, 0.9), size = 0.35, speed = NR(4, 7), drag = 4, spin = NR(-200, 200), color = RAINBOW },
		{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 6, life = NR(0.6, 1), size = 0.4, speed = NR(1, 3), color = RAINBOW },
	},
}

S.SparkWolf = { -- alert head scans and static jitters; trick: a dog shake-off that throws sparks
	tier = 2,
	trick = "static shake-off",
	dur = 1.4,
	burstAt = 0.45,
	idle = function(h: Data, t: number, a: number): CFrame
		local jit = pulse(t, 3.7, 0.35)
		h.headY += 0.35 * math.sin(t * 0.6) * a
		h.tailY += 0.2 * math.sin(t * 8) * a
		h.jaw += 0.06 * (math.sin(t * 6) * 0.5 + 0.5) * a
		return CFrame.new(h.h * 0.012 * jit * math.sin(t * 90) * a, 0, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local e = bell(u)
		local shake = math.sin(u * PI2 * 7) * e
		h.headR += 0.4 * shake
		h.tailY += 0.6 * shake
		h.jaw += 0.15 * e
		return CFrame.new(0, h.h * 0.08 * arc(seg(u, 0.35, 0.6)), 0) * about(h.h * 0.5, 0, 0, 0, 0.32 * shake)
	end,
	aura = {
		{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 1, life = NR(0.2, 0.35), size = 0.55, speed = NR(0, 0.5), color = cs(rgb(255, 250, 200), rgb(120, 190, 255)) },
	},
	burst = {
		{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 8, life = NR(0.2, 0.4), size = 0.7, speed = NR(1, 3), color = cs(rgb(255, 250, 200), rgb(255, 230, 60)) },
		{ tex = "vfx_spark", amount = 10, life = NR(0.3, 0.6), size = 0.3, speed = NR(6, 10), drag = 5, accel = V(0, -6, 0), color = cs(WHITE, rgb(120, 190, 255)) },
	},
}

S.OrbitDrone = { -- hover wobble and a scanner sweep that holds at each end; trick: a rising scan spin
	tier = 2,
	trick = "scan spin",
	dur = 1.8,
	burstAt = 0.5,
	idle = function(h: Data, t: number, a: number): CFrame
		local sweep = math.clamp(1.4 * math.sin(t * 0.55), -1, 1) * 0.45
		h.thrust += 0.25 * math.sin(t * 1.7) * a
		return about(h.h * 0.5, 0, 0.04 * math.sin(t * 2.3) * a, sweep * a, 0.06 * math.sin(t * 1.7) * a)
	end,
	play = function(h: Data, u: number): CFrame
		local e = bell(u)
		h.spin += smooth(u) * PI2 * 3 -- whole turns, so the ring lands where it started
		h.thrust += 0.5 * e
		return CFrame.new(0, h.h * 0.35 * e, 0) * CFrame.Angles(0, smooth(seg(u, 0.1, 0.9)) * PI2 * 2, 0)
	end,
	aura = {
		{ tex = "vfx_gear", amount = 0.4, life = NR(1.2, 1.8), size = 0.3, speed = NR(0.2, 0.5), spin = NR(-90, 90), accel = V(0, 0.3, 0), color = cs(rgb(200, 245, 255), rgb(60, 230, 255)) },
		{ tex = "vfx_spark", amount = 0.6, life = NR(0.3, 0.6), size = 0.25, speed = NR(0, 0.3), color = cs(WHITE, rgb(60, 230, 255)) },
	},
	burst = {
		{ tex = "vfx_ring", amount = 1, life = NR(0.5, 0.5), size = 1.2, grow = 4, flat = true, color = cs(rgb(60, 230, 255)), alpha = 0.2 },
		{ tex = "vfx_spark", amount = 10, life = NR(0.3, 0.6), size = 0.3, speed = NR(5, 8), drag = 4, color = cs(WHITE, rgb(60, 230, 255)) },
	},
}

-- Rare ---------------------------------------------------------------------------------------------------------------

S.CloudPuppy = { -- happy bounce bursts and a very fast wag; trick: zoomies round a little circle
	tier = 3,
	trick = "zoomies",
	dur = 1.8,
	burstAt = 0.9,
	idle = function(h: Data, t: number, a: number): CFrame
		local happy = pulse(t, 1.9, 0.9)
		h.tailY += 0.5 * math.sin(t * 16) * a
		h.headR += 0.25 * pulse(t + 0.7, 3.4, 0.9) * a
		h.earR += 0.2 * math.sin(t * 12) * happy * a
		return CFrame.new(0, h.h * 0.06 * math.abs(math.sin(t * 12)) * happy * a, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local e = bell(u)
		local ang = smooth(u) * PI2
		local r = h.h * 0.3 * e
		h.tailY += 0.6 * math.sin(u * 90) * e
		h.earR += 0.35 * e
		h.legsP += 0.4 * math.sin(u * 60) * e
		return CFrame.new(-r + r * math.cos(ang), h.h * 0.08 * math.abs(math.sin(u * PI * 10)), -r * math.sin(ang))
			* CFrame.Angles(0, ang, -0.15 * e)
	end,
	aura = {
		{ tex = "vfx_heart", alt = "vfx_star4", amount = 0.7, life = NR(1.2, 1.8), size = 0.32, grow = 0.6, speed = NR(0.4, 0.9), spread = Vector2.new(30, 30), accel = V(0, 0.5, 0), spin = NR(-20, 20), color = cs(rgb(255, 150, 190), rgb(255, 110, 160)) },
		{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 0.3, life = NR(0.8, 1.2), size = 0.25, color = cs(WHITE, rgb(190, 225, 255)) },
	},
	burst = {
		{ tex = "vfx_heart", alt = "vfx_star4", amount = 10, life = NR(0.8, 1.2), size = 0.45, speed = NR(3, 6), spread = Vector2.new(50, 50), drag = 3, accel = V(0, 1, 0), color = cs(rgb(255, 150, 190), rgb(255, 90, 150)) },
	},
}

S.StarHamster = { -- jetpack jitter, nibbling bursts and a rocking lean; trick: a tight jetpack loop
	tier = 3,
	trick = "jetpack loop",
	dur = 1.8,
	burstAt = 0.1,
	idle = function(h: Data, t: number, a: number): CFrame
		local nib = pulse(t, 2.8, 0.6)
		h.headP += 0.08 * math.sin(t * 30) * nib * a
		h.thrust += 0.1 * math.sin(t * 1.3) * a
		return CFrame.new(0, h.h * 0.012 * math.sin(t * 23) * a, 0) * CFrame.Angles(0.06 * math.sin(t * 0.9) * a, 0, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local th = smooth(seg(u, 0.05, 0.95)) * PI2
		local R = h.h * 0.35
		h.thrust += 0.5 * bell(u)
		return CFrame.new(0, R * (1 - math.cos(th)), -R * math.sin(th)) * about(h.h * 0.5, 0, th, 0, 0)
	end,
	aura = {
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.5, life = NR(1, 1.5), size = 0.3, speed = NR(0.2, 0.5), color = cs(rgb(255, 245, 220), rgb(255, 170, 80)) },
		{ tex = "vfx_ember", alt = "vfx_spark", amount = 0.5, life = NR(0.4, 0.7), size = 0.2, speed = NR(1.5, 2.5), spread = Vector2.new(20, 20), accel = V(0, -3, 0), at = "feet", color = cs(rgb(255, 230, 160), rgb(255, 130, 40)) },
	},
	burst = {
		{ tex = "vfx_ember", alt = "vfx_spark", amount = 14, life = NR(0.4, 0.8), size = 0.25, speed = NR(4, 7), spread = Vector2.new(35, 35), drag = 3, accel = V(0, -6, 0), at = "feet", color = cs(rgb(255, 240, 180), rgb(255, 120, 40)) },
		{ tex = "vfx_star4", amount = 8, life = NR(0.5, 0.8), size = 0.35, speed = NR(2, 4), drag = 3, color = cs(WHITE, rgb(170, 230, 255)) },
	},
}

S.SkyUnicorn = { -- prancing bursts, head tosses and a swaying mane; trick: rears up and kicks
	tier = 3,
	trick = "rear-up",
	dur = 1.9,
	burstAt = 0.3,
	idle = function(h: Data, t: number, a: number): CFrame
		local pr = pulse(t, 5, 1.5)
		h.legsP += 0.35 * math.sin(t * 9) * pr * a
		h.headP += 0.3 * pulse(t + 2.5, 3.8, 0.5) * a
		h.maneR += 0.15 * math.sin(t * 2) * a
		return CFrame.new(0, h.h * 0.03 * math.abs(math.sin(t * 9)) * pr * a, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local e = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.75, 1)))
		h.legsP += 0.5 * math.sin(u * 30) * e
		h.headP += 0.3 * e
		h.maneP -= 0.2 * e
		h.tailP += 0.3 * e
		return about(0, h.len * 0.3, 0.55 * e, 0, 0)
	end,
	aura = {
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.6, life = NR(1, 1.6), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, 0.3, 0), color = RAINBOW },
		{ tex = "vfx_petal", alt = "vfx_spark", amount = 0.4, life = NR(1.4, 2), size = 0.28, speed = NR(0.2, 0.4), accel = V(0, -0.4, 0), spin = NR(-60, 60), color = cs(rgb(255, 200, 235), rgb(255, 225, 120)), light = 0.5 },
	},
	burst = {
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 14, life = NR(0.6, 1), size = 0.4, speed = NR(3, 6), drag = 4, color = RAINBOW },
		{ tex = "vfx_ring", amount = 1, life = NR(0.5, 0.5), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 200, 235)), alpha = 0.25 },
	},
}

S.ThunderOwl = { -- owl head swivels that hold, a wing ruffle; trick: a full head turn with a wing flare
	tier = 3,
	trick = "owl spin flare",
	dur = 1.7,
	burstAt = 0.5,
	idle = function(h: Data, t: number, a: number): CFrame
		h.headY += steps(t, 2.2, OWL_LOOK, 0.18) * a
		h.wingR += 0.08 * pulse(t + 1, 3.1, 0.4) * math.sin(t * 40) * a
		return CFrame.Angles(0, 0, 0.03 * math.sin(t * 1.2) * a)
	end,
	play = function(h: Data, u: number): CFrame
		local e = bell(u)
		h.headY += smooth(seg(u, 0.15, 0.85)) * PI2
		h.wingR += 0.9 * e
		h.tailP += 0.3 * e
		return CFrame.new(0, h.h * 0.2 * e, 0)
	end,
	aura = {
		{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 0.65, life = NR(0.2, 0.35), size = 0.5, color = cs(rgb(220, 250, 255), rgb(60, 230, 255)) },
		{ tex = "vfx_feather", amount = 0.35, life = NR(1.6, 2.2), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(rgb(90, 110, 190), rgb(40, 60, 130)), light = 0.2 },
	},
	burst = {
		{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 8, life = NR(0.2, 0.4), size = 0.8, speed = NR(2, 4), color = cs(WHITE, rgb(60, 230, 255)) },
		{ tex = "vfx_feather", alt = "vfx_streak", amount = 6, life = NR(0.9, 1.4), size = 0.4, speed = NR(3, 5), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(255, 210, 90), rgb(60, 80, 160)), light = 0.4 },
	},
}

S.AlienJelly = { -- pulse-and-drift: contracts, lifts, drifts, tentacles trail the beat; trick: a spinning glow dash up
	tier = 3,
	trick = "glow dash",
	dur = 1.8,
	burstAt = 0.22,
	idle = function(h: Data, t: number, a: number): CFrame
		local c = (t % 1.8) / 1.8
		local y = 0.07 * bell(seg(c, 0.2, 1)) - 0.03 * bell(seg(c, 0, 0.2))
		h.limb += 0.35 * (0.5 + bell(seg(c, 0.2, 0.6))) * a
		return CFrame.new(h.h * 0.08 * math.sin(t * 0.4) * a, h.h * y * a, h.h * 0.05 * math.sin(t * 0.31) * a)
			* CFrame.Angles(0, 0, 0.05 * math.sin(t * 0.4) * a)
	end,
	play = function(h: Data, u: number): CFrame
		local up = 0.7 * smooth(seg(u, 0.2, 0.55)) * (1 - smooth(seg(u, 0.55, 1)))
		h.limb += 0.8 * bell(u)
		h.spin += 6 * bell(u)
		return CFrame.new(0, h.h * (up - 0.08 * bell(seg(u, 0, 0.2))), 0)
			* CFrame.Angles(0, smooth(seg(u, 0.2, 0.7)) * PI2, 0.12 * math.sin(u * PI * 4) * seg(u, 0.55, 1))
	end,
	aura = {
		{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.75, life = NR(1.4, 2.2), size = 0.28, grow = 1.3, speed = NR(0.3, 0.7), accel = V(0, 0.7, 0), color = cs(rgb(190, 255, 150), rgb(90, 235, 255)), alpha = 0.3 },
		{ tex = "vfx_glow", amount = 0.25, life = NR(1, 1.4), size = 0.9, grow = 1.5, color = cs(rgb(140, 255, 80), rgb(60, 230, 255)), alpha = 0.75 },
	},
	burst = {
		{ tex = "vfx_bubble", alt = "vfx_glow", amount = 14, life = NR(0.7, 1.1), size = 0.35, grow = 1.4, speed = NR(3, 6), drag = 4, accel = V(0, 1, 0), color = cs(rgb(190, 255, 150), rgb(90, 235, 255)), alpha = 0.25 },
		{ tex = "vfx_ring", amount = 1, life = NR(0.5, 0.5), size = 1.2, grow = 3.5, flat = true, at = "feet", color = cs(rgb(140, 255, 80)), alpha = 0.25 },
	},
}

-- Epic ---------------------------------------------------------------------------------------------------------------

S.GoldenRobin = { -- perky bird head bobs and tail flicks; trick: a barrel roll
	tier = 4,
	trick = "barrel roll",
	dur = 1.6,
	burstAt = 0.5,
	idle = function(h: Data, t: number, a: number): CFrame
		local flick = pulse(t, 2.4, 0.25)
		h.headP += 0.12 * math.sin(t * 4) * a
		h.headR += 0.25 * pulse(t + 1.3, 3.7, 0.6) * a
		h.tailP += 0.35 * flick * a
		return CFrame.new(0, h.h * 0.04 * pulse(t + 1, 2.4, 0.3) * a, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local roll = smooth(seg(u, 0.1, 0.9)) * PI2
		local e = bell(u)
		h.wingR += 0.4 * e
		h.tailP += 0.3 * e
		return CFrame.new(h.h * 0.3 * math.sin(roll), h.h * 0.2 * e, 0) * about(h.h * 0.5, 0, 0, 0, roll)
	end,
	aura = {
		{ tex = "vfx_feather", alt = "vfx_spark", amount = 0.35, life = NR(1.6, 2.2), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(rgb(255, 220, 110), rgb(255, 160, 40)), light = 0.5 },
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.65, life = NR(1, 1.5), size = 0.3, speed = NR(0.2, 0.5), color = cs(WHITE, rgb(255, 200, 60)) },
	},
	burst = {
		{ tex = "vfx_feather", alt = "vfx_streak", amount = 10, life = NR(0.9, 1.4), size = 0.4, speed = NR(3, 6), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(255, 230, 120), rgb(255, 150, 40)), light = 0.5 },
		{ tex = "vfx_star4", amount = 10, life = NR(0.5, 0.8), size = 0.4, speed = NR(3, 6), drag = 4, color = cs(WHITE, rgb(255, 196, 40)) },
	},
}

S.LightningGriffin = { -- powerful slow wing strokes and eagle head cocks; trick: a thunder dive with a strike
	tier = 4,
	trick = "thunder dive",
	dur = 2,
	burstAt = 0.72,
	idle = function(h: Data, t: number, a: number): CFrame
		h.wingR += 0.3 * math.sin(t * 2.2) * a
		h.headR += 0.3 * pulse(t, 3.3, 0.6) * a
		h.headY += 0.25 * math.sin(t * 0.5) * a
		h.legsP += 0.1 * math.sin(t * 2.2) * a
		return CFrame.new(0, h.h * 0.04 * math.sin(t * 2.2 + 1) * a, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local y = 0.7 * smooth(seg(u, 0, 0.45)) * (1 - smooth(seg(u, 0.45, 0.72)))
		local pitch = 0.4 * bell(seg(u, 0, 0.45)) - 0.6 * bell(seg(u, 0.45, 0.85))
		local dive = bell(seg(u, 0.45, 0.8))
		h.wingR += 1 * bell(seg(u, 0, 0.45)) - 0.3 * dive
		h.wingP += 0.4 * dive
		h.headP -= 0.3 * pitch
		return CFrame.new(0, h.h * y, 0) * about(h.h * 0.5, 0, pitch, 0, 0)
	end,
	aura = {
		{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 0.7, life = NR(0.2, 0.35), size = 0.6, speed = NR(0, 0.5), color = cs(rgb(230, 250, 255), rgb(70, 150, 255)) },
		{ tex = "vfx_feather", amount = 0.3, life = NR(1.6, 2.2), size = 0.32, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(rgb(255, 230, 140), rgb(120, 170, 255)), light = 0.4 },
	},
	burst = {
		{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 1.5, grow = 4, flat = true, at = "feet", color = cs(rgb(200, 244, 255)), alpha = 0.15 },
		{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 10, life = NR(0.2, 0.4), size = 0.9, speed = NR(2, 5), color = cs(WHITE, rgb(255, 205, 60)) },
		{ tex = "vfx_spark", amount = 14, life = NR(0.3, 0.6), size = 0.3, speed = NR(7, 11), drag = 5, color = cs(WHITE, rgb(70, 150, 255)) },
	},
}

S.GalaxyShark = { -- an S-curve swim, body and tail out of phase; trick: a breaching spiral with a snap at the top
	tier = 4,
	trick = "breach spiral",
	dur = 2,
	burstAt = 0.5,
	idle = function(h: Data, t: number, a: number): CFrame
		local w = t * 1.6
		h.tailY += 0.45 * math.sin(w + 1.2) * a
		h.headY -= 0.12 * math.sin(w) * a
		h.wingR += 0.12 * math.sin(w + 0.5) * a
		return CFrame.new(h.h * 0.08 * math.sin(w - 1.2) * a, 0, 0) * CFrame.Angles(0, 0.18 * math.sin(w) * a, -0.08 * math.sin(w) * a)
	end,
	play = function(h: Data, u: number): CFrame
		local e = bell(u)
		local roll = smooth(seg(u, 0.2, 0.8)) * PI2
		h.jaw += 0.5 * bell(seg(u, 0.4, 0.6))
		h.tailY += 0.5 * math.sin(u * 40) * e
		h.wingR += 0.3 * e
		return CFrame.new(0, h.h * 0.6 * e, -h.len * 0.08 * e) * about(h.h * 0.5, 0, 0.5 * math.cos(u * PI) * e, 0, roll)
	end,
	aura = {
		{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.55, life = NR(1.4, 2), size = 0.28, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.6, 0), color = cs(rgb(220, 170, 255), rgb(255, 120, 210)), alpha = 0.3 },
		{ tex = "vfx_star4", amount = 0.45, life = NR(0.8, 1.3), size = 0.28, speed = NR(0, 0.3), color = cs(WHITE, rgb(255, 90, 200)) },
	},
	burst = {
		{ tex = "vfx_bubble", alt = "vfx_glow", amount = 14, life = NR(0.7, 1.1), size = 0.4, grow = 1.4, speed = NR(4, 7), drag = 4, accel = V(0, 1, 0), color = cs(rgb(220, 170, 255), rgb(255, 120, 210)), alpha = 0.25 },
		{ tex = "vfx_star4", amount = 10, life = NR(0.5, 0.9), size = 0.4, speed = NR(3, 6), drag = 3, color = cs(WHITE, rgb(110, 60, 200)) },
	},
}

S.MechaDog = { -- servo head turns that hold, a clockwork wag; trick: a four-step servo spin and a hop
	tier = 4,
	trick = "servo spin hop",
	dur = 2,
	burstAt = 0.74,
	idle = function(h: Data, t: number, a: number): CFrame
		h.headY += steps(t, 1.1, MECH_LOOK, 0.12) * a
		h.tailY += math.clamp(3 * math.sin(t * 9), -1, 1) * 0.35 * a
		h.headP += 0.05 * math.clamp(3 * math.sin(t * 0.8), -1, 1) * a
		return CFrame.new(0, h.h * 0.006 * math.clamp(3 * math.sin(t * 2), -1, 1) * a, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local s = seg(u, 0, 0.72) * 4
		local i = math.min(4, math.floor(s))
		local yaw = (i + (if i < 4 then smooth((s - i) / 0.45) else 0)) * PI / 2
		local hop = arc(seg(u, 0.72, 1))
		h.headP += 0.2 * hop
		h.tailY += 0.4 * math.sin(u * 50) * bell(u)
		h.legsP += 0.3 * hop
		return CFrame.new(0, h.h * 0.35 * hop, 0) * CFrame.Angles(0, yaw, 0)
	end,
	aura = {
		{ tex = "vfx_gear", alt = "vfx_spark", amount = 0.35, life = NR(1.2, 1.8), size = 0.3, speed = NR(0.2, 0.5), spin = NR(-90, 90), accel = V(0, 0.3, 0), color = cs(rgb(200, 220, 255), rgb(40, 90, 220)) },
		{ tex = "vfx_spark", amount = 0.65, life = NR(0.3, 0.6), size = 0.25, speed = NR(0, 0.3), color = cs(WHITE, rgb(60, 230, 255)) },
	},
	burst = {
		{ tex = "vfx_gear", alt = "vfx_spark", amount = 8, life = NR(0.6, 1), size = 0.4, speed = NR(4, 7), drag = 3, accel = V(0, -5, 0), spin = NR(-200, 200), color = cs(rgb(220, 230, 255), rgb(40, 90, 220)) },
		{ tex = "vfx_spark", amount = 14, life = NR(0.3, 0.6), size = 0.3, speed = NR(6, 9), drag = 5, color = cs(WHITE, rgb(60, 230, 255)) },
		{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.2, grow = 3.5, flat = true, at = "feet", color = cs(rgb(60, 230, 255)), alpha = 0.25 },
	},
}

S.MoonRabbit = { -- floaty low-gravity hops, ear twitches, a turning halo; trick: a moon jump with a somersault
	tier = 4,
	trick = "moon somersault",
	dur = 2.3,
	burstAt = 0.5,
	idle = function(h: Data, t: number, a: number): CFrame
		local c = t % 3.2
		local hop = math.max(0, bell(seg(c, 0, 1.1))) ^ 0.7
		h.earR += 0.3 * pulse(t + 1.7, 2.3, 0.2) * a
		h.earP -= 0.3 * hop * a
		h.spin += (0.5 * t) % PI2 -- the halo keeps turning at any amplitude (no jump when it changes)
		return CFrame.new(0, h.h * 0.2 * hop * a, 0) * CFrame.Angles(0.08 * hop * a, 0, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local air = math.max(0, bell(seg(u, 0.1, 0.9))) ^ 0.7
		h.spin += smooth(u) * PI2 * 2
		h.earP -= 0.5 * air
		h.legsP += 0.4 * air
		return CFrame.new(0, h.h * 0.9 * air, 0) * about(h.h * 0.5, 0, -smooth(seg(u, 0.2, 0.8)) * PI2, 0, 0)
	end,
	aura = {
		{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 0.65, life = NR(1.6, 2.4), size = 0.28, speed = NR(0.1, 0.3), accel = V(0, -0.25, 0), spin = NR(-40, 40), color = cs(rgb(235, 245, 255), rgb(160, 200, 255)) },
		{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 0.35, life = NR(1, 1.5), size = 0.25, color = cs(WHITE, rgb(255, 220, 90)) },
	},
	burst = {
		{ tex = "vfx_ring", amount = 1, life = NR(0.6, 0.6), size = 1.4, grow = 4, flat = true, at = "feet", color = cs(rgb(200, 225, 255)), alpha = 0.2 },
		{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 14, life = NR(0.9, 1.4), size = 0.35, speed = NR(3, 5), drag = 3, accel = V(0, -1, 0), spin = NR(-90, 90), color = cs(rgb(235, 245, 255), rgb(160, 200, 255)) },
	},
}

S.MagmaHound = { -- a panting stand with a flickering flame mane, ear flicks and a wagging ember tail; trick: a fiery shake-off
	tier = 4,
	trick = "fire shake",
	dur = 1.8,
	burstAt = 0.45,
	idle = function(h: Data, t: number, a: number): CFrame
		local pant = math.sin(t * 7)
		h.jaw += (0.12 + 0.06 * pant) * a
		h.tailY += 0.35 * math.sin(t * 6) * a
		h.maneP += 0.06 * math.sin(t * 11) * a
		h.maneR += 0.05 * math.sin(t * 8.3) * a
		h.earR += 0.25 * pulse(t + 0.6, 2.7, 0.2) * a
		h.headY += 0.1 * math.sin(t * 0.7) * a
		return CFrame.new(0, h.h * 0.008 * pant * a, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local e = bell(u)
		local shake = math.sin(u * 46) * e
		h.headR += 0.45 * shake
		h.maneR += 0.4 * shake
		h.earR += 0.6 * e
		h.tailY += 0.6 * shake
		h.jaw += 0.3 * e
		return CFrame.new(0, h.h * 0.04 * e, 0) * about(h.h * 0.5, 0, 0, 0, 0.12 * shake)
	end,
	aura = {
		{ tex = "vfx_ember", alt = "vfx_spark", amount = 0.6, life = NR(0.8, 1.3), size = 0.22, speed = NR(0.6, 1.2), spread = Vector2.new(25, 25), accel = V(0, 1.2, 0), color = cs(rgb(255, 230, 120), rgb(255, 90, 30)) },
		{ tex = "vfx_flame_fb", alt = "vfx_glow", book = "loop", amount = 0.4, life = NR(0.5, 0.8), size = 0.5, grow = 0.4, speed = NR(0.6, 1.1), accel = V(0, 1.5, 0), at = "head", color = cs(rgb(255, 220, 80), rgb(255, 90, 30)), alpha = 0.2 },
	},
	burst = {
		{ tex = "vfx_ember", alt = "vfx_spark", amount = 18, life = NR(0.5, 0.9), size = 0.3, speed = NR(5, 8), drag = 3, accel = V(0, -4, 0), color = cs(rgb(255, 240, 150), rgb(255, 100, 30)) },
		{ tex = "vfx_burst_fb", alt = "vfx_glow", book = "once", amount = 1, life = NR(0.5, 0.6), size = 1.6, grow = 1.4, at = "head", color = cs(rgb(255, 220, 80), rgb(255, 90, 30)), alpha = 0.15 },
	},
}

S.SnowPenguin = { -- a side-to-side waddle sway, happy flipper flaps and a swinging scarf; trick: a spinning belly slide
	tier = 4,
	trick = "belly slide",
	dur = 2,
	burstAt = 0.3,
	idle = function(h: Data, t: number, a: number): CFrame
		local s = math.sin(t * 3.2)
		h.wingR += (0.15 + 0.5 * pulse(t, 3.4, 0.5)) * a
		h.headR += 0.08 * s * a
		h.tailY += 0.2 * math.sin(t * 6.4) * a
		return CFrame.new(0, h.h * 0.01 * math.abs(s) * a, 0) * CFrame.Angles(0, 0, 0.08 * s * a)
	end,
	play = function(h: Data, u: number): CFrame
		local down = smooth(seg(u, 0, 0.2)) * (1 - smooth(seg(u, 0.85, 1)))
		local yaw = smooth(seg(u, 0.2, 0.85)) * PI2
		h.wingR += 0.9 * down
		h.headP += 0.4 * down
		return CFrame.new(0, h.h * 0.15 * down, 0) * about(h.h * 0.35, 0, -1.1 * down, yaw, 0)
	end,
	aura = {
		{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 0.6, life = NR(1.6, 2.4), size = 0.26, speed = NR(0.1, 0.3), accel = V(0, -0.3, 0), spin = NR(-40, 40), color = cs(rgb(240, 250, 255), rgb(150, 210, 255)) },
		{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.22, color = cs(WHITE, rgb(255, 200, 60)) },
	},
	burst = {
		{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 16, life = NR(0.7, 1.2), size = 0.35, speed = NR(3, 6), spread = Vector2.new(70, 70), drag = 3, accel = V(0, -2, 0), spin = NR(-120, 120), at = "feet", color = cs(rgb(240, 250, 255), rgb(150, 210, 255)) },
		{ tex = "vfx_ring", amount = 1, life = NR(0.5, 0.5), size = 1.2, grow = 3.5, flat = true, at = "feet", color = cs(rgb(170, 225, 255)), alpha = 0.25 },
	},
}

S.HoverBot = { -- a hover bob with servo glances and antenna-ear twitches, the hover ring always turning; trick: a happy double spin hop
	tier = 4,
	trick = "happy spin",
	dur = 1.8,
	burstAt = 0.5,
	idle = function(h: Data, t: number, a: number): CFrame
		h.spin += (1.5 * t) % PI2
		h.earR += 0.3 * pulse(t + 0.4, 2.1, 0.15) * a
		local look = steps(t, 1.3, MECH_LOOK, 0.15)
		return CFrame.new(0, h.h * 0.05 * math.sin(t * 1.7) * a, 0)
			* CFrame.Angles(0.05 * math.sin(t * 1.1) * a, 0.5 * look * a, 0.04 * math.sin(t * 1.3) * a)
	end,
	play = function(h: Data, u: number): CFrame
		local e = bell(u)
		h.spin += 10 * smooth(u)
		h.earR += 0.6 * e
		return CFrame.new(0, h.h * 0.4 * arc(u), 0) * CFrame.Angles(0, smooth(u) * PI2 * 2, 0)
	end,
	aura = {
		{ tex = "vfx_spark", amount = 0.55, life = NR(0.4, 0.7), size = 0.24, speed = NR(0, 0.4), color = cs(WHITE, rgb(60, 255, 140)) },
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.26, color = cs(WHITE, rgb(150, 80, 255)) },
	},
	burst = {
		{ tex = "vfx_star4", amount = 14, life = NR(0.5, 0.9), size = 0.4, speed = NR(4, 7), drag = 3, color = cs(WHITE, rgb(60, 255, 140)) },
		{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.2, grow = 3.5, flat = true, at = "feet", color = cs(rgb(150, 80, 255)), alpha = 0.25 },
	},
}

-- Legendary ----------------------------------------------------------------------------------------------------------

S.CosmicLion = { -- regal head sweeps, chest-out breaths, a ruffling mane; trick: a mane-flaring roar
	tier = 5,
	trick = "roar",
	dur = 2.2,
	burstAt = 0.32,
	idle = function(h: Data, t: number, a: number): CFrame
		h.headY += 0.3 * math.sin(t * 0.35) * a
		h.maneR += 0.06 * math.sin(t * 3.1) * a
		h.maneP += 0.05 * math.sin(t * 2.3) * a
		h.tailP += 0.3 * pulse(t, 3.6, 0.35) * a
		return about(0, h.len * 0.3, 0.025 * (math.sin(t * 0.5) * 0.5 + 0.5) * a, 0, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local crouch = bell(seg(u, 0, 0.3))
		local roar = smooth(seg(u, 0.25, 0.4)) * (1 - smooth(seg(u, 0.8, 1)))
		local vib = 0.04 * math.sin(u * 80) * roar
		h.headP += 0.35 * roar
		h.jaw += 0.6 * roar
		h.maneP -= 0.25 * roar + vib
		h.maneR += vib
		h.tailP += 0.4 * roar
		return CFrame.new(0, -h.h * 0.04 * crouch, h.len * (0.05 * crouch - 0.06 * roar)) * about(0, h.len * 0.3, 0.15 * roar - 0.1 * crouch, 0, vib)
	end,
	aura = {
		{ tex = "vfx_nebula", alt = "vfx_glow", amount = 0.35, life = NR(1.8, 2.6), size = 0.7, grow = 1.4, speed = NR(0.1, 0.3), spin = NR(-20, 20), color = cs(rgb(200, 120, 255), rgb(255, 120, 230)), alpha = 0.55 },
		{ tex = "vfx_star4", amount = 0.65, life = NR(0.9, 1.4), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, 0.3, 0), color = cs(WHITE, rgb(255, 195, 60)) },
	},
	burst = {
		{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.55, 0.55), size = 2, grow = 4, flat = true, at = "feet", color = cs(rgb(255, 200, 120)), alpha = 0.15 },
		{ tex = "vfx_star4", amount = 18, life = NR(0.5, 0.9), size = 0.45, speed = NR(6, 10), spread = Vector2.new(35, 35), drag = 4, at = "head", color = cs(WHITE, rgb(255, 195, 60)) },
		{ tex = "vfx_nebula", alt = "vfx_glow", amount = 4, life = NR(0.9, 1.3), size = 1.2, grow = 1.6, speed = NR(1, 2), color = cs(rgb(200, 120, 255), rgb(255, 120, 230)), alpha = 0.45 },
	},
}

S.RainbowPegasus = { -- a figure-eight glide with banking and slow majestic beats; trick: rears, then a rainbow loop
	tier = 5,
	trick = "rainbow loop",
	dur = 2.4,
	burstAt = 0.55,
	idle = function(h: Data, t: number, a: number): CFrame
		h.wingR += 0.25 * math.sin(t * 1.8) * a
		h.legsP += 0.15 * math.sin(t * 1.8 + 1) * a
		h.headP += 0.2 * pulse(t, 4.4, 0.6) * a
		return CFrame.new(h.h * 0.12 * math.sin(t * 0.6) * a, h.h * 0.03 * math.sin(t * 1.8) * a, h.h * 0.06 * math.sin(t * 1.2) * a)
			* CFrame.Angles(0, 0, -0.12 * math.cos(t * 0.6) * a)
	end,
	play = function(h: Data, u: number): CFrame
		local rear = bell(seg(u, 0, 0.25))
		local th = smooth(seg(u, 0.2, 0.95)) * PI2
		local R = h.h * 0.45
		h.wingR += 0.7 * bell(u)
		h.legsP += 0.5 * math.sin(u * 30) * rear
		h.headP += 0.3 * rear
		return CFrame.new(0, R * (1 - math.cos(th)), -R * math.sin(th)) * about(h.h * 0.5, 0, th + 0.35 * rear, 0, 0)
	end,
	aura = {
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.7, life = NR(1, 1.6), size = 0.32, speed = NR(0.2, 0.6), accel = V(0, 0.3, 0), color = RAINBOW },
		{ tex = "vfx_feather", alt = "vfx_spark", amount = 0.3, life = NR(1.6, 2.2), size = 0.32, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(WHITE, rgb(255, 200, 235)), light = 0.5 },
	},
	burst = {
		{ tex = "vfx_ring", amount = 2, life = NR(0.6, 0.8), size = 1.6, grow = 4, flat = true, color = RAINBOW, alpha = 0.2 },
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 20, life = NR(0.7, 1.1), size = 0.45, speed = NR(4, 7), drag = 4, color = RAINBOW },
	},
}

S.CraterGolem = { -- a heavy side-to-side stomp sway with swinging arms; trick: a ground pound
	tier = 5,
	trick = "ground pound",
	dur = 2.2,
	burstAt = 0.52,
	idle = function(h: Data, t: number, a: number): CFrame
		local s = math.sin(t * 0.9)
		h.armAlt += 0.15 * s * a
		h.armP += 0.05 * math.sin(t * 1.8) * a
		h.spin += 0.3 * math.sin(t * 0.5) * a
		h.headP += 0.05 * math.sin(t * 1.8) * a
		return CFrame.new(h.h * 0.03 * s * a, -h.h * 0.02 * math.abs(s) ^ 6 * a, 0) * CFrame.Angles(0, 0, 0.05 * s * a)
	end,
	play = function(h: Data, u: number): CFrame
		local raise = smooth(seg(u, 0, 0.45))
		local slam = smooth(seg(u, 0.45, 0.52))
		local rec = seg(u, 0.55, 1)
		local lift = 0.12 * raise * (1 - slam) - 0.05 * slam * (1 - smooth(rec))
		local shake = 0.02 * math.sin(u * 120) * (1 - rec) * slam
		h.armP += 1.4 * raise * (1 - slam) * (1 - smooth(rec)) + 0.3 * slam * (1 - smooth(rec))
		h.headP += 0.2 * raise * (1 - slam)
		h.spin += 3 * slam * (1 - smooth(rec))
		return CFrame.new(h.h * shake, h.h * lift, 0) * about(0, 0, (0.12 * slam - 0.1 * raise) * (1 - smooth(rec)), 0, 0)
	end,
	aura = {
		{ tex = "vfx_dust", alt = "vfx_glow", amount = 0.55, life = NR(1.4, 2), size = 0.8, grow = 1.6, speed = NR(0.4, 0.8), spread = Vector2.new(80, 80), drag = 1, at = "feet", color = cs(rgb(190, 190, 200), rgb(140, 140, 155)), alpha = 0.55, light = 0 },
		{ tex = "vfx_spark", amount = 0.45, life = NR(0.4, 0.8), size = 0.28, speed = NR(0.2, 0.6), color = cs(WHITE, rgb(140, 230, 255)) },
	},
	burst = {
		{ tex = "vfx_dust", alt = "vfx_glow", amount = 14, life = NR(0.8, 1.3), size = 1.2, grow = 2, speed = NR(6, 10), spread = Vector2.new(85, 85), drag = 5, at = "feet", color = cs(rgb(200, 200, 210), rgb(150, 150, 165)), alpha = 0.35, light = 0 },
		{ tex = "vfx_shard", alt = "vfx_spark", amount = 10, life = NR(0.5, 0.9), size = 0.4, speed = NR(6, 10), spread = Vector2.new(40, 40), drag = 2, accel = V(0, -18, 0), spin = NR(-300, 300), at = "feet", color = cs(rgb(170, 170, 185), rgb(60, 160, 255)), light = 0.3 },
		{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 2, grow = 4.5, flat = true, at = "feet", color = cs(rgb(140, 230, 255)), alpha = 0.15 },
	},
}

S.LavaTortoise = { -- slow head bobs and peeks, lava smoke from the crater; trick: tucks in while the volcano erupts
	tier = 5,
	trick = "eruption",
	dur = 2.4,
	burstAt = 0.55,
	idle = function(h: Data, t: number, a: number): CFrame
		h.headP += 0.08 * math.sin(t * 0.8) * a
		h.headY += 0.12 * math.sin(t * 0.37) * a
		h.tailY += 0.15 * math.sin(t * 1.5) * a
		return CFrame.new(0, h.h * 0.006 * math.sin(t * 1.6) * a, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local rumble = smooth(seg(u, 0, 0.5)) * (1 - smooth(seg(u, 0.6, 1)))
		local blow = bell(seg(u, 0.5, 0.9))
		h.headP -= 0.3 * rumble
		h.legsP += 0.2 * blow
		local sh = 0.015 * math.sin(u * 90) * rumble
		return CFrame.new(h.h * sh, h.h * 0.08 * blow, 0) * about(0, 0, -0.06 * blow, 0, 0)
	end,
	aura = {
		{ tex = "vfx_ember", alt = "vfx_spark", amount = 0.6, life = NR(0.9, 1.4), size = 0.22, speed = NR(0.8, 1.5), spread = Vector2.new(20, 20), accel = V(0, 1, 0), color = cs(rgb(255, 230, 120), rgb(255, 100, 30)) },
		{ tex = "vfx_dust", alt = "vfx_glow", amount = 0.4, life = NR(1.6, 2.4), size = 0.7, grow = 1.8, speed = NR(0.4, 0.8), accel = V(0, 0.8, 0), color = cs(rgb(120, 105, 100), rgb(70, 60, 60)), alpha = 0.5, light = 0 },
	},
	burst = {
		{ tex = "vfx_burst_fb", alt = "vfx_glow", book = "once", amount = 2, life = NR(0.6, 0.8), size = 2, grow = 1.4, speed = NR(1, 2), color = cs(rgb(255, 220, 90), rgb(255, 90, 30)), alpha = 0.1 },
		{ tex = "vfx_ember", alt = "vfx_spark", amount = 22, life = NR(0.7, 1.2), size = 0.32, speed = NR(6, 10), spread = Vector2.new(30, 30), drag = 2, accel = V(0, -12, 0), color = cs(rgb(255, 240, 150), rgb(255, 90, 30)) },
		{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 1.8, grow = 4, flat = true, at = "feet", color = cs(rgb(255, 140, 50)), alpha = 0.15 },
	},
}

S.FrostYeti = { -- a heavy stomp sway with swinging arms and big breaths; trick: a chest-pounding roar with an ice burst
	tier = 5,
	trick = "frost roar",
	dur = 2.2,
	burstAt = 0.6,
	idle = function(h: Data, t: number, a: number): CFrame
		local s = math.sin(t * 1.1)
		h.armAlt += 0.15 * s * a
		h.armP += 0.05 * math.sin(t * 2.2) * a
		h.headP += 0.05 * math.sin(t * 2.2) * a
		h.tailY += 0.2 * math.sin(t * 3) * a
		return CFrame.new(h.h * 0.02 * s * a, 0, 0) * CFrame.Angles(0, 0, 0.04 * s * a)
	end,
	play = function(h: Data, u: number): CFrame
		local pound = bell(seg(u, 0, 0.55))
		local roar = bell(seg(u, 0.55, 1))
		h.armP += 0.9 * pound + 0.4 * roar
		h.armAlt += 0.7 * math.sin(u * 34) * pound
		h.jaw += 0.8 * roar
		h.headP += 0.35 * roar
		return CFrame.new(0, h.h * 0.05 * roar, 0) * about(0, 0, 0.1 * roar, 0, 0)
	end,
	aura = {
		{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 0.6, life = NR(1.8, 2.6), size = 0.28, speed = NR(0.1, 0.3), accel = V(0, -0.35, 0), spin = NR(-40, 40), color = cs(rgb(240, 250, 255), rgb(120, 200, 255)) },
		{ tex = "vfx_shard", alt = "vfx_spark", amount = 0.3, life = NR(0.8, 1.2), size = 0.24, speed = NR(0.2, 0.5), spin = NR(-60, 60), color = cs(WHITE, rgb(120, 200, 255)) },
	},
	burst = {
		{ tex = "vfx_shard", alt = "vfx_spark", amount = 14, life = NR(0.5, 0.9), size = 0.4, speed = NR(6, 10), spread = Vector2.new(40, 40), drag = 3, accel = V(0, -10, 0), spin = NR(-300, 300), at = "head", color = cs(WHITE, rgb(120, 200, 255)) },
		{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 16, life = NR(0.8, 1.3), size = 0.4, speed = NR(4, 7), drag = 3, spin = NR(-120, 120), color = cs(rgb(240, 250, 255), rgb(120, 200, 255)) },
		{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 2, grow = 4.5, flat = true, at = "feet", color = cs(rgb(150, 220, 255)), alpha = 0.15 },
	},
}

S.CyberAlien = { -- curious head tilts that hold, wiggling antennae, a little bounce; trick: waves, then beams up in a spin
	tier = 5,
	trick = "beam up",
	dur = 2.2,
	burstAt = 0.48,
	idle = function(h: Data, t: number, a: number): CFrame
		h.earR += 0.25 * math.sin(t * 4) * a
		h.earP += 0.15 * math.sin(t * 3.1) * a
		h.headR += 0.12 * steps(t, 1.7, OWL_LOOK, 0.2) * a
		h.armAlt += 0.12 * math.sin(t * 2) * a
		return CFrame.new(0, h.h * 0.02 * math.abs(math.sin(t * 2.2)) * a, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local wave = bell(seg(u, 0, 0.45))
		local beam = smooth(seg(u, 0.45, 0.8)) * (1 - smooth(seg(u, 0.85, 1)))
		h.armP += 1.4 * wave
		h.armAlt += 0.5 * math.sin(u * 40) * wave
		h.earR += 0.5 * beam
		return CFrame.new(0, h.h * 0.5 * beam, 0) * CFrame.Angles(0, smooth(seg(u, 0.45, 1)) * PI2 * 2, 0)
	end,
	aura = {
		{ tex = "vfx_spark", amount = 0.5, life = NR(0.4, 0.7), size = 0.24, speed = NR(0, 0.4), at = "head", color = cs(WHITE, rgb(60, 255, 200)) },
		{ tex = "vfx_star4", amount = 0.45, life = NR(0.9, 1.4), size = 0.26, speed = NR(0.1, 0.4), accel = V(0, 0.4, 0), color = cs(WHITE, rgb(150, 110, 255)) },
	},
	burst = {
		{ tex = "vfx_ring", amount = 1, life = NR(0.6, 0.6), size = 1.4, grow = 3, flat = true, at = "feet", color = cs(rgb(60, 255, 200)), alpha = 0.25 },
		{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 14, life = NR(0.6, 1), size = 0.4, speed = NR(3, 6), drag = 3, color = cs(WHITE, rgb(60, 255, 200)) },
	},
}

-- Mythic -------------------------------------------------------------------------------------------------------------

S.StormDragon = { -- snake-like head weave, heavy beats, tail lash, jaw crackles; trick: rears and roars thunder
	tier = 6,
	trick = "thunder roar",
	dur = 2.3,
	burstAt = 0.42,
	idle = function(h: Data, t: number, a: number): CFrame
		h.headY += 0.25 * math.sin(t * 1.1) * a
		h.headR += 0.12 * math.sin(t * 1.7) * a
		h.wingR += 0.3 * math.sin(t * 2) * a
		h.tailY += 0.3 * math.sin(t * 1.3) * a
		h.jaw += 0.2 * pulse(t, 4.1, 0.4) * a
		return CFrame.new(0, h.h * 0.05 * math.sin(t * 2 - 0.8) * a, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local rear = smooth(seg(u, 0, 0.35)) * (1 - smooth(seg(u, 0.35, 0.6)))
		local roar = smooth(seg(u, 0.35, 0.45)) * (1 - smooth(seg(u, 0.8, 1)))
		h.wingR += 1.1 * rear + 0.4 * math.sin(u * 30) * roar
		h.jaw += 0.7 * roar
		h.headP += 0.3 * rear - 0.2 * roar
		h.tailY += 0.4 * math.sin(u * 20) * roar
		return CFrame.new(0, h.h * 0.3 * rear, -h.len * 0.1 * roar) * about(h.h * 0.5, 0, 0.45 * rear - 0.1 * roar, 0, 0)
	end,
	aura = {
		{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 0.5, life = NR(0.2, 0.35), size = 0.7, speed = NR(0, 0.6), color = cs(rgb(230, 255, 255), rgb(60, 220, 240)) },
		{ tex = "vfx_raindrop", alt = "vfx_streak", amount = 0.5, life = NR(0.5, 0.8), size = 0.4, speed = NR(4, 6), spread = Vector2.new(10, 10), accel = V(0, -6, 0), color = cs(rgb(200, 240, 255), rgb(120, 190, 230)), alpha = 0.35 },
	},
	burst = {
		{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.55, 0.55), size = 2, grow = 5, flat = true, at = "feet", color = cs(rgb(120, 240, 255)), alpha = 0.15 },
		{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 14, life = NR(0.2, 0.45), size = 1, speed = NR(3, 6), color = cs(WHITE, rgb(255, 240, 80)) },
		{ tex = "vfx_spark", amount = 18, life = NR(0.3, 0.6), size = 0.35, speed = NR(8, 12), drag = 5, at = "head", color = cs(WHITE, rgb(60, 220, 240)) },
	},
}

S.AstroCat = { -- a lazy zero-g float with slow rolls, a curling tail, curious tilts; trick: a zero-g somersault twist
	tier = 6,
	trick = "zero-g twist",
	dur = 2.2,
	burstAt = 0.5,
	idle = function(h: Data, t: number, a: number): CFrame
		h.tailY += 0.35 * math.sin(t * 1.1) * a
		h.tailP += 0.2 * math.sin(t * 0.7) * a
		h.headR += 0.2 * pulse(t, 5, 1.5) * a
		h.spin += 0.3 * math.sin(t * 0.6) * a
		return CFrame.new(0, h.h * 0.04 * math.sin(t * 0.8) * a, 0)
			* about(h.h * 0.5, 0, 0.06 * math.sin(t * 0.33) * a, 0.1 * math.sin(t * 0.27) * a, 0.12 * math.sin(t * 0.45) * a)
	end,
	play = function(h: Data, u: number): CFrame
		local e = bell(u)
		h.tailY += 0.6 * math.sin(u * 12) * e
		h.headP += 0.2 * e
		h.spin += 5 * e
		return CFrame.new(0, h.h * 0.3 * e, 0) * about(h.h * 0.5, 0, smooth(u) * PI2, smooth(seg(u, 0.3, 1)) * PI2, 0)
	end,
	aura = {
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.6, life = NR(1, 1.6), size = 0.32, speed = NR(0.1, 0.4), color = cs(WHITE, rgb(90, 240, 255)) },
		{ tex = "vfx_nebula", alt = "vfx_glow", amount = 0.4, life = NR(1.8, 2.6), size = 0.7, grow = 1.4, speed = NR(0.1, 0.3), spin = NR(-20, 20), color = cs(rgb(120, 100, 220), rgb(90, 240, 255)), alpha = 0.55 },
	},
	burst = {
		{ tex = "vfx_star4", amount = 20, life = NR(0.6, 1), size = 0.45, speed = NR(4, 8), drag = 4, color = cs(WHITE, rgb(90, 240, 255)) },
		{ tex = "vfx_ring", amount = 1, life = NR(0.6, 0.6), size = 1.6, grow = 4, color = cs(rgb(90, 240, 255)), alpha = 0.2 },
		{ tex = "vfx_nebula", alt = "vfx_glow", amount = 4, life = NR(0.9, 1.3), size = 1.2, grow = 1.6, speed = NR(1, 2), color = cs(rgb(120, 100, 220), rgb(90, 240, 255)), alpha = 0.45 },
	},
}

S.LunarWolf = { -- a low stalking prowl with sniffs and a sweeping gaze; trick: rears and howls at the moon
	tier = 6,
	trick = "moon howl",
	dur = 2.4,
	burstAt = 0.45,
	idle = function(h: Data, t: number, a: number): CFrame
		h.headP -= (0.12 + 0.15 * pulse(t, 5, 0.8)) * a
		h.headY += 0.3 * math.sin(t * 0.4) * a
		h.tailP -= 0.15 * a
		h.tailY += 0.2 * math.sin(t * 1) * a
		return CFrame.new(0, -h.h * 0.01 * a, 0) * CFrame.Angles(-0.03 * a, 0.05 * math.sin(t * 0.4) * a, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local e = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.8, 1)))
		local howl = smooth(seg(u, 0.3, 0.4)) * (1 - smooth(seg(u, 0.75, 0.9)))
		local vib = 0.02 * math.sin(u * 70) * howl
		h.headP += 0.7 * e
		h.jaw += 0.5 * howl
		h.tailP += 0.5 * e
		return about(0, h.len * 0.3, 0.5 * e + vib, 0, 0)
	end,
	aura = {
		{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 0.55, life = NR(1.6, 2.4), size = 0.3, speed = NR(0.1, 0.3), accel = V(0, -0.25, 0), spin = NR(-40, 40), color = cs(rgb(235, 240, 255), rgb(200, 205, 235)) },
		{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 0.45, life = NR(1, 1.5), size = 0.28, speed = NR(0.1, 0.3), color = cs(WHITE, rgb(255, 230, 120)) },
	},
	burst = {
		{ tex = "vfx_ring", amount = 2, life = NR(0.7, 0.9), size = 1.6, grow = 4, at = "head", color = cs(rgb(255, 230, 120)), alpha = 0.2 },
		{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 18, life = NR(1, 1.6), size = 0.4, speed = NR(3, 6), drag = 3, accel = V(0, -0.8, 0), spin = NR(-90, 90), color = cs(rgb(235, 240, 255), rgb(170, 180, 235)) },
		{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 10, life = NR(0.8, 1.2), size = 0.4, speed = NR(2, 4), drag = 3, at = "head", color = cs(WHITE, rgb(255, 230, 120)) },
	},
}

S.StarlightPhoenix = { -- a rising glide: lifts on slow strokes, then glides down wings held wide; trick: a flame spiral
	tier = 6,
	trick = "flame spiral",
	dur = 2.4,
	burstAt = 0.62,
	idle = function(h: Data, t: number, a: number): CFrame
		local c = t % 4.5
		local rise = smooth(seg(c, 0, 2.5))
		local glide = smooth(seg(c, 2.5, 4.5))
		local gliding = smooth(seg(c, 2.3, 2.8)) * (1 - smooth(seg(c, 4.1, 4.5)))
		h.wingR += (0.3 * gliding + 0.25 * math.sin(t * 2.2) * (1 - gliding)) * a
		h.tailP += 0.1 * math.sin(t * 1.4) * a
		return CFrame.new(0, h.h * 0.15 * (rise - glide) * a, 0)
			* about(h.h * 0.5, 0, (0.06 - 0.12 * gliding) * a, 0, 0.1 * math.sin(t * 0.5) * a)
	end,
	play = function(h: Data, u: number): CFrame
		local up = smooth(seg(u, 0, 0.6)) * (1 - smooth(seg(u, 0.65, 1)))
		local e = bell(u)
		h.wingR += 1 * e
		h.tailP += 0.3 * e
		h.headP += 0.25 * up
		return CFrame.new(0, h.h * 0.8 * up, 0) * CFrame.Angles(0, smooth(seg(u, 0, 0.65)) * PI2, 0.3 * e)
	end,
	aura = {
		{ tex = "vfx_flame_fb", alt = "vfx_glow", book = "loop", amount = 0.45, life = NR(0.6, 0.9), size = 0.6, grow = 0.4, speed = NR(0.8, 1.4), spread = Vector2.new(15, 15), accel = V(0, 1.5, 0), color = cs(rgb(255, 230, 150), rgb(255, 70, 190)), alpha = 0.2 },
		{ tex = "vfx_ember", alt = "vfx_spark", amount = 0.55, life = NR(0.9, 1.4), size = 0.2, speed = NR(0.6, 1.2), spread = Vector2.new(40, 40), accel = V(0, 1.2, 0), color = cs(rgb(255, 240, 180), rgb(255, 120, 60)) },
	},
	burst = {
		{ tex = "vfx_burst_fb", alt = "vfx_glow", book = "once", amount = 3, life = NR(0.6, 0.8), size = 2, grow = 1.4, speed = NR(0.5, 1.5), color = cs(rgb(255, 230, 150), rgb(255, 70, 190)), alpha = 0.1 },
		{ tex = "vfx_ember", alt = "vfx_spark", amount = 24, life = NR(0.7, 1.2), size = 0.3, speed = NR(5, 9), drag = 3, accel = V(0, 2, 0), color = cs(rgb(255, 240, 180), rgb(255, 120, 60)) },
		{ tex = "vfx_feather", amount = 6, life = NR(1, 1.5), size = 0.45, speed = NR(3, 5), drag = 3, accel = V(0, -1, 0), spin = NR(-150, 150), color = cs(rgb(255, 200, 60), rgb(255, 70, 190)), light = 0.6 },
	},
}

S.PlasmaRex = { -- a stompy sway with flapping tiny arms and a swinging tail; trick: a stomp and a plasma roar
	tier = 6,
	trick = "plasma roar",
	dur = 2.2,
	burstAt = 0.42,
	idle = function(h: Data, t: number, a: number): CFrame
		local s = math.sin(t * 1.4)
		h.armAlt += 0.25 * math.sin(t * 5) * a
		h.tailY += 0.3 * math.sin(t * 1.4 + 1) * a
		h.headP += 0.06 * math.sin(t * 2.8) * a
		h.jaw += 0.1 * pulse(t, 4.5, 0.5) * a
		return CFrame.new(h.h * 0.015 * s * a, 0, 0) * CFrame.Angles(0, 0, 0.04 * s * a)
	end,
	play = function(h: Data, u: number): CFrame
		local stomp = arc(seg(u, 0, 0.3))
		local roar = bell(seg(u, 0.35, 0.95))
		h.jaw += 0.9 * roar
		h.headP += 0.35 * roar
		h.armP += 0.6 * roar
		h.armAlt += 0.4 * math.sin(u * 50) * roar
		h.tailY += 0.3 * math.sin(u * 30) * roar
		h.legsP += 0.3 * stomp
		return CFrame.new(0, h.h * 0.12 * stomp, 0) * about(0, 0, 0.12 * roar, 0, 0)
	end,
	aura = {
		{ tex = "vfx_ember", alt = "vfx_spark", amount = 0.55, life = NR(0.8, 1.2), size = 0.22, speed = NR(0.6, 1.2), spread = Vector2.new(25, 25), accel = V(0, 1, 0), color = cs(rgb(255, 240, 120), rgb(255, 120, 40)) },
		{ tex = "vfx_spark", amount = 0.45, life = NR(0.3, 0.6), size = 0.26, speed = NR(0, 0.3), color = cs(WHITE, rgb(255, 170, 60)) },
	},
	burst = {
		{ tex = "vfx_flame_fb", alt = "vfx_glow", book = "loop", amount = 8, life = NR(0.4, 0.7), size = 0.8, grow = 0.6, speed = NR(5, 8), spread = Vector2.new(20, 20), drag = 3, at = "head", color = cs(rgb(255, 240, 120), rgb(255, 90, 40)), alpha = 0.2 },
		{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 2, grow = 4.5, flat = true, at = "feet", color = cs(rgb(255, 170, 60)), alpha = 0.15 },
		{ tex = "vfx_ember", alt = "vfx_spark", amount = 16, life = NR(0.5, 0.9), size = 0.3, speed = NR(5, 9), drag = 3, accel = V(0, -6, 0), color = cs(rgb(255, 240, 150), rgb(255, 100, 30)) },
	},
}

S.CrystalWhale = { -- a slow swim undulation with flipper strokes and a turning gold ring; trick: a breaching roll with a crystal splash
	tier = 6,
	trick = "crystal breach",
	dur = 2.3,
	burstAt = 0.5,
	idle = function(h: Data, t: number, a: number): CFrame
		local w = t * 1.1
		h.tailP += 0.35 * math.sin(w) * a
		h.wingR += 0.3 * math.sin(w + 1) * a
		h.spin += (0.8 * t) % PI2
		return CFrame.new(0, h.h * 0.06 * math.sin(w + 0.6) * a, 0)
			* CFrame.Angles(0.06 * math.sin(w + 0.3) * a, 0, 0.04 * math.sin(w * 0.5) * a)
	end,
	play = function(h: Data, u: number): CFrame
		local e = bell(u)
		local up = arc(seg(u, 0.05, 0.95))
		h.tailP += 0.6 * math.sin(u * 20) * e
		h.wingR += 0.6 * e
		h.spin += 6 * e
		return CFrame.new(0, h.h * 0.7 * up, 0) * about(h.h * 0.5, 0, 0.4 * math.cos(u * PI) * e, 0, smooth(seg(u, 0.2, 0.8)) * PI2)
	end,
	aura = {
		{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.5, life = NR(1.4, 2), size = 0.28, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.6, 0), color = cs(rgb(200, 245, 255), rgb(120, 210, 255)), alpha = 0.3 },
		{ tex = "vfx_shard", alt = "vfx_star4", amount = 0.35, life = NR(0.9, 1.4), size = 0.24, speed = NR(0.1, 0.4), spin = NR(-60, 60), color = cs(WHITE, rgb(255, 215, 90)) },
	},
	burst = {
		{ tex = "vfx_raindrop", alt = "vfx_spark", amount = 18, life = NR(0.6, 1), size = 0.35, speed = NR(5, 9), spread = Vector2.new(50, 50), drag = 2, accel = V(0, -14, 0), color = cs(rgb(230, 250, 255), rgb(120, 210, 255)) },
		{ tex = "vfx_shard", alt = "vfx_star4", amount = 12, life = NR(0.5, 0.9), size = 0.4, speed = NR(4, 7), drag = 3, spin = NR(-200, 200), color = cs(WHITE, rgb(255, 215, 90)) },
		{ tex = "vfx_ring", amount = 1, life = NR(0.6, 0.6), size = 1.6, grow = 4, flat = true, at = "feet", color = cs(rgb(150, 230, 255)), alpha = 0.2 },
	},
}

S.LaserPanther = { -- a low prowl with a swishing S-tail, ear flicks and slow gaze turns; trick: a crouch and a laser pounce
	tier = 6,
	trick = "laser pounce",
	dur = 1.9,
	burstAt = 0.4,
	idle = function(h: Data, t: number, a: number): CFrame
		h.tailY += 0.35 * math.sin(t * 1.3) * a
		h.tailP += 0.15 * math.sin(t * 0.9) * a
		h.earR += 0.3 * pulse(t + 1.1, 2.9, 0.18) * a
		h.headY += 0.4 * steps(t, 1.6, OWL_LOOK, 0.25) * a
		return CFrame.new(0, -h.h * 0.015 * (0.5 + 0.5 * math.sin(t * 0.8)) * a, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local crouch = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.3, 0.4)))
		local leap = arc(seg(u, 0.35, 0.75))
		local fwd = smooth(seg(u, 0.35, 0.75)) * (1 - smooth(seg(u, 0.75, 1)))
		h.legsP += 0.5 * leap
		h.tailP += 0.5 * leap
		h.headP += 0.2 * leap - 0.2 * crouch
		h.tailY += 0.4 * math.sin(u * 30) * crouch
		return CFrame.new(0, h.h * (0.45 * leap - 0.04 * crouch), -h.h * 0.3 * fwd)
	end,
	aura = {
		{ tex = "vfx_spark", amount = 0.55, life = NR(0.3, 0.6), size = 0.24, speed = NR(0, 0.3), color = cs(WHITE, rgb(170, 80, 255)) },
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(0.9, 1.4), size = 0.24, color = cs(WHITE, rgb(60, 255, 150)) },
	},
	burst = {
		{ tex = "vfx_wisp", alt = "vfx_streak", amount = 8, life = NR(0.4, 0.7), size = 0.6, grow = 0.5, speed = NR(6, 10), spread = Vector2.new(25, 25), drag = 4, color = cs(rgb(200, 150, 255), rgb(60, 255, 150)), alpha = 0.25 },
		{ tex = "vfx_spark", amount = 16, life = NR(0.3, 0.6), size = 0.32, speed = NR(6, 9), drag = 5, color = cs(WHITE, rgb(170, 80, 255)) },
		{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(60, 255, 150)), alpha = 0.25 },
	},
}

-- Secret -------------------------------------------------------------------------------------------------------------

S.NebulaDragon = { -- a slow majestic coil: body undulates, tail sweeps against the head; trick: a rising coil and a roar
	tier = 13,
	trick = "nebula coil",
	dur = 2.6,
	burstAt = 0.76,
	idle = function(h: Data, t: number, a: number): CFrame
		h.tailY += 0.4 * math.sin(t * 0.5 + 1.6) * a
		h.tailP += 0.15 * math.sin(t * 0.7) * a
		h.headY -= 0.15 * math.sin(t * 0.5) * a
		h.headP += 0.08 * math.sin(t * 0.9) * a
		h.wingR += 0.3 * math.sin(t * 1.2) * a
		h.spin += (0.6 * t) % PI2
		h.jaw += 0.15 * pulse(t, 6.3, 0.6) * a
		return CFrame.new(h.h * 0.06 * math.sin(t * 0.5 - 1) * a, h.h * 0.06 * math.sin(t * 0.7 + 0.5) * a, 0)
			* about(h.h * 0.5, 0, 0.06 * math.sin(t * 0.7) * a, 0.12 * math.sin(t * 0.5) * a, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local e = bell(u)
		local up = smooth(seg(u, 0, 0.7)) * (1 - smooth(seg(u, 0.8, 1)))
		local roar = bell(seg(u, 0.7, 0.98))
		h.wingR += 1.2 * e
		h.jaw += 0.7 * roar
		h.headP += 0.3 * roar
		h.tailY += 0.5 * math.sin(u * 14) * e
		h.spin += 8 * e
		return CFrame.new(0, h.h * 0.6 * up, 0)
			* about(h.h * 0.5, 0, 0.3 * roar, smooth(seg(u, 0.05, 0.8)) * PI2, 0.4 * bell(seg(u, 0.05, 0.8)))
	end,
	aura = {
		{ tex = "vfx_nebula", alt = "vfx_glow", amount = 0.35, life = NR(2, 3), size = 0.9, grow = 1.5, speed = NR(0.1, 0.4), spin = NR(-20, 20), color = cs(rgb(150, 90, 255), rgb(255, 110, 240)), alpha = 0.5 },
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.5, life = NR(1, 1.6), size = 0.35, speed = NR(0.2, 0.5), accel = V(0, 0.3, 0), color = cs(WHITE, rgb(255, 200, 70)) },
		{ tex = "vfx_wisp", alt = "vfx_spark", amount = 0.15, life = NR(1.2, 1.8), size = 0.6, grow = 0.6, speed = NR(0.5, 1), spread = Vector2.new(40, 40), accel = V(0, 0.5, 0), color = cs(rgb(110, 240, 255), rgb(255, 110, 240)), alpha = 0.35 },
	},
	burst = {
		{ tex = "vfx_vortex", alt = "vfx_ring", amount = 1, life = NR(0.9, 0.9), size = 2.5, grow = 3, flat = true, spin = NR(180, 240), at = "feet", color = cs(rgb(200, 140, 255), rgb(110, 240, 255)), alpha = 0.15 },
		{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.6, 0.6), size = 2.5, grow = 5, color = cs(rgb(255, 110, 240)), alpha = 0.15 },
		{ tex = "vfx_nebula", alt = "vfx_glow", amount = 8, life = NR(1, 1.5), size = 1.5, grow = 1.6, speed = NR(1.5, 3), drag = 2, color = cs(rgb(150, 90, 255), rgb(255, 110, 240)), alpha = 0.4 },
		{ tex = "vfx_star4", amount = 26, life = NR(0.6, 1.1), size = 0.5, speed = NR(6, 11), drag = 4, at = "head", color = cs(WHITE, rgb(255, 200, 70)) },
	},
}

S.EmberWyrm = { -- heavy smouldering wing beats, a slow tail sway and smoke puffs from the jaw; trick: rears and breathes fire
	tier = 13,
	trick = "fire breath",
	dur = 2.5,
	burstAt = 0.55,
	idle = function(h: Data, t: number, a: number): CFrame
		h.wingR += 0.35 * math.sin(t * 1.5) * a
		h.tailY += 0.35 * math.sin(t * 0.6 + 1.4) * a
		h.headY -= 0.12 * math.sin(t * 0.6) * a
		h.headP += 0.06 * math.sin(t * 1.1) * a
		h.jaw += 0.2 * pulse(t, 5.1, 0.5) * a
		return CFrame.new(0, h.h * 0.04 * math.sin(t * 1.5 - 0.6) * a, 0) * about(h.h * 0.5, 0, 0.04 * math.sin(t * 1.5) * a, 0, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local e = bell(u)
		local rear = smooth(seg(u, 0, 0.4)) * (1 - smooth(seg(u, 0.85, 1)))
		local breath = bell(seg(u, 0.45, 0.95))
		h.wingR += 1.1 * rear
		h.jaw += 0.9 * breath
		h.headP += 0.25 * rear - 0.35 * breath
		h.tailY += 0.5 * math.sin(u * 16) * e
		return CFrame.new(0, h.h * 0.3 * rear, 0) * about(h.h * 0.5, 0, 0.35 * rear, 0, 0)
	end,
	aura = {
		{ tex = "vfx_ember", alt = "vfx_spark", amount = 0.6, life = NR(1, 1.6), size = 0.24, speed = NR(0.6, 1.2), spread = Vector2.new(30, 30), accel = V(0, 1.2, 0), color = cs(rgb(255, 230, 90), rgb(255, 90, 30)) },
		{ tex = "vfx_flame_fb", alt = "vfx_glow", book = "loop", amount = 0.35, life = NR(0.6, 0.9), size = 0.6, grow = 0.4, speed = NR(0.8, 1.4), spread = Vector2.new(15, 15), accel = V(0, 1.5, 0), color = cs(rgb(255, 230, 90), rgb(255, 70, 30)), alpha = 0.2 },
		{ tex = "vfx_wisp", alt = "vfx_glow", amount = 0.2, life = NR(1.4, 2), size = 0.6, grow = 1.4, speed = NR(0.4, 0.8), accel = V(0, 0.6, 0), at = "head", color = cs(rgb(90, 70, 70), rgb(50, 40, 45)), alpha = 0.5, light = 0 },
	},
	burst = {
		{ tex = "vfx_flame_fb", alt = "vfx_glow", book = "loop", amount = 18, life = NR(0.4, 0.7), size = 0.9, grow = 1.6, speed = NR(8, 12), spread = Vector2.new(12, 12), drag = 2, at = "head", color = cs(rgb(255, 240, 140), rgb(255, 70, 30)), alpha = 0.15 },
		{ tex = "vfx_burst_fb", alt = "vfx_glow", book = "once", amount = 2, life = NR(0.6, 0.8), size = 2.2, grow = 1.4, speed = NR(0.5, 1.5), color = cs(rgb(255, 230, 90), rgb(255, 90, 30)), alpha = 0.1 },
		{ tex = "vfx_ember", alt = "vfx_spark", amount = 24, life = NR(0.6, 1.1), size = 0.32, speed = NR(5, 9), drag = 3, accel = V(0, -5, 0), color = cs(rgb(255, 240, 150), rgb(255, 90, 30)) },
		{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.6, 0.6), size = 2.5, grow = 5, flat = true, at = "feet", color = cs(rgb(255, 120, 40)), alpha = 0.15 },
	},
}

S.AuroraStag = { -- proud slow head sweeps, ear flicks and tail flicks under an aurora shimmer; trick: rears up and stamps an aurora wave
	tier = 13,
	trick = "aurora stamp",
	dur = 2.4,
	burstAt = 0.72,
	idle = function(h: Data, t: number, a: number): CFrame
		h.headY += 0.12 * math.sin(t * 0.5) * a
		h.headP += 0.05 * math.sin(t * 1.1) * a
		h.earR += 0.35 * pulse(t + 0.8, 2.5, 0.18) * a
		h.tailP += 0.3 * pulse(t, 1.9, 0.12) * a
		return CFrame.new(0, h.h * 0.005 * math.sin(t * 1.6) * a, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local rear = smooth(seg(u, 0, 0.35)) * (1 - smooth(seg(u, 0.55, 0.7)))
		local stamp = bell(seg(u, 0.62, 0.85))
		h.legsP += 0.6 * rear
		h.headP += 0.4 * rear - 0.2 * stamp
		h.tailP += 0.5 * rear
		return CFrame.new(0, h.h * (0.05 * rear - 0.03 * stamp), 0) * about(0, h.len * 0.3, 0.45 * rear, 0, 0)
	end,
	aura = {
		{ tex = "vfx_wisp", alt = "vfx_glow", amount = 0.3, life = NR(1.6, 2.4), size = 0.8, grow = 1.4, speed = NR(0.2, 0.5), accel = V(0, 0.5, 0), at = "head", color = cs(rgb(90, 255, 220), rgb(200, 120, 255)), alpha = 0.4 },
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.3, speed = NR(0.1, 0.4), color = cs(WHITE, rgb(90, 255, 220)) },
		{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 0.3, life = NR(1.8, 2.6), size = 0.24, speed = NR(0.1, 0.3), accel = V(0, -0.3, 0), spin = NR(-40, 40), color = cs(rgb(240, 250, 255), rgb(200, 230, 255)) },
	},
	burst = {
		{ tex = "vfx_vortex", alt = "vfx_ring", amount = 1, life = NR(0.9, 0.9), size = 2.5, grow = 3, flat = true, spin = NR(180, 240), at = "feet", color = cs(rgb(90, 255, 220), rgb(200, 120, 255)), alpha = 0.15 },
		{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.6, 0.6), size = 2.5, grow = 5, flat = true, at = "feet", color = cs(rgb(90, 255, 220)), alpha = 0.15 },
		{ tex = "vfx_wisp", alt = "vfx_streak", amount = 10, life = NR(0.8, 1.2), size = 0.8, grow = 0.6, speed = NR(4, 7), spread = Vector2.new(60, 60), drag = 3, accel = V(0, 2, 0), color = cs(rgb(90, 255, 220), rgb(200, 120, 255)), alpha = 0.3 },
		{ tex = "vfx_star4", amount = 22, life = NR(0.6, 1.1), size = 0.45, speed = NR(5, 9), drag = 4, at = "head", color = cs(WHITE, rgb(200, 120, 255)) },
	},
}

S.SaucerSquid = { -- a pulsing float with waving tentacles, fin flaps and the saucer always spinning; trick: a tractor-beam spin up
	tier = 13,
	trick = "tractor beam",
	dur = 2.4,
	burstAt = 0.35,
	idle = function(h: Data, t: number, a: number): CFrame
		local c = t % 2.6
		h.limb += 0.35 * (0.5 + bell(seg(c, 0.2, 0.7))) * a
		h.spin += (1.2 * t) % PI2
		h.wingR += 0.25 * math.sin(t * 2.4) * a
		return CFrame.new(0, h.h * 0.05 * math.sin(t * 1.2) * a, 0) * CFrame.Angles(0, 0, 0.05 * math.sin(t * 0.9) * a)
	end,
	play = function(h: Data, u: number): CFrame
		local e = bell(u)
		local up = smooth(seg(u, 0, 0.6)) * (1 - smooth(seg(u, 0.8, 1)))
		h.limb += 0.9 * e
		h.spin += 14 * e
		h.wingR += 0.5 * e
		return CFrame.new(0, h.h * 0.5 * up, 0) * CFrame.Angles(0, smooth(seg(u, 0.1, 0.9)) * PI2, 0)
	end,
	aura = {
		{ tex = "vfx_spark", amount = 0.5, life = NR(0.4, 0.7), size = 0.24, speed = NR(0, 0.4), color = cs(WHITE, rgb(60, 255, 160)) },
		{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.4, life = NR(1.2, 1.8), size = 0.26, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.5, 0), color = cs(rgb(200, 180, 255), rgb(90, 70, 180)), alpha = 0.3 },
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.28, color = cs(WHITE, rgb(60, 255, 160)) },
	},
	burst = {
		{ tex = "vfx_ring", amount = 1, life = NR(0.8, 0.8), size = 2.2, grow = 0.4, flat = true, at = "feet", color = cs(rgb(60, 255, 160)), alpha = 0.2 },
		{ tex = "vfx_vortex", alt = "vfx_ring", amount = 1, life = NR(0.9, 0.9), size = 2.5, grow = 2.5, flat = true, spin = NR(200, 260), at = "feet", color = cs(rgb(60, 255, 160), rgb(150, 110, 255)), alpha = 0.15 },
		{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 18, life = NR(0.6, 1), size = 0.4, speed = NR(2, 4), drag = 2, accel = V(0, 4, 0), color = cs(WHITE, rgb(60, 255, 160)) },
		{ tex = "vfx_star4", amount = 16, life = NR(0.6, 1), size = 0.45, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(150, 110, 255)) },
	},
}

-- 2026-12-23: the limited pet of the Release Bundle -------------------------------------------------------------------

-- a pet's hidden parts (the capybara's bird inside the head, PetLife.BirdAt; the eyelids): how much of them shows
local BIRD, LIDS = { "Bird", "BirdWingL", "BirdWingR" }, { "LidL", "LidR" }
local hiddenSeen: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any
local function showHidden(m: Model, names: { string }, seen: number)
	if (hiddenSeen[m] or 0) ~= seen then
		hiddenSeen[m] = seen
		for _, nm in names do
			local p = m:FindFirstChild(nm, true)
			if p and p:IsA("BasePart") then
				p.Transparency = 1 - seen
			end
		end
	end
end
local VISIT = PetLife.BIRD_GONE + 0.8 -- it leans back before the bird is there and gets up after it

S.AngelCapybara = { -- a slow, sleepy hover, its ears wiggle; trick: it leans back on the air, wings laid down, while a small bird rests on its head
	tier = 8,
	trick = "a bird on its head",
	dur = VISIT,
	burstAt = 1.5 / VISIT, -- the bird is down
	idle = function(h: Data, t: number, a: number): CFrame
		if not h.bird then
			showHidden(h.model, BIRD, 0)
		end
		h.headP += 0.05 * math.sin(t * 0.9) * a
		h.headR += 0.07 * math.sin(t * 0.55) * a
		h.earR += 0.45 * pulse(t, 4.3, 0.5) * math.sin(t * 38) * a
		return CFrame.new(0, h.h * 0.015 * math.sin(t * 1.3) * a, 0) * CFrame.Angles(0.03 * math.sin(t * 0.8) * a, 0, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local v = u * VISIT - 0.4
		local from, seen = if h.phase % 2 < 1 then 1 else -1, 0
		local rest = smooth(seg(v, -0.4, 0.5)) * (1 - smooth(seg(v, PetLife.BIRD_GONE - 0.6, PetLife.BIRD_GONE + 0.3)))
		local down = smooth(seg(v, 1, 1.5)) * (1 - smooth(seg(v, 3.8, 4.2))) -- the bird sits: it holds still, else it looks after it
		if v > 0 then
			h.bird, h.birdUp, seen = PetLife.BirdAt(v, from, h.h)
		end
		showHidden(h.model, BIRD, seen)
		h.fold = 0.75 * rest
		h.headP += (0.24 * (1 - down) + 0.05 * math.sin(v * 1.6) * down) * rest
		h.headY += 0.4 * from * (if v < 2 then -1 else 1) * (1 - down) * rest
		h.headR += 0.07 * math.sin(v * 1.7) * down
		return CFrame.new(0, -0.1 * h.h * rest, 0) * about(0.35 * h.h, 0.2 * h.h, 0.28 * rest, 0, 0)
	end,
	aura = {
		{ tex = "vfx_feather", alt = "vfx_spark", amount = 0.25, life = NR(1.8, 2.6), size = 0.32, speed = NR(0.2, 0.5), accel = V(0, -0.4, 0), spin = NR(-90, 90), color = cs(WHITE, rgb(255, 226, 150)), light = 0.3 },
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.6), size = 0.3, speed = NR(0.1, 0.4), at = "head", color = cs(WHITE, rgb(255, 214, 90)) },
	},
	burst = {
		{ tex = "vfx_feather", alt = "vfx_spark", amount = 5, life = NR(1.2, 1.8), size = 0.38, speed = NR(1.5, 3), drag = 2.5, accel = V(0, -1.2, 0), spin = NR(-120, 120), at = "head", color = cs(WHITE, rgb(255, 226, 150)), light = 0.3 },
		{ tex = "vfx_star4", alt = "vfx_spark", amount = 8, life = NR(0.6, 1), size = 0.32, speed = NR(2, 4), drag = 3, at = "head", color = cs(WHITE, rgb(255, 214, 90)) },
	},
}

-- 2026-12-24: the pets of Frostfall (docs/FROSTFALL.md) ---------------------------------------------------------------

S.FrostMammoth = { -- heavy and a bit clumsy: it tips from side to side, slow ear flaps; trick: its trunk showers its own head with snow, and that makes it sneeze
	tier = 8,
	trick = "snow shower",
	dur = 3.8,
	burstAt = 1.05 / 3.8, -- the trunk is up; the sneeze comes 1.72 s later
	idle = function(h: Data, t: number, a: number): CFrame
		if not h.trickT then
			showHidden(h.model, LIDS, 0)
		end
		h.headP += 0.05 * math.sin(t * 0.8) * a
		h.headR += 0.05 * math.sin(t * 0.6 + 1) * a
		h.earR += 0.45 * pulse(t, 4.6, 0.7) * a
		h.tailY += 0.4 * pulse(t + 2, 3.9, 1.2) * math.sin(t * 9) * a
		return CFrame.new(0, h.h * 0.012 * math.sin(t * 1.1) * a, 0) * CFrame.Angles(0, 0, 0.03 * math.sin(t * 0.7) * a)
	end,
	play = function(h: Data, u: number): CFrame
		local v = u * 3.8
		local dip = bell(seg(v, 0, 0.6)) -- it takes the snow up
		local up = smooth(seg(v, 0.45, 0.95)) * (1 - smooth(seg(v, 1.55, 1.95)))
		local ah = 0.5 * bell(seg(v, 1.85, 2.3)) + smooth(seg(v, 2.25, 2.65)) * (1 - smooth(seg(v, 2.72, 2.82)))
		local choo = smooth(seg(v, 2.72, 2.82)) * (1 - smooth(seg(v, 3.02, 3.4)))
		local shake = bell(seg(v, 3.15, 3.8)) * math.sin(v * 24)
		showHidden(h.model, LIDS, if v > 2.55 and v < 3.15 then 1 else 0)
		-- up: the tip stands straight up before the forehead, so the snow rises over the head; curled further it blows into the wool
		h.trunkP += -0.25 * dip + 1 * up + 0.5 * ah + 0.8 * choo
		h.trunkC += 0.35 * dip + 0.2 * up + 0.35 * ah - 0.25 * choo
		h.headP += -0.1 * dip + 0.12 * up + 0.4 * ah - 0.42 * choo
		h.headR += 0.14 * shake
		h.earR += 0.5 * ah + 0.3 * shake
		h.wingR += 0.4 * ah - 0.35 * choo
		h.tailP += 0.8 * choo
		return CFrame.new(0, h.h * 0.03 * ah, h.len * 0.07 * choo) * about(0.3 * h.h, 0.2 * h.len, 0.1 * ah - 0.12 * choo, 0, 0.05 * shake)
	end,
	aura = {
		{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 0.35, life = NR(1.8, 2.6), size = 0.3, speed = NR(0.1, 0.3), accel = V(0, -0.35, 0), spin = NR(-40, 40), color = cs(WHITE, rgb(196, 224, 255)) },
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.3, life = NR(1, 1.6), size = 0.28, speed = NR(0.1, 0.4), color = cs(WHITE, rgb(150, 205, 255)) },
	},
	burst = {
		{ tex = "vfx_smoke_fb", alt = "vfx_glow", book = "once", amount = 3, life = NR(0.7, 1), size = 0.9, grow = 1.3, speed = NR(5, 8), spread = Vector2.new(14, 14), drag = 2.5, at = "trunk", color = cs(WHITE, rgb(214, 232, 255)), light = 0.2 },
		{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 9, life = NR(1.2, 1.8), size = 0.36, speed = NR(7, 11), spread = Vector2.new(22, 22), drag = 1.5, accel = V(0, -4, 0), at = "trunk", color = cs(WHITE, rgb(214, 232, 255)) },
		{ tex = "vfx_smoke_fb", alt = "vfx_glow", book = "once", amount = 4, life = NR(0.45, 0.7), size = 0.8, grow = 1.6, speed = NR(6, 10), spread = Vector2.new(12, 12), drag = 5, at = "trunk", color = cs(WHITE, rgb(214, 232, 255)), light = 0.2, late = 1.72 },
		{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 10, life = NR(0.6, 1.1), size = 0.3, speed = NR(8, 13), spread = Vector2.new(20, 20), drag = 4, accel = V(0, -2, 0), at = "trunk", color = cs(WHITE, rgb(196, 224, 255)), late = 1.72 },
	},
}

S.SnowLeopard = { -- its long heavy tail curls and uncurls, an ear flicks; trick: it hops round, wraps itself in its tail and naps with its cheek on it
	tier = 7,
	trick = "tail nap",
	dur = 4.5,
	burstAt = 0.6 / 4.5, -- it lands; it springs up again 2.75 s later
	aims = "swish",
	idle = function(h: Data, t: number, a: number): CFrame
		if not h.trickT then
			showHidden(h.model, LIDS, 0)
		end
		h.tailC += (0.08 + 0.12 * math.sin(t * 0.9)) * a -- never curled further than it is built: the tip stays clear of the wing
		h.headY += 0.12 * math.sin(t * 0.5 + 1) * a
		h.earR += 0.5 * pulse(t, 3.7, 0.22) * a
		return CFrame.new(0, h.h * 0.01 * math.sin(t * 1.5) * a, 0)
	end,
	play = function(h: Data, u: number): CFrame
		local v = u * 4.5
		local hop = arc(seg(v, 0.1, 0.6)) + arc(seg(v, 3.35, 3.85))
		local turn = smooth(seg(v, 0.1, 0.6)) * (1 - smooth(seg(v, 3.35, 3.85))) -- its body turns aside under a head that stays
		local wrap = smooth(seg(v, 0.3, 1)) * (1 - smooth(seg(v, 3.25, 3.6)))
		local rest = smooth(seg(v, 0.6, 1.1)) * (1 - smooth(seg(v, 3.15, 3.4)))
		local shake = bell(seg(v, 3.8, 4.5)) * math.sin(v * 24)
		showHidden(h.model, LIDS, if v > 1.15 and v < 3.15 then 1 else 0)
		h.tailR += 1.25 * wrap
		h.tailY -= 0.86 * wrap
		h.tailC += 0.2 * wrap + 0.05 * rest * math.sin(v * 3)
		h.headY += 1.02 * turn
		h.headP += (0.03 * math.sin(v * 3) - 0.14) * rest
		h.headR += 0.2 * rest + 0.14 * shake
		h.earR += 0.5 * bell(seg(v, 2.1, 2.35)) + 0.3 * shake
		h.wingR += 0.85 * wrap + 0.3 * hop -- up and back, out of the tail's way
		h.wingP += 0.55 * wrap
		return CFrame.new(0, h.h * (0.18 * hop - 0.05 * rest), 0) * CFrame.Angles(0, -0.98 * turn, 0.05 * shake)
	end,
	aura = {
		{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 0.3, life = NR(1.8, 2.6), size = 0.28, speed = NR(0.1, 0.3), accel = V(0, -0.35, 0), spin = NR(-40, 40), color = cs(WHITE, rgb(208, 200, 255)) },
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.3, life = NR(1, 1.6), size = 0.28, speed = NR(0.1, 0.4), color = cs(WHITE, rgb(170, 156, 255)) },
	},
	burst = {
		{ tex = "vfx_smoke_fb", alt = "vfx_glow", book = "once", amount = 4, life = NR(0.5, 0.8), size = 0.8, grow = 1.5, speed = NR(3, 5), spread = Vector2.new(80, 80), drag = 4, at = "feet", color = cs(WHITE, rgb(226, 224, 255)), light = 0.2 },
		{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 8, life = NR(0.7, 1.1), size = 0.32, speed = NR(4, 7), spread = Vector2.new(70, 70), drag = 3, accel = V(0, -4, 0), at = "feet", color = cs(WHITE, rgb(214, 210, 255)) },
		{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 12, life = NR(0.9, 1.4), size = 0.34, speed = NR(5, 9), drag = 3, accel = V(0, -4, 0), color = cs(WHITE, rgb(214, 210, 255)), late = 2.75 },
		{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 6, life = NR(0.6, 1), size = 0.34, speed = NR(3, 6), drag = 3, color = cs(WHITE, rgb(170, 156, 255)), late = 2.75 },
	},
}

-- Day 17: the newest species live in PetStylesD17 (Source size limit)
require(script.Parent:WaitForChild("PetStylesD17") :: ModuleScript)({ S = S, MECH_LOOK = MECH_LOOK, NR = NR, OWL_LOOK = OWL_LOOK, PI = PI, PI2 = PI2, RAINBOW = RAINBOW, V = V, WHITE = WHITE, about = about, arc = arc, bell = bell, cs = cs, pulse = pulse, rgb = rgb, seg = seg, smooth = smooth, steps = steps })
-- Day 18: the wave 3 species live in PetStylesD18 (Source size limit)
require(script.Parent:WaitForChild("PetStylesD18") :: ModuleScript)({ S = S, NR = NR, OWL_LOOK = OWL_LOOK, PI = PI, PI2 = PI2, RAINBOW = RAINBOW, V = V, WHITE = WHITE, about = about, arc = arc, bell = bell, cs = cs, pulse = pulse, rgb = rgb, seg = seg, smooth = smooth, steps = steps })

-- runtime ------------------------------------------------------------------------------------------------------------

local reduced = false
local aliveLoad, rateLoad = 0, 0
local tricksNear = 0
local burstBudget: any = if FXKit then FXKit.budget(260, 160) else nil
local byModel: { [Model]: any } = setmetatable({}, { __mode = "k" }) :: any

local Handle = {}
Handle.__index = Handle
export type Handle = typeof(setmetatable({} :: Data, Handle))

local function largestPart(model: Model): BasePart?
	local best: BasePart? = nil
	local bestV = -1
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and d.Name ~= "Root" then
			local v = d.Size.X * d.Size.Y * d.Size.Z
			if v > bestV then
				best, bestV = d, v
			end
		end
	end
	return best
end

local function seq3(a: number, b: number, c: number): NumberSequence
	return NumberSequence.new({ NumberSequenceKeypoint.new(0, a), NumberSequenceKeypoint.new(0.25, b), NumberSequenceKeypoint.new(1, c) })
end

-- where a layer emits: the body's volume, a point at the feet, or the head's volume
local function hostFor(h: Data, at: string?): Instance?
	local body = h.body
	if not body then
		return nil
	end
	if at == "feet" then
		if not h.feet then
			local att = Instance.new("Attachment")
			att.Name = "StyleFeet"
			-- upright in world space at Attach, so Top (the emission axis) points up and Front lies along the ground
			att.CFrame = body.CFrame:ToObjectSpace(CFrame.new(h.model:GetPivot().Position))
			att.Parent = body
			h.feet = att
			table.insert(h.made, att)
		end
		return h.feet
	elseif at == "head" then
		local head = h.model:FindFirstChild("Head", true)
		if head and head:IsA("BasePart") then
			return head
		end
	elseif at == "trunk" then
		local tip = h.model:FindFirstChild("Trunk3", true)
		if tip and tip:IsA("BasePart") then
			local att = tip:FindFirstChild("StyleTrunk") :: Attachment?
			if not att then -- between its nostrils; Top, the emission axis, points where it blows
				local new = Instance.new("Attachment")
				new.Name = "StyleTrunk"
				new.CFrame = CFrame.new(0, 0.2 * tip.Size.Y, -0.5 * tip.Size.Z) * CFrame.Angles(-1.08, 0, 0)
				new.Parent = tip
				table.insert(h.made, new)
				att = new
			end
			return att
		end
	end
	return body
end

-- No circle round a pet (owner, 2026-12-21: the pens are free to roam). A burst layer listed as a ring shoots out as this many
-- streaks of light instead, in its colour and as far as the ring grew: low over the ground when flat, else to all sides
local ROUND: { [string]: number } = { vfx_ring = 9, vfx_shock_fb = 12, vfx_vortex = 14 }
local function shoot(h: Data, L: Layer): ParticleEmitter?
	local parent = hostFor(h, L.at)
	if not parent or not FXKit.T.rain then
		return nil
	end
	local size, life, reach = L.size * h.s * 0.75, L.life.Max, L.size * h.s * (L.grow or 1)
	local e = FXKit.emitter(parent, {
		tex = FXKit.T.rain,
		life = NR(life * 0.7, life),
		size = seq3(size * 0.6, size, size * 0.5),
		alpha = FXKit.fade((L.alpha or 0.15) * 0.5, 0.05, 0.5),
		color = L.color,
		light = 0.35, -- added light is only white on the bright lawn
		speed = NR(reach * 0.75 / life, reach * 1.15 / life),
		drag = 2 / life,
		spread = if L.flat then Vector2.new(4, 180) else Vector2.new(180, 180),
		dir = if L.flat then Enum.NormalId.Front else nil,
		orient = Enum.ParticleOrientation.VelocityParallel,
		zoff = 0.3,
		name = "PetStyle",
	}) :: ParticleEmitter
	table.insert(h.made, e)
	return e
end

-- one emitter for a layer (nil while neither its texture nor its alt is uploaded)
local function build(h: Data, L: Layer): ParticleEmitter?
	if not FXKit then
		return nil
	elseif ROUND[L.tex] then
		return shoot(h, L)
	end
	local id: string? = FXKit.tex(L.tex)
	local book = L.book
	if not id and L.alt then
		id = FXKit.tex(L.alt)
		book = nil
	end
	local parent = hostFor(h, L.at)
	if not id or not parent then
		return nil
	end
	local s = h.s
	local size = L.size * s
	local sp = L.speed or NR(0)
	local e = FXKit.emitter(parent, {
		tex = id,
		life = L.life,
		size = seq3(size * 0.55, size, size * (L.grow or 0.3)),
		alpha = FXKit.fade(L.alpha or 0.15, 0.15, 0.65),
		color = L.color,
		speed = NR(sp.Min * s, sp.Max * s),
		drag = L.drag,
		light = L.light,
		influence = if (L.light or 1) < 0.5 then 1 else 0,
		spread = L.spread or Vector2.new(180, 180),
		spin = L.spin or NR(-40, 40),
		accel = if L.accel then L.accel * s else nil,
		book = book,
		fps = if book and book ~= "once" then NR(14, 22) else nil,
		zoff = 0.3,
		name = "PetStyle",
	}) :: ParticleEmitter
	table.insert(h.made, e)
	return e
end

local function setAura(h: Data, want: number)
	if want == h.auraM or #h.aura == 0 then
		return
	end
	local dA = h.load * (want - h.auraM)
	local dR = h.rate * (want - h.auraM)
	if want > h.auraM and (aliveLoad + dA > CAP_ALIVE or rateLoad + dR > CAP_RATE) then
		return -- over the global cap: this pet stays as it is and asks again on its next step
	end
	aliveLoad += dA
	rateLoad += dR
	h.auraM = want
	for i, e in h.aura do
		e.Rate = h.auraBase[i] * want
		e.Enabled = want > 0
	end
end

local function endTrick(h: Data, now: number)
	if h.slot then
		h.slot = false
		tricksNear = math.max(0, tricksNear - 1)
	end
	h.trickT = nil
	h.nextTrick = now + TRICK_GAP_MIN + math.random() * TRICK_GAP_RAND
end

local function fireBurst(h: Data)
	if not h.bursts then
		local list: { ParticleEmitter } = {}
		for _, L in h.style.burst do
			local e = build(h, L)
			if e then
				e:SetAttribute("Late", L.late)
				table.insert(list, e)
				table.insert(h.burstN, L.amount * (ROUND[L.tex] or 1))
			end
		end
		h.bursts = list
	end
	local k = TIER_BURST[h.style.tier] or 1
	local list: { ParticleEmitter } = h.bursts or {}
	for i, e in list do
		local n = math.max(1, math.floor(h.burstN[i] * k + 0.5))
		if burstBudget then
			n = FXKit.take(burstBudget, n)
		end
		local late = e:GetAttribute("Late")
		if n > 0 and type(late) == "number" then
			task.delay(late, e.Emit, e, n)
		elseif n > 0 then
			e:Emit(n)
		end
	end
end

local function clear(h: Data)
	h.headP, h.headY, h.headR, h.jaw = 0, 0, 0, 0
	h.tailY, h.tailP, h.tailR, h.tailC, h.wingR, h.wingP, h.fold, h.bird = 0, 0, 0, 0, 0, 0, 0, nil
	h.earR, h.earP, h.legsP, h.armP, h.armAlt = 0, 0, 0, 0, 0
	h.spin, h.limb, h.thrust, h.maneP, h.maneR, h.trunkP, h.trunkC = 0, 0, 0, 0, 0, 0, 0
end

-- Play the signature move now. force skips the near-camera cap (the reveal hero, a scripted moment); ReducedMotion
-- always wins. The move starts on the next Step.
function Handle.Trick(self: Handle, force: boolean?): boolean
	if self.dead or reduced or self.trickT ~= nil then
		return false
	end
	local slot = not self.own and not force
	if slot then
		if tricksNear >= MAX_TRICKS then
			return false
		end
		tricksNear += 1
	end
	self.slot = slot
	self.trickT = 0
	self.burstDone = false
	return true
end

-- now = os.clock(); lod 0 near (full layer, tricks, aura), 1 mid (half layer, no tricks or aura), 2 far (nothing);
-- idle = standing still (tricks only then, full layer); flight = the own follower trailing a flight (no tricks, low
-- layer and aura). Returns the body offset in pivot space; the accent channels are filled for Accent.
function Handle.Step(self: Handle, now: number, lod: number, idle: boolean, flight: boolean): CFrame
	local first = self.last == nil
	local dt = if self.last then math.clamp(now - (self.last :: number), 0, 0.25) else 0
	self.last = now
	clear(self)
	if self.dead or lod >= 2 or reduced then -- ReducedMotion: the pet stands still, as before Day 8
		setAura(self, 0)
		if self.trickT then
			endTrick(self, now)
		end
		return IDENT
	end
	local st = self.style
	self.t = now + self.phase
	local target = (if lod == 0 then 1 else 0.5) * (if reduced then 0.3 else 1) * (if idle then 1 else 0.45) * (if flight then 0.6 else 1)
	self.amp = if first then target else self.amp + (target - self.amp) * math.min(1, dt * 4)
	local a = self.amp
	if self.trickT and (lod > 0 or reduced or flight) then
		endTrick(self, now)
	end
	local trickOff: CFrame? = nil
	local tt = self.trickT
	if tt then
		tt += dt
		self.trickT = tt
		local u = tt / st.dur
		if u >= 1 then
			endTrick(self, now)
		else
			if not self.burstDone and u >= st.burstAt then
				self.burstDone = true
				fireBurst(self)
			end
			trickOff = st.play(self, u)
			-- the idle layer steps back (eased in and out over 12% of the move) so the move reads clean
			a *= 1 - 0.7 * smooth(seg(u, 0, 0.12)) * smooth(seg(1 - u, 0, 0.12))
		end
	elseif self.auto and lod == 0 and idle and not flight and not reduced and now >= self.nextTrick then
		if not self:Trick(false) then
			self.nextTrick = now + 2 + math.random() * 3 -- the cap is full: ask again soon, still out of step with others
		end
	end
	local off = st.idle(self, self.t, a)
	if trickOff then
		off = off * trickOff
	end
	local want = 0
	if lod == 0 and not reduced and not self.noAura then
		want = (if flight then FLIGHT_AURA else 1) * (if self.mut then MUT_AURA else 1)
	end
	setAura(self, want)
	return off
end

-- Day 21: the life layer poses this pet, the style keeps only its aura (no idle, no trick)
function Handle.Glow(self: Handle, now: number)
	if self.trickT then
		endTrick(self, now)
	end
	self.last = now
	setAura(self, if self.dead or reduced or self.noAura then 0 elseif self.mut then MUT_AURA else 1)
end

-- out of range or hidden: aura off, any trick ended, and the next Step starts from a fresh clock
function Handle.Sleep(self: Handle)
	setAura(self, 0)
	if self.trickT then
		endTrick(self, os.clock())
	end
	self.last = nil
	clear(self)
end

function Handle.Destroy(self: Handle)
	if self.dead then
		return
	end
	self:Sleep()
	self.dead = true
	byModel[self.model] = nil
	for _, inst in self.made do
		inst:Destroy()
	end
	table.clear(self.made)
	table.clear(self.aura)
end

-- public -------------------------------------------------------------------------------------------------------------

function PetStyles.Get(speciesId: string): Style?
	return S[speciesId]
end

function PetStyles.Attach(model: Model, speciesId: string, kind: string, scale: number?): Handle?
	local st = S[speciesId]
	if not st then
		return nil
	end
	local _, size = model:GetBoundingBox()
	local bodyI = model:FindFirstChild("Body", true)
	local body: BasePart? = if bodyI and bodyI:IsA("BasePart") then bodyI else largestPart(model)
	local now = os.clock()
	local d: Data = {
		model = model,
		style = st,
		own = kind == "Local",
		auto = kind ~= "Reveal",
		noAura = kind == "Reveal", -- the reveal has its own rarity effects
		h = math.max(0.5, size.Y),
		len = math.max(0.5, size.Z),
		s = math.max(0.2, scale or 1),
		phase = math.random() * 20,
		last = nil,
		t = 0,
		amp = 1,
		trickT = nil,
		slot = false,
		burstDone = false,
		nextTrick = now + 2 + math.random() * 16, -- desynchronised: pets built together never trick together
		body = body,
		feet = nil,
		aura = {},
		auraBase = {},
		auraM = 0,
		load = 0,
		rate = 0,
		mut = model:FindFirstChild("MutationAura", true) ~= nil,
		bursts = nil,
		burstN = {},
		made = {},
		dead = false,
		headP = 0,
		headY = 0,
		headR = 0,
		jaw = 0,
		tailY = 0,
		tailP = 0,
		tailR = 0,
		tailC = 0,
		wingR = 0,
		wingP = 0,
		fold = 0,
		bird = nil,
		birdUp = 0,
		earR = 0,
		earP = 0,
		legsP = 0,
		armP = 0,
		armAlt = 0,
		spin = 0,
		limb = 0,
		thrust = 0,
		maneP = 0,
		maneR = 0,
		trunkP = 0,
		trunkC = 0,
	}
	local h = setmetatable(d, Handle)
	if not d.noAura then
		local tierRate = TIER_RATE[st.tier] or 1
		for _, L in st.aura do
			local e = build(d, L)
			if e then
				local r = tierRate * L.amount
				table.insert(d.aura, e)
				table.insert(d.auraBase, r)
				d.rate += r
				d.load += r * (L.life.Min + L.life.Max) * 0.5
			end
		end
	end
	byModel[model] = h
	return h
end

-- Play a model's trick (the reveal hero, a scripted beat). false if the model has no handle or cannot play now.
function PetStyles.Trick(model: Model, force: boolean?): boolean
	local h = byModel[model]
	if not h then
		return false
	end
	return (h :: Handle):Trick(force ~= false)
end

function PetStyles.Frame(isReduced: boolean)
	reduced = isReduced
end

function PetStyles.Load(): (number, number, number)
	return aliveLoad, rateLoad, tricksNear
end

-- joint roles ------------------------------------------------------------------------------------------------------

local R_HEAD, R_JAW, R_TAIL, R_WING, R_EAR, R_LEGS, R_ARM, R_SPIN, R_LIMB, R_THRUST, R_MANE, R_BIRD, R_BIRDWING, R_TRUNK, R_CURL, R_TAILS = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16
local ROLE: { [string]: number } = {
	Head = R_HEAD,
	Jaw = R_JAW,
	Tail = R_TAIL,
	Tail2 = R_TAILS,
	Tail3 = R_TAILS,
	WingL = R_WING,
	WingR = R_WING,
	FinL = R_WING,
	FinR = R_WING,
	EarL = R_EAR,
	EarR = R_EAR,
	Legs = R_LEGS,
	Feet = R_LEGS,
	ArmL = R_ARM,
	ArmR = R_ARM,
	Ring = R_SPIN,
	Halo = R_SPIN,
	Crown = R_SPIN,
	Core = R_SPIN,
	PuffL = R_SPIN,
	PuffR = R_SPIN,
	ThrusterL = R_THRUST,
	ThrusterR = R_THRUST,
	Jetpack = R_THRUST,
	Mane = R_MANE,
	Bird = R_BIRD,
	BirdWingL = R_BIRDWING,
	BirdWingR = R_BIRDWING,
	Trunk = R_TRUNK,
	Trunk2 = R_CURL,
	Trunk3 = R_CURL,
}

-- the accent role of a rigged part: glows and faces follow their parent, so they take none
function PetStyles.RoleOf(name: string, motion: string): number
	local r = ROLE[name]
	if (motion == "glow" or motion == "follow") and not (r and r >= R_BIRD) then
		return 0
	end
	if r then
		return r
	end
	if string.sub(name, 1, 8) == "Tentacle" then
		return R_LIMB
	end
	return 0
end

-- extra local rotation for one joint about its hinge (pivot space, applied after its Motion); nil when there is none
function PetStyles.Accent(h: Handle, role: number, side: number, k: number): CFrame?
	if role == R_HEAD then
		if h.headP ~= 0 or h.headY ~= 0 or h.headR ~= 0 then
			return CFrame.Angles(h.headP, h.headY, h.headR)
		end
	elseif role == R_JAW then
		if h.jaw ~= 0 then
			return CFrame.Angles(-h.jaw, 0, 0) -- the Motion "snap" opens the jaw with a negative pitch too
		end
	elseif role == R_TAIL then
		if h.tailY ~= 0 or h.tailP ~= 0 or h.tailR ~= 0 then
			return CFrame.Angles(-h.tailP, h.tailY, h.tailR)
		end
	elseif role == R_TAILS then
		if h.tailC ~= 0 then
			return CFrame.Angles(h.tailC, 0, 0)
		end
	elseif role == R_WING then
		if h.fold > 0 then
			return CFrame.fromEulerAnglesYXZ(0, -side * 1.26 * h.fold, side * (h.wingR * (1 - h.fold) - 0.7 * h.fold))
		elseif h.wingR ~= 0 or h.wingP ~= 0 then
			return CFrame.Angles(h.wingP, 0, side * h.wingR)
		end
	elseif role == R_EAR then
		if h.earR ~= 0 or h.earP ~= 0 then
			return CFrame.Angles(h.earP, 0, side * h.earR)
		end
	elseif role == R_LEGS then
		if h.legsP ~= 0 then
			return CFrame.Angles(h.legsP, 0, 0)
		end
	elseif role == R_ARM then
		if h.armP ~= 0 or h.armAlt ~= 0 then
			return CFrame.Angles(h.armP + side * h.armAlt, 0, 0)
		end
	elseif role == R_SPIN then
		if h.spin ~= 0 then
			return CFrame.Angles(0, h.spin, 0)
		end
	elseif role == R_LIMB then
		if h.limb ~= 0 then
			return CFrame.Angles(h.limb * math.sin(h.t * 3 + k * 0.9), 0, 0.5 * h.limb * math.sin(h.t * 2.3 + k))
		end
	elseif role == R_THRUST then
		if h.thrust ~= 0 then
			return CFrame.Angles(h.thrust, 0, 0)
		end
	elseif role == R_MANE then
		if h.maneP ~= 0 or h.maneR ~= 0 then
			return CFrame.Angles(h.maneP, 0, h.maneR)
		end
	elseif role == R_TRUNK or role == R_CURL then
		local turn = if role == R_TRUNK then h.trunkP else h.trunkC
		if turn ~= 0 then
			return CFrame.Angles(turn, 0, 0)
		end
	elseif h.bird and role == R_BIRD then
		return h.bird
	elseif h.bird and role == R_BIRDWING then -- its wing hinges this far beside and under its own hinge (tools/art/pets11/bundle.py)
		return PetLife.BirdWing(h.bird, h.birdUp, Vector3.new(-side, 1, 0) * 0.0688 * h.h, side)
	end
	return nil
end

return PetStyles
