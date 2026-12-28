--!nocheck
-- CineUI (Day 12, docs/DAY12_PLAN.md B.2 / B.3): the 2D layer of Cinematics. ScreenGui "CineUI" (DisplayOrder 50: over
-- the windows and the letterbox); the reward tiles have "CinePop", the whole picture.
--   Title(o)    top centre: o.Line1 slams in from 1.6x, o.Line2 under it;
--               o.Pair = two colours for Line1's gradient (gold by default); o.Paint = the sculpted letters' paint of
--               Line1 (Sculpt: "gold", "sky", "white", "cash" or a Color3), o.Paint2 of Line2, with a glint over both;
--               o.At, o.Size = another place for it (UDim2, its top middle); o.Beats = { { Text, Paint, After } }: what was won, in
--               the title's own letters side by side under it, each on a beat of its own (After = seconds from the title)
--   HideTitle() fades it
--   Pop(data, opts) the gift / daily / chest pop: data.Title, data.Icon, data.Tiles = { { Icon, Text, Color } }, before a sky of
--               its own (PopScene), opened in one of four ways by turns (PopWays).
--               Yields until it is gone. A tap goes straight to the tiles. opts.Calm: no shake, burst or flight.
--   Burst(at, color, many, into) a UI celebration: a tint and falling paper, a ball of light and clouds in the frame `into`
--               (Reduced Motion: none)
--   Cloud(a, color, sink, light, lightColor) the clouds between two places and the light of a hit, under a film's bars (see there)
--   ZoneTitle(o) the name of a new section, letter by letter (see there)
--   WingStats(st, tier) the three stat cards of new wings (see there)
-- Scale-only layout; text sizes come from UITheme.label (MinTextSize 12).
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local Impact = require(script.Parent:WaitForChild("Impact"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))
local PopScene = require(script.Parent:WaitForChild("PopScene"))
local TierMoments = require(script.Parent:WaitForChild("TierMoments"))

local CineUI = {}

local C = UITheme.Colors
local hex = Color3.fromHex
local CENTER = Vector2.new(0.5, 0.5)
local GOLD = { hex("#FFF27A"), hex("#FFB52E") }
local WHITE = Color3.new(1, 1, 1)

local gui: ScreenGui? = nil
local wide: ScreenGui? = nil -- the whole picture, also beside a phone's camera hole: the reward tiles' sky, which showed the hub round its edges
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

-- The engine holds a text-size limit at 100 px, and the sculpted letters keep to it at whatever scale the label is popped in
-- from. Without the limit they fill their box, as a film's title must.
local function big(l)
	l:FindFirstChildOfClass("UITextSizeConstraint"):Destroy()
	return l
end

local function words(parent, name, text, pos, size, pair, z, stroke)
	local l = big(UITheme.label(parent, { Name = name, Text = text, Position = pos, Size = size, ZIndex = z, Stroke = stroke or 0.13 }))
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
	local w = Instance.new("ScreenGui")
	w.Name, w.ResetOnSpawn, w.DisplayOrder = "CinePop", false, 50
	w.ScreenInsets, w.ZIndexBehavior = Enum.ScreenInsets.None, Enum.ZIndexBehavior.Sibling
	w.Parent = playerGui
	wide = w
	return g
end

local function reduced()
	return State ~= nil and State.Settings.ReducedMotion == true
end

------------------------------------------------------------------------------------------------------------ title

local won = nil -- the reward tiles beside a film's hero (CineUI.Won)

local function shrink(cards) -- the tiles dip and are gone, words and pictures with them
	for i, card in cards do
		local k = card:FindFirstChild("PopScale") or Instance.new("UIScale")
		k.Parent = card
		tween(k, 0.24, { Scale = 0 }, Enum.EasingStyle.Back, Enum.EasingDirection.In, 0.05 * (i - 1))
	end
end

function CineUI.HideTitle()
	titleToken += 1
	local t, column = title, won
	title, won = nil, nil
	if column and column.Parent then
		shrink(column:GetChildren())
		task.delay(0.45, column.Destroy, column)
	end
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

