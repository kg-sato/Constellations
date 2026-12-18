--!strict
-- RescueUI (Day 20, owner: "Fly & Save Pets"): the landing's choice bar and the summary's call-back offer, on ScreenGui
-- "RescueUI" (DisplayOrder 52, over RevealUI). Scale-only, as UIValidate wants it.
--   Show(o)          o = { MaxPicks, SaveAll, Tutorial, Deadline (os.clock time), OnSave(), OnSaveAll() }: a liquid-glass
--                    bar along the bottom: a draining countdown ring, "SAVE n OF 3", the picks, SAVE and the gold
--                    "SAVE ALL 3 / R$ 19" (while the landing saves fewer than 3 and the server offers it)
--   SetPicked(n)     n picked: SAVE wakes up (and pulses) from 1
--   Hide()
--   ShowCallBack(seconds, onClick) / HideCallBack(): "CALL THEM BACK" over the summary, with a shrinking timer
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any

local M = {}

local RGB = Color3.fromRGB
local PRICE = "R$ 19" -- ShopConfig SaveAllThree.PriceRobux
local gui: ScreenGui? = nil
local bar: any = nil
local back: any = nil
local stepConn: RBXScriptConnection? = nil
local backConn: RBXScriptConnection? = nil

local function tween(inst: Instance, seconds: number, props: { [string]: any }, style: Enum.EasingStyle?)
	TweenService:Create(inst, TweenInfo.new(seconds, style or Enum.EasingStyle.Quad, Enum.EasingDirection.Out), props):Play()
end

local function screen(): ScreenGui
	if gui and gui.Parent then
		return gui
	end
	local g = UITheme.screenGui(Players.LocalPlayer:WaitForChild("PlayerGui"), "RescueUI", 52)
	gui = g
	return g
end

local function phone(): boolean
	return UserInputService.TouchEnabled and not UserInputService.MouseEnabled
end

-- a draining disc: the fill drops from the top as p goes 1 -> 0 (TSR's boost gauge, as the HUD pill draws it)
local function gauge(parent: Instance, pos: UDim2, size: UDim2): (Frame, (number, Color3) -> ())
	local disc = UITheme.frame(parent, { Name = "Timer", Color = RGB(14, 16, 26), Transparency = 0.25, Size = size, Position = pos, ZIndex = 4 })
	disc.AnchorPoint = Vector2.new(0, 0.5)
	disc:SetAttribute("AnchorReason", "left edge of the bar")
	UITheme.aspect(disc, 1)
	UITheme.corner(disc, 0.5)
	local fill = UITheme.frame(disc, { Name = "Fill", Color = Color3.new(1, 1, 1), Transparency = 0, Size = UDim2.fromScale(0.84, 0.84), ZIndex = 5 })
	UITheme.corner(fill, 0.5)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Parent = fill
	local ring = Instance.new("UIStroke")
	ring.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	ring.Thickness = 2
	ring.Color = Color3.new(1, 1, 1)
	ring.Transparency = 0.35
	ring.Parent = disc
	return disc, function(p: number, c: Color3)
		local cut = math.clamp(1 - p, 0.002, 0.996)
		g.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, RGB(60, 64, 78)), ColorSequenceKeypoint.new(cut, RGB(60, 64, 78)),
			ColorSequenceKeypoint.new(cut + 0.003, c:Lerp(Color3.new(1, 1, 1), 0.35)), ColorSequenceKeypoint.new(1, c),
		})
	end
end

