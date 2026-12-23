--!nocheck
-- RevealUI (S5, Wave 1; CONTRACTS 11b), driven by CutsceneClient (S2) on ScreenGui "RevealUI" (DisplayOrder 50):
--   Mount(playerGui)  ShowPet(rolledPet, i, n)  ShowSummary(rewards, breakthroughReward, newIndexIds, rolledPets)
--   SetSkipVisible(visible)  Hide()  Signals: SkipPressed(), ContinuePressed()
-- Pet card (bottom centre): UI/PetCard, the pet itself in its tier's moving world with its name, tier and odds. The card of
-- a section reached for the first time: UI/SectionCard. Summary (bottom centre, bare text):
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
-- HideMilestone() show the first-time section card.
-- Day 4 rarity ladder (the build-up before the catch, in the pet card's place at the bottom centre): LadderShow() seven
-- dim gems Common..Secret, LadderStep(i) lights gem i and names the rarity above the row, LadderTry(i) makes the next
-- gem flicker (will it climb?), LadderLock(i) settles on the pet's rarity, LadderHide(). Flash(color) is a short
-- rarity-coloured screen tint at the catch (never above 0.3 opacity; off with Reduced Motion).
-- Day 10 wake-up (Pets/WakeReveal sets these every frame): Veil(alpha, color?, storm?) a full-screen cover, Lids(open) the eyelids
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
local PetCard = require(script.Parent:WaitForChild("PetCard"))
local SectionCard = require(script.Parent:WaitForChild("SectionCard"))

local RevealUI = {}
RevealUI.SkipPressed = Signal.new()
RevealUI.ContinuePressed = Signal.new()

local CENTER = Vector2.new(0.5, 0.5)
local C = UITheme.Colors
local SUM_INK = Color3.fromRGB(28, 14, 56) -- Day 15: the rewards showcase's outlines, caption tabs and glow (deep plum)
local BOOST_H = 0.11 -- boost chip row height (Day 16: 0.09 of the lower summary fell under 12 px on phones)
local gui = nil
local el = {}
local oddsArt = {} -- Day 16: the glow and rays behind the odds number -> their shown opacity (oddsFade fades them)
local skipWanted = false
local inSummary = false
local armed = false
local summaryToken = 0
local tapPulse = nil

local SUM_R = 2.4 -- rewards text block width / height (Day 16: a low strip at the bottom, was a 1.5 showcase)
local TAP_SIZE = UDim2.fromScale(0.6, 0.075)
local BAR_H = 0.09 -- letterbox bar height (share of the full screen)

local barsGui = nil
local bars = {}
local barsOn = false
local LADDER = { "Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Secret" }
local LIDS = { W = 1.6, H = 2.2, Hole = 0.72 } -- the eyelid picture: widths and heights of the screen, its clear middle's share of its height
-- the storm on the cover: picture, width and height (in heights of the cover), place, turn, slide (widths a second), colour, how
-- much of the light behind it takes. WindowScene and PopScene keep the three pictures in memory
local VEIL_STORM = {
	{ "ui_cloud_bank", 3.4, 0.85, 0.5, 0.64, 0, -0.04, Color3.fromRGB(44, 53, 92), 0.62 },
	{ "ui_cloud_b", 2.3, 1.15, 0.72, 0.14, 180, -0.1, Color3.fromRGB(34, 41, 72), 0.12 },
	{ "ui_cloud_a", 2.1, 1.05, 0.25, 0.8, 0, 0.1, Color3.fromRGB(44, 52, 90), 0.08 },
}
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

-- Day 13 (owner: "have the pets be revealed in parallel"): one card per pet (PetCard.Make); cards[1] is also el.Card
local cards = {}
local cardsShown = 1 -- how many of them the last ShowPet / ShowPets laid out (CardTop frames above the highest)
local lastMt = nil
local filmSpot = false -- FilmSpot: the reveal films' place for the odds and the size word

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
	cards[1] = PetCard.Make(gui, "PetCard")
	el.Card = cards[1].Card
	SectionCard.Mount(gui)

	------------------------------------------------------------------------------------------------ summary
	local sum = UITheme.cluster(gui, "Summary", Vector2.new(0.5, 1), "pinned to the bottom centre over the letterbox bar", 5)
	sum.Visible = false
	el.Summary = sum
	-- Day 16 (owner: copy Snipe for Baddies' look, its bare "RANGE: 11,434" text): the Day 15 showcase's tiles, glow and
	-- rays went. Bare outlined text in a low strip at the bottom centre: the title in a chunky font, the two amounts with
	-- their icons counting up, the best pet's odds in its rarity colour, the run's boosts as chips and a grey hint.
	local panel = UITheme.frame(sum, { Name = "Panel", Transparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 5 })
	el.Panel = panel

	local title = UITheme.label(panel, { Name = "Title", Text = "LANDED!", Glint = true, Size = UDim2.fromScale(0.7, 0.2), Position = UDim2.fromScale(0.5, 0.1), ZIndex = 10, Stroke = 0.14 })
	local tStroke = title:FindFirstChildOfClass("UIStroke")
	if tStroke then
		tStroke.Color = SUM_INK
	end
	el.TitleGrad = Instance.new("UIGradient")
	el.TitleGrad.Rotation = 90
	el.TitleGrad.Parent = title
	el.Title = title
	el.BreakText = UITheme.label(panel, { Name = "BreakReward", Text = "", Color = C.Gold, Size = UDim2.fromScale(0.92, 0.09), Position = UDim2.fromScale(0.5, 0.25), ZIndex = 10, Stroke = 0.12 })
	el.BreakText.Visible = false

	-- one amount: its icon and a big count-up in the HUD's own colours (Stardust green, Wing Power blue)
	local function amount(name, icon, pair, x)
		local row, _, l = UITheme.iconLabel(panel, icon, { Name = name, Size = UDim2.fromScale(0.42, 0.26), Position = UDim2.fromScale(x, 0.47), Ratio = 0.42 * SUM_R / 0.26, IconScale = 1, Stroke = 0.12, ZIndex = 9 })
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
	el.OddsRarity = UITheme.label(odds, { Name = "Rarity", Text = "", Glow = true, Size = UDim2.fromScale(1, 0.3), Position = UDim2.fromScale(0.5, 0.16), ZIndex = 13, Stroke = 0.1 })
	el.OddsNumber = UITheme.label(odds, { Name = "Number", Text = "", Glow = true, Size = UDim2.fromScale(1, 0.55), Position = UDim2.fromScale(0.5, 0.6), ZIndex = 13, Stroke = 0.09 })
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
	el.SizeText = UITheme.label(sw, { Name = "Word", Text = "", Glow = true, Size = UDim2.fromScale(1, 0.8), Position = UDim2.fromScale(0.5, 0.5), ZIndex = 15, Stroke = 0.16 })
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
	flash.Size = UDim2.fromScale(1.02, 1.02)
	flash.BackgroundTransparency = 1
	flash.BorderSizePixel = 0
	flash.ZIndex = 0 -- the black bars stay black under a flash
	flash.Active = false
	flash.Visible = false -- shown only while it flashes
	el.Flash = flash -- it goes into the bars' gui: the reveal's own keeps the safe insets and would leave strips beside a notch

end

-- k cards side by side, bottom centre (Day 12: clear of the bottom letterbox bar, as the ladder): up to four in one row,
-- five and six in two rows of three; the rarest takes the middle of the bottom row. One card keeps its Day 12 size.
-- where the lower black bar starts, as a share of this gui: the bar is BAR_H of the full screen, this gui starts below
-- the top bar's inset (on a phone that is enough to stand the cards half on the bar)
local function barTop(mt)
	return 1 - BAR_H * (mt.H + game:GetService("GuiService"):GetGuiInset().Y) / mt.H
end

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
	local h = w / PetCard.R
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
			c.Card.Position = UDim2.fromScale(0.5 + s.off * UITheme.ux(mt, w + gap), barTop(mt) - 0.012 - (s.row - 1) * 1.02 * h)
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
	el.Ladder.Position = UDim2.fromScale(0.5, barTop(mt) - 0.015)
	-- Day 16: the rewards text sits at the bottom centre over the bar like Snipe's RANGE counter, so the camera centres
	-- the shot (SummaryLeft gives nil); on a 20:9 phone it spans about 0.21..0.79 of the width, clear of both thumb corners
	local sw = math.min(0.9 * k, 0.92 * mt.W / mt.H)
	el.Summary.Size = UDim2.fromScale(sw, sw / SUM_R)
	el.Summary.Position = UDim2.fromScale(0.5, barTop(mt) - 0.012)
	SectionCard.Layout(mt)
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
	if filmSpot then -- beside the pet, on the side the player does not stand on, as near the edge as the screen allows
		local fw = math.min(0.6 * k, 0.9 * mt.W / mt.H)
		local x = 0.5 + math.clamp(0.5 - UITheme.ux(mt, fw / 2 + 0.03), 0, 0.31)
		local up = if mt.Touch then 0.08 else 0 -- a phone's card is taller: its NEW! sign stood behind the number
		el.OddsLine.Position = UDim2.fromScale(x, 0.24 - up)
		el.SizeWord.Size = UDim2.fromScale(fw, fw / 3.6)
		el.SizeWord.Position = UDim2.fromScale(x, 0.36 - up)
	end
	el.SkipHint.Size = UDim2.fromScale(0.6, if mt.Touch then 0.58 else 0.46)
	el.SkipHint.Position = UDim2.fromScale(0.5, if mt.Touch then 0.42 else 0.5) -- a little up on a phone: its own home line is at the edge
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
	gui.ClipToDeviceSafeArea = false -- the flash and the section card's rays run on under a phone's notch and home line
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
	el.Flash.Parent = barsGui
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
	-- the skip sign, breathing 1 -> 1.07: inside the bottom bar, never on the picture; the catcher in the reveal gui takes the tap
	el.SkipHint = UITheme.label(bars[2], { Name = "SkipHint", Text = "Tap anywhere to skip", Body = false })
	el.SkipHint.Visible = false
	local pulse = Instance.new("UIScale")
	pulse.Parent = el.SkipHint
	TweenService:Create(pulse, TweenInfo.new(0.7, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Scale = 1.07 }):Play()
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
	local storm = Instance.new("Frame")
	storm.Name, storm.Size, storm.BackgroundTransparency, storm.Visible = "Storm", UDim2.fromScale(1, 1), 1, false
	storm.AnchorPoint, storm.Position = CENTER, UDim2.fromScale(0.5, 0.5)
	for i, c in VEIL_STORM do
		local im = Instance.new("ImageLabel")
		im.Name, im.BackgroundTransparency, im.Image, im.ZIndex = "Cloud" .. i, 1, UITheme.image(c[1]) or "", el.Veil.ZIndex -- (lower, and the cover hides it: this gui counts ZIndex across all its parts)
		im.AnchorPoint, im.SizeConstraint, im.Size, im.Rotation = CENTER, Enum.SizeConstraint.RelativeYY, UDim2.fromScale(c[2], c[3]), c[6]
		local g = Instance.new("UIGradient") -- a pale crown over a dark belly
		g.Rotation, g.Color = 90, ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.new(1, 1, 1)), ColorSequenceKeypoint.new(0.15, Color3.new(1, 1, 1)), ColorSequenceKeypoint.new(0.85, Color3.fromRGB(56, 61, 87)), ColorSequenceKeypoint.new(1, Color3.fromRGB(56, 61, 87)) })
		g.Parent = im
		im.Parent = storm
	end
	storm.Parent, el.VeilStorm = el.Veil, storm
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
		local v = n ^ (u ^ RevealUI.OddsCurve)
		label.Text = "1 in " .. LuckMath.FormatOneIn(if u < 1 then math.floor(v) else v) -- whole numbers on the way up
	end)
