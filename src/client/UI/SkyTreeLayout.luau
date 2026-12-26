--!nocheck
-- SkyTreeLayout: where every piece of the upgrade tree sits. Numbers only, no instances: SkyTreeScreen draws them, tools/art/tree_wood.py
-- carves the tree's wood along them and tools/tree_preview.py paints the window from them without Studio.
-- Units: a small level's token is about 1 wide, y runs down, the gold heart sits at (0, 0) in the trunk.
-- v12 (owner, 2026-12-26: "The actual tree for the skill tree doesnt take enough of the UI's width and isnt good enough"): the tree has
--   two shapes, one for a wide window (a phone, a low window: 2.6 to 1) and one for a high one (a full 16:9 screen beside the card: 1.4 to 1),
--   and fills either. In each every upgrade has a bough of its own, a curve through a few points (SHAPES). It carries the upgrade's medallion,
--   then its levels, left and right of the curve in turn, spread evenly over its length; every fifth level and the last one are bigger and
--   sit in the middle. Leaves stand round every level (Crown): small from the start, big once it is bought.
-- More levels in a ladder only move closer together on their bough. A new ladder needs a curve in both SHAPES, and any change of a curve
-- the wood carved again (tree_wood.py). What does not fit (levels, 44 px taps, names, a price's bubble) is listed in Faults.
local Layout = {}

local V = Vector2.new
local U = {
	Small = 1.06, Big = 1.48, -- a level's token, a milestone's tile
	NextSmall = 1.3, NextBig = 1.18, Locked = 0.94, -- how many times that the level to buy next stands, and one that is still locked
	Tile = 2.3, Hub = 3.9, -- the medallions, the heart
	Off = 0.62, Beside = 1.6, -- how far a small level sits off its bough's middle; how many times the room between two that a milestone takes to its neighbours
	Gap = 0.12, Tap = 0.92, -- the least room between two levels; between two taps on the longer axis (44 px at 44 px a unit less the 4 px two may share)
	HitSmall = 0.92, HitBig = 1.05, HitTile = 1.5, -- tap squares: as big as the rules above keep clear of each other
	PillW = 2.4, PillH = 0.9, PlateH = 0.74, -- a price's bubble, a name plate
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

function Layout.HitSize(nd)
	return if nd.Big then U.HitBig else U.HitSmall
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
-- Returns { Shape, Tiles[key], Plates[key] = box, Nodes[key][level] = { P, S, Big, Pill (its price's middle), I (its point of the bough), Dir, Out },
-- Boughs[key] = { P = points every DS from the heart to the tip, D = the direction at each, Head = the medallion's point },
-- Names[key] = { P, A } (the big name of the zoomed out tree: its spot, and the side of it), Box = { x0, y0, x1, y1 }, Faults }
function Layout.Layout(branches, shape)
	local L = { Shape = shape, Tiles = {}, Plates = {}, Nodes = {}, Names = {}, Boughs = {}, Faults = {}, Box = SHAPES[shape].Box }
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

	-- the checks: levels, taps, medallions and the heart clear of each other, no level on another bough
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
			local dx, dy = math.abs(a.P.X - b.P.X), math.abs(a.P.Y - b.P.Y)
			local bad = if dx * dx + dy * dy < ((a.S + b.S) / 2 + U.Gap) ^ 2 then "" elseif math.max(dx, dy) < U.Tap then "tap " else nil
			if bad then
				fault(bad .. a.Key .. a.Level .. "/" .. b.Key .. b.Level)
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
		local w = math.max(2.6, 0.3844 * #t.Label + 0.6)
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
		-- the big name of the zoomed out tree stands over the medallion, a side one's further out: three of them stand in a row
		L.Names[key] = { P = p, A = V(if math.abs(p.X) < 1 then 0 else side * 0.4, 0) }
	end

	-- a price bubble for every level: straight over it first, then round it, clear of the level as big as it stands while it is
	-- the next one (the levels after it are smaller then)
	local function pillAt(nd, a, extra)
		local dir, r = V(math.cos(a), math.sin(a)), nd.S / 2 * (if nd.Big then U.NextBig else U.NextSmall) + extra
		local lo, hi = 0, 4
		for _ = 1, 14 do
			local d = (lo + hi) / 2
			if discOn(nd.P, r, box(nd.P + dir * d, U.PillW, U.PillH)) then
				lo = d
			else
				hi = d
			end
		end
		return box(nd.P + dir * hi, U.PillW, U.PillH)
	end
	-- strict: also clear of the other upgrades' prices and of their levels as big as the next one stands, for any two upgrades
	-- have a next level at the same time
	local function clear(nd, b, strict)
		if b.X - b.W / 2 < B[1] + 0.1 or b.X + b.W / 2 > B[3] - 0.1 or b.Y - b.H / 2 < B[2] or b.Y + b.H / 2 > B[4] then
			return false
		end
		for _, o in nodes do
			local own, k = o.Key == nd.Key, 1
			if own then
				k = if o.Level > nd.Level then U.Locked else 1
			elseif strict then
				k = if o.Big then U.NextBig else U.NextSmall
			end
			if o ~= nd and ((if o.Big then meet(b, box(o.P, o.S * k), 0.06) else discOn(o.P, o.S / 2 * k + 0.05, b)) or (strict and not own and o.Pill and meet(b, box(o.Pill, U.PillW, U.PillH), 0.1))) then
				return false
			end
		end
		for _, s in solids do
			if discOn(s.P, s.R, b) then
				return false
			end
		end
		for _, q in plates do
			if meet(b, q, 0.05) then
				return false
			end
		end
		return true
	end
	local function free(nd, strict)
		for i = 0, 35 do
			local a = -math.pi / 2 + (i + 1) // 2 * (if i % 2 == 1 then 1 else -1) * math.pi / 18
			for _, extra in { 0.12, 0.24, 0.38, 0.54, 0.72 } do
				local b = pillAt(nd, a, extra)
				if clear(nd, b, strict) then
					return b
				end
			end
		end
		return nil
	end
	for n = #nodes, 1, -1 do
		local nd = nodes[n]
		local spot = free(nd, true) or free(nd, false)
		if not spot then
			fault("price " .. nd.Key .. nd.Level)
		end
		nd.Pill = if spot then V(spot.X, spot.Y) else nd.P + V(0, (nd.S + U.PillH) / 2)
	end
	return L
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
