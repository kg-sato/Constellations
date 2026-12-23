--!nocheck
-- SkyTreeWings (owner, 2026-12-21, on the v5 tree: "I meant it more as if the skill tree upgrades also upgraded the
-- background wings, not that each upgrade became a feather"): the one big pair of wings behind the Sky Tree, the thing
-- every upgrade builds up. They follow the number of levels bought and carry no numbers, gems or prices.
--   Every buy: they grow (START to FULL, shares of the panel's width), get brighter, and the next look climbs in from the
--   shoulders: first its down and its arm, then feather after feather outward; the long outer ones wait for the evolution.
--   Every 1/7 of all the levels (STEPS; 49 levels: every seventh buy) they evolve into the next of eight LOOKS. A look is
--   its own silhouette (how many feathers, how they fan, how long and wide), its own art and its own moving air.
-- LOOKS and the maths are the one source for the art too: tools/art/wing_looks.py reads them through the Luau command line.
-- Units are the tree's (SkyTreeLayout), y down, the heart at (0, 0). Only the current look's sheet and the next one's are
-- ever loaded.
local Wings = {}

local V = Vector2.new
local rgb = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)

local START, FULL = 0.6, 1.08 -- the pair's width as a share of the panel's: with no level bought, with every one
Wings.STEPS = { 0, 1 / 7, 2 / 7, 3 / 7, 4 / 7, 5 / 7, 6 / 7, 1 } -- a look starts at this share of all the levels

-- a look's sheet (tree_wings_1 .. 8, 1024 px): { left, top, width, height }. A feather lies along +x, its root at the cell's
-- left end (ROOT px in), half way down.
Wings.Cells = { long = { 0, 0, 1000, 236 }, short = { 0, 240, 720, 236 }, bit = { 726, 242, 142, 142 }, bit2 = { 876, 242, 142, 142 }, halo = { 726, 390, 294, 86 }, down = { 0, 480, 512, 512 }, arm = { 512, 480, 512, 512 } }
Wings.ROOT = 20
-- the right wing's arm bone from the shoulder to the wrist, and the square of the wing that `down` and `arm` cover
Wings.ARM = { V(1, -0.2), V(0.1, -3.9), V(1.7, -7), V(5.6, -8.4) }
Wings.SQUARE = { X = -1.6, Y = -11.4, Size = 13.6 }

-- N feathers from the outermost (1) in to the shoulder; A: their angles (degrees, 90 up, 0 outward), L: their lengths, Q: how
-- far along the arm they root, all spread evenly over the fan; Wide: how much wider than painted; Gap: how far they float
-- off the arm; Short: every second one's length; Px: the long and the short feather's painted length; Split: the share
-- of the fan that has the long ones; Air: the bits that move round it
Wings.LOOKS = {
	{ -- the fledgling: a few short round plumes, half folded, all down
		Name = "fledgling", N = 7, A = { 34, 8, -20, -48, -84 }, L = { 6.2, 7, 6.4, 5.4, 3.8 }, Q = { 1, 0.1 }, Px = { 440, 330 }, Split = 0.5,
		Aura = rgb(255, 250, 232), Air = { Move = "fall", N = 8, Size = 0.9 },
	},
	{ -- white feathers on a gold arm
		Name = "white", N = 13, A = { 48, 27, 4, -24, -56, -88 }, L = { 11.4, 12.4, 11.4, 9.4, 7, 4.4 }, Q = { 1, 0.06 }, Px = { 960, 680 }, Split = 0.62,
		Aura = rgb(255, 255, 255), Air = { Move = "fall", N = 8, Size = 0.9 },
	},
	{ -- prism: long thin blades swept up, one hue each
		Name = "prism", N = 11, A = { 55, 42, 25, 4, -24, -58 }, L = { 13.6, 13.4, 11.8, 9.6, 7.2, 4.6 }, Q = { 1, 0.08 }, Px = { 960, 680 }, Split = 0.6, Rainbow = true,
		Aura = rgb(255, 214, 244), Air = { Move = "twinkle", N = 10, Size = 1 },
	},
	{ -- thunder: jagged blades, long and short in turn
		Name = "thunder", N = 9, A = { 50, 30, 8, -18, -50, -86 }, L = { 13, 12.4, 11.2, 9.6, 7.4, 5 }, Q = { 1, 0.08 }, Px = { 960, 680 }, Split = 0.6, Short = 0.78, Wide = 1.1,
		Aura = rgb(120, 214, 255), Air = { Move = "spark", N = 8, Size = 1.5 },
	},
	{ -- magma: flames that curl upward
		Name = "magma", N = 10, A = { 48, 29, 6, -20, -50, -84 }, L = { 12.4, 12.2, 10.8, 9, 6.8, 4.6 }, Q = { 1, 0.06 }, Px = { 900, 640 }, Split = 0.6, Short = 0.9, Wide = 1.15,
		Aura = rgb(255, 150, 60), Air = { Move = "rise", N = 12, Size = 0.7 },
	},
	{ -- crystal: loose shards in an even fan, clear of the arm
		Name = "crystal", N = 9, A = { 52, 31, 8, -18, -50, -86 }, L = { 9.8, 10.4, 9.6, 8.2, 6.4, 4.6 }, Q = { 1, 0.08 }, Px = { 780, 600 }, Split = 0.6, Gap = 1.7, Wide = 1.05,
		Aura = rgb(206, 228, 255), Air = { Move = "twinkle", N = 10, Size = 1.1 },
	},
	{ -- galaxy: a broad cloak of night
		Name = "galaxy", N = 9, A = { 42, 22, 0, -26, -56, -90 }, L = { 12.6, 13.2, 12.4, 11, 9.2, 7.2 }, Q = { 1, 0.05 }, Px = { 700, 560 }, Split = 0.62, Wide = 1.02,
		Aura = rgb(196, 120, 255), Air = { Move = "inside", N = 14, Size = 0.9 },
	},
	{ -- the Olympian: white and gold, a second pair under the first
		Name = "olympian", N = 13, A = { 46, 27, 5, -20, -50, -82 }, L = { 12.8, 13.4, 12.2, 10.2, 7.8, 5 }, Q = { 1, 0.06 }, Px = { 960, 680 }, Split = 0.62, Wide = 1.08,
		Second = { N = 8, A = { 46, 24, -2, -30 }, L = { 11.4, 11.6, 10, 7.4 }, Q = { 1, 0.1 }, Turn = -62, Size = 0.78 },
		Aura = rgb(255, 224, 130), Air = { Move = "rise", N = 14, Size = 0.6 },
	},
}

for i, look in Wings.LOOKS do
	look.Sheet = i -- its picture: tree_wings_<i>
end

local function along(t, q) -- the list t read at q (0 first, 1 last)
	local x = math.clamp(q, 0, 1) * (#t - 1)
	local i = math.min(math.floor(x), #t - 2)
	return t[i + 1] + (t[i + 2] - t[i + 1]) * (x - i)
end
local function bone(q) -- the arm at q (0 the shoulder, 1 the wrist)
	local a, B = 1 - q, Wings.ARM
	return B[1] * (a * a * a) + B[2] * (3 * a * a * q) + B[3] * (3 * a * q * q) + B[4] * (q * q * q)
end

-- the look at a share of all the levels, and how far the next one has climbed in (0 .. 1)
function Wings.LookAt(share)
	local n = 1
	for i, s in Wings.STEPS do
		if share >= s - 1e-6 then
			n = i
		end
	end
	local a, b = Wings.STEPS[n], Wings.STEPS[n + 1]
	return n, if b then (share - a) / (b - a) else 0
end
-- how many pieces of look n the next look has taken at that climb: its down (1), its arm (2), then feather after feather
-- from the shoulder outward, up to CLIMB of the fan
local CLIMB = 0.62
function Wings.Taken(n, climb)
	local all = 2 + math.floor(CLIMB * Wings.LOOKS[n].N)
	return if Wings.LOOKS[n + 1] then math.min(all, math.ceil(all * climb / 0.857 - 1e-3)) else 0
end

-- how far out the open wing reaches, sideways, in its own units
local reach = {}
function Wings.Reach(look)
	if not reach[look] then
		local x = 0
		for i = 1, look.N do
			local q = (i - 1) / (look.N - 1)
			x = math.max(x, bone(along(look.Q, q)).X + math.cos(math.rad(along(look.A, q))) * ((look.Gap or 0) + along(look.L, q)))
		end
		reach[look] = x
	end
	return reach[look]
end
-- the wings' size at a share of all the levels, for a panel `half` units wide to each side
function Wings.Size(look, share, half)
	return half * (START + (FULL - START) * share) / Wings.Reach(look)
end

-- where the right wing's pieces are. o: Size, Open (0 folded up into a bud over the heart .. 1 spread; over 1 = thrown open), Beat (a
-- function of how far out a piece is, 0 the shoulder .. 1 the outermost feather: degrees it is lifted), Art (piece -> the look whose
-- art it shows; the look itself by default). Writes { X, Y, Turn (degrees, clockwise), W, H, Out, Art, Cell } into `out`:
-- out.arm, out.down, out[1 .. N], and out.arm2, out.down2, out[N + 1 ..] for a second pair. Returns the feathers' count.
-- (Runs every frame: plain numbers, the same tables again and again.)
local CELL = Wings.Cells
local FOLD = 0.8 -- the folded wing's size
local fans = {} -- a fan -> its feathers' places, worked out once
local function fan(look, g)
	if not fans[g] then
		fans[g] = {}
		for i = 1, g.N do
			local q = (i - 1) / (g.N - 1)
			local b = bone(along(g.Q, q)) - Wings.ARM[1]
			fans[g][i] = { Out = 1 - q, X = b.X, Y = b.Y, A = along(g.A, q), L = along(g.L, q) * (if i % 2 == 0 then look.Short or 1 else 1), Cell = if q <= look.Split then "long" else "short" }
		end
	end
	return fans[g]
end
local function part(out, key, x, y, turn, w, h, q, art, cell)
	local p = out[key]
	if not p then
		p = {}
		out[key] = p
	end
	p.X, p.Y, p.Turn, p.W, p.H, p.Out, p.Art, p.Cell = x, y, turn, w, h, q, art, cell
end
local function pair(look, g, turn, scale, first, o, out)
	local open, beat, sx, sy = o.Open or 1, o.Beat, Wings.ARM[1].X, Wings.ARM[1].Y
	local lift = turn + beat(0) + (26 - turn) * (1 - open)
	local small = o.Size * scale * (FOLD + (1 - FOLD) * math.min(open, 1.1))
	-- the arm and its down: one square each, turned about the shoulder
	local sq = Wings.SQUARE
	local mx, my = sq.X + sq.Size / 2 - sx, sq.Y + sq.Size / 2 - sy
	for i = 1, 2 do
		local a = if i == 1 then lift else lift + beat(0.25) - beat(0)
		local c, s = math.cos(math.rad(a)), math.sin(math.rad(a))
		local k = if i == 1 then "arm" else "down"
		part(out, if first == 0 then k elseif i == 1 then "arm2" else "down2", sx + (mx * c + my * s) * small, sy + (my * c - mx * s) * small, -a, sq.Size * small, sq.Size * small, 0, first == 0 and o.Art and o.Art[k] or look, k)
	end
	local cl, sl = math.cos(math.rad(lift)), math.sin(math.rad(lift))
	for i, f in fan(look, g) do
		local late = 0.25 * f.Out -- the outer feathers open last
		local e = math.clamp((open - late) / (1 - late), 0, 1.25)
		local up = 84 + 13 * (1 - f.Out) -- where a folded feather points
		local a = up + (f.A + turn - up) * e + beat(f.Out)
		local dx, dy = math.cos(math.rad(a)), -math.sin(math.rad(a))
		local gap = (look.Gap or 0) * math.min(e, 1)
		local x, y = f.X * cl + f.Y * sl + dx * gap, f.Y * cl - f.X * sl + dy * gap
		local art = first == 0 and o.Art and o.Art[i] or look
		local cell = CELL[f.Cell]
		local px = f.L * small / art.Px[if f.Cell == "long" then 1 else 2] -- units a sheet px
		local w = cell[3] * px
		local mid = w / 2 - Wings.ROOT * px
		part(out, first + i, sx + x * small + dx * mid, sy + y * small + dy * mid, -a, w, cell[4] * px * (art.Wide or 1), f.Out, art, f.Cell)
	end
	return first + g.N
end
function Wings.Pose(look, o, out)
	local n = pair(look, look, 0, 1, 0, o, out)
	local g = look.Second
	return if g then pair(look, g, g.Turn, g.Size, n, o, out) else n
end

---------------------------------------------------------------------------------------------------------- the wings on screen
-- one picture's cell { left, top, width, height }, mirrored for the left wing
function Wings.Aim(img, rect, mirror)
	img.ImageRectOffset = V(if mirror then rect[1] + rect[3] else rect[1], rect[2])
	img.ImageRectSize = V(if mirror then -rect[3] else rect[3], rect[4])
end

local function smooth(x)
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function thrown(x) -- 0 to 1, a good way past it and back
	x = math.clamp(x, 0, 1) - 1
	return 1 + 3.2 * x ^ 3 + 2.2 * x ^ 2
end
local function keys(t, T, A) -- a smooth line through the points (T, A)
	if t <= T[1] or t >= T[#T] then
		return if t <= T[1] then A[1] else A[#A]
	end
	local i = 1
	while T[i + 1] < t do
		i += 1
	end
	return A[i] + (A[i + 1] - A[i]) * smooth((t - T[i]) / (T[i + 1] - T[i]))
end
local HARD_T, HARD_A = { 0, 0.13, 0.34, 0.62, 1 }, { 0, 9, -13, 4, 0 } -- one hard beat: up, down, up a little (degrees)

local REST = { 0.26, 0.12 } -- how far the wings stand back behind the tree (their layer's transparency): at 0 levels, at all
local DIM = { 0.92, 0.98 } -- and how bright they are
local FOLDED, HOT, BURST, DONE = 0.5, 0.9, 1.4, 2.5 -- the evolution's beats (s): folded, white hot, (silence) thrown open, over
local BITS = 18

-- the wings behind the tree. o: Layer (a CanvasGroup over the viewport), Frame (in it, laid over the tree's canvas), At(x, y) and
-- Sz(w, h) (tree units to Scale), Half (half the panel in units), Image(name), Glow (the soft round light's picture),
-- Dusk(alpha) (the sky darkens), Rays(units, seconds, color), Shake(), Sfx(key, opts), Calm(). Returns Set (stand at a share of the levels), To (a buy:
-- grow, or evolve when it reaches the next look), Fold and Unfold (the window's opening), Finish (at once: everything stands
-- where it ends), Step (every frame), Busy, About (for QA).
function Wings.Rig(o)
	local rig = {}
	local F = o.Frame
	local look, share, size, open = 1, 0, 1, 1
	local show = nil -- what plays: { Kind = "open" | "grow" | "evolve", T = its seconds, N = its beats done, Share, Look, Color, From }
	local clock, hard, idle, shiver = 0, -9, 1, 0 -- hard: when the last hard beat began
	local front, sweepAt = nil, 2 -- where the running light is (0 the shoulder .. 1 the outermost feather); the next idle sweep
	local arts, recs, out = {}, {}, {}
	local rng = Random.new()

	local function image(name, z)
		local l = Instance.new("ImageLabel")
		l.Name, l.AnchorPoint, l.BackgroundTransparency, l.ZIndex, l.Image = name, V(0.5, 0.5), 1, z, o.Glow
		l:SetAttribute("Bleed", true)
		l.Parent = F
		return l
	end
	local function light(g, x, y, w, h, alpha)
		g.Visible = alpha > 0.01
		if g.Visible then
			g.Position, g.Size, g.ImageTransparency = o.At(x, y), o.Sz(w, h), 1 - alpha
		end
	end
	local function glow(name, z)
		local g = image(name, z)
		g.Visible = false
		return g
	end
	local aura, gleam, flare, heat = glow("Aura", 1), { [-1] = glow("GleamL", 46), [1] = glow("GleamR", 46) }, glow("Flare", 48), glow("Heat", 49)
	local halo = nil

	local function beat(q) -- how far a piece is lifted: the slow idle beat and a hard one, later the further out it is
		return idle * 2.4 * math.sin(clock * 1.75 - 1.2 * q) + keys(clock - hard - 0.1 * q, HARD_T, HARD_A) + shiver * math.sin(clock * 53 + q * 9)
	end
	local pose = { Size = 1, Open = 1, Beat = beat, Art = arts }

	-- a piece: a label on each side
	local function paint(key, z)
		local p, r = out[key], recs[key]
		if not r then
			r = { [-1] = image("Wing" .. key, z), [1] = image("Wing" .. key, z), Pop = 0 }
			recs[key] = r
		end
		if r.Art ~= p.Art or r.Cell ~= p.Cell then
			r.Art, r.Cell, r.B = p.Art, p.Cell, nil
			for s = -1, 1, 2 do
				r[s].Image = o.Image("tree_wings_" .. p.Art.Sheet) or ""
				Wings.Aim(r[s], CELL[p.Cell], s < 0)
			end
		end
		r.Seen = clock
		local pop = math.max(0, 1 - (clock - r.Pop) / 0.35)
		local w = p.W * (1 + 0.2 * pop * pop)
		local lit = if front then math.exp(-((p.Out - front) / 0.16) ^ 2) else 0
		local dim = DIM[1] + (DIM[2] - DIM[1]) * share
		local b = dim + (1 - dim) * math.max(lit, pop)
		local rainbow = p.Art.Rainbow and type(key) == "number"
		local new = r.B == nil or math.abs(b - r.B) > 0.01 or rainbow
		if new then
			r.B = b
		end
		local color = if not new then nil elseif rainbow then Color3.fromHSV((0.8 + 0.7954 * (1 - p.Out) + 0.02 * math.sin(clock * 0.9 + 4 * p.Out)) % 1, 0.38 * (1 - 0.6 * lit), b) else Color3.new(b, b, b)
		for s = -1, 1, 2 do
			local l = r[s]
			l.Position, l.Rotation, l.Visible = o.At(p.X * s, p.Y), p.Turn * s, true
			if r.W ~= w then
				l.Size = o.Sz(w, p.H * w / p.W)
			end
			if color then
				l.ImageColor3 = color
			end
		end
		r.W = w
	end
	local function draw()
		local L = Wings.LOOKS[look]
		pose.Size, pose.Open = size, open
		local n = Wings.Pose(L, pose, out)
		for i = 1, n do
			paint(i, if i <= L.N then 40 - i else 20 - (i - L.N))
		end
		paint("down", 41)
		paint("arm", 42)
		if L.Second then
			paint("down2", 21)
			paint("arm2", 22)
			if not halo then
				halo = image("Halo", 44)
				halo.Image = o.Image("tree_wings_" .. L.Sheet) or ""
				Wings.Aim(halo, CELL.halo, false)
			end
			local k = math.clamp(open, 0, 1.2) * size * 10
			halo.Size, halo.Position, halo.Rotation = o.Sz(k, k * CELL.halo[4] / CELL.halo[3]), o.At(0, (-11.6 + 0.25 * math.sin(clock * 1.3)) * size), 1.5 * math.sin(clock * 0.8)
		end
		if halo then
			halo.Visible = L.Second ~= nil and open > 0.3
		end
		for key, r in recs do -- pieces this look does not have
			if r.Seen ~= clock and r[1].Visible then
				r[1].Visible, r[-1].Visible = false, false
			end
		end
	end

	-- the bits in the air round the wings (a look's Air): each starts somewhere on a feather
	local bits = {}
	local function place(b) -- a point on feather b.Key, b.U along it (it moves with the feather)
		local p = out[b.Key]
		if p then
			local r = (b.U - 0.5) * p.W
			b.X, b.Y = (p.X + math.cos(math.rad(p.Turn)) * r) * b.Side, p.Y + math.sin(math.rad(p.Turn)) * r
		end
	end
	local function start(b, i)
		local L = Wings.LOOKS[look]
		local move = L.Air.Move
		b.Key, b.U, b.Side, b.T, b.Move = rng:NextInteger(1, L.N), rng:NextNumber(0.25, 0.82), if i % 2 == 0 then 1 else -1, 0, move
		b.Size, b.Spin, b.Turn, b.Phase = L.Air.Size * rng:NextNumber(0.7, 1.25), 0, 0, rng:NextNumber(0, 6)
		b.VX, b.VY, b.Life, b.Thin = 0, 0, rng:NextNumber(1.3, 2.2), 1
		if move == "fall" then
			b.VX, b.VY, b.Life, b.Spin, b.Turn = rng:NextNumber(-0.4, 0.4), rng:NextNumber(0.8, 1.4), rng:NextNumber(3, 4.6), rng:NextNumber(-50, 50), rng:NextNumber(0, 360)
		elseif move == "rise" then
			b.VX, b.VY, b.Life, b.Spin = rng:NextNumber(-0.5, 0.5), -rng:NextNumber(1.4, 2.4), rng:NextNumber(1.8, 3), rng:NextNumber(-30, 30)
		elseif move == "spark" then
			b.Life, b.Turn, b.Wait = rng:NextNumber(0.16, 0.3), rng:NextNumber(0, 360), rng:NextNumber(0.1, 1.4)
		elseif move == "inside" then
			b.Life = rng:NextNumber(1.8, 3.2)
		end
		b.L.Image, b.L.ImageColor3 = o.Image("tree_wings_" .. L.Sheet) or "", WHITE
		Wings.Aim(b.L, CELL[if i % 3 == 0 then "bit2" else "bit"], false)
		place(b)
	end
	local function blow(old) -- the evolution's burst: they fly out from the heart, two of three as the old wings' feathers
		for i, b in bits do
			start(b, i)
			local a, v = (i + rng:NextNumber()) / BITS * 2 * math.pi, rng:NextNumber(16, 34)
			b.Move, b.X, b.Y, b.VX, b.VY = "blow", 0, -5, math.cos(a) * v * 1.35, math.sin(a) * v - 4
			b.Life, b.Size, b.Spin, b.Wait = rng:NextNumber(1, 1.7), rng:NextNumber(1.4, 2.4), rng:NextNumber(-240, 240), nil
			if i % 3 > 0 then
				local c = CELL[if i % 2 == 0 then "long" else "short"]
				b.L.Image = o.Image("tree_wings_" .. old.Sheet) or ""
				b.L.ImageColor3 = if old.Rainbow then Color3.fromHSV(i / BITS, 0.38, 1) else WHITE
				Wings.Aim(b.L, c, false)
				b.Size, b.Thin, b.Turn = rng:NextNumber(3.6, 6), c[4] / c[3], math.deg(a)
			end
		end
	end
	local function air(dt)
		local n = Wings.LOOKS[look].Air.N
		for i, b in bits do
			if b.Wait then
				b.Wait -= dt
				if b.Wait <= 0 then
					b.Wait = nil
				end
			elseif b.T then
				b.T += dt / b.Life
				if b.T >= 1 then
					b.T, b.L.Visible = nil, false
				end
			elseif i <= n and open > 0.9 and not (show and show.Kind == "evolve") and rng:NextNumber() < 1.4 * dt then -- one by one
				start(b, i)
			end
			if b.T and not b.Wait then
				local k = b.T
				local s, seen = b.Size, math.min(k / 0.18, (1 - k) / 0.35, 1)
				if b.Move == "twinkle" or b.Move == "inside" then
					if b.Move == "inside" then
						b.U += dt * 0.04
					end
					place(b)
					s *= math.sin(k * math.pi)
				elseif b.Move == "spark" then
					seen = if math.sin(clock * 61 + b.Phase) > -0.3 then 1 else 0.2
				else
					if b.Move == "blow" then
						b.VX, b.VY = b.VX * math.exp(-2.6 * dt), b.VY * math.exp(-2.6 * dt) + 5 * dt
					elseif b.Move == "rise" then
						s *= 1 - 0.55 * k
					end
					b.X += (b.VX + 0.5 * math.sin(clock * 1.9 + b.Phase)) * dt
					b.Y += b.VY * dt
				end
				b.Turn += b.Spin * dt
				local l = b.L
				l.Visible = true
				l.Position, l.Size, l.Rotation, l.ImageTransparency = o.At(b.X, b.Y), o.Sz(s, s * b.Thin), b.Turn, 1 - math.clamp(seen, 0, 1)
			end
		end
	end

	local waiting = image("Next", 0) -- only the look on show and the next one are ever loaded (asked for with a label: an id fails)
	waiting.Visible = false
	local function fetch(n)
		waiting.Image = o.Image("tree_wings_" .. math.min(n + 1, #Wings.LOOKS)) or ""
		task.spawn(function()
			pcall(function()
				game:GetService("ContentProvider"):PreloadAsync({ waiting })
			end)
		end)
	end
	local function takes(key, n, taken) -- whether the next look has taken that piece of look n
		if key == "down" or key == "arm" then
			return taken >= (if key == "down" then 1 else 2)
		end
		return Wings.LOOKS[n].N - key + 3 <= taken
	end
	local function dress(at_) -- the next look's art on every piece it has taken at the show's share, as far out as at_
		local n, climb = Wings.LookAt(share)
		local nxt, taken = Wings.LOOKS[n + 1], Wings.Taken(n, climb)
		for i = -1, Wings.LOOKS[n].N do
			local key = if i == -1 then "down" elseif i == 0 then "arm" else i
			local q = if i < 1 then 0 else out[i] and out[i].Out or 1
			local art = if takes(key, n, taken) then nxt else nil
			if q <= at_ and arts[key] ~= art then
				arts[key] = art
				if show and recs[key] then
					recs[key].Pop = clock
				end
			end
		end
	end
	local function rest()
		return REST[1] + (REST[2] - REST[1]) * share
	end
	local function tint()
		local L = Wings.LOOKS[look]
		aura.ImageColor3 = L.Aura
		light(aura, 0, -6, 40, 32, 0.15 + 0.45 * share)
	end

	function rig.Set(s)
		share, show, front = s, nil, nil
		look = Wings.LookAt(s)
		table.clear(arts)
		dress(1)
		size, open, idle, shiver, hard = Wings.Size(Wings.LOOKS[look], s, o.Half), 1, if o.Calm() then 0 else 1, 0, -9
		o.Layer.GroupTransparency = rest()
		for _, g in { flare, heat, gleam[1], gleam[-1] } do
			g.Visible = false
		end
		o.Dusk(0)
		tint()
		draw()
		fetch(look)
	end
	function rig.Finish()
		if show then
			rig.Set(show.Share)
		end
	end
	local function settle() -- a show has played out: its light, its beat and the layer run out by themselves
		show, open, idle, shiver = nil, 1, 1, 0
		flare.Visible, heat.Visible = false, false
		o.Dusk(0)
		size = Wings.Size(Wings.LOOKS[look], share, o.Half)
		dress(1)
		tint()
		fetch(look)
	end
	function rig.To(s, color)
		local n = Wings.LookAt(s)
		if show and show.Kind == "evolve" and show.Look == n then
			show.Share = s -- it opens as far as the buys have got by then
			return
		end
		if show and show.Kind ~= "grow" then -- (a buy on top of the last one's goes on from where the wings are)
			rig.Finish()
		end
		if o.Calm() or n < look then
			rig.Set(s)
			return
		end
		if show and n == look and show.T < 0.35 then -- buys in quick succession: one beat for all of them
			show.Share, show.From, show.Color, share = s, size, color or WHITE, s
			return
		end
		show = { Kind = if n > look then "evolve" else "grow", T = 0, N = 0, Share = s, Look = n, Color = color or WHITE, From = size }
		if n > look then
			fetch(n)
		end
	end
	function rig.Fold()
		open = 0
		draw()
	end
	function rig.Unfold()
		show = { Kind = "open", T = 0, N = 0, Share = share, Look = look, Color = WHITE, From = size }
	end
	function rig.Busy()
		return show ~= nil
	end
	function rig.About()
		local n = 0
		for _, r in recs do
			n += if r[1].Visible then 2 else 0
		end
		return string.format("look %d %s, share %.3f, taken %d, size %.2f, pieces %d", look, Wings.LOOKS[look].Name, share, Wings.Taken(Wings.LookAt(share)), size, n)
	end

	local function play(dt)
		local S = show
		S.T += dt
		local T = S.T
		if S.Kind == "open" then
			open = thrown(T / 0.7)
			if T >= 0.7 then
				show, open = nil, 1
			end
		elseif S.Kind == "grow" then
			-- the light runs out along both wings, the next look's art catching on as it passes; then they beat once and grow
			if S.N == 0 then
				S.N, share = 1, S.Share
				hard = clock + 0.08
				o.Sfx("WingFlapBig", { Volume = 0.45 })
			end
			front = -0.15 + 1.5 * T / 0.5
			dress(front)
			size = S.From + (Wings.Size(Wings.LOOKS[look], S.Share, o.Half) - S.From) * thrown((T - 0.2) / 0.5)
			if T >= 0.75 then
				settle()
			end
		else
			-- they fold round the heart, grow white hot, everything holds its breath, then they burst open as the next look
			if S.N == 0 then
				S.N = 1
				o.Sfx("ClothRush", { Volume = 0.6 })
				o.Sfx("SparkleRise", { Volume = 0.35, Pitch = 1.1 })
			end
			if T < BURST then
				open = if T < 0.09 then 1 + 0.06 * smooth(T / 0.09) else 1.06 * (1 - smooth((T - 0.09) / (FOLDED - 0.09)))
				idle = 1 - smooth(T / FOLDED)
				shiver = if T < HOT then 1.6 * smooth((T - FOLDED + 0.15) / 0.3) else 0
				local hot = smooth((T - 0.3) / (HOT - 0.3))
				local fall = smooth((T - HOT) / (BURST - HOT)) -- it draws in on itself
				flare.ImageColor3 = Wings.LOOKS[S.Look].Aura
				light(flare, 0, -7, 24 * hot - 8 * fall, 34 * hot - 12 * fall, hot)
				light(heat, 0, -6.5, 13 * hot - 4 * fall, 26 * hot - 9 * fall, hot)
				o.Dusk(0.62 * smooth((T - 0.1) / 0.6))
				if S.N == 1 and T >= HOT then
					S.N = 2
					o.Sfx("Hush", { For = BURST - HOT, To = 0.04 })
				end
				if T >= HOT then
					for _, b in bits do -- nothing moves
						b.T, b.L.Visible = nil, false
					end
				end
			else
				if S.N < 3 then
					S.N = 3
					local old = Wings.LOOKS[look]
					look, share, shiver = S.Look, S.Share, 0
					table.clear(arts)
					dress(1)
					tint()
					hard = clock + 0.42
					blow(old)
					o.Rays(52, 1.6, Wings.LOOKS[look].Aura:Lerp(WHITE, 0.6))
					o.Shake()
					o.Sfx("WingUnfurl", { Volume = 0.8 })
					o.Sfx("HitMagic", { Volume = 0.6 })
					o.Sfx("ChoirHit", { Volume = 0.45 })
				end
				local t = T - BURST
				open, idle = thrown(t / 0.55), smooth((t - 0.5) / 0.5)
				size = Wings.Size(Wings.LOOKS[look], S.Share, o.Half)
				local out_ = 1 - (1 - math.min(t / 0.5, 1)) ^ 3
				light(flare, 0, -6, 16 + 60 * out_, 22 + 40 * out_, 1 - smooth(t / 0.8))
				light(heat, 0, -6, 26 + 30 * out_, 26 + 20 * out_, 1 - smooth(t / 0.55))
				o.Dusk(0.62 * (1 - smooth(t / 0.7)))
				front = if t > 0.45 then -0.15 + 1.5 * (t - 0.45) / 0.6 else nil
				if T >= DONE then
					settle()
				end
			end
		end
	end

	-- every frame (not under Reduced Motion: the wings hold still)
	function rig.Step(dt)
		if o.Calm() then
			return
		end
		dt = math.min(dt, 0.1)
		clock += dt
		if show then
			play(dt)
		end
		if not show then
			if front and front > 1.35 then
				front, sweepAt = nil, clock + rng:NextNumber(3.5, 5)
			elseif front then
				front += dt * 0.95
			elseif clock > sweepAt then
				front = -0.2
			end
		end
		draw()
		-- the light itself: it runs from the shoulder over the middle of the fan to the outermost feather
		local N = Wings.LOOKS[look].N
		local on = front ~= nil and front > -0.1 and front < 1.1
		if on then
			local x = N - math.clamp(front, 0, 1) * (N - 1)
			local a, b = out[math.floor(x)], out[math.ceil(x)]
			local k = x - math.floor(x)
			local alpha = (if show then 0.85 else 0.35) * smooth((front + 0.1) / 0.2) * smooth((1.1 - front) / 0.2)
			for s = -1, 1, 2 do
				gleam[s].ImageColor3 = if show then show.Color else WHITE
				local d = if show then 11 else 8
				light(gleam[s], (a.X + (b.X - a.X) * k) * s, a.Y + (b.Y - a.Y) * k, d, d, alpha)
			end
		elseif gleam[1].Visible then
			gleam[1].Visible, gleam[-1].Visible = false, false
		end
		local goal = if show and show.Kind ~= "open" then 0 else rest()
		o.Layer.GroupTransparency += (goal - o.Layer.GroupTransparency) * (1 - math.exp(-9 * dt))
		air(dt)
	end

	for i = 1, if o.Calm() then 0 else BITS do
		bits[i] = { L = image("Bit" .. i, 45) }
		bits[i].L.Visible = false
	end
	return rig
end

return Wings
