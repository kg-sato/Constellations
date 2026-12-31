--!nocheck
-- SkyTreeScreen (Day 23, owner: "Make another hut similar to the wing upgrades thats basically a skill tree to upgrade
-- there"): the screen of the Sky Tree, the hut beside the Wing Shop (WorldConfig.Hub.SkyTree, Hub.luau buildSkyTree)
-- and the one place every ShopConfig ladder is bought (the Shop lost its Upgrades tab, so Bag Size and Pen Space were
-- on sale nowhere). Storyboard: qa/canvas/13-upgrade-hut/v1-storyboard.html (tools/upgrade_hut_board.py).
-- The tree is presentation only. Costs, effects and level counts are ShopConfig's, every buy is HubAction "BuyLevel"
-- { Key } checked by the server (HubServer).
-- v14 (owner, 2026-12-31: "get a grader or ideas guy to think about how to improve the skill tree and training upgrades to make more sense, be more
--   streamline, and easy to understand"; the design: qa/detail/ideas/IDEAS.md section 3). What it says where the older notes below say something else:
--   A level has three looks. Bought: its token in full colour, its leaves full. Later: a small pale bud, its leaves small and half see-through, so
--   the tree is a pale promise at first and fills with colour. Next: one big tile with the upgrade's picture in a white frame and the only price
--   there is, never smaller than NEXT_PX however far out the view is. No numbers on the levels (a banknote with a 1 read as one dollar).
--   One name for an upgrade everywhere (ShopConfig's; no INCOME, no PENS UPGRADE) and numbers the player knows from the game (Kit.Upgrade): a
--   medallion shows what he has, the card what he gets ("$10/s" to "$12/s"), a line what it does, "Then" the upgrades that come after it.
--   The card always shows the next level. A press on the tile, its price or the button buys; one anywhere else leads there. With too little
--   money the button is a tube that fills up to the price.
--   A buy is held for HOLD seconds: the card says YOURS!, its number counts up, the light runs down the bough, the medallion's number jumps as it
--   passes, the heart beats. Only then the frame goes on to the next one, and only then a press buys again.
--   A phone shows the whole tree from edge to edge, with the card always open beside it. "7/49" stands in the top bar beside the tree's name (on
--   the heart it read as lives). One button for the view: the whole tree, or the next level close by; the wheel, a pinch and a drag as before.
-- v13 (owner, 2026-12-29: "Alot of the upgrades are confusing and hard to understand, make it more streamlined similar to the other games ...
--   give players less options to diverge"): one path. Of the whole tree only one level is next (ShopConfig.NextUpgrade, the cheapest one, the same
--   as on the pen's sign): it alone glows and has a price and it is on the card. A click on it, on its price or on the button buys it; a click
--   anywhere else only leads there. A buy moves on to the next one, on whichever bough that is, and the view goes there.
-- v2 (Day 24, owner: "The tree is way too linear ... Make it in the TSR style of UI. Have the 3D side panel look too"):
-- the Pets screen's TSR chassis with the tilted 3D stat card (Kit.card3D) beside it.
-- v3 (Day 25, owner: "The sky tree screen isnt expanded enough, there arent enough upgrades and it looks too small. It
-- should have ~50 upgrades by the end"): every one of the 49 ladder levels is its own node on a big tree.
--   Window: nearly the whole screen (Window.Size), the 3D card beside the panel. The panel is a viewport onto the tree
--   (a map, v4 below).
-- v6 (owner, 2026-12-21: "looks too linear as they are all approaching in straight lines"): curved boughs grow out of a gold heart
--   (UI/SkyTreeLayout.luau works out every place and checks it: overlaps, taps, price spots), PENS to the left, PETS to the right,
--   WINGS up the middle, and carry an upgrade's medallion (picture, levels owned / levels, name plate) and then its levels, left
--   and right of the curve; every fifth level and the last are milestones, bigger. A light runs along the stretch that is owned.
--   The heart shows every level owned of every level there is.
-- v11 (owner, 2026-12-24, on the pair of wings that hung behind it: "it doesnt really match whats happening, maybe change it so
--   something else is in the background instead"): the Sky Tree itself stands behind the levels.
-- v12 (owner, 2026-12-26: "The actual tree for the skill tree doesnt take enough of the UI's width and isnt good enough"): one grand
--   tree from edge to edge, in two shapes, for a wide window and for a high one. Its art (tools/art/tree_wood.py, SkyTreeArt) is carved
--   along the layout's curves: a trunk of limbs that twist round the heart, roots that hold islands of cloud, a bough an upgrade. Heaps
--   of leaves in its colour stand round every level: small from the start, full once it is bought. Wind goes through them, tufts sail
--   down and fireflies dance round them.
-- v9 (owner, 2026-12-22: "the icons / look for the skill tree still isnt the best and needs some work" and "Make buying in the
-- skill tree much easier, something like double clicking should make it work").
--   The look (art tools/art/tree_nodes.py): every upgrade has a colour, a picture and a shape of its own. A small level is its
--   token (a banknote, an arrow up, a clover, a paw; a ladder without one gets small tiles) with its number, the medallion and
--   every milestone a block tile with the picture, a milestone with its number and what it gives. State is size, material and
--   light: owned in full colour; the next level bigger, in its colour's light, with what it gives and with its price in a bubble
--   that points at it: lime while it can be bought, red when money is short, slate FULL; locked in ice, more than four levels past
--   the next one in blue ice; a maxed top gold with a star and MAX in gold beside it.
--   v10 (owner, 2026-12-23: "I still dont like the wing icon and golden outlines for the skill tree icons"): no yellow light any
--   more. A next level that can be bought has a clean edge in its upgrade's colour and rises and falls; one that cannot is paler.
--   Buying: a click picks a level and puts it on the 3D card (its name, group, level, value now > after and the button); a
--   second click on the same spot buys the upgrade's next level, and so does every further one. A click on the next level
--   while it is picked buys it at once. The medallion and the price stand for the next level. Every upgrade has one buy on
--   its way at a time; the clicks that come meanwhile follow as soon as it is paid. A no (money, FULL, maxed) shakes the
--   level, the next one and its price in a red light. A drag, a pinch or a pan is no click, and the view and the phone's card
--   move only once the clicks are over.
--   Every buy, in the window and never blocking the next one: the level fills, blooms and gives off what it gives now, its leaves
--   spring out, the price moves on, and a light runs from it down into the heart, which beats. The last level turns into a gold star
--   tile with "<NAME> MAXED!".
--   Opening: the trunk comes up under the heart, the boughs grow out of it and their medallions, levels and leaves pop as they are
--   reached, then the card turns in. A phone watches that on the whole tree, then glides in to the next levels.
--   Reduced Motion: no growing, travel, bloom, glide, drift, shake, rise or beat; the states change in place, a buy or a no is a flash,
--   and the film is still pictures. Performance Mode: what moves by itself (leaves, clouds, lights, levels that rise) takes 20 steps a second.
--   SkyTreeScreen.Arrive(ctx, open): the hut's prompt (WorldBillboards). The tree wakes as the hero walks up (4 s, later in the
--   session 1.9 s), then the screen opens; where that film may not play it opens at once. It is the tree's only film (owner,
--   2026-12-24: "Just have the opening one and nothing else").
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
--   change, and the path from the heart lights up (gold lights along its bough, its medallion in its own light). Room for more: every
--   ShopConfig ladder is a branch (ROWS is only the words); a new one needs a bough in SkyTreeLayout.
-- Studio QA seams (tools/sky_tree_shots.py), LocalPlayer attributes: QASkyTreeBuy = any text presses BUY; QASkyTreeFocus =
-- "<Key>:<level>" glides the view to that node, close by ("all": the whole tree); QASkyTreeHover = "<Key>:<level>" lifts that
-- node as the mouse does; QASkyTreeTap = "x,y" (viewport px) is a finger's tap on the bare tree; QASkyTreeBench = any text runs
-- about 300 frames of pan and zoom (the Tree's Bench attribute gets the frame rate); QASkyTreeTest =
-- "<levels>" shows the tree with that many levels bought; QACineFresh = true makes the film play, and whole.
-- Read only: the Tree's attributes Layout (sizes, faults), View (pan, zoom), Anchor (how far the point under the cursor moved
-- through the last wheel zoom), Next ("<Key>:<level> <price>", "" when all is bought), Then (the keys that come after it), Bought
-- (levels) and Held (true while a buy is shown); each node's attribute State.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")
local ProximityPromptService = game:GetService("ProximityPromptService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local Layout = require(script.Parent:WaitForChild("SkyTreeLayout"))
local Art = require(script.Parent:WaitForChild("SkyTreeArt"))

local SkyTreeScreen = {}
-- the Pets screen's chassis: a TSR panel (the tree) and the tilted 3D card beside it, as tall as the window. v3: the
-- whole width (ScreenManager fits the panel beside the card) and 0.8 of the height under the title bar
-- v3b: no card beside the panel on a phone (Side.Phone = false); it stands inside the panel, right of the tree (v14: always)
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
-- The branches come from the data (branchesOf): every ShopConfig ladder is one, in this table's order first. Art = its colour, Token = the
-- shape of its small levels (none: a small tile with its picture); its name, its picture and its words are Kit.Upgrade's. A ladder the table
-- does not list still gets a branch (its group from its own Group, else PETS, its colour from the group), but its bough has to be put
-- into SkyTreeLayout.
local ROWS = {
	{ Key = "Space", Group = "Pens", Art = "teal" },
	{ Key = "Income", Group = "Pens", Art = "green", Token = "bill" },
	{ Key = "Training", Group = "Wings", Art = "blue", Token = "up" },
	{ Key = "Luck", Group = "Pets", Art = "violet", Token = "clover" },
	{ Key = "Bag", Group = "Pets", Art = "pink", Token = "paw" },
}
local HOLD = 0.9 -- seconds a buy is shown before the next one can be bought
local NEXT_PX, MEDAL_PX, PILL_PX = 62, 34, 30 -- the least the next level's tile, a medallion and the price's bubble are high on the screen (px)
local function branchesOf(ladders, rows)
	local byKey, out, listed = {}, {}, {}
	for _, l in ladders do
		byKey[l.Key] = l
	end
	for _, r in rows do
		local l = byKey[r.Key]
		if l and not listed[r.Key] then
			listed[r.Key] = true
			table.insert(out, { Key = r.Key, Label = l.Name, Group = r.Group, Art = r.Art, Token = r.Token, Ladder = l })
		end
	end
	for _, l in ladders do
		if not listed[l.Key] then
			listed[l.Key] = true
			local g = if GROUPS[l.Group] then l.Group else "Pets"
			table.insert(out, { Key = l.Key, Label = l.Name or l.Key, Group = g, Art = GROUPS[g].Art, Ladder = l })
		end
	end
	return out
end
local TWIGS = branchesOf(ShopConfig.Ladders, ROWS)

-- the TSR kit (ScreenKit / UITheme, commit 410a47e): tags, text inks, tiles and buttons as on the Pets screen
local tag = Kit.tsrPill
local paintTag = Kit.tsrPillPaint
local GREEN = rgb(125, 255, 60) -- what an upgrade gives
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

-- the level owned (ShopConfig.LadderValue's count)
local function levelOf(key, lv)
	local l = ShopConfig.LadderByKey[key]
	local n = if type(lv) == "table" then tonumber(lv[key]) or 0 else 0
	return math.clamp(math.floor(n), 0, if l then #l.Costs else 0)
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
-- v6: the boughs (UI/SkyTreeLayout.luau: in units, y down, the heart at (0, 0)); worked out once, here: it would hold up a window's opening
local U = Layout.U
local LAID = { wide = Layout.Layout(TWIGS, "wide"), tall = Layout.Layout(TWIGS, "tall") }
local function allLevels(branches)
	local n = 0
	for _, t in branches do
		n += #t.Ladder.Costs
	end
	return n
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
-- one picture's cell { left, top, width, height }, mirrored for the left wing
local function aim(img, rect, mirror)
	img.ImageRectOffset = Vector2.new(if mirror then rect[1] + rect[3] else rect[1], rect[2])
	img.ImageRectSize = Vector2.new(if mirror then -rect[3] else rect[3], rect[4])
end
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

-- The Sky Tree itself, behind the levels (tools/art/tree_wood.py; SkyTreeArt has where its pieces lie)
local LEAVES = { green = 0, teal = 204, blue = 408, violet = 612, pink = 816 } -- the rows of tree_leaves
local ISLES = { { 0, 4.6, 1 }, { -8.6, 2.9, 1.05 }, { 8.8, 3, 1.1 } } -- the islands of cloud its roots hold: { x, y, how big }

-- the bank of block clouds, n rounds of it side by side. Tiled, a picture wraps from top to bottom too: its solid foot showed as a
-- dark line along its empty upper edge (the phone, 2026-12-23), so that edge is faded out
local function tileBank(bank, n)
	bank.ScaleType, bank.TileSize = Enum.ScaleType.Tile, UDim2.fromScale(1 / n, 1)
	local g, key = Instance.new("UIGradient"), NumberSequenceKeypoint.new
	g.Rotation, g.Transparency = 90, NumberSequence.new({ key(0, 1), key(0.06, 1), key(0.1, 0), key(1, 0) })
	g.Parent = bank
end

-- Owner, 2026-12-22: "make sure no backgrounds are stale solids". The tree's own sky goes on at dusk behind the words of the
-- side card and of the hover card: its light, a bank of clouds drifting along the foot, a loose feather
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
	local money = { Set = function() end, Fit = function() end, Right = function()
		return 0
	end }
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
	function money.Right() -- its right edge in the bar (px)
		return x0 + wide
	end
	UITheme.onWords(text, measure)
	text:GetPropertyChangedSignal("AbsoluteSize"):Connect(measure)
	measure()
	money.Fit(0)
	return money
end
SkyTreeScreen.MoneyPill = moneyPill -- the Wings window wears it too

-- how much of the tree has grown, beside the money: a heap of leaves and "7/49" (v14: it stood on the heart). It turns gold at the end
local function treePill(d, bag, money)
	local pill = { Set = function() end, Fit = function() end }
	if not (d.TabsArea and d.Tabs and d.Tabs.W and d.Tabs.H) then
		return pill
	end
	local W, H = d.Tabs.W, d.Tabs.H * 0.92
	local w = 3 * H
	local f = Kit.slab(d.TabsArea, { Name = "SkyTreeCount", Rect = { 0.5, 0.5, w / W, 0.92 }, Pair = { rgb(47, 174, 90), rgb(16, 112, 70) }, Foot = false, Corner = 0.5, Light = 0.3, ZIndex = d.TabsArea.ZIndex + 1 })
	f.OutlineDark.Color = UITheme.Look.Edge
	bag.add(function()
		f:Destroy()
	end)
	local leaf = Instance.new("ImageLabel")
	leaf.Name, leaf.BackgroundTransparency, leaf.AnchorPoint, leaf.Image = "Leaf", 1, Vector2.new(0.5, 0.5), UITheme.image("tree_leaves") or ""
	leaf.ImageRectOffset, leaf.ImageRectSize = Vector2.zero, Vector2.new(340, 204)
	leaf.Size, leaf.Position, leaf.ZIndex, leaf.Parent = UDim2.fromScale(1.3 * H / w, 0.78), UDim2.fromScale(0.27, 0.48), 3, f
	local text = style(Kit.text(f, { Name = "Total", Text = "", Rect = { 0.68, 0.5, 0.56, 0.78 }, ZIndex = 3, Stroke = 0.12 }), "Name")
	function pill.Set(n, all)
		text.Text = n .. "/" .. all
		if n >= all then
			f.UIGradient.Color = Kit.slabSeq({ rgb(255, 216, 70), rgb(240, 146, 20) }, false)
		end
	end
	function pill.Pop()
		UITheme.pop(f, 0.85, 0.3)
	end
	function pill.Fit()
		local x = (money.Right() + 0.3 * H + w / 2) / W
		if math.abs(f.Position.X.Scale - x) > 1e-4 then
			f.Position = UDim2.fromScale(x, 0.5)
		end
	end
	return pill
end

-- a phone's card: one flat slab with the 3D card's rows (that one leaves a tenth of its height to its side and its turn)
local function flatCard(parent, z)
	local holder = UITheme.frame(parent, { Name = "Card", Transparency = 1, ZIndex = z })
	local f = UITheme.frame(holder, { Name = "Slab", Transparency = 1, ZIndex = z })
	local fill = UITheme.frame(f, { Name = "Fill", ZIndex = 1 })
	UITheme.corner(fill, 0.06)
	UITheme.outline(fill, { Dark = UITheme.Look.Edge, LightAlpha = 0.9 })
	local grad = Instance.new("UIGradient")
	grad.Rotation, grad.Parent = 90, fill
	local face = UITheme.frame(f, { Name = "Face", Transparency = 1, ZIndex = 5 })
	return { Holder = holder, Frame = f, Fill = fill, Row = function(name, v, h, w)
		return UITheme.frame(face, { Name = name, Transparency = 1, Size = UDim2.fromScale(w or 1, h), Position = UDim2.fromScale(0.5, v), ZIndex = 2 })
	end, Paint = function(seq)
		grad.Color = seq
	end, Sheen = function() end }
end

local quietUntil = 0
function SkyTreeScreen.Quiet()
	return os.clock() < quietUntil
end

------------------------------------------------------------------------------------------------ the film of walking up to it (Cine/TreeFilm)

local lastFilm = -100 -- when the last one ended
local arrived = false -- the arrival has been seen in this session
local heartAt = nil -- where the heart stands on the screen in the whole tree's view, as shares of it: the film's last light goes there

local function fresh() -- Studio QA
	return RunService:IsStudio() and Players.LocalPlayer:GetAttribute("QACineFresh") == true
end

local function runner()
	local ok, F = pcall(require, script.Parent.Parent:WaitForChild("Cine"):WaitForChild("FlightFilm"))
	return if ok then F else nil
end

-- what the film shows (and the window it ends in): fetched as the hut's prompt comes up, or as the window opens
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

-- the hero is in the hub and nothing else is on
local function free()
	local lp, st = Players.LocalPlayer, Kit.State()
	local auto = lp:GetAttribute("AutoTest")
	local hum = lp.Character and lp.Character:FindFirstChildOfClass("Humanoid")
	return st ~= nil and hum ~= nil and hum.Health > 0 and st.FlightState == "Hub" and not st.CineBusy and lp:GetAttribute("Training") ~= true and not (type(auto) == "string" and auto ~= "")
end

-- the film runner, if the film may play now: also at the tree, and a short one not too soon after the last
local function stage(o)
	if not free() or not Kit.near(WorldConfig.Hub.SkyTree) or (o.Short and not fresh() and os.clock() - lastFilm < 25) then
		return nil
	end
	local F = runner()
	return if F and not F.Now() then F else nil
end

-- plays the film as o says ({ Short }), then calls ended() in the hub once it has given everything back; false: it may not play
local function play(o, ended)
	local F = stage(o)
	if not F then
		return false
	end
	local st, running = Kit.State(), nil
	o.Colors = { Pens = GROUPS.Pens.Color, Wings = GROUPS.Wings.Color, Pets = GROUPS.Pets.Color }
	o.Mark = heartAt -- before the window's first opening: measured on it at 16:9 and on a phone (ScreenManager's rule for a small one)
		or (if UserInputService.TouchEnabled and workspace.CurrentCamera.ViewportSize.Y < 600 then Vector2.new(0.39, 0.757) else Vector2.new(0.346, 0.742))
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
	-- the tree's branches, and the levels it shows: Studio QA (QASkyTreeTest) shows it with that many levels
	-- bought, the cheapest first. It buys nothing
	local TW, testLv = TWIGS, nil
	local function readTest()
		local test = RunService:IsStudio() and tonumber(lp:GetAttribute("QASkyTreeTest"))
		testLv = nil
		if test then
			testLv = {}
			for _, q in ShopConfig.UpNext({}, false, test) do
				testLv[q.Key] = q.Level
			end
		end
	end
	readTest()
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
	local Vh = math.max(bh0 + 2 * pad + raise - topIn - RIM_PX, 1)
	local cardW = if api.Side then 0 else math.floor(0.8 * Vh) -- a phone's card stands inside the panel, right of the tree
	local Vw = fullW - (if cardW > 0 then cardW + 8 else 0)
	local tree = Instance.new("ScrollingFrame")
	local function placeTree() -- the viewport on the body
		tree.Size = UDim2.fromScale(Vw / bw, Vh / bh0)
		tree.Position = UDim2.fromScale((treeX0 + Vw / 2) / bw, (treeY0 + Vh / 2) / bh0)
	end
	tree.Name = "Tree"
	tree.AnchorPoint = Vector2.new(0.5, 0.5)
	placeTree()
	tree.BackgroundTransparency = 1
	tree.BorderSizePixel = 0
	tree.ScrollingEnabled = false
	tree.ScrollBarThickness = 0
	tree.CanvasSize = UDim2.new() -- never over the tree itself
	tree.ElasticBehavior = Enum.ElasticBehavior.Never
	tree.ClipsDescendants = true
	tree.Active = true -- a drag on the tree pans it, never the camera behind the window
	tree.ZIndex = z0 + 1
	tree.Parent = body
	local canvas = UITheme.frame(tree, { Name = "Canvas", Transparency = 1, ZIndex = tree.ZIndex + 1 })
	local zt = canvas.ZIndex
	local shape = Layout.Shape(Vw / Vh)
	local LAY = LAID[shape]
	local Bx = LAY.Box
	local CW, CH = Bx[3] - Bx[1], Bx[4] - Bx[2]
	local mid = Vector2.new((Bx[1] + Bx[3]) / 2, (Bx[2] + Bx[4]) / 2)
	local function at(p)
		return UDim2.fromScale((p.X - Bx[1]) / CW, (p.Y - Bx[2]) / CH)
	end
	local function sz(w, h)
		return UDim2.fromScale(w / CW, (h or w) / CH)
	end
	-- px a unit at zoom 1: the whole tree fills the window, from edge to edge. It is as far out as the view goes
	local u = math.min(Vw / CW, Vh / CH)
	local view = { X = Vw / 2, Y = Vh / 2, Z = 1 } -- the canvas's centre in the viewport (px) and the zoom
	local Z_MAX = math.max(1.6, 70 / u)
	local NEAR = math.clamp(28 / u, 1.5, Z_MAX) -- close by, where the view's button goes
	-- where the canvas's centre may be (px). v3b let the canvas's edge run in to the viewport's middle so a far node can
	-- be centred; v4 eases that slack off as the view zooms out, so all the way out the tree sits in the middle. It stands in its
	-- clouds: under its foot there is nothing to see
	local function range(z)
		local w, h = CW * u * z, CH * u * z
		local k = math.clamp((z - 1) / 0.6, 0, 1)
		local x0, x1 = Vw - w / 2 - k * Vw / 2, w / 2 + k * Vw / 2
		local y0, y1 = Vh - h / 2, h / 2 + k * Vh / 2
		if x0 > x1 then
			x0, x1 = Vw / 2, Vw / 2
		end
		return x0, x1, y0, math.max(y0, y1)
	end
	local onView = nil -- what follows the view (set further down): the words by zoom, the next level's size, the hover card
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
	local function keepInView(p, pill) -- pill: where that level's price stands; it stays whole too
		local v, q = toView(p), toView(pill or p)
		local m = NEXT_PX -- (as much room as the tile and the bubble need at the least)
		if math.min(v.X, q.X) < m or math.max(v.X, q.X) > Vw - m or math.min(v.Y, q.Y) < 0.6 * m or math.max(v.Y, q.Y) > Vh - 0.6 * m then
			focus(p, 0.3)
		end
	end
	-- zoom to z about a viewport point f (px): the tree point under f stays under it (unless the range moves the canvas)
	local function zoomAt(f, z)
		z = math.clamp(z, 1, Z_MAX)
		local k = z / view.Z
		view.X, view.Y, view.Z = f.X - (f.X - view.X) * k, f.Y - (f.Y - view.Y) * k, z
		applyView()
	end
	-- v4: a zoom that glides to z about f (the frame step below runs it; Reduced Motion: at once)
	local function zoomTo(f, z)
		UITheme.animate(canvas, 0, function() end)
		fling = Vector2.zero
		z = math.clamp(z, 1, Z_MAX)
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
	local function fitAll(secs) -- the whole tree in the middle
		glideTo(mid, 1, secs)
	end
	applyView()
	-- Studio QA: the sizes and the layout's faults (tools/sky_tree_shots.py reads it)
	do
		local nodeCount = 0
		for _, nodes in LAY.Nodes do
			nodeCount += #nodes
		end
		tree:SetAttribute("Layout", string.format("view %dx%d px, unit %d px, tree %dx%d units (%dx%d px), zoom %.2f-%.2f, nodes %d, shape %s, faults %d %s",
			math.floor(Vw), math.floor(Vh), math.floor(u), math.floor(CW), math.floor(CH), math.floor(CW * u), math.floor(CH * u), 1, Z_MAX,
			nodeCount, shape, #LAY.Faults, table.concat(LAY.Faults, ",", 1, math.min(#LAY.Faults, 4))))
	end

	-- soft light may fade past the panel and the screen edge (the UI probe's Bleed rule): nothing read or tapped is there
	local function bleed(g)
		if g then
			g:SetAttribute("Bleed", true)
		end
		return g
	end
	-- v5: the painted sky (tree_sky: its light and its far clouds) fills the viewport under the tree and leans a little as the tree
	-- is panned (skyLean). The viewport is a window with round corners: what lies in it clips square, so a rim in the panel's own
	-- colour covers the four corners under the window's edge.
	local skyLean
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
		local far = bleed(cell(sky, "Far", "tree_sky", nil, 1))
		far.ScaleType = Enum.ScaleType.Crop
		far.Size = UDim2.fromScale(1.08, 1.08)
		skyLean = function()
			local dx, dy = math.clamp((view.X - Vw / 2) / Vw, -1, 1), math.clamp((view.Y - Vh / 2) / Vh, -1, 1)
			far.Position = UDim2.fromScale(0.5 + dx * 0.03, 0.5 + dy * 0.03)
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
		for _, g in { sky, rimMask, rim } do
			g.Size, g.Position = tree.Size, tree.Position
		end
		task.defer(placeTree) -- ScreenManager pops a window's pieces one after another, but not one that is sized again: the tree, its sky and their rim come in as one
	end
	-- layers: the Screens gui orders siblings only (ZIndexBehavior Sibling), so every layer is a child of the canvas
	local Z = { Wood = zt + 1, Bank = zt + 2, Bough = zt + 3, HeadGlow = zt + 4, Halo = zt + 5, Head = zt + 6, Hub = zt + 7, Plate = zt + 8, Node = zt + 9, Next = zt + 10, Fx = zt + 13, Count = zt + 14, Hit = zt + 15, Slam = zt + 16 }

	------------------------------------------------------------------------------------------- the trunk and the heart
	local HEART = Vector2.zero
	local function part(parent, name, piece, unit, z) -- a piece of tree_parts in its own size, on a parent `unit` units wide
		local r = PARTS[piece]
		local img = cell(parent, name, "tree_parts", r, z)
		img.Size = UDim2.fromScale(r[3] / PX / unit, r[4] / PX / unit)
		return img
	end
	-- a burst of rays round p that fades (behind the gems, over the boughs)
	local function burstRays(p, sizeU, secs)
		local rays = bleed(UITheme.rays(canvas, { Alpha = 0.9, Size = sizeU / CH, Position = at(p), Spin = 5, ZIndex = Z.Halo, Color = rgb(255, 184, 24) }))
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
	-- the Sky Tree: its trunk on its islands, with the boughs and their leaves round it, stands in a bank of near clouds that drifts
	-- along its foot. It is all part of the canvas, so it stays under the levels at any zoom
	local wood = bleed(UITheme.frame(canvas, { Name = "Wood", Transparency = 1, ZIndex = Z.Wood }))
	-- a piece of the tree at its place, k times as big about the point p
	local function setPiece(l, box, p, k)
		l.Size, l.Position = sz((box[3] - box[1]) * k, (box[4] - box[2]) * k), at(p + (Vector2.new(box[1] + box[3], box[2] + box[4]) / 2 - p) * k)
	end
	local function piece(name, art, z)
		local l = bleed(cell(wood, name, art.Sheet, art.Rect, z))
		setPiece(l, art.Box, HEART, 1)
		return l
	end
	for i, s in ISLES do
		local l, b = piece("Isle" .. i, Art.isle, i), Art.isle.Box
		aim(l, Art.isle.Rect, s[1] > 0)
		l.Size, l.Position = sz((b[3] - b[1]) * s[3], (b[4] - b[2]) * s[3]), at(Vector2.new(s[1], s[2] + (b[2] + b[4]) / 2 * s[3]))
	end
	local trunk = piece("Trunk", Art.trunk, 10 ^ 6)
	do
		local HIGH, LOW = 4.4, 1 -- the clouds' height, how far their middle lies under the tree's foot (units); their picture is four times as wide, and wraps
		local round = HIGH * 1024 / 256
		local n, y = math.ceil((CW + fullW / u) / round) + 1, Bx[4] + LOW
		local clouds = bleed(cell(canvas, "Clouds", "ui_cloud_bank", nil, Z.Bank))
		tileBank(clouds, n)
		clouds.Size, clouds.Position = sz(n * round, HIGH), at(Vector2.new(round / 2, y))
		Kit.slide(clouds, round * u / 14, { Position = at(Vector2.new(-round / 2, y)) })
		bleed(UITheme.frame(canvas, { Name = "Under", Color = rgb(200, 211, 254), Size = sz(n * round, 8), Position = at(Vector2.new(0, y + HIGH / 2 + 3.9)), ZIndex = Z.Bank })) -- (a drag's rubber band shows what is under them)
	end

	-- the heart, with a star: a buy's light ends in it (v14: how much of the tree has grown stands in the top bar)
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
	UITheme.icon(hubF, "icon_star", { Name = "Star", Size = UDim2.fromScale(0.46, 0.46), Position = UDim2.fromScale(0.5, 0.44), ZIndex = 3 })

	-- the light behind a hovered upgrade's medallion
	local headGlow = bleed(UITheme.glow(canvas, at(HEART), sz(U.Tile * 1.7), C.White, 1, Z.HeadGlow))
	if headGlow then
		headGlow.Visible = false
	end

	------------------------------------------------------------------------------------------------- the upgrades
	local twig = {}
	local known = {} -- key -> the level the server confirmed, until the saved levels catch up with it
	local introDone = calm()
	local moved, pinched, tapQuietUntil = false, false, 0 -- a drag / two fingers have moved it (until all are up), or just ended: no release of theirs is a tap
	local goalKey, goalLvl = nil, 0 -- the upgrade whose next level is the one to buy (nil: all are bought), and that level
	local held = nil -- the buy that is shown: { Key, Level, Offer (Kit.Upgrade's words of it) }
	local picks = 0 -- presses that something took (a tap on the bare tree only leads to the next level)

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
	local function shownLevels(lv)
		local out = {}
		for _, t in TW do
			out[t.Key] = owned(t.Key, lv)
		end
		return out
	end

	-- a level: the upgrade's token, or for a milestone a tile with its picture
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
			icon.Size, icon.Position = UDim2.fromScale(0.72, 0.72), UDim2.fromScale(0.5, 0.45)
		end
		return { Holder = holder, Body = inner, Gem = gem, Tile = tile, Icon = icon, Rest = UDim2.fromScale(0.5, 0.5) } -- Rest = where Body sits
	end

	-- a medallion: the upgrade's tile, with its picture and what the player has of it now
	local function makeHead(w)
		local holder = UITheme.frame(canvas, { Name = "Head" .. w.Def.Key, Transparency = 1, Size = sz(U.Medal), Position = at(LAY.Tiles[w.Def.Key]), ZIndex = Z.Head })
		local medal = cell(holder, "Medal", "tree_nodes", NODES["tile_" .. w.Def.Art], 1)
		medal.Size = UDim2.fromScale(TILE, TILE)
		local icon = UITheme.icon(holder, w.Ladder.Icon, { Name = "Icon", Size = UDim2.fromScale(0.66, 0.66), Position = UDim2.fromScale(0.5, 0.42), ZIndex = 2 })
		local chip = UITheme.frame(holder, { Name = "Chip", Transparency = 1, Size = UDim2.fromScale(1.3, 0.36), Position = UDim2.fromScale(0.5, 0.86), ZIndex = 8 })
		local chipText = style(UITheme.label(chip, { Name = "Have", Text = "", ZIndex = 9, Stroke = 0.13, Glow = true }), "Name")
		return { Holder = holder, Medal = medal, Icon = icon, Chip = chip, ChipText = chipText }
	end

	-- an upgrade's heaps of leaves (Layout.Crown), the deep ones a little darker
	local heaps = {} -- every upgrade's
	local function makeCrown(w)
		w.Crown = Layout.Crown(LAY, w.Def.Key)
		for i, h in w.Crown do
			local l = bleed(cell(wood, w.Def.Key .. "Leaves" .. i, "tree_leaves", nil, (if h.Z == 3 then 2 * 10 ^ 6 else h.Z * 1000) - h.At))
			aim(l, { h.Shape * 340, LEAVES[w.Def.Art], 340, 204 }, h.Flip)
			l.Position, l.Rotation, l.ImageColor3 = at(Vector2.new(h.X, h.Y)), h.Turn, if h.Z == 1 then rgb(226, 222, 242) else C.White
			h.L = l
			table.insert(heaps, h)
		end
	end

	local boughs = UITheme.frame(canvas, { Name = "Boughs", Transparency = 1, ZIndex = Z.Bough })
	for order, t in TW do
		local key = t.Key
		local l = t.Ladder
		local tone = TONES[t.Art]
		local lay = LAY.Nodes[key]
		local bough = LAY.Boughs[key]
		-- Show = the levels the tree shows as bought, Fly = the buys whose light is still on its way to the heart, On = how far the
		-- bough is lit, Grown = how far along it the opening has come (nil = all of it)
		local w = { Def = t, Ladder = l, Tone = tone, Max = #l.Costs, L = lay, Nodes = {}, Show = 0, Fly = 0, On = 0, Path = bough }
		twig[key] = w
		w.Bough = piece(key .. "Bough", Art[shape][key], 10 ^ 5 + order)
		makeCrown(w)
		w.Spark = bleed(cell(boughs, "Spark" .. key, "tree_parts", PARTS.light, 10 ^ 7)) -- the light that runs along the owned stretch
		w.Spark.Size, w.Spark.ImageColor3, w.Spark.Visible = sz(2.2, 0.8), tone.Pair[1]:Lerp(C.White, 0.35), false
		w.Head = makeHead(w)
		local pb = LAY.Plates[key]
		w.Plate = tag(canvas, { Name = "Plate" .. key, Color = tone.Pair[2], Text = t.Label, Size = sz(pb.W, pb.H), Position = at(Vector2.new(pb.X, pb.Y)), ZIndex = Z.Plate })
		for lvl, nd in lay do
			w.Nodes[lvl] = makeNode(w, lvl, nd)
		end
	end

	-- the next level: one tile with its upgrade's picture in a white frame, and the one price there is, a speech bubble whose tail points at it
	-- (TSR-04's "Open!"). It goes from level to level (placeNext)
	local nextF = UITheme.frame(canvas, { Name = "Next", Transparency = 1, Size = sz(U.Next), ZIndex = Z.Next + 1, Visible = false })
	local nextBody = UITheme.frame(nextF, { Name = "Body", Transparency = 1 })
	local nextGem = cell(nextBody, "Gem", "tree_nodes", nil, 2)
	nextGem.Size = UDim2.fromScale(TILE, TILE)
	local nextRing = UITheme.frame(nextBody, { Name = "Ring", Transparency = 1, Size = UDim2.fromScale(U.Frame / U.Next, U.Frame / U.Next), ZIndex = 1 })
	UITheme.corner(nextRing, 0.28)
	UITheme.stroke(nextRing, 0.062, C.TextInk, Enum.ApplyStrokeMode.Border)
	local nextLine = UITheme.frame(nextRing, { Name = "White", Transparency = 1, Size = UDim2.fromScale(0.975, 0.975), ZIndex = 2 })
	UITheme.corner(nextLine, 0.27)
	UITheme.stroke(nextLine, 0.045, C.White, Enum.ApplyStrokeMode.Border)
	local nextFlash = UITheme.frame(nextBody, { Name = "Flash", Color = C.White, Transparency = 1, ZIndex = 6 })
	UITheme.corner(nextFlash, 0.24)
	local nextIcon = nil
	local price = tag(canvas, { Name = "Price", Kind = "Lime", Text = "", Size = sz(U.PillW, U.PillH), Corner = 0.42, LabelSize = UDim2.fromScale(0.86, 0.8), ZIndex = Z.Next, Visible = false })
	UITheme.stroke(price, 0.055, C.TextInk, Enum.ApplyStrokeMode.Border).ZIndex = 3 -- as thick and dark as its tail's edge, over the pill's own
	local TAIL = 0.95 * U.PillH -- the size of the bubble's tail (units, beside a bubble of U.PillH)
	local tail = cell(price, "Tail", "tree_nodes", NODES.tail, price.ZIndex + 1)
	tail.Size = UDim2.fromScale(TAIL / U.PillW, TAIL / U.PillH)
	cell(tail, "Ink", "tree_nodes", NODES.tail_ink) -- (the bubble's colour tints the tail, not its edge)
	local priceSide, priceKind = 1, nil
	local function paintPrice(kind) -- its colour, and the tail's on the side it hangs from
		priceKind = kind
		paintTag(price, kind)
		local pal, s = UITheme.tsrButtonPal(kind), priceSide
		tail.ImageColor3 = pal[1]:Lerp(pal[2], if s == 2 then 1 elseif s == -2 then 0 else 0.5)
		tail.Rotation = if s == 2 then 0 elseif s == -2 then 180 else 90 * s
		local out = 0.5 + 0.36 * TAIL / U.PillH
		tail.Position = if math.abs(s) == 2 then UDim2.fromScale(0.5, 0.5 + math.sign(s) * out) else UDim2.fromScale(0.5 - s * (0.5 + 0.36 * TAIL / U.PillW), 0.5)
	end
	local press, lead -- forward: a press that buys, and one that leads to the next level
	local function hitArea(name)
		local b = hitButton(canvas, name, UDim2.fromScale(0.5, 0.5), sz(1), Z.Hit)
		b.Visible = false
		b.Activated:Connect(function(input)
			local from = input and input.UserInputType
			if (from ~= Enum.UserInputType.MouseButton1 and from ~= Enum.UserInputType.Touch) or tapOk() then
				picks += 1
				press()
			end
		end)
		return b
	end
	local nextHit, priceHit = hitArea("NextHit"), hitArea("PriceHit")
	priceHit.Selectable = false

	-- where the next level stands, close by and far out (Layout.Next): the farther out the view, the bigger the tile is beside the tree
	local spot = nil -- { Key, Level, Near, Far, From (what it glides from), G (how far) }
	local thenBox = nil -- the phone's "Then" on the tree: { X, Y, W, H } in units at zoom 1, which the far one stays clear of
	local rises, RISE = 0, 0.13 -- how high it has risen, and half the most (units, beside a tile of U.Next)
	local function grown(z) -- how many times its size close by the tile, a medallion and the bubble are at zoom z
		local m = u * z
		return math.max(1, NEXT_PX / (U.Next * m)), math.max(1, MEDAL_PX / (U.Medal * m)), math.max(1, PILL_PX / (U.PillH * m))
	end
	local function findSpot(key, lvl)
		local function stand(z)
			local kn, km, kp = grown(z)
			return Layout.Next(LAY, LAY.Nodes[key][lvl], { Half = U.Frame / 2 * kn, Medal = U.Medal / 2 * km, W = U.PillW * kp, H = U.PillH * kp, Gap = 0.42 * U.PillH * kp,
				Plates = u * z >= 24.9, Top = (if z == 1 then Vh / u - CH else 0) - 2.1 * RISE * kn, Keep = if z == 1 then thenBox else nil })
		end
		return { Key = key, Level = lvl, Far = stand(1), Near = stand(math.max(1, 24.9 / u, NEXT_PX / (U.Next * u))), G = 1 }
	end
	local function placeNext() -- the tile, its price and their tap areas, at the zoom there is
		if not spot then
			return
		end
		local kn, _, kp = grown(view.Z)
		local whole = grown(1)
		local f = if whole > 1.001 then math.clamp((kn - 1) / (whole - 1), 0, 1) else 1
		local p, q = spot.Near.P:Lerp(spot.Far.P, f), spot.Near.Pill:Lerp(spot.Far.Pill, f)
		if spot.From and spot.G < 1 then
			p = spot.From:Lerp(p, ease(spot.G))
		end
		spot.P, spot.Q, spot.R, spot.PW, spot.PH = p, q, U.Frame / 2 * kn, U.PillW * kp, U.PillH * kp
		local side = (if f > 0.5 then spot.Far else spot.Near).Side
		if side ~= priceSide then
			priceSide = side
			paintPrice(priceKind or "Lime")
		end
		local up = Vector2.new(0, rises * kn)
		nextF.Position, nextF.Size = at(p - up), sz(U.Next * kn)
		price.Position, price.Size = at(q - up), sz(spot.PW, spot.PH)
		local least = if d.Touch then 44.5 / (u * view.Z) else 0
		nextHit.Position, nextHit.Size = at(p), sz(math.max(spot.R * 2, least))
		priceHit.Position, priceHit.Size = at(q), sz(spot.PW, math.max(spot.PH, least))
	end
	local function onNext(p) -- a spot of the tree on the tile or on its price
		return spot ~= nil and nextF.Visible and ((math.abs(p.X - spot.P.X) <= spot.R and math.abs(p.Y - spot.P.Y) <= spot.R)
			or (price.Visible and math.abs(p.X - spot.Q.X) <= spot.PW / 2 and math.abs(p.Y - spot.Q.Y) <= spot.PH / 2))
	end

	------------------------------------------------------------------------------------------------- the card
	-- beside the panel the Pets screen's tilted 3D stat card (Kit.card3D): every row turns with it (card.Row). A phone has a flat one inside the
	-- panel, always open. From top to foot: the name, the picture, what he has and what he gets, one line, "Then" (a PC) and the button
	local side, phone = api.Side, nil
	if not side then
		phone = UITheme.frame(body, { Name = "CardPlace", Transparency = 1, Size = UDim2.fromScale(cardW / bw, Vh / bh0), Position = UDim2.fromScale((treeX0 + fullW - cardW / 2) / bw, (treeY0 + Vh / 2) / bh0), ZIndex = z0 + 4 })
	end
	local card = if side then Kit.card3D(side, { Name = "Card", Rect = { 0.5, 0.5, 1, 1 }, ZIndex = side.ZIndex + 3 }) else flatCard(phone, z0 + 7)
	local hcPx = if side then math.max(card.Holder.AbsoluteSize.Y, d.SH) * Kit.CARD3D.H else Vh -- the face's height, and its width / height
	local ar = if side then Kit.CARD3D.W * Kit.CARD3D.Aspect / Kit.CARD3D.H else cardW / Vh
	card.Paint(Kit.slabSeq(Kit.TSR.Box, false), UITheme.Look.Wall)
	duskSky(card.Fill, 0.05, hcPx * ar, hcPx, 2.5, { { 0.13, 0.3, 0.13, -30 }, { 0.88, 0.2, 0.1, 40 }, { 0.9, 0.42, 0.08, 105 } })
	-- the rows' middles and heights, shares of the face
	local ROW = if side then { Name = { 0.075, 0.088 }, Tile = { 0.276, 0.27 }, Change = { 0.503, 0.092 }, Line = { 0.594, 0.042 }, Then = { 0.735, 0.14 }, Buy = { 0.912, 0.112 } }
		else { Name = { 0.085, 0.115 }, Tile = { 0.283, 0.26 }, Change = { 0.507, 0.15 }, Line = { 0.655, 0.145 }, Buy = { 0.868, math.max(0.2, 46 / hcPx) } }
	local nameText = style(Kit.text(card.Row("NameRow", ROW.Name[1], ROW.Name[2], 0.9), { Name = "LadderName", Text = "", Rect = { 0.5, 0.5, 1, 1 }, Stroke = 0.14 }), "Name")
	local tileRow = card.Row("TileRow", ROW.Tile[1], ROW.Tile[2], ROW.Tile[2] / ar)
	local cardRays = UITheme.rays(tileRow, { Alpha = 0.3, Size = 0.9, Position = UDim2.fromScale(0.5, 0.46), Spin = 24, ZIndex = 2 })
	local tile = cell(tileRow, "Tile", "tree_nodes", nil, 3) -- the same tile as on the tree
	tile.Size = UDim2.fromScale(TILE * 0.96, TILE * 0.96)
	UITheme.glow(tileRow, UDim2.fromScale(0.5, 0.47), UDim2.fromScale(0.96, 0.96), nil, 0.42, 4)
	local icon = nil
	-- what he has, an arrow, and what he gets: bigger and green. The three stand together in the middle, however wide their words are
	local changeRow = card.Row("ChangeRow", ROW.Change[1], ROW.Change[2], 0.94)
	local changeW = 0.94 * ar / ROW.Change[2] -- the row's width in heights of it
	local nowText = style(Kit.text(changeRow, { Name = "Now", Text = "", Rect = { 0.2, 0.52, 0.4, 0.74 }, Stroke = 0.13, ZIndex = 2 }), "Name")
	local arrowText = style(Kit.text(changeRow, { Name = "Arrow", Text = "\u{2192}", Rect = { 0.45, 0.5, 0.16, 0.95 }, Stroke = 0.13, ZIndex = 2 }), "Name")
	local afterText = style(Kit.text(changeRow, { Name = "After", Text = "", Rect = { 0.75, 0.5, 0.5, 1 }, Stroke = 0.13, ZIndex = 2 }), "Name")
	afterText.TextColor3 = GREEN
	local function placeChange()
		local px = math.max(changeRow.AbsoluteSize.Y, 1)
		local function wide(l) -- in heights of the row
			return if l.Text == "" then 0 else math.min(UITheme.words(l).X / px, l.Size.X.Scale * changeW)
		end
		local a, b, c, gap = wide(nowText), wide(arrowText), wide(afterText), 0.2
		if a == 0 then -- only what he has
			afterText.Position = UDim2.fromScale(0.5, 0.5)
			return
		end
		local x = changeW / 2 - (a + b + c + 2 * gap) / 2
		nowText.Position = UDim2.fromScale((x + a / 2) / changeW, 0.52)
		arrowText.Position = UDim2.fromScale((x + a + gap + b / 2) / changeW, 0.5)
		afterText.Position = UDim2.fromScale((x + a + b + 2 * gap + c / 2) / changeW, 0.5)
	end
	for _, l in { nowText, arrowText, afterText } do
		UITheme.onWords(l, placeChange)
	end
	local lineText = style(Kit.text(card.Row("LineRow", ROW.Line[1], ROW.Line[2], 0.92), { Name = "Line", Text = "", Rect = { 0.5, 0.5, 1, 1 }, Stroke = 0.12, Body = true, MaxText = math.floor(if side then 0.037 * hcPx else math.max(16, 0.066 * hcPx)) }), "Name")
	lineText.Font = UITheme.Body
	local btn, btnHolder = Kit.button(card.Row("BuyRow", ROW.Buy[1], ROW.Buy[2], 0.92), { Name = "Buy", Text = "", Kind = "Lime", TSR = true, Rect = { 0.5, 0.5, 1, 1 }, OnActivated = function()
		press()
	end })
	local btnAt = btnHolder.Position
	-- with too little money the button is a tube that fills up to the price: a sheet of green that is clear right of its middle, moved
	local fill = UITheme.frame(btn, { Name = "Need", Color = rgb(116, 222, 12), ZIndex = btn.ZIndex + 1, Visible = false })
	UITheme.corner(fill, 0.26)
	local rise_ = Instance.new("UIGradient")
	rise_.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.5, 0), NumberSequenceKeypoint.new(0.501, 1), NumberSequenceKeypoint.new(1, 1) })
	rise_.Parent = fill
	local btnLabel = btn:FindFirstChild("Label")
	if btnLabel then
		btnLabel.ZIndex = math.max(btnLabel.ZIndex, fill.ZIndex + 1)
	end
	local function setBuy(text, kind, share) -- share: how much of the price he has (kind "Night")
		fill.Visible = kind == "Night"
		if kind == "Night" then
			rise_.Offset = Vector2.new(math.clamp(share, 0, 1) - 0.5, 0)
			Kit.setButton(btn, text, "Slate")
			btn.UIGradient.Color = ColorSequence.new(rgb(52, 36, 112), rgb(30, 20, 78))
			btn:SetAttribute("Kind", "Night") -- (the next paint is a new one)
		else
			Kit.setButton(btn, text, kind)
		end
	end

	-- "Then": the upgrades after this one, in their order (ShopConfig.UpNext): a PC has five on the card with what each gives, a phone four on
	-- the clouds at the tree's foot
	local after = {} -- { F, Tile, Icon (nil), Value (a PC), Key }
	local thenF
	do
		local n = if side then 5 else 4
		local px, words, into, w, h -- a tile, the word before it, what they lie in and its size (px)
		if side then
			w, h = 0.94 * hcPx * ar, ROW.Then[2] * hcPx
			px, words, into = 0.62 * h, 0.17 * w, card.Row("ThenRow", ROW.Then[1], ROW.Then[2], 0.94)
			thenF = into
		else
			px = math.clamp(0.12 * Vh, 26, 44)
			words, h = 1.42 * px, 1.2 * px
			w = words + n * 1.05 * px + 0.22 * px
			into = Kit.slab(UITheme.frame(tree, { Name = "ThenLayer", Transparency = 1, ZIndex = zt + 2 }), { Name = "Then", Corner = 0.28, ZIndex = 1 })
			into.Size, into.Position = UDim2.fromScale(w / Vw, h / Vh), UDim2.fromScale((8 + w / 2) / Vw, (Vh - 6 - h / 2) / Vh)
			thenBox = { X = Bx[1] + (8 + w / 2) / u - (Vw / u - CW) / 2, Y = Bx[4] - (6 + h / 2) / u, W = w / u, H = h / u }
			thenF = into
		end
		style(Kit.text(into, { Name = "Word", Text = "Then", Rect = { 0.5 * words / w + 0.012, if side then 0.36 else 0.5, words / w - 0.02, 0.62 * px / h }, Stroke = 0.12, ZIndex = 3 }), "Name")
		local step = if side then (w - words) / n else 1.05 * px
		for i = 1, n do
			local f = UITheme.frame(into, { Name = "After" .. i, Transparency = 1, Size = UDim2.fromScale(px / w, px / h), Position = UDim2.fromScale((words + (i - 0.5) * step) / w, if side then 0.5 * px / h + 0.02 else 0.5), ZIndex = 3 })
			local t = cell(f, "Tile", "tree_nodes", nil, 1)
			t.Size = UDim2.fromScale(TILE * 0.94, TILE * 0.94)
			local v = if side then style(Kit.text(into, { Name = "Value" .. i, Text = "", Rect = { (words + (i - 0.5) * step) / w, 0.8, 0.96 * step / w, 0.27 }, Stroke = 0.13, ZIndex = 4 }), "Name") else nil
			after[i] = { F = f, Tile = t, Value = v }
		end
	end
	local function paintThen(lv)
		local list = ShopConfig.UpNext(shownLevels(lv), penFull(lv), #after + 1)
		thenF.Visible = introDone and list[2] ~= nil
		local keys = {}
		for i = 2, #list do
			keys[i - 1] = list[i].Key
		end
		tree:SetAttribute("Then", table.concat(keys, ","))
		for i, a in after do
			local q = list[i + 1]
			a.F.Visible = q ~= nil
			if a.Value then
				a.Value.Text = if q then Kit.Upgrade(q.Key, q.Now, q.After).After else ""
			end
			if q and a.Key ~= q.Key then
				a.Key = q.Key
				local w = twig[q.Key]
				aim(a.Tile, NODES["tile_" .. w.Def.Art], false)
				if a.Icon then
					a.Icon:Destroy()
				end
				a.Icon = UITheme.icon(a.F, w.Ladder.Icon, { Name = "Icon", Size = UDim2.fromScale(0.7, 0.7), Position = UDim2.fromScale(0.5, 0.46), ZIndex = 2 })
			end
		end
	end

	local money = moneyPill(d, bag)
	local grownPill = treePill(d, bag, money)

	------------------------------------------------------------------------------------------------------ painting
	local detail = true -- the medallions' words show (off zoomed out: onView)
	local hov = nil -- { W, L }: the node under the mouse
	local function sizeNode(w, lvl, secs)
		local node = w.Nodes[lvl]
		local to = sz(node.Size * (if hov and hov.W == w and hov.L == lvl then 1.25 else 1)) -- (under the mouse)
		if secs and not calm() then
			TweenService:Create(node.Holder, TweenInfo.new(secs, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = to }):Play()
		else
			node.Holder.Size = to
		end
	end
	-- state: "owned", "next" (the big tile stands for it), "later" or "crown" (a maxed top)
	local function paintNode(w, lvl, state)
		local node, nd = w.Nodes[lvl], w.L[lvl]
		local awake = introDone or lvl <= (w.Reveal or 0) -- the opening wakes the levels one by one
		node.Holder.Visible = awake and state ~= "next"
		if node.State == state then
			return
		end
		local was = node.State
		node.State = state
		node.Holder:SetAttribute("State", state)
		local crowned, lit = state == "crown", state == "owned"
		aim(node.Gem, NODES[if node.Tile then "tile_" .. (if crowned then "gold" elseif lit then w.Def.Art else "locked") else w.Def.Token .. (if lit then "" else "_locked")], false)
		node.Gem.ImageTransparency = if crowned or lit then 0 else 0.38 -- quiet: a promise, only the next one speaks
		if node.Icon then
			node.Icon.ImageTransparency = if lit then 0 else 0.5
			node.Icon.Visible = not crowned
		end
		if crowned and not node.Star then
			node.Star = UITheme.icon(node.Body, "icon_star", { Name = "Star", Size = UDim2.fromScale(0.7, 0.7), Position = UDim2.fromScale(0.5, 0.45), ZIndex = 2 })
		end
		if node.Star then
			node.Star.Visible = crowned
		end
		node.Size = nd.S * (if crowned or lit then 1 elseif nd.Big then U.LaterBig else U.LaterSmall)
		sizeNode(w, lvl, nil)
		if was and introDone and (crowned or lit) then
			UITheme.pop(node.Holder, 1.5, 0.3) -- the big tile has shrunk into it
		end
	end

	-- an upgrade's leaves: a heap is small and half see-through until its level is bought, then it springs to its full size and colour
	local function paintCrown(w)
		local all = w.Grown or math.huge
		for _, h in w.Crown do
			local seen, full = h.I <= all, w.Show >= h.At
			if h.L.Visible ~= seen then
				h.L.Visible = seen
				if seen then
					UITheme.pop(h.L, 0.3, 0.45)
				end
			end
			if h.Full ~= full then
				local wide = h.W * (if full then 1 else h.Small)
				local to = { Size = sz(wide, wide * 0.6), ImageTransparency = if full then 0 else 0.5 }
				if h.Full == nil or calm() then
					h.L.Size, h.L.ImageTransparency = to.Size, to.ImageTransparency
				else
					TweenService:Create(h.L, TweenInfo.new(0.6, Enum.EasingStyle.Back, Enum.EasingDirection.Out), to):Play()
				end
				h.Full = full
			end
		end
	end

	-- a medallion's words: what the player has now. A buy's light changes them as it passes (Told: until the server's own number is here)
	local function paintHead(w)
		local key, told = w.Def.Key, w.Told
		if w.Fly > 0 then
			return
		end
		if told and (os.clock() > told.Until or Kit.Num("PenPerSec") ~= told.Money) then
			w.Told, told = nil, nil
		end
		local up = Kit.Upgrade(key, w.Ladder.Values[w.Show + 1])
		w.Head.ChipText.Text = if up.Full then "FULL" elseif told then told.Text else up.Now
		w.Head.ChipText.TextColor3 = if up.Full then rgb(255, 226, 90) else C.White
		local gold = w.Show >= w.Max
		if w.Head.Gold ~= gold then
			w.Head.Gold = gold
			aim(w.Head.Medal, NODES["tile_" .. (if gold then "gold" else w.Def.Art)], false)
		end
	end

	local function paintLadder(w, lv)
		local show, mine = owned(w.Def.Key, lv), w.Def.Key == goalKey
		if w.Def.Key == "Space" and penFull(lv) then -- the sections have filled his pen: there is nothing left to buy on this bough
			show = w.Max
		end
		w.Show = show
		for lvl = 1, w.Max do
			local big = if held then held.Key == w.Def.Key and held.Level == lvl else mine and lvl == show + 1
			paintNode(w, lvl, if big then "next" elseif lvl <= show then (if lvl == w.Max then "crown" else "owned") else "later")
		end
		w.On = if show > 0 then w.L[show].I else 0
		paintCrown(w)
		paintHead(w)
	end

	-- the big tile and its price: on the next level, or for a moment on the one just bought
	local function paintNext(cash)
		local key, lvl = if held then held.Key else goalKey, if held then held.Level else goalLvl
		nextF.Visible = introDone and key ~= nil
		local cost = goalKey and twig[goalKey].Ladder.Costs[goalLvl]
		price.Visible = nextF.Visible and not held
		nextHit.Visible, priceHit.Visible = price.Visible, price.Visible
		if not key then
			spot = nil
			tree:SetAttribute("Next", "")
			return
		end
		if not (spot and spot.Key == key and spot.Level == lvl) then
			local from = if spot and nextF.Visible and not calm() then spot.P else nil
			local was = spot and spot.Key
			spot = findSpot(key, lvl)
			if was ~= key then
				local w = twig[key]
				aim(nextGem, NODES["tile_" .. w.Def.Art], false)
				if nextIcon then
					nextIcon:Destroy()
				end
				nextIcon = UITheme.icon(nextBody, w.Ladder.Icon, { Name = "Icon", Size = UDim2.fromScale(0.68, 0.68), Position = UDim2.fromScale(0.5, 0.45), ZIndex = 3 })
			end
			if from then -- the frame travels to the next bough
				local here = spot
				here.From, here.G = from, 0
				UITheme.animate(nextF, 0.32, function(k)
					here.G = k
					if spot == here then
						placeNext()
					end
				end)
				UITheme.pop(price, 0.2, 0.4)
			end
			placeNext()
		end
		if not held then
			local can = cash >= cost
			price.Name, price.Label.Text = "Price" .. key, cashText(cost)
			if priceKind ~= (if can then "Lime" else "Red") then
				paintPrice(if can then "Lime" else "Red")
			end
			spot.Can = can
			tree:SetAttribute("Next", string.format("%s:%d %s", key, lvl, cashText(cost)))
		end
		tree:SetAttribute("Held", held ~= nil)
	end

	local cardKey = nil
	local function cardPicture(art, pic)
		if cardKey ~= pic then
			cardKey = pic
			aim(tile, NODES["tile_" .. art], false)
			if icon then
				icon:Destroy()
			end
			icon = UITheme.icon(tileRow, pic, { Name = "Icon", Size = UDim2.fromScale(0.68, 0.68), Position = UDim2.fromScale(0.5, 0.46), ZIndex = 5 })
		end
	end
	local function setCard(name, now, gets, line, warn)
		nameText.Text, nowText.Text, afterText.Text, lineText.Text = name, now or "", gets, line
		arrowText.Visible = now ~= nil
		lineText.TextColor3 = if warn then rgb(255, 226, 90) else C.White
		placeChange()
	end
	local function paintCard(cash)
		if held then
			local o = held.Offer
			cardPicture(twig[held.Key].Def.Art, o.Icon)
			setCard(o.Name, nil, o.After, o.Line)
			setBuy("YOURS!", "Gold")
		elseif goalKey then
			local l = twig[goalKey].Ladder
			local o, cost = Kit.Upgrade(goalKey, l.Values[goalLvl], l.Values[goalLvl + 1]), l.Costs[goalLvl]
			cardPicture(twig[goalKey].Def.Art, o.Icon)
			if cash >= cost then
				setCard(o.Name, o.Now, o.After, o.Line, o.Full)
				setBuy("BUY " .. cashText(cost), "Lime")
			else
				setCard(o.Name, o.Now, o.After, "Fly to get more money!", true)
				setBuy(cashText(cash) .. " / " .. cashText(cost), "Night", cash / cost)
			end
		else -- every level is bought
			cardPicture("gold", "icon_star")
			setCard("SKY TREE", nil, allLevels(TW) .. "/" .. allLevels(TW), "Your tree is all grown!")
			setBuy("MAX!", "Gold")
		end
		if cardRays then
			cardRays.ImageTransparency = if held or not goalKey then 0.35 else 0.7
		end
	end

	-- how many levels there are; a buy counts from the moment its light is in the heart
	local function count()
		local lit = 0
		for _, t in TW do
			lit += twig[t.Key].Show - twig[t.Key].Fly
		end
		grownPill.Set(lit, allLevels(TW))
		tree:SetAttribute("Bought", lit)
	end

	local paintTip -- forward
	local function refresh()
		if not alive then
			return
		end
		local lv, cash = lvNow(), Kit.Num("Stardust", 0)
		if not held then
			local key, lvl = ShopConfig.NextUpgrade(shownLevels(lv), penFull(lv))
			goalKey, goalLvl = key, lvl
			paintThen(lv)
		end
		for _, t in TW do
			paintLadder(twig[t.Key], lv)
		end
		count()
		paintNext(cash)
		paintCard(cash)
		money.Set(cash)
		paintTip()
	end

	------------------------------------------------------------------------------------------------------ motion
	local tapAt -- forward
	do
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
		-- C3: a buy's light runs from its level down its bough into the heart, faster and faster. passed() as it goes by the medallion
		local function travel(w, level, passed)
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
				if passed and i <= w.Path.Head then
					passed()
					passed = nil
				end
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

		-- C2: the bought level blooms (a pop, a ring, rays, feathers, a small shake)
		local function bloom(w, level)
			local p, big = spot and spot.P or w.L[level].P, U.Next * (grown(view.Z))
			UITheme.pop(nextBody, 0.7, 0.4)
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
				ring.Position = at(p)
				ring.SizeConstraint = Enum.SizeConstraint.RelativeYY
				ring.Size = UDim2.fromScale(big / CH, big / CH)
				ring.ZIndex = Z.Fx
				ring.Parent = canvas
				TweenService:Create(ring, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(big * 2.4 / CH, big * 2.4 / CH), ImageTransparency = 1 }):Play()
				task.delay(0.5, function()
					ring:Destroy()
				end)
			end
			burstRays(p, big * 2.4, 1.1)
			-- the feathers size themselves to their layer: a 16-unit square round the node keeps them as big as on v2's tree;
			-- they puff out from behind the level
			local fl = UITheme.frame(canvas, { Name = "Feathers", Transparency = 1, Size = sz(16), Position = at(p), ZIndex = Z.Halo })
			Kit.feathers(fl, UDim2.fromScale(0.5, 0.5), w.Tone.Pair[1]:Lerp(w.Tone.Pair[2], 0.5), 7, Z.Fx)
			task.delay(1.8, function()
				fl:Destroy()
			end)
			shake(tree, tree.Position, 0.003, 0.25)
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

		-- the first of "Then" flies over to the card's picture
		local function flyOver()
			local a = after[1]
			if calm() or not a.F.Visible or not thenF.Visible then
				return
			end
			local own, from, to = body.AbsoluteSize, a.F.AbsolutePosition + a.F.AbsoluteSize / 2 - body.AbsolutePosition, tileRow.AbsolutePosition + tileRow.AbsoluteSize / 2 - body.AbsolutePosition
			if own.X <= 0 or own.Y <= 0 then
				return
			end
			local w, size0, size1 = twig[a.Key], a.F.AbsoluteSize.Y, tileRow.AbsoluteSize.Y
			local f = bleed(UITheme.frame(body, { Name = "FlyOver", Transparency = 1, ZIndex = z0 + 30 }))
			cell(f, "Tile", "tree_nodes", NODES["tile_" .. w.Def.Art], 1).Size = UDim2.fromScale(TILE, TILE)
			UITheme.icon(f, w.Ladder.Icon, { Name = "Icon", Size = UDim2.fromScale(0.68, 0.68), Position = UDim2.fromScale(0.5, 0.46), ZIndex = 2 })
			UITheme.animate(f, 0.26, function(k)
				local e = ease(k)
				local p, h = from:Lerp(to, e), size0 + (size1 - size0) * e
				f.Position, f.Size = UDim2.fromScale(p.X / own.X, p.Y / own.Y), UDim2.fromScale(h / own.X, h / own.Y)
				if k >= 1 then
					f:Destroy()
				end
			end)
		end

		-- one buy, shown for HOLD seconds: the tile fills with light, its level's leaves spring out, the card says YOURS! and counts up, a light
		-- runs down past the medallion, whose number jumps, into the heart, which beats. Then the frame goes on to the next level
		local function playBuy(key, level, offer)
			local w, still = twig[key], calm()
			held = { Key = key, Level = level, Offer = offer }
			w.Fly += if still then 0 else 1
			refresh()
			local function release()
				if not alive or not held then
					return
				end
				if not still and goalKey then
					flyOver()
				end
				held = nil
				refresh()
				if not still then
					UITheme.pop(tileRow, 0.7, 0.35)
					once("RevealPop", 0.3, { Volume = 0.3 })
				end
				if spot then
					keepInView(spot.Near.P, spot.Near.Pill)
				end
			end
			task.delay(HOLD, release)
			nextFlash.BackgroundTransparency = 0.3
			TweenService:Create(nextFlash, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { BackgroundTransparency = 1 }):Play()
			if still then
				return
			end
			bloom(w, level)
			UITheme.pop(btnHolder, 0.86, 0.3)
			UITheme.animate(afterText, 0.45, function(k)
				if held and held.Offer == offer then
					afterText.Text = if k >= 1 then offer.After else offer.Count(ease(k))
				end
			end)
			UITheme.pop(afterText, 0.7, 0.4)
			task.delay(0.42, function()
				if alive then
					once("CoinGain", 0.3, { Volume = 0.35 })
				end
			end)
			task.spawn(function()
				once("DiveWhoosh", 0.35, { Volume = 0.3, Pitch = 1.35 })
				travel(w, level, function()
					w.Fly -= 1
					w.Told = { Text = offer.After, Until = os.clock() + 2, Money = Kit.Num("PenPerSec") }
					paintHead(w)
					w.Fly += 1
					UITheme.pop(w.Head.Holder, 0.7, 0.4)
				end)
				if not alive then
					return
				end
				w.Fly -= 1
				UITheme.pop(hubF, 0.8, 0.4)
				if hubLight then
					hubLight.ImageColor3, hubLight.ImageTransparency = w.Tone.Pair[1]:Lerp(w.Tone.Pair[2], 0.35), 0
					TweenService:Create(hubLight, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { ImageTransparency = 1 }):Play()
				end
				once("Heartbeat", 0.35, { Volume = 0.6 })
				count()
				grownPill.Pop()
				if level >= w.Max then
					crownTwig(w)
				end
			end)
		end

		------------------------------------------------------------------------------------------------------ buying
		-- a press on the next level, its price or the button buys it (owner, 2026-12-22: "Make buying in the skill tree much easier"). None
		-- counts while one is on its way to the server or shown: a quick second one bought an upgrade he had not seen yet
		local asked = nil -- { Key, Offer }: the buy on its way
		local function refuse() -- no: the tile, its price and the button shake, and a red light says it without motion
			if spot then
				shake(nextBody, UDim2.fromScale(0.5, 0.5), 0.1, 0.3)
				shake(price, at(spot.Q), 0.16 / CW, 0.3)
				flash(spot.P, spot.R * 3, rgb(255, 36, 84))
			end
			shake(btnHolder, btnAt, 0.02, 0.3)
		end
		press = function()
			if not introDone or held or asked or not goalKey or testLv then -- (testLv: its levels are made up)
				return
			end
			local l = twig[goalKey].Ladder
			if Kit.Num("Stardust", 0) < l.Costs[goalLvl] then
				once("UIError", 0.25)
				refuse()
				return
			end
			UITheme.pop(nextBody, 0.84, 0.22) -- yes, in the same frame. What was bought shows as soon as the server has said so
			UITheme.pop(price, 0.88, 0.22)
			UITheme.pop(btnHolder, 0.86, 0.3)
			once("UIClick", 0.05, { Pitch = 1.15 })
			quietUntil = os.clock() + 6 -- HUDController: no toast or screen flash for this buy
			local ask = { Key = goalKey, Offer = Kit.Upgrade(goalKey, l.Values[goalLvl], l.Values[goalLvl + 1]) }
			asked = ask
			task.delay(5, function() -- no answer: the next press asks again
				if asked == ask then
					asked = nil
				end
			end)
			Kit.HubAction("BuyLevel", { Key = goalKey })
		end
		lead = function() -- a press anywhere else shows where the next level is
			if held or not spot then
				return
			end
			UITheme.pop(nextBody, 0.7, 0.35)
			UITheme.pop(price, 0.8, 0.35)
			once("UIClick", 0.05)
			keepInView(spot.P, spot.Q)
		end

		-- a tap on the tree (f: viewport px, n0: the picks there were when it began; a button's own event may come before this or after it)
		tapAt = function(f, n0)
			n0 = n0 or picks
			task.delay(0.1, function()
				if not alive or picks ~= n0 then
					return
				end
				if onNext(fromView(f)) then
					press()
				else
					lead()
				end
			end)
		end

		local st = Kit.State()
		if st and st.Signals and st.Signals.HubActionResult then
			bag.add(st.Signals.HubActionResult:Connect(function(action, ok, info)
				if action ~= "BuyLevel" or not alive then
					return
				end
				local ask = asked
				if not ask then
					return -- a buy made elsewhere: the watch repaints it
				end
				if not ok then
					asked = nil
					refresh()
					refuse() -- (AudioController has played its sound)
				elseif type(info) == "table" and info.Key == ask.Key then
					asked = nil
					local level = tonumber(info.Level) or 0
					known[ask.Key] = math.max(known[ask.Key] or 0, level)
					playBuy(ask.Key, level, ask.Offer)
				end
			end))
		end
	end
	Kit.watch(bag, { "Levels" }, { "Stardust", "MaxPedestals", "PenPerSec", "LuckShown", "PetCount", "BagCapacity" }, refresh)

	------------------------------------------------------------------------------------------------ what the zoom shows
	local function inside(p) -- a screen point over the tree's viewport
		local a, s = tree.AbsolutePosition, tree.AbsoluteSize
		return p.X >= a.X and p.Y >= a.Y and p.X <= a.X + s.X and p.Y <= a.Y + s.Y
	end
	local function toLocal(p) -- a screen point in the viewport's own px (Vw x Vh, which the view works in)
		local a, s = tree.AbsolutePosition, tree.AbsoluteSize
		return Vector2.new((p.X - a.X) * Vw / math.max(s.X, 1), (p.Y - a.Y) * Vh / math.max(s.Y, 1))
	end
	-- zoomed out under 25 px a unit the medallions' names and numbers go, too small to read: a phone's whole tree shows their pictures
	local function setDetail(on)
		detail = on
		for _, t in TW do
			local w = twig[t.Key]
			if w.Head.Holder.Visible then -- (the opening pops the plates with their medallions)
				w.Plate.Visible = on
			end
			w.Head.Chip.Visible = on
			w.Head.Icon.Position, w.Head.Icon.Size = UDim2.fromScale(0.5, if on then 0.42 else 0.46), if on then UDim2.fromScale(0.66, 0.66) else UDim2.fromScale(0.74, 0.74)
		end
	end

	------------------------------------------------------------------------------------------------ hover (a mouse)
	-- v4: the node under the mouse lifts off a soft shadow, a small card beside it shows its name, its price (or YOURS) and what it
	-- changes, and the path from the heart to it lights up: gold lights along its bough, and its medallion. The next level only grows a
	-- little: the big card says it all. Touch has no hover.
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
	-- beside the node, inside the viewport, and clear of the next level and its price. It keeps its side for as long as that is clear
	local function placeTip()
		local w, px = hov.W, u * view.Z
		local v, r = toView(w.L[hov.L].P), w.L[hov.L].S * px * 0.8 + 12
		local tw, th = math.min(250, Vw * 0.45), math.min(104, Vh * 0.34)
		local x0, y0 = tw / 2 + 8, th / 2 + 8
		local clear = {} -- { its middle (px), half its width, half its height }
		if spot and nextF.Visible then
			clear[1] = { toView(spot.P), spot.R * px + 6, spot.R * px + 6 }
			clear[2] = { toView(spot.Q), spot.PW * px / 2 + 6, spot.PH * px / 2 + 6 }
		end
		local x, y, least, best = 0, 0, math.huge, nil
		local function try(q, far)
			local qx, qy = v.X + q[1] * (r + far + tw / 2), v.Y + q[2] * (r + far + th / 2)
			if q[2] == 0 then
				qy = math.clamp(qy, y0, math.max(y0, Vh - y0))
			end
			local bad = if qx < x0 or qx > Vw - x0 or qy < y0 or qy > Vh - y0 then 5 else 0
			for _, c in clear do
				if math.abs(qx - c[1].X) < tw / 2 + c[2] and math.abs(qy - c[1].Y) < th / 2 + c[3] then
					bad += 1
				end
			end
			if bad < least then
				x, y, least, best = qx, qy, bad, q
			end
		end
		for _, far in { 0, 24, 48, 90 } do
			for _, q in { hov.Side or { 1, 0 }, { 1, 0 }, { -1, 0 }, { 1, -1 }, { -1, -1 }, { 1, 1 }, { -1, 1 }, { 0, 1 }, { 0, -1 } } do
				if least > 0 then
					try(q, far)
				end
			end
		end
		hov.Side = best
		tip.Size = UDim2.fromScale(tw / Vw, th / Vh)
		tip.Position = UDim2.fromScale(math.clamp(x, x0, math.max(x0, Vw - x0)) / Vw, math.clamp(y, y0, math.max(y0, Vh - y0)) / Vh)
	end
	paintTip = function() -- its words, and what they say after a buy
		if not hov or not tip.Visible then
			return
		end
		local w, lvl = hov.W, hov.L
		local cost, have = w.Ladder.Costs[lvl], w.Show
		local o = Kit.Upgrade(w.Def.Key, w.Ladder.Values[lvl], w.Ladder.Values[lvl + 1])
		tipName.Text = o.Name
		tipCost.Text = if lvl <= have then "YOURS" else cashText(cost)
		style(tipCost, if lvl <= have then "Cyan" elseif Kit.Num("Stardust", 0) >= cost then "Cash" else "Odds")
		tipValue.Text = o.Now .. " \u{2192} " .. o.After
		placeTip()
	end
	local trail = {} -- the gold lights of that path
	local function lightPath(w, last) -- as far as the point `last` of w's bough; w nil: none
		local n = if w then math.floor((last - 20) / 6) else 0 -- (the first two units lie under the heart)
		for i = 1, math.max(n, #trail) do
			local l = trail[i]
			if not l then
				l = bleed(cell(boughs, "Path", "tree_parts", PARTS.light, 1))
				l.ImageColor3 = rgb(255, 228, 110)
				trail[i] = l
			end
			l.Visible = i <= n
			if i <= n then
				local j = 20 + 6 * i
				local d = w.Path.D[j]
				l.Size, l.Position, l.Rotation = sz(2.6, 1.7), at(w.Path.P[j]), math.deg(math.atan2(d.Y, d.X))
			end
		end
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
			node.Holder.ZIndex = if y < 0.5 then Z.Fx else Z.Node -- up: over its neighbours as it grows
			sizeNode(o.W, o.L, 0.16)
		end
		local was = hov
		hov = if w and lvl and w.Nodes[lvl].State ~= "next" then { W = w, L = lvl, Side = was and was.Side } else nil
		w = hov and w
		if was then
			lift(was, 0.5)
		end
		lightPath(w, hov and w.L[lvl].I)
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
			paintTip()
		end
	end
	local over = false -- the mouse is on the next level
	local function hoverAt(p) -- p: the mouse in screen px (nil = gone)
		local t = if p and not d.Touch and introDone and inside(p) then fromView(toLocal(p)) else nil
		local on = t ~= nil and not held and onNext(t)
		if on ~= over then
			over = on
			TweenService:Create(nextBody, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = if on then UDim2.fromScale(1.07, 1.07) else UDim2.fromScale(1, 1) }):Play()
		end
		if not t or on then
			setHover(nil)
			return
		end
		local bw, bl, bd = nil, nil, math.huge
		for _, tt in TW do
			local w = twig[tt.Key]
			for lvl, nd in w.L do
				local dd = (nd.P - t).Magnitude
				if dd <= nd.S / 2 + 0.06 and dd < bd then -- (as big as a bought one: a bud is small)
					bw, bl, bd = w, lvl, dd
				end
			end
		end
		setHover(bw, bl)
	end

	------------------------------------------------------------------------------------------------ the view's button
	-- the whole tree, or the next level close by: one TSR button in the top bar beside the X; 46 px on touch, at least 44 on a PC. (v14: plus and
	-- minus went. Beside the money a plus read as "more money"; the wheel and a pinch zoom.) Its glyph is white bars over the button's ink
	do
		local tabs, tabsPx = d.TabsArea, d.Tabs
		if tabs and tabsPx and tabsPx.W and tabsPx.H then
			local tw, th = tabsPx.W, tabsPx.H
			local bpx = if d.Touch then UITheme.TOUCH_PX else math.clamp(th * 0.9, 44, 60)
			local ink, LY = UITheme.tsrButtonPal("Sky")[3], UITheme.LABEL_Y
			local b, holder = Kit.button(tabs, { Name = "ZoomFit", Text = "", Kind = "Sky", TSR = true, Rect = { (tw - math.max(10, tw * 0.03) - bpx / 2) / tw, 0.5, bpx / tw, bpx / th }, ZIndex = tabs.ZIndex + 2, OnActivated = function()
				picks += 1 -- (a press that starts over the tree's top edge is no tap on the tree)
				if view.Z < 1.02 and spot then
					glideTo(spot.Near.P, NEAR, 0.35)
				else
					fitAll(0.35)
				end
			end })
			bag.add(function()
				holder:Destroy()
			end)
			for pass = 1, 2 do -- four corner brackets: the ink under, the white over: one outline round bars that cross
				for j, c in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } } do
					local cx, cy, e = 0.5 + c[1] * 0.25, LY + c[2] * 0.25, if pass == 1 then 0.07 else 0
					for k, q in { { cx - c[1] * 0.035, cy, 0.19, 0.12 }, { cx, cy - c[2] * 0.035, 0.12, 0.19 } } do
						local f = UITheme.frame(b, { Name = (if pass == 1 then "Ink" else "Glyph") .. 2 * j + k, Color = if pass == 1 then ink else C.White, Size = UDim2.fromScale(q[3] + e, q[4] + e), Position = UDim2.fromScale(q[1], q[2]), ZIndex = b.ZIndex + 2 + pass })
						UITheme.corner(f, 0.5)
					end
				end
			end
		end
	end

	local sizedAt = nil
	onView = function()
		skyLean()
		local ppu = u * view.Z
		local want = ppu >= (if detail then 23.5 else 24.9)
		if want ~= detail then
			setDetail(want)
		end
		if view.Z ~= sizedAt then -- the medallions and the next level keep their least size
			sizedAt = view.Z
			local _, km = grown(view.Z)
			for _, t in TW do
				twig[t.Key].Head.Holder.Size = sz(U.Medal * km)
			end
			placeNext()
		end
		if hov then
			placeTip()
		end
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
	bag.add(UserInputService.WindowFocusReleased:Connect(function() -- a phone call: a finger's end may never come
		table.clear(fingers)
		drag = nil
	end))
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
	local clock = 0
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
	local function rise() -- the next level rises and falls with its price while it can be bought
		local can = spot ~= nil and spot.Can == true and not held
		local y = if can then RISE * (1 - math.cos(clock * 2.8)) else 0
		if y ~= rises then
			rises = y
			placeNext()
		end
	end
	local breeze = 0
	local function blow() -- a slow wind goes through the crowns from left to right; every other heap a step
		breeze = 1 - breeze
		for i = 1 + breeze, #heaps, 2 do
			local h = heaps[i]
			local s = math.sin(clock * 1.3 - h.X * 0.35)
			h.L.Position, h.L.Rotation = at(Vector2.new(h.X + 0.1 * s, h.Y)), h.Turn + 1.3 * s
		end
	end
	local lives = {} -- small life round the crowns, each again and again: five loose tufts that sail down from full heaps, seven fireflies
	for i = 1, 12 do
		local fly = i > 5
		local l = bleed(cell(wood, if fly then "Firefly" else "Petal", Art.trunk.Sheet, if fly then Art.firefly else Art.petal, 3 * 10 ^ 6))
		l.Size, l.Visible = sz(if fly then 0.8 else 1), false
		lives[i] = { L = l, Fly = fly, T = i * 0.37 % 1 }
	end
	local function live(dt)
		for i, p in lives do
			p.T += dt / 6
			if p.T >= 1 then -- its next round, at another heap
				local w = twig[TW[math.random(#TW)].Key]
				local h = w.Crown[math.random(#w.Crown)]
				p.T = 0
				p.From = if introDone and (p.Fly or h.Full) then Vector2.new(h.X + math.random() * 3 - 1.5, h.Y) else nil
				p.L.Visible = p.From ~= nil
				if not p.Fly then
					p.L.ImageColor3 = w.Tone.Pair[1]:Lerp(w.Tone.Pair[2], 0.2)
				end
			end
			if p.From then
				local s = p.T * 8 + i
				local seen = math.min(1, 5 * p.T, 5 - 5 * p.T)
				if p.Fly then
					p.L.Position, p.L.ImageTransparency = at(p.From + Vector2.new(1.3 * math.sin(s * 0.7), 0.7 * math.cos(s) - 0.8 * p.T)), 1 - seen * (0.6 + 0.4 * math.sin(3 * s))
				else
					p.L.Position, p.L.Rotation = at(p.From + Vector2.new(0.6 * math.sin(s), 1 + 4.5 * p.T)), 14 * math.sin(s + 1)
					p.L.ImageTransparency = 1 - seen
				end
			end
		end
	end
	local owed = 0
	bag.add(RunService.RenderStepped:Connect(function(dt)
		if not alive then
			return
		end
		step(dt)
		money.Fit(dt)
		grownPill.Fit()
		owed = if calm() then 0 else owed + dt
		if owed > (if UITheme.Motion.low then 0.045 else 0) then -- (low: Performance Mode)
			clock += owed
			sparks()
			rise()
			blow()
			live(owed)
			owed = 0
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
			view.Z = math.clamp(z0 * (1 + 0.4 * math.sin(s * math.pi * 4)), 1, Z_MAX)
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
	-- a gamepad's selection pulls the next level into view
	bag.add(GuiService:GetPropertyChangedSignal("SelectedObject"):Connect(function()
		if alive and spot and GuiService.SelectedObject == nextHit then
			keepInView(spot.P, spot.Q)
		end
	end))

	if RunService:IsStudio() then
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeBuy"):Connect(function()
			if (lp:GetAttribute("QASkyTreeBuy") or "") ~= "" then
				press()
			end
		end))
		-- "<Key>:<level>": glide there, close by; "all": the whole tree
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeFocus"):Connect(function()
			local v = tostring(lp:GetAttribute("QASkyTreeFocus"))
			local key, lvl = string.match(v, "^(%w+):(%d+)$")
			local nd = key and twig[key] and twig[key].L[tonumber(lvl)]
			if v == "all" then
				fitAll(0.3)
			elseif nd then
				glideTo(nd.P, NEAR, 0.3)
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
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeTest"):Connect(function()
			readTest()
			refresh()
		end))
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeBench"):Connect(function()
			if lp:GetAttribute("QASkyTreeBench") then
				bench()
			end
		end))
	end

	------------------------------------------------------------------------------------------------------ opening
	refresh()
	fitAll() -- every screen opens on the whole tree

	task.delay(1, function() -- once the window has come in
		if alive then
			heartAt = (tree.AbsolutePosition + GuiService:GetGuiInset() + Vector2.new(Vw / 2, Vh - Bx[4] * u)) / workspace.CurrentCamera.ViewportSize
		end
	end)

	if not introDone then
		-- Part B: only the heart is there, over the islands and the clouds: no trunk, no boughs yet
		for _, t in TW do
			local w = twig[t.Key]
			w.Head.Holder.Visible = false
			w.Plate.Visible = false
			w.Reveal, w.Grown = 0, 0
			w.Bough.Visible = false
		end
		refresh()
		local trunkAt, down = trunk.Position, 12.4 / CH -- so far down it is under the window's foot
		trunk.Position = trunkAt + UDim2.fromScale(0, down)
		card.Holder.Visible = false
		local function wake(w) -- a bough springs out of the trunk; its medallion, then its levels and leaves pop along it
			task.spawn(function()
				local P, t0, lvl, headOn = w.Path.P, os.clock(), 0, false
				local secs = 0.4 + 0.0025 * #P
				local box = Art[shape][w.Def.Key].Box
				w.Bough.Visible = true
				while alive do
					local k = math.min((os.clock() - t0) / secs, 1)
					setPiece(w.Bough, box, P[1], TweenService:GetValue(math.min(k / 0.5, 1), Enum.EasingStyle.Back, Enum.EasingDirection.Out))
					w.Grown = #P * ease(math.max(k - 0.2, 0) / 0.8)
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
						paintLadder(w, lvNow())
						for i = was + 1, lvl do
							UITheme.pop(w.Nodes[i].Holder, 0.2, 0.22)
						end
					else
						paintCrown(w)
					end
					if k >= 1 then
						break
					end
					RunService.RenderStepped:Wait()
				end
				w.Grown = nil
				paintCrown(w)
			end)
		end
		task.spawn(function()
			-- B1 (0.5 s): the heart pops, the trunk comes up out of the clouds under it
			UITheme.pop(hubF, 0.3, 0.3)
			sfx("BodyThud", { Volume = 0.25, Pitch = 1.3 })
			UITheme.animate(trunk, 0.5, function(k)
				trunk.Position = trunkAt + UDim2.fromScale(0, down * (1 - ease(k)))
			end)
			task.wait(0.4)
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
			-- B3 (0.4 s): the card turns in like the Pets card; the next level with its price and "Then" wake with it
			btnHolder.Visible = false
			turnIn(card)
			sfx("DiveWhoosh", { Volume = 0.25, Pitch = 1.6 })
			introDone = true
			refresh()
			UITheme.pop(nextF, 0.3, 0.4)
			UITheme.pop(price, 0.3, 0.55)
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
	local short = Players.LocalPlayer:GetAttribute("QATreeVisit") ~= nil -- a test asks for a short one (Cine/TreeFilm)
		or (arrived or calm() or n > 0 and not FilmSpeed.Whole()) and not fresh() -- whole before his first level, and on some days
	if play({ Short = short }, screen) then
		arrived = true
	else
		screen()
	end
end

return SkyTreeScreen
