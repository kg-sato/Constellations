--!nocheck
-- SkyTreeScreen (Day 23, owner: "Make another hut similar to the wing upgrades thats basically a skill tree to upgrade
-- there"): the screen of the Sky Tree, the hut beside the Wing Shop (WorldConfig.Hub.SkyTree, Hub.luau buildSkyTree)
-- and the one place every ShopConfig ladder is bought (the Shop lost its Upgrades tab, so Bag Size and Pen Space were
-- on sale nowhere). Storyboard: qa/canvas/13-upgrade-hut/v1-storyboard.html (tools/upgrade_hut_board.py).
-- The tree is presentation only. Costs, effects and level counts are ShopConfig's, every buy is HubAction "BuyLevel"
-- { Key } checked by the server (HubServer), and no upgrade waits on another.
-- v2 (Day 24, owner on the v1 phone card: "The tree is way too linear. Look at the structural design of skill trees in
-- other games ... Make it in the TSR style of UI. Have the 3D side panel look too"): a radial skill tree, after the
-- common shapes of game skill trees (a start hub whose category branches fan out and fork, as in Path of Exile's radial
-- tree and Sorcerer King's central node with category-coloured branches; big skill nodes with small level nodes after
-- them, as in PolyShift; far levels hidden until they are near, as Roblox upgrade trees do).
--   Window: the Pets screen's TSR chassis (glass panel, title and X over its edge) with the tilted 3D stat card
--   (Kit.card3D) beside it. In the panel a gold hub sits at the bottom with soft rays behind it. Three thick boughs in
--   the group colours fan out of it to three fork gems: PENS (green) on the left forks into SPACE and INCOME, WINGS
--   (blue) runs straight up into TRAINING, PETS (violet) on the right forks into LUCK and BAG. Each upgrade is a big TSR
--   tile with its icon, a level chip ("3/15") and a name plate as big as TSR's tabs. From the tile a short chain of
--   level nodes curves outward: the last owned level (lit in the branch colour, glowing), the next level (a big white
--   node in the branch colour's ring with a pulsing halo and its price hanging on its foot: lime when affordable, red
--   when short, slate FULL), as many locked levels as fit (frosted) and a "+N" cap for the rest. The links between
--   nodes light up as they are owned. A maxed upgrade shows a gold star node with MAX. Every size is worked out from
--   the panel's size in px, so a phone, a tablet and a monitor each get a fan that fits (fewer locked levels, chains
--   that curl up, plates beside the tile where there is no room under it).
--   A tap on a tile or the next node puts that upgrade on the 3D card: its name, its group tag, its tile with rays, a
--   dark box with the level and a meter, old > new, what it does, and the button (lime BUY with the price, slate NEED
--   $X MORE, gold MAX). Hovering a node (tapping on a phone) shows that level's price and change in a tip. Tiles, tags,
--   words and buttons are the shared TSR kit (ScreenKit Kit.tsrTile / Kit.tsrPill / Kit.textStyle, UITheme.TSRButton).
--   Opening (Part B): the hub pops, the boughs grow to their forks, then PENS, WINGS and PETS grow their tiles and
--   chains one group after another, then the card flips in. Every buy (Part C, never blocking the next press): BUY
--   squashes and the money counts down; a light runs from the hub up the bough and the chain to the next node; the node
--   lights up and blooms (pop, rays, a ring, feathers, a small shake) and its new value counts up under it; then the
--   chain steps on: every level slides one node back (the old owned one sinks into the tile), the next level grows big
--   with its price and the cap counts down. The last level (Part D) crowns the upgrade: a gold star node, a sweep along
--   the chain and "<NAME> MAXED!". The card always shows the true next level at once, so a quick second press never
--   buys at a price the card did not show.
--   Part E, the world beat (the owner's cutscene standard: the hero acts on a buy): the window slides aside, the hero
--   lays a hand on the trunk's rune, a light climbs to the bought upgrade's bough on the hut and that bough flashes in its
--   colour (about 1.5 s, skippable), then the window slides back and plays the bloom, the count-up and the step on. As
--   with every Cinematics scene, a repeat under 25 s, Reduced Motion and AutoTest take the brief form: the window
--   stays and plays the whole buy itself.
--   Reduced Motion: no growth, travel, bloom or beat; the states change in place.
--   SkyTreeScreen.Arrive(ctx, open): the hut's prompt (WorldBillboards). Part A, a short Cinematics scene at the tree:
--   the hero turns to the trunk and looks up, raises a hand to the rune, the light climbs the trunk to the crown, then
--   the screen opens. Its brief form (Reduced Motion, a repeat within 25 s, no room for the camera) opens it at once.
--   SkyTreeScreen.Quiet(): true for a few seconds after a Sky Tree buy; HUDController then shows no toast and no
--   screen flash for it (the tree shows the buy itself).
-- Studio QA seams (tools/sky_tree_shots.py), LocalPlayer attributes: QASkyTreeBuy = a ladder key presses BUY on that
-- upgrade; QASkyTreeTip = "<Key>:<level>" shows that node's tip (a mouse hover misses under device emulation);
-- QASkyTreeBeatHold = seconds the world beat holds on its flash (so a capture lands on it). QASkyTreeBeatEnd (read only)
-- = os.clock() when the last world beat ended.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local TextService = game:GetService("TextService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local SkyTreeScreen = {}
-- the Pets screen's chassis: a TSR glass panel (the tree) and the tilted 3D card beside it, as tall as the window
SkyTreeScreen.Window = { Look = "TSR", Size = { 0.6, 0.72 }, Side = { Aspect = Kit.CARD3D.Aspect } }

local C = UITheme.Colors
local rgb = Color3.fromRGB
local GOLD = rgb(255, 210, 63)
local GOLD_PAIR = { rgb(255, 240, 150), rgb(255, 170, 25) }
local GOLD_EDGE = rgb(122, 61, 0)
local FROST = { rgb(255, 255, 255), rgb(212, 228, 255) }
local FROST_EDGE = rgb(112, 140, 184)
local INK = Kit.INK or rgb(0, 53, 70)
local LIGHT = rgb(255, 214, 90) -- the rune's light on the hut (Parts A and E)
-- the three groups in the hut prop's colours (tools/art/hub_shops.py HubSkyTree). Angle = the bough's direction from
-- the hub (degrees, counter-clockwise from the right), Pair = a lit node, Deep = its edge, Tone = the rarity whose TSR
-- tile tone the tiles borrow (Kit.tsrTone: Uncommon green, Rare blue, Epic violet)
local GROUPS = {
	Pens = { Name = "PENS", Angle = 147, Pair = { rgb(165, 255, 150), rgb(36, 184, 70) }, Deep = rgb(12, 88, 34), Tone = "Uncommon" },
	Wings = { Name = "WINGS", Angle = 90, Pair = { rgb(150, 240, 255), rgb(24, 146, 238) }, Deep = rgb(6, 60, 146), Tone = "Rare" },
	Pets = { Name = "PETS", Angle = 33, Pair = { rgb(226, 182, 255), rgb(142, 72, 230) }, Deep = rgb(66, 22, 136), Tone = "Epic" },
}
-- the upgrades, left to right. Angle = the tile's direction from the hub, Bend = how far the level chain turns at
-- each node (degrees; the outer chains curl up, like branches toward the light)
local TWIGS = {
	{ Key = "Space", Label = "SPACE", Group = "Pens", Angle = 168, Bend = -10, Does = "One more space in your pen" },
	{ Key = "Income", Label = "INCOME", Group = "Pens", Angle = 126, Bend = -5, Does = "Multiplies everything your pen earns" },
	{ Key = "Training", Label = "TRAINING", Group = "Wings", Angle = 90, Bend = 0, Does = "Wing Power a second while you train" },
	{ Key = "Luck", Label = "LUCK", Group = "Pets", Angle = 54, Bend = 5, Does = "Better odds of rare pets" },
	{ Key = "Bag", Label = "BAG", Group = "Pets", Angle = 12, Bend = 10, Does = "Pets your bag can carry" },
}
local BY_KEY = {}
for _, t in TWIGS do
	BY_KEY[t.Key] = t
end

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

-- the levels a chain's nodes show, from the tile outward: nOwned owned nodes, the next node, nLocked locked nodes; the
-- next node holds the top level once maxed. Returns (levels by node, maxed, how many levels the "+N" cap hides).
local function slotLevels(max, show, nOwned, nLocked)
	local maxed = show >= max
	local top = if maxed then max else show + 1
	local t = {}
	for k = 1, nOwned do
		local l = top - (nOwned + 1 - k)
		t[k] = if l >= 1 then l else nil
	end
	t[nOwned + 1] = top
	for k = 1, nLocked do
		local l = top + k
		t[nOwned + 1 + k] = if not maxed and l <= max then l else nil
	end
	return t, maxed, if maxed then 0 else math.max(0, max - top - nLocked)
end
do -- self-check of the node maths (runs once at load)
	local t, maxed, rest = slotLevels(15, 0, 1, 2)
	assert(t[1] == nil and t[2] == 1 and t[3] == 2 and t[4] == 3 and rest == 12 and not maxed, "SkyTree nodes")
	t, maxed, rest = slotLevels(5, 5, 1, 2)
	assert(t[1] == 4 and t[2] == 5 and t[3] == nil and rest == 0 and maxed, "SkyTree nodes at max")
	t, maxed, rest = slotLevels(1, 0, 1, 0)
	assert(t[1] == nil and t[2] == 1 and rest == 0 and not maxed, "SkyTree nodes of a one-level upgrade")
	t, maxed, rest = slotLevels(13, 4, 1, 1)
	assert(t[1] == 4 and t[2] == 5 and t[3] == 6 and rest == 7 and not maxed, "SkyTree nodes mid-way")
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

-- boxes are { X, Y, W, H } in px, centred
local function touches(a, b, pad)
	pad = pad or 0
	return math.abs(a.X - b.X) * 2 < a.W + b.W + 2 * pad and math.abs(a.Y - b.Y) * 2 < a.H + b.H + 2 * pad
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

	-- the tree fills the panel; every length below is in px of it
	local tree = UITheme.frame(body, { Name = "Tree", Transparency = 1, ZIndex = z0 + 1 })
	local treeAt = tree.Position
	local zt = tree.ZIndex
	local Wc, Hc = math.max(d.W, 1), math.max(d.H, 1)
	local function at(p)
		return UDim2.fromScale(p.X / Wc, p.Y / Hc)
	end
	local function sz(w, h)
		return UDim2.fromScale(w / Wc, (h or w) / Hc)
	end

	------------------------------------------------------------------------------------------------- the layout
	-- sizes in px (a phone's panel is about 230 px tall, a 1080p PC's about 720)
	local roomy = Hc >= 420
	local margin = math.clamp(0.02 * Hc, 4, 14)
	local hubR = math.clamp(0.085 * Hc, 22, 62)
	local headS = math.clamp(0.13 * Hc, 40, 94)
	local nodeS = math.clamp(0.07 * Hc, 24, 50)
	local nodeN = math.clamp(0.105 * Hc, 36, 76)
	local badgeH = math.clamp(0.045 * Hc, 18, 32)
	local plateH = math.clamp(0.058 * Hc, 20, 44)
	local gap = math.clamp(0.014 * Hc, 3, 11)
	local boughW = math.clamp(0.04 * Hc, 10, 28)
	local twigW = math.clamp(0.028 * Hc, 7, 20)
	local linkW = math.clamp(0.02 * Hc, 5, 14)
	local gemS = math.clamp(0.05 * Hc, 12, 34)
	local edgePx = if roomy then 3 else 2
	local priceW = math.max(nodeN * 1.3, badgeH * 3.2)
	local capW = badgeH * 2.3
	local hitMin = if d.Touch then 44 else 0

	-- the hub at the bottom middle; forks and tiles on an ellipse round it that fills the panel
	local hub = Vector2.new(Wc / 2, Hc - hubR - margin)
	local ax, ay = Wc / 2 - margin, hub.Y - margin
	local function ell(deg, f)
		local r = math.rad(deg)
		return Vector2.new(hub.X + ax * f * math.cos(r), hub.Y - ay * f * math.sin(r))
	end
	local FORK_F = if roomy then 0.24 else 0.2
	local forks = {}
	for name, g in GROUPS do
		forks[name] = ell(g.Angle, FORK_F)
	end
	local function within(c, w, h) -- half a pixel of slack: the hub sits exactly on the bottom margin, and rounding tipped it out
		return c.X - w / 2 >= margin - 0.5 and c.X + w / 2 <= Wc - margin + 0.5 and c.Y - h / 2 >= margin - 0.5 and c.Y + h / 2 <= Hc - margin + 0.5
	end
	-- a name plate is as wide as its word at 13 px needs (every label keeps 12 px at least: UITheme.textSize)
	local need = {}
	for _, t in TWIGS do
		need[t.Key] = TextService:GetTextSize(t.Label, 13, UITheme.Font, Vector2.new(1e4, 1e4)).X / 0.84 + 2
	end
	-- a chain of level nodes out of a tile: the owned node, the next node (its price on its foot), k locked nodes and
	-- the cap. It starts away from the hub; squeeze turns that start toward straight up, curl bends it harder at each
	-- node. ok = everything inside the panel; without needCap a cap that would leave the panel is left off (the tile's
	-- chip and the card still count the levels).
	local function chainOf(t, hd, mx, k, squeeze, curl, needCap)
		local dir = (hd - hub).Unit
		local ang = 90 + (math.deg(math.atan2(-dir.Y, dir.X)) - 90) * squeeze
		local seq = { { "owned", nodeS }, { "next", nodeN } }
		for _ = 1, k do
			table.insert(seq, { "locked", nodeS })
		end
		if mx > 1 + k then
			table.insert(seq, { "cap", badgeH })
		end
		local c = { Slots = {}, NLocked = k }
		local ok, pos, prevS, prev = true, hd, headS, nil
		for _, e in seq do
			local kind, s = e[1], e[2]
			local r = math.rad(ang)
			local u = Vector2.new(math.cos(r), -math.sin(r))
			local p = pos + u * ((prevS + s) / 2 + gap)
			if kind == "next" and prev then -- the price hangs on the node's foot: push on until it clears the owned node
				for _ = 1, 40 do
					if not touches({ X = p.X, Y = p.Y + s / 2 + badgeH * 0.05, W = priceW, H = badgeH }, { X = prev.X, Y = prev.Y, W = nodeS, H = nodeS }, gap * 0.5) then
						break
					end
					p += u * 2
				end
			end
			pos = p
			if kind == "cap" then
				local inside = within(p, capW, badgeH)
				c.Cap = if inside then p else nil
				ok = ok and (inside or not needCap)
			else
				table.insert(c.Slots, { Kind = kind, P = p, S = s })
				ok = ok and within(p, s, s)
				if kind == "next" then
					c.Price = Vector2.new(p.X, p.Y + s / 2 + badgeH * 0.05)
					ok = ok and within(c.Price, priceW, badgeH)
				end
			end
			prev = p
			prevS = if kind == "cap" then badgeH else s
			ang += t.Bend * curl
		end
		return c, ok
	end
	local TURNS = { { 1, 1 }, { 1, 2 }, { 1, 3 }, { 0.75, 1 }, { 0.75, 2 }, { 0.5, 1 }, { 0.5, 2 }, { 0.3, 1 } } -- { squeeze, curl }
	-- one fan shape: { Training's tile, the inner tiles at least, the outer tiles } as shares of the ellipse. Returns
	-- the tiles, chains and plates, and how bad it is (a plate too short for its word, an overlap, a piece off the panel)
	local function fit(shape)
		local f90, fInMin, fSide = shape[1], shape[2], shape[3]
		-- the inner tiles stand far enough out for Training's plate to fit between them (when they are level with it)
		local fIn = if f90 >= fInMin then math.max(fInMin, (need.Training / 2 + headS / 2 + gap) / (ax * math.abs(math.cos(math.rad(BY_KEY.Income.Angle))))) else fInMin
		local heads, chains = {}, {}
		for _, t in TWIGS do
			heads[t.Key] = ell(t.Angle, if t.Angle == 90 then f90 elseif t.Angle > 20 and t.Angle < 160 then fIn else fSide)
		end
		-- as many locked nodes as fit (two on a big panel, one on a phone); a chain that does not fit turns up, and only
		-- when no turn fits does it drop its +N cap
		for _, t in TWIGS do
			local mx = #ShopConfig.LadderByKey[t.Key].Costs
			local found, last = nil, nil
			for _, needCap in { true, false } do
				for _, turn in TURNS do
					for k = math.min(if roomy then 2 else 1, mx - 1), 0, -1 do
						local c, ok = chainOf(t, heads[t.Key], mx, k, turn[1], turn[2], needCap)
						last = c
						if ok then
							found = c
							break
						end
					end
					if found then
						break
					end
				end
				if found then
					break
				end
			end
			chains[t.Key] = found or last
		end
		local boxes = { { Key = "hub", Name = "hub", X = hub.X, Y = hub.Y, W = 2 * hubR, H = 2 * hubR } }
		for _, t in TWIGS do
			local hd, c = heads[t.Key], chains[t.Key]
			table.insert(boxes, { Key = t.Key, Name = "head", Head = true, X = hd.X, Y = hd.Y, W = headS, H = headS })
			for i, sl in c.Slots do
				table.insert(boxes, { Key = t.Key, Name = "node" .. i, X = sl.P.X, Y = sl.P.Y, W = sl.S, H = sl.S })
			end
			table.insert(boxes, { Key = t.Key, Name = "price", X = c.Price.X, Y = c.Price.Y, W = priceW, H = badgeH })
			if c.Cap then
				table.insert(boxes, { Key = t.Key, Name = "cap", X = c.Cap.X, Y = c.Cap.Y, W = capW, H = badgeH })
			end
		end
		-- the name plates: under the tile (sliding sideways to the free run of its row, never past the tile's edge), else
		-- beside the tile away from the middle
		local plates, faults = {}, {}
		for _, key in { "Training", "Income", "Luck", "Space", "Bag" } do
			local hd = heads[key]
			local nominal = math.max(plateH * (if roomy then 3.3 else 3), need[key])
			local cy = hd.Y + headS / 2 + plateH * 0.15
			local lo, hi = margin, Wc - margin
			for _, b in boxes do
				if b.Key ~= key and math.abs(b.Y - cy) * 2 < b.H + plateH then
					if b.X >= hd.X then
						hi = math.min(hi, b.X - b.W / 2 - gap)
					else
						lo = math.max(lo, b.X + b.W / 2 + gap)
					end
				end
			end
			local w = math.max(0, math.min(nominal, hi - lo))
			local cx = math.clamp(hd.X, lo + w / 2, math.max(lo + w / 2, hi - w / 2))
			local slide = headS * 0.45
			if math.abs(cx - hd.X) > slide then -- too far from its tile: back under it, with what fits there
				cx = if cx < hd.X then hd.X - slide else hd.X + slide
				w = math.max(0, math.min(nominal, 2 * math.min(cx - lo, hi - cx)))
			end
			local best = { X = cx, Y = cy, W = w, H = plateH }
			local side = if hd.X > hub.X + 1 then 1 elseif hd.X < hub.X - 1 then -1 else 0
			if w < need[key] and side ~= 0 then
				local o = { X = hd.X + side * (headS / 2 + gap + nominal / 2), Y = hd.Y, W = nominal, H = plateH }
				local free = within(Vector2.new(o.X, o.Y), o.W, o.H)
				for _, b in boxes do
					if free and not (b.Key == key and b.Head) and touches(o, b, gap * 0.5) then
						free = false
					end
				end
				if free then
					best = o
				end
			end
			if best.W < need[key] then
				table.insert(faults, string.format("short %s %d/%d", key, math.floor(best.W), math.floor(need[key])))
			end
			best.W = math.max(best.W, plateH * 1.6)
			plates[key] = best
			table.insert(boxes, { Key = key, Name = "plate", X = best.X, Y = best.Y, W = best.W, H = best.H })
		end
		for i, a in boxes do
			if not within(Vector2.new(a.X, a.Y), a.W, a.H) then
				table.insert(faults, "off " .. a.Key .. "." .. a.Name)
			end
			for j = i + 1, #boxes do
				local b = boxes[j]
				if a.Key ~= b.Key and touches(a, b) then
					table.insert(faults, a.Key .. "." .. a.Name .. "/" .. b.Key .. "." .. b.Name)
				end
			end
		end
		local nodes = 0
		for _, c in chains do
			nodes += c.NLocked
		end
		return { Heads = heads, Chains = chains, Plates = plates, Bad = #faults, Faults = faults, Nodes = nodes }
	end
	-- the fan shapes, tried in turn (a short phone panel lowers Training and lifts the inner tiles); the first that
	-- fits everything wins, else the one with the fewest faults
	local SHAPES = if roomy then { { 0.44, 0.44, 0.44 }, { 0.4, 0.5, 0.5 }, { 0.36, 0.56, 0.52 } }
		else { { 0.4, 0.4, 0.5 }, { 0.34, 0.52, 0.5 }, { 0.3, 0.58, 0.54 }, { 0.28, 0.62, 0.58 } }
	local L = nil
	for i, shape in SHAPES do
		local r = fit(shape)
		r.Shape = i
		if not L or r.Bad < L.Bad or (r.Bad == L.Bad and r.Nodes > L.Nodes) then
			L = r
		end
		if r.Bad == 0 then
			break
		end
	end
	local heads, chains, plates = L.Heads, L.Chains, L.Plates
	-- Studio QA: the panel in px, the shape used and its faults (tools/sky_tree_shots.py reads it)
	tree:SetAttribute("Layout", string.format("%dx%d shape %d faults %d %s", math.floor(Wc), math.floor(Hc), L.Shape, L.Bad, table.concat(L.Faults, ",", 1, math.min(#L.Faults, 4))))

	-- layers: the Screens gui orders siblings only (ZIndexBehavior Sibling), so every layer is a child of the tree
	local Z = { Back = zt + 1, Links = zt + 2, Gems = zt + 3, Hub = zt + 4, SelRing = zt + 5, Head = zt + 6, Plate = zt + 7, Halo = zt + 8, Rays = zt + 8, Node = zt + 9, Badge = zt + 11, Fx = zt + 13, Count = zt + 14, Hit = zt + 20, Tip = zt + 30, Slam = zt + 35 }

	------------------------------------------------------------------------------------------------- the picture
	-- soft light may fade past the panel and the screen edge (the UI probe's Bleed rule): nothing read or tapped is there
	local function bleed(g)
		if g then
			g:SetAttribute("Bleed", true)
		end
		return g
	end
	-- soft gold rays behind the hub and a glow of each group's colour behind its upgrades (clipped to the panel)
	local back = UITheme.frame(tree, { Name = "Back", Transparency = 1, ZIndex = Z.Back })
	back.ClipsDescendants = true
	bleed(UITheme.rays(back, { Alpha = 0.22, Size = math.min(1.6, 2 * (hub.Y - margin) / Hc), Position = at(hub), Spin = 60, ZIndex = back.ZIndex, Color = rgb(255, 246, 210) }))
	for name, g in GROUPS do
		local sum, n = Vector2.zero, 0
		for _, t in TWIGS do
			if t.Group == name then
				local c = chains[t.Key]
				sum += heads[t.Key] + c.Slots[#c.Slots].P
				n += 2
			end
		end
		bleed(UITheme.glow(back, at(sum / n), sz(headS * 4.2), g.Pair[1], 0.3, back.ZIndex + 1))
	end

	-- the links: a rounded bar from a to b (px), th thick, a fill over a rim. Every rim sits under every fill, so the
	-- boughs, twigs and chains read as one outlined shape. set(u) draws its first u; paint() lights it or frosts it.
	local links = UITheme.frame(tree, { Name = "Links", Transparency = 1, ZIndex = Z.Links })
	local function capsule(name, a, b, th, pair, edge)
		local dv = b - a
		local len = dv.Magnitude
		local rot = math.deg(math.atan2(dv.Y, dv.X))
		local rim = UITheme.frame(links, { Name = name .. "Rim", Color = edge, ZIndex = 1 })
		UITheme.corner(rim, 0.5)
		rim.Rotation = rot
		local f = UITheme.frame(links, { Name = name, Color = C.White, ZIndex = 2 })
		local grad = UITheme.gradient(f, pair, if dv.X < -0.5 then 270 else 90) -- lit along its upper edge either way
		UITheme.corner(f, 0.5)
		f.Rotation = rot
		local s = { Frame = f, Rim = rim, U = 1, On = true }
		function s.set(u)
			u = math.clamp(u, 0, 1)
			s.U = u
			f.Position = at(a + dv * (u / 2))
			rim.Position = f.Position
			f.Size = sz(len * u + th, th)
			rim.Size = sz(len * u + th + 2 * edgePx, th + 2 * edgePx)
			f.Visible = s.On and u > 0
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
	for name, g in GROUPS do
		boughs[name] = capsule("Bough" .. name, hub, forks[name], boughW, g.Pair, g.Deep)
	end

	-- the fork gems where a bough splits into its upgrades
	local gems = UITheme.frame(tree, { Name = "Gems", Transparency = 1, ZIndex = Z.Gems })
	local gemBy = {}
	for name, g in GROUPS do
		local gem = UITheme.frame(gems, { Name = name .. "Gem", Color = C.White, Size = sz(gemS), Position = at(forks[name]), ZIndex = 2 })
		UITheme.aspect(gem, 1)
		UITheme.gradient(gem, g.Pair, 90)
		UITheme.corner(gem, 0.5)
		UITheme.outline(gem, { Dark = g.Deep, LightAlpha = 0, Share = 0.0026, Min = 1.5 })
		local dot = UITheme.frame(gem, { Name = "Light", Color = C.White, Transparency = 0.25, Size = UDim2.fromScale(0.34, 0.34), Position = UDim2.fromScale(0.37, 0.35), ZIndex = 3 })
		UITheme.corner(dot, 0.5)
		gemBy[name] = gem
	end

	-- the hub: a gold medallion with a star and, where there is room, every level owned / every level there is
	local hubF = UITheme.frame(tree, { Name = "Hub", Transparency = 1, Size = sz(2 * hubR), Position = at(hub), ZIndex = Z.Hub })
	UITheme.aspect(hubF, 1)
	bleed(UITheme.glow(hubF, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1.9, 1.9), GOLD, 0.5, Z.Hub))
	local hubRing = UITheme.frame(hubF, { Name = "Ring", Color = C.White, ZIndex = Z.Hub + 1 })
	UITheme.gradient(hubRing, GOLD_PAIR, 90)
	UITheme.corner(hubRing, 0.5)
	UITheme.outline(hubRing, { Dark = GOLD_EDGE, LightAlpha = 0, Share = 0.003, Min = 2 })
	local hubFace = UITheme.frame(hubF, { Name = "Face", Color = C.White, Size = UDim2.fromScale(0.8, 0.8), ZIndex = Z.Hub + 2 })
	UITheme.gradient(hubFace, { rgb(255, 250, 222), rgb(255, 212, 88) }, 90)
	UITheme.corner(hubFace, 0.5)
	UITheme.icon(hubF, "icon_star", { Name = "Star", Size = UDim2.fromScale(if roomy then 0.5 else 0.6, if roomy then 0.5 else 0.6), Position = UDim2.fromScale(0.5, if roomy then 0.38 else 0.5), ZIndex = Z.Hub + 3 })
	local hubText = nil
	if roomy then
		hubText = style(UITheme.label(hubF, { Name = "Total", Text = "", Size = UDim2.fromScale(0.66, 0.24), Position = UDim2.fromScale(0.5, 0.74), ZIndex = Z.Hub + 4 }), "Name")
	end

	-- the selected upgrade's white ring behind its tile
	local selRing = UITheme.frame(tree, { Name = "SelRing", Color = C.White, Size = sz(headS + 2 * (edgePx + 4)), ZIndex = Z.SelRing })
	UITheme.aspect(selRing, 1)
	UITheme.corner(selRing, 0.24)

	------------------------------------------------------------------------------------------------- the upgrades
	local twig = {}
	local selected = nil
	local shown = {} -- key -> the level the tree shows while a buy of that upgrade plays (nil = the saved level)
	local busy = {} -- key -> buys pressed and not yet played out
	local presses = {} -- { Key, Done } waiting for their HubActionResult, oldest first
	local introDone = calm() or ret ~= nil
	local select, showTip, hideTip -- forward
	local hits = UITheme.frame(tree, { Name = "Hits", Transparency = 1, ZIndex = Z.Hit })

	local function makeNode(w, i, slot)
		local holder = UITheme.frame(tree, { Name = w.Def.Key .. "Node" .. i, Transparency = 1, Size = sz(slot.S), Position = at(slot.P), ZIndex = Z.Node })
		holder.Visible = false
		UITheme.aspect(holder, 1)
		local inner = UITheme.frame(holder, { Name = "Body", Transparency = 1, ZIndex = Z.Node + 1 })
		local scale = Instance.new("UIScale")
		scale.Parent = inner
		local glow = bleed(UITheme.glow(inner, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1.8, 1.8), w.Group.Pair[1], 0.55, Z.Node + 1))
		local ring = UITheme.frame(inner, { Name = "Ring", Color = C.White, ZIndex = Z.Node + 2 })
		local ringGrad = UITheme.gradient(ring, w.Group.Pair, 90)
		UITheme.corner(ring, 0.5)
		local ringEdge = UITheme.outline(ring, { Dark = w.Group.Deep, LightAlpha = 0, Share = 0.0026, Min = 1.5 })
		local face = UITheme.frame(inner, { Name = "Face", Color = C.White, Size = UDim2.fromScale(0.74, 0.74), ZIndex = Z.Node + 3 })
		local faceGrad = UITheme.gradient(face, FROST, 90)
		UITheme.corner(face, 0.5)
		local line = UITheme.stroke(face, 0.035, C.White, Enum.ApplyStrokeMode.Border)
		line.Transparency = 0.35
		local num = UITheme.label(face, { Name = "N", Text = "", Size = UDim2.fromScale(0.84, 0.76), ZIndex = Z.Node + 5, Stroke = false })
		local star = UITheme.icon(inner, "icon_star", { Name = "Star", Size = UDim2.fromScale(0.66, 0.66), ZIndex = Z.Node + 4 })
		star.Visible = false
		return { Holder = holder, Body = inner, Scale = scale, Glow = glow, Ring = ring, RingGrad = ringGrad, RingEdge = ringEdge, Face = face, FaceGrad = faceGrad, Num = num, Star = star, Slot = i }
	end

	local function makeHead(w)
		local holder = UITheme.frame(tree, { Name = "Head" .. w.Def.Key, Transparency = 1, Size = sz(headS), Position = at(heads[w.Def.Key]), ZIndex = Z.Head })
		UITheme.aspect(holder, 1)
		local tileF = UITheme.frame(holder, { Name = "Tile", Color = C.White, ZIndex = Z.Head + 1 })
		local faceParent = Kit.tsrTile(tileF, w.Group.Tone, { Rays = 0.3, Spin = 28 }).Face
		UITheme.icon(faceParent, w.Ladder.Icon, { Name = "Icon", Size = UDim2.fromScale(0.72, 0.72), ZIndex = faceParent.ZIndex + 3 })
		-- the level chip, on the tile's top corner away from its chain; a phone's tiles have no room for it (the owned
		-- node shows the level there)
		local chipH = math.max(18, headS * 0.3)
		local rightward = w.L.Slots[1].P.X > heads[w.Def.Key].X + 1
		local chip = UITheme.frame(holder, { Name = "Chip", Color = INK, Size = UDim2.fromScale(chipH * 2.2 / headS, chipH / headS), Position = UDim2.fromScale(if rightward then 0.14 else 0.86, 0.08), ZIndex = Z.Head + 8 })
		chip.Visible = roomy
		UITheme.corner(chip, 0.5)
		UITheme.stroke(chip, 0.08, C.White, Enum.ApplyStrokeMode.Border)
		local chipText = style(UITheme.label(chip, { Name = "Count", Text = "", Size = UDim2.fromScale(0.84, 0.76), ZIndex = Z.Head + 9, Stroke = false }), "Name")
		return { Holder = holder, Chip = chip, ChipText = chipText }
	end

	for _, t in TWIGS do
		local l = ShopConfig.LadderByKey[t.Key]
		local g = GROUPS[t.Group]
		local c = chains[t.Key]
		local w = { Def = t, Ladder = l, Group = g, Max = #l.Costs, L = c, Nodes = {}, Links = {}, Pending = {} }
		twig[t.Key] = w
		w.Twig = capsule("Twig" .. t.Key, forks[t.Group], heads[t.Key], twigW, g.Pair, g.Deep)
		local from = heads[t.Key]
		for i, slot in c.Slots do
			w.Links[i] = capsule(t.Key .. "Link" .. i, from, slot.P, linkW, FROST, FROST_EDGE)
			from = slot.P
		end
		if c.Cap then
			w.CapLink = capsule(t.Key .. "CapLink", from, c.Cap, linkW * 0.8, FROST, FROST_EDGE)
			w.CapLink.paint(FROST, 0.45, FROST_EDGE, 0.55)
		end
		w.Head = makeHead(w)
		local pb = plates[t.Key]
		w.Plate = tag(tree, { Name = "Plate" .. t.Key, Color = g.Pair[2], Text = t.Label, Size = sz(pb.W, pb.H), Position = at(Vector2.new(pb.X, pb.Y)), ZIndex = Z.Plate })
		for i, slot in c.Slots do
			w.Nodes[i] = makeNode(w, i, slot)
		end
		Kit.loop(w.Nodes[2].Scale, 0.7, { Scale = 1.06 })
		w.Halo = bleed(UITheme.glow(tree, at(c.Slots[2].P), sz(nodeN * 2.3), g.Pair[1], 0.85, Z.Halo))
		if w.Halo then
			w.Halo.Visible = false
			Kit.loop(w.Halo, 0.65, { ImageTransparency = 0.6 })
		end
		w.Price = tag(tree, { Name = "Price" .. t.Key, Kind = "Lime", Text = "", Size = sz(priceW, badgeH), Position = at(c.Price), ZIndex = Z.Badge, Visible = false })
		w.Cap = tag(tree, { Name = "Cap" .. t.Key, Kind = "Slate", Text = "+0", Size = sz(capW, badgeH), Position = at(c.Cap or c.Price), ZIndex = Z.Badge, Visible = false })
		-- taps: the tile and the next node select the upgrade (a full 44 px on touch); on a mouse every node has a hover
		local hs = math.max(headS, hitMin)
		local pick = hitButton(hits, "Pick" .. t.Key, at(heads[t.Key]), sz(hs), Z.Hit + 1)
		pick.Activated:Connect(function(input)
			select(t.Key)
			if input and input.UserInputType == Enum.UserInputType.Touch then -- a tap shows the next level (the crown once maxed)
				showTip(t.Key, 2, 2.4)
			end
		end)
		if not d.Touch then
			pick.MouseEnter:Connect(function()
				showTip(t.Key, 2)
			end)
			pick.MouseLeave:Connect(function()
				hideTip(t.Key, 2)
			end)
		end
		for i, slot in c.Slots do
			if not d.Touch or i == 2 then
				local s = math.max(slot.S, hitMin)
				local h = hitButton(hits, t.Key .. "Hit" .. i, at(slot.P), sz(s), Z.Hit + 1)
				h.Activated:Connect(function(input)
					select(t.Key)
					if input and input.UserInputType == Enum.UserInputType.Touch then
						showTip(t.Key, i, 2.4)
					end
				end)
				if not d.Touch then
					h.MouseEnter:Connect(function()
						showTip(t.Key, i)
					end)
					h.MouseLeave:Connect(function()
						hideTip(t.Key, i)
					end)
				end
			end
		end
	end

	-- the hover / tap tip, beside its node toward the middle of the panel
	local tip = Kit.slab(tree, { Name = "Tip", Corner = 0.25, ZIndex = Z.Tip })
	local tipH = math.max(44, 0.075 * Hc)
	local tipW = math.min(Wc * 0.42, tipH * 3.6)
	tip.Size = sz(tipW, tipH)
	tip.Visible = false
	local tipTop = style(Kit.text(tip, { Name = "Top", Text = "", Rect = { 0.5, 0.31, 0.9, 0.4 }, ZIndex = tip.ZIndex + 2, Stroke = 0.12 }), "Name")
	local tipLow = style(Kit.text(tip, { Name = "Low", Text = "", Rect = { 0.5, 0.71, 0.9, 0.4 }, ZIndex = tip.ZIndex + 2, Stroke = 0.12 }), "Gold")
	local tipFor, tipToken = nil, 0
	showTip = function(key, i, seconds)
		local w = twig[key]
		local node = w and w.Nodes[i]
		local lvl = node and node.Level
		if not lvl or not node.Holder.Visible then
			return
		end
		local l = w.Ladder
		tipTop.Text = string.format("Lv %d  -  %s", lvl, if lvl <= levelOf(key, levels()) then "OWNED" else cashText(l.Costs[lvl]))
		tipLow.Text = valueText(key, l.Values[lvl]) .. "  >  " .. valueText(key, l.Values[lvl + 1])
		local slot = w.L.Slots[i]
		local side = if slot.P.X <= Wc / 2 then 1 else -1
		local x = math.clamp(slot.P.X + side * (slot.S / 2 + tipW / 2 + gap), tipW / 2 + margin, Wc - tipW / 2 - margin)
		local y = math.clamp(slot.P.Y, tipH / 2 + margin, Hc - tipH / 2 - margin)
		tip.Position = at(Vector2.new(x, y))
		tip.Visible = true
		tipFor = key .. ":" .. i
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
	hideTip = function(key, i)
		if tipFor == key .. ":" .. i then
			tip.Visible = false
			tipFor = nil
		end
	end

	------------------------------------------------------------------------------------------------- the card
	-- the Pets screen's tilted 3D stat card (Kit.card3D): every row turns along the card's perspective (card.Row)
	local side = api.Side or body
	local card = Kit.card3D(side, { Name = "Card", Rect = { 0.5, 0.5, 1, 1 }, ZIndex = side.ZIndex + 3 })
	local hcPx = math.max(card.Holder.AbsoluteSize.Y, if api.Side then d.SH else d.H * 0.9) * Kit.CARD3D.H -- the face's height in px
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
		style(Kit.text(row2, { Name = "Label", Text = "NEXT", XAlign = Enum.TextXAlignment.Left, Rect = { 0.14, 0.5, 0.26, 0.6 }, Stroke = 0.1, ZIndex = 2 }), "Tag")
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
	local function paintNode(w, node, lvl, state)
		node.Holder.Visible = lvl ~= nil and (introDone or (w.Reveal ~= nil and node.Slot <= w.Reveal))
		node.Level = lvl
		if not lvl then
			return
		end
		node.Num.Text = tostring(lvl)
		if node.State == state then
			return
		end
		node.State = state
		local g = w.Group
		local crowned = state == "crown"
		node.Num.Visible = not crowned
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
		end
		if node.Glow then
			node.Glow.Visible = glowA > 0
			node.Glow.ImageColor3 = if crowned then GOLD else g.Pair[1]
			node.Glow.ImageTransparency = 1 - glowA
		end
		style(node.Num, numStyle)
	end

	local function paintTwig(w, lv, cash)
		local key = w.Def.Key
		local n = levelOf(key, lv)
		local show = math.min(n, shown[key] or n)
		local lvls, maxed, rest = slotLevels(w.Max, show, 1, w.L.NLocked)
		local last = 0
		for i, node in w.Nodes do
			local state = if i == 1 then "owned" elseif i == 2 then "next" else "locked"
			if i == 2 then -- Bloomed: the bought level lights up in place before the chain steps on
				state = if maxed or (w.Bloomed and show + 1 >= w.Max) then "crown" elseif w.Bloomed then "owned" else "next"
			end
			paintNode(w, node, lvls[i], state)
			if lvls[i] then
				last = i
			end
		end
		-- the links up to the last node shown; the ones into an owned node lit in the branch colour
		local revealed = if introDone then math.huge else (w.Reveal or -1)
		for i, link in w.Links do
			link.show(i <= last and i <= revealed)
			local st = w.Nodes[i].State
			local lit = lvls[i] ~= nil and (st == "owned" or st == "crown")
			if link.Lit ~= lit then
				link.Lit = lit
				if lit then
					link.paint(w.Group.Pair, 0, w.Group.Deep, 0)
				else
					link.paint(FROST, 0.35, FROST_EDGE, 0.45)
				end
			end
		end
		local capOn = w.L.Cap ~= nil and rest > 0 and revealed > #w.Nodes
		if w.CapLink then
			w.CapLink.show(capOn)
		end
		w.Cap.Visible = capOn
		local capLabel = w.Cap:FindFirstChild("Label")
		if capLabel then
			capLabel.Text = "+" .. rest
		end
		w.Head.ChipText.Text = if show >= w.Max then "MAX" else show .. "/" .. w.Max
		-- the price on the next node's foot (hidden while a buy of this upgrade still plays); MAX in gold once maxed
		local on = introDone and (busy[key] or 0) == 0
		w.Price.Visible = on
		if w.Halo then
			w.Halo.Visible = on and not maxed
		end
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
		local w = twig[selected]
		if not w then
			return
		end
		local key, g = w.Def.Key, w.Group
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
		local v, n, cost, nextV = ShopConfig.LadderValue(key, lv)
		levelText.Text = string.format("%d / %d", n, w.Max)
		meter.Set(n / w.Max)
		if cost then
			changeText.Text = valueText(key, v) .. "  >  " .. valueText(key, nextV)
			if key == "Space" and penFull(lv) then
				Kit.setButton(btn, "PEN IS FULL", "Slate", true)
			elseif cash >= cost then
				Kit.setButton(btn, "BUY  " .. cashText(cost), "Lime", false)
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
		local own, all = 0, 0
		for _, t in TWIGS do
			local w = twig[t.Key]
			paintTwig(w, lv, cash)
			own += levelOf(t.Key, lv)
			all += w.Max
		end
		if hubText then
			hubText.Text = own .. "/" .. all
		end
		paintCard(lv, cash)
		setMoney(cash)
	end

	select = function(key)
		local w = twig[key]
		if not w then
			return
		end
		local was = selected
		selected = key
		selRing.Position = at(heads[key])
		if was ~= nil and was ~= key and introDone then -- a pick, not the opening's own selection
			UITheme.pop(w.Head.Holder, 0.8, 0.25)
			card.Sheen()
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

	-- a light that runs along pts (px) in `total` seconds
	local function travel(pts, total)
		local orb = bleed(UITheme.glow(tree, at(pts[1]), sz(nodeS * 1.8), C.White, 0.95, Z.Fx))
		local core = UITheme.frame(orb or tree, { Name = "Core", Color = rgb(255, 250, 220), Size = if orb then UDim2.fromScale(0.36, 0.36) else sz(nodeS * 0.6), ZIndex = Z.Fx + 1 })
		UITheme.corner(core, 0.5)
		local mover = orb or core
		local lens, sum = {}, 0
		for i = 1, #pts - 1 do
			lens[i] = (pts[i + 1] - pts[i]).Magnitude
			sum += lens[i]
		end
		for i = 1, #pts - 1 do
			local secs = total * lens[i] / math.max(sum, 1)
			mover.Position = at(pts[i])
			TweenService:Create(mover, TweenInfo.new(math.max(secs, 0.01), Enum.EasingStyle.Linear), { Position = at(pts[i + 1]) }):Play()
			task.wait(secs)
			if not alive then
				break
			end
		end
		mover:Destroy()
	end

	local function burstRays(p, sizePx, secs, color)
		local rays = bleed(UITheme.rays(tree, { Alpha = 0.55, Size = sizePx / Hc, Position = at(p), Spin = 5, ZIndex = Z.Rays, Color = color or GOLD }))
		if rays then
			TweenService:Create(rays, TweenInfo.new(secs * 0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, secs * 0.4), { ImageTransparency = 1 }):Play()
			task.delay(secs + 0.1, function()
				rays:Destroy()
			end)
		end
	end

	-- C3: the next node blooms (pop, rays, a ring, feathers, a small shake)
	local function bloom(w)
		local node = w.Nodes[2]
		local p = w.L.Slots[2].P
		UITheme.pop(node.Holder, 0.6, 0.4)
		sfx("RingChime", { Volume = 0.5 })
		burstRays(p, nodeN * 3.4, 1.1, w.Group.Pair[1]:Lerp(GOLD, 0.35))
		local ringImage = UITheme.image("vfx_ring")
		if ringImage then
			local ring = Instance.new("ImageLabel")
			ring.Name = "Bloom"
			ring:SetAttribute("Bleed", true)
			ring.AnchorPoint = Vector2.new(0.5, 0.5)
			ring.BackgroundTransparency = 1
			ring.Image = ringImage
			ring.ImageColor3 = w.Group.Pair[1]:Lerp(C.White, 0.4)
			ring.Position = at(p)
			ring.SizeConstraint = Enum.SizeConstraint.RelativeYY
			ring.Size = UDim2.fromScale(nodeN / Hc, nodeN / Hc)
			ring.ZIndex = Z.Fx
			ring.Parent = tree
			TweenService:Create(ring, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(nodeN * 4 / Hc, nodeN * 4 / Hc), ImageTransparency = 1 }):Play()
			task.delay(0.5, function()
				ring:Destroy()
			end)
		end
		Kit.feathers(tree, at(p), w.Group.Pair[1], 7, Z.Fx)
		shake(tree, treeAt, 0.003, 0.25)
	end

	-- C4: the new value counts up where the price hung, settles with a pop and fades before the chain steps on
	local function countUp(w, level)
		local key = w.Def.Key
		local from, to = w.Ladder.Values[level], w.Ladder.Values[level + 1]
		local cw = math.min(math.max(priceW * 1.7, nodeN * 2.6), Wc * 0.3)
		local pAt = w.L.Price
		local cx = math.clamp(pAt.X, cw / 2 + margin, Wc - cw / 2 - margin)
		local lab = Kit.text(tree, { Name = "CountUp", Text = valueText(key, from), Rect = { cx / Wc, pAt.Y / Hc, cw / Wc, badgeH * 1.35 / Hc }, ZIndex = Z.Count, Stroke = 0.14 })
		style(lab, "Gold")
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
		task.delay(0.8, function()
			if lab.Parent then
				TweenService:Create(lab, TweenInfo.new(0.25), { Position = lab.Position - UDim2.fromScale(0, 0.02), TextTransparency = 1 }):Play()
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

	-- D1: the last level crowns the upgrade: a gold star node, a sweep along the chain, "<NAME> MAXED!"
	local function crownTwig(w)
		local p = w.L.Slots[2].P
		sfx("Fanfare", { Volume = 0.5 })
		burstRays(p, nodeN * 5, 1.6, GOLD)
		local sweep = capsule("Sweep", heads[w.Def.Key], p, linkW * 1.8, { C.White, C.White }, C.White)
		sweep.paint({ C.White, C.White }, 0.25, C.White, 1)
		sweep.set(0)
		UITheme.animate(sweep, 0.4, function(u)
			sweep.set(ease(u))
		end)
		task.delay(0.5, function()
			TweenService:Create(sweep.Frame, TweenInfo.new(0.35), { BackgroundTransparency = 1 }):Play()
			task.delay(0.4, function()
				sweep.Frame:Destroy()
				sweep.Rim:Destroy()
			end)
		end)
		local text = string.upper(w.Ladder.Name) .. " MAXED!"
		local h = math.max(26, badgeH * 1.2)
		local lw = math.min(Wc * 0.62, h * 0.6 * #text)
		local cx = math.clamp(p.X, lw / 2 + margin, Wc - lw / 2 - margin)
		local cy = math.max(h / 2 + margin, p.Y - nodeN * 0.95)
		local slam = Kit.text(tree, { Name = "Maxed", Text = text, Rect = { cx / Wc, cy / Hc, lw / Wc, h / Hc }, ZIndex = Z.Slam, Stroke = 0.14 })
		slam.Rotation = -6
		style(slam, "Gold")
		UITheme.pop(slam, 1.8, 0.3)
		task.delay(1.7, function()
			slam:Destroy()
		end)
	end

	-- C5: the chain steps on: every node slides one place back toward the tile (the old owned one sinks into it); then
	-- the nodes go back to their places and are painted one level on (the caller repaints in the same frame)
	local function conveyor(w, secs)
		local info = TweenInfo.new(secs, Enum.EasingStyle.Quad, Enum.EasingDirection.InOut)
		local slots = w.L.Slots
		local tweens = {}
		local function slide(inst, props)
			local tw = TweenService:Create(inst, info, props)
			table.insert(tweens, tw)
			tw:Play()
		end
		for i, node in w.Nodes do
			if node.Holder.Visible then
				if i == 1 then
					slide(node.Scale, { Scale = 0 })
					slide(node.Holder, { Position = at(heads[w.Def.Key]) })
				else
					local to = slots[i - 1]
					slide(node.Holder, { Position = at(to.P), Size = sz(to.S) })
				end
			end
		end
		sfx("RevealPop", { Volume = 0.25, Pitch = 0.8 })
		task.wait(secs)
		-- a tween's last step could land after the snap below and leave the chain one slot along, its owned node shrunk
		-- into the tile (run 6: "5" and "6" shown at Training 4/15 until the next refresh)
		for _, tw in tweens do
			tw:Cancel()
		end
		for i, node in w.Nodes do
			local slot = slots[i]
			node.Holder.Position = at(slot.P)
			node.Holder.Size = sz(slot.S)
			if i == 1 then
				node.Scale.Scale = 1
			end
		end
	end

	local function release(key)
		busy[key] = math.max(0, (busy[key] or 1) - 1)
		if busy[key] == 0 then
			shown[key] = nil
		end
		refresh()
	end

	-- one buy's Part C (about 1.6 s; 1.1 s back from the world beat); the buys of one upgrade play one after another
	local runBuy -- forward
	local function finish(w, level)
		local key = w.Def.Key
		w.Bloomed = false
		shown[key] = math.max(shown[key] or 0, level)
		release(key)
		UITheme.pop(w.Head.Chip, 0.5, 0.3)
		if level < w.Max and (busy[key] or 0) == 0 then
			UITheme.pop(w.Nodes[2].Holder, 0.6, 0.3)
			UITheme.pop(w.Price, 0.2, 0.35)
			local top = w.Nodes[#w.Nodes] -- the level that came out of the cap
			if top.Holder.Visible and #w.Nodes > 2 then
				UITheme.pop(top.Holder, 0.3, 0.3)
			end
			sfx("RevealPop", { Volume = 0.3 })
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
				-- C2 (0.5 s): a light runs from the hub up the bough and the chain to the next node
				sfx("DiveWhoosh", { Volume = 0.3, Pitch = 1.35 })
				local s = w.L.Slots
				travel({ hub, forks[w.Def.Group], heads[w.Def.Key], s[1].P, s[2].P }, 0.5)
			end
			if not alive then
				return
			end
			-- C3 (0.4 s): the next node lights up in place and blooms
			w.Bloomed = true
			refresh()
			bloom(w)
			-- C4 (0.75 s): its new value counts up under it
			countUp(w, level)
			task.wait(0.75)
			if not alive then
				return
			end
			if level >= w.Max then
				crownTwig(w) -- D1
			else
				conveyor(w, 0.3) -- C5
				if not alive then
					return
				end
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

	buy = function()
		local w = twig[selected]
		if not w then
			return
		end
		local key = w.Def.Key
		local _, n, cost = ShopConfig.LadderValue(key, levels())
		if not cost then
			return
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
	if RunService:IsStudio() then
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeBuy"):Connect(function()
			local key = lp:GetAttribute("QASkyTreeBuy")
			if type(key) == "string" and twig[key] then
				select(key)
				buy()
			end
		end))
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeTip"):Connect(function() -- "<Key>:<level>" shows that level's tip
			local key, lvl = string.match(tostring(lp:GetAttribute("QASkyTreeTip")), "^(%a+):(%d+)$")
			local w = key and twig[key]
			if w then
				for i, node in w.Nodes do
					if node.Level == tonumber(lvl) and node.Holder.Visible then
						showTip(key, i, 8) -- long enough for a capture that lands late
						break
					end
				end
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
	if ret then -- back from the world beat: the tree shows the level before that buy until its bloom
		shown[ret.Key] = tonumber(ret.Level) - 1
		busy[ret.Key] = 1
	end
	select(if twig[args.Key] then args.Key else cheapest(levels(), Kit.Num("Stardust", 0)))
	refresh()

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
		for _, t in TWIGS do
			local w = twig[t.Key]
			w.Twig.set(0)
			w.Head.Holder.Visible = false
			w.Plate.Visible = false
			w.Reveal = -1
		end
		refresh()
		card.Holder.Visible = false
		local function growTwig(w)
			task.spawn(function()
				UITheme.animate(w.Twig, 0.15, function(u)
					w.Twig.set(ease(u))
				end)
				task.wait(0.15)
				if not alive then
					return
				end
				w.Head.Holder.Visible = true
				UITheme.pop(w.Head.Holder, 0.3, 0.3)
				w.Plate.Visible = true
				UITheme.pop(w.Plate, 0.4, 0.25)
				for k = 1, #w.Nodes + 1 do -- the chain grows node by node, then the cap
					w.Reveal = k
					local link = w.Links[k] or w.CapLink
					if link then
						link.set(0)
					end
					refresh()
					if link then
						UITheme.animate(link, 0.07, function(u)
							link.set(u)
						end)
					end
					local node = w.Nodes[k]
					if node and node.Holder.Visible then
						UITheme.pop(node.Holder, 0.2, 0.22)
					end
					task.wait(0.07)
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
				UITheme.animate(b, 0.3, function(u)
					b.set(ease(u))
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
			-- B2 (0.9 s): PENS, WINGS and PETS grow their tiles and chains one after another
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
			task.wait(0.35)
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