-- o: Line1, Line2, Pair, Beats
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
	root:SetAttribute("AnchorReason", "the title hangs from the picture's upper edge")
	root.Position = o.At or UDim2.fromScale(0.5, 0.1)
	root.Size = o.Size or UDim2.fromScale(0.9, 0.3)
	root.ZIndex = 5
	root.Parent = gui
	title = root
	local l1 = words(root, "Line1", o.Line1 or "", UDim2.fromScale(0.5, 0.25), UDim2.fromScale(1, 0.5), o.Pair or GOLD, 7, 0.12)
	if o.Paint then
		l1:SetAttribute("SculptPaint", o.Paint)
		l1:SetAttribute("SculptGlint", true)
	end
	UITheme.pop(l1, if reduced() then 1 else 1.6, 0.28)
	if o.Line2 and o.Line2 ~= "" then
		local l2 = big(UITheme.label(root, { Name = "Line2", Text = o.Line2, Position = UDim2.fromScale(0.5, 0.61), Size = UDim2.fromScale(0.85, 0.22), ZIndex = 7, Stroke = 0.14 }))
		if o.Paint2 then
			l2:SetAttribute("SculptPaint", o.Paint2)
		end
		l2.TextTransparency = 1
		tween(l2, 0.25, { TextTransparency = 0 }, nil, nil, 0.12)
	end
	local beats, letters, x0 = o.Beats or {}, 0, 0
	for _, b in beats do
		letters += #b.Text + 2
	end
	for i, b in beats do
		local wide = math.min((#b.Text + 2) / letters, 0.6)
		local x = x0 + wide / 2 + (if #beats == 1 then (1 - wide) / 2 else 0)
		x0 += wide
		task.delay(b.After or 0.45 * i, function()
			if titleToken ~= tok or not root.Parent then
				return
			end
			local l = words(root, "Beat" .. i, b.Text, UDim2.fromScale(x, 0.76), UDim2.fromScale(wide - 0.03, 0.46), GOLD, 8, 0.12)
			l:SetAttribute("SculptPaint", b.Paint or "white")
			l:SetAttribute("SculptGlint", true)
			UITheme.pop(l, if reduced() then 1 else 2, 0.26)
			sfx("RevealPop", { Volume = 0.5, Pitch = 0.95 + 0.1 * i })
		end)
	end
end

------------------------------------------------------------------------------------------------------------ a new section's name

-- Cine/HorizonFilm: "New Zone!" and o.Name under it in the paint o.Paint. The letters fly in one after the other from o.From (in
-- screens), and at the end he flies through them: they part and pass the lens. o.In, o.Out = seconds on the clock At is called with.
-- o.Calm (Reduced Motion): they only come and go. It lies in the safe area, clear of a phone's camera hole. -> { At(t), Destroy() }
local LETTER, SPREAD, PASS = 0.26, 0.24, 0.36 -- seconds a letter flies, the last one starts after the first, and all take past the lens
local AHEAD = 0.42 -- how far down the picture the point lies that he flies to

function CineUI.ZoneTitle(o)
	local g = Instance.new("ScreenGui")
	g.Name, g.ResetOnSpawn, g.DisplayOrder = "ZoneTitle", false, 52
	g.ScreenInsets, g.ClipToDeviceSafeArea, g.ZIndexBehavior = Enum.ScreenInsets.DeviceSafeInsets, false, Enum.ZIndexBehavior.Sibling
	g.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	local list = {}
	for i, w in { { "New Zone!", "white", 0.6, 0.5, 0.11, Vector2.new(-o.From.X, -o.From.Y) }, { o.Name, o.Paint, 0.77, 0.88, 0.24, o.From } } do
		local l = big(UITheme.label(g, { Name = "Line" .. i, Text = w[1], Position = UDim2.fromScale(0.5, 3), Size = UDim2.fromScale(w[4], w[5]), ZIndex = 5 + i })) -- out of the picture until its letters are there
		l:SetAttribute("SculptPaint", w[2])
		l:SetAttribute("SculptGlint", true)
		list[i] = { Label = l, Y = w[3], W = w[4], H = w[5], From = w[6], Late = if i == 1 then 0.06 else SPREAD }
	end
	local function letters(w)
		w.Rows = TierMoments.Letters(w.Label)
		for _, r in w.Rows or {} do
			local c = r.C[1]
			r.X, r.Y, r.Size, r.Alpha = c.Position.X.Scale - 0.5, c.Position.Y.Scale - 0.5, {}, {}
			for k, q in r.C do
				r.Size[k], r.Alpha[k] = Vector2.new(q.Size.X.Scale, q.Size.Y.Scale), 1 - q.ImageTransparency
			end
		end
		w.Label.Position = UDim2.fromScale(0.5, w.Y)
	end
	local title = {}
	function title.At(t)
		local out = math.clamp((t - o.Out) / PASS, 0, 1)
		local near = if o.Calm then 1 else 1 / (1 - 0.88 * out * out * (3 - 2 * out)) -- how much nearer to the lens they are
		local seen = if o.Calm then math.clamp((t - o.In) / 0.2, 0, 1) * (1 - out) else math.clamp((7 - near) / 4, 0, 1)
		for i, w in list do
			if not w.Rows then
				letters(w)
			end
			local rows = w.Rows
			if not rows then -- the letters' picture is not here yet: the engine's own text stands where it belongs
				w.Label.TextTransparency = if t < o.In or near > 2 then 1 else 1 - seen
				continue
			end
			for n, r in rows do
				local u = if o.Calm then 1 else math.clamp((t - o.In - w.Late * (n - 1) / math.max(#rows - 1, 1)) / LETTER, 0, 1)
				local far = -(2.3 * (u - 1) ^ 3 + 1.3 * (u - 1) ^ 2) -- 1 = off the picture; a little past its place, and back
				local x = r.X * near + w.From.X * far / w.W
				local y = ((w.Y - AHEAD) * (near - 1) + w.From.Y * far) / w.H + r.Y * near
				local at, turn = UDim2.fromScale(0.5 + x, 0.5 + y), 50 * far * (if (n + i) % 2 == 0 then 1 else -1)
				for k, c in r.C do
					c.Position, c.Rotation = at, turn
					c.Size, c.ImageTransparency = UDim2.fromScale(r.Size[k].X * near, r.Size[k].Y * near), 1 - r.Alpha[k] * seen
				end
			end
		end
	end
	function title.Destroy()
		g:Destroy()
	end
	return title
end

------------------------------------------------------------------------------------------------------------ the stats of new wings

local STAT_ICON = { "icon_speed", "icon_stamina", "icon_wingpower" }
local COLUMN = { UDim2.fromScale(0.8, 0.36), UDim2.fromScale(0.8, 0.555), UDim2.fromScale(0.8, 0.75) } -- right of him, under the title

local function statInfo(tier, worn)
	local a, b, best = WingsConfig.List[worn or tier - 1] or WingsConfig.List[1], WingsConfig.List[tier] or WingsConfig.List[2], WingsConfig.List[#WingsConfig.List]
	return {
		{ Label = "SPEED", From = a.Speed, To = b.Speed, Text = function(v)
			return string.format("%d", math.round(v))
		end },
		-- how far, not how long: a flight takes about as long with any wings since the warp launch (2026-12-25)
		{ Label = "DISTANCE", From = a.Speed * a.StaminaSeconds, To = b.Speed * b.StaminaSeconds, Max = best.Speed * best.StaminaSeconds, Text = function(v)
			return UITheme.fmtShort(v, true)
		end },
		{ Label = "WING POWER", From = a.WingPowerMult, To = b.WingPowerMult, Solo = true, Text = function(v)
			return "x" .. (string.format("%.1f", v):gsub("%.0$", ""))
		end },
	}
end

-- the three stat cards (TSR look: tilted, the icon breaking out of the frame, a fill in the tier's own colours, slow
-- rays behind, sculpted numbers). Own ScreenGui over CineUI, gone with the stage st. deck.show(i, at), deck.count(i, s),
-- deck.dock(i, slot), deck.column(stagger), deck.follow(i, worldFn), deck.streaks(i), deck.slam(i, at), deck.final() = the
-- three in their column with their end numbers at once, deck.hide()
function CineUI.WingStats(st, tier)
	local def = WingsConfig.List[tier] or WingsConfig.List[2]
	local c1, c2 = def.Colors.Primary, def.Colors.Secondary
	local deck = { cards = {} }
	local pg = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	local gui = Instance.new("ScreenGui")
	gui.Name = "CineWingStats"
	gui.ResetOnSpawn, gui.IgnoreGuiInset, gui.DisplayOrder = false, true, 51
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.Parent = pg
	st.own(gui)
	deck.gui = gui
	local raysId, ease = UITheme.image("ui_rays"), TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
	for i, info in statInfo(tier, st.data and st.data.Worn) do
		local holder = UITheme.frame(gui, { Name = "Stat" .. i, Size = UDim2.fromScale(0.26, 0.17), Transparency = 1, ZIndex = 1, Visible = false })
		holder.Rotation = if i == 2 then 3 else -4
		UITheme.aspect(holder, 2.6)
		local scale = Instance.new("UIScale")
		scale.Name = "PopScale"
		scale.Parent = holder
		if raysId then
			local rays = Instance.new("ImageLabel")
			rays.Name = "Rays"
			rays.BackgroundTransparency, rays.Image, rays.ImageColor3, rays.ImageTransparency = 1, raysId, c2, 0.5
			rays.AnchorPoint = Vector2.new(0.5, 0.5)
			rays.Position = UDim2.fromScale(0.1, 0.45)
			rays.SizeConstraint = Enum.SizeConstraint.RelativeYY
			rays.Size = UDim2.fromScale(2.3, 2.3)
			rays.ZIndex = 1
			rays.Parent = holder
			if not st.calm then
				TweenService:Create(rays, TweenInfo.new(9, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1), { Rotation = 360 }):Play()
			end
		end
		local card = UITheme.frame(holder, { Name = "Card", ZIndex = 2 })
		UITheme.corner(card, 0.22)
		UITheme.gradient(card, { UITheme.shade(c1, -0.45), UITheme.shade(c2, -0.62) }, 100) -- until the picture is there
		-- the sky these wings are for goes by inside the card (as on their card in the wing shop); the shade keeps the writing clear
		TierScene.Mount(card, "Section" .. math.clamp(tier, 1, 16), { Group = true, Corner = 0.22, Level = 3, Focus = CENTER, ZIndex = 0 })
		WindowScene.Veil(card, UITheme.shade(c1, -0.72), 0.22, 0, { 0, 0.9, 0.3, 0.62, 0.45, 0.3, 1, 0.24 })
		UITheme.stroke(card, 0.05, UITheme.shade(c2, 0.3), Enum.ApplyStrokeMode.Border)
		local iconId = UITheme.asset(STAT_ICON[i])
		if iconId then
			local ic = Instance.new("ImageLabel")
			ic.Name = "Icon"
			ic.BackgroundTransparency, ic.Image = 1, iconId
			ic.AnchorPoint = Vector2.new(0.5, 0.5)
			ic.Position = UDim2.fromScale(0.1, 0.45)
			ic.SizeConstraint = Enum.SizeConstraint.RelativeYY
			ic.Size = UDim2.fromScale(1.25, 1.25)
			ic.ZIndex = 4
			ic.Parent = card
		end
		big(UITheme.label(card, { Name = "Label", Text = info.Label, Position = UDim2.fromScale(0.665, 0.24), Size = UDim2.fromScale(0.6, 0.3), Color = UITheme.shade(c2, 0.55), ZIndex = 4, Stroke = 0.14 }))
		local value = big(UITheme.label(card, { Name = "Value", Text = info.Text(if info.Solo then info.To else info.From), Position = UDim2.fromScale(0.665, if info.Max then 0.58 else 0.64),
			Size = UDim2.fromScale(0.61, if info.Max then 0.38 else 0.46), ZIndex = 4, Stroke = 0.15 }))
		local g = Instance.new("UIGradient")
		g.Rotation, g.Color = 90, ColorSequence.new(WHITE, UITheme.shade(c2, 0.2))
		g.Parent = value
		local fill = nil
		if info.Max then
			local track = UITheme.frame(card, { Name = "Bar", Position = UDim2.fromScale(0.665, 0.87), Size = UDim2.fromScale(0.58, 0.12), Color = UITheme.Colors.CharcoalDeep, ZIndex = 4 })
			UITheme.corner(track, 0.5)
			fill = UITheme.frame(track, { Name = "Fill", Anchor = Vector2.new(0, 0.5), AnchorReason = "the bar fills from the left",
				Position = UDim2.fromScale(0, 0.5), Size = UDim2.fromScale(info.From / info.Max, 1), ZIndex = 5 })
			UITheme.corner(fill, 0.5)
			UITheme.gradient(fill, { c1, c2 }, 0)
		end
		deck.cards[i] = { holder = holder, scale = scale, value = value, fill = fill, info = info }
	end
	for i = -1, #STAT_ICON do -- a picture loads only once it is drawn, and a card has a second of its own: a speck of each, now
		local im = Instance.new("ImageLabel")
		im.Name, im.BackgroundTransparency, im.ImageTransparency = "Warm", 1, 0.98
		im.Image = (if i == -1 then UITheme.image(string.format("zone_sky_%02d", math.clamp(tier, 1, 16))) elseif i == 0 then raysId else UITheme.asset(STAT_ICON[i])) or ""
		im.AnchorPoint, im.Position, im.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.02, 0.05), UDim2.fromScale(0.004, 0.004)
		im.Parent = gui
	end

	function deck.final()
		for i, c in deck.cards do
			local info = c.info
			c.free = true
			c.value.Text = if info.Solo then info.Text(info.To) else info.Text(info.From) .. " > " .. info.Text(info.To)
			if c.fill then
				c.fill.Size = UDim2.fromScale(math.clamp(info.To / info.Max, 0, 1), 1)
			end
			c.holder.Position, c.holder.Visible = COLUMN[i], true
			c.scale.Scale = 1
		end
	end
	function deck.show(i, at, from)
		local c = deck.cards[i]
		c.holder.Position, c.holder.Visible = at or COLUMN[i], true
		UITheme.pop(c.holder, from or 0.35, 0.32)
		st.sfx("RevealPop", { Volume = 0.4, Pitch = 0.95 + 0.1 * i })
	end
	-- the card comes in by itself, so that no two films bring it the same way: from "Left", "Right", "Top" or "Bottom" it flies in and
	-- swings out, "Drop" falls and bounces, "Float" rises slowly from under the picture; turn = the degrees it ends at
	function deck.enter(i, at, how, sec, turn)
		local c = deck.cards[i]
		at, turn = at or COLUMN[i], turn or c.holder.Rotation
		c.free, c.scale.Scale, c.holder.Visible = true, 1, true
		if st.calm then
			c.holder.Position, c.holder.Rotation = at, turn
			return
		end
		local off = if how == "Left" then UDim2.fromScale(-1.1, 0) elseif how == "Right" then UDim2.fromScale(1.1, 0) elseif how == "Bottom" or how == "Float" then UDim2.fromScale(0, 1.1) else UDim2.fromScale(0, -1.1)
		local style = if how == "Drop" then Enum.EasingStyle.Bounce elseif how == "Float" then Enum.EasingStyle.Quint else Enum.EasingStyle.Back
		c.holder.Position, c.holder.Rotation = at + off, turn + (if how == "Left" then -18 elseif how == "Right" then 18 else 10)
		TweenService:Create(c.holder, TweenInfo.new(sec or (if how == "Float" then 1.3 elseif how == "Drop" then 0.7 else 0.42), style, Enum.EasingDirection.Out), { Position = at, Rotation = turn }):Play()
	end
	-- old > new counting up over s seconds (the flight bar fills with it), a tick on each sixth
	function deck.count(i, s)
		local c = deck.cards[i]
		local info = c.info
		task.spawn(function()
			local t0, last = os.clock(), -1
			while c.holder.Parent do
				local u = math.clamp((os.clock() - t0) / s, 0, 1)
				local v = info.From + (info.To - info.From) * (1 - (1 - u) ^ 3)
				c.value.Text = if info.Solo then info.Text(info.To) else info.Text(info.From) .. " > " .. info.Text(v)
				if c.fill then
					c.fill.Size = UDim2.fromScale(math.clamp(v / info.Max, 0, 1), 1)
				end
				local k = math.floor(u * 6)
				if k ~= last and u < 1 then
					last = k
					st.sfx("TimingTick", { Volume = 0.25, Pitch = 1.1 + 0.08 * k })
				end
				if u >= 1 then
					break
				end
				task.wait()
			end
		end)
	end
	-- keep card i beside a moving world point (clamped inside the safe frame) until it docks or lines up
	function deck.follow(i, worldFn)
		local c = deck.cards[i]
		local function place()
			local cam = workspace.CurrentCamera
			local p = worldFn()
			if cam and p then
				local v = cam:WorldToViewportPoint(p)
				local vs = cam.ViewportSize
				c.holder.Position = UDim2.fromScale(math.clamp(v.X / vs.X, 0.16, 0.84), math.clamp(v.Y / vs.Y, 0.24, 0.76))
			end
		end
		place()
		local conn
		conn = RunService.RenderStepped:Connect(function()
			if c.free or not c.holder.Parent then
				conn:Disconnect()
				return
			end
			place()
		end)
		st.own(conn)
	end
	-- the cards shrink away with the title
	function deck.hide()
		for _, c in deck.cards do
			c.free = true
			TweenService:Create(c.scale, TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.In), { Scale = 0 }):Play()
		end
	end
	-- a card that has had its beat waits small at the top right (beat B's wing card sits on the left)
	function deck.dock(i, slot)
		local c = deck.cards[i]
		c.free = true
		TweenService:Create(c.holder, ease, { Position = UDim2.fromScale(0.86, 0.22 + 0.135 * slot) }):Play()
		TweenService:Create(c.scale, ease, { Scale = 0.7 }):Play()
	end
	-- the cards line up in their column
	function deck.column(stagger)
		for i, c in deck.cards do
			c.free = true
			local function go()
				if not c.holder.Parent then
					return
				end
				if not c.holder.Visible then
					deck.show(i)
				end
				TweenService:Create(c.holder, ease, { Position = COLUMN[i], Rotation = if i == 2 then 2 else -3 }):Play()
				TweenService:Create(c.scale, ease, { Scale = 1 }):Play()
			end
			if stagger > 0 then
				task.delay(stagger * (3 - i), go) -- the lowest first, so that none passes over another
			else
				go()
			end
		end
	end
	-- speed lines whip past the card, left to right
	function deck.streaks(i)
		if st.calm then
			return
		end
		local c = deck.cards[i]
		for k = 1, 7 do
			task.delay(0.04 * k, function()
				if not c.holder.Parent then
					return
				end
				local p, dy = c.holder.Position, (k - 4) * 0.028
				local s = UITheme.frame(gui, { Name = "Streak", Size = UDim2.fromScale(0.2, 0.007), Color = if k % 2 == 0 then WHITE else c2, Transparency = 0.1, ZIndex = 3 })
				UITheme.corner(s, 0.5)
				s.Position = p + UDim2.fromScale(-0.24, dy)
				TweenService:Create(s, TweenInfo.new(0.24, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = p + UDim2.fromScale(0.26, dy), BackgroundTransparency = 1 }):Play()
				task.delay(0.26, s.Destroy, s)
			end)
		end
	end
	-- the card drops in from 2.6x and lands with a punch
	function deck.slam(i, at)
		local c = deck.cards[i]
		c.free = true
		c.holder.Position, c.holder.Visible, c.holder.Rotation = at, true, -14
		if st.calm then
			c.scale.Scale, c.holder.Rotation = 1, -4
			return
		end
		c.scale.Scale = 2.6
		TweenService:Create(c.scale, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 1 }):Play()
		TweenService:Create(c.holder, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Rotation = -4 }):Play()
		task.delay(0.15, function()
			if c.holder.Parent then
				UITheme.pop(c.holder, 1.14, 0.22)
			end
		end)
	end
	return deck
end

------------------------------------------------------------------------------------------------------------ bursts

-- a UI celebration at `at` (UDim2): a tint and falling paper behind the scene `into`, light and clouds in it
function CineUI.Burst(at, color, many, into)
	if not wide or reduced() then
		return
	end
	local tint = UITheme.frame(wide, { Name = "Tint", Color = color, Transparency = 0.8, ZIndex = 1, Size = UDim2.fromScale(1.2, 1.2) })
	tint.AnchorPoint = CENTER
	tint.Position = UDim2.fromScale(0.5, 0.5)
	tween(tint, 0.5, { BackgroundTransparency = 1 })
	task.delay(0.55, function()
		tint:Destroy()
	end)
	-- what stood there goes up in a ball of light, and a heap of cloud is thrown out of it
	local light = Instance.new("ImageLabel")
	light.Name, light.BackgroundTransparency, light.Image = "Light", 1, UITheme.image("vfx_burst_fb") or ""
	light.ImageColor3, light.ImageRectSize = hex("#FFEEAA"), Vector2.new(256, 256)
	light.AnchorPoint, light.Position = CENTER, at
	light.SizeConstraint, light.Size = Enum.SizeConstraint.RelativeYY, UDim2.fromScale(1.7, 1.7)
	light.ZIndex = 12
	light.Parent = into
	local t0 = os.clock()
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local i = math.floor((os.clock() - t0) / 0.5 * 16) -- its 16 pictures, 4 by 4, once
		if i > 15 or not light.Parent then
			conn:Disconnect()
			light:Destroy()
		else
			light.ImageRectOffset = Vector2.new(i % 4 * 256, i // 4 * 256)
		end
	end)
	for i = 1, 9 do
		local a, r, w = i * 2.399, 0.16 + 0.13 * math.random(), 0.34 + 0.16 * math.random()
		local c = Instance.new("ImageLabel")
		c.Name, c.BackgroundTransparency, c.Image = "Cloud", 1, UITheme.image(if i % 2 == 0 then "ui_cloud_b" else "ui_cloud_a") or ""
		c.ImageColor3 = ({ hex("#FFF8E2"), hex("#FFE2F0"), hex("#E8E2FF") })[i % 3 + 1]
		c.AnchorPoint, c.Position, c.Rotation = CENTER, at, math.random(-9, 9)
		c.SizeConstraint, c.Size = Enum.SizeConstraint.RelativeYY, UDim2.fromScale(0.25 * w, 0.125 * w)
		c.ZIndex = 12
		c.Parent = into
		local x, y = 0.72 * r * math.cos(a), 0.72 * r * math.sin(a)
		tween(c, 0.42, { Position = at + UDim2.fromScale(x, y), Size = UDim2.fromScale(w, 0.5 * w) }, Enum.EasingStyle.Back)
		task.delay(0.44, function()
			tween(c, 0.6, { Position = at + UDim2.fromScale(1.3 * x, 1.1 * y - 0.02), ImageTransparency = 1 }, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
			task.wait(0.62)
			c:Destroy()
		end)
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
			p.Parent = wide
		else
			p = UITheme.frame(wide, { Name = "Paper", Color = tones[i % #tones + 1], Size = UDim2.fromScale(s * 0.6, s * 0.35), ZIndex = 4 })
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

------------------------------------------------------------------------------------------------------------ clouds of a film

-- What a film flies through on its way to another place: clouds that sweep over the picture and close it, and the short light of
-- a hit. Both lie under the film's black bars (a sheet over the bars made them flash with it).
--   a = how much of the picture the clouds have (0 to 1), color = theirs, sink = the picture goes down through them, so they
--   rise; light = 0 to 1 of lightColor. Reduced Motion: they stand still and only come and go.
local cover = nil

local function buildCover()
	local g = Instance.new("ScreenGui")
	g.Name, g.ResetOnSpawn, g.DisplayOrder = "CineCloud", false, 51 -- the bars and the words of a film are at 52 and 53
	g.ScreenInsets, g.ZIndexBehavior = Enum.ScreenInsets.None, Enum.ZIndexBehavior.Sibling
	local c = { gui = g, puffs = {}, a = 0, leaving = false }
	c.Sheet, c.Light = UITheme.frame(g, { Name = "Sheet" }), UITheme.frame(g, { Name = "Light", ZIndex = 3 })
	for i = 1, 12 do -- spread by odd steps, so that no row or column of them shows; the big ones are near and pass faster
		local w = 0.85 + 0.8 * (i * 0.37 % 1)
		local im = Instance.new("ImageLabel")
		im.Name, im.BackgroundTransparency, im.Image = "Cloud", 1, UITheme.image(if i % 2 == 0 then "ui_cloud_b" else "ui_cloud_a") or ""
		im.AnchorPoint, im.SizeConstraint, im.Size = CENTER, Enum.SizeConstraint.RelativeYY, UDim2.fromScale(w, 0.5 * w)
		im.ZIndex = 2
		im.Parent = g
		c.puffs[i] = { im = im, x = i * 0.618 % 1, y = 0.05 + 0.9 * (i * 0.755 % 1), v = 0.7 + 0.6 * w, white = 0.25 + 0.6 * (i * 0.29 % 1) }
	end
	g.Parent = (gui :: ScreenGui).Parent
	return c
end

function CineUI.Cloud(a, color, sink, light, lightColor)
	if not gui or a <= 0 and light <= 0 then
		if cover then
			cover.gui.Enabled, cover.a = false, 0
		end
		return
	end
	cover = cover or buildCover()
	local c, calm = cover, reduced()
	if a ~= c.a then
		c.a, c.leaving = a, a < c.a
	end
	local way = if calm then 0 elseif c.leaving then 1 - a else a - 1 -- -1 on this side of the picture, 0 over it, 1 past it
	c.Sheet.BackgroundColor3, c.Sheet.BackgroundTransparency = color, 1 - a
	c.Light.BackgroundColor3, c.Light.BackgroundTransparency = lightColor, 1 - light
	for _, q in c.puffs do
		q.im.Visible = a > 0
		q.im.Position = UDim2.fromScale(q.x, q.y + (if sink then -way else way) * q.v)
		q.im.ImageColor3 = color:Lerp(WHITE, q.white)
		q.im.ImageTransparency = if calm then 1 - a else 0
	end
	c.gui.Enabled = true
end

------------------------------------------------------------------------------------------------------------ pop

local function tileCard(parent, t, i, n, z)
	local few = n <= 3
	local w = if few then 0.29 else 0.8 / n -- five stay inside the picture, their icons too
	local x = 0.5 + (i - (n + 1) / 2) * (w + 0.025)
	local color = t.Color or GOLD[2]
	local card = UITheme.frame(parent, { Name = "Tile" .. i, Color = color, ZIndex = z })
	card.AnchorPoint = CENTER
	card.Position = UDim2.fromScale(x, 0.62) -- they take the place of the box they came out of
	card.Size = UDim2.fromScale(w, if few then 0.19 else 0.16)
	card.Rotation = if i % 2 == 0 then 2 else -2
	UITheme.gradient(card, { UITheme.shade(color, 0.3), UITheme.shade(color, -0.3) }, 90) -- until the pictures are there
	UITheme.corner(card, 0.2)
	PopScene.Tile(card, color, t.Icon, 0.2)
	UITheme.stroke(card, 0.05, C.Black, Enum.ApplyStrokeMode.Border)
	local shine = UITheme.frame(card, { Name = "Shine", Color = WHITE, Position = UDim2.fromScale(0.5, 0.2), Size = UDim2.fromScale(0.94, 0.22), Transparency = 0.72, ZIndex = z })
	UITheme.corner(shine, 0.5)
	-- the picture is bigger than the tile and breaks out of it on the left
	local ic = UITheme.icon(card, t.Icon or "icon_gift", { Name = "Icon", Size = UDim2.fromScale(0.3, 0.8), Position = UDim2.fromScale(0.13, 0.46), ZIndex = z + 1 })
	if ic then
		ic.SizeConstraint = Enum.SizeConstraint.RelativeYY
		ic.Size = UDim2.fromScale(1.25, 1.25)
	end
	big(UITheme.label(card, { Name = "Text", Text = t.Text or "", Position = UDim2.fromScale(0.62, 0.5), Size = UDim2.fromScale(0.68, 0.72), ZIndex = z + 1, Stroke = 0.13 }))
	return card
end

-- small pictures thrown into the air that fall with weight and spin: the reward itself, not paper. One loop moves them all.
local function sprayer(root)
	local bits, rng = {}, Random.new()
	local conn = RunService.RenderStepped:Connect(function(dt)
		local cam = workspace.CurrentCamera
		local wide = if cam then cam.ViewportSize.X / math.max(cam.ViewportSize.Y, 1) else 1.78
		for i = #bits, 1, -1 do
			local b = bits[i]
			b.t += dt
			if b.t >= b.life or not b.p.Parent then
				b.p:Destroy()
				table.remove(bits, i)
			else
				b.vy += 2.6 * dt
				b.x += b.vx * dt / wide
				b.y += b.vy * dt
				b.p.Position = UDim2.fromScale(b.x, b.y)
				b.p.Rotation += b.spin * dt
				local k = b.size * math.min(1, (b.life - b.t) / 0.25)
				b.p.Size = UDim2.fromScale(k, k)
			end
		end
	end)
	root.Destroying:Connect(function()
		conn:Disconnect()
	end)
	return function(x, y, icon, n, power, z)
		for _ = 1, n do
			local size = rng:NextNumber(0.05, 0.1)
			local id = UITheme.asset(icon)
			if id then
				local p = Instance.new("ImageLabel")
				p.Name, p.Image, p.BackgroundTransparency, p.ZIndex = "Bit", id, 1, z
				p.AnchorPoint, p.SizeConstraint = CENTER, Enum.SizeConstraint.RelativeYY
				p.Size, p.Position = UDim2.fromScale(size, size), UDim2.fromScale(x, y)
				p.Parent = root
				local a = rng:NextNumber(-1.25, 1.25)
				local v = power * rng:NextNumber(0.55, 1)
				table.insert(bits, { p = p, x = x, y = y, vx = math.sin(a) * v, vy = -math.cos(a) * v, spin = rng:NextNumber(-420, 420), t = 0, life = rng:NextNumber(0.7, 1.15), size = size })
			end
		end
	end
end

local LAND_SOUND = { icon_cash = "CoinGain", icon_potion = "SparkleRise", icon_luck = "SparkleRise", icon_pets = "PetJoy" }

-- What else was in the box, beside the hero of a film: the same tiles land one under the other, step seconds apart (0 = all
-- at once). HideTitle takes them away.
function CineUI.Won(tiles, step)
	if not gui then
		return
	end
	local root = Instance.new("Frame")
	root.Name, root.BackgroundTransparency, root.Size, root.ZIndex = "Won", 1, UDim2.fromScale(1, 1), 5
	root.AnchorPoint, root.Position, root.Parent = CENTER, UDim2.fromScale(0.5, 0.5), gui
	won = root
	local n = math.min(#tiles, 4)
	local pitch = math.min(0.16, 0.48 / n) -- they end above the lower bar
	for i = 1, n do
		task.delay(step * (i - 1), function()
			if won ~= root then
				return
			end
			local card = tileCard(root, tiles[i], i, n, 7)
			card.Position, card.Size = UDim2.fromScale(0.83, 0.41 + pitch * (i - 0.5)), UDim2.fromScale(0.28, 0.87 * pitch)
			UITheme.pop(card, if reduced() then 1 else 1.7, 0.24)
			sfx(LAND_SOUND[tiles[i].Icon or ""] or "PickupChime", { Volume = 0.5, Pitch = 0.95 + 0.07 * i })
			if not reduced() then
				sfx("BodyThud", { Volume = 0.35, Pitch = 1.2 })
			end
		end)
	end
end

-- 2026-12-23, the owner: "The gifts should open a little faster for the small ones but they should have a smoother animation."
-- One movement on one clock instead of a dozen moves with a stop after each: the box falls in, rattles three times while light
-- leaks out, gathers itself and jumps. The jump throws its lid and its bow off in arcs, and the rewards rise out of it to their
-- places. Each part is a row of { second, value, speed } joined so that neither place nor speed ever jumps
-- (python tools/cine_clip.py <tag> real_pop trace measures it).
-- 2026-12-24: this is the first of four ways to open. The others are in PopWays, which also says what TODAY's functions are for:
-- each does like TODAY whatever it does not say itself, and TODAY plays alone should that file be missing.
local FOOT = { { 0, -0.77, 2.7 }, { 0.23, 0, 3.7 }, { 0.275, 0.03, 0 }, { 0.38, 0, 0 }, { 0.65, 0, 0 }, { 0.75, 0.022, 0 }, { 0.82, -0.035, -1.5 }, { 0.925, -0.1, 0 }, { 1.06, -0.01, 0.7 }, { 1.12, 0.01, 0 }, { 1.24, 0, 0 } } -- below the line it stands on, in screen heights
local STRETCH = { { 0, 1.14, 0 }, { 0.17, 1.14, 0 }, { 0.28, 0.68, 0 }, { 0.395, 1.08, 0 }, { 0.455, 0.97, 0 }, { 0.515, 1.12, 0 }, { 0.58, 0.99, 0 }, { 0.64, 1.16, 0 }, { 0.75, 0.66, 0 }, { 0.845, 1.24, 0 }, { 0.975, 0.96, 0 }, { 1.1, 0.9, 0 }, { 1.23, 1, 0 } }
local TURN = { { 0.27, 0, 0 }, { 0.395, 7, 0 }, { 0.515, -10, 0 }, { 0.64, 13, 0 }, { 0.775, -3, 0 }, { 0.9, 0, 0 } }
local GAP = { { 0.32, 0, 0 }, { 0.395, 0.012, 0 }, { 0.455, 0.002, 0 }, { 0.515, 0.018, 0 }, { 0.58, 0.003, 0 }, { 0.64, 0.027, 0 }, { 0.725, 0, 0 } } -- under the lid while it rattles
local BEAMS = { { 0.3, 0.3, 0 }, { 0.395, 0.43, 0 }, { 0.515, 0.56, 0 }, { 0.64, 0.69, 0 }, { 0.77, 0.62, 0 }, { 1.05, 0.85, 0 } } -- the rays' size, and how clear they are
local CLEAR = { { 0.3, 1, 0 }, { 0.395, 0.87, 0 }, { 0.515, 0.8, 0 }, { 0.64, 0.73, 0 }, { 0.77, 0.78, 0 }, { 1.05, 0.82, 0 } }
-- a reward from the moment it leaves the box: below its place, on its way to it, its size
local RISE = { { 0, -0.12, -1.4 }, { 0.16, -0.21, 0 }, { 0.4, 0.012, 0 }, { 0.52, -0.005, 0 }, { 0.64, 0, 0 } }
local ASIDE = { { 0, 0, 0.8 }, { 0.4, 1.02, 0 }, { 0.56, 1, 0 } }
local GROW = { { 0, 0.12, 6 }, { 0.24, 1.08, 0 }, { 0.42, 0.98, 0 }, { 0.56, 1, 0 } }

local function curve(keys, t)
	if t <= keys[1][1] then
		return keys[1][2]
	end
	for i = 2, #keys do
		local a, b = keys[i - 1], keys[i]
		if t < b[1] then
			local d = b[1] - a[1]
			local u = (t - a[1]) / d
			return (1 + 2 * u) * (1 - u) ^ 2 * a[2] + u * (1 - u) ^ 2 * d * a[3] + u * u * (3 - 2 * u) * b[2] - u * u * (1 - u) * d * b[3]
		end
	end
	return keys[#keys][2]
end

local TODAY = { Land = 0.24, Ticks = { 0.33, 0.455, 0.58 }, Off = 0.81 } -- it lands, it rattles, the lid is off
function TODAY.Box(t)
	return 0, curve(FOOT, t), curve(STRETCH, t), 1, curve(TURN, t)
end
function TODAY.Lid(t, piece) -- the bow rattles higher than the lid
	return curve(GAP, t) * (if piece == "Bow" then 1.25 else 1), 0, 0, 0, 0
end
function TODAY.Out(i)
	return 0.82 + 0.085 * (i - 1)
end
function TODAY.Home()
	return 0.37
end
function TODAY.Card(q, i, c, to, lean)
	local aside, tilt = curve(ASIDE, q), (i - (c.all + 1) / 2) * 14
	return to * aside, curve(RISE, q), tilt + (lean - tilt) * aside, curve(GROW, q), q < 0.16
end
function TODAY.Rays(t)
	return curve(BEAMS, t), curve(CLEAR, t)
end

-- the ways take turns, whatever kind of box it is: two in a row never look alike
local popped = math.random(4)
local function nextWay()
	local ok, m = pcall(require, script.Parent:FindFirstChild("PopWays"))
	local ways = if ok then m.Ways else { {} }
	popped += 1
	local n = if RunService:IsStudio() then Players.LocalPlayer:GetAttribute("QAFilmWay") else nil
	return setmetatable(ways[n or popped % #ways + 1] or {}, { __index = TODAY })
end

-- the open box and what flies off it. Size = its frame in screen heights, Foot = its foot under the frame's middle, in frames;
-- Rect = the piece in its picture (x, y, w, h of Of), Way = how it flies: to the right, down (screen heights a second), its fall, its spin
local BOXES = {
	icon_gift = { Image = "rew_gift", Size = Vector2.new(0.234, 0.264), Foot = 0.5, Of = Vector2.new(454, 512), Pieces = {
		{ Name = "Lid", Image = "rew_gift_top", Rect = { 0, 76, 454, 252 }, Way = { 0.62, -1.5, 4.4, 260 } },
		{ Name = "Bow", Image = "rew_gift_bow", Rect = { 56, 0, 346, 248 }, Way = { -0.6, -1.05, 3.3, -230 } },
	} },
	icon_chest = { Image = "rew_chest_wood", Size = Vector2.new(0.26, 0.2526), Foot = 0.5, Of = Vector2.new(512, 497), Pieces = {
		{ Name = "Lid", Image = "rew_lid_wood", Rect = { 0, 0, 512, 256 }, Way = { 0.62, -1.3, 4.4, 260 } },
	} },
}

-- no window shows the lids and the bow, and the first box of a session came in without them: a tiny label keeps each picture in
-- memory, as PopScene does with its own
task.delay(12, function()
	for _, box in BOXES do
		for _, p in { box, unpack(box.Pieces) } do
			local im = Instance.new("ImageLabel")
			im.Name, im.Image, im.ImageTransparency, im.BackgroundTransparency = "Keep", UITheme.asset(p.Image) or "", 0.98, 1
			im.Position, im.Size, im.Parent = UDim2.fromScale(0.001, 0.001), UDim2.fromScale(0.002, 0.002), gui
		end
	end
end)

-- data: Title, Icon, Tiles = { { Icon, Text, Color, Count = a number the money tile counts up to } }; opts: Calm, Alive (fn -> bool).
local function pop(data, opts)
	if not wide then
		return
	end
	opts = opts or {}
	local calm = opts.Calm == true or reduced()
	local tiles = data.Tiles or {}
	local color = (tiles[1] and tiles[1].Color) or GOLD[2]
	local root = Instance.new("Frame")
	root.Name = "Pop"
	root.AnchorPoint, root.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
	root.BackgroundTransparency = 1
	root.Size = UDim2.fromScale(1, 1)
	root.ZIndex = 10
	root.Parent = wide
	local dim = Instance.new("TextButton")
	dim.Name = "Dim"
	dim.AnchorPoint, dim.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
	dim.Text = ""
	dim.AutoButtonColor = false
	dim.BackgroundTransparency = 1
	dim.Size = UDim2.fromScale(1, 1)
	dim.ZIndex = 10
	dim.Parent = root
	-- the hub gives way to an evening sky of the reward's own; it lies beside root, under the burst's paper
	local scene = PopScene.Sky(wide, color)
	PopScene.Light(if calm then 1 else 0.1, true)
	root.Destroying:Connect(scene.Destroy)
	local sky = scene.Frame
	sky.GroupTransparency = 1
	tween(sky, 0.2, { GroupTransparency = 0 }, nil, nil, 0.14) -- the window's own claim burst is seen first
	local tapped = false
	dim.Activated:Connect(function()
		tapped = true
	end)
	local function alive()
		return root.Parent ~= nil and (not opts.Alive or opts.Alive())
	end
	local spray = sprayer(root)
	local MID, GROUND = 0.55, 0.681 -- the box's middle, and the line it stands on; the title stands under the HUD's top row

	local rays = UITheme.rays(root, { Alpha = 0, Size = 0.3, Position = UDim2.fromScale(0.5, MID), Spin = 9, ZIndex = 11, Color = color })
	local icon = data.Icon or "icon_gift"
	local box = BOXES[icon] or { Image = icon, Size = Vector2.new(0.3, 0.3), Foot = 0.4375, Pieces = {} } -- a calendar has no lid: it swells and bursts
	local way = if calm then TODAY else nextWay()
	local OFF, bursts = way.Off, #box.Pieces == 0
	local gone = if bursts then { { OFF, 0, 0 }, { OFF + 0.17, 1, 0 } } else { { OFF + 0.17, 0, 0 }, { OFF + 0.37, 1, 0 } } -- the box makes room for the first reward
	local c = { curve = curve, icon = icon, box = box, half = 0, all = 0 } -- what a way may ask for
	-- where a piece of it is: its middle (screen heights, from the middle of the picture), the box's size then, its turn, how
	-- much of its height is left, how far it is up
	local function seat(t, p)
		local aside, foot, s, k, lean = way.Box(t, c)
		local up, own, fold, hx, hy = 0, 0, 0, 0, 0
		if p.name ~= "Box" then
			up, own, fold, hx, hy = way.Lid(t, p.name, c)
		end
		local w, h, a, b = box.Size.X * s ^ -0.6 * k, box.Size.Y * s * k, math.rad(lean), math.rad(own)
		local x, y = (p.x - hx) * w, (p.y - p.h * fold / 2 - hy) * h -- from its hinge; what folds up keeps its upper edge
		x, y = hx * w + x * math.cos(b) - y * math.sin(b), (hy - box.Foot) * h + x * math.sin(b) + y * math.cos(b) - up
		return aside + x * math.cos(a) - y * math.sin(a), GROUND + foot + x * math.sin(a) + y * math.cos(a), w, h, lean + own, 1 - fold, up
	end
	local specs, throw = { { Name = "Box", Image = box.Image }, unpack(box.Pieces) }, way.Throw and way.Throw[icon] or {}
	for _, p in way.Pieces and way.Pieces[icon] or {} do
		table.insert(specs, p)
	end
	local pieces = {}
	for i, p in specs do
		local im = Instance.new("ImageLabel")
		im.Name, im.BackgroundTransparency, im.Image = p.Name, 1, UITheme.asset(p.Image or tiles[1] and tiles[1].Icon) or ""
		im.AnchorPoint, im.SizeConstraint, im.ZIndex = CENTER, Enum.SizeConstraint.RelativeYY, p.Z or if i == 1 then 13 else 15 -- over the burst's light and clouds
		local q = { im = im, name = p.Name, way = throw[p.Name] or p.Way, x = 0, y = 0, w = 1, h = 1 }
		if p.Rect then -- round its own middle, or it would swing about the box's
			local r, of = p.Rect, p.Of or box.Of
			im.ImageRectOffset, im.ImageRectSize = Vector2.new(r[1], r[2]), Vector2.new(r[3], r[4])
			q.x, q.y, q.w, q.h = (r[1] + r[3] / 2) / of.X - 0.5, (r[2] + r[4] / 2) / of.Y - 0.5, r[3] / of.X, r[4] / of.Y
		elseif p.At then
			q.x, q.y, q.w, q.h = p.At[1], p.At[2], p.Size / box.Size.X, p.Size / box.Size.Y
		end
		if p.Rim then -- it stands in the box: what is below the rim is not seen
			local edge = Instance.new("UIGradient")
			edge.Rotation = 90
			edge.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.499, 0), NumberSequenceKeypoint.new(0.5, 1), NumberSequenceKeypoint.new(1, 1) })
			edge.Parent = im
			q.rim, q.edge = p.Rim, edge
		end
		im.Parent = root
		pieces[i] = q
	end
	-- the tiles wait inside, at most 4 and "+N MORE": built before anything moves, so that none is late
	local shown = math.min(#tiles, 4)
	local all = shown + (if #tiles > 4 then 1 else 0)
	c.all = all
	local cards, homes = {}, {}
	for i = 1, all do
		local t = if i <= shown then tiles[i] else { Text = "+" .. (#tiles - 4) .. " MORE", Color = C.Charcoal, Icon = "icon_plus" }
		local card = tileCard(root, t, i, all, 16)
		local size = Instance.new("UIScale")
		size.Name, size.Parent = "PopScale", card
		cards[i] = card
		homes[i] = { t = t, size = size, at = card.Position, lean = card.Rotation }
	end

	local function show(t)
		local wideness = root.AbsoluteSize.X / math.max(root.AbsoluteSize.Y, 1)
		c.half = wideness / 2
		local bx, by, swell = 0, 0, 1
		for i, p in pieces do
			local q = t - OFF
			local thrown = p.way ~= nil and q > 0 and not calm
			local x, y, w, h, lean, left, up = seat(if thrown then OFF else t, p)
			if thrown then -- it leaves with the speed the jump gave it, and its own flight takes over from that
				local x1, y1, _, _, lean1 = seat(OFF + 0.004, p)
				local from, back = 0.05 * (1 - math.exp(-q / 0.05)), math.exp(-q / 0.09)
				x += p.way[1] * q + ((x1 - x) / 0.004 - p.way[1]) * from
				y += p.way[2] * q + ((y1 - y) / 0.004 - p.way[2]) * from + p.way[3] * q * q / 2
				w, h = box.Size.X + (w - box.Size.X) * back, box.Size.Y + (h - box.Size.Y) * back
				lean += p.way[4] * q + ((lean1 - lean) / 0.004 - p.way[4]) * from
			elseif i == 1 or bursts then
				local u = if calm then 0 else curve(gone, t)
				p.im.ImageTransparency = u
				if i == 1 then
					bx, by, swell = x, y, if bursts then 1 + 0.45 * u else 1
				end
				x, y, w, h = bx + (x - bx) * swell, by + (y - by) * swell, w * swell, h * swell
			end
			p.im.Position, p.im.Rotation = UDim2.fromScale(0.5 + x / wideness, y), lean
			p.im.Size = UDim2.fromScale(w * p.w, h * p.h * left)
			if p.edge then
				p.edge.Offset = Vector2.new(0, (p.rim - p.y + up / h) / p.h + (if thrown then 14 * q else 0)) -- once out of the box, all of it
			end
		end
		for i, o in homes do
			local q = t - way.Out(i)
			cards[i].Visible = q > 0
			if q > 0 then
				local aside, up, lean, size, under = way.Card(q, i, c, o.at.X.Scale - 0.5, o.lean)
				cards[i].ZIndex = if under then 14 else 16 -- it comes up from under the lid
				cards[i].Position, cards[i].Rotation = UDim2.fromScale(0.5 + aside, o.at.Y.Scale + up), lean
				o.size.Scale = size
			end
		end
		if rays then
			local k, clear = way.Rays(t, c)
			rays.Size, rays.ImageTransparency = UDim2.fromScale(k, k), clear
		end
	end

	local head = nil
	local function name()
		head = words(root, "Head", data.Title or "GIFT!", UDim2.fromScale(0.5, 0.29), UDim2.fromScale(0.7, 0.13), GOLD, 15, 0.12) -- over the clouds of the burst
		head:SetAttribute("SculptPaint", "gold")
		UITheme.pop(head, if calm then 1 else 1.5, 0.25)
	end
	local function home(i)
		local o, card = homes[i], cards[i]
		local t = o.t
		sfx(LAND_SOUND[t.Icon or ""] or "PickupChime", { Volume = 0.5, Pitch = 0.95 + 0.07 * i })
		if not calm then
			sfx("BodyThud", { Volume = 0.35, Pitch = 1.2 })
			spray(o.at.X.Scale, o.at.Y.Scale - 0.05, t.Icon or "icon_gift", 5, 1, 12)
		end
		local text = card:FindFirstChild("Text")
		if t.Count and text and not calm then -- the money counts up
			local t0, total = os.clock(), t.Count
			local conn
			conn = RunService.RenderStepped:Connect(function()
				local u = math.min((os.clock() - t0) / 0.6, 1)
				if not card.Parent or u >= 1 then
					conn:Disconnect()
					text.Text = t.Text
				else
					text.Text = "+$" .. UITheme.fmtShort(math.floor(total * (1 - (1 - u) ^ 3)))
				end
			end)
		end
	end
	-- what is heard and seen on the way: { second, what }
	local beats = if way.Beats then way.Beats({ sfx = sfx, light = PopScene.Light }) else {}
	table.insert(beats, { way.Land, function(fast)
		name()
		sfx("BodyThud", { Volume = 0.8 })
		spray(0.5, MID + 0.12, tiles[1] and tiles[1].Icon or "icon_gift", 4, 0.8, 11)
		Impact.Hit(0.3, color)
		if not fast then
			sfx("RiserShort", { Land = OFF - way.Land, Volume = 0.6 })
		end
	end })
	for i, at in way.Ticks do -- each rattle harder, the light leaking out in the reward's colour
		table.insert(beats, { at, function(fast)
			PopScene.Light(0.1 + 0.16 * i)
			if not fast then
				sfx("TimingTick", { Pitch = 0.8 + 0.2 * i, Volume = 0.4 + 0.1 * i })
			end
		end })
	end
	table.insert(beats, { OFF, function()
		PopScene.Light(1)
		CineUI.Burst(UDim2.fromScale(0.5, MID), color, 14, root)
		Impact.Hit(0.7, color)
		for i = 1, math.min(#tiles, 3) do
			spray(0.5, MID, tiles[i].Icon or "icon_gift", if i == 1 then 12 else 6, 1.5, 12)
		end
		sfx("HitMagic", { Volume = 0.31 }) -- (it rings for three seconds: louder, it covers the music)
		sfx("RevealPop", { Volume = 0.6 })
	end })
	local done = way.Out(1) + way.Home(1) -- the last one is in its place
	for i = 1, all do
		local at = way.Out(i) + way.Home(i)
		done = math.max(done, at)
		table.insert(beats, { at, function()
			home(i)
		end })
	end
	table.sort(beats, function(a, b)
		return a[1] < b[1]
	end)

	local over = done + 1.1 + 0.5 * math.max(shown - 1, 0) -- and has been read
	local t, fast, due = 0, false, 1
	if calm then -- nothing flies: the box stands there and gives way to what was in it
		show(10)
		for _, p in pieces do
			tween(p.im, 0.3, { ImageTransparency = 1 })
		end
		name()
		sfx("RevealPop", { Volume = 0.6 })
		for i = 1, all do
			home(i)
		end
		t, over = done, math.max(over, done + 1.5)
	else
		sfx("WhooshLow", { Volume = 0.5 })
	end
	while t < over and alive() do
		if tapped then -- the first tap hurries the box, a later one ends it
			tapped = false
			if t >= done then
				break
			end
			fast = true
		end
		if not calm then
			show(t)
			while beats[due] and t >= beats[due][1] do
				beats[due][2](fast)
				due += 1
			end
		end
		t += math.min(RunService.RenderStepped:Wait(), 0.05) * (if fast and t < done then 5 else 1)
	end
	shrink(cards)
	tween(sky, 0.3, { GroupTransparency = 1 })
	for _, p in pieces do
		tween(p.im, 0.2, { ImageTransparency = 1 })
	end
	if head then
		fadeAll(head, 0.3) -- the outline too: alone it read as black text
	end
	if rays then
		tween(rays, 0.3, { ImageTransparency = 1 })
	end
	task.wait(0.32 + 0.05 * #cards)
	root:Destroy()
end

function CineUI.Pop(data, opts)
	local ok, err = pcall(pop, data, opts)
	if not ok then
		-- its sky and its click catcher must not stay over the game
		local left = wide and wide:FindFirstChild("Pop")
		if left then
			left:Destroy()
		end
		error(err, 0)
	end
end

return CineUI
