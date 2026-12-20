--!nocheck
-- RevealUI (S5, Wave 1; CONTRACTS 11b), driven by CutsceneClient (S2) on ScreenGui "RevealUI" (DisplayOrder 50):
--   Mount(playerGui)  ShowPet(rolledPet, i, n)  ShowSummary(rewards, breakthroughReward, newIndexIds, rolledPets)
--   SetSkipVisible(visible)  Hide()  Signals: SkipPressed(), ContinuePressed()
-- Pet card (bottom centre, Day 16: bare text as in Snipe for Baddies): mutation / size / rarity in their colours, the big
-- pet name in a rarity gradient, the green "+N/s" income with one dark pill (the roll's odds "1 in 420" and the income
-- multiplier x8, or AUTO-DELETED), a tilted NEW! badge, i/n count. Summary (bottom centre, bare text):
-- +Stardust (green) and +Wing Power (cyan) count-ups, the section reward text, the best pet's odds, the run's boosts,
-- "tap to continue". ContinuePressed fires
-- once per summary on a tap / click anywhere or ButtonA / Space / Enter, armed 0.5 s after the summary appears.
-- Day 21 (owner: "I already told you multiple times to remove the guaranteed text"): no GUARANTEED anywhere; a placed
-- pet shows its real "1 in N" like any other. SizeSlam(word, top, bottom, k): a big pet's size word (SizeBeat).
-- Day 16 (owner: "Remove the skip button and just have it so that clicking skips it, show the sign similar to the other
-- game too"): no SKIP pill. While a skip is allowed (SetSkipVisible / TapSkips) a tap or click anywhere skips, and a
-- pulsing "Tap anywhere to skip" sign sits in the bottom letterbox bar, as Steal an Egg's; hidden in the summary.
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
local SUM_INK = Color3.fromRGB(28, 14, 56) -- Day 15: the rewards showcase's outlines, caption tabs and glow (deep plum)
local SUM_FONT = Enum.Font.LuckiestGuy -- Day 15: the chunky cartoon face for the title and the counts
local BOOST_H = 0.11 -- boost chip row height (Day 16: 0.09 of the lower summary fell under 12 px on phones)
-- Day 22 (owner's north star: the UI is Tap Simulator REBORN's): its dark pill, its navy box and its turned pink NEW tag
-- Day 23: the popups' navy boxes and pills are the window chrome's (UITheme.Look, read when each is built)
local NEW_PAIR = { Color3.fromRGB(255, 122, 162), Color3.fromRGB(240, 34, 79) }
local NEW_TILT = 8
-- Day 24 (owner, 2026-12-18: "The unlock look ... doesnt really fit ... make it more clean like tap simulator
-- reborn"): the plate behind a name plate is its foot now, straight under it in the plate's deep hue (TSR's buttons
-- and cards stand on a darker lip); it was a black plate turned -2.5 degrees, one more edge beside the plate's own
local BACK_TILT = 0
-- the one ink of every name and value (ScreenKit Kit.INK: TSR-05's #003546)
local INK = Color3.fromRGB(0, 53, 70)
-- TSR-01's popup title "Updates": gold #FFC900 over #FFB500 on a near-black outline
local TITLE_GOLD = { Color3.fromRGB(255, 214, 0), Color3.fromRGB(255, 174, 0) }

local gui = nil
local el = {}
local oddsArt = {} -- Day 16: the glow and rays behind the odds number -> their shown opacity (oddsFade fades them)
local skipWanted = false
local inSummary = false
local armed = false
local summaryToken = 0
local tapPulse = nil

local CARD_R = 2.6 -- pet card width / height
local SUM_R = 2.4 -- rewards text block width / height (Day 16: a low strip at the bottom, was a 1.5 showcase)
local TAP_SIZE = UDim2.fromScale(0.6, 0.075)
local MS_R = 1.25 -- milestone card width / height
local BAR_H = 0.09 -- letterbox bar height (share of the full screen)
local NUMERALS = { "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX" }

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
	if (tapSkips or skipWanted) and not inSummary then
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

-- Day 13 (owner: "have the pets be revealed in parallel"): one card per pet. makeCard builds one; cards[1] is also el.*
local cards = {}
local cardsShown = 1 -- how many of them the last ShowPet / ShowPets laid out (CardTop frames above the highest)
local lastMt = nil

-- ScreenKit (the Pets screen's rarity fill, the feather burst), asked for at use: this module never waits on the kit
local function kit()
	local m = script.Parent:FindFirstChild("ScreenKit")
	local ok, k = pcall(require, m)
	return if m and ok and type(k) == "table" then k else nil
end

-- a dark pill that hugs its text. The label keeps a fixed box on `holder`, so its text size never depends on the pill;
-- the pill's width follows the text. Returns (holder, label): pop or turn the holder.
-- Day 24: TSR-01's "Dec 13" pill, one dark colour (fillCard gives it the card's deep hue) inside a white edge, white
-- words outlined in the pill's own colour
local function tag(parent, name, pos, size, z)
	local holder = UITheme.frame(parent, { Name = name, Transparency = 1, Size = size, Position = pos, ZIndex = z })
	local pill = UITheme.frame(holder, { Name = "Pill", Color = UITheme.Look.Edge, ZIndex = 1 })
	UITheme.corner(pill, 0.5)
	UITheme.outline(pill, { Dark = C.White, LightAlpha = 0, Share = 0.0026 })
	local label = UITheme.label(holder, { Name = "Text", Text = "", Size = UDim2.fromScale(1, 0.66), ZIndex = 2, Stroke = 0.1 })
	local function fit()
		local hw, hh = holder.AbsoluteSize.X, holder.AbsoluteSize.Y
		if hw > 0 then
			pill.Size = UDim2.fromScale(math.clamp((label.TextBounds.X + 0.9 * hh) / hw, 0.2, 1), 1)
		end
	end
	label:GetPropertyChangedSignal("TextBounds"):Connect(fit)
	holder:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	return holder, label
end

-- one sweep of light across a rounded frame (a white child with its corner and a moving see-through band)
local function sheenOn(frame, corner)
	local sh = UITheme.frame(frame, { Name = "Sheen", Color = C.White, ZIndex = 3 })
	UITheme.corner(sh, corner)
	local g = Instance.new("UIGradient")
	g.Rotation = 20
	g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 1), NumberSequenceKeypoint.new(0.5, 0.45), NumberSequenceKeypoint.new(0.6, 1), NumberSequenceKeypoint.new(1, 1) })
	g.Offset = Vector2.new(-1, 0)
	g.Parent = sh
	return g
end

