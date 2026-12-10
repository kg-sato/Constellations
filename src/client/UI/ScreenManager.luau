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
local HEADER_H = 0.12 -- header band, fraction of the panel height
local BLUR_SIZE = 10 -- REF-185: subtle world blur behind an open modal
local DIM_COLOR = Color3.fromRGB(4, 8, 20)
local SINK_ACTION = "S5_ModalSinkSpace"

-- Wave 1 placeholders (Wave 2 registers the real screens under the same names)
local PLACEHOLDERS = {
	Shop = { Title = "SHOP", Header = "HeaderMagenta", Icon = "icon_shop", Text = "Passes, potions and bundles land here soon." },
	Wings = { Title = "WING SHOP", Header = "HeaderMagenta", Icon = "icon_wings", Text = "Buy and equip all six wing tiers here." },
	Index = { Title = "PET INDEX", Header = "HeaderCyan", Icon = "icon_index", Text = "Find every pet of a section to claim its reward." },
	Pets = { Title = "PETS", Header = "HeaderCyan", Icon = "icon_pets", Text = "Equip, merge and place your pets here." },
	Daily = { Title = "DAILY REWARD", Header = "HeaderBlue", Icon = "icon_daily", Text = "Claim a gift every day to grow your streak." },
	Odds = { Title = "DROP ODDS", Header = "HeaderBlue", Icon = "icon_luck", Text = "Live drop chances, pity and your last 50 rolls." },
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
			shade.BackgroundTransparency = if on then 0.5 else 1
		end
	else
		local ti = TweenInfo.new(if on then 0.2 else 0.12)
		TweenService:Create(b, ti, { Size = goal }):Play()
		if shade then
			TweenService:Create(shade, ti, { BackgroundTransparency = if on then 0.5 else 1 }):Play()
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
		g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(0.22, 1), NumberSequenceKeypoint.new(0.78, 1), NumberSequenceKeypoint.new(1, 0.25) })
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

	local panelSize = if small then UDim2.fromScale(0.95, 0.9) else UDim2.fromScale(0.72, 0.74)
	-- Day 5: a darker slab behind the panel, turned a little and dropped, so the modal reads as a tilted stack with
	-- depth (the panel itself stays straight: a rotated frame cannot clip its scrolling lists)
	local back = UITheme.frame(dim, { Name = "Backing", Color = Color3.fromRGB(7, 11, 28), Transparency = 0.1, Size = panelSize, Position = UDim2.fromScale(0.497, 0.512), ZIndex = 1 })
	UITheme.aspect(back, PANEL_ASPECT)
	UITheme.corner(back, 0.045)
	back.Rotation = -1.6
	UITheme.shadow(back, { Drop = 0.03, Alpha = 0.6, Edge = 0.16 }) -- Day 6: a soft shadow under the stack
	local panel = UITheme.panel(dim, { Name = "Panel", Size = panelSize, ZIndex = 2, Stroke = 0.008 })
	UITheme.aspect(panel, PANEL_ASPECT)
	panel.SelectionGroup = true
	panel.Active = true

	-- REF-185 floating header: a bold white title riding the panel's top edge at the left (inside the band on short
	-- phones, where the edge sits near the screen top), and a tilted glossy red X on the top-right corner.
	local edgeY = if small then HEADER_H / 2 else 0.01
	local title = UITheme.label(panel, { Name = "Title", Text = def.Title or string.upper(name), XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.62, if small then 0.115 else 0.15), Position = UDim2.fromScale(0.035 + 0.31, edgeY), ZIndex = panel.ZIndex + 9, Stroke = 0.1 })
	UITheme.gradient(title, { UITheme.Colors.White, Color3.fromRGB(140, 228, 255) }, 90)
	local ts = title:FindFirstChildOfClass("UIStroke")
	if ts then
		ts.Color = Color3.fromRGB(10, 16, 40)
	end
	UITheme.shadowText(title, { Offset = 0.1, Alpha = 0.2 }) -- Day 5: sticker drop shadow

	-- red X: size in panel-height units, >= 48 px on phones
	local panelHpx = if small then math.min(mt.H * 0.9, mt.W * 0.95 / PANEL_ASPECT) else math.min(mt.H * 0.74, mt.W * 0.72 / PANEL_ASPECT)
	local s = if mt.Touch then math.max(0.115, 48 / math.max(panelHpx, 1)) else 0.12
	local xY = if small then HEADER_H / 2 else 0.02
	local holder = UITheme.frame(panel, { Name = "CloseHolder", Transparency = 1, ZIndex = panel.ZIndex + 8, Size = UDim2.fromScale(s / PANEL_ASPECT, s), Position = UDim2.fromScale((PANEL_ASPECT - 0.015 - s / 2) / PANEL_ASPECT, xY) })
	holder.Rotation = 7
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

	local body = UITheme.frame(panel, { Name = "Body", Transparency = 1, Size = UDim2.fromScale(0.94, 1 - HEADER_H - 0.06), Position = UDim2.fromScale(0.5, HEADER_H + (1 - HEADER_H) / 2), ZIndex = panel.ZIndex + 2 })

	entry = { Name = name, Dim = dim, Panel = panel, Close = closeBtn, PrevSelected = GuiService.SelectedObject }
	current = entry

	-- body size in px (panel minus header and margins) so screens can keep touch targets >= 46 px
	local bodyH = panelHpx * (1 - HEADER_H - 0.06)
	local bodyW = panelHpx * PANEL_ASPECT * 0.94
	local api = {
		Gui = gui,
		Open = ScreenManager.Open,
		Dims = { W = bodyW, H = bodyH, A = bodyW / math.max(bodyH, 1), Touch = mt.Touch, T = (if mt.Touch then 46 else 30) / math.max(bodyH, 1) },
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
	ContextActionService:BindActionAtPriority(SINK_ACTION, sinkSpace, false, Enum.ContextActionPriority.High.Value + 50, Enum.KeyCode.Space)
	if UserInputService.GamepadEnabled then
		GuiService.SelectedObject = closeBtn
	end
	if UITheme.popIn then
		UITheme.popIn(panel)
	end
	-- Day 5: the stack lands in three beats: the slab swings in behind the panel, then the X wobbles into place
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
		back.Rotation = -6
		TweenService:Create(back, TweenInfo.new(0.34, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Rotation = -1.6 }):Play()
		if UITheme.wiggle then
			task.delay(0.16, function()
				if current == entry and holder.Parent then
					UITheme.wiggle(holder, { deg = 9, base = 7 })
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
