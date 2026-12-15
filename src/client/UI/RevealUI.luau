--!nocheck
-- RevealUI (S5, Wave 1; CONTRACTS 11b), driven by CutsceneClient (S2) on ScreenGui "RevealUI" (DisplayOrder 50):
--   Mount(playerGui)  ShowPet(rolledPet, i, n)  ShowSummary(rewards, breakthroughReward, newIndexIds, rolledPets)
--   SetSkipVisible(visible)  Hide()  Signals: SkipPressed(), ContinuePressed()
-- Pet card (bottom centre): rarity-coloured striped ribbon, the roll's real odds counting up ("1 in 420"), pet name,
-- size and mutation tags with their income multipliers (GIANT x2.5, GOLDEN x2), AUTO-DELETED / GUARANTEED tag, NEW! badge, i/n count. Summary (centre): +Stardust (green) and +Wing Power (cyan)
-- count-ups, BREAKTHROUGH banner with the reward text, "New in Index: N", "Tap to continue". ContinuePressed fires
-- once per summary on a tap / click anywhere or ButtonA / Space / Enter, armed 0.5 s after the summary appears.
-- The SKIP pill is hidden while the summary shows, so it never overlaps the full-screen continue catcher.
-- Day 2: SetBars(on) slides cinematic letterbox bars in / out (own edge-to-edge ScreenGui "RevealBars"),
-- Teaser(text | nil) fades a one-line anticipation tease in / out, ShowMilestone(breakthroughReward) /
-- HideMilestone() show the first-time section card (crest, SECTION UNLOCKED, zone name, staggered reward callouts).
-- Day 4 rarity ladder (the build-up before the catch, in the pet card's place at the bottom centre): LadderShow() seven
-- dim gems Common..Secret, LadderStep(i) lights gem i and names the rarity above the row, LadderTry(i) makes the next
-- gem flicker (will it climb?), LadderLock(i) settles on the pet's rarity, LadderHide(). Flash(color) is a short
-- rarity-coloured screen tint at the catch (never above 0.3 opacity; off with Reduced Motion).
-- Day 10 wake-up (Pets/WakeReveal sets these every frame): Veil(alpha, color?) a full-screen cover, Lids(open) the eyelids
-- (0 shut .. 1 gone), ShowOdds(pet, seconds) / HideOdds(seconds) the rarity and "1 in N" fading in at the top,
-- TapSkips(on) a tap anywhere also skips.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local Signal = require(Shared:WaitForChild("Signal"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local UIText = require(script.Parent:WaitForChild("UIText"))
local Impact = require(script.Parent:WaitForChild("Impact"))

local RevealUI = {}
RevealUI.SkipPressed = Signal.new()
RevealUI.ContinuePressed = Signal.new()

local CENTER = Vector2.new(0.5, 0.5)
local C = UITheme.Colors
local INDIGO = Color3.fromRGB(40, 30, 104) -- Day 12: the section card (the near-black slab read as a hole)
local SUM_INK = Color3.fromRGB(28, 14, 56) -- Day 15: the rewards showcase's outlines, caption tabs and glow (deep plum)
local SUM_FONT = Enum.Font.LuckiestGuy -- Day 15: the chunky cartoon face for the title and the counts
local TILE_Y, TILE_H, TILE_R = 0.53, 0.42, 0.9 -- reward tile centre, height (showcase heights) and width / height
local BOOST_H = 0.09 -- boost chip row height

local gui = nil
local el = {}
local skipWanted = false
local inSummary = false
local armed = false
local summaryToken = 0
local tapPulse = nil

local CARD_R = 2.6 -- pet card width / height
local SUM_R = 1.5 -- rewards showcase width / height
local TAP_SIZE = UDim2.fromScale(0.6, 0.06)
local MS_R = 1.25 -- milestone card width / height
local BAR_H = 0.09 -- letterbox bar height (share of the full screen)
local NUMERALS = { "I", "II", "III", "IV", "V", "VI" }

local barsGui = nil
local bars = {}
local barsOn = false
local msToken = 0
local LADDER = { "Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Secret" }
local LIDS = { W = 1.6, H = 2.2, Hole = 0.72 } -- the eyelid picture: widths and heights of the screen, its clear middle's share of its height
local LAD_R = 5.6 -- ladder width / height
local ladToken = 0

local function reduced()
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

local function tween(obj, t, props)
	if reduced() or t <= 0 then
		for k, v in props do
			obj[k] = v
		end
		return
	end
	TweenService:Create(obj, TweenInfo.new(t, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), props):Play()
end

local tapSkips = false
local function fireContinue()
	if tapSkips and not inSummary then
		RevealUI.SkipPressed:Fire()
		return
	end
	if not (inSummary and armed) then
		return
	end
	armed = false
	el.Catcher.Visible = false
	RevealUI.ContinuePressed:Fire()
end

local function tag(parent, name)
	local p = UITheme.pill(parent, { Name = name, Kind = "Slate", Text = "", Corner = 0.5, Stroke = 0.08, ZIndex = 8, Visible = false, LabelSize = UDim2.fromScale(0.95, 0.74) })
	local grad = p:FindFirstChildOfClass("UIGradient")
	return { Frame = p, Label = p:FindFirstChild("Label"), Grad = grad }
end

local function setTag(t, text, color)
	color = UITheme.readable(color)
	t.Label.Text = text
	t.Grad.Color = ColorSequence.new(UITheme.shade(color, 0.22), UITheme.shade(color, -0.25))
	t.Frame.Visible = true
end

-- Day 13 (owner: "have the pets be revealed in parallel"): one card per pet. makeCard builds one; cards[1] is also el.*
local cards = {}
local cardsShown = 1 -- how many of them the last ShowPet / ShowPets laid out (CardTop frames above the highest)
local lastMt = nil
local function makeCard(cardName)
	local c = {}
	local card = UITheme.cluster(gui, cardName, Vector2.new(0.5, 1), "pinned to the bottom centre under the revealed pet", 5)
	card.Visible = false
	c.Card = card
	-- Day 12 (owner: the flat rarity-coloured box at the bottom of the reveal read badly): no box any more, a soft dark
	-- band of the rarity's deepest shade that fades out at both ends, edged by two thin rarity-coloured lines; the white
	-- stroked text carries the card (Snipe for Baddies)
	local body = UITheme.frame(card, { Name = "Body", ZIndex = 5, Transparency = 0.2 })
	c.BodyGrad = UITheme.gradient(body, { C.Black, C.Black }, 0) -- the rarity's deepest shade (ShowPet)
	c.BodyGrad.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.15), NumberSequenceKeypoint.new(0.8, 0.15), NumberSequenceKeypoint.new(1, 1) })
	c.Edges = {}
	for i, y in { 0, 1 } do
		local edge = UITheme.frame(body, { Name = "Edge" .. i, Size = UDim2.fromScale(1, 0.035), Position = UDim2.fromScale(0.5, y), ZIndex = 6 })
		local eg = UITheme.gradient(edge, { C.White, C.White }, 0)
		eg.Transparency = c.BodyGrad.Transparency
		c.Edges[i] = eg
	end
	UITheme.corner(body, 0.12) 
	c.CardBody = body

	local ribbon, ribbonLabel, ribbonGrad = UITheme.ribbon(body, { Name = "Rarity", Text = "COMMON", Size = UDim2.fromScale(0.46, 0.28), Position = UDim2.fromScale(0.5, 0.02), ZIndex = 9 })
	c.Ribbon, c.RibbonLabel, c.RibbonGrad = ribbon, ribbonLabel, ribbonGrad
	-- Day 9: the real odds of this exact roll (species, size and mutation at the player's luck)
	c.Odds = UITheme.label(body, { Name = "Odds", Text = "", Color = C.Gold, Size = UDim2.fromScale(0.6, 0.2), Position = UDim2.fromScale(0.5, 0.3), ZIndex = 8, Stroke = 0.11 })
	c.Name = UITheme.label(body, { Name = "PetName", Text = "", Size = UDim2.fromScale(0.84, 0.26), Position = UDim2.fromScale(0.5, 0.56), ZIndex = 8, Stroke = 0.1 })
	c.NameGrad = UITheme.gradient(c.Name, { C.White, C.White }, 90) -- Day 5: white fading into the rarity colour (ShowPet)
	UITheme.shadowText(c.Name, { Offset = 0.1, Alpha = 0.25 })
	c.Tags = { tag(body, "SizeTag"), tag(body, "MutTag"), tag(body, "StatusTag") }

	local new = UITheme.pill(body, { Name = "New", Kind = "Red", Text = "NEW!", Size = UDim2.fromScale(0.17, 0.26), Position = UDim2.fromScale(0.93, 0.04), ZIndex = 10, Visible = false, Stroke = 0.08 })
	new.Rotation = 8
	c.New = new
	c.Count = UITheme.pill(body, { Name = "Count", Kind = "Slate", Text = "1/1", Size = UDim2.fromScale(0.13, 0.23), Position = UDim2.fromScale(0.08, 0.04), ZIndex = 10, Visible = false, Stroke = 0.08 })
	return c
end

local function build()
	-- continue catcher (summary only, under everything)
	local catcher = Instance.new("TextButton")
	catcher.Name = "ContinueCatcher"
	catcher.AnchorPoint = CENTER
	catcher.Position = UDim2.fromScale(0.5, 0.5)
	catcher.Size = UDim2.fromScale(1, 1)
	catcher.BackgroundTransparency = 1
	catcher.Text = ""
	catcher.AutoButtonColor = false
	catcher.Selectable = false
	catcher.ZIndex = 1
	catcher.Visible = false
	catcher.Parent = gui
	catcher.Activated:Connect(fireContinue)
	el.Catcher = catcher

	------------------------------------------------------------------------------------------------ pet card
	cards[1] = makeCard("PetCard")
	for k, v in cards[1] do
		el[k] = v
	end

	------------------------------------------------------------------------------------------------ summary
	local sum = UITheme.cluster(gui, "Summary", nil, nil, 5)
	sum.Visible = false
	el.Summary = sum
	-- Day 15 (owner: the Day 14 card was "disgustingly basic", its colours, layout, text, font size and borders all
	-- wrong; remake it from scratch in another style): no window at all. A loot showcase over a soft dark glow and slow
	-- gold rays: a tilted LANDED! title in a chunky font, one big glossy tile per reward (dark caption tab on its top
	-- edge, the icon on its own rays, a huge count-up), then the run's boosts as icon chips.
	local panel = UITheme.frame(sum, { Name = "Panel", Transparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 5 })
	el.Panel = panel
	UITheme.glow(panel, UDim2.fromScale(0.5, 0.53), UDim2.fromScale(1.15, 1.15), SUM_INK, 0.62, 3)
	UITheme.rays(panel, { Color = C.Gold, Alpha = 0.32, Size = 1.3, Position = UDim2.fromScale(0.5, TILE_Y), Spin = 24, ZIndex = 4 })

	local title = UITheme.label(panel, { Name = "Title", Text = "LANDED!", Font = SUM_FONT, Size = UDim2.fromScale(0.84, 0.2), Position = UDim2.fromScale(0.5, 0.105), ZIndex = 10, Stroke = 0.14 })
	title.Rotation = -3
	local tStroke = title:FindFirstChildOfClass("UIStroke")
	if tStroke then
		tStroke.Color = SUM_INK
	end
	el.TitleGrad = Instance.new("UIGradient")
	el.TitleGrad.Rotation = 90
	el.TitleGrad.Parent = title
	UITheme.shadowText(title, { Offset = 0.09, Alpha = 0.45, Color = SUM_INK })
	el.Title = title
	el.BreakText = UITheme.label(panel, { Name = "BreakReward", Text = "", Color = C.Gold, Size = UDim2.fromScale(0.92, 0.07), Position = UDim2.fromScale(0.5, 0.235), ZIndex = 10, Stroke = 0.12 })
	el.BreakText.Visible = false

	-- one reward tile: holder (popped) > drop shadow + clipped glossy body (stars, rays, white inner rim, icon, count)
	-- and the caption tab across its top edge, outside the clip
	local function tile(name, caption, icon, pair)
		local h = UITheme.frame(panel, { Name = name, Transparency = 1, Size = UDim2.fromScale(TILE_H * TILE_R / SUM_R, TILE_H), Position = UDim2.fromScale(0.5, TILE_Y), ZIndex = 6 })
		local drop = UITheme.frame(h, { Name = "Drop", Color = SUM_INK, Transparency = 0.3, Position = UDim2.fromScale(0.5, 0.54), ZIndex = 6 })
		UITheme.corner(drop, 0.16)
		local body = UITheme.frame(h, { Name = "Body", ZIndex = 7 })
		body.ClipsDescendants = true
		local grad = UITheme.gradient(body, pair, 90)
		UITheme.corner(body, 0.16)
		UITheme.stroke(body, 0.035, SUM_INK, Enum.ApplyStrokeMode.Border)
		UITheme.stars(body, 0.18, 0.3, 7)
		UITheme.rays(body, { Alpha = 0.34, Size = 0.78, Position = UDim2.fromScale(0.5, 0.42), Spin = 12, ZIndex = 7 })
		UITheme.gloss(body, 0.26)
		local rim = UITheme.frame(body, { Name = "Rim", Transparency = 1, Size = UDim2.fromScale(0.9, 0.92), ZIndex = 8 })
		UITheme.corner(rim, 0.13)
		local rs = UITheme.stroke(rim, 0.022, C.White, Enum.ApplyStrokeMode.Border)
		rs.Transparency = 0.2
		UITheme.icon(body, icon, { Name = "Icon", Size = UDim2.fromScale(0.62, 0.48), Position = UDim2.fromScale(0.5, 0.43), ZIndex = 9 })
		local amount = UITheme.label(body, { Name = "Amount", Text = "", Font = SUM_FONT, Size = UDim2.fromScale(0.9, 0.24), Position = UDim2.fromScale(0.5, 0.8), ZIndex = 12, Stroke = 0.13 })
		local as = amount:FindFirstChildOfClass("UIStroke")
		if as then
			as.Color = SUM_INK
		end
		local tab = UITheme.pill(h, { Name = "Caption", Color = SUM_INK, Text = caption, Size = UDim2.fromScale(0.96, 0.15), Position = UDim2.fromScale(0.5, 0.015), ZIndex = 13, Stroke = 0.05, Gloss = false, TextStroke = 0.05, LabelSize = UDim2.fromScale(0.9, 0.66) })
		local tabStroke = tab:FindFirstChildOfClass("UIStroke")
		if tabStroke then
			tabStroke.Color, tabStroke.Transparency = C.White, 0.15
		end
		local tabLabel = tab:FindFirstChild("Label")
		if tabLabel then -- one line that shrinks to fit: wrapped, "WING POWER" lost "POWER" on phones
			tabLabel.TextWrapped = false
			tabLabel.TextScaled = true
		end
		return { Holder = h, Amount = amount, Grad = grad, Caption = tabLabel }
	end
	el.SumTiles = {
		Stardust = tile("Stardust", "STARDUST", "icon_stardust", { Color3.fromHex("#8CFF4F"), Color3.fromHex("#1FB83A") }), -- the HUD's Stardust green
		Wing = tile("WingPower", "WING POWER", "icon_wingpower", { Color3.fromHex("#4FE0FF"), Color3.fromHex("#1F6BFF") }),
		Best = tile("Best", "BEST PET", "icon_star", { Color3.fromHex("#FFC93C"), Color3.fromHex("#FF7A1A") }),
	}

	-- the run's boosts: up to four chips in one row (x4 Overdrive, x2 Wing Power, +20% Pet, x1.25 Luck)
	el.Boosts = UITheme.frame(panel, { Name = "Boosts", Transparency = 1, Size = UDim2.fromScale(0.98, BOOST_H), Position = UDim2.fromScale(0.5, 0.835), ZIndex = 9, Visible = false })
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.HorizontalAlignment = Enum.HorizontalAlignment.Center
	list.VerticalAlignment = Enum.VerticalAlignment.Center
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Padding = UDim.new(0.015, 0)
	list.Parent = el.Boosts
	el.Tap = UITheme.label(panel, { Name = "TapToContinue", Text = "TAP TO CONTINUE", Size = TAP_SIZE, Position = UDim2.fromScale(0.5, 0.955), ZIndex = 10, Stroke = 0.12 })
	el.Tap.Visible = false

	------------------------------------------------------------------------------------------------ teaser line
	local teaser = UITheme.label(gui, { Name = "Teaser", Text = "", Size = UDim2.fromScale(0.8, 0.055), Position = UDim2.fromScale(0.5, 0.17), ZIndex = 12, Color = Color3.fromRGB(232, 222, 255), Stroke = 0.08 })
	teaser.TextTransparency = 1
	local ts = teaser:FindFirstChildOfClass("UIStroke")
	if ts then
		ts.Transparency = 1
	end
	el.Teaser, el.TeaserStroke = teaser, ts

	------------------------------------------------------------------------------------------------ the odds line
	local odds = UITheme.cluster(gui, "OddsLine", Vector2.new(0.5, 0), "pinned under the top letterbox bar", 12)
	odds.Visible = false
	el.OddsLine = odds
	el.OddsRarity = UITheme.label(odds, { Name = "Rarity", Text = "", Size = UDim2.fromScale(1, 0.4), Position = UDim2.fromScale(0.5, 0.2), ZIndex = 13, Stroke = 0.1 })
	el.OddsNumber = UITheme.label(odds, { Name = "Number", Text = "", Size = UDim2.fromScale(1, 0.62), Position = UDim2.fromScale(0.5, 0.7), ZIndex = 13, Stroke = 0.09 })

	------------------------------------------------------------------------------------------------ rarity ladder
	local lad = UITheme.cluster(gui, "Ladder", Vector2.new(0.5, 1), "pinned to the bottom centre, where the pet card appears next", 6)
	lad.Visible = false
	el.Ladder = lad
	el.LadName = UITheme.label(lad, { Name = "Rarity", Text = "", Size = UDim2.fromScale(0.9, 0.46), Position = UDim2.fromScale(0.5, 0.25), ZIndex = 8, Stroke = 0.11 })
	el.LadGems = {}
	for i, name in LADDER do
		local slot = UITheme.frame(lad, { Name = "Gem" .. i, Transparency = 1, Size = UDim2.fromScale(0.5 / LAD_R, 0.5), Position = UDim2.fromScale(0.5 + (i - 4) * 0.128, 0.72), ZIndex = 7 })
		local gem = UITheme.frame(slot, { Name = "Gem", Color = C.Charcoal, Size = UDim2.fromScale(0.72, 0.72), Position = UDim2.fromScale(0.5, 0.5), ZIndex = 7 })
		gem.Rotation = 45
		UITheme.corner(gem, 0.22)
		local stroke = UITheme.stroke(gem, 0.12, nil, Enum.ApplyStrokeMode.Border)
		local grad = UITheme.gradient(gem, { UITheme.shade(C.CharcoalLight, 0.1), UITheme.shade(C.CharcoalLight, -0.1) }, 90)
		el.LadGems[i] = { Slot = slot, Gem = gem, Grad = grad, Stroke = stroke, Color = PetsConfig.Rarities[name].Color }
	end

	------------------------------------------------------------------------------------------------ catch flash
	local flash = Instance.new("Frame")
	flash.Name = "Flash"
	flash.AnchorPoint = CENTER
	flash.Position = UDim2.fromScale(0.5, 0.5)
	flash.Size = UDim2.fromScale(1.2, 1.4) -- past the safe insets
	flash.BackgroundTransparency = 1
	flash.BorderSizePixel = 0
	flash.ZIndex = 2
	flash.Active = false
	flash.Visible = false -- shown only while it flashes (it runs past the screen on purpose)
	flash.Parent = gui
	el.Flash = flash

	------------------------------------------------------------------------------------------------ section milestone
	local ms = UITheme.cluster(gui, "Milestone", nil, nil, 20)
	ms.Visible = false
	el.Milestone = ms
	local mp = UITheme.panel(ms, { Name = "Panel", Color = INDIGO, Size = UDim2.fromScale(1, 0.8), Position = UDim2.fromScale(0.5, 0.6), ZIndex = 20, Stroke = 0.012, Corner = 0.06 })
	el.MsPanel = mp
	local crest = UITheme.frame(ms, { Name = "Crest", Size = UDim2.fromScale(0.28, 0.28 * MS_R), Position = UDim2.fromScale(0.5, 0.19), ZIndex = 24 }) -- ends at 0.365, above the ribbon
	UITheme.corner(crest, 0.5)
	el.MsCrestGrad = UITheme.gradient(crest, { C.Gold, C.Gold }, 90)
	UITheme.stroke(crest, 0.07, C.Gold, Enum.ApplyStrokeMode.Border)
	el.MsCrest = crest
	el.MsNumeral = UITheme.label(crest, { Name = "Numeral", Text = "II", Size = UDim2.fromScale(0.62, 0.5), Position = UDim2.fromScale(0.5, 0.5), ZIndex = 25, Stroke = 0.1 })
	local unlocked = UITheme.ribbon(ms, { Name = "Unlocked", Text = "SECTION UNLOCKED!", Color = C.Gold, Size = UDim2.fromScale(0.86, 0.11), Position = UDim2.fromScale(0.5, 0.44), ZIndex = 23 })
	el.MsRibbon = unlocked
	el.MsName = UITheme.label(ms, { Name = "ZoneName", Text = "", Size = UDim2.fromScale(0.86, 0.1), Position = UDim2.fromScale(0.5, 0.565), ZIndex = 22, Stroke = 0.1 })
	el.MsRewards = {}
	for i = 1, 3 do
		el.MsRewards[i] = UITheme.pill(ms, { Name = "Reward" .. i, Kind = "Lime", Text = "", Size = UDim2.fromScale(0.74, 0.085), Position = UDim2.fromScale(0.5, 0.57 + i * 0.105), ZIndex = 22, Visible = false, Stroke = 0.08 })
	end

	------------------------------------------------------------------------------------------------ skip pill
	local skip = UITheme.cluster(gui, "SkipHolder", Vector2.new(1, 0), "pinned to the top-right safe corner", 6)
	skip.Visible = false
	el.Skip = skip
	UITheme.candyButton(skip, { Name = "Skip", Text = "SKIP »", Kind = "Sky", Size = UDim2.fromScale(1, 1), Corner = 0.5, Stroke = 0.07, TextStroke = 0.1, ZIndex = 7, OnActivated = function()
		if skip.Visible then
			RevealUI.SkipPressed:Fire()
		end
	end })
end

-- k cards side by side, bottom centre (Day 12: clear of the bottom letterbox bar, as the ladder): up to four in one row,
-- five and six in two rows of three; the rarest takes the middle of the bottom row. One card keeps its Day 12 size.
local function placeCards(k)
	local mt = lastMt
	if not mt then
		return
	end
	local cw = math.min(0.62 * (if mt.Touch then mt.Soft else 1), 0.9 * mt.W / mt.H)
	local perRow = if k <= 4 then k else 3
	local rows = math.ceil(k / perRow)
	local gap = 0.02
	local w = math.min(cw, (0.96 * mt.W / mt.H - gap * (perRow - 1)) / perRow)
	if rows > 1 then
		w = math.min(w, 0.8 * cw)
	end
	local h = w / CARD_R
	local slots = {}
	for i = 1, k do
		local row = math.ceil(i / perRow)
		local inRow = if row < rows then perRow else k - perRow * (rows - 1)
		local j = i - perRow * (row - 1)
		table.insert(slots, { row = row, off = j - (inRow + 1) / 2 })
	end
	table.sort(slots, function(a, b) -- bottom row first, then from the middle out
		if a.row ~= b.row then
			return a.row < b.row
		end
		if math.abs(a.off) ~= math.abs(b.off) then
			return math.abs(a.off) < math.abs(b.off)
		end
		return a.off < b.off
	end)
	for i, s in slots do
		local c = cards[i]
		if c then
			c.Card.Size = UDim2.fromScale(w, h)
			-- 1.3 card heights a row: the upper card clears the lower one's rarity ribbon
			c.Card.Position = UDim2.fromScale(0.5 + s.off * UITheme.ux(mt, w + gap), 1 - BAR_H - 0.012 - (s.row - 1) * 1.3 * h)
		end
	end
end

local function layout(mt)
	lastMt = mt
	local k = if mt.Touch then mt.Soft else 1
	placeCards(cardsShown)
	-- above the bottom letterbox bar (BAR_H of the full screen): on the bar the unlit gems were dark on black
	local lw = math.min(0.95 * k, 0.92 * mt.W / mt.H)
	el.Ladder.Size = UDim2.fromScale(lw, lw / LAD_R)
	el.Ladder.Position = UDim2.fromScale(0.5, 1 - BAR_H - 0.015)
	-- the rewards card sits right of centre so the player and the new pets stay in view on its left (CutsceneClient
	-- frames them there from SummaryLeft); on touch its right edge stays left of the jump button. A narrow screen shrinks
	-- the card a little to keep 0.38 of the width open.
	local right = if mt.Touch then 0.84 else 0.97
	local sw = math.min(0.72 * k, 0.9 * mt.W / mt.H, 0.8 * SUM_R)
	sw = math.max(0.78 * sw, math.min(sw, (right - 0.41) * mt.W / mt.H))
	if mt.Touch then -- a phone's 280 px of height: the showcase takes 0.83 of it, or "WING POWER" and the chips fell under 12 px
		sw = math.min(1.25, 0.8 * mt.W / mt.H)
	end
	el.Summary.Size = UDim2.fromScale(sw, sw / SUM_R)
	el.Summary.Position = UDim2.fromScale(right - UITheme.ux(mt, sw) / 2, 0.5)
	-- the section card takes the rewards card's place, so the rider stays in view on the left through both beats
	local mw = math.min(0.62 * k, 0.9 * mt.W / mt.H, 0.8 * MS_R)
	mw = math.max(0.78 * mw, math.min(mw, (right - 0.41) * mt.W / mt.H))
	el.Milestone.Size = UDim2.fromScale(mw, mw / MS_R)
	el.Milestone.Position = UDim2.fromScale(right - UITheme.ux(mt, mw) / 2, 0.5)
	local th = if mt.Touch then 0.07 else 0.055
	el.Teaser.Size = UDim2.fromScale(0.8, th)
	-- just under the top letterbox bar (BAR_H of the full screen; this gui starts below the top bar inset): at 0.17 the
	-- Secret hero shot had to frame the Colossal dragon half as big to keep the rider's wings off the line
	local inset = game:GetService("GuiService"):GetGuiInset().Y
	el.Teaser.Position = UDim2.fromScale(0.5, math.max(0, (BAR_H * (mt.H + inset) - inset) / mt.H) + 0.012 + th / 2)
	local ow = math.min(0.6 * k, 0.9 * mt.W / mt.H)
	el.OddsLine.Size = UDim2.fromScale(ow, ow * 0.34)
	el.OddsLine.Position = UDim2.fromScale(0.5, el.Teaser.Position.Y.Scale - th / 2 + 0.01)
	local m = if mt.Touch then mt.M else 1
	el.Skip.Size = UDim2.fromScale(0.16 * m, 0.072 * m)
	el.Skip.Position = UDim2.fromScale(1 - UITheme.ux(mt, 0.02), 0.03)
end

local function refreshSkip()
	if el.Skip then
		el.Skip.Visible = skipWanted and not inSummary
	end
end

function RevealUI.Mount(playerGui)
	if gui and gui.Parent then
		return gui
	end
	gui = UITheme.screenGui(playerGui, "RevealUI", 50)
	gui:ClearAllChildren()
	build()
	local lp = game:GetService("Players").LocalPlayer
	if game:GetService("RunService"):IsStudio() then -- QA seam (tools/ui_shots.py summary): QASummary = "boosts|plain|break" shows that rewards card, "" hides it
		lp:GetAttributeChangedSignal("QASummary"):Connect(function()
			local qa = tostring(lp:GetAttribute("QASummary") or "")
			if qa == "" then
				RevealUI.Hide()
				return
			end
			RevealUI.ShowSummary({ Stardust = 1100, WingPower = 50, Boosts = if qa == "boosts" then { { Text = "x2 Overdrive", Kind = "Purple", Icon = "icon_overdrive" }, { Text = "x2 Wing Power", Kind = "Gold", Icon = "icon_wingpower" } } else nil },
				if qa == "break" then { Name = "Rainbow Cloudlands", ZoneId = 2 } else nil, { "a" }, if qa == "plain" then {} else { { OneIn = 62, Rarity = "Epic" } })
		end)
	end
	-- letterbox bars: their own edge-to-edge gui (the reveal gui keeps the safe insets), under the reveal card
	barsGui = playerGui:FindFirstChild("RevealBars") or Instance.new("ScreenGui")
	barsGui.Name = "RevealBars"
	barsGui.ResetOnSpawn = false
	barsGui.IgnoreGuiInset = true
	barsGui.ScreenInsets = Enum.ScreenInsets.None
	barsGui.DisplayOrder = 49
	barsGui.Enabled = false -- on only while bars slide in or show (SetBars)
	barsGui:ClearAllChildren()
	barsGui.Parent = playerGui
	for i, top in { true, false } do
		local f = Instance.new("Frame")
		f.Name = if top then "Top" else "Bottom"
		f.AnchorPoint = Vector2.new(0.5, if top then 1 else 0)
		f:SetAttribute("AnchorReason", "letterbox bar slides in from its own screen edge")
		f.Size = UDim2.fromScale(1, BAR_H)
		f.Position = UDim2.fromScale(0.5, if top then 0 else 1)
		f.BackgroundColor3 = Color3.new(0, 0, 0)
		f.BorderSizePixel = 0
		f.Parent = barsGui
		bars[i] = f
	end
	local function cover(name, z, at, size)
		local f = Instance.new("Frame")
		f.Name = name
		f.AnchorPoint = at
		f.Size = size
		f.BackgroundColor3 = Color3.new(0, 0, 0)
		f.BorderSizePixel = 0
		f.ZIndex = z
		f.Visible = false
		f.Parent = barsGui
		return f
	end
	el.LidTop = cover("LidTop", 2, Vector2.new(0.5, 1), UDim2.fromScale(1.2, 1.2))
	el.LidBottom = cover("LidBottom", 2, Vector2.new(0.5, 0), UDim2.fromScale(1.2, 1.2))
	el.Eye = Instance.new("ImageLabel")
	el.Eye.Name = "Eye"
	el.Eye.AnchorPoint = CENTER
	el.Eye.Position = UDim2.fromScale(0.5, 0.5)
	el.Eye.BackgroundTransparency = 1
	el.Eye.Image = UITheme.Images.Eyelids or ""
	el.Eye.ZIndex = 2
	el.Eye.Visible = false
	el.Eye.Parent = barsGui
	el.Veil = cover("Veil", 3, CENTER, UDim2.fromScale(1.2, 1.2))
	el.Veil.Position = UDim2.fromScale(0.5, 0.5)
	UITheme.watchLayout(gui, layout)
	UserInputService.InputBegan:Connect(function(input)
		local kc = input.KeyCode
		-- not gameProcessed: the jump binding marks Space processed; a focused TextBox (chat) is the case to skip
		if UserInputService:GetFocusedTextBox() then
			return
		end
		if (tapSkips or inSummary and armed) and (kc == Enum.KeyCode.ButtonA or kc == Enum.KeyCode.Space or kc == Enum.KeyCode.Return) then
			fireContinue()
		end
	end)
	return gui
end

-- rolledPet = CONTRACTS RolledPet { Uid, SpeciesId, Rarity, SizeTier, Scale, MutMod, IsNew, AutoDeleted }
-- Day 13 (owner: "reveal the rng slower ... a slow ramp up similar to a exponential"): how long the "1 in N" climbs.
-- A long shot climbs longer: 1 in 2 about 1.1 s, 1 in 1K 1.9 s, 1 in 1M 2.8 s.
function RevealUI.OddsSeconds(n)
	n = tonumber(n) or 1
	return math.clamp(1 + 0.3 * math.log10(math.max(n, 1)), 1, 3)
end
-- the climb itself: 1 in N^(u^1.6), so it goes through the powers of ten at a steadily quickening rate, creeping at first
-- and racing at the end. A WakeReveal tick lands on each power of ten (OddsTicks).
RevealUI.OddsCurve = 1.6
local function countOneIn(label, n, seconds)
	UITheme.animate(label, seconds, function(u)
		label.Text = "1 in " .. LuckMath.FormatOneIn(n ^ (u ^ RevealUI.OddsCurve))
	end)
end

local function hideCards(from)
	for k = from or 1, #cards do
		cards[k].Card.Visible = false
	end
end

local function fillCard(c, rolledPet, i, n)
	local def = PetsConfig.Get(tostring(rolledPet.SpeciesId or ""))
	local rarName = if PetsConfig.Rarities[rolledPet.Rarity] then rolledPet.Rarity else "Common"
	local rar = PetsConfig.Rarities[rarName]
	c.RibbonLabel.Text = string.upper(rarName)
	UITheme.setRibbonColor(c.RibbonGrad, rar.Color)
	c.BodyGrad.Color = ColorSequence.new(UITheme.shade(rar.Color, -0.72), UITheme.shade(rar.Color, -0.86))
	for _, eg in c.Edges do
		eg.Color = ColorSequence.new(UITheme.shade(rar.Color, 0.3), rar.Color)
	end
	c.NameGrad.Color = ColorSequence.new(C.White, rar.Color:Lerp(C.White, 0.8)) -- the card face is the rarity's colour
	c.Name.Text = if def then def.Name else tostring(rolledPet.SpeciesId or "???")

	-- tags: size, mutation, status (only the ones that apply, spread evenly under the name)
	local shown = {}
	local tSize, tMut, tStatus = c.Tags[1], c.Tags[2], c.Tags[3]
	for _, t in c.Tags do
		t.Frame.Visible = false
	end
	local size = PetsConfig.Sizes[rolledPet.SizeTier or "Normal"]
	if rolledPet.SizeTier == "Giant" or rolledPet.SizeTier == "Colossal" then
		setTag(tSize, string.format("%s x%g", string.upper(rolledPet.SizeTier), if size then size.IncomeMult else 1), if rolledPet.SizeTier == "Colossal" then Color3.fromRGB(255, 196, 40) else Color3.fromRGB(176, 84, 255))
		table.insert(shown, tSize)
	end
	local mut = rolledPet.MutMod
	if mut and mut ~= "None" and PetsConfig.Mutations[mut] then
		setTag(tMut, string.format("%s x%g", string.upper(mut), PetsConfig.Mutations[mut].IncomeMult), PetsConfig.Mutations[mut].Color)
		table.insert(shown, tMut)
	end
	if rolledPet.AutoDeleted then
		setTag(tStatus, "AUTO-DELETED", Color3.fromRGB(90, 96, 110))
		table.insert(shown, tStatus)
	elseif rolledPet.Guaranteed then
		setTag(tStatus, "GUARANTEED", Color3.fromRGB(255, 176, 32))
		table.insert(shown, tStatus)
	end
	local count = #shown
	for j, t in shown do
		local gap = if count > 2 then 0.01 else 0.02
		local w = math.min(0.44, (0.97 - gap * (count - 1)) / count) -- two tags at 0.3 each cut "COLOSSAL 2.5x" to "COLOSSAL" on phones
		t.Frame.Size = UDim2.fromScale(w, 0.2)
		t.Frame.Position = UDim2.fromScale(0.5 + (j - (count + 1) / 2) * (w + gap), 0.82)
	end
	local oneIn = tonumber(rolledPet.OneIn)
	c.Odds.Visible = oneIn ~= nil
	c.Odds.Position = UDim2.fromScale(0.5, if count > 0 then 0.3 else 0.36)
	if oneIn then
		countOneIn(c.Odds, oneIn, math.max(0.6, 0.5 * RevealUI.OddsSeconds(oneIn)))
	end
	c.Name.Position = UDim2.fromScale(0.5, if oneIn then (if count > 0 then 0.555 else 0.66) else (if count > 0 then 0.45 else 0.55))

	c.New.Visible = rolledPet.IsNew == true and not rolledPet.AutoDeleted
	local total = tonumber(n) or 1
	c.Count.Visible = total > 1
	if total > 1 then
		local lbl = c.Count:FindFirstChild("Label")
		if lbl then
			lbl.Text = string.format("%d/%d", tonumber(i) or 1, total)
		end
	end
	c.Card.Visible = true
	UITheme.pop(c.CardBody, if rar.Tier >= 4 then 1.45 else 0.7, 0.3) -- Day 12: Epic and up slam in from big
	if c.New.Visible then
		UITheme.pop(c.New, 0.3, 0.35)
		if UITheme.wiggle then
			task.delay(0.36, function()
				if c.New.Visible then
					UITheme.wiggle(c.New, { deg = 12, base = 8 })
				end
			end)
		end
	end
	return rar
end

function RevealUI.ShowPet(rolledPet, i, n)
	if not gui or type(rolledPet) ~= "table" then
		return
	end
	inSummary, armed = false, false
	el.Summary.Visible = false
	el.Catcher.Visible = false
	RevealUI.LadderHide() -- the card takes the ladder's place
	refreshSkip()
	hideCards(2)
	cardsShown = 1
	placeCards(1)
	local rar = fillCard(el, rolledPet, i, n)
	-- Day 12: Epic and up slam in from big; every pet hits the camera (shake, punch-in, speed lines) by its rarity
	Impact.Hit(0.1 + 0.9 * (rar.Tier - 1) / 6, rar.Color)
end

-- Day 13: every pet of the roll at once, one card each (list = rolled pets, rarest first: it takes the middle). The
-- cards land together, a beat apart so the eye catches each; one camera hit for the rarest.
function RevealUI.ShowPets(list)
	if not gui or type(list) ~= "table" or #list == 0 then
		return
	end
	if #list == 1 then
		RevealUI.ShowPet(list[1], 1, 1)
		return
	end
	inSummary, armed = false, false
	el.Summary.Visible = false
	el.Catcher.Visible = false
	RevealUI.LadderHide()
	refreshSkip()
	for k = #cards + 1, #list do
		cards[k] = makeCard("PetCard" .. k)
	end
	hideCards(#list + 1)
	cardsShown = #list
	placeCards(#list)
	local best = nil
	for k, pet in list do
		cards[k].Card.Visible = false
		task.delay(0.07 * (k - 1), function()
			if cardsShown == #list and not inSummary then
				fillCard(cards[k], pet, k, 1) -- n = 1: no "1/3" pill, they are all here
			end
		end)
		local r = PetsConfig.Rarities[pet.Rarity]
		if r and (not best or r.Tier > best.Tier) then
			best = r
		end
	end
	best = best or PetsConfig.Rarities.Common
	Impact.Hit(0.15 + 0.85 * (best.Tier - 1) / 6, best.Color)
end

-- rewards = { Stardust, WingPower, Boosts = { { Text, Kind, Icon } } }; breakthroughReward = HubServer reward table
-- ({ ZoneId, Name, ...fields }) or nil; rolled = the run's pets ({ OneIn, Rarity })
function RevealUI.ShowSummary(rewards, breakthroughReward, newIndexIds, rolled)
	if not gui then
		return
	end
	rewards = if type(rewards) == "table" then rewards else {}
	inSummary, armed = true, false
	RevealUI.LadderHide()
	refreshSkip()
	hideCards()
	el.Summary.Visible = true
	summaryToken += 1
	local tok = summaryToken

	local hasBreak = type(breakthroughReward) == "table"
	el.Title.Text = if hasBreak then "NEW SECTION!" else "LANDED!"
	el.TitleGrad.Color = if hasBreak then ColorSequence.new(Color3.fromHex("#FFE3F6"), Color3.fromHex("#FF4FBF")) else ColorSequence.new(C.White, Color3.fromHex("#FFC21F"))
	el.BreakText.Visible = hasBreak
	if hasBreak then
		local name = tostring(breakthroughReward.Name or UIText.zoneName(breakthroughReward.ZoneId))
		local reward = UIText.breakthrough(breakthroughReward)
		el.BreakText.Text = string.upper(name) .. (if reward ~= "" then "  " .. reward else "")
	end
	UITheme.pop(el.Title, 0.4, 0.38)

	-- tiles: Stardust, Wing Power and, when a pet was rolled, the best 1 in N in that pet's rarity colour
	local best, bestRarity = 0, nil
	for _, p in (if type(rolled) == "table" then rolled else {}) do
		local n = if type(p) == "table" then tonumber(p.OneIn) or 0 else 0
		if n > best then
			best, bestRarity = n, p.Rarity
		end
	end
	local T = el.SumTiles
	local shown = { { T.Stardust, tonumber(rewards.Stardust) or 0 }, { T.Wing, tonumber(rewards.WingPower) or 0 } }
	T.Best.Holder.Visible = false
	if best > 0 then -- the gold trophy tile; its caption names the rarity in the rarity's colour
		local r = bestRarity and PetsConfig.Rarities[bestRarity]
		if T.Best.Caption then
			T.Best.Caption.Text = if r then "BEST: " .. string.upper(tostring(bestRarity)) else "BEST PET"
			T.Best.Caption.TextColor3 = if r then UITheme.shade(r.Color, 0.35) else C.White
		end
		table.insert(shown, { T.Best, nil })
	end
	local n = #shown
	local tw = TILE_H * TILE_R / SUM_R
	local gap = 0.045
	local x0 = 0.5 - (n * tw + (n - 1) * gap) / 2 + tw / 2
	for i, s in shown do
		local t, value = s[1], s[2]
		t.Holder.Position = UDim2.fromScale(x0 + (i - 1) * (tw + gap), TILE_Y)
		t.Holder.Visible = false
		t.Amount.Text = if value then "+0" else "1 in " .. LuckMath.FormatOneIn(best)
		task.delay(0.12 + (i - 1) * 0.13, function()
			if summaryToken ~= tok or not inSummary then
				return
			end
			t.Holder.Visible = true
			UITheme.pop(t.Holder, 0.35, 0.34)
			if value then
				UITheme.countTo(t.Amount, 0, value, 0.9, { Prefix = "+" })
			end
		end)
	end

	-- boost chips: a dark capsule each, its icon and its multiplier in the boost's colour
	for _, c in el.Boosts:GetChildren() do
		if c:IsA("GuiObject") then
			c:Destroy()
		end
	end
	local tags = {}
	for _, b in (if type(rewards.Boosts) == "table" then rewards.Boosts else {}) do
		if type(b) == "table" and type(b.Text) == "string" then
			table.insert(tags, b)
		end
	end
	local luck = tonumber(game:GetService("Players").LocalPlayer:GetAttribute("EffectiveLuck")) or 1
	if luck > 1.001 then
		table.insert(tags, { Text = (if UIText.mult then UIText.mult(luck) else string.format("x%.2f", luck)) .. " Luck", Kind = "Lime", Icon = "icon_luck" })
	end
	el.Boosts.Visible = #tags > 0
	local count = math.min(#tags, 4)
	local cw = math.min(0.32, (0.98 - 0.015 * (count - 1)) / math.max(count, 1)) / 0.98 -- share of the row
	for i = 1, count do
		local b = tags[i]
		local hue = (UITheme.Gradients[b.Kind or "Purple"] or UITheme.Gradients.Purple)[1]
		local chip = UITheme.frame(el.Boosts, { Name = "Boost" .. i, Color = SUM_INK, Transparency = 0.2, Size = UDim2.fromScale(cw, 1), LayoutOrder = i, ZIndex = 9 })
		UITheme.corner(chip, 0.5)
		UITheme.stroke(chip, 0.07, hue, Enum.ApplyStrokeMode.Border)
		local ratio = 0.9 * cw * 0.98 * SUM_R / (0.8 * BOOST_H) -- the row's width / height in pixels
		local _, _, l = UITheme.iconLabel(chip, b.Icon or "icon_star", { Name = "Row", Size = UDim2.fromScale(0.9, 0.8), Ratio = ratio, IconScale = 1.15, Text = b.Text, Color = hue, Stroke = 0.12, ZIndex = 10 })
		l.TextWrapped = false -- one line that shrinks to fit ("x2 Wing Power" wrapped on phones)
		l.TextScaled = true -- TextWrapped off after TextScaled turns scaling off: the PC chips fell to 8 px
		chip.Visible = false
		task.delay(0.45 + 0.06 * i, function()
			if summaryToken == tok and inSummary then
				chip.Visible = true
				UITheme.pop(chip, 0.5, 0.25)
			end
		end)
	end

	el.Tap.Visible = false
	if tapPulse then
		tapPulse:Cancel()
		tapPulse = nil
		el.Tap.Size = TAP_SIZE
	end
	task.delay(0.6, function()
		if summaryToken ~= tok or not inSummary then
			return
		end
		armed = true
		el.Catcher.Visible = true
		el.Tap.Visible = true
		if UITheme.pulse and not tapPulse then
			tapPulse = UITheme.pulse(el.Tap, { period = 0.8, scale = 1.06 })
		end
	end)
end

-- top of the pet card (with the rarity ribbon above it) as a fraction of the camera viewport height, so CutsceneClient
-- can frame the pet above it: the card takes the bottom third of a phone screen but only the bottom fifth on PC
function RevealUI.CardTop(): number?
	local card, cam = el.Card, workspace.CurrentCamera
	for k = 2, math.min(cardsShown, #cards) do -- Day 13: the highest of the cards in use (two rows for five or six pets)
		if cards[k].Card.AbsolutePosition.Y < card.AbsolutePosition.Y then
			card = cards[k].Card
		end
	end
	if not (card and cam and cam.ViewportSize.Y > 0) then
		return nil
	end
	local inset = game:GetService("GuiService"):GetGuiInset() -- the gui sits under the top bar
	return (card.AbsolutePosition.Y + inset.Y - card.AbsoluteSize.Y * 0.2) / cam.ViewportSize.Y
end

-- bottom of the teaser line as a fraction of the camera viewport height (CutsceneClient frames the Secret hero under it)
function RevealUI.TeaserBottom(): number?
	local t, cam = el.Teaser, workspace.CurrentCamera
	if not (t and cam and cam.ViewportSize.Y > 0) then
		return nil
	end
	local inset = game:GetService("GuiService"):GetGuiInset() -- the gui sits under the top bar
	return (t.AbsolutePosition.Y + t.AbsoluteSize.Y + inset.Y) / cam.ViewportSize.Y
end

-- left edge of the rewards card as a fraction of the camera viewport width (CutsceneClient frames the scene left of it)
function RevealUI.SummaryLeft(): number?
	local sum, cam = el.Summary, workspace.CurrentCamera
	if not (sum and cam and cam.ViewportSize.X > 0) then
		return nil
	end
	local inset = game:GetService("GuiService"):GetGuiInset()
	return (sum.AbsolutePosition.X + inset.X) / cam.ViewportSize.X
end

function RevealUI.SetSkipVisible(visible)
	skipWanted = visible == true
	refreshSkip()
end

-- the bars' gui also carries the lids and the veil: on while anything of it shows
local function barsShown()
	if barsGui then
		barsGui.Enabled = barsOn or (el.Veil ~= nil and el.Veil.Visible) or (el.LidTop ~= nil and el.LidTop.Visible)
	end
end

-- cinematic letterbox bars slide in from the top / bottom edges (out with on = false)
function RevealUI.SetBars(on)
	on = on == true
	if barsOn == on or not bars[1] then
		return
	end
	barsOn = on
	barsGui.Enabled = true
	tween(bars[1], 0.35, { Position = UDim2.fromScale(0.5, if on then BAR_H else 0) })
	tween(bars[2], 0.35, { Position = UDim2.fromScale(0.5, if on then 1 - BAR_H else 1) })
	if not on then -- parked bars sit past the screen edge: switch the gui off once they are out
		task.delay(0.4, function()
			if not barsOn then
				barsShown()
			end
		end)
	end
end

local function ladGem(i, lit)
	local g = el.LadGems and el.LadGems[i]
	if not g then
		return nil
	end
	local c = if lit then g.Color else C.Charcoal
	-- the gradient carries the colour (UITheme.gradient keeps the frame itself white)
	g.Grad.Color = ColorSequence.new(UITheme.shade(c, if lit then 0.4 else 0.1), UITheme.shade(c, if lit then -0.18 else -0.1))
	g.Gem.BackgroundTransparency = if lit then 0 else 0.3
	g.Stroke.Color = if lit then C.Black else Color3.fromRGB(170, 180, 205) -- an empty slot keeps a pale rim over the sky
	g.Stroke.Transparency = if lit then 0 else 0.25
	g.Lit = lit
	return g
end

function RevealUI.LadderShow()
	if not el.Ladder then
		return
	end
	ladToken += 1
	for i = 1, #LADDER do
		ladGem(i, false)
	end
	el.LadName.Text = ""
	hideCards()
	el.Ladder.Visible = true
	UITheme.pop(el.Ladder, 0.8, 0.25)
end

function RevealUI.LadderStep(i)
	local g = ladGem(i, true)
	if not g then
		return
	end
	ladToken += 1
	el.LadName.Text = string.upper(LADDER[i])
	el.LadName.TextColor3 = UITheme.shade(g.Color, 0.25)
	UITheme.pop(g.Slot, 0.4, 0.22)
	UITheme.pop(el.LadName, 0.75, 0.18)
end

-- the next gem flickers between dim and half-lit until LadderLock (or the next LadderStep) settles it
function RevealUI.LadderTry(i)
	local g = el.LadGems and el.LadGems[i]
	if not g then
		return
	end
	ladToken += 1
	local tok = ladToken
	el.LadName.Text = string.upper(LADDER[i - 1] or "") .. "..."
	if reduced() then
		return
	end
	task.spawn(function()
		local on = false
		while ladToken == tok and el.Ladder.Visible do
			on = not on
			local c = if on then UITheme.shade(g.Color, -0.35) else C.Charcoal
			g.Grad.Color = ColorSequence.new(UITheme.shade(c, 0.1), UITheme.shade(c, -0.1))
			task.wait(0.09)
		end
		if not g.Lit then
			ladGem(i, false) -- back to dim unless a step or the lock lit it meanwhile
		end
	end)
end

function RevealUI.LadderLock(i)
	local g = ladGem(i, true)
	if not g then
		return
	end
	ladToken += 1
	for j = i + 1, #LADDER do
		ladGem(j, false)
	end
	el.LadName.Text = string.upper(LADDER[i]) .. "!"
	el.LadName.TextColor3 = UITheme.shade(g.Color, 0.25)
	UITheme.pop(g.Slot, 0.2, 0.4)
	UITheme.pop(el.LadName, 0.55, 0.32)
end

function RevealUI.LadderHide()
	ladToken += 1
	if el.Ladder then
		el.Ladder.Visible = false
	end
end

-- the wake-up -----------------------------------------------------------------------------------------------------------

local veilToken = 0
function RevealUI.Veil(alpha, color)
	local v = el.Veil
	if not v then
		return
	end
	veilToken += 1
	if color then
		v.BackgroundColor3 = color
	end
	v.BackgroundTransparency = 1 - alpha
	v.Visible = alpha > 0.001
	barsShown()
end

function RevealUI.Lids(open)
	if not el.LidTop then
		return
	end
	local on = open < 0.999
	el.LidTop.Visible, el.LidBottom.Visible, el.Eye.Visible = on, on, on and open > 0.002
	if on then
		local h = LIDS.H * open
		el.Eye.Size = UDim2.fromScale(LIDS.W, h)
		-- the plain covers start a hair inside the picture's own black rim, so no line shows between them
		el.LidTop.Position = UDim2.fromScale(0.5, 0.5 - h * 0.495)
		el.LidBottom.Position = UDim2.fromScale(0.5, 0.5 + h * 0.495)
	end
	barsShown()
end

function RevealUI.TapSkips(on)
	tapSkips = on == true
	if el.Catcher and not inSummary then
		el.Catcher.Visible = tapSkips
	end
end

local oddsToken = 0
local function oddsFade(seconds, a0, a1)
	oddsToken += 1
	local tok = oddsToken
	local parts = {}
	for _, l in { el.OddsRarity, el.OddsNumber } do
		for _, s in l:GetDescendants() do
			if s:IsA("UIStroke") then
				table.insert(parts, s)
			end
		end
		table.insert(parts, l)
	end
	local function set(a)
		for _, p in parts do
			if p:IsA("UIStroke") then
				p.Transparency = a
			else
				p.TextTransparency = a
			end
		end
	end
	set(a0)
	el.OddsLine.Visible = true
	task.spawn(function()
		local t0 = os.clock()
		while oddsToken == tok and os.clock() - t0 < seconds do
			local u = (os.clock() - t0) / seconds
			set(a0 + (a1 - a0) * u * u * (3 - 2 * u))
			task.wait()
		end
		if oddsToken == tok then
			set(a1)
			el.OddsLine.Visible = a1 < 1
		end
	end)
end

-- the rarity's name and the roll's real odds fade in; the number counts up to its value (not with Reduced Motion)
function RevealUI.ShowOdds(pet, seconds, count)
	local rar = PetsConfig.Rarities[if type(pet) == "table" then pet.Rarity else ""]
	if not rar or not el.OddsLine then
		return
	end
	local loud = rar.Tier >= 5
	el.OddsRarity.Text = string.upper(pet.Rarity) .. (if loud then "!" else "")
	el.OddsRarity.TextColor3 = UITheme.shade(rar.Color, 0.2)
	el.OddsNumber.TextColor3 = if rar.Tier >= 3 then UITheme.shade(rar.Color, 0.35) else C.White
	local n = tonumber(pet.OneIn)
	local climb = n ~= nil and not pet.Guaranteed and count ~= nil and count > 0 and not reduced()
	if pet.Guaranteed then
		el.OddsNumber.Text = "GUARANTEED"
	elseif climb then
		countOneIn(el.OddsNumber, n, count) -- Day 13: the slow exponential climb (OddsSeconds says how long)
	elseif n then
		UITheme.animate(el.OddsNumber, 0, function() end) -- stop a climb still running
		el.OddsNumber.Text = "1 in " .. LuckMath.FormatOneIn(n)
	else
		el.OddsNumber.Text = ""
	end
	oddsFade(math.max(seconds, 0.01), 1, 0)
	if climb then -- it lands: the number punches and the camera takes a hit by the rarity
		local tok = oddsToken
		task.delay(count, function()
			if oddsToken == tok and el.OddsLine.Visible then
				UITheme.pop(el.OddsNumber, 1.4, 0.3)
				Impact.Hit(0.1 + 0.5 * (rar.Tier - 1) / 6, rar.Color)
			end
		end)
	end
end

-- Day 13: lay out n cards before they show, so the camera frames the pets above the right height (CardTop)
function RevealUI.PrepareCards(n)
	n = math.clamp(math.floor(tonumber(n) or 1), 1, 8)
	if not gui then
		return
	end
	for k = #cards + 1, n do
		cards[k] = makeCard("PetCard" .. k)
	end
	cardsShown = n
	placeCards(n)
end

function RevealUI.HideOdds(seconds)
	if el.OddsLine and el.OddsLine.Visible then
		oddsFade(math.max(seconds, 0.01), 0, 1)
	end
end

-- short rarity-coloured tint over the scene (under the cards); capped at 0.3 opacity, none with Reduced Motion
function RevealUI.Flash(color, strength)
	local f = el.Flash
	if not f or reduced() or typeof(color) ~= "Color3" then
		return
	end
	f.BackgroundColor3 = color
	f.BackgroundTransparency = 1 - math.clamp(tonumber(strength) or 0.22, 0, 0.3)
	f.Visible = true
	local tw = TweenService:Create(f, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 })
	tw.Completed:Once(function()
		if f.BackgroundTransparency >= 0.99 then -- a newer flash may be running
			f.Visible = false
		end
	end)
	tw:Play()
end

-- one-line anticipation tease ("Something stirs..."); nil fades it out
function RevealUI.Teaser(text)
	if not el.Teaser then
		return
	end
	if type(text) == "string" and text ~= "" then
		el.Teaser.Text = text
		-- the SKIP pill (repeat reveals) shares the line's height at the top right: keep the line left of it
		local gw = (el.Teaser.Parent :: any).AbsoluteSize.X
		local w = 0.8
		if el.Skip and el.Skip.Visible and gw > 0 then
			w = math.clamp(2 * (el.Skip.AbsolutePosition.X / gw - 0.5 - 0.01), 0.3, 0.8)
		end
		el.Teaser.Size = UDim2.fromScale(w, el.Teaser.Size.Y.Scale)
	end
	local a = if type(text) == "string" and text ~= "" then 0 else 1
	local d = if a == 1 then 0.15 else 0.4 -- out fast: a 0.4 s fade still showed over the rewards card sliding in
	tween(el.Teaser, d, { TextTransparency = a })
	if el.TeaserStroke then
		tween(el.TeaserStroke, d, { Transparency = a })
	end
end

-- first-time section card: crest in the section colours, SECTION UNLOCKED, the zone name, reward callouts popping in
-- one by one. reward = HubServer.AwardBreakthroughs table ({ ZoneId, Name, ...ZonesConfig.Breakthrough fields }).
function RevealUI.ShowMilestone(reward)
	if not gui or type(reward) ~= "table" then
		return
	end
	local z = tonumber(reward.ZoneId) or 1
	local zone = ZonesConfig.Get(z)
	local accent = if zone and zone.Colors and zone.Colors.Accent then zone.Colors.Accent else C.Gold
	el.MsCrestGrad.Color = ColorSequence.new(UITheme.shade(accent, 0.35), UITheme.shade(accent, -0.3))
	el.MsNumeral.Text = NUMERALS[z] or tostring(z)
	el.MsName.Text = string.upper(tostring(reward.Name or UIText.zoneName(z)))
	el.MsName.TextColor3 = UITheme.shade(accent, 0.45)
	local lines = {}
	for part in string.gmatch(UIText.breakthrough(reward), "[^,]+") do
		table.insert(lines, (string.gsub(part, "^%s+", "")))
	end
	for i, pill in el.MsRewards do
		pill.Visible = false
		local lbl = pill:FindFirstChild("Label")
		if lbl then
			lbl.Text = lines[i] or ""
		end
	end
	hideCards()
	el.Milestone.Visible = true
	Impact.Hit(1, accent)
	UITheme.pop(el.MsPanel, 0.7, 0.3)
	UITheme.pop(el.MsCrest, 0.3, 0.45)
	UITheme.pop(el.MsRibbon, 0.5, 0.35)
	msToken += 1
	local tok = msToken
	for i = 1, math.min(#lines, #el.MsRewards) do
		task.delay(0.45 + 0.3 * i, function()
			if msToken == tok and el.Milestone.Visible then
				el.MsRewards[i].Visible = true
				UITheme.pop(el.MsRewards[i], 0.5, 0.3)
			end
		end)
	end
end

function RevealUI.HideMilestone()
	msToken += 1
	if el.Milestone then
		el.Milestone.Visible = false
	end
end

function RevealUI.Hide()
	inSummary, armed = false, false
	RevealUI.LadderHide()
	RevealUI.HideMilestone()
	RevealUI.Teaser(nil)
	RevealUI.SetBars(false)
	RevealUI.TapSkips(false)
	RevealUI.Lids(1)
	local v = el.Veil
	if v and v.Visible then -- whatever is still covered comes back softly
		veilToken += 1
		local tok = veilToken
		local tw = TweenService:Create(v, TweenInfo.new(0.35), { BackgroundTransparency = 1 })
		tw.Completed:Once(function()
			if veilToken == tok then
				v.Visible = false
				barsShown()
			end
		end)
		tw:Play()
	end
	if el.OddsLine then
		oddsToken += 1
		el.OddsLine.Visible = false
	end
	summaryToken += 1
	skipWanted = false
	if not gui then
		return
	end
	if tapPulse then
		tapPulse:Cancel()
		tapPulse = nil
		el.Tap.Size = TAP_SIZE
	end
	hideCards()
	el.Summary.Visible = false
	el.Catcher.Visible = false
	refreshSkip()
end

return RevealUI
