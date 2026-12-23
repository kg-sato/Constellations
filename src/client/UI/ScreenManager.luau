--!nocheck
-- ScreenManager (S5, Wave 1): one modal at a time on ScreenGui "Screens" (DisplayOrder 40). A modal = "Dim" (Active
-- frame, eats clicks) > stud "Panel" with a striped header and a touch-sized red X. Opens with UIMotion popIn; closes
-- with X, Escape or ButtonB. While a modal is open the LocalPlayer attribute UIModalOpen is true (FlightClient and
-- LaunchUI ignore launch input) and keyboard Space is sunk. Wave 1 screens are styled "Coming soon" placeholders; a
-- later wave replaces one with ScreenManager.Register(name, { Title, Header, Build = function(body, args, api) end }).
-- ScreenManager.IsOpen(): boolean is true while any modal is open (FlightClient hides the aim prompt behind it).
-- Wave 2: Build gets api = { Gui, Close, Open, IsCurrent, Dims = { W, H (body px), A (W / H), Touch, T (smallest
-- touch target as a fraction of the body height) } }. Opening the open screen again with args rebuilds it.
-- UI LOCK (References/H_Lobby_UI_Lock/LOCK_GUIDE.md): every window is the same straight charcoal panel (UITheme.panel)
-- under a striped colour header with the X inside it; no studded or header-hued variant, no black slab under it. A
-- screen's tabs go in the header band (ScreenKit Kit.headTabs reads Dims.HH / HX / PW / PH), never beside the window.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local TweenService = game:GetService("TweenService")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local Signal = require(Shared:WaitForChild("Signal"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))

local ScreenManager = {}
ScreenManager.Opened = Signal.new() -- (name, args)
ScreenManager.Closed = Signal.new() -- (name)

local CENTER = Vector2.new(0.5, 0.5)
-- REF-185: world blur, shade and vignette behind an open modal come from UITheme.Look (Day 23: Blur, Shade, ShadeColor, Vignette)
local DIM_COLOR = Color3.fromRGB(0, 0, 0)
local SINK_ACTION = "S5_ModalSinkSpace"
-- a window rises by this much as it opens and sinks as it closes. It used to grow, and every frame of growth lays its text
-- out again: 60 to 200 ms a frame in the Index and Pets, where a move costs nothing (measured 2026-12-22)
local RISE = UDim2.fromScale(0, 0.1)

-- Wave 1 placeholders (Wave 2 registers the real screens under the same names)
local PLACEHOLDERS = {
	Shop = { Title = "SHOP", Header = "HeaderGold", Icon = "icon_shop", Text = "Passes, potions and bundles land here soon." },
	Wings = { Title = "WING SHOP", Header = "HeaderMagenta", Icon = "icon_wings", Text = "Buy and equip all six wing tiers here." },
	Index = { Title = "PET INDEX", Header = "HeaderMagenta", Icon = "icon_index", Text = "Find every pet of a section to claim its reward." },
	Pets = { Title = "PETS", Header = "HeaderMagenta", Icon = "icon_pets", Text = "Equip, merge and place your pets here." },
	Daily = { Title = "DAILY REWARD", Header = "HeaderBlue", Icon = "icon_daily", Text = "Claim a gift every day to grow your streak." },
}

local defs = {}
local gui = nil
local backdrop = nil -- edge-to-edge ScreenGui "ScreensBackdrop" (dim + vignette reach past the phone safe insets)
local ctxRef = nil
local current = nil -- { Name, Dim, Panel, Close, Cleanup, PrevSelected }

