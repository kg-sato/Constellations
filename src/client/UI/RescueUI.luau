--!strict
-- RescueUI (Day 20, owner: "Fly & Save Pets"; rebuilt 2026-12-19 for the after-fall remake, storyboards
-- qa/canvas/10-motion-storyboards/v2-05 to v2-09, and 2026-12-20 for the storm clouds, v3-01 to v3-11): the screen text
-- of the rescue, one fact per beat, on ScreenGui "RescueUI" (DisplayOrder 52, over RevealUI). Scale-only, as UIValidate
-- wants it.
--   Caption(text?)             the pick's one line (storyboard v4-01, 2026-12-21): "Pick a Pet!" in the board's title
--                              look (Tap Simulator's), at the top in the middle, over the three pets, popped in; Caption(nil) fades it
--   Pick(text?, act)          the green button under the three pets once one is chosen (owner, 2027-01-01: "Add a confirmation button for choosing
--                              the pet"): "SAVE THIS PET"; Pick(nil) takes it away
--   Fact(kind, ...)            the reveal's facts (v4-02 / v4-03), 0.75 across: "name" (pet, rarity, colour) the name
--                              and its rarity under it; "odds" (n, seconds, onTick) "1 in N" counting up, then its
--                              slam. HideFacts().
--   Run(kind, ...)             the way home's facts at the left (Cine/HomecomingFilm): "distance" (metres), "best"; HideRun()
--   ShowCallBack(seconds, offer, at) / DockCallBack() / HideCallBack(now): CALL THEM BACK! in the hub, then a small
--                              pill top right until `seconds` are over or he flies again. A tap opens UI/CallBackCard with the
--                              three pets; offer = { Pets, Zone, Until, Buy } is that card's; the button's time stands still behind it
--   Wipe(cover, spin)          the wind wipe (UI/CloudCover) over the whole screen, 0 clear .. 1 covered
--   Hide(now, keepWipe)        everything (CutsceneClient's cleanup); keepWipe leaves the wind wipe up
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local LuckMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LuckMath") :: ModuleScript) :: any
local OddsCount = require((script.Parent :: Instance):WaitForChild("OddsCount") :: ModuleScript) :: any
local TierScene = require((script.Parent :: Instance):WaitForChild("TierScene") :: ModuleScript) :: any
local Kit = require((script.Parent :: Instance):WaitForChild("ScreenKit") :: ModuleScript) :: any
local CallBackCard = require((script.Parent :: Instance):WaitForChild("CallBackCard") :: ModuleScript) :: any
local CloudCover = require((script.Parent :: Instance):WaitForChild("CloudCover") :: ModuleScript) :: any
local Toasts = require((script.Parent :: Instance):WaitForChild("Toasts") :: ModuleScript) :: any

local M = {}

local RGB = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local INK = RGB(26, 20, 40)
local guis: { [string]: ScreenGui } = {}
local el: { [string]: any } = {}
local backConn: RBXScriptConnection? = nil
local backCard: any = nil -- the three pets behind the button, while they are open

local function tween(inst: Instance, seconds: number, props: { [string]: any }, style: Enum.EasingStyle?, dir: Enum.EasingDirection?): Tween
	local tw = TweenService:Create(inst, TweenInfo.new(seconds, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out), props)
	tw:Play()
	return tw
end

local function screen(): ScreenGui
	local name = "RescueUI"
	local have = guis[name]
	if have and have.Parent then
		return have
	end
	local g = UITheme.screenGui(Players.LocalPlayer:WaitForChild("PlayerGui"), name, 52)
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

-- the one line of the pick (v4-01, owner 2026-12-21: no text that explains what is on screen): "Pick a Pet!" at the
-- top in the middle (since 31 December 2026 the three pets fill the picture under it), sky-blue words, popped in over 0.24 s with a back ease. Caption(nil) fades it. They stand on a pill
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
	local holder = title("Caption", text, Vector2.new(0.5, 0.092), 0.1, { WHITE, RGB(159, 227, 255) }, RGB(143, 233, 255))
	local words = holder:FindFirstChild("Text") :: TextLabel
	words.Size = UDim2.fromScale(1, 0.84)
	local pill = UITheme.pill(holder, { Name = "Body", Kind = "Purple", Size = UDim2.fromScale(1.1, 1.24), ZIndex = 4 })
	-- the border of the game's other cards (UI/OfferCard), over the storm that fills the pill
	local rim = UITheme.frame(holder, { Name = "Rim", Transparency = 1, Size = pill.Size, ZIndex = 5 })
	UITheme.corner(rim, 0.5)
	UITheme.outline(rim, { Dark = UITheme.Look.Edge, LightAlpha = UITheme.Look.Light })
	local function fit() -- as wide as the words that are drawn, with room at both round ends
		local box, w = holder.AbsoluteSize, UITheme.words(words).X
		if box.X > 0 and w > 0 then
			pill.Size = UDim2.fromScale((w + 1.05 * box.Y) / box.X, 1.24)
			rim.Size = pill.Size
		end
	end
	UITheme.onWords(words, fit)
	fit()
	local storm = TierScene.Mount(pill, "Epic", { Group = true, Corner = 0.5, Level = 1, ZIndex = 4, Scale = 0.38, Focus = Vector2.new(0.5, 0.5) }) -- 0.38: the whole storm fits so flat a frame, not a slice of its tornado
	storm.Frame.GroupColor3 = RGB(158, 150, 205) -- darker than the tier's own, so the words stay the brightest thing on it
	if not calm() then
		UITheme.pop(holder, 0.3, 0.24)
	end
	el.Caption = holder
end

function M.Pick(text: string?, act: (() -> ())?)
	local old = el.Pick
	if text and old and old.Parent then
		return -- it stands there already; he only points at another one
	end
	drop("Pick")
	if not text then
		return
	end
	local g = screen()
	local high = math.max(0.13, if UserInputService.TouchEnabled then 56 / math.max(g.AbsoluteSize.Y, 1) else 0)
	local box = UITheme.frame(g, { Name = "Pick", Transparency = 1, Size = UDim2.fromScale(0.5, high), Position = UDim2.fromScale(0.5, 0.97 - high / 2), ZIndex = 6 })
	UITheme.aspect(box, 4)
	local b = UITheme.candyButton(box, { Name = "SavePet", Kind = "LimeTSR", TSR = true, Corner = 0.28, Text = text, Size = UDim2.fromScale(1, 1), ZIndex = 7, OnActivated = act })
	UITheme.shine(b, { Alpha = 0.45, Every = 2.2 })
	UITheme.pop(b, 0.4, 0.3)
	el.Pick = box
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
-- "odds" (n, seconds, onTick): "1 in N" at 0.68 (0.08) counts up over `seconds` in whole numbers and lands (UI/OddsCount);
-- onTick(k) at every number that is seen, k rising to 8.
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
		local words = "1 in " .. LuckMath.WholeOneIn(n)
		local o = UITheme.frame(box, { Name = "Odds", Transparency = 1, Size = UDim2.fromScale(0.36, 0.08), Position = UDim2.fromScale(FACT_X, 0.68), ZIndex = 3 })
		UITheme.aspect(o, math.max(1.5, 0.56 * #words + 0.3))
		glow(o, WHITE, 0.55, 1.2)
		local line = OddsCount.New(o, { Name = "Text", Size = UDim2.fromScale(1, 1), ZIndex = 5, Stroke = 0.16, Glow = true, Pair = { WHITE, RGB(223, 232, 246) } })
		if calm() or seconds <= 0 then
			line.Show(n)
			return
		end
		line.Count(n, seconds, function(i: number, all: number)
			if i < all and type(onTick) == "function" then
				(onTick :: any)(8 * i / all) -- the ticks climb, a little under eight steps in all
			end
		end)
	end
end

function M.HideFacts()
	drop("Facts")
end

-- the way home's facts: distance, NEW BEST --------------------------------------------------------------------------------

-- the hub's own things are back while the facts still stand: they are clear of the menu buttons, on a phone under the money corner too
local function runAt(): (number, number)
	return if UserInputService.TouchEnabled then 0.125 else 0.09, if phone() then 0.5 else 0.38
end

local function runBox(): Frame
	local f = el.Run
	if f and f.Parent then
		return f
	end
	f = UITheme.frame(screen(), { Name = "Run", Transparency = 1, ZIndex = 3 })
	el.Run = f
	Toasts.SetHeld(true, "Run") -- the facts outlive their film for a moment, where the hub's notices stand
	f.Destroying:Connect(function()
		Toasts.SetHeld(false, "Run")
	end)
	return f
end

local function runRow(name: string, icon: string, pair: any): (Frame, TextLabel)
	local touch = phone()
	local x, y = runAt()
	local row = UITheme.frame(runBox(), { Name = name, Transparency = 1, Size = UDim2.fromScale(if touch then 0.34 else 0.26, if touch then 0.12 else 0.08), Position = UDim2.fromScale(x - 0.46, y),
		Anchor = Vector2.new(0, 0.5), AnchorReason = "the facts stand at the left edge beside the player", ZIndex = 4 })
	UITheme.aspect(row, 5)
	UITheme.icon(row, icon, { Name = "Icon", Size = UDim2.fromScale(0.2, 1.1), Position = UDim2.fromScale(0.1, 0.5), ZIndex = 5 })
	local l = bigText(row, { Name = "Value", Text = "", Size = UDim2.fromScale(0.78, 1), Position = UDim2.fromScale(0.6, 0.5), Pair = pair, ZIndex = 6,
		XAlign = Enum.TextXAlignment.Left, Stroke = 0.13 })
	if calm() then
		row.Position = UDim2.fromScale(x, y)
	else
		tween(row, 0.32, { Position = UDim2.fromScale(x, y) }, Enum.EasingStyle.Back)
	end
	return row, l
end

function M.Run(kind: string, value: any?)
	if kind == "distance" then
		local row, l = runRow("Distance", "icon_speed", { WHITE, RGB(120, 200, 255) })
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

local BACK_PAIR = { Color3.fromHex("#FFB648"), Color3.fromHex("#FF4F8B") } -- the Shop's Save All 3 card (ShopScreen)

local BACK_X = 0.988 -- its right edge: at the far right of the screen, large and small (owner, 2026-12-27)
function M.ShowCallBack(seconds: number, offer: any, at: Vector2?)
	M.HideCallBack(true)
	local g = screen()
	local touch = phone()
	local y = if at then at.Y else 0.5
	-- 2026-12-27 (owner: "make the call back button look nicer"): the Shop's Save All 3 card lying down: its colours, drifting
	-- paws, the big paw before turning rays, a green price; the time left runs out along the bottom edge
	local btn = UITheme.candyButton(g, { Name = "CallBack", Kind = "Gold", TSR = true, Corner = 0.2, Text = "CALL THEM BACK!",
		Size = UDim2.fromScale(if touch then 0.32 else 0.22, if touch then 0.3 else 0.2), Position = UDim2.fromScale(BACK_X, y), ZIndex = 5,
		OnActivated = function()
			el.BackOpen()
		end })
	btn.AnchorPoint = Vector2.new(1, 0.5)
	UITheme.aspect(btn, 2.5)
	local grad = btn:FindFirstChildOfClass("UIGradient")
	if grad then
		grad.Color = Kit.slabSeq(BACK_PAIR)
	end
	UITheme.outline(btn, { LightAlpha = 0.55 })
	Kit.ownEdge(btn, BACK_PAIR)
	local art = Kit.artLayer(btn, 0.2)
	Kit.featherTile(art, 2.5, 1, 0.34, "pat_paw", 0.76)
	UITheme.rays(art, { Alpha = 0.34, Size = 1.7, Position = UDim2.fromScale(0.165, 0.46), Spin = 38, ZIndex = art.ZIndex })
	local paw = UITheme.icon(btn, "icon_pets", { Name = "Paw", Size = UDim2.fromScale(0.36, 0.9), Position = UDim2.fromScale(0.165, 0.44), ZIndex = 8 })
	local lbl = btn:FindFirstChild("Label") :: TextLabel?
	if lbl then
		lbl.Size = UDim2.fromScale(0.64, 0.34)
		lbl.Position = UDim2.fromScale(0.65, 0.235)
	end
	local strip = UITheme.frame(btn, { Name = "Strip", Color = RGB(40, 12, 40), Transparency = 0.55, Size = UDim2.fromScale(0.6, 0.18), Position = UDim2.fromScale(0.65, 0.49), ZIndex = 7 })
	UITheme.corner(strip, 0.5)
	bigText(strip, { Name = "What", Text = "SAVE ALL 3 PETS", Size = UDim2.fromScale(0.92, 0.84), Position = UDim2.fromScale(0.5, 0.5), Pair = "Gold", ZIndex = 8, Stroke = 0.13 })
	local price = Kit.tsrPill(btn, { Name = "Price", Kind = "Lime", Text = utf8.char(0xE002), Corner = 0.3, Size = UDim2.fromScale(0.48, 0.27), Position = UDim2.fromScale(0.65, 0.755), ZIndex = 8, TextStroke = 0.12 })
	UITheme.shine(price, { Alpha = 0.4 })
	Kit.ProductPrice("SaveAllThree", function(robux: number)
		local text = price:FindFirstChild("Label") :: TextLabel?
		if text then
			text.Text = `{utf8.char(0xE002)} {robux}`
		end
	end)
	local track = UITheme.frame(btn, { Name = "Left", Color = RGB(40, 12, 40), Transparency = 0.55, Size = UDim2.fromScale(0.86, 0.045), Position = UDim2.fromScale(0.5, 0.945), ZIndex = 8 })
	UITheme.corner(track, 0.5)
	local timer = UITheme.frame(track, { Name = "Fill", Color = WHITE, Size = UDim2.fromScale(1, 1), Position = UDim2.fromScale(0.5, 0.5), ZIndex = 9 })
	UITheme.corner(timer, 0.5)
	if not calm() then -- it slides in from the right, then the paw waves
		btn.Position = UDim2.fromScale(1.4, y)
		tween(btn, 0.4, { Position = UDim2.fromScale(BACK_X, y) }, Enum.EasingStyle.Back)
		task.delay(0.4, function()
			if paw.Parent then
				TweenService:Create(paw, TweenInfo.new(0.12, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 5, true), { Rotation = 14 }):Play()
			end
		end)
	end
	local run = tween(timer, seconds, { Size = UDim2.fromScale(0, 1) }, Enum.EasingStyle.Linear)
	el.Back = btn
	function el.BackOpen()
		if backCard or el.Back ~= btn then
			return
		end
		run:Pause()
		backCard = CallBackCard.Open({ Pets = offer.Pets, Zone = offer.Zone, Until = offer.Until, Buy = offer.Buy, OnClose = function()
			backCard = nil
			run:Play()
		end })
	end
	Players.LocalPlayer:SetAttribute("CallBackDocked", nil)
	Players.LocalPlayer:SetAttribute("CallBack", true) -- on a phone the HUD's right column makes room for it (HUDController)
	local clock = 0
	backConn = RunService.RenderStepped:Connect(function(dt: number)
		clock += if backCard then 0 else dt
		local me = Players.LocalPlayer
		btn.Visible = (me:GetAttribute("CineState") or "") == "" and me:GetAttribute("FilmShot") == nil -- never over a film of the hub
		if clock >= seconds or os.clock() >= offer.Until or Players.LocalPlayer:GetAttribute("ActiveState") ~= "Hub" then
			M.HideCallBack()
		end
	end)
end

-- the button shrinks and docks at the top right, where it stays until the window ends
function M.DockCallBack()
	local btn = el.Back
	if not btn or not btn.Parent then
		return
	end
	Players.LocalPlayer:SetAttribute("CallBackDocked", true) -- small now: other cards may show again (HUDController)
	local lbl = btn:FindFirstChild("Label") :: TextLabel?
	if lbl then
		lbl.Text = "CALL BACK"
		lbl.Size = UDim2.fromScale(0.62, 0.44)
		lbl.Position = UDim2.fromScale(0.65, 0.3)
	end
	local strip = btn:FindFirstChild("Strip") :: GuiObject?
	if strip then
		strip.Visible = false -- no room for its words at this size
	end
	local touch = phone()
	local at, size = UDim2.fromScale(BACK_X, if touch then 0.27 else 0.36), UDim2.fromScale(if touch then 0.24 else 0.12, if touch then 0.2 else 0.11) -- on a PC over the HUD's right column (Away Bonus)
	if calm() then
		btn.Position, btn.Size = at, size
	else
		tween(btn, 0.35, { Position = at, Size = size }, Enum.EasingStyle.Back, Enum.EasingDirection.In)
	end
end

function M.HideCallBack(now: boolean?)
	if backConn then
		backConn:Disconnect()
		backConn = nil
	end
	local b = el.Back
	el.Back = nil
	if backCard then
		backCard.Close()
	end
	if not b then
		return
	end
	Players.LocalPlayer:SetAttribute("CallBack", nil)
	if now or calm() then
		b:Destroy()
		return
	end
	tween(b, 0.25, { Position = UDim2.fromScale(b.Position.X.Scale, -0.2) })
	task.delay(0.3, function()
		b:Destroy()
	end)
end

-- the wind wipe: the block clouds that close over the whole screen (UI/CloudCover)
function M.Wipe(cover: number, spin: number)
	CloudCover.Set(cover, spin)
end

-- keepWipe: the wind wipe stays up (CutsceneClient opens it over the hub)
function M.Hide(now: boolean?, keepWipe: boolean?)
	M.HideCallBack(now)
	for _, k in { "Caption", "Pick", "Facts", "Run" } do
		drop(k)
	end
	el = {}
	if not keepWipe then
		CloudCover.Set(0)
	end
end

return M
