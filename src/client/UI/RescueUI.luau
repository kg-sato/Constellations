--!strict
-- RescueUI (Day 20, owner: "Fly & Save Pets"; rebuilt 2026-12-19 for the after-fall remake's wind jars, storyboards
-- qa/canvas/10-motion-storyboards/v2-05 to v2-09): the screen text of the jars, one fact per beat, on ScreenGui
-- "RescueUI" (DisplayOrder 52, over RevealUI). Scale-only, as UIValidate wants it.
--   Title(text?, hint?)        "PICK ONE JAR!" slams in at the top (gold gradient, dark outline, soft glow, -3 degrees,
--                              from 220 %); hint = the first landing's pill under it. nil hides both.
--   Uncork(at, onClick, n)     the glossy lime UNCORK! by the hands (screen scale), a pop then a slow pulse; Uncork(nil)
--                              hides it. MoveUncork(at) keeps it on the cork.
--   Fact(kind, ...)            the reveal's facts, top right of the two-shot: "name" (pet, rarity) the name and its tier
--                              chip; "odds" (n, seconds, onTick) the "1 in N" counting up, then its slam; "size" (word)
--                              the size chip. HideFacts().
--   Run(kind, ...)             the greeting's facts at the left: "money" (amount), "distance" (metres), "best"
--   ShowCallBack(seconds, onClick, at) / DockCallBack() / HideCallBack(now): CALL THEM BACK! by the raised hand, then a
--                              small gold pill top right until the call-back window ends
--   Tag(text, at, color)       a short tag that pops and floats ("+2 PETS")
--   Wipe(cover, spin)          the wind wipe: swirling cloud over the whole screen, 0 clear .. 1 covered
--   Hide(now, keepWipe)        everything (CutsceneClient's cleanup); keepWipe leaves the wind wipe up
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local LuckMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LuckMath") :: ModuleScript) :: any

local M = {}

local RGB = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local PRICE = "R$19" -- ShopConfig SaveAllThree.PriceRobux
local INK = RGB(26, 20, 40)
local gui: ScreenGui? = nil
local el: { [string]: any } = {}
local backConn: RBXScriptConnection? = nil

local function tween(inst: Instance, seconds: number, props: { [string]: any }, style: Enum.EasingStyle?, dir: Enum.EasingDirection?): Tween
	local tw = TweenService:Create(inst, TweenInfo.new(seconds, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out), props)
	tw:Play()
	return tw
end

local function screen(): ScreenGui
	if gui and gui.Parent then
		return gui
	end
	local g = UITheme.screenGui(Players.LocalPlayer:WaitForChild("PlayerGui"), "RescueUI", 52)
	gui = g
	-- Day 22: an open menu (Shop, Pets...) covers the jars' text instead of the text drawing over it
	local lp = Players.LocalPlayer
	local function modal()
		g.Enabled = lp:GetAttribute("UIModalOpen") ~= true
	end
	lp:GetAttributeChangedSignal("UIModalOpen"):Connect(modal)
	modal()
	return g
end

local function phone(): boolean
	return UserInputService.TouchEnabled and not UserInputService.MouseEnabled
end

local function calm(): boolean
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

local function commas(n: number): string
	local s = tostring(math.floor(math.max(0, n) + 0.5))
	local out = s:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	return (out:gsub("^,", ""))
end
M.Commas = commas
local function money(n: number): string
	return if n >= 1e6 then UITheme.fmtShort(n) else commas(n)
end

-- a soft glow behind a gui (vfx_glow), as the shop's halo
local function glow(parent: GuiObject, color: Color3, alpha: number, scale: number?)
	local id = UITheme.asset("vfx_glow")
	if not id then
		return nil
	end
	local g = Instance.new("ImageLabel")
	g.Name = "Glow"
	g.BackgroundTransparency = 1
	g.Image = id
	g.ImageColor3 = color
	g.ImageTransparency = alpha
	g.AnchorPoint = Vector2.new(0.5, 0.5)
	g.Position = UDim2.fromScale(0.5, 0.5)
	g.Size = UDim2.fromScale(scale or 1.5, (scale or 1.5) * 1.6)
	g.ZIndex = math.max(1, parent.ZIndex - 1)
	g.Parent = parent
	return g
end

-- a label with a two-colour gradient fill and a thick dark outline
local function bigText(parent: Instance, o: any): TextLabel
	local l = UITheme.label(parent, { Name = o.Name, Text = o.Text, Size = o.Size, Position = o.Position, ZIndex = o.ZIndex or 4, Stroke = o.Stroke or 0.14,
		Anchor = o.Anchor, AnchorReason = o.AnchorReason, XAlign = o.XAlign })
	local s = l:FindFirstChildOfClass("UIStroke")
	if s then
		s.Color = INK
	end
	UITheme.gradText(l, o.Pair or "Gold")
	l.Rotation = o.Rotation or 0
	return l
end

local function slam(gui: GuiObject, from: number?, seconds: number?)
	if calm() then
		return
	end
	UITheme.pop(gui, from or 2.2, seconds or 0.35)
end

local function drop(key: string)
	local g = el[key]
	el[key] = nil
	if g and typeof(g) == "Instance" then
		g:Destroy()
	end
end

-- the pick ------------------------------------------------------------------------------------------------------------------

function M.Title(text: string?, hint: string?)
	drop("Title")
	drop("Hint")
	if not text then
		return
	end
	local g = screen()
	local touch = phone()
	local holder = UITheme.frame(g, { Name = "Title", Transparency = 1, Size = UDim2.fromScale(if touch then 0.62 else 0.5, 0.12), Position = UDim2.fromScale(0.5, 0.135), ZIndex = 3 })
	UITheme.aspect(holder, 6)
	glow(holder, RGB(255, 214, 90), 0.55, 1.3)
	bigText(holder, { Name = "Text", Text = text, Size = UDim2.fromScale(1, 1), Pair = "Gold", Rotation = -3, ZIndex = 5, Stroke = 0.16 })
	slam(holder, 2.2, 0.38)
	el.Title = holder
	if hint then
		-- on a phone the short screen sets the pill's size: 0.055 of it, 8 wide, cut the hint to "The glow shows" (2026-12-19
		-- capture; ui_probe still found it wrapped at 0.075), so it is taller and 10 wide there, one line at the 12 px minimum
		local pill = UITheme.pill(g, { Name = "Hint", Kind = "Navy", Text = hint, Size = UDim2.fromScale(if touch then 0.5 else 0.32, if touch then 0.075 else 0.055),
			Position = UDim2.fromScale(0.5, 0.235), ZIndex = 3, TextStroke = 0.1 })
		UITheme.aspect(pill, if touch then 10 else 8)
		pill.Visible = false
		el.Hint = pill
		task.delay(0.35, function()
			if el.Hint == pill then
				pill.Visible = true
				slam(pill, 0.6, 0.3)
			end
		end)
	end