-- one Lighting blur and one backdrop shared by every modal; tweened in and out, instant under ReducedMotion
local function setBlur(on)
	local b = Lighting:FindFirstChild("ModalBlur")
	if not b then
		b = Instance.new("BlurEffect")
		b.Name = "ModalBlur"
		b.Size = 0
		b.Parent = Lighting
	end
	local L = UITheme.Look
	local goal = if on then L.Blur else 0
	local shade = backdrop and backdrop:FindFirstChild("Backdrop")
	if backdrop and on then
		backdrop.Enabled = true
		if shade then
			shade.BackgroundColor3 = L.ShadeColor -- Day 23: a navy tint keeps the green hub from turning olive grey
		end
		for _, v in (if shade then shade:GetChildren() else {}) do
			v.BackgroundTransparency = L.Vignette -- scales the vignette's edge darkening (0 = full, 1 = none)
			v.BackgroundColor3 = L.ShadeColor
		end
	end
	if UITheme.Motion and UITheme.Motion.reduced then
		b.Size = goal
		if shade then
			shade.BackgroundTransparency = if on then L.Shade else 1
		end
	else
		local ti = TweenInfo.new(if on then 0.2 else 0.12)
		TweenService:Create(b, ti, { Size = goal }):Play()
		if shade then
			TweenService:Create(shade, ti, { BackgroundTransparency = if on then L.Shade else 1 }):Play()
		end
	end
	if backdrop and not on then
		task.delay(0.14, function()
			if not current then
				backdrop.Enabled = false
			end
		end)
	end
end

-- Wing Workshop (board v2-01, its live card): a window may leave a hole in the backdrop over one of its frames, so the
-- real world shows through it, sharp. api.Hole(frame) turns the blur off and draws the shade as four frames round the
-- frame's box, kept on it every frame (the window springs, slides and turns); api.Hole(nil) puts the plain backdrop back.
local function holeOff(entry, fade)
	if entry.HoleConn then
		entry.HoleConn:Disconnect()
		entry.HoleConn = nil
	end
	local box = entry.HoleShade
	entry.HoleShade = nil
	if box then
		for _, f in box:GetChildren() do
			TweenService:Create(f, TweenInfo.new(if fade then 0.12 else 0), { BackgroundTransparency = 1 }):Play()
		end
		task.delay(if fade then 0.14 else 0, function()
			box:Destroy()
		end)
	end
	local shade = backdrop and backdrop:FindFirstChild("Backdrop")
	if shade then
		shade.Visible = true
	end
end

local function setHole(entry, frame)
	holeOff(entry, false)
	local shade = backdrop and backdrop:FindFirstChild("Backdrop")
	if not (frame and shade) then
		setBlur(true)
		return
	end
	local L = UITheme.Look
	local b = Lighting:FindFirstChild("ModalBlur")
	if b then
		TweenService:Create(b, TweenInfo.new(0.12), { Size = 0 }):Play() -- replaces the opening tween
	end
	TweenService:Create(shade, TweenInfo.new(0), { BackgroundTransparency = 1 }):Play()
	shade.Visible = false
	local box = UITheme.frame(backdrop, { Name = "HoleShade", Transparency = 1, ZIndex = 1 })
	for name, r in { Top = { 0.5, -20, 41, 40 }, Bottom = { 0.5, 21, 41, 40 }, Left = { -20, 0.5, 40, 1 }, Right = { 21, 0.5, 40, 1 } } do
		local f = UITheme.frame(box, { Name = name, Color = L.ShadeColor, Transparency = 1, Size = UDim2.fromScale(r[3], r[4]), Position = UDim2.fromScale(r[1], r[2]), ZIndex = 1 })
		f:SetAttribute("Bleed", true) -- the shade runs past the screen by design (ui_probe)
		if UITheme.Motion and UITheme.Motion.reduced then
			f.BackgroundTransparency = L.Shade
		else
			TweenService:Create(f, TweenInfo.new(0.2), { BackgroundTransparency = L.Shade }):Play()
		end
	end
	local function follow()
		local o, sz = backdrop.AbsolutePosition, backdrop.AbsoluteSize
		local p, fs = frame.AbsolutePosition, frame.AbsoluteSize
		if frame.Parent and sz.X > 0 and sz.Y > 0 then
			box.Position = UDim2.fromScale((p.X + fs.X / 2 - o.X) / sz.X, (p.Y + fs.Y / 2 - o.Y) / sz.Y)
			box.Size = UDim2.fromScale(fs.X / sz.X, fs.Y / sz.Y)
			box.Rotation = frame.AbsoluteRotation
		end
	end
	follow()
	entry.HoleShade, entry.HoleConn = box, RunService.RenderStepped:Connect(follow)
end

