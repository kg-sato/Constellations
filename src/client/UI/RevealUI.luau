--!nocheck
-- RevealUI (S5, Wave 1; CONTRACTS 11b), driven by CutsceneClient (S2) on ScreenGui "RevealUI" (DisplayOrder 50):
--   Mount(playerGui)  ShowPet(rolledPet, i, n)  ShowSummary(rewards, breakthroughReward, newIndexIds)
--   SetSkipVisible(visible)  Hide()  Signals: SkipPressed(), ContinuePressed()
-- Pet card (bottom centre): rarity-coloured striped ribbon, pet name, size tag (Giant 1.75x / Colossal 2.5x),
-- mutation tag, AUTO-DELETED tag, NEW! badge, i/n count. Summary (centre): +Stardust (green) and +Wing Power (cyan)
-- count-ups, BREAKTHROUGH banner with the reward text, "New in Index: N", "Tap to continue". ContinuePressed fires
-- once per summary on a tap / click anywhere or ButtonA / Space / Enter, armed 0.5 s after the summary appears.
-- The SKIP pill is hidden while the summary shows, so it never overlaps the full-screen continue catcher.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local Signal = require(Shared:WaitForChild("Signal"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local UIText = require(script.Parent:WaitForChild("UIText"))

local RevealUI = {}
RevealUI.SkipPressed = Signal.new()
RevealUI.ContinuePressed = Signal.new()

local CENTER = Vector2.new(0.5, 0.5)
local C = UITheme.Colors

local gui = nil
local el = {}
local skipWanted = false
local inSummary = false
local armed = false
local summaryToken = 0
local tapPulse = nil

local CARD_R = 3.2 -- pet card width / height
local SUM_R = 1.3 -- summary panel width / height
local TAP_SIZE = UDim2.fromScale(0.6, 0.075)

local function fireContinue()
	if not (inSummary and armed) then
		return
	end
	armed = false
	el.Catcher.Visible = false
	RevealUI.ContinuePressed:Fire()
end

local function tag(parent, name)
	local p = UITheme.pill(parent, { Name = name, Kind = "Slate", Text = "", Corner = 0.5, Stroke = 0.08, ZIndex = 8, Visible = false })
	local grad = p:FindFirstChildOfClass("UIGradient")
	return { Frame = p, Label = p:FindFirstChild("Label"), Grad = grad }
end

local function setTag(t, text, color)
	t.Label.Text = text
	t.Grad.Color = ColorSequence.new(UITheme.shade(color, 0.22), UITheme.shade(color, -0.25))
	t.Frame.Visible = true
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
	local card = UITheme.cluster(gui, "PetCard", Vector2.new(0.5, 1), "pinned to the bottom centre under the revealed pet", 5)
	card.Visible = false
	el.Card = card
	local body = UITheme.frame(card, { Name = "Body", Color = C.Charcoal, ZIndex = 5 })
	UITheme.corner(body, 0.2)
	UITheme.stroke(body, 0.025, nil, Enum.ApplyStrokeMode.Border)
	UITheme.tile(body, UITheme.Images.Stud, 0.07, 0.2, body.ZIndex)
	el.CardBody = body

	local ribbon, ribbonLabel, ribbonGrad = UITheme.ribbon(body, { Name = "Rarity", Text = "COMMON", Size = UDim2.fromScale(0.46, 0.34), Position = UDim2.fromScale(0.5, 0.02), ZIndex = 9 })
	el.Ribbon, el.RibbonLabel, el.RibbonGrad = ribbon, ribbonLabel, ribbonGrad
	el.Name = UITheme.label(body, { Name = "PetName", Text = "", Size = UDim2.fromScale(0.84, 0.32), Position = UDim2.fromScale(0.5, 0.42), ZIndex = 8, Stroke = 0.1 })
	el.Tags = { tag(body, "SizeTag"), tag(body, "MutTag"), tag(body, "StatusTag") }

	local new = UITheme.pill(body, { Name = "New", Kind = "Red", Text = "NEW!", Size = UDim2.fromScale(0.17, 0.32), Position = UDim2.fromScale(0.93, 0.04), ZIndex = 10, Visible = false, Stroke = 0.08 })
	new.Rotation = 8
	el.New = new
	el.Count = UITheme.pill(body, { Name = "Count", Kind = "Slate", Text = "1/1", Size = UDim2.fromScale(0.13, 0.28), Position = UDim2.fromScale(0.08, 0.04), ZIndex = 10, Visible = false, Stroke = 0.08 })

	------------------------------------------------------------------------------------------------ summary
	local sum = UITheme.cluster(gui, "Summary", nil, nil, 5)
	sum.Visible = false
	el.Summary = sum
	local panel = UITheme.panel(sum, { Name = "Panel", Size = UDim2.fromScale(1, 1), ZIndex = 5, Stroke = 0.012, Corner = 0.06 })
	el.Panel = panel
	local title = UITheme.ribbon(panel, { Name = "Title", Text = "REWARDS", Color = Color3.fromRGB(53, 156, 255), Size = UDim2.fromScale(0.56, 0.15), Position = UDim2.fromScale(0.5, 0.0), ZIndex = 9 })
	el.Title = title

	local _, _, sd = UITheme.iconLabel(panel, "icon_stardust", { Name = "Stardust", Ratio = 0.62 * SUM_R / 0.14, Size = UDim2.fromScale(0.62, 0.14), Position = UDim2.fromScale(0.5, 0.21), Text = "+0", Color = C.Cash, Stroke = 0.11, ZIndex = 7 })
	local _, _, wp = UITheme.iconLabel(panel, "icon_wingpower", { Name = "WingPower", Ratio = 0.62 * SUM_R / 0.14, Size = UDim2.fromScale(0.62, 0.14), Position = UDim2.fromScale(0.5, 0.37), Text = "+0", Color = C.Cyan, Stroke = 0.11, ZIndex = 7 })
	el.StardustText, el.WingText = sd, wp

	local bt, _, btGrad = UITheme.ribbon(panel, { Name = "Breakthrough", Text = "BREAKTHROUGH!", Color = Color3.fromRGB(233, 66, 206), Size = UDim2.fromScale(0.93, 0.13), Position = UDim2.fromScale(0.5, 0.54), ZIndex = 8, Visible = false })
	el.Break, el.BreakGrad = bt, btGrad
	local btLabel = bt:FindFirstChild("Label")
	if btLabel then
		btLabel.Size = UDim2.fromScale(0.95, 0.74) -- "BREAKTHROUGH! RAINBOW CLOUDLANDS" wrapped and clipped at 12 px on phones
	end
	el.BreakText = UITheme.label(panel, { Name = "BreakReward", Text = "", Color = C.Gold, Size = UDim2.fromScale(0.86, 0.075), Position = UDim2.fromScale(0.5, 0.66), ZIndex = 8, Stroke = 0.1 })
	el.BreakText.Visible = false
	local idx, _, idxText = UITheme.iconLabel(panel, "icon_index", { Name = "NewIndex", Ratio = 0.5 * SUM_R / 0.085, Size = UDim2.fromScale(0.5, 0.085), Position = UDim2.fromScale(0.5, 0.78), Text = "New in Index: 0", Color = C.Cyan, Stroke = 0.1, ZIndex = 8, Visible = false })
	el.Index, el.IndexText = idx, idxText
	el.Tap = UITheme.label(panel, { Name = "TapToContinue", Text = "Tap to continue", Size = TAP_SIZE, Position = UDim2.fromScale(0.5, 0.91), ZIndex = 8, Stroke = 0.1 })
	el.Tap.Visible = false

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

local function layout(mt)
	local k = if mt.Touch then mt.Soft else 1
	local cw = math.min(0.62 * k, 0.9 * mt.W / mt.H)
	el.Card.Size = UDim2.fromScale(cw, cw / CARD_R)
	el.Card.Position = UDim2.fromScale(0.5, 0.965)
	local sw = math.min(0.66 * k, 0.9 * mt.W / mt.H, 0.86 * SUM_R)
	el.Summary.Size = UDim2.fromScale(sw, sw / SUM_R)
	el.Summary.Position = UDim2.fromScale(0.5, 0.53)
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
	UITheme.watchLayout(gui, layout)
	UserInputService.InputBegan:Connect(function(input)
		local kc = input.KeyCode
		-- not gameProcessed: the jump binding marks Space processed; a focused TextBox (chat) is the case to skip
		if UserInputService:GetFocusedTextBox() then
			return
		end
		if inSummary and armed and (kc == Enum.KeyCode.ButtonA or kc == Enum.KeyCode.Space or kc == Enum.KeyCode.Return) then
			fireContinue()
		end
	end)
	return gui
end

-- rolledPet = CONTRACTS RolledPet { Uid, SpeciesId, Rarity, SizeTier, Scale, MutMod, IsNew, AutoDeleted }
function RevealUI.ShowPet(rolledPet, i, n)
	if not gui or type(rolledPet) ~= "table" then
		return
	end
	inSummary, armed = false, false
	el.Summary.Visible = false
	el.Catcher.Visible = false
	refreshSkip()
	local def = PetsConfig.Get(tostring(rolledPet.SpeciesId or ""))
	local rarName = if PetsConfig.Rarities[rolledPet.Rarity] then rolledPet.Rarity else "Common"
	local rar = PetsConfig.Rarities[rarName]
	el.RibbonLabel.Text = string.upper(rarName)
	UITheme.setRibbonColor(el.RibbonGrad, rar.Color)
	el.Name.Text = if def then def.Name else tostring(rolledPet.SpeciesId or "???")

	-- tags: size, mutation, status (only the ones that apply, spread evenly under the name)
	local shown = {}
	local tSize, tMut, tStatus = el.Tags[1], el.Tags[2], el.Tags[3]
	for _, t in el.Tags do
		t.Frame.Visible = false
	end
	local size = PetsConfig.Sizes[rolledPet.SizeTier or "Normal"]
	if rolledPet.SizeTier == "Giant" or rolledPet.SizeTier == "Colossal" then
		local scale = (size and size.Scale) or tonumber(rolledPet.Scale) or 1
		local s = string.format("%.2f", scale)
		s = string.gsub(s, "0+$", "")
		s = string.gsub(s, "%.$", "")
		setTag(tSize, string.upper(rolledPet.SizeTier) .. " " .. s .. "x", if rolledPet.SizeTier == "Colossal" then Color3.fromRGB(255, 196, 40) else Color3.fromRGB(176, 84, 255))
		table.insert(shown, tSize)
	end
	local mut = rolledPet.MutMod
	if mut and mut ~= "None" and PetsConfig.Mutations[mut] then
		setTag(tMut, string.upper(mut), PetsConfig.Mutations[mut].Color)
		table.insert(shown, tMut)
	end
	if rolledPet.AutoDeleted then
		setTag(tStatus, "AUTO-DELETED", Color3.fromRGB(90, 96, 110))
		table.insert(shown, tStatus)
	end
	local count = #shown
	for j, t in shown do
		local w = math.min(0.3, 0.9 / count)
		t.Frame.Size = UDim2.fromScale(w, 0.25)
		t.Frame.Position = UDim2.fromScale(0.5 + (j - (count + 1) / 2) * (w + 0.02), 0.77)
	end
	el.Name.Position = UDim2.fromScale(0.5, if count > 0 then 0.42 else 0.55)

	el.New.Visible = rolledPet.IsNew == true and not rolledPet.AutoDeleted
	local total = tonumber(n) or 1
	el.Count.Visible = total > 1
	if total > 1 then
		local lbl = el.Count:FindFirstChild("Label")
		if lbl then
			lbl.Text = string.format("%d/%d", tonumber(i) or 1, total)
		end
	end
	el.Card.Visible = true
	UITheme.pop(el.CardBody, 0.7, 0.3)
	if el.New.Visible then
		UITheme.pop(el.New, 0.3, 0.35)
	end
end

-- rewards = { Stardust, WingPower }; breakthroughReward = HubServer reward table ({ ZoneId, Name, ...fields }) or nil
function RevealUI.ShowSummary(rewards, breakthroughReward, newIndexIds)
	if not gui then
		return
	end
	rewards = if type(rewards) == "table" then rewards else {}
	inSummary, armed = true, false
	refreshSkip()
	el.Card.Visible = false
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
	local nNew = if type(newIndexIds) == "table" then #newIndexIds else 0
	el.Index.Visible = nNew > 0
	el.IndexText.Text = "New in Index: " .. tostring(nNew)
	el.Index.Position = UDim2.fromScale(0.5, if hasBreak then 0.79 else 0.58)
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
	if not (card and cam and cam.ViewportSize.Y > 0) then
		return nil
	end
	local inset = game:GetService("GuiService"):GetGuiInset() -- the gui sits under the top bar
	return (card.AbsolutePosition.Y + inset.Y - card.AbsoluteSize.Y * 0.2) / cam.ViewportSize.Y
end

function RevealUI.SetSkipVisible(visible)
	skipWanted = visible == true
	refreshSkip()
end

function RevealUI.Hide()
	inSummary, armed = false, false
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
	el.Card.Visible = false
	el.Summary.Visible = false
	el.Catcher.Visible = false
	refreshSkip()
end

return RevealUI
