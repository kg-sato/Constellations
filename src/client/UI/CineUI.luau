--!nocheck
-- CineUI (Day 12, docs/DAY12_PLAN.md B.2 / B.3): the 2D layer of Cinematics. ScreenGui "CineUI" (DisplayOrder 50: over
-- the windows and the letterbox).
--   Title(o)    top centre: o.Line1 slams in from 1.6x, o.Line2 under it, then o.Chips (strings) pop in one by one;
--               o.Pair = two colours for Line1's gradient (gold by default)
--   HideTitle() fades it
--   Pop(data, opts) the gift / daily / chest pop: data.Title, data.Icon, data.Tiles = { { Icon, Text, Color } }.
--               Yields until it is gone. A tap goes straight to the tiles. opts.Calm: no shake, burst or flight.
--   Burst(at, color, many) a UI celebration: tint, a growing ring and falling paper (Reduced Motion: none)
-- Scale-only layout; text sizes come from UITheme.label (MinTextSize 12).
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local Impact = require(script.Parent:WaitForChild("Impact"))

local CineUI = {}

local C = UITheme.Colors
local hex = Color3.fromHex
local CENTER = Vector2.new(0.5, 0.5)
local GOLD = { hex("#FFF27A"), hex("#FFB52E") }

local gui: ScreenGui? = nil
local State = nil
local title = nil
local titleToken = 0

local function tween(o, t, props, style, dir, delay)
	local tw = TweenService:Create(o, TweenInfo.new(t, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out, 0, false, delay or 0), props)
	tw:Play()
	return tw
end

local function sfx(key, opts)
	if State then
		State.PlaySfx(key, opts)
	end
end

-- fade a gui and everything in it (icons can be an ImageLabel or a frame holding a fallback glyph)
local function fadeAll(g, t)
	for _, d in { g, unpack(g:GetDescendants()) } do
		if d:IsA("ImageLabel") or d:IsA("ImageButton") then
			tween(d, t, { ImageTransparency = 1 })
		elseif d:IsA("TextLabel") or d:IsA("TextButton") then
			tween(d, t, { TextTransparency = 1 })
		elseif d:IsA("UIStroke") then
			tween(d, t, { Transparency = 1 })
		end
		if d:IsA("GuiObject") and d.BackgroundTransparency < 1 then
			tween(d, t, { BackgroundTransparency = 1 })
		end
	end
end

local function words(parent, name, text, pos, size, pair, z, stroke)
	local l = UITheme.label(parent, { Name = name, Text = text, Position = pos, Size = size, ZIndex = z, Stroke = stroke or 0.13 })
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new(pair[1], pair[2])
	g.Parent = l
	return l
end

function CineUI.Mount(playerGui, state)
	State = state
	if gui and gui.Parent then
		return gui
	end
	local g = Instance.new("ScreenGui")
	g.Name = "CineUI"
	g.ResetOnSpawn = false
	g.IgnoreGuiInset = true
	g.DisplayOrder = 50
	g.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	g.Parent = playerGui
	gui = g
	return g
end

local function reduced()
	return State ~= nil and State.Settings.ReducedMotion == true
end

------------------------------------------------------------------------------------------------------------ title

function CineUI.HideTitle()
	titleToken += 1
	local t = title
	title = nil
	if t and t.Parent then
		for _, d in t:GetDescendants() do
			if d:IsA("TextLabel") then
				tween(d, 0.25, { TextTransparency = 1 })
			elseif d:IsA("UIStroke") then
				tween(d, 0.25, { Transparency = 1 })
			elseif d:IsA("ImageLabel") then
				tween(d, 0.25, { ImageTransparency = 1 })
			elseif d:IsA("Frame") and d.BackgroundTransparency < 1 then
				tween(d, 0.25, { BackgroundTransparency = 1 })
			end
		end
		task.delay(0.3, function()
			t:Destroy()
		end)
	end
end

