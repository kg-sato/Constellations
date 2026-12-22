--!strict
-- RescueUI (Day 20, owner: "Fly & Save Pets"; rebuilt 2026-12-19 for the after-fall remake, storyboards
-- qa/canvas/10-motion-storyboards/v2-05 to v2-09, and 2026-12-20 for the storm clouds, v3-01 to v3-11): the screen text
-- of the rescue, one fact per beat, on ScreenGui "RescueUI" (DisplayOrder 52, over RevealUI). Scale-only, as UIValidate
-- wants it.
--   Caption(text?)             the pick's one line (storyboard v4-01, 2026-12-21): "Pick a Pet!" in the board's title
--                              look (Tap Simulator's), 0.62 across and 0.2 down, popped in; Caption(nil) fades it
--   Fact(kind, ...)            the reveal's facts (v4-02 / v4-03), 0.75 across: "name" (pet, rarity, colour) the name
--                              and its rarity under it; "odds" (n, seconds, onTick) "1 in N" counting up, then its
--                              slam. HideFacts().
--   Run(kind, ...)             the greeting's facts at the left: "distance" (metres), "best"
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
local TierScene = require((script.Parent :: Instance):WaitForChild("TierScene") :: ModuleScript) :: any

local M = {}

local RGB = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local PRICE = "R$19" -- ShopConfig SaveAllThree.PriceRobux
local INK = RGB(26, 20, 40)
local guis: { [string]: ScreenGui } = {}
local el: { [string]: any } = {}
local backConn: RBXScriptConnection? = nil

local function tween(inst: Instance, seconds: number, props: { [string]: any }, style: Enum.EasingStyle?, dir: Enum.EasingDirection?): Tween
	local tw = TweenService:Create(inst, TweenInfo.new(seconds, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out), props)
	tw:Play()
	return tw
end

local function screen(whole: boolean?): ScreenGui -- whole: over a phone's notch too (the wind wipe), above the rest
	local name = if whole then "RescueWipe" else "RescueUI"
	local have = guis[name]
	if have and have.Parent then
		return have
	end
	local g = UITheme.screenGui(Players.LocalPlayer:WaitForChild("PlayerGui"), name, if whole then 53 else 52)
	if whole then
		g.ScreenInsets = Enum.ScreenInsets.None
	end
	guis[name] = g
	-- Day 22: an open menu (Shop, Pets...) covers the rescue's text instead of the text drawing over it
	local lp = Players.LocalPlayer
	local function modal()
		g.Enabled = lp:GetAttribute("UIModalOpen") ~= true
	end
	lp:GetAttributeChangedSignal("UIModalOpen"):Connect(modal)
	modal()
	return g
end

local function phone(): boolean -- by the screen's height: Studio's phone view keeps the PC's mouse and keyboard
	local cam = workspace.CurrentCamera
	return UserInputService.TouchEnabled and cam ~= nil and cam.ViewportSize.Y < 600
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
		Anchor = o.Anchor, AnchorReason = o.AnchorReason, XAlign = o.XAlign, Caps = o.Caps })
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

-- the caption ---------------------------------------------------------------------------------------------------------------

