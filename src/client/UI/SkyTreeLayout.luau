--!nocheck
-- SkyTreeLayout: where everything of the Sky Tree's picture stands. Numbers only, no instances: SkyTreeScreen draws them and
-- tools/art/tree_wood.py carves the tree's wood along them (a change of the curve means carving it again).
-- 2027-01-01 (owner: "is tehre a way to differentiate them so that theyre both unique?"): the tree is only luck now, and a tree of its own: one
-- trunk that winds up through the sky, and on it its star fruits, one a level, from the foot to the top. Nothing else (until then five boughs with
-- 49 small levels). Sixteen of them since his second playtest ("8 upgrades is too low for the sky tree. make it like around the amount of regions we have").
-- Units: a fruit is about 2 wide, y runs down, the trunk leaves the clouds at (0, 0).
local Layout = {}

local V = Vector2.new
local U = {
	Fruit = 1.95, Next = 2.8, -- a fruit's width, and that of the next one
	PillW = 2.8, PillH = 1.16, -- the price under it
	DS = 0.1, -- the trunk's points lie this far apart
}
Layout.U = U
Layout.Box = { -9.7, -9.1, 9.7, 1.9 } -- left, top, right, foot: what every window shows

local CURVE = { V(-0.9, 1.9), V(-0.3, 0.4), V(2.2, -0.7), V(5.4, -1), V(7.3, -2.5), V(5.3, -3.9), V(1.6, -3.7), V(-2.4, -3.5), V(-5.8, -3.9), V(-7.3, -5.5), V(-5.2, -6.9), V(-1.6, -6.5), V(2, -6.6), V(5, -7.2), V(7.2, -6.5) }
local SIT = { 0.106, 0.166, 0.224, 0.296, 0.352, 0.407, 0.465, 0.52, 0.578, 0.648, 0.706, 0.761, 0.819, 0.877, 0.933, 0.99 } -- the shares of the trunk's length the fruits sit at: as far from one another as they can be, 2.29 at least

-- the trunk (a Catmull-Rom curve): its points every DS (Layout.Path)
local pts = { CURVE[1] }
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
end
Layout.Path = pts

-- where the fruits sit: { P, I (the point of the trunk) }. wide = how many times as wide as it is the tree is drawn (a phone's window is broad and low)
function Layout.Fruits(wide: number)
	local out = {}
	for l, share in SIT do
		local i = math.floor(#pts * share + 0.5)
		out[l] = { P = V(pts[i].X * wide, pts[i].Y), I = i }
	end
	return out
end

-- where the price of fruit l stands, w x h big, while it is the next one: under it, as far aside as the other fruits (half as wide as r) need, or over
-- it where there is no room
function Layout.Price(fruits, l: number, w: number, h: number, r: number)
	local p = fruits[l].P
	local away = U.Next * 0.46 + h / 2
	local under = math.min(p.Y + away, Layout.Box[4] - h / 2 - 0.2)
	for _, y in { under, math.max(p.Y - away, Layout.Box[2] + h / 2 + 0.15) } do
		for n = 0, 9 do
			for _, side in { 1, -1 } do
				local q, clear = V(p.X + 0.15 * n * side, y), true
				for k, f in fruits do
					clear = clear and (k == l or math.abs(q.X - f.P.X) > w / 2 + 0.75 * r or math.abs(q.Y - f.P.Y) > h / 2 + 0.6 * r)
				end
				if clear then
					return q
				end
			end
		end
	end
	return V(p.X, under)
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
		heap(f.P + V(0.4 * side, -0.6), 5 + 0.05 * l, l, false)
		heap(f.P + V(-0.6 * side, 0.6), 3.3, l, true)
	end
	heap(fruits[#fruits].P + V(0.6, -0.5), 4.6, #fruits, false)
	return out
end

return Layout
