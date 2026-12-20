--!nocheck
-- SkyTreeScreen (Day 23, owner: "Make another hut similar to the wing upgrades thats basically a skill tree to upgrade
-- there"): the screen of the Sky Tree, the hut beside the Wing Shop (WorldConfig.Hub.SkyTree, Hub.luau buildSkyTree)
-- and the one place every ShopConfig ladder is bought (the Shop lost its Upgrades tab, so Bag Size and Pen Space were
-- on sale nowhere). Storyboard: qa/canvas/13-upgrade-hut/v1-storyboard.html (tools/upgrade_hut_board.py).
-- The tree is presentation only. Costs, effects and level counts are ShopConfig's, every buy is HubAction "BuyLevel"
-- { Key } checked by the server (HubServer), and no upgrade waits on another.
-- v2 (Day 24, owner: "The tree is way too linear ... Make it in the TSR style of UI. Have the 3D side panel look too"):
-- a radial tree on the Pets screen's TSR chassis with the tilted 3D stat card (Kit.card3D) beside it.
-- v3 (Day 25, owner: "The sky tree screen isnt expanded enough, there arent enough upgrades and it looks too small. It
-- should have ~50 upgrades by the end"): every one of the 49 ladder levels is its own node on a big tree that pans.
--   Window: nearly the whole screen (Window.Size), the 3D card beside the panel. The panel is a viewport onto the tree:
--   drag (mouse or touch) or the mouse wheel pans it (Shift + wheel sideways), Ctrl + wheel or a pinch zooms it within
--   limits, a gamepad's selection pulls its node into view. It opens on the levels the player can buy next.
--   The tree (laid out once in units, LAYOUT, then drawn at u px a unit): a gold hub at the root shows every level owned
--   of every level there is; three boughs in the group colours (PENS green, WINGS blue, PETS violet) fork into the five
--   upgrade tiles (a TSR tile with the icon, a level chip and a name plate). From each tile a limb runs out through the
--   upgrade's milestones, big nodes at every 5th level and at the top; the four levels before each milestone sit on a
--   side twig that leaves the limb and curls back into the milestone, the twigs alternating sides like leaves (the
--   hub-and-satellite clusters of Path of Exile's radial tree). Nodes: owned (lit in the group colour), the next level
--   (white in a coloured ring, pulsing, its price beside it: lime when affordable, red when short, slate FULL), locked
--   (frosted) and far locked (more than four levels past the next one: fogged). A maxed upgrade's top is a gold star.
--   A tap on a node puts that level on the 3D card: its name, group, level, value now > after and the button (lime BUY
--   with the price for the next level, NEED $X MORE, BUY LV n FIRST for a locked one, OWNED, MAXED). A tap on a tile
--   picks its next level. After a buy the card follows to the next level at once, so a quick second press never buys
--   at a price the card did not show. Tiles, tags, words and buttons are the shared TSR kit (ScreenKit).
--   Opening (Part B): the hub pops, the boughs grow, then PENS, WINGS and PETS grow their tiles and every level node in
--   order along its branch, then the card turns in. Every buy (Part C, never blocking the next press): BUY squashes and
--   the money counts down, a light runs from the hub along the bough and the limb to the node, the node lights up and
--   blooms (pop, rays, a ring, feathers, a small shake) and its new value counts up beside it, then the next level wakes
--   with its price. The last level (Part D) turns the top into a gold star with "<NAME> MAXED!".
--   Part E, the world beat (the owner's cutscene standard: the hero acts on a buy): the window slides aside, the hero
--   lays a hand on the trunk's rune, a light climbs to the bought upgrade's bough on the hut and that bough flashes in its
--   colour (about 1.5 s, skippable), then the window slides back and plays the bloom. As with every Cinematics scene, a
--   repeat under 25 s, Reduced Motion and AutoTest take the brief form: the window stays and plays the whole buy itself.
--   Reduced Motion: no growth, travel, bloom, glide or beat; the states change in place.
--   SkyTreeScreen.Arrive(ctx, open): the hut's prompt (WorldBillboards). Part A, a short Cinematics scene at the tree:
--   the hero turns to the trunk and looks up, raises a hand to the rune, the light climbs the trunk to the crown, then
--   the screen opens. Its brief form (Reduced Motion, a repeat within 25 s, no room for the camera) opens it at once.
--   SkyTreeScreen.Quiet(): true for a few seconds after a Sky Tree buy; HUDController then shows no toast and no
--   screen flash for it (the tree shows the buy itself).
-- v3b (phone first, "it looks too small"): the viewport is the whole panel (it ran inside the padded body) and fades
--   softly into the panel at its edges. On touch a unit is the smallest size from 36 px at which no two 44 px taps
--   overlap. A phone has no card beside the panel: the card is a drawer that slides in when a node or tile is tapped
--   (the viewport narrows beside it) and away on a tap on the bare tree, and the view opens where it shows the most
--   levels around the selected one. The view may run past the tree's edge so a far node can be centred; the card's
--   level row is the upgrade's progress (levels owned) for any node; PETS is a lighter lilac with a near-black rim.
-- v4 (owner: "make it a hover / drag type tree so you can zoom out and zoom in aswell as pan so we can add more later
--   too"): the tree works like a map. The mouse wheel zooms about the cursor, a drag pans with a little fling on release
--   and a rubber band past the tree's range, two fingers pinch, and every zoom glides. Zoom out, zoom in and the whole
--   tree are TSR buttons in the top bar beside the X; all the way out the whole tree fits on any screen. Zoomed out the
--   small words (prices, level numbers, plates, chips) go and each upgrade's name stands big over its branch; on touch,
--   where the nodes are under a 44 px tap, a tap zooms in toward its spot. On a PC the node under the mouse lifts, a
--   small card beside it shows its name, level, cost and change, and the path from the hub lights up gold. Room for
--   more: every ShopConfig ladder is a branch (ROWS is only the layout table), and a ladder with no tuned spot, or
--   tuned spots that no longer fit, get the automatic layout (autoSpots), checked for overlaps and crossing links.
-- Studio QA seams (tools/sky_tree_shots.py), LocalPlayer attributes: QASkyTreeBuy = a ladder key presses BUY on its next
-- level; QASkyTreeFocus = "<Key>:<level>" selects that node and glides the view to it ("all": the whole tree, as the fit
-- button); v4: QASkyTreeHover = "<Key>:<level>" lifts that node as the mouse does; QASkyTreeTap = "x,y" (viewport px) is
-- a finger's tap on the bare tree; QASkyTreeBench = any text runs about 300 frames of pan and zoom (the Tree's Bench
-- attribute gets the frame rate); QASkyTreeTest = "big" (read when the window opens) draws a made-up tree of 100 levels
-- in place of the real one; QASkyTreeBeatHold = seconds the world beat holds on its flash (so a capture lands on it).
-- Read only: QASkyTreeBeatEnd = os.clock() when the last world beat ended; the Tree's attributes Layout (sizes, faults),
-- View (pan, zoom) and Anchor (v4: how far the point under the cursor moved through the last wheel zoom); each node's
-- attribute State.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local SkyTreeScreen = {}
-- the Pets screen's chassis: a TSR panel (the tree) and the tilted 3D card beside it, as tall as the window. v3: the
-- whole width (ScreenManager fits the panel beside the card) and 0.8 of the height under the title bar
-- v3b: no card beside the panel on a phone (Side.Phone = false): the tree takes the whole window there and the card
-- is a drawer inside the panel that slides in when a node is tapped
SkyTreeScreen.Window = { Look = "TSR", Size = { 0.97, 0.8 }, Side = { Aspect = Kit.CARD3D.Aspect, Phone = false } }

local C = UITheme.Colors
local rgb = Color3.fromRGB
local GOLD = rgb(255, 210, 63)
local GOLD_PAIR = { rgb(255, 240, 150), rgb(255, 170, 25) }
local GOLD_EDGE = rgb(122, 61, 0)
local FROST = { rgb(255, 255, 255), rgb(212, 228, 255) }
local FROST_EDGE = rgb(112, 140, 184)
local INK = Kit.INK or rgb(0, 53, 70)
local LIGHT = rgb(255, 214, 90) -- the rune's light on the hut (Parts A and E)
-- the three groups in the hut prop's colours (tools/art/hub_shops.py HubSkyTree). Fork = { angle, distance } of the
-- bough's fork gem from the hub (degrees counter-clockwise from the right, units), Pair = a lit node, Deep = its edge,
-- Tone = the rarity whose TSR tile tone the tiles borrow (Kit.tsrTone: Uncommon green, Rare blue, Epic violet)
local GROUPS = {
	Pens = { Name = "PENS", Fork = { 150, 3.6 }, Pair = { rgb(165, 255, 150), rgb(36, 184, 70) }, Deep = rgb(12, 88, 34), Tone = "Uncommon" },
	Wings = { Name = "WINGS", Fork = { 90, 3.3 }, Pair = { rgb(150, 240, 255), rgb(24, 146, 238) }, Deep = rgb(6, 60, 146), Tone = "Rare" },
	-- v3b: lighter lilac with a near-black violet rim, so PETS stands out on the purple slab panel (it was violet on violet)
	Pets = { Name = "PETS", Fork = { 30, 3.6 }, Pair = { rgb(246, 226, 255), rgb(178, 112, 250) }, Deep = rgb(38, 6, 88), Tone = "Epic" },
}
local GROUP_ORDER = { "Pens", "Wings", "Pets" } -- round the hub from the left
-- the upgrades' layout table. Tile = the tile's place (units, y down, the hub at 0, 0), Limb = the limb's direction out
-- of it (degrees), Bend = how far it turns at each milestone, Side = the side of the limb the first twig curls to (+1 =
-- left of the limb's direction). Tuned in a prototype (0 overlaps, 0 tap conflicts at 44 px a unit, a price spot for
-- every node); LAYOUT below repeats those checks and the Tree's Layout attribute counts any fault.
-- v4: the branches come from the data (branchesOf): every ShopConfig ladder is one, in this table's order first. A
-- ladder the table does not list still gets a branch (its word from its Name, its group and words from its own Group
-- and Does, else PETS), and then the whole tree takes the automatic layout (layoutTree).
local ROWS = {
	{ Key = "Space", Label = "SPACE", Group = "Pens", Tile = Vector2.new(-6, -0.2), Limb = 200, Bend = 0, Side = 1, Does = "One more space in your pen" },
	{ Key = "Income", Label = "INCOME", Group = "Pens", Tile = Vector2.new(-8, -4.6), Limb = 150, Bend = 12, Side = -1, Does = "Multiplies everything your pen earns" },
	{ Key = "Training", Label = "TAILWIND", Group = "Wings", Tile = Vector2.new(0, -5.8), Limb = 90, Bend = 0, Side = 1, Does = "Wing Power a second while you train" },
	{ Key = "Luck", Label = "LUCK", Group = "Pets", Tile = Vector2.new(8, -4.6), Limb = 30, Bend = -12, Side = 1, Does = "Better odds of rare pets" },
	{ Key = "Bag", Label = "BAG", Group = "Pets", Tile = Vector2.new(6, -0.2), Limb = -20, Bend = 0, Side = 1, Does = "Pets your bag can carry" },
}
local function branchesOf(ladders, rows)
	local byKey, out, listed = {}, {}, {}
	for _, l in ladders do
		byKey[l.Key] = l
	end
	for _, r in rows do
		local l = byKey[r.Key]
		if l and not listed[r.Key] then
			listed[r.Key] = true
			table.insert(out, { Key = r.Key, Label = r.Label, Group = r.Group, Does = r.Does, Tile = r.Tile, Limb = r.Limb, Bend = r.Bend, Side = r.Side, Ladder = l })
		end
	end
	for _, l in ladders do
		if not listed[l.Key] then
			listed[l.Key] = true
			local g = if GROUPS[l.Group] then l.Group else "Pets"
			table.insert(out, { Key = l.Key, Label = string.upper(l.Name or l.Key), Group = g, Does = l.Does or "", Ladder = l })
		end
	end
	return out
end
local TWIGS = branchesOf(ShopConfig.Ladders, ROWS)
local BY_KEY = {}
for _, t in TWIGS do
	BY_KEY[t.Key] = t
end
-- Studio test only: the made-up ladders of a test tree (testBranches), never saved or sold
local TEST_LADDERS = {}

-- the TSR kit (ScreenKit / UITheme, commit 410a47e): tags, text inks, tiles and buttons as on the Pets screen
local tag = Kit.tsrPill
local paintTag = Kit.tsrPillPaint
local function style(label, s)
	Kit.textStyle(label, s)
	return label
end

local function calm()
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

local function sfx(key, opts)
	local st = Kit.State()
	if st and st.PlaySfx then
		pcall(st.PlaySfx, key, opts)
	end
end

local function levels()
	local p = Kit.Profile()
	return if p and type(p.Levels) == "table" then p.Levels else {}
end

-- the level owned (ShopConfig.LadderValue's count, for any ladder of the tree: v4's test trees have made-up ones)
local function levelOf(key, lv)
	local l = ShopConfig.LadderByKey[key] or TEST_LADDERS[key]
	local n = if type(lv) == "table" then tonumber(lv[key]) or 0 else 0
	return math.clamp(math.floor(n), 0, if l then #l.Costs else 0)
end

-- a ladder value as the card shows it; a count-up passes in-between values, so the whole-number ladders stay whole
local function valueText(key, v)
	if key == "Bag" or key == "Space" then
		v = math.floor(v + 0.5)
	end
	return ShopConfig.LadderText(key, v)
end

local function cashText(n)
	return "$" .. UITheme.fmtShort(n)
end

-- Pen Space is refused by the server once the pen is already full size (HubServer BuyLevel)
local function penFull(lv)
	return levelOf("Space", lv) == 0 and Kit.Num("MaxPedestals", 4) >= WorldConfig.PEDESTALS_PER_PLOT
end

local function ease(u)
	return 1 - (1 - u) ^ 3
end

-- v4: a rubber band. x past [lo, hi] comes out ever less far past it and never d past it; unband undoes it
local function band(x, lo, hi, d)
	if x < lo then
		return lo - (1 - 1 / ((lo - x) * 0.55 / d + 1)) * d
	elseif x > hi then
		return hi + (1 - 1 / ((x - hi) * 0.55 / d + 1)) * d
	end
	return x
end
local function unband(y, lo, hi, d)
	if y < lo then
		return lo - (1 / (1 - math.min((lo - y) / d, 0.999)) - 1) * d / 0.55
	elseif y > hi then
		return hi + (1 / (1 - math.min((y - hi) / d, 0.999)) - 1) * d / 0.55
	end
	return y
end

-- boxes are { X, Y, W, H }, centred
local function touches(a, b, pad)
	pad = pad or 0
	return math.abs(a.X - b.X) * 2 < a.W + b.W + 2 * pad and math.abs(a.Y - b.Y) * 2 < a.H + b.H + 2 * pad
end

local function pol(deg, r) -- a step of r units at deg (counter-clockwise from the right) with y down
	local a = math.rad(deg)
	return Vector2.new(r * math.cos(a), -r * math.sin(a))
end

local function sq(p, w, h)
	return { X = p.X, Y = p.Y, W = w, H = h or w }
end

------------------------------------------------------------------------------------------------------- the layout
-- In units (a small node is 1 wide), y down, the hub at (0, 0); worked out once. Per upgrade, in tiers of five levels:
-- the tier's milestone sits on the limb D (+ First for the first tier) out of the tile or the last milestone, and its
-- small levels lie evenly on a curve that bulges W to one side of the limb (a tier of fewer levels: shorter and
-- flatter). Every node gets a free spot for its price pill (tried below it, above it, then round it). Returns { Forks,
-- Tiles, Plates, Nodes[key][level] = { P, S, Big, Tier, Pill }, Limbs[key][milestone] = { from, to }, Box, Faults }.
-- v4: built from the branches and a spot for each (spots[key] = { Tile, Limb, Bend, Side, PlateUp }; forks[group] = the
-- fork gem's place). A fault is also a bough, twig, limb or link that runs over a piece of another branch or crosses
-- another branch's links (its own pieces sit on it by design: the plate over the twig, the nodes over their limb).
-- quick = stop at the first fault (the automatic layout's search).
local U = { Small = 1, Big = 1.5, Tile = 2.3, Hub = 3, Gem = 0.8, Gap = 0.36, Stem = 1.1, D = 5, W = 3, First = 0.6, PillW = 1.9, PillH = 0.56, PlateH = 0.62, Margin = 0.8 }
local THICK = { Bough = 0.55, Twig = 0.38, Limb = 0.42, Link = 0.2, Rim = 0.07 } -- the links' thickness and rim (units)

local function segDist(p, a, b) -- from the point p to the segment a-b
	local ab = b - a
	local l2 = ab:Dot(ab)
	local t = if l2 > 1e-9 then math.clamp((p - a):Dot(ab) / l2, 0, 1) else 0
	return (a + ab * t - p).Magnitude
end

-- the segment a-b meets the box (sq) grown by e on every side (Liang-Barsky clipping)
local function segBox(a, b, box, e)
	local t0, t1 = 0, 1
	local function clip(p, q)
		if math.abs(p) < 1e-12 then
			return q >= 0
		end
		local r = q / p
		if p < 0 then
			t0 = math.max(t0, r)
		else
			t1 = math.min(t1, r)
		end
		return t0 <= t1
	end
	local dx, dy = b.X - a.X, b.Y - a.Y
	local hw, hh = box.W / 2 + e, box.H / 2 + e
	return clip(-dx, a.X - (box.X - hw)) and clip(dx, box.X + hw - a.X) and clip(-dy, a.Y - (box.Y - hh)) and clip(dy, box.Y + hh - a.Y)
end

-- the segments a-b and c-d cross, or come closer than gap
local function segsMeet(a, b, c, d, gap)
	local r, s = b - a, d - c
	local den = r.X * s.Y - r.Y * s.X
	if math.abs(den) > 1e-9 then
		local ca = c - a
		local t, v = (ca.X * s.Y - ca.Y * s.X) / den, (ca.X * r.Y - ca.Y * r.X) / den
		if t >= 0 and t <= 1 and v >= 0 and v <= 1 then
			return true
		end
	end
	return math.min(segDist(a, c, d), segDist(b, c, d), segDist(c, a, b), segDist(d, a, b)) < gap
end

local function buildLayout(branches, spots, forks, quick)
	local L = { Forks = forks, Tiles = {}, Plates = {}, Nodes = {}, Limbs = {}, Faults = {} }
	local statics = { { Name = "hub", B = sq(Vector2.zero, U.Hub), Owner = "hub" } }
	local segs = {}
	for name, f in forks do
		table.insert(statics, { Name = "gem" .. name, B = sq(f, U.Gem), Owner = name })
		table.insert(segs, { Name = "bough" .. name, Owner = name, A = Vector2.zero, B = f, Th = THICK.Bough })
	end
	for _, t in branches do
		local sp = spots[t.Key]
		local key, mx, tile = t.Key, #t.Ladder.Costs, sp.Tile
		L.Tiles[key] = tile
		local plateY = U.Tile / 2 + U.PlateH / 2 + 0.08
		L.Plates[key] = sq(tile + Vector2.new(0, if sp.PlateUp then -plateY else plateY), math.max(2.6, 0.3844 * #t.Label + 0.6), U.PlateH)
		table.insert(statics, { Name = "tile" .. key, B = sq(tile, U.Tile), Owner = key })
		table.insert(statics, { Name = "plate" .. key, B = L.Plates[key], Owner = key })
		table.insert(segs, { Name = "twig" .. key, Owner = key, Group = t.Group, A = forks[t.Group], B = tile, Th = THICK.Twig })
		local nodes, limbs = {}, {}
		L.Nodes[key], L.Limbs[key] = nodes, limbs
		local A, sA, level, k = tile, U.Tile, 1, 0
		while level <= mx do
			local top = math.min(level + 4, mx)
			local n = top - level -- the small levels before this tier's milestone
			local a = sp.Limb + sp.Bend * k
			local B
			if n == 0 then -- a lone level (Pen Space): one big node on a short stem
				B = A + pol(a, sA / 2 + U.Stem + U.Big / 2)
			else
				B = A + pol(a, (if n == 4 then U.D else U.D * (0.55 + 0.11 * n)) + (if k == 0 then U.First else 0) + (sA - U.Big) / 4)
				local side = if k % 2 == 0 then sp.Side else -sp.Side
				local bulge = A:Lerp(B, 0.5) + pol(a + 90 * side, 2 * (if n == 4 then U.W else U.W * (0.5 + 0.12 * n)))
				local pts, cum = {}, {}
				for i = 0, 200 do
					local s = i / 200
					pts[i + 1] = A * ((1 - s) ^ 2) + bulge * (2 * (1 - s) * s) + B * (s * s)
					cum[i + 1] = if i == 0 then 0 else cum[i] + (pts[i + 1] - pts[i]).Magnitude
				end
				-- the stretch of the curve clear of the tier's two ends, shared out evenly
				local i0, i1 = 1, #pts
				while i0 < #pts and touches(sq(pts[i0], U.Small), sq(A, sA), U.Gap) do
					i0 += 1
				end
				while i1 > 1 and touches(sq(pts[i1], U.Small), sq(B, U.Big), U.Gap + 0.06) do
					i1 -= 1
				end
				local j = i0
				for m = 0, n - 1 do
					local s = cum[i0] + (cum[i1] - cum[i0]) * (if n > 1 then m / (n - 1) else 0.5)
					while j < i1 and cum[j] < s do
						j += 1
					end
					nodes[level + m] = { P = pts[j], S = U.Small, Tier = k + 1 }
				end
				limbs[top] = { A, B }
				table.insert(segs, { Name = key .. "limb" .. top, Owner = key, A = A, B = B, Th = THICK.Limb })
			end
			nodes[top] = { P = B, S = U.Big, Big = true, Tier = k + 1 }
			A, sA, level, k = B, U.Big, top + 1, k + 1
		end
		assert(#nodes == mx, "SkyTree: a node for every level of " .. key)
		for lvl, nd in nodes do
			table.insert(statics, { Name = key .. lvl, B = sq(nd.P, nd.S), Round = true, Owner = key })
			table.insert(segs, { Name = key .. "link" .. lvl, Owner = key, A = if lvl == 1 then tile else nodes[lvl - 1].P, B = nd.P, Th = THICK.Link })
		end
	end
	local function fault(s)
		table.insert(L.Faults, s)
		return quick == true
	end
	-- faults: two nodes closer than their circles and a gap, or any other two pieces that overlap
	for i, a in statics do
		for j = i + 1, #statics do
			local b = statics[j]
			local bad = if a.Round and b.Round
				then (Vector2.new(a.B.X, a.B.Y) - Vector2.new(b.B.X, b.B.Y)).Magnitude < (a.B.W + b.B.W) / 2 + 0.28
				else touches(a.B, b.B, 0.04)
			if bad and fault(a.Name .. "/" .. b.Name) then
				return L
			end
		end
	end
	-- v4: a bough, twig, limb or link over a piece of another branch (a bough starts on the hub, a twig on its gem)
	for _, s in segs do
		for _, st in statics do
			if st.Owner ~= s.Owner and st.Owner ~= s.Group and not (st.Owner == "hub" and forks[s.Owner]) then
				local hit = if st.Round
					then segDist(Vector2.new(st.B.X, st.B.Y), s.A, s.B) < st.B.W / 2 + s.Th / 2 + 0.06
					else segBox(s.A, s.B, st.B, s.Th / 2 + 0.04)
				if hit and fault("x" .. s.Name .. "/" .. st.Name) then
					return L
				end
			end
		end
	end
	-- v4: links of two branches that cross or touch (a group's bough and twigs share their fork)
	for i, a in segs do
		for j = i + 1, #segs do
			local b = segs[j]
			if a.Owner ~= b.Owner and a.Owner ~= b.Group and b.Owner ~= a.Group then
				local shared = (a.A - b.A).Magnitude < 1e-6 or (a.A - b.B).Magnitude < 1e-6 or (a.B - b.A).Magnitude < 1e-6 or (a.B - b.B).Magnitude < 1e-6
				if not shared and segsMeet(a.A, a.B, b.A, b.B, (a.Th + b.Th) / 2 + 2 * THICK.Rim) and fault("x" .. a.Name .. "/" .. b.Name) then
					return L
				end
			end
		end
	end
	local DIRS = { 0, 180, 90, -90, 45, -45, 135, -135, 22, -22, 158, -158, 67, -67, 112, -112 } -- from straight down
	for key, nodes in L.Nodes do
		for lvl, nd in nodes do
			local own = sq(nd.P, nd.S)
			for _, dd in DIRS do
				local dir, c = pol(-90 + dd, 1), nd.P
				for r = 0.4, 3.5, 0.05 do
					c = nd.P + dir * r
					if not touches(sq(c, U.PillW, U.PillH), own, 0.06) then
						break
					end
				end
				local b, free = sq(c, U.PillW, U.PillH), true
				for _, s in statics do
					if s.Name ~= key .. lvl and touches(b, s.B, 0.05) then
						free = false
						break
					end
				end
				if free then
					nd.Pill = c
					break
				end
			end
			if not nd.Pill then
				if fault("pill " .. key .. lvl) then
					return L
				end
				nd.Pill = nd.P + Vector2.new(0, (nd.S + U.PillH) / 2 + 0.1)
			end
		end
	end
	local x0, y0, x1, y1 = math.huge, math.huge, -math.huge, -math.huge
	local function grow(b)
		x0, y0 = math.min(x0, b.X - b.W / 2), math.min(y0, b.Y - b.H / 2)
		x1, y1 = math.max(x1, b.X + b.W / 2), math.max(y1, b.Y + b.H / 2)
	end
	for _, s in statics do
		grow(s.B)
	end
	for _, nodes in L.Nodes do
		for _, nd in nodes do
			grow(sq(nd.Pill, U.PillW, U.PillH))
		end
	end
	L.Box = { x0 - U.Margin, y0 - U.Margin, x1 + U.Margin, y1 + U.Margin }
	return L
end

-- v4: the automatic layout. The branches go round the hub in group order (a wider gap between groups) over a fan that
-- opens as their number grows, each tile R units out with its limb straight on outward; the first twig curls away from
-- the tile's plate (the plate sits on the hub's side of the tile). R grows until nothing overlaps (layoutTree).
local function autoSpots(branches, R)
	local order = {}
	for _, g in GROUP_ORDER do
		for _, t in branches do
			if t.Group == g then
				table.insert(order, t)
			end
		end
	end
	local at, s = {}, 0
	for i, t in order do
		if i > 1 then
			s += if t.Group == order[i - 1].Group then 1 else 1.4
		end
		at[i] = s
	end
	local span = math.min(320, 200 + 25 * math.max(0, #order - 5))
	local spots, sums = {}, {}
	for i, t in order do
		local a = 90 + (if s > 0 then span / 2 - span * at[i] / s else 0)
		local up = math.sin(math.rad(a)) < -0.2 -- a limb that points down has its plate above the tile
		local ny = -math.cos(math.rad(a)) -- the y of the side a first twig with Side +1 curls to
		local side = if (up and ny < -0.3) or (not up and ny > 0.3) then -1 else 1
		spots[t.Key] = { Tile = pol(a, R), Limb = a, Bend = 0, Side = side, PlateUp = up }
		sums[t.Group] = (sums[t.Group] or Vector2.zero) + pol(a, 1)
	end
	local forks = {}
	for g, v in sums do
		forks[g] = pol(math.deg(math.atan2(-v.Y, v.X)), math.min(3.6, R * 0.55))
	end
	return spots, forks
end

-- the layout of a tree: its tuned spots when every branch has one and they fit, else the automatic one, moved out from
-- the hub until it has no fault (L.Auto = how far out its tiles sit)
local function layoutTree(branches)
	local tuned = #branches > 0
	local spots, forks = {}, {}
	for _, t in branches do
		if not (t.Tile and t.Limb) then
			tuned = false
			break
		end
		spots[t.Key] = { Tile = t.Tile, Limb = t.Limb, Bend = t.Bend or 0, Side = t.Side or 1 }
		local f = GROUPS[t.Group].Fork
		forks[t.Group] = pol(f[1], f[2])
	end
	if tuned then
		local L = buildLayout(branches, spots, forks, false)
		if #L.Faults == 0 then
			return L
		end
	end
	local R = 5.5
	for _ = 1, 40 do
		local s, f = autoSpots(branches, R)
		if #buildLayout(branches, s, f, true).Faults == 0 then
			break
		end
		R += 0.75
	end
	local s, f = autoSpots(branches, R)
	local L = buildLayout(branches, s, f, false)
	L.Auto = R
	return L
end
local LAYOUT = layoutTree(TWIGS)
SkyTreeScreen.Layout, SkyTreeScreen.LayoutTree = LAYOUT, layoutTree -- Studio QA reads them
function SkyTreeScreen.BranchesOf(ladders) -- Studio QA: a tree of these ladders, as the screen would draw it
	return branchesOf(ladders, ROWS)
end

-- Studio test only (QASkyTreeTest = "big", tools/sky_tree_shots.py): a made-up tree of 100 levels on eight branches,
-- about twice the real one. Its ladders are data only, like a new ShopConfig ladder with no row in ROWS (group and
-- words on the ladder): they go through the same branchesOf and layoutTree and are never saved or sold.
local function testBranches()
	local list = {}
	for i, s in { { "Pens", 15 }, { "Pens", 10 }, { "Pens", 5 }, { "Wings", 20 }, { "Wings", 15 }, { "Pets", 15 }, { "Pets", 12 }, { "Pets", 8 } } do
		local l = { Key = "Test" .. i, Name = "Branch " .. i, Icon = "icon_star", Group = s[1], Does = "A made-up branch (layout test)", Costs = {}, Values = { 1 } }
		for n = 1, s[2] do
			l.Costs[n] = math.floor(150 * 2.4 ^ n)
			l.Values[n + 1] = n + 1
		end
		TEST_LADDERS[l.Key] = l
		table.insert(list, l)
	end
	return branchesOf(list, {})
end
SkyTreeScreen.TestBranches = testBranches -- Studio QA reads it

-- how many ladders still have a level to buy, and how many of those the player can buy now (the hut's sign)
function SkyTreeScreen.Ready(lv, cash)
	local ready, left = 0, 0
	for _, l in ShopConfig.Ladders do
		local _, _, cost = ShopConfig.LadderValue(l.Key, lv)
		if cost and not (l.Key == "Space" and penFull(lv)) then
			left += 1
			if cash >= cost then
				ready += 1
			end
		end
	end
	return ready, left
end

-- an invisible tap area (a TextButton with no text: TextScaled does not apply)
local function hitButton(parent, name, pos, size, z)
	local b = Instance.new("TextButton")
	b.Name = name
	b.AnchorPoint = Vector2.new(0.5, 0.5)
	b.Position = pos
	b.Size = size
	b.BackgroundTransparency = 1
	b.BorderSizePixel = 0
	b.Text = ""
	b.AutoButtonColor = false
	b.ZIndex = z
	b.Parent = parent
	return b
end

-- Part E's hand-off (defined further down): a Sky Tree buy lets the HUD stay quiet, and the window that asked for a
-- world beat waits for it here
local quietUntil = 0
local buyWaiting = nil -- { Alive = fn, Resume = fn }: the window that asked for the beat
local lastBeat = -100
local BEAT_REPEAT = 25 -- Cinematics' REPEAT_BRIEF: a second beat inside it would play the brief form anyway
local registerBuy -- forward (Part E)

function SkyTreeScreen.Quiet()
	return os.clock() < quietUntil
end

local function cineModule()
	local ok, m = pcall(function()
		return require(script.Parent.Parent:WaitForChild("Cinematics", 2))
	end)
	return if ok and type(m) == "table" and type(m.Request) == "function" and type(m.Register) == "function" then m else nil
end

-- the brief form's rules, read before the window slides away (Reduced Motion, AutoTest, a beat under 25 s ago)
local function beatAllowed()
	local lp = Players.LocalPlayer
	local st = Kit.State()
	if calm() or not st or (type(st.Settings) == "table" and st.Settings.ReducedMotion == true) then
		return false
	end
	local at = lp:GetAttribute("AutoTest")
	if type(at) == "string" and at ~= "" then
		return false
	end
	local fresh = RunService:IsStudio() and lp:GetAttribute("QACineFresh") == true
	return fresh or os.clock() - lastBeat >= BEAT_REPEAT
end

function SkyTreeScreen.Build(body, args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local alive = true
	bag.add(function()
		alive = false
	end)
	local z0 = body.ZIndex
	local lp = Players.LocalPlayer
	args = if type(args) == "table" then args else {}
	-- { Key, Level }: the window is back from the buy beat (Part E) to finish that buy
	local ret = if type(args.Return) == "table" and BY_KEY[args.Return.Key] and tonumber(args.Return.Level) then args.Return else nil
	-- v4: the tree drawn (TW, its branches; LAY, their layout) and the levels it shows. Studio QA (QASkyTreeTest =
	-- "big", read as the window opens) draws testBranches' made-up tree of 100 levels instead; it buys nothing
	local TW, LAY, testLv = TWIGS, LAYOUT, nil
	if RunService:IsStudio() and lp:GetAttribute("QASkyTreeTest") == "big" then
		TW = testBranches()
		LAY = layoutTree(TW)
		testLv = {}
		for i, t in TW do
			testLv[t.Key] = math.min(({ 7, 10, 2, 12, 0, 15, 4, 1 })[i] or 0, #t.Ladder.Costs)
		end
		ret = nil
	end
	local function lvNow()
		return testLv or levels()
	end

	------------------------------------------------------------------------------------- the viewport and the canvas
	-- the panel is a window onto the tree. A ScrollingFrame clips it (and tells the UI probe that its content runs past
	-- the screen by design); the scrolling is ours (drag, wheel, pinch), so the canvas inside is moved and sized by hand.
	-- v3b (owner: "it looks too small"): the viewport is the whole panel, not only ScreenManager's padded body. Its
	-- sides and foot run to the panel's rim, its top to just under the X that hangs over the panel's corner (the title's
	-- lower half lies over the tree there). Px of the body (Dims), so the window's opening pop does not matter.
	local bw, bh0 = math.max(d.W, 1), math.max(d.H, 1)
	local pad = math.max(0, ((d.PW or bw) - bw) / 2) -- ScreenManager's padding round the body
	local tsrBar = d.HH ~= nil and not d.Full
	local raise = if tsrBar then 0.64 * d.HH else 0 -- how far the TSR panel grows up under the title bar
	-- clear of the panel's inner bevel line and of its rounded corners (UICorner 0.04 of the panel's shorter side)
	local RIM_PX = math.max(5, 0.3 * 0.04 * math.min(d.PW or bw, (d.PH or bh0) + raise) + 1)
	local topIn = if tsrBar then math.max(RIM_PX, 0.48 * d.HH + 5) else RIM_PX -- the X's foot (<= 0.96 of the bar, turned) + 2 px
	local treeX0, treeY0 = RIM_PX - pad, topIn - raise - pad -- the viewport's top left corner on the body (px)
	local fullW = math.max(bw + 2 * (pad - RIM_PX), 1)
	local Vw, Vh = fullW, math.max(bh0 + 2 * pad + raise - topIn - RIM_PX, 1)
	local tree = Instance.new("ScrollingFrame")
	local treeAt, placeFades
	local function placeTree() -- the viewport on the body: its left, top and foot stay, its width is Vw
		tree.Size = UDim2.fromScale(Vw / bw, Vh / bh0)
		tree.Position = UDim2.fromScale((treeX0 + Vw / 2) / bw, (treeY0 + Vh / 2) / bh0)
		treeAt = tree.Position
		if placeFades then
			placeFades()
		end
	end
	tree.Name = "Tree"
	tree.AnchorPoint = Vector2.new(0.5, 0.5)
	placeTree()
	tree.BackgroundTransparency = 1
	tree.BorderSizePixel = 0
	tree.ScrollingEnabled = false
	tree.ScrollBarThickness = 0
	tree.CanvasSize = UDim2.fromScale(1, 1)
	tree.ElasticBehavior = Enum.ElasticBehavior.Never
	tree.ClipsDescendants = true
	tree.Active = true -- a drag on the tree pans it, never the camera behind the window
	tree.ZIndex = z0 + 1
	tree.Parent = body
	local canvas = UITheme.frame(tree, { Name = "Canvas", Transparency = 1, ZIndex = tree.ZIndex + 1 })
	local zt = canvas.ZIndex
	local Bx = LAY.Box
	local CW, CH = Bx[3] - Bx[1], Bx[4] - Bx[2]
	local mid = Vector2.new((Bx[1] + Bx[3]) / 2, (Bx[2] + Bx[4]) / 2)
	local function at(p)
		return UDim2.fromScale((p.X - Bx[1]) / CW, (p.Y - Bx[2]) / CH)
	end
	local function sz(w, h)
		return UDim2.fromScale(w / CW, (h or w) / CH)
	end
	-- px a unit at zoom 1: about 18 units down the panel. On touch every tap is 44 px at least; v3b packs the tree as
	-- tight as that allows, so a phone sees more of it: the smallest unit from 36 px at which no two taps overlap by more
	-- than 4 px both ways (the UI probe's tap-conflict rule)
	local TAP = 44.5 -- a whole 44 px after the canvas's scale chain rounds it
	local function tapsClear(px)
		local taps = {}
		for key, lay in LAY.Nodes do
			table.insert(taps, { LAY.Tiles[key], math.max(U.Tile * px, TAP) })
			for _, nd in lay do
				table.insert(taps, { nd.P, math.max(nd.S * px, TAP) })
			end
		end
		for i = 1, #taps do
			for j = i + 1, #taps do
				local a, b = taps[i], taps[j]
				local reach = (a[2] + b[2]) / 2 - 4
				if math.abs(a[1].X - b[1].X) * px < reach and math.abs(a[1].Y - b[1].Y) * px < reach then
					return false
				end
			end
		end
		return true
	end
	local u = math.clamp(Vh / 18, 30, 64)
	if d.Touch then
		local tight = 44
		for px = 36, 43 do
			if tapsClear(px) then
				tight = px
				break
			end
		end
		u = math.max(tight, Vh / 18)
	end
	local hitU = if d.Touch then TAP / u else 0
	local view = { X = Vw / 2, Y = Vh / 2, Z = 1 } -- the canvas's centre in the viewport (px) and the zoom
	local Z_MAX = 1.6
	local fadePx = u * (if d.Phone then 0.45 else 0.75) -- the soft edge's width (the fades below)
	-- v4: all the way out the whole tree fits inside the soft edges, on any screen (v3 stopped at 0.45, which left most
	-- of it off a phone); a tree smaller than the view is never blown up past 1
	local function zFit()
		return math.max(0.05, math.min(1, (Vw - 2 * fadePx) / (CW * u), (Vh - 2 * fadePx) / (CH * u)))
	end
	-- on touch the tap areas are 44 px from this zoom up (u was picked so that they are clear of each other there)
	local zPick = 1
	-- where the canvas's centre may be (px). v3b let the canvas's edge run in to the viewport's middle so a far node can
	-- be centred; v4 eases that slack off as the view zooms out, so all the way out the tree sits in the middle
	local function range(z)
		local w, h = CW * u * z, CH * u * z
		local zf = zFit()
		local k = math.clamp((z - zf) / math.max(zf * 0.6, 0.12), 0, 1)
		local x0, x1 = Vw - w / 2 - k * Vw / 2, w / 2 + k * Vw / 2
		local y0, y1 = Vh - h / 2 - k * Vh / 2, h / 2 + k * Vh / 2
		if x0 > x1 then
			x0, x1 = Vw / 2, Vw / 2
		end
		if y0 > y1 then
			y0, y1 = Vh / 2, Vh / 2
		end
		return x0, x1, y0, y1
	end
	local onView = nil -- what follows the view (set further down): the words by zoom, the names, the hover card, the taps
	-- soft = a drag's rubber band may hold the canvas past its range (the frame step springs it back after the release)
	local function applyView(soft)
		if not soft then
			local x0, x1, y0, y1 = range(view.Z)
			view.X, view.Y = math.clamp(view.X, x0, x1), math.clamp(view.Y, y0, y1)
		end
		canvas.Position = UDim2.fromScale(view.X / Vw, view.Y / Vh)
		canvas.Size = UDim2.fromScale(CW * u * view.Z / Vw, CH * u * view.Z / Vh)
		if onView then
			onView()
		end
		tree:SetAttribute("View", string.format("%d,%d zoom %.2f", math.floor(view.X), math.floor(view.Y), view.Z))
	end
	local function toView(p) -- a tree point (units) in the viewport (px)
		return Vector2.new(view.X, view.Y) + (p - mid) * (u * view.Z)
	end
	local function fromView(v) -- the tree point (units) under a viewport point (px)
		return mid + (v - Vector2.new(view.X, view.Y)) / (u * view.Z)
	end
	-- v4: a drag's fling after the release (px a second) and a zoom on its way ({ Z, F }: to Z about the viewport point F)
	local fling, zoomGoal = Vector2.zero, nil
	local function halt() -- a press stops every motion
		UITheme.animate(canvas, 0, function() end)
		fling, zoomGoal = Vector2.zero, nil
	end
	-- glide (secs) or jump so a tree point sits in the middle of the viewport
	local function focus(p, secs)
		fling, zoomGoal = Vector2.zero, nil
		local fx, fy = view.X, view.Y
		local tx, ty = Vw / 2 - (p.X - mid.X) * u * view.Z, Vh / 2 - (p.Y - mid.Y) * u * view.Z
		if not secs or calm() then
			view.X, view.Y = tx, ty
			applyView()
			return
		end
		UITheme.animate(canvas, secs, function(k)
			local e = ease(k)
			view.X, view.Y = fx + (tx - fx) * e, fy + (ty - fy) * e
			applyView()
		end)
	end
	local function keepInView(p)
		local v, m = toView(p), u * view.Z
		if v.X < m or v.X > Vw - m or v.Y < m or v.Y > Vh - m then
			focus(p, 0.3)
		end
	end
	-- zoom to z about a viewport point f (px): the tree point under f stays under it (unless the range moves the canvas)
	local function zoomAt(f, z)
		z = math.clamp(z, zFit(), Z_MAX)
		local k = z / view.Z
		view.X, view.Y, view.Z = f.X - (f.X - view.X) * k, f.Y - (f.Y - view.Y) * k, z
		applyView()
	end
	-- v4: a zoom that glides to z about f (the frame step below runs it; Reduced Motion: at once)
	local function zoomTo(f, z)
		UITheme.animate(canvas, 0, function() end)
		fling = Vector2.zero
		z = math.clamp(z, zFit(), Z_MAX)
		if calm() then
			zoomGoal = nil
			zoomAt(f, z)
		else
			zoomGoal = { Z = z, F = f }
		end
	end
	-- the wheel zooms about the cursor, 1.25 times a notch (a trackpad sends parts of one). anchorQA: the tree point that
	-- was under the cursor, measured every frame of the zoom (the Tree's Anchor attribute)
	local anchorQA = nil
	local function wheel(f, dz)
		zoomTo(f, (if zoomGoal then zoomGoal.Z else view.Z) * 1.25 ^ dz)
		anchorQA = { F = f, P = fromView(f), Max = 0, N = 0 }
	end
	-- the whole tree in the middle (the fit button)
	local function fitAll(secs)
		halt()
		local z0, z1 = view.Z, zFit()
		local c0 = fromView(Vector2.new(Vw / 2, Vh / 2))
		local function put(e)
			local z = z0 * (z1 / z0) ^ e
			local c = c0:Lerp(mid, e)
			view.Z = z
			view.X, view.Y = Vw / 2 - (c.X - mid.X) * u * z, Vh / 2 - (c.Y - mid.Y) * u * z
			applyView()
		end
		if not secs or calm() then
			put(1)
			return
		end
		UITheme.animate(canvas, secs, function(k)
			put(ease(k))
		end)
	end
	applyView()
	local nodeCount = 0
	for _, nodes in LAY.Nodes do
		nodeCount += #nodes
	end
	-- Studio QA: the sizes and the layout's faults (tools/sky_tree_shots.py reads it)
	tree:SetAttribute("Layout", string.format("view %dx%d px, unit %d px, tree %dx%d units (%dx%d px), zoom %.2f-%.2f, nodes %d, %s, faults %d %s",
		math.floor(Vw), math.floor(Vh), math.floor(u), math.floor(CW), math.floor(CH), math.floor(CW * u), math.floor(CH * u), zFit(), Z_MAX,
		nodeCount, if LAY.Auto then string.format("auto R %.2f", LAY.Auto) else "tuned", #LAY.Faults, table.concat(LAY.Faults, ",", 1, math.min(#LAY.Faults, 4))))

	-- v3b: a soft fade at the viewport's edges instead of a hard cut. Strips in the panel's own colour (its gradient at
	-- that height) lie over the canvas, as opaque as the panel at the edge and clear a little way in; they take no input.
	local panel = body.Parent
	local panelGrad = panel and panel:FindFirstChildOfClass("UIGradient")
	local panelH = (d.PH or bh0) + raise
	local function panelAt(y) -- the panel's colour y px below its top edge
		if not (panelGrad and panelGrad.Rotation == 90) then
			return UITheme.Look.Panel
		end
		local t = math.clamp(y / panelH, 0, 1)
		local kp = panelGrad.Color.Keypoints
		for i = 1, #kp - 1 do
			if t <= kp[i + 1].Time then
				return kp[i].Value:Lerp(kp[i + 1].Value, (t - kp[i].Time) / math.max(kp[i + 1].Time - kp[i].Time, 1e-3))
			end
		end
		return kp[#kp].Value
	end
	local fadeIn = NumberSequence.new(if panel and panel:IsA("GuiObject") then panel.BackgroundTransparency else 0, 1)
	local fades = UITheme.frame(tree, { Name = "Fades", Transparency = 1, ZIndex = zt + 2 }) -- v4: over the names (zt + 1)
	local function strip(name, color, rot)
		local f = UITheme.frame(fades, { Name = name, Color = C.White, Transparency = 0, ZIndex = fades.ZIndex })
		local g = Instance.new("UIGradient")
		g.Rotation, g.Color, g.Transparency = rot, color, fadeIn
		g.Parent = f
		return f
	end
	local fy = fadePx / Vh
	local fadeTop = strip("FadeTop", ColorSequence.new(panelAt(topIn), panelAt(topIn + fadePx)), 90)
	fadeTop.Size, fadeTop.Position = UDim2.fromScale(1, fy), UDim2.fromScale(0.5, fy / 2)
	local fadeFoot = strip("FadeFoot", ColorSequence.new(panelAt(topIn + Vh), panelAt(topIn + Vh - fadePx)), 270)
	fadeFoot.Size, fadeFoot.Position = UDim2.fromScale(1, fy), UDim2.fromScale(0.5, 1 - fy / 2)
	-- the sides: slices down the edge, each in the panel's colour at its height (one gradient cannot both shade down
	-- and fade across), edge to edge
	local SLICES = 12
	local sideStrips = {}
	for i = 1, SLICES do
		local c = panelAt(topIn + Vh * (i - 0.5) / SLICES)
		for _, right in { false, true } do
			local f = strip((if right then "FadeR" else "FadeL") .. i, ColorSequence.new(c), if right then 180 else 0)
			table.insert(sideStrips, { F = f, Right = right, Y = (i - 0.5) / SLICES })
		end
	end
	placeFades = function() -- the sides keep fadePx as the viewport's width changes
		local fx = fadePx / Vw
		for _, s in sideStrips do
			s.F.Size = UDim2.fromScale(fx, 1 / SLICES)
			s.F.Position = UDim2.fromScale(if s.Right then 1 - fx / 2 else fx / 2, s.Y)
		end
	end
	placeFades()

	-- layers: the Screens gui orders siblings only (ZIndexBehavior Sibling), so every layer is a child of the canvas
	local Z = { Back = zt + 1, Limb = zt + 2, Links = zt + 3, Gems = zt + 4, Hub = zt + 5, SelRing = zt + 6, Head = zt + 7, Plate = zt + 8, Halo = zt + 9, Node = zt + 10, Badge = zt + 11, Fx = zt + 12, Count = zt + 13, Hit = zt + 14, Slam = zt + 15 }

	------------------------------------------------------------------------------------------------- the picture
	-- soft light may fade past the panel and the screen edge (the UI probe's Bleed rule): nothing read or tapped is there
	local function bleed(g)
		if g then
			g:SetAttribute("Bleed", true)
		end
		return g
	end
	-- soft gold rays behind the hub and a glow of each group's colour behind its upgrades
	local back = UITheme.frame(canvas, { Name = "Back", Transparency = 1, ZIndex = Z.Back })
	bleed(UITheme.rays(back, { Alpha = 0.22, Size = 13 / CH, Position = at(Vector2.zero), Spin = 60, ZIndex = back.ZIndex, Color = rgb(255, 246, 210) }))
	for name in LAY.Forks do
		local sum, n = Vector2.zero, 0
		for _, t in TW do
			if t.Group == name then
				for _, nd in LAY.Nodes[t.Key] do
					sum += nd.P
					n += 1
				end
			end
		end
		if n > 0 then
			bleed(UITheme.glow(back, at(sum / n), sz(16), GROUPS[name].Pair[1], 0.2, back.ZIndex + 1))
		end
	end

	-- the links: a rounded bar from a to b (units), th thick, a fill over a rim. Every rim sits under every fill of its
	-- layer, so the boughs, twigs and limbs read as one outlined shape. set(u) draws its first u; paint() lights it.
	local limbLayer = UITheme.frame(canvas, { Name = "Limbs", Transparency = 1, ZIndex = Z.Limb })
	local links = UITheme.frame(canvas, { Name = "Links", Transparency = 1, ZIndex = Z.Links })
	local RIM = THICK.Rim
	local function capsule(layer, name, a, b, th, pair, edge)
		local dv = b - a
		local len = dv.Magnitude
		local rot = math.deg(math.atan2(dv.Y, dv.X))
		local rim = UITheme.frame(layer, { Name = name .. "Rim", Color = edge, ZIndex = 1 })
		UITheme.corner(rim, 0.5)
		rim.Rotation = rot
		local f = UITheme.frame(layer, { Name = name, Color = C.White, ZIndex = 2 })
		local grad = UITheme.gradient(f, pair, if dv.X < -0.5 then 270 else 90) -- lit along its upper edge either way
		UITheme.corner(f, 0.5)
		f.Rotation = rot
		local s = { Frame = f, Rim = rim, U = 1, On = true, Base = { pair, edge } } -- Base: its first colours (a hover's path)
		function s.set(k)
			k = math.clamp(k, 0, 1)
			s.U = k
			f.Position = at(a + dv * (k / 2))
			rim.Position = f.Position
			f.Size = sz(len * k + th, th)
			rim.Size = sz(len * k + th + 2 * RIM, th + 2 * RIM)
			f.Visible = s.On and k > 0
			rim.Visible = f.Visible
		end
		function s.show(on)
			s.On = on
			f.Visible = on and s.U > 0
			rim.Visible = f.Visible
		end
		function s.paint(p, alpha, e, edgeAlpha)
			grad.Color = ColorSequence.new(p[1], p[2])
			f.BackgroundTransparency = alpha
			rim.BackgroundColor3 = e
			rim.BackgroundTransparency = edgeAlpha
		end
		s.set(1)
		return s
	end
	local boughs = {}
	for name, f in LAY.Forks do
		boughs[name] = capsule(links, "Bough" .. name, Vector2.zero, f, THICK.Bough, GROUPS[name].Pair, GROUPS[name].Deep)
	end

	-- the fork gems where a bough splits into its upgrades
	local gems = UITheme.frame(canvas, { Name = "Gems", Transparency = 1, ZIndex = Z.Gems })
	local gemBy = {}
	for name, f in LAY.Forks do
		local g = GROUPS[name]
		local gem = UITheme.frame(gems, { Name = name .. "Gem", Color = C.White, Size = sz(U.Gem), Position = at(f), ZIndex = 2 })
		UITheme.aspect(gem, 1)
		UITheme.gradient(gem, g.Pair, 90)
		UITheme.corner(gem, 0.5)
		UITheme.outline(gem, { Dark = g.Deep, LightAlpha = 0, Share = 0.0026, Min = 1.5 })
		local dot = UITheme.frame(gem, { Name = "Light", Color = C.White, Transparency = 0.25, Size = UDim2.fromScale(0.34, 0.34), Position = UDim2.fromScale(0.37, 0.35), ZIndex = 3 })
		UITheme.corner(dot, 0.5)
		gemBy[name] = gem
	end

	-- the hub: a gold medallion with a star and every level owned / every level there is
	local hubF = UITheme.frame(canvas, { Name = "Hub", Transparency = 1, Size = sz(U.Hub), Position = at(Vector2.zero), ZIndex = Z.Hub })
	UITheme.aspect(hubF, 1)
	bleed(UITheme.glow(hubF, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1.9, 1.9), GOLD, 0.5, Z.Hub))
	local hubRing = UITheme.frame(hubF, { Name = "Ring", Color = C.White, ZIndex = Z.Hub + 1 })
	UITheme.gradient(hubRing, GOLD_PAIR, 90)
	UITheme.corner(hubRing, 0.5)
	UITheme.outline(hubRing, { Dark = GOLD_EDGE, LightAlpha = 0, Share = 0.003, Min = 2 })
	local hubFace = UITheme.frame(hubF, { Name = "Face", Color = C.White, Size = UDim2.fromScale(0.8, 0.8), ZIndex = Z.Hub + 2 })
	UITheme.gradient(hubFace, { rgb(255, 250, 222), rgb(255, 212, 88) }, 90)
	UITheme.corner(hubFace, 0.5)
	UITheme.icon(hubF, "icon_star", { Name = "Star", Size = UDim2.fromScale(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.38), ZIndex = Z.Hub + 3 })
	local hubText = style(UITheme.label(hubF, { Name = "Total", Text = "", Size = UDim2.fromScale(0.66, 0.24), Position = UDim2.fromScale(0.5, 0.74), ZIndex = Z.Hub + 4 }), "Name")

	-- the selected node's white ring behind it
	local selRing = UITheme.frame(canvas, { Name = "SelRing", Color = C.White, ZIndex = Z.SelRing })
	UITheme.aspect(selRing, 1)
	UITheme.corner(selRing, 0.5)

	------------------------------------------------------------------------------------------------- the upgrades
	local twig = {}
	local sel = nil -- { Key, Level, Follow }: the node on the card; Follow = it moves on with the upgrade's next level
	local shown = {} -- key -> the level the tree shows while a buy of that upgrade plays (nil = the saved level)
	local busy = {} -- key -> buys pressed and not yet played out
	local presses = {} -- { Key, Done } waiting for their HubActionResult, oldest first
	local known = {} -- key -> the level the server confirmed, until the saved levels catch up with it
	local introDone = calm() or ret ~= nil
	local moved, tapQuietUntil = false, 0 -- a drag is under way / just ended: its release is no tap
	local hitAt = {} -- tap area -> its tree point (a gamepad's selection pulls it into view)
	local select, showCard -- forward
	local picks = 0 -- taps on nodes and tiles (a tap on the bare tree puts the phone's card drawer away)

	local function tapOk()
		return not moved and os.clock() >= tapQuietUntil
	end

	-- the upgrade's level for the card and BUY: a confirmed buy counts before the saved levels arrive
	local function owned(key, lv)
		local n, k = levelOf(key, lv), known[key]
		if k and k > n then
			return k
		end
		known[key] = nil
		return n
	end

	local function makeNode(w, lvl, nd)
		local holder = UITheme.frame(canvas, { Name = w.Def.Key .. "Node" .. lvl, Transparency = 1, Size = sz(nd.S), Position = at(nd.P), ZIndex = Z.Node })
		UITheme.aspect(holder, 1)
		local lift = Instance.new("UIScale") -- v4: a hover lifts it
		lift.Parent = holder
		local inner = UITheme.frame(holder, { Name = "Body", Transparency = 1, ZIndex = Z.Node + 1 })
		local scale = Instance.new("UIScale")
		scale.Parent = inner
		local glow = bleed(UITheme.glow(inner, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1.8, 1.8), w.Group.Pair[1], 0.55, Z.Node + 1))
		local ring = UITheme.frame(inner, { Name = "Ring", Color = C.White, ZIndex = Z.Node + 2 })
		local ringGrad = UITheme.gradient(ring, w.Group.Pair, 90)
		UITheme.corner(ring, 0.5)
		local ringEdge = UITheme.outline(ring, { Dark = w.Group.Deep, LightAlpha = 0, Share = 0.0026, Min = 1.5 })
		local f = if nd.Big then 0.68 else 0.74 -- a milestone's ring is thicker
		local face = UITheme.frame(inner, { Name = "Face", Color = C.White, Size = UDim2.fromScale(f, f), ZIndex = Z.Node + 3 })
		local faceGrad = UITheme.gradient(face, FROST, 90)
		UITheme.corner(face, 0.5)
		local line = UITheme.stroke(face, 0.035, C.White, Enum.ApplyStrokeMode.Border)
		line.Transparency = 0.35
		local num = UITheme.label(face, { Name = "N", Text = tostring(lvl), Size = UDim2.fromScale(0.84, 0.76), ZIndex = Z.Node + 5, Stroke = false })
		local star = UITheme.icon(inner, "icon_star", { Name = "Star", Size = UDim2.fromScale(0.66, 0.66), ZIndex = Z.Node + 4 })
		star.Visible = false
		return { Holder = holder, Body = inner, Scale = scale, Lift = lift, Glow = glow, Ring = ring, RingGrad = ringGrad, RingEdge = ringEdge, Face = face, FaceGrad = faceGrad, Num = num, Star = star }
	end

	local function makeHead(w)
		local p = LAY.Tiles[w.Def.Key]
		local holder = UITheme.frame(canvas, { Name = "Head" .. w.Def.Key, Transparency = 1, Size = sz(U.Tile), Position = at(p), ZIndex = Z.Head })
		UITheme.aspect(holder, 1)
		local tileF = UITheme.frame(holder, { Name = "Tile", Color = C.White, ZIndex = Z.Head + 1 })
		local faceParent = Kit.tsrTile(tileF, w.Group.Tone, { Rays = 0.3, Spin = 28 }).Face
		UITheme.icon(faceParent, w.Ladder.Icon, { Name = "Icon", Size = UDim2.fromScale(0.72, 0.72), ZIndex = faceParent.ZIndex + 3 })
		-- the level chip on the tile's foot, on the hub's side (the limb leaves from the far side)
		local chip = UITheme.frame(holder, { Name = "Chip", Color = INK, Size = UDim2.fromScale(0.62, 0.27), Position = UDim2.fromScale(if p.X > 0.5 then 0.3 else 0.7, 0.82), ZIndex = Z.Head + 8 })
		UITheme.corner(chip, 0.5)
		UITheme.stroke(chip, 0.08, C.White, Enum.ApplyStrokeMode.Border)
		local chipText = style(UITheme.label(chip, { Name = "Count", Text = "", Size = UDim2.fromScale(0.84, 0.76), ZIndex = Z.Head + 9, Stroke = false }), "Name")
		return { Holder = holder, Chip = chip, ChipText = chipText }
	end

	local hits = {} -- v4: every tap area and its piece's size (units): sizeHits fits them to the zoom on touch
	for _, t in TW do
		local key = t.Key
		local l = t.Ladder
		local g = GROUPS[t.Group]
		local lay, tile = LAY.Nodes[key], LAY.Tiles[key]
		local w = { Def = t, Ladder = l, Group = g, Max = #l.Costs, L = lay, Nodes = {}, Links = {}, Limbs = {}, Pending = {} }
		twig[key] = w
		w.Twig = capsule(links, "Twig" .. key, LAY.Forks[t.Group], tile, THICK.Twig, g.Pair, g.Deep)
		for top, seg in LAY.Limbs[key] do
			w.Limbs[top] = capsule(limbLayer, key .. "Limb" .. top, seg[1], seg[2], THICK.Limb, g.Pair, g.Deep)
		end
		for lvl, nd in lay do
			w.Links[lvl] = capsule(links, key .. "Link" .. lvl, if lvl == 1 then tile else lay[lvl - 1].P, nd.P, THICK.Link, FROST, FROST_EDGE)
		end
		w.Head = makeHead(w)
		local pb = LAY.Plates[key]
		w.Plate = tag(canvas, { Name = "Plate" .. key, Color = g.Pair[2], Text = t.Label, Size = sz(pb.W, pb.H), Position = at(Vector2.new(pb.X, pb.Y)), ZIndex = Z.Plate })
		for lvl, nd in lay do
			w.Nodes[lvl] = makeNode(w, lvl, nd)
		end
		w.Halo = bleed(UITheme.glow(canvas, at(lay[1].P), sz(2.3), g.Pair[1], 0.85, Z.Halo))
		if w.Halo then
			w.Halo.Visible = false
			Kit.loop(w.Halo, 0.65, { ImageTransparency = 0.6 })
		end
		w.Price = tag(canvas, { Name = "Price" .. key, Kind = "Lime", Text = "", Size = sz(U.PillW, U.PillH), Position = at(lay[1].Pill), ZIndex = Z.Badge, Visible = false })
		-- taps: the tile picks the upgrade's next level, a node its own level (a full 44 px on touch)
		local pick = hitButton(canvas, "Pick" .. key, at(tile), sz(math.max(U.Tile, hitU)), Z.Hit)
		hitAt[pick] = tile
		table.insert(hits, { B = pick, S = U.Tile })
		pick.Activated:Connect(function()
			if tapOk() then
				picks += 1
				select(key)
				showCard(true)
			end
		end)
		for lvl, nd in lay do
			local h = hitButton(canvas, key .. "Hit" .. lvl, at(nd.P), sz(math.max(nd.S, hitU)), Z.Hit)
			hitAt[h] = nd.P
			table.insert(hits, { B = h, S = nd.S })
			h.Activated:Connect(function()
				if tapOk() then
					picks += 1
					select(key, lvl)
					showCard(true)
				end
			end)
		end
	end

	-- where the travelling light runs for a level: hub, fork, tile, the limb's milestones before its tier, then the
	-- tier's twig up to the level
	local function pathTo(w, level)
		local pts = { Vector2.zero, LAY.Forks[w.Def.Group], LAY.Tiles[w.Def.Key] }
		local first = level - (level - 1) % 5
		for m = 5, first - 1, 5 do
			table.insert(pts, w.L[m].P)
		end
		for l = first, level do
			table.insert(pts, w.L[l].P)
		end
		return pts
	end

	local function placeRing()
		local nd = twig[sel.Key].L[sel.Level]
		selRing.Position = at(nd.P)
		selRing.Size = sz(nd.S + 0.34)
	end

	------------------------------------------------------------------------------------------------- the card
	-- the Pets screen's tilted 3D stat card (Kit.card3D): every row turns along the card's perspective (card.Row)
	-- v3b: with no card beside the panel (a phone) the card is a drawer at the viewport's right: it slides in when a
	-- node or tile is tapped and the viewport narrows beside it; a tap on the bare tree slides it away again
	local drawer, drawerW, drawerK, drawerOpen = nil, 0, 0, false
	if not api.Side then
		drawerW = math.floor(Vh * Kit.CARD3D.Aspect) + 6
		drawer = UITheme.frame(body, { Name = "CardDrawer", Transparency = 1, Size = UDim2.fromScale(drawerW / bw, Vh / bh0), ZIndex = z0 + 3 })
	end
	local side = drawer or api.Side or body
	local card = Kit.card3D(side, { Name = "Card", Rect = { 0.5, 0.5, 1, 1 }, ZIndex = side.ZIndex + 3 })
	local hcPx = math.max(card.Holder.AbsoluteSize.Y, if api.Side then d.SH elseif drawer then Vh else d.H * 0.9) * Kit.CARD3D.H -- the face's height in px
	-- k: 0 = shut (just past the viewport's right edge, hidden), 1 = open (its right edge on the viewport's)
	local function setDrawerK(k)
		drawerK = k
		drawer.Position = UDim2.fromScale((treeX0 + fullW + drawerW * (0.5 - k) + 4 * (1 - k)) / bw, (treeY0 + Vh / 2) / bh0)
		drawer.Visible = k > 0.001
		Vw = fullW - (drawerW + 4) * k
		placeTree()
		applyView()
	end
	if drawer then
		setDrawerK(0)
	end
	showCard = function(open, now)
		if not drawer or drawerOpen == open then
			return
		end
		drawerOpen = open
		card.Holder.Visible = true
		local k0, k1 = drawerK, if open then 1 else 0
		if now or calm() then
			setDrawerK(k1)
			return
		end
		UITheme.animate(drawer, 0.22, function(k)
			setDrawerK(k0 + (k1 - k0) * ease(k))
		end)
		if open then -- the picked node may now sit under the drawer
			task.delay(0.24, function()
				if alive and drawerOpen and sel then
					keepInView(twig[sel.Key].L[sel.Level].P)
				end
			end)
		end
	end
	local compact = hcPx < 480 -- a phone's card: bigger lines, no label words
	card.Paint(Kit.slabSeq(Kit.TSR.Box, false), UITheme.Look.Wall)
	local ar = Kit.CARD3D.W * Kit.CARD3D.Aspect / Kit.CARD3D.H -- the face's width / height
	local nameH = if compact then 0.085 else 0.07
	local nameText = Kit.text(card.Row("NameRow", 0.025 + nameH / 2, nameH, 0.88), { Name = "LadderName", Text = "", Rect = { 0.5, 0.5, 1, 1 }, Stroke = 0.14 })
	local tagH = if compact then 0.062 else 0.048
	local tagY = 0.025 + nameH + 0.012 + tagH / 2
	local groupTag = tag(card.Row("GroupRow", tagY, tagH, if compact then 0.72 else 0.52), { Name = "Group", Color = GROUPS.Pens.Pair[2], Text = "", Size = UDim2.fromScale(1, 1), ZIndex = 1 })
	local tileH = if compact then 0.25 else 0.27
	local tileY = tagY + tagH / 2 + 0.022 + tileH / 2
	local tileRow = card.Row("TileRow", tileY, tileH, tileH / ar)
	local tile = UITheme.frame(tileRow, { Name = "Tile", Color = C.White, ZIndex = 3 })
	local tileArt = Kit.tsrTile(tile, GROUPS.Pens.Tone, { Rays = 0.3, Spin = 24 })
	local iconParent = tileArt.Face
	local icon = nil
	local bh = math.max(0.078, (if d.Touch then 46 else 32) / hcPx)
	local btnY = 0.965 - bh / 2
	local buy -- forward
	local btn, btnHolder = Kit.button(card.Row("BuyRow", btnY, bh, 0.9), { Name = "Buy", Text = "BUY", Kind = "Lime", TSR = true, Rect = { 0.5, 0.5, 1, 1 }, OnActivated = function()
		buy()
	end })
	local btnAt = btnHolder.Position
	-- the stats: one dark glass box in the group's deep shade (TSR-05's stat rows), the level with a meter, old > new and
	-- what it does
	local boxTop, boxBottom = tileY + tileH / 2 + 0.025, btnY - bh / 2 - 0.022
	local statBox = card.Row("Stats", (boxTop + boxBottom) / 2, boxBottom - boxTop, 0.9)
	statBox.BackgroundColor3, statBox.BackgroundTransparency = GROUPS.Pens.Deep, 0.3
	UITheme.corner(statBox, 0.1)
	local row1 = Kit.box(statBox, "LevelRow", { 0.5, if compact then 0.25 else 0.2, 0.92, if compact then 0.42 else 0.32 }, 1)
	if not compact then
		style(Kit.text(row1, { Name = "Label", Text = "LEVEL", XAlign = Enum.TextXAlignment.Left, Rect = { 0.2, 0.3, 0.38, 0.4 }, Stroke = 0.1, ZIndex = 2 }), "Tag")
	end
	local levelText = style(Kit.text(row1, { Name = "Level", Text = "", XAlign = if compact then nil else Enum.TextXAlignment.Right, Rect = if compact then { 0.5, 0.34, 0.9, 0.62 } else { 0.7, 0.32, 0.56, 0.6 }, Stroke = 0.13, ZIndex = 2 }), "Name")
	local meter = UITheme.progressBar(row1, { Name = "Meter", Kind = "Gold", TrackColor = Kit.TSR.Track, Size = UDim2.fromScale(0.94, 0.17), Position = UDim2.fromScale(0.5, 0.86), Stroke = 0.2, ZIndex = 2 })
	local row2 = Kit.box(statBox, "ChangeRow", { 0.5, if compact then 0.7 else 0.52, 0.92, if compact then 0.34 else 0.26 }, 1)
	if not compact then
		style(Kit.text(row2, { Name = "Label", Text = "BOOST", XAlign = Enum.TextXAlignment.Left, Rect = { 0.14, 0.5, 0.26, 0.6 }, Stroke = 0.1, ZIndex = 2 }), "Tag")
	end
	local changeText = style(Kit.text(row2, { Name = "Change", Text = "", XAlign = if compact then nil else Enum.TextXAlignment.Right, Rect = if compact then { 0.5, 0.5, 0.96, 0.9 } else { 0.66, 0.5, 0.62, 0.8 }, Stroke = 0.13, ZIndex = 2 }), "Gold")
	local doesText = nil
	if not compact then
		doesText = style(Kit.text(statBox, { Name = "Does", Text = "", Rect = { 0.5, 0.82, 0.9, 0.2 }, Stroke = 0.1, ZIndex = 2 }), "Tag")
	end

	-- the money, in the top bar beside the title (it counts down on a buy)
	local moneyText = nil
	local shownCash = Kit.Num("Stardust", 0)
	if d.TabsArea then
		local pill = Kit.slab(d.TabsArea, { Name = "SkyTreeMoney", Rect = { 0.2, 0.5, 0.38, 0.92 }, Pair = Kit.TSR.Well, Foot = false, Corner = 0.5, Light = 0.2, ZIndex = d.TabsArea.ZIndex + 1 })
		bag.add(function()
			pill:Destroy()
		end)
		UITheme.icon(pill, "icon_cash", { Name = "Icon", Size = UDim2.fromScale(0.24, 0.95), Position = UDim2.fromScale(0.13, 0.5), ZIndex = pill.ZIndex + 2 })
		moneyText = style(Kit.text(pill, { Name = "Amount", Text = cashText(shownCash), Rect = { 0.6, 0.5, 0.7, 0.72 }, ZIndex = pill.ZIndex + 2, Stroke = 0.12 }), "Cash")
	end
	local function setMoney(n)
		if moneyText and n ~= shownCash then
			local from = shownCash
			shownCash = n
			UITheme.countTo(moneyText, from, n, 0.45, { Prefix = "$" })
		end
	end

	------------------------------------------------------------------------------------------------------ painting
	local detail = true -- v4: the small words show (off zoomed out: onView)
	-- state: "owned", "next", "locked", "fog" (more than four levels past the next one) or "crown" (a maxed top)
	local function paintNode(w, lvl, state)
		local node = w.Nodes[lvl]
		node.Holder.Visible = introDone or lvl <= (w.Reveal or 0)
		if node.State == state then
			return
		end
		node.State = state
		node.Holder:SetAttribute("State", state)
		local g = w.Group
		local crowned = state == "crown"
		node.Num.Visible = detail and not crowned
		node.Star.Visible = crowned
		local ring, face, edge, ringA, faceA, glowA, numStyle
		if state == "owned" then -- lit in the branch colour, glowing
			ring, face, edge = { g.Pair[1]:Lerp(C.White, 0.25), g.Pair[2] }, { g.Pair[1], g.Pair[2]:Lerp(g.Pair[1], 0.4) }, g.Deep
			ringA, faceA, glowA, numStyle = 0, 0, 0.55, "Name"
		elseif state == "next" then -- a white face in a ring of the branch colour (the halo pulses behind it)
			ring, face, edge = g.Pair, { C.White, g.Pair[1]:Lerp(C.White, 0.6) }, g.Deep
			ringA, faceA, glowA, numStyle = 0, 0, 0, "Dark"
		elseif crowned then
			ring, face, edge = GOLD_PAIR, { rgb(255, 252, 222), GOLD }, GOLD_EDGE
			ringA, faceA, glowA, numStyle = 0, 0, 0.7, "Name"
		elseif state == "fog" then -- far ahead: faded into the sky
			ring, face, edge = FROST, FROST, FROST_EDGE
			ringA, faceA, glowA, numStyle = 0.62, 0.74, 0, "Sub"
		else -- locked: frosted, never a dark block
			ring, face, edge = FROST, FROST, FROST_EDGE
			ringA, faceA, glowA, numStyle = 0.3, 0.45, 0, "Sub"
		end
		node.RingGrad.Color = ColorSequence.new(ring[1], ring[2])
		node.FaceGrad.Color = ColorSequence.new(face[1], face[2])
		node.Ring.BackgroundTransparency = ringA
		node.Face.BackgroundTransparency = faceA
		if node.RingEdge then
			node.RingEdge.Color = edge
			node.RingEdge.Transparency = if state == "fog" then 0.65 else 0
		end
		if node.Glow then
			node.Glow.Visible = glowA > 0
			node.Glow.ImageColor3 = if crowned then GOLD else g.Pair[1]
			node.Glow.ImageTransparency = 1 - glowA
		end
		style(node.Num, numStyle)
		node.Num.TextTransparency = if state == "fog" then 0.5 else 0
	end

	-- a link into a node takes the node's state; a limb lights up once its milestone is owned
	local function paintLink(s, state, g, limb)
		local key = state .. (if limb then "L" else "")
		if s.Lit or s.State == key then -- (v4: a hover's path stays gold)
			return
		end
		s.State = key
		if state == "owned" or state == "crown" then
			s.paint(g.Pair, 0, g.Deep, 0)
		elseif limb then
			-- v3b: a light limb with a firm dark rim (the dark one vanished on the purple panel). The fill is opaque and
			-- mixed toward the panel instead of see-through: a see-through fill shows the dark rim under it
			local k, bg = if state == "fog" then 0.65 else 0.4, UITheme.Look.Panel
			s.paint({ g.Pair[1]:Lerp(g.Pair[2], 0.5):Lerp(bg, k), g.Pair[2]:Lerp(bg, k) }, 0, g.Deep, if state == "fog" then 0.45 else 0.12)
		elseif state == "next" then
			s.paint(FROST, 0.05, FROST_EDGE, 0.15)
		elseif state == "fog" then
			s.paint(FROST, 0.78, FROST_EDGE, 0.85)
		else
			s.paint(FROST, 0.42, FROST_EDGE, 0.5)
		end
	end

	-- the next node pulses (one at a time per upgrade)
	local function pulse(w, lvl)
		if w.PulseAt == lvl then
			return
		end
		if w.PulseTw then
			w.PulseTw:Cancel()
			w.PulseTw = nil
		end
		if w.PulseAt then
			w.Nodes[w.PulseAt].Scale.Scale = 1
		end
		w.PulseAt = lvl
		if lvl then
			w.PulseTw = Kit.loop(w.Nodes[lvl].Scale, 0.7, { Scale = 1.07 })
		end
	end

	local function paintLadder(w, lv, cash)
		local key, g = w.Def.Key, w.Group
		local n = levelOf(key, lv)
		local show = math.min(n, shown[key] or n)
		local bl = w.Bloomed -- the bought level lights up in place before the next one wakes
		local revealed = if introDone then math.huge else (w.Reveal or 0)
		for lvl = 1, w.Max do
			local st
			if lvl <= show or lvl == bl then
				st = if lvl == w.Max then "crown" else "owned"
			elseif lvl == show + 1 and not bl then
				st = "next"
			elseif lvl > show + 5 then
				st = "fog"
			else
				st = "locked"
			end
			paintNode(w, lvl, st)
			w.Links[lvl].show(lvl <= revealed)
			paintLink(w.Links[lvl], st, g, false)
			local limb = w.Limbs[lvl]
			if limb then
				limb.show(lvl <= revealed)
				paintLink(limb, st, g, true)
			end
		end
		w.Head.ChipText.Text = if show >= w.Max then "MAX" else show .. "/" .. w.Max
		-- the price beside the next node (hidden while a buy of this upgrade still plays); MAX in gold once maxed
		local maxed = show >= w.Max
		local nd = w.L[if maxed then w.Max else show + 1]
		local on = introDone and (busy[key] or 0) == 0
		w.Price.Visible = on and detail
		w.Price.Position = at(nd.Pill)
		if w.Halo then
			w.Halo.Visible = on and not maxed
			w.Halo.Position = at(nd.P)
			w.Halo.Size = sz(nd.S * 2.3)
		end
		pulse(w, if on and not maxed then show + 1 else nil)
		if not on then
			return
		end
		local label = w.Price:FindFirstChild("Label")
		local text, kind
		if maxed then
			text, kind = "MAX", "Gold"
		else
			local cost = w.Ladder.Costs[show + 1]
			local full = key == "Space" and penFull(lv)
			text, kind = if full then "FULL" else cashText(cost), if full then "Slate" elseif cash >= cost then "Lime" else "Red"
		end
		if label then
			label.Text = text
		end
		if w.PriceKind ~= kind then
			w.PriceKind = kind
			paintTag(w.Price, kind)
		end
	end

	local cardKey = nil
	local function paintCard(lv, cash)
		local w = sel and twig[sel.Key]
		if not w then
			return
		end
		local key, g, lvl = w.Def.Key, w.Group, sel.Level
		if cardKey ~= key then
			cardKey = key
			Kit.tsrTilePaint(tileArt, g.Tone)
			if icon then
				icon:Destroy()
			end
			icon = UITheme.icon(iconParent, w.Ladder.Icon, { Name = "Icon", Size = UDim2.fromScale(0.7, 0.7), ZIndex = iconParent.ZIndex + 3 })
			nameText.Text = string.upper(w.Ladder.Name)
			style(nameText, "Name")
			local gl = groupTag:FindFirstChild("Label")
			if gl then
				gl.Text = if compact then g.Name else g.Name .. " UPGRADE"
			end
			paintTag(groupTag, nil, g.Pair[2])
			statBox.BackgroundColor3 = g.Deep
			if doesText then
				doesText.Text = w.Def.Does
			end
		end
		local l = w.Ladder
		local n = owned(key, lv)
		-- v3b: the level row is the upgrade's progress (levels owned), whichever node is on the card
		levelText.Text = string.format("%d / %d", math.min(n, w.Max), w.Max)
		meter.Set(math.min(n, w.Max) / w.Max)
		changeText.Text = valueText(key, l.Values[lvl]) .. "  >  " .. valueText(key, l.Values[lvl + 1])
		if lvl <= n then
			Kit.setButton(btn, if lvl == w.Max then "MAXED" else "OWNED", if lvl == w.Max then "Gold" else "Slate", true)
		elseif lvl > n + 1 then
			Kit.setButton(btn, "BUY LV " .. (n + 1) .. " FIRST", "Slate", true)
		elseif key == "Space" and penFull(lv) then
			Kit.setButton(btn, "PEN IS FULL", "Slate", true)
		elseif cash >= l.Costs[lvl] then
			Kit.setButton(btn, "BUY  " .. cashText(l.Costs[lvl]), "Lime", false)
		else
			Kit.setButton(btn, "NEED " .. cashText(l.Costs[lvl] - cash) .. " MORE", "Slate", true)
		end
	end

	local function refresh()
		if not alive then
			return
		end
		local lv, cash = lvNow(), Kit.Num("Stardust", 0)
		local own, all = 0, 0
		for _, t in TW do
			local w = twig[t.Key]
			paintLadder(w, lv, cash)
			own += levelOf(t.Key, lv)
			all += w.Max
		end
		hubText.Text = own .. "/" .. all
		if sel and sel.Follow then -- the card stays on the upgrade's true next level
			local want = math.min(owned(sel.Key, lv) + 1, twig[sel.Key].Max)
			if want ~= sel.Level then
				sel.Level = want
				placeRing()
			end
		end
		paintCard(lv, cash)
		setMoney(cash)
	end

	-- lvl nil = the upgrade's next level (its top once maxed)
	select = function(key, lvl)
		local w = twig[key]
		if not w then
			return
		end
		local nxt = math.min(owned(key, lvNow()) + 1, w.Max)
		lvl = math.clamp(math.floor(tonumber(lvl) or nxt), 1, w.Max)
		local was = sel
		sel = { Key = key, Level = lvl, Follow = lvl == nxt }
		placeRing()
		if was ~= nil and (was.Key ~= key or was.Level ~= lvl) and introDone then -- a pick, not the opening's own selection
			UITheme.pop(w.Nodes[lvl].Holder, 0.8, 0.25)
			card.Sheen()
			sfx("UIClick")
			keepInView(w.L[lvl].P) -- a tile's tap may pick a level off the panel
		end
		paintCard(lvNow(), Kit.Num("Stardust", 0))
	end

	------------------------------------------------------------------------------------------------------ motion
	local function shake(gui, base, amp, secs)
		if calm() then
			return
		end
		UITheme.animate(gui, secs, function(k)
			local a = (1 - k) * amp
			gui.Position = base + UDim2.fromScale(math.sin(k * 47) * a, math.cos(k * 39) * a * 0.7)
		end)
	end

	-- a light that runs along pts (units) in `total` seconds
	local function travel(pts, total)
		local orb = bleed(UITheme.glow(canvas, at(pts[1]), sz(1.8), C.White, 0.95, Z.Fx))
		local core = UITheme.frame(orb or canvas, { Name = "Core", Color = rgb(255, 250, 220), Size = if orb then UDim2.fromScale(0.36, 0.36) else sz(0.6), ZIndex = Z.Fx + 1 })
		UITheme.corner(core, 0.5)
		local mover = orb or core
		local lens, sum = {}, 0
		for i = 1, #pts - 1 do
			lens[i] = (pts[i + 1] - pts[i]).Magnitude
			sum += lens[i]
		end
		for i = 1, #pts - 1 do
			local secs = total * lens[i] / math.max(sum, 1e-3)
			mover.Position = at(pts[i])
			TweenService:Create(mover, TweenInfo.new(math.max(secs, 0.01), Enum.EasingStyle.Linear), { Position = at(pts[i + 1]) }):Play()
			task.wait(secs)
			if not alive then
				break
			end
		end
		mover:Destroy()
	end

	local function burstRays(p, sizeU, secs, color)
		local rays = bleed(UITheme.rays(canvas, { Alpha = 0.55, Size = sizeU / CH, Position = at(p), Spin = 5, ZIndex = Z.Fx, Color = color or GOLD }))
		if rays then
			TweenService:Create(rays, TweenInfo.new(secs * 0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, secs * 0.4), { ImageTransparency = 1 }):Play()
			task.delay(secs + 0.1, function()
				rays:Destroy()
			end)
		end
	end

	-- C3: the bought node blooms (pop, rays, a ring, feathers, a small shake)
	local function bloom(w, level)
		local nd = w.L[level]
		UITheme.pop(w.Nodes[level].Holder, 0.6, 0.4)
		sfx("RingChime", { Volume = 0.5 })
		burstRays(nd.P, nd.S * 3.4, 1.1, w.Group.Pair[1]:Lerp(GOLD, 0.35))
		local ringImage = UITheme.image("vfx_ring")
		if ringImage then
			local ring = Instance.new("ImageLabel")
			ring.Name = "Bloom"
			ring:SetAttribute("Bleed", true)
			ring.AnchorPoint = Vector2.new(0.5, 0.5)
			ring.BackgroundTransparency = 1
			ring.Image = ringImage
			ring.ImageColor3 = w.Group.Pair[1]:Lerp(C.White, 0.4)
			ring.Position = at(nd.P)
			ring.SizeConstraint = Enum.SizeConstraint.RelativeYY
			ring.Size = UDim2.fromScale(nd.S / CH, nd.S / CH)
			ring.ZIndex = Z.Fx
			ring.Parent = canvas
			TweenService:Create(ring, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(nd.S * 4 / CH, nd.S * 4 / CH), ImageTransparency = 1 }):Play()
			task.delay(0.5, function()
				ring:Destroy()
			end)
		end
		-- the feathers size themselves to their layer: a 16-unit square round the node keeps them as big as on v2's tree
		local fl = UITheme.frame(canvas, { Name = "Feathers", Transparency = 1, Size = sz(16), Position = at(nd.P), ZIndex = Z.Fx })
		Kit.feathers(fl, UDim2.fromScale(0.5, 0.5), w.Group.Pair[1], 7, Z.Fx)
		task.delay(1.8, function()
			fl:Destroy()
		end)
		shake(tree, treeAt, 0.003, 0.25)
	end

	-- C4: the new value counts up on the price's spot, settles with a pop and fades
	local function countUp(w, level)
		local key = w.Def.Key
		local from, to = w.Ladder.Values[level], w.Ladder.Values[level + 1]
		local p, cw, ch = w.L[level].Pill, U.PillW * 1.5, U.PillH * 1.35
		local lab = Kit.text(canvas, { Name = "CountUp", Text = valueText(key, from), Rect = { (p.X - Bx[1]) / CW, (p.Y - Bx[2]) / CH, cw / CW, ch / CH }, ZIndex = Z.Count, Stroke = 0.14 })
		style(lab, "Gold")
		UITheme.pop(lab, 0.5, 0.25)
		UITheme.animate(lab, 0.5, function(k)
			lab.Text = valueText(key, from + (to - from) * ease(k))
		end)
		task.delay(0.52, function()
			if alive and lab.Parent then
				UITheme.pop(lab, 1.3, 0.25)
				sfx("CoinGain", { Volume = 0.35 })
			end
		end)
		task.delay(0.8, function()
			if lab.Parent then
				TweenService:Create(lab, TweenInfo.new(0.25), { Position = lab.Position - UDim2.fromScale(0, 0.5 / CH), TextTransparency = 1 }):Play()
				local s = lab:FindFirstChildOfClass("UIStroke")
				if s then
					TweenService:Create(s, TweenInfo.new(0.25), { Transparency = 1 }):Play()
				end
				task.delay(0.27, function()
					lab:Destroy()
				end)
			end
		end)
	end

	-- D1: the last level crowns the upgrade: a gold star node, a burst of rays and "<NAME> MAXED!"
	local function crownTwig(w)
		local p = w.L[w.Max].P
		sfx("Fanfare", { Volume = 0.5 })
		burstRays(p, U.Big * 5, 1.6, GOLD)
		local text = string.upper(w.Ladder.Name) .. " MAXED!"
		local h = 1
		local lw = math.min(CW * 0.5, h * 0.62 * #text)
		local slam = Kit.text(canvas, { Name = "Maxed", Text = text, Rect = { (p.X - Bx[1]) / CW, (p.Y - U.Big - Bx[2]) / CH, lw / CW, h / CH }, ZIndex = Z.Slam, Stroke = 0.14 })
		slam.Rotation = -6
		style(slam, "Gold")
		UITheme.pop(slam, 1.8, 0.3)
		task.delay(1.7, function()
			slam:Destroy()
		end)
	end

	local function release(key)
		busy[key] = math.max(0, (busy[key] or 1) - 1)
		if busy[key] == 0 then
			shown[key] = nil
		end
		refresh()
	end

	-- one buy's Part C (about 1.3 s; 0.8 s back from the world beat); the buys of one upgrade play one after another
	local runBuy -- forward
	local function finish(w, level)
		local key = w.Def.Key
		w.Bloomed = nil
		shown[key] = math.max(shown[key] or 0, level)
		release(key)
		UITheme.pop(w.Head.Chip, 0.5, 0.3)
		if level < w.Max and (busy[key] or 0) == 0 then
			UITheme.pop(w.Nodes[level + 1].Holder, 0.6, 0.3)
			UITheme.pop(w.Price, 0.2, 0.35)
			sfx("RevealPop", { Volume = 0.3 })
		end
		if sel and sel.Key == key and sel.Follow then
			keepInView(w.L[sel.Level].P)
		end
		w.Playing = false
		local queued = table.remove(w.Pending, 1)
		if queued then
			runBuy(w, queued, false)
		end
	end

	runBuy = function(w, level, fromBeat)
		w.Playing = true
		task.spawn(function()
			if not fromBeat then
				-- C2 (0.5 s): a light runs from the hub along the bough and the limb to the node
				keepInView(w.L[level].P)
				sfx("DiveWhoosh", { Volume = 0.3, Pitch = 1.35 })
				travel(pathTo(w, level), 0.5)
			end
			if not alive then
				return
			end
			-- C3 (0.4 s): the node lights up in place and blooms; C4 (0.75 s): its new value counts up beside it
			w.Bloomed = level
			refresh()
			bloom(w, level)
			countUp(w, level)
			task.wait(0.75)
			if not alive then
				return
			end
			if level >= w.Max then
				crownTwig(w) -- D1
			end
			finish(w, level)
		end)
	end

	local function playBuy(key, level, fromBeat)
		local w = twig[key]
		sfx("Purchase")
		if not w or calm() then
			release(key)
			return
		end
		if w.Playing then
			table.insert(w.Pending, level)
			return
		end
		runBuy(w, level, fromBeat)
	end

	-- Part E: the window slides aside for the world beat and comes back with Return (a new Build); false = play here
	local win = body:FindFirstAncestor("Window")
	local winAt = if win then win.Position else nil
	local function slideWindow(out, secs)
		if win and winAt and not calm() then
			local es = if out then Enum.EasingStyle.Quad else Enum.EasingStyle.Back
			local dir = if out then Enum.EasingDirection.In else Enum.EasingDirection.Out
			TweenService:Create(win, TweenInfo.new(secs, es, dir), { Position = if out then winAt + UDim2.fromScale(0.8, 0) else winAt }):Play()
		end
	end
	local beating = false
	local function beat(key, level)
		if beating or not beatAllowed() then
			return false
		end
		local cine = cineModule()
		if not cine then
			return false
		end
		registerBuy(cine)
		beating = true
		quietUntil = os.clock() + 6
		sfx("DiveWhoosh", { Volume = 0.25, Pitch = 1.6 })
		slideWindow(true, 0.2)
		local waiting = {
			Alive = function()
				return alive
			end,
			Resume = function() -- the brief form or a dropped request: the window never closed, so it plays the buy
				beating = false
				slideWindow(false, 0.28)
				task.delay(0.2, function()
					if alive then
						playBuy(key, level)
					end
				end)
			end,
		}
		buyWaiting = waiting
		task.delay(0.16, function()
			if alive and buyWaiting == waiting and not cine.Request("SkyTreeBuy", { Key = key, Level = level }, { Ttl = 1.2 }) then
				buyWaiting = nil
				waiting.Resume()
			end
		end)
		return true
	end

	-- BUY buys the selected node, and only when it is its upgrade's next level (the button is off otherwise). A press
	-- waits for the server's answer to the last press of the same upgrade, so it never pays a price the card did not show.
	buy = function()
		if not sel or testLv then -- (a test tree's ladders are made up)
			return
		end
		local key = sel.Key
		local lv = lvNow()
		local n = owned(key, lv)
		local cost = twig[key].Ladder.Costs[n + 1]
		if not cost or sel.Level ~= n + 1 then
			return
		end
		if (key == "Space" and penFull(lv)) or Kit.Num("Stardust", 0) < cost then
			shake(btnHolder, btnAt, 0.02, 0.3)
			return
		end
		for _, p in presses do
			if p.Key == key and not p.Done then
				return
			end
		end
		UITheme.pop(btnHolder, 0.86, 0.3) -- C1: the press squashes the button
		quietUntil = os.clock() + 6 -- HUDController: no toast or screen flash for this buy
		if shown[key] == nil then
			shown[key] = n -- the tree holds this upgrade until the buy's own bloom
		end
		busy[key] = (busy[key] or 0) + 1
		local press = { Key = key, Done = false }
		table.insert(presses, press)
		refresh()
		task.delay(5, function() -- no answer: let the tree show the truth again
			if not press.Done then
				press.Done = true
				release(key)
			end
		end)
		Kit.HubAction("BuyLevel", { Key = key })
	end

	local st = Kit.State()
	if st and st.Signals and st.Signals.HubActionResult then
		bag.add(st.Signals.HubActionResult:Connect(function(action, ok, info)
			if action ~= "BuyLevel" or not alive then
				return
			end
			local press = nil
			for _, p in presses do
				if not p.Done then
					press = p
					break
				end
			end
			while presses[1] and presses[1].Done do
				table.remove(presses, 1)
			end
			if not press then
				return -- a buy made elsewhere: the watch repaints it
			end
			press.Done = true
			if ok and type(info) == "table" and info.Key == press.Key then
				local level = tonumber(info.Level) or 0
				known[press.Key] = math.max(known[press.Key] or 0, level)
				refresh() -- the card moves on to the next level now
				if beating then
					release(press.Key) -- the window is already on its way to the world beat; the watch shows this level
				elseif not beat(press.Key, level) then
					playBuy(press.Key, level)
				end
			else
				release(press.Key)
				if not ok then
					shake(btnHolder, btnAt, 0.02, 0.3)
				end
			end
		end))
	end
	Kit.watch(bag, { "Levels" }, { "Stardust", "MaxPedestals" }, refresh)

	------------------------------------------------------------------------------------------------ what the zoom shows
	-- v4: zoomed out the small words go (prices, level numbers, plates, level chips and the hub's count: under about 30 px
	-- a unit they are too small to read) and each upgrade's name stands big over its branch, so the tree still reads
	local function inside(p) -- a screen point over the tree's viewport
		local a, s = tree.AbsolutePosition, tree.AbsoluteSize
		return p.X >= a.X and p.Y >= a.Y and p.X <= a.X + s.X and p.Y <= a.Y + s.Y
	end
	local function toLocal(p) -- a screen point in the viewport's own px (Vw x Vh, which the view works in)
		local a, s = tree.AbsolutePosition, tree.AbsoluteSize
		return Vector2.new((p.X - a.X) * Vw / math.max(s.X, 1), (p.Y - a.Y) * Vh / math.max(s.Y, 1))
	end
	local names = UITheme.frame(tree, { Name = "Names", Transparency = 1, ZIndex = zt + 1, Visible = false })
	local nameTags = {}
	for _, t in TW do
		local sum, n = LAY.Tiles[t.Key], 1
		for _, nd in LAY.Nodes[t.Key] do
			sum += nd.P
			n += 1
		end
		local f = tag(names, { Name = "Name" .. t.Key, Color = GROUPS[t.Group].Pair[2], Text = t.Label, ZIndex = names.ZIndex + 1, TextStroke = 0.12 })
		table.insert(nameTags, { F = f, P = sum / n, Len = #t.Label })
	end
	local function placeNames() -- each name over the middle of its branch, the same size at any zoom
		local h = math.clamp(Vh * 0.07, 20, 36)
		local r = {}
		for i, nt in nameTags do
			local v = toView(nt.P)
			r[i] = { X = v.X, Y = v.Y, W = (nt.Len * 0.56 + 1) * h }
		end
		-- names that would overlap move apart, up and down (a tree with more branches crowds them)
		for _ = 1, 6 do
			for i = 1, #r do
				for j = i + 1, #r do
					local a, b = r[i], r[j]
					local oy = h + 4 - math.abs(a.Y - b.Y)
					if oy > 0 and math.abs(a.X - b.X) < (a.W + b.W) / 2 + 4 then
						local k = if a.Y <= b.Y then oy / 2 else -oy / 2
						a.Y -= k
						b.Y += k
					end
				end
			end
		end
		for i, nt in nameTags do
			nt.F.Size = UDim2.fromScale(r[i].W / Vw, h / Vh)
			nt.F.Position = UDim2.fromScale(r[i].X / Vw, r[i].Y / Vh)
		end
	end
	local function setDetail(on)
		detail = on
		for _, t in TW do
			local w = twig[t.Key]
			if w.Head.Holder.Visible then -- (the opening grows the plates with their tiles)
				w.Plate.Visible = on
			end
			w.Head.Chip.Visible = on
			for _, node in w.Nodes do
				node.Num.Visible = on and node.State ~= "crown"
			end
		end
		hubText.Visible = on
		names.Visible = not on
		refresh() -- the prices
	end
	-- on touch a tap area is never under 44 px: zoomed in it keeps that size round a small node; zoomed out under zPick
	-- the areas that would be smaller go, and a tap there zooms in toward its spot (tapAt below)
	local hitZ = nil
	local function sizeHits()
		hitZ = view.Z
		for _, h in hits do
			if view.Z >= zPick - 1e-3 then
				h.B.Visible = true
				h.B.Size = sz(math.max(h.S, TAP / (u * view.Z)))
			else
				h.B.Visible = h.S * u * view.Z >= TAP
				h.B.Size = sz(h.S)
			end
		end
	end

	------------------------------------------------------------------------------------------------ hover (a mouse)
	-- v4: the node under the mouse lifts off a soft shadow, a small card beside it shows its name and level, its price
	-- (or OWNED) and its value now > after, and the path from the hub to it lights up gold. A click still puts it on the
	-- 3D card; touch has no hover (a tap selects).
	local hov = nil -- { W, L }
	local lit = {} -- the capsules lit for it
	local shadow = UITheme.frame(canvas, { Name = "HoverShadow", Color = rgb(28, 6, 64), Transparency = 0.6, ZIndex = Z.SelRing, Visible = false })
	UITheme.aspect(shadow, 1)
	UITheme.corner(shadow, 0.5)
	local tipLayer = UITheme.frame(tree, { Name = "Hover", Transparency = 1, ZIndex = zt + 3 })
	local tip = Kit.slab(tipLayer, { Name = "Tip", Corner = 0.14, ZIndex = tipLayer.ZIndex + 1 })
	tip.Visible = false
	local tipName = style(Kit.text(tip, { Name = "TipName", Text = "", Rect = { 0.5, 0.22, 0.9, 0.28 }, Stroke = 0.12 }), "Name")
	local tipCost = style(Kit.text(tip, { Name = "TipCost", Text = "", Rect = { 0.5, 0.5, 0.9, 0.24 }, Stroke = 0.12 }), "Cash")
	local tipValue = style(Kit.text(tip, { Name = "TipValue", Text = "", Rect = { 0.5, 0.77, 0.9, 0.24 }, Stroke = 0.12 }), "Gold")
	local function placeTip() -- beside the node, on the side with room, inside the viewport
		local nd = hov.W.L[hov.L]
		local v, r = toView(nd.P), nd.S * u * view.Z * 0.62
		local tw, th = math.min(250, Vw * 0.45), math.min(104, Vh * 0.34)
		local x = v.X + r + 12 + tw / 2
		if x + tw / 2 > Vw - 8 then
			x = v.X - r - 12 - tw / 2
		end
		x = math.clamp(x, tw / 2 + 8, math.max(tw / 2 + 8, Vw - tw / 2 - 8))
		local y = math.clamp(v.Y, th / 2 + 8, math.max(th / 2 + 8, Vh - th / 2 - 8))
		tip.Size = UDim2.fromScale(tw / Vw, th / Vh)
		tip.Position = UDim2.fromScale(x / Vw, y / Vh)
	end
	local function setHover(w, lvl)
		if (hov and hov.W == w and hov.L == lvl) or (hov == nil and w == nil) then
			return
		end
		if hov then -- the last one comes down
			local node = hov.W.Nodes[hov.L]
			node.Holder.ZIndex = Z.Node
			node.Body.Position = UDim2.fromScale(0.5, 0.5)
			TweenService:Create(node.Lift, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = 1 }):Play()
			for _, s in lit do -- its path takes its own colours again (the links and limbs their state's, in refresh)
				s.Lit, s.State = nil, nil
				s.paint(s.Base[1], 0, s.Base[2], 0)
			end
			lit = {}
		end
		hov = if w and lvl then { W = w, L = lvl } else nil
		shadow.Visible, tip.Visible = hov ~= nil, hov ~= nil
		if hov then
			local node, nd = w.Nodes[lvl], w.L[lvl]
			node.Holder.ZIndex = Z.Fx -- over its price bubble as it grows
			node.Body.Position = UDim2.fromScale(0.5, 0.44)
			TweenService:Create(node.Lift, TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1.2 }):Play()
			shadow.Position, shadow.Size = at(nd.P + Vector2.new(0, nd.S * 0.16)), sz(nd.S * 1.08)
			-- the path a buy's light runs (pathTo): the bough, the twig, the limbs up to the node's tier, the tier's links
			local path = { boughs[w.Def.Group], w.Twig }
			local first = lvl - (lvl - 1) % 5
			for m = 5, first - 1, 5 do
				if w.Limbs[m] then
					table.insert(path, w.Limbs[m])
				end
			end
			for l = first, lvl do
				table.insert(path, w.Links[l])
			end
			for _, s in path do
				s.Lit = true -- paintLink leaves it gold until it comes down
				s.paint({ rgb(255, 251, 222), GOLD }, 0, GOLD_EDGE, 0)
			end
			lit = path
			local cash = Kit.Num("Stardust", 0)
			local cost, have = w.Ladder.Costs[lvl], owned(w.Def.Key, lvNow())
			tipName.Text = string.upper(w.Ladder.Name) .. "  LV " .. lvl
			tipCost.Text = if lvl <= have then "OWNED" else cashText(cost)
			style(tipCost, if lvl <= have then "Cyan" elseif cash >= cost then "Cash" else "Odds")
			tipValue.Text = valueText(w.Def.Key, w.Ladder.Values[lvl]) .. "  >  " .. valueText(w.Def.Key, w.Ladder.Values[lvl + 1])
			placeTip()
		end
		refresh()
	end
	local function hoverAt(p) -- p: the mouse in screen px (nil = gone)
		if not p or d.Touch or not introDone or not inside(p) then
			setHover(nil)
			return
		end
		local t = fromView(toLocal(p))
		local bw, bl, bd = nil, nil, math.huge
		for _, tt in TW do
			local w = twig[tt.Key]
			for lvl, nd in w.L do
				local dd = (nd.P - t).Magnitude
				if dd <= nd.S / 2 + 0.12 and dd < bd then
					bw, bl, bd = w, lvl, dd
				end
			end
		end
		setHover(bw, bl)
	end

	------------------------------------------------------------------------------------------------ zoom buttons
	-- v4: zoom out, zoom in and the whole tree: TSR buttons in the top bar beside the X, clear of the card, the phone's
	-- drawer and its thumb corners; 46 px on touch, at least 44 on a PC. A glyph is white bars over the button's ink.
	local zoomBtn = {}
	local function zoomBy(k)
		zoomTo(Vector2.new(Vw / 2, Vh / 2), (if zoomGoal then zoomGoal.Z else view.Z) * k)
	end
	local tabs, tabsPx = d.TabsArea, d.Tabs
	if tabs and tabsPx and tabsPx.W and tabsPx.H then
		local tw, th = tabsPx.W, tabsPx.H
		local bpx = if d.Touch then UITheme.TOUCH_PX else math.clamp(th * 0.9, 44, 60)
		local gap = math.max(6, bpx * 0.18)
		local right = tw - math.max(10, tw * 0.03)
		local ink, LY = UITheme.tsrButtonPal("Sky")[3], UITheme.LABEL_Y
		local fit = {} -- four corner brackets
		for _, c in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } } do
			local cx, cy = 0.5 + c[1] * 0.25, LY + c[2] * 0.25
			table.insert(fit, { cx - c[1] * 0.035, cy, 0.19, 0.12 })
			table.insert(fit, { cx, cy - c[2] * 0.035, 0.12, 0.19 })
		end
		local specs = {
			{ "ZoomIn", function()
				zoomBy(1.5)
			end, { { 0.5, LY, 0.5, 0.13 }, { 0.5, LY, 0.13, 0.5 } } },
			{ "ZoomOut", function()
				zoomBy(1 / 1.5)
			end, { { 0.5, LY, 0.5, 0.13 } } },
			{ "ZoomFit", function()
				fitAll(0.35)
			end, fit },
		}
		for i, s in specs do -- from the right: in, out, the whole tree
			local cx = right - bpx / 2 - (i - 1) * (bpx + gap)
			local b, holder = Kit.button(tabs, { Name = s[1], Text = "", Kind = "Sky", TSR = true, Rect = { cx / tw, 0.5, bpx / tw, bpx / th }, ZIndex = tabs.ZIndex + 2, OnActivated = function()
				picks += 1 -- (a press that starts over the tree's top edge is no tap on the tree)
				s[2]()
			end })
			bag.add(function()
				holder:Destroy()
			end)
			for pass = 1, 2 do -- the ink under, the white over: one outline round bars that cross
				for j, r in s[3] do
					local e = if pass == 1 then 0.07 else 0
					local f = UITheme.frame(b, { Name = (if pass == 1 then "Ink" else "Glyph") .. j, Color = if pass == 1 then ink else C.White, Size = UDim2.fromScale(r[3] + e, r[4] + e), Position = UDim2.fromScale(r[1], r[2]), ZIndex = b.ZIndex + 2 + pass })
					UITheme.corner(f, 0.5)
				end
			end
			zoomBtn[s[1]] = b
		end
	end
	local atEnd = {} -- button name -> it is off (zoom out all the way out, zoom in at Z_MAX)
	local function paintZoom()
		for name, on in { ZoomOut = view.Z <= zFit() + 1e-3, ZoomIn = view.Z >= Z_MAX - 1e-3 } do
			local b = zoomBtn[name]
			if b and atEnd[name] ~= on then
				atEnd[name] = on
				Kit.setButton(b, nil, nil, on)
				for _, g in b:GetChildren() do
					if g:IsA("Frame") and (string.match(g.Name, "^Glyph") or string.match(g.Name, "^Ink")) then
						g.BackgroundTransparency = if on then 0.5 else 0
					end
				end
			end
		end
	end

	onView = function()
		local ppu = u * view.Z
		local want = if detail then ppu >= 29 else ppu >= 31
		if want ~= detail then
			setDetail(want)
		end
		if not detail then
			placeNames()
		end
		if hov then
			placeTip()
		end
		if d.Touch and view.Z ~= hitZ then
			sizeHits()
		end
		paintZoom()
	end
	applyView()

	------------------------------------------------------------------------------------------------ pan and zoom
	-- v4 (owner: "a hover / drag type tree so you can zoom out and zoom in aswell as pan"), a map: a press inside the
	-- panel starts a drag; past 6 px it pans (and its release is no tap), held by a rubber band past the tree's range,
	-- and a release while it still moves flings it on. The wheel zooms about the cursor; two touches pinch-zoom about their
	-- middle and pan with it; every other zoom glides (zoomTo, the frame step below).
	local BAND = 0.2 -- the rubber band's reach (of the viewport)
	local drag = nil -- { Input, Mouse, Start, Last, Raw (where the canvas would be with no band), V (px a second), T }
	local fingers = {} -- touches on the tree: InputObject -> last position (px)
	local function firstTwo()
		local a, b = nil, nil
		for _, p in fingers do
			if not a then
				a = p
			elseif not b then
				b = p
			end
		end
		return a, b
	end
	-- a tap that no node or tile took (f: viewport px): on touch where the nodes are under a 44 px tap it zooms in toward
	-- its spot; else it puts the phone's card drawer away
	local function tapAt(f)
		local n0 = picks
		task.delay(0.1, function()
			if not alive or picks ~= n0 then
				return
			end
			if d.Touch and view.Z < zPick - 0.01 then
				zoomTo(f, zPick)
			elseif drawerOpen then
				showCard(false)
			end
		end)
	end
	bag.add(UserInputService.InputBegan:Connect(function(input)
		local t = input.UserInputType
		if not alive or not api.IsCurrent() or (t ~= Enum.UserInputType.MouseButton1 and t ~= Enum.UserInputType.Touch) then
			return
		end
		local p = Vector2.new(input.Position.X, input.Position.Y)
		if not inside(p) then
			return
		end
		halt()
		if t == Enum.UserInputType.Touch then
			fingers[input] = p
		end
		if not drag then
			local x0, x1, y0, y1 = range(view.Z)
			drag = { Input = input, Mouse = t == Enum.UserInputType.MouseButton1, Start = p, Last = p, V = Vector2.zero, T = os.clock(),
				Raw = Vector2.new(unband(view.X, x0, x1, Vw * BAND), unband(view.Y, y0, y1, Vh * BAND)) }
			moved = false
		end
	end))
	bag.add(UserInputService.InputChanged:Connect(function(input)
		if not alive then
			return
		end
		local t = input.UserInputType
		local p = Vector2.new(input.Position.X, input.Position.Y)
		if t == Enum.UserInputType.MouseWheel then
			if api.IsCurrent() and inside(p) and input.Position.Z ~= 0 then
				wheel(toLocal(p), input.Position.Z)
			end
			return
		end
		if t == Enum.UserInputType.MouseMovement and not drag then
			hoverAt(if api.IsCurrent() then p else nil)
			return
		end
		if t == Enum.UserInputType.Touch and fingers[input] then
			local a0, b0 = firstTwo()
			fingers[input] = p
			if b0 then -- two fingers: pinch about their middle (hard edges, no fling)
				local a1, b1 = firstTwo()
				local d0, d1 = (a0 - b0).Magnitude, (a1 - b1).Magnitude
				local m0, m1 = (a0 + b0) / 2, (a1 + b1) / 2
				moved = true
				zoomGoal = nil
				local dm = toLocal(m1) - toLocal(m0)
				view.X += dm.X
				view.Y += dm.Y
				if d0 > 8 then
					zoomAt(toLocal(m1), view.Z * d1 / d0)
				else
					applyView()
				end
				if drag then -- the drag goes on from here when a finger lifts
					drag.Raw, drag.V = Vector2.new(view.X, view.Y), Vector2.zero
					drag.Last = fingers[drag.Input] or drag.Last
				end
				return
			end
		end
		if drag and (input == drag.Input or (drag.Mouse and t == Enum.UserInputType.MouseMovement)) then
			local dv = toLocal(p) - toLocal(drag.Last)
			drag.Last = p
			if not moved and (p - drag.Start).Magnitude > 6 then
				moved = true
				hoverAt(nil)
			end
			if moved then
				local now = os.clock()
				drag.V = drag.V:Lerp(dv / math.max(now - drag.T, 1 / 240), 0.5)
				drag.T = now
				drag.Raw += dv
				local x0, x1, y0, y1 = range(view.Z)
				view.X, view.Y = band(drag.Raw.X, x0, x1, Vw * BAND), band(drag.Raw.Y, y0, y1, Vh * BAND)
				applyView(true)
			end
		end
	end))
	bag.add(UserInputService.InputEnded:Connect(function(input)
		fingers[input] = nil
		if drag and (input == drag.Input or (drag.Mouse and input.UserInputType == Enum.UserInputType.MouseButton1)) then
			local was = drag
			drag = nil
			if moved then
				tapQuietUntil = os.clock() + 0.15 -- the button under the finger may report its tap after this
				-- still moving when it let go: the tree flies on (the frame step slows it and brings it back in range)
				if os.clock() - was.T < 0.08 and was.V.Magnitude > 150 and not calm() then
					fling = if was.V.Magnitude > 3500 then was.V.Unit * 3500 else was.V
				end
			else
				tapAt(toLocal(Vector2.new(input.Position.X, input.Position.Y)))
			end
			moved = false
		end
	end))
	-- every frame: a zoom on its way; else a fling, then back inside the range from past the rubber band
	local function step(dt)
		if zoomGoal then
			local g = zoomGoal
			local z = view.Z * (g.Z / view.Z) ^ (1 - math.exp(-16 * dt))
			if math.abs(math.log(g.Z / z)) < 0.002 then
				z, zoomGoal = g.Z, nil
			end
			zoomAt(g.F, z)
			local a = anchorQA
			if a and a.F == g.F then
				local e = (toView(a.P) - a.F).Magnitude
				a.Max, a.N = math.max(a.Max, e), a.N + 1
				if not zoomGoal then
					tree:SetAttribute("Anchor", string.format("%.2f px at the end, %.2f px worst over %d frames", e, a.Max, a.N))
					anchorQA = nil
				end
			end
			return
		end
		if drag then
			return
		end
		local x0, x1, y0, y1 = range(view.Z)
		local out = Vector2.new(view.X - math.clamp(view.X, x0, x1), view.Y - math.clamp(view.Y, y0, y1))
		if fling ~= Vector2.zero then
			view.X += fling.X * dt
			view.Y += fling.Y * dt
			-- friction, much stronger while it runs on past the edge
			local fx, fy = if out.X * fling.X > 0 then 30 else 4, if out.Y * fling.Y > 0 then 30 else 4
			fling = Vector2.new(fling.X * math.exp(-fx * dt), fling.Y * math.exp(-fy * dt))
			if fling.Magnitude < 20 then
				fling = Vector2.zero
			end
			applyView(true)
		elseif out.Magnitude > 0.5 then
			local k = 1 - math.exp(-14 * dt)
			view.X -= out.X * k
			view.Y -= out.Y * k
			applyView(true)
		elseif out ~= Vector2.zero then
			applyView()
		end
	end
	bag.add(RunService.RenderStepped:Connect(function(dt)
		if alive then
			step(dt)
		end
	end))
	-- Studio QA (QASkyTreeBench): about 300 frames of pan and zoom through the same view code; the frame times go to the
	-- Tree's Bench attribute
	local function bench()
		halt()
		local z0, c0, n, times = view.Z, Vector2.new(view.X, view.Y), 0, {}
		local conn
		conn = RunService.RenderStepped:Connect(function(dt)
			n += 1
			if n > 1 then
				table.insert(times, dt)
			end
			local s = n / 300
			view.Z = math.clamp(z0 * (1 + 0.4 * math.sin(s * math.pi * 4)), zFit(), Z_MAX)
			view.X = c0.X + (math.cos(s * math.pi * 2) - 1) * Vw * 0.3
			view.Y = c0.Y + math.sin(s * math.pi * 2) * Vh * 0.3
			applyView()
			if n > 300 or not alive then
				conn:Disconnect()
				local sum, worst, slow = 0, 0, 0
				for _, ft in times do
					sum += ft
					worst = math.max(worst, ft)
					if ft > 1 / 50 then
						slow += 1
					end
				end
				if alive then
					tree:SetAttribute("Bench", string.format("%d frames, %.1f fps mean, %.1f fps worst, %d frames under 50 fps", #times, #times / math.max(sum, 1e-6), 1 / math.max(worst, 1e-6), slow))
				end
			end
		end)
		bag.add(conn)
	end
	-- a gamepad's selection pulls its node into view
	bag.add(GuiService:GetPropertyChangedSignal("SelectedObject"):Connect(function()
		local p = hitAt[GuiService.SelectedObject]
		if p and alive then
			keepInView(p)
		end
	end))

	if RunService:IsStudio() then
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeBuy"):Connect(function()
			local key = lp:GetAttribute("QASkyTreeBuy")
			if type(key) == "string" and twig[key] then
				select(key)
				showCard(true, true)
				buy()
			end
		end))
		-- "<Key>:<level>": select it and glide there at zoom 1; "all": the whole tree (as the fit button)
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeFocus"):Connect(function()
			local v = tostring(lp:GetAttribute("QASkyTreeFocus"))
			if v == "all" then
				fitAll(0.3)
				return
			end
			local key, lvl = string.match(v, "^(%w+):(%d+)$")
			local w = key and twig[key]
			if w then
				halt()
				zoomAt(Vector2.new(Vw / 2, Vh / 2), 1)
				picks += 1
				select(key, tonumber(lvl))
				focus(w.L[sel.Level].P, 0.3)
				showCard(true) -- as a tap does (the phone's drawer)
			end
		end))
		-- v4: "<Key>:<level>" lifts that node as the mouse does (anything else lets it down)
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeHover"):Connect(function()
			local key, lvl = string.match(tostring(lp:GetAttribute("QASkyTreeHover")), "^(%w+):(%d+)$")
			local w, n = key and twig[key], tonumber(lvl)
			setHover(if w and n and w.L[n] then w else nil, n)
		end))
		-- v4: "x,y" (viewport px) is a finger's tap on the bare tree
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeTap"):Connect(function()
			local x, y = string.match(tostring(lp:GetAttribute("QASkyTreeTap")), "^([%d%.]+),([%d%.]+)$")
			if x then
				tapAt(Vector2.new(tonumber(x), tonumber(y)))
			end
		end))
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeBench"):Connect(function()
			if lp:GetAttribute("QASkyTreeBench") then
				bench()
			end
		end))
	end

	------------------------------------------------------------------------------------------------------ opening
	-- the cheapest next level the player can afford, else the cheapest next level
	local function cheapest(lv, cash)
		local best, bestCost, any, anyCost = nil, math.huge, nil, math.huge
		for _, t in TW do
			local cost = t.Ladder.Costs[levelOf(t.Key, lv) + 1]
			if cost and not (t.Key == "Space" and penFull(lv)) then
				if cash >= cost and cost < bestCost then
					best, bestCost = t.Key, cost
				end
				if cost < anyCost then
					any, anyCost = t.Key, cost
				end
			end
		end
		return best or any or TW[1].Key
	end
	-- where the view opens: the bought node after the world beat, else the next levels if they all fit, else the
	-- selected one
	local function openingSpot()
		if ret then
			return twig[ret.Key].L[math.clamp(tonumber(ret.Level), 1, twig[ret.Key].Max)].P
		end
		local lv = lvNow()
		local lo, hi = nil, nil
		for _, t in TW do
			local w = twig[t.Key]
			local n = levelOf(t.Key, lv)
			if n < w.Max then
				local p = w.L[n + 1].P
				lo = if lo then Vector2.new(math.min(lo.X, p.X), math.min(lo.Y, p.Y)) else p
				hi = if hi then Vector2.new(math.max(hi.X, p.X), math.max(hi.Y, p.Y)) else p
			end
		end
		local here = twig[sel.Key].L[sel.Level].P
		if not lo then
			return here
		end
		local span = (hi - lo + Vector2.new(3, 3)) * u
		if span.X <= Vw and span.Y <= Vh then
			return lo:Lerp(hi, 0.5)
		end
		-- v3b: else the spot that shows the most levels with the selected one well inside (a phone sees a strip of it)
		local hw, hh = Vw / (2 * u), Vh / (2 * u)
		local function count(c)
			local n = 0
			for _, nodes in LAY.Nodes do
				for _, nd in nodes do
					if math.abs(nd.P.X - c.X) <= hw - 0.5 and math.abs(nd.P.Y - c.Y) <= hh - 0.5 then
						n += 1
					end
				end
			end
			return n
		end
		-- the selected level and its price bubble stay clear of the edges' fade
		local pill = twig[sel.Key].L[sel.Level].Pill or here
		local function clear(c)
			return math.abs(here.X - c.X) <= hw - 1.2 and math.abs(here.Y - c.Y) <= hh - 1
				and math.abs(pill.X - c.X) <= hw - U.PillW / 2 - 0.5 and math.abs(pill.Y - c.Y) <= hh - U.PillH / 2 - 0.5
		end
		local best, bestN = here, count(here)
		local function try(c)
			if clear(c) then
				local n = count(c)
				if n > bestN then
					best, bestN = c, n
				end
			end
		end
		for _, nodes in LAY.Nodes do
			for _, nd in nodes do
				try(nd.P)
			end
		end
		for _, t in LAY.Tiles do
			try(t)
		end
		for fx = -1, 1, 0.5 do
			for fy = -1, 1, 0.5 do
				try(here + Vector2.new(fx * (hw - 1), fy * (hh - 1)))
			end
		end
		return best
	end
	if ret then -- back from the world beat: the tree shows the level before that buy until its bloom
		shown[ret.Key] = tonumber(ret.Level) - 1
		busy[ret.Key] = 1
	end
	select(if twig[args.Key] then args.Key else cheapest(lvNow(), Kit.Num("Stardust", 0)))
	refresh()
	if ret then
		showCard(true, true) -- the phone's drawer was open on the BUY that sent the window to the world beat
	end
	focus(openingSpot())

	if ret then
		if win and winAt and not calm() then
			win.Position = winAt + UDim2.fromScale(0.8, 0)
			slideWindow(false, 0.3)
		end
		task.delay(0.25, function()
			if alive then
				playBuy(ret.Key, tonumber(ret.Level), true)
			end
		end)
	elseif not introDone then
		-- Part B: everything that grows starts hidden
		hubF.Visible, selRing.Visible = false, false
		for name, b in boughs do
			b.set(0)
			gemBy[name].Visible = false
		end
		for _, t in TW do
			local w = twig[t.Key]
			w.Twig.set(0)
			w.Head.Holder.Visible = false
			w.Plate.Visible = false
			w.Reveal = 0
		end
		refresh()
		card.Holder.Visible = false
		local function growTwig(w)
			task.spawn(function()
				UITheme.animate(w.Twig, 0.15, function(k)
					w.Twig.set(ease(k))
				end)
				task.wait(0.15)
				if not alive then
					return
				end
				w.Head.Holder.Visible = true
				UITheme.pop(w.Head.Holder, 0.3, 0.3)
				w.Plate.Visible = detail
				UITheme.pop(w.Plate, 0.4, 0.25)
				for lvl = 1, w.Max do -- every level node in order along its branch
					w.Reveal = lvl
					paintLadder(w, lvNow(), Kit.Num("Stardust", 0))
					UITheme.pop(w.Nodes[lvl].Holder, 0.2, 0.22)
					task.wait(0.035)
					if not alive then
						return
					end
				end
			end)
		end
		task.spawn(function()
			-- B1 (0.45 s): the hub pops and the three boughs grow to their forks
			sfx("BodyThud", { Volume = 0.25, Pitch = 1.3 })
			hubF.Visible = true
			UITheme.pop(hubF, 0.3, 0.3)
			for _, b in boughs do
				UITheme.animate(b, 0.3, function(k)
					b.set(ease(k))
				end)
			end
			task.wait(0.32)
			if not alive then
				return
			end
			for _, gem in gemBy do
				gem.Visible = true
				UITheme.pop(gem, 0.2, 0.25)
			end
			-- B2 (about 1.1 s): PENS, WINGS and PETS grow their tiles and levels one group after another
			for gi, group in GROUP_ORDER do
				if not alive then
					return
				end
				sfx("RingChime", { Volume = 0.3, Pitch = 0.85 + 0.15 * gi })
				for _, t in TW do
					if t.Group == group then
						growTwig(twig[t.Key])
					end
				end
				task.wait(0.22)
			end
			task.wait(0.55)
			if not alive then
				return
			end
			-- B3 (0.4 s): the card turns in like the Pets card; the prices, halos and the selection wake with it
			card.Holder.Visible = true
			if not calm() then
				card.Frame.Size = UDim2.fromScale(0.06, 0.97)
				TweenService:Create(card.Frame, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1, 1) }):Play()
				card.Sheen()
			end
			sfx("DiveWhoosh", { Volume = 0.25, Pitch = 1.6 })
			selRing.Visible = true
			introDone = true
			refresh()
			task.wait(0.3)
			if alive then
				UITheme.pop(btnHolder, 0.3, 0.3)
			end
		end)
	end

	return bag.clear
end

---------------------------------------------------------------------------------------------- Part A: the arrival
-- A short Cinematics scene at the tree before the screen opens (storyboard A1-A3, about 2.2 s). The stand frame is
-- WorldConfig.StationCFrame("SkyTree"): -Z faces the plaza, +Z runs back to the trunk (Hub.luau's collider stands at
-- z 5.6), so the hand rune is on the trunk's front about 3 studs up. v2: the crown's leaf canopy reaches about 12.9,
-- so the light now ends its climb above it (13.4).
local Arrive = { Weight = "Scene", SkipAfter = 0.3, Hold = 0.15 }
local RUNE, CROWN_AT = Vector3.new(0, 3.1, 4.3), Vector3.new(0, 13.4, 5.6)

function Arrive.Seconds(_, full)
	return if full then 2.3 else 0.2
end

function Arrive.Reach()
	return 13
end

function Arrive.Spots()
	return { Vector3.new(0, 0, 2) }
end

local function yawTurn(v, deg)
	return CFrame.Angles(0, math.rad(deg), 0):VectorToWorldSpace(v)
end

-- a shot from the direction toCam (flat) off the focus; the stage's own st.shot measures yaw from the stage instead
local function shot(st, focus, toCam, dist, height, look, fov, rate, snap)
	if st.full and st.cam then
		st.cam.SetCutsceneShot({ Focus = focus, Yaw = math.atan2(toCam.X, toCam.Z), Distance = dist, Height = height, LookHeight = look, Fov = fov, Rate = rate or 4, Snap = snap })
	end
end

local function lightOrb(at, color)
	local orb = Instance.new("Part")
	orb.Name = "SkyTreeLight"
	orb.Shape = Enum.PartType.Ball
	orb.Size = Vector3.new(0.9, 0.9, 0.9)
	orb.Material = Enum.Material.Neon
	orb.Color = color
	orb.Anchored, orb.CanCollide, orb.CanQuery, orb.CanTouch, orb.CastShadow = true, false, false, false, false
	orb.CFrame = CFrame.new(at)
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = color, 12, 2
	light.Parent = orb
	orb.Parent = workspace
	return orb
end

function Arrive.Beats(st)
	local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
	local R = FXKit.recipe
	local cf = WorldConfig.StationCFrame("SkyTree")
	local rune = (cf * CFrame.new(RUNE)).Position
	local crown = (cf * CFrame.new(CROWN_AT)).Position
	local feet = st.origin.Position
	local flat = Vector3.new(feet.X - rune.X, 0, feet.Z - rune.Z)
	local away = if flat.Magnitude > 0.5 then flat.Unit else cf.LookVector
	-- the Wing Shop stands to the tree's west: every shot swings east of the line from the trunk to the hero
	local east = if yawTurn(away, 40).X >= yawTurn(away, -40).X then 1 else -1
	local ground = cf.Position.Y
	-- A1 (0-0.65): the hero turns to the trunk and looks up; a wide three-quarter shot pushes in slowly
	st.mark("look")
	st.face(rune)
	st.pose("treeLook", 0.35)
	local mid = Vector3.new((feet.X + rune.X) / 2, ground + 2.5, (feet.Z + rune.Z) / 2)
	shot(st, mid, yawTurn(away, 40 * east), 19, 4.2, 2.6, 52, 4, true)
	if not st.wait(0.12) then
		return
	end
	shot(st, mid, yawTurn(away, 34 * east), 14.5, 3.4, 2.6, 50, 1.2)
	st.sfx("WakeChime", { Volume = 0.25, Pitch = 0.85 })
	if not st.wait(0.53) then
		return
	end
	-- A2 (0.65-1.35): over the shoulder and closer; a hand rises to the rune and a ring of light opens there. The camera
	-- rides above the wing tips and wide of them (5.5 studs straight behind put it inside a big pair of wings).
	st.mark("touch")
	st.pose("treeReach", 0.3)
	shot(st, rune, yawTurn(away, 32 * east), flat.Magnitude + 7.5, 3.6, -0.3, 50, 3.5)
	if not st.wait(0.3) then
		return
	end
	st.burst("SkyTreeTouch", function()
		return FXKit.layers(R.ring(0.6, 6, 0.45), R.twinkles(8))
	end, CFrame.new(rune), LIGHT, 0.7)
	pcall(FXKit.pulse, rune, LIGHT, 10, 0.5)
	st.sfx("RingChime", { Volume = 0.55 })
	if not st.wait(0.4) then
		return
	end
	-- A3 (1.35-2.2): the light climbs the trunk to the crown, the camera tilting up with it; the hero looks up in awe
	st.mark("climb")
	st.pose("treeAwe", 0.3)
	local orb = lightOrb(rune, LIGHT)
	st.own(orb)
	shot(st, Vector3.new(rune.X, ground + 2, rune.Z), yawTurn(away, 24 * east), 17, 1.6, 10.2, 56, 2.2)
	st.sfx("Whirl", { Volume = 0.4 })
	local path = { cf * CFrame.new(0, 6.2, 4.55), cf * CFrame.new(0, 9.4, 4.95), CFrame.new(crown) }
	for _, to in path do
		local tw = TweenService:Create(orb, TweenInfo.new(0.18, Enum.EasingStyle.Linear), { CFrame = CFrame.new(to.Position) })
		tw:Play()
		if not st.wait(0.18) then
			return
		end
	end
	st.burst("SkyTreeCrown", function()
		return FXKit.layers(R.ring(2, 18, 0.55), R.stars(12, 20), R.twinkles(10))
	end, CFrame.new(crown), LIGHT, 1)
	pcall(FXKit.pulse, crown, LIGHT, 16, 0.6)
	st.sfx("WingFlapBig", { Volume = 0.5 })
	orb.Transparency = 1
	st.wait(0.35)
end

function Arrive.Brief(_st) end -- the screen opens at once (Reduced Motion, a quick repeat, no room for the camera)

-- the hero's poses, added at run time only where the name is free (BodyPose.luau itself is not edited; its poses stay)
local posesDone = false
local function registerPoses()
	if posesDone then
		return
	end
	posesDone = true
	local ok, BodyPose = pcall(function()
		return require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose"))
	end)
	if ok and BodyPose.POSES then
		local function D(x, y, z)
			return Vector3.new(math.rad(x), math.rad(y or 0), math.rad(z or 0))
		end
		local P = BodyPose.POSES
		P.treeLook = P.treeLook or { Waist = D(4), Neck = D(24), LArm = D(6, 0, -10), RArm = D(6, 0, 10), LElbow = D(14), RElbow = D(14), LKnee = D(-4), RKnee = D(-4) }
		P.treeReach = P.treeReach or { Waist = D(-3), Neck = D(14), LArm = D(10, 0, -14), RArm = D(92, 0, 6), LElbow = D(18), RElbow = D(14), LKnee = D(-6), RKnee = D(-6) }
		P.treeAwe = P.treeAwe or { Waist = D(9), Neck = D(32), LArm = D(48, 0, -34), RArm = D(70, 0, 28), LElbow = D(34), RElbow = D(22), LKnee = D(-5), RKnee = D(-5) }
	end
end

local registered, waiting = false, false

-- the hut's prompt: Part A, then the screen. open(name) opens a screen (HUDController.OpenScreen).
function SkyTreeScreen.Arrive(ctx, open)
	if waiting then
		return
	end
	local cine = ctx and ctx.Get and ctx.Get("Cinematics")
	if not cine or type(cine.Request) ~= "function" then
		open("SkyTree")
		return
	end
	if not registered then
		registered = true
		registerPoses()
		cine.Register("SkyTree", Arrive)
		cine.Finished:Connect(function(kind, how)
			if kind ~= "SkyTree" or not waiting then
				return
			end
			waiting = false
			if how == "abort" or (how == "drop" and not Kit.near(WorldConfig.Hub.SkyTree)) then
				return
			end
			open("SkyTree")
		end)
	end
	waiting = true
	if not cine.Request("SkyTree", {}, { Ttl = 3 }) then
		waiting = false
		open("SkyTree")
	end
end

---------------------------------------------------------------------------------------------- Part E: the buy beat
-- Day 24 (review of v1: "the hero doesn't act on each buy"): about 1.5 s. Cinematics closes the window (already slid
-- aside) when the scene starts and opens it again with Return when it ends (Buy.Reopen; not after an abort).
-- E1 the hero lays a hand on the rune, E2 a light in the twig's colour climbs the trunk and runs out along its bough on
-- the hut, E3 that bough flashes in its colour (a Highlight on the hut's WingL / WingR, the Training crown a burst).
local Buy = { Weight = "Scene", SkipAfter = 0.25, Hold = 0.1 }
-- the light's way from the trunk to each bough's leaves in the stand frame, on the pens' side (x is mirrored for the
-- pets'). Off tools/art/hub_shops.py: the side boughs run (0.6, 5.4) > (3.1, 6.45) > (5.3, 7.25) and (0.4, 7.4) >
-- (1.85, 9.0) > (3.05, 10.2) as (x, height) at the trunk's depth 5.6, each with its canopy about 0.75 above the end;
-- Training's runs up the trunk to (0, 11) under the crown's canopy.
local BOUGH_PATH = {
	Space = { Vector3.new(0, 5.5, 5.1), Vector3.new(3.1, 6.55, 5.6), Vector3.new(5.3, 7.35, 5.6), Vector3.new(5.3, 8.05, 5.7) },
	Income = { Vector3.new(0, 7.5, 5.1), Vector3.new(1.85, 9.1, 5.6), Vector3.new(3.05, 10.3, 5.6), Vector3.new(3.05, 10.95, 5.7) },
	Training = { Vector3.new(0, 6.2, 4.55), Vector3.new(0, 9.4, 4.95), Vector3.new(0, 11.1, 5.6), Vector3.new(0, 11.9, 5.65) },
}
BOUGH_PATH.Luck, BOUGH_PATH.Bag = BOUGH_PATH.Income, BOUGH_PATH.Space

-- Studio QA: the flash may be held for a capture; the hold is part of the scene, so Cinematics' watchdog (Seconds + 3)
-- does not cut it (a cut scene does not reopen the window)
local function beatHold()
	return math.max(RunService:IsStudio() and tonumber(Players.LocalPlayer:GetAttribute("QASkyTreeBeatHold")) or 0, 0)
end

function Buy.Seconds(_, full)
	return if full then 1.6 + beatHold() else 0.1
end

function Buy.Reach()
	return 13
end

function Buy.Spots()
	return { Vector3.new(0, 0, 2) }
end

function Buy.Reopen(data)
	return { Key = data.Key, Return = { Key = data.Key, Level = data.Level } }
end

-- the hut's side boughs (HubSkyTreeWingL holds the pens' twigs, WingR the pets') and the side the pens' boughs are on
-- in the stand frame (+1 / -1)
local function hutParts(cf)
	local island = workspace:FindFirstChild("HubIsland")
	local wl = island and island:FindFirstChild("HubSkyTreeWingL", true)
	local wr = island and island:FindFirstChild("HubSkyTreeWingR", true)
	local pens = 1
	if wl and wl:IsA("BasePart") then
		pens = if cf:PointToObjectSpace(wl.Position).X >= 0 then 1 else -1
	elseif wr and wr:IsA("BasePart") then
		pens = if cf:PointToObjectSpace(wr.Position).X >= 0 then -1 else 1
	end
	return wl, wr, pens
end

function Buy.Beats(st)
	local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
	local R = FXKit.recipe
	local t = BY_KEY[st.data.Key] or BY_KEY.Training
	local g = GROUPS[t.Group]
	local cf = WorldConfig.StationCFrame("SkyTree")
	local wl, wr, pens = hutParts(cf)
	local sx = if t.Group == "Pens" then pens elseif t.Group == "Pets" then -pens else 0
	local path = {}
	for _, p in BOUGH_PATH[t.Key] do
		table.insert(path, (cf * CFrame.new(p.X * sx, p.Y, p.Z)).Position)
	end
	local tip = path[#path]
	local rune = (cf * CFrame.new(RUNE)).Position
	local feet = st.origin.Position
	local flat = Vector3.new(feet.X - rune.X, 0, feet.Z - rune.Z)
	local away = if flat.Magnitude > 0.5 then flat.Unit else cf.LookVector
	local east = if yawTurn(away, 40).X >= yawTurn(away, -40).X then 1 else -1
	local ground = cf.Position.Y
	-- E1 (0-0.45): the hero turns to the trunk and lays a hand on the rune; over the shoulder, east of the line
	st.mark("touch")
	st.face(rune)
	st.pose("treeReach", 0.25)
	shot(st, rune, yawTurn(away, 30 * east), flat.Magnitude + 8, 3.6, -0.2, 50, 4, true)
	if not st.wait(0.28) then
		return
	end
	st.burst("SkyTreeTouch", function()
		return FXKit.layers(R.ring(0.6, 6, 0.45), R.twinkles(8))
	end, CFrame.new(rune), LIGHT, 0.7)
	pcall(FXKit.pulse, rune, LIGHT, 10, 0.45)
	st.sfx("RingChime", { Volume = 0.5 })
	if not st.wait(0.17) then
		return
	end
	-- E2 (0.45-0.95): a light in the twig's colour climbs the trunk and runs out along its bough; the camera tilts up
	st.mark("climb")
	st.pose("treeAwe", 0.3)
	local orb = lightOrb(rune, g.Pair[1])
	st.own(orb)
	-- the hero buys from wherever they stand (often at the prompt, ~14 studs out): the camera stays 10 studs behind
	-- them and swings wider, so they stay a small figure at the frame's side instead of filling it
	shot(st, Vector3.new(rune.X, ground + 2, rune.Z), yawTurn(away, 32 * east), math.max(17.5, flat.Magnitude + 10), 1.6, tip.Y - ground - 2.5, 56, 2.6)
	st.sfx("Whirl", { Volume = 0.35 })
	for _, to in path do
		TweenService:Create(orb, TweenInfo.new(0.12, Enum.EasingStyle.Linear), { CFrame = CFrame.new(to) }):Play()
		if not st.wait(0.12) then
			return
		end
	end
	-- E3 (0.95-1.5): the bough flashes in its colour, a burst of light and stars in its leaves
	st.mark("flash")
	TweenService:Create(orb, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = Vector3.new(2.6, 2.6, 2.6), Transparency = 1 }):Play()
	st.burst("SkyTreeBough", function()
		return FXKit.layers(R.ring(1.6, 14, 0.5), R.stars(10, 16), R.twinkles(10))
	end, CFrame.new(tip), g.Pair[2], 0.9)
	pcall(FXKit.pulse, tip, g.Pair[1], 14, 0.55)
	st.sfx("WingFlapBig", { Volume = 0.45 })
	local part = if t.Group == "Pens" then wl elseif t.Group == "Pets" then wr else nil
	local h = nil
	if part and part:IsA("BasePart") then
		h = Instance.new("Highlight")
		h.Name = "SkyTreeFlash"
		h.Adornee = part
		h.DepthMode = Enum.HighlightDepthMode.Occluded
		h.FillColor = g.Pair[1]
		h.OutlineColor = Color3.new(1, 1, 1)
		h.FillTransparency, h.OutlineTransparency = 1, 1
		h.Parent = part
		st.own(h)
		TweenService:Create(h, TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { FillTransparency = 0.35, OutlineTransparency = 0.15 }):Play()
	end
	if not st.wait(0.3 + beatHold()) then
		return
	end
	if h then
		TweenService:Create(h, TweenInfo.new(0.3), { FillTransparency = 1, OutlineTransparency = 1 }):Play()
	end
	st.wait(0.25)
end

function Buy.Brief(_st) end -- the window never left: it plays the whole buy itself (Build's Resume)

local buyRegistered = false
registerBuy = function(cine)
	if buyRegistered then
		return
	end
	buyRegistered = true
	registerPoses()
	cine.Register("SkyTreeBuy", Buy)
	cine.Finished:Connect(function(kind)
		if kind ~= "SkyTreeBuy" then
			return
		end
		lastBeat = os.clock()
		if RunService:IsStudio() then
			Players.LocalPlayer:SetAttribute("QASkyTreeBeatEnd", lastBeat) -- QA: the true gap before a quick second buy
		end
		local wb = buyWaiting
		buyWaiting = nil
		if wb and wb.Alive() then
			wb.Resume() -- the brief form or a dropped request: the window never closed
		end
		-- else the scene closed the window and Cinematics opens it again with Return (Buy.Reopen)
	end)
end

return SkyTreeScreen
