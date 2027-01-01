--!strict
-- EventArrival (client, 2026-12-21, owner: "remake most if not all of the animations", "bonus vfx in places other games
-- normally dont have"): how a Major Sky Event comes in over the real world, while the player goes on playing.
--   Solar    the light is drawn into one point up the flight path, which beats three times and bursts into the painted sun with
--            arcs of fire; a wall of gold light sweeps over the land and through the player, embers fall
--   Storm    thunderheads close the sky, strikes light them up, a held breath; then a thunderbolt is thrown down out of the
--            sky and tears them open, lightning stands in the gap and the front of the rain runs over the land
--   Eclipse  a black moon slides over a white sun and takes the colours with it; one last bead of light, then the corona
--            opens and dusk sweeps over the land
--   Frost    Boreas, the mighty and friendly north wind, tumbles in out of the sky, fills his cheeks with clouds and leaves and
--            blows: a white wave runs over the land. He stays for the whole visit (M.Boreas, below), snow falls and the lawns are white
-- While it draws near, the air takes its colour and thins out, and the sky round it goes dark: against the bright day neither the
-- light nor the clouds nor the moon could be seen.
-- Flight/EventSky calls Play(id, o) and hands over: State, Tint (its ColorCorrectionEffect), Look (the event's grade), Sky() (the
-- painted sky, asked for just before the hit), Swap() (its light and air as well, at the hit, HIT[id] seconds in), Alive() (false = stop now) and Done(swapped). Nothing here is solid or takes the camera: lights ride with it, 1,600 studs out behind all scenery.
-- In the hub Cine/EventFilm is the camera for it, and Clock() its second: slowed down with the film, on without it once it is over;
-- of what a skip jumps over only the cues marked `true` happen. A film may leave out Leap seconds of it at one of its cuts: the hit comes that much sooner.
-- Not during another film, or for someone who joins later: EventSky dips the light for those.
local ContentProvider = game:GetService("ContentProvider")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local FXKit = require(script.Parent:WaitForChild("FXKit", 10) :: ModuleScript) :: any
local LightingFx = require(script.Parent:WaitForChild("LightingFx", 10) :: ModuleScript) :: any
local SkyMotion = require(script.Parent:WaitForChild("SkyMotion", 10) :: ModuleScript) :: any
local WorldConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorldConfig") :: ModuleScript) :: any
local PerfStats = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("PerfStats") :: ModuleScript) :: any
local T = FXKit.T
local V, RGB = Vector3.new, Color3.fromRGB

local M = {}
M.HIT = { Solar = 3.9, Storm = 3.8, Eclipse = 4, Frost = 4 } :: { [string]: number }
local LAST = 11 -- seconds, the falling embers and the rain included
local STEP = "ConstellationEventArrival"
local FAR = 1600
local SUN = V(0, 0.466, -1).Unit -- where tools/section_sky.py paints the sun and the black sun (event_sky.HERO)
local MOON = SUN
local MOON_DEG = 21 -- how wide the black sun is
local HORIZON = V(0, 0.05, -1).Unit
local AIR: { [string]: { [string]: any } } = { -- until the hit; then it is EventSky's ATMO
	Solar = { AtmosphereDensity = 0.1, AtmosphereColor = RGB(206, 140, 88), AtmosphereDecay = RGB(140, 76, 48) },
	Storm = { AtmosphereDensity = 0.14, AtmosphereColor = RGB(58, 46, 98), AtmosphereDecay = RGB(30, 24, 64) },
	Eclipse = { AtmosphereDensity = 0.08, AtmosphereColor = RGB(64, 58, 104), AtmosphereDecay = RGB(28, 24, 58) },
	Frost = { AtmosphereDensity = 0.09, AtmosphereColor = RGB(164, 200, 246), AtmosphereDecay = RGB(104, 150, 220) },
}
local WALL = { From = -1500, To = 900, Speed = 1250, Wide = 2600, High = 420 } -- studs, from up the flight path over the hub and past it

local function seg(t: number, a: number, b: number): number
	return math.clamp((t - a) / (b - a), 0, 1)
end
local function out(u: number): number
	return 1 - (1 - u) ^ 3
end
local function smooth(u: number): number
	return u * u * (3 - 2 * u)
end
local function beat(t: number, at: number): number -- a heartbeat: up fast, down slowly
	local u = seg(t, at, at + 0.5)
	return if u < 0.25 then u / 0.25 else (1 - (u - 0.25) / 0.75) ^ 2
end

-- `x` degrees to the right of a direction and `y` above it
function M.Aim(dir: Vector3, x: number, y: number): Vector3
	local right = dir:Cross(Vector3.yAxis).Unit
	return (dir + right * math.tan(math.rad(x)) + right:Cross(dir) * math.tan(math.rad(y))).Unit
end
local aim = M.Aim
local function sky(x: number, y: number): Vector3 -- degrees right of the flight path, degrees up
	return (CFrame.Angles(0, -math.rad(x), 0) * CFrame.Angles(math.rad(y), 0, 0)).LookVector
end
local HIM = sky(0, 14) -- where Boreas comes from: any higher and a player's own camera cuts it off
M.DIR = { Solar = SUN, Storm = aim(HORIZON, 0, 17), Eclipse = MOON, Frost = HIM } :: { [string]: Vector3 } -- where to look for it

local function ghost(r: any, name: string, size: Vector3): Part
	local p = Instance.new("Part")
	p.Name, p.Size, p.Transparency = name, size, 1
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Parent = r.folder
	return p
end

-- a light in the sky: a picture, or without one a plain disc. show() sets it every frame: its direction, how many degrees across
-- it is, how clear (1 = gone), how much lower than wide, and its turn
local function light(r: any, image: string?, color: Color3, bright: number, nearer: number?): any
	local p = ghost(r, "Light", Vector3.one)
	local g = Instance.new("BillboardGui")
	g.LightInfluence, g.Brightness, g.Enabled, g.ClipsDescendants = 0, bright, false, false
	g.Adornee = p
	local im: any
	if image then
		im = Instance.new("ImageLabel")
		im.Image, im.ImageColor3 = image, color
		im.BackgroundTransparency = 1
	else
		im = Instance.new("Frame")
		im.BackgroundColor3, im.BorderSizePixel = color, 0
		local round = Instance.new("UICorner")
		round.CornerRadius = UDim.new(0.5, 0)
		round.Parent = im
	end
	im.Size = UDim2.fromScale(1, 1)
	im.Parent = g
	g.Parent = p
	local s = { part = p, gui = g, im = im, prop = if image then "ImageTransparency" else "BackgroundTransparency", far = FAR - (nearer or 0), dir = SUN }
	table.insert(r.lights, s)
	return s
end
local function show(s: any, dir: Vector3, deg: number, clear: number, low: number?, turn: number?)
	local on = clear < 0.99 and deg > 0.05
	if s.gui.Enabled ~= on then
		s.gui.Enabled = on
	end
	if on then
		local studs = 2 * s.far * math.tan(math.rad(math.min(deg, 140) / 2))
		s.dir = dir
		s.gui.Size = UDim2.fromScale(studs, studs * (low or 1))
		s.im[s.prop] = clear
		s.im.Rotation = turn or 0
	end
end

-- one picture of a sheet: { sheet, x, y, wide, high }, mirrored or not; .low = how much lower than wide it is
local function piece(r: any, art: { any }, bright: number, nearer: number, mirrored: boolean): any
	local s = light(r, FXKit.tex(art[1]) or "", Color3.new(1, 1, 1), bright, nearer)
	s.im.ImageRectOffset = Vector2.new(art[2] + (if mirrored then art[4] else 0), art[3])
	s.im.ImageRectSize = Vector2.new(if mirrored then -art[4] else art[4], art[5])
	s.low = art[5] / art[4]
	return s
end

-- a wall of light across the whole land, bulging towards the player; it runs from the horizon over the hub and away behind
local function wall(r: any, image: string?, color: ColorSequence, high: number, clear: number, glow: number, lag: number): any
	local p = ghost(r, "Wall", Vector3.one)
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	local up = CFrame.Angles(math.rad(90), 0, 0) -- a beam is as wide as its attachments' Z axis: it stands upright (a beam that turns to the camera folds over itself at this size)
	a0.CFrame = CFrame.new(-WALL.Wide / 2, 0, 0) * CFrame.Angles(0, math.rad(-32), 0) * up
	a1.CFrame = CFrame.new(WALL.Wide / 2, 0, 0) * CFrame.Angles(0, math.rad(32), 0) * up
	a0.Parent, a1.Parent = p, p
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = a0, a1
	b.CurveSize0, b.CurveSize1 = WALL.Wide * 0.35, WALL.Wide * 0.35
	b.FaceCamera, b.Segments = false, 20
	b.Width0, b.Width1 = high, high
	b.LightInfluence, b.LightEmission = 0, glow
	b.Color = color
	b.Transparency = FXKit.seq({ 1, clear, clear, clear, 1 })
	if image then
		b.Texture, b.TextureMode, b.TextureLength, b.TextureSpeed = image, Enum.TextureMode.Wrap, 640, 0.15
	end
	b.Enabled = false
	b.Parent = p
	local w = { part = p, beam = b, lag = lag, high = high, ends = { a0, a1 } }
	table.insert(r.walls, w)
	return w
end

local function widen(w: any, g: number) -- g: how much of its size it has
	for i, a in w.ends do
		a.Position = V((i - 1.5) * WALL.Wide * g, 0, 0)
	end
	w.beam.CurveSize0, w.beam.CurveSize1 = WALL.Wide * 0.35 * g, WALL.Wide * 0.35 * g
	w.beam.Width0, w.beam.Width1 = w.high * g, w.high * g
end

-- what falls or rises round the player: a box of air that goes with the camera
local function air(r: any, spec: any): ParticleEmitter?
	if not spec.tex then
		return nil
	end
	spec.shape = Enum.ParticleEmitterShape.Box
	return FXKit.emitter(ghost(r, "Air", V(110, 44, 110)), spec)
end

local function sfx(r: any, key: string, opts: any?)
	r.o.State.PlaySfx(key, opts)
