--!nocheck
-- TierAura (client): the mark of a pet's rarity in the world. What goes on round the creature itself is its own (Pets/CreatureAura); this is
-- the light it stands in, so that one can tell from afar how rare it is. From Epic on every rarity has a picture of its own on the ground
-- under it (tools/art/marks_paint.py), in the colours of its cards, larger and livelier the rarer it is:
--   Epic two slow arms of violet   Legendary a small sun   Mythic blades of rose light   Sacred a star in old gold   Divine a wreath of flames
--   Celestial night with a moon that goes round   Eternal a loop without an end   Cosmic a galaxy   Supreme light broken into seven colours
--   Secret a piece of an unknown sky with its star signs   Ascended feathers of light, and a dawn behind it
--   Primordial black glass over fire with the first star signs, and the first dawn behind it
-- From Legendary on a few pieces of light rise at its rim. In a flight there is no ground: there it draws one ribbon in those colours.
-- Nothing circles the pet and nothing is ever before it (owner, 2026-12-21 and 27): the mark lies flat, the dawn stands on its far side.
--   TierAura.Watch(folder)                pets whose models come and go under `folder` get their mark by themselves
--   TierAura.Add(model, rarity?) -> mark  one pet; the model's pivot is at its feet. It ends when the model is destroyed
--   TierAura.Flourish(model)              its mark swells once
--   TierAura.Arrive(plot, rarity)         a Cosmic pet or a rarer one comes to a pen: its world opens in the sky over it,
--                                         for everybody in the hub, and goes into the pet (Watch calls it)
-- The pet is only read, never moved; only its own white lamps are turned down (LAMP). One loop on RenderStepped. Only the FULL nearest pets
-- in view move every frame, throw light and have a dawn; of the others a third a frame; at OUT studs everything has faded. Performance Mode:
-- nearer limits and half the light. Reduced Motion: the mark lies still.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local WorldConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorldConfig"))

local TierAura = {}

local TOUCH = UserInputService.TouchEnabled
local FULL = if TOUCH then 5 else 12
local EVENTS, FADE, OUT = 60, 80, 115 -- studs: light and dawns, where the marks begin to fade, where they are gone
local SWELL = 2.4 -- seconds a mark swells
local HANG = 1.2 -- studs: a mark is never farther than this under the feet; a creature that flies has it in the air, or it would lie alone on the lawn
local TAU = 2 * math.pi
local sin, cos, floor, clamp, max, min = math.sin, math.cos, math.floor, math.clamp, math.max, math.min
local V3, CF, ANG = Vector3.new, CFrame.new, CFrame.Angles
local WHITE = Color3.new(1, 1, 1)
local rng = Random.new()
local budget = FXKit.budget(if TOUCH then 160 else 420, 160)

local function rgb(r, g, b)
	return Color3.fromRGB(r, g, b)
end
local function tex(name)
	return FXKit.tex(name) or ""
end
local function ease(u) -- slow, fast, slow
	return u * u * (3 - 2 * u)
end
local function out(u) -- fast, then slow
	return 1 - (1 - u) ^ 3
end
local function hump(u, a, b) -- 0 -> 1 by a, 1 until b, -> 0 at 1
	return if u < a then ease(u / a) elseif u > b then ease((1 - u) / (1 - b)) else 1
end

local home: Folder? = nil
local function host()
	if not home or not home.Parent then
		local f = Instance.new("Folder")
		f.Name = "TierAuraFX"
		f.Parent = workspace
		home = f
	end
	return home
end
local function part(size)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency, p.Size, p.CFrame = 1, size or Vector3.one, CF(0, -500, 0)
	p.Parent = host()
	return p
end

-- everything that moves this frame goes to the engine in one call
local mp, mc = {}, {}
local function move(p, cf)
	local n = #mp + 1
	mp[n], mc[n] = p, cf
end
local PARK = CF(0, -500, 0)

-- particles of the arrivals ------------------------------------------------------------------------------------------
-- one emitter for each kind and size step, shared by all; it jumps to where it is needed and throws a few

