--!nocheck
-- SkyTreeWings (owner, 2026-12-21, on the Sky Tree: "too linear ... do not really relate back to the final idea of our
-- game. It would be great if there was a wing motif"): where every piece of the upgrade tree sits. The tree is a winged
-- crest seen from the front: a gold heart in the middle, PENS on the left wing, PETS on the right wing, WINGS as the
-- tail. Numbers only, no instances: SkyTreeScreen draws them with the art of tools/art/wing_tree.py.
-- Units: a small level gem is about 1 wide, y runs down, the heart hangs at (0, U.HubY).
--   A wing: a curved gold arm (ARM) from the shoulder over the wrist to the tip; the feathers' tips lie on a rounded
--   quarter (EDGE) from under the shoulder out to the wing's tip. Every level is a feather. The group's longest ladder
--   is the row of flight feathers, level 1 at the shoulder and the last one at the wing's tip; every further ladder is a
--   shorter row of coverts laid over it, nearer the arm. Both wings share one scale, so the crest stays even.
--   The tail: fans of five feathers (seven once it holds more than 20 levels), the last level of a fan in its middle.
--   Every fifth level and the last one have a longer feather and a bigger gem.
-- Room for more: a new ShopConfig ladder is one more row on its group's wing (or one more fan in the tail). The wings
-- grow until nothing is wrong: no two gems closer than their size, no two 44 px taps over each other (Tap), a free spot
-- for every name and for every level's price. What is still wrong after that is listed in Faults.
local Wings = {}

local V = Vector2.new
local U = {
	Small = 1.06, Big = 1.48, -- a level's gem, a milestone's
	Tile = 2.3, Hub = 3.9, HubY = -0.45, -- the medallions, the heart
	Inset = 1.12, Long = 0.7, Width = 1.62, -- from a feather's tip in to its gem, how much longer a milestone's feather is, how wide a feather is
	Gap = 0.12, Tap = 0.92, -- the least room between two gems; between two taps on the longer axis (44 px at 44 px a unit less the 4 px two may share)
	HitSmall = 0.92, HitBig = 1.05, HitTile = 1.5, -- tap squares: as big as the rules above keep clear of each other
	PillW = 2, PillH = 0.62, PlateH = 0.62, Margin = 0.7,
	TailY = 2.6, TailRoot = V(0, 1.4), Tier = 2.06, -- the tail's medallion, where its quills meet, from one fan to the next
}
Wings.U = U
-- the right wing (the left one is its mirror image). Keep ARM, EDGE and WING equal to tools/art/wing_tree.py: tree_wing is painted on them
local ARM = { V(0.75, 0.2), V(1.2, -3.2), V(3.9, -5.9), V(8, -6.3) }
local EDGE = { X = 3.4, Y = -8.2, RX = 12.2, RY = 11.4, P = 2.2, Gamma = 0.85 }
Wings.WING = { X = 0.3, Y = -9.1, Size = 12.2 } -- the square of the wing that tree_wing covers

-- the art's cells: { left, top, width, height } in px of the 1024 px sheet, 100 px a unit
Wings.PX = 100
Wings.Feathers = { -- L, W: the feather in its cell (units); Shaft: how far the shaft's ends lie below the cell's middle
	primary = { Rect = { 0, 0, 908, 264 }, L = 8.4, W = 1.62, Shaft = 0.036 },
	secondary = { Rect = { 0, 262, 628, 259 }, L = 5.6, W = 1.66, Shaft = -0.006 },
	covert = { Rect = { 0, 516, 418, 246 }, L = 3.5, W = 1.6, Shaft = -0.043 },
}
Wings.Parts = {
	heart = { 0, 0, 440, 440 }, rump = { 0, 444, 440, 330 }, light = { 444, 580, 192, 192 },
	medal_green = { 444, 0, 280, 280 }, medal_blue = { 728, 0, 280, 280 }, medal_violet = { 444, 284, 280, 280 },
	node_green = { 728, 284, 144, 144 }, node_blue = { 876, 284, 144, 144 }, node_violet = { 728, 432, 144, 144 }, node_gold = { 876, 432, 144, 144 }, node_ice = { 728, 580, 144, 144 },
	gem_green = { 0, 784, 200, 200 }, gem_blue = { 204, 784, 200, 200 }, gem_violet = { 408, 784, 200, 200 }, gem_gold = { 612, 784, 200, 200 }, gem_ice = { 816, 784, 200, 200 },
}

local function arm(t) -- the right arm at t (0 the shoulder, 1 the tip)
	local a = 1 - t
	return ARM[1] * (a * a * a) + ARM[2] * (3 * a * a * t) + ARM[3] * (3 * a * t * t) + ARM[4] * (t * t * t)
end
-- side: -1 the left wing, 1 the right one; k: the wings' scale (Layout's K)
function Wings.Arm(side, k, t)
	local p = arm(t) * k
	return V(p.X * side, p.Y)
