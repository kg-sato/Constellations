--!strict
-- Shine (2026-12-29; owner, of the lightning string a player pulls on: "make small details like the string i just called out higher quality"): the
-- light of the films in one place, so that no flat one-colour strip has to stand for it any more. All of it is drawn by Beams and one Billboard: cheap,
-- always turned to the lens, soft at its edges. Points are WORLD points; everything made hangs under `parent` and goes with it.
--
--   Shine.Bolt(parent, a, b, o) -> bolt      a stroke of lightning from a to b: white-hot, a soft glow in its colour round it, forks that get thinner
--       o: Color (electric blue), Width (1.6: the breadth of its picture in studs; the line itself is about a tenth of it), Forks (2), Bow (studs it swings out
--          to the side, 0), Glow (1: how strong its halo is)
--       bolt.Show(k)          0 dark .. 1 as bright as it gets. Dark = switched off: it never stands there as see-through tape
--       bolt.Strike(seconds)  flares up, flickers once or twice and is dark again after that long
--       bolt.At(a, b)  bolt.Color(c)  bolt.Again() (another shape)  bolt.Destroy()
--   Shine.Halo(part, o) -> halo               a soft light round a thing that glows. o: Color, Size (studs, 4), Alpha (0.6), Offset (Vector3), Star (true: a four-point
--                                             star over it). halo.Show(k)  halo.Color(c)  halo.Size(studs)  halo.Destroy()
--   Shine.Shaft(parent, a, b, o) -> shaft     a ray of light, brightest at a, fading out towards b and at both sides. o: Color, Width (2), Spread (1.8: how much
--                                             broader it is at b), Alpha (0.7). shaft.Show(k)  shaft.At(a, b)  shaft.Color(c)  shaft.Destroy()
--   Shine.Ribbon(parent, points, o) -> ribbon a ribbon of light through two or more points in a smooth bow: a bright core, a glow, sparkles that run along it.
--                                             o: Color, Width (1), Speed (1). ribbon.Through(points)  ribbon.Show(k)  ribbon.Color(c)  ribbon.Destroy()
local FXKit = require((script.Parent :: Instance):WaitForChild("FXKit") :: ModuleScript) :: any

local Shine = {}
local WHITE = Color3.new(1, 1, 1)
local ELECTRIC = Color3.fromRGB(96, 176, 255)
local V = Vector3.new
local rng = Random.new()

local function holder(parent: Instance, name: string, at: Vector3): Part
	local p = Instance.new("Part")
	p.Name, p.Size, p.Transparency, p.Position = name, V(0.2, 0.2, 0.2), 1, at
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Parent = parent
	return p
end
local function spot(p: Part): Attachment
	local a = Instance.new("Attachment")
	a.Parent = p
	return a
end
local function beam(p: Part, a: Attachment, b: Attachment, texture: string?, width: number, segments: number): Beam
	local x = Instance.new("Beam")
	x.Texture = texture or ""
	x.TextureMode, x.TextureLength = Enum.TextureMode.Stretch, 1
	x.LightEmission, x.LightInfluence, x.FaceCamera, x.Segments = 1, 0, true, segments
	x.Width0, x.Width1 = width, width
	x.Attachment0, x.Attachment1 = a, b
	x.Parent = p
	return x