-- o: Line1, Line2, Pair, Chips = { string }, ChipColor
function CineUI.Title(o)
	if not gui then
		return
	end
	CineUI.HideTitle()
	titleToken += 1
	local tok = titleToken
	local root = Instance.new("Frame")
	root.Name = "Title"
	root.BackgroundTransparency = 1
	root.AnchorPoint = Vector2.new(0.5, 0)
	root.Position = UDim2.fromScale(0.5, 0.115)
	root.Size = UDim2.fromScale(0.8, 0.26)
	root.ZIndex = 5
	root.Parent = gui
	title = root
	local l1 = words(root, "Line1", o.Line1 or "", UDim2.fromScale(0.5, 0.2), UDim2.fromScale(1, 0.4), o.Pair or GOLD, 7, 0.12)
	UITheme.pop(l1, if reduced() then 1 else 1.6, 0.28)
	if o.Line2 and o.Line2 ~= "" then
		local l2 = UITheme.label(root, { Name = "Line2", Text = o.Line2, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.8, 0.2), ZIndex = 7, Stroke = 0.14 })
		l2.TextTransparency = 1
		tween(l2, 0.25, { TextTransparency = 0 }, nil, nil, 0.12)
	end
	local chips = o.Chips or {}
	local n = #chips
	for i, text in chips do
		task.delay(0.3 + 0.2 * (i - 1), function()
			if titleToken ~= tok or not root.Parent then
				return
			end
			local w = math.min(0.32, 0.92 / math.max(n, 1))
			local x = 0.5 + (i - (n + 1) / 2) * (w + 0.02)
			local chip = UITheme.frame(root, { Name = "Chip" .. i, Color = C.Charcoal, Transparency = 0.25, ZIndex = 6 })
			chip.AnchorPoint = CENTER
			chip.Position = UDim2.fromScale(x, 0.83)
			chip.Size = UDim2.fromScale(w, 0.2)
			UITheme.corner(chip, 0.5)
			UITheme.stroke(chip, 0.06, o.ChipColor or GOLD[2], Enum.ApplyStrokeMode.Border)
			UITheme.label(chip, { Name = "Text", Text = text, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.9, 0.78), ZIndex = 7, Stroke = 0.12 })
			UITheme.pop(chip, 0.5, 0.25)
			sfx("RevealPop", { Volume = 0.35, Pitch = 1 + 0.08 * i })
		end)
	end
end

------------------------------------------------------------------------------------------------------------ bursts