function M.Show(o: any)
	M.Hide(true)
	local g = screen()
	local maxPicks = math.clamp(math.floor(tonumber(o.MaxPicks) or 1), 1, 3)
	local touch = phone()
	local holder = UITheme.frame(g, { Name = "Bar", Transparency = 1, Size = UDim2.fromScale(if touch then 0.8 else 0.62, if touch then 0.24 else 0.16), ZIndex = 2 })
	holder.AnchorPoint = Vector2.new(0.5, 1)
	holder:SetAttribute("AnchorReason", "bottom centre, clear of the corner controls")
	holder.Position = UDim2.fromScale(0.5, 1.3)
	UITheme.aspect(holder, 5.2)
	local glass = UITheme.glass(holder, { Size = UDim2.fromScale(1, 1), Alpha = 0.2, Tint = RGB(22, 26, 44), ZIndex = 2 })
	glass.Position = UDim2.fromScale(0.5, 0.5)

	local disc, setGauge = gauge(holder, UDim2.fromScale(0.022, 0.5), UDim2.fromScale(0.16, 0.8))
	local secs = UITheme.label(disc, { Name = "Seconds", Text = "", Size = UDim2.fromScale(0.62, 0.5), ZIndex = 7, Stroke = 0.14 })

	local title = UITheme.label(holder, { Name = "Title", Text = string.format("SAVE %d OF 3", maxPicks), Size = UDim2.fromScale(0.34, 0.42),
		Position = UDim2.fromScale(0.19, 0.1), Anchor = Vector2.new(0, 0), AnchorReason = "text from the timer", XAlign = Enum.TextXAlignment.Left, ZIndex = 4, Stroke = 0.12 })
	local hintText = if o.Tutorial then "Tap one to save it!" elseif touch then "Tap a cage to peek and pick" else "Hover to peek, click to pick"
	local hint = UITheme.label(holder, { Name = "Hint", Text = hintText, Size = UDim2.fromScale(0.34, 0.26), Position = UDim2.fromScale(0.19, 0.56),
		Anchor = Vector2.new(0, 0), AnchorReason = "text from the timer", XAlign = Enum.TextXAlignment.Left, ZIndex = 4, Stroke = 0.06,
		Color = if o.Tutorial then RGB(255, 225, 120) else RGB(205, 214, 235) })
	local save = UITheme.candyButton(holder, { Name = "Save", Kind = "Lime", Text = "SAVE", Size = UDim2.fromScale(0.19, 0.68),
		Position = UDim2.fromScale(0.976, 0.5), Anchor = Vector2.new(1, 0.5), AnchorReason = "right edge of the bar", ZIndex = 5,
		OnActivated = function()
			if o.OnSave then
				o.OnSave()
			end
		end })
	UITheme.setDisabled(save, true)
	local saveAll: any = nil
	if o.SaveAll and not o.Tutorial and maxPicks < 3 then
		saveAll = UITheme.candyButton(holder, { Name = "SaveAll", Kind = "Gold", Text = "SAVE ALL 3\n" .. PRICE, Size = UDim2.fromScale(0.21, 0.68),
			Position = UDim2.fromScale(0.772, 0.5), Anchor = Vector2.new(1, 0.5), AnchorReason = "beside SAVE", ZIndex = 5,
			OnActivated = function()
				if o.OnSaveAll then
					o.OnSaveAll()
				end
			end })
		UITheme.shine(saveAll, {})
	end
	bar = { holder = holder, save = save, saveAll = saveAll, picked = 0, max = maxPicks, title = title, hint = hint }
	tween(holder, 0.5, { Position = UDim2.fromScale(0.5, 0.965) }, Enum.EasingStyle.Back)
	task.delay(0.25, function()
		if bar and bar.holder == holder then
			UITheme.sheen(glass, 1)
		end
	end)

	local deadline = tonumber(o.Deadline) or (os.clock() + 20)
	local total = math.max(1, deadline - os.clock())
	local lastSec = -1
	local clock = 0
	stepConn = RunService.RenderStepped:Connect(function(dt: number)
		clock += dt
		local left = math.max(0, deadline - os.clock())
		local p = left / total
		local c = if left > total * 0.5 then RGB(110, 230, 90) elseif left > 5 then RGB(250, 200, 60) else RGB(240, 70, 90)
		setGauge(p, c)
		local s = math.ceil(left)
		if s ~= lastSec then
			lastSec = s
			secs.Text = tostring(s)
			if s <= 5 and s > 0 then
				UITheme.pop(disc, 1.15, 0.18)
			end
		end
		if o.Tutorial then -- the tutorial's hint bobs
			hint.Rotation = 2 * math.sin(clock * 5)
		end
	end)
end

function M.SetPicked(n: number)
	local b = bar
	if not b then
		return
	end
	local was = b.picked
	b.picked = n
	-- the title counts the picks: "SAVE 1 OF 3" until then, "1 OF 2 PICKED" in gold after
	b.title.Text = if n == 0 then string.format("SAVE %d OF 3", b.max) else string.format("%d OF %d PICKED", n, b.max)
	b.title.TextColor3 = if n == 0 then Color3.new(1, 1, 1) else RGB(255, 210, 95)
	if n ~= was then
		UITheme.pop(b.title, 1.12, 0.2)
	end
	UITheme.setDisabled(b.save, n == 0)
	if n > 0 and was == 0 then
		UITheme.pop(b.save, 1.12, 0.25)
	end
end

function M.Hide(now: boolean?)
	if stepConn then
		stepConn:Disconnect()
		stepConn = nil
	end
	local b = bar
	bar = nil
	if not b then
		return
	end
	if now then
		b.holder:Destroy()
		return
	end
	tween(b.holder, 0.3, { Position = UDim2.fromScale(0.5, 1.3) })
	task.delay(0.35, function()
		b.holder:Destroy()
	end)
end

function M.ShowCallBack(seconds: number, onClick: () -> ())
	M.HideCallBack(true)
	local g = screen()
	local touch = phone()
	-- on the right, level with the pets: the reveal keeps the top centre (the odds) and the bottom (the card)
	local btn = UITheme.candyButton(g, { Name = "CallBack", Kind = "Gold", Text = "CALL THEM BACK!\nSave all 3 · " .. PRICE,
		Size = UDim2.fromScale(if touch then 0.3 else 0.22, if touch then 0.17 else 0.13), Position = UDim2.fromScale(1.3, 0.42),
		Anchor = Vector2.new(1, 0.5), AnchorReason = "right edge, clear of the odds and the card", ZIndex = 5, OnActivated = onClick })
	UITheme.aspect(btn, 2.8)
	UITheme.shine(btn, {})
	local timer = UITheme.frame(btn, { Name = "Left", Color = Color3.new(1, 1, 1), Transparency = 0.15, Size = UDim2.fromScale(0.9, 0.05),
		Position = UDim2.fromScale(0.5, 0.88), ZIndex = 8 })
	UITheme.corner(timer, 0.5)
	back = btn
	tween(btn, 0.45, { Position = UDim2.fromScale(0.975, 0.42) }, Enum.EasingStyle.Back)
	tween(timer, seconds, { Size = UDim2.fromScale(0, 0.05) }, Enum.EasingStyle.Linear)
	local clock = 0
	backConn = RunService.RenderStepped:Connect(function(dt: number)
		clock += dt
		if clock >= seconds then
			M.HideCallBack()
		end
	end)
end

function M.HideCallBack(now: boolean?)
	if backConn then
		backConn:Disconnect()
		backConn = nil
	end
	local b = back
	back = nil
	if not b then
		return
	end
	if now then
		b:Destroy()
		return
	end
	tween(b, 0.3, { Position = UDim2.fromScale(1.3, 0.42) })
	task.delay(0.35, function()
		b:Destroy()
	end)
end

return M
