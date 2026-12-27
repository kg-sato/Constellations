--!strict
-- Cine/Film (2026-12-21, owner: "Think a whole action movie scene setup, not a short film"): the camera, the lens, the clock and
-- the cue track every cutscene shares. A film is a list of shots in scene seconds; the scene drives its bodies, sets and effects
-- from film.T, so one slow-motion beat slows all of them together.
--
--   local film = Film.new({
--     Space = CFrame,        -- Vector3 points below are in this space (default: the world); a function returns a WORLD point
--     Length = 26,           -- scene seconds
--     Pace = 1.25,           -- real seconds a scene second takes: the whole film slower, its sounds' Land and For with it
--     Least = 1.4,           -- no shot shorter than this many real seconds: it is slowed until it lasts that long
--     Calm = boolean,        -- Reduced Motion: one still view a shot, that turns slowly at most; no slow motion, sway, roll, whip, blur or shake
--     Shots = { {
--       At = 0,              -- scene second it starts (a cut, or a whip with Blend)
--       Pace = 1.4,          -- this shot's own, instead of the film's
--       Cam = p | fn | { p, fn, p },   -- where the camera is: one point, or a curve it travels over the shot
--       Look = p | fn | { ... },       -- what it looks at, the same way
--       Mm = 35 | { 20, 28 },          -- lens: 20-28 wide for scale, 35 action, 65-85 faces; a pair zooms over the shot
--       Roll = 4 | { 0, -6 },          -- degrees of tilt
--       Hand = 0.3,          -- hand-held sway, 0..1
--       Soft = 0.5,          -- how blurred everything behind and before the look point is, 0..1
--       Focus = p | fn,      -- the sharp point, when it is not Look
--       Ease = "Move",       -- "Move" (default: already moving at the cut, soft ends), "InOut", "In", "Out", "Linear"
--       Blend = 0.25,        -- whip over from the last view in this many seconds instead of cutting
--       Grade = { Tint = Color3, Contrast = 0.1, Saturation = -0.2, Brightness = 0, In = 0.4 },  -- colour from this shot on
--     }, ... },
--     Slow = { { At = 17.2, Speed = 0.2, For = 1.8, In = 0.12, Out = 0.2 } },   -- slow motion: For = real seconds held
--     Cues = { { At = 5, Sfx = "HitBoom", Opts = {} }, { At = 5, Shake = { 1.2, 0.5 } }, { At = 9, Do = fn, Keep = true } },
--                            -- a cue's Opts.Land and Opts.For are scene seconds; Real = true on the cue: real seconds already
--     Sfx = fn(key, opts), Shake = fn(magnitude, seconds) })     -- how this scene plays them
--   film:Step(dt)            -- once a frame before the poses: moves film.T on, fires the cues
--   film:View()              -- CFrame, vertical field of view: give it to CameraController's Drive
--   film:Jump(t)             -- a skip: goes to scene second t; of the cues passed over only those with Keep run
--   film:Shot()              -- the running shot's number and how far through it is (0..1)
--   film:Seconds()           -- how many real seconds the whole film takes
--   film:Stop()              -- takes the lens blur and the colour off again
--   film.Hold = 0.04         -- while set, scene seconds a real second: a QTE (UI/QteUI) waits for the player; nil goes on
--   film.Top = 1.3           -- the most Rate may be now: a film that flies the player goes no faster than his wings
--   film.Real, film.Held     -- seconds on the film's own clock, and how many of them it was held: a watchdog counts Real - Held
--   film.Speed, film.Rate    -- the clock's speed now (a slow beat's, the pace), and FilmSpeed's: bodies and effects that are
--                               stepped by dt take dt * film.Speed * film.Rate
-- FilmSpeed.Rate() (the player's "Fast Cutscenes" choice) runs every film's clock faster, but never a held one: the player's own
-- time to press stays what it is. The cues' sounds keep their pitch and still land on their hits.
-- Attribute FilmShot on the LocalPlayer = the running shot's number (the capture tools read it).
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")

local FilmSpeed = require(script.Parent:WaitForChild("FilmSpeed")) :: any
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit")) :: any

local Film = {}
Film.__index = Film

local FILM_HEIGHT = 24 -- mm, a full-frame picture's height: 35 mm = 37.8 degrees
local SWAY = { deg = 0.55, studs = 0.35 } -- hand-held at Hand = 1
local CALM_TURN, CALM_AWAY = 0.4, 0.45 -- Reduced Motion, in picture heights: how fast the lens may turn a second, and how far off its aim may get before it cuts
local WHIP_FROM, WHIP_FULL, WHIP_BLUR = 110, 420, 14 -- degrees a second the picture starts to smear at, is full at, and BlurEffect's size then

local EASE: { [string]: (number) -> number } = {
	Linear = function(u) return u end,
	In = function(u) return u * u end,
	Out = function(u) return 1 - (1 - u) * (1 - u) end,
	InOut = function(u) return u * u * (3 - 2 * u) end,
	Move = function(u) return 0.65 * u + 0.35 * u * u * (3 - 2 * u) end,
}

function Film.fov(mm: number): number
	return 2 * math.deg(math.atan(FILM_HEIGHT / 2 / mm))
end

local function point(p: any, space: CFrame): Vector3
	return if type(p) == "function" then p() else space * p
end

-- a point on a smooth curve through the list, evenly fast along it (chord lengths), whatever the gaps between the points
local function along(list: any, u: number, space: CFrame): Vector3
	if type(list) ~= "table" then
		return point(list, space)
	end
	local n = #list
	local p = table.create(n)
	for i = 1, n do
		p[i] = point(list[i], space)
	end
	if n == 1 then
		return p[1]
	elseif n == 2 then
		return p[1]:Lerp(p[2], u)
	end
	local total, len = 0, table.create(n, 0)
	for i = 2, n do
		len[i] = math.max((p[i] - p[i - 1]).Magnitude, 1e-3)
		total += len[i]
	end
	local want, i = u * total, 2
	while i < n and want > len[i] do
		want -= len[i]
		i += 1
	end
	local function heading(k: number): Vector3 -- the curve's direction at a point: its two sides, the nearer one weighs more
		if k == 1 then
			return (p[2] - p[1]) / len[2]
		elseif k == n then
			return (p[n] - p[n - 1]) / len[n]
		end
		return ((p[k] - p[k - 1]) / len[k] * len[k + 1] + (p[k + 1] - p[k]) / len[k + 1] * len[k]) / (len[k] + len[k + 1])
	end
	local h = len[i]
	local t = math.clamp(want / h, 0, 1)
	local t2, t3 = t * t, t * t * t
	return p[i - 1] * (2 * t3 - 3 * t2 + 1) + heading(i - 1) * h * (t3 - 2 * t2 + t) + p[i] * (3 * t2 - 2 * t3) + heading(i) * h * (t3 - t2)
end

local function pair(v: any, u: number, default: number): number
	if type(v) == "table" then
		return v[1] + (v[2] - v[1]) * u
	end
	return v or default
end

local function effect(class: string, name: string): any
	local e = Lighting:FindFirstChild(name)
	if not e then
		e = Instance.new(class :: any)
		e.Name = name
		e.Parent = Lighting
	end
	return e
end

local function mark(n: number?)
	local lp = Players.LocalPlayer
	if lp then
		lp:SetAttribute("FilmShot", n)
	end
end

function Film.new(o: any): any
	assert(type(o.Shots) == "table" and #o.Shots > 0, "Film.new needs Shots")
	for i = 2, #o.Shots do
		assert(o.Shots[i].At > o.Shots[i - 1].At, "Film shots must be in order (shot " .. i .. ")")
	end
	local cues = table.clone(o.Cues or {})
	for i, c in cues do
		cues[i] = { c = c, i = i }
	end
	table.sort(cues, function(a, b) return if a.c.At == b.c.At then a.i < b.i else a.c.At < b.c.At end)
	local last = o.Shots[#o.Shots].At
	return setmetatable({ o = o, T = 0, Real = 0, Held = 0, Speed = 1, Rate = 1, Length = o.Length or last + 3, shots = o.Shots, cues = cues, nextCue = 1, nextSlow = 1, slowAt = nil :: number?,
		space = o.Space or CFrame.identity, seed = os.clock() % 97, view = nil :: CFrame?, viewT = 0, cutFrom = nil :: CFrame?, cutFov = 0, shot = 0, fovNow = 38, stopped = false }, Film)
end

-- real seconds a scene second takes at shot n
local function pace(self: any, n: number): number
	local s, after = self.shots[n], self.shots[n + 1]
	local k = s.Pace or self.o.Pace or 1
	return if self.o.Least and not s.Pace then math.max(k, self.o.Least / math.max((if after then after.At else self.Length) - s.At, 0.1)) else k
end

-- real seconds the `secs` scene seconds after `from` take, through every cut in them
local function span(self: any, from: number, secs: number): number
	local sum = 0
	for n, s in self.shots do
		local to = if self.shots[n + 1] then self.shots[n + 1].At else math.huge
		sum += math.max(0, math.min(from + secs, to) - math.max(from, s.At)) * pace(self, n)
	end
	return sum
end

local function fire(self: any, c: any)
	local o = self.o
	if c.Sfx and o.Sfx then
		local opts = c.Opts
		if opts and (opts.Land or opts.For) then
			local function real(secs: number?): number?
				return secs and (if c.Real then secs else span(self, c.At, secs)) / self.Rate
			end
			opts = table.clone(opts)
			opts.Land, opts.For = real(opts.Land), real(opts.For)
		end
		o.Sfx(c.Sfx, opts)
	end
	if c.Shake and o.Shake and not o.Calm then
		o.Shake(c.Shake[1], c.Shake[2])
	end
	if c.Do then
		c.Do(self)
	end
end

-- the clock's speed now: 1, or a Slow beat's, eased in and out
local function speed(self: any, dt: number): number
	if self.Hold then
		return self.Hold
	end
	local list = self.o.Slow
	if not list or self.o.Calm then
		return 1
	end
	local s = list[self.nextSlow]
	if not s then
		return 1
	end
	if not self.slowAt then
		if self.T < s.At then
			return 1
		end
		self.slowAt = self.Real
	end
	local t, tin, tout = self.Real - self.slowAt :: number, s.In or 0.12, s.Out or 0.2
	if t >= tin + s.For + tout then
		self.nextSlow, self.slowAt = self.nextSlow + 1, nil
		return 1
	end
	local k = if t < tin then t / tin elseif t < tin + s.For then 1 else 1 - (t - tin - s.For) / tout
	return 1 + (s.Speed - 1) * k
end

function Film.Step(self: any, dt: number)
	if self.stopped then
		return
	end
	self.Rate = if self.Hold then 1 else math.min(FilmSpeed.Rate(), self.Top or math.huge)
	dt *= self.Rate
	self.Real += dt
	if self.Hold then
		self.Held += dt
	end
	self.Speed = speed(self, dt) / pace(self, (self:Shot()))
	self.T = math.min(self.T + dt * self.Speed, self.Length)
	while self.nextCue <= #self.cues and self.cues[self.nextCue].c.At <= self.T do
		local c = self.cues[self.nextCue].c
		self.nextCue += 1
		fire(self, c)
		if self.stopped then
			return
		end
	end
end

function Film.Jump(self: any, t: number)
	self.T, self.slowAt = math.clamp(t, self.T, self.Length), nil
	while self.nextCue <= #self.cues and self.cues[self.nextCue].c.At <= self.T do
		local c = self.cues[self.nextCue].c
		self.nextCue += 1
		if c.Keep then
			fire(self, c)
		end
	end
	local slow = self.o.Slow
	while slow and slow[self.nextSlow] and slow[self.nextSlow].At < self.T do
		self.nextSlow += 1
	end
end

function Film.Shot(self: any): (number, number)
	local shots, n = self.shots, 1
	for i = 2, #shots do
		if self.T >= shots[i].At then
			n = i
		end
	end
	local a, b = shots[n].At, if shots[n + 1] then shots[n + 1].At else self.Length
	return n, math.clamp((self.T - a) / math.max(b - a, 1e-3), 0, 1)
end

function Film.Seconds(self: any): number
	local sum = 0
	for n, s in self.shots do
		sum += (math.min(if self.shots[n + 1] then self.shots[n + 1].At else self.Length, self.Length) - s.At) * pace(self, n)
	end
	for _, s in if self.o.Calm then {} else self.o.Slow or {} do
		sum += (1 - s.Speed) * (s.For + 0.5 * ((s.In or 0.12) + (s.Out or 0.2)))
	end
	return sum
end

local function grade(self: any, g: any, dt: number)
	local cc = effect("ColorCorrectionEffect", "FilmGrade")
	local k = if self.o.Calm then 1 else 1 - math.exp(-dt * 3 / math.max(g.In or 0.4, 0.05))
	cc.TintColor = cc.TintColor:Lerp(g.Tint or Color3.new(1, 1, 1), k)
	cc.Contrast += ((g.Contrast or 0) - cc.Contrast) * k
	cc.Saturation += ((g.Saturation or 0) - cc.Saturation) * k
	cc.Brightness += ((g.Brightness or 0) - cc.Brightness) * k
end

function Film.View(self: any): (CFrame, number)
	local calm = self.o.Calm == true
	local n, u = self:Shot()
	local s = self.shots[n]
	local dt = math.max(self.Real - self.viewT, 0)
	self.viewT = self.Real
	if n ~= self.shot then
		self.cutFrom, self.cutFov = if s.Blend and not calm then self.view else nil, self.fovNow
		self.shot = n
		mark(n)
	end
	local e = if calm then 0.5 else (EASE[s.Ease or "Move"] or EASE.Move)(u)
	local pos, look = along(s.Cam, e, self.space), along(s.Look, e, self.space)
	if (look - pos).Magnitude < 0.05 then
		look = pos + Vector3.zAxis
	end
	local fov = Film.fov(pair(s.Mm, e, 35))
	-- looking straight up or down: the turn before keeps the picture upright (taken before roll and sway, which would add up)
	local dir = (look - pos).Unit
	local up = if math.abs(dir.Y) > 0.995 and self.up then self.up else Vector3.yAxis
	local cf = CFrame.lookAt(pos, look, up)
	self.up = cf.UpVector
	if calm and self.view and n == self.lastShot then -- it turns no faster than CALM_TURN after what it follows; what gets away from it is met again with a cut
		local was = self.view.Rotation
		local off = math.deg(math.acos(math.clamp(was.LookVector:Dot(cf.LookVector), -1, 1)))
		if off > CALM_AWAY * fov and self.Real - (self.calmCut or -1) > 0.7 then -- a little ahead of it, so it stays in the picture for longer
			self.calmCut = self.Real
			local axis = was.LookVector:Cross(cf.LookVector)
			if axis.Magnitude > 1e-3 then
				cf = CFrame.new(pos) * CFrame.fromAxisAngle(axis.Unit, math.rad(0.3 * fov)) * cf.Rotation
			end
		elseif off > CALM_TURN * fov * dt then
			cf = CFrame.new(pos) * was:Lerp(cf.Rotation, CALM_TURN * fov * dt / off)
		end
	end
	if not calm then
		local h = s.Hand or 0
		local tilt = math.rad(pair(s.Roll, e, 0))
		if h > 0 then -- slow sway plus a finer tremble; Perlin noise never jumps
			local t, sd = self.Real, self.seed
			local a = math.rad(SWAY.deg) * h
			local nx, ny, nz = math.noise(t * 0.9, sd, 0) + 0.35 * math.noise(t * 3.1, sd, 5), math.noise(t * 0.8, sd, 9) + 0.35 * math.noise(t * 2.7, sd, 3), math.noise(t * 0.6, sd, 17)
			cf = cf * CFrame.new(nx * SWAY.studs * h, ny * SWAY.studs * h, 0) * CFrame.Angles(ny * 2 * a, nx * 2 * a, nz * a)
		end
		if tilt ~= 0 then
			cf *= CFrame.Angles(0, 0, tilt)
		end
		local from = self.cutFrom
		if from then
			local w = math.clamp((self.T - s.At) / s.Blend, 0, 1)
			if w < 1 then
				w = w * w * w * (w * (w * 6 - 15) + 10)
				cf = from:Lerp(cf, w)
				fov = self.cutFov + (fov - self.cutFov) * w
			else
				self.cutFrom = nil
			end
		end
	end
	-- a fast turn smears the picture, a cut does not
	local sharp = calm or FXKit.low()
	local blur = Lighting:FindFirstChild("FilmWhip") :: BlurEffect?
	local size = 0
	if self.view and dt > 1e-4 and not sharp and (self.cutFrom or n == self.lastShot) then
		local turn = math.deg(math.acos(math.clamp(self.view.LookVector:Dot(cf.LookVector), -1, 1))) / dt
		size = math.clamp((turn - WHIP_FROM) / (WHIP_FULL - WHIP_FROM), 0, 1) * WHIP_BLUR
	end
	if size > 0.5 or blur then
		local b = blur or effect("BlurEffect", "FilmWhip")
		b.Size = b.Size + (size - b.Size) * math.min(1, dt * 24)
		b.Enabled = b.Size > 0.5
	end
	if s.Soft and s.Soft > 0 and not sharp then
		local d = effect("DepthOfFieldEffect", "FilmFocus")
		local dist = (point(s.Focus or look, if s.Focus then self.space else CFrame.identity) - cf.Position).Magnitude
		d.Enabled, d.FocusDistance, d.InFocusRadius, d.FarIntensity, d.NearIntensity = true, dist, math.max(dist * 0.18, 3), s.Soft, s.Soft * 0.7
	else
		local d = Lighting:FindFirstChild("FilmFocus") :: DepthOfFieldEffect?
		if d then
			d.Enabled = false
		end
	end
	for i = n, 1, -1 do -- the newest colour set by this shot or one before it
		if self.shots[i].Grade then
			grade(self, self.shots[i].Grade, dt)
			break
		end
	end
	self.view, self.fovNow, self.lastShot = cf, fov, n
	return cf, fov
end

function Film.Stop(self: any)
	self.stopped = true
	mark(nil)
	for _, name in { "FilmWhip", "FilmFocus", "FilmGrade" } do
		local e = Lighting:FindFirstChild(name)
		if e then
			e:Destroy()
		end
	end
end

return Film