end

-- a cork drawn from frames: the body, a darker band and a knob
local function corkIcon(parent: GuiObject, z: number)
	local box = UITheme.frame(parent, { Name = "Cork", Transparency = 1, Size = UDim2.fromScale(0.2, 0.66), Position = UDim2.fromScale(0.15, UITheme.LABEL_Y), ZIndex = z })
	UITheme.aspect(box, 0.9)
	local body = UITheme.frame(box, { Name = "Body", Color = RGB(214, 170, 112), Size = UDim2.fromScale(0.8, 0.62), Position = UDim2.fromScale(0.5, 0.62), ZIndex = z })
	UITheme.corner(body, 0.25)
	UITheme.stroke(body, 0.08, INK, Enum.ApplyStrokeMode.Border)
	local band = UITheme.frame(body, { Name = "Band", Color = RGB(160, 112, 64), Size = UDim2.fromScale(1, 0.24), Position = UDim2.fromScale(0.5, 0.3), ZIndex = z + 1 })
	band.BorderSizePixel = 0
	local knob = UITheme.frame(box, { Name = "Knob", Color = RGB(176, 128, 76), Size = UDim2.fromScale(0.34, 0.3), Position = UDim2.fromScale(0.5, 0.18), ZIndex = z })
	UITheme.corner(knob, 0.5)
	UITheme.stroke(knob, 0.1, INK, Enum.ApplyStrokeMode.Border)
end

