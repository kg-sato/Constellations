--!strict
-- RescueUI (Day 20, owner: "Fly & Save Pets"): the landing's choice bar and the summary's call-back offer, on ScreenGui
-- "RescueUI" (DisplayOrder 52, over RevealUI). Scale-only, as UIValidate wants it.
--   Show(o)          o = { MaxPicks, SaveAll, Tutorial, Deadline (os.clock time), OnSave(), OnSaveAll(), Sfx(key, opts),
--                    Calm (Reduced Motion) }
--                    Day 21: a slim capsule (title, seconds, a fuse) over two keys, lime SAVE and gold SAVE ALL 3.
--                    Day 23 (owner's storyboards v1-15 rescue-choice and v1-42 rescue-bar: "make it match the bubbles and
--                    the double-click flow"): one capsule, one fact per beat. It slides up a little right of the middle
--                    (the player's back fills the lower left of the over-the-shoulder shot) with the hint "TAP TO PICK ·
--                    DOUBLE-TAP TO SAVE" ("CLICK" with a mouse). On the next beat a rope lights over it and burns down
--                    with the offer's time, a spark where it burns; for the last 3 s it turns red, ticks each second and
--                    the screen's edges pulse red. SAVE ALL 3 (while the server offers it) comes on its own beat over the
--                    capsule's right end. A pick turns the capsule into the lime "SAVE n OF 3" key.
--   SetPicked(n)     n picked: the hint gives way to the SAVE key (and comes back at 0)
--   Hide(now)        after a pick it says "SAVING..." first, then slides away
--   ShowCallBack(seconds, onClick, at) / HideCallBack(): "CALL THEM BACK" slides up to `at` (screen scale, beside the
--                    player's hand in the runaway; default x 0.78, y 0.62) with a shrinking timer
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any

local M = {}

local RGB = Color3.fromRGB
local PRICE = "R$ 19" -- ShopConfig SaveAllThree.PriceRobux
local ROPE, ROPE_RED = RGB(255, 210, 63), RGB(255, 90, 90) -- the storyboard's #ffd23f, and #ff5a5a for the last seconds
local LAST = 3 -- the last seconds: red, a tick each, the edges pulse
local X = 0.56 -- the bar's middle: right of centre, clear of the player's back
local gui: ScreenGui? = nil
local bar: any = nil
local back: any = nil
local stepConn: RBXScriptConnection? = nil
local backConn: RBXScriptConnection? = nil

local function tween(inst: Instance, seconds: number, props: { [string]: any }, style: Enum.EasingStyle?, dir: Enum.EasingDirection?)
	TweenService:Create(inst, TweenInfo.new(seconds, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out), props):Play()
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

-- the red edges of the last seconds: four strips, solid at the screen's edge and clear toward the middle
-- (name, x, y, width, height, gradient turn)
local EDGES: { any } = { { "Top", 0.5, 0.1, 1, 0.2, 90 }, { "Bottom", 0.5, 0.9, 1, 0.2, 270 }, { "Left", 0.06, 0.5, 0.12, 1, 0 }, { "Right", 0.94, 0.5, 0.12, 1, 180 } }
local function edges(g: ScreenGui): (Frame, { Frame })
	local rim = UITheme.frame(g, { Name = "Edges", Transparency = 1, ZIndex = 1 })
	local list: { Frame } = {}
	for _, e in EDGES do
		local f = UITheme.frame(rim, { Name = e[1], Color = RGB(255, 45, 45), Transparency = 1, Size = UDim2.fromScale(e[4], e[5]),
			Position = UDim2.fromScale(e[2], e[3]), ZIndex = 1 })
		local gr = Instance.new("UIGradient")
		gr.Rotation = e[6]
		gr.Transparency = NumberSequence.new(0, 1)
		gr.Parent = f
		table.insert(list, f)
	end
	return rim, list
end

function M.Show(o: any)
	M.Hide(true)
	local g = screen()
	local maxPicks = math.clamp(math.floor(tonumber(o.MaxPicks) or 1), 1, 3)
	local touch = phone()
	local calm = o.Calm == true
	local sfx = if type(o.Sfx) == "function" then o.Sfx else function(_: string, _o: any?) end
	-- one box, 7 wide to 1 high, for the rope and the capsule under it: on a PC about 0.09 of the screen's height for the
	-- capsule, on a 20:9 phone about 0.13
	local holder = UITheme.frame(g, { Name = "Bar", Transparency = 1, Size = UDim2.fromScale(if touch then 0.6 else 0.5, 0.3), ZIndex = 2,
		Anchor = Vector2.new(0.5, 1), AnchorReason = "bottom, right of the player's back in the over-the-shoulder shot" })
	holder.Position = UDim2.fromScale(X, if calm then 0.965 else 1.35)
	UITheme.aspect(holder, 7)

	-- beat 1: the capsule and its hint
	local plate = UITheme.frame(holder, { Name = "Plate", Transparency = 0.1, Size = UDim2.fromScale(1, 0.68), Position = UDim2.fromScale(0.5, 0.64), ZIndex = 3 })
	UITheme.gradient(plate, { UITheme.Colors.NavyTop, UITheme.Colors.Navy }, 90)
	UITheme.corner(plate, 0.5)
	UITheme.outline(plate, { LightAlpha = 0.3 })
	local verb = if touch then "TAP" else "CLICK"
	local text = if maxPicks > 1 then string.format("%s TO PICK %d · DOUBLE-%s TO SAVE", verb, maxPicks, verb)
		else string.format("%s TO PICK · DOUBLE-%s TO SAVE", verb, verb)
	UITheme.label(plate, { Name = "Hint", Text = text, Size = UDim2.fromScale(0.88, 0.5), ZIndex = 5, Stroke = 0.12 })
	-- the key the capsule turns into once there is a pick (SetPicked)
	local save = UITheme.candyButton(holder, { Name = "Save", Kind = "Lime", Text = "SAVE 1 OF 3", Size = UDim2.fromScale(0.62, 0.74),
		Position = UDim2.fromScale(0.5, 0.64), ZIndex = 6,
		OnActivated = function()
			if o.OnSave then
				o.OnSave()
			end
		end })
	save.Visible = false

	-- beat 2: the rope over the capsule; it burns down toward its left end, the spark where it burns
	local rope = UITheme.frame(holder, { Name = "Rope", Color = UITheme.Colors.Navy, Transparency = 1, Size = UDim2.fromScale(0.84, 0.1),
		Position = UDim2.fromScale(0.5, 0.11), ZIndex = 3 })
	UITheme.corner(rope, 0.5)
	local cord = UITheme.frame(rope, { Name = "Cord", Color = Color3.new(1, 1, 1), Transparency = 1, Position = UDim2.fromScale(0, 0.5),
		Anchor = Vector2.new(0, 0.5), AnchorReason = "the rope burns down toward its left end", ZIndex = 4 })
	local cordFill = UITheme.gradient(cord, { ROPE:Lerp(Color3.new(1, 1, 1), 0.35), ROPE }, 90)
	UITheme.corner(cord, 0.5)
	local cordLine = UITheme.stroke(cord, 0.16, RGB(130, 78, 12), Enum.ApplyStrokeMode.Border)
	cordLine.Transparency = 1
	local spark: ImageLabel? = nil
	local sparkImage = UITheme.asset("vfx_spark")
	if sparkImage then
		local s = Instance.new("ImageLabel")
		s.Name = "Spark"
		s.BackgroundTransparency = 1
		s.Image = sparkImage
		s.ImageColor3 = RGB(255, 236, 160)
		s.AnchorPoint = Vector2.new(0.5, 0.5) -- centred on the rope's burning end
		s.Size = UDim2.fromScale(0.08, 0.62)
		s.Position = UDim2.fromScale(0.92, 0.11)
		s.ZIndex = 5
		s.Visible = false
		UITheme.aspect(s, 1)
		s.Parent = holder
		spark = s
	end

	-- beat 3 (only while the server offers it): SAVE ALL 3 over the capsule's right end
	local withAll = o.SaveAll and not o.Tutorial and maxPicks < 3
	local saveAll: any = nil
	if withAll then
		saveAll = UITheme.candyButton(holder, { Name = "SaveAll", Kind = "Gold", Text = "SAVE ALL 3 · " .. PRICE, Size = UDim2.fromScale(0.34, 0.62),
			Position = UDim2.fromScale(1.5, -0.42), ZIndex = 6,
			OnActivated = function()
				if o.OnSaveAll then
					o.OnSaveAll()
				end
			end })
		UITheme.shine(saveAll, {})
		saveAll.Visible = false
	end
	local rim, reds = edges(g)
	bar = { holder = holder, plate = plate, save = save, picked = 0, rim = rim }
	if not calm then
		tween(holder, 0.3, { Position = UDim2.fromScale(X, 0.965) }, Enum.EasingStyle.Back)
	end

	local start = os.clock()
	local deadline = tonumber(o.Deadline) or (start + 20)
	local total = math.max(1, deadline - start)
	local lit, allIn, hot, lastSec, tickAt = false, false, false, -1, -10
	stepConn = RunService.RenderStepped:Connect(function()
		local now = os.clock()
		local age, left = now - start, math.max(0, deadline - now)
		if not lit and age >= 0.3 then
			lit = true
			tween(rope, 0.2, { BackgroundTransparency = 0.55 })
			tween(cord, 0.2, { BackgroundTransparency = 0 })
			tween(cordLine, 0.2, { Transparency = 0 })
			if spark then
				spark.Visible = true
				UITheme.pop(spark, 0.2, 0.3)
			end
		end
		if saveAll and not allIn and age >= 0.65 then
			allIn = true
			saveAll.Visible = true
			if calm then
				saveAll.Position = UDim2.fromScale(0.83, -0.42)
			else
				tween(saveAll, 0.35, { Position = UDim2.fromScale(0.83, -0.42) }, Enum.EasingStyle.Back)
			end
		end
		local f = left / total
		cord.Size = UDim2.fromScale(f, 1)
		if spark then
			spark.Position = UDim2.fromScale(0.08 + 0.84 * f, 0.11)
			spark.Visible = lit and f > 0.003
			if not calm then
				spark.Rotation = (now * 540) % 360
				spark.ImageTransparency = 0.05 + 0.3 * math.random()
			end
		end
		if not hot and left <= LAST then -- the last seconds: the rope goes red and glows
			hot = true
			cordFill.Color = ColorSequence.new(ROPE_RED:Lerp(Color3.new(1, 1, 1), 0.3), ROPE_RED)
			cordLine.Color = RGB(150, 20, 30)
			if spark then
				spark.ImageColor3 = RGB(255, 150, 130)
			end
		end
		local s = math.ceil(left)
		if s ~= lastSec then
			lastSec = s
			if hot and s > 0 then
				tickAt = now
				sfx("TimingTick", { Volume = 0.3, Pitch = 1.5 + 0.12 * (LAST - s) })
				UITheme.pop(rope, 1.25, 0.2)
			end
		end
		local pulse = if hot and not calm then 0.3 * math.max(0, 1 - (now - tickAt) / 0.4) else 0
		for _, e in reds do
			e.BackgroundTransparency = 1 - pulse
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
	local lbl = b.save:FindFirstChild("Label")
	if lbl then
		lbl.Text = string.format("SAVE %d OF 3", math.max(n, 1))
	end
	if n > 0 and was == 0 then -- the hint gives way to the key
		b.plate.Visible = false
		b.save.Visible = true
		UITheme.pop(b.save, 0.6, 0.3)
	elseif n == 0 and was > 0 then
		b.save.Visible = false
		b.plate.Visible = true
		UITheme.pop(b.plate, 0.85, 0.25)
	elseif n ~= was then
		UITheme.pop(b.save, 1.12, 0.2)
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
	b.rim:Destroy()
	if now then
		b.holder:Destroy()
		return
	end
	local hold = 0
	if b.picked > 0 then -- the send: the key says so before it goes
		local lbl = b.save:FindFirstChild("Label")
		if lbl then
			lbl.Text = "SAVING..."
		end
		UITheme.pop(b.save, 1.15, 0.15)
		hold = 0.15
	end
	task.delay(hold, function()
		if b.holder.Parent then
			tween(b.holder, 0.25, { Position = UDim2.fromScale(X, 1.35) }, Enum.EasingStyle.Back, Enum.EasingDirection.In)
		end
	end)
	task.delay(hold + 0.3, function()
		b.holder:Destroy()
	end)
end

function M.ShowCallBack(seconds: number, onClick: () -> (), at: Vector2?)
	M.HideCallBack(true)
	local g = screen()
	local touch = phone()
	local p = at or Vector2.new(0.78, 0.62)
	local btn = UITheme.candyButton(g, { Name = "CallBack", Kind = "Gold", Text = "CALL THEM BACK!\nSave all 3 · " .. PRICE,
		Size = UDim2.fromScale(if touch then 0.3 else 0.22, if touch then 0.17 else 0.13), Position = UDim2.fromScale(p.X, 1.2), ZIndex = 5,
		OnActivated = onClick })
	UITheme.aspect(btn, 2.8)
	UITheme.shine(btn, {})
	local timer = UITheme.frame(btn, { Name = "Left", Color = Color3.new(1, 1, 1), Transparency = 0.15, Size = UDim2.fromScale(0.9, 0.05),
		Position = UDim2.fromScale(0.5, 0.88), ZIndex = 8 })
	UITheme.corner(timer, 0.5)
	back = btn
	tween(btn, 0.45, { Position = UDim2.fromScale(p.X, p.Y) }, Enum.EasingStyle.Back)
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
	tween(b, 0.3, { Position = UDim2.fromScale(b.Position.X.Scale, 1.2) })
	task.delay(0.35, function()
		b:Destroy()
	end)
end

return M
