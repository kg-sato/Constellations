--!strict
-- BlockFx (2026-12-22, owner: "Make sure that the artstyle for everything is the same, The blocky cartoon one of the clouds looks
-- pretty good for now"): particles made of blocks. Pools of the soft blocks of tools/art/film_props.py that fly, slow down, fall,
-- bounce, roll, swell, change colour on the way and shrink to nothing: the fall film's fire, smoke, dust, sparks and thrown ground.
-- Fire, smoke and dust are see-through pictures of such blocks since 2026-12-27 (owner: "the blocky style for smoke was good, just it
-- looked too solid", "alot of clipping with other entities"): puffs of tools/art/smoke_blocks.py that part, turned to the lens. A puff that would cut through a body of B.Keep, or lie
-- before it, is drawn behind it at the same size on the screen. Only sparks, crumbs and thrown ground are blocks.
-- Client-local, anchored, no collision, gone with the film; nothing is drawn without the art.
--   New(space, calm) -> B        calm (Reduced Motion): fewer of them
--   B.Add(kind, o)               one piece. kind "Boom", "Lump" (puffs of smoke or fire, 2 studs), "Bit" (a block, 1 stud),
--                                "Clod" (a piece of ground, 5 studs), "Core" (a body of light, 2 studs)
--        v, vel                  where it starts and how it flies, stage space, studs and studs a second
--        size { a, b, c }        how many times its own size: at first, at its widest (after `grow` of its life, 0.3), at its end
--        life, wait              seconds it lives; seconds before that
--        tone                    { hot = { Glow'd colours }, cold = { colours }, glow = the share of its life it is light }
--        drag, fall, spin        how fast the air stops it; how fast it is pulled down (below 0 it rises); turns a second
--        floor                   the ground's height: it bounces there, rolls out and lies still
--                                a puff never shrinks: it goes on swelling and wastes away (c is for blocks); thin = how much less of it, 0..1
--        near = true             it may fill the lens; every other one shrinks (a puff: fades) before it gets that close
--   B.Keep(slot, v?, r)          a body at v, r studs round it, that no puff may cut; nil = no longer
--   B.Wisp() -> W                a puff that stays: W.Set(v, wide, color, frame 0..15, alpha), W.Hide()
--   B.Star(v, wide, seconds)     the star of a blow, always turned to the lens
--   B.Cut(all?)                  a new shot: everything gone but what lies on the ground; true = that too
--   B.Step(dt, eye)              once a frame by the film's own clock; eye = the lens in stage space
--   B.Destroy()
--   Glow(color) -> Color3        what to give a Neon part for this colour to show
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CutsceneArt = require((script.Parent :: Instance):WaitForChild("CutsceneArt", 10) :: ModuleScript) :: any
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any

local M = {}

local AWAY = CFrame.new(0, 4000, 4000) -- high up behind the lens: no shot of the film looks there
local NEON, PLAIN = Enum.Material.Neon, Enum.Material.SmoothPlastic
local KINDS: { [string]: { any } } = {
	Bit = { { "Bit" }, 104 }, Clod = { { "Clod1", "Clod2" }, 26 },
}
-- the pictures: how many, which, how much wider than what shows of them
local PUFFS: { [string]: { any } } = { Boom = { 40, { "vfx_haze_fb", "vfx_haze2_fb" }, 3.4 }, Lump = { 72, { "vfx_haze2_fb", "vfx_haze_fb" }, 3.4 }, Core = { 4, { "vfx_glow" }, 3.2 } }
local CELL = Vector2.new(256, 256)
local STARS = 3
-- Studio pushes Neon up a steep curve, each channel by itself (measured 2026-12-22, tools/art/film_props.py glow)
local SHOWS, GIVE = { 0, 10, 15, 43, 99, 165, 215, 249, 255 }, { 0, 21, 42, 63, 84, 105, 126, 147, 162 }

export type Tone = { hot: { Color3 }?, cold: { Color3 }?, glow: number?, thin: number? }

function M.Glow(c: Color3): Color3
	local function one(x: number): number
		x = math.clamp(x * 255, 0, 255)
		for i = 2, #SHOWS do
			if x <= SHOWS[i] then
				return (GIVE[i - 1] + (GIVE[i] - GIVE[i - 1]) * (x - SHOWS[i - 1]) / (SHOWS[i] - SHOWS[i - 1])) / 255
			end
		end
		return GIVE[#GIVE] / 255
	end
	return Color3.new(one(c.R), one(c.G), one(c.B))
end

local function shown(c: Color3): Color3 -- the other way: what a colour given to Neon looks like, for a picture
	local function one(x: number): number
		x = math.clamp(x * 255, 0, 255)
		for i = 2, #GIVE do
			if x <= GIVE[i] then
				return (SHOWS[i - 1] + (SHOWS[i] - SHOWS[i - 1]) * (x - GIVE[i - 1]) / (GIVE[i] - GIVE[i - 1])) / 255
			end
		end
		return 1
	end
	return Color3.new(one(c.R), one(c.G), one(c.B))
end

local function along(list: { Color3 }, u: number): Color3
	local n = #list
	if n == 1 then
		return list[1]
	end
	local x = math.clamp(u, 0, 0.9999) * (n - 1)
	local i = math.floor(x)
	return list[i + 1]:Lerp(list[i + 2], x - i)
end

type Block = { p: BasePart, size: Vector3, on: boolean, age: number, life: number, v: Vector3, vel: Vector3, drag: number, fall: number, a: number, b: number, c: number, grow: number,
	tone: Tone, lit: boolean, hue: number, k: number, turn: CFrame, axis: Vector3, spin: number, floor: number?, still: boolean, near: boolean,
	gui: BillboardGui?, im: ImageLabel?, fill: number, book: boolean, frame: number, tilt: number }

function M.New(space: CFrame, calm: boolean): any
	local folder = Instance.new("Folder")
	folder.Name = "BlockFx"
	local B: any = {}
	local dice = Random.new(41)
	local all: { Block } = {}
	local pools: { [string]: { Block } } = {}
	local nextOf: { [string]: number } = {}
	local NONE: Tone = { cold = { Color3.new(1, 1, 1) } }
	local function piece(name: string): BasePart?
		local src = CutsceneArt.FilmCloud(name)
		if not src then
			return nil
		end
		local p = src:Clone()
		p.CFrame = space * AWAY
		p.Parent = folder
		return p
	end
	-- a picture that hangs in the air, turned to the lens
	local function picture(name: string): (Part?, BillboardGui?, ImageLabel?)
		local id = UITheme.asset(name)
		if not id then
			return nil, nil, nil
		end
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Name, p.Size, p.Transparency, p.CFrame = "Puff", Vector3.new(0.2, 0.2, 0.2), 1, space * AWAY
		local g = Instance.new("BillboardGui")
		g.LightInfluence, g.Enabled, g.Adornee, g.Size, g.ClipsDescendants = 0, false, p, UDim2.fromScale(1, 1), false
		g.Brightness = 1.3 -- the picture's own soft shading darkens yellow fire to olive
		local im = Instance.new("ImageLabel")
		im.BackgroundTransparency, im.Size, im.Image = 1, UDim2.fromScale(1, 1), id
		if name ~= "vfx_glow" then
			im.ImageRectSize = CELL
		end
		im.Parent = g
		g.Parent = p
		p.Parent = folder
		return p, g, im
	end
	for kind, q in PUFFS do
		local list: { Block } = {}
		for i = 1, math.ceil(q[1] * (if calm then 0.5 else 1)) do
			local name = q[2][(i - 1) % #q[2] + 1]
			local p, g, im = picture(name)
			if p then
				local b: Block = { p = p, size = Vector3.new(2, 2, 2), on = false, age = 0, life = 1, v = Vector3.zero, vel = Vector3.zero, drag = 0, fall = 0, a = 1, b = 1, c = 1, grow = 0.3, tone = NONE, lit = false,
					hue = -1, k = 1, turn = CFrame.identity, axis = Vector3.yAxis, spin = 0, floor = nil, still = false, near = false, gui = g, im = im, fill = q[3], book = name ~= "vfx_glow", frame = -1, tilt = 0 }
				table.insert(list, b)
				table.insert(all, b)
			end
		end
		pools[kind], nextOf[kind] = list, 0
	end
	for kind, q in KINDS do
		local list: { Block } = {}
		for i = 1, math.ceil(q[2] * (if calm then 0.5 else 1)) do
			local p = piece(q[1][(i - 1) % #q[1] + 1])
			if p then
				local b: Block = { p = p, size = p.Size, on = false, age = 0, life = 1, v = Vector3.zero, vel = Vector3.zero, drag = 0, fall = 0, a = 1, b = 1, c = 1, grow = 0.3, tone = NONE, lit = false,
					hue = -1, k = 1, turn = CFrame.identity, axis = Vector3.yAxis, spin = 0, floor = nil, still = false, near = false, gui = nil, im = nil, fill = 1, book = false, frame = -1, tilt = 0 }
				table.insert(list, b)
				table.insert(all, b)
			end
		end
		pools[kind], nextOf[kind] = list, 0
	end
	function B.Add(kind: string, o: any)
		local list = pools[kind]
		if not list or #list == 0 then
			return
		end
		local i = nextOf[kind] % #list + 1 -- the oldest one goes first when all are out
		nextOf[kind] = i
		local b = list[i]
		if b.gui then
			b.gui.Enabled = false
		elseif b.on and b.age >= 0 then
			b.p.CFrame = space * AWAY
		end
		local s = o.size
		b.on, b.still, b.age, b.life = true, false, -(o.wait or 0), o.life
		b.v, b.vel, b.drag, b.fall, b.floor = o.v, o.vel or Vector3.zero, o.drag or 0, o.fall or 0, o.floor
		b.a, b.b, b.c, b.grow = s[1], s[2], s[3], o.grow or 0.3
		b.tone, b.hue, b.near = o.tone, -1, o.near == true
		b.turn = CFrame.Angles(dice:NextNumber(0, 6), dice:NextNumber(0, 6), 0)
		b.axis, b.spin = o.axis or dice:NextUnitVector(), 2 * math.pi * (o.spin or 0)
		b.frame, b.tilt = -1, dice:NextNumber(-35, 35)
	end

	-- what no puff may cut through or hide
	local keeps: { [number]: { v: Vector3, r: number } } = {}
	function B.Keep(slot: number, v: Vector3?, r: number?)
		keeps[slot] = if v then { v = v, r = r or 4 } else nil
	end
	local function clear(v: Vector3, wide: number, eye: Vector3): number -- how many times as far from the lens it has to be: 1 = where it is
		local way, far = v - eye, 1
		for _, q in keeps do
			local to = q.v - eye
			local d = to.Magnitude
			local z = if d > 1 then way:Dot(to) / d else 0
			if z > 1 and z < d + q.r and (way * (d / z) - to).Magnitude < q.r + 0.3 * wide * d / z then
				far = math.max(far, (d + q.r) / z)
			end
		end
		return far
	end
	local parts, cfs = table.create(300), table.create(300)
	-- a puff this frame: frame of its book, see-through 0..1; not before a body, never against the lens
	local function hang(p: BasePart, g: BillboardGui, im: ImageLabel, v: Vector3, wide: number, alpha: number, near: boolean, eye: Vector3?)
		if eye then
			local k = clear(v, wide, eye)
			v, wide = eye + (v - eye) * k, wide * k
			alpha *= math.clamp(((v - eye).Magnitude - 0.35 * wide) / (if near then 5 else 12), 0, 1)
		end
		if alpha < 0.02 then
			g.Enabled = false
			return
		end
		g.Size, im.ImageTransparency, g.Enabled = UDim2.fromScale(wide, wide), 1 - alpha, true
		table.insert(parts, p)
		table.insert(cfs, space * CFrame.new(v))
	end
	local function leaf(im: ImageLabel, i: number)
		im.ImageRectOffset = Vector2.new(256 * (i % 4), 256 * (i // 4))
	end
	type Wisp = { p: BasePart, g: BillboardGui, im: ImageLabel, on: boolean, v: Vector3, wide: number, alpha: number }
	local wisps: { Wisp } = {}
	function B.Wisp(): any
		local W: any = {}
		local p, g, im = picture(if #wisps % 2 == 0 then "vfx_haze_fb" else "vfx_haze2_fb")
		if not p or not g or not im then
			W.Set, W.Hide = function() end, function() end
			return W
		end
		local w: Wisp = { p = p, g = g, im = im, on = false, v = Vector3.zero, wide = 1, alpha = 0 }
		im.Rotation = dice:NextNumber(-35, 35)
		table.insert(wisps, w)
		function W.Set(v: Vector3, wide: number, color: Color3, frame: number, alpha: number)
			w.on, w.v, w.wide, w.alpha = true, v, 1.7 * wide, alpha
			im.ImageColor3 = shown(color)
			leaf(im, math.clamp(math.floor(frame), 0, 15))
		end
		function W.Hide()
			w.on, g.Enabled = false, false
		end
		return W
	end

	-- the star of a blow
	local stars: { { p: BasePart, size: Vector3, t: number, life: number, v: Vector3, wide: number } } = {}
	for i = 1, STARS do
		local p = piece("Burst")
		if p then
			p.Material = NEON
			stars[i] = { p = p, size = p.Size, t = 1, life = 1, v = Vector3.zero, wide = 1 }
		end
	end
	local star = 0
	function B.Star(v: Vector3, wide: number, seconds: number)
		if #stars == 0 then
			return
		end
		star = star % #stars + 1
		local s = stars[star]
		s.t, s.life, s.v, s.wide = 0, seconds, v, wide
	end

	local function away(b: Block)
		b.on = false
		if b.gui then
			b.gui.Enabled = false
			return
		end
		table.insert(parts, b.p)
		table.insert(cfs, space * AWAY)
	end
	function B.Step(dt: number, eye: Vector3?)
		table.clear(parts)
		table.clear(cfs)
		for _, b in all do
			if not b.on then
				continue
			end
			b.age += dt
			if b.age < 0 then
				continue
			end
			local u = b.age / b.life
			if u >= 1 then
				away(b)
				continue
			end
			local g = b.grow
			local k = if u < g then b.a + (b.b - b.a) * (1 - (1 - u / g) ^ 3) else b.b + (b.c - b.b) * ((u - g) / (1 - g)) ^ 2
			if not b.still then
				local vel = b.vel * math.exp(-b.drag * dt) - Vector3.new(0, b.fall * dt, 0)
				local v = b.v + vel * dt
				local floor = b.floor
				if floor then
					local low = floor + 0.42 * k * b.size.Y
					if v.Y < low then
						v = Vector3.new(v.X, low, v.Z)
						if vel.Y < -9 then -- up again, slower each time
							vel, b.spin = Vector3.new(0.62 * vel.X, -0.34 * vel.Y, 0.62 * vel.Z), 0.7 * b.spin
						else -- it rolls out
							local flat = Vector3.new(vel.X, 0, vel.Z) * math.exp(-2.4 * dt)
							vel, b.spin = flat, flat.Magnitude / math.max(low - floor, 0.5)
							if flat.Magnitude > 0.5 then
								b.axis = Vector3.new(flat.Z, 0, -flat.X).Unit
							elseif b.fall > 0 then
								b.still = true
							end
						end
					end
				end
				b.v, b.vel = v, vel
				if b.spin ~= 0 then
					b.turn = CFrame.fromAxisAngle(b.axis, b.spin * dt) * b.turn
				end
			end
			local t = b.tone
			local glow = if t.hot then t.glow or 1 else 0
			local g2, im = b.gui, b.im
			if g2 and im then
				if u >= g then
					k = b.b * (1 + 0.3 * (u - g) / (1 - g))
				end
				local step = math.floor(u * 32)
				if step ~= b.hue then
					b.hue = step
					local lit = u < glow
					im.ImageColor3 = if lit then shown(along(t.hot :: { Color3 }, u / glow)):Lerp(Color3.new(1, 1, 1), 0.18) else along((t.cold or t.hot) :: { Color3 }, (u - glow) / math.max(1 - glow, 1e-3)):Lerp(Color3.new(1, 1, 1), 0.2)
					if b.book then
						leaf(im, math.min(step // 2, 15))
					end
				end
				if b.book then
					im.Rotation = b.tilt * (1 + 0.7 * u)
				end
				hang(b.p, g2, im, b.v, b.fill * k, (if b.book then 0.72 else 1 - u) * (1 - (t.thin or 0)) * math.min(8 * (1 - u), 1), b.near, eye)
				continue
			end
			if eye and not b.near then -- nothing cut open by the lens
				k *= math.clamp(((b.v - eye).Magnitude - 0.55 * k * b.size.X) / 9, 0, 1)
			end
			if k < 0.02 then
				table.insert(parts, b.p)
				table.insert(cfs, space * AWAY)
				continue
			end
			if math.abs(k - b.k) > 0.04 * b.k then
				b.k = k
				b.p.Size = b.size * k
			end
			local hue = math.floor(u * 28)
			if hue ~= b.hue then
				b.hue = hue
				local lit = u < glow
				if lit ~= b.lit then
					b.lit = lit
					b.p.Material = if lit then NEON else PLAIN
				end
				b.p.Color = if lit then along(t.hot :: { Color3 }, u / glow) else along((t.cold or t.hot) :: { Color3 }, (u - glow) / math.max(1 - glow, 1e-3))
			end
			table.insert(parts, b.p)
			table.insert(cfs, space * CFrame.new(b.v) * b.turn)
		end
		for _, w in wisps do
			if w.on then
				hang(w.p, w.g, w.im, w.v, w.wide, w.alpha, false, eye)
			end
		end
		for _, s in stars do
			if s.t < s.life then
				s.t += dt
				local u = s.t / s.life
				if u >= 1 or not eye then
					s.p.CFrame = space * AWAY
				else
					local k = s.wide / s.size.X * (if u < 0.25 then 0.5 + 0.5 * u / 0.25 else 1 - ((u - 0.25) / 0.75) ^ 2)
					s.p.Size = s.size * math.max(k, 0.02)
					s.p.CFrame = space * CFrame.lookAt(s.v, eye) * CFrame.Angles(0, 0, 0.5 * u)
				end
			end
		end
		if #parts > 0 then
			workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end
	function B.Cut(everything: boolean?)
		for _, b in all do
			if b.on and (everything or not b.still) then
				b.on = false
				if b.gui then
					b.gui.Enabled = false
				else
					b.p.CFrame = space * AWAY
				end
			end
		end
		for _, s in stars do
			s.t = s.life
			s.p.CFrame = space * AWAY
		end
	end
	function B.Destroy()
		folder:Destroy()
	end
	folder.Parent = workspace
	return B
end

return M
