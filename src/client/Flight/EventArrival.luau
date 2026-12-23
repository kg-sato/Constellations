--!strict
-- EventArrival (client, 2026-12-21, owner: "remake most if not all of the animations", "bonus vfx in places other games
-- normally dont have"): how a Major Sky Event comes in over the real world, while the player goes on playing.
--   Solar    the light is drawn into one point up the flight path, which beats three times and bursts into the painted sun with
--            arcs of fire; a wall of gold light sweeps over the land and through the player, embers fall
--   Storm    thunderheads close the sky, strikes light them up, a held breath; then a thunderbolt is thrown down out of the
--            sky and tears them open, lightning stands in the gap and the front of the rain runs over the land
--   Eclipse  a black moon slides over a white sun and takes the colours with it; one last bead of light, then the corona
--            opens and dusk sweeps over the land
-- While it draws near, the air takes its colour and thins out, and the sky round it goes dark: against the bright day neither the
-- light nor the clouds nor the moon could be seen.
-- Flight/EventSky calls Play(id, o) and hands over: State, Tint (its ColorCorrectionEffect), Look (the event's grade), Sky() (the
-- painted sky, asked for just before the hit), Swap() (its light and air as well, at the hit, HIT[id] seconds in), Alive() (false = stop now) and Done(swapped). Nothing here is solid or takes the camera: lights ride with it, 1,600 studs out behind all scenery.
-- In the hub Cine/EventFilm is the camera for it, and Clock() its second: slowed down with the film, on without it once it is over;
-- of what a skip jumps over only the cues marked `true` happen.
-- Not under Reduced Motion or Fewer Effects, during another film, or for someone who joins later: EventSky dips the light for those.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local FXKit = require(script.Parent:WaitForChild("FXKit", 10) :: ModuleScript) :: any
local LightingFx = require(script.Parent:WaitForChild("LightingFx", 10) :: ModuleScript) :: any
local SkyMotion = require(script.Parent:WaitForChild("SkyMotion", 10) :: ModuleScript) :: any
local PerfStats = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("PerfStats") :: ModuleScript) :: any
local T = FXKit.T
local V, RGB = Vector3.new, Color3.fromRGB

local M = {}
M.HIT = { Solar = 3.9, Storm = 3.8, Eclipse = 4 } :: { [string]: number }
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
M.DIR = { Solar = SUN, Storm = aim(HORIZON, 0, 17), Eclipse = MOON } :: { [string]: Vector3 } -- where to look for it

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
	local w = { part = p, beam = b, lag = lag, high = high }
	table.insert(r.walls, w)
	return w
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
	r.o.Tint.Brightness = flash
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
			dim(r, hit - 0.5, { Brightness = -0.17, Contrast = 0.12, Saturation = -0.1, TintColor = RGB(255, 226, 194) })
			sfx(r, "RiserReverse", { Land = hit })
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
		r.o.Tint.Brightness += 0.16
		tint(r, 0.5, { Brightness = -0.2 * r.dark })
	end
	wall(r, T.godray, ColorSequence.new(CYAN), WALL.High, 0.4, 0.8, 0)
	wall(r, T.beamSoft, ColorSequence.new(PALE), 120, 0.1, 1, 0.03)
	r.wallAt = hit + 0.1
	local rain = air(r, { tex = T.rain, life = NumberRange.new(0.4, 0.55), size = FXKit.seq({ 1.7, 1.7 }), alpha = FXKit.fade(0.25, 0.1, 0.8), color = ColorSequence.new(RGB(190, 214, 255)),
		speed = NumberRange.new(84, 104), spread = Vector2.new(3, 3), rot = NumberRange.new(0), light = 0.3, influence = 0.3, orient = Enum.ParticleOrientation.VelocityParallel,
		dir = Enum.NormalId.Bottom, squash = FXKit.seq({ 1.1 }), name = "Rain" })
	return {
		{ 0, function()
			dim(r, 2.2, { Brightness = -0.2, Contrast = 0.16, Saturation = -0.28, TintColor = RGB(214, 214, 255) })
			sfx(r, "StormGust")
			sfx(r, "RiserLong", { Land = 3, Volume = 0.7 })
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
	local r: any = { o = o, folder = folder, lights = {}, walls = {}, at = cam.CFrame.Position, dt = 0, dark = if inHub then 1 else 0.5, swapped = false }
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
			local z = WALL.From + WALL.Speed * (t - r.wallAt - w.lag)
			local on = z > WALL.From and z < WALL.To
			w.beam.Enabled = on
			if on then
				w.part.CFrame = CFrame.new(r.at.X, if inHub then w.high / 2 - 12 else r.at.Y + w.high * 0.3 - 20, r.at.Z + z)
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
