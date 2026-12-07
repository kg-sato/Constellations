--!nocheck
-- UITheme v0 (Wave 0 contract; Subagent 5 owns and extends it). "Throw Food For Animals x Steal an Egg" chassis
-- (master prompt Section 4). NEVER rename or change the signature of a v0 function below: only add new ones.
-- Every builder is Scale-only with AnchorPoint (0.5, 0.5) and ScaledSize strokes, so screens pass UIValidate.
--
-- Stroke note: UIStroke.StrokeSizingMode = ScaledSize makes Thickness a fraction of the element's size (1 = 100%).
-- Section 4 "3-4 px" strokes become small fractions (buttons ~0.05-0.08, big panels ~0.008-0.012); tune by screenshot.
-- UIMotion tweens Size (never UIScale) because UIScale mis-scales ScaledSize strokes; press squash = 0.92 (Section 4).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local UITheme = {}

UITheme.Font = Enum.Font.FredokaOne
UITheme.FontFallback = Enum.Font.GothamBlack

local hex = Color3.fromHex
UITheme.Colors = {
	Charcoal = hex("#1A1E29"),
	CharcoalDeep = hex("#151822"),
	CharcoalLight = hex("#262B3A"),
	Black = hex("#000000"),
	White = hex("#FFFFFF"),
	Cash = hex("#4DFF3B"), -- Stardust / income
	Cyan = hex("#33C2FF"), -- Wing Power / speed
	Gold = hex("#FFE033"), -- multipliers / tier crests
	EquippedLime = hex("#5CFF4A"),
	Plum = hex("#3A1D4A"),
	Locked = hex("#181A22"),
	Timing = { hex("#FF4A3D"), hex("#FF9C33"), hex("#FFE438"), hex("#8BF538"), hex("#3CE83C") }, -- bottom -> top
}

-- { top, bottom } vertical gradients
UITheme.Gradients = {
	Lime = { hex("#6BF536"), hex("#34C718") }, -- Buy / Upgrade / Claim / Shop / Equip Best
	Gold = { hex("#FFC928"), hex("#FF9500") }, -- Price / Coin / Robux / Featured
	Sky = { hex("#45C2FF"), hex("#1A86F5") }, -- Index / Details / View Odds / info
	Red = { hex("#FF3B3B"), hex("#CC1818") }, -- Close / Delete / Cancel / alert dot
	Slate = { hex("#5A606E"), hex("#434854") }, -- Equipped / Owned / Max / Disabled
	Purple = { hex("#B66BFF"), hex("#7A2FE0") },
	Orange = { hex("#FFA53D"), hex("#F06A12") },
	Pink = { hex("#FF6FB5"), hex("#E0307F") },
	HeaderBlue = { hex("#359CFF"), hex("#1E7CF5") },
	HeaderCyan = { hex("#3CC8FF"), hex("#1796E6") },
	HeaderMagenta = { hex("#E942CE"), hex("#C624A9") },
	Card = { hex("#8BE8FF"), hex("#E59CFF") },
	Luck = { hex("#B455FF"), hex("#E23FD0") },
}

-- Uploaded via tools/img_upload.py by the coordinator ("" = procedural fallback is used).
UITheme.Images = {
	Stud = "", -- white classic stud tile, used at 6-10% alpha inside dark panels and bar fills
	Stripes = "", -- 45-degree white stripe tile, used at 8-12% alpha on headers
	Gloss = "", -- soft top sheen
}

do
	local ok, PetsConfig = pcall(function()
		return require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
	end)
	UITheme.Rarity = {}
	if ok then
		for name, r in PetsConfig.Rarities do
			UITheme.Rarity[name] = r.Color
		end
	end
end

local CENTER = Vector2.new(0.5, 0.5)

local function apply(inst, props)
	if props then
		for k, v in props do
			inst[k] = v
		end
	end
	return inst
end

