--!nocheck
-- SkyTreeScreen (Day 23, owner: "Make another hut similar to the wing upgrades thats basically a skill tree to upgrade
-- there"): the screen of the Sky Tree, the hut beside the Wing Shop (WorldConfig.Hub.SkyTree, Hub.luau buildSkyTree)
-- and the one place every ShopConfig ladder is bought (the Shop lost its Upgrades tab, so Bag Size and Pen Space were
-- on sale nowhere). Storyboard: qa/canvas/13-upgrade-hut/v1-storyboard.html (tools/upgrade_hut_board.py).
-- The tree is presentation only. Costs, effects and level counts are ShopConfig's, every buy is HubAction "BuyLevel"
-- { Key } checked by the server (HubServer), and no twig waits on another.
--   Layout (a Full TSR window over the blurred world): the tree on a glass box on the left, the stat card on the right.
--   A bark trunk rises from the box's foot and fans into five twigs, grouped as the hut's prop has them: PENS (Space,
--   Income) green on the left, WINGS (Training) cyan in the middle, PETS (Luck, Bag) violet on the right. One node per
--   level, leaves alternating either side of the stem, the last one bigger (the crown). A node is owned (gold), next
--   (the twig's colour, a pulsing halo and a price bubble: lime when affordable, red when short) or locked (frosted).
--   The stems and leaf stalks turn gold up to the last owned level.
--   A tap on a twig puts it on the card: icon tile with rays, name, what it does, Lv n / max with a bar, old > new and
--   the button (lime BUY with the price, slate NEED $X MORE, gold MAX). Hovering a node (tapping it on a phone) shows
--   that level's price and change in a tip.
--   Opening (Part B): the trunk grows, the PENS, WINGS and PETS boughs grow one after another with their nodes popping
--   bottom to top, then the card slides in. Every buy (Part C, never blocking the next press): BUY squashes and the
--   money counts down, a light runs from the trunk's foot to the node and gilds the stem behind it, the node blooms
--   (pop, rays, ring, feathers, a small shake), the new value counts up beside it, then the next node wakes with its
--   price. The last level of a twig (Part D) crowns it: a gold star, a sweep up the twig and "<NAME> MAXED!". The card
--   always shows the true next level at once, so a quick second press never buys at a price the card did not show.
--   Reduced Motion: no growth, travel or bloom; the states change in place.
--   SkyTreeScreen.Arrive(ctx, open): the hut's prompt (WorldBillboards). Part A, a short Cinematics scene at the tree:
--   the hero turns to the trunk and looks up, raises a hand to the rune, the light climbs the trunk to the crown, then
--   the screen opens. Its brief form (Reduced Motion, a repeat within 25 s, no room for the camera) opens it at once.
-- Studio QA seams (tools/sky_tree_shots.py), LocalPlayer attributes: QASkyTreeBuy = a ladder key presses BUY on that
-- twig; QASkyTreeTip = "<Key>:<level>" shows that node's tip (a mouse hover misses under device emulation).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local SkyTreeScreen = {}
SkyTreeScreen.Window = { Layout = "Full", Look = "TSR" }

local C = UITheme.Colors
local rgb = Color3.fromRGB
local GOLD = rgb(255, 210, 63)
local GOLD_PAIR = { rgb(255, 240, 150), rgb(255, 170, 25) }
local CREAM = rgb(246, 236, 210)
local BARK = { rgb(196, 138, 82), rgb(126, 82, 44) }
local FROST = { rgb(255, 255, 255), rgb(205, 226, 255) }
-- the three groups in the hut prop's colours (tools/art/hub_shops.py HubSkyTree); Text = the name's gradient
local GROUPS = {
	Pens = { Pair = { rgb(165, 255, 150), rgb(36, 184, 70) }, Text = "Cash" },
	Wings = { Pair = { rgb(150, 240, 255), rgb(24, 146, 238) }, Text = "Cyan" },
	Pets = { Pair = { rgb(226, 182, 255), rgb(142, 72, 230) }, Text = { rgb(240, 214, 255), rgb(170, 100, 245) } },
}
-- the twigs, left to right (X = the stem's place across the tree box)
local TWIGS = {
	{ Key = "Space", Label = "SPACE", Group = "Pens", X = 0.085, Does = "One more space in your pen" },
	{ Key = "Income", Label = "INCOME", Group = "Pens", X = 0.29, Does = "Multiplies everything your pen earns" },
	{ Key = "Training", Label = "TRAINING", Group = "Wings", X = 0.5, Does = "Wing Power a second while you train" },
	{ Key = "Luck", Label = "LUCK", Group = "Pets", X = 0.71, Does = "Better odds of rare pets" },
	{ Key = "Bag", Label = "BAG", Group = "Pets", X = 0.915, Does = "Pets your bag can carry" },
}

-- the tree's box and the card on the body (centre x, y, w, h)
local TREE = { 0.335, 0.5, 0.65, 0.98 }
local CARD = { 0.835, 0.5, 0.31, 0.98 }
-- in the tree box (x across, y down): the trunk's foot and top, where the stems leave the boughs, the first and the
-- highest node. 15 levels at most (Training, Income); the shorter twigs keep the same step.
local FOOT, TRUNK_TOP, BASE, NODE0, NODE_TOP = 0.955, 0.845, 0.78, 0.715, 0.06
local STEP = (NODE0 - NODE_TOP) / 14
local NODE, CROWN, LEAF = 0.05, 1.32, 0.032 -- node height (box heights), crown scale, leaf stalk (box widths)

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

local function levelOf(key, lv)
	local _, n = ShopConfig.LadderValue(key, lv)
	return n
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
local function hitButton(parent, name, x, y, w, h, z)
	local b = Instance.new("TextButton")
	b.Name = name
	b.AnchorPoint = Vector2.new(0.5, 0.5)
	b.Position = UDim2.fromScale(x, y)
	b.Size = UDim2.fromScale(w, h)
	b.BackgroundTransparency = 1
	b.BorderSizePixel = 0
	b.Text = ""
	b.AutoButtonColor = false
	b.ZIndex = z
	b.Parent = parent
	return b
end

local function setPair(gui, pair)
	local g = gui:FindFirstChildOfClass("UIGradient")
	if g then
		g.Color = ColorSequence.new(pair[1], pair[2])
	end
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

	local tree = Kit.slab(body, { Name = "Tree", Rect = TREE, Corner = 0.045, ZIndex = z0 + 1 })
	local treeAt = tree.Position
	local zt = tree.ZIndex
	local Wc, Hc = math.max(d.W * TREE[3], 1), math.max(d.H * TREE[4], 1) -- the box in px
	local function wide(h) -- a length of h box heights as a share of the box's width
		return h * Hc / Wc
	end
	-- a capsule from (x1, y1) to (x2, y2) in box shares, th box heights thick; set(u) draws its first u
	local function capsule(name, x1, y1, x2, y2, th, z, color, pair)
		local f = UITheme.frame(tree, { Name = name, Color = color or C.White, ZIndex = z })
		if pair then
			UITheme.gradient(f, pair, 90)
		end
		UITheme.corner(f, 0.5)
		local dx, dy = (x2 - x1) * Wc, (y2 - y1) * Hc
		local len = math.sqrt(dx * dx + dy * dy)
		f.Rotation = math.deg(math.atan2(dy, dx))
		local s = { Frame = f, U = 1 }
		function s.set(u)
			u = math.clamp(u, 0, 1)
			s.U = u
			f.Position = UDim2.fromScale(x1 + (x2 - x1) * u / 2, y1 + (y2 - y1) * u / 2)
			f.Size = UDim2.fromScale((len * u + th * Hc) / Wc, th)
			f.Visible = u > 0
		end
		s.set(1)
		return s
	end

	-- the trunk and its roots
	local trunk = capsule("Trunk", 0.5, FOOT, 0.5, TRUNK_TOP, 0.07, zt + 3, nil, BARK)
	UITheme.stroke(trunk.Frame, 0.08, C.Ink, Enum.ApplyStrokeMode.Border)
	local roots = {}
	for i, x in { 0.445, 0.555 } do
		roots[i] = capsule("Root" .. i, 0.5, FOOT - 0.025, x, FOOT + 0.01, 0.03, zt + 2, nil, BARK)
		UITheme.stroke(roots[i].Frame, 0.12, C.Ink, Enum.ApplyStrokeMode.Border)
	end

	-- the selected twig's soft column
	local picked = UITheme.frame(tree, { Name = "Selected", Color = C.White, Transparency = 0.8, ZIndex = zt + 1 })
	UITheme.corner(picked, 0.4)

	local twig = {}
	local selected = nil
	local shown = {} -- key -> the level the tree shows while a buy of that twig plays (nil = the saved level)
	local busy = {} -- key -> buys pressed and not yet played out
	local presses = {} -- { Key, Done } waiting for their HubActionResult, oldest first
	local introDone = calm()
	local select, showTip, hideTip -- forward

	for _, t in TWIGS do
		local l = ShopConfig.LadderByKey[t.Key]
		local g = GROUPS[t.Group]
		local max = #l.Costs
		local topY = NODE0 - (max - 1) * STEP
		local w = { Def = t, Ladder = l, Group = g, Max = max, TopY = topY, Nodes = {} }
		twig[t.Key] = w
		w.Bough = capsule("Bough" .. t.Key, 0.5, TRUNK_TOP, t.X, BASE, 0.026, zt + 2, nil, BARK)
		UITheme.stroke(w.Bough.Frame, 0.12, C.Ink, Enum.ApplyStrokeMode.Border)
		w.Stem = capsule("Stem" .. t.Key, t.X, BASE, t.X, topY, 0.013, zt + 4, CREAM)
		UITheme.stroke(w.Stem.Frame, 0.2, C.Ink, Enum.ApplyStrokeMode.Border)
		w.Lit = capsule("Lit" .. t.Key, t.X, BASE, t.X, topY, 0.017, zt + 5, GOLD)
		UITheme.stroke(w.Lit.Frame, 0.16, C.Ink, Enum.ApplyStrokeMode.Border)
		w.Lit.set(0)
		-- twigs left of the middle lean their first leaf inward, those right of it too
		local first = if t.X < 0.5 then 1 else -1
		for i = 1, max do
			local crown = i == max
			local h = if crown then NODE * CROWN else NODE
			local side = if i % 2 == 1 then first else -first
			local x, y = t.X + side * LEAF, NODE0 - (i - 1) * STEP
			local leaf = capsule(t.Key .. "Leaf" .. i, t.X, y, x, y, 0.011, zt + 4, CREAM)
			UITheme.stroke(leaf.Frame, 0.2, C.Ink, Enum.ApplyStrokeMode.Border)
			local holder = UITheme.frame(tree, { Name = t.Key .. "Node" .. i, Transparency = 1, Size = UDim2.fromScale(wide(h), h), Position = UDim2.fromScale(x, y), ZIndex = zt + 7 })
			local disc = UITheme.frame(holder, { Name = "Disc", ZIndex = zt + 8 })
			local grad = UITheme.gradient(disc, FROST, 90)
			UITheme.corner(disc, 0.5)
			local stroke = UITheme.stroke(disc, 0.1, C.Ink, Enum.ApplyStrokeMode.Border)
			local star = nil
			if crown then
				star = UITheme.icon(holder, "icon_star", { Name = "Star", Size = UDim2.fromScale(0.86, 0.86), ZIndex = zt + 10 })
				star.Visible = false
			end
			local node = { Holder = holder, Disc = disc, Grad = grad, Stroke = stroke, Star = star, Leaf = leaf, X = x, Y = y, H = h, Side = side, I = i }
			w.Nodes[i] = node
			-- a node's own tip on hover; a phone's nodes are too small to tap one by one, so there the column below does it
			if not d.Touch then
				local hit = hitButton(holder, "Hit", 0.5, 0.5, 1.4, 1.4, zt + 12)
				hit.MouseEnter:Connect(function()
					showTip(t.Key, i)
				end)
				hit.MouseLeave:Connect(function()
					hideTip(node)
				end)
				hit.Activated:Connect(function(input)
					select(t.Key)
					if input and input.UserInputType == Enum.UserInputType.Touch then
						showTip(t.Key, i, 2.4)
					end
				end)
			end
		end
		-- the column from above its top node to below its chip, never shorter than 0.3 box heights (one-node Space was
		-- 36 px on a phone, under the 44 px thumb rule)
		local colTop = math.min(topY - 0.045, BASE + 0.085 - 0.3)
		local col = hitButton(tree, "Pick" .. t.Key, t.X, (colTop + BASE + 0.085) / 2, 0.19, BASE + 0.085 - colTop, zt + 5)
		col.Activated:Connect(function(input)
			select(t.Key)
			if input and input.UserInputType == Enum.UserInputType.Touch then -- a tap shows the next level (the top one once maxed)
				showTip(t.Key, math.min(levelOf(t.Key, levels()) + 1, max), 2.4)
			end
		end)
		local chipH = math.max(0.042, 17 / Hc)
		w.Chip = UITheme.pill(tree, { Name = "Chip" .. t.Key, Size = UDim2.fromScale(wide(chipH) * (0.56 * #t.Label + 1.3), chipH), Position = UDim2.fromScale(t.X, BASE), ZIndex = zt + 9, Text = t.Label, Kind = "Slate", Stroke = 0.08 })
		setPair(w.Chip, g.Pair)
		local bubH = math.max(0.045, 19 / Hc)
		w.Price = UITheme.pill(tree, { Name = "Price" .. t.Key, Size = UDim2.fromScale(wide(bubH) * 2.9, bubH), ZIndex = zt + 14, Text = "", Kind = "LimeTSR", Stroke = 0.08 })
		w.Price.Visible = false
		w.Halo = UITheme.glow(tree, UDim2.fromScale(t.X, NODE0), UDim2.fromScale(wide(NODE * 2.6), NODE * 2.6), g.Pair[1], 0.85, zt + 6)
		if w.Halo then
			w.Halo.Visible = false
			Kit.loop(w.Halo, 0.65, { ImageTransparency = 0.65 })
		end
	end

	-- the hover / tap tip
	local tip = Kit.slab(tree, { Name = "Tip", Corner = 0.25, ZIndex = zt + 26 })
	local tipH = math.max(0.11, 40 / Hc)
	local tipW = math.min(0.4, wide(tipH) * 3.4)
	tip.Size = UDim2.fromScale(tipW, tipH)
	tip.Visible = false
	local tipTop = Kit.text(tip, { Name = "Top", Text = "", Rect = { 0.5, 0.31, 0.9, 0.4 }, ZIndex = tip.ZIndex + 2, Stroke = 0.12 })
	local tipLow = Kit.text(tip, { Name = "Low", Text = "", Rect = { 0.5, 0.71, 0.9, 0.4 }, ZIndex = tip.ZIndex + 2, Stroke = 0.12 })
	UITheme.gradText(tipLow, "Gold")
	local tipFor, tipToken = nil, 0
	showTip = function(key, i, seconds)
		local w = twig[key]
		local node = w.Nodes[i]
		local l = w.Ladder
		tipTop.Text = string.format("Lv %d  -  %s", i, if i <= levelOf(key, levels()) then "OWNED" else cashText(l.Costs[i]))
		tipLow.Text = valueText(key, l.Values[i]) .. "  >  " .. valueText(key, l.Values[i + 1])
		local x = math.clamp(node.X, tipW / 2 + 0.01, 1 - tipW / 2 - 0.01)
		local y = node.Y - node.H / 2 - tipH / 2 - 0.012
		if y - tipH / 2 < 0.005 then
			y = node.Y + node.H / 2 + tipH / 2 + 0.012
		end
		tip.Position = UDim2.fromScale(x, y)
		tip.Visible = true
		tipFor = node
		tipToken += 1
		if seconds then
			local my = tipToken
			task.delay(seconds, function()
				if tipToken == my then
					tip.Visible = false
				end
			end)
		end
	end
	hideTip = function(node)
		if tipFor == node then
			tip.Visible = false
			tipFor = nil
		end
	end

	-- the stat card
	local card = Kit.slab(body, { Name = "Card", Rect = CARD, Corner = 0.06, ZIndex = z0 + 1 })
	local cardAt = card.Position
	local zc = card.ZIndex
	local cardH = math.max(d.H * CARD[4], 1)
	local tile = Kit.slab(card, { Name = "Tile", Rect = { 0.5, 0.195, 0.84, 0.3 }, Pair = GROUPS.Pens.Pair, Corner = 0.14, Rays = 0.3, RaysSpin = 24, ZIndex = zc + 1 })
	local icon = nil
	local nameText = Kit.text(card, { Name = "LadderName", Text = "", Rect = { 0.5, 0.41, 0.92, 0.08 }, ZIndex = zc + 3, Stroke = 0.12 })
	local doesText = Kit.text(card, { Name = "Does", Text = "", Rect = { 0.5, 0.48, 0.92, 0.05 }, ZIndex = zc + 3, Stroke = 0.1 })
	local levelText = Kit.text(card, { Name = "Level", Text = "", Rect = { 0.5, 0.55, 0.6, 0.05 }, ZIndex = zc + 3, Stroke = 0.1 })
	local track = UITheme.frame(card, { Name = "Track", Color = Kit.TSR.Track, Size = UDim2.fromScale(0.78, 0.026), Position = UDim2.fromScale(0.5, 0.6), ZIndex = zc + 2 })
	UITheme.corner(track, 0.5)
	local fill = UITheme.frame(track, { Name = "Fill", Size = UDim2.fromScale(0, 1), Position = UDim2.fromScale(0, 0.5), ZIndex = zc + 3 })
	UITheme.gradient(fill, GOLD_PAIR, 90)
	UITheme.corner(fill, 0.5)
	local changeText = Kit.text(card, { Name = "Change", Text = "", Rect = { 0.5, 0.695, 0.92, 0.085 }, ZIndex = zc + 3, Stroke = 0.12 })
	UITheme.gradText(changeText, "Gold")
	local buy -- forward
	local bh = math.max(0.12, (if d.Touch then 46 else 34) / cardH)
	local btn, btnHolder = Kit.button(card, { Name = "Buy", Text = "BUY", Kind = "LimeTSR", Rect = { 0.5, 0.97 - bh / 2 - 0.015, 0.84, bh }, ZIndex = zc + 3, OnActivated = function()
		buy()
	end })
	local btnAt = btnHolder.Position

	-- the money, in the top bar beside the title (it counts down on a buy)
	local moneyText = nil
	local shownCash = Kit.Num("Stardust", 0)
	if d.TabsArea then
		local pill = Kit.slab(d.TabsArea, { Name = "SkyTreeMoney", Rect = { 0.2, 0.5, 0.38, 0.92 }, Pair = Kit.TSR.Well, Foot = false, Corner = 0.5, Light = 0.2, ZIndex = d.TabsArea.ZIndex + 1 })
		bag.add(function()
			pill:Destroy()
		end)
		UITheme.icon(pill, "icon_cash", { Name = "Icon", Size = UDim2.fromScale(0.24, 0.95), Position = UDim2.fromScale(0.13, 0.5), ZIndex = pill.ZIndex + 2 })
		moneyText = Kit.text(pill, { Name = "Amount", Text = cashText(shownCash), Rect = { 0.6, 0.5, 0.7, 0.72 }, ZIndex = pill.ZIndex + 2, Stroke = 0.12 })
		UITheme.gradText(moneyText, "Cash")
	end
	local function setMoney(n)
		if moneyText and n ~= shownCash then
			local from = shownCash
			shownCash = n
			UITheme.countTo(moneyText, from, n, 0.45, { Prefix = "$" })
		end
	end

	------------------------------------------------------------------------------------------------------ painting
	local function paintTwig(w, lv, cash)
		local key = w.Def.Key
		local n = levelOf(key, lv)
		local show = math.min(n, shown[key] or n)
		for i, node in w.Nodes do
			local state = if i <= show then "owned" elseif i == show + 1 then "next" else "locked"
			if node.State ~= state then
				node.State = state
				if state == "owned" then
					node.Grad.Color = ColorSequence.new(GOLD_PAIR[1], GOLD_PAIR[2])
					node.Disc.BackgroundTransparency = 0
					node.Stroke.Color, node.Stroke.Transparency = C.Ink, 0
				elseif state == "next" then
					node.Grad.Color = ColorSequence.new(w.Group.Pair[1], w.Group.Pair[2])
					node.Disc.BackgroundTransparency = 0
					node.Stroke.Color, node.Stroke.Transparency = C.White, 0
				else -- locked: frosted, never a dark block
					node.Grad.Color = ColorSequence.new(FROST[1], FROST[2])
					node.Disc.BackgroundTransparency = 0.55
					node.Stroke.Color, node.Stroke.Transparency = C.White, 0.3
				end
				node.Leaf.Frame.BackgroundColor3 = if state == "owned" then GOLD else CREAM
				if node.Star then
					node.Star.Visible = state == "owned"
				end
			end
		end
		if not introDone then
			return
		end
		if not w.Gilding then
			w.Lit.set(if show > 0 then (BASE - w.Nodes[show].Y) / (BASE - w.TopY) else 0)
		end
		-- the next node's halo and price (hidden while a buy of this twig still plays)
		local nextNode = w.Nodes[show + 1]
		local on = nextNode ~= nil and (busy[key] or 0) == 0
		w.Price.Visible = on
		w.NextNode = if on then nextNode else nil
		if w.Halo then
			w.Halo.Visible = on
		end
		if not on then
			return
		end
		if w.Halo then
			w.Halo.Position = UDim2.fromScale(nextNode.X, nextNode.Y)
		end
		local cost = w.Ladder.Costs[show + 1]
		local full = key == "Space" and penFull(lv)
		local label = w.Price:FindFirstChild("Label")
		if label then
			label.Text = if full then "FULL" else cashText(cost)
		end
		setPair(w.Price, UITheme.Gradients[if full then "Slate" elseif cash >= cost then "LimeTSR" else "Red"])
	end

	-- Every price sits beside its next node, at its height. Two twigs can aim theirs into the same gap (Luck's and Bag's
	-- did), and on a phone a bubble is taller than a level step, so the sides are chosen together: of every mix (at most
	-- 2^5) the one with the fewest overlaps, then the most bubbles on their node's own side. Only a bubble that still
	-- overlaps one placed before it steps a bubble height up or down.
	local function placePrices()
		local items = {}
		for _, t in TWIGS do
			local w = twig[t.Key]
			local node = w.NextNode
			if w.Price.Visible and node then
				local bw = w.Price.Size.X.Scale
				local reach = wide(node.H) / 2 + 0.008 + bw / 2
				local xs = {}
				for _, s in { node.Side, -node.Side } do -- its own side first
					local x = node.X + s * reach
					if x - bw / 2 >= 0.01 and x + bw / 2 <= 0.99 then
						table.insert(xs, x)
					end
				end
				table.insert(items, { W = w, Node = node, Xs = if #xs > 0 then xs else { node.X } })
			end
		end
		if #items == 0 then
			return
		end
		local bw, bh = items[1].W.Price.Size.X.Scale, items[1].W.Price.Size.Y.Scale -- every bubble has the same size
		local function overlap(ax, ay, bx, by)
			return math.abs(ax - bx) < bw + 0.004 and math.abs(ay - by) < bh + 0.004
		end
		local pick, best, bestScore = {}, {}, math.huge
		local function try(i)
			if i > #items then
				local score = 0
				for a, A in items do
					score += if pick[a] > 1 then 1 else 0
					for b = a + 1, #items do
						local B = items[b]
						if overlap(A.Xs[pick[a]], A.Node.Y, B.Xs[pick[b]], B.Node.Y) then
							score += 100
						end
					end
				end
				if score < bestScore then
					best, bestScore = table.clone(pick), score
				end
				return
			end
			for k = 1, #items[i].Xs do
				pick[i] = k
				try(i + 1)
			end
		end
		try(1)
		local placed, nudged = {}, 0
		for a, it in items do
			local x, y = it.Xs[best[a]], it.Node.Y
			for _, k in { 0, -1, 1, -2, 2 } do
				local cy = it.Node.Y + k * (bh + 0.006)
				local clear = true
				for _, p in placed do
					if overlap(x, cy, p.X, p.Y) then
						clear = false
						break
					end
				end
				if clear then
					y = cy
					break
				end
			end
			nudged += if y ~= it.Node.Y then 1 else 0
			it.W.Price.Position = UDim2.fromScale(x, y)
			it.W.PriceAt = { Node = it.Node, X = x, Y = y }
			table.insert(placed, { X = x, Y = y })
		end
		tree:SetAttribute("PriceNudged", nudged) -- tools/sky_tree_shots.py reports it: 0 = every price at its node's height
	end

	local cardKey = nil
	local function paintCard(lv, cash)
		local w = twig[selected]
		if not w then
			return
		end
		local key = w.Def.Key
		if cardKey ~= key then
			cardKey = key
			local g = tile:FindFirstChildOfClass("UIGradient")
			if g then
				g.Color = Kit.slabSeq(w.Group.Pair)
			end
			if icon then
				icon:Destroy()
			end
			icon = UITheme.icon(tile, w.Ladder.Icon, { Name = "Icon", Size = UDim2.fromScale(0.7, 0.7), ZIndex = zc + 4 })
			nameText.Text = string.upper(w.Ladder.Name)
			UITheme.gradText(nameText, w.Group.Text)
			doesText.Text = w.Def.Does
		end
		local v, n, cost, nextV = ShopConfig.LadderValue(key, lv)
		levelText.Text = string.format("Lv %d / %d", n, w.Max)
		fill.Size = UDim2.fromScale(n / w.Max, 1)
		fill.Position = UDim2.fromScale(n / w.Max / 2, 0.5)
		fill.Visible = n > 0
		if cost then
			changeText.Text = valueText(key, v) .. "  >  " .. valueText(key, nextV)
			if key == "Space" and penFull(lv) then
				Kit.setButton(btn, "PEN IS FULL", "Slate", true)
			elseif cash >= cost then
				Kit.setButton(btn, "BUY  " .. cashText(cost), "LimeTSR", false)
			else
				Kit.setButton(btn, "NEED " .. cashText(cost - cash) .. " MORE", "Slate", true)
			end
		else
			changeText.Text = valueText(key, v) .. "  MAX"
			Kit.setButton(btn, "MAX", "Gold", true)
		end
	end

	local function refresh()
		if not alive then
			return
		end
		local lv, cash = levels(), Kit.Num("Stardust", 0)
		for _, t in TWIGS do
			paintTwig(twig[t.Key], lv, cash)
		end
		placePrices()
		paintCard(lv, cash)
		setMoney(cash)
	end

	select = function(key)
		local w = twig[key]
		if not w then
			return
		end
		local changed = selected ~= key
		selected = key
		picked.BackgroundColor3 = w.Group.Pair[1]
		picked.Position = UDim2.fromScale(w.Def.X, (BASE + w.TopY) / 2 + 0.005)
		picked.Size = UDim2.fromScale(0.165, BASE - w.TopY + 0.11)
		if changed and introDone then
			UITheme.pop(w.Chip, 0.8, 0.25)
			UITheme.pop(tile, 0.9, 0.25)
			sfx("UIClick")
		end
		paintCard(levels(), Kit.Num("Stardust", 0))
	end

	------------------------------------------------------------------------------------------------------ motion
	local function shake(gui, base, amp, secs)
		if calm() then
			return
		end
		UITheme.animate(gui, secs, function(u)
			local k = (1 - u) * amp
			gui.Position = base + UDim2.fromScale(math.sin(u * 47) * k, math.cos(u * 39) * k * 0.7)
		end)
	end

	-- a light that runs along pts (box shares) in `total` seconds; onSeg(i, seconds) as each piece starts
	local function travel(pts, total, onSeg)
		local orb = UITheme.glow(tree, UDim2.fromScale(pts[1][1], pts[1][2]), UDim2.fromScale(wide(NODE * 1.8), NODE * 1.8), C.White, 0.95, zt + 18)
		local core = UITheme.frame(orb or tree, { Name = "Core", Color = rgb(255, 250, 220), Size = if orb then UDim2.fromScale(0.36, 0.36) else UDim2.fromScale(wide(NODE * 0.6), NODE * 0.6), ZIndex = zt + 19 })
		UITheme.corner(core, 0.5)
		local mover = orb or core
		local lens, sum = {}, 0
		for i = 1, #pts - 1 do
			local dx, dy = (pts[i + 1][1] - pts[i][1]) * Wc, (pts[i + 1][2] - pts[i][2]) * Hc
			lens[i] = math.sqrt(dx * dx + dy * dy)
			sum += lens[i]
		end
		for i = 1, #pts - 1 do
			local secs = total * lens[i] / math.max(sum, 1)
			if onSeg then
				onSeg(i, secs)
			end
			mover.Position = UDim2.fromScale(pts[i][1], pts[i][2])
			TweenService:Create(mover, TweenInfo.new(math.max(secs, 0.01), Enum.EasingStyle.Linear), { Position = UDim2.fromScale(pts[i + 1][1], pts[i + 1][2]) }):Play()
			task.wait(secs)
			if not alive then
				break
			end
		end
		mover:Destroy()
	end

	local function burstRays(node, k, secs)
		local rays = UITheme.rays(tree, { Alpha = 0.5, Size = node.H * k, Position = UDim2.fromScale(node.X, node.Y), Spin = 5, ZIndex = zt + 6, Color = GOLD })
		if rays then
			TweenService:Create(rays, TweenInfo.new(secs * 0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, secs * 0.4), { ImageTransparency = 1 }):Play()
			task.delay(secs + 0.1, function()
				rays:Destroy()
			end)
		end
	end

	-- C3: the node blooms (pop, rays, a ring, feathers, a small shake)
	local function bloom(node)
		UITheme.pop(node.Holder, 0.6, 0.4)
		sfx("RingChime", { Volume = 0.5 })
		burstRays(node, 4.2, 1.1)
		local ringImage = UITheme.image("vfx_ring")
		if ringImage then
			local ring = Instance.new("ImageLabel")
			ring.Name = "Bloom"
			ring.AnchorPoint = Vector2.new(0.5, 0.5)
			ring.BackgroundTransparency = 1
			ring.Image = ringImage
			ring.Position = UDim2.fromScale(node.X, node.Y)
			ring.SizeConstraint = Enum.SizeConstraint.RelativeYY
			ring.Size = UDim2.fromScale(node.H, node.H)
			ring.ZIndex = zt + 13
			ring.Parent = tree
			TweenService:Create(ring, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(node.H * 4.5, node.H * 4.5), ImageTransparency = 1 }):Play()
			task.delay(0.5, function()
				ring:Destroy()
			end)
		end
		Kit.feathers(tree, UDim2.fromScale(node.X, node.Y), GOLD, 6, zt + 16)
		shake(tree, treeAt, 0.003, 0.25)
	end

	-- C4: the new value counts up beside the node and settles with a pop
	local function countUp(w, node, level)
		local key = w.Def.Key
		local from, to = w.Ladder.Values[level], w.Ladder.Values[level + 1]
		local h = math.max(0.055, 22 / Hc)
		-- in the spot this node's price bubble had (placePrices kept it clear of the other twigs), a little wider
		local at = w.PriceAt
		local lw = w.Price.Size.X.Scale * 1.15
		local x, y = node.X + node.Side * (wide(node.H) / 2 + 0.012 + lw / 2), node.Y
		if at and at.Node == node then
			x, y = at.X, at.Y
		elseif x - lw / 2 < 0.01 or x + lw / 2 > 0.99 then
			x = node.X - node.Side * (wide(node.H) / 2 + 0.012 + lw / 2)
		end
		local lab = Kit.text(tree, { Name = "CountUp", Text = valueText(key, from), Rect = { x, y, lw, h }, ZIndex = zt + 22, Stroke = 0.14 })
		UITheme.gradText(lab, "Gold")
		UITheme.pop(lab, 0.5, 0.25)
		UITheme.animate(lab, 0.5, function(u)
			lab.Text = valueText(key, from + (to - from) * ease(u))
		end)
		task.delay(0.52, function()
			if alive and lab.Parent then
				UITheme.pop(lab, 1.3, 0.25)
				sfx("CoinGain", { Volume = 0.35 })
			end
		end)
		task.delay(1.35, function()
			if lab.Parent then
				TweenService:Create(lab, TweenInfo.new(0.3), { Position = lab.Position - UDim2.fromScale(0, 0.03), TextTransparency = 1 }):Play()
				task.delay(0.32, function()
					lab:Destroy()
				end)
			end
		end)
	end

	-- D1: the last level crowns the twig: a gold star, a sweep up the stem, "<NAME> MAXED!"
	local function crownTwig(w)
		local crown = w.Nodes[w.Max]
		sfx("Fanfare", { Volume = 0.5 })
		burstRays(crown, 6, 1.6)
		local sweep = capsule("Sweep", w.Def.X, BASE, w.Def.X, w.TopY, 0.03, zt + 6, C.White)
		sweep.Frame.BackgroundTransparency = 0.25
		sweep.set(0)
		UITheme.animate(sweep, 0.4, function(u)
			sweep.set(ease(u))
		end)
		task.delay(0.5, function()
			TweenService:Create(sweep.Frame, TweenInfo.new(0.35), { BackgroundTransparency = 1 }):Play()
			task.delay(0.4, function()
				sweep.Frame:Destroy()
			end)
		end)
		local text = string.upper(w.Ladder.Name) .. " MAXED!"
		local h = math.max(0.075, 26 / Hc)
		local lw = math.min(0.62, wide(h) * 0.6 * #text)
		local x = math.clamp(w.Def.X, lw / 2 + 0.01, 1 - lw / 2 - 0.01)
		local y = math.clamp((BASE + w.TopY) / 2, h, 0.55) -- above the chip row even for a short twig (Space, Bag)
		local slam = Kit.text(tree, { Name = "Maxed", Text = text, Rect = { x, y, lw, h }, ZIndex = zt + 30, Stroke = 0.14 })
		slam.Rotation = -6
		UITheme.gradText(slam, "Gold")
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

	-- one buy's Part C (about 2 s); it never holds the button, and a second buy of the same twig plays after it
	local function playBuy(key, level)
		local w = twig[key]
		local node = w and w.Nodes[level]
		sfx("Purchase")
		if not node or calm() then
			release(key)
			return
		end
		task.spawn(function()
			-- C2 (0.5 s): a light runs from the trunk's foot up the bough and the stem to the node, gilding the stem
			sfx("DiveWhoosh", { Volume = 0.3, Pitch = 1.35 })
			local before = w.Nodes[level - 1]
			local fromU = if before then (BASE - before.Y) / (BASE - w.TopY) else 0
			local toU = (BASE - node.Y) / (BASE - w.TopY)
			-- pieces: 1 the trunk, 2 the bough, 3 the stem up to the node's height, 4 the leaf stalk
			travel({ { 0.5, FOOT }, { 0.5, TRUNK_TOP }, { w.Def.X, BASE }, { w.Def.X, node.Y }, { node.X, node.Y } }, 0.5, function(i, secs)
				if i == 3 then
					w.Gilding = true
					UITheme.animate(w.Lit, secs, function(u)
						w.Lit.set(fromU + (toU - fromU) * u)
					end)
				end
			end)
			w.Gilding = false
			if not alive then
				return
			end
			-- C3 (0.4 s): the node blooms
			shown[key] = math.max(shown[key] or 0, level)
			refresh()
			bloom(node)
			-- C4 (0.65 s): its new value counts up beside it
			countUp(w, node, level)
			task.wait(0.65)
			if not alive then
				return
			end
			-- C5 (0.4 s): the next node wakes with its price; D1 when that was the crown
			release(key)
			local nextNode = w.Nodes[level + 1]
			if nextNode and (busy[key] or 0) == 0 then
				UITheme.pop(nextNode.Holder, 0.6, 0.3)
				UITheme.pop(w.Price, 0.2, 0.35)
				sfx("RevealPop", { Volume = 0.3 })
			end
			if level >= w.Max then
				crownTwig(w)
			end
		end)
	end

	buy = function()
		local w = twig[selected]
		if not w then
			return
		end
		local key = w.Def.Key
		local lv = levels()
		local _, n, cost = ShopConfig.LadderValue(key, lv)
		if not cost then
			return
		end
		UITheme.pop(btnHolder, 0.86, 0.3) -- C1: the press squashes the button
		if shown[key] == nil then
			shown[key] = n -- the tree holds this twig until the buy's own bloom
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
				playBuy(press.Key, tonumber(info.Level) or 0)
			else
				release(press.Key)
				if not ok then
					shake(btnHolder, btnAt, 0.02, 0.3)
				end
			end
		end))
	end
	Kit.watch(bag, { "Levels" }, { "Stardust", "MaxPedestals" }, refresh)
	if RunService:IsStudio() then
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeBuy"):Connect(function()
			local key = lp:GetAttribute("QASkyTreeBuy")
			if type(key) == "string" and twig[key] then
				select(key)
				buy()
			end
		end))
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeTip"):Connect(function() -- "<Key>:<level>" shows that node's tip
			local key, i = string.match(tostring(lp:GetAttribute("QASkyTreeTip")), "^(%a+):(%d+)$")
			local w = key and twig[key]
			if w and w.Nodes[tonumber(i)] then
				showTip(key, tonumber(i), 3)
			end
		end))
	end

	------------------------------------------------------------------------------------------------------ opening
	-- the cheapest next level the player can afford, else the cheapest next level
	local function cheapest(lv, cash)
		local best, bestCost, any, anyCost = nil, math.huge, nil, math.huge
		for _, t in TWIGS do
			local _, _, cost = ShopConfig.LadderValue(t.Key, lv)
			if cost and not (t.Key == "Space" and penFull(lv)) then
				if cash >= cost and cost < bestCost then
					best, bestCost = t.Key, cost
				end
				if cost < anyCost then
					any, anyCost = t.Key, cost
				end
			end
		end
		return best or any or "Training"
	end
	select(if type(args) == "table" and twig[args.Key] then args.Key else cheapest(levels(), Kit.Num("Stardust", 0)))
	refresh()

	if not introDone then
		-- Part B: everything that grows starts hidden
		trunk.set(0)
		for _, r in roots do
			r.set(0)
		end
		picked.Visible = false
		for _, t in TWIGS do
			local w = twig[t.Key]
			w.Bough.set(0)
			w.Stem.set(0)
			w.Chip.Visible = false
			for _, node in w.Nodes do
				node.Leaf.set(0)
				node.Holder.Visible = false
			end
		end
		card.Position = cardAt + UDim2.fromScale(0.25, 0)
		card.Visible = false
		local function growTwig(w)
			task.spawn(function()
				UITheme.animate(w.Bough, 0.16, function(u)
					w.Bough.set(ease(u))
				end)
				task.wait(0.16)
				if not alive then
					return
				end
				w.Chip.Visible = true
				UITheme.pop(w.Chip, 0.4, 0.25)
				UITheme.animate(w.Stem, 0.3, function(u)
					w.Stem.set(ease(u))
				end)
				for _, node in w.Nodes do
					node.Leaf.set(1)
					node.Holder.Visible = true
					UITheme.pop(node.Holder, 0.2, 0.22)
					task.wait(0.3 / #w.Nodes)
					if not alive then
						return
					end
				end
			end)
		end
		task.spawn(function()
			-- B1 (0.45 s): the trunk grows up from the foot
			sfx("BodyThud", { Volume = 0.25, Pitch = 1.3 })
			UITheme.animate(trunk, 0.4, function(u)
				trunk.set(ease(u))
				for _, r in roots do
					r.set(u)
				end
			end)
			task.wait(0.42)
			-- B2 (1.0 s): PENS, WINGS, PETS grow one after another, their nodes popping bottom to top
			for gi, group in { "Pens", "Wings", "Pets" } do
				if not alive then
					return
				end
				sfx("RingChime", { Volume = 0.3, Pitch = 0.85 + 0.15 * gi })
				for _, t in TWIGS do
					if t.Group == group then
						growTwig(twig[t.Key])
					end
				end
				task.wait(0.3)
			end
			task.wait(0.3)
			if not alive then
				return
			end
			-- B3 (0.45 s): the card slides in from the right; the lit stems, halos and prices wake with it
			card.Visible = true
			TweenService:Create(card, TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = cardAt }):Play()
			sfx("DiveWhoosh", { Volume = 0.25, Pitch = 1.6 })
			picked.Visible = true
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
-- z 5.6), so the hand rune is on the trunk's front about 3 studs up and the crown about 12.5.
local Arrive = { Weight = "Scene", SkipAfter = 0.3, Hold = 0.15 }
local RUNE, CROWN_AT = Vector3.new(0, 3.1, 4.3), Vector3.new(0, 12.4, 5.6)
local LIGHT = rgb(255, 214, 90)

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
	local orb = Instance.new("Part")
	orb.Name = "SkyTreeLight"
	orb.Shape = Enum.PartType.Ball
	orb.Size = Vector3.new(0.9, 0.9, 0.9)
	orb.Material = Enum.Material.Neon
	orb.Color = LIGHT
	orb.Anchored, orb.CanCollide, orb.CanQuery, orb.CanTouch, orb.CastShadow = true, false, false, false, false
	orb.CFrame = CFrame.new(rune)
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = LIGHT, 12, 2
	light.Parent = orb
	orb.Parent = workspace
	st.own(orb)
	shot(st, Vector3.new(rune.X, ground + 2, rune.Z), yawTurn(away, 24 * east), 17, 1.6, 9.5, 56, 2.2)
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
		local ok, BodyPose = pcall(function()
			return require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose"))
		end)
		if ok and BodyPose.POSES then
			local function D(x, y, z)
				return Vector3.new(math.rad(x), math.rad(y or 0), math.rad(z or 0))
			end
			-- added at run time, only where the name is free (BodyPose.luau itself is not edited; its poses stay as they are)
			local P = BodyPose.POSES
			P.treeLook = P.treeLook or { Waist = D(4), Neck = D(24), LArm = D(6, 0, -10), RArm = D(6, 0, 10), LElbow = D(14), RElbow = D(14), LKnee = D(-4), RKnee = D(-4) }
			P.treeReach = P.treeReach or { Waist = D(-3), Neck = D(14), LArm = D(10, 0, -14), RArm = D(92, 0, 6), LElbow = D(18), RElbow = D(14), LKnee = D(-6), RKnee = D(-6) }
			P.treeAwe = P.treeAwe or { Waist = D(9), Neck = D(32), LArm = D(48, 0, -34), RArm = D(70, 0, 28), LElbow = D(34), RElbow = D(22), LKnee = D(-5), RKnee = D(-5) }
		end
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

return SkyTreeScreen
