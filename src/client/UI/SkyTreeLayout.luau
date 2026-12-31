--!nocheck
-- SkyTreeLayout: where every piece of the upgrade tree sits. Numbers only, no instances: SkyTreeScreen draws them, tools/art/tree_wood.py
-- carves the tree's wood along them and tools/tree_preview.py paints the window from them without Studio.
-- Units: a small level's token is about 1 wide, y runs down, the gold heart sits at (0, 0) in the trunk.
-- v12 (owner, 2026-12-26: "The actual tree for the skill tree doesnt take enough of the UI's width and isnt good enough"): the tree has
--   two shapes, one for a wide window (a phone, a low window: 2.6 to 1) and one for a high one (a full 16:9 screen beside the card: 1.4 to 1),
--   and fills either. In each every upgrade has a bough of its own, a curve through a few points (SHAPES). It carries the upgrade's medallion,
--   then its levels, left and right of the curve in turn, spread evenly over its length; every fifth level and the last one are bigger and
--   sit in the middle. Leaves stand round every level (Crown): small from the start, big once it is bought.
-- v14 (2026-12-31, owner: "improve the skill tree and training upgrades to make more sense, be more streamline, and easy to understand"): a level
--   has only three looks: bought, still to come (a small pale bud) and the one next (a tile several times as big, Layout.Next). The levels'
--   places are the same, for the wood is carved along them.
-- More levels in a ladder only move closer together on their bough. A new ladder needs a curve in both SHAPES, and any change of a curve
-- the wood carved again (tree_wood.py). What does not fit (levels, names) is listed in Faults.
local Layout = {}

local V = Vector2.new
local U = {
	Small = 1.06, Big = 1.48, -- a level's token, a milestone's tile
	LaterSmall = 0.58, LaterBig = 0.82, -- how many times that they stand while they are still to come
	Next = 2.9, Frame = 3.55, -- the tile of the level to buy next, and the white frame round it
	Tile = 2.3, Medal = 2.05, Hub = 3.9, -- the room a medallion takes on its bough, its own size, the heart
	Off = 0.62, Beside = 1.6, -- how far a small level sits off its bough's middle; how many times the room between two that a milestone takes to its neighbours
	Gap = 0.12, -- the least room between two levels
	PillW = 3.1, PillH = 1.35, PlateH = 0.84, -- the price's bubble, a name plate
	DS = 0.1, -- a bough's points lie this far apart
}
Layout.U = U

-- a bough's curve: from inside the trunk through its medallion (P[2]) and on to its last level, then Tip more points of bare wood
local SHAPES = {
	wide = {
		Box = { -23.4, -12.6, 23.4, 5.5 },
		Income = { P = { V(-1.2, -1), V(-5.7, -4.1), V(-9.2, -7), V(-13, -9.6), V(-17.2, -9.7), V(-20.3, -7.2), V(-20.6, -3.6) } },
		Space = { Tip = 2, P = { V(-1.4, 0.9), V(-6.6, 0.6), V(-10.4, 0.9), V(-13.4, 0.2), V(-15.8, -1.2) } },
		Training = { P = { V(0, -1), V(0, -3.9), V(-0.6, -6.3), V(-4, -7.6), V(-4.6, -9.8), V(-1.4, -10.9), V(2.4, -9.6), V(6.4, -8.7), V(9.8, -10.2) } },
		Luck = { P = { V(1.2, -1), V(5.7, -4.1), V(9.6, -5.6), V(13.2, -5.3), V(16.4, -6.6), V(18.4, -9.4), V(21, -10.9) } },
		Bag = { P = { V(1.4, 0.9), V(6.6, 0.6), V(10.4, 1.1), V(14, -0.3), V(17.4, -1.6), V(20.4, -1.2) } },
	},
	tall = {
		Box = { -16.4, -16.6, 16.4, 5.9 },
		Income = { P = { V(-1.2, -1), V(-5.7, -4.1), V(-7.2, -7.3), V(-8.4, -10.6), V(-11.3, -12.8), V(-14.4, -10.6), V(-14.3, -6.8) } },
		Space = { Tip = 2, P = { V(-1.4, 0.9), V(-6.6, 0.6), V(-10.3, 0.5), V(-12.7, -0.6), V(-14.4, -2.5) } },
		Training = { P = { V(0, -1), V(0, -3.9), V(1, -6.5), V(-1.4, -8.8), V(-3.8, -11), V(-2.8, -13.9), V(0.8, -14.7), V(3.8, -12.9), V(7.3, -13.7) } },
		Luck = { P = { V(1.2, -1), V(5.7, -4.1), V(9, -5.8), V(10.9, -8.3), V(10.8, -10.7), V(12.4, -12.8), V(14.4, -14.5) } },
		Bag = { P = { V(1.4, 0.9), V(6.6, 0.6), V(10.4, 0.8), V(13, -0.9), V(14.2, -3.8) } },
	},
}

