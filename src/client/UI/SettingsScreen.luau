--!nocheck
-- SettingsScreen (Day 11, References/J_Announcements/tffa_settings.jpg and I_Steal_an_Egg/settings_1.jpg): one
-- rounded row per setting, built from SettingsConfig.List under a heading per section. Sliders (lime fill, round
-- white knob, percent at the end) apply while they are dragged and save when they are let go; switches are red OFF /
-- green ON; a choice is one row of small tabs. The server checks every value again (HubServer SetSettings).
-- 2026-12-21 (owner: "The settings background is too basic, do what we did with the shop menus and add a moving
-- background"): the window's face is one big Shop card (turning sunburst, drifting feather pattern, loose feathers) over
-- a bank of drifting clouds, and every row is a Shop card in its section's colour with the same feathers drifting across it (Kit.face).
-- 2026-12-22, evening (owner: "keep it more simple and traditional for the animated backgrounds"): the figures that ran
-- through the rows crossed their sliders and are gone; each section's rows wear a small faint sign of their own.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local SettingsConfig = require(Config:WaitForChild("SettingsConfig"))
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local UIText = require(script.Parent:WaitForChild("UIText"))

local SettingsScreen = {}
SettingsScreen.Window = { Look = "TSR" }

local C = UITheme.Colors
local hex = Color3.fromHex
local ON, OFF = UITheme.Gradients.Lime, UITheme.Gradients.Red
-- a section's icon, its rows' colour (the Shop's own card colours) and the sign that drifts across them
local SECTION = {
	Codes = { Face = { hex("#FFC83A"), hex("#F2560B") }, Sign = "pat_star" }, -- no settings: see codes
	Sound = { Icon = "icon_sound", Face = { hex("#8AE8FF"), hex("#2C68F5") }, Sign = "pat_tune" },
	Pets = { Icon = "icon_pets", Face = { hex("#FF74DA"), hex("#7A2BFF") }, Sign = "pat_paw" },
	Cutscenes = { Icon = "icon_star", Face = { hex("#FFE55C"), hex("#FF8F1F") }, Sign = "pat_star" },
	Flying = { Icon = "icon_wings", Face = { hex("#7EF7E4"), hex("#0E8FB0") }, Sign = "vfx_feather" },
	Screen = { Icon = "icon_settings", Face = { hex("#A4FF6E"), hex("#10AE5A") }, Sign = "pat_star" },
	["Wing Effects"] = { Icon = "icon_wingpower", Face = { hex("#FFB85C"), hex("#FF4763") }, Sign = "vfx_feather" }, -- no settings: see effects()
}
local PANEL = ColorSequence.new({ ColorSequenceKeypoint.new(0, hex("#C79BFF")), ColorSequenceKeypoint.new(0.45, hex("#8E4BF0")), ColorSequenceKeypoint.new(1, hex("#4A35D8")) })
local LOOSE = { { 0.035, 0.2, 0.15, 20 }, { 0.47, 0.06, 0.12, 60 }, { 0.93, 0.12, 0.17, -30 }, { 0.97, 0.56, 0.15, 10 }, { 0.02, 0.66, 0.16, -50 }, { 0.33, 0.95, 0.13, 30 }, { 0.74, 0.95, 0.15, -10 } }

-- what a code gave (HubServer's Opened), in one line
local function gave(opened)
	local out = {}
	for _, g in opened do
		table.insert(out, if g.Stardust then "+$" .. UITheme.fmtShort(g.Stardust) elseif g.Kind == "Snow" then "+" .. g.Count .. " Snowflakes"
			else (if g.Kind == "Money" then "2x Money " elseif g.Kind == "Train" then "2x Training " else "2x Luck ") .. g.Minutes .. " min")
	end
	return table.concat(out, ", ") .. "!"
end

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
	local _, fitCanvas = Kit.list(scroll)
	-- Day 16: 76 px phone rows, so the slider and the switch are full 46 px touch targets (they were 43 and 33)
	local rowPx = math.max(d.H * 0.155, if d.Touch then 76 else 40)
	local headPx = rowPx * 0.62
	local setters = {}
	local order = 0

	-- the window's face, behind the list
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
	end

	-- show the change at once (volume, pets, effects follow ClientState.Settings); the server's answer overwrites it
	local function preview(key, v)
		state.Settings[key] = v
		state.Signals.SettingsChanged:Fire(state.Settings)
	end
	local function save(key, v)
		local send = { [key] = v }
		if key == "LowEffects" then -- the player's own choice stays: it never comes on by itself again (PerformanceMode)
			state.Settings.PerfBy, send.PerfBy = "Player", "Player"
		elseif key == "ReducedMotion" then
			state.MotionChosen = true -- from now on his word goes before Roblox's own setting (ClientBootstrap)
		end
		preview(key, v)
		Kit.HubAction("SetSettings", send)
	end

	local function heading(section)
		order += 1
		local ar = d.W / headPx
		local head = Kit.row(scroll, "Head_" .. section, ar, order)
		UITheme.icon(head, SECTION[section].Icon, { Name = "Icon", Size = UDim2.fromScale(0.86 / ar, 0.86), Position = UDim2.fromScale(0.015 + 0.5 / ar, 0.52), ZIndex = head.ZIndex + 1 })
		Kit.text(head, { Name = "Title", Text = section, Rect = { 0.015 + 1.1 / ar + 0.2, 0.52, 0.4, 0.76 }, XAlign = Enum.TextXAlignment.Left, Stroke = 0.12 })
	end
	local function entry(section, name, text, hint)
		order += 1
		local look = SECTION[section]
		local row = Kit.row(scroll, name, d.W / rowPx, order)
		local card, art = Kit.face(row, { 0.5, 0.5, 0.97, 0.88 }, look.Face, 0.97 * d.W, 0.88 * rowPx, nil, nil, 0.2, rowPx * 0.9)
		art.Pattern.Image = UITheme.asset(look.Sign) or art.Pattern.Image
		local z = card.ZIndex + 2
		Kit.text(card, { Name = "Name", Text = text, Rect = { 0.225, 0.36, 0.4, 0.42 }, XAlign = Enum.TextXAlignment.Left, ZIndex = z })
		return card, z, Kit.text(card, { Name = "Hint", Text = hint, Color = C.Silver, Rect = { 0.225, 0.74, 0.4, 0.28 }, XAlign = Enum.TextXAlignment.Left, ZIndex = z, Stroke = 0.08 })
	end
	local switchH = if d.Touch then 0.72 else 0.66
	local switchW = switchH * 0.88 * rowPx * 2.15 / (0.97 * d.W)
	local SWITCH = { 0.972 - switchW / 2, 0.5, switchW, switchH }

	-- the codes (owner, 2027-01-02: "a small code box in settings, have the codes in the description"), on top: a phone's keyboard covers what is
	-- below. The server knows the codes and what they give (Core/CodesConfig); its answer stands under the word
	do
		local card, z, hint = entry("Codes", "Codes", "Codes", "See the game's description")
		local box = Kit.textBox(card, { 0.6, 0.5, 0.36, 0.72 }, "Type a code", z)
		local function answer(text, good)
			hint.Text, hint.TextColor3 = text, if good then hex("#D9FFB0") else C.White
		end
		local function send()
			if box.Text == "" then
				return
			end
			local code = string.sub((string.gsub(box.Text, "[^%w]", "")), 1, 24)
			if code == "" then
				answer("Not a code")
			else
				Kit.HubAction("UseCode", { Code = code })
			end
		end
		box.FocusLost:Connect(function(enter)
			if enter then
				send()
			end
		end)
		UITheme.candyButton(card, { Name = "Claim", Text = "Claim!", Kind = "Lime", TSR = true, Size = UDim2.fromScale(0.17, 0.72), Position = UDim2.fromScale(0.885, 0.5), ZIndex = z, OnActivated = send })
		bag.add(state.Signals.HubActionResult:Connect(function(action, ok, info)
			if action ~= "UseCode" then
				return
			end
			answer(if ok then "Done!" else UIText.reason(info) or "Try again!", ok)
			if ok then
				box.Text = ""
				Kit.Toast("Reward", { Text = gave(info.Opened) })
			end
		end))
	end
	if Players.LocalPlayer.UserId == game.CreatorId then -- the maker's own (UI/AdminScreen)
		local card, z = entry("Cutscenes", "Admin", "Admin Panel", "Only you have this")
		UITheme.candyButton(card, { Name = "Open", Text = "Open", Kind = "Lime", TSR = true, Size = UDim2.fromScale(0.2, 0.7), Position = UDim2.fromScale(0.86, 0.5), ZIndex = z, OnActivated = function()
			Kit.Open("Admin")
		end })
	end
	for _, section in SettingsConfig.Sections do
		heading(section)
		for _, def in SettingsConfig.List do
			if def.Section == section then
				local card, z = entry(section, def.Key, def.Text, def.Hint)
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
					local set = switch(card, SWITCH, z, isOn(def, value), function(on)
						save(key, if key == "HudMode" then (if on then "Dynamic" else "Standard") else on)
					end)
					setters[key] = function(v)
						set(isOn(def, v))
					end
				end
			end
		end
	end

	-- the effects on the wings, which the levels of the training open: a switch for each, a lock where one is still closed
	do
		local lp = Players.LocalPlayer
		local rows = {}
		local function effects()
			local total = WorkshopConfig.Total(WorkshopConfig.Levels(lp:GetAttribute("Workshop")))
			local off = string.split(tostring(lp:GetAttribute("WorkshopFxOff") or ""), ",")
			for _, e in WorkshopConfig.Effects do
				local r, open = rows[e.Id], total >= e.At
				r.Card.Switch.Visible, r.Lock.Visible = open, not open
				r.Set(open and not table.find(off, e.Id))
				r.Hint.Text = if open then e.Hint else "Train more to get it"
			end
		end
		heading("Wing Effects")
		for _, e in WorkshopConfig.Effects do
			local card, z, hint = entry("Wing Effects", e.Id, e.Name, e.Hint)
			rows[e.Id] = { Card = card, Hint = hint, Set = switch(card, SWITCH, z, false, function(on)
				Kit.HubAction("WorkshopFx", { Id = e.Id, On = on })
			end), Lock = UITheme.icon(card, "icon_lock", { Name = "Lock", Size = UDim2.fromScale(switchW, switchH), Position = UDim2.fromScale(SWITCH[1], 0.5), ZIndex = z }) }
		end
		Kit.watch(bag, nil, { "Workshop", "WorkshopFxOff" }, effects)
		bag.add(state.Signals.HubActionResult:Connect(function(action, ok)
			if action == "WorkshopFx" and not ok then
				effects() -- refused: the switch goes back
			end
		end))
		effects()
		local trails = state.Profile.Trails
		if type(trails) == "table" and trails.Snow ~= nil then -- Frostfall's: his for good, while the sleigh with its own switch goes
			local card, z = entry("Wing Effects", "SnowTrail", "Snow Trail", "Snow falls off your wings")
			local set = switch(card, SWITCH, z, trails.Snow, function(on)
				Kit.HubAction("FrostTrail", { On = on })
			end)
			Kit.watch(bag, nil, { "SnowTrail" }, function()
				set(lp:GetAttribute("SnowTrail") == true)
			end)
		end
	end

	bag.add(state.Signals.SettingsChanged:Connect(function(s)
		for key, set in setters do
			set(s[key])
		end
	end))
	fitCanvas()
	return bag.clear
end

return SettingsScreen
