--!nocheck
-- ScreenManager (S5, Wave 1): one modal at a time on ScreenGui "Screens" (DisplayOrder 40). A modal = "Dim" (Active
-- frame, eats clicks) > stud "Panel" with a striped header and a touch-sized red X. Opens with UIMotion popIn; closes
-- with X, Escape or ButtonB. While a modal is open the LocalPlayer attribute UIModalOpen is true (FlightClient and
-- LaunchUI ignore launch input) and keyboard Space is sunk. Wave 1 screens are styled "Coming soon" placeholders; a
-- later wave replaces one with ScreenManager.Register(name, { Title, Header, Build = function(body, args, api) end }).
-- ScreenManager.IsOpen(): boolean is true while any modal is open (FlightClient hides the aim prompt behind it).
-- Wave 2: Build gets api = { Gui, Close, Open, IsCurrent, Dims = { W, H (body px), A (W / H), Touch, T (smallest
-- touch target as a fraction of the body height) } }. Opening the open screen again with args rebuilds it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local TweenService = game:GetService("TweenService")
local Lighting = game:GetService("Lighting")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local Signal = require(Shared:WaitForChild("Signal"))

local ScreenManager = {}
ScreenManager.Opened = Signal.new() -- (name, args)
ScreenManager.Closed = Signal.new() -- (name)

local CENTER = Vector2.new(0.5, 0.5)
local PANEL_ASPECT = 1.55 -- width / height of every modal panel
-- Day 16 (owner: make the UI fit phones): a landscape phone is only ~335 px tall under the top bar, so a 1.55 window
-- left a quarter of the screen empty on each side and squeezed the rows. Phones get the whole safe area instead, up to
-- this aspect, with the HUD and the thumbstick put away while the window is open (as Pet Simulator-style menus do).
local PHONE_ASPECT_MAX = 2.2
local HEADER_H = 0.12 -- header band, fraction of the panel height
local BLUR_SIZE = 10 -- REF-185: subtle world blur behind an open modal
local DIM_COLOR = Color3.fromRGB(0, 0, 0)
local STUD_COLOR = Color3.fromHex("#2F3040") -- def.Stud windows (Shop, Index, Daily, Settings)
local SINK_ACTION = "S5_ModalSinkSpace"