end
local function shake(r: any, size: number, seconds: number)
	r.o.State.Signals.CameraShake:Fire(size, seconds)
end
local function tint(r: any, seconds: number, to: { [string]: any }, style: Enum.EasingStyle?)
	TweenService:Create(r.o.Tint, TweenInfo.new(seconds, style or Enum.EasingStyle.Sine, Enum.EasingDirection.Out), to):Play()
end
-- the light goes out of the world; in flight only half as far, the rings must stay in sight
local function dim(r: any, seconds: number, to: { [string]: any })
	to.Brightness *= r.dark
	tint(r, seconds, to)
end
-- the hit: the event's own sky is there, out of a flash
local function strike(r: any, flash: number, settle: number)
	r.swapped = true
	r.o.Swap()
	r.o.Tint.Brightness = if FXKit.calm() then 0 else flash -- (Reduce Shakes: no flash)
	tint(r, settle, r.o.Look)
end

-- the wall reaches the player: it lights up whoever stands in it
local function pass(r: any, color: Color3, falling: ParticleEmitter?)
	shake(r, 1, 0.5)
	FXKit.kick(1, 0.8, color)
	if falling then
		falling:Emit(math.floor(60 * FXKit.DeviceScale))
	end
	local char = Players.LocalPlayer.Character
	if char then
		local h = Instance.new("Highlight")
		h.Adornee, h.DepthMode = char, Enum.HighlightDepthMode.Occluded
		h.FillColor, h.OutlineColor = color, color
		h.FillTransparency, h.OutlineTransparency = 0.55, 0.1
		h.Parent = r.folder
		TweenService:Create(h, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { FillTransparency = 1, OutlineTransparency = 1 }):Play()
	end
end
local PASS = -WALL.From / WALL.Speed -- seconds from the wall's start to the player

type Cue = { [number]: any } -- { second, what happens, true = a skip does not leave it out }
local PLAN: { [string]: (r: any) -> ({ Cue }, (t: number) -> ()) } = {}

function PLAN.Solar(r: any)
	local hit = M.HIT.Solar
	local GOLD, FIRE = RGB(255, 214, 128), RGB(255, 142, 40)
	local gloom = light(r, T.glow, RGB(52, 20, 14), 1, -60)
	local halo = light(r, T.glow, RGB(255, 176, 74), 2)
	local rays = light(r, FXKit.tex("ui_rays"), RGB(255, 226, 160), 1.5, 10)
	local ring2 = light(r, T.ring, FIRE, 2, 20)
	local ring = light(r, T.ringHd, RGB(255, 236, 190), 3, 30)
	local seed = light(r, T.flare, RGB(255, 240, 206), 4, 40)
	local arcs = {}
	local limb = FAR * math.tan(math.rad(5))
	for i, a in { { 205, 255, 0.1, 1.9 }, { 330, 285, 0.45, 2.5 }, { 160, 118, 0.85, 1.6 }, { 20, 62, 1.15, 1.7 } } do -- from and to (degrees round the sun), start, height
		local p = ghost(r, "Arc", Vector3.one)
		local b = Instance.new("Beam")
		for n = 1, 2 do
			local rad = math.rad(a[n])
			local dir = V(math.cos(rad), math.sin(rad), 0)
			local x = if n == 1 then dir else -dir
			local at = Instance.new("Attachment")
			at.CFrame = CFrame.fromMatrix(dir * limb, x, V(0, 0, 1):Cross(x), V(0, 0, 1))
			at.Parent = p
			if n == 1 then
				b.Attachment0 = at
			else
				b.Attachment1 = at
			end
		end
		b.Texture, b.TextureMode, b.TextureLength, b.TextureSpeed = T.beamSoft or "", Enum.TextureMode.Stretch, 1, 1.4
		b.Color = ColorSequence.new(RGB(255, 244, 206), FIRE)
		b.FaceCamera, b.Segments, b.LightEmission, b.LightInfluence, b.Brightness = true, 24, 1, 0, 3
		b.Enabled = false
		b.Parent = p
		arcs[i] = { part = p, beam = b, from = a[3], high = a[4] * limb }
	end
	wall(r, T.godray, ColorSequence.new(GOLD), WALL.High, 0.25, 1, 0)
	wall(r, T.beamSoft, ColorSequence.new(RGB(255, 246, 220)), 90, 0, 1, 0.03)
	wall(r, T.godray, ColorSequence.new(FIRE), WALL.High * 0.7, 0.45, 1, 0.32)
	r.wallAt = hit + 0.1
	local embers = air(r, { tex = T.ember, life = NumberRange.new(3, 5.5), size = FXKit.seq({ 0, 0.75, 0.5, 0 }, 0.4), alpha = FXKit.fade(0, 0.1, 0.4), color = FXKit.hot(FIRE),
		speed = NumberRange.new(1, 5), accel = V(0, -2.4, 0), spin = NumberRange.new(-60, 60), name = "Embers" })
	return {
		{ 0, function()
			dim(r, hit - 0.5 - r.leap, { Brightness = -0.17, Contrast = 0.12, Saturation = -0.1, TintColor = RGB(255, 226, 194) })
			sfx(r, "RiserReverse", { Land = hit - r.leap })
		end },
		{ 0.8, function()
			sfx(r, "HitSub", { Volume = 0.35 })
			shake(r, 0.25, 0.25)
		end },
		{ 1.7, function()
			sfx(r, "HitSub", { Volume = 0.6 })
			shake(r, 0.4, 0.3)
		end },
		{ 2.7, function()
			sfx(r, "HitSub", { Volume = 0.9 })
			shake(r, 0.6, 0.3)
		end },
		{ hit - 0.3, function()
			dim(r, 0.26, { Brightness = -0.34, Contrast = 0.2, Saturation = -0.3, TintColor = RGB(255, 206, 160) })
		end },
		{ hit, function()
			strike(r, 0.16, 0.9)
			shake(r, 1.8, 0.7)
			sfx(r, "HitBoom")
			sfx(r, "ChoirHit", { Volume = 0.8 })
		end, true },
		{ hit + 0.1 + PASS - 0.25, function()
			sfx(r, "FireWings", { Volume = 0.9 })
		end },
		{ hit + 0.1 + PASS, function()
			pass(r, GOLD, embers)
			if embers then
				embers.Rate, embers.Enabled = 42 * FXKit.DeviceScale, true
			end
		end, true },
		{ LAST - 3.5, function()
			if embers then
				embers.Enabled = false
			end
		end },
	}, function(t: number)
		local k = t - hit
		if k < 0 then
			show(gloom, SUN, 138, 1 - 0.85 * smooth(seg(t, 0.1, 2.4)))
			local deg = (4 + 14 * smooth(seg(t, 0.1, 3)) + 7 * beat(t, 0.8) + 11 * beat(t, 1.7) + 16 * beat(t, 2.7)) * (1 - 0.94 * seg(k, -0.36, -0.06) ^ 2)
			show(seed, SUN, deg * 1.7, 0)
			show(halo, SUN, deg * 1.5, 0.3)
			return
		end
		show(gloom, SUN, 138, 0.15 + 0.85 * seg(k, 0, 0.3))
		show(seed, SUN, 34 + 44 * out(seg(k, 0, 0.4)), seg(k, 0.05, 1))
		show(halo, SUN, 50 + 55 * out(seg(k, 0, 0.5)), 0.3 + 0.7 * out(seg(k, 0.15, 1.4)))
		show(rays, SUN, 60 + 50 * out(seg(k, 0, 1.4)), 0.45 + 0.55 * smooth(seg(k, 0.6, 3)), nil, k * 7)
		show(ring, SUN, 8 + 128 * out(seg(k, 0, 2)), seg(k, 0.5, 2) ^ 2)
		show(ring2, SUN, 6 + 116 * out(seg(k, 0.16, 2.2)), if k < 0.16 then 1 else 0.2 + 0.8 * seg(k, 0.5, 2.1))
		for _, a in arcs do
			local u = seg(k, a.from, a.from + 2.2)
			local on = u > 0 and u < 1
			a.beam.Enabled = on
			if on then
				local high = a.high * math.sin(math.pi * out(u) ^ 1.2)
				a.beam.CurveSize0, a.beam.CurveSize1 = high, high
				a.beam.Width0, a.beam.Width1 = 34 * (1 - 0.5 * u), 34 * (1 - 0.5 * u)
				a.beam.Transparency = NumberSequence.new(seg(u, 0.55, 1))
				local at = r.at + SUN * (FAR - 50)
				a.part.CFrame = CFrame.lookAt(at, r.at)
			end
		end
	end
end

-- { sheet, x, y, wide, high }: thunderheads of blocks (tools/art/ui_block_clouds.py storm), the light on their right side
local BANK, TOWER = { "sky_storm_a", 8, 8, 820, 416 }, { "sky_storm_a", 8, 440, 533, 484 }
local ROLL, SHELF = { "sky_storm_b", 8, 8, 718, 275 }, { "sky_storm_b", 8, 300, 749, 178 }
local THUNDERHEADS = { -- what closes the sky: picture, degrees right of the flight path, degrees up, degrees wide, how near
	{ SHELF, -4, 41, 44, 4 }, { ROLL, 14, 44, 38, 5 }, { ROLL, -22, 43, 36, 5 }, { TOWER, 1.5, 33, 17, 8 }, { BANK, -12, 30.5, 25, 10 },
	{ BANK, 14, 31, 26, 10 }, { TOWER, -23, 34, 18, 12 }, { TOWER, 26, 36, 20, 12 }, { ROLL, -4, 26, 20, 14 }, { ROLL, 8, 25.5, 18, 16 },
	{ BANK, 62, 24, 62, 6 }, { ROLL, 97, 20, 60, 10 }, { BANK, 132, 24, 62, 6 }, { TOWER, 168, 22, 44, 10 },
	{ BANK, -62, 24, 62, 6 }, { ROLL, -97, 20, 60, 10 }, { BANK, -132, 24, 62, 6 }, { TOWER, -168, 22, 44, 10 },
}

