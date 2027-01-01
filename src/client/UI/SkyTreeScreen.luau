--!nocheck
-- SkyTreeScreen (Day 23, owner: "Make another hut similar to the wing upgrades thats basically a skill tree to upgrade there"): the screen of the
-- Sky Tree, the tree beside the Wing Shop (WorldConfig.Hub.SkyTree, Hub.luau buildSkyTree). The tree is presentation only: costs and effects are
-- ShopConfig's (the ladder "Luck"), a buy is HubAction "BuyLevel" { Key, Level }, which the server checks (HubServer).
-- 2027-01-01 (owner: "The pen upgrade aswell as tree upgrades are both like the same type of upgrades. is tehre a way to differentiate them so that
-- theyre both unique?" and "The upgrades for the pen and skill tree are wayy too often"): the tree is only luck for rarer pets now, one level for every
-- section ("8 upgrades is too low for the sky tree. make it like around the amount of regions we have"), each a star fruit on its one trunk, from the
-- foot to the top (SkyTreeLayout; the pictures: tools/art/tree_wood.py, tree_nodes.py). His are
-- bright in full leaves and twinkle, the next one is bigger, glows and has the only price there is, later ones are dark. No zoom, no drag: every
-- screen shows the whole tree. The card beside it says what he has, what he gets, and has the button. A press on the next star, on its price
-- or on the button buys; one anywhere else shows where the next one is.
--   A buy is held for HOLD seconds: the star fills with light, its leaves spring out, the card says YOURS! and counts up, and a light runs up the
--   trunk to the next star, which wakes. The last one turns the tree's sign gold.
--   Reduced Motion: nothing travels, sways or twinkles; the states change in place.
--   SkyTreeScreen.Arrive(ctx, open): the tree's prompt (WorldBillboards). It wakes as the hero walks up (Cine/TreeFilm: whole before his first level,
--   later 1.3 s), then the screen opens; where that film may not play it opens at once.
--   SkyTreeScreen.Quiet(): true for a few seconds after a buy here; HUDController then shows no toast and no screen flash for it.
-- Studio QA seams (tools/sky_tree_shots.py), LocalPlayer attributes: QASkyTreeBuy = any text presses BUY; QASkyTreeTest = "<level>" shows the tree
-- at that level (it buys nothing); QACineFresh = true makes the film play, and whole. Read only: the Tree's attributes Next ("Luck:3 $5K", "" when
-- all is bought), Bought (the level) and Held (true while a buy is shown); each star's attribute State.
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

local SkyTreeScreen = {}
-- the Pets screen's chassis: a TSR panel (the tree) and the tilted 3D card beside it, as tall as the window; on a phone the card stands inside
-- the panel, right of the tree (Side.Phone = false)
SkyTreeScreen.Window = { Look = "TSR", Size = { 0.97, 0.8 }, Side = { Aspect = Kit.CARD3D.Aspect, Phone = false } }

local KEY = "Luck"
local LADDER = ShopConfig.LadderByKey[KEY]
local MAX = #LADDER.Costs
local LINE = "You find rarer pets"

local C = UITheme.Colors
local rgb = Color3.fromRGB
local LIGHT, FULL = rgb(238, 210, 255), rgb(186, 84, 255) -- the star's light and its full colour
local DARK = rgb(70, 62, 130) -- the clover on a dark star
local GREEN = rgb(125, 255, 60) -- what an upgrade gives
local HOLD = 1.5 -- seconds a buy is shown before the next one can be bought
local PILL_PX, STAR_PX = 26, 46 -- the least the price is high and a star is wide on the screen (px), a star as far as there is room
local STAR = { his = { 0, 0, 320, 320 }, later = { 324, 0, 320, 320 } } -- tree_nodes (tools/art/tree_nodes.py)
local CELL = 320 / 291 -- how many times as wide as its star a cell is
local WOOD = { 0, 0, 1020, 578 } -- tree_trunk, the picture of Layout.Box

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

local function cashText(n)
	return "$" .. UITheme.fmtShort(n)
end

local function ease(u)
	return 1 - (1 - u) ^ 3
end