local NR, seq, seqT, fade, cs = NumberRange.new, FXKit.seq, FXKit.seqT, FXKit.fade, FXKit.cs
local FLAT = Enum.ParticleOrientation.VelocityPerpendicular
local SPEC = {
	fall = function(k) -- star dust that is pulled in toward the pet
		return { tex = tex("vfx_star4"), light = 0.2, color = cs(rgb(170, 140, 255), rgb(255, 96, 240)), life = NR(0.8, 1.1), size = seq({ 0, 0.42 * k, 0.12 * k }, 0.4), alpha = fade(0, 0.3, 0.8), speed = NR(2.6 * k, 3.4 * k), spread = Vector2.new(6, 6), spin = NR(-90, 90) }
	end,
	glint = function(k)
		return { tex = tex("vfx_star4"), life = NR(0.3, 0.5), size = seqT({ 0, 0, 0.3, 1.5 * k, 1, 0 }), alpha = seq({ 0, 0, 0.3 }), speed = NR(0), spin = NR(60, 120), brightness = 1.6 }
	end,
	rise = function(k) -- a feather that lets go of the grass and goes up; pale blue, or the white lawn would swallow it
		return { tex = tex("aura_feather_fb"), book = "loop", fps = NR(7, 10), light = 0.05, influence = 0, color = cs(rgb(176, 206, 255), rgb(232, 242, 255)), life = NR(2.2, 3), size = seq({ 0.3 * k, 1.15 * k, 0.7 * k }, 0.25), alpha = fade(0, 0.15, 0.6),
			rot = NR(-60, 60), spin = NR(-34, 34), speed = NR(0.2 * k, 0.7 * k), drag = 0.5, spread = Vector2.new(20, 20), accel = V3(0, 1.5 * k, 0) }
	end,
	cinder = function(k) -- a glowing crumb that rock spits out (Mythic's `ember` is a tongue of flame)
		return { tex = tex("vfx_ember"), light = 0.1, color = cs(rgb(255, 206, 110), rgb(255, 110, 24), rgb(150, 26, 6)), life = NR(1, 1.7), size = seq({ 0.4 * k, 0.32 * k, 0 }, 0.4), alpha = seq({ 0, 0, 0.2 }), rot = NR(0, 360), spin = NR(-140, 140), speed = NR(1.5 * k, 3.6 * k), drag = 1.2, spread = Vector2.new(46, 46), accel = V3(0, 1.8 * k, 0) }
	end,
	maw = function(k) -- and under all of it where it stands or comes down
		return { tex = tex("aura_magma"), book = "once", light = 0, influence = 0, life = NR(2, 2.4), size = seq({ 2.7 * k }), alpha = seq({ 0, 0 }), orient = FLAT, speed = NR(0.001), spread = Vector2.zero, rot = NR(-20, 20) }
	end,
	slip = function(k) -- a torn line of picture
		return { tex = tex("vfx_streak"), light = 0, color = cs(rgb(44, 240, 222), rgb(0, 150, 142)), life = NR(0.08, 0.17), size = seq({ 1.5 * k, 1.9 * k }, 0.3), squash = seq({ -1.2 }), alpha = seq({ 0, 0.4 }), rot = NR(0), speed = NR(4 * k, 22 * k), spread = Vector2.new(4, 4) }
	end,
}
local thrower = nil
local books = {}
local lens = Vector3.zero -- where the camera is
local function emit(kind, k, cf, n)
	n = FXKit.take(budget, max(1, n * FXKit.DeviceScale))
	if n <= 0 or (cf.Position - lens).Magnitude < 3 then
		return
	end
	local b = clamp(floor(k * 2 + 0.5), 1, 6)
	local row = books[kind] or {}
	books[kind] = row
	local x = row[b]
	if not x then
		if not thrower then
			thrower = part()
			thrower.CFrame = CFrame.identity
		end
		local a = Instance.new("Attachment")
		a.Parent = thrower
		x = { a = a, e = FXKit.emitter(a, SPEC[kind](b / 2)) }
		row[b] = x
	end
	x.a.WorldCFrame = cf
	x.e:Emit(n)
end
-- n throws out from under the pet, as uneven as chance makes them, each leaning about `lean` radians from straight up
local function scatter(kind, k, at, n, r0, lean, each)
	for _ = 1, n do
		local a, r = rng:NextNumber() * TAU, r0 * rng:NextNumber(0.15, 1)
		emit(kind, k, CF(at.X + sin(a) * r, at.Y, at.Z + cos(a) * r) * ANG(0, a + rng:NextNumber(-0.5, 0.5), 0) * ANG(lean * rng:NextNumber(0.6, 1.1), 0, 0), each or 1)
	end
end

-- pictures that lie on the ground (or stand, or face the sky) ---------------------------------------------------------

local function quad(name, both)
	local p = part(V3(1, 0.05, 1))
	local q = { p = p, d = {}, a = 0, s = 0 }
	for _, face in if both then { Enum.NormalId.Top, Enum.NormalId.Bottom } else { Enum.NormalId.Top } do
		local d = Instance.new("Decal")
		d.Face, d.Texture, d.Transparency = face, tex(name), 1
		d.Parent = p
		table.insert(q.d, d)
	end
	return q
end
-- the engine shows a Top decal turned half round (its top edge at +Z); with this turn a picture's right is the part's +X
-- and its top is -Z. A Bottom decal is then its mirror image
local HALF = ANG(0, math.pi, 0)
local function lay(q, cf, size, alpha, sizeZ)
	if alpha < 0.02 then
		if q.a > 0 then
			q.a = 0
			for _, d in q.d do
				d.Transparency = 1
			end
			move(q.p, PARK)
		end
		return
	end
	if math.abs(alpha - q.a) > 0.012 then
		q.a = alpha
		for _, d in q.d do
			d.Transparency = 1 - alpha
		end
	end
	if math.abs(size - q.s) > 0.03 then
		q.s = size
		q.p.Size = V3(size, 0.05, sizeZ or size)
	end
	move(q.p, cf * HALF)
end

-- solid things: a clone of a TierBits piece, turned about its own middle
local function bit(name)
	local src = ReplicatedStorage:FindFirstChild("Assets")
	src = src and src:FindFirstChild("RevealWorlds")
	src = src and src:FindFirstChild("TierBits")
	src = src and src:FindFirstChild(name)
	if not src then
		return nil
	end
	local p = src:Clone()
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency, p.CFrame = 1, PARK
	p.Parent = host()
	return { p = p, size = src.Size, pv = p:GetAttribute("Pivot") or Vector3.zero, a = 0, s = 0 }
end
local function put(b, cf, scale, alpha)
	if not b then
		return
	end
	alpha *= clamp((cf.Position - lens).Magnitude / 3 - 1, 0, 1) -- gone at 3 studs from the camera, all there at 6
	if alpha < 0.02 or scale < 0.02 then
		if b.a > 0 then
			b.a = 0
			b.p.Transparency = 1
			move(b.p, PARK)
		end
		return
	end
	if math.abs(alpha - b.a) > 0.02 then
		b.a = alpha
		b.p.Transparency = 1 - alpha
	end
	if math.abs(scale - b.s) > 0.01 * scale then
		b.s = scale
		b.p.Size = b.size * scale
	end
	move(b.p, cf * CF(b.pv * -scale))
end

-- a ribbon that a moving pair of points leaves behind; flat = it lies like a road, else it stands like a curtain
local function trail(o)
	local p = part(V3(0.2, 0.2, 0.2))
	local a, b = Instance.new("Attachment"), Instance.new("Attachment")
	a.Parent, b.Parent = p, p
	local t = Instance.new("Trail")
	t.Attachment0, t.Attachment1 = a, b
	t.Texture, t.TextureLength, t.TextureMode = tex(o.tex), o.len or 4, if o.whole then Enum.TextureMode.Stretch else Enum.TextureMode.Wrap
	t.Color = o.color or ColorSequence.new(WHITE)
	t.Transparency = seqT(o.alpha or { 0, 0, 0.5, 0.25, 1, 1 })
	t.Lifetime, t.LightEmission, t.LightInfluence, t.FaceCamera, t.MinLength = o.life, o.light or 1, 0, o.face == true, 0.12
	if o.taper then
		t.WidthScale = seqT(o.taper)
	end
	t.Enabled = false
	t.Parent = p
	return { p = p, a = a, b = b, t = t, w = 0, flat = o.flat, on = false, life = o.life }
end
local function draw(r, cf, width, on, sp, len) -- sp, len: at `sp` studs a second it stays `len` studs long, so it never reaches the camera
	if on ~= r.on then
		r.on = on
		if on then
			r.t:Clear()
		end
		r.t.Enabled = on
	end
	if not on then
		return
	end
	if len then
		local life = clamp(len / max(sp, 1), 0.07, r.life)
		if math.abs(life - (r.now or 0)) > 0.12 * life then
			r.now = life
			r.t.Lifetime = life
		end
	end
	if math.abs(width - r.w) > 0.04 then
		r.w = width
		local side = if r.flat then V3(width / 2, 0, 0) else V3(0, width / 2, 0)
		r.a.Position, r.b.Position = side, -side
	end
	move(r.p, cf)
end

-- beams with two free ends, pooled by look
local function beam(o)
	local a, b = Instance.new("Attachment"), Instance.new("Attachment")
	if not thrower then
		thrower = part()
		thrower.CFrame = CFrame.identity
	end
	a.Parent, b.Parent = thrower, thrower
	local q = Instance.new("Beam")
	q.Attachment0, q.Attachment1 = a, b
	q.Texture, q.TextureMode, q.TextureLength, q.TextureSpeed = tex(o.tex), if o.len then Enum.TextureMode.Wrap else Enum.TextureMode.Stretch, o.len or 1, o.speed or 0
	q.Color, q.LightEmission, q.LightInfluence, q.Brightness = o.color or ColorSequence.new(WHITE), o.light or 1, 0, o.bright or 1
	q.FaceCamera, q.Segments, q.ZOffset = o.face ~= false, o.seg or 1, o.zoff or 0
	q.Enabled = false
	q.Parent = thrower
	return { q = q, a = a, b = b, al = -1, on = false }
end
local pools = {}
local MAKE = {
	ray = function()
		return beam({ tex = "aura_ray", light = 0.35 })
	end,
	hue = function() -- a ray that keeps its colour before the bright sky
		return beam({ tex = "aura_ray", seg = 5, light = 0.05 })
	end,
	blaze = function() -- the same track in the air: fire
		return trail({ tex = "aura_ribbon", color = cs(rgb(255, 244, 170), rgb(255, 150, 20), rgb(240, 50, 20)), life = 1.5, face = true, len = 7, light = 0.25, alpha = { 0, 0, 0.45, 0.15, 1, 1 }, taper = { 0, 1, 1, 0.3 } })
	end,
}
local function take(kind) -- one of MAKE, or a solid piece by its name
	local row = pools[kind]
	return row and table.remove(row) or (if MAKE[kind] then MAKE[kind]() else bit(kind))
end
local function give(kind, x)
	if x then
		pools[kind] = pools[kind] or {}
		table.insert(pools[kind], x)
	end
end
local function shine(b, p0, p1, w0, w1, a0, a1, knee, peak) -- a beam from p0 to p1; a0, a1 = how solid it is at each end, peak = and at `knee` of its way (a joint of the beam has to lie there: the engine asks only at the joints)
	local on = a0 > 0.02 or a1 > 0.02 or (peak or 0) > 0.02
	if on ~= b.on then
		b.on = on
		b.q.Enabled = on
	end
	if not on then
		return
	end
	b.a.WorldPosition, b.b.WorldPosition = p0, p1
	b.q.Width0, b.q.Width1 = w0, w1
	local key = (floor((peak or 0) * 40) * 100 + floor(a0 * 40)) * 100 + floor(a1 * 40)
	if key ~= b.al then
		b.al = key
		b.q.Transparency = if peak then NumberSequence.new({ NumberSequenceKeypoint.new(0, 1 - a0), NumberSequenceKeypoint.new(knee, 1 - peak), NumberSequenceKeypoint.new(1, 1 - a1) }) else NumberSequence.new(1 - a0, 1 - a1)
	end
end

-- short things that run for a while ----------------------------------------------------------------------------------

local acts = {}
local function act(a, life, step, done)
	table.insert(acts, { a = a, t = 0, life = life, step = step, done = done })
end

-- the nearest place to `at` on the pen of `a` that is `r` clear of its fence
local INSIDE = WorldConfig.PLOT_SIZE.X / 2 - 1.4
local function keep(a, at, r)
	if not a.yard then
		return at
	end
	local p, e = a.yard:PointToObjectSpace(at), INSIDE - (r or 0.8)
	return a.yard * V3(clamp(p.X, -e, e), p.Y, clamp(p.Z, -e, e))
end
local state = nil -- ClientState, for the sounds
local function every(a, key, gap, dt) -- true once every `gap` seconds
	local t = (a[key] or rng:NextNumber() * gap) + dt
	a[key] = if t >= gap then 0 else t
	return t >= gap
end
local RAINBOW = { rgb(255, 84, 84), rgb(255, 170, 60), rgb(255, 240, 90), rgb(110, 240, 120), rgb(90, 214, 255), rgb(130, 130, 255), rgb(246, 110, 255) }
-- a wing on a board. The picture grows from its left edge, a fifth up from its foot: that corner stands at `at`, between the
-- shoulders, the wing sweeps out, up and a little back; roll = its beat about the spine, lean = back from upright. Turned half
-- round for the left side, a board has its right edge outward again and its foot down
local function board(q, at, g, side, roll, lean, s, root, alpha)
	local cf = CF(at) * ANG(0, g, 0) * ANG(0, -0.42 * side, 0) * ANG(0, 0, side * roll) * ANG(math.pi / 2 + lean, 0, 0)
	if side < 0 then
		cf *= ANG(0, 0, math.pi)
	end
	lay(q, cf * CF(root * s, 0, -0.30 * s), s, alpha)
end
local ART = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("TierArt"))
local EYE = ART.eye -- Secret's eye is a book of frames in the menus' picture
local function page(q, r, i) -- frame i of r, a row of TierArt
	if i ~= q.i then
		q.i = i
		for _, d in q.d do
			d.UVOffset = Vector2.new((r[2] + i % r[6] * r[4]) / 1024, (r[3] + floor(i / r[6]) * r[5]) / 1024)
		end
	end
