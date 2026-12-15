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
local SUM_NAVY = Color3.fromRGB(30, 38, 66) -- Day 14: the rewards card body under its gold header (Snipe's shop window)
local SUM_HEAD, SUM_ROW, SUM_GAP = 0.17, 0.115, 0.025 -- rewards card header, row height and row gap (card heights)

local gui = nil
local el = {}
local skipWanted = false
local inSummary = false
local armed = false
local summaryToken = 0
local tapPulse = nil

local CARD_R = 2.6 -- pet card width / height
local SUM_R = 1.3 -- summary panel width / height
local TAP_SIZE = UDim2.fromScale(0.6, 0.075)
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
	-- Day 14 (owner: "needs a severe revamp", the colours, the big unfinished icons and the small Best text): Snipe for
	-- Baddies' window look. A gold header bar over a deep navy slab that ShowSummary cuts off under the last line shown,
	-- plain rows with a small icon and a big number, a plain "Best 1 in N" line and the run's boosts as tags.
	local back = UITheme.panel(sum, { Name = "Back", Color = SUM_NAVY, Size = UDim2.fromScale(1, 1), ZIndex = 4, Stroke = 0.012, Corner = 0.06 })
	back.AnchorPoint = Vector2.new(0.5, 0)
	back:SetAttribute("AnchorReason", "top edge: ShowSummary cuts the slab off under the last line shown")
	back.Position = UDim2.fromScale(0.5, 0)
	el.Back = back
	local panel = UITheme.frame(sum, { Name = "Panel", Transparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 5 })
	el.Panel = panel
	-- on the full-height panel, not the slab: the slab's height animates and would squash the bar
	el.Title = UITheme.header(panel, "REWARDS", "HeaderGold", SUM_HEAD, 0.06)

	-- rows: icon a little taller than the text, number and name on one line, left aligned at the same edge
	local function row(name, icon, y, color)
		local _, _, l = UITheme.iconLabel(panel, icon, { Name = name, Ratio = 0.84 * SUM_R / SUM_ROW, IconScale = 1.0, Size = UDim2.fromScale(0.84, SUM_ROW), Position = UDim2.fromScale(0.5, y), Text = "", Color = color, Stroke = 0.13, ZIndex = 7 })
		return l
	end
	el.StardustText = row("Stardust", "icon_stardust", 0.28, C.Cash)
	el.WingText = row("WingPower", "icon_wingpower", 0.28 + SUM_ROW + SUM_GAP, C.Cyan)
	el.BestText = row("Best", "icon_star", 0.28 + 2 * (SUM_ROW + SUM_GAP), C.White)
	el.BestRow = el.BestText.Parent
	-- the run's boosts: up to four tags in one row (x4 Overdrive, x2 Wing Power, +20% Pet, x1.25 Luck)
	el.Boosts = UITheme.frame(panel, { Name = "Boosts", Transparency = 1, Size = UDim2.fromScale(0.9, 0.085), Position = UDim2.fromScale(0.5, 0.7), ZIndex = 7, Visible = false })
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.HorizontalAlignment = Enum.HorizontalAlignment.Center
	list.VerticalAlignment = Enum.VerticalAlignment.Center
	list.Padding = UDim.new(0.02, 0)
	list.Parent = el.Boosts

	local bt, _, btGrad = UITheme.ribbon(panel, { Name = "Breakthrough", Text = "BREAKTHROUGH!", Color = Color3.fromRGB(233, 66, 206), Size = UDim2.fromScale(0.93, 0.13), Position = UDim2.fromScale(0.5, 0.54), ZIndex = 8, Visible = false })
	el.Break, el.BreakGrad = bt, btGrad
	local btLabel = bt:FindFirstChild("Label")
	if btLabel then
		btLabel.Size = UDim2.fromScale(0.95, 0.74) -- "BREAKTHROUGH! RAINBOW CLOUDLANDS" wrapped and clipped at 12 px on phones
	end
	el.BreakText = UITheme.label(panel, { Name = "BreakReward", Text = "", Color = C.Gold, Size = UDim2.fromScale(0.86, 0.075), Position = UDim2.fromScale(0.5, 0.66), ZIndex = 8, Stroke = 0.1 })
	el.BreakText.Visible = false
	el.Tap = UITheme.label(panel, { Name = "TapToContinue", Text = "Tap to continue", Size = TAP_SIZE, Position = UDim2.fromScale(0.5, 0.91), ZIndex = 8, Stroke = 0.1 })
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
	local sw = math.min(0.66 * k, 0.9 * mt.W / mt.H, 0.86 * SUM_R)
	sw = math.max(0.78 * sw, math.min(sw, (right - 0.41) * mt.W / mt.H))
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
			RevealUI.ShowSummary({ Stardust = 1100, WingPower = 50, Boosts = if qa == "boosts" then { { Text = "x2 Overdrive", Kind = "Purple" }, { Text = "x2 Wing Power", Kind = "Gold" } } else nil },
				if qa == "break" then { Name = "Rainbow Cloudlands", ZoneId = 2 } else nil, { "a" }, { { OneIn = 62 } })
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

-- rewards = { Stardust, WingPower }; breakthroughReward = HubServer reward table ({ ZoneId, Name, ...fields }) or nil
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
	UITheme.countTo(el.StardustText, 0, tonumber(rewards.Stardust) or 0, 1.0, { Prefix = "+" })
	UITheme.countTo(el.WingText, 0, tonumber(rewards.WingPower) or 0, 1.0, { Prefix = "+" })

	local hasBreak = type(breakthroughReward) == "table"
	el.Break.Visible = hasBreak
	el.BreakText.Visible = hasBreak
	if hasBreak then
		local lbl = el.Break:FindFirstChild("Label")
		if lbl then
			lbl.Text = "BREAKTHROUGH! " .. string.upper(tostring(breakthroughReward.Name or UIText.zoneName(breakthroughReward.ZoneId)))
		end
		local reward = UIText.breakthrough(breakthroughReward)
		el.BreakText.Text = if reward ~= "" then reward else "New section reached!"
	end
	-- Day 11: the run's rarest roll stays on the summary; Day 14: a plain row like the others
	local best = 0
	for _, p in (if type(rolled) == "table" then rolled else {}) do
		best = math.max(best, if type(p) == "table" then tonumber(p.OneIn) or 0 else 0)
	end
	el.BestRow.Visible = best > 0
	el.BestText.Text = if best > 0 then "Best: 1 in " .. LuckMath.FormatOneIn(best) else ""
	-- rows top to bottom: Stardust, Wing Power, Best, the breakthrough ribbon + its reward, the boost tags
	local y = 0.28 + (if best > 0 then 2 else 1) * (SUM_ROW + SUM_GAP) + SUM_ROW / 2
	if hasBreak then
		el.Break.Position = UDim2.fromScale(0.5, y + SUM_GAP + 0.065)
		el.BreakText.Position = UDim2.fromScale(0.5, y + SUM_GAP + 0.17)
		y += SUM_GAP + 0.21
	end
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
		table.insert(tags, { Text = (if UIText.mult then UIText.mult(luck) else string.format("x%.2f", luck)) .. " Luck", Kind = "Lime" })
	end
	el.Boosts.Visible = #tags > 0
	if #tags > 0 then
		local n = math.min(#tags, 4)
		local tw = math.min(0.31, (0.9 - 0.02 * (n - 1)) / n) / 0.9
		for i = 1, n do
			local tag = UITheme.pill(el.Boosts, { Name = "Boost" .. i, Kind = tags[i].Kind or "Purple", Text = tags[i].Text, Size = UDim2.fromScale(tw, 1), Corner = 0.5, Stroke = 0.08, TextStroke = 0.12, LayoutOrder = i, ZIndex = 8 })
			local tl = tag:FindFirstChild("Label")
			if tl then
				tl.TextWrapped = false -- one line that shrinks to fit ("x2 Wing Power" wrapped and lost "Power" on phones)
			end
		end
		el.Boosts.Position = UDim2.fromScale(0.5, y + SUM_GAP + 0.0425)
		y += SUM_GAP + 0.085
	end
	-- the slab ends under the last line shown and the tap prompt follows it
	local bottom = y
	el.Tap.Position = UDim2.fromScale(0.5, bottom + 0.065)
	local h = bottom + 0.14
	if UITheme.Motion and UITheme.Motion.reduced then
		el.Back.Size = UDim2.fromScale(1, h)
	else
		el.Back.Size = UDim2.fromScale(0.8, h * 0.8)
		TweenService:Create(el.Back, TweenInfo.new(0.28, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1, h) }):Play()
	end
	el.Tap.Visible = false
	if tapPulse then
		tapPulse:Cancel()
		tapPulse = nil
		el.Tap.Size = TAP_SIZE
	end
	UITheme.pop(el.Panel, 0.8, 0.28)
	if hasBreak then
		UITheme.pop(el.Break, 0.5, 0.4)
	end
	summaryToken += 1
	local tok = summaryToken
	task.delay(0.5, function()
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
