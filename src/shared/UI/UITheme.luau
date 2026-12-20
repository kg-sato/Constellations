--!nocheck
-- UI LOCK (2026-12-17, References/H_Lobby_UI_Lock/LOCK_GUIDE.md section 1). Do not change this look without the owner.
--   Layout of Pets and Shop = Tap Simulator REBORN; the skin of everything = Throw Food For Animals: straight charcoal
--   panels (#1B1E28 over #14161D), a thin black edge and a 1 px light rim inside it, a striped colour header with the
--   red X in it, bright top-lit cards, lime / gold / red buttons, and ONE HUD button look: the dark glass square
--   (candyButton Tile). No dot or star patterns in windows, no header-hued interiors, no bare-icon switch, no tilt.
-- UITheme v0 (Wave 0 contract; Subagent 5 owns and extends it). "Throw Food For Animals x Steal an Egg" chassis
-- (master prompt Section 4). NEVER rename or change the signature of a v0 function below: only add new ones.
-- Every builder is Scale-only with AnchorPoint (0.5, 0.5) and ScaledSize strokes, so screens pass UIValidate.
--
-- Stroke note: UIStroke.StrokeSizingMode = ScaledSize makes Thickness a fraction of the element's size (1 = 100%).
-- Section 4 "3-4 px" strokes become small fractions (buttons ~0.05-0.08, big panels ~0.008-0.012); tune by screenshot.
-- UIMotion tweens Size (never UIScale) because UIScale mis-scales ScaledSize strokes; press squash = 0.92 (Section 4).
-- S5 extension: UIAssetIds images (procedural fallback when missing), fmtShort / fmtClock / fmtDuration, screenGui,
-- metrics / ux / placeU / watchLayout / cluster / fadeGroup (layout units = fractions of the gui height), animate /
-- countTo / pop, icon / iconLabel, pill, badge / setBadge, progressBar, ribbon, toggle, closeX, floatUp.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local UITheme = {}
-- Studio-only: candy button -> its OnActivated, so QA sweeps can press buttons on emulated phones where mouse clicks
-- miss (HUDController's QAPress seam). Weak keys: destroyed buttons drop out. nil on live servers.
UITheme.QAActions = if game:GetService("RunService"):IsStudio() then setmetatable({}, { __mode = "k" }) else nil

UITheme.Font = Enum.Font.FredokaOne
UITheme.FontFallback = Enum.Font.GothamBlack

local hex = Color3.fromHex
UITheme.Colors = {
	-- Day 10 (owner's reference game, References/H_Snipe_UI): neutral near-black bodies, almost covered by bright cards
	Charcoal = hex("#1B1C22"),
	CharcoalDeep = hex("#101116"),
	CharcoalLight = hex("#2B2D36"),
	Navy = hex("#14161D"), -- panel body bottom (UI LOCK)
	NavyTop = hex("#1B1E28"), -- panel body top (UI LOCK)
	Edge = hex("#000000"), -- container outline
	Silver = hex("#C8C8D0"),
	RowLine = hex("#F2F0F2"), -- the light outline of a list row
	Slate = hex("#333B52"), -- tab track
	Black = hex("#000000"),
	Ink = hex("#000000"), -- text and button outlines
	White = hex("#FFFFFF"),
	Cash = hex("#4DFF3B"), -- Stardust / income
	Cyan = hex("#33C2FF"), -- Wing Power / speed
	Gold = hex("#FFE033"), -- multipliers / tier crests
	EquippedLime = hex("#5CFF4A"),
	Plum = hex("#3A1D4A"),
	Locked = hex("#3A3B44"),
	Timing = { hex("#FF4A3D"), hex("#FF9C33"), hex("#FFE438"), hex("#8BF538"), hex("#3CE83C") }, -- bottom -> top
}

-- { top, bottom } vertical gradients
UITheme.Gradients = {
	-- Day 5: lighter, warmer tops so the faces read glossy over their darker lip
	Lime = { hex("#4CE02E"), hex("#22B81E") }, -- Buy / Upgrade / Claim / Shop / Equip Best (UI LOCK: the guide's lime)
	LimeTSR = { hex("#D8FF24"), hex("#6CEB10") }, -- Day 22: Tap Simulator REBORN's price button (TSR-02 measured #DCFF00 over #63FF00)
	Gold = { hex("#F9BD2E"), hex("#E9A01A") }, -- Price / Coin / Robux / Featured
	Sky = { hex("#6CC9EB"), hex("#3695E8") }, -- Index / Details / View Odds / info
	Red = { hex("#EE4A5E"), hex("#C21F3F") }, -- Close / Delete / Cancel / alert dot
	Slate = { hex("#55545C"), hex("#46444F") }, -- Equipped / Owned / Max / Disabled
	Ghost = { hex("#3A3D4B"), hex("#2C2E39") }, -- inactive pill tab on the dark tab track
	Navy = { hex("#2B334A"), hex("#1A2031") }, -- Day 22: Tap Simulator REBORN's dark header pill, as a button (the Pets sort pill)
	Cyan = { hex("#5CE8FF"), hex("#16A8E8") },
	Purple = { hex("#C682FA"), hex("#9B4FE6") },
	Orange = { hex("#FFB54A"), hex("#F06A12") },
	Pink = { hex("#FF86C4"), hex("#E0307F") },
	Magenta = { hex("#FF4FB0"), hex("#E00C86") }, -- Day 16: Snipe for Baddies' LEAVE button
	-- window headers, left to right
	HeaderBlue = { hex("#3FA2FF"), hex("#1E7CF5") },
	HeaderCyan = { hex("#56C4F2"), hex("#2F8FE6") },
	HeaderMagenta = { hex("#EE2BD4"), hex("#C52BD0") }, -- UI LOCK: Pets / Index (TFA-01 measured #F021D2 to #CB33D0)
	HeaderGold = { hex("#F3A607"), hex("#F8D020") },
	HeaderPurple = { hex("#A45CF0"), hex("#7A2FE0") },
	HeaderRed = { hex("#F0506A"), hex("#C21F3F") },
	HeaderGreen = { hex("#7BE65A"), hex("#2FB83A") },
	HeaderSilver = { hex("#6A6F7C"), hex("#484C58") }, -- UI LOCK: Settings' slate (TFA-10 measured #585C66 over #464A55)
	-- card faces (ScreenKit Kit.card o.Tone)
	CardSilver = { hex("#DAD9E0"), hex("#B1B0B8") },
	CardLime = { hex("#9AFF7B"), hex("#62DE50") },
	CardSky = { hex("#7CC4FA"), hex("#3D7BEA") },
	CardPurple = { hex("#C98BFB"), hex("#9B4FE6") },
	CardGold = { hex("#FFD23F"), hex("#F39A0A") },
	CardPink = { hex("#FF8AD0"), hex("#E0389F") },
	CardGreen = { hex("#43FF50"), hex("#1FC93B") },
	Card = { hex("#8BE8FF"), hex("#E59CFF") },
	Luck = { hex("#B455FF"), hex("#E23FD0") },
}

-- Header kind -> accent hue. UI LOCK: only a popup body under its own bright header still takes it (UITheme.tint
-- "Body"); the rows and wells inside a window are charcoal on every screen (UITheme.Surface), whatever its header.
UITheme.Surface = { -- { top, bottom, rim }: Well = the tray behind a grid or list, Row = a list row or side card on it
	Well = { hex("#12141A"), hex("#0D0F14"), hex("#2B2E39") },
	Row = { hex("#272B38"), hex("#1E212C"), hex("#3D4150") },
}
UITheme.Accents = {
	HeaderBlue = hex("#1E7CF5"),
	HeaderCyan = hex("#2F8FE6"),
	HeaderMagenta = hex("#B800C0"),
	HeaderGold = hex("#F3A607"),
	HeaderPurple = hex("#7A2FE0"),
	HeaderRed = hex("#C21F3F"),
	HeaderGreen = hex("#2FB83A"),
	HeaderSilver = hex("#4F6FB0"),
}

-- Uploaded via tools/img_upload.py by the coordinator ("" = procedural fallback is used).
UITheme.Images = {
	Stud = "", -- white classic stud tile, used at 6-10% alpha inside dark panels and bar fills
	Stripes = "", -- 45-degree white stripe tile, used at 8-12% alpha on headers
	Gloss = "", -- soft top sheen
	Stars = "",
	Glow = "",
}

-- S5: uploaded ids by name (Shared/UI/UIAssetIds, coordinator-generated from assets/ui/manifest.json). FindFirstChild,
-- not WaitForChild: requiring UITheme must never yield.
do
	local ok, ids = pcall(function()
		local m = script.Parent:FindFirstChild("UIAssetIds")
		return m and require(m)
	end)
	UITheme.AssetIds = (ok and type(ids) == "table") and ids or {}
	local function id(name)
		local v = UITheme.AssetIds[name]
		return if type(v) == "string" and v ~= "" then v else ""
	end
	UITheme.Images.Stud = id("stud_tile")
	UITheme.Images.Stripes = id("stripes_tile")
	UITheme.Images.Gloss = id("gloss_top")
	-- UI LOCK: no star tile. Every star overlay (UITheme.stars, a Body tint, the screens' own UITheme.tile(..., Images.Stars))
	-- is skipped while this stays empty: cards, wells and popup bodies are clean gradients. It was id("vfx_star4").
	UITheme.Images.Stars = ""
	UITheme.Images.Eyelids = id("ui_eyelids") -- black with a soft almond hole (RevealUI.Lids)
	UITheme.Images.Glow = id("vfx_glow") -- soft round glow behind icons and 3D previews
end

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

-- UIStroke (black, round joins). Buttons/frames get Border mode and a ScaledSize share of their size; text gets
-- Contextual (a glyph outline).
-- Day 20 (owner: "The black outline for text is so thick its hard to read and loks clunky"): a ScaledSize text outline
-- is a share of the label's BOX, so a tall box drew a heavy outline round small glyphs. A text outline is now a pixel
-- width from the glyph height (TextBounds): about 2 px on 20 px text, 3 px on 45 px titles, never over 5 px, as on
-- Tap Simulator REBORN. `thickness` only weighs it (0.08, the old default, = 1; heavier titles pass more). The stroke
-- carries the attribute TextOutline, which UIValidate accepts as a pixel stroke.
local TEXT_OUTLINE_K, TEXT_OUTLINE_MAX = 0.045, 5
local function textOutline(gui, s, weight)
	s.StrokeSizingMode = Enum.StrokeSizingMode.FixedSize
	s:SetAttribute("TextOutline", true)
	local function fit()
		local h = gui.TextBounds.Y
		if h <= 0 then
			h = gui.AbsoluteSize.Y * 0.8
		end
		s.Thickness = math.clamp((1 + h * TEXT_OUTLINE_K) * weight, 1, TEXT_OUTLINE_MAX)
	end
	gui:GetPropertyChangedSignal("TextBounds"):Connect(fit)
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
end
-- Day 25 (owner, 2026-12-19: "The TSR text have a subtle glow to them to make them look more refined"): TSR-02's titles
-- sit in a soft dark halo outside the outline (measured on the banner title: the backdrop at 0.34 of its light 2 px out,
-- 0.40 at 10 px, 0.67 at 20 px), a card's smaller title in a lighter one (0.56 next to it, ~0.75 beyond), and small words
-- in none. Roblox has no blur on text and draws only a label's FIRST text stroke (spike 2026-12-19: a second UIStroke
-- on one TextLabel never shows, whatever its order or ZIndex), so each halo band is a copy of the label one ZIndex behind
-- it: see-through letters and one wide stroke. The label's own letters and outline cover the copy's, so the band shows
-- only outside them. Words from 16 px get one narrow band (3-6 px, like TSR's card titles), small words none; a label in
-- a list or grid layout gets none (a copy would take a slot). A stroke has a hard edge and bulges round each letter,
-- so wide bands never read as TSR's blur: two bands 22-24 px wide drew lumpy dark rings round titles, buttons and tiles
-- (v3 runs 7 and 9, 2026-12-19). The copies carry TextGlow (UIValidate), follow the label's text, box, turn, show/hide
-- and fades and the outline's colour, on/off and fade, and go with the label or its outline.
-- { share of the halo width, transparency }: the band keeps 0.6 of the light behind it
local GLOW = { { 1, 0.6 } }
local GLOW_KEEP = { UITextSizeConstraint = true, UIPadding = true, UIAspectRatioConstraint = true, UISizeConstraint = true }
local GLOW_PROPS = { "Text", "RichText", "FontFace", "TextScaled", "TextSize", "TextWrapped", "TextXAlignment", "TextYAlignment", "LineHeight", "MaxVisibleGraphemes", "AnchorPoint", "Position", "Size", "Rotation", "Visible", "AutomaticSize" }
local function textGlow(gui, s)
	local copies = {}
	local function sync()
		local parent = gui.Parent
		local tb = gui.TextBounds
		-- the letter size from both sides of the text block, so wrapped lines do not read as one tall title
		local px = math.sqrt(tb.X * tb.Y / (0.66 * math.max(#gui.ContentText, 1)))
		local on = px >= 16 and s.Enabled and s.Parent == gui and parent ~= nil and gui:FindFirstAncestorOfClass("ScreenGui") ~= nil
			and parent:FindFirstChildWhichIsA("UIGridStyleLayout") == nil
		local w = math.clamp(0.12 * px, 3, 6)
		local fade = (1 - gui.TextTransparency) * (1 - s.Transparency)
		for i = 1, #GLOW do
			local spec = if on then GLOW[i] else nil
			local c = copies[i]
			if spec and not c then
				c = gui:Clone()
				if not c then -- not Archivable
					return
				end
				for _, k in c:GetChildren() do
					if not GLOW_KEEP[k.ClassName] then
						k:Destroy()
					end
				end
				for k in c:GetAttributes() do
					if k ~= "AnchorReason" and k ~= "Bleed" then -- UIValidate and ui_probe read those two
						c:SetAttribute(k, nil)
					end
				end
				c.Name = gui.Name .. "Glow"
				c:SetAttribute("TextGlow", true)
				c.BackgroundTransparency = 1
				local g = Instance.new("UIStroke")
				g.StrokeSizingMode = Enum.StrokeSizingMode.FixedSize
				g.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
				g.LineJoinMode = Enum.LineJoinMode.Round
				g:SetAttribute("TextGlow", true)
				g.Parent = c
				c:GetPropertyChangedSignal("TextTransparency"):Connect(function()
					if c.TextTransparency ~= 1 then -- a fade that walks every label must not show the copy's letters
						c.TextTransparency = 1
					end
				end)
				copies[i] = c
			end
			if c then
				if spec then
					for _, prop in GLOW_PROPS do
						c[prop] = gui[prop]
					end
					c.ZIndex = gui.ZIndex - 1
					c.TextTransparency = 1
					local g = c:FindFirstChildOfClass("UIStroke")
					g.Thickness = s.Thickness + w * spec[1]
					g.Transparency = 1 - (1 - spec[2]) * fade
					g.Color = s.Color:Lerp(Color3.new(), 0.5)
					c.Parent = parent
				else
					c.Parent = nil
				end
			end
		end
	end
	for _, prop in GLOW_PROPS do
		gui:GetPropertyChangedSignal(prop):Connect(sync)
	end
	for _, prop in { "TextBounds", "TextTransparency", "ZIndex" } do
		gui:GetPropertyChangedSignal(prop):Connect(sync)
	end
	gui.AncestryChanged:Connect(sync)
	for _, prop in { "Enabled", "Color", "Transparency", "Thickness" } do
		s:GetPropertyChangedSignal(prop):Connect(sync)
	end
	s.AncestryChanged:Connect(sync)
	local function drop()
		for _, c in copies do
			c:Destroy()
		end
		table.clear(copies)
	end
	s.Destroying:Connect(drop)
	gui.Destroying:Connect(drop)
	task.defer(sync)
end
function UITheme.stroke(gui, thickness, color, mode)
	local s = Instance.new("UIStroke")
	s.StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize
	s.Thickness = math.min(thickness or 0.05, 1)
	s.Color = color or UITheme.Colors.Ink
	s.LineJoinMode = Enum.LineJoinMode.Round
	local isText = gui:IsA("TextLabel") or gui:IsA("TextBox") or gui:IsA("TextButton")
	if mode then
		s.ApplyStrokeMode = mode
	elseif gui:IsA("TextLabel") or gui:IsA("TextBox") then
		s.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
	else
		s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	end
	if isText and s.ApplyStrokeMode == Enum.ApplyStrokeMode.Contextual then
		textOutline(gui, s, math.clamp((thickness or 0.08) / 0.08, 0.5, 1.6))
	end
	s.Parent = gui
	if isText and s.ApplyStrokeMode == Enum.ApplyStrokeMode.Contextual then
		textGlow(gui, s)
	end
	return s
end

-- UI LOCK: an edge that keeps its weight in pixels on every screen. A ScaledSize stroke is a share of its element's
-- SHORT side (measured in qa/screens: 0.01 on a 432 x 535 card drew 4.3 px), so one share is a hairline on a phone row
-- and a heavy black band on a big panel. px = share of the viewport height, at least minPx.
local function linePx(share, minPx)
	local cam = workspace.CurrentCamera
	return math.max(minPx, share * (if cam then cam.ViewportSize.Y else 720))
end

function UITheme.edge(gui, share, minPx, color)
	local s = UITheme.stroke(gui, 0.01, color, Enum.ApplyStrokeMode.Border)
	local function fit()
		local m = math.min(gui.AbsoluteSize.X, gui.AbsoluteSize.Y)
		if m >= 2 then
			s.Thickness = math.min(linePx(share, minPx) / m, 1)
		end
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
	return s
end

-- UI LOCK: the thin light line just inside a panel's black edge (white at about 12 %, about 1 px). A stroke draws
-- outside its frame, so the line is the stroke of a see-through frame that much smaller than gui. Call after the UICorner.
function UITheme.rim(gui, alpha)
	local r = UITheme.frame(gui, { Name = "Rim", Transparency = 1, ZIndex = gui.ZIndex })
	local pc = gui:FindFirstChildOfClass("UICorner")
	if pc then
		UITheme.corner(r, pc.CornerRadius.Scale)
	end
	local s = UITheme.stroke(r, 0.002, Color3.new(1, 1, 1), Enum.ApplyStrokeMode.Border)
	s.Transparency = 1 - (alpha or 0.12)
	local function fit()
		local a = gui.AbsoluteSize
		if a.X > 8 and a.Y > 8 then
			local px = linePx(0.0011, 1)
			r.Size = UDim2.fromScale(1 - 2 * px / a.X, 1 - 2 * px / a.Y)
			s.Thickness = px / (math.min(a.X, a.Y) - 2 * px)
		end
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
	return r
end

-- Day 21 (owner: "The black borders on the UI without the white middle just does not look clean"): the one border of
-- every button, tile and card. Two strokes keep their weight in pixels on every screen: a dark band OUTSIDE the edge
-- and a thin light line INSIDE it (UIStroke.BorderStrokePosition, sibling order by UIStroke.ZIndex), so the colour
-- fill meets white before black, as on Tap Simulator REBORN / TFA tiles. o: Dark (Color3), Light (Color3, white),
-- LightAlpha (opacity of the light line, 0.7), Share (dark band as a share of the screen height, 0.0032), Min (2 px).
-- Returns dark, light. Replaces any border stroke gui already had.
function UITheme.outline(gui, o)
	o = o or {}
	for _, c in gui:GetChildren() do
		if c:IsA("UIStroke") and c.ApplyStrokeMode == Enum.ApplyStrokeMode.Border then
			c:Destroy()
		end
	end
	local dark = UITheme.stroke(gui, 0.01, o.Dark or UITheme.Colors.Ink, Enum.ApplyStrokeMode.Border)
	local light = UITheme.stroke(gui, 0.01, o.Light or Color3.new(1, 1, 1), Enum.ApplyStrokeMode.Border)
	dark.Name, light.Name = "OutlineDark", "OutlineLight"
	light.Transparency = 1 - (o.LightAlpha or 0.7)
	pcall(function()
		dark.BorderStrokePosition = Enum.BorderStrokePosition.Outer
		light.BorderStrokePosition = Enum.BorderStrokePosition.Inner
		dark.ZIndex, light.ZIndex = 1, 2
	end)
	-- Day 25 (the slab look, UITheme.Look.Depth): the light line is a bevel, twice as thick, bright along the top edge
	-- and gone by the middle of the sides, so every face reads as lit from above (o.Bevel = false keeps the plain line)
	local bevel = UITheme.Look.Depth ~= nil and o.Bevel ~= false and (o.LightAlpha or 0.7) > 0
	if bevel then
		local g = Instance.new("UIGradient")
		g.Rotation = 90
		g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.3, 0.35), NumberSequenceKeypoint.new(0.55, 1), NumberSequenceKeypoint.new(1, 1) })
		g.Parent = light
	end
	local function fit()
		local m = math.min(gui.AbsoluteSize.X, gui.AbsoluteSize.Y)
		if m >= 4 then
			local px = linePx(o.Share or 0.0032, o.Min or 2)
			dark.Thickness = math.min(px / m, 1)
			light.Thickness = math.min(math.max(1, px * (if bevel then 1 else 0.5)) / m, 1)
		end
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
	return dark, light
end

-- Day 20 (owner: "Think liquid glass ... genuine allure in how the UI looks"): a dark glass panel. A translucent ink fill
-- that is lighter at the top, a bright 1-2 px rim (brighter along the top edge), a soft inner top highlight and a
-- sheen band that UITheme.sheen sweeps across it. Where the client has UIBlur (Studio beta since 2026-12-09, not
-- released to live clients yet; vault note "Glass UI and Motion Blur on Roblox") the world behind it is blurred too.
-- The UIBlur is made at run time inside a pcall, so the saved place never holds one (the beta blocks publishing those).
-- o: Name, Size, Position, ZIndex, Corner (scale), Alpha (fill transparency, default 0.14), Tint (Color3), Lift (how
-- much lighter the top is, 0.16), Sink (how much darker the foot is, 0.35)
function UITheme.glass(parent, o)
	o = o or {}
	local f = UITheme.frame(parent, { Name = o.Name or "Glass", Color = Color3.new(1, 1, 1), Transparency = o.Alpha or 0.14, Size = o.Size, Position = o.Position, ZIndex = o.ZIndex or 2 })
	local tint = o.Tint or Color3.fromRGB(26, 30, 48)
	local fill = Instance.new("UIGradient")
	fill.Rotation = 90
	fill.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, tint:Lerp(Color3.new(1, 1, 1), o.Lift or 0.16)),
		ColorSequenceKeypoint.new(0.18, tint),
		ColorSequenceKeypoint.new(1, tint:Lerp(Color3.new(0, 0, 0), o.Sink or 0.35)),
	})
	fill.Parent = f
	UITheme.corner(f, o.Corner or 0.035)
	local rim = UITheme.edge(f, 0.0014, 1.5, Color3.new(1, 1, 1))
	rim.Transparency = 0.55
	local rg = Instance.new("UIGradient")
	rg.Rotation = 90
	rg.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.5, 0.6), NumberSequenceKeypoint.new(1, 0.35) })
	rg.Parent = rim
	-- the sheen: a diagonal light band parked off the panel; UITheme.sheen(panel) sweeps it across
	local sheen = UITheme.frame(f, { Name = "Sheen", Color = Color3.new(1, 1, 1), Transparency = 0, ZIndex = f.ZIndex })
	UITheme.corner(sheen, o.Corner or 0.035)
	local sg = Instance.new("UIGradient")
	sg.Rotation = 25
	sg.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.42, 1), NumberSequenceKeypoint.new(0.5, 0.86),
		NumberSequenceKeypoint.new(0.58, 1), NumberSequenceKeypoint.new(1, 1),
	})
	sg.Offset = Vector2.new(-1, 0)
	sg.Parent = sheen
	if (o.Alpha or 0.14) > 0 then -- an opaque panel (the slab look) shows nothing behind it to blur
		pcall(function()
			local b = Instance.new("UIBlur" :: any)
			b.Name = "Backdrop"
			b.Parent = f
		end)
	end
	return f
