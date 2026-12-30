--!strict
-- CreatureAura (2026-12-27, owner: "high details and vfx", "a higher rarity monster just gets a cooler design and more vfx"): what goes on
-- round a creature all the time, out of the places of its own model: embers out of cracks, cold breath, stars out of a mane. Its signature
-- move is Pets/CreatureMoves, what its rarity does to the grass and the sky is Pets/TierAura. The data: Pets/Auras, one module a section.
--   New(model, species) -> Aura?   nil for a creature without an entry. rate, load = pieces a second and alive: its share of PetStyles' caps
--   aura:Set(much)                 0 = off, 1 = full (PetStyles: nearness, flight, mutation, Reduced Motion, its caps over all pets)
--   aura:Step(now, busy)           once a frame while it is on; busy = its signature move plays and lights the glow parts itself
--   aura:Destroy()
-- One entry: Id = { { kind, place, { options } }, ... }: one layer from Common to Rare, two from Epic to Sacred, up to three from Divine on.
-- place = a spot of assets/models/Beasts/<Id>.json ("Mouth"; "Wing" = WingL and WingR, "Paw" = PawFL to PawHR; "Feet" = the ground under it), "@Mane" = all over that
-- part, or a list. Sizes, speeds and ways are shares of its height, so they fit every size.
--   rise    floats up (ember)               sink   sails down (snow)             hang    stays and twinkles (twinkle)
--   burn    tongues of flame (flame)        smoke  a slow cloud, behind it       stream  streams off backwards (wisp)
--   drip    falls straight down (rain)      spit   short sparks that fall back   walk    only while it walks (dust)
--   puff    one breath ahead now and then (smoke): Every (3.6 s), N (4)
--     options of all these: Shape (a picture of CreatureMoves), Color (one or a list through its life), Size, Speed and Share (times the usual),
--     Life, Grow, Fall (+ sinks, - rises), Cone (degrees), Way ("Top", "Front" ...)
--   arc     lightning from place to place of a list now and then: Color, Every (1.5 s), Wide (0.05); Ray = a light that stays on it all the time, so
--           wide: white-hot in a soft glow of the last colour, a halo at each place, and the glow parts named after the places burn paler
--   veil    a curtain of light that hangs from place to place and waves slowly: Color, Wide (0.16), Sag (+ hangs down, - arches up), Tex
--   trail   a ribbon behind a place that moves: Color, Wide (0.05), Life (0.4)
--   pulse   its own glow parts brighten one after the other: place = their names in that order, Color, Time (3 s for one wave, at least 1.6)
-- Large soft pictures are drawn behind the creature, so its face and outline stay free. tools/aura_check.py tries every entry offline.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local PetsConfig: any = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig") :: ModuleScript)
local CreatureMoves: any = require((script.Parent :: any):WaitForChild("CreatureMoves") :: ModuleScript)
local FXKit: any = nil
do
	local ok, res = pcall(function()
		return require((script.Parent :: any).Parent:WaitForChild("Flight", 10):WaitForChild("FXKit", 10) :: ModuleScript)
	end)
	if ok then
		FXKit = res
	end
end
local M = {}

-- pieces a second for one creature by rarity (Common .. Primordial); its layers share them
M.RATE = { 5, 6, 7.5, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 32 }
local MOST = 2.4 -- studs: no piece is larger, however large the creature
local LARGE, SOFT = 1.6, 1.25 -- all pieces, and those behind the creature: seen from the gate of a pen in the hub's bright light (2026-12-27)
-- how much larger a picture has to be so that what one sees of it has the size asked for: an ember fills an eighth of its picture, a leaf all of it
local FILL = { ember = 2.8, twinkle = 2, star = 1.7, spark = 2, rain = 2.2, wisp = 1.5, smoke = 1.6, grains = 1.7, flame = 1.4, snow = 1.3, shard = 1.2, nebula = 1.2, glow = 1.6 }
local GLARE = 0.08 -- light that adds itself is only white on the bright lawn: the pieces keep their own colours
local WALKS, RUNS = 0.8, 60 -- studs a second between which its feet raise dust
local sin, rad = math.sin, math.rad
local rng = Random.new()

