--!strict
-- RareWorldKit (2026-12-21, docs/FILM_PLAN.md film 2): what the nine rarest reveal worlds share (Sacred, Divine, Celestial,
-- Eternal, Cosmic, Supreme, Secret, Ascended, Primordial). The shape of a world and its env are described at the top of Pets/RevealFilm.luau.
--
-- PLAN: a world is written once, in the seconds of its whole film; the short film is a cut of the same shots.
--   local PLAN = Kit.Plan({ { "rise", 2.6 }, { "shut", 1.1, 0.8 }, ... })     name, whole seconds, seconds in the short film
--                                                                             (left out = that shot is not in it)
--   PLAN.Length, PLAN.Short, PLAN.At.<shot> (whole seconds)
--   PLAN:Film(env, short, { Shots = { rise = { Cam = ..., Look = ... } }, Cues = {...}, Slow = {...}, Cards = "hero" })
--     Cues and Slow name their shot and the whole-film second inside it: { "rise", 0.4, Sfx = "HitBoom" }. In the short film
--     they keep their place in the shot; a cue of a shot that is not in it is dropped, unless it changes the state of the scene
--     (Do, Act, Gaze, Light, Sky), which then happens at the next cut. Fields: Sfx + Opts, Land = { "open", 1.25 } (the sound's big
--     moment falls on that second, slow motion counted), Gap = true (a blink of silence right before the blow, so that it lands),
--     Shake = { m, s }, Do = fn,
--     Act = { pose, seconds, add }, Gaze = point | fn | false, Light = { values, seconds }, Sky = name, Flash = { color, k },
--     Only = "Whole" | "Short", Loose = true (a Do that a skip may lose), Ahead = 0.1 (seconds before its moment: a new sky shows
--     5 to 18 frames after it is asked for, so one that comes with a cut goes ahead of it, or behind something that hides it)
--     Bed = the sound under it all, Music = { "CueWonder", "open", 1.25 } the film's music, its payoff on that second
--     Cards = the shot on which the name appears; 0.65 s later the odds set off, and the size waits until they have landed
--     Exits + Arrive: see Exits.luau. What the two do with each other in `hero` and `two` is not in a world: Takes puts it in
--     Faces = true: the face goes with every pose (awe, wince, laugh, else calm). Without it the copy of the player keeps the eyes
--     it was made with, and those are shut when he blinked in that moment
--   PLAN:Now(film, short, dt) -> w, shot, u    the whole-film second to pose the world for, the running shot, how far it is;
--                                                 after the film w runs on, so the last picture keeps moving
--
-- SET: modelled pieces (tools/art/reveal_worlds.py) that move together with one BulkMoveTo a frame.
--   local set = Kit.Set(env, "Sacred")
--   local bell = set:Piece("Bell", { Scale = 1.6, Color = c, Material = m, Alpha = 0, World = "Stage", Shadow = true })
--     Middle = true: it turns round its own middle, and piece.Home says where that is in the model
--   set:Put(bell, cf)      its turning point at a set-space CFrame;  set:Hide(bell);  set:Flush(film) after the last Put
--
-- FAR: on a phone's low graphics levels the engine draws nothing that stands farther than 500, 800, 1200 or 1600 studs from the
-- lens (levels 1 to 4, Roblox's table of November 2026). Pieces and ribbons made with Far = true are drawn nearer and as much
-- smaller, all by one factor and seen from the running picture's lens, so the picture stays the same.
--   set.Reach = 480        how far from the lens the farthest of them may stand: more than whatever is in front of them
--   Far = "Team", set.Near.Team = 0.7      a group with a factor of its own
--
-- EDGES: the film's own black bars join in. A strip of the world (feathers, fire, gear teeth) grows out of both bars.
--   set:Edge("EdgeSacred", round)     once; its picture is a strip that tiles sideways, right side up for the lower bar;
--                                     round = it grows as a whole instead of upwards only, so that a moon stays round
--   set:Grow(u, along, color)         every frame: u = how far out (0 not there, 1 all of it, more = a surge), along = how far
--                                     it has run sideways, in strips; the two bars run against each other
--   Kit.Ride(w, { { 0, 0.1 }, { 3, -0.5 } })   how far something has come that runs 0.1 a second from 0 and -0.5 from 3
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Client = script.Parent.Parent.Parent
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local Film = require(Client:WaitForChild("Cine"):WaitForChild("Film")) :: any
local Art = require(script.Parent:WaitForChild("RareWorldArt")) :: any

local Kit = {}
Kit.FX = FXKit
Kit.Ray = FXKit.tex("aura_ray") or FXKit.T.beamSoft -- a shaft of light painted for ribbons: its length runs down the picture
Kit.Art = Art

local FAR = CFrame.new(0, 7000, 0) -- where hidden pieces wait: high up, far outside every shot

-- curves ----------------------------------------------------------------------------------------------------------------

function Kit.seg(t: number, a: number, b: number): number
	return math.clamp((t - a) / (b - a), 0, 1)
end

function Kit.smooth(t: number, a: number, b: number): number
	local u = math.clamp((t - a) / (b - a), 0, 1)
	return u * u * (3 - 2 * u)
end

function Kit.out(t: number, a: number, b: number, p: number?): number
	return 1 - (1 - math.clamp((t - a) / (b - a), 0, 1)) ^ (p or 3)
end

function Kit.into(t: number, a: number, b: number, p: number?): number
	return math.clamp((t - a) / (b - a), 0, 1) ^ (p or 3)
end

-- goes past the end and comes back, as a thing with weight does
function Kit.back(t: number, a: number, b: number, over: number?): number
	local u = math.clamp((t - a) / (b - a), 0, 1) - 1
	local s = over or 1.4
	return 1 + (s + 1) * u * u * u + s * u * u
end

-- 0, up to 1 at second t within `rise` seconds, then dying away
function Kit.Surge(w: number, t: number, rise: number, fall: number): number
	return if w < t then math.max(0, 1 - (t - w) / rise) ^ 2 else math.exp((t - w) * fall)
end

function Kit.Ride(w: number, legs: { { number } }): number
	local d = 0
	for i, leg in legs do
		local till = if legs[i + 1] then legs[i + 1][1] else math.huge
		d += leg[2] * math.max(0, math.min(w, till) - leg[1])
	end
	return d
end

function Kit.lerp(a: number, b: number, u: number): number
	return a + (b - a) * u
end

-- the same number for the same i, 0..1
function Kit.rnd(i: number, salt: number?): number
	local v = math.sin(i * 127.1 + (salt or 0) * 311.7) * 43758.5453
	return v - math.floor(v)
end

-- plan ------------------------------------------------------------------------------------------------------------------

local Plan = {}
Plan.__index = Plan

-- the face that goes with a pose
local MOOD: { [any]: string } = {
	gasp = "awe", awe = "awe", lookBack = "awe", lookBackGust = "awe", reach = "awe", reachOut = "awe", reachUp = "awe", touch = "awe", peek = "awe", leanIn = "awe", flail = "awe", lifted = "awe",
	kneel = "awe", handsToCheeks = "awe", handsOnHead = "awe", mouthCovered = "awe", leanCurious = "awe", peekFingers = "awe", startleJump = "awe", backAway = "awe", kneesGiveWay = "awe", wipeEyes = "awe",
	gustHit = "wince", flinch = "wince", shield = "wince", brace = "wince", brace2 = "wince", crouchPad = "wince", shieldFace = "wince",
	greetLow = "laugh", greetHigh = "laugh", coo = "laugh", laugh = "laugh", fistPump = "laugh", proud = "laugh", joy = "laugh", yes = "laugh",
	jumpForJoy = "laugh", fistPull = "laugh", bellyLaugh = "laugh", reachToPet = "laugh", hugPet = "laugh", hugSmall = "laugh", bowledOver = "laugh", clapping = "laugh", adoreIt = "laugh", pointAtIt = "laugh", openArms = "laugh",
}

-- an act of the player with the face that goes with it
function Kit.Act(env: any, pose: any, seconds: number, add: any?)
	env.Act(pose, seconds, add)
	env.Face(MOOD[pose] or "calm")
end

function Kit.Plan(shots: { any }): any
	local self = setmetatable({ List = shots, At = {}, AtShort = {}, Len = {}, LenShort = {}, Length = 0, Short = 0 }, Plan)
	for _, s in shots do
		local name, len, short = s[1], s[2], s[3]
		self.At[name], self.Len[name] = self.Length, len
		self.Length += len
		if short then
			self.AtShort[name], self.LenShort[name] = self.Short, short
			self.Short += short
		end
	end
	return self
end

-- a second inside a shot, whole-film seconds, on this film's clock; nil when the short film does not have that shot
function Plan.Time(self: any, name: string, at: number, short: boolean): number?
	if not short then
		return self.At[name] + at
	end
	local start = self.AtShort[name]
	return if start then start + at * self.LenShort[name] / self.Len[name] else nil
end

function Plan.NextKept(self: any, name: string): number
	local seen = false
	for _, s in self.List do
		if s[1] == name then
			seen = true
		end
		if seen and s[3] then
			return self.AtShort[s[1]]
		end
	end
	return 0
end

function Plan.Now(self: any, film: any, short: boolean, dt: number): (number, string, number)
	self = self.Run or self
	local T = film.T
	self.over = if T >= (if short then self.Short else self.Length) - 1e-3 then (self.over or 0) + dt else 0
	local name, u = self.List[1][1], 0
	for _, s in self.List do
		local at = if short then self.AtShort[s[1]] else self.At[s[1]]
		if at and T >= at then
			name = s[1]
			u = (T - at) / (if short then self.LenShort[name] else self.Len[name])
		end
	end
	return self.At[name] + math.min(u, 1) * self.Len[name] + self.over, name, math.min(u, 1)
end

function Plan.Film(self: any, env: any, short: boolean, o: any): any
	-- this film's version (Takes): its ending, and an exit in place of the world's own arrival, which may take another time
	local Takes = require((script.Parent :: Instance):FindFirstChild("Takes") :: ModuleScript) :: any -- (at every film: a test puts a newer one in)
	Takes.Dress(Kit, env, o)
	local lengths = if o.Exits then o.Exits.Dress(env, o) else nil
	local own = if short then self.Short else self.Length
	self.Run = nil
	if lengths then
		local list = {}
		for _, s in self.List do
			local len = lengths[s[1]]
			if len then
				table.insert(list, { s[1], len[1], len[2] })
			elseif len == nil then
				table.insert(list, s)
			end
		end
		self.Run = Kit.Plan(list)
		self = self.Run
	end
	local shots, cues, slow = {}, {}, {}
	for _, s in self.List do
		local at = if short then self.AtShort[s[1]] else self.At[s[1]]
		if at then
			local shot = table.clone(assert(o.Shots[s[1]], "no shot " .. s[1]))
			shot.At, shot.Name = at, s[1]
			table.insert(shots, shot)
		end
	end
	for _, s in o.Slow or {} do
		local at = self:Time(s[1], s[2], short)
		if at then
			table.insert(slow, { At = at, Speed = s.Speed, For = if short then s.For * 0.7 else s.For, In = s.In, Out = s.Out })
		end
	end
	-- the real seconds from one film second to another: the same clock run through once
	local clock = Film.new({ Shots = shots, Slow = slow, Length = if short then self.Short else self.Length, Calm = env.Calm,
		Pace = if short then 1 else env.Pace, Least = if short then nil else env.Least })
	local passed = {}
	while clock.T < clock.Length do
		clock:Step(1 / 60)
		table.insert(passed, clock.T)
	end
	local function real(t: number): number
		for i, T in passed do
			if T >= t then
				return i / 60
			end
		end
		return #passed / 60
	end
	for _, c in o.Cues or {} do
		if (c.Only == "Whole" and short) or (c.Only == "Short" and not short) then
			continue
		end
		local state = c.Act or c.Gaze ~= nil or c.Light or c.Sky or (c.Do and not c.Loose)
		local at = self:Time(c[1], c[2], short)
		if not at then
			if not state then
				continue
			end
			at = self:NextKept(c[1])
		end
		at = math.max(at - (c.Ahead or 0), 0)
		if c.Sfx or c.Shake then
			local opts = c.Opts
			local land = c.Land and self:Time(c.Land[1], c.Land[2], short)
			if land then
				opts = table.clone(opts or {})
				opts.Land = math.max(real(land) - real(at), 0)
			end
			table.insert(cues, { At = at, Sfx = c.Sfx, Opts = opts, Shake = c.Shake, Real = land ~= nil })
			if c.Gap then
				table.insert(cues, { At = passed[math.max(math.floor(real(at) * 60) - 9, 1)], Sfx = "Hush", Opts = { For = 0.4, To = 0.06 } })
			end
		end
		if c.Flash then
			table.insert(cues, { At = at, Do = function()
				env.Flash(c.Flash[1], c.Flash[2])
			end })
		end
		if state then
			table.insert(cues, { At = at, Keep = true, Do = function(film)
				if c.Sky then
					Kit.Sky(env, c.Sky)
				end
				if c.Light then
					Kit.Light(env, c.Light[1], c.Light[2])
				end
				if c.Act then
					env.Act(c.Act[1], c.Act[2], c.Act[3])
					if o.Faces or c.Mood then
						env.Face(MOOD[c.Act[1]] or "calm")
					end
				end
				if c.Gaze ~= nil then
					env.Gaze(c.Gaze or nil)
				end
				if c.Do then
					c.Do(film)
				end
			end })
		elseif c.Do then
			table.insert(cues, { At = at, Do = c.Do })
		end
	end
	if o.Bed then
		table.insert(cues, { At = 0.02, Sfx = o.Bed })
	end
	if o.Music then
		table.insert(cues, { At = 0.04, Sfx = o.Music[1], Real = true, Opts = { Land = real(self:Time(o.Music[2], o.Music[3], short) :: number) } })
	end
	if o.Cards then
		local at = (if short then self.AtShort[o.Cards] else self.At[o.Cards]) + 0.15
		for i, beat in { "Name", "Odds" } do
			table.insert(cues, { At = at + 0.65 * (i - 1), Do = function()
				env.Card(beat)
			end })
		end
	end
	for i, c in cues do -- a stable order: the cues of one moment run as they were written
		(c :: any).Order = i
	end
	table.sort(cues, function(a: any, b: any)
		return if a.At == b.At then a.Order < b.Order else a.At < b.At
	end)
	local length = if short then self.Short else self.Length
	return { Shots = shots, Cues = cues, Slow = slow, Length = length, Shift = length - own }
end

-- sky and light -----------------------------------------------------------------------------------------------------------

-- a sky of this kit's own art by name, or one the shared film knows
function Kit.Sky(env: any, name: string, orient: Vector3?)
	env.Sky(Art.Sky[name] or name, orient)
end

-- the light goes to these values; what is not named keeps its last target, and the storm's haze is gone unless it is named
local CLEAR = { Haze = 0, Glare = 0, AtmosphereDensity = 0.05, AtmosphereColor = Color3.fromRGB(206, 216, 240), AtmosphereDecay = Color3.fromRGB(120, 140, 190), FogEnd = 100000, ExposureCompensation = 0 }
function Kit.Light(env: any, values: { [string]: any }, seconds: number)
	local all = env.RareLight or table.clone(CLEAR)
	env.RareLight = all
	for k, v in values do
		all[k] = v
	end
	env.Light(all, seconds)
end

-- pictures and skies must be in memory before the film cuts to them
function Kit.Preload(env: any, skies: { string }?, pictures: { string }?)
	local list: { any } = {}
	for _, name in skies or {} do
		local ids = Art.Sky[name]
		if ids then
			local s = Instance.new("Sky")
			s.SkyboxBk, s.SkyboxDn, s.SkyboxFt, s.SkyboxLf, s.SkyboxRt, s.SkyboxUp = ids[1], ids[2], ids[3], ids[4], ids[5], ids[6]
			table.insert(list, s)
		end
	end
	for _, name in pictures or {} do
		if Art.Picture[name] then
			table.insert(list, Art.Picture[name])
		end
	end
	FXKit.load(list)
end

-- a colour over the whole picture that this kit moves by hand (the film's own grades stay the film's)
function Kit.Tint(env: any): ColorCorrectionEffect
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Name = "RareWorldTint"
	cc.Parent = Lighting
	env.RareTint = cc
	return cc
end

-- pieces ------------------------------------------------------------------------------------------------------------------

local Set = {}
Set.__index = Set

function Kit.Set(env: any, world: string): any
	local folder = Instance.new("Folder")
	folder.Name = "Rare" .. world
	folder.Parent = env.Folder
	return setmetatable({ Env = env, World = world, Folder = folder, parts = {}, cfs = {}, Far = {}, Near = {}, Reach = 760, Bursts = {}, Emitters = {}, Queue = {} }, Set)
end

-- a piece, a ribbon, a stream or a picture's board becomes one of the far things
function Set.MarkFar(self: any, p: any, group: any): any
	if p.Part then
		local name = if type(group) == "string" then group else "All"
		self.Far[name] = self.Far[name] or {}
		table.insert(self.Far[name], p)
		p.Far, p.At = true, FAR
	end
	return p
end

function Set.Piece(self: any, name: string, o: any?): any
	local opt = o or {}
	local world = opt.World or self.World
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local root = assets and assets:FindFirstChild("RevealWorlds")
	local dir = root and root:FindFirstChild(world)
	local src = dir and dir:FindFirstChild(name)
	local k = opt.Scale or 1
	if not src then
		warn("RareWorldKit: piece missing", world, name)
		return { K = k, Pivot = Vector3.zero, Size = Vector3.one }
	end
	local part = (src :: MeshPart):Clone()
	if k ~= 1 then
		part.Size *= k
	end
	if opt.Color then
		part.Color = opt.Color
	end
	if opt.Material then
		part.Material = opt.Material
	end
	part.Transparency = opt.Alpha or 0
	part.CastShadow = opt.Shadow == true
	part.CFrame = self.Env.Space * FAR
	part.Parent = opt.Parent or self.Folder
	local pivot = (part:GetAttribute("Pivot") or Vector3.zero) * k
	local p = { Part = part, K = k, Pivot = if opt.Middle then Vector3.zero else pivot, Middle = opt.Middle, Home = -pivot, Size = part.Size, Hidden = true }
	return if opt.Far then self:MarkFar(p, opt.Far) else p
end

function Set.Put(self: any, p: any, cf: CFrame)
	if not p.Part then
		return
	end
	p.Hidden = false
	if p.Far then
		p.At = cf * CFrame.new(-p.Pivot) -- Set.Draw puts it nearer to the lens
		return
	end
	table.insert(self.parts, p.Part)
	table.insert(self.cfs, self.Env.Space * cf * CFrame.new(-p.Pivot))
end

function Set.Hide(self: any, p: any)
	if not p.Part or p.Hidden then
		return
	end
	p.Hidden = true
	table.insert(self.parts, p.Part)
	table.insert(self.cfs, self.Env.Space * FAR)
end

-- the far things for a lens at the set point `eye`
function Set.Draw(self: any, eye: Vector3)
	local cut = self.Eye == nil or (eye - self.Eye).Magnitude > 12
	self.Eye = eye
	for name, group in self.Far do
		local k = self.Near[name]
		if not k then
			local far = 1
			for _, p in group do
				if not p.Hidden and not p.Beam then
					far = math.max(far, (p.At.Position - eye).Magnitude)
				end
			end
			k = math.clamp(math.floor(self.Reach / far * 20) / 20, 0.05, 1) -- in steps, so that a size is seldom set anew
		end
		for _, p in group do
			if p.Hidden then
				continue
			end
			if p.Near ~= k then
				p.Near = k
				if p.Beam then
					p.Beam.Attachment1.Position = (p.d - p.a) * k
					p.Beam.CurveSize0, p.Beam.CurveSize1 = (p.b - p.a).Magnitude * k, (p.d - p.c).Magnitude * k
					p.Beam.Width0, p.Beam.Width1 = p.Wide0 * k, p.Wide1 * k
				else
					p.Part.Size = p.Size * (p.Now or Vector3.one) * k
				end
				if p.Trail then
					p.Trail.Attachment0.Position, p.Trail.Attachment1.Position = Vector3.new(0, p.Tail / 2 * k, 0), Vector3.new(0, -p.Tail / 2 * k, 0)
				end
			end
			if p.Trail and cut then
				p.Trail:Clear() -- else it would run across the picture from where the last lens saw it
			end
			table.insert(self.parts, p.Part)
			table.insert(self.cfs, self.Env.Space * (p.At.Rotation + eye:Lerp(p.At.Position, k)))
		end
	end
end

function Set.Flush(self: any, film: any?)
	if film and next(self.Far) then
		-- the picture that comes next, asked through a stand-in: the film keeps no trace of it
		local ask = self.Ask or setmetatable({}, { __index = film })
		self.Ask = ask
		table.clear(ask)
		ask.viewT = film.Real
		self:Draw(self.Env.Space:PointToObjectSpace((ask:View()).Position))
	end
	local q = table.remove(self.Queue, 1)
	if q then
		self:Fire(q.name, q.at, q.color, q.scale)
	end
	if #self.parts > 0 then
		Workspace:BulkMoveTo(self.parts, self.cfs, Enum.BulkMoveMode.FireCFrameChanged)
		table.clear(self.parts)
		table.clear(self.cfs)
	end
end

-- resizes a piece: k = one number or a stretch along its own axes, of the size it was made with
function Set.Size(_self: any, p: any, k: number | Vector3)
	local v = if type(k) == "number" then Vector3.one * k else k :: Vector3
	if p.Part and (not p.Now or (p.Now - v).Magnitude > 0.004) then
		p.Now = v
		p.Part.Size = p.Size * v * (p.Near or 1)
		if not p.Middle then
			p.Pivot = (p.Part:GetAttribute("Pivot") or Vector3.zero) * p.K * v
		end
	end
end

-- a part that is not a piece of this set (the shared plain's stones), to a world CFrame
function Set.Move(self: any, part: BasePart, cf: CFrame)
	table.insert(self.parts, part)
	table.insert(self.cfs, cf)
end

function Set.Away(self: any, part: BasePart)
	table.insert(self.parts, part)
	table.insert(self.cfs, self.Env.Space * FAR)
end

-- a plain part of the set (a sheet of water, a picture's board, the holder of a light)
function Set.Part(self: any, name: string, size: Vector3, cf: CFrame?, props: any?): BasePart
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Material = Enum.Material.SmoothPlastic
	p.Size = size
	p.CFrame = self.Env.Space * (cf or FAR)
	for k, v in props or {} do
		(p :: any)[k] = v
	end
	p.Parent = self.Folder
	return p
end

-- a picture that gives its own light, on an unseen board; it shows on the side the board's front (-Z) faces, and with
-- `both` on the back too. Returns the board and its images
function Set.Picture(self: any, picture: string, size: Vector2, bright: number, both: boolean?): (BasePart, { ImageLabel })
	local board = self:Part("Picture" .. picture, Vector3.new(size.X, size.Y, 0.2), nil, { Transparency = 1 })
	local images = {}
	for _, face in if both then { Enum.NormalId.Front, Enum.NormalId.Back } else { Enum.NormalId.Front } do
		local gui = Instance.new("SurfaceGui")
		gui.Face = face
		gui.LightInfluence = 0
		gui.Brightness = bright
		gui.MaxDistance = 0
		gui.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
		gui.CanvasSize = Vector2.new(512, math.floor(512 * size.Y / size.X + 0.5))
		gui.Adornee = board
		local im = Instance.new("ImageLabel")
		im.BackgroundTransparency = 1
		im.Size = UDim2.fromScale(1, 1)
		im.Image = Art.Picture[picture] or ""
		im.Parent = gui
		gui.Parent = board
		table.insert(images, im)
	end
	return board, images
end

-- a picture's board as a piece that Put and Size move
function Set.Board(self: any, board: BasePart, far: any): any
	local p = { Part = board, K = 1, Pivot = Vector3.zero, Size = board.Size, Hidden = true }
	return if far then self:MarkFar(p, far) else p
end

-- that picture let into the ground: round `at`, `wide` studs across, turned by `turn`
function Set.Lay(self: any, board: BasePart, at: Vector3, wide: number, turn: number)
	board.Size = Vector3.new(wide, wide, 0.2)
	board.CFrame = self.Env.Space * CFrame.new(at.X, 0.06, at.Z) * CFrame.Angles(0, turn, 0) * CFrame.Angles(math.pi / 2, 0, 0)
end

-- light and particles -------------------------------------------------------------------------------------------------------

function Set.Lamp(self: any, range: number, color: Color3, bright: number): any
	local p = self:Part("Lamp", Vector3.one, nil, { Transparency = 1 })
	local l = Instance.new("PointLight")
	l.Range, l.Color, l.Brightness, l.Shadows = range, color, bright, false
	l.Parent = p
	return { Part = p, Light = l, Pivot = Vector3.zero, Hidden = true, K = 1, Size = Vector3.one }
end

-- (owner, 2026-12-22: "Make sure that the artstyle for everything is the same, The blocky cartoon one of the clouds"): the films'
-- light comes in blocks (tools/art/reveal_sparks.py), as big and as bright as the round pictures were. A spark is a cube in the same
-- halo, a line or a gust is a row of blocks, a ring on the ground, a petal and a feather are laid of blocks, a bubble is a plain cube. Smoke and dust are
-- pictures of block cloud already
local FT = FXKit.T
local BLOCKS: { [string]: any }, PUFFS: { [string]: number } = {}, {}
local function swap(names: { string }, to: string?, k: number, sheet: boolean?, squash: number?)
	for _, name in names do
		if FT[name] and to then
			BLOCKS[FT[name]] = { Tex = to, K = k, Sheet = sheet, Squash = squash }
		end
	end
end
swap({ "ember" }, FXKit.tex("vfx_cubeglow_fb"), 1, true)
swap({ "glow" }, FXKit.tex("vfx_cubeglow_fb"), 1.3, true) -- its halo is the smaller one
swap({ "bubble" }, FT.cubes, 0.75, true)
swap({ "line", "streak" }, FXKit.tex("vfx_cubestreak"), 1)
swap({ "wisp" }, FXKit.tex("vfx_cubestreak"), 1, nil, 0.7) -- a gust is a longer and thinner row
swap({ "ring", "ringHd" }, FXKit.tex("vfx_cubering"), 1)
swap({ "petal" }, FXKit.tex("vfx_cubepetal"), 1)
swap({ "feather" }, FXKit.tex("vfx_cubefeather"), 1)
for name, share in { smoke = 0.5, dust = 0.65 } do -- a block cloud is solid where the soft one let most of the light through: fewer of them cover as much
	if FT[name] then
		PUFFS[FT[name]] = share
	end
end
local function mapped(s: NumberSequence, fn: (number) -> number, spread: number): NumberSequence
	local kp = {}
	for i, p in s.Keypoints do
		kp[i] = NumberSequenceKeypoint.new(p.Time, fn(p.Value), p.Envelope * spread)
	end
	return NumberSequence.new(kp)
end
local function blocky(spec: any, day: boolean): any
	local to = BLOCKS[spec.tex or ""]
	if to then
		local s = table.clone(spec)
		s.tex, s.book, s.grid = to.Tex, if to.Sheet then "pick" else nil, if to.Sheet then 2 else nil
		s.size = mapped(spec.size, function(v: number): number
			return v * to.K
		end, to.K)
		if not to.Sheet then
			s.rot = if spec.orient == Enum.ParticleOrientation.VelocityParallel then NumberRange.new(-90) else spec.rot -- a row's head is at the top of its picture: turned so, it leads
			s.squash = if to.Squash then FXKit.seq({ to.Squash }) else spec.squash
		elseif spec.orient then
			s.rot, s.squash = NumberRange.new(0), FXKit.seq({ 1.3 })
		else
			s.rot, s.spin = nil, spec.spin or NumberRange.new(-220, 220)
		end
		return s
	elseif PUFFS[spec.tex or ""] then
		local s = table.clone(spec)
		s.light = math.min(spec.light or 1, if day then 0.1 else 0.2) -- (more, and its blocks run together in one white)
		local kp, all = {}, (spec.color or ColorSequence.new(Color3.new(1, 1, 1))).Keypoints
		for i, p in all do -- it begins nearer to the tint it ends in: the shading of its blocks shows
			kp[i] = ColorSequenceKeypoint.new(p.Time, p.Value:Lerp(all[#all].Value, 0.4):Lerp(Color3.new(), if day then 0.14 else 0.05))
		end
		s.color = ColorSequence.new(kp)
		return s
	end
	return spec
end

-- in a film at double speed its particles live at double speed too: their smoke does not stand before the next picture
local function quick(spec: any, k: number): any
	if k == 1 then
		return spec
	end
	local s = table.clone(spec)
	local function times(r: NumberRange?, by: number): NumberRange?
		return if r then NumberRange.new(r.Min * by, r.Max * by) else nil
	end
	s.life, s.speed, s.spin = times(spec.life, 1 / k), times(spec.speed, k), times(spec.spin, k)
	s.drag, s.accel = if spec.drag then spec.drag * k else nil, if spec.accel then spec.accel * k * k else nil
	return s
end

-- a named burst: a list of layers, or one layer of FXKit.recipe
function Set.Burst(self: any, name: string, layers: any)
	local list = {}
	local rate = self.Env.Rate or 1
	for i, l in FXKit.layers(layers) do
		list[i] = if l.flash and l.spec.tex == FT.glow then l -- (a flash is light, no thing)
			else { n = math.ceil(l.n * (PUFFS[l.spec.tex or ""] or 1)), tint = l.tint, flash = l.flash, spec = quick(blocky(l.spec, self.Env.Tier <= 3), rate) }
	end
	self.Bursts[name] = FXKit.burst(self.Folder, name, list)
	for _, l in self.Bursts[name].layers do
		table.insert(self.Emitters, l.e)
	end
end

function Set.Fire(self: any, name: string, at: Vector3 | CFrame, color: Color3?, scale: number?)
	local b = self.Bursts[name]
	if b then
		local cf = if typeof(at) == "CFrame" then at else CFrame.new(at)
		FXKit.play(b, self.Env.Space * cf, color, scale, self.Env.Calm)
	end
end

-- one burst in several places. All that an emitter is told in one frame comes out where it stands at the end of that frame, so
-- each place gets a frame of its own
function Set.FireAll(self: any, name: string, places: { any }, color: Color3?, scale: number?)
	for _, at in places do
		table.insert(self.Queue, { name = name, at = at, color = color, scale = scale })
	end
end

-- a stream that runs until Rate is 0 again, out of a box or a point. spec = FXKit.emitter's
function Set.Stream(self: any, name: string, size: Vector3, spec: any): any
	local p = self:Part("Stream" .. name, size, nil, { Transparency = 1 })
	spec.rate = spec.rate or 0
	local rate = self.Env.Rate or 1
	local e = FXKit.emitter(p, quick(blocky(spec, self.Env.Tier <= 3), rate))
	table.insert(self.Emitters, e)
	return { Part = p, Emitter = e, Pivot = Vector3.zero, Hidden = true, K = 1, Size = size, Share = rate * (PUFFS[spec.tex or ""] or 1) }
end

function Set.Rate(self: any, stream: any, rate: number)
	local e: ParticleEmitter = stream.Emitter
	local r = math.floor(rate * (stream.Share or 1) * FXKit.DeviceScale * (if self.Env.Calm then 0.4 else 1) + 0.5)
	if e.Rate ~= r then
		e.Rate = r
		e.Enabled = r > 0
	end
end

-- at a cut to a close-up: nothing that was flying about before hangs right in front of the lens
function Set.Clear(self: any)
	for _, e in self.Emitters do
		e:Clear()
	end
end

-- particles run on the film's clock too: slow motion slows them, a stopped second holds them in the air
function Set.Clock(self: any, speed: number)
	local s = math.clamp(math.floor(speed * 20 + 0.5) / 20, 0, 1)
	if self.speed ~= s then
		self.speed = s
		for _, e in self.Emitters do
			e.TimeScale = s
		end
	end
end

-- ribbons, trails, mirrors --------------------------------------------------------------------------------------------------

-- a cubic curve, the same one a Beam draws between two attachments
function Kit.Bezier(a: Vector3, b: Vector3, c: Vector3, d: Vector3, u: number): Vector3
	local v = 1 - u
	return a * (v * v * v) + b * (3 * v * v * u) + c * (3 * v * u * u) + d * (u * u * u)
end

-- the edges ---------------------------------------------------------------------------------------------------------------
local WHITE = Color3.new(1, 1, 1)
local BAR = 0.09 -- RevealUI's letterbox bars, of the screen's height
local EDGE, EDGE_ON_BAR, EDGE_SHAPE = 0.078, 9 / 48, 1024 / 192 -- a strip's height, how much of it lies on the bar, its width by its height

local function bars(): Instance?
	local player = Players.LocalPlayer
	local gui = player and player:FindFirstChildOfClass("PlayerGui")
	return gui and gui:FindFirstChild("RevealBars")
end

function Set.Edge(self: any, picture: string, round: boolean?)
	local gui = bars()
	local view = (Workspace.CurrentCamera :: Camera).ViewportSize
	self.Edges, self.Round = {}, round == true
	self.Strip = EDGE * EDGE_SHAPE * view.Y / view.X -- one strip's share of the screen's width
	for i, name in { "Top", "Bottom" } do
		local bar = gui and gui:FindFirstChild(name)
		if bar then
			local im = Instance.new("ImageLabel")
			im.Name = "WorldEdge"
			im.BackgroundTransparency = 1
			im.Image = Art.Picture[picture] or ""
			im.ScaleType = Enum.ScaleType.Tile
			im.AnchorPoint = Vector2.new(0.5, if i == 1 then 0 else 1)
			im:SetAttribute("AnchorReason", "grows out of the letterbox bar's inner edge")
			im.Rotation = if i == 1 then 180 else 0
			im.ZIndex = 2
			im.Visible = false
			im.Parent = bar
			self.Edges[i] = im
		end
	end
end

function Set.Grow(self: any, u: number, along: number, color: Color3?)
	if self.Env.Calm then
		u, along = math.min(u, 0.9), 0
	end
	local tall, strip = EDGE / BAR * u, self.Strip * (if self.Round then math.max(u, 0.02) else 1)
	local on = EDGE / BAR * EDGE_ON_BAR * math.min(u, 1) -- a surge grows into the picture only: the bar carries the skip sign
	for i, im in self.Edges or {} do
		im.Visible = u > 0.02
		if im.Visible then
			-- the strips are laid from the middle of the screen outwards and run on to both its edges
			local left = 0.5 + strip * ((if i == 1 then -along else along) % 1 - math.ceil(0.5 / strip) - 1)
			im.Size = UDim2.fromScale(1 + 2 * strip, tall)
			im.TileSize = UDim2.fromScale(strip / (1 + 2 * strip), 1)
			im.Position = UDim2.fromScale(left + 0.5 + strip, if i == 1 then 1 - on else on)
			im.ImageColor3 = color or WHITE
		end
	end
end

-- one picture over the whole screen, bars and all; `at` = its middle, `wide` = its width in screens
function Set.Lens(self: any, picture: string, at: Vector2, wide: number): ImageLabel
	local im = Instance.new("ImageLabel")
	im.Name = "WorldLens"
	im.BackgroundTransparency = 1
	im.Image = Art.Picture[picture] or ""
	im.AnchorPoint = Vector2.new(0.5, 0.5)
	im.SizeConstraint = Enum.SizeConstraint.RelativeXX
	im.Size = UDim2.fromScale(wide, wide)
	im.Position = UDim2.fromScale(at.X, at.Y)
	im.ZIndex = 5
	im.Visible = false
	im.Parent = bars()
	self.Glass = im
	return im
end

-- how much of a ribbon is drawn, in 24 steps made once per kind: 0 = nothing, 1 = all of it, with a soft running end. A ribbon
-- that hangs in the sky fades in at its start and out at its end; `root` = bright from its first stud (it comes out of
-- something), `reach` = bright to its last (it runs into something).
local STEPS: { [string]: { NumberSequence } } = {}
local function steps(root: boolean, reach: boolean): { NumberSequence }
	local key = tostring(root) .. tostring(reach)
	if not STEPS[key] then
		local list = { [0] = NumberSequence.new(1) }
		for i = 1, 24 do
			local u = i / 24
			local ks = if root then { NumberSequenceKeypoint.new(0, 0.1) } else { NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(math.min(0.08, u * 0.5), 0.1) }
			if i < 24 or not reach then
				table.insert(ks, NumberSequenceKeypoint.new(math.min(u, 0.9), 0.1))
				table.insert(ks, NumberSequenceKeypoint.new(math.min(u + 0.1, 0.999), 1))
			end
			table.insert(ks, NumberSequenceKeypoint.new(1, if i < 24 or not reach then 1 else 0.1))
			list[i] = NumberSequence.new(ks)
		end
		STEPS[key] = list
	end
	return STEPS[key]
end

-- a ribbon of light through four set points. o = { Picture | Texture, Width, WidthEnd, Color, Bright, Glow (1 = it only adds
-- light, which turns white before anything bright; less = it covers what is behind it and keeps its colours), Tiles, Speed, Flat (lies
-- like a road; otherwise it stands like a curtain), Face (turns to the lens), Root and Reach (see steps above), Segments, Far }
-- The engine runs a Beam's picture down its length (the picture's top at the first point, its left edge at the attachments' +Y)
-- and makes the ribbon as wide as that Y axis points, so pictures for ribbons are painted lying on their side.
function Set.Ribbon(self: any, a: Vector3, b: Vector3, c: Vector3, d: Vector3, o: any): any
	local holder = self:Part("Ribbon", Vector3.one, CFrame.new(a), { Transparency = 1 })
	local r: any = { a = a, b = b, c = c, d = d, step = -1, Part = holder, Pivot = Vector3.zero, K = 1, Size = Vector3.one, Steps = steps(o.Root == true, o.Reach == true) }
	local function frame(at: Vector3, to: Vector3): CFrame
		local x = to.Unit
		local side = x:Cross(Vector3.yAxis)
		side = if side.Magnitude < 1e-3 then Vector3.zAxis else side.Unit
		return self.Env.Space * CFrame.fromMatrix(at, x, if o.Flat then side else side:Cross(x))
	end
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a0.Parent, a1.Parent = holder, holder
	a0.WorldCFrame, a1.WorldCFrame = frame(a, b - a), frame(d, d - c)
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = a0, a1
	beam.CurveSize0, beam.CurveSize1 = (b - a).Magnitude, (d - c).Magnitude
	beam.Width0, beam.Width1 = o.Width, o.WidthEnd or o.Width
	beam.Texture = if o.Picture then Art.Picture[o.Picture] or "" else o.Texture or ""
	beam.TextureMode, beam.TextureLength, beam.TextureSpeed = Enum.TextureMode.Stretch, o.Tiles or 1, o.Speed or 0
	beam.LightEmission, beam.LightInfluence, beam.Brightness = o.Glow or 1, 0, o.Bright or 1.6
	beam.Color = o.Color or ColorSequence.new(Color3.new(1, 1, 1))
	beam.Segments = o.Segments or 40
	beam.FaceCamera = o.Face == true
	beam.Transparency = r.Steps[0]
	beam.Enabled = false
	beam.Parent = holder
	r.Beam, r.Wide0, r.Wide1 = beam, beam.Width0, beam.Width1
	if o.Far then
		self:MarkFar(r, o.Far)
		r.At, r.Hidden = CFrame.new(a), false
	end
	return r
end

-- `from` = where it begins: the tail that follows the running end
function Set.Unroll(_self: any, r: any, u: number, from: number?)
	local i = math.floor(math.clamp(u, 0, 1) * 24 + 0.5)
	local j = math.floor(math.clamp(from or 0, 0, 1) * 24 + 0.5)
	if i + j * 100 ~= r.step then
		r.step = i + j * 100
		r.Beam.Enabled = i > j
		if j == 0 then
			r.Beam.Transparency = r.Steps[i]
		elseif i > j then
			local a, b = j / 24, math.min(i / 24, 0.97)
			r.Beam.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(a, 1), NumberSequenceKeypoint.new((a + b) / 2, 0.1), NumberSequenceKeypoint.new(b, 0.1), NumberSequenceKeypoint.new(1, 1) })
		end
	end
end

function Kit.OnRibbon(r: any, u: number): Vector3
	return Kit.Bezier(r.a, r.b, r.c, r.d, u)
end

-- a tail of light behind a moving piece
function Set.Trail(self: any, p: any, width: number, life: number, color: ColorSequence)
	local part = p.Part
	if not part then
		return
	end
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a0.Position, a1.Position = Vector3.new(0, width / 2, 0), Vector3.new(0, -width / 2, 0)
	a0.Parent, a1.Parent = part, part
	local t = Instance.new("Trail")
	t.Attachment0, t.Attachment1 = a0, a1
	t.Lifetime, t.Color, t.LightEmission, t.LightInfluence, t.FaceCamera = life, color, 1, 0, true
	t.WidthScale = NumberSequence.new(1, 0)
	t.Transparency = NumberSequence.new(0.1, 1)
	t.Parent = part
	p.Trail, p.Tail = t, width
	return t
end

-- a still copy of a model that follows it part by part: Set:Mirror stands it on its head under a sheet of water at y 0,
-- Set:Ghost holds it at a set-space offset. Parts that reach out sideways (wings) are turned over, the others side for side.
function Set.Copy(self: any, model: Model?, look: any?): any
	local list = {}
	for _, d in if model then model:GetDescendants() else {} do
		-- a hidden pet is copied all the same: only its unseen root and the lids of its open eyes are left out
		if d:IsA("BasePart") and d:GetAttribute("Kind") ~= "lid" and (d.Transparency < 1 or (d:IsA("MeshPart") and d.Name ~= "Root" and d.Name ~= "HumanoidRootPart")) then
			local was = d.Archivable
			d.Archivable = true
			local c = d:Clone()
			d.Archivable = was
			for _, x in c:GetDescendants() do
				if not (x:IsA("SpecialMesh") or x:IsA("SurfaceAppearance") or x:IsA("Decal")) then
					x:Destroy()
				end
			end
			c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
			if c.Transparency >= 1 then
				c.Transparency = 0
			end
			for k, v in look or {} do
				(c :: any)[k] = v
			end
			c.CFrame = self.Env.Space * FAR
			c.Parent = self.Folder
			table.insert(list, { from = d, to = c })
		end
	end
	return list
end

function Set.HideCopy(self: any, copy: any)
	if copy.off then
		return
	end
	copy.off = true
	for _, p in copy do
		if type(p) == "table" then
			table.insert(self.parts, p.to)
			table.insert(self.cfs, self.Env.Space * FAR)
		end
	end
end

function Set.Mirror(self: any, copy: any, body: CFrame)
	if self.Env.Row then
		self:HideCopy(copy)
		return
	end
	copy.off = false
	local space, inv = self.Env.Space, self.Env.Space:Inverse()
	local side = body.RightVector
	for _, p in ipairs(copy) do
		local cf = inv * p.from.CFrame
		local at, right, up, back = cf.Position, cf.RightVector, cf.UpVector, cf.LookVector * -1
		local flip = function(v: Vector3): Vector3
			return Vector3.new(v.X, -v.Y, v.Z)
		end
		local wing = math.abs((at - body.Position):Dot(side)) > p.from.Size.Magnitude * 0.3
		local m = if wing then CFrame.fromMatrix(flip(at), flip(right), -flip(up), flip(back)) else CFrame.fromMatrix(flip(at), -flip(right), flip(up), flip(back))
		table.insert(self.parts, p.to)
		table.insert(self.cfs, space * m)
	end
end

-- the picture of a body in an upright mirror: `at` is a set point on the glass, `n` the way it faces (flat, unit)
function Set.Reflect(self: any, copy: any, at: Vector3, n: Vector3, body: CFrame)
	copy.off = false
	local space, inv = self.Env.Space, self.Env.Space:Inverse()
	local side = body.RightVector
	local function flip(v: Vector3): Vector3
		return v - n * (2 * v:Dot(n))
	end
	for _, p in ipairs(copy) do
		local cf = inv * p.from.CFrame
		local pos, right, up, back = cf.Position, cf.RightVector, cf.UpVector, -cf.LookVector
		local wing = math.abs((pos - body.Position):Dot(side)) > p.from.Size.Magnitude * 0.3
		local to = at + flip(pos - at)
		table.insert(self.parts, p.to)
		table.insert(self.cfs, space * (if wing then CFrame.fromMatrix(to, flip(right), -flip(up), flip(back)) else CFrame.fromMatrix(to, -flip(right), flip(up), flip(back))))
	end
end

-- a copy as a giant: it moves with the small body, `k` times as large, its feet at the set-space CFrame `base`; `feet` is the
-- set-space CFrame of the small one's feet. The sizes follow k, so a giant can shrink into the small one
function Set.Giant(self: any, copy: any, base: CFrame, feet: CFrame, k: number)
	copy.off = false
	local space, inv = self.Env.Space, (self.Env.Space * feet):Inverse()
	local resize = math.abs((copy.k or 1) - k) > k * 0.004
	for _, p in ipairs(copy) do
		if resize then
			p.to.Size = p.from.Size * k
		end
		local rel = inv * p.from.CFrame
		table.insert(self.parts, p.to)
		table.insert(self.cfs, space * base * CFrame.new(rel.Position * k) * rel.Rotation)
	end
	if resize then
		copy.k = k
	end
end

function Set.Ghost(self: any, copy: any, move: CFrame)
	copy.off = false
	local space, inv = self.Env.Space, self.Env.Space:Inverse()
	for _, p in ipairs(copy) do
		table.insert(self.parts, p.to)
		table.insert(self.cfs, space * move * (inv * p.from.CFrame))
	end
end

-- turns the running sky (Kit.Sky must have set it). The engine turns it about Y, then X, then Z, each time round the world's
-- own axis (measured on Celestial's star trails, 2026-12-22): the reverse of ToOrientation, so the angles come from the way back.
function Kit.TurnSky(turn: CFrame)
	local sky = Lighting:FindFirstChildOfClass("Sky")
	if sky then
		local x, y, z = turn:Inverse():ToOrientation()
		sky.SkyboxOrientation = -Vector3.new(math.deg(x), math.deg(y), math.deg(z))
	end
end

-- the storm cloud off its place, `up` studs higher (0 = where it hovered)
function Kit.Raise(env: any, up: number)
	env.Cloud.At(CFrame.new(0, 1 + up, 0))
end

-- framing -----------------------------------------------------------------------------------------------------------------

-- the middle of the pet, set space
function Kit.PetMid(env: any, share: number?): Vector3
	return env.Marks.Pet + Vector3.new(0, env.PetSize.Y * (share or 0.5), 0)
end

-- `yaw` degrees to the camera's right of the front (+Z), `pitch` degrees up
local function from(yaw: number, pitch: number): Vector3
	local a, e = math.rad(yaw), math.rad(pitch)
	return Vector3.new(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
end

-- the pet alone over its name: it fills `share` of the picture's height (a long, low animal counts by its length) and stands
-- 0.38 up the picture, where the card ends. Returns a camera point and the point it looks at
function Kit.Hero(env: any, yaw: number, pitch: number, mm: number, share: number): (Vector3, Vector3)
	local size: Vector3 = env.PetSize
	local high = math.max(math.max(size.Y, math.max(size.X, size.Z) * 0.62) / share, (math.abs(env.Marks.Avatar.X - env.Marks.Pet.X) + 2.8) / 0.8) -- never so near that the edge cuts the player
	local tall = if env.Tier <= 6 then (env.Avatar.Height + 0.6) / 0.6 else 0 -- nor so near a small pet that the player loses his head: he acts
	local look = env.Marks.Pet + Vector3.new(0, if tall > high then 0.15 * tall else 0.12 * high, 0)
	local cam = look + from(yaw, pitch) * (mm * math.max(high, tall) / 24)
	return Vector3.new(cam.X, math.max(cam.Y, 0.5), cam.Z), look
end

-- a hero shot with a move of its own: `path(w)` = yaw, pitch and share as Kit.Hero takes them at that second of the whole film, and how
-- far above its place the lens looks. `now` = the world's second; a calm film stands where the path is at `rest`.
-- Returns Cam and Look for the shot
function Kit.Track(env: any, now: () -> number, mm: number, rest: number, path: (number) -> (number, number, number, number?)): (() -> Vector3, () -> Vector3)
	local function at(): (Vector3, Vector3)
		local yaw, pitch, share, up = path(if env.Calm then rest else now())
		local cam, look = Kit.Hero(env, yaw, pitch, mm, share)
		return env.Space * cam, env.Space * (look + Vector3.new(0, up or 0, 0))
	end
	return function(): Vector3
		return (at())
	end, function(): Vector3
		return (select(2, at()))
	end
end

-- the last picture: pet and player side by side over the card, room at the right for the number; `k` how far back
function Kit.Two(env: any, yaw: number, pitch: number, mm: number, k: number?): (Vector3, Vector3)
	local a, p = env.Marks.Avatar, env.Marks.Pet
	local size: Vector3 = env.PetSize
	local left, right = a.X - 2.2, p.X + math.max(size.X, size.Z) * 0.5
	local high = math.max(math.max(size.Y, env.Avatar.Height) / 0.5, (right - left) / 1.05) * (k or 1)
	local look = Vector3.new((left + right) / 2 + 0.08 * high, 0.13 * high, (a.Z + p.Z) / 2)
	local cam = look + from(yaw, pitch) * (mm * high / 24)
	return Vector3.new(cam.X, math.max(cam.Y, 0.5), cam.Z), look
end

-- how far back the rare worlds take that picture: over a phone's taller card two heads and a halo need more room below the bar
function Kit.Room(env: any): number
	return if env.Phone then 1.3 else 1.14
end

-- a frame for what stands on the horizon behind the pet as a camera at `cam` sees it: at the pet's feet, -Z away from the lens.
-- `first` = where that camera starts: a calm film stands still halfway between the two
function Kit.Behind(env: any, cam: Vector3, first: Vector3?): CFrame
	local p = env.Marks.Pet
	if env.Calm and first then
		cam = first:Lerp(cam, 0.5)
	end
	return CFrame.lookAt(p, p + Vector3.new(p.X - cam.X, 0, p.Z - cam.Z))
end

-- the row of all his pets (Pets/AllOfThem) follows in the same place: what stands on the horizon behind the one pet turns to a lens
-- that looks straight down -Z, and no picture of him or of that pet lies in the water any more
function Kit.Row(env: any)
	env.Row = true
	local r, at = env.Rare, CFrame.new(env.Marks.Pet)
	for name, cf in r and r.behind or {} do
		if typeof(cf) == "CFrame" then
			r.behind[name] = at
		end
	end
	if r and r.stage then
		r.stage = at
	end
end

-- the player's head, set space
function Kit.Head(env: any, up: number?): Vector3
	return env.Marks.Avatar + Vector3.new(0, env.Avatar.Height * (up or 0.86), 0)
end

-- a lens on the player's face that goes with the head, wherever the pose takes it. `dir` = from the head to the camera, set
-- space; head and shoulders fill `share` of the picture's height. Returns a camera point and a look point, both functions
function Kit.Face(env: any, dir: Vector3, mm: number, share: number, look: Vector3?): (() -> Vector3, () -> Vector3)
	local to = env.Space:VectorToWorldSpace(dir.Unit * env.Dist(2.7, mm, share))
	local at = env.Space:VectorToWorldSpace(look or Vector3.new(0, -0.3, 0))
	return function(): Vector3
		return env.Avatar.Head() + to
	end, function(): Vector3
		return env.Avatar.Head() + at
	end
end

-- a pose of a world's own (RevealDouble's joints and signs, degrees)
local function act(p: { [string]: Vector3 }): { [string]: Vector3 }
	for k, v in p do
		p[k] = v * math.rad(1)
	end
	return p
end
-- the far hand held out, palm up, for something that comes down to it
Kit.Catch = act({ Waist = Vector3.new(4, 8, 0), Neck = Vector3.new(8, 0, 0), LArm = Vector3.new(78, 0, 14), RArm = Vector3.new(4, 0, 12), LElbow = Vector3.new(26, 0, 0), RElbow = Vector3.new(22, 0, 0), LLeg = Vector3.new(10, 0, -6), RLeg = Vector3.new(-8, 0, 6), LKnee = Vector3.new(-12, 0, 0), RKnee = Vector3.new(-8, 0, 0) })
MOOD[Kit.Catch] = "awe"

-- the player's right hand, or the left one, as it is posed now, set space
function Kit.Hand(env: any, left: boolean?): Vector3
	local model = env.Avatar.Model
	local hand = left and model and (model:FindFirstChild("LeftHand") or model:FindFirstChild("Left Arm"))
	return env.Space:PointToObjectSpace(if hand then hand.Position else env.Avatar.Hand())
end

-- a world with a sky of its own does without the peaks and the cloud sea beyond the shared storm: Set.Open shows them, also
-- where nobody can see them. The plain is built for one film, so nothing has to come back
function Kit.NoFar(env: any)
	for _, part in env.Plain.Far do
		part:Destroy()
	end
	table.clear(env.Plain.Far)
end

-- what stands of the shared garden between the scene and the horizon steps out of the picture, its rocks from behind the laid floor on
function Kit.OpenView(env: any, half: number?)
	local inv = env.Space:Inverse()
	for from, group in { [0] = env.Plain.Columns, [-32] = env.Plain.Rubble } do
		for _, part in group do
			local at = inv * env.Plain.Home[part].Position
			if at.Z < from and math.abs(at.X) < (half or 50) then
				part.Parent = nil
			end
		end
	end
end

function Kit.Clean(env: any)
	local set = env.Rare and env.Rare.set
	for _, im in set and set.Edges or {} do
		im:Destroy()
	end
	if set and set.Glass then
		set.Glass:Destroy()
	end
	if env.RareTint then
		env.RareTint:Destroy()
		env.RareTint = nil
	end
end

return Kit