end

-- sweep a glass panel's sheen band across it once (open, purchase, reward)
function UITheme.sheen(glassFrame, seconds)
	local sheen = glassFrame and glassFrame:FindFirstChild("Sheen")
	local g = sheen and sheen:FindFirstChildOfClass("UIGradient")
	if not g or (UITheme.Motion and UITheme.Motion.reduced) then
		return
	end
	g.Offset = Vector2.new(-1, 0)
	game:GetService("TweenService"):Create(g, TweenInfo.new(seconds or 0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Offset = Vector2.new(1, 0) }):Play()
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
		UITheme.stroke(l, o.Stroke or 0.08)
	end
	l.Parent = parent
	return l
end

-- Square tiles (S5): TileSize is relative to the label on each axis, so keep X:Y in step with the element's aspect.
-- byHeight = tile side is tileScale x height (bar fills, so studs keep their size while the fill grows).
local function squareTile(gui, image, alpha, tileScale, zIndex, byHeight)
	if image == nil or image == "" then
		return nil
	end
	local s = tileScale or 0.08
	local t = Instance.new("ImageLabel")
	t.Name = "Tile"
	t.AnchorPoint = CENTER
	t.Position = UDim2.fromScale(0.5, 0.5)
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.Image = image
	t.ImageTransparency = 1 - (alpha or 0.08)
	t.ScaleType = Enum.ScaleType.Tile
	t.TileSize = UDim2.fromScale(s, s)
	t.ZIndex = zIndex or gui.ZIndex
	local pc = gui:FindFirstChildOfClass("UICorner")
	if pc then -- children are not clipped by the parent's rounded corners
		local c = Instance.new("UICorner")
		c.CornerRadius = pc.CornerRadius
		c.Parent = t
	end
	local function fit()
		local a = gui.AbsoluteSize
		if a.X > 0 and a.Y > 0 then
			if byHeight == "max" then -- side = s x the longer side: rows and their tray (about as wide) get about one star size
				local px = s * math.max(a.X, a.Y)
				t.TileSize = UDim2.fromScale(px / a.X, px / a.Y)
			else
				t.TileSize = if byHeight then UDim2.fromScale(s * a.Y / a.X, s) else UDim2.fromScale(s, s * a.X / a.Y)
			end
		end
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
	t.Parent = gui
	return t