function M.Uncork(at: Vector2?, onClick: (() -> ())?, n: number?)
	drop("Uncork")
	if not at then
		return
	end
	local g = screen()
	local touch = phone()
	local holder = UITheme.frame(g, { Name = "Uncork", Transparency = 1, Size = UDim2.fromScale(if touch then 0.24 else 0.17, 0.1), Position = UDim2.fromScale(at.X, at.Y), ZIndex = 4 })
	UITheme.aspect(holder, 2.9)
	local pulse = Instance.new("UIScale")
	pulse.Name = "Pulse"
	pulse.Parent = holder
	local b = UITheme.candyButton(holder, { Name = "Button", Kind = "Lime", TSR = true, Text = if (n or 1) > 1 then "UNCORK " .. tostring(n) .. "!" else "UNCORK!",
		Size = UDim2.fromScale(1, 1), ZIndex = 5, OnActivated = function()
			if onClick then
				onClick()
			end
		end })
	local lbl = b:FindFirstChild("Label") :: TextLabel?
	if lbl then -- the word right of the cork
		lbl.Size = UDim2.fromScale(0.66, 0.62)
		lbl.Position = UDim2.fromScale(0.6, UITheme.LABEL_Y)
	end
	corkIcon(b, b.ZIndex + 3)
	slam(b, 0.3, 0.32)
	if not calm() then
		TweenService:Create(pulse, TweenInfo.new(0.55, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true, 0.35), { Scale = 1.07 }):Play()
	end
	el.Uncork = holder
end

function M.MoveUncork(at: Vector2)
	local h = el.Uncork
	if h then
		h.Position = UDim2.fromScale(at.X, at.Y)
	end
end

-- the reveal's facts --------------------------------------------------------------------------------------------------------

local FACT_X = 0.76
local function factsBox(): Frame
	local f = el.Facts
	if f and f.Parent then
		return f
	end
	f = UITheme.frame(screen(), { Name = "Facts", Transparency = 1, ZIndex = 3 })
	el.Facts = f
	return f
end

-- name: the pet's name in its rarity's gradient over its tier chip
function M.Fact(kind: string, a: any?, b: any?, c: any?)
	local box = factsBox()
	local touch = phone()
	local w = if touch then 0.34 else 0.27
	if kind == "name" then
		local name, rarity, color = tostring(a), tostring(b or "Common"), (c or WHITE) :: Color3
		local holder = UITheme.frame(box, { Name = "Name", Transparency = 1, Size = UDim2.fromScale(w, 0.085), Position = UDim2.fromScale(FACT_X, 0.24), ZIndex = 4 })
		UITheme.aspect(holder, 5)
		glow(holder, color, 0.6, 1.2)
		bigText(holder, { Name = "Text", Text = name, Size = UDim2.fromScale(1, 1), Pair = { WHITE:Lerp(color, 0.25), color }, ZIndex = 6, Stroke = 0.14 })
		slam(holder, 1.8, 0.32)
		local chip = UITheme.pill(box, { Name = "Tier", Color = color, Text = string.upper(rarity), Size = UDim2.fromScale(w * 0.5, 0.05), Position = UDim2.fromScale(FACT_X, 0.335), ZIndex = 4, TextStroke = 0.12 })
		UITheme.gradient(chip, { WHITE:Lerp(color, 0.55), color }, 90)
		UITheme.aspect(chip, 4.4)
		chip.Visible = false
		task.delay(0.12, function()
			if chip.Parent then
				chip.Visible = true
				slam(chip, 1.6, 0.28)
			end
		end)
	elseif kind == "odds" then
		local n, seconds, onTick = tonumber(a) or 1, tonumber(b) or 0.4, c
		local l = bigText(box, { Name = "Odds", Text = "1 in 1", Size = UDim2.fromScale(w, 0.075), Position = UDim2.fromScale(FACT_X, 0.455), Pair = "White", ZIndex = 5, Stroke = 0.14 })
		UITheme.aspect(l, 5)
		local digits = math.max(1, math.log10(math.max(n, 1)))
		local lastK = 0
		if calm() or seconds <= 0 then
			l.Text = "1 in " .. LuckMath.FormatOneIn(n)
			return
		end
		UITheme.animate(l, seconds, function(u: number)
			-- a log curve, as the old odds climb: creeping first, racing at the end; a tick on each power of ten
			local v = n ^ (u ^ 1.6)
			l.Text = "1 in " .. LuckMath.FormatOneIn(if u >= 1 then n else v)
			local k = math.floor(math.log10(math.max(v, 1)))
			if k > lastK and k < digits and type(onTick) == "function" then
				lastK = k;
				(onTick :: any)(k)
			end
			if u >= 1 then
				slam(l, 1.5, 0.25)
			end
		end)
	elseif kind == "size" then
		local word = tostring(a or "Normal")
		local chip = UITheme.frame(box, { Name = "Size", Transparency = 1, Size = UDim2.fromScale(w * 0.62, 0.055), Position = UDim2.fromScale(FACT_X - 0.13 + 1, 0.58), ZIndex = 4 })
		UITheme.aspect(chip, 4.2)
		local pill = UITheme.pill(chip, { Name = "Pill", Kind = "Navy", Text = word, Size = UDim2.fromScale(1, 1), ZIndex = 4, TextStroke = 0.1,
			LabelSize = UDim2.fromScale(0.62, 0.72) })
		local lbl = pill:FindFirstChild("Label") :: TextLabel?
		if lbl then
			lbl.Position = UDim2.fromScale(0.6, 0.5)
		end
		-- a ruler: a bar with three marks
		local ruler = UITheme.frame(pill, { Name = "Ruler", Color = RGB(255, 214, 90), Size = UDim2.fromScale(0.24, 0.3), Position = UDim2.fromScale(0.17, 0.55), ZIndex = 7 })
		UITheme.corner(ruler, 0.2)
		UITheme.stroke(ruler, 0.12, INK, Enum.ApplyStrokeMode.Border)
		for i = 1, 3 do
			UITheme.frame(ruler, { Name = "Mark" .. i, Color = INK, Size = UDim2.fromScale(0.07, if i == 2 then 0.7 else 0.45), Position = UDim2.fromScale(i * 0.25, 0.2), Anchor = Vector2.new(0.5, 0), AnchorReason = "marks hang from the ruler's top edge", ZIndex = 8 })
		end
		if calm() then
			chip.Position = UDim2.fromScale(FACT_X - 0.13, 0.58)
		else
			tween(chip, 0.3, { Position = UDim2.fromScale(FACT_X - 0.13, 0.58) }, Enum.EasingStyle.Back)
		end
	end
