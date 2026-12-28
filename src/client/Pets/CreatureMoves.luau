--!strict
-- CreatureMoves (2026-12-27, owner: "We could add special vfx / animations to each aswell"): the signature move and the signature
-- effect of each creature, as data in Pets/Moves (one module a section). How to write one: docs/CREATURE_MOVES.md.
--   New(rig, model, species) -> Handle?   nil for a pet without a move. rig = PetVisualController's (parts, joints, gait, h)
--   handle:Play(force?) -> boolean        starts it; force (a tap, the reveal) skips the cap of moves at once. Under Reduced Motion only
--                                         a forced one plays: small and slow, with a few particles
--   handle:Idle(now, may)                 now and then by itself, while `may` (a follower that stands near)
--   handle:Step(now)                      once a frame while handle.on, before the pose: fills body, turn, own, loose
--   handle:Stop()                         at once back to rest, its effects end
--   handle.paint = function(kind, spots, o)   a creature in a menu: no particles are drawn there and it makes no sound, so the menu paints its
--                                         effects itself (UI/EggCard)
--   handle.mine = function() -> boolean   whether it is the player's own pet: its sounds go before those of the others
--   M.Setup(env)                          env = { Low() , Calm() -> boolean, Sfx(key, opts), Shake(strength, seconds) }
-- PetVisualController adds the pose to what the pet does anyway: body moves the whole pet over its planted feet, turn[i] turns joint i
-- about its hinge, own[i] (0..1) = how far a leg follows the move instead of the ground, loose = the same for all legs (it is in the air).
local FXKit: any = nil
do
	local ok, res = pcall(function()
		return require((script.Parent :: any).Parent:WaitForChild("Flight", 10):WaitForChild("FXKit", 10) :: ModuleScript)
	end)
	if ok then
		FXKit = res
	end
end
local STUDIO = game:GetService("RunService"):IsStudio()
local M = {}

local IDENT = CFrame.new()
local WHITE = Color3.new(1, 1, 1)
local rad, sin, clamp = math.rad, math.sin, math.clamp
local LAG = 0.1 -- seconds from one piece of a tail or neck to the next
local MOST, PIECES = 3, 24 -- moves at once, unforced (one in Performance Mode); circling pieces at once
local NEAR = 45 -- studs from the camera within which a move shakes it
local VOICES, CARRY = 2, 35 -- creatures heard at once; studs another player's pet is heard from
local IDLE, OTHERS = 0.5, 0.35 -- how loud it is when it plays by itself, and when it is another player's (1 = tapped, or in its reveal)
local RING = 0.6 -- seconds its sounds may go on after the move