-- dark vignette: two edge-darkening gradient frames (no radial gradient in Roblox UI)
local function vignette(dim)
	for i, rot in { 0, 90 } do
		local v = UITheme.frame(dim, { Name = "Vignette" .. i, Color = DIM_COLOR, Transparency = 0, ZIndex = 1 })
		local g = Instance.new("UIGradient")
		g.Rotation = rot
		g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.65), NumberSequenceKeypoint.new(0.22, 1), NumberSequenceKeypoint.new(0.78, 1), NumberSequenceKeypoint.new(1, 0.65) })
		g.Parent = v
	end
end

local function sfx(key)
	if ctxRef and ctxRef.State then
		ctxRef.State.PlaySfx(key)
	end
end

local function setModalAttr(on)
	local lp = Players.LocalPlayer
	if lp then
		lp:SetAttribute("UIModalOpen", on)
	end
end

local function sinkSpace()
	return Enum.ContextActionResult.Sink
end

-- def: { Title: string, Header: string? (UITheme.Gradients key), Icon: string?, Text: string?,
--        Build: ((body: Frame, args: table?, api: { Close: () -> (), Gui: ScreenGui }) -> (() -> ())?)? }
function ScreenManager.Register(name, def)
	defs[name] = def
end

function ScreenManager.IsOpen(name)
	return current ~= nil and (name == nil or current.Name == name)
end

function ScreenManager.Current()
	return current and current.Name
end

-- "Coming soon" body: big icon, gold headline, one line of white text
local function buildPlaceholder(body, def)
	UITheme.icon(body, def.Icon or "icon_gift", { Name = "Icon", Size = UDim2.fromScale(1, 0.34), Position = UDim2.fromScale(0.5, 0.27), ZIndex = body.ZIndex + 1 })
	UITheme.label(body, { Name = "Soon", Text = "COMING SOON!", Color = UITheme.Colors.Gold, Size = UDim2.fromScale(0.8, 0.17), Position = UDim2.fromScale(0.5, 0.6), ZIndex = body.ZIndex + 2, Stroke = 0.1 })
	if def.Text and def.Text ~= "" then
		UITheme.label(body, { Name = "Info", Text = def.Text, Size = UDim2.fromScale(0.88, 0.11), Position = UDim2.fromScale(0.5, 0.8), ZIndex = body.ZIndex + 2, Stroke = 0.08 })
	end
end

function ScreenManager.Close(instant)
	local cur = current
	if not cur then
		return
	end
	current = nil
	if cur.Cleanup then
		local ok, err = pcall(cur.Cleanup)
		if not ok then
			warn("[ScreenManager] cleanup failed for " .. cur.Name .. ": " .. tostring(err))
		end
	end
	ContextActionService:UnbindAction(SINK_ACTION)
	setModalAttr(false)
	if cur.TouchWatch then
		cur.TouchWatch:Disconnect()
	end
	if cur.TouchOff then
		GuiService.TouchControlsEnabled = true
	end
	if GuiService.SelectedObject and GuiService.SelectedObject:IsDescendantOf(cur.Dim) then
		local prev = cur.PrevSelected
		GuiService.SelectedObject = if prev and prev.Parent and prev.Visible then prev else nil
	end
	sfx("UIClose")
	if cur.HoleShade then
		holeOff(cur, not instant)
	end
	if not current then
		setBlur(false)
	end
	local dim, panel = cur.Dim, cur.Panel
	if instant or (UITheme.Motion and UITheme.Motion.reduced) then
		dim:Destroy()
	else
		dim.Active = false
		if cur.Window then
			TweenService:Create(cur.Window, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = cur.Window.Position + RISE }):Play()
		end
		task.delay(0.13, function()
			dim:Destroy()
		end)
	end
	ScreenManager.Closed:Fire(cur.Name)
end