-- the thunderbolt that is thrown, built of blocks like the rest of this world: { from, to } of each row, from its head to its tip
local BOLT = { { 3, 6.2 }, { 2.6, 5.8 }, { 2.2, 5.4 }, { 1.8, 5 }, { 1.4, 4.6 }, { 1.2, 7.2 }, { 3.4, 6.6 }, { 3, 5.7 }, { 2.5, 4.8 }, { 2, 3.9 }, { 1.5, 3 }, { 1, 2.1 }, { 0.6, 1.3 } }
local function thunderbolt(): Model
	local m = Instance.new("Model")
	m.Name = "Thunderbolt"
	local ROW = 2 -- studs
	for side = 0, 1 do -- the gold face and, behind it, its orange side
		for i, row in BOLT do
			local p = Instance.new("Part")
			p.Size = V((row[2] - row[1]) * ROW, ROW, ROW * 1.2)
			p.CFrame = CFrame.new(((row[1] + row[2]) / 2 - 3.8 + 0.5 * side) * ROW, (7 - i - 0.45 * side) * ROW, -1.1 * side * ROW)
			p.Color, p.Material = if side == 0 then RGB(255, 134, 18) else RGB(255, 84, 8), if side == 0 then Enum.Material.Neon else Enum.Material.SmoothPlastic
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
			p.Parent = m
			if side == 0 and i == 6 then
				m.PrimaryPart = p
				local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
				a0.Position, a1.Position = V(0, 1.3, 0), V(0, -1.3, 0) -- a thin wake: it flies away from the lens, so a wide one would cover it
				a0.Parent, a1.Parent = p, p
				local tail = Instance.new("Trail")
				tail.Attachment0, tail.Attachment1 = a0, a1
				tail.Lifetime, tail.FaceCamera, tail.LightEmission, tail.LightInfluence = 0.3, true, 1, 0
				tail.Color = ColorSequence.new(RGB(255, 206, 96), RGB(255, 150, 40))
				tail.Transparency = FXKit.seq({ 0.25, 0.55, 1 })
				tail.WidthScale = FXKit.seq({ 1, 0.5, 0 })
				tail.Parent = p
				local lamp = Instance.new("PointLight")
				lamp.Color, lamp.Range, lamp.Brightness = RGB(255, 214, 120), 60, 7
				lamp.Parent = p
			end
		end
	end
	return m
end

function PLAN.Storm(r: any)
	local hit = M.HIT.Storm
	local DIM, CYAN, PALE = RGB(150, 150, 196), RGB(120, 226, 255), RGB(214, 246, 255)
	local over = M.DIR.Storm
	local gloom = light(r, T.glow, RGB(16, 12, 38), 1, -60)
	local dome = light(r, T.glow, CYAN, 2)
	local ring = light(r, T.ringHd, PALE, 3, 20)
	local flare = light(r, T.flare, PALE, 5, 40)
	local spear = thunderbolt()
	local clouds, bolts = {}, {}
	local rng = Random.new(4)
	for i, h in THUNDERHEADS do
		local c = piece(r, h[1], 1, h[5], h[2] > 0) -- mirrored on the right: the light is always on the side of the strike
		c.x, c.y, c.wide, c.from = h[2], h[3], h[4], rng:NextNumber(0, 0.7)
		clouds[i] = c
	end
	for i = 1, 4 do
		local b = piece(r, { "tier_storm", 5 + 256 * (i - 1), 10, 246, 492 }, 2.5, 18, false)
		b.im.ImageColor3 = PALE
		b.wide, b.at, b.stay = 0, 0, 1
		bolts[i] = b
	end
	local now = 0
	local lit = 0 -- the last strike still glows in the clouds
	local function bolt(i: number, x: number, y: number, wide: number, stay: number)
		local b = bolts[i]
		b.dir, b.wide, b.at, b.stay = sky(x, y), wide, now, stay
		lit = 1
	end
	local function flash()
		if not FXKit.calm() then
			r.o.Tint.Brightness += 0.16
			tint(r, 0.5, { Brightness = -0.2 * r.dark })
		end
	end
	wall(r, T.godray, ColorSequence.new(CYAN), WALL.High, 0.4, 0.8, 0)
	wall(r, T.beamSoft, ColorSequence.new(PALE), 120, 0.1, 1, 0.03)
	r.wallAt = hit + 0.1
	local rain = air(r, { tex = T.rain, life = NumberRange.new(0.4, 0.55), size = FXKit.seq({ 1.7, 1.7 }), alpha = FXKit.fade(0.25, 0.1, 0.8), color = ColorSequence.new(RGB(190, 214, 255)),
		speed = NumberRange.new(84, 104), spread = Vector2.new(3, 3), rot = NumberRange.new(0), light = 0.3, influence = 0.3, orient = Enum.ParticleOrientation.VelocityParallel,
		dir = Enum.NormalId.Bottom, squash = FXKit.seq({ 1.1 }), name = "Rain" })
	return {
		{ 0, function()
			dim(r, 2.2 - r.leap, { Brightness = -0.2, Contrast = 0.16, Saturation = -0.28, TintColor = RGB(214, 214, 255) })
			sfx(r, "StormGust")
			sfx(r, "RiserLong", { Land = 3 - r.leap, Volume = 0.7 })
		end },
		{ 0.95, function()
			bolt(1, 34, 36, 9, 0.5)
			flash()
		end },
		{ 1.2, function()
			sfx(r, "HitThunder1", { Volume = 0.45, Pitch = 0.85 })
			shake(r, 0.3, 0.4)
		end },
		{ 1.9, function()
			bolt(2, -19, 41, 15, 0.5)
			flash()
		end },
		{ 2, function()
			sfx(r, "HitThunder1", { Volume = 0.8 })
			shake(r, 0.8, 0.5)
		end },
		{ 2.75, function() -- far off, without a sound
			bolt(3, 20, 40, 11, 0.4)
		end },
		{ 3.05, function()
			lit = 1.2
			sfx(r, "Hush", { For = 1.2 })
			dim(r, 0.5, { Brightness = -0.3, Contrast = 0.22, Saturation = -0.4, TintColor = RGB(200, 204, 255) })
		end },
		{ hit - 0.5, function()
			spear.Parent = r.folder
			tint(r, 0.12, { Brightness = -0.06 * r.dark }) -- it lights the world it flies through
			sfx(r, "WhooshBig", { Volume = 0.8 })
		end },
		{ hit - 0.3, function()
			tint(r, 0.26, { Brightness = -0.3 * r.dark })
		end },
		{ hit, function()
			spear:Destroy()
			bolt(1, -15, 37, 19, 0.55)
			bolt(2, 14, 38, 21, 0.65)
			bolt(4, 3, 43, 15, 0.45)
			lit = 1.6
			strike(r, 0.14, 0.8)
			shake(r, 2.4, 0.9)
			sfx(r, "HitThunder2")
			sfx(r, "HitBraam", { Volume = 0.7 })
		end, true },
		{ hit + 0.2, function()
			bolt(3, -28, 40, 15, 0.45)
		end },
		{ hit + 0.42, function()
			bolt(1, 27, 40, 17, 0.5)
		end },
		{ hit + 0.85, function()
			bolt(2, -10, 39, 15, 0.45)
		end },
		{ hit + 0.1 + PASS - 0.2, function()
			sfx(r, "WhooshBig")
		end },
		{ hit + 0.1 + PASS, function()
			pass(r, CYAN, nil)
			sfx(r, "RainLoop", { For = LAST - 4, FadeOut = 2, Volume = 0.6, Keep = true })
			if rain then
				rain.Rate, rain.Enabled = 260 * FXKit.DeviceScale, true
			end
		end, true },
		{ LAST - 1.2, function()
			if rain then
				rain.Enabled = false
			end
		end },
	}, function(t: number)
		local k = t - hit
		now = t
		lit = math.max(lit - r.dt * 3, 0)
		local torn = out(seg(k, 0, 1.6)) -- the strike tears them open, away from the light
		for i, c in clouds do
			local u = out(seg(t, c.from, 3))
			local dx, dy = c.x, c.y - 20
			local push = 30 * torn / math.max(math.sqrt(dx * dx + dy * dy), 1)
			local x = c.x * (if math.abs(c.x) < 45 then 2.1 - 1.1 * u else 1) + dx * push -- they close in from the sides and rise
			local y = c.y - 24 * (1 - u) + dy * push
			local wide = c.wide * (0.55 + 0.45 * u) * (1 + 0.012 * math.sin(1.7 * t + i)) * (1 + 0.3 * torn)
			show(c, sky(x, y), wide, if k > 0 then smooth(seg(k, 0.3, 1.6)) else 1 - seg(t, c.from, c.from + 0.5), c.low)
			c.im.ImageColor3 = DIM:Lerp(Color3.new(1, 1, 1), math.min(lit, 1))
			c.gui.Brightness = 1 + 1.3 * lit
		end
		for _, b in bolts do -- one stands, is gone for a moment, stands again and fades
			local u = (t - b.at) / b.stay
			show(b, b.dir, b.wide, if u >= 1 or (u > 0.3 and u < 0.42) then 1 else seg(u, 0.6, 1), b.low)
		end
		show(gloom, over, 139, if k < 0 then 1 - 0.92 * smooth(seg(t, 0.1, 2.2)) else 0.08 + 0.92 * seg(k, 0, 0.6))
		if k < 0 then
			local fly = seg(k, -0.72, 0) -- over the right shoulder, slow at the lens and faster and faster to the horizon
			local at = r.at + V(16, 26, -10):Lerp(over * 940, fly ^ 3.2)
			spear:PivotTo(CFrame.lookAlong(at, over) * CFrame.Angles(0, 0, math.rad(-28)) * CFrame.Angles(0, math.rad(46 - 92 * fly), 0))
			return
		end
		show(flare, over, 34 + 60 * out(seg(k, 0, 0.35)), seg(k, 0.05, 0.9))
		show(dome, over, 46 + 50 * out(seg(k, 0, 0.6)), 0.2 + 0.8 * seg(k, 0.1, 1.4))
		show(ring, over, 10 + 125 * out(seg(k, 0, 1.7)), seg(k, 0.4, 1.7) ^ 2, 0.24)
	end
end