-- the data ------------------------------------------------------------------------------------------------------------
local DATA: { [string]: { any } } = {}
for _, s in (script.Parent :: any):WaitForChild("Auras"):GetChildren() do
	if s:IsA("ModuleScript") then
		local ok, res = pcall(require, s)
		if ok then
			for id, list in res :: any do
				DATA[id] = list
			end
		else -- one broken section does not stop the others
			warn("[CreatureAura] " .. s.Name .. ": " .. tostring(res))
		end
	end
end

-- how the pieces of each kind move: seconds, shares of the height, degrees. back = drawn behind the creature
type Kind = { Shape: string, Life: { number }, Size: number, Grow: number, Speed: { number }, Fall: number, Drag: number, Cone: number, Way: string, back: boolean? }
local KIND: { [string]: Kind } = {
	rise = { Shape = "ember", Life = { 1.2, 2.1 }, Size = 0.03, Grow = 0.15, Speed = { 0.05, 0.16 }, Fall = -0.08, Drag = 0.5, Cone = 40, Way = "Top" },
	sink = { Shape = "snow", Life = { 1.9, 3 }, Size = 0.032, Grow = 0.8, Speed = { 0.02, 0.08 }, Fall = 0.09, Drag = 0.4, Cone = 70, Way = "Bottom" },
	hang = { Shape = "twinkle", Life = { 1.2, 2.2 }, Size = 0.045, Grow = 0.2, Speed = { 0.02, 0.07 }, Fall = 0, Drag = 0.6, Cone = 180, Way = "Top" },
	burn = { Shape = "flame", Life = { 0.45, 0.75 }, Size = 0.055, Grow = 0.25, Speed = { 0.12, 0.28 }, Fall = -0.2, Drag = 0, Cone = 14, Way = "Top", back = true },
	smoke = { Shape = "smoke", Life = { 1.4, 2.3 }, Size = 0.075, Grow = 1.8, Speed = { 0.06, 0.15 }, Fall = -0.05, Drag = 0.4, Cone = 18, Way = "Top", back = true },
	stream = { Shape = "wisp", Life = { 0.6, 1 }, Size = 0.06, Grow = 0.4, Speed = { 0.15, 0.32 }, Fall = 0, Drag = 0.5, Cone = 10, Way = "Back" },
	drip = { Shape = "rain", Life = { 0.5, 0.8 }, Size = 0.032, Grow = 0.7, Speed = { 0.02, 0.06 }, Fall = 1.1, Drag = 0, Cone = 6, Way = "Bottom" },
	spit = { Shape = "spark", Life = { 0.4, 0.75 }, Size = 0.035, Grow = 0.2, Speed = { 0.35, 0.65 }, Fall = 1, Drag = 0.5, Cone = 65, Way = "Top" },
	walk = { Shape = "dust", Life = { 0.6, 1.1 }, Size = 0.07, Grow = 1.6, Speed = { 0.08, 0.2 }, Fall = -0.02, Drag = 1.5, Cone = 70, Way = "Top", back = true },
	puff = { Shape = "smoke", Life = { 0.6, 1 }, Size = 0.038, Grow = 1.9, Speed = { 0.5, 0.75 }, Fall = 0.22, Drag = 1.6, Cone = 8, Way = "Front" }, -- it leaves the mouth fast and sinks, so the face stays free
}
M.KIND = KIND
M.OTHER = { arc = true, veil = true, trail = true, pulse = true }
local DEAR = 3 -- a ribbon, a curtain or an arc weighs as much as this many pieces alive