-- Day 22 (owner: "The section unlocked and pets unlocked UI looks terrible ... the outline looks ugly, the text dont match
-- the colors"; docs/PETS_SCREEN_PLAN.md section 6): the revealed pet's name plate, in Tap Simulator REBORN's look. A
-- plate in the pet's rarity fill (a round burst of rays behind the name; the one border, dark outside and light
-- inside, in the rarity's own deep shade) over a darker plate turned a little. The name is white with that deep shade
-- as its outline; the mutation / size / rarity words sit in a dark pill on the plate's top edge, the odds in one on
-- its bottom edge, NEW! is a turned tag on its top right corner. What it says is still Day 17's (owner: "it should only
-- say the rarity and chances"). Body is a see-through holder, so the card pops without touching the laid-out cluster.
local function makeCard(cardName)
	local c = {}
	local card = UITheme.cluster(gui, cardName, Vector2.new(0.5, 1), "pinned to the bottom centre under the revealed pet", 5)
	card.Visible = false
	c.Card = card
	local body = UITheme.frame(card, { Name = "Body", ZIndex = 5, Transparency = 1 })
	c.CardBody = body
	-- Day 24: the foot (Back) is the plate's own shape a little lower, in its deep hue: one solid tile with a lip
	c.Back = UITheme.frame(body, { Name = "Back", Color = C.Black, Size = UDim2.fromScale(0.93, 0.62), Position = UDim2.fromScale(0.5, 0.555), ZIndex = 1 })
	UITheme.corner(c.Back, 0.3)
	local plate = UITheme.frame(body, { Name = "Plate", Color = C.White, Size = UDim2.fromScale(0.93, 0.62), Position = UDim2.fromScale(0.5, 0.52), ZIndex = 2 })
	c.PlateGrad = UITheme.gradient(plate, { C.White, C.White }, 90)
	UITheme.corner(plate, 0.3)
	-- the one edge, the deep hue, no light line and no gloss band (TSR's tiles and buttons)
	c.Edge = UITheme.outline(plate, { LightAlpha = 0, Share = 0.0036 })
	UITheme.rays(plate, { Alpha = 0.2, Size = 0.96, ZIndex = 1 }) -- as tall as the plate, in its middle: nothing to clip
	c.Sheen = sheenOn(plate, 0.3)
	c.Name = UITheme.label(plate, { Name = "PetName", Text = "", Size = UDim2.fromScale(0.9, 0.62), ZIndex = 4, Stroke = 0.13 })
	c.NameStroke = c.Name:FindFirstChildOfClass("UIStroke")
	c.Tag, c.Small = tag(body, "Rarity", UDim2.fromScale(0.3, 0.2), UDim2.fromScale(0.52, 0.21), 6)
	c.Small.RichText = true
	-- Day 24 (owner: shorten the words): one line that shrinks to fit, never a wrapped second line that gets cut
	-- Day 24: TextScaled wraps a long tag onto a cut second line; fillCard sizes its height so one line is the biggest fit
	c.Odds, c.PillText = tag(body, "Odds", UDim2.fromScale(0.5, 0.85), UDim2.fromScale(0.5, 0.21), 6)
	c.PillText.TextColor3 = Color3.fromRGB(252, 228, 84) -- the stat card's gold (Kit.TEXT.Gold)
	local K = kit()
	-- TSR-01's NEW: hot pink-red on a deep edge, turned
	local new = if K then K.tsrPill(body, { Name = "New", Kind = "Pink", Text = "NEW!", Size = UDim2.fromScale(0.17, 0.25), Position = UDim2.fromScale(0.9, 0.2), ZIndex = 10, Visible = false, Corner = 0.3, TextStroke = 0.12 })
		else UITheme.pill(body, { Name = "New", Color = NEW_PAIR[2], Text = "NEW!", Size = UDim2.fromScale(0.17, 0.25), Position = UDim2.fromScale(0.9, 0.2), ZIndex = 10, Visible = false, Corner = 0.3, Gloss = false, TextStroke = 0.12 })
	new.Rotation = NEW_TILT
	c.New = new
	c.Count = if K then K.tsrPill(body, { Name = "Count", Kind = "Navy", Text = "1/1", Size = UDim2.fromScale(0.12, 0.17), Position = UDim2.fromScale(0.1, 0.85), ZIndex = 10, Visible = false })
		else UITheme.pill(body, { Name = "Count", Color = UITheme.Look.Well[2], Text = "1/1", Size = UDim2.fromScale(0.12, 0.17), Position = UDim2.fromScale(0.1, 0.85), ZIndex = 10, Visible = false, Stroke = 0.08, Gloss = false })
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
	local sum = UITheme.cluster(gui, "Summary", Vector2.new(0.5, 1), "pinned to the bottom centre over the letterbox bar", 5)
	sum.Visible = false
	el.Summary = sum
	-- Day 16 (owner: copy Snipe for Baddies' look, its bare "RANGE: 11,434" text): the Day 15 showcase's tiles, glow and
	-- rays went. Bare outlined text in a low strip at the bottom centre: the title in a chunky font, the two amounts with
	-- their icons counting up, the best pet's odds in its rarity colour, the run's boosts as chips and a grey hint.
	local panel = UITheme.frame(sum, { Name = "Panel", Transparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 5 })
	el.Panel = panel

	local title = UITheme.label(panel, { Name = "Title", Text = "LANDED!", Font = SUM_FONT, Size = UDim2.fromScale(0.7, 0.2), Position = UDim2.fromScale(0.5, 0.1), ZIndex = 10, Stroke = 0.14 })
	local tStroke = title:FindFirstChildOfClass("UIStroke")
	if tStroke then
		tStroke.Color = SUM_INK
	end
	el.TitleGrad = Instance.new("UIGradient")
	el.TitleGrad.Rotation = 90
	el.TitleGrad.Parent = title
	UITheme.shadowText(title, { Offset = 0.09, Alpha = 0.45, Color = SUM_INK })
	el.Title = title
	el.BreakText = UITheme.label(panel, { Name = "BreakReward", Text = "", Color = C.Gold, Size = UDim2.fromScale(0.92, 0.09), Position = UDim2.fromScale(0.5, 0.25), ZIndex = 10, Stroke = 0.12 })
	el.BreakText.Visible = false

	-- one amount: its icon and a big count-up in the HUD's own colours (Stardust green, Wing Power blue)
	local function amount(name, icon, pair, x)
		local row, _, l = UITheme.iconLabel(panel, icon, { Name = name, Size = UDim2.fromScale(0.42, 0.26), Position = UDim2.fromScale(x, 0.47), Ratio = 0.42 * SUM_R / 0.26, IconScale = 1, Stroke = 0.12, ZIndex = 9 })
		l.Font = SUM_FONT
		local st = l:FindFirstChildOfClass("UIStroke")
		if st then
			st.Color = SUM_INK
		end
		UITheme.gradient(l, pair, 90)
		return { Row = row, Amount = l }
	end
	el.SumAmounts = {
		Stardust = amount("Stardust", "icon_cash", { Color3.fromHex("#8CFF4F"), Color3.fromHex("#1FB83A") }, 0.27), -- the HUD's Stardust green
		Wing = amount("WingPower", "icon_wingpower", { Color3.fromHex("#4FE0FF"), Color3.fromHex("#1F6BFF") }, 0.73),
	}
	el.SumBest = UITheme.label(panel, { Name = "Best", Text = "", Size = UDim2.fromScale(0.86, 0.12), Position = UDim2.fromScale(0.5, 0.7), ZIndex = 10, Stroke = 0.12 })
	el.SumBest.Visible = false

	-- the run's boosts: up to four chips in one row (x4 Overdrive, x2 Wing Power, +20% Pet, x1.25 Luck)
	el.Boosts = UITheme.frame(panel, { Name = "Boosts", Transparency = 1, Size = UDim2.fromScale(0.98, BOOST_H), Position = UDim2.fromScale(0.5, 0.83), ZIndex = 9, Visible = false })
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.HorizontalAlignment = Enum.HorizontalAlignment.Center
	list.VerticalAlignment = Enum.VerticalAlignment.Center
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Padding = UDim.new(0.015, 0)
	list.Parent = el.Boosts
	el.Tap = UITheme.label(panel, { Name = "TapToContinue", Text = "tap to continue", Color = Color3.fromRGB(210, 212, 210), Size = TAP_SIZE, Position = UDim2.fromScale(0.5, 0.95), ZIndex = 10, Stroke = 0.1 }) -- Day 16: Snipe's small grey hint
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
	el.OddsRarity = UITheme.label(odds, { Name = "Rarity", Text = "", Size = UDim2.fromScale(1, 0.3), Position = UDim2.fromScale(0.5, 0.16), ZIndex = 13, Stroke = 0.1 })
	el.OddsNumber = UITheme.label(odds, { Name = "Number", Text = "", Size = UDim2.fromScale(1, 0.55), Position = UDim2.fromScale(0.5, 0.6), ZIndex = 13, Stroke = 0.09 })
	-- Day 16: Snipe's pink burst behind "1 in 31": a soft glow and still rays in the rarity colour (Rare and up, ShowOdds)
	table.clear(oddsArt)
	local oddsGlow = UITheme.glow(odds, UDim2.fromScale(0.5, 0.6), UDim2.fromScale(0.5, 1.5), C.White, 0.7, 11)
	local oddsRays = UITheme.rays(odds, { Alpha = 0.4, Size = 1.6, Position = UDim2.fromScale(0.5, 0.6), ZIndex = 12 })
	if oddsGlow then
		oddsGlow.Visible = false
		oddsArt[oddsGlow] = 0.7
	end
	if oddsRays then
		oddsRays.Visible = false
		oddsArt[oddsRays] = 0.4
	end

	------------------------------------------------------------------------------------------------ size word
	-- Day 21: a big pet's size word (SizeSlam): TFA's bold outlined catch text in the size's colours, rays behind it
	local sw = UITheme.cluster(gui, "SizeWord", nil, nil, 14)
	sw.Visible = false
	el.SizeWord = sw
	el.SizeRays = UITheme.rays(sw, { Alpha = 0.45, Size = 1.5, Position = UDim2.fromScale(0.5, 0.5), ZIndex = 14, Spin = 9 })
	el.SizeText = UITheme.label(sw, { Name = "Word", Text = "", Font = SUM_FONT, Size = UDim2.fromScale(1, 0.8), Position = UDim2.fromScale(0.5, 0.5), ZIndex = 15, Stroke = 0.16 })
	el.SizeScale = Instance.new("UIScale")
	el.SizeScale.Parent = sw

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
	-- Day 22 (owner: remake it fully; docs/PETS_SCREEN_PLAN.md section 6): the first-time section card in Tap Simulator
	-- REBORN's look and our own theme. A navy box over a darker plate turned a little; a banner in the section's colours
	-- with turning rays and a winged crest (our wings behind a round medal with the section's numeral); the title in a
	-- gold gradient, turned and breaking the box's top left corner; a turned NEW! tag; the section's name in a gradient
	-- of its own colour with its deep shade as outline; the rewards as dark chips with a dot in that colour.
	local ms = UITheme.cluster(gui, "Milestone", nil, nil, 20)
	ms.Visible = false
	el.Milestone = ms
	local mp = UITheme.frame(ms, { Name = "Panel", Transparency = 1, ZIndex = 20 }) -- everything is in here: the exit shrinks it
	el.MsPanel = mp
	el.MsScale = Instance.new("UIScale")
	el.MsScale.Parent = mp
	-- Day 24 (owner: the unlock look "doesnt really fit ... make it more clean"): the box is the windows' own glass
	-- panel (UITheme.Look) with their edge and a soft shadow; the black plate turned behind it is gone (MsBack stays
	-- as an empty frame for the code that still moves it)
	el.MsBack = UITheme.frame(mp, { Name = "Back", Color = C.Black, Transparency = 1, ZIndex = 1 })
	local L = UITheme.Look
	local box = UITheme.glass(mp, { Name = "Box", ZIndex = 2, Corner = 0.08, Alpha = L.Alpha, Tint = L.Panel, Lift = L.Lift, Sink = L.Sink })
	el.MsBox = box
	UITheme.outline(box, { Dark = L.Edge, LightAlpha = L.Light })
	if L.Depth then
		-- Day 25 (the slab look): the box is a solid slab as the windows are; MsBack is its side, in the Wall colour a
		-- little lower, outlined, with the soft shadow under it
		el.MsBack.BackgroundColor3, el.MsBack.BackgroundTransparency = L.Wall, 0
		UITheme.corner(el.MsBack, 0.08)
		UITheme.outline(el.MsBack, { Dark = L.Edge, LightAlpha = 0 })
		UITheme.shadow(el.MsBack, { Alpha = 0.32 })
	else
		UITheme.shadow(box, { Alpha = 0.32 })
	end
	local banner = UITheme.frame(mp, { Name = "Banner", Color = C.White, Size = UDim2.fromScale(0.93, 0.4), Position = UDim2.fromScale(0.5, 0.245), ZIndex = 3 })
	el.MsBanner = banner
	el.MsBannerGrad = UITheme.gradient(banner, { C.White, C.White }, 90)
	UITheme.corner(banner, 0.14)
	el.MsBannerEdge = UITheme.outline(banner, { LightAlpha = 0, Share = 0.003 }) -- ShowMilestone: the section's deep hue
	UITheme.rays(banner, { Alpha = 0.3, Size = 0.98, Spin = 26, ZIndex = 1 }) -- as tall as the banner: inside its round corners
	-- the winged crest: its own holder (it drops in), the wings behind the medal (they unfold)
	local crest = UITheme.frame(mp, { Name = "Crest", Transparency = 1, Size = UDim2.fromScale(0.5, 0.36), Position = UDim2.fromScale(0.5, 0.245), ZIndex = 4 })
	el.MsCrest = crest
	-- our wings icon, one half each side of the medal, so the crest is three medals wide (they spread out from behind it)
	el.MsWings = {}
	local wingId = UITheme.asset("icon_wings")
	for _, side in if wingId then { -1, 1 } else {} do
		local w = Instance.new("ImageLabel")
		w.Name = if side < 0 then "WingL" else "WingR"
		w.AnchorPoint = CENTER
		w.BackgroundTransparency = 1
		w.Image = wingId
		w.ImageRectOffset = Vector2.new(if side < 0 then 0 else 128, 0)
		w.ImageRectSize = Vector2.new(128, 256)
		w.ZIndex = 1
		local rest = { Label = w, Size = UDim2.fromScale(0.3, 1.05), Position = UDim2.fromScale(0.5 + side * 0.27, 0.48), Turn = side * 10 }
		w.Size, w.Position, w.Rotation = rest.Size, rest.Position, rest.Turn
		w.Parent = crest
		table.insert(el.MsWings, rest)
	end
	local medal = UITheme.frame(crest, { Name = "Medal", Color = C.White, Size = UDim2.fromScale(0.62, 0.62), Position = UDim2.fromScale(0.5, 0.52), ZIndex = 2 })
	medal.SizeConstraint = Enum.SizeConstraint.RelativeYY
	UITheme.gradient(medal, { Color3.fromRGB(255, 247, 176), Color3.fromRGB(255, 181, 46) }, 90)
	UITheme.corner(medal, 0.5)
	UITheme.outline(medal, { Dark = Color3.fromRGB(92, 46, 8), LightAlpha = 0.85 })
	el.MsNumeral = UITheme.label(medal, { Name = "Numeral", Text = "II", Size = UDim2.fromScale(0.66, 0.56), ZIndex = 3, Stroke = 0.12 })
	el.MsNumeral:FindFirstChildOfClass("UIStroke").Color = Color3.fromRGB(122, 60, 8)
	UITheme.gradText(el.MsNumeral, { C.White, Color3.fromRGB(255, 233, 168) })
	-- TSR-01's title: upright, saturated gold on a near-black outline, over the box's top left corner
	el.MsTitle = UITheme.label(mp, { Name = "Title", Text = "Section Unlocked!", Size = UDim2.fromScale(0.74, 0.13), Position = UDim2.fromScale(0.34, 0.012), ZIndex = 6, Stroke = 0.15 })
	el.MsTitle:FindFirstChildOfClass("UIStroke").Color = Color3.fromRGB(9, 11, 19)
	UITheme.gradText(el.MsTitle, TITLE_GOLD)
	local K = kit()
	local msNew = if K then K.tsrPill(mp, { Name = "New", Kind = "Pink", Text = "NEW!", Size = UDim2.fromScale(0.2, 0.1), Position = UDim2.fromScale(0.94, 0.03), ZIndex = 7, Corner = 0.3, TextStroke = 0.12 })
		else UITheme.pill(mp, { Name = "New", Color = NEW_PAIR[2], Text = "NEW!", Size = UDim2.fromScale(0.2, 0.1), Position = UDim2.fromScale(0.94, 0.03), ZIndex = 7, Corner = 0.3, Gloss = false, TextStroke = 0.12 })
	msNew.Rotation = NEW_TILT
	el.MsNew = msNew
	-- the section's name: white in the one ink (TSR-01's "Christmas World" is white on a dark outline)
	el.MsName = UITheme.label(mp, { Name = "ZoneName", Text = "", Size = UDim2.fromScale(0.9, 0.125), Position = UDim2.fromScale(0.5, 0.53), ZIndex = 5, Stroke = 0.13 })
	el.MsNameStroke = el.MsName:FindFirstChildOfClass("UIStroke")
	if el.MsNameStroke then
		el.MsNameStroke.Color = INK
	end
	el.MsRewards = {}
	for i = 1, 3 do
		local chip = UITheme.frame(mp, { Name = "Reward" .. i, Color = C.White, Size = UDim2.fromScale(0.76, 0.092), Position = UDim2.fromScale(0.5, 0.56 + i * 0.106), ZIndex = 5, Visible = false })
		UITheme.gradient(chip, UITheme.Look.Well, 90)
		chip.BackgroundTransparency = UITheme.Look.WellAlpha or 0 -- the glass's own well (TSR-01's lower cards: no strokes)
		UITheme.corner(chip, 0.34)
		UITheme.outline(chip, { Dark = UITheme.Look.Edge, LightAlpha = 0, Share = 0.002 })
		local dot = UITheme.frame(chip, { Name = "Dot", Color = C.White, Size = UDim2.fromScale(0.42, 0.42), Position = UDim2.fromScale(0.07, 0.5), ZIndex = 2 })
		dot.SizeConstraint = Enum.SizeConstraint.RelativeYY
		UITheme.corner(dot, 0.5)
		UITheme.gradient(dot, { C.White, C.White }, 90)
		local cl = UITheme.label(chip, { Name = "Label", Text = "", Size = UDim2.fromScale(0.8, 0.64), Position = UDim2.fromScale(0.54, 0.5), ZIndex = 2, Stroke = 0.1 })
		cl.TextColor3 = Color3.fromRGB(228, 252, 252) -- TSR's label white (Kit.TEXT.Tag), in the one ink
		cl:FindFirstChildOfClass("UIStroke").Color = INK
		el.MsRewards[i] = chip
	end

	------------------------------------------------------------------------------------------------ skip sign
	-- white with a dark outline, breathing 1 -> 1.07; the full-screen catcher under everything takes the tap
	el.SkipHint = UITheme.label(gui, { Name = "SkipHint", Text = "Tap anywhere to skip", ZIndex = 7, Stroke = 0.12 })
	el.SkipHint.Visible = false
	local pulse = Instance.new("UIScale")
	pulse.Parent = el.SkipHint
	TweenService:Create(pulse, TweenInfo.new(0.7, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Scale = 1.07 }):Play()
end

-- k cards side by side, bottom centre (Day 12: clear of the bottom letterbox bar, as the ladder): up to four in one row,
-- five and six in two rows of three; the rarest takes the middle of the bottom row. One card keeps its Day 12 size.
local function placeCards(k)
	local mt = lastMt
	if not mt then
		return
	end
	local cw = math.min((if k == 1 then 0.8 else 0.62) * (if mt.Touch then mt.Soft else 1), 0.9 * mt.W / mt.H) -- Day 16: one pet reads as big as Snipe's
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
			-- 1.3 card heights a row: the upper card clears the lower one's small line (Day 16: the ribbon went)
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
	-- Day 16: the rewards text sits at the bottom centre over the bar like Snipe's RANGE counter, so the camera centres
	-- the shot (SummaryLeft gives nil); on a 20:9 phone it spans about 0.21..0.79 of the width, clear of both thumb corners
	local sw = math.min(0.9 * k, 0.92 * mt.W / mt.H)
	el.Summary.Size = UDim2.fromScale(sw, sw / SUM_R)
	el.Summary.Position = UDim2.fromScale(0.5, 1 - BAR_H - 0.012)
	-- the section card: centred a little above the middle (Day 16: bare text, the shot is centred now)
	local mw = math.min(0.62 * k, 0.9 * mt.W / mt.H, 0.8 * MS_R)
	el.Milestone.Size = UDim2.fromScale(mw, mw / MS_R)
	el.Milestone.Position = UDim2.fromScale(0.5, 0.42)
	local th = if mt.Touch then 0.07 else 0.055
	el.Teaser.Size = UDim2.fromScale(0.8, th)
	-- just under the top letterbox bar (BAR_H of the full screen; this gui starts below the top bar inset): at 0.17 the
	-- Secret hero shot had to frame the Colossal dragon half as big to keep the rider's wings off the line
	local inset = game:GetService("GuiService"):GetGuiInset().Y
	el.Teaser.Position = UDim2.fromScale(0.5, math.max(0, (BAR_H * (mt.H + inset) - inset) / mt.H) + 0.012 + th / 2)
	local ow = math.min(0.6 * k, 0.9 * mt.W / mt.H)
	el.OddsLine.Size = UDim2.fromScale(ow, ow * 0.34)
	el.OddsLine.Position = UDim2.fromScale(0.5, el.Teaser.Position.Y.Scale - th / 2 + 0.01)
	-- Day 21: the size word a little above the middle, under the odds and over the pet's head
	local zw = math.min(0.75 * k, 0.9 * mt.W / mt.H)
	el.SizeWord.Size = UDim2.fromScale(zw, zw / 3.6)
	el.SizeWord.Position = UDim2.fromScale(0.5, 0.36)
	-- the skip sign: centred in the bottom letterbox bar (BAR_H of the full screen), clear of the pet cards
	local sh = if mt.Touch then 0.06 else 0.042
	el.SkipHint.Size = UDim2.fromScale(0.6, sh)
	el.SkipHint.Position = UDim2.fromScale(0.5, math.min(1 - sh / 2, ((1 - BAR_H / 2) * (mt.H + inset) - inset) / mt.H))
end

local function refreshSkip()
	if not el.SkipHint then
		return
	end
	local on = (skipWanted or tapSkips) and not inSummary
	if on and not el.SkipHint.Visible then
		local last = UserInputService:GetLastInputType()
		el.SkipHint.Text = if last == Enum.UserInputType.Touch then "Tap anywhere to skip"
			elseif string.find(last.Name, "Gamepad") then "Press A to skip"
			else "Click anywhere to skip"
	end
	el.SkipHint.Visible = on
	if not inSummary and el.Catcher then
		el.Catcher.Visible = on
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
			-- a real summary shows while the cutscene has the HUD and touch controls off (CutsceneClient.setHud)
			local hudGui = playerGui:FindFirstChild("HUD")
			if hudGui then
				hudGui.Enabled = qa == ""
			end
			game:GetService("GuiService").TouchControlsEnabled = qa == ""
			if qa == "" then
				RevealUI.Hide()
				return
			end
			RevealUI.ShowSummary({ Stardust = 1100, WingPower = 50, Boosts = if qa == "boosts" then { { Text = "x2 Overdrive", Kind = "Purple", Icon = "icon_overdrive" }, { Text = "x2 Wing Power", Kind = "Gold", Icon = "icon_wingpower" } } else nil },
				if qa == "break" then { Name = "Rainbow Cloudlands", ZoneId = 2 } else nil, { "a" }, if qa == "plain" then {} else { { OneIn = 62, Rarity = "Epic" } })
		end)
		-- QA seam (unlock captures): QAMilestone = a section number shows its first-time card, 0 hides it
		lp:GetAttributeChangedSignal("QAMilestone"):Connect(function()
			local z = tonumber(lp:GetAttribute("QAMilestone")) or 0
			if z < 1 then
				RevealUI.HideMilestone()
				return
			end
			local zone = ZonesConfig.Get(z)
			local bt = if zone and type(zone.Breakthrough) == "table" then table.clone(zone.Breakthrough) else {}
			bt.ZoneId, bt.Name = z, if zone then zone.Name else nil
			RevealUI.ShowMilestone(bt)
		end)
		-- QA seam (reward captures): QAPet = "one" shows the odds and one pet card, "three" three cards, "" hides them
		lp:GetAttributeChangedSignal("QAPet"):Connect(function()
			local qa = tostring(lp:GetAttribute("QAPet") or "")
			local lion = { Uid = "qa1", SpeciesId = "CosmicLion", Rarity = "Legendary", SizeTier = "Massive", MutMod = "Golden", IsNew = true, OneIn = 62 }
			-- Day 16: a real reveal turns the thumbstick and jump button off (CutsceneClient.setHud); so does the capture
			game:GetService("GuiService").TouchControlsEnabled = qa ~= "one" and qa ~= "three"
			local hudGui = playerGui:FindFirstChild("HUD") -- and the HUD (its tutorial line sat over the odds)
			if hudGui then
				hudGui.Enabled = qa ~= "one" and qa ~= "three"
			end
			if qa == "one" then
				RevealUI.ShowOdds(lion, 0.01)
				RevealUI.ShowPet(lion, 1, 1)
			elseif qa == "three" then
				RevealUI.ShowPets({ lion, { Uid = "qa2", SpeciesId = "ThunderOwl", Rarity = "Rare", IsNew = true, OneIn = 8.3 }, { Uid = "qa3", SpeciesId = "SkyChick", Rarity = "Common", OneIn = 1.8 } })
			else
				RevealUI.HideOdds(0.01)
				RevealUI.Hide()
			end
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
		f:SetAttribute("AnchorReason", "eyelid closes from its own screen edge to the middle")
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
		if ((tapSkips or skipWanted) and not inSummary or inSummary and armed) and (kc == Enum.KeyCode.ButtonA or kc == Enum.KeyCode.Space or kc == Enum.KeyCode.Return) then
			fireContinue()
		end
	end)
	return gui
end

-- rolledPet = CONTRACTS RolledPet { Uid, SpeciesId, Rarity, SizeTier, Scale, MutMod, IsNew, AutoDeleted }
-- Day 13 (owner: "reveal the rng slower ... a slow ramp up similar to a exponential"): how long the "1 in N" climbs.
-- Day 17 (owner: "it should take 5 seconds minimum, modifiers and rarity make it scale up"): 5 s at the least, 0.7 s
-- more for every power of ten of the shown N (LuckMath.ShownOneIn: rarity x size x mutation), 11 s at most: 1 in 5
-- 5 s, 1 in 1K 6.6 s, 1 in 5M 9.2 s, 1 in 1B 10.8 s. A Guaranteed or auto-deleted pet keeps the old short climb.
function RevealUI.OddsSeconds(n, pet)
	n = math.max(LuckMath.ShownOneIn(tonumber(n) or 1, pet), 1)
	if type(pet) == "table" and (pet.Guaranteed or pet.AutoDeleted) then
		return math.clamp(1 + 0.3 * math.log10(n), 1, 3)
	end
	return math.clamp(4.5 + 0.7 * math.log10(n), 5, 11)
end
-- the climb itself: 1 in N^(u^1.6), so it goes through the powers of ten at a steadily quickening rate, creeping at first
-- and racing at the end. A WakeReveal tick lands on each power of ten (OddsTicks).
RevealUI.OddsCurve = 1.6
local function countOneIn(label, n, seconds, pet)
	n = LuckMath.ShownOneIn(n, pet)
	UITheme.animate(label, seconds, function(u)
		label.Text = "1 in " .. LuckMath.FormatOneIn(n ^ (u ^ RevealUI.OddsCurve))
	end)
end

local function hideCards(from)
	for k = from or 1, #cards do
		cards[k].Card.Visible = false
	end
end

-- a dark colour (the Cosmic mutation's navy) lightened so it reads over the scene with its black outline
local function tinted(text, color)
	if 0.299 * color.R + 0.587 * color.G + 0.114 * color.B < 0.35 then
		color = UITheme.shade(color, 0.45)
	end
	return string.format('<font color="#%s">%s</font>', color:ToHex(), text)
end

-- Day 24 (owner, phone: "GOLDEN MASSIVE LEGENDARY" was cut): shorter words on the card's small tag only
local SHORT = { Legendary = "LEGEND", Golden = "GOLD", Uncommon = "UNCOMMON" }
local function short(word: string): string
	return string.upper(SHORT[word] or word)
end

-- TextScaled picks two lines when the box is tall for the text: give the label the height at which one line fills
-- its width, so a second line could only be smaller (UIValidate keeps TextScaled on)
local TextService = game:GetService("TextService")
local lineWidth: { [string]: number } = {} -- plain tag text -> its width at text size 100
local choices: { [Instance]: { { string } } } = setmetatable({}, { __mode = "k" }) :: any -- label -> { plain, rich } longest first
local MIN_PX = 12 -- UITheme.textSize's floor: below it the label wraps instead of shrinking
local function fitLine(label: TextLabel)
	local holder = label.Parent :: GuiObject
	local list = choices[label]
	if not (holder and list) or holder.AbsoluteSize.Y <= 0 then
		return
	end
	-- the longest wording that still fits one line at the floor size (a narrow phone card drops the rarity word;
	-- the plate's colour still says it)
	local pick, w = if lineWidth[list[1][1]] then list[#list] else list[1], nil -- unmeasured yet: full words meanwhile
	for _, v in list do
		local vw = lineWidth[v[1]]
		if vw and holder.AbsoluteSize.X * 0.9 * 100 / vw >= MIN_PX then
			pick, w = v, vw
			break
		end
	end
	w = w or lineWidth[pick[1]]
	label.Text = pick[2]
	if w then
		local ratio = holder.AbsoluteSize.X / holder.AbsoluteSize.Y -- the same at any pop scale, not across screen shapes
		label.Size = UDim2.fromScale(1, math.clamp(ratio * 0.9 * 100 / w, 0.25, 0.66))
	end
end
local function oneLine(label: TextLabel, list: { { string } })
	local first = not choices[label]
	choices[label] = list
	if first then
		(label.Parent :: GuiObject):GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
			fitLine(label)
		end)
	end
	fitLine(label)
	for _, v in list do
		if not lineWidth[v[1]] then
			task.spawn(function()
				local params = Instance.new("GetTextBoundsParams")
				params.Text = v[1]
				params.Font = label.FontFace
				params.Size = 100
				params.Width = 100000
				local ok, b = pcall(TextService.GetTextBoundsAsync, TextService, params)
				if ok and b.X > 0 then
					lineWidth[v[1]] = b.X
					if choices[label] == list then -- a newer card may have refilled it meanwhile
						fitLine(label)
					end
				end
			end)
		end
	end
end

local function fillCard(c, rolledPet, i, n)
	local def = PetsConfig.Get(tostring(rolledPet.SpeciesId or ""))
	local rarName = if PetsConfig.Rarities[rolledPet.Rarity] then rolledPet.Rarity else "Common"
	local rar = PetsConfig.Rarities[rarName]
	-- Day 16: Snipe's small "DIAMOND" over the name: mutation, size and rarity, each in its own colour
	local words, plain = {}, {}
	local mutId = rolledPet.MutMod
	local mut = if mutId and mutId ~= "None" then PetsConfig.Mutations[mutId] else nil
	if mut then
		table.insert(plain, short(PetsConfig.MutLabel(mutId)))
		table.insert(words, tinted(short(PetsConfig.MutLabel(mutId)), mut.Color))
	end
	local size = PetsConfig.Sizes[rolledPet.SizeTier or "Normal"] or PetsConfig.Sizes.Normal
	if size ~= PetsConfig.Sizes.Normal then
		table.insert(plain, short(rolledPet.SizeTier))
		table.insert(words, tinted(short(rolledPet.SizeTier), size.Pair[2]))
	end
	table.insert(plain, short(rarName))
	table.insert(words, tinted(short(rarName), UITheme.shade(rar.Color, 0.2)))
	local full = { table.concat(plain, " "), table.concat(words, " ") }
	if #words > 2 then -- mutation + size + rarity: offer the two bonus words alone for narrow cards
		oneLine(c.Small, { full, { plain[1] .. " " .. plain[2], words[1] .. " " .. words[2] } })
	else
		oneLine(c.Small, { full })
	end
	-- everything on the plate is the rarity's own colour family; the name's deep outline carries it on a pale fill
	-- Day 24: the Pets tiles' TSR colours (Kit.tsrTone): the bright bezel colour as the plate, its deep hue as the edge,
	-- the foot and the tags; the name white in the one ink
	local base = rar.Color
	local Kit = kit()
	local tone = if Kit then Kit.tsrTone(rarName) else nil
	local deep = if tone then tone.Edge else UITheme.shade(base, -0.74)
	c.PlateGrad.Color = if tone then tone.Rim else ColorSequence.new(UITheme.shade(base, 0.36), base)
	c.Back.BackgroundColor3 = deep
	c.Edge.Color = deep
	c.Tag.Pill.BackgroundColor3 = deep
	c.Odds.Pill.BackgroundColor3 = deep
	for _, l in { c.Small, c.PillText } do
		local st = l:FindFirstChildOfClass("UIStroke")
		if st then
			st.Color = deep
		end
	end
	if c.NameStroke then
		c.NameStroke.Color = INK
	end
	c.Name.TextColor3 = C.White
	c.Name.Text = string.upper(if def then def.Name else tostring(rolledPet.SpeciesId or "???"))

	-- Day 17 (owner: "Too much bulk ... it should only say the rarity and chances"): no income or multiplier on the card,
	-- only the rarity words above the name and one dark pill with the roll's odds
	local oneIn = tonumber(rolledPet.OneIn)
	-- Day 21: a Guaranteed pet shows its real odds too, never the word
	local pill = if rolledPet.AutoDeleted then "AUTO-DELETED"
		elseif oneIn then "1 in " .. LuckMath.FormatOneIn(LuckMath.ShownOneIn(oneIn, rolledPet))
		else nil
	c.PillText.Text = pill or ""
	c.Odds.Visible = pill ~= nil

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
	-- the tags settle one after another, the back plate swings to its turn and a light sweeps the plate
	UITheme.pop(c.Tag, 0.3, 0.38)
	UITheme.pop(c.Odds, 0.3, 0.44)
	if reduced() then
		c.Back.Rotation = BACK_TILT
	else
		c.Back.Rotation = 0
		TweenService:Create(c.Back, TweenInfo.new(0.34, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, 0.06), { Rotation = BACK_TILT }):Play()
		c.Sheen.Offset = Vector2.new(-1, 0)
		TweenService:Create(c.Sheen, TweenInfo.new(0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, false, 0.22), { Offset = Vector2.new(1, 0) }):Play()
	end
	if c.New.Visible then
		UITheme.pop(c.New, 0.3, 0.5)
		if UITheme.wiggle then
			task.delay(0.5, function()
				if c.New.Visible then
					UITheme.wiggle(c.New, { deg = 12, base = NEW_TILT })
				end
			end)
		end
		if Kit and type(Kit.feathers) == "function" then -- a new pet: feathers puff off the tag
			Kit.feathers(c.CardBody, UDim2.fromScale(0.9, 0.2), UITheme.shade(base, 0.4), 8, 12)
		end
	end
	return rar
end

function RevealUI.ShowPet(rolledPet, i, n)	return rar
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

	-- Day 16: the two amounts count up a beat apart, then the best roll's "1 in N" in that pet's rarity colour
	local best, bestRarity, bestPet = 0, nil, nil
	for _, p in (if type(rolled) == "table" then rolled else {}) do
		local n = if type(p) == "table" then tonumber(p.OneIn) or 0 else 0
		if n > best then
			best, bestRarity, bestPet = n, p.Rarity, p
		end
	end
	-- Day 17 (owner: "Remove the Best hatch, Stats, and things under it, it should only say the rarity and chances"): no
	-- count-ups and no boost chips; one line, the rarest roll's rarity and its "1 in N", where the amounts were
	for _, a in el.SumAmounts do
		a.Row.Visible = false
	end
	el.SumBest.Visible = false
	el.SumBest.Position = UDim2.fromScale(0.5, 0.47)
	el.SumBest.Size = UDim2.fromScale(0.9, 0.2)
	if best > 0 then
		local r = bestRarity and PetsConfig.Rarities[bestRarity]
		el.SumBest.Text = (if r then string.upper(tostring(bestRarity)) .. "  " else "") .. "1 in " .. LuckMath.FormatOneIn(LuckMath.ShownOneIn(best, bestPet))
		el.SumBest.TextColor3 = if r then UITheme.shade(r.Color, 0.2) else C.White
		task.delay(0.38, function()
			if summaryToken == tok and inSummary then
				el.SumBest.Visible = true
				UITheme.pop(el.SumBest, 0.5, 0.3)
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
	el.Boosts.Visible = false
	local count = 0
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

-- top of the pet card as a fraction of the camera viewport height, so CutsceneClient can frame the pet above it: the
-- card takes the bottom third of a phone screen but only the bottom fifth on PC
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
	return (card.AbsolutePosition.Y + inset.Y - card.AbsoluteSize.Y * 0.05) / cam.ViewportSize.Y -- Day 16: no ribbon above it now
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

-- left edge of the rewards card as a fraction of the camera viewport width (CutsceneClient frames the scene left of it).
-- Day 16: the rewards are a strip at the bottom centre now, so there is no edge to frame beside: nil centres the shot.
function RevealUI.SummaryLeft(): number?
	return nil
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
	refreshSkip()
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
		for img, alpha in oddsArt do
			img.ImageTransparency = 1 - (1 - a) * alpha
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
	el.OddsNumber.TextColor3 = C.White -- Day 16: white as Snipe's "1 in 31"; the burst behind it carries the colour
	for img in oddsArt do
		img.ImageColor3 = rar.Color
		img.Visible = rar.Tier >= 3
	end
	local n = tonumber(pet.OneIn)
	local climb = n ~= nil and not pet.Guaranteed and count ~= nil and count > 0 and not reduced()
	if climb then -- Day 21: no GUARANTEED: a placed pet shows its real odds without the climb
		countOneIn(el.OddsNumber, n, count, pet) -- Day 13: the slow exponential climb (OddsSeconds says how long)
	elseif n then
		UITheme.animate(el.OddsNumber, 0, function() end) -- stop a climb still running
		el.OddsNumber.Text = "1 in " .. LuckMath.FormatOneIn(LuckMath.ShownOneIn(n, pet))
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

-- Day 21 (owner: "a reveal animation for larger pets, similar to the throw food for animals"): the size word ("HUGE!")
-- slams down from twice its size with a twist, the rays in the size's colour burst open behind it, it holds and fades.
-- top / bottom = the size's gradient (PetsConfig.Sizes[..].Pair); k = 0 (Large) .. 1 (Colossal): bigger, longer.
local slamToken = 0
function RevealUI.SizeSlam(word, top, bottom, k)
	local w, l = el.SizeWord, el.SizeText
	if not w or type(word) ~= "string" or typeof(top) ~= "Color3" or typeof(bottom) ~= "Color3" then
		return
	end
	k = math.clamp(tonumber(k) or 0, 0, 1)
	slamToken += 1
	local tok = slamToken
	l.Text = word
	UITheme.gradText(l, { top, bottom })
	local st = l:FindFirstChildOfClass("UIStroke")
	if st then
		st.Color = UITheme.shade(bottom, -0.78)
		st.Transparency = 0
	end
	l.TextTransparency = 0
	local rays = el.SizeRays
	local still = reduced()
	local size = 1 + 0.2 * k
	el.SizeScale.Scale = if still then size else 2.3
	w.Rotation = if still then 0 else -16
	w.Visible = true
	if rays then
		rays.ImageColor3 = bottom
		rays.ImageTransparency = 0.35
		rays.Size = UDim2.fromScale(if still then 1.5 else 0.4, if still then 1.5 else 0.4)
	end
	if not still then
		local slam = TweenInfo.new(0.24, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
		TweenService:Create(el.SizeScale, slam, { Scale = size }):Play()
		TweenService:Create(w, slam, { Rotation = -5 }):Play()
		if rays then
			TweenService:Create(rays, TweenInfo.new(0.45, Enum.EasingStyle.Quart, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1.5 + 0.4 * k, 1.5 + 0.4 * k) }):Play()
		end
	end
	task.delay(1 + 0.6 * k, function()
		if tok ~= slamToken then
			return
		end
		tween(l, 0.3, { TextTransparency = 1 })
		if st then
			tween(st, 0.3, { Transparency = 1 })
		end
		if rays then
			tween(rays, 0.3, { ImageTransparency = 1 })
		end
		task.delay(0.32, function()
			if tok == slamToken then
				w.Visible = false
			end
		end)
	end)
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
		el.Teaser.Size = UDim2.fromScale(0.8, el.Teaser.Size.Y.Scale)
	end
	local a = if type(text) == "string" and text ~= "" then 0 else 1
	local d = if a == 1 then 0.15 else 0.4 -- out fast: a 0.4 s fade still showed over the rewards card sliding in
	tween(el.Teaser, d, { TextTransparency = a })
	if el.TeaserStroke then
		tween(el.TeaserStroke, d, { Transparency = a })
	end
end

-- first-time section card (build: "section milestone"). reward = HubServer.AwardBreakthroughs table ({ ZoneId, Name,
-- ...ZonesConfig.Breakthrough fields }). In: the back plate swings in, the box follows, the crest drops and its wings
-- unfold, the title stamps, then the name, the NEW! tag and the reward chips one by one. Out: it shrinks and rises.
function RevealUI.ShowMilestone(reward)
	if not gui or type(reward) ~= "table" then
		return
	end
	local z = tonumber(reward.ZoneId) or 1
	local zone = ZonesConfig.Get(z)
	local accent = if zone and zone.Colors and zone.Colors.Accent then zone.Colors.Accent else C.Gold
	local light, deep = UITheme.shade(accent, 0.6), UITheme.shade(accent, -0.74)
	el.MsBannerGrad.Color = ColorSequence.new(light, accent)
	el.MsBannerEdge.Color = deep
	el.MsNumeral.Text = NUMERALS[z] or tostring(z)
	el.MsName.Text = string.upper(tostring(reward.Name or UIText.zoneName(z)))
	local lines = {}
	for part in string.gmatch(UIText.breakthrough(reward), "[^,]+") do
		table.insert(lines, (string.gsub(part, "^%s+", "")))
	end
	local n = math.min(#lines, #el.MsRewards)
	for i, chip in el.MsRewards do
		chip.Visible = false
		chip.Label.Text = lines[i] or ""
		chip.Dot.UIGradient.Color = ColorSequence.new(light, accent)
	end
	-- the box ends under its last chip
	local h = if n == 0 then 0.64 else 0.62 + n * 0.106
	el.MsBox.Size, el.MsBox.Position = UDim2.fromScale(1, h), UDim2.fromScale(0.5, h / 2)
	if UITheme.Look.Depth then -- the slab's side: the box's own shape, a little lower
		el.MsBack.Size, el.MsBack.Position = el.MsBox.Size, UDim2.fromScale(0.5, h / 2 + 0.03)
	else
		el.MsBack.Size, el.MsBack.Position = UDim2.fromScale(1.025, h * 1.04), UDim2.fromScale(0.5, h / 2 + 0.012)
	end
	hideCards()
	msToken += 1
	local tok = msToken
	local calm = reduced()
	el.MsScale.Scale = 1
	el.MsPanel.Position = UDim2.fromScale(0.5, 0.5)
	el.Milestone.Visible = true
	Impact.Hit(1, accent)
	local rest = { el.MsCrest, el.MsTitle, el.MsNew, el.MsName }
	for _, g in rest do
		g.Visible = calm
	end
	for _, w in el.MsWings do
		w.Label.Size, w.Label.Position, w.Label.Rotation = w.Size, w.Position, w.Turn
	end
	if calm then
		for i = 1, n do
			el.MsRewards[i].Visible = true
		end
		return
	end
	local function at(t, fn)
		task.delay(t, function()
			if msToken == tok and el.Milestone.Visible then
				fn()
			end
		end)
	end
	UITheme.pop(el.MsBox, 0.6, 0.34)
	UITheme.pop(el.MsBack, 0.6, 0.34)
	UITheme.pop(el.MsBanner, 0.6, 0.36)
	at(0.12, function()
		local home = UDim2.fromScale(0.5, 0.245)
		el.MsCrest.Visible = true
		el.MsCrest.Position = home - UDim2.fromScale(0, 0.4)
		TweenService:Create(el.MsCrest, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = home }):Play()
		for _, w in el.MsWings do
			w.Label.Size, w.Label.Position, w.Label.Rotation = UDim2.fromScale(0.08, 0.3), UDim2.fromScale(0.5, 0.5), 0
			TweenService:Create(w.Label, TweenInfo.new(0.38, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, 0.18), { Size = w.Size, Position = w.Position, Rotation = w.Turn }):Play()
		end
	end)
	at(0.26, function()
		el.MsTitle.Visible = true
		UITheme.pop(el.MsTitle, 1.6, 0.22)
	end)
	at(0.38, function()
		el.MsName.Visible = true
		UITheme.pop(el.MsName, 0.5, 0.28)
	end)
	at(0.42, function()
		el.MsNew.Visible = true
		UITheme.pop(el.MsNew, 0.3, 0.3)
		if UITheme.wiggle then
			UITheme.wiggle(el.MsNew, { deg = 12, base = NEW_TILT })
		end
	end)
	for i = 1, n do
		at(0.45 + 0.3 * i, function()
			el.MsRewards[i].Visible = true
			UITheme.pop(el.MsRewards[i], 0.5, 0.3)
		end)
	end
end

function RevealUI.HideMilestone()
	msToken += 1
	local tok = msToken
	local ms = el.Milestone
	if not ms or not ms.Visible then
		return
	end
	if reduced() then
		ms.Visible = false
		return
	end
	local info = TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	TweenService:Create(el.MsScale, info, { Scale = 0.85 }):Play()
	TweenService:Create(el.MsPanel, info, { Position = UDim2.fromScale(0.5, 0.42) }):Play()
	task.delay(0.16, function()
		if msToken == tok then
			ms.Visible = false
		end
	end)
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
	if el.SizeWord then -- Day 21
		slamToken += 1
		el.SizeWord.Visible = false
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