local function isBig(lvl, n)
	return lvl % 5 == 0 or lvl == n
end

-- a bough's curve (a Catmull-Rom one): its points every DS, the direction at each, and which of them its medallion and its last level sit at
local function grow(P, tip)
	local pts, dirs, at, left = { P[1] }, {}, { 1 }, 0
	for i = 1, #P - 1 do
		local a, b = P[i], P[i + 1]
		local z, c = P[i - 1] or a * 2 - b, P[i + 2] or b * 2 - a
		local last = a
		for n = 1, 200 do
			local f = n / 200
			local p = (a * 2 + (b - z) * f + (z * 2 - a * 5 + b * 4 - c) * f ^ 2 + (a * 3 - z - b * 3 + c) * f ^ 3) * 0.5
			left += (p - last).Magnitude
			last = p
			if left >= U.DS then
				left -= U.DS
				table.insert(pts, p)
			end
		end
		at[i + 1] = #pts
	end
	for i = 1, #pts do
		dirs[i] = (pts[math.min(i + 2, #pts)] - pts[math.max(i - 2, 1)]).Unit
	end
	return pts, dirs, at[2], at[#at - tip]
end

-- boxes are { X, Y, W, H }, centred
local function box(p, w, h)
	return { X = p.X, Y = p.Y, W = w, H = h or w }
end
local function meet(a, b, pad)
	return math.abs(a.X - b.X) < (a.W + b.W) / 2 + pad and math.abs(a.Y - b.Y) < (a.H + b.H) / 2 + pad
end
local function discOn(p, r, b) -- the disc of radius r at p reaches into the box b
	local dx, dy = math.max(0, math.abs(p.X - b.X) - b.W / 2), math.max(0, math.abs(p.Y - b.Y) - b.H / 2)
	return dx * dx + dy * dy < r * r
end

-- branches: { { Key, Label, Ladder = { Costs } } ... } (SkyTreeScreen's branchesOf); shape: "wide" or "tall".
-- Returns { Shape, Tiles[key], Plates[key] = box, Nodes[key][level] = { P, S, Big, I (its point of the bough), Dir, Out },
-- Boughs[key] = { P = points every DS from the heart to the tip, D = the direction at each, Head = the medallion's point },
-- Box = { x0, y0, x1, y1 }, Faults }
function Layout.Layout(branches, shape)
	local L = { Shape = shape, Tiles = {}, Plates = {}, Nodes = {}, Boughs = {}, Faults = {}, Box = SHAPES[shape].Box }
	local B = L.Box
	local function fault(s)
		table.insert(L.Faults, s)
	end
	local nodes, medals = {}, {} -- flat lists for the checks
	for _, t in branches do
		local key, n = t.Key, #t.Ladder.Costs
		local curve = SHAPES[shape][key] or error("SkyTreeLayout: no bough for " .. key)
		local pts, dirs, head, last = grow(curve.P, curve.Tip or 0)
		-- the levels' places along it: the first stands clear of the medallion, the others share what is left
		local at, s = { head + math.floor(((U.Tile + (if isBig(1, n) then U.Big else U.Small)) / 2 + 0.4) / U.DS) }, 0
		for l = 2, n do
			s += if isBig(l, n) or isBig(l - 1, n) then U.Beside else 1
			at[l] = s
		end
		local list = {}
		for l = 1, n do
			local i = if l == 1 then at[1] else math.floor(at[1] + (last - at[1]) * at[l] / s + 0.5)
			local p, dir, big = pts[i], dirs[i], isBig(l, n)
			local out = V(dir.Y, -dir.X) * (if l % 2 == 1 then 1 else -1)
			if not big then
				p += out * U.Off
			end
			list[l] = { P = p, S = if big then U.Big else U.Small, Big = big or nil, I = i, Dir = dir, Out = out, Key = key, Level = l }
			table.insert(nodes, list[l])
		end
		L.Nodes[key], L.Tiles[key] = list, pts[head]
		L.Boughs[key] = { P = pts, D = dirs, Head = head }
		table.insert(medals, { Name = "medal " .. key, P = pts[head], R = U.Tile / 2, Key = key })
	end

	-- the checks: levels, medallions and the heart clear of each other, no level on another bough
	local solids = { { Name = "heart", P = V(0, 0), R = U.Hub / 2 * 0.86 } }
	table.move(medals, 1, #medals, 2, solids)
	for i, a in solids do
		for j = i + 1, #solids do
			local b = solids[j]
			if (a.P - b.P).Magnitude < a.R + b.R + 0.1 then
				fault(a.Name .. "/" .. b.Name)
			end
		end
	end
	for i, a in nodes do
		for j = i + 1, #nodes do
			local b = nodes[j]
			if (a.P - b.P).Magnitude < (a.S + b.S) / 2 + U.Gap then
				fault(a.Key .. a.Level .. "/" .. b.Key .. b.Level)
			end
		end
		for _, s in solids do
			if (a.P - s.P).Magnitude < a.S / 2 + s.R + 0.05 then
				fault(a.Key .. a.Level .. "/" .. s.Name)
			end
		end
		for key, b in L.Boughs do
			if key ~= a.Key then
				for n = 1, #b.P, 3 do
					if (b.P[n] - a.P).Magnitude < a.S / 2 + 0.3 then
						fault(a.Key .. a.Level .. " on bough " .. key)
						break
					end
				end
			end
		end
	end

	for _, nd in nodes do
		local r = nd.S / 2
		if nd.P.X - r < B[1] + 0.4 or nd.P.X + r > B[3] - 0.4 or nd.P.Y - r < B[2] + 0.4 or nd.P.Y + r > B[4] then
			fault(nd.Key .. nd.Level .. " past the edge")
		end
	end

	-- a name plate under its medallion, else beside it, else over it
	local plates = {}
	for _, t in branches do
		local key = t.Key
		local p = L.Tiles[key]
		local side = if p.X < -0.01 then -1 else 1
		local w = math.max(2.6, 0.33 * #t.Label + 0.7)
		local out = side * (1.2 + w / 2)
		local free = nil
		for _, d in { V(0, 1.5), V(out, 0.35), V(out, -0.4), V(0, -1.42), V(-out, 0) } do
			local b = box(p + d, w, U.PlateH)
			local ok = true
			for _, nd in nodes do
				ok = ok and not discOn(nd.P, nd.S / 2 + 0.06, b)
			end
			for _, s in solids do
				ok = ok and (s.Key == key or not discOn(s.P, s.R - 0.12, b))
			end
			for _, q in plates do
				ok = ok and not meet(b, q, 0.08)
			end
			if ok then
				free = b
				break
			end
		end
		if not free then
			fault("name " .. key)
		end
		L.Plates[key] = free or box(p + V(0, 1.5), w, U.PlateH)
		table.insert(plates, L.Plates[key])
	end

	return L
end

-- Where a level stands while it is the next one, and its price beside it (v14): the tile is several levels big, so it stands as near its level's
-- own place as the medallions, their plates and the heart leave room for the tile and its price. o: Half = half the side of the tile's white
-- frame, Medal = half a medallion's side, W, H = the price's bubble, Gap = between the frame and it, Plates = the name plates are seen,
-- Keep = one more box to stay clear of, Top = how much sky the window shows over the tree. Returns { P, Pill (their middles), Side (where the
-- price stands: 1 right, -1 left, 2 over it, -2 under it) }
function Layout.Next(L, nd, o)
	local B, solids = L.Box, { box(V(0, 0), U.Hub * 0.9) }
	for key, p in L.Tiles do
		table.insert(solids, box(p, o.Medal * 2))
		if o.Plates then
			table.insert(solids, L.Plates[key])
		end
	end
	table.insert(solids, o.Keep)
	local function clear(b)
		if b.X - b.W / 2 < B[1] + 0.1 or b.X + b.W / 2 > B[3] - 0.1 or b.Y - b.H / 2 < B[2] - o.Top + 0.1 or b.Y + b.H / 2 > B[4] - 0.1 then
			return false
		end
		for _, s in solids do
			if meet(b, s, 0.05) then
				return false
			end
		end
		return true
	end
	local out = if nd.P.X < 0 then -1 else 1 -- the price stands on the outer side first: there is only sky
	for r = 0, 8, 0.25 do
		for i = 0, if r == 0 then 0 else 23 do
			local p = nd.P + V(math.cos(i * math.pi / 12), math.sin(i * math.pi / 12)) * r
			if clear(box(p, o.Half * 2)) then
				for _, side in { out, -out, 2, -2 } do
					local q = p + (if math.abs(side) == 1 then V(side * (o.Half + o.Gap + o.W / 2), 0) else V(0, -math.sign(side) * (o.Half + o.Gap + o.H / 2)))
					if clear(box(q, o.W, o.H)) then
						return { P = p, Pill = q, Side = side }
					end
				end
			end
		end
	end
	return { P = nd.P, Pill = nd.P + V(0, -o.Half - o.Gap - o.H / 2), Side = 2, Fault = true }
end

-- the leaves of an upgrade: heaps round its medallion and every level, { X, Y (its middle), W (how wide once it is full), Small (its share of
-- that from the start), At (the level that fills it), I (its point of the bough), Shape (0 .. 2, its picture), Flip, Turn (degrees), Z (1 the deep
-- crown behind the boughs, 2 on it behind the wood, 3 before the wood) }
function Layout.Crown(L, key)
	local out, nodes, bough = {}, L.Nodes[key], L.Boughs[key]
	local n, last = #nodes, #bough.P
	local function heap(p, w, small, at, i, z)
		local k = #out + #key
		table.insert(out, { X = p.X, Y = p.Y, W = w, Small = small, At = at, I = i, Shape = k * 2 % 3, Flip = k % 2 == 1, Turn = k * 37 % 13 - 6, Z = z })
	end
	heap(L.Tiles[key] + V(0, 0.2), 6, 0.62, 1, bough.Head, 2)
	for l, nd in nodes do
		local far = nd.I / last -- the further out the richer
		if nd.Big then
			heap(nd.P + V(0, 0.1), 5.2 + 1.4 * far, 0.5, l, nd.I, 3)
		else
			heap(nd.P + nd.Out * 0.5, 4.5 + 1.8 * far, 0.45, l, nd.I, 2)
		end
		if l % 2 == 1 then
			heap(bough.P[nd.I] + V(0, -0.7), 7 + 1.8 * far, 0.5, l, nd.I, 1)
		end
	end
	for i = nodes[n].I + 14, last, 14 do -- bare wood past the last level
		heap(bough.P[i], 6.4, 0.5, n, i, 2)
		heap(bough.P[i] + V(0, -0.8), 7.4, 0.5, n, i, 1)
	end
	return out
end

-- the shape that stands bigger in a window of that width / height
function Layout.Shape(aspect)
	local function fit(shape)
		local b = SHAPES[shape].Box
		return math.min(aspect / (b[3] - b[1]), 1 / (b[4] - b[2]))
	end
	return if fit("wide") >= fit("tall") then "wide" else "tall"
end

return Layout