end

-- tiled overlay (stud or stripes) at low alpha; skipped when the image is not uploaded yet
function UITheme.tile(gui, image, alpha, tileScale, zIndex)
	return squareTile(gui, image, alpha, tileScale, zIndex, false)
end

-- REF-185 glowing circular frame: a round soft glow (square via aspect) centred on pos, behind the content. Returns
-- the ImageLabel or nil when the glow image is missing.
function UITheme.glow(parent, pos, size, color, alpha, zIndex)
	if UITheme.Images.Glow == "" then
		return nil
	end
	local g = Instance.new("ImageLabel")
	g.Name = "Glow"
	g.AnchorPoint = CENTER
	g.BackgroundTransparency = 1
	g.Image = UITheme.Images.Glow
	g.ImageColor3 = color or UITheme.Colors.White
	g.ImageTransparency = 1 - (alpha or 0.7)
	g.Position = pos
	g.Size = size
	g.ZIndex = zIndex or parent.ZIndex
	UITheme.aspect(g, 1)
	g.Parent = parent
	return g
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

-- Day 5 (toy pass): a candy gradient ends in a hard darker band, so every button is a raised key with a lip. The press
-- feedback slides the gradient down (UIMotion pressFx), so the face sinks into the lip.
UITheme.LIP = 0.86 -- the face covers this much of the height, the lip the rest
UITheme.LABEL_Y = 0.44 -- a centred label's place on the face
function UITheme.candySeq(pair)
	local lip = UITheme.shade(pair[2], -0.36)
	return ColorSequence.new({
		ColorSequenceKeypoint.new(0, pair[1]),
		ColorSequenceKeypoint.new(UITheme.LIP, pair[2]),
		ColorSequenceKeypoint.new(UITheme.LIP + 0.005, lip),
		ColorSequenceKeypoint.new(1, UITheme.shade(lip, -0.15)),
	})
end

-- bar fill: a lighter band along the top so a fill reads as a glossy tube
function UITheme.tubeSeq(pair)
	return ColorSequence.new({
		ColorSequenceKeypoint.new(0, UITheme.shade(pair[1], 0.4)),
		ColorSequenceKeypoint.new(0.34, pair[1]),
		ColorSequenceKeypoint.new(1, pair[2]),
	})
end

-- Day 24 (owner, 2026-12-18: "Their buttons are especially clean"): Tap Simulator REBORN's button, measured on TSR-05
-- (Equip Best, Equip, Delete, X), TSR-02 (price, +) and TSR-04 (day pills): a bright face lit from the top (lime
-- #D3FF00 over #6DFF00), NO gloss band and NO white line inside, a dark edge in the face's own deep hue (#0C5800 on lime,
-- #780000 on the pink-red Delete) 4-5 px round it and 7-10 px under it (the lip), and white text outlined in that edge
-- colour. kind -> { top, bottom, edge, lip (default the edge) }; a kind not listed takes its UITheme.Gradients pair on
-- the look's edge (Navy, Ghost: the glass chrome).
UITheme.TSRButton = {
	Lime = { hex("#D3FF00"), hex("#6DFF00"), hex("#0C5800") },
	Red = { hex("#FF0C4D"), hex("#FE0476"), hex("#780000") },
	Close = { hex("#FD6A5F"), hex("#F13432"), hex("#70000A"), hex("#BC121A") },
	Gold = { hex("#FFD600"), hex("#FFA700"), hex("#7A3D00") },
	Sky = { hex("#0AB4FF"), hex("#1892FF"), hex("#06307A") },
	Orange = { hex("#FF9300"), hex("#FF7C00"), hex("#7A2A00") },
	Purple = { hex("#CF5CFF"), hex("#9B2BFF"), hex("#3E0B78") },
	Pink = { hex("#FF3844"), hex("#FF1077"), hex("#78001E") },
	Slate = { hex("#BAC8CD"), hex("#8B9298"), hex("#3D4957") }, -- UI-08's CLAIMED grey
}
UITheme.TSRButton.LimeTSR = UITheme.TSRButton.Lime
function UITheme.tsrButtonPal(kind)
	local p = UITheme.TSRButton[kind or "Lime"]
	if p then
		return p
	end
	local g = UITheme.Gradients[kind or ""] or UITheme.Gradients.Lime
	return { g[1], g[2], UITheme.Look.Edge or hex("#0B2A6B") }
end
-- the face top to bottom, then the lip in the edge's colour (the press slides it as candySeq's)
function UITheme.tsrSeq(p)
	local lip = p[4] or p[3]
	return ColorSequence.new({
		ColorSequenceKeypoint.new(0, p[1]),
		ColorSequenceKeypoint.new(UITheme.LIP, p[2]),
		ColorSequenceKeypoint.new(UITheme.LIP + 0.005, lip),
		ColorSequenceKeypoint.new(1, lip),
	})
end
-- repaint a TSR button (candyButton o.TSR) to a kind: face, edge and the label's outline
function UITheme.tsrPaint(b, kind)
	local p = UITheme.tsrButtonPal(kind)
	local g = b:FindFirstChildOfClass("UIGradient")
	if g then
		g.Color = UITheme.tsrSeq(p)
	end
	local edge = b:FindFirstChild("OutlineDark")
	if edge then
		edge.Color = p[3]
	end
	local l = b:FindFirstChild("Label")
	local s = l and l:FindFirstChildOfClass("UIStroke")
	if s then
		s.Color = p[3]
	end
	b:SetAttribute("Kind", kind)
end

-- Candy button. o: Name, Text, Kind ("Lime" | "Gold" | "Sky" | "Red" | "Slate" | any UITheme.Gradients key), Size,
-- Position, ZIndex, LayoutOrder, Stroke, Corner, Tile, OnActivated (fn), TSR (true: the Day 24 TSR button above, a
-- Kind from UITheme.TSRButton). Returns the TextButton (child "Label").
-- UI LOCK: an icon button has ONE look, o.Tile: the dark glass square of the HUD (TFA-01 / TFA-19, measured on a
-- 143 px button: a 4 px near-black edge, 85 % dark fill, a 3 px light ring 6 px inside it). The caller puts the icon on
-- it and moves the label onto its bottom edge. The Day 7 bare-icon switch (Flags.IconPlates, o.Bare, o.Plain) is gone:
-- do not bring it back. Flags stays, frozen, only because UI/Currency.luau still reads Flags.IconPlates (false = the
-- locked bare icon + number stack; it assigns it to Visible, so it must stay a boolean until those reads are deleted).
UITheme.Flags = table.freeze({ IconPlates = false })

function UITheme.candyButton(parent, o)
	o = o or {}
	local tile = o.Tile == true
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
	local pair = UITheme.Gradients[o.Kind or "Lime"] or UITheme.Gradients.Lime
	local tsr = o.TSR == true and not tile
	if not tile then
		UITheme.gradient(b, pair, 90).Color = UITheme.candySeq(pair)
		b:SetAttribute("Candy", true)
	end
	local corner = o.Corner or 0.22
	UITheme.corner(b, corner)
	if tile then
		b.BackgroundColor3 = UITheme.Colors.Navy
		b.BackgroundTransparency = 0.15
		-- Day 21: the dark band outside + light line inside (UITheme.outline) replaces the black stroke and the inset ring;
		-- the Rim frame stays (code that tints it still finds it) but its line is off
		UITheme.outline(b, { LightAlpha = 0.5 })
		local ring = UITheme.frame(b, { Name = "Rim", Transparency = 1, Size = UDim2.fromScale(0.86, 0.86), ZIndex = b.ZIndex })
		UITheme.corner(ring, math.max(corner - 0.07, 0) / 0.86)
		UITheme.stroke(ring, 0.025, UITheme.Colors.White, Enum.ApplyStrokeMode.Border).Transparency = 1
	elseif tsr then
		-- Day 24: TSR's edge is the face's deep hue, about 4 px at 1080p, with no light line or gloss inside it
		UITheme.outline(b, { LightAlpha = 0, Share = 0.0042 })
		b:SetAttribute("TSR", true)
	else
		-- Day 21 (owner: "black borders ... without the white middle just does not look clean"): a dark band outside and a
		-- light line inside the face (UITheme.outline), was a 0.05 black stroke; the lip comes from the gradient (Day 5)
		UITheme.outline(b, { LightAlpha = 0.55 })
		UITheme.gloss(b, 0.22)
	end
	-- the label sits in the middle of the face (the top 84 %), not of the whole button
	UITheme.label(b, { Name = "Label", Text = o.Text or "", Size = UDim2.fromScale(0.86, 0.66), Position = UDim2.fromScale(0.5, UITheme.LABEL_Y), ZIndex = b.ZIndex + 2, Stroke = o.TextStroke or 0.1 })
	if tsr then
		UITheme.tsrPaint(b, o.Kind or "Lime")
	end
	b.Parent = parent
	if UITheme.pressFx then
		UITheme.pressFx(b)
	end
	if o.OnActivated then
		b.Activated:Connect(o.OnActivated)
		if UITheme.QAActions then
			UITheme.QAActions[b] = o.OnActivated
		end
	end
	return b
end

-- Day 22 (owner's north star, docs/NORTH_STAR.md: Tap Simulator REBORN's UI; its HUD is References/H_Lobby_UI_Lock
-- UI-01): the one HUD button look, on a candyButton made with o.Tile. A slate square, lighter at the top, on a dark
-- navy edge with a faint light line inside it; the picture fills it and the name sits over its foot. The column at the
-- left, the top bar row and the flight dash button all call this, so they stay one family. (o.Tile alone keeps the
-- Day 21 dark glass for the callers that have not moved.)
UITheme.HUD_TILE = { hex("#55607F"), hex("#363E58") }
function UITheme.hudTile(b)
	local g = UITheme.gradient(b, UITheme.HUD_TILE, 90)
	if UITheme.Look.Depth then
		g.Color = UITheme.candySeq(UITheme.HUD_TILE) -- Day 25: the slab look's square stands on a darker lip, as a key
	end
	UITheme.outline(b, { Dark = UITheme.Look.Edge, LightAlpha = 0.32 }) -- Day 23: the look's edge (was #12151F)
	return b
end