end
local function cut(r)
	local q = quad(r[1], true)
	for _, d in q.d do
		d.UVScale = Vector2.new(r[4] / 1024, r[5] / 1024)
	end
	page(q, r, 0)
	return q
end
local function eye()
	return cut(EYE)
end
local function gaze(q, see) -- 0 shut .. 1 wide open
	local n = EYE[6] * EYE[7]
	page(q, EYE, clamp(floor(see * (n - 1) + 0.5), 0, n - 1))
end

local function lightwings() -- two pairs: the great ones, then the small ones
	local list = {}
	for i = 1, 4 do
		local q = quad("aura_lightwing", true)
		for j, d in q.d do -- the far face shows the mirror image, as with Mythic's
			d.UVScale, d.UVOffset = Vector2.new(0.5, 1), Vector2.new(0.5 * (j - 1), 0)
		end
		list[i] = q
	end
	return list
end

-- the marks ----------------------------------------------------------------------------------------------------------
-- Tex = its picture; Tint = how much of its light it keeps (0.85): the lawn is so bright that pale colours turn white on it; Size = times the pet's own ground; Alpha; Turn = radians a second (nil: it lies as the pet stands); Light = the pieces that
-- rise at its rim: picture, how many a second, colours; Dawn = the picture behind it, Tall = its height against the pet's; Ribbon = in a flight