-- number formatting: 1234 -> 1.23K, 5.6M, 7.8B, 9.1T
function UITheme.fmt(n)
	n = tonumber(n) or 0
	local a = math.abs(n)
	local units = { { 1e15, "Qa" }, { 1e12, "T" }, { 1e9, "B" }, { 1e6, "M" }, { 1e3, "K" } }
	for _, u in units do
		if a >= u[1] then
			local v = n / u[1]
			return (if math.abs(v) >= 100 then string.format("%.0f", v) elseif math.abs(v) >= 10 then string.format("%.1f", v) else string.format("%.2f", v)) .. u[2]
		end
	end
	return tostring(math.floor(n))
end

-- UIStroke (black, round joins, ScaledSize). Buttons/frames get Border mode; text gets Contextual (glyph outline).
function UITheme.stroke(gui, thickness, color, mode)
	local s = Instance.new("UIStroke")
	s.StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize
	s.Thickness = math.min(thickness or 0.05, 1)
	s.Color = color or UITheme.Colors.Black
	s.LineJoinMode = Enum.LineJoinMode.Round
	if mode then
		s.ApplyStrokeMode = mode
	elseif gui:IsA("TextLabel") or gui:IsA("TextBox") then
		s.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
	else
		s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	end
	s.Parent = gui
	return s
end

function UITheme.corner(gui, scale)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(scale or 0.15, 0)
	c.Parent = gui
	return c
end

-- vertical gradient; gui.BackgroundColor3 becomes white so the gradient shows its true colours
function UITheme.gradient(gui, pair, rotation)
	gui.BackgroundColor3 = UITheme.Colors.White
	local g = Instance.new("UIGradient")
	g.Color = ColorSequence.new(pair[1], pair[2])
	g.Rotation = rotation or 90
	g.Parent = gui
	return g
end

function UITheme.aspect(gui, ratio)
	local a = Instance.new("UIAspectRatioConstraint")
	a.AspectRatio = ratio
	a.Parent = gui
	return a
end

function UITheme.textSize(label, min, max)
	local c = Instance.new("UITextSizeConstraint")
	c.MinTextSize = math.max(12, min or 12)
	c.MaxTextSize = max or 100
	c.Parent = label
	return c
end

-- generic Frame. o: Name, Size, Position, Color, Transparency, ZIndex, LayoutOrder, Anchor, AnchorReason, Visible
function UITheme.frame(parent, o)
	o = o or {}
	local f = Instance.new("Frame")
	f.Name = o.Name or "Frame"
	f.AnchorPoint = o.Anchor or CENTER
	if o.Anchor and o.Anchor ~= CENTER then
		f:SetAttribute("AnchorReason", o.AnchorReason or "edge-anchored")
	end
	f.Size = o.Size or UDim2.fromScale(1, 1)
	f.Position = o.Position or UDim2.fromScale(0.5, 0.5)
	f.BackgroundColor3 = o.Color or UITheme.Colors.Charcoal
	f.BackgroundTransparency = o.Transparency or 0
	f.BorderSizePixel = 0
	f.ZIndex = o.ZIndex or 1
	f.LayoutOrder = o.LayoutOrder or 0
	f.Visible = o.Visible ~= false
	f.Parent = parent
	return f
end