-- Modal chassis panel. UI LOCK (TFA-01 / TFA-02): a straight charcoal slab (#1B1E28 over #14161D), small round corners,
-- a thin black edge (2 to 3 px on every screen) and a 1 px light rim inside it; the colour comes from the header and
-- the cards. No pattern, no studs, no thick lower lip. o: Name, Size, Position, ZIndex, Color, Corner, Stroke (a fixed
-- share instead of the pixel edge); o.Stud / o.Pattern* are accepted and do nothing.
UITheme.PANEL_CORNER = 0.022
-- Day 13: one size for every pop-up card (the launch power card, the offer card, the luck banner), in layout units
-- (shares of the screen height; touch multiplies by mt.M). The offer card was half the banner's width.
UITheme.POPUP = { W = 0.56, H = 0.215, TouchW = 0.62, TouchH = 0.245 }
function UITheme.panel(parent, o)
	o = o or {}
	local p = UITheme.frame(parent, { Name = o.Name or "Panel", Size = o.Size or UDim2.fromScale(0.6, 0.7), Position = o.Position, Transparency = 0, ZIndex = o.ZIndex or 1, Anchor = o.Anchor, AnchorReason = o.AnchorReason, Visible = o.Visible })
	local top, bottom = o.Color and UITheme.shade(o.Color, 0.1) or UITheme.Colors.NavyTop, o.Color or UITheme.Colors.Navy
	UITheme.gradient(p, { top, bottom }, 90)
	UITheme.corner(p, o.Corner or UITheme.PANEL_CORNER)
	if o.Stroke then
		UITheme.stroke(p, math.min(o.Stroke, 0.012), UITheme.Colors.Black, Enum.ApplyStrokeMode.Border)
	else
		UITheme.edge(p, 0.0026, 2, UITheme.Colors.Black)
	end
	UITheme.rim(p)
	return p
end

-- Day 11: slanted white gloss bands over a bright bar (window headers, the luck banner). alpha = the wide band's
local K = NumberSequenceKeypoint.new
function UITheme.glossBands(gui, alpha, corner)
	local f = UITheme.frame(gui, { Name = "Bands", Color = UITheme.Colors.White, ZIndex = gui.ZIndex + 1 })
	UITheme.corner(f, corner or 0.1)
	local a, b = 1 - alpha, 1 - alpha * 0.7
	local g = Instance.new("UIGradient")
	g.Rotation = 24
	g.Transparency = NumberSequence.new({ K(0, 1), K(0.555, 1), K(0.56, a), K(0.63, a), K(0.635, 1), K(0.665, 1), K(0.67, b), K(0.7, b), K(0.705, 1), K(1, 1) })
	g.Parent = f
	return f
end

-- Full-width saturated header bar of a window (Day 10): the colour runs left to right, the title is white at the left,
-- a black rule closes it. corner = the panel's own corner, so both curves match. kind: any Header* gradient.
-- UI LOCK (TFA-02 / TFA-12 / TFA-15, measured): four slanted lighter stripes cross the middle of the band (about 30 px
-- wide at 1080p, 12 to 16 % lighter); no stud dots. The window's tabs go inside this band (ScreenKit Kit.headTabs).
function UITheme.header(panel, text, kind, heightScale, corner)
	local h = heightScale or 0.14
	local pair = UITheme.Gradients[kind or "HeaderCyan"] or UITheme.Gradients.HeaderCyan
	local bar = UITheme.frame(panel, { Name = "Header", Size = UDim2.fromScale(1, h), Position = UDim2.fromScale(0.5, h / 2), ZIndex = panel.ZIndex + 1 })
	UITheme.gradient(bar, pair, 0)
	UITheme.corner(bar, (corner or UITheme.PANEL_CORNER) / h)
	local foot = UITheme.frame(bar, { Name = "Foot", Size = UDim2.fromScale(1, 0.5), Position = UDim2.fromScale(0.5, 0.75), ZIndex = bar.ZIndex }) -- squares the lower corners
	UITheme.gradient(foot, pair, 0)
	local stripes = UITheme.frame(bar, { Name = "Stripes", Color = UITheme.Colors.White, ZIndex = bar.ZIndex + 1 })
	UITheme.corner(stripes, (corner or UITheme.PANEL_CORNER) / h)
	local sg, keys = Instance.new("UIGradient"), { K(0, 1) }
	for i = 0, 3 do -- each stripe: clear, 16 % white over 0.03 of the band, clear again
		local a = 0.42 + i * 0.08
		table.insert(keys, K(a, 1))
		table.insert(keys, K(a + 0.005, 0.84))
		table.insert(keys, K(a + 0.035, 0.84))
		table.insert(keys, K(a + 0.04, 1))
	end
	table.insert(keys, K(1, 1))
	sg.Rotation = 20
	sg.Transparency = NumberSequence.new(keys)
	sg.Parent = stripes
	UITheme.frame(bar, { Name = "Rule", Color = UITheme.Colors.Black, Size = UDim2.fromScale(1, 0.04), Position = UDim2.fromScale(0.5, 1), ZIndex = bar.ZIndex + 1 })
	UITheme.label(bar, { Name = "Title", Text = text or "", XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.62, 0.66), Position = UDim2.fromScale(0.345, 0.49), ZIndex = bar.ZIndex + 2, Stroke = 0.1 })
	return bar
end

-- Surfaces by depth. "Body" = a popup body under its bright header: { top, bottom, rim } shades of its accent (the
-- wing-card recipe, a little deeper than the head). UI LOCK: "Well" and "Row" are UITheme.Surface's charcoal whatever
-- accent is passed (Day 13 made them deep tints of the header hue with a star tile: the dark purple polka-dot windows).
local BODY = { -0.18, -0.5, 0.4 }
local function surface(depth)
	return if depth == "Body" then nil else UITheme.Surface[depth] or UITheme.Surface.Row
end

-- a Header* kind (or a Color3) -> its accent hue
function UITheme.accent(kind)
	if typeof(kind) == "Color3" then
		return kind
	end
	return UITheme.Accents[kind or ""] or UITheme.Accents.HeaderBlue
end

-- the accent gui inherits: the nearest "UIAccent" attribute up its ancestry (UI LOCK: windows no longer set one)
function UITheme.accentOf(gui)
	while gui do
		local a = gui:GetAttribute("UIAccent")
		if typeof(a) == "Color3" then
			return a
		end
		gui = gui.Parent
	end
	return nil
end

function UITheme.tintSeq(c, depth)
	local s = surface(depth)
	return if s then ColorSequence.new(s[1], s[2]) else ColorSequence.new(UITheme.shade(c, BODY[1]), UITheme.shade(c, BODY[2]))
end

function UITheme.tintRim(c, depth)
	local s = surface(depth)
	return if s then s[3] else UITheme.shade(c, BODY[3])
end