local TW, STAR, CUBE = { FXKit.T.twinkle, "loop" }, { FXKit.T.star4 }, { FXKit.T.cubeglow, "pick", 2 }
local MARK = {
	Epic = { Tex = "mark_epic", Size = 1, Alpha = 0.9, Turn = 0.22, Ribbon = { rgb(214, 160, 255), rgb(120, 40, 230) } },
	Legendary = { Tex = "mark_legendary", Size = 1.05, Alpha = 0.85, Turn = 0.1, Light = { TW, 1.6, rgb(255, 250, 214), rgb(255, 196, 40) }, Ribbon = { rgb(255, 240, 160), rgb(240, 150, 20) } },
	Mythic = { Tex = "mark_mythic", Size = 1.12, Alpha = 0.92, Turn = -0.08, Light = { CUBE, 2, rgb(255, 220, 236), rgb(255, 64, 140) }, Ribbon = { rgb(255, 180, 214), rgb(220, 20, 110) } },
	Sacred = { Tex = "mark_sacred", Size = 1.18, Alpha = 0.9, Light = { STAR, 2.2, rgb(255, 255, 246), rgb(255, 214, 120) }, Ribbon = { rgb(255, 252, 230), rgb(214, 160, 60) } },
	Divine = { Tex = "mark_divine", Size = 1.22, Alpha = 0.88, Turn = 0.14, Light = { CUBE, 2.6, rgb(255, 236, 160), rgb(255, 118, 26) }, Ribbon = { rgb(255, 232, 150), rgb(240, 90, 16) } },
	Celestial = { Tex = "mark_celestial", Tint = 0.78, Size = 1.25, Alpha = 0.9, Turn = 0.2, Light = { TW, 3, rgb(255, 255, 255), rgb(150, 160, 255) }, Ribbon = { rgb(220, 226, 255), rgb(70, 66, 216) } },
	Eternal = { Tex = "mark_eternal", Size = 1.4, Alpha = 0.95, Light = { CUBE, 3.2, rgb(255, 220, 210), rgb(255, 50, 70) }, Ribbon = { rgb(255, 196, 190), rgb(190, 10, 40) } },
	Cosmic = { Tex = "aura_galaxy", Size = 1.35, Alpha = 0.92, Turn = 0.26, Light = { STAR, 3.6, rgb(255, 226, 255), rgb(240, 90, 255) }, Ribbon = { rgb(255, 190, 255), rgb(90, 60, 236) } },
	Supreme = { Tex = "mark_supreme", Size = 1.35, Alpha = 0.82, Turn = 0.18, Light = { CUBE, 4, unpack(RAINBOW) }, Ribbon = RAINBOW },
	Secret = { Tex = "mark_secret", Size = 1.45, Alpha = 0.9, Turn = 0.12, Light = { TW, 4.4, rgb(236, 255, 252), rgb(40, 255, 230) }, Ribbon = { rgb(190, 255, 248), rgb(0, 130, 130) } },
	Ascended = { Tex = "mark_ascended", Size = 1.4, Alpha = 0.86, Turn = 0.07, Light = { STAR, 4.8, rgb(255, 255, 255), rgb(150, 190, 255) }, Dawn = "mark_dawn_ascended", Tall = 0.95, Ribbon = { rgb(255, 255, 255), rgb(130, 170, 250) } },
	Primordial = { Tex = "mark_primordial", Size = 1.5, Alpha = 0.92, Turn = 0.09, Light = { CUBE, 5.4, rgb(255, 246, 190), rgb(255, 120, 30), rgb(150, 20, 6) }, Dawn = "mark_dawn_primordial", Tall = 1.05, Ribbon = { rgb(255, 236, 150), rgb(255, 90, 20) } },
}
TierAura.MARK = MARK

-- the pieces that rise at the rim of a mark: they come out of the outer third of the plate it lies on
local function rim(q, a, light)
	local n, h = #light, a.h
	local colours = {}
	for i = 3, n do
		colours[i - 2] = ColorSequenceKeypoint.new((i - 3) / (n - 3), light[i])
	end
	local size = min(0.05 * h, 0.7) -- a cube or a star fills half of its picture
	return FXKit.emitter(q.p, {
		tex = light[1][1], book = light[1][2], grid = light[1][3], light = 0.4, color = ColorSequence.new(colours), life = NR(1.6, 2.6),
		size = seq({ size * 0.3, size, size * 0.2 }, 0.3), alpha = fade(0.05, 0.2, 0.6), speed = NR(0.05 * h, 0.13 * h), spread = Vector2.new(8, 8), spin = NR(-50, 50),
		shape = Enum.ParticleEmitterShape.Disc, partial = 0.3, zoff = -0.1, name = "TierMark",
	})
end

