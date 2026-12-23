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
-- A ring / star pickup kicks every Inner joint (burst). T4 "Thrust" emitters fire while launching / flying (full flame at
-- the launch). Settings.ReducedMotion keeps every wing still, the ring unturned and the thrusters off.
-- Day 10, the beat (STYLE, per wing tier): feather wings push down fast, fold on the way up and glide between sets of
-- beats; jets trim and kick; crystal shards breathe. It is added AFTER the springs, so the downstroke stays sharp, and it
-- turns round the line of flight (STROKE), so the tips go up and down whatever the body's lean. State.Beat / M.BeatOf
-- share it with the body pose; each downstroke plays the tier's wing sound (other players': 3D, within 90 studs).
-- Day 4: every wing draws a ribbon trail and a few sparkles off each Top Outer tip while launching / flying, in the
-- tier's own glow colour (client-local instances on the wing parts; off with ReducedMotion).
-- Day 8 (Flight/FXKit, each only once its texture is uploaded): the ribbon is a vfx_trail_soft strip (bright at the
-- tip, soft edges, a bright inner line) instead of a flat untextured trail; the tip sparkles are looping
-- vfx_twinkle_fb flipbooks; each Top Outer also sheds a few vfx_feather particles in the glow colour that tumble away
-- behind (3 a second per tip). Toggled with the trails, so nothing runs while walking or under ReducedMotion.
-- Wing Workshop (Flight/WorkshopFx): each wing in range also gets its player's Workshop effects, re-read from their
-- attributes twice a second (none under Reduced Motion / Fewer Effects); WingMotion only tells them when the wings fly
-- (with the tip effects), flap (a launch, a training flap) and pass a Star Ring. The tier's own effects stay as they are.
-- Each effect has a quiet sound at its moment (fxSound): Flap Burst a puff, Feather Trail a swish on take-off, Halo Wake a
-- shimmer tail, Wing Aura and Mythic Plumage as they come on.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Audio = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("AudioConfig") :: ModuleScript) :: any
local FXKit = require(script.Parent:WaitForChild("FXKit", 10) :: ModuleScript) :: any
local BodyPose = require(script.Parent:WaitForChild("BodyPose", 10) :: ModuleScript) :: any
local WorkshopFx = require(script.Parent:WaitForChild("WorkshopFx", 10) :: ModuleScript) :: any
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
local MAX_DT = 1 / 30
-- spring stiffness (rad/s) and damping ratio per segment: the softer Outer lags the Inner (follow-through)
local SPRING = { Inner = { w = 16, z = 0.55 }, Outer = { w = 11, z = 0.42 } }
-- per layer: seconds behind the Top, share of the Top's travel
local LAYERS: { [string]: { lag: number, amp: number } } = {
	Top = { lag = 0, amp = 1 },
	Mid = { lag = 0.07, amp = 0.85 },
	Bottom = { lag = 0.08, amp = 0.75 }, -- Day 22: 0.14 let the upper wings swing down into the lower ones
}
local BURST = 420 -- deg/s kick on a pickup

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
local HUB_SPRING = { Inner = { w = 16, z = 0.7 }, Outer = { w = 12, z = 0.55 } }
local BREATH, RUFFLE = 3.4, 1.4 -- seconds
local SWING = 4 -- degrees of flap for a full stride
-- how the wings come after a turn (rad/s, damping), how much of it they stay behind and how many degrees at most
local TURN = { w = 14, z = 0.6, share = 0.6, back = 15, fore = 12 }
local CALM, HANG = 9, math.rad(60) -- how fast the calm copy follows the torso (1/s), the most it may lean away from it
local FLOAT = 7 -- degrees that hold a tip (8 studs out) in its place while the back under the wing moves a stud
local ON_BACK = Vector3.new(0, 0.45, 0.62) -- the wing root on the torso (the templates' AttachCFrame)
local BODY = { "Root", "Waist", "RLeg", "LLeg" }

type Style = { kind: string, hz: number, half: number, sink: number, bob: number, sfx: string, pitch: number, stop: { number }, fold: number?, rise: number?, top: number?, back: number? }
-- per wing tier: beats a second, half the beat's travel and how far the whole beat sits below the model's raised rest pose
-- (degrees; without the sink the tips clap together over the head), the body's travel in studs, sound and its pitch;
-- stop: how far one hard blow may bring the upper and the lower arms down before a wing goes through another (slam);
-- fold: how far the arms may sweep back (degrees; 50 without it, further back the tips of the two sides cross) where a wheel
-- turns on the spine or the wings are wide or thick; rise: how high a pose may lift them where the two sides would meet over
-- the head; top: how high a ring's kick may throw them in flight, for the same reason; back: how much further back the thick
-- ones rest in the hub, or his hands go into them
local STYLE: { Style } = {
	{ kind = "feather", hz = 1.90, half = 30, sink = 24, bob = 0.28, sfx = "WingFlap", pitch = 1.25, stop = { 54, 16 }, fold = 26, top = 18 }, -- Paper Wings
	{ kind = "feather", hz = 1.80, half = 31, sink = 24, bob = 0.30, sfx = "WingFlap", pitch = 1.12, stop = { 54, 28 }, fold = 26, top = 17 }, -- Rainbow Wings
	{ kind = "feather", hz = 1.70, half = 32, sink = 24, bob = 0.30, sfx = "WingFlap", pitch = 1.00, stop = { 54, 28 }, fold = 26, top = 15 }, -- Thunderbolt Wings
	{ kind = "jet", hz = 1.40, half = 14, sink = 18, bob = 0.15, sfx = "WingJet", pitch = 1.00, stop = { 48, 28 }, fold = 26 }, -- Aero Jets
	{ kind = "crystal", hz = 1.00, half = 20, sink = 18, bob = 0.22, sfx = "WingCrystal", pitch = 1.00, stop = { 50, 12 }, fold = 26, rise = 16 }, -- Lunar Shards
	{ kind = "feather", hz = 1.25, half = 35, sink = 26, bob = 0.40, sfx = "WingFlapBig", pitch = 0.86, stop = { 52, 28 }, fold = 26, rise = 20, top = 18 }, -- Galaxy Wings
	{ kind = "crystal", hz = 0.95, half = 22, sink = 18, bob = 0.30, sfx = "WingCrystal", pitch = 0.80, stop = { 25, 45 }, back = 4 }, -- Magma Core Wings (Day 16)
	{ kind = "feather", hz = 1.30, half = 34, sink = 25, bob = 0.36, sfx = "WingCrystal", pitch = 1.15, stop = { 34, 21 }, fold = 32, rise = 16, top = 14 }, -- Frost Phoenix Wings
	{ kind = "jet", hz = 1.30, half = 16, sink = 18, bob = 0.18, sfx = "WingJet", pitch = 0.90, stop = { 34, 29 }, fold = 32, back = 4 }, -- Cyber Mecha Wings
	{ kind = "feather", hz = 1.25, half = 33, sink = 25, bob = 0.38, sfx = "WingFlapBig", pitch = 0.76, stop = { 38, 34 }, fold = 32, rise = 8, top = 14 }, -- Void Raven Wings
	{ kind = "feather", hz = 1.20, half = 36, sink = 26, bob = 0.40, sfx = "WingFlapBig", pitch = 0.80, stop = { 43, 34 }, fold = 32, rise = 4, top = 10, back = 4 }, -- Olympian Wings
	{ kind = "crystal", hz = 1.00, half = 24, sink = 20, bob = 0.28, sfx = "WingCrystal", pitch = 1.20, stop = { 28, 55 }, fold = 26, back = 4 }, -- Astral Glass Wings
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

type Joint = { m: Motor6D, at: Vector3, side: number, layer: string, seg: string, f: number, vf: number, s: number, vs: number, k: number, vk: number }
type Spin = { m: Motor6D, speed: number }
type Rig = { joints: { Joint }, spins: { Spin }, body: any, thrust: { ParticleEmitter }, thrustOn: boolean, thrustRate: number, sputter: number?, tips: { Instance }, tipsOn: boolean, glows: { Trail }, boosted: boolean,
	-- Wing Workshop: the trail colour, the shown effects (key, next re-read, cleanup) and the last flap / training flap /
	-- FlightCharge seen
	trail: Color3, fxKey: string?, fxAt: number, fxOff: (() -> ())?, flapAt: number, trainAt: number?, flewAt: number, charge: number }
local function newBeat(plr: Player): any
	return { phase = (plr.UserId % 7) / 7, w = 0, a = 1, low = 0, beats = 0, glide = 0, mode = "", at = 0, ruffleAt = 0, n = 0, f = 0, amp = 0, speed = 0, climb = 0,
		-- the hub's (stepHub)
		hub = 0, go = 0, half = 0, up = 0, air = 0, legs = 0, lag = 0, vlag = 0, yaw = 0,
		near = CFrame.identity, calm = CFrame.identity, hang = CFrame.identity, off = CFrame.identity }
end
local beats: { [Player]: any } = setmetatable({}, { __mode = "k" }) :: any -- survives a wing re-equip
local farAt: { number } = table.create(FAR_VOICES, 0)
local fxAt: { number } = table.create(FX_VOICES, 0)

local TIP_DEFAULT = Color3.fromRGB(255, 226, 150) -- T1 has no glow parts: warm white-gold

local State: any = nil
local rigs: { [Model]: Rig } = {}
local changedAt = 0
local lastState = "Hub"
local nextPrune = 0
local lastS, lastOy, speed, climb = 0, 0, 0, 0
local burstPending = false
local ringPending = false -- the own Star Ring pickup, for the Workshop's Halo Wake

local function rigOf(wings: Model, tier: number?, own: boolean?): Rig
	local rig = rigs[wings]
	if rig then
		return rig
	end
	rig = { joints = {}, spins = {}, body = BodyPose.Bind(wings.Parent), thrust = {}, thrustOn = false, thrustRate = 0, tips = {}, tipsOn = false, glows = {}, boosted = false,
		trail = TIP_DEFAULT, fxAt = 0, flapAt = 0, flewAt = -10, charge = math.huge,
		trainAt = State and State.TrainFlapAt } -- a flap from before a re-attach bursts no second time
	local def = WingsConfig.Get and WingsConfig.Get(tier or 1) or nil
	local trailColor = if type(def) == "table" and def.Colors then def.Colors.Trail else nil
	-- the tier's glow colour for the tip trails
	local tipColor = TIP_DEFAULT
	for _, d in wings:GetDescendants() do
		if d:IsA("BasePart") and d:GetAttribute("Kind") == "glow" and not string.find(d.Name, "Glass") then -- a pane is white, its colours are painted on
			tipColor = d.Color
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
			local a0 = Instance.new("Attachment")
			a0.Name = "TipTrailA"
			a0.Position = tip + across * 0.45
			a0.Parent = part
			local a1 = Instance.new("Attachment")
			a1.Name = "TipTrailB"
			a1.Position = tip - across * 0.45
			a1.Parent = part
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
				g0.Position = tip + across * 0.8
				g0.Parent = part
				local g1 = Instance.new("Attachment")
				g1.Name = "TipGlowB"
				g1.Position = tip - across * 0.8
				g1.Parent = part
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
				gl.MaxLength = 30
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
		if d:IsA("Motor6D") and (d.Name == "Seg" or d.Name == "Flap") then
			local p = d.Part1
			local layer = if p then p:GetAttribute("Layer") else nil
			local side = if p and typeof(p:GetAttribute("Side")) == "number" then p:GetAttribute("Side") :: number
				else (if d.C0.Position.X >= 0 then 1 else -1)
			local seg = if p and p:GetAttribute("Seg") == "Outer" then "Outer" else "Inner"
			table.insert(rig.joints, { m = d, at = ON_BACK + d.C0.Position, side = side, layer = if type(layer) == "string" and LAYERS[layer] then layer else "Top", seg = seg, f = 0, vf = 0, s = 0, vs = 0, k = 0, vk = 0 })
		elseif d:IsA("Motor6D") and d.Name == "Spin" then
			local p = d.Part1
			local speedAttr = if p and typeof(p:GetAttribute("Spin")) == "number" then p:GetAttribute("Spin") :: number else 1
			table.insert(rig.spins, { m = d, speed = speedAttr })
		elseif d:IsA("ParticleEmitter") and d.Name == "Thrust" then
			d.Enabled = false
			table.insert(rig.thrust, d)
		end
	end
	rigs[wings] = rig
	return rig
end

local function wave(t: number, period: number): number
	return math.sin(t * math.pi * 2 / period)
end

-- one hard downstroke. Day 22 (the owner: "there is some overlap"): it goes down and forward, the upper pair in front of the
-- lower one; the arms halt where a wing would go through another, the outer wings swing on and the springs pull harder, so
-- the tips come down as fast as they did
local function slam(amp: number, st: Style, low: boolean): (number, number, number, number, number)
	local over = math.max(0, 45 * amp - st.stop[if low then 2 else 1])
	return over - 45 * amp, if low then math.min(20 * amp, 14) else -6, math.max(14 * amp - over, -12), 12, math.min(1 + over / 42, 1.9)
end

-- targets in degrees: Inner (flap, sweep) and Outer relative to its Inner (flap, sweep), and in a hard downstroke how much
-- stiffer the springs are; low = the Bottom pair, t = this layer's clock,
-- since = seconds since the local state changed, bank = -1..1 (fly: right side down = +1; hub: how far a turn has left the
-- wings behind, idle / hop: the turn rate, turning left = +1), side = -1 left / +1 right
local function target(mode: string, t: number, since: number, side: number, bank: number, st: Style, low: boolean, B: any): (number, number, number, number, number?)
	local climb = B.climb
	if mode == "hub" then
		local go = math.min(B.go / RUN, 1)
		local function at(i: number): number
			local x = POSE.Stand[i] + (POSE.Run[i] - POSE.Stand[i]) * go
			x += (POSE.Walk[i] - x) * B.half
			return x + (POSE.Air[i] - x) * B.air
		end
		local ground = 1 - B.air
		local breath, swing = 4 * (1 - 0.7 * go) * ground, SWING * B.legs * ground
		return math.min(at(1), (st.rise or 90) - SWING * ground) + breath * wave(t, BREATH) + swing, at(2) + (st.back or 0), at(3) + 0.5 * breath * wave(t - 0.3, BREATH) + swing, at(4) + 9 * side * bank
	elseif mode == "charge" then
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
		local s = 22 + math.max(0, -climb) * 15 - math.max(0, climb) * 8
		if st.kind == "jet" then -- ailerons: the two tips tilt opposite ways in a turn
			return 8 - side * bank * 14, 14 + 18 * math.max(0, -climb) - 10 * math.max(0, climb), -10 * side * bank, 4
		elseif st.kind == "crystal" then
			return 4 - side * bank * 10, 20, 2, 4
		end
		return 8 - side * bank * 12 + climb * 6, s, 4, 6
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

local function ease(u: number): number
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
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

-- the beat of one joint in degrees: flap round the line of flight, sweep back, twist (+ = leading edge up)
local function beatOf(st: Style, B: any, lag: number, outer: boolean, now: number): (number, number, number)
	local w, a = B.w, B.a
	if B.mode == "freefall" then -- frantic and fading
		return if outer then 0 else 30 * beat((B.phase - lag) % 1) * w, 0, 0
	elseif st.kind == "jet" then
		local kick = math.max(0, 1 - B.phase / 0.12)
		local buzz = 0.6 * math.sin(now * math.pi * 24)
		if outer then
			return 0.4 * st.half * beat((B.phase - 0.1) % 1) * w, 0, 0
		end
		return (st.half * beat(B.phase) + buzz) * w - st.sink * B.low, 12 * kick * w, 0
	elseif st.kind == "crystal" then
		local ph = (B.phase - lag * 1.7 - (if outer then 0.2 else 0)) % 1
		local l = lift(ph)
		local f = st.half * (2 * l - 1) + 1.2 * math.sin(now * math.pi * 6 + lag * 40)
		return if outer then 0.6 * f * w else f * w - st.sink * B.low, -6 * l * w, 0
	end
	local ph = (B.phase - lag * st.hz) % 1
	local half = st.half
	local twist = (if ph < DOWN then -8 * math.sin(math.pi * ph / DOWN) else 12 * upBump(ph)) * a * w
	if outer then
		local phO = (ph - 0.12) % 1
		return (0.55 * half * beat(phO) - 22 * upBump(phO)) * a * w, 16 * upBump((ph - 0.08) % 1) * w, twist * 0.5
	end
	return half * beat(ph) * a * w - st.sink * B.low, 10 * upBump(ph) * w, twist
end

-- the wing sound of one beat: 2D for the local player, 3D on another player's wings (3 at once at most)
local function beatSound(plr: Player, me: boolean, st: Style, B: any, e: number, root: BasePart, camPos: Vector3, now: number)
	local def = State and State.PlaySfx and Audio.Sounds[st.sfx]
	if not def then
		return
	end
	local pitch = st.pitch * (0.94 + 0.12 * e) * (0.97 + 0.06 * math.random())
	if st.kind == "crystal" then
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
local function stepBeat(plr: Player, me: boolean, st: Style, B: any, mode: string, dt: number, now: number, root: BasePart, camPos: Vector3)
	if B.mode ~= mode then
		B.mode, B.at = mode, now
		if mode == "fly" then
			B.beats, B.glide = 0, 0
		end
	end
	local age = now - B.at
	local want = 0
	if mode == "fly" then
		local k = math.clamp(B.speed / 250, 0, 1)
		local climb = B.climb
		local e = if age < 1.2 then 1.2 else math.clamp(0.45 + 0.35 * k + 0.5 * math.max(0, climb) - 0.35 * math.max(0, -climb), 0.2, 1.2)
		B.a = 0.7 + 0.3 * e
		if B.glide > 0 then
			B.glide = if climb > 0.2 then 0 else B.glide - dt
			if B.glide <= 0 then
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
	-- a ruffle: on standing up after the fall, and now and then when standing about
	B.ruffle = 0
	if mode == "shake" and age < 0.45 then
		B.ruffle = 18 * math.sin(age * math.pi * 10) * (1 - age / 0.45)
	elseif mode == "idle" then
		if now > B.ruffleAt + 0.4 then
			B.ruffleAt = now + 6 + 4 * math.random()
		elseif now > B.ruffleAt then
			B.ruffle = 14 * math.sin((now - B.ruffleAt) * math.pi * 10)
		end
	elseif mode == "hub" then -- the same, swelling and fading, and only while he stands
		if now > B.ruffleAt + RUFFLE then
			B.ruffleAt = now + 6 + 4 * math.random()
		elseif now > B.ruffleAt then
			local u = (now - B.ruffleAt) / RUFFLE
			B.ruffle = 9 * math.sin(math.pi * u) ^ 2 * math.sin(6 * math.pi * u) * math.max(0, 1 - B.go / 8) * (1 - B.air)
		end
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

local function otherMode(char: Model): string
	local hrp = char:FindFirstChild("HumanoidRootPart")
	local v = if hrp and hrp:IsA("BasePart") then hrp.AssemblyLinearVelocity.Magnitude else 0
	return if v > 60 then "fly" else "hub"
end

local function springStep(x: number, v: number, goal: number, w: number, z: number, dt: number): (number, number)
	v += (w * w * (goal - x) - 2 * z * w * v) * dt
	return x + v * dt, v
end

-- the same spring, exact for any dt
local function springExact(x: number, v: number, goal: number, w: number, z: number, dt: number): (number, number)
	local d, n = x - goal, w * math.sqrt(1 - z * z)
	local e, c, s = math.exp(-z * w * dt), math.cos(n * dt), math.sin(n * dt) / n
	return goal + e * (d * c + (v + z * w * d) * s), e * (v * c - (z * w * v + w * w * d) * s)
end

-- one frame of a player in the hub: how fast he goes, how far he is in the air, where his legs are, how far a turn has left the
-- wings behind, and how far the calm copy of the torso is from the torso. on = false: he has just left it, and what is left of
-- the offsets fades
local function stepHub(B: any, body: any, char: Model, hrp: BasePart, me: boolean, on: boolean, dt: number)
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
	end
	local function toward(x: number, goal: number, tau: number): number
		return goal + (x - goal) * math.exp(-dt / tau)
	end
	B.hub = toward(B.hub, if on then 1 else 0, 0.1)
	if B.hub < 0.01 then
		B.hub = 0
		return
	end
	if me then
		B.up = if offGround(char) then 0.01 else 0
	else -- another player's state comes long before the picture of him does; his speed passes through 0 at the top of a jump
		B.up = if math.abs(v.Y) > 8 then 0.15 else B.up - dt
	end
	B.go = toward(B.go, go, 0.18)
	B.half = toward(B.half, if go > 3 and go < 20 then 1 else 0, 0.3) -- slow enough that setting off and stopping pass it by
	B.air = toward(B.air, if B.up > 0 then 1 else 0, 0.09)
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

local function step(rawDt: number)
	local dt = math.min(rawDt, MAX_DT)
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
	local still = State ~= nil and State.Settings.ReducedMotion == true
	local burst = burstPending and not still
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
			if root and (root.Position - camPos).Magnitude <= RANGE then
				local tierNum = math.clamp(tonumber(plr:GetAttribute("EquippedWingTier")) or 1, 1, #STYLE)
				local rig = rigOf(wings, tierNum, plr == me)
				local mode = if still then "still" elseif plr == me then localMode(char, now) elseif plr:GetAttribute("Training") == true then "fly" else otherMode(char)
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
				local was = B.mode -- stepBeat moves it on
				stepBeat(plr, plr == me, st, B, mode, dt, now, root, camPos)
				if plr == me and mode == "fly" then
					State.Beat = B
				end
				local since = if mode == "launch" then now - changedAt
					elseif mode == "train" then now - (tonumber(State and State.TrainFlapAt) or -10)
					else now - B.at
				local bank, long = 0, math.clamp(rawDt, 0.001, 0.1)
				if hrp and hrp:IsA("BasePart") then
					if mode == "hub" or B.hub > 0 then
						stepHub(B, rig.body, char, hrp, plr == me, mode == "hub", long)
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
				local t0 = now + plr.UserId % 7
				for _, j in rig.joints do
					local L = LAYERS[j.layer]
					local lag = if mode == "launch" or mode == "train" then 0 else L.lag -- one blow: both pairs come down together
					local fi, si, fo, so, hard = target(mode, t0 - lag, since - lag, j.side, bank, st, j.layer == "Bottom", B)
					local gf, gs = if j.seg == "Outer" then fo else fi, if j.seg == "Outer" then so else si
					if st.rise and j.seg == "Inner" and mode ~= "freefall" then
						gf = math.min(gf, st.rise)
					end
					gf *= L.amp
					if j.seg == "Outer" then -- the arms sweep back alike, else the lower wing cuts through the upper one
						gs *= L.amp
					end
					if still then
						j.f, j.vf, j.s, j.vs, j.k, j.vk = 0, 0, 0, 0, 0, 0
					else
						local sp = SPRING[j.seg]
						if burst and plr == me and j.seg == "Inner" then
							j.vk += BURST * L.amp
						end
						if mode == "hub" then
							local soft = HUB_SPRING[j.seg]
							j.f, j.vf = springExact(j.f, j.vf, gf, soft.w, soft.z, long)
							j.s, j.vs = springExact(j.s, j.vs, gs, soft.w, soft.z, long)
						else
							local w = sp.w * (hard or 1)
							j.f, j.vf = springStep(j.f, j.vf, gf, w, sp.z, dt)
							j.s, j.vs = springStep(j.s, j.vs, gs, w, sp.z, dt)
						end
						j.k, j.vk = springStep(j.k, j.vk, 0, sp.w, sp.z, dt)
					end
					local fB, sB, twist = 0, 0, 0
					if (B.w > 0 or B.low > 0.01) and not still then
						fB, sB, twist = beatOf(st, B, L.lag, j.seg == "Outer", now)
						fB *= L.amp
					end
					local kick = math.min(j.k, math.max(0, (st.top or 90) * L.amp - j.f - fB)) -- a ring's: up to where the two sides meet
					local hung = B.hub > 0 and j.seg == "Inner" and not still
					local away, turn = Vector3.zero, 0
					if hung then
						away = FLOAT * (B.off * j.at - j.at)
						local most = if j.side * B.lag > 0 then math.clamp((st.fold or 50) - j.s, 1, TURN.back) else TURN.fore
						turn = B.hub * most * math.tanh(TURN.share * j.side * math.deg(B.lag) / most)
					end
					local f, s = math.rad(j.f + kick + (if j.seg == "Inner" then math.min(B.ruffle, st.rise or 90) else 0) + away.Y), math.rad((if j.seg == "Inner" then math.min(j.s + sB + turn, st.fold or 50) else j.s + sB) + away.Z)
					local cf = CFrame.Angles(0, -j.side * s, 0) * CFrame.Angles(0, 0, j.side * f)
					if hung then
						cf = B.hang * cf
					end
					if fB ~= 0 or twist ~= 0 then
						cf = CFrame.fromAxisAngle(STROKE, j.side * math.rad(fB)) * cf * CFrame.Angles(math.rad(twist), 0, 0)
					end
					j.m.Transform = cf
				end
				for _, spn in rig.spins do
					spn.m.Transform = if mode == "still" then CFrame.new() else CFrame.Angles(0, 0, now * spn.speed)
				end
				local on = mode == "fly" or mode == "launch"
				local rate = if mode == "launch" or (mode == "fly" and since < 0.4) then 140 elseif st.kind == "jet" and B.phase < 0.15 then 160 else 60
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
					end
				end
				-- Wing Workshop effects: which ones this player shows (re-read twice a second), then their moments
				if now >= rig.fxAt then
					rig.fxAt = now + 0.5
					local list = WorkshopFx.For(plr, tierNum, FXKit.calm(State))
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
					-- Halo Wake: a Star Ring. Own: the pickup. Another player: their FlightCharge going up (the server adds to it
					-- per ring). shortcut: once a flight's charge is full, another player's later rings show no Halo Wake
					-- until a dash empties it; a per-ring attribute from FlightServer would cover every ring.
					local charge = if plr == me then 0 else tonumber(plr:GetAttribute("FlightCharge")) or 0
					if ((plr == me and ringNow) or charge > rig.charge) and WorkshopFx.Ring(wings) then
						fxSound(B, "HaloWake", plr == me, root, camPos, now)
					end
					rig.charge = charge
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
			state.Signals.FlightStateChanged:Connect(function(_new: string, old: string)
				lastState = old
				changedAt = os.clock()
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