end
-- a and b set, and the way the line leaves the one and comes into the other (a Beam goes along an attachment's X)
local function lay(x: Beam, a: Vector3, b: Vector3, out: Vector3, into: Vector3)
	local function along(at: Attachment?, p: Vector3, d: Vector3)
		if at then
			at.WorldCFrame = CFrame.lookAlong(p, d, if math.abs(d.Unit.Y) > 0.98 then V(1, 0, 0) else V(0, 1, 0)) * CFrame.Angles(0, math.pi / 2, 0)
		end
	end
	if out.Magnitude < 1e-3 or into.Magnitude < 1e-3 then
		return
	end
	along(x.Attachment0, a, out)
	along(x.Attachment1, b, into)
	x.CurveSize0, x.CurveSize1 = out.Magnitude, into.Magnitude
end
local function fade(k: number, from: number, to: number?): NumberSequence -- from, to = how see-through it is at its two ends when it is fully there
	return NumberSequence.new(1 - k * (1 - from), 1 - k * (1 - (to or from)))
end
local function across(d: Vector3): (Vector3, Vector3)
	local s = d:Cross(if math.abs(d.Unit.Y) > 0.9 then V(1, 0, 0) else V(0, 1, 0)).Unit
	return s, d:Cross(s).Unit
end

function Shine.Bolt(parent: Instance, a: Vector3, b: Vector3, o: any?): any
	local opts = o or {}
	local color: Color3, width: number, bow: number, glowK: number = opts.Color or ELECTRIC, opts.Width or 1.6, opts.Bow or 0, opts.Glow or 1
	local p = holder(parent, "Bolt", a)
	local long = FXKit.tex("vfx_bolt_long")
	local glow = beam(p, spot(p), spot(p), FXKit.T.glow, width * 2.6, 4)
	local core = beam(p, spot(p), spot(p), long, width, 8)
	local arc = beam(p, spot(p), spot(p), long, width * 0.6, 8)
	local forks: { { X: Beam, U: number, Way: Vector3 } } = {}
	for i = 1, opts.Forks or 2 do
		local x = beam(p, spot(p), spot(p), long, width * 0.62, 4)
		x.Width1 = width * 0.2
		forks[i] = { X = x, U = 0, Way = V(0, 1, 0) }
	end
	local shown, token = -1, 0
	local self: any = {}
	function self.At(from: Vector3, to: Vector3)
		a, b = from, to
		local d = b - a
		if d.Magnitude < 0.05 then
			return
		end
		local s, u = across(d)
		local swing = s * bow
		lay(glow, a, b, d / 3 + swing, d / 3 - swing)
		lay(core, a, b, d / 3 + swing, d / 3 - swing)
		lay(arc, a, b, d / 3 + swing + (s * rng:NextNumber(-1, 1) + u * rng:NextNumber(-1, 1)) * width * 0.7, d / 3 - swing + (s * rng:NextNumber(-1, 1) + u * rng:NextNumber(-1, 1)) * width * 0.7)
		for _, f in forks do
			local from2 = a + d * f.U + swing * 3 * f.U * (1 - f.U)
			local way = (d.Unit * f.Way.X + s * f.Way.Y + u * f.Way.Z) * d.Magnitude
			lay(f.X, from2, from2 + way, way / 3 + d.Unit * way.Magnitude * 0.12, way / 3 - d.Unit * way.Magnitude * 0.1)
		end
	end
	function self.Again()
		core.TextureSpeed, arc.TextureSpeed = rng:NextNumber(1.2, 2.4), -rng:NextNumber(1.6, 3)
		for i, f in forks do
			f.U = (i - 0.5 + rng:NextNumber(-0.35, 0.35)) / math.max(#forks, 1) * 0.8 + 0.1
			local turn = rng:NextNumber(0, 2 * math.pi)
			f.Way = V(rng:NextNumber(0.16, 0.26), rng:NextNumber(0.1, 0.2) * math.cos(turn), rng:NextNumber(0.1, 0.2) * math.sin(turn))
		end
		self.At(a, b)
	end
	function self.Color(c: Color3)
		color = c
		glow.Color, core.Color, arc.Color = ColorSequence.new(c), ColorSequence.new(WHITE:Lerp(c, 0.12)), ColorSequence.new(WHITE:Lerp(c, 0.55))
		for _, f in forks do
			f.X.Color = ColorSequence.new(WHITE:Lerp(c, 0.3), c)
		end
	end
	function self.Show(k: number)
		k = math.clamp(k, 0, 1)
		if math.abs(k - shown) < 0.01 then
			return
		end
		shown = k
		for _, x in p:GetChildren() do
			if x:IsA("Beam") then
				x.Enabled = k > 0.02
			end
		end
		glow.Transparency = fade(k, 1 - 0.55 * math.min(glowK, 1.7))
		core.Transparency, arc.Transparency = fade(math.min(1, 1.4 * k), 0), fade(k, 0.2)
		for _, f in forks do
			f.X.Transparency = fade(k, 0.05, 0.5)
		end
	end
	function self.Strike(seconds: number)
		token += 1
		local mine, from = token, os.clock()
		task.spawn(function()
			local again = 0
			while p.Parent and token == mine do
				local t = (os.clock() - from) / seconds
				if t >= 1 then
					self.Show(0)
					break
				end
				if t > again then
					again += 0.3
					self.Again()
				end
				self.Show(if t % 0.3 > 0.22 then 0.35 * (1 - t) else 1 - t * t)
				task.wait()
			end
		end)
	end
	function self.Destroy()
		token += 1
		p:Destroy()
	end
	self.Color(color)
	self.Again()
	self.Show(0)
	return self
end

function Shine.Halo(part: Instance, o: any?): any
	local opts = o or {}
	local g = Instance.new("BillboardGui")
	g.Name, g.LightInfluence, g.Brightness, g.AlwaysOnTop = "Halo", 0, 1.5, false
	local size: number, alpha: number = opts.Size or 4, opts.Alpha or 0.6
	g.Size = UDim2.fromScale(size, size)
	g.StudsOffsetWorldSpace = opts.Offset or Vector3.zero
	local list: { ImageLabel } = {}
	for i, tex in { FXKit.T.glow, if opts.Star then FXKit.T.star4 else nil } do
		local im = Instance.new("ImageLabel")
		im.BackgroundTransparency, im.Image, im.Size, im.AnchorPoint, im.Position = 1, tex or "", UDim2.fromScale(if i == 1 then 1 else 0.8, if i == 1 then 1 else 0.8), Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
		im.ZIndex, im.Parent = i, g
		list[i] = im
	end
	g.Adornee = if part:IsA("PVInstance") or part:IsA("Attachment") then part :: any else nil
	g.Parent = part
	local self: any = {}
	function self.Show(k: number)
		g.Enabled = k > 0.01
		for i, im in list do
			im.ImageTransparency = 1 - math.clamp(k, 0, 1) * (if i == 1 then alpha else 1)
		end
	end
	function self.Color(c: Color3)
		list[1].ImageColor3 = c
		if list[2] then
			list[2].ImageColor3 = WHITE:Lerp(c, 0.2)
		end
	end
	function self.Size(studs: number)
		g.Size = UDim2.fromScale(studs, studs)
	end
	function self.Destroy()
		g:Destroy()
	end
	self.Color(opts.Color or WHITE)
	self.Show(1)
	return self
end

function Shine.Shaft(parent: Instance, a: Vector3, b: Vector3, o: any?): any
	local opts = o or {}
	local width: number, alpha: number = opts.Width or 2, opts.Alpha or 0.7
	local p = holder(parent, "Shaft", a)
	local soft = beam(p, spot(p), spot(p), FXKit.T.beamSoft, width * 1.5, 1) -- (vfx_beam_soft is painted the other way: hard sides on a beam)
	local rays = beam(p, spot(p), spot(p), FXKit.tex("vfx_godray"), width * 0.9, 1)
	soft.TextureSpeed, rays.TextureSpeed = 0.1, 0
	soft.Width1, rays.Width1 = 1.5 * width * (opts.Spread or 1.8), width * (opts.Spread or 1.8)
	local self: any = {}
	function self.At(from: Vector3, to: Vector3)
		local d = to - from
		lay(soft, from, to, d / 3, d / 3)
		lay(rays, from, to, d / 3, d / 3)
	end
	function self.Show(k: number)
		k = math.clamp(k, 0, 1) * alpha
		soft.Enabled, rays.Enabled = k > 0.01, k > 0.01
		local function out(top: number): NumberSequence
			return NumberSequence.new({ NumberSequenceKeypoint.new(0, 1 - k * top), NumberSequenceKeypoint.new(0.35, 1 - k * top * 0.62), NumberSequenceKeypoint.new(1, 1) })
		end
		soft.Transparency, rays.Transparency = out(1), out(0.55)
	end
	function self.Color(c: Color3)
		soft.Color, rays.Color = ColorSequence.new(WHITE:Lerp(c, 0.45), c), ColorSequence.new(WHITE:Lerp(c, 0.25), c)
	end
	function self.Destroy()
		p:Destroy()
	end
	self.Color(opts.Color or WHITE)
	self.At(a, b)
	self.Show(1)
	return self
end

function Shine.Ribbon(parent: Instance, points: { Vector3 }, o: any?): any
	local opts = o or {}
	local width: number, speed: number = opts.Width or 1, opts.Speed or 1
	local p = holder(parent, "Ribbon", points[1])
	local rows: { { Beam } } = {}
	local self: any = {}
	local shown, color: Color3 = 1, opts.Color or WHITE
	local function dress()
		for i, row in rows do
			row[1].Color, row[2].Color, row[3].Color = ColorSequence.new(color), ColorSequence.new(WHITE:Lerp(color, 0.8)), ColorSequence.new(WHITE:Lerp(color, 0.25))
			for j, clear in { 0.35, 0, 0.1 } do -- its two loose ends fade out instead of ending in a cut
				row[j].Transparency = fade(shown, if i == 1 then 1 else clear, if i == #rows then 1 else clear)
			end
			for _, x in row do
				x.Enabled = shown > 0.01
			end
		end
	end
	function self.Through(list: { Vector3 })
		while #rows < #list - 1 do
			local row = { beam(p, spot(p), spot(p), FXKit.T.beamSoft, width * 3, 10), beam(p, spot(p), spot(p), FXKit.tex("aura_ray") or FXKit.T.beamSoft, width, 10), beam(p, spot(p), spot(p), FXKit.tex("aura_ribbon"), width * 1.3, 10) }
			row[2].TextureSpeed, row[3].TextureSpeed = 0.5 * speed, 1.1 * speed
			table.insert(rows, row)
		end
		dress()
		for i, row in rows do
			local a, b = list[math.min(i, #list)], list[math.min(i + 1, #list)]
			local before, after = list[math.max(i - 1, 1)], list[math.min(i + 2, #list)]
			for _, x in row do
				lay(x, a, b, (b - before) / (if i == 1 then 3 else 6), (after - a) / (if i + 1 >= #list then 3 else 6))
			end
		end
	end
	function self.Show(k: number)
		shown = math.clamp(k, 0, 1)
		dress()
	end
	function self.Color(c: Color3)
		color = c
		dress()
	end
	function self.Destroy()
		p:Destroy()
	end
	self.Through(points)
	return self
end

return Shine