end

function M.HideFacts()
	drop("Facts")
end

-- the greeting's facts: money, distance, NEW BEST -------------------------------------------------------------------------

local RUN_X = 0.06
local function runBox(): Frame
	local f = el.Run
	if f and f.Parent then
		return f
	end
	f = UITheme.frame(screen(), { Name = "Run", Transparency = 1, ZIndex = 3 })
	el.Run = f
	return f
end

local function runRow(name: string, icon: string, y: number, pair: any): (Frame, TextLabel)
	local touch = phone()
	local row = UITheme.frame(runBox(), { Name = name, Transparency = 1, Size = UDim2.fromScale(if touch then 0.34 else 0.26, 0.08), Position = UDim2.fromScale(RUN_X - 0.4, y),
		Anchor = Vector2.new(0, 0.5), AnchorReason = "the facts stand at the left edge beside the player", ZIndex = 4 })
	UITheme.aspect(row, 5)
	UITheme.icon(row, icon, { Name = "Icon", Size = UDim2.fromScale(0.2, 1.1), Position = UDim2.fromScale(0.1, 0.5), ZIndex = 5 })
	local l = bigText(row, { Name = "Value", Text = "", Size = UDim2.fromScale(0.78, 1), Position = UDim2.fromScale(0.6, 0.5), Pair = pair, ZIndex = 6,
		XAlign = Enum.TextXAlignment.Left, Stroke = 0.13 })
	if calm() then
		row.Position = UDim2.fromScale(RUN_X, y)
	else
		tween(row, 0.32, { Position = UDim2.fromScale(RUN_X, y) }, Enum.EasingStyle.Back)
	end
	return row, l
end

function M.Run(kind: string, value: any?)
	if kind == "money" then
		local _, l = runRow("Money", "icon_cash", 0.3, "Gold")
		UITheme.countTo(l, 0, tonumber(value) or 0, if calm() then 0 else 1.1, { Prefix = "+$", Format = money })
	elseif kind == "distance" then
		local row, l = runRow("Distance", "icon_wingpower", 0.46, { WHITE, RGB(120, 200, 255) })
		UITheme.countTo(l, 0, tonumber(value) or 0, if calm() then 0 else 0.45, { Suffix = " m", Format = commas })
		el.Distance = row
	elseif kind == "best" then
		local row = el.Distance
		if not row or not row.Parent then
			return
		end
		local tag = UITheme.pill(row, { Name = "NewBest", Kind = "Gold", Text = "NEW BEST!", Size = UDim2.fromScale(0.5, 0.62), Position = UDim2.fromScale(1.02, 0.02), ZIndex = 8, TextStroke = 0.12 })
		tag.Rotation = -8
		glow(tag, RGB(255, 214, 90), 0.5, 1.4)
		slam(tag, 2.4, 0.3)
	end