-- a new pet of the five rarest tiers: what opens over its pen --------------------------------------------------------
-- o: sky (the pen's middle, on its grass), at (the pet that has come, wherever it walks meanwhile), face (toward the pad), a
-- (the pet, for `act`). Each returns its length and a step(u, t, dt), and what to tidy up. What it lets go it lets go into the pet

local ARRIVE = {}

ARRIVE.Cosmic = function(o) -- a galaxy opens, pours its stars into the pet, and goes in after them
	local disc, glow = quad("aura_galaxy", true), quad("vfx_glow", true)
	for _, d in glow.d do
		d.Color3 = rgb(236, 130, 255)
	end
	local arms, hit = {}, false
	for i = 1, 5 do
		arms[i] = take("ray")
		arms[i].q.Color = cs(rgb(255, 226, 255), rgb(170, 110, 255))
	end
	return 5, function(_, t)
		local open, fall = out(clamp(t / 1.3, 0, 1)), ease(clamp((t - 3.1) / 0.65, 0, 1))
		local size = (5 + 78 * open) * (1 - 0.94 * fall)
		local mid = (o.sky + V3(0, 46, 0)):Lerp(o.at, fall)
		local spin = 5 * out(clamp(t / 2, 0, 1)) + t * 0.5 + 6 * fall
		local gone = clamp((4.0 - t) / 0.25, 0, 1)
		local cf = CFrame.lookAt(mid, mid + o.face) * ANG(0.6 * (1 - fall), 0, 0) -- its face leans down to who stands at the pad
		lay(disc, cf * ANG(0, spin, 0), size, min(1, t * 3) * gone)
		lay(glow, cf * CF(0, -0.4, 0), size * 0.9, 0.7 * min(1, t * 2) * gone)
		for i, b in arms do -- its arms run down into the pen like water
			local q = hump(clamp((t - 1.0 - i * 0.12) / 2.4, 0, 1), 0.3, 0.75)
			local g = -spin * 0.6 + TAU * i / 5
			local p0 = (cf * CF(sin(g) * size * 0.40, 0, cos(g) * size * 0.40)).Position
			b.a.CFrame, b.b.CFrame = CF(p0) * ANG(0, g, -1.2), CF(o.at) * ANG(0, g + 2, 1.4)
			b.q.CurveSize0, b.q.CurveSize1, b.q.Segments = 16, 9, 14
			shine(b, p0, p0:Lerp(o.at, q), 3.4, 0.9, 0.9 * q, 0.5 * q)
		end
		if t > 0.8 and t < 3.4 and every(o, "t1", 0.05, 1 / 60) then
			local g, R = rng:NextNumber() * TAU, rng:NextNumber(0.2, 1) * size * 0.45
			local p0 = (cf * CF(sin(g) * R, 0, cos(g) * R)).Position
			emit("fall", 3, CFrame.lookAt(p0, o.at) * ANG(-math.pi / 2, 0, 0), 1)
		end
		if t > 3.72 and not hit then
			hit = true
			scatter("glint", 3, o.at, 10, 5, 1.2)
			o.land()
		end
	end, function()
		disc.p:Destroy()
		glow.p:Destroy()
		for _, b in arms do
			shine(b, o.at, o.at, 0, 0, 0, 0)
			b.q.CurveSize0, b.q.CurveSize1, b.q.Segments = 0, 0, 1
			give("ray", b)
		end
	end
end

ARRIVE.Supreme = function(o) -- white light strikes a crystal in the sky and opens in seven colours, which close on the pet
	local gem, down, fan, hit = bit("ShardB"), take("ray"), {}, false
	down.q.Color = ColorSequence.new(WHITE)
	for i, c in RAINBOW do
		fan[i] = take("hue")
		fan[i].q.Color = ColorSequence.new(WHITE:Lerp(c, 0.85), c)
	end
	local side = o.face:Cross(Vector3.yAxis).Unit
	return 5.2, function(_, t)
		local mid = o.sky + V3(0, 25 + 0.8 * sin(t * 2), 0)
		local down_ = (o.at - mid).Unit
		local q = out(clamp((t - 0.15) / 0.5, 0, 1)) * (1 - ease(clamp((t - 4.0) / 0.5, 0, 1)))
		put(gem, CF(mid) * ANG(0, t * 2.4, 0.18), 16 * q, 0.97 * min(1, q * 2))
		local beamOn = hump(clamp(t / 4.4, 0, 1), 0.06, 0.9)
		shine(down, mid + V3(0, 190, 0) + side * 40, mid, 11, 5, 0.9 * beamOn, beamOn)
		local open = out(clamp((t - 0.7) / 1.0, 0, 1))
		local fold = ease(clamp((t - 3.4) / 0.75, 0, 1))
		for i, b in fan do -- it stands open like a peacock's tail, sways, then folds down on the pen
			local g = (i - 4) * (0.33 * open + 0.03 * sin(t * 1.4 + i)) * (1 - fold)
			local dir = (Vector3.yAxis * cos(g) + side * sin(g)) * (1 - fold) + down_ * fold
			local L = (118 * open) * (1 - fold) + (o.at - mid).Magnitude * fold
			shine(b, mid, mid + dir * L, 3, 24 - 20 * fold, 0.95 * open, 0.30 * open * (1 - fold) + 0.6 * fold * clamp((4.4 - t) * 3, 0, 1))
			if t > 4.25 then
				shine(b, mid, mid, 0, 0, 0, 0)
			end
		end
		if t > 4.1 and not hit then
			hit = true
			scatter("glint", 3, o.at, 10, 5, 1.1)
			o.land()
		end
	end, function()
		if gem then
			gem.p:Destroy()
		end
		shine(down, o.at, o.at, 0, 0, 0, 0)
		give("ray", down)
		for _, b in fan do
			shine(b, o.at, o.at, 0, 0, 0, 0)
			give("hue", b)
		end
	end
end

ARRIVE.Secret = function(o) -- the sky over the pen cracks in three blows, and something behind it looks down
	local dark, panes, lid, broke = quad("vfx_glow", true), {}, eye(), 0
	for _, d in dark.d do
		d.Color3 = rgb(4, 26, 34)
	end
	for i = 1, 3 do
		panes[i] = quad("aura_crack", true)
	end
	return 5.4, function(_, t)
		local mid = o.sky + V3(0, 33, 0)
		local cf = CFrame.lookAt(mid, mid + o.face * 3 - Vector3.yAxis) * ANG(-math.pi / 2, 0, 0)
		local heal = ease(clamp((t - 4.0) / 0.45, 0, 1))
		if heal > 0.3 and not o.done then
			o.done = true
			o.land()
		end
		local n = if t > 1.35 then 3 elseif t > 0.7 then 2 elseif t > 0.1 then 1 else 0
		if n > broke then
			broke = n
			FXKit.pulse(mid, rgb(40, 255, 230), 60, 0.35)
			for _ = 1, 4 do
				emit("slip", 3, cf * CF(rng:NextNumber(-14, 14), 0.5, rng:NextNumber(-9, 9)) * ANG(0, 0, math.pi / 2), 1)
			end
		end
		lay(dark, cf * CF(0, -0.6, 0), (30 + 22 * n) * (1 - heal), if n > 0 then 0.9 * (1 - heal) else 0)
		for i, q in panes do
			local since = t - (if i == 1 then 0.1 elseif i == 2 then 0.7 else 1.35)
			local s = if since < 0 then 0 elseif since < 0.05 then 0.55 elseif since < 0.1 then 0.85 else 1 + 0.06 * math.exp(-(since - 0.1) * 12)
			lay(q, cf * CF(0, 0.1 * i, 0) * ANG(0, i * 2.1, 0), (18 + 17 * i) * max(s, 0.01) * (1 - heal), if since > 0 then 1 - heal else 0)
		end
		-- it opens in the middle of the crack, looks at the pen, blinks away
		local see = clamp((t - 1.7) / 0.35, 0, 1) * clamp((3.9 - t) / 0.2, 0, 1)
		gaze(lid, see)
		lay(lid, cf * CF(1.2 * sin(t * 1.7), 0.5, 1.5 * see) * HALF, 27, if see > 0.02 then 1 else 0, 27 * EYE[5] / EYE[4])
	end, function()
		dark.p:Destroy()
		lid.p:Destroy()
		for _, q in panes do
			q.p:Destroy()
		end
	end
end

ARRIVE.Ascended = function(o) -- a star comes out over the pen and opens four wings; the feathers of the lawn go up to it, then it folds them round the pet
	local star, pair, down, hit = quad("vfx_glow", true), lightwings(), take("ray"), false
	for _, d in star.d do
		d.Color3 = rgb(196, 222, 255)
	end
	down.q.Color = cs(WHITE, rgb(170, 208, 255))
	local yaw = math.atan2(-o.face.X, -o.face.Z)
	return 5.8, function(_, t, dt)
		local fall = ease(clamp((t - 4.4) / 0.7, 0, 1))
		local mid = (o.sky + V3(0, 27 + 0.8 * sin(t * 1.6), 0)):Lerp(o.at, fall)
		local gone = clamp((5.2 - t) / 0.2, 0, 1)
		lay(star, CFrame.lookAt(mid, mid + o.face) * ANG(-math.pi / 2, 0, 0) * CF(0, -0.5, 0), (6 + 26 * out(clamp(t / 1.2, 0, 1))) * (1 - 0.8 * fall), 0.8 * min(1, t * 3) * gone)
		for i, q in pair do
			local side, small = if i % 2 == 1 then 1 else -1, i > 2
			local open = out(clamp((t - (if small then 0.95 else 0.45)) / 0.8, 0, 1)) * (1 - 0.9 * fall)
			local roll = -0.4 - (if small then 0.85 else 0) - 0.8 * (1 - open) + 0.13 * sin(t * 2.1 - (if small then 0.7 else 0)) * open
			board(q, mid, yaw, side, roll, 0, (if small then 24 else 36) * (0.12 + 0.88 * open), 0.40, 0.96 * min(1, open * 3) * gone)
		end
		local q = hump(clamp((t - 0.8) / 4, 0, 1), 0.15, 0.85)
		shine(down, mid, o.at, 3, 9, 0.7 * q, 0.35 * q)
		if t > 1.2 and t < 4 and every(o, "t1", 0.3, dt) then
			emit("rise", 3, CF(o.sky + V3(rng:NextNumber(-INSIDE, INSIDE) * 0.8, 0.5, rng:NextNumber(-INSIDE, INSIDE) * 0.8)), 1)
		end
		if t > 5.05 and not hit then
			hit = true
			scatter("glint", 3, o.at, 3, 5, 1.1)
			o.land()
		end
	end, function()
		star.p:Destroy()
		for _, q in pair do
			q.p:Destroy()
		end
		shine(down, o.at, o.at, 0, 0, 0, 0)
		give("ray", down)
	end
end

ARRIVE.Primordial = function(o) -- the sky over the pen turns to black rock; with every beat of a heart the fire in its cracks runs further out. Then a piece of it breaks loose, falls on the pet, and the ground answers in jets of fire
	local dark, veins, rock = quad("vfx_glow", true), cut(ART.veins_sky), bit("CoalC")
	for _, d in dark.d do
		d.Color3 = rgb(14, 5, 4)
	end
	local tail, jets = take("blaze"), {}
	for i = 1, 3 do
		jets[i] = take("hue")
		jets[i].q.Color = cs(rgb(255, 246, 196), rgb(255, 150, 30), rgb(226, 40, 10))
	end
	local BEAT, beats, hit = { 0.2, 1.1, 2.0 }, 0, false
	return 6.2, function(_, t)
		local mid = o.sky + V3(0, 36, 0)
		local cf = CFrame.lookAt(mid, mid + o.face * 2 - Vector3.yAxis) * ANG(-math.pi / 2, 0, 0)
		local n = if t > BEAT[3] then 3 elseif t > BEAT[2] then 2 elseif t > BEAT[1] then 1 else 0
		local since = if n > 0 then t - BEAT[n] else 0
		if n > beats then
			beats = n
			FXKit.pulse(mid, rgb(255, 96, 20), 60, 0.35)
		end
		local heal = ease(clamp((t - 3.4) / 0.6, 0, 1)) -- the sky closes over the hole while its piece falls
		local size = if n == 0 then 0 else (10 + 18 * (n - 1 + out(min(1, since / 0.35)))) * (1 - 0.5 * heal)
		local there = if n > 0 then 1 - heal else 0
		lay(dark, cf * CF(0, -0.6, 0), size * 1.5, 0.94 * there)
		lay(veins, cf * CF(0, 0.2, 0), size, there * (0.5 + 0.5 * math.exp(-since * 2.5)))
		-- the piece: it works its way out from the third beat on, hangs, and falls faster and faster
		local grow, fall = out(clamp((t - 2.0) / 0.9, 0, 1)), clamp((t - 3.4) / 0.6, 0, 1) ^ 2
		local at = (mid + cf.UpVector * (5 * grow)):Lerp(o.at, fall)
		put(rock, CF(at) * ANG(t * 1.7, t * 2.3, 0), 8 * grow * (1 - 0.6 * fall), if t < 4 then min(1, grow * 3) else 0)
		draw(tail, CF(at), 7 * (1 - 0.5 * fall), t > 3.45 and t < 4)
		if t > 4 and not hit then
			hit = true
			FXKit.pulse(o.at, rgb(255, 120, 30), 60, 0.4)
			scatter("cinder", 3, o.at, 3, 5, 1.1)
			emit("maw", 3, CF(keep(o.a, V3(o.at.X, o.sky.Y + 0.1, o.at.Z), 4)), 1)
			o.land()
		end
		for i, b in jets do
			local q = hump(clamp((t - 4 - 0.09 * i) / 1.6, 0, 1), 0.10, 0.4)
			local side = V3(-o.face.Z, 0, o.face.X) * (i - 2)
			local p0 = V3(o.at.X, o.sky.Y, o.at.Z) - o.face * 5 + side * 6 -- behind the pet
			shine(b, p0, p0 + (Vector3.yAxis + side * 0.3) * (if i == 2 then 30 else 22) * out(q), 2.2, 7, 0.95 * q, 0, 0.6, 0.8 * q)
		end
	end, function()
		for _, q in { dark, veins, rock } do
			q.p:Destroy()
		end
		draw(tail, PARK, 0, false)
		give("blaze", tail)
		for _, b in jets do
			shine(b, o.at, o.at, 0, 0, 0, 0)
			give("hue", b)
		end
	end
end

local ARRIVE_SFX = { Cosmic = { { 0, "WhooshBig", 0.7 }, { 1.0, "HarpGliss", 0.6 }, { 3.7, "HitMagic", 0.7 } }, Supreme = { { 0.1, "CrystalRing", 0.8 }, { 0.7, "ChoirHit", 0.6 }, { 4.1, "SparkleRise", 0.7 } },
	Secret = { { 0.1, "HitGlass", 0.5 }, { 0.7, "HitGlass", 0.7 }, { 1.35, "HitGlass", 1 }, { 4.0, "TimeStop", 0.5 } },
	Ascended = { { 0.4, "WingUnfurl", 0.8 }, { 0.9, "ChoirSwell", 0.6 }, { 5.0, "SparkleRise", 0.7 } },
	Primordial = { { 0.15, "Heartbeat", 1 }, { 1.05, "Heartbeat", 1 }, { 1.95, "HitCrater", 0.7 }, { 3.4, "WhooshBig", 0.8 }, { 4.0, "HitBoom", 0.9 }, { 4.15, "RockDebris", 0.7 } } }
local start
local list = {}
function TierAura.Arrive(plot, rarity)
	local make = ARRIVE[rarity]
	if not make or FXKit.calm() then
		return
	end
	local pen, who = WorldConfig.PlotCFrame(plot), {}
	for _, a in list do
		if a.pen == plot and a.rarity == rarity then
			who = a
		end
	end
	local sky = pen.Position + V3(0, WorldConfig.PLOT_TOP_Y + 0.4, 0)
	local o = { sky = sky, at = sky, face = pen.LookVector, a = who }
	function o.land() -- it goes into the pet, and its mark answers
		who.swell = SWELL
	end
	local ear = part()
	ear.CFrame = CF(sky + V3(0, 14, 0))
	local life, step, done = make(o)
	local cues = table.clone(ARRIVE_SFX[rarity])
	act(who, life, function(u, dt)
		local t = u * life
		if who.pos then
			o.at = who.pos + V3(0, 0.5 * who.h, 0)
		end
		if cues[1] and t >= cues[1][1] then
			local c = table.remove(cues, 1)
			if state and state.PlaySfx then
				state.PlaySfx(c[2], { Volume = c[3], At = ear })
			end
		end
		step(u, t, dt)
	end, function()
		done()
		ear:Destroy()
	end)
	start()
end

-- the pets -----------------------------------------------------------------------------------------------------------

local byModel = {}
local running = false
local down = RaycastParams.new()
down.FilterType = Enum.RaycastFilterType.Exclude

local function drop(a)
	local i = table.find(list, a)
	if i then
		table.remove(list, i)
	end
	byModel[a.model] = nil
	a.dead = true
	for j = #acts, 1, -1 do
		if acts[j].a == a then
			local x = table.remove(acts, j)
			if x.done then
				x.done()
			end
		end
	end
	for _, x in { a.pool, a.dawn, a.ribbon } do
		x.p:Destroy()
	end
end

local function penOf(at)
	for i in WorldConfig.Plots do
		local p = WorldConfig.PlotCFrame(i):PointToObjectSpace(at)
		if math.abs(p.X) < WorldConfig.PLOT_SIZE.X / 2 and math.abs(p.Z) < WorldConfig.PLOT_SIZE.Z / 2 then
			return i
		end
	end
	return nil
end
local frame
function start()
	if not running then
		running = true
		RunService.RenderStepped:Connect(frame)
	end
end

-- a pet of the five rarest tiers that comes after the pens' first pets were built is news to everyone, once
local born, told = os.clock(), {}
local function news(a)
	local key, now = a.pen .. ":" .. tostring(a.model:GetAttribute("SpeciesId")), os.clock()
	if not ARRIVE[a.rarity] or told[key] then
		return
	end
	told[key] = true
	if now - born > 20 and now - (told[a.pen] or 0) > 8 then -- several at once (their owner joined): one sky is enough
		told[a.pen] = now
		TierAura.Arrive(a.pen, a.rarity)
	end
end

local LAMP = 0.5 -- the hub's light blooms far round a pet's own lamps (its Neon parts): this much of a white one is left, 0.85 of a coloured one
local slots = 0
function TierAura.Add(model, rarity, o)
	if byModel[model] or not model.PrimaryPart then
		return byModel[model]
	end
	if not PetsConfig.Rarities[rarity or ""] then
		local def = PetsConfig.Get(tostring(model:GetAttribute("SpeciesId") or ""))
		rarity = model:GetAttribute("TierAura") or (def and def.Rarity) or "Common"
	end
	rarity = PetsConfig.Like(rarity)
	for _, x in model:GetDescendants() do
		if x:IsA("BasePart") and x.Material == Enum.Material.Neon then
			local _, strong = x.Color:ToHSV()
			x.Color = x.Color:Lerp(Color3.new(), 0.15 + (0.85 - LAMP) * (1 - strong))
		end
	end
	local def = MARK[rarity]
	if not def or workspace:GetAttribute("QANoAura") then -- Common to Rare: the creature alone (tools/pets_perf.py bare: all of them)
		return nil
	end
	local root = model.PrimaryPart
	local _, ext = model:GetBoundingBox()
	local body = model:FindFirstChild("Body") -- a leap or a dash moves the body, not the root
	local feet = {} -- its four lowest pieces: how high it is over the ground (rearing up it still stands there)
	for _, x in model:GetChildren() do
		if x:IsA("BasePart") and x ~= root and x.Transparency < 0.9 then
			local c, s = x.CFrame, x.Size
			local half = 0.5 * (math.abs(c.RightVector.Y) * s.X + math.abs(c.UpVector.Y) * s.Y + math.abs(c.LookVector.Y) * s.Z)
			table.insert(feet, { p = x, half = half, low = c.Y - half })
		end
	end
	table.sort(feet, function(x, y)
		return x.low < y.low
	end)
	local low = if feet[1] then feet[1].low - model:GetPivot().Y else 0 -- some that fly are built in the air
	for i = #feet, 5, -1 do
		feet[i] = nil
	end
	slots = (slots + 1) % 12
	local a = { model = model, root = root, po = root.CFrame:ToObjectSpace(model:GetPivot()), body = body, rest = body and model:GetPivot():PointToObjectSpace(body.Position), hang = 0, low = low, feet = feet, wait = slots % 6, shift = Vector3.zero, slid = Vector3.zero, lift = low, rarity = rarity, h = ext.Y, seed = rng:NextNumber() * TAU, see = 0, sp = 0, on = 0, swell = 0, rank = 99, dist = math.huge, ray = 0,
		wide = clamp(1.25 * math.sqrt(ext.X * ext.Z), 4, 10) * def.Size, -- its ground: long and wide creatures alike, never half a pen
		off = 0.05 + 0.012 * slots, -- marks that overlap lie on different heights, or they would flicker
		floor = o and o.Floor, pen = o and o.Pen }
	a.cf = model:GetPivot()
	a.pos, a.gy = a.cf.Position, a.floor
	a.yard = a.pen and WorldConfig.PlotCFrame(a.pen)
	a.pool = quad(def.Tex)
	local tint = def.Tint or 0.85
	a.pool.d[1].Color3 = Color3.new(tint, tint, tint)
	if def.Light then
		a.light = rim(a.pool, a, def.Light)
	end
	if def.Dawn then
		a.dawn = quad(def.Dawn)
	end
	local colours = {}
	for i, c in def.Ribbon do
		colours[i] = ColorSequenceKeypoint.new((i - 1) / (#def.Ribbon - 1), c)
	end
	a.ribbon = trail({ tex = "aura_ribbon", color = ColorSequence.new(colours), life = 0.9, face = true, len = 6, light = 0.15, alpha = { 0, 0.15, 0.5, 0.45, 1, 1 }, taper = { 0, 1, 1, 0.15 } })
	byModel[model] = a
	table.insert(list, a)
	model.Destroying:Once(function()
		drop(a)
	end)
	start()
	if a.pen then
		news(a)
	end
	return a
end

function TierAura.Get(model)
	return byModel[model]
end

function TierAura.Flourish(model)
	local a = byModel[model]
	if a then
		a.swell = SWELL
	end
end

-- standing = the folder of the pens' pets: they stay on their pen's slab
function TierAura.Watch(folder, standing)
	local function add(m)
		if m:IsA("Model") then
			task.defer(function() -- its place and attributes are set by the lines after its parent
				if m.Parent == folder then
					local at = m:GetPivot().Position
					local pen = if standing then penOf(at) else nil
					TierAura.Add(m, nil, { Pen = pen, Floor = if pen then at.Y - 0.05 else nil }) -- pets stand 0.05 over the slab
				end
			end)
		end
	end
	folder.ChildAdded:Connect(add)
	for _, m in folder:GetChildren() do
		add(m)
	end
end

function TierAura.SetState(s)
	state = s
end

local turn, sortAt = 0, 0
local crowd = {} -- how many marks each pen holds
local cost, frames = 0, 0
local STUDIO = RunService:IsStudio()

function frame(dt)
	local t0 = os.clock()
	local now = t0
	dt = min(dt, 0.1)
	turn += 1
	table.clear(mp)
	table.clear(mc)
	local cam = workspace.CurrentCamera
	local eye, look = cam.CFrame.Position, cam.CFrame.LookVector
	lens = eye
	local calm, near = FXKit.calm(), if FXKit.low() then 1.6 else 1 -- Performance Mode: EVENTS, FADE and OUT at 38, 50 and 72 studs
	if now > sortAt then -- who is near enough for all of it
		sortAt = now + 0.3
		table.sort(list, function(x, y)
			return x.dist < y.dist
		end)
		local n = 0
		table.clear(crowd)
		for _, a in list do
			if a.pen then
				crowd[a.pen] = (crowd[a.pen] or 0) + 1
			end
			n += if a.shows then 1 else 0
			a.rank = if a.shows then n else 99
		end
	end
	for i, a in list do
		local root, def = a.root, MARK[a.rarity]
		local cf = root.CFrame * a.po
		local foot = cf.Y + a.low
		if a.body and a.body.LocalTransparencyModifier < 0.9 then -- (hidden = its far twin stands in, which goes with the root)
			a.wait -= 1
			if a.wait < 0 then -- where a joint has carried a part is dear to read: every creature in its turn, ten times a second
				a.wait = 5
				local low = math.huge
				for _, x in a.feet do
					low = min(low, x.p.Position.Y - x.half)
				end
				a.shift, a.lift = a.body.Position - cf * a.rest, low - cf.Y
			end
			a.slid += (a.shift - a.slid) * min(1, dt * 12)
			foot = cf.Y + a.lift
			cf += a.slid
		end
		local p = cf.Position
		local off = p - eye
		local d = off.Magnitude * near
		a.dist = d
		local shows = d < OUT and a.model.Parent ~= nil and off:Dot(look) > -a.wide and root.LocalTransparencyModifier < 0.9
		a.shows = shows
		if not shows and a.see <= 0 then
			continue
		end
		local full = a.rank <= FULL and d < EVENTS and not calm
		if not full and (turn + i) % 3 ~= 0 then
			continue
		end
		local step = min(now - (a.last or now), 0.25)
		a.last = now
		local went = ((p - a.pos) * V3(1, 0, 1)).Magnitude
		a.cf, a.pos = cf, p
		if step > 0 and went < 14 then
			a.sp += (went / step - a.sp) * min(1, step * 9)
		end
		if not a.floor and now > a.ray then -- a pet that goes with a player: is there ground under it
			a.ray = now + 0.12
			local char = Players.LocalPlayer.Character
			down.FilterDescendantsInstances = { host(), a.model.Parent or a.model, char or a.model }
			local hit = a.sp < 60 and workspace:Raycast(p + V3(0, 1, 0), V3(0, -9, 0), down) -- the roofs and rocks a flight brushes past are no ground
			a.gy = if hit then hit.Position.Y else nil
		end
		a.see += clamp((if shows then clamp((OUT - d) / (OUT - FADE), 0, 1) else 0) - a.see, -step * 3.5, step * 2.5)
		a.on += clamp((if a.gy then 1 else 0) - a.on, -step * 4, step * 2) -- it comes and goes with the ground
		a.swell = max(0, a.swell - step)
		-- the light on the ground: it breathes slowly
		local swell = if a.swell > 0 then hump(1 - a.swell / SWELL, 0.25, 0.4) else 0
		local breath = if calm then 0 else sin(now * 1.1 + a.seed)
		local many = a.pen and (crowd[a.pen] or 0) > 4 -- a full pen: smaller and thinner, or the marks run into one another
		local alpha = def.Alpha * (0.93 + 0.07 * breath + 0.3 * swell) * (if many then 0.8 else 1) * a.see * a.on / (1 + 0.12 * a.hang) -- high in the air it is thinner: there it may cross another creature
		local _, yaw = cf:ToOrientation()
		local ground = a.gy or a.under or p.Y
		a.hang += (max(0, foot - ground - HANG) - a.hang) * min(1, step * 5) -- a little late: a short hop leaves it near the ground
		local at = V3(p.X, ground + a.hang + a.off, p.Z)
		a.under = a.gy or a.under
		lay(a.pool, CF(at) * ANG(0, if def.Turn then (if calm then a.seed else now * def.Turn + a.seed) else yaw, 0), a.wide * (if many then 0.78 else 1) * (1 + 0.015 * breath + 0.22 * swell), min(1, alpha))
		if a.light then
			local rate = if full and a.on > 0.5 and a.see > 0.5 then def.Light[2] * FXKit.DeviceScale * (1 + 4 * swell) else 0
			if math.abs(rate - (a.rate or -1)) > 0.2 or rate == 0 and a.rate ~= 0 then
				a.rate, a.light.Rate, a.light.Enabled = rate, rate, rate > 0
			end
		end
		if a.dawn then -- on the far side of the pet, facing who looks: its middle on the ground, which hides the lower half, or behind the body of one that flies
			local away = off * V3(1, 0, 1)
			away = if away.Magnitude > 0.1 then away.Unit else cf.LookVector
			local tall = def.Tall * a.h * (1 + 0.02 * breath + 0.12 * swell)
			local mid = V3(p.X, at.Y + 0.4 * tall * min(1, a.hang / 3), p.Z) + away * (0.36 * a.wide)
			lay(a.dawn, CFrame.lookAt(mid, mid + away) * ANG(math.pi / 2, 0, 0), 2 * tall, (0.8 + 0.04 * breath + 0.16 * swell) * a.see * a.on * (if d < EVENTS then 1 else 0))
		end
		draw(a.ribbon, cf * CF(0, 0.45 * a.h, 0.3 * a.wide), 0.16 * a.h, full and not a.gy and a.sp > 4 and a.see > 0.4, a.sp, 0.9 * a.wide)
	end
	for i = #acts, 1, -1 do
		local x = acts[i]
		x.t += dt
		if x.t >= x.life or x.a.dead then
			table.remove(acts, i)
			if x.done then
				x.done()
			end
		else
			x.step(x.t / x.life, dt)
		end
	end
	if #mp > 0 then
		workspace:BulkMoveTo(mp, mc, Enum.BulkMoveMode.FireCFrameChanged)
	end
	if STUDIO then
		cost += os.clock() - t0
		frames += 1
		if frames >= 60 then
			Players.LocalPlayer:SetAttribute("QAAuraCostUs", math.round(cost / frames * 1e6))
			Players.LocalPlayer:SetAttribute("QAAuras", #list)
			cost, frames = 0, 0
		end
	end
end

return TierAura