local function bleed(g) -- it runs past what clips it by design (the UI probe's rule)
	if g then
		g:SetAttribute("Bleed", true)
	end
	return g
end

-- one picture's cell { left, top, width, height }, or its mirror image
local function aim(img, rect, mirror)
	img.ImageRectOffset = Vector2.new(if mirror then rect[1] + rect[3] else rect[1], rect[2])
	img.ImageRectSize = Vector2.new(if mirror then -rect[3] else rect[3], rect[4])
end
local function cell(parent, name, sheet, rect, z) -- a picture that fills its parent: one piece of a sheet (rect nil: the whole image)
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

-- a star fruit in a frame as wide as the star: its clover and its times number. Set(state): "his", "next" or "later"
local function makeStar(parent, name, z)
	local f = UITheme.frame(parent, { Name = name, Transparency = 1, ZIndex = z })
	local body = UITheme.frame(f, { Name = "Body", Transparency = 1 })
	local gem = cell(body, "Star", "tree_nodes", nil, 1)
	gem.Size = UDim2.fromScale(CELL, CELL)
	local clover = cell(body, "Icon", LADDER.Icon, nil, 2)
	clover.Size, clover.Position = UDim2.fromScale(0.44, 0.44), UDim2.fromScale(0.5, 0.38)
	local times = style(UITheme.label(body, { Name = "Times", Text = "", Size = UDim2.fromScale(0.96, 0.43), Position = UDim2.fromScale(0.5, 0.72), ZIndex = 4, Stroke = 0.14, Glow = true }), "Name")
	return { Frame = f, Body = body, Times = times, Set = function(state)
		local lit = state ~= "later"
		aim(gem, if lit then STAR.his else STAR.later, false)
		clover.ImageColor3 = if lit then C.White else DARK
		times.TextColor3 = if lit then C.White else rgb(176, 170, 226)
		f:SetAttribute("State", state)
	end }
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
-- card: its light, a bank of clouds drifting along the foot, a loose feather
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

-- how much of the tree has grown, beside the money: a heap of leaves and "3/16". It turns gold at the end
local function treePill(d, bag, money)
	local pill = { Set = function() end, Fit = function() end }
	if not (d.TabsArea and d.Tabs and d.Tabs.W and d.Tabs.H) then
		return pill
	end
	local W, H = d.Tabs.W, d.Tabs.H * 0.92
	local w = 3.4 * H
	local f = Kit.slab(d.TabsArea, { Name = "SkyTreeCount", Rect = { 0.5, 0.5, w / W, 0.92 }, Pair = { rgb(168, 92, 246), rgb(96, 36, 190) }, Foot = false, Corner = 0.5, Light = 0.3, ZIndex = d.TabsArea.ZIndex + 1 })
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
local starAt = nil -- where the first star fruit stands on the screen, as shares of it: the film's last light goes there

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
	o.Mark = starAt -- before the window's first opening: measured on it at 16:9 and on a phone (ScreenManager's rule for a small one)
		or (if UserInputService.TouchEnabled and workspace.CurrentCamera.ViewportSize.Y < 600 then Vector2.new(0.446, 0.817) else Vector2.new(0.417, 0.787))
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
function SkyTreeScreen.Build(body, _args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local alive = true
	bag.add(function()
		alive = false
	end)
	local z0 = body.ZIndex
	local lp = Players.LocalPlayer
	task.spawn(fetch)

	------------------------------------------------------------------------------------- the window onto the tree
	-- It is the whole panel, not only ScreenManager's padded body: its sides and foot run to the panel's rim, its top to just under the X that
	-- hangs over the panel's corner (the title's lower half lies over the sky there). Px of the body (Dims), so the window's opening pop does not matter
	local bw, bh = math.max(d.W, 1), math.max(d.H, 1)
	local pad = math.max(0, ((d.PW or bw) - bw) / 2) -- ScreenManager's padding round the body
	local tsrBar = d.HH ~= nil and not d.Full
	local raise = if tsrBar then 0.64 * d.HH else 0 -- how far the TSR panel grows up under the title bar
	local RIM = math.max(5, 0.3 * 0.04 * math.min(d.PW or bw, (d.PH or bh) + raise) + 1) -- clear of the panel's bevel line and its round corners
	local topIn = if tsrBar then math.max(RIM, 0.48 * d.HH + 5) else RIM -- the X's foot (<= 0.96 of the bar, turned) + 2 px
	local x0, y0 = RIM - pad, topIn - raise - pad -- the window's top left corner on the body (px)
	local fullW = math.max(bw + 2 * (pad - RIM), 1)
	local Vh = math.max(bh + 2 * pad + raise - topIn - RIM, 1)
	local cardW = if api.Side then 0 else math.floor(0.8 * Vh) -- a phone's card
	local Vw = fullW - (if cardW > 0 then cardW + 8 else 0)
	local at0, size0 = UDim2.fromScale((x0 + Vw / 2) / bw, (y0 + Vh / 2) / bh), UDim2.fromScale(Vw / bw, Vh / bh)
	local sky = UITheme.frame(body, { Name = "Sky", Color = rgb(74, 150, 248), Size = size0, Position = at0, ZIndex = z0 })
	sky.ClipsDescendants = true
	local far = bleed(cell(sky, "Far", "tree_sky", nil, 1))
	far.ScaleType = Enum.ScaleType.Crop
	local tree = Instance.new("TextButton") -- a press on the bare tree leads to the next star, and never turns the camera behind the window
	tree.Name, tree.Text, tree.AutoButtonColor, tree.Selectable = "Tree", "", false, false
	tree.AnchorPoint, tree.Size, tree.Position = Vector2.new(0.5, 0.5), size0, at0
	tree.BackgroundTransparency, tree.BorderSizePixel, tree.ClipsDescendants, tree.ZIndex, tree.Parent = 1, 0, true, z0 + 1, body
	do -- the window has round corners, but what lies in it clips square: a rim in the panel's own colour covers the four corners
		local panel = body.Parent
		local w, panelH = d.PW or bw, (d.PH or bh) + raise
		local art = Kit.artLayer(panel, 0.04) -- the strip under the title is no bare violet: Settings' drifting feathers
		art.ZIndex = 0
		Kit.featherTile(art, w, panelH, 64)
		bleed(art:FindFirstChild("Pattern"))
		local panelGrad = panel:FindFirstChildOfClass("UIGradient")
		local function panelAt(y) -- the panel's colour y px below its top edge
			if not (panelGrad and panelGrad.Rotation == 90) then
				return UITheme.Look.Panel
			end
			local t, kp = math.clamp(y / panelH, 0, 1), panelGrad.Color.Keypoints
			for i = 1, #kp - 1 do
				if t <= kp[i + 1].Time then
					return kp[i].Value:Lerp(kp[i + 1].Value, (t - kp[i].Time) / math.max(kp[i + 1].Time - kp[i].Time, 1e-3))
				end
			end
			return kp[#kp].Value
		end
		local short, r = math.min(Vw, Vh), 1.4 * RIM
		local mask = UITheme.frame(body, { Name = "RimMask", Transparency = 1, Size = size0, Position = at0, ZIndex = z0 + 2 })
		UITheme.corner(mask, r / short)
		local wide = 0.42 * r + 1 -- as far as a square corner stands out of the round one
		local line = UITheme.stroke(mask, wide / short, C.White, Enum.ApplyStrokeMode.Border)
		pcall(function()
			line.BorderStrokePosition = Enum.BorderStrokePosition.Outer
		end)
		local g = Instance.new("UIGradient")
		g.Rotation, g.Color, g.Parent = 90, ColorSequence.new(panelAt(topIn - wide), panelAt(topIn + Vh + wide)), line
		local rim = UITheme.frame(body, { Name = "Rim", Transparency = 1, Size = size0, Position = at0, ZIndex = z0 + 3 })
		UITheme.corner(rim, r / short)
		UITheme.outline(rim, { Dark = Kit.TSR.Edge, LightAlpha = 0.6 })
		task.defer(function() -- ScreenManager pops a window's pieces one after another, but not one that is sized again: the tree, its sky and their rim come in as one
			tree.Size = size0
		end)
	end

	------------------------------------------------------------------------------------- the tree
	local B, U = Layout.Box, Layout.U
	local u = math.min(Vw / (B[3] - B[1]), Vh / (B[4] - B[2])) -- px a unit; the tree stands on the window's foot, in its middle
	local spread = math.clamp(Vw / u / (B[3] - B[1]), 1, 1.25) -- a phone's window is broad and low: the tree spreads its boughs, and its stars have room to be bigger
	local FRUITS = Layout.Fruits(spread)
	local function at(p)
		return UDim2.fromScale(0.5 + (p.X - (B[1] + B[3]) / 2) * u / Vw, 1 + (p.Y - B[4]) * u / Vh)
	end
	local function sz(w, h)
		return UDim2.fromScale(w * u / Vw, (h or w) * u / Vh)
	end
	local Z = { Leaves = 1, Wood = 30, Front = 31, Bank = 60, Halo = 61, Star = 62, Next = 64, Price = 65, Fx = 66 }
	local wood = bleed(cell(tree, "Wood", "tree_trunk", WOOD, Z.Wood))
	local woodAt = at(Vector2.new((B[1] + B[3]) / 2, (B[2] + B[4]) / 2))
	wood.Size, wood.Position = sz((B[3] - B[1]) * spread, B[4] - B[2]), woodAt
	local heaps = Layout.Crown(FRUITS)
	for i, h in heaps do
		local l = bleed(cell(tree, "Leaves" .. i, "tree_leaves", nil, if h.Front then Z.Front else Z.Leaves))
		aim(l, { h.Shape * 340, 0, 340, 204 }, h.Flip)
		l.Position, l.Rotation = at(Vector2.new(h.X, h.Y)), h.Turn
		h.L = l
	end
	do -- a bank of near clouds drifts along its foot
		local HIGH = 2.6
		local round = HIGH * 1024 / 256 -- the picture is four times as wide as high, and wraps
		local n, y = math.ceil(Vw / u / round) + 1, B[4] + 0.35
		local clouds = bleed(cell(tree, "Clouds", "ui_cloud_bank", nil, Z.Bank))
		tileBank(clouds, n)
		clouds.Size, clouds.Position = sz(n * round, HIGH), at(Vector2.new(round / 2, y))
		Kit.slide(clouds, 24, { Position = at(Vector2.new(-round / 2, y)) })
	end

	local wide = U.Fruit * math.clamp(STAR_PX / (U.Fruit * u), 1, 1 + 0.6 * (spread - 1)) -- a star of his
	local stars = {}
	for l, f in FRUITS do
		local s = makeStar(tree, "Star" .. l, Z.Star)
		s.Times.Text = Kit.Upgrade(KEY, l).Times
		s.Frame.Position = at(f.P)
		stars[l] = s
	end
	local glow = bleed(UITheme.glow(tree, at(Vector2.zero), sz(U.Next * 2.1), LIGHT, 0.95, Z.Halo)) -- the light the next star stands in
	local flash = bleed(UITheme.glow(tree, at(Vector2.zero), sz(U.Next * 2.4), C.White, 0, Z.Fx)) -- a bought one fills with light
	local twinkle = bleed(cell(tree, "Twinkle", "vfx_star4", nil, Z.Fx)) -- it goes from one of his stars to another
	twinkle.Visible = false
	local pillH = math.max(U.PillH, PILL_PX / u)
	local pillW = pillH * U.PillW / U.PillH
	local price = tag(tree, { Name = "Price", Kind = "Lime", Text = "", Size = sz(pillW, pillH), Corner = 0.42, LabelSize = UDim2.fromScale(0.86, 0.8), ZIndex = Z.Price, Visible = false })
	UITheme.stroke(price, 0.055, C.TextInk, Enum.ApplyStrokeMode.Border).ZIndex = 3

	local press, lead -- forward: a press that buys, and one that shows where the next star is
	local hit = Instance.new("TextButton") -- the next star and its price
	hit.Name, hit.Text, hit.BackgroundTransparency, hit.AutoButtonColor = "NextHit", "", 1, false
	hit.AnchorPoint, hit.ZIndex, hit.Visible, hit.Parent = Vector2.new(0.5, 0.5), Z.Fx + 2, false, tree
	hit.Activated:Connect(function()
		press()
	end)
	tree.Activated:Connect(function()
		lead()
	end)

	------------------------------------------------------------------------------------------------- the card
	-- beside the panel the Pets screen's tilted 3D stat card (Kit.card3D): every row turns with it (card.Row). A phone has a flat one inside the
	-- panel. From top to foot: the name, the star, what he has and what he gets, one line and the button
	local side, phone = api.Side, nil
	if not side then
		phone = UITheme.frame(body, { Name = "CardPlace", Transparency = 1, Size = UDim2.fromScale(cardW / bw, Vh / bh), Position = UDim2.fromScale((x0 + fullW - cardW / 2) / bw, (y0 + Vh / 2) / bh), ZIndex = z0 + 4 })
	end
	local card = if side then Kit.card3D(side, { Name = "Card", Rect = { 0.5, 0.5, 1, 1 }, ZIndex = side.ZIndex + 3 }) else flatCard(phone, z0 + 7)
	local hcPx = if side then math.max(card.Holder.AbsoluteSize.Y, d.SH) * Kit.CARD3D.H else Vh -- the face's height, and its width / height
	local ar = if side then Kit.CARD3D.W * Kit.CARD3D.Aspect / Kit.CARD3D.H else cardW / Vh
	card.Paint(Kit.slabSeq(Kit.TSR.Box, false), UITheme.Look.Wall)
	duskSky(card.Fill, 0.05, hcPx * ar, hcPx, 2.5, { { 0.13, 0.3, 0.13, -30 }, { 0.88, 0.2, 0.1, 40 }, { 0.9, 0.42, 0.08, 105 } })
	-- the rows' middles and heights, shares of the face
	local ROW = if side then { Name = { 0.085, 0.095 }, Tile = { 0.345, 0.38 }, Change = { 0.63, 0.11 }, Line = { 0.738, 0.05 }, Buy = { 0.895, 0.13 } }
		else { Name = { 0.085, 0.115 }, Tile = { 0.3, 0.3 }, Change = { 0.53, 0.15 }, Line = { 0.67, 0.13 }, Buy = { 0.868, math.max(0.2, 46 / hcPx) } }
	style(Kit.text(card.Row("NameRow", ROW.Name[1], ROW.Name[2], 0.9), { Name = "LadderName", Text = LADDER.Name, Rect = { 0.5, 0.5, 1, 1 }, Stroke = 0.14 }), "Name")
	local starRow = card.Row("StarRow", ROW.Tile[1], ROW.Tile[2], ROW.Tile[2] / ar)
	UITheme.rays(starRow, { Alpha = 0.3, Size = 1, Position = UDim2.fromScale(0.5, 0.5), Spin = 24, ZIndex = 2 })
	local cardStar = makeStar(starRow, "Star", 3)
	cardStar.Set("his")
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
	local lineText = style(Kit.text(card.Row("LineRow", ROW.Line[1], ROW.Line[2], 0.92), { Name = "Line", Text = "", Rect = { 0.5, 0.5, 1, 1 }, Stroke = 0.12, Body = true, MaxText = math.floor(if side then 0.045 * hcPx else math.max(16, 0.066 * hcPx)) }), "Name")
	lineText.Font = UITheme.Body
	local btn, btnHolder = Kit.button(card.Row("BuyRow", ROW.Buy[1], ROW.Buy[2], 0.92), { Name = "Buy", Text = "", Kind = "Lime", TSR = true, Rect = { 0.5, 0.5, 1, 1 }, OnActivated = function()
		press()
	end })
	local btnAt = btnHolder.Position
	-- with too little money the button is a tube that fills up to the price: a sheet of green that is clear right of its middle, moved
	local fill = UITheme.frame(btn, { Name = "Need", Color = rgb(116, 222, 12), ZIndex = btn.ZIndex + 1, Visible = false })
	UITheme.corner(fill, 0.26)
	local tube = Instance.new("UIGradient")
	tube.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.5, 0), NumberSequenceKeypoint.new(0.501, 1), NumberSequenceKeypoint.new(1, 1) })
	tube.Parent = fill
	local btnLabel = btn:FindFirstChild("Label")
	if btnLabel then
		btnLabel.ZIndex = math.max(btnLabel.ZIndex, fill.ZIndex + 1)
	end
	local function setBuy(text, kind, share) -- share: how much of the price he has (kind "Night")
		fill.Visible = kind == "Night"
		if kind == "Night" then
			tube.Offset = Vector2.new(math.clamp(share, 0, 1) - 0.5, 0)
			Kit.setButton(btn, text, "Slate")
			btn.UIGradient.Color = ColorSequence.new(rgb(52, 36, 112), rgb(30, 20, 78))
			btn:SetAttribute("Kind", "Night") -- (the next paint is a new one)
		else
			Kit.setButton(btn, text, kind)
		end
	end

	local money = moneyPill(d, bag)
	local grownPill = treePill(d, bag, money)

	------------------------------------------------------------------------------------------------------ painting
	local known = 0 -- the level the server confirmed, until the saved one catches up with it
	local held = nil -- the level of the buy that is shown
	local asked = nil -- the level of the buy that is on its way
	local goal, can = nil, false -- the next level (nil: he has them all), and whether he can pay it
	local shown = nil -- the level the tree stands at
	local function level()
		local test = RunService:IsStudio() and tonumber(lp:GetAttribute("QASkyTreeTest"))
		return test or math.max((select(2, ShopConfig.LadderValue(KEY, Kit.Profile().Levels))), known)
	end

	-- a star's state, and the leaves round it: small and half see-through until it is his, then they spring to their full size and colour
	local function paintTree(n)
		local first = shown == nil
		for l, s in stars do
			local state = if l <= n then "his" elseif l == n + 1 then "next" else "later"
			if s.State ~= state then
				s.State = state
				s.Set(state)
				local size = sz(if state == "next" then U.Next elseif state == "his" then wide else wide * 0.9)
				s.Frame.ZIndex = if state == "next" then Z.Next else Z.Star
				if first or calm() then
					s.Frame.Size = size
				else
					TweenService:Create(s.Frame, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = size }):Play()
				end
			end
		end
		for _, h in heaps do
			local full = h.At <= n
			if h.Full ~= full then
				h.Full = full
				local w = h.W * (if full then 1 else 0.58)
				local to = { Size = sz(w, w * 0.6), ImageTransparency = if full then 0 else 0.5 }
				if first or calm() then
					h.L.Size, h.L.ImageTransparency = to.Size, to.ImageTransparency
				else
					TweenService:Create(h.L, TweenInfo.new(0.7, Enum.EasingStyle.Back, Enum.EasingDirection.Out), to):Play()
				end
			end
		end
		shown = n
		grownPill.Set(n, MAX)
		tree:SetAttribute("Bought", n)
	end

	local function paintNext(cash)
		local open = goal ~= nil and not held
		price.Visible, hit.Visible = open, open
		if glow then
			glow.Visible = open
		end
		tree:SetAttribute("Held", held ~= nil)
		if not open then
			tree:SetAttribute("Next", "")
			return
		end
		local cost, p = LADDER.Costs[goal], FRUITS[goal].P
		can = cash >= cost
		price.Label.Text = cashText(cost)
		paintTag(price, if can then "Lime" else "Red")
		local q = Layout.Price(FRUITS, goal, pillW, pillH, wide / 2)
		price.Position = at(q)
		local left, right = math.min(p.X - U.Next / 2, q.X - pillW / 2), math.max(p.X + U.Next / 2, q.X + pillW / 2)
		local top, foot = math.min(p.Y - U.Next / 2, q.Y - pillH / 2), math.max(p.Y + U.Next / 2, q.Y + pillH / 2)
		hit.Position, hit.Size = at(Vector2.new((left + right) / 2, (top + foot) / 2)), sz(right - left, foot - top)
		if glow then
			glow.Position = at(p)
		end
		tree:SetAttribute("Next", string.format("%s:%d %s", KEY, goal, cashText(cost)))
	end

	local function setCard(now, gets, line, warn)
		nowText.Text, afterText.Text, lineText.Text = now or "", gets, line
		arrowText.Visible = now ~= nil
		cardStar.Times.Text = gets
		lineText.TextColor3 = if warn then rgb(255, 226, 90) else C.White
		placeChange()
	end
	local function paintCard(cash)
		if held then
			setCard(nil, Kit.Upgrade(KEY, held).Times, LINE)
			setBuy("YOURS!", "Gold")
		elseif goal then
			local cost, now, gets = LADDER.Costs[goal], Kit.Upgrade(KEY, goal - 1).Times, Kit.Upgrade(KEY, goal).Times
			if cash >= cost then
				setCard(now, gets, LINE)
				setBuy("BUY " .. cashText(cost), "Lime")
			else
				setCard(now, gets, "Fly to get more money!", true)
				setBuy(cashText(cash) .. " / " .. cashText(cost), "Night", cash / cost)
			end
		else
			setCard(nil, Kit.Upgrade(KEY, MAX).Times, "Your tree is all grown!")
			setBuy("MAX!", "Gold")
		end
	end

	local function refresh()
		if not alive then
			return
		end
		local cash = Kit.Num("Stardust", 0)
		if not held then
			local n = level()
			goal = if n < MAX then n + 1 else nil
			paintTree(n)
		end
		paintNext(cash)
		paintCard(cash)
		money.Set(cash)
	end

	------------------------------------------------------------------------------------------------------ buying
	local function shake(gui, base, amp)
		if calm() then
			return
		end
		UITheme.animate(gui, 0.3, function(k)
			local a = (1 - k) * amp
			gui.Position = base + UDim2.fromScale(math.sin(k * 47) * a, math.cos(k * 39) * a * 0.7)
		end)
	end
	local function shine(p, color, secs) -- a light over a spot of the tree that goes out again (Reduced Motion keeps it: nothing moves)
		if flash then
			flash.Position, flash.ImageColor3, flash.ImageTransparency = at(p), color, 0
			TweenService:Create(flash, TweenInfo.new(secs, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { ImageTransparency = 1 }):Play()
		end
	end
	local function refuse()
		if goal then
			shake(stars[goal].Body, UDim2.fromScale(0.5, 0.5), 0.1)
			shine(FRUITS[goal].P, rgb(255, 36, 84), 0.35)
		end
		shake(btnHolder, btnAt, 0.02)
	end

	-- the light that runs up the trunk from the bought star to the one after it
	local function climb(from, to, secs)
		local function way(i)
			return at(Layout.Path[i] * Vector2.new(spread, 1))
		end
		local orb = bleed(UITheme.glow(tree, way(from), sz(2.6), LIGHT, 0.95, Z.Fx))
		if not orb then
			return
		end
		UITheme.animate(orb, secs, function(k)
			local e = k * k * (3 - 2 * k)
			orb.Position = way(math.floor(from + (to - from) * e + 0.5))
			if k >= 1 then
				orb:Destroy()
			end
		end)
	end

	-- one buy, shown for HOLD seconds
	local function playBuy(n)
		held = n
		paintTree(n - 1) -- the next star stays dark until the light has come to it
		local s, still, p = stars[n], calm(), FRUITS[n].P
		grownPill.Set(n, MAX)
		refresh()
		shine(p, C.White, 0.6)
		local function wake()
			held = nil
			refresh()
			if goal and not still then
				UITheme.pop(stars[goal].Body, 0.5, 0.45)
				UITheme.pop(price, 0.2, 0.45)
				sfx("RingChime", { Volume = 0.35, Pitch = 1.2 })
			end
		end
		if still then
			task.delay(HOLD, function()
				if alive then
					wake()
				end
			end)
			return
		end
		sfx("RingChime", { Volume = 0.5 })
		UITheme.pop(s.Body, 1.5, 0.6)
		grownPill.Pop()
		local rays = bleed(UITheme.rays(tree, { Alpha = 0.9, Size = U.Next * 2.6 * u / Vh, Position = at(p), Spin = 5, ZIndex = Z.Halo, Color = LIGHT }))
		if rays then
			TweenService:Create(rays, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.5), { ImageTransparency = 1 }):Play()
			task.delay(1.5, rays.Destroy, rays)
		end
		local puff = UITheme.frame(tree, { Name = "Feathers", Transparency = 1, Size = sz(14), Position = at(p), ZIndex = Z.Fx })
		Kit.feathers(puff, UDim2.fromScale(0.5, 0.5), LIGHT:Lerp(FULL, 0.4), 9, Z.Fx)
		task.delay(1.8, puff.Destroy, puff)
		for _, h in heaps do -- its leaves
			if h.At == n and not h.Full then
				h.Full = true
				TweenService:Create(h.L, TweenInfo.new(0.7, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = sz(h.W, h.W * 0.6), ImageTransparency = 0 }):Play()
			end
		end
		UITheme.pop(btnHolder, 0.86, 0.3)
		UITheme.pop(starRow, 0.7, 0.5)
		UITheme.pop(afterText, 0.6, 0.5)
		task.delay(0.35, function()
			if alive then
				sfx("CoinGain", { Volume = 0.35 })
			end
		end)
		if n >= MAX then
			sfx("Fanfare", { Volume = 0.5 })
		else
			task.delay(HOLD - 0.75, function()
				if alive then
					sfx("DiveWhoosh", { Volume = 0.3, Pitch = 1.35 })
					climb(FRUITS[n].I, FRUITS[n + 1].I, 0.75)
				end
			end)
		end
		task.delay(HOLD, function()
			if alive then
				wake()
			end
		end)
	end

	press = function() -- none counts while one is on its way to the server or shown
		if held or asked or not goal or (RunService:IsStudio() and tonumber(lp:GetAttribute("QASkyTreeTest"))) then
			return
		end
		if Kit.Num("Stardust", 0) < LADDER.Costs[goal] then
			sfx("UIError")
			refuse()
			return
		end
		UITheme.pop(stars[goal].Body, 0.84, 0.22) -- yes, in the same frame. What was bought shows as soon as the server has said so
		UITheme.pop(btnHolder, 0.86, 0.3)
		sfx("UIClick", { Pitch = 1.15 })
		quietUntil = os.clock() + 6 -- HUDController: no toast or screen flash for this buy
		local ask = goal
		asked = ask
		task.delay(5, function() -- no answer: the next press asks again
			if asked == ask then
				asked = nil
			end
		end)
		Kit.HubAction("BuyLevel", { Key = KEY, Level = ask })
	end
	lead = function()
		if goal and not held then
			UITheme.pop(stars[goal].Body, 0.7, 0.35)
			UITheme.pop(price, 0.8, 0.35)
			sfx("UIClick")
		end
	end
	local st = Kit.State()
	if st and st.Signals and st.Signals.HubActionResult then
		bag.add(st.Signals.HubActionResult:Connect(function(action, ok, info)
			if action ~= "BuyLevel" or not alive or not asked then
				return -- (a buy made elsewhere: the watch repaints it)
			elseif not ok then
				asked = nil
				refresh()
				refuse() -- (AudioController has played its sound)
			elseif type(info) == "table" and info.Key == KEY then
				asked = nil
				known = math.clamp(tonumber(info.Level) or 0, 0, MAX)
				playBuy(known)
			end
		end))
	end
	Kit.watch(bag, { "Levels" }, { "Stardust" }, refresh)

	------------------------------------------------------------------------------------------------------ what lives
	-- the next star rises and falls in its light while he can buy it, a slow wind goes through the leaves, and his stars twinkle one after another
	local clock, owed, spark = 0, 0, 0
	local function live()
		if goal and not held then
			local y = if can then 0.12 * (1 - math.cos(clock * 2.8)) else 0
			stars[goal].Frame.Position = at(FRUITS[goal].P - Vector2.new(0, y))
			if glow then
				glow.ImageTransparency = if can then 0.12 + 0.16 * math.cos(clock * 2.8) else 0.55
			end
		end
		for _, h in heaps do
			local s = math.sin(clock * 1.3 - h.X * 0.35)
			h.L.Position, h.L.Rotation = at(Vector2.new(h.X + 0.1 * s, h.Y)), h.Turn + 1.3 * s
		end
		local lap, k = math.floor(clock / 0.9), clock / 0.9 % 1
		if lap ~= spark then
			spark = lap
			twinkle.Visible = (shown or 0) > 0
			if twinkle.Visible then
				local f = FRUITS[math.random(shown)]
				twinkle.Position = at(f.P + Vector2.new((math.random() - 0.5) * 1.3, -0.35 - 0.4 * math.random()))
			end
		end
		local w = 1.1 * math.sin(math.pi * k)
		twinkle.Size, twinkle.Rotation = sz(math.max(w, 0.01)), 40 * k
	end
	bag.add(RunService.RenderStepped:Connect(function(dt)
		money.Fit(dt)
		grownPill.Fit()
		owed = if calm() then 0 else owed + dt
		if owed > (if UITheme.Motion.low then 0.045 else 0) then -- (low: Performance Mode)
			clock += owed
			owed = 0
			live()
		end
	end))

	if RunService:IsStudio() then
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeBuy"):Connect(function()
			if (lp:GetAttribute("QASkyTreeBuy") or "") ~= "" then
				press()
			end
		end))
		bag.add(lp:GetAttributeChangedSignal("QASkyTreeTest"):Connect(refresh))
	end

	------------------------------------------------------------------------------------------------------ opening
	refresh()
	task.delay(1, function() -- once the window has come in
		if alive then
			local p = at(FRUITS[1].P)
			starAt = (tree.AbsolutePosition + GuiService:GetGuiInset() + tree.AbsoluteSize * Vector2.new(p.X.Scale, p.Y.Scale)) / workspace.CurrentCamera.ViewportSize
		end
	end)
	turnIn(card)
	if not calm() then -- the trunk comes up out of the clouds and its leaves and stars pop along it
		UITheme.animate(wood, 0.45, function(k)
			wood.Position = woodAt + UDim2.fromScale(0, 0.35 * (1 - ease(k)))
		end)
		local function later(g, l)
			g.Visible = false
			task.delay(0.16 + 0.03 * l, function()
				g.Visible = true
				UITheme.pop(g, 0.2, 0.35)
			end)
		end
		for _, h in heaps do
			later(h.L, h.At)
		end
		for l, s in stars do
			later(s.Frame, l)
		end
	end

	return bag.clear
end

-- the tree's prompt: it wakes as the hero walks up (Cine/TreeFilm), then the screen opens. open(name) opens a screen (HUDController.OpenScreen)
function SkyTreeScreen.Arrive(_ctx, open)
	local _, n = ShopConfig.LadderValue(KEY, Kit.Profile().Levels)
	local function screen()
		open("SkyTree")
	end
	local short = Players.LocalPlayer:GetAttribute("QATreeVisit") ~= nil -- a test asks for a short one (Cine/TreeFilm)
		or (arrived or calm() or n > 0) and not fresh() -- whole only before his first level
	if play({ Short = short }, screen) then
		arrived = true
	else
		screen()
	end
end

return SkyTreeScreen
