--!strict
-- RescueUI (Day 20, owner: "Fly & Save Pets"): the landing's choice bar and the summary's call-back offer, on ScreenGui
-- "RescueUI" (DisplayOrder 52, over RevealUI). Scale-only, as UIValidate wants it.
--   Show(o)          o = { MaxPicks, SaveAll, Tutorial, Deadline (os.clock time), OnSave(), OnSaveAll() }: a liquid-glass
--                    bar along the bottom: a draining countdown ring, "SAVE n OF 3", the picks, SAVE and the gold
--                    "SAVE ALL 3 / R$ 19" (while the landing saves fewer than 3 and the server offers it)
--                    Day 21 (owner: "The save 1 of 3 UI doesnt look good ... a unique, clean UI"): no glass box. A slim dark
--                    capsule (UITheme.outline: dark edge outside, light line inside, no shadow) holds "SAVE n OF 3" on the
--                    left and the seconds on the right over a thin fuse that burns in from both ends, green to red; under
--                    it the two keys: lime SAVE (it says "TAP A CAGE" until a pick) and gold "SAVE ALL 3 · R$ 19".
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
	-- Day 22: an open menu (Shop, Pets...) covers the choice bar instead of the bar drawing over it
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

function M.Show(o: any)
	M.Hide(true)
	local g = screen()
	local maxPicks = math.clamp(math.floor(tonumber(o.MaxPicks) or 1), 1, 3)
	local touch = phone()
	-- Day 21: a box at most this share of the screen, 3.4 wide to 1 high: on a 20:9 phone about 0.41 of the width
	-- (clear of both thumb corners) and 44 px keys; on a PC about 0.27 of the width
	local holder = UITheme.frame(g, { Name = "Bar", Transparency = 1, Size = UDim2.fromScale(if touch then 0.6 else 0.36, if touch then 0.26 else 0.14), ZIndex = 2 })
	holder.AnchorPoint = Vector2.new(0.5, 1)
	holder:SetAttribute("AnchorReason", "bottom centre, clear of the corner controls")
	holder.Position = UDim2.fromScale(0.5, 1.3)
	UITheme.aspect(holder, 3.4)

	-- Day 21: the capsule: title left, seconds right, the fuse along its foot
	local plate = UITheme.frame(holder, { Name = "Plate", Transparency = 0.12, Size = UDim2.fromScale(0.94, 0.44), Position = UDim2.fromScale(0.5, 0.22), ZIndex = 2 })
	UITheme.gradient(plate, { UITheme.Colors.NavyTop, UITheme.Colors.Navy }, 90)
	UITheme.corner(plate, 0.5)
	UITheme.outline(plate, { LightAlpha = 0.28 })
	local title = UITheme.label(plate, { Name = "Title", Text = string.format("SAVE %d OF 3", maxPicks), Size = UDim2.fromScale(0.62, 0.58),
		Position = UDim2.fromScale(0.07, 0.42), Anchor = Vector2.new(0, 0.5), AnchorReason = "left end of the capsule", XAlign = Enum.TextXAlignment.Left,
		ZIndex = 4, Stroke = 0.12 })
	UITheme.gradText(title, "White")
	local secs = UITheme.label(plate, { Name = "Seconds", Text = "", Size = UDim2.fromScale(0.22, 0.5), Position = UDim2.fromScale(0.93, 0.42),
		Anchor = Vector2.new(1, 0.5), AnchorReason = "right end of the capsule", XAlign = Enum.TextXAlignment.Right, ZIndex = 4, Stroke = 0.1,
		Color = RGB(205, 214, 235) })
	local fuse = UITheme.frame(plate, { Name = "Fuse", Color = Color3.new(1, 1, 1), Transparency = 0.84, Size = UDim2.fromScale(0.86, 0.07),
		Position = UDim2.fromScale(0.5, 0.85), ZIndex = 3 })
	UITheme.corner(fuse, 0.5)
	local burn = UITheme.frame(fuse, { Name = "Burn", Color = RGB(110, 230, 90), Transparency = 0, Size = UDim2.fromScale(1, 1), ZIndex = 4 })
	UITheme.corner(burn, 0.5)

	-- the keys: SAVE says what to do until there is a pick; SAVE ALL 3 beside it while the server offers it
	local withAll = o.SaveAll and not o.Tutorial and maxPicks < 3
	local idle = if o.Tutorial then "TAP ONE!" elseif touch then "TAP A CAGE" else "PICK A CAGE"
	local save = UITheme.candyButton(holder, { Name = "Save", Kind = "Lime", Text = idle, Size = UDim2.fromScale(if withAll then 0.4 else 0.6, 0.44),
		Position = UDim2.fromScale(if withAll then 0.23 else 0.5, 0.77), ZIndex = 5,
		OnActivated = function()
			if o.OnSave then
				o.OnSave()
			end
		end })
	UITheme.setDisabled(save, true)
	local saveAll: any = nil
	if withAll then
		saveAll = UITheme.candyButton(holder, { Name = "SaveAll", Kind = "Gold", Text = "SAVE ALL 3 · " .. PRICE, Size = UDim2.fromScale(0.5, 0.44),
			Position = UDim2.fromScale(0.72, 0.77), ZIndex = 5,
			OnActivated = function()
				if o.OnSaveAll then
					o.OnSaveAll()
				end
			end })
		UITheme.shine(saveAll, {})
	end
	bar = { holder = holder, save = save, saveAll = saveAll, picked = 0, max = maxPicks, title = title, idle = idle }
	tween(holder, 0.5, { Position = UDim2.fromScale(0.5, 0.965) }, Enum.EasingStyle.Back)

	local deadline = tonumber(o.Deadline) or (os.clock() + 20)
	local total = math.max(1, deadline - os.clock())
	local lastSec = -1
	stepConn = RunService.RenderStepped:Connect(function()
		local left = math.max(0, deadline - os.clock())
		local p = left / total
		-- the fuse burns in from both ends toward the middle, green, then amber, red for the last 5 s
		burn.Size = UDim2.fromScale(p, 1)
		burn.BackgroundColor3 = if left > total * 0.5 then RGB(110, 230, 90) elseif left > 5 then RGB(250, 200, 60) else RGB(240, 70, 90)
		local s = math.ceil(left)
		if s ~= lastSec then
			lastSec = s
			secs.Text = tostring(s) .. "s"
			if s <= 5 and s > 0 then
				secs.TextColor3 = RGB(255, 120, 130)
				UITheme.pop(secs, 1.25, 0.18)
			end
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
	UITheme.gradText(b.title, if n == 0 then "White" else "Gold") -- Day 21: the title's fill carries the colour
	local lbl = b.save:FindFirstChild("Label") -- Day 21: SAVE says what to do until there is a pick
	if lbl then
		lbl.Text = if n == 0 then b.idle else "SAVE"
	end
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