-- faint stars tile (the wing cards' vfx_star4); side = k x the surface's longer side. Call after the UICorner.
function UITheme.stars(gui, alpha, k, zIndex)
	return squareTile(gui, UITheme.Images.Stars, alpha or 0.07, k or 0.07, zIndex, "max")
end

-- paint gui as a surface: vertical gradient and rim (o.Stroke, default 0.02); a Body also gets its stars and the wing
-- cards' soft gloss (o.Gloss = false skips it). Call after its UICorner. Returns (gradient, stroke).
function UITheme.tint(gui, c, depth, o)
	o = o or {}
	local g = UITheme.gradient(gui, { UITheme.Colors.White, UITheme.Colors.White }, 90)
	g.Color = UITheme.tintSeq(c, depth)
	local s = UITheme.stroke(gui, o.Stroke or 0.02, UITheme.tintRim(c, depth), Enum.ApplyStrokeMode.Border)
	if depth == "Body" then
		UITheme.stars(gui, o.Stars or 0.14, o.StarScale, gui.ZIndex)
		if o.Gloss ~= false then
			UITheme.gloss(gui, 0.12)
		end
	end
	return g, s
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

---------------------------------------------------------------------------------------------------------------------
-- S5 Wave 1 extensions (additive: every v0 function above keeps its name and signature).
-- Layout model: HUD clusters are sized in layout units u = fractions of their ScreenGui's height on BOTH axes
-- (SizeConstraint RelativeYY); UITheme.metrics gives a touch multiplier M so a 0.07 u button is >= 46 px on phones.
-- Children use Scale of their cluster, so only cluster frames are re-sized on a layout pass (pressFx keeps its base).
---------------------------------------------------------------------------------------------------------------------
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local PerfStats = nil
do
	local ok, ps = pcall(function()
		local m = script.Parent.Parent and script.Parent.Parent:FindFirstChild("PerfStats")
		return m and require(m)
	end)
	if ok and type(ps) == "table" then
		PerfStats = ps
	end
end

-- PerfStats.Wrap when available (every per-frame UI callback goes through this)
function UITheme.wrap(name, fn)
	return if PerfStats then PerfStats.Wrap(name, fn) else fn
end

-- uploaded image id or nil (callers build the procedural fallback when nil)
-- Day 6: the glyph-only icons of Wave 2 now have drawn icons; a glyph name resolves to its drawn icon once that is
-- uploaded and keeps its emoji disc until then
UITheme.IconAlias = {
	glyph_gear = "icon_settings",
	glyph_pedestal = "icon_pedestal",
	glyph_chest = "icon_chest",
	glyph_star = "icon_star",
	glyph_check = "icon_check",
}

function UITheme.asset(name)
	local v = UITheme.AssetIds[name]
	if not (type(v) == "string" and v ~= "") and UITheme.IconAlias[name] then
		v = UITheme.AssetIds[UITheme.IconAlias[name]]
	end
	return if type(v) == "string" and v ~= "" then v else nil
end

-- k > 0 lightens toward white, k < 0 darkens toward black
function UITheme.shade(c, k)
	return if k >= 0 then c:Lerp(Color3.new(1, 1, 1), k) else c:Lerp(Color3.new(0, 0, 0), -k)
end

-- Day 13: a pale colour (the Diamond modifier's ice white) darkened enough to carry white text with a black outline
function UITheme.readable(c)
	return if 0.299 * c.R + 0.587 * c.G + 0.114 * c.B > 0.72 then UITheme.shade(c, -0.38) else c
end

-- 950 / 1.2K / 3.4M / 5B (one decimal, trailing .0 dropped)
local SHORT = { { 1e15, "Qa" }, { 1e12, "T" }, { 1e9, "B" }, { 1e6, "M" }, { 1e3, "K" } }
function UITheme.fmtShort(n)
	n = tonumber(n) or 0
	if n ~= n or n == math.huge or n == -math.huge then
		return "0"
	end
	local a = math.abs(n)
	local sign = if n < 0 then "-" else ""
	if a < 1000 then
		return sign .. tostring(math.floor(a + 0.5))
	end
	local idx = #SHORT
	for i, u in SHORT do
		if a >= u[1] then
			idx = i
			break
		end
	end
	local v = a / SHORT[idx][1]
	local s = if v >= 100 then string.format("%.0f", v) else string.format("%.1f", v)
	if (tonumber(s) or 0) >= 1000 and idx > 1 then -- 999.96K rounds up: show 1M
		idx -= 1
		s = string.format("%.1f", a / SHORT[idx][1])
	end
	s = (string.gsub(s, "%.0$", ""))
	return sign .. s .. SHORT[idx][2]
end

-- 1:05 / 1:02:03
function UITheme.fmtClock(sec)
	local s = math.max(0, math.floor(tonumber(sec) or 0))
	local h, m, r = s // 3600, (s % 3600) // 60, s % 60
	if h > 0 then
		return string.format("%d:%02d:%02d", h, m, r)
	end
	return string.format("%d:%02d", m, r)
end

-- 3h 05m / 4m 46s / 12s
function UITheme.fmtDuration(sec)
	local s = math.max(0, math.floor(tonumber(sec) or 0))
	local h, m, r = s // 3600, (s % 3600) // 60, s % 60
	if h > 0 then
		return string.format("%dh %02dm", h, m)
	elseif m > 0 then
		return string.format("%dm %02ds", m, r)
	end
	return string.format("%ds", r)
end

-- ScreenGui with the project defaults (idempotent: returns the existing one). Never reset on respawn.
function UITheme.screenGui(parent, name, displayOrder)
	local g = parent:FindFirstChild(name)
	if g and g:IsA("ScreenGui") then
		return g, false
	end
	g = Instance.new("ScreenGui")
	g.Name = name
	g.ResetOnSpawn = false
	g.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	g.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets
	g.DisplayOrder = displayOrder or 0
	g.Parent = parent
	return g, true
end

UITheme.TOUCH_PX = 46 -- smallest touch target we build (>= 44 px rule with a margin)

-- Screen metrics for a layout pass: W, H (px of the gui), Touch, M (multiplier for interactive sizes: a 0.07 u target
-- is >= TOUCH_PX on touch screens), Soft (milder multiplier for read-only HUD so phones stay under the flight 12 %
-- area budget). Narrow windows shrink, but interactive sizes never drop below the touch minimum.
function UITheme.metrics(gui)
	local a = gui.AbsoluteSize
	local w, h = math.max(a.X, 1), math.max(a.Y, 1)
	local touch = UserInputService.TouchEnabled
	local need = if touch then UITheme.TOUCH_PX / (0.07 * h) else 0
	local fit = math.min(1, (w / h) / 1.3)
	local m = math.clamp(math.max(need, math.max(1, need) * fit), 0.5, 2.2)
	local soft = math.clamp(math.sqrt(math.max(1, need)) * fit, 0.5, 2.2)
	return { W = w, H = h, Touch = touch, M = m, Soft = soft, Aspect = w / h }
end

-- height units -> X scale of the same gui (for margins measured in u)
function UITheme.ux(mt, u)
	return u * mt.H / mt.W
end

-- place a centre-anchored child inside a cluster that is cw x ch layout units big; x, y = child centre in u
function UITheme.placeU(gui, cw, ch, x, y, w, h)
	gui.Position = UDim2.fromScale(x / cw, y / ch)
	gui.Size = UDim2.fromScale(w / cw, h / ch)
end

-- run fn(metrics) now and whenever the gui's pixel size changes
function UITheme.watchLayout(gui, fn)
	local last = ""
	local function run()
		local mt = UITheme.metrics(gui)
		local key = string.format("%d:%d:%s", mt.W, mt.H, tostring(mt.Touch))
		if key == last then
			return
		end
		last = key
		local ok, err = pcall(fn, mt)
		if not ok then
			warn("[UITheme] layout failed: " .. tostring(err))
		end
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(run)
	run()
end

-- transparent container sized in layout units (RelativeYY) and pinned by its anchor. canvas = true makes it a
-- CanvasGroup so the whole cluster can fade with GroupTransparency (UITheme.fadeGroup).
function UITheme.cluster(parent, name, anchor, reason, zIndex, canvas)
	local f
	if canvas then
		f = Instance.new("CanvasGroup")
		f.Name = name
		f.AnchorPoint = anchor or CENTER
		if anchor and anchor ~= CENTER then
			f:SetAttribute("AnchorReason", reason or "edge-anchored")
		end
		f.Position = UDim2.fromScale(0.5, 0.5)
		f.Size = UDim2.fromScale(0.1, 0.1)
		f.BackgroundTransparency = 1
		f.BorderSizePixel = 0
		f.ZIndex = zIndex or 1
		f.Parent = parent
	else
		f = UITheme.frame(parent, { Name = name, Transparency = 1, Anchor = anchor, AnchorReason = reason, ZIndex = zIndex or 1 })
	end
	f.SizeConstraint = Enum.SizeConstraint.RelativeYY
	return f
end

-- CanvasGroup fade. Hidden groups end with Visible = false (and stop taking input at once) so invisible buttons never
-- catch taps. alpha = resting GroupTransparency when shown (Dynamic HUD idle fade uses 0.75).
local fadeTok = setmetatable({}, { __mode = "k" })
function UITheme.fadeGroup(g, show, time, alpha)
	local tok = (fadeTok[g] or 0) + 1
	fadeTok[g] = tok
	local target = if show then (alpha or 0) else 1
	g.Interactable = show
	if show then
		g.Visible = true
	end
	if (UITheme.Motion and UITheme.Motion.reduced) or not time or time <= 0 then
		g.GroupTransparency = target
		g.Visible = show
		return
	end
	local tw = TweenService:Create(g, TweenInfo.new(time, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { GroupTransparency = target })
	if not show then
		tw.Completed:Connect(function(state)
			if fadeTok[g] == tok and state == Enum.PlaybackState.Completed then
				g.Visible = false
			end
		end)
	end
	tw:Play()
end

-- one shared Heartbeat drives every short UI animation (count-ups, fills); disconnects when idle
local anims, animKeys, animConn = {}, {}, nil
local function animTick()
	local now = os.clock()
	table.clear(animKeys)
	for k in anims do
		table.insert(animKeys, k)
	end
	for _, k in animKeys do
		local a = anims[k]
		if a then
			local t = math.clamp((now - a.t0) / a.dur, 0, 1)
			local ok = pcall(a.fn, t)
			if (t >= 1 or not ok) and anims[k] == a then
				anims[k] = nil
			end
		end
	end
	if next(anims) == nil and animConn then
		animConn:Disconnect()
		animConn = nil
	end
end

-- fn(t) for t in 0..1 over dur seconds; the same key replaces a running animation; reduced motion jumps to t = 1
function UITheme.animate(key, dur, fn)
	if (UITheme.Motion and UITheme.Motion.reduced) or not dur or dur <= 0 then
		anims[key] = nil
		pcall(fn, 1)
		return
	end
	anims[key] = { t0 = os.clock(), dur = dur, fn = fn }
	if not animConn then
		animConn = RunService.Heartbeat:Connect(UITheme.wrap("UITheme", animTick))
	end
end

-- count a label from -> to (ease-out cubic). o: Prefix, Suffix, Format (default fmtShort). (v0 countUp from UIMotion
-- keeps its (label, to, o) signature; this is the from/to/seconds variant with one running count per label.)
function UITheme.countTo(label, from, to, seconds, o)
	o = o or {}
	local fmt = o.Format or UITheme.fmtShort
	local pre, suf = o.Prefix or "", o.Suffix or ""
	from, to = tonumber(from) or 0, tonumber(to) or 0
	UITheme.animate(label, seconds or 0.6, function(t)
		local e = 1 - (1 - t) ^ 3
		label.Text = pre .. fmt(from + (to - from) * e) .. suf
	end)
end

-- pop a gui from a smaller size back to its base size (base remembered per gui so repeated pops never drift)
local popBase = setmetatable({}, { __mode = "k" })
-- Day 20: a pop scales a UIScale child ("PopScale") and never touches Size. It used to tween Size back to the size the
-- gui had at its first pop (popBase), so a button that layout code resized later popped back to the old, smaller size
-- and stayed there (the owner: "The buttons shrink when hovered over? like really shrink in length").
function UITheme.pop(gui, from, time)
	local sc = gui:FindFirstChild("PopScale")
	if not sc then
		sc = Instance.new("UIScale")
		sc.Name = "PopScale"
		sc.Parent = gui
	end
	if UITheme.Motion and UITheme.Motion.reduced then
		sc.Scale = 1
		return
	end
	sc.Scale = from or 0.7
	TweenService:Create(sc, TweenInfo.new(time or 0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

-- fallback glyphs when an icon image is missing or still loading (emoji render in TextLabels on every platform)
UITheme.IconFallback = {
	icon_stardust = { Glyph = "🌙", Kind = "Gold" },
	icon_cash = { Glyph = "$", Kind = "Lime" },
	icon_wingpower = { Glyph = "🕊", Kind = "Sky" },
	icon_shop = { Glyph = "🛒", Kind = "Lime" },
	icon_wings = { Glyph = "🕊", Kind = "Purple" },
	icon_index = { Glyph = "📖", Kind = "Sky" },
	icon_pets = { Glyph = "🐾", Kind = "Orange" },
	icon_bag = { Glyph = "🎒", Kind = "Gold" },
	icon_daily = { Glyph = "🎁", Kind = "Pink" },
	icon_luck = { Glyph = "🍀", Kind = "Lime" },
	icon_overdrive = { Glyph = "⚡", Kind = "Gold" },
	icon_egg = { Glyph = "🥚", Kind = "Gold" },
	icon_lock = { Glyph = "🔒", Kind = "Slate" },
	icon_trash = { Glyph = "🗑", Kind = "Red" },
	icon_paw = { Glyph = "🐾", Kind = "Lime" },
	icon_close = { Glyph = "X", Kind = "Red" },
	icon_timer = { Glyph = "⏱", Kind = "Gold" },
	icon_gift = { Glyph = "🎁", Kind = "Pink" },
	-- Day 6 icons (assets/ui/gen_ui_art.py)
	icon_chevron = { Glyph = ">", Kind = "Sky" },
	icon_settings = { Glyph = "⚙", Kind = "Slate" },
	icon_check = { Glyph = "✓", Kind = "Lime" },
	icon_plus = { Glyph = "+", Kind = "Lime" },
	icon_star = { Glyph = "★", Kind = "Gold" },
	icon_pedestal = { Glyph = "🏛", Kind = "Sky" },
	icon_crown = { Glyph = "👑", Kind = "Gold" },
	icon_potion = { Glyph = "🧪", Kind = "Lime" },
	icon_chest = { Glyph = "🧰", Kind = "Gold" },
	icon_sound = { Glyph = "🔊", Kind = "Sky" },
	icon_music = { Glyph = "♪", Kind = "Purple" },
	icon_info = { Glyph = "i", Kind = "Sky" },
	icon_skip = { Glyph = "»", Kind = "Slate" },
	icon_speed = { Glyph = "➤", Kind = "Cyan" },
	icon_stamina = { Glyph = "♥", Kind = "Gold" },
	-- Wave 2 glyph-only icons (drawn icons since Day 6 through UITheme.IconAlias)
	glyph_gear = { Glyph = "⚙", Kind = "Slate" },
	glyph_pedestal = { Glyph = "🏛", Kind = "Sky" },
	glyph_chest = { Glyph = "🧰", Kind = "Gold" },
	glyph_robux = { Glyph = "R$", Kind = "Lime" },
	glyph_star = { Glyph = "★", Kind = "Purple" },
	glyph_check = { Glyph = "✓", Kind = "Lime" },
	-- Wave 3 (S5): Sky Salute / Wing Clink, tutorial coach
	glyph_salute = { Glyph = "🙌", Kind = "Gold" },
	glyph_coach = { Glyph = "➜", Kind = "Sky" },
}

-- one ContentProvider fetch per icon image; every fallback disc waiting on that image hides when it has arrived.
-- The fetch is asked with the ImageLabel itself: PreloadAsync answers Failure for the same image given as an id string
-- (measured in Studio).
local iconFetched, iconWaiters = {}, {}
local function whenFetched(id, disc, img)
	if iconFetched[id] then
		disc.Visible = false
		return
	end
	local w = iconWaiters[id]
	if w then
		table.insert(w, disc)
		return
	end
	iconWaiters[id] = { disc }
	task.spawn(function()
		local ok = false
		pcall(function()
			game:GetService("ContentProvider"):PreloadAsync({ img }, function(_, status)
				ok = status == Enum.AssetFetchStatus.Success
			end)
		end)
		local list = iconWaiters[id] or {}
		iconWaiters[id] = nil
		if ok then
			iconFetched[id] = true
			for _, d in list do
				if d.Parent then
					d.Visible = false
				end
			end
		end
	end)
end

-- Icon: uploaded image when UIAssetIds has it; a gradient disc + stroke + glyph underneath stays visible until the
-- image reports IsLoaded (missing id, moderation delay or failed fetch all keep the fallback).
-- o: Name, Size, Position, ZIndex, Anchor, AnchorReason, LayoutOrder, Aspect, Fallback (= { Glyph, Kind })
function UITheme.icon(parent, name, o)
	o = o or {}
	local holder = UITheme.frame(parent, { Name = o.Name or name, Size = o.Size or UDim2.fromScale(1, 1), Position = o.Position, Transparency = 1, ZIndex = o.ZIndex or 2, Anchor = o.Anchor, AnchorReason = o.AnchorReason, LayoutOrder = o.LayoutOrder })
	UITheme.aspect(holder, o.Aspect or 1)
	local fb = o.Fallback or UITheme.IconFallback[name] or { Glyph = "?", Kind = "Slate" }
	local disc = UITheme.frame(holder, { Name = "Fallback", Size = UDim2.fromScale(0.84, 0.84), ZIndex = holder.ZIndex })
	UITheme.gradient(disc, UITheme.Gradients[fb.Kind] or UITheme.Gradients.Slate, 90)
	UITheme.corner(disc, 0.5)
	UITheme.stroke(disc, 0.09, nil, Enum.ApplyStrokeMode.Border)
	UITheme.gloss(disc, 0.22)
	UITheme.label(disc, { Name = "Glyph", Text = fb.Glyph, Size = UDim2.fromScale(0.74, 0.74), ZIndex = holder.ZIndex + 2, Stroke = if fb.Glyph == "X" then 0.1 else false })
	local id = UITheme.asset(name)
	if id then
		local img = Instance.new("ImageLabel")
		img.Name = "Image"
		img.AnchorPoint = CENTER
		img.Position = UDim2.fromScale(0.5, 0.5)
		img.Size = UDim2.fromScale(1, 1)
		img.BackgroundTransparency = 1
		img.Image = id
		img.ScaleType = Enum.ScaleType.Fit
		img.ZIndex = holder.ZIndex + 3
		img.Parent = holder
		-- Day 6: IsLoaded does not always fire its changed signal (measured in Studio: loaded = true with the disc
		-- still showing behind every icon since Day 2). The asset fetch itself is asked once per image instead.
		disc.Visible = not img.IsLoaded
		whenFetched(id, disc, img)
	end
	return holder
end

-- icon + text row without a background (currencies, timers, toasts). o: Name, Size, Position, Anchor, AnchorReason,
-- Ratio (row width / height, sizes the icon square; default 4), IconScale, Text, Color, Stroke, XAlign, ZIndex,
-- Visible, LayoutOrder. Returns (row, icon, label).
function UITheme.iconLabel(parent, iconName, o)
	o = o or {}
	local f = UITheme.frame(parent, { Name = o.Name or "IconLabel", Size = o.Size, Position = o.Position, Transparency = 1, ZIndex = o.ZIndex or 2, Anchor = o.Anchor, AnchorReason = o.AnchorReason, Visible = o.Visible, LayoutOrder = o.LayoutOrder })
	local iw = 1 / (o.Ratio or 4)
	local is = o.IconScale or 1.1
	local icon = UITheme.icon(f, iconName, { Name = "Icon", Size = UDim2.fromScale(iw * is, is), Position = UDim2.fromScale(iw / 2, 0.5), ZIndex = f.ZIndex + 1 })
	local lw = 1 - iw * 1.2
	local l = UITheme.label(f, { Name = "Value", Text = o.Text or "", Color = o.Color, Size = UDim2.fromScale(lw, 1), Position = UDim2.fromScale(1 - lw / 2, 0.5), XAlign = o.XAlign or Enum.TextXAlignment.Left, ZIndex = f.ZIndex + 2, Stroke = o.Stroke or 0.09 })
	return f, icon, l
end

-- brief names for the v0 chassis builders (same functions)
UITheme.stripedHeader = UITheme.header
UITheme.studPanel = UITheme.panel

-- rounded candy pill (not a button). o: Name, Size, Position, Kind | Color, Corner, Stroke, Gloss, Text, TextColor,
-- LabelSize, ZIndex, Anchor, AnchorReason, Visible, LayoutOrder
function UITheme.pill(parent, o)
	o = o or {}
	local p = UITheme.frame(parent, { Name = o.Name or "Pill", Size = o.Size, Position = o.Position, ZIndex = o.ZIndex or 2, Anchor = o.Anchor, AnchorReason = o.AnchorReason, Visible = o.Visible, LayoutOrder = o.LayoutOrder, Color = o.Color })
	if not o.Color then
		UITheme.gradient(p, UITheme.Gradients[o.Kind or "Slate"] or UITheme.Gradients.Slate, 90)
	end
	UITheme.corner(p, o.Corner or 0.5)
	UITheme.stroke(p, o.Stroke or 0.07, nil, Enum.ApplyStrokeMode.Border)
	if o.Gloss ~= false then
		UITheme.gloss(p, o.Gloss or 0.18)
	end
	if o.Text then
		UITheme.label(p, { Name = "Label", Text = o.Text, Size = o.LabelSize or UDim2.fromScale(0.86, 0.72), Color = o.TextColor, ZIndex = p.ZIndex + 3, Stroke = o.TextStroke or 0.09 })
	end
	return p
end

-- red "!" notification dot pinned to a corner of parent. Steady when shown; setBadge pops it once (never loops).
function UITheme.badge(parent, o)
	o = o or {}
	local b = UITheme.frame(parent, { Name = o.Name or "Badge", Size = o.Size or UDim2.fromScale(0.36, 0.36), Position = o.Position or UDim2.fromScale(0.94, 0.1), ZIndex = (o.ZIndex or parent.ZIndex) + 6, Visible = false })
	UITheme.aspect(b, 1)
	UITheme.gradient(b, UITheme.Gradients.Red, 90)
	UITheme.corner(b, 0.5)
	UITheme.stroke(b, 0.1, nil, Enum.ApplyStrokeMode.Border)
	-- 0.9 tall: on 20:9 phones the dot is ~16 px and a 0.72 box was under the 12 px text minimum, so "!" overflowed it
	UITheme.label(b, { Name = "Mark", Text = o.Text or "!", Size = UDim2.fromScale(0.8, 0.9), ZIndex = b.ZIndex + 1, Stroke = 0.12 })
	return b
end

function UITheme.setBadge(b, on)
	on = on == true
	if b.Visible == on then
		return
	end
	b.Visible = on
	if on then
		UITheme.pop(b, 0.4, 0.35)
	end
end

-- progress bar: dark track + candy gradient fill with stud texture. Returns { Frame, Fill, Set(pct, tweenTime?),
-- SetKind(kind) }. o: Name, Size, Position, Kind, TrackColor, Vertical, Corner, Stroke, StudAlpha, ZIndex, Anchor,
-- AnchorReason, Visible
function UITheme.progressBar(parent, o)
	o = o or {}
	local vertical = o.Vertical == true
	local trackColor = o.TrackColor or UITheme.Colors.CharcoalDeep -- UI LOCK: never a tint of the window's header hue
	local track = UITheme.frame(parent, { Name = o.Name or "Bar", Size = o.Size, Position = o.Position, Color = trackColor, ZIndex = o.ZIndex or 2, Anchor = o.Anchor, AnchorReason = o.AnchorReason, Visible = o.Visible })
	UITheme.corner(track, o.Corner or 0.5)
	UITheme.stroke(track, o.Stroke or 0.14, nil, Enum.ApplyStrokeMode.Border)
	local fill = UITheme.frame(track, {
		Name = "Fill",
		Anchor = if vertical then Vector2.new(0.5, 1) else Vector2.new(0, 0.5),
		AnchorReason = "fill grows from its start edge",
		Position = if vertical then UDim2.fromScale(0.5, 1) else UDim2.fromScale(0, 0.5),
		Size = if vertical then UDim2.fromScale(1, 0) else UDim2.fromScale(0, 1),
		ZIndex = track.ZIndex + 1,
		Visible = false,
	})
	local grad = UITheme.gradient(fill, UITheme.Gradients[o.Kind or "Lime"] or UITheme.Gradients.Lime, 90)
	grad.Color = UITheme.tubeSeq(UITheme.Gradients[o.Kind or "Lime"] or UITheme.Gradients.Lime)
	UITheme.corner(fill, o.Corner or 0.5) -- UI LOCK: a plain glossy tube, no stud dots on the fill (o.StudAlpha does nothing)
	local bar = { Frame = track, Fill = fill, Gradient = grad, Value = 0 }
	function bar.Set(pct, time)
		pct = math.clamp(tonumber(pct) or 0, 0, 1)
		if pct ~= pct then
			pct = 0
		end
		bar.Value = pct
		local target = if vertical then UDim2.fromScale(1, pct) else UDim2.fromScale(pct, 1)
		fill.Visible = pct > 0.004
		if time and time > 0 and not (UITheme.Motion and UITheme.Motion.reduced) then
			TweenService:Create(fill, TweenInfo.new(time, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = target }):Play()
		else
			fill.Size = target
		end
	end
	function bar.SetKind(kind)
		local pair = UITheme.Gradients[kind]
		if pair then
			grad.Color = UITheme.tubeSeq(pair)
		end
	end
	return bar
end

-- rarity / tier ribbon: color gradient strip + stripes + black stroke + label. Returns (frame, label, gradient).
function UITheme.ribbon(parent, o)
	o = o or {}
	local color = o.Color or UITheme.Colors.Gold
	local r = UITheme.frame(parent, { Name = o.Name or "Ribbon", Size = o.Size, Position = o.Position, ZIndex = o.ZIndex or 3, Anchor = o.Anchor, AnchorReason = o.AnchorReason, Visible = o.Visible })
	local g = UITheme.gradient(r, { UITheme.shade(color, 0.3), UITheme.shade(color, -0.22) }, 90)
	UITheme.corner(r, o.Corner or 0.3)
	UITheme.stroke(r, o.Stroke or 0.07, nil, Enum.ApplyStrokeMode.Border)
	UITheme.tile(r, UITheme.Images.Stripes, 0.12, 0.5, r.ZIndex)
	local l = UITheme.label(r, { Name = "Label", Text = o.Text or "", Size = UDim2.fromScale(0.9, 0.74), ZIndex = r.ZIndex + 2, Stroke = o.TextStroke or 0.1 })
	return r, l, g
end

function UITheme.setRibbonColor(gradient, color)
	gradient.Color = ColorSequence.new(UITheme.shade(color, 0.3), UITheme.shade(color, -0.22))
end

-- REF-182 "Slow Mode" pill switch (the track is the button). Returns (button, set(on)). o: Name, Size, Position,
-- ZIndex, On, OnChanged(on), Anchor, AnchorReason
function UITheme.toggle(parent, o)
	o = o or {}
	local b = Instance.new("TextButton")
	b.Name = o.Name or "Toggle"
	b.AnchorPoint = o.Anchor or CENTER
	if o.Anchor and o.Anchor ~= CENTER then
		b:SetAttribute("AnchorReason", o.AnchorReason or "edge-anchored")
	end
	b.Size = o.Size or UDim2.fromScale(0.2, 0.08)
	b.Position = o.Position or UDim2.fromScale(0.5, 0.5)
	b.Text = ""
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.BackgroundColor3 = UITheme.Colors.CharcoalLight
	b.ZIndex = o.ZIndex or 3
	UITheme.corner(b, 0.32)
	UITheme.stroke(b, 0.08, nil, Enum.ApplyStrokeMode.Border)
	local knob = UITheme.frame(b, { Name = "Knob", Size = UDim2.fromScale(0.44, 0.78), Position = UDim2.fromScale(0.26, 0.5), ZIndex = b.ZIndex + 1 })
	local kg = UITheme.gradient(knob, UITheme.Gradients.Slate, 90)
	UITheme.corner(knob, 0.3)
	UITheme.stroke(knob, 0.08, nil, Enum.ApplyStrokeMode.Border)
	b.Parent = parent
	local state = o.On == true
	local function render(anim)
		local pos = UDim2.fromScale(if state then 0.74 else 0.26, 0.5)
		local pair = if state then UITheme.Gradients.Lime else UITheme.Gradients.Slate
		kg.Color = UITheme.candySeq(pair) -- Day 5: the knob is a raised key like the buttons
		-- and the track itself shows the state: green when on, dark when off
		b.BackgroundColor3 = if state then hex("#1F8A2E") else UITheme.Colors.CharcoalLight
		if anim and not (UITheme.Motion and UITheme.Motion.reduced) then
			TweenService:Create(knob, TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = pos }):Play()
		else
			knob.Position = pos
		end
	end
	render(false)
	if UITheme.pressFx then
		UITheme.pressFx(b)
	end
	b.Activated:Connect(function()
		state = not state
		render(true)
		if o.OnChanged then
			o.OnChanged(state)
		end
	end)
	return b, function(on)
		state = on == true
		render(false)
	end
end

-- chunky red X sized by the caller (v0 closeButton is fixed at 9 % of the panel, too small on phones)
function UITheme.closeX(parent, o)
	o = o or {}
	-- o.TSR (Day 24): TSR-05's X, coral over a red lip on a deep red edge (UITheme.TSRButton.Close)
	local b = UITheme.candyButton(parent, { Name = o.Name or "Close", Text = "X", Kind = if o.TSR then "Close" else "Red", TSR = o.TSR, Size = o.Size or UDim2.fromScale(0.1, 0.1), Position = o.Position, ZIndex = o.ZIndex, Corner = 0.2, Stroke = 0.055, TextStroke = 0.1, Anchor = o.Anchor, AnchorReason = o.AnchorReason, OnActivated = o.OnActivated })
	UITheme.aspect(b, 1)
	return b
end

-- "+N" that rises and fades, then destroys itself. o: Text, Color, Size, Position, ZIndex, Rise, Stroke
function UITheme.floatUp(parent, o)
	o = o or {}
	local l = UITheme.label(parent, { Name = "FloatUp", Text = o.Text or "", Color = o.Color, Size = o.Size or UDim2.fromScale(0.6, 0.3), Position = o.Position, ZIndex = o.ZIndex or 20, Stroke = o.Stroke or 0.1 })
	if UITheme.Motion and UITheme.Motion.reduced then
		task.delay(0.8, function()
			l:Destroy()
		end)
		return l
	end
	local stroke = l:FindFirstChildOfClass("UIStroke")
	TweenService:Create(l, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = l.Position - UDim2.fromScale(0, o.Rise or 0.4) }):Play()
	TweenService:Create(l, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { TextTransparency = 1 }):Play()
	if stroke then
		TweenService:Create(stroke, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Transparency = 1 }):Play()
	end
	task.delay(0.95, function()
		l:Destroy()
	end)
	return l
end

-- Day 5: sticker drop shadow under a big label: a dark copy right behind it, a little lower. It follows the label's
-- text, place, size and fade by itself. o: Offset (share of the label's height, default 0.09), Color, Alpha
function UITheme.shadowText(label, o)
	o = o or {}
	local sh = label:Clone()
	for _, c in sh:GetChildren() do
		if c:IsA("UIGradient") then
			c:Destroy()
		end
	end
	sh.Name = label.Name .. "Shadow"
	sh.ZIndex = label.ZIndex - 1
	sh.TextColor3 = o.Color or UITheme.Colors.Ink
	local st = sh:FindFirstChildOfClass("UIStroke")
	if st then
		st.Color = o.Color or UITheme.Colors.Ink
	end
	local off, alpha = o.Offset or 0.09, o.Alpha or 0.25
	local own = label:FindFirstChildOfClass("UIStroke")
	local function sync()
		sh.Text = label.Text
		sh.Size = label.Size
		sh.Position = label.Position + UDim2.fromScale(0, off * label.Size.Y.Scale)
		sh.Rotation = label.Rotation
		sh.Visible = label.Visible
		sh.TextTransparency = 1 - (1 - label.TextTransparency) * (1 - alpha)
		if st then
			st.Transparency = 1 - (1 - (if own then own.Transparency else 0)) * (1 - alpha)
		end
	end
	for _, prop in { "Text", "Size", "Position", "Rotation", "Visible", "TextTransparency" } do
		label:GetPropertyChangedSignal(prop):Connect(sync)
	end
	if own then
		own:GetPropertyChangedSignal("Transparency"):Connect(sync)
	end
	sync()
	sh.Parent = label.Parent
	return sh
end

-- Day 5: a white highlight that sweeps across a button now and then (the main button of a screen only). One looping
-- tween on a gradient offset, so it costs no script time; off with Reduced Motion. o: Every (seconds between sweeps),
-- Time, Alpha
function UITheme.shine(gui, o)
	o = o or {}
	if UITheme.Motion and UITheme.Motion.reduced then
		return nil
	end
	local s = UITheme.frame(gui, { Name = "Shine", Color = UITheme.Colors.White, Transparency = 0, ZIndex = gui.ZIndex + 1 })
	local pc = gui:FindFirstChildOfClass("UICorner")
	if pc then
		UITheme.corner(s, pc.CornerRadius.Scale)
	end
	local a = 1 - (o.Alpha or 0.42)
	local g = Instance.new("UIGradient")
	g.Rotation = 18
	g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 1), NumberSequenceKeypoint.new(0.5, a), NumberSequenceKeypoint.new(0.6, 1), NumberSequenceKeypoint.new(1, 1) })
	g.Offset = Vector2.new(-1, 0)
	g.Parent = s
	local tw = TweenService:Create(g, TweenInfo.new(o.Time or 0.75, Enum.EasingStyle.Linear, Enum.EasingDirection.Out, -1, false, o.Every or 2.6), { Offset = Vector2.new(1, 0) })
	tw:Play()
	s.Destroying:Connect(function()
		tw:Cancel()
	end)
	return s
