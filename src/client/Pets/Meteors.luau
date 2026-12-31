--!strict
-- Meteors (owner, 2026-12-22: "The asteroids / explosions look better but there is room for improvement", and before that "Remake the
-- asteroid falling animation during the pet cutscene to be of higher quality"): what burns and what blows up in the fall film.
-- A burning body wears a mantle of flames that leaps in steps, and leaves puffs behind it that slow down in the air, go from
-- white over yellow and orange to thin smoke, swell and drift apart: the tail is made by the flight itself. A blow on the ground has its
-- layers one after the other: a body of light, a ball of fire that turns to smoke, a ring of light and then of dust that rolls over
-- the ground, clods that fall back, bounce and lie, sparks, a column of smoke that stands for seconds, cracks that glow and cool.
-- The player burns gold, the pets' clouds violet. A soft light stands behind each of them and falls on what is near, sparks stream off it.
-- The pieces are tools/art/film_props.py's, the flying ones Pets/BlockFx's; nothing is drawn without them.
--   New(space, n, calm, B) -> T       n = how many burn beside the player, B = a BlockFx
--   T.Rocks                           how many rocks there are
--   T.Body(i, v, dir, size, k?)       body i (0 = the player) has its middle at v and flies along dir; its mantle is 5 * size studs
--                                     wide and begins behind it; k = how strong it burns, 0..1
--   T.Rock(j, v, dir, size)           rock j, 8 * size studs
--   T.Hit(v, size, ground)            something strikes the ground at v: 1 = one of the clouds;  ground = the colours of its top and of the soil under it
--   T.Crash(v, ground)                the player's own: every layer, the column and the cracks
--   T.Glowing(k)                      how much light the crash gives now (0..1), for the lamps
--   T.Cut()                           a new shot: every tail starts anew;  T.Off(only?) bodies, rocks and (without `only`) cracks away
--   T.Step(dt)                        once a frame, by the film's own clock;  T.Destroy()
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CutsceneArt = require((script.Parent :: Instance):WaitForChild("CutsceneArt", 10) :: ModuleScript) :: any
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local BlockFx = require((script.Parent :: Instance):WaitForChild("BlockFx", 10) :: ModuleScript) :: any

local M = {}

local RGB = Color3.fromRGB
local AWAY = CFrame.new(0, 4000, 4000) -- as BlockFx
local NEON, PLAIN = Enum.Material.Neon, Enum.Material.SmoothPlastic
local ROCKS = 7
local FLICKER = 0.08 -- block fire moves in steps
local SMOKES = 7 -- seconds the crash goes on smoking
local rnd = function(n: number): number -- a repeatable random 0..1
	local x = math.sin(n * 127.1 + 311.7) * 43758.5453
	return x - math.floor(x)
end
local function G(r: number, g: number, b: number): Color3
	return BlockFx.Glow(RGB(r, g, b))
end
-- fire from its heart to its end; its smoke is dark plum, never grey
local HOT = { G(255, 252, 232), G(255, 236, 140), G(255, 188, 56), G(250, 118, 34), G(196, 56, 34) }
local FIRE = { hot = HOT, cold = { RGB(120, 72, 84), RGB(92, 76, 108), RGB(112, 102, 136) }, glow = 0.46 }
local TAIL = { hot = { HOT[2], HOT[3], HOT[4], HOT[5] }, cold = { RGB(124, 74, 82), RGB(98, 82, 114), RGB(128, 116, 150) }, glow = 0.4 }
local SMOKE = { cold = { RGB(150, 122, 146), RGB(140, 128, 166), RGB(168, 160, 194) }, thin = 0.35 }
local SPARK = { hot = { HOT[1], HOT[2], HOT[3], HOT[4] }, glow = 1 }
local LIGHT = { hot = { HOT[1], HOT[1], HOT[2] }, glow = 1 }
-- one family of fire: its colours, what flies off it, what it leaves behind, the soft light round it and its sparks
type Family = { hot: { Color3 }, fire: any, tail: any, spark: any, light: any, soft: { Color3 } }
local GOLD: Family = { hot = HOT, fire = FIRE, tail = TAIL, spark = SPARK, light = LIGHT, soft = { RGB(255, 226, 150), RGB(255, 140, 40) } }
local HEX = { G(255, 244, 255), G(244, 202, 255), G(210, 134, 255), G(160, 80, 248), G(98, 48, 190) }
local VIOLET: Family = {
	hot = HEX, fire = { hot = HEX, cold = { RGB(104, 78, 162), RGB(82, 72, 132), RGB(116, 104, 160) }, glow = 0.46 },
	tail = { hot = { HEX[2], HEX[3], HEX[4], HEX[5] }, cold = { RGB(112, 82, 172), RGB(88, 76, 140), RGB(122, 110, 166) }, glow = 0.4 },
	spark = { hot = { HEX[1], HEX[2], HEX[3], HEX[4] }, glow = 1 }, light = { hot = { HEX[1], HEX[1], HEX[2] }, glow = 1 }, soft = { RGB(236, 196, 255), RGB(160, 84, 255) },
}
-- the mantle: how far behind, how far aside, how wide, which colour of HOT (studs for a body of size 1)
local MANTLE = { { 1.6, 0, 5.2, 1 }, { 4.2, 1.5, 4.7, 2 }, { 4.8, -1.6, 4.3, 3 }, { 8, 0.5, 3.8, 4 } }

-- where each crack of the model LandCrack lies: middle x, z, length, angle; tools/art/landing_set.py prints them
local CRACKS = { { 35.1, -1.7, 16.3, -0.11 }, { 29.9, 12.9, 12.0, 0.31 }, { 23.2, 25.1, 16.8, 0.76 }, { -13.9, 30.9, 17.2, 1.97 }, { -25.4, 20.6, 13.1, 2.38 }, { -32.7, 11.0, 15.5, 2.71 },
	{ -32.1, -7.2, 12.2, -3.05 }, { -26.9, -19.3, 13.7, -2.57 }, { -13.4, -28.4, 12.3, -2.11 }, { 1.2, -34.1, 18.2, -1.60 }, { 19.3, -24.7, 11.3, -0.92 }, { 31.1, -15.7, 16.5, -0.51 } }

M.FIRE, M.SPARK, M.VIOLET = FIRE, SPARK, VIOLET

type Fire = { puffs: { any }, on: boolean, v: Vector3, last: Vector3?, dir: Vector3, size: number, k: number, owed: number, rate: number, shell: { any }, of: Family,
	host: Part?, glow: BillboardGui?, sparks: ParticleEmitter?, lamp: PointLight? }

function M.New(space: CFrame, n: number, calm: boolean, B: any): any
	local folder = Instance.new("Folder")
	folder.Name = "Meteors"
	local T: any = { Rocks = ROCKS }
	local dice = Random.new(17)
	local function piece(name: string, neon: boolean): any?
		local src, off = CutsceneArt.FilmCloud(name)
		if not src then
			return nil
		end
		local p = src:Clone()
		p.CFrame = space * AWAY
		if neon then
			p.Material = NEON
		end
		p.Parent = folder
		return { p = p, w = src.Size.X, size = src.Size, off = off }
	end
	local function fire(count: number, rate: number, of: Family): Fire
		local f: Fire = { puffs = {}, on = false, v = Vector3.zero, last = nil, dir = -Vector3.yAxis, size = 1, k = 1, owed = 0, rate = if calm then 0.5 * rate else rate, shell = {}, of = of, host = nil, glow = nil, sparks = nil, lamp = nil }
		for i = 1, count do
			table.insert(f.puffs, B.Wisp())
		end
		return f
	end
	local bodies: { [number]: Fire } = {}
	for i = 0, n do
		local f = fire(3, if i == 0 then 20 else 14, if i == 0 then GOLD else VIOLET)
		local host = Instance.new("Part")
		host.Anchored, host.CanCollide, host.CanTouch, host.CanQuery, host.CastShadow = true, false, false, false, false
		host.Name, host.Size, host.Transparency, host.CFrame, host.Parent = "Heart" .. i, Vector3.new(3, 1, 3), 1, space * AWAY, folder
		local g = Instance.new("BillboardGui")
		g.LightInfluence, g.Enabled, g.Adornee, g.Size = 0, false, host, UDim2.fromScale(1, 1)
		local im = Instance.new("ImageLabel")
		im.BackgroundTransparency, im.Size, im.Image, im.ImageColor3, im.ImageTransparency, im.Parent = 1, UDim2.fromScale(1, 1), UITheme.asset("vfx_glow") or "", f.of.soft[2], 0.6, g
		g.Parent = host
		local e = Instance.new("ParticleEmitter")
		e.Texture, e.Color = UITheme.asset("vfx_spark") or "", ColorSequence.new(f.of.soft[1], f.of.soft[2])
		e.LightEmission, e.LightInfluence, e.Enabled, e.Rate = 1, 0, false, if calm then 10 else 55
		e.Lifetime, e.Speed, e.SpreadAngle = NumberRange.new(0.35, 0.95), NumberRange.new(10, 46), Vector2.new(38, 38)
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.9), NumberSequenceKeypoint.new(1, 0) })
		e.EmissionDirection = Enum.NormalId.Top
		e.Parent = host
		-- its fire is the second light of these pictures (31 December); there from the start, for one switched on this far from the hub takes seconds to come
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness, l.Shadows, l.Parent = f.of.soft[2], 46, 0.02, false, host
		f.host, f.glow, f.sparks, f.lamp = host, g, e, l
		bodies[i] = f
	end
	local rocks: { Fire } = {}
	for j = 1, ROCKS do
		local f = fire(2, 6, GOLD)
		f.shell = { piece("Rock" .. (j % 2 + 1), false), piece("Magma" .. (j % 2 + 1), true) }
		rocks[j] = f
	end

	local clock = 0
	local function put(q: any, cf: CFrame, k: number)
		q.p.Size = q.size * k
		q.p.CFrame = space * cf * CFrame.new(q.off * k)
	end
	local function burn(f: Fire, seed: number, v: Vector3, dir: Vector3, size: number, k: number)
		f.on, f.v, f.dir, f.size, f.k = true, v, dir.Unit, size, k
		local up = -f.dir
		local side = up:Cross(if math.abs(up.Z) < 0.9 then Vector3.zAxis else Vector3.xAxis).Unit
		local other = up:Cross(side)
		local step = if calm then 0 else math.floor(clock / FLICKER + seed)
		for i, q in f.puffs do
			local m = MANTLE[i]
			local a, b, c = rnd(step * 3.1 + i + seed), rnd(step * 1.7 + 5 * i + seed), rnd(step * 2.3 + 9 * i)
			local out = (side * (m[2] + 1.4 * (a - 0.5)) + other * 1.6 * (b - 0.5)) * size
			q.Set(v + up * m[1] * size * (0.7 + 0.3 * k) + out, m[3] * size * (0.82 + 0.36 * c) * math.clamp(1.15 * k, 0.02, 1.1), f.of.hot[m[4]], 2 + 6 * a, 0.8 * math.clamp(2 * k, 0, 1))
		end
		local host, g, e = f.host, f.glow, f.sparks
		if host and g and e then
			host.CFrame = space * CFrame.fromMatrix(v, side, up)
			g.Size, g.StudsOffset = UDim2.fromScale(22 * size * k, 22 * size * k), Vector3.new(0, 0, -4 * size) -- behind its blocks, never over them
			g.Enabled, e.Enabled = k > 0.05, k > 0.05
			if f.lamp then
				f.lamp.Brightness = 0.02 + 2.6 * k * math.min(size / 1.5, 1) ^ 3 * (0.85 + 0.15 * math.sin(23 * clock + 9 * seed)) -- (it flickers; an ember lights next to nothing)
			end
		end
	end
	function T.Body(i: number, v: Vector3, dir: Vector3, size: number, k: number?)
		local f = bodies[i]
		if f then
			burn(f, i * 1.3, v, dir, size, k or 1)
		end
	end
	function T.Rock(j: number, v: Vector3, dir: Vector3, size: number)
		local f = rocks[j]
		if not f then
			return
		end
		burn(f, j * 2.7, v - dir.Unit * 2.2 * size, dir, 1.25 * size, 1)
		for _, q in f.shell do
			put(q, CFrame.new(v) * CFrame.Angles(clock * 2.6 + j, clock * 1.9, j), size)
		end
	end

	-- the blows -------------------------------------------------------------------------------------------------------------------------
	-- the cracks: a dark edge, light in the depth, broken plates beside them, and the light they throw on the floor (tools/art/landing_set.py)
	local cracks = BlockFx.Piece("LandCrack")
	local vein: BasePart? = cracks and cracks.GlowVein.p
	for _, q in cracks or {} do
		q.p.CFrame, q.p.Parent = space * AWAY, folder
	end
	local glows: { { p: BasePart, gui: SurfaceGui, im: ImageLabel, at: CFrame } } = {}
	for _, c in if cracks then CRACKS else {} do
		local p, g, im = Instance.new("Part"), Instance.new("SurfaceGui"), Instance.new("ImageLabel")
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Name, p.Size, p.Transparency, p.CFrame = "CrackLight", Vector3.new(1.7 * c[3], 0.05, 13), 1, space * AWAY
		g.Face, g.SizingMode, g.CanvasSize, g.LightInfluence, g.Brightness, g.Enabled = Enum.NormalId.Top, Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(96, 96), 0, 2, false
		im.BackgroundTransparency, im.Size, im.Image, im.Parent = 1, UDim2.fromScale(1, 1), UITheme.asset("vfx_glow") or "", g
		g.Parent, p.Parent = p, folder
		table.insert(glows, { p = p, gui = g, im = im, at = CFrame.new(c[1], 0.06, c[2]) * CFrame.Angles(0, -c[4], 0) })
	end
	local crackT, crackV, smokeAt = -1, Vector3.zero, 0
	local COOL = { Color3.new(1, 1, 1), RGB(255, 240, 220), RGB(255, 206, 176), RGB(150, 92, 78), RGB(66, 36, 38), RGB(26, 16, 20) } -- laid over the vein's own colours; from orange to dark: a flat red stripe is no ember
	local lightT, lightK = 99, 0
	local function around(i: number, count: number, jitter: number): Vector3 -- a direction along the ground
		local a = 2 * math.pi * (i + jitter * (dice:NextNumber() - 0.5)) / count
		return Vector3.new(math.cos(a), 0, math.sin(a))
	end
	local function blow(v: Vector3, s: number, ground: { Color3 }, full: boolean, of: Family)
		local floor = v.Y
		local few = if calm then 0.5 else 1
		local soil = ground[2]:Lerp(ground[1], 0.2)
		local DUST = { cold = { soil:Lerp(RGB(255, 214, 150), 0.35), soil, soil:Lerp(RGB(170, 160, 180), 0.4) }, thin = 0.4 }
		lightT, lightK = 0, if full then 1 else math.max(lightK, 0.6)
		-- a body of light, and rays of it
		B.Add("Core", { v = v + Vector3.new(0, 4 * s, 0), size = { 3 * s, 11 * s, 1 }, grow = 0.45, life = 0.2, tone = of.light, spin = 1 })
		B.Star(v + Vector3.new(0, 5 * s, 0), 34 * s, if full then 0.34 else 0.28, floor)
		-- the ball of fire: its heart first, then lumps that break out of it on every side
		for i = 1, math.ceil((if full then 24 else 8) * few) do
			local up = dice:NextNumber(0.05, 1)
			local d = around(i, if full then 24 else 8, 2) * math.sqrt(1 - up * up) + Vector3.new(0, up, 0)
			local wide = dice:NextNumber(5, 7.6) * s
			B.Add("Boom", { v = v + d * 3 * s + Vector3.new(0, 2 * s, 0), vel = d * dice:NextNumber(26, 52) * s, drag = 2.6, fall = -9 * s, spin = dice:NextNumber(0.1, 0.5), wait = 0.03 + (if full then 0.2 else 0.08) * rnd(i + 3) * (1 - 0.5 * up),
				size = { 0.24 * wide, 0.5 * wide * (if full then 1.25 else 1), 0.05 }, grow = 0.34, life = dice:NextNumber(0.85, 1.35) * (if full then 1.25 else 0.85), tone = if full and i % 5 == 0 then VIOLET.fire else of.fire, near = full and i % 6 == 0 }) -- in his own crash the violet of the three burns too
		end
		-- a ring of light over the ground, the dust behind it
		for i = 1, math.ceil((if full then 26 else 12) * few) do
			B.Add("Bit", { v = v + around(i, if full then 26 else 12, 0) * 5 * s + Vector3.new(0, 1.2, 0), vel = around(i, if full then 26 else 12, 0) * 150 * math.sqrt(s), drag = 3.2, floor = floor, size = { 0.8 * s, 1 * s, 0.1 }, grow = 0.4, life = 0.42, tone = of.spark, spin = 0.5 })
		end
		for i = 1, math.ceil((if full then 20 else 9) * few) do
			local d = around(i, if full then 20 else 9, 0.7)
			B.Add("Lump", { v = v + d * 7 * s + Vector3.new(0, 1.5 * s, 0), vel = d * dice:NextNumber(52, 74) * math.sqrt(s) + Vector3.new(0, 7, 0), drag = 1.9, fall = 8, floor = floor, wait = 0.05, size = { 1.2 * s, dice:NextNumber(2.7, 4) * s, 0.05 }, grow = 0.4,
				life = dice:NextNumber(1, 1.5) * (if full then 1.35 else 1), tone = DUST, spin = 0.6, axis = Vector3.new(d.Z, 0, -d.X), near = full })
		end
		-- the ground itself: clods up in an arc, back down, rolling, there to stay
		for i = 1, math.ceil((if full then 20 else 2) * few) do
			local d = around(i, if full then 20 else 2, 0.8)
			B.Add("Clod", { v = v + d * 4 * s + Vector3.new(0, 2, 0), vel = d * dice:NextNumber(20, 34) * math.sqrt(s) + Vector3.new(0, dice:NextNumber(34, 62) * math.sqrt(s), 0), fall = 62, floor = floor, size = { 0.5, dice:NextNumber(0.5, 1.15), 0.4 }, grow = 0.05,
				life = 9, tone = { cold = { ground[1 + i % 2] } }, spin = dice:NextNumber(0.5, 1.4), wait = 0.04 })
		end
		for i = 1, math.ceil((if full then 34 else 9) * few) do
			local d = around(i, 7, 1) * dice:NextNumber(0.3, 1) + Vector3.new(0, dice:NextNumber(0.5, 1.4), 0)
			B.Add("Bit", { v = v + Vector3.new(0, 4 * s, 0), vel = d * dice:NextNumber(46, 92) * math.sqrt(s), drag = 0.7, fall = 74, floor = floor, size = { 1.5, 1.2, 0.15 }, grow = 0.1, life = dice:NextNumber(0.7, 1.7), tone = of.spark, spin = 1, wait = 0.04 * rnd(i) })
		end
		if full then
			crackT, crackV, smokeAt = 0, v, 0.3
			if vein and cracks then
				vein.Material, cracks.TintChips.p.Color = NEON, ground[1]
			end
		end
	end
	function T.Hit(v: Vector3, size: number, ground: { Color3 })
		blow(v, size, ground, false, VIOLET)
	end
	function T.Crash(v: Vector3, ground: { Color3 })
		blow(v, 2.3, ground, true, GOLD)
	end
	function T.Glowing(): number
		return lightK * math.exp(-2.2 * lightT)
	end

	local function out(f: Fire)
		if f.on then
			f.on, f.last = false, nil
			for _, q in f.puffs do
				q.Hide()
			end
			for _, q in f.shell do
				q.p.CFrame = space * AWAY
			end
			if f.glow and f.sparks then
				f.glow.Enabled, f.sparks.Enabled = false, false
				if f.lamp then
					f.lamp.Brightness = 0.02
				end
			end
		end
	end
	function T.Off(only: boolean?)
		for i = 0, n do
			out(bodies[i])
		end
		for _, f in rocks do
			out(f)
		end
		if only then
			return
		end
		for _, q in cracks or {} do
			q.p.CFrame = space * AWAY
		end
		for _, q in glows do
			q.gui.Enabled = false
		end
		crackT, lightK = -1, 0
	end
	function T.Cut()
		for i = 0, n do
			bodies[i].last = nil
		end
		for _, f in rocks do
			f.last = nil
		end
	end
	-- what a body leaves behind: blocks with most of its speed that the air stops
	local function trail(f: Fire, dt: number)
		local last = f.last
		f.last = f.v
		if not last or dt <= 0 or (f.v - last).Magnitude > 60 * f.size + 40 then
			f.owed = 0
			return
		end
		local vel = (f.v - last) / dt
		f.owed += f.rate * dt * math.clamp(vel.Magnitude / 120, 0.3, 1.2) * math.clamp(2 * f.k, 0, 1)
		local s = f.size
		while f.owed >= 1 do
			f.owed -= 1
			local at = f.v:Lerp(last, dice:NextNumber()) - f.dir * 6 * s + Vector3.new(dice:NextNumber(-1, 1), dice:NextNumber(-1, 1), dice:NextNumber(-1, 1)) * 1.5 * s
			B.Add("Lump", { v = at, vel = vel * 0.55 + Vector3.new(dice:NextNumber(-1, 1), dice:NextNumber(-1, 1), dice:NextNumber(-1, 1)) * 7 * s, drag = 3.4, fall = -9, spin = dice:NextNumber(0.2, 0.7),
				size = { 1.7 * s, dice:NextNumber(3, 4.3) * s, 0.1 }, grow = 0.36, life = dice:NextNumber(0.75, 1.15), tone = f.of.tail })
			if dice:NextNumber() < 0.55 then -- crumbs of it that go on burning by themselves
				B.Add("Bit", { v = at, vel = vel * 0.8 + Vector3.new(dice:NextNumber(-1, 1), dice:NextNumber(-1, 1), dice:NextNumber(-1, 1)) * 26, drag = 1.5, fall = 20, size = { 1.3 * s, 1 * s, 0.1 }, grow = 0.1, life = dice:NextNumber(0.4, 0.8), tone = f.of.spark, spin = 1 })
			end
		end
	end
	function T.Step(dt: number)
		clock += dt
		lightT += dt
		for i = 0, n do
			if bodies[i].on then
				trail(bodies[i], dt)
			end
		end
		for _, f in rocks do
			if f.on then
				trail(f, dt)
			end
		end
		if crackT >= 0 then
			crackT += dt
			while smokeAt < crackT and crackT < SMOKES do -- the column: out of the hole behind the clouds, thinner and slower as the fire dies
				local w = 1 - smokeAt / SMOKES
				local d = around(dice:NextInteger(1, 5), 5, 1)
				smokeAt += (if calm then 0.3 else 0.13) + 0.12 * (1 - w)
				B.Add("Boom", { v = crackV + d * dice:NextNumber(0, 5) + Vector3.new(4, 1, -8 * (1 - w) - 3), vel = d * 4 + Vector3.new(6, dice:NextNumber(16, 24) + 30 * w, -9), drag = 0.6, spin = dice:NextNumber(0.05, 0.16),
					size = { 1 + 1.4 * w, dice:NextNumber(2.4, 3.4) + 5.6 * w, 0.05 }, grow = 0.55, life = dice:NextNumber(2.3, 3), tone = if w > 0.75 then { hot = { HOT[4], HOT[5] }, cold = SMOKE.cold, glow = 0.16 } else SMOKE })
			end
			local k = 1 - (1 - math.min(crackT / 0.22, 1)) ^ 3
			local cold = math.clamp(crackT / 2.5, 0, 1) -- dark before he picks: a red streak behind the eggs was all one saw of them
			local wide = Vector3.new(k, 1, k)
			for _, q in cracks or {} do
				q.p.Size = q.size * wide
				q.p.CFrame = space * CFrame.new(crackV + Vector3.new(0, 0.12, 0) + q.off * wide)
			end
			if vein and cold < 1 then
				local x = cold ^ 3 * (#COOL - 1) -- it stays hot for a while, then goes out
				local i = math.min(math.floor(x), #COOL - 2)
				vein.Color = COOL[i + 1]:Lerp(COOL[i + 2], x - i)
			elseif vein and vein.Material == NEON then
				vein.Material, vein.Color = PLAIN, RGB(120, 60, 60)
			end
			local throb = if calm then 1 else 1 + 0.1 * math.sin(5 * crackT)
			for _, q in glows do
				q.gui.Enabled = cold < 1
				q.p.CFrame = space * CFrame.new(crackV) * CFrame.new(q.at.Position * wide) * q.at.Rotation
				q.im.ImageColor3 = RGB(255, 138, 40):Lerp(RGB(214, 48, 30), cold)
				q.im.ImageTransparency = 1 - 0.85 * k * throb * (1 - cold ^ 3)
			end
		end
	end
	function T.Destroy()
		folder:Destroy()
	end
	folder.Parent = workspace
	return T
end

return M
