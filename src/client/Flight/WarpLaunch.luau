--!strict
-- WarpLaunch (owner, 2026-12-25: "how do we speed it up so that when users reach like zone 14 they dont spend 1 min getting there"):
-- the way over the sections he knows, to just before the one his wings reach (FlightServer picks the place, LuckMath.WarpStart).
-- FlightClient calls Step every frame while State.Run.WarpTo is set, and Guard on every other flight. From 2026-12-27 to 2027-01-01 block
-- clouds hid it until the goal had loaded ("just stuck in the cloud cutscene for like 20 seconds": on a first visit no section was ever ready, so the
-- takeoff film, 6.7 s of clouds here and 4.7 s more of them in Guard came one behind the other). Now it is a dash "like the flash where you speed
-- through the earlier sections": he streaks through the real sections, each in the same part of LuckMath.WARP_SECONDS, whether it is 2 or 14. What
-- the map cannot load that fast is not missed: a tunnel of light rides with him, in the colours of the section he is in, which come from ahead; the
-- world takes on each section's light, and at every gate its picture in the row at the top bursts into light (DynamicHUDController's dash: the distance
-- races up there in the stamina bar's place; the dash costs no stamina). The goal is fetched from the moment he can start (Systems/SectionAhead); if it is not
-- whole yet, the last part of the dash takes longer, by LuckMath.WARP_WAIT seconds at the very most. He never stops, and nothing covers the screen.
--   bars     long blocks of light that race past at his sides
--   walls    a tube of Beams round them, streaks of blocks (vfx_dash_strip); thicker where the section itself is not here
--   ribbons  from his back past the lens
--   boom     he bursts into light as he shoots off (the biggest wings are not drawn for a tenth of a second just then: the engine, not found why)
-- All of it is built once, moves with one part and one BulkMoveTo, and is half as much on a phone and in Performance Mode.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CorridorMath = require(Shared:WaitForChild("CorridorMath") :: ModuleScript) :: any
local LuckMath = require(Shared:WaitForChild("LuckMath") :: ModuleScript) :: any
local PerfStats = require(Shared:WaitForChild("PerfStats") :: ModuleScript) :: any
local ZonesConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig")) :: any
local Flight = script.Parent :: any
local CloudCover = require(Flight.Parent:WaitForChild("UI"):WaitForChild("CloudCover")) :: any
local SectionReady = require(Flight:WaitForChild("SectionReady")) :: any
local LightingFx = require(Flight:WaitForChild("LightingFx")) :: any
local EventSky = require(Flight:WaitForChild("EventSky")) :: any
local FXKit = require(Flight:WaitForChild("FXKit")) :: any

local WarpLaunch = {}

local SECONDS, MORE = LuckMath.WARP_SECONDS, LuckMath.WARP_WAIT
local LATE = 0.7 -- the share of the dash after which it slows down for a goal that is not whole yet
local OPENS, CLEARS = 0.3, 0.5 -- seconds the tunnel takes to close round him, and to open
local LIGHT = 0.34 -- seconds between two lights of the world: with 14 sections not each has its own, or it would flicker
local BOOM = 0.08 -- and between two ticks

------------------------------------------------------------------------------------------------ the tunnel

local BARS, WALLS, RIBBONS = 36, 8, 4
local FRONT, BACK = -560, 90 -- where a bar comes in and goes out, studs behind him
local RUSH = 900 -- studs a second
local RADIUS = 78 -- of the tube

type Bar = { x: number, y: number, z: number, v: number, tone: number }
local hub: BasePart? = nil
local parts: { BasePart } = {}
local bars: { Bar } = {}
local cfs: { CFrame } = {}
local walls: { Beam } = {}
local ribbons: { { b: Beam, far: Attachment, x: number, y: number, w: number } } = {}
local tones: { Color3 } = { Color3.new(1, 1, 1), Color3.new(1, 1, 1), Color3.new(1, 1, 1) } -- of the section he is in
local boom: { ParticleEmitter } = {}
local THIN: { NumberSequence }, THICK: { NumberSequence } = {}, {} -- the walls from gone to there, made once
local STEPS = 12
local power, shownPower, thick, bound = 0, -1, false, false
local owner: any = nil -- the run it is out for
local lean = { Name = "skyShot", W = 0 } -- TakeoffFilm's pose: shot like an arrow