function PLAN.Eclipse(r: any)
	local hit = M.HIT.Eclipse
	local ROSE, VIOLET = RGB(255, 120, 232), RGB(168, 84, 255)
	local WARM = RGB(255, 244, 220)
	local gloom = light(r, T.glow, RGB(30, 16, 70), 1, -60)
	local haze = light(r, T.glow, WARM, 1.5)
	local rays = light(r, FXKit.tex("ui_rays"), ROSE, 2, 10)
	local ring2 = light(r, T.ring, VIOLET, 2, 20)
	local ring = light(r, T.ringHd, RGB(255, 206, 250), 3, 30)
	local sun = light(r, nil, RGB(255, 252, 240), 2.5, 40)
	local moon = light(r, nil, RGB(9, 4, 16), 1, 50)
	local bead = light(r, T.flare, RGB(255, 246, 236), 6, 60)
	wall(r, T.beamSoft, ColorSequence.new(RGB(26, 8, 48)), WALL.High * 1.5, 0, 0, 0)
	wall(r, T.godray, ColorSequence.new(ROSE, VIOLET), WALL.High * 0.8, 0.35, 1, 0.12)
	wall(r, T.beamSoft, ColorSequence.new(RGB(255, 214, 252)), 80, 0.1, 1, 0.14)
	r.wallAt = hit + 0.1
	local embers = air(r, { tex = T.ember, life = NumberRange.new(3, 5.5), size = FXKit.seq({ 0, 0.8, 0.55, 0 }, 0.4), alpha = FXKit.fade(0, 0.1, 0.4), color = FXKit.hot(ROSE),
		speed = NumberRange.new(0.5, 3), accel = V(0, 2.2, 0), spin = NumberRange.new(-40, 40), name = "Embers" })
	return {
		{ 0, function()
			tint(r, 1.4, { Brightness = -0.06 * r.dark, Contrast = 0.1, Saturation = -0.2, TintColor = RGB(226, 228, 255) })
			sfx(r, "RiserLong", { Land = hit, Volume = 0.8 })
		end },
		{ 1.4, function()
			dim(r, hit - 1.7, { Brightness = -0.2, Contrast = 0.18, Saturation = -0.4, TintColor = RGB(206, 200, 255) })
		end },
		{ hit - 0.6, function()
			sfx(r, "CrystalRing", { Volume = 0.9, Over = true }) -- rings through the held breath
			sfx(r, "Hush", { For = 0.9 })
		end },
		{ hit, function()
			strike(r, 0.18, 1.8)
			shake(r, 1.5, 0.9)
			sfx(r, "HitSub")
			sfx(r, "BellToll")
			sfx(r, "ChoirSwell", { Volume = 0.8 })
		end, true },
		{ hit + 0.1 + PASS - 0.25, function()
			sfx(r, "WhooshLow")
		end },
		{ hit + 0.1 + PASS, function()
			pass(r, ROSE, embers)
			if embers then
				embers.Rate, embers.Enabled = 42 * FXKit.DeviceScale, true
			end
		end, true },
		{ LAST - 3.5, function()
			if embers then
				embers.Enabled = false
			end
		end },
	}, function(t: number)
		local k = t - hit
		local slide = 1 - smooth(seg(t, 0.35, hit - 0.35))
		show(moon, aim(MOON, 27 * slide, 17 * slide), MOON_DEG, math.max(1 - seg(t, 0.25, 0.7), seg(k, 0.8, 1.6)))
		show(gloom, MOON, 138, if k < 0 then 1 - 0.8 * smooth(seg(t, 0.8, hit - 0.6)) else 0.2 + 0.8 * seg(k, 0, 0.4))
		if k < 0 then
			-- what is left of the sun turns into a cold glow round the black disc: there he hangs in sight before it opens
			haze.im.ImageColor3 = WARM:Lerp(VIOLET, (1 - slide) ^ 2)
			show(haze, MOON, 74 - 18 * (1 - slide), 0.3 + 0.7 * (1 - seg(t, 0, 0.8)))
			show(ring, MOON, MOON_DEG * 1.19, 1 - 0.6 * (1 - slide) ^ 4)
			show(sun, MOON, MOON_DEG * 0.97, 1 - seg(t, 0, 0.6))
			local gem = seg(k, -0.6, -0.12)
			show(bead, aim(MOON, -8.6, -5.4), (6 + 50 * out(gem)) * (1 - seg(k, -0.1, 0)), if gem > 0 then 0 else 1)
			return
		end
		show(sun, MOON, 0, 1)
		show(bead, MOON, 0, 1)
		haze.im.ImageColor3 = ROSE
		show(haze, MOON, 50 + 50 * out(seg(k, 0, 0.7)), 0.1 + 0.9 * smooth(seg(k, 0.3, 3)))
		show(rays, MOON, 40 + 62 * out(seg(k, 0, 1.5)), 0.15 + 0.85 * smooth(seg(k, 1, 4.4)), nil, -k * 5)
		show(ring, MOON, MOON_DEG + 112 * out(seg(k, 0, 2.1)), seg(k, 0.5, 2.1) ^ 2)
		show(ring2, MOON, MOON_DEG + 100 * out(seg(k, 0.2, 2.5)), if k < 0.2 then 1 else 0.2 + 0.8 * seg(k, 0.6, 2.4))
	end
end

------------------------------------------------------------------------------------------------ Boreas, the north wind

-- A broad, bearded wind spirit with a red scarf (tools/art/boreas.py -> ReplicatedStorage.Assets.FilmSets.Boreas). In the hub he hovers over the
-- left wing of the launch pad; a film sets him down before the player (Boreas.Seat, a place in the world, nil = none). Up the flight path he
-- overtakes the player and then keeps his place in the sky before the camera. Parts are drawn only so far, 500 studs on the lowest quality
-- level (measured 2026-12-24), so he stays within that. PLAN.Frost lets him fly in and blow, EventSky keeps him for the visit (Visit, Leave),
-- Cine/EventFrost asks him to act (Act, At). A pose is a table of numbers, REST with some of them changed; angles in degrees, lengths in
-- studs of his model, which is about 24 high.
local Boreas: any = { Speed = 1 } -- Speed: a film's slow motion is his as well
M.Boreas = Boreas
local HOME = WorldConfig.Hub.LaunchPad + V(-19, 22, -16) -- his middle: clear of the pad's wing, its sign and the sleigh's; his face still in the player's own picture
local SIZE = 0.78 -- studs to one of his model
local AWAY, FAR_SIZE = 420, 3.4 -- up the flight path: studs from the camera, and his size there
local NECK, SHOULDER, HIP, WING, KNOT, TAIL = V(0, 0.8, 0.2), V(5.2, -0.4, -0.3), V(2.5, -8.4, -0.4), V(3, 0.4, 3.6), V(5.2, 0.7, 2.2), 3.1 -- his joints, as in boreas.py
local NOSE, MOUTH = V(0, 4.05, -5.6), V(0, 2.6, -5.3)
-- where an arm points: x away from him, y up, z behind him (ARM = as in the model); longer than 1 = it stretches, his arms are too short for his face
local ARM = V(4.7, -4.2, -1).Unit
local WIDE, UP, LIPS, CHEEKS, GIVE, SNUG, TUMMY, FLUNG = V(0.9, 0.25, 0.3), V(0.9, 0.66, -0.45), V(-0.57, 0.41, -1.21), V(-0.03, 0.47, -0.9), V(0.25, 0.1, -1.1), V(-0.35, -0.1, -0.95), V(-0.25, -0.45, -0.85), V(0.55, -0.35, 0.75)
local SNOW = RGB(172, 188, 214) -- the lawns: brighter than this the hub's light burns them out
local REST = {
	x = 0, y = 0, z = 0, spin = 0, -- how far off his place; head over heels
	lean = 0, roll = 0, nod = 0, turn = 0, tilt = 0, -- his body (lean + = back) and his head (nod + = back)
	eyeX = 0, eyeY = 0, lid = 0, cross = 0, happy = 0, -- where he looks; 1 = shut, squinting at his nose, shut with joy
	laugh = 0, oh = 0, puff = 0, -- his mouth wide open or round, his cheeks full of air
	armR = ARM, armL = ARM, kickR = 0, kickL = 0, -- his arms as ARM, his feet (+ = forward)
	wing = 0, flap = 1, tuck = 0, -- his wings (+ = back) and how fast they beat; 1 = in his scarf up to the nose
}
local AT_ONCE = { x = true, y = true, z = true, spin = true }
local IN_HEAD = { Head = true, Eyes = true, Happy = true, Cheeks = true, Puff = true, Smile = true, Laugh = true, Oh = true }
local IDLE = { "wave", "kiss", "laugh", "kiss", "tuck" }
local him: any = nil -- while he or his snow is here
local lawns: { [BasePart]: Color3 } = {} -- the lawns' own colours, until they have them back

local function mix(p: any, key: string, to: any, w: number)
	p[key] += (to - p[key]) * w
end
local function arms(p: any, to: Vector3, w: number)
	mix(p, "armR", to, w)
	mix(p, "armL", to, w)
end
local function bump(t: number, a: number, b: number): number -- 0, up to 1 half way, 0
	return math.sin(math.pi * seg(t, a, b))
end
local function breatheIn(p: any, w: number)
	mix(p, "puff", 1, w)
	mix(p, "oh", 0.6, w)
	mix(p, "lean", 14, w)
	mix(p, "nod", 8, w)
	mix(p, "wing", 26, w)
	arms(p, WIDE, w)
	p.y += 1.2 * w
end
local function breatheOut(p: any, w: number)
	mix(p, "puff", 0.55, w)
	mix(p, "oh", 1, w)
	mix(p, "happy", 1, w)
	mix(p, "lean", -20, w)
	mix(p, "nod", 10, w)
	mix(p, "kickR", -28, w)
	mix(p, "kickL", -28, w)
	mix(p, "flap", 2, w)
	arms(p, FLUNG, w)
