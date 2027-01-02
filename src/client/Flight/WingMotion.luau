--!strict
-- WingMotion (client; started by FlightClient.M.Start): moves every nearby player's wings with damped springs.
-- HubServer.AttachWing joins each moving wing part with a Motor6D: Day 3 voxel wings "Seg" (Inner segment on the Root at
-- the shoulder, Outer segment on its Inner at the wrist; part attributes Seg, Layer, Side), Day 2 / placeholder "Flap"
-- (driven as an Inner) and "Spin" (a part that turns, attribute Spin rad/s). Every joint is a 2-axis spring (flap = tip up
-- about the forward axis, sweep = tip back) chasing a per-mode target; Outer springs are softer, so they lag and whip
-- behind the Inner, and Bottom / Mid layers chase a time-shifted target with less travel, so the pairs ripple.
-- Modes (local player from ClientState.FlightState, others from their root speed):
--   hub           standing, walking and jumping in the hub (POSE, stepHub)
--   idle / hop    a film's standing (slow sway) and jump (lifted and open)
--   charge        Launchpad scene: spread and lifted, tremble scaled by State.LaunchPower
--   launch        downstroke + whip      fly      the tier's beat (below) over a posture: bank roll, climb / dive
--   flare         Icarus stall (0.2 s)   freefall tuck, then a second of trying to flap, then blown up round the body
--   lie / shake   the wake-up (State.WakePose): limp on the ground, then two quick beats on standing up
--   ride          tucked back on the mount, so the pet that made the catch is in view   hover  the summary (State.FallHover)
-- A ring / star pickup sweeps the wings back and snaps them open (SNAP). T4 "Thrust" emitters fire while launching / flying (full
-- flame at the launch).
-- 2026-12-25 (the owner: "make our wings more animated"): each tier has a character of its own on the ground too (STYLE's life): a
-- breath that runs from the shoulder to the hand and from the upper pair to the lower one, small acts now and then while he stands
-- (ACTS), an answer to setting off, stopping, jumping and landing (MOMENTS), a proud spread when he comes home from a flight or
-- puts on another pair (PROUD), and light that runs through the lit parts. Only the own wings and the FULL_OTHERS near ones of other
-- players (one in Performance Mode) act, flutter and shimmer. tools/wing_motion_check.py plays all of it offline.
-- Day 10, the beat (STYLE, per wing tier): feather wings push down fast, fold on the way up and glide between sets of
-- beats; jets trim and kick; crystal shards breathe. It is added AFTER the springs, so the downstroke stays sharp, and it
-- turns round the line of flight (STROKE), so the tips go up and down whatever the body's lean. State.Beat / M.BeatOf
-- share it with the body pose; each downstroke plays the tier's wing sound (other players': 3D, within 90 studs).
-- Day 4: every wing draws a ribbon trail and a few sparkles off each Top Outer tip while launching / flying, in the
-- tier's own glow colour (client-local instances on the wing parts).
-- Day 8 (Flight/FXKit, each only once its texture is uploaded): the ribbon is a vfx_trail_soft strip (bright at the
-- tip, soft edges, a bright inner line) instead of a flat untextured trail; the tip sparkles are looping
-- vfx_twinkle_fb flipbooks; each Top Outer also sheds a few vfx_feather particles in the glow colour that tumble away
-- behind (3 a second per tip). Toggled with the trails, so nothing runs while walking.
-- Wing Workshop (Flight/WorkshopFx): each wing in range also gets its player's Workshop effects, re-read from their
-- attributes twice a second; WingMotion only tells them when the wings fly
-- (with the tip effects), flap (a launch, a training flap) and pass a Star Ring. The tier's own effects stay as they are.
-- Each effect has a quiet sound at its moment (fxSound): Flap Burst a puff, Feather Trail a swish on take-off, Halo Wake a
-- shimmer tail, Wing Aura and Mythic Plumage as they come on.
-- 2026-12-27 (the owner: wings "usually tucked when idle and only fully expand when flying"): the pairs built by tools/art/fold_wings.py
-- have a skeleton of their own; Flight/WingRig moves them (stepFold), and this file only tells it what the player does. All that is said
-- above about poses, beats and feathers is for the pairs that are not rebuilt yet.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Audio = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("AudioConfig") :: ModuleScript) :: any
local FXKit = require(script.Parent:WaitForChild("FXKit", 10) :: ModuleScript) :: any
local BodyPose = require(script.Parent:WaitForChild("BodyPose", 10) :: ModuleScript) :: any
local WorkshopFx = require(script.Parent:WaitForChild("WorkshopFx", 10) :: ModuleScript) :: any
local WingRig = require(script.Parent:WaitForChild("WingRig", 10) :: ModuleScript) :: any
local WingsConfig = require(game:GetService("ReplicatedStorage"):WaitForChild("Config"):WaitForChild("WingsConfig", 10) :: ModuleScript) :: any

-- Day 12 (V4): what each tier sheds off its tips (tier 1: bits of paper)
local function tierSpec(tier: number, c: Color3): any?
	local T = FXKit.T -- the module's own T is declared below this
	local base = { rate = 4, life = NumberRange.new(0.6, 1.0), speed = NumberRange.new(1, 4), drag = 1.2, spin = NumberRange.new(-180, 180), light = 1, influence = 0, name = "TipTier" }
	if tier == 1 and T.confetti then
		base.tex, base.book = T.confetti, "loop"
		base.rate, base.light, base.influence = 3, 0, 0.5
		base.color = FXKit.cs(Color3.new(1, 1, 1), Color3.fromRGB(206, 222, 250))
		base.size = FXKit.seq({ 0.6, 0.6, 0.3 }, 0.3)
		base.accel = Vector3.new(0, -5, 0)
	elseif tier == 2 and T.twinkle then
		base.tex, base.book = T.twinkle, "loop"
		base.color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 150, 220)), ColorSequenceKeypoint.new(0.5, Color3.fromRGB(150, 220, 255)), ColorSequenceKeypoint.new(1, Color3.fromRGB(255, 240, 150)) })
		base.size = FXKit.seq({ 0, 1.1, 0 }, 0.3)
	elseif tier == 3 and T.lightning then
		-- a small spark now and then (the owner, 2026-12-23: "Thunderbolt needs less effects like that"; was 5 a second, twice the size)
		base.tex, base.book, base.fps = T.lightning, "random", NumberRange.new(24, 30)
		base.life, base.rate = NumberRange.new(0.15, 0.25), 0.7
		base.color = FXKit.hot(c)
		base.size = FXKit.seq({ 0.8, 1 }, 0.3)
	elseif tier == 4 and T.flame then
		base.tex, base.book = T.flame, "once"
		base.life, base.rate = NumberRange.new(0.35, 0.55), 5
		base.color = FXKit.cs(Color3.fromRGB(240, 255, 255), c) -- cyan like the light in the wing (2026-12-23; was orange)
		base.size = FXKit.seq({ 1.4, 0.6 }, 0.3)
		base.accel = Vector3.new(0, 4, 0)
	elseif (tier == 5 or tier == 10) and T.shard then
		base.tex = T.shard
		base.rate = 2 -- few and small: nothing may hide the wing's outline (2026-12-23)
		base.color = FXKit.cs(if tier == 5 then Color3.new(1, 1, 1) else Color3.fromRGB(150, 90, 255), c)
		base.size = FXKit.seq({ 0.5, 0.4, 0 }, 0.3)
		base.accel = Vector3.new(0, -6, 0)
		base.light = 0.6
	elseif tier == 6 and T.twinkle then -- in the wing's own gold and violet (2026-12-23: no little stars any more)
		base.tex, base.book = T.twinkle, "loop"
		base.color = FXKit.cs(Color3.fromRGB(255, 236, 170), Color3.fromRGB(214, 120, 255))
		base.size = FXKit.seq({ 0, 1.1, 0 }, 0.3)
	elseif tier == 7 and T.ember then -- the dragon drips fire
		base.tex = T.ember
		base.rate = 7
		base.color = FXKit.cs(Color3.fromRGB(255, 226, 130), Color3.fromRGB(255, 84, 20))
		base.size = FXKit.seq({ 0.9, 0.7, 0 }, 0.3)
		base.accel = Vector3.new(0, 3, 0)
	elseif tier == 8 and T.snow then
		base.tex = T.snow
		base.color = FXKit.cs(Color3.new(1, 1, 1), Color3.fromRGB(190, 236, 255))
		base.size = FXKit.seq({ 0.8, 0.7, 0 }, 0.3)
		base.light = 0.5
	elseif tier == 9 and T.cubes then -- bits of its light break off as blocks (2026-12-23: a mecha now, no stars)
		base.tex, base.book, base.grid = T.cubes, "pick", 2
		base.color = FXKit.cs(Color3.fromRGB(150, 255, 224), Color3.fromRGB(20, 200, 140))
		base.size = FXKit.seq({ 0.45, 0.35, 0 }, 0.3)
		base.light = 0
	elseif tier == 11 and FXKit.tex("aura_leafgold_fb") then -- the laurel lets go of a leaf
		base.tex, base.book = FXKit.tex("aura_leafgold_fb"), "loop"
		base.life = NumberRange.new(1, 1.6)
		base.color = ColorSequence.new(Color3.fromRGB(255, 214, 150))
		base.size = FXKit.seq({ 0.9, 0.9, 0.5 }, 0.3)
		base.accel, base.light = Vector3.new(0, -4, 0), 0.2
	elseif tier == 12 and T.shard then -- slivers of stained glass
		base.tex = T.shard
		base.color = FXKit.cs(Color3.fromRGB(90, 236, 226), Color3.fromRGB(190, 120, 255), Color3.fromRGB(255, 150, 190))
		base.size = FXKit.seq({ 0.8, 0.6, 0 }, 0.3)
		base.light = 0.5
	elseif tier >= 6 and (T.star5 or T.nebula) then
		base.tex = T.star5 or T.nebula
		base.color = ColorSequence.new(Color3.new(1, 1, 1))
		base.size = FXKit.seq({ 0.8, 0.6, 0 }, 0.3)
		base.light = 0
	else
		return nil
	end
	base.alpha = FXKit.fade(0, 0.1, 0.6)
	return base
end
local T = FXKit.T

local M = {}

local WING_MODEL = "ConstellationWings" -- HubServer's wing model name
local RANGE = 150
-- spring stiffness (rad/s) and damping ratio per segment: the softer Outer lags the Inner (follow-through)
local SPRING: { [string]: { w: number, z: number } } = { Inner = { w = 16, z = 0.55 }, Outer = { w = 11, z = 0.42 } }
-- per layer: seconds behind the Top, share of the Top's travel
local LAYERS: { [string]: { lag: number, amp: number } } = {
	Top = { lag = 0, amp = 1 },
	Mid = { lag = 0.07, amp = 0.85 },
	Bottom = { lag = 0.08, amp = 0.75 }, -- Day 22: 0.14 let the upper wings swing down into the lower ones
}
local BURST = 420 -- deg/s kick on a pickup that comes too soon after the last one for a sweep of its own
local SNAP = 0.9 -- seconds between two of those: at top speed the rings come 2-3 a second
local HAND_BACK = 22 -- degrees the hands may sweep back: further on, the lower ones cross behind him. Alike for both pairs, else they cut through each other
-- other players whose wings get the small things too (acts, flutter, light)
-- shortcut: the first ones in the player list within FULL_NEAR studs, not the nearest; sort them if a crowd shows it
local FULL_OTHERS, FULL_NEAR = 3, 60

