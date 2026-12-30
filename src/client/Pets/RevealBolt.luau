--!strict
-- RevealBolt (2026-12-29; owner: "make small details like the string i just called out higher quality"): one stroke of lightning with real bends and side
-- branches, for the storm of the pet reveals: on the cloud wall, in Epic's cyclone, on the cloud itself. (Flight/Shine.Bolt draws one long picture of a spark:
-- on a short stroke that is squeezed together and looks like a scribbled spring.) A white-hot core, a soft sheath in its colour, thinner and thinner to
-- its ends, a glow round all of it. Beams on the holder's own attachments, so it goes where its holder goes.
--   RevealBolt.New(holder, o) -> bolt    o: Links (9 bends), Forks (3 branches), Sheath (true; false = the glow alone colours it: for small ones; a number =
--                                        how many times as wide as its core it is, 7)
--     bolt.At(a, b, width, out?)   a new shape from a to b, points in the holder's space; width = its core at the root, studs; out = where the lens is
--     bolt.Show(k)                 0 dark (switched off) .. 1; as it dies it gets thinner, it never stands there as see-through tape
--     bolt.Color(c)                it goes with its holder: nothing to destroy
local FXKit = require(((script.Parent :: Instance).Parent :: Instance):WaitForChild("Flight"):WaitForChild("FXKit") :: ModuleScript) :: any

local M = {}
local V = Vector3.new
local WHITE = Color3.new(1, 1, 1)
local rng = Random.new()

function M.New(holder: BasePart, o: any?): any
	local opts = o or {}
	local links: number, forks: number = opts.Links or 9, opts.Forks or 3
	local wrap: number = if type(opts.Sheath) == "number" then opts.Sheath else 7
	local function spot(): Attachment
		local a = Instance.new("Attachment")
		a.Parent = holder
		return a
	end
	local function beam(a: Attachment, b: Attachment, texture: string?): Beam
		local x = Instance.new("Beam")
		x.Texture, x.TextureMode, x.TextureLength, x.TextureSpeed = texture or "", Enum.TextureMode.Stretch, 1, 0
		x.LightEmission, x.LightInfluence, x.FaceCamera, x.Segments = 1, 0, true, 1
		x.Attachment0, x.Attachment1, x.Enabled = a, b, false
		x.Parent = holder
		return x
	end
	local rows: { { Core: Beam, Sheath: Beam?, W0: number, W1: number } } = {}
	local function row(a: Attachment, b: Attachment)
		table.insert(rows, { Core = beam(a, b, FXKit.tex("aura_ray") or FXKit.T.beamSoft), Sheath = if opts.Sheath == false then nil else beam(a, b, FXKit.T.beamSoft), W0 = 0, W1 = 0 })
	end
	local nodes: { Attachment } = {}
	for i = 1, links + 1 do
		nodes[i] = spot()
		if i > 1 then
			row(nodes[i - 1], nodes[i])
		end
	end
	local branches: { { Attachment } } = {}
	for f = 1, forks do
		branches[f] = { spot(), spot(), spot() }
		row(branches[f][1], branches[f][2])
		row(branches[f][2], branches[f][3])
	end
	local glow, glowWide, shown = beam(nodes[1], nodes[links + 1], FXKit.T.glow), 0, 0

	local self: any = {}
	local function dress()
		local on, thin = shown > 0.02, 0.35 + 0.65 * shown
		for i, r in rows do
			r.Core.Enabled = on
			r.Core.Width0, r.Core.Width1 = 2.2 * r.W0 * thin, 2.2 * r.W1 * thin -- (the ray's bright part is about half of its picture)
			r.Core.Transparency = NumberSequence.new(1 - math.min(1, 1.6 * shown))
			local s = r.Sheath
			if s then
				s.Enabled = on
				s.Width0, s.Width1 = wrap * r.W0 * thin, wrap * r.W1 * thin
				local clear = 1 - 0.8 * shown -- it fades out at both ends of the stroke: a cut there shows as a square
				s.Transparency = NumberSequence.new(if i == 1 then 1 else clear, if i == links then 1 else clear)
			end
		end
		glow.Enabled = on
		glow.Width0, glow.Width1 = glowWide, glowWide
		glow.Transparency = NumberSequence.new(1 - 0.5 * shown)
	end
	function self.At(a: Vector3, b: Vector3, width: number, out: Vector3?)
		local d = b - a
		local long = d.Magnitude
		if long < 0.05 then
			return
		end
		local side = d:Cross(out or V(0, 0, 1))
		side = if side.Magnitude > 0.05 * long * (out or V(0, 0, 1)).Magnitude then side.Unit else d:Cross(V(0.3, 1, 0.2)).Unit
		local turn, way = rng:NextNumber(0, 6.28), if rng:NextNumber() < 0.5 then 1 else -1
		local at: { Vector3 } = {}
		for i = 1, links + 1 do
			local u, off = (i - 1) / links, 0
			if i > 1 and i <= links then
				u += rng:NextNumber(-0.3, 0.3) / links
				way = -way
				off = long * (0.45 / links * way * rng:NextNumber(0.3, 1) + 0.06 * math.sin(5 * u + turn) * math.sin(math.pi * u))
			end
			at[i] = a + d * u + side * off
			nodes[i].Position = at[i]
		end
		local function wide(i: number): number
			return width * (1 - 0.72 * (i - 1) / links)
		end
		for i = 1, links do
			rows[i].W0, rows[i].W1 = wide(i), wide(i + 1)
		end
		for f, spots in branches do
			local root = math.clamp(math.floor(1 + links * (f - 0.5 + rng:NextNumber(-0.4, 0.4)) / forks * 0.8) + 1, 2, links)
			local lean = side * (if f % 2 == 0 then 1 else -1)
			local len = long * rng:NextNumber(0.14, 0.26)
			local mid = at[root] + (d.Unit + lean * rng:NextNumber(0.6, 1.2)).Unit * len * 0.55
			spots[1].Position, spots[2].Position, spots[3].Position = at[root], mid, mid + (d.Unit + lean * rng:NextNumber(-0.1, 0.5)).Unit * len * 0.6
			local r1, r2, w = rows[links + 2 * f - 1], rows[links + 2 * f], wide(root)
			r1.W0, r1.W1, r2.W0, r2.W1 = 0.6 * w, 0.36 * w, 0.36 * w, 0.08 * w
		end
		glowWide = math.max(0.32 * long, 9 * width)
		dress()
	end
	function self.Color(c: Color3)
		local core, sheath = ColorSequence.new(WHITE:Lerp(c, 0.12)), ColorSequence.new(c)
		for _, r in rows do
			r.Core.Color = core
			if r.Sheath then
				r.Sheath.Color = sheath
			end
		end
		glow.Color = sheath
	end
	function self.Show(k: number)
		k = math.clamp(k, 0, 1)
		if k ~= shown and (math.abs(k - shown) > 0.02 or k == 0) then
			shown = k
			dress()
		end
	end
	return self
end

return M
