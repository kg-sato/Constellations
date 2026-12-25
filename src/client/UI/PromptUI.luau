--!nonstrict
-- PromptUI (Day 14): the game's own look for every ProximityPrompt with Style = Custom (Util.Prompt sets it). The owner
-- asked for a "press E" like the popular simulators instead of Roblox's grey default: a white key cap with the key,
-- the action in big outlined text on a navy pill and the station name in gold above it. The key cap dips when pressed
-- and a fill runs along the pill for hold prompts. The whole pill is a button, so touch and mouse press it too.
-- Day 16 (owner: copy Snipe for Baddies' look, its bare yellow "CLICK TO HATCH!"): no plate and no station name any
-- more, only the key cap and the action in big yellow outlined capitals; touch shows "TAP TO <ACTION>!" without a key.
--   Init()

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ProximityPromptService = game:GetService("ProximityPromptService")
local TweenService = game:GetService("TweenService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local PromptUI = {}

local C = UITheme.Colors
local ACTION = Color3.fromRGB(255, 226, 60) -- Day 16: Snipe's prompt yellow
local W, H = 230, 66 -- pill size in pixels at full size (k scales both)
local POP = TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local QUICK = TweenInfo.new(0.08, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)

local shown = {} -- prompt -> { Gui, Scale, Conns }

local function keyText(prompt, inputType)
	if inputType == Enum.ProximityPromptInputType.Gamepad then
		return (string.gsub(prompt.GamepadKeyCode.Name, "^Button", ""))
	elseif inputType == Enum.ProximityPromptInputType.Touch then
		return "TAP"
	end
	return prompt.KeyboardKeyCode.Name
end

local function adornee(prompt)
	local p = prompt.Parent
	if p and p:IsA("Model") then
		return p.PrimaryPart or p:FindFirstChildWhichIsA("BasePart", true)
	end
	return p
end

local function hide(prompt)
	local it = shown[prompt]
	if not it then
		return
	end
	shown[prompt] = nil
	for _, c in it.Conns do
		c:Disconnect()
	end
	local tw = TweenService:Create(it.Scale, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0 })
	tw.Completed:Connect(function()
		it.Gui:Destroy()
	end)
	tw:Play()
end

local function show(prompt, inputType)
	hide(prompt)
	local pg = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	local part = adornee(prompt)
	if not (pg and part) then
		return
	end
	-- pixels scale with the screen height (a fixed 66 px pill took a quarter of a phone screen); 44 px keeps the tap size
	local vy = workspace.CurrentCamera and workspace.CurrentCamera.ViewportSize.Y or 720
	local k = math.clamp(vy * 0.062, 44, 66) / H
	local bb = Instance.new("BillboardGui")
	bb.Name = "Prompt_" .. tostring(prompt:GetAttribute("Station") or prompt.ActionText)
	bb.Adornee = part
	bb.AlwaysOnTop = true
	bb.Active = true
	bb.Size = UDim2.fromOffset(W * k, H * 1.45 * k)
	bb.StudsOffset = Vector3.new(0, 1, 0)
	bb.ResetOnSpawn = false
	bb.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	bb.Parent = pg

	local root = UITheme.frame(bb, { Name = "Root", Transparency = 1, Size = UDim2.fromScale(1, 1) })
	local scale = Instance.new("UIScale")
	scale.Scale = 0.4
	scale.Parent = root

	-- the pill: bottom 0.69 of the gui; the station name sits above it
	local pill = Instance.new("TextButton")
	pill.Name = "Pill"
	pill.Text = ""
	pill.AutoButtonColor = false
	pill.AnchorPoint = Vector2.new(0.5, 1)
	pill:SetAttribute("AnchorReason", "bottom edge: the pill sits on the station, the name label above it")
	pill.Size = UDim2.fromScale(1, 0.69)
	pill.Position = UDim2.fromScale(0.5, 1)
	pill.BackgroundTransparency = 1 -- Day 16: see-through (Snipe has no plate); it stays the button
	pill.BorderSizePixel = 0
	pill.ZIndex = 2
	pill.Parent = root

	-- hold fill (only for HoldDuration > 0): a light band that grows left to right under the text
	local fill = UITheme.frame(pill, { Name = "Fill", Color = C.Cyan, Transparency = 0.55, Size = UDim2.fromScale(0, 1), Position = UDim2.fromScale(0, 0.5), Anchor = Vector2.new(0, 0.5), AnchorReason = "left edge: the hold fill grows to the right", ZIndex = 3 })
	UITheme.corner(fill, 0.5)

	-- key cap: a white square with a grey lip, the key in black
	local key = UITheme.frame(pill, { Name = "Key", Color = C.White, Size = UDim2.fromScale(0.74 * H / W, 0.74), Position = UDim2.fromScale(0.075 + 0.37 * H / W, 0.47), ZIndex = 5 })
	UITheme.gradient(key, { Color3.fromRGB(255, 255, 255), Color3.fromRGB(206, 214, 230) }, 90)
	UITheme.corner(key, 0.22)
	UITheme.stroke(key, 0.07, C.Black, Enum.ApplyStrokeMode.Border)
	local kt = keyText(prompt, inputType)
	local touch = inputType == Enum.ProximityPromptInputType.Touch
	key.Visible = not touch -- a phone has no key to show: the text says TAP instead
	local keyLabel = UITheme.label(key, { Name = "Text", Text = kt, Color = Color3.fromRGB(24, 26, 40), Size = UDim2.fromScale(if #kt > 1 then 0.86 else 0.62, 0.62), ZIndex = 6 })
	local ks = keyLabel:FindFirstChildOfClass("UIStroke")
	if ks then
		ks.Enabled = false
	end

	local textX = if touch then 0.04 else 0.075 + 0.74 * H / W + 0.04
	local function words()
		local action = string.upper(prompt.ActionText)
		return if touch then "TAP TO " .. action .. "!" else action
	end
	local label = UITheme.label(pill, { Name = "Action", Text = words(), Color = ACTION, XAlign = if touch then Enum.TextXAlignment.Center else Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.96 - textX, 0.56), Position = UDim2.fromScale(textX + (0.96 - textX) / 2, 0.5), ZIndex = 6, Stroke = 0.14 })

	local it = { Gui = bb, Scale = scale, Conns = {} }
	shown[prompt] = it
	table.insert(it.Conns, prompt:GetPropertyChangedSignal("ActionText"):Connect(function() -- the next price, while he stands there
		label.Text = words()
	end))
	TweenService:Create(scale, POP, { Scale = 1 }):Play()

	local keySize = key.Size
	local function press(down)
		TweenService:Create(key, QUICK, { Size = if down then UDim2.fromScale(keySize.X.Scale * 0.86, keySize.Y.Scale * 0.86) else keySize }):Play()
		TweenService:Create(scale, QUICK, { Scale = if down then 0.95 else 1 }):Play()
	end
	local fillTween = nil
	table.insert(it.Conns, prompt.PromptButtonHoldBegan:Connect(function()
		press(true)
		if prompt.HoldDuration > 0 then
			fill.Size = UDim2.fromScale(0, 1)
			fillTween = TweenService:Create(fill, TweenInfo.new(prompt.HoldDuration, Enum.EasingStyle.Linear), { Size = UDim2.fromScale(1, 1) })
			fillTween:Play()
		end
	end))
	table.insert(it.Conns, prompt.PromptButtonHoldEnded:Connect(function()
		press(false)
		if fillTween then
			fillTween:Cancel()
			fillTween = nil
		end
		TweenService:Create(fill, QUICK, { Size = UDim2.fromScale(0, 1) }):Play()
	end))
	table.insert(it.Conns, prompt.Triggered:Connect(function()
		press(true)
		task.delay(0.09, press, false)
	end))
	-- touch and mouse: the pill is the button (the same calls Roblox's own prompt makes)
	local held = false
	table.insert(it.Conns, pill.InputBegan:Connect(function(input)
		local t = input.UserInputType
		if (t == Enum.UserInputType.Touch or t == Enum.UserInputType.MouseButton1) and input.UserInputState ~= Enum.UserInputState.Change then
			held = true
			prompt:InputHoldBegin()
		end
	end))
	table.insert(it.Conns, pill.InputEnded:Connect(function(input)
		local t = input.UserInputType
		if held and (t == Enum.UserInputType.Touch or t == Enum.UserInputType.MouseButton1) then
			held = false
			prompt:InputHoldEnd()
		end
	end))
	table.insert(it.Conns, pill.MouseEnter:Connect(function()
		TweenService:Create(scale, QUICK, { Scale = 1.05 }):Play()
	end))
	table.insert(it.Conns, pill.MouseLeave:Connect(function()
		TweenService:Create(scale, QUICK, { Scale = 1 }):Play()
	end))
end

function PromptUI.Init()
	ProximityPromptService.PromptShown:Connect(function(prompt, inputType)
		if prompt.Style == Enum.ProximityPromptStyle.Custom then
			show(prompt, inputType)
			prompt.PromptHidden:Once(function()
				hide(prompt)
			end)
		end
	end)
end

return PromptUI