-- a UI celebration at `at` (UDim2): tint, a ring and falling paper
function CineUI.Burst(at, color, many)
	if not gui or reduced() then
		return
	end
	local tint = UITheme.frame(gui, { Name = "Tint", Color = color, Transparency = 0.8, ZIndex = 1, Size = UDim2.fromScale(1.2, 1.2) })
	tint.AnchorPoint = CENTER
	tint.Position = UDim2.fromScale(0.5, 0.5)
	tween(tint, 0.5, { BackgroundTransparency = 1 })
	task.delay(0.55, function()
		tint:Destroy()
	end)
	local ringId = UITheme.image("vfx_ring_hd") or UITheme.image("vfx_ring")
	if ringId then
		for k = 1, 2 do
			local r = Instance.new("ImageLabel")
			r.Name = "Ring"
			r.AnchorPoint = CENTER
			r.BackgroundTransparency = 1
			r.Image = ringId
			r.ImageColor3 = if k == 1 then C.White else color
			r.SizeConstraint = Enum.SizeConstraint.RelativeYY
			r.Size = UDim2.fromScale(0.15, 0.15)
			r.Position = at
			r.ZIndex = 3
			r.Parent = gui
			tween(r, 0.5 + 0.15 * k, { Size = UDim2.fromScale(0.9 + 0.5 * k, 0.9 + 0.5 * k), ImageTransparency = 1 }, nil, nil, 0.07 * (k - 1))
			task.delay(0.8, function()
				r:Destroy()
			end)
		end
	end
	local paper = UITheme.image("vfx_confetti_fb")
	local rng = Random.new()
	local tones = { hex("#57FF5C"), hex("#FFE033"), hex("#4FE0FF"), hex("#FF6BD6"), color }
	for i = 1, math.min(many or 24, 34) do
		local s = rng:NextNumber(0.022, 0.036)
		local p
		if paper then -- one random cell of the confetti sheet (1024 px, 4x4)
			p = Instance.new("ImageLabel")
			p.BackgroundTransparency = 1
			p.Image = paper
			p.ImageRectSize = Vector2.new(256, 256)
			local cell = rng:NextInteger(0, 15)
			p.ImageRectOffset = Vector2.new(cell % 4 * 256, cell // 4 * 256)
			p.ImageColor3 = tones[i % #tones + 1]
			p.Size = UDim2.fromScale(s, s)
			p.ZIndex = 4
			p.Parent = gui
		else
			p = UITheme.frame(gui, { Name = "Paper", Color = tones[i % #tones + 1], Size = UDim2.fromScale(s * 0.6, s * 0.35), ZIndex = 4 })
		end
		p.Name = "Paper"
		p.AnchorPoint = CENTER
		p.SizeConstraint = Enum.SizeConstraint.RelativeYY
		local a = rng:NextNumber(0, math.pi * 2)
		local r0 = rng:NextNumber(0.08, 0.3)
		p.Position = at
		p.Rotation = rng:NextInteger(0, 180)
		local mid = at + UDim2.fromScale(math.cos(a) * r0 * 0.6, math.sin(a) * r0 - 0.1)
		local dur = rng:NextNumber(0.9, 1.5)
		tween(p, 0.35, { Position = mid }, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		local fall = { Position = mid + UDim2.fromScale(rng:NextNumber(-0.05, 0.05), rng:NextNumber(0.35, 0.6)), Rotation = p.Rotation + rng:NextInteger(-300, 300) }
		if p:IsA("ImageLabel") then
			fall.ImageTransparency = 1
		else
			fall.BackgroundTransparency = 1
		end
		tween(p, dur, fall, Enum.EasingStyle.Sine, Enum.EasingDirection.In, 0.35)
		task.delay(dur + 0.4, function()
			p:Destroy()
		end)
	end
end

------------------------------------------------------------------------------------------------------------ pop

local function tileCard(parent, t, i, n, z)
	local w = math.min(0.22, 0.9 / n)
	local x = 0.5 + (i - (n + 1) / 2) * (w + 0.015)
	local card = UITheme.frame(parent, { Name = "Tile" .. i, Color = t.Color or GOLD[2], ZIndex = z })
	card.AnchorPoint = CENTER
	card.Position = UDim2.fromScale(x, 0.72)
	card.Size = UDim2.fromScale(w, 0.13)
	UITheme.gradient(card, { UITheme.shade(t.Color or GOLD[2], 0.15), UITheme.shade(t.Color or GOLD[2], -0.2) }, 90)
	UITheme.corner(card, 0.18)
	UITheme.stroke(card, 0.05, C.Black, Enum.ApplyStrokeMode.Border)
	local ic = UITheme.icon(card, t.Icon or "icon_star", { Name = "Icon", Size = UDim2.fromScale(0.3, 0.8), Position = UDim2.fromScale(0.18, 0.5), ZIndex = z + 1 })
	if ic then
		ic.SizeConstraint = Enum.SizeConstraint.RelativeYY
		ic.Size = UDim2.fromScale(0.8, 0.8)
	end
	UITheme.label(card, { Name = "Text", Text = t.Text or "", Position = UDim2.fromScale(0.62, 0.5), Size = UDim2.fromScale(0.7, 0.7), ZIndex = z + 1, Stroke = 0.12 })
	return card
end

-- data: Title, Icon, Tiles; opts: Calm, Alive (fn -> bool)
function CineUI.Pop(data, opts)
	if not gui then
		return
	end
	opts = opts or {}
	local calm = opts.Calm == true or reduced()
	local tiles = data.Tiles or {}
	local root = Instance.new("Frame")
	root.Name = "Pop"
	root.BackgroundTransparency = 1
	root.Size = UDim2.fromScale(1, 1)
	root.ZIndex = 10
	root.Parent = gui
	local dim = Instance.new("TextButton")
	dim.Name = "Dim"
	dim.Text = ""
	dim.AutoButtonColor = false
	dim.BackgroundColor3 = C.Black
	dim.BackgroundTransparency = 1
	dim.Size = UDim2.fromScale(1, 1)
	dim.ZIndex = 10
	dim.Parent = root
	tween(dim, 0.2, { BackgroundTransparency = 0.65 })
	local tapped = false
	dim.Activated:Connect(function()
		tapped = true
	end)
	local function alive()
		return root.Parent ~= nil and (not opts.Alive or opts.Alive())
	end
	local function hold(s) -- false = tapped: go straight to the tiles
		local t1 = os.clock() + s
		while os.clock() < t1 do
			if tapped or not alive() then
				return false
			end
			task.wait()
		end
		return true
	end

	local head = words(root, "Head", data.Title or "GIFT!", UDim2.fromScale(0.5, 0.27), UDim2.fromScale(0.7, 0.09), GOLD, 12, 0.12)
	UITheme.pop(head, if calm then 1 else 1.5, 0.25)
	local box = UITheme.icon(root, data.Icon or "icon_gift", { Name = "Box", Size = UDim2.fromScale(0.22, 0.22), Position = UDim2.fromScale(0.5, 0.47), ZIndex = 12, Fallback = { Glyph = "🎁", Kind = "Pink" } })
	if box then
		box.SizeConstraint = Enum.SizeConstraint.RelativeYY
		box.AnchorPoint = CENTER
		UITheme.pop(box, 0.3, 0.3)
	end
	local rays = UITheme.rays(root, { Alpha = 0, Size = 0.5, Position = UDim2.fromScale(0.5, 0.47), Spin = 6, ZIndex = 11, Color = GOLD[1] })
	-- the shakes, then the burst
	local full = calm or hold(0.2)
	if full and box and not calm then
		tween(box, 0.08, { Rotation = 8 })
		full = hold(0.18)
		if full then
			tween(box, 0.1, { Rotation = -14, Size = UDim2.fromScale(0.25, 0.25) })
			full = hold(0.17)
		end
	end
	if box then
		tween(box, 0.15, { Rotation = 0, Size = UDim2.fromScale(0.3, 0.3) })
		fadeAll(box, 0.15)
	end
	if rays then
		tween(rays, 0.25, { ImageTransparency = 0.72, Size = UDim2.fromScale(0.85, 0.85) }) -- 1.4 at 0.45 washed the whole screen white
	end
	local color = (tiles[1] and tiles[1].Color) or GOLD[2]
	if not calm then
		CineUI.Burst(UDim2.fromScale(0.5, 0.47), color, 24)
		Impact.Hit(0.55, color)
	end
	sfx("RevealPop", { Volume = 0.6 })
	-- the tiles punch in, at most 4 and "+N MORE"
	local shown = math.min(#tiles, 4)
	local cards = {}
	for i = 1, shown do
		local card = tileCard(root, tiles[i], i, shown + (if #tiles > 4 then 1 else 0), 13)
		table.insert(cards, card)
		UITheme.pop(card, if calm then 1 else 0.4, 0.22)
		sfx("CoinGain", { Volume = 0.45, Pitch = 1 + 0.07 * i })
		if not tapped then
			hold(0.18)
		end
	end
	if #tiles > 4 then
		table.insert(cards, tileCard(root, { Text = "+" .. (#tiles - 4) .. " MORE", Color = C.Charcoal, Icon = "icon_plus" }, shown + 1, shown + 1, 13))
	end
	tapped = false
	hold(if calm then 1.5 else 0.9 + 0.5 * math.max(0, shown - 1))
	-- out: tiles rise and fade
	for _, card in cards do
		tween(card, 0.3, { Position = card.Position - UDim2.fromScale(0, 0.12), BackgroundTransparency = 1 }, Enum.EasingStyle.Back, Enum.EasingDirection.In)
		for _, d in card:GetDescendants() do
			if d:IsA("TextLabel") then
				tween(d, 0.3, { TextTransparency = 1 })
			elseif d:IsA("ImageLabel") then
				tween(d, 0.3, { ImageTransparency = 1 })
			elseif d:IsA("UIStroke") then
				tween(d, 0.3, { Transparency = 1 })
			end
		end
	end
	tween(dim, 0.3, { BackgroundTransparency = 1 })
	fadeAll(head, 0.3) -- the outline too: alone it read as black text
	if rays then
		tween(rays, 0.3, { ImageTransparency = 1 })
	end
	task.wait(0.32)
	root:Destroy()
end

return CineUI