-- FredokaOne label with black outline. o: Name, Text, Size, Position, Color, Stroke (thickness), Font, ZIndex,
-- XAlign, LayoutOrder, Min/Max text size
function UITheme.label(parent, o)
	o = o or {}
	local l = Instance.new("TextLabel")
	l.Name = o.Name or "Label"
	l.AnchorPoint = o.Anchor or CENTER
	if o.Anchor and o.Anchor ~= CENTER then
		l:SetAttribute("AnchorReason", o.AnchorReason or "edge-anchored")
	end
	l.Size = o.Size or UDim2.fromScale(1, 1)
	l.Position = o.Position or UDim2.fromScale(0.5, 0.5)
	l.BackgroundTransparency = 1
	l.Font = o.Font or UITheme.Font
	l.TextWrapped = true -- set before TextScaled (TextWrapped=false after TextScaled disables scaling)
	l.TextScaled = true
	l.Text = o.Text or ""
	l.TextColor3 = o.Color or UITheme.Colors.White
	l.TextXAlignment = o.XAlign or Enum.TextXAlignment.Center
	l.TextYAlignment = Enum.TextYAlignment.Center
	l.ZIndex = o.ZIndex or 2
	l.LayoutOrder = o.LayoutOrder or 0
	UITheme.textSize(l, o.MinText or 12, o.MaxText or 100)
	if o.Stroke ~= false then
		UITheme.stroke(l, o.Stroke or 0.06)
	end
	l.Parent = parent
	return l
end

-- tiled overlay (stud or stripes) at low alpha; skipped when the image is not uploaded yet
function UITheme.tile(gui, image, alpha, tileScale, zIndex)
	if image == nil or image == "" then
		return nil
	end
	local t = Instance.new("ImageLabel")
	t.Name = "Tile"
	t.AnchorPoint = CENTER
	t.Position = UDim2.fromScale(0.5, 0.5)
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.Image = image
	t.ImageTransparency = 1 - (alpha or 0.08)
	t.ScaleType = Enum.ScaleType.Tile
	t.TileSize = UDim2.fromScale(tileScale or 0.08, tileScale or 0.08)
	t.ZIndex = zIndex or gui.ZIndex
	t.Parent = gui
	return t
end

-- soft white top sheen over the top 35% of a button (~20% alpha)
function UITheme.gloss(gui, alpha)
	local g = UITheme.frame(gui, { Name = "Gloss", Size = UDim2.fromScale(0.94, 0.35), Position = UDim2.fromScale(0.5, 0.2), Color = UITheme.Colors.White, Transparency = 1 - (alpha or 0.2), ZIndex = gui.ZIndex + 1 })
	UITheme.corner(g, 0.5)
	local grad = Instance.new("UIGradient")
	grad.Rotation = 90
	grad.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1) })
	grad.Parent = g
	return g
end

-- Candy button. o: Name, Text, Kind ("Lime" | "Gold" | "Sky" | "Red" | "Slate" | any UITheme.Gradients key), Size,
-- Position, ZIndex, LayoutOrder, Stroke, Corner, OnActivated (fn). Returns the TextButton (child "Label").
function UITheme.candyButton(parent, o)
	o = o or {}
	local b = Instance.new("TextButton")
	b.Name = o.Name or "Button"
	b.AnchorPoint = o.Anchor or CENTER
	if o.Anchor and o.Anchor ~= CENTER then
		b:SetAttribute("AnchorReason", o.AnchorReason or "edge-anchored")
	end
	b.Size = o.Size or UDim2.fromScale(0.3, 0.12)
	b.Position = o.Position or UDim2.fromScale(0.5, 0.5)
	b.Text = ""
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.ZIndex = o.ZIndex or 3
	b.LayoutOrder = o.LayoutOrder or 0
	UITheme.gradient(b, UITheme.Gradients[o.Kind or "Lime"] or UITheme.Gradients.Lime, 90)
	UITheme.corner(b, o.Corner or 0.22)
	UITheme.stroke(b, o.Stroke or 0.06, nil, Enum.ApplyStrokeMode.Border)
	UITheme.gloss(b, 0.2)
	UITheme.label(b, { Name = "Label", Text = o.Text or "", Size = UDim2.fromScale(0.86, 0.7), ZIndex = b.ZIndex + 2, Stroke = o.TextStroke or 0.08 })
	b.Parent = parent
	if UITheme.pressFx then
		UITheme.pressFx(b)
	end
	if o.OnActivated then
		b.Activated:Connect(o.OnActivated)
	end
	return b
end