-- Wave 1 placeholders (Wave 2 registers the real screens under the same names)
local PLACEHOLDERS = {
	Shop = { Title = "SHOP", Header = "HeaderGold", Icon = "icon_shop", Text = "Passes, potions and bundles land here soon." },
	Wings = { Title = "WING SHOP", Header = "HeaderMagenta", Icon = "icon_wings", Text = "Buy and equip all six wing tiers here." },
	Index = { Title = "PET INDEX", Header = "HeaderCyan", Icon = "icon_index", Text = "Find every pet of a section to claim its reward." },
	Pets = { Title = "PETS", Header = "HeaderMagenta", Icon = "icon_pets", Text = "Equip, merge and place your pets here." },
	Daily = { Title = "DAILY REWARD", Header = "HeaderBlue", Icon = "icon_daily", Text = "Claim a gift every day to grow your streak." },
	Odds = { Title = "DROP ODDS", Header = "HeaderPurple", Icon = "icon_luck", Text = "Live drop chances, pity and your last 50 rolls." },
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
	local goal = if on then BLUR_SIZE else 0
	local shade = backdrop and backdrop:FindFirstChild("Backdrop")
	if backdrop and on then
		backdrop.Enabled = true
	end
	if UITheme.Motion and UITheme.Motion.reduced then
		b.Size = goal
		if shade then
			shade.BackgroundTransparency = if on then 0.62 else 1
		end
	else
		local ti = TweenInfo.new(if on then 0.2 else 0.12)
		TweenService:Create(b, ti, { Size = goal }):Play()
		if shade then
			TweenService:Create(shade, ti, { BackgroundTransparency = if on then 0.62 else 1 }):Play()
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

-- def: { Title: string, Header: string? (UITheme.Gradients key), Stud: boolean? (studded slab), Icon: string?, Text: string?,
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
	if not current then
		setBlur(false)
	end
	local dim, panel = cur.Dim, cur.Panel
	if instant or (UITheme.Motion and UITheme.Motion.reduced) then
		dim:Destroy()
	else
		dim.Active = false
		local backing = dim:FindFirstChild("Backing")
		if backing then
			backing.Visible = false
		end
		local base = panel.Size
		TweenService:Create(panel, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Size = UDim2.fromScale(base.X.Scale * 0.86, base.Y.Scale * 0.86) }):Play()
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

	local aspect = if small then math.clamp(mt.W * 0.96 / (mt.H * 0.95), PANEL_ASPECT, PHONE_ASPECT_MAX) else PANEL_ASPECT
	local panelSize = if small then UDim2.fromScale(0.96, 0.95) else UDim2.fromScale(0.72, 0.74)
	local panelHpx = if small then math.min(mt.H * 0.95, mt.W * 0.96 / aspect) else math.min(mt.H * 0.74, mt.W * 0.72 / aspect)
	-- a short phone gets a 52 px header, so a 48 px X fits inside it
	local hh = if mt.Touch then math.max(HEADER_H, 52 / math.max(panelHpx, 1)) else HEADER_H
	-- a black slab under the panel reads as its thick lower edge
	local back = UITheme.frame(dim, { Name = "Backing", Color = UITheme.Colors.Black, Size = panelSize, Position = UDim2.fromScale(0.5, 0.512), ZIndex = 1 })
	UITheme.aspect(back, aspect)
	UITheme.corner(back, UITheme.PANEL_CORNER)
	UITheme.shadow(back, { Drop = 0.03, Alpha = 0.6, Edge = 0.16 }) -- Day 6: a soft shadow under the stack
	local panel = UITheme.panel(dim, { Name = "Panel", Size = panelSize, ZIndex = 2, Stud = def.Stud, Color = if def.Stud then STUD_COLOR else nil })
	-- Day 13: the window's rows, wells, tabs and bar tracks take this hue (UITheme.accentOf / ScreenKit Kit.card)
	panel:SetAttribute("UIAccent", UITheme.accent(def.Header or "HeaderBlue"))
	UITheme.aspect(panel, aspect)
	panel.SelectionGroup = true
	panel.Active = true
	UITheme.header(panel, def.Title or string.upper(name), def.Header or "HeaderBlue", hh)

	-- red X inside the header, at its right end; >= 48 px on phones
	local xs = if mt.Touch then math.max(0.78 * hh, 48 / math.max(panelHpx, 1)) else 0.78 * hh
	local holder = UITheme.frame(panel, { Name = "CloseHolder", Transparency = 1, ZIndex = panel.ZIndex + 8, Size = UDim2.fromScale(xs / aspect, xs), Position = UDim2.fromScale(1 - (xs / 2 + 0.11 * hh) / aspect, hh / 2) })
	local entry
	local closeBtn = UITheme.closeX(holder, {
		Size = UDim2.fromScale(1, 1),
		ZIndex = holder.ZIndex + 1,
		OnActivated = function()
			if current == entry then
				ScreenManager.Close()
			end
		end,
	})

	local body = UITheme.frame(panel, { Name = "Body", Transparency = 1, Size = UDim2.fromScale(0.94, 1 - hh - 0.06), Position = UDim2.fromScale(0.5, hh + (1 - hh) / 2), ZIndex = panel.ZIndex + 2 })

	entry = { Name = name, Dim = dim, Panel = panel, Close = closeBtn, PrevSelected = GuiService.SelectedObject }
	current = entry

	-- body size in px (panel minus header and margins) so screens can keep touch targets >= 46 px
	local bodyH = panelHpx * (1 - hh - 0.06)
	local bodyW = panelHpx * aspect * 0.94
	local api = {
		Gui = gui,
		Open = ScreenManager.Open,
		-- PW / PH: the whole window in px; Phone: the wide phone window (side controls go inside it, not beside it)
		Dims = { W = bodyW, H = bodyH, A = bodyW / math.max(bodyH, 1), Touch = mt.Touch, T = (if mt.Touch then 46 else 30) / math.max(bodyH, 1), PW = panelHpx * aspect, PH = panelHpx, Phone = small },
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
	if UITheme.popIn then
		UITheme.popIn(panel)
	end
	-- Day 5: the window lands in beats: the panel, its pieces, then the X wobbles into place
	if not (UITheme.Motion and UITheme.Motion.reduced) then
		-- and the screen's own pieces settle one after another: each top-level piece of the body grows from 88 % with a
		-- small overshoot. A piece the screen re-sizes in the meantime is left alone.
		local i = 0
		for _, c in body:GetChildren() do
			if c:IsA("GuiObject") and c.Visible and not c:IsA("TextLabel") then
				local base = c.Size
				local small = UDim2.new(base.X.Scale * 0.88, base.X.Offset, base.Y.Scale * 0.88, base.Y.Offset)
				c.Size = small
				task.delay(0.04 + i * 0.03, function()
					if c.Parent and c.Size == small then
						TweenService:Create(c, TweenInfo.new(0.24, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = base }):Play()
					end
				end)
				i += 1
			end
		end
		if UITheme.wiggle then
			task.delay(0.16, function()
				if current == entry and holder.Parent then
					UITheme.wiggle(holder, { deg = 9, base = 0 })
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