-- THE HUB (2026-12-23, the owner: "the way the wings move with the character when walking around in the hub is a little
-- wierd / not really smooth"). Stiff on the torso, the wings copied every step's jolt (5 a second) and every jerk of a turn or a
-- jump, a wave of their own (2.2 a second) beat against the steps, and their targets jumped between walk, idle and hop. Now they
-- hang on a calm copy of the torso, smooth weights blend the poses, the legs swing them, and a turn leaves them behind for a
-- moment. Every filter is exact in time, so 30 and 144 frames a second look alike.
-- degrees: Inner flap, Inner sweep, Outer flap, Outer sweep
local POSE = {
	Stand = { 0, 14, 0, 4 }, -- as far back as in a run, or the hands touch the wings
	Walk = { 2, 18, 4, 12 }, -- half folded
	Run = { 9, 14, 4, 8 }, -- a little open
	Air = { 16, 4, 8, 4 },
}
local RUN = 28 -- studs/s, WorldConfig.Hub.WalkSpeed
local HUB_SPRING: { [string]: { w: number, z: number } } = { Inner = { w = 16, z = 0.7 }, Outer = { w = 12, z = 0.55 } }
local LATE: { [string]: number } = { Top = 0, Mid = 0.4, Bottom = 0.7 } -- how much later than the upper pair (the hands: 1), in shares of life.wave
-- what he does goes through the wings: one swing there, back past the middle and out. turn: its seconds, fade: how fast it dies;
-- by: degrees of Inner flap, Inner sweep, Outer flap, Outer sweep (a bit over half of it is reached)
local RUN_OFF, STOP, JUMP, LAND = 1, 2, 3, 4
local MOMENTS: { { turn: number, fade: number, by: { number } } } = {
	{ turn = 0.8, fade = 0.28, by = { 22, -26, 14, -14 } }, -- sets off: they fly open and settle
	{ turn = 1, fade = 0.35, by = { 8, -18, 6, -22 } }, -- stops: they go on forward, then fold past their rest
	{ turn = 0.55, fade = 0.22, by = { -55, -6, 24, 8 } }, -- jumps: a real downstroke, the hands drag behind
	{ turn = 0.6, fade = 0.3, by = { -30, 0, -18, 4 } }, -- comes down: a dip and a rebound
}
local PROUD = { 20, -10, 10, -4 } -- the full spread (as POSE); further forward they cut into the hanging arms
local ARMS = -13 -- degrees: the furthest forward anything may bring an Inner in the hub, for the same reason
local SWING = 4 -- degrees of flap for a full stride
-- how the wings come after a turn (rad/s, damping), how much of it they stay behind and how many degrees at most
local TURN = { w = 14, z = 0.6, share = 0.6, back = 15, fore = 12 }
local CALM, HANG = 9, math.rad(60) -- how fast the calm copy follows the torso (1/s), the most it may lean away from it
local FLOAT = 7 -- degrees that hold a tip (8 studs out) in its place while the back under the wing moves a stud
local ON_BACK = Vector3.new(0, 0.45, 0.62) -- the wing root on the torso (the templates' AttachCFrame)
local BODY = { "Root", "Waist", "RLeg", "LLeg" }

type Life = { breath: number, deep: number, wave: number, hold: number?, scatter: number?, quick: number, loose: number, flutter: { number }?, twitch: number?,
	acts: { string }, pace: number, size: number, whip: number, light: { number }? }
type PlumeStyle = { kind: string, w: number, z: number, lag: number, wave: { number }, cyc: number, pace: number, flutter: number, close: number, open: number, twist: number, most: number,
	act: number, ruffle: number?, flap: number?, part: number?, rustle: { number }? }
type Style = { kind: string, hz: number, half: number, sink: number, bob: number, sfx: string, pitch: number, stop: { number }, fold: number?, rise: number?, top: number?, back: number?, life: Life, plume: PlumeStyle }
-- per wing tier: beats a second, half the beat's travel and how far the whole beat sits below the model's raised rest pose
-- (degrees; without the sink the tips clap together over the head), the body's travel in studs, sound and its pitch;
-- stop: how far one hard blow may bring the upper and the lower arms down before a wing goes through another (slam);
-- fold: how far the arms may sweep back (degrees; 50 without it, further back the tips of the two sides cross) where a wheel
-- turns on the spine or the wings are wide or thick; rise: how high a pose may lift them where the two sides would meet over
-- the head; top: how high a ring's kick may throw them in flight, for the same reason; back: how much further back the thick
-- ones rest in the hub, or his hands go into them
-- life: its character, from what it is made of.
--   breath   seconds a breath takes, deep: its degrees at the upper arms, wave: seconds from the shoulder to the hand
--   hold     a machine moves, stands and moves (1 = a plain wave)     scatter: seconds a shard may be early or late
--   quick    how stiff the wings hang in the hub, loose: how soon they come to rest (under 1 they swing on), both times HUB_SPRING
--   flutter  { degrees, times a second, the share that is always there }: a small unrest that comes and goes
--   twitch   degrees of a sudden jerk of one wing, every few seconds
--   acts     what it does now and then while he stands (ACTS; never the same twice in a row), pace: how slowly, size: how far
--   whip     in the air: how far the hands lag behind the arms and lash
--   light    { seconds a run of light takes, how much darker it is between two }; Thunderbolt has none (the owner: fewer effects)
-- plume: how its feathers move (THE FEATHERS), in degrees at the tip
--   kind     soft: curls    blade, plate: hard, turns as a whole    shard: floats and turns on the spot    flap: trims and locks
--            panel: opens and closes in steps
--   w, z     how stiff a feather hangs on the arm (rad/s) and how soon it is quiet (damping), lag: how much of the arm's speed bends it
--   wave     { standing, flying }: the wave that runs from the shoulder to the tip, cyc: how many of them lie on the wing, pace: how fast
--   flutter  of the rear edge at full speed     close, open: how far the rear feather goes over the others / away from them
--   twist    how far they open like slats on the way up     most: the furthest a tip may bend     act: in a ruffle, ruffle: seconds a wave of it takes (0.17; slower in one skin, or two ribs side by side crease it)
--   flap     of a flap or a panel    part: how far two plates part    rustle: { degrees, every so many seconds, for how long, times a second }
local STYLE: { Style } = {
	{ kind = "feather", hz = 1.90, half = 30, sink = 24, bob = 0.28, sfx = "WingPaper", pitch = 1.00, stop = { 54, 16 }, fold = 26, top = 18,
		life = { breath = 2.6, deep = 3.5, wave = 0.16, quick = 1.25, loose = 0.8, flutter = { 1.8, 4.6, 0.15 }, acts = { "Ruffle", "Shake", "Beat", "Stretch" }, pace = 0.8, size = 1, whip = 1.1 },
		plume = { kind = "soft", w = 19, z = 0.42, lag = 0.8, wave = { 3, 5 }, cyc = 0.9, pace = 1.2, flutter = 5, close = 18, open = 7, twist = 0, most = 24, act = 14, rustle = { 5, 3.7, 0.7, 11 } } }, -- Paper Wings
	{ kind = "feather", hz = 1.80, half = 31, sink = 24, bob = 0.30, sfx = "WingSoft", pitch = 0.95, stop = { 54, 28 }, fold = 26, top = 17,
		life = { breath = 3, deep = 4.5, wave = 0.4, quick = 1, loose = 0.85, acts = { "Ruffle", "Beat", "Stretch", "Shake" }, pace = 0.95, size = 1, whip = 1, light = { 3, 0.25 } },
		plume = { kind = "soft", w = 13, z = 0.5, lag = 1, wave = { 4, 6 }, cyc = 1, pace = 1, flutter = 3, close = 14, open = 12, twist = 10, most = 28, act = 14 } }, -- Rainbow Wings
	{ kind = "feather", hz = 1.70, half = 32, sink = 24, bob = 0.30, sfx = "WingDry", pitch = 1.15, stop = { 54, 28 }, fold = 26, top = 15,
		life = { breath = 3.2, deep = 3, wave = 0.12, quick = 1.35, loose = 0.9, twitch = 7, acts = { "Shake", "Stretch", "Beat" }, pace = 0.75, size = 1, whip = 1.15 },
		plume = { kind = "soft", w = 20, z = 0.3, lag = 0.75, wave = { 2, 3.5 }, cyc = 0.7, pace = 1.3, flutter = 4, close = 12, open = 12, twist = 8, most = 22, act = 11, rustle = { 7, 2.9, 0.35, 14 } } }, -- Thunderbolt Wings
	{ kind = "jet", hz = 1.40, half = 14, sink = 18, bob = 0.15, sfx = "WingMetal", pitch = 0.85, stop = { 48, 28 }, fold = 26,
		life = { breath = 4, deep = 2.5, wave = 0.1, hold = 2, quick = 1.1, loose = 1.25, acts = { "Shake", "Stretch" }, pace = 1.2, size = 0.8, whip = 0.8, light = { 2.6, 0.3 } },
		plume = { kind = "flap", w = 30, z = 0.7, lag = 0, wave = { 0, 0 }, cyc = 0, pace = 1, flutter = 0, close = 3, open = 3, twist = 0, most = 22, act = 0, flap = 18 } }, -- Aero Jets
	{ kind = "crystal", hz = 1.00, half = 20, sink = 18, bob = 0.22, sfx = "WingGlass", pitch = 1.00, stop = { 50, 12 }, fold = 26, rise = 16,
		life = { breath = 5.2, deep = 3.5, wave = 0.45, scatter = 0.35, quick = 0.8, loose = 1.1, acts = { "Stretch", "Beat", "Shake" }, pace = 1.5, size = 0.75, whip = 0.9, light = { 5.2, 0.3 } },
		plume = { kind = "shard", w = 7, z = 0.45, lag = 0.55, wave = { 4, 5 }, cyc = 1.3, pace = 0.7, flutter = 0, close = 5, open = 9, twist = 0, most = 16, act = 9 } }, -- Lunar Shards
	{ kind = "feather", hz = 1.25, half = 35, sink = 26, bob = 0.40, sfx = "WingCloth", pitch = 0.85, stop = { 52, 28 }, fold = 26, rise = 20, top = 18,
		life = { breath = 4.4, deep = 4.5, wave = 0.5, quick = 0.8, loose = 0.9, flutter = { 2, 0.35, 1 }, acts = { "Stretch", "Ruffle", "Beat" }, pace = 1.25, size = 1, whip = 1.2, light = { 4.4, 0.3 } },
		plume = { kind = "soft", w = 10, z = 0.5, lag = 1.05, wave = { 5, 8 }, cyc = 0.8, pace = 0.7, flutter = 1, close = 13, open = 12, twist = 10, most = 30, act = 13 } }, -- Galaxy Wings
	{ kind = "crystal", hz = 0.95, half = 22, sink = 18, bob = 0.30, sfx = "WingLeather", pitch = 0.85, stop = { 25, 45 }, back = 4,
		life = { breath = 5.6, deep = 3.5, wave = 0.35, quick = 0.62, loose = 1.25, acts = { "Beat", "Shake", "Stretch" }, pace = 1.6, size = 0.9, whip = 0.9, light = { 4.8, 0.35 } },
		plume = { kind = "plate", w = 9, z = 0.6, lag = 0.4, wave = { 3.6, 5 }, cyc = 0.8, pace = 0.55, flutter = 0, close = 8, open = 6, twist = 0, most = 11, act = 6, part = 1.4 } }, -- Magma Core Wings (Day 16)
	{ kind = "feather", hz = 1.30, half = 34, sink = 25, bob = 0.36, sfx = "WingGlass", pitch = 0.80, stop = { 34, 21 }, fold = 32, rise = 16, top = 14,
		life = { breath = 2.8, deep = 3.5, wave = 0.3, quick = 1.05, loose = 0.8, flutter = { 2.4, 1.7, 0.5 }, acts = { "Ruffle", "Beat", "Stretch" }, pace = 1, size = 1, whip = 1.25, light = { 2.8, 0.3 } },
		plume = { kind = "soft", w = 12, z = 0.36, lag = 1.1, wave = { 4.5, 7 }, cyc = 1.3, pace = 1.3, flutter = 4, close = 14, open = 13, twist = 12, most = 30, act = 15 } }, -- Frost Phoenix Wings
	{ kind = "jet", hz = 1.30, half = 16, sink = 18, bob = 0.18, sfx = "WingMetal", pitch = 0.75, stop = { 34, 29 }, fold = 32, back = 4,
		life = { breath = 3.6, deep = 3, wave = 0.08, hold = 2.4, quick = 1.3, loose = 1.3, acts = { "Shake", "Stretch", "Beat" }, pace = 0.9, size = 0.8, whip = 0.7, light = { 2.2, 0.3 } },
		plume = { kind = "panel", w = 28, z = 0.55, lag = 0, wave = { 0, 0 }, cyc = 0, pace = 1, flutter = 0, close = 2, open = 6, twist = 0, most = 18, act = 0, flap = 10 } }, -- Cyber Mecha Wings
	{ kind = "feather", hz = 1.25, half = 33, sink = 25, bob = 0.38, sfx = "WingLeather", pitch = 0.78, stop = { 38, 34 }, fold = 32, rise = 8, top = 14,
		life = { breath = 3.8, deep = 4, wave = 0.3, quick = 0.95, loose = 0.95, flutter = { 0.8, 3.2, 0 }, acts = { "Ruffle", "Stretch", "Shake" }, pace = 1.1, size = 1, whip = 1.1, light = { 4, 0.3 } },
		plume = { kind = "soft", w = 15, z = 0.5, lag = 0.95, wave = { 2.5, 4 }, cyc = 0.9, pace = 1, flutter = 5, close = 16, open = 13, twist = 12, most = 27, act = 14, rustle = { 5, 4.6, 0.6, 9 } } }, -- Void Raven Wings
	{ kind = "feather", hz = 1.20, half = 36, sink = 26, bob = 0.40, sfx = "WingLeather", pitch = 0.95, stop = { 43, 34 }, fold = 32, rise = 4, top = 10, back = 4,
		life = { breath = 4.6, deep = 4.5, wave = 0.35, quick = 0.85, loose = 1.05, acts = { "Stretch", "Beat", "Ruffle" }, pace = 1.35, size = 1.1, whip = 1, light = { 4.6, 0.25 } },
		plume = { kind = "soft", w = 10.5, z = 0.6, lag = 1, wave = { 3, 5 }, cyc = 0.7, pace = 0.7, flutter = 1.5, close = 13, open = 13, twist = 9, most = 26, act = 12 } }, -- Olympian Wings
	{ kind = "crystal", hz = 1.00, half = 24, sink = 20, bob = 0.28, sfx = "WingGlass", pitch = 1.15, stop = { 28, 55 }, fold = 26, back = 4,
		life = { breath = 6, deep = 3, wave = 0.4, scatter = 0.5, quick = 0.75, loose = 1.2, acts = { "Stretch", "Beat", "Shake" }, pace = 1.6, size = 0.7, whip = 0.9, light = { 5, 0.25 } },
		plume = { kind = "plate", w = 10, z = 0.5, lag = 0.35, wave = { 3.2, 4 }, cyc = 1.4, pace = 0.6, flutter = 0, close = 5, open = 4, twist = 0, most = 8, act = 4, part = 0.8 } }, -- Astral Glass Wings
	{ kind = "feather", hz = 1.20, half = 32, sink = 24, bob = 0.32, sfx = "WingCloth", pitch = 0.95, stop = { 34, 24 }, fold = 30, rise = 8, top = 12,
		life = { breath = 4, deep = 3.5, wave = 0.2, quick = 1.1, loose = 1.1, acts = { "Shake", "Stretch", "Beat" }, pace = 1.1, size = 0.9, whip = 0.9, light = { 4, 0.3 } },
		plume = { kind = "blade", w = 24, z = 0.65, lag = 0.4, wave = { 1.2, 1.6 }, cyc = 1, pace = 1.1, flutter = 1.5, close = 2, open = 18, twist = 6, most = 16, act = 9, rustle = { 3, 3.4, 0.5, 9 } } }, -- Sandglass Wings
	{ kind = "feather", hz = 1.15, half = 34, sink = 26, bob = 0.42, sfx = "WingLeather", pitch = 0.72, stop = { 36, 28 }, fold = 28, rise = 6, top = 12, back = 4,
		life = { breath = 5, deep = 4.5, wave = 0.5, quick = 0.8, loose = 0.85, flutter = { 1.4, 2.4, 0.3 }, acts = { "Ruffle", "Stretch", "Beat" }, pace = 1.3, size = 1, whip = 1.2, light = { 5, 0.3 } },
		plume = { kind = "soft", w = 9, z = 0.45, lag = 1, wave = { 4.5, 7 }, cyc = 0.8, pace = 0.75, flutter = 2, close = 14, open = 8, twist = 0, most = 30, act = 13, ruffle = 0.4, rustle = { 3, 5.2, 1.7, 10 } } }, -- World Tree Wings
	{ kind = "feather", hz = 0.95, half = 38, sink = 28, bob = 0.45, sfx = "WingCloth", pitch = 0.72, stop = { 34, 26 }, fold = 30, rise = 6, top = 12,
		life = { breath = 5.4, deep = 5, wave = 0.6, quick = 0.7, loose = 0.8, acts = { "Stretch", "Beat", "Ruffle" }, pace = 1.4, size = 1.1, whip = 1, light = { 5.4, 0.3 } },
		plume = { kind = "soft", w = 8, z = 0.6, lag = 0.85, wave = { 7, 11 }, cyc = 1.2, pace = 0.8, flutter = 0, close = 8, open = 6, twist = 0, most = 32, act = 12, ruffle = 0.4 } }, -- Starsea Wings
	{ kind = "feather", hz = 1.05, half = 36, sink = 28, bob = 0.42, sfx = "WingSoft", pitch = 0.80, stop = { 40, 32 }, fold = 30, rise = 6, top = 10, back = 6,
		life = { breath = 5, deep = 5, wave = 0.35, quick = 0.8, loose = 1, flutter = { 1, 2, 0.2 }, acts = { "Stretch", "Beat", "Ruffle" }, pace = 1.4, size = 1.15, whip = 1.1, light = { 5, 0.35 } },
		plume = { kind = "soft", w = 10, z = 0.4, lag = 1.2, wave = { 4.5, 7.5 }, cyc = 1.1, pace = 0.85, flutter = 3, close = 16, open = 15, twist = 12, most = 34, act = 15 } }, -- First Light Wings
}
local DOWN = 0.38 -- the downstroke's share of one beat
-- the line of flight in the wing's frame: the body leans 55 degrees forward (FlightClient PITCH)
local STROKE = Vector3.new(0, -math.sin(math.rad(55)), math.cos(math.rad(55)))
local SCALE = { 1, 1.122, 1.26, 1.498, 1.682 } -- crystal chimes step through a pentatonic scale
local FAR_VOICES = 3
-- Workshop effect sounds of other players: FX_VOICES shared slots, each free again FX_GAP s after it played, within
-- FX_NEAR studs, so a crowd of effects stays a few quiet sounds a second
local FX_VOICES, FX_GAP, FX_NEAR = 3, 0.8, 60
local APPEAR = { "WingAura", "MythicPlumage" } -- effects that sound as they come on (a switch, an unlock)

type Joint = { m: Motor6D, cf: CFrame, at: Vector3, side: number, layer: string, seg: string, seed: number, f: number, vf: number, s: number, vs: number, k: number, vk: number }
type Spin = { m: Motor6D, speed: number }
type Feather = { bones: { Bone }, x: Vector3, z: Vector3, along: number, order: number, w: number, seed: number, floats: boolean, lim: { number },
	b: number, vb: number, s: number, vs: number, o: number, vo: number, e: number, ve: number }
type Plume = { part: BasePart, side: number, outer: boolean, slat: number, j: Joint?, up: Joint?, now: CFrame, was: CFrame?, fs: { Feather } }
type Rig = { fold: any, joints: { Joint }, spins: { Spin }, body: any, thrust: { ParticleEmitter }, thrustOn: boolean, thrustRate: number, sputter: number?, tips: { Instance }, tipsOn: boolean, glows: { Trail }, boosted: boolean,
	-- Wing Workshop: the trail colour, the shown effects (key, next re-read, cleanup) and the last flap / training flap /
	-- FlightRings seen
	trail: Color3, fxKey: string?, fxAt: number, fxOff: (() -> ())?, flapAt: number, trainAt: number?, flewAt: number, rings: number,
	-- the lit parts (their colour from full to darkest, where on the wing, the shade they have) and when they are next looked at
	lights: { { p: BasePart, shades: { Color3 }, at: number, i: number } }, litAt: number,
	-- the feathers, how much they move (0 .. 1), whether any bone is off its rest, the time not yet played, and what drives them (blow)
	plumes: { Plume }, live: number, loose: boolean, wait: number, shutL: number?, shutR: number?, was: Vector3?, cutAt: number?, G: any }
local function newBeat(plr: Player): any
	return { phase = (plr.UserId % 7) / 7, w = 0, a = 1, low = 0, beats = 0, glide = 0, mode = "", at = 0, ruffleAt = 0, n = 0, f = 0, amp = 0, speed = 0, climb = 0,
		ruffle = 0, snapAt = -10, worn = nil, show = false, proudAt = -10,
		-- the hub's (stepHub)
		hub = 0, go = 0, half = 0, up = 0, proud = 0, air = 0, legs = 0, lag = 0, vlag = 0, yaw = 0, arms = 0, stand = 0, pose = { 0, 0, 0, 0 },
		fall = 0, leapt = true, running = false, slow = 0, momentAt = { -10, -10, -10, -10 }, how = { 0, 0, 0, 0 },
		full = 0, act = nil, last = 0, lead = 1, actFrom = 0, actEnd = 0, actAt = 0, twitchAt = 0, jolt = 0, -- (stepActs)
		near = CFrame.identity, calm = CFrame.identity, hang = CFrame.identity, off = CFrame.identity }
end
local beats: { [Player]: any } = setmetatable({}, { __mode = "k" }) :: any -- survives a wing re-equip
local farAt: { number } = table.create(FAR_VOICES, 0)
local fxAt: { number } = table.create(FX_VOICES, 0)

local SHADES, LIT_HZ = 16, 12 -- steps between a lit part's full colour and its darkest, and how often a second it takes one
local TIP_DEFAULT = Color3.fromRGB(255, 226, 150) -- T1 has no glow parts: warm white-gold

local State: any = nil
local rigs: { [Model]: Rig } = {}
local changedAt = 0
local lastState = "Hub"
local nextPrune = 0
local lastS, lastOy, speed, climb = 0, 0, 0, 0
local burstPending = false
local cameHome = false -- back from a flight: the proud spread waits until the hub has the wings again
local ringPending = false -- the own Star Ring pickup, for the Workshop's Halo Wake

-- THE FEATHERS (2026-12-25, the owner: "Increase how animated our wings look and its quality"). tools/art/wing_bones.py gives every
-- feather, shard, blade, pane and rib of a wing a chain of 1 to 4 bones; tools/voxel_wings_swap.py puts them into their piece and
-- writes the piece's attribute "Feathers": a row a feather from the front edge to the rear, "links,along,floats,lift lo,hi,spread
-- lo,hi,free lo,hi,follow" (along: its tip's place from the shoulder 0 to the wing's tip 1; lift and spread: the degrees it may stand off
-- the feather before it, free: off what stands still, before they cut into each other; follow: how much of that one's lift keeps the
-- two as high where they lie on each other). A piece without it stays one plate.
-- They move on top of the joints (blow): each hangs on its arm by a spring in moving air, so the tips bend up on the way down, open
-- like slats on the way up and whip through at the ends; a wave runs from the shoulder to the tip, the rear edge flutters with the
-- speed, they fold over each other and spread one after the other, and a ruffle goes through them feather by feather. Only the own
-- wings and those of FULL_OTHERS players (30 times a second).
-- Near the middle, with the wings straight up, they lift less, so the two sides stay clear of each other.
-- A bone's Y runs to its tip, X lies in the wing, Z stands on it: a turn by + round X lifts on both sides, round Y and Z it turns
-- the front edge up and the tip to the front on the right side, on the left the other way.
local function plumesOf(wings: Model): { Plume }
	local out: { Plume } = {}
	for _, d in wings:GetDescendants() do
		local rows = if d:IsA("BasePart") then d:GetAttribute("Feathers") else nil
		local still = if rows then d:FindFirstChild(d.Name .. "_0_1") else nil
		if type(rows) == "string" and still and still:IsA("Bone") then
			local list = string.split(rows, ";")
			local pl: Plume = { part = d :: BasePart, side = d:GetAttribute("Side") :: number, outer = d:GetAttribute("Seg") == "Outer", slat = 1, now = CFrame.identity, fs = {} }
			local over = 0
			for i, row in list do
				local n = {}
				for _, v in string.split(row, ",") do
					table.insert(n, tonumber(v) or 0)
				end
				local bones: { Bone }, b = {}, still
				for c = 1, n[1] do
					b = (b :: any):FindFirstChild(d.Name .. "_" .. i .. "_" .. c)
					if b then
						table.insert(bones, b :: Bone)
					end
				end
				if #bones == n[1] and n[1] > 0 then
					over += if i > 1 then n[4] + n[5] else 0
					local rest = still.CFrame * bones[1].CFrame
					table.insert(pl.fs, { bones = bones, x = rest.RightVector, z = -rest.LookVector, along = n[2], order = if #list > 1 then (i - 1) / (#list - 1) else 0.5,
						w = 1.15 - 0.35 * n[2], seed = (i * 0.618) % 1, floats = n[3] == 1, lim = { n[4], n[5], n[6], n[7], n[8], n[9], n[10] },
						b = 0, vb = 0, s = 0, vs = 0, o = 0, vo = 0, e = 0, ve = 0 })
				end
			end
			pl.slat = if over < 0 then -1 else 1 -- which way they open like slats: where each lies under the one before it, front edge down
			table.insert(out, pl)
		end
	end
	return out
end
-- what drives the feathers of one pair (blow): fan -1 folded .. 1 spread, splay: more of it on one side { left, right }, fly 0 standing
-- .. 1 flying, wind 0 .. 1, phase: the wave's own clock in turns, act, x and much: the small act under way, its second and how much of it
local function newWind(): any
	return { fan = 0, splay = { 0, 0 }, fly = 0, wind = 0, phase = 0, act = "", x = 0, much = 0, lead = 1, bank = 0, climb = 0, kick = 0, idle = 0 }
end

local function rigOf(wings: Model, tier: number?, own: boolean?): Rig
	local rig = rigs[wings]
	if rig then
		return rig
	end
	rig = { fold = WingRig.Of(wings), joints = {}, spins = {}, body = BodyPose.Bind(wings.Parent), thrust = {}, thrustOn = false, thrustRate = 0, tips = {}, tipsOn = false, glows = {}, boosted = false,
		trail = TIP_DEFAULT, fxAt = 0, flapAt = 0, flewAt = -10, rings = math.huge, lights = {}, litAt = 0, plumes = plumesOf(wings), live = 0, loose = false, wait = 0, G = newWind(),
		trainAt = State and State.TrainFlapAt } -- a flap from before a re-attach bursts no second time
	local def = WingsConfig.Get and WingsConfig.Get(tier or 1) or nil
	local trailColor = if type(def) == "table" and def.Colors then def.Colors.Trail else nil
	-- the tier's glow colour for the tip trails
	local tipColor = TIP_DEFAULT
	for _, d in wings:GetDescendants() do
		if d:IsA("BasePart") and d:GetAttribute("Kind") == "glow" and not string.find(d.Name, "Glass") then -- a pane is white, its colours are painted on
			tipColor = d:GetAttribute("GlowColor") or d.Color
			break
		end
	end
	rig.trail = trailColor or tipColor
	for _, d in wings:GetDescendants() do
		if d:IsA("Motor6D") and d.Name == "Seg" and d.Part1 and d.Part1:GetAttribute("Seg") == "Outer" and (d.Part1:GetAttribute("Layer") or "Top") == "Top"
			and not d.Part1:FindFirstChild("TipTrail") then
			-- the model's own Tip, else the point opposite the wrist joint across the Outer part's centre (C1 = the wrist in the part's space)
			local part = d.Part1 :: BasePart
			local at = part:GetAttribute("Tip") -- a share of its size: Wing Size grows the wings
			local tip = if at then at * part.Size else -d.C1.Position * 0.9
			local across = if math.abs(tip.Unit.Y) < 0.9 then tip.Unit:Cross(Vector3.yAxis).Unit else Vector3.xAxis
			local host: Instance, far = part, 0 -- the last bone of the feather that reaches furthest, so what streams off the tip stays on it
			for _, pl in rig.plumes do
				for _, f in if pl.part == part then pl.fs else {} do
					if f.along > far then
						host, far = f.bones[#f.bones], f.along
					end
				end
			end
			local function hang(a: Attachment, at: Vector3)
				if rig.fold then
					a.Parent, a.Position = WingRig.Hang(part, at)
					return
				end
				a.Position = at
				a.Parent = host
				if host ~= part then
					a.WorldPosition = part.CFrame * at
				end
			end
			local a0 = Instance.new("Attachment")
			a0.Name = "TipTrailA"
			hang(a0, tip + across * 0.45)
			local a1 = Instance.new("Attachment")
			a1.Name = "TipTrailB"
			hang(a1, tip - across * 0.45)
			local tr = Instance.new("Trail")
			tr.Name = "TipTrail"
			tr.Attachment0, tr.Attachment1 = a0, a1
			tr.Color = ColorSequence.new(tipColor:Lerp(Color3.new(1, 1, 1), 0.55), tipColor)
			tr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(0.6, 0.6), NumberSequenceKeypoint.new(1, 1) })
			tr.WidthScale = NumberSequence.new(1, 0.15)
			tr.Lifetime = 0.22 -- 13 studs of ribbon at the slowest flight speed; MaxLength caps the fast ones
			tr.MinLength = 0.2
			tr.MaxLength = 16 -- the chase camera sits 21 studs back: a longer ribbon swept across the whole screen at tier 6 speed
			tr.LightEmission = 0.8
			tr.LightInfluence = 0
			tr.FaceCamera = true
			if T.trail then -- Day 8: the soft strip fades along its length itself, so the alpha ramp runs lighter
				tr.Texture = T.trail
				tr.TextureMode = Enum.TextureMode.Stretch
				tr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.6, 0.4), NumberSequenceKeypoint.new(1, 1) })
				tr.WidthScale = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.3), NumberSequenceKeypoint.new(1, 0.4) })
			end
			tr.Enabled = false
			tr.Parent = part
			local e = Instance.new("ParticleEmitter")
			e.Name = "TipSpark"
			e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
			e.Color = ColorSequence.new(Color3.new(1, 1, 1), tipColor)
			e.LightEmission = 1
			e.LightInfluence = 0
			e.Rate = 24
			e.Lifetime = NumberRange.new(0.4, 0.8)
			e.Speed = NumberRange.new(0.5, 2)
			e.SpreadAngle = Vector2.new(180, 180)
			e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 0) })
			e.Transparency = NumberSequence.new(0.1, 1)
			e.Rotation = NumberRange.new(0, 360)
			if T.twinkle then -- Day 8: a looping four-point twinkle instead of the default sparkle
				e.Texture = T.twinkle
				e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
				e.FlipbookMode = Enum.ParticleFlipbookMode.Loop
				e.FlipbookFramerate = NumberRange.new(16, 24)
				e.FlipbookStartRandom = true
				e.Rate = 18
				e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.25, 0.9, 0.3), NumberSequenceKeypoint.new(1, 0) })
			end
			e.Enabled = false
			e.Parent = a0
			table.insert(rig.tips, tr)
			table.insert(rig.tips, e)
			-- Day 12 (V4): the own wings also draw a wider, longer afterglow in the tier's trail colour
			if own and T.trail then
				local g0 = Instance.new("Attachment")
				g0.Name = "TipGlowA"
				hang(g0, tip + across * 0.8)
				local g1 = Instance.new("Attachment")
				g1.Name = "TipGlowB"
				hang(g1, tip - across * 0.8)
				local gl = Instance.new("Trail")
				gl.Name = "TipGlow"
				gl.Attachment0, gl.Attachment1 = g0, g1
				local gc = trailColor or tipColor
				gl.Color = ColorSequence.new(gc:Lerp(Color3.new(1, 1, 1), 0.35), gc)
				gl.Texture = T.trail
				gl.TextureMode = Enum.TextureMode.Stretch
				gl.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(0.5, 0.7), NumberSequenceKeypoint.new(1, 1) })
				gl.WidthScale = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0.3) })
				gl.Lifetime = 0.45
				gl.MinLength = 0.2
				gl.MaxLength = 16 -- as TipTrail: at 30 it swept past the lens as a wide see-through veil
				gl.LightEmission = 1
				gl.LightInfluence = 0
				gl.FaceCamera = true
				gl.Enabled = false
				gl.Parent = part
				table.insert(rig.tips, gl)
				table.insert(rig.glows, gl)
			end
			local ts = tierSpec(tier or 1, trailColor or tipColor)
			if ts then
				local te = FXKit.emitter(a1, ts)
				te.Enabled = false
				table.insert(rig.tips, te)
			elseif T.feather then -- Day 8: a few feathers shed off the tip, tumbling away behind the flyer
				local fe = FXKit.emitter(a1, {
					tex = T.feather,
					rate = 3,
					life = NumberRange.new(0.8, 1.3),
					size = FXKit.seq({ 0.7, 0.6, 0.3 }, 0.3),
					alpha = FXKit.seqT({ 0, 1, 0.15, 0.15, 0.7, 0.3, 1, 1 }),
					color = ColorSequence.new(Color3.new(1, 1, 1), tipColor),
					speed = NumberRange.new(1, 3),
					accel = Vector3.new(0, -6, 0),
					drag = 1.2,
					spin = NumberRange.new(-180, 180),
					light = 0.4,
					influence = 0.4,
					name = "TipFeather",
				})
				table.insert(rig.tips, fe)
			end
		end
	end
	for _, d in wings:GetDescendants() do
		if d:IsA("Motor6D") and (d.Name == "Seg" or d.Name == "Flap") and not rig.fold then
			local p = d.Part1
			local layer = if p then p:GetAttribute("Layer") else nil
			local side = if p and typeof(p:GetAttribute("Side")) == "number" then p:GetAttribute("Side") :: number
				else (if d.C0.Position.X >= 0 then 1 else -1)
			local seg = if p and p:GetAttribute("Seg") == "Outer" then "Outer" else "Inner"
			table.insert(rig.joints, { m = d, at = ON_BACK + d.C0.Position, side = side, layer = if type(layer) == "string" and LAYERS[layer] then layer else "Top", seg = seg, cf = CFrame.identity, seed = (#rig.joints * 0.618) % 1 * 2 - 1, f = 0, vf = 0, s = 0, vs = 0, k = 0, vk = 0 })
		elseif d:IsA("Motor6D") and d.Name == "Spin" then
			local p = d.Part1
			local speedAttr = if p and typeof(p:GetAttribute("Spin")) == "number" then p:GetAttribute("Spin") :: number else 1
			table.insert(rig.spins, { m = d, speed = speedAttr })
		elseif d:IsA("ParticleEmitter") and d.Name == "Thrust" then
			d.Enabled = false
			table.insert(rig.thrust, d)
		end
	end
	for _, pl in rig.plumes do
		for _, j in rig.joints do
			if j.m.Part1 == pl.part then
				pl.j = j
			elseif pl.outer and j.m.Part1 == (pl.part:GetAttribute("JointParent") and wings:FindFirstChild(pl.part:GetAttribute("JointParent") :: string)) then
				pl.up = j
			end
		end
	end
	local light = STYLE[tier or 1].life.light
	for _, d in if light then wings:GetDescendants() else {} do
		if light and d:IsA("BasePart") and d:GetAttribute("Kind") == "glow" and not string.find(d.Name, "Glass") then
			local c = d:GetAttribute("GlowColor") or d.Color -- a film's copy of these wings may be made while they are darker
			d:SetAttribute("GlowColor", c)
			local shades = table.create(SHADES)
			for i = 1, SHADES do
				local k = 1 - light[2] * (i - 1) / (SHADES - 1)
				shades[i] = Color3.new(c.R * k, c.G * k, c.B * k)
			end
			local on = tostring(d:GetAttribute("JointParent"))
			table.insert(rig.lights, { p = d, shades = shades, at = (if string.find(on, "Inner") then 0 else 0.3) + (if string.find(on, "Bottom") then 0.15 else 0), i = 1 })
		end
	end
	rigs[wings] = rig
	return rig
end

local function wave(t: number, period: number): number
	return math.sin(t * math.pi * 2 / period)
end

local function ease(u: number): number
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end

local function hump(x: number, a: number, b: number): number -- 0 .. 1 .. 0 from a to b, soft at both ends
	return if x <= a or x >= b then 0 else math.sin(math.pi * (x - a) / (b - a)) ^ 2
end

local function toward(x: number, goal: number, tau: number, dt: number): number
	return goal + (x - goal) * math.exp(-dt / tau)
end

-- the small acts: degrees of flap and sweep on top of the rest at the act's own second x, 0 at both ends. lead = the wing that
-- begins; the other one comes later, does less or the opposite, so the two are never a mirror
local ACTS: { [string]: { name: string, secs: number, move: (number, boolean, boolean) -> (number, number) } } = {
	Ruffle = { name = "Ruffle", secs = 1.35, move = function(x, lead, outer)
		local a = if lead then hump(x, 0, 1.2) else 0.6 * hump(x, 0.12, 1.35)
		return (if outer then 8 else 6) * a * wave(if lead then x else x - 0.12, 0.25), 4 * a
	end },
	Stretch = { name = "Stretch", secs = 2.6, move = function(x, lead, outer) -- one wing out to its tip, a quiver at the far end, and folded again
		local u = ease(x / 0.8) * (1 - ease((x - 1.5) / 1.1))
		if not lead then
			return if outer then 0 else -3 * u, 4 * u
		elseif outer then
			return 13 * u + 1.2 * u * wave(x, 0.17), -6 * u
		end
		return 14 * u, -20 * u
	end },
	Shake = { name = "Shake", secs = 1.3, move = function(x, lead, outer) -- one up, one down, through both
		local y = if lead then x else x - 0.12
		local a = hump(y, 0, 1.15)
		return (if outer then 10 else 7) * a * wave(y, 0.3) * (if lead then 1 else -1), 3 * a
	end },
	Beat = { name = "Beat", secs = 1.3, move = function(x, lead, outer) -- half a beat: lifted, pushed down, back
		local y, k = if lead then x else x - 0.07, if lead then 1 else 0.8
		if outer then
			return k * (9 * hump(y, 0.3, 0.7) - 6 * hump(y, 0, 0.5) - 7 * hump(y, 0.5, 1.2)), 0
		end
		return k * (11 * hump(y, 0, 0.55) - 15 * hump(y, 0.3, 0.9)), -5 * k * hump(y, 0, 0.6)
	end },
}

-- one hard downstroke. Day 22 (the owner: "there is some overlap"): it goes down and forward, the upper pair in front of the
-- lower one; the arms halt where a wing would go through another, the outer wings swing on and the springs pull harder, so
-- the tips come down as fast as they did
local function slam(amp: number, st: Style, low: boolean): (number, number, number, number, number)
	local over = math.max(0, 45 * amp - st.stop[if low then 2 else 1])
	return over - 45 * amp, if low then math.min(20 * amp, 14) else -6, math.max(14 * amp - over, -12), 12, math.min(1 + over / 42, 1.9)
end

-- targets in degrees: Inner (flap, sweep) and Outer relative to its Inner (flap, sweep), and in a hard downstroke how much
-- stiffer the springs are; low = the Bottom pair, t = this layer's clock,
-- since = seconds since the local state changed, bank = -1..1 (fly: right side down = +1; idle / hop: the turn rate, turning
-- left = +1), side = -1 left / +1 right. The hub's are in ground()
local function target(mode: string, t: number, since: number, side: number, bank: number, st: Style, low: boolean, B: any): (number, number, number, number, number?)
	local climb = B.climb
	if mode == "charge" then
		local pow = if State then math.clamp(tonumber(State.LaunchPower) or 1, 0.1, 1.6) else 1 -- over 1 as the launch bar's marker nears the top (FlightClient)
		local u = (pow - 0.1) / 0.9
		local tremble = 3 * u * math.sin(t * math.pi * 2 * 14)
		return 15 + tremble, -10, 4 + tremble * 0.7, 8
	elseif mode == "launch" then
		if since < 0.08 then
			return 18, -12, 6, 10 -- compress: lifted high before the slam
		elseif since < 0.25 then
			return slam(1, st, low) -- the downstroke; the Outer is told to trail, its spring whips it through
		end
		return 10, 25, -8, 10
	elseif mode == "fly" then -- only the posture: the beat comes on top (beatOf)
		-- in a turn the inner wing tucks in and the outer one opens (2026-12-25)
		local tuck = side * bank
		local shut, open = math.max(0, tuck), math.max(0, -tuck)
		local s = 22 + math.max(0, -climb) * 15 - math.max(0, climb) * 8
		if st.kind == "jet" then -- ailerons: the two tips tilt opposite ways in a turn
			return 8 - tuck * 14, 14 + 18 * math.max(0, -climb) - 10 * math.max(0, climb) + 8 * shut - 6 * open, -10 * tuck, 4 + 10 * shut
		elseif st.kind == "crystal" then
			return 4 - tuck * 10, 20 + 4 * shut - 8 * open, 2, 4 + 10 * shut - 4 * open
		end
		return 8 - tuck * 12 + climb * 6, math.max(s + 6 * shut - 10 * open, 12 + (st.back or 0)), 4 - 4 * shut + 3 * open, 6 + 12 * shut - 6 * open
	elseif mode == "flare" then
		return 22, -25, 10, -6 -- the wide-open gasp
	elseif mode == "freefall" and since > 1.6 then -- on the back: the air blows the wings up round the body
		return 14 + 6 * wave(t, 0.2), -18 + 6 * side, 16 + 14 * wave(t + 0.05, 0.17), -10 -- further up the two sides meet
	elseif mode == "freefall" and since > 0.6 then -- trying to flap (the beat comes on top)
		return -14, 20 + 6 * (since - 0.6), 12, 10
	elseif mode == "lie" then
		return 0, 8, -4, 0
	elseif mode == "freefall" then
		-- inner wings fold back unevenly (left and right differ), the outer tips flutter in the buffet
		return 6 + 5 * wave(t, 0.22), 32 + 8 * side, 14 * wave(t + 0.05, 0.17) + 6 * wave(t, 0.11), 10
	elseif mode == "ride" then
		return -6 + 3 * wave(t, 1.6), 50, 6 + 2 * wave(t - 0.2, 1.6), 22
	elseif mode == "hover" then
		return 4 + 8 * wave(t, 1.1), 0, 4 * wave(t - 0.15, 1.1), 2
	elseif mode == "train" then -- Day 14, Flap Training: each flap is a hard downstroke, then open for the next
		local amp = if State then tonumber(State.TrainAmp) or 1 else 1
		if since < 0.18 then
			return slam(amp, st, low)
		elseif since < 0.4 then
			return 10, 25 * math.min(amp, 1), -8, 10 -- further back the tips of the two sides cross
		end
		return 20 + 4 * wave(t, 0.35), -8, 10, 4
	elseif mode == "hop" then -- a hub jump: the wings lift and open as if to catch the air
		return 20 + 4 * wave(t, 0.35), math.max(-8 + 10 * bank * side, -11), 10, 4 -- further forward they cut into the arms
	elseif mode == "idle" then
		return 4 * wave(t, 2.5), 10 * bank * side, 2 * wave(t - 0.25, 2.5), 4 * bank * side
	end
	return 0, 0, 0, 0
end

-- the hub: a joint's target in degrees (flap, sweep). t: the player's own clock for the breath; bank: how far a turn has left the
-- wings behind; late: how much later than the shoulder of the upper pair this joint is (seconds)
local function ground(B: any, st: Style, j: Joint, outer: boolean, late: number, t: number, now: number, bank: number): (number, number)
	local life, share, stands = st.life, math.min(B.go / RUN, 1), 1 - B.air
	local breath = wave(t - late + (life.scatter or 0) * j.seed, life.breath)
	if life.hold then
		breath = math.clamp(life.hold * breath, -1, 1)
	end
	breath *= life.deep * (1 - 0.7 * share) * stands
	local swing, drag = SWING * B.legs * stands, j.side * bank
	local f, s
	if outer then -- in a turn the wing on the outside stays behind, the more the slower he goes
		f, s = B.pose[3] + 0.6 * breath + swing, B.pose[4] + (if drag > 0 then 18 - 9 * share else 9) * drag
	else
		f, s = math.min(B.pose[1], (st.rise or 90) - SWING * stands) + breath + swing, B.pose[2] + (st.back or 0) - 0.35 * breath
	end
	for i, e in MOMENTS do
		local x = now - B.momentAt[i] - 0.05 * ((if outer then 1 else 0) + LATE[j.layer])
		if x > 0 and x < 4 * e.fade then
			local k = B.how[i] * wave(x, e.turn) * math.exp(-x / e.fade)
			f += k * e.by[if outer then 3 else 1]
			s += k * e.by[if outer then 4 else 2]
		end
	end
	return f, s
end

-- and what comes on top of its springs: the act under way and the flutter
local function unrest(B: any, life: Life, j: Joint, outer: boolean, late: number, now: number): (number, number)
	local w, f, s = B.full * B.stand, 0, 0
	if w < 0.001 then
		return 0, 0
	end
	local act = B.act
	if act then
		local x = (now - B.actFrom - 0.35 * late) / life.pace
		if x > 0 and x < act.secs then
			f, s = act.move(x, j.side == B.lead, outer)
			f *= life.size
			s *= life.size
		end
	end
	local fl = life.flutter
	if fl then
		local t = now + j.seed
		local gust = fl[3] + (1 - fl[3]) * hump(t % 4.8, 0, 4.8)
		f += fl[1] * gust * (if outer then 1 else 0.35) * (0.7 * math.sin(2 * math.pi * fl[2] * t) + 0.3 * math.sin(10 * fl[2] * t))
	end
	return f * w, s * w
end

-- one feather beat over a cycle 0..1: +1 at the top, a fast push down to -1, a slower way back up
local function beat(ph: number): number
	if ph < DOWN then
		return math.cos(math.pi * ph / DOWN)
	end
	return -math.cos(math.pi * (ph - DOWN) / (1 - DOWN))
end
local function upBump(ph: number): number -- one hump over the way up, 0 on the way down
	return if ph < DOWN then 0 else math.sin(math.pi * (ph - DOWN) / (1 - DOWN))
end
local function lift(ph: number): number -- crystal: a quick lift, a slow settle
	return if ph < 0.35 then ease(ph / 0.35) else 1 - ease((ph - 0.35) / 0.65)
end

-- the beat of one joint in degrees: flap round the line of flight, sweep back, twist (+ = leading edge up). The hands come later
-- than the arms and lash after them (whip); on the way up the lower pair stays down, so the layers fan apart, and closes up on the
-- way down
local function beatOf(st: Style, B: any, j: Joint, lag: number, outer: boolean, now: number): (number, number, number)
	local w, a = B.w, B.a
	local whip = if j.layer == "Bottom" then math.min(st.life.whip, 1) else st.life.whip -- (lower down the two sides are near each other)
	local fan = if j.layer == "Top" then 3 elseif j.layer == "Bottom" then -7 else -3
	if B.mode == "freefall" then -- frantic and fading
		return if outer then 0 else 30 * beat((B.phase - lag) % 1) * w - st.sink * B.low, 0, 0
	elseif st.kind == "jet" then
		local kick = if B.phase < 0.05 then ease(B.phase / 0.05) else math.max(0, 1 - (B.phase - 0.05) / 0.13)
		local buzz = 0.6 * math.sin(now * math.pi * 24)
		local f = beat(B.phase)
		if outer then
			return 0.55 * whip * st.half * beat((B.phase - 0.14) % 1) * w, 0, 0
		end
		return (st.half * f + buzz + 0.7 * fan * math.max(0, f)) * w - st.sink * B.low, 12 * kick * w, 0
	elseif st.kind == "crystal" then
		local ph = (B.phase - lag * 1.7 - (if outer then 0.24 else 0) + 0.06 * (st.life.scatter or 0) * j.seed) % 1
		local l = lift(ph)
		local f = st.half * (2 * l - 1) + 1.2 * math.sin(now * math.pi * 6 + lag * 40)
		-- the fan opens round the middle of the beat: these thick layers have the least room between them at the top
		return if outer then 0.75 * whip * f * w else (f + fan * (l - 0.5)) * w - st.sink * B.low, -6 * l * w, 0
	end
	local ph = (B.phase - lag * st.hz) % 1
	local half = st.half
	local twist = (if ph < DOWN then -8 * math.sin(math.pi * ph / DOWN) else 12 * upBump(ph)) * a * w
	if outer then
		local phO = (ph - 0.16) % 1
		local h = beat(phO) -- the lash goes up: further down the upper hands reach into the lower wings
		return ((if h > 0 then 0.7 * whip else 0.55) * half * h - 22 * upBump(phO)) * a * w, 18 * upBump((ph - 0.1) % 1) * w, twist * 0.5
	end
	return (half * beat(ph) + fan * upBump(ph)) * a * w - st.sink * B.low, 10 * upBump(ph) * w, twist
end

-- the wing sound of one beat: 2D for the local player, 3D on another player's wings (3 at once at most)
local function beatSound(plr: Player, me: boolean, st: Style, B: any, e: number, root: BasePart, camPos: Vector3, now: number)
	local def = State and State.PlaySfx and Audio.Sounds[st.sfx]
	if not def then
		return
	end
	local pitch = st.pitch * (0.94 + 0.12 * e) * (0.97 + 0.06 * math.random())
	if st.sfx == "WingGlass" then
		B.n += 1
		pitch = st.pitch * SCALE[B.n % #SCALE + 1]
	end
	local vol = def.Volume * (0.75 + 0.35 * math.min(e, 1))
	if me then
		State.PlaySfx(st.sfx, { Pitch = pitch, Volume = vol })
	elseif (root.Position - camPos).Magnitude < 90 then
		for i, t in farAt do
			if now - t > 0.45 then
				farAt[i] = now
				State.PlaySfx(st.sfx, { Pitch = pitch, Volume = vol * 0.8, At = root })
				break
			end
		end
	end
end

-- a Workshop effect's moment (AudioConfig "Fx" .. id), only while B.fx (the player's shown effects) has it: 2D for the
-- local player, 3D on another player's wings through the FX_VOICES shared slots
local function fxSound(B: any, id: string, me: boolean, root: BasePart, camPos: Vector3, now: number)
	local key = "Fx" .. id
	local def = Audio.Sounds[key]
	if not (def and State and State.PlaySfx and B.fx and table.find(B.fx, id)) then
		return
	end
	if me then
		State.PlaySfx(key)
	elseif (root.Position - camPos).Magnitude < FX_NEAR then
		for i, t in fxAt do
			if now - t > FX_GAP then
				fxAt[i] = now
				State.PlaySfx(key, { Volume = def.Volume * 0.6, At = root })
				break
			end
		end
	end
end

-- one frame of a player's beat clock: rate, glides, weight, sound. flySince = seconds in the air
local function stepBeat(plr: Player, me: boolean, st: Style, B: any, mode: string, dt: number, now: number, root: BasePart, camPos: Vector3, fold: boolean)
	if B.mode ~= mode then
		B.mode, B.at = mode, now
		if mode == "fly" then
			B.beats, B.glide = 0, 0
		end
	end
	if fold then -- its beat has a clock of its own (stepFold)
		return
	end
	local age = now - B.at
	local want = 0
	if mode == "fly" then
		local k = math.clamp(B.speed / 250, 0, 1)
		local climb = B.climb
		local e = if age < 1.2 then 1.2 else math.clamp(0.45 + 0.35 * k + 0.5 * math.max(0, climb) - 0.35 * math.max(0, -climb), 0.2, 1.2)
		B.a = toward(B.a, 0.7 + 0.3 * e, 0.15, dt)
		if B.glide > 0 then
			B.glide = if climb > 0.2 then 0 else B.glide - dt
			if B.glide <= 0 and B.w == 0 then -- (a climb may end it before the last beat has died down: that one goes on)
				B.phase = 0.62 -- comes back on the way up, so the next thing seen is a full push
			end
		else
			want = 1
			local ph = B.phase + st.hz * (0.8 + 0.4 * e) * dt
			if ph >= 1 then
				B.beats += 1
				if st.kind == "feather" and B.beats > 4 and climb <= 0.2 and k >= 0.25 and age > 1.2 then
					B.beats, B.glide, want = 0, 0.7 + 0.9 * k, 0
				elseif B.w > 0.5 then
					beatSound(plr, me, st, B, e, root, camPos, now)
				end
			end
			B.phase = ph % 1
		end
		B.amp = st.bob * B.a
	elseif mode == "freefall" and age > 0.6 and age < 1.6 then
		want = 1 - 0.7 * (age - 0.6)
		B.phase = (B.phase + 3 * dt) % 1
	end
	B.w = if want > B.w then math.min(want, B.w + dt / 0.15) else math.max(want, B.w - dt / 0.18)
	B.low += ((if mode == "fly" then 1 else 0) - B.low) * (1 - math.exp(-9 * dt)) -- the beat's lower centre, also held in a glide
	B.f = beat((B.phase - 0.04) % 1)
	-- a ruffle: on standing up after the fall, and now and then when a film has him standing about
	if mode == "shake" and age < 0.45 then
		B.ruffle = 18 * math.sin(age * math.pi * 10) * (1 - age / 0.45)
	elseif mode == "idle" then
		if now > B.ruffleAt + 0.4 then
			B.ruffleAt = now + 6 + 4 * math.random()
		end
		B.ruffle = if now > B.ruffleAt then 14 * math.sin((now - B.ruffleAt) * math.pi * 10) else 0
	else
		B.ruffle = toward(B.ruffle, 0, 0.05, dt)
	end
end

-- a wing tier's family ("feather", "jet" or "crystal"): what its Workshop effects shed (WorkshopBeat's stand uses it)
function M.Family(tier: number): string
	return (STYLE[tier] or STYLE[1]).kind
end

-- f (+1 wings up .. -1 down), its weight and the body's travel in studs: for the body pose
function M.BeatOf(plr: Player): (number, number, number)
	local B = beats[plr]
	if not B or B.mode ~= "fly" then
		return 0, 0, 0
	end
	return B.f, B.w, B.amp
end

local function offGround(char: Model): boolean
	local hum = char:FindFirstChildOfClass("Humanoid")
	local hs = hum and hum:GetState()
	return hs == Enum.HumanoidStateType.Jumping or hs == Enum.HumanoidStateType.Freefall
end

local function localMode(char: Model, now: number): string
	if State and State.CineWings then -- Day 12: a Cinematics scene holds the wings in a mode
		return State.CineWings
	end
	local fs = State and State.FlightState or "Hub"
	if fs == "Aiming" or fs == "Timing" or fs == "Launching" then
		return "charge"
	elseif fs == "Flying" then
		return if lastState == "Launching" and now - changedAt < 0.25 then "launch" else "fly"
	elseif fs == "Diving" then
		return if now - changedAt < 0.2 then "flare" else "freefall"
	elseif fs == "Revealing" then
		if State.WakePose then
			return State.WakePose
		end
		return if State.FallHover == true then "hover" elseif State.FallCaught == true then "ride" else "freefall"
	end
	if State and (State.CineBusy or State.BodyPosed) then -- a film has the body
		return if offGround(char) then "hop" else "idle"
	end
	return "hub"
end

-- another player's: his state as the server tells it (ActiveState, as Flight/BodyMotion), not his speed: Paper Wings fly at 60 studs a second and were
-- taken for a runner's
local function otherMode(plr: Player, char: Model): string
	local st = plr:GetAttribute("ActiveState")
	if st == "Flying" then
		return "fly"
	elseif st == "Landing" then
		local hrp = char:FindFirstChild("HumanoidRootPart")
		return if hrp and hrp:IsA("BasePart") and hrp.AssemblyLinearVelocity.Y < -15 then "freefall" else "hub"
	end
	return "hub"
end

-- how far each of his wings has to be shut (left, right; 0 .. 1) so as not to reach into a pet of a film that stands beside him: the widest pairs went
-- almost a stud into it (the owner, 2027-01-01: "the character clips into some of the pets after reveal")
local reveals: Instance? = nil
local function crowded(wings: Model, root: BasePart): (number, number)
	if not (reveals and reveals.Parent) then
		local all = workspace:FindFirstChild("PetVisuals")
		reveals = all and all:FindFirstChild("Reveal")
	end
	local span = if reveals and #reveals:GetChildren() > 0 then WingRig.Span(wings) else nil
	if not (span and reveals) then
		return 0, 0
	end
	local half, free = span.Wide / 2, { 1, 1 }
	for _, pet in reveals:GetChildren() do
		for _, p in pet:GetDescendants() do
			if p:IsA("BasePart") and p.Transparency < 0.9 and (p.Position - root.Position).Magnitude < half + p.Size.Magnitude / 2 then
				local box = p.Size / 2 + Vector3.one * 0.9
				for side = 1, 2 do
					for u = 0.2, 1.01, 0.2 do
						local q = p.CFrame:PointToObjectSpace(root.CFrame * Vector3.new((if side == 1 then -half else half) * u, 0.8, 0.7 + 0.15 * half * u))
						if math.abs(q.X) < box.X and math.abs(q.Y) < box.Y and math.abs(q.Z) < box.Z then
							free[side] = math.min(free[side], u - 0.2)
							break
						end
					end
				end
			end
		end
	end
	return 1 - free[1], 1 - free[2]
end

-- a folding pair: what this player does, for Flight/WingRig; its beat comes back for the body pose and the sound
local function stepFold(plr: Player, me: boolean, rig: Rig, st: Style, B: any, mode: string, bank: number, full: boolean, wings: Model, char: Model, hrp: BasePart?, dt: number, now: number, root: BasePart, camPos: Vector3)
	-- the others 30 times a second near by, 15 further off
	rig.wait += dt
	if not me and rig.wait < (if full then 1 / 31 else 1 / 16) then
		WingRig.Hold(rig.fold)
		return
	end
	dt, rig.wait = math.min(rig.wait, 0.1), 0
	local I = rig.G
	I.Mode, I.Bank, I.Climb, I.Fast = mode, bank, B.climb, math.clamp(B.speed / 300, 0, 1)
	I.Go, I.Half, I.Air, I.Legs, I.Lag, I.Proud = math.min(B.go / RUN, 1), B.half, B.air, B.legs, B.lag, B.proud
	I.Vy = if hrp then hrp.AssemblyLinearVelocity.Y else 0
	I.Hang = if B.hub > 0 then B.hang else nil
	I.Jump, I.Snap = B.momentAt[JUMP], B.snapAt
	I.Power = if me and State then tonumber(State.LaunchPower) or 1 else 1
	I.Blow = if me and State then tonumber(State.TrainFlapAt) else nil
	local bend = if me and State then State.WingBend else nil -- a film's own bend (Cine/Sets, Cine/EventWays)
	I.Left, I.Right = if bend then bend.Left else nil, if bend then bend.Right else nil
	if me and mode ~= "fly" and mode ~= "launch" then
		local l, r = crowded(wings, root)
		if rig.was and (root.Position - rig.was).Magnitude > 6 then
			rig.cutAt = now
		end
		rig.was = root.Position
		if l + r > 0.02 and now - (rig.cutAt or 0) < 0.25 then -- a cut has set him down beside it (the pet may come a frame later): his wings are shut already
			rig.fold.born, rig.shutL, rig.shutR = true, l, r
		end
		rig.shutL, rig.shutR = toward(rig.shutL or l, l, 0.1, dt), toward(rig.shutR or r, r, 0.1, dt)
		for key, shut in { Left = rig.shutL, Right = rig.shutR } do
			if shut > 0.02 then
				local b = I[key] or { 0, 0, 0 }
				I[key] = { math.max(b[1], 1.7 * shut), b[2] * (1 - shut), b[3] * (1 - shut) }
			end
		end
	end
	if hrp and now > rig.fxAt - 0.02 or not I.Clear then -- how high his back is over the ground (re-read with the Workshop's effects)
		local hum = char:FindFirstChildOfClass("Humanoid")
		local high = if hum and hrp then root.Position.Y - (hrp.Position.Y - hrp.Size.Y / 2 - (if hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2)) else 3.65
		I.High = if I.High then I.High + (high - I.High) * 0.3 else high -- (an idle animation may bob or crouch)
		I.Lean = (I.Lean or 0) + (root.CFrame.LookVector.Y * -1 - (I.Lean or 0)) * 0.3
		I.Clear, I.Tip = math.floor(math.clamp(I.High - 0.25, 1.6, 5) * 10 + 0.5) / 10, math.floor(math.clamp(I.Lean, -0.5, 0.8) * 20 + 0.5) / 20
	end
	local R = rig.fold
	if WingRig.Step(R, I, dt, now, full) and mode == "fly" and now - (B.heard or 0) > 0.42 then
		B.heard = now
		beatSound(plr, me, st, B, 0.7, root, camPos, now)
	end
	B.f, B.w, B.amp, B.phase = R.f, R.w, R.bob, R.phase
end

-- a damped spring (w rad/s, damping z < 1) after dt seconds, exact for any dt
local function springExact(x: number, v: number, goal: number, w: number, z: number, dt: number): (number, number)
	local d, n = x - goal, w * math.sqrt(1 - z * z)
	local e, c, s = math.exp(-z * w * dt), math.cos(n * dt), math.sin(n * dt) / n
	return goal + e * (d * c + (v + z * w * d) * s), e * (v * c - (z * w * v + w * w * d) * s)
end

-- something he does goes through the wings (MOMENTS). Less of it when it comes again at once: a restless thumb is no flapping
local function moment(B: any, i: number, how: number, now: number)
	B.how[i] = how * math.clamp((now - B.momentAt[i]) / 1.2, 0.3, 1)
	B.momentAt[i] = now
end

-- one frame of a player in the hub: how fast he goes, how far he is in the air, where his legs are, how far a turn has left the
-- wings behind, how far the calm copy of the torso is from the torso, what he has just done, and the pose all that makes. on =
-- false: he has just left it, and what is left of the offsets fades
local function stepHub(B: any, st: Style, body: any, char: Model, hrp: BasePart, me: boolean, on: boolean, dt: number, now: number)
	-- the torso on the body as this frame will show it: the Animator has set the joints by now, the parts follow after this step
	local cf, legs = CFrame.identity, 0
	for _, kind in BODY do
		local i = body and table.find(body.kinds, kind)
		if i and (kind == "Root" or kind == "Waist") then
			cf = cf * body.c0[i] * body.motors[i].Transform * body.c1[i]
		elseif i then
			legs += (body.q[i] * body.motors[i].Transform * body.qi[i]):ToEulerAnglesYXZ() * (if kind == "RLeg" then 1 else -1)
		end
	end
	local look, v = hrp.CFrame.LookVector, hrp.AssemblyLinearVelocity
	local yaw, go = math.atan2(-look.X, -look.Z), Vector3.new(v.X, 0, v.Z).Magnitude
	if B.hub == 0 then
		B.hub, B.go, B.half, B.air, B.lag, B.vlag, B.yaw, B.near, B.calm = 1, 0, 0, 0, 0, 0, yaw, cf, cf
		B.arms, B.full, B.fall, B.leapt, B.running = 0, 0, 0, true, go > 14
	end
	B.hub = toward(B.hub, if on then 1 else 0, 0.1, dt)
	B.arms = toward(B.arms, if on then 1 else 0, 0.2, dt)
	if B.hub < 0.01 then
		B.hub, B.stand = 0, 0
		return
	end
	if me then
		B.up = if offGround(char) then 0.01 else 0
	else -- another player's state comes long before the picture of him does; his speed passes through 0 at the top of a jump
		B.up = if math.abs(v.Y) > 8 then 0.15 else B.up - dt
	end
	B.go = toward(B.go, go, 0.18, dt)
	B.half = toward(B.half, if go > 3 and go < 20 then 1 else 0, 0.3, dt) -- slow enough that setting off and stopping pass it by
	B.air = toward(B.air, if B.up > 0 then 1 else 0, 0.09, dt)
	B.stand = math.max(0, 1 - B.go / 8) * (1 - B.air) * B.hub
	if B.up > 0 then
		B.fall = math.max(B.fall, -v.Y)
		if v.Y > 20 and not B.leapt then -- a jump, not a step down
			B.leapt = true
			moment(B, JUMP, 1, now)
		end
	else
		if B.fall > 12 then
			moment(B, LAND, math.min((B.fall - 12) / 38, 1), now)
		end
		B.fall, B.leapt = 0, false
	end
	B.slow = if go < 4 then B.slow + dt else 0
	if go > 14 and not B.running then
		B.running = true
		moment(B, RUN_OFF, 1, now)
	elseif B.running and B.slow > 0.1 then -- turning back at a run passes 0 for a frame or two: that is no stop
		B.running = false
		moment(B, STOP, 1, now)
	end
	local share, x = math.min(B.go / RUN, 1), (now - B.proudAt) / st.life.pace
	local proud = ease(x / 0.35) * (1 - ease((x - 1.3) / 0.7)) * (1 - 0.6 * share) * (1 - B.air)
	B.proud = proud
	for i = 1, 4 do
		local p = POSE.Stand[i] + (POSE.Run[i] - POSE.Stand[i]) * share
		p += (POSE.Walk[i] - p) * B.half
		p += (POSE.Air[i] - p) * B.air
		B.pose[i] = p + (PROUD[i] - p) * proud
	end
	B.legs = legs / 2.2 -- the full stride of a run
	local turned = (yaw - B.yaw + math.pi) % (2 * math.pi) - math.pi
	B.yaw = yaw
	B.lag, B.vlag = springExact(B.lag + turned, B.vlag, 0, TURN.w, TURN.z, dt)
	B.near = B.near:Lerp(cf, 1 - math.exp(-CALM * dt))
	B.calm = B.calm:Lerp(B.near, 1 - math.exp(-CALM * dt)) -- twice, so it sets off softly too
	local off = cf:ToObjectSpace(B.calm)
	local _, angle = off:ToAxisAngle()
	B.hang = CFrame.identity:Lerp(off.Rotation, B.hub * HANG / math.max(angle, HANG))
	B.off = CFrame.identity:Lerp(off, B.hub)
end

-- which small act is under way: one every 5 to 9 seconds while he stands. full = these wings get the small things at all
local function stepActs(B: any, life: Life, full: boolean, dt: number, now: number)
	B.full = toward(B.full, if full then 1 else 0, 0.3, dt)
	B.jolt = 0
	local w = B.full * B.stand
	if B.act and (w < 0.01 or now > B.actEnd) then
		B.act = nil
	end
	if w < 0.9 then
		B.actAt = math.max(B.actAt, now + 2.5)
		return
	end
	if now > B.actAt then
		local last = if B.last <= #life.acts then B.last else 0 -- (another pair has other acts)
		local i = math.random(#life.acts - (if last > 0 then 1 else 0))
		if last > 0 and i >= last then
			i += 1
		end
		B.act, B.last, B.lead, B.actFrom = ACTS[life.acts[i]], i, if math.random() < 0.5 then -1 else 1, now
		B.actEnd = now + B.act.secs * life.pace + life.wave
		B.actAt = math.max(now + 5 + 4 * math.random(), B.actEnd + 1)
	end
	if life.twitch and now > B.twitchAt then
		B.twitchAt = now + 1.6 + 3.4 * math.random()
		B.jolt = if math.random() < 0.5 then -1 else 1
	end
end

-- the light that runs through the lit parts from the shoulders to the tips; off: they get their full colour back
local function stepLights(rig: Rig, light: { number }, on: boolean, now: number)
	if now < rig.litAt then
		return
	end
	rig.litAt = now + 1 / LIT_HZ
	for _, l in rig.lights do
		local i = if on then 1 + math.floor((SHADES - 1) * (0.5 - 0.5 * math.cos(2 * math.pi * (now / light[1] - l.at))) + 0.5) else 1
		if i ~= l.i then
			l.i = i
			l.p.Color = l.shades[i]
		end
	end
end

local SHARE = { { 1 }, { 0.4, 0.6 }, { 0.22, 0.34, 0.44 }, { 0.13, 0.21, 0.29, 0.37 } } -- how much of a feather's bend each link takes
local ZXY = Enum.RotationOrder.ZXY

-- one step of the feathers: plumes with `now`, the turn of their piece on the back; live: how much of it shows
local function blow(plumes: { Plume }, k: PlumeStyle, G: any, live: number, dt: number, now: number)
	G.phase += k.pace * (0.32 + 0.9 * G.fly + 0.5 * G.wind) * dt
	local swell = k.wave[1] + (k.wave[2] - k.wave[1]) * G.fly
	local rustle = k.rustle
	for _, p in plumes do
		local axis, angle = ((p.was or p.now):Inverse() * p.now):ToAxisAngle()
		local spin = axis * math.min(math.deg(angle) / dt, 700) -- the piece's turn in its own space, degrees a second
		p.was = p.now
		local side = p.side
		local fan = math.clamp(G.fan + G.splay[if side < 0 then 1 else 2], -1, 1)
		local lead = if side == G.lead then 0 else 0.12
		local before, beside = 0, 0
		for i, f in p.fs do
			-- it hangs on the arm by a spring, in air that stands still: its end goes on with its own speed (b, s: how far it is off the arm)
			local w = k.w * f.w
			local up, on = k.lag * spin:Dot(f.x), 0.35 * k.lag * spin:Dot(f.z)
			f.b, f.vb = springExact(f.b, f.vb - up, -2 * k.z * up / w, w, k.z, dt)
			f.vb += up
			f.s, f.vs = springExact(f.s, f.vs - on, -2 * k.z * on / w, w, k.z, dt)
			f.vs += on
			f.o, f.vo = springExact(f.o, f.vo, fan, 15 * (1 - 0.55 * f.order), 0.75, dt) -- the rear ones come later: one after the other
			local at = G.phase - k.cyc * f.along + (if side < 0 then 0.09 else 0)
			local extra, turn, bob = 0, 0, 0
			local ahead = f.s * side + (if f.o < 0 then -f.o * k.close * f.order else f.o * k.open * (0.3 - f.order)) - 3 * G.wind * f.order
			-- the act: a ruffle runs through them, a shake rattles them (a stretch is G.splay, a beat the arms' alone)
			if G.act == "Ruffle" then
				local y = G.x - lead - 0.7 * f.along
				local h = G.much * k.act * hump(y, 0, 0.5)
				extra += h * wave(y, k.ruffle or 0.17)
				turn += 0.6 * h
			elseif G.act == "Shake" then
				extra += 0.55 * G.much * k.act * hump(G.x - lead, 0, 1.2) * math.sin(56 * G.x + 2.4 * i)
			end
			if rustle then -- a quick shiver goes through them now and then
				local y = (now + 1.3 * side) % rustle[2] - 0.5 * f.along
				extra += rustle[1] * (1 - 0.6 * G.fly) * hump(y, 0, rustle[3]) * math.sin(2 * math.pi * rustle[4] * now + 1.9 * i)
			end
			if k.kind == "flap" or k.kind == "panel" then
				local goal = 0
				if k.kind == "flap" then -- trimmed against the turn and the climb, down in a kick; standing, they are tried one after the other
					local y = (G.idle - 0.35 * i - (if side < 0 then 0.18 else 0)) % 6.4
					goal = (0.35 + 0.65 * f.order) * (-side * G.bank - 0.5 * G.climb) - 0.7 * G.kick + (1 - G.fly) * (if y < 0.32 then 1 elseif y < 0.64 then -0.6 else 0)
				else -- a panel opens in three steps, each after the one before it
					local y = (G.idle - 0.16 * i - (if side < 0 then 0.3 else 0)) % 7
					goal = math.clamp(f.o + (1 - G.fly) * 1.2 * (hump(y, 0, 2.4) ^ 0.5), -0.5, 1)
				end
				f.e, f.ve = springExact(f.e, f.ve, math.floor(3 * goal + 0.5) / 3 * (k.flap or 0), w, k.z, dt)
				extra += f.e
			elseif f.floats then -- a shard hangs in the air: it turns and rises on the spot
				turn += 11 * math.sin(2 * math.pi * (now / 5.3 + f.seed))
				bob = 0.13 * math.sin(2 * math.pi * (now / 3.9 + 1.7 * f.seed))
			end
			if k.part then
				ahead += k.part * math.sin(2 * math.pi * (at + 0.5 * i))
			end
			local n = #f.bones
			local share = SHARE[n]
			local flutter = k.flutter * G.wind * G.wind * f.order * math.sin(2 * math.pi * (8 + 2 * f.seed) * now + 2.1 * i)
			local lag = f.b + extra
			local roll = swell * (if n > 3 then 1.7 else 0.5 + 0.5 * f.along) -- (a long streamer is all wave)
			local sum = lag + flutter
			for c = 1, n do
				sum += roll * share[c] * math.sin(2 * math.pi * (at - 0.17 * (c - 1)))
			end
			-- as far as it bends, as far as nothing stands in its way, as far as its neighbour lets it
			local lim = f.lim
			ahead = math.clamp(ahead, beside + lim[3], beside + lim[4])
			local room = 1 - 0.5 * math.abs(ahead - beside) / (if ahead > beside then lim[4] else -lim[3]) -- the further it is folded over the other, the less it may lift off it
			local upright = math.clamp((-side * p.now:VectorToWorldSpace(f.z).X - 0.7) / 0.3, 0, 1)
			local lift = math.clamp(k.most * math.tanh(sum / k.most), lim[5], lim[6] * (1 - 0.85 * upright))
			lift = math.clamp(lift, before * lim[7] + room * lim[1], before * lim[7] + room * lim[2])
			before, beside = lift, ahead
			local slat = p.slat * (k.twist * math.clamp(-f.b / 12, -0.15, 1) + turn)
			local swing = if n > 1 then 0.05 * f.vb / w else 0 -- the end of it comes after the middle
			for c = 1, n do
				local a = (lag + lift - sum) * share[c] + roll * share[c] * math.sin(2 * math.pi * (at - 0.17 * (c - 1)))
				if c == n then
					a += flutter - swing
				elseif c == 1 then
					a += swing
				end
				local cf = CFrame.fromEulerAngles(math.rad(live * a), math.rad(live * side * slat * share[c]), math.rad(live * side * ahead / n), ZXY)
				f.bones[c].Transform = if bob ~= 0 then cf + Vector3.new(0, 0, bob * live) else cf
			end
		end
	end
end

local function rest(plumes: { Plume })
	for _, p in plumes do
		p.was = nil
		for _, f in p.fs do
			f.b, f.vb, f.s, f.vs, f.o, f.vo, f.e, f.ve = 0, 0, 0, 0, 0, 0, 0, 0
			for _, b in f.bones do
				b.Transform = CFrame.identity
			end
		end
	end
end

-- how far the feathers are folded (-1) or spread (1) in the air and in a film; the hub's are in feathers()
local FAN: { [string]: number } = { charge = -0.7, flare = 1, lie = -0.7, ride = -0.9, hover = 0.4, hop = 0.7, idle = -0.35, shake = 0.5 }

-- a player's feathers for this frame: what he does, as the wind they feel
local function feathers(rig: Rig, st: Style, B: any, mode: string, since: number, bank: number, back: number, open: number, on: boolean, me: boolean, dt: number, now: number)
	rig.live = toward(rig.live, if on then 1 else 0, 0.2, dt)
	if rig.live < 0.01 and not on then
		if rig.loose then
			rig.loose = false
			rest(rig.plumes)
		end
		return
	end
	rig.loose = true
	rig.wait += dt
	if not me and rig.wait < 1 / 30 then
		return
	end
	dt, rig.wait = rig.wait, 0
	local G, fly = rig.G, mode == "fly" or mode == "launch" or mode == "charge" or mode == "flare" or mode == "freefall"
	local run = if mode == "hub" then math.min(B.go / RUN, 1) else 0
	G.fly = toward(G.fly, if fly then 1 else 0.55 * run, 0.25, dt)
	G.wind = toward(G.wind, if fly then math.clamp(B.speed / 250, 0.3, 1) else 0.3 * run, 0.25, dt)
	G.bank, G.climb = if mode == "fly" then bank else 0, if mode == "fly" then B.climb else 0
	G.kick = if mode == "launch" then 1 elseif mode == "fly" and st.kind == "jet" then B.w * hump(B.phase, 0, 0.3) else 0
	G.idle += dt
	local fan = FAN[mode] or 0
	if mode == "hub" then
		fan = -0.45 + 0.4 * run + 0.6 * B.air + 1.5 * B.proud
		-- what he does opens them for a moment (MOMENTS): setting off, stopping, the way up after a jump's blow, a landing
		for i = 1, 4 do
			local x = now - B.momentAt[i]
			fan += B.how[i] * (if i == JUMP then hump(x, 0.15, 0.8) - 0.8 * hump(x, 0, 0.3) else 1.2 * hump(x, 0, 0.9))
		end
	elseif mode == "fly" then -- pressed together on the way down, open on the way up; in a glide spread, in a dive folded
		local ph = B.phase
		fan = 0.45 - 0.9 * math.max(0, -B.climb) + B.w * (if ph < DOWN then -0.9 * math.sin(math.pi * ph / DOWN) else 0.6 * upBump(ph))
	elseif mode == "launch" then
		fan = if since < 0.08 then -0.9 else 0.8
	elseif mode == "train" then
		fan = if since < 0.18 then -0.6 else 0.8
	elseif mode == "freefall" then
		fan = if since > 1.6 then 0.5 else -0.3
	end
	G.fan = fan + (-1 - fan) * back + (1 - fan) * open
	-- the act under way
	G.act, G.lead, G.splay[1], G.splay[2] = "", B.lead, 0, 0
	local act = B.act
	if act then
		G.much = B.full * B.stand
		G.x = (now - B.actFrom) / st.life.pace
		G.act = act.name
		if act == ACTS.Stretch then -- one wing, splayed to its last feather
			G.splay[if B.lead < 0 then 1 else 2] = 1.6 * G.much * ease(G.x / 0.8) * (1 - ease((G.x - 1.5) / 1.1))
		end
	end
	for _, p in rig.plumes do
		p.now = if p.up and p.j then p.up.cf * p.j.cf elseif p.j then p.j.cf else CFrame.identity
	end
	blow(rig.plumes, st.plume, G, rig.live, dt, now)
end

local MOODS: { [string]: { number } } = { stand = { -0.35, 0, 0 }, run = { 0, 0.55, 0.3 }, fly = { 0.35, 1, 0.7 }, proud = { 1, 0.1, 0 } } -- fan, fly, wind
local posed: { [Model]: any } = setmetatable({}, { __mode = "k" }) :: any
-- the feathers of a pair nobody wears (a shop, a film): call it every frame after its pieces have been placed. now: the caller's own
-- seconds, mood: one of MOODS (stand); the tips trail behind however its pieces are turned. Without feathers
-- nothing happens
function M.Pose(model: Model, tier: number, now: number, mood: string?)
	if WingRig.Is(model) then -- a folding pair: whoever shows it calls WingRig.Pose
		return
	end
	local P = posed[model]
	if not P then
		P = { plumes = plumesOf(model), G = newWind(), at = now }
		posed[model] = P
	end
	local root, dt = model.PrimaryPart or model:FindFirstChild("Root", true) :: BasePart?, math.clamp(now - P.at, 0, 0.1)
	if #P.plumes == 0 or not root or dt < 0.001 then
		return
	end
	P.at = now
	local m, G = MOODS[mood or "stand"] or MOODS.stand, P.G
	G.fan, G.fly, G.wind = m[1], toward(G.fly, m[2], 0.25, dt), toward(G.wind, m[3], 0.25, dt)
	G.idle += dt
	for _, p in P.plumes do
		p.now = root.CFrame:ToObjectSpace(p.part.CFrame).Rotation
	end
	blow(P.plumes, (STYLE[tier] or STYLE[1]).plume, G, 1, dt, now)
end

local function step(rawDt: number)
	local dt = math.clamp(rawDt, 0.001, 0.1)
	local now = os.clock()
	if now >= nextPrune then -- wings are re-cloned on every equip / respawn: drop the dead ones
		nextPrune = now + 2
		for w, r in rigs do
			if not w.Parent then
				if r.fxOff then
					r.fxOff()
				end
				rigs[w] = nil
			end
		end
	end
	-- the local flight's speed and climb from the run's corridor distance and vertical offset (smoothed)
	local me = Players.LocalPlayer
	local run = State and State.Run
	if run and rawDt > 0 then
		local sp = math.max(0, ((tonumber(run.S) or 0) - lastS) / rawDt)
		local cl = math.clamp(((tonumber(run.Oy) or 0) - lastOy) / rawDt / 40, -1, 1)
		local a = 1 - math.exp(-rawDt * 4)
		speed += (sp - speed) * a
		climb += (cl - climb) * a
		lastS, lastOy = tonumber(run.S) or 0, tonumber(run.Oy) or 0
	else
		lastS, lastOy, speed, climb = 0, 0, 0, 0
	end
	local cam = workspace.CurrentCamera
	local camPos = if cam then cam.CFrame.Position else Vector3.zero
	local others, limit = 0, if State ~= nil and State.Settings.LowEffects == true then 1 else FULL_OTHERS -- (Performance Mode)
	local burst = burstPending
	local ringNow = ringPending
	burstPending, ringPending = false, false
	if State then
		State.Beat = nil
	end
	for _, plr in Players:GetPlayers() do
		local char = plr.Character
		local wings = char and char:FindFirstChild(WING_MODEL)
		if char and wings and wings:IsA("Model") then
			local root = wings.PrimaryPart
			local far = if root then (root.Position - camPos).Magnitude else math.huge
			if root and far <= RANGE then
				local worn = wings:GetAttribute("Tier") or plr:GetAttribute("EquippedWingTier") -- a bought pair counts a moment before he wears it (HubServer.BuyWing)
				local tierNum = math.clamp(tonumber(worn) or 1, 1, #STYLE)
				local rig = rigOf(wings, tierNum, plr == me)
				local mode = if plr == me then localMode(char, now) elseif plr:GetAttribute("Training") == true then "fly" else otherMode(plr, char)
				local hrp = char:FindFirstChild("HumanoidRootPart")
				local st = STYLE[tierNum]
				local B = beats[plr]
				if not B then
					B = newBeat(plr)
					beats[plr] = B
				end
				if plr == me then
					B.speed, B.climb = speed, climb
				elseif hrp and hrp:IsA("BasePart") then
					B.speed, B.climb = hrp.AssemblyLinearVelocity.Magnitude, math.clamp(hrp.AssemblyLinearVelocity.Y / 40, -1, 1)
				end
				local was, wasAt = B.mode, B.at -- stepBeat moves them on
				stepBeat(plr, plr == me, st, B, mode, dt, now, root, camPos, rig.fold ~= nil)
				if plr == me and mode == "fly" then
					State.Beat = B
				end
				local since = if mode == "launch" then now - changedAt
					elseif mode == "train" then now - (tonumber(State and State.TrainFlapAt) or -10)
					else now - B.at
				-- the proud spread: home from a flight, or another pair on his back; it waits until no film has the wings
				if worn ~= B.worn then
					B.show, B.worn = B.worn ~= nil, worn
				end
				if mode == "hub" and (B.show or (plr == me and cameHome) or (plr ~= me and was == "fly" and now - wasAt > 2)) then
					B.show, B.proudAt, B.actAt = false, now, now + 5
					if plr == me then
						cameHome = false
					end
				end
				local full = (plr == me or (others < limit and far < FULL_NEAR))
				if full and plr ~= me then
					others += 1
				end
				-- a Star Ring. Own: the pickup. Another player: FlightServer's count of their rings going up
				local rings = if plr == me then 0 else tonumber(plr:GetAttribute("FlightRings")) or 0
				local ringed = (plr == me and ringNow) or rings > rig.rings
				rig.rings = rings
				local kicked = ((plr == me and burst) or ringed)
				if kicked and now - B.snapAt > SNAP then
					B.snapAt, kicked = now, false
				end
				local x = now - B.snapAt
				local back = if x < SNAP then ease(x / 0.12) * (1 - ease((x - 0.14) / 0.1)) else 0
				local open = if x < SNAP then ease((x - 0.16) / 0.12) * (1 - ease((x - 0.3) / 0.45)) else 0

				local life = st.life
				local bank = 0
				if hrp and hrp:IsA("BasePart") then
					if mode == "hub" or B.hub > 0 then
						stepHub(B, st, rig.body, char, hrp, plr == me, mode == "hub", dt, now)
						stepActs(B, life, full and mode == "hub", dt, now)
					end
					if mode == "fly" and plr == me and State.Tilt then -- the yaw leaks into RightVector.Y, the tilt does not
						bank = math.clamp(-State.Tilt.Roll / math.rad(18), -1, 1)
					elseif mode == "fly" then
						bank = math.clamp(-hrp.CFrame.RightVector.Y * 2.5, -1, 1)
					elseif mode == "hub" then
						bank = math.tanh(1.9 * B.lag)
					elseif mode == "idle" or mode == "hop" then
						bank = math.clamp(hrp.AssemblyAngularVelocity.Y / 5, -1, 1)
					end
				end
				local hub = B.hub > 0
				local t0 = now + plr.UserId % 7
				for _, j in rig.joints do
					local L, outer, low = LAYERS[j.layer], j.seg == "Outer", if j.layer == "Bottom" then 2 else 1
					local late = life.wave * ((if outer then 1 else 0) + LATE[j.layer])
					local gf, gs, hard = 0, 0, nil :: number?
					if mode == "hub" then
						gf, gs = ground(B, st, j, outer, late, t0, now, bank)
						if not outer then
							gs = math.max(gs, PROUD[2] - 1)
						end
					else
						local lag = if mode == "launch" or mode == "train" then 0 else L.lag -- one blow: both pairs come down together
						local fi, si, fo, so, h = target(mode, t0 - lag, since - lag, j.side, bank, st, low == 2, B)
						gf, gs, hard = if outer then fo else fi, if outer then so else si, h
					end
					if st.rise and not outer and mode ~= "freefall" then
						gf = math.min(gf, st.rise)
					end
					gf *= L.amp
					if outer then -- the arms sweep back alike, else the lower wing cuts through the upper one
						gs *= L.amp
					end
					do
						local sp = SPRING[j.seg]
						if kicked and not outer then
							j.vk += BURST * L.amp
						elseif hub and life.twitch and B.jolt == j.side then
							j.vk += life.twitch * L.amp * (if outer then 19 else 29) -- a push that carries it so many degrees
						end
						local w, z = sp.w * (hard or 1), sp.z
						if mode == "hub" then
							local soft = HUB_SPRING[j.seg]
							w, z = soft.w * life.quick, soft.z * life.loose
						end
						j.f, j.vf = springExact(j.f, j.vf, gf, w, z, dt)
						j.s, j.vs = springExact(j.s, j.vs, gs, w, z, dt)
						j.k, j.vk = springExact(j.k, j.vk, 0, sp.w, sp.z, dt)
					end
					local fB, sB, twist = 0, 0, 0
					if (B.w > 0 or B.low > 0.01) then
						fB, sB, twist = beatOf(st, B, j, L.lag, outer, now)
						fB *= L.amp
					end
					local dF, dS = 0, 0 -- on top of the springs
					if hub then
						dF, dS = unrest(B, life, j, outer, late, now)
						dF *= L.amp
					end
					local f, s = 0, 0
					if outer then
						f = j.f + j.k + dF - (if low == 1 then 6 * back else 0)
						s = math.min(j.s + sB + dS + (if low == 1 then 20 * back - 8 * open else 8 * back), HAND_BACK)
					else
						-- upward only as far as the two sides stay apart: in a pose, and in a ring's kick
						local up = math.min(dF - 8 * back + B.ruffle, math.max(0, (st.rise or 25) - j.f))
						local kick = math.min(j.k + 10 * open * L.amp, math.max(0, (st.top or 18) * L.amp - j.f - fB))
						f, s = j.f + up + kick, j.s + sB + dS + 14 * back - (if low == 1 then math.min(12 * open, math.max(0, j.s + sB - 12 - (st.back or 0))) else 0)
						if hub then
							local most = if j.side * B.lag > 0 then math.clamp((st.fold or 50) - j.s, 1, TURN.back) else TURN.fore
							s += B.hub * most * math.tanh(TURN.share * j.side * math.deg(B.lag) / most)
						end
						s = math.min(s, st.fold or 50)
						if hub then
							-- the stop of a hard blow and the arms hold them, from the moment he stands in the hub (B.arms)
							local loose, away = 60 * (1 - B.arms), FLOAT * (B.off * j.at - j.at)
							f = math.max(f, -st.stop[low] * L.amp - loose) + away.Y
							s = math.max(s, ARMS - loose) + away.Z
						end
					end
					local cf = CFrame.Angles(0, -j.side * math.rad(s), 0) * CFrame.Angles(0, 0, j.side * math.rad(f))
					if hub and not outer then
						cf = B.hang * cf
					end
					if fB ~= 0 or twist ~= 0 then
						cf = CFrame.fromAxisAngle(STROKE, j.side * math.rad(fB)) * cf * CFrame.Angles(math.rad(twist), 0, 0)
					end
					j.m.Transform = cf
					j.cf = cf
				end
				if rig.fold then
					stepFold(plr, plr == me, rig, st, B, mode, bank, full, wings, char, if hrp and hrp:IsA("BasePart") then hrp else nil, dt, now, root, camPos)
				elseif rig.plumes[1] then
					feathers(rig, st, B, mode, since, bank, back, open, full, plr == me, dt, now)
				end
				if life.light and rig.lights[1] then -- a film reads and paints the wings' colours: hands off
					stepLights(rig, life.light, full and not (plr == me and (State.CineBusy or State.BodyPosed or State.CineWings)), now)
				end
				for _, spn in rig.spins do
					spn.m.Transform = if mode == "still" then CFrame.new() else CFrame.Angles(0, 0, now * spn.speed)
				end
				local on = mode == "fly" or mode == "launch"
				local rate = if mode == "launch" or (mode == "fly" and since < 0.4) then 140 elseif rig.fold then 20 + 10 * math.floor(8 * math.clamp(B.speed / 300, 0, 1)) elseif st.kind == "jet" and B.phase < 0.15 then 160 else 60
				if not on and rig.thrustOn and (mode == "flare" or rig.sputter) then
					-- stamina 0: the T4 thrusters sputter out over 0.25 s instead of cutting at once ("flare" lasts only 0.2 s)
					rig.sputter = rig.sputter or now + 0.25
					if now < rig.sputter then
						on, rate = true, 18
					end
				else
					rig.sputter = nil
				end
				local tipsOn = mode == "fly" or mode == "launch"
				if tipsOn ~= rig.tipsOn then
					rig.tipsOn = tipsOn
					for _, t in rig.tips do
						(t :: any).Enabled = tipsOn
					end
					WorkshopFx.Fly(wings, tipsOn) -- the Workshop's Feather Trail switches with them
				end
				-- Day 12 (V4): for 0.6 s after a ring the afterglow widens by 1.6
				local boosted = #rig.glows > 0 and State ~= nil and now - (tonumber(State.Boost) or -10) < 0.6
				if boosted ~= rig.boosted then
					rig.boosted = boosted
					local w = if boosted then 1.6 else 1
					for _, g in rig.glows do
						g.WidthScale = NumberSequence.new({ NumberSequenceKeypoint.new(0, w), NumberSequenceKeypoint.new(1, 0.3 * w) })
					end
				end
				if on ~= rig.thrustOn or (on and rate ~= rig.thrustRate) then
					rig.thrustOn, rig.thrustRate = on, rate
					for _, e in rig.thrust do
						e.Enabled = on
						e.Rate = rate
						if rig.fold then -- a folding pair's flame is small in level flight and grows with the speed
							e.Speed = NumberRange.new(if rate >= 140 then 14 else 4 + 0.08 * rate)
						end
					end
				end
				-- Wing Workshop effects: which ones this player shows (re-read twice a second), then their moments
				if now >= rig.fxAt then
					rig.fxAt = now + 0.5
					local list = WorkshopFx.For(plr, false)
					local key = table.concat(list, ",")
					if key ~= rig.fxKey then
						rig.fxKey = key
						if rig.fxOff then
							rig.fxOff()
						end
						rig.fxOff = if #list > 0 then WorkshopFx.Apply(char, wings, list, st.kind, rig.trail) else nil
						WorkshopFx.Fly(wings, rig.tipsOn)
					end
					-- Wing Aura and Mythic Plumage sound as they come on; B outlives a re-attach, and the first read of a
					-- player plays nothing
					local before = B.fx
					B.fx = list
					if before then
						for _, id in APPEAR do
							if table.find(list, id) and not table.find(before, id) then
								fxSound(B, id, plr == me, root, camPos, now)
							end
						end
					end
				end
				if rig.fxOff then
					-- Flap Burst: the launch (another player: taking off) and each real training flap, not the soft breaths
					-- another player's mode is read from their speed, so a dip below it and back is no new take-off
					local takeoff = mode ~= was and (mode == "launch" or (plr ~= me and mode == "fly" and now - rig.flewAt > 3))
					if mode == "fly" then
						rig.flewAt = now
					end
					local flap = takeoff
					local tf = if plr == me and State then State.TrainFlapAt else nil
					if tf ~= nil and tf ~= rig.trainAt then
						rig.trainAt = tf
						flap = flap or (plr:GetAttribute("Training") == true and (tonumber(State.TrainAmp) or 0) >= 0.8) -- cutscenes beat the wings through the same fields
					end
					if flap and now - rig.flapAt > 0.25 then
						rig.flapAt = now
						WorkshopFx.Flap(wings)
						fxSound(B, "FlapBurst", plr == me, root, camPos, now)
					end
					if takeoff then -- Feather Trail streams out
						fxSound(B, "FeatherTrail", plr == me, root, camPos, now)
					end
					if ringed and WorkshopFx.Ring(wings) then -- Halo Wake
						fxSound(B, "HaloWake", plr == me, root, camPos, now)
					end
				end
			end
		end
	end
end

-- wrap: PerfStats.Wrap, so the wing physics counts in the client script budget
function M.Start(state: any, wrap: ((string, any) -> any)?)
	State = state
	if state and state.Signals then
		if state.Signals.FlightStateChanged then
			state.Signals.FlightStateChanged:Connect(function(new: string, old: string)
				lastState = old
				changedAt = os.clock()
				cameHome = cameHome or (new == "Hub" and (old == "Revealing" or old == "Diving"))
			end)
		end
		if state.Signals.PickupCollected then
			state.Signals.PickupCollected:Connect(function(item: any)
				burstPending = true
				ringPending = ringPending or (type(item) == "table" and item.Kind == "Ring")
			end)
		end
	end
	RunService.PreSimulation:Connect(if wrap then wrap("WingMotion", step) else step)
end

return M