end

-- the feather at s (0 the shoulder, 1 the wing's tip) that reaches `deep` of the way from the arm to the wing's edge
local function ray(s, deep, k)
	local a = math.pi / 2 * (1 - s)
	local e = V(EDGE.X + EDGE.RX * math.max(0, math.cos(a)) ^ (2 / EDGE.P), EDGE.Y + EDGE.RY * math.max(0, math.sin(a)) ^ (2 / EDGE.P))
	local r = arm(s ^ EDGE.Gamma)
	return r * k, r:Lerp(e, deep) * k
end

local function isBig(lvl, n)
	return lvl % 5 == 0 or lvl == n
end

-- one feather from its root and tip: the gem sits Inset in from the tip
local function feather(root, tip, lvl, n, long)
	local big = isBig(lvl, n)
	local dir = (tip - root).Unit
	if big then
		tip += dir * long
	end
	local inset = U.Inset + (if big then 0.22 else 0)
	local len = (tip - root).Magnitude
	return {
		Root = root, Tip = tip, Dir = dir, Len = len, W = if big then U.Width + 0.1 else U.Width,
		Kind = if len > 6.9 then "primary" elseif len > 4.4 then "secondary" else "covert",
		P = tip - dir * inset, S = if big then U.Big else U.Small, Big = big or nil,
	}
end

-- a row of n feathers on the right wing between s0 and s1; the gems share the row's length by their size, `most` is the
-- widest that share may be (a short ladder stays a bunch near the shoulder instead of thinning out)
local function row(n, deep, s0, s1, k, most)
	local N = 160
	local ss, cum, last = {}, {}, nil
	for i = 0, N do
		local s = s0 + (s1 - s0) * i / N
		local r, t = ray(s, deep, k)
		local p = t - (t - r).Unit * U.Inset
		ss[i + 1], cum[i + 1] = s, if last then cum[i] + (p - last).Magnitude else 0
		last = p
	end
	local need = { 0 }
	for l = 1, n - 1 do
		local a, b = isBig(l, n), isBig(l + 1, n)
		need[l + 1] = need[l] + ((if a then U.Big else U.Small) + (if b then U.Big else U.Small)) / 2 + (if a == b then 0.2 else 0.3)
	end
	local share = if n > 1 then cum[N + 1] / need[n] else 1
	if most then
		share = math.min(share, most)
	end
	local start = (cum[N + 1] - share * need[n]) * 0.42
	local out, j = {}, 1
	for l = 1, n do
		local want = start + share * need[l]
		while j < N and cum[j + 1] < want do
			j += 1
		end
		local s = ss[j] + (ss[j + 1] - ss[j]) * math.clamp((want - cum[j]) / math.max(cum[j + 1] - cum[j], 1e-6), 0, 1)
		local r, t = ray(s, deep, k)
		out[l] = feather(r, t, l, n, if deep == 1 then U.Long else 0.4)
		out[l].Arm = s ^ EDGE.Gamma
	end
	return out
end

function Wings.HitSize(nd)
	return if nd.Big then U.HitBig else U.HitSmall
end

local function flip(p)
	return V(-p.X, p.Y)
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

-- the crest at the wings' scale k; stops looking at its first fault when quick
local function place(branches, k, quick)
	local L = { K = k, Tiles = {}, Plates = {}, Nodes = {}, Names = {}, Medal = {}, Faults = {} }
	local function fault(s)
		table.insert(L.Faults, s)
		return quick
	end
	local by = { Pens = {}, Wings = {}, Pets = {} }
	for i, t in branches do
		table.insert(by[t.Group], { Key = t.Key, N = #t.Ladder.Costs, Order = i, Label = t.Label })
	end
	for _, list in by do -- the longest ladder first
		table.sort(list, function(a, b)
			return if a.N ~= b.N then a.N > b.N else a.Order < b.Order
		end)
	end
	local nodes, medals = {}, {} -- flat lists for the checks
	local z = 0 -- feathers drawn later lie on top
	local function keep(key, list, medal, side, name)
		L.Nodes[key], L.Tiles[key], L.Medal[key] = list, medal, { Side = side }
		L.Names[key] = name
		table.insert(medals, { Name = "medal " .. key, P = medal, R = U.Tile / 2, Key = key })
		for l, nd in list do
			nd.Key, nd.Level = key, l
			table.insert(nodes, nd)
		end
	end

	-- the tail lies under the wings' inner feathers
	local tail = by.Wings
	local total, m = 0, #tail
	for _, t in tail do
		total += t.N
	end
	local cols = if total <= 20 then 5 else 7
	local half = cols // 2
	local turn, r0 = (if cols == 5 then 46 else 50) / half, (if cols == 5 then 4.15 else 5.3) + (k - 1) * 3.4
	local tier, fans = 0, {}
	for i, t in tail do
		local list = {}
		for l = 1, t.N do
			local q = (l - 1) % cols
			local count = math.min(cols, t.N - (l - 1 - q)) -- the feathers of this fan
			local left = count // 2
			-- in from the left edge, then out on the right, the fan's last level in the middle
			local c = if q == count - 1 then 0 elseif q < left then q - left else q - left + 1
			local f = tier + (l - 1) // cols
			local a = math.rad(90 - c * turn * (1 - 0.05 * f))
			local dir = V(math.cos(a), math.sin(a))
			local big = isBig(l, t.N)
			local r = r0 + U.Tier * f + (if big and c == 0 then 0.45 else 0) - math.abs(c) * (if cols == 5 then 0.12 else 0.1) * (f + 1)
			local nd = feather(U.TailRoot, U.TailRoot + dir * (r + U.Inset + (if big then 0.22 else 0)), l, t.N, 0)
			nd.Mirror, nd.Side, nd.Fan, nd.C = c < 0, 0, f, c
			list[l] = nd
		end
		tier += math.ceil(t.N / cols)
		fans[i] = list
	end
	local order = {}
	for _, list in fans do
		for _, nd in list do
			table.insert(order, nd)
		end
	end
	table.sort(order, function(a, b) -- the short fans over the long ones, the middle feather over its neighbours
		if a.Fan ~= b.Fan then
			return a.Fan > b.Fan
		elseif math.abs(a.C) ~= math.abs(b.C) then
			return math.abs(a.C) > math.abs(b.C)
		end
		return a.C < b.C
	end)
	local reach, low = 0, 0
	for i, nd in order do
		nd.Z = i
		reach, low = math.max(reach, math.abs(nd.Tip.X)), math.max(low, nd.Tip.Y)
	end
	z = #order + 1 -- (the tail's down lies between the tail and the wings: RumpZ)
	L.RumpZ = z
	for i, t in tail do
		local right = i % 2 == 1
		keep(t.Key, fans[i], V((i - (m + 1) / 2) * (U.Tile + 0.25), U.TailY), 0, { P = V(if right then reach * 0.86 else -reach * 0.86, low * 0.8), A = V(if right then 1 else -1, 0) })
	end

	for _, g in { "Pens", "Pets" } do
		local side = if g == "Pens" then -1 else 1
		local list = by[g]
		local more = #list - 1
		for i, t in list do
			local deep = if i == 1 then 1 else 0.7 - 0.26 * (i - 2) / math.max(more - 1, 1)
			local r = if i == 1 then row(t.N, 1, 0, 1, k) else row(t.N, deep, 0.1, if more > 1 then 0.9 else 0.66, k, 1.38)
			-- the flight feathers' medallion sits on the wrist, the coverts' ones down the arm to the shoulder
			local out = 0.68 + 0.04 * (more - 1)
			local at = if more == 0 then 0.5 else out - (out - 0.3 + 0.03 * (more - 1)) * (i - 1) / more
			for l = t.N, 1, -1 do -- each feather lies over the next one out
				local nd = r[l]
				z += 1
				nd.Z, nd.Side = z, side
				if side < 0 then
					nd.Root, nd.Tip, nd.Dir, nd.P, nd.Mirror = flip(nd.Root), flip(nd.Tip), flip(nd.Dir), flip(nd.P), true
				end
			end
			local p = arm(at) * k
			local medal = V(p.X * side, p.Y)
			-- the big name of the zoomed out tree: over the wrist for the flight feathers, in the sky under the wing for the coverts
			local name = if i == 1 then { P = medal - V(0, U.Tile / 2 + 0.2), A = V(0, -1) } else { P = V(side * 9.4 * k, 3.5 * k + 0.4), A = V(0, 1) }
			keep(t.Key, r, medal, side, name)
			L.Medal[t.Key].T = at
		end
	end

	-- the checks: gems, taps, medallions and the heart clear of each other
	local solids = { { Name = "heart", P = V(0, U.HubY), R = U.Hub / 2 * 0.86 } }
	table.move(medals, 1, #medals, 2, solids)
	for i, a in solids do
		for j = i + 1, #solids do
			local b = solids[j]
			if (a.P - b.P).Magnitude < a.R + b.R - 0.25 and fault(a.Name .. "/" .. b.Name) then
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
	end

	local x0, y0, x1, y1 = -U.Hub / 2, U.HubY - U.Hub / 2, U.Hub / 2, U.TailY + U.Tile / 2
	for _, nd in nodes do
		x0, y0 = math.min(x0, nd.Tip.X), math.min(y0, nd.Tip.Y)
		x1, y1 = math.max(x1, nd.Tip.X), math.max(y1, nd.Tip.Y)
	end
	L.Box = { x0 - U.Margin, y0 - U.Margin - 0.3, x1 + U.Margin, y1 + U.Margin }
	local B = L.Box

	-- a name plate under its medallion, else beside it, else over it
	local plates = {}
	for _, t in branches do
		local key = t.Key
		local p, side = L.Tiles[key], L.Medal[key].Side
		if side == 0 then
			side = if p.X < -0.01 then -1 else 1
		end
		local w = math.max(2.6, 0.3844 * #t.Label + 0.6)
		local out = side * (1.2 + w / 2)
		local free = nil
		for _, d in { V(0, 1.46), V(out, 0.35), V(out, -0.4), V(0, -1.42), V(-out, 0) } do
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
		L.Plates[key] = free or box(p + V(0, 1.46), w, U.PlateH)
		table.insert(plates, L.Plates[key])
	end

	-- a price beside every gem, tried out along its feather first, then round it: hung on the gem's rim, else clear of it
	local function pillAt(nd, a, extra)
		local dir, r = V(math.cos(a), math.sin(a)), nd.S / 2 + extra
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
	local function clear(nd, b)
		if b.X - b.W / 2 < B[1] + 0.1 or b.X + b.W / 2 > B[3] - 0.1 or b.Y - b.H / 2 < B[2] or b.Y + b.H / 2 > B[4] then
			return false
		end
		for _, o in nodes do
			if o ~= nd and discOn(o.P, o.S / 2 + 0.05, b) then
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
	for _, nd in nodes do
		local base = math.atan2(nd.Dir.Y, nd.Dir.X)
		local spot = nil
		for i = 0, 23 do
			local a = base + (i + 1) // 2 * (if i % 2 == 1 then 1 else -1) * math.pi / 12
			for _, extra in { -0.12, 0.05, 0.4 } do
				local b = pillAt(nd, a, extra)
				if clear(nd, b) then
					spot = b
					break
				end
			end
			if spot then
				break
			end
		end
		if not spot and fault("price " .. nd.Key .. nd.Level) then
			return L
		end
		nd.Pill = if spot then V(spot.X, spot.Y) else nd.P + V(0, (nd.S + U.PillH) / 2)
	end
	return L
end

-- branches: { { Key, Label, Group = "Pens" | "Wings" | "Pets", Ladder = { Costs } } ... } (SkyTreeScreen's branchesOf).
-- Returns { K, Tiles[key], Plates[key] = box, Nodes[key][level] = { P, S, Big, Pill, Root, Tip, Dir, Len, W, Kind, Mirror,
-- Side, Arm, Z }, Medal[key] = { Side, T }, Names[key] = { P, A }, RumpZ, Box = { x0, y0, x1, y1 }, Faults }
function Wings.Layout(branches)
	for i = 0, 50 do
		local k = 1 + 0.04 * i
		if #place(branches, k, true).Faults == 0 then
			return place(branches, k, false)
		end
	end
	return place(branches, 1.4, false) -- (never seen in the tried trees: the Faults say what does not fit)
end

-- the picture of a feather with its root and direction as given (the opening turns it): the label's middle, its turn in
-- degrees and its size, all in units. A left feather draws the mirrored cell, so its picture turns from the other side
function Wings.Picture(nd, root, dir)
	local f = Wings.Feathers[nd.Kind]
	local off = f.Shaft * nd.W / f.W
	local n = if nd.Mirror then V(dir.Y, -dir.X) else V(-dir.Y, dir.X) -- toward the trailing vane
	local turn = math.deg(math.atan2(dir.Y, dir.X))
	return root + dir * (nd.Len / 2) - n * off, if nd.Mirror then turn - 180 else turn
end
function Wings.PictureSize(nd)
	local f = Wings.Feathers[nd.Kind]
	return nd.Len * f.Rect[3] / Wings.PX / f.L, nd.W * f.Rect[4] / Wings.PX / f.W
end

return Wings
