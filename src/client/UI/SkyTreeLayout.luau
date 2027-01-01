--!nocheck
-- SkyTreeLayout: where everything of the Sky Tree's picture stands. Numbers only, no instances: SkyTreeScreen draws them and
-- tools/art/tree_wood.py carves the tree's wood along them (a change of the curve means carving it again).
-- 2027-01-01 (owner: "is tehre a way to differentiate them so that theyre both unique?"): the tree is only luck now, and a tree of its own: one
-- trunk that winds up through the sky, and on it eight star fruits, one a level, from the foot to the top. Nothing else (until then five boughs with
-- 49 small levels).
-- Units: a fruit is about 2 wide, y runs down, the trunk leaves the clouds at (0, 0).
local Layout = {}

local V = Vector2.new
local U = {
	Fruit = 2.15, Next = 3.05, -- a fruit's width, and that of the next one
	PillW = 2.9, PillH = 1.2, -- the price under it
	DS = 0.1, -- the trunk's points lie this far apart
}
Layout.U = U
Layout.Box = { -9.7, -9.1, 9.7, 1.9 } -- left, top, right, foot: what every window shows

local CURVE = { V(-0.9, 1.9), V(-0.3, 0.4), V(2.2, -0.7), V(5.4, -1), V(7.3, -2.5), V(5.3, -3.9), V(1.6, -3.7), V(-2.4, -3.5), V(-5.8, -3.9), V(-7.3, -5.5), V(-5.2, -6.9), V(-1.6, -6.5), V(2, -6.6), V(5, -7.2), V(7.2, -6.5) }
local SIT = { 0.15, 0.262, 0.402, 0.49, 0.61, 0.728, 0.846, 0.965 } -- the shares of the trunk's length the fruits sit at: none straight under another's price

-- the trunk (a Catmull-Rom curve): its points every DS (Layout.Path) and the direction at each
local pts, dirs = { CURVE[1] }, {}
do
	local left = 0
	for i = 1, #CURVE - 1 do
		local a, b = CURVE[i], CURVE[i + 1]
		local z, c = CURVE[i - 1] or a * 2 - b, CURVE[i + 2] or b * 2 - a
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
	end
	for i = 1, #pts do
		dirs[i] = (pts[math.min(i + 2, #pts)] - pts[math.max(i - 2, 1)]).Unit
	end
end
Layout.Path = pts

-- where the fruits sit: { P, I (the point of the trunk) }
function Layout.Fruits()
	local out = {}
	for l, share in SIT do
		local i = math.floor(#pts * share + 0.5)
		out[l] = { P = pts[i], I = i }
	end
	return out
end

-- where the price of fruit l stands, w x h big, while it is the next one: under it, as far aside as the other fruits (half as wide as r) need
function Layout.Price(fruits, l: number, w: number, h: number, r: number)
	local p = fruits[l].P
	local y = math.min(p.Y + U.Next * 0.46 + h / 2, Layout.Box[4] - h / 2 - 0.2)
	for n = 0, 16 do
		for _, side in { 1, -1 } do
			local q, clear = V(p.X + 0.15 * n * side, y), true
			for k, f in fruits do
				clear = clear and (k == l or math.abs(q.X - f.P.X) > w / 2 + 0.75 * r or math.abs(q.Y - f.P.Y) > h / 2 + 0.75 * r)
			end
			if clear then
				return q
			end
		end
	end
	return V(p.X, y)
end

-- the leaves round them: heaps { X, Y (its middle), W (how wide when its fruit is his), At (that fruit), Shape (0 .. 2, its picture), Flip, Turn
-- (degrees), Front (before the wood) }
function Layout.Crown(fruits)
	local out = {}
	local function heap(p, w, at, front)
		local k = #out
		table.insert(out, { X = p.X, Y = p.Y, W = w, At = at, Shape = k * 2 % 3, Flip = k % 2 == 1, Turn = k * 37 % 13 - 6, Front = front })
	end
	for l, f in fruits do
		local side = if l % 2 == 1 then 1 else -1
		heap(f.P + V(0.5 * side, -0.6), 6.2 + 0.1 * l, l, false)
		heap(f.P + V(-0.9 * side, 0.55), 4.2, l, true)
		if l > 1 then -- between it and the one before
			local i = (f.I + fruits[l - 1].I) // 2
			heap(pts[i] + V(dirs[i].Y, -dirs[i].X) * 0.7 * side, 4.4, l, false)
		end
	end
	heap(pts[#pts] + V(0.3, -0.5), 4.6, #fruits, false)
	return out
end

return Layout