function ScreenManager.Open(name, args)
	if not gui or type(name) ~= "string" then
		return false
	end
	if current and current.Name == name and args == nil then
		return true
	end
	if current then
		ScreenManager.Close(true)
	end
	local def = defs[name] or PLACEHOLDERS[name] or { Title = string.upper(name), Text = "" }
	local mt = UITheme.metrics(gui)
	local small = mt.Touch and mt.H < 600

	local dim = Instance.new("Frame")
	dim.Name = "Dim"
	dim.AnchorPoint = CENTER
	dim.Position = UDim2.fromScale(0.5, 0.5)
	dim.Size = UDim2.fromScale(1, 1)
	dim.BackgroundTransparency = 1 -- the colour lives on the edge-to-edge backdrop
	dim.BorderSizePixel = 0
	dim.Active = true
	dim.ZIndex = 1
	dim.Parent = gui
	setBlur(true)

	-- Day 20 (owner: "the clean UI layout of tap simulator reborn", "the UI actually uses the space given", "there isnt a
	-- useless background color for every single UI"): the TSR window. A top bar floats over the blurred world: the
	-- title big on the left, the screen's tabs after it (Kit.headTabs), the red X on the right. Under it either nothing
	-- (def.Layout = "Full": the Shop's cards sit straight on the world) or one dark glass panel (UITheme.glass). Sizes
	-- are shares of the screen (def.Size = { W, H } of the panel; default 0.76 x 0.66), with no pixel caps, so big
	-- monitors get big windows; a short touch screen gets the whole safe area.
	local full = def.Layout == "Full"
	local tsr = def.Look == "TSR"
	local share = def.Size or { 0.76, 0.66 }
	local topPx = if small then math.max(52, mt.H * 0.13) else math.max(56, mt.H * 0.085)
	local gap = topPx * 0.14
	local winW = if small then mt.W * 0.97 elseif full then mt.W * 0.88 else mt.W * share[1]
	local contentH = if small then mt.H * 0.97 - topPx - gap elseif full then mt.H * 0.9 - topPx - gap else mt.H * share[2]
	local winH = topPx + gap + contentH
	-- Day 22 (owner: the Pets menu "so squished vertically"): def.Side = a tall card beside the panel, outside it, as
	-- TSR-05's stat card (api.Side, its px in Dims.SW / Dims.SH). { Aspect = w / h } makes it as tall as the window on
	-- every screen, phones too (the panel gives it the room); a number is a share of the screen's width, not on phones.
	-- { Phone = false } leaves it off phones (the Sky Tree keeps its card in a drawer there).
	local sideAspect = if type(def.Side) == "table" and not (small and def.Side.Phone == false) then tonumber(def.Side.Aspect) else nil
	local sideW = if full then 0 elseif sideAspect then winH * sideAspect elseif small then 0 else mt.W * (tonumber(def.Side) or 0)
	local sideGap = if sideW > 0 then mt.W * 0.022 else 0 -- clear of the X hanging over the panel's corner
	if sideAspect and sideW > 0 then
		winW = math.min(winW, mt.W * 0.97 - sideGap - sideW)
	end
	local totalW = winW + sideGap + sideW
	local mainX = winW / totalW
	local window = UITheme.frame(dim, { Name = "Window", Transparency = 1, Size = UDim2.fromScale(totalW / mt.W, winH / mt.H), ZIndex = 2 })
	window.Active = true
	window.SelectionGroup = true

	-- the top bar: title, tabs area, X (all in window shares)
	local topH = topPx / winH
	local top = UITheme.frame(window, { Name = "TopBar", Transparency = 1, Size = UDim2.fromScale(mainX, topH), Position = UDim2.fromScale(mainX / 2, topH / 2), ZIndex = 4 })
	local titleText = UITheme.case(def.Title or name)
	local titleW = math.min(0.34, (#titleText * 0.56 * topPx * 0.82 + topPx * 0.2) / winW)
	-- Day 20 (owner: "Yes, follow TSR"): def.Look = "TSR" gives Tap Simulator REBORN's window: a bigger cyan gradient
	-- title that hangs over the panel's top edge, the X turned on its corner, a solid navy panel on a darker turned plate.
	-- Measured on TSR-05 (docs/PETS_SCREEN_PLAN.md): the title stands upright, half of it above the panel; the X is
	-- turned 8.4 degrees with its centre near the panel's corner; the panel starts under the middle of the title bar.
	if tsr then
		titleW = math.min(0.42, titleW * 1.35)
	end
	local title = UITheme.label(top, { Name = "Title", Text = titleText, Color = def.TitleColor or UITheme.Colors.White, Size = UDim2.fromScale(titleW, 0.92), Position = UDim2.fromScale(titleW / 2, 0.5), XAlign = Enum.TextXAlignment.Left, ZIndex = 5, Stroke = 0.13, MaxText = 140 })
	if tsr then
		title.Size = UDim2.fromScale(titleW, 1.3)
		title.Position = UDim2.fromScale(titleW / 2 - 0.005, 0.56)
		title.Rotation = 0 -- Day 21 (owner: "You dont have to make everything slanted"): was -5; TSR-05's stands upright too
	end
	if not def.TitleColor then -- every window's title in the game title's own letters
		UITheme.gradText(title, "Title")
	end
	title:SetAttribute("SculptGlint", true)
	if tsr then
		UITheme.titleGlow(title, UITheme.GradText.Title[2])
	end
	local xk = if small then math.clamp(UITheme.TOUCH_PX / topPx, 0.82, 0.96) else 0.82 -- a full 46 px tap on a phone's 52 px bar
	local xs = topPx * xk / winW
	-- TSR-05: the X hangs 30 % over the panel's corner, into the gap before the side card or the free edge of the screen,
	-- never past it (a phone's full-width window leaves about 13 px)
	local xOver = if tsr then math.max(0, math.min(topPx * xk * 0.3, (if sideW > 0 then sideGap else (mt.W - totalW) / 2) - 3 - topPx * xk * 0.07)) else 0 -- 0.07: its turned corner
	local tabsArea = UITheme.frame(top, { Name = "TabsArea", Transparency = 1, Size = UDim2.fromScale(math.max(0.05, 1 - titleW - xs - 0.04), 0.72), Position = UDim2.fromScale(titleW + 0.015 + (1 - titleW - xs - 0.04) / 2, 0.5), ZIndex = 5 })
	local holder = UITheme.frame(top, { Name = "CloseHolder", Transparency = 1, ZIndex = 6, Size = UDim2.fromScale(xs, xk), Position = UDim2.fromScale(1 - xs / 2 + xOver / winW, 0.5) })
	local xTurn = if tsr then 8.4 else 0 -- Day 22: TSR's X is the one turned piece of the bar (Day 21 had stood it upright)
	holder.Rotation = xTurn
	local entry
	local closeBtn = UITheme.closeX(holder, {
		TSR = tsr, -- Day 24: TSR-05's X (coral on a red lip, deep red edge, no gloss)
		Size = UDim2.fromScale(1, 1),
		ZIndex = holder.ZIndex + 1,
		OnActivated = function()
			if current == entry then
				ScreenManager.Close()
			end
		end,
	})

	local raise = if tsr and not full then gap + topPx * 0.5 else 0 -- the body keeps its place; only the panel grows up
	local panelH = contentH + raise
	local panelY = (topPx + gap - raise + panelH / 2) / winH
	local panel = if full then UITheme.frame(window, { Name = "Panel", Transparency = 1, Size = UDim2.fromScale(mainX, panelH / winH), Position = UDim2.fromScale(mainX / 2, panelY), ZIndex = 2 })
		else UITheme.glass(window, { Name = "Panel", Size = UDim2.fromScale(mainX, panelH / winH), Position = UDim2.fromScale(mainX / 2, panelY), ZIndex = 2, Corner = 0.04, Alpha = UITheme.Look.Alpha, Tint = UITheme.Look.Panel, Lift = UITheme.Look.Lift, Sink = UITheme.Look.Sink }) -- Day 23: every window body is the look's
	local plate = nil
	local L = UITheme.Look
	local slab = L.Depth ~= nil and not full
	if slab then
		-- Day 25 (the slab look): every window is a solid slab; its outline's light line is a top bevel. 2026-12-22
		-- (owner: "the contrast in color makes it look cut off"): the same shape a few px lower in the edge's own
		-- colour makes the edge a little thicker at the bottom, as TSR-05's windows; it was a wall in a second colour
		UITheme.outline(panel, { Dark = L.Edge, LightAlpha = L.Light })
		local drop = math.max(2, L.Depth * mt.H) / winH
		plate = UITheme.frame(window, { Name = "PanelBack", Color = L.Edge, Size = panel.Size, Position = UDim2.fromScale(mainX / 2, panelY + drop), ZIndex = 1 })
		UITheme.corner(plate, 0.04)
		UITheme.outline(plate, { Dark = L.Edge, LightAlpha = 0 })
		plate:SetAttribute("Bleed", true) -- on a phone the window fills the safe area, so its side may pass the bottom edge (ui_probe skips it)
		panel:SetAttribute("SlabFace", true) -- tools/panel_look_shots.py checks the side lines up with it
		plate:SetAttribute("SlabLayer", "Depth")
		UITheme.shadow(plate, { Drop = 0.025, Alpha = 0.45, Edge = 0.08 })
	elseif tsr and not full then
		-- TSR-05 / TSR-01: a dark edge with a light line inside it, and a darker plate behind the box, turned a little, in
		-- place of a soft shadow. Day 23: colours from UITheme.Look; a see-through look (PlateAlpha 1) has no plate, whose
		-- turned edge would show through the panel, and takes the soft shadow instead.
		UITheme.outline(panel, { Dark = UITheme.Look.Edge, LightAlpha = UITheme.Look.Light })
		if UITheme.Look.PlateAlpha < 1 then
			plate = UITheme.frame(window, { Name = "PanelBack", Color = UITheme.Look.Plate, Transparency = UITheme.Look.PlateAlpha, Size = UDim2.fromScale(mainX * 1.012, panelH / winH * 1.03), Position = UDim2.fromScale(mainX / 2 - mainX * 0.004, panelY + 0.012), ZIndex = 1 })
			UITheme.corner(plate, 0.045)
			plate.Rotation = -1.4
			plate:SetAttribute("Bleed", true) -- a turned back plate: on a phone its corner may pass the safe area (ui_probe skips it)
		else
			UITheme.shadow(panel, { Drop = 0.012, Alpha = 0.3, Edge = 0.08 })
		end
	elseif not full then
		UITheme.shadow(panel, { Drop = 0.012, Alpha = 0.24, Edge = 0.08 }) -- Day 21 (owner: shadows overwhelming): was 0.025 / 0.55 / 0.12
	end
	panel.Active = true
	WindowScene.Mount(panel, name) -- the painted world of this window, moving behind its body
	local pad = if full then 0 else math.min(winW, contentH) * 0.035
	local body = UITheme.frame(panel, { Name = "Body", Transparency = 1, Size = UDim2.fromScale(1 - 2 * pad / winW, (contentH - 2 * pad) / panelH), Position = UDim2.fromScale(0.5, (raise + contentH / 2) / panelH), ZIndex = panel.ZIndex + 2 })

	local side = if sideW > 0 then UITheme.frame(window, { Name = "Side", Transparency = 1, Size = UDim2.fromScale(sideW / totalW, 1), Position = UDim2.fromScale((winW + sideGap + sideW / 2) / totalW, 0.5), ZIndex = 3 }) else nil
	entry = { Name = name, Dim = dim, Panel = panel, Window = window, Close = closeBtn, PrevSelected = GuiService.SelectedObject }
	current = entry

	local bodyW, bodyH = winW - 2 * pad, contentH - 2 * pad
	-- where the tabs area sits, measured from the body's top-left corner, in px (Kit.headTabs maps it into the body)
	local tabsX0 = (titleW + 0.015) * winW - pad
	local tabsW = math.max(0.05, 1 - titleW - xs - 0.04) * winW
	local tabsCY = -(gap + pad + topPx / 2)
	local api = {
		Gui = gui,
		Open = ScreenManager.Open,
		-- W / H: the body in px; PW / PH: the panel in px; HH: the top bar's height in px; TabsArea: the frame the
		-- screen's tabs go in, and Tabs = { X0, W, CY, H } the same area in body px (Kit.headTabs)
		Dims = { W = bodyW, H = bodyH, A = bodyW / math.max(bodyH, 1), Touch = mt.Touch, T = (if mt.Touch then 46 else 30) / math.max(bodyH, 1), PW = winW, PH = contentH, Phone = small, HH = topPx,
			TabsArea = tabsArea, Tabs = { X0 = tabsX0, W = tabsW, CY = tabsCY, H = topPx * 0.72 }, Full = full, SW = sideW, SH = winH },
		Side = side,
		Hole = function(frame)
			if current == entry then
				setHole(entry, frame)
			end
		end,
		IsCurrent = function()
			return current == entry
		end,
		Close = function()
			if current == entry then
				ScreenManager.Close()
			end
		end,
	}
	if type(def.Build) == "function" then
		local ok, res = pcall(def.Build, body, args, api)
		if ok then
			entry.Cleanup = if type(res) == "function" then res else nil
		else
			warn("[ScreenManager] Build failed for " .. name .. ": " .. tostring(res))
			body:ClearAllChildren()
			buildPlaceholder(body, PLACEHOLDERS[name] or def)
		end
	else
		buildPlaceholder(body, def)
	end

	setModalAttr(true)
	if small and GuiService.TouchControlsEnabled then
		GuiService.TouchControlsEnabled = false
		entry.TouchOff = true
		-- other systems turn the controls back on in the hub (leaving training, a run ending); not under a window
		entry.TouchWatch = GuiService:GetPropertyChangedSignal("TouchControlsEnabled"):Connect(function()
			if current == entry and GuiService.TouchControlsEnabled then
				GuiService.TouchControlsEnabled = false
			end
		end)
	end
	ContextActionService:BindActionAtPriority(SINK_ACTION, sinkSpace, false, Enum.ContextActionPriority.High.Value + 50, Enum.KeyCode.Space)
	if UserInputService.GamepadEnabled then
		GuiService.SelectedObject = closeBtn
	end
	if not (UITheme.Motion and UITheme.Motion.reduced) then
		local rest = window.Position
		window.Position = rest + RISE
		TweenService:Create(window, TweenInfo.new(0.34, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = rest }):Play()
		if plate and not slab then -- the TSR plate swings to its turn; a slab's side stays square under it
			plate.Rotation = -7
			TweenService:Create(plate, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Rotation = -1.4 }):Play()
		end
		task.delay(0.12, function()
			if current == entry then
				UITheme.sheen(panel, 1.1)
			end
		end)
	end
	-- Day 5: the window lands in beats: the panel, its pieces, then the X wobbles into place
	if not (UITheme.Motion and UITheme.Motion.reduced) then
		-- and the screen's own pieces settle one after another: each top-level piece of the body rises into place with a
		-- small overshoot. A piece the screen moves in the meantime is left alone.
		local i = 0
		for _, c in body:GetChildren() do
			if c:IsA("GuiObject") and c.Visible and not c:IsA("TextLabel") then
				local base = c.Position
				local low = base + UDim2.fromScale(0, 0.05)
				c.Position = low
				task.delay(0.04 + i * 0.03, function()
					if c.Parent and c.Position == low then
						TweenService:Create(c, TweenInfo.new(0.24, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = base }):Play()
					end
				end)
				i += 1
			end
		end
		if UITheme.wiggle then
			task.delay(0.16, function()
				if current == entry and holder.Parent then
					UITheme.wiggle(holder, { deg = 9, base = xTurn })
				end
			end)
		end
	end
	sfx("UIOpen")
	ScreenManager.Opened:Fire(name, args)
	return true
end

-- Creates ScreenGui "Screens" once (idempotent). ctx = ClientBootstrap ctx (sounds); optional.
function ScreenManager.Mount(playerGui, ctx)
	ctxRef = ctx or ctxRef
	if gui and gui.Parent then
		return gui
	end
	gui = UITheme.screenGui(playerGui, "Screens", 40)
	backdrop = UITheme.screenGui(playerGui, "ScreensBackdrop", 39)
	backdrop.IgnoreGuiInset = true
	backdrop.ScreenInsets = Enum.ScreenInsets.None
	backdrop.Enabled = false
	backdrop:ClearAllChildren()
	local shade = UITheme.frame(backdrop, { Name = "Backdrop", Color = DIM_COLOR, Transparency = 1, ZIndex = 1 })
	vignette(shade)
	setModalAttr(false)
	UserInputService.InputBegan:Connect(function(input)
		-- Escape that only leaves the chat box must not also close the screen
		if current and not UserInputService:GetFocusedTextBox() and (input.KeyCode == Enum.KeyCode.Escape or input.KeyCode == Enum.KeyCode.ButtonB) then
			ScreenManager.Close()
		end
	end)
	return gui
end

return ScreenManager