-- the board's title look (v4-01 Pick, Tap Simulator's title): heavy words with a dark outline, a two-colour fill and a
-- soft glow behind; `at` = its middle, `h` = its height (of the screen's), aspect from its letters
local function title(name: string, text: string, at: Vector2, h: number, pair: { Color3 }, glowColor: Color3): Frame
	local holder = UITheme.frame(screen(), { Name = name, Transparency = 1, Size = UDim2.fromScale(0.96, h), Position = UDim2.fromScale(at.X, at.Y), ZIndex = 3 })
	UITheme.aspect(holder, math.max(1.5, 0.5 * #text + 0.3))
	glow(holder, glowColor, 0.55, 1.2)
	bigText(holder, { Name = "Text", Text = text, Size = UDim2.fromScale(1, 1), Pair = pair, ZIndex = 5, Stroke = 0.16, Caps = true })
	return holder
end

-- the one line of the pick (v4-01, owner 2026-12-21: no text that explains what is on screen): "Pick a Pet!" at 0.62
-- across and 0.2 down, sky-blue words, popped in over 0.24 s with a back ease. Caption(nil) fades it. They stand on a pill
-- with the storm itself moving in it (the Epic tier's world; no flat faces: owner, 2026-12-22).
function M.Caption(text: string?)
	local old = el.Caption
	el.Caption = nil
	-- one caption on screen whoever asks: any other that is not leaving goes
	local gui = guis.RescueUI
	if gui and gui.Parent then
		for _, c in gui:GetChildren() do
			if c.Name == "Caption" and c ~= old and not c:GetAttribute("Leaving") then
				c:Destroy()
			end
		end
	end
	if old and typeof(old) == "Instance" then
		local og = old :: GuiObject
		og:SetAttribute("Leaving", true)
		if calm() then
			og:Destroy()
		else
			for _, d in og:GetDescendants() do
				if d:IsA("TextLabel") then
					tween(d, 0.2, { TextTransparency = 1 })
				elseif d:IsA("UIStroke") then
					tween(d, 0.2, { Transparency = 1 })
				elseif d:IsA("ImageLabel") then
					tween(d, 0.2, { ImageTransparency = 1 })
				elseif d:IsA("CanvasGroup") then
					tween(d, 0.2, { GroupTransparency = 1 })
				elseif d:IsA("Frame") then
					tween(d, 0.2, { BackgroundTransparency = 1 })
				end
			end
			task.delay(0.21, function()
				og:Destroy()
			end)
		end
	end
	if not text then
		return
	end
	local holder = title("Caption", text, Vector2.new(0.62, 0.2), 0.12, { WHITE, RGB(159, 227, 255) }, RGB(143, 233, 255))
	local pill = UITheme.pill(holder, { Name = "Body", Kind = "Purple", Size = UDim2.fromScale(0.8, 1.05), ZIndex = 4 })
	local storm = TierScene.Mount(pill, "Epic", { Group = true, Corner = 0.5, Level = 1, ZIndex = 4, Scale = 0.38, Focus = Vector2.new(0.5, 0.5) }) -- 0.38: the whole storm fits so flat a frame, not a slice of its tornado
	storm.Frame.GroupColor3 = RGB(158, 150, 205) -- darker than the tier's own, so the words stay the brightest thing on it
	if not calm() then
		UITheme.pop(holder, 0.3, 0.24)
	end
	el.Caption = holder
end

-- the reveal's facts (v4-02 / v4-03 Name and Odds): to the right of the pet, 0.75 across, one under the other ---------------

local FACT_X = 0.75
local function factsBox(): Frame
	local f = el.Facts
	if f and f.Parent then
		return f
	end
	f = UITheme.frame(screen(), { Name = "Facts", Transparency = 1, ZIndex = 3 })
	el.Facts = f
	return f
end

-- "name" (pet, rarity, colour): the name at 0.42 down, 0.1 of the height, white with a glow of its rarity's colour,
-- popped in over 0.21 s; its rarity under it (0.55, 0.075; gold for a Legendary, else white) fades in 0.28 s later.
-- "odds" (n, seconds, onTick): "1 in N" at 0.68 (0.08) counts up over `seconds` and slams.
function M.Fact(kind: string, a: any?, b: any?, c: any?)
	local box = factsBox()
	if kind == "name" then
		local name, rarity, color = tostring(a), tostring(b or "Common"), (c or WHITE) :: Color3
		local n = title("Name", name, Vector2.new(FACT_X, 0.42), 0.1, { WHITE, RGB(223, 232, 246) }, color)
		n.Parent = box
		n.Size = UDim2.fromScale(0.46, 0.1)
		if not calm() then
			UITheme.pop(n, 0.3, 0.21)
		end
		local gold = rarity == "Legendary"
		local r = title("Rarity", rarity, Vector2.new(FACT_X, 0.55), 0.075, if gold then { RGB(255, 240, 138), RGB(255, 178, 31) } else { WHITE, RGB(223, 232, 246) }, color)
		r.Parent = box
		r.Size = UDim2.fromScale(0.4, 0.075)
		local parts: { Instance } = r:GetDescendants()
		local function alpha(k: number)
			for _, d in parts do
				if d:IsA("TextLabel") then
					d.TextTransparency = 1 - k
				elseif d:IsA("UIStroke") then
					d.Transparency = 1 - k
				elseif d:IsA("ImageLabel") then
					d.ImageTransparency = 1 - 0.45 * k
				end
			end
		end
		if calm() then
			return
		end
		alpha(0)
		task.delay(0.28, function()
			if r.Parent then
				UITheme.animate(r, 0.14, alpha)
			end
		end)
	elseif kind == "odds" then
		local n, seconds, onTick = tonumber(a) or 1, tonumber(b) or 0.48, c
		local o = title("Odds", "1 in 1", Vector2.new(FACT_X, 0.68), 0.08, { WHITE, RGB(223, 232, 246) }, WHITE)
		o.Parent = box
		o.Size = UDim2.fromScale(0.36, 0.08)
		UITheme.aspect(o, math.max(1.5, 0.5 * #("1 in " .. LuckMath.FormatOneIn(n)) + 0.3))
		local l = o:FindFirstChild("Text") :: TextLabel
		local digits = math.max(1, math.log10(math.max(n, 1)))
		local lastK = 0
		if calm() or seconds <= 0 then
			l.Text = "1 in " .. LuckMath.FormatOneIn(n)
			return
		end
		UITheme.animate(l, seconds, function(u: number)
			-- creeping first, racing at the end (the board's u^1.6); a tick on each power of ten
			local v = n ^ (u ^ 1.6)
			l.Text = "1 in " .. LuckMath.FormatOneIn(if u >= 1 then n else v)
			local k = math.floor(math.log10(math.max(v, 1)))
			if k > lastK and k < digits and type(onTick) == "function" then
				lastK = k;
				(onTick :: any)(k)
			end
			if u >= 1 then -- the slam: 1.4 and back over the next 0.24 s
				UITheme.pop(o, 1.4, 0.24)
			end
		end)
	end
end

function M.HideFacts()
	drop("Facts")
end

-- the greeting's facts: distance, NEW BEST --------------------------------------------------------------------------------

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
	local row = UITheme.frame(runBox(), { Name = name, Transparency = 1, Size = UDim2.fromScale(if touch then 0.34 else 0.26, if touch then 0.12 else 0.08), Position = UDim2.fromScale(RUN_X - 0.4, y),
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
	if kind == "distance" then
		local row, l = runRow("Distance", "icon_wingpower", 0.38, { WHITE, RGB(120, 200, 255) })
		UITheme.countTo(l, 0, tonumber(value) or 0, if calm() then 0 else 0.45, { Suffix = " m", Format = commas })
		el.Distance = row
	elseif kind == "best" then
		local row = el.Distance
		if not row or not row.Parent then
			return
		end
		local tag = UITheme.pill(row, { Name = "NewBest", Kind = "Gold", Text = "NEW BEST!", Size = UDim2.fromScale(0.5, 0.62), Position = UDim2.fromScale(1.26, 0.1), ZIndex = 8, TextStroke = 0.12 })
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
		lbl.Size = UDim2.fromScale(0.86, 0.6)
		lbl.Position = UDim2.fromScale(0.5, 0.45)
	end
	local price = btn:FindFirstChild("Price") :: GuiObject?
	if price then
		price.Visible = false -- a second line has no room at this size; the purchase window names the price again
	end
	local touch = phone()
	local at, size = UDim2.fromScale(if touch then 0.86 else 0.88, 0.17), UDim2.fromScale(if touch then 0.24 else 0.12, if touch then 0.14 else 0.07)
	if calm() then
		btn.Position, btn.Size, btn.Rotation = at, size, 0
	else
		tween(btn, 0.35, { Position = at, Size = size, Rotation = 0 }, Enum.EasingStyle.Back, Enum.EasingDirection.In)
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
		w = UITheme.frame(screen(true), { Name = "Wipe", Transparency = 1, ZIndex = 20 })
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
	for _, k in { "Caption", "Facts", "Run" } do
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
