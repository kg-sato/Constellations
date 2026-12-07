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

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local Signal = require(Shared:WaitForChild("Signal"))

local ScreenManager = {}
ScreenManager.Opened = Signal.new() -- (name, args)
ScreenManager.Closed = Signal.new() -- (name)

local CENTER = Vector2.new(0.5, 0.5)
local PANEL_ASPECT = 1.55 -- width / height of every modal panel
local HEADER_H = 0.15 -- header strip, fraction of the panel height
local SINK_ACTION = "S5_ModalSinkSpace"

-- Wave 1 placeholders (Wave 2 registers the real screens under the same names)
local PLACEHOLDERS = {
	Shop = { Title = "SHOP", Header = "HeaderMagenta", Icon = "icon_shop", Text = "Passes, potions and bundles land here soon." },
	Wings = { Title = "WING SHOP", Header = "HeaderMagenta", Icon = "icon_wings", Text = "Buy and equip all six wing tiers here." },
	Index = { Title = "PET INDEX", Header = "HeaderCyan", Icon = "icon_index", Text = "Find every pet of a section to claim its reward." },
	Pets = { Title = "PETS", Header = "HeaderCyan", Icon = "icon_pets", Text = "Equip, merge and place your pets here." },
	Daily = { Title = "DAILY REWARD", Header = "HeaderBlue", Icon = "icon_daily", Text = "Claim a gift every day to grow your streak." },
	Odds = { Title = "DROP ODDS", Header = "HeaderBlue", Icon = "icon_luck", Text = "Live drop chances, pity and your last 50 rolls." },
	Egg = { Title = "STARDUST EGG", Header = "HeaderMagenta", Icon = "icon_egg", Text = "Hatch pets from the sections you have reached." },
}

local defs = {}
local gui = nil
local ctxRef = nil
local current = nil -- { Name, Dim, Panel, Close, Cleanup, PrevSelected }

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
	local dim, panel = cur.Dim, cur.Panel
	if instant or (UITheme.Motion and UITheme.Motion.reduced) then
		dim:Destroy()
	else
		dim.Active = false
		local base = panel.Size
		TweenService:Create(panel, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Size = UDim2.fromScale(base.X.Scale * 0.86, base.Y.Scale * 0.86) }):Play()
		TweenService:Create(dim, TweenInfo.new(0.12), { BackgroundTransparency = 1 }):Play()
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
	dim.BackgroundColor3 = UITheme.Colors.Black
	dim.BackgroundTransparency = 0.45
	dim.BorderSizePixel = 0
	dim.Active = true
	dim.ZIndex = 1
	dim.Parent = gui

	local panel = UITheme.panel(dim, { Name = "Panel", Size = if small then UDim2.fromScale(0.95, 0.9) else UDim2.fromScale(0.72, 0.74), ZIndex = 2, Stroke = 0.008 })
	UITheme.aspect(panel, PANEL_ASPECT)
	panel.SelectionGroup = true
	panel.Active = true

	local header = UITheme.header(panel, def.Title or string.upper(name), def.Header or "HeaderCyan", HEADER_H)
	local title = header:FindFirstChild("Title")
	if title then -- REF-184: title sits left in the header, the X on the right
		title.TextXAlignment = Enum.TextXAlignment.Left
		title.Size = UDim2.fromScale(0.66, 0.74)
		title.Position = UDim2.fromScale(0.04 + 0.33, 0.5)
	end

	-- red X: size in panel-height units, >= 48 px on phones
	local panelHpx = if small then math.min(mt.H * 0.9, mt.W * 0.95 / PANEL_ASPECT) else math.min(mt.H * 0.74, mt.W * 0.72 / PANEL_ASPECT)
	local s = if mt.Touch then math.max(0.115, 48 / math.max(panelHpx, 1)) else 0.1
	local holder = UITheme.frame(panel, { Name = "CloseHolder", Transparency = 1, ZIndex = panel.ZIndex + 8, Size = UDim2.fromScale(s / PANEL_ASPECT, s), Position = UDim2.fromScale((PANEL_ASPECT - 0.02 - s / 2) / PANEL_ASPECT, HEADER_H / 2) })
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