end

-- Day 6 depth kit ------------------------------------------------------------------------------------------------
-- Textures from assets/ui/gen_ui_art.py (white or black art with alpha). Every helper returns nil while its image is
-- not uploaded, so the UI keeps its Day 5 look until then. All sizes are Scale; a 9-slice border is re-fitted to the
-- element's pixel size whenever that changes, so it stays the same share of the element on every screen.
UITheme.Slice = { ui_shadow = Rect.new(96, 96, 160, 160), ui_innershade = Rect.new(64, 64, 192, 192) }

function UITheme.image(name)
	local v = UITheme.AssetIds[name]
	return if type(v) == "string" and v ~= "" then v else nil
end

local function sliced(parent, name, o)
	local image = UITheme.image(name)
	local rect = UITheme.Slice[name]
	if not (image and rect) then
		return nil
	end
	local l = Instance.new("ImageLabel")
	l.Name = o.Name or name
	l.AnchorPoint = o.Anchor or CENTER
	l.BackgroundTransparency = 1
	l.Image = image
	l.ImageColor3 = o.Color or Color3.new(0, 0, 0)
	l.ImageTransparency = 1 - (o.Alpha or 0.5)
	l.ScaleType = Enum.ScaleType.Slice
	l.SliceCenter = rect
	l.Position = o.Position or UDim2.fromScale(0.5, 0.5)
	l.Size = o.Size or UDim2.fromScale(1, 1)
	l.ZIndex = o.ZIndex or 1
	local edge = o.Edge or 0.2
	local function fit()
		local a = l.AbsoluteSize
		if a.X > 0 and a.Y > 0 then
			l.SliceScale = math.max(0.02, math.min(a.X, a.Y) * edge / rect.Min.X)
		end
	end
	l:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	if o.Round then -- an overlay inside a rounded element takes its corner, so nothing pokes out of it
		local pc = parent:FindFirstChildOfClass("UICorner")
		if pc then
			local c = Instance.new("UICorner")
			c.CornerRadius = pc.CornerRadius
			c.Parent = l
		end
	end
	l.Parent = parent
	fit()
	return l