end

local function hideCards(from)
	for k = from or 1, #cards do
		PetCard.Clear(cards[k])
	end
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
	local rar = PetCard.Fill(cards[1], rolledPet, i, n)
	-- Day 12: every pet hits the camera (shake, punch-in, speed lines) by its rarity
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
		cards[k] = PetCard.Make(gui, "PetCard" .. k)
	end
	hideCards(#list + 1)
	cardsShown = #list
	placeCards(#list)
	local best = nil
	for k, pet in list do
		cards[k].Card.Visible = false
		task.delay(0.07 * (k - 1), function()
			if cardsShown == #list and not inSummary then
				PetCard.Fill(cards[k], pet, k, 1) -- n = 1: no "1/3" pill, they are all here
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

-- the top of the card's plate, the same way (its own pet stands out higher): the reveal films keep the real pet above it
function RevealUI.PlateTop(): number?
	local card, cam = el.Card, workspace.CurrentCamera
	if not (card and card.Visible and cam and cam.ViewportSize.Y > 0) then
		return nil
	end
	return (card.AbsolutePosition.Y + game:GetService("GuiService"):GetGuiInset().Y + card.AbsoluteSize.Y * 0.3) / cam.ViewportSize.Y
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
		barsGui.Enabled = barsOn or (el.Veil ~= nil and el.Veil.Visible) or (el.LidTop ~= nil and el.LidTop.Visible) or (el.Flash ~= nil and el.Flash.Visible)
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
-- storm = seconds since the cover went up (a reveal film opens on it): dark cloud slides past on it, lit once from behind. nil = plain
function RevealUI.Veil(alpha, color, storm)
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
	el.VeilStorm.Visible = storm ~= nil
	if storm then
		local s = storm - 0.25
		local lit = if s < 0 then 0 elseif s < 0.04 then 1 elseif s < 0.08 then 0.35 else math.max(0, 0.85 * (1 - (s - 0.08) / 0.22))
		v.BackgroundColor3 = v.BackgroundColor3:Lerp(Color3.fromRGB(74, 92, 168), 0.35 * lit)
		for i, c in VEIL_STORM do
			local im = el.VeilStorm["Cloud" .. i]
			im.Position = UDim2.fromScale(c[4] + c[7] * storm, c[5])
			im.ImageColor3, im.ImageTransparency = c[8]:Lerp(Color3.fromRGB(150, 170, 255), c[9] * lit), 1 - alpha
		end
	end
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

local oddsToken, slamToken = 0, 0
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
-- (bare: the number alone; the reveal films' card already names the rarity)
function RevealUI.ShowOdds(pet, seconds, count, bare)
	local rar = PetsConfig.Rarities[if type(pet) == "table" then pet.Rarity else ""]
	if not rar or not el.OddsLine then
		return
	end
	local loud = rar.Tier >= 5
	el.OddsRarity.Text = string.upper(pet.Rarity) .. (if loud then "!" else "")
	el.OddsRarity.TextColor3 = UITheme.shade(rar.Color, 0.2)
	el.OddsRarity.Visible = bare ~= true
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

-- 2026-12-21, the reveal films (Pets/RevealFilm): the odds and the size word stand beside the pet, not over it
function RevealUI.FilmSpot(on)
	filmSpot = on == true
	if gui and barsGui then -- a film's bars and card lie over the speed lines of UI/Impact (51), or those run across the black
		gui.DisplayOrder, barsGui.DisplayOrder = if filmSpot then 53 else 50, if filmSpot then 52 else 49
	end
	if gui and lastMt then
		layout(lastMt)
	end
end

-- the odds have a beat of their own in the films: CardOdds(false) right after ShowPet takes them off the card's tier line,
-- CardOdds(true) puts them back with a pop once the number has been seen
local heldOdds = nil
function RevealUI.CardOdds(shown)
	local l = cards[1] and cards[1].Tier
	if not l then
		return
	end
	if shown then
		if heldOdds then
			l.Text, heldOdds = heldOdds, nil
			UITheme.pop(l, 1.5, 0.35)
		end
	else
		local at = string.find(l.Text, "   <font", 1, true) -- the gap PetCard leaves between the tier and the odds
		if at then
			heldOdds = l.Text
			l.Text = string.sub(l.Text, 1, at - 1)
		end
	end
end

-- a film's facts go: the card, the odds, the size word, the skip sign. The letterbox bars and the veil stay the caller's
function RevealUI.ClearFilm()
	heldOdds = nil
	RevealUI.FilmSpot(false)
	RevealUI.TapSkips(false)
	if not gui then
		return
	end
	oddsToken += 1
	el.OddsLine.Visible = false
	slamToken += 1
	el.SizeWord.Visible = false
	hideCards()
end

-- Day 13: lay out n cards before they show, so the camera frames the pets above the right height (CardTop)
function RevealUI.PrepareCards(n)
	n = math.clamp(math.floor(tonumber(n) or 1), 1, 8)
	if not gui then
		return
	end
	for k = #cards + 1, n do
		cards[k] = PetCard.Make(gui, "PetCard" .. k)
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
	barsShown()
	local tw = TweenService:Create(f, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 })
	tw.Completed:Once(function()
		if f.BackgroundTransparency >= 0.99 then -- a newer flash may be running
			f.Visible = false
			barsShown()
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

-- the card of a section reached for the first time. reward = HubServer.AwardBreakthroughs table ({ ZoneId, Name,
-- ...ZonesConfig.Breakthrough fields })
function RevealUI.ShowMilestone(reward)
	hideCards()
	SectionCard.Show(reward)
end

function RevealUI.HideMilestone()
	SectionCard.Hide()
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