local function still(p: BasePart)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
end

-- It is built once, in the hub, and then waits high over the map: put into the world at the first frame of a dash, its blocks took the wings with an outline
-- (Flight/WorkshopFx) out of the picture for a tenth of a second.
local REST = CFrame.new(0, 6000, 0)
local function light(on: boolean)
	for _, w in walls do
		w.Enabled = on
	end
	for _, r in ribbons do
		r.b.Enabled = on
	end
end
local function away()
	light(false)
	if hub then
		hub.CFrame = REST
		for i in cfs do
			cfs[i] = REST
		end
		workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

local function build()
	if hub then
		return
	end
	local h = Instance.new("Part")
	h.Name, h.Size, h.Transparency = "WarpTunnel", Vector3.one, 1
	still(h)
	hub = h
	local less = FXKit.Phone or FXKit.low()
	local rng = Random.new(5)
	for i = 1, if less then BARS // 2 else BARS do
		local p = Instance.new("Part")
		local wide = rng:NextNumber(0.5, 1.5)
		p.Name, p.Material, p.Size = "Bar", Enum.Material.Neon, Vector3.new(wide, wide, rng:NextNumber(50, 150))
		still(p)
		p.Parent = h
		local a, far = (i * 0.618 % 1) * 2 * math.pi, rng:NextNumber(25, 46)
		parts[i], cfs[i] = p, CFrame.identity
		bars[i] = { x = math.cos(a) * far * 1.5, y = math.sin(a) * far, z = rng:NextNumber(FRONT, BACK), v = rng:NextNumber(0.8, 1.25), tone = (i - 1) % 3 + 1 }
	end
	local function spot(at: Vector3, axis: Vector3, up: Vector3): Attachment
		local a = Instance.new("Attachment")
		a.CFrame = CFrame.fromMatrix(at, axis, up)
		a.Parent = h
		return a
	end
	local strip = FXKit.tex("vfx_dash_strip")
	local n = if less then 6 else WALLS
	for i = 1, if strip then n else 0 do
		local a = (i - 0.5) / n * 2 * math.pi
		local out, side = Vector3.new(math.cos(a), math.sin(a), 0), Vector3.new(-math.sin(a), math.cos(a), 0) -- (a Beam is wide along its attachments' up)
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1 = spot(out * RADIUS + Vector3.new(0, 0, BACK), -Vector3.zAxis, side), spot(out * RADIUS * 0.9 + Vector3.new(0, 0, 2 * FRONT), -Vector3.zAxis, side)
		b.Width0 = 2 * RADIUS * math.tan(math.pi / n) * 1.04
		b.Width1 = b.Width0 * 0.9
		b.Texture, b.TextureMode, b.TextureLength, b.TextureSpeed = strip :: string, Enum.TextureMode.Wrap, 300, -3.2 - 0.5 * (i % 3)
		b.LightEmission, b.LightInfluence, b.FaceCamera, b.Segments = 0.5, 0, false, 1
		b.Parent = h
		walls[i] = b
	end
	for i = 1, if FXKit.T.beamSoft then (if less then 2 else RIBBONS) else 0 do
		local x, y = if i % 2 == 1 then -1 else 1, if i <= 2 then -1 else 0.75
		local b = Instance.new("Beam")
		local far = spot(Vector3.new(30 * x, 17 * y, 62), Vector3.zAxis, Vector3.yAxis)
		b.Attachment0, b.Attachment1 = spot(Vector3.new(1.3 * x, 0.5 * y, 2), Vector3.zAxis, Vector3.yAxis), far
		b.CurveSize0, b.CurveSize1 = 16, 10
		b.Texture, b.TextureMode, b.TextureLength, b.TextureSpeed = FXKit.T.beamSoft, Enum.TextureMode.Wrap, 40, -6
		b.LightEmission, b.LightInfluence, b.FaceCamera, b.Segments = 1, 0, true, 12
		b.Parent = h
		ribbons[i] = { b = b, far = far, x = 30 * x, y = 17 * y, w = 3.4 }
	end
	for i, tex in { FXKit.T.glow or false, FXKit.T.flare or false } do
		if tex then
			table.insert(boom, FXKit.emitter(h, { tex = tex, life = NumberRange.new(0.24), size = FXKit.seq(if i == 1 then { 17, 25, 29 } else { 14, 40 }),
				alpha = FXKit.seqT({ 0, 0.1, 0.45, 0.2, 1, 1 }), light = 1, zoff = 5, locked = true, rot = NumberRange.new(0), name = "Boom" }))
		end
	end
	for i = 0, STEPS do
		local u = i / STEPS
		THIN[i] = FXKit.seqT({ 0, 1 - 0.34 * u, 0.5, 1 - 0.34 * u, 1, 1 }) -- it fades into the distance
		THICK[i] = FXKit.seqT({ 0, 1 - 0.9 * u, 0.6, 1 - 0.9 * u, 1, 1 - 0.3 * u })
	end
	away()
	h.Parent = workspace
end

local function bright(c: Color3): Color3 -- the colour as light: as bright as it gets
	local h, s = c:ToHSV()
	return Color3.fromHSV(h, s, 1)
end

-- the colours of a section: the bars that come in from now on wear them, the walls and ribbons at once
local function wear(z: number)
	local zone = ZonesConfig.List[z]
	local a, b = bright(zone.Colors.Accent), bright(zone.Colors.Sky)
	tones[1], tones[2], tones[3] = a:Lerp(Color3.new(), 0.25), b:Lerp(Color3.new(), 0.25), Color3.new(1, 1, 1):Lerp(a, 0.7) -- (a full colour in Neon burns out to white)
	local cs = ColorSequence.new(a, b)
	for _, w in walls do
		w.Color = cs
	end
	for _, r in ribbons do
		r.b.Color = cs
	end
	thick = not SectionReady.Here(z)
	shownPower = -1
end

local function draw(dt: number)
	local State = owner.State
	local r = owner.Run
	local on = State.Run == r and r.WarpTo ~= nil and not r.WarpOpens
	power = math.clamp(power + (if on then dt / OPENS else -dt / CLEARS), 0, 1)
	local k = power * power * (3 - 2 * power)
	State.Dash = k -- CameraController's lens
	local char = Players.LocalPlayer.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	lean.W = k
	if power <= 0 or not root or not hub then
		State.Dash, bound = nil, false
		if State.FilmPose == lean then
			State.FilmPose = nil
		end
		away()
		RunService:UnbindFromRenderStep("ConstellationWarp")
		return
	end
	local p = root.Position
	local F = CFrame.lookAlong(p, CorridorMath.DIR, CorridorMath.UP)
	hub.CFrame = F
	local open = 1 + 2.2 * (1 - k) -- they close in on him, and open again
	local span = BACK - FRONT
	for i, b in bars do
		local z = b.z + RUSH * b.v * dt
		if z > BACK then
			z = FRONT + (z - BACK) % span
			parts[i].Color = tones[b.tone]
		end
		b.z = z
		cfs[i] = F * CFrame.new(b.x * open, b.y * open, z)
	end
	workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	local t = os.clock()
	for i, rib in ribbons do
		rib.far.Position = Vector3.new(rib.x + 5 * math.sin(t * 7 + i * 1.7), rib.y + 4 * math.cos(t * 9 + i * 2.3), 62)
	end
	local step = math.floor(k * STEPS + 0.5)
	if step ~= shownPower then
		shownPower = step
		for _, w in walls do
			w.Transparency = (if thick then THICK else THIN)[step]
		end
		for _, rib in ribbons do
			rib.b.Width0, rib.b.Width1 = 0.5 * k, rib.w * k
		end
	end
end

local function out(State: any, r: any, z: number)
	build()
	owner = { State = State, Run = r }
	wear(z)
	for i, b in bars do
		parts[i].Color = tones[b.tone]
	end
	light(true)
	local char = Players.LocalPlayer.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root and hub then
		hub.CFrame = CFrame.lookAlong(root.Position, CorridorMath.DIR, CorridorMath.UP)
		for i, e in boom do
			e.Color = ColorSequence.new(Color3.new(1, 1, 1), tones[i])
			e:Emit(1)
		end
	end
	State.FilmPose = lean
	if not bound then
		bound = true
		RunService:BindToRenderStep("ConstellationWarp", Enum.RenderPriority.Camera.Value, PerfStats.Wrap("Warp", draw)) -- he has moved (FlightClient), the lens has not
	end
end

task.delay(8, function() -- it stands, and its picture is here, before the first dash
	build()
	local strip = FXKit.tex("vfx_dash_strip")
	if strip then
		FXKit.load({ strip })
	end
end)

------------------------------------------------------------------------------------------------ the way

-- (tools/warp_way_test.py flies all of this part without Studio)
-- q = the section and how much of it lies behind him: every section takes the same time, however long it is
local function placeOf(q: number): number
	local z = math.clamp(math.floor(q), 1, #ZonesConfig.List)
	local zone = ZonesConfig.List[z]
	return zone.StartS + (q - z) * (zone.EndS - zone.StartS)
end
local function shareAt(s: number): (number, number)
	local z = ZonesConfig.ZoneAt(s)
	local zone = ZonesConfig.List[z]
	return z + (s - zone.StartS) / (zone.EndS - zone.StartS), zone.EndS - zone.StartS
end

-- u = 0 .. 1 of the dash, from section share q0 to q1; m0, m1 = how fast he comes in and goes out, so that it joins his own flight at both ends
function WarpLaunch.Way(u: number, q0: number, q1: number, m0: number, m1: number): number
	local u2, u3 = u * u, u * u * u
	return q0 * (2 * u3 - 3 * u2 + 1) + m0 * (u3 - 2 * u2 + u) + q1 * (3 * u2 - 2 * u3) + m1 * (u3 - u2)
end

-- how fast the clock of a dash of `long` seconds runs: 1, or so slow after LATE that the rest of it takes MORE seconds longer
function WarpLaunch.Rate(u: number, ready: boolean, long: number): number
	local rest = (1 - LATE) * long
	return if ready or u < LATE then 1 else rest / (rest + MORE)
end

-- a dash from s to goal by someone who flies at v
local function plan(s: number, goal: number, v: number): any
	local q0, long0 = shareAt(s)
	local q1, long1 = shareAt(goal)
	local long = math.clamp((goal - s) / (3 * v), 0.5 * SECONDS, SECONDS) -- a short way is no slower than three times his own flight
	local most = 3 * (q1 - q0) -- steeper than that and he would fly back on the way
	return { U = 0, Rate = 1, Long = long, Q0 = q0, Q1 = q1, M0 = math.min(v * long / long0, most), M1 = math.min(v * long / long1, most) }
end

-- dt seconds of it; ready = the goal is whole. Returns the section share he is at
function WarpLaunch.Tick(W: any, dt: number, ready: boolean): number
	W.Rate += (WarpLaunch.Rate(W.U, ready, W.Long) - W.Rate) * (1 - math.exp(-10 * dt))
	W.U = math.min(1, W.U + dt * W.Rate / W.Long)
	return WarpLaunch.Way(W.U, W.Q0, W.Q1, W.M0, W.M1)
end

-- the corridor distance this frame, and whether he is there
function WarpLaunch.Step(State: any, r: any, s: number, dt: number): (number, boolean)
	local now = os.clock()
	local W = r.Warp
	if not W then
		W = plan(s, r.WarpTo, r.MaxSpeed)
		W.Zone, W.To, W.Lit, W.Boomed = ZonesConfig.ZoneAt(s), ZonesConfig.ZoneAt(r.WarpTo), now, 0
		r.Warp = W
		out(State, r, W.Zone)
		State.PlaySfx("LaunchWhoosh", { Pitch = 0.8 })
		State.PlaySfx("WhooshBig", { Volume = 0.34 })
	end
	local ready = SectionReady.Is(W.To) and SectionReady.Is(math.min(W.To + 1, #ZonesConfig.List)) -- he comes out just before the goal's gate and sees into it
	local q = WarpLaunch.Tick(W, dt, ready)
	if W.U > 0.15 and not W.Sky then -- the goal's sky, behind the streaks: the engine needs over half a second to light the world by a new one
		W.Sky = true
		EventSky.SetSection(W.To, true)
	end
	local z = math.min(math.floor(q), W.To)
	if z > W.Zone then -- through a gate
		W.Zone = z
		if now - W.Boomed > BOOM then
			W.Boomed = now
			State.PlaySfx("TimingTick", { Volume = 0.6, Pitch = 0.9 + 0.05 * z }) -- as its picture bursts into light (DynamicHUDController), each higher than the last
			State.Signals.CameraShake:Fire(0.5, 0.25)
		end
		if now - W.Lit > LIGHT or z == W.To then
			W.Lit = now
			wear(z)
			LightingFx.TweenTo(ZonesConfig.List[z].Air, LIGHT)
		end
	end
	if not r.WarpOpens and W.U > 1 - 0.8 * CLEARS / W.Long and (ready or W.U >= 1) then
		r.WarpOpens = true
		State.PlaySfx("DiveWhoosh", { Volume = 0.5, Pitch = 1.3 })
	end
	local there = W.U >= 1
	if there and not ready then -- it has had its time: no clouds on top of it
		r.Guarded = true
	end
	return if there then math.max(s, r.WarpTo) else math.max(s, placeOf(q)), there
end

-- A flight on his own wings (owner, 2026-12-28: "if your speed becomes fast enough the map doesnt load in time ... it could be visual or
-- hardware"): the sections his wings reach are fetched while he stands in the hub, but a slow line may not be done when he is there. Then
-- a gust of wind (CloudCover.Wind) goes over the picture before the section comes into sight, for BLIND seconds at most, and once a flight (2027-01-01: it was
-- clouds, they waited for every picture of the section too, and came again at the next gate). Not under a film. Section 1 is seen from the hub.
local SIGHT, SOON, BLIND = 350, 1, 1 -- studs and seconds before its gate; seconds it covers at most
function WarpLaunch.Guard(State: any, r: any, s: number)
	local zone = ZonesConfig.ZoneAt(s + math.max(SIGHT, SOON * r.MaxSpeed))
	if zone < 2 or zone == r.Asked or r.Guarded then
		return
	end
	r.Asked = zone
	local me = Players.LocalPlayer
	if SectionReady.Here(zone) or CloudCover.Covered() or me:GetAttribute("FilmName") then
		return
	end
	r.Guarded = true
	task.spawn(function()
		State.PlaySfx("LaunchWhoosh", { Pitch = 0.8 })
		CloudCover.Look(ZonesConfig.List[zone].Colors.Accent)
		CloudCover.Wind(true)
		CloudCover.Close()
		local t0 = os.clock()
		while State.Run == r and not SectionReady.Here(zone) and os.clock() - t0 < BLIND and not me:GetAttribute("FilmName") do
			task.wait()
		end
		CloudCover.Open()
		CloudCover.Look()
	end)
end

return WarpLaunch