end

function M.HideRun()
	drop("Run")
	el.Distance = nil
end

-- CALL THEM BACK ------------------------------------------------------------------------------------------------------------

function M.ShowCallBack(seconds: number, onClick: () -> (), at: Vector2?)
	M.HideCallBack(true)
	local g = screen()
	local touch = phone()
	local p = at or Vector2.new(0.74, 0.5)
	local btn = UITheme.candyButton(g, { Name = "CallBack", Kind = "Gold", TSR = true, Text = "CALL THEM BACK!",
		Size = UDim2.fromScale(if touch then 0.3 else 0.22, if touch then 0.15 else 0.11), Position = UDim2.fromScale(p.X, p.Y), ZIndex = 5,
		OnActivated = onClick })
	UITheme.aspect(btn, 3.2)
	UITheme.shine(btn, {})
	local lbl = btn:FindFirstChild("Label") :: TextLabel?
	if lbl then
		lbl.Size = UDim2.fromScale(0.9, 0.42)
		lbl.Position = UDim2.fromScale(0.5, 0.32)
	end
	local price = UITheme.pill(btn, { Name = "Price", Kind = "Navy", Text = "Save all 3 · " .. PRICE, Size = UDim2.fromScale(0.7, 0.34), Position = UDim2.fromScale(0.5, 0.72), ZIndex = 8, TextStroke = 0.1 })
	price.BackgroundTransparency = 0.1
	local timer = UITheme.frame(btn, { Name = "Left", Color = WHITE, Transparency = 0.15, Size = UDim2.fromScale(0.9, 0.05), Position = UDim2.fromScale(0.5, 0.95), ZIndex = 9 })
	UITheme.corner(timer, 0.5)
	btn.Rotation = -3
	slam(btn, 0.3, 0.4)
	if not calm() then -- a little wiggle once it is up
		task.delay(0.4, function()
			if btn.Parent then
				TweenService:Create(btn, TweenInfo.new(0.08, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 3, true), { Rotation = 3 }):Play()
			end
		end)
	end
	tween(timer, seconds, { Size = UDim2.fromScale(0, 0.05) }, Enum.EasingStyle.Linear)
	el.Back = btn
	local clock = 0
	backConn = RunService.RenderStepped:Connect(function(dt: number)
		clock += dt
		if clock >= seconds then
			M.HideCallBack()
		end
	end)
end

-- the button shrinks into a small gold pill at the top right, where it stays until the window ends
function M.DockCallBack()
	local btn = el.Back
	if not btn or not btn.Parent then
		return
	end
	local lbl = btn:FindFirstChild("Label") :: TextLabel?
	if lbl then
		lbl.Text = "CALL BACK"
		lbl.Size = UDim2.fromScale(0.86, 0.5)
		lbl.Position = UDim2.fromScale(0.5, 0.38)
	end
	local price = btn:FindFirstChild("Price") :: GuiObject?
	if price then
		price.Size = UDim2.fromScale(0.62, 0.3)
		price.Position = UDim2.fromScale(0.5, 0.74)
	end
	local touch = phone()
	if calm() then
		btn.Position, btn.Size, btn.Rotation = UDim2.fromScale(0.88, 0.17), UDim2.fromScale(if touch then 0.17 else 0.12, 0.07), 0
	else
		tween(btn, 0.35, { Position = UDim2.fromScale(0.88, 0.17), Size = UDim2.fromScale(if touch then 0.17 else 0.12, 0.07), Rotation = 0 }, Enum.EasingStyle.Back, Enum.EasingDirection.In)
	end
end

function M.HideCallBack(now: boolean?)
	if backConn then
		backConn:Disconnect()
		backConn = nil
	end
	local b = el.Back
	el.Back = nil
	if not b then
		return
	end
	if now or calm() then
		b:Destroy()
		return
	end
	tween(b, 0.25, { Position = UDim2.fromScale(b.Position.X.Scale, -0.2) })
	task.delay(0.3, function()
		b:Destroy()
	end)
