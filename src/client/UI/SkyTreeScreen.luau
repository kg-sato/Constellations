--!nocheck
-- SkyTreeScreen (Day 23, owner: "Make another hut similar to the wing upgrades thats basically a skill tree to upgrade
-- there"): the screen of the Sky Tree, the hut beside the Wing Shop (WorldConfig.Hub.SkyTree, Hub.luau buildSkyTree)
-- and the one place every ShopConfig ladder is bought (the Shop lost its Upgrades tab, so Bag Size and Pen Space were
-- on sale nowhere). Storyboard: qa/canvas/13-upgrade-hut/v1-storyboard.html (tools/upgrade_hut_board.py).
-- The tree is presentation only. Costs, effects and level counts are ShopConfig's, every buy is HubAction "BuyLevel"
-- { Key } checked by the server (HubServer), and no upgrade waits on another.
-- v2 (Day 24, owner: "The tree is way too linear ... Make it in the TSR style of UI. Have the 3D side panel look too"):
-- the Pets screen's TSR chassis with the tilted 3D stat card (Kit.card3D) beside it.
-- v3 (Day 25, owner: "The sky tree screen isnt expanded enough, there arent enough upgrades and it looks too small. It
-- should have ~50 upgrades by the end"): every one of the 49 ladder levels is its own node on a big tree.
--   Window: nearly the whole screen (Window.Size), the 3D card beside the panel. The panel is a viewport onto the tree
--   (a map, v4 below).
-- v5 (owner, 2026-12-21: "looks too linear as they are all approaching in straight lines and do not really relate back to
-- the final idea of our game. It would be great if there was a wing motif"): a winged crest over a painted sky, every
-- level a feather of it.
-- v6 (owner, on v5: "I meant it more as if the skill tree upgrades also upgraded the background wings, not that each
-- upgrade became a feather"): a real skill tree in front, and behind it one big pair of wings that every buy makes better.
--   The tree (UI/SkyTreeLayout.luau works out every place and checks it: overlaps, taps, price spots): curved, tapering
--   boughs grow out of a gold heart like the bones of a wing, PENS to the left, PETS to the right, WINGS up the middle, and
--   carry an upgrade's medallion (picture, levels owned / levels, name plate) and then its levels, left and right of the
--   curve; every fifth level and the last are milestones, bigger. The stretch of a bough that is owned is lit, with a light
--   running along it. The heart shows every level owned of every level there is.
--   The wings (UI/SkyTreeWings.luau, art tools/art/wing_looks.py) carry no numbers, gems or prices. They follow the number
--   of levels bought: every buy makes them grow and brighter and brings in more of the next look from the shoulders, every
--   seventh turns them into the next of eight looks, fledgling to Olympian. They hang in their own layer behind the tree,
--   softer than it, and beat slowly.
-- v9 (owner, 2026-12-22: "the icons / look for the skill tree still isnt the best and needs some work" and "Make buying in the
-- skill tree much easier, something like double clicking should make it work").
--   The look (art tools/art/tree_nodes.py): every upgrade has a colour, a picture and a shape of its own. A small level is its
--   token (a banknote, an arrow up, a clover, a paw; a ladder without one gets small tiles) with its number, the medallion and
--   every milestone a block tile with the picture, a milestone with its number and what it gives; the boughs are blocks of the
--   same colour. State is size, material and light: owned in full colour; the next level bigger, in its colour's light, with what it
--   gives and with its price in a bubble that points at it: lime while it can be bought, red when money is short, slate FULL;
--   locked in ice, more than four levels past the next one in blue ice; a maxed top gold with a star and MAX in gold beside it.
--   v10 (owner, 2026-12-23: "I still dont like the wing icon and golden outlines for the skill tree icons"): no yellow light any
--   more. A next level that can be bought has a clean edge in its upgrade's colour and rises and falls; one that cannot is paler.
--   Buying: a click picks a level and puts it on the 3D card (its name, group, level, value now > after and the button); a
--   second click on the same spot buys the upgrade's next level, and so does every further one. A click on the next level
--   while it is picked buys it at once. The medallion and the price stand for the next level. Every upgrade has one buy on
--   its way at a time; the clicks that come meanwhile follow as soon as it is paid. A no (money, FULL, maxed) shakes the
--   level, the next one and its price in a red light. A drag, a pinch or a pan is no click, and the view and the phone's card
--   move only once the clicks are over.
--   Every buy, in the window and never blocking the next one: the level fills, blooms and gives off what it gives now, the
--   price moves on, the bough lights up to it, and a light runs from it down into the heart, which beats and hands it to the
--   wings: they beat and grow, or, where that buy brings their next look, fold up over the heart, grow white hot and burst open
--   as the new ones. The last level turns into a gold star tile with "<NAME> MAXED!".
--   The films (2026-12-22, docs/FILM_PLAN.md row 13) are for the first level of a whole group and for a level that brings the
--   wings their next look: the window goes aside, the film plays (Cine/SetsTree; while its sets are not loaded Cine/TreeFilm's),
--   and the window opens again to finish that buy (args.Return). After the big film the wings are those of this buy already, so
--   the window plays only the level's part. In AutoTest or away from the tree the window plays all of it itself.
--   Opening: the wings unfold behind the heart, the boughs grow out of it and their medallions and levels pop as they are
--   reached, then the card turns in. A phone watches that on the whole tree, then glides in to the next levels.
--   Reduced Motion: no unfolding, growing, travel, bloom, glide, drift, shake, rise or beat; the states and the wings change in place,
--   a buy or a no is a flash, and the films are still pictures.
--   SkyTreeScreen.Arrive(ctx, open): the hut's prompt (WorldBillboards). The tree wakes as the hero walks up (4 s, later in the
--   session 1.9 s), then the screen opens; where that film may not play it opens at once.
--   SkyTreeScreen.Quiet(): true for a few seconds after a Sky Tree buy; HUDController then shows no toast and no
--   screen flash for it (the tree shows the buy itself).
-- v3b (phone first, "it looks too small"): the viewport is the whole panel (it ran inside the padded body). On touch a
--   unit is the smallest size from 36 px at which no two 44 px taps overlap. A phone has no card beside the panel: the
--   card is a drawer that slides in when a node or medallion is tapped (the viewport narrows beside it) and away on a tap
--   on the bare tree, and the view opens where it shows the most levels around the selected one. The view may run past the
--   tree's edge so a far node can be centred; the card's level row is the upgrade's progress (levels owned) for any node.
-- v4 (owner: "make it a hover / drag type tree so you can zoom out and zoom in aswell as pan so we can add more later
--   too"): the tree works like a map. The mouse wheel zooms about the cursor, a drag pans with a little fling on release
--   and a rubber band past the tree's range, two fingers pinch, and every zoom glides. Zoom out, zoom in and the whole
--   tree are TSR buttons in the top bar beside the X; all the way out the whole tree fits on any screen (v5: a PC opens
--   there, its words still readable). Zoomed out further the small words (prices, level numbers, plates, chips) go and
--   each upgrade's name stands big beside its bough; on touch, where the nodes are under a 44 px tap, a tap zooms in
--   toward its spot. On a PC the node under the mouse lifts, a small card beside it shows its name, level, cost and
--   change, and the path from the heart lights up (its bough gold, its medallion in its own light). Room for more: every ShopConfig ladder
--   is a branch (ROWS is only the words), a further bough in the layout.
-- Studio QA seams (tools/sky_tree_shots.py), LocalPlayer attributes: QASkyTreeBuy = a ladder key presses BUY on its next
-- level; QASkyTreeFocus = "<Key>:<level>" selects that node and glides the view to it ("all": the whole tree, as the fit
-- button); v4: QASkyTreeHover = "<Key>:<level>" lifts that node as the mouse does; QASkyTreeTap = "x,y" (viewport px) is
-- a finger's tap on the bare tree; QASkyTreeBench = any text runs about 300 frames of pan and zoom (the Tree's Bench
-- attribute gets the frame rate); QASkyTreeTest = "big" (read when the window opens) draws a made-up tree of 100 levels
-- in place of the real one;
-- v6: QASkyTreeWings = "<levels>" shows the wings as they are at that many levels bought ("" = the player's own);
-- QASkyTreeFilm = a film's arguments as JSON ({"Kind":"Buy","Key":"Luck","Look":3}) plays it without a buy, and
-- QACineFresh = true makes every film play, and whole.
-- Read only: the Tree's attributes Layout (sizes, faults),
-- View (pan, zoom), Anchor (v4: how far the point under the cursor moved through the last wheel zoom) and Wings (v6: the
-- look on show); each node's attribute State.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")
local HttpService = game:GetService("HttpService")
local ProximityPromptService = game:GetService("ProximityPromptService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local Layout = require(script.Parent:WaitForChild("SkyTreeLayout"))
local Wings = require(script.Parent:WaitForChild("SkyTreeWings"))

local SkyTreeScreen = {}
-- the Pets screen's chassis: a TSR panel (the tree) and the tilted 3D card beside it, as tall as the window. v3: the
-- whole width (ScreenManager fits the panel beside the card) and 0.8 of the height under the title bar
-- v3b: no card beside the panel on a phone (Side.Phone = false): the tree takes the whole window there and the card
-- is a drawer inside the panel that slides in when a node is tapped
SkyTreeScreen.Window = { Look = "TSR", Size = { 0.97, 0.8 }, Side = { Aspect = Kit.CARD3D.Aspect, Phone = false } }

local C = UITheme.Colors
local rgb = Color3.fromRGB
-- the three groups: Color = the hut prop's (tools/art/hub_shops.py HubSkyTree; the visit's film lights its wings by it), Art = the look
-- of an upgrade that has none of its own
local GROUPS = {
	Pens = { Name = "PENS", Color = rgb(36, 184, 70), Art = "green" },
	Wings = { Name = "WINGS", Color = rgb(24, 146, 238), Art = "blue" },
	Pets = { Name = "PETS", Color = rgb(178, 112, 250), Art = "violet" },
}
-- v9: every upgrade has a colour of its own (the keys are the art's, tools/art/tree_nodes.py TONE): Pair = its light and its full
-- colour, Deep = its dark shade
local TONES = {
	green = { Pair = { rgb(165, 255, 150), rgb(36, 184, 70) }, Deep = rgb(12, 88, 34) },
	teal = { Pair = { rgb(150, 255, 236), rgb(10, 164, 158) }, Deep = rgb(2, 78, 86) },
	blue = { Pair = { rgb(150, 240, 255), rgb(24, 146, 238) }, Deep = rgb(6, 60, 146) },
	violet = { Pair = { rgb(238, 210, 255), rgb(152, 86, 250) }, Deep = rgb(52, 12, 118) },
	pink = { Pair = { rgb(255, 210, 234), rgb(246, 62, 152) }, Deep = rgb(116, 8, 72) },
}
local GROUP_ORDER = { "Pens", "Wings", "Pets" } -- the order the opening wakes them in
-- the upgrades' words. The branches come from the data (branchesOf): every ShopConfig ladder is one, in this table's
-- order first. Art = its colour, Token = the shape of its small levels (none: a small tile with its picture). A ladder the table
-- does not list still gets a branch (its word from its Name, its group and words from its own Group and Does, else PETS, its
-- colour from the group). SkyTreeLayout gives every branch its bough.
local ROWS = {
	{ Key = "Space", Label = "SPACE", Group = "Pens", Art = "teal", Does = "One more space in your pen" },
	{ Key = "Income", Label = "INCOME", Group = "Pens", Art = "green", Token = "bill", Does = "Multiplies everything your pen earns" },
	{ Key = "Training", Label = "TAILWIND", Group = "Wings", Art = "blue", Token = "up", Does = "Wing Power a second while you train" },
	{ Key = "Luck", Label = "LUCK", Group = "Pets", Art = "violet", Token = "clover", Does = "Better odds of rare pets" },
	{ Key = "Bag", Label = "BAG", Group = "Pets", Art = "pink", Token = "paw", Does = "Pets your bag can carry" },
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
			table.insert(out, { Key = r.Key, Label = r.Label, Group = r.Group, Art = r.Art, Token = r.Token, Does = r.Does, Ladder = l })
		end
	end
	for _, l in ladders do
		if not listed[l.Key] then
			listed[l.Key] = true
			local g = if GROUPS[l.Group] then l.Group else "Pets"
			table.insert(out, { Key = l.Key, Label = string.upper(l.Name or l.Key), Group = g, Art = GROUPS[g].Art, Does = l.Does or "", Ladder = l })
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

local function turnIn(card) -- the side card comes in like the Pets card
	card.Holder.Visible = true
	if not calm() then
		card.Frame.Size = UDim2.fromScale(0.06, 0.97)
		TweenService:Create(card.Frame, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1, 1) }):Play()
		card.Sheen()
	end
end

local function sfx(key, opts)
	local st = Kit.State()
	if st and st.PlaySfx then
		pcall(st.PlaySfx, key, opts)
	end
end

local heard = {} -- sound -> when `once` last played it
local function once(key, gap, opts) -- buys in quick succession share a sound: none within gap seconds of the last
	local now = os.clock()
	if now - (heard[key] or -100) >= gap then
		heard[key] = now
		sfx(key, opts)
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

------------------------------------------------------------------------------------------------------- the layout
-- v6: the boughs (UI/SkyTreeLayout.luau: in units, y down, the heart at (0, 0)); worked out once
local U = Layout.U
local LAYOUT = Layout.Layout(TWIGS)
SkyTreeScreen.Layout, SkyTreeScreen.LayoutTree = LAYOUT, Layout.Layout -- Studio QA reads them
local function allLevels(branches)
	local n = 0
	for _, t in branches do
		n += #t.Ladder.Costs
	end
	return n
end

function SkyTreeScreen.BranchesOf(ladders) -- Studio QA: a tree of these ladders, as the screen would draw it
	return branchesOf(ladders, ROWS)
end

-- Studio test only (QASkyTreeTest = "big", tools/sky_tree_shots.py): a made-up tree of 100 levels on eight branches,
-- about twice the real one. Its ladders are data only, like a new ShopConfig ladder with no row in ROWS (group and
-- words on the ladder): they go through the same branchesOf and layout and are never saved or sold.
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

-- the tree's pictures (tools/art/tree_nodes.py, whose CELLS and ROWS these are): a piece is { left, top, width, height } of its
-- sheet. cell() makes a picture that fills its parent: one piece of a sheet (rect nil: the whole image)
local aim = Wings.Aim
local PARTS = { heart = { 0, 0, 440, 440 }, light = { 444, 0, 192, 192 } } -- tree_parts
local PX = 100 -- its px a unit
local NODES = { -- tree_nodes: the tiles, the small levels' tokens, both also locked, and the tail of a price's bubble
	tile_green = { 0, 0, 280, 280 }, tile_teal = { 284, 0, 280, 280 }, tile_blue = { 568, 0, 280, 280 }, tile_violet = { 0, 284, 280, 280 },
	tile_pink = { 284, 284, 280, 280 }, tile_gold = { 568, 284, 280, 280 }, tile_locked = { 0, 568, 280, 280 }, tail = { 284, 568, 96, 96 }, tail_ink = { 384, 568, 96, 96 }, lean = { 484, 568, 96, 96 }, lean_ink = { 584, 568, 96, 96 },
	bill = { 852, 0, 160, 160 }, up = { 852, 164, 160, 160 }, clover = { 852, 328, 160, 160 }, paw = { 852, 492, 160, 160 },
	bill_locked = { 0, 852, 160, 160 }, up_locked = { 164, 852, 160, 160 }, clover_locked = { 328, 852, 160, 160 }, paw_locked = { 492, 852, 160, 160 },
	bill_edge = { 284, 668, 180, 180 }, up_edge = { 472, 668, 180, 180 }, clover_edge = { 660, 668, 180, 180 }, paw_edge = { 844, 656, 180, 180 }, -- white, to tint
}
local TILE, TOKEN = 2.8 / 2.16, 1.6 / 1.06 -- how many times its face a tile's, a token's cell is (its outline, side and shadow stand round it)
local NUMBER = { bill = 0.46, up = 0.52, clover = 0.41, paw = 0.63 } -- how far down a token its level's number stands
local function cell(parent, name, sheet, rect, z)
	local img = Instance.new("ImageLabel")
	img.Name = name
	img.AnchorPoint = Vector2.new(0.5, 0.5)
	img.Position = UDim2.fromScale(0.5, 0.5)
	img.Size = UDim2.fromScale(1, 1)
	img.BackgroundTransparency = 1
	img.Image = UITheme.image(sheet) or ""
	if rect then
		aim(img, rect, false)
	end
	img.ZIndex = z or 1
	img.Parent = parent
	return img
end

-- A bough: one painted strip of blocks (tree_bough: a row a colour, ROW_PX high, its picture repeats every LOOP px) cut into
-- short pieces that lie along the curve, each a little over the one before, thinner and thinner. The left side's run backward
-- through the strip, so its light falls from above on both sides. Returns the pieces: { L, At (the point of the curve in
-- its middle), X, W (its cut of the strip), Z (its layer while it is locked) }.
local ROW = { green = 0, teal = 128, blue = 256, violet = 384, pink = 512, locked = 640, gold = 768 }
local ROW_PX, LOOP, SLICE, LAP = 128, 256, 5, 0.16
local THICK, THIN = 1.35, 0.5 -- the strip's height at the heart and at the last level (units; the painted limb is 0.76 of it)
local function makeBough(parent, name, lay, at, sz, z)
	local P, n, out, x = lay.P, #lay.P, {}, 0
	for i = 1, n - 1, SLICE do
		local j = math.min(i + SLICE, n)
		local d = P[j] - P[i]
		local thick = THICK + (THIN - THICK) * (((i + j) / 2 - 1) / (n - 1)) ^ 0.75
		local px = ROW_PX / thick
		local w = math.min(LOOP, (d.Magnitude + LAP) * px)
		local l = cell(parent, name .. i, "tree_bough", nil, z + #out)
		l.Size, l.Position = sz(d.Magnitude + LAP, thick), at((P[i] + P[j]) / 2)
		l.Rotation = math.deg(math.atan2(d.Y, d.X)) - (if lay.Side < 0 then 180 else 0)
		table.insert(out, { L = l, At = (i + j) / 2, X = x, W = w, Z = l.ZIndex })
		x = (x + d.Magnitude * px) % LOOP
	end
	return out
end
-- its colours, from the upgrade's record w: On = lit from the heart up to that point of the curve, Far = from there on it lies too
-- far off to matter yet, Gold = the path of a hover, Grown = how far it has grown yet (the opening; nil = all of it)
local AWAY = rgb(204, 224, 255) -- the tint of what is far off
local function paintBough(w)
	for _, c in w.Bough do
		local st = if w.Gold and c.At <= w.Gold then "gold" elseif c.At <= w.On then w.Def.Art else "locked"
		if c.St ~= st then
			c.St = st
			aim(c.L, { c.X, ROW[st], c.W, ROW_PX }, w.Side < 0)
			c.L.ZIndex = c.Z + (if st == "locked" then 0 else 10 ^ 6) -- a side's boughs share their trunk: the lit one shows
		end
		c.L.ImageColor3 = if st == "locked" and c.At > w.Far then AWAY else C.White
		c.L.Visible = w.Grown == nil or c.At <= w.Grown
	end
end

-- the bank of block clouds, n rounds of it side by side. Tiled, a picture wraps from top to bottom too: its solid foot showed as a
-- dark line along its empty upper edge (the phone, 2026-12-23), so that edge is faded out
local function tileBank(bank, n)
	bank.ScaleType, bank.TileSize = Enum.ScaleType.Tile, UDim2.fromScale(1 / n, 1)
	local g, key = Instance.new("UIGradient"), NumberSequenceKeypoint.new
	g.Rotation, g.Transparency = 90, NumberSequence.new({ key(0, 1), key(0.06, 1), key(0.1, 0), key(1, 0) })
	g.Parent = bank
end

-- Owner, 2026-12-22: "make sure no backgrounds are stale solids". The tree's own sky goes on at dusk behind the words of the
-- side card (the phone's drawer) and of the hover card: its light, a bank of clouds drifting along the foot, a loose feather
-- or two, dark enough for white words. f: the face, w x h px; inset: px left free round it for its bevel line.
local function duskSky(f, corner, w, h, inset, feathers)
	local art = Kit.artLayer(f, corner)
	art.Size = UDim2.fromScale(1 - 2 * inset / w, 1 - 2 * inset / h)
	local far = Kit.artImage(art, "Far", UITheme.image("tree_sky"), 1)
	far.ImageColor3, far.ScaleType = rgb(122, 92, 214), Enum.ScaleType.Crop
	far.Size, far.Position = UDim2.fromScale(1.25, 1.12), UDim2.fromScale(0.42, 0.5)
	Kit.loop(far, 14, { Position = UDim2.fromScale(0.58, 0.5) })
	local high = math.min(0.3, 0.55 * w / h) -- the clouds' share of the height; the picture wraps left to right
	local round = high * h * 1024 / 256 / w
	local n = math.ceil(1 / round) + 1
	local bank = Kit.artImage(art, "Clouds", UITheme.image("ui_cloud_bank"), 2)
	bank.ImageColor3, bank.ImageTransparency = rgb(138, 104, 228), 0.25
	tileBank(bank, n)
	bank.Size, bank.Position = UDim2.fromScale(n * round, high), UDim2.fromScale(n * round / 2, 1 - high * 0.42)
	Kit.slide(bank, round * w / 12, { Position = UDim2.fromScale(n * round / 2 - round, 1 - high * 0.42) })
	far:SetAttribute("Bleed", true) -- both run past the face, which clips them (the UI probe's Bleed rule)
	bank:SetAttribute("Bleed", true)
	for i, l in feathers do
		Kit.looseFeather(art, l[1], l[2], l[3], l[4], i)
	end
end

-- the money, in the top bar beside the title (it counts down on a buy). Owner, 2026-12-22: "The top icon for the amount of cash you
-- have is way too wide I feel like?": the pill is as wide as its icon and its number, and follows them as they grow. Set(n) = the
-- money now, Fit(dt) = every frame
local function moneyPill(d, bag)
	local money = { Set = function() end, Fit = function() end }
	if not (d.TabsArea and d.Tabs and d.Tabs.W and d.Tabs.H) then
		return money
	end
	local cash = Kit.Num("Stardust", 0)
	local W, H = d.Tabs.W, d.Tabs.H * 0.92 -- the bar's width, the pill's height (px)
	local x0, room = 0.01 * W, 0.52 * W -- where it begins; the zoom buttons stand right of this
	local icon, from = 0.98 * H, 1.2 * H -- the icon's width; where the number begins
	local pill = Kit.slab(d.TabsArea, { Name = "SkyTreeMoney", Rect = { 0.2, 0.5, 0.38, 0.92 }, Pair = Kit.TSR.Well, Foot = false, Corner = 0.5, Light = 0.2, ZIndex = d.TabsArea.ZIndex + 1 })
	-- the icon and the number lie on a row of a fixed size over the pill, so they stay put while it grows
	local row = UITheme.frame(d.TabsArea, { Name = "SkyTreeCash", Transparency = 1, Size = UDim2.fromScale(room / W, 0.92), Position = UDim2.fromScale((x0 + room / 2) / W, 0.5), ZIndex = pill.ZIndex + 1 })
	bag.add(function()
		pill:Destroy()
		row:Destroy()
	end)
	UITheme.icon(row, "icon_cash", { Name = "Icon", Size = UDim2.fromScale(icon / room, 0.98), Position = UDim2.fromScale((0.12 * H + icon / 2) / room, 0.5), ZIndex = row.ZIndex + 1 })
	local text = style(Kit.text(row, { Name = "Amount", Text = cashText(cash), XAlign = Enum.TextXAlignment.Left, Rect = { (from + room) / 2 / room, 0.5, (room - from) / room, 0.82 }, ZIndex = row.ZIndex + 1, Stroke = 0.12 }), "Cash")
	local wide, goal = 0, 0
	local function measure()
		local a = text.AbsoluteSize.X
		if a > 1 then
			goal = from + math.min(UITheme.words(text).X / a, 1) * (room - from) + 0.42 * H
		end
	end
	function money.Set(n)
		if n ~= cash then
			UITheme.countTo(text, cash, n, 0.45, { Prefix = "$" })
			cash = n
		end
	end
	function money.Fit(dt)
		if math.abs(goal - wide) > 0.25 then
			wide = if wide == 0 or calm() then goal else wide + (goal - wide) * (1 - math.exp(-20 * dt))
			pill.Size, pill.Position = UDim2.fromScale(wide / W, 0.92), UDim2.fromScale((x0 + wide / 2) / W, 0.5)
		end
	end
	UITheme.onWords(text, measure)
	text:GetPropertyChangedSignal("AbsoluteSize"):Connect(measure)
	measure()
	money.Fit(0)
	return money
end
SkyTreeScreen.MoneyPill = moneyPill -- the Wings window wears it too

local quietUntil = 0
function SkyTreeScreen.Quiet()
	return os.clock() < quietUntil
end

------------------------------------------------------------------------------------------------ the films (Cine/TreeFilm, Cine/SetsTree)

local lastFilm = -100 -- when the last one ended
local arrived = false -- the arrival has been seen in this session
local heartAt = nil -- where the heart stands on the screen in the whole tree's view, as shares of it: a film's last light goes there

local function fresh() -- Studio QA
	return RunService:IsStudio() and Players.LocalPlayer:GetAttribute("QACineFresh") == true
end

local function runner()
	local ok, F = pcall(require, script.Parent.Parent:WaitForChild("Cine"):WaitForChild("FlightFilm"))
	return if ok then F else nil
end

-- what the small films show (and the window they end in): fetched as the hut's prompt comes up, or as the window opens
local function fetch()
	local F = runner()
	local film = F and F.Load("TreeFilm")
	if film then
		film.Load()
	end
end
do
	local near
	near = ProximityPromptService.PromptShown:Connect(function(prompt)
		if prompt:GetAttribute("Station") == "SkyTree" then
			near:Disconnect()
			fetch()
		end
	end)
end

-- the big film's module, where it is installed
local function sets()
	local ok, T = pcall(function()
		local m = script.Parent.Parent:WaitForChild("Cine"):FindFirstChild("SetsTree")
		return m and require(m)
	end)
	return if ok then T else nil
end

-- the hero is in the hub and nothing else is on
local function free()
	local lp, st = Players.LocalPlayer, Kit.State()
	local auto = lp:GetAttribute("AutoTest")
	local hum = lp.Character and lp.Character:FindFirstChildOfClass("Humanoid")
	return st ~= nil and hum ~= nil and hum.Health > 0 and st.FlightState == "Hub" and not st.CineBusy and lp:GetAttribute("Training") ~= true and not (type(auto) == "string" and auto ~= "")
end

-- the film runner, if film o may play now: also at the tree, and not too soon after the last one
local function stage(o)
	if not free() or not Kit.near(WorldConfig.Hub.SkyTree) or (o.Short and not fresh() and os.clock() - lastFilm < 25) then
		return nil
	end
	local F = runner()
	return if F and not F.Now() then F else nil
end

-- plays film o ({ Kind, Look, Short, Key }), then calls ended() in the hub once it has given everything back; false: it may not play
local function play(o, ended)
	local F = stage(o)
	if not F then
		return false
	end
	local st, running = Kit.State(), nil
	o.Colors = { Pens = GROUPS.Pens.Color, Wings = GROUPS.Wings.Color, Pets = GROUPS.Pets.Color }
	local t = BY_KEY[o.Key]
	o.Group, o.Color = t and t.Group, t and TONES[t.Art].Pair[2]
	o.Mark = heartAt -- before the first buy: measured on the window at 16:9 and on a phone (ScreenManager's rule for a small one)
		or (if UserInputService.TouchEnabled and workspace.CurrentCamera.ViewportSize.Y < 600 then Vector2.new(0.5, 0.85) else Vector2.new(0.34, 0.875))
	o.Done = function(why)
		if not running then -- it failed as it started
			return
		end
		lastFilm = os.clock()
		if why ~= "Died" and why ~= "Replaced" and st.FlightState == "Hub" then
			task.defer(ended)
		end
	end
	running = F.Run("TreeFilm", o)
	return running ~= nil
end

if RunService:IsStudio() then
	Players.LocalPlayer:GetAttributeChangedSignal("QASkyTreeFilm"):Connect(function()
		local ok, o = pcall(HttpService.JSONDecode, HttpService, Players.LocalPlayer:GetAttribute("QASkyTreeFilm"))
		if ok and type(o) == "table" then
			play(o, function() end)
		end
	end)
	task.defer(function() -- (tools/cine_clip.py plays the big one by its kinds)
		local big = sets()
		if big then
			big.Install()
		end
	end)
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
	task.spawn(fetch)
	-- { Key, Level }: the window is back from a buy's film to finish that buy
	local ret = if type(args.Return) == "table" and BY_KEY[args.Return.Key] and tonumber(args.Return.Level) then args.Return else nil
	-- v4: the tree drawn (TW, its branches; LAY, their layout) and the levels it shows. Studio QA (QASkyTreeTest =
	-- "big", read as the window opens) draws testBranches' made-up tree of 100 levels instead; it buys nothing
	local TW, LAY, testLv = TWIGS, LAYOUT, nil
	if RunService:IsStudio() and lp:GetAttribute("QASkyTreeTest") == "big" then
		TW = testBranches()
		LAY = Layout.Layout(TW)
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
	local treeAt, placeSky
	local function placeTree() -- the viewport on the body: its left, top and foot stay, its width is Vw
		tree.Size = UDim2.fromScale(Vw / bw, Vh / bh0)
		tree.Position = UDim2.fromScale((treeX0 + Vw / 2) / bw, (treeY0 + Vh / 2) / bh0)
		treeAt = tree.Position
		if placeSky then
			placeSky()
		end
	end
	tree.Name = "Tree"
	tree.AnchorPoint = Vector2.new(0.5, 0.5)
	placeTree()
	tree.BackgroundTransparency = 1
	tree.BorderSizePixel = 0
	tree.ScrollingEnabled = false
	tree.ScrollBarThickness = 0
	tree.CanvasSize = UDim2.new() -- never over the tree itself (a share is one of the whole body: beside the phone's card the badges came out oval)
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
			table.insert(taps, { LAY.Tiles[key], math.max(U.HitTile * px, TAP) })
			for _, nd in lay do
				table.insert(taps, { nd.P, math.max(Layout.HitSize(nd) * px, TAP) })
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
	-- v4: all the way out the whole tree fits, on any screen; a tree smaller than the view is never blown up past 1
	local function zFit()
		return math.max(0.05, math.min(1, Vw / (CW * u), Vh / (CH * u)))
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
	local wingF = nil -- v6: the wings' own frame behind the tree, laid over the canvas (it lies in the sky's layer)
	local onView = nil -- what follows the view (set further down): the words by zoom, the names, the hover card, the taps
	-- soft = a drag's rubber band may hold the canvas past its range (the frame step springs it back after the release)
	local function applyView(soft)
		if not soft then
			local x0, x1, y0, y1 = range(view.Z)
			view.X, view.Y = math.clamp(view.X, x0, x1), math.clamp(view.Y, y0, y1)
		end
		canvas.Position = UDim2.fromScale(view.X / Vw, view.Y / Vh)
		canvas.Size = UDim2.fromScale(CW * u * view.Z / Vw, CH * u * view.Z / Vh)
		if wingF then
			wingF.Position, wingF.Size = UDim2.fromScale(view.X / fullW, view.Y / Vh), UDim2.fromScale(CW * u * view.Z / fullW, CH * u * view.Z / Vh)
		end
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
	local function keepInView(p, pill) -- pill: where that level's price stands and its new value counts up; it stays whole too
		local v, m = toView(p), u * view.Z
		local q = if pill then toView(pill) else v
		local w, h = if pill then 0.75 * U.PillW * m else m, if pill then 0.5 * U.PillH * m else m
		if math.min(v.X - m, q.X - w) < 0 or math.max(v.X + m, q.X + w) > Vw or math.min(v.Y - m, q.Y - h) < 0 or math.max(v.Y + m, q.Y + h) > Vh then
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
	-- glide (secs) or jump to zoom z1 with the tree point c1 in the middle
	local function glideTo(c1, z1, secs)
		halt()
		local z0 = view.Z
		local c0 = fromView(Vector2.new(Vw / 2, Vh / 2))
		local function put(e)
			local z = z0 * (z1 / z0) ^ e
			local c = c0:Lerp(c1, e)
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
	local function fitAll(secs) -- the whole tree in the middle (the fit button)
		glideTo(mid, zFit(), secs)
	end
	applyView()
	-- Studio QA: the sizes and the layout's faults (tools/sky_tree_shots.py reads it)
	do
		local nodeCount = 0
		for _, nodes in LAY.Nodes do
			nodeCount += #nodes
		end
		tree:SetAttribute("Layout", string.format("view %dx%d px, unit %d px, tree %dx%d units (%dx%d px), zoom %.2f-%.2f, nodes %d, boughs x%.2f, faults %d %s",
			math.floor(Vw), math.floor(Vh), math.floor(u), math.floor(CW), math.floor(CH), math.floor(CW * u), math.floor(CH * u), zFit(), Z_MAX,
			nodeCount, LAY.K, #LAY.Faults, table.concat(LAY.Faults, ",", 1, math.min(#LAY.Faults, 4))))
	end

	-- soft light may fade past the panel and the screen edge (the UI probe's Bleed rule): nothing read or tapped is there
	local function bleed(g)
		if g then
			g:SetAttribute("Bleed", true)
		end
		return g
	end
	-- v5: the painted sky (tree_sky: its light and its far clouds) fills the viewport under the tree, a bank of near
	-- clouds drifts along its foot, and both lean a little as the tree is panned (skyLean). v9: both are the films' block
	-- clouds. v6: the wings hang between the
	-- two in a layer of their own (a CanvasGroup, so they fade back behind the tree as one picture). The viewport is a window
	-- with round corners: what lies in it clips square, so a rim in the panel's own colour covers the four corners under the
	-- window's edge.
	local skyLean, wingLayer, dusk
	do
		local panel = body.Parent
		do -- the strip under the title is no bare violet either: Settings' drifting feathers
			local w, h = d.PW or bw, (d.PH or bh0) + raise
			local art = Kit.artLayer(panel, 0.04)
			art.ZIndex = 0
			Kit.featherTile(art, w, h, 64)
			local pattern = art:FindFirstChild("Pattern")
			if pattern then
				pattern:SetAttribute("Bleed", true)
			end
		end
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
		local sky = UITheme.frame(body, { Name = "Sky", Color = rgb(74, 150, 248), ZIndex = z0 })
		sky.ClipsDescendants = true
		local air = bleed(UITheme.frame(sky, { Name = "Air", Transparency = 1 })) -- as wide as the viewport with the phone's drawer shut
		local far = bleed(cell(air, "Far", "tree_sky", nil, 1))
		far.ScaleType = Enum.ScaleType.Crop
		far.Size = UDim2.fromScale(1.08, 1.08)
		local shade = bleed(UITheme.frame(air, { Name = "Dusk", Color = rgb(22, 10, 84), Transparency = 1, ZIndex = 2 }))
		wingLayer = bleed(Kit.artLayer(air, 0))
		wingLayer.Name, wingLayer.ZIndex = "Wings", 3
		wingF = bleed(UITheme.frame(wingLayer, { Name = "Pair", Transparency = 1 }))
		local BANK_H, BANK_Y = 0.26, 0.99 -- the near clouds: their height and middle as shares of the viewport's height
		local bankAt = bleed(UITheme.frame(air, { Name = "Bank", Transparency = 1, Size = UDim2.fromScale(1, BANK_H), Position = UDim2.fromScale(0.5, BANK_Y), ZIndex = 4 }))
		local bank = bleed(cell(bankAt, "Clouds", "ui_cloud_bank", nil, 1)) -- (the picture wraps left to right)
		local round = BANK_H * Vh * 1024 / 256 / fullW -- one round of the bank, as a share of the viewport's width
		local rounds = math.ceil(1.12 / round) + 1
		tileBank(bank, rounds)
		bank.Size, bank.Position = UDim2.fromScale(rounds * round, 1), UDim2.fromScale(rounds * round / 2 - 0.06, 0.5)
		dusk = function(alpha) -- the sky and its near clouds darken while the wings change
			shade.BackgroundTransparency = 1 - alpha
			bank.ImageColor3 = C.White:Lerp(shade.BackgroundColor3, alpha)
		end
		if not calm() then
			local drift = TweenService:Create(bank, TweenInfo.new(round * fullW / 14, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1), { Position = UDim2.fromScale(rounds * round / 2 - 0.06 - round, 0.5) })
			drift:Play()
			bag.add(function()
				drift:Cancel()
			end)
		end
		skyLean = function()
			local dx, dy = math.clamp((view.X - Vw / 2) / Vw, -1, 1), math.clamp((view.Y - Vh / 2) / Vh, -1, 1)
			far.Position = UDim2.fromScale(0.5 + dx * 0.03, 0.5 + dy * 0.03)
			bankAt.Position = UDim2.fromScale(0.5 + dx * 0.05, BANK_Y + dy * 0.05)
		end
		local short, rimR = math.min(Vw, Vh), 1.4 * RIM_PX -- the window's round corners (px)
		local rimMask = UITheme.frame(body, { Name = "RimMask", Transparency = 1, ZIndex = z0 + 2 })
		UITheme.corner(rimMask, rimR / short)
		local maskPx = 0.42 * rimR + 1 -- as far as a square corner stands out of the round one
		local mask = UITheme.stroke(rimMask, maskPx / short, C.White, Enum.ApplyStrokeMode.Border)
		pcall(function()
			mask.BorderStrokePosition = Enum.BorderStrokePosition.Outer
		end)
		local maskGrad = Instance.new("UIGradient")
		maskGrad.Rotation, maskGrad.Color = 90, ColorSequence.new(panelAt(topIn - maskPx), panelAt(topIn + Vh + maskPx))
		maskGrad.Parent = mask
		local rim = UITheme.frame(body, { Name = "Rim", Transparency = 1, ZIndex = z0 + 3 })
		UITheme.corner(rim, rimR / short)
		UITheme.outline(rim, { Dark = Kit.TSR.Edge, LightAlpha = 0.6 })
		placeSky = function() -- the sky and its rim follow the viewport (the phone's drawer narrows it)
			for _, g in { sky, rimMask, rim } do
				g.Size, g.Position = tree.Size, treeAt
			end
			air.Size, air.Position = UDim2.fromScale(fullW / Vw, 1), UDim2.fromScale(fullW / Vw / 2, 0.5)
		end
		placeSky()
		task.defer(placeTree) -- ScreenManager pops a window's pieces one after another, but not one that is sized again: the tree, its sky and their rim come in as one
	end
	-- layers: the Screens gui orders siblings only (ZIndexBehavior Sibling), so every layer is a child of the canvas
	local Z = { Bough = zt + 2, HeadGlow = zt + 4, Halo = zt + 5, Head = zt + 6, Hub = zt + 7, Plate = zt + 8, SelRing = zt + 9, Node = zt + 10, Badge = zt + 11, Next = zt + 12, Fx = zt + 13, Count = zt + 14, Hit = zt + 15, Slam = zt + 16 }

	------------------------------------------------------------------------------------------- the wings and the heart
	local HEART = Vector2.zero
	local function part(parent, name, piece, unit, z) -- a piece of tree_parts in its own size, on a parent `unit` units wide
		local r = PARTS[piece]
		local img = cell(parent, name, "tree_parts", r, z)
		img.Size = UDim2.fromScale(r[3] / PX / unit, r[4] / PX / unit)
		return img
	end
	-- a burst of rays round p that fades (behind the gems, over the boughs; or in the wings' layer, behind them)
	local function burstRays(p, sizeU, secs, parent, color)
		local rays = bleed(UITheme.rays(parent or canvas, { Alpha = 0.9, Size = sizeU / CH, Position = at(p), Spin = 5, ZIndex = if parent then 2 else Z.Halo, Color = color or rgb(255, 184, 24) }))
		if rays then
			TweenService:Create(rays, TweenInfo.new(secs * 0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, secs * 0.4), { ImageTransparency = 1 }):Play()
			task.delay(secs + 0.1, function()
				rays:Destroy()
			end)
		end
	end
	local function shake(gui, base, amp, secs)
		if calm() then
			return
		end
		UITheme.animate(gui, secs, function(k)
			local a = (1 - k) * amp
			gui.Position = base + UDim2.fromScale(math.sin(k * 47) * a, math.cos(k * 39) * a * 0.7)
		end)
	end
	-- soft rays turn slowly behind the wings
	bleed(UITheme.rays(wingF, { Alpha = 0.3, Size = 26 / CH, Position = at(Vector2.new(0, -5)), Spin = 60, ZIndex = 0, Color = rgb(255, 248, 214) }))
	local rig = Wings.Rig({
		Layer = wingLayer, Frame = wingF, Half = CW / 2, Image = UITheme.image, Glow = UITheme.Images.Glow, Sfx = sfx, Calm = calm,
		At = function(x, y)
			return UDim2.fromScale((x - Bx[1]) / CW, (y - Bx[2]) / CH)
		end,
		Sz = function(w, h)
			return UDim2.fromScale(w / CW, h / CH)
		end,
		Dusk = dusk,
		Rays = function(units, secs, color)
			burstRays(Vector2.new(0, -5), units, secs, wingF, color)
		end,
		Shake = function()
			shake(tree, treeAt, 0.006, 0.4)
		end,
	})
	local wingsAt, wingsQA = nil, nil -- how many levels the wings stand for; Studio QA's own number (QASkyTreeWings)

	-- the heart: a star and every level owned / every level there is
	local hubF = UITheme.frame(canvas, { Name = "Hub", Transparency = 1, Size = sz(U.Hub), Position = at(HEART), ZIndex = Z.Hub })
	local hubLight
	do
		local light = bleed(UITheme.glow(hubF, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(2.1, 2.1), rgb(255, 226, 110), 0.85, 1))
		if light then
			Kit.loop(light, 1.4, { ImageTransparency = 0.5 })
		end
		hubLight = bleed(UITheme.glow(hubF, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(3, 3), C.White, 0, 1)) -- its beat, in the bought group's colour
	end
	part(hubF, "Heart", "heart", U.Hub, 2)
	UITheme.icon(hubF, "icon_star", { Name = "Star", Size = UDim2.fromScale(0.33, 0.33), Position = UDim2.fromScale(0.5, 0.35), ZIndex = 3 })
	local hubText = style(UITheme.label(hubF, { Name = "Total", Text = "", Size = UDim2.fromScale(0.68, 0.22), Position = UDim2.fromScale(0.5, 0.61), ZIndex = 4, Glow = true }), "Name")

	-- a white line round the selected level, and the light behind a hovered upgrade's medallion
	local ringF = UITheme.frame(canvas, { Name = "Ring", Transparency = 1, ZIndex = Z.SelRing }) -- it moves with a level that rises
	local selRing = UITheme.frame(ringF, { Name = "SelRing", Transparency = 1 })
	UITheme.corner(selRing, 0.3)
	UITheme.stroke(selRing, 0.09, C.White, Enum.ApplyStrokeMode.Border)
	local headGlow = bleed(UITheme.glow(canvas, at(HEART), sz(U.Tile * 1.7), C.White, 1, Z.HeadGlow))
	if headGlow then
		headGlow.Visible = false
	end

	------------------------------------------------------------------------------------------------- the upgrades
	local twig = {}
	local sel = nil -- { Key, Level, Follow }: the node on the card; Follow = it moves on with the upgrade's next level
	local known = {} -- key -> the level the server confirmed, until the saved levels catch up with it
	local introDone = calm() or ret ~= nil
	local touched = false -- the player moved the view (the opening then leaves it alone)
	local moved, pinched, tapQuietUntil = false, false, 0 -- a drag / two fingers have moved it (until all are up), or just ended: no release of theirs is a tap
	local hitAt = {} -- tap area -> its tree point (a gamepad's selection pulls it into view)
	local select, showCard, click -- forward
	local picks, grabs = 0, 0 -- taps on nodes, tiles and buttons (a tap on the bare tree puts the phone's card drawer away); presses on the tree

	local function tapOk()
		return not moved and not pinched and os.clock() >= tapQuietUntil
	end

	-- the upgrade's level as the tree shows it: a confirmed buy counts before the saved levels arrive
	local function owned(key, lv)
		local n, k = levelOf(key, lv), known[key]
		if k and k > n then
			return k
		end
		known[key] = nil
		return n
	end

	-- a level: the upgrade's token, or for a milestone a tile with its picture and, at its foot, what it gives
	local function makeNode(w, lvl, nd)
		local holder = UITheme.frame(canvas, { Name = w.Def.Key .. "Node" .. lvl, Transparency = 1, Size = sz(nd.S), Position = at(nd.P), ZIndex = Z.Node })
		local inner = UITheme.frame(holder, { Name = "Body", Transparency = 1 })
		local tile = nd.Big or not w.Def.Token
		local gem = cell(inner, "Gem", "tree_nodes", nil, 1)
		local k = if tile then TILE else TOKEN
		gem.Size = UDim2.fromScale(k, k)
		local icon = nil
		if tile then
			icon = cell(inner, "Icon", w.Ladder.Icon, nil, 2)
			icon.Size, icon.Position = UDim2.fromScale(0.66, 0.66), UDim2.fromScale(0.5, 0.36)
		end
		return { Holder = holder, Body = inner, Gem = gem, Tile = tile, Icon = icon, Rest = UDim2.fromScale(0.5, 0.5) } -- Rest = where Body sits
	end

	-- a medallion: the upgrade's big tile, with its picture and its levels owned / its levels
	local function makeHead(w)
		local holder = UITheme.frame(canvas, { Name = "Head" .. w.Def.Key, Transparency = 1, Size = sz(U.Tile), Position = at(LAY.Tiles[w.Def.Key]), ZIndex = Z.Head })
		local medal = cell(holder, "Medal", "tree_nodes", NODES["tile_" .. w.Def.Art], 1)
		medal.Size = UDim2.fromScale(TILE * 0.94, TILE * 0.94)
		UITheme.icon(holder, w.Ladder.Icon, { Name = "Icon", Size = UDim2.fromScale(0.62, 0.62), Position = UDim2.fromScale(0.5, 0.37), ZIndex = 2 })
		local chip = UITheme.frame(holder, { Name = "Chip", Transparency = 1, Size = UDim2.fromScale(0.8, 0.27), Position = UDim2.fromScale(0.5, 0.785), ZIndex = 8 })
		local chipText = style(UITheme.label(chip, { Name = "Count", Text = "", ZIndex = 9, Stroke = false, Glow = true }), "Name")
		return { Holder = holder, Chip = chip, ChipText = chipText }
	end

	local boughs = UITheme.frame(canvas, { Name = "Boughs", Transparency = 1, ZIndex = Z.Bough })
	local hits = {} -- v4: every tap area and its piece's size (units): sizeHits fits them to the zoom on touch
	local TAIL = 0.8 -- the size of a price bubble's tail (units)
	for order, t in TW do
		local key = t.Key
		local l = t.Ladder
		local tone = TONES[t.Art]
		local lay, tile = LAY.Nodes[key], LAY.Tiles[key]
		local bough = LAY.Boughs[key]
		-- Show = the levels the tree shows as bought, Hold = as many at most (a buy's film has just ended: its level comes with its
		-- bloom), Fly = the buys whose light is still on its way to the heart, On = how far the bough is lit
		local w = { Def = t, Ladder = l, Tone = tone, Max = #l.Costs, L = lay, Nodes = {}, Hits = {}, Show = 0, Fly = 0, On = 0, Far = 0, Side = bough.Side, Path = bough }
		twig[key] = w
		w.Bough = makeBough(boughs, key, bough, at, sz, (w.Max * 100 + order) * 200)
		w.Spark = bleed(cell(boughs, "Spark" .. key, "tree_parts", PARTS.light, 10 ^ 7)) -- the light that runs along the owned stretch
		w.Spark.Size, w.Spark.ImageColor3, w.Spark.Visible = sz(2.2, 0.8), tone.Pair[1]:Lerp(C.White, 0.35), false
		w.Head = makeHead(w)
		local pb = LAY.Plates[key]
		w.Plate = tag(canvas, { Name = "Plate" .. key, Color = tone.Pair[2], Text = t.Label, Size = sz(pb.W, pb.H), Position = at(Vector2.new(pb.X, pb.Y)), ZIndex = Z.Plate })
		for lvl, nd in lay do
			w.Nodes[lvl] = makeNode(w, lvl, nd)
		end
		-- the next level stands in its colour's light
		w.Halo = bleed(UITheme.frame(canvas, { Name = "Halo" .. key, Transparency = 1, ZIndex = Z.Halo, Visible = false }))
		w.Light = bleed(UITheme.glow(w.Halo, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1.05, 1.05), tone.Pair[2], 1, 1))
		if w.Light then
			Kit.loop(w.Light, 0.7, { ImageTransparency = 0.6 })
		end
		-- its price: a speech bubble (TSR-04's "Open!") whose tail points at the level
		w.Price = tag(canvas, { Name = "Price" .. key, Kind = "Lime", Text = "", Size = sz(U.PillW, U.PillH), Corner = 0.42, LabelSize = UDim2.fromScale(0.86, 0.8), Position = at(lay[1].Pill), ZIndex = Z.Badge, Visible = false })
		UITheme.stroke(w.Price, 0.075 / U.PillH, UITheme.Colors.TextInk, Enum.ApplyStrokeMode.Border).ZIndex = 3 -- as thick and dark as its tail's edge, over the pill's own
		w.Price:SetAttribute("AnchorReason", "it rises with its level")
		w.Tail = cell(w.Price, "Tail", "tree_nodes", NODES.tail, w.Price.ZIndex + 1)
		w.Tail.Size = UDim2.fromScale(TAIL / U.PillW, TAIL / U.PillH)
		cell(w.Tail, "Ink", "tree_nodes", NODES.tail_ink) -- (the bubble's colour tints the tail, not its edge)
		-- taps: the medallion and the price stand for the upgrade's next level, a node for its own (a full 44 px on touch)
		local function hitArea(name, p, size, lvl)
			local b = hitButton(canvas, name, at(p), sz(size), Z.Hit)
			b.Activated:Connect(function(input)
				local from = input and input.UserInputType
				click(key, if lvl == "next" then w.At else lvl, from ~= Enum.UserInputType.MouseButton1 and from ~= Enum.UserInputType.Touch)
			end)
			return b
		end
		local function hitSpot(name, p, size, lvl)
			local h = { B = hitArea(name, p, math.max(size, hitU), lvl), S = size, P = p, R = math.max(size, hitU) / 2 }
			hitAt[h.B] = p
			table.insert(hits, h)
			return h
		end
		hitSpot("Pick" .. key, tile, U.HitTile)
		for lvl, nd in lay do
			w.Hits[lvl] = hitSpot(key .. "Hit" .. lvl, nd.P, Layout.HitSize(nd), lvl)
		end
		w.Tap = hitArea("Price" .. key .. "Hit", lay[1].Pill, 1, "next")
		w.Tap.Visible, w.Tap.Selectable = false, false
	end

	local ringed = false
	local function placeRing() -- it glides on to the next level with the price
		local w = twig[sel.Key]
		local node = w.Nodes[sel.Level]
		local edge = w.Rises == sel.Level -- it stands clear of the edge of one that can be bought
		local to = { Position = at(w.L[sel.Level].P), Size = sz(node.Size * (if node.Tile then (if edge then 1.26 else 1.13) elseif edge then 1.5 else 1.26)) } -- (a token is drawn wider than its place)
		if ringed and not calm() then
			TweenService:Create(selRing, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), to):Play()
		else
			ringed, selRing.Position, selRing.Size = true, to.Position, to.Size
		end
	end

	------------------------------------------------------------------------------------------------- the card
	-- the Pets screen's tilted 3D stat card (Kit.card3D): every row turns along the card's perspective (card.Row)
	-- v3b: with no card beside the panel (a phone) the card is a drawer at the viewport's right: it slides in when a
	-- node or tile is tapped and the viewport narrows beside it; a tap on the bare tree slides it away again
	local drawer, drawerW, drawerK, drawerOpen = nil, 0, 0, false
	if not api.Side then
		drawerW = math.floor(Vh * Kit.CARD3D.Aspect) + 6
		drawer = UITheme.frame(body, { Name = "CardDrawer", Transparency = 1, Size = UDim2.fromScale(drawerW / bw, Vh / bh0), ZIndex = z0 + 4 })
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
	end
	local compact = hcPx < 480 -- a phone's card: bigger lines, no label words
	card.Paint(Kit.slabSeq(Kit.TSR.Box, false), UITheme.Look.Wall)
	local ar = Kit.CARD3D.W * Kit.CARD3D.Aspect / Kit.CARD3D.H -- the face's width / height
	duskSky(card.Fill, 0.05, hcPx * ar, hcPx, 2.5, { { 0.13, 0.3, 0.13, -30 }, { 0.88, 0.2, 0.1, 40 }, { 0.9, 0.42, 0.08, 105 } })
	local nameH = if compact then 0.085 else 0.07
	local nameText = Kit.text(card.Row("NameRow", 0.025 + nameH / 2, nameH, 0.88), { Name = "LadderName", Text = "", Rect = { 0.5, 0.5, 1, 1 }, Stroke = 0.14 })
	local tagH = if compact then 0.062 else 0.048
	local tagY = 0.025 + nameH + 0.012 + tagH / 2
	local groupTag = tag(card.Row("GroupRow", tagY, tagH, if compact then 0.72 else 0.52), { Name = "Group", Color = TONES.green.Pair[2], Text = "", Size = UDim2.fromScale(1, 1), ZIndex = 1 })
	local tileH = if compact then 0.25 else 0.27
	local tileY = tagY + tagH / 2 + 0.022 + tileH / 2
	local tileRow = card.Row("TileRow", tileY, tileH, tileH / ar)
	local tile = cell(tileRow, "Tile", "tree_nodes", nil, 3) -- the upgrade's medallion, as on the tree
	tile.Size = UDim2.fromScale(TILE * 0.96, TILE * 0.96)
	UITheme.rays(tileRow, { Alpha = 0.3, Size = 0.9, Position = UDim2.fromScale(0.5, 0.46), Spin = 24, ZIndex = 4 })
	UITheme.glow(tileRow, UDim2.fromScale(0.5, 0.47), UDim2.fromScale(0.96, 0.96), nil, 0.42, 4)
	local icon = nil
	local bh = math.max(0.078, (if d.Touch then 46 else 32) / hcPx)
	local btnY = 0.965 - bh / 2
	local buy -- forward
	local btn, btnHolder = Kit.button(card.Row("BuyRow", btnY, bh, 0.9), { Name = "Buy", Text = "BUY", Kind = "Lime", TSR = true, Rect = { 0.5, 0.5, 1, 1 }, OnActivated = function()
		buy(true)
	end })
	local btnAt = btnHolder.Position
	-- the stats: one dark glass box in the group's deep shade (TSR-05's stat rows), the level with a meter, old > new and
	-- what it does
	local boxTop, boxBottom = tileY + tileH / 2 + 0.025, btnY - bh / 2 - 0.022
	local statBox = card.Row("Stats", (boxTop + boxBottom) / 2, boxBottom - boxTop, 0.9)
	statBox.BackgroundColor3, statBox.BackgroundTransparency = TONES.green.Deep, 0.3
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

	local money = moneyPill(d, bag)

	------------------------------------------------------------------------------------------------------ painting
	local detail = true -- v4: the small words show (off zoomed out: onView)
	local hov = nil -- { W, L }: the node under the mouse
	local function sizeNode(w, lvl, secs)
		local node = w.Nodes[lvl]
		local to = sz(node.Size * (if not (hov and hov.W == w and hov.L == lvl) then 1 elseif node.State == "next" then 1.08 else 1.2)) -- (under the mouse)
		if secs and not calm() then
			TweenService:Create(node.Holder, TweenInfo.new(secs, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = to }):Play()
		else
			node.Holder.Size = to
		end
	end
	-- a level's words: its number (a maxed top has a star in its place), and what it gives: at the foot of every milestone, on a
	-- small level only while it is the next one. ahead: they are made and stay out of sight (the opening does that before the levels wake)
	local function paintWords(w, lvl, ahead)
		local node, token = w.Nodes[lvl], w.Def.Token
		local shown = detail and node.State ~= nil and node.Holder.Visible -- (the opening wakes the levels one by one)
		local function word(name, has, text, size, pos, z)
			if has and (shown or ahead) and not node[name] then
				node[name] = style(UITheme.label(node.Body, { Name = name, Text = text, Size = size, Position = pos, ZIndex = z, Stroke = false, Glow = true }), "Name")
			end
			if node[name] then
				node[name].Visible = has and shown
				node[name].TextTransparency = if node.State == "fog" then 0.2 else 0
			end
		end
		if node.Tile then
			word("N", node.State ~= "crown", tostring(lvl), UDim2.fromScale(0.62, 0.46), UDim2.fromScale(if lvl < 10 then 0.14 else 0.27, 0.13), 4) -- (two figures begin where one does: the next level beside it covered the first)
			word("Value", true, valueText(w.Def.Key, w.Ladder.Values[lvl + 1]), UDim2.fromScale(0.86, 0.36), UDim2.fromScale(0.5, 0.79), 3)
		else
			word("N", true, tostring(lvl), UDim2.fromScale(0.8, 0.62), UDim2.fromScale(0.5, NUMBER[token]), 3)
			word("Value", node.State == "next", valueText(w.Def.Key, w.Ladder.Values[lvl + 1]), UDim2.fromScale(1.3, 0.38), UDim2.fromScale(0.5, 1), 4)
		end
	end
	-- state: "owned", "next", "locked", "fog" (more than four levels past the next one) or "crown" (a maxed top)
	local function paintNode(w, lvl, state)
		local node, nd = w.Nodes[lvl], w.L[lvl]
		local awake = not node.Wait and (introDone or lvl <= (w.Reveal or 0))
		local woke = awake and not node.Holder.Visible
		node.Holder.Visible = awake
		if not awake and state ~= "fog" then
			state = "locked" -- the opening wakes the levels one by one (Reveal; back from a film: Wait): locked until then
		end
		if node.State == state then
			if woke then
				paintWords(w, lvl)
			end
			return
		end
		local was = node.State
		node.State = state
		node.Holder:SetAttribute("State", state)
		local crowned, far, lit = state == "crown", state == "fog", state == "owned" or state == "next"
		local piece = if node.Tile then "tile_" .. (if crowned then "gold" elseif lit then w.Def.Art else "locked") else w.Def.Token .. (if lit then "" else "_locked")
		aim(node.Gem, NODES[piece], false)
		node.Gem.ImageColor3 = if far then AWAY else C.White
		node.Gem.ImageTransparency = if far then 0.08 else 0
		if node.Icon then -- out of reach its picture is frosted over
			node.Icon.ImageTransparency = if lit then 0 elseif far then 0.5 else 0.35
			node.Icon.Visible = not crowned
		end
		if crowned and not node.Star then
			node.Star = UITheme.icon(node.Body, "icon_star", { Name = "Star", Size = UDim2.fromScale(0.62, 0.62), Position = UDim2.fromScale(0.5, 0.36), ZIndex = 2 })
		end
		if node.Star then
			node.Star.Visible = crowned
		end
		node.Size = nd.S * (if state == "next" then (if nd.Big then U.NextBig else U.NextSmall) elseif state == "locked" or far then U.Locked else 1)
		sizeNode(w, lvl, if was and introDone then 0.25 else nil)
		node.Holder.ZIndex = if state == "next" then Z.Next else Z.Node -- (it is bigger than its place, and the tail of its price ends under it)
		paintWords(w, lvl)
		if state == "next" and was and introDone then
			UITheme.pop(node.Holder, 0.6, 0.3)
		end
	end

	-- the price's tail points at its level, and leans over to one that stands beside it
	local function pointTail(w, nd)
		local v, W, H = nd.P - nd.Pill, U.PillW, U.PillH
		local beside -- how far the level stands to the tail's right (of a tail that hangs down)
		if math.abs(v.Y) / H >= math.abs(v.X) / W then
			local s, x = if v.Y > 0 then 1 else -1, math.clamp(v.X, 0.5 - W / 2, W / 2 - 0.5)
			w.Turn, beside = if s > 0 then 0 else 180, s * (v.X - x)
			w.Tail.Position = UDim2.fromScale(0.5 + x / W, 0.5 + s * (0.5 + 0.33 / H))
		else
			local s = if v.X > 0 then 1 else -1
			w.Turn, beside = -90 * s, -s * v.Y
			w.Tail.Position = UDim2.fromScale(0.5 + s * (0.5 + 0.33 / W), 0.5)
		end
		local shape = if math.abs(beside) > 0.25 then "lean" else "tail"
		aim(w.Tail, NODES[shape], beside < 0)
		aim(w.Tail.Ink, NODES[shape .. "_ink"], beside < 0)
		w.Tail.Rotation = w.Turn
	end

	-- the tap areas of the next level, as big as it is drawn, and of its price: cut back where another level's area begins
	local function fitNext(w, on)
		if w.Grew then -- the last one is a level like any other again
			w.Grew.B.Position, w.Grew.B.Size = at(w.Grew.P), sz(w.Grew.R * 2)
		end
		local h = if on then w.Hits[w.At] else nil
		w.Grew, w.Tap.Visible = h, false
		if not h or not h.B.Visible then
			return
		end
		local shared = 3.5 / (u * (if d.Touch then view.Z else Z_MAX)) -- two tap areas may share 4 px (the UI probe's rule); touch fits them again at every zoom
		local big, least = math.max(w.Nodes[w.At].Size, h.R * 2), if d.Touch then TAP / (u * view.Z) else 0
		local function fit(b, p, bw, bh, own) -- own: half of what it keeps in any case
			local x0, y0, x1, y1 = p.X - bw / 2, p.Y - bh / 2, p.X + bw / 2, p.Y + bh / 2
			for _, o in hits do
				if o.B ~= b then
					local r, dx, dy = (if o == h then big / 2 else o.R) - shared, o.P.X - p.X, o.P.Y - p.Y
					if math.abs(dx) < bw / 2 + r and math.abs(dy) < bh / 2 + r then
						if math.abs(dx) - bw / 2 > math.abs(dy) - bh / 2 then
							if dx > 0 then
								x1 = math.min(x1, o.P.X - r)
							else
								x0 = math.max(x0, o.P.X + r)
							end
						elseif dy > 0 then
							y1 = math.min(y1, o.P.Y - r)
						else
							y0 = math.max(y0, o.P.Y + r)
						end
					end
				end
			end
			x0, y0, x1, y1 = math.min(x0, p.X - own), math.min(y0, p.Y - own), math.max(x1, p.X + own), math.max(y1, p.Y + own)
			b.Position, b.Size = at(Vector2.new(x0 + x1, y0 + y1) / 2), sz(x1 - x0, y1 - y0)
			return math.min(x1 - x0, y1 - y0)
		end
		fit(h.B, h.P, big, big, h.R)
		w.Tap.Visible = fit(w.Tap, w.L[w.At].Pill, U.PillW, math.max(U.PillH, least), 0) >= least - 0.01
	end

	local function priceAt(t) -- the upgrade whose price lies under a spot of the tree: a price stands for its next level
		for _, tt in TW do
			local w = twig[tt.Key]
			local q = w.At and w.L[w.At].Pill
			if q and w.Price.Visible and math.abs(t.X - q.X) <= U.PillW / 2 and math.abs(t.Y - q.Y) <= U.PillH / 2 then
				return w
			end
		end
		return nil
	end

	-- what the next level wears (lvl nil: nothing): a clean edge in its upgrade's colour while it can be bought, a coat of thin ice that
	-- makes it paler while it cannot
	local function wear(w, lvl, can)
		local wears = lvl and (if can then lvl else -lvl)
		if w.Wears == wears then
			return
		end
		w.Wears = wears
		if w.Worn then
			w.Worn:Destroy()
			w.Worn = nil
		end
		if not lvl then
			return
		end
		local node = w.Nodes[lvl]
		local piece, k = if node.Tile then "tile" else w.Def.Token, if node.Tile then TILE else TOKEN
		local color = w.Tone.Pair[1]:Lerp(w.Tone.Pair[2], 0.55)
		if not can then
			w.Worn = cell(node.Body, "Ice", "tree_nodes", NODES[piece .. "_locked"], 1)
			w.Worn.Size, w.Worn.ImageTransparency = UDim2.fromScale(k, k), 0.5
		elseif node.Tile then -- (the tile with its dark line and its side is 2.33 x 2.45 units round, its face 2.16)
			w.Worn = UITheme.frame(node.Body, { Name = "Edge", Color = color, Size = UDim2.fromScale(2.53 / 2.16, 2.65 / 2.16), Position = UDim2.fromScale(0.5, 0.505), ZIndex = 0 })
			UITheme.corner(w.Worn, 0.255)
			UITheme.stroke(w.Worn, 0.01, C.TextInk, Enum.ApplyStrokeMode.Border)
		else
			w.Worn = cell(node.Body, "Edge", "tree_nodes", NODES[piece .. "_edge"], 0)
			w.Worn.Size, w.Worn.ImageColor3 = UDim2.fromScale(k * 1.125, k * 1.125), color -- (its cell is 180 px, a token's 160)
		end
	end

	local function paintLadder(w, lv, cash)
		local key = w.Def.Key
		local show = math.min(owned(key, lv), w.Hold or w.Max)
		for lvl = 1, w.Max do
			paintNode(w, lvl, if lvl <= show then (if lvl == w.Max then "crown" else "owned") elseif lvl == show + 1 then "next" elseif lvl > show + 5 then "fog" else "locked")
		end
		w.Show = show
		w.Head.ChipText.Text = if show >= w.Max then "MAX" else show .. "/" .. w.Max
		w.Far = w.L[math.min(show + 5, w.Max)].I
		if not w.Goal then -- (else its light is growing there: the frame step)
			w.On = if show > 0 then w.L[show].I else 0
		end
		paintBough(w)
		-- the next level and its price; a maxed upgrade has MAX at its last one
		local cost = w.Ladder.Costs[show + 1]
		local full = key == "Space" and penFull(lv)
		local can = cost ~= nil and not full and cash >= cost
		local lvl = math.min(show + 1, w.Max)
		local here = introDone and not w.Nodes[lvl].Wait
		local nd, priced = w.L[lvl], here and detail
		local fits = if priced and cost then lvl else 0 -- the level its tap areas stand for
		local from = if w.Price.Visible and w.At then w.L[w.At].Pill else nil
		w.Price.Visible = priced
		w.Halo.Visible = here and cost ~= nil
		wear(w, if here and cost then lvl else nil, can)
		local up = if here and can then lvl else nil
		if w.Rises ~= up then
			if w.Rises then -- the last one lies at its place again
				w.Nodes[w.Rises].Holder.Position = at(w.L[w.Rises].P)
				w.Price.AnchorPoint = Vector2.new(0.5, 0.5)
			end
			w.Rises, w.RisesAt = up, nil
		end
		if w.At ~= lvl or (priced and not from) then -- the price moves over from the last level, or comes out of its own
			w.At = lvl
			w.Halo.Position, w.Halo.Size = at(nd.P), sz(w.Nodes[lvl].Size * 3)
			pointTail(w, nd)
			w.Kind = nil
			UITheme.animate(w.Price, 0.22, function(k)
				w.Price.Position = at((from or nd.P):Lerp(nd.Pill, ease(k)))
			end)
		end
		if w.Fits ~= fits then
			w.Fits = fits
			fitNext(w, fits > 0)
		end
		local label = w.Price:FindFirstChild("Label")
		if label then
			label.Text = if not cost then "MAX" elseif full then "FULL" else cashText(cost)
		end
		local kind = if not cost then "Gold" elseif full then "Slate" elseif can then "Lime" else "Red"
		if w.Kind ~= kind then
			w.Kind = kind
			paintTag(w.Price, kind)
			local pal = UITheme.tsrButtonPal(kind)
			w.Tail.ImageColor3 = pal[1]:Lerp(pal[2], if w.Turn == 0 then 1 elseif w.Turn == 180 then 0 else 0.5)
		end
	end

	local cardKey = nil
	local function paintCard(lv, cash)
		local w = sel and twig[sel.Key]
		if not w then
			return
		end
		local key, g, lvl = w.Def.Key, GROUPS[w.Def.Group], sel.Level
		if cardKey ~= key then
			cardKey = key
			aim(tile, NODES["tile_" .. w.Def.Art], false)
			if icon then
				icon:Destroy()
			end
			icon = UITheme.icon(tileRow, w.Ladder.Icon, { Name = "Icon", Size = UDim2.fromScale(0.68, 0.68), Position = UDim2.fromScale(0.5, 0.46), ZIndex = 5 })
			nameText.Text = string.upper(w.Ladder.Name)
			style(nameText, "Name")
			local gl = groupTag:FindFirstChild("Label")
			if gl then
				gl.Text = if compact then g.Name else g.Name .. " UPGRADE"
			end
			paintTag(groupTag, nil, w.Tone.Pair[2])
			statBox.BackgroundColor3 = w.Tone.Deep
			if doesText then
				doesText.Text = w.Def.Does
			end
		end
		local l = w.Ladder
		local n = owned(key, lv)
		-- v3b: the level row is the upgrade's progress (levels owned), whichever node is on the card
		levelText.Text = string.format("%d / %d", math.min(n, w.Max), w.Max)
		meter.Set(math.min(n, w.Max) / w.Max)
		changeText.Text = (if lvl <= n then "" else valueText(key, l.Values[lvl]) .. "  >  ") .. valueText(key, l.Values[lvl + 1]) -- an owned level: only what it gives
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

	-- v6: the wings behind the tree and the heart's count stand for every level bought; a buy counts from the moment its light is
	-- in the heart (play, in the upgrade's colour), anything else changes them in place
	local function wingsTo(play, color)
		local lit, all = 0, allLevels(TW)
		for _, t in TW do
			local w = twig[t.Key]
			lit += w.Show - w.Fly
		end
		hubText.Text = lit .. "/" .. all
		if ret and ret.Grown then -- back from the big film the wings are already those after the buy
			lit += 1
		end
		if wingsQA or wingsAt == lit then
			return
		end
		wingsAt = lit
		if play then
			rig.To(lit / all, color)
		else
			rig.Set(lit / all)
		end
		tree:SetAttribute("Wings", rig.About()) -- Studio QA reads it
	end

	local paintTip, sendMore -- forward
	local function refresh()
		if not alive then
			return
		end
		local lv, cash = lvNow(), Kit.Num("Stardust", 0)
		for _, t in TW do
			paintLadder(twig[t.Key], lv, cash)
		end
		wingsTo(false)
		if sel then
			if sel.Follow then -- the card stays on the upgrade's true next level
				sel.Level = math.min(owned(sel.Key, lv) + 1, twig[sel.Key].Max)
			end
			placeRing()
		end
		paintCard(lv, cash)
		money.Set(cash)
		paintTip()
		sendMore()
	end

	-- lvl nil = the upgrade's next level (its top once maxed)
	select = function(key, lvl)
		local w = twig[key]
		if not w then
			return
		end
		local nxt = math.min(owned(key, lvNow()) + 1, w.Max)
		lvl = math.clamp(math.floor(tonumber(lvl) or nxt), 1, w.Max)
		sel = { Key = key, Level = lvl, Follow = lvl == nxt }
		placeRing()
		paintCard(lvNow(), Kit.Num("Stardust", 0))
	end

	------------------------------------------------------------------------------------------------------ motion
	local playBuy, tapAt -- forward
	local run = nil -- the clicks on one spot: { Key, Lvl (what the first one was on), F (where, viewport px; nil = a gamepad), At, N, Paid (the first one has bought) }
	local pressAt = nil -- where the last press on the tree was (viewport px)
	do
		local DOUBLE, ON = 0.5, 1 -- the most seconds between a click and the next that belongs to it; between two while they buy
		-- a light over a spot of the tree that goes out again (Reduced Motion keeps it: nothing moves)
		local function flash(p, units, color)
			local light = bleed(UITheme.glow(canvas, at(p), sz(units), color, 0.95, Z.Fx))
			if light then
				TweenService:Create(light, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { ImageTransparency = 1 }):Play()
				task.delay(0.4, function()
					light:Destroy()
				end)
			end
		end
		-- C3: a buy's light runs from its level down its bough into the heart, faster and faster
		local function travel(w, level)
			local P, D, from = w.Path.P, w.Path.D, w.L[level].I
			local secs = 0.3 + 0.001 * from
			local orb = bleed(UITheme.glow(canvas, at(P[from]), sz(2.8), w.Tone.Pair[1], 0.95, Z.Fx))
			local core = part(orb or canvas, "Core", "light", 3.8, 2) -- its white middle
			local tail = part(canvas, "Tail", "light", 1, Z.Fx)
			tail.Size, tail.ImageColor3 = sz(4.2, 0.9), w.Tone.Pair[1]
			core.Visible = orb ~= nil
			local t0 = os.clock()
			while alive do
				local k = math.min((os.clock() - t0) / secs, 1)
				local i = math.clamp(math.floor(from + (1 - from) * k ^ 1.5 + 0.5), 1, #P)
				if orb then
					orb.Position = at(P[i])
				end
				local d = D[i]
				tail.Position, tail.Rotation = at(P[i] + d * 1.5), math.deg(math.atan2(d.Y, d.X))
				if k >= 1 then
					break
				end
				RunService.RenderStepped:Wait()
			end
			tail:Destroy()
			if orb then
				orb:Destroy()
			end
		end

		-- C2: what the level gives counts up over it from the last value to the new one, stands and rises away
		local function countUp(w, level)
			local key, p = w.Def.Key, w.L[level].P - Vector2.new(0, w.L[level].S / 2 + 0.3)
			local from, to = w.Ladder.Values[level], w.Ladder.Values[level + 1]
			if w.Count then -- (the last buy's, in a quick run)
				w.Count:Destroy()
			end
			local lab = style(UITheme.label(canvas, { Name = "CountUp", Text = valueText(key, from), Size = sz(3.6, 1.15), Position = at(p), ZIndex = Z.Count, Stroke = 0.14, Glow = true }), "Gold")
			w.Count = lab
			UITheme.animate(lab, 0.5, function(k)
				lab.Text = valueText(key, from + (to - from) * ease(k))
				lab.Position = at(p - Vector2.new(0, 0.8 * ease(k)))
			end)
			task.delay(0.52, function()
				if alive and lab.Parent then
					once("CoinGain", 0.3, { Volume = 0.35 })
				end
			end)
			task.delay(0.8, function()
				if lab.Parent then
					TweenService:Create(lab, TweenInfo.new(0.25), { Position = at(p - Vector2.new(0, 1.3)), TextTransparency = 1 }):Play()
					TweenService:Create(lab:FindFirstChildOfClass("UIStroke"), TweenInfo.new(0.25), { Transparency = 1 }):Play()
					task.delay(0.27, function()
						lab:Destroy()
					end)
				end
			end)
		end

		-- C2: the bought level blooms (a pop, a ring, rays, feathers, a small shake); in a quick run of buys only the pop and the ring
		local bloomed = -100
		local function bloom(w, level)
			local nd = w.L[level]
			local quick = os.clock() - bloomed < 0.45
			bloomed = os.clock()
			UITheme.pop(w.Nodes[level].Holder, 0.6, 0.4)
			once("RingChime", 0.12, { Volume = 0.5 })
			local ringImage = UITheme.image("vfx_ring")
			if ringImage then
				local ring = Instance.new("ImageLabel")
				ring.Name = "Bloom"
				ring:SetAttribute("Bleed", true)
				ring.AnchorPoint = Vector2.new(0.5, 0.5)
				ring.BackgroundTransparency = 1
				ring.Image = ringImage
				ring.ImageColor3 = w.Tone.Pair[2]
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
			if quick then
				return
			end
			burstRays(nd.P, nd.S * 5, 1.1)
			-- the feathers size themselves to their layer: a 16-unit square round the node keeps them as big as on v2's tree;
			-- they puff out from behind the level
			local fl = UITheme.frame(canvas, { Name = "Feathers", Transparency = 1, Size = sz(16), Position = at(nd.P), ZIndex = Z.Halo })
			Kit.feathers(fl, UDim2.fromScale(0.5, 0.5), w.Tone.Pair[1]:Lerp(w.Tone.Pair[2], 0.5), 7, Z.Fx)
			task.delay(1.8, function()
				fl:Destroy()
			end)
			shake(tree, treeAt, 0.003, 0.25)
		end

		-- D1: the last level crowns the upgrade: a gold star node, a burst of rays and "<NAME> MAXED!"
		local function crownTwig(w)
			local p = w.L[w.Max].P
			sfx("Fanfare", { Volume = 0.5 })
			burstRays(p, U.Big * 6, 1.6)
			local text = string.upper(w.Ladder.Name) .. " MAXED!"
			local h = 1
			local lw = math.min(CW * 0.5, h * 0.62 * #text)
			-- over the node, inside the tree (a last level sits at a bough's tip)
			local x, y = math.clamp(p.X, Bx[1] + lw / 2 + 0.4, Bx[3] - lw / 2 - 0.4), math.max(p.Y - U.Big, Bx[2] + h)
			local slam = Kit.text(canvas, { Name = "Maxed", Text = text, Rect = { (x - Bx[1]) / CW, (y - Bx[2]) / CH, lw / CW, h / CH }, ZIndex = Z.Slam, Stroke = 0.14 })
			slam.Rotation = -6
			style(slam, "Gold")
			local there = slam.Position
			slam.Position = there + UDim2.fromScale(0, 2 / CH)
			TweenService:Create(slam, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = there }):Play()
			task.delay(1.7, function()
				slam:Destroy()
			end)
		end

		-- the wings are about to change their look here and the view is zoomed in: once the clicks are over it pulls out for that, then
		-- goes back to where the upgrade stands, unless the player has taken the view by then
		local function pullOut()
			local z, t0 = view.Z, os.clock()
			while alive and run and os.clock() - run.At <= ON do
				task.wait(0.05)
			end
			if not alive or os.clock() - t0 > 1.6 then
				return
			end
			local n, g = picks, grabs
			fitAll(0.45)
			task.delay(2.6, function()
				if alive and picks == n and grabs == g and sel then
					glideTo(twig[sel.Key].L[sel.Level].P, z, 0.5)
				end
			end)
		end

		-- one buy: in one frame the level fills and blooms and the next one takes over its price; its bough lights up to it and a light
		-- runs down into the heart, which beats and hands it to the wings. Nothing waits for that, so the next click buys at once
		playBuy = function(key, level, fromFilm)
			local w = twig[key]
			local nd = w.L[level]
			w.Hold = nil
			once("Purchase", 0.3)
			if calm() then
				if ret then
					ret.Grown = nil
				end
				refresh()
				flash(nd.P, nd.S * 2.6, C.White)
				return
			end
			w.Fly += 1
			w.Goal = nd.I
			refresh()
			bloom(w, level)
			countUp(w, level)
			UITheme.pop(w.Head.Chip, 0.5, 0.3)
			if level < w.Max then -- the next one is up, with its price
				task.delay(0.22, function()
					if alive then
						once("RevealPop", 0.3, { Volume = 0.3 })
					end
				end)
			end
			task.spawn(function()
				local shown = fromFilm and ret and ret.Grown -- (the big film has shown the heart and the wings)
				if not fromFilm then -- (back from its film the light is already in the heart)
					once("DiveWhoosh", 0.35, { Volume = 0.3, Pitch = 1.35 })
					travel(w, level)
				end
				if not alive then
					return
				end
				w.Fly -= 1
				local color = w.Tone.Pair[1]:Lerp(w.Tone.Pair[2], 0.35)
				UITheme.pop(hubF, 0.8, 0.4)
				if shown then
					ret.Grown = nil
				else
					if hubLight then
						hubLight.ImageColor3, hubLight.ImageTransparency = color, 0
						TweenService:Create(hubLight, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { ImageTransparency = 1 }):Play()
					end
					once("Heartbeat", 0.35, { Volume = 0.6 })
				end
				if not shown and wingsAt and view.Z >= zFit() * 1.15 and Wings.LookAt((wingsAt + 1) / allLevels(TW)) ~= Wings.LookAt(wingsAt / allLevels(TW)) then
					task.spawn(pullOut)
				end
				wingsTo(true, color)
				if level >= w.Max then
					crownTwig(w)
				end
			end)
		end

		-- a buy that deserves it gets a film: the first level of a whole group and the one that brings the wings their next look. The
		-- window goes aside, closes, and opens again after it with Return (a new Build). false: this window plays the buy itself
		local leaving = false
		local function film(key, level)
			local first, after, all = level == 1, 0, allLevels(TW) -- first: of its whole group; after: the levels owned with this one
			for _, t in TW do
				local n = owned(t.Key, lvNow())
				after += n
				if t.Group == twig[key].Def.Group and t.Key ~= key and n > 0 then
					first = false
				end
			end
			local from, to = (after - 1) / all, after / all
			if not first and Wings.LookAt(to) <= Wings.LookAt(from) then
				return false
			end
			local big = if free() then sets() else nil
			leaving = true
			if big and big.Buy({ Key = key, Level = level, From = from, To = to, Done = function(how) -- (it closes the window itself)
				if how == "drop" then -- it could not start after all: the window is still here
					leaving = false
					if alive then
						playBuy(key, level)
					end
				elseif how ~= "abort" or free() then -- (free: it broke off by itself, so the window comes back all the same)
					api.Open("SkyTree", { Key = key, Return = { Key = key, Level = level, Grown = true } })
				end
			end }) then
				quietUntil = os.clock() + 6
				return true
			end
			local o = { Kind = "Buy", Key = key, Look = math.min(Wings.LookAt(from) + 1, #Wings.LOOKS) }
			leaving = stage(o) ~= nil
			if not leaving then
				return false
			end
			quietUntil = os.clock() + 6
			do -- where the heart will stand: the whole tree in the full viewport (the phone's drawer shut)
				local z = math.min(1, fullW / (CW * u), Vh / (CH * u))
				heartAt = (tree.AbsolutePosition + GuiService:GetGuiInset() + Vector2.new(fullW, Vh) / 2 - mid * (u * z)) / workspace.CurrentCamera.ViewportSize
			end
			sfx("DiveWhoosh", { Volume = 0.25, Pitch = 1.6 })
			local win = body:FindFirstAncestor("Window")
			local at = win and win.Position
			if win and not calm() then
				TweenService:Create(win, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = at + UDim2.fromScale(0.8, 0) }):Play()
			end
			task.delay(0.16, function()
				if not alive then
					return
				end
				if play(o, function()
					api.Open("SkyTree", { Key = key, Return = { Key = key, Level = level } })
				end) then
					require(script.Parent:WaitForChild("ScreenManager")).Close(true)
				else -- no room for it after all
					leaving = false
					if win then
						TweenService:Create(win, TweenInfo.new(0.28, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = at }):Play()
					end
					playBuy(key, level)
				end
			end)
			return true
		end

		------------------------------------------------------------------------------------------------------ buying
		-- Owner, 2026-12-22: "Make buying in the skill tree much easier, something like double clicking should make it work". A click
		-- picks a level; a second one on the same spot buys the upgrade's next level, and every further one the next. A click on the
		-- next level while it is already picked buys it at once. Nothing on the tree moves under the cursor until the clicks are over
		local asked = {} -- key -> a buy on its way to the server: { Key, N, Lvl (the clicked level), More (clicks that wait for it), Yes }
		local askedN = 0

		-- no: the clicked level, the next one with its price, and the button shake, and a red light says it without motion
		local function refuse(w, lvl)
			local key, n = w.Def.Key, w.Show + 1
			for i in { [lvl or n] = true, [n] = true } do
				local node = w.Nodes[i]
				if node then
					shake(node.Body, node.Rest, 0.14, 0.3)
					flash(w.L[i].P, node.Size * 1.8, rgb(255, 36, 84))
				end
			end
			if not lvl then
				shake(w.Head.Holder, at(LAY.Tiles[key]), 0.12 / CW, 0.3)
			end
			if w.At then
				shake(w.Price, at(w.L[w.At].Pill), 0.16 / CW, 0.3)
			end
			if sel and sel.Key == key then
				shake(btnHolder, btnAt, 0.02, 0.3)
			end
		end
		-- yes: the same frame as the click. What was bought shows as soon as the server has said so
		local function tell(w, lvl)
			local n = math.min(w.Show + 1, w.Max)
			if not lvl then
				UITheme.pop(w.Head.Holder, 0.9, 0.2)
			elseif lvl ~= n then
				UITheme.pop(w.Nodes[lvl].Holder, 0.84, 0.2)
			end
			UITheme.pop(w.Nodes[n].Holder, 0.8, 0.22)
			UITheme.pop(w.Price, 0.88, 0.22)
			flash(w.L[n].P, w.Nodes[n].Size * 1.8, C.White)
			if sel and sel.Key == w.Def.Key then
				UITheme.pop(btnHolder, 0.86, 0.3)
			end
			once("UIClick", 0.05, { Pitch = 1.15 })
		end
		-- lvl: the level that was clicked, nil = the medallion
		local function buyNext(key, lvl)
			local w, press = twig[key], asked[key]
			if leaving or testLv then -- (a test tree's ladders are made up)
				return
			end
			if press then -- one at a time: this one goes out once the last one is answered and paid
				press.More = math.min(press.More + 1, 9)
				tell(w, lvl)
				return
			end
			local lv = lvNow()
			local cost = w.Ladder.Costs[owned(key, lv) + 1]
			if not cost or (key == "Space" and penFull(lv)) or Kit.Num("Stardust", 0) < cost then
				once("UIError", 0.25)
				refuse(w, lvl)
				return
			end
			tell(w, lvl)
			quietUntil = os.clock() + 6 -- HUDController: no toast or screen flash for this buy
			askedN += 1
			press = { Key = key, N = askedN, Lvl = lvl, More = 0 }
			asked[key] = press
			task.delay(5, function() -- no answer: the next click asks again
				if asked[key] == press then
					asked[key] = nil
				end
			end)
			Kit.HubAction("BuyLevel", { Key = key })
		end
		sendMore = function() -- (refresh) the clicks that waited, once the level and the money after the last buy are here
			for _, t in TW do
				local press = asked[t.Key]
				if press and press.Yes and known[t.Key] == nil then
					asked[t.Key] = nil
					if press.More > 0 then
						buyNext(t.Key, press.Lvl)
						if asked[t.Key] then
							asked[t.Key].More = press.More - 1
						end
					end
				end
			end
		end
		-- the card's button buys the level on it, when that is the upgrade's next one (it is off otherwise). clicked: a double click on
		-- it is one buy too, and every further click one more
		local last, n = -100, 0
		buy = function(clicked)
			n = if clicked and os.clock() - last <= DOUBLE then n + 1 else 1
			last = os.clock()
			if n ~= 2 and sel and sel.Level == owned(sel.Key, lvNow()) + 1 then
				buyNext(sel.Key, sel.Level)
			end
		end

		local NEAR = if d.Touch then 30 else 24 -- two clicks no further apart (px) are on one spot
		local function runs(f, key, lvl) -- whether a click there goes on with the run
			return run ~= nil and os.clock() - run.At <= (if run.N > 1 or run.Paid then ON else DOUBLE) and (if f and run.F then (f - run.F).Magnitude <= NEAR else run.Key == key and run.Lvl == lvl)
		end
		-- once the clicks are over: the phone's card, and the view goes to the picked level if that is out of sight
		local function follow()
			local n, g = picks, grabs
			local function still()
				return alive and picks == n and grabs == g and not leaving
			end
			local function go()
				if still() then
					local nd = twig[sel.Key].L[sel.Level]
					keepInView(nd.P, nd.Pill)
				end
			end
			task.delay(if run and (run.N > 1 or run.Paid) then ON else DOUBLE, function()
				if still() and drawer and not drawerOpen then
					showCard(true)
					task.delay(0.24, go) -- (the picked level may now lie under it)
				else
					go()
				end
			end)
		end
		-- the phone's card may slide in between two taps: the tapped spot stays clear of it and the view stays where it is
		local function room(f)
			local wide = Vw
			Vw = fullW - drawerW - 4
			local x0, x1 = range(view.Z)
			local ok = f.X < Vw - 20 and view.X >= x0 and view.X <= x1
			Vw = wide
			return ok
		end
		click = function(key, lvl, pad)
			if not tapOk() then
				return
			end
			picks += 1
			local f = if pad then nil else pressAt
			if runs(f, key, lvl) then
				run.At, run.N = os.clock(), run.N + 1
				if run.N > 2 or not run.Paid then -- (a double click whose first click has bought: that was it)
					if sel.Key ~= run.Key or not sel.Follow then
						select(run.Key)
					end
					buyNext(run.Key, run.Lvl)
				end
			else
				local nxt = owned(key, lvNow()) + 1
				run = { Key = key, Lvl = lvl, F = f, At = os.clock(), N = 1, Paid = introDone and lvl == nxt and sel.Key == key and sel.Level == nxt and (not drawer or drawerOpen) }
				if run.Paid then
					sel.Follow = true
					buyNext(key, lvl)
				else
					select(key, lvl)
					UITheme.pop(twig[key].Nodes[sel.Level].Holder, 0.8, 0.25)
					card.Sheen()
					once("UIClick", 0.05)
					if drawer and not drawerOpen and f and room(f) then
						showCard(true)
					end
				end
			end
			follow()
		end

		-- a tap that no level, medallion or price took (f: viewport px, n0: the picks there were when it began; a button's own event
		-- may come before this or after it): on touch where the nodes are under a 44 px tap it zooms in toward its spot; else it puts
		-- the phone's card drawer away
		tapAt = function(f, n0)
			n0 = n0 or picks
			task.delay(0.1, function()
				if not alive or picks ~= n0 then
					return
				end
				if runs(f) then -- one more click on a spot where the price or the level has moved on
					click(run.Key, run.Lvl)
				elseif d.Touch and view.Z < zPick - 0.01 then
					zoomTo(f, zPick)
				else
					local w = priceAt(fromView(f)) -- a price whose own tap area had no room beside its neighbours (fitNext)
					if w then
						click(w.Def.Key, w.At)
					elseif drawerOpen then
						showCard(false)
					end
				end
			end)
		end

		local st = Kit.State()
		if st and st.Signals and st.Signals.HubActionResult then
			bag.add(st.Signals.HubActionResult:Connect(function(action, ok, info)
				if action ~= "BuyLevel" or not alive then
					return
				end
				local press = nil
				if ok then
					press = type(info) == "table" and asked[info.Key] or nil
				else -- a refusal does not name its upgrade: answers come in the order of the presses
					for _, p in asked do
						if not p.Yes and (press == nil or p.N < press.N) then
							press = p
						end
					end
				end
				if not press then
					return -- a buy made elsewhere: the watch repaints it
				end
				local key = press.Key
				if ok then
					local level = tonumber(info.Level) or 0
					press.Yes = true
					known[key] = math.max(known[key] or 0, level)
					twig[key].Hold = level - 1
					if leaving or not film(key, level) then
						playBuy(key, level)
						follow()
					end
				else
					asked[key] = nil
					refresh()
					refuse(twig[key], press.Lvl) -- (AudioController has played its sound)
				end
			end))
		end
	end
	Kit.watch(bag, { "Levels" }, { "Stardust", "MaxPedestals" }, refresh)

	------------------------------------------------------------------------------------------------ what the zoom shows
	-- v4: zoomed out the small words go (prices, values, plates, level counts and the heart's count: under about 27
	-- px a unit they are too small to read) and each upgrade's name stands big beside its bough, so the tree still reads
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
		local f = tag(names, { Name = "Name" .. t.Key, Color = TONES[t.Art].Pair[2], Text = t.Label, ZIndex = names.ZIndex + 1, TextStroke = 0.12 })
		table.insert(nameTags, { F = f, P = LAY.Names[t.Key].P, A = LAY.Names[t.Key].A, Len = #t.Label })
	end
	local function placeNames() -- each name at its spot of the layout, on the spot's side A of it, the same size at any zoom
		local h = math.clamp(Vh * 0.07, 20, 36)
		local r = {}
		for i, nt in nameTags do
			local v, w = toView(nt.P), (nt.Len * 0.56 + 1) * h
			r[i] = { X = v.X + nt.A.X * w / 2, Y = v.Y + nt.A.Y * h / 2, W = w }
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
			if w.Head.Holder.Visible then -- (the opening pops the plates with their medallions)
				w.Plate.Visible = on
			end
			w.Head.Chip.Visible = on
			for lvl in w.Nodes do
				paintWords(w, lvl)
			end
		end
		hubText.Visible = on
		names.Visible = not on and introDone
		refresh() -- the prices
	end
	-- on touch a tap area is never under 44 px: zoomed in it keeps that size round a small node; zoomed out under zPick
	-- the areas that would be smaller go, and a tap there zooms in toward its spot (tapAt below)
	local hitZ = nil
	local function sizeHits()
		hitZ = view.Z
		local near = view.Z >= zPick - 1e-3
		for _, h in hits do
			h.R = (if near then math.max(h.S, TAP / (u * view.Z)) else h.S) / 2
			h.B.Visible = near or h.S * u * view.Z >= TAP
			h.B.Position, h.B.Size = at(h.P), sz(h.R * 2)
		end
		for _, t in TW do
			fitNext(twig[t.Key], twig[t.Key].Price.Visible)
		end
	end

	------------------------------------------------------------------------------------------------ hover (a mouse)
	-- v4: the node under the mouse lifts off a soft shadow, a small card beside it shows its name and level, its price
	-- (or OWNED) and its value now > after, and the path from the heart to it lights up gold: its bough and its
	-- medallion. A click still puts it on the 3D card; touch has no hover (a tap selects).
	local shadow = bleed(UITheme.glow(canvas, at(HEART), sz(1), rgb(8, 22, 96), 0.8, Z.Plate))
	if shadow then
		shadow.Visible = false
	end
	local tipLayer = UITheme.frame(tree, { Name = "Hover", Transparency = 1, ZIndex = zt + 3 })
	local tip = Kit.slab(tipLayer, { Name = "Tip", Corner = 0.14, ZIndex = tipLayer.ZIndex + 1 })
	tip.Visible = false
	duskSky(tip, 0.14, math.min(250, Vw * 0.45), math.min(104, Vh * 0.34), 2, { { 0.9, 0.3, 0.34, 40 } })
	local tipName = style(Kit.text(tip, { Name = "TipName", Text = "", Rect = { 0.5, 0.22, 0.9, 0.28 }, Stroke = 0.12 }), "Name")
	local tipCost = style(Kit.text(tip, { Name = "TipCost", Text = "", Rect = { 0.5, 0.5, 0.9, 0.24 }, Stroke = 0.12 }), "Cash")
	local tipValue = style(Kit.text(tip, { Name = "TipValue", Text = "", Rect = { 0.5, 0.77, 0.9, 0.24 }, Stroke = 0.12 }), "Gold")
	-- beside the node, inside the viewport, and clear of what a click there buys: the upgrade's next level and its price, the level
	-- bought last and what counts up over it (it lay over them, 2026-12-23). It keeps its side for as long as that is clear
	local function placeTip()
		local w, px = hov.W, u * view.Z
		local v, r = toView(w.L[hov.L].P), w.L[hov.L].S * U.NextSmall * px * 0.62 + 12
		local tw, th = math.min(250, Vw * 0.45), math.min(104, Vh * 0.34)
		local x0, y0 = tw / 2 + 8, th / 2 + 8
		local clear = {} -- { its middle (px), half its width, half its height, how much it counts }
		local function keep(lvl, count, much)
			local nd = w.L[lvl]
			local function add(p, bw, bh)
				table.insert(clear, { toView(p), bw * px / 2 + 6, bh * px / 2 + 6, much })
			end
			if nd and lvl ~= hov.L then
				add(nd.P, w.Nodes[lvl].Size, w.Nodes[lvl].Size)
			end
			if nd and (much < 1 or (lvl == w.At and w.Price.Visible)) then
				add(nd.Pill, U.PillW, U.PillH)
			end
			if nd and count then
				add(nd.P - Vector2.new(0, nd.S / 2 + 0.8), 3.6, 2.2)
			end
		end
		keep(w.Show, true, 1)
		keep(w.Show + 1, false, 1)
		if hov.L == w.Show + 1 then -- a click buys this one: also as it will be then, so that the card need not move
			keep(hov.L, true, 0.1)
			keep(hov.L + 1, false, 0.1)
		end
		local x, y, least, side = 0, 0, math.huge, nil
		local function try(q, far)
			local qx, qy = v.X + q[1] * (r + far + tw / 2), v.Y + q[2] * (r + far + th / 2)
			if q[2] == 0 then
				qy = math.clamp(qy, y0, math.max(y0, Vh - y0))
			end
			local bad = if qx < x0 or qx > Vw - x0 or qy < y0 or qy > Vh - y0 then 5 else 0
			for _, c in clear do
				if math.abs(qx - c[1].X) < tw / 2 + c[2] and math.abs(qy - c[1].Y) < th / 2 + c[3] then
					bad += c[4]
				end
			end
			if bad < least then
				x, y, least, side = qx, qy, bad, q
			end
		end
		for _, far in { 0, 24, 48, 90 } do
			for _, q in { hov.Side or { 1, 0 }, { 1, 0 }, { -1, 0 }, { 1, -1 }, { -1, -1 }, { 1, 1 }, { -1, 1 }, { 0, 1 }, { 0, -1 } } do
				if least > 0 then
					try(q, far)
				end
			end
		end
		hov.Side = side
		tip.Size = UDim2.fromScale(tw / Vw, th / Vh)
		tip.Position = UDim2.fromScale(math.clamp(x, x0, math.max(x0, Vw - x0)) / Vw, math.clamp(y, y0, math.max(y0, Vh - y0)) / Vh)
	end
	paintTip = function() -- its words, and what they say after a buy
		if not hov then
			return
		end
		local w, lvl = hov.W, hov.L
		local cost, have = w.Ladder.Costs[lvl], owned(w.Def.Key, lvNow())
		tipName.Text = string.upper(w.Ladder.Name) .. "  LV " .. lvl
		tipCost.Text = if lvl <= have then "OWNED" else cashText(cost)
		style(tipCost, if lvl <= have then "Cyan" elseif Kit.Num("Stardust", 0) >= cost then "Cash" else "Odds")
		tipValue.Text = valueText(w.Def.Key, w.Ladder.Values[lvl]) .. "  >  " .. valueText(w.Def.Key, w.Ladder.Values[lvl + 1])
		placeTip()
	end
	local function setHover(w, lvl)
		if (hov and hov.W == w and hov.L == lvl) or (hov == nil and w == nil) then
			return
		end
		local function lift(o, y) -- up off its place, or back down
			local node = o.W.Nodes[o.L]
			UITheme.animate(node.Body, 0, function() end) -- (a shake would put it back where it was)
			node.Rest = UDim2.fromScale(0.5, y)
			node.Body.Position = node.Rest
			node.Holder.ZIndex = if y < 0.5 then Z.Fx elseif node.State == "next" then Z.Next else Z.Node -- up: over its neighbours as it grows
			sizeNode(o.W, o.L, 0.16)
		end
		local was = hov
		hov = if w and lvl then { W = w, L = lvl, Side = was and was.Side } else nil
		if was then
			lift(was, 0.5)
			was.W.Gold = nil
			paintBough(was.W)
		end
		tip.Visible = hov ~= nil
		for _, g in { shadow or false, headGlow or false } do
			if g then
				g.Visible = hov ~= nil
			end
		end
		if hov then
			local nd, s = w.L[lvl], w.Nodes[lvl].Size
			lift(hov, 0.44)
			if shadow then
				shadow.Position, shadow.Size = at(nd.P + Vector2.new(0, s * 0.2)), sz(s * 1.9)
			end
			if headGlow then
				headGlow.Position, headGlow.ImageColor3 = at(LAY.Tiles[w.Def.Key]), w.Tone.Pair[1]
			end
			w.Gold = nd.I
			paintBough(w)
			paintTip()
		end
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
				if dd <= w.Nodes[lvl].Size / 2 + 0.06 and dd < bd then
					bw, bl, bd = w, lvl, dd
				end
			end
		end
		if not bw then
			bw = priceAt(t)
			bl = bw and bw.At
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
			UITheme.corner(UITheme.frame(holder, { Name = "Back", Color = ink, ZIndex = holder.ZIndex, Visible = false }), 0.26) -- under it while it is off and see-through: the window's edge cut it in two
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
				b.Parent.Back.Visible = on
				for _, g in b:GetChildren() do
					if g:IsA("Frame") and (string.match(g.Name, "^Glyph") or string.match(g.Name, "^Ink")) then
						g.BackgroundTransparency = if on then 0.5 else 0
					end
				end
			end
		end
	end

	onView = function()
		skyLean()
		local ppu = u * view.Z
		local want = if detail then ppu >= 26 else ppu >= 28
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
		touched = true
		grabs += 1
		pressAt = toLocal(p)
		if t == Enum.UserInputType.Touch then
			fingers[input] = p
		end
		if not drag then
			local x0, x1, y0, y1 = range(view.Z)
			drag = { Input = input, Mouse = t == Enum.UserInputType.MouseButton1, Start = p, Last = p, V = Vector2.zero, T = os.clock(), Picks = picks,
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
				touched = true
				grabs += 1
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
				moved, pinched = true, true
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
		if pinched then
			tapQuietUntil = os.clock() + 0.15
			pinched = next(fingers) ~= nil
		end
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
				tapAt(toLocal(Vector2.new(input.Position.X, input.Position.Y)), was.Picks)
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
	-- v6: a light runs along every owned stretch from the heart to its last level, then waits a little
	local clock, showing = 0, false
	local function sparks()
		for i, t in TW do
			local w = twig[t.Key]
			local len = w.On - 4
			local x = ((clock + i * 0.9) % (len / 70 + 2.2)) * 70 -- points of the curve (seven units a second)
			local on = len > 8 and x < len and w.Grown == nil
			w.Spark.Visible = on
			if on then
				local j = math.floor(x) + 1
				local d = w.Path.D[j]
				w.Spark.Position, w.Spark.Rotation = at(w.Path.P[j]:Lerp(w.Path.P[j + 1], x % 1)), math.deg(math.atan2(d.Y, d.X))
				w.Spark.ImageTransparency = 1 - 0.95 * math.clamp(math.min(x, len - x) / 8, 0, 1)
			end
		end
	end
	local function rise() -- every level that can be bought rises and falls with its price, one after the other; the ring round one goes with it
		local ring = 0
		for i, t in TW do
			local w = twig[t.Key]
			if w.Rises then
				w.RisesAt = w.RisesAt or clock + 0.3 * i
				local y = 0.1 * (1 - math.cos(math.max(clock - w.RisesAt, 0) * 2.8))
				w.Nodes[w.Rises].Holder.Position = at(w.L[w.Rises].P - Vector2.new(0, y))
				w.Price.AnchorPoint = Vector2.new(0.5, 0.5 + y / U.PillH) -- its price too, by the anchor: Position belongs to the glide and the shake
				ring = if sel and sel.Key == t.Key and sel.Level == w.Rises then y else ring
			end
		end
		ringF.Position = UDim2.fromScale(0.5, 0.5 - ring / CH)
	end
	local function lightUp(dt) -- a bought stretch of a bough lights up from where the light ended
		for _, t in TW do
			local w = twig[t.Key]
			if w.Goal then
				w.On = math.min(w.On + math.max((w.Goal - w.On) * (1 - math.exp(-16 * dt)), 90 * dt), w.Goal)
				if w.On >= w.Goal then
					w.Goal = nil
				end
				paintBough(w)
			end
		end
	end
	bag.add(RunService.RenderStepped:Connect(function(dt)
		if not alive then
			return
		end
		step(dt)
		rig.Step(dt)
		lightUp(dt)
		money.Fit(dt)
		if not calm() then
			clock += dt
			sparks()
			rise()
		end
		if showing ~= rig.Busy() then -- Studio QA reads the look on show
			showing = not showing
			tree:SetAttribute("Wings", rig.About())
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
				run = nil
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
		-- v6: "<levels>": the wings as they are at that many levels bought (anything else: the player's own again)
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeWings"):Connect(function()
			wingsQA, wingsAt = tonumber(lp:GetAttribute("QASkyTreeWings")), nil
			if wingsQA then
				rig.Set(math.clamp(wingsQA / allLevels(TW), 0, 1))
			else
				refresh()
			end
			tree:SetAttribute("Wings", rig.About())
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
	-- where a view that cannot show the whole tree goes: the next levels if they all fit, else the selected one
	local function openingSpot()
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
		-- the selected level and its price bubble stay clear of the viewport's edges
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
	if ret then -- back from its film: the tree shows the level before that buy until its bloom, and the other levels wait
		twig[ret.Key].Hold = tonumber(ret.Level) - 1
		for key, w in twig do
			for lvl, node in w.Nodes do
				node.Wait = key ~= ret.Key or lvl ~= tonumber(ret.Level)
			end
		end
	end
	refresh()
	select(if twig[args.Key] then args.Key else cheapest(lvNow(), Kit.Num("Stardust", 0)))
	-- v5: a screen that shows the whole tree with its words readable (a PC) opens on it; a phone does while the wings unfold
	-- and the boughs grow, then glides in to the next levels
	local whole = zFit() * u >= 28
	if whole or ret or not introDone then
		fitAll()
	else
		focus(openingSpot())
	end

	if ret then
		-- the light the hero caught is here, in the heart: the buy goes on from it (after the big film the wings have it already).
		-- A phone sees that on the whole tree, then its drawer comes back and the view goes in to the upgrade
		if hubLight and not ret.Grown then
			hubLight.ImageColor3, hubLight.ImageTransparency = twig[ret.Key].Tone.Pair[2], 0
		end
		-- all its words at once held the window's first picture for 0.2 s (2026-12-22): what is not the bought level comes in
		-- over the next frames, the medallions, the levels from the heart outwards, then the card
		local late, top = {}, 0
		for _, w in twig do
			for _, g in { w.Head.Holder, w.Plate } do
				if g.Visible then
					g.Visible = false
					table.insert(late, g)
				end
			end
			top = math.max(top, w.Max)
		end
		for lvl = 1, top do
			for _, w in twig do
				if w.Nodes[lvl] and w.Nodes[lvl].Wait then
					table.insert(late, w.Nodes[lvl])
				end
			end
		end
		selRing.Visible, card.Holder.Visible = false, false
		task.spawn(function()
			for i, g in late do
				if i % 5 == 1 then
					refresh()
					RunService.RenderStepped:Wait()
				end
				if typeof(g) == "Instance" then
					g.Visible = true
				else
					g.Wait = nil
				end
			end
			refresh()
			if alive then
				selRing.Visible = true
				turnIn(card)
			end
		end)
		task.delay(0.15, function()
			if not alive then
				return
			end
			local evolves = not ret.Grown and Wings.LookAt((wingsAt + 1) / allLevels(TW)) > Wings.LookAt(wingsAt / allLevels(TW))
			playBuy(ret.Key, tonumber(ret.Level), true)
			if not whole then
				task.wait(if calm() then 0 elseif evolves then 3.1 else 1.4)
				if alive and grabs == 0 then
					showCard(true, true)
					glideTo(twig[sel.Key].L[sel.Level].P, 1, 0.5)
				end
			end
		end)
	elseif not introDone then
		-- Part B: only the heart hangs there: the wings folded up behind it, no boughs yet
		selRing.Visible = false
		for _, t in TW do
			local w = twig[t.Key]
			w.Head.Holder.Visible = false
			w.Plate.Visible = false
			w.Reveal, w.Grown = 0, 0
		end
		refresh()
		rig.Fold()
		card.Holder.Visible = false
		local function wake(w) -- a bough grows out of the heart; its medallion and then its levels pop as it reaches them
			task.spawn(function()
				local P, t0, lvl, headOn = w.Path.P, os.clock(), 0, false
				local secs = 0.35 + 0.0032 * #P
				while alive do
					local k = math.min((os.clock() - t0) / secs, 1)
					w.Grown = #P * (1 - (1 - k) ^ 2)
					if not headOn and w.Grown >= w.Path.Head then
						headOn = true
						w.Head.Holder.Visible = true
						UITheme.pop(w.Head.Holder, 0.3, 0.3)
						w.Plate.Visible = detail
						local to = w.Plate.Position
						UITheme.animate(w.Plate, 0.25, function(q)
							w.Plate.Position = to - UDim2.fromScale(0, 0.6 * (1 - ease(q)) / CH)
						end)
					end
					local was = lvl
					while lvl < w.Max and (k >= 1 or w.Grown >= w.L[lvl + 1].I) do
						lvl += 1
					end
					if lvl > was then
						w.Reveal = lvl
						paintLadder(w, lvNow(), Kit.Num("Stardust", 0))
						for i = was + 1, lvl do
							UITheme.pop(w.Nodes[i].Holder, 0.2, 0.22)
						end
					else
						paintBough(w)
					end
					if k >= 1 then
						break
					end
					RunService.RenderStepped:Wait()
				end
				w.Grown = nil
				paintBough(w)
			end)
		end
		task.spawn(function() -- while the wings unfold the levels' words are made, one level a frame from the heart outwards: made as the levels woke, or all at once as a phone's view glides in, they held frames up
			local lvl, more = 0, true
			while more do
				lvl, more = lvl + 1, false
				for _, w in twig do
					if w.Nodes[lvl] then
						more = true
						RunService.RenderStepped:Wait()
						if not alive then
							return
						end
						paintWords(w, lvl, true)
					end
				end
			end
		end)
		task.spawn(function()
			-- B1 (0.6 s): the heart pops, the wings unfold behind it
			UITheme.pop(hubF, 0.3, 0.3)
			sfx("BodyThud", { Volume = 0.25, Pitch = 1.3 })
			task.wait(0.15)
			if not alive then
				return
			end
			sfx("WingFlapBig", { Volume = 0.6 })
			rig.Unfold()
			task.wait(0.45)
			-- B2 (about 1.4 s): the boughs of PENS, WINGS and PETS grow one after another
			for gi, group in GROUP_ORDER do
				if not alive then
					return
				end
				sfx("RingChime", { Volume = 0.3, Pitch = 0.85 + 0.15 * gi })
				for _, t in TW do
					if t.Group == group then
						wake(twig[t.Key])
					end
				end
				task.wait(0.2)
			end
			task.wait(0.8)
			if not alive then
				return
			end
			-- B3 (0.4 s): the card turns in like the Pets card; the prices, halos and the selection wake with it
			btnHolder.Visible = false
			turnIn(card)
			sfx("DiveWhoosh", { Volume = 0.25, Pitch = 1.6 })
			selRing.Visible = true
			introDone = true
			tree:SetAttribute("Wings", rig.About())
			names.Visible = not detail
			refresh()
			if not whole and not touched then
				glideTo(openingSpot(), 1, 0.5)
			end
			task.wait(0.3)
			if alive then -- the button springs up last
				btnHolder.Position, btnHolder.Visible = btnAt + UDim2.fromScale(0, 0.45), true
				TweenService:Create(btnHolder, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = btnAt }):Play()
			end
		end)
	end

	return bag.clear
end

-- the hut's prompt: the tree wakes as the hero walks up (Cine/TreeFilm), then the screen opens. open(name) opens a screen
-- (HUDController.OpenScreen).
function SkyTreeScreen.Arrive(_ctx, open)
	local lv, n = levels(), 0
	for _, t in TWIGS do
		n += levelOf(t.Key, lv)
	end
	local function screen()
		open("SkyTree")
	end
	local FilmSpeed = require(script.Parent.Parent:WaitForChild("Cine"):WaitForChild("FilmSpeed"))
	local short = arrived or calm() or n > 0 and not FilmSpeed.Whole() -- whole before his first level, and on some days
	if play({ Kind = "Arrive", Look = Wings.LookAt(n / allLevels(TWIGS)), Short = short and not fresh() }, screen) then
		arrived = true
	else
		screen()
	end
end

return SkyTreeScreen
