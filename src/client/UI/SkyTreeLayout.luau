--!nocheck
-- SkyTreeLayout (owner, 2026-12-21, on v5 of the Sky Tree: "I meant it more as if the skill tree upgrades also upgraded the
-- background wings, not that each upgrade became a feather"): where every piece of the upgrade tree sits. Numbers only, no
-- instances: SkyTreeScreen draws them, UI/SkyTreeWings.luau draws the pair of wings behind them.
-- Units: a small level's token is about 1 wide, y runs down, the gold heart hangs at (0, 0) near the foot.
--   Boughs grow out of the heart like the bones of a wing: PENS out to the left, PETS out to the right (its mirror image),
--   WINGS up the middle in a soft S. A side's ladders share one trunk that forks: the longest one rises, arches over and
--   comes down outside, every further one leaves the trunk lower and sweeps out under it. No bough has a straight stretch.
--   Each bough carries its upgrade's medallion, then its levels on the curve, left and right of it in turn; every fifth level
--   and the last one are bigger and sit in the middle, and the bough thins out from the heart to its last level.
--   v9 (2026-12-22): the headings were searched for the arrangement that shows the tree biggest in a PC's panel, leaves the
--   next level room to stand bigger than its neighbours, and still takes one more upgrade without stretching.
-- Room for more: a new ShopConfig ladder is one more bough on its group's side. The boughs stretch until nothing is wrong:
-- no two levels closer than their size, no two 44 px taps over each other (Tap), no level on another bough, a free spot for
-- every name and for every level's price bubble (over its level first). What is still wrong after that is listed in Faults.
local Layout = {}

local V = Vector2.new
local U = {
	Small = 1.06, Big = 1.48, -- a level's token, a milestone's tile
	NextSmall = 1.3, NextBig = 1.18, Locked = 0.94, -- how many times that the level to buy next stands, and one that is still locked
	Tile = 2.3, Hub = 3.9, -- the medallions, the heart
	Off = 0.62, Step = 0.84, StepBig = 1.58, -- how far a small level sits off its bough's middle; from one level to the next along it, beside a milestone
	Gap = 0.12, Tap = 0.92, -- the least room between two levels; between two taps on the longer axis (44 px at 44 px a unit less the 4 px two may share)
	HitSmall = 0.92, HitBig = 1.05, HitTile = 1.5, -- tap squares: as big as the rules above keep clear of each other
	PillW = 2.4, PillH = 0.9, PlateH = 0.74, Margin = 0.7, -- a price's bubble, a name plate, the rim round the tree
	Thick = 0.92, Thin = 0.26, -- a bough's width at the heart and at its tip
	DS = 0.1, -- a bough's points lie this far apart
}
Layout.U = U

-- a bough's heading along its length (degrees; 0 = outward, 90 = up), at even steps: the topmost bough of a side and the
-- lowest; those between are mixed from the two
local TRUNK = 20 -- how a side's boughs all leave the heart
local TOP = { TRUNK, 40, 91, 63, 68, 27, 8 }
local LOW = { TRUNK, -11, 2, 3, 7, 22, 45 }

local function isBig(lvl, n)
	return lvl % 5 == 0 or lvl == n
end

function Layout.HitSize(nd)
	return if nd.Big then U.HitBig else U.HitSmall
end

-- a bough of length len from p: its points every DS and the direction at each
local function grow(p, shape, len)
	local pts, dirs = {}, {}
	local n = math.ceil(len / U.DS)
	for i = 0, n do
		local q = i / n * (#shape - 1)
		local j = math.min(math.floor(q), #shape - 2)
		local f = q - j
		local a, b = shape[j + 1], shape[j + 2]
		local a0, b1 = shape[j] or a, shape[j + 3] or b
		-- (a Catmull-Rom curve through the headings, so the bend itself changes softly)
		local h = math.rad(0.5 * (2 * a + (b - a0) * f + (2 * a0 - 5 * a + 4 * b - b1) * f * f + (3 * a - a0 - 3 * b + b1) * f ^ 3))
		local dir = V(math.cos(h), -math.sin(h))
		pts[i + 1], dirs[i + 1] = p, dir
		p += dir * U.DS
	end
	return pts, dirs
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

-- the tree with its boughs stretched k times; stops looking at its first fault when quick
local function place(branches, k, quick)
	local L = { K = k, Tiles = {}, Plates = {}, Nodes = {}, Names = {}, Boughs = {}, Faults = {} }
	local function fault(s)
		table.insert(L.Faults, s)
		return quick
	end
	local by = { Pens = {}, Wings = {}, Pets = {} }
	for i, t in branches do
		table.insert(by[t.Group], { Key = t.Key, N = #t.Ladder.Costs, Order = i })
	end
	for _, list in by do -- the longest ladder first
		table.sort(list, function(a, b)
			return if a.N ~= b.N then a.N > b.N else a.Order < b.Order
		end)
	end
	local nodes, medals = {}, {} -- flat lists for the checks

	-- one bough: its levels' places along it (from the medallion on), then its shape at that length
	local function bough(t, start, shape, head, side)
		local at, s = {}, head + (U.Tile + U.Small) / 2 + 0.36
		for l = 1, t.N do
			if l > 1 then
				s += (if isBig(l, t.N) or isBig(l - 1, t.N) then U.StepBig else U.Step) * (1 + (k - 1) * 0.5)
			elseif isBig(1, t.N) then
				s += 0.4
			end
			at[l] = s
		end
		local pts, dirs = grow(start, shape, s)
		local function flip(p)
			return if side < 0 then V(-p.X, p.Y) else p
		end
		for i, p in pts do
			pts[i], dirs[i] = flip(p), flip(dirs[i])
		end
		local function spot(d)
			local i = math.clamp(math.floor(d / U.DS + 0.5) + 1, 1, #pts)
			return pts[i], dirs[i], i
		end
		local list = {}
		for l = 1, t.N do
			local p, dir, i = spot(at[l])
			local big = isBig(l, t.N)
			local out = V(dir.Y, -dir.X) * (if l % 2 == 1 then 1 else -1)
			if not big then
				p += out * U.Off
			end
			list[l] = { P = p, S = if big then U.Big else U.Small, Big = big or nil, I = i, Dir = dir, Out = out, Key = t.Key, Level = l }
			table.insert(nodes, list[l])
		end
		local medal = spot(head)
		L.Nodes[t.Key], L.Tiles[t.Key] = list, medal
		L.Boughs[t.Key] = { P = pts, D = dirs, Head = select(3, spot(head)), Side = side }
		table.insert(medals, { Name = "medal " .. t.Key, P = medal, R = U.Tile / 2, Key = t.Key })
	end

	for g, side in { Pens = -1, Pets = 1 } do
		local m = #by[g]
		for i, t in by[g] do
			local q = if m > 1 then (i - 1) / (m - 1) else 0
			local shape = {}
			for j = 1, #TOP do
				shape[j] = TOP[j] + (LOW[j] - TOP[j]) * q
			end
			if m > 2 then -- the topmost one stays clear of the tips under it, the lowest one of those over it
				shape[6] += 20 - 50 * q
				shape[7] += 34 - 74 * q
			end
			if i < m or m == 1 then -- and makes room for a second bough up the middle
				shape[2] -= 20 * (#by.Wings - 1)
				shape[3] -= 10 * (#by.Wings - 1)
			end
			bough(t, V(1.2, -0.6), shape, (5.85 + (if i % 2 == 0 and m > 2 then 1.9 else 0)) * k, side)
		end
	end
	local m = #by.Wings
	for i, t in by.Wings do -- up the middle; two or more leave the heart apart and then bend side by side
		local shape = { 90, 111, 65, 75, 127, 132, 62, 15, 51 }
		if m > 1 then
			local bend = ((m + 1) / 2 - i) * 2 / (m - 1) -- 1 for the leftmost, -1 for the rightmost
			for j, a in { 22, 40, 12, -16, -8, 22, 26, 0, -22 } do
				shape[j] = 90 + a * bend
			end
		end
		bough(t, V(0, -1), shape, 2.75 + (k - 1) * 3 + (m - 1) * 2, 1)
	end

	-- the checks: levels, taps, medallions and the heart clear of each other, no level on another bough
	local solids = { { Name = "heart", P = V(0, 0), R = U.Hub / 2 * 0.86 } }
	table.move(medals, 1, #medals, 2, solids)
	for i, a in solids do
		for j = i + 1, #solids do
			local b = solids[j]
			if (a.P - b.P).Magnitude < a.R + b.R + 0.1 and fault(a.Name .. "/" .. b.Name) then
				return L
			end
		end
	end
	for i, a in nodes do
		for j = i + 1, #nodes do
			local b = nodes[j]
			local dx, dy = math.abs(a.P.X - b.P.X), math.abs(a.P.Y - b.P.Y)
			local bad = if dx * dx + dy * dy < ((a.S + b.S) / 2 + U.Gap) ^ 2 then "" elseif math.max(dx, dy) < U.Tap then "tap " else nil
			if bad and fault(bad .. a.Key .. a.Level .. "/" .. b.Key .. b.Level) then
				return L
			end
		end
		for _, s in solids do
			if (a.P - s.P).Magnitude < a.S / 2 + s.R + 0.05 and fault(a.Key .. a.Level .. "/" .. s.Name) then
				return L
			end
		end
		for key, b in L.Boughs do
			if key ~= a.Key then
				for n = 1, #b.P, 3 do
					if (b.P[n] - a.P).Magnitude < a.S / 2 + 0.3 then
						if fault(a.Key .. a.Level .. " on bough " .. key) then
							return L
						end
						break
					end
				end
			end
		end
	end

	local x0, y0, x1, y1 = -U.Hub / 2, -U.Hub / 2, U.Hub / 2, U.Hub / 2
	local function cover(p, w, h)
		x0, y0 = math.min(x0, p.X - w / 2), math.min(y0, p.Y - (h or w) / 2)
		x1, y1 = math.max(x1, p.X + w / 2), math.max(y1, p.Y + (h or w) / 2)
	end
	for _, nd in nodes do
		cover(nd.P, nd.S)
	end
	for _, s in medals do
		cover(s.P, U.Tile + 0.6, U.Tile + 1.4)
	end
	x1 = math.max(x1, -x0) -- the heart stays in the middle, and the wings with it
	L.Box = { -x1 - U.Margin, y0 - U.Margin, x1 + U.Margin, y1 + U.Margin }
	local B = L.Box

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
		if not free and fault("name " .. key) then
			return L
		end
		L.Plates[key] = free or box(p + V(0, 1.5), w, U.PlateH)
		table.insert(plates, L.Plates[key])
		-- the big name of the zoomed out tree stands over the medallion
		L.Names[key] = { P = p, A = V(0, 0) }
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
		if not spot and fault("price " .. nd.Key .. nd.Level) then
			return L
		end
		nd.Pill = if spot then V(spot.X, spot.Y) else nd.P + V(0, (nd.S + U.PillH) / 2)
	end
	return L
end

-- branches: { { Key, Label, Group = "Pens" | "Wings" | "Pets", Ladder = { Costs } } ... } (SkyTreeScreen's branchesOf).
-- Returns { K, Tiles[key], Plates[key] = box, Nodes[key][level] = { P, S, Big, Pill (its price's middle), I (its point of the bough), Dir, Out },
-- Boughs[key] = { P = points every DS from the heart to the tip, D = the direction at each, Head = the medallion's point,
-- Side }, Names[key] = { P, A }, Box = { x0, y0, x1, y1 }, Faults }
function Layout.Layout(branches)
	for i = 0, 50 do
		local k = 1 + 0.04 * i
		if #place(branches, k, true).Faults == 0 then
			return place(branches, k, false)
		end
	end
	return place(branches, 1.4, false) -- (never seen in the tried trees: the Faults say what does not fit)
end

return Layout
