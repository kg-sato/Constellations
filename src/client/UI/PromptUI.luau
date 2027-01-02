--!nonstrict
-- PromptUI: the one big button of the place he stands at (owner, 2027-01-01: "tap to claim physical button is hard to see and register for
-- mobile ... actually for all buttons/ upgrade places aswell as events"). It replaces the small "TAP TO ..." that hung in the world over each
-- station. Every place is a ProximityPrompt (Style Custom: the engine draws nothing); ten times a second the nearest one in reach is taken, and
-- only that one listens to the E key. The button says the place's own word, its picture and its price (Look), and acts as the finger comes down,
-- not as it lifts. A phone has it left of the jump button, at least 64 px high, clear of the thumbstick; a PC in the middle of the screen's foot,
-- with the key beside it.
--   Init({ Hud, Ready = () -> nothing covers the hub, Look = (prompt) -> { Text, Price?, Kind, Icon } or nil (not for him), Do = (prompt) })
--   Add(prompt)     a place; it goes by itself when the prompt leaves the world
--   Press(prompt)
--   At()            the place the button stands for now (its Station), nil without one
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ProximityPromptService = game:GetService("ProximityPromptService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local PromptUI = {}

local EVERY = 0.1 -- s between two looks for the nearest place
local STAY = 1.5 -- studs another place has to be nearer before it takes the button: no flicker between two
local AGAIN = 0.25 -- s: one press, however many ways it came (finger, key, the engine's own trigger)
local TALL, WIDE = 0.105, 2.8 -- share of the screen's height; width / height
local FINGER = 68 -- px on a phone
local UP = TweenInfo.new(0.2, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local DOWN = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.In)

local o = nil
local places = {} -- the prompts (a weak table forgets an instance that no script holds)
local now, pressedAt = nil, 0 -- the place the button stands for
local el = {}

local function where(prompt)
	local p = prompt.Parent
	if p and p:IsA("Attachment") then
		return p.WorldPosition
	elseif p and p:IsA("PVInstance") then
		return p:GetPivot().Position
	end
	return nil
end

function PromptUI.Press(prompt)
	if os.clock() - pressedAt < AGAIN or not o.Ready() then
		return
	end
	pressedAt = os.clock()
	if prompt == now then
		UITheme.pop(el.Face, 0.86, 0.3)
	end
	o.Do(prompt)
end

local function place(mt) -- on a phone at the jump button's left, wherever Roblox has put that
	local h = math.max(TALL, if mt.Touch then FINGER / mt.H else 0)
	el.Button.Size = UDim2.fromScale(WIDE * h, h)
	if not mt.Touch then
		el.Button.Position = UDim2.fromScale(0.5, 0.95 - h / 2)
		return
	end
	local touch = Players.LocalPlayer.PlayerGui:FindFirstChild("TouchGui")
	local jump = touch and touch:FindFirstChild("JumpButton", true)
	local at, size = o.Hud.AbsolutePosition, if jump then jump.AbsoluteSize else Vector2.new(70, 70)
	local left, mid = mt.W - 95, mt.H - 55
	if jump and size.X > 0 then
		left, mid = jump.AbsolutePosition.X - at.X, jump.AbsolutePosition.Y - at.Y + size.Y / 2
	end
	el.Button.Position = UDim2.fromScale((left - 16) / mt.W - UITheme.ux(mt, WIDE * h / 2), math.min(mid / mt.H, 0.985 - h / 2))
end

local function write(look)
	el.Word.Text, el.Price.Text = look.Text, look.Price or ""
	local two = look.Price ~= nil
	el.Word.Size, el.Word.Position = UDim2.fromScale(0.6, if two then 0.44 else 0.56), UDim2.fromScale(0.65, if two then 0.3 else 0.48)
	el.Price.Visible = two
	if el.Face:GetAttribute("Kind") ~= look.Kind then
		UITheme.tsrPaint(el.Face, look.Kind)
	end
	for name, icon in el.Icons do
		icon.Visible = name == look.Icon
	end
	if not el.Icons[look.Icon] then
		el.Icons[look.Icon] = UITheme.icon(el.Face, look.Icon, { Name = look.Icon, Size = UDim2.fromScale(0.96 / WIDE, 0.96), Position = UDim2.fromScale(0.17, 0.46), ZIndex = el.Face.ZIndex + 3 })
	end
end

local function show(prompt, look)
	local fresh, other = not el.On, prompt ~= now
	now, el.On = prompt, true
	write(look)
	if fresh then
		place(UITheme.metrics(o.Hud))
		el.Button.Visible = true
		el.Scale.Scale = 0.5
		TweenService:Create(el.Scale, UP, { Scale = 1 }):Play()
	elseif other then
		UITheme.pop(el.Face, 0.9, 0.22)
	end
end

local function hide()
	now = nil
	if el.On then
		el.On = false
		local tw = TweenService:Create(el.Scale, DOWN, { Scale = 0 })
		tw.Completed:Connect(function(how)
			if how == Enum.PlaybackState.Completed and not el.On then
				el.Button.Visible = false
			end
		end)
		tw:Play()
	end
end

local function step()
	local char = Players.LocalPlayer.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local best, near, look = nil, math.huge, nil
	if root and o.Ready() then
		for prompt in places do
			local at = if prompt:IsDescendantOf(workspace) then where(prompt) else nil
			local far = at and (at - root.Position).Magnitude
			if far and far <= prompt.MaxActivationDistance + (if prompt == now then STAY else 0) then
				far -= if prompt == now then STAY else 0
				local l = if far < near then o.Look(prompt) else nil
				if l then
					best, near, look = prompt, far, l
				end
			end
		end
	end
	for prompt in places do
		if not prompt.Parent then -- gone, or streamed out: it is added again when it comes back
			places[prompt] = nil
		elseif prompt.Enabled ~= (prompt == best) then
			prompt.Enabled = prompt == best
		end
	end
	if best then
		show(best, look)
	else
		hide()
	end
end

function PromptUI.Add(prompt)
	places[prompt] = true
end

function PromptUI.At()
	return if now then now:GetAttribute("Station") else nil
end

function PromptUI.Init(opts)
	o = opts
	-- the frame under it stays where the layout puts it; the face pops and is pressed
	el.Button = UITheme.frame(o.Hud, { Name = "PlaceButton", Transparency = 1, ZIndex = 20, Visible = false })
	el.Button.SizeConstraint = Enum.SizeConstraint.RelativeYY
	el.Scale = Instance.new("UIScale")
	el.Scale.Parent = el.Button
	el.Face = UITheme.candyButton(el.Button, { Name = "Face", Kind = "Lime", TSR = true, Size = UDim2.fromScale(1, 1), Corner = 0.24, ZIndex = 20 })
	el.Word, el.Icons = el.Face:FindFirstChild("Label"), {}
	el.Price = UITheme.label(el.Face, { Name = "Price", Size = UDim2.fromScale(0.6, 0.4), Position = UDim2.fromScale(0.65, 0.7), ZIndex = 22, Glow = true })
	local key = UITheme.frame(el.Button, { Name = "Key", Color = UITheme.Colors.White, Size = UDim2.fromScale(0.5 / WIDE, 0.5), Position = UDim2.fromScale(0.005, 0.06), ZIndex = 24 })
	UITheme.gradient(key, { Color3.fromRGB(255, 255, 255), Color3.fromRGB(206, 214, 230) }, 90)
	UITheme.corner(key, 0.22)
	UITheme.stroke(key, 0.07, UITheme.Colors.Black, Enum.ApplyStrokeMode.Border)
	local cap = UITheme.label(key, { Name = "Text", Text = "E", Color = Color3.fromRGB(24, 26, 40), Size = UDim2.fromScale(0.7, 0.7), ZIndex = 25, Stroke = false })
	local function keys()
		local kind = UserInputService:GetLastInputType()
		key.Visible = not UITheme.metrics(o.Hud).Touch
		cap.Text = if kind.Name:find("^Gamepad") then "X" else "E"
	end
	UserInputService.LastInputTypeChanged:Connect(keys)
	UITheme.watchLayout(o.Hud, function(mt)
		place(mt)
		keys()
	end)
	el.Face.InputBegan:Connect(function(input)
		local t = input.UserInputType
		if now and (t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch and input.UserInputState == Enum.UserInputState.Begin) then
			PromptUI.Press(now)
		end
	end)
	UserInputService.InputBegan:Connect(function(input, used)
		if now and not used and (input.KeyCode == Enum.KeyCode.E or input.KeyCode == Enum.KeyCode.ButtonX) then
			PromptUI.Press(now)
		end
	end)
	ProximityPromptService.PromptTriggered:Connect(function(prompt, player)
		if player == Players.LocalPlayer and places[prompt] then
			PromptUI.Press(prompt)
		end
	end)
	task.spawn(function()
		while true do
			local ok, err = pcall(step)
			if not ok then
				warn("[PromptUI] " .. tostring(err))
				task.wait(5)
			end
			task.wait(EVERY)
		end
	end)
end

return PromptUI