end
local function laugh(p: any, t: number) -- he holds his tummy and kicks
	local w = smooth(seg(t, 0, 0.14)) * (1 - smooth(seg(t, 1.7, 2.3)))
	local ha = math.abs(math.sin(9 * t))
	mix(p, "happy", 1, w)
	mix(p, "laugh", 0.6 + 0.4 * ha, w)
	mix(p, "lean", 9 + 5 * ha, w)
	mix(p, "nod", 4 + 8 * ha, w)
	arms(p, TUMMY, w)
	p.y += 0.7 * ha * w
	p.kickR += 42 * math.sin(13 * t) * w
	p.kickL -= 42 * math.sin(13 * t) * w
end

-- the snow of an act: { where (in him), how big, how clear }; 9 = a flake
local function puffs(h: any, t: number)
	for i = 1, 5 do
		local u = seg(t, 0.09 * i, 0.09 * i + 1.25)
		local a = 2.4 * i
		h.Bits[i] = if u > 0 and u < 1 then { MOUTH + V(math.cos(a) * 5 * u, math.sin(a) * 3 * u - 2 * u, -1 - 30 * out(u)), 0.8 + 2.2 * out(u), 0.1 + 0.9 * u * u } else nil
	end
	local u = seg(t, 0.05, 1.7)
	h.Bits[9] = if u > 0 and u < 1 then { MOUTH + V(2 * math.sin(5 * t), 2.5 * u, -1 - 36 * out(u)), 1.5 + 2.5 * out(u), seg(u, 0.75, 1) } else nil
end
local function splash(h: any, t: number) -- a snowball on his nose; most of it stays there until he laughs it off
	local fall = math.max(t - 0.72, 0)
	h.Bits[1] = if t < 1.6 then { NOSE + V(0.8 * fall, 0.3 - 13 * fall * fall, 0.2), 2.5 * out(seg(t, 0, 0.05)), 0, fall == 0 } else nil
	for i = 2, 8 do
		local a = 0.9 * i
		h.Bits[i] = if t < 1.15 then { NOSE + V(math.cos(a) * 9 * t, (math.sin(a) * 7 + 3) * t - 10 * t * t, -5 * t), (0.8 + 0.1 * (i % 3)) * (1 - seg(t, 0.75, 1.15)), 0 } else nil
	end
end

local GIGGLE = { Volume = 0.8, Pitch = 0.72 } -- a deep one: he is a giant
-- what he can do: how many seconds, (his pose, the second, him), its sounds { second, key, opts }
local ACTS: { [string]: any } = {
	kiss = { 2.6, function(p: any, t: number, h: any) -- he blows a kiss of snow
		local away = smooth(seg(t, 0.72, 0.95)) * (1 - smooth(seg(t, 1.6, 2.2)))
		mix(p, "armR", LIPS, smooth(seg(t, 0, 0.45)))
		mix(p, "armR", GIVE, smooth(seg(t, 0.72, 0.95)))
		mix(p, "armR", ARM, smooth(seg(t, 1.6, 2.2)))
		mix(p, "happy", 1, math.max(bump(t, 0.2, 0.8), away))
		mix(p, "oh", 0.7, smooth(seg(t, 0.2, 0.4)) * (1 - smooth(seg(t, 1.1, 1.3))))
		p.tilt += 8 * away
		p.lean -= 8 * away
		puffs(h, t - 0.7)
	end, { { 0.7, "BreathPuff", { Volume = 0.3, Pitch = 1.35 } } } },
	wave = { 2.4, function(p: any, t: number)
		local w = smooth(seg(t, 0, 0.3)) * (1 - smooth(seg(t, 1.9, 2.4)))
		mix(p, "armL", UP + V(0, 0.4 * math.sin(11 * t), 0), w)
		mix(p, "laugh", 0.5, w)
		mix(p, "happy", 1, bump(t, 0.5, 1.9))
		p.tilt -= 8 * w
		p.roll += 4 * math.sin(5.5 * t) * w
	end, {} },
	laugh = { 2.3, laugh, { { 0, "BoyGiggle", { Volume = 0.5, Pitch = 0.72 } } } },
	tuck = { 3.2, function(p: any, t: number) -- he snuggles down into his scarf
		local w = smooth(seg(t, 0, 0.4)) * (1 - smooth(seg(t, 2.6, 3.2)))
		p.tuck = w
		arms(p, SNUG, w)
		mix(p, "happy", 1, smooth(seg(t, 0.5, 0.8)) * (1 - smooth(seg(t, 2.3, 2.5))))
		p.roll += 6 * math.sin(10 * t) * w * (1 - seg(t, 0.5, 1.3))
		p.tilt += 9 * w
		p.kickR += 28 * w
		p.kickL += 28 * w
	end, {} },
	give = { 0.9, function(p: any, t: number) -- he throws the player a scarf
		local back = smooth(seg(t, 0, 0.2)) * (1 - smooth(seg(t, 0.2, 0.34)))
		local on = smooth(seg(t, 0.2, 0.34)) * (1 - smooth(seg(t, 0.55, 0.9)))
		mix(p, "armR", UP, back)
		mix(p, "armR", GIVE, on)
		mix(p, "laugh", 0.5, math.max(back, on))
		p.lean += 10 * back - 12 * on
	end, {} },
	ouch = { 3.1, function(p: any, t: number, h: any) -- a snowball on his nose
		splash(h, t)
		local back = out(seg(t, 0, 0.06)) * (1 - smooth(seg(t, 0.12, 0.6)))
		p.lean += 22 * back
		p.z += 2.5 * back
		arms(p, WIDE, back)
		local stare = smooth(seg(t, 0.12, 0.22)) * (1 - smooth(seg(t, 0.66, 0.77)))
		mix(p, "oh", 1, math.max(back, stare))
		mix(p, "cross", 1, stare)
		mix(p, "eyeY", -0.35, stare)
		mix(p, "lid", 1, math.max(1 - smooth(seg(t, 0.12, 0.2)), bump(t, 0.32, 0.43), bump(t, 0.49, 0.6)))
		laugh(p, t - 0.72)
	end, { { 0, "SnowBurst", { Volume = 0.7 } }, { 0.74, "BoyGiggle", GIGGLE }, { 1.55, "BoyGiggle", GIGGLE } } },
	leave = { 4, function(p: any, t: number) -- he waves, breathes in the last snow and is off
		local w = smooth(seg(t, 0, 0.3)) * (1 - smooth(seg(t, 1.35, 1.6)))
		mix(p, "armL", UP + V(0, 0.4 * math.sin(12 * t), 0), w)
		mix(p, "armR", UP - V(0, 0.4 * math.sin(12 * t), 0), w)
		mix(p, "laugh", 0.6, w)
		mix(p, "happy", 1, bump(t, 0.2, 1.4))
		breatheIn(p, smooth(seg(t, 1.5, 2.2)) * (1 - 0.5 * smooth(seg(t, 2.8, 3.1))))
		local off = seg(t, 2.6, 3.9)
		p.spin = 360 * smooth(seg(t, 2.35, 3.05))
		p.x, p.y, p.z = p.x - 60 * off ^ 2, p.y - 2.5 * bump(t, 2.3, 2.8) + 260 * off ^ 2, p.z + 700 * off ^ 2.4
		mix(p, "flap", 2.5, seg(t, 2.3, 2.6))
	end, { { 0, "BoyGiggle", GIGGLE }, { 1.4, "GiantInhale", { Volume = 0.7, Pitch = 1.5 } }, { 2.4, "WingFlapBig", { Volume = 0.6, Pitch = 1.4 } } } },
}

-- the arrival, by its own second: in out of the sky head over heels, he sees the island, breathes in, blows
local function arriving(p: any, t: number)
	local hit = M.HIT.Frost
	local blow = hit - 0.45
	local far = 1 - out(seg(t, 0.05, 1.3))
	p.x, p.y, p.z = p.x + 50 * far, p.y + 90 * far - 1.6 * bump(t, 1.05, 1.5), p.z + 120 * far ^ 1.5
	p.spin = -360 * (1 - smooth(seg(t, 0.4, 1.2)))
	p.flap += 1.5 * (1 - seg(t, 1.1, 1.4))
	local sees = smooth(seg(t, 1.15, 1.3)) * (1 - smooth(seg(t, 1.65, 1.9)))
	mix(p, "oh", 1, sees)
	arms(p, CHEEKS, sees)
	p.lean -= 8 * sees
	p.tilt += 9 * sees
	breatheIn(p, smooth(seg(t, 1.7, blow - 0.3)) * (1 - seg(t, blow - 0.04, blow + 0.04)))
	if t < blow then
		p.roll += 2 * math.sin(46 * t) * seg(t, blow - 0.7, blow - 0.1)
	end
	local blows = 1 - smooth(seg(t, hit + 1.2, hit + 1.9))
	breatheOut(p, out(seg(t, blow - 0.04, blow + 0.1)) * blows)
	p.z += 5 * out(seg(t, blow, blow + 0.6)) * blows -- his own breath pushes him back
end

local function turned(at: Vector3, x: number, y: number, z: number): CFrame -- a turn about a joint
	return CFrame.new(at) * CFrame.Angles(0, 0, math.rad(z)) * CFrame.Angles(0, math.rad(y), 0) * CFrame.Angles(math.rad(x), 0, 0) * CFrame.new(-at)
end
local function reach(s: number, to: Vector3): CFrame -- his arm, turned at the shoulder until it points there; s = 1 the right one, -1 the left
	local a, b = ARM * V(s, 1, 1), (to * V(s, 1, 1)).Unit
	local axis, joint = a:Cross(b), SHOULDER * V(s, 1, 1)
	if axis.Magnitude < 1e-3 then
		return CFrame.identity
	end
	return CFrame.new(joint + b * (5.3 * math.max(to.Magnitude - 1, 0))) * CFrame.fromAxisAngle(axis.Unit, math.acos(math.clamp(a:Dot(b), -1, 1))) * CFrame.new(-joint)
end