end
UITheme.sliced = sliced -- Kit.card3D's contact shadow: placed in Scale inside a turned frame

-- Soft drop shadow UNDER gui: a sibling one ZIndex below it that copies its place, bigger by the blur and dropped.
-- o.Edge = the blur band as a share of the shadow's short side (0.3); o.Drop = the drop as a share of gui's height
-- (0.06); o.Alpha (0.5); o.Color. In the texture the solid core starts 44 px into the 96 px border, so the shadow
-- reaches past gui by 44 / 96 of its blur band on every side: that keeps the core under gui and only the blur
-- showing. gui must be Scale-sized and already parented. The shadow hides, turns and resizes with gui.
function UITheme.shadow(gui, o)
	o = o or {}
	local parent = gui.Parent
	if not parent then
		return nil
	end
	local edge, drop = o.Edge or 0.3, o.Drop or 0.06
	local sh = sliced(parent, "ui_shadow", { Name = gui.Name .. "Shadow", Alpha = o.Alpha or 0.5, Edge = edge, Color = o.Color, ZIndex = math.max(gui.ZIndex - 1, 0) })
	if not sh then
		return nil
	end
	local k = edge * 44 / 96 -- reach past gui, as a share of the SHADOW's short side
	sh.AnchorPoint = CENTER
	sh:SetAttribute("Bleed", true) -- its blur may fade past the screen edge (tools/gates/ui_probe.luau skips it there)
	-- placed from gui's measured box (so an aspect constraint or an anchor needs no special case) and written back as
	-- Scale of the parent
	local function place()
		local pa, ps = parent.AbsolutePosition, parent.AbsoluteSize
		local ga, gs = gui.AbsolutePosition, gui.AbsoluteSize
		if ps.X <= 0 or ps.Y <= 0 or gs.X <= 0 or gs.Y <= 0 then
			sh.Visible = false
			return
		end
		local reach = k / (1 - 2 * k) * math.min(gs.X, gs.Y)
		sh.Size = UDim2.fromScale((gs.X + 2 * reach) / ps.X, (gs.Y + 2 * reach) / ps.Y)
		sh.Position = UDim2.fromScale((ga.X + gs.X / 2 - pa.X) / ps.X, (ga.Y + gs.Y / 2 - pa.Y + drop * gs.Y) / ps.Y)
		sh.Visible = gui.Visible
		sh.Rotation = gui.Rotation
	end
	for _, prop in { "Visible", "Rotation", "AbsoluteSize", "AbsolutePosition" } do
		gui:GetPropertyChangedSignal(prop):Connect(place)
	end
	parent:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	gui.Destroying:Connect(function()
		sh:Destroy()
	end)
	place()
	return sh
end

-- Inner shade over gui's face: dark toward the inside of its edge, so a card or a well looks recessed and lit from
-- above. A child, so it follows gui; put content above it with a higher ZIndex. Call it after gui has its UICorner.
function UITheme.innerShade(gui, alpha, edge)
	return sliced(gui, "ui_innershade", { Name = "InnerShade", Alpha = alpha or 0.45, Edge = edge or 0.22, ZIndex = gui.ZIndex, Round = true })
end

-- Sunburst behind the content of a featured card. o: Color, Alpha (0.16), Size (1.5 = share of gui's height, square;
-- of its width with By = "X"), Position, Spin (seconds per turn; nil or 0 = still), ZIndex. The turn is one looping
-- tween, off with Reduced Motion.
function UITheme.rays(gui, o)
	o = o or {}
	local image = UITheme.image("ui_rays")
	if not image then
		return nil
	end
	local r = Instance.new("ImageLabel")
	r.Name = "Rays"
	r.AnchorPoint = CENTER
	r.BackgroundTransparency = 1
	r.Image = image
	r.ImageColor3 = o.Color or UITheme.Colors.White
	r.ImageTransparency = 1 - (o.Alpha or 0.16)
	r.Position = o.Position or UDim2.fromScale(0.5, 0.5)
	local k = o.Size or 1.5
	r.Size = UDim2.fromScale(k, k)
	-- o.By = "X": the square follows gui's width (a rotated card cannot clip, so the rays must stay inside it)
	r.SizeConstraint = if o.By == "X" then Enum.SizeConstraint.RelativeXX else Enum.SizeConstraint.RelativeYY
	r.ZIndex = o.ZIndex or gui.ZIndex
	r.Parent = gui
	local spin = o.Spin or 0
	if spin > 0 and not (UITheme.Motion and UITheme.Motion.reduced == true) then
		local tw = game:GetService("TweenService"):Create(r, TweenInfo.new(spin, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1), { Rotation = 360 })
		tw:Play()
		r.Destroying:Connect(function()
			tw:Cancel()
		end)
	end
	return r
end

-- UI LOCK: UITheme.pattern (the "ui_stars_tile" on panels and "ui_dots_tile" on cards) is deleted, not switched off:
-- windows and pet cards carry no tiled pattern. Do not add it back.