-- pictures that only the auras use
local MORE: { [string]: { [any]: any } } = if FXKit then {
	leaf = { FXKit.tex("aura_leaf_fb"), 0, book = "loop" }, glow = { FXKit.T.glow, 0.4 }, blossom = { FXKit.T.petalFb, 0.1, book = "loop" },
} else {}
M.MORE = MORE

local function list(x: any): { any }
	return if type(x) == "table" then x else { x }
end
-- the attachments or parts that a place's name means; none when the model has no such place (an old model, or a slip: the checker finds it)
local function find(self: any, name: string): { Instance }
	local got: { Instance } = {}
	local volume = string.sub(name, 1, 1) == "@"
	local id = if volume then string.sub(name, 2) else "Fx_" .. name
	for _, d in self.model:GetDescendants() do
		if string.sub(d.Name, 1, #id) == id and string.match(string.sub(d.Name, #id + 1), "^[FH]?[LR]?$") and d:IsA(if volume then "BasePart" else "Attachment") then
			table.insert(got, d)
		end
	end
	if #got == 0 and name == "Feet" then
		local a = Instance.new("Attachment")
		a.Name, a.CFrame, a.Parent = "Fx_Feet", self.body.CFrame:ToObjectSpace(self.model:GetPivot() + Vector3.new(0, 0.2, 0)), self.body
		table.insert(self.made, a)
		table.insert(got, a)
	end
	return got
end
local function places(self: any, where: any): { Instance }
	local got = {}
	for _, name in list(where) do
		for _, x in find(self, name) do
			table.insert(got, x)
		end
	end
	return got
end

-- white is not seen on the lawn: a nearly white colour takes half of the one after it (or before it)
local function tone(c: any): ColorSequence
	if typeof(c) ~= "table" then
		return CreatureMoves.Colors(c)
	end
	local got = {}
	for i, x: Color3 in c do
		got[i] = if math.min(x.R, x.G, x.B) > 0.8 and #c > 1 then x:Lerp(c[if i < #c then i + 1 else i - 1], 0.5) else x
	end
	return CreatureMoves.Colors(got)
end

local function emitter(self: any, host: Instance, k: Kind, o: any): ParticleEmitter?
	local s = MORE[o.Shape or k.Shape] or CreatureMoves.SHAPES[o.Shape or k.Shape]
	if not s or not s[1] then
		return nil
	end
	local h: number, v: number = self.h, o.Speed or 1
	local fill = FILL[o.Shape or k.Shape] or 1
	local size, grow = math.min((o.Size or k.Size) * h * (if k.back then SOFT else LARGE), MOST) * fill, o.Grow or k.Grow
	local life = if o.Life then { o.Life * 0.65, o.Life } else k.Life
	local e = FXKit.emitter(host, {
		tex = s[1], light = math.min(s[2], GLARE), influence = if s[2] == 0 then 1 else 0, book = s.book, grid = s.grid,
		life = NumberRange.new(life[1], life[2]),
		size = NumberSequence.new({ NumberSequenceKeypoint.new(0, size * math.min(1, grow) * 0.6), NumberSequenceKeypoint.new(0.3, size), NumberSequenceKeypoint.new(1, math.min(size * grow, MOST * fill)) }),
		alpha = FXKit.fade(if k == KIND.puff then 0.4 else s.thin or 0.08, 0.2, 0.6),
		color = tone(o.Color),
		speed = NumberRange.new(k.Speed[1] * h * v, k.Speed[2] * h * v),
		drag = k.Drag, spread = Vector2.new(o.Cone or k.Cone, o.Cone or k.Cone), dir = (Enum.NormalId :: any)[o.Way or k.Way],
		accel = Vector3.new(0, -(o.Fall or k.Fall) * h, 0),
		orient = if s.along then Enum.ParticleOrientation.VelocityParallel else nil,
		rot = if s.along then NumberRange.new(s.along) else nil,
		spin = if s.along then nil else NumberRange.new(-60, 60),
		zoff = if k.back then -0.12 * h else 0.02 * h, name = "CreatureAura",
	}) :: ParticleEmitter
	table.insert(self.made, e)
	return e
end

-- a beam bows along the X axis of its ends: ends of its own at the same places, their X down
local function ends(self: any, at: { Instance }): { Attachment }
	local got = {}
	for i, a in at do
		local x = Instance.new("Attachment")
		x.Name, x.CFrame, x.Parent = "AuraEnd", (a :: Attachment).CFrame * CFrame.Angles(0, 0, -math.pi / 2), a.Parent
		got[i] = x
		table.insert(self.made, x)
	end
	return got
end
local function beam(self: any, a: Attachment, b: Attachment, tex: string?, color: any, wide: number): Beam?
	if not tex then
		return nil
	end
	local x = Instance.new("Beam")
	x.Enabled, x.Attachment0, x.Attachment1, x.FaceCamera, x.Texture = false, a, b, true, tex
	x.Color, x.LightEmission, x.LightInfluence = tone(color), GLARE, 0
	x.Width0, x.Width1, x.Segments, x.TextureMode = wide * self.h, wide * self.h, 8, Enum.TextureMode.Stretch
	x.Parent = self.body
	table.insert(self.made, x)
	return x
end

local Aura = {}
Aura.__index = Aura
export type Aura = any

function M.Has(species: string): boolean
	return DATA[species] ~= nil
end

function M.New(model: Model, species: string): Aura?
	local data, body = DATA[species], model:FindFirstChild("Body", true)
	if not data or not FXKit or not body or not body:IsA("BasePart") or workspace:GetAttribute("QANoAura") then -- (tools/pets_perf.py bare)
		return nil
	end
	local _, size = model:GetBoundingBox()
	local def = PetsConfig.Get(species)
	local rate = M.RATE[if def then PetsConfig.Rarities[def.Rarity].Tier else 1]
	local self: any = setmetatable({
		model = model, body = body, h = math.max(0.5, size.Y), much = 0, scale = 1, rate = 0, load = 0, at = 0, seen = body.Position, made = {},
		steady = {}, steps = {}, puffs = {}, arcs = {}, veils = {}, rays = {}, trails = {}, pulses = {}, walking = false,
	}, Aura)
	local shares = 0
	for _, x in data do
		shares += if KIND[x[1]] and x[1] ~= "puff" then (x[3] and x[3].Share) or 1 else 0
	end
	for _, x in data do
		local kind, o = x[1], x[3] or {}
		local k = KIND[kind]
		local at = if kind == "pulse" then {} else places(self, x[2])
		if k then
			local mean = if o.Life then o.Life * 0.82 else (k.Life[1] + k.Life[2]) / 2
			-- what is gone in a moment comes up to 1.5 times as often, so that as much of it is seen
			local mine = if kind == "puff" then (o.N or 4) / (o.Every or 3.6) else rate * (o.Share or 1) / shares * math.clamp(1.6 / mean, 1, 1.5)
			local es = {}
			for _, a in at do
				local e = emitter(self, a, k, o)
				if e then
					table.insert(es, e)
				end
			end
			if #es > 0 then
				self.rate += mine
				self.load += mine * mean
			end
			if kind == "puff" then
				table.insert(self.puffs, { es = es, n = math.max(1, (o.N or 4) / math.max(1, #es)), every = o.Every or 3.6, next = 0 })
			else
				for _, e in es do
					table.insert(if kind == "walk" then self.steps else self.steady, { e, mine / #es })
				end
			end
		elseif kind == "arc" and #at > 1 then
			local to = ends(self, at)
			local b = beam(self, to[1], to[2], FXKit.T.bolt, o.Color, 1.5 * (o.Wide or 0.05))
			if b then
				b.LightEmission, b.ZOffset = 0.3, 0.1
				table.insert(self.arcs, { b = b, at = to, every = o.Every or 1.5, next = 0, off = 0 })
				self.load += DEAR
			end
			for i = 1, if o.Ray then #at - 1 else 0 do -- it fades toward the two ends of the list
				for _, r in { { tex = FXKit.T.beamSoft, wide = 3.2, clear = 0.4, c = o.Color }, { tex = FXKit.tex("aura_ray") or FXKit.T.beamSoft, wide = 1, clear = 0, c = Color3.new(1, 1, 0.94) } } do
					local x = beam(self, to[i], to[i + 1], r.tex, r.c, r.wide * o.Ray)
					if x then
						x.Segments, x.LightEmission, x.ZOffset = 1, 0.6, 0.06 * self.h
						x.Color = if r.wide > 1 then ColorSequence.new(list(o.Color)[#list(o.Color)]) else x.Color
						x.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, if i == 1 then 1 else r.clear), NumberSequenceKeypoint.new(0.5, r.clear), NumberSequenceKeypoint.new(1, if i == #at - 1 then 1 else r.clear) })
						table.insert(self.rays, x)
					end
				end
				self.load += DEAR
			end
			for i, a in if o.Ray then at else {} do
				local e = FXKit.emitter(a, {
					tex = FXKit.T.glow, light = 0.35, influence = 0, life = NumberRange.new(0.5, 0.9), size = NumberSequence.new(5.5 * o.Ray * self.h), alpha = FXKit.fade(0.72, 0.25, 0.6),
					color = ColorSequence.new(list(o.Color)[#list(o.Color)]), speed = NumberRange.new(0), locked = true, zoff = 0.07 * self.h, name = "CreatureAura",
				})
				if e then
					table.insert(self.made, e)
					table.insert(self.steady, { e, 4 })
					self.rate += 4
					self.load += 3
				end
				local lamp = model:FindFirstChild(tostring(list(x[2])[i]) .. "Glow", true)
				if lamp and lamp:IsA("BasePart") then
					lamp.Color = lamp.Color:Lerp(Color3.new(1, 1, 1), 0.22)
				end
			end
		elseif kind == "veil" then
			local to = ends(self, at)
			for i = 1, #at - 1 do
				local b = beam(self, to[i], to[i + 1], FXKit.T[o.Tex or "beamSoft"], o.Color, o.Wide or 0.16)
				if b then
					b.TextureSpeed, b.ZOffset = 0.12, -0.02 * self.h
					b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.75), NumberSequenceKeypoint.new(0.5, 0.35), NumberSequenceKeypoint.new(1, 0.75) })
					table.insert(self.veils, { b = b, sag = (o.Sag or 0.12) * self.h, wide = (o.Wide or 0.16) * self.h, phase = i * 1.7 })
					self.load += DEAR
				end
			end
		elseif kind == "trail" then
			for _, a in at do
				local far, wide = Instance.new("Attachment"), (o.Wide or 0.05) * self.h
				far.Name, far.CFrame, far.Parent = "AuraTrail", (a :: Attachment).CFrame * CFrame.new(0, wide, 0), a.Parent
				local t = Instance.new("Trail")
				t.Enabled, t.Attachment0, t.Attachment1, t.FaceCamera = false, a :: Attachment, far, true
				t.Texture, t.TextureMode = FXKit.T.trail or "", Enum.TextureMode.Stretch
				t.Color, t.LightEmission, t.LightInfluence = tone(o.Color), GLARE, 0
				t.Lifetime, t.MinLength = o.Life or 0.4, 0.05
				t.Transparency, t.WidthScale = NumberSequence.new(0.25, 1), NumberSequence.new(1, 0.2)
				t.Parent = a.Parent
				table.insert(self.made, far)
				table.insert(self.made, t)
				table.insert(self.trails, t)
				self.load += DEAR
			end
		elseif kind == "pulse" then
			local parts = {}
			for _, name in list(x[2]) do
				local p = model:FindFirstChild(name, true)
				if p and p:IsA("BasePart") then
					table.insert(parts, { p })
				end
			end
			table.insert(self.pulses, { parts = parts, to = CreatureMoves.First(o.Color), time = o.Time or 3 })
		end
	end
	return self
end

-- its glow parts back in their own colours
local function rest(self: any)
	for _, x in self.pulses do
		for _, p in x.parts do
			if p[2] then
				p[1].Color = p[2]
			end
		end
	end
end

function Aura.Set(self: any, much: number)
	local scale = FXKit.DeviceScale -- 1, on phones 0.7, in Performance Mode 0.5
	if much == self.much and scale == self.scale then
		return
	end
	self.much, self.scale = much, scale
	local on = much > 0
	for _, x in self.steady do
		x[1].Rate, x[1].Enabled = x[2] * much * scale, on
	end
	for _, x in self.steps do
		x[1].Rate, x[1].Enabled = x[2] * much * scale, on and self.walking
	end
	for _, t in self.trails do
		t.Enabled = on
	end
	for _, x in self.veils do
		x.b.Enabled = on
	end
	for _, x in self.rays do
		x.Enabled = on
	end
	if not on then
		for _, x in self.arcs do
			x.b.Enabled = false
		end
		rest(self)
	end
end

function Aura.Step(self: any, now: number, busy: boolean?)
	if self.much <= 0 or now - self.at < 0.07 then -- 14 times a second is enough for all of it
		return
	end
	local dt = now - self.at
	self.at = now
	self:Set(self.much) -- the player may have switched Performance Mode
	if #self.steps > 0 then
		local gone = (self.body.Position - self.seen) * Vector3.new(1, 0, 1)
		self.seen = self.body.Position
		local v = gone.Magnitude / dt
		local walking = v > WALKS and v < RUNS
		if walking ~= self.walking then
			self.walking = walking
			for _, x in self.steps do
				x[1].Enabled = walking
			end
		end
	end
	for _, x in self.puffs do
		if now >= x.next then
			if x.next > 0 then
				for _, e in x.es do
					e:Emit(math.max(1, math.floor(x.n * self.much * self.scale + 0.5)))
				end
			end
			x.next = now + x.every * rng:NextNumber(0.8, 1.2)
		end
	end
	for _, x in self.arcs do
		if x.b.Enabled and now >= x.off then
			x.b.Enabled = false
		elseif now >= x.next then
			local i, h = rng:NextInteger(1, #x.at - 1), self.h
			x.b.Attachment0, x.b.Attachment1 = x.at[i], x.at[i + 1]
			x.b.CurveSize0, x.b.CurveSize1 = rng:NextNumber(-0.12, 0.12) * h, rng:NextNumber(-0.12, 0.12) * h
			x.b.Enabled, x.off, x.next = true, now + 0.24, now + x.every * rng:NextNumber(0.6, 1.4) / math.max(0.5, self.scale)
		end
	end
	for _, x in self.veils do
		local wave = sin(now * 0.9 + x.phase)
		x.b.CurveSize0, x.b.CurveSize1 = x.sag * (1 + 0.35 * wave), -x.sag * (1 - 0.35 * wave)
		x.b.Width0, x.b.Width1 = x.wide * (1 + 0.15 * wave), x.wide * (1 - 0.15 * wave)
	end
	if not busy then
		for _, x in self.pulses do
			for i, p in x.parts do
				local k = 0.5 + 0.5 * sin(rad(360) * (now / x.time - 0.7 * (i - 1) / #x.parts))
				p[2] = p[2] or p[1].Color -- read only now: TierAura turns bright lamps down when the pet comes in
				p[1].Color = p[2]:Lerp(x.to, (if string.sub(p[1].Name, 1, 4) == "Head" then 0.15 else 0.55) * k * k) -- its eyes keep their colour
			end
		end
	end
end

function Aura.Destroy(self: any)
	rest(self)
	for _, x in self.made do
		x:Destroy()
	end
	table.clear(self.made)
end

return M