local function pose(h: any, dt: number)
	local p: any = table.clone(REST)
	local t = h.T
	p.y += 0.9 * math.sin(1.7 * t)
	p.roll += 2 * math.sin(0.9 * t)
	p.kickR, p.kickL = 7 * math.sin(2.1 * t), 7 * math.sin(2.1 * t + 2)
	p.armR += V(0, 0.13 * math.sin(1.7 * t - 1), 0)
	p.armL += V(0, 0.13 * math.sin(1.7 * t - 1.4), 0)
	-- he looks after the player: his eyes first, then his head, his body last; now and then at something else
	local to = h.Look - h.At
	local high = math.deg(math.atan2(to.Y, math.max((to * V(1, 0, 1)).Magnitude, 1)))
	local want = math.deg(math.atan2(-to.X, -to.Z))
	h.Yaw = h.Yaw or want
	local off = (want - h.Yaw + 180) % 360 - 180
	h.Yaw += off * (1 - math.exp(-1.4 * dt))
	if t > h.LookOn then
		h.LookOn = t + 2 + 3 * math.random()
		h.Side = if h.Side == 0 and not h.K and not h.Act then 50 * math.random() - 25 else 0
	end
	p.turn = math.clamp(off + h.Side, -40, 40)
	p.nod, p.lean = math.clamp(0.6 * high, -26, 16), math.clamp(0.35 * high, -14, 8)
	p.eyeX, p.eyeY = -0.35 * math.clamp((p.turn - (h.Now.turn or p.turn)) / 14, -1, 1), 0.3 * math.clamp(high / 60, -1, 1)
	if t > h.BlinkOn + 0.2 then
		h.BlinkOn = t + 2 + 3 * math.random()
	end
	p.lid = bump(t, h.BlinkOn, h.BlinkOn + 0.2)
	table.clear(h.Bits)
	if h.K then
		arriving(p, h.K)
	elseif h.Act then
		local a = ACTS[h.Act]
		local s = t - h.ActOn
		a[2](p, s, h)
		while a[3][h.Cue] and a[3][h.Cue][1] <= s do
			h.State.PlaySfx(a[3][h.Cue][2], a[3][h.Cue][3])
			h.Cue += 1
		end
		if s >= a[1] then
			h.Gone = h.Act == "leave"
			h.Act = nil
		end
	elseif t > h.IdleOn and not Boreas.Seat then
		h.IdleOn = t + 9 + 7 * math.random()
		Boreas.Act(IDLE[math.random(#IDLE)])
	end
	for key, v in p do -- from one thing he does to the next without a jump
		local now = h.Now[key]
		h.Now[key] = if AT_ONCE[key] or not now then v else now + (v - now) * (1 - math.exp(-dt * (if key == "turn" then 5 else 22)))
	end
	h.Flap += 16 * h.Now.flap * dt
end

local function place(h: any, at: Vector3, dt: number)
	local p = h.Now
	h.SeatAt = Boreas.Seat or h.SeatAt
	h.Seated = if Boreas.Seat then 1 else math.max(h.Seated - dt / 1.4, 0) -- after a film he flies back to his place
	local spot = if h.Seated > 0 then HOME:Lerp(h.SeatAt, smooth(h.Seated)) else HOME
	local up = smooth(seg(-at.Z, 130, 380)) -- the launch pad is at -75
	if up > 0 then -- past the player on his left, or he would fly through the lens
		spot = spot:Lerp(at + sky(0, 21) * AWAY, up) - V(60 * math.sin(math.pi * up), 0, 0)
	end
	h.At = spot
	local size1 = SIZE + (FAR_SIZE - SIZE) * up
	local grown = math.abs(size1 - h.Size) > 0.002
	if grown then
		h.Size = size1
	end
	local face = CFrame.new(spot) * CFrame.Angles(0, math.rad(h.Yaw), 0) * CFrame.new(V(p.x, p.y, p.z) * h.Size) * CFrame.Angles(0, 0, math.rad(p.roll)) * CFrame.Angles(math.rad(p.lean + p.spin), 0, 0)
	h.Face = face
	local head = CFrame.new(0, -0.5 * p.tuck, 0) * turned(NECK, p.nod, p.turn, p.tilt)
	h.Head = head
	local loose = V(1 + 0.3 * p.tuck, 1 + 0.12 * p.tuck, 1 + 0.3 * p.tuck) -- the scarf, once his face is in it
	local lift = V(0, 0.3 * p.tuck, 0)
	local tails: { [string]: CFrame } = {}
	local tail = CFrame.new(KNOT * loose + lift) * CFrame.Angles(0, math.rad(-30), math.rad(-14))
	for i = 1, 3 do
		tail *= CFrame.Angles(0, math.rad(9 * math.sin(3.7 * h.T - 0.9 * i)), math.rad(13 * math.sin(5.2 * h.T - 1.1 * i)))
		tails["Tail" .. i] = tail * CFrame.new(-KNOT - V(TAIL * (i - 1), 0, 0))
		tail *= CFrame.new(TAIL, 0, 0)
	end
	local joy, wide = p.happy > 0.5, p.laugh > 0.25
	local round = not wide and p.oh > 0.25
	local beat1 = math.sin(h.Flap)
	local n = 0
	for name, q in h.Parts do
		local cf, size, clear = CFrame.new(q.At), nil, false
		local s = if string.sub(name, -1) == "L" then -1 else 1
		if name == "Eyes" then
			clear = joy
			size = V(1 - 0.12 * p.cross, math.max(1 - p.lid, 0.07), 1)
			cf = CFrame.new(q.At + V(p.eyeX, p.eyeY, 0))
		elseif name == "Happy" then
			clear = not joy
		elseif name == "Laugh" then
			clear = not wide
			size = V(0.88 + 0.12 * p.laugh, 0.8 + 0.2 * p.laugh, 1)
			cf = CFrame.new(q.At + V(0, q.Size.Y / 2 * (1 - size.Y), -0.15 * (1 - p.laugh)))
		elseif name == "Oh" then
			clear = not round
			size = V(0.5 + 0.5 * p.oh, 0.5 + 0.5 * p.oh, 1)
		elseif name == "Smile" then
			clear = wide or round
		elseif name == "Puff" then
			clear = p.puff < 0.1
			size = Vector3.one * (0.3 + 0.7 * p.puff)
		elseif name == "Scarf" then
			size = loose
			cf = CFrame.new(q.At * V(loose.X, 1, loose.Z) + lift)
		elseif tails[name] then
			cf = tails[name] * cf
		elseif name == "ArmL" or name == "ArmR" then
			cf = reach(s, if s > 0 then p.armR else p.armL) * cf
		elseif name == "FootL" or name == "FootR" then
			cf = turned(HIP * V(s, 1, 1), if s > 0 then p.kickR else p.kickL, 0, 0) * cf
		elseif name == "WingL" or name == "WingR" then
			cf = turned(WING * V(s, 1, 1), 0, -s * (16 + p.wing + 20 * beat1), s * 7 * math.sin(h.Flap + 0.7)) * cf
		end
		if IN_HEAD[name] then
			cf = head * cf
		end
		if clear ~= q.Clear then
			q.Clear = clear
			q.P.Transparency = if clear then 1 else 0
		end
		if grown or size and (size - q.Scale).Magnitude > 0.004 then
			q.Scale = size or q.Scale
			q.P.Size = q.Size * h.Size * q.Scale
		end
		n += 1
		h.List[n] = q.P
		h.CFs[n] = face * (cf.Rotation + cf.Position * h.Size)
	end
	for i, q in h.Lumps do
		local b = h.Bits[i]
		local clear = if b then b[3] else 1
		if clear ~= q.Clear then
			q.Clear = clear
			q.P.Transparency = clear
		end
		if b then
			q.P.Size = q.Size * (b[2] * h.Size)
			local at1 = if b[4] then head * b[1] else b[1] -- on him, or flying
			n += 1
			h.List[n], h.CFs[n] = q.P, face * (CFrame.Angles(i + (if b[4] then 0 else 5 * h.T), 2 * i, 0) + at1 * h.Size)
		end
	end
	for i = #h.List, n + 1, -1 do
		h.List[i], h.CFs[i] = nil, nil
	end
	workspace:BulkMoveTo(h.List, h.CFs, Enum.BulkMoveMode.FireCFrameChanged)
end

-- the snow: few big flakes round the camera; in flight ahead of it, or he would leave them behind at once
local function snowfall(h: any, at: Vector3, dt: number)
	local e = h.Flakes
	if not e then
		return
	end
	local v = (at - h.Was) / math.max(dt, 1 / 240)
	h.Was = at
	if v.Magnitude < 900 then -- more is a cut
		h.Drift = h.Drift:Lerp(v, 1 - math.exp(-3 * dt))
	end
	local hub = (Players.LocalPlayer:GetAttribute("ActiveState") or "Hub") == "Hub"
	if hub ~= h.Hub then
		h.Hub = hub
		local most = (if FXKit.DeviceScale < 1 then 40 else 90) * 1
		e.Lifetime = if hub then NumberRange.new(5, 7) else NumberRange.new(1.8, 2.6)
		e.Size = FXKit.seq(if hub then { 0.7, 0.85, 0.7 } else { 1.3, 1.6, 1.3 }, 0.3)
		e.Rate = most / (if hub then 6 else 2.2)
		h.Air.Size = if hub then V(110, 40, 110) else V(150, 90, 260)
	end
	local ahead = h.Drift * (if hub then 0.4 else 0.6)
	h.Air.CFrame = (if ahead.Magnitude > 20 then CFrame.lookAlong(at + ahead, ahead) else CFrame.new(at + ahead)) + V(0, if hub then 14 else 0, 0)
end

local function frame(dt: number)
	local h = him
	local shown = (h.Sky == nil or h.Sky.Parent == Lighting) and Players.LocalPlayer:GetAttribute("Training") ~= true -- a film with a sky of its own and the Wind Tunnel are somewhere else
	if shown ~= h.Shown then
		h.Shown = shown
		h.Folder.Parent = if shown then workspace else nil
	end
	local at = workspace.CurrentCamera.CFrame.Position
	snowfall(h, at, dt)
	local d = math.min(dt, 0.1) * Boreas.Speed
	h.T += d
	if h.Parts.Head then
		local char = Players.LocalPlayer.Character
		local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		h.Look = if root then root.Position else at
		pose(h, d)
		if h.Gone then -- the snow goes with the sky
			table.clear(h.Parts)
			table.clear(h.Lumps)
			h.Figure:Destroy()
		elseif shown then
			place(h, at, d)
		end
	end
end

local function model(name: string): Instance?
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local sets = assets and assets:FindFirstChild("FilmSets")
	return sets and sets:FindFirstChild(name)
end
function Boreas.Load() -- EventSky, once the game has settled: his meshes are there when he comes
	local list = {}
	for _, name in { "Boreas", "FrostBall", "FrostHeap", "FrostMan", "FrostFlake", "FrostScarf" } do
		table.insert(list, model(name))
	end
	pcall(function()
		ContentProvider:PreloadAsync(list :: any)
	end)
end

local function begin(State: any)
	if him then
		return
	end
	local h: any = { State = State, Folder = Instance.new("Folder"), Figure = Instance.new("Folder"), Parts = {}, Lumps = {}, Bits = {}, List = {}, CFs = {}, Now = {}, Size = SIZE, T = 0, LookOn = 3, Side = 0, BlinkOn = 1, IdleOn = 12, Flap = 0, At = Boreas.Seat or HOME, Seated = 0, Drift = Vector3.zero,
		Was = workspace.CurrentCamera.CFrame.Position, Sky = Lighting:FindFirstChildOfClass("Sky") }
	h.Folder.Name, h.Figure.Name = "Boreas", "Figure"
	h.Figure.Parent = h.Folder
	local function copy(src: BasePart): BasePart
		local p = src:Clone()
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Parent = h.Figure
		return p
	end
	local src = model("Boreas")
	for _, m in if src then src:GetChildren() else {} do
		if m:IsA("BasePart") then
			local p = copy(m)
			local name = string.gsub(m.Name, "^Boreas_", "")
			p.Size = m.Size * SIZE
			p.CFrame = CFrame.new(0, -4000, 0)
			h.Parts[name] = { P = p, At = m.Position, Size = m.Size, Scale = Vector3.one }
		end
	end
	local ball, flake = model("FrostBall"), model("FrostFlake")
	for i = 1, if ball and flake and src then 9 else 0 do
		local lump = ((if i < 9 then ball else flake) :: Instance):FindFirstChildWhichIsA("BasePart", true) :: BasePart
		local p = copy(lump)
		p.Transparency = 1
		h.Lumps[i] = { P = p, Size = lump.Size / lump.Size.X, Clear = 1 }
	end
	h.Air = Instance.new("Part")
	h.Air.Name, h.Air.Transparency, h.Air.Size = "Snow", 1, V(110, 40, 110)
	h.Air.Anchored, h.Air.CanCollide, h.Air.CanQuery, h.Air.CanTouch, h.Air.CastShadow = true, false, false, false, false
	h.Air.Parent = h.Folder
	him = h
	Boreas.Speed = 1
	RunService:BindToRenderStep("ConstellationBoreas", Enum.RenderPriority.Camera.Value + 5, PerfStats.Wrap("Boreas", frame))
end

-- a cap of snow on the trees, terraces and cliffs one sees from the hub, or none any more (tools/art/film_props.py snow(): the model Snow_<piece> lies round
-- the middle of the piece of that name). They are copies of our own, laid over the scenery a few a frame: nothing of the place is changed
local CAP = RGB(214, 220, 232) -- as the lawns: brighter it burns out
local FAR_OFF = { HubSurroundFar = true, VoxIsland = true, VoxIslandBig = true, VoxTree = true, VoxTreePink = true, TieredIsle = true } -- a phone goes without
local caps: Folder? = nil
local function cap(on: boolean, seconds: number, wait: number)
	if on and caps then
		return
	end
	local old = caps
	caps = nil
	if old then
		for _, p in old:GetChildren() do
			TweenService:Create(p, TweenInfo.new(seconds), { Transparency = 1 }):Play()
		end
		task.delay(seconds + 0.1, old.Destroy, old)
	end
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local sets = assets and assets:FindFirstChild("FilmSets")
	if not (on and sets) then
		return
	end
	local f = Instance.new("Folder")
	f.Name, f.Parent = "EventSnow", workspace
	caps = f
	task.spawn(function()
		local start, n = os.clock(), 0
		local valley = workspace:FindFirstChild("SkyCorridor")
		valley = valley and valley:FindFirstChild("FloatingDecor")
		for _, root in { workspace:FindFirstChild("HubIsland"), valley and valley:FindFirstChild("Zone_1") } :: { Instance } do
			for _, d in root:GetDescendants() do
				local src = if d:IsA("MeshPart") and not (FXKit.DeviceScale < 1 and FAR_OFF[d.Name]) then sets:FindFirstChild("Snow_" .. d.Name) else nil
				local s = src and src:FindFirstChildWhichIsA("MeshPart")
				if s then
					local of = d :: MeshPart
					local k = of.Size / of.MeshSize
					local p = s:Clone()
					p.Size, p.CFrame, p.Color, p.Transparency = s.Size * k, of.CFrame * CFrame.new(s.Position * k + Vector3.new(0.05 * (n % 3 - 1), 0.03 * (n % 7), 0.05 * (n * 2 % 5 - 2))), CAP, 1 -- (no two caps in one plane: where they meet they flickered)
					p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
					p.Parent = f
					TweenService:Create(p, TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.Out, 0, false, math.max(wait - os.clock() + start, 0)), { Transparency = 0 }):Play()
					n += 1
					if n % 12 == 0 then
						task.wait()
						if caps ~= f then
							return
						end
					end
				end
			end
		end
	end)
end

-- the hub's lawns turn white, or get back what they had
local function whiten(on: boolean, seconds: number, wait: number)
	cap(on, seconds, wait)
	local function each(p: Instance?)
		if p and p:IsA("BasePart") then
			lawns[p] = lawns[p] or p.Color
		end
	end
	if on then
		local hub, plots = workspace:FindFirstChild("HubIsland"), workspace:FindFirstChild("Plots")
		each(hub and hub:FindFirstChild("Floor"))
		for _, m in if plots then plots:GetChildren() else {} do
			each(m:FindFirstChild("Base"))
		end
	end
	for p, was in lawns do
		local tween = TweenService:Create(p, TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.Out, 0, false, wait), { Color = if on then SNOW else was })
		if not on then
			tween.Completed:Connect(function(how)
				if how == Enum.PlaybackState.Completed then
					p.Color = was
					lawns[p] = nil
				end
			end)
		end
		tween:Play()
	end
end

-- EventSky, whenever a sky is put up: on = it is his. He is there at once, unless the arrival is just bringing him
function Boreas.Visit(State: any, on: boolean)
	if on then
		begin(State)
		if not him.Flakes and T.snow then
			him.Flakes = FXKit.emitter(him.Air, { tex = T.snow, life = NumberRange.new(5, 7), size = FXKit.seq({ 0.7, 0.85, 0.7 }, 0.3), alpha = FXKit.fade(0, 0.12, 0.25), color = FXKit.cs(Color3.new(1, 1, 1)), speed = NumberRange.new(0, 1.5), accel = V(0.5, -2.6, 0.3),
				drag = 0.5, spin = NumberRange.new(-50, 50), light = 0.3, influence = 0.3, shape = Enum.ParticleEmitterShape.Box, name = "Flakes" })
			him.Flakes.Enabled = true
		end
		whiten(true, 0.6, if him.K then 0.5 else 0) -- with the wave
	elseif him then
		RunService:UnbindFromRenderStep("ConstellationBoreas")
		him.Folder:Destroy()
		him = nil
		whiten(false, 0.6, 0)
	end
end

function Boreas.Act(name: string)
	if him and him.Parts.Head then
		him.Act, him.ActOn, him.Cue = name, him.T, 1
	end
end

-- the end of the visit: how many seconds the sky must wait for him
function Boreas.Leave(): number
	if not (him and him.Parts.Head) then
		return 0
	end
	him.K = nil
	Boreas.Act("leave")
	task.delay(1.6, function()
		if him and him.Flakes and him.Act == "leave" then -- the last snow goes to him
			him.Flakes.Rate = 0
			him.Flakes.Acceleration = (him.At - workspace.CurrentCamera.CFrame.Position).Unit * 70
			whiten(false, 1.4, 0)
		end
	end)
	return 3.3
end

-- where his "Nose" or his "Mouth" is now; nil = he is not here
function Boreas.At(name: string): Vector3?
	return if him and him.Head and him.Parts.Head then him.Face * (him.Head * (if name == "Nose" then NOSE else MOUTH) * him.Size) else nil
end

function PLAN.Frost(r: any)
	local hit = M.HIT.Frost
	local BLOW = hit - 0.45 -- the wave takes 1.2 s to the player, and the sky changes behind it
	local ICE = RGB(222, 240, 255)
	local State = r.o.State
	begin(State)
	him.K, him.Act = 0, nil
	r.folder.Destroying:Connect(function()
		if him then
			him.K = nil
		end
	end)
	local gloom = light(r, T.glow, RGB(34, 84, 190), 1, FAR - 2300) -- behind him: his breath and the wave would not show before white clouds
	local breath = light(r, T.glow, ICE, 1.6, FAR - 330)
	r.mouth = HIM * 360
	wall(r, T.godray, ColorSequence.new(ICE), WALL.High, 0.2, 0.7, 0)
	wall(r, T.beamSoft, ColorSequence.new(RGB(255, 255, 255)), 120, 0, 0.8, 0.03)
	wall(r, T.godray, ColorSequence.new(RGB(150, 204, 255)), WALL.High * 0.7, 0.4, 0.8, 0.28)
	r.wallAt = BLOW
	local leaves = air(r, { tex = T.petal, life = NumberRange.new(1, 1.8), size = FXKit.seq({ 0.4, 0.75, 0.4 }, 0.4), alpha = FXKit.fade(0, 0.1, 0.3), color = FXKit.cs(RGB(120, 190, 70), RGB(196, 206, 90)), speed = NumberRange.new(20, 60),
		accel = HIM * 70, spread = Vector2.new(20, 20), dir = Enum.NormalId.Front, spin = NumberRange.new(-260, 260), light = 0, influence = 0.8, name = "Leaves" })
	local draught = air(r, { tex = T.line, life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 1.2, 3, 0.8 }, 0.3), alpha = FXKit.fade(0.45, 0.2, 0.5), color = FXKit.cs(ICE), speed = NumberRange.new(90, 150), spread = Vector2.new(5, 5), rot = NumberRange.new(0),
		dir = Enum.NormalId.Front, orient = Enum.ParticleOrientation.VelocityParallel, name = "Draught" })
	local flurry = air(r, { tex = T.snow, life = NumberRange.new(0.7, 1.5), size = FXKit.seq({ 0.8, 1.2, 0.8 }, 0.4), alpha = FXKit.fade(0, 0.05, 0.5), color = FXKit.cs(Color3.new(1, 1, 1)), speed = NumberRange.new(50, 120), drag = 1.4, spread = Vector2.new(16, 16),
		dir = Enum.NormalId.Back, spin = NumberRange.new(-200, 200), light = 0.4, name = "Flurry" })

	-- heaps of snow: first small ones that he draws in, then the same as the crest of the wave (the film clouds are dark blue from below)
	local ball = model("FrostBall")
	local src: any = ball and ball:FindFirstChildWhichIsA("BasePart", true)
	local rnd = Random.new(11)
	local rolls, list, cfs = {}, {}, {}
	local many = if FXKit.DeviceScale < 1 then 9 else 16
	for i = 1, if src then many else 0 do
		local p = src:Clone()
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Transparency = true, false, false, false, false, 1
		p.Parent = r.folder
		local side, lane = if i % 2 == 0 then 1 else -1, math.ceil(i / 2) / (many / 2)
		local over = i % 4 < 2 -- over the island and away; the others are gone before they are there
		table.insert(rolls, { P = p, Size = src.Size / src.Size.X * V(1, 0.7, 0.9), Big = rnd:NextNumber(120, 210), Turn = rnd:NextNumber(0, 6.28), Late = 0.16 * lane + rnd:NextNumber(0, 0.1),
			To = V(side * (30 + 640 * lane), if over then rnd:NextNumber(120, 230) else rnd:NextNumber(-20, 70), if over then 420 else -90),
			From = V(side * (98 + 187 * lane), rnd:NextNumber(14, 98), rnd:NextNumber(-290, -210)), In = rnd:NextNumber(1.55, 2.4) })
	end
	local function roll(t: number)
		table.clear(list)
		table.clear(cfs)
		local lips = ((Boreas.At("Mouth") or r.at + HIM * 380) - r.at) * 0.94
		lips = V(lips.X, lips.Y, math.min(lips.Z, -12))
		local near = math.min(lips.Magnitude / 357, 1) -- in the hub he is near: the same picture, only smaller
		r.mouth, r.near = lips, near
		for _, q in rolls do
			local spot, big, clear = nil, 0, 1
			if t < BLOW then
				local u = seg(t, q.In, q.In + 1.05)
				if u > 0 and u < 1 then
					spot, big, clear = (q.From * near + V(lips.X, 0, 0)):Lerp(lips, u ^ 2.2), 0.19 * near * q.Big * (1 - 0.88 * u ^ 3), 1 - seg(u, 0, 0.15)
				end
			else
				local k = (t - BLOW - q.Late) / PASS -- with the walls of light, a little behind the first
				local z = if k < 1 then lips.Z * (1 - math.max(k, 0) ^ 1.5) else WALL.Speed * PASS * (k - 1)
				local u = (z - lips.Z) / (q.To.Z - lips.Z)
				if u > 0 and u < 1 then
					local open = out(math.min(1.5 * u, 1))
					spot, big = V(lips.X + (q.To.X - lips.X) * open, lips.Y + (q.To.Y - lips.Y) * open, z), q.Big * (0.08 * near + (1 - 0.08 * near) * u)
					clear = seg(u, 0.84, 1)
				end
			end
			if clear ~= q.Clear then
				q.Clear = clear
				q.P.Transparency = clear
			end
			if spot then
				q.P.Size = q.Size * big
				table.insert(list, q.P)
				table.insert(cfs, CFrame.new(r.at + spot) * CFrame.Angles((if t < BLOW then -2 else 6) * t, q.Turn, 0))
			end
		end
		if #list > 0 then
			workspace:BulkMoveTo(list, cfs, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end

	local function on(e: any, rate: number)
		if e then
			e.Rate, e.Enabled = rate * FXKit.DeviceScale, rate > 0
		end
	end
	return {
		{ 0, function()
			dim(r, 1.2, { Brightness = -0.09, Contrast = 0.08, Saturation = -0.08, TintColor = RGB(214, 230, 255) })
			sfx(r, "WindHiss", { For = 1.6, FadeIn = 0.3, FadeOut = 0.5, Volume = 0.5 })
		end },
		{ 0.35, function()
			sfx(r, "WhooshFast", { Land = 0.45, Volume = 0.7, Pitch = 1.2 })
		end },
		{ 1.05, function()
			sfx(r, "WingFlapBig", { Volume = 0.7, Pitch = 1.4 })
		end },
		{ BLOW - 2.1, function()
			sfx(r, "GiantInhale", { Land = 2.05, Pitch = 1.4 })
			on(leaves, 26)
			on(draught, 34)
		end },
		{ BLOW - 0.35, function()
			on(leaves, 0)
			on(draught, 0)
		end },
		{ BLOW, function()
			sfx(r, "GiantBlow", { Pitch = 1.2 })
			shake(r, 0.7, 1.2)
		end },
		{ hit, function()
			strike(r, 0.1, 0.9)
			sfx(r, "HitBoom", { Volume = 0.6 })
		end, true },
		{ BLOW + PASS, function()
			on(leaves, 0)
			on(draught, 0)
			pass(r, ICE, flurry)
			sfx(r, "IceBreath", { Volume = 0.6 })
		end, true },
		{ hit + 2.3, function()
			if not r.o.Clock then -- in the films he has more to do
				Boreas.Act("laugh")
			end
		end },
	}, function(t: number)
		if him then
			him.K = if t < hit + 2.2 then t else nil
		end
		local k = t - BLOW
		show(gloom, HIM, 104, 1 - 0.45 * smooth(seg(t, 0, 1)) * (1 - smooth(seg(t, hit, hit + 0.5))))
		local mouth = Boreas.At("Mouth")
		show(breath, if mouth then (mouth - r.at).Unit else HIM, 3 + 62 * out(seg(k, 0, 0.45)), if k < 0 then 1 else 0.1 + 0.9 * smooth(seg(k, 0.15, 0.7)))
		roll(t)
	end
end

local stop: (() -> ())? = nil -- ends the arrival that is on

function M.Play(id: string, o: any)
	if stop then
		stop()
	end
	local folder = Instance.new("Folder")
	folder.Name = "EventArrival"
	folder.Parent = workspace
	local cam = workspace.CurrentCamera
	local inHub = (Players.LocalPlayer:GetAttribute("ActiveState") or "Hub") == "Hub"
	local r: any = { o = o, folder = folder, lights = {}, walls = {}, at = cam.CFrame.Position, dt = 0, dark = if inHub then 1 else 0.5, swapped = false, leap = o.Leap or 0 }
	local cues, step = PLAN[id](r)
	local pictures = {}
	for _, s in r.lights do
		table.insert(pictures, s.im)
	end
	task.spawn(function() -- the first event of a session: they must be there when it begins
		ContentProvider:PreloadAsync(pictures)
	end)
	local t, nextCue = 0, 1
	SkyMotion.Still = true -- the painted sky must hang straight when the lights hand over to it
	LightingFx.HoldAtmosphere(AIR[id], 1.8) -- Swap, or whatever comes instead of it, holds the next
	local early = false
	local ended = false
	local function finish()
		if ended then
			return
		end
		ended = true
		stop = nil
		RunService:UnbindFromRenderStep(STEP)
		folder:Destroy()
		SkyMotion.Still = false
		o.Done(r.swapped)
	end
	stop = finish
	RunService:BindToRenderStep(STEP, Enum.RenderPriority.Camera.Value + 4, PerfStats.Wrap("EventArrival", function(dt: number)
		local film = if o.Clock then o.Clock() else nil
		if not o.Alive() then
			finish()
			return
		elseif film and film < 0 then
			return -- the film's own beginning
		end
		local was = t
		t = if film then math.max(t, film) else t + dt
		if t >= LAST then
			finish()
			return
		end
		r.dt = t - was
		cam = workspace.CurrentCamera
		r.at = cam.CFrame.Position
		if not early and t >= M.HIT[id] - 0.2 then -- the engine takes about 0.2 s to put a sky up: asked for in the dark, there on the hit
			early = true
			o.Sky()
		end
		local skipped = r.dt > 0.5
		while cues[nextCue] and cues[nextCue][1] <= t do
			local c = cues[nextCue]
			nextCue += 1
			if not skipped or c[3] then
				c[2]()
			end
		end
		step(t)
		for _, s in r.lights do
			if s.gui.Enabled then
				s.part.CFrame = CFrame.new(r.at + s.dir * s.far)
			end
		end
		for _, w in r.walls do
			local k = t - r.wallAt - w.lag
			local z = WALL.From + WALL.Speed * k
			local spot = r.at * V(1, 0, 1) + V(0, if inHub then w.high / 2 - 12 else r.at.Y + w.high * 0.3 - 20, z)
			if r.mouth and k > 0 then -- a breath: as long on its way as the others, but it begins where he blows it out
				local u = math.min(k / PASS, 1)
				z = if u < 1 then r.mouth.Z * (1 - u ^ 1.5) else WALL.Speed * (k - PASS)
				local least = 0.06 * (r.near or 1)
				widen(w, least + (1 - least) * u)
				spot = V(spot.X + r.mouth.X * (1 - u), r.at.Y + r.mouth.Y + (spot.Y - r.at.Y - r.mouth.Y) * u, r.at.Z + z)
			end
			local on = k > 0 and z < WALL.To
			w.beam.Enabled = on
			if on then
				w.part.CFrame = CFrame.new(spot)
			end
		end
		for _, p in folder:GetChildren() do
			if p.Name == "Air" then
				(p :: BasePart).CFrame = CFrame.new(r.at + V(0, 14, 0))
			end
		end
	end))
end

return M