end

-- a short tag that pops at `at` and floats up ------------------------------------------------------------------------------

function M.Tag(text: string, at: Vector2, color: Color3?)
	local touch = phone()
	local l = bigText(screen(), { Name = "Tag", Text = text, Size = UDim2.fromScale(if touch then 0.26 else 0.2, 0.08), Position = UDim2.fromScale(at.X, at.Y),
		Pair = { WHITE, color or RGB(255, 196, 40) }, ZIndex = 6, Stroke = 0.14, Rotation = -4 })
	UITheme.aspect(l, 4)
	slam(l, 2, 0.3)
	tween(l, 1.4, { Position = UDim2.fromScale(at.X, at.Y - 0.08) }, Enum.EasingStyle.Sine)
	task.delay(1.1, function()
		if l.Parent then
			tween(l, 0.3, { TextTransparency = 1 })
			local s = l:FindFirstChildOfClass("UIStroke")
			if s then
				tween(s, 0.3, { Transparency = 1 })
			end
		end
	end)
	task.delay(1.5, function()
		l:Destroy()
	end)
end

-- the wind wipe ---------------------------------------------------------------------------------------------------------------

-- cover 0..1: big cloud puffs swirl in from the edges round a vortex until they fill the screen; spin turns them
function M.Wipe(cover: number, spin: number)
	local w = el.Wipe
	if cover <= 0.001 then
		if w then
			w.Visible = false
		end
		return
	end
	if not w or not w.Parent then
		w = UITheme.frame(screen(), { Name = "Wipe", Transparency = 1, ZIndex = 20 })
		local veil = UITheme.frame(w, { Name = "Veil", Color = RGB(236, 246, 255), Transparency = 1, ZIndex = 20 })
		UITheme.gradient(veil, { RGB(255, 250, 236), RGB(206, 236, 255) }, 90)
		local imgs = {}
		for i, name in { "vfx_vortex", "ui_cloud_a", "ui_cloud_b", "ui_cloud_bank", "ui_cloud_a", "ui_cloud_b" } do
			local id = UITheme.asset(name)
			if id then
				local im = Instance.new("ImageLabel")
				im.Name = "Swirl" .. i
				im.BackgroundTransparency = 1
				im.Image = id
				im.ImageColor3 = if i == 1 then RGB(180, 230, 255) else WHITE
				im.AnchorPoint = Vector2.new(0.5, 0.5)
				im.SizeConstraint = Enum.SizeConstraint.RelativeXX
				im.ZIndex = 21 + i
				im.Parent = w
				table.insert(imgs, im)
			end
		end
		w:SetAttribute("Count", #imgs)
		el.Wipe = w
		el.WipeImgs = imgs
	end
	w.Visible = true
	local veil = w:FindFirstChild("Veil") :: Frame?
	if veil then
		veil.BackgroundTransparency = 1 - math.clamp((cover - 0.45) / 0.45, 0, 1)
	end
	for i, im in el.WipeImgs or {} do
		local a = spin * (if i % 2 == 0 then -1 else 1) * (0.6 + 0.15 * i) + i * 1.1
		local r = (1 - cover) * 0.55
		im.Position = UDim2.fromScale(0.5 + r * math.cos(a), 0.5 + r * math.sin(a) * 0.9)
		local s = 0.4 + 1.5 * cover + 0.1 * i
		im.Size = UDim2.fromScale(s, s)
		im.Rotation = math.deg(spin) * (if i == 1 then 2 else 0.5)
		im.ImageTransparency = 1 - math.clamp(cover * 1.6, 0, 1) * (if i == 1 then 0.7 else 0.95)
	end
end

-- keepWipe: the wind wipe stays up (the wake's way home unwinds it over the hub, then calls Hide again)
function M.Hide(now: boolean?, keepWipe: boolean?)
	M.HideCallBack(now)
	for _, k in { "Title", "Hint", "Uncork", "Facts", "Run" } do
		drop(k)
	end
	local wipe, imgs = el.Wipe, el.WipeImgs
	if keepWipe then
		el = { Wipe = wipe, WipeImgs = imgs }
	else
		drop("Wipe")
		el = {}
	end
end

return M