type Key = { number } -- second, pitch, yaw, roll (degrees), up, ahead, aside (shares of its height)
type Move = {
	Time: number,
	Pose: { [string]: { Key } },
	Shake: { { any } }?,
	Fx: { { any } }?,
	Sound: { { any } }?,
	Any: boolean?, -- for any creature (Moves/Top, a rarity's own show): what it does not have is left out
	Answers: { number }?,
}
type Track = { i: number, keys: { Key }, side: number, pair: boolean, lag: number, leg: boolean, jaw: boolean }

local env: any = { Low = function() return false end, Calm = function() return false end, Sfx = function() end, Shake = function() end }
function M.Setup(e: any)
	env = e
end

-- the data ------------------------------------------------------------------------------------------------------------
local DATA: { [string]: Move } = {}
for _, s in (script.Parent :: any):WaitForChild("Moves"):GetChildren() do
	if s:IsA("ModuleScript") then
		local ok, res = pcall(require, s)
		if ok then
			for id, move in res :: any do
				local fx = move.Fx or {}
				table.sort(fx, function(a, b)
					return a[1] < b[1]
				end)
				DATA[id] = move
			end
		else -- one broken section does not stop the others
			warn("[CreatureMoves] " .. s.Name .. ": " .. tostring(res))
		end
	end
end
function M.Has(species: string): boolean
	return DATA[species] ~= nil
end

local ZERO = { 0, 0, 0, 0, 0, 0 }
local function smooth(x: number): number
	x = clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
-- the track at t seconds: at rest before its first key's way in and after the last one, soft from key to key. w = how much of it is on
local function read(keys: { Key }, t: number, time: number, out: { number }): number
	local a, b = nil, nil
	for _, k in keys do
		if k[1] <= t then
			a = k
		else
			b = k
			break
		end
	end
	local t0, t1 = if a then a[1] else 0, if b then b[1] else time
	local u = if t1 > t0 then smooth((t - t0) / (t1 - t0)) else 1
	local wa, wb = 0, 0
	for n = 1, 6 do
		local x, y = if a then a[n + 1] or 0 else 0, if b then b[n + 1] or 0 else 0
		wa, wb = if x ~= 0 then 1 else wa, if y ~= 0 then 1 else wb
		out[n] = x + (y - x) * u
	end
	return wa + (wb - wa) * u
end

-- effects -------------------------------------------------------------------------------------------------------------
-- shape -> picture, how much light of its own, and what else it needs
local T = if FXKit then FXKit.T else {}
local SHAPES: { [string]: { [any]: any } } = {
	star = { T.star4, 0.5 }, twinkle = { T.twinkle, 0.6, book = "loop" }, spark = { T.cubeglow, 0.5, book = "pick", grid = 2 },
	streak = { T.cubestreak, 0.35, along = -90 }, feather = { T.cubefeather, 0.1 }, shard = { T.shard, 0.4 }, block = { T.cubes, 0, book = "pick", grid = 2 },
	flame = { T.flame, 0.5, book = "loop" }, ember = { T.ember, 0.6 }, smoke = { T.smoke, 0, book = "once", thin = 0.5 }, dust = { T.dust, 0, thin = 0.35 }, nebula = { T.nebula, 0.25 },
	wisp = { T.wisp, 0.3, along = 90 }, bolt = { T.lightning, 0.7, book = "random" }, snow = { T.snow, 0.3 }, bubble = { T.bubble, 0.3 }, petal = { T.petal, 0.1 },
	heart = { T.heart, 0.2 }, gear = { T.gear, 0.1 }, confetti = { T.confetti, 0, book = "loop" }, grains = { T.grains, 0.1 }, rain = { T.rain, 0.35, along = 90 },
}
local function colors(c: any): ColorSequence
	if typeof(c) == "Color3" then
		return ColorSequence.new(c)
	elseif type(c) == "table" and #c > 1 then
		local keys = {}
		for i, x in c do
			table.insert(keys, ColorSequenceKeypoint.new((i - 1) / (#c - 1), x))
		end
		return ColorSequence.new(keys)
	end
	return ColorSequence.new(if type(c) == "table" and c[1] then c[1] else WHITE)
end
local function first(c: any): Color3
	return if typeof(c) == "Color3" then c elseif type(c) == "table" and c[1] then c[1] else WHITE
end

M.SHAPES, M.Colors, M.First = SHAPES, colors, first -- Pets/CreatureAura draws with the same pictures

local budget: any = if FXKit then FXKit.budget(240, 170) else nil
local playing, pieces = 0, 0
local folder: Folder? = nil
type Piece = { p: Part, gui: BillboardGui, image: ImageLabel }
local pool: { Piece } = {}
local function piece(): Piece -- a picture that always faces the lens, on a part that is moved
	local p = table.remove(pool)
	if p then
		return p
	end
	if not folder or not folder.Parent then
		local f = Instance.new("Folder")
		f.Name, f.Parent = "CreatureFx", workspace
		folder = f
	end
	local n = Instance.new("Part")
	n.Anchored, n.CanCollide, n.CanQuery, n.CanTouch, n.CastShadow, n.Transparency, n.Size = true, false, false, false, false, 1, Vector3.one * 0.1
	local gui, image = Instance.new("BillboardGui"), Instance.new("ImageLabel")
	gui.LightInfluence, gui.Adornee = 0, n
	image.BackgroundTransparency, image.Size = 1, UDim2.fromScale(1, 1)
	image.Parent, gui.Parent, n.Parent = gui, n, folder
	return { p = n, gui = gui, image = image }
end

local active: { [any]: boolean } = {} -- the moves that run now
-- whether this creature is heard now: the one he taps and his own come first, then the nearest (docs/SOUND_MIX.md)
local function heard(self: any): boolean
	local eye = workspace.CurrentCamera.CFrame.Position
	local function rank(h: any): number -- the lower the sooner
		return (h.rig.parts[h.rig.root].Position - eye).Magnitude + (if not h.slot then -1000 elseif h.mine and h.mine() then 0 else 1000)
	end
	local own, before = rank(self), 0
	for h in active do
		if os.clock() - h.at > 1 then
			active[h] = nil -- nobody moves it any more: its pet was put away in the middle of it
		else
			before += if h ~= self and rank(h) < own then 1 else 0
		end
	end
	return before < VOICES and own < 1000 + CARRY
end

local Handle = {}
Handle.__index = Handle
export type Handle = any

-- the places a spot's name means: "Mouth", "Wing" = WingL and WingR, "Feet" = the ground under it
local function spots(self: any, name: string?): { Attachment }
	local id = name or "Feet"
	local got = self.spot[id]
	if got then
		return got
	end
	got = {}
	for _, d in self.model:GetDescendants() do
		if d:IsA("Attachment") and (d.Name == "Fx_" .. id or d.Name == "Fx_" .. id .. "L" or d.Name == "Fx_" .. id .. "R") then
			local jaw = d.Parent :: BasePart
			local head = if string.sub(jaw.Name, 1, 3) == "Jaw" then self.model:FindFirstChild(jaw:GetAttribute("JointParent"), true) else nil
			if head then -- what comes out of a mouth goes where the head looks, not where the open jaw points
				local a, at = Instance.new("Attachment"), head.CFrame:PointToObjectSpace(d.WorldPosition)
				local hinge = head:FindFirstChild("Joint") :: Attachment?
				local out = at - (if hinge then hinge.Position else at + Vector3.new(0, 0, 1))
				local yaw = math.atan2(-out.X, -out.Z) -- a side head (Cerberus, hydra) is built looking outwards
				a.Name, a.CFrame, a.Parent = d.Name, CFrame.new(at) * CFrame.Angles(0, if math.abs(yaw) > 0.12 then yaw else 0, 0), head
				d = a
			end
			table.insert(got, d)
		end
	end
	if #got == 0 then
		if id ~= "Feet" then
			warn("[CreatureMoves] " .. self.species .. " has no spot " .. id)
		end
		local a = Instance.new("Attachment")
		a.Name, a.Position, a.Parent = "Fx_Feet", Vector3.new(0, 0.3, 0), self.rig.parts[self.rig.root]
		table.insert(got, a)
	end
	self.spot[id] = got
	return got
end

-- an emitter of its own for each effect at each spot, made at the first play
local function emitter(self: any, n: number, at: Attachment, o: any, more: any): ParticleEmitter?
	local key = n .. at.Name
	local e = self.emit[key]
	if e then
		return e
	end
	local s = SHAPES[o.Shape or more.shape] or SHAPES.star
	if not FXKit or not s[1] then
		return nil
	end
	local host = at
	if more.tilt then -- its own direction: degrees up from straight ahead
		host = Instance.new("Attachment")
		host.Name, host.CFrame, host.Parent = "FxTilt", at.CFrame * CFrame.Angles(rad(more.tilt), 0, 0), at.Parent
	end
	local h, life = self.rig.h, o.Life or more.life
	local size, grow = (o.Size or more.size) * h, o.Grow or more.grow
	e = FXKit.emitter(host, {
		tex = s[1], light = s[2], influence = if s[2] == 0 then 1 else 0, book = s.book, grid = s.grid,
		life = NumberRange.new(life * 0.7, life),
		size = NumberSequence.new({ NumberSequenceKeypoint.new(0, size * math.min(1, grow) * 0.7), NumberSequenceKeypoint.new(0.3, size), NumberSequenceKeypoint.new(1, size * grow) }),
		alpha = FXKit.fade(s.thin or 0.05, 0.08, 0.6), -- thin: smoke lets what is behind it show
		color = colors(o.Color),
		speed = NumberRange.new(more.speed * h * more.even, more.speed * h),
		drag = more.drag, spread = more.spread, dir = Enum.NormalId.Front,
		accel = Vector3.new(0, -(o.Fall or 0) * h, 0),
		orient = if s.along then Enum.ParticleOrientation.VelocityParallel else nil,
		rot = if s.along then NumberRange.new(s.along) else nil,
		spin = if s.along then nil else NumberRange.new(-120, 120),
		zoff = 0.3, name = "CreatureMove",
	}) :: ParticleEmitter
	self.emit[key] = e
	return e
end
local function count(self: any, n: number): number
	return FXKit.take(budget, math.max(1, n * FXKit.DeviceScale * (if self.calm then 0.4 else 1)))
end

-- kind -> fn(handle, number of the effect, its spots, its options): starts it. What goes on for a while puts { t, dur, step(u), done } in
-- handle.live
local KIND: { [string]: (any, number, { Attachment }, any) -> () } = {}
function KIND.burst(self, n, at, o)
	local cone = o.Cone or 180
	for _, a in at do
		local e = emitter(self, n, a, o, { shape = "star", life = 0.8, size = 0.09, grow = 0.3, speed = o.Speed or 1.5, even = 0.45, drag = 2.2, spread = Vector2.new(cone, cone) })
		if e then
			e:Emit(count(self, (o.N or 16) / #at))
		end
	end
end
function KIND.ring(self, n, at, o)
	local life = o.Life or 0.6
	for _, a in at do
		local e = emitter(self, n, a, o, { shape = "streak", life = life, size = 0.12, grow = 0.5, speed = (o.Reach or 1.1) / (0.43 * life), even = 0.88, drag = 2 / life, spread = Vector2.new(4, 180), tilt = if o.Up then 90 else nil }) -- upright round the spot
		if e then
			e:Emit(count(self, (o.N or 26) / #at))
		end
	end
end
function KIND.breath(self, n, at, o)
	local life, cone = o.Life or 0.55, o.Cone or 9
	for _, a in at do
		local e = emitter(self, n, a, o, { shape = "flame", life = life, size = 0.16, grow = 2, speed = (o.Long or 1.3) / (0.6 * life), even = 0.8, drag = 1.2 / life, spread = Vector2.new(cone, cone), tilt = o.Tilt })
		if e then
			local owed = 0
			table.insert(self.live, { t = 0, dur = o.For or 0.7, step = function(_: number, dt: number)
				owed += dt * (o.N or 45) / #at
				if owed >= 1 then
					e:Emit(count(self, math.floor(owed)))
					owed %= 1
				end
			end, done = function() end })
		end
	end
end
function KIND.beam(self, n, at, o)
	local h = self.rig.h
	for _, a in at do
		local far = Instance.new("Attachment")
		far.Position, far.Parent = a.Position + (a.CFrame * CFrame.Angles(rad(o.Tilt or 0), 0, 0)).LookVector * (o.Long or 1.4) * h, a.Parent
		local list = {}
		for i, wide in { 1, 0.45 } do -- its colour, and a white heart
			local b = Instance.new("Beam")
			b.Attachment0, b.Attachment1, b.FaceCamera, b.Segments = a, far, true, 1
			b.Color = if i == 1 then colors(o.Color) else ColorSequence.new(first(o.Color):Lerp(WHITE, 0.8))
			b.LightEmission, b.LightInfluence, b.ZOffset = 0.5, 0, 0.1 * i
			b.Parent = a.Parent
			list[i] = { b, wide * (o.Wide or 0.13) * h }
		end
		table.insert(self.live, { t = 0, dur = o.For or 0.6, step = function(u: number)
			local k = math.min(1, u / 0.12, (1 - u) / 0.35)
			for _, x in list do
				x[1].Width0, x[1].Width1 = x[2] * k * 0.6, x[2] * k * (1 + 0.12 * sin(u * 60))
				x[1].Transparency = NumberSequence.new(0.1, 1 - 0.55 * k)
			end
		end, done = function()
			for _, x in list do
				x[1]:Destroy()
			end
			far:Destroy()
		end })
	end
end
function KIND.orbit(self, n, at, o)
	local h, many = self.rig.h, math.min(math.floor((o.N or 6) * FXKit.DeviceScale + 0.5), PIECES - pieces)
	if many < 2 or self.calm then
		return
	end
	pieces += many
	local list = {}
	for i = 1, many do
		local p = piece()
		local s = SHAPES[o.Shape or "star"]
		p.image.Image = (if s and not s.book then s[1] else SHAPES.star[1]) or ""
		p.image.ImageColor3 = first(if type(o.Color) == "table" then { o.Color[(i - 1) % #o.Color + 1] } else o.Color)
		list[i] = p
	end
	local a, root = at[1], self.rig.parts[self.rig.root]
	table.insert(self.live, { t = 0, dur = o.For or 1.2, step = function(u: number)
		local k = math.min(1, u / 0.2, (1 - u) / 0.25)
		local y = a.WorldPosition.Y + (o.Rise or 0) * h * u
		for i, p in list do
			local turn = 2 * math.pi * ((i - 1) / many + (o.Turns or 1.2) * u)
			local r, s = (o.Reach or 0.7) * h * (0.4 + 0.6 * k), math.max(0.02, (o.Size or 0.12) * h * k)
			p.gui.Size = UDim2.fromScale(s, s)
			p.image.Rotation = 60 * u * (if i % 2 == 0 then 1 else -1)
			p.p.CFrame = CFrame.new(root.Position.X + math.cos(turn) * r, y + sin(turn * 2) * 0.05 * h, root.Position.Z + sin(turn) * r)
		end
	end, done = function()
		pieces -= many
		for _, p in list do
			p.p.CFrame = CFrame.new(0, -500, 0)
			table.insert(pool, p)
		end
	end })
end
-- its own lights flare up, from the spot over the whole body
function KIND.flare(self, n, at, o)
	local h, to = self.rig.h, if o.Color then first(o.Color) else WHITE
	local list, most = {}, 0.01
	for i, p in self.rig.parts do
		if p:GetAttribute("Kind") == "glow" then
			local far = (p.Position - at[1].WorldPosition).Magnitude
			most = math.max(most, far)
			table.insert(list, { p, p.Color, far })
		end
	end
	table.insert(self.live, { t = 0, dur = o.For or 0.8, step = function(u: number)
		for _, x in list do
			local v = clamp((u - 0.5 * x[3] / most) / 0.5, 0, 1)
			x[1].Color = x[2]:Lerp(to, sin(math.pi * v) * (if self.calm then 0.4 else 0.9))
		end
	end, done = function()
		for _, x in list do
			x[1].Color = x[2]
		end
	end })
end
function KIND.quake(self, n, at, o)
	local cam = workspace.CurrentCamera
	if cam and not self.calm and (cam.CFrame.Position - at[1].WorldPosition).Magnitude < NEAR then
		env.Shake(o.Strong or 0.3, 0.3)
	end
end

-- one creature's move ---------------------------------------------------------------------------------------------------
function M.New(rig: any, model: Model, species: string): Handle?
	local move = DATA[species]
	if not move then
		return nil
	end
	local by: { [string]: any } = {}
	for _, j in rig.joints do
		by[rig.parts[j.i].Name] = j
	end
	local tracks: { Track } = {}
	local jointOf: { [string]: { any } } = {}
	local function find(name: string): { any } -- the part itself and the pieces after it, or the left and the right one
		local got = jointOf[name]
		if got then
			return got
		end
		got = {}
		for _, start in if by[name] then { name } else { name .. "L", name .. "R" } do
			local j, n = by[start], 1
			while j do
				table.insert(got, { j = j, side = if by[name] then 1 else j.side, lag = (n - 1) * LAG })
				n += 1
				j = by[start .. n]
			end
		end
		if #got == 0 and not move.Any then
			warn("[CreatureMoves] " .. species .. " has no part " .. name)
		end
		jointOf[name] = got
		return got
	end
	for name, keys in move.Pose do
		if name ~= "Body" then
			for _, e in find(name) do
				table.insert(tracks, { i = e.j.i, keys = keys, side = e.side, pair = by[name] == nil, lag = e.lag, leg = e.j.motion == "leg" or e.j.motion == "shin", jaw = string.sub(name, 1, 3) == "Jaw" })
			end
		end
	end
	local shakes = {}
	for _, s in move.Shake or {} do
		for _, e in find(s[3]) do
			table.insert(shakes, { from = s[1], to = s[2], i = e.j.i, deg = s[4] or 6, hz = s[5] or 9, side = e.side })
		end
	end
	-- what it rears up about: its hips (the hind ones), and bows about: its shoulders
	local hind, fore, nh, nf = Vector3.zero, Vector3.zero, 0, 0
	for _, l in rig.gait.limbs do
		local p = Vector3.new(0, l.hy, l.hz)
		if #rig.gait.limbs == 2 or not l.front then
			hind, nh = hind + p, nh + 1
		end
		if #rig.gait.limbs == 2 or l.front then
			fore, nf = fore + p, nf + 1
		end
	end
	local mid = Vector3.new(0, 0.45 * rig.h, 0)
	return setmetatable({
		rig = rig, model = model, species = species, move = move, tracks = tracks, shakes = shakes,
		hind = if nh > 0 then hind / nh else mid, fore = if nf > 0 then fore / nf else mid,
		on = false, t = 0, at = 0, n = 1, calm = false, slot = false, next = os.clock() + 4 + math.random() * 14, ended = 0,
		body = IDENT, turn = {} :: { [number]: CFrame }, own = {} :: { [number]: number }, loose = 0, live = {}, spot = {}, emit = {},
	}, Handle)
end

function Handle.Play(self: any, force: boolean?): boolean
	if self.on or not self.model.Parent then
		return false
	end
	local calm = env.Calm()
	local slot = not force
	if slot and (calm or playing >= (if env.Low() then 1 else MOST)) then
		return false
	end
	playing += if slot then 1 else 0
	self.slot, self.calm, self.on, self.t, self.at, self.n = slot, calm, true, 0, os.clock(), 1
	active[self] = if self.paint then nil else true -- (a creature on a card is not heard, and drowns nobody)
	if STUDIO and force then -- tools/beasts_look.py counts the taps by it
		self.model:SetAttribute("QATaps", (self.model:GetAttribute("QATaps") or 0) + 1)
	end
	return true
end

function Handle.Idle(self: any, now: number, may: boolean)
	if not may then
		self.next = math.max(self.next, now + 3)
	elseif not self.on and now >= self.next and not self:Play(false) then
		self.next = now + 4 -- too many at once: a little later
	end
end

function Handle.Stop(self: any)
	if not self.on then
		return
	end
	self.on = false
	active[self] = nil
	playing -= if self.slot then 1 else 0
	self.slot, self.ended = false, os.clock()
	self.next = self.ended + 14 + math.random() * 16
	self.body, self.loose = IDENT, 0
	table.clear(self.turn)
	table.clear(self.own)
	for _, x in self.live do
		x.done()
	end
	table.clear(self.live)
end

local AT = table.clone(ZERO)
function Handle.Step(self: any, now: number)
	local move: Move, rig = self.move, self.rig
	local dt = clamp(now - self.at, 0, 0.35)
	self.at = now
	self.t += dt
	local t, time, h = self.t, move.Time, rig.h
	if t >= time and #self.live == 0 then
		self:Stop()
		return
	end
	local much = if self.calm then 0.35 else 1
	-- the pose
	table.clear(self.turn)
	table.clear(self.own)
	local body = move.Pose.Body
	self.body, self.loose = IDENT, 0
	if body and t < time and not self.calm then
		read(body, t, time, AT)
		local pivot = if AT[1] < 0 then self.fore else self.hind
		self.body = CFrame.new(pivot + Vector3.new(-AT[6] * h, AT[4] * h, -AT[5] * h)) * CFrame.fromEulerAnglesYXZ(rad(AT[1]), rad(AT[2]), rad(AT[3])) * CFrame.new(-pivot)
		self.loose = clamp(math.max(AT[4] / 0.1, math.abs(AT[2]) / 25, math.abs(AT[6]) / 0.15), 0, 1) -- off the ground, in a spin or a dart: its legs go with it
	end
	for _, k in self.tracks do
		local s = t - k.lag
		if s > 0 and s < time then
			local w = read(k.keys, s, time, AT)
			if w > 0 and not (self.calm and k.leg) then
				self.turn[k.i] = CFrame.new((if k.pair then k.side else -1) * AT[6] * h * much, AT[4] * h * much, -AT[5] * h * much) * CFrame.fromEulerAnglesYXZ(rad(if k.jaw then -AT[1] else AT[1]) * much, k.side * rad(AT[2]) * much, k.side * rad(AT[3]) * much)
				if k.leg then
					self.own[k.i] = w
				end
			end
		end
	end
	if not self.calm then
		for _, s in self.shakes do
			if t > s.from and t < s.to then
				local e = s.deg * math.min(1, (t - s.from) / 0.08, (s.to - t) / 0.2)
				local a = CFrame.fromEulerAnglesYXZ(0.3 * rad(e) * sin(t * s.hz * 7.9), 0.5 * rad(e) * sin(t * s.hz * 5.3), rad(e) * sin(t * s.hz * 6.283))
				self.turn[s.i] = (self.turn[s.i] or IDENT) * a
			end
		end
	end
	-- the effects and the sounds
	local fx = move.Fx or {}
	while fx[self.n] and fx[self.n][1] <= t do
		local e, n = fx[self.n], self.n
		self.n += 1
		if self.paint then
			self.paint(e[2], spots(self, e[3]), e[4] or {})
		elseif FXKit and KIND[e[2]] then
			KIND[e[2]](self, n, spots(self, e[3]), e[4] or {})
		end
	end
	for _, s in move.Sound or {} do
		if s[1] > t - dt and s[1] <= t and not self.paint and heard(self) then
			local loud = if not self.slot then 1 elseif self.mine and self.mine() then IDLE else OTHERS
			env.Sfx(s[2], { Volume = (s[3] or 0.3) * loud, Pitch = s[4], At = rig.parts[rig.root], Within = time - s[1] + RING })
		end
	end
	for i = #self.live, 1, -1 do
		local x = self.live[i]
		x.t += dt
		if x.t >= x.dur then
			x.done()
			table.remove(self.live, i)
		else
			x.step(x.t / x.dur, dt)
		end
	end
end

return M