-- Modal chassis panel: charcoal rounded body, thick black stroke, stud micro-texture. o: Name, Size, Position, ZIndex
function UITheme.panel(parent, o)
	o = o or {}
	local p = UITheme.frame(parent, { Name = o.Name or "Panel", Size = o.Size or UDim2.fromScale(0.6, 0.7), Position = o.Position, Color = o.Color or UITheme.Colors.Charcoal, ZIndex = o.ZIndex or 1, Anchor = o.Anchor, AnchorReason = o.AnchorReason, Visible = o.Visible })
	UITheme.corner(p, o.Corner or 0.04)
	UITheme.stroke(p, o.Stroke or 0.01, nil, Enum.ApplyStrokeMode.Border)
	UITheme.tile(p, UITheme.Images.Stud, 0.07, 0.06, p.ZIndex)
	return p
end

-- Striped saturated header strip across the top of a panel. kind: "HeaderBlue" | "HeaderCyan" | "HeaderMagenta"
function UITheme.header(panel, text, kind, heightScale)
	local h = heightScale or 0.14
	local bar = UITheme.frame(panel, { Name = "Header", Size = UDim2.fromScale(1, h), Position = UDim2.fromScale(0.5, h / 2), ZIndex = panel.ZIndex + 1 })
	UITheme.gradient(bar, UITheme.Gradients[kind or "HeaderCyan"] or UITheme.Gradients.HeaderCyan, 90)
	UITheme.corner(bar, 0.25)
	UITheme.stroke(bar, 0.03, nil, Enum.ApplyStrokeMode.Border)
	UITheme.tile(bar, UITheme.Images.Stripes, 0.1, 0.25, bar.ZIndex)
	UITheme.label(bar, { Name = "Title", Text = text or "", Size = UDim2.fromScale(0.7, 0.78), ZIndex = bar.ZIndex + 2, Stroke = 0.09 })
	return bar
end

-- Chunky cherry-red X pinned to a panel's top-right corner
function UITheme.closeButton(panel, onClose)
	local b = UITheme.candyButton(panel, { Name = "Close", Text = "X", Kind = "Red", Size = UDim2.fromScale(0.09, 0.09), Position = UDim2.fromScale(0.97, 0.03), ZIndex = panel.ZIndex + 5, Corner = 0.2, OnActivated = onClose })
	UITheme.aspect(b, 1)
	return b
end

-- UIMotion compatibility (it expects K.box / K.sprite / K.fmt)
function UITheme.box(parent, o)
	return UITheme.frame(parent, { Name = o.name, Size = UDim2.fromScale(o.w or 1, o.h or 1), Position = UDim2.fromScale(o.x or 0.5, o.y or 0.5), Transparency = 1, ZIndex = o.z })
end

UITheme.Sprites = {} -- name -> { Image, RectOffset?, RectSize? } (Subagent 5 fills)
function UITheme.sprite(parent, o)
	local def = UITheme.Sprites[o.sprite]
	local img = Instance.new("ImageLabel")
	img.Name = o.name or o.sprite or "Sprite"
	img.AnchorPoint = CENTER
	img.Size = UDim2.fromScale(o.w or 1, o.h or 1)
	img.Position = UDim2.fromScale(o.x or 0.5, o.y or 0.5)
	img.BackgroundTransparency = 1
	img.Image = def and def.Image or "rbxasset://textures/ui/GuiImagePlaceholder.png"
	img.Rotation = o.rotation or 0
	img.ZIndex = o.z or 2
	if o.aspect then
		UITheme.aspect(img, o.aspect)
	end
	img.Parent = parent
	return img
end

UITheme.sfx = nil -- AudioController sets this: function(name) end (UIMotion calls it with "click")

local ok, err = pcall(function()
	require(script.Parent:WaitForChild("UIMotion"))(UITheme)
end)
if ok and UITheme.Motion then
	UITheme.Motion.press = 0.92
elseif not ok then
	warn("[UITheme] UIMotion failed: " .. tostring(err))
end

return UITheme
