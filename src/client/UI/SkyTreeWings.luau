--!nocheck
-- SkyTreeWings: the painted wings that open behind the Sky Tree as the hero walks up to it (Cine/TreeFilm). There are eight LOOKS,
-- a new one for every seventh of all the levels (STEPS). A look is its own silhouette (how many feathers, how they fan, how long
-- and wide) and its own art.
-- LOOKS and the maths are the one source for the art too: tools/art/wing_looks.py reads them through the Luau command line.
-- Units are the tree's (SkyTreeLayout), y down, the heart at (0, 0).
local Wings = {}

local V = Vector2.new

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
-- of the fan that has the long ones
Wings.LOOKS = {
	{ -- the fledgling: a few short round plumes, half folded, all down
		Name = "fledgling", N = 7, A = { 34, 8, -20, -48, -84 }, L = { 6.2, 7, 6.4, 5.4, 3.8 }, Q = { 1, 0.1 }, Px = { 440, 330 }, Split = 0.5,
	},
	{ -- white feathers on a gold arm
		Name = "white", N = 13, A = { 48, 27, 4, -24, -56, -88 }, L = { 11.4, 12.4, 11.4, 9.4, 7, 4.4 }, Q = { 1, 0.06 }, Px = { 960, 680 }, Split = 0.62,
	},
	{ -- prism: long thin blades swept up, one hue each
		Name = "prism", N = 11, A = { 55, 42, 25, 4, -24, -58 }, L = { 13.6, 13.4, 11.8, 9.6, 7.2, 4.6 }, Q = { 1, 0.08 }, Px = { 960, 680 }, Split = 0.6, Rainbow = true,
	},
	{ -- thunder: jagged blades, long and short in turn
		Name = "thunder", N = 9, A = { 50, 30, 8, -18, -50, -86 }, L = { 13, 12.4, 11.2, 9.6, 7.4, 5 }, Q = { 1, 0.08 }, Px = { 960, 680 }, Split = 0.6, Short = 0.78, Wide = 1.1,
	},
	{ -- magma: flames that curl upward
		Name = "magma", N = 10, A = { 48, 29, 6, -20, -50, -84 }, L = { 12.4, 12.2, 10.8, 9, 6.8, 4.6 }, Q = { 1, 0.06 }, Px = { 900, 640 }, Split = 0.6, Short = 0.9, Wide = 1.15,
	},
	{ -- crystal: loose shards in an even fan, clear of the arm
		Name = "crystal", N = 9, A = { 52, 31, 8, -18, -50, -86 }, L = { 9.8, 10.4, 9.6, 8.2, 6.4, 4.6 }, Q = { 1, 0.08 }, Px = { 780, 600 }, Split = 0.6, Gap = 1.7, Wide = 1.05,
	},
	{ -- galaxy: a broad cloak of night
		Name = "galaxy", N = 9, A = { 42, 22, 0, -26, -56, -90 }, L = { 12.6, 13.2, 12.4, 11, 9.2, 7.2 }, Q = { 1, 0.05 }, Px = { 700, 560 }, Split = 0.62, Wide = 1.02,
	},
	{ -- the Olympian: white and gold, a second pair under the first
		Name = "olympian", N = 13, A = { 46, 27, 5, -20, -50, -82 }, L = { 12.8, 13.4, 12.2, 10.2, 7.8, 5 }, Q = { 1, 0.06 }, Px = { 960, 680 }, Split = 0.62, Wide = 1.08,
		Second = { N = 8, A = { 46, 24, -2, -30 }, L = { 11.4, 11.6, 10, 7.4 }, Q = { 1, 0.1 }, Turn = -62, Size = 0.78 },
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

-- the look at a share of all the levels
function Wings.LookAt(share)
	local n = 1
	for i, s in Wings.STEPS do
		if share >= s - 1e-6 then
			n = i
		end
	end
	return n
end

-- where the right wing's pieces are. o: Size, Open (0 folded up into a bud over the heart .. 1 spread; over 1 = thrown open), Beat (a
-- function of how far out a piece is, 0 the shoulder .. 1 the outermost feather: degrees it is lifted). Writes { X, Y, Turn (degrees,
-- clockwise), W, H, Out, Cell } into `out`: out.arm, out.down, out[1 .. N], and out.arm2, out.down2, out[N + 1 ..] for a second pair.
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
local function part(out, key, x, y, turn, w, h, q, cell)
	local p = out[key]
	if not p then
		p = {}
		out[key] = p
	end
	p.X, p.Y, p.Turn, p.W, p.H, p.Out, p.Cell = x, y, turn, w, h, q, cell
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
		part(out, if first == 0 then k elseif i == 1 then "arm2" else "down2", sx + (mx * c + my * s) * small, sy + (my * c - mx * s) * small, -a, sq.Size * small, sq.Size * small, 0, k)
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
		local cell = CELL[f.Cell]
		local px = f.L * small / look.Px[if f.Cell == "long" then 1 else 2] -- units a sheet px
		local w = cell[3] * px
		local mid = w / 2 - Wings.ROOT * px
		part(out, first + i, sx + x * small + dx * mid, sy + y * small + dy * mid, -a, w, cell[4] * px * (look.Wide or 1), f.Out, f.Cell)
	end
end
function Wings.Pose(look, o, out)
	pair(look, look, 0, 1, 0, o, out)
	local g = look.Second
	if g then
		pair(look, g, g.Turn, g.Size, look.N, o, out)
	end
end

-- one picture's cell { left, top, width, height }, mirrored for the left wing
function Wings.Aim(img, rect, mirror)
	img.ImageRectOffset = V(if mirror then rect[1] + rect[3] else rect[1], rect[2])
	img.ImageRectSize = V(if mirror then -rect[3] else rect[3], rect[4])
end

return Wings
