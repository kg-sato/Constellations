--!nocheck
-- SettingsScreen (Day 11, References/J_Announcements/tffa_settings.jpg and I_Steal_an_Egg/settings_1.jpg): one
-- rounded row per setting, built from SettingsConfig.List under a heading per section. Sliders (lime fill, round
-- white knob, percent at the end) apply while they are dragged and save when they are let go; switches are red OFF /
-- green ON; a choice is one row of small tabs. The server checks every value again (HubServer SetSettings).
-- 2026-12-21 (owner: "The settings background is too basic, do what we did with the shop menus and add a moving
-- background"): the window's face is one big Shop card (turning sunburst, drifting feather pattern, loose feathers) over
-- a bank of drifting clouds, and every row is a Shop card in its section's colour with the same feathers drifting across it (Kit.face).
-- 2026-12-22 (owner: "Not just feathers but the idea / concept of having a fun background"): a figure of its own runs along
-- each row and does what the setting is about (Figures).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local SettingsConfig = require(Config:WaitForChild("SettingsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local Figures = require(script.Parent:WaitForChild("Figures"))

local SettingsScreen = {}
SettingsScreen.Window = { Look = "TSR" }

local C = UITheme.Colors
local hex = Color3.fromHex
local ON, OFF = UITheme.Gradients.Lime, UITheme.Gradients.Red
-- a section's icon and its rows' colour, the Shop's own card colours
local SECTION = {
	Sound = { Icon = "icon_sound", Face = { hex("#8AE8FF"), hex("#2C68F5") } },
	Pets = { Icon = "icon_pets", Face = { hex("#FF74DA"), hex("#7A2BFF") } },
	Cutscenes = { Icon = "icon_star", Face = { hex("#FFE55C"), hex("#FF8F1F") } },
	Flying = { Icon = "icon_wings", Face = { hex("#7EF7E4"), hex("#0E8FB0") } },
	Screen = { Icon = "icon_settings", Face = { hex("#A4FF6E"), hex("#10AE5A") } },
}
local FIGURE = {
	MusicVolume = "Tune",
	SfxVolume = "Waves",
	AmbienceVolume = "Gust",
	ShowOtherPets = "Tracks",
	NormalSizePets = "Sizes",
	DropAlerts = "Fireworks",
	AutoSkip = "Reel",
	CameraShake = "Shake",
	ReducedMotion = "Phases",
	SteerSpeed = "Steer",
	InvertY = "Plait",
	HudMode = "Blink",
	LowEffects = "Sparks",
}
local PANEL = ColorSequence.new({ ColorSequenceKeypoint.new(0, hex("#C79BFF")), ColorSequenceKeypoint.new(0.45, hex("#8E4BF0")), ColorSequenceKeypoint.new(1, hex("#4A35D8")) })
local LOOSE = { { 0.035, 0.2, 0.15, 20 }, { 0.47, 0.06, 0.12, 60 }, { 0.93, 0.12, 0.17, -30 }, { 0.97, 0.56, 0.15, 10 }, { 0.02, 0.66, 0.16, -50 }, { 0.33, 0.95, 0.13, 30 }, { 0.74, 0.95, 0.15, -10 } }

local function isOn(def, v)
	return if def.Key == "HudMode" then v == "Dynamic" else v == true
end

local function knob(parent, z)
	local k = UITheme.frame(parent, { Name = "Knob", Color = C.White, ZIndex = z })
	UITheme.corner(k, 0.5)
	UITheme.stroke(k, 0.07, C.Black, Enum.ApplyStrokeMode.Border)
	k.SizeConstraint = Enum.SizeConstraint.RelativeYY
	return k
end

-- red OFF / green ON switch. rect on parent (w is for a track 2 : 1). Returns set(on)
local function switch(parent, rect, z, on, onChanged)
	local b = Instance.new("TextButton")
	b.Name = "Switch"
	b.AnchorPoint = Kit.CENTER
	b.Text = ""
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.ZIndex = z
	Kit.place(b, rect[1], rect[2], rect[3], rect[4])
	local g = UITheme.gradient(b, OFF, 90)
	UITheme.corner(b, 0.5)
	UITheme.stroke(b, 0.07, C.Black, Enum.ApplyStrokeMode.Border)
	b.Parent = parent
	local word = UITheme.label(b, { Name = "Word", Size = UDim2.fromScale(0.5, 0.56), ZIndex = z + 1, Stroke = 0.12 })
	local k = knob(b, z + 2)
	k.Size = UDim2.fromScale(0.8, 0.8)
	local function set(v, anim)
		on = v
		g.Color = ColorSequence.new((if on then ON else OFF)[1], (if on then ON else OFF)[2])
		word.Text = if on then "ON" else "OFF"
		word.Position = UDim2.fromScale(if on then 0.33 else 0.67, 0.5)
		local goal = UDim2.fromScale(if on then 0.78 else 0.22, 0.5)
		if anim and not UITheme.Motion.reduced then
			TweenService:Create(k, TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = goal }):Play()
		else
			k.Position = goal
		end
	end
	set(on)
	b.Activated:Connect(function()
		set(not on, true)
		Kit.Sfx("UIClick")
		onChanged(on)
	end)
	return set
end

-- percent slider. onInput(v) while dragging, onDone(v) when let go. Returns set(v)
local function slider(parent, rect, z, def, value, scroll, bag, onInput, onDone)
	local b = Instance.new("TextButton")
	b.Name = "Slider"
	b.AnchorPoint = Kit.CENTER
	b.Text = ""
	b.AutoButtonColor = false
	b.BackgroundTransparency = 1
	b.ZIndex = z
	Kit.place(b, rect[1], rect[2], rect[3], rect[4])
	b.Parent = parent
	local track = UITheme.frame(b, { Name = "Track", Color = Kit.TSR.Track, Size = UDim2.fromScale(1, 0.34), ZIndex = z }) -- Day 23: the look's bar track, was black
	UITheme.corner(track, 0.5)
	local fill = UITheme.frame(track, { Name = "Fill", Anchor = Vector2.new(0, 0.5), AnchorReason = "fill grows from its start edge", Position = UDim2.fromScale(0, 0.5), ZIndex = z + 1 })
	UITheme.gradient(fill, ON, 90)
	UITheme.corner(fill, 0.5)
	local k = knob(b, z + 3)
	k.Size = UDim2.fromScale(0.72, 0.72)
	local percent = Kit.text(parent, { Name = "Percent", Rect = { 0.925, rect[2], 0.1, 0.46 }, ZIndex = z, XAlign = Enum.TextXAlignment.Right })
	local function set(v)
		value = v
		local u = (v - def.Min) / (def.Max - def.Min)
		fill.Size = UDim2.fromScale(u, 1)
		fill.Visible = u > 0.01
		k.Position = UDim2.fromScale(u, 0.5)
		percent.Text = string.format("%d%%", math.floor(v * 100 + 0.5))
	end
	set(value)
	local dragging = nil
	local function at(x)
		local u = math.clamp((x - b.AbsolutePosition.X) / math.max(b.AbsoluteSize.X, 1), 0, 1)
		local v = SettingsConfig.Clean(def.Key, def.Min + u * (def.Max - def.Min))
		if v and math.abs(v - value) > 1e-4 then
			set(v)
			onInput(v)
		end
	end
	b.InputBegan:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			dragging = input
			scroll.ScrollingEnabled = false -- the drag moves the knob, not the list
			at(input.Position.X)
		elseif input.KeyCode == Enum.KeyCode.ButtonA then -- controller: one step up per press, then round again
			local v = value + def.Step
			set(SettingsConfig.Clean(def.Key, if v > def.Max + 1e-4 then def.Min else v))
			onInput(value)
			onDone(value)
		end
	end)
	bag.add(UserInputService.InputChanged:Connect(function(input)
		if dragging and (input.UserInputType == Enum.UserInputType.MouseMovement or input == dragging) then
			at(input.Position.X)
		end
	end))
	bag.add(UserInputService.InputEnded:Connect(function(input)
		if dragging and (input == dragging or input.UserInputType == Enum.UserInputType.MouseButton1) then
			dragging = nil
			scroll.ScrollingEnabled = true
			onDone(value)
		end
	end))
	return function(v)
		if not dragging then
			set(v)
		end
	end
end

function SettingsScreen.Build(body, _args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local state = Kit.State()
	local scroll = Kit.scroll(body, { Name = "List", Rect = { 0.5, 0.5, 1, 1 } })
	local layout = Kit.list(scroll)
	-- Day 25 (owner, 2026-12-19: "You cant scroll in setitngs"): the automatic canvas did not count the rows, whose height
	-- comes from an aspect constraint (Kit.row; the Index's Day 22 bug), so it stayed the window's height and the wheel,
	-- a drag and a swipe had nowhere to go. The canvas is the list's measured height, as the Wing Shop's strip does.
	scroll.AutomaticCanvasSize = Enum.AutomaticSize.None
	local function fitCanvas()
		scroll.CanvasSize = UDim2.new(0, 0, 0, math.ceil(layout.AbsoluteContentSize.Y))
	end
	bag.add(layout:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(fitCanvas))
	-- Day 16: 76 px phone rows, so the slider and the switch are full 46 px touch targets (they were 43 and 33)
	local rowPx = math.max(d.H * 0.155, if d.Touch then 76 else 40)
	local headPx = rowPx * 0.62
	local setters = {}
	local order = 0

	-- the window's face, behind the list
	local arts = {}
	do
		local panel = body.Parent
		local w, h = d.PW, d.PH + 0.64 * d.HH -- with the strip under the title (ScreenManager's raise)
		local g = panel:FindFirstChildOfClass("UIGradient")
		if g then
			g.Color = PANEL
		end
		local art = Kit.artLayer(panel, 0.04)
		art.ZIndex = 0
		Kit.featherTile(art, w, h, math.min(w, h) * 0.26)
		UITheme.rays(art, { Alpha = 0.42, Size = 2.6, Position = UDim2.fromScale(0.5, 0.36), Spin = 38, ZIndex = 0 })
		local clouds = UITheme.asset("tree_clouds")
		if clouds then -- a bank of clouds drifts along the foot (the picture wraps left to right)
			local high = 0.42
			local round = high * h * 1024 / 300 / w -- one repeat, as a share of the width
			local n = math.ceil(1 / round) + 1
			local im = Kit.artImage(art, "Clouds", clouds, 0)
			im.ImageColor3 = hex("#E6D4FF")
			im.ScaleType, im.TileSize = Enum.ScaleType.Tile, UDim2.fromScale(1 / n, 1)
			im.Size, im.Position = UDim2.fromScale(n * round, high), UDim2.fromScale(n * round / 2, 0.92)
			Kit.slide(im, round * w / 18, { Position = UDim2.fromScale(n * round / 2 - round, 0.92) })
		end
		for i, l in LOOSE do
			Kit.looseFeather(art, l[1], l[2], l[3], l[4], i)
		end
		table.insert(arts, art)
	end

	-- show the change at once (volume, pets, effects follow ClientState.Settings); the server's answer overwrites it
	local function preview(key, v)
		state.Settings[key] = v
		state.Signals.SettingsChanged:Fire(state.Settings)
	end
	local function save(key, v)
		preview(key, v)
		Kit.HubAction("SetSettings", { [key] = v })
	end

	for _, section in SettingsConfig.Sections do
		order += 1
		local look = SECTION[section]
		local ar = d.W / headPx
		local head = Kit.row(scroll, "Head_" .. section, ar, order)
		UITheme.icon(head, look.Icon, { Name = "Icon", Size = UDim2.fromScale(0.86 / ar, 0.86), Position = UDim2.fromScale(0.015 + 0.5 / ar, 0.52), ZIndex = head.ZIndex + 1 })
		Kit.text(head, { Name = "Title", Text = section, Rect = { 0.015 + 1.1 / ar + 0.2, 0.52, 0.4, 0.76 }, XAlign = Enum.TextXAlignment.Left, Stroke = 0.12 })
		for _, def in SettingsConfig.List do
			if def.Section == section then
				order += 1
				local row = Kit.row(scroll, def.Key, d.W / rowPx, order)
				local w, h = 0.97 * d.W, 0.88 * rowPx
				local card, art = Kit.face(row, { 0.5, 0.5, 0.97, 0.88 }, look.Face, w, h, nil, nil, 0.2, rowPx * 0.9)
				if FIGURE[def.Key] then -- from the name to the number or switch at the right end; the choice's tabs start at 0.49
					local size = math.clamp(0.6 * w / (9.2 * h), 0.8, 1)
					Figures.Mount(art, FIGURE[def.Key], { W = w, H = h, X = if def.Type == "Choice" then 0.4 else 0.87 - 4.6 * size * h / w, Size = size, Words = { "Left", if d.Touch then 0.43 else 0.31 } })
				end
				table.insert(arts, art)
				local z = card.ZIndex + 2
				Kit.text(card, { Name = "Name", Text = def.Text, Rect = { 0.225, 0.36, 0.4, 0.42 }, XAlign = Enum.TextXAlignment.Left, ZIndex = z })
				Kit.text(card, { Name = "Hint", Text = def.Hint, Color = C.Silver, Rect = { 0.225, 0.74, 0.4, 0.28 }, XAlign = Enum.TextXAlignment.Left, ZIndex = z, Stroke = 0.08 })
				local key = def.Key
				local value = state.Settings[key]
				if def.Type == "Slider" then
					setters[key] = slider(card, { 0.6, 0.5, 0.34, 0.86 }, z, def, tonumber(value) or def.Default, scroll, bag, function(v)
						preview(key, v)
					end, function(v)
						save(key, v)
						Kit.Sfx("UIClick") -- at the new volume
					end)
				elseif def.Type == "Choice" then
					local names = {}
					for _, o in def.Options do
						table.insert(names, { Key = o.Value, Text = o.Text })
					end
					local tabs = Kit.tabs(card, names, { 0.73, 0.5, 0.48, 0.72 }, function(v)
						save(key, v)
					end, z)
					tabs.Set(value)
					setters[key] = tabs.Set
				else
					local h = if d.Touch then 0.72 else 0.66
					local w = h * 0.88 * rowPx * 2.15 / (0.97 * d.W)
					local set = switch(card, { 0.972 - w / 2, 0.5, w, h }, z, isOn(def, value), function(on)
						save(key, if key == "HudMode" then (if on then "Dynamic" else "Standard") else on)
					end)
					setters[key] = function(v)
						set(isOn(def, v))
					end
				end
			end
		end
	end

	bag.add(state.Signals.SettingsChanged:Connect(function(s)
		for key, set in setters do
			set(s[key])
		end
		if s.ReducedMotion then -- switched on here: the moving art stops where it is (a copy has no tweens)
			for _, art in arts do
				art:Clone().Parent = art.Parent
				art:Destroy()
			end
			table.clear(arts)
		end
	end))
	fitCanvas()
	return bag.clear
end

return SettingsScreen