-- Day 20 (owner: "Yes, follow TSR"): Tap Simulator REBORN's title and number text, a top-to-bottom gradient inside a
-- dark outline. The label keeps its stroke and turns ink; a copy on top (child "Fill", same text, no stroke) carries the
-- gradient, so the outline is never tinted by it. Call it after UITheme.shadowText (the shadow must not copy the fill).
UITheme.GradText = {
	Cyan = { Color3.fromRGB(150, 247, 255), Color3.fromRGB(40, 150, 255) },
	Gold = { Color3.fromRGB(255, 246, 150), Color3.fromRGB(255, 168, 28) },
	Cash = { Color3.fromRGB(200, 255, 140), Color3.fromRGB(55, 205, 70) },
	Red = { Color3.fromRGB(255, 170, 120), Color3.fromRGB(240, 50, 60) },
	White = { Color3.fromRGB(255, 255, 255), Color3.fromRGB(200, 218, 245) },
	-- Day 24: TSR-05's "Pets" title, #0EE2F1 over #15C2F6 across the glyphs (the box is taller than they are, so the ends
	-- are pushed out to land those colours on the letters)
	Title = { Color3.fromRGB(12, 237, 239), Color3.fromRGB(23, 183, 248) },
}
function UITheme.gradText(label, pair)
	pair = if type(pair) == "string" then UITheme.GradText[pair] else pair
	local fill = label:FindFirstChild("Fill")
	if not fill then
		fill = label:Clone()
		for _, ch in fill:GetChildren() do
			if not ch:IsA("UITextSizeConstraint") then
				ch:Destroy()
			end
		end
		fill.Name = "Fill"
		fill.Visible = true -- the label may be hidden when this runs; the fill shows and hides with it as its child
		fill.AnchorPoint = Vector2.new(0.5, 0.5)
		fill.Position = UDim2.fromScale(0.5, 0.5)
		fill.Size = UDim2.fromScale(1, 1)
		fill.Rotation = 0
		fill.BackgroundTransparency = 1
		fill.ZIndex = label.ZIndex + 1
		fill.TextColor3 = Color3.new(1, 1, 1)
		local g = Instance.new("UIGradient")
		g.Rotation = 90
		g.Parent = fill
		fill.Parent = label
		label:GetPropertyChangedSignal("Text"):Connect(function()
			fill.Text = label.Text
		end)
		label:GetPropertyChangedSignal("TextTransparency"):Connect(function()
			fill.TextTransparency = label.TextTransparency
		end)
		label:GetPropertyChangedSignal("ZIndex"):Connect(function()
			fill.ZIndex = label.ZIndex + 1
		end)
	end
	fill:FindFirstChildOfClass("UIGradient").Color = ColorSequence.new(pair[1], pair[2])
	label.TextColor3 = UITheme.Colors.Ink
	return fill
end

UITheme.sfx = nil -- AudioController sets this: function(name) end (UIMotion calls it with "click")

-- Day 23 (owner: "I dont like how much dark / 100% opacity backgrounds were using ... it makes it look unpolished").
-- Measured (qa/canvas/14-panel-look/STATUS.md): our window body already was TSR's navy (#1A2030 vs TSR-04/05 #1C242C,
-- L 14-15 %, opaque); what made ours heavy was everything around it. The 38 % black shade and the vignette took the
-- hub from L 64 % S 55 % to an olive grey L 27 % S 31 %, where TSR's popups leave their world bright (TSR-04 L 60 %,
-- TSR-01 L 57 %, UI-08 L 56 %) and its full-screen shop tints it navy, not grey (H 230). So a dark box sat on a dark
-- world. Our edges were pure black (L 2 %) where TSR's are navy-black #090B13, and TSR's own Pet Index (UI-08) is a
-- bright blue frame (#13A3FF) round light boxes. One switch now paints the window chrome: the panel, its back plate and
-- edge, the navy boxes and wells (ScreenKit Kit.TSR is this table), bar tracks, pills, idle tabs, disabled buttons,
-- list rows, the HUD squares, the offer card and the backdrop over the world.
--   "tsr"   Day 22's near-black navy over a black-shaded world (the before)
--   "glass" frosted sky glass: a bright blue panel 30 % see-through over the blurred world, a white top light and rim
--   "sky"   bright sky-blue windows as TSR's Pet Index, mid-blue wells, the world left as it is
--   "dusk"  saturated royal blue, a little see-through, lighter top, soft light edge, a light navy tint on the world
-- Every screen reads UITheme.Look when it builds, so a window opened after setLook takes the new look; in Studio the
-- client's LocalPlayer attribute QAPanelLook switches it live (tools/panel_look_shots.py).
--   "slab"  Day 25 (owner, 2026-12-19: "I dont really like the blue look ... it just doesnt really look like glass ...
--           make all of our UI have that 3D look similar to the tree aswell as side pet UI"): a solid bright violet
--           slab like the Sky Tree tiles and the Pets stat card. A face lit from the top with a light bevel along its
--           top edge, a deep outline, a thick darker wall under it (Depth: a share of the screen's height) and a soft
--           shadow; inner boxes, rows and the HUD squares stand up from it on a darker foot, wells sink into it. The
--           world behind a window is dimmed to dark navy, as TSR-02 does round its shop ("see how they darken the
--           background so the shop is more visible"; TSR-02's margins measure RGB 21-40, 41-47, 50-62, never over 63).
--           Not blue (the glass), not dark (Day 22's panels), not white (the Index's boxes, 2026-12-19).
-- Back to the glass: set PANEL_LOOK = "glass".
UITheme.PANEL_LOOK = "slab"
UITheme.Looks = {
	tsr = {
		Panel = hex("#252C40"), Alpha = 0, Lift = 0.16, Sink = 0.35, Edge = hex("#000000"), Light = 0.14,
		Plate = hex("#0E111B"), PlateAlpha = 0, Wall = hex("#0E111B"),
		Box = { hex("#252C40"), hex("#1C212F") }, BoxAlpha = 0,
		Well = { hex("#171C2C"), hex("#131827") }, WellAlpha = 0,
		Track = hex("#09345C"), TabTrack = hex("#101116"), Veil = 0.42,
		Navy = { hex("#2B334A"), hex("#1A2031") }, Ghost = { hex("#3A3D4B"), hex("#2C2E39") }, Slate = { hex("#55545C"), hex("#46444F") },
		Row = { hex("#272B38"), hex("#1E212C"), hex("#3D4150") }, Tray = { hex("#12141A"), hex("#0D0F14"), hex("#2B2E39") },
		Chassis = { hex("#1B1E28"), hex("#14161D") }, Hud = { hex("#55607F"), hex("#363E58") },
		Shade = 0.62, ShadeColor = hex("#000000"), Vignette = 0, Blur = 14,
	},
	glass = {
		Panel = hex("#3389F0"), Alpha = 0.3, Lift = 0.4, Sink = 0.1, Edge = hex("#0B2A6B"), Light = 0.6,
		Plate = hex("#0B2A6B"), PlateAlpha = 1, Wall = hex("#0B2A6B"),
		Box = { hex("#6BBBFF"), hex("#3A8EEA") }, BoxAlpha = 0.25,
		Well = { hex("#1D5BC0"), hex("#184DA6") }, WellAlpha = 0.35,
		Track = hex("#0D3A80"), TabTrack = hex("#184DA6"), Veil = 0.55,
		Navy = { hex("#3F8EEA"), hex("#2366CC") }, Ghost = { hex("#4F97EC"), hex("#3274CF") }, Slate = { hex("#86A3CF"), hex("#6683B3") },
		Row = { hex("#4A9AF0"), hex("#2F7EDC"), hex("#A6D8FF") }, Tray = { hex("#1D5BC0"), hex("#184DA6"), hex("#7FC2FF") },
		Chassis = { hex("#4BA6F5"), hex("#2F86E6") }, Hud = { hex("#5BB4FF"), hex("#2C79DE") },
		Shade = 0.9, ShadeColor = hex("#0A2266"), Vignette = 0.75, Blur = 28,
	},
	sky = {
		Panel = hex("#3C9BF0"), Alpha = 0, Lift = 0.22, Sink = 0.3, Edge = hex("#0B3277"), Light = 0.55,
		Plate = hex("#0F3F96"), PlateAlpha = 0, Wall = hex("#0B3277"),
		Box = { hex("#57B2FF"), hex("#2F86E6") }, BoxAlpha = 0,
		Well = { hex("#2167CF"), hex("#1A58B8") }, WellAlpha = 0,
		Track = hex("#0D3C85"), TabTrack = hex("#1A58B8"), Veil = 0.55,
		Navy = { hex("#2F7FE6"), hex("#1C5EC4") }, Ghost = { hex("#4A97EE"), hex("#2F75D4") }, Slate = { hex("#7E9CC8"), hex("#5E7BAA") },
		Row = { hex("#3C93EE"), hex("#2A74D8"), hex("#9AD3FF") }, Tray = { hex("#2167CF"), hex("#1A58B8"), hex("#8CCBFF") },
		Chassis = { hex("#4BA6F5"), hex("#2F86E6") }, Hud = { hex("#5BB4FF"), hex("#2C79DE") },
		Shade = 1, ShadeColor = hex("#0A2266"), Vignette = 1, Blur = 16,
	},
	dusk = {
		Panel = hex("#2A4590"), Alpha = 0.1, Lift = 0.22, Sink = 0.3, Edge = hex("#0B1638"), Light = 0.4,
		Plate = hex("#101C46"), PlateAlpha = 0.1, Wall = hex("#0B1638"),
		Box = { hex("#3858AE"), hex("#28428C") }, BoxAlpha = 0.1,
		Well = { hex("#18295E"), hex("#142252") }, WellAlpha = 0.15,
		Track = hex("#0C2A63"), TabTrack = hex("#142252"), Veil = 0.55,
		Navy = { hex("#3A5CB4"), hex("#26408A") }, Ghost = { hex("#4766B8"), hex("#30498E") }, Slate = { hex("#6F80B4"), hex("#52628F") },
		Row = { hex("#3858AE"), hex("#28428C"), hex("#6884D0") }, Tray = { hex("#18295E"), hex("#142252"), hex("#4C67B5") },
		Chassis = { hex("#3858AE"), hex("#2A4590") }, Hud = { hex("#5D79C4"), hex("#364F96") },
		Shade = 0.88, ShadeColor = hex("#0A1A4A"), Vignette = 0.6, Blur = 18,
	},
	slab = {
		Panel = hex("#9D5CF4"), Alpha = 0, Lift = 0.3, Sink = 0.24, Edge = hex("#2A0C66"), Light = 0.75, Depth = 0.02,
		Plate = hex("#4F21A8"), PlateAlpha = 0, Wall = hex("#4F21A8"),
		Box = { hex("#A97EFF"), hex("#8A55F2") }, BoxAlpha = 0,
		Well = { hex("#5B2BBE"), hex("#4E23A8") }, WellAlpha = 0,
		Track = hex("#35168A"), TabTrack = hex("#4A20A6"), Veil = 0.5,
		Navy = { hex("#7F4CEB"), hex("#5F30C9") }, Ghost = { hex("#9468F2"), hex("#6E3CDA") }, Slate = { hex("#B9ABDE"), hex("#9283C4") },
		Row = { hex("#A97EFF"), hex("#8A55F2"), hex("#D4BFFF") }, Tray = { hex("#5B2BBE"), hex("#4E23A8"), hex("#8C66E6") },
		Chassis = { hex("#A97EFF"), hex("#8A55F2") }, Hud = { hex("#AE86FF"), hex("#7C47EE") },
		Shade = 0.14, ShadeColor = hex("#0C121E"), Vignette = 0.55, Blur = 16,
	},
}
UITheme.Look = {}
function UITheme.setLook(name)
	local L = UITheme.Looks[name] or UITheme.Looks[UITheme.PANEL_LOOK]
	table.clear(UITheme.Look) -- a key only one look has (Depth) must not stay behind after a switch
	for k, v in L do
		UITheme.Look[k] = v
	end
	UITheme.Look.Name = if UITheme.Looks[name] then name else UITheme.PANEL_LOOK
	UITheme.Gradients.Navy, UITheme.Gradients.Ghost, UITheme.Gradients.Slate = L.Navy, L.Ghost, L.Slate
	UITheme.Surface.Row, UITheme.Surface.Well = L.Row, L.Tray
	UITheme.Colors.NavyTop, UITheme.Colors.Navy = L.Chassis[1], L.Chassis[2]
	UITheme.HUD_TILE = L.Hud
end
UITheme.setLook(UITheme.PANEL_LOOK)
do
	local RunService = game:GetService("RunService")
	local lp = RunService:IsStudio() and RunService:IsClient() and game:GetService("Players").LocalPlayer
	if lp then
		if lp:GetAttribute("QAPanelLook") then
			UITheme.setLook(lp:GetAttribute("QAPanelLook"))
		end
		lp:GetAttributeChangedSignal("QAPanelLook"):Connect(function()
			UITheme.setLook(lp:GetAttribute("QAPanelLook"))
		end)
	end
end

local ok, err = pcall(function()
	require(script.Parent:WaitForChild("UIMotion"))(UITheme)
end)
if ok and UITheme.Motion then
	UITheme.Motion.press = 0.94 -- Day 5: a smaller squash, the face also sinks into its lip
elseif not ok then
	warn("[UITheme] UIMotion failed: " .. tostring(err))
end

return UITheme
